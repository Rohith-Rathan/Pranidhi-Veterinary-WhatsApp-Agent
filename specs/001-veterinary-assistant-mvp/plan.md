# Implementation Plan: Pranidhi Veterinary AI Assistant MVP

**Branch**: `001-veterinary-assistant-mvp` | **Date**: 2026-12-11 | **Spec**:
[spec.md](./spec.md)

## Summary

Plan a website-based, single-clinic veterinary assistant using the exact technology stack
in the constitution. React owns public website/chat interactions; FastAPI owns validation,
authorization, business and medical safety rules, persistence, S3 access, and LangGraph
invocation. MongoDB Atlas persists operational state; the existing Markdown files remain
the only configured knowledge/calendar source; original images remain in private AWS S3.
The design covers all 87 source requirement IDs, the four Section 7 workflows, and exactly
six routing branches. This plan defines intended design and validation only; no application
code is implemented by this planning phase.

The proposed 5 MB cap, retention and calendar policies, p95 targets, test dependencies,
session-cookie design, and Atlas transaction capability remain conditional. Synthetic data
only is permitted for development/testing until the clinical gate is confirmed. Pending
approvals and their implementation/deployment/release impact are recorded in
[open-decisions.md](./open-decisions.md).

## Technical Context

**Languages and versions**: TypeScript with React 18; Python version and Node.js version
are not specified by the approved sources and must be pinned only after dependency/runtime
compatibility review.

**Approved dependencies and services**: Vite, Tailwind CSS, shadcn/ui, Lucide React,
FastAPI, Pydantic, Anthropic Claude API, LangGraph, MongoDB Atlas, PyMongo Async, private
AWS S3, Markdown knowledge base, structured logging, LangSmith, REST APIs, Vercel, and
Render. Supporting SDK/server/test packages not explicitly named by the constitution are
proposals only; see [research.md](./research.md) and
[open-decisions.md](./open-decisions.md).

**Storage**: MongoDB Atlas for owners, pets, sessions, conversations, enquiries, image
metadata, runtime calendar capacity, and appointment records. S3 for private image
binaries. Existing Markdown files for configured knowledge and calendar availability.

**Testing**: Unit, schema/contract, API, integration, workflow, multilingual, safety,
authorization, concurrency/idempotency, deletion, failure, accessibility, and responsive
tests. Test runners and browser automation packages remain proposed dependencies pending
approval; no tool is added by this plan.

**Target platform**: Browser frontend on Vercel; Python/FastAPI API on Render; MongoDB
Atlas and private AWS S3. No paid tier, domain, account, or production environment is
assumed or provisioned.

**Project type**: Two-part web application (React frontend and FastAPI backend) with
existing `knowledge_base/` preserved as-is.

**Performance goals**: Loading indicators are required. The proposed p95 response targets
(10 seconds text, 20 seconds image analysis) are conditional on stakeholder approval and
documented POC test conditions; no throughput or availability target is inferred.

**Constraints**:

- No technologies or scope beyond the constitution, PRD V2.0, and clarified specification.
- Backend is authoritative for authorization, file validation, urgent/safety rules,
  follow-up count, slot capacity, confirmation, and successful persistence.
- Exactly six intent branches; unsupported language is a response outcome, not a seventh
  branch. Urgent checks also run for initial and follow-up messages, including before an
  unsupported-language response.
- Two clinical follow-up questions maximum per enquiry; no model-inferred pet facts are
  persisted as owner-confirmed data.
- The proposed 5 MB image limit and 30-day conversation/image retention remain configurable
  and unapproved. Appointment-record retention is separate.
- The existing emergency/workflow Markdown mentions human escalation and staff-dashboard
  behavior that the PRD/constitution exclude from this MVP. Do not implement staff handoff,
  notifications, inboxes, or imply that a person was notified.
- Calendar availability is read from Markdown. The calendar's currently listed
  9–15 December 2026 dates require a refreshed approved date range before a later release.
- Session identity must not store authorization credentials in Web Storage. Recommended
  cookie transport and cross-origin/CSRF controls remain subject to security review.

