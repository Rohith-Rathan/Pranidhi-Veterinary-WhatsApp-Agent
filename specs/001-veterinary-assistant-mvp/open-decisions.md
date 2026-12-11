# Open Decisions: Pranidhi Veterinary AI Assistant MVP

This register separates source-confirmed requirements from proposals and approvals that
remain open. No stakeholder or clinical decision below is considered approved by inclusion
in the specification.

## PRD- and Knowledge-Base-Confirmed

- The latest PRD contains 70 functional requirements, FR-001 through FR-070, with no gaps.
- The project requirements include KB-001 through KB-009 and NFR-001 through NFR-008.
- Section 7 defines four workflows and six conditional request branches.
- The appointment calendar is static, maintained in Markdown, validated by the application,
  and resettable without deleting booking history.
- The existing appointment calendar specifies Asia/Kolkata (UTC+05:30).
- The owner must explicitly confirm an appointment before it is created; a success message
  follows only after successful persistence.
- Clinic clinical approval is required for urgent indicators and guidance before production.

## Proposed Technical Decisions

These are recommended defaults for a simple, maintainable POC. They do not add a new
product feature or override the PRD.

| Area | Recommended default | Status |
| --- | --- | --- |
| Session identity | Keep a non-secret, non-identifying session reference in React memory. Use a separate server-issued `HttpOnly; Secure` cookie as the authorization credential; never expose it to JavaScript, Web Storage, URLs, or logs. Bind the reference and cookie to one owner and check the association on every request. Do not add account registration. | Recommended; pending security review of cookie, cross-origin, and CSRF controls |
| Multiple intents | Apply deterministic urgent checks first. Run Image Analysis once when image understanding is needed, then reroute with the original text intent. Otherwise handle an explicitly stated primary request; ask which non-urgent request to handle first if none is clear. | Recommended default |
| Urgent symptom in unsupported language | If an urgent indicator is recognized, do not return only the ordinary unsupported-language response. Use a clinically approved English urgent fallback and state that the language is unsupported; do not generate an unapproved translation. | Recommended; fallback requires veterinary approval |
| Follow-up reset | Keep the question count with the enquiry. Repeated messages, another image, or elapsed time alone do not reset it. Resume the same concern within 24 hours. Reset only after explicit confirmation of a new problem or another pet. | Recommended from the existing conversation guidance |
| Image-only request and loop prevention | Analyze a valid image once per request. If there is no text, ask what help is needed; clinical context questions count toward the two-question cap. Do not reprocess the same image during rerouting or follow-up unless it is explicitly resubmitted. | Recommended default |
| Slot contention and duplicates | Model configured slot capacity explicitly and enforce `confirmed bookings < capacity` atomically. Do not add a unique index on slot ID. Make repeated confirmation submissions idempotent per session/request. Capacity one is only the current proposal and remains subject to OD-003. | Recommended; transaction support and capacity remain pending |
| Contact number | Require a non-empty number; accept international formatting and do not impose an India-only country code or undocumented digit-length rule. Preserve the supplied form and normalize only when unambiguous. | Recommended default |
| Logs and traces | For structured logs and LangSmith traces, allowlist non-identifying event metadata; redact raw messages, names, phone numbers, session credentials, image content, and private image references before export. Use synthetic content for debugging. | Constitution-aligned; verify trace configuration before POC |
| Retention worker | After OD-004 approval, use a bounded, application-owned maintenance loop in the existing FastAPI/Render service, with MongoDB leases, retryable deletion state, and coordinated S3/MongoDB cleanup. Do not add a scheduler service or infrastructure dependency. | Proposed implementation mechanism; policy and activation cadence remain pending OD-004 |

## Business Decisions Pending Stakeholder Approval

| ID | Proposed decision | Approval needed | Status |
| --- | --- | --- | --- |
| OD-001 | Maximum image size is 5 MB per image; JPEG, JPG, PNG, and WEBP are accepted. | Product owner confirms the limit and owner-facing rejection message. | Pending |
| OD-003 | Exclude past dates and elapsed slots in Asia/Kolkata time; use an explicit configurable capacity per slot; identify who refreshes the static calendar and when. Capacity one is the current proposal, not a unique-slot rule. The current Markdown calendar has no capacity field. It lists 9-15 December 2026 with 30-minute slots. | Clinic/business owner confirms past-slot policy, capacity and its Markdown/config encoding, the calendar refresh owner, and the next approved date range. | Pending |
| OD-004 | Retain POC conversations and uploaded images for 30 days, coordinating MongoDB conversation/reference deletion with matching S3 image-object deletion. Keep appointment-record retention as a separate policy. | Stakeholder approves the period, when the 30-day clock starts, deletion schedule, and separate appointment-record retention. | Pending |
| OD-005 | Target p95 text response within 10 seconds and p95 image-analysis response within 20 seconds, with loading feedback during work. | Product owner accepts targets and the documented POC test conditions, including workload and network/device assumptions. | Pending |

