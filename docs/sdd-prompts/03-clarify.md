# Clarify — Combined Copilot prompt

```text
/speckit-clarify Review the generated Pranidhi Veterinary AI Assistant specification against constitution.md, the latest PRD V2.0, existing knowledge_base directory and the four approved workflow diagrams.

Resolve the five identified specification gaps using the following proposed MVP decisions:

1. Image Upload Limit
- Maximum 5 MB per image.
- Support JPEG, JPG, PNG and WEBP.
- Enforce backend file validation.

2. Clinical Approval
- A designated veterinary doctor from Pranidhi must approve clinical knowledge and urgent-care guidance before production release.
- Development and testing may proceed using synthetic test data.

3. Static Appointment Calendar
- Proposed timezone: Asia/Kolkata (IST).
- Exclude past dates and elapsed time slots.
- Validate availability on the backend.
- Maintain availability through the Markdown calendar.
- Support calendar reset for repeated demonstrations.

4. Data Retention
- Proposed 30-day retention for POC conversations and uploaded images.
- Coordinate MongoDB and S3 deletion.
- Record appointment-record retention separately for stakeholder approval.

5. Performance Targets
- Proposed text response: p95 within 10 seconds.
- Proposed image-analysis response: p95 within 20 seconds.
- Measure under documented POC test conditions.
- Provide appropriate loading indicators.

Additionally, review the following areas for genuine unresolved ambiguities:
- Secure session identification and conversation continuity.
- Multiple-intent routing priority.
- Urgent symptoms in unsupported languages.
- Follow-up question counter reset conditions.
- Image-only requests and image-analysis loop prevention.
- Appointment capacity, concurrency and duplicate bookings.
- Contact-number validation.
- Sensitive information protection in logs and LangSmith traces.

Recommend simple, secure and maintainable solutions suitable for the MVP.
Ask clarification questions only when a material decision cannot be resolved from the existing PRD, constitution or approved workflows.

Clearly distinguish:
- PRD-confirmed requirements.
- Proposed technical decisions.
- Business decisions pending stakeholder approval.
- Clinical decisions requiring veterinary approval.

Update spec.md with the proposed or confirmed clarifications and corresponding acceptance criteria.
Maintain an open-decisions.md register for unresolved approvals.
Preserve all 87 requirements: FR-001 to FR-070, KB-001 to KB-009, NFR-001 to NFR-008.
Verify these requirement IDs against the latest repository PRD.
Preserve all four approved workflows and six routing branches.
Use Bash through WSL for Spec Kit scripts.
Do not automatically approve stakeholder decisions.
Do not generate application code, commit, push or proceed to technical planning.
```
