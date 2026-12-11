# Feature Specification: Pranidhi Veterinary AI Assistant MVP

**Feature Branch**: Not set (no branch hook configured)

**Created**: 2026-12-11

**Status**: Draft

**Input**: Build the complete Pranidhi Veterinary AI Assistant MVP from the repository's latest PRD V2.0 and project constitution. This specification covers all ten functional modules, the four Section 7 workflows, six conditional routing branches, and traceability to the source requirements.

The latest PRD contains **70 functional requirements: FR-001 through FR-070, with no gaps**. This count was verified from the requirement labels in the PDF. FR-069 and FR-070 are included.
The specification preserves all **87 requirement IDs**: FR-001 through FR-070, KB-001 through KB-009, and NFR-001 through NFR-008.

## Clarifications

### Session 2026-12-11

- **PRD-confirmed**: The MVP has 70 functional requirements, four Section 7 workflows, six request branches, and the ten functional modules listed below.
- **Knowledge-base-confirmed**: The appointment calendar is static, maintained in Markdown, validated by the application, resettable for demonstrations, and uses Asia/Kolkata time with 30-minute appointments.
- **Business decisions pending stakeholder approval**: User-proposed 5 MB image cap; 30-day POC retention for conversations and images; 10-second text and 20-second image-analysis p95 targets; exclusion of past dates and elapsed slots; single-booking slot capacity; and use of synthetic test data during development and testing.
- **Clinical decisions requiring veterinary approval**: A designated Pranidhi veterinary doctor must approve clinical knowledge, urgent-care guidance, and the English urgent fallback before production. The clinic must identify the doctor and record approval; this specification does not grant that approval.
- **Proposed technical decisions**: A non-secret opaque session reference with separate server-side authorization; urgent-first intent priority; image analysis as a single preprocessing pass before rerouting; explicit enquiry reset; duplicate-submission protection; internationally formatted contact numbers; and redaction of sensitive content from logs and traces. The cookie/CORS/CSRF design requires security review.
- **Approval status**: Proposed limits, retention, performance targets, calendar filtering, and booking capacity remain open decisions in [open-decisions.md](open-decisions.md). PRD-confirmed requirements remain requirements; user proposals are not treated as signed-off policy.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Access the Assistant and Continue a Conversation (Priority: P1)

As a pet owner, I want to reach the assistant from the clinic website and continue a prior conversation, so I can ask for help without a mandatory setup step.

**Why this priority**: Website access and conversation continuity are the entry point for every MVP journey.

**Independent Test**: Open the website on phone, tablet, and desktop sizes, start a chat, send a message, then reopen the same session and verify its conversation context. Also verify keyboard operation, visible focus, accessible control names and status announcements, readable text, sufficient contrast, and appropriately sized mobile targets.

**Acceptance Scenarios**:

1. **Given** a visitor on the public website, **When** they select "Chat with us", **Then** the chatbot opens, displays the configured welcome message, and accepts a message without requiring language selection.
2. **Given** a returning owner with a valid session identifier, **When** they send a new message, **Then** the assistant continues the associated conversation rather than starting with empty context.
3. **Given** a new session, **When** the first message is received, **Then** a session and associated owner record are created and subsequent conversation messages are retained.
4. **Given** a phone, tablet, or desktop browser, **When** the owner uses the site and chat, **Then** the content and controls remain usable at that screen size.
5. **Given** a new session is created, **When** the owner returns with its identifier, **Then** the identifier contains no personal information, is difficult to guess, is not exposed in a URL or observability record, does not authorize access by itself, and cannot retrieve another owner's conversation without the owner-bound server authorization credential.
6. **Given** an owner navigates the public site and chat using a keyboard or assistive technology, **When** they use the interface on a supported screen size, **Then** all controls have accessible names and visible focus, status changes are announced, text is readable with sufficient contrast, and mobile interaction targets are appropriately sized.

### User Story 2 - Receive Safe Guidance for a Pet Health Concern (Priority: P1)

As a pet owner, I want preliminary information grounded in the relevant topic guidance, so I can understand possible next steps without receiving a diagnosis or prescription.

**Why this priority**: Pet-health assistance is the primary purpose of the product and carries clinical-safety requirements.

**Independent Test**: Submit concerns from each supported health category, answer follow-up questions, and verify relevant guidance, limits, and medical boundaries.

**Acceptance Scenarios**:

1. **Given** a concern about skin and fur, digestion and appetite, limping and mobility, behaviour, or a general visible concern, **When** the owner asks for help, **Then** the corresponding category guidance is used and the response is preliminary, not a confirmed diagnosis.
2. **Given** essential clinical context is missing, **When** the assistant asks follow-up questions, **Then** it asks no more than two clinical questions for the enquiry and retains the count across repeated messages.
3. **Given** two clinical follow-up questions have already been asked, **When** the owner adds information or another image, **Then** the assistant does not ask a third clinical question and continues using available information and safety guidance.
4. **Given** an answer, image, or catalogue does not establish a diagnosis, **When** the assistant responds, **Then** it states uncertainty and does not prescribe, dose, change medication, promise an outcome, or recommend unsupported treatment.
5. **Given** the same concern is resumed within 24 hours, **When** the owner continues the conversation, **Then** the existing enquiry and question count resume; the count resets only after explicit confirmation of a new problem or another pet.
6. **Given** a non-urgent message contains multiple requests, **When** the owner has named a primary request, **Then** that request is handled first and the original message remains in conversation history so the other request is recoverable; if none is clear, the assistant asks which to handle first without losing either request.

