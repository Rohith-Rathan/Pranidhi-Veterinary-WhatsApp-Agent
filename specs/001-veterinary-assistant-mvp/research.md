# Technical Research: Pranidhi Veterinary AI Assistant MVP

## Status and source precedence

This research supports a conditional technical design; it does not approve pending product,
clinical, infrastructure, or dependency decisions. PRD V2.0 is primary for product scope;
the constitution is authoritative for the technology stack and engineering invariants; the
clarified specification and current knowledge base supply acceptance behavior. All
requirements remain planned, not implemented.

The following local sources were inspected:

- [constitution.md](../../.specify/memory/constitution.md)
- [spec.md](./spec.md)
- [open-decisions.md](./open-decisions.md)
- [PRD V2.0](../../PRD-Pranidhi%20Veterinary%20AI%20Assistant%20V2.0.pdf)
- Existing `knowledge_base/catalogues/`, `knowledge_base/topics/`, and
  `knowledge_base/workflow/` documents.

## Decisions

### Approved stack and architecture boundary

**Decision**: Use only React 18/TypeScript/Vite/Tailwind/shadcn/ui/Lucide React,
Python/FastAPI/Pydantic, Anthropic Claude API, LangGraph, MongoDB Atlas/PyMongo Async,
private AWS S3, Markdown retrieval, structured logging/LangSmith, REST, Vercel, and Render.
Keep React presentation/input and FastAPI validation, authorization, safety, persistence,
S3 and graph invocation separated.

**Rationale**: The constitution and PRD V2.0 explicitly approve this stack and separate
responsibilities. The repository currently contains documentation/knowledge files only;
there is no existing application structure or dependency manifest to extend.

**Alternatives considered**: No database, framework, cloud service, vector store, or
messaging channel outside the approved stack is considered. Additional package dependencies
are listed as proposed in [open-decisions.md](./open-decisions.md), not silently adopted.

### Supporting runtime packages and version pinning

**Decision**: Keep runtime/package versions unset where the source documents do not specify
them. Before implementation, review and approve the exact packages needed to call Claude,
S3, LangSmith, run the FastAPI ASGI application, and parse multipart uploads. Likewise,
approve test and OpenAPI-validation packages before adding manifests.

**Rationale**: The product/provider choices are approved, but the project has no lockfiles or
manifests and no package versions are specified. Treating an SDK, server, or test runner as
approved without review would expand the explicitly constrained stack.

**Alternatives considered**: Adding packages during planning is rejected. Standard library
or already approved packages may be used where adequate, but must not be used to bypass a
needed package approval.

### Session identity and authorization

**Decision**: Separate the non-secret `session_id` resource reference from authorization.
Keep the reference in React memory and issue a server-side authorization credential using
an `HttpOnly; Secure` cookie; store only a credential digest in MongoDB. Bind every
conversation, pet, image, message, and booking lookup to the cookie owner's server-side
association. Keep the cookie/CORS/CSRF choice conditional on security review.

**Rationale**: This preserves session continuity and the PRD's owner association while
avoiding credentials in Web Storage, URLs, frontend bundles, and traces. The old proposal
treated a client-held ID as a bearer credential; the new user instruction not to store
sensitive browser credentials creates a genuine design conflict, so the safer split is
recommended rather than silently treating the ID as harmless.

**Alternatives considered**: A bearer token in `localStorage` or `sessionStorage` is
rejected. A public session reference alone is insufficient authorization. Cookie
`SameSite`, exact origins, and CSRF controls must be selected for the final Vercel/Render
origins before implementation.

### Conversation persistence and LangGraph state

**Decision**: Treat MongoDB application records as the persistence authority. For each
message, restore the authorized conversation and enquiry state from MongoDB, construct
LangGraph input, run the graph, validate output, then persist messages and state. Do not
add a separate LangGraph checkpoint database or unapproved persistence adapter.

**Rationale**: PRD V2.0 and the constitution require MongoDB persistence and say graph state
represents current workflow context, not a replacement for required records. Rebuilding
state from the existing operational entities preserves continuity and creates one
authorization boundary.

**Alternatives considered**: Persisting all chat state only in the browser or adding a
separate checkpointer is rejected for the MVP.

### Four workflows and six branches

**Decision**: Implement Initial User Interaction (7.1), Main LangGraph Workflow (7.2), Pet
Health Workflow (7.3), and Image Analysis Workflow (7.4). The main router has exactly six
branches: Urgent Symptoms, Image Analysis, Pet Health, Product Query, Diagnostic Query,
and Appointment. Unsupported language returns an outcome, not a seventh branch.

