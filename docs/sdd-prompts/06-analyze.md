# Analyze — Copilot command

The command actually used for the consistency analysis and re-analysis was:

```text
/speckit-analyze
```

When asked for remediation suggestions, select Yes (suggestions only; do not edit files).

## Optional expanded review prompt

This was prepared in the conversation as an alternative; the screenshots show the short command being used instead.

```text
/speckit-analyze Perform a final cross-artifact consistency analysis for the Pranidhi Veterinary AI Assistant MVP.

Review constitution.md, spec.md, plan.md, research.md, data-model.md, contracts/openapi.yaml, quickstart.md, requirements-traceability.md, open-decisions.md, tasks.md, latest PRD V2.0 and existing knowledge_base directory.

1. Constitution compliance: approved technology stack, architectural principles, medical safety, security, privacy and MVP scope restrictions.
2. Requirement coverage: FR-001 to FR-070, KB-001 to KB-009, NFR-001 to NFR-008; meaningful mapping to tasks, acceptance criteria and planned tests.
3. Workflow consistency: four workflows, six branches, unsupported-language outcome, deterministic urgent checks, maximum two clinical follow-up questions, image rerouting and loop prevention, explicit booking confirmation after persistence.
4. Technical consistency: API/data-model alignment, workflow state and persistence, appointment capacity/concurrency/idempotency, session authorization and coordinated MongoDB/S3 deletion.
5. Task quality: 57 unique task IDs, valid acyclic dependencies, implementation and testing coverage for each user story, safe parallel work, measurable completion criteria and valid approval references.
6. Approval governance: preserve pending clinical, business and technical approvals, verify TG-001 through TG-009, prevent premature gated work and avoid blocking unrelated work.
7. Scope and quality: identify missing, conflicting, duplicate or ambiguous requirements/tasks, scope expansion, and security or medical-safety gaps.

Classify findings as CRITICAL, HIGH, MEDIUM or LOW. Provide artifact location, related requirement IDs, description and recommended correction.
Distinguish verified findings from limitations of static analysis. Do not claim application functionality has been implemented or tested. Do not reopen resolved issues unless a genuine inconsistency remains.
Provide a final recommendation: READY FOR SENIOR REVIEW, READY FOR SENIOR REVIEW WITH MINOR CORRECTIONS, or CORRECTIONS REQUIRED BEFORE SUBMISSION.
Pending approvals may remain documented for senior review.
Perform read-only analysis. Do not modify files, install dependencies, generate code, execute tasks, commit or push.
```