**Scale/scope**: One clinic, website-based owner experience, four workflows, six branches,
and the ten specified functional modules. No user-volume, throughput, availability, or
recovery objective is defined.

## Constitution Check

### Pre-design gate

| Principle/gate | Result | Plan constraint |
| --- | --- | --- |
| Approved technology stack and frontend/backend separation | PASS | Use only the named React/Vite/Tailwind/shadcn/Lucide and Python/FastAPI/Pydantic stack, approved providers/storage/deploy targets; keep credentials and domain rules server-side. |
| Modular architecture and REST contracts | PASS | Separate UI, API, service, repository, knowledge, storage, and workflow responsibilities. |
| Claude/LangGraph, four workflows, six branches | PASS | Match PRD Section 7 names and edges exactly; unsupported-language output is not a branch. |
| Deterministic business/medical enforcement | PASS | Backend guards urgent response, question counter, authorization, file validation, slot capacity, explicit confirmation, and persisted outcomes. |
| Targeted Markdown retrieval | PASS | Use allowlisted category-to-file mapping; never load the whole knowledge base for a request. |
| MongoDB/S3 persistence | PASS | MongoDB stores operational records and S3 references; S3 stores private image binaries. |
| Question limit, urgent-care and clinical approval | CONDITIONAL PASS | Enforce the two-question limit and urgent preemption. Production clinical content remains gated on a designated veterinarian's approval. |
| Multilingual support | PASS | English, Hindi, Telugu, Bengali; unsupported language is a response outcome and never creates another intent branch. |
| Static calendar and explicit owner confirmation | CONDITIONAL PASS | Use configured Markdown data and backend revalidation. Past-slot policy/capacity remain approval gates; never confirm before persistence. |
| Security, privacy, logs and LangSmith | CONDITIONAL PASS | Keep credentials backend-side, use private S3 and redacted allowlisted traces. Confirm cookie/CORS/CSRF policy before session API implementation/deployment. |
| Testing, maintainability and scope restrictions | CONDITIONAL PASS | Plan coverage for required tests. Proposed test packages require approval; no staff tools, live calendar, extra channels, or unapproved integrations. |
| Requirement traceability | PASS | [requirements-traceability.md](./requirements-traceability.md) maps each of the 87 IDs to planned design and verification. |

No constitution violation is proposed. Conditional gates are explicit and do not prevent
this technical plan or synthetic-data implementation.

## Project Structure

The repository currently contains documentation and the knowledge base, not application
source. The following is the proposed future layout; it does not create implementation
files in this planning phase.

```text
frontend/
├── index.html
├── package.json
└── src/
    ├── app/                 # App shell and small public/chat route selection
    ├── pages/               # Public home and chat
    ├── components/          # Shared accessible controls and feedback
    ├── features/
    │   ├── chat/            # Message list/composer, upload preview, language control
    │   └── appointments/    # Calendar, slot selection, details, confirmation
    ├── api/                 # Typed REST client and endpoint functions
    ├── hooks/               # Session, conversation, upload and booking state
    ├── locales/             # UI strings for supported languages
    └── styles/              # Tailwind entry and global styles
backend/
├── requirements.txt         # Only approved or separately approved dependencies
├── app/
│   ├── main.py              # FastAPI construction and lifespan
│   ├── api/v1/              # Route modules and shared dependencies
│   ├── schemas/             # Pydantic request/response and domain validation
│   ├── services/            # Session, conversation, pet, image, knowledge, booking
│   ├── repositories/        # PyMongo Async access and ownership-scoped queries
│   ├── domain/              # Enums and deterministic business/safety rules
│   ├── workflows/            # Four application workflows and six branch routing
│   ├── knowledge/            # Allowlisted Markdown loader and category mapping
│   ├── storage/              # Private S3 adapter
│   ├── integrations/         # Claude, LangSmith, MongoDB and S3 boundaries
│   ├── config/               # Environment configuration and calendar settings
│   └── observability/        # Structured, redacted logs and trace filters
├── tests/
│   ├── unit/
│   ├── contract/
│   ├── integration/
│   └── end_to_end/
knowledge_base/                # Existing catalogues/, topics/, workflow/ unchanged
specs/001-veterinary-assistant-mvp/
└── contracts/openapi.yaml    # Planned REST contract
```

