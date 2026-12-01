"""Titanic — board engine (video #15 of 50).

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
(the Titanic flag was knocked over by the ascent blast, per Aldrin).
All other figures are verified in FACT-NOTES.md (228 feet, 46,000 tons,
1,317 passengers, 885 crew, 1,178 seats, 705 saved, 1,517 / 1,490 dead).

Stamps: 3 KILLED stamps on place photos only (titanic_iceberg L01, birma_iceberg L25,
halifax_cemetery L35); no bodies, no gore — ever.
Marks: no red X (the last-tune dispute is flagged on the L23 paper); four red
underlines on the big spoken sums (L3 "228 FEET HIGH"; L4 "46,000 TONS";
L21 "1,178 SEATS"; L35 "1,517 DEAD").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (649.49 s, 19,485 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 639.44, reveal zoom-out at 636.25.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    andrews_portrait="andrews_portrait.jpg",
    astor_portrait="astor_portrait.jpg",
    atlantic_night="atlantic_night.jpg",
    ballard_portrait="ballard_portrait.jpg",
    birma_iceberg="birma_iceberg.jpg",
    bride_cottam="bride_cottam.jpg",
    bride_portrait="bride_portrait.jpg",
    buckley_emigrant="buckley_emigrant.jpg",
    bulkheads_diagram="bulkheads_diagram.png",
    californian_arriving="californian_arriving.jpg",
    californian_ship="californian_ship.jpg",
    carpathia_ship="carpathia_ship.jpg",
    crows_nest="crows_nest.jpg",
    engineers_memorial="engineers_memorial.jpg",
    first_class_lounge="first_class_lounge.jpg",
    fleet_portrait="fleet_portrait.jpg",
    grand_staircase="grand_staircase.jpg",
    guggenheim_portrait="guggenheim_portrait.jpg",
    halifax_cemetery="halifax_cemetery.jpg",
    ice_patrol="ice_patrol.jpg",
    ice_patrol_sea="ice_patrol_sea.jpg",
    iceberg_1912="iceberg_1912.jpg",
    ismay_portrait="ismay_portrait.jpg",
    life_vest="life_vest.jpg",
    lifeboat_6="lifeboat_6.jpg",
    lifeboats_starboard="lifeboats_starboard.jpg",
    lifeboats_survivors="lifeboats_survivors.jpg",
    mackay_bennett="mackay_bennett.jpg",
    marconi_room="marconi_room.jpg",
    mcelroy_smith="mcelroy_smith.jpg",
    phillips_portrait="phillips_portrait.jpg",
    queenstown_cobh="queenstown_cobh.jpg",
    rostron_portrait="rostron_portrait.jpg",
    route_map="route_map.jpg",
    senate_inquiry="senate_inquiry.jpg",
    sinking_diagram="sinking_diagram.png",
    smith_portrait="smith_portrait.jpg",
    straus_couple="straus_couple.jpg",
    surviving_officers="surviving_officers.jpg",
    survivors_carpathia="survivors_carpathia.jpg",
    titanic_band="titanic_band.jpg",
    titanic_cherbourg="titanic_cherbourg.png",
    titanic_coming_out="titanic_coming_out.jpg",
    titanic_crew="titanic_crew.jpg",
    titanic_cropped="titanic_cropped.jpg",
    titanic_departing="titanic_departing.png",
    titanic_dock44="titanic_dock44.jpg",
    titanic_gantry="titanic_gantry.jpg",
    titanic_iceberg="titanic_iceberg.jpg",
    titanic_launch="titanic_launch.jpg",
    titanic_newspaper="titanic_newspaper.jpg",
    titanic_newyork_incident="titanic_newyork_incident.jpg",
    titanic_southampton="titanic_southampton.jpg",
    titanic_southampton_apr10="titanic_southampton_apr10.jpg",
    wreath_laying="wreath_laying.jpg",
    wreck_bow="wreck_bow.jpg",
    wreck_depth="wreck_depth.jpg",
    wreck_rusticles="wreck_rusticles.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "route_map.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "route_map.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 649.49  # 19,485 frames; voice 649.49, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 631.52  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# The maps are photo cards (L11 route map, L33 wreck depth diagram). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# The maps are photo cards (L11 route map, L33 wreck depth diagram), not a pasted map.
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
    # Maps are photo cards (L11 route map, L33 wreck depth diagram), not a pasted map.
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
     (0.00, 500, 665.5, 0.75, -2),
     (5.23, 500.0, 588.0, 0.82, -2.0),
     (10.46, 500, 510.5, 1.18, -2),
     (12.95, 500, 510.5, 1.05, -2),
     (13.45, 500.0, 762.8, 0.68, 2),
     (16.83, 500, 1392.0, 1.18, 3),
     (19.33, 500.0, 1668.6, 0.68, -2),
     (23.83, 500, 1392.0, 1.18, -3),
     (36.02, 500, 2380.7, 1.08, 3),
     (40.25, 500.0, 2506.9, 0.78, 0.5),
     (44.48, 500.0, 2657.8, 0.68, -2),
     (48.98, 500, 2380.7, 1.08, -3),
     (51.47, 500, 3369.4, 1.12, 3),
     (56.22, 500.0, 3497.3, 0.78, 0.5),
     (60.98, 500.0, 3644.6, 0.68, -2),
     (65.48, 500, 3369.4, 1.04, -3),
     (70.23, 500, 3369.4, 1.12, -3),
     (74.98, 500.0, 4017.2, 1.08, 3),
     (76.23, 500.0, 4493.7, 0.72, 0),
     (77.48, 500.0, 4655.8, 0.68, -2),
     (90.33, 500, 5674.2, 1.04, -3),
     (92.83, 500.0, 5008.2, 0.63, 3),
     (97.33, 500, 5674.2, 1.12, 2),
     (99.85, 1450, 5670.6, 1.08, -3),
     (101.02, 1131.1, 5627.8, 0.76, 0),
     (102.19, 1183.7, 5585.0, 0.75, 0),
     (103.36, 1316.8, 5560.4, 0.67, 0),
     (104.53, 1450.0, 5535.7, 0.68, -2),
     (108.18, 1450, 4669.5, 1.13, 3),
     (120.36, 1450, 3992.6, 1.09, -3),
     (123.67, 1301.6, 3494.7, 0.73, -2.5),
     (126.98, 1450.0, 4063.2, 0.63, -2),
     (130.49, 1450, 3017.0, 1.18, 3),
     (137.55, 1450.0, 1840.1, 1.18, -3),
     (138.80, 1133.5, 2223.1, 0.84, 0),
     (140.05, 1450.0, 2416.4, 0.68, 2),
     (141.13, 1450, 1528.0, 1.18, 3),
     (141.63, 1450, 2377, 0.68, -3),
     (149.28, 1450, 898.6, 1.08, -2),
     (155.68, 2400, 461.0, 1.18, 3),
     (156.79, 2400, 1005.4, 1.10, -2),
     (158.47, 2068.3, 717.7, 0.84, 0),
     (160.16, 2400.0, 1163.4, 0.68, -2.5),
     (161.84, 2400.0, 929.4, 0.64, 0),
     (163.53, 2400.0, 1217.0, 0.63, -3),
     (165.03, 2400.0, 965.0, 0.63, 3),
     (169.39, 2400, 1999.6, 1.08, 2),
     (173.83, 2400, 2624.0, 1.10, -2),
     (179.35, 2701.4, 2760.5, 0.78, -2.5),
     (180.73, 2343.4, 2754.8, 0.61, 0),
     (182.11, 2375.3, 2749.0, 0.66, 0),
     (183.49, 2447.7, 2850.5, 0.61, 0),
     (184.86, 2400.0, 2837.2, 0.59, -3),
     (185.36, 2400, 3542.5, 1.18, 2),
     (186.36, 2400.0, 2851.5, 0.59, 3),
     (193.28, 2400, 4215.8, 1.10, -2),
     (195.78, 2450, 4750, 1.00, 2),
     (200.28, 2400, 4215.8, 1.10, 3),
     (215.54, 2400, 5531.6, 1.08, -2),
     (218.04, 2400.0, 4961.4, 0.63, -3),
     (220.50, 3350, 5670.6, 1.08, 2),
     (223.17, 3350, 4986.1, 1.10, -2),
     (227.08, 3656.4, 4479.9, 0.78, 0.0),
     (229.04, 3271.0, 4424.9, 0.62, 0),
     (230.99, 3350.0, 4336.8, 0.63, 2),
     (235.49, 3350, 4986.1, 1.18, 3),
     (244.35, 3350, 4016.6, 1.08, -2),
     (245.40, 3350.0, 3725.0, 1.03, 2),
     (249.34, 3344.6, 2930.0, 0.68, -3),
     (250.84, 3350.0, 3602.0, 0.63, 3),
     (258.66, 3350, 2034.0, 1.10, -2),
     (259.91, 3113.8, 2163.3, 0.78, 0),
     (261.16, 3350.0, 2311.2, 0.63, 2),
     (265.66, 3350, 1783.6, 1.18, 3),
     (284.37, 3350, 1131.5, 1.10, -2),
     (285.62, 3071.1, 1097.4, 0.81, 0),
     (286.87, 3344.5, 959.8, 0.68, 2),
     (288.00, 3183.9, 888.8, 0.62, 0),
     (289.12, 3023.3, 1125.9, 0.78, 0),
     (290.25, 2991.3, 1157.2, 0.87, 0),
     (291.37, 3350, 1188.5, 1.10, 3),
     (293.43, 3366.2, 1148.9, 1.03, 0),
     (295.48, 3382.4, 998.4, 1.02, 3.0),
     (299.59, 3350.0, 441.2, 1.18, 3),
     (300.29, 4300, 477.5, 1.18, -2),
     (302.79, 3730.0, 605.6, 0.73, 2),
     (305.70, 4300, 1085.6, 1.08, 3),
     (310.44, 4604.7, 1211.5, 0.78, 0.5),
     (315.18, 4300.0, 1802.3, 0.68, -2),
     (319.68, 4300, 1085.6, 1.08, -3),
     (324.30, 4300, 2405.6, 1.08, 3),
     (326.80, 4300.0, 1808.3, 0.68, -2),
     (331.30, 4300, 2405.6, 1.08, -3),
     (334.63, 4300, 2990.0, 1.18, 3),
     (337.35, 4300, 3960.4, 1.11, -2),
     (340.37, 4300.0, 3080.3, 0.68, 2),
     (341.87, 4550, 3710, 0.85, -3),
     (348.81, 4325, 3500, 1.22, -2.5),
     (355.75, 4450, 3700, 0.90, -2),
     (356.62, 4300.0, 5220.6, 1.18, 3),
     (359.12, 4300, 4325, 0.65, -2),
     (363.62, 4300, 4873.4, 1.18, -3),
     (370.15, 4300, 5647.6, 1.08, 3),
     (381.55, 4870.0, 5752.8, 0.68, -2),
     (386.05, 4300, 5647.6, 1.08, -3),
     (388.17, 5050, 5550, 0.73, 3),
     (390.30, 5050, 5600, 0.77, 0),
     (391.36, 5120.9, 5233.7, 0.65, 0),
     (392.42, 5250.0, 5156.7, 0.68, 2),
     (394.63, 5250, 4362.6, 1.08, -2),
     (403.92, 5250, 3375.0, 1.05, 2),
     (404.92, 5250.0, 2780.1, 1.18, 3),
     (407.42, 5250.0, 3378.6, 0.68, -2),
     (412.42, 5250.0, 2779.9, 1.18, -3),
     (415.90, 5350, 2200, 1.02, 3),
     (419.99, 5350, 2248, 1.08, 2.5),
     (424.08, 5300, 2225, 1.05, 2),
     (425.58, 5250.0, 2285.0, 0.63, -3),
     (426.87, 5250, 1271.5, 1.18, -2),
     (438.19, 6200, 620.6, 1.08, 3),
     (439.54, 6200, 1320.6, 1.08, -2),
     (440.69, 5630.0, 741.4, 0.73, 2),
     (444.62, 6200, 1986.6, 1.16, 3),
     (449.90, 6200.0, 3015.5, 1.09, -2),
     (452.07, 6200.0, 2185.8, 0.63, -3),
     (464.73, 6200, 3486.5, 1.18, 3),
     (467.23, 6200.0, 4190.5, 0.68, -2),
     (469.48, 5899.4, 3518.6, 0.78, 0),
     (470.61, 5818.0, 3440.7, 0.90, 0),
     (471.73, 6200, 3486.5, 1.10, -3),
     (478.72, 6200.0, 3600.7, 1.02, -0.5),
     (482.22, 6200.0, 3641.3, 1.03, 0),
     (483.97, 6260.0, 3639.0, 1.04, 0),
     (485.71, 6200.0, 3841.3, 1.18, 2),
     (487.69, 6200, 3486.5, 1.18, 3),
     (489.66, 6200.0, 4055.1, 1.18, 3),
     (490.91, 6092.3, 4520.6, 0.78, 0),
     (492.16, 6200.0, 4361.6, 0.68, -2),
     (505.26, 6200, 5491.0, 1.10, -3),
     (506.51, 5921.1, 5422.8, 0.81, 0),
     (507.76, 6200.0, 5354.5, 0.68, 3),
     (510.05, 7150, 5686.4, 1.18, 2),
     (517.22, 7150, 5067.8, 1.18, -3),
     (518.24, 6822.4, 5660.1, 0.84, 0),
     (519.26, 7150.0, 5048.3, 0.59, -2),
     (530.34, 7150, 3787.6, 1.08, 2),
     (532.10, 7150, 3090.9, 1.10, -3),
     (532.84, 7150.0, 4048.7, 0.63, 3),
     (545.02, 7150.0, 1425.4, 1.08, 2),
     (547.52, 7134.5, 2746.8, 0.68, -3),
     (552.02, 7150, 2089.6, 1.08, -2),
     (566.32, 7150, 1150.0, 1.05, -3),
     (567.32, 7150, 1075, 1.02, 2),
     (569.82, 7150, 1125, 1.08, 3),
     (571.10, 8100, 590.9, 1.15, -3),
     (571.60, 7150, 1075, 1.02, -2),
     (574.60, 7150, 1125, 1.08, 2),
     (588.51, 8100, 1583.1, 1.09, -3),
     (590.76, 8100, 2216.4, 1.18, -2),
     (591.26, 8100.0, 1541.3, 0.63, 3),
     (593.98, 8050, 2900, 0.70, 2),
     (598.48, 8100, 2216.4, 1.18, 3),
     (608.20, 8150, 3125, 1.02, -2),
     (610.93, 8150, 3175, 1.08, 0),
     (613.66, 8150, 3225, 1.02, 2),
     (619.08, 8100, 4137.6, 1.09, 3),
     (621.58, 8091.7, 5039.9, 0.63, -2),
     (626.08, 8100, 4137.6, 1.08, -3),
     (631.52, 8100, 5419.5, 1.05, 2),
     (636.25, 5400, 3000, 0.18, 0),
     (637.85, 5550, 3000, 0.16, 0),
     (639.44, 5400, 3000, 0.18, 0),
     (649.49, 5400, 3000, 0.18, 0),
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
        ((500, 646.0), '14 APRIL 1912', 10.46, (190, -170)),
        ((500, 1568.0), 'BUILT TO BE UNSINKABLE', 16.83, (190, -170)),
        ((500, 2574.0), 'HARLAND AND WOLFF · 1909', 36.02, (190, -170)),
        ((500, 3556.0), 'LAUNCHED · 31 MAY 1911', 51.47, (190, -170)),
        ((800, 4576.0), 'PRACTICALLY UNSINKABLE', 74.98, (-350, -35)),
        ((850, 5512.0), 'THE ONLY MOVING PICTURE', 90.33, (-350, -170)),
        ((1450, 5865.0), 'CAPTAIN EDWARD SMITH', 99.85, (-350, 250)),
        ((1750, 3887.0), 'BRUCE ISMAY · WHITE STAR', 120.36, (-350, -170)),
        ((1450, 2397.0), 'SOUTHAMPTON · 10 APRIL 1912', 137.55, (-350, -170)),
        ((2400, 547.0), 'CHERBOURG · QUEENSTOWN', 155.68, (-318.0, 18)),
        ((2400, 2794.0), '22 KNOTS · FULL SPEED', 173.83, (190, -170)),
        ((2400, 4406.0), 'SEVEN WARNINGS', 193.28, (190, -170)),
        ((2400, 5776.0), 'THE MESABA', 215.54, (-350, 40)),
        ((3350, 5165.0), 'THE CALIFORNIAN', 223.17, (190, 250)),
        ((3900, 3661.0), 'NO BINOCULARS', 244.35, (-350, 40)),
        ((3350, 2011.0), 'A CALM SEA', 258.66, (190, -170)),
        ((3350, 1287.0), 'ICEBERG RIGHT AHEAD', 284.37, (-350, 250)),
        ((4300, 580.0), 'SIX COMPARTMENTS', 300.29, (-235.0, 18)),
        ((4300, 1280.0), 'THOMAS ANDREWS', 305.70, (190, -170)),
        ((4300, 2650.0), 'C Q D · THEN S O S', 324.30, (40, 40)),
        ((4300, 3120.0), '1,178 SEATS FOR 2,200', 334.63, (190, -170)),
        ((4300, 5152.0), 'WOMEN AND CHILDREN FIRST', 356.62, (40, -35)),
        ((4300, 5842.0), 'THE BAND PLAYED ON', 370.15, (190, 250)),
        ((5250, 5455.0), 'SHE BROKE IN TWO', 388.17, (190, -170)),
        ((5250, 2997.0), '28 DEGREES', 404.92, (190, -170)),
        ((5250, 2993.0), 'CARPATHIA · 705 SAVED', 412.42, (40, 40)),
        ((6200, 815.0), 'ISMAY LIVED', 438.19, (190, -170)),
        ((6200, 2168.0), 'THE INQUIRIES', 444.62, (190, -170)),
        ((6200, 3588.0), 'WHITE ROCKETS', 464.73, (190, -170)),
        ((6200, 4682.0), 'THE LAW CHANGED', 489.66, (190, -170)),
        ((6200, 5580.0), '73 YEARS LOST', 505.26, (190, -170)),
        ((7150, 5865.0), '1 SEPTEMBER 1985', 510.05, (190, 250)),
        ((7400, 3732.0), 'TWO PIECES', 530.34, (190, -170)),
        ((7450, 1984.0), 'THE WRECK GAVE BACK', 545.02, (-350, -170)),
        ((7150, 1274.0), '1,517 DEAD', 567.32, (190, 250)),
        ((8100, 1775.0), 'NOT BY ICE ALONE', 588.51, (190, -170)),
        ((8100, 2345.0), 'EVERY LINK A CHOICE', 590.76, (40, -35)),
        ((8100, 3322.0), 'THE SEA DOES NOT CARE', 608.20, (190, -170)),
        ((8100, 4332.0), 'RICH AND POOR TOGETHER', 619.08, (190, -170)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 390.5), (500, 3230.0), 10.46, 1.0, 'spoke'), ((500, 1272.0), (500, 3230.0), 16.83, 1.0, 'spoke'), ((500, 2236.0), (500, 3230.0), 36.02, 1.0, 'spoke'), ((500, 3230.0), (500, 4536.0), 74.98, 1.0, 'spoke'), ((500, 3230.0), (500, 5534.0), 90.33, 1.0, 'spoke'), ((500, 3230.0), (1450, 5525.0), 99.85, 1.0, 'spoke'), ((500, 3230.0), (1450, 4531.0), 108.18, 1.0, 'spoke'), ((500, 3230.0), (1450, 3847.0), 120.36, 1.0, 'spoke'), ((500, 3230.0), (1450, 2897.0), 130.49, 1.0, 'spoke'), ((500, 3230.0), (1450, 2315.0), 137.55, 1.0, 'spoke'), ((500, 3230.0), (1450, 1408.0), 141.13, 1.0, 'spoke'), ((500, 3230.0), (1450, 753.0), 149.28, 1.0, 'spoke'), ((500, 3230.0), (2400, 341.0), 155.68, 1.0, 'spoke'), ((500, 3230.0), (2400, 875.5), 156.79, 1.0, 'spoke'), ((500, 3230.0), (2400, 1854.0), 169.39, 1.0, 'spoke'), ((2400, 2504.0), (3350, 3871.0), 173.83, 1.0, 'spoke'), ((2400, 3422.5), (3350, 3871.0), 185.36, 1.0, 'spoke'), ((2400, 4073.5), (3350, 3871.0), 193.28, 1.0, 'spoke'), ((2400, 5386.0), (3350, 3871.0), 215.54, 1.0, 'spoke'), ((3350, 5525.0), (3350, 3871.0), 220.5, 1.0, 'spoke'), ((3350, 4853.0), (3350, 3871.0), 223.17, 1.0, 'spoke'), ((3350, 3871.0), (3350, 3181.0), 245.4, 1.0, 'spoke'), ((3350, 3871.0), (3350, 1914.0), 258.66, 1.0, 'spoke'), ((3350, 3871.0), (3350, 1011.5), 284.37, 1.0, 'spoke'), ((3350, 3871.0), (4300, 357.5), 300.29, 1.0, 'spoke'), ((3350, 3871.0), (4300, 940.0), 305.7, 1.0, 'spoke'), ((3350, 3871.0), (4300, 2260.0), 324.3, 1.0, 'spoke'), ((4300, 2870.0), (4300, 3469.5), 337.35, 1.0, 'spoke'), ((4300, 2870.0), (4300, 4745.5), 356.62, 1.0, 'spoke'), ((4300, 2870.0), (4300, 5502.0), 370.15, 1.0, 'spoke'), ((4300, 2870.0), (5250, 5221.0), 388.17, 1.0, 'spoke'), ((4300, 2870.0), (5250, 4217.0), 394.63, 1.0, 'spoke'), ((4300, 2870.0), (5250, 3255.0), 404.92, 1.0, 'spoke'), ((4300, 2870.0), (5250, 2746.0), 412.42, 1.0, 'spoke'), ((4300, 2870.0), (5250, 2089.0), 415.9, 1.0, 'spoke'), ((4300, 2870.0), (5250, 1151.5), 426.87, 1.0, 'spoke'), ((4300, 2870.0), (6200, 475.0), 438.19, 1.0, 'spoke'), ((4300, 2870.0), (6200, 1175.0), 439.54, 1.0, 'spoke'), ((4300, 2870.0), (6200, 1851.5), 444.62, 1.0, 'spoke'), ((4300, 2870.0), (6200, 2501.5), 449.9, 1.0, 'spoke'), ((4300, 2870.0), (6200, 3366.5), 464.73, 1.0, 'spoke'), ((4300, 2870.0), (6200, 4530.0), 489.66, 1.0, 'spoke'), ((6200, 5371.0), (7150, 4934.5), 505.26, 1.0, 'spoke'), ((7150, 5566.0), (7150, 4934.5), 510.05, 1.0, 'spoke'), ((7150, 4934.5), (7150, 3642.0), 530.34, 1.0, 'spoke'), ((7150, 4934.5), (7150, 2948.0), 532.1, 1.0, 'spoke'), ((7150, 4934.5), (7150, 1944.0), 545.02, 1.0, 'spoke'), ((7150, 4934.5), (7150, 977.0), 567.32, 1.0, 'spoke'), ((7150, 4934.5), (8100, 454.5), 571.1, 1.0, 'spoke'), ((7150, 4934.5), (8100, 1439.5), 588.51, 1.0, 'spoke'), ((7150, 4934.5), (8100, 2095.0), 590.76, 1.0, 'spoke'), ((7150, 4934.5), (8100, 3023.5), 608.2, 1.0, 'spoke'), ((7150, 4934.5), (8100, 3992.0), 619.08, 1.0, 'spoke'), ((7150, 4934.5), (8100, 5299.5), 631.52, 1.0, 'spoke'), ((500, 3230.0), (3350, 3871.0), 243.35, 1.0, 'rail'), ((3350, 3871.0), (4300, 2870.0), 333.63, 1.0, 'rail'), ((4300, 2870.0), (7150, 4934.5), 516.22, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 390.5), 283, 160, 10.46, 0.8), ((1450, 5525.0), 161, 217, 99.85, 0.8), ((1450, 3847.0), 174, 217, 120.36, 0.8), ((1450, 2897.0), 283, 177, 130.49, 0.8), ((2400, 1854.0), 148, 217, 169.39, 0.8), ((2400, 5386.0), 167, 217, 215.54, 0.8), ((3350, 3181.0), 283, 210, 245.4, 0.8), ((3350, 1914.0), 283, 188, 258.66, 0.8), ((4300, 940.0), 174, 217, 305.7, 0.8), ((4300, 2260.0), 156, 217, 324.3, 0.8), ((4300, 2870.0), 283, 157, 334.63, 0.8), ((5250, 3255.0), 283, 185, 404.92, 0.8), ((5250, 2089.0), 159, 217, 415.9, 0.8), ((6200, 475.0), 165, 217, 438.19, 0.8), ((6200, 1175.0), 163, 217, 439.54, 0.8), ((7150, 5566.0), 283, 189, 510.05, 0.8), ((7150, 4934.5), 283, 198, 517.22, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((281.0, 2680.9), (491.4, 2680.9), 44.98, 0.5), ((281.0, 3662.9), (459.1, 3662.9), 61.48, 0.5), ((4081.0, 3905.9), (4259.1, 3905.9), 340.87, 0.5), ((6931.0, 1380.9), (7092.9, 1380.9), 559.78, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE BUILDING", "THE BUILDING · 1909–1912"),
                 (173.75, 176.75, "THE VOYAGE", "THE VOYAGE · 10 APRIL 1912"),
                 (333.74, 336.74, "THE NIGHT", "THE NIGHT · 14 APRIL 1912"),
                 (494.41, 497.41, "THE AFTERMATH", "THE AFTERMATH · 1912–1985")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('1912', 1.63, 3.2, 'TR'), ('1909', 36.97, 3.2, 'TR'), ('1911', 53.01, 3.2, 'TR'), ('1912', 85.73, 3.2, 'TR'), ('1912', 136.09, 3.2, 'TR'), ('1894', 345.47, 3.2, 'TR'), ('1985', 507.7, 3.2, 'TR')]
TITLE_T = 639.44

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 639.44.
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
            # (Titanic) per-card position (gate h): 'TC' top-centre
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
        # TITLE DIM (Titanic fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Titanic fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Titanic fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THE SHIP THEY SAID", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "COULD NOT", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "SINK", font(SERIF, 96), RED+(al,))
        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-647.47)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE CRISIS: board (photos + papers only, 10800x6000) ----
    add(make_card(IMG["titanic_iceberg"], 850), 500, 390.5, -2, 10.46)
    add(make_paper([('MORE THAN', 31), ('1,500 PEOPLE', 27)], 510, 260), 500, 811.0, 2, 13.95)
    add(make_card(IMG["titanic_departing"], 850), 500, 1272.0, 2, 16.83)
    add(make_paper([('BUILT TO BE', 27), ('UNSINKABLE', 31)], 510, 260), 500, 1733.0, 2, 18.07)
    # ---- CH 3 ----
    add(make_card(IMG["titanic_gantry"], 850), 500, 2236.0, -2, 36.02)
    add(make_paper([('228 FEET HIGH', 27), ('15,000 MEN', 27)], 510, 260), 500, 2739.0, 2, 44.98)
    add(make_card(IMG["titanic_launch"], 850), 500, 3230.0, 2, 51.47)
    add(make_paper([('46,000 TONS', 27), ('FOUR FUNNELS', 27)], 510, 260), 500, 3721.0, 2, 61.48)
    add(make_paper([('PRACTICALLY', 27), ('UNSINKABLE', 31)], 510, 260), 500, 4031.0, 2, 74.98)
    add(make_card(IMG["titanic_newspaper"], 499), 500, 4536.0, -2, 74.98)
    add(make_paper([('THE ONLY', 27), ('MOVING PICTURE', 24)], 510, 260), 500, 5041.0, 2, 82.54)
    add(make_card(IMG["titanic_dock44"], 850), 500, 5534.0, 2, 90.33)
    add(make_card(IMG["smith_portrait"], 484), 1450, 5525.0, -2, 99.85)
    add(make_paper([('62 YEARS OLD', 27), ('40 YEARS AT SEA', 24)], 510, 260), 1450, 5020.0, 2, 105.03)
    add(make_card(IMG["mcelroy_smith"], 850), 1450, 4531.0, -2, 108.18)
    add(make_card(IMG["ismay_portrait"], 521), 1450, 3847.0, 2, 120.36)
    add(make_paper([('SIZE AND', 27), ('LUXURY', 31)], 510, 260), 1450, 3342.0, 2, 127.48)
    add(make_card(IMG["grand_staircase"], 850), 1450, 2897.0, 2, 130.49)
    add(make_card(IMG["titanic_southampton_apr10"], 850), 1450, 2315.0, -2, 137.55)
    # ---- CH 1 ----
    add(make_paper([('2,200 PEOPLE', 27), ('ABOARD', 31)], 510, 260), 1450, 1868.0, 2, 139.11)
    add(make_card(IMG["titanic_crew"], 850), 1450, 1408.0, -2, 141.13)
    add(make_card(IMG["titanic_newyork_incident"], 821), 1450, 753.0, -2, 149.28)
    add(make_card(IMG["titanic_cherbourg"], 850), 2400, 341.0, 2, 155.68)
    add(make_card(IMG["queenstown_cobh"], 850), 2400, 875.5, 2, 156.79)
    add(make_paper([('1,317 PASSENGERS', 24), ('885 CREW', 27)], 510, 260), 2400, 1349.0, 2, 164.03)
    add(make_card(IMG["astor_portrait"], 443), 2400, 1854.0, 2, 169.39)
    # ---- CH 4 ----
    add(make_card(IMG["titanic_coming_out"], 850), 2400, 2504.0, -2, 173.83)
    add(make_paper([('SOUTHAMPTON', 24), ('TO NEW YORK', 27)], 510, 260), 2400, 2959.0, 2, 185.36)
    add(make_card(IMG["route_map"], 850), 2400, 3422.5, -2, 185.36)
    add(make_card(IMG["marconi_room"], 850), 2400, 4073.5, 2, 193.28)
    add(make_paper([('SEVEN WARNINGS', 27), ('ONE DAY', 31)], 510, 260), 2400, 4571.0, 2, 195.81)
    add(make_paper([('THE MESABA', 27), ('WARNING', 31)], 510, 260), 2400, 4881.0, 2, 208.88)
    add(make_card(IMG["phillips_portrait"], 502), 2400, 5386.0, -2, 215.54)
    add(make_card(IMG["bride_cottam"], 477), 3350, 5525.0, -2, 220.50)
    add(make_card(IMG["californian_ship"], 850), 3350, 4853.0, 2, 223.17)
    add(make_paper([('SHUT UP', 31), ('I AM BUSY', 27)], 510, 260), 3350, 4376.0, 2, 231.49)
    add(make_card(IMG["crows_nest"], 672), 3350, 3871.0, -2, 244.35)
    add(make_card(IMG["fleet_portrait"], 850), 3350, 3181.0, -2, 245.40)
    add(make_paper([('NO BINOCULARS', 27), ('MOONLESS SKY', 27)], 510, 260), 3350, 2686.0, 2, 249.84)
    add(make_paper([('A CALM SEA', 27), ('WORST FOR ICE', 27)], 510, 260), 3350, 2376.0, 2, 256.81)
    # ---- CH 2 ----
    add(make_card(IMG["iceberg_1912"], 850), 3350, 1914.0, 2, 258.66)
    add(make_paper([('ICEBERG', 31), ('RIGHT AHEAD', 27)], 510, 260), 3350, 1452.0, 2, 272.60)
    add(make_card(IMG["titanic_cropped"], 850), 3350, 1011.5, -2, 284.37)
    add(make_paper([('SIX COMPARTMENTS', 24), ('300 FEET', 27)], 510, 260), 3350, 571.0, 2, 299.39)
    add(make_card(IMG["bulkheads_diagram"], 850), 4300, 357.5, 2, 300.29)
    add(make_card(IMG["andrews_portrait"], 521), 4300, 940.0, -2, 305.70)
    add(make_paper([('AN HOUR', 27), ('PERHAPS AN HOUR', 24), ('AND A HALF', 27)], 510, 260), 4300, 1445.0, 2, 315.68)
    add(make_paper([('C Q D', 31), ('THEN S O S', 27)], 510, 260), 4300, 1755.0, 2, 322.59)
    # ---- CH 5 ----
    add(make_card(IMG["bride_portrait"], 468), 4300, 2260.0, 2, 324.30)
    add(make_card(IMG["lifeboat_6"], 850), 4300, 2870.0, -2, 334.63)
    add(make_card(IMG["lifeboats_starboard"], 850), 4300, 3469.5, -2, 337.35)
    add(make_paper([('1,178 SEATS', 27), ('FOR 2,200', 27)], 510, 260), 4300, 3964.0, 2, 340.87)
    add(make_paper([('WOMEN AND', 27), ('CHILDREN FIRST', 24)], 510, 260), 4300, 4274.0, 2, 355.55)
    add(make_card(IMG["lifeboats_survivors"], 850), 4300, 4745.5, 2, 356.62)
    add(make_card(IMG["titanic_band"], 440), 4300, 5502.0, -2, 370.15)
    add(make_paper([('NEARER MY GOD', 24), ('OR AUTUMN?', 27)], 510, 260), 5250, 5720.0, 2, 382.05)
    add(make_card(IMG["engineers_memorial"], 850), 5250, 5221.0, 2, 388.17)
    add(make_paper([('2:20 IN THE', 24), ('MORNING', 31)], 510, 260), 5250, 4722.0, 2, 392.92)
    add(make_card(IMG["sinking_diagram"], 406), 5250, 4217.0, 2, 394.63)
    add(make_paper([('28 DEGREES', 31), ('BELOW FREEZING', 24)], 510, 260), 5250, 3712.0, 2, 399.97)
    add(make_card(IMG["birma_iceberg"], 850), 5250, 3255.0, -2, 404.92)
    add(make_card(IMG["carpathia_ship"], 850), 5250, 2746.0, 2, 412.42)
    add(make_card(IMG["rostron_portrait"], 476), 5250, 2089.0, 2, 415.90)
    # ---- CH 2 ----
    add(make_paper([('705 PEOPLE', 27), ('SAVED', 31)], 510, 260), 5250, 1584.0, 2, 424.58)
    add(make_card(IMG["survivors_carpathia"], 850), 5250, 1151.5, 2, 426.87)
    add(make_paper([('ISMAY LIVED', 27), ('ASTOR DIED', 27)], 510, 260), 5250, 719.0, 2, 432.09)
    add(make_card(IMG["guggenheim_portrait"], 495), 6200, 475.0, -2, 438.19)
    add(make_card(IMG["straus_couple"], 490), 6200, 1175.0, -2, 439.54)
    add(make_card(IMG["senate_inquiry"], 850), 6200, 1851.5, 2, 444.62)
    # ---- CH 5 ----
    add(make_card(IMG["surviving_officers"], 850), 6200, 2501.5, 2, 449.90)
    add(make_paper([('WHY SO FAST', 27), ('WHY SO FEW BOATS', 24)], 510, 260), 6200, 2980.0, 2, 451.07)
    add(make_card(IMG["californian_arriving"], 850), 6200, 3366.5, -2, 464.73)
    add(make_paper([('WHITE ROCKETS', 27), ('NO ANSWER', 27)], 510, 260), 6200, 3753.0, 2, 467.46)
    add(make_paper([('A SEAT FOR', 27), ('EVERY SOUL', 27)], 510, 260), 6200, 4063.0, 2, 485.51)
    add(make_card(IMG["ice_patrol"], 850), 6200, 4530.0, 2, 489.66)
    add(make_paper([('73 YEARS', 31), ('LOST', 31)], 510, 260), 6200, 4997.0, 2, 494.54)
    add(make_card(IMG["wreath_laying"], 850), 6200, 5371.0, -2, 505.26)
    add(make_card(IMG["ballard_portrait"], 850), 7150, 5566.0, 2, 510.05)
    add(make_card(IMG["wreck_bow"], 850), 7150, 4934.5, 2, 517.22)
    add(make_paper([('12,500 FEET', 27), ('DOWN', 31)], 510, 260), 7150, 4457.0, 2, 518.26)
    add(make_paper([('TWO PIECES', 27), ('1/3 MILE APART', 24)], 510, 260), 7150, 4147.0, 2, 524.82)
    add(make_card(IMG["wreck_depth"], 460), 7150, 3642.0, -2, 530.34)
    add(make_card(IMG["wreck_rusticles"], 850), 7150, 2948.0, -2, 532.10)
    add(make_paper([('A POCKET WATCH', 24), ('STOPPED', 31)], 510, 260), 7150, 2449.0, 2, 545.02)
    # ---- CH 2 ----
    add(make_card(IMG["life_vest"], 488), 7150, 1944.0, 2, 545.02)
    add(make_paper([('1,517 DEAD', 27), ('1,490 DEAD', 27)], 510, 260), 7150, 1439.0, 2, 559.78)
    add(make_card(IMG["halifax_cemetery"], 850), 7150, 977.0, -2, 567.32)
    add(make_card(IMG["mackay_bennett"], 850), 8100, 454.5, -2, 571.10)
    add(make_paper([('NOT BY ICE', 27), ('ALONE', 31)], 510, 260), 8100, 939.0, 2, 581.17)
    add(make_card(IMG["first_class_lounge"], 850), 8100, 1439.5, 2, 588.51)
    # ---- CH 5 ----
    add(make_card(IMG["ice_patrol_sea"], 850), 8100, 2095.0, -2, 590.76)
    add(make_paper([('EVERY LINK', 27), ('A HUMAN CHOICE', 24)], 510, 260), 8100, 2560.0, 2, 594.48)
    add(make_card(IMG["atlantic_night"], 850), 8100, 3023.5, 2, 608.20)
    add(make_paper([('TWO HOURS', 27), ('FORTY MINUTES', 24)], 510, 260), 8100, 3487.0, 2, 614.16)
    add(make_card(IMG["buckley_emigrant"], 499), 8100, 3992.0, -2, 619.08)
    add(make_paper([('RICH AND POOR', 27), ('TOGETHER', 31)], 510, 260), 8100, 4497.0, 2, 619.89)
    add(make_paper([('THE PICTURE', 27), ('THAT STAYS', 27)], 510, 260), 8100, 4807.0, 2, 627.64)
    add(make_card(IMG["titanic_southampton"], 850), 8100, 5299.5, 2, 631.52)
    # 3 KILLED stamps on place photos (titanic_iceberg, birma_iceberg, halifax_cemetery), never bodies — see STAMPS.
    # (Titanic: three stamps for the dead — hook, the cries, the lists.)
    return [
            (make_stamp("KILLED"), (500, 390.5), -12, 13.95, None),
            (make_stamp("KILLED"), (5250, 3255.0), -12, 404.92, None),
            (make_stamp("KILLED"), (7150, 977.0), -12, 567.32, None),
           ]

SHAKE_TIMES = (13.95, 404.92, 567.32)  # 3 KILLED stamps (Titanic)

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
        # (Titanic) NO RGB split on stamp slams (positional shake only).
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
