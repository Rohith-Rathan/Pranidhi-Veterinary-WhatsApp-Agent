# Constitution — Copilot prompt

Use in Copilot Chat. This is the project-specific prompt, not the generated constitution.

```text
/speckit-constitution Create the project constitution for the Pranidhi Veterinary AI Assistant MVP.

Read the following existing project resources:
- PRD-Pranidhi Veterinary AI Assistant V2.0.pdf
- knowledge_base/catalogues/
- knowledge_base/topics/
- knowledge_base/workflow/
- All four finalized application workflow diagrams included in Section 7 of PRD V2.0.

Treat PRD V2.0 as the primary source of truth. Do not use the older PRD for conflicting requirements.

Define the constitution covering:
1. Approved technology stack.
2. Frontend and backend separation.
3. Modular React and FastAPI architecture.
4. Claude and LangGraph orchestration.
5. Four approved workflows and six conditional routing branches.
6. Deterministic backend enforcement of business and medical safety rules.
7. Markdown-based targeted knowledge retrieval.
8. MongoDB persistence and session management.
9. Private AWS S3 image storage.
10. Maximum two clinical follow-up questions per enquiry.
11. Urgent-symptom handling and clinical approval.
12. Multilingual communication.
13. Static appointment calendar, slot validation and explicit owner confirmation.
14. Security, privacy and credential management.
15. Structured logging and LangSmith observability.
16. Code quality, maintainability and testing standards.
17. MVP scope restrictions.
18. Project governance and amendment rules.

Maintain traceability to FR-001–FR-068, KB-001–KB-009 and NFR-001–NFR-008.
Preserve the existing repository content and knowledge-base structure.
Do not introduce unapproved technologies or make undocumented business decisions.
If the PDF cannot be read, report the limitation rather than assuming its contents.
Generate or update .specify/memory/constitution.md.
Do not generate application code, commit changes, push changes or proceed to the specification stage.
```

Historical note: this initial prompt preceded discovery of FR-069 and FR-070 in the 33-page repository PRD. Subsequent prompts use FR-001–FR-070 (87 total requirements including KB and NFR). Do not interpret the earlier range as an exclusion of the additional requirements. Verify against the current repository PRD if rerunning.
