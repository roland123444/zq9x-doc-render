"""Carlos Ghosn — board engine (video #9 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly.

Stamps: none in this film (nobody was killed). Marks: one red X on the
disputed plot claim (L19 "A PLOT", 323.85 — Nissan denies it), two red
underlines on the big spoken sums (L5 "TWENTY BILLION FRANCS", 83.96;
L13 "EIGHTY MILLION DOLLARS", 220.07).

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (712.26 s, 21,367 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 707.26, reveal zoom-out at 698.69.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    ataturk="ataturk.jpg",
    beirut="beirut.jpg",
    beirut_corniche="beirut_corniche.jpg",
    boston="boston.jpg",
    brussels="brussels.jpg",
    challenger="challenger.jpg",
    detention="detention.jpg",
    ghosn_2007="ghosn_2007.jpg",
    ghosn_2010="ghosn_2010.jpg",
    ghosn_2013="ghosn_2013.jpg",
    ghosn_2014="ghosn_2014.jpg",
    ghosn_norway="ghosn_norway.jpg",
    haneda="haneda.jpg",
    interpol="interpol.jpg",
    kansai="kansai.jpg",
    michelin_hq="michelin_hq.jpg",
    mitsubishi_hq="mitsubishi_hq.jpg",
    muscat="muscat.jpg",
    music_box="music_box.jpg",
    nissan_hq="nissan_hq.jpg",
    nissan_hq_2022="nissan_hq_2022.jpg",
    nissan_leaf="nissan_leaf.jpg",
    oppama="oppama.jpg",
    paris="paris.jpg",
    renault_hq="renault_hq.jpg",
    rio="rio.jpg",
    shinkansen="shinkansen.jpg",
    tokyo="tokyo.jpg",
    tokyo_court="tokyo_court.jpg",
    yokohama="yokohama.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "tokyo.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "tokyo.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 712.26  # 21,367 frames; voice 712.26, no prepend (no warning/disclaimer cards)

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
WW, WH = 15000, 6000
R = 2.0  # card pixels per world unit
REVEAL_T = 693.46  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# No map in this film (Ghosn: no map card). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# No map in this film (Ghosn: no map card — the escape route is carried
# by place photos + papers). No pins, no route, no circles.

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
    # No map in this film (Ghosn: no map card) — bare board.
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    # ---- chapter region panels (BGR) ----
    # CH 2 Paper Press: cream grid paper
    cv2.rectangle(bg, (2750, 200), (4850, 1800), (207, 230, 239), -1)
    for gy in range(252, 1800, 52):
        cv2.line(bg, (2750, gy), (4850, gy), (176, 196, 205), 2)
    cv2.rectangle(bg, (2750, 200), (4850, 1800), (140, 160, 170), 4)
    # CH 4 Scrapbook Dossier: charcoal board
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (36, 32, 30), -1)
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (70, 66, 62), 3)
    # CH 5 Digital Coda: black board + thin cream rules
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (10, 10, 8), -1)
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (50, 50, 48), 3)
    for ry in (2300, 3050, 3800):
        cv2.line(bg, (3500, ry), (4800, ry), (214, 234, 240), 2)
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
     (0.00, 2600, 1086.5, 0.85, -2),
     (5.57, 2600, 496.0, 1.05, -2),
     (10.79, 2600.0, 1135.0, 0.70, 3),
     (12.29, 2600, 1086.5, 0.80, 3),
     (12.64, 2600, 1183.5, 1.05, 2),
     (15.29, 2600, 496.0, 1.05, -2),
     (19.26, 2600, 2448.0, 1.05, 2),
     (21.76, 2600.0, 2785.0, 0.95, -3),
     (23.26, 2600, 2672.0, 0.80, 3),
     (26.26, 2600, 2448.0, 1.05, -2),
     (35.76, 3550, 541.5, 1.05, 2),
     (38.26, 3075.0, 2477.5, 0.95, -2),
     (39.76, 3550, 1453.0, 0.80, 2),
     (40.36, 3550, 1229.0, 1.05, -3),
     (42.27, 3550, 1916.5, 1.05, 3),
     (42.76, 3550, 541.5, 1.05, -3),
     (52.65, 3550, 3134.0, 1.05, 3),
     (55.15, 3550.0, 4064.0, 0.48, 2),
     (56.93, 3550, 3903.5, 1.05, -2),
     (59.43, 3550.0, 4672.8, 0.58, -3),
     (60.93, 3550, 3134.0, 1.05, -2),
     (62.04, 3550, 4520.0, 1.05, 2),
     (70.67, 2600, 3670.5, 1.05, 2),
     (79.99, 2600.0, 4571.8, 0.95, 3),
     (83.46, 3075.0, 4996.5, 0.67, 3),
     (84.96, 2600, 4521.5, 0.80, -2),
     (86.36, 2600, 4398.0, 1.05, -3),
     (87.96, 2600, 3670.5, 1.05, 2),
     (92.24, 4500, 578.0, 1.05, -3),
     (94.85, 4500.0, 1115.5, 0.95, 3),
     (99.91, 4500, 1026.0, 0.80, -2),
     (102.91, 4500, 578.0, 1.05, 2),
     (111.96, 4500, 2201.5, 1.05, -3),
     (114.46, 4500.0, 2699.8, 0.95, 3),
     (115.96, 4500, 2649.5, 0.80, -2),
     (118.96, 4500, 2201.5, 1.05, 2),
     (128.80, 4025.0, 4375.0, 0.91, -2),
     (131.80, 4500, 3714.0, 1.05, -3),
     (134.30, 4500.0, 4196.0, 0.95, 3),
     (139.66, 4500, 4162.0, 0.80, -2),
     (142.66, 4500, 3714.0, 1.05, 2),
     (153.56, 4975.0, 855.0, 0.82, 2),
     (155.99, 5450, 541.5, 1.05, -3),
     (158.49, 5450.0, 1060.8, 0.95, 3),
     (159.99, 5450, 989.5, 0.80, -2),
     (162.99, 5450, 541.5, 1.05, 2),
     (164.43, 5450.0, 1371.8, 0.50, -2),
     (165.87, 5450, 2202.0, 1.05, -3),
     (174.37, 5450.0, 2737.0, 0.95, 3),
     (178.99, 5450, 2650.0, 0.80, -2),
     (181.99, 5450, 2202.0, 1.05, 2),
     (185.01, 4975.0, 4120.0, 0.72, -3),
     (198.24, 5450, 3899.0, 1.05, -3),
     (200.74, 5450.0, 4212.5, 0.95, 3),
     (204.74, 6400, 579.5, 1.05, -2),
     (207.24, 6400.0, 893.8, 0.95, 2),
     (208.74, 6400, 803.5, 0.80, -3),
     (211.74, 6400, 579.5, 1.05, 3),
     (215.66, 6162.5, 1437.5, 0.50, 2),
     (219.57, 5925.0, 2295.5, 0.93, 3),
     (231.99, 6400, 1798.5, 1.05, -2),
     (234.49, 6400.0, 2317.8, 0.95, 2),
     (235.99, 6400, 2246.5, 0.80, -3),
     (236.47, 5925.0, 4042.0, 0.91, -2),
     (238.78, 6400, 3511.0, 1.05, 3),
     (241.28, 6400.0, 3848.0, 0.95, -2),
     (242.78, 6400, 3735.0, 0.80, 2),
     (245.78, 6400, 3511.0, 1.05, -3),
     (257.13, 7350, 625.0, 1.05, 3),
     (259.63, 7350.0, 1186.0, 0.95, -2),
     (268.24, 7350, 1073.0, 0.80, 2),
     (271.24, 7350, 625.0, 1.05, -3),
     (272.72, 6400, 3511.0, 1.05, -3),
     (274.20, 6400, 4778.0, 1.05, 3),
     (276.70, 6400.0, 5074.5, 0.95, -2),
     (278.20, 6400, 5002.0, 0.80, 2),
     (281.20, 6400, 4778.0, 1.05, -3),
     (292.37, 7350, 2340.0, 1.05, 3),
     (294.87, 7350.0, 2860.5, 0.95, -2),
     (302.62, 7350, 2788.0, 0.80, 2),
     (306.37, 6875.0, 4753.5, 0.95, 2),
     (307.56, 7350, 4055.0, 1.05, -3),
     (310.06, 7350.0, 4616.0, 0.95, 3),
     (320.22, 7350, 4503.0, 0.80, -2),
     (326.73, 8300, 578.0, 1.05, 2),
     (329.23, 8300.0, 1115.5, 0.95, -3),
     (337.99, 8300, 1026.0, 0.80, 3),
     (340.99, 8300, 578.0, 1.05, -2),
     (342.55, 8300.0, 1410.8, 0.45, 3),
     (344.11, 8300, 2243.5, 1.05, 2),
     (347.06, 8300.0, 2762.8, 0.95, -3),
     (360.61, 8300, 2691.5, 0.80, 3),
     (363.03, 8300, 2243.5, 1.05, -2),
     (364.24, 8300.0, 3035.3, 0.50, 2),
     (365.45, 8300, 3827.0, 1.05, -2),
     (368.16, 8300.0, 4323.5, 0.95, 2),
     (375.96, 8300, 4275.0, 0.80, -3),
     (379.08, 8775.0, 809.5, 0.85, -3),
     (391.34, 9250, 496.0, 1.05, 3),
     (393.84, 9250.0, 992.5, 0.95, -2),
     (395.34, 9250, 944.0, 0.80, 2),
     (397.43, 9250, 496.0, 1.05, 2),
     (398.48, 9250.0, 1265.0, 0.45, -3),
     (399.52, 9250, 2034.0, 1.05, -3),
     (408.03, 9250, 2676.0, 1.05, 3),
     (416.91, 9250, 3447.0, 1.05, -2),
     (419.41, 9250.0, 3784.0, 0.95, 2),
     (420.91, 9250, 3671.0, 0.80, -3),
     (423.91, 9250, 3447.0, 1.05, 3),
     (431.04, 8775.0, 4564.5, 0.51, 3),
     (436.42, 8300, 3827.0, 1.05, -3),
     (441.80, 9250, 4711.5, 1.05, -2),
     (444.30, 9250.0, 5006.8, 0.95, 2),
     (445.80, 9250, 4935.5, 0.80, -3),
     (448.60, 10200, 541.5, 1.05, 3),
     (451.10, 10200.0, 1060.8, 0.95, -2),
     (464.28, 10200.0, 1060.8, 0.87, -2),
     (466.16, 10200, 2125.0, 1.05, 2),
     (469.45, 10200.0, 2397.5, 0.95, -3),
     (470.95, 10200, 2349.0, 0.80, 3),
     (473.95, 10200, 2125.0, 1.05, -2),
     (482.27, 9725.0, 3690.5, 0.84, 2),
     (484.53, 10200, 3302.0, 1.05, 2),
     (487.03, 10200.0, 3842.0, 0.95, -3),
     (488.53, 10200, 3750.0, 0.80, 3),
     (491.53, 10200, 3302.0, 1.05, -2),
     (502.20, 11150, 625.0, 1.05, 2),
     (506.54, 11150.0, 962.0, 0.95, -3),
     (508.04, 11150, 849.0, 0.80, 3),
     (511.04, 11150, 625.0, 1.05, -2),
     (520.88, 11150, 1773.0, 1.05, 2),
     (528.92, 11150.0, 2234.0, 0.95, -3),
     (533.70, 11150, 2221.0, 0.80, 3),
     (537.31, 11150, 3285.5, 1.05, -2),
     (539.81, 11150.0, 3804.8, 0.95, 2),
     (548.79, 11150, 3733.5, 0.80, -3),
     (551.79, 11150, 3285.5, 1.05, 3),
     (555.60, 12100, 625.0, 1.05, -2),
     (558.10, 12100.0, 1186.0, 0.95, 2),
     (569.08, 12100, 1073.0, 0.80, -3),
     (571.61, 11625.0, 3106.8, 0.89, -3),
     (573.70, 12100, 2337.5, 1.05, 3),
     (576.20, 12100.0, 2856.8, 0.95, -2),
     (584.38, 12100, 2785.5, 0.80, 2),
     (589.22, 12100, 3921.0, 1.05, -3),
     (591.90, 12100.0, 4417.5, 0.95, 3),
     (600.90, 12100, 4369.0, 0.80, -2),
     (603.90, 12100, 3921.0, 1.05, 2),
     (609.52, 13050, 625.0, 1.05, -3),
     (613.65, 13050.0, 1186.0, 0.95, 3),
     (621.70, 13050, 1073.0, 0.80, -2),
     (622.33, 13050, 625.0, 1.05, 3),
     (622.64, 13050.0, 1460.2, 0.45, 3),
     (622.96, 13050, 2295.5, 1.05, 2),
     (625.46, 13050.0, 2793.8, 0.95, -3),
     (630.73, 13050, 2743.5, 0.80, 3),
     (633.73, 13050, 2295.5, 1.05, -2),
     (638.16, 13050.0, 3107.3, 0.50, -2),
     (642.59, 13050, 3919.0, 1.05, 2),
     (645.51, 13050.0, 4456.5, 0.95, -3),
     (654.59, 13050, 4367.0, 0.80, 3),
     (657.59, 13050, 3919.0, 1.05, -2),
     (661.22, 14000, 625.0, 1.05, 2),
     (666.77, 14000.0, 1186.0, 0.95, -3),
     (674.78, 14000, 1073.0, 0.80, 3),
     (674.81, 13525.0, 2695.2, 0.72, 3),
     (676.07, 14000, 2421.0, 1.05, -2),
     (678.57, 14000.0, 2982.0, 0.95, 2),
     (688.93, 14000, 2869.0, 0.80, -3),
     (693.46, 14000, 4133.5, 1.05, 2),
     (698.69, 7500, 3000, 0.13, 0),
     (707.26, 7500, 3000, 0.13, 0),
     (712.26, 7500, 3000, 0.13, 0),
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
        ((2600, 757.0), 'HIDDEN IN A BOX', 5.57, (-221.5, 18)),
        ((2600, 2838.0), 'CARLOS GHOSN', 19.26, (-180.0, 18)),
        ((3550, 848.0), 'BORN IN BRAZIL', 35.76, (-207.5, 18)),
        ((3550, 3477.0), 'MICHELIN', 52.65, (-125.0, 18)),
        ((2600, 3935.0), 'LE COST KILLER', 70.67, (-207.5, 18)),
        ((4500, 921.0), 'NISSAN', 92.24, (-97.0, 18)),
        ((4500, 2466.0), 'THE REVIVAL PLAN', 111.96, (-235.0, 18)),
        ((4500, 3946.0), 'NISSAN LEAF', 131.80, (-166.0, 18)),
        ((5450, 848.0), 'TWO COMPANIES', 155.99, (-194.0, 18)),
        ((5450, 2540.0), 'MITSUBISHI', 165.87, (-152.5, 18)),
        ((5450, 4242.0), 'YOKOHAMA', 198.24, (-125.0, 18)),
        ((6400, 924.0), 'HANEDA 2018', 204.74, (-166.0, 18)),
        ((6400, 2105.0), 'OMAN', 231.99, (-69.5, 18)),
        ((6400, 3901.0), 'DISMISSED', 238.78, (-138.5, 18)),
        ((7350, 1015.0), 'GREG KELLY', 257.13, (-152.5, 18)),
        ((6400, 5087.0), '108 DAYS', 274.20, (-125.0, 18)),
        ((7350, 2649.0), 'BAIL', 292.37, (-69.5, 18)),
        ((7350, 4445.0), 'RE-ARRESTED', 307.56, (-166.0, 18)),
        ((8300, 921.0), 'A PLOT', 326.73, (-97.0, 18)),
        ((8300, 2550.0), 'PARIS', 344.11, (-83.5, 18)),
        ((8300, 4088.0), 'HE RAN', 365.45, (-97.0, 18)),
        ((9250, 757.0), 'MICHAEL TAYLOR', 391.34, (-207.5, 18)),
        ((9250, 2295.0), 'THE BULLET TRAIN', 399.52, (-235.0, 18)),
        ((9250, 3837.0), 'THE MUSIC BOX', 416.91, (-194.0, 18)),
        ((9250, 5018.0), 'KANSAI', 441.80, (-97.0, 18)),
        ((10200, 848.0), 'ISTANBUL', 448.60, (-125.0, 18)),
        ((10200, 2386.0), 'BEIRUT', 466.16, (-97.0, 18)),
        ((10200, 3650.0), 'INTERPOL', 484.53, (-125.0, 18)),
        ((11150, 1015.0), 'I FLED INJUSTICE', 502.20, (-235.0, 18)),
        ((11150, 1963.0), 'MASSACHUSETTS', 520.88, (-194.0, 18)),
        ((11150, 3592.0), 'TURKEY', 537.31, (-97.0, 18)),
        ((12100, 1015.0), 'GREG KELLY', 555.60, (-152.5, 18)),
        ((12100, 2644.0), '$1.3 MILLION', 573.70, (-180.0, 18)),
        ((12100, 4182.0), 'THE LAWSUIT', 589.22, (-166.0, 18)),
        ((13050, 1015.0), '43% TO 15%', 609.52, (-152.5, 18)),
        ((13050, 2560.0), 'FRANCE', 622.96, (-97.0, 18)),
        ((13050, 4262.0), 'BEIRUT', 642.59, (-97.0, 18)),
        ((14000, 1015.0), 'SAVIOUR OR THIEF', 661.22, (-235.0, 18)),
        ((14000, 2811.0), 'WHAT IS CERTAIN', 676.07, (-221.5, 18)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = []
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = []          # no circles in this film
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((8162.6, 1113.0), 50.8, 21.1, 323.85, .9)]   # "A PLOT" (323.85)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((2381.0, 5395.9), (2720.9, 5395.9), 83.96, .5),   # TWENTY BILLION FRANCS (83.96, card landing)
              ((6181.0, 2311.9), (6537.1, 2311.9), 220.07, .5)]   # EIGHTY MILLION DOLLARS (220.07, card landing)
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
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u + math.sin(u*math.pi)*25*z)
        d.line([a, b], fill=RED+(230,), width=max(2, int(4*z)))
        for p in (a, b): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))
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
        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*8)); s = txt[:n]
        if n < len(txt) or (t - t0 < 5 and int((t - t0) * 2) % 2 == 0): s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+30)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+64], fill=(14, 14, 14, LA))
        d.text((q[0], q[1]+2), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)


# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(0.0, 3.0, "THE OUTSIDER", "TOKYO · 29 DECEMBER 2019"),
                 (89.41, 92.41, "THE SAVIOUR", "YOKOHAMA · 1999"),
                 (200.64, 203.64, "THE ARREST", "HANEDA · 19 NOVEMBER 2018"),
                 (378.33, 381.33, "THE ESCAPE", "TOKYO · 29 DECEMBER 2019"),
                 (515.93, 518.93, "THE AFTERMATH", "BEIRUT · 2020–2025")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('2019', 1.31, 3.2), ('1954', 36.34, 3.2), ('1978', 53.29, 3.2), ('1996', 69.32, 3.2), ('1999', 89.82, 3.2), ('2001', 126.06, 3.2), ('2000', 130.98, 3.2), ('2001', 146.81, 2.04), ('2005', 149.0, 3.2), ('2016', 162.4, 3.2), ('2017', 172.72, 3.2), ('2018', 202.42, 3.2), ('2019', 245.46, 3.2), ('2019', 289.72, 3.2), ('2019', 345.56, 3.2), ('2020', 483.5, 3.2), ('2020', 522.09, 3.2), ('2021', 526.57, 3.2), ('2022', 557.08, 3.2), ('2023', 586.23, 3.2), ('2023', 608.01, 3.2), ('2025', 629.48, 3.2)]
TITLE_T = 707.26

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (centred y=400, 230 pt; y=130,
    # 150 pt when a chapter card is also showing), white on a black bar,
    # red rule underneath, alpha ramp in/out .4 s. Title at 707.26.
    out = img
    for (c0, c1, title, sub) in CHAPTER_CARDS:
        if c0 <= t < c1:
            a = ss((t-c0)/.6) * (1-ss((t-(c1-.6))/.6))
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(115*a)))
            al = int(255*a)
            text_center(d, 420, title, font(SERIF, 92), (242, 238, 228, al))
            text_center(d, 560, sub, font(MONO, 30), (208, 49, 45, al))
            out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).astype(np.float32)
    for (ys, yt0, ydur) in YEAR_CARDS:
        if yt0 <= t < yt0 + ydur:
            a = ss((t-yt0)/.4) * (1-ss((t-(yt0+ydur-0.4))/.4))
            ch_at_t0 = any(c[0] < yt0 < c[1]+0.2 for c in CHAPTER_CARDS)
            ysize = 150 if ch_at_t0 else 230
            yy = 130 if ch_at_t0 else 400
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f = font(SERIF, ysize)
            w = f.getbbox(ys)[2]
            d.rectangle([((W-w)/2-40, yy-20), ((W+w)/2+40, yy+ysize+40)], fill=(10, 10, 10, int(160*a)))
            d.text(((W-w)/2, yy), ys, font=f, fill=(242, 238, 228, al))
            d.line([((W-w)/2, yy+ysize+20), ((W+w)/2, yy+ysize+20)], fill=RED+(al,), width=6)
            out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).astype(np.float32)
            break
    if t >= TITLE_T:
        a = ss((t-TITLE_T)/1.2)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(178*a)))
        al = int(255*a)
        text_center(d, 380, "CARLOS GHOSN:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "THE CEO WHO ESCAPED JAPAN", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "HIDDEN IN A MUSIC BOX", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-711.66)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE OUTSIDER: No map board (photos + papers only, 15000x6000) ----
    add(make_card(IMG["tokyo"], 875), 2600, 496.0, -2, 5.57)
    add(make_paper([('HIDDEN IN A BOX', 31), ('ON A PRIVATE JET', 27)], 510, 298), 2600, 1774.0, 2, 11.29)
    add(make_card(IMG["challenger"], 875), 2600, 1183.5, -2, 12.64)
    # ---- CH 4 ----
    add(make_card(IMG["ghosn_2014"], 750), 2600, 2448.0, 2, 19.26)
    add(make_paper([('THE OUTSIDER', 31), ('WHO SAVED NISSAN', 27)], 510, 298), 2600, 3122.0, 2, 20.58)
    # ---- CH 2 ----
    add(make_card(IMG["rio"], 875), 3550, 541.5, -2, 35.76)
    # ---- CH 5 ----
    add(make_paper([('BORN IN BRAZIL', 31), ('1954', 34)], 510, 298), 3550, 2507.0, 2, 36.68)
    # ---- CH 2 ----
    add(make_card(IMG["beirut"], 875), 3550, 1229.0, -2, 40.36)
    add(make_card(IMG["paris"], 875), 3550, 1916.5, -2, 42.27)
    # ---- CH 5 ----
    add(make_paper([('MICHELIN', 34), ('1978', 34)], 510, 298), 3550, 4994.0, -2, 52.65)
    add(make_card(IMG["michelin_hq"], 875), 3550, 3134.0, 2, 52.65)
    add(make_paper([('TWO YEARS', 31), ('BRAZIL TO AMERICA', 24)], 510, 298), 3550, 5442.0, 2, 56.93)
    add(make_card(IMG["rio"], 875), 3550, 3903.5, 2, 56.93)
    add(make_card(IMG["boston"], 875), 3550, 4520.0, 2, 62.04)
    # ---- CH 4 ----
    add(make_card(IMG["renault_hq"], 875), 2600, 3670.5, -2, 70.67)
    add(make_paper([('LE COST KILLER', 34)], 510, 298), 2600, 5025.0, 2, 80.49)
    add(make_paper([('TWENTY BILLION FRANCS', 27), ('CUT IN THREE YEARS', 27)], 510, 298), 2600, 5473.0, -2, 83.96)
    add(make_card(IMG["brussels"], 875), 2600, 4398.0, -2, 86.36)
    # ---- CH 2 ----
    add(make_card(IMG["nissan_hq"], 875), 4500, 578.0, 2, 92.24)
    add(make_paper([('FIVE BILLION DOLLARS', 31), ('FOR A THIRD OF NISSAN', 24)], 510, 298), 4500, 1205.0, 2, 94.35)
    add(make_paper([('TWENTY-TWO BILLION', 31), ('DOLLARS OF DEBT', 27)], 510, 298), 4500, 1653.0, -2, 98.91)
    # ---- CH 5 ----
    add(make_paper([('THE NISSAN REVIVAL PLAN', 27), ('OCTOBER 1999', 27)], 510, 298), 4500, 2750.0, -2, 111.96)
    add(make_card(IMG["oppama"], 875), 4500, 2201.5, -2, 111.96)
    add(make_paper([('TWENTY-ONE THOUSAND', 27), ('JOBS CUT', 31)], 510, 298), 4500, 3198.0, 2, 114.59)
    add(make_paper([('PROFITABLE AGAIN', 31), ('IN EIGHTEEN MONTHS', 27)], 510, 298), 4500, 4230.0, -2, 129.30)
    add(make_card(IMG["nissan_leaf"], 875), 4500, 3714.0, 2, 131.80)
    add(make_paper([('A COMIC BOOK HERO', 31)], 510, 298), 4500, 4678.0, 2, 138.66)
    # ---- CH 2 ----
    add(make_paper([('TWO CAR COMPANIES', 31), ('ONE MAN', 27)], 510, 298), 5450, 1132.0, -2, 154.06)
    add(make_card(IMG["paris"], 875), 5450, 541.5, -2, 155.99)
    add(make_paper([('PARIS AND TOKYO', 31)], 510, 298), 5450, 1580.0, 2, 156.45)
    # ---- CH 5 ----
    add(make_card(IMG["mitsubishi_hq"], 875), 5450, 2202.0, 2, 165.87)
    add(make_paper([('TEN POINT SIX MILLION', 27), ('CARS A YEAR', 31)], 510, 298), 5450, 2824.0, 2, 174.87)
    add(make_paper([('ALMOST AS MANY AS', 27), ('VOLKSWAGEN AND TOYOTA', 24)], 510, 298), 5450, 3272.0, -2, 177.99)
    add(make_paper([('THE MERGER', 31), ('PARIS VS YOKOHAMA', 27)], 510, 298), 5450, 4526.0, 2, 185.51)
    add(make_card(IMG["yokohama"], 875), 5450, 3899.0, -2, 198.24)
    # ---- CH 2 ----
    add(make_paper([('NINETEENTH OF NOVEMBER', 27), ('TWENTY EIGHTEEN', 27)], 510, 298), 6400, 1208.0, 2, 201.22)
    add(make_card(IMG["haneda"], 875), 6400, 579.5, 2, 204.74)
    # ---- CH 5 ----
    add(make_paper([('EIGHTY MILLION DOLLARS', 27), ('HIDDEN PAY', 31)], 510, 298), 6400, 2389.0, -2, 220.07)
    add(make_paper([('FIVE MILLION DOLLARS', 27), ('THE OMAN DEALER', 27)], 510, 298), 6400, 2837.0, 2, 231.99)
    # ---- CH 2 ----
    add(make_card(IMG["muscat"], 875), 6400, 1798.5, -2, 231.99)
    # ---- CH 5 ----
    add(make_paper([('DISMISSED', 34), ('TWENTY-SECOND OF NOVEMBER', 24)], 510, 298), 6400, 4185.0, 2, 236.97)
    add(make_card(IMG["nissan_hq_2022"], 627), 6400, 3511.0, 2, 238.78)
    # ---- CH 2 ----
    add(make_paper([('GREG KELLY', 31), ('ARRESTED TOO', 27)], 510, 298), 7350, 1299.0, -2, 257.13)
    add(make_card(IMG["tokyo_court"], 502), 7350, 625.0, -2, 257.13)
    add(make_paper([('THREE YEARS', 31), ('FIGHTING THE CASE', 27)], 510, 298), 7350, 1747.0, 2, 267.24)
    # ---- CH 5 ----
    add(make_card(IMG["detention"], 875), 6400, 4778.0, 2, 274.20)
    add(make_paper([('A HUNDRED AND EIGHT DAYS', 27)], 510, 298), 6400, 5371.0, 2, 275.08)
    add(make_card(IMG["detention"], 875), 7350, 2340.0, -2, 292.37)
    add(make_paper([('A BILLION YEN', 31), ('ABOUT NINE MILLION DOLLARS', 24)], 510, 298), 7350, 2933.0, -2, 292.82)
    add(make_paper([('NO CONTACT', 31), ('WITH HIS WIFE CAROLE', 27)], 510, 298), 7350, 3381.0, 2, 301.62)
    add(make_paper([('RE-ARRESTED', 34), ('FOURTH OF APRIL', 27)], 510, 298), 7350, 4729.0, -2, 306.87)
    add(make_card(IMG["tokyo_court"], 502), 7350, 4055.0, 2, 307.56)
    add(make_paper([('A HUNDRED AND THIRTY DAYS', 27), ('LOCKED UP', 31)], 510, 298), 7350, 5177.0, 2, 319.22)
    # ---- CH 2 ----
    add(make_paper([('A PLOT', 34), ('GHOSN SAID', 27)], 510, 298), 8300, 1205.0, -2, 323.85)
    add(make_card(IMG["nissan_hq"], 875), 8300, 578.0, -2, 326.73)
    add(make_paper([('THE TRUTH', 31), ('NEVER TESTED', 27)], 510, 298), 8300, 1653.0, 2, 336.99)
    # ---- CH 5 ----
    add(make_card(IMG["paris"], 875), 8300, 2243.5, 2, 344.11)
    add(make_paper([('ELEVEN MILLION EUROS', 27), ('QUESTIONABLE SPENDING', 24)], 510, 298), 8300, 2834.0, -2, 347.56)
    add(make_paper([('FRANCE WAS WAITING', 31)], 510, 298), 8300, 3282.0, 2, 359.61)
    add(make_card(IMG["tokyo"], 875), 8300, 3827.0, -2, 365.45)
    add(make_paper([('NINETY-NINE IN A HUNDRED', 27), ('PROSECUTORS WIN', 27)], 510, 298), 8300, 4372.0, -2, 367.66)
    add(make_paper([('SIXTY-FIVE YEARS OLD', 27), ('AND HE RAN', 31)], 510, 298), 8300, 4820.0, 2, 374.96)
    # ---- CH 2 ----
    add(make_paper([('MICHAEL TAYLOR', 31), ('FORMER GREEN BERET', 27)], 510, 298), 9250, 1041.0, -2, 379.58)
    add(make_card(IMG["beirut"], 875), 9250, 496.0, 2, 391.34)
    add(make_paper([('CAROLE GAVE', 31), ('HER BLESSING', 27)], 510, 298), 9250, 1489.0, 2, 392.86)
    # ---- CH 5 ----
    add(make_card(IMG["tokyo"], 875), 9250, 2034.0, -2, 399.52)
    add(make_card(IMG["shinkansen"], 875), 9250, 2676.0, -2, 408.03)
    add(make_card(IMG["music_box"], 734), 9250, 3447.0, 2, 416.91)
    add(make_paper([('AUDIO-EQUIPMENT CASE', 27), ('AS REPORTED', 27)], 510, 298), 9250, 4121.0, 2, 418.82)
    add(make_paper([('TOO BIG', 31), ('FOR THE X-RAY MACHINES', 27)], 510, 298), 9250, 5302.0, 2, 431.54)
    add(make_card(IMG["kansai"], 875), 9250, 4711.5, -2, 441.80)
    # ---- CH 2 ----
    add(make_card(IMG["ataturk"], 875), 10200, 541.5, 2, 448.60)
    add(make_paper([('FIVE FIFTEEN', 31), ('IN THE MORNING', 27)], 510, 298), 10200, 1132.0, 2, 449.28)
    add(make_paper([('NO EXTRADITION TREATY', 27), ('WITH JAPAN', 27)], 510, 298), 10200, 1580.0, -2, 464.78)
    # ---- CH 5 ----
    add(make_card(IMG["beirut"], 875), 10200, 2125.0, -2, 466.16)
    add(make_paper([('THREE PASSPORTS', 31)], 510, 298), 10200, 2670.0, 2, 469.95)
    add(make_paper([('SECOND OF JANUARY', 27), ('TWENTY TWENTY', 27)], 510, 298), 10200, 3934.0, 2, 482.77)
    add(make_paper([('INTERPOL', 34), ('RED NOTICE', 31)], 510, 298), 10200, 4382.0, -2, 484.53)
    add(make_card(IMG["interpol"], 875), 10200, 3302.0, 2, 484.53)
    # ---- CH 2 ----
    add(make_card(IMG["ghosn_2007"], 530), 11150, 625.0, -2, 502.20)
    add(make_paper([('I FLED INJUSTICE', 31)], 510, 298), 11150, 1299.0, 2, 507.04)
    add(make_card(IMG["boston"], 875), 11150, 1773.0, 2, 520.88)
    # ---- CH 5 ----
    add(make_paper([('MICHAEL TAYLOR', 31), ('TWO YEARS', 27)], 510, 298), 11150, 2247.0, -2, 529.42)
    add(make_paper([('PETER TAYLOR', 31), ('TWENTY MONTHS', 27)], 510, 298), 11150, 2695.0, 2, 532.70)
    add(make_paper([('TURKISH COURT', 31), ('FOUR YEARS, TWO MONTHS', 24)], 510, 298), 11150, 3876.0, -2, 537.31)
    add(make_card(IMG["ataturk"], 875), 11150, 3285.5, -2, 537.31)
    add(make_paper([('FALSIFIED', 31), ('THE FLIGHT PAPERS', 27)], 510, 298), 11150, 4324.0, 2, 547.79)
    # ---- CH 2 ----
    add(make_paper([('GREG KELLY', 31), ('SIX MONTHS, SUSPENDED', 24)], 510, 298), 12100, 1299.0, -2, 554.18)
    add(make_card(IMG["tokyo_court"], 502), 12100, 625.0, 2, 555.60)
    add(make_paper([('NISSAN FINED', 31), ('TWO HUNDRED MILLION YEN', 24)], 510, 298), 12100, 1747.0, 2, 568.08)
    # ---- CH 5 ----
    add(make_paper([('ONE POINT THREE MILLION', 27), ('FOR THE ESCAPE', 27)], 510, 298), 12100, 2928.0, -2, 572.11)
    add(make_card(IMG["challenger"], 875), 12100, 2337.5, -2, 573.70)
    add(make_paper([('HELD AS A HOSTAGE', 31), ('TAYLOR SAID', 27)], 510, 298), 12100, 3376.0, 2, 583.38)
    add(make_card(IMG["beirut"], 875), 12100, 3921.0, 2, 589.22)
    add(make_paper([('A BILLION DOLLARS', 31), ('THE LAWSUIT', 27)], 510, 298), 12100, 4466.0, -2, 592.40)
    add(make_paper([('A CLAIM', 31), ('NOT A JUDGMENT', 27)], 510, 298), 12100, 4914.0, 2, 599.90)
    # ---- CH 2 ----
    add(make_card(IMG["nissan_hq_2022"], 627), 13050, 625.0, -2, 609.52)
    add(make_paper([('FORTY-THREE TO FIFTEEN', 27), ('PERCENT', 31)], 510, 298), 13050, 1299.0, -2, 614.15)
    add(make_paper([('THE MERGER', 31), ('WAS DEAD', 27)], 510, 298), 13050, 1747.0, 2, 620.70)
    # ---- CH 5 ----
    add(make_paper([('FRANCE', 34), ('STILL WAITING', 27)], 510, 298), 13050, 2844.0, -2, 622.96)
    add(make_card(IMG["renault_hq"], 875), 13050, 2295.5, 2, 622.96)
    add(make_paper([('JULY TWENTY TWENTY-FIVE', 27), ('STAND TRIAL', 27)], 510, 298), 13050, 3292.0, 2, 629.73)
    add(make_card(IMG["beirut_corniche"], 875), 13050, 3919.0, -2, 642.59)
    add(make_paper([('THREE PASSPORTS', 31), ('HE CANNOT TRAVEL', 27)], 510, 298), 13050, 4546.0, -2, 646.01)
    add(make_paper([('NO TRIAL', 31), ('EVER TOOK PLACE', 27)], 510, 298), 13050, 4994.0, 2, 653.59)
    # ---- CH 2 ----
    add(make_card(IMG["ghosn_2010"], 578), 14000, 625.0, 2, 661.22)
    add(make_paper([('SAVIOUR OR THIEF', 31)], 510, 298), 14000, 1299.0, -2, 667.27)
    add(make_paper([('A BOX, A JET', 31), ('AND A MILLION DOLLARS', 27)], 510, 298), 14000, 1747.0, 2, 673.78)
    # ---- CH 5 ----
    add(make_paper([('WHAT IS CERTAIN', 31)], 510, 298), 14000, 3095.0, -2, 675.31)
    add(make_card(IMG["ghosn_2013"], 531), 14000, 2421.0, -2, 676.07)
    add(make_paper([('WHAT IS NOT CERTAIN', 27)], 510, 298), 14000, 3543.0, 2, 687.93)
    add(make_card(IMG["ghosn_norway"], 875), 14000, 4133.5, 2, 693.88)
    add(make_paper([('THE MUSIC BOX', 31), ('WAS NOT THE END', 27)], 510, 298), 14000, 4724.0, 2, 696.79)
    add(make_paper([('THE QUESTION', 31), ('IS STILL OPEN', 27)], 510, 298), 14000, 5172.0, -2, 701.42)
    # no KILLED stamps in this film (no one was killed — the story is a
    # business/political crackdown, not a murder).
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
        for st in SHAKE_TIMES:  # RGB split on each stamp slam
            if st < t < st+.2:
                k = 1-(t-st)/.2
                f[..., 2] = np.roll(f[..., 2], int(10*k), axis=1); f[..., 0] = np.roll(f[..., 0], -int(10*k), axis=1)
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
