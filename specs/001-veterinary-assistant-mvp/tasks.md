# Tasks: Pranidhi Veterinary AI Assistant MVP

**Input**: [spec.md](./spec.md), [plan.md](./plan.md), [research.md](./research.md),
[data-model.md](./data-model.md), [contracts/openapi.yaml](./contracts/openapi.yaml),
[quickstart.md](./quickstart.md), [requirements-traceability.md](./requirements-traceability.md),
[open-decisions.md](./open-decisions.md), and the project constitution.

**Status**: Planning checklist only. No application code or tests have been implemented.
`READY` means work may start after development authorization, using synthetic data where
clinical content is involved. `GATED` means the cited decision/dependency must be resolved
before that task starts. `RELEASE-GATED` means the task is a production-readiness activity
and cannot be completed until its cited approvals are recorded.

**Task line metadata**: Each checklist item gives its related story (or stories for shared
work), PRD requirement IDs, exact planned files/components, task dependencies, parallel
eligibility, deliverable, completion criterion, and approval gate. Technical gate IDs
`TG-001`–`TG-009` identify existing unnumbered technical rows in
[open-decisions.md](./open-decisions.md); the IDs do not change their approval status.

Spec Kit groups implementation tasks by user story. The `Development Phase` subheadings
preserve the requested 13-phase delivery roadmap within those story groups.

## Phase 1: Setup

**Purpose**: Establish only the planned frontend/backend layout and approved configuration boundaries.

- [ ] T001 Create the frontend, backend, and test directory skeleton; Status=READY; Stories=US1-US7; Req=NFR-006; Files=`frontend/src/app/App.tsx`, `backend/app/main.py`, `backend/tests/unit/`, `backend/tests/contract/`, `backend/tests/integration/`, `backend/tests/end_to_end/`, `frontend/tests/`; Depends=none; Parallel=No; Deliverable=planned source/test tree; Done when paths match `plan.md` and no application behavior or unapproved technology is introduced; Gate=none.
- [ ] T002 Add secret-free environment templates; Status=READY; Stories=US1-US7; Req=NFR-003; Files=`backend/.env.example`, `frontend/.env.example`; Depends=T001; Parallel=No; Deliverable=backend setting names and public-only `VITE_API_BASE_URL`; Done when templates contain placeholders only and no credentials, owner data, or private S3 references; Gate=none.
- [ ] T003 Create dependency manifests and runtime pins; Status=GATED; Stories=US1-US7; Req=NFR-006; Files=`frontend/package.json`, `frontend/.nvmrc`, `backend/requirements.txt`, `backend/.python-version`; Depends=T001; Parallel=No; Deliverable=manifests containing only the approved stack and specifically approved supporting packages; Done when versions are compatible and every added package is covered by approval; Gate=TG-003, TG-006.
- [ ] T004 Add approved test-runner dependencies and scripts; Status=GATED; Stories=US1-US7; Req=NFR-005, NFR-006; Files=`frontend/package.json`, `backend/requirements.txt`; Depends=T003; Parallel=No; Deliverable=approved unit, contract, integration, and browser-test commands; Done when scripts use only approved versions and no package was installed before approval; Gate=TG-004.

## Phase 2: Foundational Architecture and Shared Services

**Purpose**: Establish shared contracts and service boundaries. Feature work may proceed against the agreed contract with synthetic fixtures; gated authentication, provider, transaction, or test-tool integrations must wait for their approvals.

- [ ] T005 Define TypeScript and Pydantic schemas from the OpenAPI contract; Status=READY; Stories=US1-US7; Req=FR-008-FR-010, FR-013, FR-022, FR-038-FR-040, FR-060-FR-069; Files=`specs/001-veterinary-assistant-mvp/contracts/openapi.yaml`, `frontend/src/api/types.ts`, `backend/app/schemas/`; Depends=T001; Parallel=No; Deliverable=typed request/response boundary matching the planned contract; Done when required, optional, nullable, enum, and error shapes are represented without adding endpoints; Gate=none.
- [ ] T006 Create the FastAPI application lifecycle and versioned router registration; Status=READY; Stories=US1-US7; Req=FR-016, NFR-005, NFR-006; Files=`backend/app/main.py`, `backend/app/api/v1/router.py`; Depends=T001, T005; Parallel=No; Deliverable=modular application entry point with route-to-service boundaries; Done when routes can be registered without embedding domain rules; Gate=none.
- [ ] T007 Implement typed backend configuration validation; Status=READY; Stories=US1-US7; Req=NFR-003, NFR-005; Files=`backend/app/config/settings.py`; Depends=T001; Parallel=No; Deliverable=environment-backed settings with backend-only secrets; Done when missing or malformed required settings fail explicitly and no secret is exposed to frontend settings; Gate=none.
- [ ] T008 Implement the PyMongo Async client and repository base; Status=GATED; Stories=US1, US2, US4, US7; Req=FR-009, FR-022, FR-042, FR-068, NFR-004, NFR-005; Files=`backend/app/integrations/mongodb.py`, `backend/app/repositories/base.py`; Depends=T003, T006, T007; Parallel=No; Deliverable=connection lifecycle, ownership-scoped query boundary, and controlled index initialization; Done when startup/shutdown and database failures are explicit and collection access follows `data-model.md`; Gate=TG-006.
- [ ] T009 [P] Define the central error envelope and structured-log interface; Status=READY; Stories=US1-US7; Req=NFR-005, NFR-007; Files=`backend/app/api/v1/errors.py`, `backend/app/observability/logging.py`; Depends=T006; Parallel=Yes with T010; Deliverable=stable user-safe errors and an allowlist-ready logging boundary; Done when exception details and personal content are excluded from responses and default log fields; Gate=none.
- [ ] T010 [P] Implement the typed REST client boundary; Status=READY; Stories=US1-US7; Req=FR-008, FR-013, FR-022, FR-038, FR-060-FR-069; Files=`frontend/src/api/client.ts`, `frontend/src/api/types.ts`; Depends=T005; Parallel=Yes with T009; Deliverable=centralized API calls, credential-safe request handling, and explicit error mapping; Done when UI features use the shared contract rather than direct provider or database access; Gate=TG-001 applies before enabling the approved session credential transport.

