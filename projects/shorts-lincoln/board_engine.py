"""Lincoln — SHORT (vertical 9:16 pilot). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Jack the Ripper vertical short engine
(projects/shorts-ripper-s1/board_engine.py), itself forked from the Jack the
Ripper LONG's board_engine.py (projects/jack-doc). ONE continuous camera over
one 3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, KILLED stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code — deleted, not left dead. BGR frames,
CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/LINCOLN-PILOT-BRIEF.md
(2026-12-05). Voice 55.85s, film DUR 57.9s = 1,737 frames. 14 photos, each
once; dc_map_1865 is the feathered background map, not a card. Two YEAR_CARDs
(1864 at L2, 1865 at L5), two stamps (KILLED on fords_theatre, HANGED on
hanging_1865). NO address anywhere on screen; John Surratt never appears.

ADAPTATION NOTES (machinery kept from the Ripper vertical engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg converts the map with .convert("L").
    Red marks/pins/strings/stamps and the cream paper stay — red is
    annotation, not a photo.
 3. On-screen photo width = wworld * z — the long's card_M scales image px
    by 1/R into world units, then world_M scales by z. (The pilot brief's
    "wworld*R*z" overstates this 2x and is NOT used — found while building
    the Ripper short; every punch-in zoom here uses the true formula.)
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre (or map centre); the tag box is computed
    from the CURRENT camera at draw time (slot below1/below2/above, photo
    screen half-height + 20/80px). Type at 22 chars/s, fade at t0+3.5.
    Font Courier Prime Bold 38. A tag box counts only when ENTIRELY
    off-frame (strict rule) — loose margins hid off-frame collisions.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + cross-links. Every rope draws progressively on its photo's beat.
    Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: KILLED on PLACE photos only, never bodies. Each stamp's t0
    must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page. Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    booth="booth.jpg", lincoln_1865="lincoln_1865.jpg",
    us_map_1864="us_map_1864.jpg", mary_surratt="mary_surratt.jpg",
    surratt_house="surratt_house.jpg", campbell_hospital="campbell_hospital.jpg",
    appomattox="appomattox.jpg", seward="seward.jpg", johnson="johnson.jpg",
    powell="powell.jpg", atzerodt="atzerodt.jpg", fords_theatre="fords_theatre.jpg",
    hanging_1865="hanging_1865.jpg", herold="herold.jpg",
    dc_map_1865="dc_map_1865.jpg").items()}
# Crops (briefed): surratt_house tight on the upper floors (modern van /
# shopfront / AC units at the bottom are OUT); hanging_1865 tight on the
# gallows + wall-top soldiers (empty sky / foreground OUT). PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {"surratt_house": (880, 120, 1900, 1420),
         "hanging_1865": (1000, 600, 2300, 1950)}

W, H, FPS = 1080, 1920, 30
DUR = 57.9  # 1,737 frames; voice 55.85 + 2.05 tail (brief: film 57.9s)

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
CTA_TITLE = "LINCOLN"   # red serif title
CTA_SUB1 = "THE KIDNAPPING PLOT THAT TURNED INTO MURDER"  # the long's title, mono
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
# Layout (brief): hub row y~800 — booth (700w) at (1200,800), lincoln_1865
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# dc_map_1865 is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is Booth, not the map). World heights h
# are measured from the real (cropped where CROPS applies) image aspect.
LAYOUT = [
    ("booth", 1200, 800, 700), ("lincoln_1865", 2400, 800, 600),
    ("us_map_1864", 900, 1900, 600), ("mary_surratt", 2700, 1900, 450),
    ("surratt_house", 900, 2700, 600), ("campbell_hospital", 2700, 2700, 600),
    ("appomattox", 900, 3500, 600), ("seward", 2700, 3500, 500),
    ("johnson", 900, 4300, 500), ("powell", 2700, 4300, 500),
    ("atzerodt", 900, 5100, 500), ("fords_theatre", 2700, 5100, 600),
    ("hanging_1865", 900, 5900, 650), ("herold", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: dc_map_1865 (3000x2465, aspect 1.217) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1600*2465/3000
# = 1315. Board px, NOT R-multiplied: a map of world width 1600 occupies
# 1600 board px. Covers x 1000-2600, y 235-1550 (centre (1800, 892)) — behind
# the Booth+Lincoln hub row, ending above Row A.
MAP_KEY = "dc_map_1865"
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
    # Map hub background (dc_map_1865, feathered behind the top area).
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
# in frame); a short hold key follows each fast L3 punch so the tag types
# while the camera is still on the photo. Cluster holds z=0.44, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera (brief: start on the Booth+Lincoln top row + hook z~0.55; glide down;
# punch-in z 0.85-1.0 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.43 for both columns to fit fully in frame at 1080 wide —
# the brief's 0.5-0.6 applies to single-column holds); pull-back to full
# board z=0.30 completes at 55.5 (CTA text appears at CTA_T over the settling
# board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips (noted in PROOF-REPORT): L7 "Lincoln" (35.32) is NOT
# re-punched — a whip to the top row and back inside 0.65s would break the
# glide; Lincoln was punched at its L1 naming. L9 Mary (50.16) / Powell
# (51.27) / Atzerodt (53.19) are NOT re-punched — punched at first naming;
# L9 punches hanging (49.51) then herold (52.14), then the Row E/F cluster.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: Booth+Lincoln top row + hook
     (0.50, 1200, 1224, 0.85, 0),    # booth punch (Booth)
     (1.1, 1200, 1224, 0.86, 0),     # booth hold
     (1.97, 2400, 1224, 0.85, 0),    # lincoln punch (Lincoln)
     (2.6, 2400, 1224, 0.86, 0),     # lincoln hold
     (4.32, 1650, 1000, 0.50, 0),    # L2 pull-back to top row (z 0.50: booth+lincoln+us_map all fully in frame)
     (6.9, 1800, 1500, 0.60, 0),     # middle glide down (keeps a free caption band in L2/L3)
     (8.37, 900, 2309, 0.88, 0),     # us_map punch (Richmond)
     (9.0, 900, 2309, 0.89, 0),      # us_map hold
     (11.0, 900, 2302, 0.89, 0),     # us_map drift (L3 ransom beat)
     (14.61, 1800, 2100, 0.60, 0),   # L4 glide toward mary/house
     (14.94, 2700, 2267, 0.98, 0),   # mary punch (Mary)
     (17.01, 900, 3109, 0.88, 0),    # surratt_house punch (laid — plan in the house)
     (17.7, 900, 3109, 0.89, 0),     # house hold
     (19.9, 1800, 2900, 0.60, 0),    # L5 glide toward campbell
     (23.07, 2700, 3109, 0.88, 0),   # campbell punch (road)
     (23.9, 2700, 3109, 0.89, 0),    # campbell hold
     (25.91, 1800, 3400, 0.55, 0),   # L6 glide toward appomattox
     (28.72, 900, 3909, 0.88, 0),    # appomattox punch (Appomattox)
     (29.5, 900, 3909, 0.89, 0),     # appomattox hold
     (31.63, 1800, 4200, 0.43, 0),   # L7 cluster Rows C/D (cy 4200: Row A/B centres off-frame at the top)
     (34.0, 1800, 4180, 0.44, 0),    # L7 drift
     (35.97, 2700, 4700, 0.90, 0),   # powell punch (Powell)
     (36.51, 2700, 3909, 0.88, 0),   # seward punch (Seward)
     (37.21, 900, 5500, 0.90, 0),    # atzerodt punch (Atzerodt)
     (37.86, 900, 4700, 0.90, 0),    # johnson punch (Johnson)
     (38.6, 900, 4700, 0.91, 0),     # johnson hold
     (39.6, 2700, 4700, 0.70, 0),    # slide across Row D to the powell column (no empty-board whip)
     (40.41, 2700, 5524, 0.85, 0),   # fords punch (fourteenth)
     (41.0, 2700, 5524, 0.86, 0),    # fords hold
     (43.0, 2700, 5510, 0.87, 0),    # fords drift (fired 44.29 — KILLED stamp)
     (46.0, 2700, 5510, 0.88, 0),    # fords drift 2 (died / assassinated)
     (49.15, 1800, 5800, 0.43, 0),   # L9 cluster Rows E/F (cy 5800: Row C centres off-frame at the top)
     (49.51, 900, 6324, 0.85, 0),    # hanging punch (hanged — HANGED stamp)
     (51.0, 1200, 6200, 0.80, 0),    # hanging -> herold glide
     (51.6, 2100, 6150, 0.70, 0),    # arc through the middle (keeps the fords->herold rope in frame at 51.5)
     (52.14, 2700, 6291, 0.92, 0),   # herold punch (Herold)
     (52.8, 1800, 5800, 0.43, 0),    # Row E/F cluster (Atzerodt named here)
     (53.75, 1800, 5800, 0.43, 0),   # hold the cluster through caption 68 ('George Atzerodt' ends 53.75)
     (55.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board (CTA text appears at 53.9 over the settling board)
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
# Tags (brief): every t0 is an exact word start in voice/words.json.
# Tag 2 dx=+150 and tag 7 dx=-100 keep the tag in frame while the camera
# glides (tag box is full-width from t0, centred on the anchor photo).
# Tag 4 anchors mary_surratt (named first in its line); tag 5 t0 is "road"
# (23.07, the campbell punch) and tag 6 t0 is "Appomattox" (28.72, its
# punch) — both type while the camera is settled on their photo.
TAGS = [
        ("booth", "BOOTH PLANNED TO STEAL HIM", 0.0, "below1", 0),
        ("booth", "WINTER 1864 · SIX MEN", 4.44, "below1", 150),
        ("us_map_1864", "THE RANSOM WAS THE PRISONERS", 9.33, "below1", 0),
        ("mary_surratt", "MARY SURRATT'S BOARDING HOUSE", 14.94, "below1", 0),
        ("campbell_hospital", "17 MARCH 1865 · HANDCUFFS", 23.07, "below1", 0),
        ("appomattox", "LEE SURRENDERED — 9 APRIL 1865", 28.72, "below1", 0),
        ("powell", "THREE MURDERS", 33.79, "below1", -100),
        ("fords_theatre", "FORD'S THEATRE — 14 APRIL 1865", 40.41, "below1", 0),
        ("hanging_1865", "FOUR WERE HANGED", 49.51, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes (brief): horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the Booth hub to every photo — the rail
# is the spoke distributor (Booth -> rail spoke, rail -> Row A, chains down
# each column, one cross-link at Row A, Booth -> Lincoln opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # booth -> lincoln (kidnapper + target)
    ((1200, 1296), (1200, 1320), 0.0, 1.2),     # booth -> rail
    ((900, 1320), (900, 1620), 4.32, 1.2),      # rail -> us_map
    ((2700, 1320), (2700, 1582), 14.61, 1.2),   # rail -> mary
    ((900, 2180), (900, 2304), 14.61, 1.2),     # us_map -> surratt_house
    ((900, 3096), (900, 3273), 25.91, 1.2),     # surratt_house -> appomattox
    ((900, 3728), (900, 3981), 31.63, 1.2),     # appomattox -> johnson
    ((900, 4619), (900, 4764), 31.63, 1.2),     # johnson -> atzerodt
    ((900, 5436), (900, 5549), 49.15, 1.2),     # atzerodt -> hanging
    ((2700, 2219), (2700, 2472), 20.14, 1.2),   # mary -> campbell
    ((2700, 2928), (2700, 3101), 31.63, 1.2),   # campbell -> seward
    ((2700, 3899), (2700, 3976), 31.63, 1.2),   # seward -> powell
    ((2700, 4624), (2700, 4724), 40.24, 1.2),   # powell -> fords
    ((2700, 5476), (2700, 5583), 49.15, 1.2),   # fords -> herold
    ((1214, 1900), (2461, 1900), 14.61, 1.2),   # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals (brief): booth (hub), lincoln_1865, fords_theatre, hanging_1865.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 420, 0.50, 0.5),    # booth hub (Booth)
    ((2400, 800), 260, 300, 1.97, 0.5),    # lincoln_1865 (Lincoln)
    ((2700, 5100), 260, 320, 44.29, 0.5),  # fords_theatre (fired)
    ((900, 5900), 280, 200, 49.51, 0.5),   # hanging_1865 (hanged)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1864" at L2 (spoken "eighteen" 4.84), "1865" at L5
# (spoken "eighteen" 21.40). ~2.5s each.
YEAR_CARDS = [(4.54, 7.04, "1864"), (21.40, 23.90, "1865")]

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
    # either photo column; "SIX MEN" sits below the rail, clear of Booth).
    # "TO CUT..." is 900 wide (two lines) — it fits the middle gap (1350-2250
    # clears both columns). NO address anywhere (brief rule).
    add(make_paper([('SIX MEN', 36)], 400, 200), 1800, 1550, 0, 4.32, "make_paper", 400, 200)
    add(make_paper([('17 MARCH 1865', 36)], 500, 220), 1800, 3050, 0, 20.14, "make_paper", 500, 220)
    add(make_paper([('TO CUT THE HEAD OFF', 36), ('THE GOVERNMENT', 36)], 900, 260), 1800, 4300, 0, 31.63, "make_paper", 900, 260)
    add(make_paper([('FOUR WERE HANGED', 36)], 500, 300), 1800, 5900, 0, 49.15, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["booth"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["booth"]["h"])
    add(make_card(IMG["lincoln_1865"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["lincoln_1865"]["h"])
    add(make_card(IMG["us_map_1864"], 600), 900, 1900, 2, 4.32, "make_card", 600, PHOTO["us_map_1864"]["h"])
    add(make_card(IMG["mary_surratt"], 450), 2700, 1900, -2, 14.61, "make_card", 450, PHOTO["mary_surratt"]["h"])
    add(make_card(IMG["surratt_house"], 600, crop=CROPS["surratt_house"]), 900, 2700, 2, 14.61, "make_card", 600, PHOTO["surratt_house"]["h"])
    add(make_card(IMG["campbell_hospital"], 600), 2700, 2700, -2, 20.14, "make_card", 600, PHOTO["campbell_hospital"]["h"])
    add(make_card(IMG["appomattox"], 600), 900, 3500, 2, 25.91, "make_card", 600, PHOTO["appomattox"]["h"])
    add(make_card(IMG["seward"], 500), 2700, 3500, -2, 31.63, "make_card", 500, PHOTO["seward"]["h"])
    add(make_card(IMG["johnson"], 500), 900, 4300, 2, 31.63, "make_card", 500, PHOTO["johnson"]["h"])
    add(make_card(IMG["powell"], 500), 2700, 4300, -2, 31.63, "make_card", 500, PHOTO["powell"]["h"])
    add(make_card(IMG["atzerodt"], 500), 900, 5100, 2, 31.63, "make_card", 500, PHOTO["atzerodt"]["h"])
    add(make_card(IMG["fords_theatre"], 600), 2700, 5100, -2, 40.24, "make_card", 600, PHOTO["fords_theatre"]["h"])
    add(make_card(IMG["hanging_1865"], 650, crop=CROPS["hanging_1865"]), 900, 5900, 2, 49.15, "make_card", 650, PHOTO["hanging_1865"]["h"])
    add(make_card(IMG["herold"], 500), 2700, 5900, -2, 49.15, "make_card", 500, PHOTO["herold"]["h"])
    # Two stamps, both on place/event photos, never bodies. Both persist.
    return [(make_stamp("KILLED"), (2700, 5100), -12, 44.29, None),    # Ford's Theatre — Lincoln assassinated there
            (make_stamp("HANGED"), (900, 5900), -12, 49.51, None)]     # the four hanged

SHAKE_TIMES = (44.29, 49.51)  # stamp slams: KILLED (fired) + HANGED (hanged); shake 0.35 s, RGB split 0.2 s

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
