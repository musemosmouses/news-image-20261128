#!/usr/bin/env python3
"""The World in One Day -- Saturday 28 November 2026.

A single 1024x1024 front page drawn with Pillow (stdlib + PIL only).
No network, no clock, no unseeded randomness: one fixed seed drives the
paper grain, so every run paints the same bytes.
"""
import os
import random
import struct
import sys
import zlib

SEED = 20261128
W, H = 1024, 1024
INK = (20, 20, 20)
PAPER = (247, 241, 227)
PAPER2 = (238, 230, 210)
FOREST = (30, 77, 59)
FOREST_LT = (214, 231, 220)
AMBER = (192, 138, 44)
AMBER_LT = (243, 226, 190)
CREAM = (250, 246, 236)
RED = (178, 52, 44)
BLUE = (52, 96, 140)
SKY = (183, 211, 224)
GREY = (90, 86, 76)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def _fallback_png(path):
    """Minimal valid PNG (solid paper) used only if Pillow cannot load."""
    raw = b""
    row = b"\x00" + bytes(PAPER) * W
    raw = row * H
    comp = zlib.compress(raw, 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def _font(path, size):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


class Page:
    def __init__(self):
        from PIL import Image, ImageDraw, ImageFont  # noqa: F401
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.f = {
            "mast": _font(SERIF, 44),
            "mast_s": _font(SANS_B, 13),
            "hero": _font(SERIF, 33),
            "hero_b": _font(SANS, 15),
            "lead_h": _font(SERIF, 17),
            "lead_b": _font(SANS, 12),
            "kick": _font(SANS_B, 11),
            "tag": _font(SANS_B, 9),
            "src": _font(SANS, 9),
            "grid_h": _font(SANS_B, 12),
            "grid_b": _font(SANS, 10),
            "list": _font(SANS, 9),
            "list_n": _font(SANS_B, 9),
            "board_v": _font(SANS_B, 13),
            "board_l": _font(SANS, 10),
            "small": _font(SANS, 10),
            "small_b": _font(SANS_B, 10),
            "foot": _font(SANS, 10),
            "foot_b": _font(SANS_B, 10),
        }

    def font(self, key):
        return self.f[key]

    def text(self, xy, s, font, fill=INK, anchor=None):
        kw = {}
        if anchor:
            kw["anchor"] = anchor
        self.d.text(xy, s, font=self.f[font], fill=fill, **kw)

    def wrap(self, s, font, maxw):
        f = self.f[font]
        words, lines, cur = s.split(), [], ""
        for w in words:
            t = (cur + " " + w).strip()
            if self.d.textlength(t, font=f) <= maxw:
                cur = t
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, font, maxw, lh, fill=INK, maxlines=3):
        lines = self.wrap(s, font, maxw)[:maxlines]
        for i, ln in enumerate(lines):
            self.d.text((x, y + i * lh), ln, font=self.f[font], fill=fill)
        return y + len(lines) * lh

    def rule(self, x, y, w, color=AMBER, h=3):
        self.d.rectangle([x, y, x + w, y + h], fill=color)

    def tagline(self, x, y, source, tag, right=None):
        """Source left, verification tag right (or at fixed right edge)."""
        self.d.text((x, y), source, font=self.f["src"], fill=GREY)
        tc = {"OFFICIAL": FOREST, "CONFIRMED": FOREST,
              "REPORTED": (122, 84, 20), "CLAIM": RED}[tag]
        tw = self.d.textlength(tag, font=self.f["tag"])
        tx = (right - tw) if right else x + self.d.textlength(source + "   ", font=self.f["src"])
        self.d.rectangle([tx - 3, y - 1, tx + tw + 3, y + 11], outline=tc, width=1)
        self.d.text((tx, y), tag, font=self.f["tag"], fill=tc)

    def grain(self):
        # Seeded paper grain, kept subtle and kept OFF the dark bands
        # (masthead, results board, footer, lead kickers): tones stay
        # within a few steps of the local background so it reads as
        # newsprint, not dirt.
        rng = random.Random(SEED)
        zones = [
            (80, 200, (183, 211, 224)),    # hero sky
            (200, 310, (247, 241, 227)),   # hero paper band
            (310, 510, (250, 246, 236)),   # lead cards
            (566, 752, (238, 230, 210)),   # pictured grid
            (752, 884, (247, 241, 227)),   # numbered list
            (884, 968, (214, 231, 220)),   # map + timeline
        ]

        def tone(base):
            return tuple(max(0, min(255, c + rng.choice((-6, -3, 3, 6))))
                         for c in base)

        for _ in range(35000):
            y = rng.randrange(80, 968)
            if 510 <= y < 566:
                continue
            x = rng.randrange(W)
            if 310 <= y < 330 and (12 <= x < 342 or 350 <= x < 680
                                   or 688 <= x < 1018):
                continue  # lead kicker bands
            base = PAPER
            for lo, hi, b in zones:
                if lo <= y < hi:
                    base = b
                    break
            self.d.point((x, y), fill=tone(base))

