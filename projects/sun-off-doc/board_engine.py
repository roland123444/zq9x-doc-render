"""Sun Off — board engine (adapted from Kaz's board_engine.py).

"What If the Sun Turned Off for One Day?" — one continuous camera over one
5000x4100 board world, five hour-chapter regions, pinned photo/paper cards,
typewriter tags, red strings/circles/routes, two stamps, hour/thesis/title
screen cards, grain + vignette. BGR frames, CRF 18 master. Renders on GitHub
only (render-kaz.yml); never run locally.

ADAPTATION NOTES (Kaz's rendering machinery kept as-is except where forced;
every change is listed here so the coordinator can audit it):
 1. Paths: Kaz hardcoded local attachment paths and system font paths —
    neither exists on GitHub runners. IMG paths resolve from this file's own
    directory (assets/ + world_map_sepia.png); fonts resolve from the
    SUNOFF_FONTS env var, else ../../fonts, else the local doc-engine cache.
 2. Palette: Kaz's board background colour -> Sun Off near-black BOARD
    #0B0D10 (BGR 16,13,11); paper (228,218,196) -> PAPER (239,230,207);
    ink (40,36,32) -> INK (26,23,18). RED stays (208,49,45).
 3. build_bg(): Kaz grayscaled the map and re-tinted it in his own colour.
    Sun Off's map is already sepia (make_map.py), so the map is pasted IN
    COLOUR with feathered edges. Region panels for the five hour-chapters
    (paper press / charcoal scrapbook / chalk board / digital coda).
 4. make_card(): new sepia=True grade (desaturate + warm sepia matrix).
    Kaz's gray= (pure B&W) is kept as an option but unused; colour photos
    are never shown ungraded.
 5. build() returns STAMPS, a list of (stamp_img, centre, rot, t0) — Kaz
    had exactly one stamp at one hardcoded time/place. Sun Off has TWO
    ("NOT THE MOON", "NOT THE SUN"). render() loops over them; the shake
    list and the RGB-split window are per-stamp now. The gunshot white-flash
    block is removed (flashes live in the vintage inserts, not the board).
 6. draw_overlays(): Kaz had ONE hardcoded ROUTE (t>60.4) and ONE hardcoded
    headline underline. Sun Off has ROUTES [(points, t0)], UNDERLINES
    [(p1, p2, t0, dur)], XMARKS [(centre, hw, hh, t0, dur)] (endpoint-
    growing red X, never dashes), SHADOWS [(map rect, t0)] (whole-planet
    darkening) and a sun disc drawn at the light-path start. Tag return time
    85.3 -> REVEAL_T = 610.0 (network reveal at the twist).
 7. screen_overlays(): Kaz's YEAR_CARD -> five HOUR_CARD windows (data list),
    THESIS window reworded for the twist, TITLE_GLITCH reworded for the end
    title. Same dim/flash/roll mechanics.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour photos,
music beds. Tags type at 22 chars/s, fade at t0+7, all return at REVEAL_T.
"""
import numpy as np, cv2, math, sys, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    bedroom_dark="i_bedroom_dark.jpg", sunset_street="i_sunset_street.jpg",
    starry_sky="i_starry_sky.jpg", desert_night="i_desert_night.jpg",
    dark_house="i_dark_house.jpg", traffic_jam="i_traffic_jam.jpg",
    plane_landing="i_plane_landing.jpg", control_tower="i_control_tower.jpg",
    phone_map="i_phone_map.jpg", dark_city="i_dark_city.jpg",
    tower_blocks="i_tower_blocks.jpg", power_station="i_power_station.jpg",
    blackout="i_blackout.jpg", frost_car="i_frost_car.jpg",
    dark_forest="i_dark_forest.jpg", closed_shops="i_closed_shops.jpg",
    frost_window="i_frost_window.jpg", empty_street="i_empty_street.jpg",
    empty_shop="i_empty_shop.jpg", radio_studio="i_radio_studio.jpg",
    sun_return="i_sun_return.jpg", sunny_sky="i_sunny_sky.jpg").items()}
IMG["map"] = os.path.join(BASE, "world_map_sepia.png")  # made on GitHub by make_map.py

