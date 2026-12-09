# Pranidhi Veterinary AI Assistant (MVP)

WhatsApp agent (Meta WhatsApp Cloud API) + website chat for Pranidhi Veterinary Diagnostics, built from
`PRD-Pranidhi Veterinary AI Assistant.pdf` (v1.1), the `knowledge_base/` documents and the
**Pranidhi AI Chatbot Workflow v2** flowchart.

| Layer | Tech |
| --- | --- |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui-style components, Lucide icons |
| Backend | Python, FastAPI, Pydantic, LangGraph |
| AI | Anthropic Claude (`claude-opus-5-5`), structured JSON replies |
| Data | MongoDB Atlas (PyMongo Async), private AWS S3 for photos |
| WhatsApp | Meta WhatsApp Cloud API webhook (signed), reply buttons and lists |
| Knowledge | Markdown in `knowledge_base/` (source of truth, incl. the appointment calendar) |

## Run it

```bash
# 1. backend dependencies
cd backend
pip install -r requirements-dev.txt

# 2. frontend build (served by the backend)
cd ../frontend
npm install
npm run build

# 3. start
cd ../backend
uvicorn app.main:app --port 8000
```

Open http://localhost:8000 and tap **Chat with us**.

With no configuration the app runs fully offline and nothing needs fixing first:

| Setting missing | What happens |
| --- | --- |
| `ANTHROPIC_API_KEY` | Built-in offline responder answers from the same knowledge base, in all 4 languages |
| `MONGODB_URI` | In-memory store (data resets on restart) |
| `S3_BUCKET` | Photos go to the private, non-served folder `backend/.private_uploads/` |
| `ADMIN_API_KEY` | Admin calendar reset is disabled |

For real AI, database and storage, copy `backend/.env.example` to `backend/.env` and fill it in.
`GET /api/health` shows which AI, store and storage are active.

For frontend development with hot reload: run the backend on port 8000, then `npm run dev` in
`frontend/` (Vite proxies `/api`), and open http://localhost:5173.

## How a message is handled (workflow v2)

1. **Language**: detected on every message from the script (English, Hindi, Telugu, Bengali;
   romanised Hindi too). English vet terms inside another language don't switch to English. The
   optional language picker in the chat header overrides detection and persists.
2. **Emergency check first**: fixed rules in `app/emergency.py` (breathing trouble, poisoning,
   heavy bleeding, collapse, seizures, can't stand, can't urinate, trauma…) in all four
   languages. A match returns the urgent reply with clinic phone numbers, with no questions and
   no AI call, so it works even when the AI is down.
3. **Routing**: health concern (5 topics) · book appointment · product · diagnostic test ·
   unknown. Only the matching knowledge-base document is sent to the AI.
4. **Health concern**: at most **2 follow-up questions per enquiry, counted and enforced by the
   backend** (if the AI asks a third, it is made to regenerate). After that the owner gets a
   preliminary assessment (*What I understand / What may be happening / What to watch for /
   Next step*). Quick replies: *Book an appointment · Same problem · A new problem · Another pet*.
   The same problem keeps its count; a new problem or pet starts fresh.
5. **Booking**: the owner's details are collected first, then **only open dates and 30-minute
   slots** from `catalogues/appointment-calendar.md` are shown. The backend rechecks the slot and
   holds it atomically, so no double booking is possible. The booking is saved in the database,
   and only then is the confirmation with the Appointment ID shown. If someone else takes the slot
   first, the owner's details are kept and the open slots refresh.
6. **Products / tests / unknown**: answers come from the catalogues only. Prices, stock, test
   turnaround times and clinic hours are never invented; the owner gets the clinic contacts
   instead. At most two tests are explained per reply, and the owner is told the vet decides
   whether a test is needed.
7. **AI down**: "I couldn't process your message just now. If this is urgent, please contact a
   veterinarian immediately." (localized). Emergency replies and booking still work.

