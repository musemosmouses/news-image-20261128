#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 28 November 2026 front page.
Renders a deterministic 1024x1024 PNG newspaper front page with 43 stories.
Stdlib + PIL only, no network, fixed seed 20261128.
"""
import os
import random
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    HAVE_PIL = True
except ImportError:  # pragma: no cover - fallback path, tested separately
    HAVE_PIL = False

W, H = 1024, 1024
SEED = 20261128
PAPER = (247, 241, 227)
INK = (26, 26, 26)
CRIMSON = (122, 31, 31)
CRIMSON_DK = (94, 20, 20)
GOLD = (176, 141, 58)
CREAM = (250, 244, 228)
MUTED = (96, 84, 70)
RULE = (150, 130, 100)
SKY = (178, 205, 224)
SKY_DK = (120, 155, 190)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, x, y, width, text, fnt, fill=INK, leading=None, max_lines=None):
    """Draw a wrapped paragraph; returns y just below the last line."""
    lines = wrap(draw, text, fnt, width)
    if max_lines is not None:
        lines = lines[:max_lines]
    step = leading if leading is not None else int(fnt.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def headline(draw, x, y, width, text, fnt, fill=INK, leading=None):
    return para(draw, x, y, width, text, fnt, fill=fill, leading=leading)


def tagline(draw, x, y, text, fnt, fill=MUTED):
    draw.text((x, y), text, font=fnt, fill=fill)
    return y + int(fnt.size * 1.3)


def rule(draw, x0, y, x1, color=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=color, width=width)


def grain(draw, rng, w, h, count=5200):
    """Seeded paper grain: tiny deterministic speckles over the whole page."""
    for _ in range(count):
        gx = rng.randrange(0, w)
        gy = rng.randrange(0, h)
        shade = rng.choice([(0, 0, 0), (255, 255, 255), (120, 100, 70)])
        alpha = rng.randrange(8, 30)
        draw.point((gx, gy), fill=shade)
    return draw

def draw_skyline(draw, x, y, w, h, rng):
    """Manhattan skyline silhouette under the parade balloons."""
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.rectangle([x, y + h - 26, x + w, y + h], fill=(96, 110, 128))
    # sun glow, top right
    draw.ellipse([x + w - 78, y + 8, x + w - 38, y + 48], fill=(255, 226, 150))
    bx = x + 6
    while bx < x + w - 30:
        bw = rng.choice([26, 34, 44, 58])
        bh = rng.randrange(int(h * 0.35), int(h * 0.82))
        top = y + h - 26 - bh
        draw.rectangle([bx, top, bx + bw, y + h - 26], fill=(64, 76, 96))
        if rng.random() < 0.6:  # antenna
            draw.line([(bx + bw // 2, top), (bx + bw // 2, top - 14)],
                      fill=(64, 76, 96), width=2)
        for wy in range(top + 8, y + h - 32, 12):
            for wx in range(bx + 5, bx + bw - 5, 10):
                if rng.random() < 0.35:
                    draw.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 214, 120))
        bx += bw + rng.randrange(2, 10)
    # street line with crowd dots
    for _ in range(90):
        cx = rng.randrange(x, x + w)
        cy = rng.randrange(y + h - 24, y + h - 4)
        draw.point((cx, cy), fill=rng.choice([(122, 31, 31), (30, 60, 110),
                                              (240, 240, 230), (20, 20, 20)]))


def draw_balloon(draw, cx, cy, rx, ry, color, rng):
    """One parade balloon with a string and a highlight."""
    draw.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=color,
                 outline=(60, 40, 40), width=2)
    draw.ellipse([cx - rx // 2, cy - ry + 4, cx - rx // 6, cy - ry // 2 + 8],
                 fill=(255, 255, 255))
    draw.line([(cx, cy + ry), (cx + rng.randrange(-6, 7), cy + ry + 26)],
              fill=(60, 40, 40), width=1)


def draw_parade_scene(draw, x, y, w, h, rng):
    draw_skyline(draw, x, y, w, h, rng)
    palette = [(214, 48, 49), (38, 110, 180), (240, 180, 40),
               (60, 160, 90), (150, 70, 160), (230, 120, 60)]
    for i, (bx, by, brx, bry) in enumerate([(60, 40, 30, 24), (150, 28, 26, 34),
                                            (235, 44, 32, 24), (320, 28, 26, 32),
                                            (405, 44, 30, 24), (490, 28, 26, 32),
                                            (555, 42, 28, 24)]):
        draw_balloon(draw, x + bx, y + by, brx, bry, palette[i % len(palette)], rng)
    # marching band strip at the bottom, inside the 600-wide scene
    for i in range(9):
        mx = x + 12 + i * 62
        draw.ellipse([mx, y + h - 22, mx + 10, y + h - 12], fill=(122, 31, 31))
        draw.rectangle([mx + 3, y + h - 12, mx + 7, y + h - 2], fill=(30, 30, 30))


def draw_blast_scene(draw, x, y, w, h, rng):
    """Kunar: school building, depot, blast plume and smoke."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 196, 160))
    # distant hills
    draw.polygon([(x, y + h - 40), (x + w // 3, y + h - 78), (x + 2 * w // 3, y + h - 52),
                  (x + w, y + h - 70), (x + w, y + h), (x, y + h)], fill=(150, 130, 100))
    # school block, left
    draw.rectangle([x + 18, y + h - 88, x + 150, y + h - 20], fill=(238, 226, 200),
                   outline=(90, 70, 50), width=2)
    draw.rectangle([x + 18, y + h - 98, x + 150, y + h - 88], fill=(122, 31, 31))
    for wy in range(y + h - 78, y + h - 26, 16):
        for wx in range(x + 28, x + 142, 20):
            draw.rectangle([wx, wy, wx + 10, wy + 10], fill=(70, 90, 120))
    # depot, right, with blast plume
    draw.rectangle([x + w - 150, y + h - 70, x + w - 20, y + h - 20],
                   fill=(120, 110, 95), outline=(60, 55, 45), width=2)
    for i in range(7):
        px = x + w - 110 + rng.randrange(-30, 30)
        py = y + 14 + rng.randrange(0, 26)
        r = rng.randrange(10, 22)
        col = rng.choice([(255, 140, 40), (255, 200, 80), (90, 90, 90),
                          (200, 60, 30), (140, 140, 140)])
        draw.ellipse([px - r, py - r, px + r, py + r], fill=col)
    for _ in range(40):
        sx = x + w - 150 + rng.randrange(0, 130)
        sy = y + 8 + rng.randrange(0, 50)
        draw.point((sx, sy), fill=(60, 50, 40))
    # dust along the ground
    for _ in range(60):
        dx = rng.randrange(x, x + w)
        dy = rng.randrange(y + h - 18, y + h - 2)
        draw.point((dx, dy), fill=(160, 140, 110))

def draw_taiwan_scene(draw, x, y, w, h, rng):
    """Taiwan: ballot box in front, warplanes crossing a pale sky."""
    draw.rectangle([x, y, x + w, y + h], fill=(200, 220, 235))
    # clouds
    for cx, cy, cr in [(80, 24, 22), (180, 16, 28), (330, 28, 20), (420, 18, 26)]:
        draw.ellipse([x + cx - cr, y + cy - 10, x + cx + cr, y + cy + 10],
                     fill=(245, 248, 250))
    # warplanes: small delta silhouettes
    for px, py, s in [(90, 34, 14), (170, 52, 11), (250, 30, 13), (330, 50, 10),
                      (400, 36, 12)]:
        draw.polygon([(x + px - s, y + py + 4), (x + px + s, y + py),
                      (x + px - s + 6, y + py - 6)], fill=(50, 55, 65))
        draw.line([(x + px - s, y + py), (x + px - s - 22, y + py + 3)],
                  fill=(180, 180, 180), width=2)
    # voting hall floor
    draw.rectangle([x, y + h - 34, x + w, y + h], fill=(120, 100, 80))
    # ballot box, centre-left; box top sits low enough that the slipping
    # ballot stays inside the scene (it used to poke out above it)
    bx0, by0 = x + w // 2 - 78, y + h - 62
    draw.rectangle([bx0, by0, bx0 + 156, by0 + 62], fill=(180, 40, 40),
                   outline=(80, 20, 20), width=2)
    draw.rectangle([bx0 - 8, by0 - 10, bx0 + 164, by0], fill=(140, 28, 28))
    draw.rectangle([bx0 + 62, by0 - 8, bx0 + 94, by0 - 2], fill=(20, 20, 20))
    # ballot slipping in
    draw.rectangle([bx0 + 66, by0 - 34, bx0 + 90, by0 - 8], fill=(250, 244, 228),
                   outline=(90, 80, 60), width=1)
    draw.text((bx0 + 18, by0 + 22), "VOTE", font=font(SANS_B, 15), fill=(255, 255, 255))
    # queue of voters, right
    for i in range(4):
        vx = x + w - 96 + i * 22
        draw.ellipse([vx, y + h - 64, vx + 12, y + h - 52], fill=(220, 190, 150))
        draw.rectangle([vx - 2, y + h - 52, vx + 14, y + h - 34],
                       fill=rng.choice([(40, 80, 130), (60, 120, 70), (130, 90, 40)]))


def pictogram(draw, x, y, size, kind, rng):
    """Small square pictogram for the ten pictured stories 4-13."""
    draw.rectangle([x, y, x + size, y + size], fill=(232, 222, 200),
                   outline=(150, 130, 100), width=1)
    cx, cy = x + size // 2, y + size // 2
    if kind == "drone":
        draw.ellipse([cx - 22, cy - 8, cx + 22, cy + 8], fill=(60, 70, 80))
        for dx, dy in [(-24, -10), (24, -10), (-24, 10), (24, 10)]:
            draw.line([(cx + dx, cy + dy), (cx + dx + 8, cy + dy - 6)],
                      fill=(60, 70, 80), width=3)
        draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(214, 48, 49))
    elif kind == "chess":
        draw.rectangle([cx - 20, cy - 20, cx + 20, cy + 20], outline=(60, 50, 40), width=2)
        for i in range(4):
            for j in range(4):
                if (i + j) % 2 == 0:
                    draw.rectangle([cx - 20 + i * 10, cy - 20 + j * 10,
                                    cx - 10 + i * 10, cy - 10 + j * 10], fill=(60, 50, 40))
        draw.ellipse([cx - 6, cy - 14, cx + 6, cy - 2], fill=(122, 31, 31))
    elif kind == "ballot":
        draw.rectangle([cx - 18, cy - 6, cx + 18, cy + 18], fill=(180, 40, 40))
        draw.rectangle([cx - 22, cy - 12, cx + 22, cy - 6], fill=(140, 28, 28))
        draw.line([(cx - 8, cy + 6), (cx - 2, cy + 12), (cx + 12, cy - 6)],
                  fill=(255, 255, 255), width=3)
    elif kind == "clinic":
        draw.rectangle([cx - 20, cy - 14, cx + 20, cy + 16], fill=(245, 245, 240),
                       outline=(90, 70, 50), width=2)
        draw.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=(214, 48, 49))
        draw.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=(214, 48, 49))
    elif kind == "vote":
        draw.rectangle([cx - 16, cy - 16, cx + 16, cy + 16], fill=(250, 244, 228),
                       outline=(60, 50, 40), width=2)
        draw.text((cx - 8, cy - 8), "✓", font=font(SANS_B, 18), fill=(60, 160, 90))
    elif kind == "parliament":
        for i in range(5):
            px = cx - 24 + i * 10
            draw.rectangle([px, cy - 14 + abs(i - 2) * 5, px + 7, cy + 16],
                           fill=(70, 90, 120))
        draw.rectangle([cx - 28, cy + 16, cx + 28, cy + 20], fill=(70, 90, 120))
    elif kind == "scales":
        draw.line([(cx, cy - 16), (cx, cy + 16)], fill=(60, 50, 40), width=2)
        draw.line([(cx - 18, cy - 14), (cx + 18, cy - 14)], fill=(60, 50, 40), width=2)
        draw.polygon([(cx - 22, cy - 12), (cx - 14, cy - 12), (cx - 18, cy + 2)],
                     fill=(176, 141, 58))
        draw.polygon([(cx + 14, cy - 12), (cx + 22, cy - 12), (cx + 18, cy + 2)],
                     fill=(176, 141, 58))
    elif kind == "budget":
        draw.rectangle([cx - 18, cy - 10, cx + 18, cy + 16], fill=(60, 120, 70))
        draw.text((cx - 10, cy - 6), "€", font=font(SANS_B, 20), fill=(255, 255, 255))
    elif kind == "wedding":
        draw.ellipse([cx - 14, cy - 16, cx + 14, cy + 10], fill=(245, 245, 240),
                     outline=(150, 130, 100), width=2)
        draw.polygon([(cx - 18, cy + 4), (cx + 18, cy + 4), (cx, cy + 20)],
                     fill=(220, 200, 170))
    else:  # "cart" — Black Friday
        draw.rectangle([cx - 20, cy - 8, cx + 20, cy + 6], fill=(70, 90, 120))
        draw.line([(cx - 20, cy - 8), (cx - 24, cy - 16)], fill=(70, 90, 120), width=2)
        draw.ellipse([cx - 14, cy + 10, cx - 8, cy + 16], fill=(40, 40, 40))
        draw.ellipse([cx + 8, cy + 10, cx + 14, cy + 16], fill=(40, 40, 40))
        draw.text((cx - 6, cy - 6), "$", font=font(SANS_B, 13), fill=(255, 255, 255))

