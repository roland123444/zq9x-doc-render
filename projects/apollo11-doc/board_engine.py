"""Apollo 11 — board engine (video #14b of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: "a man" vs "man" is
still argued over (flagged on the L27 paper, never asserted either way);
the fuel left is "perhaps half a minute" (attributed estimate); the
600-million audience is an estimate; the flag's fate is not claimed
(the Apollo 11 flag was knocked over by the ascent blast, per Aldrin).
All other figures are NASA-verified (363 feet, 7.5 million pounds of
thrust, 400,000 people, $25 billion, 842 pounds of Moon rock).

Stamps: 1 KILLED stamp on a place photo only (apollo1_van L11, the launch
pad); no bodies, no gore — ever.
Marks: no red X (the 'a man' dispute is flagged on the L27 paper); four red
underlines on the big spoken sums (L9 "363 FEET TALL"; L10 "400,000 PEOPLE";
L35 "842 POUNDS"; L22 "1201 · 1202").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (716.78 s, 21,503 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 711.78, reveal zoom-out at 708.59.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    aldrin_flag="aldrin_flag.jpg",
    aldrin_ladder="aldrin_ladder.jpg",
    aldrin_moon="aldrin_moon.jpg",
    aldrin_portrait="aldrin_portrait.jpg",
    aldrin_suitup="aldrin_suitup.jpg",
    apollo10_lm="apollo10_lm.jpg",
    apollo1_crew="apollo1_crew.jpg",
    apollo1_van="apollo1_van.jpg",
    armstrong_portrait="armstrong_portrait.jpg",
    armstrong_x15="armstrong_x15.jpg",
    bootprint="bootprint.jpg",
    cape="cape.jpg",
    capsule="capsule.jpg",
    cernan="cernan.jpg",
    collins_portrait="collins_portrait.jpg",
    columbia="columbia.jpg",
    crew_checks="crew_checks.jpg",
    crew_portrait="crew_portrait.jpg",
    crew_press="crew_press.jpg",
    crew_prime="crew_prime.jpg",
    crew_saturnv="crew_saturnv.jpg",
    crew_training="crew_training.jpg",
    eagle_lm="eagle_lm.jpg",
    earth_blue="earth_blue.jpg",
    earth_lm="earth_lm.jpg",
    earthrise="earthrise.jpg",
    earthrise2="earthrise2.jpg",
    gagarin="gagarin.jpg",
    gemini7="gemini7.jpg",
    gemini_rendezvous="gemini_rendezvous.jpg",
    hornet_approaches="hornet_approaches.jpg",
    kennedy="kennedy.jpg",
    kennedy_rice="kennedy_rice.jpg",
    kranz="kranz.jpg",
    liftoff_fisheye="liftoff_fisheye.jpg",
    liftoff_tower="liftoff_tower.jpg",
    lm_ascent="lm_ascent.jpg",
    mcc_celebrate="mcc_celebrate.jpg",
    mcc_eva="mcc_eva.jpg",
    mcc_trajectory="mcc_trajectory.jpg",
    moon_craters="moon_craters.jpg",
    moon_map="moon_map.jpg",
    moon_rocks="moon_rocks.jpg",
    moon_surface="moon_surface.jpg",
    parade="parade.jpg",
    parade2="parade2.jpg",
    plaque="plaque.jpg",
    plaque_closeup="plaque_closeup.jpg",
    prelaunch_crew="prelaunch_crew.jpg",
    quarantine="quarantine.jpg",
    rocks_container="rocks_container.jpg",
    saturn_engines="saturn_engines.jpg",
    saturn_launch="saturn_launch.jpg",
    saturn_launch2="saturn_launch2.jpg",
    saturn_pad39a="saturn_pad39a.jpg",
    saturn_pad_closeup="saturn_pad_closeup.jpg",
    saturn_rollout="saturn_rollout.jpg",
    saturn_vab="saturn_vab.jpg",
    splashdown="splashdown.jpg",
    sputnik="sputnik.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "moon_map.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "moon_map.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 716.78  # 21,503 frames; voice 716.78, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 703.86  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# The maps are photo cards (L6 moon map, L21 earth+LM, L24 moon craters). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# The maps are photo cards (L6 moon map, L21 earth+LM, L24 moon craters), not a pasted map.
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
    # Maps are photo cards (L6 moon map, L21 earth+LM, L24 moon craters), not a pasted map.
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
     (0.15, 500, 620.6, 1.08, -2),
     (2.85, 500.0, 898.0, 0.68, 2),
     (7.35, 500, 620.6, 1.08, 3),
     (26.49, 500, 1630.6, 1.08, -2),
     (28.99, 500.0, 1908.0, 0.68, 2),
     (33.49, 500, 1630.6, 1.00, 3),
     (35.13, 500, 1630.6, 1.08, -3),
     (36.77, 500.0, 2286.4, 1.08, -2),
     (38.02, 500.0, 2762.7, 0.72, 0),
     (39.27, 500.0, 2924.8, 0.68, 2),
     (43.77, 500, 2950.6, 1.08, 3),
     (55.90, 500, 3650.6, 1.08, -2),
     (58.40, 500.0, 3928.0, 0.68, 2),
     (62.90, 500, 3650.6, 1.08, 3),
     (73.15, 500, 4660.6, 1.08, -2),
     (77.59, 500.0, 4786.5, 0.78, 0.0),
     (82.02, 500.0, 4938.0, 0.68, 2),
     (85.67, 500, 4660.6, 1.08, 3),
     (86.75, 500, 4515.0, 1.05, -3),
     (87.82, 1450, 5687.0, 1.18, 3),
     (90.32, 880.0, 5544.8, 0.68, -2),
     (94.82, 1450, 5687.0, 1.18, -3),
     (104.60, 1450, 5054.6, 1.08, 3),
     (107.36, 1450.0, 4457.3, 0.68, -2),
     (111.86, 1450, 5054.6, 1.08, -3),
     (115.90, 1450, 4550, 0.68, 2),
     (129.88, 1450, 3734.6, 1.08, 3),
     (131.13, 1343.0, 3804.4, 0.81, 0),
     (132.38, 1450.0, 3985.2, 0.63, -2),
     (138.51, 1450, 2724.6, 1.08, -3),
     (139.76, 1362.5, 2744.8, 0.81, 0),
     (141.01, 1450.0, 2640.3, 0.68, -2),
     (142.04, 1450, 2024.6, 1.08, 3),
     (142.54, 1450.0, 2392.4, 0.63, 2),
     (149.19, 1450, 1014.6, 1.08, -3),
     (151.69, 1450.0, 1693.6, 0.68, 3),
     (156.19, 1450, 1014.6, 1.08, 2),
     (170.50, 1550, 1025, 1.08, -3),
     (175.16, 2400, 540.0, 1.05, -2),
     (176.16, 2400, 540.0, 1.18, -3),
     (178.66, 1647, 506.4, 0.68, 3),
     (180.31, 2400, 1210.6, 1.08, -2),
     (182.81, 2900, 1500, 0.68, 2),
     (187.31, 2400, 1210.6, 1.08, 3),
     (208.71, 2400, 2530.6, 1.08, -2),
     (210.66, 2400, 3230.6, 1.08, 2),
     (211.21, 2400.0, 2202.0, 0.68, -3),
     (216.59, 2080, 3720, 1.08, -2),
     (219.09, 2080, 4040, 0.63, 2),
     (221.34, 2291.1, 3922.0, 0.67, 0),
     (222.47, 2307.9, 3908.3, 0.80, 0),
     (223.59, 2400, 3930.6, 1.08, 3),
     (233.79, 2400.0, 5623.8, 1.08, -2),
     (236.29, 2400.0, 4653.3, 0.68, 2),
     (240.79, 2440, 5250.6, 1.08, 3),
     (244.20, 2440, 5291.2, 1.02, 0.0),
     (247.62, 2400.0, 5227.6, 1.18, -3),
     (248.43, 3350, 5673.9, 1.10, -2),
     (250.93, 2430.0, 5407.4, 0.59, 2),
     (255.43, 3350, 5673.9, 1.10, 3),
     (264.19, 3350, 4672.6, 1.08, -2),
     (265.44, 3164.5, 4772.0, 0.72, 0),
     (266.69, 3350.0, 4706.7, 0.68, -3),
     (267.91, 3350, 3972.6, 1.08, 2),
     (268.41, 3350.0, 4706.6, 0.68, 3),
     (269.95, 3350, 3272.6, 1.08, -3),
     (271.50, 3350, 2572.6, 1.08, 3),
     (276.29, 3350, 1872.6, 1.08, -2),
     (286.90, 3350, 1188.4, 1.10, 2),
     (293.54, 2850, 1009.5, 1.02, 2.5),
     (300.19, 3350.0, 483.0, 1.18, 3),
     (301.35, 4300, 553.5, 1.18, -2),
     (303.85, 3380.0, 659.7, 0.63, 2),
     (307.55, 4300, 962.5, 1.08, 3),
     (310.08, 4296.9, 1515.0, 0.68, 3),
     (312.31, 4300, 2247.6, 1.08, -2),
     (316.06, 4300, 2947.6, 1.08, 2),
     (317.12, 4300, 3647.6, 1.08, -3),
     (329.52, 4300, 4347.6, 1.08, 2),
     (331.24, 4300, 4800, 1.08, -3),
     (332.37, 5250, 5670.6, 1.08, 3),
     (333.89, 5250, 4970.6, 1.08, -2),
     (338.02, 4870.0, 4470.2, 0.68, 2),
     (342.52, 4300, 4347.6, 1.08, 3),
     (348.73, 5250, 3650.6, 1.08, -2),
     (349.98, 5202.7, 3775.9, 0.70, 0),
     (351.23, 5250.0, 3928.0, 0.63, -3),
     (359.67, 5250, 2950.6, 1.08, 2),
     (378.55, 5250, 1940.6, 1.08, -2),
     (379.80, 4999.0, 1904.3, 0.81, 0),
     (381.05, 5250.0, 1868.0, 0.68, -3),
     (382.88, 5250, 1299.0, 1.18, 2),
     (394.00, 5250, 1900, 1.18, 2),
     (414.25, 6200, 550.0, 1.18, -2),
     (416.75, 5630.0, 746.8, 0.73, 2),
     (425.24, 6200, 1890.6, 1.17, -3),
     (427.74, 6200.0, 862.0, 0.59, 3),
     (432.24, 6200, 1540.6, 1.08, 2),
     (444.59, 6200, 2826.5, 1.18, -3),
     (447.09, 6200.0, 1852.6, 0.59, 3),
     (451.59, 6200, 2476.5, 1.18, 2),
     (465.94, 6200.0, 3837.1, 1.08, -3),
     (468.44, 6700, 3000, 0.50, 3),
     (472.94, 6200, 3463.6, 1.08, 2),
     (480.49, 6200, 4473.6, 1.08, -3),
     (482.99, 6200.0, 3795.0, 0.59, 3),
     (488.91, 6200.0, 4802.7, 1.18, -2),
     (489.29, 6200, 5483.6, 1.08, 2),
     (491.79, 6200.0, 4504.9, 0.68, -3),
     (496.29, 6200, 5483.6, 1.08, -2),
     (504.09, 7150, 5690.0, 1.10, 2),
     (506.59, 7150.0, 5102.8, 0.68, -3),
     (511.09, 7150, 5690.0, 1.18, -2),
     (526.76, 7150, 4440.6, 1.08, 2),
     (527.27, 7150, 3740.6, 1.08, -3),
     (529.26, 7150.0, 4473.1, 0.68, -2),
     (534.70, 7150, 3040.6, 1.08, 3),
     (555.77, 7150, 2051.5, 1.18, -3),
     (558.27, 7150, 1500, 0.68, 3),
     (562.77, 7150, 2051.5, 1.18, 2),
     (565.18, 7150, 1423.6, 1.08, -3),
     (568.60, 7456.4, 926.1, 0.78, 0.0),
     (570.31, 7062.6, 1419.7, 0.63, 0),
     (572.01, 7150.0, 453.6, 0.68, 3),
     (576.51, 7150, 1423.6, 1.08, 2),
     (584.92, 8100, 620.6, 1.08, -3),
     (587.42, 7180.0, 896.6, 0.63, -2),
     (587.85, 8100, 1320.6, 1.08, 3),
     (588.92, 7658.0, 911.3, 0.68, 2),
     (591.92, 8100, 620.6, 1.08, -3),
     (595.37, 8100, 2020.6, 1.08, 3),
     (597.11, 7865.2, 2159.3, 0.78, 0),
     (598.84, 8100.0, 2298.0, 0.55, 2),
     (612.83, 8100, 2967.4, 1.18, -2),
     (618.84, 8100.0, 3021.8, 1.02, 0.0),
     (624.85, 8100.0, 3007.6, 1.10, 2),
     (626.22, 8100, 4311.6, 1.17, 3),
     (628.72, 9050, 3752.2, 0.68, 2),
     (636.41, 8100, 4623.3, 1.17, -2),
     (642.76, 8100.0, 5992.0, 1.08, 3),
     (645.26, 8100.0, 5290.0, 0.68, -2),
     (646.38, 7963.6, 5433.9, 0.59, 0),
     (647.51, 7827.1, 5577.8, 0.72, 0),
     (648.63, 7801.1, 5582.0, 0.75, 0),
     (649.76, 8100, 5618.6, 1.08, -3),
     (653.18, 5400, 3000, 0.16, 0),
     (662.26, 9050.0, 4696.2, 1.08, 3),
     (664.76, 9050.0, 5638.0, 0.63, -2),
     (666.84, 9050, 4660.6, 1.08, -3),
     (669.34, 9050.0, 3690.7, 0.68, 3),
     (673.84, 9050, 4660.6, 1.08, 2),
     (689.15, 9050, 4000.6, 1.17, -3),
     (691.65, 9050.0, 3052.9, 0.68, 3),
     (696.15, 9050, 3650.6, 1.08, 2),
     (703.86, 9050, 2646.5, 1.05, 2),
     (708.59, 5400, 3000, 0.18, 0),
     (711.78, 5400, 3000, 0.17, 0),
     (716.78, 5400, 3000, 0.17, 0),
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
        ((500, 815.0), '20 JULY 1969', 0.15, (190, -170)),
        ((500, 1825.0), 'A QUARTER OF A MILLION MILES', 26.49, (-350, -170)),
        ((900, 2745.0), 'SPUTNIK', 36.77, (40, 40)),
        ((500, 3845.0), 'FIRST MAN IN SPACE', 55.90, (190, -170)),
        ((500, 4855.0), "KENNEDY'S PLEDGE", 73.15, (190, -170)),
        ((1450, 5865.0), 'LAND A MAN ON THE MOON', 87.82, (-350, 250)),
        ((1450, 5299.0), 'WE CHOOSE TO GO', 104.60, (40, 40)),
        ((1750, 3629.0), 'EIGHT YEARS AWAY', 129.88, (-350, -170)),
        ((1450, 2919.0), 'SATURN FIVE · 363 FEET', 138.51, (190, 250)),
        ((1450, 1209.0), '400,000 PEOPLE · $25 BILLION', 149.19, (-350, -170)),
        ((2400, 705.0), 'APOLLO ONE · 1967', 176.16, (190, 250)),
        ((2400, 1405.0), 'GRISSOM · WHITE · CHAFFEE', 180.31, (190, -170)),
        ((2800, 3125.0), 'GEMINI · TEN FLIGHTS', 208.71, (-350, -170)),
        ((2750, 3775.0), 'APOLLO EIGHT', 216.59, (-350, -170)),
        ((2400, 5445.0), 'EARTHRISE', 233.79, (190, 250)),
        ((3350, 5865.0), 'APOLLO TEN', 248.43, (190, 250)),
        ((3350, 4867.0), 'ARMSTRONG · ALDRIN · COLLINS', 264.19, (-350, 250)),
        ((4300, 732.0), 'ALONE IN COLUMBIA', 301.35, (-350, -170)),
        ((4650, 1082.0), '16 JULY 1969', 307.55, (190, -170)),
        ((4300, 4542.0), 'LIFTOFF', 329.52, (190, -170)),
        ((5600, 3495.0), 'INTO ORBIT', 348.73, (190, -170)),
        ((5250, 2135.0), '1201 · 1202', 378.55, (190, 250)),
        ((6200, 725.0), 'BOULDER FIELD', 414.25, (190, -170)),
        ((6200, 1735.0), '17:17 HOUSTON TIME', 425.24, (190, 250)),
        ((6200, 2648.0), 'SEA OF TRANQUILITY', 444.59, (190, 250)),
        ((6500, 3958.0), 'THE LADDER', 465.94, (190, 250)),
        ((6550, 4318.0), 'ONE SMALL STEP', 480.49, (-350, -170)),
        ((6650, 5228.0), 'NINETEEN MINUTES LATER', 489.29, (-350, 40)),
        ((6900, 6115.0), 'MAGNIFICENT DESOLATION', 504.09, (190, -170)),
        ((6500, 3985.0), 'FORTY SEVEN POUNDS OF ROCK', 526.76, (190, 250)),
        ((7150, 1925.0), 'A MIRROR ON THE MOON', 555.77, (190, -170)),
        ((7500, 1268.0), 'TWENTY ONE HOURS ALONE', 565.18, (-350, -170)),
        ((8100, 815.0), '24 JULY 1969 · SPLASHDOWN', 584.92, (-350, -170)),
        ((8100, 2215.0), 'THREE WEEKS IN QUARANTINE', 595.37, (-350, -170)),
        ((8100, 4156.0), '842 POUNDS OF MOON ROCK', 626.22, (190, -170)),
        ((8100, 5863.0), 'GENE CERNAN · 1972', 642.76, (190, 250)),
        ((9350, 5255.0), 'NEVER ABOUT THE MOON', 662.26, (-350, -170)),
        ((9500, 4405.0), 'WEAKER THAN A CALCULATOR', 666.84, (-350, 40)),
        ((8650, 4245.0), 'SMALL AND BLUE', 689.15, (40, 40)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 475.0), (500, 1485.0), 26.49, 1.0, 'spoke'), ((500, 475.0), (500, 2805.0), 36.77, 1.0, 'spoke'), ((500, 475.0), (500, 3505.0), 55.9, 1.0, 'spoke'), ((500, 475.0), (500, 4515.0), 73.15, 1.0, 'spoke'), ((500, 475.0), (1450, 5567.0), 87.82, 1.0, 'spoke'), ((500, 475.0), (1450, 4909.0), 104.6, 1.0, 'spoke'), ((500, 475.0), (1450, 3589.0), 129.88, 1.0, 'spoke'), ((500, 475.0), (1450, 2579.0), 138.51, 1.0, 'spoke'), ((500, 475.0), (1450, 1879.0), 142.04, 1.0, 'spoke'), ((500, 475.0), (1450, 869.0), 149.19, 1.0, 'spoke'), ((2400, 420.0), (2400, 1065.0), 180.31, 1.0, 'spoke'), ((2400, 1065.0), (2400, 3085.0), 210.66, 1.0, 'spoke'), ((2400, 1065.0), (2400, 3785.0), 216.59, 1.0, 'spoke'), ((2400, 1065.0), (2400, 5105.0), 233.79, 1.0, 'spoke'), ((2400, 1065.0), (3350, 5531.0), 248.43, 1.0, 'spoke'), ((2400, 1065.0), (3350, 4527.0), 264.19, 1.0, 'spoke'), ((2400, 1065.0), (3350, 3827.0), 267.91, 1.0, 'spoke'), ((2400, 1065.0), (3350, 3127.0), 269.95, 1.0, 'spoke'), ((2400, 1065.0), (3350, 2427.0), 271.5, 1.0, 'spoke'), ((2400, 1065.0), (3350, 1727.0), 276.29, 1.0, 'spoke'), ((2400, 1065.0), (3350, 1066.0), 286.9, 1.0, 'spoke'), ((2400, 1065.0), (4300, 433.5), 301.35, 1.0, 'spoke'), ((2400, 1065.0), (4300, 1092.0), 307.55, 1.0, 'spoke'), ((2400, 1065.0), (4300, 2102.0), 312.31, 1.0, 'spoke'), ((2400, 1065.0), (5250, 5525.0), 332.37, 1.0, 'spoke'), ((2400, 1065.0), (5250, 4825.0), 333.89, 1.0, 'spoke'), ((5250, 3505.0), (5250, 2805.0), 359.67, 1.0, 'spoke'), ((5250, 2805.0), (5250, 1795.0), 378.55, 1.0, 'spoke'), ((5250, 2805.0), (5250, 1179.0), 382.88, 1.0, 'spoke'), ((5250, 2805.0), (6200, 430.0), 414.25, 1.0, 'spoke'), ((5250, 2805.0), (6200, 1395.0), 425.24, 1.0, 'spoke'), ((5250, 2805.0), (6200, 2356.5), 444.59, 1.0, 'spoke'), ((5250, 2805.0), (6200, 3318.0), 465.94, 1.0, 'spoke'), ((5250, 2805.0), (6200, 4328.0), 480.49, 1.0, 'spoke'), ((5250, 2805.0), (6200, 5338.0), 489.29, 1.0, 'spoke'), ((5250, 2805.0), (7150, 5570.0), 504.09, 1.0, 'spoke'), ((5250, 2805.0), (7150, 4295.0), 526.76, 1.0, 'spoke'), ((5250, 2805.0), (7150, 3595.0), 527.27, 1.0, 'spoke'), ((5250, 2805.0), (7150, 2895.0), 534.7, 1.0, 'spoke'), ((7150, 1931.5), (8100, 475.0), 584.92, 1.0, 'spoke'), ((7150, 1278.0), (8100, 475.0), 584.92, 1.0, 'spoke'), ((8100, 475.0), (8100, 1175.0), 587.85, 1.0, 'spoke'), ((8100, 475.0), (8100, 1875.0), 595.37, 1.0, 'spoke'), ((8100, 475.0), (8100, 2845.5), 612.83, 1.0, 'spoke'), ((8100, 475.0), (8100, 3816.0), 626.22, 1.0, 'spoke'), ((8100, 475.0), (8100, 4489.5), 636.41, 1.0, 'spoke'), ((8100, 475.0), (8100, 5473.0), 642.76, 1.0, 'spoke'), ((8100, 475.0), (9050, 5215.0), 662.26, 1.0, 'spoke'), ((8100, 475.0), (9050, 4515.0), 666.84, 1.0, 'spoke'), ((8100, 475.0), (9050, 3505.0), 689.15, 1.0, 'spoke'), ((8100, 475.0), (9050, 2526.5), 703.86, 1.0, 'spoke'), ((500, 475.0), (2400, 1065.0), 180.31, 1.0, 'rail'), ((2400, 1065.0), (5250, 2805.0), 359.67, 1.0, 'rail'), ((5250, 2805.0), (8100, 475.0), 584.92, 1.0, 'rail'), ((4300, 2802.0), (4300, 3502.0), 317.12, 1.0, 'spoke'), ((4300, 2102.0), (4300, 3502.0), 317.12, 1.0, 'spoke'), ((4300, 3502.0), (4300, 4202.0), 329.52, 1.0, 'spoke'), ((4300, 4902.0), (5250, 4825.0), 333.89, 1.0, 'spoke'), ((1450, 2579.0), (2400, 2385.0), 208.71, 1.0, 'spoke')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 475.0), 174, 217, 9.49, 0.8), ((500, 2805.0), 161, 217, 36.77, 0.8), ((500, 3505.0), 173, 217, 55.9, 0.8), ((500, 4515.0), 147, 217, 73.15, 0.8), ((1450, 1879.0), 174, 217, 142.04, 0.8), ((2400, 1065.0), 152, 217, 180.31, 0.8), ((2400, 3785.0), 217, 217, 216.59, 0.8), ((3350, 4527.0), 213, 217, 264.19, 0.8), ((3350, 3127.0), 173, 217, 269.95, 0.8), ((3350, 1727.0), 191, 217, 276.29, 0.8), ((5250, 1795.0), 273, 217, 387.76, 0.8), ((6200, 4328.0), 215, 217, 480.49, 0.8), ((7150, 5570.0), 283, 187, 504.09, 0.8), ((7150, 3595.0), 230, 217, 527.27, 0.8), ((7150, 2895.0), 209, 217, 534.7, 0.8), ((8100, 5473.0), 210, 217, 642.76, 0.8), ((9050, 4515.0), 216, 217, 678.04, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((1231.0, 3025.9), (1441.4, 3025.9), 138.24, 0.5), ((1231.0, 1315.9), (1457.6, 1315.9), 148.39, 0.5), ((7881.0, 3257.6), (8066.9, 3257.6), 624.65, 0.5), ((5031.0, 2246.6), (5235.4, 2246.6), 373.17, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE RACE", "THE RACE · 1957–1969"),
                 (166.8, 169.8, "THE FIRE AND THE CREW", "THE FIRE AND THE CREW · 1967–1969"),
                 (346.22, 349.22, "THE LANDING", "THE LANDING · 1969"),
                 (550.63, 553.63, "THE RETURN", "THE RETURN · 1969–1972")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('1969', 1.15, 3.2, 'TR'), ('1957', 34.47, 3.2, 'TR'), ('1961', 53.35, 3.2, 'TR'), ('1961', 79.49, 3.2, 'TR'), ('1962', 102.84, 3.2, 'TR'), ('1967', 172.94, 3.2, 'TR'), ('1965', 213.36, 1.03, 'TR'), ('1966', 214.54, 2.4, 'TR'), ('1968', 217.09, 3.2, 'TR'), ('1969', 246.76, 3.2, 'TR'), ('1969', 309.15, 3.2, 'TR'), ('1969', 530.8, 3.2, 'TR'), ('1972', 644.43, 3.2, 'TR')]
TITLE_T = 711.78

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 711.78.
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
            # (Apollo 11) per-card position (gate h): 'TC' top-centre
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
        # TITLE DIM (Apollo 11 fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Apollo 11 fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Apollo 11 fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THE DAY MAN", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "WALKED ON", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "THE MOON", font(SERIF, 96), RED+(al,))
        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-714.76)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE CRISIS: board (photos + papers only, 10800x6000) ----
    add(make_card(IMG["aldrin_ladder"], 523), 500, 475.0, -2, 0.15)
    add(make_paper([('SIX HUNDRED MILLION', 24), ('PEOPLE WATCHING', 27)], 510, 260), 500, 980.0, 2, 3.35)
    add(make_card(IMG["crew_portrait"], 827), 500, 1485.0, 2, 26.49)
    # ---- CH 3 ----
    add(make_paper([('A QUARTER OF', 27), ('A MILLION MILES', 27)], 510, 260), 500, 1990.0, 2, 27.39)
    add(make_paper([('SPUTNIK', 31), ('4 OCTOBER 1957', 27)], 510, 260), 500, 2300.0, 2, 36.77)
    add(make_card(IMG["sputnik"], 484), 500, 2805.0, -2, 36.77)
    add(make_card(IMG["gagarin"], 520), 500, 3505.0, 2, 55.90)
    add(make_paper([('FIRST MAN', 31), ('IN SPACE', 27)], 510, 260), 500, 4010.0, 2, 56.71)
    add(make_card(IMG["kennedy"], 440), 500, 4515.0, -2, 73.15)
    add(make_paper([('THE PLEDGE', 31), ('BEFORE THE DECADE', 24)], 510, 260), 500, 5020.0, 2, 82.52)
    add(make_paper([('LAND A MAN', 27), ('ON THE MOON', 27)], 510, 260), 500, 5330.0, 2, 87.82)
    add(make_card(IMG["moon_map"], 850), 1450, 5567.0, 2, 87.82)
    add(make_card(IMG["kennedy_rice"], 430), 1450, 4909.0, -2, 104.60)
    add(make_paper([('WE CHOOSE TO GO', 24), ('TO THE MOON', 27)], 510, 260), 1450, 4404.0, 2, 107.86)
    add(make_paper([('EIGHT YEARS', 31), ('ALMOST NOTHING', 27)], 510, 260), 1450, 4094.0, 2, 115.70)
    add(make_card(IMG["crew_training"], 496), 1450, 3589.0, 2, 129.88)
    add(make_paper([('363 FEET TALL', 27), ('7.5 MILLION POUNDS', 24)], 510, 260), 1450, 3084.0, 2, 138.24)
    add(make_card(IMG["saturn_rollout"], 824), 1450, 2579.0, -2, 138.51)
    # ---- CH 1 ----
    add(make_card(IMG["saturn_engines"], 523), 1450, 1879.0, -2, 142.04)
    add(make_paper([('400,000 PEOPLE', 27), ('$25 BILLION', 31)], 510, 260), 1450, 1374.0, 2, 148.39)
    add(make_card(IMG["saturn_vab"], 821), 1450, 869.0, 2, 149.19)
    add(make_paper([('APOLLO ONE', 31), ('27 JANUARY 1967', 27)], 510, 260), 1450, 364.0, 2, 172.19)
    add(make_card(IMG["apollo1_van"], 850), 2400, 420.0, -2, 176.16)
    add(make_card(IMG["apollo1_crew"], 456), 2400, 1065.0, 2, 180.31)
    add(make_paper([('GRISSOM · WHITE', 27), ('CHAFFEE', 31)], 510, 260), 2400, 1570.0, 2, 181.03)
    add(make_paper([('HATCH OPENS', 31), ('OUTWARD', 27)], 510, 260), 2400, 1880.0, 2, 197.46)
    # ---- CH 4 ----
    add(make_card(IMG["gemini_rendezvous"], 648), 2400, 2385.0, -2, 208.71)
    add(make_card(IMG["gemini7"], 650), 2400, 3085.0, -2, 210.66)
    add(make_card(IMG["earthrise"], 650), 2400, 3785.0, 2, 216.59)
    add(make_paper([('APOLLO EIGHT', 31), ('AROUND THE MOON', 27)], 510, 260), 2400, 4290.0, 2, 217.83)
    add(make_paper([('EARTHRISE', 31), ('CHRISTMAS EVE', 27)], 510, 260), 2400, 4600.0, 2, 233.79)
    add(make_card(IMG["earthrise2"], 649), 2400, 5105.0, -2, 233.79)
    add(make_paper([('APOLLO TEN', 31), ('NINE MILES', 27)], 510, 260), 2400, 5610.0, 2, 247.42)
    add(make_card(IMG["apollo10_lm"], 850), 3350, 5531.0, 2, 248.43)
    add(make_paper([('ARMSTRONG', 31), ('ALDRIN · COLLINS', 24)], 510, 260), 3350, 5032.0, 2, 262.90)
    add(make_card(IMG["armstrong_portrait"], 639), 3350, 4527.0, -2, 264.19)
    add(make_card(IMG["armstrong_x15"], 833), 3350, 3827.0, -2, 267.91)
    add(make_card(IMG["aldrin_portrait"], 520), 3350, 3127.0, -2, 269.95)
    add(make_card(IMG["aldrin_suitup"], 488), 3350, 2427.0, -2, 271.50)
    # ---- CH 2 ----
    add(make_card(IMG["collins_portrait"], 572), 3350, 1727.0, -2, 276.29)
    add(make_card(IMG["crew_press"], 850), 3350, 1066.0, -2, 286.90)
    add(make_paper([('ALONE IN', 31), ('COLUMBIA', 27)], 510, 260), 3350, 600.0, 2, 299.99)
    add(make_card(IMG["columbia"], 850), 4300, 433.5, 2, 301.35)
    add(make_card(IMG["prelaunch_crew"], 645), 4300, 1092.0, -2, 307.55)
    add(make_paper([('16 JULY 1969', 27), ('ONE MILLION', 27)], 510, 260), 4300, 1597.0, 2, 310.58)
    # ---- CH 5 ----
    add(make_card(IMG["cape"], 799), 4300, 2102.0, -2, 312.31)
    add(make_card(IMG["saturn_pad_closeup"], 519), 4300, 2802.0, -2, 316.06)
    add(make_card(IMG["saturn_pad39a"], 520), 4300, 3502.0, -2, 317.12)
    add(make_card(IMG["liftoff_tower"], 438), 4300, 4202.0, 2, 329.52)
    add(make_card(IMG["saturn_launch"], 520), 4300, 4902.0, 2, 331.24)
    add(make_card(IMG["saturn_launch2"], 520), 5250, 5525.0, 2, 332.37)
    add(make_card(IMG["liftoff_fisheye"], 437), 5250, 4825.0, 2, 333.89)
    add(make_paper([('THREE DAYS', 31), ('TO THE MOON', 27)], 510, 260), 5250, 4320.0, 2, 338.52)
    add(make_paper([('INTO ORBIT', 31), ('AROUND THE MOON', 24)], 510, 260), 5250, 4010.0, 2, 348.73)
    add(make_card(IMG["earth_lm"], 676), 5250, 3505.0, -2, 348.73)
    add(make_card(IMG["eagle_lm"], 674), 5250, 2805.0, -2, 359.67)
    add(make_paper([('1201 · 1202', 31), ('PROGRAMME ALARMS', 24)], 510, 260), 5250, 2300.0, 2, 373.17)
    # ---- CH 2 ----
    add(make_card(IMG["mcc_trajectory"], 819), 5250, 1795.0, 2, 378.55)
    add(make_card(IMG["kranz"], 850), 5250, 1179.0, 2, 382.88)
    add(make_paper([('BOULDER FIELD', 27), ('FUEL FALLING', 27)], 510, 260), 5250, 758.0, 2, 405.00)
    add(make_card(IMG["mcc_eva"], 850), 6200, 430.0, -2, 414.25)
    add(make_paper([('17:17', 34), ('HOUSTON TIME', 27)], 510, 260), 6200, 890.0, 2, 417.01)
    add(make_card(IMG["moon_craters"], 622), 6200, 1395.0, 2, 425.24)
    add(make_paper([('SEA OF', 31), ('TRANQUILITY', 27)], 510, 260), 6200, 1900.0, 2, 436.97)
    # ---- CH 5 ----
    add(make_card(IMG["mcc_celebrate"], 850), 6200, 2356.5, -2, 444.59)
    add(make_paper([('THE LADDER', 31), ('GHOSTLY FIGURE', 24)], 510, 260), 6200, 2813.0, 2, 457.09)
    add(make_card(IMG["moon_surface"], 650), 6200, 3318.0, 2, 465.94)
    add(make_paper([('ONE SMALL STEP', 27), ('A MAN OR MAN', 24)], 510, 260), 6200, 3823.0, 2, 480.49)
    add(make_card(IMG["bootprint"], 645), 6200, 4328.0, -2, 480.49)
    add(make_paper([('NINETEEN MINUTES', 27), ('LATER', 31)], 510, 260), 6200, 4833.0, 2, 488.71)
    add(make_card(IMG["aldrin_moon"], 601), 6200, 5338.0, 2, 489.29)
    add(make_card(IMG["moon_rocks"], 850), 7150, 5570.0, -2, 504.09)
    add(make_paper([('MAGNIFICENT', 31), ('DESOLATION', 27)], 510, 260), 7150, 5110.0, 2, 505.49)
    add(make_paper([('FORTY SEVEN POUNDS', 24), ('OF MOON ROCK', 27)], 510, 260), 7150, 4800.0, 2, 525.09)
    add(make_card(IMG["plaque"], 813), 7150, 4295.0, 2, 526.76)
    add(make_card(IMG["plaque_closeup"], 690), 7150, 3595.0, 2, 527.27)
    add(make_card(IMG["aldrin_flag"], 628), 7150, 2895.0, 2, 534.70)
    add(make_paper([('A MIRROR', 31), ('STILL THERE', 27)], 510, 260), 7150, 2390.0, 2, 551.46)
    # ---- CH 2 ----
    add(make_card(IMG["rocks_container"], 850), 7150, 1931.5, -2, 555.77)
    add(make_card(IMG["lm_ascent"], 651), 7150, 1278.0, 2, 565.18)
    add(make_paper([('TWENTY ONE HOURS', 27), ('ALONE', 31)], 510, 260), 7150, 773.0, 2, 572.51)
    add(make_paper([('24 JULY 1969', 27), ('SPLASHDOWN', 27)], 510, 260), 7150, 463.0, 2, 582.05)
    add(make_card(IMG["splashdown"], 519), 8100, 475.0, -2, 584.92)
    add(make_card(IMG["hornet_approaches"], 487), 8100, 1175.0, -2, 587.85)
    add(make_card(IMG["quarantine"], 650), 8100, 1875.0, 2, 595.37)
    # ---- CH 5 ----
    add(make_paper([('THREE WEEKS', 31), ('IN QUARANTINE', 27)], 510, 260), 8100, 2380.0, 2, 599.34)
    add(make_card(IMG["parade2"], 850), 8100, 2845.5, 2, 612.83)
    add(make_paper([('842 POUNDS', 31), ('OF MOON ROCK', 27)], 510, 260), 8100, 3311.0, 2, 624.65)
    add(make_card(IMG["capsule"], 650), 8100, 3816.0, -2, 626.22)
    add(make_card(IMG["parade"], 850), 8100, 4489.5, -2, 636.41)
    add(make_paper([('ELEVEN MORE MEN', 27), ('FIVE MORE LANDINGS', 24)], 510, 260), 8100, 4968.0, 2, 637.43)
    add(make_card(IMG["cernan"], 630), 8100, 5473.0, 2, 642.76)
    add(make_paper([('NEVER ABOUT', 31), ('THE MOON', 27)], 510, 260), 9050, 5720.0, 2, 654.16)
    add(make_card(IMG["crew_saturnv"], 526), 9050, 5215.0, -2, 662.26)
    add(make_card(IMG["crew_checks"], 647), 9050, 4515.0, 2, 666.84)
    add(make_paper([('WEAKER THAN', 27), ('A POCKET CALCULATOR', 24)], 510, 260), 9050, 4010.0, 2, 668.35)
    add(make_card(IMG["earth_blue"], 650), 9050, 3505.0, -2, 689.15)
    add(make_paper([('SMALL AND BLUE', 27), ('AND ALONE', 27)], 510, 260), 9050, 3000.0, 2, 689.95)
    add(make_card(IMG["crew_prime"], 850), 9050, 2526.5, 2, 703.86)
    add(make_paper([('ONE SMALL STEP', 27), ('THE NEXT FOOT', 27)], 510, 260), 9050, 2053.0, 2, 709.07)
    # 1 KILLED stamp on a place photo (apollo1_van), never bodies — see STAMPS.
    # (Apollo 11: a single stamp for the Apollo 1 fire.)
    return [
            (make_stamp("KILLED"), (2400, 420.0), -12, 176.16, None),
           ]

SHAKE_TIMES = (176.16,)  # 1 KILLED stamp (Apollo 11)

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
        # (Apollo 11) NO RGB split on stamp slams (positional shake only).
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
