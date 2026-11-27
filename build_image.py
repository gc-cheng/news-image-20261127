#!/usr/bin/env python3
"""Paint the news-image-20261127 front page with PIL.

"THE WORLD IN ONE DAY" for Friday 27 November 2026: 50 stories across
10 regions and 20 fields, every one of them happened or was first
reported on that day (checked against Reuters, AP, AFP, Al Jazeera,
Bloomberg, the wires and the primary sources). Three large illustrated
features, ten illustrated cards, a pinned world map, a numbered list of
37 more stories, a UTC timeline, a stat strip and a date check naming
the near-miss stories left out because they belong to other days.

Deterministic: no network, no clock, no randomness. Two runs write
byte-identical PNG.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent

SIDE = 1024
PAPER = (250, 246, 238)
INK = (20, 20, 20)
MUTED = (96, 92, 84)
PALE = (184, 178, 166)
NAVY = (12, 38, 70)
CRIMSON = (178, 32, 22)
AMBER = (255, 210, 0)
OCEAN = (44, 108, 156)
PALE_SKY = (214, 230, 238)
NIGHT = (14, 22, 40)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_ITALIC = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

REGION_TINT = {
    "N. AMERICA": (30, 80, 140),
    "LATIN AMERICA": (176, 104, 0),
    "EUROPE": (16, 42, 74),
    "MIDDLE EAST": (178, 32, 22),
    "N. AFRICA": (150, 40, 90),
    "SUB-SAHARAN AFRICA": (36, 112, 74),
    "SOUTH ASIA": (190, 60, 110),
    "EAST & SE ASIA": (14, 92, 92),
    "OCEANIA": (96, 64, 140),
    "GLOBAL": (90, 88, 84),
}

TAG_TINT = {
    "OFFICIAL": (36, 112, 74),
    "CONFIRMED": (30, 80, 140),
    "REPORTED": (176, 104, 0),
    "CLAIM": (178, 32, 22),
}


def font(path, px):
    return ImageFont.truetype(path, px)


def split_lines(draw, text, fnt, width):
    """Greedy word wrap; returns lines that each fit inside width."""
    out = []
    for chunk in text.split("\n"):
        words = chunk.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if not cur or draw.textlength(trial, font=fnt) <= width:
                cur = trial
            else:
                out.append(cur)
                cur = w
        if cur:
            out.append(cur)
    return out


def draw_block(draw, x, y, text, fnt, width, fill=INK, leading=1.18,
               max_lines=None):
    """Draw wrapped text; ellipsize the last line if it overflows."""
    lines = split_lines(draw, text, fnt, width)
    if max_lines is not None and len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and draw.textlength(lines[-1] + "...", font=fnt) > width:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip(".,;:") + "..."
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def draw_single(draw, x, y, text, fnt, width, fill=INK):
    """One line, stepping the size down until it fits (never below 8)."""
    size = fnt.size
    while size > 8 and draw.textlength(text, font=font(fnt.path, size)) > width:
        size -= 1
    draw.text((x, y), text, font=font(fnt.path, size), fill=fill)
    return size


def biggest_fit(draw, text, path, top, width, floor=8):
    """Largest size up to top at which text fits inside width."""
    size = top
    while size > floor and draw.textlength(text, font=font(path, size)) > width:
        size -= 1
    return font(path, size)


def label_tag(draw, x, y, label, tint, px=10):
    """Filled tag with white bold capitals; returns its right edge."""
    fnt = font(SANS_BOLD, px)
    w = int(draw.textlength(label, font=fnt)) + 10
    draw.rectangle([x, y, x + w, y + 14], fill=tint)
    draw.text((x + 5, y + 2), label, font=fnt, fill=(255, 255, 255))
    return x + w


def number_dot(draw, cx, cy, n, r=11):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CRIMSON)
    fnt = font(SANS_BOLD, 13)
    t = str(n)
    draw.text((cx - draw.textlength(t, font=fnt) / 2, cy - 7), t,
              font=fnt, fill=(255, 255, 255))


# ---------------------------------------------------------------- scenes
# Every scene draws inside the box (x, y, w, h) on draw object d.

def art_drone_night(d, x, y, w, h, caption="2 KILLED"):
    """Night sky over Kuwait: drones, refinery towers, one blast."""
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    for sx, sy, r in [(0.10, 0.12, 2), (0.28, 0.08, 1), (0.48, 0.16, 2),
                      (0.70, 0.10, 1), (0.88, 0.20, 2), (0.36, 0.26, 1)]:
        d.ellipse([x + w * sx - r, y + h * sy - r, x + w * sx + r,
                   y + h * sy + r], fill=(255, 255, 255))
    # refinery towers along the bottom
    for tx, th in [(0.08, 0.42), (0.24, 0.55), (0.40, 0.38)]:
        d.rectangle([x + w * tx, y + h * (1 - th), x + w * (tx + 0.10),
                     y + h], fill=(70, 78, 92))
        d.rectangle([x + w * (tx + 0.03), y + h * (1 - th) - 8,
                     x + w * (tx + 0.07), y + h * (1 - th)],
                    fill=(70, 78, 92))
    # blast
    bx, by = x + w * 0.72, y + h * 0.55
    d.polygon([(bx, by - 26), (bx + 8, by - 6), (bx + 24, by - 10),
               (bx + 12, by + 4), (bx + 20, by + 18), (bx, by + 10),
               (bx - 20, by + 18), (bx - 12, by + 4), (bx - 24, by - 10),
               (bx - 8, by - 6)], fill=(255, 170, 0))
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=(255, 230, 120))
    # two drones in the sky
    for dx, dy in [(0.30, 0.22), (0.58, 0.30)]:
        px, py = x + w * dx, y + h * dy
        d.ellipse([px - 9, py - 3, px + 9, py + 3], fill=(200, 205, 215))
        d.line([(px - 14, py), (px + 14, py)], fill=(200, 205, 215), width=1)
        d.ellipse([px - 2, py + 4, px + 2, py + 8], fill=CRIMSON)
    fnt = font(SANS_BOLD, 12)
    d.text((x + w - d.textlength(caption, font=fnt) - 8, y + 4), caption,
           font=fnt, fill=(255, 255, 255))


def art_summit_table(d, x, y, w, h, caption="NO DEAL"):
    """EU summit: long table, flags, empty chairs, gavel down."""
    d.rectangle([x, y, x + w, y + h], fill=(228, 234, 238))
    # wall of flags
    cols = [(16, 42, 74), (178, 32, 22), (30, 80, 140), (36, 112, 74),
            (176, 104, 0), (150, 40, 90)]
    for i, c in enumerate(cols):
        d.rectangle([x + w * (0.06 + i * 0.15), y + 8,
                     x + w * (0.17 + i * 0.15), y + 34], fill=c)
        d.text((x + w * (0.09 + i * 0.15), y + 12), "*",
               font=font(SANS_BOLD, 12), fill=(255, 255, 255))
    # long table
    d.rectangle([x + w * 0.08, y + h * 0.52, x + w * 0.92, y + h * 0.78],
                fill=(120, 84, 52))
    d.rectangle([x + w * 0.08, y + h * 0.52, x + w * 0.92, y + h * 0.58],
                fill=(150, 110, 70))
    # chairs with two empty seats
    for cx in (0.16, 0.34, 0.52, 0.70, 0.86):
        d.rectangle([x + w * (cx - 0.04), y + h * 0.80,
                     x + w * (cx + 0.04), y + h * 0.96], fill=(60, 60, 66))
    d.text((x + w * 0.30, y + h * 0.62), caption,
           font=font(SANS_BOLD, 16), fill=(255, 255, 255))
    # gavel resting on the table
    d.rectangle([x + w * 0.72, y + h * 0.44, x + w * 0.84, y + h * 0.50],
                fill=(90, 60, 30))
    d.line([(x + w * 0.78, y + h * 0.50), (x + w * 0.78, y + h * 0.62)],
           fill=(90, 60, 30), width=3)


def art_parliament(d, x, y, w, h, caption="65 / 130"):
    """Hung chamber: arc of seats, 65 red vs 65 blue, one gap."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    # ceiling beam across the top
    d.rectangle([x, y, x + w, y + 10], fill=(180, 172, 152))
    # arc of seats: 13 across, split red/blue
    for i in range(13):
        px = x + w * (0.10 + 0.80 * i / 12)
        py = y + h * (0.42 + 0.30 * abs(i - 6) / 6)
        col = CRIMSON if i < 6 else NAVY
        if i == 6:
            col = (200, 200, 200)  # the one missing seat
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=col,
                  outline=(255, 255, 255))
    d.rectangle([x + w * 0.42, y + h * 0.72, x + w * 0.58, y + h * 0.92],
                fill=(120, 84, 52))
    fnt = font(SANS_BOLD, 14)
    d.text((x + w - d.textlength(caption, font=fnt) - 8, y + 16), caption,
           font=fnt, fill=NAVY)