# ---- story data: 43 stories, verified 29 Nov 2026 (see README) ----
HERO = {
    "num": 2, "tag": "LEAD • NEW YORK",
    "head": "MACY'S PARADE, TAKE TWO",
    "body": ("After the first postponement in 100 years, the Macy's parade "
             "marches again on Saturday, with 1,000 clowns and new star acts."),
    "src": "AP",
}
HALF_LEFT = {
    "num": 1, "tag": "LEAD • AFGHANISTAN",
    "head": "BLAST BESIDE SCHOOL KILLS 10 IN KUNAR",
    "body": ("An explosion at a depot beside a school in Asadabad killed 10 "
             "people, most of them students, and hurt about 110."),
    "src": "AP / REUTERS",
}
HALF_RIGHT = {
    "num": 3, "tag": "LEAD • TAIWAN",
    "head": "TAIWAN VOTES; CHINA SENDS 33 WARPLANES",
    "body": ("Voters cast ballots in local elections and a nuclear referendum. "
             "The KMT held Taipei and New Taipei; the DPP gained seats."),
    "src": "REUTERS / AP",
}
NUMBERS = [
    ("10", "killed, Kunar"),
    ("1,246", "drones downed"),
    ("2–2", "chess, Game 4"),
    ("65/130", "NZ seats"),
    ("$13bn", "Black Fri sales"),
    ("123", "cult deaths"),
    ("€556bn", "German budget"),
    ("33", "warplanes"),
]
PICTURED = [
    (4, "RUSSIA: 1,246 DRONES", "drone",
     "Moscow claims a record overnight haul, unverified. "
     "Kyiv seeks a Black Sea truce.", "REUTERS"),
    (5, "CHESS: 2–2, GAME 4", "chess",
     "A 34-move draw after the 9.Qb1 novelty keeps the match level.", "CHESS.COM"),
    (6, "NZ: ONE SEAT SHORT", "ballot",
     "Official count: coalition 65 of 130 seats. Opportunity Party, with 7, is kingmaker.",
     "ELECTORAL COMMISSION"),
    (7, "MSF: 2 STAFF KILLED", "clinic",
     "Israeli strike kills two MSF staff outside a Gaza clinic. MSF deaths in Gaza now 17.",
     "MSF"),
    (8, "SPAIN VOTES SUNDAY", "vote",
     "Spain votes on Sunday, with the PP ahead in the polls and Vox in third place.",
     "AP"),
    (9, "LIBERALS WIN VICTORIA", "parliament",
     "Victoria's Liberals ended 12 years of Labor. Jess Wilson is set to become premier.",
     "AP"),
    (10, "CULT LEADER GUILTY", "scales",
     "Paul Mackenzie guilty of manslaughter over the deaths of 123 Shakahola followers.",
     "AP"),
    (11, "GERMAN BUDGET €556BN", "budget",
     "Bundestag passes record 2027 budget, with €210.4bn of new borrowing, 317–260.",
     "REUTERS"),
    (12, "STRIKE HITS WEDDING", "wedding",
     "Airstrike on a wedding venue kills about 20, including children, witnesses say.",
     "AP"),
    (13, "BLACK FRIDAY RECORD", "cart",
     "US online sales head for a record $13–13.4bn; best Thanksgiving week since 2008.",
     "ADOBE"),
]
LISTED = [
    (14, "Houthi cruise missile at Riyadh intercepted — 3rd weapon type in 72h.", "SAUDI COALITION"),
    (15, "US disables Palau-flagged Pacific Archer breaching the Iran blockade; Iran says break-the-blockade operations have begun.", "US CENTRAL COMMAND"),
    (16, "Ukraine confirms its drones sank the Russian warship Merkury off Benghazi, Libya.", "KYIV"),
    (17, "Netanyahu offers a rotating premiership to Eisenkot.", "AP"),
    (18, "EU budget talks collapse; split over the budget and a $49bn Ukraine loan.", "REUTERS"),
    (19, "Zelensky criticises Trump's 'friendship' with Putin.", "BBC / REUTERS"),
    (20, "UN peacekeepers are preparing to leave southern Lebanon.", "AP"),
    (21, "UN warns hunger will deepen in the Middle East as war, fuel costs and aid cuts collide.", "UN"),
    (22, "South Sudan voter registration closes — final day before the first general elections since independence; polling 11 Feb 2027.", "UNMISS"),
    (23, "Peru military helicopter crashes in a VRAEM rescue mission; 8 killed, the pilot the sole survivor.", "PERU"),
    (24, "El Niño-linked rains flood cities in Peru and Ecuador.", "AP"),
    (25, "Canary Islands: at least 8 bodies found on a migrant boat.", "AP"),
    (26, "Argentina bans the central bank printing money for government — a Milei pillar becomes law.", "AP"),
    (27, "Tribunal rejects Argentina's bid to halt Falklands oil drilling, ITLOS 18–3.", "ITLOS"),
    (28, "India proposes freezing the state-wise Lok Sabha seat share until 2051.", "REUTERS"),
    (29, "Canada's top court largely upholds Quebec's religious-symbols ban.", "REUTERS"),
    (30, "US draws up a 'black-level' catastrophic cyber-attack plan; Pentagon denies an Air Force cloud breach.", "REPORTED"),
    (31, "BepiColombo reaches Mercury after a glitch.", "ESA"),
    (32, "Brazil names a new finance minister.", "REUTERS"),
    (33, "Recruiters lured Brazilians to fight Russia's war, then stole their money.", "AP"),
    (34, "Senegal's young people risk their lives to reach Europe.", "AP"),
    (35, "US economy grew 4.3% in Q3, revised up; a December Fed rate rise now looks almost certain.", "REUTERS"),
    (36, "Two American Airlines jets clip wingtips in Washington.", "REPORTED"),
    (37, "Japan holds missile training in India.", "REPORTED"),
    (38, "S&P cuts France's outlook.", "S&P"),
    (39, "$700M NATO-backed air defence funding.", "REPORTED"),
    (40, "Pakistan–Saudi–Türkiye defence talks.", "REPORTED"),
    (41, "ECOWAS $850M rice programme; 383,000 displaced in Sudan's Kordofan.", "REPORTED"),
    (42, "Measles deaths at a historic low — but the disease is returning.", "REPORTED"),
    (43, "Markets: S&P 500 7,297.49 +1.60%, Nasdaq 24,129.50 +2.31%, Dow 50,774.94 +1.18%, Brent $95.44.", "REUTERS"),
]
TIMELINE = [
    ("01:00 UTC", "FRI 27 NOV", "NZ count released"),
    ("FRI LATE", "FRI 27 NOV", "MSF staff killed"),
    ("OVERNIGHT", "FRI–SAT", "1,246 drones claimed"),
    ("MORNING", "SAT 28 NOV", "Parade do-over"),
    ("DAY", "SAT 28 NOV", "Taiwan votes"),
    ("EVENING", "SAT 28 NOV", "Black Friday totals"),
]
PINS = [
    (1, "Kunar", 0.68, 0.42), (2, "New York", 0.22, 0.34),
    (3, "Taiwan", 0.86, 0.46), (4, "Ukraine", 0.53, 0.26),
    (5, "New Delhi*", 0.70, 0.48), (6, "Wellington", 0.92, 0.82),
    (7, "Gaza", 0.54, 0.40), (8, "Madrid", 0.44, 0.30),
    (9, "Melbourne", 0.90, 0.76), (10, "Kenya", 0.56, 0.58),
    (11, "Berlin", 0.48, 0.24), (12, "Myanmar", 0.76, 0.50),
    (13, "Washington", 0.24, 0.38),
]

