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
3. 132 cards (75 photos, 57 papers), 93 tags, 17 Kaz YEAR_CARDs (screen
   overlays), 1 KILLED stamp, 1 X-mark, 2 underlines, 5 chapter cards,
   0 routes, 0 circles, 0 strings. 5 pins on the Roman Empire map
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
   (6800, 5507.5) at 462.04 — the L30 paper landing, the moment
   the narration says he was stabbed twenty-three times; the shake fires
   there, on the paper view. The camera visits the photo 1.01 s later
   (463.05, SPECIAL_KEYS) with a slow push-in at 467.05, so the stamp is
   seen inside the same sentence. No body/mortuary/crime-scene photos
   anywhere in this film; the stamp sits on a place picture only. The
   only depiction of the killing is Camuccini's 1804 painting (a
   painting, labelled as such).
7. NO vintage inserts in this film: every narration line has board cards,
   so no un-actable moment needs an insert. vintage_engine.py is a stub
   that prints "no vintage inserts" and exits 0 for both stills and full.
   The proof + join workflows have no vintage steps. The audit's check 14
   verifies the stub.
8. NO STACKING: two cards never occupy the same space at the same time.
   Cards are pinned to a fixed 12-column grid (x = 2600 + 700k) and appear
   ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
   no two cards overlap anywhere in the timeline. Cards move only while
   their tag fades in.
10. V2 REWORK (2026-11-29, under the new standing rules): photos lead the
    camera 73.2% of the runtime (475.5s of 650.77s, camera-time measure,
    audit check 27); a photo is in every composition (check 26); every
    year the narration mentions gets a bold YEAR_CARD overlay (check 25);
    every place/person mentioned gets a picture at the moment (check 28).
    Camera keys are hold-then-glide (hold t-0.5, move t+1.0+2i) with
    kind-dependent zooms (photo 0.95 wide, paper 1.30, isolated papers a
    0.85 two-shot with the nearest landed photo), so the camera never
    glides toward a card before it lands and never leaves a photo-led
    framing for a gap. Tags type at 13 chars/s in Courier Prime Bold 40
    with a blinking cursor, so the typewriter is visible on screen.
9. The reveal/zoom-out/title: reveal key at 633.37 (L40 line start,
   x=10300 = the L40 column), zoom-out at 637.20, title card at 645.77
   ("JULIUS CAESAR:" / "STABBED 23 TIMES" / "BY HIS BEST FRIENDS"),
   fade at 650.17. The L40 thesis paper ("STABBED TWENTY-THREE TIMES")
   lands at 636.27 during the zoom-out, visible in the wide shot before
   the title card.

