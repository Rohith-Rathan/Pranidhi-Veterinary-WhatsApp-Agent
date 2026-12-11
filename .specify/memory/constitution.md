<!--
Sync Impact Report
Version change: unversioned scaffold -> 1.0.0 (initial project constitution)
Modified principles (scaffold placeholders -> new):
1. Approved Technology Stack; 2. Separate Frontend and Backend Responsibilities;
3. Modular, Maintainable Architecture; 4. Claude and LangGraph Orchestration;
5. Four Workflows and Six Conditional Branches; 6. Deterministic Business and Medical Safety;
7. Targeted Markdown Knowledge Retrieval; 8. MongoDB Persistence and Session Continuity;
9. Private S3 Image Storage; 10. Maximum Two Clinical Follow-Up Questions;
11. Urgent Symptoms and Clinical Approval; 12. Multilingual Communication;
13. Static Appointment Calendar and Explicit Confirmation;
14. Security, Privacy, and Credential Management;
15. Structured Logging and LangSmith Observability; 16. Code Quality and Testing;
17. MVP Scope Restrictions; 18. Requirements Traceability
Added sections: Additional Constraints (requirements traceability); Development Workflow
Removed sections: none
Follow-up TODO: confirm the original ratification date.
-->

# Pranidhi Veterinary AI Assistant Constitution

## Core Principles

### 1. Approved Technology Stack
The MVP MUST use React 18, TypeScript, Vite, Tailwind CSS, shadcn/ui, and Lucide React
for the frontend; Python, FastAPI, and Pydantic for the backend; Anthropic Claude API
and LangGraph for AI and orchestration; MongoDB Atlas with PyMongo Async for application
data; and private AWS S3 for uploaded images. The approved deployment targets are Vercel
for the frontend and Render for the backend. Additional technologies or substitutions
require an approved constitution amendment before adoption. This fixed stack keeps
implementation aligned with PRD V2.0.

### 2. Separate Frontend and Backend Responsibilities
The React application MUST own the public website and pet-owner chat experience, including
message and image input, conversation display, appointment selection, and the client-side
session identifier. FastAPI MUST own API contracts, input and image validation, session
and owner management, business and safety rules, persistence, S3 access, and LangGraph
invocation. The frontend MUST NOT contain provider credentials or be trusted to enforce
business, clinical-safety, booking, or authorization rules.

### 3. Modular, Maintainable Architecture
Frontend and backend code MUST be organized into cohesive modules with clear responsibility
boundaries and agreed API and data contracts. UI components MUST remain separate from
API and workflow concerns; FastAPI routes MUST delegate to appropriate application logic
instead of embedding domain rules in transport handlers. The four workflows, knowledge
retrieval, persistence, image handling, and appointment validation MUST remain independently
maintainable and testable without introducing unapproved architectural dependencies.

### 4. Claude and LangGraph Orchestration
FastAPI MUST invoke LangGraph for incoming user messages. Claude MAY identify language,
intent and health category; identify missing information; generate bounded follow-up
questions and preliminary responses; and analyze validated images. LangGraph MUST maintain
the current workflow state, including conversation context, intent, retrieved knowledge,
follow-up count, image references and observations, and response. Model output MUST NOT
override deterministic backend rules or be treated as proof that an operation succeeded.

### 5. Four Workflows and Six Conditional Branches
The MVP MUST implement the four application workflows defined by PRD V2.0 Section 7:
Initial User Interaction (7.1), Main LangGraph Workflow (7.2), Pet Health Workflow (7.3),
and Image Analysis Workflow (7.4). The main workflow MUST route conditionally to exactly
these six request branches: Urgent Symptoms, Image Analysis, Pet Health, Product Query,
Diagnostic Query, and Appointment. Supported-language handling and backend safety checks
precede normal routing. Image observations MUST return to the main routing logic with the
original message and conversation context.

### 6. Deterministic Business and Medical Safety
FastAPI MUST enforce safety and business invariants independently of model classification,
including urgent-symptom handling, the follow-up limit, image validation, session access,
appointment slot validation, and confirmation of persisted outcomes. The assistant MUST
not claim a confirmed diagnosis, prescribe or dose medication, direct medication changes,
promise treatment outcomes, or present uncertain information as established fact.
Deterministic urgent indicators MUST take precedence over reassuring model output and MUST
also be checked on follow-up messages.

