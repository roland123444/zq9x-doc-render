"""Theranos — board engine (video #13 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: $9 BILLION is a
funding-round-implied valuation, never cash raised or revenue; Safeway
$350M is reported, never confirmed; Edison "fifteen of 240" is the WSJ
figure with attribution (the SEC said about 12 of 200+); patient harm is
stated only as documented (voided/corrected results, CMS "immediate
jeopardy") — no invented patient story, no fabricated patient image.

Stamps: none (nobody was killed). Marks: no red X (no disputed claim
needs one); five red underlines on the big spoken sums (L10 "NINE BILLION"
and "SEVEN HUNDRED MILLION"; L15 "100 THOUSAND REAL"; L26 "4.65 MILLION"; L34 "452 MILLION").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (735.01 s, 22,050 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 730.01, reveal zoom-out at 721.44.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    balwani="balwani.jpg",
    boies="boies.jpg",
    boies2="boies2.jpg",
    bryan="bryan.jpg",
    capitol="capitol.jpg",
    courtroom="courtroom.jpg",
    enron_bldg="enron_bldg.jpg",
    fda="fda.jpg",
    george_shultz="george_shultz.jpg",
    george_shultz2="george_shultz2.jpg",
    holmes_2013="holmes_2013.jpg",
    holmes_2014="holmes_2014.jpg",
    holmes_2014b="holmes_2014b.jpg",
    holmes_2016="holmes_2016.jpg",
    holmes_carter="holmes_carter.jpg",
    holmes_shieber="holmes_shieber.jpg",
    holmes_shieber2="holmes_shieber2.jpg",
    holmes_stage="holmes_stage.jpg",
    hoover_tower="hoover_tower.jpg",
    houston="houston.jpg",
    kissinger="kissinger.jpg",
    lab="lab.jpg",
    lab2="lab2.jpg",
    lab3="lab3.jpg",
    mattis="mattis.jpg",
    needle="needle.jpg",
    newark="newark.jpg",
    nunn="nunn.jpg",
    page_mill="page_mill.jpg",
    palo_alto2="palo_alto2.png",
    perry="perry.jpg",
    pfizer_hq="pfizer_hq.jpg",
    phoenix="phoenix.jpg",
    phoenix2="phoenix2.jpg",
    phoenix_day2="phoenix_day2.jpg",
    safeway="safeway.jpg",
    sanjose_courthouse="sanjose_courthouse.jpg",
    sec_hq2="sec_hq2.jpg",
    siemens="siemens.jpg",
    silicon_valley="silicon_valley.jpg",
    stanford_aerial="stanford_aerial.jpg",
    stanford_church="stanford_church.jpg",
    stanford_quad="stanford_quad.jpg",
    tyler_shultz="tyler_shultz.jpg",
    walgreens="walgreens.jpg",
    walgreens2="walgreens2.jpg",
    walgreens_interior="walgreens_interior.jpg",
    wsj_building="wsj_building.jpg",
    wsj_first="wsj_first.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "holmes_2014.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "holmes_2014.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 735.01  # 22,050 frames; voice 735.01, no prepend (no warning/disclaimer cards)

def _font_dir():
    for cand in (os.environ.get("SUNOFF_FONTS"),
                 os.path.join(BASE, "..", "..", "fonts"),
                 os.path.expanduser("~/.cache/map-documentary-maker/fonts")):
        if cand and os.path.exists(os.path.join(cand, "CourierPrime-Bold.ttf")):
            return cand
    return os.path.join(BASE, "..", "..", "fonts")
FONT_DIR = _font_dir()
MONO = os.path.join(FONT_DIR, "CourierPrime-Bold.ttf")   # typewriter mono
SERIF = os.path.join(FONT_DIR, "SourceSerif4.ttf")       # bold serif
RED = (208, 49, 45)          # the one accent red, RGB (PIL overlays)
BOARD_BGR = (16, 13, 11)     # #0B0D10 in BGR (numpy background)
PAPER_RGB = (239, 230, 207)  # #EFE6CF
INK_RGB = (26, 23, 18)       # #1A1712
WW, WH = 10800, 6000
R = 2.0  # card pixels per world unit
REVEAL_T = 717.55  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# No map in this film (Theranos: no map card). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# No pasted map in this film (Theranos: the maps are photo cards).
# No pins, no route, no circles.

# ---------- background world ----------
rng = np.random.default_rng(1)
def _gray_map(path, w, h):
    # B&W BY CONSTRUCTION: unconditional grayscale, no labels trusted.
    im = Image.open(path).convert("L").convert("RGB")
    im = im.resize((w, h), Image.LANCZOS)
    return np.asarray(im).astype(np.float32)  # R == G == B, so RGB/BGR is moot

def build_bg():
    bg = np.zeros((WH, WW, 3), np.float32) + np.array(BOARD_BGR, np.float32)
    n = cv2.resize(rng.random((WH//40, WW//40)).astype(np.float32), (WW, WH), interpolation=cv2.INTER_CUBIC)
    bg += (n[..., None] - .5) * 14
    # No pasted map in this film (Theranos: the maps are photo cards) — bare board.
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    return bg

# ---------- cards ----------
# B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
# unconditionally. There is no sepia branch and no colour path anywhere in
# this file — no per-image label is trusted (18 of 38 sources carry colour
# despite being labelled B&W). Proof frames must pixel-check ~0 channel
# spread outside red-mark pixels.
def make_card(path, wworld, border=14, crop=None):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.convert("L").convert("RGB")  # unconditional grayscale
    pw = int(wworld * R); ph = int(im.height * pw / im.width)
    im = im.resize((pw, ph), Image.LANCZOS)
    b = int(border * R); pad = int(50 * R)
    cw, ch = pw + 2*b, ph + 2*b
    c = Image.new("RGBA", (cw + 2*pad, ch + 2*pad), (0, 0, 0, 0))
    sh = Image.new("L", c.size, 0); ImageDraw.Draw(sh).rectangle([pad, pad + 16*R, pad+cw, pad+ch+16*R], fill=130)
    sh = sh.filter(ImageFilter.GaussianBlur(14*R))
    c.paste((0, 0, 0, 255), (0, 0), sh)
    paper = Image.new("RGBA", (cw, ch), (234, 227, 210, 255))  # cream border #EAE3D2
    paper.paste(im, (b, b))
    c.alpha_composite(paper, (pad, pad))
    a = np.array(c); return cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)

def make_paper(lines, wworld, hworld):
    pw, ph = int(wworld*R), int(hworld*R); pad = int(50*R)
    c = Image.new("RGBA", (pw+2*pad, ph+2*pad), (0, 0, 0, 0))
    sh = Image.new("L", c.size, 0); ImageDraw.Draw(sh).rectangle([pad, pad+16*R, pad+pw, pad+ph+16*R], fill=130)
    c.paste((0, 0, 0, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(14*R)))
    p = Image.new("RGBA", (pw, ph), PAPER_RGB + (255,)); d = ImageDraw.Draw(p)
    for i in range(0, ph, int(26*R)): d.line([(0, i), (pw, i)], fill=(205, 196, 176), width=2)
    y = 40*R
    for txt, sz in lines:
        d.text((36*R, y), txt, font=font(MONO, sz*R), fill=INK_RGB); y += sz*R*1.7
    c.alpha_composite(p, (pad, pad))
    return cv2.cvtColor(np.array(c), cv2.COLOR_RGBA2BGRA)

def make_stamp(text):
    f = font(SERIF, 120*R); tw = f.getbbox(text)[2] + 60*R; th = 170*R
    c = Image.new("RGBA", (int(tw), int(th)), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rectangle([6*R, 6*R, tw-6*R, th-6*R], outline=RED+(235,), width=int(9*R))
    d.text((30*R, 12*R), text, font=f, fill=RED+(235,))
    a = np.array(c); noise = rng.random(a.shape[:2]) > .22; a[..., 3] = a[..., 3] * noise
    return cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)

# card: key -> (img, center world, rot deg, appear time)
CARDS = []
def add(img, cx, cy, rot, t0): CARDS.append(dict(img=img, c=(cx, cy), rot=rot, t0=t0))

# ---------- timeline ----------
# camera keys: t, cx, cy, zoom, rot. Pairs: short move key, then a long slow
# drift key. Interpolation eased, zoom in log space. All times are film
# seconds from words.json (line starts / trigger words). Keys spanning the
# vintage inserts (226.35-241.82, 461.60-477.45) glide slowly underneath them.
K = [
     (0.00, 500, 750.0, 0.75, -2),
     (0.49, 500, 620.6, 1.08, -2),
     (6.14, 500.0, 898.0, 0.68, 2),
     (10.64, 500, 620.6, 1.00, 3),
     (16.51, 500, 620.6, 1.08, 3),
     (19.44, 500, 480, 0.60, 0),
     (22.38, 500, 1630.6, 1.08, -2),
     (24.88, 500.0, 1908.0, 0.68, 2),
     (29.38, 500, 1630.6, 1.00, 3),
     (34.09, 500, 1630.6, 1.08, -2),
     (38.81, 500, 2520.0, 1.18, -2),
     (41.31, 500.0, 3060.0, 0.73, -3),
     (42.81, 500.0, 2820.0, 0.68, 3),
     (45.54, 500, 3750.6, 1.08, 2),
     (52.64, 500, 4622.5, 1.18, -2),
     (55.14, 500.0, 4858.0, 0.63, 2),
     (58.03, 500.0, 4622.5, 0.63, -3),
     (61.03, 500, 4422.5, 1.18, 3),
     (76.43, 1450, 5686.5, 1.18, -2),
     (78.93, 880.0, 5655.6, 0.73, 2),
     (80.43, 975.0, 5583.2, 0.63, -3),
     (83.43, 1450, 5686.5, 1.18, 3),
     (85.94, 1450, 5069.5, 1.18, -2),
     (86.40, 1450, 5225.4, 0.86, 2),
     (90.50, 1450, 4437, 1.08, 0),
     (91.18, 1289.4, 4556.1, 0.73, -0.5),
     (92.37, 1329.6, 4597.4, 0.57, 0),
     (93.56, 1369.7, 4638.7, 0.62, 0),
     (94.75, 1409.8, 4680.0, 0.61, 0),
     (95.95, 1450.0, 4721.4, 0.68, -3),
     (97.45, 1450.0, 4477.3, 0.68, 3),
     (104.61, 1450, 3442.5, 1.18, -2),
     (108.86, 1450.0, 2497.9, 0.68, -3),
     (110.16, 1180.4, 2507.1, 0.72, 0),
     (111.46, 1450.0, 2518.0, 1.08, 2),
     (113.96, 1450.0, 1879.1, 1.18, 3),
     (114.20, 1450.0, 2498.2, 0.68, 3),
     (123.88, 1450, 1506.0, 1.10, -2),
     (125.67, 1298.2, 1566.9, 0.78, 0),
     (127.46, 1450.0, 1566.9, 0.78, 0.0),
     (131.04, 1450.0, 960.1, 0.59, 2),
     (135.54, 1450, 1506.0, 1.18, 3),
     (139.41, 2400, 509.0, 1.10, -2),
     (140.66, 2327.1, 552.1, 0.81, 0),
     (141.91, 2400.0, 595.2, 0.68, 2),
     (147.38, 2281.2, 489.8, 0.63, -0.5),
     (152.85, 2162.5, 524.2, 0.68, -3),
     (155.85, 2400, 509.0, 1.18, 3),
     (162.01, 2400, 1449.2, 1.02, -2),
     (164.51, 2400.0, 2261.6, 0.68, 2),
     (170.11, 2400.0, 1753.2, 0.59, -3),
     (173.11, 2400, 1149.2, 1.10, 3),
     (182.31, 2400, 2765.6, 1.08, -2),
     (184.70, 2400, 3465.6, 1.08, 2),
     (185.78, 2400, 4165.6, 1.08, -3),
     (188.22, 2400, 4865.6, 1.08, 3),
     (190.79, 2400, 5565.6, 1.08, -2),
     (193.08, 3350, 5670.6, 1.08, 2),
     (201.34, 3350, 4637.5, 1.02, -3),
     (203.12, 3141.8, 4690.3, 0.89, 0),
     (204.91, 3162.4, 4743.1, 0.89, 0),
     (208.48, 3550.0, 4148.8, 0.86, 0.0),
     (215.62, 3350.0, 5072.8, 0.63, 3),
     (218.33, 3350, 3735.6, 1.08, 2),
     (220.83, 3850.0, 3415.9, 0.68, -3),
     (226.75, 3350.0, 3710.0, 0.68, 3),
     (240.06, 3350.0, 3080.7, 1.10, -2),
     (242.94, 3350, 1822.0, 1.10, -2),
     (245.44, 3350.0, 2397.6, 0.63, 2),
     (249.94, 3350, 1850.1, 1.18, 3),
     (259.64, 3350, 1185.0, 1.10, -2),
     (262.14, 3350.0, 175.7, 0.63, 2),
     (263.64, 3350.0, 1185.0, 0.68, -3),
     (265.14, 3033.3, 1334.9, 0.84, 0),
     (266.64, 3350, 1185.0, 1.18, 3),
     (281.79, 3350.0, 582.0, 1.16, 2),
     (289.38, 4300, 1280.6, 1.17, -2),
     (291.88, 4300.0, 602.0, 0.63, 2),
     (293.38, 4062.5, 655.5, 0.63, -3),
     (294.88, 4074.3, 1123.7, 0.78, 0),
     (296.38, 4300, 930.6, 1.08, 3),
     (300.18, 4300, 1869.0, 1.18, -2),
     (300.38, 4300.0, 1580.2, 1.10, -3),
     (302.68, 4300.0, 2144.4, 0.68, 2),
     (303.87, 4300.0, 2028.4, 0.60, 0),
     (305.06, 4300.0, 1975.7, 0.60, 0),
     (307.43, 4300.0, 1917.1, 0.68, -3),
     (308.93, 4021.1, 2012.6, 0.81, 0),
     (310.43, 4300, 1869.0, 1.10, 3),
     (315.26, 4300, 2791.0, 1.10, -2),
     (316.57, 4096.8, 2811.3, 0.92, 0),
     (317.88, 4151.5, 2831.6, 0.87, 0),
     (319.19, 4225.8, 2759.0, 0.77, 0),
     (320.49, 4300.0, 2794.9, 0.78, 0.0),
     (325.71, 4300.0, 3418.8, 0.73, 2),
     (330.21, 4300, 2791.0, 1.18, 3),
     (337.05, 4300, 4085.9, 1.10, -2),
     (337.25, 4300.0, 3781.8, 1.10, 3),
     (339.55, 4300.0, 4747.2, 0.68, 2),
     (341.05, 4278.3, 3992.4, 0.68, -3),
     (342.55, 4202.1, 3875.5, 0.73, 0),
     (344.05, 4300, 4085.9, 1.10, 3),
     (352.00, 4300, 4926.0, 0.55, 0),
     (354.81, 4300, 5427.6, 1.08, -2),
     (357.31, 4300.0, 4926.0, 0.55, 2),
     (359.56, 3816.0, 5625.0, 0.72, 0),
     (361.81, 4300, 5402.6, 1.08, 3),
     (374.52, 5250, 5670.6, 1.08, -2),
     (379.44, 5250.0, 5073.3, 0.68, 2),
     (383.94, 5250, 5670.6, 1.08, 3),
     (390.54, 5250, 4660.6, 1.08, -2),
     (394.94, 5250.0, 3691.1, 0.68, 2),
     (399.44, 5250, 4660.6, 1.08, 3),
     (409.59, 5250, 3340.6, 1.08, -2),
     (412.09, 5250.0, 2743.3, 0.68, 2),
     (413.83, 5250.0, 2861.3, 0.55, 0),
     (415.57, 5250.0, 3060.6, 0.63, -0.5),
     (419.06, 5750.0, 2965.0, 0.68, -3),
     (422.06, 5250.0, 3713.9, 1.08, 3),
     (434.86, 5250, 2081.0, 1.10, -2),
     (437.36, 5250.0, 1429.6, 0.57, 2),
     (439.80, 5239.3, 2127.0, 0.63, -3),
     (441.30, 4933.3, 1966.2, 0.84, 0),
     (442.80, 5250, 2135.5, 1.18, 3),
     (450.03, 5250, 906.0, 1.10, -2),
     (452.53, 5250.0, 366.4, 0.63, 2),
     (457.79, 5250.0, 874.6, 0.68, -3),
     (459.29, 5033.3, 839.4, 0.76, 0),
     (460.79, 5250, 906.0, 1.18, 3),
     (464.56, 6200, 611.9, 1.10, -2),
     (469.37, 6199.5, 1560.7, 0.68, -3),
     (469.87, 6200, 1565.4, 1.18, 2),
     (470.07, 6200.0, 1281.2, 1.10, -3),
     (481.37, 6200.0, 1925.7, 1.15, -2),
     (482.17, 6198.6, 927.5, 0.63, 3),
     (486.44, 6200, 3170.9, 1.10, -2),
     (486.64, 6200.0, 2866.9, 1.10, 2),
     (488.94, 6200.0, 3412.1, 0.68, 2),
     (492.06, 6200.0, 3417.9, 0.63, -0.5),
     (493.62, 6200.0, 3243.6, 0.55, 0),
     (495.17, 6200.0, 3148.0, 0.68, -3),
     (496.67, 6144.3, 3073.0, 0.78, 0),
     (498.17, 6200, 3170.9, 1.02, 3),
     (505.81, 6200, 4478.9, 1.10, -2),
     (506.01, 6200.0, 4174.8, 1.10, -3),
     (508.31, 6200.0, 4751.8, 0.68, 2),
     (511.29, 6200.0, 4520.3, 0.58, 0),
     (512.78, 6200.0, 4423.6, 0.53, 0),
     (514.28, 6200.0, 4456.0, 0.68, -3),
     (522.48, 7150.0, 5670.6, 1.08, 3),
     (523.73, 7126.6, 5625.7, 0.78, 0),
     (524.98, 7150.0, 5461.4, 0.63, -2),
     (527.07, 7090.6, 5556.8, 0.55, 0),
     (529.15, 7031.2, 5543.8, 0.63, 0.0),
     (531.24, 6971.9, 5569.5, 0.62, 0),
     (533.33, 6912.5, 5511.8, 0.68, 2),
     (534.83, 7031.2, 5605.9, 0.78, 0),
     (536.33, 7150, 5670.6, 1.00, -3),
     (542.04, 7150, 4721.0, 1.10, 3),
     (544.54, 7150.0, 4119.6, 0.68, -2),
     (549.04, 7150, 4721.0, 1.18, -3),
     (556.43, 7150, 3516.8, 1.10, 3),
     (558.93, 7150.0, 2550.6, 0.68, -2),
     (561.82, 7150.0, 3494.5, 0.68, 2),
     (563.32, 6875.3, 3311.2, 0.73, 0),
     (564.82, 7150, 3516.8, 1.10, -3),
     (577.40, 7150.0, 2580.9, 1.08, 3),
     (579.90, 7150.0, 1238.1, 0.68, -2),
     (586.04, 7150.0, 2050.5, 0.59, 0.0),
     (589.11, 7146.9, 2014.3, 0.54, 0),
     (590.64, 7205.3, 1976.2, 0.55, 0),
     (592.18, 7143.7, 1958.1, 0.63, 2),
     (595.36, 7150, 1207.3, 1.14, -3),
     (599.58, 7720.0, 715.8, 0.73, 3),
     (601.18, 7736.4, 1122.0, 0.64, 0),
     (602.78, 7752.8, 1048.7, 0.63, 0.5),
     (605.97, 7622.1, 229.2, 0.68, -2),
     (608.97, 7150, 1207.3, 1.14, 2),
     (615.17, 7625.0, 829.8, 0.79, 3),
     (616.40, 8100, 1151.0, 1.10, -3),
     (617.65, 7821.1, 1219.2, 0.68, 0),
     (618.90, 8100.0, 1283.1, 0.68, 3),
     (620.72, 8100.0, 1151.0, 0.63, -2),
     (622.22, 7863.8, 1126.3, 0.78, 0),
     (623.72, 8100, 1151.0, 1.10, 2),
     (628.90, 8100.0, 1278.8, 1.02, 0.0),
     (631.49, 8160.0, 1251.3, 0.96, 0),
     (632.79, 8130.0, 1265.6, 1.00, 0),
     (634.08, 8100.0, 1505.8, 1.18, -2),
     (636.23, 7900, 2291.0, 0.91, -3),
     (638.73, 8400.0, 2107.8, 0.63, 3),
     (639.86, 8021.3, 2109.1, 0.62, 0),
     (640.98, 7942.6, 2214.4, 0.84, 0),
     (642.11, 7872.8, 2242.1, 0.90, 0),
     (643.23, 8100, 2321.0, 1.10, 2),
     (648.92, 8100, 3601.9, 1.10, -3),
     (653.87, 8406.4, 3166.9, 0.78, 0.0),
     (658.82, 8100.0, 3751.3, 0.68, 3),
     (660.91, 8100.0, 2946.7, 1.10, 0),
     (661.96, 7856.5, 3091.0, 0.78, 0),
     (663.01, 8100.0, 3256.0, 0.59, -2),
     (667.97, 8100, 4511.0, 1.18, 2),
     (668.17, 8100.0, 4226.4, 1.10, 2),
     (670.47, 8100.0, 4942.8, 0.63, -3),
     (674.88, 8600.0, 4699.9, 0.69, 0.0),
     (679.29, 8100.0, 4511.0, 0.63, 3),
     (680.79, 7825.3, 4451.2, 0.73, 0),
     (682.29, 8100, 4511.0, 1.18, -2),
     (689.68, 8100, 5437.5, 1.18, 2),
     (692.18, 8670.0, 5493.0, 0.68, -3),
     (696.11, 8622.5, 5527.1, 0.68, 0.0),
     (700.03, 8575.0, 5561.2, 0.68, 3),
     (703.03, 8100, 5437.5, 1.18, -2),
     (708.26, 9050, 5110.6, 1.08, 2),
     (710.76, 9050.0, 4412.0, 0.68, -3),
     (717.55, 9050, 3763.0, 1.05, 2),
     (721.44, 5400, 3000, 0.18, 0),
     (725.72, 5400, 3000, 0.16, 0),
     (730.01, 5400, 3000, 0.18, 0),
     (735.01, 5400, 3000, 0.18, 0),
    ]
def cam(t):
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            # zoom interpolate in log space
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]

# tags: world anchor, text, t0, offset(screen px). Type at 22 chars/s, fade at
# t0+7, all return at REVEAL_T. Every t0 is an exact word start in words.json
# (line starts, trigger words, or the nearest word start after an X completes).
TAGS = [
        ((500, 815.0), 'ONE DROP OF BLOOD', 0.49, (190, -170)),
        ((500, 1825.0), 'THE BLACK TURTLENECK', 22.38, (190, -170)),
        ((350, 2785.0), 'BORN · 1984', 38.81, (190, -170)),
        ((500, 4730.0), 'THE LETTER', 52.64, (190, -170)),
        ((1450, 5865.0), 'TERRIFIED OF NEEDLES', 76.43, (-350, 250)),
        ((1450, 5298.0), 'STANFORD · 2002', 85.94, (190, 250)),
        ((1450, 3571.0), 'REAL-TIME CURES', 104.61, (190, 250)),
        ((1450, 1684.0), 'THE EDISON', 123.88, (190, 250)),
        ((2400, 643.0), 'THE MINILAB', 139.41, (190, -170)),
        ((2400, 1640.0), 'NINE BILLION', 162.01, (190, -170)),
        ((2400, 2960.0), 'THE BOARD', 182.31, (190, -170)),
        ((3350, 5065.0), 'WALGREENS', 201.34, (40, 40)),
        ((3650, 3630.0), 'SAFEWAY · $350M', 218.33, (190, -170)),
        ((3350, 2100.0), 'THE PFIZER LOGOS', 242.94, (190, -170)),
        ((3350, 1013.0), '100 MILLION PROMISED', 259.64, (40, 40)),
        ((4300, 1525.0), 'FIFTEEN OF 240', 289.38, (40, 40)),
        ((4300, 1943.0), 'DILUTED', 300.18, (40, 40)),
        ((4300, 2969.0), 'THE WARNINGS', 315.26, (190, 250)),
        ((4300, 4227.0), 'ONE TEST CLEARED', 337.05, (190, -170)),
        ((4600, 5297.0), 'THE EXPOSÉ', 354.81, (190, -170)),
        ((5250, 5915.0), 'THE WHISTLEBLOWERS', 374.52, (40, 40)),
        ((5250, 4855.0), 'THE LAWYERS', 390.54, (190, 250)),
        ((5600, 3185.0), 'TWENTY-SIX YEARS OLD', 409.59, (-350, -170)),
        ((5250, 1965.0), 'IMMEDIATE JEOPARDY', 434.86, (190, -170)),
        ((5250, 967.0), 'THE VOIDED TESTS', 450.03, (190, 250)),
        ((6200, 803.0), 'ARIZONA · 1.5 MILLION', 464.56, (190, -170)),
        ((6200, 3262.0), 'WALGREENS ENDS IT', 486.44, (40, 40)),
        ((6000, 4470.0), 'CERTIFICATE REVOKED', 505.81, (190, -170)),
        ((7150, 5865.0), 'THE SEC CHARGES', 522.48, (190, 250)),
        ((7150, 4855.0), 'INDICTED', 542.04, (190, 250)),
        ((7150, 3657.0), 'THE TRIAL', 556.43, (190, 250)),
        ((7450, 2102.0), 'GUILTY · FOUR COUNTS', 577.40, (-350, 250)),
        ((7150, 1342.0), 'GUILTY ON ALL TWELVE', 595.36, (190, 250)),
        ((8100, 1307.0), 'ELEVEN YEARS', 616.40, (190, -170)),
        ((8100, 2455.0), 'DISSOLVED', 636.23, (190, 250)),
        ((8100, 3143.0), 'PRISON · APPEAL', 648.92, (-221.5, 18)),
        ((8100, 4489.0), 'THE PATIENTS', 667.97, (190, -170)),
        ((8100, 5616.0), 'FAKE IT TILL YOU MAKE IT', 689.68, (190, 250)),
        ((9050, 4935.0), 'NOBODY CHECKED', 708.26, (40, 40)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 475.0), (500, 1485.0), 22.38, 1.0, 'spoke'), ((500, 475.0), (500, 2700.0), 38.81, 1.0, 'spoke'), ((500, 475.0), (500, 3605.0), 45.54, 1.0, 'spoke'), ((500, 475.0), (500, 4502.5), 52.64, 1.0, 'spoke'), ((500, 475.0), (1450, 5566.5), 76.43, 1.0, 'spoke'), ((1450, 4949.5), (1450, 4291.0), 86.4, 1.0, 'spoke'), ((1450, 4949.5), (1450, 3322.5), 104.61, 1.0, 'spoke'), ((1450, 4949.5), (1450, 2354.0), 111.46, 1.0, 'spoke'), ((1450, 4949.5), (1450, 1386.0), 123.88, 1.0, 'spoke'), ((1450, 4949.5), (2400, 389.0), 139.41, 1.0, 'spoke'), ((2400, 1306.5), (2400, 2620.0), 182.31, 1.0, 'spoke'), ((2400, 1306.5), (2400, 3320.0), 184.7, 0.5, 'spoke'), ((2400, 1306.5), (2400, 4020.0), 185.78, 1.0, 'spoke'), ((2400, 1306.5), (2400, 4720.0), 188.22, 1.0, 'spoke'), ((2400, 1306.5), (2400, 5420.0), 190.79, 1.0, 'spoke'), ((2400, 1306.5), (3350, 5525.0), 193.08, 1.0, 'spoke'), ((2400, 1306.5), (3350, 4867.5), 201.34, 1.0, 'spoke'), ((2400, 1306.5), (3350, 3590.0), 218.33, 1.0, 'spoke'), ((2400, 1306.5), (3350, 1996.5), 242.94, 1.0, 'spoke'), ((2400, 1306.5), (3350, 1065.0), 259.64, 1.0, 'spoke'), ((2400, 1306.5), (4300, 785.0), 289.38, 1.0, 'spoke'), ((2400, 1306.5), (4300, 1749.0), 300.18, 1.0, 'spoke'), ((2400, 1306.5), (4300, 2671.0), 315.26, 1.0, 'spoke'), ((2400, 1306.5), (4300, 3943.0), 337.05, 1.0, 'spoke'), ((4300, 5257.0), (5250, 5525.0), 374.52, 1.0, 'spoke'), ((4300, 5257.0), (5250, 4515.0), 390.54, 1.0, 'spoke'), ((4300, 5257.0), (5250, 3195.0), 409.59, 1.0, 'spoke'), ((4300, 5257.0), (5250, 1961.0), 434.86, 1.0, 'spoke'), ((4300, 5257.0), (5250, 786.0), 450.03, 1.0, 'spoke'), ((4300, 5257.0), (6200, 469.0), 464.56, 1.0, 'spoke'), ((4300, 5257.0), (6200, 1438.5), 469.87, 1.0, 'spoke'), ((4300, 5257.0), (6200, 3028.0), 486.44, 1.0, 'spoke'), ((4300, 5257.0), (6200, 4336.0), 505.81, 1.0, 'spoke'), ((4300, 5257.0), (7150, 5525.0), 522.48, 1.0, 'spoke'), ((4300, 5257.0), (7150, 4601.0), 542.04, 1.0, 'spoke'), ((7150, 3374.5), (7150, 2062.0), 577.4, 1.0, 'spoke'), ((7150, 3374.5), (7150, 1069.5), 595.36, 1.0, 'spoke'), ((7150, 3374.5), (8100, 1031.0), 616.4, 1.0, 'spoke'), ((7150, 3374.5), (8100, 2201.0), 636.23, 1.0, 'spoke'), ((7150, 3374.5), (8100, 2809.0), 648.92, 1.0, 'spoke'), ((7150, 3374.5), (8100, 4391.0), 667.97, 1.0, 'spoke'), ((7150, 3374.5), (8100, 5317.5), 689.68, 1.0, 'spoke'), ((7150, 3374.5), (9050, 4595.0), 708.26, 1.0, 'spoke'), ((7150, 3374.5), (9050, 3643.0), 717.99, 1.0, 'spoke'), ((500, 475.0), (1450, 4949.5), 85.94, 1.0, 'rail'), ((1450, 4949.5), (2400, 1306.5), 162.01, 1.0, 'rail'), ((2400, 1306.5), (4300, 5257.0), 354.81, 1.0, 'rail'), ((4300, 5257.0), (7150, 3374.5), 556.43, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 475.0), 137, 217, 0.49, 0.8), ((500, 1485.0), 141, 217, 22.38, 0.8), ((1450, 1386.0), 283, 189, 123.88, 0.8), ((2400, 2620.0), 219, 217, 182.31, 0.8), ((3350, 5525.0), 144, 217, 193.08, 0.8), ((3350, 4867.5), 283, 188, 201.34, 0.8), ((5250, 5525.0), 144, 217, 374.52, 0.8), ((6200, 469.0), 283, 213, 464.56, 0.8), ((7150, 4601.0), 283, 159, 542.04, 0.8), ((7150, 3374.5), 283, 212, 556.43, 0.8), ((7150, 2062.0), 173, 217, 577.4, 0.8), ((9050, 3643.0), 283, 178, 717.99, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((2181.0, 2061.6), (2404.0, 2061.6), 169.11, 0.5), ((2181.0, 1743.3), (2483.2, 1743.3), 163.95, 0.5), ((7881.0, 1418.6), (8085.4, 1418.6), 619.72, 0.5), ((5981.0, 2165.6), (6204.0, 2165.6), 481.17, 0.5), ((3131.0, 1512.2), (3375.6, 1512.2), 264.67, 0.5)]  # 5 underlines (gate l)
# shadows: (world rect x0,y0,x1,y1, t0) — none in this film
SHADOWS = []

def to_screen(p, C):
    cx, cy, z, r = C; a = math.radians(-r)
    x, y = (p[0]-cx)*z, (p[1]-cy)*z
    return (x*math.cos(a) - y*math.sin(a) + W/2, x*math.sin(a) + y*math.cos(a) + H/2)

def world_M(C):
    cx, cy, z, r = C; a = math.radians(-r); c, s = math.cos(a)*z, math.sin(a)*z
    return np.array([[c, -s, W/2 - c*cx + s*cy], [s, c, H/2 - s*cx - c*cy]], np.float32)

def blend(frame, bgra, M):
    w = cv2.warpAffine(bgra, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = w[..., 3:4].astype(np.float32) / 255
    frame[:] = frame * (1 - a) + w[..., :3] * a

def card_M(cd, C, extra_scale=1, dy=0):
    h, w = cd["img"].shape[:2]
    rr = math.radians(cd["rot"]); k = extra_scale / R
    c, s = math.cos(rr)*k, math.sin(rr)*k
    L = np.array([[c, -s, cd["c"][0] - (c*w/2 - s*h/2)], [s, c, cd["c"][1] + dy - (s*w/2 + c*h/2)], [0, 0, 1]])
    Wm = np.vstack([world_M(C), [0, 0, 1]])
    return (Wm @ L)[:2].astype(np.float32)

def wobble_ellipse(c, rx, ry, frac, C, seed=0):
    n = int(90*frac)+2; pts = []
    for i in range(n):
        th = -2.3 + 2*math.pi*1.08*(i/89)*1
        jit = 1 + .04*math.sin(i*.7+seed)
        pts.append(to_screen((c[0]+rx*jit*math.cos(th), c[1]+ry*jit*math.sin(th)), C))
    return np.array(pts, np.int32)

def draw_overlays(img, t, C):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
    z = C[2]
    # whole-planet shadow over the map (translucent black quad) — none here
    for (x0, y0, x1, y1, t0) in SHADOWS:
        if t < t0: continue
        a = int(110 * ramp(t, t0, 1.0))
        quad = [to_screen((x0, y0), C), to_screen((x1, y0), C), to_screen((x1, y1), C), to_screen((x0, y1), C)]
        d.polygon(quad, fill=(0, 0, 0, a))
    # red X marks (endpoint-growing lines, never dashes)
    for ((cx, cy), hw, hh, t0, du) in XMARKS:
        if t < t0: continue
        p1 = clamp((t - t0) / du); p2 = clamp((t - t0 - 0.25) / du)
        a = to_screen((cx - hw, cy - hh), C); b = to_screen((cx + hw, cy + hh), C)
        if p1 > 0:
            e = (a[0] + (b[0]-a[0])*p1, a[1] + (b[1]-a[1])*p1)
            d.line([a, e], fill=RED+(240,), width=max(4, int(7*z)))
        c = to_screen((cx + hw, cy - hh), C); e2 = to_screen((cx - hw, cy + hh), C)
        if p2 > 0:
            e = (c[0] + (e2[0]-c[0])*p2, c[1] + (e2[1]-c[1])*p2)
            d.line([c, e], fill=RED+(240,), width=max(4, int(7*z)))
    # red underlines under key numbers
    for p1w, p2w, t0, du in UNDERLINES:
        if t < t0: continue
        u = ease((t - t0) / du)
        a = to_screen(p1w, C); b = to_screen(p2w, C)
        d.line([a, (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)], fill=RED+(240,), width=max(4, int(6*z)))
    for c, rx, ry, t0, du in ELLS:
        if t < t0: continue
        pts = wobble_ellipse(c, rx, ry, clamp((t-t0)/du), C, seed=t0)
        d.line([tuple(p) for p in pts], fill=RED+(240,), width=max(3, int(5*z)), joint="curve")
    for A_, B_, t0, du, kind in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(230,), width=max(8, int(12*z)))
        for p in (a, b0): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))
    for pts_w, t0 in ROUTES:
        if t < t0: continue
        u = clamp((t-t0)/1.2); pts = [to_screen(p, C) for p in pts_w]
        segs = len(pts)-1; L = u*segs
        for i in range(segs):
            if L <= i: break
            f = min(1, L-i); a, b = pts[i], pts[i+1]; b = (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)
            n = int(math.dist(a, b)//14)
            for k in range(0, n, 2):
                p, q = k/max(n, 1), min(1, (k+1)/max(n, 1))
                d.line([(a[0]+(b[0]-a[0])*p, a[1]+(b[1]-a[1])*p), (a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q)], fill=RED+(240,), width=5)
    fm = font(MONO, 46)
    for anchor, txt, t0, off in TAGS:
        if t < t0: continue
        life = 1 - ss((t-t0-7)/.5)
        # (v5) tags fade 7 s after their own t0 and NEVER return — reveal-return deleted
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*8)); s = txt[:n]
        if n < len(txt) or (t - t0 < 5 and int((t - t0) * 2) % 2 == 0): s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+30)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+64], fill=(48, 44, 38, LA), outline=(216, 200, 170, LA), width=2)
        d.text((q[0], q[1]+2), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)


# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(0.0, 3.0, "THE HOOK", "ONE DROP OF BLOOD"),
                 (84.51, 87.51, "THE FOUNDER", "STANFORD · 2002–2004"),
                 (159.23, 162.23, "THE PEAK", "NINE BILLION DOLLARS · 2014"),
                 (351.10, 354.10, "THE EXPOSÉ", "THE WALL STREET JOURNAL · OCTOBER 2015"),
                 (555.07, 558.07, "THE TRIALS", "SAN JOSE · 2021–2022")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('1984', 37.65, 1.16, 'TR'), ('2002', 84.62, 1.32, 'TC'), ('2004', 102.18, 2.43, 'TC'), ('2005', 141.1, 3.2, 'TC'), ('2007', 146.16, 3.2, 'TC'), ('2011', 149.56, 3.2, 'TC'), ('2014', 161.24, 0.77, 'TC'), ('2010', 199.57, 1.77, 'TC'), ('2013', 209.16, 3.2, 'TC'), ('2010', 221.17, 3.2, 'TC'), ('2014', 261.35, 3.2, 'TC'), ('2014', 275.2, 3.2, 'TR'), ('2014', 324.33, 3.2, 'TC'), ('2015', 339.08, 3.2, 'BC'), ('2015', 352.79, 2.02, 'TR'), ('2016', 425.62, 3.2, 'TR'), ('2016', 446.78, 3.2, 'TC'), ('2014', 452.82, 1.34, 'TC'), ('2015', 454.31, 3.2, 'TC'), ('2013', 473.87, 1.11, 'TC'), ('2016', 475.13, 3.2, 'TC'), ('2016', 486.77, 3.2, 'TR'), ('2017', 499.77, 3.2, 'TC'), ('2016', 503.68, 2.13, 'TC'), ('2018', 520.1, 2.38, 'TC'), ('2018', 540.09, 1.95, 'TC'), ('2021', 556.9, 3.2, 'TC'), ('2022', 574.89, 2.51, 'TC'), ('2022', 595.97, 3.2, 'TC'), ('2022', 611.49, 3.2, 'TR'), ('2022', 623.64, 3.2, 'TR'), ('2018', 629.56, 3.2, 'TR'), ('2023', 650.61, 3.2, 'TC'), ('2025', 659.94, 3.2, 'TC')]
TITLE_T = 730.01

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 730.01.
    out = img
    for (c0, c1, title, sub, cy) in CHAPTER_CARDS:
        if c0 <= t < c1:
            a = ss((t-c0)/.6) * (1-ss((t-(c1-.6))/.6))
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(115*a)))
            al = int(255*a)
            text_center(d, cy, title, font(SERIF, 92), (242, 238, 228, al))
            text_center(d, cy+140, sub, font(MONO, 30), (208, 49, 45, al))
            out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).astype(np.float32)
    for (ys, yt0, ydur, ypos) in YEAR_CARDS:
        if yt0 <= t < yt0 + ydur:
            a = ss((t-yt0)/.4) * (1-ss((t-(yt0+ydur-0.4))/.4))
            # Year always at the TOP (y=120, 170 pt): the 230 pt centred
            # year overlapped the typewriter tag below the photo when the
            # camera was wide (proof f1099: "1954" hid "BORN IN BRAZIL"
            # mid-typing). Tags live below the photos (screen y >= ~350);
            # the top band is always clear of them and of the chapter
            # card (title at y=420).
            ysize = 170
            # (v2) per-card position (gate h): 'TC' top-centre (default),
            # 'TR' top-right, 'BC' bottom-centre (yy=850). Top-centre
            # collides with the camera's top-of-frame content (proof A +
            # mid); TR is clear for all 34 year cards by geometry.
            yy = 850 if ypos == 'BC' else 120
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f = font(SERIF, ysize)
            w = f.getbbox(ys)[2]
            _x0 = W - w - 60 if ypos == 'TR' else (W - w) / 2
            d.rectangle([(_x0-40, yy-20), (_x0+w+40, yy+ysize+40)], fill=(10, 10, 10, int(160*a)))
            d.text((_x0, yy), ys, font=f, fill=(242, 238, 228, al))
            d.line([(_x0, yy+ysize+20), (_x0+w, yy+ysize+20)], fill=RED+(al,), width=6)
            out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).astype(np.float32)
            break
    if t >= TITLE_T:
        a = ss((t-TITLE_T)/1.2)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        # TITLE DIM (Theranos fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Theranos fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THERANOS:", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "A DROP OF BLOOD,", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "A 9 BILLION DOLLAR LIE", font(SERIF, 96), RED+(al,))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-734.41)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE HOOK: board (photos + papers only, 10800x6000) ----
    add(make_card(IMG["holmes_2014"], 412), 500, 475.0, -2, 0.49)
    add(make_paper([('ONE DROP OF BLOOD', 27), ('NINE BILLION DOLLARS', 24)], 510, 260), 500, 980.0, 2, 6.64)
    add(make_card(IMG["holmes_stage"], 424), 500, 1485.0, 2, 22.38)
    # ---- CH 3 ----
    add(make_paper([('TWO HUNDRED TESTS', 27), ('ONE DROP', 31)], 510, 260), 500, 1990.0, 2, 25.28)
    add(make_paper([('BORN 3 FEBRUARY', 27), ('NINETEEN EIGHTY-FOUR', 24)], 510, 260), 500, 2300.0, -2, 36.71)
    add(make_card(IMG["capitol"], 850), 500, 2700.0, -2, 38.81)
    add(make_paper([('HOUSTON', 34), ('TEXAS', 34)], 510, 260), 500, 3100.0, 2, 40.51)
    add(make_card(IMG["enron_bldg"], 488), 500, 3605.0, -2, 45.54)
    add(make_paper([('THE LETTER', 31), ('AT NINE YEARS OLD', 27)], 510, 260), 500, 4110.0, -2, 52.64)
    add(make_card(IMG["houston"], 850), 500, 4502.5, 2, 52.64)
    add(make_paper([('DISCOVER SOMETHING NEW', 24)], 510, 260), 500, 4895.0, 2, 57.03)
    add(make_paper([('TERRIFIED OF NEEDLES', 27)], 510, 260), 500, 5205.0, -2, 68.19)
    add(make_paper([('A PRICK OF THE FINGER', 27)], 510, 260), 500, 5515.0, 2, 76.43)
    add(make_card(IMG["needle"], 850), 1450, 5566.5, -2, 76.43)
    add(make_card(IMG["stanford_quad"], 850), 1450, 4949.5, 2, 85.94)
    add(make_card(IMG["hoover_tower"], 390), 1450, 4291.0, 2, 86.40)
    add(make_paper([('CHANNING ROBERTSON', 27), ('HER MENTOR', 31)], 510, 260), 1450, 3786.0, 2, 96.45)
    add(make_card(IMG["stanford_aerial"], 850), 1450, 3322.5, -2, 104.61)
    add(make_paper([('REAL-TIME CURES', 27), ('RENAMED THERANOS', 24)], 510, 260), 1450, 2859.0, -2, 109.36)
    add(make_card(IMG["page_mill"], 827), 1450, 2354.0, -2, 111.46)
    # ---- CH 1 ----
    add(make_paper([('THERAPY + DIAGNOSIS', 27)], 510, 260), 1450, 1849.0, 2, 113.20)
    add(make_card(IMG["lab"], 850), 1450, 1386.0, 2, 123.88)
    add(make_paper([('TWO HUNDRED TESTS', 27), ('IN MINUTES', 31)], 510, 260), 1450, 923.0, 2, 131.54)
    add(make_paper([('THERANOS 1.0', 31), ('2005', 34)], 510, 260), 1450, 613.0, -2, 139.41)
    add(make_card(IMG["lab2"], 850), 2400, 389.0, -2, 139.41)
    add(make_paper([('THE MINILAB', 31), ('2011', 34)], 510, 260), 2400, 808.0, 2, 151.85)
    add(make_card(IMG["silicon_valley"], 850), 2400, 1306.5, 2, 162.01)
    add(make_paper([('SEVEN HUNDRED MILLION', 24), ('RAISED', 31)], 510, 260), 2400, 1805.0, -2, 163.95)
    # ---- CH 4 ----
    add(make_paper([('NINE BILLION', 31), ('2014', 34)], 510, 260), 2400, 2115.0, 2, 169.11)
    add(make_card(IMG["george_shultz"], 658), 2400, 2620.0, -2, 182.31)
    add(make_card(IMG["kissinger"], 529), 2400, 3320.0, -2, 184.70)
    add(make_card(IMG["mattis"], 520), 2400, 4020.0, -2, 185.78)
    add(make_card(IMG["perry"], 524), 2400, 4720.0, -2, 188.22)
    add(make_card(IMG["nunn"], 516), 2400, 5420.0, -2, 190.79)
    add(make_card(IMG["boies"], 432), 3350, 5525.0, -2, 193.08)
    add(make_card(IMG["walgreens"], 850), 3350, 4867.5, 2, 201.34)
    add(make_paper([('FORTY CENTRES', 31), ('MOSTLY ARIZONA', 27)], 510, 260), 3350, 4405.0, 2, 216.12)
    add(make_paper([('SAFEWAY', 34), ('350 MILLION · REPORTED', 24)], 510, 260), 3350, 4095.0, -2, 218.33)
    add(make_card(IMG["safeway"], 488), 3350, 3590.0, -2, 218.33)
    add(make_paper([('CLINICS NEVER OPENED', 27)], 510, 260), 3350, 3085.0, 2, 225.75)
    add(make_paper([('THE REPORTS', 31), ('MADE BY THERANOS', 24)], 510, 260), 3350, 2775.0, 2, 239.86)
    add(make_paper([('PFIZER LOGO', 31), ('NO ENDORSEMENT', 27)], 510, 260), 3350, 2465.0, -2, 242.94)
    add(make_card(IMG["pfizer_hq"], 850), 3350, 1996.5, 2, 242.94)
    # ---- CH 2 ----
    add(make_paper([('100 MILLION PROMISED', 27), ('100 THOUSAND REAL', 24)], 510, 260), 3350, 1528.0, -2, 259.64)
    add(make_card(IMG["holmes_2013"], 850), 3350, 1065.0, -2, 259.64)
    add(make_paper([('A THOUSAND TIMES LESS', 27)], 510, 260), 3350, 602.0, 2, 261.58)
    add(make_paper([('FIFTEEN OF 240', 31), ('ON THE EDISON', 27)], 510, 260), 3350, 292.0, -2, 281.59)
    add(make_paper([('SIEMENS', 34), ('COMMERCIAL MACHINES', 24)], 510, 260), 4300, 280.0, 2, 289.38)
    add(make_card(IMG["siemens"], 650), 4300, 785.0, 2, 289.38)
    add(make_paper([('DILUTED', 34), ('TOO SMALL TO TEST', 24)], 510, 260), 4300, 1290.0, -2, 300.18)
    add(make_card(IMG["holmes_shieber"], 850), 4300, 1749.0, -2, 300.18)
    # ---- CH 5 ----
    add(make_paper([('LESS RELIABLE', 31)], 510, 260), 4300, 2208.0, 2, 306.43)
    add(make_card(IMG["holmes_2014b"], 850), 4300, 2671.0, 2, 315.26)
    add(make_paper([('THE WARNINGS', 31), ('NOT ACTED ON', 27)], 510, 260), 4300, 3134.0, 2, 326.21)
    add(make_paper([('ONE TEST CLEARED', 27), ('HERPES VIRUS', 27)], 510, 260), 4300, 3444.0, -2, 337.05)
    add(make_card(IMG["fda"], 850), 4300, 3943.0, -2, 337.05)
    add(make_paper([('JULY 2015', 31)], 510, 260), 4300, 4442.0, 2, 338.60)
    add(make_paper([('15 OCTOBER 2015', 27), ('THE EXPOSE', 31)], 510, 260), 4300, 4752.0, 2, 351.64)
    add(make_card(IMG["wsj_building"], 488), 4300, 5257.0, 2, 354.81)
    add(make_card(IMG["tyler_shultz"], 433), 5250, 5525.0, -2, 374.52)
    add(make_paper([('ERIKA CHEUNG', 27), ('THE SECOND', 31)], 510, 260), 5250, 5020.0, 2, 379.94)
    add(make_card(IMG["boies2"], 446), 5250, 4515.0, 2, 390.54)
    add(make_paper([('PRIVATE INVESTIGATORS', 27)], 510, 260), 5250, 4010.0, 2, 395.44)
    add(make_paper([('GEORGE SHULTZ', 27), ('SIDED WITH HOLMES', 24)], 510, 260), 5250, 3700.0, -2, 409.59)
    add(make_card(IMG["george_shultz2"], 488), 5250, 3195.0, -2, 409.59)
    add(make_paper([('TWENTY-SIX YEARS OLD', 27)], 510, 260), 5250, 2690.0, 2, 418.06)
    add(make_paper([('NEWARK', 34), ('CALIFORNIA', 31)], 510, 260), 5250, 2380.0, 2, 434.86)
    add(make_card(IMG["newark"], 850), 5250, 1961.0, 2, 434.86)
    # ---- CH 2 ----
    add(make_paper([('IMMEDIATE JEOPARDY', 27)], 510, 260), 5250, 1542.0, -2, 438.80)
    add(make_paper([('ALL EDISON RESULTS', 27), ('2014-2015 VOIDED', 24)], 510, 260), 5250, 1232.0, -2, 450.03)
    add(make_card(IMG["phoenix_day2"], 850), 5250, 786.0, -2, 450.03)
    add(make_paper([('CORRECTED REPORTS', 27)], 510, 260), 5250, 340.0, 2, 456.79)
    add(make_card(IMG["phoenix"], 850), 6200, 469.0, 2, 464.56)
    add(make_paper([('1.5 MILLION TESTS', 27), ('175,000 PEOPLE', 27)], 510, 260), 6200, 968.0, 2, 469.87)
    add(make_card(IMG["phoenix2"], 850), 6200, 1438.5, 2, 469.87)
    add(make_paper([('TEN PERCENT', 31), ('VOIDED OR CORRECTED', 24)], 510, 260), 6200, 1909.0, 2, 477.06)
    # ---- CH 5 ----
    add(make_paper([('4.65 MILLION', 31), ('REFUNDED', 31)], 510, 260), 6200, 2219.0, -2, 481.17)
    add(make_paper([('WALGREENS ENDS IT', 27), ('JUNE 2016', 31)], 510, 260), 6200, 2529.0, -2, 486.44)
    add(make_card(IMG["walgreens2"], 850), 6200, 3028.0, -2, 486.44)
    add(make_paper([('SUED FOR 140 MILLION', 27)], 510, 260), 6200, 3527.0, 2, 494.17)
    add(make_paper([('CERTIFICATE REVOKED', 27)], 510, 260), 6200, 3837.0, -2, 505.81)
    add(make_card(IMG["walgreens_interior"], 850), 6200, 4336.0, 2, 505.81)
    add(make_paper([('BANNED TWO YEARS', 27)], 510, 260), 6200, 4835.0, 2, 513.28)
    add(make_paper([('SEC', 34), ('FRAUD CHARGES', 27)], 510, 260), 6200, 5145.0, -2, 522.48)
    add(make_card(IMG["sec_hq2"], 631), 7150, 5525.0, -2, 522.48)
    add(make_paper([('500,000 FINE', 31), ('TEN YEAR BAN', 27)], 510, 260), 7150, 5020.0, 2, 532.33)
    add(make_card(IMG["balwani"], 850), 7150, 4601.0, 2, 542.04)
    add(make_paper([('INDICTED', 34), ('JUNE 2018', 31)], 510, 260), 7150, 4182.0, 2, 542.85)
    add(make_paper([('TRIAL BEGINS', 31), ('AUGUST 2021', 27)], 510, 260), 7150, 3872.0, -2, 556.43)
    add(make_card(IMG["courtroom"], 850), 7150, 3374.5, -2, 556.43)
    add(make_paper([('SHE TOOK THE STAND', 27)], 510, 260), 7150, 2877.0, 2, 560.82)
    add(make_paper([('GUILTY', 34), ('FOUR COUNTS', 27)], 510, 260), 7150, 2567.0, -2, 577.40)
    add(make_card(IMG["holmes_2016"], 520), 7150, 2062.0, 2, 577.40)
    # ---- CH 2 ----
    add(make_paper([('NOT GUILTY', 31), ('PATIENT COUNTS', 24)], 510, 260), 7150, 1557.0, 2, 591.18)
    add(make_card(IMG["sanjose_courthouse"], 850), 7150, 1069.5, -2, 595.36)
    add(make_paper([('GUILTY ON ALL TWELVE', 27)], 510, 260), 7150, 582.0, -2, 600.08)
    add(make_paper([('FOUR PATIENT COUNTS', 27)], 510, 260), 8100, 280.0, 2, 604.97)
    add(make_paper([('ELEVEN YEARS', 31), ('THREE MONTHS', 27)], 510, 260), 8100, 590.0, 2, 614.97)
    add(make_card(IMG["holmes_carter"], 850), 8100, 1031.0, 2, 616.40)
    add(make_paper([('452 MILLION', 31), ('RESTITUTION', 27)], 510, 260), 8100, 1472.0, -2, 619.72)
    add(make_paper([('DISSOLVED', 34), ('SEPTEMBER 2018', 24)], 510, 260), 8100, 1782.0, 2, 633.88)
    # ---- CH 5 ----
    add(make_card(IMG["palo_alto2"], 850), 8100, 2201.0, -2, 636.23)
    add(make_card(IMG["bryan"], 850), 8100, 2809.0, 2, 648.92)
    add(make_paper([('FEBRUARY 2025', 31), ('APPEAL', 34)], 510, 260), 8100, 3308.0, 2, 659.32)
    add(make_paper([('CONVICTION UPHELD', 27)], 510, 260), 8100, 3618.0, -2, 662.01)
    add(make_paper([('THE VOIDED TESTS', 27), ('WERE REAL', 31)], 510, 260), 8100, 3928.0, -2, 667.97)
    add(make_card(IMG["lab3"], 850), 8100, 4391.0, -2, 667.97)
    add(make_paper([('IMMEDIATE JEOPARDY', 27), ('PATIENT HEALTH', 24)], 510, 260), 8100, 4854.0, 2, 678.29)
    add(make_card(IMG["stanford_church"], 850), 8100, 5317.5, 2, 689.68)
    add(make_paper([('FAKE IT TILL YOU MAKE IT', 24), ('NOT FOR MEDICINE', 24)], 510, 260), 9050, 5720.0, -2, 691.55)
    add(make_paper([('PRETENDING IS NEVER', 27), ('HARMLESS', 31)], 510, 260), 9050, 5410.0, 2, 699.03)
    add(make_paper([('THE PRESS', 31), ('DID ITS JOB', 27)], 510, 260), 9050, 5100.0, -2, 708.26)
    add(make_card(IMG["wsj_first"], 488), 9050, 4595.0, -2, 708.26)
    add(make_paper([('NOBODY DID THE WORK', 24), ('OF DISBELIEF', 27)], 510, 260), 9050, 4090.0, 2, 716.57)
    add(make_card(IMG["holmes_shieber2"], 850), 9050, 3643.0, 2, 717.99)
    add(make_paper([('THERANOS:', 31), ('A DROP OF BLOOD,', 24), ('A 9 BILLION DOLLAR LIE', 24)], 510, 260), 9050, 3196.0, 2, 722.28)
    add(make_paper([('THE WARNING', 31), ('A STORY NO ONE CHECKED', 24)], 510, 260), 9050, 2886.0, -2, 731.25)
    # no KILLED stamps in this film (no one was killed — the story is a
    # a fraud, not a murder).
    return [
           ]

SHAKE_TIMES = ()  # no stamps in this film (no one was killed)

def render(frames, out):
    bg = build_bg(); stamps = build()
    yy, xx = np.ogrid[:H, :W]; vig = 1 - .45*np.clip(((xx-W/2)/(W*.62))**2 + ((yy-H/2)/(H*.62))**2, 0, 1)
    vig = vig[..., None].astype(np.float32)
    grains = [rng.normal(0, 7, (H, W, 1)).astype(np.float32) for _ in range(6)]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in frames:
        t = fi / FPS; C = list(cam(t))
        for st in SHAKE_TIMES:  # stamp shakes
            if st < t < st+.35:
                k = (1-(t-st)/.35)*14; C[0] += k*math.sin(t*90)/C[2]; C[1] += k*math.cos(t*77)/C[2]
        frame = cv2.warpAffine(bg, world_M(C), (W, H), flags=cv2.INTER_LINEAR, borderValue=BOARD_BGR).astype(np.float32)
        for cd in CARDS:
            if t < cd["t0"]: continue
            u = (t - cd["t0"]) / .45
            sc = 1.12 - .12*backout(u); dy = -60*(1-ease(u))
            p = to_screen(cd["c"], C); r = max(cd["img"].shape[:2]) / R * C[2]
            if p[0]+r < 0 or p[0]-r > W or p[1]+r < 0 or p[1]-r > H: continue
            im = cd["img"]
            if u < 1:
                im = im.copy(); im[..., 3] = (im[..., 3] * ss(u*1.6)).astype(np.uint8)
            blend(frame, im, card_M(dict(cd, img=im), C, sc, dy))
        for (stamp, c, rot, t0, t1) in stamps:
            if t > t0:
                im = stamp
                if t1 is not None and t > t1 - 0.5:
                    # fade out over the last 0.5 s before t1 (the card that
                    # covers this stamp's position arrives at t1) — same
                    # alpha-scaling pattern as the card drop-in.
                    fade = 1 - ss((t - (t1 - 0.5)) / 0.5)
                    if fade <= 0: continue
                    im = stamp.copy(); im[..., 3] = (im[..., 3] * fade).astype(np.uint8)
                u = (t-t0)/.2; sc = 1.6 - .6*backout(u, 2.2)
                sd = dict(img=im, c=c, rot=rot)
                blend(frame, im, card_M(sd, C, sc))
        frame = np.clip(frame, 0, 255).astype(np.uint8)
        frame = draw_overlays(frame, t, C)
        frame = screen_overlays(frame, t)
        f = frame.astype(np.float32)
        # (Theranos) NO RGB split on stamp slams (positional shake only).
        f = f * vig + grains[fi % 6]
        if t < .5: f *= t/.5
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "stills":
        ts = [float(x) for x in sys.argv[2].split(",")]
        render([int(t*FPS) for t in ts], "stills.mp4")
    else:
        render(range(int(sys.argv[2]), int(sys.argv[3])), sys.argv[4])
