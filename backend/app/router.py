"""Deterministic intent routing and pet-detail extraction (workflow v2, "What is
the owner asking about?"). Routes: booking, product, diagnostic, health
(with a topic), greeting, unknown."""
from __future__ import annotations

import re
from dataclasses import dataclass, field


def _kw(*words: str) -> list[re.Pattern]:
    out = []
    for w in words:
        if re.match(r"^[\x00-\x7f]+$", w):
            out.append(re.compile(rf"\b{w}", re.I))
        else:  # native scripts: plain substring
            out.append(re.compile(re.escape(w)))
    return out


BOOKING = _kw(
    "book", "appointment", "schedule a", "consultation slot", "slot", "reserve",
    "अपॉइंटमेंट", "अपोइंटमेंट", "बुक कर", "बुकिंग", "मिलने का समय",
    "అపాయింట్‌మెంట్", "అపాయింట్మెంట్", "అపాయింట్", "బుక్",
    "অ্যাপয়েন্টমেন্ট", "অ্যাপয়েন্টমেন্ট", "বুক কর", "বুকিং",
)

DIAGNOSTIC_TESTS = {
    "dna_sexing": _kw("dna sex", "dna test", "sexing", "male or female", "gender test", "डीएनए", "డీఎన్ఏ", "ডিএনএ"),
    "pbfd": _kw("pbfd", "beak and feather", "psittacine"),
    "parasitology": _kw("parasitolog", "worm test", "stool test", "faecal test", "fecal test"),
    "bacteriology": _kw("bacteriolog", "culture test", "bacterial test"),
    "avian_biochemistry": _kw("avian biochem", "bird blood test", "bird biochem"),
    "biochemistry": _kw("biochem", "blood test", "blood work", "bloodwork", "ब्लड टेस्ट", "రక్త పరీక్ష", "রক্ত পরীক্ষা"),
    "pcr": _kw("pcr"),
}
DIAGNOSTIC_GENERIC = _kw(
    "diagnostic", "lab test", "laboratory", r"tests?\b", "टेस्ट", "जांच", "जाँच", "పరీక్ష", "టెస్ట్", "পরীক্ষা", "টেস্ট",
)

PRODUCTS = {
    "bird_rings": _kw(r"rings?\b", "leg band", "bands", "छल्ल", "रिंग", "రింగ్", "রিং"),
    "harness": _kw("harness", "हार्नेस", "హార్నెస్", "হারনেস"),
    "incubator": _kw("incubator", "इनक्यूबेटर", "ఇంక్యుబేటర్", "ইনকিউবেটর"),
    "brooder": _kw("brooder", "ब्रूडर", "బ్రూడర్", "ব্রুডার"),
    "egg_monitor": _kw("heartbeat monitor", "egg monitor", "egg heartbeat", "candl"),
    "toys": _kw(r"toys?\b", "खिलौन", "బొమ్మ", "খেলনা"),
    "seed_mix": _kw("seed", "bird food", "दाना", "बीज", "గింజ", "విత్తన", "বীজ", "দানা"),
}
PRODUCT_GENERIC = _kw("product", "products", "buy", "sell", "stock", "उत्पाद", "प्रोडक्ट", "ఉత్పత్తు", "ప్రొడక్ట్", "পণ্য", "প্রোডাক্ট")

TOPICS = {
    "skin": _kw(
        "itch", "scratch", "hair loss", "losing hair", r"fur\b", "skin", "rash", "red patch", "flea", r"ticks?\b", "mange",
        "feather", "plucking", "bald", r"ears?\b", "dandruff", "wound", "sore",
        "खुजली", "बाल झड़", "त्वचा", "चमड़ी", "पंख", "कान", "దురద", "జుట్టు రాల", "చర్మం", "ఈకలు", "చెవి",
        "চুলকানি", "লোম পড়", "চামড়া", "ত্বক", "পালক", "কান",
    ),
    "digestive": _kw(
        "vomit", "throwing up", "threw up", "diarrh", "loose motion", "loose stool", "not eating", "stopped eating",
        "won't eat", "appetite", "constipat", "stool", "poop", "drinking a lot", "stomach",
        "उल्टी", "दस्त", "खाना नहीं", "भूख", "पेट", "వాంతి", "విరేచన", "తినడం లేదు", "ఆకలి", "కడుపు",
        "বমি", "ডায়রিয়া", "পাতলা পায়খানা", "খাচ্ছে না", "খিদে", "পেট",
    ),
    "mobility": _kw(
        "limp", "lame", r"legs?\b", r"paws?\b", "joint", "stiff", "mobility", "walking", "jump",
        "लंगड़", "पैर", "जोड़", "కుంటు", "కాలు", "కీళ్ల", "খোঁড়া", "পা ", "জয়েন্ট",
    ),
    "behaviour": _kw(
        "behavio", "aggressive", "biting", "anxious", "anxiety", "scared", "hiding", "restless", "barking", "howling",
        "lethargic", "sleeping a lot", "not playing", "depressed", "mood",
        "व्यवहार", "गुस्सा", "डर", "सुस्त", "ప్రవర్తన", "కోపం", "భయం", "నీరసం", "আচরণ", "রাগ", "ভয়", "ঝিমিয়ে",
    ),
    "general": _kw(
        "checkup", "check-up", "check up", "vaccin", r"eyes?\b", "nose", "discharge", "swelling", "lump", "bump",
        "weight", "cough", "sneez", "fever", "health", "sick", "unwell", r"ill\b",
        "आंख", "आँख", "सूजन", "गांठ", "खांसी", "बुखार", "टीका", "बीमार", "కన్ను", "వాపు", "గడ్డ", "దగ్గు", "జ్వరం", "టీకా",
        "చోటు", "జబ్బు", "চোখ", "ফোলা", "ফোলাভাব", "গুটি", "কাশি", "জ্বর", "টিকা", "অসুস্থ",
    ),
}