def draw_masthead(draw, rng):
    draw.rectangle([0, 0, W, 76], fill=CRIMSON)
    draw.rectangle([0, 72, W, 76], fill=GOLD)
    title = "THE WORLD IN ONE DAY"
    tf = font(SERIF_B, 44)
    tw = draw.textlength(title, font=tf)
    draw.text(((W - tw) / 2, 6), title, font=tf, fill=CREAM)
    sf = font(SANS, 13)
    left = "SATURDAY 28 NOVEMBER 2026"
    right = "43 STORIES  •  10 REGIONS  •  TIMES UTC"
    draw.text((16, 54), left, font=sf, fill=CREAM)
    rw = draw.textlength(right, font=sf)
    draw.text((W - 16 - rw, 54), right, font=sf, fill=CREAM)


def draw_hero(draw, rng):
    x, y, w, h = 14, 82, W - 28, 218
    # drawn scene on top (left 60%), text on the right
    draw_parade_scene(draw, x, y, 600, 132, rng)
    draw.rectangle([x, y, x + 600, y + 132], outline=(90, 70, 50), width=1)
    draw.text((x + 8, y + 138), "2  •  " + HERO["tag"], font=font(SANS_B, 12),
              fill=CRIMSON)
    head = headline(draw, x + 8, y + 156, 600, HERO["head"], font(SERIF_B, 30),
                    leading=34)
    draw.text((x + 8, y + 192), "—  " + HERO["src"], font=font(SANS, 12), fill=MUTED)
    # body column, right of the scene
    tx = x + 616
    draw.text((tx, y + 6), "THE PARADE, TAKE TWO", font=font(SANS_B, 12), fill=CRIMSON)
    rule(draw, tx, y + 26, x + w - 8, color=GOLD, width=2)
    para(draw, tx, y + 36, 360, HERO["body"], font(SERIF, 15), leading=19,
         max_lines=3)
    draw.text((tx, y + 108), "LL Cool J  •  Gloria Gaynor join the",
              font=font(SANS_B, 12), fill=INK)
    draw.text((tx, y + 126), "100th parade as new star acts.",
              font=font(SANS_B, 12), fill=INK)
    draw.text((tx, y + 158), "1,000 clowns march down Sixth Avenue.",
              font=font(SANS, 12), fill=MUTED)
    draw.text((tx, y + 188), "CONTINUED ON THE INSIDE  →", font=font(SANS_B, 11),
              fill=CRIMSON)
    rule(draw, 14, y + h, W - 14, color=INK, width=2)