### Frontend design

- Public home page links into the chat; chat is usable without registration or mandatory
  language selection. Use the existing welcome content and clinic configuration only.
- Reusable chat components: `ConversationView`, `MessageList`, `MessageBubble`,
  `MessageComposer`, `ImageUploadPreview`, `LanguageSelector`, `LoadingIndicator`, and
  `ErrorNotice`. Keep screens and API state separate.
- Appointment components: `AvailabilityCalendar`, `SlotList`, `BookingDetailsForm`,
  `ConfirmationSummary`, and `BookingResult`. Display only server-provided slots and show
  the exact details before explicit confirmation.
- Start language from supported browser language or English, with an optional selector.
  Persist an explicit selection through `PATCH /sessions/current/preferences`. Keep
  supported-language UI strings in maintained locale resources; veterinary responses
  remain generated from approved templates/content, not client-side translation.
- Keep the non-secret `session_id` in React memory and restore through the authenticated
  session endpoint. Do not store authorization credentials or owner data in Web Storage.
  The cookie design remains a security-review gate.
- Upload previews are local/transient. Send files only to the FastAPI API; never expose S3
  credentials, object keys, or public object URLs.
- Use API loading/error states for message processing, uploads, history, availability,
  validation, and booking. Clear progress indicators and retry only idempotent operations.
- Use responsive semantic HTML, keyboard-operable controls, visible focus, labels,
  sufficient contrast, and accessible status announcements. Layout targets phone, tablet,
  and desktop; no separate admin/staff screens.
- No routing package is assumed. The two public/chat screens use a minimal route mechanism;
  adopting an additional router requires approval.

### Backend design

- Versioned FastAPI route modules delegate to Pydantic schemas, authorization dependencies,
  domain services, repositories, and provider/storage adapters. Routes do not embed
  clinical, calendar, or database policy.
- Ownership checks are a backend dependency for every session/conversation/pet/image/
  booking access. Use generic not-found errors for inaccessible resources to avoid leaking
  whether another owner's record exists.
- Services own workflow orchestration, the authoritative two-question counter, confirmed
  pet facts, private image lifecycle, Markdown retrieval, appointment revalidation, and
  atomic booking. Repositories own only MongoDB persistence queries.
- Treat user messages, uploads, and retrieved Markdown as untrusted input. Keep prompts and
  tool access server-owned and allowlisted; model output can propose content or a branch but
  cannot authorize data access, modify confirmed pet facts, book a slot, change capacity, or
  override deterministic clinical/business rules. Owner confirmation is checked by the
  backend, not inferred from model output.
- Central errors use a stable, redacted error envelope and explicit HTTP status. No broad
  catches or success-shaped fallback. Persistence/S3/Claude/retrieval failures are logged
  with non-identifying operation metadata and surfaced safely to the owner.
- Configuration is environment-based. Never include secret values in source, frontend
  bundles, API examples, logs, or traces. Required setting names and deployment boundaries
  are listed in [quickstart.md](./quickstart.md).

## Workflow design

Use the exact approved application workflow names:

1. **Initial User Interaction (7.1)**: React opens the chat and supplies/retrieves its
   non-secret session reference. FastAPI authorizes/creates the owner session, restores
   MongoDB context, validates optional image uploads, writes private S3 objects and metadata,
   then prepares LangGraph state.
2. **Main LangGraph Workflow (7.2)**: Restore the active enquiry and language preference,
   then run deterministic urgent checks on every incoming message before normal
   classification. A deterministic urgent hit cannot be downgraded or bypassed by a model.
   Resolve response language using an explicit selection, supported language detected from
   the current message, the last supported conversation language, then a veterinary-approved
   English fallback. Language detection is best-effort and cannot delay an urgent response.
   For non-urgent messages, unsupported language is a response outcome, not a seventh
   branch; it creates no new clinical enquiry and leaves any active enquiry/count unchanged.
   Otherwise route to exactly one of the six branches, persist state/messages, and return.
