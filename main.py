#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THE WORLD IN ONE PAGE — Saturday 28 November 2026.  (v3)

Renders one 1024x1024 front page of the day's world news to entry.png.

Two render paths, both fully deterministic and offline:
  (a) Pillow path  — the page is composed at 2048x2048 (2x supersample) and
      downscaled to 1024x1024.  Scene panels composite the painted scene
      images in assets/ (13 scenes); every word of text is drawn by this
      program, and the world map is drawn from polygon data in this file.
      A missing or unreadable asset degrades to a labelled procedural
      gradient placeholder for that panel — the render never crashes.
  (b) Stdlib fallback — if Pillow is unavailable, a simplified version of
      the same page is drawn with a built-in 5x7 stencil font and written
      as a PNG using only zlib/struct.

Output: MAKEFUN_OUTPUT_DIR if set, else /output if it exists, else ".".
The Pillow path writes JPEG bytes (the gate detects the format from the
first bytes); the fallback writes PNG bytes.  Both are named entry.png.

All news content comes from stories.json's source research (28 Nov 2026
reports, see STORIES.md); contested figures are labelled as claims on the
page itself, and stories that happened earlier sit in the DATE CHECK box
with their true dates.
"""

import os
import sys

# --------------------------------------------------------------------------
# Page copy (verbatim facts from the day's reporting — see stories.json)
# --------------------------------------------------------------------------

DATE_LINE = "SATURDAY 28 NOVEMBER 2026"
EYEBROW = ("THE WORLD IN ONE PAGE — 40 STORIES · 13 PAINTED SCENES · "
           "7 REGIONS · ONE DAY")
STRAP = ("Every story was reported on Saturday 28 November 2026 — "
         "claims labelled, dates checked")
DECK = ("Taiwan votes to end its nuclear-free policy, Victoria changes "
        "government, a blast beside an Afghan school, and quakes under "
        "Kamchatka and Los Angeles")
TIMELINE_LABEL = "SATURDAY IN UTC"
TIMELINE = ("≈05:30 Kunar blast · 08:00 Taiwan polls close · "
            "≈09:30 Victoria concession · 13:15 Kamchatka quake · "
            "17:30 Los Angeles quake · 20:00 Libertadores kick-off")

# Hero card: the Taiwan referendum, with its YES/NO vote bar.
HERO_ASSET = "taiwan.jpg"
HERO_TAG = "TAIPEI · EAST ASIA"
HERO_HEADLINE = "TAIWAN VOTERS END NUCLEAR-FREE POLICY"
HERO_YES = "YES 61.99%"
HERO_NO = "NO 38.01%"
HERO_YES_FRAC = 0.6199
HERO_NOTE = ("YES = 37.17% of eligible voters — clears the 25% legal "
             "threshold")
HERO_CAPTION = ("7,434,677 yes to 4,557,768 no; turnout 62.79%. "
                "No restart date is set. (CEC)")

LEAD_EYEBROW = "LEAD STORY · JERUSALEM · MIDDLE EAST"
LEAD_HEADLINE = "NETANYAHU OFFERS RIVAL FIRST TURN AS PM"
LEAD_BODY = ("Netanyahu offered Gadi Eisenkot the first turn as prime minister "
             "in a rotation unity government, citing 'existential danger'. "
             "The two were set to meet Sunday. (Reuters)")
LEAD_CHIP_NUM = "250,000"
LEAD_CHIP_LABEL = "Likud's vote margin over Eisenkot's Yashar"

# (asset, place tag, headline, caption, accent)
CARDS_A = [
    ("kunar.jpg", "ASADABAD · SOUTH ASIA",
     "BLAST AT AFGHAN SCHOOL KILLS CHILDREN",
     "Explosion by Shagai Middle School, Asadabad. First reports: 10 dead, "
     "110 hurt — later counts ran higher. (AP/CNN)", (255, 107, 107)),
    ("drones.jpg", "KYIV · EUROPE",
     "DRONE NIGHT OVER UKRAINE",
     "Kyiv: Russia launched 162 drones, 141 downed. Moscow claims 1,246 "
     "Ukrainian drones downed. Both are claims. (AP)", (157, 123, 255)),
    ("quake.jpg", "LOS ANGELES · NORTH AMERICA",
     "QUAKE SWARM SHAKES LOS ANGELES",
     "Magnitude 5.0 off Manhattan Beach, 90+ aftershocks, glass down at "
     "LAX, piers closed — no major damage. (USGS/CNN)", (255, 184, 77)),
]

# Row B: three image cards + one text-led Taiwan local-vote card (seat bar).
CARDS_B = [
    ("hero-parade.jpg", "NEW YORK · NORTH AMERICA",
     "MACY'S 100TH PARADE MARCHES — ON SATURDAY",
     "First postponement in its 100 years: 54 mph gusts, a record 2.18 in "
     "of rain; Saturday's sky was clear. (AP/WSJ)", (55, 224, 255)),
    ("victoria.jpg", "MELBOURNE · OCEANIA",
     "COALITION LANDSLIDE ENDS LABOR'S VICTORIA ERA",
     "Twelve years of Labor rule end. Jess Wilson, 36, becomes the 51st "
     "premier; Carroll loses his own seat. (ABC)", (80, 230, 160)),
    ("palmeiras.jpg", "MONTEVIDEO · SOUTH AMERICA",
     "PALMEIRAS LIFT FOURTH LIBERTADORES CROWN",
     "A 1–0 win over Estudiantes, Ramón Sosa scoring, sends Palmeiras to "
     "the Intercontinental Cup. (Match reports)", (120, 220, 120)),
]
KMT_TAG = "TAIPEI · EAST ASIA"
KMT_HEADLINE = "TAIWAN VOTE: KMT 11, DPP 10"
KMT_SEATS_LABEL = "KMT 11 · DPP 10 · INDEP 1 — ALL 22 RACES"
KMT_CAPTION = ("All 22 races counted: Taipei held by the KMT, Taichung "
               "flips to the DPP, Yunlin decided by 173 votes. "
               "(Focus Taiwan)")

# Mini scene cards: (asset, place tag, headline, accent)
MINIS = [
    ("panda.jpg", "BOGOR · SOUTHEAST ASIA", "PANDA RIO TURNS ONE IN BOGOR",
     (255, 150, 200)),
    ("brentford.jpg", "MANCHESTER · EUROPE",
     "BRENTFORD THRASH MAN UNITED 4–0", (255, 107, 107)),
    ("hockey.jpg", "BHOPAL · SOUTH ASIA", "INDIA WOMEN TAKE HOCKEY CROWN 3–1",
     (80, 230, 160)),
    ("kamchatka.jpg", "KAMCHATKA · NORTH ASIA",
     "DEEP M6.7 QUAKE UNDER KAMCHATKA", (255, 184, 77)),
    ("cable.jpg", "HO CHI MINH CITY · SOUTHEAST ASIA",
     "VIETNAM–SINGAPORE CABLE: 2,500 KM, 600 TBPS", (55, 224, 255)),
    ("simandou.jpg", "GUINEA · WEST AFRICA",
     "GUINEA VOTES SIMANDOU FUND: 30% OF REVENUE", (157, 123, 255)),
]

NUMBERS_TITLE = "THE DAY IN NUMBERS"
NUMBERS = [
    ("$13.1B", "US Black Friday sales — a record (+11%)"),
    ("−50%", "Trump-backed World Liberty token overnight"),
    ("2,500 km", "Vietnam–Singapore subsea cable, 600 Tbps"),
    ("Rp 500T", "Indonesia's fuel-subsidy bill, in rupiah"),
    ("$6.95B", "Philippines' record trade deficit"),
    ("30%", "of Simandou revenue to Guinea's new fund"),
    ("M6.7", "deep quake under Kamchatka, no tsunami threat"),
    ("61.99%", "Taiwan's YES vote on nuclear power"),
]

MAP_TITLE = "WHERE IT HAPPENED — EVERY PIN IS A STORY ON THIS PAGE"

BRIEFS_TITLE = "THE REST OF THE DAY — 21 MORE STORIES"
# one-line briefs: (headline, gloss) — gloss carries the source
BRIEFS = [
    ("TWO MSF GUARDS KILLED IN GAZA",
     "clinic shut; the IDF disputes MSF's account (MSF/Reuters)"),
    ("ABOUT 1,000 MIGRANTS RESCUED OFF CRETE",
     "two dead on Gavdos, 41 saved there (Reuters)"),
    ("MYANMAR AIRSTRIKES KILL SCORES IN THREE DAYS",
     "Yonhap tally: at least 59 killed, unverified"),
    ("TIANGONG CREWS COMPLETE IN-ORBIT HANDOVER",
     "a first foreign astronaut aboard (Xinhua)"),
    ("NZ COALITION ONE SEAT SHORT AFTER FINAL COUNT",
     "65 of 130 seats; talks to come (Geosignal)"),
    ("SPAIN REACH DAVIS CUP FINAL, FACE ITALY",
     "Alcaraz and Jodar win in straight sets (BBC Sport)"),
    ("FRANCE HOLDS A+ RATING, OUTLOOK NEGATIVE",
     "S&P; 5% deficit target held for 2027 (The Hear)"),
    ("BLOODLINE WIN WARGAMES AT SURVIVOR SERIES",
     "Mysterio to retire in June 2027 (USA Today)"),
    ("MOODY'S LIFTS VIETNAM TO Ba1",
     "sovereign upgrade (Press of Asia)"),
    ("MALAYSIA BUDGET 2027 PASSES LOWER HOUSE",
     "passed by voice vote (Press of Asia)"),
    ("EIGHT NATIONS CALL FOR PALESTINIAN ELECTIONS",
     "joint foreign-ministers' call for Q1 2027"),
    ("UN RAPPORTEUR REACHES MEXICO CITY",
     "Albanese arrived after Costa Rica barred her (Reuters)"),
    ("IOWA WATER TESTS COME BACK CLEAN",
     "no lead found after the stockpile blast (Reuters)"),
    ("BOARDERS LEAVE SHIP IN GULF OF ADEN",
     "crew safe, vessel under way again (UKMTO)"),
    ("PERU CONFIRMS EIGHT MILITARY DEATHS",
     "five air force and three army (Defence Ministry)"),
    ("GERMANY'S BSW REFUSES SHARPER AFD LINE",
     "Dresden congress rejects the motion (The Hear)"),
    ("CHINA'S PUFFER JACKETS MEET A BUDGET WALL",
     "jackets under $69 sell briskly (Reuters)"),
    ("DR CONGO COPPER EXPORTS RISE 8%",
     "2.7 million tonnes in nine months (Kilambi)"),
    ("EIB AND IDC LAUNCH €300M MINERALS FACILITY",
     "for African critical minerals (Kilambi)"),
    ("AI FINISHES GOGOL'S UNFINISHED NOVEL",
     "a model 'fills the void' (Reuters)"),
    ("PRINCESS OF WALES TELLS HER STORY ON FILM",
     "mountains and cancer, in a new documentary (Reuters)"),
]

DATE_CHECK_LABEL = "DATE CHECK — REPORTED ON 28 NOV, HAPPENED EARLIER"
DATE_CHECK_TEXT = ("Kenya cult leader guilty over 123 deaths (verdict Fri 27 Nov) · "
                   "Germany passes €556B budget (vote Fri 27 Nov) · Canada upholds "
                   "Quebec symbols ban (ruling Fri 27 Nov) · US strike on the "
                   "Pacific Archer (Thu 26 Nov) · Niger guards killed at Sanam "
                   "(attack Thu) · Looking ahead: Duterte's ICC trial opens "
                   "Monday (previewed Sat)")
HOW_SURE = ("HOW SURE: both sides' drone figures are printed as claims; tolls "
            "that differ between reports say so on the card. Sources: Reuters · "
            "AP · CNN · ABC · Focus Taiwan · USGS · MSF · Xinhua · BBC Sport "
            "· ≈ approx. time")

# --------------------------------------------------------------------------
# World map data: simplified continent outlines (lon, lat) and story pins.
# Geography only — every pin is a place named by a story on this page.
# --------------------------------------------------------------------------

LAND = [
    # North America
    [(-168, 66), (-158, 58), (-152, 60), (-145, 70), (-135, 69), (-125, 71),
     (-115, 68), (-105, 68), (-95, 69), (-90, 69), (-85, 66), (-82, 62),
     (-80, 58), (-78, 62), (-76, 60), (-80, 55), (-85, 52), (-90, 50),
     (-92, 47), (-89, 45), (-84, 43), (-79, 42), (-76, 40), (-74, 38),
     (-75, 35), (-76, 32), (-79, 30), (-80, 27), (-81, 25), (-80, 29),
     (-82, 28), (-84, 30), (-87, 30), (-89, 29), (-91, 29), (-94, 29),
     (-97, 28), (-97, 25), (-96, 22), (-94, 18), (-92, 15), (-90, 14),
     (-87, 13), (-85, 11), (-83, 9), (-79, 9), (-81, 13), (-84, 16),
     (-87, 16), (-88, 18), (-90, 20), (-91, 19), (-94, 17), (-97, 16),
     (-100, 18), (-103, 20), (-105, 23), (-107, 25), (-110, 28),
     (-113, 31), (-116, 33), (-120, 35), (-122, 38), (-124, 42),
     (-124, 47), (-128, 52), (-133, 56), (-140, 60), (-150, 61),
     (-158, 56), (-162, 58), (-166, 62)],
    # Greenland
    [(-45, 60), (-40, 62), (-32, 68), (-25, 70), (-20, 72), (-25, 76),
     (-35, 78), (-50, 76), (-55, 72), (-53, 66), (-50, 62)],
    # South America
    [(-79, 9), (-75, 11), (-72, 12), (-68, 11), (-64, 10), (-60, 8),
     (-55, 6), (-51, 4), (-50, 1), (-48, -2), (-44, -3), (-40, -5),
     (-37, -7), (-38, -12), (-39, -16), (-40, -21), (-43, -24),
     (-48, -27), (-52, -32), (-56, -35), (-60, -38), (-62, -41),
     (-65, -44), (-66, -48), (-68, -51), (-69, -54), (-71, -54),
     (-73, -50), (-73, -44), (-73, -37), (-71, -30), (-70, -22),
     (-70, -18), (-75, -15), (-79, -8), (-81, -4), (-80, 1), (-77, 4),
     (-79, 7)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31), (32, 30),
     (34, 28), (35, 24), (37, 22), (39, 20), (40, 15), (43, 12), (46, 11),
     (50, 12), (51, 10), (48, 5), (44, 0), (41, -4), (40, -10), (39, -16),
     (37, -21), (35, -26), (32, -29), (28, -33), (25, -34), (20, -35),
     (17, -32), (15, -27), (13, -20), (12, -15), (13, -10), (12, -6),
     (10, -2), (9, 0), (9, 4), (6, 4), (0, 5), (-5, 5), (-8, 5),
     (-12, 8), (-15, 11), (-17, 15), (-16, 20), (-15, 25), (-13, 28),
     (-10, 31), (-6, 34)],
    # Madagascar
    [(44, -16), (47, -14), (50, -17), (49, -21), (47, -24), (45, -25),
     (44, -22), (43, -18), (44, -16)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (0, 50), (3, 53),
     (7, 54), (8, 56), (10, 58), (12, 56), (18, 56), (20, 54), (24, 58),
     (22, 60), (25, 62), (28, 66), (30, 68), (35, 66), (40, 64), (45, 66),
     (45, 60), (40, 58), (38, 54), (35, 50), (32, 46), (30, 46), (28, 44),
     (30, 42), (28, 40), (26, 40), (24, 38), (22, 37), (20, 38), (19, 40),
     (16, 38), (16, 40), (14, 42), (12, 44), (8, 44), (6, 43), (3, 42),
     (0, 38), (-2, 36.5), (-6, 36)],
    # Britain
    [(-5, 50), (-3, 53), (-5, 55), (-7, 57), (-5, 58), (-3, 57), (-2, 54),
     (-1, 52), (-3, 51), (-5, 50)],
    # Asia (incl. Arabia and India)
    [(40, 64), (50, 68), (60, 69), (70, 71), (80, 72), (90, 73), (100, 74),
     (110, 74), (120, 73), (130, 72), (140, 72), (150, 71), (160, 70),
     (170, 68), (178, 66), (178, 62), (170, 60), (162, 58), (158, 52),
     (155, 50), (150, 48), (145, 46), (142, 44), (140, 40), (138, 36),
     (135, 34), (130, 33), (126, 34), (122, 32), (120, 28), (118, 25),
     (115, 23), (110, 20), (108, 15), (107, 10), (106, 8), (104, 6),
     (102, 8), (100, 10), (99, 14), (97, 16), (95, 18), (92, 16),
     (90, 20), (88, 22), (86, 20), (84, 18), (82, 16), (80, 13), (78, 8),
     (76, 10), (74, 14), (72, 18), (70, 22), (67, 24), (64, 25), (61, 25),
     (58, 26), (55, 26), (52, 25), (50, 26), (48, 28), (50, 24), (52, 22),
     (55, 20), (57, 18), (58, 16), (56, 14), (54, 12), (48, 14), (44, 12),
     (42, 15), (40, 20), (38, 24), (36, 28), (34, 31), (36, 36), (38, 40),
     (40, 45), (42, 50), (45, 55), (44, 60)],
    # Sumatra + Malay peninsula tail
    [(95, 5), (99, 2), (103, -2), (106, -5), (104, -4), (100, 0), (96, 4),
     (95, 5)],
    # Borneo
    [(110, 2), (114, 3), (118, 2), (119, -1), (116, -3), (112, -2),
     (109, 0), (110, 2)],
    # Java arc
    [(106, -6), (112, -7), (118, -8), (124, -9), (130, -8), (136, -7),
     (141, -6), (141, -3), (134, -3), (126, -4), (118, -5), (110, -5),
     (106, -6)],
    # Philippines
    [(120, 18), (122, 16), (122, 13), (121, 11), (120, 13), (119, 16),
     (120, 18)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 39), (142, 43),
     (143, 44), (141, 45), (139, 40), (136, 35), (132, 33), (130, 31)],
    # Australia
    [(113, -22), (114, -28), (115, -33), (118, -35), (122, -34),
     (126, -32), (129, -32), (132, -32), (135, -35), (137, -35),
     (139, -37), (142, -38), (145, -38), (147, -39), (150, -37),
     (152, -33), (153, -28), (153, -25), (151, -22), (149, -20),
     (146, -19), (143, -15), (142, -11), (142, -14), (140, -17),
     (136, -15), (135, -12), (133, -11), (130, -12), (126, -14),
     (122, -17), (118, -20), (114, -21), (113, -22)],
    # New Zealand
    [(167, -46), (170, -44), (172, -42), (174, -40), (176, -38),
     (175, -41), (173, -43), (170, -45), (167, -46)],
]

# (lon, lat, featured?) — places named by stories on this page
PINS = [
    (-74.0, 40.7, 1), (-118.2, 34.1, 1), (-93.6, 42.1, 0), (-99.1, 19.4, 0),
    (-56.2, -34.9, 1), (-75.0, -9.2, 0), (-75.7, 45.4, 0), (-2.2, 53.5, 1),
    (2.3, 48.9, 0), (13.7, 51.1, 0), (13.4, 52.5, 0), (24.9, 35.3, 0),
    (30.5, 50.4, 1), (37.6, 55.8, 0), (35.2, 31.8, 1), (34.3, 31.4, 0),
    (45.0, 12.8, 0), (39.7, -4.0, 0), (8.0, 17.0, 0), (-13.7, 9.5, 1),
    (22.0, -3.0, 0), (71.0, 34.8, 1), (158.6, 53.0, 1), (77.4, 23.3, 1),
    (121.6, 25.0, 1), (106.7, 10.8, 1), (105.9, 21.0, 0), (121.0, 14.6, 0),
    (106.8, -6.6, 1), (101.7, 3.1, 0), (145.0, -37.8, 1), (174.8, -41.3, 0),
    (95.0, 21.5, 0), (116.4, 39.9, 0), (55.3, 25.2, 0),
]

# --------------------------------------------------------------------------
# Palette (dark futuristic)
# --------------------------------------------------------------------------

BG_TOP = (6, 11, 22)
BG_BOT = (10, 21, 40)
PANEL = (13, 22, 38)
PANEL_LINE = (31, 68, 96)
INK = (234, 242, 255)
MUTED = (159, 180, 216)
FAINT = (110, 132, 168)
CYAN = (55, 224, 255)
AMBER = (255, 184, 77)
VIOLET = (157, 123, 255)

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def output_dir():
    """MAKEFUN_OUTPUT_DIR wins, then /output if it exists, else '.'."""
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return "."


# --------------------------------------------------------------------------
# Pillow path
# --------------------------------------------------------------------------

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    HAVE_PIL = True
except Exception:
    HAVE_PIL = False

SS = 2                      # supersample factor
W = H = 1024                # final size
_FONT_DIRS = ["/usr/share/fonts/truetype/dejavu/",
              "/usr/share/fonts/truetype/liberation/",
              "/usr/share/fonts/"]
_font_cache = {}


def _font(size, bold=False, italic=False):
    """DejaVu Sans at `size` final-scale px (scaled by SS). Cached.

    Italic uses Liberation Sans Italic (DejaVu ships no oblique Sans);
    if no italic face is found it falls back to the upright face."""
    key = (int(size * SS), bold, italic)
    if key in _font_cache:
        return _font_cache[key]
    if italic and bold:
        names = ["LiberationSans-BoldItalic.ttf", "DejaVuSans-Bold.ttf"]
    elif italic:
        names = ["LiberationSans-Italic.ttf", "DejaVuSans.ttf"]
    elif bold:
        names = ["DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"]
    else:
        names = ["DejaVuSans.ttf", "LiberationSans-Regular.ttf"]
    f = None
    for d in _FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                try:
                    f = ImageFont.truetype(p, key[0])
                    break
                except Exception:
                    f = None
        if f is not None:
            break
    if f is None:
        f = ImageFont.load_default()
    _font_cache[key] = f
    return f


def _tw(draw, text, size, bold=False):
    return draw.textlength(text, font=_font(size, bold))


def _tw_i(draw, text, size, bold=False):
    return draw.textlength(text, font=_font(size, bold, italic=True))


def _text_i(d, x, y, text, size, color=INK, bold=False):
    d.text((x * SS, y * SS), text, font=_font(size, bold, italic=True),
           fill=color)


def fit_single_i(draw, text, size, maxw, bold=False, min_size=9):
    """fit_single for italic text. Returns the size used."""
    s = size
    while s > min_size and _tw_i(draw, text, s, bold) > maxw * SS:
        s -= 0.5
    return s


def wrap_text(draw, text, size, maxw, bold=False):
    """Greedy word wrap; maxw in final-scale px."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if _tw(draw, trial, size, bold) <= maxw * SS or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, size, maxw, max_lines, bold=False, min_size=10):
    """Wrap at `size`; shrink until it fits max_lines. Returns (size, lines)."""
    s = size
    while s > min_size:
        lines = wrap_text(draw, text, s, maxw, bold)
        if len(lines) <= max_lines:
            return s, lines
        s -= 0.5
    lines = wrap_text(draw, text, s, maxw, bold)
    if len(lines) > max_lines:                       # last resort: clip
        lines = lines[:max_lines]
        last = lines[-1]
        while last and _tw(draw, last + "…", s, bold) > maxw * SS:
            last = last[:-1]
        lines[-1] = last + "…"
    return s, lines