W, H, FPS = 1920, 1080, 30
DUR = 649.8  # 19,494 frames; last word ends 649.17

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
REVEAL_T = 610.0  # network reveal: every tag returns (twist, L106)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- sepia world map placement (must match make_map.py) ----------
# make_map.py renders the doc-engine basemap at 1920x1080 with cam
# (lon 0, lat 12, s 5.46); this block maps that PNG onto the board.
MAP_PNG_W, MAP_PNG_H = 1920, 1080
MAP_X0, MAP_Y0, MAP_W, MAP_H = 500, 350, 1800, 1013
MAP_CLON, MAP_CLAT, MAP_S = 0, 12, 5.46
MAP_COS = math.cos(math.radians(12.5))  # doc-engine relief.json cos_lat
def map_xy(lon, lat):
    px = (lon - MAP_CLON) * MAP_COS * MAP_S + MAP_PNG_W / 2
    py = (MAP_CLAT - lat) * MAP_S + MAP_PNG_H / 2
    return (MAP_X0 + px * MAP_W / MAP_PNG_W, MAP_Y0 + py * MAP_H / MAP_PNG_H)

LONDON = map_xy(-0.13, 51.5)
NEW_YORK = map_xy(-74.0, 40.7)
TOKYO = map_xy(139.7, 35.7)
SYDNEY = map_xy(151.2, -33.9)
ATLANTIC = map_xy(-30.0, 0.0)   # high tide pin 1
PACIFIC = map_xy(150.0, 0.0)    # high tide pin 2
SUN_POS = (2150, 480)           # sun disc: above the map, top right
EARTH_POS = (1250, 918)         # light-path route end (mid-Atlantic)