### User Story 3 - Get Urgent-Symptom Guidance Without Delay (Priority: P1)

As a pet owner describing a potentially urgent symptom, I want immediate configured safety guidance in my language, so routine chat does not delay veterinary care.

**Why this priority**: Delay or misleading advice in urgent situations can put an animal at risk.

**Independent Test**: Submit each configured urgent-indicator test case, including on a follow-up message, and verify the urgent branch precedes ordinary questions.

**Acceptance Scenarios**:

1. **Given** a message matches a configured urgent indicator, **When** it is received, **Then** the urgent-symptom branch returns configured urgent-care guidance before routine follow-up questions or detail collection.
2. **Given** the model classifies a message as non-urgent but a deterministic urgent rule matches, **When** safety checks run, **Then** the deterministic rule routes it to urgent guidance.
3. **Given** an urgent request in English, Hindi, Telugu, or Bengali, **When** guidance is returned, **Then** the approved language version preserves urgency and does not claim staff were notified or reviewed the case.
4. **Given** urgent guidance is not yet clinically approved, **When** a production release is prepared, **Then** the release is blocked until clinic clinical approval is recorded.
5. **Given** an urgent indicator is recognized in an unsupported language, **When** the assistant responds, **Then** it uses the clinic-approved English urgent fallback rather than the ordinary unsupported-language response alone and does not invent a translation.
6. **Given** clinical knowledge or urgent guidance is not approved, **When** development or testing proceeds, **Then** only synthetic test data is used and the production release remains blocked.
7. **Given** a message contains both a deterministic urgent indicator and one or more non-urgent requests, **When** routing runs, **Then** Urgent Symptoms takes priority and returns approved urgent guidance before any non-urgent request is handled or clarified.

### User Story 4 - Share a Photograph for Preliminary Visual Observations (Priority: P1)

As a pet owner, I want to upload a pet photograph for preliminary observations, so relevant visible details can inform the appropriate conversation workflow.

**Why this priority**: Image analysis is an explicit MVP capability and must be safe, private, and correctly routed.

**Independent Test**: Submit supported, unsupported, irrelevant, and poor-quality image cases with a concern; verify validation outcomes and routing.

**Acceptance Scenarios**:

1. **Given** a supported JPEG/JPG, PNG, or WEBP image is at or below the proposed 5 MB limit and passes validation, **When** the owner submits it with a message, **Then** the original is stored privately, its metadata and reference are retained, and the reference is included in workflow context; the proposed limit remains subject to stakeholder approval.
2. **Given** the image is a relevant pet image of sufficient quality and analysis returns a valid structured result, **When** visual analysis completes, **Then** the result describes visible observations and limitations without claiming a diagnosis.
3. **Given** an image is not a pet image, unrelated, poor quality, or of uncertain relevance, **When** suitability validation completes, **Then** the owner is respectively asked for a pet image, asked to explain the image's relevance, asked to re-upload a better image, or asked for clarification; no unsupported observations are passed into the Pet Health Workflow.
4. **Given** valid observations are returned, **When** image analysis completes, **Then** the observations and original non-urgent request return to the main conditional router once; the applicable branch, including Pet Health for a health concern, handles the request without re-entering Image Analysis for that image during the same request.
5. **Given** image upload, private retrieval, model analysis, or structured-result validation fails, **When** image analysis is requested, **Then** the owner receives an explicit safe error and no incomplete or invalid observations continue through routing.
6. **Given** an image is submitted without text, **When** it passes image validation, **Then** it is analyzed once and the owner is asked what help they need; asking for clinical context counts toward the two-question limit, and the same image is not analyzed again during a follow-up unless the owner explicitly resubmits it in a later request.
7. **Given** an image exceeds the proposed 5 MB limit, **When** the proposed limit is approved and validation runs, **Then** the image is rejected with a clear size message and is not stored or analyzed.

### User Story 5 - Communicate in a Supported Language (Priority: P1)

As a pet owner, I want to converse in English, Hindi, Telugu, or Bengali without a required language-selection step, so the assistant is accessible in my preferred language.

**Why this priority**: Multilingual communication applies across all user journeys, including urgent guidance.

**Independent Test**: Start and continue conversations in each supported language, including mixed-language inputs and urgent requests.

**Acceptance Scenarios**:

1. **Given** an incoming message in a supported language, **When** the assistant replies, **Then** it uses the detected or explicitly selected language and maintains that preference.
2. **Given** a veterinary term appears in an otherwise supported-language message, **When** the assistant responds, **Then** it does not switch languages solely because of that term and preserves the term's meaning.
3. **Given** the message language is unsupported, **When** it is identified, **Then** the owner receives the configured unsupported-language message.
4. **Given** the message is unclear but contains a recognizable urgent indicator, **When** the assistant processes it, **Then** urgent handling takes priority over language uncertainty.
5. **Given** the browser language is supported, **When** the chat first opens, **Then** the initial interface uses that language; otherwise it uses English, and an optional selector can change it without becoming a required first step.

