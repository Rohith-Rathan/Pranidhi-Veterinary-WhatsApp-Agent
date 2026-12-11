"""Static-calendar appointment booking (FR-034 to FR-042, workflow v2).

Order per workflow v2: details are collected first, then only open slots are
shown, then the chosen slot is re-checked and held atomically, the booking is
saved, and only then is a confirmation shown.
"""
from __future__ import annotations

import re
import secrets
from datetime import date, datetime, timedelta, timezone, tzinfo
from typing import Callable
from zoneinfo import ZoneInfo

from pydantic import BaseModel, Field, field_validator

from .knowledge import CalendarConfig
from .store import Store

_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", _CONTROL.sub("", value or "")).strip()


class BookingDetails(BaseModel):
    owner_name: str = Field(min_length=2, max_length=80)
    owner_phone: str = Field(min_length=8, max_length=20)
    pet_name: str = Field(min_length=1, max_length=60)
    animal_species: str = Field(min_length=2, max_length=40)
    pet_age: str | None = Field(default=None, max_length=30)
    appointment_reason: str = Field(min_length=3, max_length=500)

    @field_validator("owner_name", "pet_name", "animal_species", "appointment_reason", "pet_age", mode="before")
    @classmethod
    def _strip(cls, v):
        if v is None:
            return None
        v = _clean(str(v))
        return v or None

    @field_validator("owner_name")
    @classmethod
    def _name(cls, v: str) -> str:
        if not re.search(r"[^\W\d_]", v):
            raise ValueError("Please enter a valid name")
        return v

    @field_validator("owner_phone", mode="before")
    @classmethod
    def _phone(cls, v) -> str:
        phone = normalize_phone(v)
        if phone is None:
            raise ValueError("Please enter a valid phone number")
        return phone


def normalize_phone(value) -> str | None:
    """Indian mobile numbers become "+91 98765 43210"; other countries need a + prefix."""
    raw = re.sub(r"[\s\-().]", "", str(value or ""))
    if re.fullmatch(r"(\+?91|0)?[6-9]\d{9}", raw):
        return "+91 " + raw[-10:-5] + " " + raw[-5:]
    if re.fullmatch(r"\+\d{8,15}", raw):
        return raw
    return None


class BookingRequest(BookingDetails):
    slot_id: str = Field(min_length=3, max_length=20)
    conversation_id: str = Field(min_length=8, max_length=64)


class BookingError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code, self.message, self.status = code, message, status


# Customer-facing messages from appointment-calendar.md section 12.
MSG_INVALID_DATE = "Please select one of the available appointment dates."
MSG_INVALID_TIME = "Please select an available time slot."
MSG_PASSED = "Sorry, that time has already passed. Please choose another available slot."
MSG_MISSING = "Please provide the required appointment details to continue."
MSG_FAILURE = "We couldn't complete your booking right now. Please try again."
MSG_TAKEN = "Sorry, that time slot was just booked by someone else. Please choose another available slot."


def format_date(d) -> str:
    return d.strftime("%A, %d %B %Y").replace(" 0", " ")


def calendar_tz(name: str) -> tzinfo:
    try:
        return ZoneInfo(name)
    except Exception:  # no tz database (e.g. Windows without tzdata)
        return timezone(timedelta(hours=5, minutes=30)) if name == "Asia/Kolkata" else timezone.utc


class BookingService:
    def __init__(self, calendar: CalendarConfig, store: Store,
                 clock: Callable[[], datetime] | None = None):
        self.calendar = calendar
        self.store = store
        self.clock = clock or (lambda: datetime.now(timezone.utc))
        self.tz = calendar_tz(calendar.timezone)

    def is_past(self, slot_date: date, time_24h: str) -> bool:
        """A slot that has already started (clinic time) can no longer be booked."""
        h, m = map(int, time_24h.split(":"))
        start = datetime(slot_date.year, slot_date.month, slot_date.day, h, m, tzinfo=self.tz)
        return start <= self.clock().astimezone(self.tz)

    async def availability(self) -> dict:
        held = await self.store.held_slots()
        days = []
        for d in self.calendar.dates():
            slots = [
                {"slot_id": s.slot_id, "time": s.time, "time_24h": s.time_24h}
                for s in self.calendar.slots
                if s.date == d and s.status == "Available" and s.slot_id not in held
                and not self.is_past(s.date, s.time_24h)
            ]
            days.append({"date": d.isoformat(), "label": format_date(d), "weekday": d.strftime("%A"),
                         "available": bool(slots), "slots": slots})
        return {"timezone": self.calendar.timezone, "duration_minutes": self.calendar.duration_minutes, "days": days}

    async def book(self, req: BookingRequest) -> dict:
        slot = self.calendar.get(req.slot_id.strip().upper())
        if slot is None:
            raise BookingError("invalid_slot", MSG_INVALID_TIME)
        if slot.date not in self.calendar.dates():
            raise BookingError("invalid_date", MSG_INVALID_DATE)
        if slot.status != "Available":
            raise BookingError("invalid_slot", MSG_INVALID_TIME)
        if self.is_past(slot.date, slot.time_24h):
            raise BookingError("slot_taken", MSG_PASSED, status=409)
        appointment_id = f"PVD-{slot.date.strftime('%m%d')}-{secrets.token_hex(3).upper()}"
        # Recheck + hold atomically: only one booking can ever own a slot.
        if not await self.store.hold_slot(slot.slot_id, appointment_id):
            raise BookingError("slot_taken", MSG_TAKEN, status=409)
        record = {
            "appointment_id": appointment_id,
            "owner_name": req.owner_name,
            "owner_phone": req.owner_phone,
            "pet_name": req.pet_name,
            "animal_species": req.animal_species,
            "pet_age": req.pet_age,
            "appointment_reason": req.appointment_reason,
            "appointment_date": slot.date.isoformat(),
            "appointment_time": slot.time,
            "slot_id": slot.slot_id,
            "conversation_id": req.conversation_id,
            "booking_status": "CONFIRMED",
            "created_at": datetime.now(timezone.utc),
        }
        try:
            await self.store.insert_booking(record)
        except Exception as exc:
            await self.store.release_slot(slot.slot_id, appointment_id)
            raise BookingError("booking_failed", MSG_FAILURE, status=503) from exc
        record["appointment_date_label"] = format_date(slot.date)
        return record