def art_refinery(d, x, y, w, h, caption="50 TARGETS"):
    """Jazan refinery: storage tanks, flare stack, smoke, interceptor."""
    d.rectangle([x, y, x + w, y + h], fill=(216, 228, 234))
    d.rectangle([x, y + h * 0.70, x + w, y + h], fill=(52, 110, 150))
    for tx in (0.08, 0.26, 0.44):
        d.rectangle([x + w * tx, y + h * 0.44, x + w * (tx + 0.14),
                     y + h * 0.70], fill=(212, 212, 206),
                    outline=(120, 120, 115))
        d.ellipse([x + w * tx, y + h * 0.40, x + w * (tx + 0.14),
                   y + h * 0.48], fill=(230, 230, 224))
    # flare stack with flame
    d.polygon([(x + w * 0.66, y + h * 0.70), (x + w * 0.685, y + h * 0.16),
               (x + w * 0.715, y + h * 0.16), (x + w * 0.74, y + h * 0.70)],
              fill=(90, 90, 95))
    d.polygon([(x + w * 0.685, y + h * 0.16), (x + w * 0.70, y + h * 0.02),
               (x + w * 0.715, y + h * 0.16)], fill=(255, 170, 0))
    d.ellipse([x + w * 0.80, y + h * 0.12, x + w * 0.88, y + h * 0.20],
              fill=(150, 150, 150))
    d.ellipse([x + w * 0.84, y + h * 0.04, x + w * 0.92, y + h * 0.12],
              fill=(170, 170, 170))
    fnt = font(SANS_BOLD, 12)
    d.text((x + w - d.textlength(caption, font=fnt) - 8, y + 4), caption,
           font=fnt, fill=(20, 40, 60))