### User Story 6 - Ask About Products and Diagnostic Services (Priority: P2)

As a pet owner, I want accurate explanations of listed products and diagnostic services, so I can understand their purpose and ask the clinic about details that are not configured.

**Why this priority**: Catalogue enquiries support the clinic experience but do not supersede health safety or booking access.

**Independent Test**: Ask representative product and test questions, then request unavailable prices, stock, availability, or sample instructions.

**Acceptance Scenarios**:

1. **Given** a product question, **When** the assistant responds, **Then** it uses configured product information and does not invent price, stock, delivery, suitability, or medical claims.
2. **Given** a diagnostic question, **When** the assistant responds, **Then** it explains a relevant test only from configured information and states that a veterinarian determines whether it is appropriate.
3. **Given** price, stock, test availability, turnaround time, or sample requirements are unavailable, **When** the owner asks, **Then** the assistant says it cannot confirm the detail and offers clinic assistance without implying an order or test booking was placed.

### User Story 7 - Select and Confirm a Static-Calendar Appointment (Priority: P2)

As a pet owner, I want to choose a configured appointment slot and confirm the details before booking, so I know the appointment is recorded only after successful creation.

**Why this priority**: Appointment booking completes a core MVP service while requiring strict validation and confirmation.

**Independent Test**: Select a configured available slot, enter required details, confirm, and verify the actual booking record is reflected in the confirmation.

**Acceptance Scenarios**:

1. **Given** the owner requests an appointment, **When** availability is presented, **Then** only configured dates and slots are shown and the owner can select one.
2. **Given** a selected date or slot is not configured or available, **When** booking validation runs, **Then** the booking is rejected and the owner can select another available slot.
3. **Given** required owner and pet details have been collected, **When** the selected details are shown for confirmation, **Then** no booking is created until the owner explicitly confirms.
4. **Given** the owner confirms and booking creation succeeds, **When** the result is returned, **Then** the booking is associated with the owner and conversation and the confirmation uses the actual booking identifier, owner, pet, date, time, and configured clinic information.
5. **Given** the owner declines or booking persistence fails, **When** the flow ends, **Then** no successful booking confirmation is displayed.
6. **Given** an appointment is requested, **When** configured availability is displayed, **Then** dates and elapsed slots in Asia/Kolkata time are excluded; the past-slot filter is a proposed policy pending stakeholder approval.
7. **Given** owners submit confirmations for the same available slot at nearly the same time, **When** the application validates and reserves it, **Then** successful bookings never exceed the approved capacity and a repeated submission with the same idempotency key does not create a duplicate; a one-booking limit applies only if OD-003 approves capacity one.
8. **Given** an owner enters a contact number, **When** the application validates required details, **Then** it accepts international formatting, requires a non-empty number, and does not assume an Indian-only number format.

### User Journey and Workflow Behaviour

The MVP MUST follow the four finalized workflows in PRD V2.0 Section 7:

1. **Initial User Interaction (7.1)**: Website visitor opens chat; the welcome message is displayed; the owner submits a message or image with a session identifier; the existing session and context are retrieved or a new session and owner record are created. Images are validated, privately stored, and referenced in workflow context before the conversation workflow is invoked. Text-only requests proceed with the conversation context.
2. **Main LangGraph Workflow (7.2)**: Identify language and intent; run urgent-symptom checks before unsupported-language handling; apply deterministic backend safety checks; route to exactly one of six branches: Urgent Symptoms, Image Analysis, Pet Health, Product Query, Diagnostic Query, or Appointment. For multiple non-urgent requests, honor the owner's explicit primary request or ask which to handle first. Update workflow state, persist the user, assistant, and question messages, and return the response to the chat. Apply safety checks to follow-up messages too.
3. **Pet Health Workflow (7.3)**: Identify one of the five supported health categories; retrieve its topic guidance; identify missing information; generate follow-up questions only within the persisted two-question limit; update and reassess state after answers; retrieve relevant veterinary knowledge and provide a preliminary assessment when sufficient information is available.
4. **Image Analysis Workflow (7.4)**: Retrieve the original private image using its stored reference; analyze it with the relevant message and conversation context; validate pet presence, relevance, quality, and usefulness; return a structured result. Reject, clarify, or request a new image when unsuitable. Return validated observations to the main conditional-routing logic with the original query and context, so the relevant workflow can use them. Process each image at most once per request; an image-only request asks for the owner's concern after validation rather than looping back through image analysis.

The six branches are the complete MVP intent-routing set. Image Analysis is not a terminal health assessment: after valid observations, the main routing logic runs again with the original request and image context.

### Edge Cases

