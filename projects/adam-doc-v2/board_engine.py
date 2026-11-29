"""Adam Neumann v2 — Kaz-style evidence board (video #7 of 50, REWORK).

REWORK v2 (2026-11-29, user rules after watching the v1s): the v1 board was
paper-heavy (82 cards: 12 photos, 70 papers; 10.1% photo-led) with years
buried as small paper text and typewriter tags invisible. v2 rebuilds the
card plan under the standing rules:
1. YEARS BOLD: every year the narration speaks gets a Kaz YEAR_CARD overlay
   (SERIF 190, window [t0, t0+2.6], last digit rolls up over 0.7s) at the
   spoken moment — 22 year cards. Years NEVER appear only as small paper text
   (all year prefixes stripped from papers). Chapter-1 overlay moved to
   (6.50, 9.50) so the 2019 year card at 0.62 is not hidden; chapter-3
   shortened to (277.14, 279.76) so it ends when the 2019 year card starts.
2. PHOTOS LEAD: 126 cards (58 photos, 68 papers). The camera follows the
   photos — 53 per-photo holds (zoom 0.49-1.30, slow push-in x1.04, 0.6s
   whip-pans) — so photos are the primary visual for 74.1% of runtime by
   the camera-time measure (gate >=70%; strict, overlay windows excluded:
   65.9%). A photo is in every composition (worst 68% of a photo in frame).
3. TYPEWRITER: tags are MONO 44, typing at 10 chars/s with a blinking
   cursor, in 60px black boxes with a red leader + dot — visible typing on
   the narration beat, not buried paper text. 76 tags (one per photo card
   plus key paper tags).
4. THE BOARD: wide holds frame a dressed board region (a photo + its
   neighbouring papers) while cards land inside it; no long empty-board
   pans, no tight single-paper shot dominating. 0 dressed-hold failures.
5. PIC COVERAGE: every named place/person gets a photo at the moment named
   (London + Washington skylines added for L13; no McKelvey portrait exists
   on Commons — name cards only).
Film time is VOICE time: DUR 725.78 (21,773 frames @30fps). No
warning/disclaimer cards at the front (user rule 2026-11-28), so the film
starts at voice t=0 and NO prepend/offset anywhere (voice t == film t).
The board is BLACK AND WHITE by construction: every photo and paper card
is converted to L (greyscale) by the engine before drawing; no sepia
path exists in the code. No saturation/colour step is applied anywhere.
The WeWork logo is a white wordmark on the near-black board (its ink is
near-black on transparency, so build_bg inverts it — a plain grayscale
paste would render it invisible). Only red ink is ever drawn (X-marks,
underlines).
126 cards, 76 tags, 0 KILLED stamps, 2 X-marks, 3 underlines, 5 chapter
cards, 0 routes, 0 circles, 0 strings. NO map in this film (no map
asset — the story is offices and documents, not geography); the board
anchor is the WeWork logo at (500,350), 1500x318. No pins, no routes.
Chapter cards: (6.50, "THE RISE", "NEW YORK · 2010"),
(164.24, "THE MONEY", "TOKYO · 2016"),
(277.14, "THE S-1", "THE FILING · 14 AUGUST 2019"),
(369.68, "THE COLLAPSE", "NEW YORK · SEPTEMBER 2019"),
(518.90, "THE AFTERMATH", "THE RECKONING · 2021–2024").
Marks: X1 "ALIBABA" on the L12 paper at 215.56 ("Alibaba" — Son's
"next Alibaba" claim, never true); X2 "CONSCIOUSNESS" on the L08 paper
at 145.86 (the mission statement, a story not a business); U1
"FORTY-SEVEN BILLION DOLLARS" at 3.81, U2 "47 BILLION OWED" at 316.31,
U3 "1.8 BILLION IN" at 678.72 (all at their card landings, which ARE
the spoken words).
NO KILLED stamps in this film (nobody was killed — a business collapse).
No body/mortuary/crime-scene photos anywhere; the stamp machinery is
present but empty (no stamps defined).
NO vintage inserts in this film: every narration line has board cards,
so no un-actable moment needs an insert. vintage_engine.py is a stub
that prints "no vintage inserts" and exits 0 for both stills and full.
The proof + join workflows have no vintage steps. The audit's check 14
verifies the stub.
NO STACKING: two cards never occupy the same space at the same time.
Cards are pinned to a fixed 13-column grid (x = 2600 + 700k) and appear
ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
no two cards overlap anywhere in the timeline. Cards move only while
their tag fades in.
The reveal/zoom-out/title: reveal key at 707.48 (L40 line start),
zoom-out at 712.21 (whole 12000-wide board, zoom 0.16), title card at
720.78 ("ADAM NEUMANN:" / "THE MAN WHO TURNED WEWORK INTO A $47 BILLION
LIE" / "FORTY-SEVEN DAYS"), fade at 725.18. The L40 thesis paper
("ASK TO SEE" / "THE NUMBERS FIRST") lands at 725.04 during the title
card, 0.74s before the film ends — visible dimmed under the title
(accepted caveat, same shape as the old O.J. one). The title's second
line is set at SERIF 64, not 96: at 96 it measures 2613px wide and
would clip off a 1920 frame.

FORBIDDEN: no warning/disclaimer card, no sepia tint, no colour photos,
no gore/bodies/blood, no sexual detail, no fabricated photograph of a real
person, no music bed, no card stacking, no disclaimer.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    a16z="a16z.jpg",
    brooklyn_bridge="brooklyn_bridge.jpg",
    claure2="claure2.jpg",
    cowork_berlin="cowork_berlin.jpg",
    empty_office="empty_office.jpg",
    jpmorgan="jpmorgan.jpg",
    kibbutz="kibbutz.jpg",
    kibbutz2="kibbutz2.jpg",
    london="london.jpg",
    lord_taylor="lord_taylor.jpg",
    manhattan="manhattan.jpg",
    navy_ship="navy_ship.jpg",
    neumann_delhi2="neumann_delhi2.jpg",
    neumann_modi="neumann_modi.jpg",
    neumann_tc2="neumann_tc2.jpg",
    neumann_tc3="neumann_tc3.jpg",
    neumann_tc4="neumann_tc4.jpg",
    neumann_tc5="neumann_tc5.jpg",
    neumann_techcrunch="neumann_techcrunch.jpg",
    nyse="nyse.jpg",
    nyse_floor="nyse_floor.jpg",
    rebekah="rebekah.jpg",
    softbank_hq="softbank_hq.jpg",
    soho="soho.jpg",
    son="son.jpg",
    son_2008="son_2008.jpg",
    son_2022="son_2022.jpg",
    son_2025="son_2025.jpg",
    son_modi="son_modi.jpg",
    telaviv="telaviv.jpg",
    washington="washington.jpg",
    wework_atlanta="wework_atlanta.jpg",
    wework_ba2="wework_ba2.jpg",
    wework_bengaluru="wework_bengaluru.jpg",
    wework_buenos="wework_buenos.jpg",
    wework_denver="wework_denver.jpg",
    wework_herzliya="wework_herzliya.jpg",
    wework_logo="wework_logo.png",
    wework_midtown="wework_midtown.jpg",
    wework_santiago="wework_santiago.jpg",
    wework_seoul="wework_seoul.jpg",
    wework_sf_interior="wework_sf_interior.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "wework_logo.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "wework_logo.png")

W, H, FPS = 1920, 1080, 30
DUR = 725.78  # 21,773 frames; voice 725.78, no prepend (no warning/disclaimer cards)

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
WW, WH = 12000, 6000
R = 2.0  # card pixels per world unit
REVEAL_T = 707.48  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# WeWork logo (415x88 wordmark): natural aspect 1500x318 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 318
# No second map view in this film (no map asset — offices and documents,
    # not geography).
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# No map pins in this film (no map asset — offices and documents, not geography).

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
    # WeWork logo, white wordmark, feathered edges
    _logo = Image.open(IMG["us_map"]).convert("RGBA").resize((MAP_US_W, MAP_US_H), Image.LANCZOS)
    _la = np.asarray(_logo.split()[3]).astype(np.float32) / 255.0
    _ll = np.asarray(_logo.convert("L")).astype(np.float32)
    m = ((255.0 - _ll) * _la)[..., None] * np.ones((1, 1, 3), np.float32)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8 * _la[..., None]
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # No second map view in this film (no map asset).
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
     (0.00, 2600.0, 570.0, 1.300, -2),
     (8.09, 2600.0, 570.0, 1.350, -2),
     (8.69, 2600.0, 1634.4, 1.090, 2),
     (22.88, 2600.0, 1634.4, 1.140, 2),
     (23.48, 2600.0, 2770.4, 0.840, -3),
     (33.08, 2600.0, 2770.4, 0.880, -3),
     (33.68, 2600.0, 3848.6, 1.300, 3),
     (38.02, 2600.0, 3848.6, 1.350, 3),
     (38.62, 2600.0, 4534.7, 1.270, -2),
     (49.00, 2600.0, 4534.7, 1.320, -2),
     (49.60, 2600.0, 5396.7, 1.300, 2),
     (56.12, 2600.0, 5396.7, 1.350, 2),
     (56.72, 3300.0, 936.3, 0.920, -3),
     (69.97, 3300.0, 936.3, 0.960, -3),
     (70.57, 3300.0, 1957.5, 1.300, 3),
     (79.26, 3300.0, 1957.5, 1.350, 3),
     (79.86, 3300.0, 2638.1, 1.280, -2),
     (88.26, 3300.0, 2638.1, 1.330, -2),
     (88.86, 3300.0, 3908.0, 0.800, 2),
     (101.07, 3300.0, 3908.0, 0.830, 2),
     (101.67, 3300.0, 5193.0, 1.240, -3),
     (116.53, 3300.0, 5193.0, 1.290, -3),
     (117.13, 4000.0, 435.4, 1.300, 3),
     (122.71, 4000.0, 435.4, 1.350, 3),
     (123.31, 4000.0, 1375.9, 0.790, -2),
     (131.87, 4000.0, 1375.9, 0.830, -2),
     (132.47, 4000.0, 2905.3, 0.800, 2),
     (149.75, 4000.0, 2905.3, 0.830, 2),
     (150.35, 4000.0, 4039.8, 1.300, -3),
     (157.85, 4000.0, 4039.8, 1.350, -3),
     (158.45, 4000.0, 4998.9, 0.800, 3),
     (169.65, 4000.0, 4998.9, 0.830, 3),
     (170.25, 4700.0, 910.8, 0.730, -2),
     (181.40, 4700.0, 910.8, 0.760, -2),
     (182.00, 4700.0, 2319.4, 0.800, 2),
     (204.10, 4700.0, 2319.4, 0.830, 2),
     (204.70, 4700.0, 3853.4, 0.790, -3),
     (229.26, 4700.0, 3853.4, 0.820, -3),
     (229.86, 4700.0, 5139.8, 1.270, 3),
     (230.89, 4700.0, 5139.8, 1.320, 3),
     (231.49, 5400.0, 599.5, 1.270, -2),
     (243.14, 5400.0, 599.5, 1.320, -2),
     (243.74, 5400.0, 1716.4, 1.040, 2),
     (252.32, 5400.0, 1716.4, 1.080, 2),
     (252.92, 5400.0, 2734.3, 1.300, -3),
     (259.77, 5400.0, 2734.3, 1.350, -3),
     (260.37, 5400.0, 3757.3, 0.770, 3),
     (280.88, 5400.0, 3757.3, 0.810, 3),
     (281.48, 5400.0, 5073.5, 1.220, -2),
     (286.58, 5400.0, 5073.5, 1.270, -2),
     (287.18, 6100.0, 1388.7, 0.520, 2),
     (315.39, 6100.0, 1388.7, 0.540, 2),
     (315.99, 6100.0, 3334.9, 0.590, -3),
     (330.38, 6100.0, 3334.9, 0.620, -3),
     (330.98, 6100.0, 4841.5, 1.270, 3),
     (349.43, 6100.0, 4841.5, 1.320, 3),
     (350.03, 6800.0, 936.6, 0.920, -2),
     (360.28, 6800.0, 936.6, 0.960, -2),
     (360.88, 6800.0, 2325.5, 0.860, 2),
     (373.28, 6800.0, 2325.5, 0.900, 2),
     (373.88, 6800.0, 4238.6, 0.490, -3),
     (395.64, 6800.0, 4238.6, 0.510, -3),
     (396.24, 7500.0, 1054.8, 0.610, 3),
     (411.97, 7500.0, 1054.8, 0.640, 3),
     (412.57, 7500.0, 3001.3, 0.610, -2),
     (427.75, 7500.0, 3001.3, 0.630, -2),
     (428.35, 7500.0, 4742.3, 0.800, 2),
     (449.77, 7500.0, 4742.3, 0.830, 2),
     (450.37, 8200.0, 435.3, 1.300, -3),
     (456.84, 8200.0, 435.3, 1.350, -3),
     (457.44, 8200.0, 1143.1, 1.210, 3),
     (468.65, 8200.0, 1143.1, 1.250, 3),
     (469.25, 8200.0, 2645.1, 0.610, -2),
     (487.43, 8200.0, 2645.1, 0.640, -2),
     (488.03, 8200.0, 4123.8, 1.270, 2),
     (494.06, 8200.0, 4123.8, 1.320, 2),
     (494.66, 8200.0, 5147.2, 1.270, -3),
     (501.91, 8200.0, 5147.2, 1.320, -3),
     (502.51, 8900.0, 1203.5, 0.630, 3),
     (519.03, 8900.0, 1203.5, 0.660, 3),
     (519.63, 8900.0, 2504.5, 1.210, -2),
     (536.81, 8900.0, 2504.5, 1.250, -2),
     (537.41, 8900.0, 3915.7, 0.690, 2),
     (553.00, 8900.0, 3915.7, 0.710, 2),
     (553.60, 8900.0, 5334.2, 1.190, -3),
     (556.35, 8900.0, 5334.2, 1.230, -3),
     (556.95, 9600.0, 848.0, 0.800, 3),
     (577.83, 9600.0, 848.0, 0.830, 3),
     (578.43, 9600.0, 2393.4, 0.770, -2),
     (597.76, 9600.0, 2393.4, 0.810, -2),
     (598.36, 9600.0, 3688.3, 1.280, 2),
     (611.67, 9600.0, 3688.3, 1.330, 2),
     (612.27, 9600.0, 4983.2, 0.770, -3),
     (627.55, 9600.0, 4983.2, 0.810, -3),
     (628.15, 10300.0, 1070.0, 0.600, 3),
     (649.14, 10300.0, 1070.0, 0.630, 3),
     (649.74, 10300.0, 3001.0, 0.630, -2),
     (666.91, 10300.0, 3001.0, 0.650, -2),
     (667.51, 10300.0, 4734.5, 0.770, 2),
     (684.74, 10300.0, 4734.5, 0.810, 2),
     (685.34, 11000.0, 979.8, 0.860, -3),
     (691.01, 11000.0, 979.8, 0.890, -3),
     (691.61, 11000.0, 2284.1, 0.800, 3),
     (708.50, 11000.0, 2284.1, 0.830, 3),
     (709.10, 11000.0, 3915.8, 0.690, -2),
     (712.21, 6000.0, 3000, 0.160, 0),
     (720.78, 6000.0, 3000, 0.160, 0),
     (725.78, 6000.0, 3000, 0.160, 0),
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

# tags: world anchor, text, t0, offset(screen px). Type at 10 chars/s, fade at
# t0+7, all return at REVEAL_T. Every t0 is an exact word start in words.json
# (line starts, trigger words, or the nearest word start after an X completes).
TAGS = [
        ((2600, 407.6), 'WEWORK · MIDTOWN', 1.60, (190, 250)),
        ((2250, 890.1), 'FORTY-SEVEN BILLION', 3.81, (190, -170)),
        ((2250, 1634.4), 'ADAM NEUMANN', 8.19, (-350, 250)),
        ((2250, 2607.9), 'ADAM NEUMANN', 22.98, (-350, 250)),
        ((2600, 3848.6), 'MASAYOSHI SON', 33.18, (190, 250)),
        ((2600, 4372.2), 'TEL AVIV', 38.12, (190, 250)),
        ((2600, 5396.7), 'KIBBUTZ GINOSAR', 49.10, (190, 250)),
        ((3300, 936.3), 'ISRAELI NAVY', 57.48, (190, 250)),
        ((2950, 1447.6), 'MIGUEL MCKELVEY', 68.54, (190, -170)),
        ((3300, 1957.5), 'THE COMMUNE', 70.07, (190, 250)),
        ((3300, 2475.6), 'BROOKLYN', 79.36, (190, 250)),
        ((2950, 2983.7), 'GREENDESK', 85.99, (190, -170)),
        ((3300, 3495.5), 'THE TENANTS', 88.36, (190, 250)),
        ((3300, 5068.2), 'SOHO', 101.17, (190, 250)),
        ((3300, 5503.9), 'MANHATTAN', 101.97, (190, -170)),
        ((4000, 435.4), 'WEWORK · DENVER', 116.63, (190, 250)),
        ((4000, 980.9), 'SAN FRANCISCO', 122.81, (190, 250)),
        ((4000, 1498.4), 'SEOUL', 125.11, (190, 250)),
        ((4000, 2492.8), 'THE PITCH', 131.97, (190, 250)),
        ((4000, 4039.8), 'BENGALURU', 149.85, (190, 250)),
        ((4000, 4586.4), 'BUENOS AIRES', 157.95, (190, 250)),
        ((4350, 625.8), 'MASAYOSHI SON', 169.75, (-350, 250)),
        ((4700, 1361.6), 'SOFTBANK HQ', 170.49, (190, -170)),
        ((4700, 1906.9), 'MASAYOSHI SON', 181.50, (190, 250)),
        ((4350, 2417.2), 'TWELVE MINUTES', 182.24, (190, 250)),
        ((4350, 2917.2), '$4.4 BILLION', 200.30, (190, -170)),
        ((4700, 3428.9), 'MASAYOSHI SON', 204.20, (190, 250)),
        ((4700, 3952.6), 'ADAM NEUMANN', 204.69, (190, 250)),
        ((4350, 4464.6), 'THE NEXT ALIBABA', 215.56, (190, -170)),
        ((4700, 4878.1), 'LONDON', 229.36, (190, 250)),
        ((4700, 5303.3), 'WASHINGTON', 230.02, (190, 250)),
        ((5400, 436.9), 'TEL AVIV', 230.99, (190, 250)),
        ((5400, 1553.9), 'LORD & TAYLOR', 243.24, (190, 250)),
        ((5400, 2734.3), 'HERZLIYA', 252.42, (190, 250)),
        ((5400, 3344.8), 'LOSING MONEY', 259.87, (190, 250)),
        ((5050, 3879.8), '$436 MILLION IN', 262.91, (190, 250)),
        ((5400, 4911.0), 'NEW DELHI', 280.98, (190, 250)),
        ((5050, 5442.2), 'THE S-1', 283.29, (190, -170)),
        ((5750, 2051.2), 'THE TRADING FLOOR', 303.39, (190, -170)),
        ((5750, 2922.4), 'SANTIAGO', 315.49, (-350, 250)),
        ((5750, 3667.4), '$47 BILLION OWED', 316.31, (190, 250)),
        ((6100, 4679.0), 'DO WHAT YOU LOVE', 330.48, (190, 250)),
        ((5750, 5190.7), 'THE WORD WE', 335.18, (190, -170)),
        ((6800, 936.6), 'MASAYOSHI SON', 349.64, (190, 250)),
        ((6450, 1448.3), 'TWENTY VOTES', 350.35, (190, -170)),
        ((6450, 2163.0), 'REBEKAH NEUMANN', 360.38, (-350, 250)),
        ((6450, 3576.1), 'JPMORGAN CHASE', 373.38, (-350, 250)),
        ((6450, 4274.6), 'BELOW TWENTY BILLION', 378.01, (190, 250)),
        ((7150, 642.4), 'BUENOS AIRES', 395.74, (-350, 250)),
        ((7150, 1859.7), 'NEUMANN STEPS DOWN', 406.32, (190, -170)),
        ((7150, 2588.8), 'ADAM NEUMANN', 412.07, (-350, 250)),
        ((7150, 3817.9), 'IPO WITHDRAWN', 426.03, (190, -170)),
        ((7500, 4329.8), 'NEW YORK STOCK EXCHANGE', 427.85, (190, 250)),
        ((8200, 435.3), 'MASAYOSHI SON', 449.87, (190, 250)),
        ((8200, 980.6), 'SOFTBANK HQ', 456.94, (190, 250)),
        ((7850, 1515.6), 'SOFTBANK WINS', 462.00, (190, -170)),
        ((7850, 2232.6), 'MARCELO CLAURE', 468.75, (-350, 250)),
        ((8200, 3961.2), 'ADAM NEUMANN', 487.53, (190, 250)),
        ((8200, 4984.7), 'THE WORKFORCE', 494.16, (190, 250)),
        ((8550, 1616.0), 'MASAYOSHI SON', 510.44, (190, -170)),
        ((8900, 2342.0), 'THE OFFICES EMPTIED', 519.13, (190, 250)),
        ((8550, 3503.2), 'NEW YORK STOCK EXCHANGE', 536.91, (-350, 250)),
        ((8550, 4629.4), 'BANKRUPT', 540.60, (190, -170)),
        ((8550, 5334.2), 'ATLANTA', 553.10, (-350, 250)),
        ((9600, 435.4), 'WEWORK · DENVER', 556.45, (190, 250)),
        ((9600, 1980.9), 'ANDREESSEN HOROWITZ', 577.93, (190, 250)),
        ((9250, 2515.9), '$350 MILLION FOR FLOW', 580.39, (190, 250)),
        ((9600, 3525.8), 'THE KIBBUTZ DREAM', 597.86, (190, 250)),
        ((9600, 4570.7), 'BENGALURU', 611.77, (190, 250)),
        ((9250, 5105.7), 'FLOW: $2.5 BILLION', 613.20, (190, 250)),
        ((10300, 407.6), 'WEWORK · MIDTOWN', 627.65, (190, 250)),
        ((9950, 2588.5), 'JPMORGAN CHASE', 649.24, (-350, 250)),
        ((10300, 4322.0), 'SAN FRANCISCO', 667.01, (190, 250)),
        ((10650, 1142.3), 'BUENOS AIRES', 685.19, (-350, 250)),
        ((11000, 1871.6), 'ADAM NEUMANN', 691.11, (190, 250)),
        ((10650, 3503.3), 'ADAM NEUMANN', 708.60, (-350, 250)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
LINES = []
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = []          # no circles in this film
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((4705.8, 4347.6), 85.6, 22.3, 215.56, .9),   # "ALIBABA" ("Alibaba" 215.56)
          ((3860.7, 3447.0), 134.7, 19.8, 145.86, .9)]   # "CONSCIOUSNESS" ("consciousness" 145.86)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((2336.0, 792.9), (2854.1, 792.9), 3.81, .5),   # FORTY-SEVEN BILLION DOLLARS ("forty-seven" 3.81, card landing)
              ((5836.0, 3574.9), (6159.8, 3574.9), 316.31, .5),   # 47 BILLION OWED ("forty-seven" 316.31, card landing)
              ((10036.0, 5264.5), (10338.2, 5264.5), 678.72, .5)]   # 1.8 BILLION IN ("eight" 678.72, card landing)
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
    fm = font(MONO, 44)
    for anchor, txt, t0, off in TAGS:
        if t < t0: continue
        life = 1 - ss((t-t0-7)/.5)
        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*10)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 4: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+30)], fill=RED+(LA,), width=3)
        d.ellipse([p[0]-8, p[1]-8, p[0]+8, p[1]+8], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+60], fill=(14, 14, 14, LA))
        d.text((q[0], q[1]+6), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)


# chapter cards: (t0, t1, serif title, mono sub). Same dim/flash/roll mechanics
# as Lincoln's hour cards; the serif title reveals letter by letter.
CHAPTER_CARDS = [(6.50, 9.50, "THE RISE", "NEW YORK · 2010"),
                 (164.24, 167.24, "THE MONEY", "TOKYO · 2016"),
                 (277.14, 279.76, "THE S-1", "THE FILING · 14 AUGUST 2019"),
                 (369.68, 372.68, "THE COLLAPSE", "NEW YORK · SEPTEMBER 2019"),
                 (518.90, 521.90, "THE AFTERMATH", "THE RECKONING · 2021–2024")]
YEAR_CARDS = [(0.62, '2019'), (38.64, '1979'), (75.99, '2008'), (89.37, '2010'), (104.88, '2011'), (156.15, '2019'), (177.30, '2016'), (197.62, '2017'), (211.49, '2018'), (217.53, '2019'), (241.21, '2019'), (262.64, '2016'), (268.61, '2017'), (279.76, '2019'), (295.87, '2018'), (305.15, '2019'), (407.65, '2019'), (525.50, '2021'), (541.81, '2023'), (556.76, '2024'), (576.09, '2022'), (609.62, '2025')]
THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 720.78

def screen_overlays(img, t):
    out = img.astype(np.float32)


    for (t0, year) in reversed(YEAR_CARDS):
        if t0 < t < t0 + 2.8:
            a = ss((t-t0)/.3) * (1-ss((t-(t0+2.2))/.4))
            out *= 1 - .45*a
            fl = math.exp(-(t-t0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            out += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            yr = year
            if t - t0 < 0.7:
                dig = min(int((t-t0)/0.7 * (int(year[3]) + 1)), int(year[3]))
                yr = year[:3] + str(dig)
            f2 = font(SERIF, 190)
            w2 = f2.getbbox(yr)[2]
            d.text(((W-w2)/2, 420), yr, font=f2, fill=(240, 236, 225, al))
            d.line([(560, 540), (860, 540)], fill=(200, 200, 190, al), width=2); d.line([(1060, 540), (1360, 540)], fill=(200, 200, 190, al), width=2)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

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
    # Disabled for Adam Neumann (THESIS_T0 == THESIS_T1 == 0.0) — the L40 card
    # IS the thesis ("ASK TO SEE" / "THE NUMBERS FIRST"), landing at 725.04
    # during the title card.
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "ASK TO SEE"
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "THE NUMBERS FIRST"
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-725.18)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "ADAM NEUMANN:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "THE MAN WHO TURNED WEWORK INTO A $47 BILLION LIE", font(SERIF, 64), RED+(al,))
        text_center(d, 660, "FORTY-SEVEN DAYS", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- CH 1 THE RISE: Board anchor (WeWork logo at 500,350 size 1500x318) ----
    add(make_card(IMG["wework_midtown"], 560), 2600, 407.6, -2, 1.60)
    add(make_paper([('FORTY-SEVEN BILLION DOLLARS', 32), ('MORE THAN FORD', 32)], 600, 350), 2600, 890.1, 2, 3.81)
    add(make_card(IMG["neumann_tc2"], 560), 2600, 1634.4, -2, 8.19)
    add(make_card(IMG["neumann_techcrunch"], 560), 2600, 2607.9, 2, 22.98)
    add(make_paper([('A FORTY-SEVEN BILLION', 36), ('DOLLAR LIE', 36)], 600, 350), 2600, 3337.0, -2, 30.53)
    add(make_card(IMG["son"], 560), 2600, 3848.6, 2, 33.18)
    add(make_card(IMG["telaviv"], 560), 2600, 4372.2, -2, 38.12)
    add(make_paper([('BORN IN ISRAEL', 36)], 600, 350), 2600, 4884.2, 2, 38.64)
    add(make_card(IMG["kibbutz"], 560), 2600, 5396.7, -2, 49.10)
    add(make_paper([('FIVE YEARS', 36), ('ISRAELI NAVY', 32)], 600, 350), 3300, 425.0, 2, 56.22)
    add(make_card(IMG["navy_ship"], 560), 3300, 936.3, -2, 57.48)
    add(make_paper([('MIGUEL MCKELVEY', 36), ('THE ARCHITECT', 32)], 600, 350), 3300, 1447.6, 2, 68.54)
    add(make_card(IMG["kibbutz2"], 560), 3300, 1957.5, -2, 70.07)
    add(make_card(IMG["brooklyn_bridge"], 560), 3300, 2475.6, 2, 79.36)
    add(make_paper([('GREENDESK', 36)], 600, 350), 3300, 2983.7, -2, 85.99)
    add(make_card(IMG["cowork_berlin"], 560), 3300, 3495.5, 2, 88.36)
    add(make_paper([('SOLD FOR', 36), ('FIVE HUNDRED THOUSAND EACH', 28)], 600, 350), 3300, 4007.3, -2, 93.22)
    add(make_paper([('154 GRAND STREET', 36), ('FIRST WEWORK, APRIL', 28)], 600, 350), 3300, 4507.3, 2, 99.92)
    add(make_card(IMG["soho"], 560), 3300, 5068.2, -2, 101.17)
    add(make_card(IMG["manhattan"], 360), 3300, 5503.9, 2, 101.97)
    add(make_card(IMG["wework_denver"], 560), 4000, 435.4, -2, 116.63)
    add(make_card(IMG["wework_sf_interior"], 560), 4000, 980.9, 2, 122.81)
    add(make_card(IMG["wework_seoul"], 560), 4000, 1498.4, -2, 125.11)
    add(make_paper([('LONG LEASES', 36), ('MONTH-TO-MONTH DESKS', 32)], 600, 350), 4000, 1980.9, 2, 127.21)
    add(make_card(IMG["neumann_tc3"], 560), 4000, 2492.8, -2, 131.97)
    add(make_paper([('NOT REAL ESTATE', 36), ('A COMMUNITY', 36)], 600, 350), 4000, 3004.8, 2, 137.63)
    add(make_paper([("ELEVATE THE WORLD'S", 36), ('CONSCIOUSNESS', 32)], 600, 350), 4000, 3504.8, -2, 145.86)
    add(make_card(IMG["wework_bengaluru"], 560), 4000, 4039.8, 2, 149.85)
    add(make_card(IMG["wework_buenos"], 560), 4000, 4586.4, -2, 157.95)
    add(make_paper([('500 LOCATIONS', 36), ('111 CITIES · 29 COUNTRIES', 28)], 600, 350), 4000, 5098.1, 2, 159.57)
    # ---- CH 2 ----
    add(make_paper([('SOFTBANK', 36), ('VISION FUND · 100 BILLION', 28)], 600, 350), 4000, 5598.1, -2, 169.12)
    add(make_card(IMG["son_2008"], 560), 4700, 625.8, 2, 169.75)
    add(make_card(IMG["softbank_hq"], 560), 4700, 1361.6, -2, 170.49)
    add(make_card(IMG["son_modi"], 560), 4700, 1906.9, 2, 181.50)
    add(make_paper([('TWELVE MINUTES', 36), ('IN THE CAR', 32)], 600, 350), 4700, 2417.2, -2, 182.24)
    add(make_paper([('4.4 BILLION DOLLARS', 36), ('SIGNED ON AN IPAD', 32)], 600, 350), 4700, 2917.2, 2, 200.30)
    add(make_card(IMG["son_2025"], 560), 4700, 3428.9, -2, 204.20)
    add(make_card(IMG["neumann_tc4"], 560), 4700, 3952.6, 2, 204.69)
    add(make_paper([('THE NEXT ALIBABA', 36), ('FORTY-SEVEN BILLION', 32)], 600, 350), 4700, 4464.6, -2, 215.56)
    add(make_card(IMG["london"], 360), 4700, 4878.1, 2, 229.36)
    add(make_card(IMG["washington"], 560), 4700, 5303.3, -2, 230.02)
    add(make_card(IMG["telaviv"], 560), 5400, 436.9, 2, 230.99)
    add(make_paper([('WELIVE', 36), ('WEGROW', 36)], 600, 350), 5400, 948.9, -2, 238.77)
    add(make_card(IMG["lord_taylor"], 560), 5400, 1553.9, 2, 243.24)
    add(make_paper([('850 MILLION DOLLARS', 36), ('FOR THE HEADQUARTERS', 32)], 600, 350), 5400, 2158.9, -2, 247.83)
    add(make_card(IMG["wework_herzliya"], 560), 5400, 2734.3, 2, 252.42)
    add(make_card(IMG["empty_office"], 560), 5400, 3344.8, -2, 259.87)
    add(make_paper([('436 MILLION IN', 36), ('429 MILLION LOST', 32)], 600, 350), 5400, 3879.8, 2, 262.91)
    add(make_paper([('886 MILLION IN', 36), ('890 MILLION LOST', 32)], 600, 350), 5400, 4379.8, -2, 268.86)
    # ---- CH 3 ----
    add(make_card(IMG["neumann_delhi2"], 560), 5400, 4911.0, 2, 280.98)
    add(make_paper([('THE S-1', 40), ('14 AUGUST', 32)], 600, 350), 5400, 5442.2, -2, 283.29)
    add(make_paper([('THE PROSPECTUS', 36), ('EVERYONE COULD READ', 32)], 600, 350), 6100, 425.0, 2, 286.68)
    add(make_paper([('1.8 BILLION IN', 36), ('1.6 BILLION LOST', 32)], 600, 350), 6100, 925.0, -2, 296.17)
    add(make_paper([('A DOLLAR LOST', 36), ('FOR EVERY DOLLAR IN', 32)], 600, 350), 6100, 1425.0, 2, 301.66)
    add(make_card(IMG["nyse_floor"], 480), 6100, 2051.2, -2, 303.39)
    add(make_card(IMG["wework_santiago"], 560), 6100, 2922.4, 2, 315.49)
    add(make_paper([('47 BILLION OWED', 36), ('IN FUTURE RENT', 32)], 600, 350), 6100, 3667.4, -2, 316.31)
    add(make_paper([('ONLY 4 BILLION', 36), ('PROMISED BACK', 32)], 600, 350), 6100, 4167.4, 2, 324.06)
    add(make_card(IMG["neumann_tc5"], 560), 6100, 4679.0, -2, 330.48)
    add(make_paper([('THE WORD WE', 36), ('5.9 MILLION DOLLARS', 32)], 600, 350), 6100, 5190.7, 2, 335.18)
    add(make_paper([('SEVEN HUNDRED MILLION', 36), ('TAKEN OUT FIRST', 32)], 600, 350), 6800, 425.0, -2, 349.53)
    add(make_card(IMG["son"], 560), 6800, 936.6, 2, 349.64)
    add(make_paper([('TWENTY VOTES EACH', 36), ('ONE FOR EVERYONE ELSE', 28)], 600, 350), 6800, 1448.3, -2, 350.35)
    add(make_card(IMG["rebekah"], 360), 6800, 2163.0, 2, 360.38)
    add(make_paper([('HIS WIFE REBEKAH', 36), ('PICKS THE NEXT CHIEF', 32)], 600, 350), 6800, 2877.7, -2, 361.41)
    # ---- CH 4 ----
    add(make_card(IMG["jpmorgan"], 560), 6800, 3576.1, 2, 373.38)
    add(make_paper([('BELOW TWENTY BILLION', 36), ('THEN BELOW TEN', 32)], 600, 350), 6800, 4274.6, -2, 378.01)
    add(make_paper([('SIX BILLION LOAN', 36), ('ONLY IF THE OFFERING SUCCEEDED', 28)], 600, 350), 6800, 4774.6, 2, 383.86)
    add(make_paper([('THE 5.9 MILLION', 36), ('GIVEN BACK', 32)], 600, 350), 6800, 5274.6, -2, 388.79)
    add(make_card(IMG["wework_ba2"], 560), 7500, 642.4, 2, 395.74)
    add(make_paper([('TWENTY VOTES', 36), ('CUT TO TEN', 32)], 600, 350), 7500, 1359.7, -2, 399.61)
    add(make_paper([('NEUMANN STEPS DOWN', 36), ('24 SEPTEMBER', 32)], 600, 350), 7500, 1859.7, 2, 406.32)
    add(make_card(IMG["neumann_techcrunch"], 560), 7500, 2588.8, -2, 412.07)
    add(make_paper([('TWO NEW CHIEFS', 36), ('MINSON AND GUNNINGHAM', 28)], 600, 350), 7500, 3317.9, 2, 415.30)
    add(make_paper([('IPO WITHDRAWN', 36), ('30 SEPTEMBER', 32)], 600, 350), 7500, 3817.9, -2, 426.03)
    add(make_card(IMG["nyse"], 560), 7500, 4329.8, 2, 427.85)
    add(make_paper([('FORTY-SEVEN DAYS', 36), ('47 BILLION TO 8', 32)], 600, 350), 7500, 4841.8, -2, 435.57)
    add(make_paper([('WEEKS OF CASH LEFT', 36), ('TWO RESCUE OFFERS', 32)], 600, 350), 7500, 5341.8, 2, 446.00)
    add(make_card(IMG["son_modi"], 560), 8200, 435.3, -2, 449.87)
    add(make_card(IMG["softbank_hq"], 560), 8200, 980.6, 2, 456.94)
    add(make_paper([('SOFTBANK WINS', 36), ('9.5 BILLION DOLLARS', 32)], 600, 350), 8200, 1515.6, -2, 462.00)
    add(make_card(IMG["claure2"], 560), 8200, 2232.6, 2, 468.75)
    add(make_paper([('CLAURE BECOMES CHAIRMAN', 36)], 600, 350), 8200, 2949.6, -2, 471.50)
    add(make_paper([('1.7 BILLION', 36), ('TO WALK AWAY', 32)], 600, 350), 8200, 3449.6, 2, 476.44)
    add(make_card(IMG["neumann_tc5"], 560), 8200, 3961.2, -2, 487.53)
    add(make_paper([('TWO THOUSAND FOUR HUNDRED', 32), ('JOBS CUT', 36)], 600, 350), 8200, 4472.9, 2, 493.35)
    add(make_card(IMG["cowork_berlin"], 560), 8200, 4984.7, -2, 494.16)
    add(make_paper([('A FIFTH OF THE WORKFORCE', 36), ('GONE', 36)], 600, 350), 8200, 5496.5, 2, 495.46)
    add(make_paper([('MORE THAN TEN BILLION', 36), ('FROM SOFTBANK', 32)], 600, 350), 8900, 425.0, -2, 502.01)
    add(make_paper([('SON: I WAS FOOLISH', 36)], 600, 350), 8900, 925.0, 2, 509.74)
    add(make_card(IMG["son_2022"], 560), 8900, 1616.0, -2, 510.44)
    # ---- CH 5 ----
    add(make_card(IMG["empty_office"], 560), 8900, 2342.0, 2, 519.13)
    add(make_paper([('THE PANDEMIC', 36), ('THE OFFICES EMPTIED', 32)], 600, 350), 8900, 2877.0, -2, 522.54)
    add(make_card(IMG["nyse_floor"], 480), 8900, 3503.2, 2, 536.91)
    add(make_paper([('NEVER MADE A PROFIT', 36), ('IN ANY YEAR', 32)], 600, 350), 8900, 4129.4, -2, 538.98)
    add(make_paper([('BANKRUPT', 40), ('6 NOVEMBER', 32)], 600, 350), 8900, 4629.4, 2, 540.60)
    add(make_card(IMG["wework_atlanta"], 360), 8900, 5334.2, -2, 553.10)
    add(make_card(IMG["wework_denver"], 560), 9600, 435.4, 2, 556.45)
    add(make_paper([('OUT OF BANKRUPTCY', 36), ('JUNE', 32)], 600, 350), 9600, 945.9, -2, 558.52)
    add(make_paper([('HIS 500 MILLION BID', 36), ('TURNED AWAY', 32)], 600, 350), 9600, 1445.9, 2, 566.81)
    add(make_card(IMG["a16z"], 560), 9600, 1980.9, -2, 577.93)
    add(make_paper([('350 MILLION DOLLARS', 36), ('FOR FLOW', 32)], 600, 350), 9600, 2515.9, 2, 580.39)
    add(make_paper([('THE SAME IDEA', 36), ('OFFICES TO APARTMENTS', 32)], 600, 350), 9600, 3015.9, -2, 596.43)
    add(make_card(IMG["kibbutz2"], 560), 9600, 3525.8, 2, 597.86)
    add(make_paper([('THE SAME PITCH', 36), ('THE SAME STORY', 32)], 600, 350), 9600, 4035.7, -2, 606.31)
    add(make_card(IMG["wework_bengaluru"], 560), 9600, 4570.7, 2, 611.77)
    add(make_paper([('FLOW: 2.5 BILLION', 36), ('REPORTED', 32)], 600, 350), 9600, 5105.7, -2, 613.20)
    add(make_paper([('A BILLIONAIRE AGAIN', 36), ('ON PAPER', 32)], 600, 350), 9600, 5605.7, 2, 620.06)
    add(make_card(IMG["wework_midtown"], 560), 10300, 407.6, -2, 627.65)
    add(make_paper([('THE S-1 SHOWED', 36), ('NEVER WHAT IT CLAIMED', 32)], 600, 350), 10300, 890.1, 2, 630.00)
    add(make_paper([('BORROWING LONG', 36), ('RENTING SHORT', 32)], 600, 350), 10300, 1390.1, -2, 638.46)
    add(make_paper([('THE INVESTORS WANTED', 36), ('TO BELIEVE IT', 32)], 600, 350), 10300, 1890.1, 2, 646.66)
    add(make_card(IMG["jpmorgan"], 560), 10300, 2588.5, -2, 649.24)
    add(make_paper([('THE RENT WOULD', 36), ('TAKE CARE OF ITSELF', 32)], 600, 350), 10300, 3287.0, 2, 656.94)
    add(make_paper([('A GREAT STORY', 36), ('CANNOT PAY THE RENT', 32)], 600, 350), 10300, 3787.0, -2, 663.47)
    add(make_card(IMG["wework_sf_interior"], 560), 10300, 4322.0, 2, 667.01)
    add(make_paper([('FIFTEEN-YEAR LEASE', 36), ('MONTH-TO-MONTH MEMBERSHIP', 28)], 600, 350), 10300, 4857.0, -2, 673.05)
    add(make_paper([('1.8 BILLION IN', 36), ('1.6 BILLION LOST', 32)], 600, 350), 10300, 5357.0, 2, 678.72)
    add(make_paper([('47 BILLION OWED', 36), ('FOR BUILDINGS IT DID NOT OWN', 28)], 600, 350), 11000, 425.0, -2, 684.84)
    add(make_card(IMG["wework_ba2"], 560), 11000, 1142.3, 2, 685.19)
    add(make_card(IMG["neumann_tc4"], 560), 11000, 1871.6, -2, 691.11)
    add(make_paper([('HE INVENTED', 36), ('A STORY', 32)], 600, 350), 11000, 2383.6, 2, 694.88)
    add(make_paper([('NINE YEARS', 36), ('THE WORLD PAID HIM', 32)], 600, 350), 11000, 2883.6, -2, 696.22)
    add(make_card(IMG["neumann_modi"], 480), 11000, 3503.3, 2, 708.60)
    add(make_paper([('FORTY-SEVEN DAYS', 40)], 600, 350), 11000, 4123.0, -2, 711.12)
    add(make_paper([('ASK TO SEE', 36), ('THE NUMBERS FIRST', 32)], 600, 350), 11000, 4623.0, 2, 725.04)
    # no KILLED stamps in this film (no one was killed — the story is a
    # business collapse, not a murder).
    return [
           ]

SHAKE_TIMES = ()  # no stamps in this film (no one was killed)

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
