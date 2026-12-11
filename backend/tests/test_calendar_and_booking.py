"""Static calendar parsing (from the knowledge base) and appointment booking."""
import asyncio
import shutil
from datetime import date

import pytest

from app.booking import BookingError, BookingRequest, BookingService
from app.knowledge import KnowledgeBase, load_calendar, parse_calendar
from app.store import MemoryStore
from tests.conftest import ADMIN_KEY, Chat



def kb():
    from app.config import Settings
    return KnowledgeBase(Settings().knowledge_base_dir)


def test_calendar_loaded_from_markdown():
    cal = load_calendar(kb())
    assert cal.timezone == "Asia/Kolkata"
    assert cal.duration_minutes == 30
    assert len(cal.slots) == 29
    assert cal.dates() == [date(2026, 12, d) for d in (9, 10, 11, 12, 14, 15)]  # no Sunday 13th
    assert cal.get("PRN-091").time == "09:00 AM"
    assert cal.get("PRN-155").time_24h == "15:30"
    assert cal.get("PRN-999") is None


def test_calendar_is_replaceable_without_code_changes(tmp_path):
    """FR-042: editing the Markdown changes availability; no code change needed."""
    root = tmp_path / "kb"
    shutil.copytree(kb().root, root)
    doc = root / "catalogues" / "appointment-calendar.md"
    doc.write_text(doc.read_text(encoding="utf-8").replace("| PRN-092 | 10:30 AM | Available |", "| PRN-092 | 10:30 AM | Booked |"), encoding="utf-8")
    cal = load_calendar(KnowledgeBase(root))
    assert cal.get("PRN-092").status == "Booked"


def test_broken_calendar_is_rejected():
    with pytest.raises(ValueError):
        parse_calendar("# Calendar\nNo slots here")
    dup = "### **Wednesday, 9 December 2026**\n| PRN-1 | 09:00 AM | Available |\n| PRN-1 | 10:00 AM | Available |"
    with pytest.raises(ValueError):
        parse_calendar(dup)


def test_availability_endpoint(client):
    av = client.get("/api/calendar/availability").json()
    assert av["duration_minutes"] == 30
    assert [d["date"] for d in av["days"]] == ["2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-14", "2026-12-15"]
    assert sum(len(d["slots"]) for d in av["days"]) == 29
    assert all(d["available"] for d in av["days"])


def test_successful_booking_saved_and_confirmed(client, store):
    chat = Chat(client)
    r = chat.book("PRN-094")
    assert r.status_code == 201, r.text
    booking = r.json()["booking"]
    assert booking["booking_status"] == "CONFIRMED"
    assert booking["appointment_time"] == "02:00 PM"
    assert booking["appointment_date"] == "2026-12-09"
    saved = store.bookings[booking["appointment_id"]]
    assert saved["conversation_id"] == chat.id and saved["owner_phone"] == "+91 98765 43210"
    msg = r.json()["message"]
    for part in (booking["appointment_id"], "Asha Rao", "Bruno", "Wednesday, 9 December 2026", "02:00 PM", "Pranidhi Veterinary Diagnostics"):
        assert part in msg["text"]
    # The confirmation is part of the stored conversation
    history = client.get(f"/api/conversations/{chat.id}", headers=chat.headers).json()["messages"]
    assert history[-1]["kind"] == "booking_confirmation"


def test_booked_slot_disappears_and_cannot_be_double_booked(client):
    a, b = Chat(client), Chat(client)
    assert a.book("PRN-101").status_code == 201
    day = next(d for d in client.get("/api/calendar/availability").json()["days"] if d["date"] == "2026-12-10")
    assert "PRN-101" not in [s["slot_id"] for s in day["slots"]]
    r = b.book("PRN-101")
    assert r.status_code == 409
    assert r.json()["code"] == "slot_taken"
    assert "PRN-101" not in str(r.json()["availability"])  # fresh availability returned with the error


async def test_concurrent_bookings_only_one_wins():
    service = BookingService(load_calendar(kb()), MemoryStore(), clock=lambda: EARLY)
    req = lambda i: BookingRequest(owner_name=f"Owner {i}", owner_phone="9876543210", pet_name="Kiwi", animal_species="Bird",
                                   appointment_reason="Check-up", slot_id="PRN-121", conversation_id="conversation-1")
    results = await asyncio.gather(*[service.book(req(i)) for i in range(10)], return_exceptions=True)
    assert sum(1 for r in results if isinstance(r, dict)) == 1


@pytest.mark.parametrize("slot", ["PRN-999", "PRN-131", "prn-000", "<script>"])
def test_invalid_slot_rejected(client, slot):
    r = Chat(client).book(slot)
    assert r.status_code == 400
    assert r.json()["message"] == "Please select an available time slot."


@pytest.mark.parametrize("field,value", [
    ("owner_name", ""), ("owner_name", "1"), ("owner_phone", "12345"), ("owner_phone", "abcdefghij"),
    ("owner_phone", "5123456789"), ("pet_name", "   "), ("animal_species", ""), ("appointment_reason", "x"),
])
def test_missing_or_invalid_details_rejected(client, field, value):
    r = Chat(client).book(**{field: value})
    assert r.status_code == 422
    body = r.json()
    assert body["code"] == "missing_details"
    assert body["message"] == "Please provide the required appointment details to continue."
    assert field in body["fields"]


