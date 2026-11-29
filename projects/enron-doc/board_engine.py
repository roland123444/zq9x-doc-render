"""Enron — board engine (video #10 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly.

Stamps: none in this film (nobody was killed). Marks: no red X (no
disputed claim needs one); five red underlines on the big spoken sums
(L7 "ONE HUNDRED AND ONE BILLION", 135.44; L20 "SIX HUNDRED AND
EIGHTEEN MILLION", 377.76; L24 "SIXTY-THREE POINT FOUR BILLION", 447.79;
L28 "SEVENTY-FOUR BILLION", 514.30; L38 "TWENTY-ONE BILLION", 710.91).

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (755.82 s, 22,674 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 750.82, reveal zoom-out at 742.25.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    aspen="aspen.jpg",
    bell_office="bell_office.jpg",
    bush_sarbanes="bush_sarbanes.jpg",
    ca_capitol="ca_capitol.jpg",
    capitol="capitol.jpg",
    chicago_skyline="chicago_skyline.jpg",
    chicago_sunrise="chicago_sunrise.jpg",
    courtroom_milw="courtroom_milw.jpg",
    courtroom_prov="courtroom_prov.jpg",
    dabhol="dabhol.jpg",
    dynegy_hq="dynegy_hq.jpg",
    enron_1500="enron_1500.jpg",
    enron_downtown="enron_downtown.jpg",
    enron_hq="enron_hq.jpg",
    ethics_cover="ethics_cover.jpg",
    gas_pipelines="gas_pipelines.jpg",
    harvard_aerial="harvard_aerial.jpg",
    houston_2012="houston_2012.jpg",
    houston_court="houston_court.jpg",
    houston_night="houston_night.jpg",
    houston_night2="houston_night2.jpg",
    houston_skyline="houston_skyline.jpg",
    jpmorgan_tall="jpmorgan_tall.jpg",
    jpmorgan_tower="jpmorgan_tower.jpg",
    ken_lay="ken_lay.jpg",
    manhattan_bridge="manhattan_bridge.jpg",
    manhattan_pano="manhattan_pano.jpg",
    mclean="mclean.jpg",
    minutemaid="minutemaid.jpg",
    missouri_farm="missouri_farm.jpg",
    moynihan="moynihan.jpg",
    mumbai_night="mumbai_night.jpg",
    nyse_2017="nyse_2017.jpg",
    nyse_floor="nyse_floor.jpg",
    pipeline_finland="pipeline_finland.jpg",
    salton_lines="salton_lines.jpg",
    sarbanes="sarbanes.jpg",
    senate_floor="senate_floor.jpg",
    shredder="shredder.jpg",
    skilling_mug="skilling_mug.jpg",
    smith_bell="smith_bell.jpg",
    stock_chart="stock_chart.png",
    supreme_court="supreme_court.jpg",
    tickers_sf="tickers_sf.jpg",
    transmission_ca="transmission_ca.jpg",
    usp_tucson="usp_tucson.jpg",
    vault_door="vault_door.png",
    wallstreet_nyse="wallstreet_nyse.jpg",
    watkins="watkins.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "houston_night.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "houston_night.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 755.82  # 22,674 frames; voice 755.82, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 733.16  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# No map in this film (Enron: no map card). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# No map in this film (Enron: no map card — the escape route is carried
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
    # No map in this film (Enron: no map card) — bare board.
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
     (0.00, 500, 983.5, 0.75, -2),
     (0.50, 500, 603.5, 1.05, -2),
     (3.11, 500.0, 1307.4, 0.68, 2),
     (4.86, 470.0, 1056.3, 0.58, 0),
     (6.61, 560.0, 1033.7, 0.56, 0),
     (10.11, 500.0, 1052.9, 0.59, -0.5),
     (17.11, 500.0, 960.2, 0.68, -3),
     (20.11, 500.0, 860.0, 0.80, 3),
     (22.48, 500.0, 270.0, 1.05, -3),
     (24.86, 500, 2030.0, 1.05, -2),
     (30.39, 500.0, 2186.9, 0.78, 0.0),
     (35.92, 500.0, 2343.8, 0.68, 2),
     (40.42, 500.0, 1685.0, 1.05, 3),
     (47.10, 500, 3515.2, 0.98, -2),
     (49.60, 500.0, 2913.8, 0.63, -3),
     (53.86, 500, 4194.5, 1.05, 2),
     (62.32, 500.0, 4265.4, 0.97, 2.0),
     (70.78, 500.0, 4294.0, 1.05, 2),
     (71.11, 500, 4194.5, 0.98, 3),
     (71.43, 500, 5352.8, 1.00, -2),
     (72.28, 500.0, 5341.0, 1.05, 2),
     (73.93, 500.0, 5555.7, 0.68, -3),
     (75.06, 608.1, 5505.0, 0.68, 0),
     (76.18, 716.2, 5454.3, 0.78, 0),
     (77.31, 799.5, 5403.6, 0.83, 0),
     (78.43, 463.7, 5352.8, 1.00, -2),
     (87.02, 1450, 4366.9, 1.05, 2),
     (89.52, 1426.9, 5022.7, 0.63, 3),
     (98.82, 1450.0, 3937.5, 1.05, -3),
     (111.94, 1450, 3043.5, 1.05, 2),
     (114.44, 1450.0, 2405.8, 0.63, -3),
     (116.95, 1450.0, 3043.5, 0.68, 3),
     (118.45, 1199.8, 3074.4, 0.71, 0),
     (119.95, 1450, 3043.5, 1.05, -2),
     (131.34, 1450, 2040.0, 1.05, 2),
     (133.84, 1450.0, 1497.6, 0.63, -3),
     (135.14, 1450.0, 1921.4, 0.62, 0),
     (136.44, 1450.0, 1683.0, 0.68, 3),
     (141.62, 2171.3, 714.8, 0.93, -2),
     (149.88, 2400.0, 847.0, 0.73, 0.0),
     (158.15, 2400.0, 1024.0, 0.59, 2),
     (159.28, 2211.8, 891.2, 0.71, 0),
     (160.40, 2023.6, 1266.5, 0.98, 0),
     (162.65, 2447.1, 714.8, 1.00, 3),
     (170.66, 2400, 1718.0, 1.05, -2),
     (171.26, 2400, 2245.5, 1.05, 2),
     (172.96, 2136.2, 2005.4, 0.71, 0),
     (174.66, 2400.0, 2126.5, 0.68, 3),
     (180.27, 2400, 3657.2, 1.05, -2),
     (180.47, 2400.0, 3329.9, 1.05, -3),
     (182.77, 2400.0, 4319.4, 0.68, 2),
     (185.93, 2400.0, 3451.7, 0.63, -0.5),
     (189.08, 2900.0, 3597.1, 0.68, -3),
     (192.08, 2400, 3657.2, 1.05, 3),
     (204.39, 2050.0, 4683.1, 0.93, -2),
     (207.68, 2400.0, 5487.0, 0.68, 2),
     (212.18, 2440.1, 4827.8, 1.00, 3),
     (216.39, 3350, 5624.2, 1.05, -2),
     (218.89, 3350.0, 5037.6, 0.59, 2),
     (220.70, 3410.0, 5061.2, 0.55, 0),
     (222.52, 3350.0, 5084.8, 0.57, 0),
     (224.34, 3410.0, 5108.5, 0.53, 0),
     (226.15, 3850.0, 5132.1, 0.51, -0.5),
     (229.78, 3350.0, 5086.3, 0.54, 0),
     (231.60, 3410.0, 5063.4, 0.55, 0),
     (233.42, 3350.0, 5040.5, 0.63, -3),
     (240.32, 3350, 3106.5, 1.05, 3),
     (242.82, 3350.0, 3723.8, 0.68, -2),
     (243.94, 3225.6, 3628.0, 0.63, 0),
     (245.07, 3101.1, 3590.2, 0.66, 0),
     (246.19, 3115.2, 3466.6, 0.70, 0),
     (247.32, 3350, 3522.3, 1.05, -3),
     (251.69, 3350.0, 2802.5, 1.05, 3),
     (255.19, 3350, 2197.0, 1.05, -2),
     (258.59, 3022.7, 1418.2, 0.85, 0),
     (261.98, 3190.4, 2406.9, 0.73, 0.0),
     (268.77, 3350.0, 1858.2, 0.63, 2),
     (270.27, 3350.0, 2372.7, 0.68, -3),
     (292.78, 4300, 612.0, 1.05, 3),
     (295.28, 3730.0, 790.8, 0.73, -2),
     (296.78, 3867.9, 856.0, 0.68, 2),
     (300.52, 4343.3, 1778.8, 1.00, -3),
     (300.72, 4300.0, 1460.7, 1.05, 3),
     (303.02, 4799.2, 1972.8, 0.73, 3),
     (305.16, 4300.0, 1733.4, 0.62, 0),
     (307.31, 4820.0, 1687.2, 0.68, 0.5),
     (311.60, 4300.0, 1734.0, 0.63, -2),
     (331.45, 4332.8, 3718.8, 1.00, 2),
     (333.95, 4300.0, 3191.5, 0.63, -3),
     (335.26, 4300, 4401.0, 1.05, 3),
     (336.50, 4144.2, 4439.8, 0.87, 0),
     (337.73, 4202.8, 4478.6, 0.82, 0),
     (340.19, 4300.0, 4556.1, 0.73, 0.5),
     (345.13, 4300.0, 4623.8, 0.68, -2),
     (347.38, 3900.0, 4315.3, 1.05, 0),
     (348.50, 4030.7, 4354.4, 0.99, 0),
     (349.63, 4300, 4466.2, 1.05, -3),
     (352.84, 4327.5, 5552.8, 1.00, 3),
     (358.36, 4870.0, 5443.2, 0.68, -2),
     (364.38, 4905.6, 5496.1, 0.63, 0.0),
     (367.39, 4840.3, 5515.3, 1.05, 0),
     (370.41, 4775.0, 5638.6, 0.68, 2),
     (374.35, 5250, 4864.2, 1.05, -3),
     (377.26, 5250.0, 3831.0, 0.68, 3),
     (378.44, 5052.7, 3933.5, 0.69, 0),
     (379.61, 5250.0, 3731.9, 1.05, 0),
     (381.95, 5250.0, 4451.2, 0.63, 0.5),
     (384.30, 5900.0, 4454.2, 0.62, 0),
     (386.65, 5250.0, 4457.2, 0.63, -2),
     (391.40, 5250, 3396.5, 1.05, 2),
     (394.39, 5750.0, 2398.9, 0.68, -3),
     (398.00, 5250.0, 2779.5, 0.68, 3),
     (401.00, 5250, 3396.5, 1.05, -2),
     (407.33, 5250, 1975.2, 1.05, 2),
     (409.83, 5250.0, 1388.6, 0.63, -3),
     (410.92, 5250.0, 1483.0, 0.59, 0),
     (412.01, 5250.0, 1577.5, 0.63, 3),
     (415.01, 5250.0, 2365.5, 1.05, -2),
     (429.83, 5250.0, 1468.0, 0.55, -2),
     (433.43, 6200, 1042.2, 1.05, 2),
     (433.63, 6200.0, 715.0, 1.05, 2),
     (445.87, 6200, 1709.0, 1.05, -3),
     (446.71, 6200, 2422.2, 1.05, 3),
     (449.87, 6720.0, 2333.5, 0.41, 2),
     (455.88, 6200.0, 2541.0, 0.80, -0.5),
     (461.90, 5795.8, 2963.0, 0.96, -3),
     (463.51, 5973.6, 3972.8, 1.00, -3),
     (466.01, 6200.0, 4632.0, 0.68, 3),
     (468.51, 6192.0, 3754.7, 0.68, -2),
     (474.87, 6221.8, 5532.8, 1.00, 2),
     (475.07, 6200.0, 5214.7, 1.05, 3),
     (477.37, 6770.0, 5663.2, 0.68, -3),
     (482.24, 6184.5, 5594.2, 0.68, 3),
     (483.74, 6179.2, 5318.9, 1.05, 0),
     (485.24, 6255.5, 5532.8, 1.00, -2),
     (493.67, 7177.9, 4854.8, 1.00, 2),
     (496.17, 7150.0, 3844.0, 0.68, -3),
     (501.65, 7670.0, 4983.0, 0.68, 0.0),
     (504.39, 7150.0, 4904.6, 0.64, 0),
     (505.76, 7150.0, 5257.3, 0.54, 0),
     (507.14, 7150.0, 4872.0, 0.55, 3),
     (508.64, 7057.6, 5061.2, 0.67, 0),
     (510.14, 7183.3, 4854.8, 1.00, -2),
     (514.30, 7150, 3499.5, 1.05, 2),
     (515.55, 7057.4, 3572.3, 0.79, 0),
     (516.80, 7650.0, 3645.2, 0.68, -3),
     (520.39, 7150.0, 3397.3, 0.59, 0.0),
     (522.19, 7150.0, 3448.4, 1.05, 0),
     (523.99, 7150.0, 3499.5, 0.68, 3),
     (525.49, 6750.0, 3459.4, 0.71, 0),
     (526.99, 7150.0, 3572.6, 1.05, -2),
     (534.80, 7150, 2698.5, 1.05, 2),
     (535.13, 7150.0, 2295.8, 1.05, -3),
     (536.21, 6896.9, 2580.1, 0.79, 0),
     (537.30, 7150.0, 2463.0, 0.68, 3),
     (548.03, 7150, 1030.5, 1.05, 2),
     (550.53, 7150.0, 442.0, 0.63, -3),
     (556.84, 7150.0, 1021.9, 0.59, 0.0),
     (558.42, 6979.4, 1224.9, 0.74, 0),
     (560.00, 7150.0, 1427.9, 1.05, 0),
     (563.15, 7150.0, 814.4, 0.68, 3),
     (568.25, 7625.0, 625.2, 0.81, -2),
     (570.92, 8100, 1082.5, 1.02, -2),
     (573.42, 8620.0, 1302.2, 0.68, 2),
     (576.75, 8100.0, 1216.0, 0.63, -0.5),
     (578.42, 8100.0, 1077.0, 0.59, 0),
     (580.09, 8100.0, 1041.5, 0.63, -3),
     (581.59, 7907.6, 1062.0, 0.75, 0),
     (583.09, 8123.9, 1082.5, 1.02, 3),
     (587.78, 8100, 2527.0, 1.05, -2),
     (587.98, 8100.0, 2188.0, 1.05, 2),
     (590.28, 8093.6, 2737.8, 0.68, 2),
     (591.90, 8095.2, 2681.5, 0.55, 0),
     (593.52, 8096.8, 2747.1, 0.51, 0),
     (595.14, 8158.4, 2714.0, 0.53, 0),
     (596.77, 8100.0, 2757.8, 0.63, -0.5),
     (600.02, 8600.0, 2586.8, 0.95, 0),
     (601.64, 7846.7, 2528.2, 0.66, 0),
     (603.27, 8100.0, 2527.0, 0.68, -3),
     (605.42, 8100, 3574.5, 1.05, 3),
     (608.03, 8100.0, 4466.6, 0.73, -2),
     (609.26, 8100.0, 4373.9, 1.05, 0),
     (610.49, 8100.0, 4296.4, 0.68, 2),
     (613.49, 8100, 3574.5, 1.05, -3),
     (621.90, 8140.1, 5112.8, 1.00, 3),
     (630.95, 9050, 5636.5, 1.05, -2),
     (638.02, 8670.0, 5057.6, 0.68, 2),
     (643.60, 9050, 4282.5, 1.05, 3),
     (644.85, 9001.0, 4147.4, 0.79, 0),
     (646.10, 9050.0, 3914.7, 0.63, -2),
     (647.80, 9110.0, 4474.6, 0.62, 0),
     (649.50, 9050.0, 4497.4, 0.63, 0.0),
     (651.19, 9110.0, 4507.8, 0.62, 0),
     (652.89, 9045.2, 3981.1, 0.63, 2),
     (654.39, 9002.2, 4219.9, 0.79, 0),
     (655.89, 9050, 4282.5, 1.05, -3),
     (664.83, 9050.0, 3330.0, 1.05, 3),
     (670.07, 8393.2, 3133.3, 0.78, 0.5),
     (675.31, 9050.0, 2329.1, 0.68, -2),
     (679.81, 9050, 3296.2, 1.05, -3),
     (685.35, 9050, 2188.0, 1.05, 3),
     (685.92, 9087.4, 1116.8, 1.00, -2),
     (687.85, 9050.0, 1947.4, 0.63, 2),
     (700.32, 9050.0, 418.0, 1.05, 3),
     (703.93, 9620.0, 695.8, 0.73, -2),
     (705.92, 9637.8, 1205.0, 0.64, 0),
     (707.92, 10100.0, 630.3, 0.63, 0.0),
     (711.91, 9554.5, 564.8, 0.68, 2),
     (727.25, 10000, 1802.2, 1.05, -3),
     (729.75, 10000.0, 1293.3, 0.68, 3),
     (733.16, 10000, 2897.0, 1.05, 2),
     (742.25, 5400, 3000, 0.18, 0),
     (746.54, 5400, 3000, 0.16, 0),
     (750.82, 5400, 3000, 0.18, 0),
     (755.82, 5400, 3000, 0.18, 0),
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
        ((500, 782.0), 'SEVENTH LARGEST', 0.50, (-221.5, 18)),
        ((500, 2208.0), 'ENRON', 24.86, (-83.5, 18)),
        ((500, 3706.0), 'HOUSTON · 1985', 47.10, (-207.5, 18)),
        ((500, 5553.0), 'JEFF SKILLING', 71.43, (-194.0, 18)),
        ((1450, 4770.0), 'THE GAS BANK', 87.02, (-180.0, 18)),
        ((1450, 3178.0), 'MARK TO MARKET', 111.94, (-207.5, 18)),
        ((1450, 2219.0), '$101 BILLION', 131.34, (-180.0, 18)),
        ((2400, 915.0), 'WALL STREET', 141.62, (-166.0, 18)),
        ((2400, 1831.0), 'DABHOL · INDIA', 170.66, (-207.5, 18)),
        ((2400, 3848.0), 'OFF THE BOOKS', 180.27, (190, -170)),
        ((2400, 5028.0), 'THE ETHICS WAIVER', 204.39, (-249.0, 18)),
        ((3350, 5815.0), 'GUARANTEED BY STOCK', 216.39, (-276.5, 18)),
        ((3350, 3557.0), 'ARTHUR ANDERSEN', 240.32, (190, -170)),
        ((3350, 3046.0), 'CALIFORNIA', 251.69, (-152.5, 18)),
        ((4300, 799.0), 'THE BLACKOUTS', 292.78, (-194.0, 18)),
        ((4300, 1979.0), 'BETHANY MCLEAN', 300.52, (190, -170)),
        ((4300, 3919.0), 'HE RESIGNED', 331.45, (-166.0, 18)),
        ((4300, 4573.0), 'SHERRON WATKINS', 335.26, (-221.5, 18)),
        ((4300, 5753.0), 'A NARROW INQUIRY', 352.84, (-235.0, 18)),
        ((5250, 5055.0), '$618 MILLION LOSS', 374.35, (-249.0, 18)),
        ((5250, 3557.0), 'THE SHREDDING', 391.40, (-194.0, 18)),
        ((5250, 2166.0), 'THE RESTATEMENT', 407.33, (-221.5, 18)),
        ((6200, 1233.0), 'CUT TO JUNK', 433.43, (190, -170)),
        ((6200, 1875.0), 'BANKRUPTCY', 445.87, (-152.5, 18)),
        ((6200, 4173.0), '4,500 JOBS LOST', 463.51, (-221.5, 18)),
        ((6200, 5733.0), 'THE 401(K)', 474.87, (190, -170)),
        ((7150, 5055.0), 'FROZEN', 493.67, (-97.0, 18)),
        ((7150, 3495.0), '$74 BILLION LOST', 514.30, (-235.0, 18)),
        ((7150, 2814.0), 'THE SENATE', 534.80, (190, -170)),
        ((7150, 1083.0), 'ANDERSEN FALLS', 548.03, (-207.5, 18)),
        ((8100, 1278.0), 'FASTOW GUILTY', 570.92, (-194.0, 18)),
        ((8100, 2706.0), 'THE TRIAL', 587.78, (190, -170)),
        ((8100, 3753.0), 'THE VERDICT', 605.42, (-166.0, 18)),
        ((8100, 5313.0), 'KEN LAY', 621.90, (-111.0, 18)),
        ((9050, 4388.0), '24 YEARS', 643.60, (-125.0, 18)),
        ((9050, 3487.0), 'THE SUPREME COURT', 664.83, (-249.0, 18)),
        ((9050, 1317.0), 'SARBANES-OXLEY', 685.35, (-207.5, 18)),
        ((9050, 517.0), '$7 BILLION', 700.32, (-152.5, 18)),
        ((10000, 1993.0), 'THE TOWERS RENAMED', 727.25, (-262.5, 18)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 483.5), (500, 1910.0), 24.86, 1.0, 'spoke'), ((500, 3372.0), (500, 4074.5), 53.86, 1.0, 'spoke'), ((500, 3372.0), (500, 5188.0), 71.43, 1.0, 'spoke'), ((500, 3372.0), (1450, 5517.5), 72.28, 1.0, 'spoke'), ((500, 3372.0), (1450, 4471.5), 87.02, 1.0, 'spoke'), ((500, 3372.0), (1450, 3865.5), 98.82, 1.0, 'spoke'), ((500, 3372.0), (1450, 2923.5), 111.94, 1.0, 'spoke'), ((500, 3372.0), (1450, 1920.0), 131.34, 1.0, 'spoke'), ((500, 3372.0), (2400, 550.0), 141.62, 1.0, 'spoke'), ((500, 3372.0), (2400, 1598.0), 170.66, 1.0, 'spoke'), ((500, 3372.0), (2400, 2125.5), 171.26, 1.0, 'spoke'), ((2400, 3514.0), (2400, 4663.0), 204.39, 1.0, 'spoke'), ((2400, 3514.0), (3350, 5481.0), 216.39, 1.0, 'spoke'), ((2400, 3514.0), (3350, 3336.5), 240.32, 1.0, 'spoke'), ((2400, 3514.0), (3350, 2747.5), 251.69, 1.0, 'spoke'), ((2400, 3514.0), (3350, 2077.0), 255.19, 1.0, 'spoke'), ((2400, 3514.0), (4300, 492.0), 292.78, 1.0, 'spoke'), ((2400, 3514.0), (4300, 1614.0), 300.52, 1.0, 'spoke'), ((2400, 3514.0), (4300, 3554.0), 331.45, 1.0, 'spoke'), ((2400, 3514.0), (4300, 4281.0), 335.26, 1.0, 'spoke'), ((2400, 3514.0), (4300, 5388.0), 352.84, 1.0, 'spoke'), ((5250, 4721.0), (5250, 3276.5), 391.4, 1.0, 'spoke'), ((5250, 4721.0), (5250, 1832.0), 407.33, 1.0, 'spoke'), ((5250, 4721.0), (6200, 899.0), 433.43, 1.0, 'spoke'), ((5250, 4721.0), (6200, 1589.0), 445.87, 1.0, 'spoke'), ((5250, 4721.0), (6200, 2279.0), 446.71, 1.0, 'spoke'), ((5250, 4721.0), (6200, 3808.0), 463.51, 1.0, 'spoke'), ((5250, 4721.0), (6200, 5368.0), 474.87, 1.0, 'spoke'), ((5250, 4721.0), (7150, 4690.0), 493.67, 1.0, 'spoke'), ((5250, 4721.0), (7150, 3379.5), 514.3, 1.0, 'spoke'), ((5250, 4721.0), (7150, 2578.5), 534.8, 1.0, 'spoke'), ((5250, 4721.0), (7150, 2093.0), 535.13, 1.0, 'spoke'), ((5250, 4721.0), (7150, 910.5), 548.03, 1.0, 'spoke'), ((8100, 921.5), (8100, 2407.0), 587.78, 1.0, 'spoke'), ((8100, 921.5), (8100, 3454.5), 605.42, 1.0, 'spoke'), ((8100, 921.5), (8100, 4948.0), 621.9, 1.0, 'spoke'), ((8100, 921.5), (9050, 5516.5), 630.95, 1.0, 'spoke'), ((8100, 921.5), (9050, 4162.5), 643.6, 1.0, 'spoke'), ((8100, 921.5), (9050, 3153.0), 664.83, 1.0, 'spoke'), ((8100, 921.5), (9050, 2068.0), 685.35, 1.0, 'spoke'), ((8100, 921.5), (9050, 952.0), 685.92, 1.0, 'spoke'), ((8100, 921.5), (9050, 359.5), 700.32, 1.0, 'spoke'), ((8100, 921.5), (10000, 1659.0), 727.25, 1.0, 'spoke'), ((8100, 921.5), (10000, 2777.0), 733.16, 1.0, 'spoke'), ((500, 483.5), (500, 3372.0), 47.1, 1.0, 'rail'), ((500, 3372.0), (2400, 3514.0), 180.27, 1.0, 'rail'), ((2400, 3514.0), (5250, 4721.0), 374.35, 1.0, 'rail'), ((5250, 4721.0), (8100, 921.5), 570.92, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 483.5), 283, 189, 0.5, 0.8), ((500, 1910.0), 283, 189, 24.86, 0.8), ((500, 3372.0), 283, 213, 47.1, 0.8), ((500, 5188.0), 210, 233, 71.43, 0.8), ((2400, 3514.0), 283, 213, 180.27, 0.8), ((4300, 1614.0), 179, 233, 300.52, 0.8), ((4300, 4281.0), 283, 185, 335.26, 0.8), ((5250, 4721.0), 283, 213, 374.35, 0.8), ((6200, 1589.0), 283, 181, 445.87, 0.8), ((8100, 921.5), 283, 228, 570.92, 0.8), ((8100, 4948.0), 189, 233, 621.9, 0.8), ((9050, 952.0), 185, 233, 685.92, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((1231.0, 947.9), (1538.6, 947.9), 135.44, 0.5), ((5031.0, 4090.3), (5376.4, 4090.3), 377.76, 0.5), ((5981.0, 2769.9), (6337.1, 2769.9), 447.79, 0.5), ((6931.0, 3651.9), (7254.8, 3651.9), 514.3, 0.5), ((9781.0, 651.9), (10072.4, 651.9), 710.91, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE HOOK", "HOUSTON · 2 DECEMBER 2001"),
                 (42.29, 45.29, "THE RISE", "HOUSTON · 1985"),
                 (179.03, 182.03, "THE FRAUD", "HOUSTON · 1999"),
                 (372.35, 375.35, "THE COLLAPSE", "HOUSTON · 16 OCTOBER 2001"),
                 (567.78, 570.78, "THE RECKONING", "THE TRIALS · 2002–2006")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('2001', 1.21, 3.2), ('1985', 43.14, 3.2), ('1990', 68.25, 3.2), ('1992', 106.3, 3.2), ('1996', 133.78, 3.2), ('2000', 137.37, 3.2), ('1995', 151.16, 3.2), ('2000', 155.26, 3.2), ('2000', 275.88, 3.2), ('2001', 296.97, 3.2), ('2001', 317.16, 3.2), ('2001', 327.8, 3.2), ('2001', 375.05, 3.2), ('1997', 414.68, 1.0), ('2000', 415.83, 3.2), ('2001', 442.77, 3.2), ('2000', 480.06, 3.2), ('2002', 532.31, 3.2), ('2002', 550.35, 3.2), ('2004', 572.74, 3.2), ('2004', 586.02, 3.2), ('2006', 589.89, 3.2), ('2006', 606.79, 3.2), ('2006', 624.8, 3.2), ('2006', 640.89, 3.2), ('2013', 653.14, 3.2), ('2019', 657.42, 3.2), ('2005', 663.48, 3.2), ('2002', 682.6, 3.2), ('2004', 713.39, 1.19), ('2012', 714.73, 3.2), ('2004', 718.8, 3.2)]
TITLE_T = 750.82

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 750.82.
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
            # Year always at the TOP (y=120, 170 pt): the 230 pt centred
            # year overlapped the typewriter tag below the photo when the
            # camera was wide (proof f1099: "1954" hid "BORN IN BRAZIL"
            # mid-typing). Tags live below the photos (screen y >= ~350);
            # the top band is always clear of them and of the chapter
            # card (title at y=420).
            ysize = 170
            yy = 120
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
        text_center(d, 380, "ENRON:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "THE COMPANY THAT FAKED $74 BILLION", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "AND DESTROYED ITS WORKERS PENSIONS", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-755.22)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE HOOK: No map board (photos + papers only, 10800x6000) ----
    add(make_card(IMG["houston_night"], 850), 500, 483.5, -2, 0.50)
    add(make_paper([('SEVENTH LARGEST', 31), ('IN AMERICA', 31)], 510, 280), 500, 1007.0, 2, 2.61)
    add(make_paper([('SEVENTY-FOUR BILLION', 27), ('DOLLARS VANISHED', 31)], 510, 280), 500, 1387.0, -2, 16.11)
    add(make_card(IMG["enron_hq"], 850), 500, 1910.0, 2, 24.86)
    # ---- CH 3 ----
    add(make_paper([('KEN LAY', 31), ('JEFF SKILLING', 31), ('ANDY FASTOW', 31)], 510, 280), 500, 2433.0, 2, 36.42)
    add(make_paper([('NINETEEN EIGHTY-FIVE', 27), ('TWO PIPELINES BECOME ONE', 24)], 510, 280), 500, 2813.0, 2, 43.50)
    add(make_card(IMG["houston_skyline"], 850), 500, 3372.0, -2, 47.10)
    add(make_card(IMG["missouri_farm"], 850), 500, 4074.5, -2, 53.86)
    add(make_paper([('THE GAS BANK', 34), ('A BANK FOR ENERGY', 27)], 510, 280), 500, 4598.0, 2, 70.58)
    add(make_card(IMG["skilling_mug"], 630), 500, 5188.0, 2, 71.43)
    add(make_card(IMG["harvard_aerial"], 850), 1450, 5517.5, 2, 72.28)
    add(make_paper([('GAS BANK', 34), ('FIXED PRICE, YEARS AHEAD', 24)], 510, 280), 1450, 4995.0, -2, 83.92)
    add(make_card(IMG["pipeline_finland"], 850), 1450, 4471.5, -2, 87.02)
    add(make_card(IMG["gas_pipelines"], 850), 1450, 3865.5, -2, 98.82)
    add(make_paper([('MARK TO MARKET', 31), ('NINETEEN NINETY-TWO', 27)], 510, 280), 1450, 3403.0, -2, 105.20)
    add(make_card(IMG["tickers_sf"], 850), 1450, 2923.5, 2, 111.94)
    add(make_paper([('BOOK THE PROFIT', 31), ('ON DAY ONE', 31)], 510, 280), 1450, 2444.0, 2, 115.95)
    # ---- CH 1 ----
    add(make_card(IMG["nyse_2017"], 850), 1450, 1920.0, -2, 131.34)
    add(make_paper([('THIRTEEN BILLION', 31), ('TO ONE HUNDRED AND ONE', 24)], 510, 280), 1450, 1396.0, -2, 132.46)
    add(make_paper([('ONE HUNDRED AND ONE', 27), ('BILLION IN REVENUE', 27)], 510, 280), 1450, 1016.0, 2, 135.44)
    add(make_card(IMG["nyse_floor"], 558), 2400, 550.0, 2, 141.62)
    add(make_paper([('SEVENTY BILLION DOLLARS', 27), ('STOCK MARKET VALUE', 27)], 510, 280), 2400, 1140.0, 2, 158.65)
    add(make_card(IMG["dabhol"], 850), 2400, 1598.0, -2, 170.66)
    # ---- CH 4 ----
    add(make_card(IMG["mumbai_night"], 850), 2400, 2125.5, -2, 171.26)
    add(make_paper([('THE LOSSES', 31), ('HAD TO BE HIDDEN', 27)], 510, 280), 2400, 2575.0, 2, 173.44)
    add(make_paper([('OFF THE BALANCE SHEET', 27)], 510, 280), 2400, 2955.0, -2, 180.27)
    add(make_card(IMG["jpmorgan_tower"], 850), 2400, 3514.0, 2, 180.27)
    add(make_paper([('CHEWCO', 31), ('LJM', 31), ('RAPTOR', 31)], 510, 280), 2400, 4073.0, 2, 188.08)
    add(make_card(IMG["ethics_cover"], 499), 2400, 4663.0, -2, 204.39)
    add(make_paper([('THE BOARD WAIVED', 31), ('THE ETHICS CODE', 31)], 510, 280), 2400, 5253.0, 2, 208.18)
    add(make_card(IMG["wallstreet_nyse"], 850), 3350, 5481.0, 2, 216.39)
    add(make_paper([('GUARANTEED', 31), ('BY ENRON STOCK', 27)], 510, 280), 3350, 4922.0, -2, 218.35)
    add(make_paper([('KEEP THE PRICE UP', 31), ('FOREVER', 34)], 510, 280), 3350, 4542.0, 2, 232.42)
    add(make_paper([('TENS OF MILLIONS', 31), ('IN FEES', 31)], 510, 280), 3350, 4162.0, -2, 235.48)
    add(make_paper([('ARTHUR ANDERSEN', 27), ('SIGNED OFF EVERY YEAR', 24)], 510, 280), 3350, 3782.0, 2, 240.32)
    add(make_card(IMG["chicago_skyline"], 850), 3350, 3336.5, -2, 240.32)
    add(make_card(IMG["transmission_ca"], 850), 3350, 2747.5, 2, 251.69)
    add(make_card(IMG["salton_lines"], 850), 3350, 2077.0, 2, 255.19)
    # ---- CH 2 ----
    add(make_paper([('DEATH STAR', 31), ('FAT BOY', 31), ('GET SHORTY', 31)], 510, 280), 3350, 1550.0, 2, 269.27)
    add(make_paper([('FALSE SCHEDULES', 31), ('FALSE INFORMATION', 27)], 510, 280), 3350, 1170.0, -2, 278.05)
    add(make_paper([('LAUGHING ABOUT', 31), ('THE BLACKOUTS', 31)], 510, 280), 3350, 790.0, 2, 292.78)
    add(make_card(IMG["ca_capitol"], 850), 4300, 492.0, -2, 292.78)
    add(make_paper([('HOW EXACTLY DOES', 27), ('ENRON MAKE ITS MONEY', 24)], 510, 280), 4300, 1024.0, -2, 300.52)
    add(make_card(IMG["mclean"], 536), 4300, 1614.0, 2, 300.52)
    # ---- CH 5 ----
    add(make_paper([('HUGE REVENUES', 31), ('ALMOST NO CASH', 31)], 510, 280), 4300, 2204.0, 2, 310.60)
    add(make_paper([('CHIEF EXECUTIVE', 31), ('FEBRUARY 2001', 31)], 510, 280), 4300, 2584.0, -2, 318.92)
    add(make_paper([('RESIGNED', 34), ('FOURTEENTH OF AUGUST', 24)], 510, 280), 4300, 2964.0, 2, 331.45)
    add(make_card(IMG["houston_night2"], 540), 4300, 3554.0, -2, 331.45)
    add(make_card(IMG["watkins"], 850), 4300, 4281.0, 2, 335.26)
    add(make_paper([('IMPLODE IN A WAVE', 27), ('OF ACCOUNTING SCANDALS', 24)], 510, 280), 4300, 4798.0, 2, 345.63)
    add(make_card(IMG["jpmorgan_tall"], 427), 4300, 5388.0, -2, 352.84)
    add(make_paper([('A NARROW INQUIRY', 31), ('NOTHING FORCED ACTION', 24)], 510, 280), 5250, 5660.0, -2, 358.86)
    add(make_paper([('FORTY DOLLARS', 31), ('TOWARD THIRTY', 31)], 510, 280), 5250, 5280.0, 2, 369.41)
    add(make_card(IMG["houston_2012"], 850), 5250, 4721.0, 2, 374.35)
    add(make_paper([('SIX HUNDRED AND EIGHTEEN', 24), ('MILLION DOLLAR LOSS', 27)], 510, 280), 5250, 4162.0, -2, 377.76)
    add(make_paper([('ONE POINT TWO BILLION', 27), ('CUT IN EQUITY', 31)], 510, 280), 5250, 3782.0, 2, 385.65)
    add(make_card(IMG["shredder"], 850), 5250, 3276.5, -2, 391.40)
    add(make_paper([('SEC INQUIRY', 31), ('TWENTY-SECOND OF OCTOBER', 24)], 510, 280), 5250, 2771.0, -2, 393.89)
    add(make_paper([('THE SHREDDING', 31), ('BEGAN', 34)], 510, 280), 5250, 2391.0, 2, 397.00)
    # ---- CH 2 ----
    add(make_card(IMG["smith_bell"], 850), 5250, 1832.0, 2, 407.33)
    add(make_paper([('RESTATING FOUR YEARS', 27), ('OF EARNINGS', 31)], 510, 280), 5250, 1273.0, -2, 408.31)
    add(make_paper([('FIVE HUNDRED AND EIGHTY-SIX', 24), ('MILLION THAT NEVER EXISTED', 24)], 510, 280), 5250, 893.0, 2, 411.01)
    add(make_paper([('CUT TO JUNK', 31), ('TWENTY-EIGHTH OF NOVEMBER', 24)], 510, 280), 5250, 513.0, -2, 429.63)
    add(make_paper([('DYNEGY WALKED AWAY', 27), ('SIXTY-ONE CENTS', 31)], 510, 280), 6200, 340.0, 2, 433.43)
    add(make_card(IMG["dynegy_hq"], 850), 6200, 899.0, -2, 433.43)
    add(make_card(IMG["stock_chart"], 850), 6200, 1589.0, 2, 445.87)
    # ---- CH 5 ----
    add(make_card(IMG["moynihan"], 850), 6200, 2279.0, 2, 446.71)
    add(make_paper([('SIXTY-THREE POINT FOUR', 27), ('BILLION IN ASSETS', 27)], 510, 280), 6200, 2838.0, 2, 447.79)
    add(make_paper([('FOUR THOUSAND FIVE HUNDRED', 24), ('JOBS LOST IN HOUSTON', 27)], 510, 280), 6200, 3218.0, -2, 461.70)
    add(make_card(IMG["enron_1500"], 525), 6200, 3808.0, -2, 463.51)
    add(make_paper([('THIRTY-SEVEN THOUSAND', 27), ('PROMISED', 31)], 510, 280), 6200, 4398.0, 2, 467.51)
    add(make_paper([('RETIREMENT SAVINGS', 31), ('THE CRUELEST BLOW', 27)], 510, 280), 6200, 4778.0, -2, 474.87)
    add(make_card(IMG["bell_office"], 683), 6200, 5368.0, 2, 474.87)
    add(make_paper([('SIXTY-TWO PERCENT', 27), ('IN ENRON STOCK', 27)], 510, 280), 7150, 5660.0, 2, 481.24)
    add(make_paper([('FROZEN', 34), ('TWENTY-SIXTH OF OCTOBER', 24)], 510, 280), 7150, 5280.0, -2, 493.67)
    add(make_card(IMG["vault_door"], 618), 7150, 4690.0, -2, 493.67)
    add(make_paper([('ONE POINT TWO BILLION', 27), ('OF SAVINGS WIPED OUT', 24)], 510, 280), 7150, 4100.0, 2, 506.14)
    add(make_paper([('SEVENTY-FOUR BILLION', 27), ('SHAREHOLDER VALUE LOST', 24)], 510, 280), 7150, 3720.0, -2, 514.30)
    add(make_card(IMG["manhattan_pano"], 850), 7150, 3379.5, 2, 514.30)
    add(make_paper([('SEVENTY BILLION', 31), ('AT THE PEAK', 31)], 510, 280), 7150, 3039.0, 2, 522.99)
    add(make_card(IMG["capitol"], 850), 7150, 2578.5, -2, 534.80)
    add(make_card(IMG["senate_floor"], 850), 7150, 2093.0, -2, 535.13)
    # ---- CH 2 ----
    add(make_paper([('RIGHT TO REMAIN', 31), ('SILENT', 34)], 510, 280), 7150, 1688.0, 2, 537.72)
    add(make_paper([('ANDERSEN CONVICTED', 27), ('JUNE 2002', 31)], 510, 280), 7150, 1308.0, -2, 548.03)
    add(make_card(IMG["chicago_sunrise"], 850), 7150, 910.5, 2, 548.03)
    add(make_paper([('LICENCES SURRENDERED', 27), ('THE FIRM COLLAPSED', 27)], 510, 280), 7150, 513.0, 2, 562.15)
    add(make_paper([('FASTOW PLEADED GUILTY', 27), ('JANUARY 2004', 31)], 510, 280), 8100, 340.0, -2, 568.05)
    add(make_card(IMG["houston_court"], 850), 8100, 921.5, -2, 570.92)
    add(make_paper([('SIX YEARS', 34), ('IN PRISON', 31)], 510, 280), 8100, 1503.0, 2, 579.09)
    add(make_paper([('TRIAL OPENED', 31), ('JANUARY 2006', 31)], 510, 280), 8100, 1883.0, -2, 587.78)
    # ---- CH 5 ----
    add(make_card(IMG["courtroom_prov"], 850), 8100, 2407.0, 2, 587.78)
    add(make_paper([('A LOSS OF CONFIDENCE', 27), ('OR FRAUD', 31)], 510, 280), 8100, 2931.0, 2, 602.27)
    add(make_card(IMG["courtroom_milw"], 850), 8100, 3454.5, -2, 605.42)
    add(make_paper([('SIX COUNTS', 31), ('LAY', 34)], 510, 280), 8100, 3978.0, 2, 607.53)
    add(make_paper([('NINETEEN COUNTS', 31), ('SKILLING', 34)], 510, 280), 8100, 4358.0, -2, 609.49)
    add(make_card(IMG["ken_lay"], 567), 8100, 4948.0, 2, 621.90)
    add(make_card(IMG["aspen"], 850), 9050, 5516.5, 2, 630.95)
    add(make_paper([('DIED INNOCENT', 31), ('CONVICTIONS VACATED', 27)], 510, 280), 9050, 4993.0, 2, 638.52)
    add(make_paper([('TWENTY-FOUR YEARS', 27), ('AND FOUR MONTHS', 27)], 510, 280), 9050, 4613.0, -2, 642.04)
    add(make_card(IMG["usp_tucson"], 850), 9050, 4162.5, -2, 643.60)
    add(make_paper([('CUT TO FOURTEEN YEARS', 27), ('JUNE 2013', 31)], 510, 280), 9050, 3712.0, 2, 651.89)
    add(make_card(IMG["supreme_court"], 850), 9050, 3153.0, 2, 664.83)
    add(make_paper([('EIGHTY-FIVE THOUSAND', 27), ('JOBS GONE', 31)], 510, 280), 9050, 2594.0, 2, 675.81)
    add(make_card(IMG["bush_sarbanes"], 850), 9050, 2068.0, -2, 685.35)
    # ---- CH 2 ----
    add(make_paper([('SARBANES-OXLEY', 31), ('THIRTIETH OF JULY 2002', 24)], 510, 280), 9050, 1542.0, 2, 685.92)
    add(make_card(IMG["sarbanes"], 555), 9050, 952.0, -2, 685.92)
    add(make_card(IMG["manhattan_bridge"], 850), 9050, 359.5, 2, 700.32)
    add(make_paper([('SEVEN BILLION', 31), ('TO SHAREHOLDERS', 27)], 510, 280), 10000, 340.0, -2, 704.43)
    add(make_paper([('TWENTY-ONE BILLION', 27), ('TO CREDITORS', 27)], 510, 280), 10000, 720.0, 2, 710.91)
    add(make_paper([('ENRON CREDITORS RECOVERY', 24), ('NOVEMBER 2004', 31)], 510, 280), 10000, 1100.0, -2, 721.42)
    add(make_card(IMG["enron_downtown"], 850), 10000, 1659.0, -2, 727.25)
    # ---- CH 5 ----
    add(make_paper([('THE LESSON', 34), ('EVERYONE BELIEVED', 27)], 510, 280), 10000, 2218.0, -2, 733.16)
    add(make_card(IMG["minutemaid"], 850), 10000, 2777.0, 2, 733.16)
    add(make_paper([('ENRON: THE COMPANY', 27), ('THAT FAKED SEVENTY-FOUR BILLION', 20), ('AND DESTROYED ITS WORKERS PENSIONS', 20)], 510, 280), 10000, 3336.0, 2, 751.57)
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
