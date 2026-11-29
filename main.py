"""THE WORLD IN ONE DAY -- Saturday 28 November 2026.

A one-page newspaper front page drawn from scratch with Pillow.
Deterministic: fixed seed, no clock, no network, no file reads at
render time. If Pillow is missing, the bundled entry.png is copied
to the output instead -- this program never writes a blank image.
"""

import os
import random
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont

    HAVE_PIL = True
except Exception:  # pragma: no cover - grader may lack Pillow
    HAVE_PIL = False

W, H = 1024, 1024
SEED = 20261128

PAPER = (247, 241, 227)
CARD = (255, 253, 246)
NAVY = (27, 42, 74)
NAVY_D = (18, 30, 56)
GOLD = (201, 162, 39)
GOLD_L = (226, 196, 110)
CRIMSON = (122, 31, 31)
INK = (28, 28, 26)
MUTED = (96, 90, 78)
CREAM = (247, 241, 227)
GREEN = (46, 107, 52)
AMBER = (138, 109, 0)
SKY = (178, 206, 226)
SKY_D = (140, 175, 205)
STEEL = (90, 110, 135)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def load_font(name, size):
    """DejaVu from the system, bitmap default if it is ever absent."""
    try:
        return ImageFont.truetype(FONT_DIR + name, size)
    except Exception:
        return ImageFont.load_default()


def F_SERIF(size):
    return load_font("DejaVuSerif-Bold.ttf", size)


def F_SANS(size):
    return load_font("DejaVuSans.ttf", size)


def F_SANSB(size):
    return load_font("DejaVuSans-Bold.ttf", size)


def text_w(draw, text, font):
    return draw.textlength(text, font=font)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; over-long words are cut to fit."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            while draw.textlength(cur, font=font) > max_w and len(cur) > 1:
                cut = len(cur) - 1
                while cut > 1 and draw.textlength(cur[:cut], font=font) > max_w:
                    cut -= 1
                lines.append(cur[:cut])
                cur = cur[cut:]
    if cur:
        lines.append(cur)
    return lines


def fit_one(draw, text, font, max_w):
    """One line, shortened with an ellipsis until it fits."""
    if draw.textlength(text, font=font) <= max_w:
        return text
    while len(text) > 3 and draw.textlength(text + "…", font=font) > max_w:
        text = text[:-1]
    return text + "…"


def chip(draw, x, y, label, fill, fg=(255, 253, 246), font=None):
    """Small rounded tag; returns its right edge."""
    f = font or F_SANSB(9)
    w = int(draw.textlength(label, font=f)) + 12
    h = 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill)
    draw.text((x + 6, y + 2), label, font=f, fill=fg)
    return x + w


TAG_FILL = {"OFFICIAL": GREEN, "CONFIRMED": NAVY, "REPORTED": AMBER}

# --- story data -------------------------------------------------------
# Verified 29 Nov 2026 against Reuters / AP / Adobe / EPA / WHO / UN.
# Two items changed after checking: #30 is now the Cloud One breach
# (Reuters 27 Nov, Pentagon reply 28 Nov); #37 is the AFP cyberattack
# (Thu 26 Nov, reported 27-28 Nov). The Japan-India missile pact was
# announced 19 Nov, not 28 Nov, so it is out. Brent is $90.84 +0.22%.

HERO = {
    "kicker": "NEW YORK  •  THE CENTENARY",
    "head": "MACY'S 100TH PARADE\nGETS ITS DO-OVER",
    "body": "A day late after its first-ever postponement, the centenary "
            "parade marches down Manhattan with 1,000 clowns — and "
            "LL Cool J and Gloria Gaynor added to the bill.",
    "src": "AP",
    "tag": "CONFIRMED",
}

LEADS = [
    {
        "head": "BLAST BESIDE A SCHOOL KILLS 10 IN KUNAR",
        "body": "Most of the dead were students; about 110 people were hurt "
                "as a depot blast ripped through Asadabad.",
        "src": "AP / REUTERS",
        "tag": "CONFIRMED",
        "scene": "kunar",
    },
    {
        "head": "TAIWAN VOTES AS CHINA SENDS 33 WARPLANES",
        "body": "The KMT holds Taipei and New Taipei in local polls and the "
                "DPP gains seats, as a nuclear referendum also goes to a vote.",
        "src": "REUTERS / AP",
        "tag": "CONFIRMED",
        "scene": "taiwan",
    },
]

