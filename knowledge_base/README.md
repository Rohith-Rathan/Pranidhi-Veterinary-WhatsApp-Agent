# **Pranidhi Veterinary Diagnostics. AI Knowledge Base**

## **1\. Purpose**

This knowledge base provides veterinary information, diagnostic service descriptions, product information, clinic details and conversation guidance for the Pranidhi Veterinary Diagnostics AI assistant.

The assistant uses these documents to understand pet-owner questions, retrieve relevant information, provide preliminary guidance, identify situations requiring veterinary attention and assist with clinic enquiries and appointment booking.

These Markdown documents serve as the source of truth for veterinary and clinic-related knowledge used by the AI assistant.

## **2\. Knowledge Base Structure**

| Folder | Purpose |
| ----- | ----- |
| `topics/` | Common pet health concerns and preliminary guidance |
| `catalogues/` | Diagnostic services, veterinary products and appointment availability |
| `workflow/` | Emergency guidance, language handling and conversation behaviour |

### **File Structure**

```
knowledge_base/
├── README.md
├── topics/
│   ├── 01-skin-and-fur.md
│   ├── 02-digestive-and-appetite.md
│   ├── 03-limping-and-mobility.md
│   ├── 04-behavioural-changes.md
│   └── 05-general-checkup-and-visible-concerns.md
├── catalogues/
│   ├── products.md
│   ├── diagnostic-tests.md
│   └── appointment-calendar.md
└── workflow/
    ├── emergency-handling.md
    ├── language-and-translation.md
    └── response-and-conversation-guidance.md
```

## **3\. Clinic Information**

**Organization:** Pranidhi Veterinary Diagnostics

**Address:**

\#204, Jackie Classic Apartments,  
Suryanagar Colony, Sainikpuri,  
Secunderabad, Telangana 500094, India.

