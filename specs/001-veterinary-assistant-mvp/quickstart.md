# Planned MVP Validation Quickstart

## Status

This is a post-implementation validation guide. The repository currently has no frontend
or backend source tree or dependency manifests, so these commands are **not runnable yet**.
No application code, dependency manifest, package, cloud resource, or secret is created by
the plan. Runtime and testing packages not explicitly named in the approved stack remain
proposed in [open-decisions.md](./open-decisions.md).

## Prerequisites before implementation validation

1. Approve Python/Node runtime versions and the proposed supporting runtime/test packages.
2. Provide isolated development/test configuration for Anthropic, MongoDB Atlas, private
   AWS S3, and LangSmith; use synthetic owner, pet, conversation, image, and clinical data.
3. Keep all credentials in backend environment configuration or the approved hosting secret
   store. The frontend receives only its public API base URL.
4. Configure MongoDB Atlas transaction support before appointment concurrency tests.
5. Confirm the cookie/CORS/CSRF policy and exact frontend origin before session tests.
6. Confirm clinical content approval before any production test; until then, use synthetic
   data and approved/non-clinical fixtures only.
7. Approve the 5 MB interpretation, calendar capacity/date policy, retention period/start
   point, and p95 workload conditions before testing those as release gates.

## Planned local startup

Once source and approved manifests exist, from the repository root:

```sh
cd frontend
npm ci
npm run dev
```

In another terminal:

```sh
cd backend
python -m venv .venv
# Activate the virtual environment using the platform's documented command.
python -m pip install -r requirements.txt
# Start command will use the approved ASGI server package once selected.
```

The commands above are examples of the intended workflow, not an assertion that scripts,
manifests, or an ASGI server have already been selected. Do not add a package just to make
these commands work; resolve the package approvals first.

## Backend configuration

Set development values outside source control and keep them only in the backend process:

- `ANTHROPIC_API_KEY`
- `MONGODB_URI`
- `AWS_REGION`
- `S3_BUCKET`
- AWS credentials supplied through the approved backend environment/identity mechanism
- `LANGSMITH_API_KEY` and tracing/project configuration, with sensitive content filters
- `LANGSMITH_HIDE_INPUTS=true` and `LANGSMITH_HIDE_OUTPUTS=true` by default
- `ALLOWED_ORIGINS` / frontend origin for CORS and CSRF validation
- `MAX_IMAGE_BYTES` (configurable; proposed 5 MB value is not approved)
- approved calendar source/configuration path
- approved retention values only after OD-004 sign-off

Frontend configuration may contain `VITE_API_BASE_URL` (public API origin) only. Never put
provider keys, database URIs, AWS credentials, session authorization credentials, owner
details, or private S3 references in `VITE_*` variables, source files, Web Storage, or
browser logs.

## Planned validation commands

After implementation and approval of the named test packages, the proposed checks are:

```sh
# Frontend unit/component tests
npm run test:unit

# Backend unit/API/contract tests using synthetic data
python -m pytest

# Browser-to-API workflows
npm run test:e2e
```

The exact script names and test-runner dependencies must be confirmed when the manifests
are created. The OpenAPI artifact must also be parsed with an approved OpenAPI validator
and checked for unresolved `$ref` values. Until that validator is approved, a text-level
internal-reference check is not evidence of full YAML or OpenAPI conformance.

## End-to-end acceptance walkthrough

1. Open the public site at phone, tablet, and desktop viewport sizes; open chat and verify
   the welcome message, supported browser-language default, English fallback, and optional
   language selector.
2. Create a session, reload the page, and restore it using the secure session mechanism.
   Verify that a different owner/session cannot retrieve the conversation.
3. Submit synthetic English, Hindi, Telugu, and Bengali messages. Verify language
   continuity, persistence, targeted retrieval, and safe handling of unsupported language.
   For unsupported non-urgent input, verify no enquiry is created when none exists and
   an existing enquiry ID/question count remain unchanged.
4. Run each of the six request branches. Trigger urgent cases on both initial and follow-up
   messages; confirm deterministic urgent checks precede ordinary classification and no
   model result can downgrade them. Simulate unavailable language detection and verify the
   route still returns only the approved fallback-language guidance; if that guidance is not
   approved, verify production clinical responses remain blocked. No staff notification is
   claimed.
5. Run pet-health cases through both allowed clinical follow-up questions. Confirm a third
   question is blocked and only explicit owner-confirmed pet information is persisted.
6. Upload valid/invalid synthetic JPEG/JPG, PNG, and WEBP files. Verify backend size/signature
   checks, private S3 storage, metadata persistence, image-only behavior, and no repeated
   analysis loop. Keep the 5 MB limit configurable and do not assert its final threshold
   until approved.
7. Query products and diagnostics with missing price/availability/sample information.
   Verify targeted Markdown retrieval and no invented facts.
8. Select a configured appointment slot, display exact details, require explicit owner
   confirmation, reject a stale calendar version, race confirmations against approved
   capacity, and retry with the same idempotency key. Inject transaction conflicts and
   booking-write failure to verify bounded retries, rollback, and no success response before
   commit. Verify only persisted booking records are confirmed.
   In a synthetic demo environment, exercise the approved controlled calendar reset and
   verify configured availability is restored without deleting historical bookings.
9. Inject Claude, MongoDB, S3, retrieval, workflow, and booking failures. Verify safe
   user-facing errors, redacted observability, and no success-shaped fallbacks.
10. Exercise coordinated conversation/image deletion with synthetic data. Inject S3 and
    MongoDB cleanup failures, restart the backend, and verify leases/retries resume without
    exposing deletion-pending data or claiming completion before all policy-required data
    is deleted or inaccessible. Keep appointment-record retention separately gated.
11. Measure p95 text and image-response targets only after the workload, device/network
    profile, and proposed targets are approved. Verify loading feedback during each wait.

## Deployment smoke checks (not provisioning instructions)

For approved Vercel and Render environments, verify the configured frontend/API origins,
HTTPS, cookie/CSRF settings, backend-only secrets, MongoDB indexes/transaction capability,
private S3 access, LangSmith redaction, health checks, and safe dependency/provider failure
responses. Use existing platform facilities only; do not select a paid tier or provision
resources from this guide.
