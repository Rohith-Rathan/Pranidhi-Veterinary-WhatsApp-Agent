"""Persistence: MongoDB Atlas (PyMongo Async) in deployment, an in-memory
store with identical behaviour for local runs and tests.

Double-booking protection is atomic in both: a slot is held by inserting a
document whose _id is the slot ID, so two owners can never get the same slot.
Resetting availability removes holds but never deletes booking records.
"""
from __future__ import annotations

import asyncio
import copy
from typing import Any, Protocol


class Store(Protocol):
    kind: str

    async def ping(self) -> bool: ...
    async def create_conversation(self, doc: dict) -> None: ...
    async def get_conversation(self, conversation_id: str) -> dict | None: ...
    async def update_conversation(self, conversation_id: str, fields: dict) -> None: ...
    async def add_message(self, doc: dict) -> None: ...
    async def list_messages(self, conversation_id: str, limit: int = 200) -> list[dict]: ...
    async def add_image(self, doc: dict) -> None: ...
    async def get_image(self, image_id: str) -> dict | None: ...
    async def hold_slot(self, slot_id: str, appointment_id: str) -> bool: ...
    async def release_slot(self, slot_id: str, appointment_id: str) -> None: ...
    async def held_slots(self) -> set[str]: ...
    async def reset_holds(self) -> int: ...
    async def insert_booking(self, doc: dict) -> None: ...
    async def get_booking(self, appointment_id: str) -> dict | None: ...
    async def count_bookings(self) -> int: ...
    async def find_conversation_by_wa(self, wa_id: str) -> dict | None: ...
    async def mark_processed(self, message_id: str) -> bool: ...


class MemoryStore:
    kind = "memory"

    def __init__(self) -> None:
        self.conversations: dict[str, dict] = {}
        self.messages: list[dict] = []
        self.images: dict[str, dict] = {}
        self.holds: dict[str, dict] = {}
        self.bookings: dict[str, dict] = {}
        self._lock = asyncio.Lock()
        self.fail_next_booking_insert = False  # test hook for failure handling
        self.processed: set[str] = set()

    async def ping(self) -> bool:
        return True

    async def create_conversation(self, doc: dict) -> None:
        self.conversations[doc["_id"]] = copy.deepcopy(doc)

    async def get_conversation(self, conversation_id: str) -> dict | None:
        doc = self.conversations.get(conversation_id)
        return copy.deepcopy(doc) if doc else None

    async def update_conversation(self, conversation_id: str, fields: dict) -> None:
        if conversation_id in self.conversations:
            self.conversations[conversation_id].update(copy.deepcopy(fields))

    async def add_message(self, doc: dict) -> None:
        self.messages.append(copy.deepcopy(doc))

    async def list_messages(self, conversation_id: str, limit: int = 200) -> list[dict]:
        rows = [copy.deepcopy(m) for m in self.messages if m["conversation_id"] == conversation_id]
        return rows[-limit:]

    async def add_image(self, doc: dict) -> None:
        self.images[doc["_id"]] = copy.deepcopy(doc)

    async def get_image(self, image_id: str) -> dict | None:
        doc = self.images.get(image_id)
        return copy.deepcopy(doc) if doc else None

    async def hold_slot(self, slot_id: str, appointment_id: str) -> bool:
        async with self._lock:
            if slot_id in self.holds:
                return False
            self.holds[slot_id] = {"_id": slot_id, "appointment_id": appointment_id}
            return True

    async def release_slot(self, slot_id: str, appointment_id: str) -> None:
        async with self._lock:
            if self.holds.get(slot_id, {}).get("appointment_id") == appointment_id:
                del self.holds[slot_id]

    async def held_slots(self) -> set[str]:
        return set(self.holds)

    async def reset_holds(self) -> int:
        async with self._lock:
            n = len(self.holds)
            self.holds.clear()
            return n

    async def insert_booking(self, doc: dict) -> None:
        if self.fail_next_booking_insert:
            self.fail_next_booking_insert = False
            raise RuntimeError("simulated database failure")
        self.bookings[doc["appointment_id"]] = copy.deepcopy(doc)

    async def get_booking(self, appointment_id: str) -> dict | None:
        doc = self.bookings.get(appointment_id)
        return copy.deepcopy(doc) if doc else None

    async def count_bookings(self) -> int:
        return len(self.bookings)

    async def find_conversation_by_wa(self, wa_id: str) -> dict | None:
        doc = next((c for c in self.conversations.values() if c.get("wa_id") == wa_id), None)
        return copy.deepcopy(doc) if doc else None

    async def mark_processed(self, message_id: str) -> bool:
        async with self._lock:
            if message_id in self.processed:
                return False
            self.processed.add(message_id)
            return True


