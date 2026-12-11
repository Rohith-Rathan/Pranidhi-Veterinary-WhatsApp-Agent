"""Markdown knowledge base: loading, retrieval and the static appointment calendar.

The Markdown files in knowledge_base/ are the source of truth (FR-015, FR-042).
They are read from disk, so editing a document changes the assistant's
knowledge without touching conversation logic.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

# Route -> document mapping, mirroring README section 11 (Retrieval Guidance).
TOPIC_DOCS = {
    "skin": "topics/01-skin-and-fur.md",
    "digestive": "topics/02-digestive-and-appetite.md",
    "mobility": "topics/03-limping-and-mobility.md",
    "behaviour": "topics/04-behavioural-changes.md",
    "general": "topics/05-general-checkup-and-visible-concerns.md",
}
CATALOGUE_DOCS = {
    "product": "catalogues/products.md",
    "diagnostic": "catalogues/diagnostic-tests.md",
    "calendar": "catalogues/appointment-calendar.md",
}
WORKFLOW_DOCS = {
    "emergency": "workflow/emergency-handling.md",
    "language": "workflow/language-and-translation.md",
    "guidance": "workflow/response-and-conversation-guidance.md",
}


class KnowledgeBase:
    def __init__(self, root: Path):
        self.root = Path(root)
        if not self.root.is_dir():
            raise FileNotFoundError(f"Knowledge base folder not found: {self.root}")

    def read(self, relative: str) -> str:
        path = self.root / relative
        if not path.is_file():
            raise FileNotFoundError(f"Knowledge base document missing: {relative}")
        # Markdown exports escape punctuation ("\#", "\!"); strip for readability.
        return re.sub(r"\\([#!+\-.()\[\]_*>])", r"\1", path.read_text(encoding="utf-8"))

    def for_route(self, route: str, topic: str | None = None) -> str:
        """Return only the documents relevant to a route (FR-017)."""
        if route == "health" and topic in TOPIC_DOCS:
            return self.read(TOPIC_DOCS[topic])
        if route in ("product", "diagnostic"):
            return self.read(CATALOGUE_DOCS[route])
        if route == "unknown":
            return self.read("README.md")
        return ""

    def check(self) -> list[str]:
        """Return missing documents (used by /api/health and tests)."""
        missing = []
        for rel in [*TOPIC_DOCS.values(), *CATALOGUE_DOCS.values(), *WORKFLOW_DOCS.values(), "README.md"]:
            if not (self.root / rel).is_file():
                missing.append(rel)
        return missing


# ---------------------------------------------------------------------------
# Static appointment calendar
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Slot:
    slot_id: str
    date: date
    time: str  # "09:00 AM"
    status: str

    @property
    def time_24h(self) -> str:
        return datetime.strptime(self.time, "%I:%M %p").strftime("%H:%M")


@dataclass(frozen=True)
class CalendarConfig:
    timezone: str
    duration_minutes: int
    slots: tuple[Slot, ...]

    def get(self, slot_id: str) -> Slot | None:
        return next((s for s in self.slots if s.slot_id == slot_id), None)

    def dates(self) -> list[date]:
        return sorted({s.date for s in self.slots})


_DATE_HEADING = re.compile(r"^#+\s*\**\s*(\w+day),\s*(\d{1,2})\s+(\w+)\s+(\d{4})", re.I)
_SLOT_ROW = re.compile(r"^\|\s*(PRN-\d+)\s*\|\s*(\d{1,2}:\d{2}\s*[AP]M)\s*\|\s*(\w+)\s*\|", re.I)


def parse_calendar(markdown: str) -> CalendarConfig:
    """Parse appointment-calendar.md into slots. Raises ValueError if unusable."""
    tz = re.search(r"Calendar timezone\s*\|\s*([\w/]+)", markdown)
    dur = re.search(r"Appointment duration\s*\|\s*(\d+)\s*minutes", markdown)
    slots: list[Slot] = []
    current: date | None = None
    for raw in markdown.splitlines():
        line = raw.strip()
        heading = _DATE_HEADING.match(line)
        if heading:
            _, day, month, year = heading.groups()
            current = datetime.strptime(f"{day} {month} {year}", "%d %B %Y").date()
            continue
        if line.startswith("#"):
            current = None  # a non-date heading ends the slot section
            continue
        row = _SLOT_ROW.match(line)
        if row and current:
            sid, time, status = row.groups()
            time = datetime.strptime(time.upper().replace(" ", ""), "%I:%M%p").strftime("%I:%M %p")
            slots.append(Slot(sid.upper(), current, time, status.capitalize()))
    if not slots:
        raise ValueError("No appointment slots found in the calendar document")
    ids = [s.slot_id for s in slots]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate slot IDs in the calendar document")
    return CalendarConfig(
        timezone=tz.group(1) if tz else "Asia/Kolkata",
        duration_minutes=int(dur.group(1)) if dur else 30,
        slots=tuple(slots),
    )


def load_calendar(kb: KnowledgeBase) -> CalendarConfig:
    return parse_calendar(kb.read(CATALOGUE_DOCS["calendar"]))