**Foundation checkpoint**: Agree the OpenAPI schemas, data model, error envelope, configuration boundary, and frontend API client before integrating feature branches. A pending session-security decision does not block unrelated mock-backed UI or knowledge work.

## Phase 3: User Story 1 — Access the Assistant and Continue a Conversation (Priority: P1)

**Goal**: Let an owner reach the public site, start chat without mandatory setup, and resume an authorized conversation.

**Independent test**: Open the home page at phone, tablet, and desktop sizes; start chat without selecting a language; create a session, send a message, reload, and confirm only its authorized owner can restore that conversation.

### Development Phase 3: Public Website and Chatbot Interface

- [ ] T011 [P] [US1] Build the clinic homepage and chat entry in `frontend/src/pages/PublicHomePage.tsx` and `frontend/src/app/routes.tsx`; Status=READY; Req=FR-001-FR-004; Files=the named page and route module; Depends=T010; Parallel=Yes with T012; Deliverable=configured clinic introduction and visible chat action; Done when chat opens from the public page and clinic facts come only from approved configuration; Gate=none.
- [ ] T012 [P] [US1] Build the chat screen, message list, composer, welcome, loading, and error components in `frontend/src/pages/ChatPage.tsx`, `frontend/src/features/chat/ConversationView.tsx`, `frontend/src/features/chat/MessageComposer.tsx`, and `frontend/src/components/LoadingIndicator.tsx`; Status=READY; Req=FR-005-FR-007; Files=the named UI components; Depends=T010; Parallel=Yes with T011; Deliverable=branded chat interface with history, image entry point, and configurable welcome; Done when first message can be sent without a language-selection prerequisite and pending/error states are visible; Gate=none.
- [ ] T013 [US1] Implement responsive and accessible home/chat layouts in `frontend/src/styles/global.css`, `frontend/src/components/ErrorNotice.tsx`, and the home/chat components; Status=READY; Req=FR-003, NFR-001, NFR-008; Files=the named styles and UI components; Depends=T011, T012; Parallel=No; Deliverable=responsive semantic controls, accessible names, keyboard focus, and status announcements; Done when phone/tablet/desktop layouts provide readable text, sufficient contrast, visible focus, keyboard-operable controls, announced status changes, and appropriately sized mobile targets per NFR-008; Gate=none.

### Development Phase 4: Session Management and Conversation Persistence

- [ ] T014 [P] [US1] Implement in-memory session-reference restoration in `frontend/src/hooks/useSession.ts` and `frontend/src/api/session.ts`; Status=READY; Req=FR-008, FR-010; Files=the named hook and API module; Depends=T010; Parallel=Yes with T011 and T019; Deliverable=client continuity using only a non-secret reference; Done when reload restoration calls the server and no authorization credential or owner data is written to Web Storage, URLs, or logs; Gate=TG-001 applies before enabling the final cookie transport.
- [ ] T015 [US1] Implement session and minimal owner persistence in `backend/app/repositories/sessions.py`, `backend/app/repositories/pet_owners.py`, and `backend/app/services/session_service.py`; Status=GATED; Req=FR-008; Model refs=`data-model.md` Session._id, Session.session_id, Session.owner_id, Session.credential_digest, Session.csrf_digest, Session.status, Session.created_at, Session.last_activity_at, Session.expires_at, PetOwner._id, PetOwner.created_at, PetOwner.updated_at; Files=the named repositories/service; Depends=T008; Parallel=No; Deliverable=owner-bound session creation and restoration without collecting unnecessary owner details; Done when resource ID and authorization credential remain distinct, only credential digests persist, and unapproved expiry policy is not assumed; Gate=TG-001, TG-006.
- [ ] T016 [US1] Implement session create/restore handlers in `backend/app/api/v1/sessions.py` and `backend/app/api/dependencies/session_auth.py`; Status=GATED; Req=FR-008, FR-010; Files=the named handlers/dependency; Depends=T015; Parallel=No; Deliverable=`POST /sessions` and `GET /sessions/current` matching OpenAPI; Done when every restore is bound to the server-verified owner and inaccessible resources do not leak existence; Gate=TG-001.
- [ ] T017 [US1] Implement conversation/message persistence and history in `backend/app/repositories/conversations.py`, `backend/app/repositories/messages.py`, `backend/app/services/conversation_service.py`, and `backend/app/api/v1/conversations.py`; Status=GATED; Req=FR-009, FR-010, FR-022; Model refs=`data-model.md` Conversation._id, Conversation.session_id, Conversation.owner_id, Conversation.status, Conversation.language_preference, Conversation.current_enquiry_id, Conversation.created_at, Conversation.last_activity_at, Conversation.retention_expires_at, Conversation.deletion_lease_until, Conversation.deletion_next_attempt_at, Conversation.deletion_attempts, ConversationMessage._id, ConversationMessage.conversation_id, ConversationMessage.session_id, ConversationMessage.owner_id, ConversationMessage.enquiry_id, ConversationMessage.sender, ConversationMessage.text, ConversationMessage.image_ids, ConversationMessage.workflow_result, ConversationMessage.created_at; Files=the named repositories/service/handlers; Depends=T015, T016; Parallel=No; Deliverable=owner-scoped message writes, cursor history, and restored context; Done when writes fail explicitly and message order is stable by timestamp plus ID; Gate=TG-001.
- [ ] T018 [US1] Add session authorization and continuity tests in `backend/tests/security/test_sessions.py` and `backend/tests/integration/test_conversation_persistence.py`; Status=GATED; Req=FR-008-FR-010, NFR-003; Files=the named tests; Depends=T016, T017; Parallel=No; Deliverable=synthetic cross-owner denial, restore, and database-failure coverage; Done when another owner cannot read or mutate session/conversation data and failures never return success-shaped history; Gate=TG-001, TG-004.