- A model does not detect an urgent symptom that matches a deterministic urgent indicator.
- An urgent indicator appears in a follow-up message, mixed-language message, or unclear message.
- More than two clinical questions appear necessary, or the owner repeats the same enquiry.
- A session identifier is unknown, malformed, or does not belong to the requesting owner.
- The supported image file type is invalid, exceeds the configured size limit, fails upload, or cannot be retrieved.
- The image is not a pet, is unrelated to the stated concern, has insufficient quality, or cannot be analyzed meaningfully.
- The image-analysis result is incomplete, malformed, or fails backend validation.
- Knowledge retrieval returns no relevant document or fails.
- A product price, inventory level, service price, test availability, or turnaround time is absent from configured content.
- A selected date or slot is invalid, unavailable, or no longer available at the time of booking.
- Required owner or pet details are missing, the owner declines confirmation, or booking persistence fails.
- The conversational service, workflow, persistence service, or image storage is unavailable.
- A request uses an unsupported language or contains ambiguous mixed-language content.
- A recognizable urgent symptom is reported in an unsupported language; urgent guidance must take precedence over the normal unsupported-language response.
- Multiple non-urgent intents are present without a clearly stated primary request.
- An image arrives without text, or the same image would otherwise be reprocessed during a follow-up.
- A reset of static availability is requested; existing booking history must remain intact.
- A client-held session identifier is missing, guessed, replayed, or associated with another owner.
- Two appointment requests race for the same slot, or a duplicate booking confirmation is submitted.
- An appointment contact number is blank or uses an international format.
- A log or trace contains personal information, a session credential, or a private image reference.

## Requirements *(mandatory)*

### Functional Requirements

The following IDs and module names reproduce the complete functional requirement set in the latest PRD. The statements below express the user-visible or business behavior required by those source requirements.

#### Module 1: Public Website

- **FR-001 - Website Homepage**: The application MUST provide a responsive website introducing Pranidhi Veterinary Diagnostics.
- **FR-002 - Chat with Us**: The website MUST provide a clearly visible action that opens the chatbot.
- **FR-003 - Responsive Design**: The website MUST support mobile, tablet, and desktop browsers.
- **FR-004 - Clinic Information**: The website MUST display configured clinic information, including available contact details and services.

#### Module 2: Chatbot Interface

- **FR-005 - Chat Interface**: The chatbot MUST provide a WhatsApp-inspired experience with Pranidhi branding, welcome message, message bubbles, input and send controls, image attachment, conversation history, loading indicators, and error messages.
- **FR-006 - Direct Chat Access**: Owners MUST be able to start chatting without mandatory language selection.
- **FR-007 - Welcome Message**: The chatbot MUST display the configured default welcome message and allow that message to be configured.
- **FR-008 - Session Management**: The chat MUST generate or retrieve a non-identifying session identifier that is difficult to guess, keep it out of URLs and logs, and send it with subsequent messages; the application MUST bind it to its owner and verify that association on every request.
- **FR-009 - Conversation Persistence**: Conversation messages MUST be retained for later retrieval.
- **FR-010 - Conversation Continuity**: A returning owner using an existing session MUST resume the associated conversation context.

#### Module 3: Multilingual Communication

- **FR-011 - Supported Languages**: The assistant MUST support English, Hindi, Telugu, and Bengali and MAY offer an optional language selector.
- **FR-012 - Automatic Language Detection**: The initial interface MUST use a supported browser/device language or English fallback; the assistant MUST identify the language used in each incoming owner message.
- **FR-013 - Language Continuity**: The assistant MUST respond in the detected or manually selected language.
- **FR-014 - Translation Guidance**: Translation MUST preserve veterinary terminology and the meaning and urgency of safety instructions.
- **FR-015 - Unsupported Languages**: The application MUST return an appropriate configured message when the language is unsupported.

#### Module 4: Conversation Orchestration

- **FR-016 - Workflow Invocation**: Incoming user messages MUST be processed by the approved conversation workflow.
- **FR-017 - Language and Intent Identification**: The assistant MUST identify the incoming request's language and intent.
- **FR-018 - Intent Routing**: Requests MUST route to Urgent Symptoms, Image Analysis, Pet Health, Product Query, Diagnostic Query, or Appointment.
- **FR-019 - Safety Logic**: Deterministic safety conditions and applicable urgent-handling rules MUST be enforced independently of model classification.
- **FR-020 - Conditional Routing**: The workflow MUST conditionally route each request to the relevant one of the six branches.
- **FR-021 - State Management**: Workflow state MUST retain conversation context, intent, retrieved information, image references, follow-up responses, and generated responses needed to complete the request.
- **FR-022 - Response Persistence**: Relevant user messages, questions, assistant responses, and response data MUST be persisted after workflow completion.

#### Module 5: Urgent Symptoms

- **FR-023 - Urgent-Symptom Routing**: Requests classified as urgent MUST route to the Urgent Symptoms branch, with deterministic indicators taking precedence.
- **FR-024 - Predefined Urgent-Care Guidance**: Applicable urgent requests MUST receive configured urgent-care guidance.
- **FR-025 - Emergency Safety**: Urgent cases MUST receive urgent guidance before ordinary follow-up questions.
- **FR-026 - Urgent Language Support**: Urgent-care guidance MUST be available in supported languages using approved templates.
- **FR-027 - Clinical Approval**: A designated veterinary doctor from Pranidhi MUST approve clinical knowledge and urgent-care guidance before production use. Development and testing MAY proceed with synthetic test data; the designated approver and evidence of approval remain pending clinic confirmation.

#### Module 6: Pet Health Workflow

