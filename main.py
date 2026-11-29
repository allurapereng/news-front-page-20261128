#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
THE WORLD IN ONE PAGE — Saturday 28 November 2026.

Renders one 1024x1024 front page of the day's world news to entry.png.

Two render paths, both fully deterministic and offline:
  (a) Pillow path  — the page is composed at 2048x2048 (2x supersample) and
      downscaled to 1024x1024.  Scene panels composite the painted scene
      images in assets/; every word of text is drawn by this program.
      A missing or unreadable asset degrades to a labelled procedural
      gradient placeholder for that panel — the render never crashes.
  (b) Stdlib fallback — if Pillow is unavailable, a simplified version of
      the same page is drawn with a built-in 5x7 stencil font and written
      as a PNG using only zlib/struct.

Output: MAKEFUN_OUTPUT_DIR if set, else /output if it exists, else ".".
The Pillow path writes JPEG bytes (the gate detects the format from the
first bytes); the fallback writes PNG bytes.  Both are named entry.png.

All news content comes from stories.json's source research (28 Nov 2026
reports); contested figures are labelled as claims on the page itself.
"""

import os
import sys

# --------------------------------------------------------------------------
# Page copy (verbatim facts from the day's reporting — see stories.json)
# --------------------------------------------------------------------------

DATE_LINE = "SATURDAY 28 NOVEMBER 2026"
EYEBROW = "THE WORLD IN ONE PAGE — ONE DAY, ONE IMAGE"
STRAP = "All stories below were reported on Saturday 28 November 2026"

HERO_ASSET = "hero-parade.jpg"
HERO_TAG = "NEW YORK · AMERICAS"
HERO_HEADLINE = "MACY'S 100TH PARADE MARCHES — ON SATURDAY"
HERO_CAPTION = ("First weather postponement in its 100 years: Thanksgiving gusts of "
                "54 mph and a record 2.18 in of rain; Saturday's sky was clear.")

LEAD_EYEBROW = "LEAD STORY · MIDDLE EAST"
LEAD_HEADLINE = "NETANYAHU OFFERS RIVAL FIRST TURN AS PM"
LEAD_BODY = ("Netanyahu offered Gadi Eisenkot the first turn as prime minister in a "
             "rotation unity government, citing 'existential danger'. Likud "
             "outpolled Eisenkot's Yashar by about 250,000 votes. (Reuters)")
LEAD_CHIP_NUM = "250,000"
LEAD_CHIP_LABEL = "Likud's vote margin over Yashar"

# (asset, place tag, headline, caption, accent)
CARDS_ROW1 = [
    ("kunar.jpg", "KUNAR · ASIA-PACIFIC",
     "BLAST AT AFGHAN SCHOOL KILLS CHILDREN",
     "Explosion near Shagai Middle School, Asadabad, Kunar. First reports: 10 dead, "
     "110 hurt — later counts ran higher; officials blamed a mining-explosives "
     "depot. (AP/CNN)", (255, 107, 107)),
    ("drones.jpg", "UKRAINE · EUROPE",
     "DRONE NIGHT OVER UKRAINE",
     "Kyiv: Russia launched 162 drones, 141 downed, hits at 13 sites. Moscow claims "
     "1,246 Ukrainian drones downed. Both figures are claims, unverified. (AP)",
     (157, 123, 255)),
    ("quake.jpg", "LOS ANGELES · AMERICAS",
     "QUAKE SWARM SHAKES LOS ANGELES",
     "Magnitude 5.0 off Manhattan Beach, 90+ aftershocks, glass down at LAX, piers "
     "closed — no major damage or injuries. (USGS/CNN)", (255, 184, 77)),
]
CARDS_ROW2 = [
    ("taiwan.jpg", "TAIWAN · ASIA-PACIFIC",
     "TAIWAN VOTE: KMT 11, DPP 10",
     "All 22 mayor and magistrate races counted. Taipei held by the KMT, Taichung "
     "flips to the DPP; Yunlin was decided by 173 votes. (Focus Taiwan)",
     (55, 224, 255)),
    ("palmeiras.jpg", "MONTEVIDEO · AMERICAS",
     "PALMEIRAS LIFT FOURTH LIBERTADORES CROWN",
     "A 1–0 win over Estudiantes in Montevideo, Ramón Sosa the scorer, sends "
     "Palmeiras to the Intercontinental Cup. (Match reports)", (80, 230, 160)),
    ("panda.jpg", "BOGOR · ASIA-PACIFIC",
     "PANDA RIO TURNS ONE IN BOGOR",
     "Rio, Indonesia's first locally born giant panda, celebrated a first birthday "
     "at the Bogor sanctuary. (Press of Asia)", (255, 150, 200)),
]

NUMBERS_TITLE = "THE DAY IN NUMBERS"
NUMBERS = [
    ("$13.1B", "US Black Friday online sales, a record (+11%)"),
    ("−50%", "Trump-backed World Liberty token overnight"),
    ("2,500 km", "Vietnam–Singapore subsea cable, 600 Tbps"),
    ("Rp 500 trillion", "Indonesia's fuel-subsidy bill"),
    ("$6.95B", "Philippines' record trade deficit"),
    ("30%", "of Simandou revenue to Guinea's new fund"),
    ("M6.7", "deep quake under Kamchatka, no tsunami threat"),
]

BRIEFS_TITLE = "AROUND THE WORLD — MORE OF THE DAY"
# three columns of (headline, gloss)
BRIEF_COLS = [
    [("VICTORIA COALITION LANDSLIDE ENDS LABOR ERA",
      "Jess Wilson, 36, becomes the 51st premier"),
     ("TWO MSF GUARDS KILLED IN GAZA; ACCOUNTS DISPUTED",
      "Clinic suspended; the IDF disputes MSF's account"),
     ("BRENTFORD THRASH MAN UNITED 4–0 AT OLD TRAFFORD",
      "Callum Wilson scores two first-half goals"),
     ("BLOODLINE WIN WARGAMES AT SURVIVOR SERIES",
      "Rey Mysterio announces retirement for June 2027")],
    [("MYANMAR AIRSTRIKES KILL SCORES IN THREE DAYS",
      "Yonhap tally: at least 59 killed"),
     ("SPAIN REACH DAVIS CUP FINAL, FACE ITALY",
      "Alcaraz and Jodar win in straight sets"),
     ("MOODY'S LIFTS VIETNAM TO Ba1",
      "Press of Asia reports the upgrade"),
     ("EIGHT NATIONS CALL FOR PALESTINIAN ELECTIONS",
      "Joint call targets first quarter of 2027")],
    [("INDIA WOMEN TAKE HOCKEY CROWN 3–1 OVER CHINA",
      "Deepika top scorer with 12 goals"),
     ("NZ COALITION ONE SEAT SHORT AFTER FINAL COUNT",
      "Coalition holds 65 of 130 seats"),
     ("FRANCE HOLDS A+ RATING, OUTLOOK NEGATIVE",
      "Lescure holds 5% deficit target for 2027"),
     ("MALAYSIA BUDGET 2027 PASSES LOWER HOUSE",
      "Budget passed by voice vote")],
]

DATE_CHECK_LABEL = "DATE CHECK — REPORTED ON 28 NOV, HAPPENED EARLIER"
DATE_CHECK_TEXT = ("Kenya cult leader guilty over 123 deaths (verdict Fri 27 Nov) · "
                   "Germany passes €556B budget (Fri 27 Nov) · Canada upholds "
                   "Quebec symbols ban (Fri 27 Nov)")
FOOTER_LINE = ("Claims are labelled as claims; tolls that differ between reports say "
               "so. · Sources: Reuters · AP · CNN · ABC (AU) · Focus Taiwan · USGS "
               "· MSF · BBC Sport")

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


def _font(size, bold=False):
    """DejaVu Sans at `size` final-scale px (scaled by SS). Cached."""
    key = (int(size * SS), bold)
    if key in _font_cache:
        return _font_cache[key]
    names = ["DejaVuSans-Bold.ttf"] if bold else ["DejaVuSans.ttf"]
    names.append("LiberationSans-Bold.ttf" if bold else "LiberationSans-Regular.ttf")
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
    """Labelled procedural gradient panel (used only when an asset is absent).

    w, h are final-scale; the returned image is supersampled (w*SS, h*SS).
    All drawing here is in supersampled pixels."""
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
    # measure in final-scale units via a scratch draw, then draw supersampled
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


def _rich_brief(d, x, y, headline, gloss, maxw):
    """Bold headline flowing into a regular gloss, word-wrapped as one run.

    maxw is final-scale; drawing happens in supersampled pixels."""
    fb, fr = _font(10.5, True), _font(10.5)
    space_w = d.textlength(" ", font=fr)
    words = [(w, True) for w in headline.split()]
    words += [("—", False)] + [(w, False) for w in gloss.split()]
    lines, cur, curw = [], [], 0.0
    for wd, b in words:
        ww = d.textlength(wd, font=fb if b else fr)
        add = ww if not cur else ww + space_w
        if cur and curw + add > maxw * SS:
            lines.append(cur)
            cur, curw = [(wd, b)], ww
        else:
            cur.append((wd, b))
            curw += add
    if cur:
        lines.append(cur)
    for ln in lines[:2]:
        cx = x * SS
        for wd, b in ln:
            f = fb if b else fr
            d.text((cx, y * SS), wd, font=f, fill=INK if b else MUTED)
            cx += d.textlength(wd, font=f) + space_w
        y += 13
    return y


def _card(d, base, x, y, w, h, card):
    asset, tag, headline, caption, accent = card
    _panel(d, x, y, w, h)
    paste_cover(base, asset, (x + 8, y + 8, w - 16, 76), tag, accent)
    # place tag chip on the image's top-left
    d.rounded_rectangle([(x + 14) * SS, (y + 14) * SS,
                         (x + 14 + _tw(d, tag, 8.5, True) / SS + 12) * SS,
                         (y + 14 + 15) * SS],
                        radius=4 * SS, fill=(4, 8, 16))
    _text(d, x + 20, y + 17.5, tag, 8.5, accent, True)
    hs, hlines = fit_lines(d, headline, 15, w - 20, 2, bold=True, min_size=11.5)
    cy = y + 90
    for ln in hlines:
        _text(d, x + 10, cy, ln, hs, INK, True)
        cy += 17.5
    _para(d, x + 10, y + 128, caption, 10, w - 20, 12.5, MUTED, max_lines=4)


def render_pil():
    """Compose the page at 2x and downscale. Returns a 1024x1024 RGB image."""
    img = vgrad(W * SS, H * SS, BG_TOP, BG_BOT)
    # soft neon glows (deterministic: fixed geometry, gaussian blur)
    glow = Image.new("RGB", (W * SS, H * SS), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([620 * SS, -260 * SS, 1180 * SS, 180 * SS], fill=(0, 42, 54))
    gd.ellipse([-240 * SS, 760 * SS, 260 * SS, 1180 * SS], fill=(26, 14, 54))
    glow = glow.filter(ImageFilter.GaussianBlur(90 * SS))
    img = _blend_add(img, glow)
    d = ImageDraw.Draw(img, "RGBA")

    M = 20                      # margin
    CW = W - 2 * M              # content width = 984

    # ---------------- masthead ----------------
    es = fit_single(d, EYEBROW, 13, CW, bold=True)
    _text(d, M, 10, EYEBROW, es, CYAN, True)
    ds = fit_single(d, DATE_LINE, 56, CW, bold=True)
    _text(d, M, 28, DATE_LINE, ds, INK, True)
    _text(d, M, 88, STRAP, 11.5, MUTED)
    d.line([(M * SS, 104 * SS), ((M + CW) * SS, 104 * SS)], fill=CYAN, width=SS)
    d.line([(M * SS, 106 * SS), ((M + CW) * SS, 106 * SS)],
           fill=(55, 224, 255, 60), width=SS)

    # ---------------- hero row (112..280) ----------------
    paste_cover(img, HERO_ASSET, (M, 112, 596, 168), HERO_TAG, CYAN)
    # caption bar over the hero image's lower third
    bar = Image.new("RGBA", (596 * SS, 60 * SS), (4, 8, 16, 224))
    img.paste(bar, (M * SS, 220 * SS), bar)
    d.line([(M * SS, 220 * SS), ((M + 596) * SS, 220 * SS)], fill=CYAN, width=SS)
    hs = fit_single(d, HERO_HEADLINE, 15.5, 596 - 24, bold=True, min_size=13)
    _text(d, M + 12, 226, HERO_HEADLINE, hs, INK, True)
    _para(d, M + 12, 247, HERO_CAPTION, 10, 596 - 24, 12.5, MUTED, max_lines=2)

    # right rail: the text lead
    rx, rw = 632, 372
    _panel(d, rx, 112, rw, 168)
    _text(d, rx + 14, 124, LEAD_EYEBROW, 10.5, CYAN, True)
    ls, llines = fit_lines(d, LEAD_HEADLINE, 19.5, rw - 28, 2, bold=True,
                           min_size=15)
    ly = 142
    for ln in llines:
        _text(d, rx + 14, ly, ln, ls, INK, True)
        ly += 23
    _para(d, rx + 14, ly + 4, LEAD_BODY, 11, rw - 28, 13.5, MUTED, max_lines=4)
    # stat chip along the rail's foot
    d.line([((rx + 14) * SS, 252 * SS), ((rx + rw - 14) * SS, 252 * SS)],
           fill=PANEL_LINE, width=SS)
    _text(d, rx + 14, 258, LEAD_CHIP_NUM, 15, AMBER, True)
    _text(d, rx + 14 + _tw(d, LEAD_CHIP_NUM, 15, True) / SS + 8, 261.5,
          LEAD_CHIP_LABEL, 10, MUTED)

    # ---------------- scene rows ----------------
    col_x = [M, M + 334, M + 668]
    col_w = 318
    for row_cards, ry in ((CARDS_ROW1, 288), (CARDS_ROW2, 478)):
        for cx, card in zip(col_x, row_cards):
            _card(d, img, cx, ry, col_w, 182, card)

    # ---------------- the day in numbers (668..784) ----------------
    ny = 668
    _panel(d, M, ny, CW, 116)
    _text(d, M + 14, ny + 9, NUMBERS_TITLE, 12, CYAN, True)
    d.line([((M + 14) * SS, (ny + 28) * SS), ((M + CW - 14) * SS, (ny + 28) * SS)],
           fill=PANEL_LINE, width=SS)
    colw = CW / 4.0
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + 14 + (i % 4) * colw
        cy = ny + 36 if i < 4 else ny + 78
        ns = fit_single(d, num, 19, colw - 22, bold=True, min_size=13)
        _text(d, cx, cy, num, ns, AMBER, True)
        _para(d, cx, cy + 21, label, 9.5, colw - 22, 10.5, MUTED, max_lines=2)

    # ---------------- briefs (792..952) ----------------
    by = 792
    _text(d, M, by, BRIEFS_TITLE, 11.5, CYAN, True)
    d.line([(M * SS, (by + 18) * SS), ((M + CW) * SS, (by + 18) * SS)],
           fill=PANEL_LINE, width=SS)
    for ci, col in enumerate(BRIEF_COLS):
        cx = col_x[ci]
        cy = by + 28
        for headline, gloss in col:
            cy = _rich_brief(d, cx, cy, headline, gloss, col_w - 16) + 6

    # ---------------- footer: date check + how sure (960..1018) ----------------
    fy = 960
    d.rounded_rectangle([M * SS, fy * SS, (M + CW) * SS, 1018 * SS],
                        radius=7 * SS, fill=(16, 20, 30),
                        outline=(90, 70, 30), width=SS)
    _text(d, M + 12, fy + 6, DATE_CHECK_LABEL, 10, AMBER, True)
    _para(d, M + 12, fy + 21, DATE_CHECK_TEXT, 10, CW - 24, 12, MUTED,
          max_lines=2)
    _text(d, M + 12, fy + 47, FOOTER_LINE,
          fit_single(d, FOOTER_LINE, 10, CW - 24), FAINT)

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
    fb.rect(M, 104, CW, 2, CYAN)

    # hero panel (procedural: no photos on this path)
    fb.panel(M, 112, 596, 168)
    fb.rect(M, 112, 596, 4, CYAN)
    fb.text(M + 12, 124, HERO_TAG, 1, CYAN)
    fb.para(M + 12, 140, HERO_HEADLINE, 2, 572, 17, INK, max_lines=2)
    fb.para(M + 12, 182, HERO_CAPTION, 1, 572, 10, MUTED, max_lines=4)
    fb.text(M + 12, 232, "(AP / WSJ)", 1, FAINT)

    # lead rail
    rx, rw = 632, 372
    fb.panel(rx, 112, rw, 168)
    fb.rect(rx, 112, rw, 4, VIOLET)
    fb.text(rx + 12, 124, LEAD_EYEBROW, 1, CYAN)
    fb.para(rx + 12, 140, LEAD_HEADLINE, 2, rw - 24, 17, INK, max_lines=2)
    fb.para(rx + 12, 182, LEAD_BODY, 1, rw - 24, 10, MUTED, max_lines=5)
    fb.text(rx + 12, 244, LEAD_CHIP_NUM, 2, AMBER)
    fb.text(rx + 12 + fb.text_w(LEAD_CHIP_NUM, 2) + 8, 248,
            LEAD_CHIP_LABEL, 1, MUTED)

    # scene cards (text-only panels on this path)
    col_x = [M, M + 334, M + 668]
    for cards, ry in ((CARDS_ROW1, 288), (CARDS_ROW2, 478)):
        for cx, (_a, tag, headline, caption, accent) in zip(col_x, cards):
            fb.panel(cx, ry, 318, 182)
            fb.rect(cx, ry, 318, 3, accent)
            fb.text(cx + 10, ry + 10, tag, 1, accent)
            fb.para(cx + 10, ry + 26, headline, 2, 298, 17, INK, max_lines=2)
            fb.para(cx + 10, ry + 66, caption, 1, 298, 10, MUTED, max_lines=10)

    # numbers
    ny = 668
    fb.panel(M, ny, CW, 116)
    fb.text(M + 14, ny + 9, NUMBERS_TITLE, 2, CYAN)
    for i, (num, label) in enumerate(NUMBERS):
        cx = M + 14 + (i % 4) * 246
        cy = ny + 38 if i < 4 else ny + 80
        fb.text(cx, cy, num, 2, AMBER)
        fb.para(cx, cy + 17, label, 1, 228, 9, MUTED, max_lines=2)

    # briefs
    by = 792
    fb.text(M, by, BRIEFS_TITLE, 2, CYAN)
    fb.rect(M, by + 20, CW, 1, PANEL_LINE)
    for ci, col in enumerate(BRIEF_COLS):
        cx = col_x[ci]
        cy = by + 30
        for headline, gloss in col:
            cy = fb.para(cx, cy, headline, 1, 302, 9, INK, max_lines=2)
            cy = fb.para(cx, cy, gloss, 1, 302, 9, MUTED, max_lines=1) + 5

    # footer
    fy = 960
    fb.panel(M, fy, CW, 58, fill=(16, 20, 30), line=(90, 70, 30))
    fb.text(M + 12, fy + 6, DATE_CHECK_LABEL, 1, AMBER)
    fb.para(M + 12, fy + 18, DATE_CHECK_TEXT, 1, CW - 24, 9, MUTED, max_lines=2)
    fb.text(M + 12, fy + 42, FOOTER_LINE, 1, FAINT)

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
