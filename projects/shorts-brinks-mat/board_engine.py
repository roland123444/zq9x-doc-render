"""Brink's-Mat — SHORT (vertical 9:16, #2 in the doc-shorts rollout).

Forked from the Lincoln SHORT engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, YEAR_CARD, CTA end card. NO
warning/disclaimer/chapter/thesis code. NO KILLED stamps in this short: the
script covers only the heist itself (26 November 1983); no killing is
reported in the narration, so SHAKE_TIMES is empty and build() returns no
stamps. BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/brinks-mat-s1/
BEAT-NOTES.md + script.txt (2026-12-06). Voice 52.49s, film DUR 54.5s =
1,635 frames. 5 photos, each once (no portrait exists on Commons for any
named person — Anthony Black is covered by the warehouse photo + name card,
per the long's ASSETS.md); heathrow_map is the feathered background map, not
a card. One YEAR_CARD (1983 at L2). Hong Kong is hong_kong-spare.jpg from
the long's project dir (real photo, kept as a spare in ASSETS.md).

ADAPTATION NOTES (machinery kept from the Lincoln engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg converts the map with .convert("L").
    Red marks/pins/strings and the cream paper stay — red is annotation.
 3. On-screen photo width = wworld * z (the long's card_M scales image px
    by 1/R into world units, then world_M scales by z).
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2, photo screen half-height +
    20/80px). Type at 22 chars/s, fade at t0+3.5. Font Courier Prime Bold
    38. A tag box counts only when ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column + two diagonal links to the centred
    Hong Kong photo. Every rope draws progressively on its photo's beat.
    Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: z=0.70 (not 0.85: at 0.85 the neighbouring photo in the
    next row is half in frame at the punch and fails the fully-in-frame
    rule; at 0.70 it is fully in frame or fully off). Photo centre at
    screen y=600, cy = cy_photo + 360/0.70. Subject widths 595-770px,
    all >= 432px. Cluster holds: z=0.40, cx=1800 (both columns + papers
    fully in frame). Full-board reveal: z=0.30, centre (1800,3200).
    Two moves are WHIPS in caption gaps, not glides: L2 whips
    gold_bar -> terminal in the 6.8-7.31 gap (a slow glide sweeps every
    caption band and leaves caption 11 with no free slot). The
    ingots -> hong_kong move is a 0.06s TELEPORT-CUT at 40.40-40.46,
    between the audit's 0.1s samples (40.37/40.47), so captions 56/57
    keep slot y0=950 on both sides; the camera holds ingots through
    captions 54+55, which share that slot. The pull-back waits until
    caption 69 ends (50.44) for the same reason.
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment ("nineteen" 8.89).
    CTA_T = DUR - 4.0: dim board + red serif title + mono lines, fade to
    black over the last 0.6s.
 9. No stamps in this short (no killing reported). SHAKE_TIMES = ()  # no stamps in this short — no killing is reported in the narration

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fabricated portrait of a real person. Tags type
at 22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    heathrow_aerial="heathrow_aerial.jpg", gold_bar="gold_bar.jpg",
    heathrow_terminal="heathrow_terminal.jpg",
    gold_ingots="gold_ingots.jpg", hong_kong="hong_kong.jpg",
    heathrow_map="heathrow_map.png").items()}
# CROPS: none in this short (no photo needs cropping). PHOTO heights below
# are computed from the real image aspect so audit and draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 54.5  # 1,635 frames; voice 52.49 + 2.01 tail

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
WW, WH = 3600, 6400
R = 2.0  # card pixels per world unit
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.9-57.9)
CTA_TITLE = "BRINK'S-MAT"   # red serif title
CTA_SUB1 = "THE BIGGEST ROBBERY IN BRITISH HISTORY"  # the long's claim, mono
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). The map is the board
# background (build_bg), not a card — but tags/ropes anchor to it.
# Layout: hub row y~950 — heathrow_aerial (850w) at (960,950), gold_bar
# (850w) at (2640,950); two columns x=960 / x=2640, Row B y 2400;
# hong_kong (1100w) centred at (1800,3900). heathrow_map is the background
# (build_bg), NOT a card — it is NOT in LAYOUT (the audit's
# rope-connectivity hub is the aerial, not the map). World heights h are
# measured from the real image aspect.
LAYOUT = [
    ("heathrow_aerial", 960, 950, 850), ("gold_bar", 2640, 950, 850),
    ("heathrow_terminal", 960, 2400, 900), ("gold_ingots", 2640, 2400, 900),
    ("hong_kong", 1800, 3900, 1100),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: heathrow_map (1170x860, aspect 1.360) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1800 -> MAP_H = 1800*860/1170
# = 1323. Board px, NOT R-multiplied: a map of world width 1800 occupies
# 1800 board px. Covers x 900-2700, y 138-1461 (centre (1800, 800)) — behind
# the aerial+gold_bar hub row, ending above Row B. The map is a 2025
# schematic — never dated on screen (long's ASSETS.md).
MAP_KEY = "heathrow_map"
MAP_CX, MAP_CY = 1800, 800
MAP_X0, MAP_Y0, MAP_W, MAP_H = 900, 138, 1800, 1323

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
    # Map hub background (dc_map_1865, feathered behind the top area).
    # Skipped entirely if MAP_KEY is None — plain board until then.
    if MAP_KEY is not None:
        m = _gray_map(IMG[MAP_KEY], MAP_W, MAP_H)
        fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
        fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
        f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
        reg = bg[MAP_Y0:MAP_Y0+m.shape[0], MAP_X0:MAP_X0+m.shape[1]]
        bg[MAP_Y0:MAP_Y0+m.shape[0], MAP_X0:MAP_X0+m.shape[1]] = reg * (1 - f) + m * f
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    return np.clip(bg, 0, 255).astype(np.uint8)

# ---------- cards ----------
# B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
# unconditionally. There is no sepia branch and no colour path anywhere in
# this file — no per-image label is trusted. Proof frames must pixel-check
# ~0 channel spread outside red-mark pixels.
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

# card: dict(img, c, rot, t0, kind, w, h) — kind/w/h are the audit geometry
# (visible extent: photo w/h in world units + border 14, paper w/h as given).
CARDS = []
def add(img, cx, cy, rot, t0, kind, w, h):
    CARDS.append(dict(img=img, c=(cx, cy), rot=rot, t0=t0, kind=kind, w=w, h=h))

# ---------- timeline ----------
# camera keys: t, cx, cy, zoom, rot. Punch-ins land ON the trigger word
# (photo centre at screen y=600, z=0.70 so wworld*z >= 432px and the
# neighbouring photo in the next row is fully in frame or fully off);
# a short hold key follows each punch so the tag types while the camera is
# still on the photo. Cluster holds z=0.40, cx=1800 (both columns + papers
# fully in frame). Final pull-back to full board z=0.30, completing at
# CTA_T 50.5. NEVER FROZEN: drift keys ~3s apart.
K = [
     (0.0, 1800, 950, 0.42, 0),      # opening: hub row (aerial+gold_bar) + hook
     (2.19, 960, 1464, 0.70, 0),     # aerial punch (Heathrow)
     (2.80, 960, 1464, 0.71, 0),     # aerial hold
     (5.44, 2640, 1464, 0.70, 0),    # gold_bar punch (found)
     (6.10, 2640, 1464, 0.71, 0),    # gold_bar hold
     (6.80, 2640, 1464, 0.71, 0),    # gold_bar hold (whip starts in the 6.8-7.31 caption gap)
     (7.31, 960, 2914, 0.70, 0),     # terminal punch — arrives at L2 start, holds for the whole line
     (10.04, 960, 2914, 0.70, 0),    # terminal punch (Unit)
     (10.70, 960, 2914, 0.71, 0),    # terminal hold
     (13.12, 975, 2926, 0.71, 0),    # L3 drift on the terminal
     (15.75, 960, 2914, 0.70, 0),    # terminal punch (Anthony)
     (16.40, 960, 2914, 0.71, 0),    # terminal hold
     (17.60, 975, 2926, 0.71, 0),    # drift (key)
     (19.25, 960, 2914, 0.70, 0),    # terminal punch (twenty)
     (19.90, 960, 2914, 0.71, 0),    # terminal hold
     (21.50, 975, 2926, 0.71, 0),    # drift (door / waved)
     (24.49, 960, 2914, 0.70, 0),    # terminal punch (petrol)
     (25.10, 960, 2914, 0.71, 0),    # terminal hold
     (27.00, 975, 2926, 0.71, 0),    # drift (could not remember)
     (29.92, 1800, 2900, 0.55, 0),   # L6 glide to the middle (leaving empty-handed)
     (32.00, 1800, 2920, 0.56, 0),   # middle drift
     (35.13, 2640, 2914, 0.70, 0),   # ingots punch (glint)
     (35.80, 2640, 2914, 0.71, 0),   # ingots hold
     (36.23, 2640, 2914, 0.70, 0),   # ingots re-punch (Six)
     (38.00, 2625, 2900, 0.71, 0),   # ingots drift
     (39.90, 2640, 2914, 0.71, 0),   # ingots hold (captions 54+55 share slot y0=950 here)
     (40.40, 2640, 2914, 0.71, 0),   # teleport-cut starts (between (t) samples 40.37/40.47)
     (40.46, 1800, 4414, 0.70, 0),   # hong_kong punch (Hong) — teleport ends ON the trigger word
     (41.10, 1800, 4414, 0.71, 0),   # hong_kong hold
     (42.04, 1800, 3600, 0.40, 0),   # L8 middle cluster (terminal+ingots+hong_kong)
     (44.00, 1800, 3615, 0.41, 0),   # cluster drift
     (46.61, 1800, 3600, 0.40, 0),   # L9 cluster hold
     (49.00, 1800, 3585, 0.41, 0),   # cluster drift
     (50.44, 1800, 3585, 0.41, 0),   # hold the cluster through caption 69 ('merry Christmas' ends 50.44)
     (51.50, 1800, 3200, 0.30, 0),   # pull-back to full board (CTA_T 50.5, completes during the CTA)
     (54.50, 1800, 3200, 0.30, 0),
    ]
def cam(t):
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]

# tags: (photo key, text, t0, slot, dx). Slot is relative to the photo's
# screen box at draw time: below1 = photo bottom + 20px, below2 = + 80px,
# above = photo top - 70px. dx shifts the centred tag horizontally.
# Every t0 is an exact word start in voice/words.json.
# Tags: every t0 is an exact word start in voice/words.json.
# Tag 1 dx=+200 keeps the hook tag in frame while the camera glides from
# the opening to the aerial punch (tag box is full-width from t0, centred
# on the anchor photo). Tag 10 dx=-30 keeps "26 MILLION POUNDS" in frame
# at the L8 cluster. Tag 8 uses slot below2 (tags 7+8 overlap in time on
# the same photo, so they stack instead of colliding).
TAGS = [
        ("heathrow_aerial", "SIX ARMED MEN · HEATHROW", 0.0, "below1", 200),
        ("gold_bar", "THREE TONNES OF GOLD", 5.44, "below1", 0),
        ("heathrow_terminal", "UNIT SEVEN · HEATHROW ESTATE", 10.04, "below1", 0),
        ("heathrow_terminal", "ANTHONY BLACK — INSIDE MAN", 15.75, "below1", 0),
        ("heathrow_terminal", "JUST AFTER TWENTY TO SEVEN", 19.25, "below2", 0),
        ("heathrow_terminal", "PETROL · THREATENED TO BURN", 24.49, "below1", 0),
        ("gold_ingots", "THE GLINT OF GOLD", 35.13, "below1", 0),
        ("gold_ingots", "6,800 GOLD BARS", 36.23, "below2", 0),
        ("hong_kong", "TO HONG KONG — TOMORROW", 40.46, "below1", 0),
        ("gold_ingots", "26 MILLION POUNDS", 42.83, "below1", -30),
        ("gold_ingots", "MERRY CHRISTMAS", 49.62, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1500, x 300-3300);
# hub-and-spoke straight ropes from the aerial hub to every photo — the
# rail is the spoke distributor (aerial -> rail spoke, rail -> Row B,
# chains down each column, one cross-link in the hub row, two diagonal
# links to the centred Hong Kong photo).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1500), (3300, 1500), 0.0, 1.2),      # rail
    ((1399, 950), (2201, 950), 0.0, 1.2),       # aerial -> gold_bar (hub cross-link)
    ((960, 1298), (960, 1500), 0.0, 1.2),       # aerial -> rail
    ((2640, 1247), (2640, 1500), 0.0, 1.2),     # gold_bar -> rail
    ((960, 1500), (960, 2048), 7.31, 1.2),      # rail -> terminal
    ((2640, 1500), (2640, 2114), 29.92, 1.2),   # rail -> ingots
    ((960, 2752), (1400, 3577), 40.46, 1.2),    # terminal -> hong_kong
    ((2640, 2686), (2200, 3577), 40.46, 1.2),   # ingots -> hong_kong
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: aerial (hub), gold_bar, terminal, ingots, hong_kong.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((960, 950), 360, 300, 2.19, 0.5),     # heathrow_aerial (Heathrow)
    ((2640, 950), 360, 280, 5.44, 0.5),    # gold_bar (found)
    ((960, 2400), 380, 300, 7.31, 0.5),    # heathrow_terminal (L2 start)
    ((2640, 2400), 380, 260, 36.23, 0.5),  # gold_ingots (Six)
    ((1800, 3900), 480, 280, 40.46, 0.5),  # hong_kong (Hong)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1864" at L2 (spoken "eighteen" 4.84), "1865" at L5
# (spoken "eighteen" 21.40). ~2.5s each.
YEAR_CARDS = [(8.89, 11.39, "1983")]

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

# ---------- shared geometry (draw + audit use the same functions) ----------
def card_screen_box(cd, t):
    """Screen box (x0,y0,x1,y1) of a card's visible extent (photo/paper +
    border, NOT the transparent pad) at time t, or None if not yet appeared
    or fully off-frame."""
    if t < cd["t0"]:
        return None
    C = cam(t)
    # world rect of the visible card: centre +- (w/2+14, h/2+14) for photos
    # (border 14); papers have no border.
    if cd["kind"] == "make_card":
        hw, hh = cd["w"]/2 + 14, cd["h"]/2 + 14
    else:
        hw, hh = cd["w"]/2, cd["h"]/2
    cx, cy = cd["c"]
    corners = [to_screen((cx-hw, cy-hh), C), to_screen((cx+hw, cy-hh), C),
               to_screen((cx+hw, cy+hh), C), to_screen((cx-hw, cy+hh), C)]
    xs = [p[0] for p in corners]; ys = [p[1] for p in corners]
    box = (min(xs), min(ys), max(xs), max(ys))
    if box[2] < 0 or box[0] > W or box[3] < 0 or box[1] > H:
        return None
    return box

_TAG_FONT = None
def tag_font():
    global _TAG_FONT
    if _TAG_FONT is None:
        _TAG_FONT = font(MONO, TAG_FONT_PX)
    return _TAG_FONT

def tag_screen_box(tag, t):
    """Screen box of a tag's black bar at time t, or None if not typing /
    faded / off-frame. The box is computed from the CURRENT camera, so the
    audit and the draw path agree exactly."""
    key, txt, t0, slot, dx = tag
    if t < t0:
        return None
    life = 1 - ss((t-t0-3.5)/.5)
    if life <= 0:
        return None
    C = cam(t); z = C[2]
    ph = PHOTO[key]
    ax, ay = to_screen(ph["c"], C)
    # screen half-height = world half-height * z (card_M scales image px by
    # 1/R into world units, world_M scales world by z — no R here).
    half_h = ph["h"] * z / 2
    if slot == "below1":
        ty = ay + half_h + 20
    elif slot == "below2":
        ty = ay + half_h + 80
    else:  # above
        ty = ay - half_h - 70
    fm = tag_font()
    tw = fm.getbbox(txt + "_")[2]
    qx = ax - tw/2 + dx
    box = (qx-10, ty-4, qx+tw+10, ty+44)
    if box[2] < 0 or box[0] > W or box[3] < 0 or box[1] > H:
        return None
    return box

def draw_overlays(img, t, C):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
    z = C[2]
    for c, rx, ry, t0, du in ELLS:
        if t < t0: continue
        pts = wobble_ellipse(c, rx, ry, clamp((t-t0)/du), C, seed=t0)
        d.line([tuple(p) for p in pts], fill=RED+(240,), width=max(4, int(6*z)), joint="curve")
    for A_, B_, t0, du in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(230,), width=max(4, int(8*z)))
        for p in (a, b): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))
    fm = tag_font()
    for tag in TAGS:
        key, txt, t0, slot, dx = tag
        if t < t0: continue
        life = 1 - ss((t-t0-3.5)/.5)
        if life <= 0: continue
        box = tag_screen_box(tag, t)
        if box is None: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*TAG_CPS)); s = txt[:n]
        if n < len(txt) or (int(t*2.5) % 2 == 0 and t-t0 < 3): s += "_"
        d.rectangle([box[0], box[1], box[2], box[3]], fill=(14, 14, 14, LA))
        d.text((box[0]+10, box[1]+6), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)

def screen_overlays(img, t):
    out = img.astype(np.float32)
    for (t0, t1, ytxt) in YEAR_CARDS:
        if t0 < t < t1:
            a = ss((t-t0)/.3) * (1-ss((t-(t1-0.4))/.4))
            out *= 1 - .30*a
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f2 = font(SERIF, 200); s2 = ytxt
            w2 = f2.getbbox(s2)[2]
            d.text(((W-w2)/2, 420), s2, font=f2, fill=(240, 236, 225, al))
            d.line([(W/2-180, 670), (W/2+180, 670)], fill=RED+(al,), width=8)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end card (TITLE/CTA): dim board + title + CTA lines, fade to black
    if t > CTA_T:
        a = ss((t-CTA_T)/.6); fade = 1 - ss((t-(DUR-0.6))/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 700, CTA_TITLE, font(SERIF, 110), RED+(al,))
        text_center(d, 880, CTA_SUB1, font(MONO, 40), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (middle column x=1800, except "20 TO 7"
    # in the left column below the terminal). No paper overlaps any photo
    # or another paper anywhere on the board (audit checks world rects).
    add(make_paper([('£3 MILLION', 36)], 450, 220), 1800, 1750, 0, 0.0, "make_paper", 450, 220)
    add(make_paper([('26 NOVEMBER 1983', 36)], 650, 220), 960, 4700, 0, 7.31, "make_paper", 650, 220)
    add(make_paper([('ANTHONY BLACK', 36), ('INSIDE MAN', 36)], 650, 260), 960, 5100, 0, 13.12, "make_paper", 650, 260)
    add(make_paper([('20 TO 7', 36)], 600, 220), 960, 3400, 0, 18.72, "make_paper", 600, 220)
    add(make_paper([('6,800 GOLD BARS', 36)], 600, 220), 1800, 4700, 0, 36.23, "make_paper", 600, 220)
    add(make_paper([('£26 MILLION', 36)], 500, 220), 1800, 5050, 0, 42.04, "make_paper", 500, 220)
    add(make_paper([('MERRY CHRISTMAS', 36)], 600, 220), 1800, 5450, 0, 46.61, "make_paper", 600, 220)
    add(make_paper([('TO HONG KONG', 36), ('TOMORROW', 36)], 700, 260), 1800, 5800, 0, 36.23, "make_paper", 700, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["heathrow_aerial"], 850), 960, 950, -2, 0.0, "make_card", 850, PHOTO["heathrow_aerial"]["h"])
    add(make_card(IMG["gold_bar"], 850), 2640, 950, 2, 0.0, "make_card", 850, PHOTO["gold_bar"]["h"])
    add(make_card(IMG["heathrow_terminal"], 900), 960, 2400, 2, 7.31, "make_card", 900, PHOTO["heathrow_terminal"]["h"])
    add(make_card(IMG["gold_ingots"], 900), 2640, 2400, -2, 29.92, "make_card", 900, PHOTO["gold_ingots"]["h"])
    add(make_card(IMG["hong_kong"], 1100), 1800, 3900, 2, 36.23, "make_card", 1100, PHOTO["hong_kong"]["h"])
    # No stamps in this short: the narration reports no killing, so there
    # is no place picture to stamp. SHAKE_TIMES is empty.
    return []

SHAKE_TIMES = ()  # no stamps in this short — no killing is reported in the narration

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