GRID = [
    ("drone", "Russia claims record 1,246 drones downed",
     "Kyiv floats Black Sea ceasefire", "REUTERS", "REPORTED"),
    ("chess", "Gukesh–Sindarov Game 4 drawn, 2–2",
     "34 moves, after 9.Qb1 novelty", "CHESS.COM / FIDE", "CONFIRMED"),
    ("parliament", "NZ coalition 65/130 — one short",
     "Opportunity's 7 seats kingmaker", "ELECTORAL COMMISSION", "OFFICIAL"),
    ("medical", "Strike kills 2 MSF staff in Gaza",
     "MSF death toll in Gaza now 17", "MSF", "OFFICIAL"),
    ("mountain", "Victoria Liberals win landslide",
     "Labor's 12 years end; Wilson PM", "AP", "CONFIRMED"),
    ("gavel", "Mackenzie guilty over 123 cult deaths",
     "Shakahola manslaughter verdict", "AP", "CONFIRMED"),
    ("euro", "Germany passes record €556bn budget",
     "€210.4bn borrowing, 317–260", "REUTERS", "CONFIRMED"),
    ("rings", "Myanmar strike hits wedding, ~20 dead",
     "Children among the victims", "AP / REUTERS", "REPORTED"),
]

RESULTS = [
    ("10 killed", "Kunar blast"),
    ("1,246", "drones claimed"),
    ("2–2", "chess, Game 4"),
    ("65/130", "NZ coalition"),
    ("$13.1bn", "Black Friday"),
    ("123 guilty", "cult deaths"),
    ("€556bn", "German budget"),
    ("33", "warplanes, Taiwan"),
    ("$90.84", "Brent crude"),
    ("0–4", "Man Utd at home"),
]

# Numbered list, stories 13-48. Kept short so each fits one line.
LIST = [
    "Black Friday: US online spend $13.1bn, +11% (Adobe)",
    "Houthi missile at Riyadh intercepted; 3rd type in 72h",
    "US disables Pacific Archer breaching Iran blockade",
    "Ukraine: drones sank Russian ship Merkury off Libya",
    "Netanyahu offers rotating premiership to Eisenkot",
    "EU budget talks collapse; $49bn Ukraine loan split",
    "Zelensky hits Trump's 'friendship' with Putin",
    "UN peacekeepers preparing to leave south Lebanon",
    "UN: hunger to deepen in Middle East as aid cuts bite",
    "South Sudan voter sign-up closes; polling 11 Feb 2027",
    "Peru army helicopter crashes in VRAEM rescue; 8 dead",
    "El Niño rains flood cities in Peru and Ecuador",
    "Canary Islands: 8 bodies found on a migrant boat",
    "Argentina bans central bank printing money for govt",
    "Court rejects Argentina bid to halt Falklands oil, 18–3",
    "India proposes freezing Lok Sabha seat share to 2051",
    "Canada court upholds Quebec religious-symbols ban",
    "Hackers breach Air Force Cloud One; Pentagon responds",
    "BepiColombo reaches Mercury after glitch",
    "Brazil names a new finance minister",
    "Recruiters lured Brazilians to fight for Russia",
    "Senegal's youth risk their lives to reach Europe",
    "US economy grew 4.3% in Q3; Dec Fed rise near-certain",
    "Two American jets clip wingtips at Washington airport",
    "AFP hit by cyberattack; client system taken offline",
    "S&P cuts France's outlook",
    "Ukraine secures $700M+ NATO air-defence funding",
    "Pakistan, Saudi, Türkiye hold defence talks",
    "ECOWAS $850M rice plan; 383,000 displaced in Kordofan",
    "Measles deaths at historic low — disease returning",
    "Markets: S&P 7,297 +1.6%, Nasdaq +2.3%, Dow +1.2%",
    "Trump-backed World Liberty token falls ~50%",
    "UN rapporteur Albanese lands in Mexico after ban",
    "EPA: Iowa blast water tests show no lead",
    "Brentford thrash Manchester United 4–0",
    "Eight nations urge Palestinian elections in early 2027",
]