**Checkpoint**: US1 is independently testable after TG-001 and TG-004 are resolved; before then, UI and service work may use mocked session responses without weakening owner authorization.

## Phase 4: User Story 5 — Communicate in a Supported Language (Priority: P1)

**Goal**: Support English, Hindi, Telugu, and Bengali with language continuity and an optional selector.

**Independent test**: Exercise supported, mixed-language, unsupported, and urgent inputs; verify detected/selected language and that unsupported non-urgent input creates no enquiry or resets no existing counter.

### Development Phase 5: Multilingual Communication and Intent Identification

- [ ] T019 [P] [US5] Add supported UI locale resources and optional language selection in `frontend/src/locales/en.ts`, `frontend/src/locales/hi.ts`, `frontend/src/locales/te.ts`, `frontend/src/locales/bn.ts`, and `frontend/src/features/chat/LanguageSelector.tsx`; Status=READY; Req=FR-011, FR-013-FR-014; Files=the named locale resources and selector; Depends=T010; Parallel=Yes with T014; Deliverable=localized UI text and explicit preference control; Done when English is the fallback, supported browser locale is used when available, and selection is not mandatory; Gate=none.
- [ ] T020 [US5] Implement message-language detection, constrained intent output, supported-language response selection, and unsupported outcome handling in `backend/app/services/language_service.py`, `backend/app/services/intent_service.py`, and `backend/app/schemas/language.py`; Status=GATED; Req=FR-012-FR-015, FR-017; Model refs=`data-model.md` Conversation.language_preference, Conversation.current_enquiry_id, EnquiryState.language, EnquiryState.clinical_question_count; Files=the named services/schema; Depends=T005, T007; Parallel=No; Deliverable=validated language outcomes and six-value intent candidates with preserved active enquiry state; Done when unsupported non-urgent input creates no new enquiry, preserves an active reference/count unchanged, and returns nullable/optional enquiry fields per OpenAPI; Gate=TG-003, TG-006.
- [ ] T021 [US5] Implement explicit language preference persistence in `backend/app/api/v1/session_preferences.py` and `backend/app/services/session_service.py`; Status=GATED; Req=FR-013; Model refs=`data-model.md` Conversation.language_preference; Files=the named handler/service; Depends=T016, T019; Parallel=No; Deliverable=`PATCH /sessions/current/preferences` behavior matching contract; Done when an authorized explicit choice takes precedence and persists without storing credentials in browser storage; Gate=TG-001.
- [ ] T022 [US5] Add multilingual behavior tests in `backend/tests/integration/test_language_flow.py` and `frontend/tests/language-selector.test.tsx`; Status=GATED; Req=FR-011-FR-015; Files=the named tests; Depends=T019-T021; Parallel=No; Deliverable=synthetic tests for all four languages, terminology, unsupported outcomes with/without an active enquiry, and language persistence; Done when no unsupported-language case resets the counter or creates an enquiry; Gate=TG-003, TG-004, TG-006.

## Phase 5: User Story 3 — Get Urgent-Symptom Guidance Without Delay (Priority: P1)

**Goal**: Route deterministic urgent indicators ahead of ordinary intent/language outcomes and return only approved guidance.

**Independent test**: Trigger configured urgent cases on initial and follow-up messages, including detector failure and unsupported-language input; verify the deterministic result cannot be downgraded and no ordinary question precedes urgent guidance.

### Development Phase 6: LangGraph Orchestration and Medical Safety

- [ ] T023 [US3] Implement deterministic urgent-symptom preflight and medical output guards in `backend/app/domain/safety_rules.py` and `backend/app/domain/medical_output_guard.py`; Status=READY; Req=FR-019, FR-023, FR-025, FR-037; Files=the named domain modules; Depends=T005; Parallel=No; Deliverable=model-independent urgent/safety decision functions; Done when the same guard runs on first and follow-up messages and no model result can suppress a positive urgent signal; Gate=none for synthetic fixtures.
- [ ] T024 [US3] Define typed LangGraph state, six-branch enum, and approved workflow node boundaries in `backend/app/workflows/state.py`, `backend/app/workflows/router.py`, and `backend/app/workflows/graph.py`; Status=GATED; Req=FR-016, FR-018, FR-020-FR-022; Files=the named graph modules; Depends=T005, T020; Parallel=No; Deliverable=Initial User Interaction (7.1), Main LangGraph Workflow (7.2), Pet Health Workflow (7.3), and Image Analysis Workflow (7.4) contracts with exactly Urgent Symptoms, Image Analysis, Pet Health, Product Query, Diagnostic Query, and Appointment branches; Done when unsupported language is an outcome, image observations return to the same router, and no seventh edge exists; Gate=TG-006.
- [ ] T025 [US3] Implement the urgent response-language resolver and approved-guidance boundary in `backend/app/workflows/urgent_symptoms.py` and `backend/app/knowledge/urgent_guidance.py`; Status=READY; Req=FR-024, FR-026-FR-027; Files=the named workflow/retrieval modules; Depends=T020, T023; Parallel=No; Deliverable=explicit-selection/current-message/last-supported-language/approved-English-fallback order and synthetic development fixtures; Done when detector outage cannot block the urgent route, unapproved content is never presented as clinic-approved, and no notification/escalation is claimed; Gate=CD-001 blocks real clinical content and production activation.
- [ ] T026 [US3] Connect deterministic preflight, language/intent output, branch routing, persistence, and validated responses in `backend/app/workflows/main_graph.py` and `backend/app/services/message_service.py`; Status=GATED; Req=FR-016-FR-022; Files=the named graph/service modules; Depends=T016, T017, T020, T023-T025; Parallel=No; Deliverable=Main LangGraph Workflow execution from MongoDB-restored state; Done when all model output is schema-validated and deterministic authorization, urgent, question-limit, and persistence rules remain authoritative; Gate=TG-001, TG-003, TG-006.
- [ ] T027 [US3] Add graph, multi-intent, and urgent-safety tests in `backend/tests/unit/test_safety_rules.py` and `backend/tests/integration/test_main_graph.py`; Status=GATED; Req=FR-017-FR-027; Files=the named tests; Depends=T023-T026; Parallel=No; Deliverable=synthetic coverage for exactly six branches, urgent preemption including mixed urgent/non-urgent requests, model disagreement, detector failure/fallback, unsupported-language outcomes, explicit-primary and ambiguous multi-intent handling, preservation of the original request in conversation history, and all four workflow names; Done when an unrecognized branch is rejected, urgent handling wins over every non-urgent intent, an explicit primary request is handled first, an unclear primary request prompts for selection, and no request is lost from persisted history; Gate=TG-003, TG-004, TG-006; CD-001 is required only for production clinical fixtures.

