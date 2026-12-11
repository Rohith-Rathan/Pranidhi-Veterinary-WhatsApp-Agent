"""Conversation workflow v2 through the HTTP API (offline responder)."""
import re

import pytest
from fastapi.testclient import TestClient

from app.ai import AIUnavailable
from app.images import LocalPrivateStorage
from app.main import create_app
from app.texts import T
from tests.conftest import Chat

CONTACT = "+91 96185 87722"


def test_health_and_config(client):
    h = client.get("/api/health").json()
    assert h == {"status": "ok", "ai": "offline", "store": "memory", "database_reachable": True,
                 "storage": "local", "calendar_slots": 29, "whatsapp": "disabled"}
    cfg = client.get("/api/config").json()
    assert cfg["clinic"]["phone_primary"] == CONTACT
    assert [l["code"] for l in cfg["languages"]] == ["en", "hi", "te", "bn"]
    assert cfg["max_upload_mb"] == 5


def test_chat_opens_with_welcome_and_no_mandatory_steps(client):
    chat = Chat(client)
    assert len(chat.welcome) == 1
    assert chat.welcome[0]["text"] == T["welcome"]["en"]
    assert chat.welcome[0]["quick_replies"] == []  # no language / privacy step to complete
    assert chat.reply("hello")["role"] == "assistant"  # can chat immediately


@pytest.mark.parametrize("lang", ["hi", "te", "bn"])
def test_welcome_uses_browser_language(client, lang):
    assert Chat(client, lang).welcome[0]["text"] == T["welcome"][lang]


def test_health_concern_max_two_followups_then_assessment(chat):
    first = chat.reply("My dog keeps scratching his ears")
    assert first["kind"] == "text" and first["text"].endswith("?")
    second = chat.reply("about 3 years old")
    assert second["kind"] == "text" and second["text"].endswith("?")
    third = chat.reply("it is all over, with some redness")
    assert third["kind"] == "assessment"
    for heading in ("What I understand", "What may be happening", "What to watch for", "Next step"):
        assert heading in third["text"]
    assert "not a veterinarian" in third["text"] and "not a diagnosis" in third["text"]
    assert [q["action"] for q in third["quick_replies"]] == ["book", "same_problem", "new_problem", "another_pet"]
    # Same problem continues: the question count is NOT reset, so no more questions.
    again = chat.reply("he is still scratching his ears a lot")
    assert again["kind"] == "assessment"


def test_followup_limit_is_persisted_in_backend(chat, store):
    chat.reply("my cat has diarrhoea")
    chat.reply("2 years")
    chat.reply("yes she drinks water")
    enquiry = store.conversations[chat.id]["enquiry"]
    assert enquiry["followups_asked"] == 2
    assert enquiry["topic"] == "digestive"


def test_followups_skip_what_owner_already_said(chat):
    first = chat.reply("My 4 year old dog has been limping since 3 days")
    assert first["text"] == T["q_duration"]["en"] or "leg" in first["text"]  # never re-asks species/age
    assert "what kind of animal" not in first["text"].lower()


def test_new_problem_starts_fresh_count(chat, store):
    chat.reply("My dog keeps scratching")
    chat.reply("2 years")
    chat.reply("since a week")
    assert store.conversations[chat.id]["enquiry"]["followups_asked"] == 2
    reply = chat.reply("A new problem", action="new_problem")
    assert reply["text"] == T["new_enquiry"]["en"]
    enquiry = store.conversations[chat.id]["enquiry"]
    assert enquiry["followups_asked"] == 0 and enquiry["pet"].get("species") == "dog"  # same pet kept
    q = chat.reply("now he is vomiting")
    assert q["text"].endswith("?")


def test_another_pet_resets_pet_details(chat, store):
    chat.reply("my dog is limping")
    chat.reply("Another pet", action="another_pet")
    assert store.conversations[chat.id]["enquiry"]["pet"] == {}


def test_different_topic_after_assessment_is_new_enquiry(chat, store):
    for text in ("my dog is limping", "2 years", "since yesterday"):
        chat.reply(text)
    first_id = store.conversations[chat.id]["enquiry"]["id"]
    chat.reply("also he has diarrhoea")
    enquiry = store.conversations[chat.id]["enquiry"]
    assert enquiry["id"] != first_id and enquiry["topic"] == "digestive" and enquiry["followups_asked"] == 1


