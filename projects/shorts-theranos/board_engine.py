"""Theranos — SHORT (vertical 9:16, #13). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Lincoln short engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, FRAUD stamp, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code — deleted, not left dead. BGR frames,
CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/theranos-s1/
BEAT-NOTES.md (2026-12-06). Voice 52.51s, film DUR 54.5s = 1,635 frames.
14 photos, each once; NO background map (the Theranos long has no map —
bare board, MAP_KEY None). Six YEAR_CARDs (1984, 2002, 2014 x2, 2015, 2022),
one stamp (FRAUD on sanjose_courthouse). NO KILLED stamps, no body photo —
no deaths in this story (FACT-NOTES header). No logo recreation (Theranos
logo is trademarked).

ADAPTATION NOTES (machinery kept from the Lincoln engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has no map (MAP_KEY None) — bare board.
    Red marks/pins/strings/stamps and the cream paper stay — red is
    annotation, not a photo.
 3. On-screen photo width = wworld * z — the long's card_M scales image px
    by 1/R into world units, then world_M scales by z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre (or map centre); the tag box is computed
    from the CURRENT camera at draw time (slot below1/below2/above, photo
    screen half-height + 20/80px). Type at 22 chars/s, fade at t0+3.5.
    Font Courier Prime Bold 38. A tag box counts only when ENTIRELY
    off-frame (strict rule) — loose margins hid off-frame collisions.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + one cross-link at Row A. Every rope draws progressively
    on its photo's narration beat. Width max(4, int(8*z)) px — 2px
    hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: FRAUD on the San Jose courthouse (the verdict place), never
    on a body. The stamp's t0 must also appear in SHAKE_TIMES (stamp
    thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any Theranos logo recreation. Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    holmes_2013="holmes_2013.jpg", holmes_stage="holmes_stage.jpg",
    stanford_quad="stanford_quad.jpg", stanford_aerial="stanford_aerial.jpg",
    lab="lab.jpg", needle="needle.jpg",
    page_mill="page_mill.jpg", silicon_valley="silicon_valley.jpg",
    lab2="lab2.jpg", wsj_building="wsj_building.jpg",
    newark="newark.jpg", capitol="capitol.jpg",
    sanjose_courthouse="sanjose_courthouse.jpg",
    courtroom="courtroom.jpg").items()}
# No crops: every photo is used whole (no distracting modern detail to cut).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 54.5  # 1,635 frames; voice 52.51 + 1.99 tail (film 54.5s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (50.5-54.5)
CTA_TITLE = "THERANOS"   # red serif title
CTA_SUB1 = "A DROP OF BLOOD, A $9 BILLION LIE"  # the long's title, mono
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
# Layout (BEAT-NOTES): hub row y~800 — holmes_2013 (700w) at (1200,800),
# holmes_stage (500w, tall portrait) at (2400,800); two columns x=900 /
# x=2700, rows A-F y 1900-5900. NO background map (the Theranos long has no
# map) — MAP_KEY None, bare board. World heights h are measured from the
# real image aspect.
LAYOUT = [
    ("holmes_2013", 1200, 800, 700), ("holmes_stage", 2400, 800, 500),
    ("stanford_quad", 900, 1900, 600), ("stanford_aerial", 2700, 1900, 600),
    ("lab", 900, 2700, 600), ("needle", 2700, 2700, 600),
    ("page_mill", 900, 3500, 600), ("silicon_valley", 2700, 3500, 600),
    ("lab2", 900, 4300, 600), ("wsj_building", 2700, 4300, 500),
    ("newark", 900, 5100, 600), ("capitol", 2700, 5100, 600),
    ("sanjose_courthouse", 900, 5900, 650), ("courtroom", 2700, 5900, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No map in this film (Theranos: no map in the long's assets, bare board).
# MAP_KEY None — build_bg skips the map entirely; the audit's map_box
# returns None, so gate (b) is carried by the photo cards alone.
MAP_KEY = None
MAP_CX, MAP_CY = 1800, 892
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1315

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
    # No map in this film (MAP_KEY None) — bare board. Skipped entirely.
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
# in frame); a short hold key follows each fast punch so the tag types
# while the camera is still on the photo. Cluster holds z=0.43, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera (BEAT-NOTES + line spans L1 0.0-6.31, L2 6.78-13.24, L3 13.73-18.51,
# L4 18.9-23.92, L5 24.36-30.38, L6 30.84-36.5, L7 36.88-43.78, L8 44.3-50.25,
# L9 50.74-52.51): start on the Holmes hub row + hook z~0.55; punch
# holmes_2013 on "did" (0.41) and holmes_stage on "nine" (2.19, $9bn);
# glide down the board line by line; punch-in z 0.85-0.92 on each named
# photo ON its trigger word, photo centre at screen y=600,
# cy = cy_photo + 360/z; cluster holds z 0.43 (two-column clusters need
# z<=0.43 for both columns to fit fully in frame at 1080 wide); pull-back
# to full board z=0.30 completes at 52.5 (CTA text appears at CTA_T 50.5
# over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Tall portraits (holmes_stage 0.652, wsj_building 0.75) punch at z 0.92 /
# 0.90 — 460/450px wide, subject fully in frame, no crop.
# Deliberate skips: holmes_stage is NOT re-punched at L2 "Theranos" (7.7)
# or L5 "valued" (28.65) — punched at its L1 naming (2.19); a whip back to
# the hub row mid-glide would break the flow.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: Holmes hub row + hook
     (0.41, 1200, 1224, 0.85, 0),    # holmes_2013 punch ("did")
     (1.1, 1200, 1224, 0.86, 0),     # holmes_2013 hold
     (2.19, 2400, 1191, 0.92, 0),    # holmes_stage punch ("nine" — $9bn)
     (2.8, 2400, 1191, 0.93, 0),     # holmes_stage hold
     (4.4, 1800, 1000, 0.50, 0),     # pull back to hub row (L1 tail)
     (6.78, 1800, 1200, 0.55, 0),    # L2 glide (keeps the hub in view)
     (8.81, 1200, 1224, 0.85, 0),    # holmes_2013 punch ("Elizabeth")
     (9.5, 1200, 1224, 0.86, 0),     # hold (year card 1984 at 10.12)
     (11.5, 1200, 1224, 0.87, 0),    # drift (dropout / turtleneck)
     (13.73, 1800, 1900, 0.60, 0),   # L3 glide toward Stanford
     (14.03, 900, 2309, 0.88, 0),    # stanford_quad punch ("Stanford")
     (14.7, 900, 2309, 0.89, 0),     # hold (year card 2002 at 14.63)
     (16.0, 900, 2300, 0.89, 0),     # drift
     (16.45, 2700, 2309, 0.88, 0),   # stanford_aerial punch ("second")
     (17.1, 2700, 2309, 0.89, 0),    # hold
     (18.51, 1800, 2900, 0.60, 0),   # L4 glide toward lab/needle
     (19.02, 900, 3109, 0.88, 0),    # lab punch ("Edison")
     (19.7, 900, 3109, 0.89, 0),     # hold
     (21.5, 900, 3100, 0.89, 0),     # drift (bread maker)
     (22.4, 1800, 2900, 0.43, 0),    # slide across Row B (keeps the rail + both photos in frame mid-whip)
     (23.31, 2700, 3109, 0.88, 0),   # needle punch ("finger")
     (24.0, 2700, 3109, 0.89, 0),    # hold
     (24.36, 1800, 3400, 0.55, 0),   # L5 glide toward page_mill
     (25.94, 900, 3909, 0.88, 0),    # page_mill punch ("raised")
     (26.6, 900, 3909, 0.89, 0),     # hold (year card 2014 at 24.50)
     (27.6, 1800, 3700, 0.43, 0),    # slide across Row C (keeps the rail + both photos in frame mid-whip)
     (28.65, 2700, 3909, 0.88, 0),   # silicon_valley punch ("valued")
     (29.3, 2700, 3909, 0.89, 0),    # hold
     (30.84, 1800, 4200, 0.43, 0),   # L6 cluster Rows C/D
     (31.5, 1800, 4200, 0.44, 0),    # drift (year card 2014 at 31.34)
     (33.54, 900, 4709, 0.88, 0),    # lab2 punch ("only")
     (34.2, 900, 4709, 0.89, 0),     # hold
     (35.5, 900, 4700, 0.89, 0),     # drift (240 tests)
     (36.88, 1800, 4600, 0.55, 0),   # L7 glide toward WSJ row
     (38.18, 2700, 4700, 0.90, 0),   # wsj_building punch ("Wall")
     (38.8, 2700, 4700, 0.91, 0),    # hold (year card 2015 at 36.99)
     (40.26, 1800, 5000, 0.55, 0),   # glide to Row E ("regulator")
     (41.06, 900, 5509, 0.88, 0),    # newark punch ("laboratory")
     (41.7, 900, 5509, 0.89, 0),     # hold
     (42.14, 2700, 5509, 0.88, 0),   # capitol punch ("immediate")
     (42.8, 2700, 5509, 0.89, 0),    # hold
     (44.3, 1800, 5800, 0.43, 0),    # L8 cluster Rows E/F
     (45.0, 1800, 5800, 0.44, 0),    # drift (year card 2022 at 44.41)
     (46.5, 900, 6324, 0.85, 0),     # sanjose punch ("guilty")
     (47.0, 900, 6324, 0.86, 0),     # hold (FRAUD stamp slams 47.0)
     (47.9, 1800, 6150, 0.70, 0),    # glide across Row F (0.34s approach, Lincoln pattern)
     (48.24, 2700, 6309, 0.88, 0),   # courtroom punch ("eleven")
     (48.9, 2700, 6309, 0.89, 0),    # hold
     (50.5, 1800, 5800, 0.43, 0),    # L9 cluster Rows E/F (CTA_T)
     (52.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (54.5, 1800, 3200, 0.30, 0),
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
# Tags (BEAT-NOTES): every t0 is an exact word start in voice/words.json.
# Tag 1 is the hook ("THE MACHINE DID NOT WORK" from 0.0); tag 6 carries
# the $ sign (Courier Prime Bold has it — checked: getlength 501px).
TAGS = [
        ("holmes_2013", "THE MACHINE DID NOT WORK", 0.0, "below1", 0),
        ("holmes_2013", "ELIZABETH HOLMES", 8.81, "below1", 0),
        ("stanford_quad", "STANFORD · 2002", 14.03, "below1", 0),
        ("lab", "THE EDISON", 19.02, "below1", 0),
        ("needle", "ONE FINGER PRICK", 23.31, "below1", 0),
        ("page_mill", "MORE THAN $700 MILLION", 25.94, "below1", 0),
        ("lab2", "ONLY ABOUT FIFTEEN", 33.54, "below1", 0),
        ("wsj_building", "THE WALL STREET JOURNAL", 38.18, "below1", 0),
        ("capitol", "IMMEDIATE JEOPARDY", 42.14, "below1", 0),
        ("sanjose_courthouse", "GUILTY OF FRAUD", 46.5, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins
# (line start or punch word). Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
# Rope geometry (photo half-sizes from the real aspects):
#  holmes_2013 700x466 (350x233), holmes_stage 500x767 (250x383),
#  quad/aerial/lab/needle 600x400 (300x200), page_mill 600x471 (300x235),
#  silicon 600x450 (300x225), lab2 600x337 (300x168),
#  wsj 500x667 (250x333), newark 600x337 (300x168), capitol 600x311 (300x155),
#  sanjose 650x470 (325x235), courtroom 600x448 (300x224).
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2136, 800), 0.0, 1.2),       # holmes_2013 -> holmes_stage
    ((1200, 1047), (1200, 1320), 0.0, 1.2),     # holmes_2013 -> rail
    ((900, 1320), (900, 1686), 13.73, 1.2),     # rail -> stanford_quad
    ((2700, 1320), (2700, 1686), 13.73, 1.2),   # rail -> stanford_aerial
    ((900, 2114), (900, 2486), 18.9, 1.2),      # stanford_quad -> lab
    ((900, 2914), (900, 3251), 24.36, 1.2),     # lab -> page_mill
    ((900, 3749), (900, 4118), 30.84, 1.2),     # page_mill -> lab2
    ((900, 4482), (900, 4918), 36.88, 1.2),     # lab2 -> newark
    ((900, 5282), (900, 5651), 44.3, 1.2),      # newark -> sanjose_courthouse
    ((2700, 2114), (2700, 2486), 18.9, 1.2),    # stanford_aerial -> needle
    ((2700, 2914), (2700, 3261), 24.36, 1.2),   # needle -> silicon_valley
    ((2700, 3739), (2700, 3953), 36.88, 1.2),   # silicon_valley -> wsj_building
    ((2700, 4647), (2700, 4931), 36.88, 1.2),   # wsj_building -> capitol
    ((2700, 5269), (2700, 5662), 44.3, 1.2),    # capitol -> courtroom
    ((1214, 1900), (2386, 1900), 13.73, 1.2),   # cross-link Row A
    ((1239, 5700), (2386, 5700), 44.3, 1.2),    # cross-link Row F (y=5700: above paper 4, top 5750; keeps red in frame on the Row F glide)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals (BEAT-NOTES): holmes_2013 on the hook ("did not work"),
# holmes_stage on the $9bn beat, lab2 on "only about fifteen", sanjose on
# the verdict ("guilty"). Each draws on its narration beat (t0 = the
# naming word start).
ELLS = [
    ((1200, 800), 300, 200, 0.41, 0.5),    # holmes_2013 (hook)
    ((2400, 800), 220, 320, 2.19, 0.5),    # holmes_stage ($9bn)
    ((900, 4300), 260, 150, 33.54, 0.5),   # lab2 (only about fifteen)
    ((900, 5900), 280, 200, 46.5, 0.5),    # sanjose_courthouse (guilty)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. One per spoken year moment (BEAT-NOTES: 1984 ~10.12,
# 2002 ~14.63, 2014 ~24.50 and ~31.34, 2015 ~36.99, 2022 ~44.41). Each
# card opens ON the year's first spoken word ("nineteen"/"two") and runs
# ~2.5s. Per-card position precedent from the long (commit 1ac0632) is
# carried by the audit's (h) check + the caption-slot screen (t), which
# treats the year-card box as a blocker — the overlay sits top-centre
# (y 420-680) and never covers a paper or a caption.
# Per-card position (long's Phase 1 precedent, commit 1ac0632): TC top-centre
# (text y=420), TR top-right (text ends x=1010, y=420), BC bottom-centre
# (text y=1080, underline y=1330 — clears the caption band at 1350).
# 1984/2002/2022 TC (no paper in the band at those moments); 2014 x2 BC
# (paper 2 crosses the TC band during the L5 glide and the L6 cluster);
# 2015 TR (paper 3 crosses the TC band during the L7 glide; TR clears it
# and BC would sit on the capitol photo).
YEAR_CARDS = [(10.12, 12.62, "1984", "TC"), (14.63, 17.13, "2002", "TC"),
              (24.50, 27.00, "2014", "BC"), (31.34, 33.84, "2014", "BC"),
              (36.99, 39.49, "2015", "TR"), (44.41, 46.91, "2022", "TC")]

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
    for (t0, t1, ytxt, pos) in YEAR_CARDS:
        if t0 < t < t1:
            a = ss((t-t0)/.3) * (1-ss((t-(t1-0.4))/.4))
            out *= 1 - .30*a
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f2 = font(SERIF, 200); s2 = ytxt
            w2 = f2.getbbox(s2)[2]
            if pos == "TR":
                tx, ty, uy = 1010 - w2, 420, 670
            elif pos == "BC":
                tx, ty, uy = (W - w2) / 2, 1080, 1330
            else:  # TC
                tx, ty, uy = (W - w2) / 2, 420, 670
            d.text((tx, ty), s2, font=f2, fill=(240, 236, 225, al))
            d.line([(tx, uy), (tx + w2, uy)], fill=RED+(al,), width=8)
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
    # either photo column). "$9 BILLION" sits below the rail, clear of the
    # hub row (bottom 1650 vs Row A top 1686) and of Row A (top 1450 vs
    # rail 1320). "200 TESTS / ONE DROP" sits between Row B (bottom 2914)
    # and Row C (top 3251). "ONLY ABOUT / FIFTEEN" between Row D (top 4118)
    # and Row E (top 4918). "11 YEARS / 3 MONTHS" between Row F (top 5651)
    # and the board bottom. NO address anywhere (brief rule).
    add(make_paper([('$9 BILLION', 36)], 400, 200), 1800, 1550, 0, 0.0, "make_paper", 400, 200)
    add(make_paper([('200 TESTS', 36), ('ONE DROP', 36)], 500, 260), 1800, 3050, 0, 18.9, "make_paper", 500, 260)
    add(make_paper([('ONLY ABOUT', 36), ('FIFTEEN', 36)], 600, 260), 1800, 4300, 0, 30.84, "make_paper", 600, 260)
    add(make_paper([('11 YEARS', 36), ('3 MONTHS', 36)], 500, 300), 1800, 5900, 0, 44.3, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["holmes_2013"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["holmes_2013"]["h"])
    add(make_card(IMG["holmes_stage"], 500), 2400, 800, 2, 0.0, "make_card", 500, PHOTO["holmes_stage"]["h"])
    add(make_card(IMG["stanford_quad"], 600), 900, 1900, 2, 13.73, "make_card", 600, PHOTO["stanford_quad"]["h"])
    add(make_card(IMG["stanford_aerial"], 600), 2700, 1900, -2, 13.73, "make_card", 600, PHOTO["stanford_aerial"]["h"])
    add(make_card(IMG["lab"], 600), 900, 2700, 2, 18.9, "make_card", 600, PHOTO["lab"]["h"])
    add(make_card(IMG["needle"], 600), 2700, 2700, -2, 18.9, "make_card", 600, PHOTO["needle"]["h"])
    add(make_card(IMG["page_mill"], 600), 900, 3500, 2, 24.36, "make_card", 600, PHOTO["page_mill"]["h"])
    add(make_card(IMG["silicon_valley"], 600), 2700, 3500, -2, 24.36, "make_card", 600, PHOTO["silicon_valley"]["h"])
    add(make_card(IMG["lab2"], 600), 900, 4300, 2, 30.84, "make_card", 600, PHOTO["lab2"]["h"])
    add(make_card(IMG["wsj_building"], 500), 2700, 4300, -2, 36.88, "make_card", 500, PHOTO["wsj_building"]["h"])
    add(make_card(IMG["newark"], 600), 900, 5100, 2, 36.88, "make_card", 600, PHOTO["newark"]["h"])
    add(make_card(IMG["capitol"], 600), 2700, 5100, -2, 36.88, "make_card", 600, PHOTO["capitol"]["h"])
    add(make_card(IMG["sanjose_courthouse"], 650), 900, 5900, 2, 44.3, "make_card", 650, PHOTO["sanjose_courthouse"]["h"])
    add(make_card(IMG["courtroom"], 600), 2700, 5900, -2, 44.3, "make_card", 600, PHOTO["courtroom"]["h"])
    # One stamp: FRAUD on the San Jose courthouse (the verdict place),
    # slamming when "fraud" is spoken (47.0). Persists. NO KILLED stamps —
    # no deaths in this story.
    return [(make_stamp("FRAUD"), (900, 5900), -12, 47.0, None)]

SHAKE_TIMES = (47.0,)  # stamp slam: FRAUD (fraud); shake 0.35 s, RGB split 0.2 s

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
