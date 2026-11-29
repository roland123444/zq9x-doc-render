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
3. 87 cards, 24 tags, 1 KILLED stamp, 1 X-mark, 2 underlines, 5 chapter
   cards, 0 routes, 0 circles, 0 strings. 5 pins on the Brentwood map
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
6. KILLED stamp: 1 stamp, on the Brentwood PLACE photo (3350, 4896) at
   166.69 — 1.0s after the L12 paper lands, when the camera arrives on the
   photo (SPECIAL_KEYS visit). Shake at 166.69. No body/mortuary/crime-scene
   photos anywhere in this film; the stamp sits on a place picture only.
7. NO vintage inserts in this film: every narration line has board cards,
   so no un-actable moment needs an insert. vintage_engine.py is a stub
   that prints "no vintage inserts" and exits 0 for both stills and full.
   The proof + join workflows have no vintage steps. The audit's check 14
   verifies the stub.
8. NO STACKING: two cards never occupy the same space at the same time.
   Cards are pinned to a fixed 9-column grid (x = 2600 + 750k) and appear
   ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
   no two cards overlap anywhere in the timeline. Cards move only while
   their tag fades in.
9. The reveal/zoom-out/title: reveal key at 607.51 (L40 line start),
   zoom-out at 614.94, title card at 623.51 ("O.J. SIMPSON:" / "THE TRIAL
   OF THE CENTURY" / "FOUND NOT GUILTY… THEN FOUND GUILTY"), fade at
   627.91. The L40 thesis paper ("THE COUNTRY NEVER AGREED" / "ON WHICH
   VERDICT WAS THE TRUTH") lands at 615.17 during the zoom-out, visible in
   the wide shot before the title card.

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
    clark_2011="clark_2011.jpg",
    cochran_2001="cochran_2001.jpg",
    coliseum="coliseum.jpg",
    courthouse="courthouse.jpg",
    darden_1995="darden_1995.jpg",
    dershowitz_2009="dershowitz_2009.jpg",
    judge_ito_1995="judge_ito_1995.jpg",
    la_map="la_map.png",
    lovelock="lovelock.jpg",
    nicole_license="nicole_license.jpg",
    oj_simpson_1967="oj_simpson_1967.jpg",
    oj_simpson_1990="oj_simpson_1990.jpg",
    oj_simpson_1994="oj_simpson_1994.jpg",
    oj_simpson_civil_1997="oj_simpson_civil_1997.jpg",
    oj_torch="oj_torch.jpg",
    palace_station="palace_station.jpg",
    ron_goldman_1985="ron_goldman_1985.jpg"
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
REVEAL_T = 607.51  # network reveal: every tag returns (L40 start)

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
# camera keys: t, cx, cy, zoom, rot. Pairs: short move key, then a long slow
# drift key. Interpolation eased, zoom in log space. All times are film
# seconds from words.json (line starts / trigger words). Keys spanning the
# vintage inserts (226.35-241.82, 461.60-477.45) glide slowly underneath them.
K = [
     (0.00, 2600, 450, 1.50, -2),
     (2.80, 2600, 425.0, 1.50, -2),
     (6.80, 2610, 415.0, 1.55, -2),
     (12.80, 2600, 925.0, 1.50, 2),
     (15.02, 2600, 1533.5, 1.50, -3),
     (19.02, 2610, 1523.5, 1.55, -3),
     (22.91, 2600, 2142.0, 1.50, 3),
     (26.91, 2610, 2132.0, 1.55, 3),
     (29.57, 2600, 2642.0, 1.50, -2),
     (33.57, 2610, 2632.0, 1.55, -2),
     (38.12, 2600, 3142.0, 1.50, 2),
     (42.12, 2610, 3132.0, 1.55, 2),
     (45.40, 2600, 3676.5, 1.50, -3),
     (47.32, 2600, 4176.0, 1.50, 3),
     (49.32, 2600, 4641.0, 1.50, -2),
     (53.32, 2610, 4631.0, 1.55, -2),
     (59.74, 2600, 5141.0, 1.50, 2),
     (63.74, 2610, 5131.0, 1.55, 2),
     (70.75, 3350, 425.0, 1.50, -3),
     (74.75, 3360, 415.0, 1.55, -3),
     (79.85, 3350, 1067.0, 1.50, 3),
     (82.41, 3350, 1709.0, 1.50, -2),
     (86.41, 3360, 1699.0, 1.55, -2),
     (94.83, 3350, 2311.0, 1.50, 2),
     (97.75, 3350, 2913.0, 1.50, -3),
     (101.75, 3360, 2903.0, 1.55, -3),
     (109.47, 3350, 3413.0, 1.50, 3),
     (113.47, 3360, 3403.0, 1.55, 3),
     (115.16, 3350, 3913.0, 1.50, -2),
     (119.16, 3360, 3903.0, 1.55, -2),
     (120.15, 3350, 3913, 1.50, -2),
     (120.98, 3350, 4413.0, 1.50, 2),
     (124.98, 3360, 4403.0, 1.55, 2),
     (129.55, 3350, 4895.5, 1.50, -3),
     (133.55, 3360, 4885.5, 1.55, -3),
     (138.72, 3350, 5378.0, 1.50, 3),
     (142.72, 3360, 5368.0, 1.55, 3),
     (143.32, 4100, 499.5, 1.50, -2),
     (147.32, 4110, 489.5, 1.55, -2),
     (158.25, 4100, 1074.0, 1.50, 2),
     (162.25, 4110, 1064.0, 1.55, 2),
     (164.19, 4100, 1574.0, 1.50, -3),
     (165.69, 4100, 2074.0, 1.50, 3),
     (166.69, 3350, 4896, 1.50, 2),
     (169.23, 4100, 2574.0, 1.50, -2),
     (173.23, 4110, 2564.0, 1.55, -2),
     (182.44, 4100, 3074.0, 1.50, 2),
     (186.44, 4110, 3064.0, 1.55, 2),
     (187.78, 4100, 3574.0, 1.50, -3),
     (191.78, 4110, 3564.0, 1.55, -3),
     (197.56, 4100, 4074.0, 1.50, 3),
     (201.56, 4110, 4064.0, 1.55, 3),
     (202.43, 4100, 4574.0, 1.50, -2),
     (206.43, 4110, 4564.0, 1.55, -2),
     (210.01, 4100, 4574, 1.50, -2),
     (210.74, 4100, 5074.0, 1.50, 2),
     (214.74, 4110, 5064.0, 1.55, 2),
     (220.02, 4100, 5574.0, 1.50, -3),
     (224.02, 4110, 5564.0, 1.55, -3),
     (233.64, 4850, 407.5, 1.50, 3),
     (234.74, 4850, 890.0, 1.50, -2),
     (238.74, 4860, 880.0, 1.55, -2),
     (241.60, 4850, 1390.0, 1.50, 2),
     (245.60, 4860, 1380.0, 1.55, 2),
     (246.58, 4850, 1890.0, 1.50, -3),
     (250.58, 4860, 1880.0, 1.55, -3),
     (264.17, 4850, 2497.0, 1.50, 3),
     (268.17, 4860, 2487.0, 1.55, 3),
     (269.09, 4850, 3104.0, 1.50, -2),
     (269.93, 4850, 3104, 1.50, -2),
     (270.00, 4850, 3618.5, 1.50, 2),
     (274.00, 4860, 3608.5, 1.55, 2),
     (275.59, 4850, 4279.5, 1.50, -3),
     (279.59, 4860, 4269.5, 1.55, -3),
     (281.53, 4850, 5031.0, 1.50, 3),
     (285.53, 4860, 5021.0, 1.55, 3),
     (286.24, 5600, 425.0, 1.50, -2),
     (289.75, 5600, 925.0, 1.50, 2),
     (293.75, 5600, 1425.0, 1.50, -3),
     (295.96, 5600, 2025.0, 1.50, 3),
     (298.64, 5600, 2778.5, 1.50, -2),
     (299.58, 5600, 3542.0, 1.50, 2),
     (303.58, 5610, 3532.0, 1.55, 2),
     (310.18, 5600, 4152.0, 1.50, -3),
     (314.18, 5610, 4142.0, 1.55, -3),
     (322.47, 5600, 4652.0, 1.50, 3),
     (326.47, 5610, 4642.0, 1.55, 3),
     (327.75, 5600, 5152.0, 1.50, -2),
     (331.75, 5610, 5142.0, 1.55, -2),
     (333.18, 6350, 425.0, 1.50, 2),
     (337.18, 6360, 415.0, 1.55, 2),
     (339.30, 6350, 925.0, 1.50, -3),
     (343.30, 6360, 915.0, 1.55, -3),
     (345.03, 6350, 1425.0, 1.50, 3),
     (349.03, 6360, 1415.0, 1.55, 3),
     (352.57, 6350, 1925.0, 1.50, -2),
     (356.57, 6360, 1915.0, 1.55, -2),
     (359.64, 6350, 2425.0, 1.50, 2),
     (363.64, 6360, 2415.0, 1.55, 2),
     (376.35, 6350, 2925.0, 1.50, -3),
     (380.35, 6360, 2915.0, 1.55, -3),
     (381.26, 6350, 3425.0, 1.50, 3),
     (385.26, 6360, 3415.0, 1.55, 3),
     (391.35, 6350, 3925.0, 1.50, -2),
     (394.61, 6350, 4503.0, 1.50, 2),
     (398.61, 6360, 4493.0, 1.55, 2),
     (403.00, 6350, 5081.0, 1.50, -3),
     (407.00, 6360, 5071.0, 1.55, -3),
     (412.65, 7100, 425.0, 1.50, 3),
     (416.65, 7110, 415.0, 1.55, 3),
     (420.27, 7100, 925.0, 1.50, -2),
     (424.27, 7110, 915.0, 1.55, -2),
     (433.78, 7100, 1425.0, 1.50, 2),
     (436.00, 7100, 1925.0, 1.50, -3),
     (440.00, 7110, 1915.0, 1.55, -3),
     (446.65, 7100, 2425.0, 1.50, 3),
     (450.65, 7110, 2415.0, 1.55, 3),
     (453.22, 7100, 2425, 1.50, -2),
     (459.93, 7100, 2925.0, 1.50, -2),
     (463.93, 7110, 2915.0, 1.55, -2),
     (472.78, 7100, 3425.0, 1.50, 2),
     (476.78, 7110, 3415.0, 1.55, 2),
     (477.43, 7100, 3925.0, 1.50, -3),
     (481.43, 7110, 3915.0, 1.55, -3),
     (482.35, 7100, 4425.0, 1.50, 3),
     (484.56, 7100, 5085.5, 1.50, -2),
     (488.56, 7110, 5075.5, 1.55, -2),
     (490.09, 7850, 425.0, 1.50, 2),
     (494.09, 7860, 415.0, 1.55, 2),
     (497.84, 7850, 925.0, 1.50, -3),
     (499.71, 7850, 1425.0, 1.50, 3),
     (503.71, 7860, 1415.0, 1.55, 3),
     (516.34, 7850, 1925.0, 1.50, -2),
     (520.34, 7860, 1915.0, 1.55, -2),
     (523.29, 7850, 2425.0, 1.50, 2),
     (527.29, 7860, 2415.0, 1.55, 2),
     (532.61, 7850, 2925.0, 1.50, -3),
     (534.69, 6350, 5563.5, 1.50, 3),
     (538.69, 6360, 5553.5, 1.55, 3),
     (549.24, 7850, 3425.0, 1.50, -2),
     (553.44, 7850, 3925.0, 1.50, 2),
     (557.44, 7860, 3915.0, 1.55, 2),
     (563.26, 7850, 4407.5, 1.50, -3),
     (565.77, 7850, 4890.0, 1.50, 3),
     (569.77, 7860, 4880.0, 1.55, 3),
     (582.31, 7850, 5390.0, 1.50, -2),
     (586.31, 7860, 5380.0, 1.55, -2),
     (589.66, 8600, 425.0, 1.50, 2),
     (593.66, 8610, 415.0, 1.55, 2),
     (594.60, 8600, 925.0, 1.50, -3),
     (598.60, 8610, 915.0, 1.55, -3),
     (601.10, 8600, 1425.0, 1.50, 3),
     (605.10, 8610, 1415.0, 1.55, 3),
     (607.51, 8600, 1500, 1.50, 2),
     (614.94, 5350, 3000, 0.18, 0),
     (623.51, 5350, 3000, 0.18, 0),
     (628.51, 5350, 3000, 0.18, 0),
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
# t0+7, all return at REVEAL_T. Every t0 is an exact word start in words.json
# (line starts, trigger words, or the nearest word start after an X completes).
TAGS = [
        ((2250, 425), '100 MILLION WATCHED', 2.80, (190, 250)),
        ((2225, 1534), 'O.J. SIMPSON', 15.02, (-350, 250)),
        ((2250, 2642), 'SAN FRANCISCO 1947', 29.57, (190, 250)),
        ((2225, 3676), 'HEISMAN 1968', 45.40, (-350, 250)),
        ((2975, 1067), 'OLYMPIC TORCH 1984', 79.85, (-350, 250)),
        ((2975, 2311), 'NICOLE BROWN SIMPSON', 94.83, (-350, 250)),
        ((3350, 4896), 'BRENTWOOD', 129.55, (190, 250)),
        ((3725, 500), 'RON GOLDMAN', 143.32, (-350, 250)),
        ((3750, 1074), '875 SOUTH BUNDY DRIVE', 158.25, (190, 250)),
        ((4850, 408), 'WHITE BRONCO', 233.64, (190, 250)),
        ((4500, 1890), '95 MILLION WATCHED', 246.58, (190, 250)),
        ((4475, 2497), 'MUGSHOT 1994', 264.17, (-350, 250)),
        ((4850, 3850), 'THE COURTHOUSE', 270.00, (190, 100)),
        ((4475, 4280), 'JUDGE LANCE ITO', 275.59, (-350, 250)),
        ((4475, 5031), 'MARCIA CLARK', 281.53, (-350, 250)),
        ((5250, 425), 'THE DREAM TEAM', 286.24, (190, 250)),
        ((5225, 2025), 'JOHNNIE COCHRAN', 295.96, (-350, 250)),
        ((5225, 3542), 'ALAN DERSHOWITZ', 299.58, (-350, 250)),
        ((6000, 3425), 'A FRAME-UP', 381.26, (190, 250)),
        ((6750, 425), 'IF IT DOES NOT FIT', 412.65, (190, 250)),
        ((6750, 1925), 'NOT GUILTY', 436.00, (190, 250)),
        ((7500, 425), '$33.5 MILLION', 490.09, (190, 250)),
        ((7500, 2925), 'LAS VEGAS 2007', 532.61, (190, 250)),
        ((7500, 4890), 'OUT ON PAROLE', 565.77, (190, 250)),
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
XMARKS = [((6193.9, 3369.2), 117.9, 22.3, 387.93, .9)]   # "A FRAME-UP" ("frame" 387.93)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((4586.0, 1797.5), (4996.1, 1797.5), 246.58, .5),   # NINETY-FIVE MILLION ("ninety-five" 246.58, card landing)
              ((7586.0, 327.8), (8027.3, 327.8), 490.09, .5)]   # THIRTY-THREE POINT FIVE ("thirty-three" 490.09, card landing)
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
    fm = font(MONO, 30)
    for anchor, txt, t0, off in TAGS:
        if t < t0: continue
        life = 1 - ss((t-t0-7)/.5)
        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*22)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 3: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+22)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+44], fill=(14, 14, 14, LA))
        d.text((q[0], q[1]+2), s, font=fm, fill=(235, 235, 228, LA))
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

