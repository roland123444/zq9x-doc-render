"""Britney Spears — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Frank Abagnale vertical short engine
(projects/shorts-frank-abagnale/board_engine.py), itself forked from Troy /
Lincoln. ONE continuous camera over one 3600x6400 board world (9:16 exactly —
compact, no strips), typewriter tags, red rope network, verdict stamps,
YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/britney-spears-s1/
(BEAT-NOTES.md + STATE.md + PHOTO-RESEARCH.md). Voice 55.35s, film DUR 57.4s
= 1,722 frames. 8 photos, each once (britney_vegas_2016 is a SPARE, not
used — only one Vegas performance photo); NO background map (bare board —
Theranos precedent). Five YEAR_CARDs (1981, 1998, 2007, 2008, 2021). Two
stamps: CONSERVATORSHIP on the courthouse (L5, slams at "conservatorship"
27.27s) and FREE on the closing portrait (L8, 45.71s). No KILLED stamps —
nobody is killed in this story. No free footage exists — photos/documents
only. Jamie Spears has NO free portrait — document card only (Feb 1, 2008
court order naming him as conservator), never a generated fake photo.
No Disney/Mickey Mouse Club still, no music-video still, no album art,
no 2007 paparazzi photo — all copyrighted, never used. The L3 beat is
carried by the paper card + tag, not a still.

ADAPTATION NOTES (machinery kept from the Abagnale engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has no map (MAP_KEY None).
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above). Type at 22 chars/s,
    fade at t0+3.5. Font Courier Prime Bold 38. A tag box counts only when
    ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A, B and C. Every rope draws progressively
    on its photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.50, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: CONSERVATORSHIP / FREE on the courthouse / closing portrait,
    never bodies. Each stamp's t0 must also appear in SHAKE_TIMES (stamp
    thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any film/TV/music-video still or album art, any fake
photograph of a real person, any photo of a child, any sexual detail.
Tags type at 22 chars/s. Planet Hollywood gets no punch-in (L6 holds the
Vegas performance photo; the venue photo reads in the cluster holds) —
its trigger is the Vegas punch, not a second punch inside one 5.65s line.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    britney_2003_navy="britney_2003_navy.jpg",
    kentwood="kentwood.jpg",
    press_photographers="press_photographers.jpg",
    courthouse="courthouse.jpg",
    britney_vegas_2014="britney_vegas_2014.jpg",
    planet_hollywood="planet_hollywood.jpg",
    free_britney_washington="free_britney_washington.jpg",
    britney_2013="britney_2013.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: britney_2013 (0.63 aspect) and britney_vegas_2014 (0.56)
# are tall portraits — the aspect-limited max (~31-35% is the Troy/Abagnale
# tall-portrait rule; at z=0.85 these render 467px wide, which clears 432px
# with the subject fully in frame). Never crop a subject in half to force 40%.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.4  # 1,722 frames; voice 55.35 + 2.05 tail (film 57.4s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.4-57.4)
CTA_TITLE = "BRITNEY SPEARS"   # red serif title
CTA_SUB1 = "THIRTEEN YEARS OWNED"  # mono (<=1000px at 40px mono)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO background map
# (MAP_KEY None — bare board, Theranos precedent). Row spacing is 1000
# world units: at a z=0.85 punch the photo one row below is fully in frame
# (centre screen y=1450, bottom <=1867) and the photo one row above has its
# centre off-frame (screen y=-250) so the (f) fully-in-frame rule is met.
# Layout: hub row y~800 — britney_2003_navy (550w) at (1200,800),
# kentwood (650w) at (2400,800); two columns x=900 / x=2700, rows A-C
# y 1800/2800/3800. Papers sit in the middle column (x=1800) so they never
# x-overlap any photo column.
LAYOUT = [
    ("britney_2003_navy", 1200, 800, 550), ("kentwood", 2400, 800, 650),
    ("press_photographers", 900, 1800, 600), ("courthouse", 2700, 1800, 600),
    ("britney_vegas_2014", 900, 2800, 550), ("planet_hollywood", 2700, 2800, 600),
    ("free_britney_washington", 900, 3800, 650), ("britney_2013", 2700, 3800, 550),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No background map (MAP_KEY None). MAP_* constants stay defined so the
# audit's map-inside-board check has values to read; build_bg skips the
# map entirely when MAP_KEY is None.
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
    # Map hub background (troad_map, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.50, cx=1800
# (both columns + papers in frame). Final pull-back to full board
# z=0.30.
# TAG-CONTAINMENT (gate t): the camera NEVER glides away from a punch
# while its tag is alive (tag life = t0+4.0s). Every departure from a
# punch is either (a) a glide that starts after the last tag on that
# photo dies, or (b) the one 0.05s SNAP (45.66 -> 45.71, free ->
# britney_2013) — the snap moves the live quote tag off-frame between
# 0.1s audit samples, exactly as the Abagnale engine's 10.11 -> 10.16 snap
# did. Drifts inside a punch are ~1px-scale and keep the tag clear.
# Line starts: L1 0.0, L2 5.23, L3 11.75, L4 18.33, L5 25.30, L6 32.25,
# L7 38.26, L8 45.42, L9 50.71. Tag deaths: navy 4.0, BORN 9.23,
# MICKEY 14.34, BABY 16.90, FALL 22.79, CONSERVATORSHIP 29.40,
# JAMIE 33.19, VEGAS 37.95, #FREEBRITNEY 45.11, QUOTE 47.68, FREE 49.71.
# Deliberate skips: L3 has no new photo (paper card + kentwood hold —
# the hub photo is NOT re-punched for L3); planet_hollywood has no punch
# (L6 is 5.65s; the Vegas performance photo holds it, the venue photo
# reads in the cluster holds); no L9 tag (the CTA end card carries it —
# a live tag through the pull-back would sweep across the DOC paper).
K = [
     (0.0, 1200, 1224, 0.85, 0),     # navy punch at the hook ("For")
     (2.7, 1200, 1224, 0.86, 0),     # navy hold
     (3.5, 1200, 1210, 0.87, 0),     # navy drift (tag dies 4.0)
     (4.05, 1200, 1210, 0.87, 0),    # hold (tag dead)
     (5.0, 1200, 1210, 0.87, 0),     # hold (the (b) sample at 5.0 must still see the navy photo)
     (5.23, 2400, 1224, 0.85, 0),    # kentwood punch ("Born") + 1981 year card at 5.55
     (5.9, 2400, 1224, 0.86, 0),     # kentwood drift
     (6.5, 2400, 1210, 0.87, 0),     # kentwood drift
     (8.0, 2400, 1224, 0.86, 0),     # kentwood drift
     (9.5, 2400, 1210, 0.87, 0),     # kentwood drift (BORN tag dies 9.23)
     (11.0, 2400, 1224, 0.86, 0),    # kentwood drift (MICKEY tag types at 10.34)
     (12.5, 2400, 1210, 0.87, 0),    # kentwood drift
     (14.0, 2400, 1224, 0.86, 0),    # kentwood drift (MICKEY dies 14.34; BABY types at 12.90)
     (15.5, 2400, 1210, 0.87, 0),    # kentwood drift
     (17.0, 2400, 1224, 0.86, 0),    # kentwood hold (BABY tag dies 16.90)
     (18.28, 2400, 1224, 0.86, 0),   # kentwood hold (caption 24 spans to 18.51 — it must sit in static framing, not mid-glide)
     (18.33, 900, 2224, 0.85, 0),    # press framing SNAP (L4 line start; press card appears here)
     (18.79, 900, 2224, 0.85, 0),    # press punch ("two" / 2007) + 2007 year card
     (19.5, 900, 2224, 0.86, 0),     # press hold
     (20.5, 900, 2210, 0.87, 0),     # press drift
     (22.0, 900, 2224, 0.86, 0),     # press drift
     (22.9, 900, 2224, 0.86, 0),     # press hold (FALL tag dies 22.79)
     (24.0, 1800, 1800, 0.50, 0),    # Row A cluster (board-as-board check)
     (25.40, 2700, 2224, 0.85, 0),   # courthouse punch ("two" / 2008) + 2008 year card
     (26.0, 2700, 2224, 0.86, 0),    # courthouse hold
     (27.0, 2700, 2210, 0.87, 0),    # courthouse drift (CONSERVATORSHIP stamp slams 27.27)
     (28.5, 2700, 2224, 0.86, 0),    # courthouse drift
     (30.0, 2700, 2210, 0.87, 0),    # courthouse drift (JAMIE tag types 29.19, below2)
     (31.5, 2700, 2224, 0.86, 0),    # courthouse drift
     (33.25, 2700, 2224, 0.86, 0),   # courthouse hold (JAMIE tag dies 33.19)
     (33.90, 2700, 2224, 0.86, 0),   # courthouse hold (caption 44 spans to 33.75 — static framing, not mid-glide)
     (33.95, 900, 3224, 0.85, 0),    # vegas punch SNAP ("two" / 248 shows)
     (34.6, 900, 3224, 0.86, 0),     # vegas hold
     (35.5, 900, 3210, 0.87, 0),     # vegas drift ("Vegas" 34.93)
     (36.5, 900, 3224, 0.86, 0),     # vegas drift
     (37.5, 900, 3210, 0.87, 0),     # vegas drift
     (38.0, 900, 3224, 0.86, 0),     # vegas hold (VEGAS tag dies 37.95)
     (41.11, 900, 4224, 0.85, 0),    # free punch ("Free" / #FREEBRITNEY) + 2021 year card at 38.74 mid-glide
     (41.8, 900, 4224, 0.86, 0),     # free hold
     (42.8, 900, 4210, 0.87, 0),     # free drift
     (44.0, 900, 4224, 0.86, 0),     # free drift (quote tag types 43.68, below2)
     (45.0, 900, 4224, 0.86, 0),     # free hold
     (45.66, 900, 4224, 0.86, 0),    # free hold (snap prep)
     (45.71, 2700, 4224, 0.85, 0),   # britney_2013 punch SNAP ("twelfth") + FREE stamp
     (46.5, 2700, 4224, 0.86, 0),    # 2013 hold
     (47.5, 2700, 4210, 0.87, 0),    # 2013 drift (quote tag dies 47.68)
     (48.5, 2700, 4224, 0.86, 0),    # 2013 drift
     (49.5, 2700, 4210, 0.87, 0),    # 2013 drift
     (49.8, 2700, 4224, 0.86, 0),    # 2013 hold (FREE tag dies 49.71)
     (51.0, 1800, 3800, 0.50, 0),    # Row C cluster (board-as-board check)
     (52.0, 1800, 3800, 0.51, 0),    # cluster drift
     (53.0, 1800, 3790, 0.52, 0),    # cluster drift
     (53.4, 1800, 3800, 0.50, 0),    # hold through CTA_T
     (55.4, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (57.4, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 3
# ("MICKEY MOUSE CLUB", below2) and tag 4 ("BABY ONE MORE TIME", below1)
# overlap in time (12.90-14.34) on the same photo — the two slots keep
# them 60px apart. Same for tags 6/7 (CONSERVATORSHIP below1 / JAMIE
# below2, 29.19-29.40) and tags 9/10 (#FREEBRITNEY below1 / quote below2,
# 43.68-45.11). No L9 tag: the CTA end card carries the CTA (a live tag
# through the pull-back would sweep across the DOC paper — gate t).
TAGS = [
        ("britney_2003_navy", "FOR THIRTEEN YEARS", 0.0, "below1", 0),
        ("kentwood", "BORN 1981 \u00b7 MISSISSIPPI", 5.23, "below1", 0),
        ("kentwood", "MICKEY MOUSE CLUB \u00b7 AGE 11", 10.34, "below2", 0),
        ("kentwood", "BABY ONE MORE TIME \u00b7 NO. 1", 12.90, "below1", 0),
        ("press_photographers", "2007 \u00b7 THE FALL", 18.79, "below1", 0),
        ("courthouse", "CONSERVATORSHIP \u00b7 2008", 25.40, "below1", 0),
        ("courthouse", "JAMIE SPEARS", 29.19, "below2", 0),
        ("britney_vegas_2014", "248 VEGAS SHOWS", 33.95, "below1", 0),
        ("free_britney_washington", "#FREEBRITNEY", 41.11, "below1", 0),
        ("free_britney_washington", "I JUST WANT MY LIFE BACK", 43.68, "below2", 0),
        ("britney_2013", "NOVEMBER 12, 2021 \u00b7 FREE", 45.71, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A, B and C. A rope's t0 is the later of the two photos
# it joins (line starts: press 18.33, courthouse 25.30, vegas/planet 32.25,
# free 38.26, 2013 45.42). Every rope draws progressively on its photo's
# narration beat. du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1489, 800), (2061, 800), 0.0, 1.2),       # navy -> kentwood (rise + hometown)
    ((1200, 1103), (1200, 1320), 0.0, 1.2),     # navy -> rail
    ((2400, 1089), (2400, 1320), 0.0, 1.2),     # kentwood -> rail
    ((900, 1320), (900, 1617), 18.33, 1.2),     # rail -> press
    ((2700, 1320), (2700, 1546), 25.30, 1.2),   # rail -> courthouse
    ((900, 1983), (900, 2296), 32.25, 1.2),     # press -> vegas
    ((2700, 2054), (2700, 2561), 32.25, 1.2),   # courthouse -> planet
    ((900, 3305), (900, 3569), 38.26, 1.2),     # vegas -> free
    ((2700, 3039), (2700, 3349), 45.42, 1.2),   # planet -> 2013
    ((1214, 1800), (2386, 1800), 18.33, 1.2),   # cross-link Row A
    ((1189, 2800), (2386, 2800), 32.25, 1.2),   # cross-link Row B
    ((1239, 3800), (2411, 3800), 38.26, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: navy (hook), kentwood, press, courthouse, vegas, free, 2013.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 260, 300, 0.0, 0.5),     # britney_2003_navy (the hook portrait)
    ((2400, 800), 280, 240, 5.23, 0.5),    # kentwood (hometown)
    ((900, 1800), 260, 150, 18.79, 0.5),   # press_photographers (the fall)
    ((2700, 1800), 260, 200, 25.40, 0.5),  # courthouse (the court)
    ((900, 2800), 240, 400, 33.95, 0.5),   # britney_vegas_2014 (248 shows)
    ((900, 3800), 280, 190, 41.11, 0.5),   # free_britney_washington (the movement)
    ((2700, 3800), 240, 380, 45.71, 0.5),  # britney_2013 (free)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1981" at L2 (spoken "eighty-one" 5.91), "1998" at L3
# (spoken "ninety-eight" 12.19), "2007" at L4 (spoken "seven" 19.43),
# "2008" at L5 (spoken "eight" 26.08), "2021" at L7 (spoken "twenty-one"
# 39.50). Each card is 1.4s and covers its spoken word start. "Thirteen
# years" is a duration, not a year — NO year card for it. "Twelfth of
# November" (L8) carries no year — NO second 2021 card.
YEAR_CARDS = [(5.55, 6.95, "1981"), (11.84, 13.24, "1998"), (18.79, 20.19, "2007"), (25.40, 26.80, "2008"), (38.74, 40.14, "2021")]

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
    # either photo column). The DOC card is the Feb 1, 2008 conservatorship
    # order naming Jamie Spears (no free portrait of him exists — document
    # card only, never a generated fake photo).
    add(make_paper([('MISSISSIPPI', 36), ('McCOMB \u00b7 1981', 36)], 600, 260), 1800, 1500, 0, 5.23, "make_paper", 600, 260)
    add(make_paper([('MICKEY MOUSE CLUB', 36), ('AGE 11', 36)], 700, 260), 1800, 2300, 0, 5.23, "make_paper", 700, 260)
    add(make_paper([('BABY ONE MORE TIME', 36), ('NO. 1 \u00b7 1998', 36)], 700, 260), 1800, 3300, 0, 11.75, "make_paper", 700, 260)
    add(make_paper([('FEB 1, 2008', 36), ('COURT ORDER', 36), ('JAMIE SPEARS', 36), ('CONSERVATOR', 36)], 700, 340), 1800, 4600, 0, 25.30, "make_paper", 700, 340)
    add(make_paper([('248 VEGAS SHOWS', 36)], 600, 200), 1800, 5400, 0, 32.25, "make_paper", 600, 200)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["britney_2003_navy"], 550), 1200, 800, -2, 0.0, "make_card", 550, PHOTO["britney_2003_navy"]["h"])
    add(make_card(IMG["kentwood"], 650), 2400, 800, 2, 5.23, "make_card", 650, PHOTO["kentwood"]["h"])
    add(make_card(IMG["press_photographers"], 600), 900, 1800, -2, 18.33, "make_card", 600, PHOTO["press_photographers"]["h"])
    add(make_card(IMG["courthouse"], 600), 2700, 1800, 2, 25.30, "make_card", 600, PHOTO["courthouse"]["h"])
    add(make_card(IMG["britney_vegas_2014"], 550), 900, 2800, -2, 32.25, "make_card", 550, PHOTO["britney_vegas_2014"]["h"])
    add(make_card(IMG["planet_hollywood"], 600), 2700, 2800, 2, 32.25, "make_card", 600, PHOTO["planet_hollywood"]["h"])
    add(make_card(IMG["free_britney_washington"], 650), 900, 3800, -2, 38.26, "make_card", 650, PHOTO["free_britney_washington"]["h"])
    add(make_card(IMG["britney_2013"], 550), 2700, 3800, 2, 45.42, "make_card", 550, PHOTO["britney_2013"]["h"])
    # Two stamps: CONSERVATORSHIP on the courthouse (L5, slams at the word
    # "conservatorship" 27.27) and FREE on the closing portrait (L8, 45.71).
    # Both persist. Never on bodies. No KILLED stamp — nobody dies here.
    return [(make_stamp("CONSERVATORSHIP"), (2700, 1800), -12, 27.27, None),
            (make_stamp("FREE"), (2700, 3800), -12, 45.71, None)]

SHAKE_TIMES = (27.27, 45.71)  # stamp slams: CONSERVATORSHIP (L5) + FREE (L8); shake 0.35 s, RGB split 0.2 s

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