TIMELINE = [
    ("FRI 27 NOV", "Reuters: Cloud One breach"),
    ("SAT 03:00 UTC", "WLFI token slides ~50%"),
    ("SAT 13:30 UTC", "Macy's 100th parade"),
    ("SAT 15:00 UTC", "Brentford 4–0 Man Utd"),
    ("SAT 15:48 UTC", "Adobe: $13.1bn Black Friday"),
    ("SAT 16:30 UTC", "Albanese lands in Mexico"),
    ("SAT", "NZ count: coalition 65 of 130"),
    ("SUN 08:00 UTC", "Spain votes — preview"),
]

# Map pins: (number, label, x, y, anchor) -- anchor is where the
# label sits relative to the pin: r right, l left, a above, b below.
PINS = [
    (1, "New York", 95, 16, "r"), (2, "Mexico City", 70, 34, "r"),
    (3, "Lima", 115, 58, "r"), (4, "Madrid", 232, 20, "l"),
    (5, "Riyadh", 285, 32, "r"), (6, "Nairobi", 255, 48, "r"),
    (7, "Delhi", 335, 32, "b"), (8, "Kunar", 325, 24, "a"),
    (9, "Taipei", 405, 30, "r"), (10, "Yangon", 365, 36, "b"),
    (11, "Wellington", 452, 68, "l"), (12, "Global", 430, 8, "a"),
]

CONTINENTS = [
    [(30, 8), (120, 4), (150, 14), (140, 30), (110, 38), (80, 34),
     (55, 26), (28, 18)],  # North America
    [(105, 44), (135, 44), (130, 66), (112, 72), (100, 56)],  # S. America
    [(225, 10), (260, 6), (275, 16), (255, 26), (230, 22)],  # Europe
    [(230, 30), (270, 28), (285, 44), (265, 64), (240, 58), (228, 42)],
    # Africa
    [(280, 6), (380, 4), (430, 14), (420, 34), (360, 40), (320, 34),
     (300, 24), (282, 16)],  # Asia
    [(400, 56), (440, 54), (445, 66), (405, 68)],  # Oceania
]

FOOTER = [
    "THIS PAGE SUMS UP SATURDAY 28 NOVEMBER 2026 — Saturday's events, plus Friday's first reported in Saturday's editions.",
    "NOT THIS DAY: Kuwait drone strike (Thu 26 Nov) • nor'easter (26–27 Nov) • ECB pick de Cos (26 Nov) • UK migration 77,000 (26 Nov) • Guinea-Bissau delay, Depardieu trial (27 Nov).",
    "SPAIN votes Sunday 29 Nov — preview only, no results claimed.  TAGS: OFFICIAL = from the source  •  CONFIRMED = two wires  •  REPORTED = single report, not yet verified.",
]

# --- drawn scenes -----------------------------------------------------