- **FR-028 - Health Category Identification**: The assistant MUST identify Skin and Fur, Digestive and Appetite, Limping and Mobility, Behavioural Changes, or General Check-up and Visible Concerns.
- **FR-029 - Topic Retrieval**: The corresponding topic guidance MUST be retrieved for the identified health category.
- **FR-030 - Missing Information Identification**: Missing information MUST be identified from the conversation and category-specific guidance.
- **FR-031 - Follow-up Question Generation**: Relevant clinical follow-up questions MUST be generated when additional information is required.
- **FR-032 - Question Limit**: No more than two clinical follow-up questions MUST be asked per enquiry; the authoritative application logic MUST persist the counter. Repeated messages, another image, or elapsed time alone MUST NOT reset it. The same concern resumed within 24 hours MUST resume its existing enquiry state. Reset is permitted only after the owner explicitly confirms a new problem or another pet.
- **FR-033 - Follow-up Loop**: After an answer, the workflow MUST update state, persist the conversation, reassess available information, and decide whether another allowed question is required.
- **FR-034 - Veterinary Knowledge Retrieval**: Relevant veterinary knowledge MUST be retrieved once sufficient information is available for an assessment.
- **FR-035 - Preliminary Assessment**: The assessment MUST use the original query, conversation history, collected pet information, follow-up answers, relevant validated image observations, and retrieved knowledge when available.
- **FR-036 - Preliminary Assessment Format**: Where appropriate, the assessment MAY include understanding, observations, possible explanations, uncertainty, warning signs, next steps, relevant tests, and additional help.
- **FR-037 - Medical Boundaries**: The assistant MUST NOT claim a confirmed diagnosis, prescribe or dose medicine, recommend changing medication, promise an outcome, or present uncertain information as fact.

#### Module 7: Image Upload and Analysis

- **FR-038 - Image Upload**: Owners MUST be able to upload photographs during a conversation.
- **FR-039 - Supported Image Formats**: The application MUST support JPEG/JPG, PNG, and WEBP.
- **FR-040 - Image Validation**: The backend MUST validate uploaded image file type, size, and successful upload. The proposed maximum is 5 MB per image; this limit remains pending stakeholder approval.
- **FR-041 - Private Image Storage**: Original images MUST be stored in a private location and MUST NOT be publicly accessible.
- **FR-042 - Image Metadata**: Image metadata and the associated private object reference MUST be retained with the relevant session.
- **FR-043 - Workflow Image Reference**: The image reference MUST be available in workflow state before image processing begins.
- **FR-044 - Image Analysis Workflow**: Requests requiring visual analysis MUST execute the dedicated Image Analysis Workflow.
- **FR-045 - Image Retrieval**: The original image MUST be retrieved using its stored private reference.
- **FR-046 - Contextual Visual Analysis**: Visual analysis MUST use the retrieved image and relevant conversation context.
- **FR-047 - Visual Observations**: The assistant MUST describe visible observations without claiming a confirmed diagnosis.
- **FR-048 - Image Relevance Validation**: Image suitability MUST be checked for pet presence, relevance to the concern, quality, and meaningful analyzability.
- **FR-049 - Image Validation Outcomes**: Relevant pet images continue; non-pet, unrelated, poor-quality, and uncertain images receive the corresponding request for a pet image, explanation, re-upload, or clarification.
- **FR-050 - Structured Image Analysis Response**: The analysis result MUST include image type, pet-detected status, relevance status, quality status, observations where applicable, limitations, and recommended next action; the application MUST validate it before use.
- **FR-051 - Image Rejection Handling**: Unsuitable images MUST NOT contribute unsupported observations to the Pet Health Workflow; the owner MUST receive an appropriate clarification or re-upload message.
- **FR-052 - Image Analysis and Workflow Integration**: Validated observations MUST return to the main conditional-routing logic with the original query and conversation context and be used by the relevant workflow.

#### Module 8: Product Queries

- **FR-053 - Product Information Retrieval**: Product requests MUST use matching configured product information.
- **FR-054 - Product Response Generation**: The response MUST be based on the retrieved product information and the owner's query.
- **FR-055 - Product Information Accuracy**: The assistant MUST NOT invent product details, availability, prices, or unsupported medical claims.

#### Module 9: Diagnostic Queries

- **FR-056 - Diagnostic Information Retrieval**: Diagnostic requests MUST use matching configured diagnostic-service information.
- **FR-057 - Diagnostic Response Generation**: The response MUST be based on retrieved diagnostic information and the owner's query.
- **FR-058 - Diagnostic Guidance**: The assistant MAY explain up to two relevant tests and their general purpose when appropriate; a veterinarian determines whether a test is suitable.
- **FR-059 - Medical Disclaimer**: The assistant MUST state that a veterinarian determines whether a test is necessary and MUST NOT invent prices, turnaround times, or availability.

#### Module 10: Appointment Booking

