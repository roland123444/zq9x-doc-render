"""Taylor Swift — board engine (video #12 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: $2.08 BILLION is ticket
sales ONLY (149 shows, 10,168,008 tickets); Pollstar's ~$2.2B is an
estimate, never fact; $1.04 BILLION was the 2023-only first-60-shows
figure, never the tour total. "Stolen" is HER word — the sale itself was
legal. Buyback 30 May 2025 confirmed, price undisclosed — Billboard's
~$360M is an estimate only, never fact.

Stamps: none (nobody was killed). Marks: no red X (no disputed claim
needs one); four red underlines on the big spoken sums (L23 "149 SHOWS";
L32 "1.04 BILLION"; L33 "2.08 BILLION DOLLARS" and "10,168,008 TICKETS").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (692.81 s, 20,784 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 687.81, reveal zoom-out at 680.22.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    bluebird_nashville="bluebird_nashville.jpg",
    bracelets="bracelets.jpg",
    bracelets_fans="bracelets_fans.png",
    braun="braun.jpg",
    broadway_nashville="broadway_nashville.jpg",
    cmhof="cmhof.jpg",
    doj_building="doj_building.jpg",
    elton_john="elton_john.jpg",
    eras_1989_wide="eras_1989_wide.jpg",
    eras_arlington_vigilante="eras_arlington_vigilante.jpg",
    eras_bcplace_landscape="eras_bcplace_landscape.jpg",
    eras_fearless2="eras_fearless2.jpg",
    eras_fearless_pano="eras_fearless_pano.jpg",
    eras_lover_wide="eras_lover_wide.jpg",
    eras_midnights="eras_midnights.jpg",
    eras_red2="eras_red2.jpg",
    eras_red3="eras_red3.jpg",
    eras_red_inglewood="eras_red_inglewood.jpg",
    eras_rio="eras_rio.jpg",
    eras_ttpd="eras_ttpd.png",
    fearless_newark="fearless_newark.jpg",
    fearless_prudential="fearless_prudential.jpg",
    fearless_young="fearless_young.jpg",
    glendale_stadium="glendale_stadium.jpg",
    grammy_award="grammy_award.jpg",
    grammy_trophies2="grammy_trophies2.jpg",
    mcg="mcg.jpg",
    mcgraw="mcgraw.jpg",
    nashville_downtown="nashville_downtown.jpg",
    paris_arena="paris_arena.jpg",
    philadelphia="philadelphia.jpg",
    reading_skyline="reading_skyline.jpg",
    rep_delicate="rep_delicate.jpg",
    rep_stage_msp="rep_stage_msp.jpg",
    rogers_centre="rogers_centre.jpg",
    senate_hearing="senate_hearing.jpg",
    songbook_1989b="songbook_1989b.jpg",
    speaknow_paris="speaknow_paris.jpg",
    taylor_1989_set="taylor_1989_set.jpg",
    taylor_arlington="taylor_arlington.jpg",
    taylor_bcplace="taylor_bcplace.jpg",
    taylor_folklore_set="taylor_folklore_set.jpg",
    taylor_london="taylor_london.jpg",
    taylor_lover_sofi="taylor_lover_sofi.jpg",
    taylor_red_set="taylor_red_set.jpg",
    taylor_reputation_set="taylor_reputation_set.jpg",
    taylor_santaclara="taylor_santaclara.jpg",
    taylor_singapore="taylor_singapore.jpg",
    taylor_speaknow_set="taylor_speaknow_set.jpg",
    taylor_vma2023="taylor_vma2023.png",
    tour1989_ford004="tour1989_ford004.jpg",
    treefarm="treefarm.jpg",
    wembley="wembley.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "taylor_vma2023.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "taylor_vma2023.png")

W, H, FPS = 1920, 1080, 30
DUR = 692.81  # 20,784 frames; voice 692.81, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 679.22  # reveal zoom-out (L40 start); tags fade 7s after t0, never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# No map in this film (Taylor: no map card). MAP_US is unused.
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225
# No second map view either (MAP_DC is unused).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# No pasted map in this film (Taylor: the maps are photo cards).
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
    # No pasted map in this film (Taylor: the maps are photo cards) — bare board.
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
     (0.00, 500, 1094.0, 0.75, -2),
     (1.68, 500, 620.6, 1.08, -2),
     (2.96, 500, 1311.9, 1.10, 2),
     (7.43, 500.0, 1310.8, 0.68, -3),
     (8.93, 500.0, 927.5, 0.63, 3),
     (23.00, 500, 2174.0, 1.18, -2),
     (25.50, 500.0, 2591.6, 0.68, 2),
     (30.77, 500.0, 2444.5, 0.73, -3),
     (34.35, 500.0, 2500.8, 0.67, -2.5),
     (36.14, 500.0, 2532.2, 0.73, 0),
     (37.94, 500.0, 2683.5, 0.89, -2),
     (39.16, 500, 1374.0, 1.00, 3),
     (40.38, 500, 3953.5, 0.99, 3),
     (42.88, 500.0, 3325.4, 0.63, 2),
     (45.06, 500, 4569.5, 1.18, -2),
     (47.38, 500, 3953.5, 1.18, 3),
     (55.85, 500, 5252.6, 1.08, -2),
     (59.66, 1450, 5670.6, 1.08, 2),
     (60.02, 1070.0, 5338.8, 0.68, -3),
     (61.84, 1046.3, 5577.9, 0.62, 0),
     (63.67, 1022.5, 5338.4, 0.63, 0.0),
     (65.49, 998.7, 5555.5, 0.62, 0),
     (67.31, 975.0, 5298.8, 0.68, 3),
     (68.81, 737.5, 5230.9, 0.81, 0),
     (70.31, 500, 5252.6, 1.08, -2),
     (76.63, 1450, 4353.9, 1.02, 2),
     (77.82, 1189.5, 4188.6, 0.71, 0),
     (79.02, 1121.4, 4176.2, 0.70, 0),
     (80.22, 1198.8, 4160.0, 0.60, 0),
     (81.41, 1276.1, 4181.3, 0.73, 2.5),
     (86.20, 1450.0, 3059.1, 0.68, 3),
     (86.70, 1450, 3379.0, 1.18, -3),
     (87.70, 1450.0, 3387.1, 0.68, -2),
     (92.66, 1450.0, 1782.4, 1.08, 2),
     (93.91, 1224.8, 2401.7, 0.78, 0),
     (95.16, 1450.0, 2239.2, 0.63, -3),
     (96.48, 1510.0, 2251.0, 0.55, 0),
     (97.80, 1450.0, 2262.9, 0.55, 0),
     (100.44, 1450.0, 2407.8, 0.68, 3),
     (101.94, 1178.0, 2427.2, 0.72, 0),
     (103.44, 1450, 2446.6, 1.08, -2),
     (109.22, 1450, 1776.0, 1.10, 2),
     (111.72, 1369.7, 1266.0, 0.73, 3),
     (115.47, 2400, 620.6, 1.08, -3),
     (116.47, 2396.0, 827.9, 0.68, -2),
     (119.47, 1450.0, 1690.8, 1.18, 2),
     (126.69, 2400.0, 597.5, 1.18, 2),
     (128.50, 2400.0, 636.1, 1.06, 0),
     (130.31, 2400.0, -43.6, 1.08, -2),
     (133.94, 2400.0, 1276.2, 1.08, -3),
     (135.19, 2131.2, 1506.1, 0.72, 0),
     (136.44, 2400.0, 1526.2, 0.68, 3),
     (138.08, 1450, 2000.0, 0.68, -2),
     (141.08, 2400, 1940.6, 1.08, 2),
     (154.25, 2400.0, 3634.0, 1.08, -3),
     (156.75, 2400.0, 2781.2, 0.63, -2),
     (159.45, 2400, 3960.6, 1.08, 3),
     (161.98, 2400, 4660.6, 1.08, -3),
     (165.65, 2400.0, 5338.9, 0.68, -2),
     (170.02, 2400, 4660.6, 1.08, 2),
     (174.39, 3350, 5670.6, 1.08, 3),
     (175.39, 2393.4, 5338.7, 0.68, 2),
     (178.39, 2400, 4660.6, 1.08, -3),
     (187.26, 3350, 4970.6, 1.08, 3),
     (188.62, 3302.8, 4806.3, 0.78, 0),
     (189.99, 3350.0, 4292.0, 0.59, -2),
     (197.47, 3626.5, 4827.7, 0.80, -2.5),
     (204.94, 3350.0, 4315.4, 1.10, -3),
     (208.57, 3350, 3356.5, 1.10, -3),
     (209.82, 3315.8, 3505.7, 0.70, 0),
     (211.07, 3350.0, 3634.6, 0.63, 3),
     (212.98, 3350, 2413.6, 1.08, -2),
     (215.48, 3350.0, 1444.1, 0.68, 2),
     (217.60, 3350.0, 2197.3, 0.68, -3),
     (219.10, 3270.7, 2086.1, 0.72, 0),
     (220.60, 3350, 2413.6, 1.08, 3),
     (236.17, 3350, 1229.5, 1.10, -2),
     (237.42, 3277.1, 1101.0, 1.18, 0),
     (238.67, 3350.0, 959.9, 0.68, 2),
     (240.54, 3350.0, 528.8, 0.62, 0),
     (242.42, 3350.0, 897.8, 0.63, -0.5),
     (246.17, 3350.0, 1743.5, 0.54, -3),
     (249.17, 3350, 1229.5, 1.18, 3),
     (265.26, 4300.0, 667.2, 1.02, -2),
     (266.51, 4063.8, 1038.7, 0.78, 0),
     (267.76, 4300.0, 525.4, 0.63, 2),
     (269.14, 4300, 1557.6, 1.08, -3),
     (269.34, 4300.0, 1256.8, 1.10, 3),
     (271.64, 4300.0, 1834.8, 0.63, 3),
     (273.26, 4300.0, 1794.6, 0.62, 0),
     (274.89, 4300.0, 1410.9, 0.68, -2),
     (276.39, 4031.2, 1468.9, 0.81, 0),
     (277.89, 4300, 1557.6, 1.08, 2),
     (284.98, 4300, 2464.2, 1.08, -3),
     (288.08, 4300.0, 3246.5, 0.68, 3),
     (292.58, 4300, 2567.6, 1.08, 2),
     (300.88, 4300, 3577.6, 1.08, -3),
     (304.67, 4300, 4277.6, 1.08, 3),
     (317.26, 4300, 4977.6, 1.08, -2),
     (318.73, 4225.3, 5213.4, 0.72, 0),
     (320.19, 4416.7, 5117.2, 0.72, 0),
     (323.13, 4300.0, 5173.1, 0.73, 0.0),
     (329.01, 4500.0, 5255.0, 0.68, 2),
     (331.26, 4293.5, 5250.9, 0.70, 0),
     (332.38, 4230.2, 5613.7, 0.71, 0),
     (333.51, 4300, 4977.6, 1.08, 3),
     (335.38, 4300.0, 4991.4, 1.02, 0),
     (337.26, 4300.0, 5339.5, 1.10, -2),
     (337.64, 5250, 5673.9, 0.94, -2),
     (338.89, 5177.1, 5681.4, 0.81, 0),
     (340.14, 5250.0, 5689.0, 0.68, 2),
     (343.93, 5131.2, 5713.7, 0.63, -0.5),
     (347.72, 5012.5, 5555.2, 0.73, -3),
     (354.62, 5250, 4715.9, 1.10, 3),
     (357.12, 5250.0, 3765.3, 0.68, -2),
     (360.55, 5350.0, 4351.8, 0.63, 2),
     (363.55, 5250, 4865.9, 1.10, -3),
     (369.09, 5250, 3071.5, 1.18, 3),
     (371.59, 5250.0, 2457.1, 0.63, 2),
     (373.05, 5168.6, 2291.8, 1.18, 0),
     (374.51, 5250, 2456.0, 1.10, -2),
     (379.97, 5250.0, 1861.3, 1.18, 2),
     (380.77, 5250.0, 2551.5, 0.68, -3),
     (383.77, 5250, 3071.5, 1.18, 3),
     (390.14, 5250, 1594.0, 1.18, -2),
     (391.93, 5123.4, 1474.3, 0.76, 0),
     (393.72, 5250.0, 1354.6, 0.68, -3),
     (395.21, 5250, 715.6, 1.08, 2),
     (398.22, 5250, 1594.0, 1.18, -2),
     (404.69, 6200, 620.6, 1.08, 2),
     (409.31, 6508.0, 746.5, 0.78, -0.5),
     (410.47, 6196.5, 922.8, 0.65, 0),
     (411.62, 6158.0, 505.8, 0.41, 0),
     (413.92, 6200.0, 498.0, 0.41, -3),
     (415.05, 6158.4, 915.8, 0.66, 0),
     (416.17, 6116.9, 759.3, 0.78, 0),
     (417.30, 5993.6, 690.0, 0.86, 0),
     (418.42, 6200, 620.6, 1.08, -2),
     (420.67, 6200, 1621.9, 1.10, 2),
     (421.90, 6200, 2659.9, 1.10, -3),
     (427.40, 6200.0, 1936.7, 0.68, -2),
     (427.90, 6200, 3249.0, 1.18, 3),
     (428.90, 6194.6, 2636.6, 0.68, 2),
     (446.33, 6200.0, 3603.9, 1.18, -3),
     (448.04, 6200.0, 4600.6, 1.10, -3),
     (450.54, 6200.0, 3953.6, 0.68, 3),
     (454.64, 6200, 5240.6, 1.08, 2),
     (454.84, 6200.0, 4939.8, 1.10, 3),
     (457.14, 6200.0, 5518.0, 0.68, -3),
     (458.41, 6200.0, 5306.7, 0.62, 0),
     (459.69, 6200.0, 5215.0, 0.63, 3),
     (461.19, 5977.0, 5141.1, 0.70, 0),
     (462.69, 6200, 5240.6, 1.08, -2),
     (475.78, 7150, 5670.6, 1.08, 2),
     (478.93, 7150, 4970.6, 1.08, -3),
     (490.88, 7150, 4270.6, 1.08, 3),
     (494.10, 7656.4, 4093.5, 0.78, 0.5),
     (497.31, 7150.0, 3592.0, 0.59, -2),
     (501.81, 7150, 4270.6, 1.08, -3),
     (507.80, 7150, 3300.6, 1.17, 3),
     (510.30, 7150.0, 1903.6, 0.63, -2),
     (513.88, 7150.0, 3055.9, 0.63, 0.0),
     (515.67, 7150.0, 3145.9, 0.62, 0),
     (517.47, 7150.0, 3024.1, 0.68, 2),
     (532.73, 7150.0, 656.2, 1.08, -3),
     (535.23, 7150.0, 1598.0, 0.55, 3),
     (539.73, 7150.0, 656.4, 1.08, 2),
     (555.08, 8100, 620.6, 1.08, -3),
     (557.58, 7363.2, 742.5, 0.68, 3),
     (559.08, 7625.0, 334.6, 0.68, -2),
     (562.08, 8100, 620.6, 1.08, 2),
     (563.45, 8160.0, 609.1, 1.06, 0),
     (564.82, 8100.0, 597.5, 1.18, -2),
     (565.27, 8100, 1630.6, 1.08, -3),
     (567.77, 8100.0, 2402.7, 0.68, 3),
     (569.64, 8160.0, 1686.0, 0.62, 0),
     (571.52, 8100.0, 1696.4, 0.63, 0.5),
     (575.28, 8100.0, 1605.0, 0.63, -2),
     (576.78, 8080.3, 1490.1, 0.70, 0),
     (578.28, 8100, 1630.6, 1.08, 2),
     (582.12, 8100, 2631.9, 1.10, -3),
     (583.37, 8002.6, 2738.6, 0.81, 0),
     (584.62, 8100.0, 2997.4, 0.63, 3),
     (586.46, 8100.0, 2808.7, 0.58, 0),
     (588.30, 8100.0, 2620.0, 0.69, 0),
     (590.14, 8095.1, 2901.6, 0.70, 0),
     (591.98, 8090.3, 2550.9, 0.80, 2.5),
     (593.82, 8002.4, 2834.5, 0.79, 0),
     (595.65, 7914.5, 2730.5, 0.89, 0),
     (597.49, 7859.4, 2699.7, 0.93, 0),
     (599.33, 8100.0, 2993.8, 1.11, 2),
     (600.49, 8100.0, 2647.8, 1.04, 0),
     (601.64, 8100, 2631.9, 1.10, -3),
     (603.95, 7900, 4147.0, 0.88, 2),
     (605.20, 7992.9, 4021.3, 0.78, 0),
     (606.45, 8100.0, 3895.6, 0.63, -3),
     (607.58, 8045.1, 3948.1, 0.66, 0),
     (608.70, 7990.2, 4021.3, 0.78, 0),
     (609.83, 7917.2, 4084.2, 0.84, 0),
     (610.95, 8100, 4147.0, 1.02, -2),
     (613.50, 8100, 5087.9, 1.10, 2),
     (613.70, 8100.0, 4783.8, 1.10, -3),
     (616.00, 8100.0, 5364.4, 0.59, -3),
     (617.50, 8100.0, 4626.9, 0.63, 3),
     (620.50, 8100, 5437.9, 1.10, -2),
     (629.99, 9050, 5376.5, 1.10, 2),
     (631.24, 8774.2, 5228.2, 0.73, 0),
     (632.49, 9050.0, 5220.7, 0.68, -3),
     (637.15, 9050.0, 5334.9, 0.63, 0.0),
     (641.81, 9050.0, 5376.5, 0.63, 3),
     (643.31, 8810.1, 5268.6, 0.70, 0),
     (644.81, 9050, 5376.5, 1.10, -2),
     (648.08, 9050, 4123.6, 1.08, 2),
     (650.58, 9040.0, 3525.8, 0.63, -3),
     (654.94, 9050.0, 4098.0, 0.63, 3),
     (656.44, 8823.6, 4024.1, 0.78, 0),
     (657.94, 9050, 4123.6, 1.08, -2),
     (662.32, 9050, 2803.6, 1.08, 2),
     (664.82, 9050.0, 2259.7, 0.68, -3),
     (670.85, 9050.0, 2883.7, 0.63, 0.0),
     (672.36, 9020.0, 2813.7, 0.54, 0),
     (673.87, 9110.0, 2793.0, 0.53, 0),
     (676.88, 9050.0, 2778.0, 0.59, 3),
     (679.22, 9050, 1809.5, 1.05, 2),
     (680.22, 5400, 3000, 0.18, 0),
     (684.02, 5400, 3000, 0.16, 0),
     (687.81, 5400, 3000, 0.18, 0),
     (692.81, 5400, 3000, 0.18, 0),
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
        ((700, 1015.0), 'THE $2 BILLION TOUR', 1.68, (40, 40)),
        ((500, 2275.0), 'SHE LOST HER MUSIC', 23.00, (-262.5, 18)),
        ((400, 4132.0), 'BORN · 1989', 40.38, (190, -170)),
        ((500, 5447.0), 'DEMO TAPES · AGE 11', 55.85, (190, -170)),
        ((1450, 4495.0), 'THE BLUEBIRD CAFE', 76.63, (190, 250)),
        ((1600, 2491.0), 'SIGNED · 2005', 92.66, (190, -170)),
        ((1450, 1531.0), 'TIM MCGRAW', 109.22, (190, 250)),
        ((2400, 1835.0), 'YOUNGEST EVER', 133.94, (190, -170)),
        ((2400, 3455.0), 'LEAVING COUNTRY', 154.25, (-221.5, 18)),
        ((2400, 4855.0), 'SHE OWNS IT NOW', 161.98, (190, -170)),
        ((3350, 5215.0), 'SOLD · $300 MILLION', 187.26, (40, 40)),
        ((3350, 3535.0), 'WORST CASE SCENARIO', 208.57, (190, -170)),
        ((3350, 2208.0), 'STOLEN - HER WORD', 212.98, (40, 40)),
        ((3350, 1288.0), 'SOLD AGAIN', 236.17, (190, 250)),
        ((4300, 742.0), "TAYLOR'S VERSION", 265.26, (190, -170)),
        ((4500, 1552.0), 'NUMBER ONE', 269.14, (190, -170)),
        ((4300, 2712.0), 'TEN MINUTES · NO. 1', 284.98, (190, -170)),
        ((4300, 3772.0), 'TWO MORE NO. 1S', 300.88, (190, -170)),
        ((4300, 5172.0), 'THE ERAS TOUR', 317.26, (190, -170)),
        ((5250, 5865.0), 'THE SALE CRASHED', 337.64, (190, 250)),
        ((4850, 4957.0), 'SALE CANCELLED', 354.62, (40, 40)),
        ((5550, 3549.0), 'THE SENATE HEARING', 369.09, (-350, -170)),
        ((5250, 1708.0), '149 SHOWS', 390.14, (190, 250)),
        ((6200, 815.0), 'THE MACHINE', 404.69, (190, -170)),
        ((6750, 2363.0), 'WEMBLEY · 8 NIGHTS', 420.67, (-350, -170)),
        ((6200, 4375.0), 'THE FED NOTICED', 448.04, (190, -170)),
        ((6200, 5285.0), '$1,300 A FAN', 454.64, (40, 40)),
        ((7150, 5865.0), 'THE BRACELETS', 475.78, (190, -170)),
        ((7150, 4515.0), 'CONCERT FILM · $261M', 490.88, (40, 40)),
        ((7150, 3095.0), 'PERSON OF THE YEAR', 507.80, (190, -170)),
        ((7150, 915.0), 'FOURTEEN GRAMMYS', 532.73, (190, -170)),
        ((8400, 515.0), '1.04 BILLION', 555.08, (190, -170)),
        ((8100, 1825.0), '$2.08 BILLION', 565.27, (190, -170)),
        ((8100, 2823.0), 'THE FINAL NIGHT', 582.12, (190, -170)),
        ((8100, 4281.0), 'SHE BOUGHT THEM BACK', 603.95, (190, 250)),
        ((7900, 5079.0), 'BILLBOARD: ~$360M', 613.50, (190, -170)),
        ((9050, 5555.0), 'EVERYTHING BACK', 629.99, (190, -170)),
        ((9050, 4268.0), 'SIX YEARS', 648.08, (190, 250)),
        ((9050, 2698.0), 'THE HOMECOMING', 662.32, (190, -170)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = [((500, 475.0), (500, 1169.0), 2.96, 1.0, 'spoke'), ((500, 475.0), (500, 2054.0), 23.0, 1.0, 'spoke'), ((500, 475.0), (500, 3833.5), 40.38, 1.0, 'spoke'), ((500, 475.0), (500, 4449.5), 45.06, 1.0, 'spoke'), ((500, 475.0), (500, 5107.0), 55.85, 1.0, 'spoke'), ((500, 475.0), (1450, 5525.0), 59.66, 1.0, 'spoke'), ((500, 475.0), (1450, 4211.0), 76.63, 1.0, 'spoke'), ((500, 475.0), (1450, 3259.0), 86.7, 1.0, 'spoke'), ((500, 475.0), (1450, 2301.0), 92.66, 1.0, 'spoke'), ((500, 475.0), (1450, 1506.0), 109.22, 1.0, 'spoke'), ((500, 475.0), (2400, 475.0), 115.47, 1.0, 'spoke'), ((500, 475.0), (2400, 1795.0), 133.94, 1.0, 'spoke'), ((500, 475.0), (2400, 3115.0), 154.25, 1.0, 'spoke'), ((500, 475.0), (2400, 3815.0), 159.45, 1.0, 'spoke'), ((500, 475.0), (2400, 4515.0), 161.98, 1.0, 'spoke'), ((500, 475.0), (3350, 5525.0), 174.39, 1.0, 'spoke'), ((3350, 4825.0), (3350, 3236.5), 208.57, 1.0, 'spoke'), ((3350, 4825.0), (3350, 2268.0), 212.98, 1.0, 'spoke'), ((3350, 4825.0), (3350, 1109.5), 236.17, 1.0, 'spoke'), ((3350, 4825.0), (4300, 593.5), 265.26, 1.0, 'spoke'), ((4300, 1412.0), (4300, 2422.0), 284.98, 1.0, 'spoke'), ((4300, 1412.0), (4300, 3432.0), 300.88, 1.0, 'spoke'), ((4300, 1412.0), (4300, 4132.0), 304.67, 1.0, 'spoke'), ((4300, 4832.0), (5250, 5531.0), 337.64, 1.0, 'spoke'), ((4300, 4832.0), (5250, 4223.0), 354.62, 1.0, 'spoke'), ((4300, 4832.0), (5250, 2951.5), 369.09, 1.0, 'spoke'), ((4300, 4832.0), (5250, 2336.0), 374.51, 1.0, 'spoke'), ((4300, 4832.0), (5250, 1474.0), 390.14, 1.0, 'spoke'), ((4300, 4832.0), (5250, 570.0), 395.21, 1.0, 'spoke'), ((4300, 4832.0), (6200, 475.0), 404.69, 1.0, 'spoke'), ((4300, 4832.0), (6200, 1479.0), 420.67, 1.0, 'spoke'), ((4300, 4832.0), (6200, 2167.0), 421.9, 1.0, 'spoke'), ((4300, 4832.0), (6200, 3129.0), 427.9, 1.0, 'spoke'), ((4300, 4832.0), (6200, 4091.0), 448.04, 1.0, 'spoke'), ((4300, 4832.0), (6200, 5095.0), 454.64, 1.0, 'spoke'), ((4300, 4832.0), (7150, 5525.0), 475.78, 1.0, 'spoke'), ((4300, 4832.0), (7150, 4825.0), 478.93, 1.0, 'spoke'), ((4300, 4832.0), (7150, 4125.0), 490.88, 1.0, 'spoke'), ((4300, 4832.0), (7150, 2805.0), 507.8, 1.0, 'spoke'), ((4300, 4832.0), (7150, 1175.0), 532.73, 1.0, 'spoke'), ((4300, 4832.0), (8100, 475.0), 555.08, 1.0, 'spoke'), ((4300, 4832.0), (8100, 1485.0), 565.27, 1.0, 'spoke'), ((4300, 4832.0), (8100, 2489.0), 582.12, 1.0, 'spoke'), ((8100, 4027.0), (8100, 4945.0), 613.5, 1.0, 'spoke'), ((8100, 4027.0), (9050, 5256.5), 629.99, 1.0, 'spoke'), ((8100, 4027.0), (9050, 3978.0), 648.08, 1.0, 'spoke'), ((8100, 4027.0), (9050, 2658.0), 662.32, 1.0, 'spoke'), ((8100, 4027.0), (9050, 1689.5), 679.22, 1.0, 'spoke'), ((500, 475.0), (3350, 4825.0), 187.26, 1.0, 'rail'), ((3350, 4825.0), (4300, 1412.0), 269.14, 1.0, 'rail'), ((4300, 1412.0), (4300, 4832.0), 317.26, 1.0, 'rail'), ((4300, 4832.0), (8100, 4027.0), 603.95, 1.0, 'rail')]  # red ropes (gate i)
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [((500, 475.0), 152, 217, 1.68, 0.8), ((500, 2054.0), 283, 137, 23.0, 0.8), ((2400, 475.0), 133, 217, 115.47, 0.8), ((2400, 3115.0), 138, 217, 154.25, 0.8), ((2400, 3815.0), 149, 217, 159.45, 0.8), ((3350, 4825.0), 163, 217, 187.26, 0.8), ((4300, 3432.0), 150, 217, 300.88, 0.8), ((4300, 4832.0), 217, 217, 317.26, 0.8), ((7150, 4125.0), 197, 217, 490.88, 0.8), ((8100, 475.0), 163, 217, 555.08, 0.8), ((8100, 4027.0), 283, 159, 603.95, 0.8), ((9050, 3978.0), 180, 217, 648.08, 0.8)]          # red ovals (gate l)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = []   # no X in this film
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((7881.0, 921.9), (8204.8, 921.9), 564.62, 0.5), ((7881.0, 1931.9), (8172.4, 1931.9), 574.28, 0.5), ((5031.0, 1021.6), (5198.3, 1021.6), 394.22, 0.5), ((6931.0, 616.6), (7154.0, 616.6), 547.88, 0.5)]  # 5 underlines (gate l)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE SONGWRITER", "PENNSYLVANIA · 1989"),
                 (177.89, 180.89, "THE SALE", "NASHVILLE · JUNE 2019"),
                 (249.58, 252.58, "TAYLOR'S VERSION", "THE RE-RECORDINGS · 2021–2023"),
                 (316.52, 319.52, "THE ERAS TOUR", "THE TOUR · 2023–2024"),
                 (595.66, 598.66, "THE HOMECOMING", "THE BUYBACK · MAY 2025")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
YEAR_CARDS = [('2024', 0.58, 1.1), ('1989', 38.84, 3.2), ('2005', 94.0, 3.2), ('2006', 110.59, 3.2), ('2008', 128.13, 3.2), ('1989', 153.87, 3.2), ('2018', 161.66, 3.2), ('2019', 175.38, 3.16), ('2019', 178.69, 3.2), ('2019', 252.51, 3.2), ('2021', 267.93, 3.2), ('2023', 299.81, 3.2), ('1989', 304.3, 3.2), ('1989', 308.7, 3.2), ('2022', 332.34, 3.2), ('2023', 368.11, 3.2), ('2024', 377.84, 3.2), ('2023', 389.0, 3.2), ('2023', 492.78, 3.2), ('2023', 506.93, 3.2), ('1989', 536.87, 3.2), ('2024', 580.8, 3.2), ('2025', 600.05, 3.2)]
TITLE_T = 687.81

def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 687.81.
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
        # TITLE DIM (Taylor fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Taylor fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "TAYLOR SWIFT:", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "THE 2 BILLION DOLLAR TOUR", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "THAT STARTED WITH", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "HER MUSIC BEING STOLEN", font(SERIF, 96), RED+(al,))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-692.21)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def build():
    # ---- CH 1 THE SONGWRITER: board (photos + papers only, 10800x6000) ----
    add(make_card(IMG["taylor_vma2023"], 457), 500, 475.0, -2, 1.68)
    add(make_card(IMG["eras_bcplace_landscape"], 850), 500, 1169.0, -2, 2.96)
    add(make_paper([('MORE THAN TWO BILLION', 27), ('DOLLARS IN TICKETS', 27)], 510, 260), 500, 1668.0, 2, 7.93)
    # ---- CH 3 ----
    add(make_card(IMG["eras_lover_wide"], 850), 500, 2054.0, 2, 23.00)
    add(make_paper([('SIX ALBUMS', 31), ('LOST', 31)], 510, 260), 500, 2440.0, -2, 24.88)
    add(make_paper([('TEN MILLION PEOPLE', 27), ('IN STADIUMS', 27)], 510, 260), 500, 2750.0, 2, 29.77)
    add(make_paper([('BORN 13 DECEMBER', 27), ('NINETEEN EIGHTY-NINE', 24)], 510, 260), 500, 3060.0, -2, 37.74)
    add(make_paper([('WEST READING', 31), ('PENNSYLVANIA', 31)], 510, 260), 500, 3370.0, 2, 40.38)
    add(make_card(IMG["reading_skyline"], 850), 500, 3833.5, -2, 40.38)
    add(make_card(IMG["treefarm"], 850), 500, 4449.5, -2, 45.06)
    add(make_card(IMG["broadway_nashville"], 488), 500, 5107.0, 2, 55.85)
    add(make_card(IMG["fearless_newark"], 504), 1450, 5525.0, 2, 59.66)
    add(make_paper([('GUITAR AT TWELVE', 31), ('SONGS OF HER OWN', 27)], 510, 260), 1450, 5020.0, -2, 60.52)
    add(make_paper([('TURNED AWAY', 31), ('BY EVERY LABEL', 27)], 510, 260), 1450, 4710.0, 2, 66.31)
    add(make_card(IMG["nashville_downtown"], 850), 1450, 4211.0, -2, 76.63)
    add(make_paper([('THE BLUEBIRD CAFE', 31)], 510, 260), 1450, 3712.0, 2, 86.70)
    add(make_card(IMG["bluebird_nashville"], 850), 1450, 3259.0, -2, 86.70)
    add(make_paper([('BIG MACHINE RECORDS', 27), ('FIRST ARTIST', 31)], 510, 260), 1450, 2806.0, -2, 92.66)
    add(make_card(IMG["eras_fearless2"], 396), 1450, 2301.0, 2, 92.66)
    # ---- CH 1 ----
    add(make_paper([('THE CONTRACT', 31), ('THE LABEL OWNS THE MASTERS', 24)], 510, 260), 1450, 1796.0, 2, 99.44)
    add(make_card(IMG["eras_fearless_pano"], 850), 1450, 1506.0, -2, 109.22)
    add(make_paper([('DEBUT ALBUM', 31), ('OCTOBER 2006', 31)], 510, 260), 1450, 1216.0, -2, 109.99)
    add(make_paper([('TIM MCGRAW', 31), ('SHE WROTE EVERY SONG', 24)], 510, 260), 1450, 906.0, 2, 115.47)
    add(make_card(IMG["mcgraw"], 399), 2400, 475.0, -2, 115.47)
    add(make_paper([('FEARLESS', 34), ('NOVEMBER 2008', 31)], 510, 260), 2400, 980.0, -2, 126.49)
    add(make_paper([('GRAMMY', 34), ('ALBUM OF THE YEAR', 27)], 510, 260), 2400, 1290.0, 2, 133.94)
    add(make_card(IMG["grammy_award"], 471), 2400, 1795.0, 2, 133.94)
    # ---- CH 4 ----
    add(make_paper([('YOUNGEST ARTIST EVER', 31), ('AT TWENTY', 27)], 510, 260), 2400, 2300.0, -2, 137.08)
    add(make_paper([('1989', 34), ('FULL POP', 31)], 510, 260), 2400, 2610.0, 2, 154.25)
    add(make_card(IMG["taylor_1989_set"], 414), 2400, 3115.0, -2, 154.25)
    add(make_card(IMG["taylor_reputation_set"], 446), 2400, 3815.0, -2, 159.45)
    add(make_card(IMG["rep_delicate"], 488), 2400, 4515.0, 2, 161.98)
    add(make_paper([('REPUBLIC RECORDS', 27), ('SHE OWNS THE MASTERS', 24)], 510, 260), 2400, 5020.0, -2, 166.15)
    add(make_paper([('LOVER', 34), ('2019 · HERS', 31)], 510, 260), 2400, 5330.0, 2, 174.39)
    add(make_card(IMG["taylor_lover_sofi"], 449), 3350, 5525.0, 2, 174.39)
    add(make_card(IMG["braun"], 488), 3350, 4825.0, -2, 187.26)
    add(make_paper([('SOLD', 34), ('MORE THAN 300 MILLION', 24)], 510, 260), 3350, 4320.0, 2, 189.49)
    add(make_paper([('EARN ONE BACK', 31), ('FOR EVERY NEW ONE', 27)], 510, 260), 3350, 4010.0, -2, 204.74)
    add(make_paper([('WORST CASE SCENARIO', 27)], 510, 260), 3350, 3700.0, 2, 208.57)
    add(make_card(IMG["eras_arlington_vigilante"], 850), 3350, 3236.5, 2, 208.57)
    add(make_paper([('STOLEN', 34), ('HER WORD', 31)], 510, 260), 3350, 2773.0, -2, 212.98)
    add(make_card(IMG["taylor_red_set"], 432), 3350, 2268.0, -2, 212.98)
    # ---- CH 2 ----
    add(make_paper([('THE SALE WAS LEGAL', 27)], 510, 260), 3350, 1763.0, 2, 216.60)
    add(make_paper([('SHAMROCK CAPITAL', 27), ('THE SECOND SALE', 27)], 510, 260), 3350, 1453.0, -2, 236.17)
    add(make_card(IMG["eras_1989_wide"], 850), 3350, 1109.5, 2, 236.17)
    add(make_paper([('SIGN AN AGREEMENT', 27), ('NEVER SAY A WORD', 27)], 510, 260), 3350, 766.0, 2, 245.17)
    add(make_paper([('RECORD IT ALL AGAIN', 27)], 510, 260), 3350, 456.0, -2, 254.15)
    add(make_paper([("TAYLOR'S VERSION", 27)], 510, 260), 4300, 280.0, 2, 265.26)
    add(make_card(IMG["eras_midnights"], 850), 4300, 593.5, -2, 265.26)
    add(make_paper([('FEARLESS', 31), ("TAYLOR'S VERSION", 24)], 510, 260), 4300, 907.0, -2, 269.14)
    add(make_card(IMG["fearless_prudential"], 466), 4300, 1412.0, 2, 269.14)
    add(make_paper([('FIRST RE-RECORDED', 27), ('ALBUM TO TOP THE CHART', 24)], 510, 260), 4300, 1917.0, 2, 273.89)
    # ---- CH 5 ----
    add(make_card(IMG["eras_red_inglewood"], 455), 4300, 2422.0, -2, 284.98)
    add(make_paper([('ALL TOO WELL', 31), ('TEN MINUTES · NUMBER ONE', 24)], 510, 260), 4300, 2927.0, 2, 288.58)
    add(make_card(IMG["taylor_speaknow_set"], 450), 4300, 3432.0, 2, 300.88)
    add(make_card(IMG["songbook_1989b"], 350), 4300, 4132.0, 2, 304.67)
    add(make_card(IMG["eras_rio"], 650), 4300, 4832.0, -2, 317.26)
    add(make_paper([('THE ERAS TOUR', 31), ('EVERY ALBUM · ONE SHOW', 24)], 510, 260), 4300, 5337.0, 2, 329.51)
    add(make_paper([('3.5 MILLION', 31), ('REGISTERED', 31)], 510, 260), 4300, 5647.0, -2, 337.06)
    add(make_card(IMG["rep_stage_msp"], 850), 5250, 5531.0, 2, 337.64)
    add(make_paper([('2.4 MILLION SOLD', 27), ('IN A SINGLE DAY', 27)], 510, 260), 5250, 5032.0, 2, 346.72)
    add(make_paper([('PUBLIC SALE', 31), ('CANCELLED', 31)], 510, 260), 5250, 4722.0, -2, 351.75)
    add(make_card(IMG["taylor_singapore"], 850), 5250, 4223.0, -2, 354.62)
    add(make_paper([('TICKETMASTER', 31), ('BLAMED BOTS AND DEMAND', 24)], 510, 260), 5250, 3724.0, 2, 359.55)
    add(make_paper([('SENATE HEARING', 31), ('JANUARY 2023', 27)], 510, 260), 5250, 3414.0, -2, 369.09)
    add(make_card(IMG["senate_hearing"], 850), 5250, 2951.5, 2, 369.09)
    add(make_card(IMG["doj_building"], 850), 5250, 2336.0, 2, 374.51)
    # ---- CH 2 ----
    add(make_paper([('ANTITRUST LAWSUIT', 27), ('MAY 2024 · LIVE NATION', 24)], 510, 260), 5250, 1873.0, 2, 379.77)
    add(make_card(IMG["glendale_stadium"], 850), 5250, 1474.0, -2, 390.14)
    add(make_paper([('149 SHOWS', 31), ('51 STADIUMS · 5 CONTINENTS', 24)], 510, 260), 5250, 1075.0, 2, 394.22)
    add(make_card(IMG["taylor_santaclara"], 583), 5250, 570.0, -2, 395.21)
    add(make_card(IMG["taylor_folklore_set"], 437), 6200, 475.0, 2, 404.69)
    add(make_paper([('THREE AND A HALF HOURS', 24), ('TWO SURPRISE SONGS', 24)], 510, 260), 6200, 980.0, 2, 414.42)
    add(make_card(IMG["taylor_london"], 850), 6200, 1479.0, -2, 420.67)
    # ---- CH 5 ----
    add(make_card(IMG["wembley"], 850), 6200, 2167.0, -2, 421.90)
    add(make_paper([('MELBOURNE', 31), ('96,006 · BIGGEST CROWD', 24)], 510, 260), 6200, 2666.0, -2, 427.90)
    add(make_card(IMG["mcg"], 850), 6200, 3129.0, -2, 427.90)
    add(make_paper([('STRONGEST MONTH', 27), ('FOR HOTEL REVENUE', 24)], 510, 260), 6200, 3592.0, 2, 446.13)
    add(make_card(IMG["philadelphia"], 850), 6200, 4091.0, 2, 448.04)
    add(make_paper([('SWIFTONOMICS', 31), ('THE NICKNAME', 27)], 510, 260), 6200, 4590.0, -2, 454.64)
    add(make_card(IMG["eras_red2"], 421), 6200, 5095.0, -2, 454.64)
    add(make_paper([('ABOUT 1,300 DOLLARS', 27), ('EACH · AN ESTIMATE', 24)], 510, 260), 6200, 5600.0, 2, 458.69)
    add(make_card(IMG["bracelets"], 669), 7150, 5525.0, 2, 475.78)
    add(make_card(IMG["bracelets_fans"], 488), 7150, 4825.0, 2, 478.93)
    add(make_card(IMG["eras_ttpd"], 590), 7150, 4125.0, -2, 490.88)
    add(make_paper([('261 MILLION DOLLARS', 27), ('HIGHEST-GROSSING', 24), ('CONCERT FILM EVER', 24)], 510, 260), 7150, 3620.0, 2, 497.81)
    add(make_paper([('TIME', 34), ('PERSON OF THE YEAR', 27)], 510, 260), 7150, 3310.0, -2, 507.80)
    add(make_card(IMG["speaknow_paris"], 487), 7150, 2805.0, 2, 507.80)
    add(make_paper([('SPOTIFY', 31), ('MOST-PLAYED ARTIST', 24)], 510, 260), 7150, 2300.0, 2, 516.47)
    add(make_paper([('FORBES', 31), ('1.1 BILLION DOLLARS', 27)], 510, 260), 7150, 1990.0, -2, 524.51)
    # ---- CH 2 ----
    add(make_paper([('14 GRAMMYS', 31), ('4 ALBUMS OF THE YEAR', 24)], 510, 260), 7150, 1680.0, 2, 532.73)
    add(make_card(IMG["grammy_trophies2"], 433), 7150, 1175.0, -2, 532.73)
    add(make_paper([('1.04 BILLION', 31), ('IN THE FIRST YEAR', 24)], 510, 260), 7150, 670.0, -2, 547.88)
    add(make_paper([('ELTON JOHN', 31), ('939 MILLION · 328 SHOWS', 24)], 510, 260), 7150, 360.0, 2, 555.08)
    add(make_card(IMG["elton_john"], 488), 8100, 475.0, 2, 555.08)
    add(make_paper([('2.08 BILLION DOLLARS', 27), ('TICKET SALES ONLY', 24)], 510, 260), 8100, 980.0, -2, 564.62)
    add(make_card(IMG["tour1989_ford004"], 464), 8100, 1485.0, -2, 565.27)
    # ---- CH 5 ----
    add(make_paper([('10,168,008 TICKETS', 27), ('POLLSTAR: 2.2 BILLION', 24)], 510, 260), 8100, 1990.0, 2, 574.28)
    add(make_card(IMG["taylor_bcplace"], 850), 8100, 2489.0, 2, 582.12)
    add(make_paper([('HIGHEST-GROSSING', 27), ('TOUR IN HISTORY', 27)], 510, 260), 8100, 2988.0, 2, 585.07)
    add(make_paper([('30 MAY 2025', 31), ('THE LETTER', 27)], 510, 260), 8100, 3298.0, -2, 599.13)
    add(make_paper([('SHE BOUGHT THEM BACK', 27), ('ALL SIX ALBUMS', 27)], 510, 260), 8100, 3608.0, 2, 603.95)
    add(make_card(IMG["cmhof"], 850), 8100, 4027.0, -2, 603.95)
    add(make_paper([('PRICE UNDISCLOSED', 27)], 510, 260), 8100, 4446.0, -2, 613.50)
    add(make_card(IMG["paris_arena"], 850), 8100, 4945.0, 2, 613.50)
    add(make_paper([('BILLBOARD: ABOUT', 27), ('360 MILLION · REPORTED', 24)], 510, 260), 8100, 5444.0, 2, 616.41)
    add(make_paper([('EVERYTHING', 34), ('VIDEOS · FILMS · ART', 24)], 510, 260), 9050, 5720.0, -2, 629.99)
    add(make_card(IMG["rogers_centre"], 850), 9050, 5256.5, -2, 629.99)
    add(make_paper([('SHE THANKED SHAMROCK', 27), ('BY NAME', 27)], 510, 260), 9050, 4793.0, 2, 640.81)
    add(make_paper([('A FIFTEEN YEAR OLD', 27), ('SIGNED THE CONTRACT', 24)], 510, 260), 9050, 4483.0, -2, 648.08)
    add(make_card(IMG["fearless_young"], 540), 9050, 3978.0, 2, 648.08)
    add(make_paper([('SIX YEARS', 31), ('TAKING IT BACK', 27)], 510, 260), 9050, 3473.0, 2, 653.94)
    add(make_paper([('SHE OWNS IT ALL NOW', 27)], 510, 260), 9050, 3163.0, -2, 662.32)
    add(make_card(IMG["eras_red3"], 455), 9050, 2658.0, -2, 662.32)
    add(make_paper([('BEGAN WITH A THEFT', 27), ('ENDED WITH A HOMECOMING', 24)], 510, 260), 9050, 2153.0, 2, 675.88)
    # ---- CH 2 ----
    add(make_card(IMG["taylor_arlington"], 850), 9050, 1689.5, 2, 679.22)
    add(make_paper([('TAYLOR SWIFT:', 31), ('THE 2 BILLION DOLLAR TOUR', 24), ('THAT STARTED WITH', 24), ('HER MUSIC BEING STOLEN', 24)], 510, 260), 9050, 1226.0, -2, 689.25)
    add(make_paper([('SHE GOT THEM BACK', 27)], 510, 260), 9050, 916.0, 2, 692.48)
    # no KILLED stamps in this film (no one was killed — the story is a
    # contract fight and a comeback, not a murder).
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
        # (Taylor) NO RGB split on stamp slams (positional shake only).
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