def fit_single(draw, text, size, maxw, bold=False, min_size=10):
    """Shrink a one-line string until it fits maxw. Returns the size used."""
    s = size
    while s > min_size and _tw(draw, text, s, bold) > maxw * SS:
        s -= 0.5
    return s


def clip_line(draw, text, size, maxw, bold=False):
    """One line, shortened at a word boundary with an ellipsis if needed."""
    if _tw(draw, text, size, bold) <= maxw * SS:
        return text
    words = text.split()
    out = ""
    for wd in words:
        trial = wd if not out else out + " " + wd
        if _tw(draw, trial + "…", size, bold) <= maxw * SS:
            out = trial
        else:
            break
    return (out + "…") if out else text[:1] + "…"


def vgrad(w, h, top, bot):
    """Vertical gradient image at pixel size (w, h)."""
    strip = Image.new("RGB", (1, h))
    px = strip.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
    return strip.resize((w, h))


def paste_cover(base, asset_name, box, tag, accent):
    """Crop-fill the asset into box (final-scale). Missing asset -> placeholder."""
    x, y, w, h = box
    path = os.path.join(ASSETS_DIR, asset_name)
    img = None
    if os.path.exists(path):
        try:
            src = Image.open(path).convert("RGB")
            tw, th = w * SS, h * SS
            scale = max(tw / src.width, th / src.height)
            nw, nh = int(src.width * scale + 0.5), int(src.height * scale + 0.5)
            src = src.resize((nw, nh), Image.LANCZOS)
            ox, oy = (nw - tw) // 2, (nh - th) // 2
            img = src.crop((ox, oy, ox + tw, oy + th))
        except Exception:
            img = None
    if img is None:
        img = _placeholder(w, h, tag, accent)
    base.paste(img, (x * SS, y * SS))


