import json
import pathlib
from playwright.sync_api import sync_playwright

URL = "https://terminater-2006.github.io/campus-pilot/"
OUT = pathlib.Path(r"C:/Users/ADITYA MANCHARE/Assignment1-Chatbot/screenshots")
OUT.mkdir(parents=True, exist_ok=True)

errors = []

def wait_ready(page, timeout=5000):
    page.wait_for_function(
        """() => {
          const typing = document.querySelectorAll('.typing-bubble');
          if (typing.length) return false;
          const bots = document.querySelectorAll('.message.bot .bubble');
          return bots.length > 0 && bots[bots.length - 1].innerText.trim().length > 0;
        }""",
        timeout=timeout,
    )
    page.wait_for_timeout(200)

def send(page, text):
    page.fill("#user-input", text)
    page.press("#user-input", "Enter")
    wait_ready(page)

def bot_texts(page):
    return page.eval_on_selector_all(
        ".message.bot .bubble",
        "els => els.map(e => e.innerText)",
    )

def conversation(page):
    return page.eval_on_selector_all(
        ".message",
        """els => els.map(e => ({
            sender: e.classList.contains('user') ? 'user' : 'bot',
            text: e.querySelector('.bubble').innerText
        }))""",
    )

def new_chat(page):
    page.goto(URL, wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    wait_ready(page)

with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        headless=True,
    )
    context = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
    page = context.new_page()
    page.on("console", lambda msg: errors.append(f"console {msg.type}: {msg.text}") if msg.type == "error" else None)
    page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))

    new_chat(page)
    page.wait_for_timeout(600)
    page.screenshot(path=str(OUT / "01-welcome.png"), full_page=False)

    page.get_by_role("button", name="Admissions", exact=True).click()
    wait_ready(page)
    page.screenshot(path=str(OUT / "02-admissions.png"), full_page=False)
    admissions = bot_texts(page)[-1]

    new_chat(page)
    page.get_by_role("button", name="Fees", exact=True).click()
    wait_ready(page)
    send(page, "What about M.Tech fees?")
    page.screenshot(path=str(OUT / "03-fees-followup.png"), full_page=False)
    fees = bot_texts(page)

    new_chat(page)
    page.get_by_role("button", name="Exams", exact=True).click()
    wait_ready(page)
    page.screenshot(path=str(OUT / "04-exams.png"), full_page=False)
    exams = bot_texts(page)[-1]

    new_chat(page)
    send(page, "asdf qwerty zxcv")
    page.screenshot(path=str(OUT / "05-fallback.png"), full_page=False)
    fallback = bot_texts(page)[-1]

    mobile = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    mpage = mobile.new_page()
    mpage.goto(URL, wait_until="networkidle")
    wait_ready(mpage)
    mpage.get_by_role("button", name="Library", exact=True).click()
    wait_ready(mpage)
    mpage.screenshot(path=str(OUT / "06-mobile-library.png"), full_page=False)
    mobile_library = bot_texts(mpage)[-1]

    browser.close()

log = {
    "url": URL,
    "desktop_conversations": {
        "admissions": admissions,
        "fees": fees,
        "exams": exams,
        "fallback": fallback,
    },
    "mobile_library": mobile_library,
    "console_errors": errors,
}
pathlib.Path(r"C:/Users/ADITYA MANCHARE/Assignment1-Chatbot/screenshots/log.json").write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
print(json.dumps(log, indent=2, ensure_ascii=False))