def art_gaza_blocks(d, x, y, w, h, caption="1M AT RISK"):
    """Gaza city blocks at dusk, smoke plume, warning banner."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 216, 182))
    for bx, bw, bh in [(0.05, 0.15, 0.50), (0.24, 0.13, 0.68),
                       (0.41, 0.17, 0.44), (0.62, 0.14, 0.62),
                       (0.80, 0.13, 0.38)]:
        d.rectangle([x + w * bx, y + h * (1 - bh), x + w * (bx + bw),
                     y + h], fill=(96, 86, 76))
        for wy in range(3):
            d.rectangle([x + w * (bx + 0.03),
                         y + h * (1 - bh + 0.10 + wy * 0.14),
                         x + w * (bx + 0.07),
                         y + h * (1 - bh + 0.18 + wy * 0.14)],
                        fill=AMBER)
    d.ellipse([x + w * 0.46, y + h * 0.08, x + w * 0.56, y + h * 0.18],
              fill=(120, 120, 120))
    d.ellipse([x + w * 0.52, y + h * 0.02, x + w * 0.62, y + h * 0.12],
              fill=(140, 140, 140))
    d.rectangle([x + 6, y + h - 22, x + w - 6, y + h - 6], fill=CRIMSON)
    d.text((x + 10, y + h - 21), caption, font=font(SANS_BOLD, 11),
           fill=(255, 255, 255))


def art_blackout_grid(d, x, y, w, h, caption="GRID DOWN"):
    """Kyiv blackout: dark sky, two pylons, snapped wire, sparks."""
    d.rectangle([x, y, x + w, y + h], fill=(22, 26, 42))
    for px in (0.20, 0.70):
        bx = x + w * px
        d.polygon([(bx - 3, y + h), (bx + 3, y + h), (bx + 1, y + h * 0.28),
                   (bx - 1, y + h * 0.28)], fill=(120, 125, 135))
        d.line([(bx - 15, y + h * 0.34), (bx + 15, y + h * 0.34)],
               fill=(120, 125, 135), width=2)
        d.line([(bx - 11, y + h * 0.50), (bx + 11, y + h * 0.50)],
               fill=(120, 125, 135), width=2)
    d.line([(x + w * 0.20, y + h * 0.34), (x + w * 0.48, y + h * 0.46),
            (x + w * 0.70, y + h * 0.34)], fill=(120, 125, 135), width=1)
    d.polygon([(x + w * 0.46, y + h * 0.34), (x + w * 0.52, y + h * 0.48),
               (x + w * 0.44, y + h * 0.48), (x + w * 0.50, y + h * 0.62)],
              fill=AMBER)
    for sx, sy in [(0.85, 0.15), (0.90, 0.22), (0.80, 0.25)]:
        d.ellipse([x + w * sx - 2, y + h * sy - 2, x + w * sx + 2,
                   y + h * sy + 2], fill=AMBER)
    fnt = font(SANS_BOLD, 11)
    d.text((x + w - d.textlength(caption, font=fnt) - 8, y + 4), caption,
           font=fnt, fill=(255, 255, 255))


def art_gdp_jump(d, x, y, w, h, caption="3.4% → 4.3%"):
    """GDP chart: flat line, then a sharp upward jump, magnifier."""
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255))
    for gy in range(1, 4):
        yy = y + h * gy / 4
        d.line([(x + 8, yy), (x + w - 8, yy)], fill=(220, 220, 215), width=1)
    pts = []
    n = 20
    for i in range(n + 1):
        px = x + 14 + (w - 28) * i / n
        frac = i / n
        py = y + h * 0.62 - (h * 0.42 * max(0.0, (frac - 0.65) / 0.35) ** 1.5)
        pts.append((px, py))
    d.line(pts, fill=CRIMSON, width=3, joint="curve")
    # magnifier over the jump
    cx, cy = x + w * 0.78, y + h * 0.50
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], outline=NAVY, width=3)
    d.line([(cx + 11, cy + 11), (cx + 22, cy + 22)], fill=NAVY, width=3)
    fnt = font(SANS_BOLD, 12)
    d.text((x + 8, y + h - 18), caption, font=fnt, fill=NAVY)


def art_two_flags(d, x, y, w, h, caption="DEC G20"):
    """US and Russian flags above a summit table."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 240))
    # US flag: stripes + blue canton
    fx, fy, fw, fh = x + w * 0.08, y + h * 0.10, w * 0.34, h * 0.44
    for i in range(7):
        d.rectangle([fx, fy + fh * i / 7, fx + fw, fy + fh * (i + 1) / 7],
                    fill=CRIMSON if i % 2 == 0 else (255, 255, 255))
    d.rectangle([fx, fy, fx + fw * 0.45, fy + fh * 0.55], fill=NAVY)
    # Russian flag: white, blue, red bands
    gx = x + w * 0.58
    for i, c in enumerate([(255, 255, 255), (30, 80, 140), CRIMSON]):
        d.rectangle([gx, fy + fh * i / 3, gx + fw, fy + fh * (i + 1) / 3],
                    fill=c, outline=(180, 180, 175))
    d.rectangle([x + w * 0.28, y + h * 0.64, x + w * 0.72, y + h * 0.90],
                fill=(255, 255, 255), outline=(120, 120, 115))
    for i in range(3):
        d.line([(x + w * 0.33, y + h * (0.70 + i * 0.07)),
                (x + w * 0.67, y + h * (0.70 + i * 0.07))],
               fill=(150, 150, 145), width=1)
    d.text((x + 8, y + h - 16), caption, font=font(SANS_BOLD, 11),
           fill=NAVY)


def art_market_rise(d, x, y, w, h, caption="KOSPI +3.9%"):
    """Dark market panel: rising green line, index chips."""
    d.rectangle([x, y, x + w, y + h], fill=NIGHT)
    for gy in range(1, 4):
        yy = y + h * gy / 4
        d.line([(x + 8, yy), (x + w - 8, yy)], fill=(60, 70, 90), width=1)
    pts = []
    n = 24
    for i in range(n + 1):
        px = x + 14 + (w - 28) * i / n
        py = y + h * 0.78 - (h * 0.58) * (i / n) ** 1.4
        pts.append((px, py))
    d.line(pts, fill=(60, 200, 120), width=3, joint="curve")
    d.rectangle([x + 26, y + 8, x + 58, y + 30], fill=(70, 80, 100),
                outline=AMBER, width=2)
    d.text((x + 32, y + 12), "▲", font=font(SANS_BOLD, 14), fill=AMBER)
    d.rectangle([x + w - 128, y + h - 24, x + w - 8, y + h - 8], fill=AMBER)
    d.text((x + w - 122, y + h - 23), caption, font=font(SANS_BOLD, 11),
           fill=(0, 0, 0))


