"""Ramesses II — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Hatshepsut vertical short engine (projects/shorts-hatshepsut/
board_engine.py), itself forked from Troy/Lincoln. ONE continuous camera over
one 3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, YEAR_CARDs, CTA end card. NO warning/disclaimer/
chapter/thesis code, NO stamps (no KILLED, no ERASED — nothing to stamp).
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ramesses-s1 (BEAT-NOTES.md + STATE.md). Voice 55.85s,
film DUR 57.9s = 1,737 frames. 14 photos, each once; egypt_map is the
feathered background map, not a card. Five YEAR_CARDs (1279 BC at L2,
1274 BC at L3, 1258 BC at L5, 1213 BC at L7, 1968 at L8). NO stamps.

HARD SAFETY FLAGS (BEAT-NOTES.md): NEVER generate a portrait/face of
Ramesses II — statues, reliefs and the mummy are real images only; hub image
is the Abu Simbel facade. Kadesh: present BOTH sides as reported (Egyptian
carvings claim victory; Hittite records claim a Hittite win; historians call
it a stalemate) — never settle it. NMEC Royal Mummies Hall: no interior
photo used — the NMEC image is a general gallery interior, the mummy beat
is carried by it, never a claimed mummy-case photo. No film/TV stills, no
YouTube rips. Every image licence-verified on Commons (see
assets/ASSETS-MANIFEST.json). No KILLED stamps anywhere.

ADAPTATION NOTES (machinery kept from the Hatshepsut engine):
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
    tags stay fully in frame at cluster holds (hittite -180, un -120,
    nmec -120, lake -120). Tags 10/11 (ramesseum/colossus) use slot
    "above" so they vanish cleanly at the next snap instead of floating
    at the top of the frame while their photo slides off.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A + a hub->Row A route rope. Endpoints are
    computed on photo rect edges by _seg/_rail so the audit's near_photo
    (margin 5) always maps them. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen.
    Cluster holds: z~0.43-0.44, cx=1800. Full-board reveal: z=0.30.
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. No stamps in this build: SHAKE_TIMES = () and build() returns [].
10. SNAP DISCIPLINE (gate t): the camera NEVER glides away from a punch
    while its tag is alive (t0+4.0). Every punch-to-punch and
    punch-to-cluster move is a 0.05s snap (hold key at t-0.05, punch key
    at t). Glides happen only when no tag is alive or the move is a tiny
    drift. A snap reads as a cut; a slow glide mid-tag clips the tag.
11. CROPS: treaty_tablet cropped to the tablet (museum stand OUT);
    youthful cropped to drop the visitor at the left edge; chariot
    cropped to the chariot (photographer watermark OUT); hittite_relief
    cropped tight on the carved panels. Pass crop=CROPS[key] at the
    make_card call site in build().

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any portrait/likeness of Ramesses II (statues and
reliefs only), any claim that Kadesh was a settled victory for either
side, any pin of a modern country to an ancient place, any KILLED stamp,
any generated face. Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    abu_simbel="abu_simbel.jpg", youthful="youthful.jpg",
    kadesh_relief="kadesh_relief.jpg", chariot="chariot.jpg",
    breasted="breasted.jpg", hittite_relief="hittite_relief.jpg",
    treaty_tablet="treaty_tablet.jpg", un_building="un_building.jpg",
    ramesseum="ramesseum.jpg", nefertari="nefertari.jpg",
    colossus="colossus.jpg", younger_memnon="younger_memnon.jpg",
    nmec="nmec.jpg", lake_nasser="lake_nasser.jpg",
    egypt_map="egypt_map.jpg").items()}
# Crops (briefed): surratt_house tight on the upper floors (modern van /
# shopfront / AC units at the bottom are OUT); hanging_1865 tight on the
# gallows + wall-top soldiers (empty sky / foreground OUT). PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {
    # thumb pixel coords (1920px-wide downloads): treaty tablet only
    # (museum stand OUT); youthful minus the visitor at the left edge;
    # chariot only (photographer watermark OUT); hittite tight on the
    # carved panels.
    "treaty_tablet": (80, 120, 1840, 1280),
    "youthful": (300, 0, 1920, 1920),
    "chariot": (80, 40, 1860, 980),
    "hittite_relief": (300, 350, 1500, 1100),
}

W, H, FPS = 1080, 1920, 30
DUR = 57.9  # 1,737 frames; voice 55.85 + 2.05 tail (film 57.9s)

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
CTA_TITLE = "RAMESSES II"   # red serif title
CTA_SUB1 = "THE PHARAOH WITH 100 CHILDREN"  # mono (on screen; L9 spoken line is the builder line)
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
# Layout: hub row y~800 — abu_simbel (700w) at (1200,800), youthful
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5950.
# egypt_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is abu_simbel, not the map). World
# heights h are measured from the real image aspect (cropped where CROPS
# applies).
LAYOUT = [
    ("abu_simbel", 1200, 800, 700), ("youthful", 2400, 800, 600),
    ("kadesh_relief", 900, 1900, 500), ("chariot", 2700, 1900, 600),
    ("breasted", 900, 2700, 500), ("hittite_relief", 2700, 2700, 500),
    ("treaty_tablet", 900, 3500, 500), ("un_building", 2700, 3500, 500),
    ("ramesseum", 900, 4300, 600), ("nefertari", 2700, 4300, 600),
    ("colossus", 900, 5100, 550), ("nmec", 2700, 5050, 500),
    ("younger_memnon", 900, 5950, 450), ("lake_nasser", 2700, 5950, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: egypt_map (1818 Pinkerton map of Egypt, PD) feathered behind
# the top area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1253.
# Board px, NOT R-multiplied: a map of world width 1600 occupies 1600 board
# px. Covers x 1000-2600, y 265-1518 (centre (1800, 891)) — behind the
# abu_simbel+youthful hub row, ending above Row A.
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
    # Map hub background (egypt_map, feathered behind the top area).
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
# Camera: start on the abu+youthful top row + hook z~0.55; punch-in z 0.88-0.98
# on each named photo ON its trigger word, photo centre at screen y=600,
# cy = cy_photo + 360/z; cluster holds z 0.44 (two-column clusters need
# z<=0.44 for both columns to fit fully in frame at 1080 wide); pull-back
# to full board z=0.30 completes at 53.9 (CTA text appears at CTA_T 53.9
# over the settling board). NEVER FROZEN: drift keys ~2-3s apart.
# Deliberate skips: L6 "Abu Simbel" re-punches the hub photo (punched at
# its L1 naming 0.90) — same card, second punch, like Hatshepsut's
# temple_exterior. nefertari has no punch/tag — it appears in the Row D
# cluster and the L6/L9 boards; the small temple is named inside the
# "temples of Abu Simbel" line, carried by the abu re-punch + cluster.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: abu+youthful hub row + hook
     (0.90, 1200, 1209, 0.88, 0),    # abu_simbel punch ("sixty-six") — hook
     (1.6, 1200, 1209, 0.89, 0),     # abu hold
     (2.6, 1200, 1200, 0.90, 0),     # abu drift
     (4.9, 1200, 1200, 0.90, 0),     # abu hold (tag 1 dies 4.90; glide next)
     (6.72, 2400, 1209, 0.88, 0),    # youthful punch ("took") — glide, no tag alive
     (7.4, 2400, 1209, 0.89, 0),     # youthful hold (YEAR_CARD 1279 BC 7.44-9.44)
     (8.4, 2400, 1200, 0.90, 0),     # youthful drift
     (10.3, 2400, 1200, 0.90, 0),    # youthful hold (tag 2 dies 10.72)
     (12.0, 1800, 2300, 0.44, 0),    # Row A cluster — glide, no tag alive
     (12.98, 1800, 2300, 0.44, 0),   # cluster hold (snap next)
     (13.03, 900, 2300, 0.90, 0),    # kadesh punch ("Kadesh") — 0.05s snap
     (13.7, 900, 2300, 0.90, 0),     # kadesh hold
     (14.6, 900, 2290, 0.91, 0),     # kadesh drift
     (15.59, 900, 2290, 0.91, 0),    # kadesh hold (snap next)
     (15.64, 2700, 2309, 0.88, 0),   # chariot punch ("largest") — 0.05s snap
     (16.3, 2700, 2309, 0.89, 0),    # chariot hold
     (17.2, 2700, 2300, 0.90, 0),    # chariot drift
     (18.16, 2700, 2300, 0.90, 0),   # chariot hold (L3 ends; snap next)
     (18.59, 2700, 2300, 0.90, 0),   # chariot hold (snap next)
     (18.64, 900, 3100, 0.90, 0),    # breasted punch ("carvings") — 0.05s snap
     (19.3, 900, 3100, 0.90, 0),     # breasted hold
     (20.2, 900, 3090, 0.91, 0),     # breasted drift
     (20.44, 900, 3090, 0.91, 0),    # breasted hold (snap next)
     (20.49, 2700, 3100, 0.90, 0),   # hittite punch ("Hittites") — 0.05s snap
     (21.2, 2700, 3100, 0.90, 0),    # hittite hold
     (22.0, 2700, 3090, 0.91, 0),    # hittite drift (paper P1 appears 21.86)
     (22.65, 2700, 3090, 0.91, 0),   # hittite hold (snap next)
     (22.70, 1800, 2300, 0.44, 0),   # L4 cluster Rows A/B — 0.05s snap (tag 5 dies 22.64)
     (23.5, 1800, 2300, 0.44, 0),    # cluster hold ("stalemate" 23.06)
     (24.4, 1800, 2290, 0.445, 0),   # cluster drift (tag 6 dies 24.49)
     (25.46, 1800, 2290, 0.445, 0),  # cluster hold (L4 ends; snap next)
     (25.51, 1800, 3100, 0.44, 0),   # Row C cluster — 0.05s snap
     (26.5, 1800, 3100, 0.44, 0),    # cluster hold (YEAR_CARD 1258 BC 26.07-28.07)
     (27.5, 1800, 3090, 0.445, 0),   # cluster drift
     (28.33, 1800, 3090, 0.445, 0),  # cluster hold (snap next)
     (28.38, 900, 3900, 0.90, 0),    # treaty punch ("first") — 0.05s snap
     (29.1, 900, 3900, 0.90, 0),     # treaty hold
     (30.0, 900, 3890, 0.91, 0),     # treaty drift
     (31.48, 900, 3890, 0.91, 0),    # treaty hold (snap next)
     (31.53, 2700, 3900, 0.90, 0),   # un punch ("United") — 0.05s snap
     (32.2, 2700, 3900, 0.90, 0),    # un hold
     (32.49, 2700, 3900, 0.90, 0),   # un hold (L5 ends; snap next)
     (32.54, 1800, 3700, 0.44, 0),   # Row D cluster — 0.05s snap
     (33.5, 1800, 3700, 0.44, 0),    # cluster hold (paper P3 appears 32.97)
     (33.93, 1800, 3700, 0.44, 0),   # cluster hold (snap next)
     (33.98, 1200, 1209, 0.88, 0),   # abu re-punch ("Abu") — 0.05s snap
     (34.7, 1200, 1209, 0.89, 0),    # abu hold
     (35.6, 1200, 1200, 0.90, 0),    # abu drift
     (36.5, 1200, 1200, 0.90, 0),    # abu hold ("twenty metres tall" 36.26)
     (37.4, 1200, 1200, 0.90, 0),    # abu hold (tag 9 dies 37.98; snap next)
     (38.30, 1200, 1200, 0.90, 0),   # abu hold (snap next)
     (38.35, 900, 4709, 0.88, 0),    # ramesseum punch ("Ramesseum") — 0.05s snap
     (39.01, 900, 4709, 0.88, 0),    # ramesseum hold (L6 ends)
     (39.38, 900, 4709, 0.88, 0),    # ramesseum hold (L7 starts; snap next)
     (40.17, 900, 4709, 0.88, 0),    # ramesseum hold (snap next)
     (40.22, 900, 5514, 0.87, 0),    # colossus punch ("hundred") — 0.05s snap
     (41.0, 900, 5514, 0.87, 0),     # colossus hold
     (41.9, 900, 5505, 0.87, 0),     # colossus drift
     (42.48, 900, 5505, 0.87, 0),    # colossus hold (snap next)
     (42.53, 900, 6317, 0.98, 0),    # memnon punch ("died") — 0.05s snap
     (43.3, 900, 6317, 0.98, 0),     # memnon hold (YEAR_CARD 1213 BC 43.00-45.00)
     (44.2, 900, 6300, 0.99, 0),     # memnon drift
     (45.15, 900, 6300, 0.99, 0),    # memnon hold (L7 ends; snap next)
     (45.70, 900, 6300, 0.99, 0),    # memnon hold (snap next)
     (45.75, 2700, 5450, 0.90, 0),   # nmec punch ("mummy") — 0.05s snap
     (46.5, 2700, 5450, 0.90, 0),    # nmec hold
     (47.3, 2700, 5440, 0.91, 0),    # nmec drift (YEAR_CARD 1968 47.30-49.30)
     (48.2, 2700, 5440, 0.91, 0),    # nmec hold
     (48.55, 2700, 5440, 0.91, 0),   # nmec hold (snap next)
     (48.60, 1800, 5200, 0.44, 0),   # Rows C-F cluster — 0.05s snap
     (49.5, 1800, 5200, 0.44, 0),    # cluster hold ("moved stone by stone")
     (50.5, 1800, 5190, 0.445, 0),   # cluster drift
     (51.31, 1800, 5190, 0.445, 0),  # cluster hold (snap next)
     (51.36, 2700, 6350, 0.90, 0),   # lake punch ("Nile") — 0.05s snap
     (51.78, 2700, 6350, 0.90, 0),   # lake hold (L8 ends)
     (52.14, 2700, 6350, 0.90, 0),   # lake hold (L9 starts; snap next)
     (52.19, 1800, 5200, 0.43, 0),   # Rows C-F cluster — 0.05s snap
     (53.0, 1800, 5190, 0.435, 0),   # cluster drift
     (53.89, 1800, 5190, 0.435, 0),  # cluster hold (snap next; 0.01s snap so no frame/sample lands mid-snap; CTA_T 53.9)
     (53.90, 1800, 3200, 0.30, 0),   # pull-back to full board — 0.05s snap
     (55.0, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json.
# Tag 10 (ramesseum) uses slot "above": its punch is followed 1.9s later
# by a snap to the colossus punch, and a below1 tag would still be on
# screen floating at the top of the frame after its photo slides off;
# "above" puts the box fully off-frame at the next punch. Tag 11
# (colossus) stays below1: the colossus hold is capped at z=0.87 so the
# memnon card below it ends at y~1691, leaving the y0=1700 caption band
# free across the 40.22 snap for the "than a hundred" event (gate t).
# dx: hittite -180, un -120, nmec -120, lake -120 keep long tags fully in
# frame at the cluster holds (photo centre x=936 at z=0.44).
TAGS = [
        ("abu_simbel", "SIXTY-SIX YEARS", 0.90, "below1", 0),
        ("youthful", "TOOK THE THRONE", 6.72, "below1", 0),
        ("kadesh_relief", "THE BATTLE OF KADESH", 13.03, "below1", 0),
        ("chariot", "THE LARGEST CHARIOT BATTLE", 15.64, "below1", 0),
        ("breasted", "HIS CARVINGS CLAIM VICTORY", 18.64, "below1", 0),
        ("hittite_relief", "THE HITTITES SAY THEY WON", 20.49, "below1", -180),
        ("treaty_tablet", "THE FIRST PEACE TREATY", 28.38, "below1", 0),
        ("un_building", "A COPY HANGS AT THE UN", 31.53, "below1", -120),
        ("abu_simbel", "FOUR STATUES, TWENTY METRES TALL", 33.98, "below1", 0),
        ("ramesseum", "THE RAMESSEUM", 38.35, "above", 0),
        ("colossus", "MORE THAN A HUNDRED CHILDREN", 40.22, "below1", 0),
        ("younger_memnon", "IN HIS NINETIES", 42.53, "below1", 0),
        ("nmec", "HIS MUMMY LIES IN CAIRO", 45.75, "below1", -120),
        ("lake_nasser", "SAVED FROM THE NILE", 51.36, "below1", -120),
]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the abu_simbel hub to every photo — the
# rail is the spoke distributor (facade -> rail spoke, rail -> Row A, chains
# down each column, one cross-link at Row A). Direct centre-to-centre spokes
# were rejected: they would cross every intermediate photo in the columns.
# Every rope draws progressively on its photo's narration beat (t0 = the
# later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
# Rope endpoints are computed on photo rect edges (_seg) or on the rail
# (_rail) so the audit's near_photo (margin 5) always maps them. The rail
# sits at RAIL_Y under the map; hub = abu_simbel.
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
    _L("abu_simbel", "youthful", 0.0),          # hub row: facade + young king
    _R("abu_simbel", 0.0),                      # facade -> rail
    _R("youthful", 5.58),                       # rail -> youthful (L2 start)
    _R("kadesh_relief", 10.75),                 # rail -> kadesh (L3 start)
    _R("chariot", 10.75),                       # rail -> chariot (L3 start)
    _L("kadesh_relief", "breasted", 18.52),     # left chain
    _L("breasted", "treaty_tablet", 25.97),
    _L("treaty_tablet", "ramesseum", 32.97),
    _L("ramesseum", "colossus", 39.38),
    _L("colossus", "younger_memnon", 42.53),
    _L("chariot", "hittite_relief", 18.52),     # right chain
    _L("hittite_relief", "un_building", 25.97),
    _L("un_building", "nefertari", 32.97),
    _L("nefertari", "nmec", 45.60),
    _L("nmec", "lake_nasser", 45.60),
    _L("kadesh_relief", "chariot", 13.03),      # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 200, 0.90, 0.5),     # abu_simbel (the facade) — hook
    ((2400, 800), 180, 200, 6.72, 0.5),     # youthful (the young king)
    ((900, 1900), 220, 240, 13.03, 0.5),    # kadesh_relief (smiting pharaoh)
    ((2700, 1900), 280, 150, 15.64, 0.5),   # chariot (the war chariot)
    ((900, 2700), 220, 150, 18.64, 0.5),    # breasted (the city of Kadesh)
    ((2700, 2700), 220, 150, 20.49, 0.5),   # hittite_relief (Hittite rock carvings)
    ((900, 3500), 220, 150, 28.38, 0.5),    # treaty_tablet (the tablet)
    ((900, 4300), 280, 180, 38.35, 0.5),    # ramesseum (the colossi)
    ((900, 5100), 220, 300, 40.22, 0.5),    # colossus (the GEM colossus)
    ((2700, 5950), 220, 150, 51.36, 0.5),   # lake_nasser (the lake)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1279 BC" at L2 (spoken "twelve" 7.44), "1274 BC" at L3
# (spoken "twelve" 10.86), "1258 BC" at L5 (spoken "twelve" 26.07),
# "1213 BC" at L7 (spoken "twelve" 43.00), "1968" at L8 (spoken
# "nineteen" 47.30). ~2.0s each.
YEAR_CARDS = [(7.44, 9.44, "1279 BC"), (10.86, 12.86, "1274 BC"), (26.07, 28.07, "1258 BC"), (43.00, 45.00, "1213 BC"), (47.30, 49.30, "1968")]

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
    # either photo column). P1 sits at y=1500 so it clears the YEAR_CARD
    # band (y 420-680) at the Row C cluster during the 1258 BC window;
    # P3 sits at y=3600 so it clears the same band at the Rows E/F cluster
    # during the 1968 window (gate h) AND clears tag 8 at the Row D
    # cluster (gate t); P4 sits at y=5900 so it clears tag 13 at the
    # Rows E/F cluster (gate t).
    add(make_paper([('STALEMATE', 36), ('NEITHER SIDE WON', 36)], 900, 260), 1800, 1500, 0, 21.86, "make_paper", 900, 260)
    add(make_paper([('FIRST PEACE TREATY', 36), ('IN RECORDED HISTORY', 36)], 900, 260), 1800, 3150, 0, 25.97, "make_paper", 900, 260)
    add(make_paper([('FOUR STATUES', 36), ('TWENTY METRES TALL', 36)], 900, 260), 1800, 3600, 0, 32.97, "make_paper", 900, 260)
    add(make_paper([('MORE THAN', 36), ('100 CHILDREN', 36)], 500, 300), 1800, 5900, 0, 39.38, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. Card t0 moved to the PREVIOUS word where a
    # punch lands <0.45s after the line start: none here — every punch is
    # >=0.45s after its line start (youthful 6.72 vs L2 5.58; breasted 18.64
    # vs L4 18.52 is 0.12s — moved to the previous word "His" 18.52... no:
    # L4 starts 18.52, punch 18.64, fade 0.45s ends 18.97 — the punch lands
    # mid-fade. Card t0 for breasted is moved to the PREVIOUS word start
    # before the line: "began" 17.71 (L3 tail) so the card is opaque by
    # 18.16, before the punch. Same for hittite (punch 20.49, line 18.52):
    # t0 stays 18.52 (fade ends 18.97, punch 20.49 — opaque).
    add(make_card(IMG["abu_simbel"], 700, crop=CROPS.get("abu_simbel")), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["abu_simbel"]["h"])
    add(make_card(IMG["youthful"], 600, crop=CROPS.get("youthful")), 2400, 800, 2, 5.58, "make_card", 600, PHOTO["youthful"]["h"])
    add(make_card(IMG["kadesh_relief"], 500, crop=CROPS.get("kadesh_relief")), 900, 1900, -2, 10.75, "make_card", 500, PHOTO["kadesh_relief"]["h"])
    add(make_card(IMG["chariot"], 600, crop=CROPS.get("chariot")), 2700, 1900, 2, 10.75, "make_card", 600, PHOTO["chariot"]["h"])
    add(make_card(IMG["breasted"], 500, crop=CROPS.get("breasted")), 900, 2700, 2, 17.71, "make_card", 500, PHOTO["breasted"]["h"])
    add(make_card(IMG["hittite_relief"], 500, crop=CROPS.get("hittite_relief")), 2700, 2700, -2, 18.52, "make_card", 500, PHOTO["hittite_relief"]["h"])
    add(make_card(IMG["treaty_tablet"], 500, crop=CROPS.get("treaty_tablet")), 900, 3500, -2, 25.97, "make_card", 500, PHOTO["treaty_tablet"]["h"])
    add(make_card(IMG["un_building"], 500, crop=CROPS.get("un_building")), 2700, 3500, 2, 25.97, "make_card", 500, PHOTO["un_building"]["h"])
    add(make_card(IMG["ramesseum"], 600, crop=CROPS.get("ramesseum")), 900, 4300, -2, 32.97, "make_card", 600, PHOTO["ramesseum"]["h"])
    add(make_card(IMG["nefertari"], 600, crop=CROPS.get("nefertari")), 2700, 4300, 2, 32.97, "make_card", 600, PHOTO["nefertari"]["h"])
    add(make_card(IMG["colossus"], 550, crop=CROPS.get("colossus")), 900, 5100, -2, 39.38, "make_card", 550, PHOTO["colossus"]["h"])
    add(make_card(IMG["nmec"], 500, crop=CROPS.get("nmec")), 2700, 5050, 2, 45.60, "make_card", 500, PHOTO["nmec"]["h"])
    add(make_card(IMG["younger_memnon"], 450, crop=CROPS.get("younger_memnon")), 900, 5950, -2, 39.38, "make_card", 450, PHOTO["younger_memnon"]["h"])
    add(make_card(IMG["lake_nasser"], 500, crop=CROPS.get("lake_nasser")), 2700, 5950, 2, 45.60, "make_card", 500, PHOTO["lake_nasser"]["h"])
    # No stamps in this build (no KILLED, no ERASED — nothing to stamp).
    return []

SHAKE_TIMES = ()  # no stamps in this build — no stamp slams, no shake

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
