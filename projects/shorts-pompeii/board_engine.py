"""Pompeii — SHORT (vertical 9:16). Documentary-shorts rollout #3.

Forked from the Lincoln SHORT engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine
(projects/shorts-ripper-s1/board_engine.py), itself forked from the Jack the
Ripper LONG's board_engine.py (projects/jack-doc). ONE continuous camera over
one 3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, KILLED/BURIED stamps, CTA end card. NO
warning/disclaimer/chapter/thesis code — deleted, not left dead. NO year card:
no year is spoken in this short (BEAT-NOTES.md). BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/pompeii-s1/
BEAT-NOTES.md + script.txt (2026-12-06). Voice 53.80s, film DUR 55.8s =
1,674 frames. 14 photos, each once; bay_map.png (1794 map of the Gulf of
Naples) is the feathered background map, not a card. Two stamps (KILLED on
aerial, BURIED on house_faun — both place photos, never bodies). No year
card. john_martin and bryullov are PAINTINGS — their tags say so.
pliny_manuscript / temple_isis are cropped to landscape (see CROPS).

ADAPTATION NOTES (machinery kept from the Lincoln engine):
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
    Tag 1 dx=+100: at the opening framing the vesuvius centre is at
    screen x=210, so the 707px tag needs the shift to stay in frame; at
    the punch (centre x=540) +160 still fits (x1=1063).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A. Every rope draws progressively on its
    photo's narration beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. CTA_T = DUR-4.0: dim board + red serif title + mono lines, fade to
    black over the last 0.6s. NO YEAR_CARDs in this short.
 9. Stamps: KILLED/BURIED on PLACE photos only, never bodies. Each stamp's
    t0 must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any plaster-cast photo (casts of real dead people).
Tags type at 22 chars/s. No child, no blood close-up, no bodies, no gore,
no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    vesuvius="vesuvius.jpg", aerial="aerial.jpg",
    street="street.jpg", pompeii_plan="pompeii_plan.png",
    vesuvius_1913="vesuvius_1913.jpg", misenum="misenum.jpg",
    pliny_manuscript="pliny_manuscript.jpg", vesuvius_1944="vesuvius_1944.jpg",
    john_martin="john_martin.jpg", house_faun="house_faun.jpg",
    villa_mysteries="villa_mysteries.jpg", forum="forum.jpg",
    bryullov="bryullov.jpg", temple_isis="temple_isis.jpg",
    bay_map="bay_map.png").items()}
# Crops: pliny_manuscript is a tall portrait (1920x2829) — crop to the top of
# the letter page (landscape 1720x1250); temple_isis is a tall portrait
# (960x1280) — crop to the temple front (landscape 960x700). PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {"pliny_manuscript": (100, 200, 1820, 1450),
         "temple_isis": (0, 200, 960, 900)}

W, H, FPS = 1080, 1920, 30
DUR = 55.8  # 1,674 frames; voice 53.80 + 2.00 tail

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (51.8-55.8)
CTA_TITLE = "POMPEII"   # red serif title
CTA_SUB1 = "WHAT REALLY HAPPENED TO POMPEII"  # the long's title, mono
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
# Layout: hub row y~800 — vesuvius (700w) at (1200,800), aerial (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# bay_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is Vesuvius, not the map). World heights
# h are measured from the real (cropped where CROPS applies) image aspect.
LAYOUT = [
    ("vesuvius", 1200, 800, 700), ("aerial", 2400, 800, 600),
    ("street", 900, 1900, 600), ("pompeii_plan", 2700, 1900, 500),
    ("vesuvius_1913", 900, 2700, 600), ("misenum", 2700, 2700, 600),
    ("pliny_manuscript", 900, 3500, 550), ("vesuvius_1944", 2700, 3500, 500),
    ("john_martin", 900, 4300, 600), ("house_faun", 2700, 4300, 500),
    ("villa_mysteries", 900, 5100, 500), ("forum", 2700, 5100, 600),
    ("bryullov", 900, 5900, 650), ("temple_isis", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: bay_map (1794 map of the Gulf of Naples, 1920x1262, aspect 1.521)
# feathered behind the top area, like the longs' build_bg maps. MAP_W=1600
# -> MAP_H = 1600*1262/1920 = 1052. Board px, NOT R-multiplied: a map of
# world width 1600 occupies 1600 board px. Covers x 1000-2600, y 235-1287
# (centre (1800, 761)) — behind the Vesuvius+aerial hub row, ending above
# Row A.
MAP_KEY = "bay_map"
MAP_CX, MAP_CY = 1800, 761
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1052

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
    # Map hub background (bay_map, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.43-0.44,
# cx=1800 (both columns + papers fully in frame). Final pull-back to full
# board z=0.30 completes at 55.8 (CTA text appears at CTA_T 51.8 over the
# settling board). NEVER FROZEN: drift keys ~4s apart. No glide key is
# placed within 0.6s of its punch — a 0.15s glide-then-punch whip was
# dropped (L6/L7/L9 glides deleted, the punch key itself carries the move).
# temple_isis is never punched — it is a closing-cluster photo (L9 cluster
# + full board); every other photo is punched at its naming word.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: Vesuvius+aerial top row + hook
     (2.19, 1200, 1224, 0.85, 0),    # vesuvius punch (woke)
     (2.8, 1200, 1224, 0.86, 0),     # vesuvius hold
     (4.27, 2400, 1224, 0.85, 0),    # aerial punch (morning)
     (4.9, 2400, 1224, 0.86, 0),     # aerial hold
     (6.1, 1650, 1000, 0.50, 0),     # L2 pull-back to top row
     (6.71, 900, 2309, 0.88, 0),     # street punch (Pompeii)
     (7.4, 900, 2309, 0.89, 0),      # street hold
     (9.86, 2700, 2309, 0.88, 0),    # pompeii_plan punch (fifteen)
     (10.5, 2700, 2309, 0.89, 0),    # plan hold
     (12.43, 1800, 2100, 0.55, 0),   # L3 glide toward Row B
     (13.86, 900, 3109, 0.88, 0),    # vesuvius_1913 punch (Vesuvius)
     (14.5, 900, 3109, 0.89, 0),     # 1913 hold
     (16.5, 900, 3100, 0.90, 0),     # 1913 drift (hollow top beat)
     (17.58, 1800, 2900, 0.60, 0),   # L4 glide toward misenum
     (18.27, 2700, 3109, 0.88, 0),   # misenum punch (Misenum)
     (19.0, 2700, 3109, 0.89, 0),    # misenum hold
     (20.31, 900, 3909, 0.88, 0),    # pliny_manuscript punch (Pliny)
     (21.0, 900, 3909, 0.89, 0),     # manuscript hold
     (22.5, 900, 3900, 0.90, 0),     # manuscript drift (uncle beat)
     (24.16, 1800, 3400, 0.55, 0),   # L5 glide toward Row C
     (26.18, 2700, 3909, 0.88, 0),   # vesuvius_1944 punch (cloud)
     (27.0, 2700, 3909, 0.89, 0),    # 1944 hold
     (28.5, 2700, 3900, 0.90, 0),    # 1944 drift (umbrella pine)
     (29.5, 1800, 4200, 0.55, 0),    # cluster glide (keeps Row C photos + ropes in frame through the L5/L6 whip)
     (30.52, 900, 4709, 0.88, 0),    # john_martin punch (cloud)
     (31.2, 900, 4709, 0.89, 0),     # martin hold
     (32.87, 900, 4700, 0.90, 0),    # martin drift (thirty three)
     (34.72, 1800, 4200, 0.55, 0),   # glide (pumice began)
     (36.3, 1800, 4600, 0.55, 0),    # L7 glide toward Row D/E (at 36.5 the camera is still high enough that the martin oval centre stays in frame; a 35.5 key let the punch dominate and pushed it 6px off)
     (36.87, 900, 5509, 0.88, 0),    # villa_mysteries punch (pumice)
     (37.6, 900, 5509, 0.89, 0),     # villa hold
     (38.6, 1800, 5100, 0.50, 0),    # cluster between villa and house punches (keeps the martin->villa rope in frame at 38.5)
     (39.57, 2700, 4709, 0.88, 0),   # house_faun punch (nightfall) — BURIED stamp
     (40.3, 2700, 4709, 0.89, 0),    # house hold
     (41.5, 2700, 4700, 0.90, 0),    # house drift (three metres)
     (42.13, 1800, 5100, 0.50, 0),   # L8 glide toward Row E
     (42.78, 2700, 5524, 0.85, 0),   # forum punch (ran)
     (43.5, 2700, 5524, 0.86, 0),    # forum hold
     (45.5, 2700, 5510, 0.87, 0),    # forum drift (great majority)
     (47.5, 1800, 5600, 0.50, 0),    # glide toward Row F
     (48.57, 900, 6324, 0.85, 0),    # bryullov punch (morning)
     (49.3, 900, 6324, 0.86, 0),     # bryullov hold
     (50.5, 1800, 5800, 0.43, 0),    # L9 cluster Rows E/F
     (51.0, 1800, 5800, 0.44, 0),    # cluster drift
     (53.9, 1800, 5800, 0.43, 0),    # hold the cluster through the last caption (ends 53.8) — the pull-back starts only after the voice ends, so the final captions keep a collision-free slot (Lincoln pattern)
     (55.8, 1800, 3200, 0.30, 0),    # slow pull-back to full board (CTA text appears at 51.8 over the cluster)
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
# Tags: every t0 is an exact word start in voice/words.json.
# Tag 1 dx=+100 keeps the tag in frame at the opening framing (vesuvius
# centre at screen x=210) and still fits at the punch (centre x=540).
# Tag 8 labels john_martin as a PAINTING; tag 12 labels bryullov the same.
TAGS = [
        ("vesuvius", "NO ONE HAD SEEN IT ERUPT", 0.0, "below1", 100),
        ("aerial", "BY MORNING A CITY WAS GONE", 4.27, "below1", 0),
        ("street", "POMPEII · BAY OF NAPLES", 6.71, "below1", 0),
        ("vesuvius_1913", "JUST A MOUNTAIN WITH A HOLLOW TOP", 13.86, "below1", 0),
        ("misenum", "MISENUM · ACROSS THE BAY", 18.27, "below1", 0),
        ("pliny_manuscript", "PLINY · SEVENTEEN YEARS OLD", 20.31, "below1", 0),
        ("vesuvius_1944", "A CLOUD LIKE AN UMBRELLA PINE", 26.18, "below1", 0),
        ("john_martin", "THE ERUPTION COLUMN — A PAINTING", 30.52, "below1", 0),
        ("villa_mysteries", "THE PUMICE FELL ALL AFTERNOON", 36.87, "below1", 0),
        ("house_faun", "THREE METRES OF PUMICE", 39.57, "below1", 0),
        ("forum", "MOST PEOPLE GOT OUT ALIVE", 42.78, "below1", 0),
        ("bryullov", "THE SECOND PHASE — PAINTING", 48.57, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes (brief): horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the Vesuvius hub to every photo — the
# rail is the spoke distributor (Vesuvius -> rail spoke, rail -> Row A,
# chains down each column, one cross-link at Row A, Vesuvius -> aerial
# opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # vesuvius -> aerial
    ((1200, 1047), (1200, 1320), 0.0, 1.2),     # vesuvius -> rail
    ((900, 1320), (900, 1686), 6.10, 1.2),      # rail -> street
    ((2700, 1320), (2700, 1551), 6.10, 1.2),    # rail -> pompeii_plan
    ((900, 2114), (900, 2513), 12.43, 1.2),     # street -> vesuvius_1913
    ((2700, 2249), (2700, 2522), 17.58, 1.2),   # pompeii_plan -> misenum
    ((900, 2887), (900, 3286), 17.58, 1.2),     # vesuvius_1913 -> pliny_manuscript
    ((2700, 2878), (2700, 3296), 24.16, 1.2),   # misenum -> vesuvius_1944
    ((900, 3714), (900, 4099), 30.37, 1.2),     # pliny_manuscript -> john_martin
    ((2700, 3704), (2700, 4145), 30.37, 1.2),   # vesuvius_1944 -> house_faun
    ((900, 4501), (900, 4968), 36.80, 1.2),     # john_martin -> villa_mysteries
    ((2700, 4455), (2700, 4886), 42.13, 1.2),   # house_faun -> forum
    ((900, 5232), (900, 5658), 48.46, 1.2),     # villa_mysteries -> bryullov
    ((2700, 5314), (2700, 5704), 48.46, 1.2),   # forum -> temple_isis
    ((1214, 1900), (2436, 1900), 6.10, 1.2),    # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: vesuvius (hub), aerial, vesuvius_1944, john_martin, bryullov.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 200, 2.19, 0.5),    # vesuvius (woke)
    ((2400, 800), 260, 170, 4.27, 0.5),    # aerial (morning)
    ((2700, 3500), 220, 170, 26.18, 0.5),  # vesuvius_1944 (cloud)
    ((900, 4300), 260, 170, 30.52, 0.5),   # john_martin (cloud)
    ((900, 5900), 280, 200, 48.57, 0.5),   # bryullov (morning)
]
# year cards: NONE — no year is spoken in this short (BEAT-NOTES.md: the
# eruption year AD 79 is not said). No year card is required by the
# narration; do not add one from nowhere.
YEAR_CARDS = []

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
    # either photo column). "THREE METRES OF PUMICE" is 900 wide (two lines)
    # — it fits the middle gap (1350-2250 clears both columns).
    add(make_paper([('FIFTEEN THOUSAND', 36)], 500, 220), 1800, 1550, 0, 6.10, "make_paper", 500, 220)
    add(make_paper([('33 KILOMETRES HIGH', 36)], 500, 220), 1800, 3050, 0, 30.37, "make_paper", 500, 220)
    add(make_paper([('THREE METRES OF', 36), ('PUMICE', 36)], 900, 260), 1800, 4300, 0, 36.80, "make_paper", 900, 260)
    add(make_paper([('MOST GOT OUT ALIVE', 36)], 500, 300), 1800, 5900, 0, 42.13, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["vesuvius"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["vesuvius"]["h"])
    add(make_card(IMG["aerial"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["aerial"]["h"])
    add(make_card(IMG["street"], 600), 900, 1900, 2, 6.10, "make_card", 600, PHOTO["street"]["h"])
    add(make_card(IMG["pompeii_plan"], 500), 2700, 1900, -2, 6.10, "make_card", 500, PHOTO["pompeii_plan"]["h"])
    add(make_card(IMG["vesuvius_1913"], 600), 900, 2700, 2, 12.43, "make_card", 600, PHOTO["vesuvius_1913"]["h"])
    add(make_card(IMG["misenum"], 600), 2700, 2700, -2, 17.58, "make_card", 600, PHOTO["misenum"]["h"])
    add(make_card(IMG["pliny_manuscript"], 550, crop=CROPS["pliny_manuscript"]), 900, 3500, 2, 17.58, "make_card", 550, PHOTO["pliny_manuscript"]["h"])
    add(make_card(IMG["vesuvius_1944"], 500), 2700, 3500, -2, 24.16, "make_card", 500, PHOTO["vesuvius_1944"]["h"])
    add(make_card(IMG["john_martin"], 600), 900, 4300, 2, 30.37, "make_card", 600, PHOTO["john_martin"]["h"])
    add(make_card(IMG["house_faun"], 500), 2700, 4300, -2, 30.37, "make_card", 500, PHOTO["house_faun"]["h"])
    add(make_card(IMG["villa_mysteries"], 500), 900, 5100, 2, 36.80, "make_card", 500, PHOTO["villa_mysteries"]["h"])
    add(make_card(IMG["forum"], 600), 2700, 5100, -2, 36.80, "make_card", 600, PHOTO["forum"]["h"])
    add(make_card(IMG["bryullov"], 650), 900, 5900, 2, 48.46, "make_card", 650, PHOTO["bryullov"]["h"])
    add(make_card(IMG["temple_isis"], 500, crop=CROPS["temple_isis"]), 2700, 5900, -2, 48.46, "make_card", 500, PHOTO["temple_isis"]["h"])
    # Two stamps, both on place photos, never bodies. Both persist.
    return [(make_stamp("KILLED"), (2400, 800), -12, 5.27, None),    # aerial — the city was gone by morning
            (make_stamp("BURIED"), (2700, 4300), -12, 39.57, None)]   # house_faun — the city lay under three metres

SHAKE_TIMES = (5.27, 39.57)  # stamp slams: KILLED (gone) + BURIED (nightfall); shake 0.35 s, RGB split 0.2 s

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
