"""Conversation workflow (LangGraph), following "Pranidhi AI Chatbot Workflow v2":

  owner message -> detect language -> emergency warning signs?
      yes -> URGENT reply (deterministic, no AI, no routine questions)
      no  -> what is the owner asking about?
             health concern | book appointment | product | diagnostic test | unknown

The backend owns every safety-relevant decision: emergency rules, the
two-follow-up-question limit, enquiry boundaries and booking.
"""
from __future__ import annotations

import hashlib
import logging
import secrets
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, TypedDict

from langgraph.graph import END, START, StateGraph

from .ai import AIUnavailable, OfflineResponder, ReplyContext, contacts
from .emergency import detect_emergency
from .knowledge import KnowledgeBase
from .language import SUPPORTED, detect_language
from .router import extract_pet_details, route_message
from .texts import t

log = logging.getLogger("pranidhi.chat")

ACTIONS = {"book", "same_problem", "new_problem", "another_pet"}


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def now() -> datetime:
    return datetime.now(timezone.utc)


def as_aware(value: Any) -> datetime | None:
    if not isinstance(value, datetime):
        return None
    return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


def new_enquiry(pet: dict | None = None) -> dict:
    return {"id": uuid.uuid4().hex[:12], "topic": None, "followups_asked": 0, "asked_keys": [],
            "awaiting": False, "assessed": False, "pet": dict(pet or {}), "started_at": now()}


class GraphState(TypedDict, total=False):
    conversation: dict
    history: list[dict]
    text: str
    action: str | None
    image: tuple[bytes, str] | None
    language: str
    emergency: dict | None
    route: str
    topic: str | None
    items: list[str]
    replies: list[dict]
    updates: dict


def reply(text: str, kind: str = "text", quick_replies: list[dict] | None = None, ui: dict | None = None) -> dict:
    return {"text": text, "kind": kind, "quick_replies": quick_replies or [], "ui": ui}


def qr(lang: str, *keys: str, clinic: dict | None = None) -> list[dict]:
    out = []
    for key in keys:
        if key == "call" and clinic:
            out.append({"label": t("qr_call", lang), "action": "call",
                        "value": "tel:" + clinic["phone_primary"].replace(" ", "")})
        elif key == "book":
            out.append({"label": t("qr_book", lang), "action": "book"})
        elif key == "same":
            out.append({"label": t("qr_same", lang), "action": "same_problem"})
        elif key == "new":
            out.append({"label": t("qr_new", lang), "action": "new_problem"})
        elif key == "other_pet":
            out.append({"label": t("qr_other_pet", lang), "action": "another_pet"})
    return out


