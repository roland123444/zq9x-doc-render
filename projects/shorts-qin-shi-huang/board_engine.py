"""Qin Shi Huang — SHORT (vertical 9:16, #29). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Frank Abagnale vertical short engine
(projects/shorts-frank-abagnale/board_engine.py), itself forked from Troy /
Lincoln. ONE continuous camera over one 3600x6400 board world (9:16 exactly —
compact, no strips), typewriter tags, red rope network, verdict stamps,
YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/qin-shi-huang-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.28s, film DUR 57.3s = 1,719 frames.
12 photos, each once; map is a photo CARD (qin_map, hub) — no background map.
Four YEAR_CARDs (259 BC, 221 BC, 210 BC, 1974). Two stamps: FIRST EMPEROR on
the Qin map (L2) and SEALED on the tomb mound (L8). No KILLED stamps — nobody
is killed in this story; the emperor dies, he is not killed.

HARD FLAG (BEAT-NOTES.md): NO portrait of Qin Shi Huang exists — NEVER
generate one. The emperor is NEVER shown as a face: his stand-in is the
Terracotta Army, the empire map, the Wall and the tomb. Same for Li Si and
Sima Qian — no faces, ever; Li Si's picture is the coin + the seal-script
edict, Sima Qian's is a document paper ("700,000 MEN / SIMA QIAN"), never a
face. The standing Wall is mostly Ming rebuild — tag it "THE GREAT WALL",
never "QIN'S WALL, 221 BC". Mercury poisoning as the cause of death is NOT
claimed anywhere — no caption, tag or paper may state mercury killed him.
No free-footage clip exists or is specified — do not add one.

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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map hub
    + vertical chains down each column (each photo linked to the one above
    it) + cross-links at Rows A and C + diagonal links to the closing mound
    photo. Every rope draws progressively on its photo's narration beat.
    Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: FIRST EMPEROR / SEALED, never bodies. Each stamp's t0 must
    also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person (especially any
portrait of Qin Shi Huang, Li Si or Sima Qian), any claim that mercury
killed the emperor, any "QIN'S WALL, 221 BC" tag. Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    pit1_wide="pit1_wide.jpg", qin_map="qin_map.png",
    banliang_coin="banliang_coin.jpg", edict_weight="edict_weight.jpg",
    great_wall="great_wall.jpg", yellow_sea="yellow_sea.jpg",
    cinnabar="cinnabar.jpg", tomb_mound="tomb_mound.jpg",
    chariot_horse="chariot_horse.jpg", pit1_2026="pit1_2026.jpg",
    warrior_closeup="warrior_closeup.jpg",
    mound_park="mound_park.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: pit1_wide is a PORTRAIT (3168x4752) — used at 450w so
# its 675 world height fits the Row A slot; tomb_mound / mound_park are the
# two Panoramio mound views (1024x576, sylvannus, CC BY-SA 3.0) — the
# blossom-tree "Park at the Mausoleum" shots were REJECTED (no mound in
# frame). qin_map is the focused heartland-and-expansion map (2080x1693),
# NOT the Asia-wide relief map (the empire was unreadably small in it).
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.3  # 1,719 frames; voice 55.28 + 2.02 tail (film 57.3s)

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
CTA_TITLE = "QIN SHI HUANG"   # red serif title
CTA_SUB1 = "FIRST EMPEROR \u00b7 221 BC \u00b7 CLAY ARMY"  # mono (<=1000px at 40px mono)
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
# (MAP_KEY None — bare board, Theranos precedent). The Qin empire map is a
# photo CARD (qin_map, hub, 1400w at (1800,800)).
# Layout: map hub y~800 (1400w); two columns x=900 / x=2700, rows A-E
# y 1950-5150; closing mound photo at (1800,5950). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("qin_map", 1800, 800, 1400),
    ("pit1_wide", 900, 1950, 450), ("banliang_coin", 2700, 1950, 600),
    ("edict_weight", 900, 2750, 600), ("great_wall", 2700, 2750, 600),
    ("yellow_sea", 900, 3550, 600), ("cinnabar", 2700, 3550, 550),
    ("tomb_mound", 900, 4350, 600), ("chariot_horse", 2700, 4350, 600),
    ("pit1_2026", 900, 5150, 650), ("warrior_closeup", 2700, 5150, 550),
    ("mound_park", 1800, 5950, 600),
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
     (0.0, 1400, 1900, 0.70, 0),     # opening: pit1 + map area in view
     (0.49, 900, 2310, 1.00, 0),    # pit1 punch ("China") — hook photo
     (1.2, 900, 2310, 1.01, 0),     # pit1 hold
     (2.0, 900, 2300, 1.02, 0),     # pit1 drift (hook word "die" 2.61)
     (3.06, 900, 2310, 1.00, 0),    # pit1 hold ("This is Qin Shi Huang")
     (4.0, 900, 2310, 1.00, 0),     # pit1 hold before the L2 glide
     (4.94, 1580, 1454, 0.55, 0),   # map glide (L2 line start)
     (5.47, 1580, 1454, 0.55, 0),   # map hold (259 BC year card)
     (6.5, 1580, 1440, 0.56, 0),    # map drift
     (8.26, 1580, 1454, 0.55, 0),   # map hold (221 BC year card at 8.48)
     (9.9, 1580, 1440, 0.56, 0),    # map drift
     (11.52, 900, 2350, 0.55, 0),  # L3 cluster (Rows A+B)
     (12.95, 900, 3173, 0.85, 0),   # edict punch ("writing")
     (13.5, 900, 3173, 0.86, 0),    # edict hold
     (13.75, 900, 3173, 0.86, 0),   # edict hold (snap setup)
     (13.8, 2700, 2373, 0.85, 0),   # coin punch ("coin", 0.05s snap)
     (14.4, 2700, 2373, 0.86, 0),   # coin hold
     (14.92, 2700, 2373, 0.86, 0),  # coin hold (snap setup)
     (14.97, 900, 3173, 0.85, 0),   # edict re-punch ("weights", snap)
     (15.6, 900, 3173, 0.86, 0),    # edict hold
     (16.98, 900, 3173, 0.86, 0),   # edict hold (snap setup)
     (17.03, 2700, 3173, 0.85, 0),  # wall punch ("Great", snap)
     (17.6, 2700, 3173, 0.86, 0),   # wall hold
     (18.02, 900, 3150, 0.55, 0),  # L4 cluster glide (Rows B+C)
     (19.0, 900, 3150, 0.56, 0),   # drift
     (20.5, 900, 3150, 0.55, 0),   # hold
     (21.08, 900, 3973, 0.85, 0),   # sea punch ("ships")
     (21.7, 900, 3973, 0.86, 0),    # sea hold
     (23.07, 900, 3973, 0.85, 0),   # sea hold (L5 start)
     (24.0, 900, 3960, 0.86, 0),    # sea drift
     (26.0, 900, 3973, 0.85, 0),    # sea hold
     (27.17, 2700, 3973, 0.85, 0),  # cinnabar punch ("mercury")
     (27.8, 2700, 3973, 0.86, 0),   # cinnabar hold
     (29.10, 900, 3950, 0.55, 0),  # L6 cluster glide (Rows C+D)
     (30.48, 900, 4750, 0.90, 0),   # mound punch ("died")
     (31.1, 900, 4750, 0.91, 0),    # mound hold
     (33.02, 900, 4750, 0.90, 0),   # mound hold ("hid the death")
     (34.0, 900, 4740, 0.91, 0),    # mound drift
     (35.22, 900, 4750, 0.90, 0),   # mound hold (L7 start)
     (37.0, 900, 4750, 0.91, 0),    # mound drift
     (38.5, 1800, 4350, 0.55, 0),   # glide toward chariot
     (39.16, 2700, 4773, 0.85, 0),  # chariot punch ("mercury")
     (39.8, 2700, 4773, 0.86, 0),   # chariot hold
     (41.23, 900, 4750, 0.55, 0),  # L8 cluster glide (SEALED stamp 41.31)
     (42.5, 900, 4750, 0.56, 0),   # drift (1974 year card at 43.33)
     (44.0, 900, 4750, 0.55, 0),   # hold
     (45.57, 900, 5573, 0.85, 0),   # pit1_2026 punch ("found")
     (46.2, 900, 5573, 0.86, 0),    # pit1_2026 hold
     (46.58, 900, 5573, 0.86, 0),   # hold (snap setup)
     (46.63, 2700, 5573, 0.85, 0),  # warrior punch ("soldiers", snap)
     (47.3, 2700, 5573, 0.86, 0),   # warrior hold
     (48.5, 2700, 5560, 0.87, 0),   # warrior drift
     (49.48, 2700, 5560, 0.87, 0),  # L9: hold the warrior (clay army beat)
     (51.0, 2700, 5540, 0.88, 0),   # warrior drift
     (51.95, 1800, 6373, 0.85, 0),  # mound_park punch ("tomb")
     (52.6, 1800, 6373, 0.86, 0),   # mound_park hold
     (53.3, 1800, 6373, 0.86, 0),   # hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),   # pull-back to full board
     (57.3, 1800, 3200, 0.30, 0),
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
        ("pit1_wide", "HE CONQUERED CHINA", 0.0, "below1", 0),
        ("pit1_wide", "QIN SHI HUANG", 3.73, "below2", 0),
        ("qin_map", "BORN 259 BC \u00b7 KING OF QIN", 5.26, "below1", 0),
        ("qin_map", "FIRST EMPEROR \u00b7 221 BC", 8.26, "below2", 0),
        ("edict_weight", "ONE WRITING \u00b7 ONE COIN \u00b7 ONE WEIGHT", 12.95, "below1", 0),
        ("great_wall", "THE FIRST GREAT WALL", 17.03, "below1", 0),
        ("yellow_sea", "THE ELIXIR OF LIFE", 21.75, "below1", 0),
        ("yellow_sea", "THE SHIPS NEVER CAME BACK", 23.13, "below2", 0),
        ("cinnabar", "MERCURY", 27.17, "below1", 0),
        ("tomb_mound", "DIED 210 BC \u00b7 AGED 49", 30.48, "below1", 0),
        ("tomb_mound", "HID THE DEATH", 33.02, "below2", 0),
        ("tomb_mound", "700,000 MEN \u2014 SIMA QIAN", 35.22, "below1", 0),
        ("chariot_horse", "RIVERS OF MERCURY", 39.16, "below1", 0),
        ("pit1_2026", "FOUND 1974", 45.57, "below1", 0),
        ("warrior_closeup", "8,000 CLAY SOLDIERS", 46.63, "below1", 0),
        ("mound_park", "A TOMB STILL SEALED TODAY", 51.95, "below1", 0),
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
    ((1800, 1370), (1800, 1450), 0.0, 1.2),     # qin_map -> rail
    ((900, 1612), (900, 1450), 0.0, 1.2),       # pit1_wide -> rail
    ((2700, 1750), (2700, 1450), 11.52, 1.2),   # banliang_coin -> rail
    ((900, 2287), (900, 2592), 11.52, 1.2),     # pit1_wide -> edict_weight
    ((2700, 2150), (2700, 2550), 11.52, 1.2),   # banliang_coin -> great_wall
    ((900, 2908), (900, 3410), 18.02, 1.2),     # edict_weight -> yellow_sea
    ((2700, 2950), (2700, 3356), 18.02, 1.2),   # great_wall -> cinnabar
    ((900, 3690), (900, 4181), 29.10, 1.2),     # yellow_sea -> tomb_mound
    ((2700, 3744), (2700, 4150), 35.22, 1.2),   # cinnabar -> chariot_horse
    ((900, 4519), (900, 4967), 41.23, 1.2),     # tomb_mound -> pit1_2026
    ((2700, 4550), (2700, 4944), 41.23, 1.2),   # chariot_horse -> warrior_closeup
    ((1225, 5150), (1500, 5950), 49.48, 1.2),   # pit1_2026 -> mound_park
    ((2425, 5150), (2100, 5950), 49.48, 1.2),   # warrior_closeup -> mound_park
    ((1125, 1950), (2400, 1950), 11.52, 1.2),   # cross-link Row A
    ((1200, 3550), (2425, 3550), 18.02, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: pit1_wide (hook), qin_map, great_wall, yellow_sea, cinnabar,
# tomb_mound, chariot_horse, pit1_2026. Each draws on its narration beat
# (t0 = the naming word start).
ELLS = [
    ((900, 1950), 220, 300, 0.49, 0.5),    # pit1_wide (the army — hook)
    ((1800, 800), 400, 350, 4.94, 0.5),    # qin_map (the empire)
    ((2700, 2750), 260, 170, 17.03, 0.5),  # great_wall (the wall)
    ((900, 3550), 260, 140, 21.08, 0.5),   # yellow_sea (the ships)
    ((2700, 3550), 240, 170, 27.17, 0.5),  # cinnabar (the mercury)
    ((900, 4350), 260, 150, 30.48, 0.5),   # tomb_mound (the death)
    ((2700, 4350), 260, 170, 39.16, 0.5),  # chariot_horse (the tomb)
    ((900, 5150), 280, 160, 45.57, 0.5),   # pit1_2026 (the discovery)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "259 BC" at L2 (spoken "fifty-nine" 5.47), "221 BC" at L2
# (spoken "twenty-one" 8.48), "210 BC" at L6 (spoken "ten" 29.47),
# "1974" at L8 (spoken "seventy-four" 43.33). All cards are 1.4s each —
# the engine shows only the first matching card.
YEAR_CARDS = [(5.47, 6.87, "259 BC"), (8.48, 9.88, "221 BC"), (29.47, 30.87, "210 BC"), (43.33, 44.73, "1974")]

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
    # either photo column). P4 sits at y=3500 (not 3950) so the 1974 year
    # card never meets it during the L8 cluster framing.
    add(make_paper([('KING OF QIN', 36), ('AGE 13', 36)], 600, 260), 1800, 1750, 0, 4.94, "make_paper", 600, 260)
    add(make_paper([('36 COMMANDERIES', 36)], 600, 200), 1800, 2450, 0, 11.52, "make_paper", 600, 200)
    add(make_paper([('POTIONS', 36), ('LACED WITH MERCURY', 36)], 700, 260), 1800, 3000, 0, 23.07, "make_paper", 700, 260)
    add(make_paper([('700,000 MEN', 36), ('SIMA QIAN', 36)], 700, 260), 1800, 3500, 0, 35.22, "make_paper", 700, 260)
    add(make_paper([('NEVER OPENED', 36), ('MOUNT LI', 36)], 600, 260), 1800, 5500, 0, 41.23, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["qin_map"], 1400), 1800, 800, 0, 0.0, "make_card", 1400, PHOTO["qin_map"]["h"])
    add(make_card(IMG["pit1_wide"], 450), 900, 1950, -2, 0.0, "make_card", 450, PHOTO["pit1_wide"]["h"])
    add(make_card(IMG["banliang_coin"], 600), 2700, 1950, 2, 11.52, "make_card", 600, PHOTO["banliang_coin"]["h"])
    add(make_card(IMG["edict_weight"], 600), 900, 2750, -2, 11.52, "make_card", 600, PHOTO["edict_weight"]["h"])
    add(make_card(IMG["great_wall"], 600), 2700, 2750, 2, 11.52, "make_card", 600, PHOTO["great_wall"]["h"])
    add(make_card(IMG["yellow_sea"], 600), 900, 3550, -2, 18.02, "make_card", 600, PHOTO["yellow_sea"]["h"])
    add(make_card(IMG["cinnabar"], 550), 2700, 3550, 2, 23.07, "make_card", 550, PHOTO["cinnabar"]["h"])
    add(make_card(IMG["tomb_mound"], 600), 900, 4350, -2, 29.10, "make_card", 600, PHOTO["tomb_mound"]["h"])
    add(make_card(IMG["chariot_horse"], 600), 2700, 4350, 2, 35.22, "make_card", 600, PHOTO["chariot_horse"]["h"])
    add(make_card(IMG["pit1_2026"], 650), 900, 5150, -2, 41.23, "make_card", 650, PHOTO["pit1_2026"]["h"])
    add(make_card(IMG["warrior_closeup"], 550), 2700, 5150, 2, 41.23, "make_card", 550, PHOTO["warrior_closeup"]["h"])
    add(make_card(IMG["mound_park"], 600), 1800, 5950, 0, 49.48, "make_card", 600, PHOTO["mound_park"]["h"])
    # Two stamps: FIRST EMPEROR on the Qin map (L2, "first" 10.38) and
    # SEALED on the tomb mound (L8, "tomb" 41.31). Both persist. Never on
    # bodies — and there is no KILLED stamp: nobody is killed in this story.
    return [(make_stamp("FIRST EMPEROR"), (1800, 800), -12, 10.38, None),
            (make_stamp("SEALED"), (900, 4350), -12, 41.31, None)]

SHAKE_TIMES = (10.38, 41.31)  # stamp slams: FIRST EMPEROR (map) + SEALED (tomb mound); shake 0.35 s, RGB split 0.2 s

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