def _placeholder(w, h, tag, accent):
    """Labelled procedural gradient panel (used only when an asset is absent)."""
    dark = tuple(int(c * 0.16) for c in accent)
    img = vgrad(w * SS, h * SS, PANEL, dark)
    d = ImageDraw.Draw(img, "RGBA")
    step = 26 * SS
    x0 = -h * SS
    while x0 < w * SS:
        d.line([(x0, h * SS), (x0 + h * SS, 0)], fill=accent + (26,), width=SS)
        x0 += step
    d.rectangle([0, 0, w * SS - 1, h * SS - 1], outline=accent + (140,), width=SS)
    label = tag.split("·")[0].strip()
    scratch = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    fs = fit_single(scratch, label, 20, w - 24, bold=True)
    f = _font(fs, True)
    tw = d.textlength(label, font=f)
    d.text(((w * SS - tw) / 2, h * SS / 2 - fs * SS * 0.72), label, font=f,
           fill=INK + (235,))
    sub = "SCENE PAINTING PENDING"
    f2 = _font(9)
    tw2 = d.textlength(sub, font=f2)
    d.text(((w * SS - tw2) / 2, h * SS / 2 + fs * SS * 0.35), sub, font=f2,
           fill=MUTED + (200,))
    return img


def _panel(d, x, y, w, h, line=PANEL_LINE):
    d.rounded_rectangle([x * SS, y * SS, (x + w) * SS, (y + h) * SS],
                        radius=9 * SS, fill=PANEL, outline=line, width=SS)


