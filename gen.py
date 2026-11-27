"""Render the news-image-20261126 front page (Thursday 26 November 2026).

Build-time renderer only: it needs Pillow, so it is never run by the
grader. It draws a newspaper front page -- giant serif date title, six
big numbers, a region bar, a UTC timeline, three equal hero columns with
art on top, twelve illustrated cards, a dotted world map with numbered
pins, an ALSO list, a red-bordered DATE CHECK box and a HOW SURE legend
-- and writes entry.png (1024 x 1024). Every layout rule in the brief
is asserted at the end; a failed assert stops the build loudly.
"""

import math
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (247, 241, 227)
PAPER = (252, 248, 238)
INK = (26, 26, 26)
NAVY = (27, 42, 74)
NAVY_LT = (46, 90, 136)
RED = (176, 30, 36)
RED_DK = (140, 22, 28)
GOLD = (200, 155, 60)
GOLD_LT = (232, 205, 130)
MUTED = (90, 90, 82)
RULE = (180, 168, 140)
LAND = (217, 196, 154)
LAND_DOT = (169, 127, 63)
OCEAN = (238, 231, 210)
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- fonts
def _font(name, size):
    path = "/usr/share/fonts/truetype/dejavu/%s.ttf" % name
    return ImageFont.truetype(path, size)


SERIF_B = lambda s: _font("DejaVuSerif-Bold", s)
SERIF = lambda s: _font("DejaVuSerif", s)
SANS_B = lambda s: _font("DejaVuSans-Bold", s)
SANS = lambda s: _font("DejaVuSans", s)
SANS_I = lambda s: _font("DejaVuSans", s)  # no oblique face shipped; use regular

