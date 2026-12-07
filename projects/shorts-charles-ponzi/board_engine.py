"""Charles Ponzi — SHORT (vertical 9:16, #37). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Boudica vertical short engine
(projects/shorts-boudica/board_engine.py), itself forked from Qin Shi Huang /
Frank Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, NO stamps, YEAR_CARDs, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/charles-ponzi-s1/
(BEAT-NOTES.md + STATE.md). Voice 56.33s, film DUR 58.3s = 1,749 frames.
12 photos, each once; NO background map (MAP_KEY None — bare board, Theranos
precedent). The Ponzi 1920 portrait is the HUB (1100w at top). Three
YEAR_CARDs ("1920", "1934", "1949"). NO KILLED stamps — nobody was killed
in this story; the red annotation is the red oval on the coupon (L3/L4)
and the red circle on the 160,000,000-vs-27,000 numbers paper (L7).

HARD FLAGS (BEAT-NOTES.md + task): $15M taken in vs $20M lost/owed — keep
the two figures distinct and exact (the short says only "investors lost
twenty million dollars"); Ponzi did NOT invent the method (William "520%
Miller", 1899 — the short says he "built" the scheme, never that he
invented it; the CTA line reads "THE MAN BEHIND THE PONZI SCHEME", never
"invented"); NO KILLED stamps in this short. No free footage — none known
or planned. NEVER generate a fake photo of a real person; never a film/TV
still; never a copyrighted news photo. All 12 photos are licence-verified
Wikimedia Commons files (11 public domain, 1 CC BY 2.0 — Tremont Street
1920, credited in the description only).

ADAPTATION NOTES (machinery kept from the Boudica engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has no map (MAP_KEY None).
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo — EXCEPT ponzi_office, whose t0 is the previous
    word "was" (5.92) so its punch at "Charles" (6.06) is not mid-fade and
    the card is not half off-frame during the L2 approach glide.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above). Type at 22 chars/s,
    fade at t0+3.5. Font Courier Prime Bold 38. A tag box counts only when
    ENTIRELY off-frame (strict rule). Tag 2 ("BANKS PAID 5% A YEAR") uses
    slot "above" so it cannot collide with paper P1 during the L2 glide.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub +
    vertical chains down each column (each photo linked to the one above
    it) + cross-links at Rows A and C + diagonal links to the closing
    atlanta photo. Every rope draws progressively on its photo's narration
    beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). dont_be_ponzied is a very tall ad
    (0.45 aspect, 450w) so its punch uses z=1.00 (450px, aspect-limited
    max). L5 cluster z=0.45 (both columns + papers fully in frame);
    L7 cluster z=0.42; year-card cluster (1400,6200,0.50); full-board
    reveal z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title (90px — a 110px title rendered 1,108px wide
    and clipped) + mono lines, fade to black over the last 0.6s.
 9. Stamps: NONE in this story. SHAKE_TIMES is empty; no thuds in the SFX
    bed (audit gate (k) expects thud == []).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person (especially any
portrait of Ponzi other than the verified Commons photos), any KILLED
stamp, any claim that Ponzi invented the method, any "$15M lost" / "$20M
taken in" mix-up. Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    ponzi1920="ponzi1920.jpg", coupon="coupon.jpg",
    ponzi_office="ponzi_office.jpg", immigrants="immigrants.jpg",
    washington_st="washington_st.jpg", kings_chapel="kings_chapel.jpg",
    tremont="tremont.jpg", locomobile="locomobile.jpg",
    barron="barron.jpg", dont_be="dont_be.jpg",
    ponzi_mug="ponzi_mug.jpg",
    atlanta="atlanta_prison.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: ponzi1920 is a PORTRAIT (538x697) — the hub at 1100w
# (h 1425) so it fits above Row A; dont_be is a VERY TALL ad (866x1923,
# 0.45 aspect) — used at 450w (h 1000) in Row E; barron (1920x2356) and
# washington_st (1920x2395) are tall portraits at 550w. All 12 photos are
# Wikimedia Commons, licence-verified 2026-12-06 (11 public domain;
# tremont CC BY 2.0 — credited in the description only, never on screen).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.3  # 1,749 frames; voice 56.33 + 1.97 tail (film 58.3s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.3-58.3)
CTA_TITLE = "CHARLES PONZI"   # red serif title (90px — 110px clipped at 1,108px)
CTA_SUB1 = "THE MAN BEHIND THE PONZI SCHEME"  # mono (<=1000px at 40px mono); NEVER "invented"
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
# (MAP_KEY None — bare board, Theranos precedent). The Ponzi 1920 portrait
# is the HUB photo CARD (ponzi1920, 1100w at (1800,820)).
# Layout: hub y~820 (1100w, h 1425); two columns x=900 / x=2700, rows A-E
# y 2050-5550; closing atlanta photo at (1800,6150). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("ponzi1920", 1800, 820, 1100),
    ("coupon", 900, 2050, 600), ("ponzi_office", 2700, 2050, 600),
    ("immigrants", 900, 2850, 600), ("washington_st", 2700, 2850, 550),
    ("kings_chapel", 900, 3750, 600), ("tremont", 2700, 3750, 600),
    ("locomobile", 900, 4650, 600), ("barron", 2700, 4650, 550),
    ("dont_be", 900, 5550, 450), ("ponzi_mug", 2700, 5550, 600),
    ("atlanta", 1800, 6150, 600),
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
     (0.0, 1800, 1334, 0.70, 0),     # opening: hub punch (hook)
     (1.2, 1800, 1334, 0.71, 0),     # hub hold
     (2.0, 1800, 1320, 0.72, 0),     # hub drift
     (3.06, 1800, 1334, 0.70, 0),    # hub hold
     (4.0, 1800, 1334, 0.70, 0),     # hub hold before the L2 glide
     (5.0, 2000, 1680, 0.60, 0),     # glide toward office (L2 line start)
     (6.01, 2000, 1680, 0.60, 0),    # glide hold (snap setup)
     (6.06, 2700, 2474, 0.85, 0),    # office punch ("Charles", snap)
     (6.7, 2700, 2474, 0.86, 0),     # office hold
     (7.33, 2700, 2474, 0.86, 0),    # office hold (snap setup)
     (7.38, 900, 3274, 0.85, 0),     # immigrants punch ("Italian", snap)
     (8.0, 900, 3274, 0.86, 0),      # immigrants hold
     (8.9, 900, 3274, 0.85, 0),      # immigrants hold ("Boston")
     (9.40, 1800, 2000, 0.42, 0),    # year-card cluster (glide lands at "nineteen")
     (10.0, 1800, 1990, 0.42, 0),    # cluster drift (cy, not z: kings stays in frame)
     (10.60, 1800, 2000, 0.42, 0),   # cluster hold
     (11.64, 1800, 2000, 0.42, 0),   # cluster hold (snap setup)
     (11.69, 900, 2474, 0.85, 0),    # coupon punch ("coupon", snap)
     (12.3, 900, 2474, 0.86, 0),     # coupon hold
     (13.5, 900, 2474, 0.85, 0),     # coupon hold ("Italy")
     (15.5, 900, 2460, 0.86, 0),     # coupon drift
     (16.5, 900, 2474, 0.85, 0),     # coupon hold
     (17.33, 900, 2474, 0.85, 0),    # coupon hold (snap setup)
     (17.38, 900, 2429, 0.95, 0),    # coupon re-punch ("letter", snap, tighter)
     (18.0, 900, 2429, 0.96, 0),     # coupon hold
     (19.5, 900, 2429, 0.95, 0),     # coupon hold ("single coupon")
     (20.5, 900, 2440, 0.94, 0),     # coupon drift ("loophole")
     (21.5, 900, 2429, 0.95, 0),     # coupon hold ("Securities")
     (22.5, 900, 2429, 0.95, 0),     # coupon hold (L4 ends)
     (23.6, 1800, 3300, 0.42, 0),    # L5 cluster (glide lands 0.28s into L5)
     (24.5, 1800, 3300, 0.42, 0),    # cluster hold
     (26.0, 1800, 3290, 0.42, 0),    # cluster drift (cy, not z: tremont stays in frame)
     (27.59, 1800, 3290, 0.42, 0),   # cluster hold (snap setup)
     (27.64, 2700, 3274, 0.85, 0),   # washington punch ("lined", snap)
     (28.3, 2700, 3274, 0.86, 0),    # washington hold
     (29.33, 2700, 3274, 0.86, 0),   # washington hold (snap setup)
     (29.38, 900, 4174, 0.85, 0),    # kings punch ("School", snap)
     (30.0, 900, 4174, 0.86, 0),     # kings hold
     (30.50, 900, 4174, 0.85, 0),    # kings hold (snap setup)
     (30.82, 900, 4174, 0.85, 0),    # kings hold (snap setup)
     (30.87, 900, 5074, 0.85, 0),    # locomobile punch ("summer", snap)
     (31.71, 900, 5074, 0.86, 0),    # locomobile hold
     (32.5, 900, 5074, 0.86, 0),     # locomobile hold
     (34.0, 900, 5060, 0.86, 0),     # locomobile drift ("paid")
     (35.5, 900, 5074, 0.85, 0),     # locomobile hold
     (36.80, 900, 5074, 0.85, 0),    # locomobile hold (glide setup)
     (37.5, 1800, 4100, 0.42, 0),    # L7 cluster (glide lands 0.65s into L7)
     (38.5, 1800, 4090, 0.42, 0),    # cluster drift
     (39.5, 1800, 4100, 0.42, 0),    # cluster drift
     (40.07, 1800, 4100, 0.42, 0),   # cluster hold (snap setup)
     (40.12, 2700, 5074, 0.85, 0),   # barron punch ("Barron", snap)
     (40.7, 2700, 5074, 0.86, 0),    # barron hold
     (41.5, 2700, 5074, 0.85, 0),    # barron hold ("sums", "coupons")
     (42.5, 2700, 5060, 0.86, 0),    # barron drift
     (43.51, 2700, 5074, 0.85, 0),   # barron hold (snap setup)
     (43.95, 2700, 5074, 0.85, 0),   # barron hold (snap setup)
     (44.0, 900, 5910, 1.00, 0),     # dont_be punch ("August", snap, z=1.00)
     (44.6, 900, 5910, 1.00, 0),     # dont_be hold
     (45.5, 900, 5900, 1.00, 0),     # dont_be drift
     (46.5, 900, 5910, 1.00, 0),     # dont_be hold ("mail fraud")
     (47.68, 900, 5910, 1.00, 0),    # dont_be hold (snap setup)
     (47.73, 2700, 5974, 0.85, 0),   # mug punch ("lost", snap)
     (48.3, 2700, 5974, 0.86, 0),    # mug hold
     (49.48, 2700, 5974, 0.85, 0),   # mug hold (snap setup)
     (49.82, 2700, 5974, 0.85, 0),   # mug hold (snap setup)
     (49.87, 1800, 6574, 0.85, 0),   # atlanta punch ("prison", snap)
     (50.5, 1800, 6574, 0.86, 0),    # atlanta hold
     (51.11, 1400, 6200, 0.50, 0),   # year-card cluster (glide lands at "nineteen" 1934)
     (52.0, 1400, 6200, 0.51, 0),    # cluster drift
     (53.0, 1400, 6190, 0.50, 0),    # cluster drift (year 1949 at 53.16)
     (54.25, 1400, 6200, 0.50, 0),   # cluster hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board
     (58.3, 1800, 3200, 0.30, 0),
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
        ("ponzi1920", "50% IN 45 DAYS", 0.0, "below1", 0),
        ("ponzi1920", "BANKS PAID 5% A YEAR", 3.27, "above", 0),
        ("ponzi_office", "CHARLES PONZI \u00b7 BOSTON", 6.06, "below1", 0),
        ("immigrants", "AN ITALIAN IMMIGRANT", 7.38, "below1", 0),
        ("coupon", "THE POSTAGE COUPON", 11.69, "below1", 0),
        ("coupon", "ONE LETTER FROM SPAIN", 17.38, "below1", 0),
        ("kings_chapel", "SCHOOL STREET", 29.38, "below1", 0),
        ("locomobile", "A MILLION DOLLARS A DAY", 31.76, "below1", 0),
        ("barron", "THE SUMS DID NOT ADD UP", 40.12, "below1", 0),
        ("dont_be", "AUGUST 1920 \u00b7 COLLAPSE", 44.0, "below1", 0),
        ("atlanta", "PRISON \u00b7 DEPORTED \u00b7 PENNILESS", 49.87, "below1", -40),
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
    ((300, 1600), (3300, 1600), 0.0, 1.2),      # rail
    ((1800, 1532), (1800, 1600), 0.0, 1.2),     # ponzi1920 -> rail
    ((900, 1830), (900, 1600), 10.65, 1.2),     # coupon -> rail
    ((2700, 1870), (2700, 1600), 5.55, 1.2),    # ponzi_office -> rail
    ((900, 2270), (900, 2640), 10.65, 1.2),     # coupon -> immigrants
    ((2700, 2230), (2700, 2507), 23.32, 1.2),   # ponzi_office -> washington_st
    ((900, 3060), (900, 3514), 23.32, 1.2),     # immigrants -> kings_chapel
    ((2700, 3193), (2700, 3510), 23.32, 1.2),   # washington_st -> tremont
    ((900, 3986), (900, 4337), 30.55, 1.2),     # kings_chapel -> locomobile
    ((2700, 3990), (2700, 4313), 36.85, 1.2),   # tremont -> barron
    ((900, 4963), (900, 5050), 43.56, 1.2),     # locomobile -> dont_be
    ((2700, 4987), (2700, 5344), 43.56, 1.2),   # barron -> ponzi_mug
    ((1125, 5550), (1500, 5972), 49.53, 1.2),   # dont_be -> atlanta
    ((2400, 5550), (2100, 5972), 49.53, 1.2),   # ponzi_mug -> atlanta
    ((1200, 2050), (2400, 2050), 10.65, 1.2),   # cross-link Row A
    ((1200, 3750), (2400, 3750), 23.32, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: statue (hook), revolt_map, iceni_coin, anglesey, colchester,
# london_wall, st_albans, watling, opie, statue2. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1800, 820), 500, 650, 0.0, 0.5),     # ponzi1920 (the man — hook)
    ((2700, 2050), 280, 170, 6.06, 0.5),   # ponzi_office (Boston, 1920)
    ((900, 2850), 280, 200, 7.38, 0.5),    # immigrants (the arrival)
    ((900, 2050), 280, 210, 11.69, 0.5),   # coupon (the trick)
    ((2700, 2850), 260, 320, 27.64, 0.5),  # washington_st (the queues)
    ((900, 3750), 280, 220, 29.38, 0.5),   # kings_chapel (School Street)
    ((900, 4650), 280, 290, 30.87, 0.5),   # locomobile (the high life)
    ((2700, 4650), 260, 320, 40.12, 0.5),  # barron (the sums)
    ((900, 5550), 210, 460, 44.0, 0.5),    # dont_be (his name = fraud)
    ((2700, 5550), 280, 190, 47.73, 0.5),  # ponzi_mug (charged)
    ((1800, 6150), 280, 170, 49.87, 0.5),  # atlanta (prison)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "60 AD" at L4 (spoken "sixty" 17.90). One card, 1.4s —
# the engine shows only the first matching card. The date is 60 or 61 AD
# (Tacitus 61, modern scholars favour 60); the short says "the year sixty",
# so there is NO 61 card.
YEAR_CARDS = [(9.40, 10.80, "1920"), (51.11, 52.50, "1934"), (53.16, 54.60, "1949")]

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
        text_center(d, 700, CTA_TITLE, font(SERIF, 90), RED+(al,))
        text_center(d, 880, CTA_SUB1, font(MONO, 40), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column). P1 sits at y=1780 so the 1920 year card never
    # meets it during the L2 cluster framing; P4 sits at y=4900 so the 1934
    # / 1949 year cards never meet it during the L9 cluster framing.
    add(make_paper([('50% IN 45 DAYS', 36), ('BANKS PAID 5% A YEAR', 36)], 700, 260), 1800, 1780, 0, 0.0, "make_paper", 700, 260)
    add(make_paper([('160,000,000 NEEDED', 36), ('ONLY 27,000 EXISTED', 36)], 700, 260), 1800, 3350, 0, 36.85, "make_paper", 700, 260)
    add(make_paper([('$20,000,000 LOST', 36), ('30 CENTS ON THE DOLLAR', 36)], 700, 260), 1800, 4250, 0, 43.56, "make_paper", 700, 260)
    add(make_paper([('PRISON \u00b7 DEPORTED', 36), ('DIED PENNILESS \u00b7 $75', 36)], 700, 260), 1800, 4900, 0, 49.53, "make_paper", 700, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo — except ponzi_office (t0 5.92, the previous
    # word before its "Charles" punch at 6.06).
    add(make_card(IMG["ponzi1920"], 1100), 1800, 820, 0, 0.0, "make_card", 1100, PHOTO["ponzi1920"]["h"])
    add(make_card(IMG["ponzi_office"], 600), 2700, 2050, 2, 5.92, "make_card", 600, PHOTO["ponzi_office"]["h"])
    add(make_card(IMG["immigrants"], 600), 900, 2850, -2, 5.55, "make_card", 600, PHOTO["immigrants"]["h"])
    add(make_card(IMG["coupon"], 600), 900, 2050, -2, 10.65, "make_card", 600, PHOTO["coupon"]["h"])
    add(make_card(IMG["washington_st"], 550), 2700, 2850, 2, 23.32, "make_card", 550, PHOTO["washington_st"]["h"])
    add(make_card(IMG["kings_chapel"], 600), 900, 3750, -2, 23.32, "make_card", 600, PHOTO["kings_chapel"]["h"])
    add(make_card(IMG["tremont"], 600), 2700, 3750, 2, 23.32, "make_card", 600, PHOTO["tremont"]["h"])
    add(make_card(IMG["locomobile"], 600), 900, 4650, -2, 30.55, "make_card", 600, PHOTO["locomobile"]["h"])
    add(make_card(IMG["barron"], 550), 2700, 4650, 2, 36.85, "make_card", 550, PHOTO["barron"]["h"])
    add(make_card(IMG["dont_be"], 450), 900, 5550, -2, 43.56, "make_card", 450, PHOTO["dont_be"]["h"])
    add(make_card(IMG["ponzi_mug"], 600), 2700, 5550, 2, 43.56, "make_card", 600, PHOTO["ponzi_mug"]["h"])
    add(make_card(IMG["atlanta"], 600), 1800, 6150, 0, 49.53, "make_card", 600, PHOTO["atlanta"]["h"])
    # NO stamps in this story — nobody was killed. The red annotation is
    # the red oval on the coupon (L3/L4) and the red circle on the
    # 160,000,000-vs-27,000 numbers paper (L7). Return an empty stamp list.
    return []

SHAKE_TIMES = ()  # NO stamps in this story — nobody was killed; no thuds in the SFX bed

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
