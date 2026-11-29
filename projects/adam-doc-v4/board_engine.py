"""Adam Neumann v4 — Kaz-style evidence board (video #7 of 50, REWORK v4).

REWORK v4 (2026-11-29): the user rejected v3 ("Totally wrong no movement
no camera movement etc pictures small on screen I can't even see") and
the pixel audit agreed — photos 10-20% of frame, no felt motion, ropes
hairlines/absent, no red ovals, bottom 50-85% bare black. Root cause: v3's
board was a 119811x1700 STRIP (70:1). v4 rebuilds board + camera from
scratch on a COMPACT 21600x11000 board (1.96:1): 29 clusters x 2 photos
in a 6x5 snake grid, hub-and-spoke ropes + top rails + row-transition
rails, one shared hub per cluster, straight ropes, red pins at every
connection, breathing room (the board-plan reference).
1. PHOTOS BIG (gate n): every photo 1500 world wide; subject photo
   >=768px (40% of 1920) in every cluster hold, measured in pixels.
   33 photos with aspect >0.70 are CROPPED to landscape ar 0.70
   (face-safe bands, verified by eye — no decapitation); they stay real
   photos, never generated. Papers use MEASURED widths (max line + 72).
2. CAMERA ALWAYS MOVING (gates o/m): every hold drifts ~95 world
   horizontally (50+ screen px over the hold, >=10px per 5s at the mid);
   0.6s pans between clusters. NO wide holds (removed 2026-11-29, audit
   fix): the 1-row chapter wides cut neighbouring-row photos at the
   frame edges (gate f/C1) — no 1-row wide can be C1-clean on this
   board (width needs z<=0.278, neighbour exclusion needs z>=0.379).
   Chapter cards still overlay at the same times, on cluster holds.
   Push is ~0 by design: the vertical packing (photos big + papers'
   text clear of captions) leaves no headroom for a push, so the drift
   IS the motion — gate m is push OR drift.
3. ROPES THICK + VISIBLE (gate p): 105 ropes (29 spokes + 72 rail
   segments + 4 transition rails), drawn max(7, 16*z) px (~8px at hold
   zooms), pins radius 9. Every photo degree >=1, one component.
4. RED OVALS VISIBLE (gate q): 75 ovals (one per tag, on the tag's
   photo, 62% half-extents), drawn max(5, 12*z) px.
5. CAPTIONS + YEARS: papers' text bottom <=750 screen px (real caption
   pixels are y 761-823); year zone (860-1055) clear of photos (full
   rect) and paper text; tags fade 7s after their own t0 and NEVER
   return at the reveal (reveal fix). Tag bars (56,56,56) + outline.
6. NO STACKING: 0 card overlaps over the whole timeline (rot 0 for
   every card and key — rotation eats the vertical slack that (n) +
   caption clearance jointly need).
126 cards (58 photos, 68 papers), 75 tags, 0 KILLED stamps, 2 X-marks,
3 underlines, 5 chapter cards, 0 routes, 75 red ovals, 105 ropes.
NO map in this film; the board anchor is the WeWork logo in the empty
slot (row 5, col 6) at (19050,9741), 1500x318. No pins, no routes.
Film time is VOICE time: DUR 725.78 (21,773 frames @30fps). No
warning/disclaimer cards at the front (user rule 2026-11-28), so the
film starts at voice t=0 and NO prepend/offset anywhere.
The board is BLACK AND WHITE by construction: every photo and paper
card is converted to L (greyscale) by the engine before drawing.
The reveal/zoom-out/title: reveal key at 707.48 (L40 line start,
cluster-29 centre z 0.44), zoom-out at 712.21 (whole 21600-wide board,
zoom 0.089), title card at 720.78 ("ADAM NEUMANN:" / "THE MAN WHO
TURNED WEWORK INTO A $47 BILLION LIE" / "FORTY-SEVEN DAYS"), fade at
725.18. The L40 thesis paper ("ASK TO SEE" / "THE NUMBERS FIRST")
lands at 725.04 during the title card — visible dimmed under the title
(accepted caveat, same shape as the old O.J. one).

FORBIDDEN: no warning/disclaimer card, no colour photos, no gore/bodies/
blood, no sexual detail, no fabricated photograph of a real person,
no music bed, no card stacking, no disclaimer.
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
WW, WH = 21600, 11000
R = 2.0  # card pixels per world unit
REVEAL_T = 707.48  # reveal: zoom-out to whole board (L40 start); tags NEVER return

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# WeWork logo (415x88 wordmark): natural aspect 1500x318 in the empty
# slot (row 5, col 6) at (19050,9741).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 19050, 9741, 1500, 318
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
# camera keys: t, cx, cy, zoom, rot. Arrival key at hub+0.5, drift key at
# next hub-0.1 (0.6s pan between holds). No wide holds (audit fix).
# reveal keys at 707.48/712.21/720.78/725.78. Interpolation eased,
# zoom in log space. All times are film seconds from words.json.
K = [
     (0.0, 1800.0, 1352.7, 0.525, 0),
     (22.88, 1894.6, 1352.7, 0.525, 0),
     (23.48, 5403.1, 1359.2, 0.5232, 0),
     (38.02, 5494.4, 1359.2, 0.5232, 0),
     (38.62, 9002.5, 1356.1, 0.525, 0),
     (57.38, 9094.5, 1356.1, 0.525, 0),
     (57.98, 12602.2, 1356.1, 0.525, 0),
     (79.26, 12694.6, 1356.1, 0.525, 0),
     (79.86, 16202.2, 1354.1, 0.525, 0),
     (101.07, 16294.6, 1354.1, 0.525, 0),
     (101.67, 19803.1, 1239.5, 0.525, 0),
     (116.53, 19894.4, 1239.5, 0.525, 0),
     (117.13, 19794.4, 3439.5, 0.525, 0),
     (125.01, 19706.1, 3439.5, 0.525, 0),
     (125.61, 16198.1, 3558.1, 0.525, 0),
     (149.75, 16105.4, 3558.1, 0.525, 0),
     (150.35, 12597.6, 3554.1, 0.525, 0),
     (169.65, 12505.5, 3554.1, 0.525, 0),
     (170.25, 8996.0, 3554.1, 0.525, 0),
     (181.4, 8905.8, 3554.1, 0.525, 0),
     (182.0, 5398.0, 3556.1, 0.525, 0),
     (204.59, 5305.4, 3556.1, 0.525, 0),
     (205.19, 1798.1, 3556.1, 0.525, 0),
     (229.92, 1705.4, 3556.1, 0.525, 0),
     (230.52, 1803.6, 5758.1, 0.525, 0),
     (243.14, 1894.3, 5758.1, 0.525, 0),
     (243.74, 5402.9, 5756.2, 0.5249, 0),
     (259.77, 5494.4, 5756.2, 0.5249, 0),
     (260.37, 9001.1, 5761.1, 0.5224, 0),
     (303.29, 9094.8, 5761.1, 0.5224, 0),
     (303.89, 12601.8, 5756.2, 0.5249, 0),
     (330.38, 12694.6, 5756.2, 0.5249, 0),
     (330.98, 16201.6, 5756.2, 0.5249, 0),
     (360.28, 16294.7, 5756.2, 0.5249, 0),
     (360.88, 19801.3, 5756.1, 0.525, 0),
     (395.64, 19894.7, 5756.1, 0.525, 0),
     (396.24, 19798.5, 7956.2, 0.5248, 0),
     (427.75, 19705.3, 7956.2, 0.5248, 0),
     (428.35, 16198.4, 7956.2, 0.5249, 0),
     (456.84, 16105.3, 7956.2, 0.5249, 0),
     (457.44, 12598.4, 7956.2, 0.5249, 0),
     (487.43, 12505.3, 7956.2, 0.5249, 0),
     (488.03, 8997.9, 7959.1, 0.5234, 0),
     (510.34, 8905.4, 7959.1, 0.5234, 0),
     (510.94, 5398.2, 7956.2, 0.5249, 0),
     (536.81, 5305.4, 7956.2, 0.5249, 0),
     (537.41, 1797.6, 7961.2, 0.5222, 0),
     (556.35, 1705.5, 7961.2, 0.5222, 0),
     (556.95, 1801.1, 10156.2, 0.5249, 0),
     (597.76, 1894.8, 10156.2, 0.5249, 0),
     (598.36, 5401.6, 10156.1, 0.525, 0),
     (627.55, 5494.7, 10156.1, 0.525, 0),
     (628.15, 9001.2, 10156.2, 0.5249, 0),
     (666.91, 9094.8, 10156.2, 0.5249, 0),
     (667.51, 12602.0, 10156.2, 0.5249, 0),
     (691.01, 12694.6, 10156.2, 0.5249, 0),
     (691.61, 16202.9, 10156.2, 0.5249, 0),
     (706.88, 16291.5, 10156.2, 0.5249, 0),
     (707.48, 16200.0, 10156.2, 0.44, 0),
     (712.21, 10800.0, 5500.0, 0.089, 0),
     (720.78, 10800.0, 5500.0, 0.098, 0),
     (725.78, 10800.0, 5500.0, 0.089, 0),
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
# t0+7, NEVER return at REVEAL_T (v4 reveal fix). Every t0 is an exact word
# start in words.json (line starts, trigger words, or the nearest word
# start after an X completes).
TAGS = [
        ((961.0, 827.0374438342486), 'WEWORK · MIDTOWN', 1.6, (-225.0, 263.15000000000015)),
        ((961.0, 827.0374438342486), 'FORTY-SEVEN BILLION', 3.81, (-264.5, 372.01068397403895)),
        ((2639.0, 930.0), 'ADAM NEUMANN', 8.19, (-1377.9621162453072, 502.70534198701944)),
        ((4561.0, 930.0), 'ADAM NEUMANN', 22.98, (-541.3808860431743, 501.26795157269817)),
        ((6239.0, 904.6478873239437), 'MASAYOSHI SON', 33.18, (-1343.0154126759394, 514.5012507042254)),
        ((8161.0, 928.3490396158463), 'TEL AVIV', 38.12, (-540.3449559345318, 491.6969389625987)),
        ((9839.0, 930.0), 'KIBBUTZ GINOSAR', 49.1, (-1353.180662018816, 490.8605042016808)),
        ((11761.0, 930.0), 'ISRAELI NAVY', 57.48, (-540.472638888883, 489.053125)),
        ((11761.0, 930.0), 'MIGUEL MCKELVEY', 68.54, (-479.9917363005852, 489.053125)),
        ((13439.0, 926.2916666666667), 'THE COMMUNE', 70.07, (207.51450609466292, 491.0)),
        ((15361.0, 920.2275945065835), 'BROOKLYN', 79.36, (-540.4716666666609, 494.9180128840437)),
        ((15361.0, 920.2275945065835), 'GREENDESK', 85.99, (-500.7074923176633, 494.9180128840437)),
        ((17039.0, 930.0), 'THE TENANTS', 88.36, (187.01637262083545, 489.7875000000001)),
        ((18961.0, 930.0), 'SOHO', 101.17, (-540.0079166666753, 502.8561043285242)),
        ((20639.0, 612.3627342168833), 'MANHATTAN', 101.97, (225.17254138652356, 669.6156688646602)),
        ((18961.0, 3101.75), 'WEWORK · DENVER', 116.63, (-212.0, 517.5562500000001)),
        ((20639.0, 3130.0), 'SAN FRANCISCO', 122.81, (-185.5, 502.72499999999997)),
        ((15361.0, 3051.125), 'SEOUL', 125.11, (-474.41694444444875, 531.403125)),
        ((17039.0, 3130.0), 'THE PITCH', 131.97, (-1393.7474133811222, 489.99375)),
        ((11761.0, 3130.0), 'BENGALURU', 149.85, (-474.68138888889314, 502.72499999999997)),
        ((13439.0, 3105.0), 'BUENOS AIRES', 157.95, (-1403.509535380649, 515.8499999999999)),
        ((8161.0, 3129.912247026723), 'MASAYOSHI SON', 169.75, (-475.5048611111158, 502.8479746078454)),
        ((9839.0, 3130.0), 'SOFTBANK HQ', 170.49, (169.38917871573904, 502.80190429687497)),
        ((4561.0, 3126.171328671329), 'MASAYOSHI SON', 181.5, (-474.4713888888938, 491.7110139860139)),
        ((4561.0, 3126.171328671329), 'TWELVE MINUTES', 182.24, (972.4205779717714, 491.7110139860139)),
        ((4561.0, 3126.171328671329), '$4.4 BILLION', 200.3, (-556.197043112374, 491.7110139860139)),
        ((6239.0, 3130.0), 'MASAYOSHI SON', 204.2, (68.82590124999979, 489.70096153846157)),
        ((961.0, 3130.0), 'ADAM NEUMANN', 204.69, (-474.4237500000049, 489.99375)),
        ((961.0, 3130.0), 'THE NEXT ALIBABA', 215.56, (655.95, 165.89375)),
        ((2639.0, 2998.0), 'LONDON', 229.36, (0, 250)),
        ((961.0, 5330.0), 'WASHINGTON', 230.02, (-506.5897222222228, 489.73124999998186)),
        ((2639.0, 5329.75), 'TEL AVIV', 230.99, (252.47740311584198, 489.86249999999995)),
        ((4561.0, 5330.0), 'LORD & TAYLOR', 243.24, (-540.1901428642814, 502.6338202095494)),
        ((6239.0, 5330.0), 'HERZLIYA', 252.42, (190, 420)),
        ((8161.0, 5330.0), 'LOSING MONEY', 259.87, (-543.0200324821599, 500.3525085705227)),
        ((8161.0, 5330.0), '$436 MILLION IN', 262.91, (-212.0, 316.26160000000004)),
        ((9839.0, 5330.0), 'NEW DELHI', 280.98, (-133.0, 257.0974)),
        ((9839.0, 5330.0), 'THE S-1', 283.29, (-1355.416343822103, 500.30960000000005)),
        ((11761.0, 5329.816176470588), 'THE TRADING FLOOR', 303.39, (-238.5, 338.53597814219495)),
        ((13439.0, 5330.0), 'SANTIAGO', 315.49, (-1369.3336129647878, 502.63210000000004)),
        ((13439.0, 5330.0), '$47 BILLION OWED', 316.31, (-225.0, 317.9091000000001)),
        ((15361.0, 5305.0), 'THE WORD WE', 335.18, (-506.01265066650103, 515.7546)),
        ((17039.0, 5330.0), 'MASAYOSHI SON', 349.64, (-1347.0272421196842, 502.63210000000004)),
        ((17039.0, 5330.0), 'TWENTY VOTES', 350.35, (187.59084911068635, 502.63210000000004)),
        ((18961.0, 5330.0), 'REBEKAH NEUMANN', 360.38, (-540.9358804360361, 502.64003451933127)),
        ((20639.0, 5329.845627736432), 'JPMORGAN CHASE', 373.38, (-1377.7672318308432, 502.7010454383733)),
        ((20639.0, 5329.845627736432), 'BELOW TWENTY BILLION', 378.01, (-278.0, -228.41184923504863)),
        ((18961.0, 7530.0), 'BUENOS AIRES', 395.74, (-507.5419706497836, 502.5977922847933)),
        ((18961.0, 7530.0), 'NEUMANN STEPS DOWN', 406.32, (629.1144000000002, 290.8120482017747)),
        ((20639.0, 7504.894908921065), 'ADAM NEUMANN', 412.07, (-1415.6960161859924, 515.7695035964501)),
        ((20639.0, 7504.894908921065), 'IPO WITHDRAWN', 426.03, (69.00862289513725, 515.7695035964501)),
        ((15361.0, 7505.661452184179), 'NEW YORK STOCK EXCHANGE', 427.85, (-317.5, 304.4362290688771)),
        ((17039.0, 7530.0), 'MASAYOSHI SON', 449.87, (-1435.7019259318595, 502.6785787485238)),
        ((11761.0, 7530.0), 'SHIODOME · TOKYO', 456.94, (-225.0, 317.9091000000001)),
        ((11761.0, 7530.0), 'SOFTBANK WINS', 462.0, (-509.33304458599855, 502.63210000000004)),
        ((13439.0, 7530.0), 'MARCELO CLAURE', 468.75, (-1400.8675782357218, 502.63210000000004)),
        ((8161.0, 7530.0), 'ADAM NEUMANN', 487.53, (-475.9457244663022, 501.2643693311079)),
        ((9839.0, 7530.0), 'THE WORKFORCE', 494.16, (-1393.087713134384, 501.2386)),
        ((4561.0, 7530.0), 'MASAYOSHI SON', 510.44, (-474.48753191754344, 502.6251203878268)),
        ((6239.0, 7529.964063248683), 'THE OFFICES EMPTIED', 519.13, (-264.5, -228.4934)),
        ((961.0, 7501.249633215963), 'NEW YORK STOCK EXCHANGE', 536.91, (-317.5, 300.7128939786236)),
        ((961.0, 7501.249633215963), 'BANKRUPT', 540.6, (-512.4375663170115, 515.2598236942487)),
        ((2639.0, 7530.0), 'ATLANTA', 553.1, (-1434.8182325270627, 500.2463821596243)),
        ((961.0, 9730.0), 'WEWORK · AUSTIN', 556.45, (-508.00280005912714, 502.58553234681517)),
        ((2639.0, 9729.925595238095), 'ANDREESSEN HOROWITZ', 577.93, (-264.5, 317.9481550595238)),
        ((2639.0, 9729.925595238095), '$350 MILLION FOR FLOW', 580.39, (-1352.7761970802035, 317.9481550595238)),
        ((4561.0, 9730.0), 'THE KIBBUTZ DREAM', 597.86, (642.4468923020929, 162.59554838652082)),
        ((6239.0, 9597.578125), 'BENGALURU', 611.77, (190, 250)),
        ((6239.0, 9597.578125), 'FLOW: $2.5 BILLION', 613.2, (-251.5, 371.910546875)),
        ((8161.0, 9730.0), 'WEWORK · OSAKA', 627.65, (-541.0620631623475, 502.6338202095494)),
        ((9839.0, 9730.0), 'JPMORGAN CHASE', 649.24, (-1356.0141159634945, 502.63210000000004)),
        ((11761.0, 9730.0), 'WEWORK OFFICE', 667.01, (-540.6503829629823, 502.63210000000004)),
        ((13439.0, 9730.0), 'BUENOS AIRES', 685.19, (-1341.120853493767, 502.63210000000004)),
        ((15361.0, 9730.0), 'ADAM NEUMANN', 691.11, (-540.1886653703898, 502.63210000000004)),
        ((17039.0, 9729.557956777997), 'ADAM NEUMANN', 708.6, (-350, 250)),
       ]
# lines: A, B, t0, dur, kind — red strings, drawn A->B on the narration
# beat. 29 spokes (hub->companion, t0 = companion landing) + 72 rail
# segments (per row: up/across/down, t0 = left hub) + 4 row-transition
# rails (t0 = upper hub). Straight, thick, one connected component.
LINES = [
    ((961.0, 827.0374438342486), (2639.0, 930.0), 8.19, 1.2, 'spoke'),
    ((4561.0, 930.0), (6239.0, 904.6478873239437), 33.18, 1.2, 'spoke'),
    ((8161.0, 928.3490396158463), (9839.0, 930.0), 49.1, 1.2, 'spoke'),
    ((11761.0, 930.0), (13439.0, 926.2916666666667), 70.07, 1.2, 'spoke'),
    ((15361.0, 920.2275945065835), (17039.0, 930.0), 88.36, 1.2, 'spoke'),
    ((18961.0, 930.0), (20639.0, 612.3627342168833), 101.97, 1.2, 'spoke'),
    ((18961.0, 3101.75), (20639.0, 3130.0), 122.81, 1.2, 'spoke'),
    ((15361.0, 3051.125), (17039.0, 3130.0), 131.97, 1.2, 'spoke'),
    ((11761.0, 3130.0), (13439.0, 3105.0), 157.95, 1.2, 'spoke'),
    ((8161.0, 3129.912247026723), (9839.0, 3130.0), 170.49, 1.2, 'spoke'),
    ((4561.0, 3126.171328671329), (6239.0, 3130.0), 204.2, 1.2, 'spoke'),
    ((961.0, 3130.0), (2639.0, 2998.0), 229.36, 1.2, 'spoke'),
    ((961.0, 5330.0), (2639.0, 5329.75), 230.99, 1.2, 'spoke'),
    ((4561.0, 5330.0), (6239.0, 5330.0), 252.42, 1.2, 'spoke'),
    ((8161.0, 5330.0), (9839.0, 5330.0), 280.98, 1.2, 'spoke'),
    ((11761.0, 5329.816176470588), (13439.0, 5330.0), 315.49, 1.2, 'spoke'),
    ((15361.0, 5305.0), (17039.0, 5330.0), 349.64, 1.2, 'spoke'),
    ((18961.0, 5330.0), (20639.0, 5329.845627736432), 373.38, 1.2, 'spoke'),
    ((18961.0, 7530.0), (20639.0, 7504.894908921065), 412.07, 1.2, 'spoke'),
    ((15361.0, 7505.661452184179), (17039.0, 7530.0), 449.87, 1.2, 'spoke'),
    ((11761.0, 7530.0), (13439.0, 7530.0), 468.75, 1.2, 'spoke'),
    ((8161.0, 7530.0), (9839.0, 7530.0), 494.16, 1.2, 'spoke'),
    ((4561.0, 7530.0), (6239.0, 7529.964063248683), 519.13, 1.2, 'spoke'),
    ((961.0, 7501.249633215963), (2639.0, 7530.0), 553.1, 1.2, 'spoke'),
    ((961.0, 9730.0), (2639.0, 9729.925595238095), 577.93, 1.2, 'spoke'),
    ((4561.0, 9730.0), (6239.0, 9597.578125), 611.77, 1.2, 'spoke'),
    ((8161.0, 9730.0), (9839.0, 9730.0), 649.24, 1.2, 'spoke'),
    ((11761.0, 9730.0), (13439.0, 9730.0), 685.19, 1.2, 'spoke'),
    ((15361.0, 9730.0), (17039.0, 9729.557956777997), 708.6, 1.2, 'spoke'),
    ((961.0, 341.0374438342486), (961.0, 240.64788732394368), 1.6, 1.2, 'rail'),
    ((961.0, 240.64788732394368), (4561.0, 240.64788732394368), 1.6, 1.2, 'rail'),
    ((4561.0, 240.64788732394368), (4561.0, 340.6478873239437), 1.6, 1.2, 'rail'),
    ((4561.0, 340.6478873239437), (4561.0, 240.64788732394368), 22.98, 1.2, 'rail'),
    ((4561.0, 240.64788732394368), (8161.0, 240.64788732394368), 22.98, 1.2, 'rail'),
    ((8161.0, 240.64788732394368), (8161.0, 363.5990396158463), 22.98, 1.2, 'rail'),
    ((8161.0, 363.5990396158463), (8161.0, 240.64788732394368), 38.12, 1.2, 'rail'),
    ((8161.0, 240.64788732394368), (11761.0, 240.64788732394368), 38.12, 1.2, 'rail'),
    ((11761.0, 240.64788732394368), (11761.0, 367.04166666666674), 38.12, 1.2, 'rail'),
    ((11761.0, 367.04166666666674), (11761.0, 240.64788732394368), 57.48, 1.2, 'rail'),
    ((11761.0, 240.64788732394368), (15361.0, 240.64788732394368), 57.48, 1.2, 'rail'),
    ((15361.0, 240.64788732394368), (15361.0, 365.6428571428571), 57.48, 1.2, 'rail'),
    ((15361.0, 365.6428571428571), (15361.0, 240.64788732394368), 79.36, 1.2, 'rail'),
    ((15361.0, 240.64788732394368), (18961.0, 240.64788732394368), 79.36, 1.2, 'rail'),
    ((18961.0, 240.64788732394368), (18961.0, 340.7502774694784), 79.36, 1.2, 'rail'),
    ((18961.0, 2541.0), (18961.0, 2440.853515625), 116.63, 1.2, 'rail'),
    ((18961.0, 2440.853515625), (15361.0, 2440.853515625), 116.63, 1.2, 'rail'),
    ((15361.0, 2440.853515625), (15361.0, 2565.25), 116.63, 1.2, 'rail'),
    ((15361.0, 2565.25), (15361.0, 2440.853515625), 125.11, 1.2, 'rail'),
    ((15361.0, 2440.853515625), (11761.0, 2440.853515625), 125.11, 1.2, 'rail'),
    ((11761.0, 2440.853515625), (11761.0, 2541.0), 125.11, 1.2, 'rail'),
    ((11761.0, 2541.0), (11761.0, 2440.853515625), 149.85, 1.2, 'rail'),
    ((11761.0, 2440.853515625), (8161.0, 2440.853515625), 149.85, 1.2, 'rail'),
    ((8161.0, 2440.853515625), (8161.0, 2540.853515625), 149.85, 1.2, 'rail'),
    ((8161.0, 2540.853515625), (8161.0, 2440.853515625), 169.75, 1.2, 'rail'),
    ((8161.0, 2440.853515625), (4561.0, 2440.853515625), 169.75, 1.2, 'rail'),
    ((4561.0, 2440.853515625), (4561.0, 2565.8076923076924), 169.75, 1.2, 'rail'),
    ((4561.0, 2565.8076923076924), (4561.0, 2440.853515625), 181.5, 1.2, 'rail'),
    ((4561.0, 2440.853515625), (961.0, 2440.853515625), 181.5, 1.2, 'rail'),
    ((961.0, 2440.853515625), (961.0, 2565.25), 181.5, 1.2, 'rail'),
    ((961.0, 4765.75), (961.0, 4641.0), 230.02, 1.2, 'rail'),
    ((961.0, 4641.0), (4561.0, 4641.0), 230.02, 1.2, 'rail'),
    ((4561.0, 4641.0), (4561.0, 4741.0), 230.02, 1.2, 'rail'),
    ((4561.0, 4741.0), (4561.0, 4641.0), 243.24, 1.2, 'rail'),
    ((4561.0, 4641.0), (8161.0, 4641.0), 243.24, 1.2, 'rail'),
    ((8161.0, 4641.0), (8161.0, 4741.0), 243.24, 1.2, 'rail'),
    ((8161.0, 4741.0), (8161.0, 4641.0), 259.87, 1.2, 'rail'),
    ((8161.0, 4641.0), (11761.0, 4641.0), 259.87, 1.2, 'rail'),
    ((11761.0, 4641.0), (11761.0, 4741.0), 259.87, 1.2, 'rail'),
    ((11761.0, 4741.0), (11761.0, 4641.0), 303.39, 1.2, 'rail'),
    ((11761.0, 4641.0), (15361.0, 4641.0), 303.39, 1.2, 'rail'),
    ((15361.0, 4641.0), (15361.0, 4741.0), 303.39, 1.2, 'rail'),
    ((15361.0, 4741.0), (15361.0, 4641.0), 330.48, 1.2, 'rail'),
    ((15361.0, 4641.0), (18961.0, 4641.0), 330.48, 1.2, 'rail'),
    ((18961.0, 4641.0), (18961.0, 4741.158562367865), 330.48, 1.2, 'rail'),
    ((18961.0, 6940.894908921065), (18961.0, 6840.765258215963), 395.74, 1.2, 'rail'),
    ((18961.0, 6840.765258215963), (15361.0, 6840.765258215963), 395.74, 1.2, 'rail'),
    ((15361.0, 6840.765258215963), (15361.0, 6940.911452184179), 395.74, 1.2, 'rail'),
    ((15361.0, 6940.911452184179), (15361.0, 6840.765258215963), 427.85, 1.2, 'rail'),
    ((15361.0, 6840.765258215963), (11761.0, 6840.765258215963), 427.85, 1.2, 'rail'),
    ((11761.0, 6840.765258215963), (11761.0, 6941.0), 427.85, 1.2, 'rail'),
    ((11761.0, 6941.0), (11761.0, 6840.765258215963), 456.94, 1.2, 'rail'),
    ((11761.0, 6840.765258215963), (8161.0, 6840.765258215963), 456.94, 1.2, 'rail'),
    ((8161.0, 6840.765258215963), (8161.0, 6941.0), 456.94, 1.2, 'rail'),
    ((8161.0, 6941.0), (8161.0, 6840.765258215963), 487.53, 1.2, 'rail'),
    ((8161.0, 6840.765258215963), (4561.0, 6840.765258215963), 487.53, 1.2, 'rail'),
    ((4561.0, 6840.765258215963), (4561.0, 6940.964063248683), 487.53, 1.2, 'rail'),
    ((4561.0, 6940.964063248683), (4561.0, 6840.765258215963), 510.44, 1.2, 'rail'),
    ((4561.0, 6840.765258215963), (961.0, 6840.765258215963), 510.44, 1.2, 'rail'),
    ((961.0, 6840.765258215963), (961.0, 6940.765258215963), 510.44, 1.2, 'rail'),
    ((961.0, 9141.0), (961.0, 9041.0), 556.45, 1.2, 'rail'),
    ((961.0, 9041.0), (4561.0, 9041.0), 556.45, 1.2, 'rail'),
    ((4561.0, 9041.0), (4561.0, 9170.6875), 556.45, 1.2, 'rail'),
    ((4561.0, 9170.6875), (4561.0, 9041.0), 597.86, 1.2, 'rail'),
    ((4561.0, 9041.0), (8161.0, 9041.0), 597.86, 1.2, 'rail'),
    ((8161.0, 9041.0), (8161.0, 9141.0), 597.86, 1.2, 'rail'),
    ((8161.0, 9141.0), (8161.0, 9041.0), 627.65, 1.2, 'rail'),
    ((8161.0, 9041.0), (11761.0, 9041.0), 627.65, 1.2, 'rail'),
    ((11761.0, 9041.0), (11761.0, 9141.0), 627.65, 1.2, 'rail'),
    ((11761.0, 9141.0), (11761.0, 9041.0), 667.01, 1.2, 'rail'),
    ((11761.0, 9041.0), (15361.0, 9041.0), 667.01, 1.2, 'rail'),
    ((15361.0, 9041.0), (15361.0, 9141.0), 667.01, 1.2, 'rail'),
    ((18961.0, 1519.2497225305215), (18961.0, 2541.0), 101.17, 1.2, 'rail'),
    ((961.0, 3694.75), (961.0, 4765.75), 204.69, 1.2, 'rail'),
    ((18961.0, 5918.841437632135), (18961.0, 6940.894908921065), 360.38, 1.2, 'rail'),
    ((961.0, 8061.734008215963), (961.0, 9141.0), 536.91, 1.2, 'rail'),
   ]
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: no map in this film
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [
    ((961.0, 827.0374438342486), 504.7, 301.3, 1.6, 1.2),
    ((961.0, 827.0374438342486), 504.7, 301.3, 3.81, 1.2),
    ((2639.0, 930.0), 504.7, 365.2, 8.19, 1.2),
    ((4561.0, 930.0), 504.7, 365.4, 22.98, 1.2),
    ((6239.0, 904.6478873239437), 504.7, 349.7, 33.18, 1.2),
    ((8161.0, 928.3490396158463), 504.7, 350.1, 38.12, 1.2),
    ((9839.0, 930.0), 504.7, 351.2, 49.1, 1.2),
    ((11761.0, 930.0), 504.7, 349.0, 57.48, 1.2),
    ((11761.0, 930.0), 504.7, 349.0, 68.54, 1.2),
    ((13439.0, 926.2916666666667), 504.7, 346.7, 70.07, 1.2),
    ((15361.0, 920.2275945065835), 504.7, 343.8, 79.36, 1.2),
    ((15361.0, 920.2275945065835), 504.7, 343.8, 85.99, 1.2),
    ((17039.0, 930.0), 504.7, 349.9, 88.36, 1.2),
    ((18961.0, 930.0), 504.7, 365.3, 101.17, 1.2),
    ((20639.0, 612.3627342168833), 504.7, 168.4, 101.97, 1.2),
    ((18961.0, 3101.75), 504.7, 347.7, 116.63, 1.2),
    ((20639.0, 3130.0), 504.7, 365.2, 122.81, 1.2),
    ((15361.0, 3051.125), 504.7, 301.2, 125.11, 1.2),
    ((17039.0, 3130.0), 504.7, 350.1, 131.97, 1.2),
    ((11761.0, 3130.0), 504.7, 365.2, 149.85, 1.2),
    ((13439.0, 3105.0), 504.7, 349.7, 157.95, 1.2),
    ((8161.0, 3129.912247026723), 504.7, 365.2, 169.75, 1.2),
    ((9839.0, 3130.0), 504.7, 365.3, 170.49, 1.2),
    ((4561.0, 3126.171328671329), 504.7, 347.4, 181.5, 1.2),
    ((4561.0, 3126.171328671329), 504.7, 347.4, 182.24, 1.2),
    ((4561.0, 3126.171328671329), 504.7, 347.4, 200.3, 1.2),
    ((6239.0, 3130.0), 504.7, 349.8, 204.2, 1.2),
    ((961.0, 3130.0), 504.7, 350.1, 204.69, 1.2),
    ((961.0, 3130.0), 504.7, 350.1, 215.56, 1.2),
    ((2639.0, 2998.0), 504.7, 268.3, 229.36, 1.2),
    ((961.0, 5330.0), 504.7, 349.8, 230.02, 1.2),
    ((2639.0, 5329.75), 504.7, 349.7, 230.99, 1.2),
    ((4561.0, 5330.0), 504.7, 365.2, 243.24, 1.2),
    ((6239.0, 5330.0), 504.7, 365.2, 252.42, 1.2),
    ((8161.0, 5330.0), 504.7, 365.2, 259.87, 1.2),
    ((8161.0, 5330.0), 504.7, 365.2, 262.91, 1.2),
    ((9839.0, 5330.0), 504.7, 365.2, 280.98, 1.2),
    ((9839.0, 5330.0), 504.7, 365.2, 283.29, 1.2),
    ((11761.0, 5329.816176470588), 504.7, 365.1, 303.39, 1.2),
    ((13439.0, 5330.0), 504.7, 365.2, 315.49, 1.2),
    ((13439.0, 5330.0), 504.7, 365.2, 316.31, 1.2),
    ((15361.0, 5305.0), 504.7, 349.7, 335.18, 1.2),
    ((17039.0, 5330.0), 504.7, 365.2, 349.64, 1.2),
    ((17039.0, 5330.0), 504.7, 365.2, 350.35, 1.2),
    ((18961.0, 5330.0), 504.7, 365.1, 360.38, 1.2),
    ((20639.0, 5329.845627736432), 504.7, 365.0, 373.38, 1.2),
    ((20639.0, 5329.845627736432), 504.7, 365.0, 378.01, 1.2),
    ((18961.0, 7530.0), 504.7, 365.2, 395.74, 1.2),
    ((18961.0, 7530.0), 504.7, 365.2, 406.32, 1.2),
    ((20639.0, 7504.894908921065), 504.7, 349.7, 412.07, 1.2),
    ((20639.0, 7504.894908921065), 504.7, 349.7, 426.03, 1.2),
    ((15361.0, 7505.661452184179), 504.7, 350.1, 427.85, 1.2),
    ((17039.0, 7530.0), 504.7, 365.2, 449.87, 1.2),
    ((11761.0, 7530.0), 504.7, 365.2, 456.94, 1.2),
    ((11761.0, 7530.0), 504.7, 365.2, 462.0, 1.2),
    ((13439.0, 7530.0), 504.7, 365.2, 468.75, 1.2),
    ((8161.0, 7530.0), 504.7, 365.2, 487.53, 1.2),
    ((9839.0, 7530.0), 504.7, 365.2, 494.16, 1.2),
    ((4561.0, 7530.0), 504.7, 365.2, 510.44, 1.2),
    ((6239.0, 7529.964063248683), 504.7, 365.2, 519.13, 1.2),
    ((961.0, 7501.249633215963), 504.7, 347.5, 536.91, 1.2),
    ((961.0, 7501.249633215963), 504.7, 347.5, 540.6, 1.2),
    ((2639.0, 7530.0), 504.7, 365.3, 553.1, 1.2),
    ((961.0, 9730.0), 504.7, 365.2, 556.45, 1.2),
    ((2639.0, 9729.925595238095), 504.7, 365.1, 577.93, 1.2),
    ((2639.0, 9729.925595238095), 504.7, 365.1, 580.39, 1.2),
    ((4561.0, 9730.0), 504.7, 346.8, 597.86, 1.2),
    ((6239.0, 9597.578125), 504.7, 264.7, 611.77, 1.2),
    ((6239.0, 9597.578125), 504.7, 264.7, 613.2, 1.2),
    ((8161.0, 9730.0), 504.7, 365.2, 627.65, 1.2),
    ((9839.0, 9730.0), 504.7, 365.2, 649.24, 1.2),
    ((11761.0, 9730.0), 504.7, 365.2, 667.01, 1.2),
    ((13439.0, 9730.0), 504.7, 365.2, 685.19, 1.2),
    ((15361.0, 9730.0), 504.7, 365.2, 691.11, 1.2),
    ((17039.0, 9729.557956777997), 504.7, 364.9, 708.6, 1.2),
   ]          # 75 red ovals, one per tag, on the tag's photo
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((1885.8, 3852.8), 75.6, 22.0, 215.56, .9),   # "ALIBABA" (215.56)
          ((16725.7, 3911.9), 124.7, 20.0, 145.86, .9)]   # "CONSCIOUSNESS" (145.86)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((1536.0, 1697.0), (2054.1, 1697.0), 3.81, .5),   # FORTY-SEVEN BILLION DOLLARS (3.81)
              ((12156.0, 6101.0), (12479.8, 6101.0), 316.31, .5),   # 47 BILLION OWED (316.31)
              ((12421.0, 10501.0), (12723.2, 10501.0), 678.72, .5)]   # 1.8 BILLION IN (678.72)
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
        d.line([tuple(p) for p in pts], fill=RED+(240,), width=max(5, int(12*z)), joint="curve")
    for A_, B_, t0, du, kind in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        sag = 0 if kind == "rail" else math.sin(u*math.pi)*25*z
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u + sag)
        d.line([a, b], fill=RED+(230,), width=max(7, int(16*z)))
        for p in (a, b): d.ellipse([p[0]-9, p[1]-9, p[0]+9, p[1]+9], fill=RED+(255,))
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
    # ---- cluster 1: hub wework_midtown t0=1.6 (grid col 1, row 1) ----
    add(make_card(IMG['wework_midtown'], 1500), 961.0, 827.0, 0, 1.6)
    add(make_paper([('FORTY-SEVEN BILLION DOLLARS', 32), ('MORE THAN FORD', 32)], 600, 190), 1800.0, 1714.0, 0, 3.81)
    add(make_card(IMG['neumann_tc2'], 1500, crop=(0, 0, 2003, 1402)), 2639.0, 930.0, 0, 8.19)
    # ---- cluster 2: hub neumann_techcrunch t0=22.98 (grid col 2, row 1) ----
    add(make_card(IMG['neumann_techcrunch'], 1500, crop=(0, 0, 1065, 746)), 4561.0, 930.0, 0, 22.98)
    add(make_paper([('A FORTY-SEVEN BILLION', 36), ('DOLLAR LIE', 36)], 530, 190), 5400.0, 1714.4, 0, 30.53)
    add(make_card(IMG['son'], 1500), 6239.0, 904.6, 0, 33.18)
    # ---- cluster 3: hub telaviv t0=38.12 (grid col 3, row 1) ----
    add(make_card(IMG['telaviv'], 1500), 8161.0, 928.3, 0, 38.12)
    add(make_paper([('BORN IN ISRAEL', 36)], 380, 190), 8755.0, 1691.4, 0, 38.64)
    add(make_card(IMG['kibbutz'], 1500), 9839.0, 930.0, 0, 49.1)
    add(make_paper([('FIVE YEARS', 36), ('ISRAELI NAVY', 32)], 310, 190), 9280.0, 1691.4, 0, 56.22)
    # ---- cluster 4: hub navy_ship t0=57.48 (grid col 4, row 1) ----
    add(make_card(IMG['navy_ship'], 1500), 11761.0, 930.0, 0, 57.48)
    add(make_paper([('MIGUEL MCKELVEY', 36), ('THE ARCHITECT', 32)], 400, 190), 12600.0, 1688.0, 0, 68.54)
    add(make_card(IMG['kibbutz2'], 1500), 13439.0, 926.3, 0, 70.07)
    # ---- cluster 5: hub brooklyn_bridge t0=79.36 (grid col 5, row 1) ----
    add(make_card(IMG['brooklyn_bridge'], 1500), 15361.0, 920.2, 0, 79.36)
    add(make_paper([('GREENDESK', 36)], 270, 190), 15555.0, 1689.4, 0, 85.99)
    add(make_card(IMG['cowork_berlin'], 1500), 17039.0, 930.0, 0, 88.36)
    add(make_paper([('SOLD FOR', 36), ('FIVE HUNDRED THOUSAND EACH', 28)], 510, 190), 16125.0, 1689.4, 0, 93.22)
    add(make_paper([('154 GRAND STREET', 36), ('FIRST WEWORK, APRIL', 28)], 420, 190), 16770.0, 1689.4, 0, 99.92)
    # ---- cluster 6: hub soho t0=101.17 (grid col 6, row 1) ----
    add(make_card(IMG['soho'], 1500, crop=(0, 50, 901, 681)), 18961.0, 930.0, 0, 101.17)
    add(make_card(IMG['manhattan'], 1500), 20639.0, 612.4, 0, 101.97)
    # ---- cluster 7: hub wework_denver t0=116.63 (grid col 6, row 2) ----
    add(make_card(IMG['wework_denver'], 1500), 18961.0, 3101.8, 0, 116.63)
    add(make_card(IMG['wework_sf_interior'], 1500, crop=(0, 75, 3000, 2175)), 20639.0, 3130.0, 0, 122.81)
    # ---- cluster 8: hub wework_seoul t0=125.11 (grid col 5, row 2) ----
    add(make_card(IMG['wework_seoul'], 1500), 15361.0, 3051.1, 0, 125.11)
    add(make_paper([('LONG LEASES', 36), ('MONTH-TO-MONTH DESKS', 32)], 460, 190), 15575.0, 3889.8, 0, 127.21)
    add(make_card(IMG['neumann_tc3'], 1500), 17039.0, 3130.0, 0, 131.97)
    add(make_paper([('NOT REAL ESTATE', 36), ('A COMMUNITY', 36)], 400, 190), 16185.0, 3889.8, 0, 137.63)
    add(make_paper([("ELEVATE THE WORLD'S", 36), ('CONSCIOUSNESS', 32)], 490, 190), 16810.0, 3889.8, 0, 145.86)
    # ---- cluster 9: hub wework_bengaluru t0=149.85 (grid col 4, row 2) ----
    add(make_card(IMG['wework_bengaluru'], 1500, crop=(0, 75, 3000, 2175)), 11761.0, 3130.0, 0, 149.85)
    add(make_card(IMG['wework_buenos'], 1500), 13439.0, 3105.0, 0, 157.95)
    add(make_paper([('500 LOCATIONS', 36), ('111 CITIES · 29 COUNTRIES', 28)], 500, 190), 12600.0, 3914.0, 0, 159.57)
    # ---- cluster 10: hub son_2008 t0=169.75 (grid col 3, row 2) ----
    add(make_card(IMG['son_2008'], 1500, crop=(0, 100, 1277, 994)), 8161.0, 3129.9, 0, 169.75)
    add(make_card(IMG['softbank_hq'], 1500, crop=(0, 51, 2048, 1485)), 9839.0, 3130.0, 0, 170.49)
    add(make_paper([('SOFTBANK', 36), ('VISION FUND · 100 BILLION', 28)], 500, 190), 9000.0, 3914.1, 0, 171.5)
    # ---- cluster 11: hub son_modi t0=181.5 (grid col 2, row 2) ----
    add(make_card(IMG['son_modi'], 1500), 4561.0, 3126.2, 0, 181.5)
    add(make_paper([('TWELVE MINUTES', 36), ('IN THE CAR', 32)], 380, 190), 5065.0, 3889.2, 0, 182.24)
    add(make_paper([('4.4 BILLION DOLLARS', 36), ('SIGNED ON AN IPAD', 32)], 490, 190), 5680.0, 3889.2, 0, 200.3)
    add(make_card(IMG['son_2025'], 1500), 6239.0, 3130.0, 0, 204.2)
    # ---- cluster 12: hub neumann_tc4 t0=204.69 (grid col 1, row 2) ----
    add(make_card(IMG['neumann_tc4'], 1500), 961.0, 3130.0, 0, 204.69)
    add(make_paper([('THE NEXT ALIBABA', 36), ('FORTY-SEVEN BILLION', 32)], 440, 190), 1800.0, 3889.8, 0, 215.56)
    add(make_card(IMG['london'], 1500), 2639.0, 2998.0, 0, 229.36)
    # ---- cluster 13: hub washington t0=230.02 (grid col 1, row 3) ----
    add(make_card(IMG['washington'], 1500), 961.0, 5330.0, 0, 230.02)
    add(make_card(IMG['telaviv3'], 1500), 2639.0, 5329.8, 0, 230.99)
    add(make_paper([('WELIVE', 36), ('WEGROW', 36)], 250, 190), 1800.0, 6089.2, 0, 238.77)
    # ---- cluster 14: hub lord_taylor t0=243.24 (grid col 2, row 3) ----
    add(make_card(IMG['lord_taylor'], 1500, crop=(0, 200, 3000, 2300)), 4561.0, 5330.0, 0, 243.24)
    add(make_paper([('850 MILLION DOLLARS', 36), ('FOR THE HEADQUARTERS', 32)], 490, 190), 5400.0, 6114.0, 0, 247.83)
    add(make_card(IMG['wework_herzliya'], 1500, crop=(0, 250, 2340, 1888)), 6239.0, 5330.0, 0, 252.42)
    # ---- cluster 15: hub empty_office t0=259.87 (grid col 3, row 3) ----
    add(make_card(IMG['empty_office'], 1500, crop=(0, 75, 3000, 2175)), 8161.0, 5330.0, 0, 259.87)
    add(make_paper([('436 MILLION IN', 36), ('429 MILLION LOST', 32)], 380, 190), 7605.0, 6114.0, 0, 262.91)
    add(make_paper([('886 MILLION IN', 36), ('890 MILLION LOST', 32)], 380, 190), 8165.0, 6114.0, 0, 268.86)
    add(make_card(IMG['neumann_delhi2'], 1500, crop=(0, 0, 2200, 1540)), 9839.0, 5330.0, 0, 280.98)
    add(make_paper([('THE S-1', 40), ('14 AUGUST', 32)], 250, 190), 8660.0, 6114.0, 0, 283.29)
    add(make_paper([('THE PROSPECTUS', 36), ('EVERYONE COULD READ', 32)], 440, 190), 9185.0, 6114.0, 0, 286.68)
    add(make_paper([('1.8 BILLION IN', 36), ('1.6 BILLION LOST', 32)], 380, 190), 9775.0, 6114.0, 0, 296.17)
    add(make_paper([('A DOLLAR LOST', 36), ('FOR EVERY DOLLAR IN', 32)], 440, 190), 10365.0, 6114.0, 0, 301.66)
    # ---- cluster 16: hub nyse_floor t0=303.39 (grid col 4, row 3) ----
    add(make_card(IMG['nyse_floor'], 1500, crop=(0, 400, 1632, 1542)), 11761.0, 5329.8, 0, 303.39)
    add(make_card(IMG['wework_santiago'], 1500, crop=(0, 400, 2000, 1800)), 13439.0, 5330.0, 0, 315.49)
    add(make_paper([('47 BILLION OWED', 36), ('IN FUTURE RENT', 32)], 400, 190), 12320.0, 6114.0, 0, 316.31)
    add(make_paper([('ONLY 4 BILLION', 36), ('PROMISED BACK', 32)], 380, 190), 12890.0, 6114.0, 0, 324.06)
    # ---- cluster 17: hub neumann_tc5 t0=330.48 (grid col 5, row 3) ----
    add(make_card(IMG['neumann_tc5'], 1500), 15361.0, 5305.0, 0, 330.48)
    add(make_paper([('THE WORD WE', 36), ('5.9 MILLION DOLLARS', 32)], 440, 190), 15535.0, 6114.0, 0, 335.18)
    add(make_paper([('SEVEN HUNDRED MILLION', 36), ('TAKEN OUT FIRST', 32)], 530, 190), 16200.0, 6114.0, 0, 349.53)
    add(make_card(IMG['son_2017'], 1500, crop=(0, 300, 1920, 1644)), 17039.0, 5330.0, 0, 349.64)
    add(make_paper([('TWENTY VOTES EACH', 36), ('ONE FOR EVERYONE ELSE', 28)], 440, 190), 16865.0, 6114.0, 0, 350.35)
    # ---- cluster 18: hub rebekah t0=360.38 (grid col 6, row 3) ----
    add(make_card(IMG['rebekah'], 1500, crop=(0, 60, 946, 722)), 18961.0, 5330.0, 0, 360.38)
    add(make_paper([('HIS WIFE REBEKAH', 36), ('PICKS THE NEXT CHIEF', 32)], 460, 190), 18785.0, 6113.8, 0, 361.41)
    add(make_card(IMG['jpmorgan'], 1500, crop=(0, 80, 719, 583)), 20639.0, 5329.8, 0, 373.38)
    add(make_paper([('BELOW TWENTY BILLION', 36), ('THEN BELOW TEN', 32)], 510, 190), 19450.0, 6113.8, 0, 378.01)
    add(make_paper([('SIX BILLION LOAN', 36), ('ONLY IF THE OFFERING SUCCEEDED', 28)], 580, 190), 20175.0, 6113.8, 0, 383.86)
    add(make_paper([('THE 5.9 MILLION', 36), ('GIVEN BACK', 32)], 400, 190), 20845.0, 6113.8, 0, 388.79)
    # ---- cluster 19: hub wework_ba2 t0=395.74 (grid col 6, row 4) ----
    add(make_card(IMG['wework_ba2'], 1500, crop=(0, 600, 2141, 2099)), 18961.0, 7530.0, 0, 395.74)
    add(make_paper([('TWENTY VOTES', 36), ('CUT TO TEN', 32)], 340, 190), 18900.0, 8314.1, 0, 399.61)
    add(make_paper([('NEUMANN STEPS DOWN', 36), ('24 SEPTEMBER', 32)], 470, 190), 19485.0, 8314.1, 0, 406.32)
    add(make_card(IMG['neumann_stage'], 1500), 20639.0, 7504.9, 0, 412.07)
    add(make_paper([('TWO NEW CHIEFS', 36), ('MINSON AND GUNNINGHAM', 28)], 430, 190), 20115.0, 8314.1, 0, 415.3)
    add(make_paper([('IPO WITHDRAWN', 36), ('30 SEPTEMBER', 32)], 360, 190), 20690.0, 8314.1, 0, 426.03)
    # ---- cluster 20: hub nyse t0=427.85 (grid col 5, row 4) ----
    add(make_card(IMG['nyse'], 1500), 15361.0, 7505.7, 0, 427.85)
    add(make_paper([('FORTY-SEVEN DAYS', 36), ('47 BILLION TO 8', 32)], 420, 190), 15875.0, 8314.1, 0, 435.57)
    add(make_paper([('WEEKS OF CASH LEFT', 36), ('TWO RESCUE OFFERS', 32)], 470, 190), 16500.0, 8314.1, 0, 446.0)
    add(make_card(IMG['son_2025b'], 1500, crop=(0, 80, 847, 673)), 17039.0, 7530.0, 0, 449.87)
    # ---- cluster 21: hub shiodome t0=456.94 (grid col 4, row 4) ----
    add(make_card(IMG['shiodome'], 1500, crop=(0, 23, 1920, 1367)), 11761.0, 7530.0, 0, 456.94)
    add(make_paper([('SOFTBANK WINS', 36), ('9.5 BILLION DOLLARS', 32)], 440, 190), 11980.0, 8314.0, 0, 462.0)
    add(make_card(IMG['claure2'], 1500, crop=(0, 0, 600, 420)), 13439.0, 7530.0, 0, 468.75)
    add(make_paper([('CLAURE BECOMES CHAIRMAN', 36)], 570, 190), 12665.0, 8314.0, 0, 471.5)
    add(make_paper([('1.7 BILLION', 36), ('TO WALK AWAY', 32)], 310, 190), 13285.0, 8314.0, 0, 476.44)
    # ---- cluster 22: hub neumann_modi_full t0=487.53 (grid col 3, row 4) ----
    add(make_card(IMG['neumann_modi_full'], 1500, crop=(0, 150, 1920, 1494)), 8161.0, 7530.0, 0, 487.53)
    add(make_paper([('TWO THOUSAND FOUR HUNDRED', 32), ('JOBS CUT', 36)], 560, 190), 7930.0, 8314.0, 0, 493.35)
    add(make_card(IMG['cowork_melbourne'], 1500, crop=(0, 500, 1920, 1844)), 9839.0, 7530.0, 0, 494.16)
    add(make_paper([('A FIFTH OF THE WORKFORCE', 36), ('GONE', 36)], 600, 190), 8690.0, 8314.0, 0, 495.46)
    add(make_paper([('MORE THAN TEN BILLION', 36), ('FROM SOFTBANK', 32)], 530, 190), 9435.0, 8314.0, 0, 502.01)
    add(make_paper([('SON: I WAS FOOLISH', 36)], 470, 190), 10115.0, 8314.0, 0, 509.74)
    # ---- cluster 23: hub son_2022 t0=510.44 (grid col 2, row 4) ----
    add(make_card(IMG['son_2022'], 1500, crop=(0, 100, 2087, 1561)), 4561.0, 7530.0, 0, 510.44)
    add(make_card(IMG['empty_office2'], 1500, crop=(0, 48, 1920, 1392)), 6239.0, 7530.0, 0, 519.13)
    add(make_paper([('THE PANDEMIC', 36), ('THE OFFICES EMPTIED', 32)], 440, 190), 5400.0, 8314.0, 0, 522.54)
    # ---- cluster 24: hub nyse_floor2 t0=536.91 (grid col 1, row 4) ----
    add(make_card(IMG['nyse_floor2'], 1500), 961.0, 7501.2, 0, 536.91)
    add(make_paper([('NEVER MADE A PROFIT', 36), ('IN ANY YEAR', 32)], 490, 190), 1575.0, 8314.2, 0, 538.98)
    add(make_paper([('BANKRUPT', 40), ('6 NOVEMBER', 32)], 270, 190), 2135.0, 8314.2, 0, 540.6)
    add(make_card(IMG['wework_atlanta'], 1500, crop=(0, 0, 1278, 895)), 2639.0, 7530.0, 0, 553.1)
    # ---- cluster 25: hub wework_austin t0=556.45 (grid col 1, row 5) ----
    add(make_card(IMG['wework_austin'], 1500, crop=(0, 48, 1920, 1392)), 961.0, 9730.0, 0, 556.45)
    add(make_paper([('OUT OF BANKRUPTCY', 36), ('JUNE', 32)], 440, 190), 800.0, 10514.0, 0, 558.52)
    add(make_paper([('HIS 500 MILLION BID', 36), ('TURNED AWAY', 32)], 490, 190), 1445.0, 10514.0, 0, 566.81)
    add(make_card(IMG['a16z'], 1500, crop=(0, 100, 4032, 2922)), 2639.0, 9729.9, 0, 577.93)
    add(make_paper([('350 MILLION DOLLARS', 36), ('FOR FLOW', 32)], 490, 190), 2115.0, 10514.0, 0, 580.39)
    add(make_paper([('THE SAME IDEA', 36), ('OFFICES TO APARTMENTS', 32)], 480, 190), 2780.0, 10514.0, 0, 596.43)
    # ---- cluster 26: hub kibbutz4 t0=597.86 (grid col 2, row 5) ----
    add(make_card(IMG['kibbutz4'], 1500), 4561.0, 9730.0, 0, 597.86)
    add(make_paper([('THE SAME PITCH', 36), ('THE SAME STORY', 32)], 380, 190), 4755.0, 10484.3, 0, 606.31)
    add(make_card(IMG['bengaluru_skyline'], 1500), 6239.0, 9597.6, 0, 611.77)
    add(make_paper([('FLOW: 2.5 BILLION', 36), ('REPORTED', 32)], 440, 190), 5345.0, 10484.3, 0, 613.2)
    add(make_paper([('A BILLIONAIRE AGAIN', 36), ('ON PAPER', 32)], 490, 190), 5990.0, 10484.3, 0, 620.06)
    # ---- cluster 27: hub wework_umeda t0=627.65 (grid col 3, row 5) ----
    add(make_card(IMG['wework_umeda'], 1500, crop=(0, 48, 1920, 1392)), 8161.0, 9730.0, 0, 627.65)
    add(make_paper([('THE S-1 SHOWED', 36), ('NEVER WHAT IT CLAIMED', 32)], 480, 190), 7755.0, 10514.0, 0, 630.0)
    add(make_paper([('BORROWING LONG', 36), ('RENTING SHORT', 32)], 380, 190), 8365.0, 10514.0, 0, 638.46)
    add(make_paper([('THE INVESTORS WANTED', 36), ('TO BELIEVE IT', 32)], 510, 190), 8990.0, 10514.0, 0, 646.66)
    add(make_card(IMG['jpmorgan2'], 1500, crop=(0, 700, 1920, 2044)), 9839.0, 9730.0, 0, 649.24)
    add(make_paper([('THE RENT WOULD', 36), ('TAKE CARE OF ITSELF', 32)], 440, 190), 9645.0, 10514.0, 0, 656.94)
    add(make_paper([('A GREAT STORY', 36), ('CANNOT PAY THE RENT', 32)], 440, 190), 10265.0, 10514.0, 0, 663.47)
    # ---- cluster 28: hub wework_office2 t0=667.01 (grid col 4, row 5) ----
    add(make_card(IMG['wework_office2'], 1500, crop=(0, 150, 1080, 906)), 11761.0, 9730.0, 0, 667.01)
    add(make_paper([('FIFTEEN-YEAR LEASE', 36), ('MONTH-TO-MONTH MEMBERSHIP', 28)], 500, 190), 11955.0, 10514.0, 0, 673.05)
    add(make_paper([('1.8 BILLION IN', 36), ('1.6 BILLION LOST', 32)], 380, 190), 12575.0, 10514.0, 0, 678.72)
    add(make_paper([('47 BILLION OWED', 36), ('FOR BUILDINGS IT DID NOT OWN', 28)], 550, 190), 13220.0, 10514.0, 0, 684.84)
    add(make_card(IMG['wework_ba3'], 1500, crop=(0, 500, 1920, 1844)), 13439.0, 9730.0, 0, 685.19)
    # ---- cluster 29: hub neumann_tc5_tight t0=691.11 (grid col 5, row 5) ----
    add(make_card(IMG['neumann_tc5_tight'], 1500, crop=(0, 0, 800, 560)), 15361.0, 9730.0, 0, 691.11)
    add(make_paper([('HE INVENTED', 36), ('A STORY', 32)], 310, 190), 15290.0, 10514.0, 0, 694.88)
    add(make_paper([('NINE YEARS', 36), ('THE WORLD PAID HIM', 32)], 420, 190), 15835.0, 10514.0, 0, 696.22)
    add(make_card(IMG['neumann_modi'], 1500, crop=(0, 0, 509, 356)), 17039.0, 9729.6, 0, 708.6)
    add(make_paper([('FORTY-SEVEN DAYS', 40)], 460, 190), 16455.0, 10514.0, 0, 711.12)
    add(make_paper([('ASK TO SEE', 36), ('THE NUMBERS FIRST', 32)], 400, 190), 17065.0, 10514.0, 0, 725.04)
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
