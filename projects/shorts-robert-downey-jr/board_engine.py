"""Robert Downey Jr. — SHORT (vertical 9:16, #21 in the doc-shorts run).

Forked from the Alexander short engine (projects/shorts-alexander/
board_engine.py), itself forked from the Lincoln short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, PRISON + COMEBACK stamps, YEAR_CARDs, CTA
end card. NO warning/disclaimer/chapter/thesis code — deleted, not left dead.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/robert-downey-jr-s1/
(BEAT-NOTES.md + script.txt + voice, 2026-12-06). Voice 54.75s, film DUR
56.8s = 1,704 frames. 10 photos, each once; NO background map (MAP_KEY None
— no clean raster LA map verified; the hub row is the two RDJ portraits).
SEVEN year cards (1965, 1992, 1996, 1999, 2001, 2008, 2024). Two stamps:
PRISON on corcoran (the prison), COMEBACK on the helmet (the suit / Iron
Man turn — stamped at "suit", 39.85, as the camera whips to the helmet
punch). NO KILLED stamp — nobody dies in this story. NO long exists for this
topic — every image gathered fresh from Wikimedia Commons (PD/CC, licences
in ASSETS.md in the prep dir). NEVER a generated fake photograph of a real
person — portraits are real photos only (Alan Light 1990, Gage Skidmore
2014, Jasmin Hunter 2009); the Iron Man helmet is a GENERATED ILLUSTRATION
of an object, not a person.

FACT CHECKS (build pass, 2026-12-06): age-five debut CONFIRMED — Wikipedia
"At the age of five, Downey made his acting debut in his father Robert
Downey Sr.'s film Pound (1970)". Sober since July 2003 CONFIRMED — Wikipedia
"Downey maintains that he has been drug-free since July 2003" (the short
states only "he got clean" with no date, so no build risk either way).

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
 9. Stamps: PRISON / COMEBACK on place/turn photos, never bodies. Each
    stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).
10. CTA (Taylor Swift v2 fix): the title is SERIF 100 (110 measured 1076px
    — over the 1000px limit); SUB1 is wrapped into TWO mono-40 lines
    (title y700, sub1a y880, sub1b y950, sub2 y1030). Audit gate (s):
    every CTA line <=1000px wide with >=40px margins.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any film still / TV still / poster (not free).
Tags type at 22 chars/s. No child, no blood close-up, no bodies, no gore,
no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    rdj_young="rdj_young.jpg", rdj_1990b="rdj_1990b.jpg",
    sunset_blvd="sunset_blvd.jpg", corcoran="corcoran.jpg",
    hollywood_sign="hollywood_sign.jpg", helmet="helmet.jpg",
    rdj_2014a="rdj_2014a.jpg", oscar_statue="oscar_statue.jpg",
    rdj_2014b="rdj_2014b.jpg", rdj_2009="rdj_2009.jpg").items()}
# Crops: none. PHOTO heights below are measured from the real image aspect
# so audit and draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 56.8  # 1,704 frames; voice 54.75 + 2.05 tail (film 56.8s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (52.8-56.8)
CTA_TITLE = "ROBERT DOWNEY JR."   # red serif title, SERIF 100 (110 = 1076px, over the 1000px gate)
CTA_SUB1A = "FROM A PRISON CELL"  # mono 40 (432px)
CTA_SUB1B = "TO THE TOP OF HOLLYWOOD"  # mono 40 (552px)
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
# Layout: hub row y~800 — rdj_young (700w) at (1200,800), rdj_1990b (600w)
# at (2400,800); two columns x=900 / x=2700, rows A-D y 1950-5250.
# NO background map (MAP_KEY None) — the hub row is the two RDJ portraits.
# (The audit's rope-connectivity hub is rdj_young, not a map.)
LAYOUT = [
    ("rdj_young", 1200, 800, 700), ("rdj_1990b", 2400, 800, 600),
    ("sunset_blvd", 900, 1950, 600), ("corcoran", 2700, 1950, 600),
    ("hollywood_sign", 900, 3050, 600), ("helmet", 2700, 3050, 500),
    ("rdj_2014a", 900, 4150, 600), ("oscar_statue", 2700, 4150, 500),
    ("rdj_2014b", 900, 5250, 600), ("rdj_2009", 2700, 5250, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No background map in this short (MAP_KEY None — plain board until then).
MAP_KEY = None
MAP_CX, MAP_CY = 1800, 892
MAP_X0, MAP_Y0, MAP_W, MAP_H = 0, 0, 0, 0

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
    # Map hub background — skipped entirely (MAP_KEY is None).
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
# (photo centre at screen y=500, cy = cy_photo + 460/z — centre-at-600 left
# the tall portrait below 90% visible but clipped at the bottom edge; at
# y=500 the neighbour below is FULLY in frame); a short hold key follows
# each fast punch so the tag types while the camera is still on the photo.
# Cluster holds z=0.43, cx=1800 (two-column clusters need z<=0.43 for both
# columns to fit fully in frame). Final pull-back to full board z=0.30.
# NEVER FROZEN: drift keys ~4s apart (max key gap 3.41s).
# Deliberate skips: rdj_1990b is punched at its L1 naming ("Robert", 3.76)
# AND at L3 ("Chaplin", 14.04) — same card, camera revisit, not a reuse.
# The L9 "Hollywood" (52.07) is NOT re-punched — rdj_2009 was punched at
# "prison" (50.86) 1.2s earlier; a whip up to the sign and back would break
# the closing glide.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.50, 1200, 1341, 0.85, 0),    # rdj_young punch (prison)
     (1.1, 1200, 1341, 0.86, 0),     # rdj_young hold
     (3.76, 2400, 1341, 0.85, 0),    # rdj_1990b punch (Robert)
     (4.3, 2400, 1341, 0.86, 0),     # rdj_1990b hold
     (4.8, 1800, 1000, 0.50, 0),     # pull back to hub row (L2)
     (9.0, 1800, 1050, 0.52, 0),     # hub drift (eighties beat)
     (11.5, 1800, 1100, 0.53, 0),    # hub drift 2
     (14.04, 2400, 1323, 0.88, 0),   # rdj_1990b punch (Chaplin)
     (14.7, 2400, 1323, 0.89, 0),    # rdj_1990b hold
     (17.0, 1800, 2100, 0.55, 0),    # glide to Row A (L4)
     (20.41, 900, 2473, 0.88, 0),    # sunset punch (Sunset)
     (21.0, 900, 2473, 0.89, 0),     # sunset hold
     (23.8, 1800, 2300, 0.55, 0),    # glide toward corcoran (L5)
     (27.17, 2700, 2473, 0.88, 0),   # corcoran punch (prison) + PRISON stamp
     (27.8, 2700, 2473, 0.89, 0),    # corcoran hold
     (29.9, 1800, 2900, 0.55, 0),    # glide to Row B (L6)
     (32.5, 1800, 2900, 0.56, 0),    # Row B drift
     (35.75, 900, 3573, 0.88, 0),    # hollywood_sign punch (Hollywood)
     (36.4, 900, 3573, 0.89, 0),     # hollywood_sign hold
     (37.69, 900, 4673, 0.88, 0),    # rdj_2014a punch (clean)
     (38.3, 900, 4673, 0.89, 0),     # rdj_2014a hold (camera leaves for the helmet punch at 38.3; COMEBACK stamp lands on the helmet at 39.85)
     (40.60, 2700, 3561, 0.90, 0),   # helmet punch (Iron)
     (41.2, 2700, 3561, 0.91, 0),    # helmet hold
     (43.0, 1800, 4200, 0.43, 0),    # pull back to Row C cluster ($585m paper)
     (45.0, 900, 5773, 0.88, 0),     # rdj_2014b punch (highest-paid)
     (45.6, 900, 5773, 0.89, 0),     # rdj_2014b hold
     (48.70, 2700, 4673, 0.88, 0),   # oscar_statue punch (Academy)
     (50.3, 2700, 4673, 0.89, 0),    # oscar_statue hold (held to 50.3 so the 49.71-50.35 "Oppenheimer" caption has a free band — rdj_2009 is not yet on the board)
     (50.86, 2700, 5773, 0.88, 0),   # rdj_2009 punch (prison, L9)
     (51.5, 2700, 5773, 0.89, 0),    # rdj_2009 hold
     (52.8, 1800, 5350, 0.43, 0),    # Row C/D cluster (CTA_T; Row B off-frame at top)
     (55.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board (CTA text appears at 52.8 over the settling board)
     (56.8, 1800, 3200, 0.30, 0),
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
TAGS = [
        ("rdj_young", "FROM PRISON TO THE TOP", 0.0, "below1", 0),
        ("rdj_young", "BORN 1965 · ACTING AT FIVE", 5.10, "below1", 0),
        ("rdj_1990b", "CHAPLIN · OSCAR NOMINEE", 14.04, "below1", 0),
        ("sunset_blvd", "SUNSET BOULEVARD · 1996", 20.41, "below1", 0),
        ("corcoran", "THREE YEARS · CORCORAN", 27.17, "below1", 0),
        ("hollywood_sign", "FIRED FROM TELEVISION · 2001", 34.36, "below1", 0),
        ("helmet", "IRON MAN · $585 MILLION", 40.60, "below1", 0),
        ("rdj_2014b", "HIGHEST-PAID IN THE WORLD", 45.0, "below1", 0),
        ("oscar_statue", "ACADEMY AWARD · OPPENHEIMER", 48.70, "below1", 0),
        ("rdj_2009", "THE TOP OF HOLLYWOOD", 52.07, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row (y=1450,
# x 300-3300) + hub rope + hub spokes + rail spokes + vertical chains down
# each column (each photo linked to the one above it) + one cross-link at
# Row A (y=2100, below the "THREE YEARS" paper at y 1850-2050). A rope's t0
# is the later of the two photos it joins. Endpoints sit on photo rect
# edges (border 14) so the audit's near_photo (margin 5) maps each endpoint
# to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # rdj_young -> rdj_1990b (young + young)
    ((1200, 1325), (1200, 1450), 0.0, 1.2),     # rdj_young -> rail
    ((2400, 1249), (2400, 1450), 0.0, 1.2),     # rdj_1990b -> rail
    ((900, 1450), (900, 1711), 17.24, 1.2),     # rail -> sunset_blvd
    ((2700, 1450), (2700, 1680), 24.19, 1.2),   # rail -> corcoran
    ((900, 2189), (900, 2832), 30.21, 1.2),     # sunset -> hollywood_sign
    ((2700, 2220), (2700, 2786), 37.29, 1.2),   # corcoran -> helmet
    ((900, 3268), (900, 3686), 37.29, 1.2),     # hollywood_sign -> rdj_2014a
    ((2700, 3314), (2700, 3803), 44.56, 1.2),   # helmet -> oscar_statue
    ((900, 4614), (900, 4811), 43.69, 1.2),     # rdj_2014a -> rdj_2014b (draws on "world", 43.69 — the L8 photo lands at 44.56 as the camera punches)
    ((2700, 4497), (2700, 4915), 48.70, 1.2),   # oscar_statue -> rdj_2009 (draws on the Academy punch)
    ((1214, 2100), (2386, 2100), 24.19, 1.2),   # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 800), 300, 420, 0.50, 0.5),    # rdj_young (prison)
    ((900, 1950), 260, 200, 20.41, 0.5),   # sunset_blvd (Sunset)
    ((2700, 1950), 260, 220, 27.17, 0.5),  # corcoran (prison)
    ((900, 3050), 260, 180, 35.75, 0.5),   # hollywood_sign (Hollywood — also fills the 37.0 red gap mid-glide)
    ((900, 4150), 260, 380, 37.69, 0.5),   # rdj_2014a (clean — camera is on it; 39.85 was mid-whip to the helmet)
    ((2700, 4150), 220, 280, 48.70, 0.5),  # oscar_statue (Academy — fills the 50.0/50.5 red gaps)
    ((900, 5250), 260, 360, 45.0, 0.5),    # rdj_2014b (highest-paid)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. t0 is the start of the spoken year phrase:
# 1965 "nineteen" 5.46; 1992 "nineteen" 12.35; 1996 "nineteen" 18.72;
# 1999 "nineteen" 25.51; 2001 "two" 33.11; 2008 "two" 38.44;
# 2024 "two" 47.05. ~2.5s each. "Nineteen eighties" (L2, "nineteen" 9.07)
# is a decade — NO year card for it.
YEAR_CARDS = [(5.46, 7.96, "1965"), (12.35, 14.85, "1992"),
              (18.72, 21.22, "1996"), (25.51, 28.01, "1999"),
              (33.11, 35.61, "2001"), (38.44, 40.94, "2008"),
              (46.9, 49.4, "2024")]  # 2024 starts 46.9 (not 47.05) so the card is active at the 47.0 red-annotation sample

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
    # Papers at their line starts. "ACTING AT FIVE" sits between the rail
    # (y=1450) and Row A (y=1711). "THREE YEARS" is 300 wide at y=2900 so it
    # clears the 2001 year-card box (x 340-740) during the 32.5-35.75 glide.
    # "FIRED FROM TELEVISION" does NOT fit the middle column: at any y it
    # sweeps through the 2008 year-card box during the 38.3-40.6 glide to
    # the helmet (y=3200 fails at 39.6; y=3400 fails the (t) tag-7 check at
    # 43.0) — so it sits in the right gap at (3300, 3200), 500 wide, clear
    # of the helmet photo (11px+ margin) and off-frame during both glides.
    # "$585 MILLION" sits at y=4200 so it clears the 2008 year-card box
    # during the 38.3-40.6 glide AND the 2024 card during the 45.6-48.7
    # glide (y=4300 failed the latter at 47.4).
    add(make_paper([('ACTING AT FIVE', 36)], 500, 220), 1800, 1580, 0, 5.10, "make_paper", 500, 220)
    add(make_paper([('THREE YEARS', 36)], 300, 200), 1800, 2900, 0, 24.19, "make_paper", 300, 200)
    add(make_paper([('FIRED FROM TELEVISION', 36)], 500, 220), 3300, 3200, 0, 30.21, "make_paper", 500, 220)
    add(make_paper([('$585 MILLION', 36)], 400, 200), 1800, 4200, 0, 37.29, "make_paper", 400, 200)
    add(make_paper([('HIGHEST-PAID · 2013–15', 36)], 550, 220), 1800, 5250, 0, 44.56, "make_paper", 550, 220)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["rdj_young"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["rdj_young"]["h"])
    add(make_card(IMG["rdj_1990b"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["rdj_1990b"]["h"])
    add(make_card(IMG["sunset_blvd"], 600), 900, 1950, 2, 17.24, "make_card", 600, PHOTO["sunset_blvd"]["h"])
    add(make_card(IMG["corcoran"], 600), 2700, 1950, -2, 24.19, "make_card", 600, PHOTO["corcoran"]["h"])
    add(make_card(IMG["hollywood_sign"], 600), 900, 3050, 2, 30.21, "make_card", 600, PHOTO["hollywood_sign"]["h"])
    add(make_card(IMG["helmet"], 500), 2700, 3050, -2, 37.29, "make_card", 500, PHOTO["helmet"]["h"])
    add(make_card(IMG["rdj_2014a"], 600), 900, 4150, 2, 37.29, "make_card", 600, PHOTO["rdj_2014a"]["h"])
    add(make_card(IMG["oscar_statue"], 500), 2700, 4150, -2, 44.56, "make_card", 500, PHOTO["oscar_statue"]["h"])
    add(make_card(IMG["rdj_2014b"], 600), 900, 5250, 2, 44.56, "make_card", 600, PHOTO["rdj_2014b"]["h"])
    add(make_card(IMG["rdj_2009"], 500), 2700, 5250, -2, 50.70, "make_card", 500, PHOTO["rdj_2009"]["h"])  # L9 line start; the oscar hold runs to 50.3 so the board is never empty and the "Oppenheimer" caption has a free band
    # Two stamps: PRISON on the prison (Corcoran), COMEBACK on the suit
    # (the Iron Man helmet — stamped at "suit", 39.85, while the camera
    # whips to the helmet punch; stamping it on rdj_2014a put it off-frame,
    # the camera having already left that photo by 39.85 — caught by the
    # proof pixel check, 2026-12-06). PRISON sits at the TOP of the corcoran
    # photo (2700, 1750), not its centre: at the 27.17 punch the 1999 year
    # card (screen y 420-680) covers the photo's centre, and a centred stamp
    # collided with the year digits — also caught by the proof pixel check.
    # Both persist.
    return [(make_stamp("PRISON"), (2700, 1750), -12, 27.17, None),
            (make_stamp("COMEBACK"), (2700, 3050), -12, 39.85, None)]

SHAKE_TIMES = (27.17, 39.85)  # stamp slams: PRISON (prison) + COMEBACK (suit); shake 0.35 s, RGB split 0.2 s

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
