"""Browser end-to-end tests for every path of workflow v2. Each test saves
screenshots to tests/e2e/screenshots/ as evidence."""
import io
import re

import httpx2 as httpx
import pytest
from PIL import Image, ImageDraw
from playwright.sync_api import Page, expect

from tests.e2e.conftest import SHOTS

pytestmark = pytest.mark.e2e


def shot(page: Page, name: str, full: bool = False):
    page.screenshot(path=str(SHOTS / f"{name}.png"), full_page=full)


def pet_photo() -> bytes:
    img = Image.new("RGB", (480, 360), (226, 196, 160))
    d = ImageDraw.Draw(img)
    d.ellipse((120, 80, 360, 300), fill=(170, 120, 80))
    d.ellipse((190, 150, 290, 230), fill=(220, 90, 90))  # "red patch"
    buf = io.BytesIO()
    img.save(buf, "JPEG")
    return buf.getvalue()


def open_chat(page: Page):
    page.goto("/")
    page.get_by_test_id("hero-chat").click()
    expect(page.get_by_test_id("msg-assistant").first).to_be_visible()


def send(page: Page, text: str):
    before = page.get_by_test_id("msg-assistant").count()
    page.get_by_test_id("chat-input").fill(text)
    page.get_by_test_id("chat-input").press("Enter")
    expect(page.get_by_test_id("msg-assistant")).to_have_count(before + 1, timeout=15000)
    expect(page.get_by_test_id("typing")).to_have_count(0)


def last_bot(page: Page):
    return page.get_by_test_id("msg-assistant").last


def no_console_errors(page: Page, allow: str | None = None):
    errors = [e for e in page.console_errors if not (allow and re.search(allow, e))]
    assert errors == [], errors


# --------------------------------------------------------------- Website
def test_01_home_desktop(page: Page):
    page.goto("/")
    expect(page.get_by_role("heading", level=1)).to_be_visible()
    info = page.get_by_test_id("clinic-info")
    expect(info).to_contain_text("+91 96185 87722")
    expect(info).to_contain_text("+91 95738 77272")
    expect(info).to_contain_text("pranidhivet@gmail.com")
    expect(info).to_contain_text("Sainikpuri")
    expect(page.get_by_test_id("hero-chat")).to_be_visible()
    expect(page.get_by_test_id("fab-chat")).to_be_visible()
    shot(page, "01_home_desktop", full=True)
    no_console_errors(page)


@pytest.mark.parametrize("name,size", [("02_home_mobile", (390, 844)), ("03_home_tablet", (820, 1180))])
def test_02_home_responsive(page: Page, name, size):
    page.set_viewport_size({"width": size[0], "height": size[1]})
    page.goto("/")
    expect(page.get_by_test_id("hero-chat")).to_be_visible()
    width = page.evaluate("document.documentElement.scrollWidth")
    assert width <= size[0], "horizontal overflow"
    shot(page, name, full=True)


# --------------------------------------------------------------- Chat basics
def test_04_chat_opens_directly_with_welcome(page: Page):
    open_chat(page)
    assert page.url.endswith("/chat")
    expect(last_bot(page)).to_contain_text("Welcome to Pranidhi Veterinary Diagnostics")
    expect(page.get_by_test_id("chat-input")).to_be_enabled()  # no language / privacy gate
    expect(page.get_by_test_id("lang-select")).to_have_value("auto")
    shot(page, "04_chat_welcome")
    no_console_errors(page)


def test_05_health_concern_two_followups_then_assessment(page: Page):
    open_chat(page)
    send(page, "My dog keeps scratching his ears")
    expect(last_bot(page)).to_contain_text("?")
    shot(page, "05_health_followup_question_1")
    send(page, "He is 3 years old")
    expect(last_bot(page)).to_contain_text("?")
    send(page, "Since 4 days and it is getting worse")
    bot = last_bot(page)
    expect(bot).to_have_attribute("data-kind", "assessment")
    for heading in ("What I understand", "What may be happening", "What to watch for", "Next step"):
        expect(bot).to_contain_text(heading)
    expect(bot).to_contain_text("not a veterinarian")
    for action in ("book", "same_problem", "new_problem", "another_pet"):
        expect(page.get_by_test_id(f"qr-{action}")).to_be_visible()
    shot(page, "06_health_assessment")
    no_console_errors(page)


