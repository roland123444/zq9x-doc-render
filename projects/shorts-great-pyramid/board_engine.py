"""Great Pyramid — SHORT (vertical 9:16, #32). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Qin Shi Huang vertical short engine
(projects/shorts-qin-shi-huang/board_engine.py), itself forked from Frank
Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, verdict stamps, YEAR_CARDs, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/great-pyramid-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.83s, film DUR 57.8s = 1,734 frames.
12 photos, each once; the hub is the ground-level Great Pyramid photo.
Two YEAR_CARDs (2560 BC, 1990). One stamp: NOT SLAVES on the workers' town
plan (L4). No KILLED stamps — nobody is killed in this story.

HARD FLAGS (BEAT-NOTES.md):
- Labour was organised state service (corvee/bak) — NEVER "paid wages",
  "volunteers", or "free men" anywhere. Herodotus NEVER wrote "slaves" —
  do NOT add "Herodotus said slaves" anywhere.
- NO long exists for this topic and NO pre-verified asset folder — every
  image sourced from Wikimedia Commons and licence-verified (see
  assets/CREDITS.json). TWO LICENCE TRAPS respected: AERA excavation
  photos of Heit el-Ghurab are COPYRIGHTED (never pulled); photos of the
  Merer papyrus are licence-UNVERIFIED (never pulled — the logbook beat
  is a paper card, never a faked papyrus photo). Never a fake photo of a
  real person, never a photo standing in for the wrong year/place, never
  a skeleton/body photo (cemetery beat = 1903 photo of Giza mastaba
  tombs, place only). Never a generated face of Khufu (ivory statuette
  photo only). The Herodotus bust is a later Roman-era bust, tagged as
  such. The Meketre model is ~600 years later than Giza, tagged as a
  tomb model. The town plan + pyramid cross-section are labelled
  generated DIAGRAMS (place/scene only), never presented as photographs.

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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    + vertical chains down each column (each photo linked to the one above
    it) + cross-links at Rows A and C + diagonal links to the closing
    pyramid photo. Every rope draws progressively on its photo's narration
    beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamp: NOT SLAVES, never bodies. Its t0 must also appear in
    SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person (especially any
generated face of Khufu), any claim that labour was paid wages / volunteers
/ free men, any "Herodotus said slaves" claim, any "KHUFU'S TOWN" tag, any
claim Merer built the pyramid, any KILLED stamp. Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    pyramid_ground="pyramid_ground.jpg", pyramid_aerial="pyramid_aerial.jpg",
    khufu_statuette="khufu_statuette.jpg", herodotus_bust="herodotus_bust.jpg",
    giza_map="giza_map.png", sphinx="sphinx.jpg",
    town_plan="town_plan.jpg", meketre_model="meketre_model.jpg",
    cemetery_tombs="cemetery_tombs.jpg", cross_section="cross_section.jpg",
    nile_boat="nile_boat.jpg", pyramid_closing="pyramid_closing.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: khufu_statuette is a PORTRAIT (1715x2147) — used at
# 500w so its 626 world height fits the Row A slot; giza_map is the
# MesserWoland Giza complex map (1204x1177 SVG, rendered 1920x1877 PNG).
# town_plan + cross_section are the labelled generated diagrams (1200x900).
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.8  # 1,734 frames; voice 55.83 + 1.97 tail (film 57.8s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.8-57.8)
CTA_TITLE = "THE GREAT PYRAMID"   # red serif title
CTA_TITLE_SIZE = 90  # was 110: 1108px wide, clipped T/D at both edges (fix 2026-12-06); 90 -> 907px, ~86px margins
CTA_SUB1 = "NOT BUILT BY SLAVES"  # mono (<=1000px at 40px mono)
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
# (MAP_KEY None — bare board, Theranos precedent). The pyramid_ground photo
# is the hub CARD (1400w at (1800,800)).
# Layout: pyramid hub y~800 (1400w); two columns x=900 / x=2700, rows A-E
# y 1950-5150; closing pyramid photo at (1800,5950). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("pyramid_ground", 1800, 800, 1400),
    ("pyramid_aerial", 900, 1950, 600), ("khufu_statuette", 2700, 1950, 500),
    ("herodotus_bust", 900, 2750, 600), ("giza_map", 2700, 2750, 600),
    ("sphinx", 900, 3550, 600), ("town_plan", 2700, 3550, 600),
    ("meketre_model", 900, 4350, 600), ("cemetery_tombs", 2700, 4350, 600),
    ("cross_section", 900, 5150, 600), ("nile_boat", 2700, 5150, 600),
    ("pyramid_closing", 1800, 5950, 600),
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
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1100, 363, 1400, 875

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
# Camera: start near the hub + hook z~0.70; glide down the board;
# punch-in z 0.85-0.90 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.55;
# pull-back to full board z=0.30 completes at 56.0 (CTA text appears at
# CTA_T 53.8 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Cross-board re-punches use 0.05s snaps (e.g. statuette 6.59->6.64,
# aerial 8.20->8.25, town 25.74->25.79) so no 0.1s audit sample lands
# mid-whip. Deliberate skips: the hub is NOT re-punched at "twenty-five"
# (4.59) — the camera already holds it from the hook punch, and the 2560 BC
# year card lands on it; L8 "red paint" (44.41) and "Friends" (45.8) are
# NOT re-punched — the cross-section punch at 43.48 covers them.
K = [
     (0.0, 1400, 1900, 0.70, 0),     # opening: hub area in view
     (1.52, 1800, 1314, 0.70, 0),    # hub punch ("slaves") — hook photo
     (2.2, 1800, 1314, 0.71, 0),     # hub hold
     (3.06, 1800, 1314, 0.70, 0),    # hub hold
     (4.0, 1800, 1314, 0.70, 0),     # hub hold before L2
     (4.33, 1800, 1314, 0.70, 0),    # L2 hold on the hub (2560 BC year card 4.59)
     (5.0, 1800, 1314, 0.71, 0),     # hub drift
     (6.0, 1800, 1300, 0.72, 0),     # hub drift
     (6.59, 1800, 1314, 0.71, 0),    # snap setup
     (6.64, 2700, 2350, 0.90, 0),    # statuette punch ("Khufu", snap)
     (7.3, 2700, 2350, 0.91, 0),     # statuette hold
     (8.20, 2700, 2350, 0.90, 0),    # snap setup
     (8.25, 900, 2310, 0.85, 0),     # aerial punch ("blocks", snap)
     (9.0, 900, 2310, 0.86, 0),      # aerial hold
     (9.37, 900, 2310, 0.85, 0),     # aerial hold ("forty-six")
     (10.0, 900, 2300, 0.86, 0),     # aerial drift
     (10.6, 900, 2300, 0.86, 0),     # hold
     (11.01, 900, 3150, 0.55, 0),    # L3 cluster glide (Rows A+B, left column centred)
     (12.05, 900, 3150, 0.55, 0),    # snap setup
     (12.1, 900, 3173, 0.85, 0),     # bust punch ("Herodotus", snap)
     (12.8, 900, 3173, 0.86, 0),     # bust hold
     (15.24, 900, 3173, 0.85, 0),    # bust hold ("hundred thousand")
     (16.63, 900, 3173, 0.85, 0),    # bust hold ("gangs")
     (17.97, 900, 3173, 0.86, 0),    # snap setup
     (18.02, 900, 3750, 0.55, 0),    # L4 cluster glide (Rows B+C, left column centred)
     (19.5, 900, 3750, 0.56, 0),     # drift (board check L4 cluster)
     (20.59, 900, 3750, 0.55, 0),    # snap setup
     (20.64, 2700, 3973, 0.85, 0),   # town punch ("town", snap) + NOT SLAVES stamp
     (21.3, 2700, 3973, 0.86, 0),    # town hold
     (22.55, 2700, 3973, 0.85, 0),   # snap setup
     (22.6, 2700, 3173, 0.85, 0),    # map punch ("Heit", snap)
     (23.3, 2700, 3173, 0.86, 0),    # map hold
     (24.91, 2700, 3173, 0.85, 0),   # snap setup
     (24.96, 900, 3973, 0.85, 0),    # sphinx punch ("Sphinx", snap)
     (25.6, 900, 3973, 0.86, 0),     # sphinx hold
     (25.74, 900, 3973, 0.86, 0),    # snap setup
     (25.79, 2700, 3973, 0.85, 0),   # town re-punch ("bakeries", snap)
     (26.4, 2700, 3973, 0.86, 0),    # town hold
     (27.18, 2700, 3973, 0.85, 0),   # town hold ("barracks")
     (29.65, 2700, 3973, 0.86, 0),   # snap setup
     (29.7, 900, 4750, 0.55, 0),     # L6 cluster glide (Rows C+D, left column centred)
     (30.35, 900, 4750, 0.55, 0),    # snap setup
     (30.4, 900, 4773, 0.85, 0),     # meketre punch ("bread", snap)
     (31.1, 900, 4773, 0.86, 0),     # meketre hold
     (32.8, 900, 4773, 0.85, 0),     # meketre hold ("broken bones")
     (34.83, 900, 4773, 0.86, 0),    # snap setup
     (34.88, 900, 4750, 0.55, 0),    # L7 cluster glide (1990 year card 34.96)
     (36.35, 900, 4750, 0.55, 0),    # snap setup
     (36.4, 2700, 4773, 0.85, 0),    # cemetery punch ("horse", snap)
     (37.1, 2700, 4773, 0.86, 0),    # cemetery hold
     (39.16, 2700, 4773, 0.86, 0),   # cemetery hold ("cemetery")
     (40.39, 2700, 4773, 0.85, 0),   # cemetery hold ("graves")
     (42.06, 2700, 4773, 0.86, 0),   # snap setup
     (42.11, 900, 5550, 0.55, 0),    # L8 cluster glide (Rows D+E, left column centred)
     (43.43, 900, 5550, 0.55, 0),    # snap setup
     (43.48, 900, 5573, 0.85, 0),    # cross punch ("King's", snap)
     (44.41, 900, 5573, 0.86, 0),    # cross hold ("red paint")
     (45.8, 900, 5573, 0.86, 0),     # cross hold ("Friends")
     (47.26, 900, 5573, 0.86, 0),    # snap setup
     (47.31, 2700, 5573, 0.85, 0),   # boat punch ("Merer", snap)
     (48.0, 2700, 5573, 0.86, 0),    # boat hold
     (49.44, 2700, 5573, 0.86, 0),   # boat hold ("Tura")
     (50.2, 2700, 5573, 0.86, 0),    # snap setup
     (50.25, 1800, 6373, 0.85, 0),   # closing punch (L9 start, snap)
     (51.0, 1800, 6373, 0.86, 0),    # closing hold
     (53.8, 1800, 6373, 0.86, 0),    # hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board (tag 13 dies 55.05)
     (57.8, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. All tags use slot
# "below1" — overlapping-in-time tags anchor to different photos, and the
# audit verifies at 0.1s that a tag whose photo is off-frame returns no box,
# so no two live tags ever share the screen.
TAGS = [
        ("pyramid_ground", "NOT BUILT BY SLAVES", 0.0, "below1", 0),
        ("pyramid_ground", "KHUFU \u00b7 2560 BC", 4.33, "below1", 0),
        ("khufu_statuette", "PHARAOH KHUFU", 6.64, "below1", 0),
        ("pyramid_aerial", "2.3 MILLION BLOCKS", 8.25, "below1", 0),
        ("herodotus_bust", "HERODOTUS \u00b7 100,000 MEN", 12.1, "below1", 0),
        ("town_plan", "A TOWN, NOT A CAMP", 20.64, "below1", 0),
        ("giza_map", "HEIT EL-GHURAB", 22.6, "below1", 0),
        ("sphinx", "SOUTH OF THE SPHINX", 24.96, "below1", 0),
        ("meketre_model", "BREAD \u00b7 BEER \u00b7 MEAT", 30.4, "below1", 0),
        ("cemetery_tombs", "600 GRAVES \u00b7 1990", 39.16, "below1", 0),
        ("cross_section", "FRIENDS OF KHUFU", 45.8, "below1", 0),
        ("nile_boat", "TURA \u2192 GIZA BY BOAT", 49.44, "below1", 0),
        ("pyramid_closing", "TOMBS BESIDE A KING", 51.05, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the pyramid hub (y=1450, x 300-3300);
# hub-and-spoke straight ropes from the pyramid_ground hub to every photo —
# the rail is the spoke distributor (hub -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, diagonal links to
# the closing pyramid photo). Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1800, 1237), (1800, 1450), 0.0, 1.2),     # pyramid_ground hub -> rail
    ((900, 1736), (900, 1450), 4.33, 1.2),      # pyramid_aerial -> rail
    ((2700, 1623), (2700, 1450), 4.33, 1.2),    # khufu_statuette -> rail
    ((900, 2164), (900, 2536), 11.01, 1.2),     # aerial -> bust
    ((2700, 2277), (2700, 2443), 11.01, 1.2),   # statuette -> map
    ((900, 2964), (900, 3336), 18.02, 1.2),     # bust -> sphinx
    ((2700, 3057), (2700, 3311), 18.02, 1.2),   # map -> town
    ((900, 3764), (900, 4096), 29.7, 1.2),      # sphinx -> meketre
    ((2700, 3789), (2700, 4113), 29.7, 1.2),    # town -> cemetery
    ((900, 4604), (900, 4911), 42.11, 1.2),     # meketre -> cross
    ((2700, 4587), (2700, 4936), 42.11, 1.2),   # cemetery -> boat
    ((1200, 5150), (1500, 5950), 50.25, 1.2),   # cross -> closing
    ((2400, 5150), (2100, 5950), 50.25, 1.2),   # boat -> closing
    ((1214, 1950), (2436, 1950), 11.01, 1.2),   # cross-link Row A
    ((1214, 3550), (2386, 3550), 18.02, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: pyramid_ground (hook), khufu_statuette, pyramid_aerial,
# herodotus_bust, town_plan, giza_map, meketre_model, cemetery_tombs,
# pyramid_closing. Each draws on its narration beat (t0 = the naming word
# start). The closing oval (50.25) is load-bearing: at the 50.25 snap to
# the closing punch the two closing ropes are only ~11% drawn and their
# stubs fall off-frame, so without it the frame at ~50.5 has NO red at all
# (proof v01 failed t=50.5 with 0 red px).
ELLS = [
    ((1800, 800), 400, 350, 1.52, 0.5),    # hub ground (the pyramid — hook)
    ((2700, 1950), 220, 280, 6.64, 0.5),   # statuette (Khufu)
    ((900, 1950), 260, 170, 8.25, 0.5),    # aerial (the blocks)
    ((900, 2750), 260, 170, 12.1, 0.5),    # bust (Herodotus)
    ((2700, 3550), 260, 170, 20.64, 0.5),  # town (the town)
    ((2700, 2750), 260, 200, 22.6, 0.5),   # map (Heit el-Ghurab)
    ((900, 4350), 260, 170, 30.4, 0.5),    # meketre (bread/beer/meat)
    ((2700, 4350), 260, 170, 39.16, 0.5),  # cemetery (the graves)
    ((1800, 5950), 260, 170, 50.25, 0.5),  # closing (the pyramid — L9)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "259 BC" at L2 (spoken "fifty-nine" 5.47), "221 BC" at L2
# (spoken "twenty-one" 8.48), "210 BC" at L6 (spoken "ten" 29.47),
# "1974" at L8 (spoken "seventy-four" 43.33). All cards are 1.4s each —
# the engine shows only the first matching card.
YEAR_CARDS = [(4.59, 5.99, "2560 BC"), (34.96, 36.36, "1990")]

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
        text_center(d, 700, CTA_TITLE, font(SERIF, CTA_TITLE_SIZE), RED+(al,))
        text_center(d, 880, CTA_SUB1, font(MONO, 40), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column).
    add(make_paper([('2.3 MILLION BLOCKS', 36), ('146.5 M HIGH', 36)], 600, 260), 1800, 1750, 0, 4.33, "make_paper", 600, 260)
    add(make_paper([('HERODOTUS', 36), ('5TH CENTURY BC', 36)], 600, 260), 1800, 2450, 0, 11.01, "make_paper", 600, 260)
    add(make_paper([('20,000-30,000', 36), ('WORKERS', 36)], 600, 260), 1800, 3000, 0, 22.6, "make_paper", 600, 260)
    add(make_paper([('600 GRAVES', 36), ('BESIDE THE PYRAMID', 30)], 700, 260), 1800, 3500, 0, 34.88, "make_paper", 700, 260)
    add(make_paper([('FRIENDS OF KHUFU', 36), ('INSPECTOR MERER', 36), ('LOGBOOK \u00b7 TURA \u2192 GIZA', 28)], 700, 340), 1800, 5500, 0, 42.11, "make_paper", 700, 340)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. Hub + Row A appear at 0.0.
    add(make_card(IMG["pyramid_ground"], 1400), 1800, 800, 0, 0.0, "make_card", 1400, PHOTO["pyramid_ground"]["h"])
    add(make_card(IMG["pyramid_aerial"], 600), 900, 1950, -2, 0.0, "make_card", 600, PHOTO["pyramid_aerial"]["h"])
    add(make_card(IMG["khufu_statuette"], 500), 2700, 1950, 2, 0.0, "make_card", 500, PHOTO["khufu_statuette"]["h"])
    add(make_card(IMG["herodotus_bust"], 600), 900, 2750, -2, 11.01, "make_card", 600, PHOTO["herodotus_bust"]["h"])
    add(make_card(IMG["giza_map"], 600), 2700, 2750, 2, 18.02, "make_card", 600, PHOTO["giza_map"]["h"])
    add(make_card(IMG["sphinx"], 600), 900, 3550, -2, 18.02, "make_card", 600, PHOTO["sphinx"]["h"])
    add(make_card(IMG["town_plan"], 600), 2700, 3550, 2, 18.02, "make_card", 600, PHOTO["town_plan"]["h"])
    add(make_card(IMG["meketre_model"], 600), 900, 4350, -2, 29.7, "make_card", 600, PHOTO["meketre_model"]["h"])
    add(make_card(IMG["cemetery_tombs"], 600), 2700, 4350, 2, 34.88, "make_card", 600, PHOTO["cemetery_tombs"]["h"])
    add(make_card(IMG["cross_section"], 600), 900, 5150, -2, 42.11, "make_card", 600, PHOTO["cross_section"]["h"])
    add(make_card(IMG["nile_boat"], 600), 2700, 5150, 2, 42.11, "make_card", 600, PHOTO["nile_boat"]["h"])
    add(make_card(IMG["pyramid_closing"], 600), 1800, 5950, 0, 42.11, "make_card", 600, PHOTO["pyramid_closing"]["h"])
    # One stamp: NOT SLAVES on the workers' town plan (L4, "town" 20.64).
    # It persists. Never on bodies — and there is no KILLED stamp: nobody
    # is killed in this story.
    return [(make_stamp("NOT SLAVES"), (2700, 3550), -12, 20.64, None)]

SHAKE_TIMES = (20.64,)  # stamp slam: NOT SLAVES (town plan); shake 0.35 s, RGB split 0.2 s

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