- **FR-060 - Appointment Request**: Owners MUST be able to request an appointment through the chatbot.
- **FR-061 - Static Calendar Retrieval**: Appointment information MUST come from the configured static calendar, which uses Asia/Kolkata time and 30-minute appointment slots; configured times MUST NOT be presented as verified clinic operating hours or staff availability.
- **FR-062 - Display Available Slots**: The application MUST display configured dates and available time slots.
- **FR-063 - Slot Selection**: Owners MUST be able to select a preferred configured slot.
- **FR-064 - Slot Validation**: The backend MUST validate the selected date and slot against the configured calendar at booking time, in Asia/Kolkata time. The proposed policy excludes past dates and elapsed slots and remains pending stakeholder approval.
- **FR-065 - Unavailable Slot Handling**: An unavailable selection MUST produce an appropriate message and allow another selection.
- **FR-066 - Owner Details**: Booking MUST collect owner name and contact number; pet name and species; pet age where available; appointment reason; and selected date and time. Contact number is required, accepts international formatting, and MUST NOT be restricted to an assumed country code.
- **FR-067 - Owner Confirmation**: The application MUST show the selected booking details and obtain explicit owner confirmation before creating the booking. Repeated confirmation submissions MUST NOT create duplicate bookings.
- **FR-068 - Booking Persistence**: After confirmation, the booking MUST be retained and associated with the owner and conversation.
- **FR-069 - Booking Confirmation**: Only after successful booking creation, the chatbot MUST display the appointment ID, owner name, pet name, date, time, and configured clinic information from the actual booking record.
- **FR-070 - POC Calendar Behaviour**: Availability MUST remain based on a static Markdown calendar, without live scheduling integration; the application MUST support restoring the configured availability without silently deleting booking history. The existing calendar timezone is Asia/Kolkata. Excluding past dates and elapsed slots is a proposed policy pending stakeholder approval.

### Knowledge-Base Requirements

- **KB-001**: Retrieve relevant Markdown documents based on the current request and workflow.
- **KB-002**: Do not retrieve the entire knowledge base for every request.
- **KB-003**: Pet-health requests use the corresponding topic document.
- **KB-004**: Product requests use the product catalogue.
- **KB-005**: Diagnostic requests use the diagnostic-services catalogue.
- **KB-006**: Appointment requests use the appointment-calendar document.
- **KB-007**: Apply relevant workflow guidance throughout conversation processing.
- **KB-008**: When information is unavailable, state that it cannot be confirmed rather than inventing an answer.
- **KB-009**: Knowledge documents remain maintainable without modifying core conversation logic.
- **Clinical content condition**: Content pending clinical review MUST NOT be represented as clinic-approved veterinary guidance.

The repository knowledge-base structure is authoritative for topic, catalogue, and workflow content. Do not copy unavailable product prices, stock, clinic hours, test availability, or sample requirements into the specification as facts.

### Non-Functional Requirements

- **NFR-001 - Responsiveness**: Website and chatbot MUST support mobile, tablet, and desktop devices.
- **NFR-002 - Performance Feedback**: Owners MUST receive appropriate loading feedback during AI processing, knowledge retrieval, image uploads, and booking. Proposed POC targets are text-response p95 within 10 seconds and image-analysis p95 within 20 seconds; these targets require stakeholder acceptance and documented test conditions before becoming release gates.
- **NFR-003 - Security**: Keep credentials out of the public interface; use HTTPS in deployed environments; restrict private image access; validate messages and uploads; prevent unauthorized access to sessions, conversations, and bookings.
- **NFR-004 - Data Privacy**: Collect only necessary owner and pet information and protect conversation history, photographs, and booking records. The proposed POC retention is 30 days for conversations and uploaded images, with coordinated deletion of records, references, and image objects; the retention start point and deletion schedule require stakeholder approval. Appointment-record retention is separate and MUST NOT be inferred from this proposal.
- **NFR-005 - Reliability**: Handle failures in AI processing, persistence, private image storage, knowledge retrieval, workflow execution, and appointment validation; never report an operation as successful without confirmation.
- **NFR-006 - Maintainability**: Knowledge files, clinic information, product and diagnostic content, appointment availability, and prompts MUST be independently maintainable.
- **NFR-007 - Monitoring and Observability**: Provide structured logs and workflow traces for workflow execution, model calls, tool execution, retrieval results, latency, errors, and token usage. Logs and traces MUST exclude raw owner messages, names, phone numbers, session credentials, image content, and private image references; use an allowlist of non-identifying event metadata and redact before export.
- **NFR-008 - Accessibility**: Use readable typography, sufficient contrast, accessible controls, and appropriately sized mobile interaction targets.

### Business Rules

