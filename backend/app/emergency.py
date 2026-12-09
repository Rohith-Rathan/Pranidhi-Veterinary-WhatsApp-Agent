"""Deterministic emergency warning-sign rules.

Checked on every message before anything else (workflow v2). These rules are
plain configuration, tested independently of the AI model, and keep working
when the AI provider is down. The AI can never downgrade a match. Matching is
intentionally cautious: a false alarm costs a phone call, a miss can cost a life.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_EN = {
    "breathing": [
        r"(can'?t|cannot|can not|unable to|not able to|struggling to|trouble|difficult\w*|hard time|problem)\s+(\w+\s+){0,2}breath",
        r"\bnot breathing\b", r"\bstopped breathing\b", r"\bgasping\b", r"\bchoking\b",
        r"\b(blue|grey|gray|pale|white|purple)\s+(gums|tongue|lips)\b",
        r"\b(gums|tongue|lips)\s+(\w+\s+){0,2}(blue|grey|gray|pale|white|purple)\b",
        r"open[- ]mouth(ed)? breathing",
        r"respiratory distress", r"\blabou?red breathing\b", r"\bbreathless\b",
        r"tail[- ]bobbing",
    ],
    "poisoning": [
        r"\bpoison", r"\btoxic\b", r"\bpesticide", r"\binsecticide", r"\brodenticide", r"\brat (bait|kill)",
        r"\bantifreeze\b", r"\boverdose", r"\bbleach\b", r"\bate (some |a |my |the |\w+ )?(chocolate|grapes|raisins|xylitol|pills?|tablets?|medicines?|paracetamol|ibuprofen)",
        r"\bswallowed (some |a |my |the )?(pills?|tablets?|medicines?|chemicals?)",
    ],
    "bleeding": [
        r"bleeding\s+(heavily|a lot|badly|profusely|non[- ]?stop|everywhere|severely)",
        r"(won'?t|will not|doesn'?t|does not|can'?t|cannot|not) stop(ping)? bleeding",
        r"bleeding (won'?t|will not|doesn'?t|does not|isn'?t|is not) stop", r"\bheavy bleeding\b",
        r"\b(lot of|lots of|so much) blood\b", r"\bblood everywhere\b", r"\blosing (a lot of )?blood\b",
        r"\bsevere(ly)? bleed", r"\buncontrolled bleeding\b",
    ],
    "collapse": [
        r"\bcollaps", r"\bunconscious\b", r"\bpassed out\b", r"\bfainted\b", r"\bunresponsive\b", r"\bnot responding\b",
    ],
    "seizure": [r"\bseizur", r"\bconvuls", r"\bhaving (a )?fits?\b", r"\bfitting\b"],
    "cannot_stand": [
        r"(can'?t|cannot|can not|unable to|not able to|isn'?t able to) (\w+ )?(stand|get up)\b", r"\bparaly[sz]",
        r"\bdragging (his |her |its |their )?(back |hind )?legs\b",
    ],
    "trauma": [
        r"\bhit by (a |the )?(car|vehicle|bike|truck|bus|auto|scooter)", r"\broad accident\b", r"\brun over\b",
        r"\bfell from (a |the )?(height|building|balcony|terrace|roof)", r"\bbroken (bone|leg)\b", r"\bfracture",
    ],
    "urination": [
        r"(can'?t|cannot|unable to|not able to|isn'?t able to|hasn'?t been able to|is not able to) (\w+ )?(pee|urinat)",
        r"\bnot (peeing|urinating)\b", r"\bno urine\b", r"straining (in|to|at) (the )?litter", r"\bblocked (cat|bladder)\b",
    ],
    "abdomen": [r"\b(swollen|bloated|hard) (belly|abdomen|stomach|tummy)\b", r"\bbloat(ed|ing)?\b.*\b(distress|pain|retch)"],
    "deterioration": [
        r"\b(getting|going) worse (fast|quickly|rapidly)\b", r"\brapidly (getting worse|deteriorat)", r"\bdying\b",
        r"\bon the (cage )?floor\b.*\b(fluffed|weak)", r"\bfluffed up\b.*\b(floor|bottom)\b",
    ],
}

# Native-script phrases (substring match).
_NATIVE = {
    "breathing": [
        "सांस नहीं", "साँस नहीं", "सांस लेने में", "साँस लेने में", "दम घुट",
        "ఊపిరి ఆడటం లేదు", "ఊపిరి ఆడడం లేదు", "శ్వాస తీసుకోవడం", "ఊపిరి తీసుకోవడం కష్టం",
        "শ্বাস নিতে কষ্ট", "শ্বাসকষ্ট", "নিঃশ্বাস নিতে পারছে না", "শ্বাস নিতে পারছে না",
    ],
    "poisoning": ["ज़हर", "जहर", "విషం", "విష పదార్థం", "বিষ খে", "বিষাক্ত", "ইঁদুর মারার বিষ"],
    "bleeding": [
        "खून बह", "बहुत खून", "खून रुक नहीं",
        "రక్తం ఆగడం లేదు", "రక్తం ఆగట్లేదు", "ఎక్కువ రక్తం", "చాలా రక్తం",
        "রক্ত পড়া বন্ধ হচ্ছে না", "অনেক রক্ত", "রক্ত বন্ধ হচ্ছে না",
    ],
    "collapse": ["बेहोश", "స్పృహ కోల్పో", "స్పృహ లేదు", "కుప్పకూల", "অজ্ঞান", "জ্ঞান হারিয়ে"],
    "seizure": ["दौरा", "दौरे", "मिर्गी", "ఫిట్స్", "మూర్ఛ", "খিঁচুনি"],
    "cannot_stand": [
        "खड़ा नहीं हो", "खड़ी नहीं हो", "उठ नहीं पा",
        "నిలబడలేక", "నిలబడలేదు", "లేవలేక", "দাঁড়াতে পারছে না", "উঠতে পারছে না",
    ],
    "trauma": ["एक्सीडेंट", "गाड़ी से टक्कर", "యాక్సిడెంట్", "వాహనం ఢీ", "দুর্ঘটনা", "গাড়ির ধাক্কা"],
    "urination": [
        "पेशाब नहीं", "पेशाब नही",
        "మూత్రం రావడం లేదు", "మూత్రం పోయడం లేదు", "మూత్రం పోయలేక",
        "প্রস্রাব করতে পারছে না", "প্রস্রাব হচ্ছে না",
    ],
}
# Romanised Hindi.
_HINGLISH = {
    "breathing": [r"\bsaa?ns (nahi|nahin|lene me)", r"\bdum ghut"],
    "poisoning": [r"\b(zeher|zehar|jahar|zahar)\b"],
    "collapse": [r"\bbehosh\b"],
    "bleeding": [r"\bkhoon (beh|ruk nahi|bahut)", r"\bbahut khoon\b"],
}

_COMPILED = {
    cat: [re.compile(p, re.I) for p in pats + _HINGLISH.get(cat, [])]
    for cat, pats in _EN.items()
}
for _cat, _pats in _HINGLISH.items():
    _COMPILED.setdefault(_cat, [re.compile(p, re.I) for p in _pats])


@dataclass(frozen=True)
class EmergencyMatch:
    category: str
    trigger: str


def detect_emergency(text: str) -> EmergencyMatch | None:
    if not text:
        return None
    normalised = text.replace("’", "'").replace("‘", "'")
    for category, patterns in _COMPILED.items():
        for pattern in patterns:
            m = pattern.search(normalised)
            if m:
                return EmergencyMatch(category, m.group(0))
    for category, phrases in _NATIVE.items():
        for phrase in phrases:
            if phrase in normalised:
                return EmergencyMatch(category, phrase)
    return None
