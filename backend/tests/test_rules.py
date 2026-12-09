"""Deterministic rules: emergency detection, language detection, intent routing.
These are tested independently of the AI model (emergency-handling.md)."""
import pytest

from app.emergency import detect_emergency
from app.language import detect_language
from app.router import extract_pet_details, route_message

EMERGENCIES = [
    ("My dog is struggling to breathe", "breathing"),
    ("my cat can't breathe properly", "breathing"),
    ("his gums look blue", "breathing"),
    ("her tongue is turning purple", "breathing"),
    ("cat doing open-mouth breathing", "breathing"),
    ("My dog ate rat poison", "poisoning"),
    ("she swallowed my tablets", "poisoning"),
    ("my puppy ate chocolate", "poisoning"),
    ("the wound won't stop bleeding", "bleeding"),
    ("he is bleeding heavily from the leg", "bleeding"),
    ("My dog collapsed in the garden", "collapse"),
    ("she is unconscious", "collapse"),
    ("my cat is having a seizure", "seizure"),
    ("dog having fits since morning", "seizure"),
    ("my dog can't stand up", "cannot_stand"),
    ("he is dragging his back legs", "cannot_stand"),
    ("my dog was hit by a car", "trauma"),
    ("my cat can't pee and keeps going to the litter", "urination"),
    ("cat straining in the litter box", "urination"),
    ("his stomach is bloated and he is in distress", "abdomen"),
    ("my budgie is fluffed up on the cage floor", "deterioration"),
    # Hindi / Telugu / Bengali / romanised Hindi
    ("मेरे कुत्ते को सांस लेने में तकलीफ है", "breathing"),
    ("मेरी बिल्ली ने ज़हर खा लिया", "poisoning"),
    ("मेरा कुत्ता बेहोश हो गया", "collapse"),
    ("పిల్లి మూత్రం పోయడం లేదు", "urination"),
    ("నా కుక్క విషం తిన్నది", "poisoning"),
    ("నా కుక్కకి ఫిట్స్ వస్తున్నాయి", "seizure"),
    ("আমার কুকুরের শ্বাসকষ্ট হচ্ছে", "breathing"),
    ("আমার বিড়াল অজ্ঞান হয়ে গেছে", "collapse"),
    ("কুকুরটা দাঁড়াতে পারছে না", "cannot_stand"),
    ("mere kutte ne zeher kha liya", "poisoning"),
]


@pytest.mark.parametrize("text,category", EMERGENCIES)
def test_emergency_signs_detected(text, category):
    match = detect_emergency(text)
    assert match is not None, text
    assert match.category == category


@pytest.mark.parametrize("text", [
    "My dog keeps scratching his ears",
    "my cat is vomiting since yesterday",
    "my dog is limping on one leg",
    "Do you have a harness that fits a cockatiel?",
    "What category of tests do you offer?",
    "I want to book an appointment",
    "PBFD test for my parrot",
    "My dog has a small cut that stopped bleeding",
    "मेरे कुत्ते को खुजली हो रही है",
    "আমার বিষয়টা একটু জানতে চাই",  # contains বিষ inside বিষয় (subject) — must not trigger
    "నా సమస్య విషయం చెప్తాను",  # విషయం (matter) is not విషం (poison)
])
def test_no_false_emergency(text):
    assert detect_emergency(text) is None


@pytest.mark.parametrize("text,prev,expected", [
    ("My dog is vomiting since morning", "en", "en"),
    ("मेरा कुत्ता उल्टी कर रहा है", "en", "hi"),
    ("నా కుక్క వాంతి చేసుకుంటోంది", "en", "te"),
    ("আমার কুকুর বমি করছে", "en", "bn"),
    # English vet terms inside another language do not switch to English (FR-012)
    ("నా చిలుకకు PBFD test కావాలి", "te", "te"),
    ("मेरे parrot का DNA sexing test करना है", "hi", "hi"),
    # short / ambiguous messages keep the current language
    ("ok", "te", "te"),
    ("3 years", "bn", "bn"),
    ("+91 98765 43210", "hi", "hi"),
    # romanised Hindi
    ("mera kutta khana nahi kha raha hai", "en", "hi"),
])
def test_language_detection(text, prev, expected):
    assert detect_language(text, prev) == expected


@pytest.mark.parametrize("text,route,topic", [
    ("My dog keeps scratching and losing fur", "health", "skin"),
    ("my cat has diarrhoea and is not eating", "health", "digestive"),
    ("my dog is limping on his front leg", "health", "mobility"),
    ("my cat has become aggressive and is hiding", "health", "behaviour"),
    ("my rabbit has a lump near the eye", "health", "general"),
    ("I want to book an appointment", "booking", None),
    ("Can I schedule a consultation slot?", "booking", None),
    ("Do you sell bird rings?", "product", None),
    ("I need an incubator for parrot eggs", "product", None),
    ("What is DNA sexing?", "diagnostic", None),
    ("Do you do PCR tests?", "diagnostic", None),
    ("What are your opening hours?", "unknown", None),
    ("Who won the cricket match?", "unknown", None),
    ("hello", "greeting", None),
    ("मुझे अपॉइंटमेंट बुक करना है", "booking", None),
    ("నా కుక్కకి చర్మం మీద దురద ఉంది", "health", "skin"),
    ("আমার বিড়াল বমি করছে", "health", "digestive"),
])
def test_routing(text, route, topic):
    r = route_message(text)
    assert r.route == route
    if topic:
        assert r.topic == topic


def test_diagnostic_items_are_specific():
    r = route_message("Do you do avian biochemistry and PBFD tests?")
    assert r.route == "diagnostic"
    assert set(r.items) == {"pbfd", "avian_biochemistry"}


def test_pet_detail_extraction():
    d = extract_pet_details("my 3 year old dog has been scratching since 4 days")
    assert d["species"] == "dog" and "3 year" in d["age"] and d["duration"] is True
    assert extract_pet_details("నా పిల్లి")["species"] == "cat"
    assert extract_pet_details("আমার পাখি")["species"] == "bird"
    assert "species" not in extract_pet_details("category list")
