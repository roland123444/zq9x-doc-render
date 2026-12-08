"""OneCoin — SHORT (vertical 9:16, #43 of 51). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Troy vertical short engine (projects/shorts-troy/board_engine.py).
ONE continuous camera over one 3600x6400 board world (9:16 exactly — compact,
no strips), typewriter tags, red rope network, verdict stamps, YEAR_CARDs, CTA
end card. NO warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from the prep in projects/shorts-onecoin/ (STATE.md +
BEAT-NOTES.md). Voice 55.93s, film DUR 57.9s = 1,737 frames. 11 photos, each
once; balkans_topo is the feathered background map, not a card. Two YEAR_CARDs
(2014 at L3, 2017 at L6), two stamps (NO BLOCKCHAIN on the server, VANISHED on
Athens), two red bars ($4 BILLION hook, $5 MILLION REWARD), one red route line
Sofia -> Athens drawn on the map during L6.

SAFETY (STATE.md): Ignatova is CHARGED, never tried/convicted ("prosecutors
say"); the 2018 murder theory is NOT used; "$5 million reward" is "up to $5
million" (bar matches the narration, description notes "up to"); no free
portrait for Konstantin Ignatov or Karl Sebastian Greenwood — name cards only,
never generate a face.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    ruja="ruja.jpg", fbi_poster="fbi_poster.jpg",
    office="office.jpg", wembley="wembley.jpg",
    server="server.jpg", sofia_airport="sofia_airport.jpg",
    athens="athens.jpg", lisbon="lisbon.jpg",
    wembley_crowd="wembley_crowd.jpg", dr_ruja="dr_ruja.jpg",
    fbi_hq="fbi_hq.jpg",
    balkans_topo="balkans_topo.jpg").items()}
# Crops (briefed): surratt_house tight on the upper floors (modern van /
# shopfront / AC units at the bottom are OUT); hanging_1865 tight on the
# gallows + wall-top soldiers (empty sky / foreground OUT). PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {"athens": (310, 0, 1610, 627)}  # panorama centre: the Acropolis rock + temples; empty sky/edges OUT

W, H, FPS = 1080, 1920, 30
DUR = 57.9  # 1,737 frames; voice 55.93 + 1.97 tail (film 57.9s)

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
CTA_TITLE = "ONECOIN"   # red serif title
CTA_SUB1 = "THE CRYPTOQUEEN VANISHED"  # mono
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
# Layout: hub row y~800 — ruja (700w) at (1200,800), fbi_poster (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-E y 1900-5100; name-card
# papers at Row E right + Row F middle. balkans_topo is the background
# (build_bg), NOT a card — it is NOT in LAYOUT (the audit's rope-
# connectivity hub is ruja, not the map). World heights h are measured from
# the real image aspect.
LAYOUT = [
    ("ruja", 1200, 800, 700), ("fbi_poster", 2400, 800, 600),
    ("office", 900, 1900, 500), ("wembley", 2700, 1900, 600),
    ("server", 900, 2700, 600), ("sofia_airport", 2700, 2700, 500),
    ("athens", 900, 3500, 600), ("lisbon", 2700, 3500, 600),
    ("wembley_crowd", 900, 4300, 600), ("dr_ruja", 2700, 4300, 600),
    ("fbi_hq", 900, 5100, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: balkans_topo (Balkan Peninsula topographic map, English labels,
# CC BY-SA 4.0) feathered behind the top area, like the longs' build_bg
# maps. MAP_W=1600 -> MAP_H = 1460. Board px, NOT R-multiplied: a map of
# world width 1600 occupies 1600 board px. Covers x 1000-2600, y 235-1695
# (centre (1800, 965)) — behind the ruja+fbi_poster hub row, ending above
# Row A. Sofia star at map frac (0.56, 0.42) -> world (1896, 848); Athens
# star at (0.615, 0.855) -> (1984, 1483) — the ROUTE endpoints.
MAP_KEY = "balkans_topo"
MAP_CX, MAP_CY = 1800, 965
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1460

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
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.35, 1200, 1224, 0.85, 0),    # ruja punch (hook portrait)
     (1.0, 1200, 1224, 0.86, 0),     # ruja hold ($4B bar 0.0-2.6)
     (2.2, 1200, 1210, 0.87, 0),     # ruja drift
     (4.32, 1900, 1000, 0.50, 0),    # L2 pull-back to top row
     (5.12, 1200, 1224, 0.85, 0),    # ruja punch ("Ruja")
     (5.8, 1200, 1224, 0.86, 0),     # ruja hold
     (7.28, 1200, 1224, 0.86, 0),    # ruja hold (snap next: no red in the whip void)
     (7.38, 2700, 4709, 0.88, 0),    # dr_ruja punch ("Cryptoqueen")
     (8.0, 2700, 4709, 0.89, 0),     # dr_ruja hold
     (8.50, 1800, 2300, 0.44, 0),    # L3 cluster Rows A/B
     (9.27, 1800, 2300, 0.44, 0),    # hold (YEAR_CARD 2014 at 9.27)
     (10.04, 900, 2309, 0.88, 0),    # office punch ("launched")
     (10.7, 900, 2309, 0.89, 0),     # office hold
     (11.97, 900, 2309, 0.89, 0),    # office hold (ONECOIN tag dies 11.97)
     (12.5, 1800, 2100, 0.55, 0),    # glide down (L3 tail, "Bitcoin")
     (13.94, 1800, 2300, 0.44, 0),   # L4 cluster Rows A/B
     (14.63, 2700, 2309, 0.88, 0),   # wembley punch ("packed")
     (15.2, 2700, 2309, 0.89, 0),    # wembley hold
     (15.68, 2700, 2309, 0.89, 0),   # wembley hold (snap next)
     (15.78, 900, 4709, 0.88, 0),    # crowd punch ("investors")
     (16.4, 900, 4709, 0.89, 0),     # crowd hold
     (18.03, 900, 4709, 0.89, 0),    # crowd hold (THREE MILLION tag dies 18.03)
     (18.79, 1800, 3100, 0.44, 0),   # L5 cluster Rows B/C
     (19.17, 1800, 3100, 0.44, 0),   # hold (L5 start)
     (20.89, 900, 3109, 0.88, 0),    # server punch ("blockchain") + NO BLOCKCHAIN stamp
     (21.5, 900, 3109, 0.89, 0),     # server hold
     (23.47, 900, 3109, 0.90, 0),    # server drift (NUMBERS tag)
     (25.62, 900, 3109, 0.90, 0),    # server hold (NUMBERS tag dies 25.62; glide next)
     (27.65, 1800, 2100, 0.44, 0),   # L6 cluster Rows A/B (warrant paper in view)
     (29.10, 1800, 2100, 0.44, 0),   # hold (YEAR_CARD 2017 at 29.10)
     (30.51, 1800, 2100, 0.44, 0),   # hold cluster (S1 sits in the B->C gap)
     (32.0, 1800, 2100, 0.44, 0),    # hold cluster (snap next)
     (32.10, 1800, 1100, 0.55, 0),   # map view ("investigators")
     (33.74, 1800, 1100, 0.55, 0),   # hold map view (route starts "boarded")
     (35.17, 1800, 1100, 0.55, 0),   # hold map view (snap next)
     (35.27, 900, 3909, 0.88, 0),    # athens punch ("Athens")
     (35.9, 900, 3909, 0.89, 0),     # athens hold
     (36.26, 900, 3909, 0.89, 0),    # hold (VANISHED stamp on athens)
     (37.73, 900, 3909, 0.89, 0),    # athens hold (NEVER tag dies 38.23; glide next)
     (38.23, 1800, 4100, 0.44, 0),   # L7 cluster Rows C/D (empty-seat paper in view)
     (39.01, 2700, 3909, 0.88, 0),   # lisbon punch ("Lisbon")
     (39.6, 2700, 3909, 0.89, 0),    # lisbon hold
     (41.07, 2700, 3909, 0.89, 0),   # lisbon hold (LISBON tag dies 41.07; glide next)
     (41.52, 1800, 4700, 0.44, 0),   # L8 cluster Rows D/E (brother paper in view)
     (42.0, 2700, 5524, 0.85, 0),    # brother paper punch ("brother")
     (42.6, 2700, 5524, 0.86, 0),    # brother hold
     (43.8, 1800, 6100, 0.55, 0),    # co-founder paper view ("co-founder")
     (44.5, 1800, 6100, 0.56, 0),    # co-founder hold
     (46.10, 900, 5509, 0.88, 0),    # fbi_hq punch ("FBI")
     (46.7, 900, 5509, 0.89, 0),     # fbi_hq hold
     (47.15, 900, 5509, 0.89, 0),    # fbi_hq hold (snap next)
     (47.25, 2400, 1209, 0.88, 0),   # fbi_poster punch ("Ten") + $5M bar 48.76
     (47.9, 2400, 1200, 0.88, 0),    # fbi hold (cy drift, z stays 0.88: wembley edge)
     (50.36, 2400, 1200, 0.88, 0),   # fbi hold (snap next)
     (50.46, 1800, 3200, 0.43, 0),   # L9 cluster pull-back
     (51.5, 1800, 3200, 0.43, 0),    # hold cluster
     (54.04, 1800, 3200, 0.43, 0),   # hold cluster (snap next: after caption 66 ends 54.14)
     (54.14, 1800, 3200, 0.30, 0),   # full board (CTA text already fading in since 53.9)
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
# Tags: every t0 is an exact word start in voice/words.json. Tag 4 ("HOMER")
# uses slot "above" so it cannot collide with tag 3 ("A TEN-YEAR SIEGE",
# below1, still alive until 11.97); tag 7 ("SEVEN CENTURIES") likewise
# "above" vs tag 6 below1. The Priam's Treasure tag carries the BEAT-NOTES
# correction (Troy II, 1,000 years too early for Homer's Troy).
TAGS = [
        ("ruja", "FOUR BILLION DOLLARS", 0.0, "below1", 0, 2.11),
        ("ruja", "RUJA IGNATOVA", 5.12, "below1", 0, 6.91),
        ("dr_ruja", "THE CRYPTOQUEEN", 7.38, "below1", 0),
        ("office", "ONECOIN LAUNCHED", 10.04, "below1", 0, 11.97),
        ("wembley", "PACKED ARENAS", 14.63, "below1", 0, 16.42),
        ("wembley_crowd", "THREE MILLION INVESTORS", 15.78, "below1", 0, 18.03),
        ("server", "NUMBERS IN A DATABASE", 23.47, "below1", 0, 25.62),
        ("athens", "NEVER SEEN AGAIN", 36.26, "below1", 0, 38.23),
        ("lisbon", "LISBON \u2014 EMPTY SEAT", 39.01, "below1", 0, 41.07),
        ("fbi_hq", "THE FBI", 46.10, "below1", 0, 47.62),
        ("fbi_poster", "TEN MOST WANTED", 47.25, "below1", 0, 49.13),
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
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # ruja -> fbi_poster (hub row)
    ((1200, 1164), (1200, 1320), 0.0, 1.2),     # ruja -> rail
    ((2400, 1004), (2400, 1320), 41.91, 1.2),   # fbi_poster -> rail (L8 beat)
    ((900, 1320), (900, 1536), 8.50, 1.2),      # rail -> office
    ((2700, 1320), (2700, 1706), 13.94, 1.2),   # rail -> wembley
    ((900, 2264), (900, 2487), 19.17, 1.2),     # office -> server
    ((900, 2913), (900, 3341), 27.65, 1.2),     # server -> athens
    ((900, 3659), (900, 4083), 15.78, 1.2),     # athens -> wembley_crowd
    ((900, 4517), (900, 4917), 44.49, 1.2),     # wembley_crowd -> fbi_hq (draws at "sentenced")
    ((2700, 2094), (2700, 2521), 27.65, 1.2),   # wembley -> sofia_airport
    ((2700, 2879), (2700, 3286), 37.53, 1.2),   # sofia_airport -> lisbon
    ((2700, 3714), (2700, 4086), 37.53, 1.2),   # lisbon -> dr_ruja
    ((1164, 1900), (2386, 1900), 13.94, 1.2),   # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: horse_replica (hook), troy_site, troy_walls, hittite_treaty.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 300, 0.0, 0.5),     # ruja (hook)
    ((2700, 4300), 260, 170, 7.38, 0.5),   # dr_ruja (Cryptoqueen)
    ((900, 1900), 220, 300, 10.04, 0.5),   # office (launched)
    ((2700, 1900), 260, 160, 14.63, 0.5),  # wembley (packed)
    ((900, 2700), 260, 170, 20.89, 0.5),   # server (blockchain)
    ((2700, 2700), 220, 150, 27.65, 0.5),  # sofia_airport (L6 cluster)
    ((900, 3500), 260, 130, 35.27, 0.5),   # athens (Athens)
    ((2700, 3500), 260, 170, 39.01, 0.5),  # lisbon (Lisbon)
    ((2400, 800), 260, 170, 47.25, 0.5),   # fbi_poster (Ten Most Wanted)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1870" at L6 (spoken "eighteen" 27.55), "1180 BC" at L8
# (spoken "eleven" 41.74). ~2.5s each. "Eighth century" (L3) is a CENTURY,
# not a year — no year card; the era lives in the HOMER tag instead.
YEAR_CARDS = [(9.27, 11.77, "2014"), (29.10, 31.60, "2017")]
# red bars: (text, t0, t1) — screen-fixed red bar + white mono text at y 1000.
BARS = [("$4 BILLION", 0.4, 2.6), ("$5 MILLION REWARD", 48.76, 51.5)]
# red route on the map: Sofia star -> Athens star (map-local fracs 0.56,0.42 / 0.615,0.855).
ROUTE = ((1896, 848), (1984, 1483), 33.74, 1.5)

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

def tag_die(tag):
    """When a tag fades out (fade 0.5s before die). Default t0+4.0;
    a tag MUST die before the camera glides away from its punch."""
    return tag[5] if len(tag) > 5 else tag[2]+4.0

def tag_screen_box(tag, t):
    """Screen box of a tag's black bar at time t, or None if not typing /
    faded / off-frame. The box is computed from the CURRENT camera, so the
    audit and the draw path agree exactly."""
    key, txt, t0, slot, dx = tag[:5]
    if t < t0:
        return None
    life = 1 - ss((t-(tag_die(tag)-0.5))/.5)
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
    # CLAMP (gate t): a tag mid pull-back glide must stay fully readable in
    # frame — the bar is screen-fixed width while its photo slides, so an
    # unclamped tag slides off the edge (proof v1: ONECOIN LAUNCHED read
    # "N LAUNCHED_" at 13.0s, LISBON — EMPTY SEAT lost "EAT" at 41.5s).
    # Clamp only when the box partly overlaps the frame (fully-off-frame
    # stays None, so a tag whose photo is elsewhere stays invisible).
    bw, bh = box[2]-box[0], box[3]-box[1]
    x0 = min(max(box[0], 0), W-bw); y0 = min(max(box[1], 0), H-bh)
    return (x0, y0, x0+bw, y0+bh)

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
        key, txt, t0, slot, dx = tag[:5]
        if t < t0: continue
        life = 1 - ss((t-(tag_die(tag)-0.5))/.5)
        if life <= 0: continue
        box = tag_screen_box(tag, t)
        if box is None: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*TAG_CPS)); s = txt[:n]
        if n < len(txt) or (int(t*2.5) % 2 == 0 and t-t0 < 3): s += "_"
        d.rectangle([box[0], box[1], box[2], box[3]], fill=(14, 14, 14, LA))
        d.text((box[0]+10, box[1]+6), s, font=fm, fill=(235, 235, 228, LA))
    # red bars (screen-fixed): red rect + white mono text, fade 0.2s
    _bf = font(MONO, 44)
    for txt, t0, t1 in BARS:
        if t0 <= t < t1:
            a = ss((t-t0)/.2) * (1-ss((t-(t1-.2))/.2))
            if a <= 0: continue
            tw = _bf.getbbox(txt)[2]
            x0 = (W-tw)//2 - 20
            d.rectangle([x0, 1000, x0+tw+40, 1070], fill=RED+(int(235*a),))
            d.text(((W-tw)/2, 1012), txt, font=_bf, fill=(245, 245, 240, int(255*a)))
    # red route Sofia -> Athens on the map, progressive draw
    _ra, _rb, _rt0, _rdu = ROUTE
    if t >= _rt0:
        u = ease((t-_rt0)/_rdu)
        a = to_screen(_ra, C); b0 = to_screen(_rb, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(240,), width=max(4, int(8*z)))
        for p in (a, b0 if u >= 1 else b):
            d.ellipse([p[0]-9, p[1]-9, p[0]+9, p[1]+9], fill=RED+(255,))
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
    # either photo column). Route paper sits on the map, below the hub row.
    add(make_paper([('SEALED WARRANT', 36), ('SIGNED DAYS BEFORE', 36)], 500, 260), 1800, 2350, 0, 27.65, "make_paper", 500, 260)
    add(make_paper([('SOFIA TO ATHENS', 36), ('25 OCTOBER 2017', 36)], 700, 260), 1800, 1750, 0, 27.65, "make_paper", 700, 260)
    add(make_paper([('EMPTY SEAT', 36), ('LISBON \u2014 25 OCT 2017', 36)], 500, 260), 1800, 3900, 0, 37.53, "make_paper", 500, 260)
    add(make_paper([('KONSTANTIN IGNATOV', 36), ('PLEADED GUILTY', 36)], 600, 300), 2700, 5100, 0, 41.91, "make_paper", 600, 300)
    add(make_paper([('KARL SEBASTIAN GREENWOOD', 36), ('SENTENCED \u2014 20 YEARS', 36)], 700, 300), 1800, 5900, 0, 41.91, "make_paper", 700, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["ruja"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["ruja"]["h"])
    add(make_card(IMG["fbi_poster"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["fbi_poster"]["h"])
    add(make_card(IMG["dr_ruja"], 600), 2700, 4300, -2, 4.64, "make_card", 600, PHOTO["dr_ruja"]["h"])
    add(make_card(IMG["office"], 500), 900, 1900, 2, 8.50, "make_card", 500, PHOTO["office"]["h"])
    add(make_card(IMG["wembley"], 600), 2700, 1900, -2, 13.94, "make_card", 600, PHOTO["wembley"]["h"])
    add(make_card(IMG["wembley_crowd"], 600), 900, 4300, 2, 13.94, "make_card", 600, PHOTO["wembley_crowd"]["h"])
    add(make_card(IMG["server"], 600), 900, 2700, -2, 19.17, "make_card", 600, PHOTO["server"]["h"])
    add(make_card(IMG["sofia_airport"], 500), 2700, 2700, 2, 27.65, "make_card", 500, PHOTO["sofia_airport"]["h"])
    add(make_card(IMG["athens"], 600, crop=CROPS["athens"]), 900, 3500, -2, 27.65, "make_card", 600, PHOTO["athens"]["h"])
    add(make_card(IMG["lisbon"], 600), 2700, 3500, 2, 37.53, "make_card", 600, PHOTO["lisbon"]["h"])
    add(make_card(IMG["fbi_hq"], 600), 900, 5100, -2, 41.91, "make_card", 600, PHOTO["fbi_hq"]["h"])
    # Two verdict stamps, both on place photos, never bodies. Both persist.
    # NO BLOCKCHAIN on the server (prosecutors say there was no real
    # blockchain); VANISHED on Athens (boarded Sofia -> Athens, never seen again).
    return [(make_stamp("NO BLOCKCHAIN"), (900, 2700), -12, 20.89, None),
            (make_stamp("VANISHED"), (900, 3500), -12, 36.26, None),
            (make_stamp("GUILTY"), (2700, 5100), -12, 41.91, None),
            (make_stamp("20 YEARS"), (1800, 5900), -12, 43.8, None)]
SHAKE_TIMES = (20.89, 36.26, 41.91, 43.8)  # stamp slams: NO BLOCKCHAIN + VANISHED + GUILTY + 20 YEARS; shake 0.35 s, RGB split 0.2 s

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
