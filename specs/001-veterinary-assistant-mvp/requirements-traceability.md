# Requirements Traceability: Pranidhi Veterinary AI Assistant MVP

## Status

This is a **planned** mapping, not implemented or tested functionality. Source IDs were
verified against PRD V2.0 and the specification: FR-001–FR-070, KB-001–KB-009, and
NFR-001–NFR-008 (87 total). Test references below name planned validation cases; they do
not claim a test suite exists or has passed.

## Component and test key

- **UI**: planned React frontend (`pages`, `features`, shared components).
- **API**: planned operation in [contracts/openapi.yaml](./contracts/openapi.yaml).
- **W**: workflow section in [plan.md](./plan.md): W1 initial interaction; W2 main
  LangGraph; W3 pet health; W4 image analysis.
- **DM**: entity or invariant in [data-model.md](./data-model.md).
- **T**: planned test group: `UT` deterministic unit; `CT` contract/schema; `IT` integration;
  `E2E` browser-to-API; `SEC` privacy/authorization; `A11Y` accessibility.

## Functional requirements

| ID | Planned component/workflow/API/data model | Planned verification |
| --- | --- | --- |
| FR-001 | UI public homepage introducing Pranidhi Veterinary Diagnostics | E2E homepage content and navigation |
| FR-002 | UI public-site chat action opening the chatbot | E2E action opens chat without losing the initial state |
| FR-003 | Responsive public-site and chatbot layouts | E2E phone/tablet/desktop viewport matrix; A11Y |
| FR-004 | UI clinic information sourced only from approved clinic configuration | CT configuration source; E2E configured contact/services display |
| FR-005 | Chat UI: branding, welcome, messages, composer, image attachment, history, loading and errors | E2E chat controls, history, upload and loading/error states |
| FR-006 | Chat entry with no mandatory language-selection step | E2E send first message without choosing a language |
| FR-007 | Configurable default welcome message at the public UI configuration boundary | CT configured value; E2E configured first-visit welcome |
| FR-008 | `POST /sessions`, `GET /sessions/current`; `Session` | SEC session creation/restoration |
| FR-009 | `ConversationMessage` persistence in MongoDB | IT persistence and DB failure |
| FR-010 | W1 context restoration; `Conversation` | SEC owner-bound continuity |
| FR-011 | UI locales and W2 language policy | E2E English, Hindi, Telugu, Bengali |
| FR-012 | W2 language identification; session initialization | IT detection and browser-language fallback |
| FR-013 | `PATCH /sessions/current/preferences`; `Conversation.language_preference`; W2 | E2E continuity and explicit selection |
| FR-014 | W2 translation/response boundary | UT terminology and urgency preservation |
| FR-015 | W2 configured unsupported-language response outcome; no new enquiry without actionable intent | E2E configured response with no active enquiry and with an active enquiry; verify existing ID/count preservation |
| FR-016 | FastAPI message service invokes W2 | IT graph invocation and provider failure |
| FR-017 | W2 Claude language/intent identification | IT language and intent response validation |
| FR-018 | W2 six-branch router | UT exactly six branch labels |
| FR-019 | Backend deterministic guard services | UT safety precedence independent of model |
| FR-020 | W2 conditional edges to six branches | CT route enum; E2E branch matrix |
| FR-021 | LangGraph request state, `Conversation`, optional `EnquiryState`, and message/image references | IT restore context, retrieved refs, follow-up state, images and response; unsupported outcome preserves active enquiry or creates none |
| FR-022 | `ConversationMessage` and workflow result | IT response persistence/failure behavior |
| FR-023 | W2 urgent preflight and Urgent Symptoms branch | UT urgent route on initial/follow-up input |
| FR-024 | Approved urgent guidance from workflow Markdown | UT configured guidance and no invention |
| FR-025 | Urgent branch before routine questions | E2E no routine question before urgent response |
| FR-026 | Approved language templates and urgent response-language resolver | E2E supported-language urgent cases; detector outage/unsupported input uses only the approved fallback |
| FR-027 | Clinical approval release gate | Release checklist; synthetic-only test fixture |
| FR-028 | W3 supported health-category classifier | UT five category outcomes |
| FR-029 | W3 allowlisted topic retrieval | IT correct topic file per category |
| FR-030 | W3 missing-information evaluation | UT missing-context cases |
| FR-031 | W3 bounded follow-up generation | UT relevant question output validation |
| FR-032 | `EnquiryState.clinical_question_count` and atomic question delivery | UT/IT cap at two across retries, follow-ups and images; no reset on unsupported input |
| FR-033 | W3 answer-update-reassess transition | IT enquiry state across messages |
| FR-034 | W3 targeted topic/workflow Markdown retrieval | IT relevant-only retrieval |
| FR-035 | W3 assessment input builder | IT uses owner-confirmed data and validated image observations |
| FR-036 | W3 preliminary assessment format | CT response shape and uncertainty |
| FR-037 | Backend medical-safety guard | UT diagnosis/prescription/outcome prohibitions |
| FR-038 | `POST /conversations/{conversation_id}/images`; UI upload | CT multipart and E2E upload |
| FR-039 | API file validator and `ImageAsset.media_type` | UT JPEG/JPG, PNG, WEBP allowlist |
| FR-040 | API configurable maximum and file signature validator | CT 413/415; pending 5 MB approval gate |
| FR-041 | S3 adapter with private bucket policy | IT private object access/no public URL |
| FR-042 | `ImageAsset` metadata | IT metadata and owner/session linkage |
| FR-043 | W1 image reference preparation | IT metadata exists before W4 invocation |
| FR-044 | W4 image analysis workflow | IT workflow invocation and failure branch |
| FR-045 | W4 S3 retrieval through private server-side key; owner-authorized `GET /conversations/{conversation_id}/images/{image_id}` | SEC owner authorization; IT retrieval failure |
| FR-046 | W4 image/context input builder | IT correct conversation context |
| FR-047 | W4 validated observation response | UT observation-only/no-diagnosis output |
| FR-048 | Backend image relevance/quality validation | UT pet/relevance/quality outcomes |
| FR-049 | Image validation outcomes | E2E reject, clarify, re-upload paths |
| FR-050 | Pydantic structured analysis result | CT required fields and invalid-model-output rejection |
| FR-051 | W4 rejects unsuitable observations | UT no invalid result enters W3 |
| FR-052 | W4 return-to-W2 state transition | E2E original intent/context retained; no loop |
| FR-053 | Product catalogue retrieval service | IT `catalogues/products.md` only |
| FR-054 | W2 Product Query branch | E2E response grounded in catalogue |
| FR-055 | Product response guard | UT no unsupported price/stock/medical claim |
| FR-056 | Diagnostic catalogue retrieval service | IT `catalogues/diagnostic-tests.md` only |
| FR-057 | W2 Diagnostic Query branch | E2E catalogue-grounded response |
| FR-058 | Diagnostic response guard | UT no more than two tests, general purpose, and veterinarian-determined suitability |
| FR-059 | Diagnostic missing-information guard | UT no invented price/time/sample/availability |
| FR-060 | W2 Appointment branch | E2E appointment request routing |
| FR-061 | `GET /appointments/availability`; Markdown calendar | IT configured 30-minute slots, Asia/Kolkata timestamps, and no claim of verified clinic hours |
| FR-062 | `AvailabilityResponse` and `CalendarSlot` | CT slot schema; E2E only configured options |
| FR-063 | UI slot selection and booking validation | E2E select configured slot |
| FR-064 | `POST /appointments/validate`; `CalendarSlot.calendar_version` | CT stale-version/invalid-slot handling; IT calendar and capacity revalidation |
| FR-065 | Slot unavailable error response | CT 409; E2E reselection |
| FR-066 | Appointment Pydantic details; `PetOwner`, `Pet`, `AppointmentBooking` | CT required fields and international phone input |
| FR-067 | `POST /appointments`; explicit confirmation, versioned capacity transaction and idempotency | SEC no booking before owner confirmation; IT concurrent capacity, transaction rollback/retry and idempotent replay |
| FR-068 | `AppointmentBooking` MongoDB persistence | IT save failure and relationship integrity |
| FR-069 | Booking response from persisted record | E2E actual ID/owner/pet/date/time/clinic |
| FR-070 | Controlled static-Markdown reset and versioned slot projection | IT reset restores approved availability/version without deleting bookings |