## Phase 6: User Story 2 — Receive Safe Guidance for a Pet Health Concern (Priority: P1)

**Goal**: Retrieve only relevant topic guidance, ask no more than two clinical questions per enquiry, and provide bounded preliminary information.

**Independent test**: Submit examples for all five health categories, answer follow-ups, and verify persisted question count, owner-confirmed pet facts, retrieval grounding, and medical boundaries.

### Development Phase 7: Knowledge Retrieval and Pet-Health Assessment

- [ ] T028 [US2] Implement allowlisted Markdown loading and category-to-file mapping in `backend/app/knowledge/markdown_loader.py` and `backend/app/knowledge/topic_mapping.py`; Status=READY; Req=FR-029, FR-034, KB-001-KB-003, KB-007-KB-009; Files=the named modules; Depends=T005; Parallel=No; Deliverable=read-only mapping for all five existing topic files plus required workflow guidance; Done when requests load only mapped files, missing content returns an explicit unavailable result, and `knowledge_base/catalogues/`, `knowledge_base/topics/`, and `knowledge_base/workflow/` remain unchanged; Gate=none.
- [ ] T029 [US2] Implement pet-health category assessment, missing-information checks, enquiry state, and bounded follow-up in `backend/app/workflows/pet_health.py` and `backend/app/services/enquiry_service.py`; Status=GATED; Req=FR-028, FR-030-FR-037; Model refs=`data-model.md` EnquiryState._id, EnquiryState.conversation_id, EnquiryState.session_id, EnquiryState.owner_id, EnquiryState.pet_id, EnquiryState.primary_concern, EnquiryState.language, EnquiryState.intent, EnquiryState.clinical_question_count, EnquiryState.status, EnquiryState.new_enquiry_confirmed_at, EnquiryState.created_at, EnquiryState.last_activity_at, Conversation.current_enquiry_id; Files=the named workflow/service; Depends=T008, T024, T028; Parallel=No; Deliverable=five-category assessment and persisted question counter; Done when no enquiry asks a third clinical question, unsupported input does not reset/create an enquiry, and model-inferred facts are not persisted; Gate=TG-002; CD-001 blocks production clinical guidance.
- [ ] T030 [US2] Implement owner-confirmed pet profile persistence in `backend/app/repositories/pets.py`, `backend/app/services/pet_service.py`, and `backend/app/api/v1/pets.py`; Status=GATED; Req=FR-035, FR-066; Model refs=`data-model.md` Pet._id, Pet.owner_id, Pet.name, Pet.species, Pet.breed, Pet.age, Pet.confirmed_fields, Pet.created_at, Pet.updated_at; Files=the named repository/service/handler; Depends=T008, T016; Parallel=No; Deliverable=`POST /pets` and `PATCH /pets/{pet_id}` bound to the owner; Done when only owner-supplied/confirmed values persist and model/image inferences cannot update confirmed fields; Gate=TG-001.
- [ ] T031 [US2] Add pet-health retrieval, safety, and question-cap tests in `backend/tests/unit/test_pet_health.py` and `backend/tests/integration/test_enquiry_state.py`; Status=GATED; Req=FR-028-FR-037, KB-001-KB-003, KB-007-KB-008; Files=the named tests; Depends=T028-T030; Parallel=No; Deliverable=synthetic category, retrieval-failure, two-question, retry, image-context, uncertainty, and no-diagnosis cases; Done when a third clinical question is rejected and no unavailable fact is invented; Gate=TG-002 when atomic multi-document writes are used, TG-004; CD-001 for production data/content.

## Phase 7: User Story 4 — Share a Photograph for Preliminary Visual Observations (Priority: P1)

**Goal**: Validate uploads server-side, store originals privately, analyze once, and return validated observations to the original conversation route.

**Independent test**: Submit supported/unsupported, oversized, irrelevant, low-quality, image-only, and retrieval-failure cases; verify private storage, metadata, observations-only output, and no routing loop.

### Development Phase 8: Image Upload and Analysis

