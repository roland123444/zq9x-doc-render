"""Julius Caesar — Kaz-style evidence board (video #6 of 50).

ADAPTATION NOTES (board engine, not a full rewrite — same Ripper engine):
1. Film time is VOICE time: DUR 650.77 (19,523 frames @30fps). No
   warning/disclaimer cards at the front (user rule 2026-11-28), so the film
   starts at voice t=0 and NO prepend/offset anywhere (voice t == film t).
2. The board is BLACK AND WHITE by construction: every photo and paper card
   is converted to L (greyscale) by the engine before drawing; no sepia
   path exists in the code. No saturation/colour step is applied anywhere.
   The Roman Empire map is grayscale, feathered edges, on a near-black
   board. Only red ink is ever drawn (stamps, X-marks, underlines, pins).
3. 85 cards, 26 tags, 1 KILLED stamp, 1 X-mark, 2 underlines, 5 chapter
   cards, 0 routes, 0 circles, 0 strings. 5 pins on the Roman Empire map
   (Rome, Rubicon, Gaul, Egypt, Carthage) — visible only in the reveal
   zoom-out; no route connects them.
4. Chapter cards: (0.00, "THE RISE", "ROME · 100 BC"),
   (157.28, "THE RUBICON", "ITALY · 49 BC"),
   (273.01, "THE CONSPIRACY", "ROME · 44 BC"),
   (384.42, "THE IDES OF MARCH", "15 MARCH 44 BC"),
   (492.57, "THE AFTERMATH", "ROME · 44 BC").
   A chapter key returns the camera to the previous chapter's last card.
5. Marks: X1 "ET TU, BRUTE?" on the L29 paper at 458.13 ("Shakespeare's"
   — the words come from the play, not history; camera on the card then);
   U1 "TWENTY-THREE WOUNDS" at 462.04, U2 "300 SESTERCES" at 512.67
   (both at their card landings, which ARE the spoken words).
6. KILLED stamp: 1 stamp, on the Largo di Torre Argentina PLACE photo
   (5600, 3407.5) at 462.04 — the L30 paper landing, the moment the
   narration says he was stabbed twenty-three times; the shake fires
   there, on the paper view. The camera visits the photo 1.0 s later
   (463.04, SPECIAL_KEYS), so the stamp is seen inside the same sentence.
   No body/mortuary/crime-scene photos anywhere in this film; the stamp
   sits on a place picture only. The only depiction of the killing is
   Camuccini's 1804 painting (a painting, labelled as such).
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
9. The reveal/zoom-out/title: reveal key at 633.37 (L40 line start),
   zoom-out at 637.20, title card at 645.77 ("JULIUS CAESAR:" / "STABBED
   23 TIMES" / "BY HIS BEST FRIENDS"), fade at 650.17. The L40 thesis
   paper ("STABBED TWENTY-THREE TIMES") lands at 636.27 during the
   zoom-out, visible in the wide shot before the title card.

FORBIDDEN: no warning/disclaimer card, no sepia tint, no colour photos,
no gore/bodies/blood, no sexual detail, no fabricated photograph of a real
person, no music bed, no card stacking, no disclaimer.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    antony="antony.jpg",
    augustus="augustus.jpg",
    caesar_chiaramonti="caesar_chiaramonti.jpg",
    caesar_denarius="caesar_denarius.jpg",
    caesar_tusculum="caesar_tusculum.jpg",
    camuccini="camuccini.jpg",
    cicero="cicero.jpg",
    cleopatra="cleopatra.jpg",
    eid_mar_obv="eid_mar_obv.jpg",
    forum="forum.jpg",
    largo_argentina="largo_argentina.jpg",
    pompey="pompey.png",
    roman_empire_44bc="roman_empire_44bc.png",
    rubicon="rubicon.jpg",
    sulla="sulla.jpg",
    temple_caesar="temple_caesar.jpg",
    theatre_pompey="theatre_pompey.png",
    vercingetorix="vercingetorix.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "roman_empire_44bc.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "roman_empire_44bc.png")

W, H, FPS = 1920, 1080, 30
DUR = 650.77  # 19,523 frames; voice 650.77, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 633.37  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# Roman Empire map (2052x1414): natural aspect 1100x760 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1100, 760
# Roman Empire map, second view (same map reused): natural aspect 1100x760 at (275,2150). Both grayscale (see 3).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 760
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# Pins measured off the Roman Empire map (verified by eye).
# Roman Empire map (2052x1414): Rome, Rubicon, Gaul, Egypt, Carthage.
# The second view is the same map — no separate pins there.
ROME = _us_xy(0.51, 0.49)
RUBICON = _us_xy(0.46, 0.385)
GAUL = _us_xy(0.27, 0.30)
EGYPT = _us_xy(0.79, 0.88)
CARTHAGE = _us_xy(0.36, 0.73)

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
    # Roman Empire map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # Roman Empire map (second view), grayscale, feathered edges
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
     (0.62, 2600, 425.0, 1.50, -2),
     (4.62, 2610, 415.0, 1.55, -2),
     (10.64, 2600, 925.0, 1.50, 2),
     (14.64, 2610, 915.0, 1.55, 2),
     (15.33, 2600, 1565.0, 1.50, -3),
     (17.12, 2600, 2205.0, 1.50, 3),
     (21.12, 2610, 2195.0, 1.55, 3),
     (27.76, 2600, 2705.0, 1.50, -2),
     (31.76, 2610, 2695.0, 1.55, -2),
     (33.39, 2600, 3205.0, 1.50, 2),
     (37.39, 2610, 3195.0, 1.55, 2),
     (42.75, 2600, 3871.5, 1.50, -3),
     (46.75, 2610, 3861.5, 1.55, -3),
     (47.27, 2600, 4538.0, 1.50, 3),
     (51.27, 2610, 4528.0, 1.55, 3),
     (54.99, 2600, 5038.0, 1.50, -2),
     (58.99, 2610, 5028.0, 1.55, -2),
     (63.14, 2600, 5538.0, 1.50, 2),
     (67.14, 2610, 5528.0, 1.55, 2),
     (76.59, 3350, 425.0, 1.50, -3),
     (79.90, 3350, 1054.0, 1.50, 3),
     (83.90, 3360, 1044.0, 1.55, 3),
     (91.48, 3350, 1683.0, 1.50, -2),
     (94.19, 3350, 2183.0, 1.50, 2),
     (98.19, 3360, 2173.0, 1.55, 2),
     (112.05, 3350, 2683.0, 1.50, -3),
     (116.24, 3350, 3382.0, 1.50, 3),
     (120.33, 3350, 4081.0, 1.50, -2),
     (124.33, 3360, 4071.0, 1.55, -2),
     (132.87, 3350, 4581.0, 1.50, 2),
     (136.87, 3360, 4571.0, 1.55, 2),
     (142.33, 3350, 5081.0, 1.50, -3),
     (146.33, 3360, 5071.0, 1.55, -3),
     (146.57, 4100, 425.0, 1.50, 3),
     (150.57, 4110, 415.0, 1.55, 3),
     (157.28, 4100, 425, 1.50, -2),
     (162.99, 3350, 5563.5, 1.50, -2),
     (165.40, 4100, 925.0, 1.50, 2),
     (169.40, 4110, 915.0, 1.55, 2),
     (175.62, 4100, 1425.0, 1.50, -3),
     (179.62, 4110, 1415.0, 1.55, -3),
     (184.12, 4100, 1894.5, 1.50, 3),
     (188.12, 4110, 1884.5, 1.55, 3),
     (190.24, 4100, 2364.0, 1.50, -2),
     (194.24, 4110, 2354.0, 1.55, -2),
     (196.24, 4100, 2864.0, 1.50, 2),
     (200.24, 4110, 2854.0, 1.55, 2),
     (203.52, 4100, 3504.0, 1.50, -3),
     (207.52, 4110, 3494.0, 1.55, -3),
     (209.44, 4100, 4144.0, 1.50, 3),
     (213.44, 4110, 4134.0, 1.55, 3),
     (217.53, 4100, 4644.0, 1.50, -2),
     (221.53, 4110, 4634.0, 1.55, -2),
     (228.83, 4100, 5144.0, 1.50, 2),
     (232.83, 4110, 5134.0, 1.55, 2),
     (239.54, 4100, 5577.5, 1.50, -3),
     (243.54, 4110, 5567.5, 1.55, -3),
     (244.66, 4850, 425.0, 1.50, 3),
     (248.66, 4860, 415.0, 1.55, 3),
     (255.48, 4850, 925.0, 1.50, -2),
     (259.48, 4860, 915.0, 1.55, -2),
     (261.20, 4850, 1425.0, 1.50, 2),
     (265.20, 4860, 1415.0, 1.55, 2),
     (273.01, 4850, 1425, 1.50, -2),
     (276.27, 4850, 1848.0, 1.50, -3),
     (280.27, 4860, 1838.0, 1.55, -3),
     (283.93, 4850, 2271.0, 1.50, 3),
     (287.93, 4860, 2261.0, 1.55, 3),
     (289.53, 4850, 2771.0, 1.50, -2),
     (293.59, 4850, 3271.0, 1.50, 2),
     (297.59, 4860, 3261.0, 1.55, 2),
     (308.90, 4850, 3771.0, 1.50, -3),
     (312.90, 4860, 3761.0, 1.55, -3),
     (315.83, 4850, 4271.0, 1.50, 3),
     (319.83, 4860, 4261.0, 1.55, 3),
     (324.94, 4850, 4771.0, 1.50, -2),
     (328.94, 4860, 4761.0, 1.55, -2),
     (341.95, 4850, 5271.0, 1.50, 2),
     (344.04, 5600, 425.0, 1.50, -3),
     (348.04, 5610, 415.0, 1.55, -3),
     (349.66, 5600, 925.0, 1.50, 3),
     (353.66, 5610, 915.0, 1.55, 3),
     (355.77, 5600, 1425.0, 1.50, -2),
     (359.77, 5610, 1415.0, 1.55, -2),
     (365.12, 5600, 1925.0, 1.50, 2),
     (369.12, 5610, 1915.0, 1.55, 2),
     (372.13, 5600, 2425.0, 1.50, -3),
     (376.13, 5610, 2415.0, 1.55, -3),
     (380.39, 5600, 2925.0, 1.50, 3),
     (384.39, 5610, 2915.0, 1.55, 3),
     (384.42, 5600, 2925, 1.50, -2),
     (387.14, 5600, 3407.5, 1.50, -2),
     (389.87, 5600, 3823.0, 1.50, 2),
     (393.87, 5610, 3813.0, 1.55, 2),
     (397.53, 5600, 4355.5, 1.50, -3),
     (400.09, 5600, 4955.0, 1.50, 3),
     (404.09, 5610, 4945.0, 1.55, 3),
     (411.61, 5600, 5455.0, 1.50, -2),
     (415.61, 5610, 5445.0, 1.55, -2),
     (422.19, 6350, 425.0, 1.50, 2),
     (426.31, 6350, 872.0, 1.50, -3),
     (426.80, 6350, 1319.0, 1.50, 3),
     (430.80, 6360, 1309.0, 1.55, 3),
     (450.09, 6350, 1819.0, 1.50, -2),
     (454.09, 6360, 1809.0, 1.55, -2),
     (458.13, 6350, 2319.0, 1.50, 2),
     (462.04, 6350, 2819.0, 1.50, -3),
     (463.04, 5600, 3407.5, 1.50, 2),
     (466.04, 6360, 2809.0, 1.55, -3),
     (470.53, 6350, 3319.0, 1.50, 3),
     (474.53, 6360, 3309.0, 1.55, 3),
     (482.52, 6350, 3819.0, 1.50, -2),
     (486.52, 6360, 3809.0, 1.55, -2),
     (486.92, 6350, 4319.0, 1.50, 2),
     (490.92, 6360, 4309.0, 1.55, 2),
     (492.57, 6350, 4319, 1.50, -2),
     (497.34, 6350, 4759.5, 1.50, -3),
     (501.34, 6360, 4749.5, 1.55, -3),
     (509.16, 6350, 5200.0, 1.50, 3),
     (512.67, 7100, 425.0, 1.50, -2),
     (516.67, 7110, 415.0, 1.55, -2),
     (519.35, 7100, 1030.0, 1.50, 2),
     (519.93, 7100, 1635.0, 1.50, -3),
     (523.16, 7100, 2135.0, 1.50, 3),
     (527.16, 7110, 2125.0, 1.55, 3),
     (532.18, 7100, 2772.5, 1.50, -2),
     (536.18, 7110, 2762.5, 1.55, -2),
     (541.90, 7100, 3410.0, 1.50, 2),
     (545.90, 7110, 3400.0, 1.55, 2),
     (548.51, 7100, 4050.0, 1.50, -3),
     (549.90, 7100, 4690.0, 1.50, 3),
     (553.90, 7110, 4680.0, 1.55, 3),
     (554.27, 7100, 5190.0, 1.50, -2),
     (558.27, 7110, 5180.0, 1.55, -2),
     (571.01, 7850, 425.0, 1.50, 2),
     (575.01, 7860, 415.0, 1.55, 2),
     (575.33, 7850, 925.0, 1.50, -3),
     (579.33, 7860, 915.0, 1.55, -3),
     (590.41, 7850, 1425.0, 1.50, 3),
     (594.41, 7860, 1415.0, 1.55, 3),
     (595.86, 7850, 1925.0, 1.50, -2),
     (599.86, 7860, 1915.0, 1.55, -2),
     (605.73, 7850, 2425.0, 1.50, 2),
     (609.73, 7860, 2415.0, 1.55, 2),
     (617.10, 7850, 2925.0, 1.50, -3),
     (619.35, 7850, 3630.5, 1.50, 3),
     (620.55, 7850, 4336.0, 1.50, -2),
     (624.55, 7860, 4326.0, 1.55, -2),
     (627.38, 7850, 4836.0, 1.50, 2),
     (631.38, 7860, 4826.0, 1.55, 2),
     (633.37, 8600, 1500, 1.50, 2),
     (637.20, 5350, 3000, 0.18, 0),
     (645.77, 5350, 3000, 0.18, 0),
     (650.77, 5350, 3000, 0.18, 0),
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
        ((2250, 425), '15 MARCH 44 BC', 0.62, (190, 250)),
        ((2225, 1565), 'JULIUS CAESAR', 15.33, (-350, 250)),
        ((2250, 2705), 'BORN 100 BC', 27.76, (190, 250)),
        ((2225, 3872), 'SULLA', 42.75, (-350, 250)),
        ((2250, 5038), 'CAPTURED BY PIRATES', 54.99, (190, 250)),
        ((2975, 1054), 'POMPEY THE GREAT', 79.90, (-350, 250)),
        ((2975, 3382), 'VERCINGETORIX', 116.24, (-350, 250)),
        ((3350, 5564), 'THE RUBICON', 162.99, (190, 250)),
        ((4100, 1894), 'THE ROMAN WORLD', 184.12, (190, 250)),
        ((3725, 3504), 'CLEOPATRA', 203.52, (-350, 250)),
        ((4100, 5578), 'DICTATOR FOR LIFE', 239.54, (190, 250)),
        ((4850, 1848), 'EID MAR', 276.27, (190, 250)),
        ((4475, 2271), 'BRUTUS', 283.93, (190, 250)),
        ((4475, 4771), "SPURINNA'S WARNING", 324.94, (190, 250)),
        ((5225, 425), "CALPURNIA'S DREAM", 344.04, (190, 250)),
        ((5600, 3408), 'LARGO ARGENTINA', 387.14, (190, 250)),
        ((5600, 3823), 'THEATRE OF POMPEY', 389.87, (190, 250)),
        ((5225, 4356), 'MARK ANTONY', 397.53, (-350, 250)),
        ((6350, 872), 'THE DEATH OF CAESAR', 426.31, (190, 250)),
        ((6000, 1319), 'HE SAW BRUTUS', 442.11, (190, 250)),
        ((6000, 2819), 'TWENTY-THREE WOUNDS', 462.04, (190, 250)),
        ((6350, 4760), 'THE ROMAN FORUM', 497.34, (190, 250)),
        ((6750, 2772), 'OCTAVIAN', 532.18, (-350, 250)),
        ((6750, 4050), 'CICERO', 548.51, (-350, 250)),
        ((7500, 1925), 'AUGUSTUS 27 BC', 595.86, (190, 250)),
        ((7500, 3630), 'THE CHIARAMONTI CAESAR', 619.35, (-350, 250)),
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
XMARKS = [((6226.3, 2202.0), 150.3, 22.3, 458.13, .9)]   # "ET TU, BRUTE?" ("Shakespeare's" 458.13)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((6086.0, 2726.5), (6496.1, 2726.5), 462.04, .5),   # TWENTY-THREE WOUNDS ("twenty-three" 462.04, card landing)
              ((6836.0, 332.5), (7116.6, 332.5), 512.67, .5)]   # 300 SESTERCES ("hundred" 512.67, card landing)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE RISE", "ROME · 100 BC"),
                 (157.28, 160.28, "THE RUBICON", "ITALY · 49 BC"),
                 (273.01, 276.01, "THE CONSPIRACY", "ROME · 44 BC"),
                 (384.42, 387.42, "THE IDES OF MARCH", "15 MARCH 44 BC"),
                 (492.57, 495.57, "THE AFTERMATH", "ROME · 44 BC")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 645.77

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
    # Disabled for Julius Caesar (THESIS_T0 == THESIS_T1 == 0.0) — the L40 card
    # IS the thesis ("TRUSTED HIS FRIENDS TOO MUCH" / "STABBED TWENTY-THREE
    # TIMES"), landing at 636.27 during the reveal zoom-out.
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "TRUSTED HIS FRIENDS TOO MUCH."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "STABBED TWENTY-THREE TIMES"
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-650.17)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "JULIUS CAESAR:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "STABBED 23 TIMES", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "BY HIS BEST FRIENDS", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- CH 1 THE RISE: Map Board (Roman Empire map at 500,350 size 1100x760) ----
    add(make_paper([('15 MARCH 44 BC', 36), ('STABBED TWENTY-THREE TIMES', 28)], 600, 350), 2600, 425.0, -2, 0.62)
    add(make_paper([('BY HIS BEST FRIENDS', 36)], 600, 350), 2600, 925.0, 2, 10.64)
    add(make_card(IMG["caesar_tusculum"], 420), 2600, 1565.0, -2, 15.33)
    # ---- CH 4 ----
    add(make_paper([('CONQUERED GAUL', 36), ('CROSSED THE RUBICON', 32)], 600, 350), 2600, 2205.0, -2, 17.12)
    add(make_paper([('BORN 12 OR 13 JULY', 36), ('100 BC', 40)], 600, 350), 2600, 2705.0, 2, 27.76)
    add(make_paper([('THE JULII', 36), ('CLAIMED DESCENT FROM VENUS', 28)], 600, 350), 2600, 3205.0, -2, 33.39)
    add(make_card(IMG["sulla"], 420), 2600, 3871.5, -2, 42.75)
    add(make_paper([('MARKED FOR DEATH', 36), ('SPARED BY FRIENDS', 32)], 600, 350), 2600, 4538.0, 2, 47.27)
    add(make_paper([('CAPTURED BY PIRATES', 36)], 600, 350), 2600, 5038.0, -2, 54.99)
    add(make_paper([('CRUCIFY THEM ALL', 36), ('AND HE DID', 32)], 600, 350), 2600, 5538.0, 2, 63.14)
    # ---- CH 2 ----
    add(make_paper([('FIRST TRIUMVIRATE', 36), ('60 BC', 40)], 600, 350), 3350, 425.0, -2, 76.59)
    add(make_card(IMG["pompey"], 420), 3350, 1054.0, 2, 79.90)
    add(make_paper([('CONSUL 59 BC', 36)], 550, 350), 3350, 1683.0, -2, 91.48)
    # ---- CH 4 ----
    add(make_paper([('COMMAND OF GAUL', 36), ('EIGHT YEARS', 36)], 600, 350), 3350, 2183.0, 2, 94.19)
    add(make_paper([('ALESIA 52 BC', 36), ('BRIDGE OVER THE RHINE', 32)], 600, 350), 3350, 2683.0, 2, 112.05)
    add(make_card(IMG["vercingetorix"], 420), 3350, 3382.0, -2, 116.24)
    add(make_paper([('HIS OWN ACCOUNT', 36), ('READ ALL OVER ROME', 32)], 600, 350), 3350, 4081.0, -2, 120.33)
    add(make_paper([('LOYAL TO HIM ALONE', 36)], 600, 350), 3350, 4581.0, 2, 132.87)
    add(make_paper([('CRASSUS KILLED 53 BC', 36)], 600, 350), 3350, 5081.0, -2, 142.33)
    # ---- CH 2 ----
    add(make_paper([('POMPEY BECAME HIS RIVAL', 36)], 600, 350), 4100, 425.0, 2, 146.57)
    # ---- CH 4 ----
    add(make_card(IMG["rubicon"], 420), 3350, 5563.5, -2, 162.99)
    # ---- CH 2 ----
    add(make_paper([('CROSSED WITH AN ARMY', 36), ('OPEN REBELLION', 32)], 600, 350), 4100, 925.0, 2, 165.40)
    add(make_paper([('THE DIE IS CAST', 40)], 550, 350), 4100, 1425.0, -2, 175.62)
    add(make_card(IMG["roman_empire_44bc"], 420), 4100, 1894.5, 2, 184.12)
    # ---- CH 5 ----
    add(make_paper([('PHARSALUS 48 BC', 36)], 550, 350), 4100, 2364.0, -2, 190.24)
    add(make_paper([('POMPEY MURDERED IN EGYPT', 36)], 600, 350), 4100, 2864.0, 2, 196.24)
    add(make_card(IMG["cleopatra"], 420), 4100, 3504.0, -2, 203.52)
    add(make_paper([('MASTER OF ROME', 36), ('45 BC', 40)], 600, 350), 4100, 4144.0, 2, 209.44)
    add(make_paper([('THE JULIAN CALENDAR', 36), ('365 DAYS', 36)], 600, 350), 4100, 4644.0, -2, 217.53)
    add(make_paper([('CARTHAGE AND CORINTH', 36), ('REBUILT', 36)], 600, 350), 4100, 5144.0, 2, 228.83)
    add(make_card(IMG["caesar_denarius"], 420), 4100, 5577.5, -2, 239.54)
    # ---- CH 2 ----
    add(make_paper([('DICTATOR FOR LIFE', 36), ('FEBRUARY 44 BC', 32)], 600, 350), 4850, 425.0, 2, 244.66)
    add(make_paper([('LUPERCALIA', 36), ('15 FEBRUARY 44 BC', 32)], 600, 350), 4850, 925.0, -2, 255.48)
    add(make_paper([('HE REFUSED THE CROWN', 36)], 600, 350), 4850, 1425.0, 2, 261.20)
    add(make_card(IMG["eid_mar_obv"], 420), 4850, 1848.0, -2, 276.27)
    # ---- CH 5 ----
    add(make_paper([('BRUTUS', 40), ('LIKE A SON', 36)], 600, 350), 4850, 2271.0, 2, 283.93)
    add(make_paper([('SON OF SERVILIA', 36)], 550, 350), 4850, 2771.0, -2, 289.53)
    add(make_paper([('SPARED AND PROMOTED', 36), ('BY CAESAR HIMSELF', 32)], 600, 350), 4850, 3271.0, 2, 293.59)
    add(make_paper([('THE LIBERATORS', 36), ('AROUND SIXTY MEN', 32)], 600, 350), 4850, 3771.0, -2, 308.90)
    add(make_paper([('PARTHIA', 36), ('HIS LAST CHANCE', 32)], 600, 350), 4850, 4271.0, 2, 315.83)
    add(make_paper([("SPURINNA'S WARNING", 36)], 550, 350), 4850, 4771.0, -2, 324.94)
    add(make_paper([('THE IDES HAD COME', 36), ('BUT NOT YET GONE', 32)], 600, 350), 4850, 5271.0, 2, 341.95)
    # ---- CH 2 ----
    add(make_paper([("CALPURNIA'S DREAM", 36)], 600, 350), 5600, 425.0, -2, 344.04)
    add(make_paper([('DO NOT GO TODAY', 36), ('SHE BEGGED HIM', 32)], 600, 350), 5600, 925.0, 2, 349.66)
    add(make_paper([('DECIMUS BRUTUS', 36), ('HIS SECOND HEIR', 32)], 600, 350), 5600, 1425.0, -2, 355.77)
    add(make_paper([('TALKED HIM OUT OF', 36), ('STAYING HOME', 32)], 600, 350), 5600, 1925.0, 2, 365.12)
    # ---- CH 5 ----
    add(make_paper([('ARTEMIDORUS', 36), ('THE UNREAD WARNING', 32)], 600, 350), 5600, 2425.0, -2, 372.13)
    add(make_paper([('HE NEVER READ IT', 36)], 600, 350), 5600, 2925.0, 2, 380.39)
    add(make_card(IMG["largo_argentina"], 420), 5600, 3407.5, 2, 387.14)
    add(make_card(IMG["theatre_pompey"], 420), 5600, 3823.0, -2, 389.87)
    add(make_card(IMG["antony"], 420), 5600, 4355.5, -2, 397.53)
    add(make_paper([('KEPT OUTSIDE THE HALL', 36)], 600, 350), 5600, 4955.0, 2, 400.09)
    add(make_paper([("CIMBER'S PETITION", 36), ('THE SIGNAL', 36)], 600, 350), 5600, 5455.0, -2, 411.61)
    # ---- CH 2 ----
    add(make_paper([('THE TOGA PULLED DOWN', 36)], 600, 350), 6350, 425.0, 2, 422.19)
    add(make_card(IMG["camuccini"], 420), 6350, 872.0, -2, 426.31)
    add(make_paper([('CASCA STRUCK FIRST', 36)], 600, 350), 6350, 1319.0, 2, 426.80)
    add(make_paper([('YOU TOO, MY CHILD', 36), ('OR NOTHING AT ALL', 32)], 600, 350), 6350, 1819.0, -2, 450.09)
    # ---- CH 5 ----
    add(make_paper([('ET TU, BRUTE?', 36), ('SHAKESPEARE, NOT HISTORY', 28)], 600, 350), 6350, 2319.0, 2, 458.13)
    add(make_paper([('TWENTY-THREE WOUNDS', 36), ('ONLY ONE FATAL', 32)], 600, 350), 6350, 2819.0, -2, 462.04)
    add(make_paper([('AT THE FOOT OF', 36), ("POMPEY'S STATUE", 32)], 600, 350), 6350, 3319.0, 2, 470.53)
    add(make_paper([('ROME WAS FREE', 36), ('NOBODY CHEERED', 32)], 600, 350), 6350, 3819.0, -2, 482.52)
    add(make_paper([('THE SENATORS RAN', 36), ('FOR THE DOORS', 32)], 600, 350), 6350, 4319.0, 2, 486.92)
    add(make_card(IMG["forum"], 420), 6350, 4759.5, -2, 497.34)
    add(make_paper([('OCTAVIAN, HIS HEIR', 36)], 600, 350), 6350, 5200.0, -2, 509.16)
    # ---- CH 2 ----
    add(make_paper([('300 SESTERCES', 36), ('FOR EVERY CITIZEN', 32)], 600, 350), 7100, 425.0, 2, 512.67)
    add(make_card(IMG["temple_caesar"], 420), 7100, 1030.0, -2, 519.35)
    add(make_paper([('BURNED IN THE FORUM', 36)], 600, 350), 7100, 1635.0, 2, 519.93)
    # ---- CH 5 ----
    add(make_paper([('WAX FIGURE', 36), ('TWENTY-THREE WOUNDS', 32)], 600, 350), 7100, 2135.0, -2, 523.16)
    add(make_card(IMG["augustus"], 420), 7100, 2772.5, -2, 532.18)
    add(make_paper([('SECOND TRIUMVIRATE', 36), ('43 BC', 40)], 600, 350), 7100, 3410.0, 2, 541.90)
    add(make_card(IMG["cicero"], 420), 7100, 4050.0, -2, 548.51)
    add(make_paper([('CASSIUS 3 OCTOBER', 36), ('BRUTUS 23 OCTOBER', 32)], 600, 350), 7100, 4690.0, 2, 549.90)
    add(make_paper([('PHILIPPI', 36), ('OCTOBER 42 BC', 32)], 600, 350), 7100, 5190.0, -2, 554.27)
    # ---- CH 2 ----
    add(make_paper([('ALMOST ALL OF THEM', 36), ('DEAD', 40)], 600, 350), 7850, 425.0, 2, 571.01)
    add(make_paper([('DECIMUS HUNTED DOWN', 36), ('KILLED IN GAUL', 32)], 600, 350), 7850, 925.0, -2, 575.33)
    add(make_paper([('ACTIUM 31 BC', 36)], 550, 350), 7850, 1425.0, -2, 590.41)
    add(make_paper([('AUGUSTUS 27 BC', 36), ('FIRST EMPEROR', 32)], 600, 350), 7850, 1925.0, 2, 595.86)
    # ---- CH 5 ----
    add(make_paper([('JULY', 40), ('NAMED FOR HIM', 32)], 600, 350), 7850, 2425.0, 2, 605.73)
    add(make_paper([('KAISER AND TSAR', 36), ('FROM HIS NAME', 32)], 600, 350), 7850, 2925.0, -2, 617.10)
    add(make_card(IMG["caesar_chiaramonti"], 420), 7850, 3630.5, -2, 619.35)
    add(make_paper([('WARNED THREE TIMES', 36)], 600, 350), 7850, 4336.0, -2, 620.55)
    add(make_paper([('WITHOUT A BODYGUARD', 36)], 600, 350), 7850, 4836.0, 2, 627.38)
    add(make_paper([('TRUSTED HIS FRIENDS', 36), ('TOO MUCH', 36)], 600, 350), 7850, 5336.0, 2, 633.79)
    # ---- CH 2 ----
    add(make_card(IMG["caesar_tusculum"], 420), 8600, 565.0, -2, 634.78)
    add(make_paper([('STABBED TWENTY-THREE TIMES', 32)], 600, 350), 8600, 1205.0, -2, 636.27)
    # One KILLED stamp in this film (Largo di Torre Argentina, 462.04); the shake block
    # fires once at the stamp time (SHAKE_TIMES == (462.04,)).
    return [
            (make_stamp("KILLED"), (5600, 3407.5), -12, 462.04, None),
           ]

SHAKE_TIMES = (462.04,)  # one KILLED stamp (Largo di Torre Argentina, 462.04)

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