### 7. Targeted Markdown Knowledge Retrieval
The repository's `knowledge_base/topics/`, `knowledge_base/catalogues/`, and
`knowledge_base/workflow/` Markdown files are the configured knowledge source. The backend
MUST retrieve only documents relevant to the request and workflow, use the corresponding
topic or catalogue for each request type, and apply relevant workflow guidance. It MUST
not load the entire knowledge base for every request. When information is absent or
uncertain, the assistant MUST say it cannot confirm the information rather than invent it.
Knowledge content MUST remain maintainable without changing core conversation logic.
Content pending clinical review MUST NOT be represented as clinic-approved guidance.

### 8. MongoDB Persistence and Session Continuity
MongoDB Atlas MUST persist owner and pet details, session identifiers and status,
conversation messages and context, image metadata and S3 references, and appointment
records. A returning session MUST restore its conversation context. LangGraph state
represents active workflow context; it does not replace required MongoDB persistence.
Image binaries MUST remain in S3, not MongoDB. Persistence failures MUST be surfaced and
MUST NOT produce success-shaped booking, upload, or conversation claims.

### 9. Private S3 Image Storage
FastAPI MUST validate image type, size, and upload success before image analysis. The MVP
MUST accept JPEG/JPG, PNG, and WEBP images, store originals in a private AWS S3 bucket,
and keep object references and metadata in MongoDB. The backend MUST retrieve an image
through its stored private reference before sending it with relevant context to Claude
Vision. Public object access MUST NOT be enabled. An upload or retrieval failure MUST stop
dependent image analysis and return an explicit, safe error.

### 10. Maximum Two Clinical Follow-Up Questions
The assistant MUST ask no more than two clinical follow-up questions for one enquiry.
FastAPI MUST enforce and persist the count with conversation or enquiry state; repeated
messages, rephrasing, or additional images MUST NOT reset it. Once the limit is reached,
the workflow MUST proceed using available information and applicable safety guidance
without asking another clinical follow-up question.

### 11. Urgent Symptoms and Clinical Approval
Urgent requests MUST receive configured urgent-care guidance before ordinary questions or
information collection, in the owner's supported language. Basic urgent-symptom routing
and predefined guidance are MVP requirements; urgent indicators and guidance MUST receive
clinic clinical review and approval before production use. The assistant MUST NOT delay
care, recommend unverified medication or home treatment, or claim staff notification or
human review that has not occurred. A dedicated emergency escalation engine, urgent-case
dashboard, notifications, and staff response tracking are outside the MVP.

### 12. Multilingual Communication
The assistant MUST support English, Hindi, Telugu, and Bengali. It MUST detect the owner's
language, honor an explicit language choice, and maintain language continuity across
responses, follow-ups, appointments, and urgent guidance. Safety meaning and urgency MUST
be preserved in translation. Unsupported languages MUST receive the configured
unsupported-language response; uncertainty MUST NOT be resolved by inventing a translation
or symptom meaning.

### 13. Static Appointment Calendar and Explicit Confirmation
Appointment availability MUST come from `knowledge_base/catalogues/appointment-calendar.md`;
the MVP MUST NOT use live clinic scheduling or invent dates and slots. FastAPI MUST validate
the selected configured date and slot and required booking details. The application MUST
show the selected slot and obtain the owner's explicit confirmation before creating the
booking. It MUST save the booking in MongoDB and display confirmation only after successful
persistence, using the actual booking record. Availability reset MUST NOT silently delete
booking history.

### 14. Security, Privacy, and Credential Management
Secrets and provider credentials MUST be held in backend-managed environment configuration
and MUST NOT be committed or exposed to the browser. Deployed communication MUST use HTTPS.
The application MUST validate requests and uploads, authorize access to sessions,
conversations, and bookings, restrict S3 objects to private access, and collect only
information required for the conversation or booking. Personal data, credentials, and
image content MUST NOT be exposed through logs, traces, or another owner's session.

### 15. Structured Logging and LangSmith Observability
The backend MUST provide structured logs and LangSmith traces for workflow execution,
LLM and tool calls, retrieval, latency, errors, and token usage. Observability MUST support
diagnosis of failures without recording secrets or unnecessary personal data. Provider,
database, storage, retrieval, orchestration, and booking failures MUST be visible and
handled without claiming unconfirmed success.

### 16. Code Quality and Testing
Changes MUST preserve clear module boundaries, shared API/data contracts, and independently
maintainable configuration and knowledge content. Tests MUST cover deterministic safety
and business rules, API and persistence boundaries, error cases, and end-to-end operation
of the four approved workflows and six routing branches. The follow-up cap, urgent
preemption, image validation, appointment validation and confirmation, and failure
handling MUST be tested. Release validation MUST include the supported languages,
responsive interfaces, accessibility requirements, and end-to-end integration of the
approved services.

