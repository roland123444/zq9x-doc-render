"""Hatshepsut — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Troy vertical short engine (projects/shorts-troy/
board_engine.py), itself forked from Lincoln. ONE continuous camera over
one 3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from hatshepsut-s1 (BEAT-NOTES.md + STATE.md). Voice 52.7s,
film DUR 54.7s = 1,641 frames. 14 photos, each once; egypt_map is the
feathered background map, not a card. Two YEAR_CARDs (1479 BC at L3,
1458 BC at L7), two ERASED stamps (defaced_amon at L2, defaced_horus
at L7). NO KILLED stamp — she died a natural (unknown-cause) death.

HARD SAFETY FLAGS (BEAT-NOTES.md): NO portrait of Hatshepsut exists —
statues only, tagged as statues (kneeling/sphinx/seated all show male
pharaonic regalia, false beard). The erasure is ATTRIBUTED to Thutmose
III, never settled fact — the tag reads BLAMED — NOT PROVEN. Punt's
location is debated — the map never pins a modern country; the route
rope runs temple -> Punt relief, no country label. Script spells
"chiseled" (American) — do not respell.

ADAPTATION NOTES (machinery kept from the Troy engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg converts the map with .convert("L").
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above). Type at 22 chars/s,
    fade at t0+3.5. Font Courier Prime Bold 38. A tag box counts only when
    ENTIRELY off-frame (strict rule). dx shifts a tag horizontally so long
    tags stay fully in frame at cluster holds (punt_trees -120, pano +150).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A + a voyage rope temple -> punt_ships.
    Endpoints are computed on photo rect edges by _seg/_rail so the audit's
    near_photo (margin 5) always maps them. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen.
    Cluster holds: z~0.43-0.44, cx=1800. Full-board reveal: z=0.30.
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: ERASED stamps on the two defaced reliefs only, never bodies.
    Each stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).
10. SNAP DISCIPLINE (gate t): the camera NEVER glides away from a punch
    while its tag is alive (t0+4.0). Every punch-to-punch and
    punch-to-cluster move is a 0.05s snap (hold key at t-0.05, punch key
    at t). Glides happen only when no tag is alive or the move is a tiny
    drift. A snap reads as a cut; a slow glide mid-tag clips the tag.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any portrait/likeness of Hatshepsut (statues only),
any claim that Thutmose III's blame is proven, any pin of Punt to a
modern country, any KILLED stamp. Tags type at 22 chars/s. No child, no
blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    temple_exterior="temple_exterior.jpg", statue_kneeling="statue_kneeling.jpg",
    cartouche="cartouche.jpg", defaced_amon="defaced_amon.jpg",
    statue_sphinx="statue_sphinx.jpg", punt_ships="punt_ships.jpg",
    thutmose_statue="thutmose_statue.jpg", punt_trees="punt_trees.jpg",
    obelisk="obelisk.jpg", punt_colonnade="punt_colonnade.jpg",
    statue_seated="statue_seated.jpg", hathor="hathor.jpg",
    temple_pano="temple_pano.jpg", defaced_horus="defaced_horus.jpg",
    egypt_map="egypt_map.jpg").items()}
# Crops (briefed): surratt_house tight on the upper floors (modern van /
# shopfront / AC units at the bottom are OUT); hanging_1865 tight on the
# gallows + wall-top soldiers (empty sky / foreground OUT). PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {}  # Hatshepsut: no crops — every photo used full-frame as gathered

W, H, FPS = 1080, 1920, 30
DUR = 54.7  # 1,641 frames; voice 52.70 + 2.0 tail (film 54.7s)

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
CTA_TITLE = "HATSHEPSUT"   # red serif title
CTA_SUB1 = "THE WOMAN THEY TRIED TO DELETE"  # mono (spoken in L9 + on screen)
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
# Layout: hub row y~800 — troy_site (700w) at (1200,800), horse_replica
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# troad_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is troy_site, not the map). World
# heights h are measured from the real image aspect.
LAYOUT = [
    ("temple_exterior", 1200, 800, 700), ("statue_kneeling", 2400, 800, 600),
    ("cartouche", 900, 1900, 500), ("defaced_amon", 2700, 1900, 500),
    ("statue_sphinx", 900, 2700, 600), ("punt_ships", 2700, 2700, 500),
    ("thutmose_statue", 900, 3500, 500), ("punt_trees", 2700, 3500, 500),
    ("obelisk", 900, 4300, 500), ("punt_colonnade", 2700, 4300, 600),
    ("statue_seated", 900, 5150, 600), ("hathor", 2700, 5100, 500),
    ("temple_pano", 900, 5900, 600), ("defaced_horus", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: troad_map (1901 Dardanelles/Troad map, cropped to landscape
# 1920x1578, aspect 1.217) feathered behind the top area, like the longs'
# build_bg maps. MAP_W=1600 -> MAP_H = 1315. Board px, NOT R-multiplied:
# a map of world width 1600 occupies 1600 board px. Covers x 1000-2600,
# y 235-1550 (centre (1800, 892)) — behind the troy_site+horse_replica hub
# row, ending above Row A.
MAP_KEY = "egypt_map"
MAP_CX, MAP_CY = 1800, 891
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 265, 1600, 1253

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
# while the camera is still on the photo. Cluster holds z=0.43-0.44, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the troy_site+horse top row + hook z~0.55; glide down;
# punch-in z 0.85-0.98 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.44 for both columns to fit fully in frame at 1080 wide);
# pull-back to full board z=0.30 completes at 53.0 (CTA text appears at
# CTA_T 51.0 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: L5 "horse" (21.46) and L9 "horse" (49.61) are NOT
# re-punched — punched at the L1 naming (0.35); the horse is in the final
# full-board pull-back. L9 "city was real" (45.47) is NOT re-punched on
# troy_site — punched at its L1 naming (3.03); L9 holds the Rows D/E/F
# cluster instead.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: temple+statue hub row + hook
     (0.53, 2700, 2309, 0.88, 0),    # defaced_amon punch ("erase")
     (1.2, 2700, 2309, 0.89, 0),     # amon hold
     (2.2, 2700, 2300, 0.90, 0),     # amon drift
     (3.30, 2700, 2300, 0.90, 0),    # amon hold (snap next)
     (3.40, 900, 2309, 0.88, 0),     # cartouche punch ("name") — 0.1s snap
     (4.1, 900, 2309, 0.89, 0),      # cartouche hold
     (5.09, 900, 2309, 0.89, 0),     # cartouche hold (snap next)
     (5.19, 900, 3109, 0.88, 0),     # sphinx punch ("statues") — 0.1s snap
     (5.9, 900, 3109, 0.89, 0),      # sphinx hold
     (7.91, 900, 3109, 0.89, 0),     # sphinx hold (snap next; no cluster — tag 3 alive)
     (7.96, 2400, 1209, 0.88, 0),    # kneeling punch ("Hatshepsut") — 0.05s snap
     (8.6, 2400, 1209, 0.89, 0),     # kneeling hold
     (11.23, 2400, 1200, 0.90, 0),   # kneeling drift (YEAR_CARD 1479 BC 11.23-13.73)
     (13.0, 1800, 2100, 0.44, 0),    # glide down (L3 tail; tag 4 dead 11.96)
     (15.73, 1800, 2600, 0.44, 0),   # L4 cluster Rows A/B
     (17.97, 2400, 1209, 0.88, 0),   # kneeling punch ("crowned") — glide, no tag alive
     (18.6, 2400, 1209, 0.89, 0),    # kneeling hold
     (19.30, 2400, 1200, 0.90, 0),   # kneeling drift ("king in a false beard", oval)
     (20.83, 2400, 1200, 0.90, 0),   # kneeling hold (snap next)
     (20.88, 1800, 3700, 0.44, 0),   # L5 cluster Rows C/D - 0.05s snap
     (22.65, 1800, 3700, 0.44, 0),   # L5 cluster hold (snap next)
     (22.75, 900, 4709, 0.88, 0),    # obelisk punch ("building") — 0.1s snap
     (23.48, 900, 4709, 0.88, 0),    # obelisk hold (snap next)
     (23.53, 1200, 1224, 0.85, 0),   # temple punch ("temple") — 0.05s snap
     (24.2, 1200, 1224, 0.86, 0),    # temple hold
     (25.5, 1200, 1210, 0.87, 0),    # temple drift (cliffs / west bank)
     (27.05, 1200, 1210, 0.87, 0),   # temple hold (snap next)
     (27.15, 1800, 3100, 0.44, 0),   # L6 cluster Rows B/C — 0.1s snap
     (28.92, 2700, 3109, 0.88, 0),   # punt_ships punch ("ships") — glide, tag 7 dead 27.53
     (29.6, 2700, 3109, 0.89, 0),    # ships hold
     (30.5, 2700, 3100, 0.90, 0),    # ships drift (Red Sea / Punt)
     (32.79, 2700, 3100, 0.90, 0),   # ships hold (snap next)
     (32.84, 2700, 3909, 0.88, 0),   # punt_trees punch ("thirty-one") — 0.05s snap
     (33.5, 2700, 3909, 0.89, 0),    # trees hold
     (34.53, 2700, 3909, 0.89, 0),   # trees hold (snap next)
     (34.58, 1800, 4700, 0.43, 0),   # L7 cluster Rows D/E - 0.05s snap
     (35.15, 1800, 4700, 0.43, 0),   # L7 drift (YEAR_CARD 1458 BC 35.15-37.15)
     (37.23, 1800, 4700, 0.43, 0),   # L7 cluster hold (snap next)
     (37.28, 2700, 6309, 0.88, 0),   # defaced_horus punch ("erasing") — 0.05s snap
     (38.0, 2700, 6309, 0.89, 0),    # horus hold (ERASED stamp 37.28)
     (39.33, 2700, 6309, 0.89, 0),    # horus hold (snap next)
     (40.15, 2700, 6290, 0.90, 0),    # horus drift (was frozen 39.33-40.15; slow push)
     (40.20, 900, 4023, 0.88, 0),    # thutmose punch ("Thutmose") — 0.05s snap
     (40.9, 900, 4023, 0.89, 0),     # thutmose hold
     (42.0, 900, 4014, 0.90, 0),     # thutmose drift ("no one can prove it")
     (42.40, 900, 4014, 0.90, 0),    # thutmose hold (snap next)
     (42.45, 1800, 4700, 0.43, 0),   # L7-tail cluster (caption 53 rides y0=100) - 0.05s snap
     (43.02, 1800, 4700, 0.43, 0),   # cluster hold (snap next; 0.01s snap so no frame lands mid-snap)
     (43.03, 900, 5559, 0.88, 0),    # statue_seated punch ("statues") — 0.05s snap
     (43.8, 900, 5559, 0.89, 0),     # seated hold
     (44.52, 900, 5540, 0.90, 0),    # seated drift (was frozen 43.8-44.52; slow push)
     (44.57, 900, 6309, 0.88, 0),    # temple_pano punch ("temple") — 0.05s snap
     (45.2, 900, 6309, 0.89, 0),     # pano hold
     (46.0, 900, 6300, 0.90, 0),     # pano drift ("her name is back on the walls")
     (47.68, 900, 6300, 0.90, 0),    # pano hold (snap next)
     (47.73, 1800, 4700, 0.43, 0),   # L9 cluster Rows C-F - 0.05s snap
     (49.16, 1800, 4670, 0.435, 0),   # L9 cluster drift (was frozen 47.73-49.16; slow push)
     (49.21, 1200, 1250, 0.85, 0),   # temple punch ("temple") — 0.05s snap
     (49.9, 1200, 1250, 0.86, 0),    # temple hold
     (50.65, 1200, 1250, 0.86, 0),   # temple hold (snap next; CTA_T 50.7)
     (50.70, 1800, 3200, 0.30, 0),   # pull-back to full board — 0.05s snap
     (53.0, 1800, 3200, 0.30, 0),
     (54.7, 1800, 3200, 0.30, 0),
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
# Tags: every t0 is an exact word start in voice/words.json. Tag 4 ("HOMER")
# uses slot "above" so it cannot collide with tag 3 ("A TEN-YEAR SIEGE",
# below1, still alive until 11.97); tag 7 ("SEVEN CENTURIES") likewise
# "above" vs tag 6 below1. The Priam's Treasure tag carries the BEAT-NOTES
# correction (Troy II, 1,000 years too early for Homer's Troy).
TAGS = [
        ("defaced_amon", "ERASED FROM HISTORY", 0.53, "below1", 0),
        ("cartouche", "HER NAME \u2014 CHISELLED OFF", 3.40, "below1", 0),
        ("statue_sphinx", "HER STATUES SMASHED", 5.19, "below1", 0),
        ("statue_kneeling", "HATSHEPSUT \u2014 STATUE AS KING", 7.96, "below1", 0),
        ("statue_kneeling", "A KING IN A FALSE BEARD", 19.30, "below1", 0),
        ("obelisk", "BUILDING HER TEMPLE", 22.75, "below1", 0),
        ("temple_exterior", "DEIR EL-BAHARI", 23.53, "below1", 0),
        ("punt_ships", "FIVE SHIPS TO PUNT", 28.92, "below1", 0),
        ("punt_trees", "THIRTY-ONE MYRRH TREES", 32.84, "below1", -120),
        ("defaced_horus", "THE ERASING BEGAN", 37.28, "below1", 0),
        ("thutmose_statue", "BLAMED \u2014 NOT PROVEN", 40.20, "above", 100),
        ("statue_seated", "SMASHED, NOT ERASED", 43.13, "below1", 0),
        ("temple_pano", "HER TEMPLE STILL STANDS", 44.57, "below1", 150),
        ("temple_exterior", "THE TEMPLE OUTLIVED THEM", 49.24, "below1", -50),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the troy_site hub to every photo — the
# rail is the spoke distributor (site -> rail spoke, rail -> Row A, chains
# down each column, one cross-link at Row A, site -> horse opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
# Rope endpoints are computed on photo rect edges (_seg) or on the rail
# (_rail) so the audit's near_photo (margin 5) always maps them. The rail
# sits at RAIL_Y under the map; hub = temple_exterior.
RAIL_Y = 1320
def _rect(key):
    p = PHOTO[key]
    return (p["c"][0]-p["w"]/2-14, p["c"][1]-p["h"]/2-14,
            p["c"][0]+p["w"]/2+14, p["c"][1]+p["h"]/2+14)
def _seg(k1, k2):
    """Endpoints on the facing rect edges along the centre-to-centre line."""
    c1, c2 = PHOTO[k1]["c"], PHOTO[k2]["c"]
    def edge(c_from, c_to, key):
        x0, y0, x1, y1 = _rect(key)
        dx, dy = c_to[0]-c_from[0], c_to[1]-c_from[1]
        cands = []
        if dx > 0: cands.append(((x1-c_from[0])/dx, (x1, c_from[1]+dy*(x1-c_from[0])/dx)))
        if dx < 0: cands.append(((x0-c_from[0])/dx, (x0, c_from[1]+dy*(x0-c_from[0])/dx)))
        if dy > 0: cands.append(((y1-c_from[1])/dy, (c_from[0]+dx*(y1-c_from[1])/dy, y1)))
        if dy < 0: cands.append(((y0-c_from[1])/dy, (c_from[0]+dx*(y0-c_from[1])/dy, y0)))
        cands = [(t, p) for t, p in cands if t > 0]
        cands.sort(key=lambda tp: tp[0])
        return cands[0][1]
    return (edge(c1, c2, k1), edge(c2, c1, k2))
def _rail(key):
    """Spoke from a photo's rail-facing edge straight to the rail."""
    cx, cy = PHOTO[key]["c"]
    x0, y0, x1, y1 = _rect(key)
    return ((cx, y1 if cy < RAIL_Y else y0), (cx, RAIL_Y))
