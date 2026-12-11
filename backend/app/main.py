"""FastAPI application: REST API for the chat, uploads, calendar and booking,
plus the built React frontend when frontend/dist exists."""
from __future__ import annotations

import hmac
import logging
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import BackgroundTasks, Depends, FastAPI, File, Header, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse
from pydantic import BaseModel, Field

from .ai import ClaudeResponder, OfflineResponder, anthropic_credentials_present
from .booking import MSG_MISSING, BookingError, BookingRequest, BookingService
from .chat import ACTIONS, ChatService, hash_token, now
from .config import Settings, get_settings
from .images import ImageValidationError, LocalPrivateStorage, S3PrivateStorage, validate_image
from .knowledge import KnowledgeBase, load_calendar
from .language import SUPPORTED
from .store import MemoryStore, MongoStore
from .texts import t
from .whatsapp import CloudAPIClient, WhatsAppChannel, verify_signature

log = logging.getLogger("pranidhi")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")


class NewConversation(BaseModel):
    language: str | None = Field(default=None, max_length=10)


class LanguageBody(BaseModel):
    mode: str


class MessageBody(BaseModel):
    text: str = Field(default="", max_length=4000)
    image_id: str | None = Field(default=None, max_length=64)
    action: str | None = Field(default=None, max_length=32)


class Services:
    def __init__(self, settings: Settings, store=None, storage=None, responder=None, whatsapp_client=None):
        self.settings = settings
        self.kb = KnowledgeBase(settings.knowledge_base_dir)
        missing = self.kb.check()
        if missing:
            raise RuntimeError(f"Knowledge base is incomplete, missing: {missing}")
        self.calendar = load_calendar(self.kb)
        self.store = store or (MongoStore(settings.mongodb_uri, settings.mongodb_db) if settings.mongodb_uri else MemoryStore())
        self.storage = storage or (S3PrivateStorage(settings.s3_bucket, settings.aws_region) if settings.s3_bucket
                                   else LocalPrivateStorage(settings.local_upload_dir))
        if responder is None:
            use_claude = settings.ai_mode == "claude" or (settings.ai_mode == "auto" and anthropic_credentials_present())
            responder = (ClaudeResponder(settings.anthropic_model, settings.anthropic_effort, settings.anthropic_timeout_seconds)
                         if use_claude else OfflineResponder())
        self.responder = responder
        fixed_now = settings.booking_now
        self.booking = BookingService(self.calendar, self.store, clock=(lambda: fixed_now) if fixed_now else None)
        self.chat = ChatService(self.store, self.storage, self.kb, responder, settings)
        self.whatsapp = None
        if settings.whatsapp_enabled:
            client = whatsapp_client or CloudAPIClient(settings.whatsapp_access_token, settings.whatsapp_phone_number_id,
                                                       settings.whatsapp_api_version)
            self.whatsapp = WhatsAppChannel(self, client)