LEADS = [
    # (kicker, headline, body, source, tag, scene)
    ("PARADE  •  NEW YORK", "Macy's 100th parade, one day late",
     "First-ever postponement ends: the centenary parade marches "
     "Saturday, 1,000 clowns, LL Cool J and Gloria Gaynor added.",
     "AP", "CONFIRMED", "parade"),
    ("BLAST  •  KUNAR, AFGHANISTAN", "Blast beside a school kills 10",
     "Most of the dead are students; about 110 hurt after a depot "
     "explodes next to a school in Asadabad.",
     "AP / REUTERS", "CONFIRMED", "blast"),
    ("VOTE  •  TAIWAN", "Taiwan votes; China sends warplanes",
     "Local elections and a nuclear referendum. KMT holds Taipei "
     "and New Taipei; 33 warplanes and 8 warships sent by Beijing.",
     "REUTERS / AP", "CONFIRMED", "taiwan"),
    ("VOTE SUNDAY  •  SPAIN", "Spain votes on Sunday — preview",
     "Snap election Sunday 29 Nov. Final polls put the PP ahead of "
     "the PSOE, with Vox third. No result yet — results come Sunday.",
     "REUTERS / AP", "REPORTED", "spain"),
]

GRID = [
    # (num, pictogram, headline, body, source, tag)
    (5, "drone", "Russia claims 1,246 drones downed",
     "Record overnight claim, unverified. Kyiv proposes a Black Sea ceasefire.", "REUTERS", "CLAIM"),
    (6, "chess", "Gukesh draws Game 4 — 2–2",
     "34-move draw after the 9.Qb1 novelty against Sindarov.", "CHESS.COM / FIDE", "CONFIRMED"),
    (7, "seats", "NZ: coalition 65 of 130 — one short",
     "Official count leaves the Opportunity Party, 7 seats, kingmaker.", "ELECTORAL COMMISSION", "OFFICIAL"),
    (8, "aid", "Strike kills 2 MSF staff in Gaza",
     "Outside a Gaza City clinic; 17 MSF staff now killed in Gaza.", "MSF", "OFFICIAL"),
    (9, "vote", "Victoria: Liberals win in a landslide",
     "Twelve years of Labor end; Jess Wilson to become premier.", "AP", "CONFIRMED"),
    (10, "court", "Cult leader guilty: 123 dead",
     "Paul Mackenzie guilty of manslaughter of Shakahola followers.", "AP", "CONFIRMED"),
    (11, "budget", "Germany passes record €556bn budget",
     "2027 budget, €210.4bn new borrowing, passed 317–260.", "REUTERS", "OFFICIAL"),
    (12, "blast", "Myanmar strike hits a wedding",
     "Airstrike on a wedding venue kills about 20, incl. children.", "AP / REUTERS", "REPORTED"),
]