# Clinic questions (hours, fees, location...). Never treated as an answer to a
# pending clinical follow-up question.
CLINIC_INFO = _kw(
    "hour", "timing", "open", "close", "address", "location", "where are you", "directions", "fee", "fees", "cost",
    "price", "charge", "pay", "payment", "parking", "contact", "phone number", "email", "website", "home visit",
    "समय", "पता", "फीस", "कीमत", "शुल्क", "సమయం", "చిరునామా", "ఫీజు", "ధర", "সময়", "ঠিকানা", "ফি", "দাম", "খরচ",
)

GREETING = re.compile(
    r"^\s*(hi+|hello+|hey+|namaste|namaskar|good (morning|afternoon|evening)|नमस्ते|नमस्कार|హలో|నమస్కారం|నమస్తే|হ্যালো|নমস্কার)[\s!.,]*$",
    re.I,
)

SPECIES = {
    "dog": _kw(r"dogs?\b", "puppy", r"pups?\b", "labrador", "retriever", r"pugs?\b", "beagle", "shih tzu", "german shepherd", "kutta",
               "कुत्ता", "कुत्ते", "कुतिया", "पिल्ला", "కుక్క", "కుక్కపిల్ల", "কুকুর", "কুকুরছানা"),
    "cat": _kw(r"cats?\b", "kitten", "billi", "बिल्ली","పిల్లి", "বিড়াল", "বেড়াল"),
    "bird": _kw("bird", "parrot", "budgie", "budgerigar", "cockatiel", "finch", "lovebird", "macaw", "conure", "pigeon",
                r"hens?\b", "chicken", "तोता", "पक्षी", "चिड़िया", "चिड़िया", "చిలుక", "పక్షి", "পাখি", "টিয়া"),
    "rabbit": _kw("rabbit", "bunny", "खरगोश", "కుందేలు", "খরগোশ"),
}

_AGE = re.compile(
    r"(\d+(\.\d+)?)\s*(years?|yrs?|y/o|months?|mos?|weeks?|wks?|साल|वर्ष|महीने|महीना|हफ्ते|సంవత్సర|ఏళ్ల|నెల|వారాల|বছর|মাস|সপ্তাহ)",
    re.I,
)
_DURATION = re.compile(
    r"(since|for (the )?(last|past)?\s*\d*\s*(days?|weeks?|months?)|\d+\s*(days?|weeks?|months?|hours?)|yesterday|today|"
    r"this morning|last night|week|दिन|दिनों|हफ्ते|कल से|आज से|రోజు|రోజుల|వారం|నిన్న|ఈరోజు|দিন|সপ্তাহ|গতকাল|আজ)",
    re.I,
)


@dataclass
class Route:
    route: str  # booking | product | diagnostic | health | greeting | unknown
    topic: str | None = None
    items: list[str] = field(default_factory=list)


def _hits(patterns: list[re.Pattern], text: str) -> int:
    return sum(1 for p in patterns if p.search(text))


def route_message(text: str) -> Route:
    t = text.strip()
    if GREETING.match(t):
        return Route("greeting")
    if _hits(BOOKING, t):
        return Route("booking")
    tests = [name for name, pats in DIAGNOSTIC_TESTS.items() if _hits(pats, t)]
    if tests or _hits(DIAGNOSTIC_GENERIC, t):
        # "biochemistry" also matches "avian biochem"; keep the more specific one.
        if "avian_biochemistry" in tests and "biochemistry" in tests:
            tests.remove("biochemistry")
        return Route("diagnostic", items=tests[:2])
    products = [name for name, pats in PRODUCTS.items() if _hits(pats, t)]
    if products and (_hits(PRODUCT_GENERIC, t) or not _health_topic(t)):
        return Route("product", items=products)
    if _hits(PRODUCT_GENERIC, t):
        return Route("product", items=[])
    topic = _health_topic(t)
    if topic:
        return Route("health", topic=topic)
    if _hits(CLINIC_INFO, t):
        return Route("unknown", items=["clinic_info"])
    return Route("unknown")


def _health_topic(text: str) -> str | None:
    scores = {topic: _hits(p, text) for topic, p in TOPICS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] else None


def extract_pet_details(text: str) -> dict:
    out: dict = {}
    for species, pats in SPECIES.items():
        if _hits(pats, text):
            out["species"] = species
            break
    if m := _AGE.search(text):
        out["age"] = m.group(0)
    if _DURATION.search(text):
        out["duration"] = True
    return out