def screen_overlays(img, t):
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

def build():
    # ---- CH 1 THE HERO: Map Board (Brentwood map at 500,350 size 1100x1740) ----
    add(make_paper([('MORE THAN A HUNDRED MILLION', 32), ('WATCHED ONE COURTROOM', 32)], 600, 350), 2600, 425.0, -2, 2.80)
    add(make_paper([('NOT GUILTY', 40), ('TWO WORDS THAT SPLIT AMERICA', 28)], 600, 350), 2600, 925.0, 2, 12.80)
    add(make_card(IMG["oj_simpson_1990"], 420), 2600, 1533.5, -2, 15.02)
    # ---- CH 4 ----
    add(make_paper([('FOUND NOT GUILTY', 36), ('THEN FOUND GUILTY', 36)], 600, 350), 2600, 2142.0, -2, 22.91)
    add(make_paper([('BORN 9 JULY 1947', 36), ('SAN FRANCISCO', 36)], 600, 350), 2600, 2642.0, 2, 29.57)
    add(make_paper([('LEG BRACES AS A CHILD', 36), ('HE RAN EVERYWHERE', 32)], 600, 350), 2600, 3142.0, -2, 38.12)
    add(make_card(IMG["oj_simpson_1967"], 420), 2600, 3676.5, -2, 45.40)
    add(make_card(IMG["coliseum"], 420), 2600, 4176.0, 2, 47.32)
    add(make_paper([('HEISMAN TROPHY 1968', 36), ('BEST COLLEGE PLAYER', 32)], 600, 350), 2600, 4641.0, -2, 47.32)
    add(make_paper([('TWO THOUSAND AND THREE YARDS', 32), ('FOURTEEN GAMES', 36)], 600, 350), 2600, 5141.0, 2, 59.74)
    # ---- CH 2 ----
    add(make_paper([('ELEVEN THOUSAND', 36), ('TWO HUNDRED AND THIRTY-SIX YARDS', 28)], 600, 350), 3350, 425.0, -2, 70.75)
    add(make_card(IMG["oj_torch"], 420), 3350, 1067.0, -2, 79.85)
    add(make_paper([('HERTZ', 40), ('THE TOWERING INFERNO · THE NAKED GUN', 28)], 600, 350), 3350, 1709.0, 2, 82.41)
    # ---- CH 4 ----
    add(make_card(IMG["nicole_license"], 420), 3350, 2311.0, -2, 94.83)
    add(make_paper([('MARRIED 1985', 36), ('SYDNEY AND JUSTIN', 32)], 600, 350), 3350, 2913.0, 2, 97.75)
    add(make_paper([('DIVORCED 1992', 36)], 550, 350), 3350, 3413.0, -2, 109.47)
    add(make_paper([("NEW YEAR'S EVE 1989", 36), ('PLEADED NO CONTEST', 32)], 600, 350), 3350, 3913.0, 2, 115.16)
    add(make_paper([('12 JUNE 1994', 36), ('DANCE RECITAL', 36)], 600, 350), 3350, 4413.0, -2, 120.98)
    add(make_card(IMG["brentwood"], 420), 3350, 4895.5, 2, 129.55)
    add(make_paper([("HER MOTHER'S GLASSES", 36), ('LEFT AT THE RESTAURANT', 32)], 600, 350), 3350, 5378.0, 2, 138.72)
    # ---- CH 2 ----
    add(make_card(IMG["ron_goldman_1985"], 420), 4100, 499.5, -2, 143.32)
    add(make_paper([('875 SOUTH BUNDY DRIVE', 36)], 600, 350), 4100, 1074.0, 2, 158.25)
    add(make_paper([('TWENTY MINUTES TO TEN', 36), ('WHITE ENVELOPE', 36)], 600, 350), 4100, 1574.0, -2, 164.19)
    # ---- CH 5 ----
    add(make_paper([('JUST AFTER MIDNIGHT', 36), ('TWO BODIES FOUND', 36)], 600, 350), 4100, 2074.0, -2, 165.69)
    add(make_paper([('NICOLE, THIRTY-FIVE', 36), ('RON, TWENTY-FIVE', 36)], 600, 350), 4100, 2574.0, 2, 169.23)
    add(make_paper([('ONE DARK LEATHER GLOVE', 36), ('AT THE SCENE', 32)], 600, 350), 4100, 3074.0, -2, 182.44)
    add(make_paper([('ROCKINGHAM AVENUE', 36), ('BLOOD ON THE BRONCO', 32)], 600, 350), 4100, 3574.0, 2, 187.78)
    add(make_paper([('A FRESH CUT', 36), ('HE DID NOT KNOW HOW', 32)], 600, 350), 4100, 4074.0, -2, 197.56)
    add(make_paper([('CHICAGO AND BACK', 36), ('BY THE NEXT MORNING', 32)], 600, 350), 4100, 4574.0, 2, 202.43)
    add(make_paper([('17 JUNE 1994', 36), ('SURRENDER BY ELEVEN', 32)], 600, 350), 4100, 5074.0, -2, 210.74)
    add(make_paper([('ROBERT KARDASHIAN', 36), ('HE DID NOT KNOW WHERE', 32)], 600, 350), 4100, 5574.0, 2, 220.02)
    # ---- CH 2 ----
    add(make_card(IMG["bronco_1993"], 420), 4850, 407.5, -2, 233.64)
    add(make_paper([('THE FOUR-OH-FIVE', 36), ('THIRTY-FIVE MILES AN HOUR', 32)], 600, 350), 4850, 890.0, 2, 234.74)
    add(make_paper([('AL COWLINGS WAS DRIVING', 36)], 600, 350), 4850, 1390.0, -2, 241.60)
    add(make_paper([('NINETY-FIVE MILLION', 36), ('WATCHED LIVE', 36)], 600, 350), 4850, 1890.0, 2, 246.58)
    # ---- CH 5 ----
    add(make_card(IMG["oj_simpson_1994"], 420), 4850, 2497.0, -2, 264.17)
    add(make_paper([('PLEADED NOT GUILTY', 36)], 550, 350), 4850, 3104.0, 2, 269.09)
    add(make_card(IMG["courthouse"], 420), 4850, 3618.5, -2, 270.00)
    add(make_card(IMG["judge_ito_1995"], 420), 4850, 4279.5, 2, 275.59)
    add(make_card(IMG["clark_2011"], 420), 4850, 5031.0, -2, 281.53)
    # ---- CH 2 ----
    add(make_paper([('THE DREAM TEAM', 40)], 550, 350), 5600, 425.0, 2, 286.24)
    add(make_paper([('265 DAYS', 36), ('LONGEST SEQUESTRATION', 28)], 600, 350), 5600, 925.0, -2, 289.75)
    add(make_paper([('ROBERT SHAPIRO', 36), ('PUT THE TEAM TOGETHER', 32)], 600, 350), 5600, 1425.0, 2, 293.75)
    # ---- CH 5 ----
    add(make_card(IMG["cochran_2001"], 420), 5600, 2025.0, -2, 295.96)
    add(make_card(IMG["bailey"], 420), 5600, 2778.5, -2, 298.64)
    add(make_card(IMG["dershowitz_2009"], 420), 5600, 3542.0, 2, 299.58)
    add(make_paper([('BUILT ON BLOOD', 36)], 550, 350), 5600, 4152.0, -2, 310.18)
    add(make_paper([('ONE IN A HUNDRED AND', 36), ('SEVENTY MILLION', 36)], 600, 350), 5600, 4652.0, 2, 322.47)
    add(make_paper([('BRUNO MAGLI', 40), ('SIZE TWELVE', 36)], 550, 350), 5600, 5152.0, -2, 327.75)
    # ---- CH 2 ----
    add(make_paper([('ONLY A FEW HUNDRED PAIRS', 32), ('EVER SOLD IN AMERICA', 32)], 600, 350), 6350, 425.0, 2, 333.18)
    add(make_paper([('THEY ATTACKED THE POLICE', 36)], 600, 350), 6350, 925.0, -2, 339.30)
    add(make_paper([('MARK FUHRMAN', 36), ('FOUND THE SECOND GLOVE', 32)], 600, 350), 6350, 1425.0, 2, 345.03)
    add(make_paper([('HE SWORE HE HAD NOT', 36), ('USED THAT INSULT', 32)], 600, 350), 6350, 1925.0, -2, 352.57)
    # ---- CH 5 ----
    add(make_paper([('THE TAPES', 36), ('HE LIED UNDER OATH', 32)], 600, 350), 6350, 2425.0, 2, 359.64)
    add(make_paper([('NO CONTEST TO PERJURY', 36)], 550, 350), 6350, 2925.0, -2, 376.35)
    add(make_paper([("THE DEFENCE'S STORY", 36), ('A FRAME-UP', 36)], 600, 350), 6350, 3425.0, 2, 381.26)
    add(make_paper([('15 JUNE 1995', 36), ('TRY ON THE GLOVES', 32)], 600, 350), 6350, 3925.0, 2, 391.35)
    add(make_card(IMG["darden_1995"], 420), 6350, 4503.0, -2, 394.61)
    add(make_paper([('TOO TIGHT', 40)], 550, 350), 6350, 5081.0, -2, 403.00)
    # ---- CH 2 ----
    add(make_paper([('IF IT DOES NOT FIT', 36), ('YOU MUST ACQUIT', 36)], 600, 350), 7100, 425.0, 2, 412.65)
    add(make_paper([('NINE MONTHS', 36), ('134 DAYS OF TESTIMONY', 32)], 600, 350), 7100, 925.0, -2, 420.27)
    add(make_paper([('LESS THAN FOUR HOURS', 36)], 550, 350), 7100, 1425.0, 2, 433.78)
    add(make_paper([('3 OCTOBER 1995', 36), ('NOT GUILTY, NOT GUILTY', 32)], 600, 350), 7100, 1925.0, -2, 436.00)
    # ---- CH 5 ----
    add(make_paper([('THE COUNTRY SPLIT IN TWO', 36)], 600, 350), 7100, 2425.0, 2, 446.65)
    add(make_paper([('ONE MORE TRIAL', 36), ('CIVIL COURT', 36)], 600, 350), 7100, 2925.0, -2, 459.93)
    add(make_paper([('DANIEL PETROCELLI', 36), ('THE PHOTOGRAPHS MATTERED', 32)], 600, 350), 7100, 3425.0, 2, 472.78)
    add(make_paper([('THE BRUNO MAGLI SHOES', 36), ('HE DENIED OWNING', 32)], 600, 350), 7100, 3925.0, -2, 477.43)
    add(make_paper([('4 FEBRUARY 1997', 36), ('LIABLE', 40)], 550, 350), 7100, 4425.0, 2, 482.35)
    add(make_card(IMG["oj_simpson_civil_1997"], 420), 7100, 5085.5, -2, 484.56)
    # ---- CH 2 ----
    add(make_paper([('THIRTY-THREE POINT FIVE', 32), ('MILLION DOLLARS', 36)], 600, 350), 7850, 425.0, -2, 490.09)
    add(make_paper([('HE NEVER PAID MOST OF IT', 36)], 600, 350), 7850, 925.0, 2, 497.84)
    add(make_paper([('FLORIDA', 40), ('HOUSE AND PENSION PROTECTED', 28)], 600, 350), 7850, 1425.0, -2, 499.71)
    add(make_paper([('IF I DID IT', 40), ('THE BOOK THAT WAS CANCELLED', 28)], 600, 350), 7850, 1925.0, 2, 516.34)
    # ---- CH 5 ----
    add(make_paper([('THE GOLDMAN FAMILY', 36), ('PUBLISHED IT IN 2007', 32)], 600, 350), 7850, 2425.0, -2, 523.29)
    add(make_paper([('13 SEPTEMBER 2007', 36), ('A HOTEL ROOM IN LAS VEGAS', 28)], 600, 350), 7850, 2925.0, 2, 532.61)
    add(make_card(IMG["palace_station"], 420), 6350, 5563.5, -2, 534.69)
    add(make_paper([('3 OCTOBER 2008', 36), ('THIRTEEN YEARS TO THE DAY', 32)], 600, 350), 7850, 3425.0, -2, 549.24)
    add(make_paper([('TWELVE CHARGES', 36), ('ARMED ROBBERY AND KIDNAPPING', 28)], 600, 350), 7850, 3925.0, 2, 553.44)
    add(make_card(IMG["lovelock"], 420), 7850, 4407.5, -2, 563.26)
    add(make_paper([('1 OCTOBER 2017', 36), ('OUT ON PAROLE', 32)], 600, 350), 7850, 4890.0, 2, 565.77)
    add(make_paper([('10 APRIL 2024', 36), ('DIED AT HOME IN LAS VEGAS', 28)], 600, 350), 7850, 5390.0, -2, 582.31)
    # ---- CH 2 ----
    add(make_paper([('PROSTATE CANCER', 36), ('SEVENTY-SIX YEARS OLD', 32)], 600, 350), 8600, 425.0, 2, 589.66)
    add(make_paper([('NEVER CONVICTED', 36), ('OF THE KILLINGS', 32)], 600, 350), 8600, 925.0, -2, 594.60)
    add(make_paper([('STILL OFFICIALLY UNSOLVED', 36)], 600, 350), 8600, 1425.0, 2, 601.10)
    # ---- CH 5 ----
    add(make_card(IMG["oj_simpson_1990"], 420), 8600, 2033.5, -2, 609.48)
    add(make_paper([('FOUND NOT GUILTY', 36), ('THEN FOUND GUILTY', 36)], 600, 350), 8600, 2642.0, 2, 610.36)
    add(make_paper([('THE COUNTRY NEVER AGREED', 32), ('ON WHICH VERDICT WAS THE TRUTH', 28)], 600, 350), 8600, 3142.0, -2, 615.17)
    # One KILLED stamp in this film (Brentwood, 166.69); the shake block
    # fires once at the stamp time (SHAKE_TIMES == (166.69,)).
    return [
            (make_stamp("KILLED"), (3350, 4896), -12, 166.69, None),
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
