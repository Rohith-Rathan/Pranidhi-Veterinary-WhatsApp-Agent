"""WhatsApp channel (Meta WhatsApp Cloud API).

Owners message the clinic's WhatsApp number; Meta calls our webhook; every
message goes through the same workflow as the website chat (emergency rules
first, language detection, follow-up limit, knowledge base, booking).

WhatsApp has no forms, so booking is a short guided conversation with tap
buttons and lists: name -> phone -> pet -> species -> age -> reason ->
open dates -> open times -> confirm. The slot is rechecked atomically before
confirming, exactly like the web booking.
"""
from __future__ import annotations

import hashlib
import hmac
import logging
import re
from typing import Protocol

from .booking import BookingError, BookingRequest, normalize_phone
from .emergency import detect_emergency
from .images import ImageValidationError, validate_image
from .language import detect_language
from .texts import t

log = logging.getLogger("pranidhi.whatsapp")

MAX_TEXT = 4000  # WhatsApp allows 4096 characters per text message
MAX_INTERACTIVE_BODY = 1000  # 1024 for interactive bodies

W: dict[str, dict[str, str]] = {
    "ask_name": {
        "en": "Let's book your appointment. What is your name?",
        "hi": "चलिए आपका अपॉइंटमेंट बुक करते हैं। आपका नाम क्या है?",
        "te": "మీ అపాయింట్‌మెంట్ బుక్ చేద్దాం. మీ పేరు ఏమిటి?",
        "bn": "চলুন আপনার অ্যাপয়েন্টমেন্ট বুক করি। আপনার নাম কী?",
    },
    "ask_phone": {
        "en": "Which phone number should the clinic use? Tap the button to use this WhatsApp number, or type another number.",
        "hi": "क्लिनिक किस फ़ोन नंबर पर संपर्क करे? इसी WhatsApp नंबर के लिए बटन दबाएँ, या दूसरा नंबर लिखें।",
        "te": "క్లినిక్ ఏ ఫోన్ నంబర్‌కు సంప్రదించాలి? ఇదే WhatsApp నంబర్ కోసం బటన్ నొక్కండి, లేదా వేరే నంబర్ టైప్ చేయండి.",
        "bn": "ক্লিনিক কোন ফোন নম্বরে যোগাযোগ করবে? এই WhatsApp নম্বরের জন্য বোতাম চাপুন, অথবা অন্য নম্বর লিখুন।",
    },
    "use_this": {"en": "Use this number", "hi": "यही नंबर", "te": "ఇదే నంబర్", "bn": "এই নম্বর"},
    "ask_pet": {
        "en": "What is your pet's name?", "hi": "आपके पालतू का नाम क्या है?",
        "te": "మీ పెంపుడు జంతువు పేరు ఏమిటి?", "bn": "আপনার পোষা প্রাণীর নাম কী?",
    },
    "ask_species": {
        "en": "Which animal is it? Choose one, or type it (for example: rabbit, hamster).",
        "hi": "यह कौन-सा जानवर है? एक चुनें, या लिखें (जैसे: खरगोश)।",
        "te": "ఇది ఏ జంతువు? ఒకటి ఎంచుకోండి, లేదా టైప్ చేయండి (ఉదా: కుందేలు).",
        "bn": "এটি কোন প্রাণী? একটি বাছুন, অথবা লিখুন (যেমন: খরগোশ)।",
    },
    "ask_age": {
        "en": "How old is your pet? You can also skip this.", "hi": "आपके पालतू की उम्र कितनी है? आप इसे छोड़ भी सकते हैं।",
        "te": "మీ పెంపుడు జంతువు వయస్సు ఎంత? దీన్ని దాటవేయవచ్చు కూడా.", "bn": "আপনার পোষা প্রাণীর বয়স কত? চাইলে এটি বাদ দিতে পারেন।",
    },
    "skip": {"en": "Skip", "hi": "छोड़ें", "te": "దాటవేయి", "bn": "বাদ দিন"},
    "ask_reason": {
        "en": "Briefly, what is the reason for the visit?", "hi": "संक्षेप में, मिलने का कारण क्या है?",
        "te": "క్లుప్తంగా, రావడానికి కారణం ఏమిటి?", "bn": "সংক্ষেপে, আসার কারণ কী?",
    },
    "pick_date": {
        "en": "Here are the dates with open slots. Please choose a date.", "hi": "ये तारीखें खाली हैं। कृपया एक तारीख चुनें।",
        "te": "ఖాళీ స్లాట్‌లు ఉన్న తేదీలు ఇవి. దయచేసి ఒక తేదీ ఎంచుకోండి.", "bn": "এই তারিখগুলোতে খালি স্লট আছে। একটি তারিখ বাছুন।",
    },
    "pick_time": {
        "en": "Open 30-minute slots on {date}. Please choose a time.", "hi": "{date} को खाली 30 मिनट के स्लॉट। कृपया समय चुनें।",
        "te": "{date}న ఖాళీగా ఉన్న 30 నిమిషాల స్లాట్‌లు. దయచేసి సమయం ఎంచుకోండి.", "bn": "{date}-এ খালি ৩০ মিনিটের স্লট। একটি সময় বাছুন।",
    },
    "dates_btn": {"en": "Choose date", "hi": "तारीख चुनें", "te": "తేదీ ఎంచుకోండి", "bn": "তারিখ বাছুন"},
    "times_btn": {"en": "Choose time", "hi": "समय चुनें", "te": "సమయం ఎంచుకోండి", "bn": "সময় বাছুন"},
    "options_btn": {"en": "Options", "hi": "विकल्प", "te": "ఎంపికలు", "bn": "বিকল্প"},
    "confirm_q": {
        "en": "Please check your appointment:\n\n{summary}\n\nShall I confirm it?",
        "hi": "कृपया अपना अपॉइंटमेंट जाँच लें:\n\n{summary}\n\nक्या मैं इसे पक्का कर दूँ?",
        "te": "దయచేసి మీ అపాయింట్‌మెంట్ చూసుకోండి:\n\n{summary}\n\nనిర్ధారించమంటారా?",
        "bn": "অনুগ্রহ করে আপনার অ্যাপয়েন্টমেন্ট দেখে নিন:\n\n{summary}\n\nনিশ্চিত করব?",
    },
    "confirm": {"en": "Confirm", "hi": "पक्का करें", "te": "నిర్ధారించు", "bn": "নিশ্চিত করুন"},
    "change": {"en": "Change time", "hi": "समय बदलें", "te": "సమయం మార్చు", "bn": "সময় বদলান"},
    "cancel": {"en": "Cancel", "hi": "रद्द करें", "te": "రద్దు చేయి", "bn": "বাতিল করুন"},
    "cancelled": {
        "en": "Okay, I've cancelled this booking. You can ask me anything or book again any time.",
        "hi": "ठीक है, मैंने यह बुकिंग रद्द कर दी। आप कभी भी कुछ पूछ सकते हैं या फिर से बुक कर सकते हैं।",
        "te": "సరే, ఈ బుకింగ్‌ను రద్దు చేశాను. ఎప్పుడైనా ఏదైనా అడగవచ్చు లేదా మళ్లీ బుక్ చేయవచ్చు.",
        "bn": "ঠিক আছে, এই বুকিং বাতিল করেছি। যেকোনো সময় কিছু জিজ্ঞেস করতে বা আবার বুক করতে পারেন।",
    },
    "choose_list": {
        "en": "Please choose one of the options from the list.", "hi": "कृपया सूची में से एक विकल्प चुनें।",
        "te": "దయచేసి జాబితాలో ఒక ఎంపికను ఎంచుకోండి.", "bn": "অনুগ্রহ করে তালিকা থেকে একটি বিকল্প বাছুন।",
    },
    "bad_name": {
        "en": "Please enter a name with at least 2 letters.", "hi": "कृपया कम से कम 2 अक्षरों का नाम लिखें।",
        "te": "దయచేసి కనీసం 2 అక్షరాల పేరు ఇవ్వండి.", "bn": "অনুগ্রহ করে অন্তত ২ অক্ষরের নাম লিখুন।",
    },
    "bad_phone": {
        "en": "That doesn't look like a valid phone number. Please send a 10-digit mobile number.",
        "hi": "यह सही फ़ोन नंबर नहीं लगता। कृपया 10 अंकों का मोबाइल नंबर भेजें।",
        "te": "ఇది సరైన ఫోన్ నంబర్‌లా లేదు. దయచేసి 10 అంకెల మొబైల్ నంబర్ పంపండి.",
        "bn": "এটি সঠিক ফোন নম্বর মনে হচ্ছে না। অনুগ্রহ করে ১০ সংখ্যার মোবাইল নম্বর পাঠান।",
    },
    "bad_text": {
        "en": "Please send a short answer in text.", "hi": "कृपया संक्षेप में लिखकर जवाब दें।",
        "te": "దయచేసి చిన్న సమాధానం టెక్స్ట్‌లో పంపండి.", "bn": "অনুগ্রহ করে লিখে সংক্ষেপে উত্তর দিন।",
    },
    "unsupported": {
        "en": "I can read text messages and pet photos. Please type your question or send a photo.",
        "hi": "मैं टेक्स्ट संदेश और पालतू की फ़ोटो पढ़ सकता हूँ। कृपया अपना सवाल लिखें या फ़ोटो भेजें।",
        "te": "నేను టెక్స్ట్ సందేశాలు, పెంపుడు జంతువుల ఫోటోలు చదవగలను. దయచేసి మీ ప్రశ్న టైప్ చేయండి లేదా ఫోటో పంపండి.",
        "bn": "আমি টেক্সট বার্তা ও পোষা প্রাণীর ছবি পড়তে পারি। অনুগ্রহ করে প্রশ্ন লিখুন বা ছবি পাঠান।",
    },
    "no_slots": {
        "en": "All configured appointment slots are booked. Please contact the clinic:",
        "hi": "सभी अपॉइंटमेंट स्लॉट बुक हो चुके हैं। कृपया क्लिनिक से संपर्क करें:",
        "te": "అన్ని అపాయింట్‌మెంట్ స్లాట్‌లు బుక్ అయ్యాయి. దయచేసి క్లినిక్‌ను సంప్రదించండి:",
        "bn": "সব অ্যাপয়েন্টমেন্ট স্লট বুক হয়ে গেছে। অনুগ্রহ করে ক্লিনিকে যোগাযোগ করুন:",
    },
    "taken": {
        "en": "Sorry, that time slot was just booked by someone else. Please choose another available slot.",
        "hi": "माफ़ कीजिए, वह स्लॉट अभी किसी और ने बुक कर लिया। कृपया कोई दूसरा खाली स्लॉट चुनें।",
        "te": "క్షమించండి, ఆ స్లాట్‌ను ఇప్పుడే వేరొకరు బుక్ చేశారు. దయచేసి మరో ఖాళీ స్లాట్ ఎంచుకోండి.",
        "bn": "দুঃখিত, ওই স্লটটি এইমাত্র অন্য কেউ বুক করেছেন। অনুগ্রহ করে অন্য একটি খালি স্লট বাছুন।",
    },
    "s_owner": {"en": "Name", "hi": "नाम", "te": "పేరు", "bn": "নাম"},
    "s_phone": {"en": "Phone", "hi": "फ़ोन", "te": "ఫోన్", "bn": "ফোন"},
    "s_pet": {"en": "Pet", "hi": "पालतू", "te": "పెంపుడు జంతువు", "bn": "পোষা প্রাণী"},
    "s_reason": {"en": "Reason", "hi": "कारण", "te": "కారణం", "bn": "কারণ"},
    "s_when": {"en": "When", "hi": "कब", "te": "ఎప్పుడు", "bn": "কখন"},
    # Short labels: WhatsApp button titles are limited to 20 characters.
    "qr_book": {"en": "Book appointment", "hi": "अपॉइंटमेंट बुक", "te": "బుక్ చేయండి", "bn": "বুক করুন"},
}
SPECIES_BUTTONS = [("Dog", {"en": "Dog", "hi": "कुत्ता", "te": "కుక్క", "bn": "কুকুর"}),
                   ("Cat", {"en": "Cat", "hi": "बिल्ली", "te": "పిల్లి", "bn": "বিড়াল"}),
                   ("Bird", {"en": "Bird", "hi": "पक्षी", "te": "పక్షి", "bn": "পাখি"})]
