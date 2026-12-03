#!/usr/bin/env python3
"""Render the news-image-20261203 front page (1024x1024) with PIL.

Build-time renderer only: the entrypoint main.py copies the rendered
entry.png to /output. Run: python3 draw.py  -> writes entry.png here.
Stories (all verified against live primary sources on 3 Dec 2026):
  1. Russian strikes on Ukraine, Wed 2 Dec (BBC/Reuters, updated 3 Dec):
     at least 24 killed, German embassy in Kyiv damaged, 90+ hurt.
  2. Kim Jong Un's state visit to China (AP/Reuters/CNN): first by a
     North Korean leader since 1982; Tianjin tour reported Thu 3 Dec.
  3. Riyadh: loud boom + smoke in Olaya district, Thu 3 Dec (Reuters);
     cause unclear.
  4. Migrant boat from Senegal: 100+ feared dead off Mauritania (IOM,
     2 Dec); toll may rise.
  5. OpenAI countersues Apple (filed Fri 27 Nov, reported 1 Dec):
     trade-secrets countersuit seeking $1bn+ damages.
Everything is drawn programmatically; no external images.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
BG = (246, 244, 239)
NAVY = (16, 41, 75)
INK = (18, 28, 43)
SLATE = (52, 66, 84)
GOLD = (201, 162, 39)

FONT_DIR = "/usr/share/fonts/truetype/noto"
FALLBACK_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    for d in (FONT_DIR, FALLBACK_DIR):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


BLACK = "NotoSans-CondensedBlack.ttf"
CBOLD = "NotoSans-CondensedBold.ttf"
BOLD = "NotoSans-Bold.ttf"
REG = "NotoSans-Regular.ttf"


def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, text, f, max_w):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, f, max_w, max_lines, min_size, start_size):
    """Shrink font until wrapped text fits max_w and max_lines."""
    size = start_size
    while size > min_size:
        ff = font(f, size)
        lines = wrap(draw, text, ff, max_w)
        if len(lines) <= max_lines and all(
            text_w(draw, ln, ff) <= max_w for ln in lines
        ):
            return ff, lines
        size -= 2
    ff = font(f, size)
    return ff, wrap(draw, text, ff, max_w)[:max_lines]


def draw_block(draw, x, y, max_w, text, fname, start, color, leading, max_lines=3):
    ff, lines = fit_lines(draw, text, fname, max_w, max_lines, 14, start)
    for ln in lines:
        draw.text((x, y), ln, font=ff, fill=color)
        y += int(ff.size * leading)
    return y


def starburst(draw, cx, cy, r_out, r_in, n, fill, outline=None):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / n - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill, outline=outline)


def puff(draw, cx, cy, r, fill):
    for dx, dy, rr in ((-r, r // 3, r), (0, -r // 3, int(r * 1.15)),
                       (r, r // 3, r), (-r // 2, -r // 2, int(r * 0.8)),
                       (r // 2, -r // 2, int(r * 0.8))):
        draw.ellipse((cx + dx - rr, cy + dy - rr, cx + dx + rr, cy + dy + rr),
                     fill=fill)


# ---------------------------------------------------------------- canvas
img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- masthead
d.rounded_rectangle((24, 24, 1000, 168), radius=10, fill=NAVY)
f_mast = font(BLACK, 96)
t = "WORLD NEWS"
d.text(((W - text_w(d, t, f_mast)) / 2, 36), t, font=f_mast, fill=(255, 255, 255))
f_date = font(CBOLD, 34)
t = "T H U R S D A Y   3   D E C E M B E R   2 0 2 6"
d.text(((W - text_w(d, t, f_date)) / 2, 128), t, font=f_date, fill=(255, 214, 120))
d.line((24, 176, 1000, 176), fill=GOLD, width=4)

# ---------------------------------------------------------------- lead panel: Ukraine
d.rounded_rectangle((24, 188, 1000, 464), radius=14, fill=(188, 211, 234))
# illustration: skyline + blast + German flag
bx0, by0, bx1, by1 = 48, 212, 330, 440
# blast
starburst(d, 150, 268, 62, 30, 12, fill=(255, 176, 32), outline=(214, 110, 0))
starburst(d, 150, 268, 34, 16, 12, fill=(255, 226, 120))
# smoke
puff(d, 235, 252, 20, (120, 128, 140))
puff(d, 265, 288, 16, (140, 148, 158))
# skyline silhouettes
for x0, w, h in ((56, 52, 96), (116, 44, 128), (168, 58, 84),
                 (234, 46, 118), (288, 36, 72)):
    d.rectangle((x0, by1 - h, x0 + w, by1), fill=(38, 54, 78))
    for wy in range(by1 - h + 12, by1 - 8, 18):
        for wx in range(x0 + 8, x0 + w - 6, 16):
            d.rectangle((wx, wy, wx + 6, wy + 8), fill=(255, 214, 120))
# German flag on the right-hand tall block (kept clear of the blast)
d.rectangle((250, by1 - 118 - 34, 252, by1 - 118), fill=(40, 40, 40))
for i, c in enumerate(((0, 0, 0), (221, 0, 0), (255, 206, 0))):
    d.rectangle((252, by1 - 118 - 34 + i * 11, 288, by1 - 118 - 34 + (i + 1) * 11),
                fill=c)
d.rectangle((252, by1 - 118 - 34, 288, by1 - 118), outline=(40, 40, 40))
# lead text
tx = 356
d.text((tx, 206), "E U R O P E  ·  W A R  I N  U K R A I N E",
       font=font(BOLD, 17), fill=(150, 40, 30))
y = draw_block(d, tx, 232, 620, "DEADLY RUSSIAN STRIKES HIT UKRAINE",
               CBOLD, 62, NAVY, 0.98, max_lines=2)
draw_block(d, tx, y + 14, 620,
           "At least 24 killed across Ukraine; German embassy in Kyiv "
           "damaged, 90+ hurt",
           REG, 27, SLATE, 1.15, max_lines=3)

# ---------------------------------------------------------------- panels
PANELS = [
    # (x0, y0, fill, kicker, kicker_color, headline, sub, draw_fn)
    (24, 480, (246, 215, 210), "A S I A", (150, 40, 30),
     "KIM'S STATE VISIT TO CHINA",
     "First by a N. Korean leader since 1982; Tianjin tour on day 3",
     "train"),
    (520, 480, (247, 227, 192), "M I D D L E  E A S T", (146, 96, 20),
     "LOUD BOOM ROCKS RIYADH",
     "Smoke over the Olaya district; cause still unclear",
     "riyadh"),
    (24, 748, (207, 227, 238), "A F R I C A", (20, 80, 120),
     "100+ FEARED DEAD AT SEA",
     "Senegal migrant boat lost off Mauritania; toll may rise",
     "boat"),
    (520, 748, (221, 216, 238), "T E C H", (70, 50, 130),
     "OPENAI HITS BACK AT APPLE",
     "Trade-secrets countersuit seeks $1bn+ in damages",
     "tech"),
]


def draw_train(ix, iy):
    # armoured train, side view, on rails
    d.rounded_rectangle((ix, iy + 52, ix + 148, iy + 118), radius=10,
                        fill=(20, 77, 46))
    d.rectangle((ix, iy + 52, ix + 148, iy + 66), fill=(16, 60, 36))
    for i in range(3):
        d.rounded_rectangle((ix + 14 + i * 46, iy + 74, ix + 48 + i * 46, iy + 100),
                            radius=4, fill=(190, 220, 235))
    d.ellipse((ix + 128, iy + 84, ix + 142, iy + 98), fill=(255, 240, 160))
    for i in range(3):
        d.ellipse((ix + 22 + i * 48, iy + 118, ix + 42 + i * 48, iy + 138),
                  fill=(30, 30, 30))
    d.line((ix - 6, iy + 142, ix + 154, iy + 142), fill=(90, 90, 90), width=4)
    # two small flags above the train
    d.line((ix + 20, iy + 8, ix + 20, iy + 52), fill=(60, 60, 60), width=3)
    d.rectangle((ix + 20, iy + 8, ix + 56, iy + 32), fill=(222, 41, 16))
    d.ellipse((ix + 26, iy + 14, ix + 34, iy + 22), fill=(255, 222, 0))
    d.line((ix + 96, iy + 8, ix + 96, iy + 52), fill=(60, 60, 60), width=3)
    d.rectangle((ix + 96, iy + 8, ix + 132, iy + 32), fill=(255, 255, 255),
                outline=(60, 60, 60))
    d.rectangle((ix + 96, iy + 8, ix + 132, iy + 16), fill=(0, 66, 166))
    d.rectangle((ix + 96, iy + 24, ix + 132, iy + 32), fill=(0, 66, 166))


def draw_riyadh(ix, iy):
    # skyline with a tall tower, smoke plume rising
    for x0, w, h in ((ix, 30, 84), (ix + 34, 26, 108), (ix + 100, 34, 92),
                     (ix + 138, 22, 70)):
        d.rectangle((x0, iy + 140 - h, x0 + w, iy + 140), fill=(120, 96, 66))
    # tall tower
    d.rectangle((ix + 62, iy + 8, ix + 96, iy + 140), fill=(96, 76, 52))
    # glow at the tower base, then smoke rising above it
    d.ellipse((ix + 62, iy + 122, ix + 96, iy + 140), fill=(255, 140, 40))
    d.ellipse((ix + 70, iy + 128, ix + 88, iy + 140), fill=(255, 200, 60))
    puff(d, ix + 79, iy + 62, 15, (150, 150, 150))
    puff(d, ix + 92, iy + 40, 12, (170, 170, 170))
    puff(d, ix + 66, iy + 36, 11, (185, 185, 185))


def draw_boat(ix, iy):
    # waves
    for yy in (iy + 118, iy + 132):
        for k in range(4):
            x0 = ix + k * 40
            d.arc((x0, yy, x0 + 40, yy + 22), 180, 360, fill=(40, 110, 160),
                  width=5)
    # hull, tilted
    d.polygon([(ix + 18, iy + 96), (ix + 132, iy + 84), (ix + 122, iy + 112),
               (ix + 30, iy + 118)], fill=(120, 72, 32))
    d.line((ix + 74, iy + 30, ix + 74, iy + 92), fill=(60, 40, 20), width=4)
    d.polygon([(ix + 74, iy + 32), (ix + 108, iy + 88), (ix + 74, iy + 88)],
              fill=(240, 240, 240), outline=(150, 150, 150))
    # lifebuoy
    d.ellipse((ix + 112, iy + 8, ix + 142, iy + 38), outline=(230, 90, 30),
              width=7)
    d.ellipse((ix + 122, iy + 18, ix + 132, iy + 28), outline=(230, 90, 30),
              width=3)


def draw_tech(ix, iy):
    # apple (red) vs AI chip, facing off
    d.ellipse((ix + 8, iy + 52, ix + 62, iy + 108), fill=(214, 48, 49))
    d.ellipse((ix + 30, iy + 44, ix + 66, iy + 100), fill=(214, 48, 49))
    d.ellipse((ix + 52, iy + 62, ix + 74, iy + 92), fill=(221, 216, 238))
    d.polygon([(ix + 44, iy + 44), (ix + 58, iy + 28), (ix + 66, iy + 42),
               (ix + 50, iy + 52)], fill=(46, 160, 67))
    d.line((ix + 44, iy + 48, ix + 40, iy + 30), fill=(120, 72, 32), width=4)
    # chip
    d.rounded_rectangle((ix + 92, iy + 48, ix + 148, iy + 104), radius=10,
                        fill=(38, 48, 66))
    for px in (ix + 100, ix + 118, ix + 136):
        d.line((px, iy + 40, px, iy + 48), fill=(120, 130, 150), width=3)
        d.line((px, iy + 104, px, iy + 112), fill=(120, 130, 150), width=3)
    f_ai = font(BOLD, 26)
    d.text((ix + 104, iy + 64), "AI", font=f_ai, fill=(255, 255, 255))
    f_vs = font(BLACK, 22)
    d.text((ix + 62, iy + 118), "VS", font=f_vs, fill=(150, 40, 30))


DRAW_FN = {"train": draw_train, "riyadh": draw_riyadh,
           "boat": draw_boat, "tech": draw_tech}

for (x0, y0, fill, kicker, kcol, head, sub, kind) in PANELS:
    d.rounded_rectangle((x0, y0, x0 + 480, y0 + 248), radius=14, fill=fill)
    DRAW_FN[kind](x0 + 16, y0 + 52)
    tx = x0 + 180
    d.text((tx, y0 + 18), kicker, font=font(BOLD, 15), fill=kcol)
    y = draw_block(d, tx, y0 + 44, 480 - 180 - 20, head, CBOLD, 37, INK, 1.0,
                   max_lines=2)
    draw_block(d, tx, y + 10, 480 - 180 - 20, sub, REG, 20, SLATE, 1.15,
               max_lines=3)

# ---------------------------------------------------------------- footer
f_src = font(REG, 14)
t = "Sources: BBC · Reuters · AP · IOM · UN News — stories as reported on 3 December 2026"
d.text(((W - text_w(d, t, f_src)) / 2, 1006), t, font=f_src, fill=(110, 110, 105))

img.save("entry.png", optimize=True)
print("saved entry.png", os.path.getsize("entry.png"), "bytes")
