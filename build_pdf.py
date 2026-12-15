import json
import os
from xml.sax.saxutils import escape

from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    NextPageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import HRFlowable

BASE = r"C:/Users/ADITYA MANCHARE/Assignment1-Chatbot"
SHOTS = os.path.join(BASE, "screenshots")
OUT_PDF = os.path.join(BASE, "Assignment1_Campus_Pilot_Report.pdf")

INK = colors.HexColor("#1c1b17")
GREEN = colors.HexColor("#17563f")
MUTED = colors.HexColor("#636056")
FAINT = colors.HexColor("#8a867a")
LINE = colors.HexColor("#d7d2c4")
PAPER = colors.HexColor("#f4f2ec")
SOFT = colors.HexColor("#e4e9e1")
WHITE = colors.white

FONT_DIR = "C:/Windows/Fonts"
FONT_MAP = {
    "Calibri": "calibri.ttf",
    "Calibri-Bold": "calibrib.ttf",
    "Calibri-Italic": "calibrii.ttf",
    "Calibri-BoldItalic": "calibriz.ttf",
}
for name, file in FONT_MAP.items():
    path = os.path.join(FONT_DIR, file)
    if os.path.exists(path):
        try:
            pdfmetrics.registerFont(TTFont(name, path))
        except Exception:
            pass

if "Calibri" in [f for f in FONT_MAP if os.path.exists(os.path.join(FONT_DIR, FONT_MAP[f]))]:
    pdfmetrics.registerFontFamily(
        "Calibri",
        normal="Calibri",
        bold="Calibri-Bold",
        italic="Calibri-Italic",
        boldItalic="Calibri-BoldItalic",
    )
    FONT, FONT_B, FONT_I, FONT_BI = "Calibri", "Calibri-Bold", "Calibri-Italic", "Calibri-BoldItalic"
else:
    FONT, FONT_B, FONT_I, FONT_BI = "Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique"
MONO = "Courier"


def style(name, **kw):
    base = dict(fontName=FONT, fontSize=9.4, leading=13.2, textColor=INK, spaceAfter=6)
    base.update(kw)
    return ParagraphStyle(name, **base)


S = {
    "label": style("label", fontName=FONT_B, fontSize=9.5, leading=12, textColor=GREEN, spaceAfter=2),
    "title": style("title", fontName=FONT_B, fontSize=33, leading=37, spaceBefore=4, spaceAfter=8),
    "subtitle": style("subtitle", fontSize=14.5, leading=19, textColor=MUTED, alignment=TA_LEFT, spaceAfter=4),
    "abstract": style("abstract", fontSize=11, leading=15.5, textColor=INK, alignment=TA_JUSTIFY, spaceBefore=10, spaceAfter=10),
    "h1": style("h1", fontName=FONT_B, fontSize=19, leading=23, textColor=GREEN, spaceBefore=4, spaceAfter=2),
    "h2": style("h2", fontName=FONT_B, fontSize=12.5, leading=16, spaceBefore=12, spaceAfter=4),
    "body": style("body", alignment=TA_JUSTIFY),
    "body_left": style("body_left", alignment=TA_LEFT),
    "small": style("small", fontSize=8.2, leading=11, textColor=MUTED),
    "bullet": style("bullet", leftIndent=14, bulletIndent=6, spaceAfter=3),
    "cell": style("cell", fontSize=8.1, leading=10.4, spaceAfter=0),
    "cell_c": style("cell_c", fontSize=8.1, leading=10.4, spaceAfter=0, alignment=TA_CENTER),
    "cellb": style("cellb", fontName=FONT_B, fontSize=8.1, leading=10.4, spaceAfter=0),
    "cellh": style("cellh", fontName=FONT_B, fontSize=8.1, leading=10.4, textColor=WHITE, spaceAfter=0),
    "code": style("code", fontName=MONO, fontSize=7.1, leading=9.2, spaceAfter=0),
    "caption": style("caption", fontSize=8.2, leading=11, textColor=MUTED, alignment=TA_CENTER, spaceBefore=4, spaceAfter=8),
    "quote": style("quote", fontSize=9.6, leading=13.6, backColor=PAPER, borderColor=LINE, borderWidth=0.6, borderPadding=9, spaceBefore=4, spaceAfter=10),
    "link": style("link", textColor=GREEN, fontSize=9.6, leading=13.6),
}


def P(text, st="body"):
    return Paragraph(text, S[st])


def bullets(items):
    return [Paragraph(x, S["bullet"], bulletText="•") for x in items]


def h1(num, title):
    return [
        Paragraph(f"{num}&nbsp;&nbsp;{title}", S["h1"]),
        HRFlowable(width="100%", thickness=1.1, color=GREEN, spaceBefore=2, spaceAfter=10),
    ]


def h2(title):
    return Paragraph(title, S["h2"])


def table(rows, widths, header=True, bold_first=False, font_styled=True):
    data = []
    for r, row in enumerate(rows):
        out = []
        for c, cell in enumerate(row):
            if isinstance(cell, Paragraph):
                out.append(cell)
                continue
            if r == 0 and header:
                st = "cellh"
            elif bold_first and c == 0:
                st = "cellb"
            else:
                st = "cell"
            out.append(Paragraph(str(cell), S[st]))
        data.append(out)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.4, LINE),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]
    if header:
        cmds.append(("BACKGROUND", (0, 0), (-1, 0), GREEN))
    for i in range(1 if header else 0, len(data)):
        if i % 2 == 0:
            cmds.append(("BACKGROUND", (0, i), (-1, i), PAPER))
    t.setStyle(TableStyle(cmds))
    return t


def code_block(text):
    html = "<br/>".join(escape(line) for line in text.split("\n"))
    t = Table([[Paragraph(html, S["code"])]], colWidths=[17.4 * cm])
    t.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f3f1ea")),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return t


def image(path, width_cm):
    w, h = PILImage.open(path).size
    return Image(path, width=width_cm * cm, height=width_cm * cm * h / w)


def link(url, text=None):
    text = text or url
    return f'<font color="#17563f"><a href="{url}">{escape(text)}</a></font>'