### 17. MVP Scope Restrictions
The MVP is the website-based pet-owner assistant defined by PRD V2.0. It MUST NOT silently
expand to WhatsApp Business API, staff dashboards or inboxes, human takeover, staff
assignment or notifications, dedicated emergency escalation, live calendar or external
calendar integration, payments, product ordering, prescription management, treatment
recommendations, or multi-clinic operation. These capabilities require a separately
approved scope and must not be implied to owners as available.

### 18. Requirements Traceability
Implementation and review MUST retain the traceability map in Additional Constraints.
PRD V2.0 is the primary product-requirements source; when it conflicts with the older PRD,
V2.0 governs. Requirement changes MUST update affected traceability and tests rather than
silently weakening an approved behavior.

## Additional Constraints

### Requirements Traceability

| Requirement | Constitution coverage |
| --- | --- |
| FR-001-FR-004 | Public website and configured clinic information (Principles 1-3) |
| FR-005-FR-010 | Chat interface, sessions, persistence, and continuity (Principles 2-3, 8) |
| FR-011-FR-015 | Supported languages, detection, continuity, and fallback (Principle 12) |
| FR-016-FR-022 | LangGraph, intent routing, state, and response persistence (Principles 4-6, 8) |
| FR-023-FR-027 | Urgent routing, predefined guidance, safety, and clinical approval (Principles 6, 11) |
| FR-028-FR-037 | Health categories, retrieval, two-question cap, preliminary assessment, and medical boundaries (Principles 6-7, 10) |
| FR-038-FR-052 | Image upload, private storage, validation, Claude Vision, and workflow integration (Principles 6, 9) |
| FR-053-FR-055 | Product catalogue retrieval and accuracy (Principle 7) |
| FR-056-FR-059 | Diagnostic catalogue retrieval and veterinary determination (Principle 7) |
| FR-060-FR-068 | Appointment request, static availability, validation, owner details, confirmation, and persistence (Principles 8, 13) |
| FR-069-FR-070 | Booking confirmation and static POC calendar behavior, as also specified in PRD V2.0 (Principle 13) |
| KB-001-KB-009 | Targeted retrieval, workflow guidance, non-invention, and independent content maintenance (Principle 7) |
| NFR-001-NFR-008 | Responsiveness, performance feedback, security, privacy, reliability, maintainability, observability, and accessibility (Principles 2-3, 8-9, 14-16) |

### Approved Knowledge Sources
Product, diagnostic, appointment, and clinic facts MUST come from the corresponding
configured knowledge document or application configuration. The existing knowledge-base
folder structure MUST be preserved unless an approved change updates the architecture and
traceability together. PRD V2.0 governs scope where older material or workflow notes conflict.

## Development Workflow

1. Changes MUST identify the affected principles and FR, KB, or NFR requirements.
2. Business and clinical rules MUST have deterministic tests independent of model behavior.
3. API, persistence, and workflow changes MUST preserve agreed contracts and be tested at
   the relevant integration boundaries.
4. Before release, reviewers MUST verify the MVP exclusions, security and privacy controls,
   clinical approval status of urgent guidance, and end-to-end acceptance criteria from
   PRD V2.0.
5. Failures MUST be explicit and actionable; implementations MUST NOT hide errors behind
   broad catches, silent defaults, or success-shaped fallbacks.

## Governance

This constitution governs engineering and safety invariants for the Pranidhi Veterinary AI
Assistant MVP. PRD V2.0 remains the primary source for product requirements and scope;
the older PRD MUST NOT override it. The knowledge base is the source for configured
veterinary and clinic content, subject to clinical approval requirements in this
constitution.

Amendments MUST document the reason, affected principles, requirement traceability, scope
and safety impact, and any migration or test changes. Approval MUST come from the project
owner; amendments affecting veterinary content, urgent indicators, or clinical guidance
also require an appropriate clinical approver. Reviewers MUST check changes for
constitution compliance before release.

Versioning follows semantic versioning: MAJOR for backward-incompatible governance changes,
MINOR for new principles or materially expanded requirements, and PATCH for clarifications
that do not change obligations. The version and amendment date MUST be updated with every
approved amendment.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): original adoption date is not recorded; confirm before ratifying. | **Last Amended**: 2026-12-11