def test_07_emergency(page: Page):
    open_chat(page)
    send(page, "My cat ate rat poison 10 minutes ago")
    bot = last_bot(page)
    expect(bot).to_have_attribute("data-kind", "emergency")
    expect(bot).to_contain_text("Please seek veterinary care immediately")
    expect(bot.get_by_role("link", name="+91 96185 87722")).to_have_attribute("href", "tel:+919618587722")
    expect(page.get_by_role("link", name="Call the clinic")).to_be_visible()
    shot(page, "07_emergency")


def test_08_photo_upload(page: Page):
    open_chat(page)
    page.get_by_test_id("file-input").set_input_files({"name": "skin.jpg", "mimeType": "image/jpeg", "buffer": pet_photo()})
    expect(page.get_by_test_id("photo-preview")).to_be_visible()
    page.get_by_test_id("chat-input").fill("My dog has this red patch on his skin")
    shot(page, "08_photo_preview")
    page.get_by_test_id("send").click()
    expect(page.get_by_test_id("msg-assistant")).to_have_count(2, timeout=15000)
    img = page.get_by_test_id("msg-user").last.locator("img")
    expect(img).to_be_visible()
    page.wait_for_function("img => img.complete && img.naturalWidth > 0", arg=img.element_handle())
    expect(last_bot(page)).to_contain_text("can't reliably show the cause")
    shot(page, "09_photo_sent")
    # after reload the photo is fetched from private storage with the session token
    page.reload()
    img = page.get_by_test_id("msg-user").last.locator("img")
    expect(img).to_be_visible()
    page.wait_for_function("img => img.complete && img.naturalWidth > 0", arg=img.element_handle())
    no_console_errors(page)


def test_10_invalid_photo_rejected_in_browser(page: Page):
    open_chat(page)
    page.get_by_test_id("file-input").set_input_files({"name": "anim.gif", "mimeType": "image/gif", "buffer": b"GIF89a" + b"\0" * 64})
    expect(page.get_by_test_id("input-error")).to_contain_text("JPG, PNG or WEBP")
    expect(page.get_by_test_id("photo-preview")).to_have_count(0)
    shot(page, "10_invalid_photo_client")


def test_11_corrupt_photo_rejected_by_server(page: Page):
    open_chat(page)
    page.get_by_test_id("file-input").set_input_files({"name": "fake.png", "mimeType": "image/png", "buffer": b"%PDF-1.4 this is not an image"})
    page.get_by_test_id("chat-input").fill("see photo")
    page.get_by_test_id("send").click()
    expect(page.get_by_test_id("retry")).to_be_visible(timeout=15000)
    expect(last_bot(page)).to_contain_text("couldn't view that photograph clearly")
    shot(page, "11_invalid_photo_server")
    no_console_errors(page, allow="status of 400")


@pytest.mark.parametrize("name,text,expected", [
    ("12_product", "Do you sell bird rings? What is the price?", "I don't have confirmed prices"),
    ("13_diagnostic", "What is DNA sexing for my parrot?", "veterinarian decides whether a test is needed"),
    ("14_unknown_not_invented", "What are your opening hours on Sunday?", "can't confirm that"),
])
def test_12_other_paths(page: Page, name, text, expected):
    open_chat(page)
    send(page, text)
    expect(last_bot(page)).to_contain_text(expected)
    expect(last_bot(page)).to_contain_text("+91 96185 87722")
    shot(page, name)


# --------------------------------------------------------------- Languages
@pytest.mark.parametrize("name,text,expected", [
    ("15_hindi", "मेरा कुत्ता उल्टी कर रहा है", "यह कब से हो रहा है"),
    ("16_telugu", "నా కుక్క వాంతి చేసుకుంటోంది", "ఇది ఎప్పటి నుంచి జరుగుతోంది"),
    ("17_bengali", "আমার কুকুর বমি করছে", "এটা কবে থেকে হচ্ছে"),
])
def test_15_languages(page: Page, name, text, expected):
    open_chat(page)
    send(page, text)
    expect(last_bot(page)).to_contain_text(expected)
    shot(page, name)


def test_18_manual_language_persists(page: Page):
    open_chat(page)
    page.get_by_test_id("lang-select").select_option("te")
    expect(page.get_by_test_id("chat-input")).to_have_attribute("placeholder", "సందేశం టైప్ చేయండి")
    send(page, "My dog is limping")
    expect(last_bot(page)).to_contain_text("?")
    assert re.search(r"[ఀ-౿]", last_bot(page).inner_text())
    page.reload()
    expect(page.get_by_test_id("lang-select")).to_have_value("te")
    expect(page.get_by_test_id("msg-user")).to_have_count(1)
    shot(page, "18_language_selector_persists")