def art_oil_barrel(d, x, y, w, h, caption="$96.19"):
    """Oil barrel with flame and price tag."""
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 214))
    bx, by, bw, bh = x + w * 0.30, y + h * 0.30, w * 0.34, h * 0.60
    d.rectangle([bx, by, bx + bw, by + bh], fill=(40, 40, 44))
    d.rectangle([bx, by + bh * 0.25, bx + bw, by + bh * 0.32],
                fill=(90, 90, 96))
    d.rectangle([bx, by + bh * 0.62, bx + bw, by + bh * 0.69],
                fill=(90, 90, 96))
    d.polygon([(bx + bw * 0.35, by), (bx + bw * 0.5, by - 22),
               (bx + bw * 0.65, by)], fill=(255, 170, 0))
    d.polygon([(bx + bw * 0.42, by), (bx + bw * 0.5, by - 12),
               (bx + bw * 0.58, by)], fill=AMBER)
    d.rounded_rectangle([x + w * 0.66, y + 6, x + w * 0.97, y + 34],
                        radius=3, fill=(255, 255, 255))
    d.text((x + w * 0.69, y + 11), caption,
           font=biggest_fit(d, caption, SANS_BOLD, 15, w * 0.26),
           fill=CRIMSON)


def art_drone_sky(d, x, y, w, h, caption="NATO SCRAMBLED"):
    """Baltic sky: one drone, two interceptors, radar sweep."""
    d.rectangle([x, y, x + w, y + h], fill=PALE_SKY)
    d.ellipse([x + w * 0.05, y + h * 0.10, x + w * 0.25, y + h * 0.22],
              fill=(255, 255, 255))
    d.ellipse([x + w * 0.18, y + h * 0.16, x + w * 0.38, y + h * 0.28],
              fill=(255, 255, 255))
    # drone centre
    px, py = x + w * 0.50, y + h * 0.40
    d.ellipse([px - 12, py - 4, px + 12, py + 4], fill=(40, 40, 40))
    d.line([(px - 20, py), (px + 20, py)], fill=(40, 40, 40), width=1)
    d.ellipse([px - 3, py + 5, px + 3, py + 11], fill=CRIMSON)
    # two jets converging
    for jx, jy, flip in [(0.18, 0.68, 1), (0.82, 0.68, -1)]:
        jx, jy = x + w * jx, y + h * jy
        d.polygon([(jx, jy - 12 * flip), (jx + 10, jy + 6),
                   (jx - 10, jy + 6)], fill=(90, 90, 96))
        d.line([(jx, jy + 6), (jx, jy + 18)], fill=(200, 200, 200), width=2)
    fnt = font(SANS_BOLD, 10)
    d.text((x + w - d.textlength(caption, font=fnt) - 8, y + 4), caption,
           font=fnt, fill=NAVY)


def art_big_waves(d, x, y, w, h, caption="95 PORTS SHUT"):
    """Pacific swell: three big waves over a harbour wall."""
    d.rectangle([x, y, x + w, y + h], fill=(200, 222, 234))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(52, 110, 150))
    for wy, wh, col in [(0.55, 0.10, (44, 108, 156)),
                        (0.38, 0.14, (30, 90, 140)),
                        (0.18, 0.16, (20, 70, 120))]:
        d.arc([x - w * 0.10, y + h * wy, x + w * 0.60, y + h * (wy + wh * 2)],
              180, 360, fill=col, width=8)
        d.arc([x + w * 0.45, y + h * (wy + 0.06),
               x + w * 1.10, y + h * (wy + 0.06 + wh * 2)],
              180, 360, fill=col, width=8)
    # small boat on the crest
    d.polygon([(x + w * 0.60, y + h * 0.52), (x + w * 0.76, y + h * 0.52),
               (x + w * 0.72, y + h * 0.62), (x + w * 0.64, y + h * 0.62)],
              fill=(40, 40, 44))
    d.line([(x + w * 0.68, y + h * 0.52), (x + w * 0.68, y + h * 0.40)],
           fill=(40, 40, 44), width=2)
    fnt = font(SANS_BOLD, 11)
    d.text((x + w - d.textlength(caption, font=fnt) - 8, y + 4), caption,
           font=fnt, fill=NAVY)


def art_defence_ship(d, x, y, w, h, caption="$350BN"):
    """Destroyer at sea with a jet overhead and a budget tag."""
    d.rectangle([x, y, x + w, y + h], fill=(213, 231, 240))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=OCEAN)
    d.rectangle([x, y + h * 0.66, x + w, y + h * 0.72],
                fill=(255, 255, 255))
    # hull and superstructure
    hy = y + h * 0.56
    d.polygon([(x + w * 0.08, hy), (x + w * 0.92, hy),
               (x + w * 0.84, hy + h * 0.12), (x + w * 0.16, hy + h * 0.12)],
              fill=(70, 78, 90))
    d.rectangle([x + w * 0.30, hy - h * 0.16, x + w * 0.55, hy],
                fill=(90, 98, 110))
    d.line([(x + w * 0.42, hy - h * 0.16), (x + w * 0.42, hy - h * 0.30)],
           fill=(70, 78, 90), width=3)
    d.ellipse([x + w * 0.40, hy - h * 0.34, x + w * 0.44, hy - h * 0.30],
              fill=CRIMSON)
    # jet overhead
    jx, jy = x + w * 0.72, y + h * 0.22
    d.polygon([(jx - 16, jy), (jx + 16, jy - 4), (jx + 10, jy + 4),
               (jx - 10, jy + 4)], fill=(60, 60, 66))
    d.line([(jx - 16, jy), (jx - 26, jy + 2)], fill=(200, 200, 200), width=2)
    d.rectangle([x + w * 0.70, y + 6, x + w * 0.97, y + 32], fill=NAVY)
    d.text((x + w * 0.73, y + 10), caption, font=font(SANS_BOLD, 13),
           fill=(255, 255, 255))