@pytest.mark.parametrize("phone,stored", [
    ("9876543210", "+91 98765 43210"), ("+91 98765-43210", "+91 98765 43210"), ("09876543210", "+91 98765 43210"),
    ("+447700900123", "+447700900123"),
])
def test_phone_normalised(client, store, phone, stored):
    r = Chat(client).book(owner_phone=phone)
    assert r.status_code == 201
    assert store.bookings[r.json()["booking"]["appointment_id"]]["owner_phone"] == stored


def test_pet_age_optional(client):
    assert Chat(client).book(pet_age=None).status_code == 201


def test_booking_requires_matching_session(client):
    chat = Chat(client)
    r = client.post("/api/bookings", headers={"X-Session-Token": "wrong"}, json={
        "owner_name": "Asha", "owner_phone": "9876543210", "pet_name": "B", "animal_species": "Dog",
        "appointment_reason": "Check-up", "slot_id": "PRN-091", "conversation_id": chat.id})
    assert r.status_code == 404


def test_database_failure_does_not_confirm_and_releases_slot(client, store):
    chat = Chat(client)
    store.fail_next_booking_insert = True
    r = chat.book("PRN-111")
    assert r.status_code == 503
    assert r.json()["message"] == "We couldn't complete your booking right now. Please try again."
    assert "PRN-111" not in store.holds
    history = client.get(f"/api/conversations/{chat.id}", headers=chat.headers).json()["messages"]
    assert all(m["kind"] != "booking_confirmation" for m in history)
    assert chat.book("PRN-111").status_code == 201  # slot usable again


def test_calendar_reset_restores_slots_but_keeps_bookings(client, store):
    chat = Chat(client)
    assert chat.book("PRN-151").status_code == 201
    assert client.post("/api/admin/calendar/reset").status_code == 403
    assert client.post("/api/admin/calendar/reset", headers={"X-Admin-Key": "nope"}).status_code == 403
    r = client.post("/api/admin/calendar/reset", headers={"X-Admin-Key": ADMIN_KEY})
    assert r.json() == {"released_slots": 1, "bookings_kept": 1}
    assert len(store.bookings) == 1
    assert sum(len(d["slots"]) for d in client.get("/api/calendar/availability").json()["days"]) == 29


def test_admin_reset_disabled_without_key(tmp_path):
    from fastapi.testclient import TestClient

    from app.config import Settings
    from app.main import create_app
    app = create_app(Settings(ai_mode="offline", admin_api_key="", local_upload_dir=tmp_path, booking_now=EARLY))
    with TestClient(app) as c:
        assert c.post("/api/admin/calendar/reset", headers={"X-Admin-Key": ""}).status_code == 403


# --- Slots whose time has passed (clinic time, Asia/Kolkata) -----------------
from datetime import datetime, timedelta, timezone

EARLY = datetime(2026, 12, 1, 9, 0, tzinfo=timezone(timedelta(hours=5, minutes=30)))
IST = timezone(timedelta(hours=5, minutes=30))


def passed_service(now: datetime) -> BookingService:
    return BookingService(load_calendar(kb()), MemoryStore(), clock=lambda: now)


async def test_passed_slots_are_hidden_same_day():
    svc = passed_service(datetime(2026, 12, 9, 10, 45, tzinfo=IST))  # after 09:00 and 10:30
    days = {d["date"]: d for d in (await svc.availability())["days"]}
    assert [s["time"] for s in days["2026-12-09"]["slots"]] == ["11:30 AM", "02:00 PM", "03:30 PM"]
    assert len(days["2026-12-10"]["slots"]) == 5


async def test_slot_starting_now_counts_as_passed_and_utc_clock_converted():
    # 05:00 UTC == 10:30 IST: the 10:30 slot has started
    svc = passed_service(datetime(2026, 12, 9, 5, 0, tzinfo=timezone.utc))
    times = [s["time"] for d in (await svc.availability())["days"] if d["date"] == "2026-12-09" for s in d["slots"]]
    assert "10:30 AM" not in times and "11:30 AM" in times


async def test_whole_day_passed_is_unavailable():
    svc = passed_service(datetime(2026, 12, 9, 23, 0, tzinfo=IST))
    day = next(d for d in (await svc.availability())["days"] if d["date"] == "2026-12-09")
    assert day["available"] is False and day["slots"] == []


async def test_booking_a_passed_slot_is_refused():
    svc = passed_service(datetime(2026, 12, 9, 12, 0, tzinfo=IST))
    req = BookingRequest(owner_name="Asha Rao", owner_phone="9876543210", pet_name="Bruno", animal_species="Dog",
                         appointment_reason="Itchy ears", slot_id="PRN-091", conversation_id="conv-12345678")
    with pytest.raises(BookingError) as err:
        await svc.book(req)
    assert err.value.code == "slot_taken" and "already passed" in err.value.message
    assert await svc.store.held_slots() == set()


def test_calendar_timezone_fallback_without_tz_database():
    from app.booking import calendar_tz
    assert calendar_tz("Asia/Kolkata").utcoffset(datetime(2026, 12, 9)) == timedelta(hours=5, minutes=30)
    assert calendar_tz("Not/AZone").utcoffset(None) == timedelta(0)
