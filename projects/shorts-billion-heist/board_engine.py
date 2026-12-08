"""$1 Billion Heist — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Hatshepsut vertical short engine (projects/shorts-hatshepsut/
board_engine.py), itself forked from Troy/Lincoln. ONE continuous camera over
one 3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from billion-heist-s1 (BEAT-NOTES.md + STATE.md). Voice 53.83s,
film DUR 55.8s = 1,674 frames. 13 photos, each once; baghdad_map (1854) is
the feathered background map, not a card. ONE YEAR_CARD (2003 at L2),
ONE KILLED stamp (mosul_house, the Mosul house place photo, L9).
NO $1 Billion Heist long exists — all photos researched fresh from
Wikimedia Commons, licence-verified per file (see ASSETS-MANIFEST.json).

HARD SAFETY FLAGS (BEAT-NOTES.md): disputed figures ($920m letter; NYT $950m
recovery) are ATTRIBUTED, never stated as settled fact — the script uses the
NYT $900m + $100m euros split and "about $650m" recovered only. Qusay/Saddam
portraits are REAL licence-verified photos (PD) — NEVER generated. The
handwritten note is shown only as a paper card / tag, never as a fabricated
"photo of the note". War context (L7 "bombs began to fall"): visuals are map
/ date card / bank only — NEVER bombing footage or graphic war imagery.
No body photos anywhere; the raid-explosion photo was REJECTED on sight.
KILLED stamp goes on the MOSUL PLACE photo only, never a body, never a
portrait. On-screen numbers match narration exactly: $900m + $100m euros,
three trucks, five hours, ~$650m recovered, 18 March 2003, 4 a.m.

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
    tags stay fully in frame at cluster holds.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A + a voyage rope bank -> trucks.
    Endpoints are computed on photo rect edges by _seg/_rail so the audit's
    near_photo (margin 5) always maps them. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen.
    Cluster holds: z~0.43-0.44, cx=1800. Full-board reveal: z=0.30.
    Cluster cy chosen so rows in view are FULLY in frame (audit (f)):
    L2/L6 cluster cy=2000 (Row D centre off-frame, exempt), L5 cluster
    cy=2900 (Row E centre off-frame, exempt).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: ONE KILLED stamp on the Mosul house place photo only, never
    bodies, never portraits. Its t0 must also appear in SHAKE_TIMES
    (stamp thud + shake).
10. SNAP DISCIPLINE (gate t): the camera NEVER glides away from a punch
    while its tag is alive (t0+4.0). Every punch-to-punch and
    punch-to-cluster move is a 0.05s snap (hold key at t-0.05, punch key
    at t). Glides happen only when no tag is alive or the move is a tiny
    drift. A snap reads as a cut; a slow glide mid-tag clips the tag.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
bombing/explosion image, any portrait/likeness generated for Qusay or
Saddam, any claim that the $920m letter figure or the NYT $950m recovery
figure is settled fact, any KILLED stamp on a body or a portrait.
Tags type at 22 chars/s. No child, no blood close-up, no bodies, no gore,
no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    bank="bank.jpg", saddam="saddam.jpg",
    qusay="qusay.jpg", bill="bill.jpg",
    cash_stack="cash_stack.jpg", trucks="trucks.jpg",
    palace="palace.jpg", iraq_map="iraq_map.jpg",
    bill2="bill2.jpg", palace2="palace2.jpg",
    bank_tower="bank_tower.jpg", mosul_house="mosul_house.jpg",
    saddam1987="saddam1987.jpg",
    baghdad_map="baghdad_map.jpg").items()}
# Crops: none — every photo used full-frame as gathered. Qusay (113x117)
# and cash_stack (260x180) are low-res sources; they are the only verified
# portraits/photos of their subjects, so they are used as-is (known blemish:
# soft at punch-in zoom) rather than replaced by a generated image.
CROPS = {}  # Billion Heist: no crops — every photo used full-frame as gathered

W, H, FPS = 1080, 1920, 30
DUR = 55.8  # 1,674 frames; voice 53.83 + 2.0 tail (film 55.8s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (51.8-55.8)
CTA_TITLE = "$1 BILLION HEIST"   # red serif title; measured 906px, margins 87 (gate s: <=1000, >=40)
CTA_SUB1 = "THE BIGGEST BANK HEIST IN HISTORY"  # mono (spoken in L6 + on screen); measured 792px
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen); measured 839px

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
# Layout: hub row y~800 — bank (700w) at (1200,800), saddam (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# baghdad_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is bank, not the map). World
# heights h are measured from the real image aspect.
LAYOUT = [
    ("bank", 1200, 800, 700), ("saddam", 2400, 800, 600),
    ("qusay", 900, 1900, 500), ("bill", 2700, 1900, 500),
    ("cash_stack", 900, 2700, 600), ("trucks", 2700, 2700, 500),
    ("palace", 900, 3500, 500), ("iraq_map", 2700, 3500, 500),
    ("bill2", 900, 4300, 500), ("palace2", 2700, 4300, 600),
    ("bank_tower", 900, 5150, 600), ("mosul_house", 2700, 5100, 500),
    ("saddam1987", 900, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: baghdad_map (1854 Baghdad map, 638x460, aspect 1.387) feathered
# behind the top area, like the longs' build_bg maps. MAP_W=1600 ->
# MAP_H = 1153. Board px, NOT R-multiplied: a map of world width 1600
# occupies 1600 board px. Covers x 1000-2600, y 315-1468 (centre
# (1800, 891)) — behind the bank+saddam hub row, ending above Row A.
MAP_KEY = "baghdad_map"
MAP_CX, MAP_CY = 1800, 891
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 315, 1600, 1153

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
# Camera: start on the bank+saddam hub row + hook z~0.55; punch-in z 0.88 on
# each named photo ON its trigger word, photo centre at screen y=600,
# cy = cy_photo + 360/z; cluster holds z 0.44 (two-column clusters need
# z<=0.44 for both columns to fit fully in frame at 1080 wide); pull-back
# to full board z=0.30 completes at 53.0 (CTA text appears at CTA_T 51.8
# over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate re-punches (same card, second punch — NOT a reused photo):
# bank re-punched at L6 "biggest" (32.21); qusay re-punched at L9 (47.57).
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: bank+saddam hub row + hook
     (1.39, 1200, 1209, 0.88, 0),    # bank punch ("bank")
     (2.0, 1200, 1209, 0.89, 0),     # bank hold
     (4.00, 1200, 1200, 0.89, 0),    # bank hold (tag 1 dead 4.0; snap next)
     (4.05, 1800, 2000, 0.44, 0),    # L2 cluster Rows A/B — 0.05s snap
     (5.91, 1800, 2000, 0.44, 0),    # cluster hold (snap next)
     (5.96, 900, 5559, 0.88, 0),     # bank_tower punch ("Central") — 0.05s snap
     (6.6, 900, 5559, 0.89, 0),      # tower hold (YEAR_CARD 2003 4.9-7.4)
     (7.3, 900, 5550, 0.90, 0),      # tower drift
     (9.08, 900, 5550, 0.90, 0),     # tower hold
     (9.96, 900, 5550, 0.90, 0),     # tower hold (tag 2 dead 9.96)
     (10.21, 2400, 1209, 0.88, 0),   # saddam punch ("Saddam") — glide, no tag alive
     (10.9, 2400, 1209, 0.89, 0),    # saddam hold
     (11.23, 2400, 1209, 0.89, 0),   # saddam hold (snap next)
     (11.28, 900, 2309, 0.88, 0),    # qusay punch ("Qusay") — 0.05s snap
     (12.0, 900, 2309, 0.89, 0),     # qusay hold
     (13.52, 900, 2309, 0.89, 0),    # qusay hold (snap next)
     (13.57, 900, 6309, 0.88, 0),    # saddam1987 punch ("father") — 0.05s snap
     (14.2, 900, 6309, 0.89, 0),     # 1987 hold
     (15.0, 900, 6300, 0.90, 0),     # 1987 drift
     (15.87, 900, 6300, 0.90, 0),    # 1987 hold (snap next)
     (16.78, 900, 6300, 0.90, 0),    # 1987 hold (snap next; tag 5 alive)
     (16.83, 2700, 2309, 0.88, 0),   # bill punch ("nine") — 0.05s snap
     (17.5, 2700, 2309, 0.89, 0),    # bill hold
     (18.5, 2700, 2300, 0.90, 0),    # bill drift
     (19.42, 2700, 2300, 0.90, 0),   # bill hold (snap next)
     (19.47, 900, 3109, 0.88, 0),    # cash_stack punch ("hundred" #2) — 0.05s snap
     (20.1, 900, 3109, 0.89, 0),     # cash hold
     (21.0, 900, 3100, 0.90, 0),     # cash drift
     (21.44, 900, 3100, 0.90, 0),    # cash hold
     (23.47, 900, 3100, 0.90, 0),    # cash hold (tag 7 dead 23.47; snap next)
     (23.52, 1800, 2900, 0.44, 0),   # L5 cluster Rows B/C — 0.05s snap
     (24.69, 1800, 2900, 0.44, 0),   # cluster hold (snap next)
     (24.74, 2700, 3109, 0.88, 0),   # trucks punch ("three") — 0.05s snap
     (25.4, 2700, 3109, 0.89, 0),    # trucks hold
     (26.5, 2700, 3100, 0.90, 0),    # trucks drift
     (28.44, 2700, 3100, 0.90, 0),   # trucks hold
     (28.74, 2700, 3100, 0.90, 0),   # trucks hold (tag 8 dead 28.74)
     (29.5, 1800, 2000, 0.44, 0),    # L6 cluster Rows A/B glide
     (32.16, 1800, 2000, 0.44, 0),   # cluster hold (snap next)
     (32.21, 1200, 1209, 0.88, 0),   # bank punch ("biggest") — 0.05s snap
     (32.9, 1200, 1209, 0.89, 0),    # bank hold
     (33.8, 1200, 1200, 0.90, 0),    # bank drift
     (34.49, 1200, 1200, 0.90, 0),   # bank hold (snap next)
     (35.10, 1200, 1200, 0.90, 0),   # bank hold (snap next; tag 9 alive)
     (35.15, 2700, 3909, 0.88, 0),   # iraq_map punch ("bombs") — 0.05s snap
     (35.8, 2700, 3909, 0.89, 0),    # map hold
     (37.88, 2700, 3909, 0.89, 0),   # map hold (snap next)
     (37.93, 900, 3909, 0.88, 0),    # palace punch ("palaces") — 0.05s snap
     (38.6, 900, 3909, 0.89, 0),     # palace hold
     (39.5, 900, 3900, 0.90, 0),     # palace drift
     (39.90, 900, 3900, 0.90, 0),    # palace hold (snap next)
     (41.27, 900, 3900, 0.90, 0),    # palace hold (snap next; tag 11 alive)
     (41.32, 900, 4709, 0.88, 0),    # bill2 punch ("six") — 0.05s snap
     (42.0, 900, 4709, 0.89, 0),     # bill2 hold
     (43.74, 900, 4709, 0.89, 0),    # bill2 hold (snap next)
     (43.79, 2700, 4709, 0.88, 0),   # palace2 punch ("palaces") — 0.05s snap
     (44.5, 2700, 4709, 0.89, 0),    # palace2 hold
     (45.8, 2700, 4700, 0.90, 0),    # palace2 drift
     (46.64, 2700, 4700, 0.90, 0),   # palace2 hold (snap next)
     (47.52, 2700, 4700, 0.90, 0),   # palace2 hold (snap next; tag 13 alive)
     (47.57, 900, 2309, 0.88, 0),    # qusay punch ("Qusay") — 0.05s snap
     (48.13, 900, 2309, 0.89, 0),    # qusay hold (snap next; KILLED stamp 48.18)
     (48.18, 2700, 5509, 0.88, 0),   # mosul_house punch ("killed") — 0.05s snap
     (48.9, 2700, 5509, 0.89, 0),    # mosul hold
     (49.8, 2700, 5500, 0.90, 0),    # mosul drift
     (51.75, 2700, 5500, 0.90, 0),   # mosul hold (snap next; CTA_T 51.8)
     (51.80, 1800, 3200, 0.30, 0),   # pull-back to full board — 0.05s snap
     (53.0, 1800, 3200, 0.30, 0),
     (55.8, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 14 ("FOUR MONTHS
# LATER") is anchored to qusay with t0=47.57 ("Qusay") — the camera is on
# qusay then; t0=46.69 ("Four") would put it on palace2's framing.
TAGS = [
        ("bank", "$1 BILLION \u2014 BEFORE SUNRISE", 0.0, "below1", 150),
        ("bank_tower", "18 MARCH 2003", 5.96, "below1", 0),
        ("saddam", "SADDAM HUSSEIN", 10.21, "below1", 0),
        ("qusay", "QUSAY \u2014 THE SON", 11.28, "below1", 0),
        ("saddam1987", "THE FATHER'S NOTE", 13.57, "below1", 0),
        ("bill", "$900 MILLION IN $100 BILLS", 16.83, "below1", 0),
        ("cash_stack", "$100 MILLION MORE IN EUROS", 19.47, "below1", 0),
        ("trucks", "THREE TRUCKS", 24.74, "below1", 0),
        ("bank", "THE BIGGEST HEIST EVER", 32.21, "below1", 0),
        ("iraq_map", "BOMBS OVER BAGHDAD", 35.15, "below1", 0),
        ("palace", "PALACES AND HIDING PLACES", 37.93, "below1", 0),
        ("bill2", "$650 MILLION FOUND", 41.32, "below1", 0),
        ("palace2", "HIDDEN IN WALLS AND PALACES", 43.79, "below1", 0),
        ("qusay", "FOUR MONTHS LATER", 47.57, "below1", 0),
        ("mosul_house", "THE MISSING MILLIONS", 50.27, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A + a voyage rope bank -> trucks (the money's journey:
# bank -> note -> trucks -> palaces -> Mosul). A rope's t0 is the later of
# the two photos it joins. du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
# Rope endpoints are computed on photo rect edges (_seg) or on the rail
# (_rail) so the audit's near_photo (margin 5) always maps them. The rail
# sits at RAIL_Y under the map; hub = bank.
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
    _L("bank", "saddam", 0.0),                   # hub row: bank + saddam
    _R("bank", 0.0),                             # bank -> rail
    _R("saddam", 10.21),                         # saddam -> rail
    _R("qusay", 9.13),                           # rail -> qusay
    _R("bill", 16.30),                           # rail -> bill
    _L("qusay", "cash_stack", 16.30),            # left chain
    _L("cash_stack", "palace", 34.54),
    _L("palace", "bill2", 39.95),
    _L("bill2", "bank_tower", 39.95),
    _L("bank_tower", "saddam1987", 39.95),
    _L("bill", "trucks", 21.49),                 # right chain
    _L("trucks", "iraq_map", 34.54),
    _L("iraq_map", "palace2", 39.95),
    _L("palace2", "mosul_house", 46.69),
    _L("qusay", "bill", 16.30),                 # cross-link Row A
    _L("bank", "trucks", 24.74),                 # voyage route rope (money -> trucks)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# One oval per punch (13), each at its photo centre on its trigger word.
ELLS = [
    ((1200, 800), 300, 200, 1.39, 0.5),     # bank (the bank)
    ((900, 5150), 280, 200, 5.96, 0.5),     # bank_tower (Central Bank)
    ((2400, 800), 280, 200, 10.21, 0.5),    # saddam (the father)
    ((900, 1900), 220, 180, 11.28, 0.5),    # qusay (the son)
    ((900, 5900), 220, 200, 13.57, 0.5),    # saddam1987 (the note's author)
    ((2700, 1900), 240, 180, 16.83, 0.5),   # bill ($100 bills)
    ((900, 2700), 260, 180, 19.47, 0.5),    # cash_stack (the euros)
    ((2700, 2700), 260, 180, 24.74, 0.5),   # trucks (three trucks)
    ((1200, 800), 300, 200, 32.21, 0.5),    # bank (biggest heist ever)
    ((2700, 3500), 240, 180, 35.15, 0.5),   # iraq_map (Baghdad)
    ((900, 3500), 240, 200, 37.93, 0.5),    # palace (hiding places)
    ((900, 4300), 220, 160, 41.32, 0.5),    # bill2 ($650m found)
    ((2700, 4300), 260, 200, 43.79, 0.5),   # palace2 (hidden in palaces)
    ((2700, 5100), 240, 180, 48.18, 0.5),   # mosul_house (Mosul)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "2003" at L2 (spoken "three" 5.20-5.51). ~2.5s.
# "Four months later" (L9) is NOT a year — NO year card for it.
YEAR_CARDS = [(4.9, 7.4, "2003")]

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
    add(make_paper([('THE HANDWRITTEN NOTE', 36), ('$900M + 100M EUROS', 36)], 900, 260), 1800, 2350, 0, 9.13, "make_paper", 900, 260)
    add(make_paper([('FIVE HOURS', 36), ('BOX AFTER BOX', 36)], 900, 260), 1800, 2650, 0, 21.49, "make_paper", 900, 260)
    add(make_paper([('19 MARCH 2003', 36), ('THE BOMBS FALL', 36)], 900, 260), 1800, 4700, 0, 34.54, "make_paper", 900, 260)
    add(make_paper([('$650M FOUND', 36), ('THE REST NEVER SEEN', 36)], 900, 260), 1800, 5900, 0, 39.95, "make_paper", 900, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. No punch lands <0.45s after its line start
    # (closest: iraq_map 35.15 vs L7 start 34.54 = 0.61s), so no t0 moves
    # to a previous word were needed.
    add(make_card(IMG["bank"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["bank"]["h"])
    add(make_card(IMG["saddam"], 600), 2400, 800, 2, 9.13, "make_card", 600, PHOTO["saddam"]["h"])
    add(make_card(IMG["qusay"], 500), 900, 1900, -2, 9.13, "make_card", 500, PHOTO["qusay"]["h"])
    add(make_card(IMG["bill"], 500), 2700, 1900, 2, 16.30, "make_card", 500, PHOTO["bill"]["h"])
    add(make_card(IMG["cash_stack"], 600), 900, 2700, -2, 16.30, "make_card", 600, PHOTO["cash_stack"]["h"])
    add(make_card(IMG["trucks"], 500), 2700, 2700, 2, 21.49, "make_card", 500, PHOTO["trucks"]["h"])
    add(make_card(IMG["palace"], 500), 900, 3500, -2, 34.54, "make_card", 500, PHOTO["palace"]["h"])
    add(make_card(IMG["iraq_map"], 500), 2700, 3500, 2, 34.54, "make_card", 500, PHOTO["iraq_map"]["h"])
    add(make_card(IMG["bill2"], 500), 900, 4300, -2, 39.95, "make_card", 500, PHOTO["bill2"]["h"])
    add(make_card(IMG["palace2"], 600), 2700, 4300, 2, 39.95, "make_card", 600, PHOTO["palace2"]["h"])
    add(make_card(IMG["bank_tower"], 600), 900, 5150, -2, 3.15, "make_card", 600, PHOTO["bank_tower"]["h"])
    add(make_card(IMG["mosul_house"], 500), 2700, 5100, 2, 46.69, "make_card", 500, PHOTO["mosul_house"]["h"])
    add(make_card(IMG["saddam1987"], 500), 900, 5900, -2, 9.13, "make_card", 500, PHOTO["saddam1987"]["h"])
    # ONE KILLED stamp, on the Mosul house PLACE photo only — never a body,
    # never a portrait. Persists.
    return [(make_stamp("KILLED"), (2700, 5100), -12, 48.18, None)]

SHAKE_TIMES = (48.18,)  # stamp slams: KILLED (L9); shake 0.35 s, RGB split 0.2 s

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
