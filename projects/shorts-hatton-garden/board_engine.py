"""Hatton Garden — SHORT (vertical 9:16, #34). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Qin Shi Huang vertical short engine
(projects/shorts-qin-shi-huang/board_engine.py), itself forked from Frank
Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, verdict stamps, YEAR_CARDs, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/hatton-garden-s1/
(BEAT-NOTES.md + STATE.md). Voice 56.90s, film DUR 58.9s = 1,767 frames.
12 photos, each one card; map is a photo CARD (hatton_map, hub) — no
background map. Three YEAR_CARDs (2015, 2016, 2018). Three stamps:
£14 MILLION on the vault wall (L1), 73 BOXES on the safe-deposit boxes
(L6), NEVER FOUND on the diamonds (L9). No KILLED stamps — nobody is
killed in this story.

HARD FLAGS (BEAT-NOTES.md): NO free portrait of any gang member exists —
NAME CARDS ONLY for the men (Brian Reader paper + tags), never press
photos, never King of Thieves / ITV stills, never any film/TV still or
poster. £14m is the COURT'S estimate, not the £200m press speculation
(never use £200m); "largest burglary" is a description, not a settled
fact (never stamped as fact); box count 996 vs 999 is disputed — the
script says "nearly a thousand". No long exists for this topic: every
image sourced from Wikimedia Commons (licence + source link verified in
assets/CREDITS.json) except two generated place/object illustrations
(vault wall with three holes, steel cabinet — never a fake photo of a
real person). The 1890 Bacon map is cropped to Hatton Garden / Holborn /
Farringdon Road.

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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map hub
    + vertical chains down each column (each photo linked to the one above
    it) + cross-links at Rows A and C + diagonal links to the closing
    diamonds photo. Every rope draws progressively on its photo's
    narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.55, cx=900 (left
    column — keeps middle-column papers clear of the year-card band).
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: £14 MILLION / 73 BOXES / NEVER FOUND, never bodies. Each
    stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).
10. Camera returns to the cabinet (L6 "pushed aside") and the boxes (L6
    "emptied seventy-three boxes") — same single cards, held beats in the
    Qin tomb-mound precedent (one card, held across beats), NOT new cards
    and NOT new pictures.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person (especially any
portrait of Brian Reader, Kenny Collins, Terry Perkins, Daniel Jones or
Michael "Basil" Seed), any £200m figure, any "largest burglary" claim
stated as fact, any film/TV still or poster, any press photo of the gang.
Tags type at 22 chars/s. No child, no blood close-up, no bodies, no gore,
no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    hatton_map="hatton_map.jpg", building="building.jpg",
    vault_wall="vault_wall.jpg", boxes="boxes.jpg",
    drill="drill.jpg", shaft="shaft.jpg",
    cabinet="cabinet.jpg", premises="premises.jpg",
    cctv="cctv.jpg", gold="gold.jpg",
    court="court.jpg", diamonds="diamonds.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: building is a PORTRAIT (1314x1592) — used at 450w so
# its 545 world height fits the Row A slot; drill is a PORTRAIT (2304x3072)
# — used at 450w; diamonds is a PORTRAIT (815x1250) — used at 450w for the
# closing photo. hatton_map is the 1890 Bacon map cropped to Hatton Garden /
# Holborn / Farringdon Road (1440x1149).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.9  # 1,767 frames; voice 56.90 + 2.0 tail (film 58.9s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.9-58.9)
CTA_TITLE = "HATTON GARDEN"   # red serif title
CTA_SUB1 = "THE OLD MEN WHO ROBBED LONDON'S"  # mono (<=1000px at 40px mono)
CTA_SUB2 = "DIAMOND DISTRICT AT EASTER"  # mono (the long's title, TITLES.md #34)
CTA_SUB3 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO background map
# (MAP_KEY None — bare board, Theranos precedent). The Hatton Garden map is a
# photo CARD (hatton_map, hub, 1400w at (1800,800)).
# Layout: map hub y~800 (1400w); two columns x=900 / x=2700, rows A-E
# y 1950-5150; closing diamonds photo at (1800,5950). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("hatton_map", 1800, 800, 1400),
    ("building", 900, 1950, 450), ("vault_wall", 2700, 1950, 600),
    ("boxes", 900, 2750, 600), ("drill", 2700, 2750, 450),
    ("shaft", 900, 3550, 600), ("cabinet", 2700, 3550, 600),
    ("premises", 900, 4350, 600), ("cctv", 2700, 4350, 600),
    ("gold", 900, 5150, 600), ("court", 2700, 5150, 600),
    ("diamonds", 1800, 5950, 450),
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
# Camera: start near the building + hook z~0.70; glide down the board;
# punch-in z 0.85-1.00 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.55;
# pull-back to full board z=0.30 completes at 57.8 (CTA text appears at
# CTA_T 54.9 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Cross-column moves use 0.05s snaps (0.05s) so no 0.1s audit sample lands
# mid-whip: vault_wall 2.39->2.44,
# drill 19.93->19.98, cabinet 23.11->23.16, cabinet 32.47->32.52, cctv
# 44.99->45.04, court 49.07->49.12. Deliberate skips: the boxes are NOT
# re-punched at "vault" in L6 — the cabinet re-punch at 32.52 and the boxes
# re-punch at 35.2 cover the L6 beats; the gold is NOT re-punched at
# "Brink's-Mat" (43.61) — the gold hold from 38.76 covers the L7 recap.
K = [
     (0.0, 1200, 2100, 0.70, 0),     # opening: building area in view
     (0.49, 900, 2310, 1.00, 0),    # building punch ("Over") — hook photo
     (1.2, 900, 2310, 1.01, 0),     # building hold
     (2.0, 900, 2300, 1.02, 0),     # building drift ("pensioners" 1.85)
     (2.39, 900, 2310, 1.00, 0),    # building hold (snap setup)
     (2.44, 2700, 2373, 0.85, 0),   # vault_wall punch ("drilled", snap)
     (3.0, 2700, 2373, 0.86, 0),    # vault_wall hold
     (3.6, 2700, 2360, 0.87, 0),    # vault_wall drift
     (4.63, 2700, 2373, 0.85, 0),   # vault_wall hold ("fourteen" 4.63, £14m stamp)
     (5.5, 2700, 2373, 0.86, 0),    # vault_wall hold
     (6.0, 2200, 1900, 0.65, 0),    # glide toward map
     (6.83, 1560, 1454, 0.55, 0),   # map glide (L2 line start)
     (7.33, 1560, 1454, 0.55, 0),   # map hold ("Hatton" 7.33)
     (8.0, 1560, 1440, 0.55, 0),    # map drift
     (9.0, 1560, 1454, 0.55, 0),    # map hold
     (9.7, 1560, 1440, 0.55, 0),    # map drift (camera stays put for captions)
     (10.48, 1560, 1454, 0.55, 0),  # map hold (snap setup)
     (10.53, 900, 3173, 0.85, 0),   # boxes punch ("vault" 10.53)
     (11.1, 900, 3173, 0.86, 0),    # boxes hold
     (12.0, 900, 3160, 0.87, 0),    # boxes drift
     (13.0, 900, 3173, 0.85, 0),    # boxes hold ("boxes" 12.9)
     (13.87, 900, 2600, 0.55, 0),   # L3 cluster (left col; papers clear of year-card band)
     (14.5, 900, 2600, 0.56, 0),    # cluster hold
     (15.5, 900, 2590, 0.55, 0),    # cluster hold (2015 year card at 15.88)
     (16.5, 900, 2600, 0.56, 0),    # cluster drift
     (17.5, 900, 2590, 0.55, 0),    # cluster hold
     (18.85, 900, 3973, 0.85, 0),   # shaft punch ("lift" 18.85)
     (19.4, 900, 3973, 0.86, 0),    # shaft hold ("shaft" 19.12)
     (19.93, 900, 3973, 0.86, 0),   # shaft hold (snap setup)
     (19.98, 2700, 3110, 1.00, 0),  # drill punch ("drill", snap)
     (20.5, 2700, 3110, 1.01, 0),   # drill hold ("bored" 20.78)
     (21.5, 2700, 3100, 1.02, 0),   # drill drift ("three" 21.06, "holes" 21.31)
     (22.5, 2700, 3110, 1.00, 0),   # drill hold ("wall" 22.18)
     (23.11, 2700, 3110, 1.00, 0),  # drill hold (snap setup)
     (23.16, 2700, 3973, 0.85, 0),  # cabinet punch ("cabinet", snap)
     (23.8, 2700, 3973, 0.86, 0),   # cabinet hold ("blocked" 23.6)
     (24.5, 2700, 3960, 0.87, 0),   # cabinet drift
     (25.3, 2700, 3973, 0.85, 0),   # cabinet hold ("empty-handed" 24.97)
     (25.68, 1800, 4300, 0.60, 0),  # glide toward premises
     (26.24, 900, 4773, 0.85, 0),   # premises punch ("alarm" 26.24)
     (26.8, 900, 4773, 0.86, 0),    # premises hold ("midnight" 27.26)
     (27.8, 900, 4760, 0.87, 0),    # premises drift
     (28.8, 900, 4773, 0.85, 0),    # premises hold ("police" 28.02)
     (29.8, 900, 4760, 0.86, 0),    # premises drift ("nobody came" 29.58)
     (30.5, 900, 4773, 0.85, 0),    # premises hold ("Saturday" 30.31)
     (31.8, 900, 4773, 0.86, 0),    # premises hold ("came back" 31.52)
     (32.47, 900, 4773, 0.86, 0),   # premises hold (snap setup)
     (32.52, 2700, 3973, 0.85, 0),  # cabinet re-punch ("pushed", snap)
     (33.2, 2700, 3973, 0.86, 0),   # cabinet hold ("aside" 33.3)
     (34.0, 2700, 3960, 0.87, 0),   # cabinet drift ("crawled" 33.87)
     (35.15, 2700, 3973, 0.85, 0),  # cabinet hold (snap setup)
     (35.2, 900, 3173, 0.85, 0),    # boxes re-punch ("emptied" 35.2)
     (35.9, 900, 3173, 0.86, 0),    # boxes hold ("seventy-three" 35.5, 73 BOXES stamp)
     (36.8, 900, 3160, 0.87, 0),    # boxes drift ("gold" 36.6)
     (37.8, 900, 3173, 0.85, 0),    # boxes hold ("cash" 37.9)
     (38.71, 900, 3173, 0.85, 0),   # boxes hold (snap setup — snap completes before event 51 starts)
     (38.76, 900, 5573, 0.85, 0),   # gold snap (L7 line start; holds stable through event 51)
     (39.4, 900, 5573, 0.85, 0),    # gold punch ("Brian" 39.4)
     (40.0, 900, 5573, 0.86, 0),    # gold hold ("Reader" 39.8, "seventy-six" 40.39)
     (41.0, 900, 5560, 0.87, 0),    # gold drift
     (42.0, 900, 5573, 0.85, 0),    # gold hold ("launder" 42.49)
     (43.0, 900, 5560, 0.86, 0),    # gold drift
     (43.61, 900, 5573, 0.85, 0),   # gold hold ("Brink's-Mat" 43.61)
     (44.3, 900, 5573, 0.86, 0),    # gold hold ("robbery" 44.2)
     (44.99, 900, 5573, 0.86, 0),   # gold hold (snap setup)
     (45.04, 2700, 4773, 0.85, 0),  # cctv punch ("Cameras", snap)
     (45.7, 2700, 4773, 0.86, 0),   # cctv hold ("bugged" 45.61)
     (46.5, 2700, 4760, 0.87, 0),   # cctv drift ("gave them away" 46.23)
     (47.5, 2700, 4773, 0.85, 0),   # cctv hold (2016 year card at 47.91)
     (48.5, 2700, 4760, 0.86, 0),   # cctv drift ("six" 48.52, "men" 48.81)
     (49.07, 2700, 4773, 0.85, 0),  # cctv hold (snap setup)
     (49.12, 2700, 5573, 0.85, 0),  # court punch ("jailed", snap)
     (49.58, 2700, 5573, 0.86, 0),  # court hold (L8 end)
     (49.98, 1800, 5900, 0.55, 0),  # glide toward closing
     (50.68, 1800, 6310, 1.00, 0),  # diamonds punch ("Basil" 50.68)
     (51.3, 1800, 6310, 1.01, 0),   # diamonds hold
     (52.0, 1800, 6300, 1.02, 0),   # diamonds drift (2018 year card at 52.53)
     (53.0, 1800, 6310, 1.00, 0),   # diamonds hold ("loot" 53.68)
     (54.07, 1800, 6310, 1.00, 0),  # diamonds hold (NEVER FOUND stamp at 54.07)
     (54.9, 1800, 6310, 1.00, 0),   # hold through CTA_T
     (57.8, 1800, 3200, 0.30, 0),   # pull-back to full board
     (58.9, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 4
# ("FIRST EMPEROR - 221 BC") uses slot "below2" so it cannot collide with
# tag 3 ("BORN 259 BC - KING OF QIN", below1, still alive until 9.26) on
# the same photo; tag 8 ("THE SHIPS NEVER CAME BACK") uses below2 for the
# same reason vs tag 7 ("THE ELIXIR OF LIFE", alive until 25.75); tag 11
# ("HID THE DEATH") uses below2 vs tag 10 ("DIED 210 BC - AGED 49", alive
# until 34.48). Tag 12 ("700,000 MEN - SIMA QIAN") is back on below1 — it
# starts after tag 10 fades and never meets tag 11's below2 box.
TAGS = [
        ("building", "PENSIONER GANG", 0.0, "below1", 0),
        ("vault_wall", "DRILLED THROUGH 50 CM", 2.44, "below1", 0),
        ("vault_wall", "\u00a314 MILLION", 4.63, "below2", 0),
        ("hatton_map", "HATTON GARDEN \u00b7 LONDON", 7.33, "below1", 0),
        ("boxes", "NEARLY 1,000 BOXES", 10.53, "below1", 0),
        ("shaft", "THE LIFT SHAFT", 18.85, "below1", 0),
        ("drill", "A DIAMOND DRILL", 19.98, "below1", 0),
        ("drill", "THREE HOLES \u00b7 50 CM WALL", 21.06, "below2", 0),
        ("cabinet", "THE STEEL CABINET", 23.16, "below1", 0),
        ("cabinet", "BLOCKED THE WAY", 23.6, "below2", 0),
        ("premises", "ALARM 00:21 \u2014 NO RESPONSE", 26.24, "below1", 0),
        ("premises", "SATURDAY NIGHT \u2014 THEY RETURN", 30.31, "below2", 0),
        ("cabinet", "PUSHED ASIDE", 32.6, "below1", 0),
        ("boxes", "73 BOXES EMPTIED", 35.2, "below1", 0),
        ("gold", "BRIAN READER \u2014 76", 39.4, "below1", 0),
        ("gold", "BRINK'S-MAT", 43.61, "below2", 0),
        ("cctv", "CAMERAS + BUGGED CARS", 45.04, "below1", 0),
        ("court", "SIX MEN JAILED \u2014 2016", 49.12, "below1", 0),
        ("diamonds", "BASIL \u2014 CAUGHT 2018", 50.68, "below1", 0),
        ("diamonds", "MOST OF THE LOOT NEVER FOUND", 53.68, "below2", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the map hub (y=1450, x 300-3300);
# hub-and-spoke straight ropes from the hatton_map hub to every photo — the
# rail is the spoke distributor (map -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, diagonal links to
# the closing diamonds photo). Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1800, 1373), (1800, 1450), 0.0, 1.2),     # hatton_map -> rail
    ((900, 1663), (900, 1450), 0.0, 1.2),       # building -> rail
    ((2700, 1736), (2700, 1450), 0.0, 1.2),     # vault_wall -> rail
    ((900, 2237), (900, 2536), 6.83, 1.2),      # building -> boxes
    ((2700, 2164), (2700, 2436), 19.93, 1.2),   # vault_wall -> drill
    ((900, 2964), (900, 3311), 13.87, 1.2),     # boxes -> shaft
    ((2700, 3064), (2700, 3336), 19.93, 1.2),   # drill -> cabinet
    ((900, 3789), (900, 4052), 26.15, 1.2),     # shaft -> premises
    ((2700, 3764), (2700, 4186), 45.04, 1.2),   # cabinet -> cctv
    ((900, 4648), (900, 4954), 38.69, 1.2),     # premises -> gold
    ((2700, 4514), (2700, 4935), 45.04, 1.2),   # cctv -> court
    ((1125, 5150), (1561, 5950), 49.98, 1.2),   # gold -> diamonds
    ((2425, 5150), (2039, 5950), 49.98, 1.2),   # court -> diamonds
    ((1139, 1950), (2386, 1950), 0.0, 1.2),     # cross-link Row A
    ((1214, 3550), (2386, 3550), 19.93, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: building (hook), vault_wall, hatton_map, shaft, drill, cabinet,
# premises, boxes,
# gold, cctv, diamonds. Each draws on its narration beat
# (t0 = the naming word start).
ELLS = [
    ((900, 1950), 220, 260, 0.49, 0.5),    # building (the place — hook)
    ((2700, 1950), 260, 170, 2.44, 0.5),   # vault_wall (the drilled holes)
    ((1800, 800), 400, 350, 6.83, 0.5),    # hatton_map (the district)
    ((900, 2750), 260, 170, 10.53, 0.5),   # boxes (the vault)
    ((900, 3550), 260, 170, 18.85, 0.5),   # shaft (the way in)
    ((2700, 2750), 220, 260, 19.98, 0.5),  # drill (the tool)
    ((2700, 3550), 260, 170, 23.16, 0.5),  # cabinet (the block)
    ((900, 4350), 260, 200, 26.24, 0.5),   # premises (the alarm)
    ((900, 2750), 260, 170, 35.2, 0.5),    # boxes (73 emptied)
    ((900, 5150), 260, 160, 39.4, 0.5),    # gold (the ringleader's gold)
    ((2700, 4350), 260, 140, 45.04, 0.5),  # cctv (the cameras)
    ((1800, 5950), 220, 300, 50.68, 0.5),  # diamonds (the loot)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "259 BC" at L2 (spoken "fifty-nine" 5.47), "221 BC" at L2
# (spoken "twenty-one" 8.48), "210 BC" at L6 (spoken "ten" 29.47),
# "1974" at L8 (spoken "seventy-four" 43.33). All cards are 1.4s each —
# the engine shows only the first matching card.
YEAR_CARDS = [(15.88, 17.28, "2015"), (47.91, 49.31, "2016"), (52.53, 53.93, "2018")]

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
        text_center(d, 1020, CTA_SUB3, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column). P5 sits at y=5450 (not 5500) so it never meets
    # the closing diamonds photo (top 5605).
    add(make_paper([('\u00a314 MILLION', 36), ("COURT'S ESTIMATE", 36)], 600, 260), 1800, 1750, 0, 0.0, "make_paper", 600, 260)
    add(make_paper([('NEARLY 1,000 BOXES', 36), ('88-90 HATTON GARDEN', 36)], 700, 260), 1800, 2450, 0, 6.83, "make_paper", 700, 260)
    add(make_paper([('ALARM 00:21', 36), ('NO RESPONSE', 36)], 700, 260), 1800, 3000, 0, 26.15, "make_paper", 700, 260)
    add(make_paper([('73 BOXES EMPTIED', 36), ('GOLD - DIAMONDS - CASH', 36)], 700, 260), 1800, 3500, 0, 32.52, "make_paper", 700, 260)
    add(make_paper([('BRIAN READER - 76', 36), ('RINGLEADER', 36)], 600, 260), 1800, 5450, 0, 38.69, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. Cards fade in over 0.45s after t0, so a card
    # whose punch lands <0.45s after its line start appears at the PREVIOUS
    # word start instead: drill+cabinet at "shaft" 19.12 (punch 19.98),
    # premises at "empty-handed" 24.97 (punch 26.24), cctv at "robbery" 44.2
    # (punch 45.04). Each fades in off-frame and is fully opaque at its punch
    # (before this fix the drill/cctv punches landed on a near-black frame).
    add(make_card(IMG["hatton_map"], 1400), 1800, 800, 0, 0.0, "make_card", 1400, PHOTO["hatton_map"]["h"])
    add(make_card(IMG["building"], 450), 900, 1950, -2, 0.0, "make_card", 450, PHOTO["building"]["h"])
    add(make_card(IMG["vault_wall"], 600), 2700, 1950, 2, 0.0, "make_card", 600, PHOTO["vault_wall"]["h"])
    add(make_card(IMG["boxes"], 600), 900, 2750, -2, 6.83, "make_card", 600, PHOTO["boxes"]["h"])
    add(make_card(IMG["shaft"], 600), 900, 3550, -2, 13.87, "make_card", 600, PHOTO["shaft"]["h"])
    add(make_card(IMG["drill"], 450), 2700, 2750, 2, 19.12, "make_card", 450, PHOTO["drill"]["h"])
    add(make_card(IMG["cabinet"], 600), 2700, 3550, 2, 19.12, "make_card", 600, PHOTO["cabinet"]["h"])
    add(make_card(IMG["premises"], 600), 900, 4350, -2, 24.97, "make_card", 600, PHOTO["premises"]["h"])
    add(make_card(IMG["gold"], 600), 900, 5150, -2, 38.69, "make_card", 600, PHOTO["gold"]["h"])
    add(make_card(IMG["cctv"], 600), 2700, 4350, 2, 44.2, "make_card", 600, PHOTO["cctv"]["h"])
    add(make_card(IMG["court"], 600), 2700, 5150, 2, 45.04, "make_card", 600, PHOTO["court"]["h"])
    add(make_card(IMG["diamonds"], 450), 1800, 5950, 0, 49.98, "make_card", 450, PHOTO["diamonds"]["h"])
    # Three stamps: £14 MILLION on the vault wall (L1, "fourteen" 4.63),
    # 73 BOXES on the safe-deposit boxes (L6, "seventy-three" 35.5) and
    # NEVER FOUND on the diamonds (L9, "never" 54.07). All persist. Never
    # on bodies — and there is no KILLED stamp: nobody is killed in this
    # story. No £200m anywhere; no "largest burglary" claim.
    return [(make_stamp("\u00a314 MILLION"), (2700, 1950), -12, 4.63, None),
            (make_stamp("73 BOXES"), (900, 2750), -12, 35.5, None),
            (make_stamp("NEVER FOUND"), (1800, 5950), -12, 54.07, None)]

SHAKE_TIMES = (4.63, 35.5, 54.07)  # stamp slams: £14 MILLION (vault wall) + 73 BOXES (boxes) + NEVER FOUND (diamonds); shake 0.35 s, RGB split 0.2 s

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
