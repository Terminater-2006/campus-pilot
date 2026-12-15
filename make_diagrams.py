import json
import os
from PIL import Image, ImageDraw, ImageFont

OUT = r"C:/Users/ADITYA MANCHARE/Assignment1-Chatbot/screenshots"
FONT_BOLD = "C:/Windows/Fonts/calibrib.ttf"
FONT_REG = "C:/Windows/Fonts/calibri.ttf"

PAPER = (251, 250, 246)
INK = (28, 27, 23)
GREEN = (23, 86, 63)
SOFT = (228, 233, 225)
MUTED = (99, 96, 86)
LINE = (215, 210, 196)


def font(path, size):
    return ImageFont.truetype(path, size)


def box(draw, x, y, w, h, title, sub="", fill=(255, 255, 255), stroke=GREEN, color=INK, title_size=27, sub_size=19):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=18, fill=fill, outline=stroke, width=3)
    if sub:
        draw.text((x + w / 2, y + h / 2 - 22), title, font=font(FONT_BOLD, title_size), fill=color, anchor="mm")
        draw.text((x + w / 2, y + h / 2 + 24), sub, font=font(FONT_REG, sub_size), fill=MUTED, anchor="mm")
    else:
        draw.text((x + w / 2, y + h / 2), title, font=font(FONT_BOLD, title_size), fill=color, anchor="mm")


def arrow(draw, x1, y1, x2, y2, label=None, color=GREEN):
    draw.line([x1, y1, x2, y2], fill=color, width=4)
    import math

    angle = math.atan2(y2 - y1, x2 - x1)
    head = 16
    p1 = (x2 - head * math.cos(angle - 0.4), y2 - head * math.sin(angle - 0.4))
    p2 = (x2 - head * math.cos(angle + 0.4), y2 - head * math.sin(angle + 0.4))
    draw.polygon([(x2, y2), p1, p2], fill=color)
    if label:
        draw.text((x1 + (x2 - x1) / 2 + 10, y1 + (y2 - y1) / 2 - 24), label, font=font(FONT_BOLD, 21), fill=color, anchor="mm")


def flow():
    W, H = 2000, 1420
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.text((90, 60), "Conversation flow", font=font(FONT_BOLD, 46), fill=INK)
    d.text((92, 125), "Campus Pilot turns one user message into one deterministic reply.", font=font(FONT_REG, 27), fill=MUTED)

    box(d, 700, 210, 600, 110, "Start: user opens Campus Pilot")
    box(d, 700, 370, 600, 110, "Welcome message + topic chips")
    box(d, 700, 530, 600, 110, "User sends a message")
    box(d, 700, 690, 600, 150, "Score every intent", "keyword patterns + token hits + Levenshtein fuzzy match", title_size=30)

    arrow(d, 1000, 320, 1000, 370)
    arrow(d, 1000, 480, 1000, 530)
    arrow(d, 1000, 640, 1000, 690)

    diamond = [(1000, 880), (1330, 980), (1000, 1080), (670, 980)]
    d.polygon(diamond, fill=(255, 255, 255), outline=GREEN, width=4)
    d.text((1000, 960), "Best score", font=font(FONT_BOLD, 30), fill=INK, anchor="mm")
    d.text((1000, 1010), ">= 2 ?", font=font(FONT_BOLD, 30), fill=GREEN, anchor="mm")

    arrow(d, 1330, 980, 1560, 980, "yes")
    box(d, 1560, 900, 380, 160, "Program detected?", "B.Tech, MBA, MCA or M.Tech changes the answer", title_size=28)

    arrow(d, 1750, 1060, 1750, 1180)
    box(d, 1560, 1180, 380, 120, "Show reply", "program-specific answer + timestamp", title_size=30)
    arrow(d, 1750, 1300, 1750, 1350)
    box(d, 1560, 1350, 380, 60, "End", "", fill=SOFT, title_size=26)

    arrow(d, 670, 980, 430, 980, "no")
    box(d, 60, 880, 350, 200, "Last intent = fees?", "and a program is present?", title_size=27)

    arrow(d, 235, 880, 235, 1120, "yes")
    box(d, 60, 1120, 350, 130, "Parameterized reply", "fees for the newly named program", title_size=27)
    arrow(d, 235, 1250, 235, 1330)
    box(d, 60, 1330, 350, 60, "End", "", fill=SOFT, title_size=26)

    arrow(d, 410, 980, 410, 1120)
    box(d, 240, 1120, 360, 170, "Fallback reply", "fixed message + suggested topics", title_size=30)
    arrow(d, 420, 1290, 420, 1350)
    box(d, 240, 1350, 360, 60, "End", "", fill=SOFT, title_size=26)

    img.save(os.path.join(OUT, "flow.png"))


def architecture():
    W, H = 2000, 620
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.text((90, 50), "Runtime architecture", font=font(FONT_BOLD, 42), fill=INK)
    d.text((92, 112), "Static browser app. No backend, no API keys, no third-party scripts except fonts.", font=font(FONT_REG, 25), fill=MUTED)

    y = 240
    w, h = 380, 190
    xs = [90, 560, 1030, 1500]
    titles = [
        ("Browser", "HTML, CSS and vanilla JS\nrender the chat and form"),
        ("Intent scorer", "Patterns, token hits,\nLevenshtein fuzzy match"),
        ("Response bank", "15 intents, program-aware\nanswers, fallback"),
        ("Chat UI", "Typing indicator,\ntimestamps, quick replies"),
    ]
    for x, (t, s) in zip(xs, titles):
        box(d, x, y, w, h, t, s, title_size=31, sub_size=21)
    for x1, x2 in [(xs[0] + w, xs[1]), (xs[1] + w, xs[2]), (xs[2] + w, xs[3])]:
        arrow(d, x1 + 20, y + h / 2, x2 - 20, y + h / 2)

    box(d, 560, 480, 380, 90, "Fallback + suggestions", "", fill=SOFT, title_size=26)
    arrow(d, 750, 430, 750, 480)
    box(d, 1030, 480, 380, 90, "Program context", "", fill=SOFT, title_size=26)
    arrow(d, 1220, 430, 1220, 480)
    img.save(os.path.join(OUT, "architecture.png"))


if __name__ == "__main__":
    flow()
    architecture()
    print("diagrams written")