# --------------------------------------------------------------- Booking
def start_booking(page: Page):
    open_chat(page)
    send(page, "I want to book an appointment")
    expect(page.get_by_test_id("booking-flow")).to_be_visible()


def fill_details(page: Page, name="Asha Rao", phone="98765 43210"):
    form = page.get_by_test_id("booking-details")
    form.locator("input[name=owner_name]").fill(name)
    form.locator("input[name=owner_phone]").fill(phone)
    form.locator("input[name=pet_name]").fill("Bruno")
    form.locator("input[name=pet_age]").fill("3 years")
    page.get_by_test_id("species-Dog").click()
    form.locator("textarea[name=appointment_reason]").fill("Itchy ears")


def test_19_booking_full_flow(page: Page, reset_calendar):
    start_booking(page)
    page.get_by_test_id("see-slots").click()  # empty form
    expect(page.get_by_test_id("booking-details")).to_contain_text("Enter at least 2 letters")
    expect(page.get_by_test_id("booking-details")).to_contain_text("valid 10-digit mobile number")
    shot(page, "19_booking_validation")
    fill_details(page)
    page.get_by_test_id("see-slots").click()
    expect(page.get_by_test_id("booking-slots")).to_be_visible()
    expect(page.get_by_test_id("date-2026-12-13")).to_have_count(0)  # Sunday not configured
    page.get_by_test_id("date-2026-12-10").click()
    page.get_by_test_id("slot-PRN-104").click()
    expect(page.get_by_test_id("selected-summary")).to_contain_text("Thursday, 10 December 2026, 02:30 PM")
    shot(page, "20_booking_slots")
    page.get_by_test_id("confirm-booking").click()
    confirmation = page.locator("[data-kind=booking_confirmation]")
    expect(confirmation).to_be_visible(timeout=15000)
    expect(confirmation).to_contain_text("Your appointment has been booked successfully!")
    expect(confirmation).to_contain_text(re.compile(r"Appointment ID: PVD-1210-[0-9A-F]{6}"))
    expect(confirmation).to_contain_text("Bruno")
    expect(confirmation).to_contain_text("02:30 PM")
    expect(page.get_by_test_id("booking-flow")).to_have_count(0)
    shot(page, "21_booking_confirmed")
    page.reload()  # the confirmed form does not come back
    expect(page.locator("[data-kind=booking_confirmation]")).to_be_visible()
    expect(page.get_by_test_id("booking-flow")).to_have_count(0)
    no_console_errors(page)


def test_22_booked_slot_no_longer_offered(page: Page, server, reset_calendar):
    # someone else books PRN-101 first
    conv = httpx.post(server + "/api/conversations", json={"language": "en"}).json()
    r = httpx.post(server + "/api/bookings", headers={"X-Session-Token": conv["session_token"]}, json={
        "owner_name": "Ravi", "owner_phone": "9123456789", "pet_name": "Kiwi", "animal_species": "Bird",
        "appointment_reason": "DNA sexing", "slot_id": "PRN-101", "conversation_id": conv["conversation_id"]})
    assert r.status_code == 201
    start_booking(page)
    fill_details(page)
    page.get_by_test_id("see-slots").click()
    page.get_by_test_id("date-2026-12-10").click()
    expect(page.get_by_test_id("slot-PRN-102")).to_be_visible()
    expect(page.get_by_test_id("slot-PRN-101")).to_have_count(0)
    shot(page, "22_booked_slot_hidden")