# ---------- background world ----------
rng = np.random.default_rng(1)
def build_bg():
    bg = np.zeros((WH, WW, 3), np.float32) + np.array(BOARD_BGR, np.float32)
    n = cv2.resize(rng.random((WH//40, WW//40)).astype(np.float32), (WW, WH), interpolation=cv2.INTER_CUBIC)
    bg += (n[..., None] - .5) * 14
    # sepia world map, pasted IN COLOUR (already graded by make_map.py)
    m = cv2.imread(IMG["map"])
    m = cv2.resize(m, (MAP_W, MAP_H), interpolation=cv2.INTER_CUBIC)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_Y0:MAP_Y0+m.shape[0], MAP_X0:MAP_X0+m.shape[1]]
    bg[MAP_Y0:MAP_Y0+m.shape[0], MAP_X0:MAP_X0+m.shape[1]] = reg * (1 - f) + m.astype(np.float32) * f
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    # ---- hour-chapter region panels (BGR) ----
    # HOUR 1 Paper Press: cream grid paper
    cv2.rectangle(bg, (2550, 200), (4850, 1800), (207, 230, 239), -1)
    for gy in range(252, 1800, 52):
        cv2.line(bg, (2550, gy), (4850, gy), (176, 196, 205), 2)
    cv2.rectangle(bg, (2550, 200), (4850, 1800), (140, 160, 170), 4)
    # HOUR 6 Scrapbook Dossier: charcoal board
    cv2.rectangle(bg, (200, 2100), (1600, 4000), (36, 32, 30), -1)
    cv2.rectangle(bg, (200, 2100), (1600, 4000), (70, 66, 62), 3)
    # HOUR 18 Chalk Case Board: ink-black board + white tape corners
    cv2.rectangle(bg, (1800, 2100), (3300, 4000), (12, 12, 10), -1)
    cv2.rectangle(bg, (1800, 2100), (3300, 4000), (60, 60, 58), 3)
    for (tx, ty) in ((1800, 2100), (3220, 2100), (1800, 3920), (3220, 3920)):
        cv2.rectangle(bg, (tx, ty), (tx + 80, ty + 80), (228, 235, 235), -1)
    # HOUR 24 Digital Coda: black board + thin cream rules
    cv2.rectangle(bg, (3500, 2100), (4850, 4000), (10, 10, 8), -1)
    cv2.rectangle(bg, (3500, 2100), (4850, 4000), (50, 50, 48), 3)
    for ry in (2300, 3050, 3800):
        cv2.line(bg, (3550, ry), (4800, ry), (214, 234, 240), 2)
    return bg

# ---------- cards ----------
_SEPIA_M = np.array([[0.393, 0.769, 0.189],
                     [0.349, 0.686, 0.168],
                     [0.272, 0.534, 0.131]], np.float32)
def make_card(path, wworld, border=14, crop=None, gray=False, sepia=True):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    if gray: im = im.convert("L").convert("RGB")
    elif sepia:
        a = np.asarray(im).astype(np.float32)
        a = np.clip(a @ _SEPIA_M.T, 0, 255).astype(np.uint8)
        im = Image.fromarray(a)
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
# vintage inserts (21.0-33.6, 589.0-599.7) glide slowly underneath them.
K = [(0.0, 600, 1650, 1.35, -2), (10.0, 610, 1640, 1.58, -2),
     (15.14, 1700, 1650, 1.5, 2), (21.0, 1700, 1650, 1.5, 2), (33.6, 1250, 1650, 1.45, 1),
     (33.91, 1150, 1650, 1.5, 1), (44.3, 1160, 1640, 1.55, 1),
     (56.03, 1800, 1250, 1.5, -1), (64.0, 1810, 1240, 1.56, -1),
     (69.27, 1700, 800, 0.95, 0), (74.0, 1650, 820, 1.0, 0),
     (79.56, 1500, 900, 0.9, 0), (85.0, 1520, 890, 0.95, 0),
     (90.85, 2250, 1650, 1.5, -2), (96.0, 2260, 1640, 1.56, -2),
     (98.5, 1400, 1200, 0.9, 0),
     (101.49, 700, 850, 1.55, 1), (107.0, 710, 840, 1.6, 1),
     (114.11, 1700, 1650, 1.5, 2), (124.0, 1710, 1640, 1.55, 2),
     (131.38, 2900, 600, 1.5, -2), (142.0, 2910, 590, 1.56, -2),
     (152.97, 3700, 600, 1.5, 1), (160.0, 3710, 590, 1.55, 1),
     (166.36, 4500, 600, 1.5, 1), (172.0, 4510, 590, 1.55, 1),
     (174.0, 3700, 900, 0.8, 0),
     (175.92, 2900, 1250, 1.5, -2), (186.0, 2910, 1240, 1.56, -2),
     (192.89, 3700, 1250, 1.5, 1), (199.0, 3710, 1240, 1.55, 1),
     (205.53, 4500, 1250, 1.5, -1), (211.0, 4510, 1240, 1.55, -1),
     (214.0, 3700, 1500, 0.8, 0),
     (217.2, 2900, 1750, 1.5, 2), (223.0, 2910, 1740, 1.55, 2),
     (229.06, 3700, 1750, 1.5, 2), (235.0, 3710, 1740, 1.55, 2),
     (238.0, 2500, 1300, 0.7, 0),
     (241.0, 1500, 900, 0.9, 0), (245.0, 1520, 890, 0.95, 0),
     (247.5, 3000, 1300, 0.7, 0),
     (249.19, 4500, 1750, 1.5, -1), (255.0, 4510, 1740, 1.55, -1),
     (257.0, 2500, 2000, 0.5, 0),
     (259.14, 550, 2350, 1.5, -2), (268.0, 560, 2340, 1.55, -2),
     (276.2, 1300, 2850, 1.5, 1), (283.0, 1310, 2840, 1.55, 1),
     (289.68, 1300, 2350, 1.5, 1), (295.0, 1310, 2340, 1.55, 1),
     (302.4, 550, 2850, 1.5, -1), (315.0, 560, 2840, 1.55, -1), (325.0, 570, 2830, 1.62, -1),
     (334.7, 550, 3350, 1.5, 2), (342.0, 560, 3340, 1.55, 2),
     (349.94, 1300, 3350, 1.5, -2), (358.0, 1310, 3340, 1.55, -2),
     (368.55, 550, 3800, 1.5, -1), (378.0, 560, 3790, 1.55, -1),
     (388.18, 1300, 3800, 1.5, 1), (394.0, 1310, 3790, 1.55, 1),
     (396.5, 1700, 3000, 0.8, 0),
     (398.82, 2150, 2350, 1.4, 0), (404.0, 2160, 2340, 1.45, 0),
     (409.38, 2150, 2350, 1.5, -2), (415.0, 2160, 2340, 1.55, -2),
     (421.62, 2950, 2350, 1.5, 1), (430.0, 2960, 2340, 1.55, 1),
     (440.64, 2150, 2850, 1.5, -1), (447.0, 2160, 2840, 1.55, -1),
     (453.9, 2950, 2850, 1.5, 1), (460.0, 2960, 2840, 1.55, 1),
     (467.03, 2150, 3350, 1.5, -2), (473.0, 2160, 3340, 1.55, -2),
     (479.15, 2950, 3350, 1.5, 1), (486.0, 2960, 3340, 1.55, 1),
     (498.18, 2150, 3800, 1.5, -1), (505.0, 2160, 3790, 1.55, -1),
     (511.47, 2950, 3800, 1.5, 1), (518.0, 2960, 3790, 1.55, 1),
     (523.61, 2150, 3800, 1.5, -1), (531.0, 2160, 3790, 1.55, -1),
     (538.78, 3700, 2400, 1.5, -1), (548.0, 3710, 2390, 1.55, -1),
     (556.5, 4500, 2400, 1.5, 1), (565.0, 4510, 2390, 1.55, 1),
     (573.2, 3700, 3100, 1.5, 1), (578.0, 3710, 3090, 1.55, 1),
     (584.69, 4500, 3100, 1.5, -2), (589.0, 4510, 3090, 1.55, -2),
     (599.7, 1500, 900, 0.85, 0),
     (600.07, 1500, 900, 0.85, 0), (606.0, 1520, 890, 0.9, 0),
     (610.0, 2500, 1500, 0.45, 0), (616.0, 3300, 2600, 0.5, 0), (622.0, 4100, 3750, 0.7, 0),
     (622.31, 4100, 3750, 0.75, 0), (630.0, 4110, 3740, 1.55, 1),
     (639.15, 4100, 3750, 1.45, 0), (DUR, 2500, 2050, 0.5, 0)]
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
TAGS = [((600, 1650), "HOUR 0 - NOON, BUT MIDNIGHT", 0.28, (-260, -320)),
        (SUN_POS, "THE SUN", 69.27, (40, -60)),
        (EARTH_POS, "EARTH", 70.13, (30, 40)),
        ((1700, 680), "LIGHT IN TRANSIT", 71.96, (-140, -80)),
        (LONDON, "LONDON", 79.56, (40, 40)),
        (NEW_YORK, "NEW YORK", 80.50, (40, 40)),
        (TOKYO, "TOKYO", 81.42, (40, 40)),
        (SYDNEY, "SYDNEY", 82.76, (40, 40)),
        ((2900, 600), "HOUR 1 - THE FIRST HOUR", 131.38, (-260, -320)),
        ((3700, 1250), "PILOTS LAND IN DARKNESS EVERY NIGHT", 194.62, (-350, 250)),
        ((4500, 1250), "ORDER - AIR TRAFFIC CONTROL", 211.66, (-300, -320)),
        (ATLANTIC, "HIGH TIDE", 241.00, (30, -70)),
        (PACIFIC, "HIGH TIDE", 242.20, (30, 40)),
        ((1500, 500), "THE MOON", 242.91, (0, -120)),
        ((550, 2350), "HOUR 6 - THE GRID BREAKS", 259.14, (-260, -320)),
        ((1300, 3350), "THEY LIVE ON STORED FOOD", 351.47, (-350, 250)),
        ((2150, 2350), "HOUR 18 - THE LONGEST NIGHT", 409.38, (-260, -320)),
        ((2150, 2850), "BELOW FREEZING TAKES ABOUT A WEEK", 445.16, (-350, 250)),
        ((2950, 3350), "THE SUN NEVER WENT OUT", 487.05, (-350, 250)),
        ((2950, 3800), "RADIO - 18 HOURS ON AIR", 511.47, (-300, -320)),
        ((3700, 2400), "HOUR 24 - THE RETURN", 538.78, (-260, -320)),
        ((4500, 3100), "7.5 MINUTES MAX - A REAL ECLIPSE IS NARROW", 585.77, (-350, 250)),
        ((1400, 850), "THE WHOLE PLANET - DARK FOR A DAY", 600.07, (-380, -40)),
        ((1800, 950), "ONE REAL ECLIPSE PATH", 612.73, (-200, 60))]
# lines: A, B, t0, dur, kind (red strings, draw A->B)
LINES = [(LONDON, NEW_YORK, 82.10, .7, "string"),
         (NEW_YORK, TOKYO, 82.96, .7, "string"),
         (TOKYO, SYDNEY, 83.94, .7, "string"),
         (ATLANTIC, PACIFIC, 243.53, .7, "string")]
# routes: (points, t0) — red dashed paths, drawn progressively after t0
ROUTES = [([(2150, 480), (1900, 600), (1600, 750), (1250, 918)], 69.27),   # light path Sun->Earth
          ([(650, 650), (1200, 800), (1800, 950), (2250, 1030)], 610.99)]  # narrow real-eclipse path
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur)
ELLS = [((2150, 480), 95, 95, 70.45, .5),            # the sun disc, light-path beat
        ((3630.3, 434.0), 214.2, 33.0, 154.96, .5),  # desert number "-15 TO -25 DEGREES" ("fifteen")
        ((3619.5, 546.2), 203.5, 33.0, 163.22, .5),  # coast number "-5 TO -10 DEGREES" ("five")
        ((3909.0, 3335.0), 62, 78, 578.95, .5)]      # the "?" on the dark-shape card
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' text lines (Courier Prime Bold metrics; see
# BEAT-LIST.md). NEVER dashes.
XMARKS = [((3603.9, 1194.0), 197.9, 79.0, 193.57, .9),   # PLANES FALL OUT OF THE SKY ("fall")
          ((1203.9, 3294.0), 197.9, 79.0, 350.62, .9),   # THE PLANTS DIE IN ONE DAY ("die")
          ((2089.8, 2794.0), 233.8, 79.0, 444.18, .9),   # THE EARTH FREEZES IN 24 HOURS ("freezing")
          ((2877.9, 3260.0), 221.9, 45.0, 486.26, .9),   # THE SUN EXPLODED ("exploded")
          ((4415.9, 3010.0), 209.9, 45.0, 584.86, .9)]   # IT WAS THE MOON ("not")
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((1561.0, 1112.0), (1714.5, 1112.0), 59.52, .5),    # 8:20 ("eight")
              ((1561.0, 1196.8), (1896.8, 1196.8), 63.40, .5),    # 150,000,000 KM ("fifty")
              ((461.0, 769.6), (768.0, 769.6), 101.54, .5),       # 1 SECOND ("second")
              ((1036.0, 2651.0), (1388.6, 2651.0), 277.38, .5),   # SOLAR 7 IN EVERY 100 ("seven")
              ((3411.0, 2414.8), (3578.9, 2414.8), 553.89, .5)]   # 24:00 (countdown end)
