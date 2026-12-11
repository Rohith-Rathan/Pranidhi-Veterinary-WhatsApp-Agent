"""ClaudeResponder request shape and failure handling, with a fake SDK client
(no network, no API key needed)."""
import json
from types import SimpleNamespace

import anthropic
import httpx2 as httpx
import pytest

from app.ai import AIUnavailable, ClaudeResponder, ReplyContext

CLINIC = {"name": "Pranidhi Veterinary Diagnostics", "phone_primary": "+91 96185 87722", "phone_secondary": "+91 95738 77272",
          "email": "pranidhivet@gmail.com", "address": "Sainikpuri", "website": "https://pranidhi.in"}


def response(payload: dict | str, stop_reason="end_turn"):
    text = payload if isinstance(payload, str) else json.dumps(payload)
    return SimpleNamespace(stop_reason=stop_reason, content=[SimpleNamespace(type="text", text=text)])


class FakeMessages:
    def __init__(self, results):
        self.results = list(results)
        self.calls = []

    async def create(self, **kwargs):
        self.calls.append(kwargs)
        result = self.results.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def responder(*results):
    messages = FakeMessages(results)
    client = SimpleNamespace(beta=SimpleNamespace(messages=messages))
    return ClaudeResponder("claude-opus-5-5", "low", client=client), messages


def ctx(**kw):
    base = dict(route="health", language="te", text="నా కుక్క వాంతి చేసుకుంటోంది", clinic=CLINIC, topic="digestive",
                kb_text="# Digestive guide\nVomiting may be caused by...", history=[
                    {"role": "assistant", "text": "welcome"}, {"role": "user", "text": "hi"}, {"role": "assistant", "text": "hello"}])
    base.update(kw)
    return ReplyContext(**base)


OK = {"reply": "ఎప్పటి నుంచి?", "language": "te", "asked_followup": True, "assessment_given": False, "offer_booking": False}


async def test_request_shape():
    r, m = responder(response(OK))
    out = await r.respond(ctx(image=(b"\x89PNGdata", "image/png")))
    assert out.text == "ఎప్పటి నుంచి?" and out.asked_followup and out.language == "te"
    call = m.calls[0]
    assert call["model"] == "claude-opus-5-5"
    assert call["fallbacks"] == "default" and call["betas"] == ["server-side-fallback-2026-07-01"]
    assert call["output_config"]["effort"] == "low"
    assert call["output_config"]["format"]["type"] == "json_schema"
    assert "thinking" not in call and "temperature" not in call  # not accepted on Opus 5.5
    assert call["system"][0]["cache_control"] == {"type": "ephemeral"}
    msgs = call["messages"]
    assert msgs[0]["role"] == "user"  # leading assistant welcome dropped
    assert [x["role"] for x in msgs] == ["user", "assistant", "user"]
    last = msgs[-1]["content"]
    assert last[0]["type"] == "image" and last[0]["source"]["media_type"] == "image/png"
    context = last[1]["text"]
    assert "Telugu (te)" in context and "followups_remaining: 2" in context and "# Digestive guide" in context
    assert last[2]["text"].startswith("<owner_message>")


async def test_followup_limit_enforced_with_regeneration():
    assessment = {**OK, "reply": "assessment", "asked_followup": False, "assessment_given": True}
    r, m = responder(response(OK), response(assessment))
    out = await r.respond(ctx(followups_asked=2))
    assert len(m.calls) == 2
    assert any("limit is reached" in b.get("text", "") for b in m.calls[1]["messages"][-1]["content"])
    assert out.assessment_given and not out.asked_followup


async def test_locked_language_not_overridden():
    r, _ = responder(response({**OK, "language": "en"}))
    out = await r.respond(ctx(language_locked=True))
    assert out.language is None


async def test_non_json_reply_used_as_text():
    r, _ = responder(response("plain text answer"))
    out = await r.respond(ctx(route="unknown", topic=None))
    assert out.text == "plain text answer"


@pytest.mark.parametrize("result", [
    response(OK, stop_reason="refusal"),
    response("", stop_reason="end_turn"),
    response('{"reply": "trunc', stop_reason="max_tokens"),
    response({**OK, "reply": "   "}),
])
async def test_bad_responses_raise_unavailable(result):
    r, _ = responder(result)
    with pytest.raises(AIUnavailable):
        await r.respond(ctx())


def _status_error(cls, code):
    req = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
    return cls("error", response=httpx.Response(code, request=req), body=None)


@pytest.mark.parametrize("exc", [
    lambda: _status_error(anthropic.RateLimitError, 429),
    lambda: _status_error(anthropic.InternalServerError, 500),
    lambda: _status_error(anthropic.APIStatusError, 503),
    lambda: anthropic.APIConnectionError(request=httpx.Request("POST", "https://api.anthropic.com/v1/messages")),
])
async def test_api_errors_raise_unavailable(exc):
    r, _ = responder(exc())
    with pytest.raises(AIUnavailable):
        await r.respond(ctx())


# --- Misconfiguration is not an outage: answer offline instead of "AI is down" ---------

@pytest.mark.parametrize("cls,code,reason", [
    (anthropic.AuthenticationError, 401, "api key rejected"),
    (anthropic.PermissionDeniedError, 403, "api key rejected"),
    (anthropic.NotFoundError, 404, "model claude-opus-5-5 not available"),
])
async def test_rejected_key_or_model_falls_back_to_offline_and_sticks(cls, code, reason):
    r, m = responder(_status_error(cls, code))
    out = await r.respond(ctx(language="en", text="my dog keeps scratching", topic="skin"))
    assert out.text and out.asked_followup  # offline responder asked its first follow-up
    assert r.disabled_reason == reason and r.name == f"offline (claude disabled: {reason})"
    await r.respond(ctx(language="en", text="since 3 days", topic="skin"))
    assert len(m.calls) == 1  # no more calls to a key that cannot work


async def test_bad_request_answers_offline_for_that_message_only():
    r, m = responder(_status_error(anthropic.BadRequestError, 400), response(OK))
    first = await r.respond(ctx(language="en", text="my dog is vomiting"))
    assert first.text and r.disabled_reason is None and r.name == "claude"
    second = await r.respond(ctx())
    assert second.text == "ఎప్పటి నుంచి?" and len(m.calls) == 2


async def test_health_reports_disabled_claude(settings, store, tmp_path):
    from fastapi.testclient import TestClient
    from app.images import LocalPrivateStorage
    from app.main import create_app
    r, _ = responder(_status_error(anthropic.AuthenticationError, 401))
    with TestClient(create_app(settings, store=store, storage=LocalPrivateStorage(tmp_path / "u"), responder=r)) as c:
        d = c.post("/api/conversations", json={"language": "en"}).json()
        msg = c.post(f"/api/conversations/{d['conversation_id']}/messages", json={"text": "my dog keeps scratching his ears"},
                     headers={"X-Session-Token": d["session_token"]}).json()
        texts = [x["text"] for x in msg.get("messages", [msg.get("message", {})])]
        assert not any("couldn't process" in t for t in texts)
        assert c.get("/api/health").json()["ai"] == "offline (claude disabled: api key rejected)"