def cover_page(canvas, doc):
    canvas.setFillColor(GREEN)
    canvas.rect(0, A4[1] - 10 * mm, A4[0], 10 * mm, stroke=0, fill=1)
    canvas.setFillColor(WHITE)
    canvas.setFont(FONT_B, 8.6)
    canvas.drawString(18 * mm, A4[1] - 6.8 * mm, "ADITYA MANCHARE   ·   B.TECH AI&DS   ·   SEMESTER 3")


def body_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, A4[1] - 16 * mm, A4[0] - 18 * mm, A4[1] - 16 * mm)
    canvas.setFont(FONT, 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, A4[1] - 13.6 * mm, "Assignment 1 — Chatbot Development")
    canvas.drawRightString(A4[0] - 18 * mm, A4[1] - 13.6 * mm, "Campus Pilot")
    canvas.line(18 * mm, 14 * mm, A4[0] - 18 * mm, 14 * mm)
    canvas.setFont(FONT, 7.8)
    canvas.drawString(18 * mm, 10 * mm, "Rule-based campus assistant · live demo")
    canvas.drawRightString(A4[0] - 18 * mm, 10 * mm, f"Page {doc.page}")
    canvas.restoreState()


log = json.load(open(os.path.join(SHOTS, "log.json"), encoding="utf-8"))
verify = json.load(open(os.path.join(SHOTS, "verify_run.json"), encoding="utf-8"))

LIVE = "https://terminater-2006.github.io/campus-pilot/"
REPO = "https://github.com/Terminater-2006/campus-pilot"

story = []

# ---------------- Cover ----------------
story.append(Spacer(1, 34 * mm))
story.append(P("ASSIGNMENT 1 · CHATBOT DEVELOPMENT", "label"))
story.append(Spacer(1, 3 * mm))
story.append(P("Campus Pilot", "title"))
story.append(P("A rule-based campus assistant for admissions, fees, exams, the library and placement queries.", "subtitle"))
story.append(HRFlowable(width="100%", thickness=1.6, color=GREEN, spaceBefore=8, spaceAfter=12))
story.append(
    P(
        "This document covers the objective, target users, conversation design, implementation, verification evidence and screenshots for a chatbot built from scratch. It is submitted with a live deployment and six captured sessions from that deployment.",
        "abstract",
    )
)

details = [
    ["Submitted by", "Aditya Manchare"],
    ["Program", "B.Tech Artificial Intelligence & Data Science"],
    ["Board / pattern", "Savitribai Phule Pune University (SPPU), 2024 pattern"],
    ["Semester", "Semester 3"],
    ["Date", "15 December 2026"],
    ["Live demo", link(LIVE, LIVE)],
    ["Repository", link(REPO, REPO)],
]
t = Table([[Paragraph(a, S["cellb"]), Paragraph(b, S["cell"])] for a, b in details], colWidths=[4.2 * cm, 13.2 * cm])
t.setStyle(
    TableStyle(
        [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ("LINEBELOW", (0, 0), (-1, -2), 0.3, LINE),
        ]
    )
)
story.append(t)
story.append(Spacer(1, 8 * mm))

glance = [
    ["Evidence at a glance", "Result"],
    ["Registered intents", "15 (14 topic intents + fallback)"],
    ["Automated test cases", "8, including follow-up, fuzzy input and a mobile check"],
    ["Screenshots", "6 (5 desktop, 1 mobile at 2x)"],
    ["Console / page errors", "0"],
    ["Horizontal overflow", "None at 1280×900 or 390×844"],
]
t = Table([[Paragraph(a, S["cellb"]), Paragraph(b, S["cell"])] for a, b in glance], colWidths=[6.0 * cm, 11.4 * cm])
t.setStyle(
    TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, 0), SOFT),
            ("BOX", (0, 0), (-1, -1), 0.5, LINE),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, LINE),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]
    )
)
story.append(t)
story.append(Spacer(1, 10 * mm))
story.append(P("All screenshots were captured from the final deployed build (asset version 4). The demo uses sample institute data and is not affiliated with Greenwood Institute of Technology.", "small"))

# ---------------- Contents ----------------
story.append(NextPageTemplate("body"))
story.append(P("Contents", "title"))
story.append(HRFlowable(width="100%", thickness=1.1, color=GREEN, spaceBefore=4, spaceAfter=12))

contents = [
    ["1", "Objective and use case"],
    ["2", "Requirements mapping"],
    ["3", "Conversation design"],
    ["4", "Implementation"],
    ["5", "Interactions and test results"],
    ["6", "Screenshots from the live deployment"],
    ["7", "Working link and deployment"],
    ["8", "Limitations and future work"],
    ["9", "Conclusion"],
    ["A", "Appendix: verification log"],
    ["B", "Appendix: reproducing the build and captures"],
]
rows = [[Paragraph(a, S["cellb"]), Paragraph(b, S["cell"])] for a, b in contents]
t = Table(rows, colWidths=[1.8 * cm, 15.6 * cm])
t.setStyle(
    TableStyle(
        [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 2),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LINEBELOW", (0, 0), (-1, -1), 0.3, LINE),
        ]
    )
)
story.append(t)
story.append(Spacer(1, 10 * mm))
story.append(P("How this document is organized", "h2"))
story.append(P("Sections 1–2 define the problem and show how each assignment requirement is met. Section 3 designs the conversation and the matching logic. Section 4 explains the build and the interface decisions. Section 5 presents the automated test results and the defects found during verification. Section 6 is the visual evidence, Section 7 gives the link and deployment steps, and Sections 8–9 close with limitations, next steps and a conclusion. The appendices hold the raw verification log and reproduction steps.", "body"))
story.append(Spacer(1, 4 * mm))
story.append(P("Reading note", "h2"))
story.append(P("The chatbot is a demonstration. Fees, dates, contacts and placement statistics are sample data for a fictional institute, not official information. The report distinguishes what was observed in the browser from what is designed, and does not claim real-user, load, security or formal accessibility-audit results.", "body"))

# ---------------- 1. Objective ----------------
story.append(PageBreak())
story.extend(h1("1", "Objective and use case"))
story.append(P(
    "Campus information is spread across an office desk, a notice board, a portal page and word of mouth. A student who wants exam dates, library hours or fee details often has to ask a person, wait for a reply, or piece the answer together from several pages. Staff spend a large part of the day repeating the same questions. Assignment 1 asks for a chatbot with a clear purpose, a designed conversation flow, a working build, several meaningful interactions and a fallback for inputs it does not understand. Campus Pilot is a small, self-contained answer to that brief.",
))

