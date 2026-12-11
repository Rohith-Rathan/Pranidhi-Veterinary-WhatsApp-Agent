# Review and remediation — Copilot prompts

Run these as ordinary chat prompts, not as Spec Kit slash commands. They are historical project-specific review steps; apply only findings that still exist if reused.

## 1. Independent technical plan review

```text
Act as an independent senior software architect and review the generated technical plan for the Pranidhi Veterinary AI Assistant MVP.

Review .specify/memory/constitution.md, spec.md, plan.md, research.md, data-model.md, contracts/openapi.yaml, quickstart.md, requirements-traceability.md, open-decisions.md, latest PRD V2.0 and existing knowledge_base directory.

Verify:
1. Compliance with the constitution and approved technology stack.
2. Complete and meaningful traceability of all 87 requirements.
3. Preservation of the four approved workflows and exactly six routing branches.
4. Consistency between API contracts, database models and workflow state.
5. Secure session management and owner authorization.
6. Backend enforcement of medical safety and the two-question limit.
7. Image-analysis rerouting and loop prevention.
8. Appointment capacity, atomic persistence and idempotency.
9. Coordinated MongoDB and S3 retention and deletion.
10. Protection of sensitive information in logs and LangSmith traces.
11. Correct separation of confirmed requirements and proposed decisions.
12. Preservation of MVP scope.
13. MongoDB Atlas transaction support and deployment assumptions.
14. OpenAPI contract consistency and validation limitations.

Classify findings as critical implementation blocker, module-specific blocker, deployment blocker, production-release blocker, or non-blocking recommendation.
Do not treat pending business or clinical approvals as automatically blocking unrelated development activities.
Do not reopen resolved decisions unless a genuine contradiction exists.
Do not introduce additional scope or regenerate the entire plan.
Provide a final recommendation: APPROVE PLAN, CONDITIONALLY APPROVE PLAN FOR UNAFFECTED WORK, or DO NOT APPROVE PLAN.
Explain the reasoning and list only actionable findings.
Do not modify any files during this review. Do not install dependencies, generate application code, generate tasks, commit or push changes.
```

## 2. Targeted plan corrections

```text
Apply targeted corrections to the existing Pranidhi Veterinary AI Assistant technical plan based on the latest independent review.
Do not regenerate the entire technical plan.

1. Requirements Traceability
- Review all 87 requirement mappings individually against spec.md and the latest PRD V2.0.
- Correct the mismatched FR requirement labels, descriptions, architecture mappings and planned test references.
- Verify the entire traceability matrix, not only the initially identified rows.
- Ensure each requirement is mapped meaningfully and exactly once.

2. Urgent-Response Language Sequencing
- Resolve the inconsistency between language identification and urgent-symptom routing.
- Ensure deterministic urgent-symptom safety checks cannot be bypassed.
- Define how approved urgent-care guidance is selected in the detected or supported response language.
- Define safe fallback behaviour when language detection is unavailable.
- Keep any unresolved clinical fallback-language policy subject to veterinary approval.
- Preserve the four approved workflows and exactly six routing branches.
- Keep unsupported language as a response outcome, not a seventh branch.

3. Appointment Concurrency
Define the proposed atomic booking transaction, including calendar version validation, conditional capacity update, reserved_count below configured capacity before incrementing, slot availability revalidation, idempotency-key validation, transaction conflict handling, bounded transaction retry behaviour, rollback on persistence failure and confirmation only after successful transaction commit.
Keep calendar capacity and Atlas transaction-support approval gates intact.

4. Retention Execution
- Document a proposed scheduled retention and reconciliation mechanism compatible with the approved deployment architecture.
- Define coordinated MongoDB and S3 deletion.
- Handle partial deletion, transient failures and retries.
- Do not claim successful deletion until the required records and objects have been removed or made inaccessible according to the approved policy.
- Keep retention policy and scheduling decisions conditional on stakeholder approval.
- Do not introduce an unapproved scheduler or infrastructure dependency.

5. Unsupported-Language Enquiry State
- An unsupported-language outcome without an identified actionable intent should not create a new clinical enquiry.
- Preserve any existing active enquiry state without resetting its follow-up counter.
- Allow a valid urgent-symptom route to take priority where applicable.
- Align the data model, LangGraph state and OpenAPI response contract.

6. Pending Approvals
Preserve all existing approval gates in open-decisions.md, including session security, calendar capacity and freshness, clinical approval, image upload limit, retention policy, performance targets, runtime and dependency approvals, Atlas transaction support, and full OpenAPI validator approval.
Do not mark any pending decision as approved.

7. Final Validation
Verify all 87 requirement mappings for accuracy and completeness, all four approved workflows and exactly six branches, API and data-model consistency, internal OpenAPI references and constitution compliance.
Report modified files, resolved findings and remaining approval gates. State whether the plan is ready for conditional task generation.
Do not install additional dependencies, introduce new features, modify knowledge-base content, generate application code, commit or push changes.
Stop after the final correction report.
```

## 3. Corrections after the first consistency analysis

```text
Apply the targeted remediation suggested in the latest /speckit-analyze report.
Use the existing analysis findings as the correction reference.

1. Resolve critical finding C1 by explicitly documenting constitution-mandated accessibility acceptance criteria, testing tasks and release validation.
2. Align appointment capacity wording across spec.md, plan.md, data-model.md and tasks.md with OD-003. Preserve the pending approval status.
3. Correct the T032/T033 parallel execution example and associated dependencies. Do not mark dependent tasks as independently parallelizable.
4. Add deterministic acceptance scenarios and planned tests for multi-intent handling, including urgent-symptom routing priority.
5. Add explicit acceptance scenarios and planned tests for image-analysis outcomes, including successful analysis, failure, image-only requests, rerouting and loop prevention.

Make only the necessary targeted corrections.
Preserve all 87 source requirements, all four approved workflows, exactly six routing branches, approved technology stack, MVP scope, medical safety boundaries and existing stakeholder approval gates.
Update task counts, requirement mappings and dependencies if affected by these corrections.
Do not mark any pending stakeholder decision as approved.
Do not regenerate the entire specification, technical plan or task list.
Do not introduce unapproved dependencies or technologies.
Report the modified files, resolved findings and remaining issues.
Do not generate application code, execute development tasks, commit or push changes.
```

## 4. Final validation wording correction

```text
Apply the final targeted wording correction identified by /speckit-analyze in plan.md.

Clearly distinguish completed text-level OpenAPI reference checks from pending YAML parsing, schema validation and formal OpenAPI conformance validation of the revised contract.
Keep TG-005 pending.
Do not modify other requirements, architecture, tasks or approval statuses.
Verify that the corrected wording is consistent with open-decisions.md and tasks.md.
Do not install dependencies, generate application code, commit or push changes.
```

## Reported outcome (not a prompt)

The final analysis reported 87/87 source requirements, 14/14 buildable success criteria with planned task coverage, 57 tasks, 96/96 constrained field citations, zero ambiguities, zero material duplications and zero critical issues. The last wording correction was subsequently reported complete. TG-005 remains pending; T049 remains gated. These are reported static documentation results, not executed application tests or independent verification. No implementation approval is implied.