def build_graph(kb: KnowledgeBase, responder, clinic: dict, max_followups: int, emergency_hours: int):
    offline = OfflineResponder()

    def detect_language_node(state: GraphState) -> GraphState:
        conv = state["conversation"]
        mode = conv.get("language_mode", "auto")
        if mode in SUPPORTED:
            return {"language": mode}
        text = state.get("text") or ""
        return {"language": detect_language(text, conv.get("language")) if text else conv.get("language", "en")}

    def emergency_node(state: GraphState) -> GraphState:
        match = detect_emergency(state.get("text") or "")
        return {"emergency": {"category": match.category, "trigger": match.trigger} if match else None}

    def urgent_node(state: GraphState) -> GraphState:
        lang = state["language"]
        text = "\n\n".join([t("emergency", lang), t("emergency_safety", lang), t("emergency_call", lang), contacts(clinic, lang)])
        return {
            "replies": [reply(text, "emergency", qr(lang, "call", clinic=clinic))],
            "updates": {"emergency_at": now(), "emergency_category": state["emergency"]["category"]},
        }

    def route_node(state: GraphState) -> GraphState:
        conv = state["conversation"]
        enquiry = dict(conv.get("enquiry") or new_enquiry())
        action = state.get("action")
        text = state.get("text") or ""
        if action == "book":
            return {"route": "booking", "updates": {"enquiry": enquiry}}
        if action in ("same_problem", "new_problem", "another_pet"):
            return {"route": action}
        r = route_message(text) if text else None
        route, topic, items = (r.route, r.topic, r.items) if r else ("unknown", None, [])
        details = extract_pet_details(text)

        if route == "health":
            if enquiry["topic"] and enquiry["topic"] != topic and not enquiry["awaiting"] and enquiry["assessed"]:
                enquiry = new_enquiry(pet={k: v for k, v in enquiry["pet"].items() if k != "duration"})  # new problem
            if enquiry["awaiting"] and enquiry["topic"]:
                topic = enquiry["topic"]  # an answer to our question stays in the same enquiry
            enquiry["topic"] = enquiry["topic"] or topic
            topic = enquiry["topic"]
        elif route in ("unknown", "greeting") and "clinic_info" not in items and enquiry["topic"] and (
            enquiry["awaiting"] or (state.get("image") is not None)
        ):
            route, topic = "health", enquiry["topic"]  # follow-up answer or extra photo, same enquiry
        enquiry["pet"] = {**enquiry["pet"], **details}
        return {"route": route, "topic": topic, "items": items, "updates": {"enquiry": enquiry}}

    def booking_node(state: GraphState) -> GraphState:
        lang = state["language"]
        enquiry = state.get("updates", {}).get("enquiry") or state["conversation"].get("enquiry") or {}
        prefill = {}
        species = (enquiry.get("pet") or {}).get("species")
        if species:
            prefill["animal_species"] = species.capitalize()
        return {"replies": [reply(t("booking_start", lang), "booking_form", ui={"type": "booking_form", "prefill": prefill})]}

    def control_node(state: GraphState) -> GraphState:
        lang, route = state["language"], state["route"]
        enquiry = dict(state["conversation"].get("enquiry") or new_enquiry())
        if route == "same_problem":
            return {"replies": [reply(t("same_problem", lang))], "updates": {"enquiry": enquiry}}
        keep_pet = route == "new_problem"
        pet = {k: v for k, v in enquiry.get("pet", {}).items() if k != "duration"} if keep_pet else {}
        return {"replies": [reply(t("new_enquiry", lang))], "updates": {"enquiry": new_enquiry(pet)}}

    async def answer_node(state: GraphState) -> GraphState:
        lang, route = state["language"], state["route"]
        conv = state["conversation"]
        updates = dict(state.get("updates") or {})
        enquiry = dict(updates.get("enquiry") or conv.get("enquiry") or new_enquiry())
        emergency_at = as_aware(conv.get("emergency_at"))
        ctx = ReplyContext(
            route=route, language=lang, text=state.get("text") or "", clinic=clinic,
            topic=state.get("topic"), items=state.get("items") or [],
            kb_text=kb.for_route(route, state.get("topic")),
            history=state.get("history") or [],
            followups_asked=enquiry["followups_asked"], max_followups=max_followups,
            asked_keys=list(enquiry["asked_keys"]), pet=enquiry["pet"], image=state.get("image"),
            emergency_recent=bool(emergency_at and now() - emergency_at < timedelta(hours=emergency_hours)),
            language_locked=conv.get("language_mode", "auto") in SUPPORTED,
        )
        engine = offline if route == "greeting" else responder
        try:
            ai = await engine.respond(ctx)
        except AIUnavailable as exc:
            log.warning("AI unavailable (%s); sending fallback message", exc)
            return {"replies": [reply(t("ai_down", lang), "error", qr(lang, "call", clinic=clinic))], "updates": updates}
        if route == "health":
            if ai.asked_followup and enquiry["followups_asked"] < max_followups:
                enquiry["followups_asked"] += 1
                enquiry["asked_keys"] = [*enquiry["asked_keys"], ai.followup_key or "q"]
                enquiry["awaiting"] = True
            else:
                enquiry["awaiting"] = False
            if ai.assessment_given:
                enquiry["assessed"] = True
        updates["enquiry"] = enquiry
        out_lang = ai.language or lang
        if ai.language and conv.get("language_mode", "auto") == "auto":
            updates["language"] = ai.language
        if route == "health" and (ai.assessment_given or ai.offer_booking):
            quick = qr(out_lang, "book", "same", "new", "other_pet")
        elif ai.offer_booking or route in ("diagnostic",):
            quick = qr(out_lang, "book")
        elif route == "unknown":
            quick = qr(out_lang, "call", clinic=clinic)
        else:
            quick = []
        return {"replies": [reply(ai.text, "assessment" if ai.assessment_given else "text", quick)], "updates": updates}

    def after_emergency(state: GraphState) -> str:
        return "urgent" if state.get("emergency") else "route"

    def after_route(state: GraphState) -> str:
        route = state["route"]
        if route == "booking":
            return "booking"
        if route in ("same_problem", "new_problem", "another_pet"):
            return "control"
        return "answer"

    g = StateGraph(GraphState)
    g.add_node("detect_language", detect_language_node)
    g.add_node("check_emergency", emergency_node)
    g.add_node("urgent", urgent_node)
    g.add_node("route", route_node)
    g.add_node("booking", booking_node)
    g.add_node("control", control_node)
    g.add_node("answer", answer_node)
    g.add_edge(START, "detect_language")
    g.add_edge("detect_language", "check_emergency")
    g.add_conditional_edges("check_emergency", after_emergency, {"urgent": "urgent", "route": "route"})
    g.add_conditional_edges("route", after_route, {"booking": "booking", "control": "control", "answer": "answer"})
    for node in ("urgent", "booking", "control", "answer"):
        g.add_edge(node, END)
    return g.compile()


