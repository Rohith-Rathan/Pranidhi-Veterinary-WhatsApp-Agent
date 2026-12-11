# Logical Data Model: Pranidhi Veterinary AI Assistant MVP

## Status and boundaries

This is a planned logical MongoDB model, not an implemented schema. MongoDB Atlas with
PyMongo Async is the only approved operational store. Uploaded image bytes remain in
private AWS S3; the Markdown knowledge base remains the source for topic, catalogue,
workflow, and configured calendar content.

All timestamps are stored as UTC instants and rendered in the configured locale. Appointment
slot identity is derived from the static calendar's slot ID and Asia/Kolkata local start
time. Owner and pet facts are written only from explicit owner input or confirmation.
Model-inferred facts may remain transient workflow context but MUST NOT be persisted as
confirmed owner or pet facts.

## Entities and fields

### PetOwner

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated. |
| `name` | string, optional | Owner supplied; required before a confirmed booking. |
| `contact_number` | string, optional | Owner supplied; non-empty before booking; accept international formatting without an India-only assumption. |
| `created_at`, `updated_at` | UTC datetime | Server timestamps. |

Create the minimal owner record when a session is established. Do not collect or store name
or phone number just to start a conversation. Do not make phone number globally unique; a
contact number may be shared by household members.

### Pet

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated. |
| `owner_id` | ObjectId | Required reference to `PetOwner`. |
| `name` | string, optional | Owner supplied; required for booking. |
| `species` | string, optional | Owner supplied; required for booking. |
| `breed` | string, optional | Owner supplied, never inferred. |
| `age` | string, optional | Owner supplied; preserve the supplied form and do not infer precision or convert units. |
| `confirmed_fields` | string array | Fields explicitly supplied or confirmed by the owner. |
| `created_at`, `updated_at` | UTC datetime | Server timestamps. |

The API that creates or edits a pet accepts owner-provided values only. Claude output,
image observations, and inferred species/breed/age are never written to these fields.
Appointment submissions may update the owner's/pet's records only with the values the
owner explicitly confirmed on the booking form.

### Session

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated. |
| `session_id` | opaque non-identifying string | Client-visible resource reference; not an authorization credential. |
| `owner_id` | ObjectId | Required owner association. |
| `credential_digest` | string | Digest of the separate server-issued cookie credential; raw credential is never stored. |
| `csrf_digest` | string | Digest of the in-memory anti-CSRF value; raw value is never logged or stored in Web Storage. |
| `status` | enum | `active`, `closed`, `deletion_pending`, `deleted`. |
| `created_at`, `last_activity_at` | UTC datetime | Server timestamps. |
| `expires_at` | UTC datetime, optional | Set only when an approved session retention/expiry policy exists. |

The recommended transport is a non-secret session reference in React memory plus a
server-issued `HttpOnly; Secure` cookie for authorization. Do not put credentials in
`localStorage`, `sessionStorage`, URLs, analytics, logs, or LangSmith. The cookie/CORS/CSRF
design remains subject to security review; see [open-decisions.md](./open-decisions.md).
Every lookup must bind both the session reference and credential to the same `owner_id`.
The server issues/rotates a CSRF value for state-changing requests, returns it only for
in-memory use, and stores only its digest.

### Conversation

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated conversation ID. |
| `session_id` | string | Required parent session. |
| `owner_id` | ObjectId | Required; checked against the authorized session on every operation. |
| `status` | enum | `active`, `closed`, `deletion_pending`, `deleted`. |
| `language_preference` | `en`, `hi`, `te`, `bn`, optional | Owner-selected preference; detection remains per incoming message. |
| `current_enquiry_id` | ObjectId, optional | Active enquiry reference. |
| `created_at`, `last_activity_at` | UTC datetime | Server timestamps. |
| `retention_expires_at` | UTC datetime, optional | Set only after the retention start point is approved. |
| `deletion_lease_until`, `deletion_next_attempt_at` | UTC datetime, optional | Expiring worker claim and retry schedule for coordinated cleanup. |
| `deletion_attempts` | integer | Retry count; operational metadata only. |

### ConversationMessage

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated message ID. |
| `conversation_id`, `session_id`, `owner_id` | references | Required; ownership validated before read/write. |
| `enquiry_id` | ObjectId, optional | Existing active enquiry association when applicable; unsupported-language input may reference but never mutate it. Absent when no enquiry is active. |
| `sender` | enum | `owner`, `assistant`, `system`. |
| `text` | string | Persist conversation text only as required for continuity and approved retention. |
| `image_ids` | ObjectId array | References validated uploads; never S3 URLs or object credentials. |
| `workflow_result` | object, optional | Validated route/outcome and safe structured result; excludes secrets and unnecessary PII. |
| `created_at` | UTC datetime | Server timestamp; message ordering uses timestamp plus `_id`. |

