# Plan — Copilot prompt

```text
/speckit-plan Create a complete technical implementation plan for the Pranidhi Veterinary AI Assistant MVP.

Reference documents:
- .specify/memory/constitution.md
- specs/001-veterinary-assistant-mvp/spec.md
- specs/001-veterinary-assistant-mvp/open-decisions.md
- PRD-Pranidhi Veterinary AI Assistant V2.0.pdf
- Existing knowledge_base directory
- Four finalized application workflow diagrams in Section 7 of the PRD.

Treat the latest repository PRD, constitution and clarified specification as the authoritative project references.

1. Approved Technology Stack
- Frontend: React 18, TypeScript, Vite
- Styling: Tailwind CSS
- UI Components: shadcn/ui
- Icons: Lucide React
- Backend: Python, FastAPI
- Data Validation: Pydantic
- AI Provider: Anthropic Claude API
- AI Orchestration: LangGraph
- Database: MongoDB Atlas
- Database Driver: PyMongo Async
- Image Storage: Private AWS S3
- Knowledge Retrieval: Existing Markdown knowledge base
- Observability: Structured logging and LangSmith
- Communication: REST APIs
- Frontend Deployment: Vercel
- Backend Deployment: Render
Do not introduce additional technologies without approval.

2. Frontend Planning
Define React application folder structure, reusable components, public website and chatbot screens, routing, session identifier management, conversation history, multilingual communication, image upload and preview, loading and error states, appointment calendar and slot selection, appointment details and confirmation, API integration, responsive and accessible layouts.

3. Backend Planning
Define a modular FastAPI architecture covering API routes, Pydantic request and response schemas, business logic services, repository and database operations, session authorization, owner and pet information management, conversation persistence, knowledge retrieval, LangGraph orchestration, Claude API integration, AWS S3 integration, appointment management, input validation, centralized error handling, configuration and environment variables.

4. LangGraph Workflow Planning
Preserve all four approved application workflows:
- Initial User Interaction.
- Main conversation workflow, using the exact name from PRD Section 7.2.
- Pet Health Workflow.
- Image Analysis Workflow.
Maintain exactly six conditional routing branches: Urgent Symptoms, Image Analysis, Pet Health, Product Query, Diagnostic Query, Appointment.
Unsupported language must remain a response outcome, not a seventh workflow branch.
Define LangGraph state schema, LLM nodes, deterministic logic nodes, tool nodes, conditional edges, state transitions, conversation state restoration, follow-up enquiry persistence, workflow completion and failure handling.
Enforce urgent-symptom safety checks on initial messages and follow-up responses.
Enforce the maximum two clinical follow-up questions per enquiry through backend logic.
Prevent repeated image-analysis routing loops.

5. Knowledge Base Planning
Inspect and reuse the existing knowledge_base directory. Preserve catalogues/, topics/, workflow/.
Define targeted Markdown retrieval based on intent and health category.
Do not load the entire knowledge base for every request.
Define missing-information and retrieval-failure behaviour. Maintain clinical approval boundaries.

6. Database Planning
Define MongoDB logical entities, collection schemas, relationships, validation rules and indexes for pet owners, pets, sessions, conversations and messages, enquiry state, image metadata and appointment bookings.
Include explicit persistence flows for owner-confirmed pet information.
Do not persist model-inferred pet information as confirmed facts.
Define secure session restoration and server-side owner association.
Prevent unauthorized access to application records.
Use atomic capacity enforcement and idempotency for appointment booking. Do not introduce a unique-slot restriction that conflicts with configurable slot capacity.

7. API Planning
Generate a complete OpenAPI contract covering session creation and restoration, conversation messages and history, pet information persistence, image upload and analysis, appointment availability, appointment validation, owner confirmation, booking creation and confirmation, and applicable data deletion operations.
For every endpoint, define request schemas, response schemas, authorization, status codes, validation rules and error responses.
Do not introduce unnecessary endpoints or features outside the specification.
Validate every OpenAPI reference and ensure the contract is structurally valid.

8. Image Storage and Analysis
Define image format and size validation, private AWS S3 upload, MongoDB metadata persistence, secure image retrieval, Claude Vision integration, image observations, conditional rerouting, image-only request behaviour, image-analysis loop prevention, upload and retrieval failure handling, and coordinated MongoDB and S3 deletion.
Keep the proposed 5 MB upload limit configurable pending approval.

9. Appointment Booking
Follow the finalized appointment workflow.
Define Markdown calendar retrieval, date and slot display, calendar freshness validation, past-slot handling, slot capacity, concurrent booking protection, contact-number validation, owner and pet details, explicit owner confirmation, backend revalidation before persistence, atomic booking creation, idempotency, appointment ID generation, booking confirmation, and calendar reset for demonstrations.
Do not confirm a booking unless persistence succeeds. Keep unresolved calendar policies explicitly documented.

10. Security and Medical Safety
Define secure session credentials, server-side authorization, backend-only secrets, HTTPS, private S3 storage, input and file validation, prompt-injection protection, medical safety enforcement, clinical approval gates, data minimization, retention and deletion, and sensitive-information redaction in logs and traces.
Do not store sensitive credentials or unnecessary owner information in browser storage.
Do not assume clinical content has received veterinary approval.

11. Testing Strategy
Define unit tests, API contract tests, integration tests, end-to-end tests, multilingual tests, medical safety tests, image-processing tests, session authorization tests, appointment concurrency and idempotency tests, retention and deletion tests, failure-recovery tests and performance tests.
Mark additional testing tools as proposed dependencies if they are not already approved.
Keep performance targets conditional on approved test conditions.

12. Deployment Planning
Define frontend deployment on Vercel, backend deployment on Render, MongoDB Atlas configuration, private AWS S3 configuration, environment variables, database index deployment, dependency configuration, health checks, monitoring and production-readiness gates.
Do not provision paid services or assume an approved production infrastructure tier.

13. Requirements Traceability
Generate individual mappings for all 87 requirements: FR-001 to FR-070, KB-001 to KB-009, NFR-001 to NFR-008.
Map each requirement to the relevant architecture component, workflow, API contract, data model or planned test.
Distinguish planned coverage from implemented and tested functionality.

14. Pending Decisions and Approval Gates
Reuse the existing open-decisions.md. Preserve proposed values and approval statuses.
Classify pending decisions according to whether they block all implementation, specific modules, deployment, or production release.
Do not reopen resolved decisions without a genuine conflict.
Do not treat proposed values as approved requirements.
Allow conditional technical planning while retaining explicit implementation and production approval gates.

15. Expected Deliverables
Generate or update plan.md, research.md, data-model.md, contracts/openapi.yaml, quickstart.md, requirements-traceability.md and open-decisions.md.

16. Final Validation
Before completing the plan:
- Verify constitution compliance.
- Verify all 87 requirements individually.
- Verify all four workflows.
- Verify exactly six routing branches.
- Validate OpenAPI schemas and references.
- Check consistency between data models, API contracts and workflows.
- Identify unresolved decisions and blockers.
- Check for unauthorized scope expansion.
- Report validation results honestly.

Use Bash through WSL for Spec Kit scripts.
Do not generate application implementation code.
Do not commit or push changes.
Do not proceed to task generation until the technical plan has been reviewed.
```
