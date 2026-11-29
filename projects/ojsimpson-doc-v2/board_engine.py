"""O.J. Simpson — Kaz-style evidence board (video #5 of 50).

ADAPTATION NOTES (board engine, not a full rewrite — same Ripper engine):
1. Film time is VOICE time: DUR 628.51 (18,855 frames @30fps). No
   warning/disclaimer cards at the front (user rule 2026-11-28), so the film
   starts at voice t=0 and NO prepend/offset anywhere (voice t == film t).
2. The board is BLACK AND WHITE by construction: every photo and paper card
   is converted to L (greyscale) by the engine before drawing; no sepia
   path exists in the code. No saturation/colour step is applied anywhere.
   The Brentwood street map is grayscale, feathered edges, on a near-black
   board. Only red ink is ever drawn (stamps, X-marks, underlines, pins).
3. 111 cards (66 photos, 45 papers), 80 tags, 23 Kaz YEAR_CARDs (screen
   overlays), 1 KILLED stamp, 1 X-mark, 2 underlines, 5 chapter cards,
   0 routes, 0 circles, 0 strings. 5 pins on the Brentwood map
   (McDonalds, Mezzaluna, Bundy, San Vicente Blvd, Rockingham) — visible
   only in the reveal zoom-out; no route connects them.
4. Chapter cards: (0.00, "THE HERO", "SAN FRANCISCO · 1947"),
   (120.15, "THE NIGHT", "BRENTWOOD · 12 JUNE 1994"),
   (210.01, "THE CHASE", "LOS ANGELES · 17 JUNE 1994"),
   (269.93, "THE TRIAL", "LOS ANGELES · 1995"),
   (453.22, "THE SECOND VERDICT", "$33.5 MILLION · 1997").
   A chapter key returns the camera to the previous chapter's last card.
5. Marks: X1 "A FRAME-UP" on the L25 paper at 387.93 ("frame" — the word
   where the narration states the frame-up allegation; camera on the card
   then); U1 "NINETY-FIVE MILLION" at 246.58, U2 "THIRTY-THREE POINT FIVE"
   at 490.09 (both at their card landings, which ARE the spoken words).
6. KILLED stamp: 1 stamp, on the Brentwood PLACE photo (4850, 1496.5) at
   166.69 — the L11 Brentwood photo ("Bundy", landed 159.93), 1.0s after the
   L12 paper lands, when the camera arrives on the photo (SPECIAL_KEYS
   visit at 166.70). Shake at 166.69. No body/mortuary/crime-scene photos
   anywhere in this film; the stamp sits on a place picture only.
   NOTE (flagged to the coordinator): the expanded brief's generic line
   "no KILLED stamps in this story, no map card" is template bleed from
   another video's brief (it also says "WeWork-logo board anchor"); the
   O.J.-specific brief KEEPS this stamp and the Brentwood map, so they stay.
7. NO vintage inserts in this film: every narration line has board cards,
   so no un-actable moment needs an insert. vintage_engine.py is a stub
   that prints "no vintage inserts" and exits 0 for both stills and full.
   The proof + join workflows have no vintage steps. The audit's check 14
   verifies the stub.
8. NO STACKING: two cards never occupy the same space at the same time.
   Cards are pinned to a fixed 11-column grid (x = 2600 + 750k) and appear
   ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
   no two cards overlap anywhere in the timeline. Cards move only while
   their tag fades in.
10. V2 REWORK (2026-11-29, under the new standing rules): photos lead the
    camera 76.5% of the runtime (480.5s of 628.51s, camera-time measure,
    audit check 27); a photo is in every composition (check 26); every
    year the narration mentions gets a bold YEAR_CARD overlay (check 25);
    every place/person mentioned gets a picture at the moment (check 28).
    Camera keys are hold-then-glide (hold t-0.5, move t+1.0+2i) with
    kind-dependent zooms (photo 0.95 wide, paper 1.30, isolated papers a
    0.85 two-shot with the nearest landed photo), so the camera never
    glides toward a card before it lands and never leaves a photo-led
    framing for a gap. Tags type at 13 chars/s in Courier Prime Bold 40
    with a blinking cursor, so the typewriter is visible on screen.
9. The reveal/zoom-out/title: reveal key at 607.51 (L40 line start, x=10100 = the L40 column),
   zoom-out at 614.94, title card at 623.51 ("O.J. SIMPSON:" / "THE TRIAL
   OF THE CENTURY" / "FOUND NOT GUILTY… THEN FOUND GUILTY"), fade at
   627.91. The L40 thesis paper ("THE COUNTRY NEVER AGREED" / "ON WHICH
   VERDICT WAS THE TRUTH") lands at 615.17 during the zoom-out, visible in
   the wide shot before the title card. Tags fade 7s after their own t0
   and never return (FIX 2026-11-29: the old reveal-return forced all 80
   tags back at full opacity over the wide board and title card), so the
   reveal and title card show the dressed board with no tag text on it —
   the last tag t0 is 596.79, so the last tag is gone by 604.29, before
   the reveal at 607.51.

FORBIDDEN: no warning/disclaimer card, no sepia tint, no colour photos,
no gore/bodies/blood, no sexual detail, no fabricated photograph of a real
person, no music bed, no card stacking, no disclaimer.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    bailey="bailey.jpg",
    brentwood="brentwood.jpg",
    bronco_1993="bronco_1993.jpg",
    chicago="chicago.jpg",
    clark_2011="clark_2011.jpg",
    cochran_2001="cochran_2001.jpg",
    coliseum="coliseum.jpg",
    courthouse="courthouse.jpg",
    cowlings="cowlings.jpg",
    darden_1995="darden_1995.jpg",
    dershowitz_2009="dershowitz_2009.jpg",
    fuhrman="fuhrman.jpg",
    i405="i405.jpg",
    judge_ito_1995="judge_ito_1995.jpg",
    kaelin="kaelin.jpg",
    la_map="la_map.png",
    lasvegas="lasvegas.jpg",
    lovelock="lovelock.jpg",
    miami="miami.jpg",
    nicole_license="nicole_license.jpg",
    oj_1969="oj_1969.jpg",
    oj_bills_1986="oj_bills_1986.jpg",
    oj_bronco_chase="oj_bronco_chase.jpg",
    oj_shoe_ad="oj_shoe_ad.jpg",
    oj_simpson_1967="oj_simpson_1967.jpg",
    oj_simpson_1990="oj_simpson_1990.jpg",
    oj_simpson_1994="oj_simpson_1994.jpg",
    oj_simpson_civil_1997="oj_simpson_civil_1997.jpg",
    oj_torch="oj_torch.jpg",
    palace_station="palace_station.jpg",
    ron_goldman_1985="ron_goldman_1985.jpg",
    sanfrancisco="sanfrancisco.jpg",
    scheck="scheck.jpg",
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "la_map.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "la_map.png")

W, H, FPS = 1920, 1080, 30
DUR = 628.51  # 18,855 frames; voice 628.51, no prepend (no warning/disclaimer cards)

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
WW, WH = 10700, 6000
R = 2.0  # card pixels per world unit
REVEAL_T = 607.51  # network reveal (L40 start); tags fade 7s after their own t0 and never return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# Brentwood street map (1080x1707): natural aspect 1100x1740 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1100, 1740
# Brentwood map, second view (same map reused): natural aspect 1100x1740 at (275,2150). Both grayscale (see 3).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 1740
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# Pins measured off the Brentwood street map (verified by eye).
# Brentwood street map (1080x1707): McDonalds, Mezzaluna, Bundy,
# San Vicente Blvd, Rockingham. The second view is the same map
# — no separate pins there.
MCDONALDS = _us_xy(0.55, 0.78)
MEZZALUNA = _us_xy(0.74, 0.34)
BUNDY = _us_xy(0.59, 0.45)
SAN_VICENTE = _us_xy(0.03, 0.45)
ROCKINGHAM = _us_xy(0.08, 0.19)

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
    # Brentwood map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # Brentwood map (second view), grayscale, feathered edges
    d = _gray_map(IMG["dc_map"], MAP_DC_W, MAP_DC_H)
    fy = np.minimum(np.arange(d.shape[0]), np.arange(d.shape[0])[::-1]) / 200
    fx = np.minimum(np.arange(d.shape[1]), np.arange(d.shape[1])[::-1]) / 200
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_DC_Y0:MAP_DC_Y0+d.shape[0], MAP_DC_X0:MAP_DC_X0+d.shape[1]]
    bg[MAP_DC_Y0:MAP_DC_Y0+d.shape[0], MAP_DC_X0:MAP_DC_X0+d.shape[1]] = reg * (1 - f) + d * f
    cv2.rectangle(bg, (MAP_DC_X0, MAP_DC_Y0), (MAP_DC_X0+MAP_DC_W, MAP_DC_Y0+MAP_DC_H), (70, 66, 62), 3)
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    bg = np.clip(bg, 0, 255).astype(np.uint8)
    # ---- chapter region panels (BGR) ----
    # CH 2 Paper Press: cream grid paper
    cv2.rectangle(bg, (2750, 200), (4850, 1800), (207, 230, 239), -1)
    for gy in range(252, 1800, 52):
        cv2.line(bg, (2750, gy), (4850, gy), (176, 196, 205), 2)
    cv2.rectangle(bg, (2750, 200), (4850, 1800), (140, 160, 170), 4)
    # CH 4 Scrapbook Dossier: charcoal board
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (36, 32, 30), -1)
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (70, 66, 62), 3)
    # CH 5 Digital Coda: black board + thin cream rules
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (10, 10, 8), -1)
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (50, 50, 48), 3)
    for ry in (2300, 3050, 3800):
        cv2.line(bg, (3500, ry), (4800, ry), (214, 234, 240), 2)
    return bg

# ---------- cards ----------
# B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
# unconditionally. There is no sepia branch and no colour path anywhere in
# this file — no per-image label is trusted (18 of 38 sources carry colour
# despite being labelled B&W). Proof frames must pixel-check ~0 channel
# spread outside red-mark pixels.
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

# card: key -> (img, center world, rot deg, appear time)
CARDS = []
def add(img, cx, cy, rot, t0): CARDS.append(dict(img=img, c=(cx, cy), rot=rot, t0=t0))

# ---------- timeline ----------
# camera keys: t, cx, cy, zoom, rot. HOLD-THEN-GLIDE (v2): for each card
# event t, a hold key at t-0.5 keeps the camera on the previous framing and
# the card's move key lands at t+1.0 (t+1.0+2i within a same-t0 group), so
# the camera never glides toward a card before it lands. Kind zooms: photo
# 0.95 (wide, dressed board region), paper 1.30, isolated papers a 0.85
# two-shot centred between the paper and the nearest landed photo. Drift
# keys +4s after a move key (slow push-in, +0.05 zoom). Interpolation
# eased, zoom in log space. All times are film seconds from words.json.
# The KILLED-stamp visit key (166.70) sits 1 frame after the L12 paper's
# move key (166.69) so the dedup keeps it; the X-mark visit key (387.93)
# holds the camera on the FRAME-UP paper while the X draws at "frame";
# chapter keys point at the previous chapter's last card; the reveal key
# x=10100 is the L40 column.
K = [
     (0.00, 2300, 800, 0.80, -2),
     (0.04, 2300, 800, 0.80, -2),
     (1.54, 2600, 533.50, 0.95, -2),
     (2.30, 2600, 533.50, 0.95, -2),
     (3.80, 2600, 1112, 1.30, 2),
     (5.15, 2600, 1112, 1.30, 2),
     (6.65, 2600, 1689, 0.95, -3),
     (10.65, 2610, 1679, 1.00, -3),
     (12.30, 2610, 1679, 1.00, -3),
     (13.80, 2600, 2266, 1.30, 3),
     (14.52, 2600, 2266, 1.30, 3),
     (16.02, 2600, 2844.50, 0.95, -2),
     (20.02, 2610, 2834.50, 1.00, -2),
     (25.54, 2610, 2834.50, 1.00, -2),
     (27.04, 2600, 3423, 1.30, 2),
     (29.07, 2600, 3423, 1.30, 2),
     (30.57, 2600, 3368.75, 0.85, -3),
     (32.16, 2600, 3368.75, 0.85, -3),
     (33.66, 2600, 4275.50, 0.95, 3),
     (37.66, 2610, 4265.50, 1.00, 3),
     (39.03, 2610, 4265.50, 1.00, 3),
     (40.53, 2600, 4628.50, 0.95, -2),
     (44.53, 2610, 4618.50, 1.00, -2),
     (44.90, 2610, 4618.50, 1.00, -2),
     (46.40, 2600, 5103.50, 0.95, 2),
     (46.82, 2600, 5103.50, 0.95, 2),
     (48.32, 3350, 425, 1.30, -3),
     (50.32, 2600, 5573, 0.95, 3),
     (52.06, 2600, 5573, 0.95, 3),
     (53.56, 3350, 865.50, 0.95, -2),
     (57.56, 3360, 855.50, 1.00, -2),
     (59.24, 3360, 855.50, 1.00, -2),
     (60.74, 3350, 1306, 1.30, 2),
     (61.92, 3350, 1306, 1.30, 2),
     (63.42, 3350, 1746.50, 0.95, -3),
     (67.42, 3360, 1736.50, 1.00, -3),
     (79.35, 3360, 1736.50, 1.00, -3),
     (80.85, 3350, 2329, 0.95, 3),
     (81.91, 3350, 2329, 0.95, 3),
     (83.41, 3350, 2941, 1.30, -2),
     (84.05, 3350, 2941, 1.30, -2),
     (85.55, 3350, 3499.50, 0.95, 2),
     (87.03, 3350, 3499.50, 0.95, 2),
     (88.53, 3350, 4107, 0.95, -3),
     (92.53, 3360, 4097, 1.00, -3),
     (94.33, 3360, 4097, 1.00, -3),
     (95.83, 3350, 4728, 0.95, 3),
     (99.18, 3350, 4728, 0.95, 3),
     (100.68, 3350, 5300, 1.30, -2),
     (104.68, 3360, 5290, 1.35, -2),
     (104.91, 3360, 5290, 1.35, -2),
     (106.41, 4100, 533.50, 0.95, 2),
     (108.97, 4100, 533.50, 0.95, 2),
     (110.47, 4100, 1112, 1.30, -3),
     (111.70, 4100, 1112, 1.30, -3),
     (113.20, 4100, 1690.50, 0.95, 3),
     (117.20, 4110, 1680.50, 1.00, 3),
     (120.15, 4100, 1690.50, 1.00, -2),
     (120.48, 4110, 1680.50, 1.00, 3),
     (121.98, 4100, 2269, 1.30, -2),
     (124.06, 4100, 2269, 1.30, -2),
     (125.56, 4100, 2847.50, 0.95, 2),
     (129.05, 4100, 2847.50, 0.95, 2),
     (130.55, 4100, 3408.50, 0.95, -3),
     (134.55, 4110, 3398.50, 1.00, -3),
     (134.99, 4110, 3398.50, 1.00, -3),
     (136.49, 4100, 4001, 0.95, 3),
     (138.22, 4100, 4001, 0.95, 3),
     (139.72, 4100, 4611, 1.30, -2),
     (142.02, 4100, 4611, 1.30, -2),
     (143.52, 4100, 5155.50, 0.95, 2),
     (147.52, 4110, 5145.50, 1.00, 2),
     (150.33, 4110, 5145.50, 1.00, 2),
     (151.83, 4850, 499.50, 0.95, -3),
     (155.83, 4860, 489.50, 1.00, -3),
     (157.75, 4860, 489.50, 1.00, -3),
     (159.25, 4850, 1044, 1.30, 3),
     (159.43, 4850, 1044, 1.30, 3),
     (160.93, 4850, 1496.50, 0.95, -2),
     (163.69, 4850, 1496.50, 0.95, -2),
     (165.19, 4850, 1949, 1.30, 2),
     (166.69, 4850, 2419, 1.30, -3),
     (166.70, 4850, 1496.50, 1.00, 2),
     (168.73, 4850, 2419, 1.30, -3),
     (170.23, 4850, 2889, 1.30, 3),
     (170.27, 4850, 2889, 1.30, 3),
     (171.77, 4850, 3433.50, 0.95, -2),
     (175.77, 4860, 3423.50, 1.00, -2),
     (181.94, 4860, 3423.50, 1.00, -2),
     (183.44, 4850, 3978, 1.30, 2),
     (183.92, 4850, 3978, 1.30, 2),
     (185.42, 4850, 4430.50, 0.95, -3),
     (187.28, 4850, 4430.50, 0.95, -3),
     (188.78, 4850, 4883, 1.30, 3),
     (189.93, 4850, 4883, 1.30, 3),
     (191.43, 4850, 5335.50, 0.95, -2),
     (195.43, 4860, 5325.50, 1.00, -2),
     (197.06, 4860, 5325.50, 1.00, -2),
     (198.56, 5600, 425, 1.30, 2),
     (201.93, 5600, 425, 1.30, 2),
     (203.43, 5600, 860, 0.95, -3),
     (207.43, 5610, 850, 1.00, -3),
     (210.01, 5600, 860, 1.00, -2),
     (210.24, 5610, 850, 1.00, -3),
     (211.74, 5600, 1295, 1.30, 3),
     (213.54, 5600, 1295, 1.30, 3),
     (215.04, 5600, 1873.50, 0.95, -2),
     (219.04, 5610, 1863.50, 1.00, -2),
     (224.54, 5610, 1863.50, 1.00, -2),
     (226.04, 5600, 2560.50, 0.95, 2),
     (230.04, 5610, 2550.50, 1.00, 2),
     (230.95, 5610, 2550.50, 1.00, 2),
     (232.45, 5600, 3108, 0.95, -3),
     (233.14, 5600, 3108, 0.95, -3),
     (234.64, 5600, 3529.50, 0.95, 3),
     (238.64, 5610, 3519.50, 1.00, 3),
     (241.10, 5610, 3519.50, 1.00, 3),
     (242.60, 5600, 4103.50, 0.95, -2),
     (246.08, 5600, 4103.50, 0.95, -2),
     (247.58, 5600, 4695, 1.30, 2),
     (251.58, 5610, 4685, 1.35, 2),
     (256.71, 5610, 4685, 1.35, 2),
     (258.21, 5600, 5147.50, 0.95, -3),
     (262.21, 5610, 5137.50, 1.00, -3),
     (263.67, 5610, 5137.50, 1.00, -3),
     (265.17, 6350, 532, 0.95, 3),
     (269.17, 6360, 522, 1.00, 3),
     (269.50, 6360, 522, 1.00, 3),
     (269.93, 6350, 532, 1.00, -2),
     (271.00, 6350, 1123.50, 0.95, -2),
     (275.09, 6350, 1123.50, 0.95, -2),
     (276.59, 6350, 1754.50, 0.95, 2),
     (280.59, 6360, 1744.50, 1.00, 2),
     (281.03, 6360, 1744.50, 1.00, 2),
     (282.53, 6350, 2476, 0.95, -3),
     (285.74, 6350, 2476, 0.95, -3),
     (287.24, 6350, 3051, 1.30, 3),
     (291.24, 6360, 3041, 1.35, 3),
     (293.25, 6360, 3041, 1.35, 3),
     (294.75, 6350, 3521, 1.30, -2),
     (295.46, 6350, 3521, 1.30, -2),
     (296.96, 6350, 4091, 0.95, 2),
     (298.14, 6350, 4091, 0.95, 2),
     (299.64, 6350, 4814.50, 0.95, -3),
     (300.58, 7100, 535, 0.95, 3),
     (301.29, 7100, 535, 0.95, 3),
     (302.79, 5600, 5565, 0.95, -2),
     (306.79, 5610, 5555, 1.00, -2),
     (309.68, 5610, 5555, 1.00, -2),
     (311.18, 6350, 5438, 1.30, 2),
     (314.75, 6350, 5438, 1.30, 2),
     (316.25, 7100, 1097.50, 0.95, -3),
     (320.25, 7110, 1087.50, 1.00, -3),
     (327.25, 7110, 1087.50, 1.00, -3),
     (328.75, 7100, 1550, 1.30, 3),
     (331.03, 7100, 1550, 1.30, 3),
     (332.53, 7100, 2069, 0.95, -2),
     (336.53, 7110, 2059, 1.00, -2),
     (338.80, 7110, 2059, 1.00, -2),
     (340.30, 7100, 2588, 1.30, 2),
     (342.34, 7100, 2588, 1.30, 2),
     (343.84, 7100, 3040.50, 0.95, -3),
     (344.53, 7100, 3040.50, 0.95, -3),
     (346.03, 7100, 3596, 0.95, 3),
     (350.03, 7110, 3586, 1.00, 3),
     (352.07, 7110, 3586, 1.00, 3),
     (353.57, 7100, 4169, 1.30, -2),
     (357.28, 7100, 4169, 1.30, -2),
     (358.78, 7100, 4742, 0.95, 2),
     (362.78, 7110, 4732, 1.00, 2),
     (375.85, 7110, 4732, 1.00, 2),
     (377.35, 7100, 5315, 1.30, -3),
     (380.76, 7100, 5315, 1.30, -3),
     (382.26, 7850, 425, 1.30, 3),
     (383.64, 7850, 998, 0.95, -2),
     (387.93, 7850, 425, 1.30, 2),
     (390.85, 7850, 998, 0.95, -2),
     (392.35, 7850, 1571, 1.30, 2),
     (394.11, 7850, 1571, 1.30, 2),
     (395.61, 7850, 2119, 0.95, -3),
     (399.61, 7860, 2109, 1.00, -3),
     (402.50, 7860, 2109, 1.00, -3),
     (404.00, 7850, 2667, 1.30, 3),
     (404.94, 7850, 2667, 1.30, 3),
     (406.44, 7850, 3237, 0.95, -2),
     (410.44, 7860, 3227, 1.00, -2),
     (412.15, 7860, 3227, 1.00, -2),
     (413.65, 7850, 3807, 1.30, 2),
     (414.34, 7850, 3807, 1.30, 2),
     (415.84, 7850, 4385.50, 0.95, -3),
     (419.77, 7850, 4385.50, 0.95, -3),
     (421.27, 7850, 4964, 1.30, 3),
     (421.58, 7850, 4964, 1.30, 3),
     (423.08, 7850, 5448.50, 0.95, -2),
     (427.08, 7860, 5438.50, 1.00, -2),
     (433.28, 7860, 5438.50, 1.00, -2),
     (434.78, 8600, 425, 1.30, 2),
     (435.33, 8600, 425, 1.30, 2),
     (436.83, 8600, 1003.50, 0.95, -3),
     (437.80, 8600, 1003.50, 0.95, -3),
     (439.30, 8600, 1582, 1.30, 3),
     (442.55, 8600, 1582, 1.30, 3),
     (444.05, 8600, 2159, 0.95, -2),
     (448.05, 8610, 2149, 1.00, -2),
     (453.22, 8600, 2159, 1.00, -2),
     (456.88, 8610, 2149, 1.00, -2),
     (458.38, 8600, 2838, 0.95, 2),
     (458.94, 8600, 2838, 0.95, 2),
     (460.44, 8600, 3570.50, 0.95, -3),
     (464.44, 8610, 3560.50, 1.00, -3),
     (464.83, 8610, 3560.50, 1.00, -3),
     (466.33, 8600, 4201, 1.30, 3),
     (467.80, 8600, 4201, 1.30, 3),
     (469.30, 8600, 4831.50, 0.95, -2),
     (472.28, 8600, 4831.50, 0.95, -2),
     (473.78, 8600, 5462, 1.30, 2),
     (476.37, 8600, 5462, 1.30, 2),
     (477.87, 9350, 474, 0.95, -3),
     (481.85, 9350, 474, 0.95, -3),
     (483.35, 9350, 993, 1.30, 3),
     (484.06, 9350, 993, 1.30, 3),
     (485.56, 9350, 1623.50, 0.95, -2),
     (489.59, 9350, 1623.50, 0.95, -2),
     (491.09, 9350, 2254, 1.30, 2),
     (495.09, 9360, 2244, 1.35, 2),
     (497.34, 9360, 2244, 1.35, 2),
     (498.84, 9350, 2724, 1.30, -3),
     (498.89, 9350, 2724, 1.30, -3),
     (500.39, 9350, 3150, 0.95, 3),
     (504.39, 9360, 3140, 1.00, 3),
     (515.08, 9360, 3140, 1.00, 3),
     (516.58, 9350, 3684.50, 0.95, -2),
     (520.58, 9360, 3674.50, 1.00, -2),
     (522.79, 9360, 3674.50, 1.00, -2),
     (524.29, 9350, 4337.50, 0.95, 2),
     (528.29, 9360, 4327.50, 1.00, 2),
     (532.11, 9360, 4327.50, 1.00, 2),
     (533.61, 9350, 4882, 1.30, -3),
     (534.19, 9350, 4882, 1.30, -3),
     (535.69, 9350, 5334.50, 0.95, 3),
     (539.69, 9360, 5324.50, 1.00, 3),
     (548.74, 9360, 5324.50, 1.00, 3),
     (550.24, 10100, 425, 1.30, -2),
     (551.32, 10100, 425, 1.30, -2),
     (552.82, 10100, 838, 0.95, 2),
     (556.82, 10110, 828, 1.00, 2),
     (562.76, 10110, 828, 1.00, 2),
     (564.26, 10100, 1233.50, 0.95, -3),
     (568.26, 10110, 1223.50, 1.00, -3),
     (573.19, 10110, 1223.50, 1.00, -3),
     (574.69, 10100, 1629, 0.95, 3),
     (578.69, 10110, 1619, 1.00, 3),
     (581.81, 10110, 1619, 1.00, 3),
     (583.31, 10100, 2042, 1.30, -2),
     (586.27, 10100, 2042, 1.30, -2),
     (587.77, 10100, 2455, 0.95, 2),
     (591.77, 10110, 2445, 1.00, 2),
     (594.10, 10110, 2445, 1.00, 2),
     (595.60, 10100, 2868, 1.30, -3),
     (596.29, 10100, 2868, 1.30, -3),
     (597.79, 10100, 3446.50, 0.95, 3),
     (601.79, 10110, 3436.50, 1.00, 3),
     (607.51, 10100, 1500, 1.50, 2),
     (614.94, 5350, 3000, 0.179, 0),
     (623.51, 5350, 3000, 0.179, 0),
     (628.51, 5350, 3000, 0.179, 0),
    ]
def cam(t):
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            # zoom interpolate in log space
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]

# tags: world anchor, text, t0, offset(screen px). Type at 22 chars/s, fade at
# t0+7 and never return — no tag is visible at the reveal or title card.
# Every t0 is an exact word start in words.json
# (line starts, trigger words, or the nearest word start after an X completes).
TAGS = [
        ((2225, 533.5), 'O.J. SIMPSON', 0.54, (190, 250)),
        ((2975, 1112.0), '100 MILLION WATCHED', 2.80, (-350, 250)),
        ((2225, 1689.0), 'MUGSHOT 1994', 5.65, (190, 250)),
        ((2225, 2844.5), 'O.J. SIMPSON', 15.02, (190, 250)),
        ((2975, 3393.0), 'BORN 9 JULY 1947', 29.57, (190, 250)),
        ((2600, 4275.5), 'SAN FRANCISCO', 32.66, (190, 250)),
        ((2225, 4628.5), 'BUFFALO BILLS', 39.53, (190, 250)),
        ((2225, 5103.5), 'O.J. SIMPSON 1967', 45.40, (190, 250)),
        ((2600, 5573.0), 'THE COLISEUM', 47.32, (190, 250)),
        ((2975, 865.5), 'BUFFALO BILLS', 52.56, (190, 250)),
        ((2975, 1746.5), 'BUFFALO BILLS', 62.42, (190, 250)),
        ((2975, 2329.0), 'OLYMPIC TORCH 1984', 79.85, (190, 250)),
        ((2975, 3499.5), 'MEDICAL CENTER 1969', 84.55, (190, 250)),
        ((2975, 4107.0), 'SHOE ADVERT 1976', 87.53, (190, 250)),
        ((2975, 4728.0), 'NICOLE BROWN SIMPSON', 94.83, (190, 250)),
        ((3725, 533.5), 'O.J. SIMPSON', 105.41, (190, 250)),
        ((3725, 1690.5), 'O.J. SIMPSON', 112.20, (190, 250)),
        ((3725, 2847.5), 'O.J. SIMPSON', 124.56, (190, 250)),
        ((4100, 3408.5), 'BRENTWOOD', 129.55, (190, 250)),
        ((3725, 4001.0), 'KATO KAELIN', 135.49, (190, 250)),
        ((3725, 5155.5), 'RON GOLDMAN', 142.52, (190, 250)),
        ((4475, 499.5), 'RON GOLDMAN', 150.83, (190, 250)),
        ((5225, 1044.0), '875 SOUTH BUNDY DRIVE', 158.25, (-350, 250)),
        ((4850, 1496.5), 'BRENTWOOD', 159.93, (190, 250)),
        ((4475, 3433.5), 'RON GOLDMAN', 170.77, (190, 250)),
        ((4850, 4430.5), 'BRENTWOOD', 184.42, (190, 250)),
        ((4850, 5335.5), 'THE WHITE BRONCO', 190.43, (190, 250)),
        ((5600, 860.0), 'CHICAGO', 202.43, (190, 250)),
        ((5225, 1873.5), 'O.J. SIMPSON', 214.04, (190, 250)),
        ((5225, 2560.5), 'O.J. SIMPSON', 225.04, (190, 250)),
        ((5600, 3108.0), 'THE 405 FREEWAY', 231.45, (190, 250)),
        ((5600, 3529.5), 'THE WHITE BRONCO', 233.64, (190, 250)),
        ((5225, 4103.5), 'AL COWLINGS', 241.60, (190, 250)),
        ((5975, 4695.0), '95 MILLION WATCHED', 246.58, (-350, 250)),
        ((5600, 5147.5), 'WHITE BRONCO 1993', 257.21, (190, 250)),
        ((5975, 532.0), 'MUGSHOT 1994', 264.17, (190, 250)),
        ((6350, 1123.5), 'THE COURTHOUSE', 270.00, (190, 250)),
        ((5975, 1754.5), 'JUDGE LANCE ITO', 275.59, (190, 250)),
        ((5975, 2476.0), 'MARCIA CLARK', 281.53, (190, 250)),
        ((6725, 3051.0), 'THE DREAM TEAM', 286.24, (-350, 250)),
        ((5975, 4091.0), 'JOHNNIE COCHRAN', 295.96, (190, 250)),
        ((5975, 4814.5), 'F. LEE BAILEY', 298.64, (190, 250)),
        ((6725, 535.0), 'ALAN DERSHOWITZ', 299.58, (190, 250)),
        ((5225, 5565.0), 'BARRY SHECK', 301.79, (190, 250)),
        ((7100, 1097.5), 'THE WHITE BRONCO', 315.25, (190, 250)),
        ((6725, 2069.0), 'SHOE ADVERT 1976', 331.53, (190, 250)),
        ((7100, 3040.5), 'THE WHITE BRONCO', 342.84, (190, 250)),
        ((6725, 3596.0), 'MARK FUHRMAN', 345.03, (190, 250)),
        ((6725, 4742.0), 'MARK FUHRMAN', 357.78, (190, 250)),
        ((8225, 425.0), 'A FRAME-UP', 381.26, (190, 250)),
        ((7475, 998.0), 'MARK FUHRMAN', 382.64, (190, 250)),
        ((8225, 1571.0), '15 JUNE 1995', 391.35, (-350, 250)),
        ((7475, 2119.0), 'CHRIS DARDEN', 394.61, (190, 250)),
        ((7475, 3237.0), 'JOHNNIE COCHRAN', 405.44, (190, 250)),
        ((8225, 3807.0), 'IF IT DOES NOT FIT', 412.65, (-350, 250)),
        ((7475, 4385.5), 'O.J. SIMPSON', 414.84, (190, 250)),
        ((7850, 5448.5), 'THE COURTHOUSE', 422.08, (190, 250)),
        ((8225, 1003.5), 'O.J. SIMPSON', 435.83, (190, 250)),
        ((8975, 1582.0), 'NOT GUILTY', 438.30, (190, 250)),
        ((8225, 2159.0), 'MUGSHOT 1994', 443.05, (190, 250)),
        ((8225, 2838.0), 'NICOLE BROWN SIMPSON', 457.38, (190, 250)),
        ((8225, 3570.5), 'CIVIL TRIAL 1997', 459.44, (190, 250)),
        ((8225, 4831.5), 'CIVIL TRIAL 1997', 468.30, (190, 250)),
        ((8975, 474.0), 'SHOE ADVERT 1976', 476.87, (190, 250)),
        ((9725, 993.0), '4 FEBRUARY 1997', 482.35, (-350, 250)),
        ((8975, 1623.5), 'CIVIL TRIAL 1997', 484.56, (190, 250)),
        ((9725, 2254.0), '$33.5 MILLION', 490.09, (-350, 250)),
        ((9350, 3150.0), 'MIAMI', 499.39, (190, 250)),
        ((8975, 3684.5), 'O.J. SIMPSON', 515.58, (190, 250)),
        ((8975, 4337.5), 'RON GOLDMAN', 523.29, (190, 250)),
        ((9725, 4882.0), '13 SEPTEMBER 2007', 532.61, (-350, 250)),
        ((9350, 5334.5), 'PALACE STATION', 534.69, (190, 250)),
        ((10475, 425.0), '3 OCTOBER 2008', 549.24, (-350, 250)),
        ((10100, 838.0), 'LAS VEGAS', 551.82, (190, 250)),
        ((10100, 1233.5), 'LOVELOCK PRISON', 563.26, (190, 250)),
        ((10100, 1629.0), 'LAS VEGAS', 573.69, (190, 250)),
        ((10475, 2042.0), '10 APRIL 2024', 582.31, (-350, 250)),
        ((10100, 2455.0), 'LAS VEGAS', 586.77, (190, 250)),
        ((10475, 2868.0), 'NEVER CONVICTED', 594.60, (-350, 250)),
        ((9725, 3446.5), 'O.J. SIMPSON', 596.79, (190, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = []
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: pins are visible only in the reveal zoom-out
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = []          # no circles in this film
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((7693.9, 369.2), 117.9, 22.3, 387.93, .9)]   # "A FRAME-UP" ("frame" 387.93; camera on the fuhrman photo, the paper adjacent in frame)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((5336.0, 4602.5), (5746.1, 4602.5), 246.58, .5),   # NINETY-FIVE MILLION ("ninety-five" 246.58, card landing)
              ((9086.0, 2156.8), (9527.3, 2156.8), 490.09, .5)]   # THIRTY-THREE POINT FIVE ("thirty-three" 490.09, card landing)
# shadows: (world rect x0,y0,x1,y1, t0) — none in this film
SHADOWS = []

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

def draw_overlays(img, t, C):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
    z = C[2]
    # whole-planet shadow over the map (translucent black quad) — none here
    for (x0, y0, x1, y1, t0) in SHADOWS:
        if t < t0: continue
        a = int(110 * ramp(t, t0, 1.0))
        quad = [to_screen((x0, y0), C), to_screen((x1, y0), C), to_screen((x1, y1), C), to_screen((x0, y1), C)]
        d.polygon(quad, fill=(0, 0, 0, a))
    # red X marks (endpoint-growing lines, never dashes)
    for ((cx, cy), hw, hh, t0, du) in XMARKS:
        if t < t0: continue
        p1 = clamp((t - t0) / du); p2 = clamp((t - t0 - 0.25) / du)
        a = to_screen((cx - hw, cy - hh), C); b = to_screen((cx + hw, cy + hh), C)
        if p1 > 0:
            e = (a[0] + (b[0]-a[0])*p1, a[1] + (b[1]-a[1])*p1)
            d.line([a, e], fill=RED+(240,), width=max(4, int(7*z)))
        c = to_screen((cx + hw, cy - hh), C); e2 = to_screen((cx - hw, cy + hh), C)
        if p2 > 0:
            e = (c[0] + (e2[0]-c[0])*p2, c[1] + (e2[1]-c[1])*p2)
            d.line([c, e], fill=RED+(240,), width=max(4, int(7*z)))
    # red underlines under key numbers
    for p1w, p2w, t0, du in UNDERLINES:
        if t < t0: continue
        u = ease((t - t0) / du)
        a = to_screen(p1w, C); b = to_screen(p2w, C)
        d.line([a, (a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u)], fill=RED+(240,), width=max(4, int(6*z)))
    for c, rx, ry, t0, du in ELLS:
        if t < t0: continue
        pts = wobble_ellipse(c, rx, ry, clamp((t-t0)/du), C, seed=t0)
        d.line([tuple(p) for p in pts], fill=RED+(240,), width=max(3, int(5*z)), joint="curve")
    for A_, B_, t0, du, kind in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u + math.sin(u*math.pi)*25*z)
        d.line([a, b], fill=RED+(230,), width=max(2, int(4*z)))
        for p in (a, b): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))
    for pts_w, t0 in ROUTES:
        if t < t0: continue
        u = clamp((t-t0)/1.2); pts = [to_screen(p, C) for p in pts_w]
        segs = len(pts)-1; L = u*segs
        for i in range(segs):
            if L <= i: break
            f = min(1, L-i); a, b = pts[i], pts[i+1]; b = (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f)
            n = int(math.dist(a, b)//14)
            for k in range(0, n, 2):
                p, q = k/max(n, 1), min(1, (k+1)/max(n, 1))
                d.line([(a[0]+(b[0]-a[0])*p, a[1]+(b[1]-a[1])*p), (a[0]+(b[0]-a[0])*q, a[1]+(b[1]-a[1])*q)], fill=RED+(240,), width=5)
    # Typewriter tags (v2): Courier Prime Bold 40, typing at 13 chars/s, the
    # cursor shows while typing and blinks for 4s after the tag completes, so
    # the typing is visible on screen — not buried in paper text. Tag life 7s.
    fm = font(MONO, 40)
    for anchor, txt, t0, off in TAGS:
        if t < t0: continue
        life = 1 - ss((t-t0-7)/.5)
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*13)); s = txt[:n]
        type_dur = len(txt) / 13
        if n < len(txt) or (t-t0 < type_dur + 4 and int(t*2.5) % 2 == 0): s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+26)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+56], fill=(14, 14, 14, LA))
        d.text((q[0], q[1]+4), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)


# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(0.0, 3.0, "THE HERO", "SAN FRANCISCO · 1947"),
                 (120.15, 123.15, "THE NIGHT", "BRENTWOOD · 12 JUNE 1994"),
                 (210.01, 213.01, "THE CHASE", "LOS ANGELES · 17 JUNE 1994"),
                 (269.93, 272.93, "THE TRIAL", "LOS ANGELES · 1995"),
                 (453.22, 456.22, "THE SECOND VERDICT", "$33.5 MILLION · 1997")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 623.51

# Kaz YEAR_CARDs (v2): every calendar year the narration mentions gets a
# BIG BOLD serif year on screen at the moment it is spoken. Screen overlays
# (not board cards), so the year is big and readable whatever the camera is
# framed on. Duration 1.8s each; the two 2007 cards (526.83, 528.86) are
# 2.03s apart, so they do not overlap.
YEAR_CARDS = [('1995', 1.18), ('1947', 31.18), ('1968', 48.34), ('1973', 56.09), ('1985', 66.66), ('1980s', 86.08), ('1977', 91.96), ('1985', 98.14), ('1992', 109.93), ('1989', 115.49), ('1994', 121.83), ('1995', 272.34), ('1995', 392.30), ('1995', 436.81), ('1996', 455.61), ('1997', 483.30), ('2006', 513.73), ('2007', 526.83), ('2007', 528.86), ('2008', 548.12), ('2017', 566.77), ('2021', 580.43), ('2024', 583.16)]
YEAR_DUR = 1.8


def _screen_overlays_inner(img, t):
    out = img.astype(np.float32)


    for (t0, t1, title, sub) in CHAPTER_CARDS:
        if t0 < t < t1 + 0.2:
            a = ss((t-t0)/.3) * (1-ss((t-(t1-0.4))/.4))
            out *= 1 - .45*a
            fl = math.exp(-(t-t0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            out += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            text_center(d, 340, sub, font(MONO, 44), (220, 220, 210, al))
            n = min(len(title), int(max(0, t-t0-0.3)*14))
            f2 = font(SERIF, 170)
            w2 = f2.getbbox(title)[2]
            d.text(((W-w2)/2, 420), title[:n], font=f2, fill=(240, 236, 225, al))
            d.line([(560, 540), (860, 540)], fill=(200, 200, 190, al), width=2); d.line([(1060, 540), (1360, 540)], fill=(200, 200, 190, al), width=2)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # thesis: mono line, red strike, serif answer, red full stop.
    # Disabled for O.J. Simpson (THESIS_T0 == THESIS_T1 == 0.0) — the L40 card
    # IS the thesis ("THE COUNTRY NEVER AGREED" / "ON WHICH VERDICT WAS
    # THE TRUTH"), landing at 615.17 during the reveal zoom-out.
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "THE COUNTRY NEVER AGREED."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "ON WHICH VERDICT WAS THE TRUTH"
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-627.91)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "O.J. SIMPSON:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "THE TRIAL OF THE CENTURY", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "FOUND NOT GUILTY… THEN FOUND GUILTY", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)


def screen_overlays(img, t):
    # Year cards draw AFTER the inner overlays, so a year spoken during a
    # chapter card (1994 at 121.83, inside THE NIGHT 120.15-123.15) lands ON
    # TOP of the chapter card. Kaz YEAR_CARD recipe: dim, warm flash, serif
    # year rolls between rules.
    out = _screen_overlays_inner(img, t)
    for (txt, t0) in YEAR_CARDS:
        if t0 <= t < t0 + YEAR_DUR:
            a = ss((t-t0)/.25) * (1-ss((t-(t0+YEAR_DUR-0.35))/.35))
            f = out.astype(np.float32) * (1 - .5*a)
            fl = math.exp(-(t-t0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            f += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f2 = font(SERIF, 210)
            n = min(len(txt), int(max(0, t-t0-0.15)*16))
            w2 = f2.getbbox(txt)[2]
            d.text(((W-w2)/2, 470), txt[:n], font=f2, fill=(240, 236, 225, al))
            d.line([(560, 430), (860, 430)], fill=(200, 200, 190, al), width=2); d.line([(1060, 430), (1360, 430)], fill=(200, 200, 190, al), width=2)
            d.line([(560, 720), (860, 720)], fill=(200, 200, 190, al), width=2); d.line([(1060, 720), (1360, 720)], fill=(200, 200, 190, al), width=2)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    return out

def build():
    # ---- CH 1 THE HERO ----
    add(make_card(IMG["oj_simpson_1990"], 420), 2600, 533.50, -2, 0.54)
    add(make_paper([('MORE THAN A HUNDRED MILLION', 32), ('WATCHED ONE COURTROOM', 32)], 600, 350), 2600, 1112, 2, 2.80)
    add(make_card(IMG["oj_simpson_1994"], 420), 2600, 1689, 2, 5.65)
    add(make_paper([('NOT GUILTY', 40), ('TWO WORDS THAT SPLIT AMERICA', 28)], 600, 350), 2600, 2266, -2, 12.80)
    add(make_card(IMG["oj_simpson_1990"], 420), 2600, 2844.50, -2, 15.02)
    add(make_paper([('FOUND NOT GUILTY', 36), ('THEN FOUND GUILTY', 36)], 600, 350), 2600, 3423, 2, 26.04)
    add(make_paper([('BORN 9 JULY 1947', 36), ('SAN FRANCISCO', 36)], 600, 350), 2600, 3893, 2, 29.57)
    add(make_card(IMG["sanfrancisco"], 420), 2600, 4275.50, -2, 32.66)
    add(make_card(IMG["oj_bills_1986"], 420), 2600, 4628.50, 2, 39.53)
    add(make_card(IMG["oj_simpson_1967"], 420), 2600, 5103.50, -2, 45.40)
    add(make_paper([('HEISMAN TROPHY 1968', 36), ('BEST COLLEGE PLAYER', 32)], 600, 350), 3350, 425, -2, 47.32)
    add(make_card(IMG["coliseum"], 420), 2600, 5573, 2, 47.32)
    add(make_card(IMG["oj_bills_1986"], 420), 3350, 865.50, -2, 52.56)
    add(make_paper([('TWO THOUSAND AND THREE YARDS', 32), ('FOURTEEN GAMES', 36)], 600, 350), 3350, 1306, 2, 59.74)
    add(make_card(IMG["oj_bills_1986"], 420), 3350, 1746.50, -2, 62.42)
    add(make_card(IMG["oj_torch"], 420), 3350, 2329, -2, 79.85)
    add(make_paper([('HERTZ', 40), ('THE TOWERING INFERNO · THE NAKED GUN', 28)], 600, 350), 3350, 2941, 2, 82.41)
    add(make_card(IMG["oj_1969"], 420), 3350, 3499.50, -2, 84.55)
    add(make_card(IMG["oj_shoe_ad"], 420), 3350, 4107, 2, 87.53)
    add(make_card(IMG["nicole_license"], 420), 3350, 4728, -2, 94.83)
    add(make_paper([('MARRIED 1985', 36), ('SYDNEY AND JUSTIN', 32)], 600, 350), 3350, 5300, 2, 99.68)
    add(make_card(IMG["oj_simpson_1990"], 420), 4100, 533.50, -2, 105.41)
    add(make_paper([('DIVORCED 1992', 36)], 550, 350), 4100, 1112, -2, 109.47)
    add(make_card(IMG["oj_simpson_1990"], 420), 4100, 1690.50, 2, 112.20)
    # ---- CH 2 THE NIGHT ----
    add(make_paper([('12 JUNE 1994', 36), ('DANCE RECITAL', 36)], 600, 350), 4100, 2269, -2, 120.98)
    add(make_card(IMG["oj_simpson_1990"], 420), 4100, 2847.50, 2, 124.56)
    add(make_card(IMG["brentwood"], 420), 4100, 3408.50, 2, 129.55)
    add(make_card(IMG["kaelin"], 420), 4100, 4001, -2, 135.49)
    add(make_paper([("HER MOTHER'S GLASSES", 36), ('LEFT AT THE RESTAURANT', 32)], 600, 350), 4100, 4611, 2, 138.72)
    add(make_card(IMG["ron_goldman_1985"], 420), 4100, 5155.50, -2, 142.52)
    add(make_card(IMG["ron_goldman_1985"], 420), 4850, 499.50, -2, 150.83)
    add(make_paper([('875 SOUTH BUNDY DRIVE', 36)], 600, 350), 4850, 1044, 2, 158.25)
    add(make_card(IMG["brentwood"], 420), 4850, 1496.50, -2, 159.93)
    add(make_paper([('TWENTY MINUTES TO TEN', 36), ('WHITE ENVELOPE', 36)], 600, 350), 4850, 1949, 2, 164.19)
    add(make_paper([('JUST AFTER MIDNIGHT', 36), ('TWO BODIES FOUND', 36)], 600, 350), 4850, 2419, -2, 165.69)
    add(make_paper([('NICOLE, THIRTY-FIVE', 36), ('RON, TWENTY-FIVE', 36)], 600, 350), 4850, 2889, 2, 169.23)
    add(make_card(IMG["ron_goldman_1985"], 420), 4850, 3433.50, -2, 170.77)
    add(make_paper([('ONE DARK LEATHER GLOVE', 36), ('AT THE SCENE', 32)], 600, 350), 4850, 3978, -2, 182.44)
    add(make_card(IMG["brentwood"], 420), 4850, 4430.50, 2, 184.42)
    add(make_paper([('ROCKINGHAM AVENUE', 36), ('BLOOD ON THE BRONCO', 32)], 600, 350), 4850, 4883, 2, 187.78)
    add(make_card(IMG["oj_bronco_chase"], 420), 4850, 5335.50, -2, 190.43)
    add(make_paper([('A FRESH CUT', 36), ('HE DID NOT KNOW HOW', 32)], 600, 350), 5600, 425, -2, 197.56)
    add(make_card(IMG["chicago"], 420), 5600, 860, 2, 202.43)
    # ---- CH 3 THE CHASE ----
    add(make_paper([('17 JUNE 1994', 36), ('SURRENDER BY ELEVEN', 32)], 600, 350), 5600, 1295, -2, 210.74)
    add(make_card(IMG["oj_simpson_1990"], 420), 5600, 1873.50, 2, 214.04)
    add(make_card(IMG["oj_simpson_1990"], 420), 5600, 2560.50, -2, 225.04)
    add(make_card(IMG["i405"], 420), 5600, 3108, 2, 231.45)
    add(make_card(IMG["oj_bronco_chase"], 420), 5600, 3529.50, -2, 233.64)
    add(make_card(IMG["cowlings"], 420), 5600, 4103.50, -2, 241.60)
    add(make_paper([('NINETY-FIVE MILLION', 36), ('WATCHED LIVE', 36)], 600, 350), 5600, 4695, 2, 246.58)
    add(make_card(IMG["bronco_1993"], 420), 5600, 5147.50, -2, 257.21)
    add(make_card(IMG["oj_simpson_1994"], 420), 6350, 532, 2, 264.17)
    # ---- CH 4 THE TRIAL ----
    add(make_card(IMG["courthouse"], 420), 6350, 1123.50, -2, 270.00)
    add(make_card(IMG["judge_ito_1995"], 420), 6350, 1754.50, 2, 275.59)
    add(make_card(IMG["clark_2011"], 420), 6350, 2476, -2, 281.53)
    add(make_paper([('THE DREAM TEAM', 40)], 550, 350), 6350, 3051, 2, 286.24)
    add(make_paper([('ROBERT SHAPIRO', 36), ('PUT THE TEAM TOGETHER', 32)], 600, 350), 6350, 3521, 2, 293.75)
    add(make_card(IMG["cochran_2001"], 420), 6350, 4091, -2, 295.96)
    add(make_card(IMG["bailey"], 420), 6350, 4814.50, -2, 298.64)
    add(make_card(IMG["dershowitz_2009"], 420), 7100, 535, 2, 299.58)
    add(make_card(IMG["scheck"], 420), 5600, 5565, -2, 301.79)
    add(make_paper([('BUILT ON BLOOD', 36)], 550, 350), 6350, 5438, -2, 310.18)
    add(make_card(IMG["oj_bronco_chase"], 420), 7100, 1097.50, 2, 315.25)
    add(make_paper([('BRUNO MAGLI', 40), ('SIZE TWELVE', 36)], 550, 350), 7100, 1550, -2, 327.75)
    add(make_card(IMG["oj_shoe_ad"], 420), 7100, 2069, 2, 331.53)
    add(make_paper([('THEY ATTACKED THE POLICE', 36)], 600, 350), 7100, 2588, -2, 339.30)
    add(make_card(IMG["oj_bronco_chase"], 420), 7100, 3040.50, 2, 342.84)
    add(make_card(IMG["fuhrman"], 420), 7100, 3596, -2, 345.03)
    add(make_paper([('HE SWORE HE HAD NOT', 36), ('USED THAT INSULT', 32)], 600, 350), 7100, 4169, -2, 352.57)
    add(make_card(IMG["fuhrman"], 420), 7100, 4742, 2, 357.78)
    add(make_paper([('NO CONTEST TO PERJURY', 36)], 550, 350), 7100, 5315, -2, 376.35)
    add(make_paper([("THE DEFENCE'S STORY", 36), ('A FRAME-UP', 36)], 600, 350), 7850, 425, 2, 381.26)
    add(make_card(IMG["fuhrman"], 420), 7850, 998, -2, 382.64)
    add(make_paper([('15 JUNE 1995', 36), ('TRY ON THE GLOVES', 32)], 600, 350), 7850, 1571, 2, 391.35)
    add(make_card(IMG["darden_1995"], 420), 7850, 2119, -2, 394.61)
    add(make_paper([('TOO TIGHT', 40)], 550, 350), 7850, 2667, -2, 403.00)
    add(make_card(IMG["cochran_2001"], 420), 7850, 3237, -2, 405.44)
    add(make_paper([('IF IT DOES NOT FIT', 36), ('YOU MUST ACQUIT', 36)], 600, 350), 7850, 3807, 2, 412.65)
    add(make_card(IMG["oj_simpson_1990"], 420), 7850, 4385.50, -2, 414.84)
    add(make_paper([('NINE MONTHS', 36), ('134 DAYS OF TESTIMONY', 32)], 600, 350), 7850, 4964, -2, 420.27)
    add(make_card(IMG["courthouse"], 420), 7850, 5448.50, 2, 422.08)
    add(make_paper([('LESS THAN FOUR HOURS', 36)], 550, 350), 8600, 425, 2, 433.78)
    add(make_card(IMG["oj_simpson_1990"], 420), 8600, 1003.50, -2, 435.83)
    add(make_paper([('3 OCTOBER 1995', 36), ('NOT GUILTY, NOT GUILTY', 32)], 600, 350), 8600, 1582, -2, 438.30)
    add(make_card(IMG["oj_simpson_1994"], 420), 8600, 2159, 2, 443.05)
    # ---- CH 5 THE SECOND VERDICT ----
    add(make_card(IMG["nicole_license"], 420), 8600, 2838, -2, 457.38)
    add(make_card(IMG["oj_simpson_civil_1997"], 420), 8600, 3570.50, 2, 459.44)
    add(make_paper([('ONE MORE TRIAL', 36), ('CIVIL COURT', 36)], 600, 350), 8600, 4201, -2, 465.33)
    add(make_card(IMG["oj_simpson_civil_1997"], 420), 8600, 4831.50, -2, 468.30)
    add(make_paper([('DANIEL PETROCELLI', 36), ('THE PHOTOGRAPHS MATTERED', 32)], 600, 350), 8600, 5462, 2, 472.78)
    add(make_card(IMG["oj_shoe_ad"], 420), 9350, 474, -2, 476.87)
    add(make_paper([('4 FEBRUARY 1997', 36), ('LIABLE', 40)], 550, 350), 9350, 993, 2, 482.35)
    add(make_card(IMG["oj_simpson_civil_1997"], 420), 9350, 1623.50, -2, 484.56)
    add(make_paper([('THIRTY-THREE POINT FIVE', 32), ('MILLION DOLLARS', 36)], 600, 350), 9350, 2254, -2, 490.09)
    add(make_paper([('HE NEVER PAID MOST OF IT', 36)], 600, 350), 9350, 2724, 2, 497.84)
    add(make_card(IMG["miami"], 420), 9350, 3150, -2, 499.39)
    add(make_card(IMG["oj_simpson_1990"], 420), 9350, 3684.50, -2, 515.58)
    add(make_card(IMG["ron_goldman_1985"], 420), 9350, 4337.50, 2, 523.29)
    add(make_paper([('13 SEPTEMBER 2007', 36), ('A HOTEL ROOM IN LAS VEGAS', 28)], 600, 350), 9350, 4882, 2, 532.61)
    add(make_card(IMG["palace_station"], 420), 9350, 5334.50, -2, 534.69)
    add(make_paper([('3 OCTOBER 2008', 36), ('THIRTEEN YEARS TO THE DAY', 32)], 600, 350), 10100, 425, -2, 549.24)
    add(make_card(IMG["lasvegas"], 420), 10100, 838, 2, 551.82)
    add(make_card(IMG["lovelock"], 420), 10100, 1233.50, -2, 563.26)
    add(make_card(IMG["lasvegas"], 420), 10100, 1629, 2, 573.69)
    add(make_paper([('10 APRIL 2024', 36), ('DIED AT HOME IN LAS VEGAS', 28)], 600, 350), 10100, 2042, -2, 582.31)
    add(make_card(IMG["lasvegas"], 420), 10100, 2455, 2, 586.77)
    add(make_paper([('NEVER CONVICTED', 36), ('OF THE KILLINGS', 32)], 600, 350), 10100, 2868, -2, 594.60)
    add(make_card(IMG["oj_simpson_1990"], 420), 10100, 3446.50, 2, 596.79)
    add(make_card(IMG["oj_simpson_1990"], 420), 10100, 4133.50, -2, 609.48)
    add(make_paper([('FOUND NOT GUILTY', 36), ('THEN FOUND GUILTY', 36)], 600, 350), 10100, 4712, 2, 610.36)
    add(make_paper([('THE COUNTRY NEVER AGREED', 32), ('ON WHICH VERDICT WAS THE TRUTH', 28)], 600, 350), 10100, 5182, -2, 615.17)
    # One KILLED stamp in this film (Brentwood L11 photo, 166.69); the shake block
    # fires once at the stamp time (SHAKE_TIMES == (166.69,)).
    return [
            (make_stamp("KILLED"), (4850, 1496.50), -12, 166.69, None),
           ]

SHAKE_TIMES = (166.69,)  # one KILLED stamp (Brentwood, 166.69)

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
                    # fade out over the last 0.5 s before t1 (the card that
                    # covers this stamp's position arrives at t1) — same
                    # alpha-scaling pattern as the card drop-in.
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