## Clinical Decisions Requiring Veterinary Approval

| ID | Proposed decision | Required approver | Status |
| --- | --- | --- | --- |
| CD-001 | A designated Pranidhi veterinary doctor approves clinical knowledge, urgent indicators, urgent-care guidance, and the English fallback used for recognized urgent symptoms in unsupported languages before production. | Pranidhi designates the veterinary doctor and records approval of the content and fallback. | Pending |
| CD-002 | Development and testing before clinical approval use synthetic test data; unapproved clinical content is not represented as clinic-approved advice. | Confirm this release gate with the project owner and designated veterinary doctor. | Pending confirmation |

## Other Notes

- The retention proposal does not authorize deletion of appointment records. Their retention
  period is a separate open approval.
- The 5 MB limit, calendar filtering/capacity, 30-day retention, and p95 targets are included
  conditionally in `spec.md`; none becomes an approved release requirement until the
  corresponding decision is recorded.
- The PRD does not specify user volume, throughput, service availability, or recovery
  objectives. The POC does not assume an SLA or recovery target; stakeholders may define
  these before production if required.
- Once a pending decision is approved or changed, update this register and the linked
  acceptance criteria in `spec.md`. Do not remove the PRD-confirmed requirement IDs.

## Technical Planning Gates

These items do not block conditional design or synthetic development. They must be resolved
at the stated gate; no pending proposal is treated as an approved production decision.
The `TG-###` values below identify existing technical gates for task traceability; they do
not approve or change any decision.

| Gate ID | Decision / dependency | Blocks | Required resolution |
| --- | --- | --- | --- |
| TG-001 | Session credential transport and Vercel-to-Render cookie/CSRF policy | Session API implementation and deployment | Security review confirms the non-secret client reference plus `HttpOnly` cookie design satisfies the prohibition on browser-stored credentials; configure exact origins and anti-CSRF checks. |
| TG-002 | MongoDB Atlas transaction capability for capacity reservation plus booking persistence and (if stored separately) follow-up-counter plus question-message persistence | Appointment and follow-up enforcement implementation | Verify the selected Atlas configuration supports the required multi-document transactions; do not assume a paid tier or substitute an unreviewed consistency design. |
| TG-003 | Supporting runtime packages (`anthropic`, `boto3`, `langsmith`, `uvicorn`, `python-multipart`) | Dependency manifests, provider integration, and deployment startup | Confirm the exact package choices/versions before adding them; these enable approved services but are not named as dependencies in the approved stack. |
| TG-004 | Proposed test packages (`pytest`, `pytest-asyncio`, `httpx`, `vitest`, `@testing-library/react`, `@testing-library/user-event`, and `@playwright/test`) | Dependency manifests and automated-test setup only | Confirm project approval and compatibility before adding any package; none is installed or assumed by this plan. |
| TG-005 | Full OpenAPI conformance validator (`openapi-spec-validator`) | Claiming formal OpenAPI conformance | Approval and package compatibility remain pending. Internal references received a text-level inventory check; YAML parsing and full OpenAPI conformance have not been claimed. |
| TG-006 | Python and Node.js runtime version pins | Dependency manifests, local setup, and deployment | The PRD/constitution specify languages but not runtime versions. Select compatible versions during implementation readiness review; no version is assumed by this plan. |
| TG-007 | Meaning of “5 MB” at the byte boundary | Image validation acceptance test | Product owner confirms decimal MB versus MiB before turning OD-001 into a release gate. |
| TG-008 | Authorized operator and invocation procedure for repeated demo calendar reset | Calendar reset implementation and operation | Confirm an authorized operator and controlled procedure. The design has no public owner endpoint or staff dashboard; the reset must preserve historical appointment records and must not run against production without an explicit business operation. |
| TG-009 | Owner-initiated `DELETE /sessions/current` API operation | Public API scope and any deletion UI | This operation is conditional in the OpenAPI plan because the spec does not define owner-initiated deletion. Product owner must approve it before implementation/exposure; scheduled retention deletion remains a backend lifecycle operation. |

## Gate Summary

- **All implementation:** No blocker. Conditional design and synthetic-data implementation may proceed.
- **Specific modules:** Session authorization awaits its security design review; appointment capacity awaits Atlas transaction capability and the approved capacity configuration; calendar reset awaits an authorized operator and procedure; retention execution awaits an approved deletion policy; the optional owner-deletion endpoint awaits product approval.
- **Dependency manifests and test setup:** Runtime versions and supporting/test package approvals remain pending and block adding those dependencies or claiming executable quickstart commands.
- **Deployment:** Do not deploy production data until session/cookie controls, Atlas transaction support, approved calendar dates/capacity, and retention operations are verified. No paid infrastructure tier is assumed.
- **Production release:** Block clinical responses until CD-001 approval; block release of the proposed image cap, calendar filtering/capacity, retention period, and latency gates until their respective approvals in OD-001/003/004/005. Development and testing must use synthetic data until CD-002 is confirmed.