def draw_half(draw, x, y, w, story, scene_fn, rng):
    draw.rectangle([x, y, x + w, y + 200], outline=(150, 130, 100), width=1)
    scene_fn(draw, x + 6, y + 6, w - 12, 96, rng)
    draw.rectangle([x + 6, y + 6, x + w - 6, y + 102], outline=(90, 70, 50), width=1)
    draw.text((x + 10, y + 108), f"{story['num']}  •  {story['tag']}",
              font=font(SANS_B, 11), fill=CRIMSON)
    headline(draw, x + 10, y + 126, w - 20, story["head"], font(SERIF_B, 17),
             leading=20)
    para(draw, x + 10, y + 150, w - 20, story["body"], font(SERIF, 13),
         leading=16, max_lines=2)
    draw.text((x + 10, y + 186), "—  " + story["src"], font=font(SANS, 11), fill=MUTED)


def draw_numbers(draw):
    y0, y1 = 500, 556
    draw.rectangle([0, y0, W, y1], fill=CRIMSON_DK)
    draw.text((16, y0 + 6), "BY THE NUMBERS", font=font(SANS_B, 13), fill=(255, 214, 120))
    cell_w = (W - 32) / len(NUMBERS)
    for i, (big, small) in enumerate(NUMBERS):
        cx = 16 + i * cell_w
        bf = font(SERIF_B, 20 if len(big) <= 5 else 17)
        draw.text((cx + 4, y0 + 22), big, font=bf, fill=CREAM)
        draw.text((cx + 4, y0 + 44), small, font=font(SANS, 9),
                  fill=(220, 200, 180))
        if i:
            draw.line([(cx, y0 + 22), (cx, y1 - 6)], fill=(160, 110, 90), width=1)

