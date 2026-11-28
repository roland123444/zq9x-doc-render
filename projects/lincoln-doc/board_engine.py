"""Lincoln — board engine (adapted from Sun Off's board_engine.py, which was
adapted from Kaz's board_engine.py).

"What REALLY Happened to Abraham Lincoln? They Tried to KIDNAP Him First" —
one continuous camera over one 5000x4100 board world, five chapter regions,
pinned photo/paper cards, typewriter tags, red strings/circles/routes, two
stamps, disclaimer/chapter/thesis/title screen cards, grain + vignette. BGR
frames, CRF 18 master. Renders on GitHub only; never run locally.

ADAPTATION NOTES (Sun Off's rendering machinery kept as-is except where
forced; every change is listed here so the coordinator can audit it):
 1. Paths: IMG paths resolve from this file's own directory (assets/);
    fonts resolve from the SUNOFF_FONTS env var, else ../../fonts, else the
    local doc-engine cache (same as Sun Off).
 2. Film constants: DUR 679.47 (20,384 frames; voice 674.46 + 5.0 disclaimer
    prepend). ALL engine times are FILM times = voice time + 5.0.
    REVEAL_T 661.99 (network reveal at L40 start, voice 656.99 + 5.0).
 3. BLACK AND WHITE — BY CONSTRUCTION (user rule 2026-11-27, measured:
    18 of the 38 source files still carry colour despite ASSETS.md calling
    them B&W — sepia-toned scans included — so NO per-image label is
    trusted). make_card() converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); the sepia branch is
    GONE — there is no flag, parameter or code path that can produce a
    colour photo. build_bg() converts BOTH maps (us_map_1864, dc_map_1865)
    with .convert("L") unconditionally. Red marks/pins/strings/stamps and
    the cream paper stay — red is annotation, not a photo.
 4. build_bg(): the US map is Colton 1865 (3000x2659, aspect 1.13), so the
    brief's 1800x1013 placement would squash it 36% vertically. It is
    pasted at natural aspect, 1500x1330 at (550,380) — no distortion. The
    DC street map (Mitchell 1864) is pasted at natural aspect, 1400x1150
    at (200,2150). Both grayscale (see 3). Region panels: ch2 Paper Press
    cream grid, ch4 charcoal scrapbook, ch5 black coda; ch3 is the DC map
    panel itself. Washington/Richmond pins are estimated off the Colton
    sheet (DC frac 0.810/0.398, Richmond 0.795/0.438) — verify at stills.
    The DC road points (theatre / Soldiers' Home / Campbell Hospital) are
    estimated off the Mitchell sheet — verify at stills.
 5. screen_overlays(): Sun Off's HOUR_CARDs -> five CHAPTER cards
    (THE DEMAND / THE PLOT / THE WAYS TO TAKE HIM / THE PIVOT /
    THE MANHUNT), same dim/flash/roll mechanics. NEW: a DISCLAIMER card
    0.0-5.0 (dim board + centred typewriter disclaimer; camera sits on the
    title area). THESIS reworded ("NOT WITH A GUNSHOT IN A THEATRE." struck
    in red, serif "WITH A KIDNAPPING." + red full stop) with compressed
    timings — the window is only 4.47 s (28.94-33.41). TITLE_GLITCH
    ("THE KIDNAPPING PLOT / THAT TURNED INTO MURDER" — the picked title,
    user 2026-11-27 ~19:03 PST; "ABRAHAM LINCOLN · 1809–1865"), fade to
    black over the last 0.6 s.
 6. draw_overlays(): Sun Off's sun disc is REMOVED (no sun in this film).
    ROUTES are the Washington->Richmond kidnap route and the DC road
    (theatre -> Soldiers' Home -> Campbell Hospital). XMARKS: exactly 2
    ("THREE" on the KILL THREE paper, "GUILTY" on the Mary Surratt
    mini-card) — word-level X, measured off Courier Prime Bold metrics
    with PIL (see BEAT-LIST.md). UNDERLINES: 3 (STOPPED, 7:22,
    7 JULY 1865), same measurement method. SHADOWS is empty; ramp() is
    defined anyway (Sun Off called an undefined ramp() in its shadow loop
    — a latent NameError — fixed here by defining it).
 7. Vintage inserts replace board frames [8893,9427) ("THE EMPTY ROAD")
    and [13453,14044) ("THE NIGHT") at splice; the board renders THROUGH
    those ranges (camera keys glide underneath). Do not leave gaps.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any street number for the Surratt boarding house
(541 H Street in the script is wrong; the card reads "SURRATT BOARDING
HOUSE" only). Tags type at 22 chars/s, fade at t0+7, all return at
REVEAL_T. No child, no blood, no bodies, no gore.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    lincoln_1865="lincoln_1865.jpg", booth="booth.jpg",
    lincoln_young="lincoln_young.jpg", arnold="arnold.jpg",
    olaughlen="olaughlen.jpg", herold="herold.jpg",
    atzerodt="atzerodt.jpg", powell="powell.jpg",
    john_surratt="john_surratt.jpg", surratt_house="surratt_house.jpg",
    mary_surratt="mary_surratt.jpg", booth_diary="booth_diary.jpg",
    fords_theatre="fords_theatre.jpg",
    ford_theatre_interior="ford_theatre_interior.jpg",
    lincoln_inauguration="lincoln_inauguration.jpg",
    campbell_hospital="campbell_hospital.jpg",
    appomattox="appomattox.jpg", mclean_house="mclean_house.jpg",
    seward="seward.jpg", johnson="johnson.jpg", playbill="playbill.jpg",
    fords_box="fords_box.jpg", derringer="derringer.jpg",
    petersen_house="petersen_house.jpg", stanton="stanton.jpg",
    reward_poster="reward_poster.jpg", mudd="mudd.jpg",
    funeral_train="funeral_train.jpg",
    lincoln_funeral_springfield="lincoln_funeral_springfield.jpg",
    garrett_farm="garrett_farm.jpg", booth_capture="booth_capture.jpg",
    hanging_1865="hanging_1865.jpg", trial="trial.jpg",
    lincoln_1865b="lincoln_1865b.jpg").items()}
IMG["us_map"] = os.path.join(BASE, "assets", "us_map_1864.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "dc_map_1865.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 679.47  # 20,384 frames; voice 674.46 + 5.0 disclaimer prepend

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
REVEAL_T = 661.99  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# US map (Colton 1865, 3000x2659): natural aspect 1500x1330 at (550,380).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 550, 380, 1500, 1330
# DC map (Mitchell 1864, 3000x2465): natural aspect 1400x1150 at (200,2150).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 200, 2150, 1400, 1150
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
WASHINGTON = _us_xy(0.810, 0.398)   # estimated off the Colton sheet
RICHMOND = _us_xy(0.795, 0.438)     # estimated off the Colton sheet
THEATRE = _dc_xy(0.46, 0.41)        # Ford's Theatre, 10th St (Mitchell)
SOLDIERS_HOME = _dc_xy(0.44, 0.13)  # north up 7th St to Boundary St
CAMPBELL = _dc_xy(0.60, 0.12)       # Campbell Hospital direction, Boundary St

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
    # US map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # DC map, grayscale, feathered edges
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
# vintage inserts (296.43-314.23, 448.43-468.13) glide slowly underneath them.
K = [(0.0, 1400, 1050, 1.0, 0),
     (5.0, 350, 900, 1.5, -2), (7.39, 350, 1500, 1.5, 2), (12.0, 360, 1490, 1.55, 2),
     (17.42, 2350, 700, 1.5, -2), (20.38, 1750, 940, 1.9, 0), (25.0, 1760, 930, 1.95, 0),
     (38.78, 2350, 1250, 1.5, 1), (44.0, 2360, 1240, 1.55, 1),
     (55.64, 1150, 1800, 1.5, -2), (60.0, 1160, 1790, 1.55, -2),
     (75.97, 2350, 1700, 1.5, 2), (81.0, 2360, 1690, 1.55, 2),
     (90.65, 3050, 650, 1.5, -2), (96.0, 3060, 640, 1.55, -2),
     (105.42, 3060, 640, 1.55, -1),
     (117.54, 3800, 650, 1.4, 1), (122.0, 3810, 640, 1.45, 1),
     (124.28, 3000, 1250, 1.5, -2), (129.0, 3010, 1240, 1.55, -2),
     (134.29, 3700, 1250, 1.5, 2), (139.0, 3710, 1240, 1.55, 2),
     (143.05, 3050, 1720, 1.5, -2), (148.0, 3060, 1710, 1.55, -2),
     (158.56, 3600, 1720, 1.5, 2), (162.16, 4400, 1720, 1.5, 2), (167.0, 4410, 1710, 1.55, 2),
     (175.52, 4250, 1720, 1.5, -1), (181.0, 4260, 1710, 1.55, -1),
     (191.21, 4500, 650, 1.5, 1), (196.0, 4510, 640, 1.55, 1),
     (200.10, 4720, 1720, 1.5, 0), (204.0, 4730, 1710, 1.55, 0),
     (207.06, 900, 2700, 1.2, 0), (212.0, 850, 2620, 1.6, 0), (214.63, 844, 2621, 1.8, 0),
     (221.06, 816, 2300, 1.6, -1), (226.0, 820, 2290, 1.65, -1),
     (237.99, 700, 3650, 1.5, 2), (243.0, 710, 3640, 1.55, 2),
     (253.39, 1300, 3600, 1.5, -2),
     (258.52, 1250, 3650, 1.5, 1), (263.0, 1260, 3640, 1.55, 1),
     (276.87, 900, 3600, 1.5, -2), (282.0, 910, 3590, 1.55, -2),
     (296.44, 450, 3600, 1.5, 1), (302.0, 460, 3590, 1.55, 1),
     (314.66, 450, 3600, 1.5, 1), (318.79, 1550, 3650, 1.5, -2), (324.0, 1560, 3640, 1.55, -2),
     (332.09, 450, 3600, 1.5, -1), (338.0, 460, 3590, 1.55, -1),
     (347.79, 1100, 3620, 1.5, 2), (353.0, 1110, 3610, 1.55, 2),
     (361.97, 2150, 2400, 1.5, -2), (367.0, 2160, 2390, 1.55, -2),
     (370.47, 2900, 2400, 1.5, 1), (375.0, 2910, 2390, 1.55, 1),
     (379.77, 2150, 2950, 1.5, -2), (385.0, 2160, 2940, 1.55, -2),
     (396.49, 2950, 2950, 1.5, 1), (402.0, 2960, 2940, 1.55, 1),
     (412.86, 2100, 3400, 1.5, -2), (418.0, 2110, 3390, 1.55, -2),
     (419.56, 2500, 3400, 1.5, 2), (424.0, 2510, 3390, 1.55, 2),
     (430.68, 3000, 3400, 1.5, -1), (436.0, 3010, 3390, 1.55, -1),
     (448.45, 2100, 3850, 1.5, 2), (454.95, 2750, 3850, 1.5, -2), (460.0, 2760, 3840, 1.55, -2),
     (468.50, 3100, 3700, 1.5, 1), (474.0, 3110, 3690, 1.55, 1),
     (485.79, 2450, 3850, 1.5, -2), (491.0, 2460, 3840, 1.55, -2),
     (505.34, 1850, 3400, 1.5, 1), (510.0, 1860, 3390, 1.55, 1),
     (517.46, 2950, 2950, 1.6, 0),
     (520.42, 2500, 2400, 1.5, -2), (526.0, 2510, 2390, 1.55, -2),
     (533.87, 2150, 3350, 1.5, 2), (539.0, 2160, 3340, 1.55, 2),
     (542.16, 3100, 3700, 1.5, -1), (548.0, 3110, 3690, 1.55, -1),
     (554.94, 3750, 2450, 1.5, -2), (560.0, 3760, 2440, 1.55, -2),
     (561.37, 4350, 2450, 1.5, 1), (566.0, 4360, 2440, 1.55, 1),
     (569.68, 3750, 2950, 1.5, -2), (575.0, 3760, 2940, 1.55, -2),
     (586.37, 3750, 3450, 1.5, 1), (591.23, 4400, 3450, 1.5, -1), (596.0, 4410, 3440, 1.55, -1),
     (606.87, 3750, 3820, 1.5, -2), (612.0, 3760, 3810, 1.55, -2),
     (616.30, 4400, 3450, 1.6, 0), (620.0, 4410, 3440, 1.6, 0),
     (629.04, 3700, 2950, 1.5, 2), (634.0, 3710, 2940, 1.55, 2),
     (639.75, 4650, 2500, 1.5, -1), (644.0, 4660, 2490, 1.55, -1),
     (646.99, 3800, 3500, 1.5, 1), (652.0, 3810, 3490, 1.55, 1),
     (659.11, 4450, 3800, 1.5, -2),
     (661.99, 2500, 2050, 0.26, 0), (668.0, 2500, 2050, 0.26, 0),
     (674.47, 2500, 2050, 0.26, 0), (DUR, 2500, 2050, 0.26, 0)]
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
TAGS = [((350, 900), "ABRAHAM LINCOLN", 18.17, (-260, -320)),
        (WASHINGTON, "WASHINGTON", 7.87, (40, 40)),
        (RICHMOND, "RICHMOND", 20.38, (40, 40)),
        ((2350, 1250), "THE PRISONER EXCHANGE", 44.05, (-350, 250)),
        ((3050, 650), "JOHN WILKES BOOTH", 97.29, (-260, -320)),
        ((3050, 650), "A SMALL PRIVATE ARMY", 110.58, (-260, -320)),
        ((3800, 650), "THE SIX MEN", 118.07, (-260, -320)),
        ((3050, 1720), "SURRATT BOARDING HOUSE", 144.11, (-350, 250)),
        ((3550, 1720), "MARY SURRATT", 145.99, (40, 40)),
        ((4250, 1720), "SURRATT — 1870", 187.53, (-300, -320)),
        ((4500, 650), "BOOTH'S LETTER — 25 NOV 1864", 195.81, (-350, 250)),
        (SOLDIERS_HOME, "THE SOLDIERS' HOME ROAD", 222.59, (40, 40)),
        (CAMPBELL, "CAMPBELL HOSPITAL", 265.57, (40, 40)),
        ((450, 3600), "THE ROAD WAS EMPTY", 307.20, (-300, -320)),
        ((450, 3600), "SOME OF THE MEN WALKED AWAY", 332.69, (-350, 250)),
        ((1100, 3620), "ARNOLD'S LETTER — READ AT THE TRIAL", 354.42, (-350, 250)),
        ((2150, 2400), "APPOMATTOX", 371.81, (40, 40)),
        ((2150, 2950), "THE LAST SPEECH", 394.41, (-300, -320)),
        ((2950, 2950), "KILL THREE MEN", 406.23, (-300, -320)),
        ((2450, 3850), "SEWARD SURVIVED", 500.78, (-300, -320)),
        ((2950, 2950), "ONLY ONE DIED", 518.60, (-300, -320)),
        ((2150, 3350), "STANTON RAN THE GOVERNMENT", 534.60, (-300, -320)),
        ((3100, 3700), "CROWDS GATHERED OUTSIDE", 542.16, (-350, 250)),
        ((3750, 2950), "THE FUNERAL TRAIN", 573.47, (-350, 250)),
        ((3700, 3800), "MARY SURRATT — FIRST WOMAN EXECUTED", 625.14, (-350, 250)),
        ((4650, 2500), "STILL ARGUED ABOUT", 630.80, (-300, -320))]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — Booth to each of the
# six men, one string per name as it is spoken in L09.
LINES = [((3050, 650), (3000, 1250), 124.28, .7, "string"),   # Arnold
         ((3050, 650), (3350, 1250), 125.17, .7, "string"),   # O'Laughlen
         ((3050, 650), (4720, 1250), 128.03, .7, "string"),   # John Surratt
         ((3050, 650), (4400, 1250), 131.20, .7, "string"),   # Powell
         ((3050, 650), (3700, 1250), 134.29, .7, "string"),   # Herold
         ((3050, 650), (4050, 1250), 138.50, .7, "string")]   # Atzerodt
# routes: (points, t0) — red dashed paths, drawn progressively after t0
ROUTES = [([WASHINGTON, (1730, 935), RICHMOND], 20.38),        # kidnap route to Richmond
          ([THEATRE, (830, 2460), SOLDIERS_HOME, (920, 2290), CAMPBELL], 207.06)]  # DC road
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur)
ELLS = [(RICHMOND, 45, 30, 20.88, .5),          # circle on Richmond
        (THEATRE, 40, 40, 214.63, .5)]          # circle on Ford's Theatre ("box")
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL (see
# BEAT-LIST.md). Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((2865.9, 2760.2), 70.0, 21.8, 517.46, .9),   # "THREE" ("only" 512.46+5)
          ((4548.0, 2478.0), 82.0, 22.0, 629.80, .9)]   # "GUILTY" ("guilt" 624.13+5)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((1269.0, 1736.0), (1437.0, 1736.0), 56.31, .5),   # STOPPED ("stopped")
              ((2261.0, 2304.4), (2395.3, 2304.4), 521.97, .5),  # 7:22 ("seven")
              ((4186.0, 3454.0), (4449.8, 3454.0), 614.08, .5)]  # 7 JULY 1865 ("seventh")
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

DISCLAIMER_T0, DISCLAIMER_T1 = 0.0, 5.0
DISCLAIMER_TEXT = ("DISCLAIMER — This documentary presents the events of 1864–1865 and the "
                   "disputed claims around them unfiltered, as reported in the historical "
                   "record, including contested theories. Viewer discretion is advised.")
# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Sun Off's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(5.0, 8.0, "THE DEMAND", "THE PRISONER EXCHANGE"),
                 (90.65, 93.65, "THE PLOT", "BOOTH AND HIS SIX MEN"),
                 (207.06, 210.06, "THE WAYS TO TAKE HIM", "THREE PLANS, ONE ROAD"),
                 (361.97, 364.97, "THE PIVOT", "FROM KIDNAPPING TO MURDER"),
                 (554.94, 557.94, "THE MANHUNT", "TWELVE DAYS")]
THESIS_T0, THESIS_T1 = 28.94, 33.41
TITLE_T = 674.47

def screen_overlays(img, t):
    out = img.astype(np.float32)
    # disclaimer: dim board + centred typewriter disclaimer, 0.0-5.0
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
    # Window is only 4.47 s, so timings are compressed vs Sun Off.
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "NOT WITH A GUNSHOT IN A THEATRE."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "WITH A KIDNAPPING"
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-678.87)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "THE KIDNAPPING PLOT", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "THAT TURNED INTO MURDER", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "ABRAHAM LINCOLN · 1809–1865", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- CH 1 THE DEMAND: Map Board (US 1864 map at 550,380 size 1500x1330) ----
    add(make_card(IMG["lincoln_1865"], 380), 350, 900, -3, 5.00)
    add(make_card(IMG["booth"], 320), 350, 1500, 2, 7.39)
    add(make_paper([("THE DEMAND", 36), ("", 18), ("TAKE LINCOLN", 44),
                    ("TO RICHMOND", 44), ("FREE THE PRISONERS", 30)], 600, 480), 2350, 750, -2, 17.42)
    add(make_paper([("TENS OF THOUSANDS", 40), ("IN THE PRISONS", 40),
                    ("MAN FOR MAN", 40)], 600, 420), 2350, 1250, 2, 38.78)
    add(make_paper([("THE EXCHANGE WAS STOPPED", 40)], 650, 300), 1150, 1800, -2, 55.64)
    add(make_card(IMG["lincoln_young"], 300), 2350, 1700, 3, 75.97)
    # ---- CH 2 THE PLOT: Paper Press ----
    add(make_card(IMG["booth"], 500), 3050, 650, -4, 90.65)  # reuse, larger
    add(make_paper([("THE SIX MEN", 44), ("", 18), ("ARNOLD - O'LAUGHLEN", 28),
                    ("JOHN SURRATT", 28), ("POWELL - HEROLD", 28),
                    ("ATZERODT", 28)], 600, 500), 3800, 650, 3, 117.54)
    add(make_card(IMG["arnold"], 260), 3000, 1250, -3, 124.28)
    add(make_card(IMG["olaughlen"], 240), 3350, 1250, 2, 125.17)
    add(make_card(IMG["john_surratt"], 260), 4720, 1250, 2, 128.03)
    add(make_card(IMG["powell"], 260), 4400, 1250, -3, 131.20)
    add(make_card(IMG["herold"], 260), 3700, 1250, -2, 134.29)
    add(make_card(IMG["atzerodt"], 260), 4050, 1250, 3, 138.50)
    add(make_card(IMG["surratt_house"], 520, crop=(0, 0, 3000, 1450)), 3050, 1720, -2, 143.05)
    add(make_card(IMG["mary_surratt"], 270), 3550, 1720, 3, 145.99)
    add(make_card(IMG["fords_theatre"], 420), 4400, 1720, 2, 162.16)  # reuse, L11
    add(make_paper([("IT IS TO KIDNAP", 36), ("PRESIDENT LINCOLN,", 36),
                    ("AND CARRY HIM OFF", 36), ("TO RICHMOND!", 36)], 600, 420), 4250, 1720, -2, 175.52)
    add(make_paper([("MY LOVE IS FOR", 36), ("THE SOUTH ALONE...", 36), ("", 18),
                    ("BOOTH'S LETTER", 28), ("25 NOV 1864", 28)], 550, 450), 4500, 650, -2, 191.21)
    add(make_card(IMG["booth_diary"], 330), 4720, 1720, 2, 200.10)
    # ---- CH 3 THE WAYS: Map Board 2 (DC 1865 map at 200,2150 size 1400x1150) ----
    add(make_card(IMG["fords_theatre"], 420), 400, 3600, -3, 207.06)
    add(make_paper([("THREE WAYS TO TAKE HIM", 32), ("", 18),
                    ("1. THE THEATRE BOX", 30), ("2. THE SOLDIERS' HOME ROAD", 30),
                    ("3. THE HOSPITAL ROAD", 30)], 550, 420), 1400, 3600, 2, 207.06)
    add(make_card(IMG["ford_theatre_interior"], 420), 950, 3550, -2, 214.63)
    add(make_card(IMG["lincoln_inauguration"], 480, crop=(1000, 300, 1800, 1500)), 700, 3650, 3, 237.99)
    add(make_paper([("4 MARCH 1865", 44), ("CLOSE ENOUGH", 36),
                    ("TO TOUCH HIM", 36)], 550, 350), 1300, 3600, -2, 238.13)
    add(make_card(IMG["campbell_hospital"], 450), 1250, 3650, 2, 258.52)
    add(make_paper([("17 MARCH 1865", 44), ("THE ROAD", 36), ("THE CARRIAGE", 36),
                    ("THE HANDCUFFS", 36)], 550, 420), 900, 3600, -3, 276.87)
    add(make_paper([("THE NATIONAL HOTEL", 36), ("", 18),
                    ("BOOTH LIVED HERE", 28)], 500, 300), 450, 3600, 2, 296.44)
    add(make_paper([("A JOB FOR AN ARMY,", 36), ("NOT FOR SIX MEN", 36)], 600, 350), 1100, 3620, -2, 347.79)
    add(make_card(IMG["booth"], 300), 1550, 3650, -2, 318.79)  # reuse, L20
    add(make_card(IMG["arnold"], 240), 1550, 3650, 3, 347.79)  # reuse, small
    # ---- CH 4 THE NIGHT: Scrapbook Dossier ----
    add(make_card(IMG["appomattox"], 550), 2150, 2400, -3, 361.97)
    add(make_card(IMG["mclean_house"], 420), 2900, 2400, 2, 370.47)
    add(make_paper([("11 APRIL 1865", 44), ("THE LAST SPEECH", 36)], 550, 350), 2150, 2950, -2, 379.77)
    add(make_paper([("KILL THREE MEN", 40), ("LINCOLN", 40), ("SEWARD", 40),
                    ("JOHNSON", 40), ("ONE NIGHT", 40), ("ONE HOUR", 40)], 600, 500), 2950, 2950, 2, 396.49)
    add(make_card(IMG["seward"], 280), 2100, 3400, -3, 412.86)
    add(make_card(IMG["johnson"], 280), 2500, 3400, 2, 419.56)
    add(make_card(IMG["playbill"], 380, crop=(0, 0, 1046, 1400)), 3000, 3400, -2, 430.68)
    add(make_card(IMG["fords_box"], 450), 2100, 3850, 3, 433.19)
    add(make_card(IMG["derringer"], 320), 2750, 3850, -2, 454.95)
    add(make_card(IMG["petersen_house"], 340, crop=(0, 0, 2550, 4204)), 3100, 3700, 2, 468.50)
    add(make_card(IMG["seward"], 260), 2450, 3850, -3, 485.79)  # reuse, L30
    add(make_paper([("SEWARD SURVIVED", 36), ("THE COLLAR TURNED", 36),
                    ("THE BLADE ASIDE", 36)], 550, 350), 2550, 3000, 2, 485.79)
    add(make_card(IMG["atzerodt"], 250), 3300, 3500, -2, 505.82)  # reuse, L31
    add(make_card(IMG["johnson"], 260), 1850, 3400, 3, 513.80)  # reuse, L31
    add(make_paper([("7:22 A.M.", 56), ("15 APRIL 1865", 40),
                    ("AGED 56", 40)], 550, 400), 2500, 2400, -2, 520.42)
    add(make_card(IMG["stanton"], 380), 2150, 3350, 2, 533.87)
    # ---- CH 5 MANHUNT + TRIAL: Digital Coda ----
    add(make_card(IMG["reward_poster"], 420, crop=(0, 550, 1560, 1400)), 3750, 2450, -3, 554.94)
    add(make_card(IMG["mudd"], 280), 4350, 2450, 2, 561.37)
    add(make_card(IMG["funeral_train"], 500), 3750, 2950, -2, 569.68)
    add(make_card(IMG["lincoln_funeral_springfield"], 420), 4400, 2950, 3, 574.20)
    add(make_card(IMG["garrett_farm"], 500, crop=(0, 0, 1536, 1069)), 3750, 3450, -3, 586.37)
    add(make_card(IMG["booth_capture"], 450, crop=(0, 1850, 2749, 4000)), 4400, 3450, 2, 591.23)
    add(make_paper([("TWELVE DAYS", 40), ("26 APRIL 1865", 40)], 500, 300), 4400, 3820, -2, 586.37)
    add(make_card(IMG["hanging_1865"], 550, crop=(900, 550, 2300, 1750)), 3700, 3800, 3, 606.87)
    add(make_paper([("FOUR HANGED", 40), ("7 JULY 1865", 40)], 500, 300), 4400, 3450, -2, 606.87)
    add(make_card(IMG["john_surratt"], 300), 3700, 2950, 2, 629.04)  # reuse, L38
    add(make_paper([("JOHN SURRATT", 36), ("FLED", 28), ("TRIED 1867", 28),
                    ("JURY COULD NOT AGREE", 28), ("WALKED FREE", 28)], 600, 500), 4350, 3000, -3, 629.04)
    add(make_paper([("MARY SURRATT", 40), ("GUILTY", 40)], 420, 300), 4650, 2500, 2, 629.13)
    add(make_card(IMG["trial"], 500), 3800, 3500, -2, 646.99)
    add(make_paper([("THE OTHERS", 36), ("LIFE IN PRISON", 32), ("SIX YEARS", 32),
                    ("PARDONED 1869", 32)], 600, 450), 4450, 3800, 3, 646.99)
    add(make_card(IMG["lincoln_1865b"], 340), 4650, 3400, -2, 663.40)
    # two stamps only, in the whole film
    return [(make_stamp("FAILED"), (450, 3600), -12, 311.0),
            (make_stamp("HANGED"), (4400, 3450), -12, 616.30)]

SHAKE_TIMES = (311.0, 616.30)  # stamp slams (shake 0.35 s, RGB split 0.2 s)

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
        for (stamp, c, rot, t0) in stamps:
            if t > t0:
                u = (t-t0)/.2; sc = 1.6 - .6*backout(u, 2.2)
                sd = dict(img=stamp, c=c, rot=rot)
                blend(frame, stamp, card_M(sd, C, sc))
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