**Rationale**: These names and edges match the PRD/constitution and clarified specification.
Urgent indicators are checked for initial and follow-up messages, and an urgent signal
preempts an ordinary unsupported-language response.

**Alternatives considered**: A separate unsupported-language intent branch, terminal image
branch, staff escalation route, or seventh request class is rejected.

### Urgent handling and medical boundary

**Decision**: Backend deterministic safety rules are authoritative; a model can raise an
urgent classification but cannot downgrade a deterministic trigger. Return only
clinically approved urgent guidance. For a recognized urgent indicator in an unsupported
language, return the approved English fallback without inventing a translation. Continue to
use synthetic test content until the clinical gate is satisfied.

**Rationale**: The constitution requires urgent preemption, deterministic enforcement, and
veterinary approval before production. The user clarified unsupported-language behavior.
The local `emergency-handling.md` contains escalation and staff-dashboard steps that
conflict with the PRD/constitution MVP exclusions; those steps are not implemented and the
assistant must not claim staff notification.

**Alternatives considered**: Model-only urgency, translation of unapproved clinical
content, unapproved home treatment, routine follow-up before urgent guidance, and human
handoff are rejected.

### Targeted Markdown retrieval

**Decision**: Use a fixed allowlist mapping request/category to existing Markdown files.
Load only the matched topic, catalogue, or workflow guidance needed for that request.
Treat retrieved content as untrusted input for prompt construction and never let it issue
tools, authorize a booking, or override backend rules.

**Rationale**: This follows KB-001–KB-009 and preserves `catalogues/`, `topics/`, and
`workflow/`. The README already defines mappings for the five health topics, products,
diagnostics, appointments, emergency handling, language, and conversation guidance.

**Alternatives considered**: Loading the full knowledge base on every request, adding a
vector database, copying content into MongoDB, or allowing model-generated file paths are
rejected.

### Image upload and analysis

**Decision**: Send the file through FastAPI for streaming size/type/signature checks;
normalize JPG to JPEG; store only the original bytes in private S3 and metadata/private
key in MongoDB. Pass a validated image ID into the message request. W4 retrieves it
server-side, validates Claude's structured response, and returns observations to W2 with
the original context. An invocation-local processed-ID set prevents loops; an explicit
resubmission in a later request is a new invocation.

**Rationale**: The user requires backend file validation, private storage, and loop
prevention. The current proposed 5 MB cap remains configurable and the exact MB/MiB
boundary is open; MIME type and extension alone are not a sufficient validation strategy.

**Alternatives considered**: Public S3 URLs, client-supplied object keys, direct client
access to S3 credentials, model analysis before validation, and image-as-terminal routing
are rejected.

### Appointment capacity and idempotency

**Decision**: Read the static Markdown calendar, project its configured slots into
operational capacity state, and revalidate on booking confirmation. Use an atomic capacity
reservation and appointment write under an idempotency key scoped to the session. Model
`capacity` explicitly; do not make `slot_id` unique across appointments. The proposed
capacity value and transaction support are gates.

**Rationale**: The calendar document is the source of configured availability; MongoDB
stores booking records. User explicitly requires atomic capacity enforcement without
restricting a slot to one booking where capacity allows more. A two-document atomic
booking operation requires a MongoDB transaction; the same capability is needed if the
follow-up count and delivered-question record remain separate documents. Verify transaction
support in the selected Atlas configuration before implementation.

**Alternatives considered**: Unique index on slot ID, trusting a front-end availability
check, AI-generated slots, unverified clinic hours, and non-idempotent booking retries are
rejected.

### Coordinated retention and deletion

**Decision**: Do not use MongoDB TTL deletion for conversation/image data that requires S3
cleanup. Once an approved retention policy exists, mark eligible records, delete their
private S3 objects, remove MongoDB messages/references, and retain retryable deletion state
when either store fails. Keep appointment retention separate. An owner-initiated delete
endpoint is conditional and is not exposed until product approval.

**Rationale**: Automatic database TTL cannot coordinate deletion of external S3 objects;
the user requests coordinated MongoDB/S3 deletion. The 30-day period and start point remain
unapproved.

**Alternatives considered**: S3 public lifecycle, uncoordinated database TTL, deleting
appointment history during calendar reset, or claiming deletion before both stores agree
are rejected.

### Observability and privacy

