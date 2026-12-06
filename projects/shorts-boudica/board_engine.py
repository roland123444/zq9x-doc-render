"""Boudica — SHORT (vertical 9:16, #35). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Qin Shi Huang vertical short engine
(projects/shorts-qin-shi-huang/board_engine.py), itself forked from Frank
Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, KILLED stamps, YEAR_CARD, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/boudica-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.94s, film DUR 57.9s = 1,737 frames.
12 photos, each once; the revolt map is a photo CARD (revolt_map, Row A) —
no background map. The Thornycroft statue is the HUB (1400w at top), tagged
as a Victorian statue, NEVER a likeness. One YEAR_CARD ("60 AD"). Three
KILLED stamps, all on PLACE photos: Colchester (L5, "temple" 29.44),
London (L6, "London" 30.93), St Albans (L6, "Saint" 31.67).

HARD FLAGS (BEAT-NOTES.md): NO portrait of Boudica exists — NEVER generate
one. The hub image is the Thornycroft statue "Boadicea and Her Daughters"
(Victoria Embankment, installed 1902), tagged "STATUE, 1902 — NO PORTRAIT
OF BOUDICA EXISTS" via the hook tag; its scythed chariot wheels are a
Victorian invention and are never presented as evidence. The final battle's
site is UNKNOWN — no false location is pinned on the map; the Watling
Street photo is tagged "WATLING STREET — BATTLE SITE UNKNOWN". Boudica's
death is DISPUTED (poison per Tacitus, sickness per Dio) — the short states
the disagreement ("POISON OR SICKNESS?"); no tag, paper or stamp picks one
as fact. The revolt date is 60 or 61 AD; the short says "the year sixty"
and the year card reads "60 AD" — do NOT add a 61 card. The 120,000 /
230,000 army figures and the 80,000 city toll are Dio's / the historians'
figures as the script attributes them. No free-footage clip exists or is
specified — do not add one. No body photos anywhere in this story.

ADAPTATION NOTES (machinery kept from the Qin engine):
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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the statue
    hub + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A and C + diagonal links to the closing
    statue photo. Every rope draws progressively on its photo's narration
    beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). L4 cluster: wide (1800,2350) z=0.39 so
    all 9 photos in view are FULLY in frame (a one-column cluster cuts the
    statue off at the top). Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: KILLED x3, on PLACE photos only (Colchester / London /
    St Albans), never bodies. Each stamp's t0 must also appear in
    SHAKE_TIMES (stamp thud + shake). The London + St Albans stamps land
    on their naming words (30.93 / 31.67) so each is visible on its punch;
    both persist and are on screen when "killed" is spoken at 35.0.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person (especially any
portrait of Boudica — none exists), any claim about how Boudica died, any
pinned location for the final battle, any "61 AD" year card. Tags type at
22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    statue="statue.jpg", revolt_map="revolt_map.png",
    iceni_coin="iceni_coin.jpg", anglesey="anglesey.jpg",
    colchester="colchester.jpg", london_wall="london_wall.jpg",
    st_albans="st_albans.jpg", watling="watling.jpg",
    opie="opie.jpg", balkerne="balkerne.jpg",
    london_wall2="london_wall2.jpg",
    statue2="statue2.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: opie is a PORTRAIT (1920x2766) — used at 550w so its
# 792 world height fits the Row D slot; the subject (Boudica haranguing,
# imagined 1793 painting) stays fully in frame at the 0.85 punch (468px
# wide, aspect-limited max). revolt_map is the 1920px PNG render of the
# Commons SVG "Map of the Boudican Revolt" (Amitchell125, CC BY-SA 4.0) —
# the map shows Camulodunum, Londinium, Verulamium, Mona and the battle
# area WITHOUT pinning the unknown battle site. statue (hub, 1400w) is the
# Thornycroft statue from Westminster Station (Leimenide, CC BY 2.0);
# statue2 (closing) is the second statue angle (Lewis Clarke, CC BY-SA 2.0).
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.9  # 1,737 frames; voice 55.94 + 1.96 tail (film 57.9s)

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
CTA_TITLE = "BOUDICA"   # red serif title
CTA_SUB1 = "THE QUEEN WHO BURNED THREE ROMAN CITIES"  # mono (<=1000px at 40px mono)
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
# (MAP_KEY None — bare board, Theranos precedent). The Thornycroft statue
# is the HUB photo CARD (statue, 1400w at (1800,800)); the revolt map is a
# Row A photo card (revolt_map, 600w at (900,1950)).
# Layout: statue hub y~800 (1400w); two columns x=900 / x=2700, rows A-E
# y 1950-5150; closing statue photo at (1800,5950). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("statue", 1800, 800, 1400),
    ("revolt_map", 900, 1950, 600), ("iceni_coin", 2700, 1950, 600),
    ("anglesey", 900, 2750, 600), ("colchester", 2700, 2750, 600),
    ("london_wall", 900, 3550, 600), ("st_albans", 2700, 3550, 600),
    ("watling", 900, 4350, 600), ("opie", 2700, 4350, 550),
    ("balkerne", 900, 5150, 650), ("london_wall2", 2700, 5150, 550),
    ("statue2", 1800, 5950, 600),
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
MAP_CX, MAP_CY = 1800, 800
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1100, 230, 1400, 1140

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
# while the camera is still on the photo. Cluster holds z=0.43-0.55, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the statue hub + hook z~0.70; glide down the board;
# punch-in z 0.85 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; L4 wide cluster z=0.39 at
# (1800,2350) so all 9 photos in view are fully in frame; L7 cluster
# z=0.55 left column; pull-back to full board z=0.30 completes at 56.0
# (CTA text appears at CTA_T 53.9 over the settling board). NEVER FROZEN:
# drift keys ~4s apart. 0.05s snaps (map 6.54->6.59, coin 7.85->7.9,
# anglesey 20.34->20.39, map 22.59->22.64, london 30.88->30.93, st_albans
# 31.62->31.67, watling 38.42->38.47, opie 44.99->45.04, statue2
# 52.27->52.32) so no 0.1s audit sample lands mid-whip. Deliberate skips:
# the coin is NOT re-punched at "daughters"/"Nero" (L3) — the coin hold
# carries the whole will beat; the map is NOT re-punched at "raised"
# (21.8) — the anglesey punch holds through it.
# re-punched — the mound_park punch at 51.95 covers the closing recap.
K = [
     (0.0, 1800, 1314, 0.70, 0),     # opening: statue hub punch (hook)
     (1.2, 1800, 1314, 0.71, 0),     # statue hold
     (2.0, 1800, 1300, 0.72, 0),     # statue drift
     (3.06, 1800, 1314, 0.70, 0),    # statue hold
     (4.0, 1800, 1314, 0.70, 0),     # statue hold before the L2 glide
     (4.94, 1560, 1454, 0.55, 0),    # glide toward map area (L2 line start)
     (5.47, 1560, 1454, 0.55, 0),    # glide hold
     (6.5, 1560, 1440, 0.55, 0),     # glide drift (z held 0.55: map stays in frame)
     (6.54, 1560, 1440, 0.55, 0),    # hold (snap setup)
     (6.59, 900, 2374, 0.85, 0),     # map punch ("Boudica", 0.05s snap)
     (7.2, 900, 2374, 0.86, 0),      # map hold
     (7.85, 900, 2374, 0.86, 0),     # map hold (snap setup)
     (7.9, 2700, 2374, 0.85, 0),     # coin punch ("Iceni", snap)
     (8.5, 2700, 2374, 0.86, 0),     # coin hold
     (9.45, 2700, 2374, 0.85, 0),    # coin hold ("Prasutagus")
     (10.5, 2700, 2300, 0.88, 0),    # coin push-in (motion fix: 10-15s was frozen)
     (11.5, 2700, 2440, 0.84, 0),    # coin pull-back
     (12.25, 2700, 2374, 0.85, 0),   # coin hold (L3 line start)
     (13.0, 2700, 2300, 0.88, 0),    # coin push-in
     (14.21, 2700, 2440, 0.84, 0),   # coin pull-back ("Nero")
     (15.2, 2700, 2374, 0.85, 0),    # coin hold
     (16.1, 2700, 2374, 0.85, 0),    # coin hold
     (16.7, 2700, 2374, 0.85, 0),    # coin hold ("flogged" again)
     (17.55, 1800, 2350, 0.39, 0),   # L4 wide cluster (Rows A-D, all fully in frame)
     (19.0, 1800, 2340, 0.39, 0),    # cluster drift (cy, not z: opie stays in frame)
     (20.34, 1800, 2340, 0.39, 0),   # cluster hold (snap setup)
     (20.39, 900, 3174, 0.85, 0),    # anglesey punch ("Anglesey", snap)
     (21.0, 900, 3174, 0.86, 0),     # anglesey hold
     (22.59, 900, 3174, 0.86, 0),    # anglesey hold (snap setup)
     (22.64, 900, 2374, 0.85, 0),    # map re-punch ("hundred", snap)
     (23.2, 900, 2374, 0.86, 0),     # map hold
     (23.91, 900, 2374, 0.86, 0),    # map hold (L5 start)
     (25.19, 2700, 3174, 0.85, 0),   # colchester punch ("Colchester", glide lands)
     (25.8, 2700, 3174, 0.86, 0),    # colchester hold
     (27.0, 2700, 3160, 0.86, 0),    # colchester drift
     (28.56, 2700, 3174, 0.85, 0),   # colchester hold ("burned")
     (29.44, 2700, 3174, 0.85, 0),   # colchester hold ("temple", KILLED stamp)
     (30.2, 2700, 3160, 0.86, 0),    # colchester drift
     (30.88, 2700, 3160, 0.86, 0),   # colchester hold (snap setup)
     (30.93, 900, 3974, 0.85, 0),    # london punch ("London", snap, KILLED stamp)
     (31.62, 900, 3974, 0.85, 0),    # london hold (snap setup)
     (31.67, 2700, 3974, 0.85, 0),   # st_albans punch ("Saint", snap, KILLED stamp)
     (32.3, 2700, 3974, 0.86, 0),    # st_albans hold
     (33.85, 2700, 3974, 0.86, 0),   # st_albans hold
     (33.9, 2700, 3974, 0.85, 0),    # st_albans hold ("eighty")
     (35.0, 2700, 3974, 0.85, 0),    # st_albans hold ("killed")
     (36.0, 2700, 3960, 0.86, 0),    # st_albans drift
     (36.53, 900, 3950, 0.55, 0),    # L7 cluster glide (Rows C+D left column)
     (38.42, 900, 3950, 0.55, 0),    # cluster hold (snap setup)
     (38.47, 900, 4774, 0.85, 0),    # watling punch ("ten", snap)
     (39.1, 900, 4774, 0.86, 0),     # watling hold
     (40.5, 900, 4760, 0.86, 0),     # watling drift
     (41.42, 900, 4774, 0.85, 0),    # watling hold ("two")
     (42.5, 900, 4760, 0.86, 0),     # watling drift
     (43.22, 900, 4774, 0.85, 0),    # watling hold (L8 line start)
     (44.99, 900, 4774, 0.85, 0),    # watling hold (snap setup)
     (45.04, 2700, 4773, 0.85, 0),   # opie punch ("crushed", snap)
     (45.7, 2700, 4773, 0.86, 0),    # opie hold
     (47.35, 2700, 4773, 0.86, 0),   # opie hold (snap setup)
     (47.4, 2700, 4773, 0.85, 0),    # opie hold ("by" — second tag)
     (48.5, 2700, 4760, 0.86, 0),    # opie drift
     (49.6, 2700, 4773, 0.85, 0),    # opie hold
     (50.62, 2700, 4773, 0.85, 0),   # opie hold (L9 line start)
     (52.27, 2700, 4773, 0.85, 0),   # opie hold (snap setup)
     (52.32, 1800, 6373, 0.85, 0),   # statue2 punch ("Nero", snap)
     (53.0, 1800, 6373, 0.86, 0),    # statue2 hold
     (53.9, 1800, 6373, 0.86, 0),    # hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board
     (57.9, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 13
# ("80,000 KILLED") uses slot "below2" so it cannot collide with tag 12
# ("SAINT ALBANS BURNS", below1, still alive until 35.67) on the same
# photo; tag 16 ("POISON OR SICKNESS?") uses below2 for the same reason vs
# tag 15 ("THE REVOLT CRUSHED", alive until 49.04).
TAGS = [
        ("statue", "A QUEEN FLOGGED", 0.0, "below1", 0),
        ("statue", "THREE CITIES BURNED", 4.04, "below1", 0),
        ("revolt_map", "BOUDICA \u00b7 QUEEN OF THE ICENI", 6.59, "below1", 0),
        ("iceni_coin", "PRASUTAGUS DIED", 9.45, "below1", 0),
        ("iceni_coin", "THE WILL TORN UP", 12.25, "below2", 0),
        ("iceni_coin", "SEIZED \u00b7 FLOGGED", 16.7, "below1", -30),
        ("anglesey", "60 AD \u00b7 ANGLESEY", 20.39, "below1", 0),
        ("revolt_map", "120,000 MEN", 22.64, "below1", 0),
        ("colchester", "COLCHESTER BURNS", 25.19, "below1", 0),
        ("colchester", "TEMPLE AND ALL", 29.44, "below1", 0),
        ("london_wall", "LONDON BURNS", 30.93, "below1", 0),
        ("st_albans", "SAINT ALBANS BURNS", 31.67, "below1", 0),
        ("st_albans", "80,000 KILLED", 33.9, "below2", 0),
        ("watling", "10,000 AGAINST 230,000", 38.47, "below1", 0),
        ("opie", "THE REVOLT CRUSHED", 45.04, "below1", 0),
        ("opie", "POISON OR SICKNESS?", 47.4, "below2", 0),
        ("statue2", "ROME ALMOST LEFT BRITAIN", 52.32, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the statue hub (y=1450, x 300-3300);
# hub-and-spoke straight ropes from the statue hub to every photo — the
# rail is the spoke distributor (statue -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, diagonal links to
# the closing statue photo). Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1800, 1380), (1800, 1450), 0.0, 1.2),     # statue -> rail
    ((900, 1701), (900, 1450), 0.0, 1.2),       # revolt_map -> rail
    ((2700, 1636), (2700, 1450), 6.10, 1.2),    # iceni_coin -> rail
    ((900, 2199), (900, 2537), 17.55, 1.2),     # revolt_map -> anglesey
    ((2700, 2264), (2700, 2511), 24.41, 1.2),   # iceni_coin -> colchester
    ((900, 2963), (900, 3311), 30.74, 1.2),     # anglesey -> london_wall
    ((2700, 2989), (2700, 3337), 30.74, 1.2),   # colchester -> st_albans
    ((900, 3789), (900, 4111), 36.53, 1.2),     # london_wall -> watling
    ((2700, 3763), (2700, 3940), 43.22, 1.2),   # st_albans -> opie
    ((900, 4589), (900, 4892), 43.22, 1.2),     # watling -> balkerne
    ((2700, 4760), (2700, 4930), 43.22, 1.2),   # opie -> london_wall2
    ((1225, 5150), (1500, 5950), 50.62, 1.2),   # balkerne -> statue2
    ((2425, 5150), (2100, 5950), 50.62, 1.2),   # london_wall2 -> statue2
    ((1200, 1950), (2400, 1950), 6.10, 1.2),    # cross-link Row A
    ((1200, 3550), (2400, 3550), 30.74, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: statue (hook), revolt_map, iceni_coin, anglesey, colchester,
# london_wall, st_albans, watling, opie, statue2. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1800, 800), 650, 520, 0.49, 0.5),    # statue (the queen — hook)
    ((900, 1950), 280, 220, 6.59, 0.5),    # revolt_map (the revolt)
    ((2700, 1950), 280, 280, 7.9, 0.5),    # iceni_coin (the Iceni)
    ((900, 2750), 280, 180, 20.39, 0.5),   # anglesey (Mona)
    ((2700, 2750), 280, 210, 25.19, 0.5),  # colchester (the first city)
    ((900, 3550), 280, 210, 30.93, 0.5),   # london_wall (London)
    ((2700, 3550), 280, 180, 31.67, 0.5),  # st_albans (St Albans)
    ((900, 4350), 280, 210, 38.47, 0.5),   # watling (the valley)
    ((2700, 4350), 250, 370, 45.04, 0.5),  # opie (the defeat)
    ((1800, 5950), 280, 210, 52.32, 0.5),  # statue2 (the shock to Rome)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "60 AD" at L4 (spoken "sixty" 17.90). One card, 1.4s —
# the engine shows only the first matching card. The date is 60 or 61 AD
# (Tacitus 61, modern scholars favour 60); the short says "the year sixty",
# so there is NO 61 card.
YEAR_CARDS = [(17.90, 19.30, "60 AD")]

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
    # either photo column). P1 sits at y=1900 (not 1750) so the 60 AD year
    # card never meets it during the L4 cluster framing.
    add(make_paper([('QUEEN OF THE ICENI', 36), ('PRASUTAGUS \u00b7 KING', 36)], 600, 260), 1800, 1900, 0, 6.10, "make_paper", 600, 260)
    add(make_paper([('120,000 MEN', 36), ('RAISED AN ARMY', 36)], 700, 260), 1800, 3000, 0, 17.55, "make_paper", 700, 260)
    add(make_paper([('80,000 KILLED', 36), ('IN THREE CITIES', 36)], 700, 260), 1800, 3500, 0, 30.74, "make_paper", 700, 260)
    add(make_paper([('NERO', 36), ('ABANDON BRITAIN?', 36)], 600, 260), 1800, 5500, 0, 50.62, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["statue"], 1400), 1800, 800, 0, 0.0, "make_card", 1400, PHOTO["statue"]["h"])
    add(make_card(IMG["revolt_map"], 600), 900, 1950, -2, 0.0, "make_card", 600, PHOTO["revolt_map"]["h"])
    add(make_card(IMG["iceni_coin"], 600), 2700, 1950, 2, 6.10, "make_card", 600, PHOTO["iceni_coin"]["h"])
    add(make_card(IMG["anglesey"], 600), 900, 2750, -2, 17.55, "make_card", 600, PHOTO["anglesey"]["h"])
    add(make_card(IMG["colchester"], 600), 2700, 2750, 2, 24.41, "make_card", 600, PHOTO["colchester"]["h"])
    add(make_card(IMG["london_wall"], 600), 900, 3550, -2, 30.74, "make_card", 600, PHOTO["london_wall"]["h"])
    add(make_card(IMG["st_albans"], 600), 2700, 3550, 2, 30.74, "make_card", 600, PHOTO["st_albans"]["h"])
    add(make_card(IMG["watling"], 600), 900, 4350, -2, 36.53, "make_card", 600, PHOTO["watling"]["h"])
    add(make_card(IMG["opie"], 550), 2700, 4350, 2, 43.22, "make_card", 550, PHOTO["opie"]["h"])
    add(make_card(IMG["balkerne"], 650), 900, 5150, -2, 43.22, "make_card", 650, PHOTO["balkerne"]["h"])
    add(make_card(IMG["london_wall2"], 550), 2700, 5150, 2, 43.22, "make_card", 550, PHOTO["london_wall2"]["h"])
    add(make_card(IMG["statue2"], 600), 1800, 5950, 0, 50.62, "make_card", 600, PHOTO["statue2"]["h"])
    # Three KILLED stamps, all on PLACE photos, never bodies: Colchester
    # (L5, "temple" 29.44) and London (L6, "London" 30.93) + St Albans
    # (L6, "Saint" 31.67). The London + St Albans stamps land on their
    # naming words so each is visible on its punch; both persist and are on
    # screen when "killed" is spoken at 35.0. All persist. Never on bodies.
    return [(make_stamp("KILLED"), (2700, 2750), -12, 29.44, None),
            (make_stamp("KILLED"), (900, 3550), -12, 30.93, None),
            (make_stamp("KILLED"), (2700, 3550), -12, 31.67, None)]

SHAKE_TIMES = (29.44, 30.93, 31.67)  # stamp slams: KILLED x3 (Colchester / London / St Albans); shake 0.35 s, RGB split 0.2 s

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
