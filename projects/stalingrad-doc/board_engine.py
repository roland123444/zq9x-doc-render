"""Stalingrad — board engine (video #16 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: the 40,000 bombing dead
is "the figure most often given" (disputed — flagged on the L08 paper);
the two-million toll is "around two million" (an estimate — flagged on
the L34 paper); the Zaitsev duel is presented as the legend it became
(FACT-NOTES.md). All other figures are verified in FACT-NOTES.md
(250,000 men, 500 tanks, 58 days, 300,000 men, 37 by 28 miles,
500 tons a day, 91,000 taken, 6,000 came home).

Stamps: 3 KILLED stamps on place photos only (mosru_ruins L08, pows_march L33,
civilians_monument L34); no bodies, no gore — ever.
Marks: no red X (no disputed claim needs one); four red
underlines on the big spoken sums (L8 "40,000 CIVILIANS"; L24 "300,000 MEN";
L33 "91,000 TAKEN"; L34 "TWO MILLION").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (623.33 s, 18,700 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 616.96, reveal zoom-out at 613.77.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    chuikov_command="chuikov_command.jpg",
    chuikov_photo="chuikov_photo.jpg",
    civilians_monument="civilians_monument.jpg",
    eastern_front_map="eastern_front_map.png",
    encirclement_map="encirclement_map.jpg",
    gerhardt_mill="gerhardt_mill.jpg",
    german_advance="german_advance.jpg",
    german_gun="german_gun.jpg",
    goring_portrait="goring_portrait.jpg",
    grain_elevator="grain_elevator.jpg",
    hitler_hq="hitler_hq.jpg",
    hitler_portrait="hitler_portrait.jpg",
    ju52="ju52.jpg",
    katyusha="katyusha.jpg",
    mamayev_hill="mamayev_hill.jpg",
    mamayev_hill2="mamayev_hill2.jpg",
    manstein_portrait="manstein_portrait.jpg",
    map_stalingrad_1942="map_stalingrad_1942.png",
    mosru_ruins="mosru_ruins.jpg",
    motherland_okn="motherland_okn.jpg",
    paulus_capture="paulus_capture.jpg",
    paulus_mh5646="paulus_mh5646.jpg",
    paulus_portrait="paulus_portrait.jpg",
    paulus_surrender="paulus_surrender.jpg",
    pavlov_house="pavlov_house.jpg",
    pavlov_house_modern="pavlov_house_modern.jpg",
    pows_march="pows_march.jpg",
    red_october="red_october.jpg",
    refugees="refugees.jpg",
    rodimtsev_photo="rodimtsev_photo.jpg",
    romanian_soldiers="romanian_soldiers.jpg",
    ruins_bombing="ruins_bombing.jpg",
    ruins_city="ruins_city.jpg",
    ruins_redoctober="ruins_redoctober.jpg",
    soviet_attack_house="soviet_attack_house.jpg",
    soviet_infantry_march="soviet_infantry_march.jpg",
    soviet_ppsh="soviet_ppsh.jpg",
    stalin_full="stalin_full.jpg",
    stalin_portrait="stalin_portrait.jpg",
    stalingrad_map_1942="stalingrad_map_1942.jpg",
    stalingrad_mitte_map="stalingrad_mitte_map.png",
    station_ruins="station_ruins.jpg",
    strecker_generals="strecker_generals.jpg",
    street_fight="street_fight.jpg",
    street_t34="street_t34.jpg",
    t34_uranus="t34_uranus.jpg",
    tractor_factory="tractor_factory.jpg",
    univermag_square="univermag_square.jpg",
    uranus_deception="uranus_deception.png",
    uranus_map="uranus_map.png",
    vasilevsky4="vasilevsky4.jpg",
    volga_basins_map="volga_basins_map.jpg",
    volga_mines="volga_mines.jpg",
    volga_river="volga_river.jpg",
    zaitsev_portrait="zaitsev_portrait.jpg",
    zaitsev_team="zaitsev_team.jpg",
    zaitsev_volga="zaitsev_volga.jpg",
    zhukov_portrait="zhukov_portrait.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "stalingrad_map_1942.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "stalingrad_map_1942.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 623.33  # 18,700 frames; voice 623.33, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 609.04  # network reveal: every tag returns (L40 photo lands)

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
     (0.00, 500, 1058.0, 0.75, -2),
     (0.74, 500, 863.0, 1.10, -2),
     (1.99, 500.0, 768.1, 0.73, 0),
     (3.24, 500.0, 673.2, 0.68, -3),
     (7.61, 500, 1546.6, 1.08, 2),
     (7.81, 500, 1546.6, 1.08, 3),
     (20.43, 500, 2246.6, 1.08, 2),
     (22.93, 500.0, 2524.0, 0.68, -3),
     (27.43, 500, 2246.6, 1.00, -2),
     (30.89, 500, 2240.0, 1.15, 0.5),
     (34.36, 500, 2100.0, 0.45, 3),
     (41.28, 500, 3566.6, 1.08, 2),
     (42.98, 500, 3925.0, 1.18, -3),
     (43.78, 500.0, 3637.0, 0.68, 3),
     (53.88, 500, 5159.7, 1.07, 2),
     (55.13, 500.0, 5118.3, 0.72, 0),
     (56.38, 500, 5136.0, 0.68, -3),
     (58.63, 500.0, 5118.3, 0.67, 0),
     (60.88, 500, 5209.7, 1.00, -2),
     (65.87, 1450, 5670.6, 1.00, 2),
     (71.88, 1760.6, 4500.0, 0.78, -0.5),
     (74.88, 1388.7, 5098.1, 0.68, 0),
     (77.88, 1450.0, 5847.6, 0.68, -3),
     (79.03, 1306.7, 5491.4, 0.67, 0),
     (80.17, 1163.4, 5481.5, 0.74, 0),
     (82.47, 1450, 5019.2, 1.13, -2),
     (84.97, 1450.0, 4198.8, 0.68, -3),
     (90.34, 1450, 3695.6, 1.08, 2),
     (97.61, 1450, 3050.0, 1.14, -2),
     (99.74, 1450, 4009.0, 0.24, 2),
     (102.94, 1450.0, 2465.0, 0.68, 3),
     (114.18, 1450, 1425.0, 1.05, -2),
     (116.42, 2400, 578.0, 1.05, 2),
     (116.92, 1450.0, 1141.2, 0.63, -3),
     (117.42, 2400, 596.0, 1.14, 2),
     (118.42, 1450.0, 838.5, 0.55, 3),
     (121.42, 1450, 1434.4, 1.18, -2),
     (126.84, 2400, 1165.0, 1.10, 2),
     (130.28, 2707.9, 1292.5, 0.78, 2.5),
     (132.00, 2376.2, 1356.2, 0.66, 0),
     (133.71, 2400.0, 1420.0, 0.63, 3),
     (137.13, 2400, 2038.7, 1.17, -3),
     (142.33, 2400, 2793.1, 1.10, 2),
     (144.26, 2031.0, 2657.0, 0.78, 0),
     (146.19, 2820, 2988.0, 0.86, 2.5),
     (148.12, 2307.0, 2751.6, 0.68, 0),
     (150.05, 2451, 3026.0, 0.38, 3),
     (152.13, 2400.0, 3637.1, 1.18, -3),
     (156.91, 2400.0, 3636.8, 1.18, -2),
     (158.70, 2400, 4344.4, 1.18, 2),
     (161.01, 2400, 5019.9, 1.10, -3),
     (161.51, 2400, 3768.0, 0.73, 3),
     (165.70, 2400, 4344.4, 1.18, 2),
     (176.83, 2400, 5681.1, 1.16, -3),
     (179.33, 2970.0, 5770.6, 0.68, 3),
     (183.83, 2400, 5681.1, 1.16, 2),
     (194.16, 3350, 5050.6, 1.08, -3),
     (195.76, 3350, 4387.0, 1.18, 3),
     (196.66, 3350, 2377.0, 0.63, -2),
     (201.16, 3350, 5050.6, 1.08, -3),
     (211.27, 3350, 3669.6, 1.08, 3),
     (213.77, 3350.0, 3106.7, 0.63, -2),
     (218.27, 3350, 3669.6, 1.08, -3),
     (233.46, 3350.0, 1835.6, 1.10, 3),
     (235.96, 3130, 2940.0, 0.58, -2),
     (240.46, 3350, 2487.9, 1.10, -3),
     (243.46, 3350, 1820.5, 1.18, 3),
     (247.99, 3350, 1170.0, 0.51, -2),
     (252.49, 3350, 1820.5, 1.18, -3),
     (257.08, 4300, 712.4, 1.18, 3),
     (259.58, 3354.3, 898.2, 0.68, 2),
     (260.64, 4300, 1337.5, 1.18, -2),
     (261.14, 3950, 1160.0, 0.64, -3),
     (264.14, 4300, 712.4, 1.18, 3),
     (270.45, 4300, 1918.0, 1.10, -2),
     (272.95, 4300.0, 2622.5, 0.68, -3),
     (273.00, 4300, 2845.6, 1.08, 2),
     (274.45, 4300, 2250.0, 0.68, 3),
     (283.98, 4450, 3063.0, 0.50, -2),
     (286.48, 3780, 3648.0, 0.32, 2),
     (290.98, 4550, 3065.0, 0.48, 3),
     (298.90, 4300, 4547.8, 1.04, -2),
     (304.21, 4606.4, 4666.0, 0.78, 0.0),
     (309.52, 4300.0, 5154.0, 0.73, 2),
     (314.02, 4300, 4547.8, 1.12, 3),
     (315.35, 4300, 4408.0, 1.05, 2),
     (316.67, 5250, 5686.4, 1.18, -2),
     (319.17, 4680.0, 5428.4, 0.73, 2),
     (320.67, 4775.0, 5471.2, 0.73, -3),
     (323.67, 5250, 5686.4, 1.18, 3),
     (333.84, 5250, 4754.6, 1.16, -2),
     (335.04, 5750, 3807.0, 0.68, 2),
     (336.34, 5750, 4130.0, 0.68, -3),
     (348.55, 5250, 3125.0, 1.18, -2),
     (350.16, 5250, 2499.0, 1.18, 2),
     (351.05, 5250.0, 2198.1, 0.68, -3),
     (355.55, 5250, 3125.0, 1.18, -2),
     (361.94, 5250, 1720.0, 1.08, 2),
     (364.44, 5560, 2862.0, 0.24, -3),
     (368.94, 5300, 1800.0, 0.35, -2),
     (378.13, 5250, 936.6, 1.08, 2),
     (379.68, 6200, 540.5, 1.18, -3),
     (381.08, 5820.0, 907.3, 0.68, 3),
     (385.13, 5250, 936.6, 1.08, 2),
     (394.97, 6200.0, 1211.9, 1.08, -3),
     (398.25, 6200.0, 1799.0, 0.59, 3),
     (402.75, 6200.0, 1212.0, 1.08, 2),
     (408.65, 6200, 2753.0, 1.18, -3),
     (409.90, 5883.3, 2650.4, 0.76, 0),
     (411.15, 6200.0, 2705.6, 0.68, 3),
     (413.40, 5914.4, 3118.5, 0.81, 0),
     (415.65, 6200, 2403.0, 1.10, 2),
     (429.26, 6200, 3556.5, 1.10, -3),
     (431.76, 6200.0, 2941.6, 0.59, 3),
     (436.26, 6200, 3556.5, 1.18, 2),
     (439.64, 6200.0, 3622.6, 1.10, 2),
     (440.33, 6200, 4838.8, 1.18, -3),
     (442.83, 5950, 4057.0, 0.60, 3),
     (447.33, 5300, 4543.0, 1.18, 2),
     (459.36, 6200, 5406.4, 1.10, -3),
     (461.86, 6193.7, 4792.5, 0.68, 3),
     (466.36, 6200, 5406.4, 1.18, 2),
     (472.40, 7150, 5378.5, 1.10, -3),
     (473.65, 6882.5, 5516.9, 0.81, 0),
     (474.90, 7150.0, 5655.4, 0.68, -2),
     (475.52, 7150, 4763.4, 1.10, 3),
     (476.40, 7150, 4855.0, 0.68, 2),
     (479.40, 7150, 5378.5, 1.18, -3),
     (491.87, 7150, 4122.4, 1.17, 3),
     (493.45, 7150, 3128.0, 0.68, -2),
     (494.37, 8100, 3008.0, 0.68, 2),
     (504.15, 7150, 2159.8, 1.07, 3),
     (505.40, 6929.6, 2299.0, 0.77, 0),
     (506.65, 7150, 2943.0, 0.59, -2),
     (508.90, 6931.1, 2130.0, 0.77, 0),
     (510.02, 6816.7, 2279.1, 0.85, 0),
     (511.15, 7150, 2159.8, 1.07, -3),
     (513.43, 7150, 2200.0, 1.10, -3),
     (519.10, 7150, 1420.0, 1.05, 3),
     (520.10, 7150, 1491.6, 1.08, 3),
     (525.37, 7150.0, 893.8, 0.63, -2),
     (529.87, 7150, 1491.6, 1.08, -3),
     (539.99, 8100, 620.6, 1.08, 3),
     (542.49, 7180.0, 880.8, 0.63, -2),
     (546.99, 8100, 620.6, 1.08, -3),
     (552.42, 8100, 1621.9, 1.10, 3),
     (554.56, 8100, 2318.6, 1.08, -2),
     (555.06, 8100.0, 959.6, 0.63, 2),
     (559.42, 8100, 1621.9, 1.10, 3),
     (567.47, 8100, 3009.9, 1.02, -2),
     (568.72, 7866.6, 3005.3, 0.70, 0),
     (569.97, 8100.0, 3113.8, 0.68, -3),
     (573.24, 8100, 4007.9, 1.14, 2),
     (579.78, 8100.0, 4049.8, 1.02, -0.5),
     (586.32, 8100.0, 3993.6, 1.18, -3),
     (587.63, 8100, 5355.9, 1.10, -2),
     (590.13, 8546, 4536.0, 0.50, 2),
     (595.14, 9050, 5670.6, 1.08, 3),
     (597.89, 9050.0, 5653.7, 0.68, -2),
     (602.14, 9050, 5670.6, 1.08, -3),
     (609.04, 9050, 4331.0, 1.05, 2),
     (613.77, 5400, 3000, 0.18, 0),
     (615.37, 5550, 3000, 0.16, 0),
     (616.96, 5400, 3000, 0.18, 0),
     (623.33, 5400, 3000, 0.18, 0),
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
        ((500, 1041.0), '23 AUGUST 1942', 0.74, (190, -170)),
        ((500, 2441.0), 'THE OIL OF THE CAUCASUS', 20.43, (190, -170)),
        ((500, 3761.0), 'JUNE 1941 · GERMANY INVADES', 41.28, (-350, -170)),
        ((500, 5393.0), 'CASE BLUE · DRIVE TO THE VOLGA', 53.88, (-350, -170)),
        ((1450, 5865.0), 'FRIEDRICH PAULUS', 65.87, (190, 250)),
        ((1450, 4855.0), 'HALF A MILLION · THIRTY MILES', 82.47, (-414.5, 18)),
        ((1450, 3185.0), 'THE LUFTWAFFE · RICHTHOFEN', 97.61, (190, 250)),
        ((1450, 1363.0), '40,000 CIVILIANS', 114.18, (-350, -350)),
        ((2400, 1299.0), 'VASILY CHUIKOV · 62ND ARMY', 126.84, (190, -170)),
        ((2400, 2972.0), 'HUG THE ENEMY', 142.33, (190, -170)),
        ((2400, 4523.0), 'MAMAYEV KURGAN · 13 SEPTEMBER', 158.70, (-350, 120)),
        ((2400, 5862.0), 'THE STATION · FIVE TIMES', 176.83, (190, 250)),
        ((3350, 4295.0), '13TH GUARDS · ACROSS THE VOLGA', 194.16, (-350, 250)),
        ((3350, 3864.0), 'THE MEN WHO FILMED IT', 211.27, (-350, -350)),
        ((3350, 2579.0), 'THE GRAIN ELEVATOR', 233.46, (-350, -350)),
        ((3350, 1991.0), "PAVLOV'S HOUSE · 58 DAYS", 243.46, (-350, 120)),
        ((4300, 891.0), 'RED OCTOBER · BARRIKADY', 257.08, (-350, -170)),
        ((4300, 2043.0), 'VASILY ZAITSEV · THE SNIPER', 270.45, (-350, -170)),
        ((4550, 3578.0), 'ORDER 227 · NOT ONE STEP BACK', 283.98, (-350, -170)),
        ((4300, 4685.0), 'ACROSS THE RIVER AT NIGHT', 298.90, (190, -170)),
        ((5250, 5865.0), 'NINETY PERCENT', 316.67, (190, -170)),
        ((5250, 4636.0), 'ZHUKOV · VASILEVSKY · URANUS', 333.84, (40, -35)),
        ((5250, 2953.0), '19 NOVEMBER · KALACH', 348.55, (40, -35)),
        ((5250, 2106.0), 'THE RING · 300,000 MEN', 361.94, (-318.0, 18)),
        ((5300, 1131.0), 'GORING · 500 TONS A DAY', 378.13, (190, -170)),
        ((6500, 1416.0), 'MANSTEIN · THE RELIEF', 394.97, (-350, -170)),
        ((6200, 2520.0), 'THIRTY BELOW ZERO', 408.65, (190, -170)),
        ((6200, 3713.0), 'OPERATION RING · 10 JANUARY', 429.26, (-350, -350)),
        ((6200, 4668.0), 'PAULUS RADIOED HITLER', 440.33, (190, 80)),
        ((6200, 5485.0), 'FIELD MARSHAL · 30 JANUARY', 459.36, (-350, -350)),
        ((7150, 5555.0), 'THE UNIVERMAG · 31 JANUARY', 472.40, (-350, -350)),
        ((7150, 4303.0), 'STRECKER · 2 FEBRUARY 1943', 491.87, (-350, -350)),
        ((7150, 2342.0), '91,000 TAKEN · 6,000 CAME HOME', 504.15, (-350, -170)),
        ((7150, 1686.0), 'AROUND TWO MILLION', 520.10, (-350, 80)),
        ((8100, 815.0), 'THE TURNING POINT', 539.99, (190, -170)),
        ((8100, 1813.0), '1961 · VOLGOGRAD', 552.42, (-350, 120)),
        ((8100, 3201.0), 'STILL STANDS', 567.47, (190, -170)),
        ((8100, 5197.0), 'A CITY THAT REFUSED TO FALL', 587.63, (-350, -350)),
        ((9050, 5865.0), 'THE LAST TEN PERCENT', 595.14, (190, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 743.0), (500, 1401.0), 7.61, 1.0, 'spoke'), ((500, 743.0), (500, 2101.0), 20.43, 1.0, 'spoke'), ((500, 743.0), (500, 3421.0), 41.28, 1.0, 'spoke'), ((500, 743.0), (500, 4032.0), 42.98, 1.0, 'spoke'), ((500, 743.0), (500, 5073.0), 53.88, 1.0, 'spoke'), ((500, 743.0), (1450, 5525.0), 65.87, 1.0, 'spoke'), ((500, 743.0), (1450, 4530.5), 82.47, 1.0, 'spoke'), ((500, 743.0), (1450, 3550.0), 90.34, 1.0, 'spoke'), ((500, 743.0), (1450, 2912.0), 97.61, 1.0, 'spoke'), ((500, 743.0), (1450, 2321.5), 99.74, 1.0, 'spoke'), ((500, 743.0), (1450, 1305.0), 114.18, 1.0, 'spoke'), ((500, 743.0), (2400, 458.0), 117.42, 1.0, 'spoke'), ((500, 743.0), (2400, 1045.0), 126.84, 1.0, 'spoke'), ((500, 743.0), (2400, 1904.5), 137.13, 1.0, 'spoke'), ((500, 743.0), (2400, 2660.0), 142.33, 1.0, 'spoke'), ((500, 743.0), (2400, 3450.5), 152.13, 1.0, 'spoke'), ((2400, 4215.0), (3350, 1700.5), 158.7, 1.0, 'spoke'), ((2400, 4877.0), (3350, 1700.5), 161.01, 1.0, 'spoke'), ((2400, 5546.5), (3350, 1700.5), 176.83, 1.0, 'spoke'), ((3350, 4905.0), (3350, 1700.5), 194.16, 1.0, 'spoke'), ((3350, 4267.0), (3350, 1700.5), 195.76, 1.0, 'spoke'), ((3350, 3524.0), (3350, 1700.5), 211.27, 1.0, 'spoke'), ((3350, 2345.0), (3350, 1700.5), 233.46, 1.0, 'spoke'), ((3350, 1700.5), (4300, 588.0), 257.08, 1.0, 'spoke'), ((3350, 1700.5), (4300, 1217.5), 260.64, 1.0, 'spoke'), ((3350, 1700.5), (4300, 1798.0), 270.45, 1.0, 'spoke'), ((3350, 1700.5), (4300, 2700.0), 273.0, 1.0, 'spoke'), ((3350, 1700.5), (4300, 3488.0), 283.98, 1.0, 'spoke'), ((3350, 1700.5), (4300, 4408.0), 298.9, 1.0, 'spoke'), ((5250, 5565.5), (5250, 1766.0), 316.67, 1.0, 'spoke'), ((5250, 4619.5), (5250, 1766.0), 333.84, 1.0, 'spoke'), ((5250, 3943.0), (5250, 1766.0), 335.04, 1.0, 'spoke'), ((5250, 3005.0), (5250, 1766.0), 348.55, 1.0, 'spoke'), ((5250, 2379.0), (5250, 1766.0), 350.16, 1.0, 'spoke'), ((5250, 1766.0), (5250, 791.0), 378.13, 1.0, 'spoke'), ((5250, 1766.0), (6200, 420.5), 379.68, 1.0, 'spoke'), ((5250, 1766.0), (6200, 1376.0), 394.97, 1.0, 'spoke'), ((5250, 1766.0), (6200, 2283.0), 408.65, 1.0, 'spoke'), ((5250, 1766.0), (6200, 3436.5), 429.26, 1.0, 'spoke'), ((5250, 1766.0), (6200, 4355.5), 440.33, 1.0, 'spoke'), ((5250, 1766.0), (6200, 5276.5), 459.36, 1.0, 'spoke'), ((7150, 5258.5), (8100, 2173.0), 472.4, 1.0, 'spoke'), ((7150, 4632.5), (8100, 2173.0), 475.52, 1.0, 'spoke'), ((7150, 3988.0), (8100, 2173.0), 491.87, 1.0, 'spoke'), ((7150, 3007.5), (8100, 2173.0), 493.45, 1.0, 'spoke'), ((7150, 2024.0), (8100, 2173.0), 504.15, 1.0, 'spoke'), ((7150, 1346.0), (8100, 2173.0), 520.1, 1.0, 'spoke'), ((8100, 475.0), (8100, 2173.0), 539.99, 1.0, 'spoke'), ((8100, 1479.0), (8100, 2173.0), 552.42, 1.0, 'spoke'), ((8100, 2173.0), (8100, 2867.0), 567.47, 1.0, 'spoke'), ((8100, 2173.0), (8100, 3865.0), 573.24, 1.0, 'spoke'), ((8100, 2173.0), (8100, 4863.0), 587.63, 1.0, 'spoke'), ((8100, 2173.0), (9050, 5525.0), 595.14, 1.0, 'spoke'), ((8100, 2173.0), (9050, 4211.0), 609.04, 1.0, 'spoke'), ((500, 743.0), (3350, 1700.5), 242.46, 1.0, 'rail'), ((3350, 1700.5), (5250, 1766.0), 360.94, 1.0, 'rail'), ((5250, 1766.0), (8100, 2173.0), 553.56, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 3421.0), 185, 217, 41.28, 0.8), ((1450, 5525.0), 147, 217, 65.87, 0.8), ((1450, 3550.0), 163, 217, 90.34, 0.8), ((2400, 1904.5), 283, 200, 137.13, 0.8), ((2400, 4877.0), 283, 213, 161.01, 0.8), ((3350, 4905.0), 204, 217, 194.16, 0.8), ((3350, 4267.0), 283, 175, 195.76, 0.8), ((3350, 2345.0), 283, 213, 233.46, 0.8), ((3350, 1700.5), 283, 184, 243.46, 0.8), ((4300, 2700.0), 227, 217, 273.0, 0.8), ((5250, 4619.5), 283, 201, 333.84, 0.8), ((5250, 3943.0), 163, 217, 335.04, 0.8), ((5250, 1766.0), 250, 217, 361.94, 0.8), ((5250, 791.0), 156, 217, 378.13, 0.8), ((6200, 1376.0), 161, 217, 394.97, 0.8), ((7150, 5258.5), 283, 188, 472.4, 0.8), ((7150, 3988.0), 283, 200, 491.87, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((1231.0, 770.3), (1461.2, 770.3), 117.42, 0.5), ((5031.0, 1247.9), (5209.1, 1247.9), 362.61, 0.5), ((6931.0, 2448.9), (7125.2, 2448.9), 502.49, 0.5), ((6931.0, 835.6), (7109.1, 835.6), 525.87, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE DRIVE", "THE DRIVE · 1941–1942"),
                 (156.55, 159.55, "THE CITY", "THE CITY · SEPTEMBER 1942"),
                 (314.68, 317.68, "THE RING", "THE RING · NOVEMBER 1942"),
                 (469.39, 472.39, "THE END", "THE END · JANUARY–FEBRUARY 1943")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('1942', 1.3, 3.2, 'TR'), ('1941', 36.05, 3.2, 'TR'), ('1942', 40.35, 3.2, 'TR'), ('1943', 494.05, 3.2, 'TR'), ('1961', 549.56, 3.2, 'TR')]
TITLE_T = 616.96

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 616.96.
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
            # (Stalingrad) per-card position (gate h): 'TC' top-centre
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
        # TITLE DIM (Stalingrad fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Stalingrad fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Stalingrad fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THE BLOODIEST BATTLE", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "IN HISTORY", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "TWO MILLION MEN, ONE CITY", font(SERIF, 96), RED+(al,))
        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-621.31)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE DRIVE: board (photos + papers only, 10800x6000) ----
    add(make_paper([('23 AUGUST 1942', 27), ('THE SKY TURNED BLACK', 24)], 510, 260), 500, 280.0, 2, 0.74)
    add(make_card(IMG["ruins_bombing"], 850), 500, 743.0, -2, 0.74)
    add(make_card(IMG["ruins_city"], 430), 500, 1401.0, -2, 7.61)
    # ---- CH 3 ----
    add(make_card(IMG["map_stalingrad_1942"], 689), 500, 2101.0, 2, 20.43)
    add(make_paper([('THE OIL OF', 27), ('THE CAUCASUS', 27)], 510, 260), 500, 2606.0, 2, 21.99)
    add(make_paper([('JUNE 1941', 31), ('GERMANY INVADES', 27)], 510, 260), 500, 2916.0, 2, 35.70)
    add(make_card(IMG["hitler_portrait"], 555), 500, 3421.0, -2, 41.28)
    add(make_card(IMG["soviet_infantry_march"], 850), 500, 4032.0, -2, 42.98)
    add(make_paper([('CASE BLUE', 31), ('DRIVE TO THE VOLGA', 24)], 510, 260), 500, 4628.0, 2, 51.60)
    add(make_card(IMG["stalingrad_map_1942"], 850), 500, 5073.0, 2, 53.88)
    add(make_card(IMG["paulus_portrait"], 440), 1450, 5525.0, -2, 65.87)
    add(make_paper([('250,000 MEN', 27), ('500 TANKS', 27)], 510, 260), 1450, 5020.0, 2, 78.38)
    add(make_card(IMG["stalingrad_mitte_map"], 850), 1450, 4530.5, 2, 82.47)
    add(make_paper([('HALF A MILLION', 24), ('THIRTY MILES', 27)], 510, 260), 1450, 4041.0, 2, 82.88)
    add(make_card(IMG["stalin_portrait"], 488), 1450, 3550.0, 2, 90.34)
    add(make_card(IMG["german_advance"], 850), 1450, 2912.0, -2, 97.61)
    add(make_card(IMG["german_gun"], 850), 1450, 2321.5, -2, 99.74)
    # ---- CH 1 ----
    add(make_paper([('23 AUGUST', 31), ('HUNDREDS OF BOMBERS', 24)], 510, 260), 1450, 1778.0, 2, 101.94)
    add(make_card(IMG["refugees"], 850), 1450, 1305.0, 2, 114.18)
    add(make_paper([('40,000 CIVILIANS', 24), ('MOST OFTEN GIVEN', 24)], 510, 260), 1450, 832.0, 2, 117.42)
    add(make_card(IMG["mosru_ruins"], 850), 2400, 458.0, 2, 117.42)
    add(make_card(IMG["soviet_ppsh"], 850), 2400, 1045.0, -2, 126.84)
    add(make_paper([('62ND ARMY', 31), ('HOLD IT OR DIE', 27)], 510, 260), 2400, 1470.0, 2, 134.21)
    add(make_card(IMG["chuikov_photo"], 850), 2400, 1904.5, -2, 137.13)
    # ---- CH 4 ----
    add(make_card(IMG["chuikov_command"], 850), 2400, 2660.0, 2, 142.33)
    add(make_paper([('HUG THE ENEMY', 27), ('WAR OF THE RATS', 27)], 510, 260), 2400, 3162.0, 2, 150.55)
    add(make_card(IMG["soviet_attack_house"], 850), 2400, 3450.5, 2, 152.13)
    add(make_paper([('13 SEPTEMBER', 27), ('MAMAYEV KURGAN', 27)], 510, 260), 2400, 3742.0, 2, 156.71)
    add(make_card(IMG["street_t34"], 850), 2400, 4215.0, -2, 158.70)
    add(make_card(IMG["mamayev_hill2"], 850), 2400, 4877.0, -2, 161.01)
    add(make_card(IMG["station_ruins"], 850), 2400, 5546.5, 2, 176.83)
    add(make_paper([('FIVE TIMES', 31), ('IN ONE MORNING', 27)], 510, 260), 3350, 5720.0, 2, 177.93)
    add(make_paper([('14 SEPTEMBER', 27), ('13TH GUARDS DIVISION', 24)], 510, 260), 3350, 5410.0, 2, 193.03)
    add(make_card(IMG["rodimtsev_photo"], 613), 3350, 4905.0, -2, 194.16)
    add(make_card(IMG["volga_mines"], 850), 3350, 4267.0, -2, 195.76)
    add(make_card(IMG["street_fight"], 426), 3350, 3524.0, 2, 211.27)
    add(make_paper([('THE MEN WHO', 27), ('FILMED IT', 31)], 510, 260), 3350, 3064.0, 2, 212.89)
    add(make_paper([('GRAIN ELEVATOR', 27), ('HELD FOR DAYS', 27)], 510, 260), 3350, 2799.0, 2, 233.46)
    add(make_card(IMG["grain_elevator"], 850), 3350, 2345.0, -2, 233.46)
    # ---- CH 2 ----
    add(make_card(IMG["pavlov_house"], 850), 3350, 1700.5, 2, 243.46)
    add(make_paper([('58 DAYS', 31), ("PAVLOV'S HOUSE", 27)], 510, 260), 3350, 1215.0, 2, 248.49)
    add(make_paper([('RED OCTOBER', 27), ('BARRIKADY', 27), ('TRACTOR WORKS', 24)], 510, 260), 3350, 905.0, 2, 257.08)
    add(make_card(IMG["red_october"], 850), 4300, 588.0, -2, 257.08)
    add(make_card(IMG["tractor_factory"], 850), 4300, 1217.5, -2, 260.64)
    add(make_card(IMG["zaitsev_team"], 850), 4300, 1798.0, 2, 270.45)
    # ---- CH 5 ----
    add(make_paper([('VASILY ZAITSEV', 27), ('THE SNIPER', 31)], 510, 260), 4300, 2220.0, 2, 273.00)
    add(make_card(IMG["zaitsev_portrait"], 681), 4300, 2700.0, 2, 273.00)
    add(make_card(IMG["stalin_full"], 412), 4300, 3488.0, -2, 283.98)
    add(make_paper([('ORDER 227', 31), ('NOT ONE STEP BACK', 24)], 510, 260), 4300, 3948.0, 2, 285.92)
    add(make_card(IMG["zaitsev_volga"], 850), 4300, 4408.0, 2, 298.90)
    add(make_paper([('LESS THAN A DAY', 24), ('STILL THEY CAME', 27)], 510, 260), 4300, 4868.0, 2, 310.02)
    add(make_paper([('NINETY PERCENT', 27), ('40,000 MEN LOST', 24)], 510, 260), 4300, 5137.0, 2, 316.67)
    add(make_card(IMG["ruins_redoctober"], 850), 5250, 5565.5, -2, 316.67)
    add(make_paper([('A MILLION MEN', 27), ('OPERATION URANUS', 24)], 510, 260), 5250, 5101.0, 2, 331.77)
    add(make_card(IMG["zhukov_portrait"], 850), 5250, 4619.5, 2, 333.84)
    add(make_card(IMG["vasilevsky4"], 490), 5250, 3943.0, 2, 335.04)
    add(make_paper([('19 NOVEMBER', 31), ('KALACH · 23 NOV', 27)], 510, 260), 5250, 3458.0, 2, 345.77)
    add(make_card(IMG["katyusha"], 850), 5250, 3005.0, -2, 348.55)
    add(make_card(IMG["romanian_soldiers"], 850), 5250, 2379.0, -2, 350.16)
    # ---- CH 2 ----
    add(make_card(IMG["encirclement_map"], 750), 5250, 1766.0, 2, 361.94)
    add(make_paper([('300,000 MEN', 27), ('37 BY 28 MILES', 24)], 510, 260), 5250, 1306.0, 2, 362.61)
    add(make_card(IMG["goring_portrait"], 468), 5250, 791.0, -2, 378.13)
    add(make_card(IMG["ju52"], 850), 6200, 420.5, -2, 379.68)
    add(make_paper([('500 TONS A DAY', 24), ('BARELY 100', 31)], 510, 260), 6200, 871.0, 2, 380.58)
    add(make_card(IMG["manstein_portrait"], 483), 6200, 1376.0, 2, 394.97)
    add(make_paper([('30 MILES', 31), ('23 DECEMBER', 27)], 510, 260), 6200, 1881.0, 2, 398.75)
    # ---- CH 5 ----
    add(make_card(IMG["t34_uranus"], 850), 6200, 2283.0, -2, 408.65)
    add(make_paper([('THIRTY BELOW', 27), ('100 GRAMS A DAY', 24)], 510, 260), 6200, 2685.0, 2, 411.34)
    add(make_paper([('10 JANUARY', 31), ('OPERATION RING', 27)], 510, 260), 6200, 2995.0, 2, 425.13)
    add(make_card(IMG["uranus_map"], 850), 6200, 3436.5, 2, 429.26)
    add(make_paper([('24 JANUARY', 31), ('18,000 WOUNDED', 24)], 510, 260), 6200, 3878.0, 2, 439.44)
    add(make_card(IMG["paulus_mh5646"], 850), 6200, 4355.5, -2, 440.33)
    add(make_paper([('30 JANUARY', 31), ('FIELD MARSHAL', 27)], 510, 260), 6200, 4833.0, 2, 455.34)
    add(make_card(IMG["hitler_hq"], 850), 6200, 5276.5, 2, 459.36)
    add(make_paper([('31 JANUARY', 31), ('UNIVERMAG BASEMENT', 24)], 510, 260), 7150, 5720.0, 2, 469.56)
    add(make_card(IMG["univermag_square"], 850), 7150, 5258.5, -2, 472.40)
    add(make_card(IMG["paulus_capture"], 850), 7150, 4632.5, -2, 475.52)
    add(make_card(IMG["strecker_generals"], 850), 7150, 3988.0, 2, 491.87)
    add(make_paper([('2 FEBRUARY 1943', 24), ('THE BATTLE IS OVER', 24)], 510, 260), 7150, 3508.0, 2, 492.99)
    add(make_card(IMG["paulus_surrender"], 850), 7150, 3007.5, 2, 493.45)
    add(make_paper([('91,000 TAKEN', 27), ('6,000 CAME HOME', 24)], 510, 260), 7150, 2507.0, 2, 502.49)
    add(make_card(IMG["pows_march"], 850), 7150, 2024.0, -2, 504.15)
    # ---- CH 2 ----
    add(make_card(IMG["civilians_monument"], 488), 7150, 1346.0, 2, 520.10)
    add(make_paper([('AROUND', 31), ('TWO MILLION', 27)], 510, 260), 7150, 841.0, 2, 525.87)
    add(make_paper([('A QUARTER OF', 27), ('THE WHOLE ARMY', 27)], 510, 260), 7150, 531.0, 2, 533.98)
    add(make_card(IMG["eastern_front_map"], 848), 8100, 475.0, -2, 539.99)
    add(make_paper([('1961', 31), ('RENAMED VOLGOGRAD', 24)], 510, 260), 8100, 980.0, 2, 549.91)
    add(make_card(IMG["mamayev_hill"], 850), 8100, 1479.0, 2, 552.42)
    # ---- CH 5 ----
    add(make_card(IMG["motherland_okn"], 484), 8100, 2173.0, 2, 554.56)
    add(make_card(IMG["pavlov_house_modern"], 850), 8100, 2867.0, -2, 567.47)
    add(make_paper([('STILL STANDS', 27), ('BRICK BY BRICK', 27)], 510, 260), 8100, 3366.0, 2, 568.39)
    add(make_card(IMG["gerhardt_mill"], 850), 8100, 3865.0, -2, 573.24)
    add(make_paper([('A CITY THAT', 27), ('REFUSED TO FALL', 24)], 510, 260), 8100, 4364.0, 2, 586.12)
    add(make_card(IMG["uranus_deception"], 850), 8100, 4863.0, 2, 587.63)
    add(make_card(IMG["volga_basins_map"], 682), 9050, 5525.0, -2, 595.14)
    add(make_paper([('NINETY PERCENT', 27), ('THE LAST TEN', 27)], 510, 260), 9050, 5020.0, 2, 597.39)
    add(make_paper([('THE RIVER', 31), ('IN WINTER', 27)], 510, 260), 9050, 4710.0, 2, 607.78)
    add(make_card(IMG["volga_river"], 850), 9050, 4211.0, 2, 609.04)
    # 3 KILLED stamps on place photos (mosru_ruins, pows_march, civilians_monument), never bodies — see STAMPS.
    # (Stalingrad: three stamps for the dead — the bombing, the camps, the toll.)
    return [
            (make_stamp("KILLED"), (2400, 458.0), -12, 117.42, None),
            (make_stamp("KILLED"), (7150, 2024.0), -12, 514.43, None),
            (make_stamp("KILLED"), (7150, 1346.0), -12, 520.10, None),
           ]

SHAKE_TIMES = (117.42, 514.43, 520.1)  # 3 KILLED stamps (Stalingrad)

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
        # (Stalingrad) NO RGB split on stamp slams (positional shake only).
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
