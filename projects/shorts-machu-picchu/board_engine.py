"""Machu Picchu — SHORT (vertical 9:16, #50 — THE FINAL SHORT of the 51-run).

Forked from the Qin Shi Huang vertical short engine
(projects/shorts-qin-shi-huang/board_engine.py), itself forked from Frank
Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, verdict stamps, YEAR_CARDs, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from projects/shorts-machu-picchu/ (BEAT-NOTES.md + STATE.md
in the repo — prep only, no long exists). Voice 53.035s, film DUR 55.0s =
1,650 frames. 12 photos, each once; the classic citadel view is the hub
(1400w at (1800,800)) — no background map. Four YEAR_CARDs (1450, 1911,
1983, 2007). Two stamps: NOT DISCOVERED on Bingham (L7, "discover" 35.29)
and WORLD HERITAGE on the heritage view (L8, "UNESCO" 41.32). No KILLED
stamps — nobody is killed in this story.

HARD FLAGS (BEAT-NOTES.md): Bingham's 1911 photo must be a REAL
PD-verified 1911 expedition photograph (the three-windowed temple shot),
NOT a modern re-enactment still — and NOT the Espiritu Pampa photo (that
is Vilcabamba, the wrong site; Bingham's Vilcabamba claim was wrong,
Savoy 1964). Never present a fabricated image as a real person; no
generated faces. Do NOT repeat Bingham's "discovery" framing as fact —
L7 corrects it on screen ("He did not discover it"). No free footage was
verified — photos + papers only. The 1572 abandonment date is a scholarly
estimate — never put it on screen. Intihuatana's exact function is
unknown — the script says only that it "tracked the turning of the year".

ADAPTATION NOTES (machinery kept from the Qin engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has no map (MAP_KEY None).
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo — EXCEPT wall_closeup, whose punch lands
    0.17s after its line start: its t0 is moved to the previous word
    ("sea" 9.19) per the fade-in rule. Camera punch keys land ON the
    trigger word; a short hold key follows each fast punch so the tag
    types while the camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above). Type at 22 chars/s,
    fade at t0+3.5. Font Courier Prime Bold 38. A tag box counts only when
    ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the
    citadel hub + vertical chains down each column (each photo linked to
    the one above it) + cross-links at Rows A and C + diagonal links to
    the closing sun-gate photo. Every rope draws progressively on its
    photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Portraits (bingham, sunrise, 450w) punch
    at z=1.00 (450px, aspect-limited max, subject fully in frame).
    Cluster holds: z~0.55, cx=1800 (both columns + papers) or cx=900.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: NOT DISCOVERED / WORLD HERITAGE, never bodies. Each stamp's
    t0 must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person (especially any
portrait of Pachacuti — none exists — or a re-enactment passed off as
1911), any "Bingham discovered Machu Picchu" claim, any 1572 date card.
Tags type at 22 chars/s. No child, no blood close-up, no bodies, no gore,
no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    citadel="citadel.jpg", wall_closeup="wall_closeup.jpg",
    terraces="terraces.jpg", intihuatana="intihuatana.jpg",
    temple_sun="temple_sun.jpg", valley="valley.jpg",
    bingham="bingham.jpg", photo1911="photo1911.jpg",
    heritage="heritage.jpg", tourists="tourists.jpg",
    sunrise="sunrise.jpg", sun_gate="sun_gate.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: wall_closeup is a PORTRAIT (450x600) — used at 550w so
# its 733 world height fits the Row A slot; bingham (1251x1897) and sunrise
# (1536x2048) are PORTRAITS used at 450w (h 682 / 600) so they fit their
# rows; both punch at z=1.00 (450px, aspect-limited max). citadel is the
# classic postcard view (Diego Delso DD 47, CC BY-SA 4.0, 8669x5763);
# photo1911 is the REAL 1911 Bingham expedition photograph of the
# three-windowed temple (PD) — NOT the Espiritu Pampa shot (Vilcabamba).
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree.
CROPS = {}


W, H, FPS = 1080, 1920, 30
DUR = 55.0  # 1,650 frames; voice 53.035 + 1.97 tail (film 55.0s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.3-57.3)
CTA_TITLE = "MACHU PICCHU"   # red serif title (837px at 110, <=1000, margins 121px)
CTA_SUB1 = "ROYAL ESTATE · 1450 · WORLD HERITAGE"  # mono (863px at 40px mono)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (839px at 40px mono, spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO background map
# (MAP_KEY None — bare board, Theranos precedent). The Qin empire map is a
# photo CARD (qin_map, hub, 1400w at (1800,800)).
# Layout: map hub y~800 (1400w); two columns x=900 / x=2700, rows A-E
# y 1950-5150; closing mound photo at (1800,5950). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("citadel", 1800, 800, 1400),
    ("wall_closeup", 900, 1950, 550), ("terraces", 2700, 1950, 600),
    ("intihuatana", 900, 2750, 600), ("temple_sun", 2700, 2750, 600),
    ("valley", 900, 3550, 600), ("bingham", 2700, 3550, 450),
    ("photo1911", 900, 4350, 600), ("heritage", 2700, 4350, 600),
    ("tourists", 900, 5150, 600), ("sunrise", 2700, 5150, 450),
    ("sun_gate", 1800, 5950, 600),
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
# Camera: start near the pit1 hub + hook z~0.70; glide down the board;
# punch-in z 0.85-1.00 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.55;
# pull-back to full board z=0.30 completes at 56.0 (CTA text appears at
# CTA_T 53.3 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# L3 uses 0.05s snaps (edict 13.75->coin 13.8, coin 14.92->edict 14.97,
# edict 16.98->wall 17.03) so no 0.1s audit sample lands mid-whip; L8 uses
# the same snap for warrior (46.58->46.63). Deliberate skips: the coin is
# NOT re-punched at "weights" (14.97) — the edict weight carries both the
# writing and the weights beat; L9 "wall"/"clay army" (50.45/51.03) are NOT
# re-punched — the mound_park punch at 51.95 covers the closing recap.
K = [
     (0.0, 1800, 1314, 0.70, 0),    # opening: citadel hook
     (0.49, 1800, 1314, 0.71, 0),   # hook hold
     (1.2, 1800, 1314, 0.72, 0),    # drift
     (2.0, 1800, 1300, 0.72, 0),    # drift
     (2.89, 1800, 1400, 0.55, 0),   # L2 cluster glide
     (4.43, 1800, 1400, 0.55, 0),   # hold (royal tag)
     (6.5, 1800, 1390, 0.56, 0),    # drift
     (7.58, 1800, 1400, 0.55, 0),   # hold (1450 year card)
     (9.0, 1800, 1390, 0.56, 0),    # drift
     (9.19, 1800, 1390, 0.56, 0),   # hold (wall card appears)
     (10.08, 900, 2350, 0.55, 0),   # L3 cluster glide (Rows A+B)
     (10.25, 900, 2373, 0.85, 0),   # wall punch (mortar)
     (10.9, 900, 2373, 0.86, 0),    # wall hold
     (12.0, 900, 2373, 0.86, 0),    # snap setup
     (12.05, 2700, 2373, 0.85, 0),  # terraces punch (walls) snap
     (12.7, 2700, 2373, 0.86, 0),   # terraces hold
     (13.95, 2700, 2373, 0.86, 0),  # hold (blade tag)
     (14.6, 2700, 2360, 0.87, 0),   # drift
     (15.3, 2700, 2350, 0.88, 0),   # drift (tag 5 fading)
     (16.05, 2700, 2360, 0.87, 0),  # hold (tag 5 dead)
     (17.32, 900, 3173, 0.85, 0),   # intihuatana punch (glide-in)
     (17.95, 900, 3173, 0.86, 0),   # hold
     (19.97, 900, 3173, 0.86, 0),   # snap setup
     (20.02, 2700, 3173, 0.85, 0),  # temple_sun punch (tracked) snap
     (20.65, 2700, 3173, 0.86, 0),  # hold
     (21.74, 2700, 3173, 0.86, 0),  # hold (L5 starts 21.79)
     (22.5, 2700, 3160, 0.87, 0),   # drift (tag 7 typing/fading)
     (24.02, 2700, 3173, 0.86, 0),  # hold (tag 7 dead)
     (24.9, 900, 3950, 0.55, 0),    # L5 cluster arrive
     (25.52, 900, 3973, 0.85, 0),   # valley punch (Quechua)
     (26.2, 900, 3973, 0.86, 0),    # valley hold
     (28.23, 900, 3950, 0.55, 0),   # L6 cluster glide
     (29.03, 900, 3950, 0.55, 0),   # hold (1911 year card)
     (29.53, 900, 3950, 0.55, 0),   # snap setup
     (29.58, 2700, 3910, 1.00, 0),  # bingham punch (Hiram) snap
     (30.2, 2700, 3910, 1.01, 0),   # bingham hold
     (32.65, 2700, 3910, 1.01, 0),  # snap setup
     (32.7, 900, 4773, 0.85, 0),    # photo1911 punch (photographs) snap
     (33.35, 900, 4773, 0.86, 0),   # hold
     (34.89, 900, 4750, 0.55, 0),   # L7 cluster glide
     (36.07, 900, 4750, 0.55, 0),   # snap setup
     (36.12, 2700, 3910, 1.00, 0),  # bingham re-punch (farmers) snap
     (36.8, 2700, 3910, 1.01, 0),   # hold
     (38.0, 2700, 3900, 1.01, 0),   # drift
     (39.5, 2400, 4200, 0.80, 0),   # glide toward L8 (bingham stays framed)
     (40.12, 2700, 3910, 1.00, 0),  # hold (tag 11 dead)
     (41.32, 2700, 4773, 0.85, 0),  # heritage punch (UNESCO) glide-in
     (42.0, 2700, 4773, 0.86, 0),   # hold (World tag 42.2)
     (43.0, 2700, 4760, 0.87, 0),   # drift
     (44.5, 2700, 4773, 0.85, 0),   # hold (2007 year card)
     (46.2, 2700, 4773, 0.85, 0),   # hold (tag 12 dead)
     (47.3, 2250, 5100, 0.55, 0),   # L8 cluster glide (heritage + P5)
     (47.73, 2700, 5510, 1.00, 0),  # sunrise punch (Today) glide-in
     (48.3, 2700, 5510, 1.01, 0),   # sunrise hold
     (48.66, 2700, 5510, 1.01, 0),  # snap setup
     (48.71, 900, 5573, 0.85, 0),   # tourists punch (thousand) snap
     (49.4, 900, 5573, 0.86, 0),    # tourists hold
     (50.29, 900, 5573, 0.86, 0),   # snap setup
     (50.34, 1800, 6373, 0.85, 0),  # sun_gate punch (terraces) snap
     (51.0, 1800, 6373, 0.86, 0),   # hold through CTA_T
     (53.0, 1800, 6373, 0.86, 0),   # hold
     (54.0, 1800, 3200, 0.30, 0),   # pull-back to full board
     (55.0, 1800, 3200, 0.30, 0),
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
        ("citadel", "A STONE CITY IN THE CLOUDS", 0.0, "below1", 0),
        ("citadel", "MACHU PICCHU", 3.22, "below2", 0),
        ("citadel", "ROYAL ESTATE \u00b7 C. 1450", 4.43, "below1", 0),
        ("wall_closeup", "NO MORTAR", 10.25, "below1", 0),
        ("terraces", "WALLS FIT TIGHT", 12.05, "below1", 0),
        ("intihuatana", "HITCHING POST OF THE SUN", 17.32, "below1", 0),
        ("temple_sun", "TRACKED THE TURNING YEAR", 20.02, "below1", 0),
        ("valley", "THE FARMERS KNEW", 25.52, "below1", 0),
        ("bingham", "HIRAM BINGHAM", 29.58, "below1", 0),
        ("photo1911", "HIS PHOTOGRAPHS", 32.7, "below1", 0),
        ("bingham", "THE FARMERS NEVER LOST IT", 36.12, "below1", 0),
        ("heritage", "WORLD HERITAGE SITE", 42.2, "below1", 0),
        ("heritage", "NEW SEVEN WONDERS", 46.43, "below2", 0),
        ("tourists", "A FEW THOUSAND A DAY", 48.71, "below1", 0),
        ("sun_gate", "WALK ITS TERRACES", 50.34, "above", 0),
]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the map hub (y=1450, x 300-3300);
# hub-and-spoke straight ropes from the qin_map hub to every photo — the
# rail is the spoke distributor (map -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, diagonal links to
# the closing mound photo). Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1800, 1279), (1800, 1450), 0.0, 1.2),     # citadel -> rail
    ((900, 1570), (900, 1450), 10.08, 1.2),     # wall_closeup -> rail
    ((2700, 1736), (2700, 1450), 10.08, 1.2),   # terraces -> rail
    ((900, 2330), (900, 2494), 16.09, 1.2),     # wall_closeup -> intihuatana
    ((2700, 2164), (2700, 2536), 16.09, 1.2),   # terraces -> temple_sun
    ((900, 3006), (900, 3382), 21.79, 1.2),     # intihuatana -> valley
    ((2700, 2964), (2700, 3195), 28.23, 1.2),   # temple_sun -> bingham
    ((900, 3718), (900, 4172), 28.23, 1.2),     # valley -> photo1911
    ((2700, 3905), (2700, 4135), 40.26, 1.2),   # bingham -> heritage
    ((900, 4528), (900, 4911), 47.73, 1.2),     # photo1911 -> tourists
    ((2700, 4565), (2700, 4836), 47.73, 1.2),   # heritage -> sunrise
    ((1214, 5150), (1486, 5950), 47.73, 1.2),   # tourists -> sun_gate
    ((2461, 5150), (2114, 5950), 47.73, 1.2),   # sunrise -> sun_gate
    ((1189, 1950), (2386, 1950), 10.08, 1.2),   # cross-link Row A
    ((1214, 3550), (2461, 3550), 21.79, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: pit1_wide (hook), qin_map, great_wall, yellow_sea, cinnabar,
# tomb_mound, chariot_horse, pit1_2026. Each draws on its narration beat
# (t0 = the naming word start).
ELLS = [
    ((1800, 800), 400, 350, 0.39, 0.5),    # citadel (the stone city — hook)
    ((900, 1950), 240, 300, 10.25, 0.5),   # wall_closeup (the dry-stone wall)
    ((900, 2750), 260, 170, 17.32, 0.5),   # intihuatana (the sun-stone)
    ((2700, 2750), 260, 170, 20.02, 0.5),  # temple_sun (the turning year)
    ((900, 3550), 260, 140, 25.52, 0.5),   # valley (the farmers' valley)
    ((2700, 3550), 200, 300, 29.58, 0.5),  # bingham (the man)
    ((2700, 4350), 260, 170, 41.32, 0.5),  # heritage (the honoured site)
    ((1800, 5950), 260, 170, 50.34, 0.5),  # sun_gate (the terraces today)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "259 BC" at L2 (spoken "fifty-nine" 5.47), "221 BC" at L2
# (spoken "twenty-one" 8.48), "210 BC" at L6 (spoken "ten" 29.47),
# "1974" at L8 (spoken "seventy-four" 43.33). All cards are 1.4s each —
# the engine shows only the first matching card.
YEAR_CARDS = [(7.58, 8.98, "1450"), (29.03, 30.43, "1911"), (40.71, 42.11, "1983"), (44.5, 45.9, "2007")]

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
    # either photo column). P5 sits at y=5500 (not 5950) so it never meets
    # the sun_gate closing photo.
    add(make_paper([('ROYAL ESTATE', 36), ('C. 1450', 36)], 600, 260), 1800, 1750, 0, 2.89, "make_paper", 600, 260)
    add(make_paper([('NO MORTAR', 36), ('DRY STONE', 36)], 600, 260), 1800, 2450, 0, 10.08, "make_paper", 600, 260)
    add(make_paper([('HITCHING POST', 36), ('OF THE SUN', 36)], 700, 260), 1800, 3000, 0, 16.09, "make_paper", 700, 260)
    add(make_paper([('THE FARMERS KNEW', 36), ('QUECHUA VALLEY', 36)], 700, 260), 1800, 3500, 0, 21.79, "make_paper", 700, 260)
    add(make_paper([('NEW SEVEN WONDERS', 36), ('2007', 36)], 600, 260), 1800, 5050, 0, 40.26, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo — EXCEPT wall_closeup (t0 9.19, the previous
    # word "sea"): its punch lands 0.17s after its line start, inside the
    # 0.45s fade-in, so the card is moved one word earlier.
    add(make_card(IMG["citadel"], 1400), 1800, 800, 0, 0.0, "make_card", 1400, PHOTO["citadel"]["h"])
    add(make_card(IMG["wall_closeup"], 550), 900, 1950, -2, 9.19, "make_card", 550, PHOTO["wall_closeup"]["h"])
    add(make_card(IMG["terraces"], 600), 2700, 1950, 2, 10.08, "make_card", 600, PHOTO["terraces"]["h"])
    add(make_card(IMG["intihuatana"], 600), 900, 2750, -2, 16.09, "make_card", 600, PHOTO["intihuatana"]["h"])
    add(make_card(IMG["temple_sun"], 600), 2700, 2750, 2, 16.09, "make_card", 600, PHOTO["temple_sun"]["h"])
    add(make_card(IMG["valley"], 600), 900, 3550, -2, 21.79, "make_card", 600, PHOTO["valley"]["h"])
    add(make_card(IMG["bingham"], 450), 2700, 3550, 2, 28.23, "make_card", 450, PHOTO["bingham"]["h"])
    add(make_card(IMG["photo1911"], 600), 900, 4350, -2, 28.23, "make_card", 600, PHOTO["photo1911"]["h"])
    add(make_card(IMG["heritage"], 600), 2700, 4350, 2, 40.26, "make_card", 600, PHOTO["heritage"]["h"])
    add(make_card(IMG["tourists"], 600), 900, 5150, -2, 47.73, "make_card", 600, PHOTO["tourists"]["h"])
    add(make_card(IMG["sunrise"], 450), 2700, 5150, 2, 47.73, "make_card", 450, PHOTO["sunrise"]["h"])
    add(make_card(IMG["sun_gate"], 600), 1800, 5950, 0, 47.73, "make_card", 600, PHOTO["sun_gate"]["h"])
    # Two stamps: NOT DISCOVERED on Bingham (L7, "discover" 35.29 — the
    # correction, never on a body) and WORLD HERITAGE on the heritage view
    # (L8, "UNESCO" 41.32). Both persist. No KILLED stamp: nobody is
    # killed in this story.
    return [(make_stamp("NOT DISCOVERED"), (2700, 3550), -12, 35.29, None),
            (make_stamp("WORLD HERITAGE"), (2700, 4350), -12, 41.32, None)]

SHAKE_TIMES = (35.29, 41.32)  # stamp slams: NOT DISCOVERED (Bingham) + WORLD HERITAGE (heritage view); shake 0.35 s, RGB split 0.2 s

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