# shadows: (world rect x0,y0,x1,y1, t0) — translucent dark over the whole map
SHADOWS = [((500, 350, 2300, 1363), 600.07)]  # whole-planet shadow (L104)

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
    # whole-planet shadow over the map (translucent black quad)
    for (x0, y0, x1, y1, t0) in SHADOWS:
        if t < t0: continue
        a = int(110 * ramp(t, t0, 1.0))
        quad = [to_screen((x0, y0), C), to_screen((x1, y0), C), to_screen((x1, y1), C), to_screen((x0, y1), C)]
        d.polygon(quad, fill=(0, 0, 0, a))
    # red X marks (endpoint-growing lines, never dashes)
    for (cx, cy, hw, hh, t0, du) in XMARKS:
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
    # sun disc at the light-path start + red dashed routes
    if t > 69.27:
        sp = to_screen(SUN_POS, C)
        d.ellipse([sp[0]-26*z, sp[1]-26*z, sp[0]+26*z, sp[1]+26*z], fill=(240, 234, 214, 255))
        d.ellipse([sp[0]-30*z, sp[1]-30*z, sp[0]+30*z, sp[1]+30*z], outline=RED+(240,), width=max(3, int(4*z)))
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

# hour cards: (t0, t1, serif hour, mono sub). Same dim/flash/roll mechanics
# as Kaz's year card; the serif hour reveals letter by letter.
HOUR_CARDS = [(1.88, 4.88, "HOUR ZERO", "NOON, BUT MIDNIGHT"),
              (131.38, 134.38, "HOUR ONE", "THE FIRST HOUR"),
              (259.14, 262.14, "HOUR SIX", "THE GRID BREAKS"),
              (404.50, 407.50, "HOUR EIGHTEEN", "THE LONGEST NIGHT"),
              (538.78, 541.78, "HOUR TWENTY-FOUR", "THE RETURN")]