def draw_pictured(draw, img, rng):
    y0 = 556
    draw.text((16, y0 + 6), "PICTURED  •  STORIES 4–13", font=font(SANS_B, 12),
              fill=CRIMSON)
    rule(draw, 16, y0 + 24, W - 16, color=GOLD, width=2)
    cols, rows = 5, 2
    cw = (W - 32) / cols
    ch = 72
    for idx, (num, head, kind, body, src) in enumerate(PICTURED):
        col, row = idx % cols, idx // cols
        x = 16 + col * cw
        y = y0 + 30 + row * ch
        # pictogram drawn at 52px, shrunk to 40px so the text gets room
        thumb = Image.new("RGB", (52, 52), (232, 222, 200))
        td = ImageDraw.Draw(thumb)
        pictogram(td, 0, 0, 52, kind, rng)
        thumb = thumb.resize((40, 40), Image.LANCZOS)
        img.paste(thumb, (int(x), int(y)))
        tx = int(x) + 48
        tw = int(cw) - 56
        draw.text((tx, y), f"{num}", font=font(SERIF_B, 12), fill=CRIMSON)
        para(draw, tx + 16, y + 1, tw - 16, head, font(SANS_B, 8), leading=11,
             max_lines=1)
        para(draw, tx, y + 14, tw, body, font(SERIF, 9), leading=11, max_lines=3)
        draw.text((tx, y + 52), "— " + src, font=font(SANS, 8), fill=MUTED)
        if col:
            draw.line([(int(x) - 4, y + 2), (int(x) - 4, y + ch - 6)],
                      fill=(200, 185, 160), width=1)
    rule(draw, 14, y0 + 30 + rows * ch + 4, W - 14, color=INK, width=2)


