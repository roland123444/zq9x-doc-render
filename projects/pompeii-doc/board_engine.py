"""Pompeii — board engine (adapted from the Ripper's board_engine.py).

"Pompeii: What REALLY Happened to Pompeii?" — one continuous camera over
one 5000x4100 board world, five chapter regions, pinned photo/paper cards,
typewriter tags, red strings/circles/routes, three KILLED stamps (all on
place pictures), warning/disclaimer/chapter/title screen cards, grain +
vignette. BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

ADAPTATION NOTES (Ripper's rendering machinery kept as-is except where
forced; every change is listed here so the coordinator can audit it):
 1. Paths: IMG paths resolve from this file's own directory (assets/);
    fonts resolve from the SUNOFF_FONTS env var, else ../../fonts, else the
    local doc-engine cache (same as the Ripper).
 2. Film constants: DUR 672.67 (20,180 frames; voice 662.65 + 10.0 cards
    prepend: WARNING 0.0-5.0, DISCLAIMER 5.0-10.0). ALL engine times are
    FILM times = voice time + 10.0. REVEAL_T 652.74 (reveal at L40 start,
    voice 642.74 + 10.0).
 3. BLACK AND WHITE — BY CONSTRUCTION (user rule, Ripper lesson: no
    per-image label is trusted). make_card() converts EVERY image to pure
    grayscale unconditionally (.convert("L").convert("RGB")); the sepia
    branch is GONE — there is no flag, parameter or code path that can
    produce a colour photo. build_bg() converts BOTH maps (Bay of Naples
    1794, Latapie plan 1776) with .convert("L") unconditionally. Red
    marks/pins/strings/stamps and the cream paper stay — red is annotation,
    not a photo.
 4. build_bg(): the Bay of Naples map is 1920x1262 (aspect 1.521), pasted at
    natural aspect, 1500x986 at (500,350) — no distortion. The Latapie plan
    is 1920x2572 (aspect 0.747), pasted at natural aspect, 1100x1473 at
    (275,2150). Both grayscale (see 3). Region panels: ch2 Paper Press
    cream grid, ch4 charcoal scrapbook, ch5 black coda; ch3 is the plan
    panel itself. Pins are estimates off the maps — verify at stills.
    Both maps are 18th-century — they are board backgrounds only, NEVER
    dated on screen.
 5. screen_overlays(): WARNING card 0.0-5.0 (casts of the dead, brief
    evidence use) BEFORE the DISCLAIMER card 5.0-10.0 (79 AD text, date
    dispute noted). CHAPTER cards: THE CITY / THE ERUPTION / DAY TWO /
    THE DATE / LOST AND FOUND. NO separate thesis overlay (THESIS_T0 ==
    THESIS_T1 == 0.0 — the guard never fires): the L39 card IS the thesis
    ("MOST OF POMPEII RAN." / "THE ONES WHO STAYED" / "ARE THE ONES WE
    SEE."). TITLE ("POMPEII: / WHAT REALLY HAPPENED" — the approved
    title; "79 AD · ONE MOUNTAIN · ONE DAY"), fade to black over the last
    0.6 s.
 6. draw_overlays(): ROUTES is the fleet route Misenum -> Stabiae (red
    dashed, on the bay map, drawn 173.51 while the camera is on the L11
    papers). XMARKS: exactly 2 ("24 AUGUST" on the L28 paper — the date
    is disputed; "'MOTHER'" on the L35 paper — the invented family story
    is wrong) — word-level X, measured off Courier Prime Bold metrics with
    PIL (calibrated against the Ripper's marks in gen_pompeii_engines.py).
    UNDERLINES: 3 ("33 KILOMETRES", "1,150 BODIES FOUND", "172 SURVIVORS"),
    same measurement method. SHADOWS is empty; ramp() is defined.
 7. Vintage inserts replace board frames [4342,4767) ("ERUPTION", L09,
    John Martin painting) and [9951,10360) ("SURGES", L21, Bryullov
    painting) at splice; the board renders THROUGH those ranges (camera
    keys glide underneath). Do not leave gaps.
 8. Position reuse: cards MAY share a board position with an earlier card
    when the earlier beat is long past (the later card covers the earlier
    one; the earlier card's check frame predates the later card). The
    audit checks each card at ITS OWN check frame, not against the final
    board state.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any press photo (copyrighted), any fabricated portrait
of Pliny (no life portrait exists — the manuscript page + Kauffmann print
stand in). The paintings (John Martin, Bryullov) live ONLY in the vintage
inserts, never on the board, never presented as photographs. No child, no
blood close-up, no bodies, no gore, no sexual detail. The casts are plaster
casts of real dead people: brief evidence use only, never lingering, never
a spectacle. The date is disputed — the film says so on screen (L28/L29)
and in the disclaimer; the traditional 24 August date is never asserted
as settled.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    aerial="aerial.jpg",
    amphitheatre="amphitheatre.jpg",
    bay_map="bay_map.png",
    bread="bread.jpg",
    bryullov="bryullov.jpg",
    fiorelli="fiorelli.jpg",
    forum="forum.jpg",
    fugitives="fugitives.jpg",
    herculaneum="herculaneum.jpg",
    house_faun="house_faun.jpg",
    john_martin="john_martin.jpg",
    misenum="misenum.jpg",
    oplontis="oplontis.jpg",
    pliny_manuscript="pliny_manuscript.jpg",
    pliny_reproved="pliny_reproved.jpg",
    pompeii_plan="pompeii_plan.png",
    quake_relief="quake_relief.jpg",
    riot_fresco="riot_fresco.jpg",
    sommer_cast="sommer_cast.jpg",
    stabiae="stabiae.jpg",
    street="street.jpg",
    temple_isis="temple_isis.jpg",
    thermopolium="thermopolium.jpg",
    vesuvius="vesuvius.jpg",
    vesuvius_1913="vesuvius_1913.jpg",
    vesuvius_1944="vesuvius_1944.jpg",
    vettii="vettii.jpg",
    villa_mysteries="villa_mysteries.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "bay_map.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "pompeii_plan.png")

W, H, FPS = 1920, 1080, 30
DUR = 672.67  # 20,180 frames; voice 662.65 + 10.0 warning+disclaimer prepend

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
WW, WH = 5000, 4100
R = 2.0  # card pixels per world unit
REVEAL_T = 652.74  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# Bay of Naples map (1794, 1920x1262): natural aspect 1500x986 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 986
# Latapie Plan of Pompeii (1776, 1920x2572): natural aspect 1100x1473 at (275,2150). Both grayscale
    # (see 3). Region panels: ch2 Paper Press cream grid, ch4 charcoal
    # scrapbook, ch5 black coda; ch3 is the plan panel itself.
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 1473
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# Pins measured off the maps (estimates — verify at stills).
# Bay of Naples map (1794): Vesuvius, Pompeii, Herculaneum, Naples,
# Stabiae, Misenum. Latapie plan (1776): forum, amphitheatre,
# Temple of Isis, House of the Faun, Garden of the Fugitives.
VESUVIUS = _us_xy(0.72, 0.22)    # the cone
POMPEII_PIN = _us_xy(0.70, 0.38)  # Pompeii
HERCULANEUM_PIN = _us_xy(0.60, 0.26)  # Herculaneum
NAPLES = _us_xy(0.50, 0.20)  # Naples
STABIAE_PIN = _us_xy(0.66, 0.58)  # Stabiae
MISENUM = _us_xy(0.33, 0.25)  # Misenum
FORUM_PIN = _dc_xy(0.49, 0.25)  # the forum
AMPHITHEATRE_PIN = _dc_xy(0.72, 0.85)  # the amphitheatre
TEMPLE_ISIS_PIN = _dc_xy(0.36, 0.68)  # Temple of Isis
FAUN_PIN = _dc_xy(0.55, 0.45)  # House of the Faun
FUGITIVES_PIN = _dc_xy(0.68, 0.75)  # Garden of the Fugitives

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
    # Bay of Naples map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # Latapie plan, grayscale, feathered edges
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
     (0.00, 1400, 1050, 1.00, 0),
     (5.00, 2350, 600, 1.50, -2),
     (10.00, 2350, 600, 1.50, -2),
     (10.08, 2350, 600, 1.50, -2),
     (11.13, 325, 1650, 1.50, 2),
     (15.13, 335, 1640, 1.55, 2),
     (23.15, 2350, 1650, 1.50, -3),
     (25.64, 2350, 1150, 1.50, 3),
     (27.41, 1550, 725, 1.50, 2),
     (29.65, 325, 1150, 1.50, -2),
     (31.55, 325, 650, 1.50, 2),
     (32.13, 325, 1650, 1.50, -3),
     (36.13, 335, 1640, 1.55, -3),
     (40.55, 2350, 600, 1.50, 3),
     (44.55, 2360, 590, 1.55, 3),
     (48.23, 2350, 1150, 1.50, -2),
     (49.72, 2350, 1650, 1.50, 2),
     (53.72, 2360, 1640, 1.55, 2),
     (63.18, 325, 1150, 1.50, -3),
     (67.18, 335, 1140, 1.55, -3),
     (69.17, 2350, 1650, 1.50, 3),
     (69.68, 325, 650, 1.50, -2),
     (71.52, 2350, 1150, 1.50, 2),
     (74.67, 2350, 600, 1.50, -3),
     (76.74, 325, 1650, 1.50, 3),
     (79.07, 2350, 1650, 1.50, -2),
     (81.66, 2350, 1150, 1.50, 2),
     (85.60, 325, 650, 1.50, -3),
     (89.60, 335, 640, 1.55, -3),
     (93.89, 325, 1150, 1.50, 3),
     (97.89, 335, 1140, 1.55, 3),
     (101.87, 325, 650, 1.50, -2),
     (105.87, 335, 640, 1.55, -2),
     (110.31, 325, 1150, 1.50, 2),
     (114.19, 2350, 600, 1.50, -3),
     (114.70, 325, 1650, 1.50, 3),
     (118.70, 335, 1640, 1.55, 3),
     (120.30, 2350, 1150, 1.50, -2),
     (124.30, 2360, 1140, 1.55, -2),
     (131.17, 325, 650, 1.50, 2),
     (132.55, 2350, 1650, 1.50, -3),
     (135.50, 325, 1150, 1.50, 3),
     (139.50, 335, 1140, 1.55, 3),
     (159.44, 325, 1650, 1.50, -2),
     (161.02, 1580, 567, 1.50, 2),
     (162.61, 2350, 600, 1.50, 2),
     (165.09, 2350, 1150, 1.50, -3),
     (169.09, 2360, 1140, 1.55, -3),
     (172.98, 3800, 650, 1.50, -2),
     (173.51, 3050, 650, 1.50, 3),
     (174.58, 1242, 760, 1.50, 2),
     (175.90, 3800, 650, 1.50, -2),
     (179.90, 3810, 640, 1.55, -2),
     (188.43, 4500, 650, 1.50, 2),
     (188.92, 3050, 1250, 1.50, -3),
     (192.92, 3060, 1240, 1.55, -3),
     (196.77, 3800, 1250, 1.50, 3),
     (200.77, 3810, 1240, 1.55, 3),
     (203.97, 3050, 650, 1.50, -2),
     (207.97, 3060, 640, 1.55, -2),
     (209.64, 3800, 650, 1.50, 2),
     (213.64, 3810, 640, 1.55, 2),
     (220.17, 4500, 650, 1.50, -3),
     (224.17, 4510, 640, 1.55, -3),
     (227.01, 3050, 1250, 1.50, 3),
     (231.01, 3060, 1240, 1.55, 3),
     (233.28, 3800, 1250, 1.50, -2),
     (237.28, 3810, 1240, 1.55, -2),
     (241.72, 3050, 1720, 1.50, 2),
     (244.06, 3800, 1720, 1.50, -3),
     (248.06, 3810, 1710, 1.55, -3),
     (250.02, 4500, 1720, 1.50, 3),
     (254.02, 4510, 1710, 1.55, 3),
     (257.87, 3050, 650, 1.50, -2),
     (261.87, 3060, 640, 1.55, -2),
     (264.22, 3800, 650, 1.50, 2),
     (268.22, 3810, 640, 1.55, 2),
     (271.50, 4500, 650, 1.50, -3),
     (275.50, 4510, 640, 1.55, -3),
     (278.87, 3050, 1250, 1.50, 3),
     (282.87, 3060, 1240, 1.55, 3),
     (283.30, 3800, 1250, 1.50, -2),
     (287.30, 3810, 1240, 1.55, -2),
     (289.68, 450, 3300, 1.50, 2),
     (293.37, 950, 3300, 1.50, -3),
     (297.37, 960, 3290, 1.55, -3),
     (300.20, 1400, 3300, 1.50, 3),
     (304.20, 1410, 3290, 1.55, 3),
     (304.64, 450, 3750, 1.50, -2),
     (308.64, 460, 3740, 1.55, -2),
     (313.41, 950, 3750, 1.50, 2),
     (317.41, 960, 3740, 1.55, 2),
     (317.94, 950, 3300, 1.50, -2),
     (318.72, 1400, 3750, 1.50, -3),
     (322.72, 1410, 3740, 1.55, -3),
     (323.74, 450, 3300, 1.50, 3),
     (327.74, 460, 3290, 1.55, 3),
     (349.20, 950, 3300, 1.50, -2),
     (353.20, 960, 3290, 1.55, -2),
     (357.40, 1400, 3300, 1.50, 2),
     (360.84, 950, 3750, 1.50, -3),
     (364.84, 960, 3740, 1.55, -3),
     (367.09, 450, 3750, 1.50, 3),
     (369.09, 1400, 3750, 1.50, -2),
     (373.09, 1410, 3740, 1.55, -2),
     (377.34, 450, 3300, 1.50, 2),
     (380.20, 950, 3300, 1.50, -3),
     (384.20, 960, 3290, 1.55, -3),
     (385.89, 1400, 3300, 1.50, 3),
     (386.98, 450, 3750, 1.50, -2),
     (390.98, 460, 3740, 1.55, -2),
     (395.01, 2150, 2400, 1.50, 2),
     (398.68, 2900, 2400, 1.50, -3),
     (400.45, 2150, 2950, 1.50, 3),
     (404.45, 2160, 2940, 1.55, 3),
     (407.25, 2900, 2950, 1.50, -2),
     (411.25, 2910, 2940, 1.55, -2),
     (417.45, 2150, 3400, 1.50, 2),
     (421.45, 2160, 3390, 1.55, 2),
     (422.61, 2900, 3400, 1.50, -3),
     (426.61, 2910, 3390, 1.55, -3),
     (428.38, 2150, 3800, 1.50, 3),
     (432.02, 2900, 3800, 1.50, -2),
     (436.02, 2910, 3790, 1.55, -2),
     (439.72, 2150, 2400, 1.50, 2),
     (442.18, 2150, 2400, 1.50, -2),
     (443.72, 2160, 2390, 1.55, 2),
     (445.06, 2150, 2950, 1.50, -3),
     (447.47, 2900, 2400, 1.50, 3),
     (451.47, 2910, 2390, 1.55, 3),
     (453.05, 2900, 2950, 1.50, -2),
     (457.05, 2910, 2940, 1.55, -2),
     (459.82, 2150, 3400, 1.50, 2),
     (463.82, 2160, 3390, 1.55, 2),
     (466.71, 2900, 3400, 1.50, -3),
     (470.71, 2910, 3390, 1.55, -3),
     (471.90, 2150, 3800, 1.50, 3),
     (475.90, 2160, 3790, 1.55, 3),
     (481.02, 2900, 3800, 1.50, -2),
     (485.02, 2910, 3790, 1.55, -2),
     (488.38, 2150, 2400, 1.50, 2),
     (492.38, 2160, 2390, 1.55, 2),
     (494.70, 2900, 2400, 1.50, -3),
     (498.70, 2910, 2390, 1.55, -3),
     (498.74, 3750, 2400, 1.50, -2),
     (499.28, 3750, 2400, 1.50, 3),
     (503.28, 3760, 2390, 1.55, 3),
     (509.87, 4350, 2400, 1.50, -2),
     (510.84, 3750, 2950, 1.50, 2),
     (514.84, 3760, 2940, 1.55, 2),
     (517.16, 3750, 3400, 1.50, -3),
     (519.04, 4350, 2950, 1.50, 3),
     (520.60, 4350, 3800, 1.50, -2),
     (524.60, 4360, 3790, 1.55, -2),
     (526.87, 4350, 3400, 1.50, 2),
     (527.62, 3750, 3800, 1.50, -3),
     (531.62, 3760, 3790, 1.55, -3),
     (532.14, 4350, 2400, 1.50, 3),
     (534.55, 3750, 2400, 1.50, -2),
     (538.61, 3750, 2950, 1.50, 2),
     (542.61, 3760, 2940, 1.55, 2),
     (544.29, 4350, 2950, 1.50, -3),
     (548.29, 4360, 2940, 1.55, -3),
     (552.47, 3750, 3400, 1.50, 3),
     (556.47, 3760, 3390, 1.55, 3),
     (557.13, 3750, 3800, 1.50, -2),
     (561.13, 3760, 3790, 1.55, -2),
     (563.04, 4350, 3400, 1.50, 2),
     (567.04, 4350, 3800, 1.50, -3),
     (571.04, 4360, 3790, 1.55, -3),
     (576.96, 3750, 2400, 1.50, 3),
     (580.96, 3760, 2390, 1.55, 3),
     (581.86, 4350, 2400, 1.50, -2),
     (586.00, 3750, 2950, 1.50, 2),
     (587.12, 4350, 2950, 1.50, -3),
     (591.12, 4360, 2940, 1.55, -3),
     (603.55, 4350, 3400, 1.50, 3),
     (605.13, 3750, 3400, 1.50, -2),
     (609.13, 3760, 3390, 1.55, -2),
     (610.75, 3750, 3800, 1.50, 2),
     (614.58, 4350, 3800, 1.50, -3),
     (618.58, 4360, 3790, 1.55, -3),
     (620.30, 3750, 2400, 1.50, 3),
     (623.44, 4350, 2400, 1.50, -2),
     (627.18, 3750, 2950, 1.50, 2),
     (631.18, 3760, 2940, 1.55, 2),
     (641.17, 4350, 2950, 1.50, -3),
     (645.17, 4360, 2940, 1.55, -3),
     (652.74, 3750, 3400, 1.50, 3),
     (659.10, 2500, 2050, 0.26, 0),
     (667.67, 2500, 2050, 0.26, 0),
     (672.67, 2500, 2050, 0.26, 0),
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
        ((2000, 600), 'THE CITY', 10.08, (190, 250)),
        ((325, 1650), 'VESUVIUS', 11.13, (190, 250)),
        ((2350, 1650), 'POMPEII', 23.15, (-350, 250)),
        ((325, 1400), 'THE HOUSE OF THE FAUN', 29.65, (190, -170)),
        ((325, 1650), 'A BAR', 32.13, (190, 250)),
        ((2350, 1650), 'THE HOUSE OF THE VETTII', 49.72, (190, 250)),
        ((325, 900), 'THE AMPHITHEATRE', 69.68, (190, -170)),
        ((1150, 450), 'THE RIOT', 69.17, (-350, 250)),
        ((325, 1650), 'THE EARTHQUAKE', 76.74, (190, 250)),
        ((2350, 1650), 'TEMPLE OF ISIS', 79.07, (-350, 250)),
        ((2350, 1650), 'PLINY THE YOUNGER', 132.55, (190, 250)),
        ((325, 1650), 'THE PINE-TREE CLOUD', 159.44, (-350, 250)),
        ((2000, 600), '33 KM HIGH', 162.61, (190, 250)),
        ((2000, 1150), 'THE PUMICE', 165.09, (-350, 250)),
        ((2700, 650), 'THE ERUPTION', 173.51, (190, 250)),
        ((3700, 1450), 'MISENUM', 188.43, (-350, -170)),
        ((3050, 1720), 'STABIAE', 241.72, (-350, 250)),
        ((2700, 650), 'PLINY THE ELDER', 257.87, (190, 250)),
        ((100, 3050), 'THE NIGHT', 289.68, (190, 250)),
        ((100, 3050), 'THE SECOND PHASE', 323.74, (-350, 250)),
        ((600, 3050), 'THE SURGES', 349.20, (190, 250)),
        ((450, 3950), 'GARDEN OF THE FUGITIVES', 367.09, (190, -170)),
        ((450, 3500), 'HERCULANEUM', 377.34, (190, -170)),
        ((1400, 3500), 'OPLONTIS', 385.89, (190, 250)),
        ((2500, 2700), 'THE TOLL', 407.25, (190, 250)),
        ((1800, 2700), 'THE DATE', 445.06, (190, 250)),
        ((2900, 2650), 'THE LETTER', 447.47, (190, -170)),
        ((3400, 2150), 'THE DIGGERS', 499.28, (190, 250)),
        ((4350, 2700), 'THE TOWN', 519.04, (190, 250)),
        ((4350, 4000), 'BREAD IN THE OVENS', 526.87, (-350, -170)),
        ((4350, 4000), 'THE FRESCOES', 520.60, (190, -170)),
        ((3750, 2650), 'FIORELLI', 534.55, (190, -170)),
        ((3400, 3150), 'THE CASTS', 552.47, (-350, 250)),
        ((4000, 4000), 'THE DNA', 567.04, (190, -170)),
        ((3750, 3150), 'POMPEII TODAY', 605.13, (190, 250)),
        ((3750, 2650), 'VESUVIUS 1944', 620.30, (190, -170)),
        ((4000, 2700), 'THE THESIS', 641.17, (-350, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = []
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = [([(995, 597), (1490, 922)], 174.58)]  # the fleet route, Misenum -> Stabiae
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [(VESUVIUS, 45, 30, 161.02, .5),          # circle on the Vesuvius pin
        (POMPEII_PIN, 45, 30, 27.41, .5)]          # circle on the Pompeii pin
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((1983.1, 2833.0), 107.1, 22.3, 445.06, .9),   # "24 AUGUST" ("twenty fourth" 445.06)
          ((3639.5, 2256.0), 86.8, 19.8, 576.96, .9)]   # "'MOTHER'" ("mother" 576.96)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((2111.0, 507.5), (2391.6, 507.5), 162.61, .5),   # 33 KILOMETRES ("thirty three" 162.61)
              ((2636.0, 2857.5), (3024.5, 2857.5), 407.25, .5),   # 1,150 BODIES FOUND ("bodies" 407.25)
              ((1911.0, 3707.5), (2191.6, 3707.5), 428.38, .5)]   # 172 SURVIVORS ("seventy two" 428.38)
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
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u + math.sin(u*math.pi)*25*z)
        d.line([a, b], fill=RED+(230,), width=max(2, int(4*z)))
        for p in (a, b): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))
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
    fm = font(MONO, 30)
    for anchor, txt, t0, off in TAGS:
        if t < t0: continue
        life = 1 - ss((t-t0-7)/.5)
        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*22)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 3: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+22)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+44], fill=(14, 14, 14, LA))
        d.text((q[0], q[1]+2), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)

WARNING_T0, WARNING_T1 = 0.0, 5.0
WARNING_TEXT = ("This video tells the story of a real disaster in which real people died. It shows "
                "photographs of plaster casts of the dead, briefly, as evidence. Viewer discretion advised.")
DISCLAIMER_T0, DISCLAIMER_T1 = 5.0, 10.0
DISCLAIMER_TEXT = ("DISCLAIMER — This documentary presents the events of 79 AD and the "
                   "disputed claims around them unfiltered, as reported in the historical "
                   "record, including contested theories. Viewer discretion is advised.")
# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(10.0, 13.0, "THE CITY", "POMPEII · BEFORE THE MOUNTAIN WOKE"),
                 (172.98, 175.98, "THE ERUPTION", "DAY ONE · THE PUMICE FALLS"),
                 (317.94, 320.94, "DAY TWO", "THE SECOND PHASE"),
                 (442.18, 445.18, "THE DATE", "AUGUST — OR OCTOBER?"),
                 (498.74, 501.74, "LOST AND FOUND", "SEVENTEEN HUNDRED YEARS LATER")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 667.67

def screen_overlays(img, t):
    out = img.astype(np.float32)
    # warning: dim board + centred typewriter warning, 0.0-5.0 (FIRST card)
    if WARNING_T0 <= t < WARNING_T1:
        a = ss((t-WARNING_T0)/.5) * (1-ss((t-(WARNING_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 330, "WARNING", font(MONO, 54), (220, 220, 212, al))
        d.line([(760, 420), (1160, 420)], fill=(200, 200, 190, al), width=2)
        lines = textwrap.wrap(WARNING_TEXT, 62)
        f1 = font(MONO, 34)
        y = 470
        for ln in lines:
            text_center(d, y, ln, f1, (235, 235, 228, al)); y += 56
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # disclaimer: dim board + centred typewriter disclaimer, 5.0-10.0
    if DISCLAIMER_T0 <= t < DISCLAIMER_T1:
        a = ss((t-DISCLAIMER_T0)/.5) * (1-ss((t-(DISCLAIMER_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 330, "DISCLAIMER", font(MONO, 54), (220, 220, 212, al))
        d.line([(760, 420), (1160, 420)], fill=(200, 200, 190, al), width=2)
        lines = textwrap.wrap(DISCLAIMER_TEXT, 62)
        f1 = font(MONO, 34)
        y = 470
        for ln in lines:
            text_center(d, y, ln, f1, (235, 235, 228, al)); y += 56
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
    # Disabled for Pompeii (THESIS_T0 == THESIS_T1 == 0.0).
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "EVERYONE DIED."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "MOST OF POMPEII RAN."
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-672.07)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "POMPEII:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "WHAT REALLY HAPPENED", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "79 AD · ONE MOUNTAIN · ONE DAY", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- CH 1 THE CITY: Map Board (Bay of Naples map at 500,350 size 1500x986) ----
    add(make_paper([('A MOUNTAIN', 36), ('NO ONE ALIVE', 36), ('HAD EVER SEEN ERUPT', 32)], 600, 400), 2350, 600, -2, 10.08)
    add(make_card(IMG["vesuvius"], 420), 325, 1650, -2, 11.13)
    add(make_paper([('FIFTEEN THOUSAND PEOPLE', 36), ('INSIDE WALLS THREE KM AROUND', 32)], 600, 400), 2350, 1150, 2, 25.64)
    add(make_card(IMG["forum"], 420), 2350, 1650, -2, 23.15)
    add(make_paper([('BATHS AND BARS', 36), ('BAKERIES AND A FORUM', 32)], 600, 350), 325, 650, 2, 31.55)
    add(make_card(IMG["house_faun"], 420), 325, 1150, -2, 29.65)
    add(make_card(IMG["thermopolium"], 420), 325, 1650, 2, 32.13)
    add(make_paper([('SEVEN HUNDRED YEARS OLD', 36), ('OSCAN · SAMNITE · ROMAN', 32)], 600, 400), 2350, 600, -2, 40.55)
    add(make_paper([('SULLA BESIEGED IT', 36), ('80 BC · ROMAN COLONY', 32)], 600, 350), 2350, 1150, 2, 48.23)
    add(make_card(IMG["vettii"], 420), 2350, 1650, -2, 49.72)
    add(make_card(IMG["amphitheatre"], 420), 325, 650, -2, 69.68)
    add(make_card(IMG["riot_fresco"], 420), 2350, 1650, -2, 69.17)
    add(make_paper([('AD 59', 40), ('RIOT IN THE AMPHITHEATRE', 32)], 600, 350), 325, 1150, 2, 63.18)
    add(make_paper([('GAMES BANNED', 36), ('TEN YEARS', 36)], 550, 350), 2350, 1150, -2, 71.52)
    add(make_card(IMG["quake_relief"], 420), 325, 1650, -2, 76.74)
    add(make_paper([('5 FEBRUARY AD 62', 36), ('EARTHQUAKE', 36)], 550, 350), 2350, 600, 2, 74.67)
    add(make_card(IMG["temple_isis"], 340), 2350, 1650, -2, 79.07)
    add(make_paper([('SENECA RECORDED IT', 32), ('REBUILDING STILL UNFINISHED', 28)], 600, 400), 2350, 1150, -2, 81.66)
    add(make_paper([('LUCIUS CAECILIUS', 32), ('JUCUNDUS', 36), ('HAD THE QUAKE PAINTED', 28)], 600, 400), 325, 650, -2, 85.60)
    add(make_paper([('SEVENTEEN YEARS LATER', 32), ('BUILDERS STILL REPAIRING', 28)], 600, 400), 325, 1150, 2, 93.89)
    add(make_paper([('TREMORS FOR DAYS', 36), ('NOBODY PANICKED', 36)], 600, 350), 325, 650, -2, 101.87)
    add(make_paper([('THEY HAD NO IDEA', 36), ('IT WAS A VOLCANO', 36)], 600, 350), 325, 1150, 2, 110.31)
    add(make_card(IMG["vesuvius_1913"], 420), 325, 1650, -2, 114.70)
    add(make_paper([('VINES ON ITS SLOPES', 36), ('VILLAS ON THE MOUNTAIN', 32)], 600, 350), 2350, 600, 2, 114.19)
    add(make_paper([('NO ONE ALIVE', 36), ('HAD SEEN IT ERUPT', 36)], 600, 350), 2350, 1150, -2, 120.30)
    add(make_card(IMG["pliny_reproved"], 420), 2350, 1650, -2, 132.55)
    add(make_paper([('PLINY', 40), ('SEVENTEEN YEARS OLD', 32)], 550, 350), 325, 650, 2, 131.17)
    add(make_paper([('PLINY THE ELDER', 36), ('ADMIRAL OF THE FLEET', 32)], 600, 350), 325, 1150, -2, 135.50)
    add(make_card(IMG["vesuvius"], 420), 325, 1650, -2, 159.44)
    add(make_paper([('33 KILOMETRES', 36), ('INTO THE SKY', 36)], 550, 350), 2350, 600, 2, 162.61)
    add(make_paper([('THE PUMICE', 36), ('BEGAN TO FALL', 36)], 550, 350), 2350, 1150, -2, 165.09)
    # ---- CH 2 ----
    add(make_paper([('PLINY THE ELDER', 36), ('ORDERED THE FLEET TO SEA', 32)], 600, 400), 3050, 650, -2, 173.51)
    add(make_paper([('TO RESCUE', 36), ('AND TO SEE', 36)], 550, 350), 3800, 650, 2, 175.90)
    add(make_card(IMG["misenum"], 420), 4500, 650, -2, 188.43)
    add(make_paper([('ASH AND PUMICE', 36), ('ON THE SHIPS', 36)], 550, 350), 3050, 1250, 2, 188.92)
    add(make_paper([('STABIAE', 40), ("POMPONIANUS'S HOUSE", 32)], 600, 350), 3800, 1250, -2, 196.77)
    add(make_paper([('PUMICE ALL AFTERNOON', 36), ('INTO THE NIGHT', 36)], 600, 350), 3050, 650, -2, 203.97)
    add(make_paper([('ROOFS GAVE WAY', 36), ('UNDER ITS WEIGHT', 36)], 600, 350), 3800, 650, 2, 209.64)
    add(make_paper([('394 BODIES', 36), ('IN THE PUMICE', 36)], 550, 350), 4500, 650, -2, 220.17)
    add(make_paper([('MOST PEOPLE RAN', 36), ('THE PUMICE GAVE THEM HOURS', 32)], 600, 400), 3050, 1250, -2, 227.01)
    add(make_paper([('MOST OF POMPEII', 36), ('DID NOT DIE', 36)], 600, 350), 3800, 1250, 2, 233.28)
    add(make_card(IMG["stabiae"], 420), 3050, 1720, -2, 241.72)
    add(make_paper([('STABIAE THAT NIGHT', 36), ('DINNER AND A BATH', 36)], 600, 350), 3800, 1720, 2, 244.06)
    add(make_paper([('THE HOUSE SHOOK', 36), ('THE MOUNTAIN BLAZED', 36)], 600, 350), 4500, 1720, -2, 250.02)
    add(make_paper([('HE COLLAPSED', 36), ('ON THE BEACH', 36)], 550, 350), 3050, 650, -2, 257.87)
    add(make_paper([('WHOLE AND UNINJURED', 32), ('MORE ASLEEP THAN DEAD', 32)], 600, 400), 3800, 650, 2, 264.22)
    add(make_paper([('ASTHMA OR HEART', 36), ('STILL ARGUED', 36)], 550, 350), 4500, 650, -2, 271.50)
    add(make_paper([('MISENUM', 40), ('THE SHAKING GREW WORSE', 32)], 600, 350), 3050, 1250, -2, 278.87)
    add(make_paper([('READING LIVY', 36), ('WHILE THE EARTH SHOOK', 32)], 600, 350), 3800, 1250, 2, 283.30)
    # ---- CH 3 ----
    add(make_paper([('THE DARKNESS CAME', 36), ('ASH FELL SO THICK', 32)], 600, 350), 450, 3300, -2, 289.68)
    add(make_paper([('SHAKE IT OFF', 36), ('OR BE BURIED', 36)], 550, 350), 950, 3300, 2, 293.37)
    add(make_paper([('RUN ON ALONE', 36), ('HE REFUSED', 36)], 550, 350), 1400, 3300, -2, 300.20)
    add(make_paper([('THE SEA SUCKED BACK', 36), ('A BLACK CLOUD', 36)], 600, 350), 450, 3750, -2, 304.64)
    add(make_paper([('WALKED ON', 36), ('THROUGH THE DARK', 36)], 550, 350), 950, 3750, 2, 313.41)
    add(make_paper([('THE SUN DID NOT RISE', 36), ('THE SKY STAYED BLACK', 32)], 600, 350), 1400, 3750, -2, 318.72)
    add(make_paper([('THE COLUMN COLLAPSED', 36), ('THE SECOND PHASE', 36)], 600, 350), 450, 3300, 2, 323.74)
    add(make_paper([('250 — 300 DEGREES', 36), ('DIED IN SECONDS', 36)], 600, 350), 950, 3300, -2, 349.20)
    add(make_paper([('THERMAL SHOCK', 36), ('NOT SUFFOCATION', 36)], 600, 350), 1400, 3300, 2, 357.40)
    add(make_card(IMG["fugitives"], 340), 450, 3750, -2, 367.09)
    add(make_paper([('650 BODIES', 36), ('IN THE SURGE DEPOSITS', 32)], 600, 350), 950, 3750, 2, 360.84)
    add(make_paper([('THIRTEEN PEOPLE', 36), ('GARDEN OF THE FUGITIVES', 32)], 600, 350), 1400, 3750, -2, 367.09)
    add(make_card(IMG["herculaneum"], 420), 450, 3300, -2, 377.34)
    add(make_paper([('300 IN THE VAULTS', 36), ('HERCULANEUM', 36)], 600, 350), 950, 3300, 2, 380.20)
    add(make_card(IMG["oplontis"], 420), 1400, 3300, -2, 385.89)
    add(make_paper([('54 IN ONE STOREROOM', 36), ('OPLONTIS', 36)], 600, 350), 450, 3750, 2, 386.98)
    # ---- CH 4 ----
    add(make_paper([('4 — 6 METRES', 36), ('OF PUMICE AND ASH', 36)], 600, 350), 2150, 2400, -2, 395.01)
    add(make_paper([('20 METRES', 36), ('AT HERCULANEUM', 36)], 600, 350), 2900, 2400, 2, 398.68)
    add(make_paper([('GONE FROM THE MAP', 36), ('A GREY DESERT', 36)], 600, 350), 2150, 2950, -2, 400.45)
    add(make_paper([('1,150 BODIES FOUND', 36), ('ABOUT 2,000 DEAD', 36)], 600, 350), 2900, 2950, -2, 407.25)
    add(make_paper([('THE TRUE TOLL', 36), ('NOT KNOWN', 36)], 550, 350), 2150, 3400, 2, 417.45)
    add(make_paper([('UP TO 16,000', 36), ('ACROSS THE BAY', 36)], 600, 350), 2900, 3400, -2, 422.61)
    add(make_paper([('172 SURVIVORS', 36), ('TRACED BY NAME', 36)], 550, 350), 2150, 3800, -2, 428.38)
    add(make_paper([('ABOUT 3,000 PEOPLE', 36), ('GOT OUT IN TIME', 32)], 600, 350), 2900, 3800, 2, 432.02)
    add(make_paper([('SOME CAME BACK', 36), ('TO LIVE AMONG THE RUINS', 32)], 600, 350), 2150, 2400, -2, 439.72)
    add(make_card(IMG["pliny_manuscript"], 420), 2900, 2400, -2, 447.47)
    add(make_paper([('24 AUGUST', 36), ("FROM PLINY'S LETTER", 32)], 600, 350), 2150, 2950, 2, 445.06)
    add(make_paper([('17 OCTOBER', 36), ('CHARCOAL NOTE, 2018', 32)], 600, 350), 2900, 2950, -2, 453.05)
    add(make_paper([('AUTUMN FRUITS', 36), ('HEAVY CLOTHES', 36)], 600, 350), 2150, 3400, 2, 459.82)
    add(make_paper([('WE TELL IT AS', 36), ('THE TRADITION GIVES IT', 32)], 600, 350), 2900, 3400, -2, 466.71)
    add(make_paper([('THE MANUSCRIPTS', 36), ('ALMOST ALL SAY 24 AUGUST', 28)], 600, 400), 2150, 3800, 2, 471.90)
    add(make_paper([('WE DO NOT KNOW', 36), ('FOR CERTAIN', 36)], 550, 350), 2900, 3800, -2, 481.02)
    add(make_paper([('PLINIAN', 40), ('NAMED AFTER PLINY', 32)], 600, 350), 2150, 2400, -2, 488.38)
    add(make_paper([('THE ONLY EYEWITNESS', 36), ('ACCOUNT FROM THE ANCIENT WORLD', 28)], 600, 400), 2900, 2400, 2, 494.70)
    # ---- CH 5 ----
    add(make_paper([('1,700 YEARS BURIED', 36), ('1599 · FONTANA', 32)], 600, 350), 3750, 2400, -2, 499.28)
    add(make_paper([('1748', 40), ('DIGGING BEGAN', 36)], 550, 350), 4350, 2400, 2, 509.87)
    add(make_paper([('CHARLES OF BOURBON', 36), ("THE KING'S DIGGERS", 32)], 600, 350), 3750, 2950, -2, 510.84)
    add(make_card(IMG["street"], 420), 4350, 2950, -2, 519.04)
    add(make_paper([('NOT A PALACE', 36), ('A TOWN', 40)], 550, 350), 3750, 3400, 2, 517.16)
    add(make_card(IMG["bread"], 340), 4350, 3400, -2, 526.87)
    add(make_paper([('BREAD IN THE OVENS', 36), ("A CHILD'S DOODLE", 32)], 600, 350), 3750, 3800, 2, 527.62)
    add(make_card(IMG["villa_mysteries"], 420), 4350, 3800, -2, 520.60)
    add(make_card(IMG["fiorelli"], 340), 3750, 2400, -2, 534.55)
    add(make_paper([('1863', 40), ('FIORELLI', 36)], 550, 350), 4350, 2400, 2, 532.14)
    add(make_paper([('A HOLLOW IN THE ASH', 36), ('BONES AT THE BOTTOM', 32)], 600, 350), 3750, 2950, -2, 538.61)
    add(make_paper([('LIQUID PLASTER', 36), ('THE SHAPE OF A PERSON', 32)], 600, 350), 4350, 2950, 2, 544.29)
    add(make_paper([('104 CASTS', 36), ('SINCE THEN', 36)], 550, 350), 3750, 3400, -2, 552.47)
    add(make_paper([('A MOTHER AND HER CHILD', 32), ('A FAMILY THAT DIED TOGETHER', 28)], 600, 400), 4350, 3400, 2, 563.04)
    add(make_paper([('THE STORIES WE INVENTED', 32), ('BECAME FAMOUS', 36)], 600, 350), 3750, 3800, -2, 557.13)
    add(make_paper([('2024 · DNA', 36), ('ELENA PILLI', 36)], 550, 350), 4350, 3800, -2, 567.04)
    add(make_paper([("THE 'MOTHER' WAS A MAN", 32), ('NOT RELATED TO THE CHILD', 28)], 600, 400), 3750, 2400, 2, 576.96)
    add(make_paper([('THREE OF FOUR', 36), ('NOT A FAMILY', 36)], 550, 350), 4350, 2400, -2, 581.86)
    add(make_paper([('ALL FIVE WERE MEN', 36), ('EASTERN MEDITERRANEAN', 32)], 600, 350), 3750, 2950, -2, 586.00)
    add(make_paper([('DNA SHOWS SEX AND FAMILY', 32), ('NOT WHO THEY LOVED', 32)], 600, 350), 4350, 2950, 2, 587.12)
    add(make_card(IMG["aerial"], 420), 3750, 3400, -2, 605.13)
    add(make_paper([('TWO THIRDS DUG', 36), ('44 OF 66 HECTARES', 32)], 600, 350), 4350, 3400, 2, 603.55)
    add(make_paper([('2.5 MILLION VISITORS', 36), ('EVERY YEAR', 36)], 600, 350), 3750, 3800, -2, 610.75)
    add(make_paper([('APRIL 2024', 36), ('A BLUE SHRINE ROOM', 32)], 600, 350), 4350, 3800, 2, 614.58)
    add(make_card(IMG["vesuvius_1944"], 420), 3750, 2400, -2, 620.30)
    add(make_paper([('LAST ERUPTED 1944', 36), ('WATCHED AROUND THE CLOCK', 28)], 600, 400), 4350, 2400, 2, 623.44)
    add(make_paper([('HUNDREDS OF THOUSANDS', 36), ('IN THE RED ZONE', 32)], 600, 350), 3750, 2950, -2, 627.18)
    add(make_paper([('MOST OF POMPEII RAN.', 36), ('THE ONES WHO STAYED', 36), ('ARE THE ONES WE SEE.', 32)], 600, 400), 4350, 2950, -2, 641.17)
    add(make_paper([('THE MOUNTAIN IS STILL THERE', 32), ('THE CITY IS STILL BEING DUG', 28)], 600, 400), 3750, 3400, 2, 652.74)
    add(make_paper([('WILL THEY RUN', 36), ('IN TIME?', 40)], 550, 350), 4350, 3400, -2, 671.85)
    # three KILLED stamps, one per killing the narration reports,
    # each on the PLACE picture at the place-name word (user rule
    # 2026-11-28 ~01:17 PST). The stamp marks the place, never a body.
    # Stamps persist — EXCEPT where the board reuses their position:
    # a stamp fades out (0.5 s, ending at t1) when the card covering
    # its position arrives, so it never sits on the wrong card.
    return [
            (make_stamp("KILLED"), (2350, 1650), -12, 69.17, 79.07),
            (make_stamp("KILLED"), (450, 3750), -12, 367.09, 386.98),
            (make_stamp("KILLED"), (450, 3300), -12, 380.20, None),
           ]

SHAKE_TIMES = (69.17, 367.09, 380.20)  # stamp slams (shake 0.35 s, RGB split 0.2 s)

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
