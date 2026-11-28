"""Jack Ma — board engine (adapted from the Ripper's board_engine.py).

"Jack Ma Vanished for 3 Months — Then China Took His Empire" — one
continuous camera over one 10700x6000 board world, five chapter regions,
pinned photo/paper cards, typewriter tags, red strings/circles/routes, NO
KILLED stamps (no one was killed), chapter/title screen cards, grain +
vignette. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

ADAPTATION NOTES (Ripper's rendering machinery kept as-is except where
forced; every change is listed here so the coordinator can audit it):
 1. Paths: IMG paths resolve from this file's own directory (assets/);
    fonts resolve from the SUNOFF_FONTS env var, else ../../fonts, else the
    local doc-engine cache (same as the Ripper).
 2. Film constants: DUR 648.12 (19,444 frames; voice 648.12, NO prepend —
    no warning/disclaimer cards: the video starts straight into the story,
    user rule 2026-11-28). ALL engine times are FILM times = voice time.
    REVEAL_T 611.19 (reveal at L40 start, voice 611.19).
 3. BLACK AND WHITE — BY CONSTRUCTION (user rule, Ripper lesson: no
    per-image label is trusted). make_card() converts EVERY image to pure
    grayscale unconditionally (.convert("L").convert("RGB")); the sepia
    branch is GONE — there is no flag, parameter or code path that can
    produce a colour photo. build_bg() converts the China map (both views)
    with .convert("L") unconditionally. Red marks/pins/strings and the
    cream paper stay — red is annotation, not a photo.
 4. build_bg(): the China provinces map is 549x448 (aspect 1.225), pasted
    at natural aspect, 1500x1225 at (500,350) — no distortion. The SECOND
    map view is the SAME map reused (ProvenTube-style: one base map, two
    views), 1100x898 at (275,2150). Both grayscale (see 3). Region panels:
    ch2 Paper Press cream grid, ch4 charcoal scrapbook, ch5 black coda;
    ch3 is the second map panel itself. Pins are estimates off the map —
    verify at stills. The map is undated on screen (a modern provinces
    map, board background only).
 5. screen_overlays(): NO warning/disclaimer cards (user rule 2026-11-28 —
    the video starts straight into the story). CHAPTER cards: THE TEACHER /
    THE EMPIRE / THE LISTING / THE VANISHING / THE CRACKDOWN. NO separate
    thesis overlay (THESIS_T0 == THESIS_T1 == 0.0 — the guard never
    fires): the L40 card IS the thesis ("YOU ARE ALLOWED TO GET RICH" /
    "BUT NOT TO FORGET"). TITLE ("JACK MA: / VANISHED FOR THREE MONTHS" —
    the approved title; "THEN CHINA TOOK HIS EMPIRE"), fade to black over
    the last 0.6 s.
 6. draw_overlays(): ROUTES is the Hangzhou -> Shanghai -> Beijing route
    (red, on the China map, drawn 337.10 when the narration says he was
    summoned to Beijing; the camera visits the map there). XMARKS: exactly
    2 ("DETAINED?" on the L27 paper — the detention rumour was never
    confirmed; "CONFIRMED" on the L28 paper — nothing was confirmed) —
    word-level X, measured off Courier Prime Bold metrics with PIL
    (calibrated against the Ripper's marks in gen_jackma_engines.py).
    UNDERLINES: 3 ("$25 BILLION", "$37 BILLION", "$2.8 BILLION FINE"),
    same measurement method. ELLS: 1 (Beijing pin, 337.10). SHADOWS is
    empty; ramp() is defined. LINES is empty (no red string: no
    relationship is asserted between two portraits — Ma and Xi never share
    a frame).
 7. Vintage inserts replace board frames [8874,9226) ("SPEECH", L21,
    Shanghai Bund photo) and [10987,11437) ("VANISHED", L26, Gulfstream
    photo) at splice; the board renders THROUGH those ranges (camera keys
    glide underneath). Do not leave gaps. Each insert line keeps ONE board
    paper as a fallback, so L21/L26 are not empty on the board.
 8. NO STACKING (user rule 2026-11-28): no card sits on top of another
    card — every card has its own spot, no two card rects overlap anywhere
    in the film. Cards are packed in narration (t0) order into columns on
    a 10700x6000 board (x = 2600 + 750*k, 150px vertical gaps); the China
    map stays at (500,350) on the left. The audit checks pairwise rect
    overlap over the WHOLE timeline (section 24).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any press photo (copyrighted), any fabricated portrait
of a real person (all portraits are real Commons photos; if none exists for
a person, use a map, document card or location photo instead — never a
generated face). The Gulfstream photo lives ONLY in the VANISHED insert,
never on the board. No child, no blood close-up, no bodies, no gore, no
sexual detail. The disappearance is ATTRIBUTED throughout — no source
confirmed detention, and the film says so on screen (L27/L28 X-marks) and
in the description; detention is never asserted as fact.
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
    hong_kong_exchange="hong_kong_exchange.jpg",
    jack_ma_2007="jack_ma_2007.jpg",
    jack_ma_2008="jack_ma_2008.jpg",
    jack_ma_2018="jack_ma_2018.jpg",
    jack_ma_stgallen="jack_ma_stgallen.jpg",
    nyse="nyse.jpg",
    rural_school="rural_school.jpg",
    shanghai_bund="shanghai_bund.jpg",
    taobao_city="taobao_city.jpg"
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
     (0.00, 2600, 450, 1.50, -2),
     (0.28, 2600, 450.0, 1.50, -2),
     (2.65, 2600, 940.0, 1.50, 2),
     (6.65, 2610, 930.0, 1.55, 2),
     (12.48, 2600, 1405.0, 1.50, -3),
     (13.70, 2600, 1869.5, 1.50, 3),
     (17.60, 2600, 2334.0, 1.50, -2),
     (21.60, 2610, 2324.0, 1.55, -2),
     (26.98, 2600, 2834.0, 1.50, 2),
     (30.98, 2610, 2824.0, 1.55, 2),
     (32.49, 2600, 3334.0, 1.50, -3),
     (36.49, 2610, 3324.0, 1.55, -3),
     (41.70, 2600, 3834.0, 1.50, 3),
     (45.70, 2610, 3824.0, 1.55, 3),
     (48.82, 2600, 4334.0, 1.50, -2),
     (52.64, 2600, 4834.0, 1.50, 2),
     (56.64, 2610, 4824.0, 1.55, 2),
     (63.67, 2600, 5334.0, 1.50, -3),
     (67.67, 2610, 5324.0, 1.55, -3),
     (75.21, 3350, 425.0, 1.50, 3),
     (79.21, 3360, 415.0, 1.55, 3),
     (82.54, 3350, 925.0, 1.50, -2),
     (86.54, 3360, 915.0, 1.55, -2),
     (93.29, 3350, 1425.0, 1.50, 2),
     (95.86, 3350, 1925.0, 1.50, -3),
     (99.86, 3360, 1915.0, 1.55, -3),
     (101.04, 3350, 2425.0, 1.50, 3),
     (105.04, 3360, 2415.0, 1.55, 3),
     (114.56, 3350, 2925.0, 1.50, -2),
     (118.56, 3360, 2915.0, 1.55, -2),
     (128.22, 3350, 3425.0, 1.50, 2),
     (132.22, 3360, 3415.0, 1.55, 2),
     (132.95, 3350, 3925.0, 1.50, -3),
     (136.95, 3360, 3915.0, 1.55, -3),
     (138.57, 3350, 3925, 1.50, -2),
     (145.74, 3350, 4368.0, 1.50, 3),
     (146.81, 3350, 4811.0, 1.50, -2),
     (150.66, 3350, 5311.0, 1.50, 2),
     (154.66, 3360, 5301.0, 1.55, 2),
     (157.74, 4100, 425.0, 1.50, -3),
     (161.74, 4110, 415.0, 1.55, -3),
     (171.48, 4100, 925.0, 1.50, 3),
     (175.48, 4110, 915.0, 1.55, 3),
     (181.74, 4100, 1425.0, 1.50, -2),
     (185.74, 4110, 1415.0, 1.55, -2),
     (187.21, 4100, 1925.0, 1.50, 2),
     (188.30, 4100, 2425.0, 1.50, -3),
     (191.02, 4100, 3004.5, 1.50, 3),
     (195.02, 4110, 2994.5, 1.55, 3),
     (202.75, 4100, 3584.0, 1.50, -2),
     (206.75, 4110, 3574.0, 1.55, -2),
     (209.91, 4100, 4084.0, 1.50, 2),
     (213.91, 4110, 4074.0, 1.55, 2),
     (216.93, 4100, 4584.0, 1.50, -3),
     (220.93, 4110, 4574.0, 1.55, -3),
     (223.67, 4100, 5084.0, 1.50, 3),
     (227.67, 4110, 5074.0, 1.55, 3),
     (232.85, 4850, 425.0, 1.50, -2),
     (236.85, 4860, 415.0, 1.55, -2),
     (237.29, 4850, 925.0, 1.50, 2),
     (241.29, 4860, 915.0, 1.55, 2),
     (249.14, 4850, 1425.0, 1.50, -3),
     (253.14, 4860, 1415.0, 1.55, -3),
     (254.80, 4850, 1925.0, 1.50, 3),
     (258.80, 4860, 1915.0, 1.55, 3),
     (263.88, 4100, 5549, 1.50, -2),
     (266.02, 4100, 5549.0, 1.50, -2),
     (267.43, 4850, 2425.0, 1.50, 2),
     (271.43, 4860, 2415.0, 1.55, 2),
     (271.87, 4850, 2925.0, 1.50, -3),
     (275.87, 4860, 2915.0, 1.55, -3),
     (279.19, 4850, 3425.0, 1.50, 3),
     (283.19, 4860, 3415.0, 1.55, 3),
     (290.85, 4850, 3893.0, 1.50, -2),
     (294.85, 4860, 3883.0, 1.55, -2),
     (295.87, 4850, 4361.0, 1.50, 2),
     (299.87, 4860, 4351.0, 1.55, 2),
     (309.16, 4850, 4861.0, 1.50, -3),
     (313.16, 4860, 4851.0, 1.55, -3),
     (316.87, 4850, 5361.0, 1.50, 3),
     (320.87, 4860, 5351.0, 1.55, 3),
     (321.87, 5600, 425.0, 1.50, -2),
     (324.96, 5600, 925.0, 1.50, 2),
     (328.96, 5610, 915.0, 1.55, 2),
     (333.79, 5600, 1425.0, 1.50, -3),
     (337.10, 1640, 932, 1.50, 2),
     (339.46, 5600, 1925.0, 1.50, 3),
     (343.46, 5610, 1915.0, 1.55, 3),
     (350.16, 5600, 2425.0, 1.50, -2),
     (354.16, 5610, 2415.0, 1.55, -2),
     (355.23, 5600, 2925.0, 1.50, 2),
     (358.03, 5600, 3425.0, 1.50, -3),
     (362.03, 5610, 3415.0, 1.55, -3),
     (366.23, 5600, 3425, 1.50, -2),
     (373.93, 5600, 3925.0, 1.50, 3),
     (377.93, 5610, 3915.0, 1.55, 3),
     (381.94, 5600, 4390.0, 1.50, -2),
     (384.17, 5600, 4855.0, 1.50, 2),
     (387.65, 5600, 5355.0, 1.50, -3),
     (391.65, 5610, 5345.0, 1.55, -3),
     (398.62, 6350, 425.0, 1.50, 3),
     (402.62, 6360, 415.0, 1.55, 3),
     (405.58, 6350, 976.5, 1.50, -2),
     (408.68, 6350, 1528.0, 1.50, 2),
     (412.68, 6360, 1518.0, 1.55, 2),
     (421.71, 6350, 2028.0, 1.50, -3),
     (425.71, 6360, 2018.0, 1.55, -3),
     (430.20, 6350, 2528.0, 1.50, 3),
     (434.04, 6350, 3028.0, 1.50, -2),
     (438.04, 6360, 3018.0, 1.55, -2),
     (440.84, 6350, 3510.5, 1.50, 2),
     (444.84, 6360, 3500.5, 1.55, 2),
     (451.48, 6350, 3993.0, 1.50, -3),
     (455.48, 6360, 3983.0, 1.55, -3),
     (466.40, 6350, 4493.0, 1.50, 3),
     (467.83, 6350, 4993.0, 1.50, -2),
     (471.83, 6360, 4983.0, 1.55, -2),
     (472.23, 6350, 5493.0, 1.50, 2),
     (476.23, 6360, 5483.0, 1.55, 2),
     (484.73, 7100, 425, 1.50, -2),
     (487.34, 7100, 425.0, 1.50, -3),
     (491.34, 7110, 415.0, 1.55, -3),
     (499.67, 7100, 925.0, 1.50, 3),
     (503.67, 7110, 915.0, 1.55, 3),
     (505.48, 7100, 1425.0, 1.50, -2),
     (509.48, 7110, 1415.0, 1.55, -2),
     (517.30, 7100, 1925.0, 1.50, 2),
     (521.30, 7110, 1915.0, 1.55, 2),
     (524.51, 7100, 2425.0, 1.50, -3),
     (528.51, 7110, 2415.0, 1.55, -3),
     (539.00, 7100, 2925.0, 1.50, 3),
     (541.06, 7100, 3425.0, 1.50, -2),
     (545.06, 7110, 3415.0, 1.55, -2),
     (546.75, 7100, 3925.0, 1.50, 2),
     (550.75, 7110, 3915.0, 1.55, 2),
     (559.00, 7100, 4425.0, 1.50, -3),
     (563.00, 7110, 4415.0, 1.55, -3),
     (576.15, 7100, 4925.0, 1.50, 3),
     (577.65, 7100, 5425.0, 1.50, -2),
     (581.43, 7850, 425.0, 1.50, 2),
     (585.43, 7860, 415.0, 1.55, 2),
     (594.69, 7850, 925.0, 1.50, -3),
     (598.69, 7860, 915.0, 1.55, -3),
     (607.29, 7850, 1425.0, 1.50, 3),
     (611.19, 7850, 1500, 1.50, 2),
     (621.17, 7850, 1925.0, 1.50, -2),
     (625.21, 7850, 2425.0, 1.50, 2),
     (634.55, 5350, 3000, 0.18, 0),
     (643.12, 5350, 3000, 0.18, 0),
     (648.12, 5350, 3000, 0.18, 0),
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
        ((2250, 450), 'RICHEST MAN', 0.28, (190, 250)),
        ((2600, 1110), 'JACK MA', 2.65, (190, -170)),
        ((2250, 1405), 'HALF A TRILLION', 12.48, (-350, 250)),
        ((2600, 1870), 'HANGZHOU', 13.70, (190, 250)),
        ((2250, 3834), 'KFC', 41.70, (-350, 250)),
        ((3000, 1925), '1999', 95.86, (190, 250)),
        ((3000, 3425), '$25 MILLION', 128.22, (-350, 250)),
        ((3350, 4368), 'TAOBAO CITY', 145.74, (190, 250)),
        ((3750, 425), 'TAOBAO BEATS EBAY', 157.74, (-350, 250)),
        ((3750, 1925), '$25 BILLION IPO', 187.21, (190, 250)),
        ((4100, 3004), 'NEW YORK', 191.02, (-350, 250)),
        ((3750, 4584), '$500 BILLION', 216.93, (190, 250)),
        ((4525, 1425), 'ANT GROUP', 249.14, (-350, 250)),
        ((4100, 5549), 'HONG KONG', 266.02, (190, -170)),
        ((4500, 2425), '$37 BILLION', 267.43, (-350, 250)),
        ((4850, 3893), 'THE BUND', 290.85, (190, 250)),
        ((5250, 1925), 'IPO SUSPENDED', 339.46, (-350, 250)),
        ((5600, 4390), 'BEIJING', 381.94, (190, 250)),
        ((6350, 976), 'HAINAN', 405.58, (-350, 250)),
        ((6350, 3510), 'RURAL CHINA', 440.84, (190, 250)),
        ((6750, 1425), '$2.8 BILLION FINE', 505.48, (-350, 250)),
        ((6775, 3925), '53% TO 6%', 546.75, (190, 250)),
        ((7500, 925), 'XI JINPING', 594.69, (-350, 250)),
        ((7500, 2925), 'THE THESIS', 639.51, (190, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = []
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = [([(1715, 1134), (1760, 1036), (1565, 730)], 337.10)]  # the Beijing route, Hangzhou -> Shanghai -> Beijing
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [(BEIJING, 45, 30, 337.10, .5)]          # circle on the Beijing pin
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((5433.1, 5238.0), 107.1, 22.3, 389.28, .9),   # "DETAINED?" ("detained" 389.28)
          ((6172.3, 367.2), 96.3, 19.8, 399.55, .9)]   # "CONFIRMED" ("confirmed" 399.55)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((3836.0, 1884.2), (4020.7, 1884.2), 187.21, .5),   # $25 BILLION (drawn at landing; word "twenty-five" 192.92)
              ((4586.0, 2332.5), (4823.4, 2332.5), 267.43, .5),   # $37 BILLION ("thirty-seven" 267.43)
              ((6836.0, 1389.0), (7162.2, 1389.0), 511.61, .5)]   # $2.8 BILLION FINE ("two point eight" 511.61)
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


# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(0.0, 3.0, "THE TEACHER", "HANGZHOU · 1964"),
                 (138.57, 141.57, "THE EMPIRE", "TAOBAO BEATS EBAY"),
                 (263.88, 266.88, "THE LISTING", "$37 BILLION · DAYS AWAY"),
                 (366.23, 369.23, "THE VANISHING", "NOVEMBER 2020 — JANUARY 2021"),
                 (484.73, 487.73, "THE CRACKDOWN", "THE BILL COMES DUE")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 643.12

def screen_overlays(img, t):
    out = img.astype(np.float32)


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
    add(make_paper([('RICHEST MAN IN CHINA', 36), ('TWENTY-ONE MINUTES', 36), ('THEN HE VANISHED', 32)], 600, 400), 2600, 450.0, -2, 0.28)
    add(make_card(IMG["jack_ma_2018"], 420), 2600, 940.0, -2, 2.65)
    add(make_paper([('HALF A TRILLION DOLLARS', 36), ('BUILT FROM A FLAT', 32)], 600, 350), 2600, 1405.0, 2, 12.48)
    add(make_card(IMG["hangzhou"], 420), 2600, 1869.5, -2, 13.70)
    # ---- CH 4 ----
    add(make_paper([('BORN MA YUN', 36), ('10 SEPTEMBER 1964', 32)], 600, 350), 2600, 2334.0, -2, 17.60)
    add(make_paper([('TOUR GUIDE', 36), ('TO PRACTISE ENGLISH', 32)], 600, 350), 2600, 2834.0, 2, 26.98)
    add(make_paper([('FAILED THE EXAM TWICE', 36), ('THIRD TRY', 36)], 600, 350), 2600, 3334.0, -2, 32.49)
    add(make_paper([('KFC: 24 APPLIED', 36), ('23 HIRED · HE WAS NOT', 28)], 600, 350), 2600, 3834.0, 2, 41.70)
    add(make_paper([('HARVARD: 10 TIMES', 36), ('REJECTED 10 TIMES', 32)], 600, 350), 2600, 4334.0, -2, 48.82)
    add(make_paper([('ENGLISH TEACHER', 36), ('GOOD AT TALKING', 32)], 600, 350), 2600, 4834.0, 2, 52.64)
    add(make_paper([('1995 · UNITED STATES', 36), ('THE INVESTOR WAS A CON MAN', 28)], 600, 350), 2600, 5334.0, -2, 63.67)
    # ---- CH 2 ----
    add(make_paper([('HE SAW THE INTERNET', 36), ('BEFORE ALMOST ANYONE', 32)], 600, 350), 3350, 425.0, 2, 75.21)
    add(make_paper([('YELLOW PAGES', 36), ('ENDED IN A FALLING OUT', 28)], 600, 350), 3350, 925.0, -2, 82.54)
    add(make_paper([('SEVENTEEN FRIENDS', 36), ('AROUND A TABLE', 32)], 600, 350), 3350, 1425.0, 2, 93.29)
    add(make_paper([('28 JUNE 1999', 36), ('IN THAT APARTMENT', 32)], 600, 350), 3350, 1925.0, -2, 95.86)
    # ---- CH 4 ----
    add(make_paper([('SIXTY THOUSAND DOLLARS', 36), ('THEIR SAVINGS', 32)], 600, 350), 3350, 2425.0, 2, 101.04)
    add(make_paper([('ALIBABA', 40), ('OPEN SESAME', 32)], 550, 350), 3350, 2925.0, -2, 114.56)
    add(make_paper([('$25 MILLION', 36), ('GOLDMAN · SOFTBANK', 32)], 600, 350), 3350, 3425.0, 2, 128.22)
    add(make_paper([('FIRST PROFIT · 2002', 36)], 550, 350), 3350, 3925.0, -2, 132.95)
    add(make_card(IMG["taobao_city"], 420), 3350, 4368.0, -2, 145.74)
    add(make_paper([('TAOBAO · FREE', 36), ('EBAY CHARGED FEES', 32)], 600, 350), 3350, 4811.0, 2, 146.81)
    add(make_paper([('SHARK IN THE OCEAN', 36), ('CROCODILE IN THE YANGTZE', 28)], 600, 350), 3350, 5311.0, -2, 150.66)
    # ---- CH 2 ----
    add(make_paper([('TAOBAO PASSED EBAY', 36), ('EBAY SHUT ITS CHINA SITE · 2006', 28)], 600, 350), 4100, 425.0, 2, 157.74)
    add(make_paper([('ALIPAY', 40), ('MONEY IN THE MIDDLE', 32)], 550, 350), 4100, 925.0, -2, 171.48)
    add(make_paper([("SINGLES' DAY", 36), ('11 NOVEMBER', 36)], 550, 350), 4100, 1425.0, 2, 181.74)
    add(make_paper([('19 SEPTEMBER 2014', 36), ('$25 BILLION · LARGEST IPO', 28)], 600, 350), 4100, 1925.0, 2, 187.21)
    # ---- CH 5 ----
    add(make_paper([('$231 BILLION', 36), ('FIRST DAY', 36)], 550, 350), 4100, 2425.0, -2, 188.30)
    add(make_card(IMG["nyse"], 340), 4100, 3004.5, -2, 191.02)
    add(make_paper([('$867 MILLION', 36), ('SOLD THAT DAY', 32)], 600, 350), 4100, 3584.0, 2, 202.75)
    add(make_paper([('REJECTED BY KFC', 36), ('RICHEST ON THE PLANET', 32)], 600, 350), 4100, 4084.0, -2, 209.91)
    add(make_paper([('$500 BILLION', 36), ('JANUARY 2018', 32)], 600, 350), 4100, 4584.0, -2, 216.93)
    add(make_paper([('A MAN WITH NOTHING', 36), ('COULD BUILD EVERYTHING', 32)], 600, 350), 4100, 5084.0, 2, 223.67)
    # ---- CH 2 ----
    add(make_paper([('STEP DOWN WITHIN A YEAR', 36), ('PHILANTHROPY', 36)], 600, 350), 4850, 425.0, -2, 232.85)
    add(make_paper([('10 SEPTEMBER 2019', 36), ('HANDED TO DANIEL ZHANG', 28)], 600, 350), 4850, 925.0, 2, 237.29)
    add(make_paper([('ANT GROUP', 40), ('$315 BILLION', 32)], 550, 350), 4850, 1425.0, -2, 249.14)
    add(make_paper([('LENT TO HUNDREDS OF MILLIONS', 32), ('NEVER HAD A BANK LOAN', 28)], 600, 350), 4850, 1925.0, 2, 254.80)
    # ---- CH 5 ----
    add(make_card(IMG["hong_kong_exchange"], 420), 4100, 5549.0, -2, 266.02)
    add(make_paper([('$37 BILLION', 36), ('LARGEST IPO IN HISTORY', 28)], 600, 350), 4850, 2425.0, 2, 267.43)
    add(make_paper([('BIGGER THAN SAUDI ARAMCO', 32)], 600, 350), 4850, 2925.0, -2, 271.87)
    add(make_paper([('THE LISTING WAS DAYS AWAY', 32)], 600, 350), 4850, 3425.0, 2, 279.19)
    add(make_card(IMG["shanghai_bund"], 420), 4850, 3893.0, -2, 290.85)
    add(make_paper([('GOVERNOR YI GANG', 36), ('IN THE AUDIENCE', 32)], 600, 350), 4850, 4361.0, -2, 295.87)
    add(make_paper([('PAWNSHOP MENTALITY', 36), ('ONLY LEND TO THE RICH', 28)], 600, 350), 4850, 4861.0, 2, 309.16)
    add(make_paper([("OLD MAN'S CLUB", 36)], 550, 350), 4850, 5361.0, -2, 316.87)
    # ---- CH 2 ----
    add(make_paper([('AIRPORT, NOT A TRAIN STATION', 32)], 600, 350), 5600, 425.0, 2, 321.87)
    add(make_paper([('BROADCAST LIVE', 36), ('EVERYONE HEARD IT', 32)], 600, 350), 5600, 925.0, -2, 324.96)
    add(make_paper([('2 NOVEMBER', 36), ('SUMMONED TO BEIJING', 32)], 600, 350), 5600, 1425.0, 2, 333.79)
    add(make_paper([('3 NOVEMBER', 36), ('IPO SUSPENDED', 32)], 600, 350), 5600, 1925.0, -2, 339.46)
    # ---- CH 5 ----
    add(make_paper([('TWO DAYS AFTER THE SPEECH', 32), ('ONE DAY AFTER THE SUMMONS', 28)], 600, 350), 5600, 2425.0, 2, 350.16)
    add(make_paper([('LARGEST IPO IN HISTORY', 36), ('DEAD IN A DAY', 32)], 600, 350), 5600, 2925.0, -2, 355.23)
    add(make_paper([('THIRTY-SEVEN BILLION', 36), ('GONE', 36)], 550, 350), 5600, 3425.0, 2, 358.03)
    add(make_paper([('ONCE EVERY THREE DAYS', 36), ('ONCE A WEEK', 36)], 600, 350), 5600, 3925.0, -2, 373.93)
    add(make_card(IMG["great_hall"], 420), 5600, 4390.0, -2, 381.94)
    add(make_paper([('FOUR DAYS IN BEIJING', 36)], 550, 350), 5600, 4855.0, 2, 384.17)
    add(make_paper([('DETAINED? HOUSE ARREST?', 36), ('RUMOURS FILLED THE GAP', 28)], 600, 350), 5600, 5355.0, -2, 387.65)
    # ---- CH 2 ----
    add(make_paper([('NO RELIABLE SOURCE', 36), ('CONFIRMED DETENTION', 32)], 600, 350), 6350, 425.0, 2, 398.62)
    add(make_card(IMG["hainan"], 340), 6350, 976.5, -2, 405.58)
    add(make_paper([('TOLD TO LIE LOW', 36)], 550, 350), 6350, 1528.0, -2, 408.68)
    # ---- CH 5 ----
    add(make_paper([('$859 BILLION TO $586 BILLION', 32)], 600, 350), 6350, 2028.0, 2, 421.71)
    add(make_paper([('$62 BILLION TO $25 BILLION', 32)], 600, 350), 6350, 2528.0, -2, 430.20)
    add(make_paper([('20 JANUARY 2021', 36), ('FIFTY-SECOND VIDEO', 32)], 600, 350), 6350, 3028.0, 2, 434.04)
    add(make_card(IMG["rural_school"], 420), 6350, 3510.5, -2, 440.84)
    add(make_paper([('HE LOOKED SUBDUED', 36)], 550, 350), 6350, 3993.0, -2, 451.48)
    add(make_paper([('SHARES +7% THAT DAY', 36)], 550, 350), 6350, 4493.0, 2, 466.40)
    add(make_paper([('FIFTY SECONDS', 36), ('THAT WAS ALL', 32)], 600, 350), 6350, 4993.0, -2, 467.83)
    add(make_paper([('NO INTERVIEWS', 36), ('NO CONFERENCES', 32)], 600, 350), 6350, 5493.0, 2, 472.23)
    # ---- CH 2 ----
    add(make_paper([('DECEMBER 2020', 36), ('ANTITRUST INVESTIGATION', 28)], 600, 350), 7100, 425.0, -2, 487.34)
    add(make_paper([('GO BACK TO PAYMENTS', 36), ('NOTHING MORE', 32)], 600, 350), 7100, 925.0, 2, 499.67)
    add(make_paper([('10 APRIL 2021', 36), ('$2.8 BILLION FINE', 32)], 600, 350), 7100, 1425.0, -2, 505.48)
    add(make_paper([('LARGEST ANTITRUST FINE', 36), ('IN CHINESE HISTORY', 32)], 600, 350), 7100, 1925.0, 2, 517.30)
    # ---- CH 5 ----
    add(make_paper([('FINANCIAL HOLDING COMPANY', 32), ('STRICTER RULES', 32)], 600, 350), 7100, 2425.0, -2, 524.51)
    add(make_paper([('TAKEN APART', 36), ('PIECE BY PIECE', 32)], 600, 350), 7100, 2925.0, 2, 539.00)
    add(make_paper([('JANUARY 2023', 36), ('GAVE UP CONTROL', 32)], 600, 350), 7100, 3425.0, -2, 541.06)
    add(make_paper([('53% TO 6%', 36), ('VOTING POWER', 32)], 550, 350), 7100, 3925.0, 2, 546.75)
    add(make_paper([('7 JULY 2023', 36), ('$984 MILLION FINE', 32)], 600, 350), 7100, 4425.0, -2, 559.00)
    add(make_paper([('NEVER LISTED AT ALL', 36)], 550, 350), 7100, 4925.0, 2, 576.15)
    add(make_paper([('MARCH 2023', 36), ('BACK IN HANGZHOU', 32)], 600, 350), 7100, 5425.0, -2, 577.65)
    # ---- CH 2 ----
    add(make_paper([('YUNGU SCHOOL', 36)], 550, 350), 7850, 425.0, 2, 581.43)
    add(make_paper([('17 FEBRUARY 2025', 36), ('XI JINPING', 36)], 600, 350), 7850, 925.0, -2, 594.69)
    add(make_paper([("HE SHOOK THE PRESIDENT'S HAND", 32)], 600, 350), 7850, 1425.0, 2, 607.29)
    add(make_paper([('SHARES +6% · +50% IN A MONTH', 32)], 600, 350), 7850, 1925.0, -2, 621.17)
    # ---- CH 5 ----
    add(make_paper([('NOTHING WAS GIVEN BACK', 36)], 550, 350), 7850, 2425.0, 2, 625.21)
    add(make_paper([('YOU ARE ALLOWED TO GET RICH', 32), ('BUT NOT TO FORGET', 32)], 600, 350), 7850, 2925.0, 2, 639.51)
    add(make_card(IMG["jack_ma_stgallen"], 420), 7850, 3390.0, -2, 647.59)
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
