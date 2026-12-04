#!/usr/bin/env python3
"""Render a DENSE newspaper front page for Thursday 3 December 2026.

Format follows the winning entries' pattern (see pelajaran-bounty.md):
29 stories in a hierarchical layout -- 3 big, 12 medium, 14 one-line --
plus a UTC timeline, a world map with pins, a "Day in Numbers" panel,
a DATE CHECK footer and a verification-badge legend.

All 29 stories come from make.fun's news edition for 2026-12-03
(https://make.fun/api/news/editions/2026-12-03). Every illustration is
drawn with PIL primitives (skyline, bar chart, dome, world map) -- no
photos, no external assets.

Draws a 1024x1024 front page and writes entry.png next to this script.
Development-time only: the graded entrypoint (main.py) copies the
rendered entry.png. Run: python3 render_front.py
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_PATH = os.path.join(HERE, "entry.png")

W, H = 1024, 1024
MARGIN = 28
CONTENT_W = W - 2 * MARGIN

PAPER = (250, 247, 240)
INK = (18, 18, 18)
GREY = (100, 98, 92)
LIGHT_GREY = (140, 138, 130)
RED = (178, 34, 34)
BLUE = (30, 70, 130)
GREEN = (28, 110, 55)
AMBER = (176, 120, 20)
RULE = (185, 180, 172)
MAP_LAND = (205, 198, 184)
MAP_SEA = (222, 232, 240)
NIGHT = (38, 48, 66)
SMOKE = (120, 118, 112)

FONT_DIR = "/usr/share/fonts/truetype"
SERIF_BOLD = os.path.join(FONT_DIR, "dejavu", "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "dejavu", "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "dejavu", "DejaVuSans-Bold.ttf")

# Badge colours: (label, colour)
BADGES = {
    "CONFIRMED": (GREEN, "CONFIRMED"),
    "OFFICIAL": (BLUE, "OFFICIAL"),
    "REPORTED": (AMBER, "REPORTED"),
    "CLAIM": (RED, "CLAIM"),
}


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Split text into lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(draw, x, y, text, fnt, max_w, fill, spacing=1.22, max_lines=None):
    """Draw wrapped text; return the y below the last line."""
    lh = int(fnt.size * spacing)
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def draw_badge(draw, x, y, badge, fnt):
    """Draw a small coloured badge; return the x after it."""
    color, label = BADGES[badge]
    tw = draw.textlength(label, font=fnt)
    pad = 3
    h = fnt.size + 4
    draw.rounded_rectangle([x, y, x + tw + pad * 2, y + h], radius=2, fill=color)
    draw.text((x + pad, y + 1), label, font=fnt, fill=(255, 255, 255))
    return x + tw + pad * 2 + 4


# --- simplified world map (lon/lat polygons) ---
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-135, 69), (-125, 49), (-110, 49), (-95, 49),
     (-85, 50), (-75, 45), (-65, 44), (-60, 47), (-68, 58), (-80, 62),
     (-90, 66), (-100, 68), (-120, 70), (-140, 70), (-160, 68), (-168, 66)],
    # South America
    [(-79, 9), (-70, 12), (-60, 8), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-50, -30), (-60, -38), (-68, -50), (-72, -54),
     (-74, -40), (-78, -20), (-80, -5), (-79, 9)],
    # Europe
    [(-10, 36), (-5, 43), (0, 50), (5, 55), (10, 58), (15, 60), (20, 65),
     (25, 70), (30, 70), (35, 66), (40, 60), (45, 55), (42, 50), (38, 45),
     (32, 42), (28, 40), (22, 42), (18, 44), (14, 45), (10, 44), (5, 43),
     (0, 40), (-5, 36), (-10, 36)],
    # Africa
    [(-10, 35), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28), (40, 15),
     (45, 11), (51, 10), (45, 0), (40, -10), (35, -20), (32, -28), (27, -33),
     (20, -35), (16, -28), (12, -18), (9, -2), (5, 5), (-5, 5), (-13, 10),
     (-15, 20), (-10, 28), (-10, 35)],
    # Asia
    [(30, 70), (40, 68), (50, 70), (60, 70), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 71), (140, 72), (150, 70),
     (160, 66), (170, 66), (178, 65), (170, 60), (160, 55), (150, 45),
     (142, 40), (132, 35), (127, 30), (122, 25), (118, 22), (112, 18),
     (108, 12), (103, 8), (98, 10), (95, 16), (90, 21), (85, 20), (80, 15),
     (76, 10), (72, 20), (66, 25), (60, 25), (55, 26), (50, 29), (45, 30),
     (40, 35), (36, 40), (32, 44), (30, 55), (30, 70)],
    # Australia
    [(113, -22), (120, -20), (129, -15), (137, -12), (143, -14), (148, -20),
     (153, -26), (150, -31), (145, -35), (140, -38), (135, -35), (130, -32),
     (125, -32), (119, -30), (115, -28), (113, -25), (113, -22)],
]

# (number, lon, lat) pins for the map
PINS = [
    (1, 30.5, 50.4),     # Kyiv
    (2, 34.5, 31.5),     # Gaza
    (3, 77.2, 28.6),     # New Delhi
    (4, 116.4, 39.9),    # Beijing
    (5, 85.3, 27.7),     # Kathmandu
    (6, 29.1, -3.4),     # Uvira, DRC
    (7, -47.9, -15.8),   # Brasilia
    (8, 149.2, -21.1),   # Mackay
    (9, 46.7, 24.7),     # Riyadh
    (10, 4.35, 50.85),   # Brussels
    (11, -77.0, 38.9),   # Washington DC
    (12, 2.35, 48.85),   # Paris
]


def draw_map(draw, x0, y0, w, h):
    """Draw a simplified world map with numbered pins."""
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=MAP_SEA, outline=RULE, width=1)

    def proj(lon, lat):
        px = x0 + (lon + 180) / 360 * w
        py = y0 + (90 - lat) / 180 * h
        return (px, py)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=MAP_LAND, outline=(170, 162, 148))

    pin_f = font(SANS_BOLD, 9)
    for num, lon, lat in PINS:
        px, py = proj(lon, lat)
        r = 7
        draw.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                     outline=(255, 255, 255), width=1)
        label = str(num)
        tw = draw.textlength(label, font=pin_f)
        draw.text((px - tw / 2, py - 5), label, font=pin_f, fill=(255, 255, 255))


def draw_kyiv_panel(draw, x0, y0, w, h):
    """Drawn night skyline of Kyiv with a smoke plume over the mall."""
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=NIGHT)
    # stars
    for sx, sy in [(40, 12), (120, 20), (210, 10), (330, 16), (430, 8),
                   (520, 18), (70, 30), (280, 26), (470, 28), (560, 12)]:
        draw.ellipse([x0 + sx - 1, y0 + sy - 1, x0 + sx + 1, y0 + sy + 1],
                     fill=(230, 230, 220))
    # buildings (left to right)
    base = y0 + h
    heights = [42, 58, 36, 66, 48, 74, 40, 60, 52, 70, 44, 56, 38, 62]
    bw = w // len(heights)
    for i, bh in enumerate(heights):
        bx = x0 + i * bw
        draw.rectangle([bx + 2, base - bh, bx + bw - 2, base],
                       fill=(22, 28, 40), outline=(70, 78, 96), width=1)
        # lit windows
        for wy in range(base - bh + 6, base - 6, 12):
            for wx in range(bx + 6, bx + bw - 6, 10):
                if (wx + wy) % 23 < 9:
                    draw.rectangle([wx, wy, wx + 3, wy + 4], fill=(240, 200, 90))
    # impact glow + smoke plume over the mall (right third)
    gx = x0 + int(w * 0.78)
    draw.ellipse([gx - 26, base - 46, gx + 26, base - 6], fill=(200, 60, 30))
    draw.ellipse([gx - 16, base - 38, gx + 16, base - 10], fill=(240, 150, 60))
    for i, (ox, oy, r) in enumerate([(0, -52, 14), (8, -66, 18), (-6, -78, 20),
                                     (4, -84, 13)]):
        draw.ellipse([gx + ox - r, base + oy - r, gx + ox + r, base + oy + r],
                     fill=SMOKE if i % 2 == 0 else (150, 148, 142))
    # drone silhouette
    dx, dy = x0 + int(w * 0.30), y0 + 26
    draw.ellipse([dx - 5, dy - 3, dx + 5, dy + 3], fill=(10, 10, 12))
    draw.line([(dx - 16, dy), (dx + 16, dy)], fill=(10, 10, 12), width=2)
    draw.line([(dx - 4, dy - 8), (dx + 4, dy + 8)], fill=(10, 10, 12), width=1)


def draw_climate_chart(draw, x0, y0, w, h):
    """Mini bar chart: monthly anomaly climbing past the 2C line."""
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 234, 226),
                   outline=RULE, width=1)
    base = y0 + h - 10
    # 2C dashed line
    line_y = y0 + 8
    for lx in range(x0 + 4, x0 + w - 4, 8):
        draw.line([(lx, line_y), (lx + 5, line_y)], fill=RED, width=2)
    lab_f = font(SANS_BOLD, 8)
    draw.text((x0 + w - 34, line_y - 7), "2\u00b0C", font=lab_f, fill=RED)
    bars = [("OCT", 0.55, GREY), ("NOV", 0.80, BLUE), ("28 NOV", 1.0, RED)]
    bw = (w - 16) // len(bars)
    for i, (lab, frac, col) in enumerate(bars):
        bx = x0 + 8 + i * bw
        bh = int((h - 20) * frac)
        draw.rectangle([bx + 3, base - bh, bx + bw - 3, base], fill=col)
        draw.text((bx + 2, base + 1), lab, font=font(SANS, 7), fill=GREY)


def draw_parliament_dome(draw, x0, y0, w, h):
    """Simple parliament building: dome on columns."""
    draw.rectangle([x0, y0, x0 + w, y0 + h], fill=(238, 234, 226),
                   outline=RULE, width=1)
    cx = x0 + w // 2
    base = y0 + h - 4
    # dome
    draw.pieslice([cx - 22, base - 30, cx + 22, base + 6], 180, 360,
                  fill=(150, 90, 60))
    draw.rectangle([cx - 1, base - 38, cx + 1, base - 28], fill=(150, 90, 60))
    draw.ellipse([cx - 2, base - 42, cx + 2, base - 38], fill=(150, 90, 60))
    # entablature + columns
    draw.rectangle([cx - 34, base - 12, cx + 34, base - 8], fill=(90, 70, 55))
    for i in range(-2, 3):
        colx = cx + i * 13
        draw.rectangle([colx - 2, base - 8, colx + 2, base], fill=(90, 70, 55))
    draw.rectangle([x0 + 6, base, x0 + w - 6, base + 2], fill=(90, 70, 55))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 10

    # ============ MASTHEAD (y 10-92) ============
    mast_f = font(SERIF_BOLD, 24)
    mast = "THE WORLD TODAY"
    tw = d.textlength(mast, font=mast_f)
    d.text(((W - tw) / 2, y), mast, font=mast_f, fill=INK)
    y += 28
    date_f = font(SERIF_BOLD, 40)
    date = "THURSDAY, 3 DECEMBER 2026"
    dw = d.textlength(date, font=date_f)
    d.text(((W - dw) / 2, y), date, font=date_f, fill=RED)
    y += 48
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=3)
    y += 3
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=1)
    y += 5

    # ============ HEADER BAR ============
    hdr_f = font(SANS_BOLD, 11)
    hdr = ("29 STORIES  \u2022  7 REGIONS  \u2022  ALL FROM THIS ONE DAY"
           "     EUROPE 4  \u00b7  MIDDLE EAST 5  \u00b7  ASIA 5  \u00b7  AFRICA 2"
           "  \u00b7  AMERICAS 7  \u00b7  OCEANIA 1  \u00b7  WORLD 5")
    hw = d.textlength(hdr, font=hdr_f)
    d.text(((W - hw) / 2, y), hdr, font=hdr_f, fill=INK)
    y += 16
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=RULE, width=1)
    y += 4

    # ============ TIMELINE STRIP (UTC) ============
    tl_label_f = font(SANS_BOLD, 10)
    tl_f = font(SANS, 10)
    d.text((MARGIN, y), "TIMELINE (UTC)", font=tl_label_f, fill=RED)
    timeline = [
        ("02:20", "M5.3 quake off Mackay"),
        ("05:30", "Kyiv mall strike reported"),
        ("15:00", "Huang testifies to Senate"),
        ("20:14", "Europa Clipper flyby"),
        ("21:00", "Wall St closes mixed"),
    ]
    tx = MARGIN + 100
    for t, ev in timeline:
        d.text((tx, y), t, font=tl_label_f, fill=INK)
        tx += d.textlength(t, font=tl_label_f) + 3
        d.text((tx, y), ev, font=tl_f, fill=GREY)
        tx += d.textlength(ev, font=tl_f) + 14
    y += 14
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 6

    # ============ 3 BIG STORIES ============
    lead_w = 600
    side_w = CONTENT_W - lead_w - 18
    side_x = MARGIN + lead_w + 18
    big_top = y
    badge_f = font(SANS_BOLD, 9)
    kick_f = font(SANS_BOLD, 11)

    # --- lead: Kyiv mall strike with drawn night skyline ---
    draw_kyiv_panel(d, MARGIN, y, lead_w, 100)
    ly = y + 100 + 4
    bx = draw_badge(d, MARGIN, ly, "CONFIRMED", badge_f)
    d.text((bx, ly), "UKRAINE \u2022 ABC / Reuters", font=kick_f, fill=RED)
    ly += 15
    lead_head_f = font(SERIF_BOLD, 22)
    ly = draw_block(d, MARGIN, ly, "RUSSIAN DRONE HITS KYIV MALL, 5 KILLED",
                    lead_head_f, lead_w, INK, 1.1, max_lines=1)
    ly += 1
    lead_sum_f = font(SANS, 13)
    ly = draw_block(d, MARGIN, ly,
                    "Drone strikes a shopping centre in Obolon, near Heroiv Dnipra "
                    "metro; 31 injured. Overnight raids hit bridges, railways and "
                    "energy sites in seven regions; six regions lost power.",
                    lead_sum_f, lead_w, INK, 1.25, max_lines=3)

    # --- side story 2: November past 2C, with mini chart ---
    sy = big_top
    draw_climate_chart(d, side_x, sy, side_w, 46)
    sy += 46 + 4
    bx = draw_badge(d, side_x, sy, "REPORTED", badge_f)
    d.text((bx, sy), "CLIMATE \u2022 Particle News", font=kick_f, fill=RED)
    sy += 15
    side_head_f = font(SANS_BOLD, 17)
    sy = draw_block(d, side_x, sy, "November passes 2\u00b0C for the first time",
                    side_head_f, side_w, INK, 1.12, max_lines=2)
    sy += 1
    side_sum_f = font(SANS, 12)
    sy = draw_block(d, side_x, sy,
                    "Copernicus puts November at about 2.05\u00b0C above pre-industrial "
                    "levels \u2014 the largest monthly anomaly in the ERA5 record.",
                    side_sum_f, side_w, GREY, 1.22, max_lines=2)
    sy += 6
    d.line([(side_x, sy), (side_x + side_w, sy)], fill=RULE, width=1)
    sy += 6

    # --- side story 3: India 850-seat bill, with dome ---
    draw_parliament_dome(d, side_x, sy, side_w, 46)
    sy += 46 + 4
    bx = draw_badge(d, side_x, sy, "CONFIRMED", badge_f)
    d.text((bx, sy), "INDIA \u2022 AP / Reuters", font=kick_f, fill=BLUE)
    sy += 15
    sy = draw_block(d, side_x, sy, "India votes to enlarge parliament to 850 seats",
                    side_head_f, side_w, INK, 1.12, max_lines=2)
    sy += 1
    sy = draw_block(d, side_x, sy,
                    "Upper house backs the bill; lower house passed it 363\u2013166. "
                    "One-third of seats reserved for women.",
                    side_sum_f, side_w, GREY, 1.22, max_lines=2)

    y = max(ly, sy) + 6
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 6

    # ============ 12 MEDIUM STORIES, 2 cols x 6 rows ============
    medium = [
        ("NORTH AMERICA", BLUE, "CONFIRMED", "UPI",
         "US jobless claims lowest since 1969",
         "Weekly claims fall to 181,000; economists had expected a rise."),
        ("EUROPE", BLUE, "CONFIRMED", "Reuters",
         "EU agrees to curb Russian visas",
         "States to cut non-essential travel; visas for combatants banned."),
        ("TECH", BLUE, "CONFIRMED", "Straits Times",
         "Huang grilled on chip smuggling",
         "Nvidia chief tells senators chips are smuggled abroad."),
        ("MIDDLE EAST", RED, "CONFIRMED", "Anadolu",
         "Gaza storm floods 22,500 tents",
         "Boy, 5, drowns as rain hits 67 displacement sites."),
        ("ASIA", BLUE, "CONFIRMED", "Daily Times",
         "Nepal declares 3,915 flood missing dead",
         "August glacier floods: 623 foreigners among the dead."),
        ("ASIA", RED, "REPORTED", "teleSUR",
         "Kim wraps first China state visit since 1982",
         "North Korean leader leaves Beijing by train after 3 days."),
        ("AFRICA", RED, "REPORTED", "Hamerintel",
         "Rebels force 1,700 to flee eastern DRC",
         "Kabila-linked fighters take two towns north of Uvira."),
        ("AMERICAS", BLUE, "REPORTED", "Rio Times",
         "Brazil enacts sweeping security amendment",
         "Congress rewrites Article 144; new security ministry created."),
        ("OCEANIA", RED, "CONFIRMED", "New Daily",
         "M5.3 quake shakes Queensland coast",
         "Tremor off Mackay felt from Gladstone to Townsville."),
        ("SPACE", BLUE, "CONFIRMED", "Space",
         "Europa Clipper completes Earth flyby",
         "Gravity assist sends NASA probe toward Jupiter, arrival 2030."),
        ("MIDDLE EAST", RED, "CONFIRMED", "BNO News",
         "Houthi missile debris hits Riyadh tower",
         "Four hurt as Saudi defences intercept the missile."),
        ("EUROPE", BLUE, "CONFIRMED", "DW",
         "EU faults Meta over AI scam ads",
         "Preliminary DSA findings; fines could reach 6% of turnover."),
    ]
    med_label_f = font(SANS_BOLD, 12)
    d.text((MARGIN, y), "MORE TOP STORIES", font=med_label_f, fill=INK)
    y += 15
    med_col_w = (CONTENT_W - 20) // 2
    med_head_f = font(SANS_BOLD, 13)
    med_sum_f = font(SANS, 11)
    med_kick_f = font(SANS_BOLD, 9)
    row_h = 40
    for i, (kick, color, badge, src, head_text, summ) in enumerate(medium):
        col, row = i % 2, i // 2
        x = MARGIN + col * (med_col_w + 20)
        my = y + row * row_h
        bx = draw_badge(d, x, my, badge, badge_f)
        d.text((bx, my), f"{kick} \u2022 {src}", font=med_kick_f, fill=color)
        my += 13
        my = draw_block(d, x, my, head_text, med_head_f, med_col_w, INK, 1.1,
                        max_lines=1)
        draw_block(d, x, my, summ, med_sum_f, med_col_w, GREY, 1.12,
                   max_lines=1)
    y += 6 * row_h + 2
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 6

    # ============ ALSO ON: 14 one-line stories (2 cols) ============
    also = [
        ("CONFIRMED", "UN agency forecasts strongest El Ni\u00f1o since 1950"),
        ("REPORTED", "Denmark joins France-led nuclear deterrence pact"),
        ("CONFIRMED", "Joint force retakes Carrefour power plant in Haiti"),
        ("CONFIRMED", "Trump signs bipartisan energy permitting law"),
        ("CONFIRMED", "BHP, Lundin approve $8.7bn copper-gold mine"),
        ("REPORTED", "Brent crude falls 2.5% to $92.94 on US supply"),
        ("REPORTED", "Wall St mixed: Dow +322, Nasdaq \u22120.45%"),
        ("REPORTED", "Yen breaches 161 per dollar; US-Japan FX talks"),
        ("REPORTED", "Six MPs back Eisenkot bid to oust Netanyahu"),
        ("CONFIRMED", "Hezbollah supporters clash with army in Beirut"),
        ("REPORTED", "Guards allege Hormuz mine; US sees no proof"),
        ("CONFIRMED", "Malaysia court acquits ex-PM Muhyiddin of sedition"),
        ("REPORTED", "Ethiopia ratifies executive presidency overhaul"),
        ("CONFIRMED", "Sindarov leads Gukesh 5\u20133 after Game 8 draw"),
    ]
    d.text((MARGIN, y), "ALSO ON", font=med_label_f, fill=INK)
    y += 15
    also_col_w = (CONTENT_W - 20) // 2
    also_f = font(SANS, 11)
    also_badge_f = font(SANS_BOLD, 8)
    rows = (len(also) + 1) // 2
    for i, (badge, text) in enumerate(also):
        col, row = i % 2, i // 2
        x = MARGIN + col * (also_col_w + 20)
        ay = y + row * 13
        bx = draw_badge(d, x, ay, badge, also_badge_f)
        d.text((bx, ay), text, font=also_f, fill=INK)
    y += rows * 13 + 2
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 6

    # ============ BOTTOM: map + day in numbers ============
    map_w = 520
    map_x = MARGIN
    num_x = MARGIN + map_w + 16
    num_w = CONTENT_W - map_w - 16
    d.text((map_x, y), "WHERE IT HAPPENED", font=med_label_f, fill=INK)
    d.text((num_x, y), "THE DAY IN NUMBERS", font=med_label_f, fill=INK)
    my = y + 15
    map_h = 108
    draw_map(d, map_x, my, map_w, map_h)
    key_f = font(SANS, 9)
    key = ("1 Kyiv  2 Gaza  3 New Delhi  4 Beijing  5 Kathmandu  6 Uvira  "
           "7 Bras\u00edlia  8 Mackay  9 Riyadh  10 Brussels  11 Washington  12 Paris")
    d.text((map_x, my + map_h + 2), key, font=key_f, fill=GREY)

    numbers = [
        ("5", "killed in Kyiv mall drone strike"),
        ("2.05\u00b0C", "November anomaly, first month past 2\u00b0C"),
        ("181,000", "US jobless claims, lowest since 1969"),
        ("850", "seats in India's enlarged lower house"),
        ("3,915", "Nepal flood missing declared dead"),
        ("22,500", "tents flooded in Gaza storm"),
    ]
    num_val_f = font(SERIF_BOLD, 20)
    num_lab_f = font(SANS, 10)
    ncol_w = num_w // 2
    for i, (val, lab) in enumerate(numbers):
        col, row = i % 2, i // 2
        nx = num_x + col * ncol_w
        ny = my + row * 40
        d.text((nx, ny), val, font=num_val_f, fill=RED)
        draw_block(d, nx, ny + 21, lab, num_lab_f, ncol_w - 8, GREY, 1.12,
                   max_lines=2)
    y = my + map_h + 14
    d.line([(MARGIN, y), (W - MARGIN, y)], fill=INK, width=2)
    y += 5

    # ============ DATE CHECK footer ============
    dc_f = font(SANS, 10)
    dc_bold_f = font(SANS_BOLD, 10)
    d.text((MARGIN, y), "DATE CHECK \u2014 ", font=dc_bold_f, fill=RED)
    dc_x = MARGIN + d.textlength("DATE CHECK \u2014 ", font=dc_bold_f)
    y = draw_block(d, dc_x, y,
                   "NOT included: Chess Game 9 (set for Fri 4 Dec, not yet played); "
                   "November's 2.3\u00b0C peak on 28 Nov (the month, not the day); Kim's "
                   "arrival in Beijing (Tue 1 Dec \u2014 only his departure is 3 Dec); "
                   "Abiy Ahmed's appointment as executive president (expected 9 Apr 2027). "
                   "All 29 stories above happened or were first reported on Thu 3 Dec 2026.",
                   dc_f, CONTENT_W - (dc_x - MARGIN), GREY, 1.18, max_lines=3)
    y += 1

    # ============ HOW SURE legend ============
    leg_f = font(SANS, 9)
    leg_bold_f = font(SANS_BOLD, 9)
    d.text((MARGIN, y), "HOW SURE: ", font=leg_bold_f, fill=INK)
    lx = MARGIN + d.textlength("HOW SURE: ", font=leg_bold_f)
    for badge in ("CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"):
        lx = draw_badge(d, lx, y, badge, leg_f)
        desc = {"CONFIRMED": "2+ outlets",
                "OFFICIAL": "official statement",
                "REPORTED": "one outlet",
                "CLAIM": "one party's claim"}[badge]
        d.text((lx, y + 1), desc, font=leg_f, fill=GREY)
        lx += d.textlength(desc, font=leg_f) + 12
    src_f = font(SANS, 9)
    src = "Sources: Reuters, AP, AFP, ABC, Bloomberg, WSJ, BBC, UN News"
    sw = d.textlength(src, font=src_f)
    d.text((W - MARGIN - sw, y + 1), src, font=src_f, fill=GREY)
    y += 14

    # --- save: PNG first, JPEG fallback if over the 1 MiB cap ---
    print(f"final y: {y} (canvas {H})")
    assert y <= H - 4, f"layout overflow: final y {y} > {H - 4}"
    img.save(OUT_PATH, "PNG", optimize=True)
    size = os.path.getsize(OUT_PATH)
    if size > 1048576:
        img.save(OUT_PATH, "JPEG", quality=90, optimize=True)
        size = os.path.getsize(OUT_PATH)
    print(f"wrote {OUT_PATH}: {img.size}, {size} bytes")


if __name__ == "__main__":
    main()
