"""Jack Ma v4 — board engine (HUB-AND-SPOKE REBUILD, 2026-11-29).

v4 rebuilds the board as 15 clusters (snake grid, photos top row /
papers bottom row) with hub-and-spoke ropes + a top rail, re-planned
camera holds that frame each cluster with margin (full-rect framing:
no photo or paper TEXT cut at the frame edge), per-year camera
pull-backs so year cards sit on empty board, searched tag-bar
placement (never on a photo or paper text), tags that fade and never
return at the reveal, and a visible tag bar (light charcoal + cream
outline). See jackma-v2-fix/gen_v4.py for the generator.

Jack Ma v2 — board engine (REBUILD under all the new rules, 2026-11-29).

"Jack Ma Vanished for 3 Months — Then China Took His Empire" — one
continuous camera over one 10700x6000 board world, five chapter regions,
pinned photo/paper cards, typewriter tags, red strings/circles/routes, NO
KILLED stamps (no one was killed), chapter/title screen cards, grain +
vignette. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

WHAT CHANGED FROM v1 (the v1 plan predates the rules below, so the plan was
rebuilt, not patched):
 1. Card plan rebuilt (card_specs_v2.py): 91 cards — 54 photos, 37 papers
    (v1: 84 cards, 10 photos, 74 papers). Photos 700 wide, papers support.
    Every line starts with a photo (except the two vintage-insert lines,
    which keep one fallback paper each). Cards are packed in narration
    order into columns (strict fill, 150px gaps); the L40 thesis cards are
    stacked in their own last column so the reveal frames one region.
 2. Camera rebuilt as WIDE HOLDS: the camera holds a board region (a
    section of 2-4 cards, 12-20 s) at zoom 0.55-0.95 with a slow push-in,
    then moves quickly (0.5 s) to the next region. A hold key keeps the
    camera on the region until the section's last card has landed. No
    tight single-paper shots; no long bare-board pans. The map visit
    (337.10) and the reveal (611.19, L40 region wide) are special keys.
 3. Bold year cards (Kaz YEAR_CARD): 21 screen overlays — a big bold serif
    year (170pt at the top of the frame, 140pt under a chapter card) with dim
    between rules, at the exact spoken moment, holding 2.8 s. Years never
    appear only as small paper text.
 4. Typewriter tags made visible: 46px Courier Prime Bold, typing 10
    chars/s with a blinking cursor, on black bars with a red leader line.
    Wide holds keep each tag in frame while it types.
 5. Pictures for every place/person named: 23 real Commons photos (15 v1
    + 8 new: Ma 2017, Ma Davos 2018, Shanghai skyline, Pudong/Bund,
    Harvard Yard, Xi 2024, Shanghai towers, KFC Hangzhou). Daniel Zhang
    and Governor Yi Gang have no verified portrait on Commons — those
    moments show Ma / the Bund photo with the name on a paper card.

Kept from v1 (unchanged): script, voice (Liam 1.0, 648.12 s), captions
(762 events, offset 0.0), title, chapters, vintage inserts (speech
[8874,9226), vanished [10987,11437)), film constants (DUR 648.12,
19,444 frames, 30fps, 8 chunks), marks (X1/X2/U1/U2/U3), map + route,
B&W by construction, no KILLED stamps, no cards at the start.
"""


import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    alibaba_binjiang="alibaba_binjiang.jpg",
    alibaba_hq="alibaba_hq.jpg",
    china_map="china_map.png",
    great_hall="great_hall.jpg",
    gulfstream="gulfstream.jpg",
    hainan="hainan.jpg",
    hangzhou="hangzhou.jpg",
    harvard_yard="harvard_yard.jpg",
    hong_kong_exchange="hong_kong_exchange.jpg",
    jack_ma_2007="jack_ma_2007.jpg",
    jack_ma_2008="jack_ma_2008.jpg",
    jack_ma_2017="jack_ma_2017.jpg",
    jack_ma_2018="jack_ma_2018.jpg",
    jack_ma_davos2018="jack_ma_davos2018.jpg",
    jack_ma_stgallen="jack_ma_stgallen.jpg",
    kfc_hangzhou="kfc_hangzhou.jpg",
    nyse="nyse.jpg",
    pudong_bund="pudong_bund.jpg",
    rural_school="rural_school.jpg",
    shanghai_bund="shanghai_bund.jpg",
    shanghai_skyline="shanghai_skyline.jpg",
    shanghai_towers="shanghai_towers.jpg",
    taobao_city="taobao_city.jpg",
    xi_jinping_2024="xi_jinping_2024.jpg",
    hangzhou_qiantang="hangzhou_qiantang.jpg",
    hangzhou_lingyin="hangzhou_lingyin.jpg",
    hangzhou_brokenbridge="hangzhou_brokenbridge.jpg",
    hangzhou_qianjiang="hangzhou_qianjiang.jpg",
    alibaba_binjiang2021="alibaba_binjiang2021.jpg",
    alibaba_chaoyang="alibaba_chaoyang.jpg",
    alibaba_taiwan="alibaba_taiwan.jpg",
    alibaba_xiongan="alibaba_xiongan.jpg",
    alibaba_shenzhen="alibaba_shenzhen.jpg",
    alibaba_beijing_hq="alibaba_beijing_hq.jpg",
    alibaba_chaoyang_street="alibaba_chaoyang_street.jpg",
    alibaba_xixi4="alibaba_xixi4.jpg",
    alibaba_chaoyang_b="alibaba_chaoyang_b.jpg",
    sh_lujiazui_night="sh_lujiazui_night.jpg",
    sh_pudong_pano="sh_pudong_pano.jpg",
    sh_lujiazui_2017="sh_lujiazui_2017.jpg",
    sh_bund_night25="sh_bund_night25.jpg",
    sh_pearl_mottl="sh_pearl_mottl.jpg",
    sh_swfc_2024="sh_swfc_2024.jpg",
    sh_pearl_ermell="sh_pearl_ermell.jpg",
    sh_bluehour_swfc="sh_bluehour_swfc.jpg",
    sh_nanjing_rd="sh_nanjing_rd.jpg",
    sh_yugarden="sh_yugarden.jpg",
    sh_bund_night23="sh_bund_night23.jpg",
    sh_bund_night26="sh_bund_night26.jpg",
    ma_am2018_a="ma_am2018_a.jpg",
    ma_am2018_b="ma_am2018_b.jpg",
    ma_tianjin2008="ma_tianjin2008.jpg",
    ma_tianjin2008b="ma_tianjin2008b.jpg",
    ma_press2007="ma_press2007.jpg",
    nyse_floor="nyse_floor.jpg",
    beijing_tiananmen02="beijing_tiananmen02.jpg",
    rural_guangxi="rural_guangxi.jpg",
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "china_map.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "china_map.png")