def _text(d, x, y, text, size, color=INK, bold=False):
    d.text((x * SS, y * SS), text, font=_font(size, bold), fill=color)


def _para(d, x, y, text, size, maxw, lh, color=INK, bold=False, max_lines=99):
    """Wrapped paragraph; returns the y just past the last line."""
    s, lines = fit_lines(d, text, size, maxw, max_lines, bold)
    for ln in lines:
        _text(d, x, y, ln, s, color, bold)
        y += lh
    return y


def _tag_chip(d, x, y, tag, accent):
    wch = _tw(d, tag, 8.5, True) / SS + 12
    d.rounded_rectangle([x * SS, y * SS, (x + wch) * SS, (y + 15) * SS],
                        radius=4 * SS, fill=(4, 8, 16))
    _text(d, x + 6, y + 3.5, tag, 8.5, accent, True)


def _card(d, base, x, y, w, h, card, img_h, hsize, csize):
    asset, tag, headline, caption, accent = card
    _panel(d, x, y, w, h)
    paste_cover(base, asset, (x + 8, y + 8, w - 16, img_h), tag, accent)
    _tag_chip(d, x + 14, y + 14, tag, accent)
    hs, hlines = fit_lines(d, headline, hsize, w - 20, 2, bold=True,
                           min_size=hsize - 3.5)
    cy = y + img_h + 12
    for ln in hlines:
        _text(d, x + 10, cy, ln, hs, INK, True)
        cy += hsize + 2
    _para(d, x + 10, cy + 3, caption, csize, w - 20, 11.5,
          MUTED, max_lines=3)


