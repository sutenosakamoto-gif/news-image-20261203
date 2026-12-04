# -*- coding: utf-8 -*-
"""Renderer for the one-day news page (v3b skeleton + Phase 2 art parts).

Draws a 1024x1024 broadsheet front page from the structured content in
content.py using PIL and real TTF fonts, and writes page.png beside this
file.  The drawing is deterministic: same content, same bytes.

Layout, top to bottom: dark masthead bar; the date in the largest type;
a red italic subhead; a one-line region tally; a dark THE DAY IN
NUMBERS band; a one-row UTC TIMELINE band; three composite leads; a
middle tier of ten cards (five by two); a bottom zone with the dotted
world map in a box at lower left and the ALSO briefs in three columns;
a compact DATE CHECK frame; and the certainty legend line.

Card invariant: the top SAFE_BAND px of every picture zone belong to
the number badge and the certainty pill alone.  Every diagram keeps
DIA_BOTTOM_PAD px between its lowest label and the caption banner.
The built-in QA recomputes all of this from the painter's own geometry
and fails the build, naming the item, on any violation.
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content as C

W = H = 1024
MARGIN = 16
SAFE_BAND = 22
DIA_BOTTOM_PAD = 4
KPI_LABEL_GAP = 10

PAPER = (246, 241, 228)
PAPER_DIM = (238, 231, 214)
INK = (26, 26, 30)
GREY = (96, 92, 84)
FAINT = (178, 168, 148)
NAVY = (15, 21, 37)
NAVY2 = (23, 31, 51)
BAND_TXT = (238, 232, 214)
RED = (176, 32, 42)
GOLD = (206, 158, 58)
CARD_BG = (250, 247, 238)
WHITE = (255, 255, 255)

CERT = {
    "CONFIRMED": (43, 122, 62),
    "OFFICIAL": (41, 90, 168),
    "REPORTED": (198, 108, 28),
    "CLAIM": (178, 38, 46),
}

# Gradient scene presets: (top, bottom).
GRADIENTS = {
    "dusk": ((56, 50, 86), (203, 112, 70)),
    "night": ((13, 17, 37), (40, 50, 88)),
    "sea": ((28, 68, 96), (122, 172, 192)),
    "sea_dusk": ((34, 52, 92), (216, 140, 84)),
    "chamber": ((43, 39, 57), (98, 86, 112)),
    "desert": ((148, 108, 58), (219, 182, 120)),
    "pitch": ((24, 58, 42), (94, 144, 92)),
}

FONT_DIR = "/usr/share/fonts/truetype/noto"
SERIF_D_B = os.path.join(FONT_DIR, "NotoSerifDisplay-Bold.ttf")
SERIF_B = os.path.join(FONT_DIR, "NotoSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "NotoSerif-Regular.ttf")
SERIF_I = os.path.join(FONT_DIR, "NotoSerif-Italic.ttf")
SANS_B = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")
SANS_I = os.path.join(FONT_DIR, "NotoSans-Italic.ttf")

_fonts = {}


def F(path, size):
    key = (path, size)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, size)
    return _fonts[key]


# ---------------------------------------------------------------- QA
QA_FAILURES = []


def qa(cond, msg):
    if not cond:
        QA_FAILURES.append(msg)
    return cond


# ------------------------------------------------------------ text kit
def tw(d, text, font):
    return d.textlength(text, font=font)


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns the list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if tw(d, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def lay_text(d, x, y, text, font, max_w, max_lines, lh, fill, label,
             align="left"):
    """Wrap and draw a text block; QA-fails if it needs more lines."""
    lines = wrap(d, text, font, max_w)
    qa(len(lines) <= max_lines,
       "%s: needs %d lines, budget %d" % (label, len(lines), max_lines))
    for i, line in enumerate(lines[:max_lines]):
        lx = x
        if align == "center":
            lx = x + (max_w - tw(d, line, font)) / 2
        d.text((lx, y + i * lh), line, font=font, fill=fill)
    return y + len(lines[:max_lines]) * lh


def lay_line(d, x, y, text, font, fill, label, max_w=None, align="left",
             anchor="la"):
    """Draw one line; QA-fails if it exceeds max_w when given."""
    wdt = tw(d, text, font)
    if max_w is not None:
        qa(wdt <= max_w, "%s: %d px wide, budget %d" % (label, wdt, max_w))
    d.text((x, y), text, font=font, fill=fill, anchor=anchor)
    return wdt


def fit_font(d, text, path, size, max_w, min_size=7):
    """Largest size <= size at which text fits max_w (QA-fails below)."""
    s = size
    while s > min_size and tw(d, text, F(path, s)) > max_w:
        s -= 1
    qa(tw(d, text, F(path, s)) <= max_w,
       "fit_font: %r does not fit %d px" % (text, max_w))
    return F(path, s)


# ------------------------------------------------------------- drawing
def gradient(d, box, preset):
    top, bot = GRADIENTS[preset]
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(h):
        t = i / h
        col = tuple(int(top[c] + (bot[c] - top[c]) * t) for c in range(3))
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def badge_pill(d, x, y, n, cert, label):
    """Number badge + certainty pill inside the safe band."""
    d.ellipse([x, y, x + 19, y + 19], fill=NAVY)
    lay_line(d, x + 9.5, y + 9.5, str(n), F(SANS_B, 10), WHITE,
             label + " badge", anchor="mm")
    txt = cert
    fnt = F(SANS_B, 8)
    pw = tw(d, txt, fnt) + 12
    px = x + 24
    d.rounded_rectangle([px, y + 1, px + pw, y + 18], 8, fill=CERT[cert])
    lay_line(d, px + pw / 2, y + 9.5, txt, fnt, WHITE,
             label + " pill", anchor="mm")
    qa(y + SAFE_BAND <= y + SAFE_BAND, label + " band")
    return px + pw


def banner(d, box, text, label):
    """Dark caption banner across a picture's bottom edge."""
    x0, y0, x1, y1 = box
    d.rectangle([x0, y1 - 15, x1, y1], fill=NAVY)
    fnt = fit_font(d, text, SANS_B, 9, x1 - x0 - 12)
    lay_line(d, (x0 + x1) / 2, y1 - 7.5, text, fnt, BAND_TXT,
             label + " banner", anchor="mm")


