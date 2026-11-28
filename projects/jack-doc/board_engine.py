"""Jack the Ripper — board engine (adapted from Lincoln's board_engine.py,
which was adapted from Sun Off's, which was adapted from Kaz's).

"Jack the Ripper: 5 Murders in 10 Weeks… And He Was Never Caught" — one
continuous camera over one 5000x4100 board world, five chapter regions,
pinned photo/paper cards, typewriter tags, red strings/circles/routes, seven
stamps (5× KILLED on place pictures + ERASED + RESIGNED), warning/disclaimer/
chapter/thesis/title screen cards, grain + vignette. BGR frames, CRF 18
master. Renders on GitHub only; never run locally.

ADAPTATION NOTES (Lincoln's rendering machinery kept as-is except where
forced; every change is listed here so the coordinator can audit it):
 1. Paths: IMG paths resolve from this file's own directory (assets/);
    fonts resolve from the SUNOFF_FONTS env var, else ../../fonts, else the
    local doc-engine cache (same as Lincoln).
 2. Film constants: DUR 689.28 (20,678 frames; voice 679.28 + 10.0 cards
    prepend: WARNING 0.0-5.0, DISCLAIMER 5.0-10.0). ALL engine times are
    FILM times = voice time + 10.0. REVEAL_T 673.64 (network reveal at L40
    start, voice 663.64 + 10.0).
 3. BLACK AND WHITE — BY CONSTRUCTION (user rule, Lincoln lesson: 18 of 38
    Lincoln sources still carried colour despite being labelled B&W, so NO
    per-image label is trusted). make_card() converts EVERY image to pure
    grayscale unconditionally (.convert("L").convert("RGB")); the sepia
    branch is GONE — there is no flag, parameter or code path that can
    produce a colour photo. build_bg() converts BOTH maps (Whitechapel OS
    1894, Booth poverty sheet 63) with .convert("L") unconditionally. Red
    marks/pins/strings/stamps and the cream paper stay — red is annotation,
    not a photo.
 4. build_bg(): the Whitechapel OS map is 1863x1269 (aspect 1.468), pasted
    at natural aspect, 1500x1022 at (500,350) — no distortion. The Booth
    poverty map (sheet 63, cropped to the map area 1800x1190, aspect 1.51)
    is pasted at natural aspect, 1400x926 at (200,2150). Both grayscale
    (see 3). Region panels: ch2 Paper Press cream grid, ch4 charcoal
    scrapbook, ch5 black coda; ch3 is the Booth map panel itself.
    Whitechapel pins are measured off the annotated OS sheet (red dots =
    murder sites, red triangle = Goulston Street clue) — verify at stills.
 5. screen_overlays(): NEW: a WARNING card 0.0-5.0 (dim board + centred
    typewriter warning; camera sits on the title area) BEFORE the
    DISCLAIMER card 5.0-10.0 (same mechanics, Lincoln text adapted to
    1888). CHAPTER cards: WHITECHAPEL / THE HUNT / THE DOUBLE EVENT /
    THE LAST VICTIM / NO NAME. THESIS reworded ("THE MURDERS STOPPED."
    struck in red, serif "NOBODY KNOWS WHY." + red full stop).
    TITLE_GLITCH ("JACK THE RIPPER: / 5 MURDERS IN 10 WEEKS" — the
    approved title; "FIVE WOMEN · 1888 · NEVER CAUGHT"), fade to black
    over the last 0.6 s.
 6. draw_overlays(): ROUTES is the Mitre Square -> Goulston Street apron
    route (red dashed, on the Ch1 map). XMARKS: exactly 2 ("OSTROG" on
    the OSTROG — IN FRANCE paper, "SOLVED" on the CASE SOLVED? paper) —
    word-level X, measured off Courier Prime Bold metrics with PIL.
    UNDERLINES: 3 (FOUR PENCE, 80,000, 29 SHILLINGS), same measurement
    method. SHADOWS is empty; ramp() is defined (Lincoln fixed Sun Off's
    latent NameError the same way).
 7. Vintage inserts replace board frames [6791,7255) ("THE DOUBLE EVENT")
    and [13848,14324) ("THIRTEEN MILLER'S COURT") at splice; the board
    renders THROUGH those ranges (camera keys glide underneath). Do not
    leave gaps.
 8. Position reuse: cards MAY share a board position with an earlier card
    when the earlier beat is long past (the later card covers the earlier
    one; the earlier card's check frame predates the later card). The
    audit checks each card at ITS OWN check frame, not against the final
    board state.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page (only the verified-safe crops in assets/ — the full
pages live in sources/ and must never enter the IMG dict). Tags type at
22 chars/s, fade at t0+7, all return at REVEAL_T. No child, no blood
close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    whitechapel_map="whitechapel_map.jpg", booth_map="booth_map.jpg",
    nichols_headline="nichols_headline.jpg", nichols_inquest="nichols_inquest.jpg",
    chapman_1869="chapman_1869.jpg", chapman_husband="chapman_husband.jpg",
    stride_portrait="stride_portrait.jpg", stride_reid="stride_reid.jpg",
    stride_watkins="stride_watkins.jpg", stride_mitre="stride_mitre.jpg",
    stride_crowd="stride_crowd.jpg", stride_doom="stride_doom.jpg",
    stride_headline="stride_headline.jpg",
    eddowes_portrait="eddowes_portrait.jpg", lusk_visitor="lusk_visitor.jpg",
    kelly_sketch="kelly_sketch.jpg", tabram_alive="tabram_alive.jpg",
    george_yard="george_yard.jpg", warren="warren.png",
    barnett="barnett.jpg", druitt="druitt.jpg", ostrog="ostrog.jpg",
    macnaghten="macnaghten.jpg", macnaghten_memo="macnaghten_memo.jpg",
    lusk="lusk.jpg", bucks_row="bucks_row.jpg", thrawl_street="thrawl_street.jpg",
    hanbury_street="hanbury_street.jpg", berner_street="berner_street.jpg",
    dutfields_yard="dutfields_yard.jpg",
    berner_discovery_crop="berner_discovery_crop.jpg",
    mitre_square="mitre_square.jpg", mitre_plan="mitre_plan.jpg",
    mitre_street_sketch="mitre_street_sketch.jpg",
    dorset_street="dorset_street.jpg", bishopsgate="bishopsgate.jpg",
    kew="kew.jpg", dear_boss_1="dear_boss_1.jpg", dear_boss_2="dear_boss_2.jpg",
    saucy_jacky="saucy_jacky.jpg", from_hell="from_hell.jpg",
    graffito="graffito.jpg").items()}
IMG["us_map"] = os.path.join(BASE, "assets", "whitechapel_map.jpg")
IMG["dc_map"] = os.path.join(BASE, "assets", "booth_map.jpg")

W, H, FPS = 1920, 1080, 30
DUR = 689.28  # 20,678 frames; voice 679.28 + 10.0 warning+disclaimer prepend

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
REVEAL_T = 673.64  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# Whitechapel OS map (1894, 1863x1269): natural aspect 1500x1022 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1022
# Booth poverty map (sheet 63, cropped 1800x1190): natural aspect 1400x926 at (200,2150).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 200, 2150, 1400, 926
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# Pins measured off the annotated OS sheet (red dots = murder sites,
# red triangle = Goulston Street clue). Verify at stills.
DORSET = _us_xy(0.30, 0.045)    # Miller's Court / Kelly
THRAWL = _us_xy(0.63, 0.25)     # Thrawl Street
HANBURY = _us_xy(0.60, 0.42)    # 29 Hanbury Street
CASTLE_ALLEY = _us_xy(0.48, 0.545)  # Goulston Street area
MITRE_SQ = _us_xy(0.08, 0.865)  # Mitre Square
BERNER_ST = _us_xy(0.955, 0.86)  # Berner Street
GOULSTON = _us_xy(0.315, 0.41)  # Goulston Street triangle (apron + graffito)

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
    # Whitechapel map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # Booth map, grayscale, feathered edges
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
     (0.0, 1400, 1050, 1.0, 0),
     (5.0, 2350, 600, 1.50, -2),
     (10.0, 2350, 600, 1.50, -2),
     (14.0, 2360, 590, 1.55, -2),
     (26.62, 2350, 1150, 1.50, 2),
     (30.62, 2360, 1140, 1.55, 2),
     (34.83, 2350, 1150, 1.50, 2),
     (39.23, 325, 1650, 1.50, -2),
     (43.77, 700, 1650, 1.50, -2),
     (46.05, 1050, 1650, 1.50, 2),
     (48.23, 1400, 1650, 1.50, -2),
     (50.44, 1750, 1650, 1.50, 3),
     (53.02, 2080, 1650, 1.50, -2),
     (57.02, 2090, 1640, 1.55, -2),
     (60.93, 325, 650, 1.50, -2),
     (64.62, 325, 1150, 1.50, 2),
     (68.62, 335, 1140, 1.55, 2),
     (80.62, 2400, 1650, 1.50, 2),
     (84.62, 2410, 1640, 1.55, 2),
     (87.69, 950, 1050, 1.50, -3),
     (91.69, 960, 1040, 1.55, -3),
     (102.96, 1500, 1050, 1.50, 2),
     (106.96, 1510, 1040, 1.55, 2),
     (112.02, 1950, 1050, 1.50, -2),
     (116.02, 1960, 1040, 1.55, -2),
     (127.80, 2350, 1650, 1.50, 2),
     (131.80, 2360, 1640, 1.55, 2),
     (138.51, 1400, 250, 1.50, 0),
     (142.51, 2360, 590, 1.55, -2),
     (144.56, 2350, 1150, 1.50, 2),
     (145.75, 3800, 650, 1.50, -2),
     (149.75, 3810, 640, 1.55, -2),
     (157.83, 3050, 650, 1.50, -3),
     (161.87, 4500, 650, 1.50, 2),
     (163.89, 3050, 1250, 1.50, -2),
     (167.89, 3810, 1240, 1.55, 2),
     (177.43, 4500, 1250, 1.50, -2),
     (181.43, 4510, 1240, 1.55, -2),
     (184.28, 3050, 1720, 1.50, -2),
     (188.28, 3060, 1710, 1.55, -2),
     (194.88, 3800, 1720, 1.50, 2),
     (198.88, 3810, 1710, 1.55, 2),
     (203.93, 4500, 1720, 1.50, -2),
     (207.93, 4510, 1710, 1.55, -2),
     (211.13, 4500, 1250, 1.50, 2),
     (215.13, 4510, 1240, 1.55, 2),
     (222.17, 3800, 650, 1.50, -2),
     (226.35, 450, 3750, 1.50, -2),
     (230.85, 950, 3750, 1.50, 2),
     (232.21, 450, 3300, 1.50, -2),
     (235.24, 950, 3300, 1.50, 2),
     (239.24, 1410, 3290, 1.55, -3),
     (241.19, 1400, 3750, 1.50, -2),
     (243.11, 450, 3300, 1.50, 2),
     (245.06, 950, 3300, 1.50, -2),
     (249.06, 960, 3740, 1.55, 3),
     (253.78, 450, 3750, 1.50, -2),
     (257.78, 460, 3740, 1.55, -2),
     (260.50, 1400, 3750, 1.50, -2),
     (264.50, 1410, 3740, 1.55, -2),
     (275.47, 1200, 1000, 1.50, -2),
     (279.89, 950, 3300, 1.50, 2),
     (283.89, 960, 3290, 1.55, 2),
     (290.70, 2350, 1150, 1.50, -2),
     (294.70, 2360, 1640, 1.55, 2),
     (305.49, 2350, 1650, 1.50, -2),
     (306.70, 2350, 600, 1.50, 2),
     (310.70, 2360, 590, 1.55, 2),
     (321.43, 950, 3300, 1.50, -2),
     (325.43, 960, 3290, 1.55, -2),
     (335.94, 1400, 3300, 1.50, 2),
     (339.94, 1410, 3290, 1.55, 2),
     (344.22, 450, 3750, 1.50, -2),
     (348.22, 960, 3740, 1.55, 2),
     (354.47, 1400, 3750, 1.50, -2),
     (358.47, 1410, 3740, 1.55, -2),
     (370.90, 450, 3300, 1.50, 2),
     (372.79, 2900, 2400, 1.50, -2),
     (376.79, 2910, 2390, 1.55, -2),
     (377.96, 2150, 2400, 1.50, -3),
     (379.81, 2150, 2950, 1.50, 2),
     (383.81, 2160, 2940, 1.55, 2),
     (390.26, 2900, 2950, 1.50, -2),
     (394.26, 2910, 3390, 1.55, -2),
     (396.04, 2150, 3400, 1.50, 2),
     (400.04, 2160, 3390, 1.55, 2),
     (403.11, 2150, 3800, 1.50, -2),
     (407.11, 2160, 3790, 1.55, -2),
     (411.67, 2900, 3800, 1.50, 2),
     (415.67, 2910, 3790, 1.55, 2),
     (425.16, 2150, 2400, 1.50, -2),
     (429.16, 2910, 2390, 1.55, 2),
     (433.07, 2150, 2950, 1.50, -2),
     (437.07, 2160, 2940, 1.55, -2),
     (441.75, 2150, 3400, 1.50, -2),
     (446.06, 2150, 3400, 1.50, -2),
     (450.06, 2160, 3390, 1.55, -2),
     (454.97, 2900, 3400, 1.50, 2),
     (459.71, 2150, 3800, 1.50, 3),
     (463.91, 2150, 2400, 1.50, -2),
     (467.91, 2160, 2390, 1.55, -2),
     (470.02, 2900, 2400, 1.50, 2),
     (474.02, 2910, 2390, 1.55, 2),
     (477.80, 2150, 2950, 1.50, 2),
     (481.80, 2910, 2940, 1.55, -2),
     (487.89, 2150, 3400, 1.50, -2),
     (488.24, 2900, 3400, 1.50, 2),
     (492.24, 2910, 3390, 1.55, 2),
     (501.79, 3750, 2950, 1.50, -2),
     (505.79, 4360, 2940, 1.55, 2),
     (511.75, 3750, 2400, 1.50, -2),
     (515.75, 4360, 2390, 1.55, 2),
     (519.38, 3750, 3400, 1.50, -2),
     (523.38, 3760, 3390, 1.55, -2),
     (524.89, 4350, 3400, 1.50, 2),
     (528.89, 4360, 3390, 1.55, 2),
     (538.61, 3750, 3800, 1.50, -2),
     (543.56, 3750, 2400, 1.50, -2),
     (547.56, 3760, 2390, 1.55, -2),
     (549.24, 3750, 2950, 1.50, -2),
     (554.15, 4350, 2400, 1.50, 2),
     (558.20, 4350, 2950, 1.50, 2),
     (562.20, 4360, 3390, 1.55, 2),
     (566.50, 3750, 3400, 1.50, -2),
     (579.90, 4350, 2400, 1.50, 2),
     (583.90, 4360, 2390, 1.55, 2),
     (585.98, 3750, 2400, 1.50, -2),
     (589.98, 3760, 2390, 1.55, -2),
     (593.16, 3750, 2950, 1.50, -2),
     (597.16, 4360, 2940, 1.55, 2),
     (613.07, 3750, 3400, 1.50, -2),
     (617.95, 3750, 3800, 1.50, -2),
     (621.95, 3760, 3790, 1.55, -2),
     (622.96, 4350, 3400, 1.50, 2),
     (626.96, 4360, 3390, 1.55, 2),
     (639.34, 4350, 3800, 1.50, 2),
     (643.34, 4360, 3790, 1.55, 2),
     (650.84, 3750, 2400, 1.50, -2),
     (655.49, 3750, 2950, 1.50, -2),
     (659.49, 4360, 2940, 1.55, 2),
     (660.59, 3750, 3400, 1.50, -2),
     (664.59, 3760, 3390, 1.55, -2),
     (673.64, 4350, 3400, 1.50, 2),
     (680.0, 2500, 2050, 0.26, 0),
     (684.28, 2500, 2050, 0.26, 0),
     (689.28, 2500, 2050, 0.26, 0),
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
        ((1900, 810), "WHITECHAPEL", 27.18, (40, 100)),
        ((325, 1650), "THE LODGING HOUSES", 39.23, (-350, 250)),
        ((420, 1650), "MARY ANN NICHOLS — 43", 43.77, (70, 250)),
        ((1050, 1850), "ANNIE CHAPMAN — 47", 46.05, (-350, -50)),
        ((1240, 1650), "ELIZABETH STRIDE — 44", 48.23, (-110, 250)),
        ((1590, 1650), "CATHERINE EDDOWES — 46", 50.44, (-110, 250)),
        ((1920, 1650), "MARY JANE KELLY — 25", 53.02, (-110, 250)),
        ((85, 1150), "WILLIAM NICHOLS", 64.62, (10, 250)),
        ((950, 1050), "BUCK'S ROW", 87.69, (40, 40)),
        ((1500, 1050), "29 HANBURY STREET", 102.96, (40, 40)),
        ((1710, 1050), "FLOWERS · MATCHES · CROCHET", 112.02, (10, 250)),
        ((1950, 600), "WHITECHAPEL MURDERER", 138.51, (-295, -71)),
        ((2750, 1150), "LEATHER APRON", 144.56, (-928, 243)),
        ((3440, 650), "DONALD SWANSON", 152.23, (203, 250)),
        ((2810, 650), "SIR CHARLES WARREN", 157.83, (10, 250)),
        ((4140, 650), "2,000 QUESTIONED", 161.87, (190, 250)),
        ((3050, 1720), "DEAR BOSS", 184.28, (-350, 250)),
        ((3800, 1720), "JACK THE RIPPER", 194.88, (-350, 250)),
        ((4100, 1720), "EARS CLIPPED OFF", 203.93, (251, 250)),
        ((3440, 650), "PROBABLY A HOAX", 222.17, (190, 250)),
        ((950, 3060), "DUTFIELD'S YARD", 235.24, (-350, 610)),
        ((950, 3060), "MITRE SQUARE", 245.06, (-350, 610)),
        ((130, 3300), "CITY OF LONDON POLICE", 245.06, (332, 250)),
        ((1400, 4030), "WOLVERHAMPTON · KENT · BERMONDSEY", 260.50, (-350, -170)),
        ((1200, 1000), "GOULSTON STREET", 275.47, (40, 40)),
        ((2750, 1150), "PC LONG'S VERSION", 290.70, (-951, 250)),
        ((1950, 600), "WASHED OFF BEFORE DAWN", 306.70, (251, 250)),
        ((950, 3060), "SAUCY JACKY", 335.94, (-224, 610)),
        ((90, 3750), "POSTMARKED 1 OCTOBER 1888", 344.22, (190, 250)),
        ((1400, 4030), "80,000 LEAFLETS", 354.47, (-350, -170)),
        ((130, 3300), "£100 REWARD", 370.90, (130, 250)),
        ((1790, 2400), "GEORGE LUSK", 379.81, (190, 365)),
        ((2540, 2950), "FROM HELL", 390.26, (190, 250)),
        ((1790, 3400), "THE MAN WHO VISITED MR LUSK", 396.04, (190, 250)),
        ((2540, 3800), "HUNDREDS OF LETTERS", 411.67, (190, 250)),
        ((1790, 3400), "WARREN RESIGNED — NOV 1888", 441.75, (190, 250)),
        ((2500, 3400), "JOSEPH BARNETT", 459.71, (-35, 250)),
        ((1790, 2400), "29 SHILLINGS", 463.91, (190, 250)),
        ((2540, 2400), "THOMAS BOWYER", 470.02, (190, 250)),
        ((2500, 3400), "NOBODY KNOWS WHY", 488.24, (251, 250)),
        ((3350, 2950), "EMMA SMITH — APRIL 1888", 510.49, (251, -341)),
        ((3350, 2400), "MARTHA TABRAM — AUGUST 1888", 511.75, (251, 250)),
        ((3350, 3400), "100+ SUSPECTS", 519.38, (251, 250)),
        ((3350, 3800), "MACNAGHTEN — 23 FEB 1894", 538.61, (250, 250)),
        ((3350, 2400), "DRUITT — TIMING ONLY", 543.56, (251, 250)),
        ((4350, 2680), "OSTROG — IN FRANCE", 556.83, (-350, -170)),
        ((4350, 2680), "JARI LOUHELAINEN", 579.90, (-350, -170)),
        ((4350, 2680), "DAVID MILLER", 581.54, (-350, -177)),
        ((3350, 2950), "NOT IN THE INVENTORY", 593.16, (251, 250)),
        ((3350, 3400), "EXPRESSION OF CONCERN", 611.41, (250, 250)),
        ((4750, 3400), "NO WEAPON EVER FOUND", 622.96, (-951, 250)),
        ((4350, 4080), "THE FIVE — HALLIE RUBENHOLD", 639.34, (-350, -170)),
        ((3350, 2950), "THE NATIONAL ARCHIVES — KEW", 655.49, (251, 250)),
        ((4750, 3400), "FIVE NAMES, FIVE DATES", 673.64, (-938, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = []
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = [([MITRE_SQ, (800, 1000), GOULSTON], 275.47)]  # apron route, Mitre -> Goulston
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [(MITRE_SQ, 45, 30, 275.47, .5),          # circle on Mitre Square
        (GOULSTON, 40, 40, 275.47, .5)]          # circle on Goulston St triangle
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((3575.8, 3308.0), 74.8, 22.3, 566.50, .9),   # "OSTROG" ("ruled out" 556.50+10)
          ((3727.9, 3310.0), 82.0, 24.8, 613.92, .9)]   # "SOLVED" ("solved" 603.92+10)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((2111.0, 1128.1), (2374.8, 1128.1), 34.33, .5),   # FOUR PENCE ("four pence" 24.33+10)
              ((1161.0, 3662.2), (1304.9, 3662.2), 354.47, .5),   # 80,000 ("eighty thousand" 344.47+10)
              ((1911.0, 2312.2), (2198.8, 2312.2), 463.91, .5)]   # 29 SHILLINGS ("twenty nine" 453.91+10)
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
DISCLAIMER_TEXT = ("DISCLAIMER — This documentary presents the events of 1888 and the "
                   "disputed claims around them unfiltered, as reported in the historical "
                   "record, including contested theories. Viewer discretion is advised.")
# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(10.0, 13.0, "WHITECHAPEL", "LONDON · 1888"),
                 (145.75, 148.75, "THE HUNT", "TWO THOUSAND PEOPLE QUESTIONED"),
                 (226.35, 229.35, "THE DOUBLE EVENT", "TWO WOMEN · ONE NIGHT"),
                 (372.79, 375.79, "THE LAST VICTIM", "THIRTEEN MILLER'S COURT"),
                 (499.57, 502.57, "NO NAME", "FIVE NAMES, FIVE DATES")]
THESIS_T0, THESIS_T1 = 489.5, 497.5
TITLE_T = 684.28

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
    # Window is only 4.47 s, so timings are compressed vs Sun Off.
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "THE MURDERS STOPPED."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "NOBODY KNOWS WHY"
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-688.68)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "JACK THE RIPPER:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "5 MURDERS IN 10 WEEKS", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "FIVE WOMEN · 1888 · NEVER CAUGHT", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- CH 1 WHITECHAPEL: Map Board (Whitechapel OS map at 500,350 size 1500x1022) ----
    add(make_paper([('FIVE WOMEN', 36), ('IN TEN WEEKS', 36), ('NEVER CAUGHT', 36)], 600, 420), 2350, 600, -2, 10.00)
    add(make_paper([('A BED FOR THE NIGHT', 36), ('FOUR PENCE', 44)], 550, 350), 2350, 1150, 2, 26.62)
    add(make_card(IMG["george_yard"], 380), 325, 1650, -2, 39.23)
    add(make_paper([('MARY ANN NICHOLS', 28), ('43', 28), ('31 AUGUST 1888', 28)], 420, 300), 700, 1650, -2, 43.77)
    add(make_card(IMG["chapman_1869"], 240), 1050, 1650, 2, 46.05)
    add(make_card(IMG["stride_portrait"], 240), 1400, 1650, -2, 48.23)
    add(make_card(IMG["eddowes_portrait"], 240), 1750, 1650, 3, 50.44)
    add(make_card(IMG["kelly_sketch"], 240), 2080, 1650, -2, 53.02)
    add(make_paper([('POLLY NICHOLS', 28), ('BORN LONDON 1845', 24), ('FIVE CHILDREN', 24), ('WORKHOUSE', 24)], 320, 380), 325, 650, -2, 60.93)
    add(make_paper([('WILLIAM NICHOLS', 28), ("PRINTER'S MACHINIST", 24)], 320, 300), 325, 1150, 2, 64.62)
    add(make_card(IMG["thrawl_street"], 380), 2400, 1650, 2, 80.62)
    add(make_card(IMG["bucks_row"], 400), 950, 1050, -3, 87.69)
    add(make_card(IMG["hanbury_street"], 400), 1500, 1050, 2, 102.96)
    add(make_card(IMG["chapman_husband"], 360), 1950, 1050, -2, 112.02)
    add(make_paper([('TWO WOMEN DEAD', 36), ('IN EIGHT DAYS', 36)], 550, 350), 2350, 1650, 2, 127.80)
    add(make_card(IMG["nichols_headline"], 600), 1400, 250, 0, 138.51)
    add(make_paper([('WHITECHAPEL MURDERER', 36)], 550, 300), 2350, 600, -2, 138.51)
    add(make_paper([('LEATHER APRON', 36)], 550, 300), 2350, 1150, 2, 144.56)
    add(make_paper([('H DIVISION', 40), ('WHITECHAPEL', 40)], 550, 350), 3800, 650, -2, 145.75)
    add(make_card(IMG["warren"], 420), 3050, 650, -3, 157.83)
    add(make_paper([('2,000 PEOPLE', 40), ('QUESTIONED', 40)], 550, 350), 4500, 650, 2, 161.87)
    add(make_card(IMG["nichols_inquest"], 420), 3050, 1250, -2, 163.89)
    add(make_paper([('DOCTORS', 36), ('SURGEONS', 36), ('BUTCHERS', 36)], 550, 350), 3800, 1250, 2, 163.89)
    add(make_paper([('STATEMENTS', 36), ('CONTRADICTED', 36), ('EACH OTHER', 36)], 550, 350), 4500, 1250, -2, 177.43)
    add(make_card(IMG["dear_boss_1"], 420), 3050, 1720, -2, 184.28)
    add(make_card(IMG["dear_boss_2"], 420), 3800, 1720, 2, 194.88)
    add(make_paper([('THE NEXT JOB', 36), ("WILL SEE THE LADY'S", 36), ('EARS CLIPPED OFF', 36)], 600, 420), 4500, 1720, -2, 203.93)
    add(make_paper([('THE NAME STUCK', 40)], 500, 300), 4500, 1250, 2, 211.13)
    add(make_paper([('PROBABLY A HOAX', 36), ('A JOURNALIST', 36)], 550, 350), 3800, 650, -2, 222.17)
    add(make_paper([('THE DOUBLE EVENT', 40), ('30 SEPTEMBER 1888', 36)], 550, 350), 450, 3750, -2, 226.35)
    add(make_card(IMG["stride_portrait"], 300), 450, 3300, -2, 232.21)
    add(make_card(IMG["berner_street"], 420), 950, 3300, 2, 235.24)
    add(make_card(IMG["dutfields_yard"], 380), 1400, 3300, -3, 235.24)
    add(make_card(IMG["stride_doom"], 380), 950, 3750, 2, 230.85)
    add(make_card(IMG["berner_discovery_crop"], 420), 1400, 3750, -2, 241.19)
    add(make_card(IMG["eddowes_portrait"], 300), 450, 3300, 2, 243.11)
    add(make_card(IMG["mitre_square"], 420), 950, 3300, -2, 245.06)
    add(make_card(IMG["mitre_plan"], 420), 1400, 3300, 2, 245.06)
    add(make_card(IMG["bishopsgate"], 380), 450, 3750, -2, 253.78)
    add(make_card(IMG["mitre_street_sketch"], 380), 950, 3750, 3, 245.06)
    add(make_paper([('WOLVERHAMPTON', 32), ('KENT', 32), ('BERMONDSEY', 32)], 600, 400), 1400, 3750, -2, 260.50)
    add(make_card(IMG["graffito"], 420), 1200, 1000, -2, 275.47)
    add(make_paper([('A THIRD OF A MILE', 36), ('FROM MITRE SQUARE', 36)], 550, 350), 950, 3300, 2, 279.89)
    add(make_paper([('THE JUWES ARE THE MEN', 32), ('THAT WILL NOT BE', 32), ('BLAMED FOR NOTHING', 32)], 600, 420), 2350, 1150, -2, 290.70)
    add(make_paper([('THE WORDING', 36), ('VARIES', 36)], 500, 300), 2350, 1650, 2, 290.70)
    add(make_card(IMG["warren"], 380), 2350, 1650, -2, 305.49)
    add(make_paper([('WASHED OFF', 40), ('BEFORE DAWN', 40)], 550, 350), 2350, 600, 2, 306.70)
    add(make_card(IMG["saucy_jacky"], 450), 950, 3300, -2, 321.43)
    add(make_paper([('I WAS NOT CODDING', 36), ('DEAR OLD BOSS', 36)], 600, 400), 1400, 3300, 2, 335.94)
    add(make_paper([('POSTMARKED', 40), ('1 OCTOBER 1888', 36)], 550, 350), 450, 3750, -2, 344.22)
    add(make_paper([('NEVER PROVED', 40)], 500, 300), 950, 3750, 2, 344.22)
    add(make_paper([('80,000 LEAFLETS', 40)], 550, 350), 1400, 3750, -2, 354.47)
    add(make_paper([('£100 REWARD', 40)], 500, 300), 450, 3300, 2, 370.90)
    add(make_paper([('WHITECHAPEL', 36), ('VIGILANCE COMMITTEE', 32)], 550, 350), 2900, 2400, -2, 372.79)
    add(make_card(IMG["lusk"], 420), 2150, 2400, -3, 377.96)
    add(make_paper([('TWO PRIVATE', 36), ('DETECTIVES', 36)], 500, 300), 2150, 2950, 2, 379.81)
    add(make_card(IMG["from_hell"], 420), 2900, 2950, -2, 390.26)
    add(make_card(IMG["lusk_visitor"], 380), 2150, 3400, 2, 396.04)
    add(make_paper([('16 OCTOBER 1888', 40)], 500, 300), 2900, 3400, -2, 390.26)
    add(make_paper([('PROBABLY A HOAX', 36)], 550, 300), 2150, 3800, -2, 403.11)
    add(make_paper([('HUNDREDS OF LETTERS', 36)], 550, 350), 2900, 3800, 2, 411.67)
    add(make_paper([('50 EXTRA CONSTABLES', 36)], 550, 300), 2150, 2400, -2, 425.16)
    add(make_paper([('6 TO 20', 40), ('PLAIN-CLOTHES', 32)], 550, 300), 2900, 2400, 2, 425.16)
    add(make_paper([('BLOODHOUNDS', 36), ('NEVER USED', 36)], 550, 300), 2150, 2950, -2, 433.07)
    add(make_paper([('WARREN RESIGNED', 36), ('NOVEMBER 1888', 36)], 550, 350), 2150, 3400, -2, 441.75)
    add(make_card(IMG["kelly_sketch"], 450), 2150, 3400, -2, 446.06)
    add(make_card(IMG["dorset_street"], 420), 2900, 3400, 2, 454.97)
    add(make_card(IMG["barnett"], 300), 2150, 3800, 3, 459.71)
    add(make_paper([("13 MILLER'S COURT", 36)], 550, 300), 2900, 3800, -2, 454.97)
    add(make_paper([('29 SHILLINGS', 40), ('SIX WEEKS BEHIND', 32)], 550, 350), 2150, 2400, -2, 463.91)
    add(make_paper([('10:45 A.M.', 40), ('9 NOVEMBER 1888', 36)], 550, 350), 2900, 2400, 2, 470.02)
    add(make_card(IMG["kelly_sketch"], 450), 2150, 2950, 2, 477.80)
    add(make_paper([('INSIDE HER OWN ROOM', 36)], 550, 300), 2900, 2950, -2, 477.80)
    add(make_paper([('THE MURDERS STOPPED', 36)], 550, 300), 2150, 3400, -2, 487.89)
    add(make_paper([('DIED?', 36), ('LOCKED AWAY?', 36), ('LEFT LONDON?', 36), ('STOPPED?', 36)], 600, 450), 2900, 3400, 2, 488.24)
    add(make_paper([('11 DEATHS', 40), ('IN THE FILE', 40)], 550, 350), 3750, 2950, -2, 501.79)
    add(make_paper([('ONLY FIVE', 40), ('LINKED', 40)], 500, 300), 4350, 2950, 2, 501.79)
    add(make_card(IMG["tabram_alive"], 420), 3750, 2400, -2, 511.75)
    add(make_card(IMG["george_yard"], 420), 4350, 2400, 2, 511.75)
    add(make_paper([('100+ SUSPECTS', 40)], 550, 300), 3750, 3400, -2, 519.38)
    add(make_paper([('NOT ONE', 40), ('EVER CHARGED', 36)], 550, 350), 4350, 3400, 2, 524.89)
    add(make_card(IMG["macnaghten"], 380), 3750, 3800, -2, 538.61)
    add(make_card(IMG["macnaghten_memo"], 380), 4350, 3800, 2, 538.61)
    add(make_card(IMG["druitt"], 300), 3750, 2400, -2, 543.56)
    add(make_card(IMG["ostrog"], 300), 4350, 2400, 2, 554.15)
    add(make_paper([('AARON KOSMINSKI', 32), ('POLISH HAIRDRESSER', 28), ('COMMITTED 1891', 28), ('NO PHOTOGRAPH', 28)], 600, 450), 3750, 2950, -2, 549.24)
    add(make_paper([('DRUITT — TIMING ONLY', 36)], 550, 300), 4350, 2950, 2, 558.20)
    add(make_paper([('OSTROG — IN FRANCE', 36)], 550, 300), 3750, 3400, -2, 558.20)
    add(make_paper([('THE CLOSEST THING', 32), ('TO AN OFFICIAL SHORTLIST', 28)], 600, 350), 4350, 3400, 2, 558.20)
    add(make_paper([('DNA', 44), ('FROM A SHAWL', 36)], 550, 350), 3750, 2400, -2, 585.98)
    add(make_paper([('JOURNAL OF', 36), ('FORENSIC SCIENCES', 32), ('MARCH 2019', 32)], 550, 400), 4350, 2400, 2, 579.90)
    add(make_paper([('NOT IN THE', 36), ('POLICE INVENTORY', 32)], 550, 350), 3750, 2950, -2, 593.16)
    add(make_paper([('SHARED BY', 36), ('THOUSANDS', 36)], 550, 300), 4350, 2950, 2, 593.16)
    add(make_paper([('CASE SOLVED?', 40)], 500, 300), 3750, 3400, -2, 613.07)
    add(make_paper([('NO WEAPON', 40), ('EVER FOUND', 36)], 550, 350), 4350, 3400, 2, 622.96)
    add(make_paper([('TWO POLICE FORCES', 32), ('DIVIDED THE GROUND', 32)], 600, 350), 3750, 3800, -2, 617.95)
    add(make_paper([('THE FIVE', 40), ('HALLIE RUBENHOLD', 32), ('2019', 32)], 600, 400), 4350, 3800, 2, 639.34)
    add(make_paper([('BAILLIE GIFFORD PRIZE', 32), ('FOR NON-FICTION', 32)], 600, 350), 3750, 2400, -2, 650.84)
    add(make_card(IMG["kew"], 450), 3750, 2950, -2, 655.49)
    add(make_paper([('THOUSANDS OF PAGES', 36)], 550, 300), 4350, 2950, 2, 655.49)
    add(make_paper([('NEVER FORMALLY CLOSED', 32), ('SIMPLY ARCHIVED', 32)], 600, 350), 3750, 3400, -2, 660.59)
    add(make_paper([('FIVE NAMES', 40), ('FIVE DATES', 40)], 600, 350), 4350, 3400, 2, 673.64)
    # seven stamps in the whole film. ERASED / RESIGNED land on the paper
    # the narration is about (proof fix). KILLED (user rule 2026-11-28
    # ~01:17 PST) lands on the PLACE picture for each of the five canonical
    # murders, at the moment the narration reports the killing (the
    # place-name word, when the camera is on that picture). The stamp
    # marks the place, never a body — no mortuary photo is used anywhere.
    # No stamp for Smith / Tabram (L31): the narration names them only as
    # disputed entries in the eleven-death file, never reports their
    # killing and never names the place of their deaths. No stamp for
    # Druitt (L33): he is a suspect whose body was pulled from the Thames,
    # not a Ripper victim. L40 only recaps the five names/dates.
    # Stamps persist — EXCEPT where the board reuses their position: a
    # stamp fades out (0.5 s, ending at t1) when the card covering its
    # position arrives, so it never sits on the wrong card (proof v03
    # found the Stride stamp on the Mitre Square plan and the RESIGNED
    # stamp on the Kelly sketch). t1=None = persists to the end of the film.
    return [(make_stamp("KILLED"), (950, 1050), -12, 87.69, None),    # Nichols — Buck's Row (position never reused)
            (make_stamp("KILLED"), (1500, 1050), -12, 102.96, None),  # Chapman — Hanbury Street (never reused)
            (make_stamp("KILLED"), (1400, 3300), -12, 235.24, 245.06),# Stride — Dutfield's Yard; mitre_plan covers it at 245.06
            (make_stamp("KILLED"), (950, 3300), -12, 245.06, 279.89), # Eddowes — Mitre Square; A THIRD OF A MILE paper covers it at 279.89
            (make_stamp("ERASED"), (2350, 600), -12, 307.0, None),
            (make_stamp("RESIGNED"), (2150, 3400), -12, 442.0, 446.06),# kelly_sketch covers it at 446.06
            (make_stamp("KILLED"), (2900, 3400), -12, 454.97, 488.24)]# Kelly — Dorset St; DIED? paper covers it at 488.24

SHAKE_TIMES = (87.69, 102.96, 235.24, 245.06, 307.0, 442.0, 454.97)  # stamp slams (shake 0.35 s, RGB split 0.2 s)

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