def _mini(d, base, x, y, w, h, mini):
    asset, tag, headline, accent = mini
    _panel(d, x, y, w, h)
    paste_cover(base, asset, (x + 6, y + 6, w - 12, 36), tag, accent)
    hs, hlines = fit_lines(d, headline, 10.5, w - 14, 3, bold=True,
                           min_size=9)
    cy = y + 48
    for ln in hlines:
        _text(d, x + 7, cy, ln, hs, INK, True)
        cy += 12


def _rich_line(d, x, y, headline, gloss, maxw):
    """One line: bold headline + regular gloss, clipped at a word boundary."""
    fb, fr = _font(10, True), _font(10)
    hw = d.textlength(headline, font=fb)
    sep = " — "
    room = maxw * SS - hw - d.textlength(sep, font=fr)
    g = gloss
    if room > 0:
        while g and d.textlength(g, font=fr) > room:
            g = g.rsplit(" ", 1)[0]
        if g != gloss:
            g += "…"
    else:
        g = ""
    d.text((x * SS, y * SS), headline, font=fb, fill=INK)
    if g:
        d.text((x * SS + hw, y * SS), sep + g, font=fr, fill=MUTED)
    return y + 12.3


def draw_map(d, x, y, w, h):
    """Stylised world map: land polygons + pins for this page's stories."""
    _panel(d, x, y, w, h)
    _text(d, x + 12, y + 7, MAP_TITLE, 10, CYAN, True)
    mx, my = x + 10, y + 24
    mw, mh = w - 20, h - 32
    lon0, lon1 = -170.0, 190.0
    lat0, lat1 = 84.0, -58.0

    def px(lon, lat):
        return (mx + (lon - lon0) / (lon1 - lon0) * mw,
                my + (lat1 - lat) / (lat1 - lat0) * mh)

    md = ImageDraw.Draw(d._image if hasattr(d, "_image") else None) \
        if False else d
    # graticule
    for lon in range(-150, 181, 30):
        gx, _ = px(lon, 0)
        md.line([(gx * SS, my * SS), (gx * SS, (my + mh) * SS)],
                fill=(24, 44, 66), width=SS)
    for lat in (-30, 0, 30, 60):
        _, gy = px(0, lat)
        md.line([(mx * SS, gy * SS), ((mx + mw) * SS, gy * SS)],
                fill=(24, 44, 66), width=SS)
    land_fill = (27, 50, 82)
    land_line = (58, 102, 142)
    for poly in LAND:
        pts = []
        for lon, lat in poly:
            X, Y = px(lon, lat)
            pts.append((X * SS, Y * SS))
        md.polygon(pts, fill=land_fill, outline=land_line)
    for lon, lat, feat in PINS:
        X, Y = px(lon, lat)
        r = 2.4 if feat else 1.7
        col = AMBER if feat else CYAN
        md.ellipse([(X - r) * SS, (Y - r) * SS, (X + r) * SS, (Y + r) * SS],
                   fill=col)