W, H, FPS = 1920, 1080, 30
DUR = 648.12  # 19,444 frames; voice 648.12, no prepend (no warning/disclaimer cards)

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
WW, WH = 20600, 7100
R = 2.0  # card pixels per world unit
REVEAL_T = 611.19  # network reveal (L40 start) — v4: tags fade at
    # t0+7 and NEVER return (the reveal-return line is deleted)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# China provinces map (549x448): natural aspect 1500x1225 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# China map, second view (same map reused): natural aspect 1100x898 at (275,2150). Both grayscale
    # (see 3). Region panels: ch2 Paper Press cream grid, ch4 charcoal
    # scrapbook, ch5 black coda; ch3 is the second map panel itself.
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# Pins measured off the maps (estimates — verify at stills).
# China provinces map (549x448): Hangzhou, Shanghai, Beijing, Hainan.
# The second view is the same map — no separate pins there.
HANGZHOU = _us_xy(0.81, 0.64)    # Hangzhou (nudged down-left)
SHANGHAI = _us_xy(0.84, 0.56)  # Shanghai (nudged up-right)
BEIJING = _us_xy(0.71, 0.31)  # Beijing
HAINAN = _us_xy(0.55, 0.93)  # Hainan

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
    # China map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # v4: second map view removed (duplicate, never visited).
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    # v4: no chapter panels (Ghosn v4: the huge cream panel dominated
    # early frames and clashed with the dark-board look) and no second
    # map view (duplicate map, never visited by the camera).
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
     (0.00, 3620.0, 1250.0, 0.6266, -2),
     (0.28, 3621.1, 1250.0, 0.6266, -2),
     (3.30, 3622.4, 1250.0, 0.6269, -2),
     (4.10, 3700.0, 902.7, 1.8020, 0),
     (8.91, 3700.0, 902.7, 1.8380, 0),
     (9.71, 3660.9, 1250.0, 0.6354, -2),
     (10.11, 3664.8, 1250.0, 0.6363, -2),
     (10.91, 2592.0, 902.7, 1.3220, 0),
     (17.49, 2592.0, 902.7, 1.3484, 0),
     (18.29, 3698.4, 994.4, 0.5365, -0.3),
     (18.39, 3700.0, 950.0, 0.5200, 0),
     (21.39, 3700.0, 950.0, 0.5200, 0),
     (21.69, 3703.2, 1250.0, 0.6529, -2),
     (21.79, 3703.2, 1250.0, 0.6529, -2),
     (22.59, 4808.0, 917.8, 1.3220, 0),
     (32.44, 4808.0, 917.8, 1.3484, 0),
     (33.24, 3757.7, 1250.0, 0.6681, -2),
     (41.20, 3778.1, 1250.0, 0.6738, -2),
     (41.70, 7500.0, 1250.0, 0.6182, 2),
     (42.50, 7500.0, 1250.0, 0.6182, 2),
     (43.30, 7560.0, 917.2, 1.6220, 0),
     (51.69, 7560.0, 917.2, 1.6544, 0),
     (52.49, 7491.6, 1250.0, 0.6241, 2),
     (52.79, 7490.9, 1250.0, 0.6245, 2),
     (53.59, 6392.0, 917.2, 1.3190, 0),
     (62.57, 6392.0, 917.2, 1.3454, 0),
     (63.37, 7497.5, 985.9, 0.5350, 0.3),
     (63.47, 7500.0, 940.0, 0.5200, 0),
     (66.47, 7500.0, 940.0, 0.5200, 0),
     (66.77, 7494.1, 1250.0, 0.6367, 2),
     (66.87, 7494.1, 1250.0, 0.6367, 2),
     (67.67, 8428.0, 871.1, 1.7360, 0),
     (80.50, 8428.0, 871.1, 1.7707, 0),
     (81.30, 7538.3, 1250.0, 0.6512, 2),
     (81.60, 7540.9, 1250.0, 0.6520, 2),
     (82.40, 8480.0, 1662.1, 1.1240, 0),
     (94.46, 8480.0, 1662.1, 1.1465, 0),
     (95.26, 7578.5, 1250.0, 0.6646, 2),
     (95.36, 7578.5, 1250.0, 0.6646, 2),
     (95.86, 11300.0, 1250.0, 0.5244, -2),
     (96.40, 11222.3, 1250.0, 0.5244, -2),
     (96.70, 11300.0, 960.0, 0.5200, 0),
     (99.70, 11300.0, 960.0, 0.5200, 0),
     (100.00, 11237.9, 1250.0, 0.5246, -2),
     (100.10, 11237.9, 1250.0, 0.5246, -2),
     (100.90, 10192.0, 904.0, 1.3100, 0),
     (115.40, 10192.0, 904.0, 1.3362, 0),
     (116.20, 11326.8, 1250.0, 0.5479, -2),
     (116.50, 11328.7, 1250.0, 0.5484, -2),
     (117.30, 12408.0, 873.5, 1.3220, 0),
     (120.00, 12408.0, 873.5, 1.3484, 0),
     (120.80, 11344.3, 1250.0, 0.5526, -2),
     (121.20, 11344.8, 1250.0, 0.5527, -2),
     (122.00, 10671.0, 1597.3, 1.4060, 0),
     (124.60, 10671.0, 1597.3, 1.4341, 0),
     (125.40, 11306.9, 968.9, 0.5248, -0.3),
     (125.50, 11300.0, 920.0, 0.5200, 0),
     (128.50, 11300.0, 920.0, 0.5200, 0),
     (128.80, 11362.1, 1250.0, 0.5540, -2),
     (129.71, 11366.0, 1250.0, 0.5540, -2),
     (130.01, 11300.0, 920.0, 0.5200, 0),
     (132.65, 11300.0, 920.0, 0.5200, 0),
     (132.95, 15100.0, 890.0, 0.5200, 0),
     (133.31, 15021.7, 1250.0, 0.5887, 2),
     (133.75, 15021.8, 1250.0, 0.5887, 2),
     (134.55, 15100.0, 873.5, 1.7990, 0),
     (137.54, 15100.0, 873.5, 1.8350, 0),
     (138.34, 15091.7, 943.3, 0.5298, 0.3),
     (138.44, 15100.0, 890.0, 0.5200, 0),
     (141.44, 15100.0, 890.0, 0.5200, 0),
     (141.74, 15061.2, 1250.0, 0.5931, 2),
     (141.84, 15061.2, 1250.0, 0.5931, 2),
     (142.64, 13992.0, 888.6, 1.3220, 0),
     (145.44, 13992.0, 888.6, 1.3484, 0),
     (146.24, 15066.4, 1250.0, 0.5965, 2),
     (146.54, 15067.5, 1250.0, 0.5973, 2),
     (147.34, 16208.0, 873.5, 1.3220, 0),
     (157.44, 16208.0, 873.5, 1.3484, 0),
     (158.24, 15145.5, 1250.0, 0.6510, 2),
     (158.54, 15145.7, 1250.0, 0.6511, 2),
     (159.04, 15040.0, 1626.5, 1.5190, 0),
     (159.51, 15040.0, 1626.5, 1.5494, 0),
     (160.01, 15192.0, 968.9, 0.5022, 0.3),
     (160.11, 15200.0, 920.0, 0.4800, 0),
     (163.11, 15200.0, 920.0, 0.4800, 0),
     (163.41, 15162.6, 1250.0, 0.6533, 2),
     (166.62, 15177.7, 1250.0, 0.6535, 2),
     (167.12, 18900.0, 1250.0, 0.6343, -2),
     (167.92, 18900.0, 1250.0, 0.6343, -2),
     (168.72, 18980.0, 975.0, 1.5620, 0),
     (171.08, 18980.0, 975.0, 1.5932, 0),
     (171.88, 18903.0, 1250.0, 0.6364, -2),
     (172.28, 18903.9, 1250.0, 0.6369, -2),
     (173.08, 17792.0, 975.0, 1.3260, 0),
     (181.44, 17792.0, 975.0, 1.3525, 0),
     (182.24, 18957.6, 1250.0, 0.6742, -2),
     (182.54, 18958.4, 1250.0, 0.6748, -2),
     (183.34, 19868.0, 975.0, 1.6230, 0),
     (187.20, 19868.0, 975.0, 1.6555, 0),
     (188.00, 18909.3, 1054.1, 0.5408, -0.3),
     (188.10, 18900.0, 1020.0, 0.5200, 0),
     (190.04, 18900.0, 1020.0, 0.5200, 0),
     (190.34, 18900.0, 3220.0, 0.5200, 0),
     (191.10, 18900.0, 3220.0, 0.5200, 0),
     (191.40, 18824.2, 3550.0, 0.6067, 2),
     (197.84, 18832.9, 3550.0, 0.6109, 2),
     (198.64, 18860.0, 3220.0, 1.7150, 0),
     (200.61, 18860.0, 3220.0, 1.7493, 0),
     (201.41, 18856.7, 3550.0, 0.6227, 2),
     (201.71, 18859.8, 3550.0, 0.6242, 2),
     (202.51, 17992.0, 3220.0, 1.8950, 0),
     (211.59, 17992.0, 3220.0, 1.9329, 0),
     (212.39, 18913.3, 3550.0, 0.6516, 2),
     (213.64, 18913.4, 3550.0, 0.6516, 2),
     (213.94, 18900.0, 3220.0, 0.5200, 0),
     (216.94, 18900.0, 3220.0, 0.5200, 0),
     (217.24, 18927.8, 3550.0, 0.6610, 2),
     (217.73, 18927.8, 3550.0, 0.6610, 2),
     (218.53, 18686.0, 3948.6, 1.4080, 0),
     (219.77, 18686.0, 3948.6, 1.4362, 0),
     (220.57, 18931.6, 3550.0, 0.6616, 2),
     (220.87, 18932.7, 3550.0, 0.6618, 2),
     (221.67, 19944.0, 3948.6, 1.3240, 0),
     (228.87, 19944.0, 3948.6, 1.3505, 0),
     (229.67, 18978.0, 3550.0, 0.6694, 2),
     (229.77, 18978.0, 3550.0, 0.6694, 2),
     (230.27, 15100.0, 3550.0, 0.6163, -2),
     (230.59, 15100.0, 3310.0, 0.5200, 0),
     (233.59, 15100.0, 3310.0, 0.5200, 0),
     (233.89, 15036.2, 3550.0, 0.6165, -2),
     (233.99, 15036.2, 3550.0, 0.6165, -2),
     (234.59, 15040.0, 3229.3, 1.6260, 0),
     (236.10, 15040.0, 3229.3, 1.6585, 0),
     (236.70, 15052.1, 3550.0, 0.6181, -2),
     (237.78, 15053.6, 3550.0, 0.6182, -2),
     (238.08, 15100.0, 3310.0, 0.5200, 0),
     (241.08, 15100.0, 3310.0, 0.5200, 0),
     (241.38, 15069.7, 3550.0, 0.6225, -2),
     (249.94, 15108.7, 3550.0, 0.6442, -2),
     (250.74, 16208.0, 3229.3, 1.3220, 0),
     (257.74, 16208.0, 3229.3, 1.3484, 0),
     (258.54, 15106.8, 3320.0, 0.5394, -0.3),
     (258.64, 15100.0, 3280.0, 0.5200, 0),
     (261.64, 15100.0, 3280.0, 0.5200, 0),
     (261.94, 15161.7, 3550.0, 0.6671, -2),
     (265.52, 15177.8, 3550.0, 0.6673, -2),
     (266.02, 11300.0, 3550.0, 0.6264, 2),
     (267.18, 11300.0, 3550.0, 0.6264, 2),
     (267.98, 11300.0, 3275.0, 1.8020, 0),
     (270.35, 11300.0, 3275.0, 1.8380, 0),
     (271.15, 11300.0, 3550.0, 0.6277, 2),
     (271.45, 11300.0, 3550.0, 0.6279, 2),
     (272.25, 10192.0, 3275.0, 1.3220, 0),
     (278.79, 10192.0, 3275.0, 1.3484, 0),
     (279.59, 11300.4, 3550.0, 0.6456, 2),
     (279.99, 11300.5, 3550.0, 0.6463, 2),
     (280.79, 12408.0, 3275.0, 1.3190, 0),
     (287.14, 12408.0, 3275.0, 1.3454, 0),
     (287.94, 11300.1, 3328.5, 0.5376, 0.3),
     (288.04, 11300.0, 3290.0, 0.5200, 0),
     (291.04, 11300.0, 3290.0, 0.5200, 0),
     (291.34, 11313.9, 3550.0, 0.6605, 2),
     (308.66, 11378.1, 3550.0, 0.6735, 2),
     (309.16, 7500.0, 3550.0, 0.4400, -2),
     (309.96, 7500.0, 3550.0, 0.4400, -2),
     (310.76, 7580.0, 3186.3, 1.5650, 0),
     (324.56, 7580.0, 3186.3, 1.5963, 0),
     (325.36, 7474.6, 3550.0, 0.4428, 0.9),
     (325.76, 7473.6, 3550.0, 0.4429, 1.01),
     (326.56, 6392.0, 3188.6, 1.3220, 0),
     (335.70, 6392.0, 3188.6, 1.3484, 0),
     (336.50, 7465.0, 3550.0, 0.4439, 2),
     (336.60, 7465.0, 3550.0, 0.4439, 2),
     (337.10, 1640.0, 932.0, 1.5000, 2),
     (341.58, 7466.0, 3550.0, 0.4465, 2),
     (345.04, 7466.1, 3550.0, 0.4465, 1.99),
     (345.84, 8408.0, 3173.5, 1.8040, 0),
     (354.83, 8408.0, 3173.5, 1.8401, 0),
     (355.63, 7473.5, 3550.0, 0.4485, 1.3),
     (362.73, 7491.1, 3550.0, 0.4534, -0.35),
     (363.53, 7700.0, 3971.1, 1.0790, 0),
     (365.33, 7700.0, 3971.1, 1.1006, 0),
     (366.13, 7499.2, 3550.0, 0.4556, -1.09),
     (381.44, 7508.9, 3550.0, 0.4583, -2),
     (381.94, 3700.0, 3550.0, 0.6341, 2),
     (382.74, 3700.0, 3550.0, 0.6341, 2),
     (383.54, 3900.0, 3275.0, 1.0820, 0),
     (393.15, 3900.0, 3275.0, 1.1036, 0),
     (393.95, 3742.5, 3550.0, 0.6712, 2),
     (394.25, 3745.2, 3550.0, 0.6736, 2),
     (395.05, 2732.0, 3275.0, 1.6220, 0),
     (404.18, 2732.0, 3275.0, 1.6544, 0),
     (404.98, 3776.6, 3550.0, 0.7025, 2),
     (405.08, 3776.6, 3550.0, 0.7025, 2),
     (405.58, 3700.0, 5850.0, 0.5434, -2),
     (406.38, 3699.9, 5850.0, 0.5434, -2),
     (407.18, 3700.0, 5474.2, 1.8900, 0),
     (416.86, 3700.0, 5474.2, 1.9278, 0),
     (417.66, 3692.7, 5560.4, 0.5235, -0.3),
     (417.76, 3700.0, 5510.0, 0.5200, 0),
     (420.76, 3700.0, 5510.0, 0.5200, 0),
     (421.06, 3659.8, 5850.0, 0.5454, -2),
     (421.16, 3659.8, 5850.0, 0.5454, -2),
     (421.96, 2792.0, 5485.6, 1.7530, 0),
     (434.10, 2792.0, 5485.6, 1.7881, 0),
     (434.90, 3698.7, 5582.2, 0.5292, -0.51),
     (435.02, 3700.0, 5490.0, 0.5200, 0),
     (438.02, 3700.0, 5490.0, 0.5200, 0),
     (438.32, 3704.2, 5850.0, 0.5622, -2),
     (438.42, 3704.2, 5850.0, 0.5622, -2),
     (439.22, 4808.0, 5418.6, 1.0790, 0),
     (451.08, 4808.0, 5418.6, 1.1006, 0),
     (451.88, 3734.6, 5850.0, 0.5678, -2),
     (452.28, 3737.4, 5850.0, 0.5683, -2),
     (453.08, 4265.0, 6282.1, 1.0790, 0),
     (466.43, 4265.0, 6282.1, 1.1006, 0),
     (467.23, 3778.7, 5850.0, 0.5760, -2),
     (467.33, 3778.7, 5850.0, 0.5760, -2),
     (467.83, 7500.0, 5850.0, 0.6633, 2),
     (468.63, 7500.0, 5850.0, 0.6633, 2),
     (469.43, 7420.0, 5575.0, 1.5660, 0),
     (483.83, 7420.0, 5575.0, 1.5973, 0),
     (484.63, 7496.6, 5850.0, 0.6660, 2),
     (487.26, 7496.6, 5850.0, 0.6660, 2),
     (487.56, 7520.9, 5660.0, 0.5200, 0),
     (490.56, 7520.9, 5660.0, 0.5200, 0),
     (490.86, 7518.5, 5850.0, 0.6678, 2),
     (500.47, 7588.8, 5850.0, 0.6733, 2),
     (501.27, 8608.0, 5575.0, 1.3220, 0),
     (505.23, 8608.0, 5575.0, 1.3484, 0),
     (506.03, 7572.8, 5654.1, 0.5404, 0.3),
     (506.13, 7567.3, 5620.0, 0.5200, 0),
     (509.13, 7567.3, 5620.0, 0.5200, 0),
     (509.43, 7618.6, 5850.0, 0.6751, 2),
     (518.45, 7648.4, 5850.0, 0.6754, 2),
     (518.95, 11300.0, 5850.0, 0.4504, -2),
     (519.75, 11300.0, 5850.0, 0.4504, -2),
     (520.55, 11300.0, 5502.7, 1.8020, 0),
     (522.79, 11300.0, 5502.7, 1.8380, 0),
     (523.59, 11299.8, 5850.0, 0.4506, -2),
     (523.89, 11299.8, 5850.0, 0.4506, -2),
     (524.69, 10192.0, 5502.7, 1.3230, 0),
     (540.38, 10192.0, 5502.7, 1.3495, 0),
     (541.18, 11401.1, 5594.4, 0.4761, -0.3),
     (541.28, 11419.5, 5550.0, 0.4800, 0),
     (544.28, 11419.5, 5550.0, 0.4800, 0),
     (544.58, 11314.0, 5850.0, 0.4570, -2),
     (544.68, 11314.0, 5850.0, 0.4570, -2),
     (545.48, 12408.0, 5517.9, 1.3190, 0),
     (558.89, 12408.0, 5517.9, 1.3454, 0),
     (559.69, 11283.5, 5594.4, 0.4782, -0.3),
     (559.79, 11264.4, 5550.0, 0.4800, 0),
     (562.79, 11264.4, 5550.0, 0.4800, 0),
     (563.09, 11406.7, 5850.0, 0.4688, -2),
     (563.19, 11406.7, 5850.0, 0.4688, -2),
     (563.99, 11360.0, 6300.4, 1.0820, 0),
     (576.25, 11360.0, 6300.4, 1.1036, 0),
     (577.05, 11449.1, 5850.0, 0.4699, -2),
     (577.15, 11449.1, 5850.0, 0.4699, -2),
     (577.49, 14611.1, 5850.0, 0.6184, 1),
     (577.79, 15100.0, 5620.0, 0.5200, 0),
     (580.79, 15100.0, 5620.0, 0.5200, 0),
     (581.09, 15037.1, 5850.0, 0.6449, 2),
     (581.19, 15037.1, 5850.0, 0.6449, 2),
     (581.99, 15300.0, 5593.1, 1.1020, 0),
     (594.77, 15300.0, 5593.1, 1.1240, 0),
     (595.57, 15100.7, 5654.1, 0.5419, 0.3),
     (595.67, 15100.0, 5620.0, 0.5200, 0),
     (598.67, 15100.0, 5620.0, 0.5200, 0),
     (598.97, 15122.0, 5850.0, 0.7032, 2),
     (599.94, 15122.1, 5850.0, 0.7032, 2),
     (600.74, 14152.0, 5575.0, 1.6920, 0),
     (609.79, 14152.0, 5575.0, 1.7258, 0),
     (610.59, 15177.6, 5850.0, 0.7166, 2),
     (610.69, 15177.6, 5850.0, 0.7166, 2),
     (611.19, 18900.0, 5850.0, 0.4400, 0),
     (634.55, 10300.0, 3550.0, 0.0930, 0),
     (643.12, 10300.0, 3550.0, 0.1020, 0),
     (648.12, 10300.0, 3550.0, 0.0930, 0),
    ]
