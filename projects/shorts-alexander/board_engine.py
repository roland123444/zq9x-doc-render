"""Alexander the Great — SHORT (vertical 9:16, #17 in the doc-shorts run).

Forked from the Lincoln short engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, KILLED stamp, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code — deleted, not left dead. BGR frames,
CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/alexander-s1/
(BEAT-NOTES.md + script.txt + voice, 2026-12-06). Voice 54.97s, film DUR
57.0s = 1,710 frames. 14 photos, each once; empire_map (1909 atlas) is the
feathered background map, not a card. Two YEAR_CARDs (331 BC at L4, 323 BC at
L8), ONE stamp (KILLED on babylon, the death place). NO long exists for this
topic — every image gathered fresh from Wikimedia Commons (PD/CC, licences
in ASSETS.md in the prep dir). NEVER a generated fake photograph of a real
person — portraits are real busts/artwork only.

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
    screen half-height + 20/80px). Type at 22 chars/s, fade at t0+3.0.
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
    mosaic="mosaic.jpg", bust="bust.jpg",
    philip="philip.jpg", aristotle="aristotle.jpg",
    asia_map="asia_map.png", gaugamela="gaugamela.jpg",
    egypt_map="egypt_map.jpg", persepolis="persepolis.jpg",
    hydaspes="hydaspes.png", elephant="elephant.jpg",
    babylon="babylon.jpg", susa="susa.jpg",
    pharos="pharos.jpg", diadochi="diadochi.png",
    empire_map="empire_map.png").items()}
# Crops: none. The Babylon LOC negative's black film border was cropped on
# disk (babylon.jpg is 1688x1258, edges verified non-black). PHOTO heights
# below are measured from the real image aspect so audit and draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.0  # 1,710 frames; voice 54.97 + 2.03 tail (film 57.0s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.0-57.0)
CTA_TITLE = "ALEXANDER"   # red serif title
CTA_SUB1 = "THE KING WHO CONQUERED THE KNOWN WORLD"  # mono (no long exists yet)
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
# Layout: hub row y~800 — mosaic (700w) at (1200,800), bust (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# empire_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is the mosaic, not the map). World
# heights h are measured from the real image aspect.
LAYOUT = [
    ("mosaic", 1200, 800, 700), ("bust", 2400, 800, 600),
    ("philip", 900, 1900, 600), ("aristotle", 2700, 1900, 500),
    ("asia_map", 900, 2700, 600), ("gaugamela", 2700, 2700, 500),
    ("egypt_map", 900, 3500, 600), ("persepolis", 2700, 3500, 600),
    ("hydaspes", 900, 4300, 600), ("elephant", 2700, 4300, 500),
    ("babylon", 900, 5100, 600), ("susa", 2700, 5100, 500),
    ("pharos", 900, 5900, 500), ("diadochi", 2700, 5900, 650),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: empire_map (1848x1216, aspect 1.520) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1600*1216/1848
# = 1053. Board px, NOT R-multiplied: a map of world width 1600 occupies
# 1600 board px. Covers x 1000-2600, y 235-1288 (centre (1800, 761)) — behind
# the mosaic+bust hub row, ending above Row A.
MAP_KEY = "empire_map"
MAP_CX, MAP_CY = 1800, 761
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1053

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
    # Map hub background (empire_map, feathered behind the top area).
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
# in frame); a short hold key follows each fast punch so the tag types while
# the camera is still on the photo. Cluster holds z=0.43-0.46, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the mosaic+bust top row + hook z~0.55; glide down; punch-in
# z 0.85-0.90 on each named photo ON its trigger word, photo centre at screen
# y=600, cy = cy_photo + 360/z; cluster holds z 0.43-0.46 (two-column clusters
# need z<=0.46 for both columns to fit fully in frame at 1080 wide); pull-back
# to full board z=0.30 completes at 55.5 (CTA text appears at CTA_T 53.0 over
# the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips (noted in PROOF-REPORT): L4 "Issus" (16.93) is NOT
# re-punched — the Issus mosaic was punched at the L1 hook, and a whip to the
# top row and back inside 0.78s would break the glide to Gaugamela; L7
# "Alexander" (38.62) is NOT re-punched — the bust was punched at its L2
# naming, and the mutiny beat holds the D/E cluster instead.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: mosaic+bust hub row + hook
     (0.50, 1200, 1224, 0.85, 0),    # mosaic punch (He / battle)
     (1.1, 1200, 1224, 0.86, 0),     # mosaic hold
     (2.6, 1800, 1000, 0.55, 0),     # pull back to hub row
     (4.61, 2400, 1224, 0.85, 0),    # bust punch (Alexander)
     (5.2, 2400, 1224, 0.86, 0),     # bust hold
     (6.2, 1800, 1600, 0.60, 0),     # middle glide down (keeps a free caption band in L2)
     (7.23, 900, 2309, 0.88, 0),     # philip punch (Philip)
     (7.9, 900, 2309, 0.89, 0),      # philip hold
     (10.51, 2700, 2300, 0.90, 0),   # aristotle punch (Aristotle)
     (11.1, 2700, 2300, 0.91, 0),    # aristotle hold
     (12.45, 900, 3109, 0.88, 0),    # asia_map punch (Asia)
     (13.1, 900, 3109, 0.89, 0),     # asia_map hold
     (14.5, 900, 3100, 0.90, 0),     # asia_map drift (37,000 men)
     (17.71, 2700, 3100, 0.90, 0),   # gaugamela punch (Gaugamela)
     (18.3, 2700, 3100, 0.91, 0),    # gaugamela hold (331 BC year card)
     (20.0, 2700, 3100, 0.92, 0),    # gaugamela drift (Darius 21.02)
     (22.2, 1800, 3450, 0.62, 0),    # mid-glide: keeps the Row B cross-link rope in frame through 22.5-23.0 (red gap)
     (23.45, 900, 3909, 0.88, 0),    # egypt_map punch (Egypt)
     (24.0, 900, 3909, 0.89, 0),     # egypt_map hold (Alexandria 24.40)
     (25.5, 1800, 4200, 0.43, 0),    # L5 cluster Rows C/D (capitals beat; cy 4200: Row A centres off-frame at the top)
     (27.0, 1800, 4200, 0.44, 0),    # cluster hold through Babylon 26.84 / Susa 27.44
     (28.17, 2700, 3900, 0.90, 0),   # persepolis punch (Persepolis)
     (28.8, 2700, 3900, 0.91, 0),    # persepolis hold
     (29.33, 900, 4709, 0.88, 0),    # hydaspes punch (L6 line start — settled before 'India' 29.95; see note)
     (30.5, 900, 4709, 0.89, 0),     # hydaspes hold (Porus 30.97)
     (32.5, 2700, 4700, 0.90, 0),    # elephant punch (Hydaspes)
     (33.1, 2700, 4700, 0.91, 0),    # elephant hold
     (34.72, 1800, 4700, 0.43, 0),   # L7 cluster Rows D/E (mutiny — no new photo)
     (37.0, 1800, 4680, 0.44, 0),    # L7 drift
     (40.43, 900, 5509, 0.88, 0),    # babylon punch (Babylon)
     (41.0, 900, 5509, 0.89, 0),     # babylon hold (died 41.78 — KILLED stamp)
     (43.0, 900, 5500, 0.90, 0),     # babylon drift (323 BC year card)
     (45.0, 900, 5500, 0.91, 0),     # babylon drift 2 (killed 45.82)
     (48.85, 2700, 6300, 0.90, 0),   # diadochi punch (generals)
     (49.5, 2700, 6300, 0.91, 0),    # diadochi hold
     (51.0, 1800, 5800, 0.43, 0),    # L9 cluster Rows E/F
     (53.75, 1800, 5800, 0.43, 0),   # hold the cluster through the last caption ('channel' ends 54.97)
     (55.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board (CTA text appears at 53.0 over the settling board)
     (57.0, 1800, 3200, 0.30, 0),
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
# Tag 4 t0 is "Asia" (12.45, the asia_map punch); tag 6 t0 is "Alexandria"
# (24.40, the egypt_map hold — the Ortelius map carries an Alexandria
# inset); tag 7 t0 is "Hydaspes" (32.50, the elephant punch — the war
# elephants at the Hydaspes). Tags type while the camera is settled.
TAGS = [
        ("mosaic", "HE NEVER LOST A BATTLE", 0.0, "below1", 0),
        ("bust", "ALEXANDER OF MACEDON · 20", 4.61, "below1", 0),
        ("aristotle", "TUTORED BY ARISTOTLE", 10.51, "below1", 0),
        ("asia_map", "37,000 MEN CROSSED INTO ASIA", 12.45, "below1", 0),
        ("gaugamela", "GAUGAMELA · 331 BC", 17.71, "below1", 0),
        ("egypt_map", "ALEXANDRIA FOUNDED", 24.4, "below1", 150),
        ("elephant", "WAR ELEPHANTS AT THE HYDASPES", 32.5, "below1", 0),
        ("babylon", "DIED IN BABYLON · 323 BC", 40.43, "below1", 0),
        ("diadochi", "THE EMPIRE CARVED UP", 48.85, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row +
# vertical chains down each column (each photo linked to the one above it) +
# cross-links at Rows A, B, D, E (the D link runs diagonally above the
# middle-column paper). A rope's t0 is the later of the two photos it joins
# (by appearance line). Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
# Ropes (brief): horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the mosaic hub to every photo — the rail
# is the spoke distributor (mosaic -> rail spoke, rail -> Row A, chains down
# each column, one cross-link at Row A, mosaic -> bust opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # mosaic -> bust (the conqueror + his portrait)
    ((1200, 1032), (1200, 1320), 0.0, 1.2),     # mosaic -> rail
    ((900, 1320), (900, 1602), 4.61, 1.2),      # rail -> philip
    ((2700, 1320), (2700, 1552), 10.05, 1.2),   # rail -> aristotle
    ((900, 2198), (900, 2490), 10.05, 1.2),     # philip -> asia_map
    ((2700, 2248), (2700, 2480), 16.82, 1.2),   # aristotle -> gaugamela
    ((900, 2910), (900, 3254), 23.19, 1.2),     # asia_map -> egypt_map
    ((2700, 2920), (2700, 3287), 23.19, 1.2),   # gaugamela -> persepolis
    ((900, 3746), (900, 4058), 29.33, 1.2),     # egypt_map -> hydaspes
    ((2700, 3713), (2700, 4124), 29.33, 1.2),   # persepolis -> elephant
    ((900, 4542), (900, 4862), 29.33, 1.2),     # hydaspes -> babylon
    ((2700, 4476), (2700, 4949), 29.33, 1.2),   # elephant -> susa
    ((900, 5338), (900, 5686), 47.14, 1.2),     # babylon -> pharos
    ((2700, 5251), (2700, 5737), 47.14, 1.2),   # susa -> diadochi
    ((1214, 1900), (2436, 1900), 10.05, 1.2),   # cross-link Row A
    ((1214, 2700), (2436, 2700), 10.05, 1.2),   # cross-link Row B
    ((1214, 4100), (2436, 4160), 29.33, 1.2),   # cross-link Row D (diagonal, above the paper)
    ((1214, 5100), (2436, 5100), 40.13, 1.2),   # cross-link Row E
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: mosaic (the battle, hook word), bust (Alexander), gaugamela
# (Gaugamela), babylon (the death place, died beat). Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 200, 0.72, 0.5),    # mosaic (battle — the hook word)
    ((2400, 800), 260, 340, 4.61, 0.5),    # bust (Alexander)
    ((2700, 2700), 220, 180, 17.71, 0.5),  # gaugamela (Gaugamela)
    ((900, 5100), 260, 200, 41.78, 0.5),   # babylon (died — KILLED stamp beat)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "331 BC" at L4 (spoken "three" 18.48), "323 BC" at L8
# (spoken "three" 42.15). ~2.5s each.
YEAR_CARDS = [(18.48, 21.0, "331 BC"), (42.15, 44.65, "323 BC")]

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
    # still fully opaque (proof v1: tag 1 at 3.5s read "...ST A BATTLE",
    # tag 4 at 16.0s "...NTO ASIA", tag 7 at 35.8s "WAR ELEPHANTS AT THE H").
    # The clamped box is what the audit sees too (shared geometry), so the
    # tag-vs-photo/caption screens stay exact.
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
    # either photo column). "37,000 MEN" sits below the rail, clear of the
    # mosaic/bust hub row.
    add(make_paper([('37,000 MEN', 36)], 400, 200), 1800, 1550, 0, 10.05, "make_paper", 400, 200)
    add(make_paper([('OUTNUMBERED', 36)], 500, 220), 1800, 3050, 0, 16.82, "make_paper", 500, 220)
    add(make_paper([('THE ONLY ARMY', 36)], 500, 220), 1800, 4300, 0, 34.72, "make_paper", 500, 220)
    add(make_paper([('NO HEIR', 36)], 500, 300), 1800, 5900, 0, 47.14, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. Babylon + Susa appear at L5 (named there as
    # capitals seized) so the L5 cluster shows them; they are punched again
    # at L8 (Babylon, death) — same card, camera revisit, not a reuse.
    add(make_card(IMG["mosaic"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["mosaic"]["h"])
    add(make_card(IMG["bust"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["bust"]["h"])
    add(make_card(IMG["philip"], 600), 900, 1900, 2, 4.61, "make_card", 600, PHOTO["philip"]["h"])
    add(make_card(IMG["aristotle"], 500), 2700, 1900, -2, 10.05, "make_card", 500, PHOTO["aristotle"]["h"])
    add(make_card(IMG["asia_map"], 600), 900, 2700, 2, 10.05, "make_card", 600, PHOTO["asia_map"]["h"])
    add(make_card(IMG["gaugamela"], 500), 2700, 2700, -2, 16.82, "make_card", 500, PHOTO["gaugamela"]["h"])
    add(make_card(IMG["egypt_map"], 600), 900, 3500, 2, 23.19, "make_card", 600, PHOTO["egypt_map"]["h"])
    add(make_card(IMG["persepolis"], 600), 2700, 3500, -2, 23.19, "make_card", 600, PHOTO["persepolis"]["h"])
    add(make_card(IMG["hydaspes"], 600), 900, 4300, 2, 29.33, "make_card", 600, PHOTO["hydaspes"]["h"])
    add(make_card(IMG["elephant"], 500), 2700, 4300, -2, 29.33, "make_card", 500, PHOTO["elephant"]["h"])
    add(make_card(IMG["babylon"], 600), 900, 5100, 2, 23.19, "make_card", 600, PHOTO["babylon"]["h"])
    add(make_card(IMG["susa"], 500), 2700, 5100, -2, 23.19, "make_card", 500, PHOTO["susa"]["h"])
    add(make_card(IMG["pharos"], 500), 900, 5900, 2, 47.14, "make_card", 500, PHOTO["pharos"]["h"])
    add(make_card(IMG["diadochi"], 650), 2700, 5900, -2, 47.14, "make_card", 650, PHOTO["diadochi"]["h"])
    # ONE stamp, on a PLACE photo, never a body: KILLED on Babylon, where
    # Alexander fell ill and died (L8, "died" 41.78). It persists.
    return [(make_stamp("KILLED"), (900, 5100), -12, 41.78, None)]     # Babylon — Alexander died there

SHAKE_TIMES = (41.78,)  # stamp slam: KILLED (died); shake 0.35 s, RGB split 0.2 s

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