def _L(a, b, t0, du=1.2):
    A, B = _seg(a, b)
    return (A, B, t0, du)
def _R(key, t0, du=1.2):
    A, B = _rail(key)
    return (A, B, t0, du)
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    _L("temple_exterior", "statue_kneeling", 0.0),   # hub row: temple + statue
    _R("temple_exterior", 0.0),                 # temple -> rail
    _R("cartouche", 3.31),                      # rail -> cartouche
    _R("defaced_amon", 0.0),                    # rail -> defaced_amon
    _L("cartouche", "statue_sphinx", 5.19),      # left chain
    _L("statue_sphinx", "thutmose_statue", 40.20),
    _L("thutmose_statue", "obelisk", 40.20),
    _L("obelisk", "statue_seated", 43.13),
    _L("statue_seated", "temple_pano", 44.57),
    _L("defaced_amon", "punt_ships", 28.92),    # right chain
    _L("punt_ships", "punt_trees", 32.84),
    _L("punt_trees", "punt_colonnade", 32.84),
    _L("punt_colonnade", "hathor", 27.15),
    _L("hathor", "defaced_horus", 37.28),
    _L("cartouche", "defaced_amon", 3.40),      # cross-link Row A
    _L("temple_exterior", "punt_ships", 28.92), # voyage route rope (Punt)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: horse_replica (hook), troy_site, troy_walls, hittite_treaty.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((2700, 1900), 240, 200, 0.53, 0.5),    # defaced_amon (the chiselled figure)
    ((900, 1900), 220, 180, 3.40, 0.5),     # cartouche (the chiselled name)
    ((2400, 600), 180, 160, 19.30, 0.5),    # statue_kneeling (false beard)
    ((1200, 800), 300, 200, 23.53, 0.5),    # temple_exterior (the temple)
    ((900, 4300), 200, 220, 22.75, 0.5),    # obelisk (building) - covers the (l) gap 23.0-23.5
    ((2700, 2700), 220, 180, 27.15, 0.5),   # punt_ships (the voyage) - t0 at L6 start, covers the (l) gap at 28.5
    ((2700, 3500), 220, 180, 32.84, 0.5),   # punt_trees (myrrh trees)
    ((2700, 5900), 240, 200, 37.28, 0.5),   # defaced_horus (the erasing)
    ((900, 3500), 200, 220, 40.20, 0.5),    # thutmose_statue (the blamed stepson)
    ((900, 5900), 280, 180, 44.57, 0.5),    # temple_pano (still stands)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1870" at L6 (spoken "eighteen" 27.55), "1180 BC" at L8