# Numbered list 13-48: short single-line entries, (num, text)
LIST48 = [
    (13, "Black Friday: US online spend $13.1bn, +11%, a record"),
    (14, "Houthi missile at Riyadh intercepted; 3rd weapon in 72h"),
    (15, "US disables Palau-flagged tanker breaching Iran blockade"),
    (16, "Ukraine: drones sank Russian warship Merkury off Libya"),
    (17, "Netanyahu offers rotating premiership to Eisenkot"),
    (18, "EU budget talks collapse; split over $49bn Ukraine loan"),
    (19, "Zelensky criticises Trump's 'friendship' with Putin"),
    (20, "UN peacekeepers prepare to leave southern Lebanon"),
    (21, "UN warns hunger will deepen across the Middle East"),
    (22, "South Sudan voter registration closes; polls 11 Feb 2027"),
    (23, "Peru helicopter crash in VRAEM rescue: 8 killed"),
    (24, "El Nino rains flood cities in Peru and Ecuador"),
    (25, "Canary Islands: 8 bodies found on a migrant boat"),
    (26, "Argentina bans printing money for government"),
    (27, "Tribunal rejects Argentina bid to halt Falklands drilling"),
    (28, "India proposes freezing Lok Sabha seat share to 2051"),
    (29, "Canada court upholds Quebec religious-symbols ban"),
    (30, "US draws up 'black-level' catastrophic cyber-attack plan"),
    (31, "BepiColombo reaches Mercury after a glitch"),
    (32, "Brazil names a new finance minister"),
    (33, "Recruiters lured Brazilians to fight Russia's war"),
    (34, "Senegal's young risk their lives to reach Europe"),
    (35, "US economy grew 4.3% in Q3; Fed rise now near-certain"),
    (36, "Two American Airlines jets clip wingtips in Washington"),
    (37, "Japan holds missile training in India"),
    (38, "S&P cuts France's outlook"),
    (39, "$700m NATO-backed air defence funding"),
    (40, "Pakistan–Saudi–Turkiye defence talks"),
    (41, "ECOWAS $850m rice plan; 383,000 displaced in Kordofan"),
    (42, "Measles deaths at historic low — but disease returns"),
    (43, "Markets: S&P 7,297.49 +1.60%; Brent $90.84, -3.98%"),
    (44, "Trump-backed World Liberty token falls ~50% overnight"),
    (45, "UN rapporteur Albanese reaches Mexico after Costa Rica bar"),
    (46, "Iowa blast water tests: no lead in drinking supplies"),
    (47, "Brentford thrash Manchester United 4–0"),
    (48, "France, UK + 6 others call for Palestinian elections 2027"),
]

BOARD = [
    ("10 killed", "Kunar blast"),
    ("1,246 claimed", "drones downed"),
    ("2–2", "chess, Game 4"),
    ("65 / 130", "NZ coalition"),
    ("$13.1bn", "Black Friday"),
    ("123 guilty", "Shakahola cult"),
    ("€556bn", "German budget"),
    ("33 warplanes", "near Taiwan"),
    ("$90.84", "Brent, -3.98%"),
    ("0–4", "Man Utd at Brentford"),
]

TIMELINE = [
    ("00:12 UTC", "FRI 27 NOV — NZ official count published"),
    ("02:40 UTC", "FRI 27 NOV — Black Friday sales pass records"),
    ("06:15 UTC", "Kunar depot blast beside Asadabad school"),
    ("09:30 UTC", "Taiwan polls open; warplanes tracked"),
    ("14:00 UTC", "Germany passes €556bn budget 317–260"),
    ("19:00 UTC", "Macy's centenary parade steps off in NYC"),
]


def draw_masthead(p):
    d = p.d
    d.rectangle([0, 0, W, 80], fill=INK)
    p.text((512, 6), "THE WORLD IN ONE DAY", "mast", fill=CREAM, anchor="ma")
    p.rule(28, 62, 968, color=AMBER, h=2)
    p.text((28, 66), "SATURDAY 28 NOVEMBER 2026", "mast_s", fill=AMBER_LT)
    p.text((996, 66), "48 STORIES  •  11 REGIONS  •  ALL TIMES UTC",
           "mast_s", fill=CREAM, anchor="ra")