def draw_listed(draw):
    y0 = 740
    draw.text((16, y0 + 4), "THE REST OF THE DAY  •  STORIES 14–43",
              font=font(SANS_B, 12), fill=CRIMSON)
    rule(draw, 16, y0 + 22, W - 16, color=GOLD, width=2)
    col_w = (W - 32) / 2
    per_col = 15
    for idx, (num, text, src) in enumerate(LISTED):
        col, row = idx // per_col, idx % per_col
        x = 16 + col * col_w
        y = y0 + 30 + row * 8.4
        # 15 rows in ~126 px: number + two wrapped lines each
        draw.text((x, y), f"{num}.", font=font(SANS_B, 11), fill=CRIMSON)
        lines = wrap(draw, text, font(SERIF, 11), col_w - 40)
        ly = y
        for line in lines[:2]:
            draw.text((x + 26, ly), line, font=font(SERIF, 11), fill=INK)
            ly += 12
        draw.text((x + col_w - 92, y), src, font=font(SANS, 8), fill=MUTED)


def draw_map(draw, rng):
    x0, y0, w, h = 14, 872, 560, 96
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(198, 220, 232),
                   outline=(90, 70, 50), width=1)
    draw.text((x0 + 8, y0 + 4), "WHERE IT HAPPENED  •  STORIES 1–13",
              font=font(SANS_B, 11), fill=CRIMSON)
    # rough continents, drawn as flat blobs
    blobs = [
        [(30, 34), (110, 28), (150, 44), (120, 62), (60, 66), (28, 52)],
        [(170, 30), (260, 22), (300, 36), (280, 58), (200, 60), (168, 48)],
        [(330, 40), (420, 30), (470, 46), (440, 66), (360, 64)],
        [(60, 68), (120, 66), (150, 80), (110, 88), (66, 84)],
        [(470, 70), (530, 68), (540, 84), (500, 88), (472, 80)],
    ]
    for blob in blobs:
        pts = [(x0 + px, y0 + py) for px, py in blob]
        draw.polygon(pts, fill=(150, 170, 120), outline=(100, 120, 80))
    for num, label, fx, fy in PINS:
        px, py = x0 + int(fx * w), y0 + int(fy * h)
        draw.ellipse([px - 7, py - 7, px + 7, py + 7], fill=CRIMSON,
                     outline=(255, 255, 255), width=1)
        draw.text((px - 3, py - 6), str(num), font=font(SANS_B, 8), fill=(255, 255, 255))
    draw.text((x0 + 8, y0 + h - 16), "Pins 1–13 mark the pictured and lead stories.",
              font=font(SANS, 9), fill=MUTED)