- **BR-001 - Routing**: The main conversation flow has exactly six request branches: Urgent Symptoms, Image Analysis, Pet Health, Product Query, Diagnostic Query, and Appointment. Deterministic urgent handling takes priority; image analysis is a single preprocessing branch when needed, then returns to routing with the original intent. Otherwise honor the owner's explicit primary request; when non-urgent intent is still ambiguous, ask which request to handle first.
- **BR-002 - Safety precedence**: Deterministic urgent and safety rules override model classification and apply to follow-up messages.
- **BR-003 - Urgent handling**: Return configured urgent guidance before ordinary follow-up questions; do not imply escalation, staff notification, or veterinary review unless confirmed by an in-scope service.
- **BR-004 - Clinical limits**: Provide preliminary information only. Do not diagnose, prescribe, dose, change medication, or promise treatment outcomes.
- **BR-005 - Question cap**: At most two clinical follow-up questions per enquiry. Persist the count; do not reset it through repeated messages, image uploads, or elapsed time alone. Resume the same concern within 24 hours. Reset only after explicit owner confirmation of a new problem or another pet.
- **BR-006 - Image privacy and validation**: Accept only JPEG/JPG, PNG, and WEBP; validate size and upload success; the proposed maximum is 5 MB per image pending stakeholder approval; keep originals private; only use validated analysis results.
- **BR-007 - Image routing**: Validated observations return to main conditional routing with the original query and context; unsuitable observations do not enter the Pet Health Workflow.
- **BR-008 - Knowledge accuracy**: Use relevant configured content, preserve uncertainty, and never invent catalogue, clinic, product, or appointment facts. Provide product information only when requested; do not assume dog/cat guidance applies to another species when species-specific content is unavailable.
- **BR-009 - Diagnostic appropriateness**: A veterinarian determines whether a diagnostic test is appropriate for an animal.
- **BR-010 - Appointment availability**: The configured static calendar is the only MVP availability source; do not invent, dynamically generate, or imply live clinic scheduling or verified clinic operating hours. Use Asia/Kolkata time and 30-minute slots. Excluding past dates and elapsed slots is proposed and pending stakeholder approval.
- **BR-011 - Booking confirmation**: Require explicit owner confirmation before creating a booking; enforce the approved slot capacity atomically; make repeated submissions with the same idempotency key return the existing booking rather than create a duplicate; display success only after persistence succeeds. Capacity one is the proposal based on the calendar's binary availability status and remains subject to OD-003 approval; do not assume a one-booking limit if a different capacity is approved.
- **BR-012 - Data integrity**: An availability reset restores configured slots but does not silently delete existing booking records.
- **BR-013 - Language continuity**: Maintain the detected or selected supported language and preserve the meaning and urgency of safety guidance.
- **BR-014 - Image-only requests**: Analyze an image-only request once; if valid, ask what help the owner needs. A clinical-context question counts toward the question limit. Do not reanalyze the same image during routing or follow-up unless it is explicitly resubmitted.
- **BR-015 - Contact number**: Require a non-empty contact number and accept international formatting without assuming an Indian-only number. Preserve the supplied value; normalize only when unambiguous.
- **BR-016 - Trace privacy**: Send only allowlisted, non-identifying workflow metadata to logs and traces; use synthetic content for debugging and redact sensitive fields before trace export.

### Key Entities *(include if feature involves data)*

- **Pet Owner**: Owner name and contact details required for an appointment, with only other information needed for the conversation.
- **Pet**: Pet name, species, and available breed, age, and other relevant details.
- **Session**: Opaque session identifier, owner association, session status, and creation/last-activity timestamps used to continue an authorized conversation.
- **Conversation and Enquiry**: User messages, assistant responses, questions, timestamps, context, detected language, intent, and per-enquiry question count and reset state.
- **Image Metadata**: Image reference, private storage object key, file type, size, and associated session; validated observations and limitations are retained as workflow context.
- **Appointment**: Appointment identifier, owner and pet details, selected configured slot, associated conversation, booking status, and creation time. Slot reservations must not exceed the approved configured capacity; one booking per slot applies only if OD-003 approves capacity one.
- **Knowledge Document**: Maintained Markdown content for a topic, catalogue, or workflow; not a duplicate operational data record.

### User Journeys and Workflow Behaviour

The four journeys above map to the finalized Section 7 diagrams. The workflow contracts are:

| Workflow | Required behavior | Main outcomes |
| --- | --- | --- |
| 7.1 Initial User Interaction | Open chat; retrieve/create an opaque session identifier; verify session ownership; retain conversation context; validate and privately store an optional image before workflow invocation. | An authorized text or image request enters the main workflow. |
| 7.2 Main LangGraph Workflow | Identify language and intent; apply urgent-symptom checks before unsupported-language handling; apply deterministic safety logic; choose one of six branches; persist messages and return the response. | An urgent response, image observations, health response, catalogue response, or appointment result. |
| 7.3 Pet Health Workflow | Identify one of five health categories; retrieve topic guidance; identify missing information; enforce the two-question limit; retrieve relevant knowledge and produce a preliminary assessment. | A bounded follow-up question or safe preliminary information and next steps. |
| 7.4 Image Analysis Workflow | Retrieve private original; assess pet presence, relevance, quality, and usefulness; validate a structured result; pass valid observations back to main routing with original context; process each image once per request. | A clarification/re-upload response or validated observations consumed by the relevant branch; an image-only request asks for the owner's concern without looping. |

### Requirement Traceability

The source PRD IDs below are contiguous and verified. Each listed range maps to the described module; no source requirement is omitted.

| Source requirements | Module or behavior | Acceptance coverage |
| --- | --- |
| FR-001 through FR-004 | Module 1: Public Website | Story 1, scenarios 1, 4, and 6 |
| FR-005 through FR-010 | Module 2: Chatbot Interface and sessions | Story 1, scenarios 1-6 |
| FR-011 through FR-015 | Module 3: Multilingual Communication | Story 5, scenarios 1-5 |
| FR-016 through FR-022 | Module 4: Conversation Orchestration | Workflows 7.1 and 7.2; six-branch criteria in SC-002 |
| FR-023 through FR-027 | Module 5: Urgent Symptoms | Story 3, scenarios 1-7 |
| FR-028 through FR-037 | Module 6: Pet Health Workflow | Story 2, scenarios 1-6 |
| FR-038 through FR-052 | Module 7: Image Upload and Analysis | Story 4, scenarios 1-7 |
| FR-053 through FR-055 | Module 8: Product Queries | Story 6, scenarios 1 and 3 |
| FR-056 through FR-059 | Module 9: Diagnostic Queries | Story 6, scenarios 2 and 3 |
| FR-060 through FR-070 | Module 10: Appointment Booking, including confirmation and static-calendar behavior | Story 7, scenarios 1-8 |
| KB-001 through KB-009 | Targeted retrieval, workflow guidance, accuracy, and maintainability | Stories 2 and 6; workflow 7.3 |
| NFR-001 through NFR-008 | Responsiveness, performance feedback, security, privacy, reliability, maintainability, observability, and accessibility | Stories 1 and 4; SC-008 and SC-009 |