Use cursor-based history retrieval. Do not log message text or send it to LangSmith unless
an explicitly approved redaction policy permits a specific synthetic-safe field.

### EnquiryState

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated enquiry ID. |
| `conversation_id`, `session_id`, `owner_id` | references | Required ownership chain. |
| `pet_id` | ObjectId, optional | Only an owner-confirmed pet reference. |
| `primary_concern` | string, optional | Minimal conversation context; not a diagnosis. |
| `language` | enum | Supported language code only. |
| `intent` | enum | One of six routing branches. Unsupported language is a message/workflow outcome, not an enquiry or branch. |
| `clinical_question_count` | integer | 0–2; authoritative counter enforced by backend. |
| `status` | enum | `open`, `completed`, `urgent`. |
| `new_enquiry_confirmed_at` | UTC datetime, optional | Written only after explicit owner confirmation of a new problem or another pet. |
| `created_at`, `last_activity_at` | UTC datetime | Server timestamps. |

The counter is not reset by repeated messages, image uploads, or elapsed time alone. Resume
the same concern within 24 hours; start a new enquiry only after explicit owner confirmation.
An unsupported-language response with no actionable intent does not create an
`EnquiryState`. It leaves `Conversation.current_enquiry_id` and any active enquiry's
question count unchanged; if no enquiry is active, the message has no enquiry association
and no question count. A valid urgent-symptom route may create an urgent enquiry or mark the
active enquiry urgent, but must preserve its existing question count. Unsupported language
is recorded in the message/workflow outcome, not as `EnquiryState.language` or an intent.
Persist each delivered clinical question and its counter update consistently. If they remain
separate MongoDB documents, use a transaction; otherwise co-locate the authoritative counter
and question-delivery state so they can be updated atomically.

The image-loop guard is transient LangGraph invocation state, not a permanent enquiry
restriction: one image ID is analyzed at most once during a message request; an explicit
resubmission in a later request may be processed again.

### ImageAsset

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated image ID. |
| `session_id`, `owner_id`, `conversation_id` | references | Required; checked before retrieval or analysis. |
| `enquiry_id` | ObjectId, optional | Associated enquiry. |
| `s3_object_key` | string | Private server-generated object key; never returned as a public URL. |
| `media_type` | enum | JPEG, PNG, or WEBP; `JPG` normalizes to JPEG. |
| `size_bytes` | integer | Positive and no greater than the configured maximum. The proposed 5 MB value is not a release gate until approved. |
| `status` | enum | `validated`, `analysis_complete`, `rejected`, `deletion_pending`, `deleted`. |
| `observations` | object, optional | Validated visible observations and limitations; never a confirmed diagnosis. |
| `uploaded_at`, `expires_at` | UTC datetime | `expires_at` is set only under an approved retention policy. |
| `deletion_lease_until`, `deletion_next_attempt_at` | UTC datetime, optional | Expiring worker claim and retry schedule for coordinated cleanup. |
| `deletion_attempts` | integer | Retry count; operational metadata only. |

MongoDB stores metadata and references only. The backend validates file signature and size,
streams the original to private S3, persists metadata, and only then makes its ID available
to LangGraph. If persistence fails after S3 upload, attempt compensating object deletion;
retain a redacted operational failure record if cleanup itself fails.

### CalendarSlot

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated runtime projection. |
| `calendar_version`, `slot_id` | string | Derived from the approved static Markdown calendar. |
| `starts_at_utc` | UTC datetime | Derived from Asia/Kolkata local date/time. |
| `timezone` | string | `Asia/Kolkata` for current calendar. |
| `configured_status` | enum | `available`, `unavailable`. |
| `capacity` | integer | Explicit configurable capacity; proposed capacity one remains pending OD-003 approval and MUST NOT be enforced unless approved. |
| `reserved_count` | integer | Updated atomically and never greater than `capacity`. |
| `updated_at` | UTC datetime | Server timestamp. |

The Markdown calendar is the configured source. MongoDB holds operational booking/capacity
state only. The current Markdown contains binary availability and no capacity field; the
capacity source/encoding must be approved before implementation, and this plan does not
modify the existing calendar. Availability responses carry the active `calendar_version`;
validation and confirmation requests must provide that version so a reset or calendar update
invalidates stale selections. A demonstration reset increments `calendar_version` and
rebuilds operational capacity from the approved Markdown source without deleting previous
appointment records. Capacity counts are scoped to the current version; concurrent bookings MUST NOT exceed the
approved capacity. A one-booking-per-slot limit applies only if OD-003 approves capacity
one. Do not reset a production calendar without an explicit business operation. The planned reset is a
controlled backend maintenance action, not a public owner API or staff dashboard; the
authorized operator and invocation procedure need approval before implementation. Do not
add a unique index on `slot_id` in the appointments collection; enforce configured
capacity, not single-booking uniqueness.