- [ ] T032 [US4] Implement streamed backend image type/signature/size validation in `backend/app/services/image_validation.py` and `backend/app/schemas/images.py`; Status=READY; Req=FR-038-FR-040; Model refs=`data-model.md` ImageAsset.media_type, ImageAsset.size_bytes, ImageAsset.status; Files=the named service/schema; Depends=T005, T007; Parallel=No; Deliverable=JPEG/JPG, PNG, and WEBP allowlist with a configurable byte limit; Done when file type and configured size are checked before storage/analysis and the final 5 MB value is not hard-coded before approval; Gate=OD-001, TG-007 apply to the production threshold only.
- [ ] T033 [US4] Implement private S3 storage, owner-authorized retrieval, and MongoDB image metadata in `backend/app/storage/s3.py`, `backend/app/repositories/images.py`, and `backend/app/services/image_service.py`; Status=GATED; Req=FR-041-FR-043, FR-045-FR-046; Model refs=`data-model.md` ImageAsset._id, ImageAsset.session_id, ImageAsset.owner_id, ImageAsset.conversation_id, ImageAsset.enquiry_id, ImageAsset.s3_object_key, ImageAsset.media_type, ImageAsset.size_bytes, ImageAsset.status, ImageAsset.uploaded_at, ImageAsset.expires_at; Files=the named adapter/repository/service; Depends=T008, T016, T032; Parallel=No; Deliverable=private upload, metadata-before-analysis, and authorized server-side retrieval; Done when no public URL/key is returned and S3/Mongo failures stop dependent analysis explicitly; Gate=TG-001, TG-003, TG-006.
- [ ] T034 [US4] Implement Image Analysis Workflow result validation, context return, and per-request loop prevention in `backend/app/workflows/image_analysis.py` and `backend/app/workflows/state.py`; Status=GATED; Req=FR-044, FR-047-FR-052; Model refs=`data-model.md` ImageAsset.status, ImageAsset.observations, ImageAsset.enquiry_id; Files=the named workflow/state modules; Depends=T024, T026, T033; Parallel=No; Deliverable=structured observations returned to Main LangGraph Workflow with original text/context; Done when an image is analyzed at most once per request, unsuitable observations never enter Pet Health Workflow, and image-only handling asks for context without looping; Gate=TG-003, TG-006.
- [ ] T035 [US4] Add upload, S3, and image-analysis tests in `backend/tests/unit/test_image_validation.py` and `backend/tests/integration/test_image_workflow.py`; Status=GATED; Req=FR-038-FR-052; Files=the named tests; Depends=T032-T034; Parallel=No; Deliverable=synthetic format/size/signature, private-access, successful structured analysis, explicit non-pet/unrelated/poor-quality/uncertain outcomes, upload/retrieval/provider/invalid-result failures, image-only handling, one-pass rerouting, and loop-prevention tests; Done when each suitability result maps to its specified owner response, failures stop analysis safely, image-only requests are analyzed once, valid observations return to the original intent, and no image is analyzed twice in one request; Gate=TG-003, TG-004; OD-001/TG-007 govern only the approved limit.

## Phase 8: User Story 6 — Ask About Products and Diagnostic Services (Priority: P2)

**Goal**: Answer product and diagnostic questions only from their configured catalogues and preserve missing-information/veterinary boundaries.

**Independent test**: Ask representative product and test questions, including unavailable prices, availability, turnaround, and sample requirements; verify no unsupported claim or booking/order.

### Development Phase 9: Product and Diagnostic Queries

- [ ] T036 [P] [US6] Add allowlisted product and diagnostic catalogue mappings in `backend/app/knowledge/catalogue_mapping.py`; Status=READY; Req=FR-053, FR-056, KB-004-KB-005, KB-008; Files=the named mapping module; Depends=T028; Parallel=Yes with T039; Deliverable=product and diagnostic requests mapped only to their existing Markdown catalogues; Done when a request cannot supply an arbitrary file path and absent facts remain explicitly unavailable; Gate=none.
- [ ] T037 [US6] Implement Product Query and Diagnostic Query branch services and response guards in `backend/app/services/product_service.py`, `backend/app/services/diagnostic_service.py`, and `backend/app/workflows/catalogue_queries.py`; Status=READY; Req=FR-054-FR-055, FR-057-FR-059; Files=the named services/workflow module; Depends=T024, T028, T036; Parallel=No; Deliverable=grounded catalogue answers with no invented price, stock, availability, turnaround, sample instructions, or medical claims; Done when diagnostic answers defer suitability to a veterinarian and mention no more than two relevant tests; Gate=CD-001 for production clinical wording only.
- [ ] T038 [US6] Add catalogue query unit and integration tests in `backend/tests/unit/test_catalogue_queries.py`; Status=GATED; Req=FR-053-FR-059, KB-004-KB-005, KB-008; Files=the named test module; Depends=T036, T037; Parallel=No; Deliverable=synthetic product/diagnostic grounding and missing-information cases; Done when only the intended catalogue is retrieved and missing facts are not fabricated; Gate=TG-004.

## Phase 9: User Story 7 — Select and Confirm a Static-Calendar Appointment (Priority: P2)

**Goal**: Show configured static slots, validate the selected version and capacity on the backend, require explicit confirmation, and confirm only a committed booking.

**Independent test**: Select a configured slot, submit details, verify preview, reject stale/unavailable selections, race confirmations, replay an idempotency key, and confirm only persisted bookings.

### Development Phase 10: Appointment Booking