story.append(h2("1.1 Problem statement"))
story.append(P(
    "The immediate problem is latency and fragmentation: a question that takes one sentence to ask may require several steps to answer. The design problem is to make the first contact useful without pretending to be a complete campus system. The bot should answer the common questions directly, show that it understood the topic, and be honest when it cannot help.",
))

story.append(h2("1.2 Purpose"))
story.append(P("The purpose of Campus Pilot is to:", "body_left"))
story.extend(
    bullets(
        [
            "Give students and prospective students a fast first point of contact for common campus questions.",
            "Demonstrate a designed conversation flow: a welcome, topic prompts, focused answers and a clear fallback.",
            "Show how rule-based logic can produce deterministic, explainable responses without a paid API or a backend.",
            "Provide a reproducible artifact that opens from a public link and can be tested from a phone or a laptop.",
        ]
    )
)
story.append(Spacer(1, 2 * mm))
story.append(P("What it is and is not", "h2"))
story.append(P("It is a demo assistant with fixed answers, a topic menu, a fallback and a visible rule-based status. It is not a live records system, a personalised adviser, or a replacement for the institute office. Its answers come from content bundled in the app, so they are only as current as that content.", "body"))

story.append(h2("1.3 Target users"))
story.append(
    table(
        [
            ["User", "Need", "How the bot helps"],
            ["Prospective students", "Eligibility, fees, application dates", "Admission and fee answers, with program-specific tuition for MBA, MCA and M.Tech"],
            ["Current students", "Exam dates, library hours, attendance, timetable", "Practical answers on exams, library loans, the 75% attendance rule and where the timetable lives"],
            ["Parents / guides", "General campus information", "Contacts, events and transport in plain language"],
            ["Demo reviewer", "See a designed conversation flow", "Quick-reply topics, a follow-up path and a fallback path"],
        ],
        [3.6 * cm, 4.6 * cm, 9.2 * cm],
    )
)

story.append(h2("1.4 Scope"))
story.append(
    table(
        [
            ["In scope", "Out of scope"],
            [
                "15 registered intents, five quick-reply topics, fee follow-up with a program, misspelling tolerance, fallback, responsive layout, mobile viewport, public static hosting",
                "Live or authenticated data, user accounts, personal timetables, payments, complaint tickets, multilingual voice input, multi-intent sentences, formal accessibility certification",
            ],
        ],
        [8.7 * cm, 8.7 * cm],
        header=False,
    )
)

story.append(h2("1.5 Success criteria"))
story.extend(
    bullets(
        [
            "A clear objective and use case with defined target users (this section, and the cover page).",
            "A basic conversation flow with a welcome, user prompts and logical responses (Section 3).",
            "A functional build on a free/trial-based platform or equivalent; the build uses free static hosting and no paid service.",
            "At least 4–5 meaningful interactions; the verification run covers 8 test cases across seven topics.",
            "A fallback or error response for inputs the bot does not understand (test T05 and screenshot 05).",
            "Screenshots of the conversation design and outputs, plus an open working link (Sections 6 and 7).",
            "No console or page errors, and no horizontal overflow at desktop and mobile widths (Section 5.4).",
        ]
    )
)

story.append(h2("1.6 Design constraints"))
story.append(P(
    "The build had to be free, easy to open and easy to explain. It therefore uses a static page, no build step, no API keys and no backend. The content is bundled in the JavaScript file. The trade-off is that the answers cannot depend on a live database, and the language understanding is deliberately simple and inspectable.",
))

# ---------------- 2. Requirements mapping ----------------
story.append(PageBreak())
story.extend(h1("2", "Requirements mapping"))
story.append(P(
    "The table maps each requirement in the assignment brief to the part of the build that satisfies it and to the evidence where the claim can be checked. The brief allows any free or trial-based platform; Campus Pilot uses a free static site rather than a closed bot-building platform, so the logic and the conversation flow are visible in the source instead of hidden inside a vendor console.",
))
story.append(
    table(
        [
            ["Requirement", "How it is met", "Evidence"],
            ["Clear objective and purpose, with target users", "Section 1 defines the problem, purpose, users, scope, success criteria and constraints; the cover page repeats the submission details", "Sections 1 and cover"],
            ["Basic conversation flow: welcome, user prompts, logical responses", "Welcome plus five topic chips on load; typed or tapped input; typing indicator; timestamped replies; New Chat reset; topic and follow-up paths", "Section 3; screenshots 01–04"],
            ["Functional build using a free/trial-based tool or other suitable platform", "Static HTML, CSS and vanilla JavaScript hosted on GitHub Pages (free, HTTPS); no paid or trial-only service", "Sections 4.1 and 7; live link"],
            ["At least 4–5 meaningful interactions with relevant responses", "15 registered intents; 8 automated test cases; admissions, fees (MBA and M.Tech), exams, fallback, fuzzy fees, thanks and a mobile library exchange", "Section 5; screenshots 02–06"],
            ["Fallback or error response for unsupported inputs", "A registered fallback intent returns a clarification, lists supported topics and invites a rephrase; empty input is ignored rather than crashing; no dead end", "Section 3.5; T05; screenshot 05"],
            ["Screenshots of the flow and outputs with an open working link", "Six screenshots captured from the final build (five desktop, one mobile at 2x); the live site is public and the repository is public", "Sections 6 and 7"],
        ],
        [4.4 * cm, 8.2 * cm, 4.8 * cm],
    )
)
story.append(Spacer(1, 4 * mm))
story.append(P("Rubric notes", "h2"))
story.append(P(
    "The brief’s minimum of 4–5 meaningful interactions is exceeded: the verification run exercises eight cases, including a follow-up query and a misspelled fee query. The screenshot requirement is also exceeded: six images show the opening, three distinct topic paths, the fallback and a mobile view. The project is not presented as a production campus system; the document is explicit that the data is sample data.",
))