3. **Pet Health Workflow (7.3)**: Identify one of the five health categories; retrieve its
   topic Markdown and relevant workflow guidance; identify missing information; cap and
   persist clinical questions at two per enquiry; reassess after answers; retrieve relevant
   veterinary content and generate preliminary, bounded information.
4. **Image Analysis Workflow (7.4)**: Retrieve the validated original by private S3 key;
   send only the relevant image/context to Claude Vision; validate structured observations;
   return observations with original text/context to the main router; an invocation-local
   processed-ID set ensures each image is analyzed once per message request. An explicit
   resubmission in a later request is a new invocation. Image-only requests ask what help
   is needed without re-entering image analysis.

The only conditional request branches are **Urgent Symptoms**, **Image Analysis**,
**Pet Health**, **Product Query**, **Diagnostic Query**, and **Appointment**. Image
observations return to the same router; they are not a seventh terminal destination.
Unsupported language may return a configured response before normal branch execution, but
urgent signals still take precedence. No branch creates a human escalation record or claims
staff notification; the PRD/constitution exclude those KB-described future features.

Workflow state is reconstructed from MongoDB for each request and passed through LangGraph.
MongoDB remains the persistence authority; no unapproved LangGraph checkpoint store is
introduced. Raw owner messages, contact information, session credentials, and image content
are excluded from LangSmith traces. Hide trace inputs and outputs by default, allowlist
non-identifying metadata, and redact before export. See [research.md](./research.md) for
the architecture decisions and [data-model.md](./data-model.md) for persisted state.

### LangGraph state, nodes, and transitions

The graph receives an already authorized session/conversation context from FastAPI. Its
typed state contains only the current request and the minimum restored context:

| State field | Purpose |
| --- | --- |
| `session_id`, `conversation_id`, `owner_id` | Server-verified references; never treated as client authorization. |
| `owner_confirmed_pet_ids`, `enquiry_id?`, `clinical_question_count?` | Authorized pet references and optional persisted enquiry limit (0–2); both enquiry values are absent when no active enquiry exists. |
| `incoming_text`, `image_ids`, `processed_image_ids` | Current message payload and invocation-local image-loop guard. |
| `language`, `language_resolution_source`, `language_supported`, `detected_intent`, `selected_branch` | Best-known response language and source; selected branch is one of six values or unset for an unsupported-language outcome. |
| `urgent_signal`, `retrieved_markdown_refs`, `image_observations` | Deterministic safety result and allowlisted retrieval/validated image outputs; no raw S3 key. |
| `response_payload`, `outcome`, `failure_code` | Validated response, terminal outcome, or explicit safe failure. |

Graph execution order and responsibilities:

1. **Restore and normalize (deterministic service nodes)**: FastAPI verifies cookie/session
   ownership, loads the current conversation, selected-language preference, and any active
   enquiry from MongoDB, validates referenced images, initializes invocation-local state,
   and normalizes input. Authorization and file checks remain outside model control.
2. **Urgent preflight (deterministic node)**: Check every initial and follow-up message for
   configured urgent indicators before ordinary intent classification. A positive result
   cannot be suppressed by model output and selects the existing Urgent Symptoms branch.
   Resolve response language in this order: explicit owner selection; supported language
   detected from the current message; last supported conversation language; then the
   veterinary-approved English urgent fallback. Detection is best-effort and must not delay
   urgent routing. Never machine-translate or invent clinical guidance. If the required
   fallback has not been clinically approved, production urgent responses remain blocked;
   development uses synthetic fixtures. A model may raise an urgent classification later,
   but cannot downgrade a deterministic urgent signal.
