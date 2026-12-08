"""Tiger Woods — SHORT (vertical 9:16, #42 of 51).

Forked from the Troy vertical short engine
(projects/shorts-troy/board_engine.py). ONE continuous camera over one
3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from projects/shorts-tiger-woods/ (BEAT-NOTES.md +
STATE.md). Voice 56.73s, film DUR 58.7s = 1,761 frames. 9 photos, each
once; cypress_map is the feathered background map, not a card. Two
papers (L5 "2009 / THE FALL", L8 "FEBRUARY 23, 2021 / RANCHO PALOS
VERDES"). Eight YEAR_CARDs (1997, 1996, 2008, 2001, 2009, 2017, 2019,
2021 — spoken order, not chronological). Two stamps (FALL on the L5
paper, COMEBACK on bmw2019). NO KILLED stamps — nobody is killed in
this story.

LEGEND vs EVIDENCE (standing rule): only TigerWoods1997.jpg is a 1997
photo — the 2015 Masters shots are never tagged 1997/2001/2008. No
childhood photo exists — L2 is the Cypress map + tag. L5 visual is a
newspaper/document card only (no sexual detail, no other person).
L8 visual is the Rancho Palos Verdes PLACE photo + the 2022
return-to-golf photo (no crash-wreck photo, no graphic imagery).

ADAPTATION NOTES (machinery kept from the Troy engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg converts the map with .convert("L").
    Red marks/pins/strings/stamps and the cream paper stay — red is
    annotation, not a photo.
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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A. Every rope draws progressively on its
    photo's narration beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: verdict stamps on PLACE photos / papers only, never bodies.
    Each stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).

KNOWN DEVIATIONS (named, not hidden):
 - L2 "Cypress" is a MAP beat — the camera frames the top row + map with
   the tag anchored on tiger1997 (the map is a background, not a card).
 - L5 is a PAPER beat — the camera holds the L5 cluster with the
   newspaper card as the focus and the tag anchored on masters2015b.
 - Tag 5 is "THE FALL", not "2009 / THE FALL" — the full text is 384px
   wide and cannot sit centred on the right-column photo in the L5
   cluster framing; 2009 already has its own year card at 26.83.
 - The augusta_hole11 snap lands at 41.84 ("again", a caption boundary),
   not on "Augusta" (42.45) — the two framings share no free caption
   band, so a snap on the trigger word would leave caption 53 with no
   slot. The Augusta photo is on screen for the whole "Augusta roared"
   sentence, including the trigger word (verified by (n)/(d) at 42.60).
 - The palos_verdes card appears at 42.86 ("roared", previous word) and
   the tiger2022 card at 49.68 ("golf", previous word) — their punches
   land <0.45s after their line starts, so the cards must be fully
   opaque first.
 - The 2008 year card is cut short (18.73-20.15) so it never overlaps the
   2001 card (20.29-22.79).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
crash-wreck photograph, any full newspaper page, any fake photograph of
a real person. Tags type at 22 chars/s. No child, no blood close-up, no
bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    tiger1997="tiger1997.jpg", augusta_aerial="augusta_aerial.jpg",
    masters2015a="masters2015a.jpg", masters2015b="masters2015b.jpg",
    augusta_hole11="augusta_hole11.jpg", tiger2018="tiger2018.jpg",
    bmw2019="bmw2019.png", tiger2022="tiger2022.jpg",
    palos_verdes="palos_verdes.jpg",
    cypress_map="cypress_map.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.7  # 1,761 frames; voice 56.73 + 1.97 tail (film 58.7s)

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
CTA_TITLE = "TIGER WOODS"   # red serif title
CTA_SUB1 = "15 MAJORS \u00b7 82 TOUR WINS"  # mono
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
# Layout: hub row y~800 — tiger1997 (700w) at (1200,800), augusta_aerial
# (600w) at (2400,800); two columns x=900 / x=2700, rows y 1900-4400.
# cypress_map is the background (build_bg), NOT a card — it is NOT in
# LAYOUT (the audit's rope-connectivity hub is tiger1997, not the map).
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("tiger1997", 1200, 800, 700), ("augusta_aerial", 2400, 800, 600),
    ("masters2015a", 900, 1900, 500), ("masters2015b", 2700, 1900, 500),
    ("augusta_hole11", 900, 2700, 600), ("tiger2018", 2700, 2700, 500),
    ("bmw2019", 900, 3600, 500), ("tiger2022", 2700, 3600, 500),
    ("palos_verdes", 900, 4400, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: cypress_map (OpenStreetMap tiles z13 around Cypress, CA,
# lat 33.816 lon -118.038, 512x512, dark CYPRESS marker at the centre)
# feathered behind the top area, like the longs' build_bg maps.
# MAP_W=1600 -> MAP_H = 1600 (square). Board px, NOT R-multiplied: a map
# of world width 1600 occupies 1600 board px. Covers x 1000-2600,
# y 92-1692 (centre (1800, 892)) — behind the tiger1997+augusta_aerial
# hub row, ending above Row A.
MAP_KEY = "cypress_map"
MAP_CX, MAP_CY = 1800, 892
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 92, 1600, 1600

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
    # Map hub background (cypress_map, feathered behind the top area).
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
# Camera: start on the tiger1997+augusta_aerial top row + hook z~0.55;
# snap to the top row for the L2 map beat; punch-in z 0.85-0.90 on each
# named photo ON its trigger word, photo centre at screen y=600,
# cy = cy_photo + 360/z; cluster holds z 0.44 (two-column clusters need
# z<=0.44 for both columns to fit fully in frame at 1080 wide); pull-back
# to full board z=0.30 completes at 56.5 (CTA text appears at CTA_T 54.7
# over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: L1 "Masters" (0.35) is NOT re-punched — the hub row
# holds it; L7 "Augusta" (42.45) is punched by the 41.84 snap (caption
# boundary, see the key comment); L8 "golf" (49.68) is NOT re-punched —
# the tiger2022 card appears at 49.68 and is punched at the L9 naming
# (50.55).
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: tiger1997+augusta_aerial hub row + hook
     (1.41, 1200, 1223, 0.85, 0),    # tiger1997 punch ("twelve")
     (2.0, 1200, 1223, 0.86, 0),     # tiger1997 hold
     (3.5, 1200, 1210, 0.87, 0),     # tiger1997 drift
     (5.41, 1200, 1210, 0.87, 0),    # tiger1997 hold through "nineteen ninety-seven"
     (5.46, 1650, 1050, 0.50, 0),    # 0.05s snap to top-row pull-back (L2 map beat)
     (8.0, 1650, 1050, 0.50, 0),     # top-row hold (Cypress map + hub row)
     (12.95, 1650, 1050, 0.50, 0),   # top-row hold through "nineteen ninety-six"
     (14.5, 900, 2300, 0.90, 0),     # fast glide to masters2015a punch (L3)
     (17.67, 900, 2300, 0.90, 0),    # masters2015a punch ("fourteen")
     (18.3, 900, 2300, 0.91, 0),     # masters2015a hold
     (20.0, 900, 2290, 0.91, 0),     # masters2015a drift
     (21.67, 900, 2290, 0.91, 0),    # masters2015a hold through L3 tail
     (21.72, 2700, 2300, 0.90, 0),   # 0.05s snap to masters2015b punch (L4)
     (23.39, 2700, 2300, 0.90, 0),   # masters2015b punch ("Tiger" — the Tiger Slam)
     (24.0, 2700, 2300, 0.91, 0),    # masters2015b hold
     (25.5, 2700, 2290, 0.91, 0),    # masters2015b drift
     (27.39, 2700, 2290, 0.91, 0),   # masters2015b hold through L4 tail
     (27.44, 1800, 2350, 0.44, 0),   # 0.05s snap to L5 cluster (paper beat)
     (29.5, 1800, 2370, 0.44, 0),    # L5 cluster hold (paper + 4 photos)
     (31.99, 1800, 2370, 0.44, 0),   # L5 cluster hold through L5 tail
     (32.04, 2700, 3100, 0.90, 0),   # 0.05s snap to tiger2018 punch (L6)
     (32.93, 2700, 3100, 0.90, 0),   # tiger2018 punch ("four" — four back surgeries)
     (33.6, 2700, 3100, 0.91, 0),    # tiger2018 hold
     (35.0, 2700, 3090, 0.91, 0),    # tiger2018 drift
     (36.93, 2700, 3090, 0.91, 0),   # tiger2018 hold through L6 tail
     (38.5, 1350, 3400, 0.65, 0),    # L6->L7 glide waypoint (left column — never crosses the empty middle gap, keeps the L5 paper clear of the 2019 year-card box)
     (41.19, 900, 4000, 0.90, 0),    # bmw2019 punch ("won" — the 2019 Masters)
     (41.8, 900, 4000, 0.91, 0),     # bmw2019 hold
     (41.84, 900, 3123, 0.85, 0),    # 0.04s snap to augusta_hole11 at "again" (caption boundary) — the Augusta photo is on screen for the whole "Augusta roared" sentence incl. the trigger word 42.45
     (43.0, 900, 3123, 0.86, 0),     # augusta_hole11 hold
     (43.68, 900, 3123, 0.86, 0),    # augusta_hole11 hold through "roared"
     (43.73, 900, 4823, 0.85, 0),    # 0.05s snap to palos_verdes punch (L8 line start)
     (44.6, 900, 4823, 0.86, 0),     # palos_verdes hold
     (46.5, 900, 4810, 0.86, 0),     # palos_verdes drift
     (48.00, 900, 4810, 0.86, 0),    # palos_verdes hold through L8 tail
     (49.3, 1750, 4300, 0.60, 0),    # L8->L9 waypoint (cx 1750 keeps a photo + red rope on screen at 49.5)
     (50.55, 2700, 4000, 0.90, 0),   # tiger2022 punch ("Fifteen")
     (51.2, 2700, 4000, 0.91, 0),    # tiger2022 hold
     (53.0, 2700, 3990, 0.91, 0),    # tiger2022 drift
     (54.55, 2700, 3990, 0.91, 0),   # tiger2022 hold through CTA_T
     (56.5, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (58.7, 1800, 3200, 0.30, 0),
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
# Tag 5 is "THE FALL", not "2009 / THE FALL" — the full text is 384px wide
# and cannot sit centred on the right-column photo in the L5 cluster
# framing; 2009 already has its own year card at 26.83. Tag 7 ("THE
# COMEBACK") is below1 — slot "above" was tried and rejected: after the
# snap to palos_verdes the bmw2019 anchor leaves the frame and the tag
# vanishes mid-life.
TAGS = [
        ("tiger1997", "TWELVE SHOTS \u2014 AUGUSTA 1997", 1.41, "below1", 0),
        ("tiger1997", "CYPRESS, CALIFORNIA", 8.95, "below1", 0),
        ("masters2015a", "FOURTEEN MAJORS", 17.67, "below1", 0),
        ("masters2015b", "THE TIGER SLAM", 23.39, "below1", 0),
        ("masters2015b", "THE FALL", 27.99, "below1", 0),
        ("tiger2018", "FOUR BACK SURGERIES", 32.93, "below1", 0),
        ("bmw2019", "THE COMEBACK", 41.19, "below1", 0),
        ("palos_verdes", "RANCHO PALOS VERDES", 44.00, "below1", 0),
        ("tiger2022", "15 MAJORS / 82 WINS", 50.55, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the tiger1997 hub to every photo — the
# rail is the spoke distributor (hub -> rail spoke, rail -> Row A, chains
# down each column, one cross-link at Row A, hub -> augusta_aerial opening
# rope). Direct centre-to-centre spokes were rejected: they would cross
# every intermediate photo in the columns. Every rope draws progressively
# on its photo's narration beat (t0 = the later of the two photos it
# joins). du 1.2. Endpoints sit on photo rect edges (border 14) so the
# audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # tiger1997 -> augusta_aerial (the win + the course)
    ((1200, 1246), (1200, 1320), 0.0, 1.2),     # tiger1997 -> rail
    ((2400, 1049), (2400, 1320), 0.0, 1.2),     # augusta_aerial -> rail
    ((900, 1320), (900, 1510), 14.21, 1.2),     # rail -> masters2015a
    ((2700, 1320), (2700, 1510), 20.19, 1.2),   # rail -> masters2015b
    ((900, 2290), (900, 2461), 37.17, 1.2),     # masters2015a -> augusta_hole11
    ((2700, 2290), (2700, 2307), 31.97, 1.2),   # masters2015b -> tiger2018
    ((900, 2939), (900, 3141), 37.17, 1.2),     # augusta_hole11 -> bmw2019
    ((2700, 3093), (2700, 3253), 49.68, 1.2),   # tiger2018 -> tiger2022
    ((900, 4059), (900, 4161), 42.86, 1.2),     # bmw2019 -> palos_verdes
    ((1164, 1900), (2436, 1900), 20.19, 1.2),   # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: tiger1997 (hook), masters2015a, masters2015b, tiger2018,
# bmw2019, augusta_hole11, palos_verdes, tiger2022. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 240, 1.41, 0.5),    # tiger1997 (the win)
    ((900, 1900), 220, 220, 17.67, 0.5),   # masters2015a (fourteen majors)
    ((2700, 1900), 220, 220, 23.39, 0.5),  # masters2015b (the Tiger Slam)
    ((2700, 2700), 220, 220, 32.93, 0.5),  # tiger2018 (four back surgeries)
    ((900, 3600), 220, 220, 41.19, 0.5),   # bmw2019 (the comeback)
    ((900, 2700), 260, 200, 42.45, 0.5),   # augusta_hole11 (Augusta roared)
    ((900, 4400), 260, 200, 44.00, 0.5),   # palos_verdes (the crash place)
    ((2700, 3600), 220, 220, 50.55, 0.5),  # tiger2022 (fifteen majors)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. Eight spoken years, in SPOKEN order (not chronological):
# 1997 at 4.98, 1996 at 12.73, 2008 at 18.73, 2001 at 20.29, 2009 at
# 26.83, 2017 at 34.41, 2019 at 37.66, 2021 at 44.49. ~2.5s each. The 2008
# card is cut short (18.73-20.15) so it never overlaps the 2001 card
# (20.29-22.79).
YEAR_CARDS = [(4.98, 7.48, "1997"), (12.73, 15.23, "1996"),
              (18.73, 20.15, "2008"), (20.29, 22.79, "2001"),
              (26.83, 29.33, "2009"), (34.41, 36.91, "2017"),
              (37.66, 40.16, "2019"), (44.49, 46.99, "2021")]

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
    # either photo column). L5 "2009 / THE FALL" is 400 wide; L8
    # "FEBRUARY 23, 2021 / RANCHO PALOS VERDES" is 900 wide — both fit the
    # middle gap (1350-2250 clears both columns).
    add(make_paper([('2009', 36), ('THE FALL', 36)], 400, 200), 1800, 2350, 0, 26.52, "make_paper", 400, 200)
    add(make_paper([('FEBRUARY 23, 2021', 36), ('RANCHO PALOS VERDES', 36)], 900, 260), 1800, 4700, 0, 43.73, "make_paper", 900, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. palos_verdes appears at 42.86 ("roared",
    # previous word) and tiger2022 at 49.68 ("golf", previous word) — their
    # punches land <0.45s after their line starts.
    add(make_card(IMG["tiger1997"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["tiger1997"]["h"])
    add(make_card(IMG["augusta_aerial"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["augusta_aerial"]["h"])
    add(make_card(IMG["masters2015a"], 500), 900, 1900, -2, 14.21, "make_card", 500, PHOTO["masters2015a"]["h"])
    add(make_card(IMG["masters2015b"], 500), 2700, 1900, 2, 20.19, "make_card", 500, PHOTO["masters2015b"]["h"])
    add(make_card(IMG["tiger2018"], 500), 2700, 2700, -2, 31.97, "make_card", 500, PHOTO["tiger2018"]["h"])
    add(make_card(IMG["augusta_hole11"], 600), 900, 2700, 2, 37.17, "make_card", 600, PHOTO["augusta_hole11"]["h"])
    add(make_card(IMG["bmw2019"], 500), 900, 3600, -2, 37.17, "make_card", 500, PHOTO["bmw2019"]["h"])
    add(make_card(IMG["palos_verdes"], 600), 900, 4400, 2, 42.86, "make_card", 600, PHOTO["palos_verdes"]["h"])
    add(make_card(IMG["tiger2022"], 500), 2700, 3600, -2, 49.68, "make_card", 500, PHOTO["tiger2022"]["h"])
    # Two verdict stamps, all on place/paper photos, never bodies. All persist.
    # FALL on the L5 newspaper card (the scandal); COMEBACK on the 2019
    # chipping shot. NO KILLED stamps — nobody is killed in this story.
    return [(make_stamp("FALL"), (1800, 2350), -12, 27.99, None),
            (make_stamp("COMEBACK"), (900, 3600), -12, 41.19, None)]

SHAKE_TIMES = (27.99, 41.19)  # stamp slams: FALL (the scandal) + COMEBACK (the 2019 win); shake 0.35 s, RGB split 0.2 s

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