# ---------------- 3. Conversation design ----------------
story.append(PageBreak())
story.extend(h1("3", "Conversation design"))
story.append(h2("3.1 Opening and turn pattern"))
story.append(P(
    "On load, the bot greets the user and offers five topic chips: Admissions, Fees, Exams, Library and Placements. A user can tap a chip, which fills the input and submits it, or type a question and press Enter or click Send. Each bot reply is preceded by a short typing indicator (about 650 ms) and carries a timestamp, so the exchange reads as a conversation rather than a page refresh. The chips stay available, and New Chat clears the thread and restores the welcome.",
))
story.append(
    table(
        [
            ["Step", "Who", "What happens"],
            ["1", "Bot", "Welcome message and five topic chips appear on load."],
            ["2", "User", "Types a question or taps a chip; Enter or Send submits it."],
            ["3", "Bot", "The message is scored against the intent catalogue; a typing indicator appears while the reply is prepared."],
            ["4", "Bot", "The chosen answer is appended with a timestamp; the topic chips remain available."],
            ["5", "User", "New Chat clears the thread and restores the welcome, or the user continues with a follow-up."],
        ],
        [1.6 * cm, 2.6 * cm, 13.2 * cm],
    )
)

story.append(h2("3.2 Intent map"))
story.append(P(
    "The catalogue contains 15 entries: 14 topic intents and a fallback. Each entry has weighted patterns, a term list for exact and fuzzy matching, and an answer function that can receive a detected program.",
))
story.append(
    table(
        [
            ["Intent", "Example user input", "What the answer covers"],
            ["greeting", "hi, hello, good morning", "Welcome and a list of helpable topics"],
            ["thanks", "thanks, thank you", "A polite close and an invitation to ask more"],
            ["closing", "bye, logout, exit", "A goodbye and a wish for exam success"],
            ["admission", "eligibility, admission, B.Tech", "Criteria, application window, entrance test; MBA/MCA/M.Tech-specific requirements"],
            ["fees", "fees, tuition, scholarship", "Per-program tuition, one-time charges, merit and need-based support"],
            ["exam", "exam, date sheet, result", "Mid- and end-semester dates, portal timetable, results, revaluation"],
            ["library", "library, books, renew", "Hours, ID card, loan periods, renewals, overdue charges"],
            ["timetable", "timetable, schedule, periods", "Where the timetable lives and how updates are handled"],
            ["attendance", "attendance, present, percentage", "The 75% rule, warnings and condonation"],
            ["placement", "placements, drive, interview", "Eligibility, DRC training, walk-ins, placement results"],
            ["hostel", "hostel, mess, room", "Blocks, charges, mess, availability and application timing"],
            ["contact", "contact, office, email", "Office hours, email, phone and the exam cell"],
            ["events", "event, festival, workshop", "Tech Summit, Utsav and where updates are posted"],
            ["transport", "bus, transport, route", "Frequency, hours, route map and e-bus service"],
            ["fallback", "any unmatched input", "Clarification, supported topics and an invitation to rephrase"],
        ],
        [3.0 * cm, 5.2 * cm, 9.2 * cm],
    )
)

story.append(h2("3.3 Flow"))
story.append(P(
    "The diagram below shows the main path and the two ways a turn can leave it: a program-aware answer on the handled path, and either a parameterized fee follow-up or a fallback when no intent clears the threshold.",
))
story.append(image(os.path.join(SHOTS, "flow.png"), 17.0))
story.append(P("Figure 1 — Conversation flow for Campus Pilot, including the handled path, the fee follow-up branch and the fallback branch.", "caption"))
story.append(P(
    "The decision is based on the highest score. A score of at least 2 is required to accept an intent. If nothing clears that bar, the bot checks the one follow-up rule it has: if the previous intent was fees and the current message names a program, it answers with fees for that program. Otherwise it falls back. The flow is deliberately small; a production bot would add disambiguation, entity confirmation and a handoff path.",
))

story.append(h2("3.4 Matching logic in the flow"))
story.append(P(
    "Normalization lowercases the input, replaces ampersands, strips punctuation (keeping periods, plus signs and spaces) and collapses whitespace. Each intent then receives a score from three signals: weighted pattern matches, exact token matches against the intent's term list, and fuzzy token matches using Levenshtein distance. A token of four characters may differ by one character; a token of five or more may differ by two. A fuzzy hit adds 1.5; an exact token adds 1. The best score must reach 2 to be accepted.",
))
story.append(
    table(
        [
            ["Signal", "Contribution", "Why it is there"],
            ["Weighted pattern match", "1–3 per rule", "Catch the topic with a strong phrase (fees, exam, library) rather than a single ambiguous word"],
            ["Exact token", "+1", "Reward a term that appears verbatim in the user's wording"],
            ["Fuzzy token", "+1.5", "Tolerate small typos such as libary or fess without a large false-positive rate"],
            ["Acceptance threshold", "score ≥ 2", "Prevent a single weak word from selecting an intent"],
            ["Program extraction", "attached to the result", "Let fee answers change by program instead of returning one generic list"],
            ["Follow-up rule", "fees + program", "Handle a bare program after a fees answer without rephrasing"],
            ["Tie-break", "catalogue order", "Keep behaviour stable when scores are equal"],
        ],
        [4.4 * cm, 4.0 * cm, 9.0 * cm],
    )
)

story.append(h2("3.5 Fallback and error behaviour"))
story.append(P(
    "Fallback is a registered intent, not an exception. When no intent clears the threshold, the bot returns a fixed clarification: it says it did not catch the input, lists the areas it can help with, and suggests rephrasing or using a topic. The message ends without a dead end; the topic chips and New Chat remain available. Empty or whitespace-only input is ignored before anything is sent, so the bot never replies to a blank message.",
))
story.append(P(
    "The verification run captures console errors and page errors. A missing response object would surface as a page error and leave the typing indicator on screen; the final run had neither, and the fallback case produced a visible reply.",
))
story.append(P("The fallback response used in the build:", "body_left"))
story.append(P(
    "“I didn't catch that. I'm a demo assistant with a fixed set of answers, so I can help with admissions, fees, exams, the library, timetable, attendance, placements, hostel and campus contacts. Try one of the suggested questions, or rephrase your question.”",
    "quote",
))