def render_pil():
    """Compose the page at 2x and downscale. Returns a 1024x1024 RGB image."""
    img = vgrad(W * SS, H * SS, BG_TOP, BG_BOT)
    glow = Image.new("RGB", (W * SS, H * SS), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([620 * SS, -260 * SS, 1180 * SS, 180 * SS], fill=(0, 42, 54))
    gd.ellipse([-240 * SS, 760 * SS, 260 * SS, 1180 * SS], fill=(26, 14, 54))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * SS))
    img = _blend_add(img, glow)
    d = ImageDraw.Draw(img, "RGBA")

    M = 20                      # margin
    CW = W - 2 * M              # content width = 984

    # ---------------- masthead (8..122) ----------------
    es = fit_single(d, EYEBROW, 13, CW, bold=True)
    _text(d, M, 8, EYEBROW, es, CYAN, True)
    ds = fit_single(d, DATE_LINE, 46, CW, bold=True)
    _text(d, M, 24, DATE_LINE, ds, INK, True)
    dks = fit_single_i(d, DECK, 11.5, CW)
    _text_i(d, M, 73, DECK, dks, MUTED)
    _text(d, M, 89, STRAP, 10.5, MUTED)
    _text(d, M, 103, TIMELINE_LABEL, 10, CYAN, True)
    tlw = _tw(d, TIMELINE_LABEL, 10, True) / SS
    ts = fit_single(d, TIMELINE, 10, CW - tlw - 10, min_size=8.5)
    _text(d, M + tlw + 10, 103, TIMELINE, ts, INK)
    d.line([(M * SS, 120 * SS), ((M + CW) * SS, 120 * SS)], fill=CYAN, width=SS)
    d.line([(M * SS, 122 * SS), ((M + CW) * SS, 122 * SS)],
           fill=(55, 224, 255, 60), width=SS)

    # ---------------- hero: Taiwan referendum card (128..286) -------------
    hx, hy, hw, hh = M, 128, 580, 158
    _panel(d, hx, hy, hw, hh)
    paste_cover(img, HERO_ASSET, (hx + 8, hy + 8, hw - 16, 56), HERO_TAG, CYAN)
    _tag_chip(d, hx + 14, hy + 14, HERO_TAG, CYAN)
    hs = fit_single(d, HERO_HEADLINE, 17, hw - 20, bold=True, min_size=13)
    _text(d, hx + 10, hy + 70, HERO_HEADLINE, hs, INK, True)
    # YES/NO vote bar (share of valid ballots)
    vx, vy, vw, vh = hx + 10, hy + 96, hw - 20, 17
    yw = vw * HERO_YES_FRAC
    d.rounded_rectangle([vx * SS, vy * SS, (vx + vw) * SS, (vy + vh) * SS],
                        radius=4 * SS, fill=(40, 54, 78))
    d.rounded_rectangle([vx * SS, vy * SS, (vx + yw) * SS, (vy + vh) * SS],
                        radius=4 * SS, fill=CYAN)
    d.rectangle([(vx + yw - 4) * SS, vy * SS, (vx + yw) * SS,
                 (vy + vh) * SS], fill=CYAN)
    _text(d, vx + 7, vy + 3.5, HERO_YES, 9.5, (4, 20, 28), True)
    _text(d, vx + vw - _tw(d, HERO_NO, 9.5, True) / SS - 7, vy + 3.5,
          HERO_NO, 9.5, INK, True)
    _text(d, hx + 10, hy + 119, HERO_NOTE, 9.5, MUTED)
    _para(d, hx + 10, hy + 134, HERO_CAPTION, 9.5, hw - 20, 11.5, MUTED,
          max_lines=1)

    # lead rail (Netanyahu) beside the hero
    rx, rw = 616, 388
    _panel(d, rx, 128, rw, 158)
    _text(d, rx + 14, 138, LEAD_EYEBROW, 10.5, CYAN, True)
    ls, llines = fit_lines(d, LEAD_HEADLINE, 19, rw - 28, 2, bold=True,
                           min_size=15)
    ly = 156
    for ln in llines:
        _text(d, rx + 14, ly, ln, ls, INK, True)
        ly += 22.5
    _para(d, rx + 14, ly + 2, LEAD_BODY, 10.5, rw - 28, 12.5, MUTED,
          max_lines=3)
    d.line([((rx + 14) * SS, 252 * SS), ((rx + rw - 14) * SS, 252 * SS)],
           fill=PANEL_LINE, width=SS)
    _text(d, rx + 14, 257, LEAD_CHIP_NUM, 14.5, AMBER, True)
    _text(d, rx + 14 + _tw(d, LEAD_CHIP_NUM, 14.5, True) / SS + 8, 260.5,
          LEAD_CHIP_LABEL, 9.5, MUTED)

    # ---------------- card row A (292..428) ----------------
    col_x = [M, M + 334, M + 668]
    for cx, card in zip(col_x, CARDS_A):
        _card(d, img, cx, 292, 318, 136, card, 50, 15, 9.5)

    # ---------------- card row B (434..570) ----------------
    bx = [M, M + 248, M + 496, M + 744]
    for cx, card in zip(bx[:3], CARDS_B):
        _card(d, img, cx, 434, 240, 136, card, 48, 12.5, 9)
    # Taiwan local-vote text card with seat bar
    cx = bx[3]
    _panel(d, cx, 434, 240, 136)
    _tag_chip(d, cx + 10, 442, KMT_TAG, CYAN)
    sx, sy, sw, sh = cx + 10, 466, 220, 13
    kw = sw * 11 / 22.0
    dw = sw * 10 / 22.0
    d.rounded_rectangle([sx * SS, sy * SS, (sx + sw) * SS, (sy + sh) * SS],
                        radius=3 * SS, fill=FAINT)
    d.rounded_rectangle([sx * SS, sy * SS, (sx + kw + dw) * SS,
                         (sy + sh) * SS], radius=3 * SS, fill=(80, 230, 160))
    d.rectangle([((sx + kw + dw) - 3) * SS, sy * SS, (sx + kw + dw) * SS,
                 (sy + sh) * SS], fill=(80, 230, 160))
    d.rounded_rectangle([sx * SS, sy * SS, (sx + kw) * SS, (sy + sh) * SS],
                        radius=3 * SS, fill=CYAN)
    d.rectangle([((sx + kw) - 3) * SS, sy * SS, (sx + kw) * SS,
                 (sy + sh) * SS], fill=CYAN)
    _text(d, cx + 10, 483, KMT_SEATS_LABEL, 9, MUTED)
    hs, hlines = fit_lines(d, KMT_HEADLINE, 12.5, 220, 2, bold=True,
                           min_size=10.5)
    cy = 498
    for ln in hlines:
        _text(d, cx + 10, cy, ln, hs, INK, True)
        cy += 14.5
    _para(d, cx + 10, cy + 2, KMT_CAPTION, 9, 220, 11.5,
          MUTED, max_lines=3)

    # ---------------- mini scene row (576..672) ----------------
    mx = [M + i * 165 for i in range(6)]
    for cx, mini in zip(mx, MINIS):
        _mini(d, img, cx, 576, 159, 96, mini)

    # ---------------- map + numbers band (678..794) ----------------
    draw_map(d, M, 678, 560, 116)
    nx, nw = 592, 412
    _panel(d, nx, 678, nw, 116)
    _text(d, nx + 12, 685, NUMBERS_TITLE, 11, CYAN, True)
    d.line([((nx + 12) * SS, 702 * SS), ((nx + nw - 12) * SS, 702 * SS)],
           fill=PANEL_LINE, width=SS)
    colw = (nw - 24) / 2.0
    for i, (num, label) in enumerate(NUMBERS):
        cx = nx + 12 + (i % 2) * colw
        cy = 708 + (i // 2) * 22.5
        ns = fit_single(d, num, 15.5, 74, bold=True, min_size=11)
        _text(d, cx, cy, num, ns, AMBER, True)
        lw = _tw(d, num, ns, True) / SS
        _para(d, cx + lw + 6, cy + 2.5, label, 8.5, colw - lw - 12, 9.5,
              MUTED, max_lines=2)

    # ---------------- briefs (800..958) ----------------
    by = 800
    _text(d, M, by, BRIEFS_TITLE, 11.5, CYAN, True)
    d.line([(M * SS, (by + 17) * SS), ((M + CW) * SS, (by + 17) * SS)],
           fill=PANEL_LINE, width=SS)
    half = (len(BRIEFS) + 1) // 2
    for ci, col in enumerate((BRIEFS[:half], BRIEFS[half:])):
        cx = M if ci == 0 else M + 504
        cy = by + 24
        for headline, gloss in col:
            cy = _rich_line(d, cx, cy, headline, gloss, 472)

    # ---------------- footer: date check + how sure (964..1020) ------------
    fy = 964
    d.rounded_rectangle([M * SS, fy * SS, (M + CW) * SS, 1020 * SS],
                        radius=7 * SS, fill=(16, 20, 30),
                        outline=(90, 70, 30), width=SS)
    _text(d, M + 12, fy + 5, DATE_CHECK_LABEL, 9.5, AMBER, True)
    _para(d, M + 12, fy + 19, DATE_CHECK_TEXT, 9.5, 600, 11.5, MUTED,
          max_lines=3)
    _para(d, M + 636, fy + 5, HOW_SURE, 8.5, CW - 648, 10.5, FAINT,
          max_lines=5)

    return img.resize((W, H), Image.LANCZOS)


def _blend_add(a, b):
    """Deterministic per-pixel addition (saturating), no numpy dependency."""
    import array
    ab, bb = a.tobytes(), b.tobytes()
    out = array.array("B", bytes(min(255, x + y) for x, y in zip(ab, bb)))
    return Image.frombytes("RGB", a.size, out.tobytes())


def save_pil(img, out_path):
    """Save as JPEG, stepping quality down until the file fits 1 MiB."""
    import io
    for q in (90, 86, 82, 78, 74, 70):
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=q, optimize=True)
        data = buf.getvalue()
        if len(data) <= 1048576:
            break
    with open(out_path, "wb") as f:
        f.write(data)
    return len(data)


