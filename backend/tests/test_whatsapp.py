"""WhatsApp Cloud API channel: webhook security and the full workflow v2 over
WhatsApp, using Meta-format payloads and a fake Cloud API client."""
import hashlib
import hmac
import itertools
import json

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.images import LocalPrivateStorage
from app.main import create_app
from app.store import MemoryStore
from app.texts import T
from tests.conftest import make_image

SECRET, VERIFY = "app-secret", "verify-me"
OWNER = "919876543210"
_ids = itertools.count(1)


class FakeCloudAPI:
    def __init__(self):
        self.sent: list[dict] = []
        self.media: dict[str, tuple[bytes, str]] = {}
        self.fail = False

    async def send(self, payload):
        if self.fail:
            raise RuntimeError("Graph API down")
        self.sent.append(payload)

    async def download_media(self, media_id):
        if media_id not in self.media:
            raise RuntimeError("media not found")
        return self.media[media_id]

    # helpers
    def texts(self):
        out = []
        for p in self.sent:
            if p["type"] == "text":
                out.append(p["text"]["body"])
            else:
                out.append(p["interactive"]["body"]["text"])
        return out

    def last(self):
        return self.sent[-1]

    def option_ids(self, payload=None):
        inter = (payload or self.last()).get("interactive")
        if not inter:
            return []
        if inter["type"] == "button":
            return [b["reply"]["id"] for b in inter["action"]["buttons"]]
        return [r["id"] for sec in inter["action"]["sections"] for r in sec["rows"]]


@pytest.fixture
def wa(tmp_path):
    settings = Settings(ai_mode="offline", booking_now="2026-12-01T09:00:00+05:30", local_upload_dir=tmp_path / "up", frontend_dist=tmp_path / "x",
                        whatsapp_access_token="token", whatsapp_phone_number_id="12345",
                        whatsapp_verify_token=VERIFY, whatsapp_app_secret=SECRET, admin_api_key="k")
    store, api = MemoryStore(), FakeCloudAPI()
    app = create_app(settings, store=store, storage=LocalPrivateStorage(settings.local_upload_dir), whatsapp_client=api)
    with TestClient(app) as client:
        yield client, api, store


def envelope(*messages, statuses=None):
    value = {"messaging_product": "whatsapp", "metadata": {"phone_number_id": "12345"},
             "contacts": [{"wa_id": OWNER, "profile": {"name": "Asha"}}], "messages": list(messages)}
    if statuses:
        value["statuses"] = statuses
    return {"object": "whatsapp_business_account", "entry": [{"id": "WABA", "changes": [{"field": "messages", "value": value}]}]}


def text_msg(body, sender=OWNER, msg_id=None):
    return {"from": sender, "id": msg_id or f"wamid.{next(_ids)}", "timestamp": "1765260000", "type": "text", "text": {"body": body}}


def reply_msg(reply_id, title="", sender=OWNER, kind="button_reply"):
    return {"from": sender, "id": f"wamid.{next(_ids)}", "type": "interactive",
            "interactive": {"type": kind, kind: {"id": reply_id, "title": title}}}


def post(client, payload, secret=SECRET, signed=True):
    body = json.dumps(payload).encode()
    headers = {"Content-Type": "application/json"}
    if signed:
        headers["X-Hub-Signature-256"] = "sha256=" + hmac.new(secret.encode(), body, hashlib.sha256).hexdigest()
    return client.post("/api/whatsapp/webhook", content=body, headers=headers)


def say(client, api, *messages):
    before = len(api.sent)
    r = post(client, envelope(*messages))
    assert r.status_code == 200, r.text
    return api.sent[before:]