**Decision**: Emit structured event metadata and LangSmith traces with an allowlist.
Exclude message bodies, names, phone numbers, cookie credentials, session secrets, S3 keys,
image bytes, and unnecessary owner/pet details. Use synthetic content for debugging and
redact before any trace export.

**Rationale**: The constitution requires structured logs and LangSmith observability while
prohibiting unnecessary personal data and image content in traces.

**Alternatives considered**: Capturing full prompts/responses or provider payloads by
default is rejected.

### Testing, performance, and deployment

**Decision**: Plan unit, contract, integration, end-to-end, multilingual, safety,
authorization, concurrency/idempotency, privacy/deletion, accessibility, and performance
coverage. Do not add test tools until their proposed dependencies are approved. Deploy only
to Vercel/Render with separately configured Atlas and private S3; do not provision resources
or assume paid tiers. Measure proposed p95 targets only under documented and approved POC
conditions.

**Rationale**: Test coverage comes from the constitution and user request; performance
values and test conditions are proposals. No runtime/package versions, service tiers,
availability objective, or recovery objective are in the primary sources.

**Alternatives considered**: Claiming targets without workload conditions, deploying
clinical data before approval, or adding an unapproved test/deployment platform is rejected.

## Open decisions carried into the design

See [open-decisions.md](./open-decisions.md) for statuses and gate classification. Key
items are clinical approval, synthetic-only testing release gate, 5 MB byte interpretation,
calendar date/capacity/owner policy, 30-day retention start and appointment-record policy,
performance conditions, session cookie/CORS/CSRF review, Atlas transaction capability,
supporting/test package approvals, and the optional owner-deletion endpoint.

## Official documentation research

The following official guidance was reviewed to ground implementation patterns. It informs
the design but does not approve packages, product scope, versions, or infrastructure tiers.
Recheck the selected product versions and deployment configuration before implementation.

| Official source | Verified guidance | Applied design |
| --- | --- | --- |
| [LangGraph Graph API](https://docs.langchain.com/oss/python/langgraph/graph-api) | LangGraph models workflows as shared typed state, nodes, and fixed/conditional edges; nodes update state and edges control transitions. Compilation validates the entry point and edge targets. | Specify the minimal typed request state, deterministic safety/router nodes, the six permitted request edges, and image return-to-router behavior. MongoDB remains the persistence authority; no checkpointer is assumed. |
| [Claude Vision](https://platform.claude.com/docs/en/build-with-claude/vision) | Claude API accepts image content blocks with base64, URL, or Files API references; supported sources and limits vary by provider/platform. | Keep images private and pass validated bytes server-side; do not expose S3 URLs or client credentials. The proposed 5 MB application limit is a product decision, not inferred from Anthropic documentation. |
| [PyMongo connection guide](https://www.mongodb.com/docs/languages/python/pymongo-driver/current/connect/) and [MongoDB transactions](https://www.mongodb.com/docs/manual/core/transactions/) | PyMongo connection documentation provides asynchronous connection examples. MongoDB documents single-document atomicity and multi-document ACID transactions, noting the cost and recommending data modeling that avoids unnecessary transactions. | Use the approved async driver. Keep the question counter and delivered-question state together where practical; appointment capacity plus booking persistence still requires an atomic multi-document operation. Verify support in the selected Atlas configuration rather than assuming a tier. |
| [Amazon S3 Block Public Access](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html) | Effective account, bucket, access-point, and organization settings combine restrictively; Block Public Access can override public ACL or policy grants. AWS recommends enabling all four settings where possible. | Keep image buckets private, enable the four Block Public Access settings at the approved scope, and verify effective identity/resource policies. Backend access only; no public object URL. |
| [LangSmith: Prevent logging of sensitive data in traces](https://docs.langchain.com/langsmith/mask-inputs-outputs) | LangSmith documents hiding inputs/outputs, hiding metadata, and rule-based masking before trace data is sent; it also recommends conditional tracing where data must never be traced. | Default to hidden trace inputs and outputs, allowlist safe metadata, redact before export, and use synthetic content. Do not rely only on post-ingest masking. |
| [FastAPI request files](https://fastapi.tiangolo.com/tutorial/request-files/) | Multipart upload support requires `python-multipart`; `UploadFile` offers a spooled file and async file interface, avoiding unconditional loading of full uploads into memory. | Keep the multipart parser package pending approval; plan streamed/chunked backend validation and S3 upload rather than reading arbitrary uploads into memory. |

These references verify design patterns only. They do not resolve the open product approvals,
clinical gate, runtime/package approvals, transaction-tier verification, or POC test
conditions in [open-decisions.md](./open-decisions.md).