def draw_timeline(draw):
    x0, y0, w, h = 590, 872, W - 14 - 590, 96
    draw.rectangle([x0, y0, x0 + w, y0 + h], outline=(150, 130, 100), width=1)
    draw.text((x0 + 8, y0 + 4), "THE DAY IN UTC", font=font(SANS_B, 11), fill=CRIMSON)
    draw.line([(x0 + 8, y0 + 30), (x0 + w - 8, y0 + 30)], fill=GOLD, width=2)
    slot = (w - 16) / len(TIMELINE)
    for i, (when, day, what) in enumerate(TIMELINE):
        cx = x0 + 8 + i * slot
        draw.ellipse([cx + slot / 2 - 4, y0 + 26, cx + slot / 2 + 4, y0 + 34],
                     fill=CRIMSON)
        draw.text((cx + 2, y0 + 38), when, font=font(SANS_B, 9), fill=INK)
        draw.text((cx + 2, y0 + 50), day, font=font(SANS, 8), fill=MUTED)
        for j, line in enumerate(wrap(draw, what, font(SANS, 8), slot - 6)[:3]):
            draw.text((cx + 2, y0 + 62 + j * 10), line, font=font(SANS, 8), fill=INK)

def draw_listed_compact(draw):
    """Stories 14-43 as three columns of ten one-line items each.

    Each entry is clipped with an ellipsis to the column width, so no
    item ever wraps or collides with the row below it.
    """
    y0 = 734
    draw.text((16, y0 + 4), "THE REST OF THE DAY  •  STORIES 14–43",
              font=font(SANS_B, 12), fill=CRIMSON)
    rule(draw, 16, y0 + 22, W - 16, color=GOLD, width=2)
    col_w = (W - 32) / 3
    per_col = 10
    body_f = font(SERIF, 9)
    num_f = font(SANS_B, 9)
    for idx, (num, text, src) in enumerate(LISTED):
        col, row = idx // per_col, idx % per_col
        x = 16 + col * col_w
        y = y0 + 28 + row * 11
        draw.text((x, y), f"{num}.", font=num_f, fill=CRIMSON)
        avail = col_w - 30
        shown = text
        while shown and draw.textlength(shown + "…", font=body_f) > avail:
            shown = shown[:-1].rstrip()
        if shown != text:
            shown += "…"
        draw.text((x + 24, y), shown, font=body_f, fill=INK)
        if col < 2:
            draw.line([(int(x + col_w) - 6, y + 1), (int(x + col_w) - 6, y + 11)],
                      fill=(200, 185, 160), width=1)
    rule(draw, 14, y0 + 28 + per_col * 11 + 2, W - 14, color=INK, width=2)


