# Tasks — Copilot prompt

```text
/speckit-tasks Generate a complete, structured development task list for the Pranidhi Veterinary AI Assistant MVP.

Read and analyse the existing project artifacts:
- .specify/memory/constitution.md
- spec.md
- plan.md
- research.md
- data-model.md
- contracts/openapi.yaml
- quickstart.md
- requirements-traceability.md
- open-decisions.md
- Latest PRD V2.0
- Existing knowledge_base directory

Use the corrected technical plan as the implementation reference.

1. Development Phases
Organize tasks into the following phases:
- Phase 1: Project setup and configuration.
- Phase 2: Foundational architecture and shared services.
- Phase 3: Public website and chatbot interface.
- Phase 4: Session management and conversation persistence.
- Phase 5: Multilingual communication and intent identification.
- Phase 6: LangGraph orchestration and medical safety.
- Phase 7: Knowledge retrieval and pet-health assessment.
- Phase 8: Image upload and analysis.
- Phase 9: Product and diagnostic queries.
- Phase 10: Appointment booking.
- Phase 11: Security, privacy, retention and observability.
- Phase 12: Integration and end-to-end testing.
- Phase 13: Deployment and production-readiness validation.

2. Task Definition
For each task, specify unique task ID, task description, related user story, associated PRD requirement IDs, expected files or components, dependencies, parallel execution eligibility, expected deliverable, completion criteria and applicable approval gates.
Follow the standard Spec Kit tasks.md checklist format.
Mark parallelizable tasks with [P] only when they have no unresolved dependencies or conflicting file modifications.

3. Approval and Dependency Management
Classify tasks as:
- READY: Can proceed once development is authorized.
- GATED: Requires a documented decision or dependency approval.
- RELEASE-GATED: Requires approval before production release.
Reference the relevant decision IDs from open-decisions.md for every gated task.
Do not mark proposed decisions as approved.
Allow independent development and synthetic-data testing without waiting for unrelated stakeholder approvals.

4. Mandatory Requirements
Ensure tasks cover all 87 PRD requirements, all four approved workflows, exactly six conditional routing branches, deterministic urgent-symptom handling, maximum two clinical follow-up questions per enquiry, secure session management, targeted Markdown knowledge retrieval, private AWS S3 image storage, image-analysis rerouting and loop prevention, atomic appointment capacity enforcement, booking idempotency and transaction handling, explicit owner confirmation, coordinated MongoDB and S3 retention and deletion, structured logging and LangSmith privacy protection, multilingual communication, error handling and failure recovery.

5. Testing Tasks
Include tasks for unit testing, API contract testing, integration testing, end-to-end testing, medical safety testing, multilingual testing, image-processing testing, session authorization testing, appointment concurrency testing, retention and deletion testing, performance testing.
Keep unapproved testing tools and formal OpenAPI validation subject to their existing approval gates.

6. Parallel Development
Identify independent workstreams for frontend development, backend and database development, AI and LangGraph development, knowledge-base integration, image-processing integration, appointment booking, QA and integration, deployment.
Define integration checkpoints to ensure teams follow the shared API contracts and data model.

7. Final Validation
Before completing tasks.md:
- Verify coverage of all 87 requirements.
- Verify task dependencies.
- Verify user-story coverage.
- Verify constitution compliance.
- Verify consistency with the corrected technical plan.
- Verify that approval-gated tasks cannot be executed prematurely.
- Identify the critical path and parallel development opportunities.

Generate tasks.md in the existing specs/001-veterinary-assistant-mvp/ directory.
Do not regenerate the existing specification or technical plan unnecessarily.
Do not introduce unapproved features, technologies or dependencies.
Use Bash through WSL for Spec Kit scripts.
Do not execute development tasks, generate application code, install dependencies, commit or push changes.
Stop after generating tasks.md and reporting the validation results.
```