SCENES = {
    "drone_night": art_drone_night, "summit": art_summit_table,
    "parliament": art_parliament, "refinery": art_refinery,
    "gaza": art_gaza_blocks, "blackout": art_blackout_grid,
    "gdp": art_gdp_jump, "flags": art_two_flags,
    "market": art_market_rise, "oil": art_oil_barrel,
    "drone_sky": art_drone_sky, "waves": art_big_waves,
    "ship": art_defence_ship,
}


# ---------------------------------------------------------------- the stories
# Every item happened or was first reported on Friday 27 November 2026,
# checked against Reuters, AP, AFP, Al Jazeera, Bloomberg, the wires and
# the primary sources (see ../research-notes.md).
# Tags: OFFICIAL = an authority's own word; CONFIRMED = two or more major
# outlets; REPORTED = one outlet's reporting; CLAIM = one side's word.

FEATURES = [
    dict(n=1, scene="drone_night", place="KUWAIT · WAR", tag="REPORTED",
         head="Drone strike in Kuwait kills 2 Italian technicians",
         body=("Iran-blamed attack on a Gulf site; Tehran denies it and "
               "calls the strike \u201csuspicious\u201d."),
         why="WHY IT MATTERS: the Gulf war edges closer.",
         opts=dict(caption="2 KILLED")),
    dict(n=2, scene="summit", place="BRUSSELS · DIPLOMACY", tag="CONFIRMED",
         head="EU summit ends early with no budget or Ukraine deal",
         body=("\u20ac1.58tn budget and \u20ac45bn loan stall; leaders meet "
               "again 17\u201318 Dec."),
         why="WHY IT MATTERS: Ukraine funding hangs on December.",
         opts=dict(caption="NO DEAL")),
    dict(n=3, scene="parliament", place="WELLINGTON · POLITICS",
         tag="CONFIRMED",
         head="Hung parliament: coalition one seat short",
         body=("Final count 65/130; the Opportunity Party's 7 seats decide "
               "who governs."),
         why="WHY IT MATTERS: a fresh election is possible.",
         opts=dict(caption="65 / 130")),
]

CARDS = [
    dict(n=4, scene="refinery", place="JAZAN · WAR", tag="REPORTED",
         head="Coalition destroys 50 Houthi targets",
         body="1 Nepali worker killed in the Jazan strike.",
         opts=dict(caption="50 TARGETS")),
    dict(n=5, scene="gaza", place="GAZA CITY · WAR", tag="REPORTED",
         head="Israel warns it may displace 1m Gazans",
         body="Hamas weighs its response; 10 killed overnight.",
         opts=dict(caption="1M AT RISK")),
    dict(n=6, scene="blackout", place="KYIV · WAR", tag="REPORTED",
         head="Russia strikes Kyiv; new mass strike feared",
         body="7 wounded; Zelenskyy warns the power grid is the target.",
         opts=dict(caption="GRID DOWN")),
    dict(n=7, scene="gdp", place="WASHINGTON · POLITICS", tag="REPORTED",
         head="Trump demands probe into \u2018fake\u2019 GDP figures",
         body="Revision 3.4% \u2192 4.3% \u2018rigged\u2019, he says.",
         opts=dict(caption="3.4% \u2192 4.3%")),
    dict(n=8, scene="flags", place="WASHINGTON · DIPLOMACY", tag="REPORTED",
         head="Trump: Putin \u2018certainly can\u2019 come to Dec G20",
         body="Florida summit invite as peace talks stall.",
         opts=dict(caption="DEC G20")),
    dict(n=9, scene="market", place="TOKYO · MARKETS", tag="CONFIRMED",
         head="Asian shares rebound as Wall Street reopens",
         body="Nikkei +1.9%, Kospi +3.9%; S&P futures +1%.",
         opts=dict(caption="KOSPI +3.9%")),
    dict(n=10, scene="oil", place="OIL · ENERGY", tag="CONFIRMED",
         head="Brent $96 as Gulf attacks lift oil",
         body="Up ~4% on the week; first weekly gain in a month.",
         opts=dict(caption="$96.19")),
    dict(n=11, scene="drone_sky", place="RIGA · SECURITY", tag="REPORTED",
         head="Drone violates Latvian airspace; jets scrambled",
         body="Unidentified drone crosses the border; alert raised.",
         opts=dict(caption="NATO SCRAMBLED")),
    dict(n=12, scene="waves", place="LIMA · CLIMATE", tag="REPORTED",
         head="Anomalous waves close ~95 Peruvian ports",
         body="Swell peaks Fri\u2013Sat; El Ni\u00f1o warming blamed.",
         opts=dict(caption="95 PORTS SHUT")),
    dict(n=13, scene="ship", place="TOKYO · SECURITY", tag="REPORTED",
         head="Japan eyes $350bn five-year defence plan",
         body="Biggest build-up since WWII; Asahi reports the draft.",
         opts=dict(caption="$350BN")),
]

