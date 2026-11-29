"""Jack Ma v2 — board engine (REBUILD under all the new rules, 2026-11-29).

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
WW, WH = 10700, 6000
R = 2.0  # card pixels per world unit
REVEAL_T = 611.19  # network reveal: every tag returns (L40 start)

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
    # China map (second view), grayscale, feathered edges
    d = _gray_map(IMG["dc_map"], MAP_DC_W, MAP_DC_H)
    fy = np.minimum(np.arange(d.shape[0]), np.arange(d.shape[0])[::-1]) / 200
    fx = np.minimum(np.arange(d.shape[1]), np.arange(d.shape[1])[::-1]) / 200
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_DC_Y0:MAP_DC_Y0+d.shape[0], MAP_DC_X0:MAP_DC_X0+d.shape[1]]
    bg[MAP_DC_Y0:MAP_DC_Y0+d.shape[0], MAP_DC_X0:MAP_DC_X0+d.shape[1]] = reg * (1 - f) + d * f
    cv2.rectangle(bg, (MAP_DC_X0, MAP_DC_Y0), (MAP_DC_X0+MAP_DC_W, MAP_DC_Y0+MAP_DC_H), (70, 66, 62), 3)
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    # ---- chapter region panels (BGR) ----
    # CH 2 Paper Press: cream grid paper
    cv2.rectangle(bg, (2750, 200), (4850, 1800), (207, 230, 239), -1)
    for gy in range(252, 1800, 52):
        cv2.line(bg, (2750, gy), (4850, gy), (176, 196, 205), 2)
    cv2.rectangle(bg, (2750, 200), (4850, 1800), (140, 160, 170), 4)
    # CH 4 Scrapbook Dossier: charcoal board
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (36, 32, 30), -1)
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (70, 66, 62), 3)
    # CH 5 Digital Coda: black board + thin cream rules
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (10, 10, 8), -1)
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (50, 50, 48), 3)
    for ry in (2300, 3050, 3800):
        cv2.line(bg, (3500, ry), (4800, ry), (214, 234, 240), 2)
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
     (0.00, 2600.0, 733.5, 0.7500, -2),
     (0.28, 2600.0, 733.5, 0.7500, -2),
     (8.81, 2600.0, 733.5, 0.8268, -2),
     (9.31, 2600.0, 1907.0, 0.6900, 2),
     (30.97, 2600.0, 1907.0, 0.8625, 2),
     (31.47, 2600.0, 3080.5, 0.7500, -3),
     (41.20, 2600.0, 3080.5, 0.8376, -3),
     (41.70, 2600.0, 4197.5, 0.7500, 3),
     (51.49, 2600.0, 4197.5, 0.8381, 3),
     (51.99, 2600.0, 5093.5, 0.9500, -2),
     (65.10, 2600.0, 5093.5, 1.0995, -2),
     (65.60, 3350.0, 724.0, 0.7600, 2),
     (80.30, 3350.0, 724.0, 0.8941, 2),
     (80.80, 3350.0, 1852.5, 0.7200, -3),
     (88.33, 3350.0, 1852.5, 0.7700, -3),
     (98.57, 3350.0, 1852.5, 0.8646, -3),
     (99.07, 3350.0, 2933.0, 0.8100, 3),
     (107.38, 3350.0, 2933.0, 0.8600, 3),
     (118.03, 3350.0, 2933.0, 0.9699, 3),
     (118.53, 3350.0, 3956.0, 0.7900, -2),
     (125.02, 3350.0, 3956.0, 0.8515, -2),
     (125.52, 3350.0, 4957.0, 0.8400, 2),
     (132.45, 3350.0, 4957.0, 0.9099, 2),
     (132.95, 4100.0, 447.0, 0.9500, -3),
     (138.07, 4100.0, 447.0, 1.0084, -3),
     (138.57, 4100.0, 1299.5, 0.7200, -2),
     (139.87, 4100.0, 1299.5, 0.7200, 3),
     (153.70, 4100.0, 1299.5, 0.8395, 3),
     (154.20, 4100.0, 2402.0, 0.7900, -2),
     (161.35, 4100.0, 2402.0, 0.8578, -2),
     (161.85, 4100.0, 3481.5, 0.7500, 2),
     (170.98, 4100.0, 3481.5, 0.8322, 2),
     (171.48, 4100.0, 4561.0, 0.7900, -3),
     (181.24, 4100.0, 4561.0, 0.8825, -3),
     (181.74, 4850.0, 820.0, 0.6600, 3),
     (189.84, 4850.0, 820.0, 0.7242, 3),
     (190.34, 4850.0, 2184.0, 0.6000, -2),
     (203.59, 4850.0, 2184.0, 0.6954, -2),
     (204.09, 4850.0, 3461.5, 0.7500, 2),
     (216.43, 4850.0, 3461.5, 0.8611, 2),
     (216.93, 4850.0, 4619.5, 0.7000, -3),
     (229.77, 4850.0, 4619.5, 0.8079, -3),
     (230.27, 4850.0, 5510.0, 0.9500, 3),
     (234.98, 4850.0, 5510.0, 0.9500, 3),
     (235.48, 5600.0, 779.5, 0.7000, -2),
     (248.64, 5600.0, 779.5, 0.8105, -2),
     (249.14, 5600.0, 1863.0, 0.8400, 2),
     (263.38, 5600.0, 1863.0, 0.9835, 2),
     (263.88, 5600.0, 3182.0, 0.5500, -2),
     (264.17, 5600.0, 3182.0, 0.5500, -3),
     (270.15, 5600.0, 3182.0, 0.5895, -3),
     (270.65, 5600.0, 4616.5, 0.7100, 3),
     (282.34, 5600.0, 4616.5, 0.8096, 3),
     (282.84, 5600.0, 5461.0, 0.9500, -2),
     (295.37, 5600.0, 5461.0, 1.0928, -2),
     (295.87, 6350.0, 738.0, 0.7400, 2),
     (316.92, 6350.0, 738.0, 0.9250, 2),
     (317.42, 6350.0, 1859.5, 0.7500, -3),
     (336.60, 6350.0, 1859.5, 0.9226, -3),
     (337.10, 1640.0, 932.0, 1.5000, 2),
     (341.58, 6350.0, 3063.0, 0.6600, 3),
     (354.73, 6350.0, 3063.0, 0.7641, 3),
     (355.23, 6350.0, 4239.5, 0.7800, -2),
     (365.73, 6350.0, 4239.5, 0.8783, -2),
     (366.23, 6350.0, 5021.0, 0.9500, -2),
     (374.75, 6350.0, 5021.0, 0.9500, 2),
     (381.44, 6350.0, 5021.0, 1.0263, 2),
     (381.94, 7100.0, 733.5, 0.7500, -3),
     (392.95, 7100.0, 733.5, 0.8491, -3),
     (393.45, 7100.0, 1937.0, 0.6600, 3),
     (405.08, 7100.0, 1937.0, 0.7521, 3),
     (405.58, 7100.0, 3265.0, 0.6300, -2),
     (424.43, 7100.0, 3265.0, 0.7725, -2),
     (424.93, 7100.0, 4535.5, 0.7100, 2),
     (437.75, 7100.0, 4535.5, 0.8192, 2),
     (438.25, 7100.0, 5373.0, 0.9500, -3),
     (450.98, 7100.0, 5373.0, 1.0951, -3),
     (451.48, 7850.0, 762.5, 0.7100, 3),
     (467.33, 7850.0, 762.5, 0.8450, 3),
     (467.83, 7850.0, 1891.0, 0.7600, -2),
     (484.23, 7850.0, 1891.0, 0.9096, -2),
     (484.73, 7850.0, 3358.5, 0.5500, -2),
     (484.81, 7850.0, 3358.5, 0.5500, 2),
     (495.14, 7850.0, 3358.5, 0.5800, 2),
     (518.45, 7850.0, 3358.5, 0.7250, 2),
     (518.95, 7850.0, 4865.5, 0.7200, -3),
     (538.50, 7850.0, 4865.5, 0.8889, -3),
     (539.00, 8600.0, 904.0, 0.6000, 3),
     (558.91, 8600.0, 904.0, 0.7434, 3),
     (559.41, 8600.0, 2191.5, 0.7500, -2),
     (575.96, 8600.0, 2191.5, 0.8990, -2),
     (576.46, 8600.0, 3307.5, 0.7500, 2),
     (584.73, 8600.0, 3307.5, 0.8244, 2),
     (585.23, 8600.0, 4478.0, 0.6900, -3),
     (601.69, 8600.0, 4478.0, 0.8263, -3),
     (602.19, 8600.0, 5341.0, 0.9500, 3),
     (607.58, 8600.0, 5341.0, 1.0114, 3),
     (608.08, 9350.0, 425.0, 0.9500, -2),
     (610.69, 9350.0, 425.0, 0.9500, -2),
     (611.19, 10100.0, 1282.5, 0.4400, 2),
     (634.55, 5350.0, 3000.0, 0.1800, 0),
     (643.12, 5350.0, 3000.0, 0.1985, 0),
     (648.12, 5350.0, 3000.0, 0.1800, 0),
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
        ((2980, 483.5), 'JACK MA', 0.28, (190, 250)),
        ((2600, 1599.5), 'HANGZHOU', 9.31, (-350, 250)),
        ((2600, 2214.5), 'MA YUN', 20.41, (190, 230)),
        ((2600, 3330.5), 'HARVARD', 32.84, (-350, 250)),
        ((2600, 3947.5), 'KFC', 41.70, (190, 250)),
        ((3730, 474.0), 'UNITED STATES', 65.60, (-350, 250)),
        ((3350, 2661.0), 'ALIBABA', 99.07, (190, 250)),
        ((3350, 4206.0), 'OPEN SESAME', 120.40, (-350, 250)),
        ((3350, 4707.0), '$25 MILLION', 125.52, (190, 250)),
        ((4100, 991.0), 'TAOBAO', 139.87, (-350, 250)),
        ((4100, 3731.5), 'BEAT EBAY', 167.12, (190, 250)),
        ((4100, 4311.0), 'ALIPAY', 171.48, (-350, 250)),
        ((4850, 1824.5), 'NEW YORK', 190.34, (190, 250)),
        ((5980, 1029.5), 'STEP DOWN', 236.30, (-350, 250)),
        ((5600, 2623.5), 'SHANGHAI', 264.17, (190, 250)),
        ((5600, 3213.5), 'HONG KONG', 266.02, (-350, 250)),
        ((5600, 4898.0), 'THE BUND', 279.19, (190, 250)),
        ((6350, 988.0), 'PAWNSHOP', 309.16, (-350, 250)),
        ((6350, 2109.5), 'BEIJING', 324.96, (190, 250)),
        ((6350, 3313.0), 'SUSPENDED', 344.24, (-350, 250)),
        ((6350, 3989.5), 'DEAD IN A DAY', 355.23, (190, 250)),
        ((7100, 483.5), 'BEIJING', 381.94, (-350, 250)),
        ((7100, 2910.5), 'HAINAN', 405.58, (190, 250)),
        ((7480, 3593.5), 'DECEMBER 2020', 417.60, (-350, 220)),
        ((7100, 4785.5), 'RURAL CHINA', 434.50, (190, 250)),
        ((7850, 512.5), 'THE RETURN', 451.48, (-350, 250)),
        ((7850, 2827.0), 'THE CRACKDOWN', 484.81, (190, 250)),
        ((7850, 4593.5), '$2.8 BILLION FINE', 518.95, (-350, 250)),
        ((8600, 904.0), 'GAVE UP CONTROL', 541.06, (190, 250)),
        ((8600, 1941.5), '$984 MILLION', 559.41, (-350, 250)),
        ((8600, 3557.5), 'BACK IN HANGZHOU', 577.65, (190, 250)),
        ((8980, 4728.0), 'XI JINPING', 599.14, (-350, 250)),
        ((10480, 483.5), 'THE SIGNAL', 612.75, (190, 250)),
        ((9750, 2640.0), 'THE THESIS', 639.51, (-350, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
# ROPE GRAPH (v3, user rule 2026-11-29): the board is a police investigation
# board — every photo is connected by red rope to the photos it relates to.
# Nodes = 54 photo cards; edges = 81 ropes (44 vertical in-column + 37
# near-level cross-column). Pins sit on photo EDGES, never through a face.
# A rope draws when the LATER of its two photos lands (t0 = max t0).
# Loops: every grid cell is a loop; the web is one connected component.
# Generated by jackma-v2-fix/gen_ropes.py — do not hand-edit; re-run it.
# (A, B, t0, dur, kind). Kinds: v = vertical, h = horizontal, h2 = extended.
LINES = [
    ((2600.0, 730.8), (2600.0, 1352.9), 9.31, 1.0, "v"),  # jack_ma_2018 -> hangzhou
    ((2600.0, 1846.1), (2600.0, 1967.2), 20.41, 1.0, "v"),  # hangzhou -> hangzhou_qiantang
    ((2600.0, 2461.8), (2600.0, 3083.2), 32.84, 1.0, "v"),  # hangzhou_qiantang -> harvard_yard
    ((2600.0, 3577.8), (2600.0, 3700.2), 41.7, 1.0, "v"),  # harvard_yard -> kfc_hangzhou
    ((2600.0, 4194.8), (2600.0, 4817.0), 51.99, 1.0, "v"),  # kfc_hangzhou -> jack_ma_2007
    ((3350.0, 712.0), (3350.0, 1347.8), 80.8, 1.0, "v"),  # jack_ma_2008 -> hangzhou_lingyin
    ((3350.0, 1813.2), (3350.0, 1948.9), 95.86, 1.0, "v"),  # hangzhou_lingyin -> alibaba_binjiang
    ((3350.0, 2371.1), (3350.0, 2493.1), 99.07, 1.0, "v"),  # alibaba_binjiang -> alibaba_hq
    ((3350.0, 2828.9), (3350.0, 2914.7), 115.7, 1.0, "v"),  # alibaba_hq -> alibaba_binjiang2021
    ((3350.0, 3409.3), (3350.0, 3994.9), 120.4, 1.0, "v"),  # alibaba_binjiang2021 -> taobao_city
    ((3350.0, 4417.1), (3350.0, 4430.5), 125.52, 1.0, "v"),  # taobao_city -> alibaba_shenzhen
    ((4100.0, 723.5), (4100.0, 743.7), 139.87, 1.0, "v"),  # alibaba_chaoyang -> alibaba_xixi4
    ((4100.0, 1238.3), (4100.0, 1324.2), 145.74, 1.0, "v"),  # alibaba_xixi4 -> shanghai_skyline
    ((4100.0, 1818.8), (4100.0, 2375.5), 157.74, 1.0, "v"),  # shanghai_skyline -> alibaba_chaoyang_b
    ((4100.0, 2928.5), (4100.0, 3484.2), 167.12, 1.0, "v"),  # alibaba_chaoyang_b -> hangzhou_brokenbridge
    ((4100.0, 3978.8), (4100.0, 4100.1), 171.48, 1.0, "v"),  # hangzhou_brokenbridge -> alibaba_taiwan
    ((4850.0, 904.1), (4850.0, 1525.9), 190.34, 1.0, "v"),  # shanghai_towers -> nyse
    ((4850.0, 2123.1), (4850.0, 2291.1), 200.91, 1.0, "v"),  # nyse -> nyse_floor
    ((4850.0, 2795.9), (4850.0, 3435.0), 211.89, 1.0, "v"),  # nyse_floor -> sh_lujiazui_night
    ((4850.0, 3988.0), (4850.0, 4139.5), 216.93, 1.0, "v"),  # sh_lujiazui_night -> sh_pudong_pano
    ((4850.0, 4517.5), (4850.0, 4698.0), 220.07, 1.0, "v"),  # sh_pudong_pano -> jack_ma_2017
    ((4850.0, 5158.0), (4850.0, 5299.1), 230.27, 1.0, "v"),  # jack_ma_2017 -> ma_am2018_a
    ((5600.0, 1323.2), (5600.0, 1365.7), 249.14, 1.0, "v"),  # jack_ma_davos2018 -> alibaba_beijing_hq
    ((5600.0, 1860.3), (5600.0, 2402.8), 264.17, 1.0, "v"),  # alibaba_beijing_hq -> pudong_bund
    ((5600.0, 2844.2), (5600.0, 2966.2), 266.02, 1.0, "v"),  # pudong_bund -> hong_kong_exchange
    ((5600.0, 3460.8), (5600.0, 4058.2), 270.65, 1.0, "v"),  # hong_kong_exchange -> sh_bluehour_swfc
    ((5600.0, 4548.9), (5600.0, 4621.5), 279.19, 1.0, "v"),  # sh_bluehour_swfc -> sh_bund_night23
    ((6350.0, 1211.0), (6350.0, 1862.2), 324.96, 1.0, "v"),  # sh_bund_night26 -> great_hall
    ((6350.0, 2356.8), (6350.0, 3029.0), 344.24, 1.0, "v"),  # great_hall -> sh_pearl_mottl
    ((6350.0, 3597.0), (6350.0, 3713.0), 355.23, 1.0, "v"),  # sh_pearl_mottl -> sh_nanjing_rd
    ((7100.0, 730.8), (7100.0, 1352.7), 393.45, 1.0, "v"),  # beijing_tiananmen02 -> sh_swfc_2024
    ((7100.0, 2021.3), (7100.0, 2643.2), 405.58, 1.0, "v"),  # sh_swfc_2024 -> hainan
    ((7100.0, 3177.8), (7100.0, 3422.0), 417.6, 1.0, "v"),  # hainan -> ma_press2007
    ((7100.0, 3765.0), (7100.0, 4509.0), 434.5, 1.0, "v"),  # ma_press2007 -> rural_school
    ((7850.0, 788.3), (7850.0, 1430.1), 467.83, 1.0, "v"),  # rural_guangxi -> ma_am2018_b
    ((7850.0, 1851.9), (7850.0, 2573.0), 484.81, 1.0, "v"),  # ma_am2018_b -> sh_pearl_ermell
    ((7850.0, 3081.0), (7850.0, 3255.9), 499.67, 1.0, "v"),  # sh_pearl_ermell -> sh_yugarden
    ((7850.0, 3751.1), (7850.0, 4346.2), 518.95, 1.0, "v"),  # sh_yugarden -> sh_lujiazui_2017
    ((7850.0, 4840.8), (7850.0, 4930.4), 523.09, 1.0, "v"),  # sh_lujiazui_2017 -> alibaba_xiongan
    ((8600.0, 1180.5), (8600.0, 1694.2), 559.41, 1.0, "v"),  # alibaba_chaoyang_street -> sh_bund_night25
    ((8600.0, 2188.8), (8600.0, 3310.2), 577.65, 1.3, "v"),  # sh_bund_night25 -> hangzhou_qianjiang
    ((8600.0, 3804.8), (8600.0, 4426.0), 599.14, 1.0, "v"),  # hangzhou_qianjiang -> xi_jinping_2024
    ((10100.0, 992.0), (10100.0, 1909.2), 625.95, 1.3, "v"),  # ma_tianjin2008 -> ma_tianjin2008b
    ((10100.0, 2272.8), (10100.0, 2951.2), 647.59, 1.0, "v"),  # ma_tianjin2008b -> jack_ma_stgallen
    ((2964.0, 483.5), (3126.0, 474.0), 65.6, 1.0, "h"),  # jack_ma_2018 -> jack_ma_2008
    ((2964.0, 1599.5), (2986.0, 1580.5), 80.8, 1.0, "h"),  # hangzhou -> hangzhou_lingyin
    ((2964.0, 2214.5), (2986.0, 2160.0), 95.86, 1.0, "h"),  # hangzhou_qiantang -> alibaba_binjiang
    ((2964.0, 3330.5), (2986.0, 3162.0), 115.7, 1.0, "h"),  # harvard_yard -> alibaba_binjiang2021
    ((2964.0, 3947.5), (2986.0, 4206.0), 120.4, 1.0, "h"),  # kfc_hangzhou -> taobao_city
    ((3574.0, 474.0), (3736.0, 447.0), 132.95, 1.0, "h"),  # jack_ma_2008 -> alibaba_chaoyang
    ((3714.0, 1580.5), (3736.0, 1571.5), 145.74, 1.0, "h"),  # hangzhou_lingyin -> shanghai_skyline
    ((3714.0, 2661.0), (3736.0, 2652.0), 157.74, 1.0, "h"),  # alibaba_hq -> alibaba_chaoyang_b
    ((3714.0, 4206.0), (3736.0, 4311.0), 171.48, 1.0, "h"),  # taobao_city -> alibaba_taiwan
    ((4464.0, 447.0), (4656.0, 570.0), 181.74, 1.0, "h"),  # alibaba_chaoyang -> shanghai_towers
    ((4464.0, 1571.5), (4646.0, 1824.5), 190.34, 1.0, "h"),  # shanghai_skyline -> nyse
    ((4464.0, 2652.0), (4646.0, 2543.5), 200.91, 1.0, "h"),  # alibaba_chaoyang_b -> nyse_floor
    ((4464.0, 3731.5), (4486.0, 3711.5), 211.89, 1.0, "h"),  # hangzhou_brokenbridge -> sh_lujiazui_night
    ((4464.0, 4311.0), (4486.0, 4328.5), 216.93, 1.0, "h"),  # alibaba_taiwan -> sh_pudong_pano
    ((5054.0, 1824.5), (5236.0, 1613.0), 249.14, 1.0, "h"),  # nyse -> alibaba_beijing_hq
    ((5054.0, 2543.5), (5236.0, 2623.5), 264.17, 1.0, "h"),  # nyse_floor -> pudong_bund
    ((5214.0, 4328.5), (5236.0, 4303.5), 270.65, 1.0, "h"),  # sh_pudong_pano -> sh_bluehour_swfc
    ((5214.0, 4928.0), (5236.0, 4898.0), 279.19, 1.0, "h"),  # jack_ma_2017 -> sh_bund_night23
    ((5824.0, 1029.5), (5986.0, 988.0), 309.16, 1.0, "h"),  # jack_ma_davos2018 -> sh_bund_night26
    ((5964.0, 3213.5), (6156.0, 3313.0), 344.24, 1.0, "h"),  # hong_kong_exchange -> sh_pearl_mottl
    ((6544.0, 3313.0), (6876.0, 3593.5), 417.6, 1.0, "h"),  # sh_pearl_mottl -> ma_press2007
    ((7464.0, 483.5), (7486.0, 512.5), 451.48, 1.0, "h"),  # beijing_tiananmen02 -> rural_guangxi
    ((7294.0, 1687.0), (7486.0, 1641.0), 467.83, 1.0, "h"),  # sh_swfc_2024 -> ma_am2018_b
    ((7304.0, 2910.5), (7656.0, 2827.0), 484.81, 1.0, "h"),  # hainan -> sh_pearl_ermell
    ((7324.0, 3593.5), (7486.0, 3503.5), 499.67, 1.0, "h"),  # ma_press2007 -> sh_yugarden
    ((7464.0, 4785.5), (7486.0, 4593.5), 518.95, 1.0, "h"),  # rural_school -> sh_lujiazui_2017
    ((8214.0, 3503.5), (8236.0, 3557.5), 577.65, 1.0, "h"),  # sh_yugarden -> hangzhou_qianjiang
    ((8214.0, 4593.5), (8376.0, 4728.0), 599.14, 1.0, "h"),  # sh_lujiazui_2017 -> xi_jinping_2024
    ((8964.0, 1941.5), (9876.0, 2091.0), 625.95, 1.3, "h"),  # sh_bund_night25 -> ma_tianjin2008b
    ((2964.0, 5093.5), (2986.0, 4707.0), 125.52, 1.0, "h2"),  # jack_ma_2007 -> alibaba_shenzhen
    ((4464.0, 991.0), (4656.0, 570.0), 181.74, 1.0, "h2"),  # alibaba_xixi4 -> shanghai_towers
    ((6714.0, 2109.5), (6906.0, 1687.0), 393.45, 1.0, "h2"),  # great_hall -> sh_swfc_2024
    ((6714.0, 3989.5), (6876.0, 3593.5), 417.6, 1.0, "h2"),  # sh_nanjing_rd -> ma_press2007
    ((8214.0, 5174.0), (8376.0, 4728.0), 599.14, 1.0, "h2"),  # alibaba_xiongan -> xi_jinping_2024
    ((8964.0, 904.0), (9736.0, 483.5), 612.75, 1.3, "h2"),  # alibaba_chaoyang_street -> ma_tianjin2008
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
# red ovals (v3, gate l): one hand-drawn red oval per typewriter tag, centred
# on the tag's photo (62% of the photo half-extents), drawn at the tag t0.
# Together with the 81-rope web, every composition has visible red.
# (centre, rx, ry, t0, dur). Generated by jackma-v2-fix/gen_ropes.py.
ELLS = [(BEIJING, 45, 30, 337.10, .5),  # circle on the Beijing pin (kept from v2)
    ((2600, 484), 226, 153, 0.28, 0.8),  # oval: JACK MA
    ((2600, 1600), 226, 153, 9.31, 0.8),  # oval: HANGZHOU
    ((2600, 2214), 226, 153, 20.41, 0.8),  # oval: MA YUN
    ((2600, 3330), 226, 153, 32.84, 0.8),  # oval: HARVARD
    ((2600, 3948), 226, 153, 41.7, 0.8),  # oval: KFC
    ((3350, 474), 139, 148, 65.6, 0.8),  # oval: UNITED STATES
    ((3350, 2661), 226, 104, 99.07, 0.8),  # oval: ALIBABA
    ((3350, 4206), 226, 131, 120.4, 0.8),  # oval: OPEN SESAME
    ((3350, 4707), 226, 171, 125.52, 0.8),  # oval: $25 MILLION
    ((4100, 991), 226, 153, 139.87, 0.8),  # oval: TAOBAO
    ((4100, 3732), 226, 153, 167.12, 0.8),  # oval: BEAT EBAY
    ((4100, 4311), 226, 131, 171.48, 0.8),  # oval: ALIPAY
    ((4850, 1824), 126, 185, 190.34, 0.8),  # oval: NEW YORK
    ((5600, 1030), 139, 182, 236.3, 0.8),  # oval: STEP DOWN
    ((5600, 2624), 226, 137, 264.17, 0.8),  # oval: SHANGHAI
    ((5600, 3214), 226, 153, 266.02, 0.8),  # oval: HONG KONG
    ((5600, 4898), 226, 171, 279.19, 0.8),  # oval: THE BUND
    ((6350, 988), 226, 138, 309.16, 0.8),  # oval: PAWNSHOP
    ((6350, 2110), 226, 153, 324.96, 0.8),  # oval: BEIJING
    ((6350, 3313), 120, 176, 344.24, 0.8),  # oval: SUSPENDED
    ((6350, 3990), 226, 171, 355.23, 0.8),  # oval: DEAD IN A DAY
    ((7100, 484), 226, 153, 381.94, 0.8),  # oval: BEIJING
    ((7100, 2910), 126, 166, 405.58, 0.8),  # oval: HAINAN
    ((7100, 3594), 139, 106, 417.6, 0.8),  # oval: DECEMBER 2020
    ((7100, 4786), 226, 171, 434.5, 0.8),  # oval: RURAL CHINA
    ((7850, 512), 226, 171, 451.48, 0.8),  # oval: THE RETURN
    ((7850, 2827), 120, 157, 484.81, 0.8),  # oval: THE CRACKDOWN
    ((7850, 4594), 226, 153, 518.95, 0.8),  # oval: $2.8 BILLION FINE
    ((8600, 904), 226, 171, 541.06, 0.8),  # oval: GAVE UP CONTROL
    ((8600, 1942), 226, 153, 559.41, 0.8),  # oval: $984 MILLION
    ((8600, 3558), 226, 153, 577.65, 0.8),  # oval: BACK IN HANGZHOU
    ((8600, 4728), 139, 187, 599.14, 0.8),  # oval: XI JINPING
    ((10100, 484), 226, 315, 612.75, 0.8),  # oval: THE SIGNAL
    ((10100, 2091), 139, 113, 639.51, 0.8),  # oval: THE THESIS
]
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((6933.1, 925.0), 107.1, 22.3, 389.28, .9),   # "DETAINED?" ("detained" 389.28)
          ((6922.3, 2274.2), 96.3, 19.8, 399.55, .9)]   # "CONFIRMED" ("confirmed" 399.55)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((4586.0, 1174.2), (4770.7, 1174.2), 187.21, .5),   # $25 BILLION (drawn at landing; word "twenty-five" 192.92)
              ((5336.0, 3679.5), (5573.4, 3679.5), 267.43, .5),   # $37 BILLION ("thirty-seven" 267.43)
              ((7586.0, 3999.0), (7912.2, 3999.0), 511.61, .5),   # $2.8 BILLION FINE ("two point eight" 511.61)
              ((6836.0, 5279.0), (7160.0, 5279.0), 438.25, .5)]   # 20 JANUARY 2021 (v3, gate l: red in the 438.25 paper-led composition)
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
        d.line([a, b], fill=RED+(230,), width=max(2, int(4*z)))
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
        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*10)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 5: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+32)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+60], fill=(14, 14, 14, LA))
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
            ch_a = 0.0
            for (c0, c1, _ct, _cs) in CHAPTER_CARDS:
                ch_a = max(ch_a, ss((t-c0)/.3) * (1-ss((t-(c1-0.4))/.4)))
            low = ch_a > 0.05
            out *= 1 - .45*a
            fl = math.exp(-(t-yt0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            out += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            y0 = 700 if low else 150
            f2 = font(SERIF, 140 if low else 170)
            w2 = f2.getbbox(ys)[2]
            dy = int((1 - ss((t-yt0)/.6)) * 60)
            d.line([(W/2 - w2/2 - 120, y0 - 20), (W/2 - w2/2 - 40, y0 - 20)], fill=(200, 200, 190, al), width=3)
            d.line([(W/2 + w2/2 + 40, y0 - 20), (W/2 + w2/2 + 120, y0 - 20)], fill=(200, 200, 190, al), width=3)
            d.text(((W-w2)/2, y0 + dy), ys, font=f2, fill=(240, 236, 225, al))
            if low:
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
    # ---- CH 1 THE TEACHER: Map Board (China provinces map at 500,350 size 1500x1225) ----
    add(make_card(IMG["jack_ma_2018"], 700), 2600, 483.5, -2, 0.28)
    add(make_paper([('RICHEST MAN IN CHINA', 36), ('TWENTY-ONE MINUTES', 36), ('THEN HE VANISHED', 32)], 600, 350), 2600, 1042.0, 2, 7.35)
    add(make_card(IMG["hangzhou"], 700), 2600, 1599.5, -2, 9.31)
    # ---- CH 4 ----
    add(make_card(IMG["hangzhou_qiantang"], 700), 2600, 2214.5, 2, 20.41)
    add(make_paper([('BORN MA YUN', 36), ('10 SEPTEMBER 1964', 32)], 600, 350), 2600, 2772.0, -2, 31.47)
    add(make_card(IMG["harvard_yard"], 700), 2600, 3330.5, -2, 32.84)
    add(make_card(IMG["kfc_hangzhou"], 700), 2600, 3947.5, 2, 41.70)
    add(make_paper([('KFC: 24 APPLIED', 36), ('23 HIRED · HE WAS NOT', 28)], 600, 350), 2600, 4506.0, -2, 47.37)
    add(make_card(IMG["jack_ma_2007"], 700), 2600, 5093.5, 2, 51.99)
    # ---- CH 2 ----
    add(make_card(IMG["jack_ma_2008"], 420), 3350, 474.0, -2, 65.60)
    add(make_paper([('1995 · UNITED STATES', 36), ('THE INVESTOR WAS A CON MAN', 28)], 600, 350), 3350, 1023.0, 2, 76.98)
    add(make_card(IMG["hangzhou_lingyin"], 700), 3350, 1580.5, -2, 80.80)
    # ---- CH 4 ----
    add(make_card(IMG["alibaba_binjiang"], 700), 3350, 2160.0, 2, 95.86)
    add(make_card(IMG["alibaba_hq"], 700), 3350, 2661.0, -2, 99.07)
    add(make_card(IMG["alibaba_binjiang2021"], 700), 3350, 3162.0, 2, 115.70)
    add(make_paper([('ALIBABA', 40), ('OPEN SESAME', 32)], 550, 350), 3350, 3684.0, -2, 118.53)
    add(make_card(IMG["taobao_city"], 700), 3350, 4206.0, 2, 120.40)
    add(make_card(IMG["alibaba_shenzhen"], 700), 3350, 4707.0, -2, 125.52)
    add(make_paper([('$25 MILLION', 36), ('GOLDMAN · SOFTBANK', 32)], 600, 350), 3350, 5186.0, 2, 129.18)
    # ---- CH 2 ----
    add(make_card(IMG["alibaba_chaoyang"], 700), 4100, 447.0, 2, 132.95)
    add(make_card(IMG["alibaba_xixi4"], 700), 4100, 991.0, -2, 139.87)
    add(make_card(IMG["shanghai_skyline"], 700), 4100, 1571.5, 2, 145.74)
    # ---- CH 5 ----
    add(make_paper([('SHARK IN THE OCEAN', 36), ('CROCODILE IN THE YANGTZE', 28)], 600, 350), 4100, 2130.0, -2, 154.20)
    add(make_card(IMG["alibaba_chaoyang_b"], 700), 4100, 2652.0, 2, 157.74)
    add(make_paper([('TAOBAO PASSED EBAY', 36), ('EBAY SHUT ITS CHINA SITE · 2006', 28)], 600, 350), 4100, 3174.0, -2, 161.85)
    add(make_card(IMG["hangzhou_brokenbridge"], 700), 4100, 3731.5, 2, 167.12)
    add(make_card(IMG["alibaba_taiwan"], 700), 4100, 4311.0, -2, 171.48)
    add(make_paper([('ALIPAY', 40), ('MONEY IN THE MIDDLE', 32)], 550, 350), 4100, 4833.0, 2, 176.12)
    # ---- CH 2 ----
    add(make_card(IMG["shanghai_towers"], 360), 4850, 570.0, -2, 181.74)
    add(make_paper([('19 SEPTEMBER 2014', 36), ('$25 BILLION · LARGEST IPO', 28)], 600, 350), 4850, 1215.0, 2, 187.21)
    add(make_card(IMG["nyse"], 380), 4850, 1824.5, -2, 190.34)
    # ---- CH 5 ----
    add(make_card(IMG["nyse_floor"], 380), 4850, 2543.5, 2, 200.91)
    add(make_paper([('$867 MILLION', 36), ('SOLD THAT DAY', 32)], 600, 350), 4850, 3153.0, -2, 204.09)
    add(make_card(IMG["sh_lujiazui_night"], 700), 4850, 3711.5, 2, 211.89)
    add(make_card(IMG["sh_pudong_pano"], 700), 4850, 4328.5, -2, 216.93)
    add(make_card(IMG["jack_ma_2017"], 700), 4850, 4928.0, 2, 220.07)
    add(make_card(IMG["ma_am2018_a"], 700), 4850, 5510.0, -2, 230.27)
    # ---- CH 2 ----
    add(make_paper([('STEP DOWN WITHIN A YEAR', 36), ('PHILANTHROPY', 36)], 600, 350), 5600, 425.0, 2, 235.48)
    add(make_card(IMG["jack_ma_davos2018"], 420), 5600, 1029.5, -2, 236.30)
    add(make_card(IMG["alibaba_beijing_hq"], 700), 5600, 1613.0, 2, 249.14)
    # ---- CH 5 ----
    add(make_paper([('ANT GROUP', 40), ('$315 BILLION', 32)], 550, 350), 5600, 2092.0, -2, 261.42)
    add(make_card(IMG["pudong_bund"], 700), 5600, 2623.5, 2, 264.17)
    add(make_card(IMG["hong_kong_exchange"], 700), 5600, 3213.5, -2, 266.02)
    add(make_paper([('$37 BILLION', 36), ('LARGEST IPO IN HISTORY', 28)], 600, 350), 5600, 3772.0, 2, 267.43)
    add(make_card(IMG["sh_bluehour_swfc"], 700), 5600, 4303.5, -2, 270.65)
    add(make_card(IMG["sh_bund_night23"], 700), 5600, 4898.0, 2, 279.19)
    add(make_paper([('THE LISTING WAS DAYS AWAY', 32)], 600, 350), 5600, 5461.0, -2, 282.84)
    # ---- CH 2 ----
    add(make_paper([('GOVERNOR YI GANG', 36), ('IN THE AUDIENCE', 32)], 600, 350), 6350, 425.0, -2, 295.87)
    add(make_card(IMG["sh_bund_night26"], 700), 6350, 988.0, 2, 309.16)
    add(make_paper([('PAWNSHOP MENTALITY', 36), ('ONLY LEND TO THE RICH', 28)], 600, 350), 6350, 1551.0, -2, 317.42)
    # ---- CH 5 ----
    add(make_card(IMG["great_hall"], 700), 6350, 2109.5, -2, 324.96)
    add(make_paper([('3 NOVEMBER', 36), ('IPO SUSPENDED', 32)], 600, 350), 6350, 2668.0, 2, 341.58)
    add(make_card(IMG["sh_pearl_mottl"], 360), 6350, 3313.0, -2, 344.24)
    add(make_card(IMG["sh_nanjing_rd"], 700), 6350, 3989.5, 2, 355.23)
    add(make_paper([('LARGEST IPO IN HISTORY', 36), ('DEAD IN A DAY', 32)], 600, 350), 6350, 4521.0, -2, 359.43)
    add(make_paper([('ONCE EVERY THREE DAYS', 36), ('ONCE A WEEK', 36)], 600, 350), 6350, 5021.0, -2, 374.75)
    # ---- CH 2 ----
    add(make_card(IMG["beijing_tiananmen02"], 700), 7100, 483.5, 2, 381.94)
    add(make_paper([('DETAINED? HOUSE ARREST?', 36), ('RUMOURS FILLED THE GAP', 28)], 600, 350), 7100, 1042.0, -2, 387.65)
    add(make_card(IMG["sh_swfc_2024"], 360), 7100, 1687.0, 2, 393.45)
    # ---- CH 5 ----
    add(make_paper([('NO RELIABLE SOURCE', 36), ('CONFIRMED DETENTION', 32)], 600, 350), 7100, 2332.0, 2, 398.62)
    add(make_card(IMG["hainan"], 380), 7100, 2910.5, -2, 405.58)
    add(make_card(IMG["ma_press2007"], 420), 7100, 3593.5, 2, 417.60)
    add(make_paper([('$859 BILLION TO $586 BILLION', 32)], 600, 350), 7100, 4198.0, -2, 424.93)
    add(make_card(IMG["rural_school"], 700), 7100, 4785.5, 2, 434.50)
    add(make_paper([('20 JANUARY 2021', 36), ('FIFTY-SECOND VIDEO', 32)], 600, 350), 7100, 5373.0, -2, 438.25)
    # ---- CH 2 ----
    add(make_card(IMG["rural_guangxi"], 700), 7850, 512.5, -2, 451.48)
    add(make_paper([('SHARES +7% THAT DAY', 36)], 550, 350), 7850, 1100.0, 2, 464.91)
    add(make_card(IMG["ma_am2018_b"], 700), 7850, 1641.0, 2, 467.83)
    # ---- CH 5 ----
    add(make_paper([('NO INTERVIEWS', 36), ('NO CONFERENCES', 32)], 600, 350), 7850, 2182.0, -2, 475.31)
    add(make_card(IMG["sh_pearl_ermell"], 360), 7850, 2827.0, 2, 484.81)
    add(make_card(IMG["sh_yugarden"], 700), 7850, 3503.5, -2, 499.67)
    add(make_paper([('10 APRIL 2021', 36), ('$2.8 BILLION FINE', 32)], 600, 350), 7850, 4035.0, -2, 505.48)
    add(make_card(IMG["sh_lujiazui_2017"], 700), 7850, 4593.5, 2, 518.95)
    add(make_card(IMG["alibaba_xiongan"], 700), 7850, 5174.0, -2, 523.09)
    # ---- CH 2 ----
    add(make_paper([('FINANCIAL HOLDING COMPANY', 32), ('STRICTER RULES', 32)], 600, 350), 8600, 425.0, 2, 539.00)
    add(make_card(IMG["alibaba_chaoyang_street"], 700), 8600, 904.0, 2, 541.06)
    add(make_paper([('53% TO 6%', 36), ('VOTING POWER', 32)], 550, 350), 8600, 1383.0, -2, 548.06)
    add(make_card(IMG["sh_bund_night25"], 700), 8600, 1941.5, -2, 559.41)
    # ---- CH 5 ----
    add(make_paper([('7 JULY 2023', 36), ('$984 MILLION FINE', 32)], 600, 350), 8600, 2500.0, 2, 564.03)
    add(make_paper([('NEVER LISTED AT ALL', 36)], 550, 350), 8600, 3000.0, -2, 576.46)
    add(make_card(IMG["hangzhou_qianjiang"], 700), 8600, 3557.5, 2, 577.65)
    add(make_paper([('MARCH 2023', 36), ('BACK IN HANGZHOU', 32)], 600, 350), 8600, 4115.0, -2, 585.23)
    add(make_card(IMG["xi_jinping_2024"], 420), 8600, 4728.0, 2, 599.14)
    add(make_paper([('17 FEBRUARY 2025', 36), ('XI JINPING', 36)], 600, 350), 8600, 5341.0, -2, 602.19)
    # ---- CH 2 ----
    add(make_paper([("HE SHOOK THE PRESIDENT'S HAND", 32)], 600, 350), 9350, 425.0, 2, 608.08)
    add(make_card(IMG["ma_tianjin2008"], 700), 10100, 483.5, -2, 612.75)
    add(make_paper([('SHARES +6% · +50% IN A MONTH', 32)], 600, 350), 10100, 1175.0, 2, 614.26)
    add(make_paper([('NOTHING WAS GIVEN BACK', 36)], 550, 350), 10100, 1542.0, -2, 625.21)
    # ---- CH 5 ----
    add(make_card(IMG["ma_tianjin2008b"], 420), 10100, 2091.0, 2, 625.95)
    add(make_paper([('YOU ARE ALLOWED TO GET RICH', 32), ('BUT NOT TO FORGET', 32)], 600, 350), 10100, 2640.0, -2, 639.51)
    add(make_card(IMG["jack_ma_stgallen"], 700), 10100, 3198.5, 2, 647.59)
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