3. **Language and intent (Claude nodes with constrained outputs)**: If deterministic
   preflight did not identify urgency, identify language and classify intent using the fixed
   schema. The classifier may elevate the request to Urgent Symptoms, but it cannot
   downgrade or suppress the deterministic result. Unsupported language with no actionable
   intent returns the configured outcome without entering a branch or creating a new
   clinical enquiry. Preserve the active enquiry reference and question count unchanged, if
   present; if none exists, leave both unset. The deterministic router rejects any intent
   outside the six-value enum.
4. **Six branch nodes**:
   - **Urgent Symptoms**: use approved guidance, no diagnosis/prescription, then validate.
   - **Image Analysis**: fetch only authorized private image bytes through the S3 adapter,
     invoke Claude Vision, validate observation schema and image suitability, then return
     valid observations to the main router with the original text intent. A valid relevant
     pet image yields observations and limitations; a non-pet image requests a pet image, an
     unrelated image requests an explanation of its relevance, a poor-quality image requests
     re-upload, and uncertain relevance requests clarification. Invalid structured results
     or upload, retrieval, or analysis failures return an explicit safe error and do not
     continue routing with observations. Each image ID is marked processed before analysis
     and cannot re-enter this node during the same invocation.
   - **Pet Health**: retrieve only the mapped topic/workflow Markdown; a deterministic
     counter and response validator allow at most two clinical follow-up questions for the
     persisted enquiry.
   - **Product Query**: retrieve only the product catalogue and validate that claims are
     grounded in it.
   - **Diagnostic Query**: retrieve only the diagnostic catalogue and validate that
     suitability/pricing/sample claims are not invented.
   - **Appointment**: call deterministic calendar/booking services; the model cannot create
     or confirm a booking.
5. **Validate and persist (deterministic service nodes)**: Apply medical/business output
   guards; atomically persist the delivered follow-up question with its counter update;
   persist owner/assistant messages and workflow state; only then return success. If a
   required provider, retrieval, S3, or MongoDB operation fails, stop with an explicit
   safe error and record redacted failure metadata.

The main workflow has one deterministic router with exactly these six outgoing request
branch edges. A deterministic urgent signal or a valid model-raised urgent classification
selects Urgent Symptoms; the model cannot suppress a deterministic signal.

| Edge | Condition |
| --- | --- |
| Urgent Symptoms | Deterministic urgent preflight identifies a configured signal, or the model raises an urgent classification; a deterministic hit preempts routine classification/response. |
| Image Analysis | A valid, unprocessed image requires visual interpretation. |
| Pet Health | The owner asks for information about a pet health concern. |
| Product Query | The owner asks about a product. |
| Diagnostic Query | The owner asks about a diagnostic test. |
| Appointment | The owner asks to view, validate, or book an appointment. |

After image analysis, return to deterministic intent routing with the same request context;
the processed-image set prevents a repeated Image Analysis edge. If no image analysis is
needed, the chosen branch proceeds to output validation and persistence. A missing or
ambiguous non-urgent intent asks for clarification as a normal response outcome. For
multiple non-urgent intents, honor an explicitly stated primary request; if no primary is
clear, ask which request to handle first. Persist the original owner message so an
unhandled request remains recoverable from conversation history; do not add a separate
queued-intent workflow or routing branch. Graph state is discarded after the request
because the authoritative enquiry and message state has been persisted to MongoDB.

## API, data, image and appointment design

- The REST contract is [contracts/openapi.yaml](./contracts/openapi.yaml). It specifies
  session create/restore, message history and submission, owner-confirmed pet persistence,
  image upload and owner-authorized image retrieval, availability retrieval, booking
  validation/confirmation, and conditional session-data deletion behavior. Image analysis
  is triggered by a message containing validated image IDs; a separate analysis endpoint is
  deliberately omitted to avoid duplicate/looping execution.
- Each endpoint has Pydantic request/response schemas, owner/session authorization,
  validation outcomes, and explicit error responses. The OpenAPI document is a planned
  contract, not evidence that an API has been implemented.
- MongoDB entities and indexes are defined in [data-model.md](./data-model.md). Pet facts
  are written only from owner input/confirmation. No model-inferred fact is persisted as
  confirmed.