- [ ] T039 [P] [US7] Parse the existing Markdown calendar and expose versioned configured availability in `backend/app/services/calendar_service.py`, `backend/app/repositories/calendar_slots.py`, and `backend/app/api/v1/appointments.py`; Status=READY; Req=FR-060-FR-062, FR-070, KB-006; Model refs=`data-model.md` CalendarSlot._id, CalendarSlot.calendar_version, CalendarSlot.slot_id, CalendarSlot.starts_at_utc, CalendarSlot.timezone, CalendarSlot.configured_status, CalendarSlot.capacity, CalendarSlot.reserved_count, CalendarSlot.updated_at; Files=the named service/repository/handler; Depends=T008, T024; Parallel=Yes with T040; Deliverable=`GET /appointments/availability` returning only configured Markdown slots and their active calendar version; Done when timezone and slot data match the source, without inventing hours or applying unapproved past-slot/capacity policy; Gate=OD-003 applies to approved calendar dates, past-slot filtering, and capacity encoding.
- [ ] T040 [P] [US7] Build slot selection, booking details, explicit confirmation summary, and persisted-result UI in `frontend/src/features/appointments/AvailabilityCalendar.tsx`, `frontend/src/features/appointments/BookingDetailsForm.tsx`, `frontend/src/features/appointments/ConfirmationSummary.tsx`, and `frontend/src/features/appointments/BookingResult.tsx`; Status=READY; Req=FR-063, FR-066-FR-067, FR-069; Model refs=`data-model.md` PetOwner.name, PetOwner.contact_number, Pet.name, Pet.species, Pet.breed, Pet.age, AppointmentBooking.owner_snapshot, AppointmentBooking.pet_snapshot; Files=the named UI components; Depends=T010; Parallel=Yes with T039; Deliverable=slot/detail preview and explicit owner-confirm control; Done when the displayed confirmation uses server results and no client-only state claims a booking succeeded; Gate=none for mock-backed UI.
- [ ] T041 [US7] Implement backend slot validation and atomic idempotent booking in `backend/app/services/booking_service.py`, `backend/app/repositories/appointments.py`, `backend/app/api/v1/appointments.py`, and `backend/app/schemas/appointments.py`; Status=GATED; Req=FR-064-FR-068; Model refs=`data-model.md` CalendarSlot.calendar_version, CalendarSlot.slot_id, CalendarSlot.configured_status, CalendarSlot.capacity, CalendarSlot.reserved_count, AppointmentBooking._id, AppointmentBooking.appointment_id, AppointmentBooking.owner_id, AppointmentBooking.pet_id, AppointmentBooking.session_id, AppointmentBooking.conversation_id, AppointmentBooking.slot_id, AppointmentBooking.calendar_version, AppointmentBooking.owner_snapshot, AppointmentBooking.pet_snapshot, AppointmentBooking.appointment_reason, AppointmentBooking.status, AppointmentBooking.idempotency_key, AppointmentBooking.created_at; Files=the named service/repository/handler/schema; Depends=T015, T016, T030, T039; Parallel=No; Deliverable=version-aware validation and atomic capacity+booking transaction; Done when the conditional update matches available slot and `reserved_count < capacity`, same-key/same-payload replay returns the persisted booking, changed payload conflicts, transient transaction failures retry at most three whole attempts with bounded backoff, persistence failures roll back, unknown commit outcomes resolve by the same idempotency key, and confirmation follows commit only; Gate=TG-001, TG-002, OD-003.
- [ ] T042 [US7] Implement the controlled demonstration calendar reset in `backend/app/services/calendar_service.py` and `backend/app/repositories/calendar_slots.py`; Status=GATED; Req=FR-070; Model refs=`data-model.md` CalendarSlot.calendar_version, CalendarSlot.slot_id, CalendarSlot.capacity, CalendarSlot.reserved_count; Files=the named service/repository; Depends=T039, T041; Parallel=No; Deliverable=authorized maintenance operation rebuilding configured availability without deleting appointment records; Done when reset increments the version, preserves booking history, and cannot be invoked through an owner-facing endpoint; Gate=OD-003, TG-008.
- [ ] T043 [US7] Add calendar, booking, and concurrency tests in `backend/tests/integration/test_appointments.py` and `frontend/tests/appointment-flow.test.tsx`; Status=GATED; Req=FR-060-FR-070, KB-006; Files=the named tests; Depends=T039-T042; Parallel=No; Deliverable=synthetic stale-version, past/elapsed-policy, approved-capacity race, same-key idempotency, explicit-confirmation, rollback, persistence-failure, and reset cases; Done when concurrent bookings never exceed the approved capacity, an identical idempotent retry returns the existing booking, and no confirmation is emitted before commit; Gate=OD-003, TG-002, TG-004, TG-008.

## Phase 10: Polish and Cross-Cutting Concerns

### Development Phase 11: Security, Privacy, Retention, and Observability

- [ ] T044 Implement owner authorization across protected repositories and handlers in `backend/app/api/dependencies/session_auth.py`, `backend/app/repositories/conversations.py`, `backend/app/repositories/images.py`, `backend/app/repositories/pets.py`, and `backend/app/repositories/appointments.py`; Status=GATED; Stories=US1, US2, US4, US7; Req=FR-008, FR-010, FR-045, FR-068, NFR-003; Model refs=`data-model.md` Session.owner_id, Conversation.owner_id, Conversation.session_id, ConversationMessage.owner_id, ImageAsset.owner_id, Pet.owner_id, AppointmentBooking.owner_id; Files=the named dependency/repositories; Depends=T015-T017, T030, T033, T041; Parallel=No; Deliverable=server-side owner association enforced on every read/write; Done when cross-owner requests are denied with non-enumerating errors and no client resource ID acts as authorization; Gate=TG-001.
- [ ] T045 Implement approved-policy retention and reconciliation in `backend/app/services/retention_service.py`, `backend/app/repositories/conversations.py`, `backend/app/repositories/images.py`, and `backend/app/main.py`; Status=GATED; Stories=US1, US4; Req=NFR-004, NFR-005; Model refs=`data-model.md` Conversation.retention_expires_at, Conversation.status, Conversation.deletion_lease_until, Conversation.deletion_next_attempt_at, Conversation.deletion_attempts, ImageAsset.expires_at, ImageAsset.status, ImageAsset.deletion_lease_until, ImageAsset.deletion_next_attempt_at, ImageAsset.deletion_attempts; Files=the named service/repositories/lifespan; Depends=T008, T033; Parallel=No; Deliverable=bounded in-process maintenance loop using expiring MongoDB leases, idempotent S3 deletion, retryable partial cleanup, and deny-read pending state; Done when image-only expiry removes only its references, conversation tombstones remain until child cleanup completes, retries resume after restart, appointment records are excluded, and completion is not claimed early; Gate=OD-004, TG-003.
- [ ] T046 Add structured logging and sensitive-field redaction in `backend/app/observability/logging.py` and `backend/app/observability/redaction.py`; Status=READY; Stories=US1-US7; Req=NFR-005, NFR-007; Files=the named observability modules; Depends=T009; Parallel=No; Deliverable=allowlisted non-identifying event fields and explicit redaction hooks; Done when raw messages, names, phone numbers, credentials, image content, and private references are excluded by default; Gate=none.
- [ ] T047 Configure LangSmith tracing filters in `backend/app/observability/langsmith_tracing.py` and `backend/app/config/settings.py`; Status=GATED; Stories=US1-US7; Req=NFR-007; Files=the named tracing/config modules; Depends=T003, T007, T046; Parallel=No; Deliverable=workflow/model/tool/retrieval metadata traces with hidden inputs/outputs and pre-export redaction; Done when no sensitive payload is traced or exported and tracing/provider failures do not change user-operation success; Gate=TG-003.
- [ ] T048 Add security, privacy, and observability tests in `backend/tests/security/test_data_access.py` and `backend/tests/security/test_redaction.py`; Status=GATED; Stories=US1, US4, US7; Req=NFR-003-NFR-004, NFR-007; Files=the named tests; Depends=T044-T047; Parallel=No; Deliverable=synthetic unauthorized-access, field-minimization, private-image, and sensitive-log/trace checks; Done when cross-owner reads fail and protected values are absent from captured logs/traces; Gate=TG-001, TG-003, TG-004, OD-004 for retention assertions.

