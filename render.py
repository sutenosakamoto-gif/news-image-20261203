#!/usr/bin/env python3
"""Draw the 3 December 2026 world-news broadsheet (skeleton v3b +
Phase 2) and save it as page.png.

One page, 1024x1024, cream newsprint. Everything is drawn with PIL
and real OFL fonts; nothing is fetched at run time. The day's
stories live in content.py; this file only lays them out. The day
file's ART_MODE selects the build: "safe" renders the light version
first (plain scenes, the split diagram for the delimitation vote);
"phase2" renders the candidate with the composite leads (dot-seat
hemicycle, Ukraine map-split, scene-plus-stat flood lead) and the
Phase 2 silhouette scenes. A QA pass measures every text element
against its box before anything is drawn — headlines, decks (the
truncation guard), caption banners, certainty pills, WHY lines,
source lines, the timeline band, the ALSO lines with their inline
chips, the compact DATE CHECK text, the legend bar, the diagram
labels and the map pins — and stops the build if any text would
overflow or be cut.
"""

import os
from PIL import Image, ImageDraw, ImageFont

import content as day

PAGE_W, PAGE_H = 1024, 1024
EDGE = 22                      # outer margin
PAPER = (247, 241, 221)        # cream newsprint
INK = (26, 22, 18)             # near-black
FAINT = (120, 110, 92)         # muted caption ink
RULE = (60, 52, 40)            # hairline rule
RED = (178, 34, 28)            # headline red
SKY = (205, 224, 232)          # map sea
LAND = (216, 196, 154)         # map land dots
CARD_BG = (252, 249, 240)
CARD_LINE = (168, 156, 128)
DARK = (18, 24, 40)            # the dark bands (navy-black)
DARK_TXT = (208, 213, 224)     # light text on the dark bands
BANNER_BG = (22, 26, 38)       # card caption banner
BADGE_BG = (28, 68, 128)       # number badge blue
GOLD = (240, 200, 90)

# Certainty pill colours, one per level.
PILL_FILL = {"CONFIRMED": (34, 120, 60), "OFFICIAL": (28, 68, 128),
             "REPORTED": (198, 106, 18), "CLAIM": (178, 34, 28)}

# Card geometry, shared by the QA pass and the painter so the two
# can never drift apart.
SAFE_H = 22                    # badge/pill-only band at the picture top
LEAD_ART = 106                 # lead picture zone (band+picture+banner)
LEAD_H = 224                   # lead card height
MID_ART = 78                   # middle picture zone (band+picture+banner)
MID_H = 154                    # middle card height
LEAD_BANNER_H = 16
MID_BANNER_H = 14
LEAD_PIC = LEAD_ART - SAFE_H - LEAD_BANNER_H   # 68: picture proper
MID_PIC = MID_ART - SAFE_H - MID_BANNER_H      # 42: picture proper

# Diagram/banner clearance, shared by the diagram painters and QA.
# The art box's bottom edge IS the caption banner's top edge, so a
# diagram's lowest label must end DIA_BOTTOM_PAD px above its box's
# bottom or it sits on the banner.
DIA_BOTTOM_PAD = 4
# Px a kpi_bar keeps between its big_label's right edge and the bar
# column: a long label pushes the bars over, never under itself.
KPI_LABEL_GAP = 10

# Badge/pill placement inside the safe band, shared by the painter
# and QA so the two can never drift apart (card-relative coords).
BADGE_CX, BADGE_CY, BADGE_R = 14, 12, 11
PILL_TOP, PILL_H = 4, 15
PILL_RIGHT_OFF = 6

# Bottom header strings, shared by QA and the painter.
ALSO_TITLE = "ALSO ON WEDNESDAY 3 DECEMBER"
ALSO_MORE = "27 MORE (14\u201340), WITH SOURCES"

SERIF = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Italic.ttf"
SERIF_X = "/usr/share/fonts/truetype/noto/NotoSerifDisplay-Black.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

_fonts = {}


def typeface(path, px):
    key = (path, px)
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(path, px)
    return _fonts[key]


def split_lines(d, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, lines, x, y, font, fill=INK, gap=2, align="left"):
    for line in lines:
        if align == "center":
            w = d.textlength(line, font=font)
            d.text((x - w / 2, y), line, font=font, fill=fill)
        else:
            d.text((x, y), line, font=font, fill=fill)
        y += font.size + gap
    return y


def hline(d, x0, x1, y, fill=RULE, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


def pill_width(d, text, font):
    return d.textlength(text, font=font) + 11


def draw_pill(d, x_right, y, text, fill, font_px=9, h=15):
    """Coloured certainty pill, right edge at x_right."""
    f = typeface(SANS_B, font_px)
    w = pill_width(d, text, f)
    x = x_right - w
    d.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=fill)
    d.text((x + 5.5, y + (h - font_px) // 2 - 1), text, font=f,
           fill=(255, 255, 255))
    return x


def draw_numbadge(d, cx, cy, num):
    """Blue circle with the story number, centred at (cx, cy)."""
    d.ellipse([cx - 11, cy - 11, cx + 11, cy + 11], fill=BADGE_BG,
              outline=(255, 255, 255), width=2)
    f = typeface(SANS_B, 12 if num < 10 else 11)
    t = str(num)
    tw = d.textlength(t, font=f)
    d.text((cx - tw / 2, cy - 7), t, font=f, fill=(255, 255, 255))


# ------------------------------------------------------- gradients
# Background presets: vertical gradients that replace flat
# single-colour scene backgrounds, so a scene fills its frame edge
# to edge with scene-specific colour. Each preset is a list of
# (position, RGB) stops, top to bottom. Reusable across days: pick
# by setting, not by story.

GRADIENTS = {
    # sunset sky, dark violet over a lit horizon
    "dusk": [(0.0, (43, 38, 80)), (0.45, (110, 52, 66)),
             (0.75, (190, 88, 54)), (1.0, (238, 158, 84))],
    # night sky, near-black to deep blue
    "night": [(0.0, (6, 10, 28)), (0.6, (18, 28, 58)),
              (1.0, (36, 52, 88))],
    # open sea under a pale sky
    "sea": [(0.0, (168, 204, 226)), (0.55, (120, 168, 205)),
            (1.0, (64, 110, 160))],
    # sea at dusk: violet sky, glowing horizon, dark water
    "sea_dusk": [(0.0, (70, 60, 92)), (0.5, (150, 84, 74)),
                 (0.78, (216, 130, 80)), (1.0, (52, 84, 128))],
    # parliament / assembly chamber, warm wood glow
    "chamber": [(0.0, (52, 38, 30)), (0.55, (96, 68, 44)),
                (1.0, (146, 106, 64))],
    # stadium pitch under lights
    "pitch": [(0.0, (26, 74, 40)), (0.6, (48, 118, 56)),
              (1.0, (80, 156, 78))],
    # space, black to deep indigo
    "space": [(0.0, (3, 5, 14)), (0.6, (12, 16, 38)),
              (1.0, (24, 32, 64))],
    # desert daylight, hot sand tones
    "desert": [(0.0, (150, 110, 64)), (0.55, (186, 146, 92)),
               (1.0, (216, 182, 124))],
    # storm sky over flood water, grey-green
    "storm": [(0.0, (96, 108, 110)), (0.5, (128, 140, 138)),
              (1.0, (84, 104, 108))],
}


def vgrad(d, x0, y0, x1, y1, stops):
    """Fill the box with a vertical gradient through the stops."""
    h = int(round(y1 - y0))
    if h <= 0:
        return
    stops = sorted(stops)
    for i in range(h):
        t = i / max(1, h - 1)
        col = stops[-1][1]
        for j in range(len(stops) - 1):
            t0, c0 = stops[j]
            t1, c1 = stops[j + 1]
            if t0 <= t <= t1:
                f = 0.0 if t1 == t0 else (t - t0) / (t1 - t0)
                col = tuple(round(c0[k] + (c1[k] - c0[k]) * f)
                            for k in range(3))
                break
        d.line([(x0, y0 + i), (x1, y0 + i)], fill=col)


def grad_bg(d, x0, y0, x1, y1, name):
    vgrad(d, x0, y0, x1, y1, GRADIENTS[name])


def star_field(d, x0, y0, x1, y1, n=24, seed=11):
    """Deterministic star scatter for night/space backgrounds."""
    s = seed
    for _ in range(n):
        s = (s * 1103515245 + 12345) % (2 ** 31)
        px = x0 + (s % 997) / 997.0 * (x1 - x0)
        s = (s * 1103515245 + 12345) % (2 ** 31)
        py = y0 + (s % 991) / 991.0 * (y1 - y0) * 0.65
        r = 1.5 if s % 4 == 0 else 1.0
        d.ellipse([px - r, py - r, px + r, py + r],
                  fill=(235, 238, 210))


# ------------------------------------------------- silhouette parts
# Silhouette components: bold, event-identifying shapes the scene
# painters compose. Each takes absolute coordinates and a
# silhouette colour.

def sil_ship_hull(d, x0, x1, y_base, col, bow="right"):
    """A ship's hull: long deck line, raked bow, flat stern."""
    if bow == "right":
        d.polygon([(x0, y_base - 12), (x1 - 16, y_base - 12),
                   (x1, y_base - 2), (x1 - 8, y_base + 4),
                   (x0 + 8, y_base + 4)], fill=col)
    else:
        d.polygon([(x0 + 16, y_base - 12), (x1, y_base - 12),
                   (x1 - 8, y_base + 4), (x0, y_base - 2),
                   (x0 + 8, y_base + 4)], fill=col)
    d.line([(x0, y_base - 12), (x1 - 16 if bow == "right" else x1,
             y_base - 12)], fill=col, width=2)


def sil_bridge(d, x, y_base, w, h, col, win=(240, 220, 160)):
    """A ship's bridge tower with a lit window row."""
    d.rectangle([x, y_base - h, x + w, y_base], fill=col)
    d.rectangle([x + 3, y_base - h + 4, x + w - 3, y_base - h + 8],
                fill=win)


def sil_tanks(d, x0, x1, y_base, col, n=4):
    """A row of cylindrical deck tanks (tanker)."""
    w = (x1 - x0) / n
    for i in range(n):
        bx = x0 + i * w + 2
        d.rounded_rectangle([bx, y_base - 11, bx + w - 4, y_base],
                            radius=4, fill=col)


def sil_mine(d, cx, cy, r, col):
    """A naval mine: spiked circle."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    for dx, dy in [(-1.5, 0), (1.5, 0), (0, -1.5), (0, 1.5),
                   (-1.05, -1.05), (1.05, -1.05), (-1.05, 1.05),
                   (1.05, 1.05)]:
        d.line([(cx, cy), (cx + dx * r, cy + dy * r)], fill=col,
               width=2)


def sil_smoke(d, cx, cy, scale, col):
    """A rising smoke plume: overlapping discs, widening upward."""
    for i, (ox, oy, r) in enumerate([(0, 0, 6), (4, -8, 8),
                                     (-3, -16, 10), (5, -25, 12),
                                     (-2, -34, 14)]):
        d.ellipse([cx + ox * scale - r * scale, cy + oy * scale
                   - r * scale, cx + ox * scale + r * scale,
                   cy + oy * scale + r * scale], fill=col)


def sil_crane(d, x, y_base, h, col):
    """A port gantry crane: legs, boom, cable and hook block."""
    d.line([(x, y_base), (x, y_base - h)], fill=col, width=3)
    d.line([(x + 16, y_base), (x + 16, y_base - h)], fill=col,
           width=3)
    d.line([(x - 6, y_base - h), (x + 52, y_base - h)], fill=col,
           width=3)
    d.line([(x + 40, y_base - h), (x + 40, y_base - h + 12)],
           fill=col, width=2)
    d.rectangle([x + 35, y_base - h + 12, x + 45, y_base - h + 19],
                fill=col)


def sil_truck(d, bx, by, w, col, win=(210, 220, 200)):
    """A military truck: cargo box, cab, wheels (by = ground line)."""
    h = w * 0.34
    d.rectangle([bx, by - h, bx + w * 0.68, by - h * 0.28], fill=col)
    d.polygon([(bx + w * 0.68, by - h * 0.72), (bx + w * 0.86,
               by - h * 0.72), (bx + w, by - h * 0.28),
               (bx + w * 0.68, by - h * 0.28)], fill=col)
    d.rectangle([bx + w * 0.72, by - h * 0.66, bx + w * 0.84,
                 by - h * 0.44], fill=win)
    for fx in (0.18, 0.78):
        cx = bx + w * fx
        d.ellipse([cx - w * 0.09, by - w * 0.18, cx + w * 0.09,
                   by], fill=(24, 24, 24))
        d.ellipse([cx - w * 0.04, by - w * 0.13, cx + w * 0.04,
                   by - w * 0.05], fill=(120, 120, 120))


def sil_building(d, cx, y_base, w, col):
    """A parliament-style building: pediment, columns, steps."""
    top = y_base - w * 0.52
    d.polygon([(cx - w / 2, top + w * 0.14), (cx + w / 2,
               top + w * 0.14), (cx, top)], fill=col)
    d.rectangle([cx - w * 0.44, top + w * 0.17, cx + w * 0.44,
                 top + w * 0.22], fill=col)
    for i in range(5):
        fx = cx - w * 0.36 + i * (w * 0.18)
        d.rectangle([fx, top + w * 0.22, fx + w * 0.07,
                     y_base - w * 0.06], fill=col)
    d.rectangle([cx - w * 0.48, y_base - w * 0.06, cx + w * 0.48,
                 y_base], fill=col)


def sil_seated(d, cx, y_base, s, col):
    """A seated figure: head and shoulders (s = head radius)."""
    d.ellipse([cx - s, y_base - 4 * s, cx + s, y_base - 2 * s],
              fill=col)
    d.pieslice([cx - 2.1 * s, y_base - 2.6 * s, cx + 2.1 * s,
                y_base + 1.4 * s], 180, 360, fill=col)


def sil_flag(d, fx, y_top, w, h, col, pole=(210, 210, 210)):
    """A flag on a pole."""
    d.line([(fx, y_top), (fx, y_top + h + 12)], fill=pole, width=2)
    d.polygon([(fx, y_top), (fx + w, y_top + h * 0.22),
               (fx, y_top + h)], fill=col)


def sil_pumpjack(d, x, y_base, s, col):
    """An oil pumpjack (s = overall height)."""
    d.line([(x, y_base), (x + s * 0.18, y_base - s * 0.62)],
           fill=col, width=3)
    d.line([(x + s * 0.18, y_base - s * 0.62), (x + s * 0.30,
             y_base)], fill=col, width=3)
    d.line([(x - s * 0.30, y_base - s * 0.80), (x + s * 0.52,
             y_base - s * 0.98)], fill=col, width=4)
    d.rectangle([x + s * 0.44, y_base - s * 1.02, x + s * 0.58,
                 y_base - s * 0.88], fill=col)
    d.line([(x + s * 0.51, y_base - s * 0.88), (x + s * 0.51,
             y_base - s * 0.55)], fill=col, width=2)
    d.rectangle([x - s * 0.42, y_base - s * 0.30, x - s * 0.18,
                 y_base], fill=col)


def sil_barrel(d, x, y_base, w, h, col, band=(200, 170, 60)):
    """An oil barrel with two ribs."""
    d.rectangle([x, y_base - h, x + w, y_base], fill=col)
    d.line([(x, y_base - h * 0.68), (x + w, y_base - h * 0.68)],
           fill=band, width=2)
    d.line([(x, y_base - h * 0.34), (x + w, y_base - h * 0.34)],
           fill=band, width=2)


def sil_house(d, x, y_base, w, col, roof=None, lit=None):
    """A settlement house: walls, pitched roof, optional lit window."""
    h = w * 0.52
    d.rectangle([x, y_base - h, x + w, y_base], fill=col)
    d.polygon([(x - w * 0.10, y_base - h), (x + w * 1.10,
               y_base - h), (x + w * 0.5, y_base - h * 1.55)],
              fill=roof or col)
    if lit:
        d.rectangle([x + w * 0.36, y_base - h * 0.62,
                     x + w * 0.60, y_base - h * 0.30], fill=lit)


def sil_drone(d, cx, cy, s, col):
    """A quadcopter drone: body, arms, rotor discs (s = half-width)."""
    d.ellipse([cx - s * 0.42, cy - s * 0.20, cx + s * 0.42,
               cy + s * 0.20], fill=col)
    for dx, dy in [(-1, -0.55), (1, -0.55), (-1, 0.55), (1, 0.55)]:
        ex, ey = cx + dx * s, cy + dy * s
        d.line([(cx, cy), (ex, ey)], fill=col, width=2)
        d.ellipse([ex - s * 0.34, ey - s * 0.10, ex + s * 0.34,
                   ey + s * 0.10], outline=col, width=2)
    d.ellipse([cx - s * 0.13, cy - s * 0.13, cx + s * 0.13,
               cy + s * 0.13], fill=RED)


def sil_head(d, cx, cy, r, col):
    """A crowd head with shoulders."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.pieslice([cx - 1.9 * r, cy + 0.4 * r, cx + 1.9 * r,
                cy + 2.6 * r], 180, 360, fill=col)


