"""Screenshots of WhatsApp conversations. Messages go through the real webhook
(signed Meta payloads); the outgoing Cloud API payloads (text, reply buttons,
lists) are rendered as a WhatsApp-style transcript and captured. This is a
simulation of what the owner sees; it does not contact Meta."""
import html

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.images import LocalPrivateStorage
from app.main import create_app
from app.store import MemoryStore
from tests.conftest import make_image
from tests.e2e.conftest import SHOTS
from tests.test_whatsapp import SECRET, VERIFY, FakeCloudAPI, envelope, post, reply_msg, text_msg

pytestmark = pytest.mark.e2e

CSS = """
body{margin:0;font-family:Segoe UI,Noto Sans,Noto Sans Telugu,Noto Sans Devanagari,Noto Sans Bengali,sans-serif;background:#d1d7db}
.phone{width:400px;margin:0 auto;background:#efeae2;min-height:100vh}
.top{background:#075E54;color:#fff;padding:12px 14px;font-weight:600}
.top small{display:block;font-weight:400;opacity:.8;font-size:12px}
.note{font-size:11px;text-align:center;color:#54656f;background:#fff8c4;margin:8px 16px;padding:4px 8px;border-radius:6px}
.row{display:flex;padding:3px 10px}.row.me{justify-content:flex-end}
.b{max-width:78%;padding:6px 9px 8px;border-radius:8px;font-size:14px;line-height:1.35;white-space:pre-wrap;box-shadow:0 1px .5px rgba(0,0,0,.13)}
.me .b{background:#d9fdd3}.bot .b{background:#fff}
.btns{margin-top:6px;border-top:1px solid #e9edef}
.btn{color:#027eb5;text-align:center;padding:7px 0;border-bottom:1px solid #e9edef;font-weight:500}
.list{color:#027eb5;text-align:center;padding:7px 0;font-weight:500;border-top:1px solid #e9edef;margin-top:6px}
.rows{background:#f7f8fa;border-radius:6px;margin-top:4px;font-size:13px}.rows div{padding:5px 8px;border-bottom:1px solid #eee}
.img{width:200px;height:120px;background:linear-gradient(135deg,#c9a27a,#8a5a3b);border-radius:6px;margin-bottom:4px}
"""


def fmt(text: str) -> str:
    out = html.escape(text)
    import re
    return re.sub(r"\*([^*\n]+)\*", r"<b>\1</b>", out)


def bubble(payload: dict) -> str:
    if payload["type"] == "text":
        return f'<div class="row bot"><div class="b">{fmt(payload["text"]["body"])}</div></div>'
    inter = payload["interactive"]
    body = fmt(inter["body"]["text"])
    if inter["type"] == "button":
        btns = "".join(f'<div class="btn">{html.escape(b["reply"]["title"])}</div>' for b in inter["action"]["buttons"])
        return f'<div class="row bot"><div class="b">{body}<div class="btns">{btns}</div></div></div>'
    rows = "".join(f'<div>{html.escape(r["title"])}</div>' for s in inter["action"]["sections"] for r in s["rows"])
    return (f'<div class="row bot"><div class="b">{body}<div class="list">☰ {html.escape(inter["action"]["button"])}</div>'
            f'<div class="rows">{rows}</div></div></div>')


class Transcript:
    def __init__(self, tmp_path):
        settings = Settings(ai_mode="offline", booking_now="2026-12-01T09:00:00+05:30", local_upload_dir=tmp_path / "up", frontend_dist=tmp_path / "x",
                            whatsapp_access_token="t", whatsapp_phone_number_id="1", whatsapp_verify_token=VERIFY,
                            whatsapp_app_secret=SECRET)
        self.api = FakeCloudAPI()
        self.client = TestClient(create_app(settings, store=MemoryStore(), storage=LocalPrivateStorage(settings.local_upload_dir),
                                            whatsapp_client=self.api))
        self.client.__enter__()
        self.parts: list[str] = []

    def user(self, message: dict, shown: str, photo=False):
        before = len(self.api.sent)
        assert post(self.client, envelope(message)).status_code == 200
        img = '<div class="img"></div>' if photo else ""
        self.parts.append(f'<div class="row me"><div class="b">{img}{fmt(shown)}</div></div>')
        self.parts += [bubble(p) for p in self.api.sent[before:]]

    def render(self, page, name: str, title: str):
        doc = (f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body><div class='phone'>"
               f"<div class='top'>Pranidhi Veterinary Diagnostics<small>WhatsApp · {html.escape(title)}</small></div>"
               f"<div class='note'>Simulated view of real Cloud API messages sent by the bot</div>"
               + "".join(self.parts) + "</div></body></html>")
        page.set_viewport_size({"width": 420, "height": 900})
        page.set_content(doc)
        page.screenshot(path=str(SHOTS / f"{name}.png"), full_page=True)
        self.client.__exit__(None, None, None)


def test_40_whatsapp_health_flow(page, tmp_path):
    t = Transcript(tmp_path)
    t.user(text_msg("My dog keeps scratching his ears"), "My dog keeps scratching his ears")
    t.user(text_msg("He is 3 years old"), "He is 3 years old")
    t.user(text_msg("Since 4 days, getting worse"), "Since 4 days, getting worse")
    assert t.api.last()["interactive"]["type"] == "list"
    t.render(page, "40_whatsapp_health_assessment", "health concern")


def test_41_whatsapp_emergency_and_photo(page, tmp_path):
    t = Transcript(tmp_path)
    t.api.media["m1"] = (make_image("JPEG"), "image/jpeg")
    t.user({"from": "919876543210", "id": "wamid.p1", "type": "image", "image": {"id": "m1", "caption": "red patch on his skin"}},
           "red patch on his skin", photo=True)
    t.user(text_msg("now he ate rat poison!"), "now he ate rat poison!")
    assert "veterinary care immediately" in t.api.texts()[-1]
    t.render(page, "41_whatsapp_photo_and_emergency", "photo + emergency")


def test_42_whatsapp_booking(page, tmp_path):
    t = Transcript(tmp_path)
    t.user(text_msg("I want to book an appointment"), "I want to book an appointment")
    t.user(text_msg("Asha Rao"), "Asha Rao")
    t.user(reply_msg("bk:usewa", "Use this number"), "Use this number")
    t.user(text_msg("Bruno"), "Bruno")
    t.user(reply_msg("bk:sp:Dog", "Dog"), "Dog")
    t.user(reply_msg("bk:skip", "Skip"), "Skip")
    t.user(text_msg("Itchy ears"), "Itchy ears")
    t.user(reply_msg("bk:date:2026-12-10", "Thursday, 10 December", kind="list_reply"), "Thursday, 10 December")
    t.user(reply_msg("bk:slot:PRN-102", "10:00 AM", kind="list_reply"), "10:00 AM")
    t.user(reply_msg("bk:confirm", "Confirm"), "Confirm")
    assert "booked successfully" in t.api.texts()[-1]
    t.render(page, "42_whatsapp_booking", "appointment booking")


def test_43_whatsapp_telugu(page, tmp_path):
    t = Transcript(tmp_path)
    t.user(text_msg("నా కుక్క వాంతి చేసుకుంటోంది"), "నా కుక్క వాంతి చేసుకుంటోంది")
    t.user(text_msg("PBFD test గురించి చెప్పండి"), "PBFD test గురించి చెప్పండి")
    t.render(page, "43_whatsapp_telugu", "Telugu")