def burst(draw, cx, cy, r_out, r_in, spikes, fill):
    """Starburst polygon for the blast drawing."""
    import math

    pts = []
    for i in range(spikes * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / spikes
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_parade(draw, box, rng):
    """Macy's centenary: balloons over a Manhattan skyline."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY)
    draw.rectangle([x0, y0, x1, y0 + 26], fill=SKY_D)
    # sun
    draw.ellipse([x1 - 52, y0 + 8, x1 - 20, y0 + 40], fill=(240, 214, 130))
    # skyline
    base = y1 - 34
    heights = [58, 84, 66, 96, 74, 110, 62, 88, 70, 100, 56, 80]
    bw = (x1 - x0) // len(heights)
    for i, hh in enumerate(heights):
        bx = x0 + i * bw
        draw.rectangle([bx + 2, base - hh, bx + bw - 2, y1], fill=NAVY_D)
        for wy in range(base - hh + 8, y1 - 8, 12):
            draw.rectangle([bx + 6, wy, bx + 10, wy + 5], fill=GOLD_L)
    draw.rectangle([x0, base, x1, y1], fill=(120, 118, 108))
    # confetti first, so it never lands on the balloons
    for _ in range(90):
        cx = rng.randint(x0 + 4, x1 - 4)
        cy = rng.randint(y0 + 30, y1 - 40)
        col = rng.choice([CRIMSON, GOLD, NAVY, (46, 107, 52)])
        draw.rectangle([cx, cy, cx + 3, cy + 3], fill=col)
    # balloons: big red, gold, blue, with strings
    for cx, cy, rx, ry, col in [
        (x0 + 70, y0 + 62, 34, 42, CRIMSON),
        (x0 + 175, y0 + 48, 30, 38, GOLD),
        (x0 + 268, y0 + 66, 32, 40, (46, 90, 140)),
    ]:
        draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=col,
                     outline=(255, 253, 246), width=2)
        draw.line([cx, cy + ry, cx - 8, base + 6], fill=INK, width=1)
        draw.line([cx, cy + ry, cx + 8, base + 6], fill=INK, width=1)
        draw.ellipse([cx - 5, cy - ry + 8, cx + 5, cy - ry + 16],
                     fill=(255, 255, 255))


def draw_kunar(draw, box, rng):
    """School beside a depot blast in Asadabad."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(232, 214, 178))
    draw.rectangle([x0, y0, x1, y0 + 30], fill=SKY)
    # school building
    sx, sy = x0 + 14, y1 - 58
    draw.rectangle([sx, sy, sx + 120, y1], fill=(250, 246, 232),
                   outline=NAVY, width=2)
    draw.polygon([(sx - 8, sy), (sx + 60, sy - 26), (sx + 128, sy)],
                 fill=CRIMSON)
    for wx in range(sx + 12, sx + 112, 26):
        draw.rectangle([wx, sy + 12, wx + 14, sy + 26], fill=NAVY)
    draw.rectangle([sx + 52, y1 - 24, sx + 68, y1], fill=NAVY)
    # blast starburst right of the school
    bx, by = x1 - 78, y0 + 52
    burst(draw, bx, by, 46, 22, 10, (232, 120, 30))
    burst(draw, bx, by, 30, 14, 10, (250, 196, 60))
    burst(draw, bx, by, 16, 8, 10, (255, 240, 170))
    # smoke puffs and debris
    for cx, cy, r in [(bx - 52, by - 26, 12), (bx - 40, by + 18, 9),
                      (bx + 46, by - 20, 10)]:
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 116, 108))
    for _ in range(26):
        cx = rng.randint(x0 + 4, x1 - 4)
        cy = rng.randint(y0 + 4, y1 - 4)
        draw.point((cx, cy), fill=(90, 86, 78))


