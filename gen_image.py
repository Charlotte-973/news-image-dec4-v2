#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026 as a 1024x1024 PNG.

Deterministic: fixed text, fixed geometry, fixed colours, no randomness,
no clock, no network. Run it twice and the bytes are identical.
Only Pillow and the DejaVu fonts shipped on this machine are used.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = Path(__file__).resolve().parent / "entry.png"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

INK = (18, 18, 20)
PAPER = (247, 242, 231)
BG = (13, 19, 28)
RED = (178, 32, 44)
GOLD = (201, 138, 20)
BLUE = (31, 93, 140)
TEAL = (15, 118, 110)
PURPLE = (98, 66, 138)
BROWN = (146, 64, 32)
TICKER_BG = (10, 14, 22)
TICKER_FG = (232, 226, 208)
TICKER_GOLD = (232, 178, 62)


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


TITLE_F = font("DejaVuSerif-Bold.ttf", 60)
DATE_F = font("DejaVuSans-Bold.ttf", 20)
SMALL_B = font("DejaVuSans-Bold.ttf", 15)
KICK_F = font("DejaVuSans-Bold.ttf", 19)
LEAD_HEAD_F = font("DejaVuSerif-Bold.ttf", 37)
LEAD_BODY_F = font("DejaVuSans.ttf", 19)
GRID_HEAD_F = font("DejaVuSerif-Bold.ttf", 24)
GRID_BODY_F = font("DejaVuSans.ttf", 15)
TICK_F = font("DejaVuSans.ttf", 17)
TICK_B = font("DejaVuSans-Bold.ttf", 17)
CAP_F = font("DejaVuSans.ttf", 13)


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def panel(draw, x0, y0, x1, y1, bar):
    draw.rectangle([x0, y0, x1, y1], fill=PAPER, outline=INK, width=2)
    draw.rectangle([x0 + 2, y0 + 2, x1 - 2, y0 + 9], fill=bar)


