"""Spartacus — SHORT (vertical 9:16). Second doc short; Lincoln pilot pattern.

Forked from projects/shorts-lincoln/board_engine.py (topic-agnostic template).
ONE continuous camera over one 3600x6400 board world (9:16 exactly), typewriter
tags, red rope network, KILLED stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master. Renders on
GitHub only; never run locally.

Voice 56.52s, film DUR 58.5s = 1,755 frames (voice + 1.98s tail). 14 photos,
each once; spartacus_map is the feathered background map, not a card. Two
YEAR_CARDs (73 BC at L2, 71 BC at L7), two KILLED stamps (Sele river, Appian
Way — both place photos, never bodies). Facts per BEAT-NOTES.md (long script +
FACT-NOTES claim numbers); disputed claims used only as agreed/attributed.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    foyatier_spartacus="foyatier_spartacus.jpg", barrias_spartacus="barrias_spartacus.jpg",
    capua_amphitheatre="capua_amphitheatre.jpg", ludus_magnus="ludus_magnus.jpg",
    vesuvius="vesuvius.jpg", vesuvius_crater="vesuvius_crater.jpg",
    forum="forum.jpg", gladiator_mosaic="gladiator_mosaic.jpg",
    alps="alps.jpg", falzarego_snow="falzarego_snow.jpg",
    crassus="crassus.jpg", reggio="reggio.jpg",
    sele_river="sele_river.jpg", appian_way="appian_way.jpg",
    spartacus_map="spartacus_map.png").items()}
# Crops (briefed): surratt_house tight on the upper floors (modern van /
# shopfront / AC units at the bottom are OUT); hanging_1865 tight on the
# gallows + wall-top soldiers (empty sky / foreground OUT). PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.5  # 1,755 frames; voice 56.52 + 1.98 tail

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.5-58.5)
CTA_TITLE = "SPARTACUS"   # red serif title
CTA_SUB1 = "THE SLAVE WHO SCARED ROME TO DEATH"  # the long's title, mono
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
# Layout (brief): hub row y~800 — booth (700w) at (1200,800), lincoln_1865
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# dc_map_1865 is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is Booth, not the map). World heights h
# are measured from the real (cropped where CROPS applies) image aspect.
LAYOUT = [
    ("foyatier_spartacus", 1200, 800, 700), ("barrias_spartacus", 2400, 800, 600),
    ("capua_amphitheatre", 900, 1900, 600), ("ludus_magnus", 2700, 1900, 500),
    ("vesuvius", 900, 2700, 600), ("vesuvius_crater", 2700, 2700, 500),
    ("forum", 900, 3500, 600), ("gladiator_mosaic", 2700, 3500, 500),
    ("alps", 900, 4300, 600), ("falzarego_snow", 2700, 4300, 500),
    ("crassus", 900, 5100, 500), ("reggio", 2700, 5100, 600),
    ("sele_river", 900, 5900, 600), ("appian_way", 2700, 5900, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: spartacus_map (483x585, aspect 1.21) feathered behind the top
# area. MAP_W=1000 -> MAP_H = 1000*585/483 = 1211. Board px, NOT
# R-multiplied. Covers x 1300-2300, y 190-1401 (centre (1800, 795)) — behind
# the Spartacus-statue hub row, ending above Row A.
MAP_KEY = "spartacus_map"
MAP_CX, MAP_CY = 1800, 795
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1300, 190, 1000, 1211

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
# (photo centre at screen y=600, z chosen so wworld*z >= 432px, photo fully
# in frame); a short hold key follows each fast L3 punch so the tag types
# while the camera is still on the photo. Cluster holds z=0.44, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera (brief: start on the Booth+Lincoln top row + hook z~0.55; glide down;
# punch-in z 0.85-1.0 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.43 for both columns to fit fully in frame at 1080 wide —
# the brief's 0.5-0.6 applies to single-column holds); pull-back to full
# board z=0.30 completes at 55.5 (CTA text appears at CTA_T over the settling
# board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips (noted in PROOF-REPORT): L7 "Lincoln" (35.32) is NOT
# re-punched — a whip to the top row and back inside 0.65s would break the
# glide; Lincoln was punched at its L1 naming. L9 Mary (50.16) / Powell
# (51.27) / Atzerodt (53.19) are NOT re-punched — punched at first naming;
# L9 punches hanging (49.51) then herold (52.14), then the Row E/F cluster.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: statue hub row + hook
     (0.50, 1200, 1224, 0.85, 0),    # foyatier punch (crucified)
     (1.1, 1200, 1224, 0.86, 0),     # foyatier hold
     (4.10, 2400, 1224, 0.85, 0),    # barrias punch (Spartacus)
     (4.7, 2400, 1224, 0.86, 0),     # barrias hold
     (6.0, 1650, 1000, 0.50, 0),     # pull-back to top row
     (8.0, 1800, 1500, 0.60, 0),     # glide down (year card 73 BC on screen)
     (9.48, 900, 2309, 0.88, 0),     # capua punch (Capua)
     (10.1, 900, 2309, 0.89, 0),     # capua hold
     (11.74, 2700, 2300, 0.90, 0),   # ludus punch (kitchen)
     (12.3, 2700, 2300, 0.91, 0),    # ludus hold
     (12.95, 1800, 2100, 0.60, 0),   # L3 glide toward vesuvius
     (13.66, 900, 3109, 0.88, 0),    # vesuvius punch (Vesuvius)
     (14.3, 900, 3109, 0.89, 0),     # vesuvius hold
     (16.52, 2700, 3100, 0.90, 0),   # crater punch (climbed)
     (17.2, 2700, 3100, 0.91, 0),    # crater hold
     (19.0, 1800, 2900, 0.60, 0),    # glide toward forum
     (20.92, 900, 3909, 0.88, 0),    # forum punch (victory)
     (21.6, 900, 3909, 0.89, 0),     # forum hold
     (24.18, 2700, 3900, 0.90, 0),   # mosaic punch (seventy)
     (24.8, 2700, 3900, 0.91, 0),    # mosaic hold
     (26.5, 1800, 4200, 0.43, 0),    # L5 glide toward alps
     (28.08, 900, 4709, 0.88, 0),    # alps punch (Alps)
     (28.7, 900, 4709, 0.89, 0),     # alps hold
     (29.69, 2700, 4700, 0.90, 0),   # falzarego punch (turned)
     (30.3, 2700, 4700, 0.91, 0),    # falzarego hold
     (32.0, 1800, 4200, 0.44, 0),    # L5 tail cluster Rows C/D
     (34.28, 900, 5509, 0.88, 0),    # crassus punch (Crassus)
     (35.0, 900, 5509, 0.89, 0),     # crassus hold
     (37.63, 2700, 5500, 0.90, 0),   # reggio punch (walled)
     (38.3, 2700, 5500, 0.91, 0),    # reggio hold
     (40.0, 2700, 5510, 0.87, 0),    # reggio drift
     (41.38, 1800, 5800, 0.43, 0),   # L7 cluster Rows E/F
     (43.37, 900, 6309, 0.88, 0),    # sele punch (Silarus)
     (44.0, 900, 6309, 0.89, 0),     # sele hold
     (46.0, 900, 6310, 0.88, 0),     # sele drift (fell fighting)
     (48.0, 900, 6300, 0.89, 0),     # sele drift 2
     (49.55, 2700, 6300, 0.90, 0),   # appian punch (Appian)
     (50.1, 2700, 6300, 0.91, 0),    # appian hold
     (51.0, 1800, 5800, 0.43, 0),    # L8 cluster Rows E/F
     (52.9, 1800, 5800, 0.44, 0),    # cluster drift
     (53.5, 1800, 5800, 0.44, 0),    # hold the L8 cluster through "crucified him"
     (54.5, 1800, 5800, 0.44, 0),    # hold the cluster through CTA_T (captions 65/66 sit in a static band)
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (58.5, 1800, 3200, 0.30, 0),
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
# Tags (brief): every t0 is an exact word start in voice/words.json.
# Tag 2 dx=+150 and tag 7 dx=-100 keep the tag in frame while the camera
# glides (tag box is full-width from t0, centred on the anchor photo).
# Tag 4 anchors mary_surratt (named first in its line); tag 5 t0 is "road"
# (23.07, the campbell punch) and tag 6 t0 is "Appomattox" (28.72, its
# punch) — both type while the camera is settled on their photo.
TAGS = [
        ("foyatier_spartacus", "SIX THOUSAND CRUCIFIED", 0.0, "below1", 0),
        ("barrias_spartacus", "THE SLAVE WHO SCARED ROME", 4.10, "below1", 0),
        ("capua_amphitheatre", "73 BC — CAPUA", 9.48, "below1", 0),
        ("vesuvius", "MOUNT VESUVIUS", 13.66, "below1", 0),
        ("gladiator_mosaic", "SEVENTY THOUSAND SLAVES", 24.18, "above", 0),
        ("alps", "THE ALPS — OPEN BEFORE HIM", 28.08, "below1", 0),
        ("crassus", "CRASSUS — RICHEST MAN IN ROME", 34.28, "below1", 0),
        ("sele_river", "SILARUS — 71 BC", 43.37, "below1", 0),
        ("appian_way", "CRUCIFIED ALONG THE APPIAN WAY", 49.55, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes (brief): horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the Booth hub to every photo — the rail
# is the spoke distributor (Booth -> rail spoke, rail -> Row A, chains down
# each column, one cross-link at Row A, Booth -> Lincoln opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1500), (3300, 1500), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # foyatier -> barrias (hub pair)
    ((1200, 1437), (1200, 1500), 0.0, 1.2),     # foyatier -> rail
    ((2400, 1214), (2400, 1500), 0.0, 1.2),     # barrias -> rail
    ((900, 1500), (900, 1686), 7.15, 1.2),      # rail -> capua
    ((2700, 1500), (2700, 1719), 7.15, 1.2),    # rail -> ludus
    ((900, 2114), (900, 2486), 12.95, 1.2),     # capua -> vesuvius
    ((2700, 2081), (2700, 2311), 12.95, 1.2),   # ludus -> crater
    ((900, 2914), (900, 3321), 20.5, 1.2),      # vesuvius -> forum
    ((2700, 3089), (2700, 3319), 20.5, 1.2),    # crater -> mosaic
    ((900, 3679), (900, 4086), 25.51, 1.2),     # forum -> alps
    ((2700, 3681), (2700, 4149), 25.51, 1.2),   # mosaic -> falzarego
    ((900, 4514), (900, 4708), 33.8, 1.2),      # alps -> crassus
    ((2700, 4451), (2700, 4893), 33.8, 1.2),    # falzarego -> reggio
    ((900, 5492), (900, 5661), 41.38, 1.2),     # crassus -> sele
    ((2700, 5307), (2700, 5691), 41.38, 1.2),   # reggio -> appian
    ((1214, 1900), (2436, 1900), 7.15, 1.2),    # cross-link Row A
    ((1214, 2700), (2436, 2700), 12.95, 1.2),   # cross-link Row B
    ((1214, 3500), (2436, 3500), 20.5, 1.2),    # cross-link Row C
    ((1214, 4300), (2436, 4300), 25.51, 1.2),   # cross-link Row D
    ((1164, 5100), (2386, 5100), 33.8, 1.2),    # cross-link Row E
    ((1214, 5900), (2386, 5900), 41.38, 1.2),   # cross-link Row F
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals (brief): booth (hub), lincoln_1865, fords_theatre, hanging_1865.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 320, 550, 0.89, 0.5),    # foyatier (crucified)
    ((2400, 800), 260, 300, 4.10, 0.5),    # barrias (Spartacus)
    ((900, 1900), 260, 180, 9.48, 0.5),    # capua
    ((900, 2700), 260, 180, 13.66, 0.5),   # vesuvius
    ((900, 4300), 260, 180, 28.08, 0.5),   # alps
    ((900, 5100), 220, 320, 34.28, 0.5),   # crassus (tall portrait)
    ((900, 5900), 260, 200, 43.37, 0.5),   # sele river
    ((2700, 5900), 260, 180, 49.55, 0.5),  # appian way
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "73 BC" at L2 (spoken "seventy-three" 7.25), "71 BC" at L7
# (spoken "seventy-one" 41.48). ~2.5s each.
YEAR_CARDS = [(7.0, 8.2, "73 BC"), (41.38, 43.88, "71 BC")]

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
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column). Paper 1 is 900 wide (two lines) — it fits the
    # middle gap (1350-2250 clears both columns; y 1470-1730 clears the hub
    # row bottom 1437 and Row A tops).
    add(make_paper([('SIX THOUSAND', 36), ('CRUCIFIED', 36)], 900, 260), 1800, 1600, 0, 7.15, "make_paper", 900, 260)
    add(make_paper([('73 BC', 36), ('CAPUA', 36)], 500, 220), 1800, 2300, 0, 7.15, "make_paper", 500, 220)
    add(make_paper([('SEVENTY', 36), ('THOUSAND', 36)], 500, 220), 1800, 3900, 0, 20.5, "make_paper", 500, 220)
    add(make_paper([('WALLED OFF', 36), ('THE CAGE', 36)], 500, 220), 1800, 2600, 0, 33.8, "make_paper", 500, 220)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["foyatier_spartacus"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["foyatier_spartacus"]["h"])
    add(make_card(IMG["barrias_spartacus"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["barrias_spartacus"]["h"])
    add(make_card(IMG["capua_amphitheatre"], 600), 900, 1900, 2, 7.15, "make_card", 600, PHOTO["capua_amphitheatre"]["h"])
    add(make_card(IMG["ludus_magnus"], 500), 2700, 1900, -2, 7.15, "make_card", 500, PHOTO["ludus_magnus"]["h"])
    add(make_card(IMG["vesuvius"], 600), 900, 2700, 2, 12.95, "make_card", 600, PHOTO["vesuvius"]["h"])
    add(make_card(IMG["vesuvius_crater"], 500), 2700, 2700, -2, 12.95, "make_card", 500, PHOTO["vesuvius_crater"]["h"])
    add(make_card(IMG["forum"], 600), 900, 3500, 2, 20.5, "make_card", 600, PHOTO["forum"]["h"])
    add(make_card(IMG["gladiator_mosaic"], 500), 2700, 3500, -2, 20.5, "make_card", 500, PHOTO["gladiator_mosaic"]["h"])
    add(make_card(IMG["alps"], 600), 900, 4300, 2, 25.51, "make_card", 600, PHOTO["alps"]["h"])
    add(make_card(IMG["falzarego_snow"], 500), 2700, 4300, -2, 25.51, "make_card", 500, PHOTO["falzarego_snow"]["h"])
    add(make_card(IMG["crassus"], 500), 900, 5100, 2, 33.8, "make_card", 500, PHOTO["crassus"]["h"])
    add(make_card(IMG["reggio"], 600), 2700, 5100, -2, 33.8, "make_card", 600, PHOTO["reggio"]["h"])
    add(make_card(IMG["sele_river"], 600), 900, 5900, 2, 41.38, "make_card", 600, PHOTO["sele_river"]["h"])
    add(make_card(IMG["appian_way"], 600), 2700, 5900, -2, 41.38, "make_card", 600, PHOTO["appian_way"]["h"])
    # Two KILLED stamps, both on place photos, never bodies. Both persist.
    return [(make_stamp("KILLED"), (900, 5900), -12, 44.91, None),    # Sele river — Spartacus fell fighting, body never found
            (make_stamp("KILLED"), (2700, 5900), -12, 49.55, None)]   # Appian Way — six thousand crucified

SHAKE_TIMES = (44.91, 49.55)  # stamp slams: KILLED Sele (fell) + KILLED Appian (Appian); shake 0.35 s, RGB split 0.2 s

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
