import type { Lang } from "./api";

const UI = {
  assistant: { en: "AI assistant · not a veterinarian", hi: "AI असिस्टेंट · पशु चिकित्सक नहीं", te: "AI అసిస్టెంట్ · పశువైద్యుడు కాదు", bn: "AI সহকারী · পশুচিকিৎসক নন" },
  placeholder: { en: "Type a message", hi: "संदेश लिखें", te: "సందేశం టైప్ చేయండి", bn: "বার্তা লিখুন" },
  send: { en: "Send", hi: "भेजें", te: "పంపండి", bn: "পাঠান" },
  attach: { en: "Attach a pet photo", hi: "पालतू की फ़ोटो जोड़ें", te: "పెంపుడు జంతువు ఫోటో జత చేయండి", bn: "পোষা প্রাণীর ছবি যোগ করুন" },
  remove_photo: { en: "Remove photo", hi: "फ़ोटो हटाएँ", te: "ఫోటో తీసేయండి", bn: "ছবি সরান" },
  typing: { en: "typing…", hi: "लिख रहा है…", te: "టైప్ చేస్తోంది…", bn: "লিখছে…" },
  online: { en: "online", hi: "ऑनलाइन", te: "ఆన్‌లైన్", bn: "অনলাইন" },
  new_chat: { en: "New chat", hi: "नई चैट", te: "కొత్త చాట్", bn: "নতুন চ্যাট" },
  back: { en: "Back to website", hi: "वेबसाइट पर वापस", te: "వెబ్‌సైట్‌కు తిరిగి", bn: "ওয়েবসাইটে ফিরুন" },
  auto: { en: "Auto", hi: "ऑटो", te: "ఆటో", bn: "অটো" },
  language: { en: "Language", hi: "भाषा", te: "భాష", bn: "ভাষা" },
  retry: { en: "Retry", hi: "फिर कोशिश करें", te: "మళ్లీ ప్రయత్నించండి", bn: "আবার চেষ্টা করুন" },
  not_sent: { en: "Not sent", hi: "नहीं भेजा गया", te: "పంపబడలేదు", bn: "পাঠানো হয়নি" },
  network_error: {
    en: "I couldn't process your message just now. If this is urgent, please contact a veterinarian immediately.",
    hi: "मैं अभी आपका संदेश प्रोसेस नहीं कर सका। अगर मामला ज़रूरी है, तो कृपया तुरंत पशु चिकित्सक से संपर्क करें।",
    te: "ప్రస్తుతం మీ సందేశాన్ని ప్రాసెస్ చేయలేకపోయాను. ఇది అత్యవసరమైతే, దయచేసి వెంటనే పశువైద్యుడిని సంప్రదించండి.",
    bn: "এই মুহূর্তে আপনার বার্তাটি প্রসেস করতে পারিনি। জরুরি হলে অনুগ্রহ করে এখনই একজন পশুচিকিৎসকের সঙ্গে যোগাযোগ করুন।",
  },
  bad_file: {
    en: "Please choose a JPG, PNG or WEBP photo up to {mb} MB.",
    hi: "कृपया {mb} MB तक की JPG, PNG या WEBP फ़ोटो चुनें।",
    te: "దయచేసి {mb} MB లోపు JPG, PNG లేదా WEBP ఫోటో ఎంచుకోండి.",
    bn: "অনুগ্রহ করে {mb} MB পর্যন্ত JPG, PNG বা WEBP ছবি বাছুন।",
  },
  too_long: { en: "Message is too long", hi: "संदेश बहुत लंबा है", te: "సందేశం చాలా పొడవుగా ఉంది", bn: "বার্তাটি খুব লম্বা" },
  urgent: { en: "Urgent", hi: "अत्यावश्यक", te: "అత్యవసరం", bn: "জরুরি" },
  tap_call: { en: "Tap a number to call", hi: "कॉल करने के लिए नंबर पर टैप करें", te: "కాల్ చేయడానికి నంబర్‌పై నొక్కండి", bn: "ফোন করতে নম্বরে চাপুন" },
  photo: { en: "Photo", hi: "फ़ोटो", te: "ఫోటో", bn: "ছবি" },
  // Booking
  b_title: { en: "Book an appointment", hi: "अपॉइंटमेंट बुक करें", te: "అపాయింట్‌మెంట్ బుక్ చేయండి", bn: "অ্যাপয়েন্টমেন্ট বুক করুন" },
  b_owner: { en: "Your name", hi: "आपका नाम", te: "మీ పేరు", bn: "আপনার নাম" },
  b_phone: { en: "Phone number", hi: "फ़ोन नंबर", te: "ఫోన్ నంబర్", bn: "ফোন নম্বর" },
  b_pet: { en: "Pet's name", hi: "पालतू का नाम", te: "పెంపుడు జంతువు పేరు", bn: "পোষা প্রাণীর নাম" },
  b_species: { en: "Animal", hi: "जानवर", te: "జంతువు", bn: "প্রাণী" },
  b_species_other: { en: "Which animal?", hi: "कौन-सा जानवर?", te: "ఏ జంతువు?", bn: "কোন প্রাণী?" },
  b_age: { en: "Pet's age (optional)", hi: "पालतू की उम्र (वैकल्पिक)", te: "వయస్సు (ఐచ్ఛికం)", bn: "বয়স (ঐচ্ছিক)" },
  b_reason: { en: "Reason for the visit", hi: "मिलने का कारण", te: "రావడానికి కారణం", bn: "আসার কারণ" },
  b_next: { en: "See open slots", hi: "खाली स्लॉट देखें", te: "ఖాళీ స్లాట్‌లు చూడండి", bn: "খালি স্লট দেখুন" },
  b_pick_date: { en: "Pick a date", hi: "तारीख चुनें", te: "తేదీ ఎంచుకోండి", bn: "তারিখ বাছুন" },
  b_pick_time: { en: "Pick a time (30 min)", hi: "समय चुनें (30 मिनट)", te: "సమయం ఎంచుకోండి (30 నిమి)", bn: "সময় বাছুন (৩০ মিনিট)" },
  b_full: { en: "Fully booked", hi: "पूरी तरह बुक", te: "పూర్తిగా బుక్ అయింది", bn: "সব বুক হয়ে গেছে" },
  b_selected: { en: "Selected", hi: "चुना गया", te: "ఎంచుకున్నది", bn: "নির্বাচিত" },
  b_confirm: { en: "Confirm booking", hi: "बुकिंग पक्की करें", te: "బుకింగ్ నిర్ధారించండి", bn: "বুকিং নিশ্চিত করুন" },
  b_edit: { en: "Edit details", hi: "जानकारी बदलें", te: "వివరాలు మార్చండి", bn: "তথ্য বদলান" },
  b_booking: { en: "Booking…", hi: "बुक हो रहा है…", te: "బుక్ అవుతోంది…", bn: "বুক হচ্ছে…" },
  b_done: { en: "Booked", hi: "बुक हो गया", te: "బుక్ అయింది", bn: "বুক হয়েছে" },
  b_none: {
    en: "All configured slots are booked. Please contact the clinic.",
    hi: "सभी स्लॉट बुक हो चुके हैं। कृपया क्लिनिक से संपर्क करें।",
    te: "అన్ని స్లాట్‌లు బుక్ అయ్యాయి. దయచేసి క్లినిక్‌ను సంప్రదించండి.",
    bn: "সব স্লট বুক হয়ে গেছে। অনুগ্রহ করে ক্লিনিকে যোগাযোগ করুন।",
  },
  b_calendar_error: {
    en: "I'm unable to check the appointment calendar right now. Please contact the clinic for assistance.",
    hi: "अभी मैं अपॉइंटमेंट कैलेंडर नहीं देख पा रहा। कृपया सहायता के लिए क्लिनिक से संपर्क करें।",
    te: "ప్రస్తుతం అపాయింట్‌మెంట్ క్యాలెండర్ చూడలేకపోతున్నాను. సహాయం కోసం దయచేసి క్లినిక్‌ను సంప్రదించండి.",
    bn: "এই মুহূর্তে অ্যাপয়েন্টমেন্ট ক্যালেন্ডার দেখতে পারছি না। সাহায্যের জন্য ক্লিনিকে যোগাযোগ করুন।",
  },
  b_required: { en: "Required", hi: "ज़रूरी", te: "తప్పనిసరి", bn: "আবশ্যক" },
  b_bad_phone: { en: "Enter a valid 10-digit mobile number", hi: "सही 10 अंकों का मोबाइल नंबर डालें", te: "సరైన 10 అంకెల మొబైల్ నంబర్ ఇవ్వండి", bn: "সঠিক ১০ সংখ্যার মোবাইল নম্বর দিন" },
  b_bad_name: { en: "Enter at least 2 letters", hi: "कम से कम 2 अक्षर लिखें", te: "కనీసం 2 అక్షరాలు ఇవ్వండి", bn: "অন্তত ২টি অক্ষর লিখুন" },
  b_short_reason: { en: "Please describe the reason briefly", hi: "कृपया कारण संक्षेप में लिखें", te: "దయచేసి కారణాన్ని క్లుప్తంగా రాయండి", bn: "অনুগ্রহ করে কারণটি সংক্ষেপে লিখুন" },
  sp_dog: { en: "Dog", hi: "कुत्ता", te: "కుక్క", bn: "কুকুর" },
  sp_cat: { en: "Cat", hi: "बिल्ली", te: "పిల్లి", bn: "বিড়াল" },
  sp_bird: { en: "Bird", hi: "पक्षी", te: "పక్షి", bn: "পাখি" },
  sp_rabbit: { en: "Rabbit", hi: "खरगोश", te: "కుందేలు", bn: "খরগোশ" },
  sp_other: { en: "Other", hi: "अन्य", te: "ఇతర", bn: "অন্যান্য" },
} satisfies Record<string, Record<Lang, string>>;

export type UIKey = keyof typeof UI;

export function tr(key: UIKey, lang: Lang, vars: Record<string, string | number> = {}): string {
  let text: string = UI[key][lang] ?? UI[key].en;
  for (const [k, v] of Object.entries(vars)) text = text.replace(`{${k}}`, String(v));
  return text;
}

export function browserLang(): Lang {
  const code = (navigator.language || "en").slice(0, 2).toLowerCase();
  return (["en", "hi", "te", "bn"].includes(code) ? code : "en") as Lang;
}