# --------------------------------------------------------------------------
# Stdlib fallback path (no Pillow): 5x7 stencil font + hand-rolled PNG
# --------------------------------------------------------------------------

_FONT5 = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": (".###.", "#...#", "....#", "..##.", "....#", "#...#", ".###."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".###."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
}


def _sanitize(text):
    """Map fancy punctuation onto the stencil font's alphabet."""
    repl = {"—": "-", "–": "-", "−": "-", "·": ".", "€": "EUR",
            "’": "'", "‘": "'", "“": '"', "”": '"', "…": "...",
            "≈": "=", "×": "x"}
    for k, v in repl.items():
        text = text.replace(k, v)
    return text


class _FB:
    """Tiny RGB pixel buffer with rect + stencil-text primitives."""

    def __init__(self, w, h, top, bot):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)
        for y in range(h):
            t = y / max(1, h - 1)
            r = int(top[0] + (bot[0] - top[0]) * t)
            g = int(top[1] + (bot[1] - top[1]) * t)
            b = int(top[2] + (bot[2] - top[2]) * t)
            row = bytes((r, g, b)) * w
            self.buf[y * w * 3:(y + 1) * w * 3] = row

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            off = (yy * self.w + x0) * 3
            self.buf[off:off + len(row)] = row

    def panel(self, x, y, w, h, fill=PANEL, line=PANEL_LINE):
        self.rect(x, y, w, h, line)
        self.rect(x + 1, y + 1, w - 2, h - 2, fill)

    def text(self, x, y, s, scale, color):
        s = _sanitize(s).upper()
        cx = x
        for ch in s:
            glyph = _FONT5.get(ch, _FONT5["?"])
            for gy, row in enumerate(glyph):
                for gx, cell in enumerate(row):
                    if cell == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale):
        return max(0, len(_sanitize(s)) * 6 * scale - scale)

    def wrap(self, s, scale, maxw):
        maxch = max(1, maxw // (6 * scale))
        lines, cur = [], ""
        for wd in _sanitize(s).upper().split():
            trial = wd if not cur else cur + " " + wd
            if len(trial) <= maxch or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, maxw, lh, color, max_lines=99):
        for ln in self.wrap(s, scale, maxw)[:max_lines]:
            self.text(x, y, ln, scale, color)
            y += lh
        return y