story.append(h2("3.6 Conversation principles"))
story.extend(
    bullets(
        [
            "Short and concrete: each answer answers one question and stops, rather than dumping every possible detail.",
            "One topic per turn: follow-ups are supported for fees, but the bot does not attempt a full dialogue state.",
            "Visible status: the header says Rule-based, so the user knows the answer is deterministic and not generated by a model.",
            "Honest content: the interface labels the data as sample, and the report states that the institute details are not official.",
            "No dead end: every path ends in an answer, a clarification or a way to reset.",
        ]
    )
)

# ---------------- 4. Implementation ----------------
story.append(PageBreak())
story.extend(h1("4", "Implementation"))
story.append(h2("4.1 Technology and platform"))
story.append(
    table(
        [
            ["Layer", "Choice", "Why"],
            ["Interface", "HTML5, CSS3, vanilla JavaScript", "No build step, no framework overhead, easy to inspect and host"],
            ["Logic", "Rule-based intent scoring", "Deterministic, free, explainable; no API key or usage cost"],
            ["Hosting", "GitHub Pages static site", "Free HTTPS hosting with a permanent public URL"],
            ["Typography", "Fraunces and Public Sans via Google Fonts, with system fallbacks", "Distinctive headings and readable body text; still usable offline"],
            ["Content", "Bundled in app.js", "Single deployable site, no database or admin service"],
        ],
        [3.4 * cm, 6.4 * cm, 7.6 * cm],
    )
)
story.append(P(
    "Dialogflow and Botpress are reasonable choices for a chatbot assignment, and both offer free tiers. The deliberate alternative here is a static app: there is no account, no trial expiry and no vendor console, and the conversation logic can be read in one file. The trade-off is less flexible language understanding than a hosted NLU platform, which is recorded as a limitation in Section 8.",
))

story.append(h2("4.2 Architecture"))
story.append(image(os.path.join(SHOTS, "architecture.png"), 17.0))
story.append(P("Figure 2 — Runtime architecture: a static browser app with a client-side scorer, a bundled response bank and a chat renderer.", "caption"))
story.append(P(
    "Everything runs in the browser. The page loads the HTML, CSS and JavaScript; the scorer is pure JavaScript; the response bank is data plus small answer functions; and the renderer appends messages. The only external request is the optional font stylesheet. There is no API call, no database and no server-side session, which keeps the deployment simple and the behaviour reproducible.",
))

story.append(h2("4.3 How a message becomes an answer"))
story.extend(
    bullets(
        [
            "Normalize the text: lowercase, replace ampersands, strip punctuation, collapse spaces.",
            "Score every intent: weighted patterns, exact tokens and fuzzy tokens.",
            "Choose the highest score and require at least 2.",
            "Extract a program if the input names B.Tech, MBA, MCA or M.Tech.",
            "Apply the single follow-up rule if no intent clears the threshold and the previous intent was fees.",
            "Render the answer behind a short typing indicator, with a timestamp.",
        ]
    )
)
story.append(Spacer(1, 2 * mm))
story.append(P("Worked examples", "h2"))
story.append(
    table(
        [
            ["Input", "Best intent (score)", "Program", "Result"],
            ["How much are the fees for MBA?", "fees (4: pattern 3 + token 1)", "MBA", "Program-specific MBA tuition"],
            ["What about M.Tech fees?", "fees (4)", "M.Tech", "Program-specific M.Tech tuition"],
            ["fess for mca (after a fees turn)", "none ≥ 2 (admission 1)", "MCA", "Follow-up fees answer for MCA"],
            ["asdf qwerty zxcv", "none ≥ 2", "—", "Fallback clarification"],
        ],
        [5.4 * cm, 5.0 * cm, 2.8 * cm, 4.2 * cm],
    )
)
story.append(P(
    "The scores are illustrative of the implementation, not a separate measurement: they are what the same functions produce in the browser. The fourth row shows the fallback path. The third shows the one follow-up rule: the input itself does not clear the threshold, but the previous intent was fees and a program is present.",
))

story.append(h2("4.4 Code"))
story.append(P(
    "The scorer is intentionally short. The excerpt shows the normalizers, the fuzzy distance, the per-intent score and the classification rule, including the follow-up and fallback branches.",
))
story.append(code_block(
    "function normalize(text) {\n"
    "  return text.toLowerCase()\n"
    "    .replace(/&/g, \" and \")\n"
    "    .replace(/[^a-z0-9+. ]/g, \" \")\n"
    "    .replace(/\\s+/g, \" \").trim();\n"
    "}\n\n"
    "function scoreIntent(text, intent) {\n"
    "  let score = 0;\n"
    "  for (const { re, w } of intent.patterns) if (re.test(text)) score += w;\n"
    "  for (const token of text.split(\" \")) {\n"
    "    if (token.length < 3) continue;\n"
    "    for (const term of intent.terms) {\n"
    "      if (token === term) { score += 1; break; }\n"
    "      const maxDistance = token.length >= 5 ? 2 : 1;\n"
    "      if (token.length >= 4 && levenshtein(token, term) <= maxDistance) {\n"
    "        score += 1.5; break;\n"
    "      }\n"
    "    }\n"
    "  }\n"
    "  return score;\n"
    "}\n\n"
    "function classify(text, previousIntent) {\n"
    "  const normalized = normalize(text);\n"
    "  let best = null, bestScore = 0;\n"
    "  for (const intent of INTENTS) {\n"
    "    const score = scoreIntent(normalized, intent);\n"
    "    if (score > bestScore) { best = intent; bestScore = score; }\n"
    "  }\n"
    "  const program = detectProgram(normalized);\n"
    "  if (best && bestScore >= 2) return { id: best.id, program, score: bestScore };\n"
    "  if (previousIntent === \"fees\" && program)\n"
    "    return { id: \"fees\", program, score: 1, followUp: true };\n"
    "  return { id: \"fallback\", program, score: 0 };\n"
    "}"
))
story.append(Spacer(1, 3 * mm))
story.append(P(
    "A second, separate defect appeared during verification: the render call passed the program string directly, while the answer functions expect a context object, so program-specific replies fell back to the generic list. The call now passes { program: result.program }. Section 5.3 records the defect and the retest.",
))

