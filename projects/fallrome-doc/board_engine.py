"""Fall of Rome — board engine (video #14b of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: the cross of light before
the Milvian Bridge is TRADITION ("is said to have seen"), never fact;
Zosimus's 30,000 deserters is an ancient claim, attributed; the Rescript
of Honorius abandoning Britain is DISPUTED; Leo meeting Attila on the
Mincio is TRADITION; Attila's wedding-night death is "so the story goes";
Procopius's 1,113 ships is doubted by modern historians; the treason
charge against Stilicho is DISPUTED. Population and army figures are
estimates. 476 is the history-books' date — the East survived another
thousand years.

Stamps: 4 KILLED stamps on place photos only (edirne_rivers L18,
st_peters L25, aquileia_port L30, tiber L32); no bodies, no gore — ever.
Marks: no red X (no disputed claim needs one); four red underlines on the
big spoken sums (L4 "TWENTY SIX MEN"; L18 "TWO THIRDS"; L24 "FIVE THOUSAND
POUNDS"; L32 "FOURTEEN DAYS").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (662.81 s, 19,884 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 657.81, reveal zoom-out at 648.89.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    aetius_woodcut="aetius_woodcut.jpg",
    alaric_athens="alaric_athens.jpg",
    antioch="antioch.jpg",
    aquila="aquila.jpg",
    aquileia_port="aquileia_port.jpg",
    arch_constantine="arch_constantine.jpg",
    aurelian_walls="aurelian_walls.jpg",
    baptistry_neon="baptistry_neon.jpg",
    bosphorus="bosphorus.jpg",
    bospor_jewellery="bospor_jewellery.jpg",
    carthage_baths="carthage_baths.jpg",
    carthage_house="carthage_house.jpg",
    castel_dell_ovo="castel_dell_ovo.jpg",
    chalons_postcard="chalons_postcard.jpg",
    colosseum="colosseum.jpg",
    colosseum_day="colosseum_day.jpg",
    constantine_head="constantine_head.jpg",
    constantine_vision="constantine_vision.jpg",
    curia="curia.jpg",
    curia_2="curia_2.jpg",
    danube="danube.jpg",
    denarius_caracalla="denarius_caracalla.jpg",
    diocletian_palace="diocletian_palace.jpg",
    edirne_rivers="edirne_rivers.jpg",
    empire_map="empire_map.png",
    galla_mosaic="galla_mosaic.jpg",
    guarrazar="guarrazar.jpg",
    hadrians_wall="hadrians_wall.jpg",
    hagia_sophia="hagia_sophia.jpg",
    hagia_sophia_2="hagia_sophia_2.jpg",
    legionary="legionary.jpg",
    legionary_2="legionary_2.jpg",
    milvian_bridge="milvian_bridge.jpg",
    mincio="mincio.jpg",
    missorium="missorium.jpg",
    odoacer_coin="odoacer_coin.png",
    ostia_2="ostia_2.jpg",
    palmyra_bel="palmyra_bel.jpg",
    piacenza="piacenza.jpg",
    porta_salaria="porta_salaria.jpg",
    ravenna_city="ravenna_city.jpg",
    romulus_coin="romulus_coin.jpg",
    san_vitale_lamb="san_vitale_lamb.jpg",
    shapur_relief="shapur_relief.jpg",
    solidus="solidus.jpg",
    solidus_2="solidus_2.jpg",
    split_palace="split_palace.jpg",
    st_peters="st_peters.jpg",
    stilicho_diptych="stilicho_diptych.jpg",
    sylvestre="sylvestre.jpg",
    tabula="tabula.png",
    tetrarchs_detail="tetrarchs_detail.jpg",
    theodosian_walls_2="theodosian_walls_2.jpg",
    thrace_plain="thrace_plain.jpg",
    tiber="tiber.jpg",
    trajan_column="trajan_column.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "colosseum.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "colosseum.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 662.81  # 19,884 frames; voice 662.81, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 644.16  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# The maps are photo cards (L3 empire, L18 Edirne rivers, L39 Tabula). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# The maps are photo cards (L3 empire, L18 Edirne rivers, L39 Tabula), not a pasted map.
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
    # Maps are photo cards (L3 empire, L18 Edirne rivers, L39 Tabula), not a pasted map.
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
     (0.00, 500, 674.5, 0.75, -2),
     (4.70, 500, 829.5, 1.10, -2),
     (7.20, 500.0, 221.8, 0.68, 2),
     (11.70, 500, 829.5, 1.18, 3),
     (15.14, 500.0, 876.9, 1.02, 0.5),
     (18.59, 500.0, 924.2, 1.10, -2),
     (19.55, 500, 1789.6, 1.00, -2),
     (22.05, 500.0, 1236.9, 0.63, 2),
     (26.55, 500, 1789.6, 1.08, 3),
     (30.72, 500.0, 1830.2, 0.95, 2.5),
     (34.88, 500.0, 1766.5, 1.18, 2),
     (35.22, 500, 1789.6, 1.08, -2),
     (35.55, 500, 2336.0, 1.10, -2),
     (36.80, 500.0, 2596.4, 0.84, 0),
     (38.05, 500.0, 2646.2, 0.68, -3),
     (48.69, 500, 3323.6, 1.08, 2),
     (50.50, 500, 2650.0, 1.05, -2),
     (51.52, 500, 3323.6, 1.05, 2),
     (54.35, 500.0, 4024.0, 1.00, -2),
     (55.60, 500.0, 4145.7, 0.72, 0),
     (56.85, 500.0, 4307.8, 0.68, 2),
     (60.69, 500.0, 4217.6, 0.63, -0.5),
     (62.61, 560.0, 4187.9, 0.62, 0),
     (64.53, 500.0, 4158.1, 0.68, -3),
     (66.03, 500.0, 4233.3, 0.70, 0),
     (67.53, 500, 4333.6, 1.00, 3),
     (71.16, 500, 5259.0, 1.18, -2),
     (74.27, 500.0, 5526.6, 0.68, -3),
     (78.77, 500, 5259.0, 1.18, -2),
     (80.53, 1450, 5869.5, 1.18, 2),
     (84.19, 1492.9, 5653.5, 0.97, 2.0),
     (84.50, 500, 5259.0, 1.05, 2),
     (86.03, 1471.4, 5677.7, 1.01, 0),
     (87.50, 500, 5259.0, 1.05, -3),
     (87.86, 1450.0, 5792.2, 1.18, 2),
     (92.95, 1450.0, 4708.9, 0.59, -3),
     (97.45, 1450, 5437.5, 1.18, -2),
     (111.28, 1450, 4505.5, 1.05, 2),
     (115.58, 1450.0, 3952.7, 0.68, -3),
     (120.08, 1450, 4505.5, 1.13, -2),
     (129.53, 1450, 3262.0, 1.10, 2),
     (130.78, 1353.1, 3287.9, 0.81, 0),
     (132.03, 1450.0, 3313.8, 0.68, -3),
     (134.28, 1357.8, 3287.9, 0.75, 0),
     (135.41, 1341.7, 3274.9, 0.82, 0),
     (136.53, 1450, 3262.0, 1.02, -2),
     (142.82, 1450, 2356.6, 1.08, 2),
     (144.07, 1192.8, 2320.3, 0.81, 0),
     (145.32, 1450.0, 2146.1, 0.63, 3),
     (146.12, 1450, 1656.6, 1.08, -3),
     (146.82, 1450.0, 1631.0, 1.08, -2),
     (149.82, 1450, 2356.6, 1.08, 2),
     (154.14, 1450.0, 1388.4, 1.18, -3),
     (158.00, 1450.0, 358.8, 0.68, 3),
     (160.34, 1127.7, 779.3, 0.84, 0),
     (162.68, 1450.0, 1388.5, 1.18, 2),
     (172.94, 1925.0, 750.0, 0.90, -3),
     (174.71, 2400.0, 1528.4, 1.18, -3),
     (177.21, 2400.0, 653.9, 0.68, -2),
     (179.49, 2400, 1857.6, 1.08, 3),
     (197.99, 2400, 2867.6, 1.08, -3),
     (200.49, 2400.0, 1832.0, 1.20, 3),
     (205.55, 2400, 3809.5, 1.10, 2),
     (208.05, 2400.0, 3182.0, 0.63, 3),
     (209.30, 2400, 4342.5, 1.18, -3),
     (210.79, 2392.2, 3911.6, 0.68, -2),
     (212.29, 2289.3, 3726.4, 1.18, 0),
     (213.79, 2400.0, 3701.8, 1.18, 2),
     (221.80, 2400, 5160.2, 1.08, -3),
     (224.30, 2400.0, 6257.0, 0.63, 3),
     (228.80, 2400, 5253.6, 1.08, 2),
     (231.29, 3350, 5688.0, 1.10, -3),
     (236.31, 3350.0, 5060.8, 0.63, -2),
     (237.95, 3350, 4762.4, 1.18, 3),
     (242.50, 3350, 5688.0, 1.05, 3),
     (252.00, 3350, 3818.6, 1.08, -3),
     (253.25, 3064.5, 3818.3, 0.72, 0),
     (254.50, 3350.0, 3818.1, 0.68, -2),
     (258.43, 3350, 3118.6, 1.08, 3),
     (259.00, 3350.0, 3118.6, 1.08, -3),
     (266.27, 3350.0, 2414.5, 1.05, 3),
     (269.48, 3350.0, 1865.0, 0.68, -2),
     (273.98, 3350, 2430.5, 1.15, -3),
     (284.03, 3350, 1155.1, 1.08, 3),
     (285.28, 3122.2, 1405.2, 0.70, 0),
     (286.53, 3350.0, 1200.0, 1.05, -2),
     (288.54, 3350, 1140.5, 1.05, 2),
     (290.75, 3350.0, 545.6, 1.18, 3),
     (291.55, 3350.0, 1447.2, 0.68, 2),
     (293.05, 3083.4, 1412.6, 0.72, 0),
     (294.55, 3350, 1155.1, 1.08, -3),
     (301.09, 4300, 611.9, 1.10, 3),
     (307.46, 4608.9, 738.7, 0.78, 0.5),
     (309.05, 4300.4, 776.1, 0.65, 0),
     (310.64, 4274.7, 813.5, 0.61, 0),
     (312.24, 4287.4, 996.2, 0.56, 0),
     (313.83, 4300.0, 888.4, 0.59, -2),
     (315.49, 4300, 1618.6, 1.08, 2),
     (319.64, 4611.8, 2191.6, 0.78, 2.5),
     (320.68, 4274.9, 1900.8, 0.66, 0),
     (321.72, 3350.0, 2414.5, 1.05, 0),
     (323.79, 4300.0, 1896.0, 0.68, 3),
     (325.26, 4300, 2559.5, 1.10, -3),
     (327.76, 4300.0, 2605.6, 1.10, -2),
     (328.48, 4300.0, 1882.6, 0.63, -2),
     (337.28, 4300, 3551.6, 1.08, 2),
     (338.77, 4150.4, 3605.6, 0.88, 0),
     (340.26, 4233.2, 3659.6, 0.81, 0),
     (343.25, 4300.0, 3767.6, 0.68, -3),
     (349.29, 4300, 4561.6, 1.08, -2),
     (353.23, 4900.0, 4687.5, 0.78, 0.0),
     (357.17, 4900.0, 4711.8, 0.63, 2),
     (358.58, 4300.0, 4626.7, 0.62, 0),
     (359.98, 4300.0, 4438.5, 0.68, -3),
     (361.48, 4031.2, 4710.1, 0.81, 0),
     (362.98, 4300.0, 4251.9, 1.08, 3),
     (366.10, 4049.5, 4708.9, 0.84, 2.5),
     (367.66, 4075.5, 4730.5, 0.77, 0),
     (369.22, 4566.5, 5125.6, 0.80, 2),
     (369.88, 4300, 4561.6, 1.08, 2),
     (370.21, 4300, 4416.0, 1.05, -3),
     (370.54, 5276.8, 5673.9, 1.02, -2),
     (371.87, 5250, 4982.6, 1.08, 2),
     (373.04, 4797.7, 5657.0, 0.68, -3),
     (393.37, 5750.0, 3634.2, 1.02, -2),
     (395.89, 5250.0, 3358.1, 1.18, -3),
     (397.60, 5250, 2742.0, 1.05, -3),
     (398.60, 5250, 2742.0, 1.10, -3),
     (399.85, 4988.7, 2727.4, 0.81, 0),
     (401.10, 5250.0, 2901.6, 0.63, -2),
     (402.92, 5250, 1860.6, 1.08, 3),
     (412.25, 5250, 850.6, 1.08, -3),
     (414.75, 5250.0, 1529.6, 0.68, 3),
     (419.50, 5200.0, 592.4, 0.63, 0.5),
     (423.44, 5725, 492.5, 0.86, 3),
     (424.24, 5250.0, 616.0, 0.68, -2),
     (425.74, 4981.2, 766.1, 0.81, 0),
     (427.24, 5250, 777.7, 1.08, 2),
     (433.04, 6200, 863.5, 1.10, -3),
     (434.08, 5890.3, 771.9, 0.77, 0),
     (435.12, 5946.8, 796.3, 0.75, 0),
     (437.20, 6200.0, 858.0, 0.68, -2),
     (438.55, 6200, 1790.5, 1.18, 3),
     (439.05, 6200.0, 1790.5, 1.05, 2),
     (445.99, 6200, 2784.6, 1.08, -3),
     (448.49, 6200.0, 2164.5, 0.63, 3),
     (452.99, 6200, 2784.6, 1.08, 2),
     (461.23, 6200, 3391.5, 1.10, -3),
     (463.33, 5951.2, 3989.4, 0.84, 0),
     (464.38, 6075.6, 3696.0, 0.57, 0),
     (465.42, 6200.0, 3654.0, 0.59, -2),
     (468.59, 6200, 4359.6, 1.08, 3),
     (470.21, 6200.0, 4348.2, 1.06, 0),
     (471.83, 6200.0, 4336.6, 1.18, 3),
     (472.63, 6200.0, 3700.6, 0.63, 2),
     (482.44, 6200.0, 4711.6, 1.18, -3),
     (482.94, 6200, 5306.5, 1.05, 3),
     (486.82, 6230.0, 5306.5, 1.05, -2),
     (487.92, 5885.6, 5488.5, 0.84, 0),
     (489.03, 6200.0, 5675.5, 1.18, 0),
     (491.24, 6700.0, 6010.3, 0.68, 2),
     (491.68, 7150, 5376.5, 1.18, 3),
     (494.24, 6200, 5310.4, 1.18, -3),
     (496.30, 7150.0, 4079.2, 1.08, 3),
     (497.55, 7070.1, 4306.9, 0.72, 0),
     (498.80, 7150.0, 4146.3, 0.68, -2),
     (503.30, 7150, 4743.6, 1.08, -3),
     (512.55, 7150, 3733.6, 1.08, 3),
     (516.02, 7150.0, 2764.1, 0.68, -2),
     (516.32, 7150, 3708.0, 1.05, -2),
     (517.82, 7150.0, 3430.0, 1.05, 0),
     (519.62, 7150.0, 3105.5, 0.63, 2),
     (522.62, 7150, 3733.6, 1.08, -3),
     (533.77, 7150, 2416.9, 1.10, 3),
     (536.27, 7150.0, 1848.3, 0.68, 2),
     (537.40, 7150.0, 1970.9, 0.52, 0),
     (538.53, 7150.0, 2144.5, 0.55, -3),
     (543.79, 7150, 1121.5, 1.18, -2),
     (548.87, 8100.0, -43.8, 1.08, 3),
     (552.10, 8100.0, 898.0, 0.63, -2),
     (556.60, 8100.0, -43.8, 1.08, -3),
     (562.89, 8100, 2179.0, 1.18, 3),
     (565.39, 8100.0, 1299.0, 0.68, -2),
     (569.89, 8100, 1829.0, 1.18, -3),
     (574.50, 8100, 1829.0, 1.05, -2),
     (575.94, 8100, 2778.6, 1.08, 3),
     (578.44, 8100.0, 2246.8, 0.68, -2),
     (583.13, 8100, 2778.6, 1.08, -3),
     (595.50, 8100, 3977.0, 1.18, 3),
     (597.44, 8100, 4606.6, 1.08, -2),
     (598.00, 8100.0, 4581.0, 1.05, -3),
     (603.85, 8100, 5220.5, 1.18, 2),
     (613.87, 9050, 5686.4, 1.10, -2),
     (616.58, 9050.0, 5050.4, 0.59, 2),
     (620.87, 9050, 5686.4, 1.18, 3),
     (629.39, 9050, 4428.9, 1.03, -2),
     (631.89, 9050.0, 5318.1, 0.68, 2),
     (636.39, 9050, 4428.9, 1.11, 3),
     (644.16, 9050.0, 3767.5, 1.05, 2),
     (648.89, 5400, 3000, 0.18, 0),
     (653.18, 5400, 3000, 0.16, 0),
     (657.81, 5400, 3000, 0.18, 0),
     (662.81, 5400, 3000, 0.18, 0),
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
        ((500, 974.0), '476', 4.70, (190, 250)),
        ((750, 1734.0), 'HOW ROME DESTROYED ITSELF', 19.55, (-350, -170)),
        ((500, 2668.0), 'FIFTY MILLION PEOPLE', 35.55, (40, 40)),
        ((850, 4178.0), 'THE CRISIS · 235–284', 54.35, (-350, -170)),
        ((500, 5420.0), 'PLAGUE AND DEBASEMENT', 71.16, (190, -170)),
        ((1450, 5614.0), 'VALERIAN TAKEN ALIVE', 87.86, (-290.5, 18)),
        ((1450, 4691.0), 'THREE EMPIRES', 111.28, (190, 250)),
        ((1450, 3403.0), 'AURELIAN', 129.53, (190, 250)),
        ((1450, 2551.0), 'ONE MAN COULD NOT RULE IT', 142.82, (-350, 250)),
        ((1450, 1001.0), 'DIOCLETIAN · 284', 154.14, (190, 250)),
        ((2250, 1202.0), 'EAST AND WEST', 174.71, (190, 250)),
        ((2550, 3062.0), 'HE GAVE UP POWER', 197.99, (190, -170)),
        ((2700, 3687.0), 'THE MILVIAN BRIDGE · 312', 205.55, (-350, -170)),
        ((2650, 5198.0), 'CHRISTIANS COULD WORSHIP', 221.80, (-350, 40)),
        ((3350, 5915.0), 'CONSTANTINOPLE · 330', 231.29, (40, 40)),
        ((3350, 4013.0), 'THE WEST GREW POORER', 252.00, (-350, 250)),
        ((3100, 2863.0), 'THE GOTHS BEGGED TO COME IN', 266.27, (190, -170)),
        ((3350, 1186.0), 'ADRIANOPLE · 378', 284.03, (190, -170)),
        ((4300, 803.0), 'A NATION INSIDE THE EMPIRE', 301.09, (190, 250)),
        ((4300, 1813.0), 'THEODOSIUS · 395', 315.49, (190, -170)),
        ((4300, 3746.0), 'STILICHO', 337.28, (190, -170)),
        ((4300, 4756.0), 'HIS OWN GENERAL EXECUTED', 349.29, (190, 250)),
        ((5250, 5565.0), 'THIRTY THOUSAND DESERTED', 370.54, (190, -170)),
        ((5250, 3867.0), 'FIVE THOUSAND POUNDS OF GOLD', 393.37, (190, -170)),
        ((5250, 2859.0), 'ROME SACKED · 410', 398.60, (190, -170)),
        ((5250, 1045.0), 'THE CHURCHES WERE SPARED', 412.25, (190, -170)),
        ((6200, 1042.0), 'CARTHAGE TAKEN', 433.04, (190, 250)),
        ((6200, 2979.0), 'AETIUS', 445.99, (190, 250)),
        ((6200, 3544.0), 'ATTILA · 451', 461.23, (190, -170)),
        ((6200, 5489.0), 'AQUILEIA', 482.44, (190, -170)),
        ((7700, 4388.0), 'ATTILA DIED', 496.30, (-350, -170)),
        ((7450, 4228.0), 'THE VANDALS · 455', 512.55, (-350, -170)),
        ((7150, 2258.0), 'MORE THAN A THOUSAND SHIPS', 533.77, (190, -170)),
        ((8700, 215.0), 'RICIMER', 548.87, (-350, -170)),
        ((8400, 2263.0), 'JULIUS NEPOS', 562.89, (190, 250)),
        ((8400, 2973.0), 'AUGUSTULUS', 575.94, (190, 250)),
        ((8100, 4101.0), '476', 595.50, (190, 250)),
        ((9050, 6115.0), 'THE INSIGNIA SENT EAST', 613.87, (190, -170)),
        ((9050, 4618.0), 'THE EAST WENT ON', 629.39, (190, -170)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 709.5), (500, 1644.0), 19.55, 1.0, 'spoke'), ((500, 709.5), (500, 2566.0), 35.55, 1.0, 'spoke'), ((500, 709.5), (500, 3178.0), 48.69, 1.0, 'spoke'), ((500, 709.5), (500, 4188.0), 54.35, 1.0, 'spoke'), ((500, 709.5), (500, 5139.0), 71.16, 1.0, 'spoke'), ((500, 709.5), (1450, 5749.5), 80.53, 1.0, 'spoke'), ((500, 709.5), (1450, 5317.5), 87.86, 1.0, 'spoke'), ((500, 709.5), (1450, 4367.0), 111.28, 1.0, 'spoke'), ((500, 709.5), (1450, 3142.0), 129.53, 1.0, 'spoke'), ((500, 709.5), (1450, 2211.0), 142.82, 1.0, 'spoke'), ((500, 709.5), (1450, 1511.0), 146.12, 1.0, 'spoke'), ((1450, 910.0), (2400, 1053.5), 174.71, 1.0, 'spoke'), ((1450, 910.0), (2400, 1712.0), 179.49, 1.0, 'spoke'), ((1450, 910.0), (2400, 2722.0), 197.99, 1.0, 'spoke'), ((1450, 910.0), (2400, 3689.5), 205.55, 1.0, 'spoke'), ((1450, 910.0), (2400, 4222.5), 209.3, 1.0, 'spoke'), ((1450, 910.0), (2400, 5108.0), 221.8, 1.0, 'spoke'), ((1450, 910.0), (3350, 5568.0), 231.29, 1.0, 'spoke'), ((1450, 910.0), (3350, 4642.0), 237.95, 1.0, 'spoke'), ((1450, 910.0), (3350, 3673.0), 252.0, 1.0, 'spoke'), ((1450, 910.0), (3350, 2973.0), 258.43, 1.0, 'spoke'), ((1450, 910.0), (3350, 2294.5), 266.27, 1.0, 'spoke'), ((1450, 910.0), (3350, 1020.5), 284.03, 1.0, 'spoke'), ((1450, 910.0), (4300, 469.0), 301.09, 1.0, 'spoke'), ((1450, 910.0), (4300, 1473.0), 315.49, 1.0, 'spoke'), ((1450, 910.0), (4300, 2439.5), 325.26, 1.0, 'spoke'), ((4300, 3406.0), (4300, 4416.0), 349.29, 1.0, 'spoke'), ((4300, 3406.0), (5250, 5531.0), 370.54, 1.0, 'spoke'), ((4300, 3406.0), (5250, 4837.0), 371.87, 1.0, 'spoke'), ((4300, 3406.0), (5250, 3833.0), 393.37, 1.0, 'spoke'), ((4300, 3406.0), (5250, 2622.0), 398.6, 1.0, 'spoke'), ((4300, 3406.0), (5250, 1715.0), 402.92, 1.0, 'spoke'), ((4300, 3406.0), (5250, 705.0), 412.25, 1.0, 'spoke'), ((4300, 3406.0), (6200, 743.5), 433.04, 1.0, 'spoke'), ((4300, 3406.0), (6200, 1670.5), 438.55, 1.0, 'spoke'), ((4300, 3406.0), (6200, 2639.0), 445.99, 1.0, 'spoke'), ((4300, 3406.0), (6200, 3271.5), 461.23, 1.0, 'spoke'), ((4300, 3406.0), (6200, 4214.0), 468.59, 1.0, 'spoke'), ((4300, 3406.0), (6200, 5186.5), 482.44, 1.0, 'spoke'), ((4300, 3406.0), (7150, 5256.5), 491.68, 1.0, 'spoke'), ((7150, 4598.0), (7150, 3588.0), 512.55, 1.0, 'spoke'), ((7150, 4598.0), (7150, 2274.0), 533.77, 1.0, 'spoke'), ((7150, 4598.0), (7150, 1001.5), 543.79, 1.0, 'spoke'), ((7150, 4598.0), (8100, 475.0), 548.87, 1.0, 'spoke'), ((7150, 4598.0), (8100, 1709.0), 562.89, 1.0, 'spoke'), ((7150, 4598.0), (8100, 2633.0), 575.94, 1.0, 'spoke'), ((7150, 4598.0), (8100, 3857.0), 595.5, 1.0, 'spoke'), ((7150, 4598.0), (8100, 4461.0), 597.44, 1.0, 'spoke'), ((7150, 4598.0), (8100, 5100.5), 603.85, 1.0, 'spoke'), ((7150, 4598.0), (9050, 5561.5), 613.87, 1.0, 'spoke'), ((7150, 4598.0), (9050, 4287.5), 629.39, 1.0, 'spoke'), ((7150, 4598.0), (9050, 3672.5), 644.16, 1.0, 'spoke'), ((500, 709.5), (1450, 910.0), 154.14, 1.0, 'rail'), ((1450, 910.0), (4300, 3406.0), 337.28, 1.0, 'rail'), ((4300, 3406.0), (7150, 4598.0), 496.3, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 4188.0), 200, 217, 54.35, 0.8), ((1450, 5317.5), 283, 188, 87.86, 0.8), ((2400, 1712.0), 144, 217, 179.49, 0.8), ((2400, 2722.0), 144, 217, 197.99, 0.8), ((4300, 469.0), 283, 213, 301.09, 0.8), ((4300, 1473.0), 245, 217, 315.49, 0.8), ((4300, 3406.0), 216, 217, 337.28, 0.8), ((5250, 4837.0), 159, 217, 371.87, 0.8), ((5250, 1715.0), 143, 217, 402.92, 0.8), ((6200, 2639.0), 160, 217, 445.99, 0.8), ((7150, 4598.0), 219, 217, 496.3, 0.8), ((8100, 475.0), 217, 217, 548.87, 0.8), ((8100, 2633.0), 223, 217, 575.94, 0.8), ((8100, 3857.0), 283, 153, 595.5, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((281.0, 4634.9), (507.6, 4634.9), 63.53, 0.5), ((3131.0, 486.6), (3316.9, 486.6), 290.55, 0.5), ((5031.0, 4270.3), (5318.8, 4270.3), 385.76, 0.5), ((6931.0, 2719.6), (7172.6, 2719.6), 518.62, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE CRISIS", "THE CRISIS · 235–284"),
                 (171.45, 174.45, "THE SPLIT", "THE SPLIT · 284–395"),
                 (332.82, 335.82, "THE BARBARIANS", "THE BARBARIANS · 395–476"),
                 (494.38, 497.38, "THE LAST EMPERORS", "THE LAST EMPERORS · 451–476")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('476', 0.35, 3.2, 'TR'), ('235', 51.31, 3.2, 'TR'), ('284', 157.94, 3.2, 'BC'), ('312', 202.91, 3.2, 'BC'), ('330', 236.11, 3.2, 'TC'), ('378', 282.42, 3.2, 'TC'), ('395', 323.72, 3.2, 'TC'), ('410', 396.7, 3.2, 'TC'), ('451', 465.27, 3.2, 'TR'), ('455', 515.57, 3.2, 'TR'), ('476', 588.67, 3.2, 'TR')]
TITLE_T = 657.81

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 657.81.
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
            # (Fall of Rome) per-card position (gate h): 'TC' top-centre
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
        # TITLE DIM (Fall of Rome fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Fall of Rome fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Fall of Rome fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "HOW THE GREATEST EMPIRE", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "IN HISTORY", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "DESTROYED ITSELF", font(SERIF, 96), RED+(al,))
        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-662.21)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE CRISIS: board (photos + papers only, 10800x6000) ----
    add(make_paper([('476', 34), ('THE CROWN PASSED ON', 24)], 510, 260), 500, 280.0, 2, 1.00)
    add(make_card(IMG["colosseum"], 850), 500, 709.5, -2, 4.70)
    add(make_paper([('HOW ROME', 31), ('DESTROYED ITSELF', 27)], 510, 260), 500, 1139.0, 2, 18.39)
    add(make_card(IMG["trajan_column"], 279), 500, 1644.0, 2, 19.55)
    # ---- CH 3 ----
    add(make_paper([('FIFTY MILLION PEOPLE', 24), ('A MILLION IN ROME', 27)], 510, 260), 500, 2149.0, 2, 34.68)
    add(make_card(IMG["empire_map"], 850), 500, 2566.0, -2, 35.55)
    add(make_card(IMG["legionary"], 488), 500, 3178.0, -2, 48.69)
    add(make_paper([('THE CRISIS', 31), ('235 – 284', 31)], 510, 260), 500, 3683.0, 2, 51.93)
    add(make_card(IMG["denarius_caracalla"], 600), 500, 4188.0, 2, 54.35)
    add(make_paper([('TWENTY SIX MEN', 27), ('CLAIMED THE THRONE', 24)], 510, 260), 500, 4693.0, -2, 63.53)
    add(make_card(IMG["antioch"], 850), 500, 5139.0, -2, 71.16)
    add(make_paper([('PLAGUE', 31), ('AND DEBASEMENT', 27)], 510, 260), 500, 5585.0, 2, 74.77)
    add(make_card(IMG["danube"], 850), 1450, 5749.5, -2, 80.53)
    add(make_card(IMG["shapur_relief"], 850), 1450, 5317.5, 2, 87.86)
    add(make_paper([('VALERIAN', 31), ('TAKEN ALIVE', 27)], 510, 260), 1450, 4856.0, 2, 93.45)
    add(make_card(IMG["palmyra_bel"], 850), 1450, 4367.0, -2, 111.28)
    add(make_paper([('THREE EMPIRES', 31), ('WHERE THERE WAS ONE', 24)], 510, 260), 1450, 3878.0, 2, 116.08)
    add(make_paper([('AURELIAN', 31), ('PUT IT TOGETHER', 27)], 510, 260), 1450, 3568.0, 2, 124.46)
    add(make_card(IMG["aurelian_walls"], 850), 1450, 3142.0, 2, 129.53)
    add(make_paper([('ONE MAN', 31), ('COULD NOT RULE IT', 27)], 510, 260), 1450, 2716.0, 2, 141.78)
    add(make_card(IMG["curia"], 488), 1450, 2211.0, -2, 142.82)
    # ---- CH 1 ----
    add(make_card(IMG["aquila"], 433), 1450, 1511.0, -2, 146.12)
    add(make_card(IMG["diocletian_palace"], 850), 1450, 910.0, 2, 154.14)
    add(make_paper([('DIOCLETIAN', 31), ('284', 34)], 510, 260), 1450, 504.0, 2, 158.50)
    add(make_paper([('THE TETRARCHY', 31), ('FOUR EMPERORS', 27)], 510, 260), 2400, 280.0, -2, 158.68)
    add(make_paper([('EAST AND WEST', 31), ('THE SPLIT', 27)], 510, 260), 2400, 590.0, 2, 172.74)
    add(make_card(IMG["split_palace"], 850), 2400, 1053.5, -2, 174.71)
    add(make_card(IMG["tetrarchs_detail"], 433), 2400, 1712.0, -2, 179.49)
    # ---- CH 4 ----
    add(make_paper([('HE GAVE UP POWER', 27), ('WILLINGLY', 31)], 510, 260), 2400, 2217.0, 2, 190.40)
    add(make_card(IMG["constantine_head"], 433), 2400, 2722.0, 2, 197.99)
    add(make_paper([('THE MILVIAN BRIDGE', 27), ('312', 34)], 510, 260), 2400, 3227.0, 2, 203.60)
    add(make_card(IMG["milvian_bridge"], 850), 2400, 3689.5, -2, 205.55)
    add(make_card(IMG["constantine_vision"], 850), 2400, 4222.5, -2, 209.30)
    add(make_paper([('A CROSS OF LIGHT', 27), ('ATTRIBUTED · EUSEBIUS', 20)], 510, 260), 2400, 4603.0, -2, 209.79)
    add(make_card(IMG["arch_constantine"], 432), 2400, 5108.0, 2, 221.80)
    add(make_paper([('CHRISTIANS', 31), ('COULD WORSHIP FREELY', 24)], 510, 260), 2400, 5613.0, 2, 222.24)
    add(make_card(IMG["bosphorus"], 850), 3350, 5568.0, -2, 231.29)
    add(make_paper([('CONSTANTINOPLE', 27), ('330', 34)], 510, 260), 3350, 5106.0, 2, 236.81)
    add(make_card(IMG["hagia_sophia"], 850), 3350, 4642.0, -2, 237.95)
    add(make_paper([('THE WEST GREW POORER', 24), ('THE EAST GREW RICHER', 24)], 510, 260), 3350, 4178.0, 2, 247.85)
    add(make_card(IMG["legionary_2"], 429), 3350, 3673.0, 2, 252.00)
    add(make_card(IMG["curia_2"], 433), 3350, 2973.0, 2, 258.43)
    add(make_card(IMG["thrace_plain"], 850), 3350, 2294.5, -2, 266.27)
    # ---- CH 2 ----
    add(make_paper([('THE GOTHS', 31), ('BEGGED TO COME IN', 27)], 510, 260), 3350, 1811.0, 2, 269.98)
    add(make_paper([('ADRIANOPLE', 31), ('378', 34)], 510, 260), 3350, 1501.0, 2, 283.11)
    add(make_card(IMG["edirne_rivers"], 850), 3350, 1020.5, 2, 284.03)
    add(make_paper([('TWO THIRDS', 31), ('OF THE EASTERN ARMY', 24)], 510, 260), 3350, 540.0, -2, 290.55)
    add(make_card(IMG["galla_mosaic"], 850), 4300, 469.0, -2, 301.09)
    add(make_paper([('A NATION', 31), ('INSIDE THE EMPIRE', 27)], 510, 260), 4300, 968.0, 2, 314.33)
    add(make_card(IMG["missorium"], 735), 4300, 1473.0, 2, 315.49)
    # ---- CH 5 ----
    add(make_paper([('THEODOSIUS', 31), ('395', 34)], 510, 260), 4300, 1978.0, 2, 324.29)
    add(make_card(IMG["theodosian_walls_2"], 850), 4300, 2439.5, 2, 325.26)
    add(make_paper([('ARCADIUS · EAST', 27), ('HONORIUS · WEST', 27)], 510, 260), 4300, 2901.0, -2, 327.48)
    add(make_card(IMG["stilicho_diptych"], 649), 4300, 3406.0, -2, 337.28)
    add(make_paper([('STILICHO', 31), ('HELD THE WEST', 27)], 510, 260), 4300, 3911.0, 2, 343.75)
    add(make_card(IMG["ravenna_city"], 710), 4300, 4416.0, 2, 349.29)
    add(make_paper([('HIS OWN GENERAL', 27), ('EXECUTED', 31)], 510, 260), 4300, 4921.0, 2, 357.67)
    add(make_paper([('TREASON CHARGE', 27), ('DISPUTED', 27)], 510, 260), 4300, 5231.0, -2, 358.98)
    add(make_paper([('THIRTY THOUSAND', 27), ('DESERTED', 27)], 510, 260), 4300, 5541.0, 2, 369.02)
    add(make_card(IMG["guarrazar"], 850), 5250, 5531.0, -2, 370.54)
    add(make_card(IMG["alaric_athens"], 476), 5250, 4837.0, -2, 371.87)
    add(make_paper([('FIVE THOUSAND POUNDS', 24), ('OF GOLD', 27)], 510, 260), 5250, 4332.0, 2, 385.76)
    add(make_card(IMG["porta_salaria"], 850), 5250, 3833.0, 2, 393.37)
    add(make_paper([('THE SALARIAN GATE', 27)], 510, 260), 5250, 3334.0, -2, 394.45)
    add(make_paper([('ROME SACKED', 31), ('410', 34)], 510, 260), 5250, 3024.0, 2, 397.36)
    add(make_card(IMG["st_peters"], 850), 5250, 2622.0, -2, 398.60)
    add(make_paper([('THREE DAYS', 31), ('EIGHT HUNDRED YEARS', 24)], 510, 260), 5250, 2220.0, -2, 399.59)
    # ---- CH 2 ----
    add(make_card(IMG["sylvestre"], 429), 5250, 1715.0, -2, 402.92)
    add(make_paper([('THE CHURCHES', 31), ('WERE SPARED', 27)], 510, 260), 5250, 1210.0, 2, 411.87)
    add(make_card(IMG["san_vitale_lamb"], 814), 5250, 705.0, 2, 412.25)
    add(make_paper([('AUGUSTINE', 31), ('THE CITY OF GOD', 24)], 510, 260), 6200, 280.0, -2, 423.24)
    add(make_card(IMG["hadrians_wall"], 850), 6200, 743.5, -2, 433.04)
    add(make_paper([('CARTHAGE', 31), ('TAKEN', 27)], 510, 260), 6200, 1207.0, 2, 437.70)
    add(make_card(IMG["carthage_baths"], 850), 6200, 1670.5, -2, 438.55)
    # ---- CH 5 ----
    add(make_paper([('AETIUS', 31), ('LAST OF THE ROMANS', 24)], 510, 260), 6200, 2134.0, 2, 445.99)
    add(make_card(IMG["aetius_woodcut"], 480), 6200, 2639.0, 2, 445.99)
    add(make_card(IMG["chalons_postcard"], 850), 6200, 3271.5, -2, 461.23)
    add(make_paper([('ATTILA', 31), ('451', 34)], 510, 260), 6200, 3709.0, 2, 465.92)
    add(make_card(IMG["bospor_jewellery"], 472), 6200, 4214.0, -2, 468.59)
    add(make_paper([('THE CATALAUNIAN PLAINS', 24)], 510, 260), 6200, 4719.0, -2, 471.63)
    add(make_card(IMG["aquileia_port"], 850), 6200, 5186.5, 2, 482.44)
    add(make_paper([('AQUILEIA', 31), ('NEVER ROSE AGAIN', 24)], 510, 260), 6200, 5654.0, 2, 487.32)
    add(make_paper([('POPE LEO', 31), ('TRADITION · PROSPER', 20)], 510, 260), 7150, 5720.0, -2, 490.24)
    add(make_card(IMG["mincio"], 850), 7150, 5256.5, 2, 491.68)
    add(make_card(IMG["solidus"], 658), 7150, 4598.0, -2, 496.30)
    add(make_paper([('ATTILA DIED', 31), ('SO THE STORY GOES', 24)], 510, 260), 7150, 4093.0, 2, 497.35)
    add(make_card(IMG["tiber"], 608), 7150, 3588.0, 2, 512.55)
    add(make_paper([('THE VANDALS', 31), ('455', 34)], 510, 260), 7150, 3083.0, 2, 516.52)
    add(make_paper([('FOURTEEN DAYS', 31), ('OF PLUNDER', 27)], 510, 260), 7150, 2773.0, -2, 518.62)
    add(make_card(IMG["carthage_house"], 850), 7150, 2274.0, -2, 533.77)
    # ---- CH 2 ----
    add(make_paper([('MORE THAN', 31), ('A THOUSAND SHIPS', 27)], 510, 260), 7150, 1775.0, 2, 534.63)
    add(make_paper([('PROCOPIUS SAYS 1,113', 24), ('HIS FIGURE', 27)], 510, 260), 7150, 1465.0, -2, 537.53)
    add(make_card(IMG["ostia_2"], 850), 7150, 1001.5, -2, 543.79)
    add(make_card(IMG["solidus_2"], 650), 8100, 475.0, 2, 548.87)
    add(make_paper([('RICIMER', 31), ('FOUR IN SIXTEEN YEARS', 24)], 510, 260), 8100, 980.0, 2, 552.60)
    add(make_paper([('JULIUS NEPOS', 31), ('DRIVEN OUT', 27)], 510, 260), 8100, 1290.0, 2, 562.89)
    add(make_card(IMG["piacenza"], 850), 8100, 1709.0, -2, 562.89)
    # ---- CH 5 ----
    add(make_paper([('AUGUSTULUS', 31), ('LITTLE AUGUSTUS', 27)], 510, 260), 8100, 2128.0, 2, 575.94)
    add(make_card(IMG["romulus_coin"], 669), 8100, 2633.0, 2, 575.94)
    add(make_paper([('TEN MONTHS', 31), ('ITALY ALONE', 27)], 510, 260), 8100, 3138.0, -2, 579.13)
    add(make_paper([('476', 34), ('THE BOY GAVE UP', 24)], 510, 260), 8100, 3448.0, 2, 589.32)
    add(make_card(IMG["odoacer_coin"], 850), 8100, 3857.0, -2, 595.50)
    add(make_card(IMG["baptistry_neon"], 656), 8100, 4461.0, -2, 597.44)
    add(make_card(IMG["castel_dell_ovo"], 850), 8100, 5100.5, -2, 603.85)
    add(make_card(IMG["hagia_sophia_2"], 850), 9050, 5561.5, 2, 613.87)
    add(make_paper([('THE INSIGNIA', 31), ('SENT TO CONSTANTINOPLE', 24)], 510, 260), 9050, 5093.0, 2, 616.08)
    add(make_paper([('THE EAST WENT ON', 27), ('A THOUSAND YEARS', 27)], 510, 260), 9050, 4783.0, 2, 629.39)
    add(make_card(IMG["tabula"], 850), 9050, 4287.5, -2, 629.39)
    add(make_card(IMG["colosseum_day"], 850), 9050, 3672.5, 2, 644.16)
    add(make_paper([('ROME DESTROYED ITSELF', 24)], 510, 260), 9050, 3243.0, 2, 644.95)
    add(make_paper([('THE EMPIRE', 31), ('IS DUST', 27)], 510, 260), 9050, 2933.0, -2, 654.06)
    # 4 KILLED stamps on place photos (edirne_rivers, st_peters,
    # aquileia_port, tiber), never bodies — see STAMPS.
    return [
            (make_stamp("KILLED"), (3350, 1020.5), -12, 289.54, None),
            (make_stamp("KILLED"), (5250, 2622.0), -12, 398.60, None),
            (make_stamp("KILLED"), (6200, 5186.5), -12, 483.76, None),
            (make_stamp("KILLED"), (7150, 3588.0), -12, 517.32, None),
           ]

SHAKE_TIMES = (289.54, 398.60, 483.76, 517.32)  # 4 KILLED stamps (Fall of Rome)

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
        # (Fall of Rome) NO RGB split on stamp slams (positional shake only).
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