### Development Phase 12: Integration and End-to-End Testing

- [ ] T049 Validate the complete API contract in `backend/tests/contract/test_openapi_contract.py` and `specs/001-veterinary-assistant-mvp/contracts/openapi.yaml`; Status=GATED; Stories=US1-US7; Req=FR-008-FR-010, FR-013, FR-022, FR-038-FR-040, FR-045, FR-060-FR-069, NFR-005; Files=the named contract test and OpenAPI document; Depends=T003-T005; Parallel=No; Deliverable=approved YAML/OpenAPI validation plus request/response contract assertions; Done when every internal reference resolves and operations/schemas match FastAPI contracts; Gate=TG-004, TG-005.
- [ ] T050 Add adapter and persistence integration tests in `backend/tests/integration/test_provider_failures.py`, `backend/tests/integration/test_persistence_failures.py`, and `backend/tests/integration/test_storage_failures.py`; Status=GATED; Stories=US1-US7; Req=FR-009, FR-022, FR-041-FR-045, FR-068, NFR-005; Files=the named tests; Depends=T008, T017, T026, T033, T041; Parallel=No; Deliverable=synthetic MongoDB, Claude, S3, retrieval, graph, and booking failure/recovery coverage; Done when failures are visible, safe, retryable only where specified, and never yield a success-shaped response; Gate=TG-003, TG-004, TG-006.
- [ ] T051 Add browser-to-API end-to-end and accessibility acceptance coverage in `frontend/tests/e2e/assistant-flows.spec.ts`; Status=GATED; Stories=US1-US7; Req=FR-001-FR-070, KB-001-KB-009, NFR-001, NFR-003, NFR-005, NFR-008; Files=the named E2E suite; Depends=T013, T018, T022, T027, T031, T035, T038, T043; Parallel=No; Deliverable=journeys across the four approved workflows, ten functional modules, six request branches, multi-intent/urgent priority, image outcomes, responsive UI, and accessibility acceptance; Done when all flows use synthetic data, owner boundaries hold, no excluded staff/live-calendar/payment feature appears, and keyboard navigation, visible focus, accessible names, status announcements, readable text, sufficient contrast, and mobile target sizing meet NFR-008; Gate=TG-001, TG-003, TG-004, TG-006, TG-002.
- [ ] T052 Add focused multilingual and clinical-safety regression tests in `backend/tests/integration/test_safety_language_matrix.py`; Status=GATED; Stories=US2, US3, US5; Req=FR-011-FR-015, FR-019, FR-023-FR-027, FR-032, FR-037; Files=the named regression suite; Depends=T022, T027, T031; Parallel=No; Deliverable=synthetic supported/unsupported language, urgent preflight, two-question, and medical-boundary matrix; Done when urgency cannot be downgraded, unsupported outcomes preserve enquiry state, and no diagnosis/prescription is emitted; Gate=TG-004, TG-006; CD-001 is required before production clinical-content validation.
- [ ] T053 Test retention partial failure and restart reconciliation in `backend/tests/integration/test_retention_reconciliation.py`; Status=GATED; Stories=US1, US4; Req=NFR-004-NFR-005; Files=the named integration test; Depends=T045; Parallel=No; Deliverable=synthetic S3-first deletion, MongoDB cleanup failure, expired-lease recovery, access denial, and completion-acknowledgement checks; Done when partial deletion remains pending/retryable and cannot be reported complete prematurely; Gate=OD-004, TG-003, TG-004.
- [ ] T054 Measure approved POC performance and loading feedback in `backend/tests/performance/test_response_targets.py` and `frontend/tests/e2e/loading-feedback.spec.ts`; Status=GATED; Stories=US1, US4; Req=NFR-002; Files=the named performance/E2E tests; Depends=T051; Parallel=No; Deliverable=documented workload/device/network conditions and text/image p95 evidence; Done when results use stakeholder-approved conditions and indicators cover AI, retrieval, upload, and booking waits; Gate=OD-005, TG-004.

### Development Phase 13: Deployment and Production-Readiness Validation

- [ ] T055 Prepare Vercel and Render deployment configuration in `frontend/vite.config.ts`, `render.yaml`, `backend/app/config/settings.py`, and `specs/001-veterinary-assistant-mvp/quickstart.md`; Status=GATED; Stories=US1-US7; Req=NFR-003, NFR-005-NFR-007; Files=the named deployment/configuration files; Depends=T003, T006, T007, T047; Parallel=No; Deliverable=environment names, build/start boundaries, HTTPS/origin guidance, secret injection, and health-check wiring without provisioning infrastructure; Done when no secret or paid tier is assumed and frontend variables expose only public API configuration; Gate=TG-001, TG-003, TG-006.
- [ ] T056 Verify MongoDB indexes, transaction capability, health checks, and deployment smoke behavior in `backend/app/repositories/indexes.py`, `backend/app/api/v1/health.py`, and `specs/001-veterinary-assistant-mvp/quickstart.md`; Status=GATED; Stories=US1, US2, US4, US7; Req=FR-008-FR-010, FR-041-FR-042, FR-067-FR-068, NFR-003-NFR-005; Files=the named initializer/health handler/guide; Depends=T008, T041, T055; Parallel=No; Deliverable=idempotent index initialization and non-sensitive liveness/readiness checks; Done when selected Atlas transaction support is verified and health output contains no credentials or owner data; Gate=TG-002, TG-006, OD-003, OD-004.
- [ ] T057 Complete the production-readiness gate review against `specs/001-veterinary-assistant-mvp/open-decisions.md`, `specs/001-veterinary-assistant-mvp/quickstart.md`, and `specs/001-veterinary-assistant-mvp/requirements-traceability.md`; Status=RELEASE-GATED; Stories=US1-US7; Req=FR-001-FR-070, KB-001-KB-009, NFR-001-NFR-008; Files=the named release references; Depends=T049-T056; Parallel=No; Deliverable=recorded go/no-go evidence without changing stakeholder approvals; Done when CD-001/CD-002, OD-001/003/004/005, session security, Atlas transactions, runtime/dependencies, calendar/reset policy, privacy controls, and the required validation are explicitly resolved before production; Gate=CD-001, CD-002, OD-001, OD-003, OD-004, OD-005, TG-001-TG-007; TG-008 applies if calendar reset is included.