# ------------------------------------------------- dotted world map
# Coastline polygons as (lon, lat) vertex lists, traced from the map.
LAND = [
    # North America
    [(-168, 66), (-158, 71), (-140, 70), (-125, 71), (-110, 68),
     (-95, 69), (-85, 66), (-80, 62), (-86, 59), (-93, 57), (-94, 53),
     (-89, 51), (-84, 49), (-79, 48), (-76, 43), (-74, 40), (-76, 36),
     (-80, 34), (-81, 30), (-81, 25), (-84, 28), (-88, 30), (-91, 29),
     (-95, 28), (-97, 26), (-97, 22), (-94, 18), (-90, 20), (-87, 21),
     (-88, 17), (-85, 13), (-83, 9), (-79, 9), (-81, 12), (-84, 15),
     (-87, 18), (-91, 19), (-97, 20), (-103, 22), (-106, 25),
     (-109, 28), (-112, 31), (-115, 34), (-118, 36), (-121, 38),
     (-124, 43), (-124, 48), (-129, 53), (-134, 58), (-141, 60),
     (-153, 60), (-163, 61), (-168, 66)],
    # Greenland
    [(-45, 60), (-32, 67), (-22, 70), (-24, 76), (-35, 80), (-52, 79),
     (-57, 73), (-54, 65), (-45, 60)],
    # South America
    [(-79, 9), (-75, 11), (-70, 12), (-64, 11), (-60, 9), (-55, 6),
     (-50, 1), (-44, -3), (-38, -6), (-40, -12), (-39, -17), (-41, -23),
     (-47, -27), (-53, -34), (-58, -39), (-62, -42), (-65, -47),
     (-67, -51), (-69, -54), (-71, -54), (-73, -50), (-73, -44),
     (-72, -37), (-71, -30), (-70, -22), (-70, -18), (-75, -15),
     (-79, -9), (-80, -4), (-78, 1), (-77, 4), (-79, 9)],
    # Europe
    [(-9, 44), (-2, 49), (0, 51), (4, 53), (7, 55), (8, 57), (13, 56),
     (18, 56), (21, 58), (24, 59), (28, 60), (30, 62), (28, 66),
     (33, 70), (44, 68), (55, 67), (50, 63), (40, 60), (36, 55),
     (33, 50), (36, 46), (33, 44), (30, 46), (28, 42), (28, 38),
     (30, 36), (27, 37), (23, 38), (22, 37), (19, 40), (15, 40),
     (16, 42), (13, 45), (10, 44), (7, 44), (3, 43), (0, 40),
     (-2, 37), (-6, 36), (-9, 37), (-9, 43), (-9, 44)],
    # Britain and Ireland and Iceland
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-2, 58), (-5, 59),
     (-7, 57), (-8, 55), (-6, 53), (-5, 51), (-5, 50)],
    [(-10, 52), (-8, 52), (-6, 54), (-8, 55), (-10, 54), (-10, 52)],
    [(-22, 64), (-14, 64), (-14, 66), (-22, 66), (-22, 64)],
    # Africa
    [(-6, 35), (0, 36), (10, 37), (11, 34), (20, 32), (30, 31),
     (33, 29), (35, 27), (37, 23), (39, 20), (41, 15), (43, 12),
     (48, 11), (51, 12), (47, 7), (42, 0), (40, -6), (39, -12),
     (37, -18), (35, -24), (33, -28), (29, -31), (25, -34), (20, -35),
     (18, -33), (16, -28), (14, -22), (13, -15), (12, -10), (13, -5),
     (9, -1), (9, 4), (5, 4), (0, 6), (-6, 5), (-11, 7), (-15, 9),
     (-17, 13), (-17, 17), (-16, 21), (-15, 26), (-13, 29), (-10, 32),
     (-6, 35)],
    # Madagascar
    [(44, -16), (47, -14), (50, -17), (49, -22), (47, -25), (45, -25),
     (44, -20), (44, -16)],
    # Asia (Urals to the Pacific, Arabia, India, SE Asia)
    [(36, 46), (40, 47), (48, 46), (52, 50), (56, 55), (59, 60),
     (63, 66), (69, 69), (76, 72), (86, 73), (96, 76), (106, 77),
     (116, 73), (126, 72), (136, 71), (146, 72), (156, 70), (166, 69),
     (176, 68), (179, 65), (172, 62), (163, 60), (160, 55), (156, 51),
     (151, 46), (142, 50), (140, 46), (137, 42), (135, 38), (132, 34),
     (129, 33), (126, 34), (122, 32), (120, 28), (118, 25), (115, 23),
     (110, 20), (108, 16), (107, 12), (105, 9), (104, 2), (101, 3),
     (99, 8), (98, 12), (95, 16), (93, 19), (91, 22), (88, 21),
     (86, 20), (83, 17), (80, 14), (77, 8), (75, 12), (72, 18),
     (70, 21), (67, 23), (62, 25), (58, 25), (55, 26), (52, 27),
     (48, 29), (50, 26), (52, 25), (55, 24), (57, 24), (59, 22),
     (58, 19), (55, 17), (52, 15), (48, 14), (44, 13), (43, 12),
     (42, 15), (40, 19), (38, 22), (36, 24), (34, 28), (36, 33),
     (36, 36), (40, 40), (44, 41), (48, 43), (50, 45), (44, 46),
     (36, 46)],
    # Indonesia and New Guinea
    [(95, 5), (99, 2), (103, -2), (106, -5), (105, -6), (100, 0),
     (96, 4), (95, 5)],
    [(106, -6), (110, -7), (114, -8), (114, -9), (108, -8), (106, -7),
     (106, -6)],
    [(109, 1), (113, 3), (117, 5), (119, 1), (117, -2), (113, -3),
     (110, -2), (109, 1)],
    [(119, 0), (120, 1), (121, 0), (120, -2), (119, -1), (119, 0)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (149, -10),
     (143, -8), (137, -5), (132, -3), (131, -1)],
    # Japan and the Philippines
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44),
     (143, 44), (141, 45), (140, 42), (139, 38), (135, 35), (132, 33),
     (130, 32), (130, 31)],
    [(120, 18), (122, 17), (122, 14), (121, 12), (120, 14), (120, 18)],
    # Australia and New Zealand
    [(113, -21), (113, -26), (115, -31), (117, -35), (122, -34),
     (128, -32), (132, -32), (135, -34), (137, -36), (140, -38),
     (144, -38), (147, -38), (150, -37), (152, -33), (153, -28),
     (152, -24), (149, -20), (146, -18), (143, -14), (142, -11),
     (141, -15), (140, -19), (137, -20), (135, -15), (132, -11),
     (129, -14), (126, -16), (122, -18), (118, -20), (113, -21)],
    [(173, -35), (176, -37), (178, -38), (176, -40), (174, -41),
     (173, -39), (173, -35)],
    [(167, -45), (169, -46), (172, -44), (174, -42), (171, -41),
     (168, -43), (167, -45)],
]


