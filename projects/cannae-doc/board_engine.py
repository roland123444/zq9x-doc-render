"""Cannae — board engine (video #11 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.
Maps (Cannae battle, Hannibal route, Trebia, Trasimene, Ofanto) are photo
cards, framed like any photo; the crescent + closing-circle diagrams are
drawn for this film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly.

Stamps: four KILLED stamps, all on place photos — ofanto at 342.48 (L20),
battlefield at 439.64 (L26) and 473.99 (L28), memorial at 455.47 (L27);
stamp 4 reuses stamp 2's position with an identical stamp (invisible stack). Marks: no red
X (no disputed claim needs one); four red underlines on the big spoken
sums (L16 "50,000 MEN"; L28 "70,000" POLYBIUS and "48,000" LIVY;
L30 "EIGHTY SENATORS").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (715.12 s, 21,453 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 710.12, reveal zoom-out at 701.55.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    alps_crossing="alps_crossing.jpg",
    alps_pass="alps_pass.jpg",
    aquilifer="aquilifer.jpg",
    aurelian_walls="aurelian_walls.jpg",
    byrsa="byrsa.jpg",
    byrsa_harbour="byrsa_harbour.jpg",
    cannae_battlefield="cannae_battlefield.jpg",
    cannae_diagram="cannae_diagram.png",
    cannae_memorial="cannae_memorial.jpg",
    canosa_street="canosa_street.jpg",
    capua_amphitheatre="capua_amphitheatre.jpg",
    cartagena_theatre="cartagena_theatre.jpg",
    carthage_coin="carthage_coin.jpg",
    cavalry_carnuntum="cavalry_carnuntum.jpg",
    cavalry_carnuntum2="cavalry_carnuntum2.jpg",
    cavalry_carnuntum3="cavalry_carnuntum3.jpg",
    cavalry_carnuntum4="cavalry_carnuntum4.jpg",
    circle_diagram="circle_diagram.jpg",
    crescent_diagram="crescent_diagram.jpg",
    curia_inside="curia_inside.jpg",
    curia_julia="curia_julia.jpg",
    denarius="denarius.jpg",
    forum="forum.jpg",
    gladius="gladius.jpg",
    hannibal_bust="hannibal_bust.jpg",
    hannibal_rings="hannibal_rings.jpg",
    hannibal_route="hannibal_route.png",
    legion_attack="legion_attack.jpg",
    legion_attack10="legion_attack10.jpg",
    legion_attack2="legion_attack2.jpg",
    legion_holiday="legion_holiday.jpg",
    ofanto="ofanto.jpg",
    ofanto2="ofanto2.jpg",
    ofanto_north="ofanto_north.jpg",
    puglia_olives="puglia_olives.jpg",
    rhone_elephants="rhone_elephants.jpg",
    roman_camp="roman_camp.jpg",
    scipio_bust="scipio_bust.jpg",
    scipio_statue="scipio_statue.jpg",
    scutum="scutum.jpg",
    soldier_relief="soldier_relief.jpg",
    tabularium="tabularium.jpg",
    traiana="traiana.jpg",
    traj_battle="traj_battle.jpg",
    trasimene_field="trasimene_field.jpg",
    trasimene_map="trasimene_map.png",
    trebia_map="trebia_map.png",
    trebia_river="trebia_river.jpg",
    venosa_park="venosa_park.jpg",
    warrior_print="warrior_print.jpg",
    zama_engraving="zama_engraving.jpg",
    zama_site="zama_site.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "cannae_battlefield.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "cannae_battlefield.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 715.12  # 21,453 frames; voice 715.12, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 683.72  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# No map in this film (Cannae: no map card). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# No pasted map in this film (Cannae: the maps are photo cards).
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
    # No pasted map in this film (Cannae: the maps are photo cards) — bare board.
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
     (0.00, 500, 793.5, 0.75, -2),
     (3.46, 500.0, 888.5, 0.82, -2.0),
     (6.91, 500, 1048.7, 0.98, -2),
     (9.41, 500.0, 319.4, 0.63, 2),
     (13.91, 500, 1048.7, 1.05, 3),
     (21.00, 500, 1786.4, 0.88, -2),
     (23.50, 500.0, 2031.0, 0.63, 2),
     (28.00, 500, 1786.4, 0.95, 3),
     (36.08, 500, 1588.0, 0.95, 2),
     (37.71, 500, 2912.4, 0.95, -2),
     (46.92, 500, 3606.7, 1.05, 2),
     (51.61, 500, 4263.7, 1.05, -3),
     (56.81, 500, 5001.4, 0.88, 3),
     (59.31, 500.0, 5246.0, 0.63, 2),
     (59.41, 1543.9, 5689.4, 0.95, -2),
     (60.81, 500.0, 5189.5, 0.63, -3),
     (63.81, 500, 4674.2, 0.95, 3),
     (78.27, 1450.0, 4925.7, 1.03, -2),
     (83.20, 1450, 4214.7, 1.05, 2),
     (87.87, 1450.0, 3484.1, 1.03, -3),
     (91.76, 1450.0, 2768.9, 1.03, 3),
     (101.46, 1149.7, 1665.4, 0.88, -2),
     (102.71, 1299.8, 1648.5, 0.70, 0),
     (103.96, 1450.0, 1531.3, 0.55, 2),
     (106.55, 1450.0, 1028.4, 0.55, 0),
     (109.14, 1450.0, 1723.5, 0.68, -3),
     (112.14, 1142.3, 1665.4, 0.88, 3),
     (121.27, 2225.9, 739.4, 0.95, -2),
     (123.77, 2400.0, 666.8, 0.68, 2),
     (127.45, 2281.2, 561.3, 0.63, -0.5),
     (131.14, 2162.5, 595.8, 0.68, -3),
     (134.23, 2499.9, 2249.4, 0.95, 3),
     (134.43, 2400.0, 1856.9, 1.05, -3),
     (136.73, 2400.0, 2461.8, 0.68, -2),
     (141.03, 2950.0, 2314.6, 0.68, 2),
     (142.53, 2155.2, 2282.0, 0.79, 0),
     (144.03, 2400.0, 2579.0, 1.03, -3),
     (151.18, 2400, 3158.8, 1.05, 3),
     (153.85, 2400.0, 3678.4, 0.63, -2),
     (155.66, 2400.0, 3706.1, 1.05, 0),
     (157.48, 2400.0, 3692.9, 0.59, 0.0),
     (159.30, 2400.0, 3673.7, 1.05, 0),
     (161.11, 2400.0, 4312.3, 0.63, 2),
     (164.11, 2400, 3308.7, 1.05, -3),
     (167.50, 2400, 3308.7, 1.10, -3),
     (171.65, 2479.1, 4806.4, 0.95, 3),
     (174.05, 2484.9, 5556.4, 0.95, -2),
     (191.45, 3433.3, 5309.4, 0.95, 2),
     (192.70, 3382.2, 5433.2, 0.73, 0),
     (193.95, 3350.0, 5557.0, 0.63, -3),
     (196.20, 3386.3, 5433.2, 0.68, 0),
     (197.32, 3336.1, 5371.3, 0.76, 0),
     (198.45, 3431.0, 5309.4, 0.95, -2),
     (204.98, 3074.1, 4509.7, 0.95, 2),
     (208.72, 3350.0, 3824.9, 1.03, -3),
     (210.12, 3107.8, 3470.9, 0.71, 0),
     (211.51, 3252.9, 3541.6, 0.73, 3),
     (213.01, 3350.0, 3542.1, 0.68, -2),
     (231.52, 3059.3, 2299.1, 0.88, 2),
     (232.77, 3204.7, 2119.5, 0.68, 0),
     (234.02, 3350.0, 2027.5, 0.68, -3),
     (235.52, 3350.0, 2247.0, 0.63, 3),
     (239.35, 3350, 1223.7, 1.05, -2),
     (242.49, 3350.0, 651.5, 0.78, 0.0),
     (244.06, 3350.0, 196.9, 0.68, 0),
     (245.63, 3350.0, 494.4, 0.63, 2),
     (250.13, 3350, 1223.7, 1.05, 3),
     (257.95, 3825.0, 339.2, 0.76, 3),
     (260.54, 3887.5, 1063.2, 0.80, 0),
     (261.84, 3918.8, 1032.8, 0.79, 0),
     (263.14, 3950.0, 1119.4, 0.88, -2),
     (265.64, 4300.0, 686.0, 0.59, 2),
     (267.89, 4125.0, 1270.4, 0.73, 0),
     (269.01, 4037.5, 1094.6, 0.75, 0),
     (270.14, 3950.0, 1026.5, 0.88, 3),
     (282.14, 4300, 2032.0, 1.05, -2),
     (283.39, 4252.9, 1963.8, 0.79, 0),
     (284.64, 4300.0, 2097.6, 0.60, 2),
     (286.89, 4233.7, 2165.8, 0.60, 0),
     (288.01, 4201.2, 1975.7, 0.82, 0),
     (289.14, 4300, 2032.0, 1.05, 3),
     (292.99, 4300.0, 2082.5, 1.05, 0.5),
     (296.84, 4300.0, 2133.0, 1.05, -2),
     (298.42, 4300, 2729.7, 1.05, -2),
     (299.67, 4252.9, 2426.9, 0.66, 0),
     (300.92, 4300.0, 2486.8, 0.68, 2),
     (305.42, 4300, 3079.7, 1.05, 3),
     (312.42, 4376.3, 4197.4, 0.95, -2),
     (312.62, 4300.0, 3805.0, 1.05, 2),
     (314.91, 4300, 5256.7, 1.05, 2),
     (315.41, 4300.0, 4039.3, 0.68, -3),
     (316.42, 4300.0, 4103.0, 0.63, 3),
     (326.76, 5338.8, 6061.6, 0.95, -2),
     (329.26, 5250.0, 5256.0, 0.59, 2),
     (330.64, 5220.3, 5373.1, 0.53, 0),
     (332.03, 5190.6, 5444.2, 0.53, 0),
     (334.81, 5131.2, 5562.5, 0.63, -0.5),
     (339.55, 5250.0, 5446.5, 0.67, 3),
     (341.48, 3350, 5222.5, 1.05, 2),
     (344.71, 5250, 3841.7, 1.05, 3),
     (345.96, 5242.6, 3823.1, 0.69, 0),
     (347.21, 5250.0, 3804.4, 0.63, -2),
     (348.92, 5250.0, 3962.9, 0.59, 0),
     (350.63, 5250.0, 4121.5, 0.63, 2),
     (352.13, 5303.7, 4156.6, 1.05, 0),
     (353.63, 5250, 4191.7, 1.05, -3),
     (358.49, 5250.0, 3452.0, 1.03, 3),
     (362.63, 5250.0, 2461.0, 0.63, -2),
     (373.23, 5342.6, 1612.4, 0.95, 2),
     (375.73, 5250.0, 951.0, 0.68, -3),
     (379.15, 5250.0, 1854.2, 0.59, 0),
     (382.58, 5250.0, 1045.8, 0.63, 0.0),
     (389.42, 5250.0, 521.5, 0.68, 3),
     (391.47, 5885.3, 869.0, 0.63, -3),
     (391.88, 6272.4, 1119.4, 0.95, -2),
     (394.38, 6200.0, 1728.8, 0.68, 2),
     (397.43, 6200.0, 500.8, 0.63, -0.5),
     (400.47, 6200.0, 1025.0, 0.63, -3),
     (401.97, 6206.4, 1035.5, 1.05, 0),
     (403.47, 6297.5, 1119.4, 0.95, 3),
     (406.70, 6200, 2178.7, 1.05, -2),
     (414.91, 6200.0, 3005.6, 0.68, 2),
     (420.50, 6200.0, 2470.2, 0.63, -3),
     (422.00, 6171.6, 2583.8, 1.05, 0),
     (423.50, 6200, 2178.7, 1.05, 3),
     (430.73, 6270.8, 3676.4, 0.95, -2),
     (431.98, 6050.4, 3798.7, 0.73, 0),
     (433.23, 6200.0, 3921.0, 0.63, 2),
     (434.63, 6127.3, 3871.4, 0.62, 0),
     (436.03, 6054.6, 3821.8, 0.68, 0),
     (437.43, 6005.3, 3793.3, 0.76, 0),
     (438.83, 6286.4, 4140.2, 0.95, 3),
     (439.64, 5850.4, 5538.6, 0.95, 3),
     (439.84, 6200.0, 4966.0, 1.05, -2),
     (441.21, 5850.4, 5538.6, 0.95, 3),
     (442.21, 500, 1743.0, 1.05, -3),
     (444.21, 500, 1700.0, 1.15, 3),
     (445.71, 6200.0, 4400.6, 0.59, -2),
     (446.64, 6200.0, 5510.0, 1.03, -3),
     (452.53, 7150, 5689.4, 0.88, 3),
     (454.15, 6903.0, 5311.1, 0.70, 0),
     (454.47, 7150, 5601.0, 1.05, -2),
     (455.78, 6986.3, 5332.2, 0.73, 0.5),
     (457.41, 7068.1, 5360.7, 0.62, 0),
     (459.04, 7150.0, 5383.7, 0.68, -2),
     (463.54, 7600.0, 5689.4, 0.95, -3),
     (474.79, 7150, 4233.1, 1.05, 3),
     (476.37, 7150, 4233.1, 1.05, 3),
     (477.37, 500, 1743.0, 1.05, 2),
     (479.37, 500, 1700.0, 1.15, -3),
     (480.87, 7147.4, 3947.1, 0.63, 2),
     (481.77, 7208.0, 3936.2, 0.55, 0),
     (501.72, 7150, 2495.7, 1.05, -3),
     (502.97, 6896.9, 2334.9, 0.79, 0),
     (504.22, 7131.1, 2535.9, 0.68, 3),
     (508.43, 7213.6, 1435.4, 0.95, 2),
     (510.93, 7150.0, 31.1, 0.68, -3),
     (514.25, 7668.6, 1239.3, 0.68, 0.0),
     (517.56, 7710.0, 1278.8, 0.68, 3),
     (519.06, 6939.1, 1219.2, 0.71, 0),
     (520.56, 7150.0, 1420.7, 1.03, -2),
     (524.19, 7625.0, 1019.8, 0.69, -2),
     (527.69, 7687.5, 492.2, 0.76, 0),
     (531.19, 7750.0, 1119.4, 0.88, 2),
     (533.69, 8100.0, 80.7, 0.68, -3),
     (538.19, 7750.0, 1088.2, 0.88, -2),
     (539.78, 7710.4, 1097.2, 0.90, 0),
     (541.36, 8200.3, 1106.2, 0.97, 0.0),
     (544.53, 8140.0, 1083.0, 1.05, 2),
     (547.00, 8100, 2528.7, 1.05, 2),
     (549.50, 8100.0, 1587.0, 0.52, -3),
     (554.00, 8100, 2178.7, 1.05, -2),
     (555.63, 7690.0, 2181.5, 0.97, -2.2),
     (557.26, 8100.0, 2184.3, 1.05, -2.5),
     (558.89, 8160.0, 2213.3, 0.98, 0),
     (560.53, 8100.0, 2527.2, 1.05, -3),
     (561.75, 8100.0, 2212.9, 1.05, 0),
     (562.97, 8100.0, 2527.5, 1.05, 3),
     (563.16, 8100, 3256.7, 1.05, 2),
     (564.41, 7700.0, 3206.3, 0.79, 0),
     (565.66, 8100.0, 3084.6, 0.68, -3),
     (570.16, 8100, 3606.7, 1.05, -2),
     (575.04, 7750.0, 4330.4, 0.88, 2),
     (581.12, 8085.1, 5322.9, 0.68, -3),
     (583.38, 8092.6, 4520.4, 0.62, 0),
     (585.64, 8100.0, 4617.0, 0.63, 3),
     (588.64, 7750.0, 4330.4, 0.88, -2),
     (599.73, 9350, 5321.7, 1.05, 2),
     (602.23, 9350.0, 5585.6, 0.59, -3),
     (603.73, 9112.5, 5482.2, 0.73, 3),
     (606.73, 9350, 5321.7, 1.05, -2),
     (616.61, 9050, 4379.7, 1.05, 2),
     (617.98, 8768.7, 4372.8, 0.73, 0),
     (619.35, 8539.1, 4365.9, 0.71, 0),
     (622.09, 9050.0, 4352.0, 0.68, -3),
     (639.94, 9050, 2657.5, 1.05, -2),
     (642.44, 9050.0, 3173.6, 0.63, 2),
     (644.69, 8850.1, 2705.6, 0.76, 0),
     (646.94, 9050, 3274.7, 1.05, 3),
     (653.17, 8700.0, 1865.4, 0.88, -2),
     (654.42, 8875.0, 1987.7, 0.73, 0),
     (655.67, 9050.0, 1850.2, 0.63, 2),
     (657.92, 9551.6, 1987.7, 0.73, 0),
     (660.17, 9139.6, 1515.4, 0.95, 3),
     (667.34, 9050, 747.7, 1.05, -2),
     (668.59, 9021.2, 787.4, 0.79, 0),
     (669.84, 9050.0, 827.1, 0.68, -2),
     (670.62, 10000, 668.7, 1.05, 2),
     (671.34, 9050.0, 827.1, 0.68, 2),
     (677.73, 9780.4, 1406.4, 0.88, -3),
     (678.89, 9766.7, 1932.2, 0.88, 3),
     (683.72, 10000, 3539.0, 1.05, 2),
     (686.22, 10000.0, 2119.5, 1.05, -2),
     (701.55, 5400, 3000, 0.18, 0),
     (705.84, 5400, 3000, 0.16, 0),
     (710.12, 5400, 3000, 0.18, 0),
     (715.12, 5400, 3000, 0.18, 0),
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
        ((500, 1112.0), 'CANNAE · 216 BC', 6.91, (190, 250)),
        ((500, 1912.0), 'THE WORST DAY', 21.00, (-194.0, 18)),
        ((500, 3038.0), "HANNIBAL'S MARCH", 37.71, (-235.0, 18)),
        ((800, 4827.0), 'SON OF HAMILCAR', 56.81, (190, -170)),
        ((1450, 5071.0), 'TREBIA · TRASIMENE', 78.27, (190, 250)),
        ((1450, 1791.0), 'FABIUS THE DELAYER', 101.46, (-350, 250)),
        ((2400, 865.0), 'TWO NEW CONSULS', 121.27, (190, 250)),
        ((2300, 2275.0), 'VARRO · PAULLUS', 134.23, (40, 40)),
        ((2400, 3422.0), 'DIVIDED COMMAND', 151.18, (190, -170)),
        ((2400, 4932.0), 'EIGHT LEGIONS', 171.65, (190, -170)),
        ((3350, 5435.0), 'THE SUPPLY DEPOT', 191.45, (-235.0, 18)),
        ((3350, 4700.0), 'THE AUFIDUS', 204.98, (190, 250)),
        ((3350, 2417.0), 'PAULLUS REFUSED', 231.52, (190, 250)),
        ((3350, 1337.0), '2 AUGUST 216 BC', 239.35, (190, 250)),
        ((4300, 1195.0), 'THE BATTERING RAM', 263.14, (-350, -170)),
        ((4300, 2129.0), '50,000 MEN', 282.14, (190, -170)),
        ((4300, 2893.0), 'THE CRESCENT', 298.42, (190, -170)),
        ((4300, 4323.0), "HASDRUBAL'S CAVALRY", 312.42, (190, -170)),
        ((5250, 5765.0), 'JAVELINS AND STONES', 326.76, (190, -170)),
        ((5250, 4105.0), 'THE RIVER WING', 344.71, (190, -170)),
        ((5350, 3148.0), 'THE CRESCENT GIVES WAY', 358.49, (190, 250)),
        ((5250, 1388.0), 'THE JAWS CLOSE', 373.23, (190, -170)),
        ((6200, 1245.0), 'THE LIBYANS TURN', 391.88, (-235.0, 18)),
        ((6200, 2292.0), 'HASDRUBAL RIDES ROUND', 406.70, (-304.0, 18)),
        ((6200, 3802.0), 'THE CIRCLE CLOSES', 430.73, (-249.0, 18)),
        ((6200, 5350.0), 'A SLAUGHTER', 439.64, (40, 40)),
        ((7150, 5765.0), 'PAULLUS FALLS', 452.53, (190, 250)),
        ((7150, 4317.0), '70,000 DEAD', 474.79, (190, 250)),
        ((7150, 2609.0), 'VARRO ESCAPES', 501.72, (190, 250)),
        ((7150, 1361.0), 'ONE MAN IN FIVE', 508.43, (190, -170)),
        ((8100, 1195.0), 'THE GOLD RINGS', 531.19, (190, 250)),
        ((8100, 2342.0), 'NO RANSOM', 547.00, (190, 250)),
        ((8100, 3520.0), 'THIRTY DAYS', 563.16, (190, -170)),
        ((8100, 4456.0), "MAHARBAL'S REBUKE", 575.04, (-249.0, 18)),
        ((9050, 5435.0), 'THE DEBATE', 599.73, (190, -170)),
        ((9050, 4793.0), 'CAPUA DEFECTS', 616.61, (40, 40)),
        ((9050, 2938.0), 'FABIUS VINDICATED', 639.94, (190, -170)),
        ((9050, 1991.0), 'SCIPIO SURVIVES', 653.17, (-221.5, 18)),
        ((9050, 861.0), 'ZAMA · 202 BC', 667.34, (190, -170)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 863.5), (500, 1572.0), 21.0, 1.0, 'spoke'), ((500, 863.5), (500, 2700.0), 37.71, 1.0, 'spoke'), ((500, 863.5), (500, 3414.0), 46.92, 1.0, 'spoke'), ((500, 863.5), (500, 4083.5), 51.61, 1.0, 'spoke'), ((500, 863.5), (500, 4787.0), 56.81, 1.0, 'spoke'), ((500, 863.5), (1450, 5478.0), 59.41, 1.0, 'spoke'), ((500, 863.5), (1450, 4734.5), 78.27, 1.0, 'spoke'), ((500, 863.5), (1450, 4028.5), 83.2, 1.0, 'spoke'), ((500, 863.5), (1450, 3319.0), 87.87, 1.0, 'spoke'), ((500, 863.5), (1450, 2575.0), 91.76, 1.0, 'spoke'), ((500, 863.5), (1450, 1457.5), 101.46, 1.0, 'spoke'), ((500, 863.5), (2400, 525.0), 121.27, 1.0, 'spoke'), ((500, 863.5), (2400, 2035.0), 134.23, 1.0, 'spoke'), ((500, 863.5), (2400, 3123.5), 151.18, 1.0, 'spoke'), ((500, 863.5), (2400, 4592.0), 171.65, 1.0, 'spoke'), ((500, 863.5), (2400, 5342.0), 174.05, 1.0, 'spoke'), ((3350, 5102.5), (3350, 4366.0), 204.98, 1.0, 'spoke'), ((3350, 5102.5), (3350, 3629.5), 208.72, 1.0, 'spoke'), ((3350, 5102.5), (3350, 2127.0), 231.52, 1.0, 'spoke'), ((3350, 5102.5), (3350, 1038.5), 239.35, 1.0, 'spoke'), ((3350, 5102.5), (4300, 905.0), 263.14, 1.0, 'spoke'), ((3350, 5102.5), (4300, 1912.0), 282.14, 1.0, 'spoke'), ((4300, 2886.0), (4300, 3983.0), 312.42, 1.0, 'spoke'), ((4300, 2886.0), (4300, 5071.5), 314.91, 1.0, 'spoke'), ((4300, 2886.0), (5250, 5475.0), 326.76, 1.0, 'spoke'), ((4300, 2886.0), (5250, 4001.5), 344.71, 1.0, 'spoke'), ((4300, 2886.0), (5250, 2908.0), 358.49, 1.0, 'spoke'), ((4300, 2886.0), (5250, 1398.0), 373.23, 1.0, 'spoke'), ((4300, 2886.0), (6200, 905.0), 391.88, 1.0, 'spoke'), ((4300, 2886.0), (6200, 1993.5), 406.7, 1.0, 'spoke'), ((4300, 2886.0), (6200, 3462.0), 430.73, 1.0, 'spoke'), ((6200, 4966.0), (7150, 5481.0), 452.53, 1.0, 'spoke'), ((6200, 4966.0), (7150, 4068.0), 474.79, 1.0, 'spoke'), ((6200, 4966.0), (7150, 2310.0), 501.72, 1.0, 'spoke'), ((6200, 4966.0), (7150, 1227.0), 508.43, 1.0, 'spoke'), ((6200, 4966.0), (8100, 905.0), 531.19, 1.0, 'spoke'), ((8100, 1993.5), (8100, 3421.0), 563.16, 1.0, 'spoke'), ((8100, 1993.5), (8100, 4123.0), 575.04, 1.0, 'spoke'), ((8100, 1993.5), (9050, 5174.0), 599.73, 1.0, 'spoke'), ((8100, 1993.5), (9050, 4545.5), 616.61, 1.0, 'spoke'), ((8100, 1993.5), (9050, 2739.5), 639.94, 1.0, 'spoke'), ((8100, 1993.5), (9050, 1651.0), 653.17, 1.0, 'spoke'), ((8100, 1993.5), (9050, 607.0), 667.34, 1.0, 'spoke'), ((8100, 1993.5), (10000, 483.5), 670.62, 1.0, 'spoke'), ((8100, 1993.5), (10000, 1192.0), 677.73, 1.0, 'spoke'), ((8100, 1993.5), (10000, 1942.0), 678.89, 1.0, 'spoke'), ((8100, 1993.5), (10000, 3419.0), 708.82, 1.0, 'spoke'), ((500, 863.5), (3350, 5102.5), 191.45, 1.0, 'rail'), ((3350, 5102.5), (4300, 2886.0), 298.42, 1.0, 'rail'), ((4300, 2886.0), (6200, 4966.0), 439.64, 1.0, 'rail'), ((6200, 4966.0), (8100, 1993.5), 547.0, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 1572.0), 235, 217, 21.0, 0.8), ((500, 4083.5), 283, 186, 51.61, 0.8), ((500, 4787.0), 179, 217, 56.81, 0.8), ((3350, 5102.5), 283, 212, 191.45, 0.8), ((4300, 2886.0), 283, 195, 298.42, 0.8), ((6200, 3462.0), 281, 217, 430.73, 0.8), ((7150, 5481.0), 283, 213, 452.53, 0.8), ((8100, 905.0), 131, 217, 531.19, 0.8), ((9050, 1651.0), 171, 217, 653.17, 0.8), ((10000, 483.5), 283, 189, 670.62, 0.8), ((10000, 1192.0), 280, 217, 677.73, 0.8), ((10000, 1942.0), 163, 217, 678.89, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((4081.0, 1406.6), (4266.9, 1406.6), 273.41, 0.5), ((7116.9, 4478.6), (7228.4, 4478.6), 473.99, 0.5), ((7042.5, 3530.6), (7154.0, 3530.6), 482.27, 0.5), ((6931.0, 1722.6), (7209.8, 1722.6), 507.89, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE ROAD TO CANNAE", "218–216 BC"),
                 (186.64, 189.64, "THE PLAIN", "THE AUFIDUS · 216 BC"),
                 (289.42, 292.42, "THE CRESCENT", "THE TRAP IS SET"),
                 (422.82, 425.82, "THE POCKET", "THE CIRCLE CLOSES"),
                 (539.95, 542.95, "ROME REFUSES", "THE AFTERMATH")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('216 BC', 1.71, 3.2), ('218 BC', 39.43, 3.2), ('218 BC', 75.4, 3.2), ('217 BC', 86.14, 3.2), ('216 BC', 127.76, 3.2), ('209 BC', 667.96, 3.2), ('204 BC', 672.3, 3.2), ('202 BC', 676.21, 3.2)]
TITLE_T = 710.12

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 710.12.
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
        # TITLE DIM (Cannae fix B — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        al = int(255*a)
        text_center(d, 380, "CANNAE:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "THE WORST DAY IN ROMAN HISTORY", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "AUGUST · 216 BC", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-714.52)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE ROAD TO CANNAE: board (photos + papers only, 10800x6000) ----
    add(make_paper([('ONE AFTERNOON', 31), ('IN AUGUST, 216 BC', 27)], 510, 280), 500, 340.0, 2, 6.91)
    add(make_card(IMG["puglia_olives"], 850), 500, 863.5, -2, 6.91)
    add(make_card(IMG["cannae_battlefield"], 704), 500, 1572.0, 2, 21.00)
    # ---- CH 3 ----
    add(make_paper([('THE WORST DAY', 31), ('IN ROMAN HISTORY', 27)], 510, 280), 500, 2137.0, 2, 21.85)
    add(make_card(IMG["hannibal_route"], 850), 500, 2700.0, -2, 37.71)
    add(make_card(IMG["alps_pass"], 850), 500, 3414.0, -2, 46.92)
    add(make_card(IMG["rhone_elephants"], 850), 500, 4083.5, -2, 51.61)
    add(make_card(IMG["hannibal_bust"], 537), 500, 4787.0, 2, 56.81)
    add(make_paper([('SON OF HAMILCAR', 31), ('ENEMY OF ROME', 27)], 510, 280), 500, 5352.0, 2, 57.81)
    add(make_card(IMG["byrsa"], 850), 1450, 5478.0, 2, 59.41)
    add(make_card(IMG["trebia_map"], 850), 1450, 4734.5, -2, 78.27)
    add(make_card(IMG["trebia_river"], 850), 1450, 4028.5, -2, 83.20)
    add(make_card(IMG["trasimene_map"], 846), 1450, 3319.0, -2, 87.87)
    add(make_card(IMG["trasimene_field"], 850), 1450, 2575.0, -2, 91.76)
    add(make_paper([('FABIUS MAXIMUS', 31), ('THE DELAYER', 31)], 510, 280), 1450, 2016.0, -2, 101.46)
    # ---- CH 1 ----
    add(make_card(IMG["legion_attack10"], 850), 1450, 1457.5, 2, 101.46)
    add(make_paper([('REFUSED TO FIGHT', 31), ('SHADOWED HANNIBAL', 27)], 510, 280), 1450, 899.0, 2, 108.14)
    add(make_paper([('THE SENATE', 31), ('WANTED A BATTLE', 27)], 510, 280), 1450, 519.0, -2, 121.27)
    add(make_card(IMG["curia_julia"], 488), 2400, 525.0, -2, 121.27)
    add(make_paper([('TWO NEW CONSULS', 31), ('216 BC', 34)], 510, 280), 2400, 1090.0, 2, 130.14)
    add(make_paper([('VARRO · PAULLUS', 31)], 510, 280), 2400, 1470.0, -2, 134.23)
    # ---- CH 4 ----
    add(make_card(IMG["denarius"], 657), 2400, 2035.0, 2, 134.23)
    add(make_paper([('A MAN OF THE PEOPLE', 27), ('AN ARISTOCRAT', 27)], 510, 280), 2400, 2600.0, 2, 140.03)
    add(make_card(IMG["legion_attack"], 850), 2400, 3123.5, -2, 151.18)
    add(make_paper([('TWO CONSULS', 31), ('ONE ARMY', 31)], 510, 280), 2400, 3647.0, 2, 154.35)
    add(make_paper([('ALTERNATE DAYS', 31), ('DIVIDED COMMAND', 27)], 510, 280), 2400, 4027.0, -2, 160.11)
    add(make_card(IMG["gladius"], 650), 2400, 4592.0, 2, 171.65)
    add(make_card(IMG["aquilifer"], 488), 2400, 5342.0, 2, 174.05)
    add(make_paper([('THE SUPPLY DEPOT', 31), ('SEIZED', 31)], 510, 280), 3350, 5660.0, 2, 189.11)
    add(make_card(IMG["ofanto"], 850), 3350, 5102.5, -2, 191.45)
    add(make_card(IMG["traiana"], 850), 3350, 4366.0, 2, 204.98)
    add(make_card(IMG["ofanto_north"], 850), 3350, 3629.5, 2, 208.72)
    add(make_paper([('JULY 31', 34), ('A SMALL SKIRMISH', 27)], 510, 280), 3350, 3072.0, 2, 212.01)
    add(make_paper([('PAULLUS REFUSED', 31), ('TO FIGHT', 31)], 510, 280), 3350, 2692.0, -2, 224.93)
    add(make_card(IMG["roman_camp"], 431), 3350, 2127.0, -2, 231.52)
    # ---- CH 2 ----
    add(make_paper([('TWO THIRDS', 31), ('EAST OF THE RIVER', 27)], 510, 280), 3350, 1562.0, 2, 232.10)
    add(make_card(IMG["legion_holiday"], 850), 3350, 1038.5, 2, 239.35)
    add(make_paper([("VARRO'S DAY", 31), ('2 AUGUST 216 BC', 27)], 510, 280), 3350, 515.0, 2, 246.13)
    add(make_paper([('MASS', 31), ('THE BATTERING RAM', 27)], 510, 280), 4300, 340.0, -2, 257.75)
    add(make_card(IMG["scutum"], 435), 4300, 905.0, -2, 263.14)
    add(make_paper([('50,000 MEN', 31), ('40,000 FOOT', 27)], 510, 280), 4300, 1470.0, 2, 273.41)
    add(make_card(IMG["carthage_coin"], 850), 4300, 1912.0, 2, 282.14)
    # ---- CH 5 ----
    add(make_paper([('THE CRESCENT', 31), ('BULGED FORWARD', 27)], 510, 280), 4300, 2354.0, 2, 296.64)
    add(make_card(IMG["crescent_diagram"], 850), 4300, 2886.0, -2, 298.42)
    add(make_paper([('HASDRUBAL', 31), ('THE HEAVY CAVALRY', 27)], 510, 280), 4300, 3418.0, -2, 312.42)
    add(make_card(IMG["cavalry_carnuntum"], 433), 4300, 3983.0, 2, 312.42)
    add(make_paper([('THE NUMIDIANS', 31), ('RIGHT WING', 31)], 510, 280), 4300, 4548.0, 2, 314.91)
    add(make_card(IMG["cavalry_carnuntum2"], 850), 4300, 5071.5, 2, 314.91)
    add(make_paper([('LIGHT TROOPS', 31), ('JAVELINS AND STONES', 24)], 510, 280), 4300, 5595.0, -2, 326.76)
    add(make_card(IMG["legion_attack2"], 790), 5250, 5475.0, -2, 326.76)
    add(make_paper([('FOUGHT ON FOOT', 31), ('SWORD TO SWORD', 27)], 510, 280), 5250, 4910.0, 2, 339.35)
    add(make_paper([('THE RIVER WING', 31), ('ROUTED', 31)], 510, 280), 5250, 4530.0, -2, 342.48)
    add(make_card(IMG["ofanto2"], 850), 5250, 4001.5, 2, 344.71)
    add(make_paper([('PAULLUS WOUNDED', 31), ('FOUGHT ON FOOT', 27)], 510, 280), 5250, 3473.0, 2, 349.63)
    add(make_card(IMG["soldier_relief"], 488), 5250, 2908.0, -2, 358.49)
    add(make_paper([('THE CRESCENT', 31), ('BEGAN TO GIVE WAY', 24)], 510, 280), 5250, 2343.0, -2, 363.13)
    add(make_paper([('CERTAIN THEY', 31), ('WERE WINNING', 27)], 510, 280), 5250, 1963.0, 2, 371.77)
    # ---- CH 2 ----
    add(make_card(IMG["alps_crossing"], 538), 5250, 1398.0, 2, 373.23)
    add(make_paper([('THE HOLLOW', 31), ('CROWDED TIGHTER', 27)], 510, 280), 5250, 833.0, -2, 374.22)
    add(make_paper([('THE JAWS', 31), ('CLOSING AROUND THEM', 24)], 510, 280), 5250, 453.0, 2, 388.42)
    add(make_paper([("AT HANNIBAL'S SIGNAL", 24), ('THE LIBYANS TURNED', 27)], 510, 280), 6200, 340.0, -2, 391.27)
    add(make_card(IMG["warrior_print"], 780), 6200, 905.0, -2, 391.88)
    add(make_paper([('COULD HARDLY', 31), ('LIFT THEIR SWORDS', 27)], 510, 280), 6200, 1470.0, 2, 399.47)
    # ---- CH 5 ----
    add(make_card(IMG["cavalry_carnuntum3"], 850), 6200, 1993.5, 2, 406.70)
    add(make_paper([('RALLIED HIS HORSEMEN', 27), ('RODE ROUND BEHIND', 27)], 510, 280), 6200, 2517.0, -2, 415.41)
    add(make_paper([('THE ALLIED CAVALRY', 27), ('SCATTERED', 31)], 510, 280), 6200, 2897.0, 2, 419.50)
    add(make_card(IMG["cannae_diagram"], 844), 6200, 3462.0, -2, 430.73)
    add(make_paper([('SURROUNDED', 31), ('ON EVERY SIDE', 27)], 510, 280), 6200, 4027.0, 2, 433.39)
    add(make_paper([('NOT A BATTLE', 31), ('A SLAUGHTER', 27)], 510, 280), 6200, 4407.0, 2, 438.63)
    add(make_card(IMG["traj_battle"], 850), 6200, 4966.0, 2, 439.64)
    add(make_card(IMG["cannae_memorial"], 850), 7150, 5481.0, -2, 452.53)
    add(make_paper([('SERVILIUS GEMINUS', 27), ('MINUCIUS RUFUS', 27)], 510, 280), 7150, 4922.0, 2, 459.54)
    add(make_paper([('POLYBIUS: 70,000', 31), ('KILLED', 31)], 510, 280), 7150, 4542.0, -2, 473.99)
    add(make_card(IMG["forum"], 850), 7150, 4068.0, 2, 474.79)
    add(make_paper([('LIVY: 48,000', 31), ('A LOWER FIGURE', 27)], 510, 280), 7150, 3594.0, 2, 482.27)
    add(make_paper([('A FEW THOUSAND', 31), ('BROKE OUT', 27)], 510, 280), 7150, 3214.0, -2, 494.01)
    add(make_paper([('VARRO ESCAPED', 31), ('SEVENTY HORSEMEN', 27)], 510, 280), 7150, 2834.0, 2, 496.73)
    add(make_card(IMG["venosa_park"], 850), 7150, 2310.0, -2, 501.72)
    # ---- CH 2 ----
    add(make_paper([('EIGHTY SENATORS', 31), ('29 TRIBUNES', 27)], 510, 280), 7150, 1786.0, -2, 507.89)
    add(make_card(IMG["curia_inside"], 850), 7150, 1227.0, 2, 508.43)
    add(make_paper([('ONE MAN IN FIVE', 31), ('AGED 18 TO 50', 27)], 510, 280), 7150, 668.0, 2, 516.56)
    add(make_paper([('MAGO TO CARTHAGE', 31), ('THE NEWS', 31)], 510, 280), 8100, 340.0, 2, 523.99)
    add(make_card(IMG["hannibal_rings"], 392), 8100, 905.0, -2, 531.19)
    add(make_paper([('NO RANSOM', 31), ('THE SENATE REFUSED', 24)], 510, 280), 8100, 1470.0, 2, 544.33)
    # ---- CH 5 ----
    add(make_card(IMG["tabularium"], 850), 8100, 1993.5, 2, 547.00)
    add(make_paper([('MOURNING', 31), ('THIRTY DAYS', 27)], 510, 280), 8100, 2517.0, -2, 560.33)
    add(make_paper([('FORBIDDEN TO WEEP', 27), ('IN THE STREETS', 27)], 510, 280), 8100, 2897.0, 2, 562.77)
    add(make_card(IMG["canosa_street"], 850), 8100, 3421.0, -2, 563.16)
    add(make_card(IMG["byrsa_harbour"], 850), 8100, 4123.0, 2, 575.04)
    add(make_paper([('MAHARBAL', 31), ('RIDE FOR ROME', 27)], 510, 280), 8100, 4681.0, -2, 581.62)
    add(make_paper([('YOU KNOW HOW', 31), ('TO WIN A VICTORY', 27)], 510, 280), 8100, 5061.0, 2, 584.64)
    add(make_paper([('THE DEBATE', 31), ('NEVER SETTLED', 27)], 510, 280), 8100, 5441.0, -2, 592.61)
    add(make_paper([('NO SIEGE ENGINES', 27), ('NO SUPPLIES', 27)], 510, 280), 9050, 5660.0, 2, 596.36)
    add(make_card(IMG["aurelian_walls"], 850), 9050, 5174.0, -2, 599.73)
    add(make_card(IMG["capua_amphitheatre"], 850), 9050, 4545.5, 2, 616.61)
    add(make_paper([('THE ALLIES WAVERED', 27), ('DESPAIRED OF ROME', 27)], 510, 280), 9050, 4023.0, 2, 622.59)
    add(make_paper([('MOST OF THE ALLIES', 27), ('HELD', 31)], 510, 280), 9050, 3643.0, -2, 629.46)
    add(make_paper([('FABIUS', 31), ('VINDICATED', 31)], 510, 280), 9050, 3263.0, 2, 633.45)
    add(make_card(IMG["cavalry_carnuntum4"], 850), 9050, 2739.5, -2, 639.94)
    add(make_paper([('A YOUNG TRIBUNE', 31), ('AT CANNAE', 27)], 510, 280), 9050, 2216.0, 2, 651.27)
    # ---- CH 2 ----
    add(make_card(IMG["scipio_bust"], 512), 9050, 1651.0, 2, 653.17)
    add(make_paper([('NEW CARTHAGE', 31), ('209 BC', 34)], 510, 280), 9050, 1086.0, 2, 667.34)
    add(make_card(IMG["cartagena_theatre"], 850), 9050, 607.0, -2, 667.34)
    add(make_card(IMG["zama_site"], 850), 10000, 483.5, -2, 670.62)
    add(make_card(IMG["zama_engraving"], 841), 10000, 1192.0, -2, 677.73)
    add(make_card(IMG["scipio_statue"], 488), 10000, 1942.0, -2, 678.89)
    # ---- CH 5 ----
    add(make_paper([('WE REMEMBER', 31), ('THE WORST DAY', 27)], 510, 280), 10000, 2507.0, 2, 684.62)
    add(make_paper([('ROME REFUSED', 31), ('TO LOSE', 27)], 510, 280), 10000, 2887.0, -2, 692.55)
    add(make_card(IMG["circle_diagram"], 850), 10000, 3419.0, 2, 708.82)
    add(make_paper([('CANNAE:', 34), ('THE WORST DAY', 27), ('IN ROMAN HISTORY', 24)], 510, 280), 10000, 3951.0, -2, 712.05)
    # no KILLED stamps in this film (no one was killed — the story is a
    # business/political crackdown, not a murder).
    return [
            (make_stamp("KILLED"), (3350, 5102.5), -12, 342.48, None),
            (make_stamp("KILLED"), (500, 1572.0), -12, 439.64, None),
            (make_stamp("KILLED"), (7150, 5481.0), -12, 455.47, None),
            (make_stamp("KILLED"), (500, 1572.0), -12, 473.99, None),
           ]

SHAKE_TIMES = (342.48, 439.64, 455.47, 473.99)  # 4 KILLED stamps (Cannae)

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
        # (Cannae) NO RGB split on stamp slams (positional shake only).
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
