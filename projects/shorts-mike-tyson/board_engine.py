"""Mike Tyson — SHORT (vertical 9:16, #36). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Boudica vertical short engine
(projects/shorts-boudica/board_engine.py), itself forked from Qin Shi
Huang / Frank Abagnale / Troy / Lincoln. ONE continuous camera over one
3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, red stamps, YEAR_CARD, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/mike-tyson-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.98s, film DUR 58.0s = 1,740 frames.
12 photos, each once; no background map. The Feb 1986 Tyson portrait is
the HUB (1400w, cropped to landscape). Eight YEAR_CARDs (1985, 1986 x2,
1990, 1992, 1997, 2003, 2005). Two red stamps: "91 SECONDS" (Spinks, L5)
and "42-1" (Tokyo underdog, L6). NO KILLED stamps — nobody is killed.

HARD FLAGS (BEAT-NOTES.md): the 1992 conviction is presented as a court
record; Tyson maintains his innocence; the complainant is NOT named or
pictured, ever; do NOT label any specific prison facility (generic prison
exterior photo, tagged only "PRISON"). No sexual detail. No free footage
(none planned — build without footage). Never a film/TV still or poster,
never a fake photo of a real person, never a photo standing in for the
wrong year/place/fight. The Spinks photo is Tyson celebrating with the
belts after the KO (Richard Drew, PD) — no body on the floor. The
Douglas photo is a modern podium portrait (2020-era), tagged as such by
context, never passed off as 1990. The D'Amato photo is a small 1959 AP
portrait (291px) — used at 500w, soft is expected.

ADAPTATION NOTES (machinery kept from the Boudica engine):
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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub +
    vertical chains down each column (each photo linked to the one above
    it) + cross-links at Rows A and C + diagonal links to the closing
    stadium photo. Every rope draws progressively on its photo's narration
    beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Full-board reveal: z=0.30, centre
    (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: "91 SECONDS" (Spinks, 26.15) and "42-1" (Tokyo, 31.03), both
    on FIGHT photos, never bodies. Each stamp's t0 must also appear in
    SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person, any naming or
picturing of the 1992 complainant, any label naming a specific prison
facility, any sexual detail, any "retaliation" claim about the Holyfield
bites. Tags type at 22 chars/s. No child, no blood close-up, no bodies,
no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    tyson86="tyson86.jpg", damato="damato.jpg",
    brownsville="brownsville.jpg", berbick="berbick.jpg",
    spinks="spinks.jpg", tokyo="tokyo.jpg",
    douglas="douglas.png", prison="prison.jpg",
    holyfield="holyfield.jpg", tyson2019="tyson2019.jpg",
    jakepaul="jakepaul.jpg",
    stadium="stadium.jpg").items()}
# Crops (briefed): tyson86 cropped to landscape (0,20,952,850) — tight
# 1986 headshot, face fully kept (hair top to chin); douglas cropped to
# (0,0,929,750) — drops the podium "NEWS!" banner, keeps head + shoulders.
# Every other photo used full-frame as gathered. PHOTO heights below are
# computed from the real (cropped) image aspect so audit and draw agree.
# damato is a small 1959 AP portrait (291x388) — used at 500w, softness
# expected. holyfield is a tight headshot portrait — used at 500w full
# frame (h=750). spinks is Tyson celebrating with the belts after the KO
# (Richard Drew, PD) — no body on the floor. douglas is a modern podium
# portrait, never passed off as 1990. prison is a GENERIC prison exterior
# (Behnam oskar, CC BY-SA 4.0) — no facility is named anywhere.
CROPS = {"tyson86": (0, 20, 952, 850), "douglas": (0, 0, 929, 750)}

W, H, FPS = 1080, 1920, 30
DUR = 58.0  # 1,740 frames; voice 55.98 + 2.02 tail (film 58.0s)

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
CTA_TITLE = "MIKE TYSON"   # red serif title
CTA_SUB1 = "THE YOUNGEST CHAMPION EVER"  # mono (<=1000px at 40px mono)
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
# (MAP_KEY None — bare board, Theranos precedent). The tyson86 portrait
# is the HUB photo CARD (1400w at (1800,800)); damato/berbick are Row A.
# Layout: tyson86 hub y~800 (1400w, cropped landscape); two columns
# x=900 / x=2700, rows A-E y 1950-5150; closing stadium photo at
# (1800,5950). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("tyson86", 1800, 800, 1400),
    ("damato", 900, 1950, 500), ("berbick", 2700, 1950, 580),
    ("brownsville", 900, 2750, 600), ("spinks", 2700, 2750, 600),
    ("tokyo", 900, 3550, 600), ("douglas", 2700, 3550, 550),
    ("prison", 900, 4350, 600), ("holyfield", 2700, 4350, 500),
    ("tyson2019", 900, 5150, 550), ("jakepaul", 2700, 5150, 550),
    ("stadium", 1800, 5950, 600),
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
# while the camera is still on the photo. Cluster holds z=0.55, cx=1560
# (Row A + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the tyson86 hub + hook z~0.70; glide down the board;
# punch-in z 0.85-0.87 on each named photo ON its trigger word, photo
# centre at screen y=600, cy = cy_photo + 360/z; L3 hub re-punch is a
# 0.05s SNAP (13.88->13.93, after the D'Amato tag dies) so the 1986 word
# lands on the hub; a glide here stacked hub+damato+brownsville across the
# whole frame and left caption 20 ("eighty-five and by") with no free slot.
# L8/L9 punches are 0.05s snaps (holyfield 41.97->42.02,
# tyson2019 46.18->46.23, jakepaul 51.19->51.24, stadium 52.46->52.51) so
# no 0.1s audit sample lands mid-whip. Snaps while a tag is alive are the
# Boudica precedent (map tag alive when the coin punch snapped at 7.9):
# the old tag jumps off-frame, it never glides across the frame.
K = [
     (0.0, 1800, 1314, 0.70, 0),     # opening: tyson86 hub punch (hook)
     (1.2, 1800, 1314, 0.71, 0),     # hub hold
     (2.0, 1800, 1300, 0.72, 0),     # hub drift
     (3.06, 1800, 1314, 0.70, 0),    # hub hold
     (4.0, 1800, 1314, 0.70, 0),     # hub hold before the L2 glide
     (4.94, 1560, 1454, 0.55, 0),    # glide toward Row A (L2 line start)
     (5.47, 1560, 1454, 0.55, 0),    # glide hold
     (6.5, 1560, 1440, 0.55, 0),     # glide drift
     (6.57, 1560, 1440, 0.55, 0),    # hold (snap setup)
     (6.62, 900, 3174, 0.85, 0),     # brownsville punch ("Brownsville", snap)
     (7.2, 900, 3174, 0.86, 0),      # brownsville hold
     (8.90, 900, 3174, 0.86, 0),     # brownsville hold (snap setup)
     (8.95, 900, 2364, 0.87, 0),    # damato punch ("Cus", snap)
     (9.5, 900, 2364, 0.88, 0),     # damato hold
     (10.5, 900, 2300, 0.88, 0),    # damato push-in
     (11.5, 900, 2440, 0.84, 0),    # damato pull-back
     (12.25, 900, 2364, 0.87, 0),   # damato hold (L3 line start)
     (12.95, 900, 2364, 0.87, 0),   # damato hold (tag dies 12.95)
     (13.88, 900, 2364, 0.87, 0),    # damato hold (snap setup)
     (13.93, 1800, 1314, 0.70, 0),   # hub re-punch ("eighty-six", snap — a glide here leaves caption 20 with no free slot)
     (14.5, 1800, 1314, 0.71, 0),    # hub hold
     (15.5, 1800, 1300, 0.72, 0),    # hub drift
     (16.5, 1800, 1314, 0.70, 0),    # hub hold
     (17.0, 1800, 1300, 0.71, 0),    # hub drift
     (17.99, 1800, 1314, 0.70, 0),   # hub hold (L4 line start)
     (18.5, 1800, 1300, 0.71, 0),    # hub drift
     (19.0, 1800, 1314, 0.70, 0),    # hub hold (tag dies 19.00)
     (19.85, 1800, 1314, 0.70, 0),   # hub hold (snap setup)
     (19.90, 2700, 2374, 0.85, 0),   # berbick punch ("Berbick", snap)
     (20.5, 2700, 2374, 0.86, 0),    # berbick hold
     (21.5, 2700, 2300, 0.88, 0),    # berbick push-in
     (22.5, 2700, 2440, 0.84, 0),    # berbick pull-back
     (23.5, 2700, 2374, 0.85, 0),    # berbick hold
     (24.18, 2700, 2374, 0.85, 0),   # berbick hold (L5 line start)
     (25.59, 2700, 2374, 0.85, 0),   # berbick hold (snap setup)
     (25.64, 2700, 3174, 0.85, 0),   # spinks punch ("Spinks", snap)
     (26.3, 2700, 3174, 0.86, 0),    # spinks hold (stamp 26.15)
     (27.5, 2700, 3160, 0.86, 0),    # spinks drift
     (28.81, 2700, 3174, 0.85, 0),   # spinks hold (L6 line start)
     (29.64, 2700, 3174, 0.85, 0),   # spinks hold (tag dies 29.64)
     (30.09, 2700, 3174, 0.85, 0),   # spinks hold (snap setup)
     (30.14, 900, 3974, 0.85, 0),    # tokyo punch ("Tokyo", snap)
     (30.8, 900, 3974, 0.86, 0),     # tokyo hold
     (32.78, 900, 3974, 0.86, 0),    # tokyo hold (snap setup)
     (32.83, 2700, 3974, 0.85, 0),   # douglas punch ("Douglas", snap)
     (33.5, 2700, 3974, 0.86, 0),    # douglas hold
     (34.5, 2700, 3960, 0.86, 0),    # douglas drift
     (35.21, 2700, 3974, 0.85, 0),   # douglas hold (L7 line start)
     (36.28, 2700, 3974, 0.85, 0),   # douglas hold (snap setup)
     (36.33, 900, 4774, 0.85, 0),    # prison punch ("convicted", snap)
     (37.0, 900, 4774, 0.86, 0),     # prison hold
     (38.5, 900, 4760, 0.86, 0),     # prison drift
     (39.5, 900, 4774, 0.85, 0),     # prison hold
     (40.19, 900, 4774, 0.85, 0),    # prison hold (L8 line start)
     (41.97, 900, 4774, 0.85, 0),    # prison hold (snap setup)
     (42.02, 2700, 4764, 0.87, 0),   # holyfield punch ("Evander", snap)
     (42.7, 2700, 4764, 0.88, 0),    # holyfield hold
     (43.8, 2700, 4760, 0.86, 0),    # holyfield drift (1997 card 43.37)
     (44.85, 2700, 4764, 0.87, 0),   # holyfield hold (2003 card 44.85)
     (45.5, 2700, 4760, 0.86, 0),    # holyfield drift
     (46.18, 2700, 4764, 0.87, 0),   # holyfield hold (snap setup)
     (46.23, 900, 5574, 0.85, 0),    # tyson2019 punch ("bankruptcy", snap)
     (47.0, 900, 5574, 0.86, 0),     # tyson2019 hold
     (48.0, 900, 5560, 0.86, 0),     # tyson2019 drift
     (49.05, 900, 5574, 0.85, 0),    # tyson2019 hold (L9 line start)
     (50.0, 900, 5560, 0.86, 0),     # tyson2019 drift (2005 card 49.77)
     (51.19, 900, 5574, 0.85, 0),    # tyson2019 hold (snap setup)
     (51.24, 2700, 5574, 0.85, 0),   # jakepaul punch ("fifty-eight", snap)
     (51.9, 2700, 5574, 0.86, 0),    # jakepaul hold
     (52.46, 2700, 5574, 0.85, 0),   # jakepaul hold (snap setup)
     (52.51, 1800, 6374, 0.85, 0),   # stadium punch ("ring", snap)
     (53.2, 1800, 6374, 0.86, 0),    # stadium hold
     (53.9, 1800, 6374, 0.86, 0),    # hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board
     (58.0, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. below2 tags:
# "SECOND-ROUND STOPPAGE" (vs "TREVOR BERBICK", alive until 23.90),
# "42-1 UNDERDOG" (vs "TOKYO · 1990", alive until 34.14), "3 YEARS OF 6"
# (vs "CONVICTED 1992", alive until 40.33), "$23 MILLION IN DEBT" (vs
# "BANKRUPT 2003", alive until 50.23).
TAGS = [
        ("tyson86", "YOUNGEST CHAMPION EVER", 0.0, "below1", 0),
        ("brownsville", "BROWNSVILLE · BROOKLYN", 6.62, "below1", 0),
        ("damato", "CUS D'AMATO", 8.95, "below1", 0),
        ("tyson86", "27-0 · 25 KOs", 15.00, "below1", 0),
        ("berbick", "TREVOR BERBICK", 19.90, "below1", 0),
        ("berbick", "SECOND-ROUND STOPPAGE", 20.67, "below2", 0),
        ("spinks", "MICHAEL SPINKS", 25.64, "below1", 0),
        ("tokyo", "TOKYO · 1990", 30.14, "below1", 0),
        ("tokyo", "42-1 UNDERDOG", 31.03, "below2", 0),
        ("douglas", "BUSTER DOUGLAS", 32.83, "below1", 0),
        ("prison", "CONVICTED 1992", 36.33, "below1", 0),
        ("prison", "3 YEARS OF 6", 37.95, "below2", 0),
        ("holyfield", "EVANDER HOLYFIELD", 42.02, "below1", 0),
        ("tyson2019", "BANKRUPT 2003", 46.23, "below1", 0),
        ("tyson2019", "$23 MILLION IN DEBT", 47.02, "below2", 0),
        ("jakepaul", "AGE 58 · 2024", 51.24, "below1", 0),
        ("stadium", "BACK IN THE RING", 52.51, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the tyson86 hub (y=1450, x 300-3300);
# hub-and-spoke straight ropes from the tyson86 hub to every photo — the
# rail is the spoke distributor (tyson86 -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, diagonal links to
# the closing stadium photo). Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns.
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1800, 1424), (1800, 1450), 0.0, 1.2),     # tyson86 -> rail
    ((900, 1603), (900, 1450), 5.84, 1.2),      # damato -> rail
    ((2700, 1546), (2700, 1450), 17.99, 1.2),   # berbick -> rail
    ((900, 2297), (900, 2511), 5.84, 1.2),      # damato -> brownsville
    ((2700, 2354), (2700, 2532), 24.18, 1.2),   # berbick -> spinks
    ((900, 2989), (900, 3336), 28.81, 1.2),     # brownsville -> tokyo
    ((2700, 2968), (2700, 3314), 28.81, 1.2),   # spinks -> douglas
    ((900, 3764), (900, 4140), 35.21, 1.2),     # tokyo -> prison
    ((2700, 3786), (2700, 3961), 40.19, 1.2),   # douglas -> holyfield
    ((900, 4560), (900, 4792), 40.19, 1.2),     # prison -> tyson2019
    ((2700, 4739), (2700, 4794), 49.05, 1.2),   # holyfield -> jakepaul
    ((1150, 5150), (1500, 5950), 49.05, 1.2),   # tyson2019 -> stadium
    ((2450, 5150), (2100, 5950), 49.05, 1.2),   # jakepaul -> stadium
    ((1150, 1950), (2400, 1950), 17.99, 1.2),   # cross-link Row A
    ((1200, 3550), (2420, 3550), 28.81, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: tyson86 (hook), brownsville, damato, berbick, spinks,
# tokyo, douglas, prison, holyfield, stadium. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1800, 800), 650, 520, 1.02, 0.5),    # tyson86 (the champion — hook)
    ((900, 2750), 280, 180, 6.62, 0.5),    # brownsville (the neighbourhood)
    ((900, 1950), 250, 300, 8.95, 0.5),    # damato (the trainer)
    ((2700, 1950), 280, 330, 19.90, 0.5),  # berbick (the title fight)
    ((2700, 2750), 280, 180, 25.64, 0.5),  # spinks (the 91 seconds)
    ((900, 3550), 280, 180, 30.14, 0.5),   # tokyo (the upset city)
    ((2700, 3550), 260, 200, 32.83, 0.5),  # douglas (the underdog)
    ((900, 4350), 280, 180, 36.33, 0.5),   # prison (the conviction)
    ((2700, 4350), 230, 330, 42.02, 0.5),  # holyfield (the bite)
    ((1800, 5950), 280, 200, 52.51, 0.5),  # stadium (the comeback)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. Eight cards: 1985 (12.51), 1986 (13.93 AND 18.41),
# 1990 (29.10), 1992 (35.30), 1997 (43.37), 2003 (44.85), 2005 (49.77).
# Each card is 1.4s; the engine shows only the first matching card.
YEAR_CARDS = [(12.51, 13.91, "1985"), (13.93, 15.33, "1986"),
              (18.41, 19.81, "1986"), (29.10, 30.50, "1990"),
              (35.30, 36.70, "1992"), (43.37, 44.77, "1997"),
              (44.85, 46.25, "2003"), (49.77, 51.17, "2005")]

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
    add(make_paper([('PRO DEBUT · MARCH 1985', 36), ('27-0 · 25 KOs', 36)], 600, 260), 1800, 1900, 0, 11.61, "make_paper", 600, 260)
    add(make_paper([('42-1 UNDERDOG', 36), ('TOKYO DOME · 1990', 36)], 700, 260), 1800, 3000, 0, 28.81, "make_paper", 700, 260)
    add(make_paper([('$23 MILLION IN DEBT', 36), ('BANKRUPT · 2003', 36)], 700, 260), 1800, 3500, 0, 40.19, "make_paper", 700, 260)
    add(make_paper([('RETIRED · 2005', 36), ('BACK IN THE RING · 2024', 36)], 600, 260), 1800, 5500, 0, 49.05, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. Crops passed at the make_card call site.
    add(make_card(IMG["tyson86"], 1400, crop=CROPS["tyson86"]), 1800, 800, 0, 0.0, "make_card", 1400, PHOTO["tyson86"]["h"])
    add(make_card(IMG["damato"], 500), 900, 1950, -2, 5.84, "make_card", 500, PHOTO["damato"]["h"])
    add(make_card(IMG["berbick"], 580), 2700, 1950, 2, 17.99, "make_card", 580, PHOTO["berbick"]["h"])
    add(make_card(IMG["brownsville"], 600), 900, 2750, -2, 5.84, "make_card", 600, PHOTO["brownsville"]["h"])
    add(make_card(IMG["spinks"], 600), 2700, 2750, 2, 24.18, "make_card", 600, PHOTO["spinks"]["h"])
    add(make_card(IMG["tokyo"], 600), 900, 3550, -2, 28.81, "make_card", 600, PHOTO["tokyo"]["h"])
    add(make_card(IMG["douglas"], 550, crop=CROPS["douglas"]), 2700, 3550, 2, 28.81, "make_card", 550, PHOTO["douglas"]["h"])
    add(make_card(IMG["prison"], 600), 900, 4350, -2, 35.21, "make_card", 600, PHOTO["prison"]["h"])
    add(make_card(IMG["holyfield"], 500), 2700, 4350, 2, 40.19, "make_card", 500, PHOTO["holyfield"]["h"])
    add(make_card(IMG["tyson2019"], 550), 900, 5150, -2, 40.19, "make_card", 550, PHOTO["tyson2019"]["h"])
    add(make_card(IMG["jakepaul"], 550), 2700, 5150, 2, 49.05, "make_card", 550, PHOTO["jakepaul"]["h"])
    add(make_card(IMG["stadium"], 600), 1800, 5950, 0, 49.05, "make_card", 600, PHOTO["stadium"]["h"])
    # Two red stamps, both on FIGHT photos, never bodies: "91 SECONDS" on
    # the Spinks celebration photo (L5, "ninety-one" 26.15) and "42-1" on
    # the Tokyo Dome photo (L6, "forty-two" 31.03). Both persist. No
    # KILLED stamps — nobody is killed in this story.
    return [(make_stamp("91 SECONDS"), (2700, 2750), -12, 26.15, None),
            (make_stamp("42-1"), (900, 3550), -12, 31.03, None)]
SHAKE_TIMES = (26.15, 31.03)  # stamp slams: "91 SECONDS" (Spinks) / "42-1" (Tokyo); shake 0.35 s, RGB split 0.2 s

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
