import io
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.config import Settings  # noqa: E402
from app.images import LocalPrivateStorage  # noqa: E402
from app.main import create_app  # noqa: E402
from app.store import MemoryStore  # noqa: E402

FIXED_NOW = "2026-12-01T09:00:00+05:30"  # before every calendar slot, so tests do not depend on today
ADMIN_KEY = "test-admin-key"


def pytest_collection_modifyitems(items):
    # Playwright's sync browser keeps an event loop running for the session; run the
    # browser tests after all async backend tests so the two never overlap.
    items.sort(key=lambda item: "e2e" in item.nodeid.split("::")[0])


def make_image(fmt: str = "PNG", size=(320, 240), color=(200, 120, 80)) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", size, color).save(buf, format=fmt)
    return buf.getvalue()


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(ai_mode="offline", admin_api_key=ADMIN_KEY, local_upload_dir=tmp_path / "uploads",
                    mongodb_uri="", s3_bucket="", frontend_dist=tmp_path / "no-dist",
                    booking_now=FIXED_NOW)


@pytest.fixture
def store() -> MemoryStore:
    return MemoryStore()


@pytest.fixture
def client(settings, store, tmp_path):
    app = create_app(settings, store=store, storage=LocalPrivateStorage(settings.local_upload_dir))
    with TestClient(app) as c:
        yield c


class Chat:
    """Small helper around one conversation."""

    def __init__(self, client: TestClient, language: str = "en"):
        self.client = client
        r = client.post("/api/conversations", json={"language": language})
        assert r.status_code == 201, r.text
        body = r.json()
        self.id, self.token, self.welcome = body["conversation_id"], body["session_token"], body["messages"]
        self.headers = {"X-Session-Token": self.token}

    def send(self, text: str = "", action: str | None = None, image_id: str | None = None, expect: int = 200) -> dict:
        r = self.client.post(f"/api/conversations/{self.id}/messages",
                             json={"text": text, "action": action, "image_id": image_id}, headers=self.headers)
        assert r.status_code == expect, r.text
        return r.json()

    def reply(self, text: str = "", **kw) -> dict:
        body = self.send(text, **kw)
        return body["messages"][-1]

    def upload(self, data: bytes, name="pet.png", ctype="image/png"):
        return self.client.post(f"/api/conversations/{self.id}/images", files={"file": (name, data, ctype)}, headers=self.headers)

    def book(self, slot_id="PRN-091", **overrides):
        body = {"owner_name": "Asha Rao", "owner_phone": "98765 43210", "pet_name": "Bruno", "animal_species": "Dog",
                "pet_age": "3 years", "appointment_reason": "Itchy ears", "slot_id": slot_id, "conversation_id": self.id}
        body.update(overrides)
        return self.client.post("/api/bookings", json=body, headers=self.headers)


@pytest.fixture
def chat(client):
    return Chat(client)