def test_23_slot_taken_while_choosing(page: Page, server, reset_calendar):
    start_booking(page)
    fill_details(page)
    page.get_by_test_id("see-slots").click()
    page.get_by_test_id("date-2026-12-11").click()
    page.get_by_test_id("slot-PRN-113").click()
    # another owner books the same slot before this owner confirms
    conv = httpx.post(server + "/api/conversations", json={"language": "en"}).json()
    httpx.post(server + "/api/bookings", headers={"X-Session-Token": conv["session_token"]}, json={
        "owner_name": "Meera", "owner_phone": "9988776655", "pet_name": "Tom", "animal_species": "Cat",
        "appointment_reason": "Vomiting", "slot_id": "PRN-113", "conversation_id": conv["conversation_id"]})
    page.get_by_test_id("confirm-booking").click()
    expect(page.get_by_test_id("booking-notice")).to_contain_text("just booked by someone else")
    expect(page.get_by_test_id("slot-PRN-113")).to_have_count(0)  # list refreshed, only open slots
    expect(page.get_by_test_id("booking-slots")).to_contain_text("Asha Rao")  # details kept
    shot(page, "23_slot_taken_refreshed")
    page.get_by_test_id("slot-PRN-114").click()
    page.get_by_test_id("confirm-booking").click()
    expect(page.locator("[data-kind=booking_confirmation]")).to_contain_text("02:00 PM", timeout=15000)
    no_console_errors(page, allow="status of 409")


def test_24_booking_from_assessment_prefills_species(page: Page, reset_calendar):
    open_chat(page)
    for text in ("my cat has been vomiting", "she is 2 years old", "since yesterday"):
        send(page, text)
    page.get_by_test_id("qr-book").click()
    expect(page.get_by_test_id("booking-flow")).to_be_visible(timeout=15000)
    expect(page.get_by_test_id("species-Cat")).to_have_class(re.compile("bg-wa-teal"))
    shot(page, "24_booking_from_assessment")


# --------------------------------------------------------------- Robustness
def test_25_conversation_persists_after_reload(page: Page):
    open_chat(page)
    send(page, "My rabbit has a lump near the eye")
    page.reload()
    expect(page.get_by_test_id("msg-user")).to_have_count(1)
    expect(page.get_by_test_id("msg-user").first).to_contain_text("My rabbit has a lump near the eye")
    shot(page, "25_persistence_after_reload")


def test_26_network_failure_and_retry(page: Page):
    open_chat(page)
    page.route("**/messages", lambda route: route.abort())
    page.get_by_test_id("chat-input").fill("My dog is limping")
    page.get_by_test_id("chat-input").press("Enter")
    expect(page.get_by_test_id("retry")).to_be_visible(timeout=15000)
    expect(last_bot(page)).to_contain_text("If this is urgent, please contact a veterinarian immediately")
    shot(page, "26_network_error")
    page.unroute("**/messages")
    page.get_by_test_id("retry").click()
    expect(page.get_by_test_id("retry")).to_have_count(0, timeout=15000)
    expect(last_bot(page)).to_contain_text("?")
    expect(page.get_by_test_id("msg-user")).to_have_count(1)
    shot(page, "27_retry_success")


def test_28_new_chat_button(page: Page):
    open_chat(page)
    send(page, "hello")
    page.get_by_test_id("new-chat").click()
    expect(page.get_by_test_id("msg-user")).to_have_count(0)
    expect(page.get_by_test_id("msg-assistant")).to_have_count(1)
    shot(page, "28_new_chat")


def test_29_chat_on_mobile(browser, server, reset_calendar):
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, locale="en-IN", base_url=server, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    open_chat(page)
    send(page, "My dog keeps scratching his ears")
    send(page, "3 years")
    send(page, "since a week")
    assert page.evaluate("document.documentElement.scrollWidth") <= 390
    shot(page, "29_chat_mobile_assessment")
    page.get_by_test_id("qr-book").click()
    expect(page.get_by_test_id("booking-flow")).to_be_in_viewport(ratio=0.3, timeout=15000)
    page.wait_for_timeout(500)  # let the smooth scroll settle for the screenshot
    shot(page, "30_chat_mobile_booking")
    ctx.close()


def test_31_browser_language_welcome(browser, server):
    ctx = browser.new_context(viewport={"width": 1280, "height": 860}, locale="hi-IN", base_url=server)
    page = ctx.new_page()
    open_chat(page)
    expect(last_bot(page)).to_contain_text("प्रणिधि वेटरिनरी डायग्नोस्टिक्स में आपका स्वागत है")
    expect(page.get_by_test_id("chat-input")).to_have_attribute("placeholder", "संदेश लिखें")
    shot(page, "31_hindi_browser_welcome")
    ctx.close()


def test_32_direct_chat_url_and_back(page: Page):
    page.goto("/chat")
    expect(page.get_by_test_id("chat-page")).to_be_visible()
    page.get_by_test_id("back").click()
    expect(page.get_by_test_id("home-page")).to_be_visible()
    page.go_back()
    expect(page.get_by_test_id("chat-page")).to_be_visible()