# (number, one-line story, tag) — C confirmed, R reported.
ALSO = [
    (14, "US \u00b7 Thanksgiving storm: 900,000 lose power; parade postponed", "R"),
    (15, "US \u00b7 Eagles\u2019 biggest Thanksgiving comeback, 39\u201338 over Cowboys", "C"),
    (16, "Buenos Aires \u00b7 Congress bars central bank from printing money", "C"),
    (17, "Caracas \u00b7 US pushed Venezuela, Iraq to consider leaving OPEC", "R"),
    (18, "Caracas \u00b7 Parliament moves to repeal Bol\u00edvar law", "R"),
    (19, "Ottawa \u00b7 Top court to rule on Quebec\u2019s Bill 21 today", "C"),
    (20, "Bekaa \u00b7 Israeli strikes continue overnight into Friday", "R"),
    (21, "Doha \u00b7 Trump: US has \u2018victory at hand\u2019 in Iran war", "R"),
    (22, "Ankara \u00b7 Erdogan ratifies Mecca defence pact", "C"),
    (23, "Canberra \u00b7 Australia sanctions 2 alleged IRGC proxies", "C"),
    (24, "Taipei \u00b7 China tests new Taiwan landing tactics in drills", "R"),
    (25, "Tokyo \u00b7 Senkaku ship standoff; China protests", "R"),
    (26, "Seoul \u00b7 South Korea repatriates 6 North Koreans", "C"),
    (27, "Bogor \u00b7 All 13 dead gold miners identified; 13 still missing", "C"),
    (28, "Naypyidaw \u00b7 Leader rejects \u2018inappropriate\u2019 ICJ ruling parts", "R"),
    (29, "Dhaka \u00b7 Minister: Hasina will not return in December", "R"),
    (30, "New Delhi \u00b7 India hosts 25th IORA ministers\u2019 meeting", "C"),
    (31, "Mumbai \u00b7 Sensex drops 700+ points, Nifty below 25,700", "C"),
    (32, "Beijing \u00b7 China industrial profits jump 20.1% in October", "C"),
    (33, "Shenzhen \u00b7 Huawei readies HBM chip to rival Samsung, SK Hynix", "R"),
    (34, "Seoul \u00b7 South Korea opens formal probe into Apple over AI ads", "R"),
    (35, "Zurich \u00b7 FIFA cyberattack details emerge; 12GB claimed stolen", "R"),
    (36, "Christchurch \u00b7 NZ 246/5 on day one of Test vs India", "C"),
    (37, "Doha \u00b7 Sri Lanka A chase 318 to reach Asia Cup final", "C"),
    (38, "US \u00b7 Black Friday: record $12.9bn online spending forecast", "C"),
    (39, "Tokyo \u00b7 Japan Tobacco +2% on Imperial Brands takeover talk", "R"),
    (40, "Lagos \u00b7 Six burnt to death, 12 hurt in road accident", "C"),
    (41, "Nairobi \u00b7 Electoral body rejects rules for 94 parties", "C"),
    (42, "Pretoria \u00b7 Record 17.76m-tonne maize harvest projected", "C"),
    (43, "Addis Ababa \u00b7 Ethiopia nears $1bn debt restructuring", "R"),
    (44, "Maputo \u00b7 Debt deal with China cuts debt-service $196.4m", "C"),
    (45, "Bunia \u00b7 Ebola responders forced out by fighting", "R"),
    (46, "Hong Kong \u00b7 First anniversary of Wang Fuk Court fire", "C"),
    (47, "Khartoum \u00b7 Army captures al-Mazroub, RSF\u2019s key stronghold", "C"),
    (48, "Stockholm \u00b7 Sweden gives $52m+ energy aid to Ukraine", "C"),
    (49, "Geneva \u00b7 World maritime trade to stagnate in 2026, UN says", "C"),
    (50, "Bougainville \u00b7 Voters go to polls; independence question looms", "C"),
]

REGION_BAR = [
    ("N. AMERICA", 6), ("EUROPE", 4), ("MIDDLE EAST", 6),
    ("N. AFRICA", 1), ("SUB-SAHARAN AFRICA", 6), ("SOUTH ASIA", 5),
    ("EAST & SE ASIA", 11), ("OCEANIA", 3), ("GLOBAL", 4),
    ("LATIN AMERICA", 4),
]

FIELDS_BAR = (
    "20 FIELDS \u2014 War 6 \u00b7 Diplomacy 7 \u00b7 Politics 5 \u00b7 Security 4 \u00b7 "
    "Economy 3 \u00b7 Sport 3 \u00b7 Justice 3 \u00b7 Markets 2 \u00b7 Energy 2 \u00b7 "
    "AI 2 \u00b7 Business 2 \u00b7 Finance 2 \u00b7 8 more, 1 each: Climate, "
    "Weather, Cyber, Disaster, Health, Protest, Aid, Trade"
)

TIMELINE = (
    "THE DAY IN UTC \u00b7 00:11 Argentina bars money printing \u00b7 00:30 "
    "Latvia drone incursion \u00b7 01:00 NZ hung parliament \u00b7 01:40 Brent "
    "$96.19 \u00b7 03:42 Sudan army takes al-Mazroub \u00b7 04:48 Trump demands "
    "GDP probe"
)

STATS = [
    ("$96.19", "Brent crude, up ~4% on the week"),
    ("65/130", "NZ coalition seats, one short of a majority"),
    ("+3.9%", "Kospi jump as Asian shares rebound"),
    ("$12.9bn", "Black Friday online spending forecast"),
    ("50", "Houthi targets hit by the Saudi-led coalition"),
    ("20.1%", "China industrial profit jump in October"),
]

DATE_CHECK = (
    "DATE CHECK \u2014 Every story above happened or was first reported on "
    "Friday 27 November 2026. Left out, not 27 November: Cairo tanker fire, "
    "31 killed (Wed 25) \u00b7 Lula picks Trabuco as finance minister (Thu 26) "
    "\u00b7 Mexico seeks SpaceX talks (Thu 26) \u00b7 DR Congo Ebola passes "
    "12,000 cases (Thu 26) \u00b7 EU picks de Cos as next ECB chief (Thu 26) "
    "\u00b7 Canada Bill 21 outcome \u2014 ruling due 09:45 ET, after this page "
    "was drawn."
)