def sil_placard(d, cx, y_top, w, h, col=(250, 250, 248)):
    """A protest placard on a stick."""
    d.line([(cx, y_top + h), (cx, y_top + h + 12)], fill=(90, 80, 66),
           width=2)
    d.rectangle([cx - w / 2, y_top, cx + w / 2, y_top + h], fill=col,
                outline=RED)


def sil_tent(d, cx, y_base, w, col, door=(24, 26, 30)):
    """A ridge tent: two slopes and a dark door (cx = centre)."""
    h = w * 0.52
    d.polygon([(cx - w / 2, y_base), (cx + w / 2, y_base),
               (cx, y_base - h)], fill=col)
    d.polygon([(cx - w * 0.16, y_base), (cx + w * 0.16, y_base),
               (cx, y_base - h * 0.55)], fill=door)


def sil_tower(d, x, y_base, w, h, col, lit=(240, 200, 90)):
    """A city tower block with a scatter of lit windows."""
    d.rectangle([x, y_base - h, x + w, y_base], fill=col)
    s = 7
    for r in range(int(h // 9)):
        for c in range(int(w // 8)):
            if (r * 3 + c * 7) % 5 == 0:
                wx = x + 3 + c * 8
                wy = y_base - h + 4 + r * 9
                d.rectangle([wx, wy, wx + 3, wy + 4], fill=lit)


# ---------------------------------------------------------------- scenes
# Each painter gets (draw, x0, y0, x1, y1) and draws a scene that
# names its story. All coordinates are local to the box.

def scene_village(d, x0, y0, x1, y1):
    """Houses under a smoke plume (unrest aftermath)."""
    d.rectangle([x0, y0, x1, y1], fill=(196, 208, 196))
    d.rectangle([x0, y1 - 12, x1, y1], fill=(140, 150, 110))
    for hx, hw in [(x0 + 14, 30), (x0 + 52, 24), (x1 - 44, 28)]:
        d.rectangle([hx, y1 - 26, hx + hw, y1 - 12], fill=(120, 96, 70))
        d.polygon([(hx - 3, y1 - 26), (hx + hw + 3, y1 - 26),
                   (hx + hw // 2, y1 - 36)], fill=(150, 70, 50))
    sx = x0 + 30
    for i, r in enumerate((7, 10, 13)):
        cy = y0 + 12 + i * 11
        d.ellipse([sx + i * 9 - r, cy - r, sx + i * 9 + r, cy + r],
                  fill=(105, 105, 110))


def scene_assembly(d, x0, y0, x1, y1):
    """Flags behind a table of seated delegates (an official
    international act): the multinational-meeting read."""
    grad_bg(d, x0, y0, x1, y1, "chamber")
    cols = [(200, 40, 40), (0, 110, 60), (30, 60, 120),
            (240, 200, 90)]
    span = x1 - x0
    for i, col in enumerate(cols):
        fx = x0 + span * (0.16 + 0.22 * i)
        sil_flag(d, fx, y0 + 3, 15, 8, col, pole=(226, 214, 188))
    # table and seated figures
    d.rectangle([x0 + 8, y1 - 11, x1 - 8, y1 - 3], fill=(58, 40, 24))
    for i in range(4):
        cx = x0 + span * (0.20 + 0.20 * i)
        sil_seated(d, cx, y1 - 8, 4.2, (30, 24, 18))
        d.rectangle([cx - 6, y1 - 10, cx + 6, y1 - 7],
                    fill=(245, 242, 232))


def scene_oilfield(d, x0, y0, x1, y1):
    """A pumpjack and barrels against a dusk sky (energy)."""
    grad_bg(d, x0, y0, x1, y1, "dusk")
    gy = y1 - 8
    d.rectangle([x0, gy, x1, y1], fill=(40, 30, 26))
    ink_o = (22, 20, 20)
    sil_pumpjack(d, x0 + 52, gy + 1, 30, ink_o)
    for i, bx in enumerate((x1 - 66, x1 - 44)):
        sil_barrel(d, bx, gy + 1, 17, 20, ink_o)
    d.rectangle([x1 - 55, gy - 9, x1 - 33, gy + 1], fill=ink_o)


def scene_city_strike(d, x0, y0, x1, y1):
    """Safe-mode lead scene for the Kyiv story: a night skyline, a
    low mall block in front, an impact flash and a smoke plume —
    the event, drawn plainly."""
    grad_bg(d, x0, y0, x1, y1, "night")
    star_field(d, x0, y0, x1, y1, n=14, seed=7)
    gy = y1 - 2
    ink_c = (14, 16, 26)
    sil_tower(d, x0 + 8, gy, 26, 34, ink_c)
    sil_tower(d, x0 + 42, gy, 20, 26, ink_c)
    sil_tower(d, x1 - 62, gy, 24, 30, ink_c)
    # the mall: a long low block with a lit shopfront band
    d.rectangle([x0 + 74, gy - 14, x1 - 78, gy], fill=ink_c)
    d.rectangle([x0 + 78, gy - 9, x1 - 82, gy - 4],
                fill=(240, 200, 90))
    # impact flash and smoke at the mall's right end
    fx, fy = x1 - 84, gy - 16
    for dx, dy in [(0, -9), (7, -6), (9, 2), (4, 8), (-5, 7),
                   (-9, 0), (-6, -7)]:
        d.line([(fx, fy), (fx + dx, fy + dy)], fill=(255, 176, 84),
               width=2)
    d.ellipse([fx - 3, fy - 3, fx + 3, fy + 3], fill=(255, 220, 150))
    sil_smoke(d, fx + 8, fy - 8, 0.5, (120, 122, 130))


def scene_flood(d, x0, y0, x1, y1):
    """Safe-mode lead scene for the Gaza story: rain over a flooded
    tent camp — tent ridges poking out of the water, streaks of
    rain, a grey storm sky."""
    grad_bg(d, x0, y0, x1, y1, "storm")
    wy = y0 + (y1 - y0) * 0.52
    d.rectangle([x0, wy, x1, y1], fill=(70, 92, 102))
    for wx in range(int(x0) + 6, int(x1) - 24, 30):
        d.line([(wx, wy + 6), (wx + 14, wy + 6)],
               fill=(190, 205, 205), width=1)
        d.line([(wx + 12, wy + 12), (wx + 24, wy + 12)],
               fill=(170, 190, 192), width=1)
    # rain streaks in the sky band
    for i in range(16):
        rx = x0 + 6 + i * ((x1 - x0 - 12) / 15)
        d.line([(rx, y0 + 3), (rx - 3, y0 + 11)], fill=(210, 220, 218),
               width=1)
    ink_t = (52, 50, 44)
    for cx, w in [(x0 + 34, 44), (x0 + 88, 36), (x1 - 96, 48),
                  (x1 - 40, 38)]:
        sil_tent(d, cx, wy + 3, w, ink_t, door=(30, 32, 34))


def scene_tent_stat(d, x0, y0, x1, y1):
    """lead_scene_stat for the Gaza story: the flooded tent camp as
    in scene_flood, plus a dark stat box carrying the story's own
    figures. The caption banner names the place instead, so the
    two never repeat each other."""
    grad_bg(d, x0, y0, x1, y1, "storm")
    wy = y0 + (y1 - y0) * 0.55
    d.rectangle([x0, wy, x1, y1], fill=(70, 92, 102))
    for wx in range(int(x0) + 6, int(x1) - 160, 30):
        d.line([(wx, wy + 6), (wx + 14, wy + 6)],
               fill=(190, 205, 205), width=1)
    for i in range(9):
        rx = x0 + 6 + i * ((x1 - x0 - 170) / 8)
        d.line([(rx, y0 + 3), (rx - 3, y0 + 11)], fill=(210, 220, 218),
               width=1)
    ink_t = (52, 50, 44)
    for cx, w in [(x0 + 32, 42), (x0 + 82, 34), (x0 + 128, 40)]:
        sil_tent(d, cx, wy + 3, w, ink_t, door=(30, 32, 34))
    # stat box, top right, clear of the tents
    bw, bh = 148, 40
    bx, by = x1 - bw - 5, y0 + 4
    d.rectangle([bx, by, bx + bw, by + bh], fill=BANNER_BG,
                outline=GOLD, width=1)
    f_big = typeface(SERIF_B, 24)
    d.text((bx + 8, by + 7), "20,000", font=f_big,
           fill=(255, 255, 255))
    f_s = typeface(SANS_B, 8)
    d.text((bx + 96, by + 6), "TENTS FLOODED", font=f_s,
           fill=(255, 255, 255))
    d.text((bx + 96, by + 16), "OR DAMAGED", font=f_s,
           fill=(255, 255, 255))
    d.text((bx + 96, by + 27), "67 SITES", font=f_s, fill=GOLD)


def scene_parliament(d, x0, y0, x1, y1):
    """A government building and a flag against the chamber glow
    (a capital's formal protest)."""
    grad_bg(d, x0, y0, x1, y1, "chamber")
    sil_building(d, (x0 + x1) / 2 - 14, y1 - 4, 62, (34, 26, 20))
    sil_flag(d, x1 - 42, y0 + 5, 17, 9, GOLD, pole=(226, 214, 188))


def scene_court(d, x0, y0, x1, y1):
    """A courthouse at night: pale stone columns under a dark sky
    (a supreme-court verdict)."""
    grad_bg(d, x0, y0, x1, y1, "night")
    star_field(d, x0, y0, x1, y1, n=10, seed=19)
    sil_building(d, (x0 + x1) / 2, y1 - 3, 66, (196, 190, 172))


def scene_court_day(d, x0, y0, x1, y1):
    """A courthouse by day: dark stone against a pale sky (a court
    clearing a defendant)."""
    grad_bg(d, x0, y0, x1, y1, "sea")
    d.rectangle([x0, y1 - 6, x1, y1], fill=(96, 110, 96))
    sil_building(d, (x0 + x1) / 2, y1 - 4, 62, (52, 54, 60))


def scene_chamber_scene(d, x0, y0, x1, y1):
    """Rows of seated members in a chamber (a parliament vote) —
    the plain-scene fallback behind the vote diagrams."""
    grad_bg(d, x0, y0, x1, y1, "chamber")
    span = x1 - x0
    for r, (ry, n) in enumerate([(y1 - 20, 7), (y1 - 9, 9)]):
        for c in range(n):
            cx = x0 + 14 + c * ((span - 28) / max(1, n - 1))
            sil_seated(d, cx, ry + 6, 3.6, (30, 24, 18))
    d.rectangle([x0 + 8, y1 - 24, x1 - 8, y1 - 21], fill=(58, 40, 24))


def scene_jets(d, x0, y0, x1, y1):
    """A bomber and two escorts on patrol over the sea: fuselage,
    swept wings and tails in silhouette, a dashed patrol arc."""
    grad_bg(d, x0, y0, x1, y1, "sea")
    sea_y = y1 - 8
    d.rectangle([x0, sea_y, x1, y1], fill=(52, 96, 142))
    ink_j = (30, 36, 46)
    # the bomber, centre left
    bx, by = x0 + 62, y0 + 18
    d.polygon([(bx - 34, by), (bx + 26, by - 3), (bx + 38, by + 2),
               (bx + 26, by + 5), (bx - 34, by + 4)], fill=ink_j)
    d.polygon([(bx - 6, by + 2), (bx - 22, by + 13), (bx - 12, by + 13),
               (bx + 4, by + 4)], fill=ink_j)
    d.polygon([(bx - 30, by), (bx - 40, by - 8), (bx - 34, by - 1)],
              fill=ink_j)
    # two escorts, upper and lower right
    for ex, ey, s in [(x1 - 52, y0 + 10, 0.55), (x1 - 34, y0 + 26, 0.45)]:
        d.polygon([(ex - 20 * s, ey), (ex + 16 * s, ey - 2 * s),
                   (ex + 22 * s, ey + 1 * s), (ex + 16 * s, ey + 3 * s),
                   (ex - 20 * s, ey + 2 * s)], fill=ink_j)
        d.polygon([(ex - 2 * s, ey + 1 * s), (ex - 12 * s, ey + 8 * s),
                   (ex - 6 * s, ey + 8 * s), (ex + 3 * s, ey + 2 * s)],
                  fill=ink_j)
    # dashed patrol arc under the formation
    import math
    for i in range(14):
        a = math.pi * (0.08 + 0.84 * i / 14)
        px = (x0 + x1) / 2 + math.cos(a) * (x1 - x0) * 0.42
        py = y1 - 4 - math.sin(a) * 10
        d.ellipse([px - 1.4, py - 1.4, px + 1.4, py + 1.4],
                  fill=(240, 240, 235))


def scene_bullion(d, x0, y0, x1, y1):
    """Gold ingots and coin stacks at dusk, a rising tick line
    (a markets day: gold up, Bitcoin down is in the deck)."""
    grad_bg(d, x0, y0, x1, y1, "dusk")
    gy = y1 - 6
    d.rectangle([x0, gy, x1, y1], fill=(40, 30, 26))
    gold_d = (176, 138, 44)
    gold_l = (226, 182, 84)
    # ingots: two rows of trapezoids
    for row, (iy, n) in enumerate([(gy - 12, 3), (gy - 22, 2)]):
        for i in range(n):
            ix = x0 + 16 + i * 34 + row * 17
            d.polygon([(ix + 4, iy), (ix + 26, iy), (ix + 30, iy + 9),
                       (ix, iy + 9)], fill=gold_l if row else gold_d)
    # coin stacks at the right
    for i, h in enumerate((3, 5, 4)):
        cx = x1 - 58 + i * 18
        for j in range(h):
            d.ellipse([cx, gy - 4 - j * 4, cx + 13, gy - 1 - j * 4],
                      fill=gold_l, outline=gold_d)
    # rising tick line across the sky
    pts = [(x0 + 10, y0 + 22), (x0 + 52, y0 + 18), (x0 + 88, y0 + 20),
           (x0 + 124, y0 + 12), (x1 - 12, y0 + 6)]
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=(255, 240, 200), width=2)
    d.polygon([(x1 - 12, y0 + 6), (x1 - 20, y0 + 6), (x1 - 13, y0 + 13)],
              fill=(255, 240, 200))


def scene_empty_seats(d, x0, y0, x1, y1):
    """A summit table with two empty chairs and two greyed flags:
    the guests who were not invited."""
    grad_bg(d, x0, y0, x1, y1, "chamber")
    span = x1 - x0
    for i, col in enumerate([(120, 118, 112), (52, 56, 66),
                              (120, 118, 112)]):
        fx = x0 + span * (0.24 + 0.24 * i)
        sil_flag(d, fx, y0 + 3, 15, 8, col, pole=(200, 196, 186))
    d.rectangle([x0 + 8, y1 - 12, x1 - 8, y1 - 4], fill=(58, 40, 24))
    # three chairs behind the table; the two ends stand empty and
    # pale (back, seat and legs, outline only), the middle is taken
    for i, cx in enumerate((x0 + span * 0.28, x0 + span * 0.52,
                            x0 + span * 0.76)):
        if i == 1:
            sil_seated(d, cx, y1 - 9, 4.2, (30, 24, 18))
        else:
            d.rectangle([cx - 7, y1 - 26, cx + 7, y1 - 17],
                        outline=(210, 204, 190), width=2)
            d.line([(cx - 8, y1 - 16), (cx + 8, y1 - 16)],
                   fill=(210, 204, 190), width=2)
            d.line([(cx - 6, y1 - 16), (cx - 6, y1 - 11)],
                   fill=(210, 204, 190), width=2)
            d.line([(cx + 6, y1 - 16), (cx + 6, y1 - 11)],
                   fill=(210, 204, 190), width=2)
    for i, cx in enumerate((x0 + span * 0.28, x0 + span * 0.52,
                            x0 + span * 0.76)):
        d.rectangle([cx - 6, y1 - 10, cx + 6, y1 - 7],
                    fill=(245, 242, 232) if i == 1 else (150, 146, 138))


SCENES = {"village": scene_village, "assembly": scene_assembly,
          "oilfield": scene_oilfield,
          "city_strike": scene_city_strike, "flood": scene_flood,
          "tent_stat": scene_tent_stat, "parliament": scene_parliament,
          "court": scene_court, "court_day": scene_court_day,
          "chamber_scene": scene_chamber_scene, "jets": scene_jets,
          "bullion": scene_bullion, "empty_seats": scene_empty_seats}


# -------------------------------------------------------------- diagrams
# Information-graphic painters, chosen per card by the content
# file's "viz" spec. Each takes (draw, x0, y0, x1, y1, spec), draws
# only inside the box, and carries the story's own figures or
# geography — never a generic pictogram.

DIA_BG = (238, 240, 235)
DIA_BLUE = (28, 68, 128)
DIA_GREY = (150, 140, 118)


def dia_split(d, x0, y0, x1, y1, spec):
    """Stacked share bar with a threshold marker (seat/vote counts)."""
    d.rectangle([x0, y0, x1, y1], fill=DIA_BG)
    total = spec["total"]
    bx0, bx1 = x0 + 6, x1 - 6
    bw = bx1 - bx0
    mx = bx0 + bw * spec["mark"] / total
    f_lab = typeface(SANS_B, 9)
    lab = spec.get("mark_text") or "%d TO GOVERN" % spec["mark"]
    tw = d.textlength(lab, font=f_lab)
    lx = min(max(mx - tw / 2, bx0), bx1 - tw)
    d.text((lx, y0 + 1), lab, font=f_lab, fill=RED)
    bar_y0 = y0 + 14
    # the note (10px) hangs 5px under the bar and must end
    # DIA_BOTTOM_PAD above the box's bottom edge (the caption
    # banner's top edge)
    bar_h = min(26, y1 - bar_y0 - 5 - 10 - DIA_BOTTOM_PAD)
    cx = bx0
    for name, val, col in spec["parts"]:
        w = bw * val / total
        d.rectangle([cx, bar_y0, cx + w, bar_y0 + bar_h], fill=col)
        t = "%s %d" % (name, val)
        for px in (11, 10, 9):
            f_seg = typeface(SANS_B, px)
            tw = d.textlength(t, font=f_seg)
            if tw <= w - 6:
                d.text((cx + (w - tw) / 2, bar_y0 + (bar_h - px) / 2),
                       t, font=f_seg, fill=(255, 255, 255))
                break
        cx += w
    d.line([(mx, bar_y0 - 3), (mx, bar_y0 + bar_h + 3)], fill=RED,
           width=2)
    note = spec.get("note")
    if note:
        f_note = typeface(SANS_B, 10)
        tw = d.textlength(note, font=f_note)
        d.text((bx0 + (bw - tw) / 2, bar_y0 + bar_h + 5), note,
               font=f_note, fill=INK)


def dia_chart(d, x0, y0, x1, y1, spec):
    """Simple bar chart with value labels and a dashed reference line."""
    d.rectangle([x0, y0, x1, y1], fill=DIA_BG)
    pts = spec["points"]
    vmax = max(v for _, v in pts) * 1.2
    # the category labels hang 2 px under the axis; the axis sits
    # high enough that they end DIA_BOTTOM_PAD above the box's
    # bottom edge (the caption banner's top edge)
    base = y1 - 12 - DIA_BOTTOM_PAD
    top = y0 + 13
    if spec.get("line"):
        ly = base - (base - top) * spec["line"] / vmax
        xx = x0 + 4
        while xx < x1 - 30:
            d.line([(xx, ly), (xx + 5, ly)], fill=RED, width=1)
            xx += 9
        f_ll = typeface(SANS_B, 8)
        t = spec["line_label"]
        # label at the line's left end: the right end sits under the
        # card's certainty pill in the v3 UI
        d.text((x0 + 4, ly - 9), t, font=f_ll, fill=RED)
    n = len(pts)
    slot = (x1 - x0 - 16) / n
    f_val = typeface(SANS_B, 12)
    f_cat = typeface(SANS_B, 9)
    for i, (cat, v) in enumerate(pts):
        cx = x0 + 8 + i * slot
        bw = min(40, slot - 14)
        bx = cx + (slot - bw) / 2
        bh = (base - top) * v / vmax
        d.rectangle([bx, base - bh, bx + bw, base], fill=DIA_BLUE)
        t = "{:,}".format(v)
        tw = d.textlength(t, font=f_val)
        if bh >= 14:
            # inside the bar's top, in white: above the bar the
            # label would run under the card's certainty pill
            d.text((bx + (bw - tw) / 2, base - bh + 1), t,
                   font=f_val, fill=(255, 255, 255))
        else:
            d.text((bx + (bw - tw) / 2, base - bh - 13), t,
                   font=f_val, fill=INK)
        tw = d.textlength(cat, font=f_cat)
        d.text((bx + (bw - tw) / 2, base + 2), cat, font=f_cat,
               fill=FAINT)
    d.line([(x0 + 4, base), (x1 - 4, base)], fill=RULE, width=1)


def kpi_big_px(box_h):
    """Big-figure size for a kpi_bar in a box of this height: the
    full 28 px only where the box is tall enough that the label
    under the figure still clears the caption banner."""
    return 28 if box_h >= 56 else 22


def kpi_gx(big_w, bl_w):
    """Left edge of a kpi_bar's bar column, relative to the box:
    right of the big figure AND right of its label, keeping
    KPI_LABEL_GAP beside the label — a long label pushes the bars
    over instead of being crushed under them."""
    return max(16 + big_w + 14, 9 + bl_w + KPI_LABEL_GAP)


def dia_kpi(d, x0, y0, x1, y1, spec):
    """One big figure plus labelled comparison bars."""
    d.rectangle([x0, y0, x1, y1], fill=DIA_BG)
    big_px = kpi_big_px(y1 - y0)
    f_big = typeface(SERIF_B, big_px)
    d.text((x0 + 8, y0 + 2), spec["big"], font=f_big, fill=INK)
    big_w = d.textlength(spec["big"], font=f_big)
    f_bl = typeface(SANS_B, 9)
    d.text((x0 + 9, y0 + 2 + big_px + 2), spec["big_label"],
           font=f_bl, fill=RED)
    bl_w = d.textlength(spec["big_label"], font=f_bl)
    gx = x0 + kpi_gx(big_w, bl_w)
    vmax = max(v for _, v, _ in spec["bars"])
    f_lab = typeface(SANS_B, 8)
    rows = len(spec["bars"])
    # the picture box starts below the card's safe band, so the
    # rows can use the full height of the box — minus the bottom
    # pad the rows keep above the caption banner's top edge
    pad_top = 2
    rh = ((y1 - DIA_BOTTOM_PAD) - y0 - pad_top - 2) / rows
    for i, (lab, v, disp) in enumerate(spec["bars"]):
        ry = y0 + pad_top + i * rh
        d.text((gx, ry), "%s %s" % (lab, disp), font=f_lab, fill=INK)
        bw = (x1 - gx - 6) * v / vmax
        d.rectangle([gx, ry + rh - 5, gx + bw, ry + rh - 1],
                    fill=DIA_BLUE if i == 0 else DIA_GREY)


# Local shapes for minimaps, hand-drawn from general geographic
# knowledge the same way CONTINENTS is: (lon, lat) polygons.
TAIWAN_MAINLAND = [(114, 29), (128, 29), (128, 27.2), (125, 26.2),
                   (123, 25.2), (121.8, 24.3), (120.5, 23.6),
                   (119, 23.0), (117.5, 22.4), (115.5, 21.9),
                   (114, 22.3)]
TAIWAN_ISLAND = [(121.95, 25.25), (122.0, 24.6), (121.8, 23.8),
                 (121.3, 23.0), (120.95, 22.65), (120.75, 22.95),
                 (120.85, 23.6), (121.05, 24.3), (121.45, 24.9)]
JAPAN_HOKKAIDO = [(140.4, 42.6), (141.9, 42.4), (143.2, 42.0),
                  (144.4, 43.3), (145.8, 44.0), (144.0, 44.2),
                  (141.8, 45.4), (140.4, 44.0), (139.9, 43.3)]
JAPAN_MAIN = [(129.0, 32.6), (130.9, 31.4), (131.9, 32.8),
              (133.0, 33.4), (134.2, 33.4), (135.8, 34.6),
              (137.0, 34.6), (138.9, 35.0), (140.4, 35.7),
              (141.0, 36.8), (141.5, 38.3), (141.9, 39.9),
              (141.4, 41.3), (140.9, 40.9), (140.4, 39.9),
              (139.8, 38.3), (139.0, 37.8), (137.9, 37.3),
              (136.9, 37.3), (135.8, 35.5), (135.0, 34.6),
              (133.3, 34.4), (132.1, 34.2), (131.0, 34.0),
              (130.0, 33.9), (129.8, 33.0)]
LOCAL_SHAPES = {"taiwan": [TAIWAN_MAINLAND, TAIWAN_ISLAND],
                "japan": [JAPAN_HOKKAIDO, JAPAN_MAIN]}

MINIMAP_LABELS = {"taiwan": [("TAIPEI", "pin"), ("TAIWAN", None),
                             ("CHINA", "land"), ("TAIWAN STRAIT", None)],
                  "japan": [("MINAMITORISHIMA", "pin"),
                            ("JAPAN", "land"), ("PACIFIC", None)]}


def dia_minimap(d, x0, y0, x1, y1, spec):
    """Dotted crop of one region at true aspect, pin plus side labels."""
    import math
    d.rectangle([x0, y0, x1, y1], fill=DIA_BG)
    lon0, lon1, lat0, lat1 = spec["window"]
    shapes = LOCAL_SHAPES[spec["shape"]]
    coslat = math.cos(math.radians((lat0 + lat1) / 2))
    span_x = (lon1 - lon0) * coslat
    span_y = lat1 - lat0
    avail_w = (x1 - x0) * 0.42
    avail_h = y1 - y0 - 4
    scale = min(avail_w / span_x, avail_h / span_y)
    mw, mh = span_x * scale, span_y * scale
    box = (x0 + 3, y0 + 2, x0 + 3 + mw, y0 + 2 + mh)
    d.rectangle([box[0], box[1], box[2], box[3]], fill=SKY,
                outline=CARD_LINE)
    step = 2.2
    lon = lon0
    while lon <= lon1:
        lat = lat0
        while lat <= lat1:
            if any(inside_poly(lon, lat, p) for p in shapes):
                px, py = geo_to_xy(lon, lat, box, lon0, lon1, lat0, lat1)
                d.ellipse([px - 1.3, py - 1.3, px + 1.3, py + 1.3],
                          fill=LAND)
            lat += (lat1 - lat0) / (box[3] - box[1]) * step
        lon += (lon1 - lon0) / (box[2] - box[0]) * step
    px, py = geo_to_xy(spec["pin"][0], spec["pin"][1], box,
                       lon0, lon1, lat0, lat1)
    # the pin is pushed off its spot with a leader line, so it does
    # not hide the landmass it names
    qx, qy = px + 10, py - 7
    d.line([(px, py), (qx, qy)], fill=RED, width=1)
    d.ellipse([qx - 4, qy - 4, qx + 4, qy + 4], fill=RED,
              outline=(255, 255, 255), width=1)
    # side labels with swatches
    lx = box[2] + 8
    ly = y0 + 2
    for text, mark in MINIMAP_LABELS[spec["shape"]]:
        if mark == "pin":
            d.ellipse([lx, ly + 1, lx + 7, ly + 8], fill=RED)
        elif mark == "land":
            d.rectangle([lx, ly + 1, lx + 7, ly + 8], fill=LAND,
                        outline=CARD_LINE)
        f = typeface(SANS_B, 10 if mark == "pin" else 9)
        d.text((lx + 11, ly), text, font=f, fill=INK)
        ly += 10


def hemicycle_legend(spec):
    """The hemicycle's one-line legend, built from the spec so the
    painter and the QA pass format it identically."""
    parts = " \u00b7 ".join("%s %d" % (n, v)
                            for n, v, _c in spec["parts"])
    return "%s \u2014 %d %s" % (parts, spec["mark"],
                              spec.get("mark_label", "TO GOVERN"))


def dia_hemicycle(d, x0, y0, x1, y1, spec):
    """lead_hemicycle: a dot-seat hemicycle over a chamber gradient
    — every seat an individual dot in its party's colour, on
    elliptical arcs so the chart fills the wide, short lead panel;
    the winning side's total big in the hollow centre with its
    label under it, clear of every dot. Each row's seat count
    follows its arc length, and the colours run in the spec's
    order, so the dots correspond to the breakdown the legend
    prints — the shape the top field's seat charts use."""
    grad_bg(d, x0, y0, x1, y1, "chamber")
    total = spec["total"]
    cx = (x0 + x1) / 2
    base_y = y1 - 13
    import math
    # elliptical arcs, inner to outer; for similar ellipses the
    # arc length is proportional to the semi-axis, so the rows'
    # seat counts are too — one dot per seat
    ry_in, ry_out, rows_n = 30.0, 51.0, 6
    rys = [ry_in + (ry_out - ry_in) * i / (rows_n - 1)
           for i in range(rows_n)]
    aspect = 2.96
    counts = []
    left = total
    wsum = sum(rys)
    for i, ry in enumerate(rys):
        if i == rows_n - 1:
            counts.append(left)
        else:
            n = round(total * ry / wsum)
            counts.append(n)
            left -= n
    # party colour per seat rank, in the spec's order
    bounds = []
    acc = 0
    for _name, val, col in spec["parts"]:
        acc += val
        bounds.append((acc, col))

    def colour(idx):
        for acc, c in bounds:
            if idx < acc:
                return c
        return bounds[-1][1]

    seats = []
    for ry, n in zip(rys, counts):
        rx = ry * aspect
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            seats.append((cx + rx * math.cos(a),
                          base_y - ry * math.sin(a), (i + 0.5) / n))
    # colours assigned by angular rank, not row by row: walk the
    # seats from the arch's left end to its right and hand out
    # each party's seats in turn, so every row carries every
    # party in proportion — the wedge layout of a real seat
    # chart, with the party totals still exact. (frac runs from
    # the arch's right end, so the walk sorts it descending.)
    colours = [None] * len(seats)
    for rank, k in enumerate(sorted(range(len(seats)),
                                    key=lambda k: -seats[k][2])):
        colours[k] = colour(rank)
    for (sx, sy, _f), col in zip(seats, colours):
        d.ellipse([sx - 1.95, sy - 1.95, sx + 1.95, sy + 1.95],
                  fill=col)
    # the winning total in the hollow centre, its label under it;
    # both sit inside the innermost arc's hollow, whose half-width
    # at their height is far wider than either line
    f_big = typeface(SERIF_B, 20)
    t = spec["big"]
    tw = d.textlength(t, font=f_big)
    d.text((cx - tw / 2, base_y - 28), t, font=f_big,
           fill=(255, 255, 255))
    f_bl = typeface(SANS_B, 8)
    t = spec["big_label"]
    tw = d.textlength(t, font=f_bl)
    d.text((cx - tw / 2, base_y - 8), t, font=f_bl, fill=GOLD)
    # legend along the foot: party squares plus the seat counts
    f_leg = typeface(SANS_B, 8)
    leg = hemicycle_legend(spec)
    tw = d.textlength(leg, font=f_leg)
    lx = cx - (tw + len(spec["parts"]) * 11) / 2
    for name, _val, col in spec["parts"]:
        d.rectangle([lx, y1 - 9, lx + 7, y1 - 2], fill=col)
        lx += 11
    d.text((lx, y1 - 9), leg, font=f_leg, fill=(245, 240, 228))


# Ukraine's outline, simplified from the real border as a
# lon/lat polyline (the same hand-traced approach as CONTINENTS,
# at border-feature resolution): the Polesia bulge along the
# northern border, the salient to the easternmost point near
# 40.2E, the Azov and Black Sea coasts, Crimea hanging below the
# south coast on the Perekop isthmus, the Budjak tail and the
# Danube in the south-west. _UA_LAT0 is the NORTH edge.
_UA_LON0, _UA_LON1 = 22.0, 40.3
_UA_LAT0, _UA_LAT1 = 52.4, 44.1


def _ua(lon, lat):
    return ((lon - _UA_LON0) / (_UA_LON1 - _UA_LON0),
            (_UA_LAT0 - lat) / (_UA_LAT0 - _UA_LAT1))


_UA_BORDER_LL = [
    # northern border, west to east
    (22.6, 51.55), (23.6, 52.05), (25.2, 52.2), (27.0, 52.25),
    (28.8, 52.15), (30.2, 52.3), (31.2, 51.95), (32.2, 52.25),
    (33.4, 52.0), (34.6, 51.55), (35.6, 50.95),
    # eastern border, north to south
    (37.3, 50.8), (38.8, 50.35), (40.15, 49.55),
    (39.7, 48.7), (39.0, 47.9), (38.2, 47.15),
    # Azov and Black Sea coasts, east to west
    (37.5, 46.85), (36.2, 46.6), (34.9, 46.3), (33.8, 46.1),
    # Crimea: out along its north-east coast and back up the
    # west side of the isthmus
    (34.6, 45.5), (36.0, 45.35), (36.65, 45.2), (35.6, 44.85),
    (34.8, 44.42), (34.0, 44.45), (33.5, 44.6), (32.75, 45.15),
    (32.9, 45.75), (33.55, 46.05),
    # mainland coast westward, the Dnipro delta and Odesa
    (32.6, 46.3), (31.9, 46.55), (31.3, 46.25), (30.75, 46.5),
    (30.0, 46.2), (29.6, 45.75), (28.75, 45.5),
    # western border, south to north (Moldova, then the
    # Carpathians to the Polish border)
    (28.95, 46.2), (28.4, 46.9), (29.2, 47.35), (28.55, 47.95),
    (28.95, 48.35), (28.0, 48.25), (27.0, 48.3), (26.1, 48.55),
    (25.0, 48.9), (23.9, 49.35), (23.0, 49.9), (22.75, 50.6),
]
UKRAINE_OUTLINE = [_ua(lon, lat) for lon, lat in _UA_BORDER_LL]

# Crimea alone, for shading with the held territory: it has been
# held since 2014, so a map of today's lines that left it in
# Ukraine's colour would misstate the ground.
_UA_CRIMEA_LL = [(33.8, 46.1), (34.6, 45.5), (36.0, 45.35),
                 (36.65, 45.2), (35.6, 44.85), (34.8, 44.42),
                 (34.0, 44.45), (33.5, 44.6), (32.75, 45.15),
                 (32.9, 45.75), (33.55, 46.05)]
UKRAINE_CRIMEA = [_ua(lon, lat) for lon, lat in _UA_CRIMEA_LL]

# The front line: from the northern border near Vovchansk down
# through Kupiansk, Lyman and Pokrovsk, then west along the
# Dnipro to the sea at Kherson.
_UA_FRONT_LL = [(37.9, 50.6), (37.65, 49.75), (37.85, 49.0),
                (37.35, 48.45), (37.2, 48.1), (36.7, 47.75),
                (35.7, 47.35), (34.6, 46.95), (33.4, 46.75),
                (32.6, 46.6)]
UKRAINE_FRONT = [_ua(lon, lat) for lon, lat in _UA_FRONT_LL]

# The held east: the front line, the coast east of the Dnipro
# mouth, and the eastern border back up to the front's head.
_UA_EAST_LL = _UA_FRONT_LL + [
    (33.3, 46.25), (34.9, 46.3), (36.2, 46.6), (37.5, 46.85),
    (38.2, 47.15), (39.0, 47.9), (39.7, 48.7), (40.15, 49.55),
    (38.8, 50.35)]
UKRAINE_EAST = [_ua(lon, lat) for lon, lat in _UA_EAST_LL]

# Kyiv, the capital the day's lead story is about.
_UA_KYIV = _ua(30.52, 50.45)


def dia_mapsplit(d, x0, y0, x1, y1, spec):
    """lead_map_split: Ukraine at its true proportions plus a
    stat box. The outline is fitted into the map region at the
    country's real aspect ratio — never stretched to fill — with
    the held east and Crimea shaded, the front line dashed white
    down the seam, and Kyiv starred. The box carries the story's
    own confirmed figures from the day file."""
    grad_bg(d, x0, y0, x1, y1, "night")
    mw = (x1 - x0) * 0.44
    mx1 = x0 + mw
    import math
    aspect = ((_UA_LON1 - _UA_LON0)
              * math.cos(math.radians(48.25))) / (_UA_LAT0 - _UA_LAT1)
    # the legend row (8px text + DIA_BOTTOM_PAD) is reserved at
    # the bottom of the map region, so the outline is fitted into
    # the height above it
    leg_h = 8 + DIA_BOTTOM_PAD
    aw, ah = mw - 12, (y1 - y0) - 4 - leg_h
    map_w = min(aw, ah * aspect)
    map_h = map_w / aspect
    # right-aligned in its region, so the map sits against the
    # stat box instead of floating in gradient
    ox = x0 + 6 + (aw - map_w)
    oy = y0 + 2 + (ah - map_h) / 2

    def pt(p):
        return (ox + p[0] * map_w, oy + p[1] * map_h)

    d.polygon([pt(p) for p in UKRAINE_OUTLINE], fill=(62, 90, 128),
              outline=(96, 118, 152))
    # the held east and Crimea, in the confrontation colour
    d.polygon([pt(p) for p in UKRAINE_EAST], fill=(158, 76, 58))
    d.polygon([pt(p) for p in UKRAINE_CRIMEA], fill=(158, 76, 58))
    # the front line itself, dashed white over the seam
    front = [pt(p) for p in UKRAINE_FRONT]
    for i in range(len(front) - 1):
        ax, ay = front[i]
        bx, by = front[i + 1]
        steps = 2
        for s_i in range(steps):
            if s_i % 2 == 0:
                d.line([(ax + (bx - ax) * s_i / steps,
                         ay + (by - ay) * s_i / steps),
                        (ax + (bx - ax) * (s_i + 1) / steps,
                         ay + (by - ay) * (s_i + 1) / steps)],
                       fill=(255, 255, 255), width=2)
    # Kyiv: a gold star in the north-centre
    kx, ky = pt(_UA_KYIV)
    for dx, dy in [(0, -5), (4, 4), (-4, 4), (5, -1), (-5, -1)]:
        d.line([(kx, ky), (kx + dx, ky + dy)], fill=GOLD, width=2)
    d.ellipse([kx - 1.6, ky - 1.6, kx + 1.6, ky + 1.6], fill=GOLD)
    f_lab = typeface(SANS_B, 8)
    d.text((kx + 7, ky - 4), "KYIV", font=f_lab, fill=(255, 255, 255))
    # legend row: two entries in the reserved row under the
    # outline — the country name is carried once, here
    ly = y1 - DIA_BOTTOM_PAD - 8
    d.rectangle([x0 + 10, ly, x0 + 18, ly + 8],
                fill=(62, 90, 128))
    d.text((x0 + 22, ly - 1), "UKRAINE", font=f_lab,
           fill=(255, 255, 255))
    lx = x0 + 22 + d.textlength("UKRAINE", font=f_lab) + 6
    d.rectangle([lx, ly, lx + 8, ly + 8], fill=(158, 76, 58))
    d.text((lx + 12, ly - 1), "RUSSIAN-HELD", font=f_lab,
           fill=(255, 255, 255))
    # stat box: the story's figures, no invented number
    bx = mx1 + 6
    d.rectangle([bx, y0 + 3, x1 - 4, y1 - 3], fill=BANNER_BG,
                outline=GOLD, width=1)
    f_big = typeface(SERIF_B, 14)
    ly = y0 + 13
    for line in split_lines(d, spec["box_big"], f_big,
                            (x1 - 4) - bx - 14):
        d.text((bx + 7, ly), line, font=f_big, fill=(255, 255, 255))
        ly += 16
    d.line([(bx + 7, ly + 1), (x1 - 11, ly + 1)], fill=GOLD, width=1)
    f_s = typeface(SANS, 8)
    for line in split_lines(d, spec["box_small"], f_s,
                            (x1 - 4) - bx - 14):
        ly += 10
        d.text((bx + 7, ly), line, font=f_s, fill=DARK_TXT)


DIAGRAMS = {"split": dia_split, "chart": dia_chart, "kpi_bar": dia_kpi,
            "minimap": dia_minimap, "hemicycle": dia_hemicycle,
            "map_split": dia_mapsplit}


def effective_viz(item):
    """The diagram this build draws for a card: in safe mode the
    item's "viz_safe" when it carries that key (None = plain
    scene); an item without the key draws its "viz" in both
    modes."""
    if day.ART_MODE == "safe" and "viz_safe" in item:
        return item["viz_safe"]
    return item.get("viz")


def effective_art(item):
    """The scene this build draws when no diagram applies."""
    if day.ART_MODE == "safe" and item.get("art_safe"):
        return item["art_safe"]
    return item["art"]


def paint_art(d, item, box):
    """A card's picture: a diagram when the build's viz spec gives
    one, otherwise the drawn scene."""
    viz = effective_viz(item)
    if viz:
        DIAGRAMS[viz["kind"]](d, box[0], box[1], box[2], box[3], viz)
    else:
        SCENES[effective_art(item)](d, box[0], box[1], box[2], box[3])


# ------------------------------------------------------------------- map
# Rough continent outlines as (lon, lat) polygons, from general
# geographic knowledge. Dots are drawn on a grid where they fall
# inside one of these shapes.

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 80),
     (-75, 73), (-60, 60), (-55, 47), (-70, 42), (-75, 35), (-80, 26),
     (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-110, 23), (-120, 34),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
     (-74, -54), (-73, -40), (-70, -20), (-80, -5)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 59), (28, 60), (30, 62), (32, 70), (40, 68),
     (44, 66), (40, 60), (35, 55), (30, 46), (28, 44), (23, 40), (19, 42),
     (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37)],
    [(-17, 15), (-10, 5), (-8, -5), (9, -1), (12, -5), (13, -12),
     (14, -17), (12, -18), (16, -28), (20, -35), (28, -33), (33, -26),
     (36, -18), (40, -11), (41, -2), (46, 2), (51, 11), (43, 12),
     (38, 18), (33, 27), (30, 31), (22, 33), (11, 34), (10, 37), (0, 36),
     (-6, 35), (-10, 31), (-15, 27), (-17, 21)],
    [(32, 36), (36, 36), (43, 41), (48, 42), (52, 44), (55, 47), (60, 45),
     (66, 45), (70, 50), (75, 55), (80, 60), (85, 68), (90, 72), (100, 76),
     (110, 76), (120, 73), (130, 72), (140, 72), (155, 70), (160, 66),
     (170, 66), (178, 65), (170, 60), (162, 56), (158, 52), (150, 59),
     (142, 55), (140, 45), (135, 43), (130, 35), (127, 35), (122, 30),
     (120, 25), (115, 22), (110, 20), (108, 12), (105, 9), (100, 8),
     (98, 10), (95, 15), (92, 21), (90, 22), (86, 20), (82, 17), (80, 13),
     (77, 8), (75, 12), (72, 20), (68, 23), (66, 25), (62, 25), (58, 26),
     (56, 27), (52, 29), (50, 30), (48, 30), (44, 29), (42, 30), (39, 32),
     (36, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (129, -32),
     (132, -32), (136, -35), (140, -38), (145, -38), (150, -37),
     (153, -32), (153, -27), (150, -23), (146, -19), (142, -11),
     (136, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (117, -20)],
]


def inside_poly(lon, lat, poly):
    """Ray-casting point-in-polygon test."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if (yi > lat) != (yj > lat):
            xin = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xin:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(inside_poly(lon, lat, p) for p in CONTINENTS)


def paint_dots(d, box, lon0, lon1, lat0, lat1, step=7):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    lon = lon0
    while lon <= lon1:
        lat = lat0
        while lat <= lat1:
            if on_land(lon, lat):
                px = x0 + (lon - lon0) / (lon1 - lon0) * w
                py = y1 - (lat - lat0) / (lat1 - lat0) * h
                d.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6],
                          fill=LAND)
            lat += (lat1 - lat0) / h * step
        lon += (lon1 - lon0) / w * step


def geo_to_xy(lon, lat, box, lon0, lon1, lat0, lat1):
    x0, y0, x1, y1 = box
    px = x0 + (lon - lon0) / (lon1 - lon0) * (x1 - x0)
    py = y1 - (lat - lat0) / (lat1 - lat0) * (y1 - y0)
    return px, py


def paint_pin(d, x, y, num, r=8):
    d.ellipse([x - r, y - r, x + r, y + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = typeface(SANS_B, 10 if num < 10 else 9)
    t = str(num)
    tw = d.textlength(t, font=f)
    d.text((x - tw / 2, y - 6), t, font=f, fill=(255, 255, 255))


# Pins that would collide on the small main map get a push off
# their true spot, with a leader line back to it. There is NO
# Europe inset in this boxed map: one map, all 13 pins visible;
# the Europe cluster (1, 4, 10) and the Middle East / Asia cluster
# (3, 11, 2, 9, 13, 8) are spread over the open sea. Pushes for
# 3 Dec: Berlin west and Kyiv east to part the two capitals,
# Belgrade south-west, Gaza west over the sea, Damascus east,
# Delhi east, Seoul north-east, the two US pins apart.
PIN_PUSH = {1: (6, -2), 2: (8, 4), 3: (-24, 16), 4: (-16, 0),
            5: (0, 0), 6: (0, 0), 7: (-14, -6), 8: (0, 0),
            9: (0, 0), 10: (-10, 10), 11: (16, -6), 12: (12, 8),
            13: (10, -8)}

# Bottom-section geometry, shared by QA and the painter.
MAP_BOX_W = 245
BOTTOM_H = 174
ALSO_PITCH = 12
MAP_KEY = ["1 Kyiv \u00b7 2 New Delhi \u00b7 3 Gaza \u00b7 4 Berlin",
           "5 Jayapura \u00b7 6 Kuala Lumpur \u00b7 7 New York",
           "8 Minamitorishima \u00b7 9 E. China Sea \u00b7 10 Belgrade",
           "11 Damascus \u00b7 12 Washington \u00b7 13 Seoul"]

# Painted map size inside the box (the painter's map_area), shared
# by the painter and QA. Pins are the LAST thing drawn in the map
# box, so nothing covers them: MAP_COVERS stays empty, and the QA
# pin audit fails the build if that ever stops being true.
MAP_W = MAP_BOX_W - 8
MAP_H = 125
PIN_R = 8
MAP_COVERS = []


def pin_layout():
    """Final pin centres, map-area-relative, for all 13 stories."""
    box = (0, 0, MAP_W, MAP_H)
    pos = {}
    for item in day.FEATURED:
        px, py = geo_to_xy(item["geo"][0], item["geo"][1], box,
                           -170, 190, -55, 75)
        dx, dy = PIN_PUSH.get(item["no"], (0, 0))
        cx = min(max(px + dx, PIN_R), MAP_W - PIN_R)
        cy = min(max(py + dy, PIN_R), MAP_H - PIN_R)
        pos[item["no"]] = (cx, cy)
    return pos


def pin_problems(pos, covers):
    """Visibility audit for map pins: every pin fully inside the
    map, no pin covered by anything painted after it, and no two
    pins closer than a diameter plus a gap."""
    out = []
    for no, (cx, cy) in sorted(pos.items()):
        if cx - PIN_R < 0 or cx + PIN_R > MAP_W \
                or cy - PIN_R < 0 or cy + PIN_R > MAP_H:
            out.append("pin %d outside the map" % no)
        for (rx0, ry0, rx1, ry1) in covers:
            if cx + PIN_R > rx0 and cx - PIN_R < rx1 \
                    and cy + PIN_R > ry0 and cy - PIN_R < ry1:
                out.append("pin %d covered by a later element" % no)
    nos = sorted(pos)
    for i, a in enumerate(nos):
        for b in nos[i + 1:]:
            ax, ay = pos[a]
            bx, by = pos[b]
            if (ax - bx) ** 2 + (ay - by) ** 2 < (2 * PIN_R + 1) ** 2:
                out.append("pins %d and %d overlap" % (a, b))
    return out


# --------------------------------------------------------------------- QA

def qa_check():
    """Fail the build if any text would overflow or be cut.

    Every element is measured with the same geometry the painter
    uses: headlines, decks (the truncation guard), caption banners,
    certainty pills, WHY lines, source lines, the timeline band,
    the ALSO lines with their inline chips, the compact DATE CHECK
    text, the legend bar and the diagram labels — including the
    diagram-internal clearances: a kpi_bar's big_label against its
    bar column, and every diagram's lowest label against the
    caption banner at the box's bottom edge. Diagram checks run
    against the viz spec this build will actually draw
    (effective_viz), so the safe and phase-2 builds are each
    audited on their own content.
    """
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    problems = []
    x0, x1 = EDGE, PAGE_W - EDGE
    W = x1 - x0
    lead_w = (W - 16) / 3
    mid_w = (W - 4 * 8) / 5
    f_head_l = typeface(SERIF_B, 18)
    f_head_m = typeface(SERIF_B, 14)
    f_deck_l = typeface(SANS, 11)
    f_deck_m = typeface(SANS, 10)

    def card_checks(item, bw, art_h, card_h, f_head, f_deck, lead):
        # safe band: the badge and the pill must sit inside the band
        # at the top of the picture zone, clear of each other; the
        # picture itself starts at the band's bottom edge by
        # construction (paint_card hands paint_art a box whose top
        # is 1 + SAFE_H), so art can never enter the band
        if BADGE_CY - BADGE_R < 1 or BADGE_CY + BADGE_R > 1 + SAFE_H:
            problems.append("card %d badge outside safe band"
                            % item["no"])
        if PILL_TOP < 1 or PILL_TOP + PILL_H > 1 + SAFE_H:
            problems.append("card %d pill outside safe band"
                            % item["no"])
        pw = pill_width(probe, item["level"], typeface(SANS_B, 9))
        if bw - PILL_RIGHT_OFF - pw < BADGE_CX + BADGE_R + 4:
            problems.append("card %d badge/pill collide"
                            % item["no"])
        n_h = len(split_lines(probe, item["head"], f_head, bw - 14))
        max_h = 3 if lead else 2
        if n_h > max_h:
            problems.append("card %d headline wraps to %d lines"
                            % (item["no"], n_h))
        # truncation guard: the painter clamps the deck to the room
        # above the WHY/footer zone, so a deck wrapping past that
        # room would be cut mid-sentence. Recompute the room here.
        start = 1 + art_h + 5 + f_head.size * n_h \
            + (2 if lead else 1)
        limit = card_h - (34 if lead else 15)
        dl = split_lines(probe, item["deck"], f_deck, bw - 14)
        # the painter draws deck lines at this exact pitch
        pitch = 13 if lead else 12
        allowed = (limit - start) // pitch
        if len(dl) > allowed:
            problems.append("card %d deck truncated: %d lines, room "
                            "for %d" % (item["no"], len(dl), allowed))
        f_ban = typeface(SANS_B, 11 if lead else 10)
        if probe.textlength(item["banner"], font=f_ban) > bw - 16:
            problems.append("card %d banner too wide: %s"
                            % (item["no"], item["banner"]))
        f_pill = typeface(SANS_B, 9)
        if pill_width(probe, item["level"], f_pill) > bw - 14:
            problems.append("card %d pill too wide" % item["no"])
        if item.get("src"):
            f_src = typeface(SANS_B, 9)
            f_reg = typeface(SANS, 9)
            need = probe.textlength(item["src"], font=f_src) + 10 \
                + probe.textlength(item["region"], font=f_reg)
            if need > bw - 14:
                problems.append("card %d source/region too wide"
                                % item["no"])
        if lead:
            f_pre = typeface(SANS_B, 10)
            f_why = typeface(SANS, 10)
            need = probe.textlength("WHY IT MATTERS ", font=f_pre) \
                + probe.textlength(item["why"], font=f_why)
            if need > bw - 14:
                problems.append("lead %d WHY line too wide"
                                % item["no"])

    for item in day.FEATURED[:3]:
        card_checks(item, lead_w, LEAD_ART, LEAD_H, f_head_l,
                    f_deck_l, True)
    for item in day.FEATURED[3:]:
        card_checks(item, mid_w, MID_ART, MID_H, f_head_m,
                    f_deck_m, False)

    # masthead bar: name and right-hand line must not collide
    f_mast = typeface(SERIF_X, 15)
    f_mr = typeface(SANS_B, 10)
    name_w = probe.textlength(day.PAPER_NAME, font=f_mast)
    right = "%d STORIES \u00b7 ALL FROM %s" % (day.STORY_TOTAL,
                                             day.DAY_LINE)
    if name_w + 20 + probe.textlength(right, font=f_mr) > PAGE_W - 2 * EDGE:
        problems.append("masthead bar too wide")

    # numbers band: values and captions inside their cells
    cell_w = W / len(day.FIGURES)
    f_val = typeface(SERIF_B, 22)
    f_cap = typeface(SANS, 9)
    for val, cap in day.FIGURES:
        if probe.textlength(val, font=f_val) > cell_w - 8:
            problems.append("figure value too wide: %s" % val)
        if probe.textlength(cap, font=f_cap) > cell_w - 4:
            problems.append("figure caption too wide: %s" % cap)

    # timeline band: the whole single line must fit the band
    f_tt = typeface(SANS_B, 9)
    f_tx = typeface(SANS, 9)
    total = probe.textlength("UTC", font=typeface(SANS_B, 10)) + 8
    for i, (t, txt) in enumerate(day.TIMELINE_BAND):
        total += probe.textlength(t, font=f_tt) + 4 \
            + probe.textlength(txt, font=f_tx)
        if i < len(day.TIMELINE_BAND) - 1:
            total += probe.textlength(" \u00b7 ", font=f_tx)
    if total > W - 16:
        problems.append("timeline band too wide: %d px" % total)

    # bottom header row: the left title must end before the ALSO
    # columns begin, and the ALSO heading plus the right-hand note
    # must fit their span
    also_x0 = x0 + MAP_BOX_W + 12
    f_bh = typeface(SANS_B, 12)
    f_bh2 = typeface(SANS_B, 10)
    left_end = x0 + probe.textlength("WHERE IT HAPPENED", font=f_bh) \
        + 6 + probe.textlength("PINS 1\u201313", font=f_bh2)
    centre_w = probe.textlength(ALSO_TITLE, font=f_bh)
    right_w = probe.textlength(ALSO_MORE, font=f_bh2)
    if left_end > also_x0 - 8:
        problems.append("bottom header: left/ALSO overlap")
    if centre_w + 8 + right_w > x1 - also_x0:
        problems.append("bottom header: ALSO/right overlap")

    # map key lines inside the map box
    f_key = typeface(SANS, 8)
    for line in MAP_KEY:
        if probe.textlength(line, font=f_key) > MAP_BOX_W - 12:
            problems.append("map key too wide: %s" % line)

    # map pins: every pin visible, none covered, none overlapping
    problems += pin_problems(pin_layout(), MAP_COVERS)

    # ALSO lines: number + headline + optional chip + source must
    # fit one line of their column
    col_w = (x1 - also_x0) / 3
    f_also = typeface(SANS_B, 9)
    f_asrc = typeface(SANS, 9)
    f_achip = typeface(SANS_B, 8)
    for num, head, src, chip in day.BRIEFS:
        w = probe.textlength("%d. " % num, font=f_also) \
            + probe.textlength(head, font=f_also)
        if chip:
            w += 4 + pill_width(probe, chip, f_achip)
        if src:
            w += 4 + probe.textlength(src, font=f_asrc)
        if w > col_w - 4:
            problems.append("brief %d too wide: %s" % (num, head))

    # compact DATE CHECK: at most three lines beside the badge
    dc_w = W - 86 - 18
    lines = split_lines(probe, day.DATECHECK_COMPACT,
                        typeface(SANS, 9), dc_w)
    if len(lines) > 3:
        problems.append("DATE CHECK compact wraps to %d lines"
                        % len(lines))

    # legend bar: pill + definition groups must fit the band
    f_lp = typeface(SANS_B, 9)
    f_ld = typeface(SANS, 9)
    total = 0
    for level, defn in day.LEGEND_GROUPS:
        total += pill_width(probe, level, f_lp) + 4 \
            + probe.textlength(defn, font=f_ld)
    total += 16 * (len(day.LEGEND_GROUPS) - 1)
    if total > W - 16:
        problems.append("legend bar too wide: %d px" % total)

    # self-contradiction guard: no DATE CHECK keyword may reappear
    # as a featured headline's or a brief's claim of the day
    heads = " ".join(i["head"] for i in day.FEATURED)
    heads += " " + " ".join(h for _, h, _s, _c in day.BRIEFS)
    for kw in ("Buffett", "NATO", "Arrow-4", "Hakimi", "GDP", "FAO",
               "Estonia", "Quad", "CAF"):
        if kw in heads:
            problems.append("DATE CHECK item featured: %s" % kw)

    # diagram labels must fit the box the painter will get
    box_w = {}
    box_h = {}
    for item in day.FEATURED[:3]:
        box_w[item["no"]] = lead_w - 2
        box_h[item["no"]] = LEAD_PIC
    for item in day.FEATURED[3:]:
        box_w[item["no"]] = mid_w - 2
        box_h[item["no"]] = MID_PIC
    for item in day.FEATURED:
        viz = effective_viz(item)
        if not viz:
            continue
        w = box_w[item["no"]]
        kind = viz["kind"]
        if kind == "split":
            bw = w - 12
            f = typeface(SANS_B, 9)
            for name, val, _c in viz["parts"]:
                t = "%s %d" % (name, val)
                if probe.textlength(t, font=f) > bw * val / viz["total"] - 6:
                    problems.append("split label too wide: %s" % t)
            f = typeface(SANS_B, 10)
            if probe.textlength(viz["note"], font=f) > bw:
                problems.append("split note too wide")
            # bottom margin: the note hangs 5px under the bar; it
            # must end DIA_BOTTOM_PAD above the box's bottom edge
            h = box_h[item["no"]]
            bar_h = min(26, h - 14 - 5 - 10 - DIA_BOTTOM_PAD)
            note_bottom = 14 + bar_h + 5 + 10
            if note_bottom > h - DIA_BOTTOM_PAD:
                problems.append("card %d split note within %dpx of "
                                "the banner"
                                % (item["no"], h - note_bottom))
        elif kind == "chart":
            h = box_h[item["no"]]
            slot = (w - 16) / len(viz["points"])
            f = typeface(SANS_B, 12)
            for _cat, v in viz["points"]:
                if probe.textlength("{:,}".format(v), font=f) > slot:
                    problems.append("chart value too wide: %s" % v)
            base = h - 12 - DIA_BOTTOM_PAD
            if base + 2 + 10 > h - 4:
                problems.append("card %d chart bottom labels within "
                                "%dpx of the banner"
                                % (item["no"], h - (base + 2 + 10)))
            top = 13
            vmax = max(v for _c, v in viz["points"]) * 1.2
            for _cat, v in viz["points"]:
                bh = (base - top) * v / vmax
                if bh < 14 and base - bh - 13 < 0:
                    problems.append("card %d chart value label "
                                    "leaves the box" % item["no"])
        elif kind == "kpi_bar":
            h = box_h[item["no"]]
            big_px = kpi_big_px(h)
            big_w = probe.textlength(viz["big"],
                                     font=typeface(SERIF_B, big_px))
            bl_w = probe.textlength(viz["big_label"],
                                    font=typeface(SANS_B, 9))
            gx = kpi_gx(big_w, bl_w)
            if gx - (9 + bl_w) < 8:
                problems.append("card %d kpi big_label crowds the "
                                "bar column" % item["no"])
            if 9 + bl_w > w - 2:
                problems.append("card %d kpi big_label too wide"
                                % item["no"])
            lab_bottom = 2 + big_px + 2 + 10
            if lab_bottom > h - 4:
                problems.append("card %d kpi big_label within %dpx "
                                "of the banner"
                                % (item["no"], h - lab_bottom))
            if DIA_BOTTOM_PAD + 1 < 4:
                problems.append("card %d kpi bars end %dpx above "
                                "the banner"
                                % (item["no"], DIA_BOTTOM_PAD + 1))
            if w - 2 - gx < 30:
                problems.append("card %d kpi bar track too narrow "
                                "(shorten big_label)" % item["no"])
            rh = (h - DIA_BOTTOM_PAD - 2 - 2) / len(viz["bars"])
            if rh < 10:
                problems.append("card %d kpi rows too short"
                                % item["no"])
            f = typeface(SANS_B, 8)
            for lab, _v, disp in viz["bars"]:
                if gx + probe.textlength("%s %s" % (lab, disp),
                                         font=f) > w - 2:
                    problems.append("kpi label too wide: %s" % lab)
        elif kind == "minimap":
            import math
            lon0, lon1, lat0, lat1 = viz["window"]
            coslat = math.cos(math.radians((lat0 + lat1) / 2))
            scale = min(w * 0.42 / ((lon1 - lon0) * coslat),
                        (MID_PIC - 4) / (lat1 - lat0))
            mw = (lon1 - lon0) * coslat * scale
            lx = 3 + mw + 8 + 11
            f = typeface(SANS_B, 10)
            for text, _m in MINIMAP_LABELS[viz["shape"]]:
                if lx + probe.textlength(text, font=f) > w:
                    problems.append("minimap label too wide: %s" % text)
        elif kind == "hemicycle":
            # legend line (party squares plus the formatted text)
            # must fit the lead picture width
            f = typeface(SANS_B, 8)
            need = probe.textlength(hemicycle_legend(viz), font=f) \
                + len(viz["parts"]) * 11
            if need > w:
                problems.append("hemicycle legend too wide")
            f = typeface(SERIF_B, 20)
            if probe.textlength(viz["big"], font=f) > 56:
                problems.append("hemicycle big figure too wide")
        elif kind == "map_split":
            # stat box: big lines at SERIF_B 14 and small lines at
            # SANS 8 must fit the box's inner width and height
            bw = w * 0.56 - 10 - 14
            f = typeface(SERIF_B, 14)
            n_big = len(split_lines(probe, viz["box_big"], f, bw))
            if n_big > 2:
                problems.append("map_split big text wraps to %d lines"
                                % n_big)
            f = typeface(SANS, 8)
            n_small = len(split_lines(probe, viz["box_small"], f, bw))
            if 13 + n_big * 16 + 2 + n_small * 10 > LEAD_PIC:
                problems.append("map_split stat box overflows")
            # legend row: both entries must end inside the map
            # region (before the stat box, with a small gap)
            f = typeface(SANS_B, 8)
            mw = w * 0.44
            leg_w = (10 + 8 + 2
                     + probe.textlength("UKRAINE", font=f) + 6
                     + 8 + 2
                     + probe.textlength("RUSSIAN-HELD", font=f))
            if leg_w > mw - 4:
                problems.append("map_split legend too wide: %dpx"
                                % leg_w)
    if problems:
        raise SystemExit("QA FAILED:\n" + "\n".join(problems))
    print("QA ok: %d featured, %d briefs, no overflow"
          % (len(day.FEATURED), len(day.BRIEFS)))


# ------------------------------------------------------------------ page

def paint_card(d, item, bx, by, bw, bh, art_h, banner_h, lead):
    """One featured card in the v3 UI: picture with number badge,
    certainty pill and dark caption banner; headline; deck; on leads
    a WHY IT MATTERS line; source and region at the foot."""
    d.rectangle([bx, by, bx + bw, by + bh], fill=CARD_BG,
                outline=CARD_LINE, width=1)
    # the picture starts below the safe band: the top SAFE_H px of
    # the picture zone belong to the number badge and the certainty
    # pill alone, so no scene, diagram or label can ever run under
    # them (a layout invariant, not a per-type fix)
    paint_art(d, item, (bx + 1, by + 1 + SAFE_H, bx + bw - 1,
                        by + 1 + art_h - banner_h))
    # dark caption banner along the foot of the picture
    ban_y = by + 1 + art_h - banner_h
    d.rectangle([bx + 1, ban_y, bx + bw - 1, by + 1 + art_h],
                fill=BANNER_BG)
    f_ban = typeface(SANS_B, 11 if lead else 10)
    d.text((bx + 8, ban_y + 2), item["banner"], font=f_ban,
           fill=(255, 255, 255))
    # number badge and certainty pill inside the safe band
    draw_numbadge(d, bx + BADGE_CX, by + BADGE_CY, item["no"])
    draw_pill(d, bx + bw - PILL_RIGHT_OFF, by + PILL_TOP,
              item["level"], PILL_FILL[item["level"]], font_px=9,
              h=PILL_H)
    # headline and deck
    f_head = typeface(SERIF_B, 18 if lead else 14)
    hl = split_lines(d, item["head"], f_head, bw - 14)
    ty = draw_lines(d, hl[:3 if lead else 2], bx + 7, by + 1 + art_h + 5,
                    f_head, gap=0)
    f_deck = typeface(SANS, 11 if lead else 10)
    dl = split_lines(d, item["deck"], f_deck, bw - 14)
    limit = by + bh - (34 if lead else 15)
    room = limit - (ty + (2 if lead else 1))
    pitch = 13 if lead else 12
    n_deck = max(0, min(len(dl), room // pitch))
    draw_lines(d, dl[:n_deck], bx + 7, ty + (2 if lead else 1),
               f_deck, fill=FAINT, gap=0)
    if lead:
        wy = by + bh - 31
        f_pre = typeface(SANS_B, 10)
        d.text((bx + 7, wy), "WHY IT MATTERS ", font=f_pre, fill=RED)
        pw = d.textlength("WHY IT MATTERS ", font=f_pre)
        d.text((bx + 7 + pw, wy), item["why"],
               font=typeface(SANS, 10), fill=INK)
    # foot: source at left, region at right
    f_src = typeface(SANS_B, 9)
    if item.get("src"):
        d.text((bx + 7, by + bh - 13), item["src"], font=f_src,
               fill=INK)
    f_reg = typeface(SANS, 9)
    tw = d.textlength(item["region"], font=f_reg)
    d.text((bx + bw - 7 - tw, by + bh - 13), item["region"],
           font=f_reg, fill=FAINT)


def build_page():
    qa_check()
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = EDGE, PAGE_W - EDGE
    W = x1 - x0

    # ---- masthead: full-bleed dark bar
    d.rectangle([0, 0, PAGE_W, 26], fill=DARK)
    d.text((EDGE, 5), day.PAPER_NAME, font=typeface(SERIF_X, 15),
           fill=(255, 255, 255))
    right = "%d STORIES \u00b7 ALL FROM %s" % (day.STORY_TOTAL,
                                             day.DAY_LINE)
    f_mr = typeface(SANS_B, 10)
    tw = d.textlength(right, font=f_mr)
    d.text((PAGE_W - EDGE - tw, 8), right, font=f_mr, fill=DARK_TXT)

    # ---- date, subhead, region line
    y = 30
    f_date = typeface(SERIF_B, 38)
    tw = d.textlength(day.DAY_LINE, font=f_date)
    d.text(((PAGE_W - tw) / 2, y), day.DAY_LINE, font=f_date, fill=INK)
    y += 42
    f_dek = typeface(SERIF_I, 17)
    tw = d.textlength(day.DEK_LINE, font=f_dek)
    d.text(((PAGE_W - tw) / 2, y), day.DEK_LINE, font=f_dek, fill=RED)
    y += 21
    parts = ["%d STORIES" % day.STORY_TOTAL]
    parts += ["%s %d" % (name, n) for name, n in day.REGION_TALLY]
    region_line = "  \u00b7  ".join(parts)
    f_reg = typeface(SANS_B, 13)
    tw = d.textlength(region_line, font=f_reg)
    d.text(((PAGE_W - tw) / 2, y), region_line, font=f_reg, fill=INK)
    y += 17
    hline(d, x0, x1, y, width=2)

    # ---- numbers band: dark, six cells
    y += 4
    band_y = y
    d.rectangle([x0, band_y, x1, band_y + 46], fill=DARK)
    cell_w = W / len(day.FIGURES)
    for i, (val, cap) in enumerate(day.FIGURES):
        cx = x0 + i * cell_w
        f_val = typeface(SERIF_B, 22)
        tw = d.textlength(val, font=f_val)
        d.text((cx + (cell_w - tw) / 2, band_y + 3), val, font=f_val,
               fill=(255, 255, 255))
        f_cap = typeface(SANS, 9)
        tw = d.textlength(cap, font=f_cap)
        d.text((cx + (cell_w - tw) / 2, band_y + 28), cap, font=f_cap,
               fill=DARK_TXT)
        if i:
            d.line([(cx, band_y + 6), (cx, band_y + 40)],
                   fill=(95, 105, 125), width=1)
    y = band_y + 46

    # ---- timeline band: one dark line, six beats
    y += 4
    d.rectangle([x0, y, x1, y + 22], fill=DARK)
    tx = x0 + 8
    f_tlab0 = typeface(SANS_B, 10)
    d.text((tx, y + 6), "UTC", font=f_tlab0, fill=GOLD)
    tx += d.textlength("UTC", font=f_tlab0) + 8
    f_tt = typeface(SANS_B, 9)
    f_tx = typeface(SANS, 9)
    for i, (t, txt) in enumerate(day.TIMELINE_BAND):
        d.text((tx, y + 6), t, font=f_tt, fill=(255, 255, 255))
        tx += d.textlength(t, font=f_tt) + 4
        d.text((tx, y + 6), txt, font=f_tx, fill=DARK_TXT)
        tx += d.textlength(txt, font=f_tx)
        if i < len(day.TIMELINE_BAND) - 1:
            d.text((tx, y + 6), " \u00b7 ", font=f_tx, fill=DARK_TXT)
            tx += d.textlength(" \u00b7 ", font=f_tx)
    y += 22

    # ---- three leads
    y += 5
    lead_w = (W - 16) / 3
    for i, item in enumerate(day.FEATURED[:3]):
        bx = x0 + i * (lead_w + 8)
        paint_card(d, item, bx, y, lead_w, LEAD_H, LEAD_ART,
                   LEAD_BANNER_H, True)
    y += LEAD_H

    # ---- middle tier: two rows of five
    mid_w = (W - 4 * 8) / 5
    for row in (day.FEATURED[3:8], day.FEATURED[8:13]):
        y += 4
        for i, item in enumerate(row):
            bx = x0 + i * (mid_w + 8)
            paint_card(d, item, bx, y, mid_w, MID_H, MID_ART,
                       MID_BANNER_H, False)
        y += MID_H

    # ---- bottom header row
    y += 5
    also_x0 = x0 + MAP_BOX_W + 12
    f_bh = typeface(SANS_B, 12)
    f_bh2 = typeface(SANS_B, 10)
    d.text((x0, y), "WHERE IT HAPPENED", font=f_bh, fill=RED)
    w1 = d.textlength("WHERE IT HAPPENED", font=f_bh)
    d.text((x0 + w1 + 6, y + 2), "PINS 1\u201313", font=f_bh2, fill=INK)
    d.text((also_x0, y), ALSO_TITLE, font=f_bh, fill=RED)
    tw = d.textlength(ALSO_MORE, font=f_bh2)
    d.text((x1 - tw, y + 2), ALSO_MORE, font=f_bh2, fill=RED)
    y += 15

    # ---- map box (left) and ALSO columns (right)
    box_y = y
    d.rectangle([x0, box_y, x0 + MAP_BOX_W, box_y + BOTTOM_H],
                fill=SKY, outline=CARD_LINE)
    map_area = (x0 + 4, box_y + 4, x0 + MAP_BOX_W - 4,
                box_y + 4 + MAP_H)
    paint_dots(d, map_area, -170, 190, -55, 75)
    f_sea = typeface(SANS, 8)
    d.text((map_area[0] + 5, map_area[3] - 12), "PACIFIC", font=f_sea,
           fill=FAINT)
    ax = map_area[0] + 140 / 360 * (map_area[2] - map_area[0])
    tw = d.textlength("ATLANTIC", font=f_sea)
    d.text((ax - tw / 2, map_area[3] - 12), "ATLANTIC", font=f_sea,
           fill=FAINT)
    d.text((map_area[2] - 46, map_area[3] - 12), "PACIFIC",
           font=f_sea, fill=FAINT)
    # all 13 pins on the one map (no inset — see PIN_PUSH). Leader
    # lines are drawn first, so a line can never cross a pin disc;
    # the pins themselves are the last thing painted in the box.
    positions = pin_layout()
    for item in day.FEATURED:
        lon, lat = item["geo"]
        px, py = geo_to_xy(lon, lat, map_area, -170, 190, -55, 75)
        cx = map_area[0] + positions[item["no"]][0]
        cy = map_area[1] + positions[item["no"]][1]
        if (cx, cy) != (px, py):
            d.line([(px, py), (cx, cy)], fill=RED, width=1)
    for item in day.FEATURED:
        cx = map_area[0] + positions[item["no"]][0]
        cy = map_area[1] + positions[item["no"]][1]
        paint_pin(d, cx, cy, item["no"], r=PIN_R)
    # pin key under the map, inside the box
    f_key = typeface(SANS, 8)
    for i, line in enumerate(MAP_KEY):
        d.text((x0 + 6, box_y + 8 + MAP_H + i * 10), line,
               font=f_key, fill=INK)
    # ALSO: three columns beside the map, filled down each column
    col_w = (x1 - also_x0) / 3
    rows_per_col = -(-len(day.BRIEFS) // 3)
    f_also = typeface(SANS_B, 9)
    f_asrc = typeface(SANS, 9)
    for i, (num, head, src, chip) in enumerate(day.BRIEFS):
        col = i // rows_per_col
        row = i % rows_per_col
        tx = also_x0 + col * col_w
        ty = box_y + 2 + row * ALSO_PITCH
        t1 = "%d. " % num
        d.text((tx, ty), t1, font=f_also, fill=INK)
        tx += d.textlength(t1, font=f_also)
        d.text((tx, ty), head, font=f_also, fill=INK)
        tx += d.textlength(head, font=f_also)
        if chip:
            tx += 4
            pw = pill_width(d, chip, typeface(SANS_B, 8))
            draw_pill(d, tx + pw, ty - 1, chip, PILL_FILL[chip],
                      font_px=8, h=12)
            tx += pw
        if src:
            tx += 4
            d.text((tx, ty), src, font=f_asrc, fill=FAINT)
    y = box_y + BOTTOM_H

    # ---- DATE CHECK: compact band, red badge at left
    y += 5
    d.rectangle([x0, y, x1, y + 42], fill=CARD_BG, outline=CARD_LINE)
    d.rectangle([x0, y, x0 + 86, y + 42], fill=RED)
    f_dcb = typeface(SANS_B, 10)
    tw = d.textlength("DATE CHECK", font=f_dcb)
    d.text((x0 + (86 - tw) / 2, y + 15), "DATE CHECK", font=f_dcb,
           fill=(255, 255, 255))
    lines = split_lines(d, day.DATECHECK_COMPACT, typeface(SANS, 9),
                        W - 86 - 18)
    draw_lines(d, lines, x0 + 86 + 9, y + 5, typeface(SANS, 9),
               fill=INK, gap=1)
    y += 42

    # ---- legend bar: dark, with the four certainty pills defined
    y += 4
    d.rectangle([x0, y, x1, y + 22], fill=DARK)
    f_lp = typeface(SANS_B, 9)
    f_ld = typeface(SANS, 9)
    total = 0
    for level, defn in day.LEGEND_GROUPS:
        total += pill_width(d, level, f_lp) + 4 \
            + d.textlength(defn, font=f_ld)
    total += 16 * (len(day.LEGEND_GROUPS) - 1)
    lx = x0 + (W - total) / 2
    for gi, (level, defn) in enumerate(day.LEGEND_GROUPS):
        pw = pill_width(d, level, f_lp)
        draw_pill(d, lx + pw, y + 4, level, PILL_FILL[level],
                  font_px=9, h=14)
        lx += pw + 4
        d.text((lx, y + 6), defn, font=f_ld, fill=DARK_TXT)
        lx += d.textlength(defn, font=f_ld)
        if gi < len(day.LEGEND_GROUPS) - 1:
            lx += 16
    y += 22

    # ---- footnote
    y += 3
    f_leg = typeface(SANS, 10)
    tw = d.textlength(day.FOOTNOTE, font=f_leg)
    d.text(((PAGE_W - tw) / 2, y), day.FOOTNOTE, font=f_leg, fill=FAINT)
    y += 10
    print("layout ends at y=%d (page height %d)" % (y, PAGE_H))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "page.png")
    img.save(out)
    print("wrote %s %d bytes" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    build_page()
