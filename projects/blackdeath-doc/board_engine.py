"""Black Death — board engine (video #15 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: the catapulted corpses
at Caffa are ATTRIBUTED to de' Mussi, never fact; Boccaccio's hundred
thousand dead in Florence is his figure, doubted by modern historians;
the Strasbourg nine hundred is what the chronicles say; the death toll
(a third of Europe, twenty five million) is an estimate — historians
differ; the rat-and-flea spread is the MODERN view, and historians still
argue how much passed person to person. The London half is an estimate,
and the figures are disputed. 1347 is the year the ships came in.

Stamps: 5 KILLED stamps on place photos only (messina_harbour L1,
florence_duomo L8, paris_notredame_2 L14, strasbourg_cathedral L18,
moorfields_pit L22); no bodies, no gore — ever.
Marks: no red X (no disputed claim needs one); four red underlines on the
big spoken sums (L13 "TWENTY FIVE MILLION"; L14 "EIGHT HUNDRED A DAY";
L18 "NINE HUNDRED"; L22 "TWO THOUSAND").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (617.34 s, 18,520 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 612.34, reveal zoom-out at 606.49.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    avignon_rosier="avignon_rosier.jpg",
    bergen_harbour="bergen_harbour.jpg",
    black_rat="black_rat.jpg",
    blackdeath_map="blackdeath_map.png",
    boccaccio_morghen="boccaccio_morghen.jpg",
    caffa_ruins="caffa_ruins.jpg",
    caravan_silk="caravan_silk.jpg",
    clement_fresco="clement_fresco.jpg",
    decameron_conteurs="decameron_conteurs.jpg",
    doctor_talking="doctor_talking.jpg",
    dublin_christchurch="dublin_christchurch.png",
    ebstorf_map="ebstorf_map.jpg",
    europe_1444="europe_1444.jpg",
    first_battle_ship="first_battle_ship.jpg",
    flagellants="flagellants.jpg",
    flea="flea.jpg",
    florence_duomo="florence_duomo.jpg",
    genoa_harbour="genoa_harbour.jpg",
    genoese_galleys="genoese_galleys.jpg",
    hagia_sophia="hagia_sophia.jpg",
    holbein_duchess="holbein_duchess.jpg",
    lazaretto="lazaretto.jpg",
    lazaretto_2="lazaretto_2.jpg",
    lerins_cloister="lerins_cloister.jpg",
    mainz_cathedral="mainz_cathedral.jpg",
    manor_farm="manor_farm.jpg",
    marseille_port="marseille_port.jpg",
    meeting_doctors="meeting_doctors.jpg",
    messina_harbour="messina_harbour.jpg",
    moorfields_pit="moorfields_pit.jpg",
    paris_notredame="paris_notredame.jpg",
    paris_notredame_2="paris_notredame_2.jpg",
    pienza_hills="pienza_hills.jpg",
    pisa_cathedral="pisa_cathedral.jpg",
    plague_column_2="plague_column_2.jpg",
    psalter_august="psalter_august.jpg",
    ragusa_walls="ragusa_walls.jpg",
    sanquirico_hills="sanquirico_hills.jpg",
    sermon_miniature="sermon_miniature.jpg",
    silk_caravan="silk_caravan.jpg",
    strasbourg_cathedral="strasbourg_cathedral.jpg",
    sudak_fortress="sudak_fortress.jpg",
    tian_shan="tian_shan.jpg",
    tournai_burial="tournai_burial.jpg",
    tower_london="tower_london.jpg",
    tres_riches_oct="tres_riches_oct.jpg",
    tres_riches_sept="tres_riches_sept.jpg",
    triumph_death="triumph_death.jpg",
    wat_tyler="wat_tyler.png",
    westminster_hall="westminster_hall.jpg",
    weymouth_harbour="weymouth_harbour.jpg",
    wharram_percy="wharram_percy.jpg",
    wycliffe="wycliffe.jpg",
    yersin="yersin.jpg",
    yersinia="yersinia.jpg",
    york_street="york_street.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "messina_harbour.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "messina_harbour.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 617.34  # 18,520 frames; voice 617.34, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 601.76  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# The maps are photo cards (L2 Black Death spread, L13 Europe 1444, L24 Ebstorf). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# The maps are photo cards (L2 Black Death spread, L13 Europe 1444, L24 Ebstorf), not a pasted map.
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
    # Maps are photo cards (L2 Black Death spread, L13 Europe 1444, L24 Ebstorf), not a pasted map.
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
     (0.00, 500, 1210.0, 0.75, -2),
     (2.34, 500, 280.0, 1.05, 3),
     (2.78, 500, 868.4, 1.18, -2),
     (4.00, 500, 1853.9, 1.10, 2),
     (5.28, 500.0, 586.4, 0.68, -3),
     (7.31, 500, 1870, 1.05, 2),
     (18.44, 500, 1840, 1.18, 3),
     (22.93, 500, 2860.6, 1.00, -2),
     (24.18, 500.0, 2760.2, 0.70, 0),
     (25.43, 500.0, 2659.8, 0.63, 2),
     (26.55, 500.0, 2710.0, 0.60, 0),
     (27.68, 500.0, 2760.2, 0.65, 0),
     (28.80, 500.0, 2801.9, 0.73, 0),
     (29.93, 500, 2860.6, 0.93, 3),
     (35.19, 500, 3789.0, 1.18, -2),
     (37.22, 500, 4432.6, 1.14, 2),
     (37.72, 500.0, 3519.6, 0.73, -3),
     (47.63, 500, 5364.5, 1.10, -2),
     (48.88, 500.0, 5269.4, 0.73, 0),
     (50.13, 500.0, 5174.3, 0.68, -3),
     (52.65, 1355, 5685.5, 1.17, 2),
     (54.63, 500, 5364.5, 1.18, -2),
     (69.60, 1355.0, 5402.5, 1.18, 2),
     (72.10, 1412.0, 4659.0, 0.63, -3),
     (76.60, 1355.0, 5402.5, 1.18, -2),
     (88.89, 1450, 4112.5, 1.18, 2),
     (89.47, 1450.0, 3517.4, 1.18, -3),
     (92.89, 1450.0, 4041.8, 0.68, -2),
     (97.19, 1450, 2791.6, 1.08, 2),
     (97.65, 1450, 1791.0, 1.14, -3),
     (98.41, 1450, 1510, 1.18, 3),
     (99.69, 1450, 2520, 0.68, -2),
     (100.15, 1450, 1555, 1.18, -2),
     (101.19, 1450.0, 2568.2, 0.68, 2),
     (104.67, 1450, 805.6, 1.08, 3),
     (110.76, 2400, 620.6, 1.08, -3),
     (111.94, 2400, 620.6, 1.08, -3),
     (112.94, 1590, 1750, 0.90, -3),
     (114.94, 1590, 1750, 1.00, 3),
     (116.44, 2278.9, 690.0, 0.76, 0),
     (117.76, 2400, 620.6, 1.08, 2),
     (128.52, 2400, 1832.2, 1.08, -3),
     (131.02, 2400.0, 2619.5, 0.68, 3),
     (135.52, 2400, 1940.6, 1.08, 2),
     (146.87, 2400, 2897.6, 1.10, -3),
     (150.36, 2900, 2956.9, 0.68, -2.5),
     (153.84, 2400.0, 3623.0, 0.68, -2),
     (154.54, 2400.0, 3273.7, 1.18, 2),
     (154.99, 2400, 4258.6, 1.08, 3),
     (155.99, 2400.0, 3130.9, 0.68, 2),
     (163.92, 2400, 5441, 1.18, -3),
     (166.42, 2400, 5070, 0.95, -2),
     (170.92, 2400, 5441, 1.18, -3),
     (171.21, 2400, 5664.6, 1.08, 3),
     (179.95, 3350, 5363.9, 1.10, 3),
     (181.20, 3091.5, 5474.2, 0.70, 0),
     (182.45, 3350.0, 5640.4, 0.63, 2),
     (183.53, 3350, 4395.0, 1.18, -2),
     (184.03, 3350.0, 5525.5, 0.68, -3),
     (191.46, 3350, 4142.1, 1.16, 3),
     (196.63, 3350.0, 3223.6, 0.68, -2),
     (200.40, 3350.0, 3863.2, 0.63, 0.0),
     (204.17, 3350.0, 3187.2, 0.68, 2),
     (205.55, 3600, 2857.6, 1.17, -3),
     (207.74, 3600, 2350, 0.58, -2),
     (208.40, 3850, 2500, 0.68, 3),
     (212.22, 3850, 2300, 0.68, -2),
     (227.74, 3350, 877.6, 1.08, 2),
     (228.99, 3328.4, 781.8, 0.70, 0),
     (230.24, 3350, 860, 0.63, -3),
     (232.49, 3321.8, 749.2, 0.65, 0),
     (233.62, 3305.3, 763.9, 0.71, 0),
     (234.74, 3350, 877.6, 1.08, -2),
     (239.20, 4300, 620.6, 1.08, 2),
     (240.45, 4276.6, 759.3, 0.78, 0),
     (241.70, 4300.0, 898.0, 0.63, -3),
     (243.95, 4262.8, 759.3, 0.65, 0),
     (245.07, 4254.0, 690.0, 0.79, 0),
     (246.20, 4300, 620.6, 1.08, -2),
     (251.10, 4300.0, 1273.3, 1.18, 2),
     (252.35, 4188.3, 1688.9, 0.84, 0),
     (253.60, 4300.0, 1488.1, 0.68, -3),
     (254.72, 4223.3, 1647.4, 0.81, 0),
     (255.85, 4228.8, 1806.8, 1.10, 0),
     (258.10, 4300, 1889.1, 1.10, -2),
     (266.74, 4300, 2546.6, 1.08, 2),
     (268.24, 4202.3, 2615.9, 0.83, 0),
     (269.74, 4286.8, 2685.3, 0.73, 0),
     (272.74, 4300.0, 2824.0, 0.63, 3),
     (276.15, 4300.0, 2773.5, 0.68, -2),
     (277.22, 4300, 2521.0, 1.05, 2),
     (278.22, 4300, 2570, 1.05, 2),
     (279.00, 4300, 2520, 1.05, -3),
     (279.80, 4300, 3866.6, 1.08, -3),
     (283.00, 4300, 5226.6, 1.17, 2),
     (285.50, 4300.0, 4198.0, 0.59, -3),
     (290.00, 4300, 4876.6, 1.08, -2),
     (297.91, 5250, 5670.6, 1.08, 2),
     (300.41, 4815.8, 5657.6, 0.68, -3),
     (304.91, 5250, 5670.6, 1.08, -2),
     (320.45, 5250, 4660.6, 1.08, 2),
     (321.70, 5151.3, 4680.6, 0.81, 0),
     (322.95, 5250.0, 4700.7, 0.68, -3),
     (325.20, 5150.4, 4804.7, 0.75, 0),
     (326.32, 5097.9, 4670.6, 0.85, 0),
     (327.45, 5250, 4660.6, 1.08, -2),
     (329.68, 5250, 3960.6, 1.08, 2),
     (332.92, 5250.0, 3362.8, 0.63, 3),
     (333.42, 5250.0, 2969.1, 1.08, -3),
     (337.98, 5250, 2925.0, 1.05, -3),
     (338.76, 5250.0, 2330.1, 1.18, -3),
     (339.56, 5400, 2650, 0.90, -2),
     (348.34, 5250, 1691.0, 1.18, 2),
     (350.44, 5250.0, 1095.8, 1.18, -3),
     (350.94, 5250.0, 1942.4, 0.63, 3),
     (355.34, 5350, 1260, 0.95, 2),
     (359.24, 6200.0, -43.8, 1.08, -3),
     (361.74, 6200.0, 796.3, 0.68, 3),
     (363.99, 6700, 708.5, 0.81, 0),
     (365.12, 5884.3, 709.6, 0.85, 0),
     (366.24, 6200, 620.6, 1.08, 2),
     (377.54, 6200, 1630.6, 1.08, -3),
     (378.55, 6200, 2640.6, 1.08, 3),
     (380.04, 6850, 1980, 0.63, -2),
     (387.42, 6200.0, 3030.9, 1.08, -3),
     (390.41, 6750, 3679.4, 0.65, 3),
     (394.91, 6200.0, 3031.0, 1.08, 2),
     (413.62, 6200, 4660.6, 1.08, -3),
     (416.12, 5980, 4689, 0.68, 3),
     (420.34, 6200, 5661.9, 1.02, -2),
     (422.84, 6200.0, 4989.6, 0.59, 2),
     (427.34, 6200, 5661.9, 1.10, 3),
     (438.15, 7150, 5360.6, 1.08, -2),
     (439.40, 6924.3, 5499.3, 0.70, 0),
     (440.65, 7150.0, 5638.0, 0.63, 2),
     (442.90, 6926.0, 5499.3, 0.65, 0),
     (444.02, 6909.1, 5430.0, 0.79, 0),
     (445.15, 7150, 5360.6, 1.08, 3),
     (449.86, 7150, 4660.6, 1.09, -2),
     (455.51, 7150.0, 4133.5, 0.73, 0.0),
     (461.17, 7150, 5025, 0.63, 2),
     (464.89, 7150.0, 4032.5, 0.63, -3),
     (470.06, 7150, 3046.5, 1.10, 3),
     (471.31, 7058.4, 3185.6, 0.81, 0),
     (472.56, 7150.0, 3324.6, 0.68, 2),
     (473.17, 7150.0, 2451.6, 1.18, 3),
     (474.06, 7150.0, 3278.2, 0.68, -3),
     (480.37, 7150, 2155.0, 1.18, -2),
     (489.41, 7150, 1247.6, 1.08, 3),
     (490.83, 8100, 620.6, 1.08, -2),
     (491.91, 7040, 1525, 0.68, 0),
     (496.41, 7150, 1247.6, 1.04, 0),
     (504.77, 8100, 1940.6, 1.08, -2),
     (506.02, 7826.3, 1809.6, 0.81, 0),
     (507.27, 8100.0, 1861.1, 0.68, -3),
     (510.46, 8100, 2614.6, 1.14, 2),
     (524.32, 8100, 3605.9, 1.02, -2),
     (526.82, 8100.0, 2943.6, 0.63, 2),
     (531.32, 8100, 3605.9, 1.10, 3),
     (536.99, 8100, 4569.1, 1.18, -2),
     (539.49, 8100.0, 3977.9, 0.55, 2),
     (543.99, 8100, 4514.0, 1.18, 3),
     (548.13, 8100.0, 4610.0, 1.10, -2),
     (548.26, 8100, 5396.5, 1.18, -2),
     (550.76, 8100.0, 4867.2, 0.68, 2),
     (555.26, 8100, 5396.5, 1.18, 3),
     (563.77, 9050, 5731.0, 1.10, -2),
     (569.14, 9356.4, 5605.3, 0.78, 0.0),
     (574.51, 9050.0, 5013.6, 0.63, 2),
     (579.01, 9050, 5731.0, 1.18, 3),
     (581.89, 9050, 4552.5, 1.10, -2),
     (584.39, 9050.0, 5256.4, 0.68, 2),
     (589.94, 9050.0, 3913.3, 1.08, 3),
     (592.44, 9050.0, 3336.3, 0.68, -2),
     (596.94, 9050.0, 3913.3, 1.08, -3),
     (601.76, 9050, 2630.0, 1.05, 2),
     (606.49, 5400, 3000, 0.18, 0),
     (609.42, 5400, 3000, 0.16, 0),
     (612.34, 5400, 3000, 0.18, 0),
     (617.34, 5400, 3000, 0.18, 0),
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
        ((500, 1547.0), '1347 · TWELVE SHIPS', 2.78, (190, -170)),
        ((500, 3055.0), 'FROM CENTRAL ASIA', 22.93, (190, 250)),
        ((500, 3903.0), 'THE STEPPE', 35.19, (190, -170)),
        ((500, 5542.0), 'CAFFA · 1346', 47.63, (190, -170)),
        ((1355, 5119.0), 'CONSTANTINOPLE · 1347', 69.60, (190, -170)),
        ((950, 3791.0), 'GENOA AND MARSEILLE', 88.89, (190, -170)),
        ((500, 2036.0), 'FLORENCE · 1348', 97.19, (190, -170)),
        ((2400, 815.0), 'BOCCACCIO', 110.76, (190, 250)),
        ((2100, 2135.0), 'THE SYMPTOMS', 128.52, (190, -170)),
        ((2400, 3763.0), 'RATS AND FLEAS', 154.99, (40, 40)),
        ((2400, 5159.0), 'AVIGNON · 1348', 163.92, (-207.5, 18)),
        ((3350, 5505.0), 'MELCOMBE REGIS', 179.95, (190, -170)),
        ((3350, 4023.0), 'TWENTY FIVE MILLION', 191.46, (40, 40)),
        ((3350, 2702.0), 'PARIS · EIGHT HUNDRED A DAY', 205.55, (190, -170)),
        ((3350, 1072.0), 'THE CLERGY DIED', 227.74, (190, 250)),
        ((4300, 815.0), 'PUNISHMENT OF GOD', 239.20, (190, -170)),
        ((4300, 1891.0), 'THE FLAGELLANTS', 251.10, (190, -170)),
        ((4300, 2741.0), 'STRASBOURG · 1349', 266.74, (190, -170)),
        ((4300, 5071.0), 'POPE CLEMENT VI', 283.00, (190, 250)),
        ((5250, 5865.0), 'THE DOCTORS', 297.91, (190, 250)),
        ((5250, 4855.0), 'SOCIETY BROKE', 320.45, (190, -170)),
        ((5550, 4455.0), 'EAST SMITHFIELD', 329.68, (-350, -170)),
        ((5250, 1575.0), 'BY 1350', 348.34, (190, -170)),
        ((6550, 465.0), '1353 · SIX YEARS', 359.24, (-350, -170)),
        ((6500, 2125.0), 'THE HARVESTS ROTTED', 377.54, (40, 40)),
        ((6450, 3285.0), 'STATUTE OF LABOURERS · 1351', 387.42, (-350, -170)),
        ((6200, 4855.0), 'THE PEASANTS', 413.62, (190, -170)),
        ((6200, 6153.0), 'THE LIVING INHERITED', 420.34, (190, -170)),
        ((7150, 5555.0), '1381 · WAT TYLER', 438.15, (190, -170)),
        ((7100, 4855.0), 'THE CHURCH CRACKED', 449.86, (190, 250)),
        ((7150, 3125.0), 'RAGUSA · 1377', 470.06, (40, 40)),
        ((7450, 1142.0), 'DANCE OF DEATH', 489.41, (40, 40)),
        ((8100, 2135.0), 'YERSIN · 1894', 504.77, (190, -170)),
        ((8100, 3747.0), 'TWO CENTURIES', 524.32, (190, 250)),
        ((8100, 4611.0), 'THE TRADE ROUTES', 536.99, (190, 250)),
        ((8100, 5612.0), 'THE TWELVE SHIPS', 548.26, (40, 40)),
        ((9050, 5865.0), 'THE SURVIVORS', 563.77, (190, 250)),
        ((9050, 4717.0), 'QUARANTINE', 581.89, (190, -170)),
        ((9050, 4178.0), 'A THIRD OF EUROPE', 589.94, (40, 40)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 746.0), (500, 1711.0), 4.0, 1.0, 'spoke'), ((500, 1711.0), (500, 2715.0), 22.93, 1.0, 'spoke'), ((500, 1711.0), (500, 3669.0), 35.19, 1.0, 'spoke'), ((500, 1711.0), (500, 4295.0), 37.22, 1.0, 'spoke'), ((500, 1711.0), (500, 5244.5), 47.63, 1.0, 'spoke'), ((500, 1711.0), (1355, 5552.0), 52.65, 1.0, 'spoke'), ((500, 1711.0), (1355, 4920.0), 69.6, 1.0, 'spoke'), ((500, 1711.0), (1450, 3992.5), 88.89, 1.0, 'spoke'), ((500, 1711.0), (1450, 3495.0), 89.47, 1.0, 'spoke'), ((500, 1711.0), (1450, 2646.0), 97.19, 1.0, 'spoke'), ((500, 1711.0), (1450, 1653.0), 97.65, 1.0, 'spoke'), ((500, 1711.0), (1450, 660.0), 104.67, 1.0, 'spoke'), ((500, 1711.0), (2400, 475.0), 110.76, 1.0, 'spoke'), ((500, 1711.0), (2400, 1795.0), 128.52, 1.0, 'spoke'), ((500, 1711.0), (2400, 2799.0), 146.87, 1.0, 'spoke'), ((500, 1711.0), (2400, 4113.0), 154.99, 1.0, 'spoke'), ((2400, 4971.0), (2400, 5519.0), 171.21, 1.0, 'spoke'), ((2400, 4971.0), (3350, 5221.0), 179.95, 1.0, 'spoke'), ((2400, 4971.0), (3350, 4275.0), 183.53, 1.0, 'spoke'), ((2400, 4971.0), (3350, 3657.5), 191.46, 1.0, 'spoke'), ((2400, 4971.0), (3350, 2362.0), 205.55, 1.0, 'spoke'), ((2400, 4971.0), (3350, 732.0), 227.74, 1.0, 'spoke'), ((2400, 4971.0), (4300, 475.0), 239.2, 1.0, 'spoke'), ((2400, 4971.0), (4300, 1748.0), 251.1, 1.0, 'spoke'), ((2400, 4971.0), (4300, 2401.0), 266.74, 1.0, 'spoke'), ((2400, 4971.0), (4300, 3721.0), 279.0, 1.0, 'spoke'), ((2400, 4971.0), (4300, 4731.0), 283.0, 1.0, 'spoke'), ((2400, 4971.0), (5250, 5525.0), 297.91, 1.0, 'spoke'), ((5250, 4515.0), (5250, 3815.0), 329.68, 1.0, 'spoke'), ((5250, 4515.0), (5250, 2805.0), 333.42, 1.0, 'spoke'), ((5250, 4515.0), (5250, 1571.0), 348.34, 1.0, 'spoke'), ((5250, 4515.0), (5250, 999.5), 350.44, 1.0, 'spoke'), ((5250, 4515.0), (6200, 475.0), 359.24, 1.0, 'spoke'), ((5250, 4515.0), (6200, 1485.0), 377.54, 1.0, 'spoke'), ((5250, 4515.0), (6200, 2495.0), 378.55, 1.0, 'spoke'), ((5250, 4515.0), (6200, 3195.0), 387.42, 1.0, 'spoke'), ((5250, 4515.0), (6200, 4515.0), 413.62, 1.0, 'spoke'), ((5250, 4515.0), (6200, 5519.0), 420.34, 1.0, 'spoke'), ((5250, 4515.0), (7150, 5215.0), 438.15, 1.0, 'spoke'), ((5250, 4515.0), (7150, 4515.0), 449.86, 1.0, 'spoke'), ((7150, 2926.5), (7150, 2035.0), 480.37, 1.0, 'spoke'), ((7150, 2926.5), (7150, 1102.0), 489.41, 1.0, 'spoke'), ((7150, 2926.5), (8100, 475.0), 490.83, 1.0, 'spoke'), ((7150, 2926.5), (8100, 1795.0), 504.77, 1.0, 'spoke'), ((7150, 2926.5), (8100, 2477.0), 510.46, 1.0, 'spoke'), ((7150, 2926.5), (8100, 3463.0), 524.32, 1.0, 'spoke'), ((7150, 2926.5), (8100, 4394.0), 536.99, 1.0, 'spoke'), ((7150, 2926.5), (8100, 5276.5), 548.26, 1.0, 'spoke'), ((7150, 2926.5), (9050, 5611.0), 563.77, 1.0, 'spoke'), ((7150, 2926.5), (9050, 4432.5), 581.89, 1.0, 'spoke'), ((7150, 2926.5), (9050, 3788.0), 589.94, 1.0, 'spoke'), ((7150, 2926.5), (9050, 2510.0), 601.76, 1.0, 'spoke'), ((500, 1711.0), (2400, 4971.0), 163.92, 1.0, 'rail'), ((2400, 4971.0), (5250, 4515.0), 320.45, 1.0, 'rail'), ((5250, 4515.0), (7150, 2926.5), 470.06, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((1450, 660.0), 149, 217, 104.67, 0.8), ((2400, 475.0), 140, 217, 110.76, 0.8), ((2400, 1795.0), 162, 217, 128.52, 0.8), ((2400, 2799.0), 283, 213, 146.87, 0.8), ((2400, 4113.0), 271, 217, 154.99, 0.8), ((4300, 475.0), 163, 217, 239.2, 0.8), ((4300, 1748.0), 283, 185, 251.1, 0.8), ((4300, 4731.0), 170, 217, 283.0, 0.8), ((5250, 5525.0), 138, 217, 297.91, 0.8), ((7150, 5215.0), 180, 217, 438.15, 0.8), ((7150, 4515.0), 155, 217, 449.86, 0.8), ((7150, 1102.0), 155, 217, 489.41, 0.8), ((8100, 475.0), 260, 217, 490.83, 0.8), ((8100, 1795.0), 165, 217, 504.77, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((3131.0, 3115.3), (3404.4, 3115.3), 197.13, 0.5), ((3131.0, 1803.6), (3484.1, 1803.6), 207.9, 0.5), ((4081.0, 2852.6), (4304.0, 2852.6), 273.24, 0.5), ((5031.0, 2294.6), (5225.2, 2294.6), 338.56, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE COMING", "THE COMING · 1347"),
                 (160.30, 163.30, "THE SPREAD", "THE SPREAD · 1348–1350"),
                 (314.17, 317.17, "THE FEAR", "THE FEAR · 1349–1353"),
                 (465.84, 468.84, "THE AFTERMATH", "THE AFTERMATH · 1351–1894")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('1347', 0.88, 3.2, 'TR'), ('1346', 40.96, 3.2, 'TC'), ('1346', 53.43, 3.2, 'TC'), ('1347', 71.38, 3.2, 'TR'), ('1347', 84.88, 3.2, 'TR'), ('1348', 94.68, 3.2, 'TR'), ('1348', 160.65, 3.2, 'TR'), ('1348', 176.71, 3.2, 'TR'), ('1349', 250.1, 3.2, 'TR'), ('1349', 272.58, 3.2, 'TC'), ('1348', 286.23, 3.2, 'TR'), ('1350', 345.12, 3.2, 'TC'), ('1349', 353.75, 3.2, 'TC'), ('1353', 360.28, 3.2, 'TR'), ('1351', 392.37, 3.2, 'TR'), ('1381', 435.44, 3.2, 'TC'), ('1377', 468.53, 3.2, 'TC'), ('1894', 502.43, 3.2, 'TR'), ('1347', 603.3, 3.2, 'TR')]
TITLE_T = 612.34

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 612.34.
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
    for (ys, yt0, ydur, ypos) in YEAR_CARDS:
        if yt0 <= t < yt0 + ydur:
            a = ss((t-yt0)/.4) * (1-ss((t-(yt0+ydur-0.4))/.4))
            # (Black Death) per-card position (gate h): 'TC' top-centre
            # (default), 'TR' top-right, 'BC' bottom-centre (yy=850).
            # Geometry (geo_year_cards.py, 5 samples per card):
            # 476@0.35 TR, 235 TR, 284 BC, 312 BC, 451 TR, 476@588.67 TR;
            # 330/378/395/410/455 TC. BC clears the caption band
            # (745-825) by 10px (panel top 830).
            ysize = 170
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
        # TITLE DIM (Black Death fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Black Death fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Black Death fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THE PLAGUE", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "THAT WIPED OUT", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "A THIRD OF EUROPE", font(SERIF, 96), RED+(al,))
        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-616.74)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE COMING: board (photos + papers only, 10800x6000) ----
    add(make_paper([('1347', 34), ('TWELVE SHIPS', 27)], 510, 260), 500, 280.0, 2, 2.14)
    add(make_card(IMG["genoese_galleys"], 850), 500, 746.0, -2, 2.78)
    add(make_paper([('MESSINA · SICILY', 27)], 510, 260), 500, 1212.0, -2, 4.00)
    add(make_card(IMG["messina_harbour"], 850), 500, 1711.0, -2, 4.00)
    # ---- CH 3 ----
    add(make_paper([('FROM CENTRAL ASIA', 24), ('TO EVERY CITY', 27)], 510, 260), 500, 2210.0, 2, 18.24)
    add(make_card(IMG["blackdeath_map"], 600), 500, 2715.0, 2, 22.93)
    add(make_paper([('THE STEPPE', 31), ('CENTURIES OLD', 27)], 510, 260), 500, 3220.0, 2, 32.46)
    add(make_card(IMG["tian_shan"], 850), 500, 3669.0, -2, 35.19)
    add(make_card(IMG["silk_caravan"], 850), 500, 4295.0, -2, 37.22)
    add(make_paper([('CAFFA · 1346', 31), ("ATTRIBUTED · DE' MUSSI", 20)], 510, 260), 500, 4782.0, 2, 47.63)
    add(make_card(IMG["sudak_fortress"], 850), 500, 5244.5, 2, 47.63)
    add(make_card(IMG["caffa_ruins"], 850), 1355, 5552.0, 2, 52.65)
    add(make_card(IMG["hagia_sophia"], 850), 1355, 4920.0, -2, 69.60)
    add(make_paper([('CONSTANTINOPLE', 27), ('1347', 34)], 510, 260), 1450, 4456.0, 2, 71.18)
    add(make_card(IMG["genoa_harbour"], 850), 1450, 3992.5, 2, 88.89)
    add(make_card(IMG["marseille_port"], 850), 1450, 3495.0, 2, 89.47)
    add(make_paper([('GENOA · MARSEILLE', 24), ('EVERY PORT A DOOR', 24)], 510, 260), 1450, 3151.0, 2, 90.68)
    add(make_card(IMG["pisa_cathedral"], 791), 1450, 2646.0, -2, 97.19)
    add(make_paper([('FLORENCE', 31), ('1348', 34)], 510, 260), 1450, 2141.0, 2, 97.65)
    # ---- CH 1 ----
    add(make_card(IMG["florence_duomo"], 850), 1450, 1653.0, -2, 97.65)
    add(make_paper([('PISA · FLORENCE · ROME', 20)], 510, 260), 1450, 1165.0, -2, 98.21)
    add(make_card(IMG["decameron_conteurs"], 448), 1450, 660.0, -2, 104.67)
    add(make_card(IMG["boccaccio_morghen"], 420), 2400, 475.0, 2, 110.76)
    add(make_paper([('BOCCACCIO', 31), ('A HUNDRED THOUSAND', 24)], 510, 260), 2400, 980.0, 2, 112.07)
    add(make_paper([('FLORENCE ALONE', 27), ('BOCCACCIO SAYS · DOUBTED', 20)], 510, 260), 2400, 1290.0, -2, 113.69)
    add(make_card(IMG["doctor_talking"], 485), 2400, 1795.0, -2, 128.52)
    # ---- CH 4 ----
    add(make_paper([('THE SYMPTOMS', 31), ('BLACK SWELLINGS', 27)], 510, 260), 2400, 2300.0, 2, 129.31)
    add(make_card(IMG["black_rat"], 850), 2400, 2799.0, 2, 146.87)
    add(make_paper([('MODERN VIEW', 31), ('RATS AND FLEAS', 24)], 510, 260), 2400, 3298.0, -2, 154.34)
    add(make_paper([('THE FLEA', 31), ('THE RAT', 27)], 510, 260), 2400, 3608.0, 2, 154.99)
    add(make_card(IMG["flea"], 813), 2400, 4113.0, 2, 154.99)
    add(make_paper([('AVIGNON', 31), ('1348', 34)], 510, 260), 2400, 4618.0, 2, 163.92)
    add(make_card(IMG["avignon_rosier"], 850), 2400, 4971.0, -2, 163.92)
    add(make_card(IMG["paris_notredame"], 433), 2400, 5519.0, -2, 171.21)
    add(make_paper([('MELCOMBE REGIS', 27), ('1348', 34)], 510, 260), 3350, 5720.0, 2, 179.95)
    add(make_card(IMG["weymouth_harbour"], 850), 3350, 5221.0, 2, 179.95)
    add(make_paper([('BRISTOL · LONDON', 24)], 510, 260), 3350, 4722.0, -2, 182.63)
    add(make_card(IMG["tower_london"], 850), 3350, 4275.0, 2, 183.53)
    add(make_card(IMG["europe_1444"], 850), 3350, 3657.5, -2, 191.46)
    add(make_paper([('TWENTY FIVE MILLION', 24), ('A THIRD OF EUROPE', 24)], 510, 260), 3350, 3177.0, 2, 197.13)
    add(make_paper([('WHOLE SETTLEMENTS', 24), ('VANISHED', 31)], 510, 260), 3350, 2867.0, -2, 203.17)
    add(make_card(IMG["paris_notredame_2"], 393), 3350, 2362.0, 2, 205.55)
    # ---- CH 2 ----
    add(make_paper([('PARIS', 31), ('EIGHT HUNDRED A DAY', 24)], 510, 260), 3350, 1857.0, 2, 207.90)
    add(make_paper([('LONDON', 31), ('HALF PERISHED · DISPUTED', 20)], 510, 260), 3350, 1547.0, -2, 211.22)
    add(make_paper([('THE CLERGY DIED', 27), ('WITH THEIR FLOCKS', 27)], 510, 260), 3350, 1237.0, 2, 221.65)
    add(make_card(IMG["lerins_cloister"], 433), 3350, 732.0, -2, 227.74)
    add(make_card(IMG["sermon_miniature"], 488), 4300, 475.0, 2, 239.20)
    add(make_paper([('PUNISHMENT', 31), ('OR A TEST', 27)], 510, 260), 4300, 980.0, 2, 240.08)
    add(make_paper([('THE FLAGELLANTS', 27), ('1349', 34)], 510, 260), 4300, 1290.0, 2, 251.10)
    add(make_card(IMG["flagellants"], 850), 4300, 1748.0, -2, 251.10)
    # ---- CH 5 ----
    add(make_card(IMG["strasbourg_cathedral"], 509), 4300, 2401.0, 2, 266.74)
    add(make_paper([('NINE HUNDRED', 31), ('CHRONICLES SAY', 24)], 510, 260), 4300, 2906.0, -2, 273.24)
    add(make_paper([('STRASBOURG', 31), ('1349', 34)], 510, 260), 4300, 3216.0, 2, 275.15)
    add(make_card(IMG["mainz_cathedral"], 433), 4300, 3721.0, 2, 279.00)
    add(make_paper([('POPE CLEMENT', 31), ('THE SIXTH', 27)], 510, 260), 4300, 4226.0, 2, 283.00)
    add(make_card(IMG["clement_fresco"], 509), 4300, 4731.0, -2, 283.00)
    add(make_paper([('TWO BULLS', 31), ('1348', 34)], 510, 260), 4300, 5236.0, -2, 285.55)
    add(make_paper([('THE DOCTORS', 31), ('COULD OFFER NOTHING', 24)], 510, 260), 4300, 5546.0, 2, 297.91)
    add(make_card(IMG["meeting_doctors"], 413), 5250, 5525.0, 2, 297.91)
    add(make_paper([('SOCIETY BROKE', 27)], 510, 260), 5250, 5020.0, 2, 315.21)
    add(make_card(IMG["york_street"], 506), 5250, 4515.0, -2, 320.45)
    add(make_card(IMG["tournai_burial"], 622), 5250, 3815.0, 2, 329.68)
    add(make_paper([('EAST SMITHFIELD', 27), ('LONDON', 31)], 510, 260), 5250, 3310.0, 2, 333.42)
    add(make_card(IMG["moorfields_pit"], 775), 5250, 2805.0, 2, 333.42)
    add(make_paper([('MORE THAN', 31), ('TWO THOUSAND', 27)], 510, 260), 5250, 2300.0, -2, 338.56)
    add(make_paper([('BY 1350', 31), ('IRELAND · SCOTLAND · NORWAY', 20)], 510, 260), 5250, 1990.0, 2, 345.50)
    # ---- CH 2 ----
    add(make_card(IMG["dublin_christchurch"], 850), 5250, 1571.0, -2, 348.34)
    add(make_card(IMG["bergen_harbour"], 850), 5250, 999.5, -2, 350.44)
    add(make_card(IMG["ebstorf_map"], 651), 6200, 475.0, 2, 359.24)
    add(make_paper([('1353', 34), ('SIX YEARS', 27)], 510, 260), 6200, 980.0, 2, 360.64)
    add(make_card(IMG["psalter_august"], 456), 6200, 1485.0, -2, 377.54)
    # ---- CH 5 ----
    add(make_paper([('THE HARVESTS', 31), ('ROTTED WHERE THEY STOOD', 20)], 510, 260), 6200, 1990.0, 2, 378.55)
    add(make_card(IMG["tres_riches_sept"], 392), 6200, 2495.0, -2, 378.55)
    add(make_card(IMG["westminster_hall"], 478), 6200, 3195.0, 2, 387.42)
    add(make_paper([('STATUTE OF LABOURERS', 24), ('1351', 34)], 510, 260), 6200, 3700.0, 2, 390.91)
    add(make_paper([('THE PEASANTS', 31), ('FOUND THE LAND EMPTY', 24)], 510, 260), 6200, 4010.0, 2, 402.87)
    add(make_card(IMG["tres_riches_oct"], 390), 6200, 4515.0, -2, 413.62)
    add(make_paper([('THE LIVING', 31), ('INHERITED THE LAND', 24)], 510, 260), 6200, 5020.0, 2, 417.93)
    add(make_card(IMG["manor_farm"], 850), 6200, 5519.0, 2, 420.34)
    add(make_paper([('1381', 34), ("THE PEASANTS' REVOLT", 24)], 510, 260), 7150, 5720.0, 2, 435.83)
    add(make_card(IMG["wat_tyler"], 539), 7150, 5215.0, -2, 438.15)
    add(make_card(IMG["wycliffe"], 466), 7150, 4515.0, 2, 449.86)
    add(make_paper([('A CENTURY', 31), ('BEFORE LUTHER', 27)], 510, 260), 7150, 4010.0, -2, 461.67)
    add(make_paper([('JOHN WYCLIFFE', 27), ('ASKED WHO SPOKE FOR GOD', 20)], 510, 260), 7150, 3700.0, 2, 463.89)
    add(make_paper([('RAGUSA', 31), ('1377', 34)], 510, 260), 7150, 3390.0, 2, 470.06)
    add(make_card(IMG["ragusa_walls"], 850), 7150, 2926.5, -2, 470.06)
    add(make_paper([('THIRTY DAYS', 31), ('QUARANTINE', 27)], 510, 260), 7150, 2463.0, -2, 472.97)
    add(make_card(IMG["lazaretto"], 850), 7150, 2035.0, -2, 480.37)
    # ---- CH 2 ----
    add(make_paper([('DANCE OF DEATH', 27), ('HOLBEIN', 27)], 510, 260), 7150, 1607.0, 2, 489.41)
    add(make_card(IMG["holbein_duchess"], 464), 7150, 1102.0, 2, 489.41)
    add(make_card(IMG["triumph_death"], 779), 8100, 475.0, 2, 490.83)
    add(make_paper([('FIVE HUNDRED YEARS', 24), ('TO NAME IT', 27)], 510, 260), 8100, 980.0, -2, 499.50)
    add(make_paper([('YERSIN', 31), ('1894', 34)], 510, 260), 8100, 1290.0, 2, 504.77)
    add(make_card(IMG["yersin"], 495), 8100, 1795.0, -2, 504.77)
    # ---- CH 5 ----
    add(make_card(IMG["yersinia"], 850), 8100, 2477.0, -2, 510.46)
    add(make_paper([('TWO CENTURIES', 31), ('TO RECOVER', 27)], 510, 260), 8100, 2964.0, 2, 518.67)
    add(make_card(IMG["wharram_percy"], 850), 8100, 3463.0, 2, 524.32)
    add(make_paper([('THE TRADE ROUTES', 27), ('REOPENED', 27)], 510, 260), 8100, 3962.0, 2, 534.42)
    add(make_card(IMG["caravan_silk"], 850), 8100, 4394.0, -2, 536.99)
    add(make_paper([('THE TWELVE SHIPS', 24), ('WERE ONLY THE BEGINNING', 20)], 510, 260), 8100, 4826.0, 2, 547.93)
    add(make_card(IMG["first_battle_ship"], 850), 8100, 5276.5, 2, 548.26)
    add(make_card(IMG["pienza_hills"], 850), 9050, 5611.0, -2, 563.77)
    add(make_paper([('THE AGE THAT FOLLOWED', 24), ('BELONGED TO THE SURVIVORS', 20)], 510, 260), 9050, 5192.0, 2, 575.01)
    add(make_paper([('QUARANTINE', 31), ('GUARD THE GATES', 27)], 510, 260), 9050, 4882.0, 2, 581.89)
    add(make_card(IMG["lazaretto_2"], 850), 9050, 4432.5, 2, 581.89)
    add(make_card(IMG["plague_column_2"], 433), 9050, 3788.0, -2, 589.94)
    add(make_paper([('A THIRD', 31), ('TWENTY FIVE MILLION', 24)], 510, 260), 9050, 3283.0, 2, 592.51)
    add(make_paper([('1347', 34), ('THE SHIPS CAME IN', 24)], 510, 260), 9050, 2973.0, 2, 601.76)
    add(make_card(IMG["sanquirico_hills"], 850), 9050, 2510.0, 2, 601.76)
    # 5 KILLED stamps on place photos (messina_harbour, florence_duomo,
    # paris_notredame_2, strasbourg_cathedral, moorfields_pit), never bodies — see STAMPS.
    return [
            (make_stamp("KILLED"), (500, 1711.0), -12, 8.31, None),
            (make_stamp("KILLED"), (1450, 1653.0), -12, 113.27, None),
            (make_stamp("KILLED"), (3350, 2362.0), -12, 208.74, None),
            (make_stamp("KILLED"), (4300, 2401.0), -12, 278.22, None),
            (make_stamp("KILLED"), (5250, 2805.0), -12, 338.98, None),
           ]

SHAKE_TIMES = (8.31, 113.27, 208.74, 278.22, 338.98)  # 5 KILLED stamps (Black Death)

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
        # (Black Death) NO RGB split on stamp slams (positional shake only).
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