### AppointmentBooking

| Field | Type | Rules |
| --- | --- | --- |
| `_id` | ObjectId | Server generated; public `appointment_id` is a separate opaque confirmation reference. |
| `appointment_id` | string | Unique server-generated ID. |
| `owner_id`, `pet_id`, `session_id`, `conversation_id` | references | Required after explicit owner confirmation; all relationships validated. |
| `slot_id`, `calendar_version` | string | Must match a currently configured slot. |
| `owner_snapshot`, `pet_snapshot` | objects | Only explicitly owner-confirmed fields needed for booking confirmation. |
| `appointment_reason` | string | Owner supplied; collect only as required by the PRD. |
| `status` | enum | `confirmed` after successful commit; no success-shaped pending record returned as confirmed. |
| `idempotency_key` | string | Owner/session-scoped key; repeated confirmation returns the existing result. |
| `created_at` | UTC datetime | Server timestamp. |

Appointment retention is separate from conversation/image retention and has no TTL/indexed
auto-delete until stakeholder approval. A booking is confirmed only after the backend has
revalidated the slot and persisted the capacity update and booking successfully.
Within one transaction, the capacity update matches the active `calendar_version`, `slot_id`,
`configured_status: available`, and `reserved_count < capacity` before incrementing. A
zero-match update aborts the transaction. Repeated `(session_id, idempotency_key)` requests
return the existing booking only when the canonical payload matches; otherwise they conflict.

## Relationships

- One `PetOwner` may have multiple `Pet` records and `Session` records.
- One `Session` has one or more `Conversation` records; each conversation has ordered
  `ConversationMessage` records and `EnquiryState` records.
- An enquiry may reference owner-confirmed pets and validated image assets.
- An appointment links its owner, pet, session, conversation, and configured calendar slot.
- Image binaries are in S3; MongoDB contains only metadata and private object keys.
- Calendar availability originates in Markdown; booking and capacity state originates in
  MongoDB after backend validation.

## Indexes and invariants

- `sessions`: unique `session_id`; unique `credential_digest`; secondary `(owner_id, status)`.
- `conversations`: `(session_id, last_activity_at)`; `(owner_id, status)`; retention scan by
  `(status, retention_expires_at, deletion_next_attempt_at, deletion_lease_until)`.
- `messages`: `(conversation_id, created_at, _id)` for stable cursor pagination.
- `enquiries`: `(conversation_id, status, last_activity_at)`.
- `images`: `(session_id, uploaded_at)` and retention scan by
  `(status, expires_at, deletion_next_attempt_at, deletion_lease_until)`.
- `calendar_slots`: unique `(calendar_version, slot_id)`; `(starts_at_utc, configured_status)`.
- `appointments`: unique `appointment_id`; unique `(session_id, idempotency_key)`; non-unique
  `(calendar_version, slot_id, status)` for capacity enforcement. No unique slot-only booking
  index.
- Do not use MongoDB TTL deletion for conversations or images: it cannot coordinate S3
  object deletion. The approved retention process must delete/reconcile S3 objects and
  MongoDB references together, retaining a retryable deletion state on failure.
- Multi-document capacity reservation and booking insertion require an Atlas transaction.
  The same capability is needed if enquiry counters and delivered question messages remain
  separate records. Verify transaction support in the selected deployment configuration
  before implementing those writes; do not assume a paid tier or silently replace the
  consistency model.

## Retention and deletion lifecycle

The 30-day conversation/image period, retention start point, and scan/retry schedule are
proposals only. Until approved, use synthetic test records and do not claim a production
retention schedule. Once approved, the existing FastAPI backend runs the proposed
application-owned maintenance loop; no external scheduler is assumed. The loop claims due
conversations or images with expiring MongoDB leases and marks the affected unit
`deletion_pending` so normal reads are denied. Delete private S3 objects idempotently. For
an independently expired image, remove its message reference and image metadata after the
object is absent while retaining otherwise in-policy conversation content. For an expired
conversation, delete all linked image objects first, then image metadata, messages, and
enquiry state; keep the conversation tombstone until child records and objects are cleaned,
and remove it last. A transient failure leaves the record pending with a retry time; a
restart or another backend instance can resume after the lease expires. Do not report
completion until policy-required data is deleted or inaccessible. Appointment records are
excluded until their separate retention period is approved.