class MongoStore:
    kind = "mongodb"

    def __init__(self, uri: str, db_name: str) -> None:
        from pymongo import AsyncMongoClient

        self.client: Any = AsyncMongoClient(uri, serverSelectionTimeoutMS=8000, tz_aware=True)
        self.db = self.client[db_name]

    async def init(self) -> None:
        await self.db.messages.create_index([("conversation_id", 1), ("created_at", 1)])
        await self.db.bookings.create_index("appointment_id", unique=True)
        await self.db.bookings.create_index("conversation_id")
        await self.db.images.create_index("conversation_id")
        await self.db.conversations.create_index("wa_id", sparse=True)
        await self.db.wa_processed.create_index("created_at", expireAfterSeconds=7 * 24 * 3600)

    async def ping(self) -> bool:
        try:
            await self.client.admin.command("ping")
            return True
        except Exception:
            return False

    async def create_conversation(self, doc: dict) -> None:
        await self.db.conversations.insert_one(doc)

    async def get_conversation(self, conversation_id: str) -> dict | None:
        return await self.db.conversations.find_one({"_id": conversation_id})

    async def update_conversation(self, conversation_id: str, fields: dict) -> None:
        await self.db.conversations.update_one({"_id": conversation_id}, {"$set": fields})

    async def add_message(self, doc: dict) -> None:
        await self.db.messages.insert_one(doc)

    async def list_messages(self, conversation_id: str, limit: int = 200) -> list[dict]:
        cursor = self.db.messages.find({"conversation_id": conversation_id}).sort("created_at", -1).limit(limit)
        rows = await cursor.to_list(length=limit)
        return list(reversed(rows))

    async def add_image(self, doc: dict) -> None:
        await self.db.images.insert_one(doc)

    async def get_image(self, image_id: str) -> dict | None:
        return await self.db.images.find_one({"_id": image_id})

    async def hold_slot(self, slot_id: str, appointment_id: str) -> bool:
        from pymongo.errors import DuplicateKeyError

        try:
            await self.db.slot_holds.insert_one({"_id": slot_id, "appointment_id": appointment_id})
            return True
        except DuplicateKeyError:
            return False

    async def release_slot(self, slot_id: str, appointment_id: str) -> None:
        await self.db.slot_holds.delete_one({"_id": slot_id, "appointment_id": appointment_id})

    async def held_slots(self) -> set[str]:
        return {d["_id"] async for d in self.db.slot_holds.find({}, {"_id": 1})}

    async def reset_holds(self) -> int:
        result = await self.db.slot_holds.delete_many({})
        return result.deleted_count

    async def insert_booking(self, doc: dict) -> None:
        await self.db.bookings.insert_one(doc)

    async def get_booking(self, appointment_id: str) -> dict | None:
        return await self.db.bookings.find_one({"appointment_id": appointment_id})

    async def count_bookings(self) -> int:
        return await self.db.bookings.count_documents({})

    async def find_conversation_by_wa(self, wa_id: str) -> dict | None:
        return await self.db.conversations.find_one({"wa_id": wa_id}, sort=[("created_at", -1)])

    async def mark_processed(self, message_id: str) -> bool:
        from datetime import datetime, timezone

        from pymongo.errors import DuplicateKeyError

        try:
            await self.db.wa_processed.insert_one({"_id": message_id, "created_at": datetime.now(timezone.utc)})
            return True
        except DuplicateKeyError:
            return False
