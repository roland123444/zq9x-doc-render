"""Brink's-Mat — board engine (adapted from the Ripper's board_engine.py).

"Brink's-Mat: The £26 Million Gold Heist — Then Everyone Started Dying" —
one continuous camera over one 5000x4100 board world, five chapter regions,
pinned photo/paper cards, typewriter tags, red strings/circles/routes, eight
KILLED stamps (all on place pictures), warning/disclaimer/chapter/thesis/
title screen cards, grain + vignette. BGR frames, CRF 18 master. Renders on
GitHub only; never run locally.

ADAPTATION NOTES (Ripper's rendering machinery kept as-is except where
forced; every change is listed here so the coordinator can audit it):
 1. Paths: IMG paths resolve from this file's own directory (assets/);
    fonts resolve from the SUNOFF_FONTS env var, else ../../fonts, else the
    local doc-engine cache (same as the Ripper).
 2. Film constants: DUR 677.30 (20,319 frames; voice 667.30 + 10.0 cards
    prepend: WARNING 0.0-5.0, DISCLAIMER 5.0-10.0). ALL engine times are
    FILM times = voice time + 10.0. REVEAL_T 660.47 (network reveal at L40
    start, voice 650.47 + 10.0).
 3. BLACK AND WHITE — BY CONSTRUCTION (user rule, Ripper lesson: no
    per-image label is trusted). make_card() converts EVERY image to pure
    grayscale unconditionally (.convert("L").convert("RGB")); the sepia
    branch is GONE — there is no flag, parameter or code path that can
    produce a colour photo. build_bg() converts BOTH maps (Heathrow roads/
    terminals schematic, UK locator map) with .convert("L")
    unconditionally. Red marks/pins/strings/stamps and the cream paper
    stay — red is annotation, not a photo.
 4. build_bg(): the Heathrow map is 1170x860 (aspect 1.360), pasted at
    natural aspect, 1500x1103 at (500,350) — no distortion. The UK locator
    map is 885x1368 (aspect 0.647), pasted at natural aspect, 1100x1700 at
    (275,2150). Both grayscale (see 3). Region panels: ch2 Paper Press
    cream grid, ch4 charcoal scrapbook, ch5 black coda; ch3 is the UK map
    panel itself. Pins are estimates off the maps — verify at stills.
    The Heathrow map is a 2025 schematic — it is a board background only,
    NEVER dated on screen. The UK map is a locator — never dated on screen.
 5. screen_overlays(): NEW: a WARNING card 0.0-5.0 (dim board + centred
    typewriter warning; camera sits on the title area) BEFORE the
    DISCLAIMER card 5.0-10.0 (same mechanics, 1983 text). CHAPTER cards:
    THE ROBBERY / THE MELT / THE HUNT / THE CURSE / THE GOLD TODAY.
    THESIS reworded ("TWENTY MURDERS." struck in red, serif "FANTASY." +
    red full stop — Ramm dismissed the "20 murders" claim as fantasy).
    TITLE_GLITCH ("BRINK'S-MAT: / £26 MILLION GOLD HEIST" — the approved
    title; "1983 · SIX MEN · THE CURSE"), fade to black over the last
    0.6 s.
 6. draw_overlays(): ROUTES is the Bath -> Sheffield -> Bristol -> London
    melt route (red dashed, on the Ch3 UK map, drawn 231.84 while the
    camera is on the map). XMARKS: exactly 2 ("£3 MILLION" on the L04
    paper — the expectation was wrong; "RECOVERED" on the L26 paper —
    the Vienna bars were gold-coated tungsten counterfeits) — word-level
    X, measured off Courier Prime Bold metrics with PIL (calibrated
    against the Ripper's marks in gen_brinks_engines.py). UNDERLINES: 3
    ("6,800 BARS", "£26 MILLION", "13 MILLION"), same measurement method.
    SHADOWS is empty; ramp() is defined.
 7. Vintage inserts replace board frames [3208,3649) ("THE GOLD", L07)
    and [6215,6743) ("THE MELT", L13) at splice; the board renders
    THROUGH those ranges (camera keys glide underneath). Do not leave gaps.
 8. Position reuse: cards MAY share a board position with an earlier card
    when the earlier beat is long past (the later card covers the earlier
    one; the earlier card's check frame predates the later card). The
    audit checks each card at ITS OWN check frame, not against the final
    board state. L26 jumps back to ch3 slots (the ch4 grid is full of the
    eight death photos); L14 visits the UK map for the route.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any press photo (copyrighted), the CGI gold-bars pile.
No portrait of any person exists free-licence — people are covered by
location photos + name cards. Tags type at 22 chars/s, fade at t0+7, all
return at REVEAL_T. No child, no blood close-up, no bodies, no gore, no
sexual detail. The curse link is never presented as proven — L34 (Ramm)
is the counterweight, and the THESIS says so on screen.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    assay_office="assay_office.jpg",
    bank_england="bank_england.jpg",
    bath="bath.jpg",
    bermondsey="bermondsey.jpg",
    bermondsey2="bermondsey2.jpg",
    bristol="bristol.jpg",
    earls_court="earls_court.jpg",
    essex="essex.jpg",
    gold_bar="gold_bar.jpg",
    gold_ingots="gold_ingots.jpg",
    hatton_garden="hatton_garden.jpg",
    heathrow_aerial="heathrow_aerial.jpg",
    heathrow_map="heathrow_map.png",
    heathrow_terminal="heathrow_terminal.jpg",
    kent="kent.jpg",
    lloyds="lloyds.jpg",
    m25="m25.jpg",
    marbella="marbella.jpg",
    marylebone="marylebone.jpg",
    old_bailey="old_bailey.jpg",
    rottweiler="rottweiler.jpg",
    scotland_yard="scotland_yard.jpg",
    tenerife="tenerife.jpg",
    uk_map="uk_map.png",
    vienna="vienna.jpg",
    west_kingsdown="west_kingsdown.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "heathrow_map.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "uk_map.png")

W, H, FPS = 1920, 1080, 30
DUR = 677.30  # 20,319 frames; voice 667.30 + 10.0 warning+disclaimer prepend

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
REVEAL_T = 660.47  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# Heathrow roads/terminals map (1170x860): natural aspect 1500x1103 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1103
# UK locator map (885x1368): natural aspect 1100x1700 at (275,2150). Both grayscale
    # (see 3). Region panels: ch2 Paper Press cream grid, ch4 charcoal
    # scrapbook, ch5 black coda; ch3 is the UK map panel itself.
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 1700
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# Pins measured off the maps (estimates — verify at stills).
# Heathrow map: DEPOT = Unit 7, Heathrow Trading Estate.
# UK map: the melt-route towns + Kent (West Kingsdown).
DEPOT = _us_xy(0.30, 0.58)    # Unit 7 depot
LONDON = _dc_xy(0.83, 0.83)   # London
BATH = _dc_xy(0.60, 0.84)     # Bath
BRISTOL = _dc_xy(0.57, 0.84)  # Bristol
SHEFFIELD = _dc_xy(0.72, 0.62)  # Sheffield Assay Office
KENT = _dc_xy(0.86, 0.85)     # West Kingsdown, Kent
HEATHROW_UK = _dc_xy(0.80, 0.84)  # Heathrow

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
    # Heathrow map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # UK locator map, grayscale, feathered edges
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
     (10.48, 325, 1650, 1.50, 2),
     (14.48, 335, 1640, 1.55, 2),
     (28.74, 2350, 1150, 1.50, -3),
     (30.18, 2400, 1650, 1.50, 3),
     (34.51, 950, 989, 1.50, 2),
     (38.51, 960, 979, 1.55, 2),
     (45.41, 325, 650, 1.50, -2),
     (49.41, 335, 640, 1.55, -2),
     (54.31, 325, 1150, 1.50, 2),
     (58.13, 325, 1650, 1.50, -3),
     (62.13, 335, 1640, 1.55, -3),
     (67.32, 2350, 1150, 1.50, 3),
     (71.32, 2360, 1140, 1.55, 3),
     (71.53, 2350, 1650, 1.50, -2),
     (75.53, 2360, 1640, 1.55, -2),
     (76.83, 2350, 600, 1.50, 2),
     (80.83, 2360, 590, 1.55, 2),
     (87.24, 2350, 1150, 1.50, -3),
     (91.22, 2350, 1650, 1.50, 3),
     (95.22, 2360, 1640, 1.55, 3),
     (99.91, 325, 650, 1.50, -2),
     (103.91, 335, 640, 1.55, -2),
     (108.62, 2350, 600, 1.50, 2),
     (112.62, 2360, 590, 1.55, 2),
     (116.27, 2350, 1150, 1.50, -3),
     (118.27, 325, 1150, 1.50, 3),
     (122.27, 335, 1140, 1.55, 3),
     (123.49, 2350, 600, 1.50, -2),
     (125.49, 325, 1650, 1.50, 2),
     (126.66, 2350, 1150, 1.50, -3),
     (130.66, 2360, 1140, 1.55, -3),
     (132.74, 2350, 1650, 1.50, 3),
     (136.74, 2360, 1640, 1.55, 3),
     (137.14, 325, 650, 1.50, -2),
     (141.14, 335, 640, 1.55, -2),
     (145.98, 2350, 600, 1.50, 2),
     (149.98, 2360, 590, 1.55, 2),
     (154.73, 2400, 1650, 1.50, -3),
     (156.73, 2350, 1150, 1.50, 3),
     (160.73, 2360, 1140, 1.55, 3),
     (162.83, 2350, 1650, 1.50, -2),
     (166.86, 325, 650, 1.50, 2),
     (170.86, 335, 640, 1.55, 2),
     (171.72, 325, 1150, 1.50, -3),
     (175.72, 335, 1140, 1.55, -3),
     (177.60, 3800, 650, 1.50, -2),
     (179.32, 3800, 650, 1.50, 3),
     (183.32, 3810, 640, 1.55, 3),
     (183.78, 4500, 650, 1.50, -2),
     (187.78, 4510, 640, 1.55, -2),
     (192.84, 3050, 650, 1.50, 2),
     (196.84, 3060, 640, 1.55, 2),
     (200.46, 3800, 1250, 1.50, -3),
     (201.89, 4500, 1250, 1.50, 3),
     (205.89, 4510, 1240, 1.55, 3),
     (209.61, 3050, 1720, 1.50, -2),
     (213.00, 3800, 1720, 1.50, 2),
     (217.00, 3810, 1710, 1.55, 2),
     (218.77, 4500, 1720, 1.50, -3),
     (220.52, 3050, 1250, 1.50, 3),
     (222.52, 4500, 650, 1.50, -2),
     (225.42, 3800, 650, 1.50, 2),
     (229.42, 3810, 640, 1.55, 2),
     (231.84, 1000, 3400, 1.50, 2),
     (233.50, 4500, 1400, 1.50, -2),
     (237.50, 4510, 1390, 1.55, -2),
     (240.52, 3050, 1250, 1.50, -3),
     (242.75, 3050, 650, 1.50, 3),
     (244.10, 3800, 650, 1.50, -2),
     (246.72, 4500, 650, 1.50, 2),
     (250.72, 4510, 640, 1.55, 2),
     (252.84, 3800, 1250, 1.50, -3),
     (256.84, 3810, 1240, 1.55, -3),
     (257.41, 3050, 1250, 1.50, 3),
     (259.81, 3800, 1720, 1.50, -2),
     (261.01, 4500, 1250, 1.50, 2),
     (265.01, 4510, 1240, 1.55, 2),
     (269.35, 3050, 1720, 1.50, -3),
     (273.35, 3060, 1710, 1.55, -3),
     (274.81, 3800, 650, 1.50, 3),
     (277.99, 4500, 650, 1.50, -2),
     (280.53, 3050, 1250, 1.50, 2),
     (282.46, 3800, 1250, 1.50, -3),
     (286.46, 3810, 1240, 1.55, -3),
     (286.91, 4500, 1250, 1.50, 3),
     (290.91, 4510, 1240, 1.55, 3),
     (294.12, 450, 3750, 1.50, -2),
     (298.12, 460, 3740, 1.55, -2),
     (306.40, 950, 3750, 1.50, 2),
     (310.40, 960, 3740, 1.55, 2),
     (312.61, 1400, 3750, 1.50, -3),
     (316.61, 1410, 3740, 1.55, -3),
     (321.33, 450, 3300, 1.50, 3),
     (323.33, 950, 3300, 1.50, -2),
     (327.33, 960, 3290, 1.55, -2),
     (330.47, 1400, 3300, 1.50, 2),
     (331.10, 450, 3300, 1.50, -3),
     (333.12, 950, 3300, 1.50, 3),
     (334.75, 1400, 3750, 1.50, -2),
     (338.75, 1410, 3740, 1.55, -2),
     (346.79, 450, 3750, 1.50, 2),
     (348.79, 950, 3750, 1.50, -3),
     (351.53, 1400, 3750, 1.50, 3),
     (355.23, 450, 3300, 1.50, -2),
     (359.23, 460, 3290, 1.55, -2),
     (363.66, 950, 3300, 1.50, 2),
     (367.66, 960, 3290, 1.55, 2),
     (373.10, 1400, 3300, 1.50, -3),
     (377.10, 1410, 3290, 1.55, -3),
     (377.54, 450, 3750, 1.50, 3),
     (380.94, 1400, 3750, 1.50, -2),
     (384.94, 1410, 3740, 1.55, -2),
     (388.97, 1400, 3750, 1.50, 2),
     (392.97, 1410, 3740, 1.55, 2),
     (397.43, 450, 3300, 1.50, -3),
     (399.67, 950, 3300, 1.50, 3),
     (403.67, 960, 3290, 1.55, 3),
     (407.00, 1400, 3300, 1.50, -2),
     (411.00, 1410, 3290, 1.55, -2),
     (411.38, 2150, 2400, 1.50, -2),
     (420.14, 2150, 2400, 1.50, 2),
     (422.14, 2900, 2400, 1.50, -3),
     (426.14, 2910, 2390, 1.55, -3),
     (429.33, 2150, 2950, 1.50, 3),
     (432.29, 450, 3750, 1.50, -2),
     (435.28, 950, 3750, 1.50, 2),
     (439.28, 960, 3740, 1.55, 2),
     (447.04, 1400, 3750, 1.50, -3),
     (449.04, 450, 3300, 1.50, 3),
     (453.04, 460, 3290, 1.55, 3),
     (455.88, 2150, 2150, 1.50, -2),
     (457.91, 2900, 2150, 1.50, 2),
     (461.91, 2910, 2140, 1.55, 2),
     (464.29, 2900, 3850, 1.50, -3),
     (468.29, 2910, 3840, 1.55, -3),
     (472.04, 2900, 2400, 1.50, 3),
     (476.04, 2910, 2390, 1.55, 3),
     (480.86, 2150, 2950, 1.50, -2),
     (483.71, 2900, 2400, 1.50, 2),
     (487.28, 2150, 3400, 1.50, -3),
     (491.28, 2160, 3390, 1.55, -3),
     (492.20, 2150, 2950, 1.50, 3),
     (493.99, 2150, 2950, 1.50, -2),
     (497.99, 2160, 2940, 1.55, -2),
     (499.30, 2900, 2950, 1.50, 2),
     (503.11, 2900, 2950, 1.50, -3),
     (505.11, 2150, 3400, 1.50, 3),
     (509.11, 2160, 3390, 1.55, 3),
     (513.07, 2900, 3400, 1.50, -2),
     (516.78, 2900, 3400, 1.50, 2),
     (518.78, 2150, 2950, 1.50, -3),
     (522.78, 2160, 2940, 1.55, -3),
     (525.10, 2150, 3400, 1.50, 3),
     (529.10, 2160, 3390, 1.55, 3),
     (531.34, 2150, 3400, 1.50, -2),
     (535.34, 2160, 3390, 1.55, -2),
     (536.62, 2900, 3400, 1.50, 2),
     (540.82, 2900, 2950, 1.50, -3),
     (544.82, 2910, 2940, 1.55, -3),
     (546.83, 2150, 3400, 1.50, 3),
     (550.83, 2160, 3390, 1.55, 3),
     (551.33, 2150, 3800, 1.50, -2),
     (553.06, 2900, 3400, 1.50, 2),
     (557.06, 2910, 3390, 1.55, 2),
     (557.74, 2900, 3800, 1.50, -3),
     (561.74, 2910, 3790, 1.55, -3),
     (562.29, 3750, 2950, 1.50, -2),
     (565.12, 3750, 2950, 1.50, 3),
     (567.61, 4350, 2950, 1.50, -2),
     (569.61, 3750, 3400, 1.50, 2),
     (570.91, 4350, 3400, 1.50, -3),
     (574.91, 4360, 3390, 1.55, -3),
     (586.39, 4350, 2400, 1.50, 3),
     (587.44, 3750, 2950, 1.50, -2),
     (588.68, 3750, 2400, 1.50, 2),
     (592.68, 3760, 2390, 1.55, 2),
     (593.11, 4350, 2950, 1.50, -3),
     (597.11, 4360, 2940, 1.55, -3),
     (598.32, 3750, 2950, 1.50, 3),
     (602.32, 3760, 2940, 1.55, 3),
     (602.70, 4350, 2950, 1.50, -2),
     (606.70, 4360, 2940, 1.55, -2),
     (611.14, 3750, 3400, 1.50, 2),
     (613.83, 4350, 3400, 1.50, -3),
     (615.83, 3750, 3800, 1.50, 3),
     (618.43, 4350, 3800, 1.50, -2),
     (620.70, 3750, 2950, 1.50, 2),
     (624.70, 3760, 2940, 1.55, 2),
     (627.18, 4350, 2950, 1.50, -3),
     (629.94, 3750, 3400, 1.50, 3),
     (633.94, 3760, 3390, 1.55, 3),
     (637.78, 3750, 3800, 1.50, -2),
     (641.78, 3760, 3790, 1.55, -2),
     (644.17, 4350, 2400, 1.50, 2),
     (646.17, 4350, 2950, 1.50, -3),
     (648.96, 3750, 2950, 1.50, 3),
     (652.96, 3760, 2940, 1.55, 3),
     (653.81, 4350, 2950, 1.50, -2),
     (655.81, 3750, 3400, 1.50, 2),
     (659.81, 3760, 3390, 1.55, 2),
     (660.47, 4350, 3400, 1.50, -3),
     (666.83, 2500, 2050, 0.26, 0),
     (672.30, 2500, 2050, 0.26, 0),
     (677.30, 2500, 2050, 0.26, 0),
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
        ((700, 1650), 'HEATHROW AIRPORT', 10.48, (-350, 250)),
        ((950, 989), "BRINK'S-MAT", 34.51, (40, 40)),
        ((700, 1150), 'ANTHONY BLACK — INSIDE MAN', 54.31, (-350, 250)),
        ((700, 1650), 'BRIAN ROBINSON', 58.13, (-350, 250)),
        ((2000, 1150), '£3 MILLION EXPECTED', 67.32, (190, 250)),
        ((2000, 600), 'BLACK OPENED THE DOOR', 78.77, (190, 250)),
        ((700, 650), 'THE CODE', 99.91, (-350, 250)),
        ((2000, 1150), '6,800 GOLD BARS', 116.27, (190, 250)),
        ((2000, 1650), '£26 MILLION — 1983', 132.74, (190, 250)),
        ((2000, 600), 'THE WAREHOUSE FORKLIFT', 149.11, (190, 250)),
        ((2700, 1650), "EARL'S COURT ROAD", 154.73, (-350, 250)),
        ((2000, 1150), 'THREE TONNES IN THE BACK', 160.16, (190, 250)),
        ((700, 650), 'MERRY CHRISTMAS', 166.86, (-350, 250)),
        ((4180, 650), 'STAMPED + NUMBERED', 183.78, (190, 250)),
        ((3400, 650), 'KENNETH NOYE', 192.84, (-350, 250)),
        ((3400, 650), 'HATTON GARDEN', 242.75, (-350, 250)),
        ((4150, 1720), 'NEAR BATH', 259.81, (-350, 250)),
        ((4150, 1250), 'PALMER WALKED FREE', 286.91, (190, 250)),
        ((100, 3750), 'INSIDE JOB', 296.55, (190, 250)),
        ((700, 3050), 'MICKY McAVOY', 321.33, (190, 250)),
        ((1100, 3500), 'BRINKS AND MAT', 334.75, (190, 250)),
        ((1750, 3750), '25 YEARS', 351.53, (-350, 250)),
        ((1700, 3300), 'AN INFORMER IS NEVER FORGIVEN', 373.10, (-350, 250)),
        ((1750, 3750), 'FOUR NEVER IDENTIFIED', 380.94, (-350, 250)),
        ((1700, 3300), 'GORDON PARRY — 10 YEARS', 409.47, (-350, 250)),
        ((2150, 2400), 'JOHN FORDHAM', 420.14, (190, 250)),
        ((100, 3300), 'GOLD-COATED TUNGSTEN', 449.13, (190, 250)),
        ((2500, 3850), 'GEORGE FRANCIS', 464.29, (190, 250)),
        ((2500, 3400), 'EVERYONE ... GETS TOPPED', 469.40, (190, 250)),
        ((2500, 2400), 'CHARLIE WILSON', 472.04, (190, 250)),
        ((2500, 2950), 'MARYLEBONE HIGH STREET', 493.99, (-350, 250)),
        ((2500, 3400), 'NOT CONNECTED — POLICE', 513.07, (190, 250)),
        ((2500, 3400), 'BRIAN PERRY', 516.78, (190, -170)),
        ((2500, 3400), 'GEORGE FRANCIS', 531.34, (-350, 250)),
        ((2500, 3400), 'GOLDFINGER', 548.72, (-350, 250)),
        ((4700, 2950), 'ROY RAMM', 567.61, (-350, 250)),
        ((4650, 2400), 'STEPHEN CAMERON', 586.39, (-350, 250)),
        ((3400, 2950), 'RELEASED 2000', 598.32, (190, 250)),
        ((4700, 3400), "LLOYD'S PAID OUT", 613.83, (-350, 250)),
        ((4700, 2400), 'IN A RING OR A NECKLACE', 644.17, (-350, 250)),
        ((4000, 3150), 'FORTY YEARS LATER', 654.76, (190, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = []
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = [([(935, 3578), (1067, 3204), (902, 3578), (1188, 3561)], 231.84)]  # melt route, Bath -> Sheffield -> Bristol -> London
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [(DEPOT, 45, 30, 34.51, .5),          # circle on the Unit 7 depot pin
        (BATH, 45, 30, 231.84, .5)]          # circle on the Bath pin (with the route)
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((2218.9, 1033.0), 117.9, 22.3, 67.32, .9),   # "£3 MILLION" ("three million" 67.32)
          ((308.1, 3251.0), 107.1, 22.3, 449.13, .9)]   # "RECOVERED" ("counterfeits" 449.13)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((2111.0, 1057.5), (2326.9, 1057.5), 116.27, .5),   # 6,800 BARS ("six thousand" 116.27)
              ((2111.0, 1587.2), (2374.8, 1587.2), 132.74, .5),   # £26 MILLION ("twenty six million" 132.74)
              ((3585.0, 562.2), (3824.8, 562.2), 225.42, .5)]   # 13 MILLION ("thirteen million" 225.42)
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
WARNING_TEXT = ("This video contains real images of victims, including children, "
                "and graphic historical material. Viewer discretion advised.")
DISCLAIMER_T0, DISCLAIMER_T1 = 5.0, 10.0
DISCLAIMER_TEXT = ("DISCLAIMER — This documentary presents the events of 1983 and the "
                   "disputed claims around them unfiltered, as reported in the historical "
                   "record, including contested theories. Viewer discretion is advised.")
# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(10.0, 13.0, "THE ROBBERY", "HEATHROW · 26 NOVEMBER 1983"),
                 (177.60, 180.60, "THE MELT", "THIRTEEN MILLION POUNDS"),
                 (294.12, 297.12, "THE HUNT", "TEN DAYS LATER"),
                 (411.38, 414.38, "THE CURSE", "EVERYONE STARTED DYING"),
                 (562.29, 565.29, "THE GOLD TODAY", "STILL OUT THERE")]
THESIS_T0, THESIS_T1 = 566.0, 574.0
TITLE_T = 672.30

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
    # Window is 8.0 s (566.0-574.0).
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "TWENTY MURDERS."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "FANTASY."
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-676.70)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "BRINK'S-MAT:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "£26 MILLION GOLD HEIST", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "1983 · SIX MEN · THE CURSE", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- CH 1 THE ROBBERY: Map Board (Heathrow map at 500,350 size 1500x1103) ----
    add(make_paper([('SIX ARMED MEN', 36), ('EXPECTED £3 MILLION', 36), ('FOUND THREE TONNES OF GOLD', 32)], 600, 400), 2350, 600, -2, 10.00)
    add(make_card(IMG["heathrow_aerial"], 380), 325, 1650, -2, 10.48)
    add(make_paper([('UNIT SEVEN', 36), ('HEATHROW TRADING ESTATE', 32)], 600, 350), 2350, 1150, 2, 28.74)
    add(make_card(IMG["heathrow_terminal"], 420), 2400, 1650, -2, 30.18)
    add(make_paper([('ONE OF THE MOST', 36), ('SECURE FACILITIES', 36), ('IN THE WORLD', 36)], 550, 400), 325, 650, -2, 45.41)
    add(make_paper([('ANTHONY BLACK', 36), ('SECURITY GUARD', 32), ('THE INSIDE MAN', 32)], 550, 400), 325, 1150, -2, 54.31)
    add(make_paper([('BRIAN ROBINSON', 36), ('CAREER ARMED ROBBER', 32)], 550, 350), 325, 1650, 2, 58.13)
    add(make_paper([('£3 MILLION', 36), ('EXPECTED IN CASH', 36)], 550, 350), 2350, 1150, -2, 67.32)
    add(make_paper([('WALK IN', 36), ('TIE UP THE GUARDS', 32), ('EMPTY THE SAFE', 36)], 600, 400), 2350, 1650, 2, 71.53)
    add(make_paper([('20 TO 7', 40), ('BLACK OPENED THE DOOR', 32)], 600, 350), 2350, 600, 2, 76.83)
    add(make_paper([('PETROL', 40), ('OVER TWO GUARDS', 36), ('A LIT MATCH', 36)], 550, 350), 2350, 1150, -2, 87.24)
    add(make_paper([('THE VAULT', 40), ('WOULD NOT OPEN', 36)], 550, 350), 2350, 1650, 2, 91.22)
    add(make_paper([('ONE GUARD', 36), ('COULD NOT REMEMBER', 32), ('HIS HALF OF THE CODE', 32)], 600, 400), 325, 650, -2, 99.91)
    add(make_paper([('GREY CARDBOARD BOXES', 32)], 600, 300), 2350, 600, -2, 108.62)
    add(make_card(IMG["gold_bar"], 420), 325, 1150, 2, 116.27)
    add(make_paper([('6,800 BARS', 36), ('THREE TONNES', 36), ('PURE GOLD BULLION', 36)], 550, 350), 2350, 1150, -2, 116.27)
    add(make_paper([('JOHNSON MATTHEY BANKERS', 32)], 600, 300), 2350, 600, 2, 123.49)
    add(make_card(IMG["gold_ingots"], 420), 325, 1650, -2, 123.49)
    add(make_paper([('PLATINUM', 36), ('1,000 CARATS OF DIAMONDS', 32), ("$250,000 TRAVELLER'S CHEQUES", 28)], 600, 400), 2350, 1150, -2, 126.66)
    add(make_paper([('£26 MILLION', 40)], 550, 300), 2350, 1650, 2, 132.74)
    add(make_paper([('£290 MILLION', 36), ('AT OCTOBER 2025 PRICES', 32)], 600, 350), 325, 650, -2, 137.14)
    add(make_paper([('MORE THAN AN HOUR', 36), ('TO LOAD IT ALL', 36)], 550, 350), 2350, 600, 2, 145.98)
    add(make_card(IMG["earls_court"], 420), 2400, 1650, -2, 154.73)
    add(make_paper([('THE VAN BROKE DOWN', 36), ("EARL'S COURT ROAD", 36)], 550, 350), 2350, 1150, 2, 154.73)
    add(make_paper([('A QUARTER PAST EIGHT', 32), ('THE GANG WERE GONE', 36)], 600, 350), 2350, 1650, -2, 162.83)
    add(make_paper([('MERRY CHRISTMAS', 40)], 550, 300), 325, 650, 2, 166.86)
    add(make_paper([('ONE GUARD', 36), ('WORKED FREE', 36), ('RAISED THE ALARM', 36)], 550, 350), 325, 1150, 2, 171.72)
    # ---- CH 2 ----
    add(make_paper([('6,800 BARS', 36), ('EACH ONE STAMPED', 32), ('EACH ONE NUMBERED', 32)], 600, 400), 3800, 650, -2, 179.32)
    add(make_paper([('COULD NOT BE SOLD', 36), ('TO ANYONE', 36)], 550, 350), 4500, 650, 2, 183.78)
    add(make_paper([('KENNETH NOYE', 36), ('FENCE', 36), ('PROPERTY DEVELOPER FROM KENT', 28)], 600, 400), 3050, 650, 2, 192.84)
    add(make_paper([('MELTED THEM DOWN', 36), ('MIXED IN COPPER COINS', 32), ('RECAST THE GOLD', 36)], 600, 400), 3800, 1250, -2, 200.46)
    add(make_paper([('NO ONE COULD TRACE', 36)], 550, 300), 4500, 1250, 2, 201.89)
    add(make_paper([('JOHN PALMER', 36), ('JEWELLER + BULLION DEALER', 28), ("'GOLDFINGER'", 36)], 600, 400), 3050, 1720, 2, 209.61)
    add(make_paper([('A SHED AT HIS HOME', 36), ('OUTSIDE BATH', 36)], 550, 350), 3800, 1720, -2, 213.00)
    add(make_card(IMG["bath"], 420), 4500, 1720, 2, 218.77)
    add(make_paper([('SHEFFIELD ASSAY OFFICE', 32), ('STAMPED IT LEGITIMATE', 32)], 600, 350), 3050, 1250, -2, 220.52)
    add(make_card(IMG["assay_office"], 420), 4500, 650, 2, 220.52)
    add(make_paper([('£13 MILLION', 40), ('DISPOSED OF THIS WAY', 32)], 550, 350), 3800, 650, 2, 225.42)
    add(make_paper([('BARCLAYS BANK', 36), ('BRISTOL AREA', 36)], 550, 350), 4500, 1250, -2, 231.84)
    add(make_card(IMG["bank_england"], 420), 4500, 1720, 2, 231.84)
    add(make_paper([('BANK OF ENGLAND', 36), ('TIPPED OFF THE POLICE', 32), ('THE BANK DENIED IT', 32)], 600, 400), 3050, 1250, -2, 240.52)
    add(make_card(IMG["hatton_garden"], 340), 3050, 650, -2, 242.75)
    add(make_paper([('SOLLY NAHOME', 36), ('HATTON GARDEN JEWELLER', 32)], 600, 350), 3800, 650, 2, 244.10)
    add(make_paper([('OFFSHORE ACCOUNTS', 36), ('SOLICITOR + FINANCIAL FIXER', 28)], 600, 350), 4500, 650, -2, 246.72)
    add(make_paper([('THE MONEY CAME BACK', 36), ('INVESTED IN PROPERTY', 36)], 600, 350), 3800, 1250, 2, 252.84)
    add(make_paper([('TWO DAYS AFTER', 36), ('THE ROBBERY', 36)], 550, 350), 3050, 1250, -2, 257.41)
    add(make_card(IMG["bath"], 420), 3800, 1720, 2, 259.81)
    add(make_paper([('A WHITE-HOT CRUCIBLE', 32), ('GLOWING IN A GARDEN HUT', 32)], 600, 350), 4500, 1250, -2, 261.01)
    add(make_paper([('JUST OUTSIDE', 36), ('THEIR AREA', 36), ('NOBODY FOLLOWED IT UP', 32)], 600, 400), 3050, 1720, 2, 269.35)
    add(make_paper([('FOURTEEN MONTHS LATER', 32), ('THE RAID', 40)], 600, 350), 3800, 650, -2, 274.81)
    add(make_paper([('THE FURNACE', 40)], 550, 300), 4500, 650, 2, 277.99)
    add(make_card(IMG["tenerife"], 420), 3050, 1250, -2, 280.53)
    add(make_paper([('GARTH CHAPPELL', 36), ('TERRENCE PATCH', 36), ('ARRESTED', 36)], 600, 400), 3800, 1250, 2, 282.46)
    add(make_paper([('DEPORTED FROM BRAZIL', 32), ('TRIED 1987', 36), ('WALKED FREE', 36)], 600, 400), 4500, 1250, -2, 286.91)
    # ---- CH 3 ----
    add(make_paper([('THE POLICE KNEW', 36), ('IT WAS AN INSIDE JOB', 32)], 600, 350), 450, 3750, -2, 294.12)
    add(make_paper([('BLACK SHOWED UP LATE', 32), ('FOR WORK', 36)], 600, 350), 950, 3750, 2, 306.40)
    add(make_paper([('BLACK CRACKED', 36), ('DECEMBER 1983', 36)], 550, 350), 1400, 3750, -2, 312.61)
    add(make_paper([('HE NAMED ROBINSON', 32), ('AND MICHAEL McAVOY', 32)], 600, 350), 450, 3300, 2, 321.33)
    add(make_paper([('ARRESTED', 36), ('TEN DAYS AFTER THE ROBBERY', 28)], 600, 350), 950, 3300, -2, 321.33)
    add(make_card(IMG["kent"], 380), 1400, 3300, -2, 330.47)
    add(make_paper([('COUNCIL HOUSES', 36), ('TO MANSIONS IN KENT', 32)], 600, 350), 450, 3300, 2, 331.10)
    add(make_card(IMG["rottweiler"], 340), 950, 3300, -2, 333.12)
    add(make_paper([('TWO ROTTWEILERS', 36), ('BRINKS AND MAT', 36)], 550, 350), 1400, 3750, 2, 334.75)
    add(make_card(IMG["old_bailey"], 450), 450, 3750, -2, 346.79)
    add(make_paper([('DECEMBER 1984', 36), ('OLD BAILEY', 40)], 550, 350), 950, 3750, 2, 346.79)
    add(make_paper([('25 YEARS EACH', 40)], 550, 300), 1400, 3750, -2, 351.53)
    add(make_paper([('TONY WHITE', 36), ('ACQUITTED — THEN LIABLE', 28), ('FOR £26 MILLION', 36)], 600, 400), 450, 3300, 2, 355.23)
    add(make_paper([('ANTHONY BLACK', 36), ('SIX YEARS', 40)], 550, 350), 950, 3300, -2, 363.66)
    add(make_paper([('HE GAVE EVIDENCE', 36), ('TOOK A NEW IDENTITY', 32)], 550, 350), 1400, 3300, 2, 373.10)
    add(make_paper([('ONLY TWO', 40), ('EVER CONVICTED', 36)], 550, 350), 450, 3750, -2, 377.54)
    add(make_paper([('THE OTHER FOUR', 36), ('NEVER IDENTIFIED', 36), ('IN A COURTROOM', 36)], 600, 400), 1400, 3750, 2, 380.94)
    add(make_paper([('JULY 1986', 40), ('NOYE CONVICTED', 36)], 550, 350), 1400, 3750, -2, 388.97)
    add(make_paper([('14 YEARS', 40), ('£500,000 FINE', 36)], 550, 350), 450, 3300, 2, 397.43)
    add(make_paper([('SERVED EIGHT YEARS', 32), ('RELEASED 1994', 36)], 600, 350), 950, 3300, -2, 399.67)
    add(make_paper([('1992: PARRY 10', 32), ('PERRY 9 / CLARK 6', 32), ('SAVAGE 5', 32)], 550, 400), 1400, 3300, 2, 407.00)
    # ---- CH 4 ----
    add(make_card(IMG["west_kingsdown"], 420), 2150, 2400, -2, 420.14)
    add(make_paper([('DC JOHN FORDHAM', 36), ('UNDERCOVER', 36), ('WEST KINGSDOWN, KENT', 32)], 600, 400), 2900, 2400, 2, 420.14)
    add(make_paper([('STABBED TEN TIMES', 36), ('NOYE ACQUITTED', 36), ('SELF-DEFENCE', 36)], 550, 400), 2150, 2950, -2, 429.33)
    # ---- CH 3 ----
    add(make_paper([('ELEVEN GOLD BARS', 36), ('BURIED IN THE GARDEN', 32)], 600, 350), 450, 3750, -2, 432.29)
    add(make_paper([('£100,000', 40), ('ALMOST ALL EVER RECOVERED', 28)], 600, 350), 950, 3750, 2, 435.28)
    add(make_card(IMG["vienna"], 420), 1400, 3750, -2, 447.04)
    add(make_paper([('TEN BARS', 40), ('RECOVERED IN VIENNA', 36)], 550, 350), 450, 3300, 2, 447.04)
    # ---- CH 4 ----
    add(make_paper([('THE CURSE', 40), ("OF BRINK'S-MAT", 36)], 550, 350), 2150, 2150, -2, 455.88)
    add(make_paper([('WENSLEY CLARKSON', 32), ("'THE CURSE OF BRINK'S-MAT'", 28), ('2012', 36)], 600, 400), 2900, 2150, 2, 457.91)
    add(make_paper([("IT'S A CURSE BECAUSE", 32), ('EVERYONE CONNECTED TO', 32), ("BRINK'S-MAT STANDS TO", 32), ('GET TOPPED SOONER OR LATER', 28)], 600, 450), 2900, 3850, -2, 464.29)
    add(make_paper([('CHARLIE WILSON', 36), ('GREAT TRAIN ROBBERY', 32), ('TREASURER', 36)], 600, 400), 2900, 2400, -2, 472.04)
    add(make_paper([('LOST £3 MILLION', 36), ('IN A FAILED DRUG DEAL', 32)], 600, 350), 2150, 2950, 2, 480.86)
    add(make_card(IMG["marbella"], 420), 2900, 2400, -2, 483.71)
    add(make_paper([('A YELLOW BICYCLE', 36)], 550, 300), 2150, 3400, 2, 487.28)
    add(make_paper([('DONALD URQUHART', 36), ('LAUNDERER', 36)], 550, 350), 2150, 2950, -2, 492.20)
    add(make_card(IMG["marylebone"], 420), 2150, 2950, 2, 493.99)
    add(make_paper([('THE MAN WHO ORDERED IT', 32), ('WAS NEVER FOUND', 36)], 600, 350), 2900, 2950, 2, 499.30)
    add(make_card(IMG["hatton_garden"], 340), 2900, 2950, -2, 503.11)
    add(make_paper([('SOLLY NAHOME', 36), ('HATTON GARDEN', 36)], 550, 350), 2150, 3400, 2, 503.11)
    add(make_paper([('POLICE DO NOT BELIEVE', 32), ('IT WAS CONNECTED', 36)], 600, 350), 2900, 3400, -2, 513.07)
    add(make_paper([('BRIAN PERRY', 36), ('LOOKED AFTER', 36), ("THE ROBBERS' SHARE", 32)], 600, 400), 2900, 3400, -2, 516.78)
    add(make_paper([('NINE YEARS', 40), ('FOR HANDLING', 36)], 550, 350), 2150, 2950, 2, 516.78)
    add(make_card(IMG["bermondsey"], 340), 2150, 3400, -2, 525.10)
    add(make_paper([('GEORGE FRANCIS', 36), ('THE MAN WHO SPOKE', 32), ('OF THE CURSE', 36)], 600, 400), 2150, 3400, -2, 531.34)
    add(make_card(IMG["bermondsey2"], 340), 2900, 3400, 2, 536.62)
    add(make_paper([('KILLED OVER AN OLD DEBT', 32), ('NEVER PROVED', 36)], 600, 350), 2900, 2950, -2, 540.82)
    add(make_paper([('JOHN PALMER', 36), ("'GOLDFINGER'", 36)], 550, 350), 2150, 3400, 2, 546.83)
    add(make_card(IMG["essex"], 420), 2150, 3800, -2, 551.33)
    add(make_paper([('SIX BULLETS', 40), ('NO SUSPECT', 36)], 550, 350), 2900, 3400, 2, 553.06)
    add(make_paper([('TIMESHARE FORTUNE', 36), ('BUILT WITH GOLD MONEY', 32)], 600, 350), 2900, 3800, -2, 557.74)
    # ---- CH 5 ----
    add(make_paper([('TWENTY MURDERS?', 36), ('DISMISSED AS FANTASY', 32)], 600, 350), 3750, 2950, -2, 565.12)
    add(make_paper([('ROY RAMM', 36), ('FORMER SCOTLAND YARD', 32), ('COMMANDER', 36)], 600, 400), 4350, 2950, 2, 567.61)
    add(make_card(IMG["scotland_yard"], 340), 3750, 3400, -2, 567.61)
    add(make_paper([('THERE IS NO DOUBT', 36), ('IT LED TO BLOODSHED', 36)], 550, 350), 4350, 3400, 2, 570.91)
    add(make_paper([('STEPHEN CAMERON', 36), ('YOUNG DRIVER', 36)], 550, 350), 4350, 2400, -2, 586.39)
    add(make_paper([('ROAD RAGE', 40), ('ON THE M25', 36)], 550, 350), 3750, 2950, 2, 587.44)
    add(make_card(IMG["m25"], 340), 3750, 2400, -2, 588.68)
    add(make_paper([('MURDER 2000', 36), ('LIFE SENTENCE', 36), ('PAROLE 2019', 36)], 550, 400), 4350, 2950, 2, 593.11)
    add(make_paper([('SIXTEEN YEARS', 36), ('OF TWENTY-FIVE', 36)], 550, 350), 3750, 2950, -2, 598.32)
    add(make_paper([('ROBINSON DIED', 36), ('PENNILESS', 36), ('2021', 36)], 550, 400), 4350, 2950, 2, 602.70)
    add(make_paper([('McAVOY DIED IN SPAIN', 32), ('JANUARY 2023', 36), ('AGED 71', 36)], 600, 400), 3750, 3400, -2, 611.14)
    add(make_card(IMG["lloyds"], 340), 4350, 3400, -2, 613.83)
    add(make_paper([("LLOYD'S OF LONDON", 36), ('PAID OUT', 36)], 550, 350), 3750, 3800, 2, 613.83)
    add(make_paper([('JOHNSON MATTHEY BANKERS', 32), ('COLLAPSED 1984', 36)], 600, 350), 4350, 3800, -2, 618.43)
    add(make_paper([('HALF THE MELTED GOLD', 32), ('BACK IN THE LEGITIMATE MARKET', 28)], 600, 350), 3750, 2950, 2, 620.70)
    add(make_paper([('INTO THE RESERVES', 36), ('OF THE VERY BANK', 36), ('IT WAS STOLEN FROM', 32)], 600, 400), 4350, 2950, -2, 627.18)
    add(make_paper([('MOST OF IT', 36), ('NEVER RECOVERED', 36)], 550, 350), 3750, 3400, -2, 629.94)
    add(make_paper([('GOLD JEWELLERY', 36), ('MADE IN BRITAIN', 36), ('AFTER 1993', 36)], 600, 400), 3750, 3800, 2, 637.78)
    add(make_card(IMG["gold_ingots"], 420), 4350, 2400, -2, 644.17)
    add(make_paper([('A RING', 36), ('A NECKLACE', 36), ('A WATCH', 36)], 550, 350), 4350, 2950, 2, 644.17)
    add(make_paper([('MOSTLY DEAD', 36), ('MOSTLY GONE', 36)], 550, 350), 3750, 2950, -2, 648.96)
    add(make_paper([('STILL TALKED ABOUT', 32), ('FORTY YEARS LATER', 36)], 600, 350), 4350, 2950, 2, 653.81)
    add(make_paper([('NOT BECAUSE OF THE MONEY', 32), ('BECAUSE OF WHAT', 36), ('THE MONEY DID', 36)], 600, 400), 3750, 3400, -2, 653.81)
    add(make_paper([('SIX MEN', 40), ('£26 MILLION', 40), ('THE CURSE', 40)], 600, 400), 4350, 3400, 2, 660.47)
    add(make_paper([('NOT A SPELL', 36), ('NOT A GHOST', 36)], 550, 350), 3750, 3400, -2, 671.40)
    # eight KILLED stamps, one per killing the narration reports,
    # each on the PLACE picture at the place-name word (user rule
    # 2026-11-28 ~01:17 PST). The stamp marks the place, never a body.
    # Stamps persist — EXCEPT where the board reuses their position:
    # a stamp fades out (0.5 s, ending at t1) when the card covering
    # its position arrives, so it never sits on the wrong card.
    return [
            (make_stamp("KILLED"), (2150, 2400), -12, 420.14, None),
            (make_stamp("KILLED"), (2900, 2400), -12, 483.71, None),
            (make_stamp("KILLED"), (2150, 2950), -12, 493.99, 516.78),
            (make_stamp("KILLED"), (2900, 2950), -12, 503.11, 540.82),
            (make_stamp("KILLED"), (2150, 3400), -12, 525.10, 531.34),
            (make_stamp("KILLED"), (2900, 3400), -12, 536.62, 553.06),
            (make_stamp("KILLED"), (2150, 3800), -12, 551.33, None),
            (make_stamp("KILLED"), (3750, 2400), -12, 588.68, None),
           ]

SHAKE_TIMES = (420.14, 483.71, 493.99, 503.11, 525.10, 536.62, 551.33, 588.68)  # stamp slams (shake 0.35 s, RGB split 0.2 s)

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