# ------------------------------------------------------------------ security
def test_verification_handshake(wa):
    client, _, _ = wa
    ok = client.get("/api/whatsapp/webhook", params={"hub.mode": "subscribe", "hub.verify_token": VERIFY, "hub.challenge": "1158201444"})
    assert ok.status_code == 200 and ok.text == "1158201444"
    bad = client.get("/api/whatsapp/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "wrong", "hub.challenge": "x"})
    assert bad.status_code == 403


def test_rejects_unsigned_or_forged_requests(wa):
    client, api, _ = wa
    assert post(client, envelope(text_msg("hi")), signed=False).status_code == 403
    assert post(client, envelope(text_msg("hi")), secret="attacker").status_code == 403
    assert api.sent == []


def test_disabled_without_configuration(client):
    assert client.get("/api/health").json()["whatsapp"] == "disabled"
    assert client.post("/api/whatsapp/webhook", json={}).status_code == 404
    assert client.get("/api/whatsapp/webhook", params={"hub.mode": "subscribe", "hub.verify_token": "", "hub.challenge": "1"}).status_code == 403


def test_health_reports_enabled(wa):
    client, _, _ = wa
    assert client.get("/api/health").json()["whatsapp"] == "enabled"


# ------------------------------------------------------------------ conversation
def test_first_message_gets_welcome_then_answer(wa):
    client, api, store = wa
    sent = say(client, api, text_msg("My dog keeps scratching his ears"))
    assert sent[0]["to"] == OWNER and sent[0]["text"]["body"] == T["welcome"]["en"]
    assert sent[1]["text"]["body"].endswith("?")  # first follow-up question
    conv = next(iter(store.conversations.values()))
    assert conv["wa_id"] == OWNER and conv["channel"] == "whatsapp"


def test_same_number_continues_same_conversation_and_limit(wa):
    client, api, store = wa
    say(client, api, text_msg("My dog keeps scratching his ears"))
    say(client, api, text_msg("3 years old"))
    sent = say(client, api, text_msg("since 4 days"))
    assert len(store.conversations) == 1
    assessment = sent[-1]
    assert assessment["type"] == "interactive" and assessment["interactive"]["type"] == "list"  # 4 options -> list
    assert "What I understand" in assessment["interactive"]["body"]["text"] or "What I understand" in api.texts()[-2]
    assert api.option_ids(assessment) == ["qr:book", "qr:same_problem", "qr:new_problem", "qr:another_pet"]
    titles = [r["title"] for r in assessment["interactive"]["action"]["sections"][0]["rows"]]
    assert all(len(x) <= 24 for x in titles)


def test_duplicate_delivery_processed_once(wa):
    client, api, _ = wa
    msg = text_msg("hello", msg_id="wamid.dup")
    say(client, api, msg)
    count = len(api.sent)
    say(client, api, msg)
    assert len(api.sent) == count


def test_emergency_over_whatsapp(wa):
    client, api, _ = wa
    sent = say(client, api, text_msg("my cat ate rat poison"))
    body = sent[-1]["text"]["body"]
    assert body.startswith(T["emergency"]["en"]) and "+91 96185 87722" in body


@pytest.mark.parametrize("text,lang", [("मेरा कुत्ता उल्टी कर रहा है", "hi"), ("నా కుక్క వాంతి చేసుకుంటోంది", "te"), ("আমার কুকুর বমি করছে", "bn")])
def test_languages_over_whatsapp(wa, text, lang):
    client, api, _ = wa
    sent = say(client, api, text_msg(text))
    assert sent[0]["text"]["body"] == T["welcome"][lang]
    assert sent[1]["text"]["body"] in (T["q_duration"][lang], T["q_species_age"][lang])


def test_unknown_question_has_no_invented_answer(wa):
    client, api, _ = wa
    sent = say(client, api, text_msg("what are your opening hours on Sunday?"))
    assert sent[-1]["text"]["body"].startswith("I'm sorry, I can't confirm that")


def test_unsupported_message_type(wa):
    client, api, _ = wa
    sent = say(client, api, {"from": OWNER, "id": "wamid.voice", "type": "audio", "audio": {"id": "a1"}})
    assert "I can read text messages and pet photos" in sent[-1]["text"]["body"]


def test_status_updates_are_ignored(wa):
    client, api, _ = wa
    r = post(client, envelope(statuses=[{"id": "wamid.1", "status": "delivered"}]))
    assert r.status_code == 200 and api.sent == []


def test_send_failure_never_breaks_webhook(wa):
    client, api, store = wa
    api.fail = True
    assert post(client, envelope(text_msg("my dog is limping"))).status_code == 200
    assert len(store.messages) >= 2  # still recorded in the conversation


def test_garbage_payloads_are_safe(wa):
    client, api, _ = wa
    for payload in ({}, {"entry": None}, {"entry": [{"changes": [{"value": {"messages": [{"type": "text"}]}}]}]}):
        assert post(client, payload).status_code == 200
    body = b"not json"
    sig = "sha256=" + hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    assert client.post("/api/whatsapp/webhook", content=body, headers={"X-Hub-Signature-256": sig}).status_code == 400


# ------------------------------------------------------------------ photos
def test_photo_is_downloaded_validated_and_stored(wa):
    client, api, store = wa
    api.media["m1"] = (make_image("JPEG"), "image/jpeg")
    sent = say(client, api, {"from": OWNER, "id": "wamid.img1", "type": "image",
                             "image": {"id": "m1", "mime_type": "image/jpeg", "caption": "red patch on my dog's skin"}})
    assert sent[-1]["text"]["body"].startswith(T["photo_note"]["en"])
    assert len(store.images) == 1 and next(iter(store.images.values()))["original_name"] == "whatsapp:m1"


def test_bad_photo_rejected(wa):
    client, api, store = wa
    api.media["m2"] = (b"%PDF-1.4 nope", "image/jpeg")
    sent = say(client, api, {"from": OWNER, "id": "wamid.img2", "type": "image", "image": {"id": "m2"}})
    assert sent[-1]["text"]["body"] == T["photo_invalid"]["en"].format(mb=5)
    assert store.images == {}


# ------------------------------------------------------------------ booking
def book_until_confirm(client, api, slot="PRN-102", date="2026-12-10"):
    say(client, api, text_msg("I want to book an appointment"))
    assert "What is your name" in api.texts()[-1]
    say(client, api, text_msg("Asha Rao"))
    assert api.option_ids() == ["bk:usewa"]
    say(client, api, reply_msg("bk:usewa", "Use this number"))
    say(client, api, text_msg("Bruno"))
    assert api.option_ids() == ["bk:sp:Dog", "bk:sp:Cat", "bk:sp:Bird"]
    say(client, api, reply_msg("bk:sp:Dog", "Dog"))
    say(client, api, reply_msg("bk:skip", "Skip"))
    say(client, api, text_msg("Itchy ears"))
    assert api.last()["interactive"]["type"] == "list" and f"bk:date:{date}" in api.option_ids()
    assert "bk:date:2026-12-13" not in api.option_ids()  # Sunday is not configured
    say(client, api, reply_msg(f"bk:date:{date}", kind="list_reply"))
    assert f"bk:slot:{slot}" in api.option_ids()
    say(client, api, reply_msg(f"bk:slot:{slot}", kind="list_reply"))
    assert api.option_ids() == ["bk:confirm", "bk:change", "bk:cancel"]


def test_full_booking_over_whatsapp(wa):
    client, api, store = wa
    book_until_confirm(client, api)
    summary = api.texts()[-1]
    assert "Asha Rao" in summary and "+91 98765 43210" in summary and "Thursday, 10 December 2026, 10:00 AM" in summary
    sent = say(client, api, reply_msg("bk:confirm", "Confirm"))
    confirmation = sent[-1]["text"]["body"]
    assert confirmation.startswith("Your appointment has been booked successfully!")
    booking = next(iter(store.bookings.values()))
    assert booking["appointment_id"] in confirmation and booking["slot_id"] == "PRN-102"
    assert booking["owner_phone"] == "+91 98765 43210" and booking["pet_age"] is None
    assert "PRN-102" not in client.get("/api/calendar/availability").text  # web users can't take it either
    assert next(iter(store.conversations.values()))["wa_booking"] is None


def test_invalid_inputs_are_re_asked(wa):
    client, api, _ = wa
    say(client, api, text_msg("book appointment"))
    say(client, api, text_msg("1"))
    assert "at least 2 letters" in api.texts()[-1]
    say(client, api, text_msg("Asha"))
    say(client, api, text_msg("12345"))
    assert "valid phone number" in api.texts()[-1]
    say(client, api, text_msg("+91 91234 56789"))
    assert "pet's name" in api.texts()[-1]
    for msg in (text_msg("Kiwi"), text_msg("parrot"), text_msg("2 years"), text_msg("DNA sexing")):
        say(client, api, msg)
    say(client, api, text_msg("tomorrow please"))  # free text instead of choosing
    assert "choose one of the options" in api.texts()[-1]


def test_slot_taken_during_whatsapp_booking(wa):
    client, api, store = wa
    book_until_confirm(client, api, slot="PRN-103")
    # a web user books the same slot first
    conv = client.post("/api/conversations", json={}).json()
    r = client.post("/api/bookings", headers={"X-Session-Token": conv["session_token"]}, json={
        "owner_name": "Ravi", "owner_phone": "9123456789", "pet_name": "Tom", "animal_species": "Cat",
        "appointment_reason": "Check-up", "slot_id": "PRN-103", "conversation_id": conv["conversation_id"]})
    assert r.status_code == 201
    say(client, api, reply_msg("bk:confirm", "Confirm"))
    assert "just booked by someone else" in api.texts()[-1]
    assert "bk:slot:PRN-103" not in api.option_ids() and "bk:slot:PRN-104" in api.option_ids()
    say(client, api, reply_msg("bk:slot:PRN-104", kind="list_reply"))
    sent = say(client, api, reply_msg("bk:confirm"))
    assert "02:30 PM" in sent[-1]["text"]["body"]
    assert len(store.bookings) == 2


def test_cancel_and_emergency_during_booking(wa):
    client, api, store = wa
    say(client, api, text_msg("book appointment"))
    say(client, api, text_msg("cancel"))
    assert "cancelled this booking" in api.texts()[-1]
    say(client, api, text_msg("book appointment"))
    sent = say(client, api, text_msg("wait, my dog just collapsed"))
    assert sent[-1]["text"]["body"].startswith(T["emergency"]["en"])
    assert next(iter(store.conversations.values()))["wa_booking"] is None


def test_booking_from_assessment_button_prefills_species(wa):
    client, api, store = wa
    for text in ("my cat has been vomiting", "2 years", "since yesterday"):
        say(client, api, text_msg(text))
    say(client, api, reply_msg("qr:book", "Book appointment", kind="list_reply"))
    state = next(iter(store.conversations.values()))["wa_booking"]
    assert state["details"]["animal_species"] == "Cat"
    say(client, api, text_msg("Meera"))
    say(client, api, reply_msg("bk:usewa"))
    say(client, api, text_msg("Tom"))
    assert "How old is your pet" in api.texts()[-1]  # species question skipped


def test_telugu_booking_prompts(wa):
    client, api, _ = wa
    say(client, api, text_msg("నాకు అపాయింట్‌మెంట్ బుక్ చేయాలి"))
    assert api.texts()[-1] == "మీ అపాయింట్‌మెంట్ బుక్ చేద్దాం. మీ పేరు ఏమిటి?"