CANCEL_WORDS = re.compile(r"^\s*(cancel|stop|exit|quit|रद्द|बंद|రద్దు|ఆపు|বাতিল|থামুন)\s*[.!]?\s*$", re.I)


def w(key: str, lang: str, **kw) -> str:
    text = W[key].get(lang) or W[key]["en"]
    return text.format(**kw) if kw else text


def clip(text: str, n: int) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


def verify_signature(app_secret: str, body: bytes, header: str | None) -> bool:
    if not app_secret or not header or not header.startswith("sha256="):
        return False
    expected = hmac.new(app_secret.encode(), body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, header.removeprefix("sha256="))


# ---------------------------------------------------------------------------
# Cloud API client
# ---------------------------------------------------------------------------

class WhatsAppSender(Protocol):
    async def send(self, payload: dict) -> None: ...
    async def download_media(self, media_id: str) -> tuple[bytes, str]: ...


class CloudAPIClient:
    def __init__(self, token: str, phone_number_id: str, version: str):
        import httpx

        self.base = f"https://graph.facebook.com/{version}"
        self.phone_number_id = phone_number_id
        self.http = httpx.AsyncClient(timeout=20.0, headers={"Authorization": f"Bearer {token}"})

    async def send(self, payload: dict) -> None:
        r = await self.http.post(f"{self.base}/{self.phone_number_id}/messages",
                                 json={"messaging_product": "whatsapp", "recipient_type": "individual", **payload})
        if r.status_code >= 400:
            raise RuntimeError(f"WhatsApp send failed {r.status_code}: {r.text[:300]}")

    async def download_media(self, media_id: str) -> tuple[bytes, str]:
        meta = await self.http.get(f"{self.base}/{media_id}")
        meta.raise_for_status()
        info = meta.json()
        media = await self.http.get(info["url"])
        media.raise_for_status()
        return media.content, info.get("mime_type", "")


