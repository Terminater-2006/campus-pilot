import json
import pathlib
from playwright.sync_api import sync_playwright

URL = "https://terminater-2006.github.io/campus-pilot/?v=3"
OUT = pathlib.Path(r"C:/Users/ADITYA MANCHARE/Assignment1-Chatbot/screenshots")

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def metrics(page):
    return page.evaluate(
        """() => {
          const de = document.documentElement;
          const composer = document.querySelector('.composer').getBoundingClientRect();
          const header = document.querySelector('.chat-header').getBoundingClientRect();
          const bubbles = [...document.querySelectorAll('.message .bubble')];
          const last = bubbles[bubbles.length - 1].getBoundingClientRect();
          return {
            viewport: [innerWidth, innerHeight],
            scrollWidth: de.scrollWidth,
            overflowX: de.scrollWidth > innerWidth + 1,
            headerBottom: Math.round(header.bottom),
            composerTop: Math.round(composer.top),
            lastBubbleBottom: Math.round(last.bottom),
            fonts: {
              sans: document.fonts.check('14px "Public Sans"'),
              serif: document.fonts.check('14px "Fraunces"')
            }
          };
        }"""
    )


def last_bot(page):
    return page.locator(".message.bot .bubble").last.inner_text()


def wait_reply(page, timeout=5000):
    before = page.locator(".message.bot .bubble").count()
    page.wait_for_function(
        "(n) => { const t = document.querySelectorAll('.typing-bubble'); if (t.length) return false; const b = document.querySelectorAll('.message.bot .bubble'); return b.length > n && b[b.length - 1].innerText.trim().length > 0; }",
        arg=before,
        timeout=timeout,
    )
    page.wait_for_timeout(250)


def run_case(browser, name, viewport, actions):
    context = browser.new_context(viewport=viewport, device_scale_factor=1)
    page = context.new_page()
    errors = []
    page.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type == "error" else None)
    page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
    page.goto(URL, wait_until="networkidle")
    page.wait_for_timeout(800)
    result = {"name": name, "viewport": viewport, "metrics": metrics(page), "errors": errors, "checks": {}}
    for label, fn in actions:
        fn(page)
        wait_reply(page)
        result["checks"][label] = {
            "lastBot": last_bot(page)[:160],
            "metrics": metrics(page),
        }
    context.close()
    return result


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=CHROME, headless=True)

    desktop = run_case(
        browser,
        "desktop",
        {"width": 1280, "height": 900},
        [
            ("fallback_unknown", lambda pg: (pg.fill("#user-input", "asdf qwerty zxcv"), pg.press("#user-input", "Enter"))),
            ("fees_followup", lambda pg: (pg.fill("#user-input", "How much are the fees for MBA?"), pg.press("#user-input", "Enter"))),
            ("fuzzy_fees", lambda pg: (pg.fill("#user-input", "fess for mca"), pg.press("#user-input", "Enter"))),
            ("thanks", lambda pg: (pg.fill("#user-input", "thanks"), pg.press("#user-input", "Enter"))),
        ],
    )

    mobile = run_case(
        browser,
        "mobile",
        {"width": 390, "height": 844},
        [
            ("library_chip", lambda pg: pg.get_by_role("button", name="Library", exact=True).click()),
        ],
    )

    browser.close()

    payload = {"desktop": desktop, "mobile": mobile}
    OUT.joinpath("verify.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(payload, indent=2, ensure_ascii=False))