def render_fallback_png():
    """Simplified page, pure stdlib. Returns PNG bytes (1024x1024)."""
    fb = _FB(W, H, BG_TOP, BG_BOT)
    M, CW = 20, 984

    # masthead
    fb.text(M, 12, EYEBROW, 2, CYAN)
    dw = fb.text_w(DATE_LINE, 6)
    fb.text((W - dw) // 2, 34, DATE_LINE, 6, INK)
    fb.text(M, 84, STRAP, 2, MUTED)
    fb.para(M, 100, DECK, 1, CW, 9, MUTED, max_lines=1)
    fb.text(M, 109, TIMELINE_LABEL + "  " + TIMELINE, 1, CYAN)
    fb.rect(M, 118, CW, 2, CYAN)

    # hero panel: Taiwan referendum (procedural: no photos on this path)
    fb.panel(M, 122, 580, 116)
    fb.rect(M, 122, 580, 4, CYAN)
    fb.text(M + 12, 132, HERO_TAG, 1, CYAN)
    fb.para(M + 12, 146, HERO_HEADLINE, 2, 556, 17, INK, max_lines=2)
    fb.rect(M + 12, 186, int(556 * HERO_YES_FRAC), 10, CYAN)
    fb.rect(M + 12 + int(556 * HERO_YES_FRAC), 186,
            556 - int(556 * HERO_YES_FRAC), 10, FAINT)
    fb.text(M + 12, 202, HERO_YES + " / " + HERO_NO + " — " + HERO_NOTE, 1,
            MUTED)
    fb.para(M + 12, 216, HERO_CAPTION, 1, 556, 10, MUTED, max_lines=2)

    # lead rail
    rx, rw = 616, 388
    fb.panel(rx, 122, rw, 116)
    fb.rect(rx, 122, rw, 4, VIOLET)
    fb.text(rx + 12, 132, LEAD_EYEBROW, 1, CYAN)
    fb.para(rx + 12, 146, LEAD_HEADLINE, 2, rw - 24, 17, INK, max_lines=2)
    fb.para(rx + 12, 184, LEAD_BODY, 1, rw - 24, 10, MUTED, max_lines=3)
    fb.text(rx + 12, 218, LEAD_CHIP_NUM, 2, AMBER)
    fb.text(rx + 12 + fb.text_w(LEAD_CHIP_NUM, 2) + 8, 222,
            LEAD_CHIP_LABEL, 1, MUTED)

    # card rows (text-only panels on this path)
    col_x = [M, M + 334, M + 668]
    for cx, (_a, tag, headline, caption, accent) in zip(col_x, CARDS_A):
        fb.panel(cx, 246, 318, 144)
        fb.rect(cx, 246, 318, 3, accent)
        fb.text(cx + 10, 256, tag, 1, accent)
        fb.para(cx + 10, 272, headline, 2, 298, 17, INK, max_lines=2)
        fb.para(cx + 10, 312, caption, 1, 298, 10, MUTED, max_lines=7)
    bx = [M, M + 248, M + 496, M + 744]
    for cx, (_a, tag, headline, caption, accent) in zip(bx[:3], CARDS_B):
        fb.panel(cx, 398, 240, 144)
        fb.rect(cx, 398, 240, 3, accent)
        fb.text(cx + 10, 408, tag, 1, accent)
        fb.para(cx + 10, 424, headline, 2, 220, 17, INK, max_lines=2)
        fb.para(cx + 10, 464, caption, 1, 220, 10, MUTED, max_lines=7)
    cx = bx[3]
    fb.panel(cx, 398, 240, 144)
    fb.rect(cx, 398, 240, 3, CYAN)
    fb.text(cx + 10, 408, KMT_TAG, 1, CYAN)
    fb.rect(cx + 10, 424, 110, 8, CYAN)
    fb.rect(cx + 120, 424, 100, 8, (80, 230, 160))
    fb.rect(cx + 220, 424, 10, 8, FAINT)
    fb.text(cx + 10, 438, KMT_SEATS_LABEL, 1, MUTED)
    fb.para(cx + 10, 452, KMT_HEADLINE, 2, 220, 17, INK, max_lines=2)
    fb.para(cx + 10, 492, KMT_CAPTION, 1, 220, 10, MUTED, max_lines=4)

    # mini row (headline-only panels)
    for i, (_a, tag, headline, accent) in enumerate(MINIS):
        cx = M + i * 165
        fb.panel(cx, 550, 159, 104)
        fb.rect(cx, 550, 159, 3, accent)
        fb.text(cx + 8, 560, tag, 1, accent)
        fb.para(cx + 8, 576, headline, 1, 143, 9, INK, max_lines=7)

    # map band (dots only on this path) + numbers
    fb.panel(M, 662, 560, 124)
    fb.text(M + 12, 670, MAP_TITLE, 1, CYAN)
    lon0, lon1, lat0, lat1 = -170.0, 190.0, 84.0, -58.0
    for lon, lat, feat in PINS:
        X = int(M + 10 + (lon - lon0) / (lon1 - lon0) * 540)
        Y = int(662 + 24 + (lat1 - lat) / (lat1 - lat0) * 92)
        fb.rect(X - 1, Y - 1, 3, 3, AMBER if feat else CYAN)
    nx, nw = 592, 412
    fb.panel(nx, 662, nw, 124)
    fb.text(nx + 12, 670, NUMBERS_TITLE, 2, CYAN)
    for i, (num, label) in enumerate(NUMBERS):
        cx = nx + 12 + (i % 2) * 200
        cy = 694 + (i // 2) * 23
        fb.text(cx, cy, num, 2, AMBER)
        fb.para(cx + fb.text_w(num, 2) + 6, cy + 3, label, 1, 120, 9,
                MUTED, max_lines=2)

    # briefs
    by = 794
    fb.text(M, by, BRIEFS_TITLE, 2, CYAN)
    fb.rect(M, by + 20, CW, 1, PANEL_LINE)
    half = (len(BRIEFS) + 1) // 2
    for ci, col in enumerate((BRIEFS[:half], BRIEFS[half:])):
        cx = M if ci == 0 else M + 504
        cy = by + 28
        for headline, gloss in col:
            cy = fb.para(cx, cy, headline + " - " + gloss, 1, 472, 9,
                         MUTED, max_lines=1) + 3

    # footer
    fy = 962
    fb.panel(M, fy, CW, 56, fill=(16, 20, 30), line=(90, 70, 30))
    fb.text(M + 12, fy + 5, DATE_CHECK_LABEL, 1, AMBER)
    fb.para(M + 12, fy + 17, DATE_CHECK_TEXT, 1, 600, 9, MUTED, max_lines=4)
    fb.para(M + 636, fy + 5, HOW_SURE, 1, CW - 648, 9, FAINT, max_lines=5)

    import struct
    import zlib

    def chunk(typ, data):
        return (struct.pack(">I", len(data)) + typ + data +
                struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))

    raw = b"".join(b"\x00" + bytes(fb.buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


# --------------------------------------------------------------------------
# Entry point
# --------------------------------------------------------------------------

def main():
    out_dir = output_dir()
    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception:
        pass
    out_path = os.path.join(out_dir, "entry.png")
    if HAVE_PIL:
        try:
            img = render_pil()
            n = save_pil(img, out_path)
            print("pillow path: wrote %s (%d bytes)" % (out_path, n),
                  file=sys.stderr)
            return
        except Exception as exc:                       # never ship nothing
            print("pillow path failed (%r); using stdlib fallback" % (exc,),
                  file=sys.stderr)
    data = render_fallback_png()
    with open(out_path, "wb") as f:
        f.write(data)
    print("stdlib fallback: wrote %s (%d bytes)" % (out_path, len(data)),
          file=sys.stderr)


if __name__ == "__main__":
    main()