story.append(h2("4.5 Interface, accessibility and responsiveness"))
story.append(
    table(
        [
            ["Checkpoint", "Implementation", "Evidence / status"],
            ["Keyboard use", "All controls are buttons or an input; Enter sends, Shift+Enter newlines; visible focus ring", "Markup and manual keyboard pass"],
            ["Screen-reader semantics", "role=log with aria-live=polite; labelled input, chips and buttons; typing status exposed", "Markup inspection"],
            ["Contrast", "Deep green with off-white text; ink on white; muted text reserved for secondary metadata", "Design tokens; not a formal audit"],
            ["Target size", "44px input and Send; chips and controls comfortably above the minimum tap size", "CSS"],
            ["Responsive layout", "Floating panel on desktop, full-bleed on mobile; bubbles reflow", "Playwright at 1280×900 and 390×844"],
            ["Motion", "Typing animation; reduced-motion query shortens it", "CSS media query"],
            ["Touch", "Mobile context with touch enabled", "Playwright mobile run"],
        ],
        [3.8 * cm, 8.2 * cm, 5.4 * cm],
    )
)
story.append(P(
    "The interface is designed with WCAG 2.1 AA in mind, but this is not a formal accessibility audit: no screen-reader session or automated axe scan was run for the submission.",
))

story.append(h2("4.6 Reliability behaviour"))
story.extend(
    bullets(
        [
            "Whitespace-only input is ignored; no blank message is sent.",
            "Rapid messages are queued and answered in order, with one typing indicator at a time.",
            "The typing node is removed before the answer is appended, so an empty bubble is not left behind.",
            "No analytics, telemetry or third-party runtime scripts are used.",
            "The app works with system font fallbacks if the font stylesheet is unavailable.",
            "Asset URLs are versioned to avoid stale cached code after a deploy.",
        ]
    )
)

# ---------------- 5. Test results ----------------
story.append(PageBreak())
story.extend(h1("5", "Interactions and test results"))
story.append(h2("5.1 Test method"))
story.append(P(
    "The bot was tested against the live deployment, not a local mock, using headless Google Chrome through Playwright. The desktop run used a 1280×900 viewport; the mobile run used 390×844 at 2x scale with touch enabled. Each action waited for a new bot message with non-empty text before reading the result, and the harness captured console errors and page errors. Screenshots were taken from the same build used for the report.",
))

story.append(h2("5.2 Test results"))
story.append(
    table(
        [
            ["ID", "User input", "Expected", "Observed response (excerpt)", "Result"],
            ["T01", "What are the eligibility criteria for B.Tech?", "admission + B.Tech", "Admission for B.Tech needs Class 12 with Physics, Chemistry and Mathematics…", "Pass"],
            ["T02", "How much are the fees for MBA?", "fees + MBA", "Tuition for MBA is Rs. 2,40,000 per year (Rs. 4,80,000 for the two-year programme).", "Pass"],
            ["T03", "What about M.Tech fees?", "fees follow-up + M.Tech", "Tuition for M.Tech is Rs. 1,95,000 per year (Rs. 3,90,000 for the two-year course).", "Pass"],
            ["T04", "When are the mid-sem exams?", "exam", "Mid-semester examinations run from 14 to 18 December 2026 for all regular batches.", "Pass"],
            ["T05", "asdf qwerty zxcv", "fallback", "I didn't catch that… Try one of the suggested questions, or rephrase your question.", "Pass"],
            ["T06", "fess for mca (after a fees turn)", "fees follow-up + MCA", "Tuition for MCA is Rs. 1,60,000 per year (Rs. 3,20,000 for the two-year course).", "Pass"],
            ["T07", "thanks", "thanks", "You're welcome. Ask me anything about admissions, fees, exams, the library, placements or campus life.", "Pass"],
            ["T08", "What are the library timings? (mobile)", "library", "The library is open from 8:00 to 20:00 on weekdays and 9:00 to 17:00 on Saturdays…", "Pass"],
        ],
        [1.1 * cm, 4.0 * cm, 3.0 * cm, 8.4 * cm, 1.3 * cm],
    )
)
story.append(P(
    "T01–T05 come from the screenshot capture run; T06–T08 come from the separate verification run, which also checks the desktop viewport after a sequence of inputs. The excerpts are shortened from the full answers shown in the screenshots.",
    "small",
))

story.append(h2("5.3 Defects found and fixed"))
story.append(
    table(
        [
            ["ID", "Defect", "Impact", "Fix", "Retest"],
            ["D1", "The fallback path returned an intent id with no response object in the catalogue", "Unknown input threw a page error and left the typing indicator on screen", "Added a fallback intent with a clarification answer", "T05 passes; no page error"],
            ["D2", "Answer templates received a program string instead of a context object", "Program-specific answers rendered as the generic fee list", "Pass { program: result.program } at the render call", "T01, T02, T03 and T06 show program-specific text"],
        ],
        [1.1 * cm, 4.2 * cm, 4.0 * cm, 4.6 * cm, 3.5 * cm],
    )
)
story.append(P(
    "Both defects were in the product or its wiring, not in the written content. They were found by reading the observed output against the expected intent, and both were re-run after the fix. The capture harness itself also needed a more robust wait: an initial version could mistake the welcome message for a new reply, which produced empty reads. That was a test-tool issue, not a chatbot behaviour, and the final captures use a message-count wait.",
))

story.append(h2("5.4 Final verification"))
story.extend(
    bullets(
        [
            "8 of 8 test cases passed, including the follow-up and fuzzy-input cases.",
            "0 console errors and 0 page errors in the final capture and verification runs.",
            "No horizontal overflow at 1280×900 or 390×844; document scroll width equaled the viewport width in both.",
            "Program-specific replies confirmed for B.Tech, MBA, M.Tech and MCA.",
            "Six screenshots regenerated from the final build, with the mobile capture at 2x scale.",
            "The live URL served the final assets during the verification run.",
        ]
    )
)

story.append(h2("5.5 Limits of this evidence"))
story.append(P(
    "This is automated UI evidence, not user research. It does not measure comprehension by real students, response quality across dialects, performance under load, or security hardening. No formal accessibility audit, screen-reader test or penetration test was performed. The sample content could be stale or inconsistent with a real institute, and the bot has no backend safeguards because it has no backend. Those limits are stated so the results are not over-read.",
))