- Image upload is streamed to FastAPI for backend size/type/signature validation before
  private S3 storage. Enable all four S3 Block Public Access settings at the approved
  account/bucket scope and restrict object access to the backend identity. MongoDB stores
  metadata and a private key only. The 5 MB maximum is configurable and remains pending
  approval; the contract does not fix a decimal/MiB boundary.
- Appointment availability is parsed from `knowledge_base/catalogues/appointment-calendar.md`.
  The API returns configured dates/slots, not generated availability or verified clinic
  hours. Validate timezone/date/slot and required details on the backend, show a preview,
  obtain explicit owner confirmation, then revalidate and persist atomically.
- Capacity is a configurable property, not a unique-slot restriction. The proposed capacity
  of one is still pending OD-003 approval and MUST NOT be enforced unless that value is
  approved. The existing Markdown has availability status but no capacity
  field, so the capacity source/encoding needs approval before changing that file. A demo
  reset increments the calendar version, restores configured capacity, and preserves old
  booking records; it is not an implicit production-calendar operation. Repeated request
  keys are idempotent per session. Atomic capacity update plus booking insertion requires
  verified MongoDB Atlas transaction support. The same support is needed for the
  follow-up counter and delivered-question record if they remain separate documents.
- Retention deletion coordinates MongoDB references/messages and S3 objects. Do not use
  MongoDB TTL deletion for records requiring S3 cleanup. Appointment records remain under
  a separate pending retention decision.

### Appointment confirmation transaction

The proposed booking service uses the calendar version returned with availability and
requires that version on validation and confirmation. It does not reserve capacity during
preview. At confirmation:

1. Require the authenticated owner, explicit confirmation, and a valid idempotency key.
   Look up `(session_id, idempotency_key)`; if a booking exists, compare its canonical
   owner/pet/slot/reason payload and return it for an identical retry or return `409` for a
   changed payload.
2. Verify the submitted calendar version is still current and the slot exists in the
   approved Markdown-derived projection, is configured available, and meets any approved
   date/time policy. A stale version, invalid slot, or lost capacity returns `409` before
   any success response.
3. In one Atlas transaction, conditionally update the slot whose
   `(calendar_version, slot_id)` matches, whose status is `available`, and whose
   `reserved_count < capacity`; increment `reserved_count` and insert the confirmed booking
   with that version and idempotency key. A zero-match capacity update aborts the
   transaction and returns `409`. No unique-slot-only index is used.
4. Commit before returning `201`. If booking insertion or another write fails, abort the
   transaction so the capacity increment rolls back. Retry a transient transaction failure
   at most three times with bounded backoff; do not retry permanent validation or payload
   conflicts. For an unknown commit result, retry commit on the same transaction, then
   resolve by idempotency-key lookup before returning a retryable `503`; never create a
   second booking to guess the outcome. A concurrent duplicate-key result is resolved by
   the same existing-booking/payload comparison.

The three-attempt limit is a proposed technical default, not a calendar-capacity or
stakeholder policy. Atlas transaction support, slot capacity, and current calendar approval
remain gates in [open-decisions.md](./open-decisions.md).

### Retention execution and reconciliation

Once OD-004 approves the retention period, start point, and schedule, use an
application-owned asynchronous maintenance loop within the existing FastAPI/Render backend;
do not add a scheduler service or infrastructure dependency. Run a bounded scan on startup
and at the approved interval using the existing MongoDB and S3 integrations. Each worker
claims an eligible conversation or image asset with an atomic expiring MongoDB lease, so
multiple backend instances cannot process the same unit concurrently. Expired leases and
pending work are retried after restarts. An independently expired image deletes only that
image object/metadata and removes its message reference; an expired conversation deletes
all linked image objects, messages, and enquiry state.

