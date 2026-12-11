"""Starts the real server (FastAPI serving the built React app) for browser tests."""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx2 as httpx
import pytest

BACKEND = Path(__file__).resolve().parents[2]
DIST = BACKEND.parent / "frontend" / "dist"
SHOTS = Path(__file__).resolve().parent / "screenshots"
ADMIN_KEY = "e2e-admin-key"


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture(scope="session")
def server(tmp_path_factory):
    if not (DIST / "index.html").is_file():
        pytest.skip("frontend/dist missing: run `npm run build` in frontend/ first")
    port = _free_port()
    env = {**os.environ, "AI_MODE": "offline", "BOOKING_NOW": "2026-12-01T09:00:00+05:30", "ADMIN_API_KEY": ADMIN_KEY, "MONGODB_URI": "", "S3_BUCKET": "",
           "LOCAL_UPLOAD_DIR": str(tmp_path_factory.mktemp("uploads")), "PYTHONIOENCODING": "utf-8"}
    env.pop("ANTHROPIC_API_KEY", None)
    log = open(tmp_path_factory.mktemp("logs") / "server.log", "w", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port)],
                            cwd=BACKEND, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
    base = f"http://127.0.0.1:{port}"
    for _ in range(100):
        try:
            if httpx.get(base + "/api/health", timeout=1).status_code == 200:
                break
        except httpx.HTTPError:
            pass
        if proc.poll() is not None:
            raise RuntimeError("server exited early; see server.log")
        time.sleep(0.2)
    else:
        proc.kill()
        raise RuntimeError("server did not start")
    yield base
    proc.terminate()
    proc.wait(10)
    log.close()


@pytest.fixture(scope="session")
def browser():
    from playwright.sync_api import sync_playwright

    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        yield b
        b.close()


@pytest.fixture
def reset_calendar(server):
    httpx.post(server + "/api/admin/calendar/reset", headers={"X-Admin-Key": ADMIN_KEY})
    yield
    httpx.post(server + "/api/admin/calendar/reset", headers={"X-Admin-Key": ADMIN_KEY})


@pytest.fixture
def page(browser, server):
    ctx = browser.new_context(viewport={"width": 1280, "height": 860}, locale="en-IN", base_url=server)
    pg = ctx.new_page()
    pg.console_errors = []
    pg.on("console", lambda m: m.type == "error" and pg.console_errors.append(m.text))
    pg.on("pageerror", lambda e: pg.console_errors.append(str(e)))
    yield pg
    ctx.close()
