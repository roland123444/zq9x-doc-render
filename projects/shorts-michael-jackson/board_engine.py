"""Michael Jackson — SHORT (vertical 9:16, #27). Kaz evidence-board short.

Forked from the Frank Abagnale vertical short engine
(projects/shorts-frank-abagnale/board_engine.py), itself forked from Troy /
Lincoln. ONE continuous camera over one 3600x6400 board world (9:16 exactly
— compact, no strips), typewriter tags, red rope network, KILLED stamp,
YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/michael-jackson-s1/
(BEAT-NOTES.md + STATE.md). Voice 54.745s, film DUR 56.7s = 1,701 frames.
12 photos, each once; NO background map (bare board — Theranos precedent).
Eight YEAR_CARDs (1958, 1982, 1983, 1988, 1993, 2005, 2009, 2016 — one per
spoken year). ONE stamp: KILLED on Forest Lawn (the place photo, L8 death
beat, 40.47). No other stamp; no stamp on any person or body photo (there
is no body photo).

HARD FLAG (BEAT-NOTES.md): SOLO MJ PORTRAITS ONLY — never a photo showing
any child. Verified by viewing every MJ frame: the Alan Light 1988 Honolulu
set is almost entirely MJ WITH a child (James Safechuck) — the frames
"Michael Jackson, 1988 (3661952211).jpg" (a hotel, no MJ), "Michael Jackson
- High Res version (4518179397).jpg", "(3661952885)", "(3661953219)",
"(3662753754)", "(3662754878)" were ALL REJECTED (child present or no MJ).
Used: "Michael Jackson 1988.jpg" (Alan Light solo close-up, cropped left
10% to remove a stranger's sleeve fragment) as the hub; Zoran Veselinovic's
two Vienna 1988 stage shots (solo, B&W) for the moonwalk + legacy beats;
the PD 1984 White House photo (MJ + the Reagans, adults only) for the
Grammys beat. The 1993 beat gets a document card + LA courthouse place
photo only — no accuser photo exists in the plan and none may be added.
Thriller album cover, Motown publicity stills, Jackson 5 press photos are
COPYRIGHTED — never used. No free footage clip is planned.

Fact holds (BEAT-NOTES.md): 1993 stated only as accusation + settlement +
no charges filed (public record, no guilt/innocence asserted); 2005
acquittal is a court verdict (June 13, 2005); $825m is Forbes' 2016 figure;
the settlement figure (~$15-23m, sources vary) is NOT in the script and
must NOT appear on screen. "moonwalked" is spoken via spoken.json as
"moon walked" for the aligner — confirm by listening it sounds like
"moonwalked".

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
    above it) + cross-links at Rows A, C and E. Every rope draws
    progressively on its photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.50-0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=150,
    underline y=400), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamp: KILLED on Forest Lawn (place photo only) at "died" 40.47.
    The stamp's t0 also appears in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any film still or poster, any fake photograph of a
real person, any photo showing a child, any Thriller/Motown/Jackson 5
copyrighted image, any concert/performance/TV footage, the 1993 settlement
figure on screen. Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    mj_hub="mj_hub.jpg", o2_arena="o2_arena.jpg",
    gary_indiana="gary_indiana.jpg", white_house="white_house.jpg",
    grammy="grammy.jpg", mj_stage="mj_stage.jpg",
    pasadena="pasadena.jpg", neverland="neverland.jpg",
    la_court="la_court.jpg", santa_maria="santa_maria.jpg",
    forest_lawn="forest_lawn.jpg", mj_vienna="mj_vienna.jpg").items()}
# Crops (briefed): mj_hub only — the Alan Light solo close-up has a
# stranger's green-striped sleeve at the far left edge (x 0-230 of 896;
# the first 90px crop left ~140px of it, a quarter of the photo — fixed
# 2026-12-06 after the proof showed it). Crop (230,0,896,1000) removes it
# to a ~10px edge strip; MJ's face + cap fully in frame. Every other photo
# is used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: the first "Neverland Ranch (14454994488).jpg" was a
# tree-bark close-up — replaced by "Neverland Ranch(14641191312).jpg"
# (gatehouse + oaks + hills, the ranch entrance). The Grammy is the 2003
# Technical Grammy statuette (generic object visual, plaque illegible at
# card size — Abagnale Ford-cheque precedent).
CROPS = {"mj_hub": (230, 0, 896, 1000)}

W, H, FPS = 1080, 1920, 30
DUR = 56.7  # 1,701 frames; voice 54.745 + 1.955 tail (film 56.7s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (52.7-56.7)
CTA_TITLE = "MICHAEL JACKSON"   # red serif title
CTA_SUB1 = "KING OF POP \u00b7 1958\u20132009"  # mono (<=1000px at 40px mono)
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
# (MAP_KEY None — bare board, Theranos precedent). The Grammy statuette is
# a photo CARD (grammy, Row B) — a generic object visual for the eight
# Grammys, not a Thriller album cover (copyrighted).
# Layout: hub row y~800 — mj_hub (550w) at (1200,800), o2_arena (650w) at
# (2400,800); two columns x=900 / x=2700, rows A-E y 1900-5100.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("mj_hub", 1200, 800, 550), ("o2_arena", 2400, 800, 650),
    ("gary_indiana", 900, 1900, 600), ("white_house", 2700, 1900, 600),
    ("grammy", 900, 2700, 550), ("pasadena", 2700, 2700, 600),
    ("mj_stage", 900, 3500, 550), ("neverland", 2700, 3500, 650),
    ("la_court", 900, 4300, 600), ("santa_maria", 2700, 4300, 600),
    ("forest_lawn", 900, 5100, 650), ("mj_vienna", 2700, 5100, 550),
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
# Camera: start on the hub row + hook z~0.60; glide down; punch-in
# z 0.85 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.50-0.55;
# pull-back to full board z=0.30 completes at 54.7 (CTA text appears at
# CTA_T 52.7 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: L2 "eleven"/"Jackson" (8.55/9.37) are NOT re-punched —
# no Jackson 5 photo exists (copyrighted); the Gary punch + Row A cluster
# + "NUMBER ONE AT ELEVEN" paper carry the beat. L8 "doctor"/"convicted"
# (44.95/45.69) are NOT re-punched — no doctor photo exists; the
# forest_lawn hold carries the beat.
K = [
     (0.0, 1800, 1100, 0.57, 0),     # opening: hub row, both hub photos in frame
     (0.70, 1200, 1224, 0.85, 0),    # mj_hub punch ("died") + hook oval
     (1.4, 1200, 1224, 0.86, 0),     # mj_hub hold
     (2.2, 1200, 1210, 0.87, 0),     # mj_hub drift
     (3.5, 1800, 1500, 0.40, 0),     # glide to hub ("Michael" 3.45 lands on the settling hub)
     (4.0, 1800, 1500, 0.40, 0),     # L2 glide to gary starts here (arrives at "nineteen" 5.01)
     (5.01, 900, 2324, 0.85, 0),     # gary punch (arrives ON the year word; 1958 card [5.01,6.41] over the static punch)
     (5.7, 900, 2324, 0.86, 0),      # gary hold
     (6.7, 900, 2310, 0.87, 0),      # gary drift ("Gary" 6.01 sits in the hold)
     (7.6, 1800, 1900, 0.40, 0),     # L2 tail glide to Row A cluster
     (9.5, 1800, 1910, 0.41, 0),     # Row A drift (keeps the camera visibly moving through the long L2 tail)
     (11.0, 1800, 1900, 0.40, 0),    # L3 glide to white_house starts here (arrives at "eighty-two" 12.01)
     (12.01, 2700, 2324, 0.85, 0),   # white_house punch (arrives ON the year word; 1982 card [12.01,13.41] over the static punch)
     (12.69, 2700, 2324, 0.86, 0),   # white_house hold ("Thriller" 12.69 sits in the hold)
     (13.4, 2700, 2324, 0.86, 0),    # white_house hold
     (13.97, 2700, 2324, 0.86, 0),   # hold (snap to Row B cluster between samples 13.9/14.0 so caption 16 [13.42-14.37] has a free slot at static framings)
     (14.03, 1800, 2700, 0.40, 0),   # Row B cluster (0.06s snap = a hard cut, the house style)
     (14.5, 1800, 2700, 0.40, 0),    # Row B cluster hold
     (16.53, 900, 3124, 0.85, 0),    # grammy punch ("eight")
     (17.2, 900, 3124, 0.86, 0),     # grammy hold
     (17.5, 900, 3124, 0.86, 0),     # L4 glide to mj_stage starts here (arrives at "eighty-three" 18.39)
     (18.39, 900, 3924, 0.85, 0),    # mj_stage punch (arrives ON the year word; 1983 card [18.39,19.79] over the static punch)
     (19.6, 900, 3924, 0.86, 0),     # mj_stage hold ("moonwalked" 18.96 sits in the hold)
     (20.5, 1800, 3500, 0.40, 0),    # Row C cluster (pasadena, Motown 25 venue)
     (21.9, 1800, 3500, 0.40, 0),    # L5 glide to neverland starts here (arrives at "eighty-eight" 22.76)
     (22.76, 2700, 3924, 0.85, 0),   # neverland punch (arrives ON the year word; 1988 card [22.76,24.16] over the static punch)
     (23.30, 2700, 3924, 0.86, 0),   # neverland hold ("bought" 23.30 sits in the hold)
     (24.0, 2700, 3924, 0.86, 0),    # neverland hold
     (25.8, 2700, 3910, 0.87, 0),    # neverland drift ("Neverland" 25.11 sits in the hold)
     (27.0, 1800, 4300, 0.40, 0),    # L5 tail glide to Row D cluster
     (28.3, 1800, 4300, 0.40, 0),    # L6 glide to la_court starts here (arrives at "ninety-three" 29.30)
     (29.30, 900, 4724, 0.85, 0),    # la_court punch (arrives ON the year word; 1993 card [29.30,30.70] over the static punch)
     (30.12, 900, 4724, 0.86, 0),    # la_court hold ("accused" 30.12 sits in the hold)
     (30.8, 900, 4724, 0.86, 0),     # la_court hold
     (32.25, 900, 4710, 0.87, 0),    # la_court drift ("settled" 32.25)
     (34.0, 1800, 4300, 0.40, 0),    # Row D cluster ("no charges ever filed" ends 34.78)
     (34.9, 1800, 4300, 0.40, 0),    # L7 glide to santa_maria starts here (arrives at "five" 35.84)
     (35.84, 2700, 4724, 0.85, 0),   # santa_maria punch (arrives ON the year word; 2005 card [35.84,37.24] over the static punch)
     (36.63, 2700, 4724, 0.86, 0),   # santa_maria hold ("ten" 36.63 sits in the hold)
     (37.3, 2700, 4724, 0.86, 0),    # santa_maria hold
     (39.0, 2700, 4710, 0.87, 0),    # santa_maria drift ("guilty" 39.00)
     (40.38, 1800, 5100, 0.40, 0),   # L8 glide to Row E cluster
     (40.47, 900, 5524, 0.85, 0),    # forest_lawn punch ("died") + KILLED stamp (0.09s whip from the cluster key)
     (41.2, 900, 5524, 0.86, 0),     # forest_lawn hold
     (42.25, 900, 5510, 0.87, 0),    # forest_lawn drift ("June" 42.25; 2009 year card 43.38-44.78 over the static hold)
     (44.95, 900, 5524, 0.85, 0),    # forest_lawn hold ("doctor" 44.95, "convicted" 45.69 — no doctor photo exists; the place photo carries the beat)
     (47.0, 1800, 5100, 0.40, 0),    # Row E cluster glide (L8 tail ends 47.58)
     (47.7, 1800, 5100, 0.40, 0),    # L9 glide to mj_vienna starts here (arrives at "sixteen" 48.69)
     (48.69, 2700, 5524, 0.85, 0),   # mj_vienna punch (arrives ON the year word; 2016 card [48.69,50.09] over the static punch)
     (49.29, 2700, 5524, 0.86, 0),   # mj_vienna hold ("estate" 49.29 sits in the hold)
     (50.0, 2700, 5524, 0.86, 0),    # mj_vienna hold
     (50.8, 2700, 5510, 0.87, 0),    # mj_vienna drift ("eight hundred and twenty-five million" 50.02-51)
     (52.7, 2700, 5524, 0.86, 0),    # hold through CTA_T ("Watch" 53.10 spoken during the CTA)
     (54.7, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (56.7, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 4
# ("NUMBER ONE AT ELEVEN") uses slot "below2" so it cannot collide with
# tag 3 ("GARY, INDIANA · 1958", below1, still alive until 9.51) on the
# same photo.
TAGS = [
        ("mj_hub", "THE KING OF POP", 0.0, "below1", 0),
        ("o2_arena", "THE COMEBACK \u00b7 LONDON", 3.45, "below1", 0),
        ("gary_indiana", "GARY, INDIANA \u00b7 1958", 6.01, "below1", 0),
        ("gary_indiana", "NO. 1 AT 11", 8.55, "above", 60),
        ("white_house", "THRILLER \u00b7 1982", 12.69, "below1", 0),
        ("grammy", "EIGHT GRAMMYS \u00b7 ONE NIGHT", 16.53, "above", 0),
        ("mj_stage", "THE MOONWALK \u00b7 1983", 18.96, "below1", 0),
        ("neverland", "NEVERLAND \u00b7 1988", 25.11, "below1", 0),
        ("la_court", "1993 \u00b7 SETTLED OUT OF COURT", 30.12, "below1", 0),
        ("santa_maria", "NOT GUILTY \u00b7 ALL TEN COUNTS", 36.63, "below1", 0),
        ("forest_lawn", "JUNE 25, 2009", 40.47, "below1", 0),
        ("mj_vienna", "ESTATE \u00b7 $825 MILLION \u00b7 2016", 49.29, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A, C and E. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the mj_hub hub to every photo — the
# rail is the spoke distributor (mj_hub -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A, C and E, mj_hub -> o2
# opening rope). Direct centre-to-centre spokes were rejected: they would
# cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1489, 800), (2061, 800), 0.0, 1.2),       # mj_hub -> o2_arena (the man + the comeback)
    ((1200, 1227), (1200, 1320), 0.0, 1.2),     # mj_hub -> rail (bottom edge 1227 after the sleeve crop)
    ((2400, 1031), (2400, 1320), 0.0, 1.2),     # o2_arena -> rail
    ((900, 1320), (900, 1661), 4.73, 1.2),      # rail -> gary_indiana
    ((2700, 1320), (2700, 1684), 11.55, 1.2),   # rail -> white_house
    ((900, 2139), (900, 2380), 11.55, 1.2),     # gary_indiana -> grammy
    ((2700, 2116), (2700, 2487), 17.93, 1.2),   # white_house -> pasadena
    ((900, 3020), (900, 3066), 17.93, 1.2),     # grammy -> mj_stage
    ((2700, 2913), (2700, 3254), 22.30, 1.2),   # pasadena -> neverland
    ((900, 3934), (900, 4061), 28.86, 1.2),     # mj_stage -> la_court
    ((2700, 3746), (2700, 4100), 35.13, 1.2),   # neverland -> santa_maria
    ((900, 4539), (900, 4842), 40.38, 1.2),     # la_court -> forest_lawn
    ((2700, 4500), (2700, 4880), 47.95, 1.2),   # santa_maria -> mj_vienna
    ((1214, 1900), (2386, 1900), 11.55, 1.2),   # cross-link Row A
    ((1189, 3500), (2361, 3500), 22.30, 1.2),   # cross-link Row C
    ((1239, 5100), (2411, 5100), 47.95, 1.2),   # cross-link Row E
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: mj_hub (hook), o2_arena, gary_indiana, white_house, grammy,
# mj_stage, neverland, santa_maria, forest_lawn. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1110, 740), 200, 280, 0.70, 0.5),    # mj_hub (the hook — "died at fifty"; centred on the face+cap after the sleeve crop)
    ((2400, 800), 280, 180, 3.45, 0.5),    # o2_arena (the comeback)
    ((900, 1900), 260, 170, 6.01, 0.5),    # gary_indiana (Gary)
    ((2700, 1900), 260, 170, 12.69, 0.5),  # white_house (Thriller / the award year)
    ((900, 2700), 200, 220, 16.53, 0.5),   # grammy (eight Grammys)
    ((900, 3500), 260, 320, 18.96, 0.5),   # mj_stage (the moonwalk)
    ((2700, 3500), 280, 180, 23.30, 0.5),  # neverland (the ranch)
    ((2700, 4300), 260, 170, 36.63, 0.5),  # santa_maria (the trial)
    ((900, 5100), 280, 200, 40.47, 0.5),   # forest_lawn (the death)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1958" at L2 (spoken "nineteen" 5.01), "1982" at L3
# (spoken "eighty-two" 12.01), "1983" at L4 (spoken "eighty-three" 18.39),
# "1988" at L5 (spoken "eighty-eight" 22.76), "1993" at L6 (spoken
# "ninety-three" 29.30), "2005" at L7 (spoken "five" 35.84), "2009" at L8
# (spoken "nine" 43.38), "2016" at L9 (spoken "sixteen" 48.69). Each card
# is 1.4s so no two overlap in time — the engine shows only the first
# matching card.
YEAR_CARDS = [(5.01, 6.41, "1958"), (12.01, 13.41, "1982"), (18.39, 19.79, "1983"), (22.76, 24.16, "1988"), (29.30, 30.70, "1993"), (35.84, 37.24, "2005"), (43.38, 44.78, "2009"), (48.69, 50.09, "2016")]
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
            d.text(((W-w2)/2, 150), s2, font=f2, fill=(240, 236, 225, al))
            d.line([(W/2-180, 400), (W/2+180, 400)], fill=RED+(al,), width=8)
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
    # either photo column). "$825 MILLION" sits at y=5900 (not 5100) so the
    # 2016 year card never meets it during the L9 approach framing.
    add(make_paper([('KING OF POP', 36)], 600, 200), 1800, 1550, 0, 0.0, "make_paper", 600, 200)
    add(make_paper([('NUMBER ONE', 36), ('AT ELEVEN', 36)], 600, 260), 1800, 2500, 0, 4.73, "make_paper", 600, 260)
    add(make_paper([('THRILLER', 36), ('BEST-SELLING ALBUM', 36), ('OF ALL TIME', 36)], 700, 340), 1800, 3300, 0, 11.55, "make_paper", 700, 340)
    add(make_paper([('SETTLED OUT', 36), ('OF COURT', 36), ('NO CHARGES FILED', 36)], 700, 340), 1800, 4100, 0, 28.86, "make_paper", 700, 340)
    add(make_paper([('NOT GUILTY', 36), ('ALL TEN COUNTS', 36)], 600, 260), 1800, 4900, 0, 35.13, "make_paper", 600, 260)
    add(make_paper([('$825 MILLION', 36), ('2016', 36)], 600, 260), 1800, 5900, 0, 47.95, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["mj_hub"], 550, crop=CROPS["mj_hub"]), 1200, 800, -2, 0.0, "make_card", 550, PHOTO["mj_hub"]["h"])  # crop MUST be passed here — CROPS only feeds PHOTO h otherwise (proof 2 showed the full sleeve + a 7.5% vertical stretch)
    add(make_card(IMG["o2_arena"], 650), 2400, 800, 2, 0.0, "make_card", 650, PHOTO["o2_arena"]["h"])
    add(make_card(IMG["gary_indiana"], 600), 900, 1900, -2, 4.73, "make_card", 600, PHOTO["gary_indiana"]["h"])
    add(make_card(IMG["white_house"], 600), 2700, 1900, 2, 4.73, "make_card", 600, PHOTO["white_house"]["h"])
    add(make_card(IMG["grammy"], 550), 900, 2700, -2, 11.55, "make_card", 550, PHOTO["grammy"]["h"])
    add(make_card(IMG["pasadena"], 600), 2700, 2700, 2, 11.55, "make_card", 600, PHOTO["pasadena"]["h"])
    add(make_card(IMG["mj_stage"], 550), 900, 3500, -2, 17.93, "make_card", 550, PHOTO["mj_stage"]["h"])
    add(make_card(IMG["neverland"], 650), 2700, 3500, 2, 17.93, "make_card", 650, PHOTO["neverland"]["h"])
    add(make_card(IMG["la_court"], 600), 900, 4300, -2, 28.86, "make_card", 600, PHOTO["la_court"]["h"])
    add(make_card(IMG["santa_maria"], 600), 2700, 4300, 2, 35.13, "make_card", 600, PHOTO["santa_maria"]["h"])
    add(make_card(IMG["forest_lawn"], 650), 900, 5100, -2, 40.38, "make_card", 650, PHOTO["forest_lawn"]["h"])
    add(make_card(IMG["mj_vienna"], 550), 2700, 5100, 2, 47.95, "make_card", 550, PHOTO["mj_vienna"]["h"])
    # ONE stamp: KILLED on Forest Lawn (the PLACE photo, L8 death beat).
    # Never on a person or body photo — there is no body photo.
    return [(make_stamp("KILLED"), (900, 5100), -12, 40.47, None)]

SHAKE_TIMES = (40.47,)  # stamp slam: KILLED on Forest Lawn (the death beat); shake 0.35 s, RGB split 0.2 s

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
