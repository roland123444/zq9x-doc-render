"""Northern Bank robbery — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Lincoln vertical short engine
(projects/shorts-lincoln/board_engine.py), itself forked from the Jack the
Ripper vertical short engine, itself forked from the Jack the Ripper LONG's
board_engine.py. ONE continuous camera over one 3600x6400 board world (9:16
exactly — compact, no strips), typewriter tags, red rope network, red
stamps, YEAR_CARD, CTA end card. NO warning/disclaimer/chapter/thesis code
— deleted, not left dead. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/northern-bank-s1/
(BEAT-NOTES.md, STATE.md, script.txt). Voice 52.13s, film DUR 54.2s = 1,626
frames. 14 photos, each once; belfast_map is the feathered background map,
not a card. One YEAR_CARD (2004 at L2), two stamps ("£26.5 MILLION" on the
van at L6, "NEVER CONVICTED" on the PSNI photo at L8). NO KILLED stamp —
nobody was killed in this robbery. No portraits of Chris Ward / Kevin
McMullan exist as usable real photos (private individuals, victims) — they
are named on a document card, never fabricated. The van photo is a stock
white Ford Transit, tagged "WHITE VAN — ILLUSTRATION", never presented as
the actual getaway vehicle. The IRA is named only as the police's claim
plus the denial, never as established fact on screen or in the voice.

ADAPTATION NOTES (machinery kept from the Lincoln vertical engine):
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
    it) + cross-links. Every rope draws progressively on its photo's beat.
    Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: on PLACE/EVENT photos only, never bodies. Each stamp's t0
    must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page. Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail. No KILLED stamp (nobody was killed).
No card may state "IRA robbery" as fact.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    hq="hq.jpg", city_hall="city_hall.jpg",
    belfast_night="belfast_night.jpg", poleglass="poleglass.jpg",
    downpatrick="downpatrick.jpg", upper_queen="upper_queen.jpg",
    banknotes="banknotes.jpg", vault="vault.jpg",
    donegall_square="donegall_square.jpg", van="van.jpg",
    royal_avenue="royal_avenue.jpg", notes2="notes2.jpg",
    psni="psni.jpg", donegall_south="donegall_south.jpg",
    belfast_map="belfast_map.jpg").items()}
# No crops: every source photo is used whole. PHOTO heights below are
# computed from the real image aspect so audit and draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 54.2  # 1,626 frames; voice 52.13 + 2.07 tail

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (50.2-54.2)
CTA_TITLE = "NORTHERN BANK"   # red serif title
CTA_SUB1 = "THE NORTHERN BANK ROBBERY"  # mono (600px at 40pt — fits)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (839px — fits)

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
# Layout: hub row y~800 — hq (700w) at (1200,800), city_hall (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# Row A: belfast_night (L2 night) / poleglass (L2 McMullan home)
# Row B: downpatrick (L2/L3 Ward home) / upper_queen (L4 bus stop)
# Row C: banknotes (L4 £1m test) / vault (L5 crates / bullion bay)
# Row D: donegall_square (L3 went to work) / van (L6 white van)
# Row E: royal_avenue (L5 wheeled out) / notes2 (L7 new notes)
# Row F: psni (L8 police) / donegall_south (closing cluster)
LAYOUT = [
    ("hq", 1200, 800, 700), ("city_hall", 2400, 800, 600),
    ("belfast_night", 900, 1900, 600), ("poleglass", 2700, 1900, 550),
    ("downpatrick", 900, 2700, 600), ("upper_queen", 2700, 2700, 600),
    ("banknotes", 900, 3500, 500), ("vault", 2700, 3500, 600),
    ("donegall_square", 900, 4300, 600), ("van", 2700, 4300, 600),
    ("royal_avenue", 900, 5100, 600), ("notes2", 2700, 5100, 500),
    ("psni", 900, 5900, 550), ("donegall_south", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: belfast_map (1079x912, aspect 1.183) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1600*912/1079
# = 1352. Board px, NOT R-multiplied: a map of world width 1600 occupies
# 1600 board px. Covers x 1000-2600, y 235-1587 (centre (1800, 911)) —
# behind the hq+city_hall hub row, ending above Row A.
MAP_KEY = "belfast_map"
MAP_CX, MAP_CY = 1800, 911
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1352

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
    # Map hub background (belfast_map, feathered behind the top area).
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
# while the camera is still on the photo. A pre-key ~0.3s before each
# punch (biased toward the punch target, z~0.8) puts the camera most of
# the way there by trigger+0.15, so the (d)/(n) checks at trigger+0.15
# see the photo big and in frame. Cluster holds z=0.43, cx=1800 (both
# columns + papers fully in frame). Final pull-back to full board z=0.30.
# NEVER FROZEN: drift keys ~4s apart (max key gap 3.09s).
# Deliberate skips: the L2 hostage beat holds ONE punch (poleglass, the
# McMullan home, 8.92-11.0) for both names — Chris Ward and Kevin McMullan
# are named together on the document card; downpatrick (Ward's home) is
# punched at L3 "families" (13.17) instead.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hq+city_hall hub row + hook
     (0.60, 1500, 1100, 0.70, 0),    # pre-hq
     (0.90, 1200, 1224, 0.85, 0),    # hq punch (Northern)
     (1.5, 1200, 1224, 0.86, 0),     # hq hold
     (1.65, 2400, 1224, 0.85, 0),    # city_hall punch (Belfast)
     (2.3, 2400, 1224, 0.86, 0),     # city_hall hold
     (4.59, 1800, 1100, 0.50, 0),    # L1 end pull-back to top row
     (4.75, 1350, 1800, 0.70, 0),    # pre-night
     (5.05, 900, 2324, 0.88, 0),     # belfast_night punch (night, ON line start)
     (5.9, 900, 2324, 0.89, 0),      # night hold
     (7.5, 900, 2310, 0.89, 0),      # night drift (year card 2004 on screen)
     (8.60, 2100, 2300, 0.80, 0),    # pre-poleglass
     (8.92, 2700, 2300, 0.90, 0),    # poleglass punch (families)
     (11.0, 2700, 2290, 0.90, 0),    # poleglass hold (Chris + Kevin named here)
     (12.5, 1800, 3000, 0.55, 0),    # L3 glide down
     (12.85, 1200, 2900, 0.80, 0),   # pre-downpatrick
     (13.17, 900, 3124, 0.88, 0),    # downpatrick punch (families die)
     (13.9, 900, 3124, 0.89, 0),     # downpatrick hold
     (15.20, 1350, 4100, 0.70, 0),   # pre-donegall
     (15.51, 900, 4724, 0.88, 0),    # donegall_square punch (morning)
     (16.36, 900, 4710, 0.89, 0),    # donegall hold (work)
     (17.0, 1800, 3100, 0.43, 0),    # L4 cluster (arrives before caption 22)
     (20.35, 1800, 3100, 0.45, 0),   # L4 cluster drift end: slow 0.43->0.45 push-in, camera settled (one free caption band, slot 20) through captions 22-25; replaces the 17.0->20.3 glide whose zoom swept the free band
     (20.55, 900, 3860, 1.0, 0),     # banknotes punch (0.2s whip; settled before "bag" 21.32; caption 25's samples sit at whip start/mid/end, all sharing slot 20)
     (22.6, 900, 3860, 1.0, 0),      # banknotes hold (through "million pounds")
     (22.85, 2100, 2900, 0.80, 0),   # pre-upper_queen (0.25s glide 22.6->22.85: donegall clears slot 1 by caption 29's first sample 22.72, vault still off-frame)
     (23.25, 2700, 3124, 0.88, 0),   # upper_queen punch (bus)
     (23.9, 2700, 3124, 0.89, 0),    # upper_queen hold
     (25.21, 1800, 3900, 0.55, 0),   # L5 glide
     (28.30, 2200, 3700, 0.70, 0),   # pre-vault
     (28.62, 2700, 3924, 0.88, 0),   # vault punch (crates)
     (29.3, 2700, 3924, 0.89, 0),    # vault hold
     (30.45, 1350, 4900, 0.70, 0),   # pre-royal
     (30.79, 900, 5524, 0.88, 0),    # royal_avenue punch (wheeled)
     (31.5, 900, 5524, 0.89, 0),     # royal hold
     (33.86, 2200, 4500, 0.78, 0),   # pre-van (L6 glide)
     (34.21, 2700, 4724, 0.88, 0),   # van punch (van)
     (35.0, 2700, 4724, 0.89, 0),    # van hold
     (36.88, 2700, 4710, 0.90, 0),   # van drift (£26.5 MILLION stamp slams)
     (39.0, 2700, 4700, 0.90, 0),    # van drift 2 (no alarm)
     (40.68, 1800, 5100, 0.55, 0),   # L7 glide
     (41.20, 2200, 5300, 0.82, 0),   # pre-notes2
     (41.5, 2700, 5500, 0.95, 0),    # notes2 punch (new)
     (42.2, 2700, 5500, 0.95, 0),    # notes2 hold
     (43.09, 2700, 5490, 0.95, 0),   # notes2 drift (serial)
     (44.10, 1350, 5900, 0.80, 0),   # pre-psni
     (44.43, 900, 6300, 0.90, 0),    # psni punch (police)
     (45.17, 900, 6300, 0.91, 0),    # psni hold
     (47.0, 900, 6290, 0.91, 0),     # psni drift (denied)
     (48.91, 900, 6280, 0.92, 0),    # psni drift 2 (NEVER CONVICTED stamp slams)
     (50.2, 1800, 5800, 0.43, 0),    # L9 cluster Rows E/F (Watch)
     (52.0, 1800, 5800, 0.43, 0),    # cluster hold
     (53.0, 1800, 4500, 0.36, 0),    # slow pull-back to full board
     (54.2, 1800, 3200, 0.30, 0),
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
# Tag 1 dx=+150 keeps the hook tag in frame while the camera is still
# arriving on the hq punch at t0+0.4.
TAGS = [
        ("hq", "NO ONE BROKE INTO THE BANK", 0.0, "below1", 150),
        ("belfast_night", "19 DECEMBER 2004 · NIGHT", 5.05, "below1", 0),
        ("poleglass", "FAMILIES TAKEN HOSTAGE", 8.92, "below1", 0),
        ("downpatrick", "WARD'S HOME · DOWNPATRICK", 13.17, "below1", 0),
        ("banknotes", "£1 MILLION · THE TEST", 21.32, "below1", 0),
        ("upper_queen", "UPPER QUEEN STREET", 23.25, "below1", 0),
        ("vault", "CRATES OF BANKNOTES", 28.62, "below1", 0),
        ("van", "WHITE VAN — ILLUSTRATION", 34.21, "below1", 0),
        ("notes2", "NEW NOTES · SERIAL NUMBERS", 41.5, "below1", 0),
        ("psni", "THE POLICE BLAMED THE I R A", 44.43, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A and one at Row F. A rope's t0 is the later of the
# two photos it joins. Endpoints sit on photo rect edges (border 14) so
# the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # hq -> city_hall
    ((1200, 1047), (1200, 1320), 0.0, 1.2),     # hq -> rail
    ((900, 1320), (900, 1661), 5.05, 1.2),      # rail -> belfast_night
    ((2700, 1320), (2700, 1680), 8.92, 1.2),    # rail -> poleglass
    ((1214, 1900), (2411, 1900), 8.92, 1.2),    # cross-link Row A
    ((900, 2139), (900, 2486), 13.17, 1.2),     # belfast_night -> downpatrick
    ((2700, 2120), (2700, 2491), 23.25, 1.2),   # poleglass -> upper_queen
    ((1214, 2700), (2386, 2700), 21.32, 1.2),   # cross-link Row B
    ((900, 2914), (900, 3187), 21.32, 1.2),     # downpatrick -> banknotes
    ((2700, 2909), (2700, 3261), 28.62, 1.2),   # upper_queen -> vault
    ((900, 3813), (900, 4061), 21.32, 1.2),     # banknotes -> donegall_square
    ((1164, 3500), (2386, 3500), 25.21, 1.2),   # cross-link Row C
    ((2700, 3739), (2700, 4111), 34.21, 1.2),   # vault -> van
    ((900, 4539), (900, 4918), 30.79, 1.2),     # donegall_square -> royal_avenue
    ((2700, 4489), (2700, 4925), 41.5, 1.2),    # van -> notes2
    ((900, 5282), (900, 5703), 44.43, 1.2),     # royal_avenue -> psni
    ((2700, 5275), (2700, 5553), 44.43, 1.2),   # notes2 -> donegall_south
    ((1189, 5900), (2436, 5900), 50.47, 1.2),   # cross-link Row F
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 800), 300, 280, 0.90, 0.5),    # hq (Northern Bank)
    ((900, 1900), 260, 200, 5.25, 0.5),    # belfast_night (night)
    ((900, 2700), 260, 200, 13.17, 0.5),   # downpatrick (families die)
    ((900, 4300), 260, 200, 14.43, 0.5),   # donegall_square (threat)
    ((900, 3500), 200, 280, 21.75, 0.5),   # banknotes (million)
    ((2700, 4300), 260, 170, 34.21, 0.5),  # van (white van)
    ((900, 5900), 240, 170, 44.43, 0.5),   # psni (police)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "2004" at L2 (spoken "two" 6.75). ~2.5s. The only year
# spoken in the script (no 2005/2008/2014), so one card only.
YEAR_CARDS = [(6.75, 9.25, "2004")]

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
    # either photo column). "CHRIS WARD / KEVIN McMULLAN" names the two
    # officials: no usable real portraits exist (private individuals,
    # victims), so they are named on a document card, never fabricated.
    add(make_paper([('19 DECEMBER 2004', 36)], 500, 220), 1800, 2300, 0, 5.05, "make_paper", 500, 220)
    add(make_paper([('CHRIS WARD', 36), ('KEVIN McMULLAN', 36)], 500, 260), 1800, 1500, 0, 9.47, "make_paper", 500, 260)  # moved up from (1800,3100): tag4 swept across it during the 16.36->17.0 whip; at (1800,1500) it sits on the map above Row A, clear of the rail (y1320) and of every tag sweep
    add(make_paper([('DRESSED AS RUBBISH', 36)], 500, 220), 1800, 3900, 0, 32.51, "make_paper", 500, 220)
    add(make_paper([('TWO TRIPS', 36), ('NO ALARM', 36)], 500, 260), 1800, 4700, 0, 35.39, "make_paper", 500, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["hq"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["hq"]["h"])
    add(make_card(IMG["city_hall"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["city_hall"]["h"])
    add(make_card(IMG["belfast_night"], 600), 900, 1900, 2, 5.05, "make_card", 600, PHOTO["belfast_night"]["h"])
    add(make_card(IMG["poleglass"], 550), 2700, 1900, -2, 5.05, "make_card", 550, PHOTO["poleglass"]["h"])
    add(make_card(IMG["downpatrick"], 600), 900, 2700, 2, 5.05, "make_card", 600, PHOTO["downpatrick"]["h"])
    add(make_card(IMG["upper_queen"], 600), 2700, 2700, -2, 18.12, "make_card", 600, PHOTO["upper_queen"]["h"])
    add(make_card(IMG["banknotes"], 500), 900, 3500, 2, 18.12, "make_card", 500, PHOTO["banknotes"]["h"])
    add(make_card(IMG["vault"], 600), 2700, 3500, -2, 25.21, "make_card", 600, PHOTO["vault"]["h"])
    add(make_card(IMG["donegall_square"], 600), 900, 4300, 2, 12.12, "make_card", 600, PHOTO["donegall_square"]["h"])
    add(make_card(IMG["van"], 600), 2700, 4300, -2, 33.86, "make_card", 600, PHOTO["van"]["h"])
    add(make_card(IMG["royal_avenue"], 600), 900, 5100, 2, 25.21, "make_card", 600, PHOTO["royal_avenue"]["h"])
    add(make_card(IMG["notes2"], 500), 2700, 5100, -2, 40.68, "make_card", 500, PHOTO["notes2"]["h"])
    add(make_card(IMG["psni"], 550), 900, 5900, 2, 44.35, "make_card", 550, PHOTO["psni"]["h"])
    add(make_card(IMG["donegall_south"], 500), 2700, 5900, -2, 44.35, "make_card", 500, PHOTO["donegall_south"]["h"])
    # Two stamps, both on place/event photos, never bodies. Both persist.
    # NO KILLED stamp — nobody was killed in this robbery.
    return [(make_stamp("£26.5 MILLION"), (2700, 4300), -12, 36.88, None),   # the van — the total lands
            (make_stamp("NEVER CONVICTED"), (900, 5900), -12, 48.91, None)]  # the police — never convicted

SHAKE_TIMES = (36.88, 48.91)  # stamp slams: £26.5 MILLION (total) + NEVER CONVICTED (convicted); shake 0.35 s, RGB split 0.2 s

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
