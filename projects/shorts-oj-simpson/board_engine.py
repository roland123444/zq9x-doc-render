"""O.J. Simpson — SHORT (vertical 9:16). Forked from the Lincoln short engine
(projects/shorts-lincoln/board_engine.py), itself forked from the Jack the
Ripper vertical short engine. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope network,
KILLED stamp, YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis
code. BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/oj-simpson-s1/
(BEAT-NOTES.md + script.txt). Voice 56.45s, film DUR 58.47s = 1,754 frames.
12 photos, each once; la_map is the feathered background map, not a card.
Three YEAR_CARDs (1995 at L1, 1994 at L3, 1995 at L5). One stamp (KILLED on
brentwood, the Bundy Drive place pic — never a body). Facts checked against
~/workspace/long-form-videos/oj-simpson/FACT-NOTES.md. The O.J. LONG v2 has
a KNOWN FLAW (all 80 tags pile up unreadably in its last ~14s, accepted
as-is) — this short keeps its tag count small (12) and its end-card clean.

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
 9. Stamps: KILLED on PLACE photos only, never bodies. Each stamp's t0
    must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page. Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail. No fabricated portrait of a real
person — every portrait is a real photo (fuhrman.jpg is a real portrait
of Mark Fuhrman, verified by viewing; the Rockingham home has no photo,
so the white Bronco found there stands in, labelled by tag only).
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    oj_1994="oj_simpson_1994.jpg", oj_1990="oj_simpson_1990.jpg",
    nicole="nicole_license.jpg", ron="ron_goldman_1985.jpg",
    brentwood="brentwood.jpg", bronco="bronco_1993.jpg",
    courthouse="courthouse.jpg", ito="judge_ito_1995.jpg",
    clark="clark_2011.jpg", fuhrman="fuhrman.jpg",
    darden="darden_1995.jpg", cochran="cochran_2001.jpg",
    la_map="la_map.png").items()}
# No crops: every asset is used whole (nothing modern/anachronistic to cut).

W, H, FPS = 1080, 1920, 30
DUR = 58.47  # 1,754 frames; voice 56.45 + 2.02 tail (film 45-59s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.47-58.47)
CTA_TITLE = "O.J. SIMPSON"   # red serif title
CTA_SUB1 = "THE TRIAL OF THE CENTURY"  # mono (the long's title, shortened to fit)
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
# Layout: hub row y~800 — oj_1994 mugshot (700w) at (1200,800), oj_1990
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-E y 2000-5600
# (spacing 900 — the portraits are tall, 594-941 world high).
# la_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is oj_1994, not the map). World heights
# h are measured from the real image aspect.
LAYOUT = [
    ("oj_1994", 1200, 800, 700), ("oj_1990", 2400, 800, 600),
    ("nicole", 900, 2000, 500), ("ron", 2700, 2000, 500),
    ("brentwood", 900, 2900, 650), ("bronco", 2700, 2900, 600),
    ("courthouse", 900, 3800, 600), ("ito", 2700, 3800, 500),
    ("clark", 900, 4700, 500), ("fuhrman", 2700, 4700, 500),
    ("darden", 900, 5600, 500), ("cochran", 2700, 5600, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: la_map (1080x1707, aspect 0.633) feathered behind the top area,
# like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1600*1707/1080
# = 2528. Board px, NOT R-multiplied: a map of world width 1600 occupies
# 1600 board px. Covers x 1000-2600, y 235-2763 (centre (1800, 1499)) —
# behind the hub row + Row A + top of Row B.
MAP_KEY = "la_map"
MAP_CX, MAP_CY = 1800, 1499
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 2528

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
    # Map hub background (la_map, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.42, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the oj_1994+oj_1990 top row + hook z~0.55; punch the
# mugshot on "October" (0.47) and HOLD it through the hook numbers (the
# pull-back waits until 4.0 so the hook tag never slides off-frame);
# punch oj_1990 on "OJ" (6.26); glide down the board as the narration
# moves through the victims, the glove, the trial; PUNCH-IN (z 0.85-0.90)
# on each named photo at the moment the narration names it, then pull back
# to cluster holds (z 0.42). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: brentwood is re-punched at "Bundy" (25.61) — the L4
# line names the place again and the tag anchors there; no photo is
# re-punched except brentwood. The courthouse IS punched (26.91) — a
# cluster framing left it at 271px, under the 432px rule.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: oj_1994+oj_1990 top row + hook
     (0.47, 1200, 1223, 0.85, 0),    # oj_1994 punch (October)
     (1.1, 1200, 1223, 0.86, 0),     # oj_1994 hold
     (4.0, 1800, 1000, 0.55, 0),     # pull back to hub row (hook tag faded by 4.0)
     (6.26, 2400, 1223, 0.85, 0),    # oj_1990 punch (OJ)
     (6.9, 2400, 1223, 0.86, 0),     # oj_1990 hold
     (11.5, 2400, 1223, 0.86, 0),    # oj_1990 hold through L2 (glove beat)
     (12.29, 1800, 2100, 0.42, 0),   # L3 cluster Row A (nicole+ron)
     (14.43, 900, 2400, 0.90, 0),    # nicole punch (Nicole)
     (15.0, 900, 2400, 0.91, 0),     # nicole hold
     (15.64, 2700, 2400, 0.90, 0),   # ron punch (Ron)
     (16.2, 2700, 2400, 0.91, 0),    # ron hold
     (16.76, 900, 3323, 0.85, 0),    # brentwood punch (stabbed) + KILLED stamp
     (17.4, 900, 3323, 0.86, 0),     # brentwood hold
     (19.62, 1800, 2900, 0.50, 0),   # L4 glide mid (toward bronco)
     (20.3, 2700, 3323, 0.85, 0),    # bronco punch (home)
     (21.0, 2700, 3323, 0.86, 0),    # bronco hold
     (22.5, 2700, 3323, 0.86, 0),    # bronco hold 2 (second glove beat)
     (25.61, 900, 3323, 0.85, 0),    # brentwood re-punch (Bundy)
     (26.0, 900, 3323, 0.86, 0),     # brentwood hold
     (26.91, 900, 4223, 0.85, 0),    # courthouse punch (trial) — L5 opens on the courthouse, not a cluster
     (27.5, 900, 4223, 0.86, 0),     # courthouse hold
     (29.4, 2700, 4200, 0.90, 0),    # ito punch (Judge)
     (30.0, 2700, 4200, 0.91, 0),    # ito hold
     (32.91, 1800, 4700, 0.42, 0),   # L6 cluster Row D (clark+fuhrman)
     (37.11, 900, 5100, 0.90, 0),    # clark punch (one — 1 in 170 million)
     (37.8, 900, 5100, 0.91, 0),     # clark hold
     (38.96, 1800, 4700, 0.42, 0),   # L7 cluster Row D
     (41.77, 2700, 5100, 0.90, 0),   # fuhrman punch (Mark)
     (42.4, 2700, 5100, 0.91, 0),    # fuhrman hold
     (44.73, 1800, 5600, 0.42, 0),   # L8 cluster Row E (darden+cochran)
     (46.23, 900, 6000, 0.90, 0),    # darden punch (try)
     (47.0, 900, 6000, 0.91, 0),     # darden hold (struggled / too tight)
     (49.76, 2700, 6023, 0.85, 0),   # cochran punch (Johnnie)
     (50.5, 2700, 6023, 0.86, 0),    # cochran hold
     (53.8, 1800, 5600, 0.42, 0),    # Row E cluster (the famous sentence) — waits for the cochran tag to fade (53.76)
     (54.47, 1800, 5600, 0.42, 0),   # hold the cluster through CTA start
     (56.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board (CTA text appears at 54.47 over the settling board)
     (58.47, 1800, 3200, 0.30, 0),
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
# Tag 7 dx=+150 keeps the tag in frame while the camera sits on the L5
# cluster (courthouse centre is far left at cluster zoom).
# Tag 12 t0 is "Johnnie" (49.76, the cochran punch) — it types while the
# camera is settled on Cochran and fades before the CTA (54.47).
TAGS = [
        ("oj_1994", "3 OCTOBER 1995 · NOT GUILTY", 0.0, "below1", 0),
        ("oj_1990", "FOOTBALL HERO · HEISMAN 1968", 6.26, "below1", 0),
        ("nicole", "NICOLE BROWN SIMPSON — 35", 14.43, "below1", 0),
        ("ron", "RON GOLDMAN — 25", 15.64, "below1", 0),
        ("bronco", "SECOND GLOVE · ROCKINGHAM", 20.3, "below1", 0),
        ("brentwood", "BUNDY DRIVE", 25.61, "below1", 0),
        ("courthouse", "THE TRIAL BEGINS", 26.91, "below1", 150),
        ("ito", "FIRST TRIAL ON TV", 30.94, "below1", 0),
        ("clark", "1 IN 170 MILLION", 37.11, "below1", 0),
        ("fuhrman", "MARK FUHRMAN · NO WARRANT", 41.77, "below1", 0),
        ("darden", "TRY ON THE GLOVES", 46.23, "below1", 0),
        ("cochran", "IF IT DOES NOT FIT, YOU MUST ACQUIT", 49.76, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # oj_1994 -> oj_1990 (defendant + hero)
    ((1200, 1284), (1200, 1320), 0.0, 1.2),     # oj_1994 -> rail
    ((900, 1320), (900, 1656), 12.29, 1.2),     # rail -> nicole
    ((2700, 1320), (2700, 1689), 12.29, 1.2),   # rail -> ron
    ((900, 2344), (900, 2642), 12.29, 1.2),     # nicole -> brentwood
    ((2700, 2311), (2700, 2661), 19.62, 1.2),   # ron -> bronco
    ((900, 3158), (900, 3516), 26.84, 1.2),     # brentwood -> courthouse
    ((2700, 3139), (2700, 3403), 26.84, 1.2),   # bronco -> ito
    ((900, 4084), (900, 4353), 32.91, 1.2),     # courthouse -> clark
    ((2700, 4197), (2700, 4355), 38.96, 1.2),   # ito -> fuhrman
    ((900, 5047), (900, 5285), 44.73, 1.2),     # clark -> darden
    ((2700, 5045), (2700, 5193), 49.76, 1.2),   # fuhrman -> cochran
    ((1164, 2000), (2436, 2000), 12.29, 1.2),   # cross-link Row A
    ((1239, 2900), (2386, 2900), 19.62, 1.2),   # cross-link Row B (keeps red in frame on the bronco glide)
    ((1164, 5600), (2386, 5600), 44.73, 1.2),   # cross-link Row E (keeps red in frame on the cochran glide)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 800), 300, 420, 0.47, 0.5),    # oj_1994 mugshot (October)
    ((900, 2900), 280, 200, 16.76, 0.5),   # brentwood (stabbed)
    ((900, 3800), 260, 230, 26.91, 0.5),   # courthouse (trial)
    ((2700, 4700), 220, 280, 41.77, 0.5),  # fuhrman (Mark)
    ((2700, 5600), 260, 330, 49.76, 0.5),  # cochran (Johnnie)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1995" at L1 (spoken "nineteen" 1.05), "1994" at L3
# (spoken "nineteen" 13.36), "1995" again at L5 (spoken "nineteen" 28.07).
# ~2.5s each.
YEAR_CARDS = [(1.05, 3.55, "1995"), (13.36, 15.86, "1994"), (28.07, 30.57, "1995")]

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
    # either photo column). P5 is 700 wide (two lines) — it fits the middle
    # gap (1450-2150 clears both columns).
    add(make_paper([('100 MILLION WATCHED', 36)], 500, 220), 1800, 1500, 0, 2.24, "make_paper", 500, 220)
    add(make_paper([('12 JUNE 1994', 36)], 500, 220), 1800, 2450, 0, 12.29, "make_paper", 500, 220)
    add(make_paper([('A LEATHER GLOVE', 36)], 500, 220), 1800, 3350, 0, 18.6, "make_paper", 500, 220)
    add(make_paper([('1 IN 170 MILLION', 36)], 600, 220), 1800, 4250, 0, 37.11, "make_paper", 600, 220)
    add(make_paper([('IF IT DOES NOT FIT', 36), ('YOU MUST ACQUIT', 36)], 700, 260), 1800, 5850, 0, 52.78, "make_paper", 700, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["oj_1994"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["oj_1994"]["h"])
    add(make_card(IMG["oj_1990"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["oj_1990"]["h"])
    add(make_card(IMG["nicole"], 500), 900, 2000, 2, 12.29, "make_card", 500, PHOTO["nicole"]["h"])
    add(make_card(IMG["ron"], 500), 2700, 2000, -2, 12.29, "make_card", 500, PHOTO["ron"]["h"])
    add(make_card(IMG["brentwood"], 650), 900, 2900, 2, 12.29, "make_card", 650, PHOTO["brentwood"]["h"])
    add(make_card(IMG["bronco"], 600), 2700, 2900, -2, 19.62, "make_card", 600, PHOTO["bronco"]["h"])
    add(make_card(IMG["courthouse"], 600), 900, 3800, 2, 26.84, "make_card", 600, PHOTO["courthouse"]["h"])
    add(make_card(IMG["ito"], 500), 2700, 3800, -2, 26.84, "make_card", 500, PHOTO["ito"]["h"])
    add(make_card(IMG["clark"], 500), 900, 4700, 2, 32.91, "make_card", 500, PHOTO["clark"]["h"])
    add(make_card(IMG["fuhrman"], 500), 2700, 4700, -2, 32.91, "make_card", 500, PHOTO["fuhrman"]["h"])
    add(make_card(IMG["darden"], 500), 900, 5600, 2, 44.73, "make_card", 500, PHOTO["darden"]["h"])
    add(make_card(IMG["cochran"], 600), 2700, 5600, -2, 44.73, "make_card", 600, PHOTO["cochran"]["h"])
    # One stamp, on a place photo only, never a body. It persists.
    return [(make_stamp("KILLED"), (900, 2900), -12, 16.76, None)]  # Brentwood — the killings happened there

SHAKE_TIMES = (16.76,)  # stamp slam: KILLED (stabbed); shake 0.35 s, RGB split 0.2 s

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