## Knowledge-base requirements

| ID | Planned component/workflow/API/data model | Planned verification |
| --- | --- | --- |
| KB-001 | W2/W3 targeted Markdown loader | IT query-to-allowlisted-document mapping |
| KB-002 | Retrieval service never loads the entire knowledge base per request | UT requested files only |
| KB-003 | W3 category-to-topic file mapping | IT five topic cases |
| KB-004 | Product Query to `catalogues/products.md` | IT product-only retrieval |
| KB-005 | Diagnostic Query to `catalogues/diagnostic-tests.md` | IT diagnostic-only retrieval |
| KB-006 | Appointment branch to `catalogues/appointment-calendar.md` | IT configured calendar source |
| KB-007 | W1–W4 apply relevant workflow guidance | IT branch-specific guidance |
| KB-008 | Retrieval/provider failure response guards | UT unavailable information is not invented |
| KB-009 | Keep existing `catalogues/`, `topics/`, `workflow/` paths | Review gate; content-change regression test |

## Non-functional requirements

| ID | Planned component/workflow/API/data model | Planned verification |
| --- | --- | --- |
| NFR-001 | Responsive React UI | E2E phone/tablet/desktop viewport checks |
| NFR-002 | UI loading states for AI, retrieval, upload, and booking; conditional p95 targets | E2E progress feedback across operations; approved-condition performance test |
| NFR-003 | FastAPI authorization, input validation, HTTPS deployment, private S3 | SEC cross-owner session/conversation/booking access, secret scan, upload validation |
| NFR-004 | Minimal owner/pet fields; scheduled, retryable MongoDB/S3 retention reconciliation | SEC field minimization, deletion lifecycle, partial-failure retry and access denial with synthetic data; retention approval gate |
| NFR-005 | Central errors and provider/repository adapter boundaries | IT injected Claude/Mongo/S3/retrieval/graph failures |
| NFR-006 | Modular source tree and independently maintained Markdown/config | Architecture review; content-routing regression test |
| NFR-007 | Structured logs and LangSmith redaction allowlist | SEC assert no raw text, contact, credentials, or image refs |
| NFR-008 | Accessible semantic UI controls and status feedback | A11Y keyboard, focus, contrast and screen-reader status checks |

## Coverage status

Planned mappings: **70 FR + 9 KB + 8 NFR = 87/87**. Implemented: **0**. Tested: **0**.
The planned test groups become evidence only after implementation, approval of proposed
dependencies, and execution of the corresponding tests.
