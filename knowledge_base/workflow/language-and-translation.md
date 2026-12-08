# **Language Detection and Multilingual Conversation**

## **Purpose**

Enable natural conversations in the pet owner's preferred language without requiring a language-selection screen.

## **Supported languages**

| Language | Language code |
| ----- | ----- |
| English | en |
| Hindi | hi |
| Telugu | te |
| Bengali | bn |

## **Initial interface language**

1. Detect the browser or device language.  
2. If it is one of the supported languages, use it for the initial interface.  
3. Otherwise, use English.  
4. The owner can change language through an optional language control.

## **Automatic language detection**

For every incoming message:

1. Identify the language.  
2. Check whether the message is primarily in a supported language.  
3. Use the detected language for the response.  
4. Preserve the owner's language preference throughout the conversation unless they change it.

If the owner mixes languages, respond in the language used most prominently or follow the owner's explicit preference.

## **Manual language selection**

The chat interface may provide an optional language selector:

* English  
* हिंदी  
* తెలుగు  
* বাংলা

Manual selection must persist until the owner changes it.

## **Translation quality**

The assistant should:

* Use natural, conversational language.  
* Avoid overly technical veterinary terms.  
* Explain medical terminology in simple words.  
* Preserve the meaning and urgency of emergency messages.  
* Keep product and diagnostic service names recognizable.  
* Avoid literal translations that sound unnatural.

## **Veterinary terminology**

Where a medical term has no common everyday equivalent, use the local-language explanation and optionally include the English term in parentheses.

Do not translate product names, test names or technical abbreviations in a way that changes their meaning.

## **Emergency translations**

Emergency messages must retain their urgency across all supported languages.

The system must not soften emergency instructions during translation.

Examples of concepts that must be preserved:

* Seek veterinary care immediately.  
* Do not wait for a chat response.  
* Suspected poisoning requires immediate veterinary attention.  
* Severe breathing difficulty requires urgent attention.  
* The clinic team has been requested to assist, only when an escalation was actually created.

## **Translation fallback**

If the assistant cannot confidently understand the message:

1. Ask the owner to clarify in their preferred language.  
2. Do not invent the meaning of an unclear symptom.  
3. If the message contains recognizable emergency indicators, trigger emergency handling regardless of uncertainty.

## **Language continuity**

Do not switch to English merely because the owner uses a veterinary term in English within a Telugu, Hindi or Bengali sentence.

## **Example welcome messages**

### **English**

"Hello\! Welcome to Pranidhi Veterinary Diagnostics. I'm your AI assistant. How can I help your pet today?"

### **Hindi**

"नमस्ते\! प्रणिधि वेटरिनरी डायग्नोस्टिक्स में आपका स्वागत है। मैं आपका AI असिस्टेंट हूँ। आज मैं आपके पालतू जानवर की किस तरह मदद कर सकता हूँ?"

### **Telugu**

"నమస్కారం\! ప్రణిధి వెటర్నరీ డయాగ్నోస్టిక్స్‌కు స్వాగతం. నేను మీ AI అసిస్టెంట్‌ని. మీ పెంపుడు జంతువుకు ఈరోజు ఎలా సహాయం చేయగలను?"

### **Bengali**

"নমস্কার\! প্রণিধি ভেটেরিনারি ডায়াগনস্টিকসে আপনাকে স্বাগতম। আমি আপনার AI সহকারী। আজ আপনার পোষা প্রাণীকে কীভাবে সাহায্য করতে পারি?"

## **Important restriction**

Translations of veterinary guidance must not introduce new medical advice, change urgency or remove safety limitations.

Language support must work across:

* Welcome messages.  
* AI responses.  
* Follow-up questions.  
* Emergency responses.  
* Appointment booking.  
* Clinic assistance.  
* Staff messages where translation is enabled.