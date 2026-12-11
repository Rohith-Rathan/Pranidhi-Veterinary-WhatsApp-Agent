# Specify — Copilot prompt

```text
/speckit-specify Build the complete Pranidhi Veterinary AI Assistant MVP based on the latest PRD V2.0 available in this repository and the generated project constitution.

Read and analyse:
- .specify/memory/constitution.md
- PRD-Pranidhi Veterinary AI Assistant V2.0.pdf
- knowledge_base/catalogues/
- knowledge_base/topics/
- knowledge_base/workflow/
- All four finalized workflow diagrams in Section 7 of the PRD.

Verify the exact functional requirement IDs and total requirement count from the latest PRD before generating the specification. Include FR-069 and FR-070 if they are present in the document.

Cover all ten functional modules:
1. Public Website
2. Chatbot Interface
3. Multilingual Communication
4. LangGraph Conversation Orchestration
5. Urgent Symptoms
6. Pet Health Workflow
7. Image Upload and Analysis
8. Product Queries
9. Diagnostic Queries
10. Appointment Booking

Strictly follow the four approved workflows and six conditional routing branches.

Generate a complete spec.md containing:
- Prioritized user stories.
- Functional requirements.
- Knowledge-base requirements.
- Non-functional requirements.
- Business rules.
- User journeys and workflow behaviour.
- Key data entities.
- Given-When-Then acceptance scenarios.
- Edge cases and error handling.
- Measurable success criteria.
- MVP scope restrictions.
- Requirement traceability.
- Unresolved clarification items.

Preserve medical safety boundaries, deterministic backend validations, the two-question limit, image-analysis rerouting and explicit appointment confirmation.
Treat the latest repository PRD as the primary source of truth.
Do not silently introduce new requirements or make undocumented business assumptions.
Use Bash through WSL for Spec Kit shell scripts, not Windows PowerShell.
Do not generate application code, commit changes, push changes or proceed to technical planning.
```