def story(draw, x0, y0, x1, y1, bar, kicker, head, body, head_size=24):
    panel(draw, x0, y0, x1, y1, bar)
    pad = 16
    tx = x0 + pad
    tw = x1 - x0 - 2 * pad
    y = y0 + 20
    draw.text((tx, y), kicker, font=KICK_F, fill=bar)
    y += 30
    hf = GRID_HEAD_F if head_size == 24 else font("DejaVuSerif-Bold.ttf", head_size)
    head_lines = wrap(head, hf, tw)[:3]
    y = text_block(draw, tx, y, head_lines, hf, INK, head_size + 7)
    y += 6
    # Never let the body run past the panel: clamp to the lines that fit.
    avail = y1 - 10 - y
    max_lines = max(1, avail // 20)
    body_lines = wrap(body, GRID_BODY_F, tw)[:max_lines]
    text_block(draw, tx, y, body_lines, GRID_BODY_F, (52, 52, 54), 20)


def skyline(draw, x0, y0, x1, y1):
    """Flat dusk skyline with a blast over a shopping mall. All fixed shapes."""
    import math
    draw.rectangle([x0, y0, x1, y1], fill=(51, 65, 92))
    draw.rectangle([x0, y0 + 118, x1, y1], fill=(217, 108, 51))
    draw.rectangle([x0, y0 + 158, x1, y1], fill=(26, 34, 48))
    # Distant towers.
    for bx, bw, bh in [(8, 44, 150), (62, 30, 190), (102, 52, 130),
                       (168, 36, 175), (214, 46, 120), (272, 34, 160)]:
        draw.rectangle([x0 + bx, y1 - bh, x0 + bx + bw, y1], fill=(16, 22, 34))
    # Lit windows, fixed positions.
    for wx, wy in [(16, 96), (30, 130), (70, 70), (112, 90), (126, 130),
                   (176, 80), (196, 120), (222, 100), (280, 90), (296, 130)]:
        draw.rectangle([x0 + wx, y0 + wy, x0 + wx + 7, y0 + wy + 9],
                       fill=(245, 197, 66))
    # The mall: low wide block with a glass front.
    mx0, my0, mx1, my1 = x0 + 30, y1 - 118, x1 - 30, y1 - 8
    draw.rectangle([mx0, my0, mx1, my1], fill=(107, 114, 128))
    draw.rectangle([mx0, my0, mx1, my0 + 12], fill=(70, 78, 94))
    for gx in range(mx0 + 12, mx1 - 12, 34):
        draw.rectangle([gx, my0 + 24, gx + 20, my1 - 12], fill=(186, 214, 232))
    # Blast starburst above the mall roof.
    cx, cy = (mx0 + mx1) // 2, my0 - 42
    star = []
    for i in range(16):
        ang = 3.14159265 * i / 8.0
        r = 58 if i % 2 == 0 else 24
        star.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(star, fill=(245, 158, 11))
    draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(239, 68, 68))
    draw.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=(253, 224, 71))
    # Smoke puffs drifting up, fixed circles.
    for sx, sy, sr in [(cx - 78, cy - 58, 20), (cx - 58, cy - 84, 15),
                       (cx + 72, cy - 62, 18), (cx + 52, cy - 90, 13)]:
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(120, 124, 132))


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------------
    d.rectangle([16, 16, 1008, 132], fill=PAPER, outline=INK, width=2)
    d.line([24, 26, 1000, 26], fill=INK, width=2)
    d.line([24, 122, 1000, 122], fill=INK, width=2)
    title = "THE WORLD TODAY"
    tw = TITLE_F.getlength(title)
    d.text(((W - tw) / 2, 34), title, font=TITLE_F, fill=INK)
    d.text((32, 96), "EST. 2026", font=SMALL_B, fill=(90, 90, 92))
    date = "FRIDAY  ·  4 DECEMBER 2026"
    dw = DATE_F.getlength(date)
    d.text(((W - dw) / 2, 96), date, font=DATE_F, fill=RED)
    ed = "WORLD EDITION"
    d.text((1008 - 32 - SMALL_B.getlength(ed), 96), ed, font=SMALL_B,
           fill=(90, 90, 92))

    # ---- Lead story -----------------------------------------------------
    lx0, ly0, lx1, ly1 = 16, 144, 1008, 516
    d.rectangle([lx0, ly0, lx1, ly1], fill=PAPER, outline=INK, width=2)
    d.text((40, 162), "WAR IN UKRAINE  —  KYIV", font=KICK_F, fill=RED)
    head = "Russian strike hits Kyiv shopping centre as bombing enters third day"
    y = text_block(d, 40, 196, wrap(head, LEAD_HEAD_F, 560), LEAD_HEAD_F,
                   INK, 45)
    body = ("KYIV — At least five people were killed and dozens wounded "
            "when a strike hit the roof of the Oasis mall in the Obolon "
            "district on Thursday morning. Two more malls were hit, and "
            "Kyiv declared Friday a day of mourning after 13 people were "
            "killed in the capital in two days of attacks.")
    text_block(d, 40, y + 10, wrap(body, LEAD_BODY_F, 560), LEAD_BODY_F,
               (52, 52, 54), 26)
    skyline(d, 640, 160, 984, 472)
    d.text((640, 480), "ILLUSTRATION — THE OASIS MALL, KYIV", font=CAP_F,
           fill=(90, 90, 92))

    # ---- Grid row 1: three stories --------------------------------------
    story(d, 16, 528, 336, 724, GOLD, "INDIA",
          "Women's quota bills pass Parliament",
          "Rajya Sabha passed the package 177–65, tying a 33% quota to "
          "delimitation.")
    story(d, 344, 528, 664, 724, BLUE, "TECHNOLOGY",
          "Senate grills Nvidia chief on China chips",
          "Huang admitted he now believes Nvidia chips were smuggled "
          "into China, after years of denials.")
    story(d, 672, 528, 1008, 724, TEAL, "SUDAN",
          "UAE quits Sudan mediation Quad",
          "Abu Dhabi left at once over splits on a ceasefire and "
          "civilian rule. Three members remain.")

    # ---- Grid row 2: two stories ----------------------------------------
    story(d, 16, 736, 504, 908, PURPLE, "SPACE",
          "Pentagon confirms China tested a space weapon",
          "China recently tested an orbiting weapon able to strike a "
          "satellite, the Pentagon said. No debris was left.",
          head_size=26)
    story(d, 512, 736, 1008, 908, BROWN, "HUNGER",
          "UN warns of famine in the Horn of Africa",
          "Guterres said famine signs are “flashing red” across Somalia, "
          "South Sudan and Sudan, and appealed for $2.8bn.",
          head_size=26)

    # ---- Ticker ---------------------------------------------------------
    d.rectangle([16, 920, 1008, 1008], fill=TICKER_BG, outline=GOLD, width=2)
    d.text((32, 934), "THE DAY IN BRIEF", font=TICK_B, fill=TICKER_GOLD)
    tick1 = ("TURKEY: 5.5 quake hits Corum, felt in Ankara  •  "
             "CLIMATE: Record El Niño to peak in Dec–Jan")
    tick2 = ("CHESS: Gukesh draws Game 8; Sindarov leads 5–3  •  "
             "SENEGAL: 200+ migrants missing at sea")
    d.text((32, 960), tick1, font=TICK_F, fill=TICKER_FG)
    d.text((32, 982), tick2, font=TICK_F, fill=TICKER_FG)

    img.save(OUT, format="PNG")
    print(f"wrote {OUT} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