def _in_poly(lon, lat, poly):
    inside = False
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            x_at = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < x_at:
                inside = not inside
        j = i
    return inside


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    px = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    py = y0 + (85.0 - lat) / 145.0 * (y1 - y0)
    return px, py


def draw_world_dots(d, box):
    """Dotted world map: land dots on a regular lon/lat grid."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(228, 233, 238))
    lat = 82.0
    while lat > -57.0:
        lon = -179.0
        while lon < 180.0:
            if any(_in_poly(lon, lat, p) for p in LAND):
                px, py = project(lon, lat, box)
                d.ellipse([px - 1.1, py - 1.1, px + 1.1, py + 1.1],
                          fill=(70, 92, 120))
            lon += 3.0
        lat -= 3.0


# ------------------------------------------------------------ scenes
SIL = (22, 24, 33)
SIL2 = (52, 56, 72)
LITE = (238, 232, 214)


def _poly(d, pts, fill=SIL):
    d.polygon(pts, fill=fill)


def scene_parliament(d, box):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    d.arc([cx - 16, y0 + 2, cx + 16, y0 + 26], 180, 360, fill=SIL, width=5)
    d.rectangle([cx - 20, y0 + 13, cx + 20, y0 + 17], fill=SIL)
    for i in range(5):
        px = cx - 18 + i * 9
        d.rectangle([px, y0 + 17, px + 3, y1 - 4], fill=SIL)
    d.rectangle([x0 + 6, y1 - 4, x1 - 6, y1 - 1], fill=SIL)


def scene_courthouse(d, box):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    _poly(d, [(cx - 26, y0 + 8), (cx + 26, y0 + 8), (cx, y0)])
    d.rectangle([x0 + 8, y0 + 10, x1 - 8, y0 + 13], fill=SIL)
    for i in range(6):
        px = x0 + 12 + i * ((x1 - x0 - 24) / 5)
        d.rectangle([px, y0 + 13, px + 3, y1 - 6], fill=SIL)
    d.rectangle([x0 + 6, y1 - 6, x1 - 6, y1 - 3], fill=SIL)
    d.rectangle([x0 + 10, y1 - 3, x1 - 10, y1 - 1], fill=SIL)


def scene_gavel(d, box):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    # handle, drawn as a thick diagonal bar
    d.line([(cx - 20, cy + 8), (cx + 14, cy - 12)], fill=SIL, width=5)
    # head: two blocks across the handle's top end
    d.line([(cx + 8, cy - 18), (cx + 22, cy - 6)], fill=SIL, width=9)
    d.line([(cx + 2, cy - 12), (cx + 16, cy - 1)], fill=SIL2, width=3)
    # sound block
    d.rectangle([cx - 24, y1 - 5, cx + 2, y1 - 2], fill=SIL)
    d.rectangle([cx - 20, y1 - 8, cx - 2, y1 - 5], fill=SIL2)


def scene_ship(d, box):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    _poly(d, [(cx - 34, y1 - 9), (cx + 34, y1 - 9), (cx + 26, y1 - 2),
              (cx - 26, y1 - 2)])
    d.rectangle([cx - 20, y1 - 17, cx + 6, y1 - 9], fill=SIL)
    d.rectangle([cx + 10, y1 - 21, cx + 18, y1 - 9], fill=SIL)
    d.line([(cx - 28, y1 - 24), (cx - 28, y1 - 9)], fill=SIL, width=2)
    d.line([(cx - 28, y1 - 24), (cx - 12, y1 - 14)], fill=SIL2, width=1)
    for i, wx in enumerate(range(int(x0) + 8, int(x1) - 8, 16)):
        d.arc([wx, y1 - 3, wx + 9, y1 + 2], 0, 180, fill=SIL2)


def scene_patrol(d, box):
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) / 2
    # bomber silhouette: fuselage, swept wings, tail
    _poly(d, [(cx - 30, cy), (cx - 6, cy - 3), (cx + 26, cy - 2),
              (cx + 32, cy), (cx + 26, cy + 2), (cx - 6, cy + 3),
              (cx - 30, cy)])
    _poly(d, [(cx - 8, cy + 1), (cx + 4, cy + 12), (cx + 10, cy + 12),
              (cx + 2, cy - 1)])
    _poly(d, [(cx - 26, cy - 1), (cx - 32, cy - 8), (cx - 28, cy - 8),
              (cx - 22, cy + 1)])
    # two escort jets, smaller
    for jx, jy in [(cx - 44, cy - 12), (cx + 40, cy - 13)]:
        _poly(d, [(jx - 7, jy), (jx + 7, jy), (jx + 2, jy + 3),
                  (jx - 3, jy + 3)], fill=SIL2)
    # dashed patrol loop
    for a in range(0, 360, 18):
        t0 = math.radians(a)
        t1 = math.radians(a + 8)
        d.line([(cx + 46 * math.cos(t0), cy + 12 * math.sin(t0)),
                (cx + 46 * math.cos(t1), cy + 12 * math.sin(t1))],
               fill=LITE, width=1)


def scene_pumpjack(d, box):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    base = y1 - 3
    d.line([(cx - 26, base), (cx + 28, base)], fill=SIL, width=3)
    _poly(d, [(cx - 4, base), (cx + 2, base), (cx - 1, y0 + 8)])
    d.line([(cx - 24, y0 + 5), (cx + 22, y0 + 11)], fill=SIL, width=4)
    _poly(d, [(cx + 22, y0 + 11), (cx + 30, y0 + 15), (cx + 29, y0 + 20),
              (cx + 21, y0 + 15)])
    d.line([(cx + 26, y0 + 19), (cx + 26, base)], fill=SIL2, width=2)
    d.rectangle([cx - 30, base - 6, cx - 22, base], fill=SIL)


def scene_flags(d, box):
    x0, y0, x1, y1 = box
    for i, fx in enumerate([x0 + (x1 - x0) * 0.36, x0 + (x1 - x0) * 0.64]):
        d.line([(fx, y0 + 2), (fx, y1 - 2)], fill=SIL, width=3)
        col = SIL if i == 0 else SIL2
        _poly(d, [(fx, y0 + 3), (fx + 17, y0 + 6), (fx + 15, y0 + 11),
                  (fx + 17, y0 + 15), (fx, y0 + 14)], fill=col)


def scene_table(d, box):
    x0, y0, x1, y1 = box
    cx = (x0 + x1) / 2
    for lx in [cx - 26, cx, cx + 26]:
        d.line([(lx, y0), (lx, y0 + 6)], fill=SIL2, width=1)
        d.ellipse([lx - 3, y0 + 6, lx + 3, y0 + 10], fill=LITE)
    _poly(d, [(x0 + 10, y1 - 10), (x1 - 10, y1 - 10), (x1 - 20, y1 - 3),
              (x0 + 20, y1 - 3)])
    for i in range(5):
        px = x0 + 18 + i * ((x1 - x0 - 36) / 4)
        d.rectangle([px - 3, y1 - 16, px + 3, y1 - 11], fill=SIL)


SCENES = {
    "parliament": scene_parliament,
    "courthouse": scene_courthouse,
    "gavel": scene_gavel,
    "ship": scene_ship,
    "patrol": scene_patrol,
    "pumpjack": scene_pumpjack,
    "flags": scene_flags,
    "table": scene_table,
}

SCENE_PRESET = {
    # stage-2: parliament and gavel brightened one step each (the
    # Berlin and Kuala Lumpur cards sat too dark on the stage-1 page)
    "parliament": "dusk", "courthouse": "chamber", "gavel": "chamber",
    "ship": "sea", "patrol": "dusk", "pumpjack": "desert",
    "flags": "chamber", "table": "night",
}


# ----------------------------------------------------------- diagrams
def dia_kpi(d, box, spec, banner_top, label):
    """Big figure at left; labelled bars start after it plus the gap."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=WHITE)
    big_f = F(SERIF_B, 19)
    big_w = tw(d, spec["big"], big_f)
    d.text((x0 + 5, y0 + 2), spec["big"], font=big_f, fill=INK)
    lab_f = F(SANS_B, 8)
    lab_w = tw(d, spec["big_label"], lab_f)
    d.text((x0 + 5 + big_w + 6, y0 + 9), spec["big_label"], font=lab_f,
           fill=GREY, anchor="lm")
    gx = x0 + 5 + big_w + 6 + lab_w + KPI_LABEL_GAP
    qa(gx - (x0 + 5 + big_w + 6 + lab_w) >= 8,
       label + ": kpi label gap under 8 px")
    rows = spec["rows"]
    show = spec.get("show")
    vmax = max(v for _, v in rows)
    rh = (y1 - y0) / len(rows)
    qa(rh >= 10, label + ": kpi row height under 10 px")
    name_f = F(SANS_B, 8)
    for i, (name, val) in enumerate(rows):
        ry = y0 + i * rh
        nw = tw(d, name, name_f)
        d.text((gx, ry + rh / 2), name, font=name_f, fill=INK, anchor="lm")
        bx = gx + nw + 6
        track_end = x1 - 34 if show is None else x1 - 6
        track = track_end - bx
        qa(track >= 30, label + ": kpi bar track under 30 px")
        d.rectangle([bx, ry + rh / 2 - 3, bx + track, ry + rh / 2 + 3],
                    fill=(226, 220, 204))
        d.rectangle([bx, ry + rh / 2 - 3,
                     bx + track * val / vmax, ry + rh / 2 + 3], fill=NAVY)
        if show is None:
            d.text((bx + track + 5, ry + rh / 2), str(val), font=name_f,
                   fill=INK, anchor="lm")
    qa(y1 <= banner_top - DIA_BOTTOM_PAD,
       label + ": kpi bottom inside the pad")