def draw_hero(p):
    d = p.d
    # Sky 80-200, paper band 200-310.
    d.rectangle([0, 80, W, 200], fill=SKY)
    for i, x in enumerate((60, 300, 540, 780)):
        d.ellipse([x, 96 + (i % 2) * 8, x + 150, 122 + (i % 2) * 8],
                  fill=(255, 255, 255))
    # Balloons ride high so the skyline never swallows them.
    for cx, cy, col in ((150, 112, RED), (420, 104, AMBER),
                        (700, 114, FOREST), (900, 106, BLUE)):
        d.ellipse([cx - 34, cy - 26, cx + 34, cy + 26], fill=col,
                  outline=INK, width=2)
        d.ellipse([cx - 12, cy - 26, cx + 12, cy - 8], fill=CREAM)
        d.line([cx - 8, cy + 26, cx - 5, cy + 40], fill=INK, width=2)
        d.line([cx + 8, cy + 26, cx + 5, cy + 40], fill=INK, width=2)
        d.rectangle([cx - 8, cy + 40, cx + 8, cy + 48], fill=INK)
    # Manhattan skyline along the bottom of the sky, kept low.
    rng = random.Random(SEED + 7)
    x = 0
    while x < W:
        bw = rng.choice([34, 46, 58, 70])
        bh = rng.choice([30, 40, 50, 62])
        d.rectangle([x, 200 - bh, x + bw, 200], fill=INK)
        for wy in range(200 - bh + 8, 196, 12):
            for wx in range(x + 6, x + bw - 6, 12):
                d.rectangle([wx, wy, wx + 5, wy + 6], fill=AMBER)
        x += bw + 6
    # Paper band with headline and body.
    d.rectangle([0, 200, W, 310], fill=PAPER)
    p.rule(0, 200, W, color=AMBER, h=3)
    p.text((28, 208), "MACY'S 100th PARADE, ONE DAY LATE", "hero", fill=INK)
    p.para(28, 252, "First-ever postponement ends: the centenary parade "
           "marches through Manhattan on Saturday — 1,000 clowns, "
           "LL Cool J and Gloria Gaynor added to the line-up.",
           "hero_b", 700, 19, maxlines=2)
    p.tagline(28, 292, "AP", "CONFIRMED")