# Coarse continent outlines (lon, lat), drawn from a blank atlas.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-122, 71), (-105, 70), (-95, 69), (-85, 66),
     (-75, 62), (-65, 60), (-55, 47), (-70, 42), (-76, 35), (-81, 26),
     (-84, 30), (-90, 21), (-97, 16), (-104, 20), (-112, 24), (-117, 32),
     (-125, 40), (-124, 48), (-135, 58), (-152, 58), (-165, 60)],
    [(-79, 9), (-77, 4), (-70, 10), (-60, 8), (-51, 4), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-66, -47), (-70, -54),
     (-73, -44), (-73, -30), (-72, -18), (-77, -8), (-81, 0)],
    [(-18, 15), (-10, 31), (-2, 36), (10, 37), (20, 32), (30, 31),
     (35, 28), (43, 12), (48, 11), (51, 0), (40, -11), (35, -18),
     (28, -33), (18, -35), (13, -17), (9, 4), (-8, 5), (-17, 15)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (2, 51), (7, 54), (10, 57),
     (18, 56), (21, 55), (24, 59), (30, 60), (32, 70), (44, 68), (52, 69),
     (55, 60), (48, 55), (40, 52), (35, 48), (30, 46), (28, 44), (23, 40),
     (19, 42), (12, 44), (7, 44), (3, 43), (-2, 37), (-9, 37)],
    [(42, 68), (55, 69), (68, 70), (80, 73), (100, 77), (120, 73),
     (140, 72), (160, 70), (178, 66), (170, 60), (162, 56), (158, 52),
     (142, 46), (140, 38), (132, 35), (127, 40), (122, 32), (110, 20),
     (105, 10), (100, 8), (95, 15), (90, 22), (85, 20), (80, 8),
     (76, 8), (72, 20), (66, 25), (60, 25), (54, 26), (50, 29), (48, 30),
     (44, 29), (42, 33), (38, 36), (35, 36)],
    [(114, -22), (114, -31), (120, -34), (130, -32), (140, -38),
     (150, -37), (153, -27), (146, -19), (142, -11), (136, -12),
     (131, -13), (126, -14), (122, -17), (114, -21)],
]
# (lon, lat, story number) pins for the 13 illustrated stories.
PINS = [
    (47.5, 29.3, 1), (4.4, 50.9, 2), (174.8, -41.3, 3), (42.6, 16.9, 4),
    (34.5, 31.5, 5), (30.5, 50.5, 6), (-77.0, 38.9, 7), (-81.0, 27.0, 8),
    (127.0, 37.5, 9), (0.5, 58.0, 10), (24.1, 56.9, 11), (-77.0, -12.0, 12),
    (139.7, 35.7, 13),
]

CARD_REGION = {
    4: "MIDDLE EAST", 5: "MIDDLE EAST", 6: "EUROPE",
    7: "N. AMERICA", 8: "N. AMERICA", 9: "GLOBAL",
    10: "GLOBAL", 11: "EUROPE", 12: "LATIN AMERICA",
    13: "EAST & SE ASIA",
}

EDGE = 22
CONTENT = SIDE - 2 * EDGE  # 980


# ---------------------------------------------------------------- layout

def paint_top_strip(d):
    d.rectangle([0, 0, SIDE, 26], fill=NAVY)
    d.text((EDGE, 5), "THE WORLD IN ONE DAY", font=font(SANS_BOLD, 13),
           fill=(255, 255, 255))
    right = ("50 STORIES \u00b7 10 REGIONS \u00b7 20 FIELDS \u00b7 ALL FIRST "
             "REPORTED FRIDAY 27 NOVEMBER 2026")
    fnt = font(SANS_BOLD, 10)
    d.text((SIDE - EDGE - d.textlength(right, font=fnt), 7), right,
           font=fnt, fill=AMBER)


def paint_region_pills(d, y):
    size = 11
    while size >= 9:
        fnt = font(SANS_BOLD, size)
        widths = [int(d.textlength(f"{name} {n}", font=fnt)) + 16
                  for name, n in REGION_BAR]
        if sum(widths) + 6 * (len(widths) - 1) <= CONTENT:
            break
        size -= 1
    x = EDGE
    for (name, n), w in zip(REGION_BAR, widths):
        d.rounded_rectangle([x, y, x + w, y + 20], radius=3,
                            fill=REGION_TINT[name])
        label = f"{name} {n}"
        d.text((x + (w - d.textlength(label, font=fnt)) / 2, y + 4), label,
               font=fnt, fill=(255, 255, 255))
        x += w + 6


def paint_stat_cells(d, y):
    cell = CONTENT // 6
    for i, (num, label) in enumerate(STATS):
        x = EDGE + i * cell
        if i:
            d.line([(x - 3, y + 2), (x - 3, y + 42)], fill=PALE, width=1)
        d.text((x, y), num, font=font(SERIF_BOLD, 22),
               fill=CRIMSON if i % 2 == 0 else NAVY)
        draw_block(d, x, y + 26, label, font(SANS_PLAIN, 10), cell - 8,
                   fill=MUTED, leading=1.1, max_lines=2)


def paint_feature(d, fx, fy, feat):
    fw = 320
    SCENES[feat["scene"]](d, fx, fy, fw, 100, **feat.get("opts", {}))
    number_dot(d, fx + 12, fy + 12, feat["n"], r=11)
    y = fy + 104
    d.text((fx, y + 2), feat["place"], font=font(SANS_BOLD, 10), fill=NAVY)
    label_tag(d, fx + fw - 78, y, feat["tag"], TAG_TINT[feat["tag"]])
    y += 18
    y = draw_block(d, fx, y, feat["head"], font(SERIF_BOLD, 22), fw,
                   leading=1.15, max_lines=3)
    y += 2
    y = draw_block(d, fx, y, feat["body"], font(SANS_PLAIN, 11), fw,
                   leading=1.25, max_lines=3)
    y += 3
    draw_block(d, fx, y, feat["why"], font(SERIF_ITALIC, 11), fw,
               fill=CRIMSON, leading=1.15, max_lines=1)


