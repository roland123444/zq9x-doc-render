"""Will Smith — SHORT (vertical 9:16). Forked from the Frank Abagnale
vertical short engine (itself forked from Troy, forked from Lincoln).
ONE continuous camera over one 3600x6400 board world (9:16 exactly —
compact, no strips), typewriter tags, red rope network, one verdict stamp,
ONE YEAR_CARD, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/will-smith-s1/
(BEAT-NOTES.md + STATE.md). Voice 54.18s, film DUR 56.2s = 1,686 frames.
11 photos, each once; NO background map (bare board — Theranos precedent).
One YEAR_CARD (2022, L3). One stamp: BANNED 10 YEARS on the Academy
Museum photo (L8). No KILLED stamps — nobody is killed in this story.

HARD FLAGS (BEAT-NOTES.md): the famous Oscars broadcast frame grab of the
slap is NON-FREE (fair-use TV screenshot) — NEVER used, nor any ABC/Academy
frame/clip, film still, TV still or poster. Every image is Wikimedia
Commons, licence-verified per file (see assets/CREDITS.json). Never a fake
photo of a real person, never a photo standing in for the wrong year/place.
The L1/L5 slap beats are carried by the Dolby Theatre photo + red
annotation / paper card, never by the televised moment. The shout in L5 is
paraphrased in the narration — the verbatim expletive appears NOWHERE (no
tag, no paper). L2 says "one of the biggest movie stars" — NEVER upgraded
to "the biggest" anywhere. The 1993 Smith photo is a real 1993 red-carpet
portrait (Emmy Awards 1993, Alan Light, CC BY 2.0), used for the Fresh
Prince era. The Oscar statuette card is a CROP of the left statuette in
the PD "Honorary Academy Award" photo (Waltramp) — the Chaplin certificate
is cropped out. The Rock card is a CROP of the Orpheum stage photo (Andy
Witch, CC BY 2.0) tightened on Rock with the mic. Smith does NOT claim he
was asked to leave — never added.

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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A and C + two diagonals into the
    bottom-centre Smith 2018 photo. Every rope draws progressively on its
    photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.45, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment (2022 at "twenty" 11.61).
    CTA_T = DUR-4.0: dim board + red serif title + mono lines, fade to
    black over the last 0.6s.
 9. Stamp: BANNED 10 YEARS on the Academy Museum photo (L8). Its t0 must
    also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any film still, TV still or poster, any Oscars
broadcast frame or clip, any fake photograph of a real person, the
verbatim L5 shout, "the biggest movie star". Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    smith_2019="smith_2019.jpg", dolby_2022="dolby_2022.jpg",
    philadelphia="philadelphia.jpg", smith_1993="smith_1993.jpg",
    dolby_oscars="dolby_oscars.jpg", rock="rock.jpg",
    jada="jada.jpg", oscar="oscar.jpg",
    academy_hq="academy_hq.jpg", academy_museum="academy_museum.jpg",
    smith_2018="smith_2018.jpg").items()}
# Crops (briefed + verified in /tmp/ws-thumbs): rock is tightened on Rock
# with the mic (downloaded file is 3840x2560, so coords are scaled from the
# 5760x3840 original); oscar is the LEFT statuette only, cropped out of the
# PD Honorary Academy Award photo so the Chaplin certificate is not shown.
# NOTE: crops are passed at the make_card call site in build() — CROPS alone
# only feeds geometry height and the full image would render stretched.
CROPS = {"rock": (1267, 333, 2600, 2560), "oscar": (100, 1300, 1000, 2477)}

W, H, FPS = 1080, 1920, 30
DUR = 56.2  # 1,686 frames; voice 54.18 + 2.02 tail (film 56.2s)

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
CTA_TITLE = "WILL SMITH"   # red serif title
CTA_SUB1 = "THE NIGHT HE WON HIS FIRST OSCAR"  # mono (<=1000px at 40px mono; the full long title lives in the description, not on the card)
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
# (MAP_KEY None — bare board, Theranos precedent; no map cleared for this
# story — the Philadelphia skyline and Dolby photos carry the places).
# Layout: hub row y~800 — smith_2019 (550w) at (1200,800), dolby_2022
# (650w) at (2400,800); rows A-E y 1850-5900, two columns x=900 / x=2700,
# Row E a single centred photo (smith_2018) at (1800,5900). World heights h
# are measured from the real image aspect (rock + oscar use CROPS).
LAYOUT = [
    ("smith_2019", 1200, 800, 550), ("dolby_2022", 2400, 800, 650),
    ("philadelphia", 900, 1850, 600), ("smith_1993", 2700, 1850, 600),
    ("dolby_oscars", 900, 2900, 600), ("rock", 2700, 2900, 550),
    ("jada", 900, 3950, 600), ("oscar", 2700, 3950, 600),
    ("academy_hq", 900, 5000, 600), ("academy_museum", 2700, 5000, 600),
    ("smith_2018", 1800, 5900, 550),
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
# Camera: open ON the dolby_2022 punch (hook word "slapped" lands 0.42s);
# glide down; punch-in z 0.85 on each named photo ON its trigger word,
# photo centre at screen y=600, cy = cy_photo + 360/z; cluster holds
# z 0.45-0.57; pull-back to full board z=0.30 completes at 54.1 (CTA text
# appears at CTA_T 52.2 over the settling board). NEVER FROZEN: drift keys
# ~2s apart. Deliberate skips: L2 "rapper" (5.24) is NOT re-punched — the
# Row A cluster covers it; L9 "greatest" (50.1) is NOT re-punched — the
# smith_2018 hold covers L9.
K = [
     (0.0, 2400, 1224, 0.85, 0),    # dolby_2022 punch (hook: "slapped" 0.42) + tag THE SLAP
     (0.7, 2400, 1224, 0.86, 0),    # dolby hold
     (1.6, 2400, 1210, 0.87, 0),    # dolby drift
     (3.0, 1800, 1100, 0.57, 0),    # glide to hub (L1 tail)
     (4.15, 1800, 1850, 0.44, 0),   # L2 Row A cluster (philadelphia fully in frame at "Philadelphia" 5.79)
     (6.0, 1800, 1850, 0.44, 0),    # Row A cluster hold (static through the "Philadelphia" caption)
     (6.82, 2700, 2274, 0.85, 0),   # smith_1993 punch ("Fresh")
     (7.5, 2700, 2274, 0.86, 0),    # smith_1993 hold
     (8.44, 2700, 2274, 0.86, 0),   # smith_1993 hold (static through caption 10 "of the biggest")
     (8.74, 1200, 1224, 0.85, 0),   # smith_2019 punch ("stars") — 0.3s whip, captions sit in static framing
     (9.2, 1200, 1224, 0.86, 0),    # smith_2019 hold
     (9.83, 1800, 1850, 0.44, 0),   # L2 tail / L3 approach
     (10.38, 900, 3324, 0.85, 0),   # dolby_oscars punch ("twenty-seventh") + YEAR_CARD 2022 at 11.61
     (11.0, 900, 3324, 0.86, 0),    # dolby_oscars hold (year card over this hold)
     (12.0, 900, 3310, 0.87, 0),    # drift
     (13.5, 1800, 2900, 0.50, 0),   # glide toward rock
     (14.01, 2700, 3324, 0.85, 0),  # rock punch ("Rock" presenting)
     (15.0, 2700, 3324, 0.86, 0),   # rock hold
     (16.0, 2700, 3310, 0.87, 0),   # drift
     (16.5, 1800, 2900, 0.50, 0),   # L3 tail glide
     (18.16, 900, 4374, 0.85, 0),   # jada punch (L4 line start; jada card appears at 17.32 "Jada")
     (18.8, 900, 4374, 0.86, 0),    # jada hold
     (19.6, 900, 4360, 0.87, 0),    # drift (G.I. JANE 2 tag types here)
     (23.83, 900, 4360, 0.87, 0),   # jada hold (static through captions 29-31; the glide to L5 sits in the 23.83-24.33 gap)
     (24.33, 2300, 2400, 0.50, 0),  # L5 approach (cx 2300 so smith_2019 is off-frame and the LIVE ON STAGE tag stays in frame at 25.74)
     (25.74, 2300, 2400, 0.51, 0),  # drift (LIVE ON STAGE tag types here, anchored rock)
     (27.76, 2700, 3324, 0.85, 0),  # rock re-punch ("slapped")
     (28.4, 2700, 3324, 0.86, 0),   # rock hold
     (29.5, 2700, 3310, 0.87, 0),   # drift ("shouted" 29.44 covered)
     (31.04, 2700, 4374, 0.85, 0),  # oscar punch (L6 line start)
     (33.7, 2700, 4374, 0.86, 0),   # oscar hold (BEST ACTOR tag types here)
     (34.5, 2700, 4360, 0.87, 0),   # drift
     (36.79, 1800, 4100, 0.44, 0),  # L7 glide Row C cluster (cy 4100 so smith_2018 is fully in frame at 37.0)
     (39.99, 900, 5424, 0.85, 0),   # academy_hq punch ("resigned")
     (40.6, 900, 5424, 0.86, 0),    # academy_hq hold
     (41.79, 2700, 5424, 0.85, 0),  # academy_museum punch (L8 line start)
     (42.93, 2700, 5424, 0.86, 0),  # academy_museum hold (BANNED tag + stamp at 42.93)
     (44.0, 2700, 5410, 0.87, 0),   # drift
     (46.37, 1800, 6324, 0.85, 0),  # smith_2018 punch (L9 line start)
     (47.5, 1800, 6324, 0.86, 0),   # smith_2018 hold
     (49.0, 1800, 6310, 0.87, 0),   # drift ("camera" 48.39 covered)
     (50.5, 1800, 6324, 0.86, 0),   # drift back
     (52.2, 1800, 6324, 0.86, 0),   # hold through CTA_T
     (54.1, 1800, 3200, 0.30, 0),   # pull-back to full board (CTA text over the settling board)
     (56.2, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 5
# ("LIVE ON STAGE") anchors rock at the L5 line start, when the camera is
# already approaching it on the 24.33 key (cx 2100 so the tag stays in
# frame while typing).
TAGS = [
        ("dolby_2022", "THE SLAP", 0.0, "below1", 0),
        ("smith_1993", "THE FRESH PRINCE \u00b7 1990\u20131996", 6.82, "below1", 0),
        ("dolby_oscars", "94TH ACADEMY AWARDS \u00b7 27 MARCH 2022", 10.38, "below1", 0),
        ("jada", "G.I. JANE 2", 19.6, "below1", 0),
        ("rock", "LIVE ON STAGE", 25.74, "below1", 0),
        ("oscar", "BEST ACTOR \u00b7 KING RICHARD", 33.7, "below1", 0),
        ("academy_hq", "RESIGNED \u00b7 1 APRIL 2022", 39.99, "below1", 0),
        ("academy_museum", "BANNED 10 YEARS", 42.93, "below1", 0),
        ("smith_2018", "FOUR MONTHS LATER", 46.37, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the smith_2019 hub to every photo —
# the rail is the spoke distributor (smith_2019 -> rail spoke, rail ->
# Row A, chains down each column, cross-links at Rows A and C, smith_2019
# -> dolby_2022 opening rope, diagonals into smith_2018). Direct
# centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1489, 800), (2061, 800), 0.0, 1.2),       # smith_2019 -> dolby_2022 (man + theatre)
    ((1200, 1186), (1200, 1320), 0.0, 1.2),     # smith_2019 -> rail
    ((2400, 1031), (2400, 1320), 0.0, 1.2),     # dolby_2022 -> rail
    ((900, 1320), (900, 1664), 4.15, 1.2),      # rail -> philadelphia
    ((2700, 1320), (2700, 1612), 4.15, 1.2),    # rail -> smith_1993
    ((900, 2100), (900, 2500), 10.32, 1.2),     # philadelphia -> dolby_oscars (2100 = philadelphia bottom edge + border)
    ((2700, 2088), (2700, 2426), 10.32, 1.2),   # smith_1993 -> rock
    ((900, 3300), (900, 3478), 17.32, 1.2),     # dolby_oscars -> jada (draws on the "Jada" word so red is on screen through the 17.5-18.0 glide)
    ((2700, 3374), (2700, 3557), 30.04, 1.2),   # rock -> oscar (draws on "twice" so red is on screen through the 30.5-31.0 glide)
    ((900, 4422), (900, 4775), 36.79, 1.2),     # jada -> academy_hq
    ((2700, 4343), (2700, 4854), 40.7, 1.2),    # oscar -> academy_museum (draws on "Academy" so red is on screen through the 41.5 glide)
    ((1200, 5225), (1525, 5900), 45.45, 1.2),   # academy_hq -> smith_2018 (diagonal; draws on "Oscar" so red is on screen at 45.5-46.0)
    ((2700, 5146), (2075, 5900), 45.45, 1.2),   # academy_museum -> smith_2018 (diagonal)
    ((1214, 1850), (2386, 1850), 4.15, 1.2),    # cross-link Row A
    ((1214, 3950), (2386, 3950), 31.04, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: dolby_2022 (hook), smith_1993, dolby_oscars, rock, jada,
# oscar, academy_hq, smith_2018. Each draws on its narration beat (t0 = the
# naming word start).
ELLS = [
    ((2400, 800), 280, 180, 0.0, 0.5),     # dolby_2022 (the theatre, hook)
    ((2700, 1850), 260, 200, 6.82, 0.5),   # smith_1993 (the Fresh Prince)
    ((900, 2900), 260, 320, 10.38, 0.5),   # dolby_oscars (the Awards)
    ((2700, 2900), 240, 300, 14.01, 0.5),  # rock (the presenter)
    ((900, 3950), 260, 320, 18.16, 0.5),   # jada (the joke)
    ((2700, 3950), 240, 280, 31.04, 0.5),  # oscar (the statuette)
    ((900, 5000), 260, 170, 39.99, 0.5),   # academy_hq (the resignation)
    ((1800, 5900), 240, 200, 45.45, 0.5),  # smith_2018 (the apology; draws on "Oscar" so red is on screen at 45.5-46.0)
]
YEAR_CARDS = [(11.61, 13.01, "2022")]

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
    # either photo column). The RESIGNED paper sits at y=4550 so the 2022
    # year card (y 420-680 on screen, L3) never meets it.
    add(make_paper([('94TH ACADEMY', 36), ('AWARDS \u00b7 2022', 36)], 600, 200), 1800, 1500, 0, 10.32, "make_paper", 600, 200)
    add(make_paper([('SHAVED HEAD', 36), ('G.I. JANE 2', 36)], 700, 260), 1800, 2550, 0, 18.16, "make_paper", 700, 260)
    add(make_paper([('BEST ACTOR', 36), ('KING RICHARD', 36), ('FIRST OSCAR', 36)], 700, 340), 1800, 3550, 0, 31.04, "make_paper", 700, 340)
    add(make_paper([('RESIGNED', 36), ('1 APRIL 2022', 36)], 540, 260), 1800, 4750, 0, 36.79, "make_paper", 540, 260)
    add(make_paper([('BANNED 10 YEARS', 36), ('KEPT THE OSCAR', 36)], 600, 260), 1800, 5400, 0, 41.79, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. rock + oscar are CROPPED — the crop is passed
    # at the make_card call site (CROPS alone only feeds geometry height).
    add(make_card(IMG["smith_2019"], 550), 1200, 800, -2, 0.0, "make_card", 550, PHOTO["smith_2019"]["h"])
    add(make_card(IMG["dolby_2022"], 650), 2400, 800, 2, 0.0, "make_card", 650, PHOTO["dolby_2022"]["h"])
    add(make_card(IMG["philadelphia"], 600), 900, 1850, -2, 4.15, "make_card", 600, PHOTO["philadelphia"]["h"])
    add(make_card(IMG["smith_1993"], 600), 2700, 1850, 2, 4.15, "make_card", 600, PHOTO["smith_1993"]["h"])
    add(make_card(IMG["dolby_oscars"], 600), 900, 2900, -2, 10.32, "make_card", 600, PHOTO["dolby_oscars"]["h"])
    add(make_card(IMG["rock"], 550, crop=CROPS["rock"]), 2700, 2900, 2, 10.32, "make_card", 550, PHOTO["rock"]["h"])
    add(make_card(IMG["jada"], 600), 900, 3950, -2, 17.32, "make_card", 600, PHOTO["jada"]["h"])
    add(make_card(IMG["oscar"], 600, crop=CROPS["oscar"]), 2700, 3950, 2, 31.04, "make_card", 600, PHOTO["oscar"]["h"])
    add(make_card(IMG["academy_hq"], 600), 900, 5000, -2, 36.79, "make_card", 600, PHOTO["academy_hq"]["h"])
    add(make_card(IMG["academy_museum"], 600), 2700, 5000, 2, 41.79, "make_card", 600, PHOTO["academy_museum"]["h"])
    add(make_card(IMG["smith_2018"], 550), 1800, 5900, -2, 46.37, "make_card", 550, PHOTO["smith_2018"]["h"])
    # One stamp: BANNED 10 YEARS on the Academy Museum photo (L8). Persists.
    # Never on a body.
    return [(make_stamp("BANNED 10 YEARS"), (2700, 5000), -12, 42.93, None)]

SHAKE_TIMES = (42.93,)  # stamp slam: BANNED 10 YEARS (L8); shake 0.35 s, RGB split 0.2 s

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
