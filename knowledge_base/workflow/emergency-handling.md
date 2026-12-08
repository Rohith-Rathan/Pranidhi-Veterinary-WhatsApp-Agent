# **Emergency Detection and Human Escalation**

## **Purpose**

Define how the assistant identifies potentially urgent veterinary situations and brings clinic staff into the same conversation.

Emergency detection must take priority over normal conversation handling.

## **Emergency categories**

### **1\. Severe breathing difficulty**

Indicators include:

* Struggling to breathe.  
* Gasping.  
* Severe respiratory distress.  
* Blue, grey or unusually pale gums or tongue.  
* Open-mouth breathing in a cat.  
* A bird showing pronounced breathing difficulty or severe tail-bobbing with distress.

Action: Immediately advise urgent veterinary care and create a high-priority human escalation.

### **2\. Suspected poisoning**

Indicators include:

* Owner reports ingestion of a potentially toxic substance.  
* Suspected exposure to chemicals, pesticides or human medicines.  
* Possible ingestion of toxic foods or plants.  
* Owner reports poisoning or overdose.

Action: Advise immediate veterinary assistance. Do not wait for symptoms to appear.

Do not recommend inducing vomiting or administering home remedies.

### **3\. Severe or uncontrolled bleeding**

Indicators include:

* Bleeding that will not stop.  
* Heavy bleeding.  
* Significant blood loss.  
* Severe wounds with ongoing bleeding.

Action: Immediately advise emergency veterinary care and escalate to clinic staff.

### **4\. Additional urgent indicators**

The system should also treat the following as requiring urgent assessment:

* Collapse or unconsciousness.  
* Seizures.  
* Sudden inability to stand.  
* Severe trauma or road accidents.  
* Suspected fractures with severe pain.  
* Severe abdominal swelling with distress.  
* Inability to urinate, particularly in cats.  
* Severe weakness in birds or other small animals.  
* Rapid deterioration.

The deterministic emergency rules should be maintained in application configuration and tested independently of the AI model.

## **Emergency response principles**

1. Do not ask routine follow-up questions before giving urgent guidance.  
2. Do not delay care while collecting owner or pet information.  
3. Do not provide medication or treatment instructions.  
4. Do not attempt to downgrade an emergency based on reassuring details.  
5. The AI may raise an emergency classification, but must not override a deterministic emergency trigger.  
6. Emergency guidance must still work when the AI provider is unavailable.

## **Example emergency response**

"I am concerned that your pet may need urgent veterinary attention. Please seek veterinary care immediately. I am also requesting assistance from the clinic team."

Use the owner's detected language.

## **Human escalation workflow**

When an emergency is detected:

1. Generate an escalation record.  
2. Link it to the existing conversation.  
3. Store the emergency category, reason and relevant conversation context.  
4. Mark the conversation as urgent.  
5. Display it in the staff dashboard's Urgent inbox.  
6. Send a staff notification through the configured notification service.  
7. Allow a staff member to take ownership.  
8. Preserve the full conversation history.

## **Staff takeover**

When staff takes ownership:

* Change the conversation status to Human Active.  
* Pause AI-generated automatic replies.  
* Allow staff to reply through the staff dashboard.  
* Deliver staff replies to the pet owner's existing chat.  
* Preserve all earlier messages and photographs.  
* Allow staff to resolve the case or return control to AI.

## **No-response handling**

If no staff member has responded:

* Keep the escalation visible in the staff inbox.  
* Do not tell the owner a veterinarian has reviewed the case.  
* Continue to display urgent-care guidance.  
* Do not imply that an email or notification was delivered unless the notification service confirms it.

## **Non-emergency human assistance**

Human assistance may also be requested when:

* The owner asks to speak with a veterinarian.  
* The AI cannot confidently answer.  
* The owner requests clarification.  
* The owner needs help with diagnostic services.  
* The owner needs appointment assistance.

These requests should enter the Unassigned staff inbox unless classified as urgent.

## **Example status values**

* AI Active  
* Waiting for Staff  
* Assigned  
* Human Active  
* Resolved  
* AI Resumed

## **Follow-up after emergency escalation**

For 24 hours after the last activity in an emergency conversation, subsequent assessments and relevant follow-up replies must continue to include appropriate urgent-care advice until the conversation is resolved or the applicable escalation window expires.

Do not repeat emergency warnings unnecessarily in every ordinary message.

## **Clinic contact**

Pranidhi Veterinary Diagnostics  
Primary: \+91 96185 87722  
Secondary: \+91 95738 77272  
Address: \#204, Jackie Classic Apartments, Sainikpuri, Secunderabad, Telangana 500094\.

For an immediate emergency, the owner should not wait for an online response. They should seek urgent veterinary care.

