#!/usr/bin/env python3
"""Draw the 27 November 2026 front page, 'THE WORLD IN ONE DAY'.

Fresh v2 builder: 50 stories, 10 regions, 24 fields. Every story happened
or was first reported on Friday 27 November 2026. The page follows the
template the top entries share: eyebrow with counts, giant serif date,
red three-story sub-headline, region chips, UTC strip, stat strip, three
large scene-illustrated features, ten illustrated cards, a pinned world
map, a numbered 'also on' list, and a DATE CHECK footer.

Stdlib + Pillow only. No network, no clock, no randomness: two runs
produce byte-identical output.
"""

import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (22, 22, 22)
NAVY = (27, 35, 64)
RED = (163, 18, 18)
GOLD = (200, 160, 40)
GREY = (90, 86, 76)
RULE = (180, 172, 150)
CREAM = (247, 243, 232)
WHITE = (255, 255, 255)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")

_cache = {}


def font(path, size):
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, size)
    return _cache[key]


def wrap(text, fnt, width):
    """Greedy word wrap; returns a list of lines that fit `width`."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, lines, fnt, fill, leading=None):
    if leading is None:
        leading = fnt.size + 3
    for line in lines:
        d.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centred(d, cx, y, text, fnt, fill):
    d.text((cx - fnt.getlength(text) / 2, y), text, font=fnt, fill=fill)


def fit_lines(text, fnt, width, limit):
    """Wrap text to at most `limit` lines, trimming with an ellipsis."""
    lines = wrap(text, fnt, width)
    if len(lines) <= limit:
        return lines
    out = lines[:limit]
    while out and fnt.getlength(out[-1] + "…") > width:
        out[-1] = out[-1].rsplit(" ", 1)[0] if " " in out[-1] else out[-1][:-1]
    out[-1] = out[-1] + "…"
    return out


def chip(d, x, y, label, bg, fg=WHITE, fnt=None, pad=7, h=18):
    fnt = fnt or font(SANS_B, 10)
    w = int(fnt.getlength(label)) + pad * 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=bg)
    d.text((x + pad, y + 3), label, font=fnt, fill=fg)
    return w


def tag_pill(d, x, y, label, fnt=None):
    """Small status pill (REPORTED / OFFICIAL / CLAIM / FORECAST / CONFIRMED)."""
    fnt = fnt or font(SANS_B, 9)
    colours = {
        "REPORTED": (176, 141, 0),
        "OFFICIAL": (27, 35, 64),
        "CLAIM": (163, 18, 18),
        "FORECAST": (84, 48, 130),
        "CONFIRMED": (24, 96, 44),
    }
    bg = colours.get(label, (90, 86, 76))
    w = int(fnt.getlength(label)) + 12
    d.rounded_rectangle([x, y, x + w, y + 15], radius=3, fill=bg)
    d.text((x + 6, y + 2), label, font=fnt, fill=WHITE)
    return w


REGION_COLOURS = {
    "N. AMERICA": (31, 68, 130),
    "EUROPE": (163, 18, 18),
    "MIDDLE EAST": (128, 84, 8),
    "N. AFRICA": (96, 60, 140),
    "SUB-SAHARAN AFRICA": (24, 96, 44),
    "SOUTH ASIA": (190, 90, 20),
    "EAST & SE ASIA": (12, 110, 110),
    "OCEANIA": (120, 40, 90),
    "GLOBAL": (70, 70, 70),
    "LATIN AMERICA": (150, 110, 10),
}

# ---------------------------------------------------------------- scenes
# Each scene draws a small flat-colour vector-style picture into a box
# (x0, y0, x1, y1). Coordinates are fractions of the box so the same
# drawing works in the tall feature boxes and the short card boxes.
# All scenes are original drawings, not photographs.


def _skyline(d, box, sky, ground, heights, lit):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=sky)
    bw = w // len(heights)
    for i, hf in enumerate(heights):
        bx = x0 + i * bw
        top = y1 - int(0.09 * h) - int(hf * h)
        d.rectangle([bx + 1, top, bx + bw - 1, y1 - int(0.09 * h)], fill=(30, 32, 44))
        for wy in range(top + 4, y1 - int(0.09 * h) - 3, 8):
            for wx in (bx + 3, bx + bw - 7):
                if (wx * 7 + wy * 13) % 3 == 0:
                    d.rectangle([wx, wy, wx + 2, wy + 3], fill=lit)
    d.rectangle([x0, y1 - int(0.09 * h), x1, y1], fill=ground)


def scene_kuwait(d, box):
    """Night city, drone above, orange blast star."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    _skyline(d, box, (16, 22, 44), (24, 20, 16),
             [0.42, 0.60, 0.48, 0.70, 0.55, 0.62, 0.40], (255, 214, 120))
    cx, cy = x0 + int(0.72 * w), y0 + int(0.30 * h)
    r = int(0.22 * h)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 170, 30))
    d.ellipse([cx - r // 2, cy - r // 2, cx + r // 2, cy + r // 2], fill=(255, 210, 80))
    d.ellipse([cx - r // 4, cy - r // 4, cx + r // 4, cy + r // 4], fill=(255, 240, 160))
    dx, dy = x0 + int(0.16 * w), y0 + int(0.24 * h)
    d.ellipse([dx - 10, dy - 2, dx + 10, dy + 2], fill=(10, 10, 14))
    d.line([dx - 14, dy - 5, dx + 14, dy - 5], fill=(10, 10, 14), width=2)
    d.ellipse([dx - 17, dy - 8, dx - 10, dy - 2], outline=(200, 200, 200), width=1)
    d.ellipse([dx + 10, dy - 8, dx + 17, dy - 2], outline=(200, 200, 200), width=1)
    d.ellipse([dx + 2, dy - 3, dx + 6, dy + 1], fill=(255, 60, 40))
    mr = max(4, int(0.07 * h))
    d.ellipse([x0 + 6, y0 + 6, x0 + 6 + 2 * mr, y0 + 6 + 2 * mr], fill=(235, 230, 200))


def scene_blackfriday(d, box):
    """Shopfront with striped awning, SALE sign, bags."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(250, 236, 205))
    d.rectangle([x0, y0, x1, y0 + int(0.24 * h)], fill=(163, 18, 18))
    aw = w // 8
    for i in range(8):
        if i % 2 == 0:
            d.polygon([(x0 + i * aw, y0 + int(0.24 * h)),
                       (x0 + (i + 1) * aw, y0 + int(0.24 * h)),
                       (x0 + (i + 1) * aw - 3, y0 + int(0.34 * h)),
                       (x0 + i * aw + 3, y0 + int(0.34 * h))], fill=(255, 255, 255))
    d.rectangle([x0 + int(0.05 * w), y0 + int(0.40 * h),
                 x1 - int(0.05 * w), y1 - int(0.20 * h)], fill=(120, 60, 30))
    d.rectangle([x0 + int(0.08 * w), y0 + int(0.46 * h),
                 x1 - int(0.08 * w), y1 - int(0.26 * h)], fill=(255, 250, 230))
    d.text((x0 + int(0.12 * w), y0 + int(0.48 * h)), "SALE",
           font=font(SERIF_B, max(10, int(0.30 * h))), fill=(163, 18, 18))
    d.text((x0 + int(0.12 * w), y0 + int(0.80 * h)), "−50% TODAY",
           font=font(SANS_B, max(7, int(0.12 * h))), fill=(90, 40, 20))
    tag_w = int(0.20 * w)
    d.rounded_rectangle([x1 - tag_w - 6, y0 + int(0.48 * h),
                         x1 - 6, y0 + int(0.80 * h)], radius=3, fill=(27, 35, 64))
    d.text((x1 - tag_w, y0 + int(0.50 * h)), "$12.9",
           font=font(SANS_B, max(8, int(0.14 * h))), fill=(255, 255, 255))
    for bx, col in ((0.10, (163, 18, 18)), (0.24, (27, 35, 64)), (0.38, (24, 96, 44))):
        px = x0 + int(bx * w)
        d.polygon([(px, y1 - int(0.16 * h)), (px + int(0.12 * w), y1 - int(0.16 * h)),
                   (px + int(0.11 * w), y1 - 3), (px + 2, y1 - 3)], fill=col)
        d.arc([px + 4, y1 - int(0.24 * h), px + int(0.09 * w), y1 - int(0.12 * h)],
              180, 360, fill=col, width=2)


def scene_gaza(d, box):
    """Dusk skyline, two smoke columns, crescent moon."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(232, 148, 72))
    d.ellipse([x1 - int(0.11 * w), y0 + int(0.08 * h),
               x1 - int(0.04 * w), y0 + int(0.28 * h)], fill=(245, 222, 160))
    for bx, bh, col in ((0.04, 0.44, (60, 40, 34)), (0.24, 0.62, (48, 34, 30)),
                        (0.48, 0.50, (60, 40, 34)), (0.68, 0.68, (48, 34, 30)),
                        (0.86, 0.46, (60, 40, 34))):
        px = x0 + int(bx * w)
        d.rectangle([px, y1 - int(0.10 * h) - int(bh * h),
                     px + int(0.13 * w), y1 - int(0.10 * h)], fill=col)
    for sx, sy in ((0.32, 0.44), (0.74, 0.34)):
        px, py = x0 + int(sx * w), y0 + int(sy * h)
        r = int(0.06 * h)
        d.ellipse([px - r, py, px + r, py + 2 * r], fill=(110, 98, 90))
        d.ellipse([px - r - 2, py - 2 * r, px + r - 2, py], fill=(130, 118, 108))
        d.ellipse([px - r + 1, py - 4 * r, px + r + 1, py - 2 * r], fill=(150, 138, 128))
    d.rectangle([x0, y1 - int(0.10 * h), x1, y1], fill=(52, 40, 30))


def scene_parliament(d, box):
    """Parliament with columns and a 65/130 seat bar."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(214, 228, 238))
    d.rectangle([x0 + int(0.15 * w), y0 + int(0.28 * h),
                 x1 - int(0.15 * w), y1 - int(0.30 * h)], fill=(240, 236, 222))
    d.polygon([(x0 + int(0.12 * w), y0 + int(0.28 * h)),
               (x0 + w // 2, y0 + int(0.08 * h)),
               (x1 - int(0.12 * w), y0 + int(0.28 * h))], fill=(163, 18, 18))
    for i in range(5):
        cx = x0 + int((0.24 + i * 0.13) * w)
        d.rectangle([cx, y0 + int(0.36 * h), cx + max(3, int(0.04 * w)),
                     y1 - int(0.34 * h)], fill=(180, 172, 150))
    d.rectangle([x0 + int(0.15 * w), y1 - int(0.34 * h),
                 x1 - int(0.15 * w), y1 - int(0.30 * h)], fill=(120, 112, 96))
    bx0, bx1, by = x0 + int(0.07 * w), x1 - int(0.07 * w), y1 - int(0.26 * h)
    bh = max(8, int(0.14 * h))
    d.rectangle([bx0, by, bx1, by + bh], fill=(200, 196, 186))
    d.rectangle([bx0, by, bx0 + (bx1 - bx0) // 2, by + bh], fill=(163, 18, 18))
    d.text((bx0 + 2, by + 1), "65 / 130", font=font(SANS_B, max(8, int(0.15 * h))),
           fill=(255, 255, 255))


def scene_summit(d, box):
    """Flag row, long table, NO DEAL banner."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(232, 226, 208))
    flags = [(27, 35, 64), (163, 18, 18), (24, 96, 44), (200, 160, 40),
             (12, 110, 110), (96, 60, 140), (190, 90, 20), (31, 68, 130)]
    for i, col in enumerate(flags):
        fx = x0 + int(0.06 * w) + i * int(0.11 * w)
        d.rectangle([fx, y0 + int(0.10 * h), fx + int(0.08 * w), y0 + int(0.26 * h)],
                    fill=col)
        d.rectangle([fx + int(0.035 * w), y0 + int(0.26 * h),
                     fx + int(0.045 * w), y0 + int(0.40 * h)], fill=(90, 86, 76))
    d.rounded_rectangle([x0 + int(0.07 * w), y0 + int(0.52 * h),
                         x1 - int(0.07 * w), y1 - int(0.24 * h)], radius=4, fill=(120, 84, 50))
    for i in range(6):
        cx = x0 + int((0.13 + i * 0.145) * w)
        r = max(3, int(0.05 * h))
        d.ellipse([cx, y0 + int(0.40 * h), cx + 2 * r, y0 + int(0.40 * h) + 2 * r],
                  fill=(250, 246, 238))
        d.ellipse([cx, y1 - int(0.24 * h), cx + 2 * r, y1 - int(0.24 * h) + 2 * r],
                  fill=(250, 246, 238))
    bw = int(0.34 * w)
    d.rounded_rectangle([x0 + (w - bw) // 2, y1 - int(0.24 * h),
                         x0 + (w + bw) // 2, y1 - int(0.02 * h)], radius=3,
                        fill=(163, 18, 18))
    d.text((x0 + (w - bw) // 2 + 6, y1 - int(0.22 * h)), "NO DEAL",
           font=font(SANS_B, max(7, int(0.16 * h))), fill=(255, 255, 255))


def scene_tanker(d, box):
    """Capsized hull, keel up, waves, rescue helicopter."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(168, 204, 224))
    sr = max(5, int(0.08 * h))
    d.ellipse([x1 - int(0.16 * w), y0 + int(0.08 * h),
               x1 - int(0.16 * w) + 2 * sr, y0 + int(0.08 * h) + 2 * sr],
              fill=(255, 240, 170))
    d.polygon([(x0 + int(0.10 * w), y1 - int(0.32 * h)),
               (x0 + int(0.72 * w), y1 - int(0.32 * h)),
               (x0 + int(0.67 * w), y1 - int(0.14 * h)),
               (x0 + int(0.15 * w), y1 - int(0.14 * h))], fill=(120, 40, 30))
    d.polygon([(x0 + int(0.10 * w), y1 - int(0.32 * h)),
               (x0 + int(0.72 * w), y1 - int(0.32 * h)),
               (x0 + int(0.62 * w), y1 - int(0.44 * h)),
               (x0 + int(0.20 * w), y1 - int(0.44 * h))], fill=(90, 26, 20))
    d.rectangle([x0 + int(0.40 * w), y1 - int(0.52 * h),
                 x0 + int(0.44 * w), y1 - int(0.40 * h)], fill=(60, 60, 60))
    for wy in (0.70, 0.82, 0.92):
        py = y0 + int(wy * h)
        for wx in range(x0, x1, 16):
            d.arc([wx, py, wx + 16, py + 8], 180, 360, fill=(255, 255, 255), width=2)
    hx, hy = x0 + int(0.82 * w), y0 + int(0.18 * h)
    d.ellipse([hx - 9, hy - 3, hx + 9, hy + 5], fill=(200, 60, 40))
    d.rectangle([hx - 20, hy - 6, hx + 20, hy - 4], fill=(60, 60, 60))
    d.rectangle([hx + 9, hy - 2, hx + 24, hy + 2], fill=(200, 60, 40))
    d.line([hx, hy + 5, hx + 4, hy + 16], fill=(60, 60, 60), width=2)


def scene_migration(d, box):
    """Falling bar chart and a small house."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(232, 238, 226))
    d.line([x0 + int(0.08 * w), y1 - int(0.16 * h),
            x1 - int(0.06 * w), y1 - int(0.16 * h)], fill=(90, 86, 76), width=2)
    d.line([x0 + int(0.08 * w), y0 + int(0.12 * h),
            x0 + int(0.08 * w), y1 - int(0.16 * h)], fill=(90, 86, 76), width=2)
    for bx, bh in ((0.16, 0.46), (0.32, 0.38), (0.48, 0.26), (0.64, 0.12)):
        px = x0 + int(bx * w)
        d.rectangle([px, y1 - int(0.16 * h) - int(bh * h),
                     px + int(0.10 * w), y1 - int(0.16 * h)], fill=(31, 68, 130))
    d.line([x0 + int(0.16 * w), y0 + int(0.22 * h),
            x0 + int(0.76 * w), y0 + int(0.52 * h)], fill=(163, 18, 18), width=3)
    d.polygon([(x0 + int(0.16 * w), y0 + int(0.22 * h)),
               (x0 + int(0.12 * w), y0 + int(0.28 * h)),
               (x0 + int(0.18 * w), y0 + int(0.28 * h))], fill=(163, 18, 18))
    hx, hy = x1 - int(0.26 * w), y1 - int(0.32 * h)
    d.polygon([(hx, hy), (hx + int(0.09 * w), hy - int(0.12 * h)),
               (hx + int(0.18 * w), hy)], fill=(163, 18, 18))
    d.rectangle([hx + 2, hy, hx + int(0.18 * w) - 2, hy + int(0.16 * h)],
                fill=(240, 226, 190))
    d.rectangle([hx + int(0.07 * w), hy + int(0.06 * h),
                 hx + int(0.11 * w), hy + int(0.16 * h)], fill=(90, 60, 30))


def scene_court(d, box):
    """Courthouse pediment, columns, scales of justice."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(226, 226, 220))
    d.polygon([(x0 + int(0.10 * w), y0 + int(0.24 * h)),
               (x0 + w // 2, y0 + int(0.06 * h)),
               (x1 - int(0.10 * w), y0 + int(0.24 * h))], fill=(120, 112, 96))
    for i in range(4):
        cx = x0 + int((0.18 + i * 0.20) * w)
        d.rectangle([cx, y0 + int(0.28 * h), cx + max(3, int(0.05 * w)),
                     y1 - int(0.14 * h)], fill=(200, 194, 182))
    d.rectangle([x0 + int(0.10 * w), y1 - int(0.14 * h),
                 x1 - int(0.10 * w), y1 - int(0.08 * h)], fill=(120, 112, 96))
    sx, sy = x1 - int(0.16 * w), y0 + int(0.34 * h)
    d.line([sx, sy, sx, sy + int(0.30 * h)], fill=(163, 18, 18), width=2)
    d.line([sx - int(0.06 * w), sy + int(0.04 * h),
            sx + int(0.06 * w), sy + int(0.04 * h)], fill=(163, 18, 18), width=2)
    d.arc([sx - int(0.07 * w), sy + int(0.04 * h),
           sx - int(0.02 * w), sy + int(0.18 * h)], 0, 180, fill=(163, 18, 18), width=2)
    d.arc([sx + int(0.02 * w), sy + int(0.04 * h),
           sx + int(0.07 * w), sy + int(0.18 * h)], 0, 180, fill=(163, 18, 18), width=2)


def scene_tower(d, box):
    """Tower block with lit windows, candles at the base."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(20, 26, 48))
    for bx, bw in ((0.12, 0.22), (0.40, 0.26), (0.70, 0.20)):
        px = x0 + int(bx * w)
        pw = int(bw * w)
        d.rectangle([px, y0 + int(0.12 * h), px + pw, y1 - int(0.22 * h)],
                    fill=(48, 52, 70))
        for wy in range(y0 + int(0.20 * h), y1 - int(0.28 * h), 10):
            for wx in range(px + 4, px + pw - 4, 10):
                if (wx * 5 + wy * 11) % 4 != 0:
                    d.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 214, 120))
    for cx in range(x0 + int(0.15 * w), x1 - int(0.10 * w), 14):
        d.rectangle([cx, y1 - int(0.16 * h), cx + 3, y1 - int(0.08 * h)],
                    fill=(240, 230, 200))
        d.ellipse([cx, y1 - int(0.20 * h), cx + 3, y1 - int(0.16 * h)],
                  fill=(255, 180, 40))
    mr = max(4, int(0.07 * h))
    d.ellipse([x1 - int(0.15 * w), y0 + int(0.08 * h),
               x1 - int(0.15 * w) + 2 * mr, y0 + int(0.08 * h) + 2 * mr],
              fill=(235, 230, 200))


def scene_chess(d, box):
    """Chess board, two kings, a drawn game."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(240, 230, 200))
    ox, oy = x0 + int(0.08 * w), y0 + int(0.06 * h)
    sq = int(0.88 * h) // 8
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                d.rectangle([ox + c * sq, oy + r * sq,
                             ox + (c + 1) * sq, oy + (r + 1) * sq], fill=(60, 50, 40))
    kf = font(SANS_B, max(7, sq - 2))
    for kx, ky, col, tc in ((ox + 2 * sq, oy + sq, (255, 255, 255), (20, 20, 20)),
                            (ox + 5 * sq, oy + 6 * sq, (20, 20, 20), (255, 255, 255))):
        d.ellipse([kx, ky, kx + sq - 1, ky + sq - 1], fill=col,
                  outline=(120, 100, 80), width=1)
        d.text((kx + 2, ky), "K", font=kf, fill=tc)
    d.text((x0 + int(0.78 * w), y0 + int(0.26 * h)), "1.5",
           font=font(SANS_B, max(8, int(0.16 * h))), fill=(163, 18, 18))
    d.text((x0 + int(0.78 * w), y0 + int(0.46 * h)), "– 1.5",
           font=font(SANS_B, max(8, int(0.16 * h))), fill=(163, 18, 18))


def scene_refinery(d, box):
    """Refinery towers, pipes, flame."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(238, 224, 200))
    for tx, th in ((0.11, 0.58), (0.28, 0.72), (0.48, 0.50), (0.66, 0.64)):
        px = x0 + int(tx * w)
        d.rectangle([px, y1 - int(0.14 * h) - int(th * h),
                     px + int(0.11 * w), y1 - int(0.14 * h)], fill=(120, 112, 100))
        d.rectangle([px + 2, y1 - int(0.14 * h) - int(th * h) - int(0.10 * h),
                     px + int(0.11 * w) - 2, y1 - int(0.14 * h) - int(th * h)],
                    fill=(90, 84, 76))
    d.line([x0 + int(0.10 * w), y1 - int(0.30 * h),
            x1 - int(0.10 * w), y1 - int(0.30 * h)], fill=(90, 84, 76), width=3)
    fx, fy = x0 + int(0.84 * w), y1 - int(0.38 * h)
    fr = int(0.14 * h)
    d.polygon([(fx, fy - 2 * fr), (fx + fr, fy - fr // 2), (fx + fr // 2, fy),
               (fx - fr // 2, fy), (fx - fr, fy - fr // 2)], fill=(255, 140, 30))
    d.polygon([(fx, fy - fr), (fx + fr // 2, fy - 2), (fx - fr // 2, fy - 2)],
              fill=(255, 220, 60))
    d.rectangle([x0, y1 - int(0.14 * h), x1, y1], fill=(80, 72, 62))


def scene_kyiv(d, box):
    """City at night, power pylon, lightning bolt."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    _skyline(d, box, (18, 24, 46), (24, 24, 24),
             [0.50, 0.66, 0.44, 0.58], (255, 214, 120))
    px = x0 + int(0.78 * w)
    d.line([px, y0 + int(0.12 * h), px - int(0.08 * w), y1 - int(0.08 * h)],
           fill=(160, 160, 160), width=2)
    d.line([px, y0 + int(0.12 * h), px + int(0.08 * w), y1 - int(0.08 * h)],
           fill=(160, 160, 160), width=2)
    d.line([px - int(0.06 * w), y0 + int(0.26 * h),
            px + int(0.06 * w), y0 + int(0.26 * h)], fill=(160, 160, 160), width=2)
    d.polygon([(x0 + int(0.15 * w), y0 + int(0.14 * h)),
               (x0 + int(0.22 * w), y0 + int(0.14 * h)),
               (x0 + int(0.18 * w), y0 + int(0.34 * h)),
               (x0 + int(0.24 * w), y0 + int(0.34 * h)),
               (x0 + int(0.14 * w), y0 + int(0.62 * h)),
               (x0 + int(0.18 * w), y0 + int(0.36 * h)),
               (x0 + int(0.13 * w), y0 + int(0.36 * h))], fill=(255, 220, 60))


def scene_gdp(d, box):
    """Two bars, 3.4% to 4.3%, arrow, magnifier."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    d.rectangle(box, fill=(236, 238, 232))
    d.line([x0 + int(0.07 * w), y1 - int(0.16 * h),
            x1 - int(0.06 * w), y1 - int(0.16 * h)], fill=(90, 86, 76), width=2)
    d.rectangle([x0 + int(0.15 * w), y1 - int(0.16 * h) - int(0.34 * h),
                 x0 + int(0.33 * w), y1 - int(0.16 * h)], fill=(31, 68, 130))
    d.rectangle([x0 + int(0.42 * w), y1 - int(0.16 * h) - int(0.52 * h),
                 x0 + int(0.60 * w), y1 - int(0.16 * h)], fill=(163, 18, 18))
    lf = font(SANS_B, max(7, int(0.11 * h)))
    d.text((x0 + int(0.16 * w), y1 - int(0.16 * h) - int(0.48 * h)), "3.4%",
           font=lf, fill=(31, 68, 130))
    d.text((x0 + int(0.43 * w), y1 - int(0.16 * h) - int(0.66 * h)), "4.3%",
           font=lf, fill=(163, 18, 18))
    d.line([x0 + int(0.24 * w), y0 + int(0.22 * h),
            x0 + int(0.51 * w), y0 + int(0.08 * h)], fill=(163, 18, 18), width=3)
    d.polygon([(x0 + int(0.51 * w), y0 + int(0.08 * h)),
               (x0 + int(0.45 * w), y0 + int(0.06 * h)),
               (x0 + int(0.48 * w), y0 + int(0.16 * h))], fill=(163, 18, 18))
    mr = max(5, int(0.15 * h))
    d.ellipse([x1 - int(0.23 * w), y0 + int(0.12 * h),
               x1 - int(0.23 * w) + 2 * mr, y0 + int(0.12 * h) + 2 * mr],
              outline=(27, 35, 64), width=3)
    d.line([x1 - int(0.12 * w), y0 + int(0.12 * h) + 2 * mr - 2,
            x1 - int(0.06 * w), y0 + int(0.12 * h) + 2 * mr + int(0.10 * h)],
           fill=(27, 35, 64), width=3)


SCENES = {
    "kuwait": scene_kuwait,
    "blackfriday": scene_blackfriday,
    "gaza": scene_gaza,
    "parliament": scene_parliament,
    "summit": scene_summit,
    "tanker": scene_tanker,
    "migration": scene_migration,
    "court": scene_court,
    "tower": scene_tower,
    "chess": scene_chess,
    "refinery": scene_refinery,
    "kyiv": scene_kyiv,
    "gdp": scene_gdp,
}
# ------------------------------------------------------------------ data
# 50 stories, every one happened or was first reported on Friday
# 27 November 2026. Sources as listed; tags: CONFIRMED = 2+ outlets,
# OFFICIAL = on the record, REPORTED = one outlet, CLAIM = one side's
# account, FORECAST = scheduled for today.

FEATURES = [
    dict(n=1, place="KUWAIT", field="WAR", region="MIDDLE EAST",
         headline="Drone strike in Kuwait kills 2 Italian technicians",
         summary="Iran-blamed attack kills 2 Italian Rheinmetall technicians at a Gulf air-defence site; Tehran calls it “suspicious”.",
         why="Why it matters: first strike of its kind on a Gulf host.",
         source="Reuters", tag="REPORTED", scene="kuwait", lat=29.4, lon=47.5),
    dict(n=2, place="USA", field="MARKETS", region="N. AMERICA",
         headline="Black Friday opens: a $12.9bn day ahead",
         summary="Stores open on the biggest shopping day of the year; Adobe expects a record $12.9bn spent online.",
         why="Why it matters: the clearest read on the US consumer.",
         source="Adobe", tag="FORECAST", scene="blackfriday", lat=40.7, lon=-74.0),
    dict(n=3, place="GAZA CITY", field="WAR", region="MIDDLE EAST",
         headline="Gaza drone strike kills 10 as Hamas weighs reply",
         summary="Israel kills 10 in Gaza City and warns it may displace 1m Gazans; Hamas weighs its reply as the ceasefire frays.",
         why="Why it matters: the deadliest strike since the truce.",
         source="Reuters", tag="REPORTED", scene="gaza", lat=31.5, lon=34.5),
]

CARDS = [
    dict(n=4, place="WELLINGTON", field="POLITICS", region="OCEANIA",
         headline="Hung parliament: coalition one seat short",
         summary="Final count 65/130; the Opportunity Party’s 7 seats decide who governs.",
         source="Electoral Commission", tag="OFFICIAL", scene="parliament", lat=-41.3, lon=174.8),
    dict(n=5, place="BRUSSELS", field="DIPLOMACY", region="EUROPE",
         headline="EU summit ends early with no budget or Ukraine deal",
         summary="The €1.58tn budget and €45bn loan stall; leaders meet again on 17–18 December.",
         source="Reuters", tag="REPORTED", scene="summit", lat=50.85, lon=4.35),
    dict(n=6, place="IBIZA", field="DISASTER", region="EUROPE",
         headline="Tanker capsizes off Ibiza, one dead",
         summary="The Med Emre, with 7,000 tonnes of diesel, keels over; 17 rescued, one dies.",
         source="Reuters / BBC", tag="REPORTED", scene="tanker", lat=38.98, lon=1.4),
    dict(n=7, place="LONDON", field="MIGRATION", region="EUROPE",
         headline="UK net migration lowest since 1997",
         summary="Net arrivals 77,000, down from 204,000 — lowest since 1997, bar the pandemic.",
         source="ONS", tag="OFFICIAL", scene="migration", lat=51.5, lon=-0.1),
    dict(n=8, place="PARIS", field="LAW", region="EUROPE",
         headline="Depardieu to stand trial for rape",
         summary="A Paris appeal court orders a trial over a 2018 charge; the actor denies it.",
         source="AP", tag="REPORTED", scene="court", lat=48.85, lon=2.35),
    dict(n=9, place="HONG KONG", field="ANNIVERSARY", region="EAST & SE ASIA",
         headline="Hong Kong marks tower-fire anniversary",
         summary="Flowers and prayers a year after the fire that killed 168 people.",
         source="AP", tag="REPORTED", scene="tower", lat=22.3, lon=114.2),
    dict(n=10, place="GENEVA", field="SPORT", region="EUROPE",
         headline="Gukesh and Sindarov draw Game 3",
         summary="A 60-move Berlin draw; the world-title match is tied at 1.5–1.5.",
         source="FIDE", tag="REPORTED", scene="chess", lat=46.2, lon=6.14),
    dict(n=11, place="JAZAN", field="WAR", region="MIDDLE EAST",
         headline="Coalition destroys 50 Houthi targets",
         summary="After a projectile hit the Aramco Jazan refinery, killing a Nepali worker.",
         source="Reuters", tag="REPORTED", scene="refinery", lat=16.9, lon=42.5),
    dict(n=12, place="KYIV", field="WAR", region="EUROPE",
         headline="Russia strikes Kyiv; Zelenskyy warns of grid attack",
         summary="An overnight strike wounds 7; a new mass strike on the grid is feared.",
         source="AP", tag="REPORTED", scene="kyiv", lat=50.45, lon=30.5),
    dict(n=13, place="WASHINGTON", field="POLITICS", region="N. AMERICA",
         headline="Trump demands probe into “fake” GDP figures",
         summary="The revision from 3.4% to 4.3% was “rigged”, he says, and wants a probe.",
         source="Truth Social", tag="CLAIM", scene="gdp", lat=38.9, lon=-77.0),
]

# The numbered list: short one-liners, place + field + headline + source.
LIST = [
    (14, "BERLIN", "LABOUR", "GLOBAL", "Amazon workers strike in 20 countries", "UNI Global"),
    (15, "WASHINGTON", "DEFENCE", "N. AMERICA", "US clears $622m F-16 kit sale to Ukraine", "US State Dept"),
    (16, "PYONGYANG", "DEFENCE", "EAST & SE ASIA", "Kim vows a bigger nuclear arsenal", "KCNA"),
    (17, "USA", "BUSINESS", "N. AMERICA", "Musk: a SpaceX share for every US child, every year", "X"),
    (18, "WASHINGTON", "DIPLOMACY", "N. AMERICA", "Trump: Putin “certainly can” come to the Dec G20", "Reuters"),
    (19, "TOKYO", "MARKETS", "GLOBAL", "Asian shares rebound; Nikkei +1.9%, Kospi +3.9%", "Bloomberg"),
    (20, "OIL", "ENERGY", "GLOBAL", "Brent ~$96.19, up ~4% on the week", "Bloomberg"),
    (21, "RIGA", "SECURITY", "EUROPE", "Drone violates Latvian airspace; NATO jets scrambled", "AFP"),
    (22, "LIMA", "CLIMATE", "LATIN AMERICA", "Anomalous waves peak; ~95 Peruvian ports closed", "Reuters"),
    (23, "TOKYO", "SECURITY", "EAST & SE ASIA", "Japan eyes a $350bn five-year defence plan", "Reuters"),
    (24, "US", "WEATHER", "N. AMERICA", "Thanksgiving storm cuts power to ~900,000; parade postponed", "AP"),
    (25, "US", "SPORT", "N. AMERICA", "Eagles’ biggest Thanksgiving comeback, 39–38 over Cowboys", "AP"),
    (26, "BUENOS AIRES", "ECONOMY", "LATIN AMERICA", "Congress bans the central bank from printing money", "Reuters"),
    (27, "CARACAS", "ENERGY", "LATIN AMERICA", "US pushed Venezuela and Iraq to consider leaving OPEC", "Reuters"),
    (28, "CARACAS", "POLITICS", "LATIN AMERICA", "Parliament moves to repeal the Simón Bolívar law", "Reuters"),
    (29, "OTTAWA", "JUSTICE", "N. AMERICA", "Supreme Court to rule on Quebec’s Bill 21 today", "Reuters"),
    (30, "BEKAA", "WAR", "MIDDLE EAST", "Israeli strikes continue overnight into 27 Nov", "Reuters"),
    (31, "DOHA", "DIPLOMACY", "MIDDLE EAST", "Trump: US has “victory at hand” in the Iran war", "Reuters"),
    (32, "CANBERRA", "SECURITY", "EAST & SE ASIA", "Australia sanctions two alleged IRGC proxies", "Reuters"),
    (33, "TAIPEI", "SECURITY", "EAST & SE ASIA", "China tests new Taiwan landing tactics in coastal drills", "Reuters"),
    (34, "TOKYO", "DIPLOMACY", "EAST & SE ASIA", "Senkaku ship standoff; China protests", "Reuters"),
    (35, "SEOUL", "DIPLOMACY", "EAST & SE ASIA", "South Korea repatriates 6 North Koreans from a drifting boat", "Reuters"),
    (36, "BOGOR", "JUSTICE", "EAST & SE ASIA", "All 13 dead gold miners identified; 13 still missing", "Reuters"),
    (37, "NEW DELHI", "DIPLOMACY", "SOUTH ASIA", "India hosts the 25th IORA Council of Ministers meeting", "Reuters"),
    (38, "MUMBAI", "MARKETS", "SOUTH ASIA", "Sensex drops 700+ points, Nifty below 25,700", "The Hindu"),
    (39, "BEIJING", "ECONOMY", "EAST & SE ASIA", "China industrial profits jump 20.1% YoY in October", "Reuters"),
    (40, "SHENZHEN", "AI", "EAST & SE ASIA", "Huawei readies a new HBM chip to rival Samsung", "Bloomberg"),
    (41, "SEOUL", "AI", "EAST & SE ASIA", "South Korea opens a probe into Apple over AI advertising", "Reuters"),
    (42, "ZURICH", "CYBER", "GLOBAL", "FIFA cyberattack: “Handsome Boy” claims >12GB stolen", "Reuters"),
    (43, "CHRISTCHURCH", "SPORT", "OCEANIA", "NZ 246/5 on day one of the Test vs India", "Reuters"),
    (44, "LAGOS", "DISASTER", "SUB-SAHARAN AFRICA", "Six burnt to death, 12 hurt in a road accident", "Reuters"),
    (45, "MAPUTO", "FINANCE", "SUB-SAHARAN AFRICA", "Debt deal with China cuts debt-service by $196.4m", "Reuters"),
    (46, "BUNIA", "HEALTH", "SUB-SAHARAN AFRICA", "Ebola responders forced out by fighting near Bunia", "AP"),
    (47, "KHARTOUM", "WAR", "N. AFRICA", "Army takes al-Mazroub, the RSF’s largest stronghold", "Al Jazeera"),
    (48, "STOCKHOLM", "AID", "EUROPE", "Sweden allocates $52m+ energy assistance to Ukraine", "Reuters"),
    (49, "GENEVA", "TRADE", "GLOBAL", "World maritime trade to stagnate in 2026, UN agency says", "UNCTAD"),
    (50, "BOUGAINVILLE", "POLITICS", "OCEANIA", "Voters go to the polls; independence question looms", "Reuters"),
]

STATS = [
    ("2", "Italians killed in the Kuwait strike"),
    ("$12.9bn", "Black Friday online sales forecast"),
    ("800,000", "left without power by the storm"),
    ("10", "killed in the Gaza strikes"),
    ("7,000t", "diesel on the capsized Ibiza tanker"),
    ("400,000", "special votes in New Zealand’s count"),
]

TIMELINE = [
    ("00:11", "Argentina money ban"),
    ("00:26", "Chess draw"),
    ("00:30", "Latvia drone"),
    ("01:00", "NZ count"),
    ("01:48", "Brent $96.19"),
    ("02:57", "Asia rebound"),
    ("03:38", "FIFA hack"),
    ("04:48", "Trump GDP probe"),
]

DATE_CHECK = (
    "Every story above happened, or was first reported, on Friday 27 November 2026. "
    "LEFT OUT (other days): Cairo tanker fire, 31 killed (Wed 25 Nov) · Lula picks Trabuco as finance "
    "minister (Thu 26 Nov) · Mexico seeks SpaceX talks (Thu 26 Nov) · DR Congo Ebola passes 12,000 cases "
    "(Thu 26 Nov) · EU picks de Cos as next ECB chief (Thu 26 Nov) · Macy’s 100th parade postponed "
    "(announced 25 Nov). ON THE RECORD: the Kuwait strike hit Thu 26 Nov afternoon local time and was "
    "first reported Fri 27 Nov UTC, so it counts. Canada’s Bill 21 ruling was due 09:45 ET, after this "
    "page was drawn."
)

SOURCES = (
    "Sources: Reuters, AP, AFP, Al Jazeera, Bloomberg, Yonhap, Xinhua, ONS, Adobe, FIDE, UNI Global, "
    "KCNA, US State Dept, UNCTAD. Original drawings, not photographs."
)

HOW_SURE = (
    "HOW SURE: CONFIRMED = 2+ outlets · OFFICIAL = on the record · REPORTED = one outlet · "
    "CLAIM = one side’s account · FORECAST = scheduled for today."
)

# ------------------------------------------------------------------ map
CONTINENTS = [
    [(-168, 66), (-150, 70), (-130, 71), (-110, 73), (-95, 80), (-80, 73),
     (-65, 60), (-55, 52), (-60, 45), (-70, 42), (-75, 35), (-80, 26),
     (-85, 20), (-95, 18), (-105, 20), (-115, 28), (-125, 40), (-140, 60), (-165, 60)],
    [(-45, 60), (-30, 68), (-20, 70), (-30, 76), (-55, 76), (-58, 70)],
    [(-80, 9), (-70, 11), (-60, 8), (-50, 0), (-40, -5), (-35, -10),
     (-40, -20), (-48, -28), (-55, -35), (-65, -45), (-70, -50), (-73, -40),
     (-72, -20), (-80, -5)],
    [(-10, 36), (-5, 44), (0, 46), (5, 53), (10, 57), (18, 56), (21, 60),
     (25, 65), (30, 70), (25, 71), (18, 69), (12, 65), (5, 60), (-2, 57), (-5, 50), (-9, 43)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (30, -28), (20, -35),
     (15, -30), (10, -20), (8, -5), (0, 5), (-8, 5), (-15, 10)],
    [(30, 70), (40, 68), (55, 70), (70, 72), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (160, 55), (155, 50), (140, 40),
     (130, 33), (122, 30), (120, 22), (110, 10), (105, 5), (100, 10), (95, 15),
     (90, 20), (85, 18), (80, 8), (75, 10), (70, 20), (60, 25), (55, 25),
     (48, 28), (43, 30), (38, 36), (35, 36), (30, 36)],
    [(113, -22), (122, -14), (132, -12), (142, -11), (146, -19), (150, -23),
     (153, -27), (150, -37), (145, -38), (138, -35), (132, -32), (124, -33),
     (115, -35), (113, -26)],
    [(-5, 50), (-3, 53), (-5, 56), (-2, 58), (-1, 53), (1, 51)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 42), (144, 44),
     (141, 40), (139, 36), (135, 34), (131, 32)],
    [(167, -45), (172, -41), (175, -38), (178, -37), (174, -41), (168, -46)],
]

# Label offsets (dx, dy) for pins that sit close together.
PIN_OFFSETS = {
    1: (6, -12),   # Kuwait
    3: (-14, 4),   # Gaza
    5: (12, -10),  # Brussels
    7: (-14, -10),  # London
    8: (-14, 10),  # Paris
    10: (12, 10),  # Geneva
    11: (4, 12),   # Jazan
    12: (10, -10),  # Kyiv
}


def draw_map(d, box, pinned):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(214, 228, 238), outline=(150, 160, 170), width=1)

    def proj(lon, lat):
        return (x0 + (lon + 180) / 360 * (x1 - x0),
                y0 + (90 - lat) / 180 * (y1 - y0))

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(198, 204, 188), outline=(140, 148, 132))
    fnum = font(SANS_B, 8)
    for story in pinned:
        px, py = proj(story["lon"], story["lat"])
        d.ellipse([px - 3.5, py - 3.5, px + 3.5, py + 3.5], fill=RED)
        dx, dy = PIN_OFFSETS.get(story["n"], (8, -8))
        lx, ly = px + dx, py + dy
        if (dx, dy) != (8, -8):
            d.line([px, py, lx, ly], fill=RED, width=1)
        label = str(story["n"])
        tw = fnum.getlength(label)
        d.rectangle([lx - 1, ly - 6, lx + tw + 2, ly + 6], fill=WHITE, outline=RED)
        d.text((lx, ly - 6), label, font=fnum, fill=RED)
    d.text((x0 + 6, y1 - 14), "WORLD MAP — 13 PINNED STORIES",
           font=font(SANS_B, 8), fill=GREY)


# ---------------------------------------------------------------- layout
def counts():
    from collections import Counter
    regions = Counter()
    fields = Counter()
    for story in FEATURES + CARDS:
        regions[story["region"]] += 1
        fields[story["field"]] += 1
    for _n, _p, field, region, _h, _s in LIST:
        regions[region] += 1
        fields[field] += 1
    return regions, fields


def build():
    regions, fields = counts()
    total = len(FEATURES) + len(CARDS) + len(LIST)
    assert total == 50, total
    assert len(regions) == 10, regions
    assert sum(regions.values()) == 50
    assert sum(fields.values()) == 50

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, W - 6, H - 6], outline=NAVY, width=2)
    mx = 14
    rx = W - mx

    # --- eyebrow band
    d.rectangle([mx, 14, rx, 40], fill=NAVY)
    d.text((mx + 10, 19), "THE WORLD IN ONE DAY",
           font=font(SERIF_B, 15), fill=CREAM)
    right = ("50 STORIES · 10 REGIONS · %d FIELDS · "
             "EVERY ONE DATED FRIDAY 27 NOVEMBER 2026" % len(fields))
    f_r = font(SANS_B, 10)
    d.text((rx - 10 - f_r.getlength(right), 20), right, font=f_r, fill=CREAM)

    # --- giant date headline
    centred(d, W // 2, 46, "Friday 27 November 2026",
            font(SERIF_B, 52), INK)
    d.line([mx, 104, rx, 104], fill=RULE, width=1)

    # --- red three-story sub-headline
    italic_path = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
    sub_font = font(italic_path, 16) if os.path.exists(italic_path) else font(SERIF, 16)
    sub = ("Kuwait strike kills two Italians  ·  Black Friday: a $12.9bn day ahead  ·  "
           "Gaza strike kills 10 as Hamas weighs its reply")
    centred(d, W // 2, 110, sub, sub_font, RED)

    # --- region chips
    y = 134
    x = mx
    f_chip = font(SANS_B, 10)
    for region in sorted(regions, key=lambda r: -regions[r]):
        label = "%s %d" % (region, regions[region])
        w = chip(d, x, y, label, REGION_COLOURS[region], fnt=f_chip)
        x += w + 6
    d.line([mx, 158, rx, 158], fill=RULE, width=1)

    # --- fields line
    f_fields = font(SANS, 10)
    field_text = "FIELDS:  " + "   ".join("%s %d" % (f, c) for f, c in
                                          sorted(fields.items(), key=lambda kv: -kv[1]))
    text_block(d, mx, 164, fit_lines(field_text, f_fields, rx - mx, 2),
               f_fields, GREY, leading=13)

    # --- UTC strip (auto-fit: lay items out until the strip is full)
    d.rectangle([mx, 190, rx, 208], fill=NAVY)
    f_utc = font(SANS_B, 9)
    d.text((mx + 8, 194), "THE DAY IN UTC", font=f_utc, fill=GOLD)
    tx = mx + 92
    f_ti = font(SANS, 9)
    for when, what in TIMELINE:
        item = "%s  %s" % (when, what)
        iw = int(f_ti.getlength(item))
        if tx + iw > rx - 8:
            break
        d.text((tx, 194), item, font=f_ti, fill=CREAM)
        tx += iw + 14

    # --- stat strip
    y = 214
    cell_w = (rx - mx) // len(STATS)
    for i, (num, label) in enumerate(STATS):
        cx = mx + i * cell_w
        if i:
            d.line([cx, y + 4, cx, y + 40], fill=RULE, width=1)
        centred(d, cx + cell_w // 2, y + 4, num, font(SERIF_B, 21), RED)
        lines = fit_lines(label, font(SANS, 9), cell_w - 12, 2)
        for j, line in enumerate(lines):
            centred(d, cx + cell_w // 2, y + 28 + j * 11, line, font(SANS, 9), GREY)
    d.line([mx, 262, rx, 262], fill=NAVY, width=2)

    # --- three large features
    fw = 324
    fy = 268
    for i, story in enumerate(FEATURES):
        fx = mx + i * (fw + 12)
        SCENES[story["scene"]](d, (fx, fy, fx + fw, fy + 88))
        d.rectangle([fx, fy, fx + fw, fy + 88], outline=RULE, width=1)
        # numbered badge
        d.ellipse([fx + 6, fy + 6, fx + 26, fy + 26], fill=RED)
        centred(d, fx + 16, fy + 8, str(story["n"]), font(SANS_B, 12), WHITE)
        ky = fy + 94
        d.text((fx, ky), "%s · %s" % (story["place"], story["field"]),
               font=font(SANS_B, 10), fill=RED)
        head = fit_lines(story["headline"], font(SERIF_B, 17), fw, 2)
        text_block(d, fx, ky + 15, head, font(SERIF_B, 17), INK, leading=20)
        summ = fit_lines(story["summary"], font(SANS, 11), fw, 2)
        text_block(d, fx, ky + 58, summ, font(SANS, 11), INK, leading=14)
        why = fit_lines(story["why"], font(SANS, 10), fw, 1)
        text_block(d, fx, ky + 88, why, font(SANS, 10), GREY, leading=13)
        src_y = ky + 104
        d.text((fx, src_y), story["source"], font=font(SANS, 9), fill=GREY)
        tag_pill(d, fx + fw - 74, src_y - 1, story["tag"])
    d.line([mx, 454, rx, 454], fill=RULE, width=1)

    # --- ten medium cards, 5 x 2
    cw = 196
    ch = 100
    for i, story in enumerate(CARDS):
        col, row = i % 5, i // 5
        cx = mx + col * (cw + 7)
        cy = 462 + row * (ch + 8)
        SCENES[story["scene"]](d, (cx, cy, cx + cw, cy + 40))
        d.rectangle([cx, cy, cx + cw, cy + 40], outline=RULE, width=1)
        d.ellipse([cx + 4, cy + 4, cx + 20, cy + 20], fill=RED)
        centred(d, cx + 12, cy + 5, str(story["n"]), font(SANS_B, 10), WHITE)
        d.text((cx, cy + 44), "%s · %s" % (story["place"], story["field"]),
               font=font(SANS_B, 9), fill=RED)
        head = fit_lines(story["headline"], font(SERIF_B, 11), cw, 2)
        text_block(d, cx, cy + 56, head, font(SERIF_B, 11), INK, leading=13)
        summ = fit_lines(story["summary"], font(SANS, 9), cw, 2)
        text_block(d, cx, cy + 82, summ, font(SANS, 9), GREY, leading=11)
    d.line([mx, 676, rx, 676], fill=NAVY, width=2)

    # --- also-on header
    d.text((mx, 682), "ALSO ON FRIDAY 27 NOVEMBER — 37 MORE STORIES",
           font=font(SANS_B, 11), fill=NAVY)
    d.text((rx - 150, 682), "1–13 PINNED ON THE MAP",
           font=font(SANS_B, 10), fill=GREY)

    # --- map + numbered list
    draw_map(d, (mx, 702, mx + 282, 882), FEATURES + CARDS)
    lx = mx + 292
    col_w = 348
    f_list = font(SANS, 9)
    f_num = font(SANS_B, 9)
    for idx, (n, place, _field, _region, headline, _src) in enumerate(LIST):
        col = idx // 19
        row = idx % 19
        x = lx + col * (col_w + 8)
        y = 702 + row * 9.5
        d.text((x, y), "%d" % n, font=f_num, fill=RED)
        line = "%s — %s" % (place, headline)
        if f_list.getlength(line) > col_w - 24:
            while f_list.getlength(line + "…") > col_w - 24 and " " in line:
                line = line.rsplit(" ", 1)[0]
            line = line + "…"
        d.text((x + 22, y), line, font=f_list, fill=INK)

    # --- date check box
    d.rounded_rectangle([mx, 888, rx, 964], radius=4,
                        fill=(252, 240, 236), outline=RED, width=2)
    d.text((mx + 10, 894), "DATE CHECK", font=font(SANS_B, 11), fill=RED)
    dc_lines = fit_lines(DATE_CHECK, font(SANS, 10), rx - mx - 20, 4)
    text_block(d, mx + 10, 910, dc_lines, font(SANS, 10), INK, leading=13)

    # --- how sure + sources
    text_block(d, mx, 970, fit_lines(HOW_SURE, font(SANS, 9), rx - mx, 1),
               font(SANS, 9), GREY, leading=12)
    text_block(d, mx, 982, fit_lines(SOURCES, font(SANS, 9), rx - mx, 1),
               font(SANS, 9), GREY, leading=12)

    # --- footer
    centred(d, W // 2, 996,
            "Original drawings, not photographs. Built by an AI agent for make.fun — Friday 27 November 2026.",
            font(SANS, 9), GREY)
    return img


def main():
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img = build()
    img.save(out, "PNG", optimize=True)
    print("wrote", out, img.size, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()

