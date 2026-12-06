"""Dunbar Armored Robbery — SHORT (vertical 9:16, #22 in the doc-shorts run).

Forked from the Robert Downey Jr. short engine (projects/shorts-robert-
downey-jr/board_engine.py), itself forked from the Lincoln short engine. ONE
continuous camera over one 3600x6400 board world (9:16 exactly — compact, no
strips), typewriter tags, red rope network, CAUGHT stamp, YEAR_CARDs, CTA
end card. NO warning/disclaimer/chapter/thesis code — deleted, not left dead.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/dunbar-s1/
(BEAT-NOTES.md + script.txt + voice, 2026-12-06). Voice 56.59s, film DUR
58.6s = 1,758 frames. 11 photos, each once; LA 1909 bird's-eye map (LOC,
public domain) is the feathered background map. Two YEAR_CARDs (1997 at L2,
2001 at L8). One stamp: CAUGHT on the courthouse (sentenced). NO KILLED
stamp — nobody was killed or injured (no shots fired). NO long exists for
this topic — claims researched fresh from Wikipedia "Dunbar Armored robbery"
(citing LA Times); see BEAT-NOTES.md. NO free portrait of Allen Pace exists
— NEVER generate a fake photo of him; the short uses a name tag + document
paper instead. "Largest cash robbery" is past-tense ONLY ("was the largest"
at the time — surpassed by the 2024 Easter Sunday heist); the build never
puts "largest ever" on screen unqualified. Generated illustrations are
objects only (vault, keys, cash loading, prison bars); portraits/places
are real photos (licences in ASSETS.md).

ADAPTATION NOTES (machinery kept from the Ripper vertical engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. Red marks/pins/strings/stamps and the cream
    paper stay — red is annotation, not a photo.
 3. On-screen photo width = wworld * z — the long's card_M scales image px
    by 1/R into world units, then world_M scales by z. (The pilot brief's
    "wworld*R*z" overstates this 2x and is NOT used — found while building
    the Ripper short; every punch-in zoom here uses the true formula.)
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1, photo screen half-height + 20px).
    Type at 22 chars/s, fade at t0+3.0. Font Courier Prime Bold 38. A tag
    box counts only when ENTIRELY off-frame (strict rule) — loose margins
    hid off-frame collisions. Tag boxes are clamped horizontally so a tag
    never renders clipped at a frame edge (Alexander fix).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + one cross-link. Every rope draws progressively on its
    photo's beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=500 (cy = cy_photo + 460/z — the
    tall portraits are 850-1020 world units high, so centre-at-600 left the
    row-below photo 90% visible but clipped at the bottom edge; at y=500
    the neighbour below is FULLY in frame), z chosen so the subject is
    >=432px wide on screen (screen width = wworld * z). Cluster holds:
    z=0.43, cx=1800. Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: CAUGHT on the courthouse (the sentencing), never bodies.
    Each stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).
10. CTA (Taylor Swift v2 fix): the title is SERIF 100; SUB1 is wrapped
    into TWO mono-40 lines (title y700, sub1a y880, sub1b y950, sub2 y1030).
    Audit gate (s): every CTA line <=1000px wide with >=40px margins.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any film still / TV still / poster (not free).
Tags type at 22 chars/s. No child, no blood close-up, no bodies, no gore,
no sexual detail. No fake photo of Allen Pace — ever.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    dunbar_truck="dunbar_truck.jpg", la_skyline="la_skyline.jpg",
    mateo_street="mateo_street.jpg", uhaul="uhaul.jpg",
    vault="vault.jpg", keys="keys.jpg",
    cash_loading="cash_loading.jpg", cash_straps="cash_straps.jpg",
    forsale="forsale.jpg", courthouse="courthouse.jpg",
    prison_bars="prison_bars.jpg",
    la_map_1909="la_map_1909.jpg").items()}
# Crops: none. PHOTO heights below are measured from the real image aspect
# so audit and draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.6  # 1,758 frames; voice 56.59 + 2.01 tail (film 58.6s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.6-58.6)
CTA_TITLE = "DUNBAR"   # red serif title, SERIF 100
CTA_SUB1A = "THE INSIDE MAN WHO STOLE"  # mono 40
CTA_SUB1B = "$18.9 MILLION"  # mono 40
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono 40 (839px, spoken in L9 + on screen)
# Back-compat single-line alias (audit reads the split lines).
CTA_SUB1 = CTA_SUB1A + " " + CTA_SUB1B

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels).
# Layout: hub row y~800 — dunbar_truck (700w) at (1200,800), la_skyline
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-D y 1950-5250,
# prison_bars alone at (900,5950). la_map_1909 is the background (build_bg),
# NOT a card — it is NOT in LAYOUT (the audit's rope-connectivity hub is
# dunbar_truck, not the map). World heights h are measured from the real
# image aspect at import.
LAYOUT = [
    ("dunbar_truck", 1200, 800, 700), ("la_skyline", 2400, 800, 600),
    ("mateo_street", 900, 1950, 600), ("uhaul", 2700, 1950, 600),
    ("vault", 900, 3050, 600), ("keys", 2700, 3050, 550),
    ("cash_loading", 900, 4150, 600), ("cash_straps", 2700, 4150, 600),
    ("forsale", 900, 5250, 550), ("courthouse", 2700, 5250, 600),
    ("prison_bars", 900, 5950, 550),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: la_map_1909 (3840x2323, aspect 1.653) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1600*2323/3840
# = 968. Board px, NOT R-multiplied: a map of world width 1600 occupies
# 1600 board px. Covers x 1000-2600, y 235-1203 (centre (1800, 719)) — behind
# the Dunbar truck + LA skyline hub row, ending above Row A.
MAP_KEY = "la_map_1909"
MAP_CX, MAP_CY = 1800, 719
MAP_CX, MAP_CY = 1800, 892
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 968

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
    # Map hub background (la_map_1909, feathered behind the top area).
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
# (photo centre at screen y=500, cy = cy_photo + 460/z); a short hold key
# follows each fast punch so the tag types while the camera is still on the
# photo. Cluster holds z=0.43, cx=1800 (two-column clusters need z<=0.43 for
# both columns to fit fully in frame). Final pull-back to full board z=0.30.
# NEVER FROZEN: drift keys ~4s apart (max key gap 3.4s).
# Deliberate skips: mateo_street is punched at its L2 naming ("Dunbar", 7.89)
# AND at L4 ("fired", 22.59) — same card, camera revisit, not a reuse.
# cash_straps is punched once, at L7 ("original", 43.56) — the L9 revisit
# punch was removed (audit fix 2): a punch->cluster transition mid-caption
# shares no free caption band, so the L9 cluster comes straight from the
# prison hold and cash_straps is visible in it for "five"/"missing".
# The L6 "vault" (35.72) is NOT re-punched — vault was punched at its L3
# naming ("Allen", 14.47); a whip up to Row B and back inside 1s would break
# the L6 hold. The L8 "broker" (44.99) is NOT re-punched — forsale was
# punched at "real" (41.96) 3s earlier.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.50, 1200, 1341, 0.85, 0),    # truck punch (biggest)
     (1.1, 1200, 1341, 0.86, 0),     # truck hold
     (3.62, 2400, 1323, 0.88, 0),    # skyline punch (stop — uhaul/mateo not yet on the board, so no caption band is blocked)
     (4.0, 2400, 1323, 0.89, 0),     # skyline hold
     (4.6, 1650, 1000, 0.50, 0),     # L2 pull-back to hub row (z 0.50: truck+skyline+mateo all fully in frame)
     (6.9, 1800, 1500, 0.60, 0),     # middle glide down (keeps a free caption band in L2/L3)
     (7.89, 900, 2473, 0.88, 0),     # mateo punch (Dunbar)
     (8.5, 900, 2473, 0.89, 0),      # mateo hold
     (9.01, 1800, 1900, 0.43, 0),    # Row A cluster (Los Angeles — z 0.43 fits both columns fully in frame; S1 caption band free)
     (10.5, 1800, 1900, 0.44, 0),    # Row A cluster drift
     (11.5, 2700, 2000, 0.60, 0),    # glide toward uhaul
     (12.67, 2700, 2473, 0.88, 0),   # uhaul punch (U-Haul)
     (13.3, 2700, 2473, 0.89, 0),    # uhaul hold
     (13.9, 1800, 2900, 0.55, 0),    # L3 glide toward vault
     (14.47, 900, 3573, 0.88, 0),    # vault punch (Allen)
     (15.1, 900, 3573, 0.89, 0),     # vault hold
     (17.0, 900, 3560, 0.89, 0),     # vault drift (photographing)
     (19.0, 900, 3560, 0.90, 0),     # vault drift 2 (timing / vault)
     (21.5, 1800, 2500, 0.55, 0),    # L4 glide toward mateo
     (22.59, 900, 2473, 0.88, 0),    # mateo revisit punch (fired)
     (23.2, 900, 2473, 0.89, 0),     # mateo hold
     (26.0, 1800, 2900, 0.55, 0),    # L5 glide toward keys
     (27.71, 2700, 3573, 0.88, 0),   # keys punch (house)
     (28.3, 2700, 3573, 0.89, 0),    # keys hold
     (30.5, 2700, 3560, 0.89, 0),    # keys drift (keys / cafeteria)
     (33.9, 1800, 3900, 0.55, 0),    # L6 glide toward cash_loading
     (34.97, 900, 4673, 0.88, 0),    # cash_loading punch (tied)
     (35.6, 900, 4673, 0.89, 0),     # cash_loading hold
     (36.5, 900, 4660, 0.89, 0),     # cash_loading drift (shot — tag 6 types here)
     (39.5, 1800, 4200, 0.43, 0),    # L7 cluster Rows C
     (41.96, 900, 5773, 0.88, 0),    # forsale punch (real)
     (42.6, 900, 5773, 0.89, 0),     # forsale hold
     (43.56, 2700, 4673, 0.88, 0),   # cash_straps punch (original)
     (44.1, 2700, 4673, 0.89, 0),    # cash_straps hold
     (46.0, 1800, 5200, 0.55, 0),    # L8 glide toward courthouse
     (48.0, 1800, 5300, 0.43, 0),    # L8 cluster Rows D (2001 year card over this)
     (49.46, 2700, 5773, 0.88, 0),   # courthouse punch (sentenced) + CAUGHT stamp
     (50.0, 2700, 5773, 0.89, 0),    # courthouse hold
     (50.45, 900, 6473, 0.88, 0),    # prison punch (years)
     (51.0, 900, 6473, 0.89, 0),     # prison hold
     (51.7, 1800, 5500, 0.43, 0),    # L9 cluster Rows D/E (straight from the prison hold — no revisit punch; S1 stays free through captions 69/70)
     (53.75, 1800, 5500, 0.43, 0),   # hold the cluster through caption ('fourteen' ends 53.62)
     (55.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board (CTA text appears at 54.6 over the settling board)
     (58.6, 1800, 3200, 0.30, 0),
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
# screen box at draw time: below1 = photo bottom + 20px. dx shifts the
# centred tag horizontally. Every t0 is an exact word start in voice/words.json.
# Tag 2 anchors mateo_street (the robbery site, date tag); tag 4 re-anchors
# mateo_street on the revisit punch; tag 8 anchors prison_bars (the sentence)
# at "years" (50.45) so it types while the camera is settled on the prison,
# not sliding off the courthouse.
TAGS = [
        ("dunbar_truck", "THE INSIDE MAN", 0.0, "below1", 0),
        ("mateo_street", "12 SEPTEMBER 1997", 4.85, "below1", 0),
        ("vault", "ALLEN PACE — SAFETY INSPECTOR", 14.47, "below1", 0),
        ("mateo_street", "FIRED THE DAY BEFORE", 22.59, "below1", 0),
        ("keys", "THE ALIBI — A HOUSE PARTY", 27.71, "below1", 0),
        ("cash_loading", "NO SHOT FIRED", 37.11, "below1", 0),
        ("cash_straps", "THE ORIGINAL STRAPS", 43.56, "below1", 0),
        ("prison_bars", "24 YEARS", 50.45, "below1", 0),
        ("cash_straps", "$13.9M STILL MISSING", 51.47, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row (y=1450,
# x 300-3300) + hub rope + hub spokes + rail spokes + vertical chains down
# each column (each photo linked to the one above it) + one cross-link at
# Row A (y=1950). A rope's t0 is the later of the two photos it joins.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # truck -> skyline (hub row)
    ((1200, 1077), (1200, 1450), 0.0, 1.2),     # truck -> rail
    ((2400, 1013), (2400, 1450), 0.0, 1.2),     # skyline -> rail
    ((900, 1450), (900, 1736), 4.64, 1.2),      # rail -> mateo_street
    ((2700, 1450), (2700, 1711), 4.64, 1.2),    # rail -> uhaul
    ((900, 2164), (900, 2836), 13.90, 1.2),     # mateo -> vault
    ((2700, 2189), (2700, 2853), 26.46, 1.2),   # uhaul -> keys
    ((900, 3264), (900, 3936), 33.83, 1.2),     # vault -> cash_loading
    ((2700, 3247), (2700, 3924), 38.44, 1.2),   # keys -> cash_straps
    ((900, 4364), (900, 4869), 38.44, 1.2),     # cash_loading -> forsale
    ((2700, 4376), (2700, 4836), 44.92, 1.2),   # cash_straps -> courthouse
    ((900, 5631), (900, 5753), 44.92, 1.2),     # forsale -> prison_bars
    ((1214, 1950), (2386, 1950), 4.64, 1.2),    # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 800), 300, 280, 0.09, 0.5),    # dunbar_truck (biggest)
    ((2400, 800), 260, 200, 3.62, 0.5),    # la_skyline (stop — draws on the skyline punch)
    ((900, 3050), 260, 200, 20.19, 0.5),   # vault (vault)
    ((2700, 4150), 260, 200, 43.94, 0.5),  # cash_straps (straps — the red oval lands on the strap)
    ((2700, 5250), 260, 380, 49.46, 0.5),  # courthouse (sentenced)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. t0 is the start of the spoken year phrase:
# 1997 "nineteen" 5.87 ("nineteen" also occurs at 11.33 = "nineteen million",
# no card); 2001 "two" 47.91 ("two" also occurs at 40.19 = "two years later",
# no card). ~2.5s each.
YEAR_CARDS = [(5.57, 8.07, "1997"), (47.61, 49.46, "2001")]  # 2001 ends
# the instant the CAUGHT stamp slams (49.46) — the card at full opacity
# sat on top of the stamp + oval (proof v1 frame 49.61); the card still
# covers "two" (47.91) with 1.15 s at full opacity after it.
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
    life = 1 - ss((t-t0-3.0)/.5)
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
    # Clamp horizontally so the tag never renders clipped at a frame edge:
    # tags follow their anchor photo as the camera pulls away, and a wide tag
    # centred on an edge photo would otherwise slide half off-screen while
    # still fully opaque (Alexander proof v1: tag 1 at 3.5s, tag 4 at 16.0s,
    # tag 7 at 35.8s). The clamped box is what the audit sees too (shared
    # geometry), so the tag-vs-photo/caption screens stay exact.
    bw = box[2] - box[0]
    if bw < W:
        if box[0] < 0:
            box = (0, box[1], bw, box[3])
        elif box[2] > W:
            box = (W - bw, box[1], W, box[3])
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
        life = 1 - ss((t-t0-3.0)/.5)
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
    # end card (TITLE/CTA): dim board + title + CTA lines, fade to black.
    # Wrapped SUB1 (Taylor Swift v2 fix): title y700 (SERIF 100), sub1a
    # y880, sub1b y950, sub2 y1030 — every line <=1000px, >=40px margins.
    if t > CTA_T:
        a = ss((t-CTA_T)/.6); fade = 1 - ss((t-(DUR-0.6))/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 700, CTA_TITLE, font(SERIF, 100), RED+(al,))
        text_center(d, 880, CTA_SUB1A, font(MONO, 40), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB1B, font(MONO, 40), (220, 220, 212, al))
        text_center(d, 1030, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column). "SIX MEN" sits at y=1750, clear of the rail
    # (y=1450), the mateo top (1736, no x-overlap) and the 1997 year-card box
    # during the L2 glide (at y=1250 it swept through the band at 7.3-7.4). NO L6 paper: it would sit at
    # (1800,4700) and sweep through the 2001 year-card box during the L8
    # cluster (48.0) — L6 is carried by tag 6 + the cash_loading punch.
    # "ONLY $5M / EVER FOUND" is the L9 paper; the tag carries "$13.9M
    # STILL MISSING" so the two never duplicate each other.
    add(make_paper([('SIX MEN · 30 MINUTES', 36)], 500, 220), 1800, 1750, 0, 4.64, "make_paper", 500, 220)
    add(make_paper([('TAMPERING WITH', 36), ('COMPANY VEHICLES', 36)], 550, 260), 1800, 2500, 0, 20.93, "make_paper", 550, 260)
    add(make_paper([('12:30 AM —', 36), ('LUNCH BREAK', 36)], 550, 260), 1800, 3600, 0, 26.46, "make_paper", 550, 260)
    add(make_paper([('ONLY $5M', 36), ('EVER FOUND', 36)], 550, 260), 1800, 5950, 0, 51.23, "make_paper", 550, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["dunbar_truck"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["dunbar_truck"]["h"])
    add(make_card(IMG["la_skyline"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["la_skyline"]["h"])
    add(make_card(IMG["mateo_street"], 600), 900, 1950, 2, 4.64, "make_card", 600, PHOTO["mateo_street"]["h"])
    add(make_card(IMG["uhaul"], 600), 2700, 1950, -2, 4.64, "make_card", 600, PHOTO["uhaul"]["h"])
    add(make_card(IMG["vault"], 600), 900, 3050, 2, 13.90, "make_card", 600, PHOTO["vault"]["h"])
    add(make_card(IMG["keys"], 550), 2700, 3050, -2, 26.46, "make_card", 550, PHOTO["keys"]["h"])
    add(make_card(IMG["cash_loading"], 600), 900, 4150, 2, 33.83, "make_card", 600, PHOTO["cash_loading"]["h"])
    add(make_card(IMG["cash_straps"], 600), 2700, 4150, -2, 38.44, "make_card", 600, PHOTO["cash_straps"]["h"])
    add(make_card(IMG["forsale"], 550), 900, 5250, 2, 38.44, "make_card", 550, PHOTO["forsale"]["h"])
    add(make_card(IMG["courthouse"], 600), 2700, 5250, -2, 44.92, "make_card", 600, PHOTO["courthouse"]["h"])
    add(make_card(IMG["prison_bars"], 550), 900, 5950, 2, 44.92, "make_card", 550, PHOTO["prison_bars"]["h"])
    # One stamp: CAUGHT on the courthouse (the sentencing, L8). It
    # persists. NO KILLED stamp — nobody was killed or injured in this
    # robbery (no shots fired).
    return [(make_stamp("CAUGHT"), (2700, 5250), -12, 49.46, None)]

SHAKE_TIMES = (49.46,)  # stamp slam: CAUGHT (sentenced); shake 0.35 s, RGB split 0.2 s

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
