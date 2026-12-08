"""Rupert Murdoch — SHORT (vertical 9:16, #48 of 51). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the OneCoin vertical short engine (projects/shorts-onecoin/board_engine.py).
ONE continuous camera over one 3600x6400 board world (9:16 exactly — compact,
no strips), typewriter tags, red rope network, verdict stamps, YEAR_CARDs, CTA
end card. NO warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from the prep in projects/shorts-murdoch/ (STATE.md +
BEAT-NOTES.md). Voice 56.06s, film DUR 58.1s = 1,743 frames. 10 photos, each
once; world_map is the feathered background map, not a card. Six YEAR_CARDs
(1931, 1969, 1985, 1996, 2011, 2023), two stamps (CLOSED 2011 on Wapping,
SETTLED on the Fox News ticker card), no red bars, no route line.

SAFETY (STATE.md): Murdoch is a LIVING person — script asserts only admitted /
settled / documented facts. Phone hacking = admitted liability / settlements,
Murdoch himself was never charged (no "guilty" stamp anywhere). Dominion =
settlement, NO admission of liability by Fox (stamp/tag say "SETTLED", never
"guilty"). Milly Dowler: NO photo, no body, no distress imagery — L6 is a
place/document treatment only (Wapping building + Shankbone portrait). NO
KILLED stamps anywhere in this short. No free footage. Portraits are real,
licence-verified Commons photos — never a generated fake photo of a real
person; no free portrait for Prudence / Elisabeth / James Murdoch, so they
get no photo (trust paper only).
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    wef2009="murdoch_wef2009.jpg", murdoch2015="murdoch2015.jpg",
    melbourne1935="melbourne1935.jpg", fleet_street="fleet_street.jpg",
    fox_entrance="fox_entrance.jpg", rinaldi="murdoch_rinaldi.jpg",
    shankbone2011="murdoch_shankbone2011.jpg", wapping="wapping.jpg",
    fox_ticker="fox_ticker.jpg", lachlan2018="lachlan2018.jpg",
    world_map="world_map.png").items()}
# No crops: every photo is used whole (subjects survive uncropped).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.1  # 1,743 frames; voice 56.06 + 2.04 tail (film 58.1s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.1-58.1)
CTA_TITLE = "RUPERT MURDOCH"   # red serif title (997px, margins 41.5)
CTA_SUB1 = "THE MAN WHO OWNED THE NEWS"  # mono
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
# Layout: hub row y~800 — wef2009 (700w) at (1200,800), murdoch2015 (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-D y 1900-4300; papers in the
# middle column x=1800 (P3 4300, P1 4600, P2 4900, P4 5200, P5 5900 — placed
# LOW on purpose: a middle-column paper visible during a year card must sit
# below the year-card band (screen y 420-680) at every cluster cy it is seen
# at; the bands at cy 2300/3100/3900/4700 are world y 1073-1664 / 1873-2464 /
# 2673-3264 / 3473-4064, so all five papers live below the lowest band.
# P3 was at 3300 (43px clear above the 2023 band) — moved to 4300 after the
# v01 proof: at 3300 it landed at screen y ~990 on the full-board end card,
# directly behind CTA sub2 "WATCH THE FULL STORY ON THE CHANNEL" (white
# typewriter text on the cream paper = unreadable). At 4300 it lands at
# screen y ~1290 on the end card, clear of the CTA lines (~990) and above
# the caption band (~1370); it stays below the 2023 year-card band at
# cy=4700 (106px clear) and never overlaps a Row D photo (x 1500-2100 sits
# between fox_ticker x 650-1150 and lachlan x 2400-3000). World heights h
# (build_bg), NOT a card — it is NOT in LAYOUT (the audit's rope-connectivity
# hub is wef2009, not the map). World heights h are measured from the real
# image aspect.
LAYOUT = [
    ("wef2009", 1200, 800, 700), ("murdoch2015", 2400, 800, 600),
    ("melbourne1935", 900, 1900, 500), ("fleet_street", 2700, 1900, 500),
    ("fox_entrance", 900, 2700, 600), ("rinaldi", 2700, 2700, 600),
    ("shankbone2011", 900, 3500, 500), ("wapping", 2700, 3500, 600),
    ("fox_ticker", 900, 4300, 500), ("lachlan2018", 2700, 4300, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: world_map (Blank world map Robinson projection, CC0) feathered
# behind the top area, like the longs' build_bg maps. MAP_W=1600 ->
# MAP_H = 812. Board px, NOT R-multiplied: a map of world width 1600
# occupies 1600 board px. Covers x 1000-2600, y 235-1047 (centre (1800, 641))
# — behind the wef2009+murdoch2015 hub row, ending above Row A.
# NOTE: the Commons file is grey land on a WHITE ocean; the shipped asset
# is a processed derivative (ocean pixels re-painted to board colour) so the
# map reads as grey continents on the dark board instead of a white slab.
MAP_KEY = "world_map"
MAP_CX, MAP_CY = 1800, 641
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 812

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
    # Map hub background (world_map, feathered behind the top area).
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
# (both columns + papers fully in frame). Map view z=0.60 at L5 ("three
# continents" — the world map fills 22.5% of the frame). Final pull-back to
# full board z=0.30.
# Camera: start on the hub row + hook z~0.55; punch-in z 0.85-0.89 on each
# named photo ON its trigger word, photo centre at screen y=600,
# cy = cy_photo + 360/z; cluster holds z 0.44 (two-column clusters need
# z<=0.44 for both columns to fit fully in frame at 1080 wide); pull-back
# to full board z=0.30 completes at 54.14 (CTA text appears at CTA_T 54.1
# over the settling board). NEVER FROZEN: drift keys ~4s apart in long
# holds. Deliberate skips: "Adelaide" (9.28) is a TAG on the Melbourne
# photo, not a re-punch; "a year later" (22.34) carries no year and no
# punch; "stepped down" (46.33) is a TAG on the fox_ticker punch, not a
# new photo.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.35, 1200, 1224, 0.85, 0),    # wef2009 punch (hook portrait)
     (1.0, 1200, 1224, 0.86, 0),     # wef2009 hold
     (2.2, 1200, 1210, 0.87, 0),     # wef2009 drift (hook tag dies 2.38)
     (4.32, 1900, 1000, 0.50, 0),    # L2 pull-back to top row
     (6.45, 900, 2309, 0.88, 0),     # melbourne punch ("Melbourne")
     (7.10, 900, 2309, 0.89, 0),     # melbourne hold
     (7.85, 900, 2309, 0.89, 0),     # melbourne hold (MELBOURNE tag dies 7.90; snap next)
     (7.96, 1200, 1224, 0.85, 0),    # wef2009 punch ("Rupert")
     (8.60, 1200, 1224, 0.86, 0),    # wef2009 hold
     (9.28, 1200, 1224, 0.86, 0),    # wef2009 hold (ADELAIDE tag on melbourne at 9.28)
     (10.41, 1200, 1224, 0.86, 0),   # wef2009 hold (caption 'an Adelaide' ends 9.83; snap next)
     (10.51, 1800, 2300, 0.44, 0),   # L3 cluster Rows A/B
     (11.56, 1800, 2300, 0.44, 0),   # hold (L3 start)
     (11.65, 2700, 2309, 0.88, 0),   # fleet punch ("nineteen" 1969)
     (12.30, 2700, 2309, 0.89, 0),   # fleet hold
     (13.35, 2700, 2309, 0.89, 0),   # fleet hold (LONDON tag dies 13.35; glide next)
     (13.89, 1800, 2300, 0.44, 0),   # L3 cluster (News of the World naming; Sun paper in view)
     (14.50, 1800, 2300, 0.44, 0),   # hold cluster
     (16.50, 1800, 2320, 0.45, 0),   # drift (motion in the long cluster hold)
     (17.79, 1800, 2300, 0.44, 0),   # hold (L4 start)
     (17.89, 1800, 2300, 0.44, 0),   # hold (YEAR_CARD 1985 at 17.89)
     (20.55, 900, 3109, 0.88, 0),    # fox_entrance punch ("Twentieth")
     (21.20, 900, 3109, 0.89, 0),    # fox hold
     (22.94, 900, 3109, 0.89, 0),    # fox hold ("launched" 22.94; tag dies 22.70; glide next)
     (23.50, 1800, 3100, 0.44, 0),   # L4/L5 cluster Rows B/C
     (24.49, 1800, 3100, 0.44, 0),   # hold (YEAR_CARD 1996 at 24.49)
     (25.95, 900, 3109, 0.88, 0),    # fox punch ("Fox" 25.95 — Fox News naming)
     (26.28, 900, 3109, 0.89, 0),    # fox hold (FOX NEWS tag dies 26.28; glide next)
     (27.09, 1800, 1100, 0.60, 0),   # map view (L5 "three continents")
     (27.62, 1800, 1100, 0.60, 0),   # map view hold (caption 'His empire' ends 27.62; snap next)
     (27.72, 2700, 3109, 0.88, 0),   # rinaldi punch (lands just before "three" 27.98)
     (28.60, 2700, 3109, 0.89, 0),   # rinaldi hold
     (29.91, 2700, 3109, 0.89, 0),   # rinaldi hold (THREE CONTINENTS tag dies 29.91; glide next)
     (31.39, 1800, 3900, 0.44, 0),   # L6 cluster Rows C/D
     (31.84, 1800, 3900, 0.44, 0),   # hold (YEAR_CARD 2011 at 31.84)
     (34.20, 900, 3909, 0.88, 0),    # shankbone punch ("hacking")
     (34.85, 900, 3909, 0.89, 0),    # shankbone hold (PHONE HACKING tag dies 35.99)
     (36.69, 2700, 3909, 0.88, 0),   # wapping punch ("shut") + CLOSED 2011 stamp
     (37.30, 2700, 3909, 0.89, 0),   # wapping hold
     (38.66, 2700, 3909, 0.89, 0),   # wapping hold (SHUT DOWN tag dies 38.66)
     (38.68, 2700, 3909, 0.89, 0),   # wapping hold (caption 'thousand and' starts 38.68; snap next)
     (38.78, 1800, 4700, 0.44, 0),   # L7 cluster Rows D/E (snap: no caption straddles the move)
     (39.69, 1800, 4700, 0.44, 0),   # hold (YEAR_CARD 2023 ends 41.02)
     (40.77, 900, 4709, 0.88, 0),    # fox_ticker punch ("seven")
     (41.40, 900, 4709, 0.89, 0),    # fox_ticker hold
     (43.49, 900, 4709, 0.89, 0),    # fox_ticker hold ("settle" 43.49 + SETTLED stamp)
     (44.23, 900, 4709, 0.89, 0),    # fox_ticker hold ("Dominion" 43.86)
     (46.33, 900, 4709, 0.89, 0),    # fox_ticker hold (STEPPED DOWN tag at 46.33)
     (48.08, 900, 4709, 0.89, 0),    # fox_ticker hold (STEPPED DOWN tag dies 48.08; glide next)
     (48.78, 2700, 4709, 0.88, 0),   # lachlan punch ("Lachlan")
     (49.40, 2700, 4709, 0.89, 0),   # lachlan hold
     (50.48, 2700, 4709, 0.89, 0),   # lachlan hold (SUCCESSION tag dies 50.48; glide next)
     (51.05, 2700, 4709, 0.89, 0),   # lachlan hold (caption 'over the' ends 51.05; snap next)
     (51.15, 1800, 4400, 0.44, 0),   # L8 tail / L9 cluster Rows C/D (cy 4400: Row B fully in frame)
     (52.00, 1800, 4400, 0.44, 0),   # hold (caption 'The man who' starts 52.09; snap next)
     (52.17, 2400, 1209, 0.88, 0),   # murdoch2015 punch ("man" 52.17)
     (52.80, 2400, 1209, 0.89, 0),   # murdoch2015 hold
     (53.61, 2400, 1209, 0.89, 0),   # murdoch2015 hold ("news" 53.61)
     (54.05, 2400, 1209, 0.89, 0),   # murdoch2015 hold (BECAME THE NEWS tag dies 54.05; snap next)
     (54.14, 1800, 3200, 0.30, 0),   # full board (CTA text fading in since 54.1)
     (58.10, 1800, 3200, 0.30, 0),
    ]
def cam(t):
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]

# tags: (photo key, text, t0, slot, dx, die). Slot is relative to the photo's
# screen box at draw time: below1 = photo bottom + 20px, below2 = + 80px,
# above = photo top - 70px. dx shifts the centred tag horizontally.
# Every t0 is an exact word start in voice/words.json. die = type_end + 0.7s
# read + 0.5s fade (explicit per tag so the camera never glides away from a
# punch while its tag is still alive — see OneCoin fix round 2).
TAGS = [
        ("wef2009", "THE MAN WHO OWNED THE NEWS", 0.0, "below1", 0, 2.38),
        ("melbourne1935", "MELBOURNE 1931", 6.45, "below1", 0, 7.90),
        ("wef2009", "RUPERT MURDOCH", 7.96, "below1", 0, 9.80),
        ("melbourne1935", "ADELAIDE", 9.28, "below1", 0, 10.84),
        ("fleet_street", "LONDON 1969", 11.65, "below1", 0, 13.35),
        ("fox_entrance", "TWENTIETH CENTURY FOX", 20.55, "below1", 0, 22.70),
        ("fox_entrance", "FOX NEWS 1996", 24.49, "below1", 0, 26.28),
        ("rinaldi", "THREE CONTINENTS", 27.98, "below1", 0, 29.91),
        ("shankbone2011", "PHONE HACKING", 34.20, "below1", 0, 35.99),
        ("wapping", "SHUT DOWN IN DAYS", 36.69, "below1", 0, 38.66),
        ("fox_ticker", "$787.5M SETTLEMENT", 40.77, "below1", 0, 42.79),
        ("fox_ticker", "STEPPED DOWN", 46.33, "below1", 0, 48.08),
        ("lachlan2018", "SUCCESSION", 48.78, "below1", 0, 50.48),
        ("murdoch2015", "BECAME THE NEWS", 52.17, "below1", 0, 54.05),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row (y=1320,
# x 300-3300); hub-and-spoke straight ropes from the wef2009 hub to every
# photo — the rail is the spoke distributor (hub -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A/C/D). Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # wef2009 -> murdoch2015 (hub row)
    ((1200, 1291), (1200, 1320), 0.0, 1.2),     # wef2009 -> rail
    ((2400, 1066), (2400, 1320), 52.17, 1.2),   # murdoch2015 -> rail (L9 beat)
    ((900, 1320), (900, 1714), 6.45, 1.2),      # rail -> melbourne1935
    ((2700, 1320), (2700, 1543), 11.65, 1.2),   # rail -> fleet_street
    ((900, 2086), (900, 2466), 17.79, 1.2),     # melbourne -> fox_entrance
    ((2700, 2257), (2700, 2286), 27.98, 1.2),   # fleet -> rinaldi
    ((900, 2934), (900, 3110), 31.39, 1.2),     # fox_entrance -> shankbone
    ((2700, 3114), (2700, 3301), 31.39, 1.2),   # rinaldi -> wapping
    ((900, 3890), (900, 3953), 40.77, 1.2),     # shankbone -> fox_ticker
    ((2700, 3699), (2700, 3860), 46.33, 1.2),   # wapping -> lachlan (draws at 'stepped')
    ((1164, 1900), (2436, 1900), 11.65, 1.2),   # cross-link Row A
    ((1164, 3500), (2386, 3500), 34.20, 1.2),   # cross-link Row C
    ((1164, 4300), (2386, 4300), 46.33, 1.2),   # cross-link Row D (draws at 'stepped')
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 800), 300, 300, 0.0, 0.5),     # wef2009 (hook)
    ((900, 1900), 220, 160, 6.45, 0.5),    # melbourne1935 (Melbourne)
    ((2700, 1900), 220, 300, 11.65, 0.5),  # fleet_street (1969)
    ((900, 2700), 260, 180, 20.55, 0.5),   # fox_entrance (Twentieth Century Fox)
    ((2700, 2700), 260, 340, 27.98, 0.5),  # rinaldi (three continents)
    ((900, 3500), 220, 340, 34.20, 0.5),   # shankbone2011 (hacking)
    ((2700, 3500), 260, 150, 36.69, 0.5),  # wapping (shut)
    ((900, 4300), 220, 320, 40.77, 0.5),   # fox_ticker (seven hundred)
    ((2700, 4300), 240, 360, 48.78, 0.5),  # lachlan2018 (Lachlan)
    ((2400, 800), 260, 200, 52.17, 0.5),   # murdoch2015 (became the news)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. ~2.5s each, at the moment each year is spoken.
YEAR_CARDS = [(5.18, 7.68, "1931"), (11.65, 14.15, "1969"),
              (17.89, 20.39, "1985"), (24.49, 26.99, "1996"),
              (31.84, 34.34, "2011"), (38.52, 41.02, "2023")]
# red bars: none — the $787.5M figure is a tag + a paper, and a screen-fixed
# bar at y 1000 would collide with the below1 tags of the tall portraits.
BARS = []
# No route line: the empire's three continents are shown by the map view at
# L5, not by a drawn route.
ROUTE = None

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
    # red route on the map, progressive draw (None for this short)
    if ROUTE is not None:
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
    # either photo column). P1/P2 sit LOW (4300/4600) so they stay below the
    # year-card band at every cluster cy (see LAYOUT comment).
    add(make_paper([('THE SUN', 36), ('NEWS OF THE WORLD', 36)], 700, 260), 1800, 4600, 0, 11.56, "make_paper", 700, 260)
    add(make_paper([('FOX BROADCASTING', 36), ('LAUNCHED 1986', 36)], 700, 260), 1800, 4900, 0, 17.79, "make_paper", 700, 260)
    add(make_paper([('$787.5 MILLION', 36), ('DOMINION SETTLEMENT', 36)], 600, 260), 1800, 4300, 0, 41.13, "make_paper", 600, 260)
    add(make_paper([('MURDOCH FAMILY TRUST', 36), ('FOUR CHILDREN', 36)], 600, 300), 1800, 5200, 0, 47.35, "make_paper", 600, 300)
    add(make_paper([('STEPPED DOWN', 36), ('SEPTEMBER 2023', 36)], 700, 300), 1800, 5900, 0, 46.33, "make_paper", 700, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. fleet_street appears at 9.28 ("Adelaide") so
    # its 11.65 punch lands 2.37s after fade-in, not 0.09s after line start.
    add(make_card(IMG["wef2009"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["wef2009"]["h"])
    add(make_card(IMG["murdoch2015"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["murdoch2015"]["h"])
    add(make_card(IMG["melbourne1935"], 500), 900, 1900, 2, 4.89, "make_card", 500, PHOTO["melbourne1935"]["h"])
    add(make_card(IMG["fleet_street"], 500), 2700, 1900, -2, 9.28, "make_card", 500, PHOTO["fleet_street"]["h"])
    add(make_card(IMG["fox_entrance"], 600), 900, 2700, 2, 17.79, "make_card", 600, PHOTO["fox_entrance"]["h"])
    add(make_card(IMG["rinaldi"], 600), 2700, 2700, -2, 27.09, "make_card", 600, PHOTO["rinaldi"]["h"])
    add(make_card(IMG["shankbone2011"], 500), 900, 3500, 2, 31.39, "make_card", 500, PHOTO["shankbone2011"]["h"])
    add(make_card(IMG["wapping"], 600), 2700, 3500, -2, 31.39, "make_card", 600, PHOTO["wapping"]["h"])
    add(make_card(IMG["fox_ticker"], 500), 900, 4300, 2, 38.42, "make_card", 500, PHOTO["fox_ticker"]["h"])
    add(make_card(IMG["lachlan2018"], 600), 2700, 4300, -2, 47.35, "make_card", 600, PHOTO["lachlan2018"]["h"])
    # Two verdict stamps, both on place photos, never bodies. Both persist.
    # CLOSED 2011 on the Wapping building (the paper shut down in days);
    # SETTLED on the Fox News ticker card (Dominion settled, NO admission of
    # liability — "settled", never "guilty").
    return [(make_stamp("CLOSED 2011"), (2700, 3500), -12, 36.69, None),
            (make_stamp("SETTLED"), (900, 4300), -12, 43.49, None)]
SHAKE_TIMES = (36.69, 43.49)  # stamp slams: CLOSED 2011 + SETTLED; shake 0.35 s, RGB split 0.2 s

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