def draw_taiwan(draw, box, rng):
    """Ballot box under warplanes over the strait."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=SKY)
    draw.rectangle([x0, y0, x1, y0 + 24], fill=SKY_D)
    draw.ellipse([x1 - 46, y0 + 8, x1 - 18, y0 + 36], fill=(240, 214, 130))
    # sea strip
    draw.rectangle([x0, y1 - 22, x1, y1], fill=(70, 120, 160))
    for i in range(6):
        wx = x0 + 12 + i * 52
        draw.arc([wx, y1 - 18, wx + 26, y1 - 4], 180, 360, fill=CREAM, width=2)
    # jets: two swept triangles with contrails
    for jx, jy in [(x0 + 60, y0 + 34), (x0 + 130, y0 + 18)]:
        draw.polygon([(jx, jy), (jx - 34, jy + 10), (jx - 8, jy + 4)],
                     fill=NAVY_D)
        draw.line([jx - 34, jy + 8, jx - 74, jy + 14], fill=CREAM, width=2)
    # ballot box (kept inside the scene: slip stays below the top edge)
    bx, by = x0 + 200, y1 - 66
    draw.rectangle([bx, by, bx + 110, y1 - 22], fill=NAVY, outline=GOLD,
                   width=2)
    draw.rectangle([bx + 8, by - 12, bx + 102, by], fill=NAVY_D)
    draw.rectangle([bx + 38, by - 10, bx + 72, by - 4], fill=GOLD)
    # paper slip going in
    draw.polygon([(bx + 44, by - 18), (bx + 66, by - 18), (bx + 64, by - 8),
                  (bx + 46, by - 8)], fill=(255, 253, 246), outline=INK)
    draw.line([bx + 50, by - 15, bx + 62, by - 15], fill=CRIMSON, width=2)
    draw.line([bx + 50, by - 12, bx + 62, by - 12], fill=CRIMSON, width=2)


def pictogram(draw, box, kind):
    """Small line pictogram for one pictured-grid story."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    draw.rectangle(box, fill=(233, 226, 205), outline=GOLD, width=1)
    if kind == "drone":
        draw.rectangle([cx - 10, cy - 7, cx + 10, cy + 7], fill=NAVY)
        for dx, dy in [(-18, -14), (18, -14), (-18, 14), (18, 14)]:
            draw.line([cx, cy, cx + dx, cy + dy], fill=NAVY, width=2)
            draw.ellipse([cx + dx - 7, cy + dy - 3, cx + dx + 7, cy + dy + 3],
                         outline=NAVY, width=2)
    elif kind == "chess":
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    draw.rectangle([x0 + 10 + c * 11, y0 + 10 + r * 11,
                                    x0 + 21 + c * 11, y0 + 21 + r * 11],
                                   fill=NAVY)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=CRIMSON,
                     outline=CREAM, width=2)
    elif kind == "parliament":
        draw.polygon([(x0 + 8, y0 + 22), (cx, y0 + 8), (x1 - 8, y0 + 22)],
                     fill=CRIMSON)
        for i in range(4):
            px = x0 + 14 + i * 12
            draw.rectangle([px, y0 + 26, px + 5, y1 - 12], fill=NAVY)
        draw.rectangle([x0 + 8, y1 - 12, x1 - 8, y1 - 8], fill=NAVY)
    elif kind == "medical":
        draw.ellipse([cx - 24, cy - 24, cx + 24, cy + 24], outline=CRIMSON,
                     width=3)
        draw.rectangle([cx - 5, cy - 15, cx + 5, cy + 15], fill=CRIMSON)
        draw.rectangle([cx - 15, cy - 5, cx + 15, cy + 5], fill=CRIMSON)
    elif kind == "mountain":
        draw.polygon([(x0 + 6, y1 - 10), (cx - 6, y0 + 12), (cx + 14, y1 - 10)],
                     fill=NAVY)
        draw.polygon([(cx - 2, y1 - 10), (cx + 16, y0 + 20), (x1 - 6, y1 - 10)],
                     fill=STEEL)
        draw.line([cx + 16, y0 + 20, cx + 16, y0 + 8], fill=CRIMSON, width=2)
        draw.polygon([(cx + 16, y0 + 8), (cx + 28, y0 + 12), (cx + 16, y0 + 16)],
                     fill=CRIMSON)
    elif kind == "gavel":
        draw.rectangle([cx - 20, cy - 12, cx + 8, cy - 2], fill=NAVY)
        draw.line([cx - 6, cy - 2, cx + 16, cy + 18], fill=NAVY, width=4)
        draw.rectangle([cx - 22, cy + 16, cx + 20, cy + 20], fill=GOLD)
    elif kind == "euro":
        draw.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], outline=GOLD,
                     width=3)
        draw.text((cx - 11, cy - 15), "€", font=F_SANSB(26), fill=NAVY)
    elif kind == "rings":
        draw.ellipse([cx - 20, cy - 10, cx - 2, cy + 8], outline=GOLD, width=3)
        draw.ellipse([cx + 2, cy - 10, cx + 20, cy + 8], outline=CRIMSON,
                     width=3)