# PUNCHINS (v4.2): (move_start, hold_start, hold_end, return_end,
#   photo img, punch z, punch centre cx, cy). The audit's checks
#   29/33/34/37/38/39/40 read this list. Hold = camera at punch z.
PUNCHINS = [
    (3.30, 4.10, 8.91, 9.71, 'jack_ma_2018', 1.8020, 3700.0, 902.7),
    (10.11, 10.91, 17.49, 18.29, 'hangzhou', 1.3220, 2592.0, 902.7),
    (21.79, 22.59, 32.44, 33.24, 'hangzhou_qiantang', 1.3220, 4808.0, 917.8),
    (42.50, 43.30, 51.69, 52.49, 'kfc_hangzhou', 1.6220, 7560.0, 917.2),
    (52.79, 53.59, 62.57, 63.37, 'jack_ma_2007', 1.3190, 6392.0, 917.2),
    (66.87, 67.67, 80.50, 81.30, 'jack_ma_2008', 1.7360, 8428.0, 871.1),
    (81.60, 82.40, 94.46, 95.26, 'hangzhou_lingyin', 1.1240, 8480.0, 1662.1),
    (100.10, 100.90, 115.40, 116.20, 'alibaba_hq', 1.3100, 10192.0, 904.0),
    (116.50, 117.30, 120.00, 120.80, 'alibaba_binjiang2021', 1.3220, 12408.0, 873.5),
    (121.20, 122.00, 124.60, 125.40, 'taobao_city', 1.4060, 10671.0, 1597.3),
    (133.75, 134.55, 137.54, 138.34, 'alibaba_chaoyang', 1.7990, 15100.0, 873.5),
    (141.84, 142.64, 145.44, 146.24, 'alibaba_xixi4', 1.3220, 13992.0, 888.6),
    (146.54, 147.34, 157.44, 158.24, 'shanghai_skyline', 1.3220, 16208.0, 873.5),
    (158.54, 159.04, 159.51, 160.01, 'alibaba_chaoyang_b', 1.5190, 15040.0, 1626.5),
    (167.92, 168.72, 171.08, 171.88, 'hangzhou_brokenbridge', 1.5620, 18980.0, 975.0),
    (172.28, 173.08, 181.44, 182.24, 'alibaba_taiwan', 1.3260, 17792.0, 975.0),
    (182.54, 183.34, 187.20, 188.00, 'shanghai_towers', 1.6230, 19868.0, 975.0),
    (197.84, 198.64, 200.61, 201.41, 'nyse', 1.7150, 18860.0, 3220.0),
    (201.71, 202.51, 211.59, 212.39, 'nyse_floor', 1.8950, 17992.0, 3220.0),
    (217.73, 218.53, 219.77, 220.57, 'sh_pudong_pano', 1.4080, 18686.0, 3948.6),
    (220.87, 221.67, 228.87, 229.67, 'jack_ma_2017', 1.3240, 19944.0, 3948.6),
    (233.99, 234.59, 236.10, 236.70, 'ma_am2018_a', 1.6260, 15040.0, 3229.3),
    (249.94, 250.74, 257.74, 258.54, 'alibaba_beijing_hq', 1.3220, 16208.0, 3229.3),
    (267.18, 267.98, 270.35, 271.15, 'hong_kong_exchange', 1.8020, 11300.0, 3275.0),
    (271.45, 272.25, 278.79, 279.59, 'sh_bluehour_swfc', 1.3220, 10192.0, 3275.0),
    (279.99, 280.79, 287.14, 287.94, 'sh_bund_night23', 1.3190, 12408.0, 3275.0),
    (309.96, 310.76, 324.56, 325.36, 'sh_bund_night26', 1.5650, 7580.0, 3186.3),
    (325.76, 326.56, 335.70, 336.50, 'great_hall', 1.3220, 6392.0, 3188.6),
    (345.04, 345.84, 354.83, 355.63, 'sh_pearl_mottl', 1.8040, 8408.0, 3173.5),
    (362.73, 363.53, 365.33, 366.13, 'sh_nanjing_rd', 1.0790, 7700.0, 3971.1),
    (382.74, 383.54, 393.15, 393.95, 'beijing_tiananmen02', 1.0820, 3900.0, 3275.0),
    (394.25, 395.05, 404.18, 404.98, 'sh_swfc_2024', 1.6220, 2732.0, 3275.0),
    (406.38, 407.18, 416.86, 417.66, 'hainan', 1.8900, 3700.0, 5474.2),
    (421.16, 421.96, 434.10, 434.90, 'ma_press2007', 1.7530, 2792.0, 5485.6),
    (438.42, 439.22, 451.08, 451.88, 'rural_school', 1.0790, 4808.0, 5418.6),
    (452.28, 453.08, 466.43, 467.23, 'rural_guangxi', 1.0790, 4265.0, 6282.1),
    (468.63, 469.43, 483.83, 484.63, 'ma_am2018_b', 1.5660, 7420.0, 5575.0),
    (500.47, 501.27, 505.23, 506.03, 'sh_yugarden', 1.3220, 8608.0, 5575.0),
    (519.75, 520.55, 522.79, 523.59, 'sh_lujiazui_2017', 1.8020, 11300.0, 5502.7),
    (523.89, 524.69, 540.38, 541.18, 'alibaba_xiongan', 1.3230, 10192.0, 5502.7),
    (544.68, 545.48, 558.89, 559.69, 'alibaba_chaoyang_street', 1.3190, 12408.0, 5517.9),
    (563.19, 563.99, 576.25, 577.05, 'sh_bund_night25', 1.0820, 11360.0, 6300.4),
    (581.19, 581.99, 594.77, 595.57, 'hangzhou_qianjiang', 1.1020, 15300.0, 5593.1),
    (599.94, 600.74, 609.79, 610.59, 'xi_jinping_2024', 1.6920, 14152.0, 5575.0),
]
# Photos with no punch-in, and why (audited by check 38).
PUNCH_EXCEPTIONS = {
    'alibaba_binjiang': 'no punch window: start 100.10 vs end limit 99.47 (class A, next photo 99.07)',
    'alibaba_shenzhen': 'no punch window: start 128.90 vs end limit 129.91 (class A, next photo 132.95)',
    'harvard_yard': 'no punch window: start 40.34 vs end limit 41.10 (class B, next photo 41.70)',
    'jack_ma_davos2018': 'no punch window: start 237.10 vs end limit 237.98 (class A, next photo 249.14)',
    'jack_ma_stgallen': 'reveal/title sequence — no punch-in; the zoom-out is the treatment (lands after REVEAL_T 611.19)',
    'ma_tianjin2008': 'reveal/title sequence — no punch-in; the zoom-out is the treatment (lands after REVEAL_T 611.19)',
    'ma_tianjin2008b': 'reveal/title sequence — no punch-in; the zoom-out is the treatment (lands after REVEAL_T 611.19)',
    'pudong_bund': 'no punch window: start 267.18 vs end limit 265.42 (class A, next photo 266.02)',
    'sh_lujiazui_night': 'no punch window: start 212.69 vs end limit 213.84 (class A, next photo 216.93)',
    'sh_pearl_ermell': 'no punch window: start 490.96 vs end limit 487.46 (class A, next photo 499.67)',
}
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
# t0+7, NEVER return (v4 reveal fix). Every t0 is an exact word start in
# words.json (line starts, trigger words, or the nearest word start after
# an X completes). Bar placement searched per tag (gen_v4.py): the bar sits
# in the gap below/above its cluster, clear of photos and paper text.
TAGS = [
        ((4089, 903), 'JACK MA', 0.28, (-111, 631)),
        ((2792, 903), 'HANGZHOU', 9.31, (-125, 669)),
        ((4608, 903), 'MA YUN', 20.41, (-97, 496)),
        ((4480, 1597), 'HARVARD', 32.84, (-111, 222)),
        ((7500, 917), 'KFC', 41.70, (-56, 632)),
        ((8657, 917), 'UNITED STATES', 65.60, (-194, 484)),
        ((10392, 874), 'ALIBABA', 99.07, (-111, 517)),
        ((10821, 1597), 'OPEN SESAME', 120.40, (-166, -620)),
        ((11729, 1597), '$25 MILLION', 125.52, (-166, -876)),
        ((14192, 874), 'TAOBAO', 139.87, (-97, 480)),
        ((18900, 975), 'BEAT EBAY', 167.12, (-138, 599)),
        ((17992, 975), 'ALIPAY', 171.48, (-97, 621)),
        ((18900, 3220), 'NEW YORK', 190.34, (-125, 472)),
        ((14441, 3229), 'STEP DOWN', 236.30, (-138, 642)),
        ((15855, 3944), 'SHANGHAI', 264.17, (-125, -804)),
        ((11300, 3275), 'HONG KONG', 266.02, (-138, 566)),
        ((12208, 3275), 'THE BUND', 279.19, (-125, 604)),
        ((7500, 3174), 'PAWNSHOP', 309.16, (-125, 494)),
        ((6592, 3174), 'BEIJING', 324.96, (-111, 491)),
        ((8408, 3174), 'SUSPENDED', 344.24, (-138, 560)),
        ((7500, 3934), 'DEAD IN A DAY', 355.23, (-194, 163)),
        ((3700, 3275), 'BEIJING', 381.94, (-111, 598)),
        ((3700, 5474), 'HAINAN', 405.58, (-97, 603)),
        ((3041, 5474), 'DECEMBER 2020', 417.60, (-194, 491)),
        ((4608, 5474), 'RURAL CHINA', 434.50, (-166, 420)),
        ((4115, 6226), 'THE RETURN', 451.48, (-152, -700)),
        ((6592, 5575), 'THE CRACKDOWN', 484.81, (-194, 600)),
        ((11300, 5503), '$2.8 BILLION FINE', 518.95, (-249, 560)),
        ((12208, 5503), 'GAVE UP CONTROL', 541.06, (-222, 495)),
        ((11300, 6226), '$984 MILLION', 559.41, (-180, -585)),
        ((15100, 5575), 'BACK IN HANGZHOU', 577.65, (-235, 485)),
        ((14441, 5575), 'XI JINPING', 599.14, (-152, 636)),
        ((19159, 5575), 'THE SIGNAL', 612.75, (-152, 421)),
        ((10392, 3275), 'THE THESIS', 639.51, (-152, 99)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
# ROPE GRAPH (v4, hub-and-spoke per board-plan-reference.jpg): one hub
# photo per cluster (the cluster's first photo); a spoke from the hub to
# every other photo in the cluster; a horizontal rail across the top of
# each row (up / across / down segments, rail_y above every photo top);
# vertical row-transition rails (snake order) through the bottom-centre
# paper. Straight ropes, red pins at both endpoints. A rope draws when
# the LATER of its two photos lands (t0 = max t0). One connected
# component. Generated by jackma-v2-fix/gen_v4.py — do not hand-edit.
# (A, B, t0, dur, kind). Kinds: spoke / rail.
LINES = [
    ((3336.0, 902.7), (3156.0, 902.7), 9.31, 1.0, "spoke"),
    ((4064.0, 902.7), (4244.0, 902.7), 20.41, 1.0, "spoke"),
    ((4064.0, 1150.0), (4116.0, 1350.0), 32.84, 1.0, "spoke"),
    ((7136.0, 917.2), (6956.0, 917.2), 51.99, 1.0, "spoke"),
    ((7864.0, 917.2), (8184.0, 917.2), 65.6, 1.0, "spoke"),
    ((7864.0, 1164.6), (7916.0, 1393.8), 80.8, 1.0, "spoke"),
    ((10936.0, 873.5), (10756.0, 873.5), 99.07, 1.0, "spoke"),
    ((11664.0, 873.5), (11844.0, 873.5), 115.7, 1.0, "spoke"),
    ((10936.0, 1084.6), (11185.0, 1386.2), 120.4, 1.0, "spoke"),
    ((11664.0, 1084.6), (11365.0, 1320.8), 125.52, 1.0, "spoke"),
    ((14736.0, 873.5), (14556.0, 873.5), 139.87, 1.0, "spoke"),
    ((15464.0, 873.5), (15644.0, 873.5), 145.74, 1.0, "spoke"),
    ((15100.0, 1150.0), (15100.0, 1350.0), 157.74, 1.0, "spoke"),
    ((18536.0, 975.0), (18356.0, 975.0), 171.48, 1.0, "spoke"),
    ((19264.0, 975.0), (19624.0, 975.0), 181.74, 1.0, "spoke"),
    ((18696.0, 3220.0), (18196.0, 3220.0), 200.91, 1.0, "spoke"),
    ((19104.0, 3220.0), (19444.0, 3220.0), 211.89, 1.0, "spoke"),
    ((18836.0, 3518.6), (18900.0, 3759.6), 216.93, 1.0, "spoke"),
    ((19104.0, 3518.6), (19380.0, 3718.6), 220.07, 1.0, "spoke"),
    ((14736.0, 3229.3), (14416.0, 3229.3), 236.3, 1.0, "spoke"),
    ((15464.0, 3229.3), (15644.0, 3229.3), 249.14, 1.0, "spoke"),
    ((15464.0, 3440.2), (15491.0, 3722.9), 264.17, 1.0, "spoke"),
    ((10936.0, 3275.0), (10756.0, 3275.0), 270.65, 1.0, "spoke"),
    ((11664.0, 3275.0), (11844.0, 3275.0), 279.19, 1.0, "spoke"),
    ((7136.0, 3173.5), (6956.0, 3173.5), 324.96, 1.0, "spoke"),
    ((7864.0, 3173.5), (8214.0, 3173.5), 344.24, 1.0, "spoke"),
    ((7500.0, 3396.4), (7500.0, 3657.5), 355.23, 1.0, "spoke"),
    ((3336.0, 3275.0), (2976.0, 3275.0), 393.45, 1.0, "spoke"),
    ((3496.0, 5474.2), (3016.0, 5474.2), 417.6, 1.0, "spoke"),
    ((3904.0, 5474.2), (4244.0, 5474.2), 434.5, 1.0, "spoke"),
    ((3904.0, 5741.5), (3751.0, 5950.7), 451.48, 1.0, "spoke"),
    ((7136.0, 5575.0), (6786.0, 5575.0), 484.81, 1.0, "spoke"),
    ((7864.0, 5575.0), (8044.0, 5575.0), 499.67, 1.0, "spoke"),
    ((10936.0, 5502.7), (10756.0, 5502.7), 523.09, 1.0, "spoke"),
    ((11664.0, 5502.7), (11844.0, 5502.7), 541.06, 1.0, "spoke"),
    ((11300.0, 5750.0), (11300.0, 5979.2), 559.41, 1.0, "spoke"),
    ((14736.0, 5575.0), (14416.0, 5575.0), 599.14, 1.0, "spoke"),
    ((18666.0, 5575.0), (18216.0, 5575.0), 625.95, 1.0, "spoke"),
    ((19134.0, 5575.0), (19444.0, 5575.0), 647.59, 1.0, "spoke"),
    ((3700.0, 655.3), (3700.0, 432.8), 0.28, 1.0, "rail"),
    ((3700.0, 432.8), (7500.0, 432.8), 41.2, 1.0, "rail"),
    ((7500.0, 432.8), (7500.0, 669.9), 41.7, 1.0, "rail"),
    ((7500.0, 669.9), (7500.0, 432.8), 41.7, 1.0, "rail"),
    ((7500.0, 432.8), (11300.0, 432.8), 95.36, 1.0, "rail"),
    ((11300.0, 432.8), (11300.0, 662.4), 95.86, 1.0, "rail"),
    ((11300.0, 662.4), (11300.0, 432.8), 95.86, 1.0, "rail"),
    ((11300.0, 432.8), (15100.0, 432.8), 132.45, 1.0, "rail"),
    ((15100.0, 432.8), (15100.0, 597.0), 132.95, 1.0, "rail"),
    ((15100.0, 597.0), (15100.0, 432.8), 132.95, 1.0, "rail"),
    ((15100.0, 432.8), (18900.0, 432.8), 166.62, 1.0, "rail"),
    ((18900.0, 432.8), (18900.0, 727.7), 167.12, 1.0, "rail"),
    ((7500.0, 2950.6), (7500.0, 2731.2), 309.16, 1.0, "rail"),
    ((7500.0, 2731.2), (3700.0, 2731.2), 381.44, 1.0, "rail"),
    ((3700.0, 2731.2), (3700.0, 3027.7), 381.94, 1.0, "rail"),
    ((11300.0, 3027.7), (11300.0, 2731.2), 266.02, 1.0, "rail"),
    ((11300.0, 2731.2), (7500.0, 2731.2), 308.66, 1.0, "rail"),
    ((7500.0, 2731.2), (7500.0, 2950.6), 309.16, 1.0, "rail"),
    ((15100.0, 3018.3), (15100.0, 2731.2), 230.27, 1.0, "rail"),
    ((15100.0, 2731.2), (11300.0, 2731.2), 265.52, 1.0, "rail"),
    ((11300.0, 2731.2), (11300.0, 3027.7), 266.02, 1.0, "rail"),
    ((18900.0, 2921.4), (18900.0, 2731.2), 190.34, 1.0, "rail"),
    ((18900.0, 2731.2), (15100.0, 2731.2), 229.77, 1.0, "rail"),
    ((15100.0, 2731.2), (15100.0, 3018.3), 230.27, 1.0, "rail"),
    ((3700.0, 5206.9), (3700.0, 5033.4), 405.58, 1.0, "rail"),
    ((3700.0, 5033.4), (7500.0, 5033.4), 467.33, 1.0, "rail"),
    ((7500.0, 5033.4), (7500.0, 5364.1), 467.83, 1.0, "rail"),
    ((7500.0, 5364.1), (7500.0, 5033.4), 467.83, 1.0, "rail"),
    ((7500.0, 5033.4), (11300.0, 5033.4), 518.45, 1.0, "rail"),
    ((11300.0, 5033.4), (11300.0, 5255.5), 518.95, 1.0, "rail"),
    ((11300.0, 5255.5), (11300.0, 5033.4), 518.95, 1.0, "rail"),
    ((11300.0, 5033.4), (15100.0, 5033.4), 577.15, 1.0, "rail"),
    ((15100.0, 5033.4), (15100.0, 5327.7), 577.65, 1.0, "rail"),
    ((15100.0, 5327.7), (15100.0, 5033.4), 577.65, 1.0, "rail"),
    ((15100.0, 5033.4), (18900.0, 5033.4), 612.25, 1.0, "rail"),
    ((18900.0, 5033.4), (18900.0, 5250.2), 612.75, 1.0, "rail"),
    ((18900.0, 1222.3), (18900.0, 2921.4), 190.34, 1.3, "rail"),
    ((3700.0, 3522.3), (3700.0, 5206.9), 405.58, 1.3, "rail"),
]

# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = [([(1715, 1134), (1760, 1036), (1565, 730)], 337.10)]  # the Beijing route, Hangzhou -> Shanghai -> Beijing
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
# red ovals (v4, gate l): one hand-drawn red oval per typewriter tag,
# centred on the tag's photo (62% of the photo half-extents), drawn at
# the tag t0. Generated by jackma-v2-fix/gen_v4.py.
# (centre, rx, ry, t0, dur).
ELLS = [(BEIJING, 45, 30, 337.10, .5),  # circle on the Beijing pin (kept from v2)
    ((3700, 903), 226, 153, 0.28, 0.8),  # oval: JACK MA
    ((2792, 903), 226, 153, 9.31, 0.8),  # oval: HANGZHOU
    ((4608, 903), 226, 153, 20.41, 0.8),  # oval: MA YUN
    ((4480, 1597), 226, 153, 32.84, 0.8),  # oval: HARVARD
    ((7500, 917), 226, 153, 41.7, 0.8),  # oval: KFC
    ((8408, 917), 139, 148, 65.6, 0.8),  # oval: UNITED STATES
    ((10392, 874), 226, 104, 99.07, 0.8),  # oval: ALIBABA
    ((10821, 1597), 226, 131, 120.4, 0.8),  # oval: OPEN SESAME
    ((11729, 1597), 226, 171, 125.52, 0.8),  # oval: $25 MILLION
    ((14192, 874), 226, 153, 139.87, 0.8),  # oval: TAOBAO
    ((18900, 975), 226, 153, 167.12, 0.8),  # oval: BEAT EBAY
    ((17992, 975), 226, 131, 171.48, 0.8),  # oval: ALIPAY
    ((18900, 3220), 126, 185, 190.34, 0.8),  # oval: NEW YORK
    ((14192, 3229), 139, 182, 236.3, 0.8),  # oval: STEP DOWN
    ((15855, 3944), 226, 137, 264.17, 0.8),  # oval: SHANGHAI
    ((11300, 3275), 226, 153, 266.02, 0.8),  # oval: HONG KONG
    ((12208, 3275), 226, 171, 279.19, 0.8),  # oval: THE BUND
    ((7500, 3174), 226, 138, 309.16, 0.8),  # oval: PAWNSHOP
    ((6592, 3174), 226, 153, 324.96, 0.8),  # oval: BEIJING
    ((8408, 3174), 120, 176, 344.24, 0.8),  # oval: SUSPENDED
    ((7500, 3934), 226, 171, 355.23, 0.8),  # oval: DEAD IN A DAY
    ((3700, 3275), 226, 153, 381.94, 0.8),  # oval: BEIJING
    ((3700, 5474), 126, 166, 405.58, 0.8),  # oval: HAINAN
    ((2792, 5474), 139, 106, 417.6, 0.8),  # oval: DECEMBER 2020
    ((4608, 5474), 226, 171, 434.5, 0.8),  # oval: RURAL CHINA
    ((4115, 6226), 226, 171, 451.48, 0.8),  # oval: THE RETURN
    ((6592, 5575), 120, 157, 484.81, 0.8),  # oval: THE CRACKDOWN
    ((11300, 5503), 226, 153, 518.95, 0.8),  # oval: $2.8 BILLION FINE
    ((12208, 5503), 226, 171, 541.06, 0.8),  # oval: GAVE UP CONTROL
    ((11300, 6226), 226, 153, 559.41, 0.8),  # oval: $984 MILLION
    ((15100, 5575), 226, 153, 577.65, 0.8),  # oval: BACK IN HANGZHOU
    ((14192, 5575), 139, 187, 599.14, 0.8),  # oval: XI JINPING
    ((18900, 5575), 145, 201, 612.75, 0.8),  # oval: THE SIGNAL
    ((10392, 3275), 226, 152, 639.51, 0.8),  # oval: THE THESIS
]

# xmarks / underlines (v4): re-measured off the re-planned paper cards
# with the calibrated measure functions (gen_v4.py).
XMARKS = [
          ((3143.1, 3849.5), 107.1, 22.3, 389.28, 0.9),
          ((3912.3, 3908.7), 96.3, 19.8, 399.55, 0.9),
         ]
UNDERLINES = [
             ((19001.0, 1625.5), (19185.7, 1625.5), 187.21, 0.5),
             ((10256.0, 3834.0), (10493.4, 3834.0), 267.43, 0.5),
             ((7626.0, 6168.0), (7952.2, 6168.0), 511.61, 0.5),
             ((3007.0, 6134.0), (3330.8, 6134.0), 438.25, 0.5),
            ]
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
        # STRAIGHT ropes (coordinator correction 2026-11-29, user reference):
        # progressive straight draw A->B, red pins at BOTH endpoints from the
        # start — same as Ghosn v4 (50885d7). Supersedes the documentary
        # skill's "sagging catenary, never a straight line" for this board
        # style; the user's own reference is straight. NO sag term.
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(230,), width=max(4, int(8*z)))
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
        life = 1 - ss((t-t0-7)/.5)  # v4: tags fade and NEVER return
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*10)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 5: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        tw = fm.getbbox(txt + "_")[2]
        # v4.2: skip the whole tag (leader + bar) when the bar is fully
        # off-frame — during a punch-in the bar leaves the frame and the
        # leader would otherwise streak across the subject photo.
        if q[0]+tw+10 <= 0 or q[0]-10 >= W or q[1]+60 <= 0 or q[1]-4 >= H: continue
        d.line([p, (q[0], q[1]+32)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+60],
                    fill=(58, 56, 52, LA), outline=(210, 205, 195, LA), width=2)
        d.text((q[0], q[1]+2), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)


# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(0.0, 3.0, "THE TEACHER", "HANGZHOU · 1964"),
                 (138.57, 141.57, "THE EMPIRE", "TAOBAO BEATS EBAY"),
                 (263.88, 266.88, "THE LISTING", "$37 BILLION · DAYS AWAY"),
                 (366.23, 369.23, "THE VANISHING", "NOVEMBER 2020 — JANUARY 2021"),
                 (484.73, 487.73, "THE CRACKDOWN", "THE BILL COMES DUE")]
# Bold year cards (Kaz YEAR_CARD): every year the narration mentions gets a
# big bold serif year on screen at the moment it is spoken. Screen overlay
# (not a board card) — readable at any camera zoom, and the camera-time
# photo-led share is unaffected (the board framing underneath is unchanged).
# (year string, spoken t0). 21 cards; 2000 @125.70 IS a year ("In the year
# two thousand, Goldman Sachs...") — no plain number is carded anywhere else.
# Verified against voice/words.json with a hyphen-normalised scan.
YEAR_CARDS = [("1964", 18.59), ("1995", 63.67), ("1999", 96.90), ("2000", 125.70),
              ("2002", 130.21), ("2003", 138.64), ("2006", 160.31), ("2014", 188.30),
              ("2018", 214.14), ("2018", 230.79), ("2019", 238.28),
              ("2020", 258.84), ("2020", 288.24), ("2020", 417.96), ("2020", 487.76),
              ("2021", 435.22), ("2021", 506.33),
              ("2023", 541.48), ("2023", 559.99), ("2023", 577.99), ("2025", 595.87)]