THESIS_T0, THESIS_T1 = 600.07, 609.5
TITLE_T = 644.09

def screen_overlays(img, t):
    out = img.astype(np.float32)
    for (t0, t1, hour, sub) in HOUR_CARDS:
        if t0 < t < t1 + 0.2:
            a = ss((t-t0)/.3) * (1-ss((t-(t1-0.4))/.4))
            out *= 1 - .45*a
            fl = math.exp(-(t-t0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            out += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            text_center(d, 340, sub, font(MONO, 44), (220, 220, 210, al))
            n = min(len(hour), int(max(0, t-t0-0.3)*14))
            f2 = font(SERIF, 170)
            w2 = f2.getbbox(hour)[2]
            d.text(((W-w2)/2, 420), hour[:n], font=f2, fill=(240, 236, 225, al))
            d.line([(560, 540), (860, 540)], fill=(200, 200, 190, al), width=2); d.line([(1060, 540), (1360, 540)], fill=(200, 200, 190, al), width=2)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # thesis: mono line, red strike, serif answer, red full stop
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "THE SUN NEVER WENT OUT."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*16)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.6:
            u = ease((t-(THESIS_T0+2.6))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 4.4:
            f2 = font(SERIF, 110); s2 = "SOMETHING PASSED IN FRONT OF IT"
            n2 = min(len(s2), int((t-(THESIS_T0+4.4))*12)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-648.9)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "WHAT IF THE SUN TURNED", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "OFF FOR ONE DAY?", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "WHAT WOULD YOU DO FIRST?", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- HOUR 0: Map Board (photos + paper cards on/around the sepia map) ----
    add(make_card(IMG["bedroom_dark"], 550), 600, 1650, -3, 0.2)
    add(make_card(IMG["starry_sky"], 550), 1700, 1650, 3, 15.14)
    add(make_paper([("THE RULES", 36), ("", 18), ("24 HOURS", 44), ("WHATEVER IS IN", 26),
                    ("YOUR HOME", 26), ("WHATEVER WARMTH IS", 26), ("IN YOUR WALLS", 26)], 550, 500), 1150, 1650, 2, 33.91)
    add(make_paper([("8:20", 64), ("150,000,000 KM", 40), ("LIGHT TAKES 8 MIN 20 SEC", 24)], 550, 500), 1800, 1250, -2, 56.03)
    add(make_card(IMG["sunset_street"], 550), 2250, 1650, -2, 90.85)
    add(make_paper([("THE MOON'S LAST LIGHT", 28), ("1 SECOND", 64), ("TO REACH US", 28)], 550, 480), 700, 850, 2, 101.49)
    # ---- HOUR 1: Paper Press ----
    add(make_card(IMG["desert_night"], 600), 2900, 600, -4, 131.38)
    add(make_paper([("DESERT", 30), ("-15 TO -25 DEGREES", 36), ("COAST", 30),
                    ("-5 TO -10 DEGREES", 36), ("DRY AIR HOLDS NOTHING", 22)], 600, 550), 3700, 600, 3, 152.97)
    add(make_card(IMG["dark_house"], 600), 4500, 600, 2, 166.36)
    add(make_card(IMG["traffic_jam"], 600), 2900, 1250, -3, 175.92)
    add(make_paper([("PLANES FALL", 40), ("OUT OF THE SKY", 40)], 600, 300), 3700, 1250, 2, 192.89)
    add(make_paper([("EVERY AIRCRAFT IN THE AIR,", 30), ("LAND AT THE NEAREST AIRPORT", 30),
                    ("NOW, AND DO NOT WAIT", 30), ("FOR A BETTER ONE.", 30)], 600, 420), 4500, 1250, -2, 205.53)
    add(make_card(IMG["control_tower"], 440), 2900, 1750, 3, 217.20)
    add(make_card(IMG["phone_map"], 600), 3700, 1750, 4, 229.06)
    add(make_card(IMG["dark_city"], 600), 4500, 1750, -2, 249.19)
    # ---- HOUR 6: Scrapbook Dossier ----
    add(make_card(IMG["tower_blocks"], 600), 550, 2350, -3, 259.14)
    add(make_card(IMG["power_station"], 600), 1300, 2350, 2, 289.68)
    add(make_card(IMG["blackout"], 450), 550, 2850, -2, 302.40)
    add(make_paper([("SOLAR  7 IN EVERY 100", 28), ("COAL  ABOUT A THIRD", 28),
                    ("GAS  ABOUT A FIFTH", 28), ("NUCLEAR  9 IN EVERY 100", 28),
                    ("", 18), ("THE SUN IS NOT EVERYTHING", 24)], 600, 550), 1300, 2850, 3, 276.20)
    add(make_card(IMG["frost_car"], 600), 550, 3350, 4, 334.70)
    add(make_paper([("THE PLANTS DIE", 40), ("IN ONE DAY", 40)], 600, 300), 1300, 3350, -3, 349.94)
    add(make_card(IMG["dark_forest"], 600), 550, 3800, -2, 368.55)
    add(make_card(IMG["closed_shops"], 600), 1300, 3800, 3, 388.18)
    # ---- HOUR 18: Chalk Case Board ----
    add(make_card(IMG["bedroom_dark"], 600), 2150, 2350, -4, 409.38)  # same room, later
    add(make_card(IMG["frost_window"], 600), 2950, 2350, 3, 421.62)
    add(make_paper([("THE EARTH FREEZES", 40), ("IN 24 HOURS", 40)], 600, 300), 2150, 2850, -2, 440.64)
    add(make_card(IMG["empty_street"], 600), 2950, 2850, 2, 453.90)
    add(make_card(IMG["empty_shop"], 600), 2150, 3350, -3, 467.03)
    add(make_paper([("THE SUN EXPLODED", 40)], 600, 300), 2950, 3350, 3, 479.15)
    add(make_card(IMG["radio_studio"], 600), 2150, 3800, -2, 498.18)
    add(make_paper([("STAY WARM, STAY TOGETHER,", 30), ("AND DO NOT BELIEVE THE FIRST", 30),
                    ("MESSAGE YOU HEAR, BECAUSE", 30), ("THE SUN HAS NOT EXPLODED.", 30)], 600, 420), 2950, 3800, 2, 511.47)
    # ---- HOUR 24: Digital Coda ----
    add(make_paper([("TWENTY-THREE HOURS", 28), ("FIFTY MINUTES", 40), ("THEN FIFTY-FIVE", 28),
                    ("THEN SIXTY", 28), ("24:00", 56)], 650, 600), 3700, 2400, -2, 538.78)
    add(make_card(IMG["sun_return"], 600), 4500, 2400, 3, 556.50)
    add(make_paper([("SOMETHING PASSED", 32), ("IN FRONT OF IT", 32),
                    ("SOMETHING VAST AND SLOW", 26), ("AND DARK", 26)], 600, 420), 3700, 3100, 2, 573.20)
    add(make_paper([("?", 110)], 220, 220), 3950, 3350, -3, 578.65)  # "?" on "Something"; NO X on it
    add(make_paper([("IT WAS THE MOON", 40)], 600, 300), 4500, 3100, -3, 584.69)
    add(make_card(IMG["sunny_sky"], 600), 4100, 3750, 2, 622.31)
    # two stamps only, in the whole film
    return [(make_stamp("NOT THE MOON"), (4500, 3100), -12, 585.84),
            (make_stamp("NOT THE SUN"), (3700, 3100), -12, 600.84)]

SHAKE_TIMES = (585.84, 600.84)  # stamp slams (shake 0.35 s, RGB split 0.2 s)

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