def test_answer_to_followup_stays_in_same_enquiry(chat, store):
    chat.reply("my cat seems unwell")  # general topic
    chat.reply("cat, 5 years")
    enquiry = store.conversations[chat.id]["enquiry"]
    chat.reply("she is not eating much")  # digestive words, but it answers our question
    assert store.conversations[chat.id]["enquiry"]["id"] == enquiry["id"]


def test_emergency_first_no_questions(chat):
    m = chat.reply("my dog ate rat poison what should I do")
    assert m["kind"] == "emergency"
    assert "Please seek veterinary care immediately" in m["text"]
    assert CONTACT in m["text"] and "+91 95738 77272" in m["text"]
    assert "?" not in m["text"].split("\n")[0]  # no routine question
    assert "do not try to make your pet vomit" in m["text"]
    assert m["quick_replies"][0]["action"] == "call" and m["quick_replies"][0]["value"] == "tel:+919618587722"


def test_emergency_overrides_pending_followup_and_booking(chat):
    chat.reply("my dog is limping")
    m = chat.reply("now he collapsed and is not responding")
    assert m["kind"] == "emergency"
    m = chat.reply("he's having a seizure", action="book")  # emergency wins even over a booking action
    assert m["kind"] == "emergency"


@pytest.mark.parametrize("text,lang", [
    ("मेरे कुत्ते को सांस लेने में तकलीफ है", "hi"),
    ("నా కుక్క విషం తిన్నది", "te"),
    ("আমার বিড়াল অজ্ঞান হয়ে গেছে", "bn"),
])
def test_emergency_in_owner_language(client, text, lang):
    chat = Chat(client)
    body = chat.send(text)
    assert body["language"] == lang
    assert body["messages"][-1]["text"].startswith(T["emergency"][lang])


def test_emergency_reminder_in_followup_assessments(chat):
    chat.reply("my dog was hit by a car")
    for text in ("he is limping now", "3 years", "since this morning"):
        m = chat.reply(text)
    assert m["kind"] == "assessment"
    assert T["emergency_reminder"]["en"] in m["text"]


@pytest.mark.parametrize("text,lang", [
    ("मेरा कुत्ता उल्टी कर रहा है", "hi"),
    ("నా కుక్క వాంతి చేసుకుంటోంది", "te"),
    ("আমার কুকুর বমি করছে", "bn"),
])
def test_replies_in_detected_language(client, text, lang):
    chat = Chat(client)
    body = chat.send(text)
    assert body["language"] == lang
    reply = body["messages"][-1]["text"]
    assert reply in (T["q_duration"][lang], T["q_species_age"][lang])


def test_language_continuity_with_english_terms(client):
    chat = Chat(client, "te")
    chat.send("నా చిలుకకు ఈకలు రాలుతున్నాయి")
    body = chat.send("PBFD test గురించి చెప్పండి")
    assert body["language"] == "te"
    assert "PBFD" in body["messages"][-1]["text"]


def test_manual_language_persists(chat, client):
    r = client.put(f"/api/conversations/{chat.id}/language", json={"mode": "bn"}, headers=chat.headers)
    assert r.json() == {"language": "bn", "language_mode": "bn"}
    body = chat.send("My dog keeps scratching his ears")  # English text, Bengali chosen
    assert body["language"] == "bn"
    assert body["messages"][-1]["text"] in (T["q_duration"]["bn"], T["q_species_age"]["bn"])
    convo = client.get(f"/api/conversations/{chat.id}", headers=chat.headers).json()
    assert convo["language_mode"] == "bn"
    client.put(f"/api/conversations/{chat.id}/language", json={"mode": "auto"}, headers=chat.headers)
    assert chat.send("What is DNA sexing for birds?")["language"] == "en"
    assert client.put(f"/api/conversations/{chat.id}/language", json={"mode": "fr"}, headers=chat.headers).status_code == 400


def test_booking_entry_from_text_and_quick_reply(chat):
    m = chat.reply("I want to book an appointment")
    assert m["kind"] == "booking_form" and m["ui"]["type"] == "booking_form"
    chat.reply("my cat keeps vomiting")
    m = chat.reply("Book an appointment", action="book")
    assert m["ui"]["prefill"] == {"animal_species": "Cat"}
    assert not re.search(r"\d{1,2}:\d{2}", m["text"])  # never lists times; slots come from the calendar API