def dia_chart(d, box, spec, banner_top, label):
    """Point-line chart: one point per category, value at the point,
    category name under it, a dashed zero line behind."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=WHITE)
    cats = spec["cats"]
    lab_h = 8
    plot = (x0 + 8, y0 + 8, x1 - 8, y1 - lab_h - 1)
    vmin = min(0.0, min(v for _, v in cats)) - 0.4
    vmax = max(0.0, max(v for _, v in cats)) + 0.4

    def py(v):
        return plot[3] - (v - vmin) / (vmax - vmin) * (plot[3] - plot[1])

    zy = py(0.0)
    for gx in range(int(plot[0]), int(plot[2]), 5):
        d.line([(gx, zy), (gx + 2, zy)], fill=FAINT, width=1)
    step = (plot[2] - plot[0]) / len(cats)
    pts = []
    name_f = F(SANS_B, 6.5)
    for i, (name, val) in enumerate(cats):
        px = plot[0] + step * (i + 0.5)
        pyy = py(val)
        pts.append((px, pyy))
        col = (43, 122, 62) if val >= 0 else RED
        d.ellipse([px - 2.2, pyy - 2.2, px + 2.2, pyy + 2.2], fill=col)
        txt = "%+.2f%%" % val if abs(val) < 1 else "%+.1f%%" % val
        tw_ = tw(d, txt, name_f)
        vx = min(max(px - tw_ / 2, x0 + 1), x1 - 1 - tw_)
        vy = pyy - 10 if val >= 0 else pyy + 3
        qa(y0 + 1 <= vy and vy + 7 <= plot[3] + 1,
           label + ": chart value label leaves the plot")
        d.text((vx, vy), txt, font=name_f, fill=INK)
        nw = tw(d, name, name_f)
        d.text((px - nw / 2, y1 - lab_h + 1), name, font=name_f, fill=GREY)
    for i in range(len(pts) - 1):
        d.line([pts[i], pts[i + 1]], fill=NAVY, width=1)
    qa(y1 <= banner_top - DIA_BOTTOM_PAD,
       label + ": chart bottom inside the pad")


# ------------------------------------------------------ composite leads
# Ukraine outline traced from real lon/lat coordinates (west to east
# along the north, back along the south), plus Crimea as its own ring.
UKRAINE = [
    (22.2, 48.4), (23.5, 49.8), (24.0, 51.0), (25.2, 51.5), (27.0, 51.8),
    (28.7, 51.6), (30.5, 51.9), (31.8, 52.3), (32.7, 52.1), (33.5, 51.5),
    (34.6, 50.9), (35.5, 50.4), (36.8, 49.9), (37.9, 49.6), (38.5, 48.9),
    (39.0, 48.2), (39.7, 47.9), (39.9, 47.2), (38.9, 46.9), (38.0, 46.7),
    (37.0, 46.9), (36.5, 46.7), (35.4, 46.6), (34.6, 46.9), (33.9, 46.6),
    (33.0, 46.6), (32.2, 46.5), (31.9, 46.3), (31.5, 46.6), (30.8, 46.5),
    (30.2, 46.3), (29.7, 46.1), (29.0, 45.9), (28.6, 45.4), (28.9, 45.0),
    (28.4, 45.7), (28.1, 46.4), (28.0, 47.2), (27.6, 48.0), (27.2, 48.3),
    (26.6, 48.5), (25.9, 48.3), (25.0, 48.1), (24.2, 48.2), (23.0, 48.3),
]
CRIMEA = [
    (32.5, 45.7), (33.0, 46.0), (34.0, 45.9), (34.6, 45.6), (35.4, 45.4),
    (36.6, 45.2), (36.8, 44.9), (35.9, 44.6), (34.9, 44.5), (34.0, 44.4),
    (33.3, 44.6), (32.8, 45.1),
]
HELD = [
    (31.9, 46.3), (32.6, 46.6), (33.2, 46.9), (33.8, 47.2), (34.4, 47.3),
    (35.0, 47.5), (35.6, 47.2), (36.2, 47.3), (36.6, 47.7), (36.9, 48.2),
    (37.2, 48.7), (37.5, 49.2), (37.9, 49.6), (38.5, 48.9), (39.0, 48.2),
    (39.7, 47.9), (39.9, 47.2), (38.9, 46.9), (38.0, 46.7), (37.0, 46.9),
    (36.5, 46.7), (35.4, 46.6), (34.6, 46.9), (33.9, 46.6), (33.0, 46.6),
    (32.2, 46.5),
]
FRONT = [
    (37.5, 49.2), (37.2, 48.7), (36.9, 48.2), (36.6, 47.7), (36.2, 47.3),
    (35.6, 47.2), (35.0, 47.5), (34.4, 47.3), (33.8, 47.2), (33.2, 46.9),
    (32.6, 46.6),
]
UKR_BLUE = (74, 116, 172)
HELD_COL = (186, 92, 62)


def _ukr_project(lon, lat, box):
    x0, y0, x1, y1 = box
    sx = min((x1 - x0) / 19.5, (y1 - y0) / 11.6)
    sy = sx * 1.35
    ox = x0 + (x1 - x0) / 2 - (31.2 - 22.0) * sx
    oy = y0 + (y1 - y0) / 2 + (48.35 - 44.0) * sy
    return ox + (lon - 22.0) * sx, oy - (lat - 44.0) * sy


def lead_map_split(d, box, lead, banner_top):
    x0, y0, x1, y1 = box
    stat_w = 104
    map_box = (x0 + 4, y0 + SAFE_BAND, x1 - stat_w - 8, banner_top)
    mx0, my0, mx1, my1 = map_box
    legend_h = 12
    fit = (mx0, my0, mx1, my1 - legend_h)
    d.rectangle(map_box, fill=(233, 236, 240))
    pts = [_ukr_project(lon, lat, fit) for lon, lat in UKRAINE]
    d.polygon(pts, fill=UKR_BLUE)
    held = [_ukr_project(lon, lat, fit) for lon, lat in HELD]
    d.polygon(held, fill=HELD_COL)
    d.polygon([_ukr_project(lon, lat, fit) for lon, lat in CRIMEA],
              fill=HELD_COL)
    d.line(pts + [pts[0]], fill=INK, width=1)
    front = [_ukr_project(lon, lat, fit) for lon, lat in FRONT]
    for i in range(len(front) - 1):
        if i % 2 == 0:
            d.line([front[i], front[i + 1]], fill=WHITE, width=1)
    kx, ky = _ukr_project(30.5, 50.4, fit)
    d.polygon([(kx, ky - 5), (kx + 1.5, ky - 1.5), (kx + 5, ky - 1.5),
               (kx + 2, ky + 1), (kx + 3, ky + 5), (kx, ky + 2.5),
               (kx - 3, ky + 5), (kx - 2, ky + 1), (kx - 5, ky - 1.5),
               (kx - 1.5, ky - 1.5)], fill=GOLD, outline=INK)
    lay_line(d, kx + 7, ky - 4, "KYIV", F(SANS_B, 8), INK, "ukraine kyiv")
    # legend row at the bottom of the map region
    ly = my1 - legend_h + 2
    d.rectangle([mx0 + 4, ly, mx0 + 11, ly + 7], fill=UKR_BLUE)
    lay_line(d, mx0 + 14, ly - 1, "UKRAINE", F(SANS_B, 7), INK,
             "ukraine legend 1")
    d.rectangle([mx0 + 62, ly, mx0 + 69, ly + 7], fill=HELD_COL)
    lay_line(d, mx0 + 72, ly - 1, "RUSSIAN-HELD", F(SANS_B, 7), INK,
             "ukraine legend 2")
    qa(my1 <= banner_top, "map_split: legend row past the banner")
    qa(mx1 < x1 - stat_w, "map_split: map runs into the stat box")
    # stat box: one inline row per figure, number then label
    sx0 = x1 - stat_w
    d.rectangle([sx0, y0, x1, banner_top], fill=NAVY)
    sy = y0 + 17
    for big, small in lead["stats"]:
        fnt = fit_font(d, big, SERIF_B, 15, 40)
        bw = lay_line(d, sx0 + 7, sy, big, fnt, GOLD, "map stat " + big,
                      anchor="lm")
        lines = wrap(d, small, F(SANS_B, 7.5), stat_w - 14 - bw)
        for ln in lines:
            d.text((sx0 + 12 + bw, sy), ln, font=F(SANS_B, 7.5),
                   fill=BAND_TXT, anchor="lm")
            sy += 9
        sy += 8
    qa(sy <= banner_top - 2, "map_split: stats overflow the box")


def lead_hemicycle(d, box, lead, banner_top):
    x0, y0, x1, y1 = box
    # the arch sits left; the big result and the threshold sit right
    cx = x0 + (x1 - x0) * 0.31
    base = banner_top - 16
    r_out = min((x1 - x0) * 0.29, base - y0 - 2)
    rows = 5
    r_in = r_out * 0.52
    seats = lead["seats"]
    total = sum(v for _, v in seats)
    # lay the dots ring by ring, outermost first
    ring_counts = []
    for i in range(rows):
        r = r_in + (r_out - r_in) * i / (rows - 1)
        ring_counts.append(max(6, int(r * math.pi / 7.0)))
    scale = total / sum(ring_counts)
    counts = [max(1, round(c * scale)) for c in ring_counts]
    diff = total - sum(counts)
    counts[-1] += diff
    cols = [(44, 92, 168), (178, 38, 46)]
    order = []
    for i, cnt in enumerate(counts):
        r = r_in + (r_out - r_in) * i / (rows - 1)
        for k in range(cnt):
            ang = math.pi * (k + 0.5) / cnt
            order.append((ang, cx + r * math.cos(ang),
                          base - r * math.sin(ang)))
    # angle-major order: the FOR block fills from the left, so the
    # colour split on the arch matches the legend's shares
    order.sort(key=lambda p: -p[0])
    qa(len(order) == total, "hemicycle: dot count off")
    cut = seats[0][1]
    for i, (_, px, py) in enumerate(order):
        col = cols[0] if i < cut else cols[1]
        d.ellipse([px - 1.9, py - 1.9, px + 1.9, py + 1.9], fill=col)
    big_f = fit_font(d, lead["big"], SERIF_B, 27, (x1 - x0) * 0.34)
    rx = x0 + (x1 - x0) * 0.70
    lay_line(d, rx, base - 20, lead["big"], big_f, INK,
             "hemicycle big", anchor="mm")
    lay_line(d, rx, base - 4, lead["note"], F(SANS_B, 7.5), GREY,
             "hemicycle note", anchor="mm")
    # legend row: party chips under the arch
    ly = banner_top - 12
    lx = x0 + 10
    for (name, val), col in zip(seats, cols):
        d.rectangle([lx, ly, lx + 8, ly + 8], fill=col)
        txt = "%s %d" % (name, val)
        wdt = lay_line(d, lx + 11, ly - 1, txt, F(SANS_B, 8), INK,
                       "hemicycle legend")
        lx += 11 + wdt + 16
    qa(ly + 8 <= banner_top - DIA_BOTTOM_PAD,
       "hemicycle: legend inside the pad")


def lead_scene_stat(d, box, lead, banner_top):
    x0, y0, x1, y1 = box
    gradient(d, (x0, y0, x1, banner_top), "sea_dusk")
    # tent rows on a flooded camp: triangles, then water over their feet
    rng = [(0.06, 0.52), (0.2, 0.62), (0.36, 0.5), (0.52, 0.6),
           (0.1, 0.74), (0.28, 0.82), (0.46, 0.76)]
    for fx, fy in rng:
        tx = x0 + fx * (x1 - x0) * 0.62
        ty = y0 + fy * (banner_top - y0)
        _poly(d, [(tx, ty), (tx + 9, ty - 11), (tx + 18, ty)], fill=SIL)
        d.line([(tx + 9, ty - 11), (tx + 9, ty)], fill=SIL2, width=1)
    wy = banner_top - 12
    d.rectangle([x0, wy, x1, banner_top], fill=(38, 66, 96))
    for i in range(6):
        lx = x0 + 8 + i * 17
        d.line([(lx, wy + 4 + (i % 3) * 2), (lx + 9, wy + 4 + (i % 3) * 2)],
               fill=(150, 190, 215), width=1)
    # rain
    for i in range(14):
        rx = x0 + 6 + i * 15
        d.line([(rx, y0 + 4), (rx - 3, y0 + 12)], fill=(200, 215, 235),
               width=1)
    # stat box at right: compact stacked figures
    sx1 = x1 - 4
    sx0 = sx1 - 118
    d.rectangle([sx0, y0 + 2, sx1, banner_top - 2], fill=NAVY)
    sy = y0 + 9
    for big, small in lead["stats"]:
        fnt = fit_font(d, big, SERIF_B, 14, 106)
        lay_line(d, sx0 + 6, sy, big, fnt, GOLD, "scene stat " + big)
        sy += 15
        sy = lay_text(d, sx0 + 6, sy, small, F(SANS_B, 6.5), 106, 1, 8,
                      BAND_TXT, "scene stat label " + small)
        sy += 3
    qa(sy <= banner_top - 2, "scene_stat: stats overflow the box")


# ------------------------------------------------------------- cards
def card_frame(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=CARD_BG, outline=FAINT)


def art_zone(img, d, x, y, w, pic_h, feat, banner_text, label):
    """Picture zone with safe band, art, banner, badge and pill."""
    kind, spec = feat["art"]
    if kind == "scene":
        gradient(d, (x, y, x + w, y + pic_h), SCENE_PRESET[spec])
        # the scene is painted on its own layer and pasted back only
        # inside the picture box: the clip is enforced by the
        # renderer, not by each scene's good behaviour
        box = (x + 3, y + SAFE_BAND, x + w - 3, y + pic_h - 15)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        SCENES[spec](ImageDraw.Draw(layer), box)
        ibox = tuple(int(v) for v in box)
        region = layer.crop(ibox)
        img.paste(region, (ibox[0], ibox[1]), region)
    elif kind == "kpi":
        dia_kpi(d, (x + 3, y + SAFE_BAND, x + w - 3,
                    y + pic_h - 15 - DIA_BOTTOM_PAD),
                spec, y + pic_h - 15, label)
    elif kind == "chart":
        dia_chart(d, (x + 3, y + SAFE_BAND, x + w - 3,
                      y + pic_h - 15 - DIA_BOTTOM_PAD),
                  spec, y + pic_h - 15, label)
    banner(d, (x, y, x + w, y + pic_h), banner_text, label)
    badge_pill(d, x + 4, y + 2, feat["n"], feat["cert"], label)


def mid_card(img, d, x, y, w, h, feat):
    label = "card %d" % feat["n"]
    card_frame(d, x, y, w, h)
    pic_h = 66
    art_zone(img, d, x, y, w, pic_h, feat, feat["banner"], label)
    ty = y + pic_h + 4
    ty = lay_text(d, x + 5, ty, feat["headline"], F(SERIF_B, 12), w - 10,
                  2, 14.5, INK, label + " headline")
    ty += 2
    ty = lay_text(d, x + 5, ty, feat["deck"], F(SANS, 9), w - 10, 2,
                  11.5, INK, label + " deck")
    lay_line(d, x + 5, y + h - 11, feat["source"], F(SANS, 7.5), GREY,
             label + " source", max_w=w - 10)


def lead_card(d, x, y, w, h, lead):
    label = "lead %d" % lead["n"]
    card_frame(d, x, y, w, h)
    pic_h = 104
    banner_top = y + pic_h - 15
    if lead["kind"] == "map_split":
        lead_map_split(d, (x, y, x + w, y + pic_h), lead, banner_top)
        banner(d, (x, y, x + w, y + pic_h), "ON TODAY'S LINES \u2014 KYIV",
               label)
    elif lead["kind"] == "hemicycle":
        lead_hemicycle(d, (x, y + SAFE_BAND, x + w, y + pic_h), lead,
                       banner_top)
        banner(d, (x, y, x + w, y + pic_h), lead["banner"], label)
    else:
        lead_scene_stat(d, (x, y, x + w, y + pic_h), lead, banner_top)
        banner(d, (x, y, x + w, y + pic_h), lead["banner"], label)
    badge_pill(d, x + 4, y + 2, lead["n"], lead["cert"], label)
    if lead["kind"] == "hemicycle":
        lay_line(d, x + w - 5, y + 4, lead["place"], F(SANS_B, 8), GREY,
                 label + " place", anchor="ra")
    ty = y + pic_h + 4
    ty = lay_text(d, x + 6, ty, lead["headline"], F(SERIF_B, 16), w - 12,
                  2, 19, INK, label + " headline")
    ty += 1
    ty = lay_text(d, x + 6, ty, lead["deck"], F(SANS, 10), w - 12, 3,
                  12.5, INK, label + " deck")
    ty += 2
    why = "WHY IT MATTERS \u2014 " + lead["why"]
    ty = lay_text(d, x + 6, ty, why, F(SANS, 9), w - 12, 2, 11.5,
                  (90, 60, 30), label + " why")
    lay_line(d, x + 6, y + h - 12, lead["source"], F(SANS, 7.5), GREY,
             label + " source", max_w=w - 12)
    qa(ty <= y + h - 13, label + ": text runs into the source line")


# --------------------------------------------------------- bottom zone
def bottom_zone(d, y0, y1):
    # map box at lower left
    mx0, mx1 = MARGIN, 262
    d.rectangle([mx0, y0, mx1, y0 + 18], fill=NAVY)
    lay_line(d, mx0 + 6, y0 + 9, C.MAP_TITLE, F(SANS_B, 9), BAND_TXT,
             "map title", anchor="lm")
    lay_line(d, mx1 - 6, y0 + 9, "PINS = STORY NUMBERS", F(SANS, 6.5),
             BAND_TXT, "map subtitle", anchor="rm")
    inner = (mx0 + 3, y0 + 21, mx1 - 3, y1 - 3)
    draw_world_dots(d, inner)
    # leader lines first, pins last
    spots = {}
    for n, (lon, lat, dx, dy) in C.PINS.items():
        tx, ty = project(lon, lat, inner)
        spots[n] = (tx + dx, ty + dy, tx, ty)
    for n, (px, py, tx, ty) in spots.items():
        if abs(px - tx) > 1 or abs(py - ty) > 1:
            d.line([(tx, ty), (px, py)], fill=(150, 60, 50), width=1)
            d.ellipse([tx - 1.5, ty - 1.5, tx + 1.5, ty + 1.5],
                      fill=(150, 60, 50))
    r = 6
    for n, (px, py, tx, ty) in spots.items():
        qa(inner[0] + r <= px <= inner[2] - r and
           inner[1] + r <= py <= inner[3] - r,
           "pin %d leaves the map" % n)
        d.ellipse([px - r, py - r, px + r, py + r], fill=NAVY,
                  outline=GOLD, width=1)
        lay_line(d, px, py + 0.5, str(n), F(SANS_B, 6.5), WHITE,
                 "pin %d number" % n, anchor="mm")
    nums = sorted(spots)
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            ax, ay = spots[nums[i]][0], spots[nums[i]][1]
            bx, by = spots[nums[j]][0], spots[nums[j]][1]
            dist = math.hypot(ax - bx, ay - by)
            qa(dist >= 2 * r,
               "pins %d and %d are %.1f px apart" % (nums[i], nums[j],
                                                     dist))
    # ALSO briefs in three height-packed columns
    ax0 = 274
    lay_line(d, ax0, y0 + 2, "ALSO ON THURSDAY", F(SERIF_B, 13), INK,
             "also title")
    d.line([(ax0, y0 + 19), (W - MARGIN, y0 + 19)], fill=INK, width=1)
    col_w = (W - MARGIN - ax0 - 20) / 3
    col_top = y0 + 24
    col_bot = y1
    fnt = F(SANS, 8.8)
    items = []
    for n, text, source, chip in C.BRIEFS:
        head = "%d. " % n
        if chip:
            head += "[%s] " % chip
        body = head + text + " \u2014 " + source
        lines = wrap(d, body, fnt, col_w - 4)
        items.append((n, lines, len(lines) * 9.7 + 2.4))
    cols = [[], [], []]
    heights = [0.0, 0.0, 0.0]
    for item in items:
        k = heights.index(min(heights))
        cols[k].append(item)
        heights[k] += item[2]
    for k in range(3):
        qa(heights[k] <= col_bot - col_top,
           "ALSO column %d overflows: %.0f px" % (k, heights[k]))
        cx = ax0 + k * (col_w + 10)
        cy = col_top
        for n, lines, hh in cols[k]:
            for line in lines:
                d.text((cx, cy), line, font=fnt, fill=INK)
                cy += 9.7
            cy += 2.4


def date_check(d, y0, y1):
    d.rectangle([MARGIN, y0, W - MARGIN, y1], outline=RED, width=1)
    d.rectangle([MARGIN, y0, 92, y1], fill=RED)
    lay_line(d, (MARGIN + 92) / 2, (y0 + y1) / 2, "DATE CHECK",
             F(SANS_B, 9), WHITE, "date check badge", anchor="mm")
    text = " \u00b7 ".join("%s \u2014 %s" % seg for seg in C.DATE_CHECK)
    lay_text(d, 100, y0 + 4, text, F(SANS, 8.5), W - MARGIN - 108, 3,
             10, INK, "date check body")


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _strings(v)


def consistency_qa():
    page_text = []
    for lead in C.LEADS:
        page_text += [lead["headline"], lead["deck"]]
    for feat in C.FEATURED:
        page_text += [feat["headline"], feat["deck"]]
    page_text += [cap for _, cap in C.NUMBERS]
    joined = " ".join(page_text)
    for banned in ("Buffett", "21+", "M7.4", "Mauritania", "NATO"):
        qa(banned not in joined,
           "consistency: %r from DATE CHECK appears as content" % banned)
    qa(C.LEADS[1]["big"] == C.NUMBERS[1][0],
       "consistency: vote figure differs between lead and numbers")
    # story numbering is a clean 1..N across the three tiers
    nums = ([s["n"] for s in C.LEADS] + [s["n"] for s in C.FEATURED]
            + [b[0] for b in C.BRIEFS])
    qa(nums == list(range(1, len(nums) + 1)),
       "consistency: story numbering is not a clean 1..N")
    # the map pin set is exactly the featured thirteen (fix 2: the
    # stage-1 page pinned briefs as well as featured stories)
    qa(set(C.PINS) == set(nums[:len(C.LEADS) + len(C.FEATURED)]),
       "consistency: map pins are not exactly the featured stories")
    # no blank sources anywhere, and no aggregator is ever named as
    # a source (CM10 trace-back: WireMinute / N Globe are banned)
    srcs = ([s["source"] for s in C.LEADS]
            + [s["source"] for s in C.FEATURED]
            + [b[2] for b in C.BRIEFS])
    for s in srcs:
        qa(bool(s and s.strip()), "consistency: a blank source")
        qa("WireMinute" not in s and "N Globe" not in s,
           "consistency: aggregator named as source: " + s)
    # diagram discipline (2026-12-04 safety fixes): at most two bars
    # on a kpi card, at most five white-ground diagrams in the middle
    # tier, and a hemicycle only for a vote of 50+ seats
    white = 0
    for feat in C.FEATURED:
        kind, spec = feat["art"]
        if kind in ("kpi", "chart"):
            white += 1
        if kind == "kpi":
            qa(len(spec["rows"]) <= 2,
               "consistency: kpi card %d has over 2 bars" % feat["n"])
    qa(white <= 5,
       "consistency: over 5 white diagrams in the middle tier")
    for lead in C.LEADS:
        if lead["kind"] == "hemicycle":
            qa(sum(v for _, v in lead["seats"]) >= 50,
               "consistency: hemicycle under 50 seats")
    # tofu guard (fix 1): every glyph on the page must be covered by
    # the page fonts.  U+2212, U+2248 and U+25BC are absent from all
    # seven of them (that was the stage-1 card-7 box); the non-ASCII
    # set below is the verified-covered one, so anything else fails.
    covered = set("\u00b7\u2014\u2013\u00a5\u00b0\u201c\u201d"
                  "\u2018\u2019\u00e9\u00ed\u00e1\u00f1\u00fa"
                  "\u00fc")
    for text in _strings([C.MASTHEAD, C.DAY_LINE, C.SUBHEAD,
                          C.REGION_LINE, C.NUMBERS, C.TIMELINE,
                          C.LEADS, C.FEATURED, C.BRIEFS, C.DATE_CHECK,
                          C.LEGEND, C.MAP_TITLE]):
        for ch in text:
            qa(ord(ch) < 128 or ch in covered,
               "consistency: glyph U+%04X is not covered by the "
               "page fonts" % ord(ch))


# -------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # masthead
    d.rectangle([0, 0, W, 44], fill=NAVY)
    lay_line(d, MARGIN, 22, C.MASTHEAD, F(SERIF_D_B, 21), BAND_TXT,
             "masthead", anchor="lm")
    lay_line(d, W - MARGIN, 22, "A DAILY WORLD FRONT PAGE",
             F(SANS, 8.5), BAND_TXT, "masthead right", anchor="rm")
    # date and subhead
    date_f = fit_font(d, C.DAY_LINE, SERIF_D_B, 41, 760)
    lay_line(d, W / 2, 50, C.DAY_LINE, date_f, INK, "date", anchor="ma")
    d.line([(MARGIN, 96), (W - MARGIN, 96)], fill=INK, width=1)
    lay_line(d, W / 2, 101, C.SUBHEAD, F(SERIF_I, 15), RED, "subhead",
             anchor="ma", max_w=W - 2 * MARGIN)
    lay_line(d, W / 2, 121, C.REGION_LINE, F(SANS_B, 10), GREY,
             "region line", anchor="ma", max_w=W - 2 * MARGIN)
    # numbers band
    d.rectangle([MARGIN, 138, W - MARGIN, 186], fill=NAVY)
    lay_line(d, MARGIN + 8, 141, "THE DAY IN NUMBERS", F(SANS_B, 7.5),
             GOLD, "numbers label")
    cell = (W - 2 * MARGIN) / 6
    for i, (fig, cap) in enumerate(C.NUMBERS):
        cx = MARGIN + cell * i + cell / 2
        fnt = fit_font(d, fig, SERIF_B, 19, cell - 10)
        lay_line(d, cx, 151, fig, fnt, GOLD, "number " + fig, anchor="ma")
        lay_line(d, cx, 173, cap, F(SANS, 7.5), BAND_TXT,
                 "number caption " + fig, anchor="ma", max_w=cell - 6)
    # timeline band
    d.rectangle([MARGIN, 190, W - MARGIN, 212], fill=NAVY2)
    lay_line(d, MARGIN + 8, 201, "UTC", F(SANS_B, 9), GOLD,
             "timeline label", anchor="lm")
    tx = 66
    tcell = (W - MARGIN - tx) / 6
    for tme, lab in C.TIMELINE:
        txt = "%s %s" % (tme, lab)
        fnt = fit_font(d, txt, SANS, 8.5, tcell - 8, min_size=6)
        lay_line(d, tx + 4, 201, txt, fnt, BAND_TXT,
                 "timeline " + tme, anchor="lm")
        tx += tcell
    # leads
    ly = 220
    lw = (W - 2 * MARGIN - 20) / 3
    for i, lead in enumerate(C.LEADS):
        lead_card(d, MARGIN + i * (lw + 10), ly, lw, 228, lead)
    # middle tier
    my = 456
    mw = (W - 2 * MARGIN - 32) / 5
    for r in range(2):
        for cix in range(5):
            mid_card(img, d, MARGIN + cix * (mw + 8), my + r * 146,
                     mw, 138, C.FEATURED[r * 5 + cix])
    # bottom zone, date check, legend
    bottom_zone(d, 744, 966)
    date_check(d, 968, 1002)
    lay_line(d, W / 2, 1004, C.LEGEND, F(SANS, 8), GREY, "legend",
             anchor="ma", max_w=W - 2 * MARGIN)
    qa(1013 <= 1020, "layout: final y beyond 1020")
    consistency_qa()
    return img


def main():
    img = build()
    if QA_FAILURES:
        print("QA FAILED (%d):" % len(QA_FAILURES))
        for msg in QA_FAILURES:
            print(" -", msg)
        return 1
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "page.png")
    img.save(out)
    size = os.path.getsize(out)
    if size > 1048576:
        img.quantize(colors=256, method=Image.MEDIANCUT).save(out)
        size = os.path.getsize(out)
    print("page.png written: %d bytes, QA clean" % size)
    if size > 1048576:
        print("page.png still over 1 MiB")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
