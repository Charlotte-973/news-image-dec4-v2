#!/usr/bin/env python3
"""Build the news image for make.fun's news-image-20261204 bounty.

Draws a 1024x1024 PNG news front page for Friday 4 December 2026 with
Pillow + DejaVu fonts (build-time tools only; the submitted entry program
is main.py, which copies the image this script produces).

Stories are real, reported on 4 Dec 2026 (verified via news search):
 1. India: Parliament passes women's reservation bills (132nd Amendment
    Bill + Delimitation Bill; Rajya Sabha 177-65).
 2. UAE withdraws from the Sudan Quad mediation group.
 3. Nvidia CEO Jensen Huang grilled by the US Senate over chips
    smuggled to China.
 4. Pentagon confirms China tested an anti-satellite weapon in
    low-Earth orbit.
 5. UN appeals for $2.8bn to fight hunger in the Horn of Africa.
 Ticker: 5.5 quake in Turkey's Corum province; strongest El Nino on
    record set to peak Dec-Jan (UN); Gukesh draws Game 7 of the World
    Chess Championship in Geneva.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

BG = (14, 26, 43)
PANEL = (22, 38, 60)
PANEL_LINE = (42, 63, 92)
WHITE = (245, 247, 250)
MUTED = (185, 196, 212)
RED = (212, 43, 43)
GOLD = (232, 185, 60)
TEAL = (43, 178, 163)
AMBER = (232, 160, 60)
BLUE = (74, 144, 226)
GREEN = (88, 178, 90)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)


def wrap(d, text, f, max_w):
    """Greedy word wrap; returns a list of lines fitting max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(d, x, y, lines, f, fill, leading):
    for line in lines:
        d.text((x, y), line, font=f, fill=fill)
        y += leading
    return y


def globe(d, cx, cy, r, color, width=4):
    """Simple globe: circle + meridian ellipse + equator line."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=color, width=width)
    d.ellipse([cx - r // 2, cy - r, cx + r // 2, cy + r], outline=color, width=width)
    d.line([cx - r, cy, cx + r, cy], fill=color, width=width)


def parliament(d, x, y, w, h, color):
    """Simple parliament building: pediment + columns + base."""
    d.polygon([(x, y + h // 4), (x + w // 2, y), (x + w, y + h // 4)], fill=color)
    d.rectangle([x, y + h // 4, x + w, y + h // 4 + 8], fill=color)
    col_w, gap = 14, (w - 5 * 14) // 4
    for i in range(5):
        cx = x + i * (col_w + gap)
        d.rectangle([cx, y + h // 4 + 12, cx + col_w, y + h - 16], fill=color)
    d.rectangle([x, y + h - 14, x + w, y + h], fill=color)


def tag(d, x, y, text, color):
    f = SANS_B(21)
    tw = d.textlength(text, font=f)
    d.rounded_rectangle([x, y, x + tw + 22, y + 34], radius=6, fill=color)
    d.text((x + 11, y + 5), text, font=f, fill=WHITE)
    return tw + 22


def build(out_path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.text((36, 30), "THE WORLD TODAY", font=SERIF_B(60), fill=WHITE)
    globe(d, 930, 66, 34, GOLD, width=5)
    d.text((36, 108), "FRIDAY  ·  4 DECEMBER 2026", font=SANS_B(27), fill=GOLD)
    d.line([36, 156, 988, 156], fill=GOLD, width=3)

    # ---- Lead story: India ----------------------------------------------
    d.rounded_rectangle([36, 176, 988, 448], radius=10, fill=PANEL,
                        outline=PANEL_LINE, width=2)
    d.rectangle([36, 176, 44, 448], fill=RED)
    tag(d, 60, 196, "INDIA  ·  POLITICS", RED)
    head = wrap(d, "Parliament passes women's reservation bills",
                SERIF_B(42), 700)
    draw_text_block(d, 60, 244, head, SERIF_B(42), WHITE, 52)
    summ = wrap(d, "Both houses clear the Constitution (132nd Amendment) "
                   "Bill and the Delimitation Bill; the Rajya Sabha "
                   "votes 177-65.", SANS(24), 700)
    draw_text_block(d, 60, 244 + len(head) * 52 + 8, summ, SANS(24), MUTED, 29)
    parliament(d, 800, 250, 150, 130, GOLD)

    # ---- 2x2 grid --------------------------------------------------------
    stories = [
        ("SUDAN  ·  DIPLOMACY", TEAL, "UAE quits Sudan Quad",
         "Abu Dhabi leaves the mediation group over how to reach peace."),
        ("USA  ·  TECH", AMBER, "Nvidia chief grilled in Senate",
         "Jensen Huang faces senators over chips smuggled to China."),
        ("SPACE  ·  DEFENCE", BLUE, "China tested anti-satellite weapon",
         "Pentagon confirms a test in low-Earth orbit."),
        ("AFRICA  ·  AID", GREEN, "UN seeks $2.8bn to fight hunger",
         "Appeal to tackle famine risk in the Horn of Africa."),
    ]
    cell_w, cell_h, gap = 466, 204, 16
    for i, (kicker, color, headline, summary) in enumerate(stories):
        x = 36 + (i % 2) * (cell_w + gap)
        y = 464 + (i // 2) * (cell_h + gap)
        d.rounded_rectangle([x, y, x + cell_w, y + cell_h], radius=10,
                            fill=PANEL, outline=PANEL_LINE, width=2)
        d.rectangle([x, y, x + 8, y + cell_h], fill=color)
        tag(d, x + 24, y + 14, kicker, color)
        hl = wrap(d, headline, SANS_B(29), cell_w - 48)
        draw_text_block(d, x + 24, y + 56, hl, SANS_B(29), WHITE, 36)
        sm = wrap(d, summary, SANS(21), cell_w - 48)
        draw_text_block(d, x + 24, y + 56 + len(hl) * 36 + 6, sm,
                        SANS(21), MUTED, 27)

    # ---- Footer ticker ----------------------------------------------------
    d.line([36, 904, 988, 904], fill=PANEL_LINE, width=2)
    d.text((36, 920), "ALSO TODAY", font=SANS_B(20), fill=GOLD)
    ticker = ("5.5 quake hits Turkey's Corum province  ·  Strongest El Nino "
              "on record set to peak, UN says  ·  Gukesh draws Game 7 of the "
              "World Chess Championship")
    tl = wrap(d, ticker, SANS(20), 952)
    draw_text_block(d, 36, 946, tl, SANS(20), MUTED, 26)

    img.save(out_path, "PNG")
    return out_path


if __name__ == "__main__":
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    build(out)
    print("wrote", out, os.path.getsize(out), "bytes")