def paint_card(d, cx, cy, card):
    cw, ch = 189, 92
    SCENES[card["scene"]](d, cx, cy, cw, 36, **card.get("opts", {}))
    number_dot(d, cx + 11, cy + 11, card["n"], r=10)
    y = cy + 38
    d.text((cx, y + 1), card["place"], font=font(SANS_BOLD, 9),
           fill=REGION_TINT[CARD_REGION[card["n"]]])
    label_tag(d, cx + cw - 58, y, card["tag"], TAG_TINT[card["tag"]], px=8)
    y += 14
    y = draw_block(d, cx, y, card["head"], font(SANS_BOLD, 12), cw,
                   leading=1.15, max_lines=2)
    draw_block(d, cx, y + 1, card["body"], font(SANS_PLAIN, 9), cw,
               leading=1.2, max_lines=1)


def paint_world_map(d, mx, my, mw, mh):
    """World map with numbered pins for the 13 illustrated stories."""
    d.rectangle([mx, my, mx + mw, my + mh], fill=(226, 234, 238))
    s = min((mw - 8) / 360.0, (mh - 8) / 135.0)
    ox = mx + (mw - 360 * s) / 2
    oy = my + (mh - 135 * s) / 2 + 8 * s

    def xy(lon, lat):
        return ox + (lon + 180) * s, oy + (80 - lat) * s

    for ring in CONTINENTS:
        pts = [xy(lon, lat) for lon, lat in ring]
        d.polygon(pts, fill=(198, 192, 178), outline=(150, 144, 132))
    for lon, lat, n in PINS:
        px, py = xy(lon, lat)
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=CRIMSON,
                  outline=(255, 255, 255), width=1)
        fnt = font(SANS_BOLD, 9)
        t = str(n)
        d.text((px - d.textlength(t, font=fnt) / 2, py - 5), t, font=fnt,
               fill=(255, 255, 255))


def paint_more_list(d, lx, ly, lw):
    d.text((lx, ly), "ALSO ON FRIDAY 27 NOVEMBER \u2014 37 MORE STORIES",
           font=font(SANS_BOLD, 12), fill=INK)
    fnt = font(SANS_PLAIN, 9)
    right = "C CONFIRMED \u00b7 R REPORTED"
    d.text((lx + lw - d.textlength(right, font=fnt), ly + 2), right,
           font=fnt, fill=MUTED)
    col_w = (lw - 10) // 2
    fnt = font(SANS_PLAIN, 9)
    fnt_b = font(SANS_BOLD, 9)
    half = 19
    for col in range(2):
        items = ALSO[col * half:(col + 1) * half]
        x = lx + col * (col_w + 10)
        y = ly + 16
        for n, text, tag in items:
            num = f"{n} "
            d.text((x, y), num, font=fnt_b, fill=CRIMSON)
            nx = x + d.textlength(num, font=fnt_b)
            line = f"{text} [{tag}]"
            draw_single(d, nx, y, line, fnt, x + col_w - nx, fill=INK)
            y += 11.5


def build():
    img = Image.new("RGB", (SIDE, SIDE), PAPER)
    d = ImageDraw.Draw(img)

    paint_top_strip(d)
    # masthead
    draw_single(d, EDGE, 30, "Friday 27 November 2026",
                font(SERIF_BOLD, 58), CONTENT, fill=NAVY)
    # red italic sub-headline
    draw_single(d, EDGE, 98,
                "Kuwait drone strike kills 2 \u00b7 EU summit ends with no "
                "deal \u00b7 Hung parliament in New Zealand",
                font(SERIF_ITALIC, 19), CONTENT, fill=CRIMSON)
    paint_region_pills(d, 124)
    # fields line
    draw_single(d, EDGE, 149, FIELDS_BAR, font(SANS_PLAIN, 10), CONTENT,
                fill=MUTED)
    # UTC timeline
    d.rectangle([EDGE, 168, EDGE + CONTENT, 186], fill=NAVY)
    fnt = biggest_fit(d, TIMELINE, SANS_BOLD, 11, CONTENT - 16)
    d.text(((SIDE - d.textlength(TIMELINE, font=fnt)) / 2, 171), TIMELINE,
           font=fnt, fill=(255, 255, 255))
    # stat strip
    paint_stat_cells(d, 190)
    d.line([(EDGE, 240), (EDGE + CONTENT, 240)], fill=INK, width=2)

    # three features
    for i, feat in enumerate(FEATURES):
        paint_feature(d, EDGE + i * 330, 246, feat)
    d.line([(EDGE, 508), (EDGE + CONTENT, 508)], fill=PALE, width=1)

    # ten cards, two rows of five
    for row in range(2):
        for col in range(5):
            card = CARDS[row * 5 + col]
            paint_card(d, EDGE + col * 197, 514 + row * 98, card)
    d.line([(EDGE, 704), (EDGE + CONTENT, 704)], fill=PALE, width=1)

    # bottom: map + numbered list
    d.text((EDGE, 710), "THE WORLD \u2014 13 BIG STORIES PINNED",
           font=font(SANS_BOLD, 12), fill=INK)
    paint_world_map(d, EDGE, 728, 300, 168)
    d.text((EDGE, 902), "Every pin is a story drawn above.",
           font=font(SANS_PLAIN, 9), fill=MUTED)
    paint_more_list(d, EDGE + 320, 710, CONTENT - 320)

    # date check + footer
    y = draw_block(d, EDGE, 952, DATE_CHECK, font(SANS_PLAIN, 10), CONTENT,
                   fill=MUTED, leading=1.3, max_lines=3)
    foot = ("Sources: Reuters, AP, AFP, Al Jazeera, Bloomberg, Yonhap, "
            "Xinhua, Haaretz, France24, Moneycontrol, The Hindu. Original "
            "drawings; no photographs.")
    d.text((EDGE, y + 4), foot, font=font(SANS_PLAIN, 10), fill=MUTED)
    d.line([(EDGE, 1012), (EDGE + CONTENT, 1012)], fill=NAVY, width=3)

    img.save(ROOT / "entry.png", format="PNG", optimize=True)


if __name__ == "__main__":
    build()