## API

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/health` | Status, active AI / store / storage |
| GET | `/api/config` | Clinic info, languages, upload limits |
| POST | `/api/conversations` | Start a chat → `conversation_id` + `session_token` + welcome |
| GET | `/api/conversations/{id}` | Conversation history (header `X-Session-Token`) |
| PUT | `/api/conversations/{id}/language` | `{"mode": "auto"\|"en"\|"hi"\|"te"\|"bn"}` |
| POST | `/api/conversations/{id}/messages` | `{"text", "image_id"?, "action"?}` |
| POST | `/api/conversations/{id}/images` | Multipart photo upload (JPG/PNG/WEBP ≤ 5 MB, content verified) |
| GET | `/api/conversations/{id}/images/{image_id}` | Owner-only photo download |
| GET | `/api/calendar/availability` | Open dates and slots |
| POST | `/api/bookings` | Validate, recheck, save, confirm |
| POST | `/api/admin/calendar/reset` | Restore all slots (header `X-Admin-Key`); booking records are kept |
| GET | `/api/whatsapp/webhook` | Meta verification handshake (`hub.verify_token`) |
| POST | `/api/whatsapp/webhook` | Incoming WhatsApp messages (checked with `X-Hub-Signature-256`) |

## WhatsApp

Same rules as the website: emergency check first, at most 2 follow-up questions, answers
from the knowledge base only, and the AI-down message. Differences:

* **Booking is a guided chat**: name → phone (button: *Use this number*) → pet name → animal
  (buttons) → age (*Skip*) → reason → date (list of dates with open slots) → time (list) →
  summary with *Confirm / Change time / Cancel*. The slot is checked again when the owner
  confirms. If someone else took it, the owner gets the remaining times. Typing *cancel* stops the booking.
  An emergency message during booking ends the booking and sends the urgent advice.
* Photos sent on WhatsApp are downloaded from Meta, checked the same way as uploads, and
  stored privately.
* Meta sometimes delivers the same message twice. Repeats are ignored (by message id), and the
  webhook answers Meta at once and replies in the background.
* Voice, video, stickers, location and similar types get a polite "please send text or a photo" reply.

**Going live** (needs a Meta account; nothing in this repo can do it for you):
1. In Meta for Developers, create an app with the *WhatsApp* product and add the clinic's number.
2. Copy the *Phone number ID*, a **permanent** access token (System User), and the *App secret*.
3. Deploy the backend over HTTPS (e.g. Render, below) and set `WHATSAPP_ACCESS_TOKEN`,
   `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_APP_SECRET`, plus any `WHATSAPP_VERIFY_TOKEN` you choose.
4. In *WhatsApp → Configuration*, set the callback URL `https://<backend>/api/whatsapp/webhook`,
   paste the same verify token, and subscribe to the **messages** field.
5. `GET /api/health` shows `"whatsapp": "enabled"` once all four variables are set.

## Tests

```bash
cd backend
python -m pytest --ignore=tests/e2e        # 188 API / rule / booking / image / Claude-client / WhatsApp tests
python -m playwright install chromium      # once
python -m pytest tests/e2e                 # 30 browser tests; 35 screenshots → tests/e2e/screenshots/
```

The browser tests start the real server with the built frontend (`npm run build` first).
WhatsApp tests send signed Meta-format payloads to the real webhook and record the Cloud API
calls the bot makes. Screenshots `40`–`43` show those replies in a WhatsApp-style
view; they are not taken from a real phone.

## Deploy

**Render (one service: website + API + WhatsApp webhook on one URL)**
1. On Render: *New → Blueprint*, connect this GitHub repo, pick the branch, and Render reads `render.yaml`.
   The build installs the backend, builds `frontend/`, and the backend serves it.
2. Fill in the secrets it asks for. All are optional for a first demo:
   * `ANTHROPIC_API_KEY`: without it, replies come from the built-in offline responder.
   * `MONGODB_URI` (MongoDB Atlas): **needed for real use**. Without it chats and bookings live in
     memory and are lost when the service restarts. The free plan sleeps after inactivity.
   * `S3_BUCKET` + AWS keys: private photo storage. The bucket must block public access.
   * `WHATSAPP_*`: see *WhatsApp → Going live*. Webhook URL: `https://<service>.onrender.com/api/whatsapp/webhook`.
3. Check `https://<service>.onrender.com/api/health`.

**Optional: frontend on Vercel instead**: root `frontend/`, set `VITE_API_BASE_URL` to the Render URL
and add the Vercel origin to the backend's `CORS_ORIGINS` (JSON list).

## Notes for this machine (Windows Application Control)

Windows blocked two native binaries here. Both have workarounds:
* `xxhash` 4.0 (a LangGraph dependency) is blocked → `pip install "xxhash==3.6.0"`.
* Rollup's native binary is blocked → `frontend/package.json` overrides `rollup` with the
  WebAssembly build `@rollup/wasm-node` (works everywhere, slightly slower builds).

Not in the MVP (per PRD): staff handoff, escalation dashboard, staff notifications, live calendar.
WhatsApp Business API was out of scope in PRD v1.1 but has been added. Update the PRD to match.