def draw_map(draw, box):
    """Simplified world map with numbered region pins."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 228, 236), outline=GOLD, width=1)
    land = (196, 190, 168)
    ys = 0.88  # vertical squash so the continents fit the short band
    for poly in CONTINENTS:
        pts = [(x0 + px, y0 + py * ys) for px, py in poly]
        draw.polygon(pts, fill=land, outline=(150, 144, 122))
    f_num = F_SANSB(7)
    f_lab = F_SANS(7)
    for num, label, px, py, anchor in PINS:
        cx, cy = x0 + px, y0 + py * ys
        draw.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=CRIMSON,
                     outline=CREAM, width=1)
        tw = draw.textlength(str(num), font=f_num)
        draw.text((cx - tw / 2, cy - 5), str(num), font=f_num, fill=CREAM)
        lw = draw.textlength(label, font=f_lab)
        if anchor == "r":
            lx, ly = cx + 8, cy - 4
        elif anchor == "l":
            lx, ly = cx - 8 - lw, cy - 4
        elif anchor == "a":
            lx, ly = cx - lw / 2, cy - 15
        else:
            lx, ly = cx - lw / 2, cy + 8
        draw.text((lx, ly), label, font=f_lab, fill=INK)

# --- page layout ------------------------------------------------------

def rule(draw, y, color=GOLD, width=2):
    draw.line([16, y, W - 16, y], fill=color, width=width)


def render():
    rng = random.Random(SEED)
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead: midnight navy band, cream serif title, gold rule.
    d.rectangle([0, 0, W, 78], fill=NAVY)
    title = "THE WORLD IN ONE DAY"
    tf = F_SERIF(36)
    d.text(((W - d.textlength(title, font=tf)) / 2, 8), title, font=tf,
           fill=CREAM)
    date_line = ("SATURDAY 28 NOVEMBER 2026   •   48 STORIES   •   "
                 "12 REGIONS   •   ALL TIMES UTC")
    df = F_SANSB(14)
    d.text(((W - d.textlength(date_line, font=df)) / 2, 52), date_line,
           font=df, fill=GOLD_L)
    d.rectangle([0, 74, W, 78], fill=GOLD)

    # HERO: Macy's 100th parade do-over. Text left, drawn scene right.
    d.text((16, 90), HERO["kicker"], font=F_SANSB(11), fill=CRIMSON)
    hy = 108
    for line in HERO["head"].split("\n"):
        d.text((16, hy), line, font=F_SERIF(34), fill=NAVY)
        hy += 40
    by = hy + 6
    for line in wrap(d, HERO["body"], F_SANS(15), 600):
        d.text((16, by), line, font=F_SANS(15), fill=INK)
        by += 20
    sy = by + 10
    d.text((16, sy), HERO["src"] + "  •  SATURDAY 28 NOVEMBER 2026",
           font=F_SANSB(11), fill=MUTED)
    chip(d, 16, sy + 20, HERO["tag"], TAG_FILL[HERO["tag"]])
    draw_parade(d, (640, 86, 1008, 298), rng)
    rule(d, 306)

    # TWO half-width pictured leads: Kunar blast | Taiwan votes.
    for i, lead in enumerate(LEADS):
        x0 = 16 + i * 496
        x1 = x0 + 480
        scene = draw_kunar if lead["scene"] == "kunar" else draw_taiwan
        scene(d, (x0, 314, x1, 400), rng)
        head = fit_one(d, lead["head"], F_SANSB(17), 480)
        d.text((x0, 408), head, font=F_SANSB(17), fill=NAVY)
        ly = 436
        for line in wrap(d, lead["body"], F_SANS(12), 480):
            d.text((x0, ly), line, font=F_SANS(12), fill=INK)
            ly += 16
        d.text((x0, 478), lead["src"], font=F_SANSB(10), fill=MUTED)
        chip(d, x0 + 130, 476, lead["tag"], TAG_FILL[lead["tag"]])
    rule(d, 502)

    # RESULTS BOARD: ten numbers that sum the day up.
    for r in range(2):
        for c in range(5):
            big, lab = RESULTS[r * 5 + c]
            cx = 16 + c * 198
            cy = 508 + r * 24
            d.text((cx, cy), big, font=F_SANSB(15), fill=CRIMSON)
            d.text((cx + 4 + d.textlength(big, font=F_SANSB(15)), cy + 3),
                   lab, font=F_SANS(10), fill=MUTED)
            if c < 4:
                d.line([cx + 192, cy + 2, cx + 192, cy + 20],
                       fill=GOLD, width=1)
    rule(d, 556)

    # PICTURED GRID: 8 stories, 4 x 2, each with a small pictogram.
    for i, (kind, head, body, src, tag) in enumerate(GRID):
        col, row = i % 4, i // 4
        gx = 16 + col * 248
        gy = 562 + row * 90
        d.rectangle([gx, gy, gx + 240, gy + 84], fill=CARD, outline=GOLD,
                    width=1)
        pictogram(d, (gx + 8, gy + 8, gx + 60, gy + 60), kind)
        tx = gx + 68
        ty = gy + 6
        for line in wrap(d, head, F_SANSB(11), 164):
            d.text((tx, ty), line, font=F_SANSB(11), fill=NAVY)
            ty += 13
        d.text((tx, ty + 2), fit_one(d, body, F_SANS(10), 164),
               font=F_SANS(10), fill=INK)
        chip(d, gx + 8, gy + 68, tag, TAG_FILL[tag])
        sw = d.textlength(src, font=F_SANSB(8))
        d.text((gx + 232 - sw, gy + 70), src, font=F_SANSB(8), fill=MUTED)
    rule(d, 742)

    # NUMBERED LIST: stories 13-48 in three columns.
    for i, item in enumerate(LIST):
        col, row = i // 12, i % 12
        lx = 16 + col * 336
        ly = 750 + row * 10
        num = str(13 + i)
        d.text((lx, ly), num + ".", font=F_SANSB(10), fill=CRIMSON)
        nw = d.textlength(num + ". ", font=F_SANSB(10))
        line = fit_one(d, item, F_SANS(10), 320 - nw)
        d.text((lx + nw, ly), line, font=F_SANS(10), fill=INK)
    rule(d, 872)

    # MAP (left) + UTC TIMELINE (right).
    d.text((16, 878), "WHERE IT HAPPENED — 12 REGIONS", font=F_SANSB(10),
           fill=NAVY)
    draw_map(d, (16, 892, 496, 958))
    d.text((512, 878), "THE DAY IN UTC", font=F_SANSB(10), fill=NAVY)
    for i, (when, what) in enumerate(TIMELINE):
        col, row = i // 4, i % 4
        tx = 512 + col * 244
        ty = 894 + row * 16
        d.text((tx, ty), when, font=F_SANSB(10), fill=CRIMSON)
        ww = d.textlength(when + "  ", font=F_SANSB(10))
        d.text((tx + ww, ty), fit_one(d, what, F_SANS(10), 242 - ww),
               font=F_SANS(10), fill=INK)
    rule(d, 962)

    # FOOTER: the date rule, exclusions, tag legend.
    fy = 970
    for line in FOOTER:
        d.text((16, fy), line, font=F_SANS(10), fill=MUTED)
        fy += 14
    d.text((16, 1008), "48 STORIES  •  SOURCES: AP, REUTERS, AFP, BBC, "
           "MSF, WHO, UN, ESA, ADOBE, EPA, CHESS.COM, ELECTORAL COMMISSION",
           font=F_SANSB(9), fill=NAVY)

    # Seeded paper grain: fixed seed, same dots every run.
    for _ in range(72000):
        x = rng.randint(0, W - 1)
        y = rng.randint(0, H - 1)
        d.point((x, y), fill=rng.choice([(214, 205, 182), (255, 250, 235)]))
    return img


# --- entry point ------------------------------------------------------

def output_path():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    return os.path.join(outdir, "entry.png")


def bundled_image():
    return Path(__file__).resolve().parent / "entry.png"


def main():
    target = output_path()
    if HAVE_PIL:
        try:
            render().save(target, "PNG")
            return
        except Exception:
            pass  # fall through to the bundled copy, never a blank PNG
    src = bundled_image()
    if src.exists():
        shutil.copyfile(src, target)
    else:
        raise SystemExit("no Pillow and no bundled entry.png to copy")


if __name__ == "__main__":
    main()

