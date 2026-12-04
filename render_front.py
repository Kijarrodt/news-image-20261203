#!/usr/bin/env python3
"""Front page for Thursday 3 December 2026.

Draws a dense newspaper front page (1024x1024) summing up the day's world
news from the make.fun news edition of 2026-12-03: three lead stories, a
dozen medium cards, thirteen one-line briefs, a UTC timeline, a numbered
world map, a day-in-numbers panel and a date-check footer. Every picture on
the page is drawn here with Pillow primitives -- no photographs.

Run:  python3 render_front.py   (writes entry.png next to this file)
"""

import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / "entry.png"

PAGE_W, PAGE_H = 1024, 1024
SIDE = 26                      # side margin
CW = PAGE_W - 2 * SIDE         # content width

PAPER = (246, 241, 229)
INK = (22, 22, 22)
SOFT = (74, 74, 74)
FAINT = (120, 116, 104)
RED = (168, 30, 34)
NAVY = (22, 50, 74)
GOLD = (176, 130, 24)
RULE = (30, 30, 30)
OCEAN = (214, 229, 238)
LAND = (216, 203, 170)
LAND_EDGE = (172, 158, 122)

BADGE_FILL = {
    "CONFIRMED": (28, 118, 52),
    "OFFICIAL": (29, 78, 137),
    "REPORTED": (164, 102, 0),
    "CLAIM": (122, 46, 122),
}

FONT_DIR = Path("/usr/share/fonts/truetype")
SERIF_B = str(FONT_DIR / "dejavu" / "DejaVuSerif-Bold.ttf")
SERIF = str(FONT_DIR / "dejavu" / "DejaVuSerif.ttf")
SANS = str(FONT_DIR / "dejavu" / "DejaVuSans.ttf")
SANS_B = str(FONT_DIR / "dejavu" / "DejaVuSans-Bold.ttf")

_cache = {}