## Requirement Coverage Cross-Check

| Requirement set | Implementing tasks |
| --- | --- |
| FR-001–FR-010 | T011–T018 |
| FR-011–FR-015 | T019–T022 |
| FR-016–FR-027 | T023–T027 |
| FR-028–FR-037 | T028–T031 |
| FR-038–FR-052 | T032–T035 |
| FR-053–FR-059 | T036–T038 |
| FR-060–FR-070 | T039–T043 |
| KB-001–KB-003, KB-007–KB-009 | T028, T031 |
| KB-004–KB-005 | T036, T038 |
| KB-006 | T039, T043 |
| NFR-001, NFR-008 | T013, T051 |
| NFR-002 | T054 |
| NFR-003–NFR-005 | T007–T009, T044–T046, T048–T056 |
| NFR-006 | T001, T003, T005-T008, T028 |
| NFR-007 | T009, T046-T048 |

This is planned coverage, not implementation evidence. All 87 source IDs remain covered;
the original requirement definitions remain in [spec.md](./spec.md) and the individually
reviewed planned mappings remain in [requirements-traceability.md](./requirements-traceability.md).

## Dependencies, Critical Path, and Parallel Workstreams

### Phase dependencies

- **Setup (Phase 1)**: T001-T002 can begin after development authorization. T003-T004 wait for their specific runtime/package approvals; they do not prevent mock-backed UI or documentation-aligned service work.
- **Foundation (Phase 2)**: T005-T010 establish shared API/data boundaries. Protected session implementation waits for TG-001; transaction-dependent persistence waits for TG-002.
- **User stories**: US1, US5, and the deterministic portion of US3 establish entry, language, and routing. Pet health, image analysis, catalogue, and appointment feature work can proceed on separate files against the frozen OpenAPI/data model; final graph integration waits for T024/T026.
- **Cross-cutting and integration**: T044-T054 require their story implementations and approved test tools. Deployment tasks T055-T057 depend on integration evidence and applicable gates.
- A `GATED` task cannot be bypassed by implementing its approval-dependent behavior under another task. Synthetic fixtures may be used for development/testing; production content/data remain gated.

### Critical path

The primary integration path is T001 → T003/T005-T010 → T014-T017 → T020/T024-T026 → story branch integration (T029/T032/T034/T037) → T049-T051 → T055-T057. The appointment transaction additionally requires TG-002 and OD-003 before T041/T043. Production retention requires OD-004 before T045/T053. Clinical production release requires CD-001 and the remaining production gates at T057.

### Parallel workstreams and checkpoints

- **Frontend**: T011-T014 and T019 can proceed against OpenAPI/mock responses after the shared client boundary; T040 can proceed independently from calendar backend work.
- **Backend/database**: T007-T009 and later ownership-scoped repositories can proceed by separate module files; session handlers remain gated by TG-001 and transaction writes by TG-002.
- **AI/LangGraph**: T023 can progress independently from graph skeleton T024; provider-backed integration waits for TG-003/TG-006.
- **Knowledge base**: T028 and T036 read existing Markdown only; do not modify or relocate `knowledge_base/catalogues/`, `knowledge_base/topics/`, or `knowledge_base/workflow/`.
- **Image processing**: T032 validation precedes T033 storage and metadata persistence; T034 integrates the validated image path after T024, T026, and T033 are ready.
- **Appointments**: T039 availability parsing and T040 UI can progress in parallel; T041 booking writes wait for transaction/capacity approval.
- **QA/integration**: Contract/adapter tests begin after TG-004/TG-005; full E2E and performance evidence wait for the corresponding implementations and approvals.
- **Deployment**: Configuration can be prepared after runtime/security gates; no service, paid tier, or production data is provisioned by this task plan.
- **Checkpoint 1**: T005/T009/T010 agree API schema, errors, and client behavior.
- **Checkpoint 2**: T016-T022 agree session, persisted language preference, and unsupported-language state.
- **Checkpoint 3**: T024-T027 confirm four workflows, exactly six branches, urgent precedence, and approved-data boundaries.
- **Checkpoint 4**: T032-T043 verify image rerouting and calendar-versioned booking against the shared contracts/data model.
- **Checkpoint 5**: T049-T057 collect synthetic E2E, failure, privacy, deletion, performance, and deployment-readiness evidence.

### Parallel examples

After T010 is complete and the shared contract checkpoint is accepted, these pairs have
separate files and no mutual dependency:

- T011 public homepage and T012 chat interface.
- T019 frontend locales and T020 backend language service (provider integration remains gated).
- T039 calendar availability and T040 booking UI.

Do not parallelize tasks that edit the same named file, or start a task before its listed
dependency/gate is resolved.

## Implementation Strategy

1. Establish the tree and shared contracts, without adding unapproved dependencies.
2. Deliver **US1 as the first demonstrable UI slice** using mock responses; secure session
   persistence requires TG-001 before implementation and TG-004 before its tests.
3. Add multilingual and deterministic urgent orchestration, then complete each P1 workflow
   (pet health and images) with synthetic fixtures and the specified approval boundaries.
4. Add P2 catalogue and appointment journeys; do not enable atomic booking before TG-002
   and OD-003 are resolved.
5. Complete cross-cutting privacy/retention/observability and integration tests.
6. Prepare Vercel/Render deployment and stop before production until T057 confirms every
   applicable stakeholder, clinical, security, runtime, transaction, and validation gate.

The first US1 slice is not the complete production MVP. No application code, dependency,
deployment, task execution, commit, or push is performed by generating this checklist.