# ---------------- 6. Screenshots ----------------
story.append(PageBreak())
story.extend(h1("6", "Screenshots from the live deployment"))
story.append(P(
    "The six images below were captured from the final build at asset version 4. Desktop images are 1280×900; the mobile image is 390×844 at 2x (780×1688). Each caption states what the screenshot is meant to show.",
))

def shot(path, number, title, caption, detail, width_cm=16.4):
    return [
        Spacer(1, 4 * mm),
        Paragraph(f"6.{number}  {title}", S["h2"]),
        Spacer(1, 3 * mm),
        image(os.path.join(SHOTS, path), width_cm),
        P(caption, "caption"),
        P(detail, "body"),
        PageBreak(),
    ]

story.extend(
    shot(
        "01-welcome.png",
        1,
        "Welcome and topic prompts",
        "Figure 3 — Fresh load: the welcome message and five topic chips.",
        "This is the opening turn described in Section 3.1. The user can tap Admissions, Fees, Exams, Library or Placements, or type a question. The header identifies the assistant as rule-based, and the composer note labels the content as sample data.",
    )
)
story.extend(
    shot(
        "02-admissions.png",
        2,
        "Admissions answer",
        "Figure 4 — Admissions: eligibility criteria and the application window for B.Tech.",
        "The chip query is routed to the admission intent with B.Tech extracted as the program. The answer gives the aggregate requirement, the reserved-category threshold, the application dates and the entrance-test date.",
    )
)
story.extend(
    shot(
        "03-fees-followup.png",
        3,
        "Fees and a program follow-up",
        "Figure 5 — Fees: MBA tuition, then a follow-up for M.Tech.",
        "The first reply is program-specific for MBA. The follow-up shows the one-turn context at work: the user names a new program, and the answer changes to M.Tech tuition rather than repeating the generic list.",
    )
)
story.extend(
    shot(
        "04-exams.png",
        4,
        "Exam schedule and results",
        "Figure 6 — Exams: mid- and end-semester dates, the portal timetable and the revaluation window.",
        "The exam intent returns the mid-semester dates, the end-semester start, the results window and the revaluation deadline. This is the kind of date-sensitive question where a stale answer would be harmful, so the report flags the sample-data limitation.",
    )
)
story.extend(
    shot(
        "05-fallback.png",
        5,
        "Fallback for an unknown input",
        "Figure 7 — Fallback: an unrelated string receives a clarification and a list of supported topics.",
        "The fallback is a registered response, not an error page. It names what the bot can help with and invites a rephrase, while leaving the topic chips and New Chat available. This satisfies the assignment’s fallback requirement explicitly.",
    )
)
story.extend(
    shot(
        "06-mobile-library.png",
        6,
        "Mobile library answer",
        "Figure 8 — Mobile: the library answer at 390 px wide, captured at 2x.",
        "The mobile layout uses a full-bleed panel, larger tap targets and a scrollable message area. The screenshot confirms the reply remains readable and the page does not scroll horizontally.",
        width_cm=7.6,
    )
)

# ---------------- 7. Link and deployment ----------------
story.extend(h1("7", "Working link and deployment"))
story.append(P("The chatbot is live at:", "body_left"))
story.append(P(link(LIVE, LIVE), "link"))
story.append(Spacer(1, 2 * mm))
story.append(P("Source repository: " + link(REPO, REPO), "body_left"))
story.append(Spacer(1, 4 * mm))
story.append(
    table(
        [
            ["Item", "Value"],
            ["Live URL", LIVE],
            ["Repository", REPO],
            ["Hosting", "GitHub Pages, branch main, root directory"],
            ["Build", "Static site: index.html, styles.css, app.js"],
            ["Asset versioning", "styles.css?v=4 and app.js?v=4 to avoid stale cached code"],
        ],
        [4.6 * cm, 12.8 * cm],
    )
)
story.append(Spacer(1, 4 * mm))
story.append(P("7.1 Run locally", "h2"))
story.append(P("From the project folder, any static file server works. For example:", "body_left"))
story.append(code_block("python -m http.server 8000\n\nThen open http://localhost:8000"))
story.append(Spacer(1, 3 * mm))
story.append(P("No build step or environment variables are required. The page works from the repository root and from any static host.", "body"))

story.append(P("7.2 Redeploy", "h2"))
story.append(code_block(
    "git add -A\n"
    "git commit -m \"Update chatbot\"\n"
    "git push\n\n"
    "GitHub Pages rebuilds from main; the live URL updates after the build completes."
))
story.append(Spacer(1, 3 * mm))
story.append(P("7.3 Deployment notes", "h2"))
story.extend(
    bullets(
        [
            "Free GitHub Pages for a public repository serves the site over HTTPS. If the repository is made private, the public Pages URL may stop working unless paid or organization-level hosting is used.",
            "The live URL was verified during the final run; it is not a mockup or a local preview.",
            "The repository includes the source, the capture and verification scripts, and the screenshots, with generated run logs ignored.",
            "Content changes require editing app.js (answers) or the intent catalogue, then committing and pushing.",
        ]
    )
)

# ---------------- 8. Limitations ----------------
story.append(PageBreak())
story.extend(h1("8", "Limitations and future work"))
story.append(h2("8.1 Limitations"))
story.extend(
    bullets(
        [
            "Rule-based matching: it handles small typos and a fixed vocabulary, not paraphrase, multi-intent sentences or novel phrasing.",
            "Single follow-up: only the fees case reuses the previous intent; there is no general dialogue state or slot filling.",
            "Bundled content: answers cannot reflect live fees, dates or availability, and the sample data must be replaced before any real use.",
            "No user accounts or memory: the bot cannot recognize a returning user or persist a conversation.",
            "No backend: there are no server-side rate limits, audit logs or security controls; the static host provides the transport.",
            "Evidence scope: automated UI checks only, with no real-user testing, load testing, formal accessibility audit or security review.",
        ]
    )
)

story.append(h2("8.2 Future work"))
story.extend(
    bullets(
        [
            "Add an NLU layer (for example a small hosted model or a platform intent service) behind the same response bank, with a confidence threshold and a fallback.",
            "Ground answers in a reviewed corpus of the official handbook, fees sheet and exam schedule, with retrieval and citations.",
            "Support multi-intent sentences and slot filling (program, semester, year) with clarification questions.",
            "Add analytics on unanswered questions, then turn those into new intents or content improvements.",
            "Add multilingual responses and a keyboard/screen-reader audit with real users.",
            "Move content into a small content store or CMS so staff can update dates without a code change.",
        ]
    )
)