# ---------------------------------------------------------------------------
# Service used by the API
# ---------------------------------------------------------------------------

class ChatService:
    def __init__(self, store, storage, kb: KnowledgeBase, responder, settings):
        self.store, self.storage, self.kb, self.settings = store, storage, kb, settings
        self.clinic = settings.clinic()
        self.graph = build_graph(kb, responder, self.clinic, settings.max_followup_questions, settings.emergency_followup_hours)

    @staticmethod
    def public_message(m: dict) -> dict:
        return {
            "id": m["_id"], "role": m["role"], "text": m["text"], "kind": m.get("kind", "text"),
            "quick_replies": m.get("quick_replies") or [], "ui": m.get("ui"), "image_id": m.get("image_id"),
            "created_at": as_aware(m["created_at"]).isoformat(),
        }

    async def _add(self, conversation_id: str, role: str, text: str, **extra) -> dict:
        doc = {"_id": uuid.uuid4().hex, "conversation_id": conversation_id, "role": role, "text": text,
               "created_at": now(), **extra}
        await self.store.add_message(doc)
        return doc

    async def create_conversation(self, language: str | None) -> tuple[dict, str, list[dict]]:
        lang = language if language in SUPPORTED else "en"
        token = secrets.token_urlsafe(32)
        conv = {"_id": uuid.uuid4().hex, "token_hash": hash_token(token), "created_at": now(), "updated_at": now(),
                "language": lang, "language_mode": "auto", "enquiry": new_enquiry(), "emergency_at": None}
        await self.store.create_conversation(conv)
        welcome = await self._add(conv["_id"], "assistant", t("welcome", lang), kind="welcome", language=lang)
        return conv, token, [self.public_message(welcome)]

    async def set_language(self, conv: dict, mode: str) -> dict:
        fields = {"language_mode": mode, "updated_at": now()}
        if mode in SUPPORTED:
            fields["language"] = mode
        await self.store.update_conversation(conv["_id"], fields)
        return {**conv, **fields}

    async def handle(self, conv: dict, text: str, image_id: str | None, action: str | None) -> list[dict]:
        image = None
        if image_id:
            meta = await self.store.get_image(image_id)
            if not meta or meta["conversation_id"] != conv["_id"]:
                raise LookupError("image_not_found")
            image = (await self.storage.get(meta["key"]), meta["content_type"])
        user_text = text
        if action in ACTIONS and not text:
            user_text = ""
        history_docs = await self.store.list_messages(conv["_id"], limit=40)
        history = [{"role": m["role"], "text": m["text"]} for m in history_docs if m.get("kind") != "welcome"]
        user_doc = await self._add(conv["_id"], "user", user_text, image_id=image_id, action=action)
        state = await self.graph.ainvoke({
            "conversation": conv, "history": history, "text": text, "action": action, "image": image,
            "replies": [], "updates": {},
        })
        lang = state.get("updates", {}).get("language") or state["language"]
        updates = {**state.get("updates", {}), "language": lang, "updated_at": now()}
        await self.store.update_conversation(conv["_id"], updates)
        out = [self.public_message(user_doc)]
        for r in state["replies"]:
            doc = await self._add(conv["_id"], "assistant", r["text"], kind=r["kind"],
                                  quick_replies=r["quick_replies"], ui=r["ui"], language=lang,
                                  route=state.get("route"), emergency=state.get("emergency"))
            out.append(self.public_message(doc))
        return out

    async def add_booking_confirmation(self, conv: dict, booking: dict) -> dict:
        lang = conv.get("language", "en")
        text = t("booking_confirmed", lang, appointment_id=booking["appointment_id"], owner_name=booking["owner_name"],
                 pet_name=booking["pet_name"], date=booking["appointment_date_label"],
                 time=booking["appointment_time"], clinic=self.clinic["name"])
        text += "\n\n" + t("anything_else", lang)
        doc = await self._add(conv["_id"], "assistant", text, kind="booking_confirmation",
                              ui={"type": "booking_confirmation", "appointment_id": booking["appointment_id"]},
                              language=lang)
        await self.store.update_conversation(conv["_id"], {"last_appointment_id": booking["appointment_id"],
                                                           "updated_at": now()})
        return self.public_message(doc)