def fnt(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_line(draw, text, font, max_w):
    """Trim words off the end until the text fits max_w (one line)."""
    if draw.textlength(text, font=font) <= max_w:
        return text
    words = text.split()
    while words and draw.textlength(" ".join(words) + " …", font=font) > max_w:
        words.pop()
    return " ".join(words) + " …"


def draw_lines(draw, x, y, lines, font, fill=INK, leading=None):
    """Draw stacked lines; returns the y just below the last line."""
    step = leading or int(font.size * 1.22)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += step
    return y


def chip(draw, x, y, label, size=9):
    """Small filled badge; returns the x just past the chip."""
    font = fnt(SANS_B, size)
    pad, h = 5, size + 6
    w = int(draw.textlength(label, font=font)) + 2 * pad
    draw.rounded_rectangle([x, y, x + w, y + h], radius=2,
                           fill=BADGE_FILL[label])
    draw.text((x + pad, y + 3), label, font=font, fill=(255, 255, 255))
    return x + w


def rule(draw, y, weight=2, x0=None, x1=None):
    draw.line([(x0 or SIDE, y), (x1 or PAGE_W - SIDE, y)],
              fill=RULE, width=weight)


# ---------------------------------------------------------------- stories

LEADS = [
    dict(tag="UKRAINE", badge="CONFIRMED", credit="Kyiv Post · SCMP",
         head="Russian drone hits Kyiv mall, 5 killed",
         deck=("Shahed drone struck the Oasis mall in Obolon minutes after an "
               "all-clear; 31 hurt. Third straight day of daytime strikes on "
               "the capital.")),
    dict(tag="CLIMATE", badge="CONFIRMED", credit="AFP · The Guardian",
         head="November passes 2°C for the first time",
         deck=("Copernicus puts November at about 2.05°C above pre-industrial "
               "levels — the largest monthly anomaly on record.")),
    dict(tag="INDIA", badge="CONFIRMED", credit="AP · Reuters",
         head="India votes to enlarge parliament to 850 seats",
         deck=("Upper house backs the bill 177–65; lower house passed it "
               "363–166. One-third of seats reserved for women.")),
]

MEDIUM = [
    dict(tag="NORTH AMERICA", badge="CONFIRMED", credit="UPI · Independent",
         head="US jobless claims lowest since 1969",
         deck="Weekly claims fell to 181,000; economists had expected a rise."),
    dict(tag="EUROPE", badge="CONFIRMED", credit="Reuters · EU Council",
         head="EU agrees to curb Russian visas",
         deck="Non-essential travel cut to a minimum; combatants banned."),
    dict(tag="TECH", badge="CONFIRMED", credit="Straits Times · BNN",
         head="Huang grilled on chip smuggling",
         deck="Nvidia chief tells Senate chips are smuggled abroad."),
    dict(tag="MIDDLE EAST", badge="CONFIRMED", credit="Anadolu · Roya",
         head="Gaza storm floods 22,500 tents",
         deck="67 displacement sites hit; a 5-year-old boy drowned."),
    dict(tag="ASIA", badge="CONFIRMED", credit="AP · CNN",
         head="Nepal declares 3,915 flood missing dead",
         deck="August glacier floods: 623 foreigners among the dead."),
    dict(tag="ASIA", badge="CONFIRMED", credit="AP · teleSUR",
         head="Kim wraps first China state visit since 1982",
         deck="North Korean leader leaves Beijing by train after three days."),
    dict(tag="AFRICA", badge="CONFIRMED", credit="BBC · IRC",
         head="Rebels force 1,725 to flee eastern DRC",
         deck="Kabila-linked fighters take two towns north of Uvira."),
    dict(tag="AMERICAS", badge="CONFIRMED", credit="Wash. Post · Rio Times",
         head="Brazil enacts sweeping security amendment",
         deck="Congress rewrites Article 144; new security ministry created."),
    dict(tag="OCEANIA", badge="CONFIRMED", credit="Geoscience Australia",
         head="M5.3 quake shakes Queensland coast",
         deck="Tremor off Mackay felt from Gladstone to Townsville."),
    dict(tag="SPACE", badge="CONFIRMED", credit="NASA · Space",
         head="Europa Clipper completes Earth flyby",
         deck="Gravity assist sends NASA probe toward Jupiter, arrival 2030."),
    dict(tag="CLIMATE", badge="CONFIRMED", credit="WMO · BBC",
         head="UN: El Niño strongest since 1950",
         deck="WMO sees near-100% chance it persists into 2027."),
    dict(tag="MIDDLE EAST", badge="CONFIRMED", credit="Al Jazeera · BNO",
         head="Houthi debris hits Riyadh tower",
         deck="Four hurt as Saudi defences intercept the missile."),
]

BRIEFS = [
    ("CONFIRMED", "Guardian · DW", "EU faults Meta over AI scam ads"),
    ("REPORTED", "Novinite", "Denmark joins France's nuclear pact"),
    ("CONFIRMED", "Reuters · Al Jazeera", "Joint force retakes Carrefour plant in Haiti"),
    ("CONFIRMED", "Guardian · Fox Business", "Trump signs bipartisan permitting bill"),
    ("CONFIRMED", "Bloomberg · WSJ", "BHP, Lundin approve $8.7bn copper mine"),
    ("REPORTED", "News Minimalist", "Brent falls 2.5% to $92.94 on US supply"),
    ("REPORTED", "AP", "Wall St mixed: Nasdaq +0.3%, Dow −0.2%"),
    ("OFFICIAL", "US Treasury", "Yen breaches 161; US-Japan FX talks"),
    ("REPORTED", "Guardian", "Hezbollah bans flaunt in Beirut"),
    ("CLAIM", "CBS", "Iran mine alleged at Hormuz; US doubts"),
    ("CONFIRMED", "Malaysiakini · STAR", "Court acquits ex-PM Muhyiddin"),
    ("CONFIRMED", "Wash. Post", "Ethiopia ratifies executive presidency"),
    ("CONFIRMED", "FIDE · NDTV", "Chess Game 8 drawn; Sindarov leads 5–3"),
]

NUMBERS = [
    ("5", "killed in Kyiv mall drone strike"),
    ("2.05°C", "November anomaly, first month past 2°C"),
    ("181,000", "US jobless claims, lowest since 1969"),
    ("850", "seats in India's enlarged lower house"),
    ("3,915", "Nepal flood missing declared dead"),
    ("22,500", "tents flooded in Gaza storm"),
]

# (number, lat, lon, label) -- lat/lon from the news edition's geo fields
# (Washington and Beirut use their capital coordinates).
PINS = [
    (1, 50.45, 30.52, "Kyiv"), (2, 31.50, 34.47, "Gaza"),
    (3, 20.59, 78.96, "New Delhi"), (4, 35.86, 104.20, "Beijing"),
    (5, 28.39, 84.12, "Kathmandu"), (6, -4.04, 21.76, "Uvira"),
    (7, -14.24, -51.93, "Brasília"), (8, -20.92, 142.70, "Mackay"),
    (9, 24.71, 46.68, "Riyadh"), (10, 48.86, 2.35, "Paris"),
    (11, 38.90, -77.04, "Washington"), (12, 33.89, 35.50, "Beirut"),
]

TIMELINE = [
    ("02:20", "M5.3 quake off Mackay"),
    ("DAYTIME", "Kyiv mall drone strike"),
    ("20:14", "Europa Clipper Earth flyby"),
    ("21:00", "Wall Street closes mixed"),
]


# ------------------------------------------------------------- illustrations

def kyiv_scene(draw, x, y, w, h):
    """Night skyline, a drone overhead, an explosion over the mall."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    for i in range(5):  # dusk bands
        draw.rectangle([x, y + h - i * 3, x + w, y + h], fill=(22 + i * 3, 50 + i * 2, 74))
    rng = random.Random(7)
    # stars
    for _ in range(26):
        sx, sy = x + rng.randint(4, w - 4), y + rng.randint(3, h // 3)
        draw.ellipse([sx, sy, sx + 2, sy + 2], fill=(235, 230, 200))
    # buildings
    bx = x + 6
    while bx < x + w - 30:
        bw = rng.randint(34, 62)
        bh = rng.randint(h // 3, int(h * 0.72))
        by = y + h - bh
        draw.rectangle([bx, by, bx + bw, y + h], fill=(13, 26, 40))
        for wy in range(by + 8, y + h - 8, 13):
            for wx in range(bx + 6, bx + bw - 6, 11):
                if rng.random() < 0.42:
                    draw.rectangle([wx, wy, wx + 4, wy + 6],
                                   fill=(250, 205, 90))
        bx += bw + 7
    # mall block, low and wide, right of centre
    mx, mw, mh = x + int(w * 0.58), int(w * 0.34), 34
    draw.rectangle([mx, y + h - mh, mx + mw, y + h], fill=(24, 38, 54))
    draw.rectangle([mx, y + h - mh, mx + mw, y + h - mh + 4], fill=(52, 74, 96))
    # explosion above the mall -- kept inside the scene box
    ex, ey = mx + mw // 2, y + h - mh - 14
    for r, col in ((38, (168, 30, 34)), (28, (226, 88, 34)),
                   (18, (250, 178, 60)), (9, (255, 232, 150))):
        draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)
    for sx, sy, sr in ((ex - 44, ey - 22, 12), (ex + 40, ey - 26, 14),
                       (ex + 26, ey - 34, 10)):
        draw.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                     fill=(96, 96, 96))
    # drone silhouette, upper left
    dx, dy = x + int(w * 0.16), y + 16
    draw.line([(dx - 22, dy - 8), (dx + 22, dy + 8)], fill=(8, 12, 18), width=3)
    draw.line([(dx - 22, dy + 8), (dx + 22, dy - 8)], fill=(8, 12, 18), width=3)
    for ox, oy in ((-22, -8), (22, 8), (-22, 8), (22, -8)):
        draw.ellipse([dx + ox - 6, dy + oy - 2, dx + ox + 6, dy + oy + 2],
                     fill=(60, 60, 60))
    draw.ellipse([dx - 5, dy - 4, dx + 5, dy + 4], fill=(8, 12, 18))


def climate_bars(draw, x, y, w, h):
    """Monthly anomaly bars rising to a red record bar past a 2°C line."""
    draw.rectangle([x, y, x + w, y + h], fill=(238, 234, 222))
    base = y + h - 8
    vals = [0.9, 1.1, 1.0, 1.3, 1.2, 1.5, 1.4, 1.6, 1.7, 1.8, 1.9, 2.05]
    bw = w / len(vals)
    for i, v in enumerate(vals):
        bh = (v / 2.3) * (h - 18)
        col = RED if i == len(vals) - 1 else (52, 96, 140)
        draw.rectangle([x + i * bw + 2, base - bh, x + (i + 1) * bw - 2, base],
                       fill=col)
    dash_y = base - (2.0 / 2.3) * (h - 18)
    for dx in range(x, x + w, 8):
        draw.line([(dx, dash_y), (dx + 4, dash_y)], fill=RED, width=1)
    draw.text((x + 4, dash_y + 2), "2°C", font=fnt(SANS_B, 9), fill=RED)


def parliament_dome(draw, x, y, w, h):
    """Stylised parliament hall: dome, colonnade, saffron band.

    Everything is drawn inside the (x, y, w, h) box: the dome's top sits
    a few pixels below the box's top edge.
    """
    draw.rectangle([x, y, x + w, y + h], fill=(238, 234, 222))
    cx = x + w // 2
    base = y + h - 4
    draw.rectangle([x + 8, base - 8, x + w - 8, base], fill=(120, 84, 48))
    for i in range(7):
        px = x + 16 + i * ((w - 32) // 6)
        draw.rectangle([px, base - 22, px + 5, base - 8], fill=(150, 110, 66))
    draw.rectangle([x + 10, base - 26, x + w - 10, base - 22], fill=(150, 110, 66))
    draw.pieslice([cx - 20, base - 40, cx + 20, base], 180, 360,
                  fill=(176, 92, 24))
    draw.rectangle([cx - 20, base - 22, cx + 20, base - 20], fill=(176, 92, 24))


CONTINENTS = {
    # rough lon/lat outlines, equirectangular
    "north_america": [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69),
                      (-85, 66), (-80, 62), (-76, 58), (-70, 44), (-75, 35),
                      (-80, 26), (-86, 21), (-92, 15), (-97, 16), (-105, 20),
                      (-114, 29), (-125, 40), (-125, 49), (-135, 58),
                      (-155, 58), (-165, 60)],
    "south_america": [(-79, 9), (-72, 11), (-62, 9), (-52, 5), (-44, -3),
                      (-35, -8), (-40, -20), (-48, -28), (-58, -35),
                      (-65, -41), (-70, -52), (-73, -44), (-72, -30),
                      (-70, -18), (-77, -4), (-81, 3)],
    "africa": [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31),
               (35, 28), (43, 12), (51, 11), (46, -1), (40, -10), (36, -18),
               (33, -26), (27, -33), (19, -35), (15, -27), (12, -18),
               (9, -1), (9, 4), (-8, 4), (-13, 8)],
    "europe": [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57),
               (12, 56), (18, 56), (21, 59), (24, 60), (28, 62), (30, 70),
               (40, 68), (44, 68), (40, 60), (36, 56), (30, 46), (28, 44),
               (23, 40), (19, 42), (12, 44), (3, 42)],
    "asia": [(44, 68), (60, 69), (75, 72), (95, 76), (115, 73), (135, 71),
             (160, 69), (178, 66), (170, 60), (162, 56), (158, 53),
             (142, 50), (140, 40), (130, 33), (122, 30), (120, 23),
             (109, 18), (105, 9), (100, 6), (95, 16), (90, 22), (85, 19),
             (80, 13), (76, 8), (72, 20), (66, 25), (60, 25), (52, 26),
             (48, 30), (44, 39), (40, 42), (36, 36), (35, 42), (40, 46),
             (44, 58), (44, 68)],
    "australia": [(114, -22), (114, -32), (120, -34), (130, -32), (137, -35),
                  (140, -38), (147, -39), (150, -37), (153, -27), (150, -22),
                  (146, -19), (142, -11), (137, -12), (135, -15), (130, -13),
                  (126, -14), (122, -17), (117, -20)],
}


def world_map(draw, x, y, w, h, pins):
    """Pale ocean, tan continents, numbered red pins."""
    draw.rectangle([x, y, x + w, y + h], fill=OCEAN)
    lat_top, lat_bot = 78.0, -56.0

    def proj(lon, lat):
        px = x + (lon + 170.0) / 360.0 * w
        py = y + (lat_top - lat) / (lat_top - lat_bot) * h
        return px, py

    for poly in CONTINENTS.values():
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=LAND, outline=LAND_EDGE)
    num_font = fnt(SANS_B, 8)
    for num, lat, lon, _label in pins:
        px, py = proj(lon, lat)
        r = 8
        draw.ellipse([px - r, py - r, px + r, py + r],
                     fill=RED, outline=(255, 255, 255), width=1)
        tw = draw.textlength(str(num), font=num_font)
        draw.text((px - tw / 2, py - 5), str(num), font=num_font,
                  fill=(255, 255, 255))
    return proj


# ------------------------------------------------------------------- page

def masthead(draw, y):
    draw.text((PAGE_W // 2, y), "T H E   W O R L D   T O D A Y",
              font=fnt(SANS_B, 15), fill=INK, anchor="ma")
    y += 22
    draw.text((PAGE_W // 2, y), "THURSDAY, 3 DECEMBER 2026",
              font=fnt(SERIF_B, 44), fill=RED, anchor="ma")
    y += 58
    rule(draw, y, 3)
    rule(draw, y + 5, 1)
    y += 12
    stats = ("28 STORIES  ·  7 REGIONS  ·  ALL FROM THIS ONE DAY      "
             "EUROPE 4  ·  MIDDLE EAST 4  ·  ASIA 5  ·  AFRICA 2  ·  "
             "AMERICAS 6  ·  OCEANIA 1  ·  WORLD 6")
    draw.text((PAGE_W // 2, y), stats, font=fnt(SANS_B, 11), fill=INK,
              anchor="ma")
    return y + 20


def timeline_band(draw, y):
    draw.rectangle([SIDE, y, PAGE_W - SIDE, y + 24], fill=NAVY)
    draw.text((SIDE + 8, y + 6), "TIMELINE (UTC)", font=fnt(SANS_B, 10),
              fill=(232, 196, 90))
    tx = SIDE + 108
    for when, what in TIMELINE:
        draw.text((tx, y + 6), when, font=fnt(SANS_B, 10), fill=(232, 196, 90))
        tx += int(draw.textlength(when, font=fnt(SANS_B, 10))) + 5
        draw.text((tx, y + 6), what, font=fnt(SANS, 10), fill=(255, 255, 255))
        tx += int(draw.textlength(what, font=fnt(SANS, 10))) + 18
    return y + 32


def hero(draw, y):
    story = LEADS[0]
    ill_h = 100
    kyiv_scene(draw, SIDE, y, CW, ill_h)
    y += ill_h + 8
    end = chip(draw, SIDE, y, story["badge"], 10)
    draw.text((end + 7, y + 1), f"{story['tag']}  ·  {story['credit']}",
              font=fnt(SANS_B, 10), fill=NAVY)
    y += 20
    draw.text((SIDE, y), story["head"].upper(), font=fnt(SERIF_B, 29),
              fill=INK)
    y += 38
    deck_lines = wrap(draw, story["deck"], fnt(SANS, 14), CW)
    y = draw_lines(draw, SIDE, y, deck_lines, fnt(SANS, 14), SOFT, 18)
    return y + 6


def lead_pair(draw, y):
    box_w = (CW - 12) // 2
    top = y
    for i, story in enumerate(LEADS[1:]):
        bx = SIDE + i * (box_w + 12)
        if story["tag"] == "CLIMATE":
            climate_bars(draw, bx, top, box_w, 44)
        else:
            parliament_dome(draw, bx, top, box_w, 44)
        by = top + 50
        end = chip(draw, bx, by, story["badge"], 9)
        draw.text((end + 6, by + 1), f"{story['tag']}  ·  {story['credit']}",
                  font=fnt(SANS_B, 9), fill=NAVY)
        hy = by + 17
        head_lines = wrap(draw, story["head"], fnt(SERIF_B, 19), box_w)
        hy = draw_lines(draw, bx, hy, head_lines, fnt(SERIF_B, 19), INK, 22)
        deck_lines = wrap(draw, story["deck"], fnt(SANS, 12), box_w)
        draw_lines(draw, bx, hy + 2, deck_lines, fnt(SANS, 12), SOFT, 15)
    return top + 50 + 17 + 44 + 32


def section_head(draw, y, title):
    draw.text((SIDE, y), title, font=fnt(SANS_B, 13), fill=INK)
    rule(draw, y + 18, 2)
    return y + 26


def medium_grid(draw, y):
    col_w = (CW - 12) // 2
    row_h = 33
    for idx, story in enumerate(MEDIUM):
        col, row = idx % 2, idx // 2
        bx = SIDE + col * (col_w + 12)
        by = y + row * row_h
        end = chip(draw, bx, by, story["badge"], 8)
        draw.text((end + 5, by), story["head"], font=fnt(SERIF_B, 14),
                  fill=INK)
        deck = fit_line(draw, f"{story['credit']} — {story['deck']}",
                        fnt(SANS, 10), col_w)
        draw.text((bx, by + 18), deck, font=fnt(SANS, 10), fill=SOFT)
    return y + 6 * row_h


def briefs(draw, y):
    col_w = (CW - 12) // 2
    row_h = 14
    for idx, (badge, credit, head) in enumerate(BRIEFS):
        col, row = idx % 2, idx // 2
        bx = SIDE + col * (col_w + 12)
        by = y + row * row_h
        end = chip(draw, bx, by, badge, 7)
        head_font, cred_font = fnt(SANS_B, 11), fnt(SANS, 9)
        shown_credit = credit
        used = (end - bx) + 5 + draw.textlength(head, font=head_font) + 6
        if used + draw.textlength(shown_credit, font=cred_font) > col_w:
            shown_credit = credit.split(" · ")[0]
        if used + draw.textlength(shown_credit, font=cred_font) > col_w:
            shown_credit = ""
        draw.text((end + 5, by - 1), head, font=head_font, fill=INK)
        if shown_credit:
            tw = draw.textlength(head, font=head_font)
            draw.text((end + 5 + tw + 6, by), shown_credit, font=cred_font,
                      fill=FAINT)
    rows = (len(BRIEFS) + 1) // 2
    return y + rows * row_h


def bottom_band(draw, y):
    map_w, gap = 556, 12
    num_x = SIDE + map_w + gap
    num_w = PAGE_W - SIDE - num_x
    draw.text((SIDE, y), "WHERE IT HAPPENED", font=fnt(SANS_B, 12), fill=INK)
    draw.text((num_x, y), "THE DAY IN NUMBERS", font=fnt(SANS_B, 12),
              fill=INK)
    my = y + 18
    world_map(draw, SIDE, my, map_w, 74, PINS)
    legend = "  ".join(f"{n} {label}" for n, _la, _lo, label in PINS)
    draw.text((SIDE, my + 78), legend, font=fnt(SANS, 9), fill=SOFT)
    ny = my
    cell_w = num_w // 3
    for i, (big, label) in enumerate(NUMBERS):
        col, row = i % 3, i // 3
        cx = num_x + col * cell_w
        cy = ny + row * 42
        draw.text((cx, cy), big, font=fnt(SERIF_B, 15), fill=RED)
        lab_lines = wrap(draw, label, fnt(SANS, 8), cell_w - 4)
        draw_lines(draw, cx, cy + 19, lab_lines[:2], fnt(SANS, 8), SOFT, 10)
    return my + 92


def footer(draw, y):
    rule(draw, y, 2)
    y += 6
    draw.text((SIDE, y), "DATE CHECK —", font=fnt(SANS_B, 10), fill=RED)
    dc = ("NOT included: November's heat record covers the whole month, not "
          "3 Dec alone; Nepal's floods were in August — only the death "
          "declaration is 3 Dec news; Kim arrived in Beijing Tue 1 Dec — "
          "only his departure is 3 Dec news. All 28 stories above happened "
          "on, or were first reported on, Thu 3 Dec 2026.")
    y = draw_lines(draw, SIDE + 92, y, wrap(draw, dc, fnt(SANS, 10), CW - 92),
                   fnt(SANS, 10), SOFT, 13)
    y += 3
    lx = SIDE
    draw.text((lx, y), "HOW SURE:", font=fnt(SANS_B, 10), fill=INK)
    lx += 62
    for label, meaning in (("CONFIRMED", "2+ outlets"),
                           ("OFFICIAL", "official statement"),
                           ("REPORTED", "one outlet"),
                           ("CLAIM", "one party's claim")):
        lx = chip(draw, lx, y - 1, label, 8) + 4
        draw.text((lx, y), meaning, font=fnt(SANS, 9), fill=SOFT)
        lx += int(draw.textlength(meaning, font=fnt(SANS, 9))) + 12
    y += 16
    draw.text((SIDE, y),
              "Sources: Reuters, AP, AFP, BBC, The Guardian, Anadolu, NASA, "
              "FIDE, WMO, US Labor, EU Council — make.fun news edition, 3 Dec 2026.",
              font=fnt(SANS, 9), fill=FAINT)
    return y + 13


def build():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)
    y = 12
    y = masthead(draw, y)
    y = timeline_band(draw, y)
    y = hero(draw, y)
    y = lead_pair(draw, y)
    y = section_head(draw, y, "MORE TOP STORIES")
    y = medium_grid(draw, y)
    y = section_head(draw, y, "ALSO ON")
    y = briefs(draw, y)
    y = bottom_band(draw, y + 4)
    y = footer(draw, y + 2)
    img.save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT}  final y={y} / {PAGE_H}")


if __name__ == "__main__":
    build()