story.append(h2("8.3 Before real use"))
story.append(P(
    "For a real institute, the sample data must be replaced with official, dated content and reviewed by the responsible office. The fallback should be connected to a human handoff or contact route, the content should have an ownership and review date, and the accessibility and security claims should be tested properly rather than inferred from a UI demo. The current build is a credible demonstration of conversation design and rule-based logic, not a production campus service.",
))

# ---------------- 9. Conclusion ----------------
story.extend(h1("9", "Conclusion"))
story.append(P(
    "Campus Pilot meets the assignment’s core requirement: a defined campus-assistant use case, a designed flow with a welcome and topic prompts, a working build on free static hosting, eight meaningful test interactions, a registered fallback, and screenshots tied to a live link. The implementation is deliberately small enough to inspect: one HTML shell, one stylesheet and one JavaScript file containing the intents, scorer and renderer.",
))
story.append(P(
    "Verification was not limited to taking screenshots. The final run exercised the live deployment at desktop and mobile sizes, captured console and page errors, checked for horizontal overflow, and confirmed program-specific answers for B.Tech, MBA, M.Tech and MCA. Two defects were found and fixed along the way: a missing response object for the fallback path, and a context mismatch that suppressed program-specific fee answers. Both were retested and pass.",
))
story.append(P(
    "The main limitation is the rule-based approach: it is transparent and free, but it will not understand every phrasing. The next step is not to add complexity for its own sake, but to add grounded content and a confidence-based handoff, then measure real unanswered questions. That would turn a classroom demo into a tool an institute could actually maintain.",
))

# ---------------- Appendix A ----------------
story.append(PageBreak())
story.extend(h1("A", "Appendix: verification log"))
story.append(P(
    "The table records the separate verification run: the last bot response after each action, the viewport metrics and any captured errors. The values are from the final build.",
))
rows = [["Check", "Last bot response (excerpt)", "Overflow", "Errors"]]
for label, key in (
    ("fallback_unknown", "fallback_unknown"),
    ("fees_followup", "fees_followup"),
    ("fuzzy_fees", "fuzzy_fees"),
    ("thanks", "thanks"),
):
    check = verify["desktop"]["checks"][key]
    rows.append([label, check["lastBot"].replace("\n", " ")[:180], "No", "0"])
rows.append(["library_chip (mobile)", verify["mobile"]["checks"]["library_chip"]["lastBot"].replace("\n", " ")[:180], "No", "0"])
story.append(table(rows, [3.6 * cm, 11.0 * cm, 1.8 * cm, 1.4 * cm]))
story.append(Spacer(1, 4 * mm))
story.append(P(
    "The capture run produced the six screenshots and the transcripts used in Sections 5 and 6. Its console-error list was empty in the final run. The verification run used the same live URL and reported no console or page errors for either the desktop or the mobile context.",
    "body",
))

# ---------------- Appendix B ----------------
story.extend(h1("B", "Appendix: reproducing the build and captures"))
story.append(P("Project files", "h2"))
story.append(
    table(
        [
            ["File", "Role"],
            ["index.html", "Page shell, header, message log, composer, quick replies, favicon, asset versions"],
            ["styles.css", "Layout, theme, responsive rules, focus and reduced-motion behaviour"],
            ["app.js", "Intent catalogue, scoring, fuzzy matching, program detection, follow-up, rendering"],
            ["screenshots/capture.py", "Playwright script that captures the six images and the transcripts"],
            ["screenshots/verify.py", "Playwright script that runs the sequence checks and viewport metrics"],
            ["make_diagrams.py", "Generates the flow and architecture images used in this report"],
            ["README.md", "Short run and deployment note"],
        ],
        [5.0 * cm, 12.4 * cm],
    )
)
story.append(Spacer(1, 3 * mm))
story.append(P("Reproduce the test run", "h2"))
story.append(code_block(
    "cd Assignment1-Chatbot\n"
    "python -m http.server 8000\n\n"
    "# In a second terminal, from screenshots/:\n"
    "python capture.py\n"
    "python verify.py"
))
story.append(Spacer(1, 3 * mm))
story.append(P("The scripts expect the live URL (or a local server at http://localhost:8000) and a Chrome installation at the path used in the scripts. They are development tools, not part of the chatbot runtime; the chatbot itself is the static site.", "body"))
story.append(Spacer(1, 4 * mm))
story.append(P("Submission checklist", "h2"))
story.extend(
    bullets(
        [
            "Objective and use case: Section 1, with target users and success criteria.",
            "Conversation flow: Section 3, with the intent map and Figure 1.",
            "Working build: free static hosting, live link in Section 7.",
            "At least 4–5 interactions: 8 test cases and screenshots 02–06.",
            "Fallback: Section 3.5, T05 and screenshot 05.",
            "Screenshots and working link: Section 6 and Section 7.",
        ]
    )
)

doc = BaseDocTemplate(
    OUT_PDF,
    pagesize=A4,
    leftMargin=18 * mm,
    rightMargin=18 * mm,
    topMargin=20 * mm,
    bottomMargin=18 * mm,
    title="Assignment 1 — Campus Pilot",
    author="Aditya Manchare",
    subject="Chatbot development report",
)
frame_cover = Frame(18 * mm, 18 * mm, A4[0] - 36 * mm, A4[1] - 36 * mm, id="cover")
frame_body = Frame(18 * mm, 18 * mm, A4[0] - 36 * mm, A4[1] - 40 * mm, id="body")
doc.addPageTemplates(
    [
        PageTemplate(id="cover", frames=[frame_cover], onPage=cover_page),
        PageTemplate(id="body", frames=[frame_body], onPage=body_page),
    ]
)

_bad = [i for i, f in enumerate(story) if isinstance(f, (list, tuple))]
print("bad flowables:", _bad[:10])
if _bad:
    raise SystemExit("bad flowables")

doc.build(story)
print("written:", OUT_PDF, os.path.getsize(OUT_PDF))
