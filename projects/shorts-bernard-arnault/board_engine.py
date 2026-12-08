"""Bernard Arnault — SHORT (vertical 9:16, #45 of 51). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Troy vertical short engine
(projects/shorts-troy/board_engine.py). ONE continuous camera over one
3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from the prep backup in this repo
(projects/shorts-bernard-arnault/STATE.md + BEAT-NOTES.md). Voice 56.90s,
film DUR 58.9s = 1,767 frames. 10 photos, each once; NO background map
(MAP_KEY None — the board is photos + papers only). Seven YEAR_CARDs
(1949, 1984, 1987, 1989, 2021, 2023, 2024), one stamp (WOLF IN CASHMERE).

HARD SAFETY FLAGS (BEAT-NOTES.md): fortune figures are DATED (Forbes
2023/2024 — never present $233bn as current; Forbes real-time Nov 2026
~$117bn). Three DIFFERENT Arnault portraits from the 2017 Commons series
(CC BY-SA 2.0, Jérémy Barande — credit in the description): (2) cropped
for L1 hub, (1) for L4, (3) for L7; the L9 CTA returns the HUB portrait
(the one deliberate repeat allowed). Delphine: name card only (no free
portrait on Commons). No Forbes cover reproduction. No KILLED stamps
(no deaths in this story). No free footage. Nicknames attributed to "the
press" on screen (tag THE PRESS CALLED HIM…).

ADAPTATION NOTES (machinery kept from the Troy engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has no map (MAP_KEY None).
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
    above it) + one cross-link at Row D. Every rope draws progressively
    on its photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.44-0.50, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: ONE verdict stamp (WOLF IN CASHMERE) on a portrait, never a
    body. Its t0 must also appear in SHAKE_TIMES (stamp thud + shake).
 10. Camera never glides away from a punch until its tag dies (t0+4.0);
     between close punches use a 0.05s snap, never a glide (gate t: tags
     must stay fully in frame during pull-backs, not just at anchor).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person, any Forbes
cover reproduction, any presentation of $233bn as a current fortune.
Tags type at 22 chars/s. No child, no blood close-up, no bodies, no gore,
no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    arnault2c="arnault2c.jpg", arnault1="arnault1.jpg",
    arnault3="arnault3.jpg", roubaix="roubaix.jpg",
    dior="dior.jpg", vuitton="vuitton.jpg", moet="moet.jpg",
    sephora="sephora.jpg", bulgari="bulgari.jpg",
    tiffany="tiffany.jpg").items()}
# Crops: none — every photo used full-frame as gathered. PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.9  # 1,767 frames; voice 56.90 + 2.00 tail (film 58.9s)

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
CTA_TITLE = "ARNAULT"   # red serif title
CTA_SUB1 = "ONE FRANC BOUGHT DIOR"  # mono (the short's thesis)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). NO background map.
# Layout: hub row y~800 — arnault2c (700w) at (1200,800), dior (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-D y 1900-4300 (punch
# order top-to-bottom: roubaix L2, arnault1 L4, vuitton/moet L5,
# sephora/bulgari/tiffany L6, arnault3 L7). Papers in the middle column
# x=1800 (900w, x 1350-2250 — clears both photo columns).
LAYOUT = [
    ("arnault2c", 1200, 800, 700), ("dior", 2400, 800, 600),
    ("roubaix", 900, 1900, 500), ("arnault1", 2700, 1900, 600),
    ("vuitton", 900, 2700, 500), ("moet", 2700, 2700, 600),
    ("sephora", 900, 3500, 500), ("bulgari", 2700, 3500, 500),
    ("tiffany", 900, 4300, 500), ("arnault3", 2700, 4300, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No background map in this short (MAP_KEY None) — the board is photos +
# papers only. MAP_* values are kept so the audit's map-inside-board
# check still has something to measure; build_bg skips the map entirely.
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
    # Map hub background — skipped entirely (MAP_KEY None).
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
# while the camera is still on the photo. Cluster holds z=0.44-0.50,
# cx=1800. Final pull-back to full board z=0.30.
# Camera NEVER glides away from a punch until its tag dies (t0+4.0):
# close punches (vuitton->moet, sephora->bulgari, bulgari->tiffany,
# cluster->arnault3, cluster->arnault2c) are 0.05s SNAPS, not glides.
# Key plan (trigger words in voice/words.json):
#  L1 hook: arnault2c punch 0.73 ("Dior"), hold through "one franc" 1.26.
#  L2: pull-back 4.42, roubaix punch 6.05 ("Roubaix"), tag types on the
#      punch (not during the glide), hold with drifts until the tag dies
#      10.05, year 1949 at 5.40.
#  L3: cluster 10.85, BOUSSAC tag 13.44, dior punch 16.48 ("Dior" kept),
#      glide to the 9,000 JOBS CUT paper 17.53 ("nine").
#  L4: arnault1 punch 19.03 ("The"), WOLF IN CASHMERE stamp 19.77.
#  L5: snap 23.53->23.58 vuitton punch ("eighty-seven", year word),
#      LVMH tag 24.27, snap moet 24.97,
#      vertical glide to arnault1 punch 27.99 ("eighty-nine").
#  L6: snap 32.14->32.19 sephora punch (caption 43 rides the stable
#      punch framing), snap bulgari 33.84, snap tiffany 34.75, hold
#      through the tag death 37.18, cluster 37.8 (cy 4600).
#  L7: snap 39.03->39.08 arnault3 punch ("twenty-three", year word),
#      FORBES tag 39.75, hold through tag death 43.75 and the 2024 year
#      card (ends 45.09), cluster 45.6.
#  L8: bottom cluster 45.6-52.04 (cy 5200: caption slot 1 free below
#      the papers), FIVE CHILDREN paper 47.10, DELPHINE paper 49.41,
#      NO SUCCESSOR tag 50.90 on arnault3, dx -150.
#  L9: snap arnault2c (hub returns) 52.44 ("One"), CTA_T 54.9, pull-back
#      to full board 54.9->56.5, hold to 58.9.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: arnault2c+dior hub row + hook
     (0.73, 1200, 1224, 0.85, 0),    # arnault2c punch ("Dior")
     (1.4, 1200, 1224, 0.86, 0),     # hold (hook "one franc" 1.26-1.88)
     (2.6, 1200, 1210, 0.87, 0),     # drift
     (4.42, 1800, 1400, 0.44, 0),    # L2 pull-back toward roubaix (z 0.44: columns fit)
     (6.05, 900, 2314, 0.87, 0),     # roubaix punch ("Roubaix")
     (6.7, 900, 2314, 0.88, 0),      # roubaix hold
     (8.0, 900, 2314, 0.88, 0),      # hold (tag alive until 10.05)
     (8.5, 900, 2280, 0.89, 0),      # gentle drift (camera never frozen)
     (9.5, 900, 2314, 0.88, 0),      # drift back
     (10.05, 900, 2314, 0.88, 0),    # hold (roubaix tag dies 10.05)
     (10.85, 1800, 1500, 0.44, 0),   # L3 cluster (hub + Row A)
     (13.44, 1800, 1500, 0.44, 0),   # hold (BOUSSAC tag types on dior)
     (16.48, 2400, 1224, 0.85, 0),   # dior punch ("Dior" kept)
     (17.1, 2400, 1224, 0.86, 0),    # dior hold
     (17.53, 1800, 3000, 0.44, 0),   # glide to 9,000 JOBS CUT paper
     (18.66, 1800, 3000, 0.44, 0),   # hold (L3 end)
     (19.03, 2700, 2314, 0.87, 0),   # arnault1 punch ("The")
     (19.7, 2700, 2314, 0.88, 0),    # hold (WOLF stamp 19.77)
     (21.02, 2700, 2314, 0.89, 0),   # hold ("terminator")
     (23.03, 2700, 2314, 0.89, 0),   # hold (press tag dies 23.03)
     (23.53, 2700, 2314, 0.89, 0),   # pre-snap hold
     (23.58, 900, 3114, 0.87, 0),    # vuitton punch ("eighty-seven") — 0.05s snap
     (24.27, 900, 3114, 0.87, 0),    # hold (LVMH tag t0 24.27)
     (24.67, 900, 3114, 0.88, 0),    # vuitton hold
     (24.92, 900, 3114, 0.88, 0),    # pre-snap hold
     (24.97, 2700, 3114, 0.87, 0),   # moet punch ("Moet") — 0.05s snap
     (25.6, 2700, 3114, 0.88, 0),    # moet hold
     (27.0, 2700, 2600, 0.60, 0),    # vertical glide up (tag off-frame)
     (27.99, 2700, 2314, 0.87, 0),   # arnault1 punch ("eighty-nine")
     (28.6, 2700, 2314, 0.88, 0),    # hold
     (29.5, 2700, 2300, 0.89, 0),    # drift (control beat)
     (31.99, 2700, 2300, 0.89, 0),   # hold (control tag dies 31.99)
     (32.14, 2700, 2300, 0.89, 0),   # pre-snap hold
     (32.19, 900, 3914, 0.87, 0),    # sephora punch ("Sephora") — 0.05s snap
     (33.18, 900, 3914, 0.88, 0),    # hold (shopping tag t0 33.18)
     (33.58, 900, 3914, 0.88, 0),    # sephora hold
     (33.79, 900, 3914, 0.88, 0),    # pre-snap hold
     (33.84, 2700, 3914, 0.87, 0),   # bulgari punch ("Bulgari") — snap
     (34.3, 2700, 3914, 0.88, 0),    # bulgari hold
     (34.70, 2700, 3914, 0.88, 0),   # pre-snap hold
     (34.75, 900, 4714, 0.87, 0),    # tiffany punch ("Tiffany") — snap
     (35.3, 900, 4714, 0.88, 0),     # tiffany hold
     (37.18, 900, 4714, 0.88, 0),    # hold (shopping tag dies 37.18)
     (37.8, 1800, 4600, 0.44, 0),    # L7 cluster (cy 4600: 9K paper clears the year band)
     (38.73, 1800, 4600, 0.44, 0),   # hold
     (39.03, 1800, 4600, 0.44, 0),   # pre-snap hold
     (39.08, 2700, 4714, 0.87, 0),   # arnault3 punch ("twenty-three") — snap
     (39.75, 2700, 4714, 0.87, 0),   # hold (FORBES tag t0 39.75)
     (40.3, 2700, 4714, 0.88, 0),    # hold
     (42.59, 2700, 4714, 0.88, 0),   # hold (year card 2024)
     (44.25, 2700, 4714, 0.88, 0),   # hold (FORBES tag dies 43.75)
     (45.09, 2700, 4714, 0.88, 0),   # hold (2024 year card ends 45.09)
     (45.6, 1800, 5200, 0.44, 0),    # L8 bottom cluster (slot 1 free below the papers)
     (47.5, 1820, 5200, 0.44, 0),    # tiny cx drift (FIVE CHILDREN paper 47.10)
     (49.5, 1800, 5200, 0.44, 0),    # drift back (DELPHINE paper 49.41)
     (51.0, 1820, 5200, 0.44, 0),    # tiny cx drift (NO SUCCESSOR tag 50.90)
     (52.04, 1800, 5200, 0.44, 0),   # hold (L8 end)
     (52.39, 1800, 5200, 0.44, 0),   # pre-snap hold
     (52.44, 1200, 1224, 0.85, 0),   # arnault2c punch ("One") — snap, hub returns
     (53.0, 1200, 1224, 0.86, 0),    # hold
     (54.9, 1200, 1224, 0.86, 0),    # hold (CTA_T 54.9)
     (56.5, 1800, 3200, 0.30, 0),    # pull-back to full board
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
# Every t0 is an exact word start in voice/words.json.
# Tag 9 ("NO SUCCESSOR NAMED") is anchored to arnault3 with dx=-150: at
# the L8 cluster (cx 1800, z 0.44) the photo sits at screen x~936, so an
# unshifted tag would run off the right edge; dx=-150 centres it at ~786.
TAGS = [
        ("arnault2c", "DIOR — ONE FRANC", 0.0, "below1", 0),
        ("roubaix", "ROUBAIX — 1949", 6.05, "below1", 0),
        ("dior", "BOUSSAC — BANKRUPT", 13.44, "below1", 0),
        ("arnault1", "THE PRESS CALLED HIM…", 19.03, "below1", 0),
        ("vuitton", "LVMH IS BORN — 1987", 24.27, "below1", 0),
        ("arnault1", "ARNAULT TAKES CONTROL — 1989", 27.99, "below1", 0),
        ("sephora", "SEPHORA • BULGARI • TIFFANY", 33.18, "below1", 0),
        ("arnault3", "FORBES — RICHEST PERSON IN THE WORLD", 39.75, "below1", 0),
        ("arnault3", "NO SUCCESSOR NAMED", 50.90, "below1", -150),
        ("arnault2c", "FULL STORY ON THE CHANNEL", 52.44, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row (y=1320)
# + vertical chains down each column (each photo linked to the one above
# it) + one cross-link at Row D. A rope's t0 is the later of the two photos
# it joins. Endpoints sit on photo rect edges (border 14) so the audit's
# near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1550, 650), (2100, 650), 0.0, 1.2),       # arnault2c -> dior (above the 1 FRANC paper)
    ((1200, 1302), (1200, 1320), 0.0, 1.2),     # arnault2c -> rail
    ((900, 1320), (900, 1624), 4.80, 1.2),      # rail -> roubaix
    ((2700, 1320), (2700, 1700), 19.03, 1.2),   # rail -> arnault1
    ((900, 2176), (900, 2515), 24.27, 1.2),     # roubaix -> vuitton
    ((2700, 2100), (2700, 2500), 24.97, 1.2),   # arnault1 -> moet
    ((900, 2885), (900, 3312), 31.32, 1.2),     # vuitton -> sephora (draws at L6 start)
    ((2700, 2900), (2700, 3287), 31.32, 1.2),   # moet -> bulgari (draws at L6 start)
    ((900, 3688), (900, 3967), 31.32, 1.2),     # sephora -> tiffany (draws at L6 start)
    ((2700, 3713), (2700, 4100), 39.75, 1.2),   # bulgari -> arnault3
    ((1150, 4300), (2400, 4300), 44.83, 1.2),   # cross-link Row D
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 800), 300, 350, 0.73, 0.5),    # arnault2c (the buyer)
    ((900, 1900), 220, 240, 6.05, 0.5),    # roubaix (birthplace)
    ((2400, 800), 260, 200, 16.48, 0.5),   # dior (the house he kept)
    ((2700, 1900), 260, 200, 19.77, 0.5),  # arnault1 (the wolf)
    ((900, 2700), 220, 180, 24.27, 0.5),   # vuitton
    ((2700, 2700), 260, 180, 24.97, 0.5),  # moet
    ((900, 3500), 220, 180, 33.18, 0.5),   # sephora
    ((2700, 3500), 220, 200, 33.84, 0.5),  # bulgari
    ((900, 4300), 220, 300, 34.75, 0.5),   # tiffany
    ((2700, 4300), 260, 200, 39.75, 0.5),  # arnault3 (richest person)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. One per spoken year, ~2.5s each. Spoken words:
# "forty-nine" 5.40, "eighty-four" 11.30, "eighty-seven" 23.58,
# "eighty-nine" 27.99, "twenty-one" 35.98, "twenty-three" 39.08,
# "twenty-four" 42.59. Figures stay DATED (2023/2024) on screen.
YEAR_CARDS = [(5.40, 7.90, "1949"), (11.30, 13.80, "1984"),
              (23.58, 26.08, "1987"), (27.99, 30.49, "1989"),
              (35.98, 38.48, "2021"), (39.08, 41.58, "2023"),
              (42.59, 45.09, "2024")]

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
    # either photo column). Long lines are split across two lines at 36pt
    # (Courier Prime Bold 36pt ≈ 43px/char; 900w paper fits ~19 chars/line
    # inside the 36*R margin); FORBES/$233B use 34pt for margin.
    add(make_paper([('1 FRANC', 36)], 400, 200), 1800, 1700, 0, 0.0, "make_paper", 400, 200)
    add(make_paper([('BOUSSAC', 36), ('SAINT-FRÈRES', 36)], 700, 260), 1800, 2350, 0, 13.44, "make_paper", 700, 260)
    add(make_paper([('9,000 JOBS CUT', 36)], 700, 200), 1800, 3150, 0, 17.53, "make_paper", 700, 200)
    add(make_paper([('FORBES No. 1 — 2023', 34)], 700, 200), 1800, 3850, 0, 39.75, "make_paper", 700, 200)
    add(make_paper([('$233 BILLION — 2024', 34)], 700, 200), 1800, 4150, 0, 43.49, "make_paper", 700, 200)
    add(make_paper([('$15.8 BILLION', 36), ('TIFFANY — 2021', 36)], 700, 260), 1800, 4850, 0, 36.64, "make_paper", 700, 260)
    add(make_paper([('FIVE CHILDREN', 36), ('ALL IN THE BUSINESS', 34)], 700, 260), 1800, 5150, 0, 47.10, "make_paper", 700, 260)
    add(make_paper([('DELPHINE ARNAULT', 36), ('CEO, DIOR COUTURE', 36)], 700, 260), 1800, 5650, 0, 49.41, "make_paper", 700, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["arnault2c"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["arnault2c"]["h"])
    add(make_card(IMG["dior"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["dior"]["h"])
    add(make_card(IMG["roubaix"], 500), 900, 1900, -2, 4.80, "make_card", 500, PHOTO["roubaix"]["h"])
    add(make_card(IMG["arnault1"], 600), 2700, 1900, 2, 17.53, "make_card", 600, PHOTO["arnault1"]["h"])
    add(make_card(IMG["vuitton"], 500), 900, 2700, -2, 23.14, "make_card", 500, PHOTO["vuitton"]["h"])
    add(make_card(IMG["moet"], 600), 2700, 2700, 2, 23.14, "make_card", 600, PHOTO["moet"]["h"])
    add(make_card(IMG["sephora"], 500), 900, 3500, -2, 31.32, "make_card", 500, PHOTO["sephora"]["h"])
    add(make_card(IMG["bulgari"], 500), 2700, 3500, 2, 31.32, "make_card", 500, PHOTO["bulgari"]["h"])
    add(make_card(IMG["tiffany"], 500), 900, 4300, -2, 31.32, "make_card", 500, PHOTO["tiffany"]["h"])
    add(make_card(IMG["arnault3"], 600), 2700, 4300, 2, 38.73, "make_card", 600, PHOTO["arnault3"]["h"])
    # ONE verdict stamp, on a portrait, never a body. Persists.
    # WOLF IN CASHMERE on arnault1 — the press nickname, attributed.
    return [(make_stamp("WOLF IN CASHMERE"), (2700, 1900), -12, 19.77, None)]

SHAKE_TIMES = (19.77,)  # stamp slam: WOLF IN CASHMERE; shake 0.35 s, RGB split 0.2 s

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