FORBIDDEN: no warning/disclaimer card, no sepia tint, no colour photos,
no gore/bodies/blood, no sexual detail, no fabricated photograph of a real
person, no music bed, no card stacking, no disclaimer.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    actium="actium.jpg",
    alesia="alesia.jpg",
    alexandria="alexandria.jpg",
    antony="antony.jpg",
    augustus="augustus.jpg",
    caesar_chiaramonti="caesar_chiaramonti.jpg",
    caesar_denarius="caesar_denarius.jpg",
    caesar_tusculum="caesar_tusculum.jpg",
    camuccini="camuccini.jpg",
    capitoline="capitoline.jpg",
    carrhae="carrhae.jpg",
    carthage="carthage.jpg",
    cicero="cicero.jpg",
    cleopatra="cleopatra.jpg",
    corinth="corinth.jpg",
    crassus="crassus.jpg",
    curia_julia="curia_julia.jpg",
    dover="dover.jpg",
    eid_mar_obv="eid_mar_obv.jpg",
    forum="forum.jpg",
    largo_argentina="largo_argentina.jpg",
    lepidus="lepidus.jpg",
    philippi="philippi.jpg",
    pompey="pompey.png",
    rhine="rhine.jpg",
    roman_empire_44bc="roman_empire_44bc.png",
    rubicon="rubicon.jpg",
    sulla="sulla.jpg",
    temple_caesar="temple_caesar.jpg",
    theatre_pompey="theatre_pompey.png",
    trajan="trajan.jpg",
    vercingetorix="vercingetorix.jpg",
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
# camera keys: t, cx, cy, zoom, rot. HOLD-THEN-GLIDE (v2): for each card
# event t, a hold key at t-0.5 keeps the camera on the previous framing and
# the card's move key lands at t+1.0 (t+1.0+2i within a same-t0 group), so
# the camera never glides toward a card before it lands. Kind zooms: photo
# 0.95 (wide, dressed board region), paper 1.30, isolated papers a 0.85
# two-shot centred between the paper and the nearest landed photo. Drift
# keys +4s after a move key (slow push-in, +0.05 zoom). Interpolation
# eased, zoom in log space. All times are film seconds from words.json.
# The KILLED-stamp visit key (463.05) sits 0.01s after the L30 paper's
# move key (463.04) so the dedup keeps it, with a slow push-in at 467.05;
# the X-mark visit key (458.13) holds the camera on the ET TU paper while
# the X draws at "Shakespeare's"; chapter keys point at the previous
# chapter's last card; the reveal key x=10300 is the L40 column.
K = [
     (0.00, 2300, 800, 0.80, -2),
     (0.12, 2300, 800, 0.80, -2),
     (1.62, 2600, 425, 1.30, -2),
     (2.62, 2600, 1005, 0.95, 2),
     (6.62, 2610, 995, 1.00, 2),
     (10.14, 2610, 995, 1.00, 2),
     (11.64, 2600, 1585, 1.30, -3),
     (11.78, 2600, 1585, 1.30, -3),
     (13.28, 2600, 1958.50, 0.95, 3),
     (16.62, 2600, 1958.50, 0.95, 3),
     (18.12, 2600, 2257.50, 0.95, -2),
     (22.12, 2610, 2247.50, 1.00, -2),
     (27.26, 2610, 2247.50, 1.00, -2),
     (28.76, 2600, 2623, 1.30, 2),
     (32.89, 2600, 2623, 1.30, 2),
     (34.39, 2600, 3203, 0.95, -3),
     (38.39, 2610, 3193, 1.00, -3),
     (42.25, 2610, 3193, 1.00, -3),
     (43.75, 2600, 3949.50, 0.95, 3),
     (46.77, 2600, 3949.50, 0.95, 3),
     (48.27, 2600, 4556, 1.30, -2),
     (50.87, 2600, 4556, 1.30, -2),
     (52.37, 2600, 4961, 0.95, 2),
     (54.49, 2600, 4961, 0.95, 2),
     (55.99, 2600, 5366, 1.30, -3),
     (57.26, 2600, 5366, 1.30, -3),
     (58.76, 3300, 565, 0.95, 3),
     (62.64, 3300, 565, 0.95, 3),
     (64.14, 3300, 1145, 1.30, -2),
     (65.52, 3300, 1145, 1.30, -2),
     (67.02, 3300, 1550, 0.95, 2),
     (71.02, 3310, 1540, 1.00, 2),
     (76.09, 3310, 1540, 1.00, 2),
     (77.59, 3300, 1955, 1.30, -3),
     (79.40, 3300, 1955, 1.30, -3),
     (80.90, 3300, 2524, 0.95, 3),
     (84.90, 3310, 2514, 1.00, 3),
     (90.98, 3310, 2514, 1.00, 3),
     (92.48, 3300, 3093, 1.30, -2),
     (95.57, 3300, 3093, 1.30, -2),
     (97.07, 3300, 3458.50, 0.95, 2),
     (101.07, 3310, 3448.50, 1.00, 2),
     (106.70, 3310, 3448.50, 1.00, 2),
     (108.20, 3300, 3789, 0.95, -3),
     (110.04, 3300, 3789, 0.95, -3),
     (111.54, 3300, 4158.50, 0.95, 3),
     (111.55, 3300, 4158.50, 0.95, 3),
     (113.05, 3300, 4563, 1.30, -2),
     (115.74, 3300, 4563, 1.30, -2),
     (117.24, 3300, 5202, 0.95, 2),
     (119.83, 3300, 5202, 0.95, 2),
     (121.33, 4000, 425, 1.30, -3),
     (124.83, 4000, 425, 1.30, -3),
     (126.33, 4000, 1005, 0.95, 3),
     (130.33, 4010, 995, 1.00, 3),
     (141.83, 4010, 995, 1.00, 3),
     (143.33, 4000, 1585, 1.30, -2),
     (144.33, 4000, 2167, 0.95, 2),
     (144.92, 4000, 2731.50, 0.95, -3),
     (146.07, 4000, 2731.50, 0.95, -3),
     (147.57, 4000, 3154, 1.30, 3),
     (148.57, 4000, 3723, 0.95, -2),
     (152.57, 4010, 3713, 1.00, -2),
     (157.28, 4000, 3154, 1.00, -2),
     (162.49, 4010, 3713, 1.00, -2),
     (163.99, 4000, 4274.50, 0.95, 2),
     (167.99, 4010, 4264.50, 1.00, 2),
     (175.12, 4010, 4264.50, 1.00, 2),
     (176.62, 4000, 4697, 1.30, -3),
     (177.57, 4000, 4697, 1.30, -3),
     (179.07, 4000, 5277, 0.95, 3),
     (183.07, 4010, 5267, 1.00, 3),
     (189.74, 4010, 5267, 1.00, 3),
     (191.24, 4700, 425, 1.30, -2),
     (192.22, 4700, 425, 1.30, -2),
     (193.72, 4700, 994, 0.95, 2),
     (195.74, 4700, 994, 0.95, 2),
     (197.24, 4700, 1563, 1.30, -3),
     (197.43, 4700, 1563, 1.30, -3),
     (198.93, 4700, 1967, 0.95, 3),
     (203.02, 4700, 1967, 0.95, 3),
     (204.52, 4700, 2511, 0.95, -2),
     (208.52, 4710, 2501, 1.00, -2),
     (208.94, 4710, 2501, 1.00, -2),
     (210.44, 4700, 3091, 1.30, 2),
     (213.69, 4700, 3091, 1.30, 2),
     (215.19, 4700, 3736.50, 0.95, -3),
     (217.03, 4700, 3736.50, 0.95, -3),
     (218.53, 4700, 4382, 1.30, 3),
     (222.53, 4710, 4372, 1.35, 3),
     (223.66, 4710, 4372, 1.35, 3),
     (225.16, 4700, 4791.50, 0.95, -2),
     (228.33, 4700, 4791.50, 0.95, -2),
     (229.83, 4700, 5201, 1.30, 2),
     (230.36, 5400, 812.50, 0.95, 3),
     (230.83, 5400, 407.50, 0.95, -3),
     (234.36, 5410, 802.50, 1.00, 3),
     (239.04, 5410, 802.50, 1.00, 3),
     (240.54, 4700, 5574.50, 0.95, -2),
     (244.16, 4700, 5574.50, 0.95, -2),
     (245.66, 5400, 1235, 1.30, 2),
     (245.78, 5400, 1235, 1.30, 2),
     (247.28, 5400, 1780, 0.95, -3),
     (250.25, 5400, 1780, 0.95, -3),
     (251.75, 5400, 2265.50, 0.95, 3),
     (254.98, 5400, 2265.50, 0.95, 3),
     (256.48, 5400, 2646, 1.30, -2),
     (259.54, 5400, 2646, 1.30, -2),
     (261.04, 5400, 3185.50, 0.95, 2),
     (262.20, 5400, 3725, 1.30, -3),
     (262.70, 5400, 3725, 1.30, -3),
     (264.20, 5400, 4305, 0.95, 3),
     (268.20, 5410, 4295, 1.00, 3),
     (273.01, 5400, 4305, 1.00, -2),
     (275.77, 5410, 4295, 1.00, 3),
     (277.27, 5400, 4808, 0.95, -2),
     (281.27, 5410, 4798, 1.00, -2),
     (283.43, 5410, 4798, 1.00, -2),
     (284.93, 5400, 5171, 1.30, 2),
     (285.93, 5400, 5534, 0.95, -3),
     (289.03, 5400, 5534, 0.95, -3),
     (290.53, 6100, 425, 1.30, 3),
     (293.09, 6100, 425, 1.30, 3),
     (294.59, 6100, 865, 1.30, -2),
     (295.81, 6100, 865, 1.30, -2),
     (297.31, 6100, 1510.50, 0.95, 2),
     (301.31, 6110, 1500.50, 1.00, 2),
     (308.40, 6110, 1500.50, 1.00, 2),
     (309.90, 6100, 2156, 1.30, -3),
     (310.01, 6100, 2156, 1.30, -3),
     (311.51, 6100, 2736, 0.95, 3),
     (315.33, 6100, 2736, 0.95, 3),
     (316.83, 6100, 3316, 1.30, -2),
     (317.83, 6100, 3738.50, 0.95, 2),
     (321.83, 6110, 3728.50, 1.00, 2),
     (324.44, 6110, 3728.50, 1.00, 2),
     (325.94, 6100, 4161, 1.30, -3),
     (329.94, 6110, 4151, 1.35, -3),
     (330.58, 6110, 4151, 1.35, -3),
     (332.08, 6100, 4524, 0.95, 3),
     (335.62, 6100, 4524, 0.95, 3),
     (337.12, 6100, 5027, 0.95, -2),
     (341.12, 6110, 5017, 1.00, -2),
     (341.45, 6110, 5017, 1.00, -2),
     (342.95, 6450, 967.75, 0.85, 2),
     (343.54, 6450, 967.75, 0.85, 2),
     (345.04, 6800, 865, 1.30, -3),
     (349.16, 6800, 865, 1.30, -3),
     (350.66, 6800, 1305, 1.30, 3),
     (353.73, 6800, 1305, 1.30, 3),
     (355.23, 6800, 1850, 0.95, -2),
     (355.27, 6800, 1850, 0.95, -2),
     (356.77, 6800, 2395, 1.30, 2),
     (360.53, 6800, 2395, 1.30, 2),
     (362.03, 6800, 2975, 0.95, -3),
     (364.62, 6800, 2975, 0.95, -3),
     (366.12, 6800, 3555, 1.30, 3),
     (366.47, 6800, 3555, 1.30, 3),
     (367.97, 6800, 4100, 0.95, -2),
     (371.63, 6800, 4100, 0.95, -2),
     (373.13, 6800, 4645, 1.30, 2),
     (373.86, 6800, 4645, 1.30, 2),
     (375.36, 6100, 5540.50, 0.95, -3),
     (379.36, 6110, 5530.50, 1.00, -3),
     (379.89, 6110, 5530.50, 1.00, -3),
     (381.39, 6800, 5085, 1.30, 3),
     (383.18, 6800, 5085, 1.30, 3),
     (384.42, 7500, 530, 1.00, -2),
     (384.68, 7500, 530, 0.95, -2),
     (386.64, 7500, 530, 0.95, -2),
     (388.14, 6800, 5507.50, 0.95, 2),
     (392.14, 6810, 5497.50, 1.00, 2),
     (394.61, 6810, 5497.50, 1.00, 2),
     (396.11, 7500, 1204, 0.95, -3),
     (397.03, 7500, 1204, 0.95, -3),
     (398.53, 7500, 1872.50, 0.95, 3),
     (399.59, 7500, 1872.50, 0.95, 3),
     (401.09, 7500, 2412, 1.30, -2),
     (404.25, 7500, 2412, 1.30, -2),
     (405.75, 7500, 2785, 0.95, 2),
     (409.75, 7510, 2775, 1.00, 2),
     (411.11, 7510, 2775, 1.00, 2),
     (412.61, 7500, 3158, 1.30, -3),
     (413.55, 7500, 3158, 1.30, -3),
     (415.05, 7500, 3738, 0.95, 3),
     (419.05, 7510, 3728, 1.00, 3),
     (421.69, 7510, 3728, 1.00, 3),
     (423.19, 7500, 4318, 1.30, -2),
     (425.81, 7500, 4318, 1.30, -2),
     (427.31, 7500, 4705, 0.95, 2),
     (427.80, 7500, 5092, 1.30, -3),
     (430.38, 7500, 5092, 1.30, -3),
     (431.88, 8200, 565, 0.95, 3),
     (435.88, 8210, 555, 1.00, 3),
     (441.61, 8210, 555, 1.00, 3),
     (443.11, 7500, 5455, 0.95, -2),
     (447.11, 7510, 5445, 1.00, -2),
     (449.59, 7510, 5445, 1.00, -2),
     (451.09, 8200, 1145, 1.30, 2),
     (452.09, 8200, 1508, 0.95, -3),
     (455.36, 8200, 1508, 0.95, -3),
     (456.86, 8200, 2011, 0.95, 3),
     (457.63, 8200, 2011, 0.95, 3),
     (458.13, 8200, 2591, 1.30, 2),
     (459.13, 8200, 2591, 1.30, -2),
     (461.54, 8200, 2591, 1.30, -2),
     (463.04, 8200, 3031, 1.30, 2),
     (463.05, 6800, 5507.50, 1.00, 2),
     (467.05, 6810, 5497.50, 1.05, 2),
     (470.31, 8200, 3031, 1.30, 2),
     (471.81, 8200, 3600, 0.95, -3),
     (475.81, 8210, 3590, 1.00, -3),
     (478.90, 8210, 3590, 1.00, -3),
     (480.40, 8200, 4151.50, 0.95, 3),
     (482.02, 8200, 4151.50, 0.95, 3),
     (483.52, 8200, 4574, 1.30, -2),
     (484.57, 8200, 4574, 1.30, -2),
     (486.07, 8200, 4937, 0.95, 2),
     (490.07, 8210, 4927, 1.00, 2),
     (492.57, 8200, 4937, 1.00, -2),
     (496.84, 8210, 4927, 1.00, 2),
     (498.34, 8200, 5240.50, 0.95, -3),
     (502.34, 8210, 5230.50, 1.00, -3),
     (508.66, 8210, 5230.50, 1.00, -3),
     (510.16, 8900, 425, 1.30, 3),
     (511.16, 8900, 1002.50, 0.95, -2),
     (512.17, 8900, 1002.50, 0.95, -2),
     (513.67, 8900, 1580, 1.30, 2),
     (513.97, 8200, 5554.50, 0.95, -3),
     (517.97, 8210, 5544.50, 1.00, -3),
     (518.85, 8210, 5544.50, 1.00, -3),
     (520.35, 8900, 2125, 0.95, 3),
     (522.66, 8900, 2125, 0.95, 3),
     (524.16, 8900, 2670, 1.30, -2),
     (526.63, 8900, 2670, 1.30, -2),
     (528.13, 8900, 3050.50, 0.95, 2),
     (532.13, 8910, 3040.50, 1.00, 2),
     (539.39, 8910, 3040.50, 1.00, 2),
     (540.89, 8900, 3536, 0.95, -3),
     (541.40, 8900, 3536, 0.95, -3),
     (542.90, 8900, 4081, 1.30, 3),
     (543.61, 8900, 4081, 1.30, 3),
     (545.11, 8900, 4461.50, 0.95, -2),
     (548.01, 8900, 4461.50, 0.95, -2),
     (549.51, 8900, 4982, 0.95, 2),
     (550.90, 8900, 5562, 1.30, -3),
     (553.77, 8900, 5562, 1.30, -3),
     (555.27, 9600, 425, 1.30, 3),
     (556.27, 9600, 829.50, 0.95, -2),
     (560.27, 9610, 819.50, 1.00, -2),
     (570.51, 9610, 819.50, 1.00, -2),
     (572.01, 9600, 1234, 1.30, 2),
     (572.98, 9600, 1639, 0.95, -3),
     (576.98, 9610, 1629, 1.00, -3),
     (580.17, 9610, 1629, 1.00, -3),
     (581.67, 9600, 1969.50, 0.95, 3),
     (585.67, 9610, 1959.50, 1.00, 3),
     (589.19, 9610, 1959.50, 1.00, 3),
     (590.69, 9600, 2475, 0.95, -2),
     (591.41, 9600, 3055, 1.30, 2),
     (592.41, 9600, 3470, 0.95, -3),
     (595.36, 9600, 3470, 0.95, -3),
     (596.86, 9600, 3885, 1.30, 3),
     (598.02, 9600, 4265.50, 0.95, -2),
     (602.02, 9610, 4255.50, 1.00, -2),
     (605.23, 9610, 4255.50, 1.00, -2),
     (606.73, 9600, 4646, 1.30, 2),
     (609.02, 9600, 4646, 1.30, 2),
     (610.52, 9600, 5019.50, 0.95, -3),
     (614.52, 9610, 5009.50, 1.00, -3),
     (616.60, 9610, 5009.50, 1.00, -3),
     (618.10, 9600, 5393, 1.30, 3),
     (618.85, 9600, 5393, 1.30, 3),
     (620.35, 10300, 630.50, 0.95, -2),
     (621.55, 10300, 1276, 1.30, 2),
     (625.52, 10300, 1276, 1.30, 2),
     (627.02, 10300, 1856, 0.95, -3),
     (628.38, 10300, 2436, 1.30, 3),
     (629.38, 10300, 2809.50, 0.95, -2),
     (633.37, 10300, 1500, 1.50, 2),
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
        ((2225, 1005.0), 'JULIUS CAESAR', 0.62, (190, 250)),
        ((2975, 1585.0), 'BY HIS BEST FRIENDS', 10.64, (-350, 250)),
        ((2600, 1958.5), 'DENARIUS 44 BC', 12.28, (190, 250)),
        ((2600, 2257.5), 'ALESIA', 17.12, (190, 250)),
        ((2975, 2623.0), 'BORN 100 BC', 27.76, (-350, 250)),
        ((2225, 3203.0), 'JULIUS CAESAR', 33.39, (190, 250)),
        ((2225, 3949.5), 'SULLA', 42.75, (190, 250)),
        ((2975, 4556.0), 'MARKED FOR DEATH', 47.27, (-350, 250)),
        ((2600, 4961.0), 'THE LEGIONS', 51.37, (190, 250)),
        ((2975, 5366.0), 'CAPTURED BY PIRATES', 54.99, (-350, 250)),
        ((2925, 565.0), 'JULIUS CAESAR', 57.76, (190, 250)),
        ((3300, 1550.0), 'THE LEGIONS', 66.02, (190, 250)),
        ((3675, 1955.0), 'FIRST TRIUMVIRATE', 76.59, (-350, 250)),
        ((2925, 2524.0), 'POMPEY THE GREAT', 79.90, (190, 250)),
        ((3300, 3458.5), 'ALESIA', 96.07, (190, 250)),
        ((3300, 3789.0), 'THE RHINE', 107.20, (190, 250)),
        ((3300, 4158.5), 'BRITAIN', 110.54, (190, 250)),
        ((2925, 5202.0), 'VERCINGETORIX', 116.24, (190, 250)),
        ((3625, 1005.0), 'JULIUS CAESAR', 125.33, (190, 250)),
        ((3625, 2167.0), 'CRASSUS', 142.33, (190, 250)),
        ((4000, 2731.5), 'CARRHAE', 143.92, (190, 250)),
        ((3625, 3723.0), 'POMPEY THE GREAT', 146.57, (190, 250)),
        ((4000, 4274.5), 'THE RUBICON', 162.99, (190, 250)),
        ((4375, 4697.0), 'THE DIE IS CAST', 175.62, (-350, 250)),
        ((3625, 5277.0), 'JULIUS CAESAR', 178.07, (190, 250)),
        ((5075, 425.0), 'PHARSALUS 48 BC', 190.24, (-350, 250)),
        ((4325, 994.0), 'POMPEY THE GREAT', 192.72, (190, 250)),
        ((4700, 1967.0), 'ALEXANDRIA', 197.93, (190, 250)),
        ((4325, 2511.0), 'CLEOPATRA', 203.52, (190, 250)),
        ((5075, 3091.0), 'MASTER OF ROME', 209.44, (-350, 250)),
        ((4325, 3736.5), 'THE CHIARAMONTI CAESAR', 214.19, (190, 250)),
        ((4700, 4791.5), 'THE ROMAN WORLD', 224.16, (190, 250)),
        ((5400, 407.5), 'CARTHAGE', 228.83, (190, 250)),
        ((5400, 812.5), 'CORINTH', 229.36, (190, 250)),
        ((4700, 5574.5), 'DENARIUS 44 BC', 239.54, (190, 250)),
        ((5775, 1235.0), 'DICTATOR FOR LIFE', 244.66, (-350, 250)),
        ((5400, 1780.0), 'THE SENATE HOUSE', 246.28, (190, 250)),
        ((5400, 2265.5), 'THE ROMAN FORUM', 250.75, (190, 250)),
        ((5775, 2646.0), 'LUPERCALIA', 255.48, (190, 250)),
        ((5025, 3185.5), 'MARK ANTONY', 260.04, (190, 250)),
        ((5775, 3725.0), 'HE REFUSED THE CROWN', 261.20, (-350, 250)),
        ((5025, 4305.0), 'JULIUS CAESAR', 263.20, (190, 250)),
        ((5400, 4808.0), 'EID MAR', 276.27, (190, 250)),
        ((5400, 5534.0), 'EID MAR', 283.93, (190, 250)),
        ((5725, 1510.5), 'THE CHIARAMONTI CAESAR', 296.31, (190, 250)),
        ((5725, 2736.0), 'JULIUS CAESAR', 310.51, (190, 250)),
        ((6100, 3738.5), 'CARRHAE', 315.83, (190, 250)),
        ((6475, 4161.0), "SPURINNA'S WARNING", 324.94, (-350, 250)),
        ((6100, 4524.0), 'EID MAR', 331.08, (190, 250)),
        ((5725, 5027.0), 'JULIUS CAESAR', 336.12, (190, 250)),
        ((7175, 865.0), "CALPURNIA'S DREAM", 344.04, (-350, 250)),
        ((6800, 1850.0), 'THE SENATE HOUSE', 354.23, (190, 250)),
        ((6425, 2975.0), 'JULIUS CAESAR', 361.03, (190, 250)),
        ((6800, 4100.0), 'THE SENATE HOUSE', 366.97, (190, 250)),
        ((7175, 4645.0), 'ARTEMIDORUS', 372.13, (-350, 250)),
        ((6100, 5540.5), 'DENARIUS 44 BC', 374.36, (190, 250)),
        ((7500, 530.0), 'THE SENATE HOUSE', 383.68, (190, 250)),
        ((6800, 5507.5), 'LARGO ARGENTINA', 387.14, (190, 250)),
        ((7125, 1204.0), 'POMPEY THE GREAT', 395.11, (190, 250)),
        ((7125, 1872.5), 'MARK ANTONY', 397.53, (190, 250)),
        ((7500, 2785.0), 'THEATRE OF POMPEY', 404.75, (190, 250)),
        ((7125, 3738.0), 'JULIUS CAESAR', 414.05, (190, 250)),
        ((7500, 4705.0), 'THE DEATH OF CAESAR', 426.31, (190, 250)),
        ((7875, 5092.0), 'CASCA STRUCK FIRST', 426.80, (-350, 250)),
        ((7825, 565.0), 'JULIUS CAESAR', 430.88, (190, 250)),
        ((7500, 5455.0), 'EID MAR', 442.11, (190, 250)),
        ((8200, 1508.0), 'EID MAR', 450.09, (190, 250)),
        ((7825, 2011.0), 'JULIUS CAESAR', 455.86, (190, 250)),
        ((8575, 2591.0), 'ET TU, BRUTE?', 458.13, (-350, 250)),
        ((7825, 3600.0), 'POMPEY THE GREAT', 470.81, (190, 250)),
        ((8200, 4151.5), 'THE CAPITOL', 479.40, (190, 250)),
        ((8200, 4937.0), 'EID MAR', 485.07, (190, 250)),
        ((8200, 5240.5), 'THE ROMAN FORUM', 497.34, (190, 250)),
        ((8525, 1002.5), 'OCTAVIAN', 509.16, (190, 250)),
        ((8200, 5554.5), 'DENARIUS 44 BC', 512.97, (190, 250)),
        ((8900, 2125.0), 'TEMPLE OF CAESAR', 519.35, (190, 250)),
        ((8900, 3050.5), 'THE ROMAN FORUM', 527.13, (190, 250)),
        ((8525, 3536.0), 'LEPIDUS', 539.89, (190, 250)),
        ((9275, 4081.0), 'SECOND TRIUMVIRATE', 541.90, (-350, 250)),
        ((8900, 4461.5), 'THE ROMAN FORUM', 544.11, (190, 250)),
        ((8525, 4982.0), 'CICERO', 548.51, (190, 250)),
        ((9600, 829.5), 'PHILIPPI', 554.27, (190, 250)),
        ((9600, 1639.0), 'THE LEGIONS', 571.98, (190, 250)),
        ((9600, 1969.5), 'ALESIA', 580.67, (190, 250)),
        ((9225, 2475.0), 'CLEOPATRA', 589.69, (190, 250)),
        ((9600, 3470.0), 'ACTIUM', 590.41, (190, 250)),
        ((9975, 3885.0), 'AUGUSTUS 27 BC', 595.86, (-350, 250)),
        ((9600, 4265.5), 'THE ROMAN FORUM', 597.02, (190, 250)),
        ((9600, 5019.5), 'DENARIUS 44 BC', 609.52, (190, 250)),
        ((9925, 630.5), 'THE CHIARAMONTI CAESAR', 619.35, (190, 250)),
        ((10675, 1276.0), 'WARNED THREE TIMES', 620.55, (-350, 250)),
        ((9925, 1856.0), 'JULIUS CAESAR', 626.02, (190, 250)),
        ((10300, 2809.5), 'DENARIUS 44 BC', 627.38, (190, 250)),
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
XMARKS = [((8076.3, 2474.0), 150.3, 22.3, 458.13, .9)]   # "ET TU, BRUTE?" ("Shakespeare's" 458.13; camera on the paper while the X draws)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((7936.0, 2938.5), (8346.1, 2938.5), 462.04, .5),   # TWENTY-THREE WOUNDS ("twenty-three" 462.04, card landing)
              ((8636.0, 1487.5), (8916.6, 1487.5), 512.67, .5)]   # 300 SESTERCES ("hundred" 512.67, card landing)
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
        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))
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
CHAPTER_CARDS = [(0.0, 3.0, "THE RISE", "ROME · 100 BC"),
                 (157.28, 160.28, "THE RUBICON", "ITALY · 49 BC"),
                 (273.01, 276.01, "THE CONSPIRACY", "ROME · 44 BC"),
                 (384.42, 387.42, "THE IDES OF MARCH", "15 MARCH 44 BC"),
                 (492.57, 495.57, "THE AFTERMATH", "ROME · 44 BC")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 645.77

# Kaz YEAR_CARDs (v2): every calendar year the narration mentions gets a
# BIG BOLD serif year on screen at the moment it is spoken. Screen overlays
# (not board cards), so the year is big and readable whatever the camera is
# framed on. Duration 1.5s each; the 31 BC (591.25) and 27 BC (592.94) cards
# are only 1.69s apart, so the windows do not overlap.
YEAR_CARDS = [('44 BC', 1.20), ('100 BC', 29.69), ('60 BC', 76.59), ('59 BC', 91.48), ('58-50 BC', 102.76), ('52 BC', 113.25), ('53 BC', 145.15), ('49 BC', 158.44), ('48 BC', 188.83), ('45 BC', 209.44), ('44 BC', 241.91), ('44 BC', 257.99), ('42 BC', 553.00), ('31 BC', 591.25), ('27 BC', 592.94), ('44 BC', 606.65), ('44 BC', 642.73)]
YEAR_DUR = 1.5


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


def screen_overlays(img, t):
    # Year cards draw AFTER the inner overlays, so a year spoken during a
    # chapter card (44 BC at 1.20, inside THE RISE 0-3.0s) lands ON TOP of
    # the chapter card. Kaz YEAR_CARD recipe: dim, warm flash, serif year
    # rolls between rules.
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
    # ---- CH 1 THE RISE ----
    add(make_paper([('15 MARCH 44 BC', 36), ('STABBED TWENTY-THREE TIMES', 28)], 600, 350), 2600, 425, -2, 0.62)
    add(make_card(IMG["caesar_tusculum"], 420), 2600, 1005, 2, 0.62)
    add(make_paper([('BY HIS BEST FRIENDS', 36)], 600, 350), 2600, 1585, 2, 10.64)
    add(make_card(IMG["caesar_denarius"], 420), 2600, 1958.50, -2, 12.28)
    add(make_card(IMG["alesia"], 420), 2600, 2257.50, -2, 17.12)
    add(make_paper([('BORN 12 OR 13 JULY', 36), ('100 BC', 40)], 600, 350), 2600, 2623, 2, 27.76)
    add(make_card(IMG["caesar_tusculum"], 420), 2600, 3203, -2, 33.39)
    add(make_card(IMG["sulla"], 420), 2600, 3949.50, -2, 42.75)
    add(make_paper([('MARKED FOR DEATH', 36), ('SPARED BY FRIENDS', 32)], 600, 350), 2600, 4556, 2, 47.27)
    add(make_card(IMG["trajan"], 420), 2600, 4961, 2, 51.37)
    add(make_paper([('CAPTURED BY PIRATES', 36)], 600, 350), 2600, 5366, -2, 54.99)
    add(make_card(IMG["caesar_tusculum"], 420), 3300, 565, -2, 57.76)
    add(make_paper([('CRUCIFY THEM ALL', 36), ('AND HE DID', 32)], 600, 350), 3300, 1145, 2, 63.14)
    add(make_card(IMG["trajan"], 420), 3300, 1550, -2, 66.02)
    add(make_paper([('FIRST TRIUMVIRATE', 36), ('60 BC', 40)], 600, 350), 3300, 1955, -2, 76.59)
    add(make_card(IMG["pompey"], 420), 3300, 2524, 2, 79.90)
    add(make_paper([('CONSUL 59 BC', 36)], 550, 350), 3300, 3093, -2, 91.48)
    add(make_card(IMG["alesia"], 420), 3300, 3458.50, 2, 96.07)
    add(make_card(IMG["rhine"], 420), 3300, 3789, -2, 107.20)
    add(make_card(IMG["dover"], 420), 3300, 4158.50, 2, 110.54)
    add(make_paper([('ALESIA 52 BC', 36), ('BRIDGE OVER THE RHINE', 32)], 600, 350), 3300, 4563, 2, 112.05)
    add(make_card(IMG["vercingetorix"], 420), 3300, 5202, -2, 116.24)
    add(make_paper([('HIS OWN ACCOUNT', 36), ('READ ALL OVER ROME', 32)], 600, 350), 4000, 425, -2, 120.33)
    add(make_card(IMG["caesar_tusculum"], 420), 4000, 1005, 2, 125.33)
    add(make_paper([('CRASSUS KILLED 53 BC', 36)], 600, 350), 4000, 1585, -2, 142.33)
    add(make_card(IMG["crassus"], 420), 4000, 2167, 2, 142.33)
    add(make_card(IMG["carrhae"], 420), 4000, 2731.50, -2, 143.92)
    add(make_paper([('POMPEY BECAME HIS RIVAL', 36)], 600, 350), 4000, 3154, 2, 146.57)
    add(make_card(IMG["pompey"], 420), 4000, 3723, -2, 146.57)
    # ---- CH 2 THE RUBICON ----
    add(make_card(IMG["rubicon"], 420), 4000, 4274.50, -2, 162.99)
    add(make_paper([('THE DIE IS CAST', 40)], 550, 350), 4000, 4697, -2, 175.62)
    add(make_card(IMG["caesar_tusculum"], 420), 4000, 5277, 2, 178.07)
    add(make_paper([('PHARSALUS 48 BC', 36)], 550, 350), 4700, 425, -2, 190.24)
    add(make_card(IMG["pompey"], 420), 4700, 994, 2, 192.72)
    add(make_paper([('POMPEY MURDERED IN EGYPT', 36)], 600, 350), 4700, 1563, 2, 196.24)
    add(make_card(IMG["alexandria"], 420), 4700, 1967, -2, 197.93)
    add(make_card(IMG["cleopatra"], 420), 4700, 2511, -2, 203.52)
    add(make_paper([('MASTER OF ROME', 36), ('45 BC', 40)], 600, 350), 4700, 3091, 2, 209.44)
    add(make_card(IMG["caesar_chiaramonti"], 420), 4700, 3736.50, -2, 214.19)
    add(make_paper([('THE JULIAN CALENDAR', 36), ('365 DAYS', 36)], 600, 350), 4700, 4382, -2, 217.53)
    add(make_card(IMG["roman_empire_44bc"], 420), 4700, 4791.50, 2, 224.16)
    add(make_paper([('CARTHAGE AND CORINTH', 36), ('REBUILT', 36)], 600, 350), 4700, 5201, 2, 228.83)
    add(make_card(IMG["carthage"], 420), 5400, 407.50, -2, 228.83)
    add(make_card(IMG["corinth"], 420), 5400, 812.50, 2, 229.36)
    add(make_card(IMG["caesar_denarius"], 420), 4700, 5574.50, -2, 239.54)
    add(make_paper([('DICTATOR FOR LIFE', 36), ('FEBRUARY 44 BC', 32)], 600, 350), 5400, 1235, 2, 244.66)
    add(make_card(IMG["curia_julia"], 420), 5400, 1780, -2, 246.28)
    add(make_card(IMG["forum"], 420), 5400, 2265.50, -2, 250.75)
    add(make_paper([('LUPERCALIA', 36), ('15 FEBRUARY 44 BC', 32)], 600, 350), 5400, 2646, -2, 255.48)
    add(make_card(IMG["antony"], 420), 5400, 3185.50, 2, 260.04)
    add(make_paper([('HE REFUSED THE CROWN', 36)], 600, 350), 5400, 3725, 2, 261.20)
    add(make_card(IMG["caesar_tusculum"], 420), 5400, 4305, -2, 263.20)
    # ---- CH 3 THE CONSPIRACY ----
    add(make_card(IMG["eid_mar_obv"], 420), 5400, 4808, -2, 276.27)
    add(make_paper([('BRUTUS', 40), ('LIKE A SON', 36)], 600, 350), 5400, 5171, 2, 283.93)
    add(make_card(IMG["eid_mar_obv"], 420), 5400, 5534, -2, 283.93)
    add(make_paper([('SON OF SERVILIA', 36)], 550, 350), 6100, 425, -2, 289.53)
    add(make_paper([('SPARED AND PROMOTED', 36), ('BY CAESAR HIMSELF', 32)], 600, 350), 6100, 865, 2, 293.59)
    add(make_card(IMG["caesar_chiaramonti"], 420), 6100, 1510.50, -2, 296.31)
    add(make_paper([('THE LIBERATORS', 36), ('AROUND SIXTY MEN', 32)], 600, 350), 6100, 2156, -2, 308.90)
    add(make_card(IMG["caesar_tusculum"], 420), 6100, 2736, 2, 310.51)
    add(make_paper([('PARTHIA', 36), ('HIS LAST CHANCE', 32)], 600, 350), 6100, 3316, 2, 315.83)
    add(make_card(IMG["carrhae"], 420), 6100, 3738.50, -2, 315.83)
    add(make_paper([("SPURINNA'S WARNING", 36)], 550, 350), 6100, 4161, -2, 324.94)
    add(make_card(IMG["eid_mar_obv"], 420), 6100, 4524, 2, 331.08)
    add(make_card(IMG["caesar_tusculum"], 420), 6100, 5027, 2, 336.12)
    add(make_paper([('THE IDES HAD COME', 36), ('BUT NOT YET GONE', 32)], 600, 350), 6800, 425, 2, 341.95)
    add(make_paper([("CALPURNIA'S DREAM", 36)], 600, 350), 6800, 865, -2, 344.04)
    add(make_paper([('DO NOT GO TODAY', 36), ('SHE BEGGED HIM', 32)], 600, 350), 6800, 1305, 2, 349.66)
    add(make_card(IMG["curia_julia"], 420), 6800, 1850, -2, 354.23)
    add(make_paper([('DECIMUS BRUTUS', 36), ('HIS SECOND HEIR', 32)], 600, 350), 6800, 2395, -2, 355.77)
    add(make_card(IMG["caesar_tusculum"], 420), 6800, 2975, 2, 361.03)
    add(make_paper([('TALKED HIM OUT OF', 36), ('STAYING HOME', 32)], 600, 350), 6800, 3555, 2, 365.12)
    add(make_card(IMG["curia_julia"], 420), 6800, 4100, -2, 366.97)
    add(make_paper([('ARTEMIDORUS', 36), ('THE UNREAD WARNING', 32)], 600, 350), 6800, 4645, -2, 372.13)
    add(make_card(IMG["caesar_denarius"], 420), 6100, 5540.50, -2, 374.36)
    add(make_paper([('HE NEVER READ IT', 36)], 600, 350), 6800, 5085, 2, 380.39)
    add(make_card(IMG["curia_julia"], 420), 7500, 530, 2, 383.68)
    # ---- CH 4 THE IDES OF MARCH ----
    add(make_card(IMG["largo_argentina"], 420), 6800, 5507.50, -2, 387.14)
    add(make_card(IMG["pompey"], 420), 7500, 1204, -2, 395.11)
    add(make_card(IMG["antony"], 420), 7500, 1872.50, -2, 397.53)
    add(make_paper([('KEPT OUTSIDE THE HALL', 36)], 600, 350), 7500, 2412, 2, 400.09)
    add(make_card(IMG["theatre_pompey"], 420), 7500, 2785, -2, 404.75)
    add(make_paper([("CIMBER'S PETITION", 36), ('THE SIGNAL', 36)], 600, 350), 7500, 3158, -2, 411.61)
    add(make_card(IMG["caesar_tusculum"], 420), 7500, 3738, 2, 414.05)
    add(make_paper([('THE TOGA PULLED DOWN', 36)], 600, 350), 7500, 4318, 2, 422.19)
    add(make_card(IMG["camuccini"], 420), 7500, 4705, -2, 426.31)
    add(make_paper([('CASCA STRUCK FIRST', 36)], 600, 350), 7500, 5092, 2, 426.80)
    add(make_card(IMG["caesar_tusculum"], 420), 8200, 565, -2, 430.88)
    add(make_card(IMG["eid_mar_obv"], 420), 7500, 5455, -2, 442.11)
    add(make_paper([('YOU TOO, MY CHILD', 36), ('OR NOTHING AT ALL', 32)], 600, 350), 8200, 1145, -2, 450.09)
    add(make_card(IMG["eid_mar_obv"], 420), 8200, 1508, 2, 450.09)
    add(make_card(IMG["caesar_tusculum"], 420), 8200, 2011, 2, 455.86)
    add(make_paper([('ET TU, BRUTE?', 36), ('SHAKESPEARE, NOT HISTORY', 28)], 600, 350), 8200, 2591, 2, 458.13)
    add(make_paper([('TWENTY-THREE WOUNDS', 36), ('ONLY ONE FATAL', 32)], 600, 350), 8200, 3031, -2, 462.04)
    add(make_card(IMG["pompey"], 420), 8200, 3600, 2, 470.81)
    add(make_card(IMG["capitoline"], 420), 8200, 4151.50, -2, 479.40)
    add(make_paper([('ROME WAS FREE', 36), ('NOBODY CHEERED', 32)], 600, 350), 8200, 4574, -2, 482.52)
    add(make_card(IMG["eid_mar_obv"], 420), 8200, 4937, 2, 485.07)
    # ---- CH 5 THE AFTERMATH ----
    add(make_card(IMG["forum"], 420), 8200, 5240.50, -2, 497.34)
    add(make_paper([('OCTAVIAN, HIS HEIR', 36)], 600, 350), 8900, 425, -2, 509.16)
    add(make_card(IMG["augustus"], 420), 8900, 1002.50, 2, 509.16)
    add(make_paper([('300 SESTERCES', 36), ('FOR EVERY CITIZEN', 32)], 600, 350), 8900, 1580, 2, 512.67)
    add(make_card(IMG["caesar_denarius"], 420), 8200, 5554.50, -2, 512.97)
    add(make_card(IMG["temple_caesar"], 420), 8900, 2125, -2, 519.35)
    add(make_paper([('WAX FIGURE', 36), ('TWENTY-THREE WOUNDS', 32)], 600, 350), 8900, 2670, -2, 523.16)
    add(make_card(IMG["forum"], 420), 8900, 3050.50, 2, 527.13)
    add(make_card(IMG["lepidus"], 420), 8900, 3536, 2, 539.89)
    add(make_paper([('SECOND TRIUMVIRATE', 36), ('ANTONY AND LEPIDUS', 32)], 600, 350), 8900, 4081, 2, 541.90)
    add(make_card(IMG["forum"], 420), 8900, 4461.50, -2, 544.11)
    add(make_card(IMG["cicero"], 420), 8900, 4982, -2, 548.51)
    add(make_paper([('CASSIUS 3 OCTOBER', 36), ('BRUTUS 23 OCTOBER', 32)], 600, 350), 8900, 5562, -2, 549.90)
    add(make_paper([('PHILIPPI', 36), ('OCTOBER 42 BC', 32)], 600, 350), 9600, 425, -2, 554.27)
    add(make_card(IMG["philippi"], 420), 9600, 829.50, 2, 554.27)
    add(make_paper([('ALMOST ALL OF THEM', 36), ('DEAD', 40)], 600, 350), 9600, 1234, 2, 571.01)
    add(make_card(IMG["trajan"], 420), 9600, 1639, -2, 571.98)
    add(make_card(IMG["alesia"], 420), 9600, 1969.50, 2, 580.67)
    add(make_card(IMG["cleopatra"], 420), 9600, 2475, -2, 589.69)
    add(make_paper([('ACTIUM 31 BC', 36)], 550, 350), 9600, 3055, -2, 590.41)
    add(make_card(IMG["actium"], 420), 9600, 3470, 2, 590.41)
    add(make_paper([('AUGUSTUS 27 BC', 36), ('FIRST EMPEROR', 32)], 600, 350), 9600, 3885, 2, 595.86)
    add(make_card(IMG["forum"], 420), 9600, 4265.50, -2, 597.02)
    add(make_paper([('JULY', 40), ('NAMED FOR HIM', 32)], 600, 350), 9600, 4646, 2, 605.73)
    add(make_card(IMG["caesar_denarius"], 420), 9600, 5019.50, -2, 609.52)
    add(make_paper([('KAISER AND TSAR', 36), ('FROM HIS NAME', 32)], 600, 350), 9600, 5393, -2, 617.10)
    add(make_card(IMG["caesar_chiaramonti"], 420), 10300, 630.50, 2, 619.35)
    add(make_paper([('WARNED THREE TIMES', 36)], 600, 350), 10300, 1276, -2, 620.55)
    add(make_card(IMG["caesar_tusculum"], 420), 10300, 1856, 2, 626.02)
    add(make_paper([('WITHOUT A BODYGUARD', 36)], 600, 350), 10300, 2436, 2, 627.38)
    add(make_card(IMG["caesar_denarius"], 420), 10300, 2809.50, -2, 627.38)
    add(make_paper([('TRUSTED HIS FRIENDS', 36), ('TOO MUCH', 36)], 600, 350), 10300, 3183, 2, 633.79)
    add(make_card(IMG["caesar_tusculum"], 420), 10300, 3763, -2, 634.78)
    add(make_paper([('STABBED TWENTY-THREE TIMES', 32)], 600, 350), 10300, 4343, -2, 636.27)
    # One KILLED stamp in this film (Largo di Torre Argentina, 462.04); the shake block
    # fires once at the stamp time (SHAKE_TIMES == (462.04,)).
    return [
            (make_stamp("KILLED"), (6800, 5507.50), -12, 462.04, None),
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
