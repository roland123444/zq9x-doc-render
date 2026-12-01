"""Hiroshima — board engine (video #17 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: the 70,000–80,000 day-one
dead is "the figure most often given" (disputed — flagged on the L20 paper);
the 140,000 toll is "by the end of 1945" (an estimate — flagged on the L35
paper); the invasion-casualty debate is presented as the argument it remains
(FACT-NOTES.md). All other figures are verified in FACT-NOTES.md
(130,000 people, 10 feet, 9,700 pounds, 64 kilograms, 15 kilotons,
40,000 feet, 4.7 square miles, 9 countries).

Stamps: 2 KILLED stamps on place photos only (ruins_october L20, ruins_elevated L35); no bodies, no gore — ever.
Marks: no red X (no disputed claim needs one); four red
underlines on the big spoken sums (L4 "130,000 PEOPLE"; L18 "40,000 FEET";
L20 "70,000–80,000"; L35 "140,000 DEAD").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (660.68 s, 19,820 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 655.50, reveal zoom-out at 652.30.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    aerial_after="aerial_after.jpg",
    aioi_aiming="aioi_aiming.png",
    aioi_prewar="aioi_prewar.jpg",
    atomic_bombing_japan="atomic_bombing_japan.jpg",
    blackrain_painting="blackrain_painting.jpg",
    calutron="calutron.jpg",
    cenotaph="cenotaph.jpg",
    dome_1945="dome_1945.jpg",
    dome_modern="dome_modern.jpg",
    dome_modern_city="dome_modern_city.jpg",
    dome_river="dome_river.jpg",
    dome_south="dome_south.jpg",
    e_award="e_award.jpg",
    einstein_letter="einstein_letter.png",
    enola_crew="enola_crew.jpg",
    enola_pano="enola_pano.jpg",
    fatman_mockup="fatman_mockup.jpg",
    ferebee_portrait="ferebee_portrait.jpg",
    groves_portrait="groves_portrait.jpg",
    hall_inside="hall_inside.jpg",
    hanford_tplant="hanford_tplant.jpg",
    hirohito_announce="hirohito_announce.jpg",
    hiroshima_fireball="hiroshima_fireball.jpg",
    hiroshima_map1945="hiroshima_map1945.jpg",
    hiroshima_street_before="hiroshima_street_before.jpg",
    hypocenter="hypocenter.jpg",
    kokura_map="kokura_map.jpg",
    kyoto_temple="kyoto_temple.jpg",
    littleboy_bomb="littleboy_bomb.jpg",
    littleboy_loading="littleboy_loading.jpg",
    littleboy_pit="littleboy_pit.jpg",
    losalamos_d="losalamos_d.png",
    memorial_hall="memorial_hall.jpg",
    memorial_hall_2017="memorial_hall_2017.jpg",
    memorial_mound="memorial_mound.jpg",
    missouri_surrender="missouri_surrender.jpg",
    motoyasu_river="motoyasu_river.jpg",
    mushroom_cloud="mushroom_cloud.jpg",
    nagasaki_cloud="nagasaki_cloud.jpg",
    oppenheimer_house="oppenheimer_house.jpg",
    oppenheimer_portrait="oppenheimer_portrait.jpg",
    parsons_loading="parsons_loading.jpg",
    potsdam_three="potsdam_three.png",
    redcross_hospital="redcross_hospital.jpg",
    ruins_aerial="ruins_aerial.jpg",
    ruins_elevated="ruins_elevated.jpg",
    ruins_hondori="ruins_hondori.png",
    ruins_october="ruins_october.png",
    sandstone="sandstone.jpg",
    shadow_stone="shadow_stone.png",
    stimson_portrait="stimson_portrait.jpg",
    strike_mosaic="strike_mosaic.jpg",
    surrender_document="surrender_document.jpg",
    szilard_portrait="szilard_portrait.jpg",
    tibbets_crew="tibbets_crew.jpg",
    tinian_airfield="tinian_airfield.jpg",
    tinian_prep="tinian_prep.jpg",
    tram_651="tram_651.jpg",
    trinity_ctbto="trinity_ctbto.jpg",
    trinity_fireball="trinity_fireball.jpg",
    trinity_jumbo="trinity_jumbo.jpg",
    truman_kheel="truman_kheel.jpg",
    truman_portrait="truman_portrait.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "hiroshima_map_1942.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "hiroshima_map_1942.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 660.68  # 19,820 frames; voice 660.68, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 647.60  # network reveal: every tag returns (L40 photo lands)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# The maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# The maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38), not a pasted map.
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
    # Maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38), not a pasted map.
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
     (0.00, 500, 1100.0, 0.75, -2),
     (1.88, 500, 930.6, 1.00, -2),
     (3.13, 500.0, 826.0, 0.70, 0),
     (4.38, 500.0, 721.3, 0.68, -3),
     (11.97, 500, 1630.6, 1.08, 2),
     (24.23, 500, 2637.7, 1.00, -2),
     (25.48, 500.0, 2537.3, 0.70, 0),
     (26.73, 500.0, 2436.9, 0.63, 2),
     (27.86, 500.0, 2487.1, 0.60, 0),
     (28.98, 500.0, 2537.3, 0.65, 0),
     (30.11, 500.0, 2581.9, 0.73, 0),
     (31.23, 500, 2637.7, 0.93, 3),
     (37.79, 500, 3336.6, 1.08, -2),
     (38.86, 500.0, 3313.5, 1.18, 2),
     (40.29, 500.0, 3614.0, 0.68, -3),
     (54.85, 500, 5205.6, 1.00, -2),
     (56.10, 500.0, 5101.0, 0.70, 0),
     (57.35, 500.0, 4996.3, 0.68, -3),
     (59.38, 1450, 5670.6, 1.08, 2),
     (61.85, 500, 5205.6, 1.08, -2),
     (67.87, 1450, 4680.0, 1.10, 2),
     (69.12, 1383.3, 4818.0, 0.78, 0),
     (70.37, 1450.0, 5011.6, 0.63, -2),
     (74.26, 1450, 4050.6, 1.08, -3),
     (78.57, 1450, 3366.4, 1.18, 3),
     (88.82, 1300, 2290.0, 1.30, -3),
     (91.32, 1450.0, 2780.8, 0.68, -2),
     (94.67, 1450, 1809.6, 1.08, 3),
     (95.67, 1450, 1664.0, 1.18, 0),
     (95.82, 1450, 2440.0, 1.18, -3),
     (107.80, 1450.0, 445.2, 1.08, 3),
     (109.77, 1334.2, 726.9, 0.72, 0),
     (111.74, 1450.0, 694.2, 0.68, 2),
     (112.24, 2400, 559.4, 1.18, -2),
     (113.24, 1450.0, 481.5, 0.63, -3),
     (116.24, 1450, 1109.6, 1.08, 3),
     (125.66, 2550, 1183.0, 1.18, -2),
     (126.16, 2400.0, 1550.0, 1.15, -2),
     (126.66, 2400, 1363.0, 1.10, 0),
     (127.04, 2400, 2050.0, 1.08, 2),
     (128.16, 2400.0, 1215.4, 0.73, -3),
     (147.72, 2400, 3008.5, 1.18, -2),
     (150.22, 2796.5, 2371.4, 0.73, -3),
     (152.01, 2400, 3594.6, 1.08, 2),
     (154.72, 2400.0, 2877.6, 1.10, -2),
     (158.18, 2400.0, 4847.8, 1.18, 2),
     (160.68, 2400.0, 4273.6, 0.68, 3),
     (161.53, 2400, 5132.6, 1.08, -3),
     (162.18, 2400.0, 3888.2, 0.55, -2),
     (165.18, 2400, 4493.0, 1.18, 2),
     (174.59, 3350, 5670.6, 1.00, -3),
     (177.09, 3350.0, 4696.4, 0.68, 3),
     (181.59, 3350, 5670.6, 1.08, 2),
     (187.00, 3400, 5680.0, 1.08, 0),
     (189.98, 3500, 4052.6, 0.93, -3),
     (192.48, 3350.0, 4629.4, 0.63, -2),
     (201.27, 3350, 3661.2, 1.10, 3),
     (209.78, 3350, 2661.2, 1.08, -3),
     (212.09, 3350, 1962.6, 1.08, 3),
     (212.59, 3350.0, 1693.8, 0.68, -2),
     (216.78, 3350, 2661.2, 1.08, -3),
     (223.87, 3500.0, 1643.5, 0.94, 3),
     (226.37, 3350.0, 880.8, 0.68, -2),
     (230.87, 3350, 1872.5, 1.02, -3),
     (239.67, 3350, 1302.5, 1.10, 0),
     (243.07, 4300, 519.0, 1.18, 3),
     (245.57, 3380.0, 912.5, 0.63, 2),
     (250.07, 4300, 519.0, 1.18, 3),
     (251.00, 4300, 1102.4, 1.18, -2),
     (259.35, 4300, 1786.6, 1.08, -2),
     (261.85, 4300.0, 2591.7, 0.68, -3),
     (263.68, 4300, 2796.6, 1.08, 2),
     (282.90, 4300, 4156.6, 1.17, -2),
     (285.40, 4600.0, 3334.3, 0.80, -3),
     (289.15, 4300, 4506.6, 1.08, 2),
     (309.73, 4190.5, 5034.4, 1.18, -3),
     (310.23, 4450, 5100.0, 1.10, -2),
     (312.73, 4298.7, 4474.1, 0.68, 2),
     (317.23, 4300, 5418.0, 1.18, 3),
     (327.56, 5250, 5675.3, 1.10, -2),
     (328.99, 4984.1, 5636.1, 0.81, 0),
     (330.42, 5250.0, 5476.2, 0.68, -3),
     (335.43, 5250, 4706.0, 1.18, 2),
     (342.06, 5250, 4096.4, 1.14, -2),
     (342.34, 5250, 3427.9, 1.10, 2),
     (347.04, 5250, 4079.5, 1.24, -2),
     (347.54, 5250.0, 3487.9, 0.68, -3),
     (349.04, 5250.0, 3610.5, 0.68, 3),
     (359.92, 5550, 1966.6, 0.92, -2),
     (362.42, 5550.0, 2244.0, 0.80, -3),
     (366.92, 5250, 2116.6, 1.08, -2),
     (372.92, 5250, 1432.4, 1.18, 2),
     (375.89, 5250, 787.9, 1.10, 2),
     (378.39, 5820.0, 450.6, 0.68, -3),
     (379.89, 5725.0, 582.5, 0.73, 3),
     (382.89, 5250, 787.9, 1.10, -2),
     (394.67, 6200.0, 1613.8, 1.08, 2),
     (397.17, 6200.0, 270.6, 0.68, -3),
     (401.67, 6200, 1240.6, 1.08, -2),
     (425.20, 6200, 2250.6, 1.08, 2),
     (427.70, 6200.0, 1591.2, 0.63, 3),
     (434.03, 6200, 2950.6, 1.08, -3),
     (438.16, 6200.0, 2991.2, 1.02, -0.5),
     (442.29, 6200.0, 2927.5, 1.18, 2),
     (443.80, 6200.0, 4333.8, 1.08, 2),
     (446.30, 6200.0, 3632.0, 0.68, 3),
     (446.40, 6200, 4632.4, 1.14, -3),
     (447.80, 6200.0, 3318.4, 0.54, -2),
     (450.80, 6200, 3960.6, 1.08, 2),
     (459.21, 6200, 5321.6, 1.08, -3),
     (466.12, 6503.6, 5447.5, 0.78, -2.5),
     (467.85, 6222.4, 5553.5, 0.64, 0),
     (469.58, 6177.8, 5591.4, 0.59, 0),
     (473.04, 6200.0, 5599.0, 0.63, -2),
     (473.54, 7150, 5687.0, 1.18, 3),
     (474.54, 6200.0, 6148.5, 0.59, 2),
     (477.54, 6200, 5321.6, 1.08, -3),
     (482.15, 7150, 5054.6, 1.08, 3),
     (484.65, 7150.0, 4085.1, 0.68, -2),
     (489.15, 7150, 5054.6, 1.08, -3),
     (493.66, 7150, 4044.6, 1.08, 3),
     (496.31, 7150, 3164.2, 1.08, -2),
     (497.45, 7008.5, 3063.2, 0.75, 0),
     (498.59, 7034.2, 3055.1, 0.72, 0),
     (500.86, 7450.0, 2496.0, 0.80, 2),
     (502.36, 7150.0, 3579.6, 0.68, -3),
     (515.03, 7150, 2052.0, 1.10, 3),
     (516.28, 7023.4, 2129.6, 0.81, 0),
     (517.53, 7150.0, 2390.8, 0.68, -2),
     (523.82, 7150, 1120.6, 1.08, -3),
     (525.07, 7046.2, 1114.1, 0.72, 0),
     (526.32, 7150.0, 1107.6, 0.73, 3),
     (527.45, 7095.7, 1135.4, 0.68, 0),
     (528.57, 7041.4, 1163.2, 0.72, 0),
     (529.70, 7014.4, 1116.5, 0.75, 0),
     (530.82, 7150, 1120.6, 1.08, 2),
     (534.97, 8100, 509.0, 1.10, -3),
     (536.62, 7943.2, 685.8, 0.84, 0),
     (538.28, 7800.0, 334.7, 0.86, 0.0),
     (541.59, 8100.0, 760.4, 0.79, 3),
     (543.32, 8100, 1171.2, 1.08, -2),
     (545.82, 8100.0, 2137.0, 0.68, 2),
     (550.32, 8100, 1458.6, 1.08, 3),
     (556.75, 8100, 2713.4, 1.10, -2),
     (559.25, 8100.0, 2137.0, 0.68, 2),
     (563.75, 8100, 2713.4, 1.18, 3),
     (573.79, 8100, 4057.6, 1.17, -2),
     (576.29, 8100.0, 3048.6, 0.63, 2),
     (580.79, 8100, 3707.6, 1.08, 3),
     (582.76, 8100.0, 3725.9, 1.02, 0),
     (584.74, 8100.0, 4098.0, 1.08, -2),
     (585.25, 8100, 4382.0, 1.05, 2),
     (587.24, 8100.0, 5106.4, 0.68, 2),
     (591.74, 8100, 4407.6, 1.08, 3),
     (594.41, 8100, 5660.5, 1.18, -2),
     (596.91, 8100.0, 5106.4, 0.68, 2),
     (601.41, 8100, 5660.5, 1.18, 3),
     (608.06, 9050.0, 4711.8, 1.10, -2),
     (610.56, 9050.0, 5640.4, 0.68, 2),
     (612.81, 8773.7, 5502.1, 0.75, 0),
     (613.93, 8721.8, 5433.0, 0.85, 0),
     (615.06, 9050, 5363.9, 1.10, 3),
     (617.61, 9050, 4675.9, 1.10, -2),
     (620.11, 9050.0, 4013.6, 0.63, 2),
     (624.61, 9050, 4675.9, 1.10, 3),
     (631.67, 9050, 3421.0, 1.10, -2),
     (632.92, 8977.1, 3446.2, 1.18, 0),
     (634.17, 9050.0, 3171.3, 0.58, 2),
     (636.42, 8959.0, 3446.2, 1.18, 0),
     (638.67, 9050, 3421.0, 1.10, 3),
     (647.60, 9050, 2514.5, 1.05, 2),
     (652.30, 5400, 3000, 0.18, 0),
     (653.90, 5550, 3000, 0.16, 0),
     (655.50, 5400, 3000, 0.18, 0),
     (660.68, 5400, 3000, 0.18, 0),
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
        ((500, 1125.0), '6 AUGUST 1945 · ONE BOMB', 1.88, (190, -170)),
        ((500, 2831.0), 'BUILT IN SECRET', 24.23, (190, 250)),
        ((500, 3531.0), 'EINSTEIN · SZILARD · 1939', 37.79, (190, -170)),
        ((500, 5400.0), 'THE MANHATTAN PROJECT', 54.85, (190, 250)),
        ((1450, 4855.0), 'LOS ALAMOS · OAK RIDGE · HANFORD', 67.87, (-350, -170)),
        ((1450, 2566.0), 'LITTLE BOY · 10 FEET', 88.82, (40, -35)),
        ((1850, 904.0), 'TRINITY · 16 JULY 1945', 107.80, (-350, -350)),
        ((2400, 1658.0), 'POTSDAM · 26 JULY 1945', 125.66, (190, 250)),
        ((2400, 3039.0), 'THE TARGET COMMITTEE', 147.72, (-350, -350)),
        ((2400, 4577.0), 'KYOTO SPARED · STIMSON', 158.18, (190, 250)),
        ((3400, 5865.0), '25 JULY 1945 · THE ORDER', 174.59, (-350, -350)),
        ((3350, 4545.0), 'TINIAN · THE 509TH', 189.98, (-350, -350)),
        ((3350, 2555.0), 'PARSONS · 5 AUGUST', 209.78, (190, -170)),
        ((3350, 1457.0), '02:45 · SIX HOURS NORTH', 223.87, (-350, 120)),
        ((4300, 663.0), 'A CLEAR MORNING', 243.07, (190, -170)),
        ((4300, 1981.0), '08:15:17 · FORTY THREE SECONDS', 259.35, (-350, 120)),
        ((4300, 4001.0), 'THE FIREBALL', 282.90, (-180.0, 18)),
        ((4350, 5565.0), 'THE MUSHROOM CLOUD', 310.23, (190, -170)),
        ((5250, 5865.0), '4.7 SQUARE MILES', 327.56, (190, 250)),
        ((5650, 3880.0), '70,000–80,000 DEAD', 342.06, (-350, -350)),
        ((5250, 2311.0), 'BLACK RAIN', 359.92, (190, -170)),
        ((5250, 979.0), 'HIBAKUSHA', 375.89, (190, 250)),
        ((6500, 1135.0), 'TRUMAN SPEAKS', 394.67, (-350, 80)),
        ((6500, 2145.0), 'NAGASAKI · 9 AUGUST', 425.20, (-350, -350)),
        ((6200, 4155.0), 'USS MISSOURI · 2 SEPTEMBER', 443.80, (-350, 80)),
        ((6200, 5516.0), 'THE A-BOMB DOME · 1996', 459.21, (190, 250)),
        ((7150, 5249.0), 'A MILLION MEN', 482.15, (-350, 80)),
        ((7500, 3889.0), 'THE ARGUMENT · NEVER SETTLED', 493.66, (-350, -170)),
        ((7150, 2169.0), '1949 · THE SOVIET BOMB', 515.03, (190, -170)),
        ((7150, 1315.0), 'THE HYDROGEN BOMB', 523.82, (190, 250)),
        ((8100, 643.0), 'THE SCIENTISTS', 534.97, (190, -170)),
        ((8100, 1653.0), 'OPPENHEIMER · CLEARANCE REVOKED', 543.32, (-350, -170)),
        ((8100, 2892.0), 'THE SURVIVORS', 556.75, (-350, 120)),
        ((7550, 4452.0), 'THE NAMES READ ALOUD', 573.79, (40, -350)),
        ((8100, 4602.0), 'LESS THAN 5 TONS · 140,000', 584.74, (190, -170)),
        ((8100, 5839.0), 'ONLY SCALE', 594.41, (-350, 80)),
        ((9050, 5355.0), 'WHY IT MATTERS', 608.06, (-350, -350)),
        ((9050, 4867.0), 'NINE COUNTRIES', 617.61, (-350, 80)),
        ((9050, 3559.0), 'THE PICTURE THAT STAYS', 631.67, (190, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 785.0), (500, 1485.0), 11.97, 1.0, 'spoke'), ((500, 785.0), (500, 2493.0), 24.23, 1.0, 'spoke'), ((500, 785.0), (500, 3191.0), 37.79, 1.0, 'spoke'), ((500, 785.0), (500, 4125.5), 38.86, 1.0, 'spoke'), ((500, 785.0), (500, 5060.0), 54.85, 1.0, 'spoke'), ((500, 785.0), (1450, 5525.0), 59.38, 1.0, 'spoke'), ((500, 785.0), (1450, 4560.0), 67.87, 1.0, 'spoke'), ((500, 785.0), (1450, 3905.0), 74.26, 1.0, 'spoke'), ((500, 785.0), (1450, 3245.5), 78.57, 1.0, 'spoke'), ((500, 785.0), (1450, 2320.0), 88.82, 1.0, 'spoke'), ((500, 785.0), (1450, 1664.0), 94.67, 1.0, 'spoke'), ((500, 785.0), (1450, 964.0), 107.8, 1.0, 'spoke'), ((500, 785.0), (2400, 436.5), 112.24, 1.0, 'spoke'), ((500, 785.0), (2400, 1363.0), 125.66, 1.0, 'spoke'), ((500, 785.0), (2400, 2018.0), 127.04, 1.0, 'spoke'), ((500, 785.0), (2400, 2888.5), 147.72, 1.0, 'spoke'), ((500, 785.0), (2400, 3449.0), 152.01, 1.0, 'spoke'), ((500, 785.0), (2400, 4373.0), 158.18, 1.0, 'spoke'), ((500, 785.0), (2400, 4987.0), 161.53, 1.0, 'spoke'), ((3350, 5525.0), (3350, 1302.5), 174.59, 1.0, 'spoke'), ((3350, 4208.5), (3350, 1302.5), 189.98, 1.0, 'spoke'), ((3350, 3518.5), (3350, 1302.5), 201.27, 1.0, 'spoke'), ((3350, 2516.0), (3350, 1302.5), 209.78, 1.0, 'spoke'), ((3350, 1817.0), (3350, 1302.5), 212.09, 1.0, 'spoke'), ((3350, 1302.5), (4300, 399.0), 243.07, 1.0, 'spoke'), ((3350, 1302.5), (4300, 982.0), 251.0, 1.0, 'spoke'), ((3350, 1302.5), (4300, 1641.0), 259.35, 1.0, 'spoke'), ((3350, 1302.5), (4300, 2651.0), 263.68, 1.0, 'spoke'), ((3350, 1302.5), (4300, 3661.0), 282.9, 1.0, 'spoke'), ((3350, 1302.5), (4300, 4361.0), 289.15, 1.0, 'spoke'), ((3350, 1302.5), (4300, 5298.0), 310.23, 1.0, 'spoke'), ((3350, 1302.5), (5250, 5533.5), 327.56, 1.0, 'spoke'), ((3350, 1302.5), (5250, 4586.0), 335.43, 1.0, 'spoke'), ((3350, 1302.5), (5250, 3959.5), 342.06, 1.0, 'spoke'), ((3350, 1302.5), (5250, 3285.0), 342.34, 1.0, 'spoke'), ((5250, 1971.0), (6200, 2105.0), 359.92, 1.0, 'spoke'), ((5250, 1305.0), (6200, 2105.0), 372.92, 1.0, 'spoke'), ((5250, 645.0), (6200, 2105.0), 375.89, 1.0, 'spoke'), ((6200, 1095.0), (6200, 2105.0), 394.67, 1.0, 'spoke'), ((6200, 2105.0), (6200, 2805.0), 434.03, 1.0, 'spoke'), ((6200, 2105.0), (6200, 3815.0), 443.8, 1.0, 'spoke'), ((6200, 2105.0), (6200, 4495.5), 446.4, 1.0, 'spoke'), ((6200, 2105.0), (6200, 5176.0), 459.21, 1.0, 'spoke'), ((6200, 2105.0), (7150, 5567.0), 473.54, 1.0, 'spoke'), ((6200, 2105.0), (7150, 4909.0), 482.15, 1.0, 'spoke'), ((6200, 2105.0), (7150, 3899.0), 493.66, 1.0, 'spoke'), ((6200, 2105.0), (7150, 3199.0), 496.31, 1.0, 'spoke'), ((6200, 2105.0), (7150, 1932.0), 515.03, 1.0, 'spoke'), ((6200, 2105.0), (7150, 975.0), 523.82, 1.0, 'spoke'), ((8100, 389.0), (9050, 2394.5), 534.97, 1.0, 'spoke'), ((8100, 1313.0), (9050, 2394.5), 543.32, 1.0, 'spoke'), ((8100, 2592.5), (9050, 2394.5), 556.75, 1.0, 'spoke'), ((8100, 3562.0), (9050, 2394.5), 573.79, 1.0, 'spoke'), ((8100, 4262.0), (9050, 2394.5), 584.74, 1.0, 'spoke'), ((8100, 5540.5), (9050, 2394.5), 594.41, 1.0, 'spoke'), ((9050, 5221.0), (9050, 2394.5), 608.06, 1.0, 'spoke'), ((9050, 4533.0), (9050, 2394.5), 617.61, 1.0, 'spoke'), ((9050, 3301.0), (9050, 2394.5), 631.67, 1.0, 'spoke'), ((9050, 2394.5), (9050, 1716.0), 654.56, 1.0, 'spoke'), ((500, 785.0), (3350, 1302.5), 222.87, 1.0, 'rail'), ((3350, 1302.5), (6200, 2105.0), 424.2, 1.0, 'rail'), ((6200, 2105.0), (9050, 2394.5), 647.97, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 785.0), 184, 217, 1.88, 0.8), ((500, 3191.0), 169, 217, 37.79, 0.8), ((500, 5060.0), 170, 217, 54.85, 0.8), ((1450, 5525.0), 175, 217, 59.38, 0.8), ((1450, 2320.0), 283, 187, 88.82, 0.8), ((2400, 436.5), 283, 191, 112.24, 0.8), ((2400, 2018.0), 173, 217, 127.04, 0.8), ((2400, 3449.0), 254, 217, 152.01, 0.8), ((2400, 4987.0), 150, 217, 161.53, 0.8), ((3350, 3518.5), 283, 212, 201.27, 0.8), ((4300, 1641.0), 173, 217, 259.35, 0.8), ((4300, 2651.0), 144, 217, 263.68, 0.8), ((4300, 4361.0), 181, 217, 289.15, 0.8), ((6200, 2105.0), 181, 217, 425.2, 0.8), ((6200, 2805.0), 181, 217, 434.03, 0.8), ((6200, 3815.0), 277, 217, 443.8, 0.8), ((7150, 5567.0), 283, 189, 473.54, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((281.0, 4537.7), (507.6, 4537.7), 50.22, 0.5), ((4081.0, 4807.9), (4259.1, 4807.9), 310.23, 0.5), ((5031.0, 2724.3), (5218.1, 2724.3), 348.04, 0.5), ((7881.0, 4749.7), (8075.2, 4749.7), 585.73, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE PROJECT", "THE PROJECT · 1939–1945"),
                 (173.80, 176.80, "THE MISSION", "THE MISSION · JULY–AUGUST 1945"),
                 (359.63, 362.63, "THE COST", "THE COST · AUGUST–SEPTEMBER 1945"),
                 (534.62, 537.62, "THE LEGACY", "THE LEGACY · 1945–TODAY")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('1945', 2.42, 3.2, 'TR'), ('1939', 34.08, 3.2, 'TR'), ('1945', 60.66, 3.2, 'TR'), ('1945', 105.39, 3.2, 'TR'), ('1945', 352.33, 3.2, 'TR'), ('1996', 468.74, 3.2, 'TR'), ('1945', 642.84, 3.2, 'TR')]
TITLE_T = 655.50

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 655.50.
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
            # (Hiroshima) per-card position (gate h): 'TC' top-centre
            # (default), 'TR' top-right, 'BC' bottom-centre (yy=850).
            # Geometry: all TR initially; corrected per card after the
            # geo run (geo_year_cards.py, 5 samples per card).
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
        # TITLE DIM (Hiroshima fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Hiroshima fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Hiroshima fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THE DAY THE WORLD", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "CHANGED FOREVER", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "AUGUST 6, 1945", font(SERIF, 96), RED+(al,))
        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-658.66)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE PROJECT: board (photos + papers only, 10800x6000) ----
    add(make_paper([('6 AUGUST 1945', 27), ('ONE BOMB · ONE CITY', 24)], 510, 260), 500, 280.0, 2, 1.88)
    add(make_card(IMG["mushroom_cloud"], 551), 500, 785.0, -2, 1.88)
    add(make_card(IMG["ruins_aerial"], 653), 500, 1485.0, -2, 11.97)
    # ---- CH 3 ----
    add(make_paper([('BUILT IN SECRET', 27), ('FLOWN IN THE DARK', 24)], 510, 260), 500, 1990.0, 2, 19.70)
    add(make_card(IMG["enola_crew"], 850), 500, 2493.0, 2, 24.23)
    add(make_card(IMG["szilard_portrait"], 507), 500, 3191.0, -2, 37.79)
    add(make_paper([('1939', 31), ('THE LETTER', 27)], 510, 260), 500, 3696.0, 2, 38.86)
    add(make_card(IMG["einstein_letter"], 850), 500, 4125.5, -2, 38.86)
    add(make_paper([('MANHATTAN PROJECT', 24), ('130,000 PEOPLE', 27)], 510, 260), 500, 4555.0, 2, 50.22)
    add(make_card(IMG["groves_portrait"], 511), 500, 5060.0, 2, 54.85)
    add(make_card(IMG["oppenheimer_portrait"], 525), 1450, 5525.0, 2, 59.38)
    add(make_paper([('LOS ALAMOS', 27), ('OAK RIDGE · HANFORD', 24)], 510, 260), 1450, 5020.0, 2, 67.87)
    add(make_card(IMG["losalamos_d"], 850), 1450, 4560.0, -2, 67.87)
    add(make_card(IMG["calutron"], 820), 1450, 3905.0, -2, 74.26)
    add(make_card(IMG["hanford_tplant"], 850), 1450, 3245.5, -2, 78.57)
    add(make_paper([('LITTLE BOY', 27), ('10 FEET · 5 TONS', 27)], 510, 260), 1450, 2781.0, 2, 88.82)
    add(make_card(IMG["littleboy_bomb"], 850), 1450, 2320.0, 2, 88.82)
    # ---- CH 1 ----
    add(make_card(IMG["littleboy_pit"], 585), 1450, 1664.0, 2, 94.67)
    add(make_card(IMG["trinity_ctbto"], 489), 1450, 964.0, -2, 107.80)
    add(make_paper([('16 JULY 1945', 27), ('TRINITY', 31)], 510, 260), 1450, 459.0, 2, 112.24)
    add(make_card(IMG["trinity_fireball"], 850), 2400, 436.5, -2, 112.24)
    add(make_paper([('POTSDAM', 31), ('26 JULY 1945', 27)], 510, 260), 2400, 903.0, 2, 125.66)
    add(make_card(IMG["potsdam_three"], 850), 2400, 1363.0, 2, 125.66)
    # ---- CH 4 ----
    add(make_card(IMG["truman_portrait"], 518), 2400, 2018.0, 2, 127.04)
    add(make_paper([('TARGET COMMITTEE', 24), ('HIROSHIMA CHOSEN', 27)], 510, 260), 2400, 2523.0, 2, 140.96)
    add(make_card(IMG["strike_mosaic"], 850), 2400, 2888.5, -2, 147.72)
    add(make_card(IMG["hiroshima_map1945"], 762), 2400, 3449.0, -2, 152.01)
    add(make_paper([('KYOTO SPARED', 27), ('STIMSON DECIDES', 27)], 510, 260), 2400, 3954.0, 2, 158.18)
    add(make_card(IMG["kyoto_temple"], 850), 2400, 4373.0, 2, 158.18)
    add(make_card(IMG["stimson_portrait"], 451), 2400, 4987.0, 2, 161.53)
    add(make_card(IMG["tinian_prep"], 826), 3350, 5525.0, -2, 174.59)
    add(make_paper([('25 JULY 1945', 27), ('THE ORDER', 31)], 510, 260), 3350, 5020.0, 2, 175.20)
    add(make_paper([('TINIAN', 31), ('509TH COMPOSITE GROUP', 24)], 510, 260), 3350, 4710.0, 2, 189.98)
    add(make_card(IMG["tinian_airfield"], 850), 3350, 4208.5, 2, 189.98)
    add(make_card(IMG["tibbets_crew"], 850), 3350, 3518.5, 2, 201.27)
    add(make_paper([('5 AUGUST', 31), ('THE BOMB IS LOADED', 24)], 510, 260), 3350, 3020.0, 2, 209.78)
    add(make_card(IMG["littleboy_loading"], 850), 3350, 2516.0, -2, 209.78)
    # ---- CH 2 ----
    add(make_card(IMG["parsons_loading"], 819), 3350, 1817.0, -2, 212.09)
    add(make_card(IMG["enola_pano"], 850), 3350, 1302.5, 2, 223.87)
    add(make_paper([('02:45', 31), ('SIX HOURS NORTH', 24)], 510, 260), 3350, 983.0, 2, 224.57)
    add(make_paper([('A CLEAR MORNING', 24), ('THE WARNING LIFTED', 24)], 510, 260), 3350, 673.0, 2, 243.07)
    add(make_card(IMG["aioi_prewar"], 850), 4300, 399.0, -2, 243.07)
    add(make_card(IMG["hiroshima_street_before"], 850), 4300, 982.0, -2, 251.00)
    add(make_card(IMG["ferebee_portrait"], 520), 4300, 1641.0, 2, 259.35)
    # ---- CH 5 ----
    add(make_paper([('08:15:17', 31), ('FORTY THREE SECONDS', 24)], 510, 260), 4300, 2146.0, 2, 260.50)
    add(make_card(IMG["aioi_aiming"], 431), 4300, 2651.0, 2, 263.68)
    add(make_paper([('THE FIREBALL', 27), ('SHADOWS ON STONE', 27)], 510, 260), 4300, 3156.0, 2, 282.90)
    add(make_card(IMG["hiroshima_fireball"], 510), 4300, 3661.0, -2, 282.90)
    add(make_card(IMG["shadow_stone"], 543), 4300, 4361.0, -2, 289.15)
    add(make_paper([('40,000 FEET', 27), ('THE MUSHROOM CLOUD', 24)], 510, 260), 4300, 4866.0, 2, 310.23)
    add(make_card(IMG["atomic_bombing_japan"], 850), 4300, 5298.0, 2, 310.23)
    add(make_card(IMG["ruins_hondori"], 850), 5250, 5533.5, -2, 327.56)
    add(make_paper([('4.7 SQUARE MILES', 24), ('NINE OF TEN BUILDINGS', 24)], 510, 260), 5250, 5037.0, 2, 329.92)
    add(make_card(IMG["tram_651"], 850), 5250, 4586.0, -2, 335.43)
    add(make_card(IMG["ruins_october"], 850), 5250, 3959.5, 2, 342.06)
    add(make_card(IMG["memorial_mound"], 850), 5250, 3285.0, 2, 342.34)
    add(make_paper([('70,000–80,000', 24), ('MOST OFTEN GIVEN', 24)], 510, 260), 5250, 2786.0, 2, 348.04)
    add(make_paper([('BLACK RAIN', 31), ('NO NAME · NO CURE', 24)], 510, 260), 5250, 2476.0, 2, 359.92)
    add(make_card(IMG["blackrain_painting"], 688), 5250, 1971.0, -2, 359.92)
    # ---- CH 2 ----
    add(make_card(IMG["redcross_hospital"], 850), 5250, 1305.0, -2, 372.92)
    add(make_card(IMG["memorial_hall"], 850), 5250, 645.0, 2, 375.89)
    add(make_paper([('HIBAKUSHA', 31), ('THE SURVIVORS', 27)], 510, 260), 6200, 280.0, 2, 376.87)
    add(make_paper([('TRUMAN SPEAKS', 27), ('6 AUGUST 1945', 27)], 510, 260), 6200, 590.0, 2, 394.67)
    add(make_card(IMG["truman_kheel"], 520), 6200, 1095.0, -2, 394.67)
    add(make_paper([('9 AUGUST', 31), ('NAGASAKI · SOVIETS', 24)], 510, 260), 6200, 1600.0, 2, 425.20)
    # ---- CH 5 ----
    add(make_card(IMG["nagasaki_cloud"], 544), 6200, 2105.0, 2, 425.20)
    add(make_card(IMG["hirohito_announce"], 544), 6200, 2805.0, 2, 434.03)
    add(make_paper([('2 SEPTEMBER', 31), ('USS MISSOURI', 27)], 510, 260), 6200, 3310.0, 2, 442.09)
    add(make_card(IMG["missouri_surrender"], 830), 6200, 3815.0, -2, 443.80)
    add(make_card(IMG["surrender_document"], 850), 6200, 4495.5, -2, 446.40)
    add(make_card(IMG["dome_1945"], 412), 6200, 5176.0, 2, 459.21)
    add(make_paper([('THE DOME STANDS', 24), ('1996 WORLD HERITAGE', 24)], 510, 260), 6200, 5681.0, 2, 473.54)
    add(make_card(IMG["dome_modern"], 850), 7150, 5567.0, 2, 473.54)
    add(make_card(IMG["kokura_map"], 760), 7150, 4909.0, -2, 482.15)
    add(make_paper([('A MILLION MEN', 27), ('THE ARGUMENT', 27)], 510, 260), 7150, 4404.0, 2, 483.73)
    add(make_card(IMG["aerial_after"], 653), 7150, 3899.0, 2, 493.66)
    add(make_card(IMG["trinity_jumbo"], 472), 7150, 3199.0, 2, 496.31)
    add(make_paper([('THE ARGUMENT', 27), ('NEVER SETTLED', 27)], 510, 260), 7150, 2694.0, 2, 501.36)
    add(make_paper([('1949', 31), ('THE SOVIET BOMB', 27)], 510, 260), 7150, 2384.0, 2, 508.56)
    # ---- CH 2 ----
    add(make_card(IMG["fatman_mockup"], 850), 7150, 1932.0, -2, 515.03)
    add(make_paper([('1,000 TIMES', 27), ('THE HYDROGEN BOMB', 24)], 510, 260), 7150, 1480.0, 2, 523.82)
    add(make_card(IMG["sandstone"], 509), 7150, 975.0, 2, 523.82)
    add(make_card(IMG["oppenheimer_house"], 850), 8100, 389.0, -2, 534.97)
    add(make_paper([('THE SCIENTISTS', 27), ('WARNINGS · PETITIONS', 24)], 510, 260), 8100, 808.0, 2, 542.09)
    add(make_card(IMG["e_award"], 843), 8100, 1313.0, 2, 543.32)
    add(make_paper([('CLEARANCE REVOKED', 24), ('THE NEXT BOMB', 27)], 510, 260), 8100, 1818.0, 2, 544.94)
    # ---- CH 5 ----
    add(make_paper([('THE SURVIVORS', 27), ('TELL THE STORY', 27)], 510, 260), 8100, 2128.0, 2, 556.75)
    add(make_card(IMG["hall_inside"], 850), 8100, 2592.5, -2, 556.75)
    add(make_paper([('THE NAMES', 31), ('READ ALOUD', 27)], 510, 260), 8100, 3057.0, 2, 573.79)
    add(make_card(IMG["cenotaph"], 433), 8100, 3562.0, 2, 573.79)
    add(make_card(IMG["ruins_elevated"], 798), 8100, 4262.0, -2, 584.74)
    add(make_paper([('LESS THAN 5 TONS', 24), ('140,000 DEAD', 27)], 510, 260), 8100, 4767.0, 2, 585.73)
    add(make_paper([('ONLY SCALE', 31), ('THE QUESTION', 27)], 510, 260), 8100, 5077.0, 2, 594.41)
    add(make_card(IMG["dome_river"], 850), 8100, 5540.5, 2, 594.41)
    add(make_paper([('WHY IT MATTERS', 27), ('STILL HERE', 31)], 510, 260), 9050, 5720.0, 2, 604.19)
    add(make_card(IMG["dome_modern_city"], 850), 9050, 5221.0, -2, 608.06)
    add(make_card(IMG["memorial_hall_2017"], 850), 9050, 4533.0, 2, 617.61)
    add(make_paper([('NINE COUNTRIES', 27), ('STILL HERE', 31)], 510, 260), 9050, 4034.0, 2, 618.13)
    add(make_paper([('A CLEAR MORNING', 24), ('BEFORE IT CAME', 27)], 510, 260), 9050, 3724.0, 2, 626.77)
    add(make_card(IMG["motoyasu_river"], 850), 9050, 3301.0, -2, 631.67)
    add(make_paper([('6 AUGUST 1945', 27), ('NEVER UNCHANGED', 24)], 510, 260), 9050, 2878.0, 2, 642.24)
    add(make_card(IMG["dome_south"], 850), 9050, 2394.5, 2, 648.97)
    # ---- CH 2 ----
    add(make_card(IMG["hypocenter"], 433), 9050, 1716.0, 2, 654.56)
    # 2 KILLED stamps on place photos (ruins_october, ruins_elevated), never bodies — see STAMPS.
    # (Hiroshima: two stamps for the dead — the ruined city, the toll.)
    return [
            (make_stamp("KILLED"), (5250, 3959.5), -12, 348.04, None),
            (make_stamp("KILLED"), (8100, 4262.0), -12, 586.25, None),
           ]

SHAKE_TIMES = (348.04, 586.25)  # 2 KILLED stamps (Hiroshima)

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
        # (Hiroshima) NO RGB split on stamp slams (positional shake only).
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
