"""Thermopylae — board engine (video #14 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: Persian figures are
DISPUTED — Herodotus 5,283,220 / Simonides 4M / Ctesias 800,000 are ancient
claims, never fact; the modern range is 120,000–300,000. Greek total
~7,000 (Herodotus) vs 7,400 (Diodorus) vs 11,200 (Pausanias) — differing
sources. "Molon labe" is Plutarch-only ATTRIBUTED, never a verbatim quote.
Mycale same-day is DOUBTED. The "Leonidas" marble attribution is UNCERTAIN.
The 2006 film "300" is NOT a source — no film stills anywhere.

Stamps: 4 KILLED stamps on place photos only (coastline L12, arrowheads
L23, salamis L28, plataea L29); no bodies, no gore — ever. Marks: no red X
(no disputed claim needs one); four red underlines on the big spoken sums
(L7 "SEVEN THOUSAND MEN"; L25 "FOUR THOUSAND GREEKS"; L28 "TWO HUNDRED
SHIPS"; L32 "120,000–300,000").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (636.92 s, 19,107 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 631.92, reveal zoom-out at 623.35.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    alabastron="alabastron.jpg",
    arcadia="arcadia.jpg",
    archers="archers.jpg",
    arrowheads="arrowheads.jpg",
    artemisium="artemisium.jpg",
    artemisium_beach="artemisium_beach.jpg",
    aspis="aspis.jpg",
    athens="athens.jpg",
    boeotia="boeotia.jpg",
    campaign_map="campaign_map.png",
    coastline="coastline.jpg",
    corinth="corinth.jpg",
    corinthian_helmet="corinthian_helmet.jpg",
    darius="darius.jpg",
    david="david.jpg",
    delphi_pronaia="delphi_pronaia.jpg",
    delphi_theatre="delphi_theatre.jpg",
    delphi_way="delphi_way.jpg",
    epitaph="epitaph.jpg",
    eurotas="eurotas.jpg",
    halicarnassus="halicarnassus.jpg",
    hellespont="hellespont.jpg",
    helmet="helmet.jpg",
    herodotus="herodotus.jpg",
    herodotus_ms="herodotus_ms.jpg",
    hoplite_scyth="hoplite_scyth.jpg",
    hoplite_vase="hoplite_vase.jpg",
    hotspring="hotspring.jpg",
    kolonos="kolonos.jpg",
    leonidas_head="leonidas_head.jpg",
    marathon_plataeans="marathon_plataeans.jpg",
    marathon_tumulus="marathon_tumulus.jpg",
    monument="monument.jpg",
    mycale="mycale.jpg",
    pass_1890s="pass_1890s.jpg",
    pass_dodwell="pass_dodwell.jpg",
    pass_plan="pass_plan.jpg",
    pass_wnw="pass_wnw.jpg",
    persepolis="persepolis.jpg",
    persian_guards="persian_guards.jpg",
    plataea="plataea.jpg",
    plataea_wall="plataea_wall.jpg",
    salamis="salamis.jpg",
    salamis_map="salamis_map.jpg",
    seal="seal.jpg",
    sparta_museum="sparta_museum.jpg",
    sparta_ruins="sparta_ruins.jpg",
    sparta_theatre="sparta_theatre.jpg",
    taygetus="taygetus.jpg",
    taygetus_mystras="taygetus_mystras.jpg",
    thebes="thebes.jpg",
    themistocles="themistocles.jpg",
    thespians="thespians.jpg",
    thracian_warriors="thracian_warriors.jpg",
    trachis="trachis.jpg",
    trireme="trireme.jpg",
    vase_warriors="vase_warriors.jpg",
    xerxes="xerxes.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "kolonos.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "kolonos.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 636.92  # 19,107 frames; voice 636.92, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 618.62  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# The campaign map is a photo card (L14), not a pasted map. MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# The campaign map is a photo card (L14), not a pasted map.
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
    # Campaign map is a photo card (L14), not a pasted map.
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
     (1.11, 500, 611.9, 1.10, -2),
     (1.31, 500, 611.9, 1.10, -3),
     (1.52, 500, 1482.5, 1.18, 2),
     (3.61, 500.0, 896.0, 0.55, -3),
     (8.11, 500.0, 370.0, 0.55, -2),
     (16.87, 500, 2078.1, 1.12, 2),
     (19.37, 500.0, 2353.4, 0.68, -3),
     (23.87, 500.0, 1840.0, 0.45, -2),
     (33.94, 500, 3323.5, 1.18, 2),
     (34.33, 500, 3940.5, 1.18, -3),
     (35.93, 500, 4624.6, 1.08, 3),
     (36.44, 500.0, 4500.0, 0.90, -2),
     (50.97, 500, 5315.9, 1.10, -3),
     (53.66, 500.0, 5592.4, 0.68, 3),
     (57.97, 500, 5315.9, 1.10, 2),
     (66.76, 1450, 5722.8, 1.02, -3),
     (69.26, 1100.0, 5050.0, 0.59, 3),
     (73.91, 1450, 4672.6, 1.08, 2),
     (75.78, 1349.0, 4439.1, 1.18, 0),
     (77.66, 1450.0, 4707.0, 1.05, -0.5),
     (81.41, 1427.0, 3163.0, 1.29, -3),
     (85.91, 1450, 4672.6, 1.08, -2),
     (89.15, 1450, 3678.5, 1.18, 2),
     (89.86, 1450.0, 3416.7, 1.18, -3),
     (92.72, 1133.3, 2852.6, 0.78, 0),
     (95.58, 1450.0, 3414.8, 0.68, 3),
     (97.08, 1450.0, 3138.2, 0.55, -2),
     (100.08, 1450, 3678.5, 1.18, 2),
     (104.49, 1450, 2204.5, 1.18, -3),
     (108.30, 1756.4, 2086.4, 0.78, 0.0),
     (110.20, 1410.3, 1930.3, 0.59, 0),
     (112.11, 1450.0, 1968.4, 0.63, 3),
     (116.19, 1450, 1331.6, 1.08, 2),
     (120.20, 1754.6, 1257.1, 0.78, -0.5),
     (124.22, 1433.3, 749.8, 0.63, -3),
     (128.72, 1450, 1331.6, 1.08, -2),
     (135.45, 2400, 620.6, 1.08, 2),
     (139.66, 2400, 1255.4, 1.10, -3),
     (141.16, 2327.1, 1201.5, 0.81, 0),
     (142.66, 2400.0, 1299.6, 0.68, 3),
     (144.16, 2400.0, 926.7, 0.68, -2),
     (156.32, 2400, 2210.1, 1.08, 2),
     (157.57, 2127.6, 2129.6, 0.72, 0),
     (158.82, 2397.3, 2166.9, 0.68, 3),
     (160.30, 2400, 3259.6, 1.08, -3),
     (160.80, 2400.0, 3114.0, 1.20, -2),
     (166.50, 2400, 4247.2, 1.13, 2),
     (167.00, 2400.0, 3633.6, 1.18, 3),
     (169.07, 2400, 4247.2, 1.13, 2),
     (170.07, 500, 589.0, 0.90, -3),
     (172.07, 500, 589.0, 1.00, 3),
     (173.57, 2349.7, 4340.1, 0.79, 0),
     (174.34, 2400.0, 4523.0, 0.61, 3),
     (177.34, 2400, 4247.2, 1.05, -2),
     (182.20, 2400, 5491.5, 1.10, 2),
     (184.70, 2389.0, 4550.0, 0.68, -3),
     (189.20, 2400, 5491.5, 1.18, -2),
     (195.47, 3350, 5731.0, 1.18, 2),
     (197.12, 3350.0, 5091.8, 1.08, -3),
     (198.56, 3350, 4148.4, 1.18, 3),
     (199.56, 3700.0, 4900.0, 0.45, 2),
     (217.05, 3350, 3220.5, 1.10, -3),
     (218.30, 3119.6, 3277.2, 0.81, 0),
     (219.55, 3350.0, 3203.5, 0.68, 3),
     (223.31, 3350, 2590.9, 1.10, 2),
     (225.81, 3350.0, 2082.6, 0.68, -3),
     (227.60, 3350.0, 2241.0, 0.68, 3),
     (238.97, 3350, 1336.0, 1.18, -2),
     (241.47, 3350.0, 708.2, 0.63, 2),
     (243.56, 3350.0, 1249.5, 0.68, -3),
     (245.06, 3071.1, 1205.1, 0.81, 0),
     (246.56, 3350, 986.0, 1.10, 3),
     (262.07, 3825.0, 573.0, 0.81, -2),
     (264.43, 4300, 921.9, 1.10, -2),
     (265.75, 4300, 1928.6, 1.08, 2),
     (266.93, 4300.0, 1580.0, 1.00, -3),
     (268.43, 4300.0, 899.0, 0.63, 3),
     (272.40, 4300, 2778.0, 1.18, -2),
     (272.90, 4300.0, 2473.0, 1.18, 2),
     (272.92, 4300, 2861.4, 1.18, 2),
     (274.90, 4300.0, 2974.9, 0.59, -3),
     (276.40, 4300.0, 2760.0, 1.08, 3),
     (279.40, 4300, 2778.0, 1.18, -2),
     (293.66, 4300, 4250.4, 1.10, 2),
     (298.24, 4300.0, 4244.0, 1.10, -3),
     (300.22, 4300, 5244.6, 1.08, 3),
     (303.31, 4870.0, 5477.6, 0.73, -2),
     (306.06, 4947.8, 5542.4, 0.64, 0),
     (308.81, 4905.6, 5546.1, 0.63, 0.0),
     (314.31, 4795.8, 5500.5, 0.68, 2),
     (318.24, 5250, 5053.9, 1.10, -3),
     (319.49, 5219.8, 5138.3, 0.70, 0),
     (320.74, 5250.0, 5330.4, 0.63, 3),
     (322.99, 5236.4, 5192.1, 0.70, 0),
     (324.12, 5193.0, 5123.0, 0.71, 0),
     (325.24, 5250.0, 5100.0, 1.02, 2),
     (335.98, 5250, 5031.0, 1.05, -2),
     (338.27, 5250, 4362.6, 1.08, -3),
     (340.23, 5024.3, 4198.3, 0.78, 0),
     (342.18, 5250.0, 4034.0, 0.63, 3),
     (347.64, 5250, 3449.6, 1.10, 2),
     (350.91, 5553.4, 3180.9, 0.78, -0.5),
     (354.18, 5250.0, 2200.0, 0.68, -3),
     (358.52, 5250.0, 3066.8, 0.63, 3),
     (363.77, 5250, 1815.6, 1.08, -2),
     (366.27, 5245.0, 1270.1, 0.59, 2),
     (367.77, 5250.0, 1790.0, 0.68, -3),
     (369.27, 5187.2, 1802.8, 0.72, 0),
     (370.77, 5250, 1815.6, 1.08, 3),
     (382.86, 5250, 816.9, 1.15, -2),
     (389.26, 5820.0, 746.2, 0.68, -3),
     (389.96, 5725.0, 480.2, 0.87, -3),
     (390.11, 6200, 1155.5, 1.18, 2),
     (391.11, 5774.5, 677.8, 0.68, 3),
     (394.11, 5250, 816.9, 1.15, -2),
     (399.68, 6200, 1754.5, 1.18, 2),
     (402.13, 6200, 2438.6, 1.08, -3),
     (403.14, 6165.7, 2387.4, 0.78, 0),
     (404.16, 6200.0, 2150.2, 0.63, -2),
     (414.48, 6200, 3383.4, 1.10, 2),
     (415.06, 6200, 3382.5, 1.05, 2),
     (415.73, 5915.1, 3325.2, 0.81, 0),
     (416.98, 6200.0, 3442.4, 0.68, 3),
     (417.31, 6200, 4312.4, 1.18, -3),
     (418.48, 6200.0, 3359.9, 0.68, -2),
     (425.59, 6200, 5239.5, 1.10, 2),
     (428.09, 6200.0, 4684.1, 0.68, 3),
     (432.59, 6200, 5239.5, 1.18, 2),
     (437.60, 7150, 5755.0, 1.18, -3),
     (438.10, 7150, 5755.0, 1.05, -3),
     (445.49, 7150, 4591.0, 1.10, -3),
     (447.99, 7150.0, 5192.4, 0.63, 3),
     (452.49, 7150, 4591.0, 1.10, 2),
     (458.08, 7150, 4042.6, 1.08, -3),
     (458.99, 7150, 3360.0, 1.10, 3),
     (462.50, 7150.0, 3900.0, 1.10, 3.0),
     (466.00, 7150.0, 2659.0, 1.18, 3),
     (466.80, 7148.7, 3734.7, 0.68, 2),
     (476.38, 7150, 2111.7, 1.09, -3),
     (478.88, 8200.0, 1930.0, 0.50, 3),
     (482.38, 8200.0, 2000.0, 0.52, 0),
     (485.87, 8200.0, 1930.0, 0.50, 0.5),
     (487.62, 6833.3, 932.5, 0.84, 0),
     (489.36, 7051.4, 931.0, 1.18, 0),
     (491.11, 6781.4, 1338.9, 0.88, 0),
     (492.85, 6952.7, 1181.9, 0.74, -2),
     (493.65, 7150.0, 1843.8, 0.68, -2),
     (500.85, 8100, 620.6, 1.08, 2),
     (502.10, 8077.3, 759.3, 0.78, 0),
     (503.35, 8100.0, 898.0, 0.63, -3),
     (505.85, 7862.5, 737.2, 0.63, 3),
     (508.85, 8300.0, 750.0, 0.48, -2),
     (514.46, 8100.0, 1276.4, 1.10, 2),
     (517.40, 8100.0, 2266.3, 0.68, -3),
     (518.99, 8100.0, 2031.6, 1.18, 0),
     (520.58, 8100.0, 1993.8, 0.54, 0),
     (523.76, 8100.0, 1947.8, 0.59, 0.0),
     (526.94, 8100.0, 1993.8, 0.54, 0),
     (528.53, 8100.0, 2031.6, 1.18, 0),
     (530.12, 8100.0, 2343.3, 0.68, 3),
     (533.12, 8100, 1562.0, 1.18, -2),
     (535.33, 8100, 2797.5, 1.18, 2),
     (537.80, 8100, 3722.5, 1.18, -3),
     (538.30, 8100.0, 3075.6, 0.63, 3),
     (557.19, 8100, 4395.9, 1.10, 2),
     (559.74, 8100.0, 5242.2, 0.63, -3),
     (564.19, 8100, 4395.9, 1.10, -2),
     (566.37, 8100, 5402.6, 1.08, 2),
     (571.19, 9050.0, 6041.6, 1.18, -3),
     (572.48, 9050, 5419.5, 1.18, 3),
     (576.77, 8670.0, 5086.5, 0.68, -2),
     (578.27, 8581.3, 5122.9, 0.68, 2),
     (588.88, 9050.0, 4784.9, 1.10, -3),
     (591.38, 9447.8, 3282.5, 0.73, 3),
     (595.88, 9050, 4149.5, 1.18, 2),
     (606.01, 9050, 2903.6, 1.08, -3),
     (607.26, 8824.3, 2739.3, 0.70, 0),
     (608.51, 9050.0, 2575.0, 0.63, 3),
     (610.01, 9050.0, 2680.0, 0.68, -2),
     (611.51, 8824.3, 2803.1, 0.76, 0),
     (613.01, 9050, 2903.6, 1.08, 2),
     (618.62, 9050, 1930.5, 1.05, 2),
     (623.35, 5400, 3000, 0.18, 0),
     (627.64, 5400, 3000, 0.16, 0),
     (631.92, 5400, 3000, 0.18, 0),
     (636.92, 5400, 3000, 0.18, 0),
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
        ((900, 1203.0), 'THE PASS', 1.11, (190, 250)),
        ((500, 2265.0), 'THE 300 SPARTANS', 16.87, (190, -170)),
        ((500, 3502.0), 'MARATHON · 490 BC', 33.94, (190, 250)),
        ((500, 5507.0), 'THE BRIDGE OF BOATS', 50.97, (190, -170)),
        ((1450, 5865.0), 'THE HOT GATES', 66.76, (190, 250)),
        ((1650, 4667.0), 'LEONIDAS OF SPARTA', 73.91, (-350, -170)),
        ((1450, 3557.0), 'SEVEN THOUSAND MEN', 89.15, (190, 250)),
        ((1450, 2313.0), 'THE PHOCIAN WALL', 104.49, (190, 250)),
        ((1450, 1526.0), 'MOLON LABE', 116.19, (190, 250)),
        ((2400, 815.0), 'FIGHT IN THE SHADE', 135.45, (190, -170)),
        ((2400, 2444.0), 'THE MEDES BROKE', 156.32, (190, -170)),
        ((2650, 4183.0), 'THE FEIGNED RETREAT', 166.50, (-350, -170)),
        ((2400, 5720.0), 'THE IMMORTALS', 182.20, (40, 40)),
        ((3700, 5515.0), 'TWO BATTLES · ONE BATTLE', 195.47, (-350, -170)),
        ((3350, 3399.0), 'THE MOUNTAIN PATH', 217.05, (190, 250)),
        ((3350, 2832.0), 'EPHIALTES', 223.31, (40, 40)),
        ((3350, 1164.0), 'THE PHOCIANS', 238.97, (190, -170)),
        ((4300, 1013.0), 'THE THREE HUNDRED · THE SEVEN HUNDRED', 264.43, (-350, 40)),
        ((4300, 2863.0), 'THE ORACLE AT DELPHI', 272.40, (-290.5, 18)),
        ((4300, 4429.0), 'LEONIDAS FALLS', 293.66, (190, 250)),
        ((4300, 5439.0), 'THE FIGHT OVER THE BODY', 300.22, (190, -170)),
        ((5250, 5245.0), 'THE HILL · KOLONOS', 318.24, (190, -170)),
        ((5250, 4607.0), 'SHOT DOWN WITH ARROWS', 338.27, (40, 40)),
        ((5250, 3547.0), 'THE KING REGRETTED IT', 347.64, (190, 250)),
        ((5600, 1660.0), 'THE TRUE NUMBERS', 363.77, (-350, -170)),
        ((5250, 1000.0), 'ATHENS BURNED', 382.86, (190, 250)),
        ((6200, 1933.0), 'THE TRAP AT SALAMIS', 399.68, (190, -170)),
        ((6200, 3562.0), 'SALAMIS · 480 BC', 414.48, (190, -170)),
        ((6200, 5468.0), 'PLATAEA · 479 BC', 425.59, (40, 40)),
        ((7150, 4825.0), 'MYCALE', 445.49, (190, -170)),
        ((7750, 3637.0), 'HERODOTUS', 458.08, (-350, -170)),
        ((7150, 2303.0), 'FIVE MILLION? OR 120,000?', 476.38, (190, 250)),
        ((8100, 815.0), 'SEVEN THOUSAND — OR MORE', 500.85, (190, -170)),
        ((8200, 1739.0), 'GO TELL THE SPARTANS', 514.46, (190, -170)),
        ((8100, 2976.0), 'THE BONES CAME HOME', 535.33, (190, -170)),
        ((8100, 4587.0), 'THE STATUE · 1955', 557.19, (190, -170)),
        ((8100, 5597.0), 'THE MARBLE FIGURE', 566.37, (190, -170)),
        ((9350, 4621.0), 'A FILM IS NOT HISTORY', 588.88, (-350, -170)),
        ((9300, 2848.0), 'WITHOUT THE THREE DAYS', 606.01, (-350, -170)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 469.0), (500, 1362.5), 1.52, 1.0, 'spoke'), ((500, 469.0), (500, 1938.5), 16.87, 1.0, 'spoke'), ((500, 469.0), (500, 3203.5), 33.94, 0.2, 'spoke'), ((500, 469.0), (500, 3820.5), 34.33, 0.2, 'spoke'), ((500, 469.0), (500, 4479.0), 35.93, 1.0, 'spoke'), ((500, 469.0), (500, 5173.0), 50.97, 1.0, 'spoke'), ((500, 469.0), (1450, 5531.0), 66.76, 1.0, 'spoke'), ((500, 469.0), (1450, 4527.0), 73.91, 1.0, 'spoke'), ((500, 469.0), (1450, 3558.5), 89.15, 1.0, 'spoke'), ((500, 469.0), (1450, 2941.5), 89.86, 1.0, 'spoke'), ((500, 469.0), (1450, 2084.5), 104.49, 1.0, 'spoke'), ((500, 469.0), (1450, 1186.0), 116.19, 1.0, 'spoke'), ((500, 469.0), (2400, 475.0), 135.45, 1.0, 'spoke'), ((500, 469.0), (2400, 1134.5), 139.66, 1.0, 'spoke'), ((2400, 2104.0), (2400, 3114.0), 160.3, 1.0, 'spoke'), ((2400, 2104.0), (2400, 4108.5), 166.5, 1.0, 'spoke'), ((2400, 2104.0), (2400, 5371.5), 182.2, 1.0, 'spoke'), ((2400, 2104.0), (3350, 5611.0), 195.47, 1.0, 'spoke'), ((2400, 2104.0), (3350, 4997.0), 197.12, 1.0, 'spoke'), ((2400, 2104.0), (3350, 4028.0), 198.56, 1.0, 'spoke'), ((3350, 3100.5), (3350, 2448.0), 223.31, 1.0, 'spoke'), ((3350, 3100.5), (3350, 866.0), 238.97, 1.0, 'spoke'), ((3350, 3100.5), (4300, 779.0), 264.43, 1.0, 'spoke'), ((3350, 3100.5), (4300, 1783.0), 265.75, 1.0, 'spoke'), ((3350, 3100.5), (4300, 2658.0), 272.4, 1.0, 'spoke'), ((3350, 3100.5), (4300, 3491.5), 272.92, 1.0, 'spoke'), ((4300, 4119.5), (4300, 5099.0), 300.22, 1.0, 'spoke'), ((4300, 4119.5), (5250, 4911.0), 318.24, 1.0, 'spoke'), ((4300, 4119.5), (5250, 4217.0), 338.27, 1.0, 'spoke'), ((4300, 4119.5), (5250, 3253.5), 347.64, 1.0, 'spoke'), ((4300, 4119.5), (5250, 1670.0), 363.77, 1.0, 'spoke'), ((4300, 4119.5), (5250, 680.5), 382.86, 1.0, 'spoke'), ((4300, 4119.5), (6200, 1035.5), 390.11, 1.0, 'spoke'), ((6200, 1634.5), (6200, 2293.0), 402.13, 1.0, 'spoke'), ((6200, 1634.5), (6200, 3262.5), 414.48, 1.0, 'spoke'), ((6200, 1634.5), (6200, 4191.5), 417.31, 1.0, 'spoke'), ((6200, 1634.5), (6200, 5119.5), 425.59, 1.0, 'spoke'), ((6200, 1634.5), (7150, 5635.0), 437.6, 1.0, 'spoke'), ((6200, 1634.5), (7150, 4821.0), 445.49, 1.0, 'spoke'), ((6200, 1634.5), (7150, 3897.0), 458.08, 1.0, 'spoke'), ((6200, 1634.5), (7150, 3240.0), 458.99, 1.0, 'spoke'), ((6200, 1634.5), (7150, 1968.5), 476.38, 1.0, 'spoke'), ((6200, 1634.5), (8100, 475.0), 500.85, 1.0, 'spoke'), ((6200, 1634.5), (8100, 1442.0), 514.46, 1.0, 'spoke'), ((6200, 1634.5), (8100, 2677.5), 535.33, 1.0, 'spoke'), ((6200, 1634.5), (8100, 3602.5), 537.8, 1.0, 'spoke'), ((6200, 1634.5), (8100, 4253.0), 557.19, 1.0, 'spoke'), ((6200, 1634.5), (8100, 5257.0), 566.37, 1.0, 'spoke'), ((6200, 1634.5), (9050, 5566.5), 571.19, 1.0, 'spoke'), ((6200, 1634.5), (9050, 4949.5), 572.48, 1.0, 'spoke'), ((6200, 1634.5), (9050, 4029.5), 588.88, 1.0, 'spoke'), ((6200, 1634.5), (9050, 2758.0), 606.01, 1.0, 'spoke'), ((6200, 1634.5), (9050, 1810.5), 618.62, 1.0, 'spoke'), ((500, 469.0), (2400, 2104.0), 156.32, 1.0, 'rail'), ((2400, 2104.0), (3350, 3100.5), 217.05, 1.0, 'rail'), ((3350, 3100.5), (4300, 4119.5), 293.66, 1.0, 'rail'), ((4300, 4119.5), (6200, 1634.5), 399.68, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 1938.5), 283, 208, 16.87, 0.8), ((500, 4479.0), 123, 217, 35.93, 0.8), ((1450, 4527.0), 122, 217, 73.91, 0.8), ((1450, 1186.0), 144, 217, 116.19, 0.8), ((2400, 3114.0), 251, 217, 160.3, 0.8), ((4300, 4119.5), 283, 196, 293.66, 0.8), ((6200, 1634.5), 283, 189, 399.68, 0.8), ((6200, 2293.0), 149, 217, 402.13, 0.8), ((7150, 3897.0), 144, 217, 458.08, 0.8), ((8100, 1442.0), 283, 188, 514.46, 0.8), ((8100, 4253.0), 283, 213, 557.19, 0.8), ((8100, 5257.0), 157, 217, 566.37, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((1231.0, 2419.9), (1522.4, 2419.9), 96.08, 0.5), ((5031.0, 2113.3), (5318.8, 2113.3), 363.77, 0.5), ((5981.0, 3668.9), (6256.2, 3668.9), 417.31, 0.5), ((6931.0, 843.6), (7173.8, 843.6), 492.65, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE PASS", "THE HOT GATES · 480 BC"),
                 (148.62, 151.62, "TWO DAYS", "TWO DAYS · AUGUST 480 BC"),
                 (207.59, 210.59, "THE BETRAYAL", "THE MOUNTAIN PATH"),
                 (284.45, 287.45, "THE LAST STAND", "THE FINAL DAY"),
                 (394.06, 397.06, "THE AFTERMATH", "THE AFTERMATH · 479 BC")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('490 BC', 28.08, 3.2, 'TR'), ('480 BC', 410.25, 3.2, 'TR'), ('479 BC', 430.58, 3.2, 'TC'), ('1955', 558.9, 3.2, 'BC'), ('1997', 576.94, 3.2, 'TR'), ('2006', 589.4, 3.2, 'TR')]
TITLE_T = 631.92

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 631.92.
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
            # (v6) per-card position (gate h, Theranos 1ac0632 precedent):
            # 'TC' top-centre (default), 'TR' top-right, 'BC'
            # bottom-centre (yy=850). Geometry (geo_year_cards.py,
            # 490 BC verified in proof pixels): 490 BC TC dims 'WHO HELD
            # THE WORLD' @29.68 + '490 BC' @30.78 (camera pushes in
            # through the window); 480 BC TC dims 'AT SALAMIS' @410.85
            # (proof finding); 1955 TC dims 'THE SEA DREW BACK' and TR
            # clips the 'THE STATUE · 1955' tag @561.6; 1997 TC dims
            # 'RAISED IN'; 479 BC BC clips the 'PLATAEA · 479 BC' tag.
            # 2006 TC grazes the 'RAISED IN' paper at t0+0.2 (half-opacity
            # panel over its top lines as it slides out) -> TR. 479 BC
            # stays TC: pixel-confirmed clean at 430.58-430.90 (paper text
            # stays above the panel through the fade-in).
            # BC clears the caption band (745-825) by 10px (panel top 830).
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
        # TITLE DIM (Thermopylae fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Thermopylae fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Thermopylae fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THE 300 SPARTANS", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "WHO HELD THE WORLD", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "FOR 3 DAYS", font(SERIF, 96), RED+(al,))
        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-636.32)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE PASS: board (photos + papers only, 10800x6000) ----
    add(make_card(IMG["coastline"], 850), 500, 469.0, -2, 1.11)
    add(make_paper([('THREE HUNDRED MEN', 27), ('HELD THE PASS', 27)], 510, 260), 500, 968.0, 2, 1.52)
    add(make_card(IMG["pass_wnw"], 850), 500, 1362.5, -2, 1.52)
    add(make_card(IMG["david"], 850), 500, 1938.5, 2, 16.87)
    # ---- CH 3 ----
    add(make_paper([('THE 300 SPARTANS', 27), ('WHO HELD THE WORLD', 24)], 510, 260), 500, 2430.0, 2, 17.85)
    add(make_paper([('MARATHON', 31), ('490 BC', 34)], 510, 260), 500, 2740.0, 2, 28.08)
    add(make_card(IMG["marathon_plataeans"], 850), 500, 3203.5, -2, 33.94)
    add(make_card(IMG["marathon_tumulus"], 850), 500, 3820.5, -2, 34.33)
    add(make_card(IMG["darius"], 369), 500, 4479.0, -2, 35.93)
    add(make_card(IMG["hellespont"], 850), 500, 5173.0, 2, 50.97)
    add(make_paper([('A BRIDGE OF BOATS', 27), ('ACROSS THE HELLESPONT', 24)], 510, 260), 500, 5672.0, -2, 53.16)
    add(make_card(IMG["hotspring"], 850), 1450, 5531.0, -2, 66.76)
    add(make_paper([('THE HOT GATES', 31), ('THERMOPYLAE', 27)], 510, 260), 1450, 5032.0, 2, 67.95)
    add(make_card(IMG["leonidas_head"], 365), 1450, 4527.0, 2, 73.91)
    add(make_paper([('PICKED MEN', 31), ('EACH WITH A LIVING SON', 24)], 510, 260), 1450, 4022.0, 2, 81.91)
    add(make_card(IMG["arcadia"], 850), 1450, 3558.5, -2, 89.15)
    add(make_card(IMG["corinth"], 850), 1450, 2941.5, -2, 89.86)
    add(make_paper([('SEVEN THOUSAND MEN', 27), ('THREE HUNDRED SPARTANS', 24)], 510, 260), 1450, 2478.0, -2, 96.08)
    add(make_card(IMG["pass_1890s"], 850), 1450, 2084.5, 2, 104.49)
    # ---- CH 1 ----
    add(make_paper([('THE PHOCIAN WALL', 31)], 510, 260), 1450, 1691.0, 2, 112.61)
    add(make_card(IMG["xerxes"], 431), 1450, 1186.0, -2, 116.19)
    add(make_paper([('MOLON LABE', 31), ('COME AND TAKE THEM', 24), ('ATTRIBUTED · PLUTARCH', 20)], 510, 260), 1450, 681.0, 2, 124.72)
    add(make_card(IMG["corinthian_helmet"], 549), 2400, 475.0, 2, 135.45)
    add(make_card(IMG["aspis"], 850), 2400, 1134.5, 2, 139.66)
    add(make_paper([('WE SHALL FIGHT', 31), ('IN THE SHADE', 27)], 510, 260), 2400, 1599.0, 2, 143.16)
    # ---- CH 4 ----
    add(make_card(IMG["hoplite_scyth"], 823), 2400, 2104.0, -2, 156.32)
    add(make_paper([('THE MEDES BROKE', 31), ('AGAINST THE WALL', 27)], 510, 260), 2400, 2609.0, 2, 157.61)
    add(make_card(IMG["helmet"], 753), 2400, 3114.0, -2, 160.30)
    add(make_paper([('A FEIGNED RETREAT', 31)], 510, 260), 2400, 3619.0, -2, 166.50)
    add(make_card(IMG["vase_warriors"], 850), 2400, 4108.5, 2, 166.50)
    add(make_paper([('THE PASS WAS', 31), ('STILL GREEK', 27)], 510, 260), 2400, 4598.0, 2, 173.34)
    add(make_paper([('THE IMMORTALS', 31), ('TEN THOUSAND MEN', 27)], 510, 260), 2400, 4908.0, 2, 180.55)
    add(make_card(IMG["persian_guards"], 850), 2400, 5371.5, -2, 182.20)
    add(make_card(IMG["artemisium"], 850), 3350, 5611.0, 2, 195.47)
    add(make_card(IMG["campaign_map"], 534), 3350, 4997.0, 2, 197.12)
    add(make_paper([('TWO BATTLES', 31), ('ONE BATTLE', 27)], 510, 260), 3350, 4492.0, 2, 198.56)
    add(make_card(IMG["artemisium_beach"], 850), 3350, 4028.0, 2, 198.56)
    add(make_paper([('THE ANOPAEA', 31), ('THE MOUNTAIN PATH', 27)], 510, 260), 3350, 3564.0, 2, 216.26)
    add(make_card(IMG["taygetus_mystras"], 850), 3350, 3100.5, -2, 217.05)
    add(make_card(IMG["trachis"], 850), 3350, 2448.0, 2, 223.31)
    # ---- CH 2 ----
    add(make_paper([('EPHIALTES', 31), ('FOR A REWARD', 27)], 510, 260), 3350, 1949.0, -2, 224.84)
    add(make_paper([('A BYWORD', 31), ('FOR TRAITOR', 27)], 510, 260), 3350, 1639.0, 2, 226.60)
    add(make_paper([('A THOUSAND PHOCIANS', 27), ('GUARDING THE PATH', 24)], 510, 260), 3350, 1329.0, -2, 238.97)
    add(make_card(IMG["delphi_way"], 850), 3350, 866.0, -2, 238.97)
    add(make_paper([('HYDRARNES', 31), ('BY TORCHLIGHT', 27)], 510, 260), 3350, 403.0, 2, 242.56)
    add(make_paper([('THREE HUNDRED SPARTANS', 24), ('SEVEN HUNDRED THESPIANS', 24)], 510, 260), 4300, 280.0, 2, 261.87)
    add(make_card(IMG["thespians"], 850), 4300, 779.0, 2, 264.43)
    add(make_paper([('FOUR HUNDRED THEBANS', 27)], 510, 260), 4300, 1278.0, -2, 265.75)
    add(make_card(IMG["thebes"], 365), 4300, 1783.0, 2, 265.75)
    # ---- CH 5 ----
    add(make_paper([('SPARTA OR', 31), ('ONE OF HER KINGS', 27)], 510, 260), 4300, 2288.0, 2, 272.40)
    add(make_card(IMG["delphi_pronaia"], 850), 4300, 2658.0, -2, 272.40)
    add(make_paper([('THE ORACLE', 31), ('AT DELPHI', 27)], 510, 260), 4300, 3028.0, -2, 272.92)
    add(make_card(IMG["delphi_theatre"], 850), 4300, 3491.5, -2, 272.92)
    add(make_card(IMG["seal"], 850), 4300, 4119.5, 2, 293.66)
    add(make_paper([('LEONIDAS', 31), ('WAS KILLED', 27)], 510, 260), 4300, 4594.0, 2, 298.74)
    add(make_card(IMG["hoplite_vase"], 436), 4300, 5099.0, -2, 300.22)
    add(make_paper([('THE FIGHT', 31), ('OVER THE BODY', 27)], 510, 260), 4300, 5604.0, -2, 303.81)
    add(make_paper([('TWO BROTHERS', 31), ('OF XERXES DIED', 27)], 510, 260), 5250, 5720.0, 2, 313.31)
    add(make_paper([('THE HILL', 31), ('KOLONOS', 31)], 510, 260), 5250, 5410.0, 2, 318.24)
    add(make_card(IMG["arrowheads"], 850), 5250, 4911.0, 2, 318.24)
    add(make_card(IMG["archers"], 488), 5250, 4217.0, -2, 338.27)
    add(make_paper([('SHOT DOWN', 31), ('WITH ARROWS', 27)], 510, 260), 5250, 3712.0, 2, 342.68)
    add(make_card(IMG["pass_dodwell"], 850), 5250, 3253.5, 2, 347.64)
    add(make_paper([('THE BODY', 31), ('ON A STAKE', 27)], 510, 260), 5250, 2795.0, -2, 354.68)
    add(make_paper([('THE KING', 31), ('REGRETTED IT', 27)], 510, 260), 5250, 2485.0, 2, 357.52)
    add(make_paper([('FOUR THOUSAND GREEKS', 24), ('TWENTY THOUSAND PERSIANS', 24)], 510, 260), 5250, 2175.0, -2, 363.77)
    # ---- CH 2 ----
    add(make_card(IMG["thracian_warriors"], 596), 5250, 1670.0, -2, 363.77)
    add(make_paper([('THE TRUE NUMBERS', 31), ('WILL NEVER BE KNOWN', 24)], 510, 260), 5250, 1165.0, 2, 366.74)
    add(make_card(IMG["boeotia"], 850), 5250, 680.5, 2, 382.86)
    add(make_paper([('GREECE HAD LOST', 31), ('EVERYTHING', 27)], 510, 260), 6200, 280.0, 2, 389.76)
    add(make_paper([('ATHENS', 31), ('BURNED', 31)], 510, 260), 6200, 590.0, -2, 390.11)
    add(make_card(IMG["athens"], 850), 6200, 1035.5, 2, 390.11)
    add(make_card(IMG["trireme"], 850), 6200, 1634.5, -2, 399.68)
    # ---- CH 5 ----
    add(make_card(IMG["themistocles"], 448), 6200, 2293.0, -2, 402.13)
    add(make_paper([('THE TRAP', 31), ('AT SALAMIS', 27)], 510, 260), 6200, 2798.0, 2, 403.16)
    add(make_card(IMG["salamis"], 850), 6200, 3262.5, 2, 414.48)
    add(make_paper([('TWO HUNDRED SHIPS', 27), ('TAKEN OR SUNK', 27)], 510, 260), 6200, 3727.0, 2, 417.31)
    add(make_card(IMG["salamis_map"], 850), 6200, 4191.5, 2, 417.31)
    add(make_paper([('MARDONIUS KILLED', 31), ('AT PLATAEA · 479 BC', 24)], 510, 260), 6200, 4656.0, 2, 425.59)
    add(make_card(IMG["plataea_wall"], 850), 6200, 5119.5, -2, 425.59)
    add(make_card(IMG["plataea"], 850), 7150, 5635.0, -2, 437.60)
    add(make_paper([('MYCALE', 31), ('SAME DAY · DOUBTED', 27)], 510, 260), 7150, 5240.0, 2, 441.09)
    add(make_card(IMG["mycale"], 850), 7150, 4821.0, 2, 445.49)
    add(make_paper([('HERODOTUS', 31), ('OF HALICARNASSUS', 24)], 510, 260), 7150, 4402.0, -2, 458.08)
    add(make_card(IMG["herodotus"], 432), 7150, 3897.0, -2, 458.08)
    add(make_card(IMG["halicarnassus"], 850), 7150, 3240.0, -2, 458.99)
    add(make_paper([('THE FIRST HISTORY', 31)], 510, 260), 7150, 2778.0, 2, 465.80)
    add(make_paper([('FIVE MILLION', 31), ('SAYS HERODOTUS', 27)], 510, 260), 7150, 2468.0, -2, 476.38)
    add(make_card(IMG["persepolis"], 850), 7150, 1968.5, 2, 476.38)
    # ---- CH 2 ----
    add(make_paper([('FOUR MILLION', 31), ('SAYS SIMONIDES', 27)], 510, 260), 7150, 1469.0, -2, 480.32)
    add(make_paper([('EIGHT HUNDRED THOUSAND', 24), ('SAYS CTESIAS', 27)], 510, 260), 7150, 1159.0, 2, 486.46)
    add(make_paper([('THE TRUE FIGURE', 31), ('120,000–300,000', 27)], 510, 260), 7150, 849.0, 2, 492.65)
    add(make_paper([('SEVEN THOUSAND MEN', 27)], 510, 260), 7150, 539.0, -2, 500.85)
    add(make_card(IMG["alabastron"], 650), 8100, 475.0, -2, 500.85)
    add(make_paper([('DIODORUS AND PAUSANIAS', 24), ('SAY MORE', 27)], 510, 260), 8100, 980.0, 2, 504.85)
    add(make_card(IMG["epitaph"], 850), 8100, 1442.0, 2, 514.46)
    add(make_paper([('THE STONE LION', 31), ('IS LOST', 27)], 510, 260), 8100, 1904.0, -2, 517.90)
    # ---- CH 5 ----
    add(make_paper([('GO TELL THE SPARTANS', 27), ('STRANGER PASSING BY', 24)], 510, 260), 8100, 2214.0, 2, 529.12)
    add(make_card(IMG["sparta_theatre"], 850), 8100, 2677.5, -2, 535.33)
    add(make_paper([('THE BONES', 31), ('CAME HOME', 27)], 510, 260), 8100, 3141.0, 2, 536.55)
    add(make_card(IMG["sparta_ruins"], 850), 8100, 3602.5, -2, 537.80)
    add(make_card(IMG["monument"], 850), 8100, 4253.0, 2, 557.19)
    add(make_paper([('THE SEA DREW BACK', 31), ('THE ROAD IS WIDE', 27)], 510, 260), 8100, 4752.0, 2, 559.24)
    add(make_card(IMG["sparta_museum"], 472), 8100, 5257.0, -2, 566.37)
    add(make_card(IMG["eurotas"], 850), 9050, 5566.5, -2, 571.19)
    add(make_card(IMG["taygetus"], 850), 9050, 4949.5, -2, 572.48)
    add(make_paper([('RAISED IN', 31), ('1997', 34)], 510, 260), 9050, 4486.0, 2, 577.27)
    add(make_card(IMG["herodotus_ms"], 850), 9050, 4029.5, 2, 588.88)
    add(make_paper([('A FILM FROM 2006', 31), ('IS NOT HISTORY', 27)], 510, 260), 9050, 3573.0, 2, 589.99)
    add(make_paper([('SALAMIS AND PLATAEA', 27), ('WON THE WAR', 27)], 510, 260), 9050, 3263.0, -2, 606.01)
    add(make_card(IMG["pass_plan"], 419), 9050, 2758.0, -2, 606.01)
    add(make_paper([('WITHOUT THE THREE DAYS', 24), ('THE WAR WAS LOST', 27)], 510, 260), 9050, 2253.0, 2, 606.81)
    # ---- CH 2 ----
    add(make_card(IMG["kolonos"], 850), 9050, 1810.5, 2, 618.62)
    add(make_paper([('THE EMPIRE', 31), ('IS DUST', 27)], 510, 260), 9050, 1368.0, 2, 625.99)
    add(make_paper([('THE 300 SPARTANS', 31), ('WHO HELD THE WORLD', 24), ('FOR 3 DAYS', 31)], 510, 260), 9050, 1058.0, -2, 634.58)
    # 4 KILLED stamps on place photos (coastline, arrowheads,
    # salamis, plataea), never bodies — see STAMPS.
    return [
            (make_stamp("KILLED"), (500, 469.0), -12, 170.13, None),
            (make_stamp("KILLED"), (5250, 4911.0), -12, 336.98, None),
            (make_stamp("KILLED"), (6200, 3262.5), -12, 416.06, None),
            (make_stamp("KILLED"), (7150, 5635.0), -12, 438.77, None),
           ]

SHAKE_TIMES = (170.13, 336.98, 416.06, 438.77)  # 4 KILLED stamps (Thermopylae)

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
        # (Thermopylae) NO RGB split on stamp slams (positional shake only).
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
