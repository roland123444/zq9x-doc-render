"""Jack the Ripper — SHORT 1 (vertical 9:16 pilot). Board engine forked from
the Jack the Ripper LONG's board_engine.py (projects/jack-doc), adapted to
vertical shorts. ONE continuous camera over one 3600x6400 board world
(9:16 exactly — compact, no strips), 13 photos (map hub + 12 cards, each
used exactly once), typewriter tags, red rope network, 2 KILLED stamps,
2 YEAR_CARDs "1888", CTA end card. NO warning/disclaimer/chapter/thesis
code — deleted, not left dead. BGR frames, CRF 18 master. Renders on
GitHub only; never run locally.

Film: DUR 57.0 (1,710 frames; voice 55.0 + 2.0 tail). Film time == voice
time (no cards prepend). Voice: Kokoro am_liam, words.json in voice/.

ADAPTATION NOTES (long's rendering machinery kept as-is except where forced):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION (user rule): make_card converts EVERY image to pure
    grayscale unconditionally (.convert("L").convert("RGB")); the sepia
    branch is GONE. build_bg converts the Whitechapel OS map with
    .convert("L") unconditionally. Red marks/pins/strings/stamps and the
    cream paper stay — red is annotation, not a photo.
 3. build_bg(): the Whitechapel OS map (1863x1269, aspect 1.468) pasted at
    natural aspect, 1600x1090 board px at (1000,235) — the map hub. Board px,
    NOT R-multiplied: a map of world width 1600 occupies 1600 board px.
    Covers x 1000-2600, y 235-1325 (centre (1800,780)). No Booth
    map, no chapter panels.
 4. Cards appear at LINE starts (not trigger words): the five portraits all
    drop in at L3 start (9.84) so each punch-in lands on a fully opaque
    photo; later photos drop in at their line start. Camera punch keys land
    ON the trigger word; a short hold key follows each fast L3 punch so the
    tag types while the camera is still on the photo.
 5. Tags: anchor = photo centre (or map centre); the tag box is computed
    from the CURRENT camera at draw time (slot below1/below2/above, photo
    screen half-height + 20/80px), so a tag always sits just under/over its
    photo whatever the drift. No leader lines (they would cross the photo).
    Type at 22 chars/s, fade at t0+3.5. Font Courier Prime Bold 38. A tag
    box counts only when ENTIRELY off-frame (strict rule) — loose margins
    hid off-frame collisions.
 6. Ropes: straight hub-and-spoke (reference board style) — a horizontal
    red rail under the map (y=1380) + vertical chains down each column
    (each photo linked to the one above it) + one cross-link at Row A.
    Every rope draws progressively on its photo's beat. Width
    max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (photo in the upper frame, the
    caption band y~1350-1460 stays clear), z chosen so the subject is
    >=432px wide on screen (screen width = wworld * z — the long's card_M
    scales image px by 1/R into world units, then world_M scales by z;
    the brief's "wworld*R*z" overstates this 2x and is NOT used).
    Cluster holds: z=0.43, cx=1800 (both columns + papers fully in frame).
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD "1888": screen overlay (chapter-card mechanics), big bold
    serif + red underline (text y=420, underline y=670), at L1 (0.3-2.8,
    covers the spoken "eighteen" at 2.46) and L8 (46.36-48.86). CTA_T 53.0:
    dim board + red serif "JACK THE RIPPER" + mono lines, fade to black
    over the last 0.6s.
 9. Stamps: exactly 2 KILLED — bucks_row at L3 (Nichols, 10.79),
    mitre_square at L5 (Mitre, 29.07). Place photos only, never bodies.
    Both persist (positions never reused).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page (only the verified-safe crops in assets/ — the full
pages live in sources/ and must never enter the IMG dict). Tags type at
22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    whitechapel_map="whitechapel_map.jpg",
    bucks_row="bucks_row.jpg", hanbury_street="hanbury_street.jpg",
    chapman_1869="chapman_1869.jpg", stride_portrait="stride_portrait.jpg",
    eddowes_portrait="eddowes_portrait.jpg", kelly_sketch="kelly_sketch.jpg",
    dear_boss_1="dear_boss_1.jpg", mitre_square="mitre_square.jpg",
    graffito="graffito.jpg", from_hell="from_hell.jpg",
    macnaghten="macnaghten.jpg", kew="kew.jpg").items()}

W, H, FPS = 1080, 1920, 30
DUR = 57.0  # 1,710 frames; voice 55.0 + 2.0 tail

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
CTA_T = 53.0  # end card: dim board + title + CTA, last ~4s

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
LAYOUT = [
    ("whitechapel_map", 1800, 780, 1600),
    ("bucks_row", 900, 1900, 550), ("hanbury_street", 900, 2880, 550),
    ("eddowes_portrait", 900, 3600, 500), ("mitre_square", 900, 4350, 650),
    ("from_hell", 900, 5150, 500), ("kelly_sketch", 900, 5980, 500),
    ("chapman_1869", 2700, 1900, 500), ("stride_portrait", 2700, 2850, 500),
    ("dear_boss_1", 2700, 3600, 500), ("graffito", 2700, 4450, 500),
    ("macnaghten", 2700, 5320, 450), ("kew", 2700, 6000, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# map placement in board px (build_bg): centre (1800,780), 1600x1090 world
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1090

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
    m = _gray_map(IMG["whitechapel_map"], MAP_W, MAP_H)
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
K = [
     (0.0, 1800, 900, 0.55, 0),
     (4.5, 1800, 890, 0.56, 0),
     (5.07, 1800, 850, 0.55, 0),     # L2
     (9.0, 1800, 840, 0.56, 0),
     (10.79, 900, 2350, 0.80, 0),    # bucks punch (Nichols)
     (11.2, 900, 2343, 0.81, 0),     # bucks hold
     (11.56, 2700, 2309, 0.88, 0),   # chapman punch
     (12.3, 2700, 2302, 0.89, 0),    # chapman hold
     (12.66, 2700, 3259, 0.88, 0),   # stride punch
     (13.3, 2700, 3252, 0.89, 0),    # stride hold
     (13.55, 2700, 3252, 0.89, 0),   # stride hold (red rope stays in frame at 13.5)
     (13.67, 900, 4009, 0.88, 0),    # eddowes punch
     (14.3, 900, 4002, 0.89, 0),     # eddowes hold
     (14.8, 900, 4002, 0.89, 0),     # eddowes hold (caption 19 needs a free band until 14.81; kelly sweeps in only after)
     (15.11, 900, 6389, 0.88, 0),    # kelly punch
     (16.5, 900, 6382, 0.89, 0),     # kelly hold into L4
     (18.3, 900, 6382, 0.89, 0),     # kelly hold (whip to dear_boss only at 18.3)
     (18.94, 2700, 4009, 0.88, 0),   # dear_boss punch (letter)
     (21.0, 2700, 4002, 0.89, 0),    # dear_boss drift (JACK THE RIPPER tag 22.63)
     (23.3, 2700, 4002, 0.89, 0),    # dear_boss hold (tag stays in frame)
     (23.90, 1800, 4200, 0.43, 0),   # L5 pull-back cluster C/D
     (26.41, 900, 4754, 0.89, 0),    # mitre punch (Stride, L5)
     (28.5, 900, 4747, 0.90, 0),     # mitre drift (Mitre 29.07, stamp 29.07)
     (31.99, 2700, 4859, 0.88, 0),   # graffito punch (Goulston)
     (34.5, 2700, 4852, 0.89, 0),    # graffito drift (washed 35.08)
     (38.3, 2700, 4852, 0.89, 0),    # graffito hold (rope stays in frame at 36.5-37.5)
     (38.6, 2700, 4852, 0.89, 0),    # graffito hold (caption 50 needs a free band until 38.79; from_hell sweeps in only after)
     (38.79, 900, 5559, 0.88, 0),    # from_hell punch (third letter)
     (42.0, 900, 5552, 0.89, 0),     # from_hell drift (kidney 42.48, hell 43.81)
     (44.3, 900, 5552, 0.89, 0),     # from_hell hold (oval stays in frame at 43.5-44.0)
     (44.82, 2700, 5687, 0.98, 0),   # macnaghten punch (hundred)
     (47.0, 2700, 5680, 0.99, 0),    # macnaghten drift
     (49.33, 1800, 5460, 0.43, 0),   # L9 cluster E/F
     (52.5, 1800, 5460, 0.43, 0),    # L9 cluster hold (captions 66-70 need cluster framing until CTA_T; pull-back only after 53.0)
     (53.0, 1800, 5460, 0.43, 0),    # L9 cluster hold to CTA_T (event 70 spans the pull-back otherwise — no band survives the sweep)
     (53.32, 1800, 3200, 0.30, 0),   # full board (Watch)
     (57.0, 1800, 3200, 0.30, 0),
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
TAGS = [
        ("whitechapel_map", "WHITECHAPEL · 1888", 5.62, "below1", 0),
        ("bucks_row", "MARY ANN NICHOLS — 43", 10.79, "below1", 0),
        ("chapman_1869", "ANNIE CHAPMAN — 47", 11.56, "below1", 0),
        ("stride_portrait", "ELIZABETH STRIDE — 44", 12.66, "below1", 0),
        ("eddowes_portrait", "CATHERINE EDDOWES — 46", 13.67, "below1", 0),
        ("kelly_sketch", "MARY JANE KELLY — 25", 15.11, "below1", 0),
        ("dear_boss_1", "DEAR BOSS", 18.94, "below1", 0),
        ("dear_boss_1", "JACK THE RIPPER", 22.63, "below2", 0),
        ("mitre_square", "THE DOUBLE EVENT", 24.43, "below1", 150),
        ("mitre_square", "MITRE SQUARE", 29.07, "below2", 0),
        ("graffito", "GOULSTON STREET", 31.99, "below1", 0),
        ("graffito", "WASHED OFF BEFORE DAWN", 35.08, "below2", 0),
        ("from_hell", "FROM HELL", 43.81, "below1", 0),
        ("macnaghten", "100+ SUSPECTS", 44.82, "below1", 0),
        ("kew", "NEVER CAUGHT", 49.33, "below1", -50),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
LINES = [
    ((300, 1380), (3300, 1380), 0.0, 1.2),      # rail
    ((900, 1380), (900, 1472), 9.84, 1.2),      # rail -> bucks
    ((900, 2328), (900, 2448), 9.84, 1.2),      # bucks -> hanbury
    ((900, 3312), (900, 3329), 9.84, 1.2),      # hanbury -> eddowes
    ((900, 3871), (900, 4114), 23.90, 1.2),     # eddowes -> mitre
    ((900, 4586), (900, 4778), 37.94, 1.2),     # mitre -> from_hell
    ((900, 5522), (900, 5633), 37.94, 1.2),     # from_hell -> kelly
    ((2700, 1380), (2700, 1563), 9.84, 1.2),    # rail -> chapman
    ((2700, 2237), (2700, 2603), 9.84, 1.2),    # chapman -> stride
    ((2700, 3097), (2700, 3243), 15.92, 1.2),   # stride -> dear_boss
    ((2700, 3957), (2700, 4140), 30.25, 1.2),   # dear_boss -> graffito
    ((2700, 4760), (2700, 4931), 44.50, 1.2),   # graffito -> macnaghten
    ((2700, 5709), (2700, 5818), 49.33, 1.2),   # macnaghten -> kew
    ((1189, 1900), (2436, 1900), 9.84, 1.2),    # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((900, 1900), 240, 360, 10.79, 0.5),    # bucks_row murder site (Nichols)
    ((2700, 3780), 220, 110, 22.63, 0.5),  # dear_boss signature (Jack)
    ((900, 4350), 280, 170, 29.07, 0.5),   # mitre_square (Mitre)
    ((900, 5150), 220, 300, 43.81, 0.5),   # from_hell (hell)
    ((2700, 5250), 170, 300, 44.82, 0.5),  # macnaghten (hundred)
    ((900, 5980), 200, 280, 14.55, 0.5),   # kelly_sketch (Kelly — red in the 15-18s kelly hold)
]
# year cards: (t0, t1) — big bold serif "1888" + red underline, screen
# overlay. First covers the spoken "eighteen" (2.46); second lands on the
# spoken "eighteen" (46.36).
YEAR_CARDS = [(0.3, 2.8), (46.36, 48.86)]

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

CTA_TITLE = "JACK THE RIPPER"   # red serif title (end card)
CTA_SUB1 = "FIVE WOMEN · 1888 · NEVER CAUGHT"  # mono
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)

def screen_overlays(img, t):
    out = img.astype(np.float32)
    for (t0, t1) in YEAR_CARDS:
        if t0 < t < t1:
            a = ss((t-t0)/.3) * (1-ss((t-(t1-0.4))/.4))
            out *= 1 - .30*a
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f2 = font(SERIF, 200); s2 = "1888"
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
    # Photos appear at LINE starts (see module docstring note 4). Papers at
    # their line starts too. Map is the background, not a card.
    add(make_paper([('FIVE WOMEN', 36), ('IN TEN WEEKS', 36)], 500, 300), 1800, 1700, 0, 0.0, "make_paper", 500, 300)
    add(make_paper([('FOUR PENCE', 44)], 450, 260), 1800, 2300, 0, 5.07, "make_paper", 450, 260)
    add(make_card(IMG["bucks_row"], 550), 900, 1900, -2, 9.84, "make_card", 550, PHOTO["bucks_row"]["h"])
    add(make_card(IMG["hanbury_street"], 550), 900, 2880, 2, 9.84, "make_card", 550, PHOTO["hanbury_street"]["h"])
    add(make_card(IMG["chapman_1869"], 500), 2700, 1900, 2, 9.84, "make_card", 500, PHOTO["chapman_1869"]["h"])
    add(make_card(IMG["stride_portrait"], 500), 2700, 2850, -2, 9.84, "make_card", 500, PHOTO["stride_portrait"]["h"])
    add(make_card(IMG["eddowes_portrait"], 500), 900, 3600, 3, 9.84, "make_card", 500, PHOTO["eddowes_portrait"]["h"])
    add(make_card(IMG["kelly_sketch"], 500), 900, 5980, -2, 9.84, "make_card", 500, PHOTO["kelly_sketch"]["h"])
    add(make_card(IMG["dear_boss_1"], 500), 2700, 3600, -2, 15.92, "make_card", 500, PHOTO["dear_boss_1"]["h"])
    add(make_card(IMG["mitre_square"], 650), 900, 4350, 2, 23.90, "make_card", 650, PHOTO["mitre_square"]["h"])
    add(make_card(IMG["graffito"], 500), 2700, 4450, -2, 30.25, "make_card", 500, PHOTO["graffito"]["h"])
    add(make_card(IMG["from_hell"], 500), 900, 5150, 2, 37.94, "make_card", 500, PHOTO["from_hell"]["h"])
    add(make_card(IMG["macnaghten"], 450), 2700, 5320, -3, 44.50, "make_card", 450, PHOTO["macnaghten"]["h"])
    add(make_card(IMG["kew"], 600), 2700, 6000, 2, 49.33, "make_card", 600, PHOTO["kew"]["h"])
    add(make_paper([('100+ SUSPECTS', 40)], 450, 260), 1800, 5600, 0, 44.50, "make_paper", 450, 260)
    add(make_paper([('NEVER CAUGHT', 40)], 450, 260), 1800, 6000, 0, 49.33, "make_paper", 450, 260)
    # two KILLED stamps, both persist (positions never reused).
    return [(make_stamp("KILLED"), (900, 1900), -12, 10.79, None),    # Nichols — Buck's Row
            (make_stamp("KILLED"), (900, 4350), -12, 29.07, None)]    # Eddowes — Mitre Square

SHAKE_TIMES = (10.79, 29.07)  # stamp slams (shake 0.35 s, RGB split 0.2 s)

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