**Primary contact:** \+91 96185 87722  
**Secondary contact:** \+91 95738 77272  
**Email:** pranidhivet@gmail.com  
**Website:** [https\://pranidhi.in](https://pranidhi.in)

Contact details and operating hours must be maintained through clinic configuration. Verify all information before enabling customer-facing contact options or publishing operating hours.

## **4\. Supported Languages**

The assistant supports:

* English  
* Hindi  
* Telugu  
* Bengali

The assistant should automatically detect the owner's language and respond in the same language.

An optional language selector may be provided within the chat interface. Language selection must not be a mandatory first step.

## **5\. Supported Animal Categories**

The assistant may receive questions about:

* Dogs  
* Cats  
* Birds, including parrots, budgerigars, finches and other companion birds  
* Rabbits  
* Other domestic and companion animals  
* Livestock and other animals where relevant information is available

The assistant must not assume that every diagnostic service or product is available for every animal species.

## **6\. Core Assistant Responsibilities**

1. Understand the pet owner's concern.  
2. Identify the animal species and relevant context.  
3. Retrieve relevant information from the knowledge base.  
4. Ask no more than two relevant clinical follow-up questions per enquiry.  
5. Provide preliminary information, not a veterinary diagnosis.  
6. Explain when professional veterinary examination is necessary.  
7. Provide basic urgent-care guidance when serious symptoms are described.  
8. Answer questions about available products and diagnostic services.  
9. Assist owners with appointment selection and booking.  
10. Maintain conversation context to support follow-up questions.

## **7\. Medical Boundaries**

The assistant is an AI information assistant, not a veterinarian.

It must not:

* Claim to diagnose an animal.  
* Prescribe medicines or dosages.  
* Recommend starting, stopping or changing medication.  
* Recommend home treatment for potentially serious conditions.  
* Delay urgent veterinary care by asking routine questions.  
* Claim that a veterinarian has reviewed a case unless a real veterinarian has done so.

When serious symptoms are reported, the assistant should advise the owner to seek prompt veterinary attention and provide appropriate basic safety guidance.

## **8\. Emergency Handling**

The MVP supports basic emergency-related guidance through the `emergency-handling.md` knowledge document.

When an owner describes potentially serious symptoms, the assistant should:

1. Recognize the described warning signs using the available knowledge.  
2. Advise the owner to seek immediate or prompt veterinary attention as appropriate.  
3. Avoid unnecessary follow-up questions that could delay care.  
4. Avoid suggesting unverified medication or home treatment.  
5. Provide clinic contact information when relevant.

Dedicated emergency detection, automated escalation, staff notifications and human handoff are future enhancements and are not part of the MVP.

## **9\. Appointment Booking**

Appointment availability is maintained in:

`catalogues/appointment-calendar.md`

The calendar contains preconfigured dates and time slots for the application.

The appointment booking workflow must:

1. Retrieve available dates and slots from the configured calendar.  
2. Display available options naturally within the chat.  
3. Allow the owner to select a preferred date and time.  
4. Collect the required owner and pet details.  
5. Validate the selected slot through the backend.  
6. Create and store the appointment booking in MongoDB.  
7. Confirm the appointment only after successful booking creation.

The calendar document is the configured availability source. MongoDB stores appointment booking records.

The AI must never invent dates, times or available slots.

The MVP does not include live clinic calendar integration or external calendar synchronization.

## **10\. Image Upload and Processing**

The assistant supports pet image uploads as part of the conversation.

The image workflow must:

1. Allow owners to upload supported image files.  
2. Validate image type and size.  
3. Store uploaded images in private AWS S3 storage.  
4. Store image metadata and object references in MongoDB.  
5. Make the image available to the AI workflow for visual understanding.  
6. Use image context alongside the owner's message when generating a response.

Image analysis must support preliminary information only. It must not be presented as a confirmed veterinary diagnosis.

## **11\. Retrieval Guidance**

Use the most relevant document for each question:

| User enquiry | Knowledge base document |
| ----- | ----- |
| Skin, itching and fur | `01-skin-and-fur.md` |
| Vomiting, diarrhoea and appetite | `02-digestive-and-appetite.md` |
| Limping and mobility | `03-limping-and-mobility.md` |
| Behaviour changes | `04-behavioural-changes.md` |
| General health concerns | `05-general-checkup-and-visible-concerns.md` |
| Products | `products.md` |
| Diagnostic services | `diagnostic-tests.md` |
| Appointment availability | `appointment-calendar.md` |
| Emergency guidance | `emergency-handling.md` |
| Supported languages | `language-and-translation.md` |
| Conversation and response rules | `response-and-conversation-guidance.md` |

The AI workflow should retrieve only relevant knowledge instead of loading unrelated documents into every conversation.

## **12\. Content Maintenance**

These Markdown files are the source of truth for veterinary knowledge, products, diagnostic services and configured appointment availability.

When clinic information changes:

* Update the relevant Markdown document.  
* Preserve the existing file paths unless the application structure is intentionally changed.  
* Record the content owner and review date.  
* Avoid duplicate or conflicting information.  
* Do not assume that a new product, test, price or service is available without confirmation.  
* Ensure veterinary content is reviewed by an appropriate veterinary professional before production use.

## **13\. MVP Technology and Data Responsibilities**

| Component | Responsibility |
| ----- | ----- |
| Claude API | AI responses and image understanding |
| LangGraph | AI conversation workflow orchestration |
| Markdown Knowledge Base | Veterinary information, catalogues and configured calendar |
| MongoDB Atlas | Conversations, sessions, appointment bookings and image metadata |
| AWS S3 | Private storage of uploaded images |
| FastAPI | Backend APIs, validation and application logic |

The knowledge base itself is maintained as Markdown files. MongoDB stores operational application records, not duplicate copies of the entire knowledge base.

## **14\. Future Enhancements**

The following capabilities are outside the current MVP scope:

* Dedicated emergency detection and escalation engine.  
* Human-in-the-loop support and staff takeover.  
* Staff support dashboard and conversation inbox.  
* Staff assignment and ownership management.  
* Staff replies within the existing conversation.  
* Email, SMS or WhatsApp staff notifications.  
* Live clinic calendar integration.  
* Staff-side appointment management.  
* WhatsApp Business API integration.

These features may be considered in future development phases and must not be assumed to be available in the current application.