### MVP Scope Restrictions

The MVP includes the public website and pet-owner chat, supported-language conversations, preliminary health assistance, basic urgent-symptom guidance, image upload and preliminary visual observations, product and diagnostic information, static-calendar appointment booking, and session/conversation/image/booking persistence.

The MVP excludes WhatsApp channel integration, clinic staff dashboard or inbox, human takeover, staff assignment, staff notifications, dedicated emergency classification or escalation, staff response tracking, live or external calendar integration, payments, online product ordering, prescription management, treatment recommendations, multi-clinic support, and other integrations not stated in PRD V2.0. Basic urgent routing and configured guidance remain in scope; staff escalation does not.

### Unresolved Clarification Items

Open approval items are tracked in [open-decisions.md](open-decisions.md). The user-proposed values are included as conditional acceptance targets, not signed-off policy. The remaining items are: image-size limit approval; designated clinical approver and evidence of sign-off; calendar owner, past-slot filtering, and single-slot capacity; retention start point and separate appointment-record retention; and POC performance workload/test conditions.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: All 87 source requirement IDs are preserved: 70 functional, 9 knowledge-base, and 8 non-functional requirements; all 70 functional IDs have a corresponding test or traceable acceptance scenario with no gaps.
- **SC-002**: In the release acceptance set, 100% of cases in each of the six routing branches reach the expected branch.
- **SC-003**: In 100% of urgent-indicator acceptance cases, including follow-up messages, configured urgent guidance is returned before an ordinary clinical question.
- **SC-004**: In 100% of test enquiries, the assistant asks no more than two clinical follow-up questions, including after repeated owner messages and image uploads.
- **SC-005**: 100% of accepted image-analysis cases use a supported, validated image and return structured observations with limitations; 100% of rejected cases pass no unsupported observations into the Pet Health Workflow.
- **SC-006**: In 100% of appointment test cases, unconfigured or unavailable slots are rejected, explicit owner confirmation is required, and a success message appears only after a persisted booking is confirmed.
- **SC-007**: All four supported languages pass acceptance cases for language continuity, and urgent guidance preserves its intended urgency in each supported language.
- **SC-008**: Every release acceptance scenario for session continuity, catalogue accuracy, image privacy, persistence failures, accessibility, and responsive layouts passes before release.
- **SC-009**: For every operation simulated to fail in the acceptance suite, the owner receives an appropriate failure response and no success claim is made.
- **SC-010 (proposed)**: Once approved and measured under documented POC conditions, p95 text response time is at most 10 seconds and p95 image-analysis response time is at most 20 seconds; loading feedback is shown while work is in progress.
- **SC-011 (proposed)**: Once approved, images larger than 5 MB are rejected, and accepted uploads are within the configured maximum.
- **SC-012 (proposed)**: Once the retention policy and start point are approved, conversations and uploaded images are deleted after 30 days with matching references and objects removed; appointment records are retained only under their separately approved policy.
- **SC-013 (proposed)**: Once approved, no appointment offered or booked is in the past in Asia/Kolkata time, concurrent bookings never exceed the approved capacity for a configured slot, and repeated submissions with the same idempotency key do not create duplicate bookings. A one-booking-per-slot limit applies only if OD-003 approves capacity one.
- **SC-014**: No trace or log in the release acceptance set contains raw owner message text, names, phone numbers, session credentials, image content, or private image references.

## Assumptions

- PRD V2.0 is the primary source for product requirements and scope; the older PRD does not override it.
- The project constitution governs safety, privacy, architecture boundaries, approved technologies, and governance constraints.
- Existing Markdown topic, catalogue, and workflow documents are the configured knowledge sources. Their structure remains intact.
- Configured clinic, product, diagnostic, and calendar information may be displayed only when available and approved for customer-facing use.
- Clinical content that is pending review is not treated as clinic-approved advice.
- Pet owners are the only end users in the MVP. An application maintainer updates knowledge and clinic configuration through the existing repository/configuration; no administration interface is in scope.
- User-proposed numerical performance targets, image size limit, 30-day retention, and calendar filtering are not approved until recorded in [open-decisions.md](open-decisions.md).
- The session identifier is a non-secret, non-identifying resource reference and is not sufficient to authorize access. The proposed separate server-issued HttpOnly cookie credential is bound to the owner and checked on every request; its cookie/CORS/CSRF design remains pending security review. The POC does not add account registration or store authorization credentials in Web Storage.
- Test conditions for p95 targets will be documented before measurement; this specification does not invent a concurrency profile, device matrix, or network profile.
- The MVP serves one clinic. No user-volume, throughput, or availability target is specified beyond the proposed POC response-time targets; none is inferred.