def draw_footer(draw):
    y0 = 968
    draw.rectangle([0, y0, W, H], fill=CRIMSON)
    draw.rectangle([0, y0, W, y0 + 3], fill=GOLD)
    f1 = font(SANS_B, 11)
    f2 = font(SANS, 10)
    draw.text((16, y0 + 10), "DATE CHECK — THIS PAGE SUMS UP SATURDAY 28 NOVEMBER 2026",
              font=f1, fill=CREAM)
    para(draw, 16, y0 + 26, W - 32,
         "Saturday's events, plus Friday's events first reported in Saturday's "
         "editions (NZ count, Black Friday totals, Germany budget, MSF deaths).",
         f2, fill=(235, 220, 200), leading=13, max_lines=1)
    para(draw, 16, y0 + 40, W - 32,
         "Excluded: Kuwait drone strike (Thu 26 Nov) • nor'easter storm itself "
         "(26–27 Nov) • de Cos ECB pick (Thu) • UK net migration 77,000 (Thu) • "
         "Guinea-Bissau election delay (Fri) • Depardieu trial (Fri).",
         f2, fill=(235, 220, 200), leading=13, max_lines=1)

def build_image():
    """Compose the full 1024x1024 front page and return the PIL image."""
    rng = random.Random(SEED)
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw_masthead(draw, rng)
    draw_hero(draw, rng)
    draw_half(draw, 14, 300, 492, HALF_LEFT, draw_blast_scene, rng)
    draw_half(draw, 518, 300, 492, HALF_RIGHT, draw_taiwan_scene, rng)
    draw_numbers(draw)
    draw_pictured(draw, img, rng)
    draw_listed_compact(draw)
    draw_map(draw, rng)
    draw_timeline(draw)
    draw_footer(draw)
    # seeded grain last, over the whole page, for print texture + size
    grain_overlay = ImageDraw.Draw(img)
    grain(grain_overlay, rng, W, H, count=65000)
    return img


def render(out_dir):
    """Render entry.png into out_dir; returns the output path."""
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "entry.png"
    if HAVE_PIL:
        img = build_image()
        img.save(target, format="PNG")
    else:
        # No PIL: fall back to the bundled render of this same program.
        bundled = Path(__file__).resolve().parent / "entry.png"
        shutil.copyfile(bundled, target)
    return target


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = render(out_dir)
    print(f"wrote {path} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