# (spoken "eleven" 41.74). ~2.5s each. "Eighth century" (L3) is a CENTURY,
# not a year — no year card; the era lives in the HOMER tag instead.
YEAR_CARDS = [(11.23, 13.73, "1479 BC"), (35.15, 37.15, "1458 BC")]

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
    # either photo column).
    add(make_paper([('SEVEN YEARS', 36)], 400, 200), 1800, 2350, 0, 15.73, "make_paper", 400, 200)
    add(make_paper([('TWENTY-TWO YEARS', 36), ('OF PEACE', 36)], 900, 260), 1800, 2650, 0, 20.88, "make_paper", 900, 260)
    add(make_paper([('FIVE SHIPS', 36), ('TO PUNT', 36)], 900, 260), 1800, 4700, 0, 27.15, "make_paper", 900, 260)
    add(make_paper([('HER NAME', 36), ('IS BACK', 36)], 500, 300), 1800, 5900, 0, 45.99, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. Card t0 moved to the PREVIOUS word where a
    # punch lands <0.45s after the line start: cartouche 2.38 ("succeeded"),
    # statue_kneeling 7.24 ("her"), statue_seated 42.45 ("it").
    add(make_card(IMG["temple_exterior"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["temple_exterior"]["h"])
    add(make_card(IMG["statue_kneeling"], 600), 2400, 800, 2, 7.24, "make_card", 600, PHOTO["statue_kneeling"]["h"])
    add(make_card(IMG["defaced_amon"], 500), 2700, 1900, -2, 0.0, "make_card", 500, PHOTO["defaced_amon"]["h"])
    add(make_card(IMG["cartouche"], 500), 900, 1900, 2, 2.38, "make_card", 500, PHOTO["cartouche"]["h"])
    add(make_card(IMG["statue_sphinx"], 600), 900, 2700, -2, 3.31, "make_card", 600, PHOTO["statue_sphinx"]["h"])
    add(make_card(IMG["punt_ships"], 500), 2700, 2700, 2, 27.15, "make_card", 500, PHOTO["punt_ships"]["h"])
    add(make_card(IMG["punt_trees"], 500), 2700, 3500, -2, 27.15, "make_card", 500, PHOTO["punt_trees"]["h"])
    add(make_card(IMG["punt_colonnade"], 600), 2700, 4300, 2, 27.15, "make_card", 600, PHOTO["punt_colonnade"]["h"])
    add(make_card(IMG["thutmose_statue"], 500), 900, 3500, 2, 34.58, "make_card", 500, PHOTO["thutmose_statue"]["h"])
    add(make_card(IMG["obelisk"], 500), 900, 4300, -2, 20.88, "make_card", 500, PHOTO["obelisk"]["h"])
    add(make_card(IMG["statue_seated"], 600), 900, 5150, -2, 42.45, "make_card", 600, PHOTO["statue_seated"]["h"])
    add(make_card(IMG["hathor"], 500), 2700, 5100, 2, 20.88, "make_card", 500, PHOTO["hathor"]["h"])
    add(make_card(IMG["temple_pano"], 600), 900, 5900, 2, 43.03, "make_card", 600, PHOTO["temple_pano"]["h"])
    add(make_card(IMG["defaced_horus"], 500), 2700, 5900, -2, 34.58, "make_card", 500, PHOTO["defaced_horus"]["h"])
    # Two ERASED stamps, both on defaced reliefs, never bodies. Both persist.
    return [(make_stamp("ERASED"), (2700, 1900), -12, 3.84, None),
            (make_stamp("ERASED"), (2700, 5900), -12, 37.28, None)]

SHAKE_TIMES = (3.84, 37.28)  # stamp slams: ERASED (L2) + ERASED (L7); shake 0.35 s, RGB split 0.2 s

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
