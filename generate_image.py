#!/usr/bin/env python3
"""Original artwork generator for the 4 December 2026 news-image entry.

Draws a one-page newspaper-style summary of the verified world news of
Friday 4 December 2026 with Pillow primitives only (no downloaded art,
no network). Run once at build time; the produced entry.png is committed
and main.py copies it to /output/entry.png deterministically.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 241, 227)
INK = (18, 18, 20)
RED = (164, 32, 28)
BLUE = (28, 62, 120)
TEAL = (16, 105, 105)
GOLD = (176, 124, 22)
GREY = (92, 88, 80)
LIGHT = (238, 229, 205)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def f(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, font, width, fill=INK, leading=6):
    for line in wrap(draw, text, font, width):
        draw.text((x, y), line, font=font, fill=fill)
        y += font.size + leading
    return y


def panel(draw, box, kicker, kicker_color, headline, body, head_size=27, body_size=20):
    x0, y0, x1, y1 = box
    draw.rectangle(box, outline=INK, width=2)
    draw.rectangle((x0, y0, x1, y0 + 30), fill=kicker_color)
    draw.text((x0 + 10, y0 + 5), kicker, font=f(SANS_B, 19), fill=(255, 255, 255))
    y = text_block(draw, x0 + 12, y0 + 42, headline, f(SERIF_B, head_size), x1 - x0 - 24, leading=4)
    # Auto-fit: shrink the body font until every line sits inside the panel.
    size = 18
    while size > 12:
        lines = wrap(draw, body, f(SANS, size), x1 - x0 - 24)
        if y + 6 + len(lines) * (size + 4) <= y1 - 4:
            break
        size -= 1
    text_block(draw, x0 + 12, y + 6, body, f(SANS, size), x1 - x0 - 24, leading=4)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# Frame + masthead
d.rectangle((14, 14, W - 14, H - 14), outline=INK, width=4)
d.rectangle((22, 22, W - 22, H - 22), outline=INK, width=1)
d.text((512, 34), "FRIDAY  •  4 DECEMBER 2026", font=f(SANS_B, 33), fill=RED, anchor="ma")
d.text((512, 76), "THE WORLD IN ONE IMAGE", font=f(SERIF_B, 55), fill=INK, anchor="ma")
d.line((40, 148, W - 40, 148), fill=INK, width=3)
d.text((512, 156), "The day's biggest stories — war, a homecoming, chips, climate, money and the stars",
         font=f(SANS, 20), fill=GREY, anchor="ma")

# ---- Lead story: Kyiv (left, tall) ----
lx0, ly0, lx1, ly1 = 40, 196, 640, 530
d.rectangle((lx0, ly0, lx1, ly1), outline=INK, width=3)
d.rectangle((lx0, ly0, lx1, ly0 + 34), fill=RED)
d.text((lx0 + 12, ly0 + 6), "LEAD STORY  •  UKRAINE", font=f(SANS_B, 21), fill=(255, 255, 255))
y = text_block(d, lx0 + 14, ly0 + 46, "Kyiv mall hit on third day of strikes",
               f(SERIF_B, 34), lx1 - lx0 - 28, leading=4)
# Illustration: skyline, mall, smoke, mourning candles (original vector drawing)
iy0 = y + 10
d.rectangle((lx0 + 14, iy0, lx1 - 14, iy0 + 118), fill=(205, 216, 228))
for bx, bw, bh in [(70, 46, 62), (126, 34, 84), (452, 40, 70), (502, 52, 54)]:
    d.rectangle((bx, iy0 + 118 - bh, bx + bw, iy0 + 118), fill=(90, 100, 112))
# mall building with broken roof
d.polygon([(210, iy0 + 62), (330, iy0 + 30), (352, iy0 + 52), (392, iy0 + 38), (470, iy0 + 62),
           (470, iy0 + 118), (210, iy0 + 118)], fill=(232, 226, 210), outline=INK)
d.line((330, iy0 + 30, 356, iy0 + 64), fill=RED, width=5)
d.line((392, iy0 + 38, 372, iy0 + 66), fill=RED, width=5)
for wx in range(228, 460, 38):
    d.rectangle((wx, iy0 + 82, wx + 22, iy0 + 102), fill=(120, 150, 180))
# smoke
for cx, cy, r in [(368, iy0 + 22, 17), (392, iy0 + 12, 22), (420, iy0 + 16, 15)]:
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(105, 105, 105))
# candles row
for i, cx in enumerate(range(96, 600, 42)):
    d.rectangle((cx, iy0 + 106, cx + 6, iy0 + 118), fill=(240, 240, 235))
    d.ellipse((cx, iy0 + 98, cx + 6, iy0 + 107), fill=(245, 166, 35))
text_block(d, lx0 + 14, iy0 + 128,
           "A Russian missile hit the Oasis mall in Obolon — a third straight day of "
           "daytime attacks. 4 killed at the mall, 33 in three days; Berlin pledged "
           "more air-defence missiles.",
           f(SANS, 19), lx1 - lx0 - 28, leading=4)

# ---- Right column top: Venezuela ----
panel(d, (656, 196, 984, 356), "AMERICAS  •  VENEZUELA", BLUE,
      "González returns home from exile",
      "Back after two years in Spain, greeted by crowds chanting "
      "\"elections now\".",
      head_size=25, body_size=19)

# ---- Right column bottom: Nvidia ----
panel(d, (656, 372, 984, 530), "TECH  •  UNITED STATES", TEAL,
      "Nvidia chief admits chip smuggling",
      "Jensen Huang faced three hours of Senate questioning on "
      "Thursday.",
      head_size=25, body_size=19)

# ---- Bottom grid, row 1 ----
panel(d, (40, 546, 352, 730), "CLIMATE", GOLD,
      "Strongest El Niño on record",
      "Strongest since 1950, peaking within weeks; 49m more face "
      "food insecurity by 2027.",
      head_size=24, body_size=19)
panel(d, (368, 546, 656, 730), "MIDDLE EAST  •  GAZA", RED,
      "500-strong force for Gaza",
      "About 500 international troops could deploy to Gaza within "
      "60 days.",
      head_size=24, body_size=19)
panel(d, (672, 546, 984, 730), "ASIA  •  INDIA & KOREA", BLUE,
      "India's surprise rate hike",
      "An outsized half-point hike against inflation. Kim ended "
      "his China visit.",
      head_size=24, body_size=19)

# ---- Bottom grid, row 2 ----
panel(d, (40, 746, 352, 930), "MARKETS", TEAL,
      "Oil falls $2; jobs test ahead",
      "Brent fell $2.39 to $92.94 on record US output; Friday's jobs "
      "report may test the Fed.",
      head_size=24, body_size=19)
panel(d, (368, 746, 656, 930), "EUROPE", GOLD,
      "EU trims migration pledges",
      "Pool cut to 30,000 relocations or €600m; Serbia's party "
      "boycotts the vote.",
      head_size=24, body_size=19)
panel(d, (672, 746, 984, 930), "SCIENCE  •  SPACE", BLUE,
      "Gaia maps the Milky Way",
      "Its most detailed map yet: exoplanet candidates and 23 "
      "dormant black holes.",
      head_size=24, body_size=19)

d.text((512, 948), "One image summing up Friday 4 December 2026  •  Drawn from that day's reported news",
       font=f(SANS, 17), fill=GREY, anchor="ma")

img.save("/home/hatch/workspace/makefun-work/news-image-20261204/repo/entry.png", optimize=True)
print("saved")