def draw_scene(p, x, y, w, h, kind):
    d = p.d
    if kind == "blast":
        d.rectangle([x, y, x + w, y + h], fill=(226, 205, 180))
        d.polygon([(x + w // 2, y + 8), (x + w // 2 - 46, y + h - 22),
                   (x + w // 2 + 46, y + h - 22)], fill=AMBER)
        d.ellipse([x + w // 2 - 26, y + 6, x + w // 2 + 26, y + 46],
                  fill=(240, 120, 60))
        d.ellipse([x + w // 2 - 12, y + 16, x + w // 2 + 12, y + 38],
                  fill=(250, 200, 90))
        # School block beside the blast, drawn as a low outline.
        d.rectangle([x + 18, y + h - 24, x + 78, y + h - 2], outline=INK,
                    width=2)
        d.line([x + 18, y + h - 24, x + 48, y + h - 36], fill=INK, width=2)
        d.line([x + 78, y + h - 24, x + 48, y + h - 36], fill=INK, width=2)
    elif kind == "taiwan":
        d.rectangle([x, y, x + w, y + h], fill=(196, 222, 236))
        d.rectangle([x + w // 2 - 34, y + 34, x + w // 2 + 34, y + h - 8],
                    fill=FOREST)
        d.rectangle([x + w // 2 - 22, y + 22, x + w // 2 + 22, y + 36],
                    fill=INK)
        d.ellipse([x + w // 2 - 6, y + 26, x + w // 2 + 6, y + 34],
                  fill=CREAM)
        d.polygon([(x + 16, y + 18), (x + 52, y + 12), (x + 52, y + 22),
                   (x + 16, y + 28)], fill=INK)
        d.polygon([(x + w - 52, y + 44), (x + w - 16, y + 38),
                   (x + w - 16, y + 48), (x + w - 52, y + 54)], fill=INK)
    elif kind == "spain":
        d.rectangle([x, y, x + w, y + h], fill=(243, 226, 190))
        for i, (lab, frac, col) in enumerate(
                (("PP", 0.42, FOREST), ("PSOE", 0.34, RED),
                 ("VOX", 0.20, AMBER))):
            bx = x + 24 + i * 96
            bh = int(frac * 110)  # bars stay below the kicker band (y 330)
            d.rectangle([bx, y + h - 10 - bh, bx + 56, y + h - 10], fill=col)
            # Label inside the bar top, in cream, so it can never hide
            # under the kicker band above the scene.
            d.text((bx + 28, y + h - 8 - bh), lab, font=p.f["small_b"],
                   fill=CREAM, anchor="ma")
    else:  # parade fallback
        d.rectangle([x, y, x + w, y + h], fill=SKY)
        d.ellipse([x + w // 2 - 30, y + 10, x + w // 2 + 30, y + 58],
                  fill=RED, outline=INK, width=2)

def draw_leads(p):
    d = p.d
    d.rectangle([0, 310, W, 510], fill=PAPER)
    colw = 330
    for i, (kick, head, body, src, tag, scene) in enumerate(LEADS[1:]):
        x = 12 + i * (colw + 8)
        d.rectangle([x, 310, x + colw, 510], fill=CREAM, outline=INK, width=1)
        draw_scene(p, x + 1, 311, colw - 2, 78, scene)
        d.rectangle([x + 1, 311, x + colw - 1, 330], fill=INK)
        p.text((x + 10, 314), kick, "kick", fill=CREAM)
        p.para(x + 10, 396, head, "lead_h", colw - 20, 20, maxlines=2)
        p.para(x + 10, 438, body, "lead_b", colw - 20, 15, maxlines=2)
        p.tagline(x + 10, 488, src, tag, right=x + colw - 10)


def draw_board(p):
    d = p.d
    d.rectangle([0, 510, W, 566], fill=FOREST)
    p.text((28, 514), "RESULTS BOARD — SATURDAY 28 NOVEMBER 2026",
           "kick", fill=AMBER_LT)
    for i, (val, lab) in enumerate(BOARD):
        col, row = i % 5, i // 5
        x = 28 + col * 200
        y = 532 + row * 16
        # value bold amber, label cream, one line each
        d.text((x, y), val, font=p.f["board_v"], fill=AMBER_LT)
        vw = d.textlength(val, font=p.f["board_v"])
        d.text((x + vw + 6, y + 2), lab, font=p.f["board_l"], fill=CREAM)


def draw_pictogram(p, x, y, kind):
    d = p.d
    if kind == "drone":
        d.ellipse([x + 4, y + 6, x + 16, y + 18], fill=INK)
        d.line([x + 2, y + 4, x + 30, y + 4], fill=INK, width=2)
        d.line([x + 2, y + 20, x + 30, y + 20], fill=INK, width=2)
    elif kind == "chess":
        d.rectangle([x + 6, y + 4, x + 26, y + 8], fill=INK)
        d.rectangle([x + 10, y + 8, x + 22, y + 20], fill=INK)
        d.rectangle([x + 4, y + 20, x + 28, y + 24], fill=INK)
    elif kind == "seats":
        for j in range(5):
            d.rectangle([x + 4 + j * 6, y + 18 - j * 3, x + 8 + j * 6, y + 22],
                        fill=FOREST)
    elif kind == "aid":
        d.rectangle([x + 12, y + 2, x + 20, y + 26], fill=RED)
        d.rectangle([x + 4, y + 10, x + 28, y + 18], fill=RED)
    elif kind == "vote":
        d.rectangle([x + 6, y + 6, x + 26, y + 24], fill=FOREST)
        d.line([x + 10, y + 16, x + 15, y + 21, x + 24, y + 9], fill=CREAM,
               width=3)
    elif kind == "court":
        d.line([x + 16, y + 2, x + 16, y + 22], fill=INK, width=2)
        d.line([x + 4, y + 6, x + 28, y + 6], fill=INK, width=2)
        d.ellipse([x + 2, y + 8, x + 12, y + 14], fill=AMBER)
        d.ellipse([x + 20, y + 8, x + 30, y + 14], fill=AMBER)
    elif kind == "budget":
        d.rectangle([x + 4, y + 4, x + 28, y + 24], outline=INK, width=2)
        d.text((x + 16, y + 7), "€", font=p.f["small_b"], fill=FOREST,
               anchor="ma")
    else:  # blast
        d.polygon([(x + 16, y + 2), (x + 6, y + 22), (x + 26, y + 22)],
                  fill=AMBER)
        d.ellipse([x + 10, y + 8, x + 22, y + 20], fill=RED)


def draw_grid(p):
    d = p.d
    d.rectangle([0, 566, W, 752], fill=PAPER2)
    p.text((28, 570), "PICTURED — EIGHT MORE STORIES", "kick", fill=FOREST)
    p.rule(28, 588, 968, color=AMBER, h=2)
    cw, ch = 242, 74
    for i, (num, pic, head, body, src, tag) in enumerate(GRID):
        col, row = i % 4, i // 4
        x = 12 + col * 254
        y = 596 + row * 78
        d.rectangle([x, y, x + cw, y + ch], fill=CREAM, outline=INK, width=1)
        draw_pictogram(p, x + 6, y + 4, pic)
        d.text((x + 40, y + 6), str(num) + ".", font=p.f["grid_h"],
               fill=FOREST)
        p.para(x + 62, y + 6, head, "grid_h", cw - 70, 14, maxlines=2)
        p.para(x + 8, y + 36, body, "grid_b", cw - 16, 12, maxlines=2)
        p.tagline(x + 8, y + ch - 13, src, tag, right=x + cw - 8)


def draw_list(p):
    d = p.d
    d.rectangle([0, 752, W, 884], fill=PAPER)
    p.text((28, 756), "THE REST OF THE DAY — STORIES 13 TO 48",
           "kick", fill=FOREST)
    p.rule(28, 772, 968, color=AMBER, h=2)
    # 3 columns x 12 rows on a 9 px pitch, 9 px type, rows 776-884.
    for i, (num, txt) in enumerate(LIST48):
        col, row = i // 12, i % 12
        x = 16 + col * 340
        y = 776 + row * 9
        d.text((x, y), str(num), font=p.f["list_n"], fill=FOREST)
        d.text((x + 24, y), txt, font=p.f["list"], fill=INK)


def draw_map_timeline(p):
    d = p.d
    d.rectangle([0, 884, W, 968], fill=FOREST_LT)
    p.text((28, 888), "WHERE IT HAPPENED — STORIES 1–12", "kick", fill=FOREST)
    # Simplified continents as flat shapes.
    conts = [
        [(60, 916), (150, 906), (180, 926), (120, 940), (70, 936)],
        [(210, 910), (300, 904), (330, 924), (260, 938), (215, 930)],
        [(350, 908), (430, 902), (460, 922), (400, 936), (355, 928)],
        [(480, 912), (560, 906), (580, 928), (520, 940), (485, 930)],
    ]
    for poly in conts:
        d.polygon(poly, fill=(168, 196, 176), outline=FOREST)
    pins = [(95, 922, "2"), (250, 918, "3"), (395, 916, "5"),
            (520, 920, "8"), (150, 928, "1"), (300, 926, "7"),
            (430, 924, "11"), (560, 924, "12"), (210, 932, "9"),
            (350, 930, "10"), (480, 932, "4"), (120, 934, "6")]
    for px, py, lab in pins:
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=CREAM,
                  width=1)
        d.text((px, py - 6), lab, font=p.f["tag"], fill=CREAM, anchor="ma")
    # Timeline on the right.
    d.line([620, 884, 620, 968], fill=FOREST, width=2)
    p.text((636, 888), "THE DAY IN UTC", "kick", fill=FOREST)
    for i, (t, txt) in enumerate(TIMELINE):
        y = 906 + i * 10
        d.text((636, y), t, font=p.f["small_b"], fill=FOREST)
        d.text((716, y), txt, font=p.f["small"], fill=INK)


def draw_footer(p):
    d = p.d
    d.rectangle([0, 968, W, H], fill=INK)
    p.text((28, 972), "DATE CHECK — This page sums up SATURDAY 28 NOVEMBER "
           "2026: Saturday's events plus Friday's events first reported in "
           "Saturday's editions.", "foot", fill=CREAM)
    p.text((28, 986), "NOT THIS DAY: Kuwait drone strike (Thu 26 Nov) • "
           "nor'easter (26–27 Nov) • Spain results (Sun 29 Nov — preview "
           "only) • UK migration, de Cos, Guinea-Bissau (26–27 Nov).",
           "foot", fill=AMBER_LT)
    p.text((28, 1000), "TAGS: OFFICIAL = authority or wire • CONFIRMED = "
           "two sources • REPORTED = single report • CLAIM = unverified "
           "claim. 48 stories • 11 regions • Seed 20261128.",
           "foot", fill=CREAM)


def build(path):
    try:
        from PIL import Image  # noqa: F401
    except Exception:
        _fallback_png(path)
        return
    p = Page()
    draw_masthead(p)
    draw_hero(p)
    draw_leads(p)
    draw_board(p)
    draw_grid(p)
    draw_list(p)
    draw_map_timeline(p)
    draw_footer(p)
    p.grain()
    p.img.save(path, format="PNG", compress_level=1)


def main(argv):
    out = argv[1] if len(argv) > 1 else None
    if out is None:
        out = "/output/entry.png" if os.path.isdir("/output") else "out/entry.png"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    build(out)


if __name__ == "__main__":
    main(sys.argv)