Before removing data, mark the unit and (for conversation deletion) its linked images
`deletion_pending` and deny normal reads of affected content. Delete each private S3 object
idempotently; treat an already
absent object as deleted. For image-only deletion, remove its message reference and image
metadata after the object is absent while retaining otherwise in-policy conversation
content. For conversation deletion, only after all linked objects are absent, remove
messages, enquiry state, image metadata, and other child references; retain the conversation
tombstone as the retry anchor until those removals finish, then remove it last. Never delete
appointment records under this conversation/image policy. If S3 deletion or MongoDB cleanup
fails, retain pending state, record only a redacted error code, and retry with bounded
backoff; if S3 deletion succeeded but MongoDB cleanup failed, the next attempt repeats the
idempotent S3 delete and resumes database cleanup. A backend restart resumes pending work.
Do not report completion until the policy-required data is deleted or inaccessible;
owner-initiated deletion remains separately gated.

The maintenance interval and retry schedule remain conditional on stakeholder approval.
Until OD-004 is approved, do not claim a production retention schedule or apply this
deletion policy to production records.

## Testing and rollout plan

Tests are planned at four levels: deterministic unit tests; Pydantic/OpenAPI contract tests;
service/repository/provider integration tests with synthetic records; and browser-to-API
end-to-end tests across the four workflows. Coverage must include all 87 mapped
requirements, all six branches, urgent preemption and language-detector failure, prompt-
injection resistance, unsupported-language outcomes with and without active enquiries,
explicit-primary and ambiguous multi-intent handling with the original message retained,
two-question cap, session ownership, image validation and each suitability outcome,
successful structured analysis, analysis/storage failures, image-only requests,
single-pass rerouting and loop prevention, stale calendar versions, booking capacity/
idempotency and transaction failures, coordinated deletion and retry, privacy redaction,
accessibility, responsive layouts, and explicit failure behavior. Release accessibility
validation must verify keyboard navigation, visible focus, accessible control names,
announced status changes, readable text, sufficient contrast, and appropriately sized
mobile interaction targets against NFR-008. Use the existing planned browser/manual
validation; this plan does not add an accessibility testing package or other dependency.

Do not install test or runtime packages from this plan. Additional packages remain proposed
dependencies pending approval and are listed in [open-decisions.md](./open-decisions.md).
The [quickstart.md](./quickstart.md) contains the planned validation sequence and expected
results; these commands become runnable after the approved application structure and
dependency manifests exist.

Deployment planning targets Vercel for the frontend and Render for FastAPI, with separately
configured MongoDB Atlas and private AWS S3. Do not provision services or assume an
infrastructure tier. Use the non-sensitive `/health` liveness operation for the hosting
platform's process check; do not expose dependency secrets or customer data in health
responses. Create and verify the declared MongoDB indexes through an idempotent controlled
PyMongo operation before accepting traffic; do not add a migration framework without
approval. Before production, verify HTTPS, allowed origins, cookie/CSRF design, secret
injection, private-bucket policy, Atlas transaction support, approved calendar dates and
capacity, clinical approval, retention policy, redacted LangSmith configuration, accepted
POC performance conditions, and completed accessibility acceptance for all NFR-008
criteria.

## Design validation gate

- Constitution: no proposed stack, scope, safety, privacy, or persistence deviation.
- Requirements: individual mapping is in [requirements-traceability.md](./requirements-traceability.md);
  coverage remains planned until implemented and tested.
- Workflows: all four approved names are present; six and only six request branches are
  defined; unsupported language is an outcome.
- API: A completed text-level inventory of [contracts/openapi.yaml](./contracts/openapi.yaml)
  records 147 internal references as resolving, checks declared path parameters for all 15
  operations, and confirms six values in the request-branch enum. These checks do not
  establish YAML parsing, schema validity, or formal OpenAPI conformance. YAML parsing,
  validation of all 28 schemas, and formal OpenAPI conformance validation of the revised
  contract remain pending; T049 remains gated by TG-005.
- Data/API/workflow consistency: session and owner references, enquiry counter, image IDs,
  capacity/idempotency, and retention lifecycle are cross-referenced in the data model,
  workflow design, and API contract.
- Pending decisions: no pending proposal becomes an approved product rule. Gate owners and
  impact are recorded in [open-decisions.md](./open-decisions.md).
- No implementation, task generation, service provisioning, commit, or push is included.