# ---------------------------------------------------------------------------
# Channel
# ---------------------------------------------------------------------------

class WhatsAppChannel:
    def __init__(self, services, client: WhatsAppSender):
        self.s = services
        self.client = client

    # -- sending helpers ----------------------------------------------------
    async def _send(self, payload: dict) -> None:
        try:
            await self.client.send(payload)
        except Exception as exc:  # never let a send failure break the webhook
            log.error("WhatsApp send error: %s", exc)

    async def send_text(self, to: str, text: str) -> None:
        for start in range(0, max(len(text), 1), MAX_TEXT):
            await self._send({"to": to, "type": "text", "text": {"body": text[start:start + MAX_TEXT], "preview_url": False}})

    async def send_choices(self, to: str, body: str, options: list[tuple[str, str]], lang: str,
                           list_button: str | None = None) -> None:
        """Up to 3 options -> reply buttons; more -> a list (max 10)."""
        if len(body) > MAX_INTERACTIVE_BODY:
            await self.send_text(to, body)
            body = "👇"
        if len(options) <= 3 and list_button is None:
            action = {"buttons": [{"type": "reply", "reply": {"id": oid, "title": clip(title, 20)}} for oid, title in options]}
            interactive = {"type": "button", "body": {"text": body}, "action": action}
        else:
            rows = [{"id": oid, "title": clip(title, 24)} for oid, title in options[:10]]
            interactive = {"type": "list", "body": {"text": body},
                           "action": {"button": clip(list_button or w("options_btn", lang), 20),
                                      "sections": [{"title": clip(w("options_btn", lang), 24), "rows": rows}]}}
        await self._send({"to": to, "type": "interactive", "interactive": interactive})

    async def _log(self, conv: dict, role: str, text: str) -> None:
        await self.s.chat._add(conv["_id"], role, text, kind="wa_booking")

    # -- webhook entry ----------------------------------------------------------
    async def handle_payload(self, payload: dict) -> None:
        for entry in payload.get("entry") or []:
            for change in entry.get("changes") or []:
                value = change.get("value") or {}
                for msg in value.get("messages") or []:
                    try:
                        await self.handle_message(msg)
                    except Exception:
                        log.exception("WhatsApp message handling failed")
                        frm = msg.get("from")
                        if frm:
                            await self.send_text(frm, t("ai_down", "en"))

    async def _conversation(self, wa_id: str) -> tuple[dict, bool]:
        conv = await self.s.store.find_conversation_by_wa(wa_id)
        if conv:
            return conv, False
        conv, _, _ = await self.s.chat.create_conversation("en")
        await self.s.store.update_conversation(conv["_id"], {"wa_id": wa_id, "channel": "whatsapp"})
        return await self.s.store.get_conversation(conv["_id"]), True

    async def handle_message(self, msg: dict) -> None:
        msg_id, wa_id = msg.get("id"), msg.get("from")
        if not msg_id or not wa_id or not await self.s.store.mark_processed(msg_id):
            return  # malformed or a duplicate delivery (Meta retries webhooks)
        conv, is_new = await self._conversation(wa_id)
        kind = msg.get("type")
        text, reply_id, image = "", None, None
        if kind == "text":
            text = (msg.get("text") or {}).get("body", "")
        elif kind == "interactive":
            inter = msg.get("interactive") or {}
            chosen = inter.get("button_reply") or inter.get("list_reply") or {}
            reply_id, text = chosen.get("id"), chosen.get("title", "")
        elif kind == "button":  # template quick-reply buttons
            reply_id, text = (msg.get("button") or {}).get("payload"), (msg.get("button") or {}).get("text", "")
        elif kind == "image":
            image = msg.get("image") or {}
            text = image.get("caption", "")
        text = text.strip()[: self.s.settings.max_message_chars]

        if is_new and text:
            lang = detect_language(text, "en")
            await self.s.store.update_conversation(conv["_id"], {"language": lang})
            conv["language"] = lang
        lang = conv.get("language", "en")
        if is_new:
            await self.send_text(wa_id, t("welcome", lang))
        if kind not in ("text", "interactive", "button", "image"):
            await self.send_text(wa_id, w("unsupported", lang))
            return

        booking = conv.get("wa_booking")
        if booking:
            if text and detect_emergency(text):
                await self._clear_booking(conv)  # emergencies always win
            elif image is None:
                await self._booking_step(conv, wa_id, text, reply_id)
                return

        image_id = None
        if image is not None:
            image_id = await self._store_image(conv, wa_id, image.get("id"))
            if image_id is None:
                return
        action = reply_id[3:] if reply_id and reply_id.startswith("qr:") else None
        if reply_id and reply_id.startswith("bk:") and not booking:
            action, text = "book", text or "book"  # stale booking button: restart booking
        if not text and not image_id and not action:
            await self.send_text(wa_id, w("unsupported", lang))
            return
        messages = await self.s.chat.handle(conv, text, image_id, action)
        conv = await self.s.store.get_conversation(conv["_id"])
        lang = conv.get("language", lang)
        for m in messages[1:]:
            if m.get("ui") and m["ui"].get("type") == "booking_form":
                await self._start_booking(conv, wa_id, (m["ui"].get("prefill") or {}))
                continue
            await self._send_assistant(wa_id, m, lang)

    async def _send_assistant(self, wa_id: str, m: dict, lang: str) -> None:
        options = []
        for q in m.get("quick_replies") or []:
            if q["action"] == "call":
                continue  # numbers are already in the text and are tappable in WhatsApp
            label = w("qr_book", lang) if q["action"] == "book" else q["label"]
            options.append((f"qr:{q['action']}", label))
        if options:
            await self.send_choices(wa_id, m["text"], options, lang)
        else:
            await self.send_text(wa_id, m["text"])

    async def _store_image(self, conv: dict, wa_id: str, media_id: str | None) -> str | None:
        lang = conv.get("language", "en")
        mb = self.s.settings.max_upload_bytes // (1024 * 1024)
        try:
            if not media_id:
                raise ImageValidationError("empty", "no media id")
            data, mime = await self.client.download_media(media_id)
            info = validate_image(data, mime or None, self.s.settings.max_upload_bytes)
        except Exception as exc:
            log.warning("WhatsApp image rejected: %s", exc)
            await self.send_text(wa_id, t("photo_invalid", lang, mb=mb))
            return None
        import uuid

        from .chat import now
        image_id = uuid.uuid4().hex
        key = f"conversations/{conv['_id']}/{image_id}.{info.extension}"
        await self.s.storage.put(key, data, info.content_type)
        await self.s.store.add_image({"_id": image_id, "conversation_id": conv["_id"], "key": key,
                                      "storage": self.s.storage.kind, "content_type": info.content_type, "size": info.size,
                                      "width": info.width, "height": info.height, "original_name": f"whatsapp:{media_id}",
                                      "created_at": now()})
        return image_id

    # -- guided booking -----------------------------------------------------------
    async def _save_booking(self, conv: dict, state: dict | None) -> None:
        await self.s.store.update_conversation(conv["_id"], {"wa_booking": state})
        conv["wa_booking"] = state

    async def _clear_booking(self, conv: dict) -> None:
        await self._save_booking(conv, None)

    async def _start_booking(self, conv: dict, wa_id: str, prefill: dict) -> None:
        await self._save_booking(conv, {"step": "name", "details": dict(prefill)})
        await self._prompt(conv, wa_id)

    async def _prompt(self, conv: dict, wa_id: str, prefix: str | None = None) -> None:
        state, lang = conv["wa_booking"], conv.get("language", "en")
        step = state["step"]
        lead = (prefix + "\n\n") if prefix else ""
        if step == "name":
            await self.send_text(wa_id, lead + w("ask_name", lang))
        elif step == "phone":
            await self.send_choices(wa_id, lead + w("ask_phone", lang), [("bk:usewa", w("use_this", lang))], lang)
        elif step == "pet":
            await self.send_text(wa_id, lead + w("ask_pet", lang))
        elif step == "species":
            opts = [(f"bk:sp:{v}", labels.get(lang, labels["en"])) for v, labels in SPECIES_BUTTONS]
            await self.send_choices(wa_id, lead + w("ask_species", lang), opts, lang)
        elif step == "age":
            await self.send_choices(wa_id, lead + w("ask_age", lang), [("bk:skip", w("skip", lang))], lang)
        elif step == "reason":
            await self.send_text(wa_id, lead + w("ask_reason", lang))
        elif step == "date":
            days = [d for d in (await self.s.booking.availability())["days"] if d["available"]]
            if not days:
                await self._clear_booking(conv)
                from .ai import contacts
                await self.send_text(wa_id, lead + w("no_slots", lang) + "\n\n" + contacts(self.s.chat.clinic, lang))
                return
            opts = [(f"bk:date:{d['date']}", d["label"].rsplit(" ", 1)[0]) for d in days]
            await self.send_choices(wa_id, lead + w("pick_date", lang), opts, lang, list_button=w("dates_btn", lang))
        elif step == "time":
            day = await self._day(state.get("date"))
            if not day or not day["slots"]:
                state.update(step="date", date=None)
                await self._save_booking(conv, state)
                await self._prompt(conv, wa_id, prefix)
                return
            opts = [(f"bk:slot:{s['slot_id']}", s["time"]) for s in day["slots"]]
            await self.send_choices(wa_id, lead + w("pick_time", lang, date=day["label"]), opts, lang,
                                    list_button=w("times_btn", lang))
        elif step == "confirm":
            d = state["details"]
            day = await self._day(state["date"])
            slot = next((s for s in (day or {}).get("slots", []) if s["slot_id"] == state["slot_id"]), None)
            if slot is None:  # taken in the meantime: show what is still open
                state.update(step="time", slot_id=None)
                await self._save_booking(conv, state)
                await self._prompt(conv, wa_id, w("taken", conv.get("language", "en")))
                return
            summary = "\n".join([
                f"*{w('s_owner', lang)}:* {d['owner_name']}", f"*{w('s_phone', lang)}:* {d['owner_phone']}",
                f"*{w('s_pet', lang)}:* {d['pet_name']} ({d['animal_species']}{', ' + d['pet_age'] if d.get('pet_age') else ''})",
                f"*{w('s_reason', lang)}:* {d['appointment_reason']}", f"*{w('s_when', lang)}:* {day['label']}, {slot['time']}",
            ])
            await self.send_choices(wa_id, lead + w("confirm_q", lang, summary=summary),
                                    [("bk:confirm", w("confirm", lang)), ("bk:change", w("change", lang)),
                                     ("bk:cancel", w("cancel", lang))], lang)

    async def _day(self, iso: str | None) -> dict | None:
        if not iso:
            return None
        return next((d for d in (await self.s.booking.availability())["days"] if d["date"] == iso), None)

    async def _booking_step(self, conv: dict, wa_id: str, text: str, reply_id: str | None) -> None:
        state, lang = conv["wa_booking"], conv.get("language", "en")
        details, step = state["details"], state["step"]
        await self._log(conv, "user", text)
        if reply_id == "bk:cancel" or (not reply_id and CANCEL_WORDS.match(text or "")):
            await self._clear_booking(conv)
            await self.send_text(wa_id, w("cancelled", lang))
            return
        error = None

        def take_text(min_len: int, max_len: int) -> str | None:
            value = re.sub(r"\s+", " ", text or "").strip()
            return value[:max_len] if len(value) >= min_len and not reply_id else None

        if step == "name":
            value = take_text(2, 80)
            if value and re.search(r"[^\W\d_]", value):
                details["owner_name"], state["step"] = value, "phone"
            else:
                error = w("bad_name", lang)
        elif step == "phone":
            phone = normalize_phone("+" + wa_id) if reply_id == "bk:usewa" else normalize_phone(text)
            if phone:
                details["owner_phone"], state["step"] = phone, "pet"
            else:
                error = w("bad_phone", lang)
        elif step == "pet":
            value = take_text(1, 60)
            if value:
                details["pet_name"] = value
                state["step"] = "age" if details.get("animal_species") else "species"
            else:
                error = w("bad_text", lang)
        elif step == "species":
            value = reply_id[6:] if reply_id and reply_id.startswith("bk:sp:") else take_text(2, 40)
            if value:
                details["animal_species"], state["step"] = value, "age"
            else:
                error = w("bad_text", lang)
        elif step == "age":
            if reply_id == "bk:skip":
                details["pet_age"], state["step"] = None, "reason"
            elif value := take_text(1, 30):
                details["pet_age"], state["step"] = value, "reason"
            else:
                error = w("bad_text", lang)
        elif step == "reason":
            value = take_text(3, 500)
            if value:
                details["appointment_reason"], state["step"] = value, "date"
            else:
                error = w("bad_text", lang)
        elif step == "date":
            if reply_id and reply_id.startswith("bk:date:") and await self._day(reply_id[8:]):
                state.update(date=reply_id[8:], step="time")
            else:
                error = w("choose_list", lang)
        elif step == "time":
            if reply_id and reply_id.startswith("bk:slot:"):
                state.update(slot_id=reply_id[8:], step="confirm")
            else:
                error = w("choose_list", lang)
        elif step == "confirm":
            if reply_id == "bk:change":
                state.update(step="time", slot_id=None)
            elif reply_id == "bk:confirm":
                await self._finish(conv, wa_id, state)
                return
            else:
                error = w("choose_list", lang)
        await self._save_booking(conv, state)
        await self._prompt(conv, wa_id, error)

    async def _finish(self, conv: dict, wa_id: str, state: dict) -> None:
        d = state["details"]
        try:
            req = BookingRequest(owner_name=d["owner_name"], owner_phone=d["owner_phone"], pet_name=d["pet_name"],
                                 animal_species=d["animal_species"], pet_age=d.get("pet_age"),
                                 appointment_reason=d["appointment_reason"], slot_id=state["slot_id"],
                                 conversation_id=conv["_id"])
            booking = await self.s.booking.book(req)
        except BookingError as exc:
            if exc.code == "slot_taken":
                state.update(step="time", slot_id=None)
                await self._save_booking(conv, state)
                await self._prompt(conv, wa_id, w("taken", conv.get("language", "en")))
            else:
                await self.send_text(wa_id, t("ai_down", conv.get("language", "en")) if exc.status >= 500 else exc.message)
            return
        except Exception as exc:  # validation problems: restart details collection
            log.warning("WhatsApp booking invalid: %s", exc)
            await self._save_booking(conv, {"step": "name", "details": {}})
            await self._prompt(conv, wa_id, w("bad_text", conv.get("language", "en")))
            return
        await self._clear_booking(conv)
        message = await self.s.chat.add_booking_confirmation(conv, booking)
        await self.send_text(wa_id, message["text"])