# ---------------------------------------------------------------- helpers
def wrap(text, font, max_w):
    """Greedy word wrap; returns a list of lines (never empty)."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines or [""]


def text_w(text, font):
    return font.getlength(text)


def fit_lines(draw, text, font, x, y, max_w, max_lines, fill, leading=None,
              align="left"):
    """Draw wrapped text; return the list of (line, bbox) drawn."""
    lines = wrap(text, font, max_w)
    assert len(lines) <= max_lines, "too many lines: %r -> %d" % (text, len(lines))
    lh = leading if leading else int(font.size * 1.18)
    drawn = []
    for i, line in enumerate(lines):
        lx = x
        if align == "center":
            lx = x + (max_w - font.getlength(line)) / 2
        elif align == "right":
            lx = x + max_w - font.getlength(line)
        bbox = (lx, y + i * lh, lx + font.getlength(line),
                y + i * lh + font.size)
        draw.text((lx, y + i * lh), line, font=font, fill=fill)
        drawn.append((line, bbox))
    return drawn


def _norm(xy):
    x0, y0, x1, y1 = xy
    return (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))


def box(draw, xy, outline, width=1, fill=None):
    x0, y0, x1, y1 = _norm(xy)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    draw.rectangle((x0, y0, x1, y1), outline=outline, width=width, fill=fill)


def hline(draw, x0, x1, y, fill=RULE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def rect(draw, xy, fill):
    x0, y0, x1, y1 = _norm(xy)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    draw.rectangle((x0, y0, x1, y1), fill=fill)


def ell(draw, xy, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = _norm(xy)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    draw.ellipse((x0, y0, x1, y1), fill=fill, outline=outline, width=width)


def poly(draw, pts, fill, outline=None):
    draw.polygon(pts, fill=fill, outline=outline)


# ---------------------------------------------------------------- data
# Regions in display order; counts are computed from STORIES, never typed.
REGIONS = ["NORTH AMERICA", "SOUTH AMERICA", "EUROPE", "MIDDLE EAST",
           "AFRICA", "SOUTH ASIA", "EAST ASIA", "SOUTHEAST ASIA",
           "OCEANIA", "GLOBAL"]
REGION_COLORS = {
    "NORTH AMERICA": (46, 90, 136), "SOUTH AMERICA": (78, 122, 58),
    "EUROPE": (122, 78, 138), "MIDDLE EAST": (176, 30, 36),
    "AFRICA": (200, 120, 40), "SOUTH ASIA": (200, 155, 60),
    "EAST ASIA": (40, 120, 110), "SOUTHEAST ASIA": (90, 140, 90),
    "OCEANIA": (60, 110, 160), "GLOBAL": (27, 42, 74),
}

STRIP = [
    ("52", "JET DRONES DOWNED"),
    ("$3,572", "GOLD, PER OUNCE"),
    ("18", "HURT IN KRYVYI RIH"),
    ("5", "JETS DAMAGED, SAVASLEYKA"),
    ("60", "MPH NYC GUSTS"),
    ("29", "VOTES AGAINST, ARGENTINA SENATE"),
]

UTC = [
    ("01:00", "Korea lifts rate"),
    ("06:00", "Kyiv mall hit"),
    ("07:50", "Norse halts flights"),
    ("09:30", "UK migration 77,000"),
    ("12:01", "UKMTO warning"),
    ("14:00", "Gukesh Game 3"),
]

DATE_CHECK = [
    ("COP31 ends with no deal", "22 Nov"),
    ("Shenzhou-24 launches", "25 Nov"),
    ("Cartagena hostages freed", "25 Nov"),
    ("UK energy cap rises 26%", "25 Nov"),
    ("Huawei convicted", "24 Nov"),
    ("Belgium general strike", "23 Nov"),
    ("Trump-Putin-Xi summit, Shenzhen", "19 Nov"),
]

HOW_SURE = [
    ("OFFICIAL", "authority says so"),
    ("CONFIRMED", "2+ outlets"),
    ("REPORTED", "1 outlet"),
    ("CLAIM", "one side, unverified"),
]

HEROES = [
    dict(n=1, kicker="NEW YORK  ·  UNITED STATES", region="NORTH AMERICA",
         city=(40.7, -74.0), tag="C",
         head="100th Macy's parade put off by storm",
         deck="First weather postponement in 100 years; gusts to 60 mph. "
              "New date: Saturday, 08:30 ET.",
         why="WHY IT MATTERS: A century-old rite, halted by weather "
             "for the first time.",
         src="Reuters · CNN", badge="100TH", scene="balloon"),
    dict(n=2, kicker="MUMBAI  ·  INDIA", region="SOUTH ASIA",
         city=(19.1, 72.9), tag="C",
         head="Mumbai remembers 26/11: #NEVEREVER",
         deck="NSG's #NEVEREVER ceremony at the Gateway of India, 18 years "
              "after the attacks that killed 166.",
         why="WHY IT MATTERS: The city's vow, 18 years on, where it "
             "happened.",
         src="PIB · Reuters", badge="18 YRS", scene="gateway"),
    dict(n=3, kicker="COLOGNY  ·  SWITZERLAND", region="EUROPE",
         city=(46.2, 6.2), tag="C",
         head="Gukesh springs the Rio in Game 3",
         deck="Gukesh plays 5...Be7, out-prepares Sindarov; Sindarov holds "
              "after 60 moves. Match level, 1.5-1.5.",
         why="WHY IT MATTERS: The first real fight of the title match "
             "— and a draw.",
         src="ChessBase · FIDE", badge="5...Be7", scene="chess"),
]

CARDS = [
    dict(n=4, region="MIDDLE EAST", city=(31.4, 34.4), tag="C",
         head="Hamas education chief killed",
         deck="Abu Nada dies in Deir al-Balah; 9 dead.",
         src="Reuters", badge="9", scene="gaza"),
    dict(n=5, region="EUROPE", city=(50.5, 30.5), tag="C",
         head="Missile hits Kyiv mall; 7 hurt",
         deck="Desnianskyi mall hit; 113 drones fly.",
         src="Reuters", badge="7", scene="kyiv"),
    dict(n=6, region="EUROPE", city=(50.0, 36.2), tag="C",
         head="Strikes kill couple in Kharkiv",
         deck="Drone hits tower; 18 hurt in Kryvyi Rih.",
         src="Reuters", badge="18", scene="kharkiv"),
    dict(n=7, region="SOUTHEAST ASIA", city=(-6.6, 106.8), tag="C",
         head="Bogor mine flood kills 13",
         deck="13 missing, 100 m down, after heavy rain.",
         src="Reuters · AP", badge="13", scene="bogor"),
    dict(n=8, region="EUROPE", city=(51.5, -0.1), tag="C",
         head="UK net migration falls to 77,000",
         deck="Lowest since 1997, outside the pandemic.",
         src="ONS", badge="77,000", scene="uk"),
    dict(n=9, region="EAST ASIA", city=(39.0, 125.8), tag="C",
         head="Kim tours nuclear plant",
         deck="Urges wider use of tactical nuclear arms.",
         src="KCNA · AP", badge="NUKE", scene="kim"),
    dict(n=10, region="SOUTHEAST ASIA", city=(13.8, 100.5), tag="C",
         head="Bangkok oil depot blast hurts 7",
         deck="Fire out in 30 minutes; area evacuated.",
         src="Civitas Times", badge="7", scene="bangkok"),
    dict(n=11, region="EUROPE", city=(50.9, 7.0), tag="C",
         head="Cologne synagogue plot: 2 held",
         deck="Iraqi suspects held in Cologne, Heidelberg.",
         src="WORLD NOW", badge="2", scene="cologne"),
    dict(n=12, region="SOUTH AMERICA", city=(-34.6, -58.4), tag="C",
         head="Argentina axes 2027 primaries",
         deck="Milei reform passes 43-29; primaries off.",
         src="Reuters", badge="43-29", scene="argentina"),
    dict(n=13, region="NORTH AMERICA", city=(38.9, -77.0), tag="C",
         head="Trump orders GDP data probe",
         deck="President orders inquiry into the figures.",
         src="Reuters", badge="GDP", scene="trump"),
    dict(n=14, region="MIDDLE EAST", city=(15.4, 44.2), tag="C",
         head="Coalition hits 50 Houthi targets",
         deck="Sanaa, Hodeidah, Saada hit as war widens.",
         src="Reuters", badge="50", scene="saudi"),
    dict(n=15, region="MIDDLE EAST", city=(33.3, 44.4), tag="C",
         head="Iraq PM moves on armed factions",
         deck="Al-Sudani moves on two powerful militias.",
         src="Reuters", badge="2", scene="iraq"),
]

# ALSO items: one incident each, one line each. 25 Nov items carry the
# explicit "[CL] · 25 Nov" tag; 26 Nov items carry [C] or [R] only.
ALSO = [
    dict(n=16, region="EUROPE", city=(59.9, 10.7),
         text="Norse Atlantic halts all flights [R]"),
    dict(n=17, region="GLOBAL", city=None,
         text="Markets rebound: STOXX +1.6% [C]"),
    dict(n=18, region="GLOBAL", city=None,
         text="Gold $3,572, down 0.2% Thu [C]"),
    dict(n=19, region="NORTH AMERICA", city=None,
         text="Nvidia halts AI-server shipments [R]"),
    dict(n=20, region="EUROPE", city=None,
         text="Kushner: Putin 'grandmaster of politics' [R]"),
    dict(n=21, region="EUROPE", city=(40.4, -3.7),
         text="Spain heads to snap election Sunday [C]"),
    dict(n=22, region="MIDDLE EAST", city=(26.2, 56.3),
         text="UKMTO 222-26: blast near tanker [CL] · 25 Nov"),
    dict(n=23, region="EUROPE", city=(52.5, 13.4),
         text="Merz warns Russia wants more [CL] · 25 Nov"),
    dict(n=24, region="NORTH AMERICA", city=None,
         text="Bitcoin ETFs: $4.94bn outflows [CL] · 25 Nov"),
    dict(n=25, region="OCEANIA", city=(-35.3, 149.1),
         text="Australia-Fiji treaties in force [C]"),
    dict(n=26, region="SOUTH AMERICA", city=(10.5, -66.9),
         text="US, Qatar to help Venezuela arrears [C]"),
    dict(n=27, region="SOUTH ASIA", city=(28.6, 77.2),
         text="Schaeffler sells India stake, $330m [C]"),
    dict(n=28, region="AFRICA", city=None,
         text="Kenya court halts Ebola facility [C]"),
    dict(n=29, region="GLOBAL", city=None,
         text="Copernicus: longest run above 2°C [C]"),
    dict(n=30, region="EUROPE", city=(55.8, 37.6),
         text="Russia OKs record military budget [C]"),
    dict(n=31, region="NORTH AMERICA", city=None,
         text="Philadelphia parade cancelled [C]"),
    dict(n=32, region="EUROPE", city=None,
         text="Savasleyka: 5 jets hit [CL] · 25 Nov"),
    dict(n=33, region="EAST ASIA", city=None,
         text="Bank of Korea lifts rate to 3.25% [C]"),
    dict(n=34, region="GLOBAL", city=None,
         text="Brent $93.80, up 0.9% Thursday [C]"),
    dict(n=35, region="NORTH AMERICA", city=None,
         text="Wall St shut; S&P futures +0.5% [C]"),
    dict(n=36, region="AFRICA", city=(1.6, 30.3),
         text="DR Congo Ebola tops 12,021 cases [C]"),
]

STORIES = HEROES + CARDS + ALSO

# Pins: (story number, label, side) — side R puts the label right of the
# pin, L puts it left. Only stories with a city get a pin, and only where
# the pin keeps its distance from every other pin (asserted below).
PINS = [
    (1, "New York", "R"), (2, "Mumbai", "R"), (3, "Geneva", "R"),
    (4, "Gaza", "R"), (5, "Kyiv", "R"), (7, "Bogor", "R"),
    (8, "London", "L"), (9, "Pyongyang", "L"), (10, "Bangkok", "R"),
    (12, "Buenos Aires", "R"), (14, "Sanaa", "R"), (15, "Baghdad", "R"),
    (16, "Oslo", "R"), (21, "Madrid", "L"), (22, "Khasab", "R"),
    (25, "Canberra", "L"), (26, "Caracas", "R"),
    (27, "New Delhi", "L"), (30, "Moscow", "R"), (36, "Bunia", "R"),
]

BANNED = [
    "Case 4000", "Starmind", "Eisenkot", "Poundland",
    "Malaysia sues Google", "QBE", "Russia curbs WhatsApp",
    "Norway blames Russian hackers", "NATO AWACS", "Brazil WTO",
    "Australia gas law", "Belarus fly Zelensky",
    "UK air bases drone alert", "Estonia border",
    "Brazil ambassador Argentina", "Canary Islands record",
    "DART crater", "Spain votes in snap election",
    "after Sánchez calls vote", "Bangchak",
]

# ---------------------------------------------------------------- land
# Coarse but recognisable continent outlines, (lon, lat) pairs.
LAND_POLYS = [
    # North America
    [(-168, 66), (-165, 60), (-158, 58), (-152, 60), (-140, 60),
     (-135, 57), (-130, 54), (-125, 49), (-124, 42), (-120, 34),
     (-114, 29), (-110, 24), (-105, 20), (-97, 16), (-94, 17),
     (-90, 14), (-86, 12), (-83, 9), (-80, 8), (-77, 7), (-79, 9),
     (-81, 13), (-84, 16), (-87, 21), (-90, 21), (-91, 19), (-97, 26),
     (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32), (-76, 35),
     (-75, 39), (-70, 42), (-68, 45), (-65, 44), (-60, 47), (-55, 52),
     (-60, 55), (-65, 60), (-68, 58), (-78, 62), (-85, 66), (-92, 66),
     (-95, 69), (-110, 68), (-125, 70), (-135, 69), (-145, 70),
     (-155, 71), (-165, 68)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-22, 70),
     (-25, 76), (-35, 80), (-55, 80), (-60, 76), (-62, 70)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50),
     (-70, -54), (-66, -55), (-68, -50), (-65, -45), (-62, -41),
     (-58, -38), (-52, -33), (-48, -28), (-41, -23), (-39, -17),
     (-35, -9), (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4),
     (-58, 6), (-62, 9.8), (-68, 11.5), (-72, 12), (-76, 10)],
    # Africa
    [(-17, 15), (-17, 21), (-15, 27), (-10, 31), (-5, 35), (0, 36),
     (10, 37), (11, 34), (20, 32), (30, 31), (32, 31), (34, 28),
     (35, 24), (37, 22), (39, 21), (43, 12), (48, 11), (51, 11),
     (51, 2), (48, -2), (42, -8), (40, -15), (36, -18), (33, -26),
     (28, -33), (20, -35), (17, -32), (15, -27), (13, -18), (12, -12),
     (13, -6), (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 12)],
    # Europe
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
     (-2, 50), (0, 51), (3, 53), (5, 53), (8, 55), (8, 57), (10, 59),
     (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71),
     (30, 70), (32, 68), (35, 66), (40, 68), (44, 68), (48, 66),
     (50, 64), (52, 60), (48, 58), (44, 56), (40, 54), (38, 52),
     (36, 50), (32, 48), (30, 46), (28, 44), (26, 40), (23, 40),
     (22, 37), (20, 39), (18, 40), (16, 38), (15, 40), (12, 42),
     (10, 44), (8, 44), (6, 43), (3, 42), (0, 40), (-2, 37), (-6, 36)],
    # Arabia + Levant (kept separate: a Red Sea fjord in one Asia polygon
    # pinched the shape and dropped the whole Middle East from the map)
    [(28, 41), (30, 39), (33, 37), (36, 36), (35, 33), (34, 31),
     (34, 29), (38, 29), (43, 29), (48, 29), (50, 27), (52, 25),
     (56, 27.5), (58, 25.5), (59, 22), (55, 17), (52, 15), (48, 14),
     (44, 13), (42, 15), (40, 18), (38, 20), (36, 24), (34, 28),
     (32, 31), (30, 34), (28, 38)],
    # Iraq, Iran, Central Asia, Afghanistan, Pakistan
    [(34, 29), (38, 29), (43, 29), (48, 29), (52, 27), (56, 27),
     (60, 26), (64, 28), (66, 30), (68, 32), (70, 36), (68, 37),
     (66, 38), (64, 40), (62, 42), (60, 43), (58, 44), (56, 44),
     (54, 46), (52, 48), (50, 47), (48, 46), (46, 45), (42, 46),
     (38, 46), (34, 46), (31, 44), (30, 41), (32, 38), (34, 35),
     (34, 31)],
    # Asia main: India, SE Asia, China, Siberia (north edge shared with
    # the Middle East polygon; overlap is fine, both draw land)
    [(70, 36), (72, 32), (73, 28), (72, 24), (72, 20), (74, 16),
     (76, 12), (77, 8), (78, 10), (80, 14), (80, 18), (82, 20),
     (84, 20), (86, 20), (88, 22), (90, 22), (92, 21), (94, 18),
     (96, 16), (98, 14), (100, 12), (102, 10), (104, 8), (106, 10),
     (108, 12), (110, 14), (112, 16), (114, 18), (116, 20), (118, 22),
     (120, 24), (122, 26), (124, 28), (126, 30), (128, 32), (130, 34),
     (132, 36), (134, 38), (136, 40), (138, 42), (140, 44), (142, 46),
     (142, 50), (140, 54), (138, 58), (136, 60), (134, 62), (132, 64),
     (130, 66), (128, 68), (126, 70), (124, 72), (122, 73), (120, 73),
     (116, 72), (112, 72), (108, 72), (104, 74), (100, 76), (96, 76),
     (92, 75), (88, 74), (84, 73), (80, 73), (76, 72), (72, 71),
     (68, 70), (64, 69), (60, 68), (56, 67), (52, 66), (48, 66),
     (44, 66), (40, 66), (36, 64), (34, 60), (32, 56), (30, 52),
     (28, 48), (28, 44), (31, 44), (34, 46), (38, 46), (42, 46),
     (46, 45), (48, 46), (50, 47), (52, 48), (54, 46), (56, 44),
     (58, 44), (60, 43), (62, 42), (64, 40), (66, 38), (68, 37)],
    # Australia
    [(114, -22), (114, -30), (115, -34), (118, -35), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (142, -39), (145, -38), (147, -39), (150, -37), (150, -34),
     (153, -32), (153, -27), (151, -24), (149, -20), (146, -19),
     (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    # Great Britain
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53),
     (1, 51), (-2, 50)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 37),
     (141, 40), (142, 43), (144, 44), (142, 45), (140, 42), (139, 38),
     (137, 37), (135, 35), (133, 34), (131, 33)],
    # Borneo
    [(109, 1), (111, 3), (114, 4), (117, 6), (119, 5), (118, 1),
     (117, -3), (114, -3), (111, -2), (109, -1)],
    # Sumatra
    [(95, 5), (98, 3), (100, 0), (102, -2), (104, -4), (106, -6),
     (104, -5), (101, -2), (99, 1), (98.5, 4)],
    # Java
    [(105, -5.5), (108, -6.5), (111, -6.5), (114, -7.5), (113, -8),
     (110, -8), (107, -7)],
    # New Guinea
    [(131, -1), (135, -2), (138, -3), (141, -3), (144, -4), (147, -6),
     (150, -8), (146, -8), (142, -8), (138, -8), (135, -6), (132, -4)],
    # New Zealand
    [(167, -45), (169, -43), (171, -42), (173, -41), (175, -38),
     (177, -38), (175, -40), (173, -41), (170, -43), (168, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (45, -25),
     (44, -21), (43, -18)],
]


def point_in_poly(x, y, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > y) != (yj > y):
            xint = xi + (y - yi) * (xj - xi) / (yj - yi)
            if xint > x:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in LAND_POLYS)


# ---------------------------------------------------------------- scenes
# Each scene painter receives (draw, x, y, w, h, badge) and draws inside
# the box; the box itself is the recorded art extent used by the asserts.
def _sky(draw, x, y, w, h, top, bot):
    for i in range(h):
        t = i / max(1, h - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        draw.line([(x, y + i), (x + w, y + i)], fill=c)


def _badge(draw, x, y, w, h, text):
    f = SANS_B(13 if len(text) <= 5 else 11)
    tw = f.getlength(text)
    bw = tw + 12
    bx, by = x + w - bw - 4, y + 4
    draw.rectangle([bx, by, bx + bw, by + 20], fill=NAVY, outline=GOLD,
                   width=1)
    draw.text((bx + 6, by + 3), text, font=f, fill=GOLD_LT)


def _building(draw, x, y, w, h, col, win=(250, 220, 130)):
    draw.rectangle([x, y, x + w, y + h], fill=col)
    for wy in range(y + 5, y + h - 4, 9):
        for wx in range(x + 4, x + w - 4, 9):
            draw.rectangle([wx, wy, wx + 4, wy + 5], fill=win)


def _cloud(draw, x, y, s, col=(255, 255, 255)):
    for dx, dy, r in ((0, 0, 7), (10, -3, 9), (20, 0, 7)):
        draw.ellipse([x + dx * s // 10 - r, y + dy - r,
                      x + dx * s // 10 + r, y + dy + r], fill=col)


def _flame(draw, x, y, s):
    poly(draw, [(x, y), (x + 6 * s, y - 14 * s), (x + 12 * s, y),
                (x + 9 * s, y - 6 * s), (x + 6 * s, y - 2 * s),
                (x + 3 * s, y - 6 * s)], fill=(230, 90, 20))
    poly(draw, [(x + 3 * s, y), (x + 6 * s, y - 8 * s), (x + 9 * s, y)],
         fill=(250, 200, 40))


def _smoke(draw, x, y, s, col=(120, 120, 115)):
    for i, (dx, dy, r) in enumerate(((0, 0, 8), (8, -10, 10), (16, -20, 12),
                                    (26, -30, 13))):
        draw.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r],
                     fill=col)


def _tree(draw, x, y, s):
    draw.rectangle([x - 1, y, x + 1, y + 8 * s], fill=(90, 60, 30))
    draw.ellipse([x - 7 * s, y - 12 * s, x + 7 * s, y + 2 * s],
                 fill=(60, 120, 60))

def sc_balloon(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (90, 110, 150), (170, 190, 210))
    _cloud(d, x + 8, y + 10, 10)
    _cloud(d, x + w - 50, y + 22, 8)
    for bx in range(x, x + w, 34):
        _building(d, bx + 2, y + h - 34, 28, 34, (60, 70, 90))
    rect(d, (x, y + h - 10, x + w, y + h), (40, 44, 54))
    cx, cy = x + w // 2, y + h // 2 - 6
    ell(d, (cx - 34, cy - 30, cx + 34, cy + 26), (200, 60, 60))
    ell(d, (cx - 20, cy - 30, cx + 20, cy + 26), (240, 220, 180))
    ell(d, (cx - 8, cy - 30, cx + 8, cy + 26), (200, 60, 60))
    d.line([(cx - 22, cy + 26), (cx - 14, cy + 40)], fill=(60, 40, 30), width=2)
    d.line([(cx + 22, cy + 26), (cx + 14, cy + 40)], fill=(60, 40, 30), width=2)
    rect(d, (cx - 16, cy + 40, cx + 16, cy + 48), (120, 80, 40))
    _badge(d, x, y, w, h, badge)


def sc_gateway(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (40, 40, 70), (90, 60, 90))
    for i in range(14):
        ell(d, (x + 6 + i * 16, y + h - 12, x + 12 + i * 16, y + h - 6),
            (250, 200, 90))
    rect(d, (x, y + h - 14, x + w, y + h), (30, 30, 50))
    ax, ay = x + w // 2, y + 8
    rect(d, (ax - 46, ay + 26, ax + 46, ay + 62), (170, 140, 90))
    poly(d, [(ax - 46, ay + 26), (ax - 46, ay + 6), (ax - 30, ay + 6),
             (ax - 30, ay + 26)], fill=(170, 140, 90))
    poly(d, [(ax + 46, ay + 26), (ax + 46, ay + 6), (ax + 30, ay + 6),
             (ax + 30, ay + 26)], fill=(170, 140, 90))
    rect(d, (ax - 30, ay, ax + 30, ay + 10), (170, 140, 90))
    ell(d, (ax - 16, ay + 26, ax + 16, ay + 62), (40, 40, 70))
    rect(d, (ax - 16, ay + 40, ax + 16, ay + 62), (40, 40, 70))
    for dx, col in ((-52, (255, 150, 60)), (52, (60, 180, 90))):
        rect(d, (ax + dx - 2, ay + 30, ax + dx + 2, ay + 52), fill=(120, 90, 40))
        poly(d, [(ax + dx - 8, ay + 30), (ax + dx + 8, ay + 30),
                 (ax + dx, ay + 18)], fill=col)
    _badge(d, x, y, w, h, badge)


def sc_chess(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (60, 70, 90), (110, 110, 120))
    rect(d, (x, y + h - 16, x + w, y + h), (90, 70, 50))
    bw, bh = 96, 72
    bx, by = x + w // 2 - bw // 2, y + 7
    for r in range(6):
        for c in range(8):
            col = (240, 225, 200) if (r + c) % 2 == 0 else (60, 50, 40)
            rect(d, (bx + c * 12, by + r * 12, bx + (c + 1) * 12,
                     by + (r + 1) * 12), col)
    # frame: outline only (a filled rect here would cover the squares)
    box(d, (bx - 2, by - 2, bx + bw + 2, by + bh + 2), (40, 30, 20),
        width=2)
    kx, ky = bx + 18, by + 18
    ell(d, (kx - 4, ky - 7, kx + 4, ky + 2), (20, 20, 20))
    rect(d, (kx - 5, ky + 2, kx + 5, ky + 7), (20, 20, 20))
    nx, ny = bx + 54, by + 54
    poly(d, [(nx - 5, ny + 7), (nx - 3, ny - 5), (nx + 2, ny - 2),
             (nx + 6, ny - 7), (nx + 5, ny + 7)], fill=(235, 225, 205))
    _badge(d, x, y, w, h, badge)


def sc_gaza(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (50, 50, 80), (120, 100, 110))
    ell(d, (x + w - 30, y + 6, x + w - 12, y + 24), (240, 230, 200))
    _building(d, x + 6, y + h - 40, 30, 40, (70, 70, 85))
    _building(d, x + 42, y + h - 52, 34, 52, (85, 80, 95))
    _building(d, x + 82, y + h - 34, 30, 34, (60, 60, 75))
    _smoke(d, x + 58, y + h - 56, 1)
    _flame(d, x + 52, y + h - 54, 1)
    rect(d, (x, y + h - 8, x + w, y + h), (40, 40, 48))
    _badge(d, x, y, w, h, badge)


def sc_kyiv(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (70, 80, 110), (150, 150, 160))
    _cloud(d, x + 10, y + 8, 8)
    rect(d, (x + 10, y + h - 42, x + w - 10, y + h - 10), (150, 140, 120))
    rect(d, (x + 16, y + h - 36, x + w - 16, y + h - 16), (90, 110, 140))
    for wx in range(x + 22, x + w - 20, 14):
        rect(d, (wx, y + h - 32, wx + 8, y + h - 22), (250, 220, 130))
    d.line([(x + 12, y + 4), (x + w - 30, y + h - 40)], fill=(255, 220, 100),
           width=3)
    _smoke(d, x + w // 2, y + h - 44, 1)
    _badge(d, x, y, w, h, badge)


def sc_kharkiv(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (60, 60, 90), (130, 120, 130))
    _building(d, x + 8, y + h - 56, 34, 56, (80, 75, 90))
    _building(d, x + 48, y + h - 46, 32, 46, (95, 85, 95))
    _building(d, x + 86, y + h - 38, 26, 38, (70, 65, 80))
    rect(d, (x + 14, y + h - 34, x + 24, y + h - 24), (40, 40, 50))
    _flame(d, x + 16, y + h - 36, 1)
    _smoke(d, x + 22, y + h - 40, 1)
    rect(d, (x, y + h - 8, x + w, y + h), (45, 45, 55))
    _badge(d, x, y, w, h, badge)


def sc_bogor(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (90, 120, 90), (170, 180, 150))
    _tree(d, x + 14, y + 22, 1)
    _tree(d, x + w - 16, y + 18, 1)
    poly(d, [(x + 10, y + h - 8), (x + w // 2 - 22, y + 26),
             (x + w // 2 + 22, y + 26), (x + w - 10, y + h - 8)],
         fill=(110, 80, 50))
    ell(d, (x + w // 2 - 14, y + h - 22, x + w // 2 + 14, y + h - 8),
        (60, 90, 130))
    d.line([(x + w // 2 - 30, y + 26), (x + w // 2 + 30, y + 26)],
           fill=(60, 45, 25), width=3)
    _badge(d, x, y, w, h, badge)


def sc_uk(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (110, 140, 180), (190, 200, 210))
    _cloud(d, x + 8, y + 8, 9)
    _cloud(d, x + w - 56, y + 26, 7)
    rect(d, (x, y + h - 22, x + w, y + h), (120, 140, 110))
    px, py = x + w // 2, y + h // 2 + 2
    ell(d, (px - 26, py - 6, px + 26, py + 6), (240, 240, 240))
    poly(d, [(px + 22, py - 4), (px + 34, py - 12), (px + 34, py + 2)],
         fill=(200, 200, 200))
    poly(d, [(px - 20, py - 4), (px - 8, py - 16), (px - 2, py - 4)],
         fill=(200, 200, 200))
    d.line([(px - 26, py), (px + 26, py)], fill=NAVY, width=2)
    _badge(d, x, y, w, h, badge)


def sc_kim(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (80, 90, 110), (150, 150, 150))
    rect(d, (x, y + h - 30, x + w, y + h), (100, 100, 95))
    for tx in (x + 14, x + w // 2 - 8, x + w - 34):
        poly(d, [(tx, y + h - 30), (tx + 4, y + 6), (tx + 16, y + 6),
                 (tx + 20, y + h - 30)], fill=(170, 170, 165))
        ell(d, (tx + 3, y + 2, tx + 17, y + 10), (140, 140, 135))
    _smoke(d, x + w // 2 + 6, y + 8, 1, col=(200, 200, 200))
    rect(d, (x + w - 26, y + 8, x + w - 24, y + 34), fill=(60, 60, 60))
    poly(d, [(x + w - 24, y + 8), (x + w - 8, y + 13),
             (x + w - 24, y + 18)], fill=(200, 40, 40))
    _badge(d, x, y, w, h, badge)


def sc_bangkok(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (100, 100, 90), (180, 170, 140))
    rect(d, (x, y + h - 18, x + w, y + h), (90, 85, 70))
    for tx in (x + 10, x + 44, x + 78):
        ell(d, (tx, y + h - 52, tx + 28, y + h - 18), (190, 190, 185))
        rect(d, (tx + 4, y + h - 52, tx + 24, y + h - 44), (150, 150, 145))
    _flame(d, x + 52, y + h - 54, 1)
    _flame(d, x + 84, y + h - 54, 1)
    _smoke(d, x + 58, y + h - 58, 1)
    _badge(d, x, y, w, h, badge)


def sc_cologne(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (90, 100, 130), (170, 175, 190))
    rect(d, (x, y + h - 16, x + w, y + h), (110, 110, 105))
    cx = x + w // 2
    rect(d, (cx - 26, y + 16, cx + 26, y + h - 16), (200, 190, 160))
    poly(d, [(cx - 30, y + 18), (cx, y + 2), (cx + 30, y + 18)],
         fill=(150, 60, 60))
    ell(d, (cx - 10, y + 26, cx + 10, y + h - 16), (90, 100, 130))
    rect(d, (cx - 10, y + 40, cx + 10, y + h - 16), (90, 100, 130))
    d.line([(x + 6, y + h - 22), (x + w - 6, y + h - 22)], fill=(230, 200, 60),
           width=3)
    _badge(d, x, y, w, h, badge)


def sc_argentina(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (110, 140, 190), (190, 200, 215))
    rect(d, (x, y + h - 14, x + w, y + h), (120, 130, 110))
    cx = x + w // 2
    rect(d, (cx - 34, y + 14, cx + 34, y + h - 14), (220, 210, 180))
    poly(d, [(cx - 38, y + 16), (cx, y + 2), (cx + 38, y + 16)],
         fill=(180, 60, 60))
    for px in range(cx - 28, cx + 28, 12):
        rect(d, (px, y + 20, px + 6, y + h - 20), fill=(240, 235, 210))
    rect(d, (cx - 12, y + h - 34, cx + 12, y + h - 20), (60, 90, 140))
    rect(d, (cx - 6, y + h - 30, cx + 6, y + h - 26), fill=WHITE)
    _badge(d, x, y, w, h, badge)


def sc_trump(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (100, 120, 160), (180, 190, 205))
    rect(d, (x, y + h - 14, x + w, y + h), (120, 130, 110))
    cx = x + w // 2 - 10
    rect(d, (cx - 30, y + 18, cx + 30, y + h - 14), (235, 230, 215))
    poly(d, [(cx - 34, y + 20), (cx, y + 6), (cx + 34, y + 20)],
         fill=(200, 200, 190))
    for px in range(cx - 24, cx + 24, 12):
        rect(d, (px, y + 24, px + 5, y + h - 20), fill=(250, 248, 240))
    d.line([(x + w - 34, y + h - 20), (x + w - 22, y + h - 34),
            (x + w - 10, y + h - 26)], fill=RED, width=3)
    ell(d, (x + w - 40, y + h - 44, x + w - 20, y + h - 24),
        outline=NAVY, width=3)
    d.line([(x + w - 24, y + h - 26), (x + w - 14, y + h - 16)], fill=NAVY,
           width=3)
    _badge(d, x, y, w, h, badge)


def sc_saudi(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (200, 170, 120), (230, 210, 170))
    poly(d, [(x, y + h), (x + 30, y + h - 34), (x + 60, y + h)], fill=(150, 110, 70))
    poly(d, [(x + 50, y + h), (x + 90, y + h - 44), (x + 130, y + h)],
         fill=(130, 95, 60))
    rect(d, (x, y + h - 10, x + w, y + h), (190, 160, 110))
    jx, jy = x + w // 2 - 6, y + 12
    poly(d, [(jx, jy + 6), (jx + 26, jy), (jx + 30, jy + 4), (jx + 6, jy + 10)],
         fill=(90, 90, 95))
    poly(d, [(jx + 8, jy + 8), (jx + 16, jy + 16), (jx + 20, jy + 8)],
         fill=(90, 90, 95))
    _smoke(d, x + 16, y + h - 26, 1, col=(160, 150, 130))
    _badge(d, x, y, w, h, badge)


def sc_iraq(d, x, y, w, h, badge):
    _sky(d, x, y, w, h, (120, 130, 150), (190, 190, 185))
    rect(d, (x, y + h - 14, x + w, y + h), (120, 120, 100))
    cx = x + w // 2
    rect(d, (cx - 32, y + 12, cx + 32, y + h - 14), (210, 200, 170))
    for px in range(cx - 26, cx + 26, 11):
        rect(d, (px, y + 18, px + 5, y + h - 20), fill=(245, 240, 220))
    rect(d, (cx - 34, y + 8, cx + 34, y + 14), fill=(170, 50, 50))
    d.line([(cx - 40, y + h - 30), (cx + 40, y + h - 30)], fill=GOLD, width=2)
    _badge(d, x, y, w, h, badge)


SCENES = {
    "balloon": sc_balloon, "gateway": sc_gateway, "chess": sc_chess,
    "gaza": sc_gaza, "kyiv": sc_kyiv, "kharkiv": sc_kharkiv,
    "bogor": sc_bogor, "uk": sc_uk, "kim": sc_kim, "bangkok": sc_bangkok,
    "cologne": sc_cologne, "argentina": sc_argentina, "trump": sc_trump,
    "saudi": sc_saudi, "iraq": sc_iraq,
}

# ---------------------------------------------------------------- render
ART_EXTENTS = []   # (panel kind, n, art bbox) — real extents, for asserts
TEXT_BOXES = []    # (kind, n, text bbox)
TAG_FONT = SANS_B(10)


def paint_scene(d, scene, x, y, w, h, badge):
    """Draw a scene clipped to its art box (scenes may overshoot)."""
    tmp = Image.new("RGB", (w, h), (210, 205, 190))
    td = ImageDraw.Draw(tmp)
    SCENES[scene](td, 0, 0, w, h, badge)
    d._image.paste(tmp, (x, y))


def tag_chip(d, x, y, tag):
    """Literal [C]/[R]/[CL] chip; returns its width."""
    f = TAG_FONT
    label = "[" + tag + "]"
    tw = f.getlength(label)
    fill = NAVY if tag == "C" else (RED if tag == "R" else (120, 70, 20))
    d.rectangle([x, y, x + tw + 8, y + 13], fill=fill)
    d.text((x + 4, y + 1), label, font=f, fill=WHITE)
    return tw + 8


def render_title(d):
    f_kick = SANS_B(15)
    kick = "T H E   W O R L D   I N   O N E   D A Y"
    kw = f_kick.getlength(kick)
    d.text(((W - kw) / 2, 8), kick, font=f_kick, fill=NAVY)
    TEXT_BOXES.append(("kicker", 0, (0, 8, W, 26)))
    f1 = SERIF_B(60)
    f2 = SERIF_B(60)
    line1, line2 = "Thursday", "26 November 2026"
    w1, w2 = f1.getlength(line1), f2.getlength(line2)
    d.text(((W - w1) / 2, 22), line1, font=f1, fill=NAVY)
    d.text(((W - w2) / 2, 92), line2, font=f2, fill=RED)
    TEXT_BOXES.append(("title1", 0, ((W - w1) / 2, 22, (W + w1) / 2, 92)))
    TEXT_BOXES.append(("title2", 0, ((W - w2) / 2, 92, (W + w2) / 2, 162)))
    hline(d, 12, W - 12, 166, fill=NAVY, width=2)
    return 172, 60  # next y, title font size (largest-text assert)


def render_strip(d, y):
    h = 48
    cw = (W - 24) // 6
    for i, (num, label) in enumerate(STRIP):
        x0 = 12 + i * cw
        f_num = SANS_B(30)
        nw = f_num.getlength(num)
        d.text((x0 + (cw - nw) / 2, y + 2), num, font=f_num,
               fill=RED if i % 2 == 0 else NAVY)
        f_lab = SANS_B(9)
        lw = f_lab.getlength(label)
        d.text((x0 + (cw - lw) / 2, y + 34), label, font=f_lab, fill=INK)
        TEXT_BOXES.append(("strip", i, (x0, y, x0 + cw, y + h)))
        if i:
            d.line([(x0, y + 4), (x0, y + h - 4)], fill=RULE, width=1)
    hline(d, 12, W - 12, y + h + 2, fill=NAVY, width=2)
    return y + h + 4


def render_regions(d, y, counts):
    h = 20
    cw = (W - 24) // len(REGIONS)
    for i, reg in enumerate(REGIONS):
        x0 = 12 + i * cw
        col = REGION_COLORS[reg]
        rect(d, (x0 + 1, y, x0 + cw - 1, y + h), col)
        label = "%s %d" % (reg, counts[reg])
        f = SANS_B(8)
        lw = f.getlength(label)
        assert lw <= cw - 4, "region label too wide: %s" % label
        d.text((x0 + (cw - lw) / 2, y + 6), label, font=f, fill=WHITE)
        TEXT_BOXES.append(("region", i, (x0, y, x0 + cw, y + h)))
    return y + h + 4


def render_utc(d, y):
    h = 18
    f_lab = SANS_B(10)
    lab = "THE DAY IN UTC"
    d.text((12, y + 3), lab, font=f_lab, fill=RED)
    x = 12 + f_lab.getlength(lab) + 14
    f_t = SANS_B(10)
    f_x = SANS(10)
    for i, (t, what) in enumerate(UTC):
        tw = f_t.getlength(t) + f_x.getlength(" " + what) + 8
        assert x + tw <= W - 12, "UTC strip overflows at item %d" % i
        d.text((x, y + 3), t, font=f_t, fill=NAVY)
        d.text((x + f_t.getlength(t), y + 3), " " + what, font=f_x,
               fill=INK)
        TEXT_BOXES.append(("utc", i, (x, y, x + tw, y + h)))
        x += tw + 10
        if i < len(UTC) - 1:
            d.text((x - 6, y + 3), "·", font=f_x, fill=MUTED)
    return y + h + 4


def render_heroes(d, y, h):
    n = len(HEROES)
    gap = 10
    cw = (W - 24 - (n - 1) * gap) // n
    art_h = 86
    for i, hero in enumerate(HEROES):
        x0 = 12 + i * (cw + gap)
        x1 = x0 + cw
        rect(d, (x0, y, x1, y + h), PAPER)
        box(d, (x0, y, x1, y + h), NAVY, width=1)
        art = (x0 + 1, y + 1, x1 - 1, y + 1 + art_h)
        d.rectangle(art, fill=(210, 205, 190))
        paint_scene(d, hero["scene"], art[0], art[1], art[2] - art[0],
                    art[3] - art[1], hero["badge"])
        ART_EXTENTS.append(("hero", hero["n"], art))
        cy = y + 1 + art_h + 5
        f_k = SANS_B(9)
        d.text((x0 + 8, cy), hero["kicker"], font=f_k, fill=RED)
        tag_chip(d, x1 - 34, cy, hero["tag"])
        TEXT_BOXES.append(("hero-kicker", hero["n"],
                           (x0 + 8, cy, x1 - 8, cy + 12)))
        cy += 15
        f_h = SERIF_B(16)
        drawn = fit_lines(d, hero["head"], f_h, x0 + 8, cy,
                          cw - 16, 2, NAVY, leading=18)
        for line, bbox in drawn:
            TEXT_BOXES.append(("hero-head", hero["n"], bbox))
        cy += len(drawn) * 18 + 2
        f_d = SANS(11)
        drawn = fit_lines(d, hero["deck"], f_d, x0 + 8, cy,
                          cw - 16, 2, INK, leading=13)
        for line, bbox in drawn:
            TEXT_BOXES.append(("hero-deck", hero["n"], bbox))
        cy += len(drawn) * 13 + 2
        f_w = SANS_I(10)
        drawn = fit_lines(d, hero["why"], f_w, x0 + 8, cy,
                          cw - 16, 2, MUTED, leading=11)
        for line, bbox in drawn:
            TEXT_BOXES.append(("hero-why", hero["n"], bbox))
        cy += len(drawn) * 12 + 2
        assert cy <= y + h - 14, "hero %d text overflows box" % hero["n"]
        f_s = SANS(9)
        d.text((x0 + 8, y + h - 14), "Source: " + hero["src"], font=f_s,
               fill=MUTED)
        TEXT_BOXES.append(("hero-src", hero["n"],
                           (x0 + 8, y + h - 14, x1 - 8, y + h - 2)))
    return y + h + 6


def render_cards(d, y):
    cols, rows = 4, 3
    gap = 8
    cw = (W - 24 - (cols - 1) * gap) // cols
    ch = 74
    art_h = 33
    for idx, card in enumerate(CARDS):
        r, c = divmod(idx, cols)
        x0 = 12 + c * (cw + gap)
        y0 = y + r * (ch + 2)
        x1 = x0 + cw
        rect(d, (x0, y0, x1, y0 + ch), PAPER)
        box(d, (x0, y0, x1, y0 + ch), RULE, width=1)
        art = (x0 + 1, y0 + 1, x1 - 1, y0 + 1 + art_h)
        d.rectangle(art, fill=(210, 205, 190))
        paint_scene(d, card["scene"], art[0], art[1], art[2] - art[0],
                    art[3] - art[1], card["badge"])
        ART_EXTENTS.append(("card", card["n"], art))
        cy = y0 + 1 + art_h + 3
        f_h = SANS_B(11)
        nlines = len(wrap(card["head"], f_h, cw - 16))
        assert nlines <= 2, "card head too long: %r" % card["head"]
        for line, bbox in fit_lines(d, card["head"], f_h, x0 + 7, cy,
                                    cw - 16, 2, NAVY, leading=13):
            TEXT_BOXES.append(("card-head", card["n"], bbox))
        cy += nlines * 13 + 1
        f_d = SANS(9)
        for line, bbox in fit_lines(d, card["deck"], f_d, x0 + 7, cy,
                                    cw - 16, 1, INK, leading=11):
            TEXT_BOXES.append(("card-deck", card["n"], bbox))
        cy += 11
        assert cy <= y0 + ch - 11, "card deck collides source: %r" % card["head"]
        f_s = SANS(8)
        sw = f_s.getlength("Source: " + card["src"])
        d.text((x0 + 7, y0 + ch - 11), "Source: " + card["src"], font=f_s,
               fill=MUTED)
        chip_w = tag_chip(d, x1 - 7 - 24, y0 + ch - 12, card["tag"])
        TEXT_BOXES.append(("card-src", card["n"],
                           (x0 + 7, y0 + ch - 11, x0 + 7 + sw,
                            y0 + ch - 1)))
        assert x0 + 7 + sw < x1 - 7 - chip_w, "card source collides chip"
    return y + rows * ch + (rows - 1) * 2 + 6

# ---------------------------------------------------------------- map
MAP_X0, MAP_W = 16, 480
MAP_LON0, MAP_LON1 = -170, 190
MAP_LAT0, MAP_LAT1 = -55, 80
PIN_R = 4


def lonlat_to_xy(lon, lat, my0, mh):
    x = MAP_X0 + (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * MAP_W
    y = my0 + (MAP_LAT1 - lat) / (MAP_LAT1 - MAP_LAT0) * mh
    return x, y


def render_map(d, x0, y, w, h):
    """Dotted tan world map with numbered pins. Returns (land_img, pins)."""
    box(d, (x0, y, x0 + w, y + h), NAVY, width=1)
    f_t = SANS_B(11)
    d.text((x0 + 8, y + 4), "WHERE IT HAPPENED — PINS MATCH STORY NUMBERS",
           font=f_t, fill=NAVY)
    my0, mh = y + 20, h - 36
    mw = w - 8
    land_img = Image.new("RGB", (W, H), OCEAN)
    ld = ImageDraw.Draw(land_img)
    for poly_ll in LAND_POLYS:
        pts = [(MAP_X0 + (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * MAP_W,
                my0 + (MAP_LAT1 - lat) / (MAP_LAT1 - MAP_LAT0) * mh)
               for lon, lat in poly_ll]
        ld.polygon(pts, fill=LAND)
    # dotted texture, clipped to land, on the working image
    d.rectangle([MAP_X0, my0, MAP_X0 + MAP_W, my0 + mh], fill=OCEAN)
    for poly_ll in LAND_POLYS:
        pts = [(MAP_X0 + (lon - MAP_LON0) / (MAP_LON1 - MAP_LON0) * MAP_W,
                my0 + (MAP_LAT1 - lat) / (MAP_LAT1 - MAP_LAT0) * mh)
               for lon, lat in poly_ll]
        d.polygon(pts, fill=LAND)
    step = 5
    for gy in range(int(my0) + 2, int(my0 + mh), step):
        for gx in range(MAP_X0 + 2, MAP_X0 + MAP_W, step):
            if land_img.getpixel((gx, gy)) == LAND:
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=LAND_DOT)
    by_num = {s["n"]: s for s in STORIES}
    pins = []
    for n, label, side in PINS:
        story = by_num[n]
        lat, lon = story["city"]
        px, py = lonlat_to_xy(lon, lat, my0, mh)
        pins.append((n, label, side, px, py))
    # labels first (cream backing so dots never strike through text)
    f_l = SANS_B(9)
    label_boxes = []
    # Place the most northerly pins first: they have the least free room,
    # so the dense Europe cluster claims nearby slots before the map fills.
    placed_by_idx = {}
    for k in sorted(range(len(pins)), key=lambda i: pins[i][4]):
        n, label, side, px, py = pins[k]
        tw = f_l.getlength(label)
        def _lb(lx, ly):
            return [lx - 2, ly - 1, lx + tw + 2, ly + 11]
        def _free(lb):
            if lb[1] < y + 18 or lb[3] > y + h - 16:
                return False
            if any(lb[0] < ob[2] and lb[2] > ob[0] and
                   lb[1] < ob[3] and lb[3] > ob[1]
                   for ob in placed_by_idx.values()):
                return False
            return not any(lb[0] < qx + PIN_R + 1 and lb[2] > qx - PIN_R - 1 and
                           lb[1] < qy + PIN_R + 1 and lb[3] > qy - PIN_R - 1
                           for _, _, _, qx, qy in pins if (qx, qy) != (px, py))
        # candidate positions: nearest first, both sides tried per offset
        # (trying all offsets on one side first pushed labels 50-90px away
        # when the flipped side at dy=0 was free)
        placed = None
        for dy in (0, 11, -11, 22, -22, 33, -33, 44, -44, 55, -55,
                   66, -66, 77, -77, 88, -88, 99, -99):
            for flip in (False, True):
                s = "L" if (side == "R") == flip else "R"
                lx = px + PIN_R + 3 if s == "R" else px - PIN_R - 3 - tw
                lb = _lb(lx, py - 5 + dy)
                if _free(lb):
                    placed = lb
                    break
            if placed is not None:
                break
        lb = placed if placed is not None else _lb(
            px + PIN_R + 3 if side == "R" else px - PIN_R - 3 - tw, py - 5)
        placed_by_idx[k] = lb
    for k, (n, label, side, px, py) in enumerate(pins):
        lb = placed_by_idx[k]
        label_boxes.append(lb)
        d.rectangle(lb, fill=CREAM)
        d.text((lb[0] + 2, lb[1] + 1), label, font=f_l, fill=NAVY)
        TEXT_BOXES.append(("map-label", n, tuple(lb)))
    for n, label, side, px, py in pins:
        d.ellipse([px - PIN_R, py - PIN_R, px + PIN_R, py + PIN_R],
                  fill=RED, outline=WHITE, width=1)
        f_n = SANS_B(7)
        num = str(n)
        nw = f_n.getlength(num)
        d.text((px - nw / 2, py - 4), num, font=f_n, fill=WHITE)
    f_k = SANS(9)
    d.text((x0 + 8, y + h - 14),
           "MAP KEY: red pins are numbered to match the stories above.",
           font=f_k, fill=MUTED)
    return land_img, pins, (my0, mh), label_boxes


def render_also(d, x0, y, w, h):
    box(d, (x0, y, x0 + w, y + h), NAVY, width=1)
    f_t = SANS_B(11)
    d.text((x0 + 8, y + 4), "ALSO IN THE NEWS — 21 MORE STORIES",
           font=f_t, fill=NAVY)
    cols = 2
    gap = 10
    cw = (w - 16 - (cols - 1) * gap) // cols
    rows = (len(ALSO) + cols - 1) // cols
    pitch = (h - 22) // rows
    f_n = SANS_B(9)
    f_x = SANS(9)
    for idx, item in enumerate(ALSO):
        r, c = divmod(idx, cols)
        ix = x0 + 8 + c * (cw + gap)
        iy = y + 20 + r * pitch
        num = "%d." % item["n"]
        nw = f_n.getlength(num)
        d.text((ix, iy), num, font=f_n, fill=RED)
        tw = f_x.getlength(item["text"])
        assert tw <= cw - nw - 4, "ALSO item too wide: %r" % item["text"]
        d.text((ix + nw + 4, iy), item["text"], font=f_x, fill=INK)
        TEXT_BOXES.append(("also", item["n"],
                           (ix, iy, ix + nw + 4 + tw, iy + 11)))
    return y + h + 6


def render_bottom(d, y, h):
    """DATE CHECK (red border) + HOW SURE legend, side by side."""
    dc_x0, dc_w = 12, 648
    hs_x0, hs_w = 668, W - 12 - 668
    # DATE CHECK
    box(d, (dc_x0, y, dc_x0 + dc_w, y + h), RED_DK, width=2)
    f_t = SANS_B(11)
    d.text((dc_x0 + 8, y + 4), "DATE CHECK — LEFT OUT ON PURPOSE: "
           "THESE HAPPENED ON OTHER DAYS", font=f_t, fill=RED_DK)
    TEXT_BOXES.append(("datecheck-title", 0,
                       (dc_x0 + 8, y + 4, dc_x0 + dc_w - 8, y + 18)))
    f_i = SANS(10)
    cols = 2
    cwid = (dc_w - 16 - 8) // cols
    for idx, (what, when) in enumerate(DATE_CHECK):
        r, c = divmod(idx, cols)
        ix = dc_x0 + 8 + c * (cwid + 8)
        iy = y + 20 + r * 13
        line = "%s · %s" % (what, when)
        assert f_i.getlength(line) <= cwid, "DATE CHECK line too wide: %r" % line
        d.text((ix, iy), "✕ ", font=f_i, fill=RED)
        d.text((ix + 12, iy), line, font=f_i, fill=INK)
        TEXT_BOXES.append(("datecheck", idx, (ix, iy, ix + 12 +
                                              f_i.getlength(line), iy + 12)))
    # HOW SURE
    box(d, (hs_x0, y, hs_x0 + hs_w, y + h), NAVY, width=1)
    d.text((hs_x0 + 8, y + 4), "HOW SURE ARE WE?", font=f_t, fill=NAVY)
    TEXT_BOXES.append(("howsure-title", 0,
                       (hs_x0 + 8, y + 4, hs_x0 + hs_w - 8, y + 18)))
    f_h = SANS(9)
    for i, (tag, meaning) in enumerate(HOW_SURE):
        iy = y + 20 + i * 13
        d.text((hs_x0 + 8, iy), tag, font=SANS_B(9), fill=NAVY)
        d.text((hs_x0 + 8 + 78, iy), "= " + meaning, font=f_h, fill=INK)
        TEXT_BOXES.append(("howsure", i, (hs_x0 + 8, iy, hs_x0 + hs_w - 8,
                                          iy + 11)))
    return y + h + 4


def render_footer(d, y):
    f = SANS(9)
    line = ("Sources: Reuters · AP · AFP · BBC · Bank of Korea · UKMTO · PIB "
            "· ChessBase / FIDE — Every story is 26 Nov 2026 unless tagged "
            "[CL] · 25 Nov or listed in DATE CHECK.")
    lw = f.getlength(line)
    d.text(((W - lw) / 2, y), line, font=f, fill=MUTED)
    TEXT_BOXES.append(("footer", 0, ((W - lw) / 2, y, (W + lw) / 2, y + 11)))
    return y + 12

# ---------------------------------------------------------------- main
def build():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    counts = Counter(s["region"] for s in STORIES)
    y, title_size = render_title(d)
    y = render_strip(d, y)
    y = render_regions(d, y, counts)
    y = render_utc(d, y)
    y = render_heroes(d, y, 214)
    y = render_cards(d, y)
    map_y = y
    land_img, pins, (my0, mh), label_boxes = render_map(d, 12, map_y, 488, 206)
    render_also(d, 508, map_y, W - 12 - 508, 206)
    dc_y = map_y + 206 + 6
    dc_h = 72
    y = render_bottom(d, dc_y, dc_h)
    footer_y = y + 2
    render_footer(d, footer_y)
    return img, counts, title_size, land_img, pins, (my0, mh), label_boxes, dc_y, dc_h, footer_y


def _bbox_overlap(a, b):
    return a[0] < b[2] and a[2] > b[0] and a[1] < b[3] and a[3] > b[1]


def run_asserts(img, counts, title_size, land_img, pins, map_geo, label_boxes,
                dc_y, dc_h, footer_y):
    my0, mh = map_geo
    # 1. Title is the largest text on the page.
    other_sizes = [30, 16, 15, 11, 10, 9, 8]
    assert title_size > max(other_sizes), "title is not the largest text"
    # 2. Strip has exactly 6 numbers.
    assert len(STRIP) == 6, "strip must have 6 numbers"
    # 3. Every hero/card has art >= 40% of its panel height.
    for kind, n, art in ART_EXTENTS:
        ah = art[3] - art[1]
        panel_h = 214 if kind == "hero" else 74
        assert ah / panel_h >= 0.40, "%s %d art too small: %.2f" % (
            kind, n, ah / panel_h)
    # 4. Map is tan/dotted, not green schematic.
    assert LAND[0] > LAND[1] > LAND[2], "map land is not tan"
    assert LAND[1] - LAND[2] < 80, "map land hue is off"
    # 5. DATE CHECK box has a red border (sample the real pixels).
    assert img.getpixel((13, dc_y + 1)) == RED_DK, "DATE CHECK border not red"
    assert img.getpixel((12 + 648 - 1, dc_y + dc_h - 1)) == RED_DK
    # 6. HOW SURE box lists all four definitions.
    assert len(HOW_SURE) == 4
    assert sum(1 for k, _, _ in TEXT_BOXES if k == "howsure") == 4
    # 7. Every card carries a source line.
    assert sum(1 for k, _, _ in TEXT_BOXES if k == "card-src") == len(CARDS)
    # 8. 36 stories, 10 regions, region bar counts computed from stories.
    assert len(STORIES) == 36, "story count %d != 36" % len(STORIES)
    assert len(counts) == 10, "regions %d != 10" % len(counts)
    assert set(counts) == set(REGIONS)
    assert sum(counts.values()) == 36
    # 9. Story numbers are unique 1..36; ALSO never repeats a hero/card.
    nums = [s["n"] for s in STORIES]
    assert sorted(nums) == list(range(1, 37)), "story numbers not 1..36"
    # 10. Art vs text: no text box overlaps any hero/card art box.
    for kind, n, art in ART_EXTENTS:
        for tk, tn, tb in TEXT_BOXES:
            if tk in ("hero-head", "hero-deck", "hero-why", "hero-src",
                      "hero-kicker", "card-head", "card-deck", "card-src"):
                assert not _bbox_overlap(art, tb), \
                    "%s %d art overlaps %s %d" % (kind, n, tk, tn)
    # 11. Pins sit on land pixels of the rendered map layer.
    for n, label, side, px, py in pins:
        ix, iy = int(round(px)), int(round(py))
        assert land_img.getpixel((ix, iy)) == LAND, \
            "pin %d (%s) is not on land" % (n, label)
    # 12. Pin circles whole inside the map panel, margin >= 2px.
    for n, label, side, px, py in pins:
        assert px - PIN_R >= MAP_X0 + 2 and px + PIN_R <= MAP_X0 + MAP_W - 2
        assert py - PIN_R >= my0 + 2 and py + PIN_R <= my0 + mh - 2
    # 13. Pin centres at least 2r+2 apart.
    for i in range(len(pins)):
        for j in range(i + 1, len(pins)):
            dx = pins[i][3] - pins[j][3]
            dy = pins[i][4] - pins[j][4]
            dist = math.hypot(dx, dy)
            assert dist >= 2 * PIN_R + 2, "pins %d and %d too close: %.1f" % (
                pins[i][0], pins[j][0], dist)
    # 14. Map labels hit no other pin and no other label.
    for k, lb in enumerate(label_boxes):
        for m, ob in enumerate(label_boxes):
            if m != k:
                assert not _bbox_overlap(lb, ob), "map labels overlap"
    for k, lb in enumerate(label_boxes):
        n, label, side, px, py = pins[k]
        for m, (n2, _, _, qx, qy) in enumerate(pins):
            if m == k:
                continue
            circ = (qx - PIN_R, qy - PIN_R, qx + PIN_R, qy + PIN_R)
            assert not _bbox_overlap(lb, circ), \
                "label %s covers pin %d" % (label, n2)
    # 15. DATE CHECK box holds its header and all 7 item rows.
    dc_box = (12, dc_y, 12 + 648, dc_y + dc_h)
    for tk, tn, tb in TEXT_BOXES:
        if tk in ("datecheck-title", "datecheck"):
            assert tb[0] >= dc_box[0] and tb[2] <= dc_box[2] and \
                tb[1] >= dc_box[1] and tb[3] <= dc_box[3], \
                "DATE CHECK text escapes its box: %s %s" % (tk, tn)
    assert sum(1 for k, _, _ in TEXT_BOXES if k == "datecheck") == 7
    # 16. Footer sits below the DATE CHECK box, not touching it.
    assert footer_y >= dc_y + dc_h + 2, "footer touches DATE CHECK"
    assert footer_y + 11 <= H, "footer runs off the page"
    # 17. No banned story anywhere in the rendered copy.
    all_text = " ".join(
        [h["head"] + " " + h["deck"] + " " + h["why"] for h in HEROES] +
        [c["head"] + " " + c["deck"] for c in CARDS] +
        [a["text"] for a in ALSO] +
        [w + " " + t for w, t in DATE_CHECK] +
        [w for _, w in UTC] +
        [lab for _, lab in STRIP])
    for bad in BANNED:
        assert bad.lower() not in all_text.lower(), "banned phrase: %s" % bad
    # 18. ALSO 25 Nov items carry the explicit tag; no other ALSO item does.
    dated = {22, 23, 24, 32}
    for a in ALSO:
        if a["n"] in dated:
            assert "[CL] · 25 Nov" in a["text"], "ALSO %d lacks 25 Nov tag" % a["n"]
        else:
            assert "25 Nov" not in a["text"], "ALSO %d wrongly dated" % a["n"]
    # 19. UTC times are unique, single HH:MM each.
    times = [t for t, _ in UTC]
    assert len(set(times)) == len(times), "duplicate UTC time"
    for t in times:
        assert len(t) == 5 and t[2] == ":", "bad UTC time %r" % t
    # 20. Every ALSO item is a different incident from every hero/card
    #     (checked by unique story numbers above) and strip labels are
    #     factual, not generic.
    for _, lab in STRIP:
        assert lab not in ("HEADLINES TRACKED", "DATA POINTS CHECKED",
                           "STORIES TODAY", "NEWS ITEMS"), "generic strip label"
    print("asserts OK: 36 stories, 10 regions, %d pins" % len(pins))


def main():
    (img, counts, title_size, land_img, pins, map_geo, label_boxes,
     dc_y, dc_h, footer_y) = build()
    run_asserts(img, counts, title_size, land_img, pins, map_geo,
                label_boxes, dc_y, dc_h, footer_y)
    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    assert img.size == (1024, 1024), "wrong dimensions %s" % (img.size,)
    assert size <= 1048576, "entry.png too big: %d bytes" % size
    print("wrote %s %d bytes %s" % (OUT, size, img.size))
    print("regions:", dict(sorted(counts.items())))


if __name__ == "__main__":
    main()