def test_product_question_never_invents_price(chat):
    m = chat.reply("Do you sell bird harnesses? what is the price?")
    assert "harness" in m["text"].lower()
    assert "I don't have confirmed prices" in m["text"] and CONTACT in m["text"]
    assert "₹" not in m["text"] and "Rs" not in m["text"]
    assert "which bird species" in m["text"].lower()


def test_product_list_when_unspecified(chat):
    m = chat.reply("What products do you have?")
    assert "incubators" in m["text"] and "seed mixes" in m["text"]


def test_diagnostic_at_most_two_tests_and_vet_decides(chat):
    m = chat.reply("Tell me about DNA sexing, PBFD and PCR tests")
    text = m["text"]
    mentioned = sum(name in text for name in ("DNA sexing", "PBFD", "PCR-based"))
    assert mentioned <= 2
    assert "veterinarian decides whether a test is needed" in text
    assert "price" in text and CONTACT in text
    assert m["quick_replies"][0]["action"] == "book"


def test_unknown_question_not_invented(chat):
    m = chat.reply("What are your opening hours on Sunday?")
    assert m["text"].startswith("I'm sorry, I can't confirm that")
    assert CONTACT in m["text"]
    assert "AM" not in m["text"] and "PM" not in m["text"]


def test_clinic_question_during_followup_is_not_an_answer(chat, store):
    chat.reply("my dog is vomiting")
    m = chat.reply("how much does a consultation cost?")
    assert m["text"].startswith("I'm sorry, I can't confirm that")
    assert store.conversations[chat.id]["enquiry"]["followups_asked"] == 1


def test_conversation_persistence(client, chat):
    chat.reply("my dog is limping")
    chat.reply("4 years")
    convo = client.get(f"/api/conversations/{chat.id}", headers=chat.headers).json()
    roles = [m["role"] for m in convo["messages"]]
    assert roles == ["assistant", "user", "assistant", "user", "assistant"]
    assert convo["messages"][1]["text"] == "my dog is limping"


def test_conversation_access_requires_token(client, chat):
    assert client.get(f"/api/conversations/{chat.id}").status_code == 404
    assert client.get(f"/api/conversations/{chat.id}", headers={"X-Session-Token": "guess"}).status_code == 404
    other = Chat(client)
    assert client.get(f"/api/conversations/{chat.id}", headers=other.headers).status_code == 404
    assert client.post(f"/api/conversations/{chat.id}/messages", json={"text": "hi"}, headers=other.headers).status_code == 404


def test_input_validation(chat):
    assert chat.send("", expect=400)["code"] == "empty_message"
    assert chat.send("   ", expect=400)["code"] == "empty_message"
    assert chat.send("x" * 2001, expect=400)["code"] == "message_too_long"
    assert chat.send("x" * 5000, expect=422)["code"] == "invalid_request"
    assert chat.send("hi", image_id="not-an-image", expect=400)["code"] == "image_not_found"


def test_html_is_stored_as_plain_text(chat):
    body = chat.send("<img src=x onerror=alert(1)> my dog is limping")
    assert body["messages"][0]["text"].startswith("<img")  # returned verbatim; the UI renders text, never HTML


def test_rate_limit(chat):
    for _ in range(20):
        chat.send("hello")
    assert chat.send("hello", expect=429)["code"] == "rate_limited"


def test_unknown_api_route_is_json_404(client):
    r = client.get("/api/does-not-exist")
    assert r.status_code == 404 and r.json()["code"] == "not_found"


class DownResponder:
    name = "down"

    async def respond(self, ctx):
        raise AIUnavailable("connection")


def test_ai_down_fallback_and_emergency_still_works(settings, store):
    app = create_app(settings, store=store, storage=LocalPrivateStorage(settings.local_upload_dir), responder=DownResponder())
    with TestClient(app) as client:
        chat = Chat(client)
        m = chat.reply("my dog is scratching a lot")
        assert m["text"] == "I couldn't process your message just now. If this is urgent, please contact a veterinarian immediately."
        assert m["kind"] == "error"
        m = chat.reply("my dog is struggling to breathe")
        assert m["kind"] == "emergency"  # deterministic, needs no AI
        assert chat.reply("Book an appointment", action="book")["kind"] == "booking_form"  # booking needs no AI
        hi = Chat(client, "hi")
        assert hi.reply("मेरे कुत्ते को खुजली है")["text"] == T["ai_down"]["hi"]