YEAR_CARD_DUR = 2.8

THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 643.12

def screen_overlays(img, t):
    out = img.astype(np.float32)


    # year cards (Kaz YEAR_CARD): dim + warm flash, big bold serif year
    # rolling between rules. Drawn first; if a chapter card is also live
    # the year drops below the chapter title instead of covering it.
    for (ys, yt0) in YEAR_CARDS:
        if yt0 < t < yt0 + YEAR_CARD_DUR:
            a = ss((t-yt0)/.3) * (1-ss((t-(yt0+YEAR_CARD_DUR-0.4))/.4))
            ch_live = any(c0 < t < c1 + 0.2 for (c0, c1, _ct, _cs) in CHAPTER_CARDS)
            out *= 1 - .45*a
            fl = math.exp(-(t-yt0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            out += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            # v4: the year always sits at the top (y150, 170pt) on a solid
            # black bar (Ghosn style) — the per-year camera pull-back puts
            # the band on empty board, never on paper text or a photo.
            y0 = 150
            f2 = font(SERIF, 170)
            w2 = f2.getbbox(ys)[2]
            d.rectangle([(W-w2)/2 - 40, y0 - 20, (W+w2)/2 + 40, y0 + 190],
                        fill=(10, 10, 10, int(160*a)))
            dy = int((1 - ss((t-yt0)/.6)) * 60)
            d.line([(W/2 - w2/2 - 120, y0 - 20), (W/2 - w2/2 - 40, y0 - 20)], fill=(200, 200, 190, al), width=3)
            d.line([(W/2 + w2/2 + 40, y0 - 20), (W/2 + w2/2 + 120, y0 - 20)], fill=(200, 200, 190, al), width=3)
            d.text(((W-w2)/2, y0 + dy), ys, font=f2, fill=(240, 236, 225, al))
            if ch_live:
                # chapter card also live: draw the year, then fall through
                # so the chapter card draws over it (year stays visible,
                # dimmed by the chapter card's own dim).
                out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).astype(np.float32)
            else:
                return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    for (t0, t1, title, sub) in CHAPTER_CARDS:
        if t0 < t < t1 + 0.2:
            a = ss((t-t0)/.3) * (1-ss((t-(t1-0.4))/.4))
            out *= 1 - .45*a
            fl = math.exp(-(t-t0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            out += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            text_center(d, 340, sub, font(MONO, 44), (220, 220, 210, al))
            n = min(len(title), int(max(0, t-t0-0.3)*14))
            f2 = font(SERIF, 170)
            w2 = f2.getbbox(title)[2]
            d.text(((W-w2)/2, 420), title[:n], font=f2, fill=(240, 236, 225, al))
            d.line([(560, 540), (860, 540)], fill=(200, 200, 190, al), width=2); d.line([(1060, 540), (1360, 540)], fill=(200, 200, 190, al), width=2)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # thesis: mono line, red strike, serif answer, red full stop.
    # Disabled for Jack Ma (THESIS_T0 == THESIS_T1 == 0.0).
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "HE LOST EVERYTHING."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "NOTHING WAS GIVEN BACK."
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-647.52)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "JACK MA:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "VANISHED FOR THREE MONTHS", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "THEN CHINA TOOK HIS EMPIRE", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- v4 clusters (snake grid, photos top row / papers bottom row) ----
    # ---- cluster 1 (row 1 col 1, 0.28-32.84s, hub jack_ma_2018) ----
    add(make_card(IMG["jack_ma_2018"], 700), 3700.0, 902.7, -2, 0.28)
    add(make_paper([('RICHEST MAN IN CHINA', 36), ('TWENTY-ONE MINUTES', 36), ('THEN HE VANISHED', 32)], 600, 350), 2856.0, 1597.3, 2, 7.35)
    add(make_card(IMG["hangzhou"], 700), 2792.0, 902.7, -2, 9.31)
    add(make_card(IMG["hangzhou_qiantang"], 700), 4608.0, 902.7, 2, 20.41)
    add(make_paper([('BORN MA YUN', 36), ('10 SEPTEMBER 1964', 32)], 600, 350), 3636.0, 1597.3, -2, 31.47)
    add(make_card(IMG["harvard_yard"], 700), 4480.0, 1597.3, -2, 32.84)
    # ---- cluster 2 (row 1 col 2, 41.70-80.80s, hub kfc_hangzhou) ----
    add(make_card(IMG["kfc_hangzhou"], 700), 7500.0, 917.2, 2, 41.70)
    add(make_paper([('KFC: 24 APPLIED', 36), ('23 HIRED · HE WAS NOT', 28)], 600, 350), 6656.0, 1626.5, -2, 47.37)
    add(make_card(IMG["jack_ma_2007"], 700), 6592.0, 917.2, 2, 51.99)
    add(make_card(IMG["jack_ma_2008"], 420), 8408.0, 917.2, -2, 65.60)
    add(make_paper([('1995 · UNITED STATES', 36), ('THE INVESTOR WAS A CON MAN', 28)], 600, 350), 7436.0, 1626.5, 2, 76.98)
    add(make_card(IMG["hangzhou_lingyin"], 700), 8280.0, 1626.5, -2, 80.80)
    # ---- cluster 3 (row 1 col 3, 95.86-129.18s, hub alibaba_binjiang) ----
    add(make_card(IMG["alibaba_binjiang"], 700), 11300.0, 873.5, 2, 95.86)
    add(make_card(IMG["alibaba_hq"], 700), 10392.0, 873.5, -2, 99.07)
    add(make_card(IMG["alibaba_binjiang2021"], 700), 12208.0, 873.5, 2, 115.70)
    add(make_paper([('ALIBABA', 40), ('OPEN SESAME', 32)], 550, 350), 10002.0, 1597.3, -2, 118.53)
    add(make_card(IMG["taobao_city"], 700), 10821.0, 1597.3, 2, 120.40)
    add(make_card(IMG["alibaba_shenzhen"], 700), 11729.0, 1597.3, -2, 125.52)
    add(make_paper([('$25 MILLION', 36), ('GOLDMAN · SOFTBANK', 32)], 600, 350), 12573.0, 1597.3, 2, 129.18)
    # ---- cluster 4 (row 1 col 4, 132.95-161.85s, hub alibaba_chaoyang) ----
    add(make_card(IMG["alibaba_chaoyang"], 700), 15100.0, 873.5, 2, 132.95)
    add(make_card(IMG["alibaba_xixi4"], 700), 14192.0, 873.5, -2, 139.87)
    add(make_card(IMG["shanghai_skyline"], 700), 16008.0, 873.5, 2, 145.74)
    add(make_paper([('SHARK IN THE OCEAN', 36), ('CROCODILE IN THE YANGTZE', 28)], 600, 350), 14256.0, 1626.5, -2, 154.20)
    add(make_card(IMG["alibaba_chaoyang_b"], 700), 15100.0, 1626.5, 2, 157.74)
    add(make_paper([('TAOBAO PASSED EBAY', 36), ('EBAY SHUT ITS CHINA SITE · 2006', 28)], 600, 350), 15944.0, 1626.5, -2, 161.85)
    # ---- cluster 5 (row 1 col 5, 167.12-187.21s, hub hangzhou_brokenbridge) ----
    add(make_card(IMG["hangzhou_brokenbridge"], 700), 18900.0, 975.0, 2, 167.12)
    add(make_card(IMG["alibaba_taiwan"], 700), 17992.0, 975.0, -2, 171.48)
    add(make_paper([('ALIPAY', 40), ('MONEY IN THE MIDDLE', 32)], 550, 350), 18510.0, 1666.3, 2, 176.12)
    add(make_card(IMG["shanghai_towers"], 340), 19808.0, 975.0, -2, 181.74)
    add(make_paper([('19 SEPTEMBER 2014', 36), ('$25 BILLION · LARGEST IPO', 28)], 600, 350), 19265.0, 1666.3, 2, 187.21)
    # ---- cluster 6 (row 2 col 5, 190.34-220.07s, hub nyse) ----
    add(make_card(IMG["nyse"], 380), 18900.0, 3220.0, -2, 190.34)
    add(make_card(IMG["nyse_floor"], 380), 17992.0, 3220.0, 2, 200.91)
    add(make_paper([('$867 MILLION', 36), ('SOLD THAT DAY', 32)], 600, 350), 17992.0, 3948.6, -2, 204.09)
    add(make_card(IMG["sh_lujiazui_night"], 700), 19808.0, 3220.0, 2, 211.89)
    add(make_card(IMG["sh_pudong_pano"], 700), 18836.0, 3948.6, -2, 216.93)
    add(make_card(IMG["jack_ma_2017"], 700), 19744.0, 3948.6, 2, 220.07)
    # ---- cluster 7 (row 2 col 4, 230.27-264.17s, hub ma_am2018_a) ----
    add(make_card(IMG["ma_am2018_a"], 700), 15100.0, 3229.3, -2, 230.27)
    add(make_paper([('STEP DOWN WITHIN A YEAR', 36), ('PHILANTHROPY', 36)], 600, 350), 14281.0, 3943.7, 2, 235.48)
    add(make_card(IMG["jack_ma_davos2018"], 420), 14192.0, 3229.3, -2, 236.30)
    add(make_card(IMG["alibaba_beijing_hq"], 700), 16008.0, 3229.3, 2, 249.14)
    add(make_paper([('ANT GROUP', 40), ('$315 BILLION', 32)], 550, 350), 15036.0, 3943.7, -2, 261.42)
    add(make_card(IMG["pudong_bund"], 700), 15855.0, 3943.7, 2, 264.17)
    # ---- cluster 8 (row 2 col 3, 266.02-295.87s, hub hong_kong_exchange) ----
    add(make_card(IMG["hong_kong_exchange"], 700), 11300.0, 3275.0, -2, 266.02)
    add(make_paper([('$37 BILLION', 36), ('LARGEST IPO IN HISTORY', 28)], 600, 350), 10520.0, 3926.5, 2, 267.43)
    add(make_card(IMG["sh_bluehour_swfc"], 700), 10392.0, 3275.0, -2, 270.65)
    add(make_card(IMG["sh_bund_night23"], 700), 12208.0, 3275.0, 2, 279.19)
    add(make_paper([('THE LISTING WAS DAYS AWAY', 32)], 600, 350), 11300.0, 3926.5, -2, 282.84)
    add(make_paper([('GOVERNOR YI GANG', 36), ('IN THE AUDIENCE', 32)], 600, 350), 12080.0, 3926.5, -2, 295.87)
    # ---- cluster 9 (row 2 col 2, 309.16-374.75s, hub sh_bund_night26) ----
    add(make_card(IMG["sh_bund_night26"], 700), 7500.0, 3173.5, 2, 309.16)
    add(make_paper([('PAWNSHOP MENTALITY', 36), ('ONLY LEND TO THE RICH', 28)], 600, 350), 5876.0, 3934.0, -2, 317.42)
    add(make_card(IMG["great_hall"], 700), 6592.0, 3173.5, -2, 324.96)
    add(make_paper([('3 NOVEMBER', 36), ('IPO SUSPENDED', 32)], 600, 350), 6656.0, 3934.0, 2, 341.58)
    add(make_card(IMG["sh_pearl_mottl"], 360), 8408.0, 3173.5, -2, 344.24)
    add(make_card(IMG["sh_nanjing_rd"], 700), 7500.0, 3934.0, 2, 355.23)
    add(make_paper([('LARGEST IPO IN HISTORY', 36), ('DEAD IN A DAY', 32)], 600, 350), 8344.0, 3934.0, -2, 359.43)
    add(make_paper([('ONCE EVERY THREE DAYS', 36), ('ONCE A WEEK', 36)], 600, 350), 9124.0, 3934.0, -2, 374.75)
    # ---- cluster 10 (row 2 col 1, 381.94-398.62s, hub beijing_tiananmen02) ----
    add(make_card(IMG["beijing_tiananmen02"], 700), 3700.0, 3275.0, 2, 381.94)
    add(make_paper([('DETAINED? HOUSE ARREST?', 36), ('RUMOURS FILLED THE GAP', 28)], 600, 350), 3310.0, 3966.5, -2, 387.65)
    add(make_card(IMG["sh_swfc_2024"], 340), 2792.0, 3275.0, 2, 393.45)
    add(make_paper([('NO RELIABLE SOURCE', 36), ('CONFIRMED DETENTION', 32)], 600, 350), 4090.0, 3966.5, 2, 398.62)
    # ---- cluster 11 (row 3 col 1, 405.58-464.91s, hub hainan) ----
    add(make_card(IMG["hainan"], 380), 3700.0, 5474.2, -2, 405.58)
    add(make_card(IMG["ma_press2007"], 420), 2792.0, 5474.2, 2, 417.60)
    add(make_paper([('$859 BILLION TO $586 BILLION', 32)], 600, 350), 2491.0, 6226.5, -2, 424.93)
    add(make_card(IMG["rural_school"], 700), 4608.0, 5474.2, 2, 434.50)
    add(make_paper([('20 JANUARY 2021', 36), ('FIFTY-SECOND VIDEO', 32)], 600, 350), 3271.0, 6226.5, -2, 438.25)
    add(make_card(IMG["rural_guangxi"], 700), 4115.0, 6226.5, -2, 451.48)
    add(make_paper([('SHARES +7% THAT DAY', 36)], 550, 350), 4934.0, 6226.5, 2, 464.91)
    # ---- cluster 12 (row 3 col 2, 467.83-505.48s, hub ma_am2018_b) ----
    add(make_card(IMG["ma_am2018_b"], 700), 7500.0, 5575.0, 2, 467.83)
    add(make_paper([('NO INTERVIEWS', 36), ('NO CONFERENCES', 32)], 600, 350), 7110.0, 6204.0, -2, 475.31)
    add(make_card(IMG["sh_pearl_ermell"], 360), 6592.0, 5575.0, 2, 484.81)
    add(make_card(IMG["sh_yugarden"], 700), 8408.0, 5575.0, -2, 499.67)
    add(make_paper([('10 APRIL 2021', 36), ('$2.8 BILLION FINE', 32)], 600, 350), 7890.0, 6204.0, -2, 505.48)
    # ---- cluster 13 (row 3 col 3, 518.95-576.46s, hub sh_lujiazui_2017) ----
    add(make_card(IMG["sh_lujiazui_2017"], 700), 11300.0, 5502.7, 2, 518.95)
    add(make_card(IMG["alibaba_xiongan"], 700), 10392.0, 5502.7, -2, 523.09)
    add(make_paper([('FINANCIAL HOLDING COMPANY', 32), ('STRICTER RULES', 32)], 600, 350), 9726.0, 6226.5, 2, 539.00)
    add(make_card(IMG["alibaba_chaoyang_street"], 700), 12208.0, 5502.7, 2, 541.06)
    add(make_paper([('53% TO 6%', 36), ('VOTING POWER', 32)], 550, 350), 10481.0, 6226.5, -2, 548.06)
    add(make_card(IMG["sh_bund_night25"], 700), 11300.0, 6226.5, -2, 559.41)
    add(make_paper([('7 JULY 2023', 36), ('$984 MILLION FINE', 32)], 600, 350), 12144.0, 6226.5, 2, 564.03)
    add(make_paper([('NEVER LISTED AT ALL', 36)], 550, 350), 12899.0, 6226.5, -2, 576.46)
    # ---- cluster 14 (row 3 col 4, 577.65-608.08s, hub hangzhou_qianjiang) ----
    add(make_card(IMG["hangzhou_qianjiang"], 700), 15100.0, 5575.0, 2, 577.65)
    add(make_paper([('MARCH 2023', 36), ('BACK IN HANGZHOU', 32)], 600, 350), 14320.0, 6252.0, -2, 585.23)
    add(make_card(IMG["xi_jinping_2024"], 420), 14192.0, 5575.0, 2, 599.14)
    add(make_paper([('17 FEBRUARY 2025', 36), ('XI JINPING', 36)], 600, 350), 15100.0, 6252.0, -2, 602.19)
    add(make_paper([("HE SHOOK THE PRESIDENT'S HAND", 32)], 600, 350), 15880.0, 6252.0, 2, 608.08)
    # ---- cluster 15 (row 3 col 5, 612.75-647.59s, hub ma_tianjin2008) ----
    add(make_card(IMG["ma_tianjin2008"], 440), 18900.0, 5575.0, -2, 612.75)
    add(make_paper([('SHARES +6% · +50% IN A MONTH', 32)], 600, 350), 18145.0, 6274.8, 2, 614.26)
    add(make_paper([('NOTHING WAS GIVEN BACK', 36)], 550, 350), 18900.0, 6274.8, -2, 625.21)
    add(make_card(IMG["ma_tianjin2008b"], 420), 17992.0, 5575.0, 2, 625.95)
    add(make_paper([('YOU ARE ALLOWED TO GET RICH', 32), ('BUT NOT TO FORGET', 32)], 600, 350), 19655.0, 6274.8, -2, 639.51)
    add(make_card(IMG["jack_ma_stgallen"], 700), 19808.0, 5575.0, 2, 647.59)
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
