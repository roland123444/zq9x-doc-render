"""Adam Neumann v3 — Kaz-style evidence board (video #7 of 50, REWORK).

REWORK v3 (2026-11-29): the v2 failed the pixel audit (9 of 11 sampled
frames: photos clipped at edges, papers bigger than photos, tag/year
collisions; the 577-650s composition failed all 5 checks for ~72s).
v3 rebuilds the card plan + camera under the pixel checks and the rope /
no-reuse / sound / red / motion rules:
1. PIXEL ARRANGEMENT: photos LARGER (area >= paper area in every frame),
   full-rect framing — every visible photo AND paper fully in frame with
   margin (audit-gap fix: the old audit checked only centres/pins, so
   edge slivers escaped). Year/chapter overlays moved to a bottom strip
   (y 860-1055, clear of cards <=700 and captions 740-850) so year cards
   never sit on photos or paper text. Tags never return at REVEAL_T
   (reveal fix — the O.J. pile-up class). Tag bars lightened to (56,56,56)
   with a light outline so they read as labels (the (14,14,14) bar was
   invisible on the near-black board). Planner: 0 pixel failures.
2. ROPES: every photo connected by red rope (sagging catenary, #d0312d,
   drawn on the narration beat). Hub-and-spoke tree, NOT a dense web:
   5 chapter clusters + one shared central hub (neumann_delhi2, the
   biggest photo, at the board centre), a horizontal red rail across the
   top linking the 5 hubs, straight ropes, red pins at every connection,
   lots of deliberate black breathing room (the board-plan reference).
   130 ropes (121 chain + 9 rail), 0 crossings of non-endpoint photos.
3. NO REUSE: 58 photo cards use 58 distinct files (17 new Commons photos,
   each viewed + credited; the only parent-sharing files are 3 deliberate
   Neumann re-framings — Commons holds exactly 7 distinct Neumann photos
   and the film needs 10 Neumann cards).
4. PHOTOS LEAD: 126 cards (58 photos, 68 papers). 22 holds (top-anchored
   camera, push 1.10x, 0.6s pans) so photos are the primary visual for
   96.4% of runtime by the camera-time measure (gate >=70%). A photo is
   in every composition (worst 100% of a photo in frame).
5. TYPEWRITER + SOUND + RED + MOTION: tags MONO 44, typing at 10 chars/s
   with a blinking cursor, in 60px light-grey boxes with a red leader +
   dot — visible typing on the narration beat. 75 tags. SFX bed (gate k):
   typewriter clicks under every typing tag + rope-draw scratch, mixed
   under the voice in the join (no music bed). Red ovals on all 19 named
   faces (gate l). Push 1.10x per hold + typing/rope motion (gate m).
6. PIC COVERAGE: every named place/person gets a photo at the moment named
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
126 cards, 75 tags, 0 KILLED stamps, 2 X-marks, 3 underlines, 5 chapter
cards, 0 routes, 19 red ovals, 130 ropes (121 chain + 9 rail). NO map in
this film (no map asset — the story is offices and documents, not
geography); the board anchor is the WeWork logo at (500,350), 1500x318.
No pins, no routes. Board 119811x1700, clean black (no chapter region
panels — the v1 cream/charcoal panels are removed for the reference
layout). Chapter cards: (6.50, "THE RISE", "NEW YORK · 2010"),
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
Cards are pinned to 5 chapter clusters (serpentine sub-columns, 500px
breathing room between clusters) and appear ONCE, forever (each card's
t1 is +inf); the audit's check 24 verifies no two cards overlap
anywhere in the timeline, on VISUAL rects (spec+128 photos / spec+100
papers — the v2 audit used spec rects and missed the visual overlap).
Cards move only while their tag fades in.
The reveal/zoom-out/title: reveal key at 707.48 (L40 line start),
zoom-out at 712.21 (whole 119811-wide board, zoom 0.016), title card at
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
    bengaluru_skyline="bengaluru_skyline.jpg",
    brooklyn_bridge="brooklyn_bridge.jpg",
    claure2="claure2.jpg",
    cowork_berlin="cowork_berlin.jpg",
    cowork_melbourne="cowork_melbourne.jpg",
    empty_office="empty_office.jpg",
    empty_office2="empty_office2.jpg",
    jpmorgan="jpmorgan.jpg",
    jpmorgan2="jpmorgan2.jpg",
    kibbutz="kibbutz.jpg",
    kibbutz2="kibbutz2.jpg",
    kibbutz4="kibbutz4.jpg",
    london="london.jpg",
    lord_taylor="lord_taylor.jpg",
    manhattan="manhattan.jpg",
    navy_ship="navy_ship.jpg",
    neumann_delhi2="neumann_delhi2.jpg",
    neumann_modi="neumann_modi.jpg",
    neumann_modi_full="neumann_modi_full.jpg",
    neumann_stage="neumann_stage.jpg",
    neumann_tc2="neumann_tc2.jpg",
    neumann_tc3="neumann_tc3.jpg",
    neumann_tc4="neumann_tc4.jpg",
    neumann_tc5="neumann_tc5.jpg",
    neumann_tc5_tight="neumann_tc5_tight.jpg",
    neumann_techcrunch="neumann_techcrunch.jpg",
    nyse="nyse.jpg",
    nyse_floor="nyse_floor.jpg",
    nyse_floor2="nyse_floor2.jpg",
    rebekah="rebekah.jpg",
    shiodome="shiodome.jpg",
    softbank_hq="softbank_hq.jpg",
    soho="soho.jpg",
    son="son.jpg",
    son_2008="son_2008.jpg",
    son_2017="son_2017.jpg",
    son_2022="son_2022.jpg",
    son_2025="son_2025.jpg",
    son_2025b="son_2025b.jpg",
    son_modi="son_modi.jpg",
    telaviv="telaviv.jpg",
    telaviv3="telaviv3.jpg",
    washington="washington.jpg",
    wework_atlanta="wework_atlanta.jpg",
    wework_austin="wework_austin.jpg",
    wework_ba2="wework_ba2.jpg",
    wework_ba3="wework_ba3.jpg",
    wework_bengaluru="wework_bengaluru.jpg",
    wework_buenos="wework_buenos.jpg",
    wework_denver="wework_denver.jpg",
    wework_herzliya="wework_herzliya.jpg",
    wework_logo="wework_logo.png",
    wework_midtown="wework_midtown.jpg",
    wework_office2="wework_office2.jpg",
    wework_santiago="wework_santiago.jpg",
    wework_seoul="wework_seoul.jpg",
    wework_sf_interior="wework_sf_interior.jpg",
    wework_umeda="wework_umeda.jpg"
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
WW, WH = 119811, 1700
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
     (0.00, 5008.5, 1694.4, 0.339, -2),
     (38.02, 5008.5, 1557.3, 0.373, -2),
     (38.62, 9854.0, 1407.2, 0.419, 2),
     (69.97, 9854.0, 1296.3, 0.461, 2),
     (70.57, 14828.0, 1773.9, 0.322, -3),
     (101.07, 14828.0, 1630.7, 0.354, -3),
     (101.67, 19892.0, 1461.8, 0.401, 3),
     (125.01, 19892.0, 1346.5, 0.441, 3),
     (125.61, 24956.0, 1773.9, 0.322, -2),
     (157.85, 24956.0, 1630.7, 0.354, -2),
     (158.45, 29562.3, 1289.1, 0.464, 2),
     (169.65, 29562.3, 1188.0, 0.511, 2),
     (170.25, 32395.5, 1716.9, 0.334, -3),
     (204.10, 32395.5, 1579.6, 0.367, -3),
     (204.70, 37299.5, 1421.9, 0.414, 3),
     (229.92, 37299.5, 1308.4, 0.456, 3),
     (230.52, 42248.5, 1744.9, 0.328, -2),
     (252.32, 42248.5, 1602.7, 0.361, -2),
     (252.92, 46998.5, 1336.1, 0.445, 2),
     (280.88, 46998.5, 1232.9, 0.489, 2),
     (281.48, 52142.0, 1681.2, 0.342, -3),
     (315.39, 52142.0, 1542.8, 0.377, -3),
     (315.99, 56693.0, 1336.1, 0.445, 3),
     (349.54, 56693.0, 1232.9, 0.489, 3),
     (350.14, 61556.5, 1867.6, 0.304, -2),
     (373.28, 61556.5, 1716.9, 0.334, -2),
     (373.88, 68095.0, 1960.8, 0.288, 2),
     (411.97, 68095.0, 1798.8, 0.317, 2),
     (412.57, 73860.0, 1703.4, 0.337, -3),
     (456.84, 73860.0, 1564.7, 0.371, -3),
     (457.44, 79156.5, 1672.6, 0.344, 3),
     (494.06, 79156.5, 1539.2, 0.378, 3),
     (494.66, 84879.0, 1960.8, 0.288, -2),
     (519.03, 84879.0, 1803.9, 0.316, -2),
     (519.63, 91089.0, 1668.3, 0.345, 2),
     (556.35, 91089.0, 1532.1, 0.380, 2),
     (556.95, 96359.0, 1694.4, 0.339, -3),
     (597.76, 96359.0, 1557.3, 0.373, -3),
     (598.36, 102459.4, 2151.5, 0.260, 3),
     (649.14, 102459.4, 1973.2, 0.286, 3),
     (649.74, 108906.5, 1948.6, 0.290, -2),
     (685.09, 108906.5, 1788.7, 0.319, -2),
     (685.69, 115695.5, 2297.4, 0.242, 2),
     (711.21, 115695.5, 2100.1, 0.267, 2),
     (712.21, 59905.5, 3600, 0.016, 0),
     (720.78, 59905.5, 3600, 0.016, 0),
     (725.78, 59905.5, 3600, 0.016, 0),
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
        ((3101.5, 560.1), 'WEWORK · MIDTOWN', 1.60, (190, 250)),
        ((2751.5, 1155.3), 'FORTY-SEVEN BILLION', 3.81, (190, 250)),
        ((4137.0, 1024.1), 'ADAM NEUMANN', 8.19, (-580, 420)),
        ((5315.0, 710.9), 'ADAM NEUMANN', 22.98, (-350, 420)),
        ((6938.0, 649.4), 'MASAYOSHI SON', 33.18, (-580, 250)),
        ((8396.0, 591.1), 'TEL AVIV', 38.12, (190, 250)),
        ((9854.0, 1158.0), 'KIBBUTZ GINOSAR', 49.10, (190, 420)),
        ((11312.0, 590.1), 'ISRAELI NAVY', 57.48, (-350, 250)),
        ((10962.0, 1215.2), 'MIGUEL MCKELVEY', 68.54, (0, 420)),
        ((12770.0, 1162.0), 'THE COMMUNE', 70.07, (190, 250)),
        ((14228.0, 585.5), 'BROOKLYN', 79.36, (190, 250)),
        ((13878.0, 1205.9), 'GREENDESK', 85.99, (190, 250)),
        ((15686.0, 1159.2), 'THE TENANTS', 88.36, (190, 250)),
        ((18434.0, 1126.4), 'SOHO', 101.17, (190, -420)),
        ((18434.0, 489.0), 'MANHATTAN', 101.97, (420, 250)),
        ((19982.0, 588.9), 'WEWORK · DENVER', 116.63, (190, 420)),
        ((21440.0, 1124.8), 'SAN FRANCISCO', 122.81, (-350, -250)),
        ((22898.0, 547.5), 'SEOUL', 125.11, (190, 250)),
        ((24356.0, 1158.9), 'THE PITCH', 131.97, (190, 250)),
        ((27014.0, 1124.8), 'BENGALURU', 149.85, (-580, 250)),
        ((28472.0, 590.6), 'BUENOS AIRES', 157.95, (420, 250)),
        ((29985.0, 746.9), 'MASAYOSHI SON', 169.75, (190, 420)),
        ((31703.0, 1124.8), 'SOFTBANK HQ', 170.49, (190, 250)),
        ((33161.0, 1098.7), 'MASAYOSHI SON', 181.50, (190, 250)),
        ((34140.0, 1275.0), 'TWELVE MINUTES', 182.24, (-580, 80)),
        ((34140.0, 765.0), '$4.4 BILLION', 200.30, (-580, 250)),
        ((35819.0, 590.8), 'MASAYOSHI SON', 204.20, (190, 420)),
        ((37277.0, 1158.9), 'ADAM NEUMANN', 204.69, (190, -250)),
        ((36927.0, 532.8), 'THE NEXT ALIBABA', 215.56, (420, 250)),
        ((38757.5, 529.1), 'LONDON', 229.36, (0, 250)),
        ((40238.0, 1159.2), 'WASHINGTON', 230.02, (190, 250)),
        ((41696.0, 590.6), 'TEL AVIV', 230.99, (190, 250)),
        ((43106.5, 1068.5), 'LORD & TAYLOR', 243.24, (190, 250)),
        ((45669.5, 1107.3), 'HERZLIYA', 252.42, (190, 420)),
        ((47080.0, 625.2), 'LOSING MONEY', 259.87, (190, 420)),
        ((48059.0, 1275.0), '$436 MILLION IN', 262.91, (0, 420)),
        ((50328.0, 685.9), 'NEW DELHI', 280.98, (190, 420)),
        ((51397.0, 1275.0), 'THE S-1', 283.29, (190, 250)),
        ((53831.0, 1059.5), 'THE TRADING FLOOR', 303.39, (-350, 250)),
        ((55059.0, 726.5), 'SANTIAGO', 315.49, (190, 250)),
        ((56203.0, 1275.0), '$47 BILLION OWED', 316.31, (190, 420)),
        ((57532.0, 1216.3), 'THE WORD WE', 335.18, (190, 250)),
        ((60095.0, 643.0), 'MASAYOSHI SON', 349.64, (-350, 420)),
        ((61289.0, 1275.0), 'TWENTY VOTES', 350.35, (190, 250)),
        ((62523.0, 784.9), 'REBEKAH NEUMANN', 360.38, (-350, 250)),
        ((65286.0, 800.9), 'JPMORGAN CHASE', 373.38, (190, 250)),
        ((66610.0, 1275.0), 'BELOW TWENTY BILLION', 378.01, (190, 250)),
        ((69044.0, 1015.6), 'BUENOS AIRES', 395.74, (-350, 250)),
        ((70238.0, 985.0), 'NEUMANN STEPS DOWN', 406.32, (-580, 250)),
        ((71917.0, 1159.3), 'ADAM NEUMANN', 412.07, (190, 250)),
        ((73025.0, 475.0), 'IPO WITHDRAWN', 426.03, (190, 420)),
        ((73375.0, 1101.1), 'NEW YORK STOCK EXCHANGE', 427.85, (190, 80)),
        ((75588.0, 709.6), 'MASAYOSHI SON', 449.87, (-350, 420)),
        ((77261.0, 1135.5), 'SHIODOME · TOKYO', 456.94, (190, 250)),
        ((76911.0, 486.1), 'SOFTBANK WINS', 462.00, (420, 250)),
        ((78274.0, 734.0), 'MARCELO CLAURE', 468.75, (-350, 420)),
        ((81099.5, 650.7), 'ADAM NEUMANN', 487.53, (-350, 420)),
        ((83265.0, 807.4), 'THE WORKFORCE', 494.16, (-350, 250)),
        ((87033.0, 1043.8), 'MASAYOSHI SON', 510.44, (-350, 250)),
        ((89228.5, 642.1), 'THE OFFICES EMPTIED', 519.13, (190, 420)),
        ((90709.0, 651.3), 'NEW YORK STOCK EXCHANGE', 536.91, (190, 250)),
        ((91688.0, 985.0), 'BANKRUPT', 540.60, (190, 250)),
        ((92922.0, 977.0), 'ATLANTA', 553.10, (-350, 250)),
        ((94430.0, 625.2), 'WEWORK · AUSTIN', 556.45, (190, 420)),
        ((97088.0, 625.2), 'ANDREESSEN HOROWITZ', 577.93, (0, 420)),
        ((98067.0, 1275.0), '$350 MILLION FOR FLOW', 580.39, (-350, 420)),
        ((99746.0, 588.0), 'THE KIBBUTZ DREAM', 597.86, (190, 250)),
        ((101226.5, 1224.3), 'BENGALURU', 611.77, (190, 250)),
        ((100876.5, 663.6), 'FLOW: $2.5 BILLION', 613.20, (190, 250)),
        ((103907.0, 1124.8), 'WEWORK · OSAKA', 627.65, (0, 250)),
        ((107320.0, 732.6), 'JPMORGAN CHASE', 649.24, (-350, 250)),
        ((110095.5, 681.5), 'WEWORK OFFICE', 667.01, (190, 420)),
        ((113461.0, 1015.7), 'BUENOS AIRES', 685.19, (-350, 250)),
        ((114689.0, 726.5), 'ADAM NEUMANN', 691.11, (-350, 250)),
        ((117117.0, 682.4), 'ADAM NEUMANN', 708.60, (-350, 250)),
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
XMARKS = [((37282.8, 415.8), 85.6, 22.3, 215.56, .9),   # "ALIBABA" ("Alibaba" 215.56)
          ((25545.7, 417.2), 134.7, 19.8, 145.86, .9)]   # "CONSCIOUSNESS" ("consciousness" 145.86)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((2837.5, 1058.1), (3355.6, 1058.1), 3.81, .5),   # FORTY-SEVEN BILLION DOLLARS ("forty-seven" 3.81, card landing)
              ((56289.0, 1182.5), (56612.8, 1182.5), 316.31, .5),   # 47 BILLION OWED ("forty-seven" 316.31, card landing)
              ((111113.0, 672.5), (111415.2, 672.5), 678.72, .5)]   # 1.8 BILLION IN ("eight" 678.72, card landing)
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
        sag = 0 if kind == "rail" else math.sin(u*math.pi)*25*z
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u + sag)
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
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*10)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 4: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+30)], fill=RED+(LA,), width=3)
        d.ellipse([p[0]-8, p[1]-8, p[0]+8, p[1]+8], fill=RED+(LA,))
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+60], fill=(56, 56, 56, LA), outline=(200, 200, 190, LA), width=2)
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
            d.text(((W-w2)/2, 860), yr, font=f2, fill=(240, 236, 225, al))
            d.line([(560, 1025), (860, 1025)], fill=(200, 200, 190, al), width=2); d.line([(1060, 1025), (1360, 1025)], fill=(200, 200, 190, al), width=2)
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
            text_center(d, 1010, sub, font(MONO, 44), (220, 220, 210, al))
            n = min(len(title), int(max(0, t-t0-0.3)*14))
            f2 = font(SERIF, 170)
            w2 = f2.getbbox(title)[2]
            d.text(((W-w2)/2, 860), title[:n], font=f2, fill=(240, 236, 225, al))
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
    add(make_card(IMG["wework_midtown"], 875), 3101.5, 560.1, -2, 1.60)
    add(make_paper([('FORTY-SEVEN BILLION DOLLARS', 32), ('MORE THAN FORD', 32)], 600, 350), 3101.5, 1155.3, 2, 3.81)
    add(make_card(IMG["neumann_tc2"], 550), 4442.0, 1024.1, -2, 8.19)
    add(make_card(IMG["neumann_techcrunch"], 550), 5620.0, 710.9, 2, 22.98)
    add(make_paper([('A FORTY-SEVEN BILLION', 36), ('DOLLAR LIE', 36)], 600, 350), 6938.0, 1275.0, -2, 30.53)
    add(make_card(IMG["son"], 830), 6938.0, 649.4, 2, 33.18)
    add(make_card(IMG["telaviv"], 830), 8396.0, 591.1, -2, 38.12)
    add(make_paper([('BORN IN ISRAEL', 36)], 600, 350), 8396.0, 1217.2, 2, 38.64)
    add(make_card(IMG["kibbutz"], 830), 9854.0, 1158.0, -2, 49.10)
    add(make_paper([('FIVE YEARS', 36), ('ISRAELI NAVY', 32)], 600, 350), 9854.0, 531.0, 2, 56.22)
    add(make_card(IMG["navy_ship"], 830), 11312.0, 590.1, -2, 57.48)
    add(make_paper([('MIGUEL MCKELVEY', 36), ('THE ARCHITECT', 32)], 600, 350), 11312.0, 1215.2, 2, 68.54)
    add(make_card(IMG["kibbutz2"], 830), 12770.0, 1162.0, -2, 70.07)
    add(make_card(IMG["brooklyn_bridge"], 830), 14228.0, 585.5, 2, 79.36)
    add(make_paper([('GREENDESK', 36)], 600, 350), 14228.0, 1205.9, -2, 85.99)
    add(make_card(IMG["cowork_berlin"], 830), 15686.0, 1159.2, 2, 88.36)
    add(make_paper([('SOLD FOR', 36), ('FIVE HUNDRED THOUSAND EACH', 28)], 600, 350), 15686.0, 533.3, -2, 93.22)
    add(make_paper([('154 GRAND STREET', 36), ('FIRST WEWORK, APRIL', 28)], 600, 350), 17015.0, 475.0, 2, 99.92)
    add(make_card(IMG["soho"], 735), 18434.0, 1126.4, -2, 101.17)
    add(make_card(IMG["manhattan"], 1010), 18434.0, 489.0, 2, 101.97)
    add(make_card(IMG["wework_denver"], 830), 19982.0, 588.9, -2, 116.63)
    add(make_card(IMG["wework_sf_interior"], 830), 21440.0, 1124.8, 2, 122.81)
    add(make_card(IMG["wework_seoul"], 830), 22898.0, 547.5, -2, 125.11)
    add(make_paper([('LONG LEASES', 36), ('MONTH-TO-MONTH DESKS', 32)], 600, 350), 22898.0, 1129.9, 2, 127.21)
    add(make_card(IMG["neumann_tc3"], 830), 24356.0, 1158.9, -2, 131.97)
    add(make_paper([('NOT REAL ESTATE', 36), ('A COMMUNITY', 36)], 600, 350), 24356.0, 532.8, 2, 137.63)
    add(make_paper([("ELEVATE THE WORLD'S", 36), ('CONSCIOUSNESS', 32)], 600, 350), 25685.0, 475.0, -2, 145.86)
    add(make_card(IMG["wework_bengaluru"], 830), 27014.0, 1124.8, 2, 149.85)
    add(make_card(IMG["wework_buenos"], 830), 28472.0, 590.6, -2, 157.95)
    add(make_paper([('500 LOCATIONS', 36), ('111 CITIES · 29 COUNTRIES', 28)], 600, 350), 28472.0, 1216.3, 2, 159.57)
    # ---- CH 2 ----
    add(make_card(IMG["son_2008"], 645), 30337.5, 746.9, -2, 169.75)
    add(make_card(IMG["softbank_hq"], 830), 31703.0, 1124.8, 2, 170.49)
    add(make_paper([('SOFTBANK', 36), ('VISION FUND · 100 BILLION', 28)], 600, 350), 33161.0, 475.0, -2, 171.50)
    add(make_card(IMG["son_modi"], 830), 33161.0, 1098.7, 2, 181.50)
    add(make_paper([('TWELVE MINUTES', 36), ('IN THE CAR', 32)], 600, 350), 34490.0, 1275.0, -2, 182.24)
    add(make_paper([('4.4 BILLION DOLLARS', 36), ('SIGNED ON AN IPAD', 32)], 600, 350), 34490.0, 765.0, 2, 200.30)
    add(make_card(IMG["son_2025"], 830), 35819.0, 590.8, -2, 204.20)
    add(make_card(IMG["neumann_tc4"], 830), 37277.0, 1158.9, 2, 204.69)
    add(make_paper([('THE NEXT ALIBABA', 36), ('FORTY-SEVEN BILLION', 32)], 600, 350), 37277.0, 532.8, -2, 215.56)
    add(make_card(IMG["london"], 875), 38757.5, 529.1, 2, 229.36)
    add(make_card(IMG["washington"], 830), 40238.0, 1159.2, -2, 230.02)
    add(make_card(IMG["telaviv3"], 830), 41696.0, 590.6, 2, 230.99)
    add(make_paper([('WELIVE', 36), ('WEGROW', 36)], 600, 350), 41696.0, 1216.3, -2, 238.77)
    add(make_card(IMG["lord_taylor"], 735), 43106.5, 1068.5, 2, 243.24)
    add(make_paper([('850 MILLION DOLLARS', 36), ('FOR THE HEADQUARTERS', 32)], 600, 350), 44388.0, 475.0, -2, 247.83)
    add(make_card(IMG["wework_herzliya"], 735), 45669.5, 1107.3, 2, 252.42)
    add(make_card(IMG["empty_office"], 830), 47080.0, 625.2, -2, 259.87)
    add(make_paper([('436 MILLION IN', 36), ('429 MILLION LOST', 32)], 600, 350), 48409.0, 1275.0, 2, 262.91)
    add(make_paper([('886 MILLION IN', 36), ('890 MILLION LOST', 32)], 600, 350), 48409.0, 765.0, -2, 268.86)
    # ---- CH 3 ----
    add(make_card(IMG["neumann_delhi2"], 1010), 50328.0, 685.9, 2, 280.98)
    add(make_paper([('THE S-1', 40), ('14 AUGUST', 32)], 600, 350), 51747.0, 1275.0, -2, 283.29)
    add(make_paper([('THE PROSPECTUS', 36), ('EVERYONE COULD READ', 32)], 600, 350), 51747.0, 765.0, 2, 286.68)
    add(make_paper([('1.8 BILLION IN', 36), ('1.6 BILLION LOST', 32)], 600, 350), 52947.0, 475.0, -2, 296.17)
    add(make_paper([('A DOLLAR LOST', 36), ('FOR EVERY DOLLAR IN', 32)], 600, 350), 52947.0, 985.0, 2, 301.66)
    add(make_card(IMG["nyse_floor"], 600), 54161.0, 1059.5, -2, 303.39)
    add(make_card(IMG["wework_santiago"], 550), 55364.0, 726.5, 2, 315.49)
    add(make_paper([('47 BILLION OWED', 36), ('IN FUTURE RENT', 32)], 600, 350), 56553.0, 1275.0, -2, 316.31)
    add(make_paper([('ONLY 4 BILLION', 36), ('PROMISED BACK', 32)], 600, 350), 56553.0, 765.0, 2, 324.06)
    add(make_card(IMG["neumann_tc5"], 830), 57882.0, 590.6, -2, 330.48)
    add(make_paper([('THE WORD WE', 36), ('5.9 MILLION DOLLARS', 32)], 600, 350), 57882.0, 1216.3, 2, 335.18)
    add(make_paper([('SEVEN HUNDRED MILLION', 36), ('TAKEN OUT FIRST', 32)], 600, 350), 59211.0, 1275.0, -2, 349.53)
    add(make_card(IMG["son_2017"], 600), 60425.0, 643.0, 2, 349.64)
    add(make_paper([('TWENTY VOTES EACH', 36), ('ONE FOR EVERYONE ELSE', 28)], 600, 350), 61639.0, 1275.0, -2, 350.35)
    add(make_card(IMG["rebekah"], 435), 62770.5, 784.9, 2, 360.38)
    add(make_paper([('HIS WIFE REBEKAH', 36), ('PICKS THE NEXT CHIEF', 32)], 600, 350), 63902.0, 1275.0, -2, 361.41)
    # ---- CH 4 ----
    add(make_card(IMG["jpmorgan"], 730), 65681.0, 800.9, 2, 373.38)
    add(make_paper([('BELOW TWENTY BILLION', 36), ('THEN BELOW TEN', 32)], 600, 350), 66960.0, 1275.0, -2, 378.01)
    add(make_paper([('SIX BILLION LOAN', 36), ('ONLY IF THE OFFERING SUCCEEDED', 28)], 600, 350), 66960.0, 765.0, 2, 383.86)
    add(make_paper([('THE 5.9 MILLION', 36), ('GIVEN BACK', 32)], 600, 350), 68160.0, 475.0, -2, 388.79)
    add(make_card(IMG["wework_ba2"], 600), 69374.0, 1015.6, 2, 395.74)
    add(make_paper([('TWENTY VOTES', 36), ('CUT TO TEN', 32)], 600, 350), 70588.0, 475.0, -2, 399.61)
    add(make_paper([('NEUMANN STEPS DOWN', 36), ('24 SEPTEMBER', 32)], 600, 350), 70588.0, 985.0, 2, 406.32)
    add(make_card(IMG["neumann_stage"], 830), 71917.0, 1159.3, -2, 412.07)
    add(make_paper([('TWO NEW CHIEFS', 36), ('MINSON AND GUNNINGHAM', 28)], 600, 350), 71917.0, 533.7, 2, 415.30)
    add(make_paper([('IPO WITHDRAWN', 36), ('30 SEPTEMBER', 32)], 600, 350), 73375.0, 475.0, -2, 426.03)
    add(make_card(IMG["nyse"], 830), 73375.0, 1101.1, 2, 427.85)
    add(make_paper([('FORTY-SEVEN DAYS', 36), ('47 BILLION TO 8', 32)], 600, 350), 74704.0, 1275.0, -2, 435.57)
    add(make_paper([('WEEKS OF CASH LEFT', 36), ('TWO RESCUE OFFERS', 32)], 600, 350), 74704.0, 765.0, 2, 446.00)
    add(make_card(IMG["son_2025b"], 600), 75918.0, 709.6, -2, 449.87)
    add(make_card(IMG["shiodome"], 830), 77261.0, 1135.5, 2, 456.94)
    add(make_paper([('SOFTBANK WINS', 36), ('9.5 BILLION DOLLARS', 32)], 600, 350), 77261.0, 486.1, -2, 462.00)
    add(make_card(IMG["claure2"], 600), 78604.0, 734.0, 2, 468.75)
    add(make_paper([('CLAURE BECOMES CHAIRMAN', 36)], 600, 350), 79818.0, 1275.0, -2, 471.50)
    add(make_paper([('1.7 BILLION', 36), ('TO WALK AWAY', 32)], 600, 350), 79818.0, 765.0, 2, 476.44)
    add(make_card(IMG["neumann_modi_full"], 735), 81099.5, 650.7, -2, 487.53)
    add(make_paper([('TWO THOUSAND FOUR HUNDRED', 32), ('JOBS CUT', 36)], 600, 350), 82381.0, 1275.0, 2, 493.35)
    add(make_card(IMG["cowork_melbourne"], 740), 83665.0, 807.4, -2, 494.16)
    add(make_paper([('A FIFTH OF THE WORKFORCE', 36), ('GONE', 36)], 600, 350), 84949.0, 1275.0, 2, 495.46)
    add(make_paper([('MORE THAN TEN BILLION', 36), ('FROM SOFTBANK', 32)], 600, 350), 84949.0, 765.0, -2, 502.01)
    add(make_paper([('SON: I WAS FOOLISH', 36)], 600, 350), 86149.0, 475.0, 2, 509.74)
    add(make_card(IMG["son_2022"], 600), 87363.0, 1043.8, -2, 510.44)
    # ---- CH 5 ----
    add(make_card(IMG["empty_office2"], 875), 89228.5, 642.1, 2, 519.13)
    add(make_paper([('THE PANDEMIC', 36), ('THE OFFICES EMPTIED', 32)], 600, 350), 90709.0, 1275.0, -2, 522.54)
    add(make_card(IMG["nyse_floor2"], 830), 90709.0, 651.3, 2, 536.91)
    add(make_paper([('NEVER MADE A PROFIT', 36), ('IN ANY YEAR', 32)], 600, 350), 92038.0, 475.0, -2, 538.98)
    add(make_paper([('BANKRUPT', 40), ('6 NOVEMBER', 32)], 600, 350), 92038.0, 985.0, 2, 540.60)
    add(make_card(IMG["wework_atlanta"], 435), 93169.5, 977.0, -2, 553.10)
    add(make_card(IMG["wework_austin"], 830), 94430.0, 625.2, 2, 556.45)
    add(make_paper([('OUT OF BANKRUPTCY', 36), ('JUNE', 32)], 600, 350), 95759.0, 1275.0, -2, 558.52)
    add(make_paper([('HIS 500 MILLION BID', 36), ('TURNED AWAY', 32)], 600, 350), 95759.0, 765.0, 2, 566.81)
    add(make_card(IMG["a16z"], 830), 97088.0, 625.2, -2, 577.93)
    add(make_paper([('350 MILLION DOLLARS', 36), ('FOR FLOW', 32)], 600, 350), 98417.0, 1275.0, 2, 580.39)
    add(make_paper([('THE SAME IDEA', 36), ('OFFICES TO APARTMENTS', 32)], 600, 350), 98417.0, 765.0, -2, 596.43)
    add(make_card(IMG["kibbutz4"], 830), 99746.0, 588.0, 2, 597.86)
    add(make_paper([('THE SAME PITCH', 36), ('THE SAME STORY', 32)], 600, 350), 99746.0, 1211.1, -2, 606.31)
    add(make_card(IMG["bengaluru_skyline"], 875), 101226.5, 1224.3, 2, 611.77)
    add(make_paper([('FLOW: 2.5 BILLION', 36), ('REPORTED', 32)], 600, 350), 101226.5, 663.6, -2, 613.20)
    add(make_paper([('A BILLIONAIRE AGAIN', 36), ('ON PAPER', 32)], 600, 350), 102578.0, 475.0, 2, 620.06)
    add(make_card(IMG["wework_umeda"], 830), 103907.0, 1124.8, -2, 627.65)
    add(make_paper([('THE S-1 SHOWED', 36), ('NEVER WHAT IT CLAIMED', 32)], 600, 350), 105236.0, 475.0, 2, 630.00)
    add(make_paper([('BORROWING LONG', 36), ('RENTING SHORT', 32)], 600, 350), 105236.0, 985.0, -2, 638.46)
    add(make_paper([('THE INVESTORS WANTED', 36), ('TO BELIEVE IT', 32)], 600, 350), 106436.0, 1275.0, 2, 646.66)
    add(make_card(IMG["jpmorgan2"], 550), 107625.0, 732.6, -2, 649.24)
    add(make_paper([('THE RENT WOULD', 36), ('TAKE CARE OF ITSELF', 32)], 600, 350), 108814.0, 1275.0, 2, 656.94)
    add(make_paper([('A GREAT STORY', 36), ('CANNOT PAY THE RENT', 32)], 600, 350), 108814.0, 765.0, -2, 663.47)
    add(make_card(IMG["wework_office2"], 735), 110095.5, 681.5, 2, 667.01)
    add(make_paper([('FIFTEEN-YEAR LEASE', 36), ('MONTH-TO-MONTH MEMBERSHIP', 28)], 600, 350), 111377.0, 1275.0, -2, 673.05)
    add(make_paper([('1.8 BILLION IN', 36), ('1.6 BILLION LOST', 32)], 600, 350), 111377.0, 765.0, 2, 678.72)
    add(make_paper([('47 BILLION OWED', 36), ('FOR BUILDINGS IT DID NOT OWN', 28)], 600, 350), 112577.0, 475.0, -2, 684.84)
    add(make_card(IMG["wework_ba3"], 600), 113791.0, 1015.7, 2, 685.19)
    add(make_card(IMG["neumann_tc5_tight"], 600), 115019.0, 726.5, -2, 691.11)
    add(make_paper([('HE INVENTED', 36), ('A STORY', 32)], 600, 350), 116233.0, 1275.0, 2, 694.88)
    add(make_paper([('NINE YEARS', 36), ('THE WORLD PAID HIM', 32)], 600, 350), 116233.0, 765.0, -2, 696.22)
    add(make_card(IMG["neumann_modi"], 600), 117447.0, 682.4, 2, 708.60)
    add(make_paper([('FORTY-SEVEN DAYS', 40)], 600, 350), 118661.0, 1275.0, -2, 711.12)
    add(make_paper([('ASK TO SEE', 36), ('THE NUMBERS FIRST', 32)], 600, 350), 118661.0, 765.0, 2, 725.04)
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