def create_app(settings: Settings | None = None, *, store=None, storage=None, responder=None,
               whatsapp_client=None) -> FastAPI:
    settings = settings or get_settings()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        services = Services(settings, store, storage, responder, whatsapp_client)
        if isinstance(services.store, MongoStore):
            try:
                await services.store.init()
            except Exception as exc:  # keep serving; /api/health reports the problem
                log.error("MongoDB initialisation failed: %s", exc)
        app.state.services = services
        log.info("Pranidhi API ready: ai=%s store=%s storage=%s slots=%d", services.responder.name,
                 services.store.kind, services.storage.kind, len(services.calendar.slots))
        yield

    app = FastAPI(title="Pranidhi Veterinary AI Assistant API", version="1.0.0", lifespan=lifespan)
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_credentials=False,
                       allow_methods=["GET", "POST", "PUT"], allow_headers=["Content-Type", "X-Session-Token", "X-Admin-Key"])

    def svc(request: Request) -> Services:
        return request.app.state.services

    # Simple per-conversation flood protection (protects the AI budget).
    recent: dict[str, deque] = defaultdict(deque)

    def rate_limit(key: str, limit: int = 20, window: float = 60.0) -> None:
        q, ts = recent[key], time.monotonic()
        while q and ts - q[0] > window:
            q.popleft()
        if len(q) >= limit:
            raise HTTPException(429, {"code": "rate_limited", "message": "You're sending messages too quickly. Please wait a moment."})
        q.append(ts)

    async def conversation(conversation_id: str, request: Request,
                           x_session_token: str = Header(default="")) -> dict:
        s = svc(request)
        try:
            conv = await s.store.get_conversation(conversation_id)
        except Exception as exc:
            log.error("Database error: %s", exc)
            raise HTTPException(503, {"code": "database_unavailable", "message": "The chat is temporarily unavailable. Please try again shortly."})
        if not conv or not x_session_token or not hmac.compare_digest(conv.get("token_hash", ""), hash_token(x_session_token)):
            raise HTTPException(404, {"code": "conversation_not_found", "message": "This chat session was not found. Please start a new chat."})
        return conv

    @app.exception_handler(HTTPException)
    async def http_error(_: Request, exc: HTTPException):
        detail = exc.detail if isinstance(exc.detail, dict) else {"code": "error", "message": str(exc.detail)}
        return JSONResponse(detail, status_code=exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        fields = {}
        for err in exc.errors():
            loc = [str(p) for p in err.get("loc", []) if p not in ("body", "query", "path")]
            msg = err.get("msg", "Invalid value").removeprefix("Value error, ")
            fields[".".join(loc) or "request"] = msg
        if request.url.path.startswith("/api/bookings"):
            return JSONResponse({"code": "missing_details", "message": MSG_MISSING, "fields": fields}, status_code=422)
        return JSONResponse({"code": "invalid_request", "message": "Some of the information sent was not valid.", "fields": fields}, status_code=422)

    @app.exception_handler(Exception)
    async def unhandled(_: Request, exc: Exception):
        log.exception("Unhandled error: %s", exc)
        return JSONResponse({"code": "server_error", "message": "Something went wrong on our side. If this is urgent, please contact a veterinarian immediately."}, status_code=500)

    # ------------------------------------------------------------------ API
    @app.get("/api/health")
    async def health(request: Request):
        s = svc(request)
        db_ok = await s.store.ping()
        return {"status": "ok" if db_ok else "degraded", "ai": s.responder.name, "store": s.store.kind,
                "database_reachable": db_ok, "storage": s.storage.kind, "calendar_slots": len(s.calendar.slots),
                "whatsapp": "enabled" if s.whatsapp else "disabled"}

    @app.get("/api/config")
    async def config(request: Request):
        s = svc(request)
        return {
            "clinic": s.settings.clinic(),
            "languages": [{"code": c, "label": label} for c, label in
                          zip(SUPPORTED, ["English", "हिंदी", "తెలుగు", "বাংলা"])],
            "welcome": {lang: t("welcome", lang) for lang in SUPPORTED},
            "max_upload_mb": s.settings.max_upload_bytes // (1024 * 1024),
            "max_message_chars": s.settings.max_message_chars,
            "upload_types": ["image/jpeg", "image/png", "image/webp"],
        }

    @app.post("/api/conversations", status_code=201)
    async def create_conversation(body: NewConversation, request: Request):
        lang = (body.language or "en").split("-")[0].lower()
        conv, token, messages = await svc(request).chat.create_conversation(lang)
        return {"conversation_id": conv["_id"], "session_token": token, "language": conv["language"],
                "language_mode": "auto", "messages": messages}

    @app.get("/api/conversations/{conversation_id}")
    async def get_conversation(request: Request, conv: dict = Depends(conversation)):
        rows = await svc(request).store.list_messages(conv["_id"])
        return {"conversation_id": conv["_id"], "language": conv.get("language", "en"),
                "language_mode": conv.get("language_mode", "auto"),
                "messages": [svc(request).chat.public_message(m) for m in rows]}

    @app.put("/api/conversations/{conversation_id}/language")
    async def set_language(body: LanguageBody, request: Request, conv: dict = Depends(conversation)):
        if body.mode not in (*SUPPORTED, "auto"):
            raise HTTPException(400, {"code": "unsupported_language", "message": "Supported: English, Hindi, Telugu, Bengali."})
        updated = await svc(request).chat.set_language(conv, body.mode)
        return {"language": updated["language"], "language_mode": updated["language_mode"]}

    @app.post("/api/conversations/{conversation_id}/messages")
    async def send_message(body: MessageBody, request: Request, conv: dict = Depends(conversation)):
        s = svc(request)
        text = body.text.strip()
        if len(text) > s.settings.max_message_chars:
            raise HTTPException(400, {"code": "message_too_long",
                                      "message": f"Please keep messages under {s.settings.max_message_chars} characters."})
        action = body.action if body.action in ACTIONS else None
        if not text and not body.image_id and not action:
            raise HTTPException(400, {"code": "empty_message", "message": "Please type a message or attach a photo."})
        rate_limit(conv["_id"])
        try:
            messages = await s.chat.handle(conv, text, body.image_id, action)
        except LookupError:
            raise HTTPException(400, {"code": "image_not_found", "message": t("photo_invalid", conv.get("language", "en"),
                                                                              mb=s.settings.max_upload_bytes // (1024 * 1024))})
        fresh = await s.store.get_conversation(conv["_id"])
        return {"messages": messages, "language": fresh.get("language", "en"), "language_mode": fresh.get("language_mode", "auto")}

    @app.post("/api/conversations/{conversation_id}/images", status_code=201)
    async def upload_image(request: Request, file: UploadFile = File(...), conv: dict = Depends(conversation)):
        s = svc(request)
        rate_limit(conv["_id"] + ":img", limit=10)
        lang = conv.get("language", "en")
        mb = s.settings.max_upload_bytes // (1024 * 1024)
        data = await file.read(s.settings.max_upload_bytes + 1)
        try:
            info = validate_image(data, file.content_type, s.settings.max_upload_bytes)
        except ImageValidationError as exc:
            raise HTTPException(400, {"code": exc.code, "message": t("photo_invalid", lang, mb=mb), "detail": str(exc)})
        image_id = uuid.uuid4().hex
        key = f"conversations/{conv['_id']}/{image_id}.{info.extension}"
        try:
            await s.storage.put(key, data, info.content_type)
        except Exception as exc:
            log.error("Image storage failed: %s", exc)
            raise HTTPException(503, {"code": "upload_failed", "message": t("photo_invalid", lang, mb=mb)})
        await s.store.add_image({"_id": image_id, "conversation_id": conv["_id"], "key": key, "storage": s.storage.kind,
                                 "content_type": info.content_type, "size": info.size, "width": info.width,
                                 "height": info.height, "original_name": (file.filename or "")[:120], "created_at": now()})
        return {"image_id": image_id, "content_type": info.content_type, "width": info.width, "height": info.height, "size": info.size}

    @app.get("/api/conversations/{conversation_id}/images/{image_id}")
    async def get_image(image_id: str, request: Request, conv: dict = Depends(conversation)):
        s = svc(request)
        meta = await s.store.get_image(image_id)
        if not meta or meta["conversation_id"] != conv["_id"]:
            raise HTTPException(404, {"code": "image_not_found", "message": "Photo not found."})
        from fastapi import Response
        return Response(await s.storage.get(meta["key"]), media_type=meta["content_type"],
                        headers={"Cache-Control": "private, max-age=3600"})

    @app.get("/api/calendar/availability")
    async def availability(request: Request):
        try:
            return await svc(request).booking.availability()
        except Exception as exc:
            log.error("Availability failed: %s", exc)
            raise HTTPException(503, {"code": "calendar_unavailable",
                                      "message": "I'm unable to check the appointment calendar right now. Please contact the clinic for assistance."})

    @app.post("/api/bookings", status_code=201)
    async def create_booking(body: BookingRequest, request: Request, x_session_token: str = Header(default="")):
        s = svc(request)
        conv = await conversation(body.conversation_id, request, x_session_token)
        rate_limit(conv["_id"] + ":booking", limit=10)
        try:
            booking = await s.booking.book(body)
        except BookingError as exc:
            payload = {"code": exc.code, "message": exc.message}
            if exc.code == "slot_taken":
                payload["availability"] = await s.booking.availability()
            raise HTTPException(exc.status, payload)
        message = await s.chat.add_booking_confirmation(conv, booking)
        public = {k: booking[k] for k in ("appointment_id", "owner_name", "pet_name", "animal_species", "appointment_date",
                                          "appointment_date_label", "appointment_time", "slot_id", "booking_status")}
        return {"booking": public, "message": message}

    @app.post("/api/admin/calendar/reset")
    async def reset_calendar(request: Request, x_admin_key: str = Header(default="")):
        s = svc(request)
        if not s.settings.admin_api_key or not hmac.compare_digest(x_admin_key, s.settings.admin_api_key):
            raise HTTPException(403, {"code": "forbidden", "message": "Admin access required."})
        released = await s.store.reset_holds()
        return {"released_slots": released, "bookings_kept": await s.store.count_bookings()}

    # ------------------------------------------------------------ WhatsApp
    @app.get("/api/whatsapp/webhook")
    async def whatsapp_verify(request: Request):
        """Meta's one-time webhook verification handshake."""
        s = svc(request)
        q = request.query_params
        if (s.whatsapp and q.get("hub.mode") == "subscribe"
                and hmac.compare_digest(q.get("hub.verify_token", ""), s.settings.whatsapp_verify_token)):
            return PlainTextResponse(q.get("hub.challenge", ""))
        raise HTTPException(403, {"code": "forbidden", "message": "Webhook verification failed."})

    @app.post("/api/whatsapp/webhook")
    async def whatsapp_webhook(request: Request, background: BackgroundTasks):
        s = svc(request)
        if not s.whatsapp:
            raise HTTPException(404, {"code": "whatsapp_disabled", "message": "WhatsApp channel is not configured."})
        body = await request.body()
        if not verify_signature(s.settings.whatsapp_app_secret, body, request.headers.get("X-Hub-Signature-256")):
            raise HTTPException(403, {"code": "bad_signature", "message": "Invalid signature."})
        try:
            import json
            payload = json.loads(body)
        except ValueError:
            raise HTTPException(400, {"code": "invalid_json", "message": "Invalid JSON."})
        # Acknowledge immediately (Meta retries slow webhooks); process after responding.
        background.add_task(s.whatsapp.handle_payload, payload)
        return {"status": "received"}

    @app.api_route("/api/{rest:path}", methods=["GET", "POST", "PUT", "DELETE"])
    async def api_not_found(rest: str):
        raise HTTPException(404, {"code": "not_found", "message": "Unknown API endpoint."})

    # ------------------------------------------------------------- Frontend
    dist: Path = settings.frontend_dist

    @app.get("/{path:path}", include_in_schema=False)
    async def spa(path: str):
        if not (dist / "index.html").is_file():
            return JSONResponse({"message": "Frontend not built. Run `npm run build` in frontend/ or use the Vite dev server."}, status_code=404)
        candidate = (dist / path).resolve()
        if path and candidate.is_file() and dist.resolve() in candidate.parents:
            return FileResponse(candidate)
        return FileResponse(dist / "index.html")

    return app


app = create_app()
