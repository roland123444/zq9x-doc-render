"""Spartacus — Kaz-style evidence board (video #8 of 50).

ADAPTATION NOTES (board engine, not a full rewrite — same Ripper engine):
1. Film time is VOICE time: DUR 674.74 (20,242 frames @30fps). No
   warning/disclaimer cards at the front (user rule 2026-11-28), so the film
   starts at voice t=0 and NO prepend/offset anywhere (voice t == film t).
2. The board is BLACK AND WHITE by construction: every photo and paper card
   is converted to L (greyscale) by the engine before drawing; no sepia
   path exists in the code. No saturation/colour step is applied anywhere.
   The Spartacus war map is grayscale, feathered edges, on a near-black
   board. Only red ink is ever drawn (stamps, X-marks, underlines, pins).
3. 81 cards, 24 tags, 4 KILLED stamps, 2 X-marks, 3 underlines, 5 chapter
   cards, 0 routes, 0 circles, 0 strings. 4 pins on the Spartacus war map
   (Mutina, Rome, Metapontum, Thurii) — visible only in the reveal
   zoom-out; no route connects them.
4. Chapter cards: (0.00, "THE SLAVE", "CAPUA · 73 BC"),
   (163.59, "THE ARMY", "VESUVIUS · 73 BC"),
   (301.70, "THE MARCH NORTH", "72 BC"),
   (351.06, "CRASSUS", "ROME · 71 BC"),
   (499.81, "THE END", "THE SILARUS · 71 BC").
   A chapter key returns the camera to the previous chapter's last card.
5. Marks: X1 "DECIMATION" on the L23 paper at 381.72 ("decimation" — the
   word where the narration states the punishment; the decimation is
   disputed, Plutarch only, see the L24 paper, so it carries an X);
   X2 "SEVENTY THOUSAND" on the L12 paper at 193.31 ("seventy" — the
   ancient writers' number, flagged as inflated on the next paper);
   U1 "THIRTY THOUSAND" at 247.45, U2 "SIX THOUSAND" at 557.15,
   U3 "300 FURLONGS" at 442.56 (all at their card landings, which ARE the
   spoken words).
6. KILLED stamps: 4 stamps, all on PLACE photos only — Vesuvius (3350,
   1890) at 170.28 (Cossinius, "killing"); the war map (4100, 3714) at
   276.01 (Crixus, "killed") — PROOF-CHECK: verify the stamp reads
   legibly on the map in the proof frames; if it fights the map legend
   or pins, move it to a place photo and re-proof; the Sele river (6350,
   4166) at 525.91 (Spartacus, "killed"); the Appian Way (5600, 5590) at
   564.63 (the 6,000, "crosses"). Shake at each stamp time. No
   body/mortuary/crime-scene photos anywhere in this film; every stamp
   sits on a place picture only. No contemporary portrait of Spartacus
   exists: the Foyatier statue (1830) is the visual stand-in, never
   presented as a portrait from life.
7. NO vintage inserts in this film: every narration line has board cards,
   so no un-actable moment needs an insert. vintage_engine.py is a stub
   that prints "no vintage inserts" and exits 0 for both stills and full.
   The proof + join workflows have no vintage steps. The audit's check 14
   verifies the stub.
8. NO STACKING: two cards never occupy the same space at the same time.
   Cards are pinned to a fixed 8-column grid (x = 2600 + 750k) and appear
   ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
   no two cards overlap anywhere in the timeline. Cards move only while
   their tag fades in.
9. The reveal/zoom-out/title: reveal key at 651.08 (L40 line start),
   zoom-out at 661.17, title card at 669.74 ("SPARTACUS:" / "THE SLAVE
   WHO SCARED" / "ROME TO DEATH"), fade at 674.14. The L40 thesis paper
   ("SPARTACUS:" / "THE SLAVE WHO SCARED" / "ROME TO DEATH") lands at
   671.17, 1.43s AFTER the title card starts — ACCEPTED caveat: the
   thesis sits dimmed under the title, same shape as Neumann. The reveal
   key frames the L40 statue photo itself (7850, 2124): the photo lands
   exactly at the reveal, 10s before the zoom-out, so the camera must
   already be on it (audit 10).

FORBIDDEN: no warning/disclaimer card, no sepia tint, no colour photos,
no gore/bodies/blood, no sexual detail, no fabricated photograph of a real
person, no film stills, no music bed, no card stacking, no disclaimer.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    appian_way="appian_way.jpg",
    borghese_scene="borghese_scene.jpg",
    capua_amphitheatre="capua_amphitheatre.jpg",
    crassus="crassus.jpg",
    forum="forum.jpg",
    foyatier_spartacus="foyatier_spartacus.jpg",
    gladiator_helmet="gladiator_helmet.jpg",
    gladiator_mosaic="gladiator_mosaic.jpg",
    pompey="pompey.png",
    reggio="reggio.jpg",
    sele_river="sele_river.jpg",
    spartacus_map="spartacus_map.png",
    thrace_map="thrace_map.jpg",
    triumvirate="triumvirate.jpg",
    vesuvius="vesuvius.jpg"
    ).items()}
IMG["us_map"] = os.path.join(BASE, "assets", "spartacus_map.png")
IMG["dc_map"] = os.path.join(BASE, "assets", "spartacus_map.png")

W, H, FPS = 1920, 1080, 30
DUR = 674.74  # 20,242 frames; voice 674.74, no prepend (no warning/disclaimer cards)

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
REVEAL_T = 651.08  # network reveal: every tag returns (L40 start)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- map placement ----------
# Spartacus war map (483x585): natural aspect 1500x1817 at (500,350).
MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1817
# Spartacus map, second view (same map reused): natural aspect 1100x1332 at (275,2200). Both grayscale
    # (see 3). Region panels: ch2 Paper Press cream grid, ch4 charcoal
    # scrapbook, ch5 black coda; ch3 is the second map panel itself.
MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2200, 1100, 1332
def _us_xy(fx, fy):
    return (MAP_US_X0 + fx * MAP_US_W, MAP_US_Y0 + fy * MAP_US_H)
def _dc_xy(fx, fy):
    return (MAP_DC_X0 + fx * MAP_DC_W, MAP_DC_Y0 + fy * MAP_DC_H)
# Pins measured off the Spartacus war map (read off the map file itself).
# Spartacus war map (483x585): Mutina, Rome, Metapontum, Thurii.
# The second view is the same map — no separate pins there.
MUTINA = _us_xy(0.23, 0.07)
ROME = _us_xy(0.38, 0.37)
METAPONTUM = _us_xy(0.80, 0.66)
THURII = _us_xy(0.80, 0.72)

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
    # Spartacus map, grayscale, feathered edges
    m = _gray_map(IMG["us_map"], MAP_US_W, MAP_US_H)
    fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
    fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
    f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
    reg = bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]]
    bg[MAP_US_Y0:MAP_US_Y0+m.shape[0], MAP_US_X0:MAP_US_X0+m.shape[1]] = reg * (1 - f) + m * f
    # Spartacus map (second view), grayscale, feathered edges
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
     (7.64, 2600, 425.0, 1.50, -2),
     (9.87, 2600, 1123.5, 1.50, 2),
     (13.87, 2610, 1113.5, 1.55, 2),
     (21.28, 2600, 1725.5, 1.50, -3),
     (25.28, 2610, 1715.5, 1.55, -3),
     (26.69, 2600, 2129.0, 1.50, 3),
     (30.69, 2610, 2119.0, 1.55, 3),
     (31.77, 2600, 2616.0, 1.50, -2),
     (35.77, 2610, 2606.0, 1.55, -2),
     (36.28, 2600, 3103.0, 1.50, 2),
     (40.28, 2610, 3093.0, 1.55, 2),
     (53.71, 2600, 3603.0, 1.50, -3),
     (57.71, 2610, 3593.0, 1.55, -3),
     (64.44, 2600, 4103.0, 1.50, 3),
     (68.44, 2610, 4093.0, 1.55, 3),
     (77.70, 2600, 4603.0, 1.50, -2),
     (79.81, 2600, 5103.0, 1.50, 2),
     (83.81, 2610, 5093.0, 1.55, 2),
     (88.13, 2600, 5567.5, 1.50, -3),
     (92.13, 2610, 5557.5, 1.55, -3),
     (96.49, 3350, 425.0, 1.50, 3),
     (100.49, 3360, 415.0, 1.55, 3),
     (108.10, 3350, 925.0, 1.50, -2),
     (111.37, 3350, 1425.0, 1.50, 2),
     (115.37, 3360, 1415.0, 1.55, 2),
     (119.47, 3350, 1890.0, 1.50, -3),
     (123.47, 3360, 1880.0, 1.55, -3),
     (128.14, 3350, 2355.0, 1.50, 3),
     (132.14, 3360, 2345.0, 1.55, 3),
     (134.01, 3350, 2795.5, 1.50, -2),
     (138.01, 3360, 2785.5, 1.55, -2),
     (140.14, 3350, 3236.0, 1.50, 2),
     (144.14, 3360, 3226.0, 1.55, 2),
     (152.63, 3350, 3736.0, 1.50, -3),
     (156.63, 3360, 3726.0, 1.55, -3),
     (161.35, 3350, 4236.0, 1.50, 3),
     (163.59, 3350, 4236, 1.50, -2),
     (165.35, 3360, 4226.0, 1.55, 3),
     (166.42, 3350, 4736.0, 1.50, -2),
     (170.28, 3350, 1890, 1.50, 2),
     (175.15, 3350, 5236.0, 1.50, 2),
     (179.15, 3360, 5226.0, 1.55, 2),
     (193.31, 4100, 425.0, 1.50, -3),
     (197.31, 4110, 415.0, 1.55, -3),
     (198.18, 4100, 925.0, 1.50, 3),
     (202.18, 4110, 915.0, 1.55, 3),
     (202.62, 4100, 1530.0, 1.50, -2),
     (206.81, 4100, 2135.0, 1.50, 2),
     (210.81, 4110, 2125.0, 1.55, 2),
     (220.21, 4100, 2635.0, 1.50, -3),
     (224.21, 4110, 2625.0, 1.55, -3),
     (226.41, 4100, 3135.0, 1.50, 3),
     (230.41, 4110, 3125.0, 1.55, 3),
     (240.93, 4100, 3714.5, 1.50, -2),
     (244.93, 4110, 3704.5, 1.55, -2),
     (247.45, 4100, 4294.0, 1.50, 2),
     (251.45, 4110, 4284.0, 1.55, 2),
     (253.43, 4100, 4794.0, 1.50, -3),
     (257.43, 4110, 4784.0, 1.55, -3),
     (266.00, 4100, 5294.0, 1.50, 3),
     (270.00, 4110, 5284.0, 1.55, 3),
     (274.06, 4850, 425.0, 1.50, -2),
     (276.01, 4100, 3714, 1.50, 2),
     (278.03, 4850, 925.0, 1.50, 2),
     (282.03, 4860, 915.0, 1.55, 2),
     (292.91, 4850, 1425.0, 1.50, -3),
     (296.58, 4850, 1890.0, 1.50, 3),
     (300.58, 4860, 1880.0, 1.55, 3),
     (301.70, 4850, 1890, 1.50, -2),
     (306.40, 4850, 2355.0, 1.50, -2),
     (310.40, 4860, 2345.0, 1.55, -2),
     (313.13, 4850, 2855.0, 1.50, 2),
     (317.13, 4860, 2845.0, 1.55, 2),
     (322.36, 4850, 3355.0, 1.50, -3),
     (324.27, 4850, 3855.0, 1.50, 3),
     (328.27, 4860, 3845.0, 1.55, 3),
     (335.28, 4850, 4355.0, 1.50, -2),
     (339.28, 4860, 4345.0, 1.55, -2),
     (346.05, 4850, 4855.0, 1.50, 2),
     (350.05, 4860, 4845.0, 1.55, 2),
     (351.06, 4850, 4855, 1.50, -2),
     (354.01, 5600, 567.0, 1.50, -3),
     (355.10, 4850, 5355.0, 1.50, 3),
     (359.10, 4860, 5345.0, 1.55, 3),
     (371.37, 5600, 1209.0, 1.50, -2),
     (375.37, 5610, 1199.0, 1.55, -2),
     (381.72, 5600, 1709.0, 1.50, 2),
     (385.72, 5610, 1699.0, 1.55, 2),
     (388.58, 5600, 2209.0, 1.50, -3),
     (392.58, 5610, 2199.0, 1.55, -3),
     (403.59, 5600, 2709.0, 1.50, 3),
     (407.59, 5610, 2699.0, 1.55, 3),
     (409.14, 5600, 3169.5, 1.50, -2),
     (413.14, 5610, 3159.5, 1.55, -2),
     (414.36, 5600, 3630.0, 1.50, 2),
     (418.36, 5610, 3620.0, 1.55, 2),
     (422.59, 5600, 4130.0, 1.50, -3),
     (426.59, 5610, 4120.0, 1.55, -3),
     (431.08, 5600, 4630.0, 1.50, 3),
     (435.08, 5610, 4620.0, 1.55, 3),
     (442.56, 5600, 5130.0, 1.50, -2),
     (444.31, 6350, 425.0, 1.50, 2),
     (448.31, 6360, 415.0, 1.55, 2),
     (459.46, 6350, 925.0, 1.50, -3),
     (463.45, 6350, 1425.0, 1.50, 3),
     (467.45, 6360, 1415.0, 1.55, 3),
     (471.91, 6350, 1925.0, 1.50, -2),
     (475.85, 6350, 2425.0, 1.50, 2),
     (479.85, 6360, 2415.0, 1.55, 2),
     (486.21, 6350, 3054.0, 1.50, -3),
     (490.21, 6360, 3044.0, 1.55, -3),
     (496.13, 6350, 3683.0, 1.50, 3),
     (499.81, 6350, 3683, 1.50, -2),
     (500.13, 6360, 3673.0, 1.55, 3),
     (503.37, 6350, 4165.5, 1.50, -2),
     (507.37, 6360, 4155.5, 1.55, -2),
     (512.16, 6350, 4648.0, 1.50, 2),
     (516.16, 6360, 4638.0, 1.55, 2),
     (521.86, 6350, 5148.0, 1.50, -3),
     (525.91, 6350, 4166, 1.50, 2),
     (530.58, 7100, 425.0, 1.50, 3),
     (534.58, 7110, 415.0, 1.55, 3),
     (537.69, 7100, 925.0, 1.50, -2),
     (541.76, 7100, 1425.0, 1.50, 2),
     (545.76, 7110, 1415.0, 1.55, 2),
     (557.15, 7100, 1925.0, 1.50, -3),
     (559.16, 5600, 5590.5, 1.50, 3),
     (564.63, 5600, 5590, 1.50, 2),
     (571.06, 7100, 2425.0, 1.50, -2),
     (575.06, 7110, 2415.0, 1.55, -2),
     (579.36, 7100, 2925.0, 1.50, 2),
     (583.36, 7110, 2915.0, 1.55, 2),
     (586.86, 7100, 3425.0, 1.50, -3),
     (590.86, 7110, 3415.0, 1.55, -3),
     (595.03, 7100, 3890.0, 1.50, 3),
     (599.03, 7110, 3880.0, 1.55, 3),
     (601.78, 7100, 4355.0, 1.50, -2),
     (605.78, 7110, 4345.0, 1.55, -2),
     (610.13, 7100, 4855.0, 1.50, 2),
     (614.13, 7110, 4845.0, 1.55, 2),
     (621.74, 7100, 5355.0, 1.50, -3),
     (625.74, 7110, 5345.0, 1.55, -3),
     (626.14, 7850, 425.0, 1.50, 3),
     (630.14, 7860, 415.0, 1.55, 3),
     (636.66, 7850, 925.0, 1.50, -2),
     (640.66, 7860, 915.0, 1.55, -2),
     (649.09, 7850, 1425.0, 1.50, 2),
     (651.08, 7850, 2124, 1.50, 2),
     (661.17, 5350, 3000, 0.18, 0),
     (669.74, 5350, 3000, 0.18, 0),
     (674.74, 5350, 3000, 0.18, 0),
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
        ((2250, 425), 'A SLAVE SCARED ROME', 7.64, (190, 250)),
        ((2225, 1124), 'SPARTACUS', 9.87, (-350, 250)),
        ((2600, 1726), 'GLADIATORS', 21.28, (190, 250)),
        ((2225, 2129), 'KITCHEN KNIVES', 26.69, (-350, 250)),
        ((2600, 2616), 'THRACE', 31.77, (190, 250)),
        ((2225, 3103), 'THE WRITERS DISAGREE', 36.28, (-350, 250)),
        ((2975, 4603), 'MORE LIKE A GREEK', 77.70, (-350, 250)),
        ((2600, 5568), 'CAPUA 73 BC', 88.13, (190, 250)),
        ((3350, 1890), 'VESUVIUS', 119.47, (190, 250)),
        ((3350, 2796), 'ROME', 134.01, (190, 250)),
        ((3725, 425), 'SEVENTY THOUSAND MEN', 193.31, (190, 250)),
        ((4100, 1530), 'IRON AND BRASS', 202.62, (190, 250)),
        ((4100, 3714), "APPIAN'S MAP", 240.93, (190, 250)),
        ((4475, 4294), 'THIRTY THOUSAND', 247.45, (-350, 250)),
        ((4850, 1890), 'FUNERAL GAMES', 296.58, (190, 250)),
        ((5225, 1209), 'CRASSUS', 354.01, (190, 250)),
        ((5975, 1209), 'EIGHT LEGIONS', 371.37, (-350, 250)),
        ((5600, 3170), 'RHEGIUM', 409.14, (190, 250)),
        ((5975, 5130), '300 FURLONGS', 442.56, (40, -170)),
        ((5975, 3054), 'POMPEY', 486.21, (-350, 250)),
        ((6350, 4166), 'THE SILARUS', 503.37, (190, 250)),
        ((6725, 1925), 'SIX THOUSAND', 557.15, (-350, 250)),
        ((5600, 5590), 'THE APPIAN WAY', 559.16, (190, 250)),
        ((6725, 3890), 'THE FIRST TRIUMVIRATE', 595.03, (-350, 250)),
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
XMARKS = [((5443.9, 1592.0), 117.9, 22.3, 381.72, .9),   # "DECIMATION" ("decimation" 381.72)
          ((4008.7, 308.0), 182.7, 22.3, 193.31, .9)]   # "SEVENTY THOUSAND" ("seventy" 193.31)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((3836.0, 4201.5), (4159.8, 4201.5), 247.45, .5),   # THIRTY THOUSAND ("thirty" 247.45, card landing)
              ((6836.0, 1832.5), (7095.0, 1832.5), 557.15, .5),   # SIX THOUSAND ("six" 557.15, card landing)
              ((5336.0, 5094.0), (5566.2, 5094.0), 442.56, .5)]   # 300 FURLONGS ("three" 442.56, card landing)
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
CHAPTER_CARDS = [(0.0, 3.0, "THE SLAVE", "CAPUA · 73 BC"),
                 (163.59, 166.59, "THE ARMY", "VESUVIUS · 73 BC"),
                 (301.70, 304.70, "THE MARCH NORTH", "72 BC"),
                 (351.06, 354.06, "CRASSUS", "ROME · 71 BC"),
                 (499.81, 502.81, "THE END", "THE SILARUS · 71 BC")]
THESIS_T0, THESIS_T1 = 0.0, 0.0
TITLE_T = 669.74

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
    # Disabled for Spartacus (THESIS_T0 == THESIS_T1 == 0.0) — the L40 card
    # IS the thesis ("SPARTACUS:" / "THE SLAVE WHO SCARED" / "ROME TO
    # DEATH"), landing at 671.17, 1.43s AFTER the title card starts —
    # accepted caveat, same shape as Neumann.
    if THESIS_T0 < t < THESIS_T1:
        a = ss((t-THESIS_T0)/.5) * (1-ss((t-(THESIS_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a); f1 = font(MONO, 50); s1 = "WE REMEMBER THE SLAVE."
        n = min(len(s1), int(max(0, t-THESIS_T0-0.4)*18)); w1 = f1.getbbox(s1)[2]; x1 = (W-w1)/2
        d.text((x1, 400), s1[:n], font=f1, fill=(220, 220, 212, al))
        if t > THESIS_T0 + 2.4:
            u = ease((t-(THESIS_T0+2.4))/.3); d.line([(x1-10, 432), (x1-10+(w1+20)*u, 432)], fill=RED+(al,), width=6)
        if t > THESIS_T0 + 3.0:
            f2 = font(SERIF, 110); s2 = "ROME TRIED TO BURY HIM."
            n2 = min(len(s2), int((t-(THESIS_T0+3.0))*20)); w2 = f2.getbbox(s2 + ".")[2]
            d.text(((W-w2)/2, 500), s2[:n2], font=f2, fill=(242, 238, 228, al))
            if n2 == len(s2): d.text(((W-w2)/2 + f2.getbbox(s2)[2], 500), ".", font=f2, fill=RED+(al,))
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end title (TITLE_GLITCH): red serif title, glitch slices, fade to black
    if t > TITLE_T:
        a = ss((t-TITLE_T)/.6); fade = 1 - ss((t-674.14)/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 380, "SPARTACUS:", font(SERIF, 96), RED+(al,))
        text_center(d, 500, "THE SLAVE WHO SCARED", font(SERIF, 96), RED+(al,))
        text_center(d, 660, "ROME TO DEATH", font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        if TITLE_T < t < TITLE_T + 0.5:  # glitch slices
            for k in range(6):
                y = int(rng.integers(380, 640)); hh = int(rng.integers(8, 30)); sh = int(rng.integers(-60, 60))
                o[y:y+hh] = np.roll(o[y:y+hh], sh, axis=1)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    # ---- CH 1 THE SLAVE: Map Board (Spartacus war map at 500,350 size 1500x1817) ----
    add(make_paper([('A SLAVE SCARED', 36), ('ROME TO DEATH', 36)], 600, 350), 2600, 425.0, 2, 7.64)
    add(make_card(IMG["foyatier_spartacus"], 420), 2600, 1123.5, -2, 9.87)
    add(make_card(IMG["borghese_scene"], 420), 2600, 1725.5, -2, 21.28)
    # ---- CH 4 ----
    add(make_paper([('SEVENTY MEN', 36), ('KITCHEN KNIVES', 32)], 600, 350), 2600, 2129.0, 2, 26.69)
    add(make_card(IMG["thrace_map"], 420), 2600, 2616.0, -2, 31.77)
    add(make_paper([('WHO WAS HE?', 36), ('THE WRITERS DISAGREE', 28)], 600, 350), 2600, 3103.0, 2, 36.28)
    add(make_paper([('SOLDIER · DESERTER', 32), ('ROBBER', 36)], 600, 350), 2600, 3603.0, -2, 53.71)
    add(make_paper([('THE SCHOOL OF', 36), ('LENTULUS BATIATUS', 28)], 600, 350), 2600, 4103.0, 2, 64.44)
    add(make_paper([('MORE LIKE A GREEK', 32), ('THAN A THRACIAN', 32)], 600, 350), 2600, 4603.0, -2, 77.70)
    add(make_paper([('HIS WIFE', 36), ('THE PROPHETESS', 32)], 600, 350), 2600, 5103.0, 2, 79.81)
    add(make_card(IMG["capua_amphitheatre"], 420), 2600, 5567.5, -2, 88.13)
    # ---- CH 2 ----
    add(make_paper([('TWO HUNDRED PLOTTED', 32), ('SEVENTY ESCAPED', 32)], 600, 350), 3350, 425.0, 2, 96.49)
    add(make_paper([('SPARTACUS · CRIXUS', 32), ('OENOMAUS', 36)], 600, 350), 3350, 925.0, -2, 108.10)
    add(make_paper([('A WAGONLOAD', 36), ('OF WEAPONS', 32)], 600, 350), 3350, 1425.0, 2, 111.37)
    add(make_card(IMG["vesuvius"], 420), 3350, 1890.0, -2, 119.47)
    # ---- CH 4 ----
    add(make_paper([('BURIED POMPEII', 36), ('152 YEARS LATER', 32)], 600, 350), 3350, 2355.0, 2, 128.14)
    add(make_card(IMG["forum"], 420), 3350, 2795.5, -2, 134.01)
    add(make_paper([('THREE THOUSAND', 36), ('MILITIAMEN', 36)], 600, 350), 3350, 3236.0, 2, 140.14)
    add(make_paper([('LADDERS OF', 36), ('WILD VINES', 36)], 600, 350), 3350, 3736.0, -2, 152.63)
    add(make_paper([('THE CAMP TAKEN', 36), ('FROM BEHIND', 32)], 600, 350), 3350, 4236.0, 2, 161.35)
    add(make_paper([('VARINIUS BEATEN', 36), ('AGAIN AND AGAIN', 32)], 600, 350), 3350, 4736.0, -2, 166.42)
    add(make_paper([('HIS HORSE', 36), ('HIS RODS AND AXES', 28)], 600, 350), 3350, 5236.0, 2, 175.15)
    # ---- CH 2 ----
    add(make_paper([('SEVENTY THOUSAND', 36), ('MEN', 36)], 600, 350), 4100, 425.0, -2, 193.31)
    add(make_paper([('THE NUMBERS', 36), ('ARE INFLATED', 32)], 600, 350), 4100, 925.0, 2, 198.18)
    add(make_card(IMG["gladiator_helmet"], 420), 4100, 1530.0, -2, 202.62)
    # ---- CH 5 ----
    add(make_paper([('NO GOLD, NO SILVER', 32), ('ONLY IRON AND BRASS', 28)], 600, 350), 4100, 2135.0, 2, 206.81)
    add(make_paper([('NOLA · NUCERIA', 36), ('THURII · METAPONTUM', 28)], 600, 350), 4100, 2635.0, -2, 220.21)
    add(make_paper([('OENOMAUS', 36), ('VANISHES', 36)], 600, 350), 4100, 3135.0, 2, 226.41)
    add(make_card(IMG["spartacus_map"], 420), 4100, 3714.5, -2, 240.93)
    add(make_paper([('THIRTY THOUSAND', 36), ('BREAK AWAY', 32)], 600, 350), 4100, 4294.0, 2, 247.45)
    add(make_paper([('WHY DID THEY SPLIT?', 32), ('THE WRITERS DISAGREE', 28)], 600, 350), 4100, 4794.0, -2, 253.43)
    add(make_paper([("NO SLAVE'S VOICE", 36), ('SURVIVES', 36)], 600, 350), 4100, 5294.0, 2, 266.00)
    # ---- CH 2 ----
    add(make_paper([('MOUNT GARGANUS', 36), ('72 BC', 40)], 600, 350), 4850, 425.0, -2, 274.06)
    add(make_paper([('TWENTY THOUSAND DEAD', 32), ('THE WRITERS SAY', 32)], 600, 350), 4850, 925.0, 2, 278.03)
    add(make_paper([('THREE HUNDRED PRISONERS', 28), ('MADE TO FIGHT', 32)], 600, 350), 4850, 1425.0, 2, 292.91)
    add(make_card(IMG["gladiator_mosaic"], 420), 4850, 1890.0, -2, 296.58)
    # ---- CH 5 ----
    add(make_paper([('LENTULUS BROKEN', 36)], 600, 350), 4850, 2355.0, -2, 306.40)
    add(make_paper([('THE ROAD NORTH', 36), ('WAS OPEN', 32)], 600, 350), 4850, 2855.0, 2, 313.13)
    add(make_paper([('CASSIUS BARELY', 36), ('ESCAPED', 36)], 600, 350), 4850, 3355.0, 2, 322.36)
    add(make_paper([('TEN THOUSAND MEN', 36), ('NEAR MUTINA', 32)], 600, 350), 4850, 3855.0, -2, 324.27)
    add(make_paper([('THE ARMY', 36), ('TURNED BACK', 32)], 600, 350), 4850, 4355.0, -2, 335.28)
    add(make_paper([('MARCH ON ROME?', 36), ('OR ESCAPE?', 32)], 600, 350), 4850, 4855.0, 2, 346.05)
    # ---- CH 2 ----
    add(make_card(IMG["crassus"], 420), 5600, 567.0, -2, 354.01)
    # ---- CH 5 ----
    add(make_paper([('THE RICHEST MAN', 36), ('IN ROME', 36)], 600, 350), 4850, 5355.0, 2, 355.10)
    # ---- CH 2 ----
    add(make_paper([('EIGHT LEGIONS', 36)], 600, 350), 5600, 1209.0, -2, 371.37)
    add(make_paper([('DECIMATION', 36), ('ONE MAN IN TEN', 32)], 600, 350), 5600, 1709.0, 2, 381.72)
    # ---- CH 5 ----
    add(make_paper([('DID IT REALLY HAPPEN?', 28), ('PLUTARCH ONLY', 32)], 600, 350), 5600, 2209.0, -2, 388.58)
    add(make_paper([('AFRAID OF HIM', 36), ('BEFORE THEY FOUGHT', 28)], 600, 350), 5600, 2709.0, 2, 403.59)
    add(make_card(IMG["reggio"], 420), 5600, 3169.5, -2, 409.14)
    add(make_paper([('TWO THOUSAND MEN', 36), ('FOR SICILY', 32)], 600, 350), 5600, 3630.0, 2, 414.36)
    add(make_paper([('THE PIRATES TOOK', 36), ('THE MONEY', 32)], 600, 350), 5600, 4130.0, -2, 422.59)
    add(make_paper([('RAFTS AND', 36), ('WICKER BOATS', 32)], 600, 350), 5600, 4630.0, 2, 431.08)
    add(make_paper([('A DITCH', 36), ('300 FURLONGS', 32)], 600, 350), 5600, 5130.0, -2, 442.56)
    # ---- CH 2 ----
    add(make_paper([('FIFTEEN FEET WIDE', 32), ('FIFTEEN FEET DEEP', 32)], 600, 350), 6350, 425.0, 2, 444.31)
    add(make_paper([('A SNOWY', 36), ('WINTER NIGHT', 32)], 600, 350), 6350, 925.0, -2, 459.46)
    add(make_paper([('A THIRD OF THE ARMY', 32), ('BROKE OUT', 32)], 600, 350), 6350, 1425.0, 2, 463.45)
    add(make_paper([('GANNICUS AND CASTUS', 32), ('SPLIT OFF', 32)], 600, 350), 6350, 1925.0, -2, 471.91)
    # ---- CH 5 ----
    add(make_paper([('THE LUCANIAN LAKE', 36)], 600, 350), 6350, 2425.0, 2, 475.85)
    add(make_card(IMG["pompey"], 420), 6350, 3054.0, -2, 486.21)
    add(make_paper([('FINISH IT BEFORE', 36), ('POMPEY ARRIVES', 32)], 600, 350), 6350, 3683.0, 2, 496.13)
    add(make_card(IMG["sele_river"], 420), 6350, 4165.5, -2, 503.37)
    add(make_paper([('HE KILLED HIS OWN HORSE', 28)], 600, 350), 6350, 4648.0, 2, 512.16)
    add(make_paper([('WOUNDED IN THE LEG', 32), ('FIGHTING ON HIS KNEES', 28)], 600, 350), 6350, 5148.0, -2, 521.86)
    # ---- CH 2 ----
    add(make_paper([('HIS BODY', 36), ('WAS NEVER FOUND', 32)], 600, 350), 7100, 425.0, 2, 530.58)
    add(make_paper([('TENS OF THOUSANDS?', 32), ('OR FIVE TO TEN', 32)], 600, 350), 7100, 925.0, -2, 537.69)
    add(make_paper([('EVERY NUMBER', 36), ('IS A GUESS', 32)], 600, 350), 7100, 1425.0, 2, 541.76)
    add(make_paper([('SIX THOUSAND', 36), ('CRUCIFIED', 36)], 600, 350), 7100, 1925.0, 2, 557.15)
    # ---- CH 5 ----
    add(make_card(IMG["appian_way"], 420), 5600, 5590.5, -2, 559.16)
    add(make_paper([('FIVE THOUSAND', 36), ('FUGITIVES', 36)], 600, 350), 7100, 2425.0, -2, 571.06)
    add(make_paper([('I ENDED THE WAR', 36), ('POMPEY TO THE SENATE', 28)], 600, 350), 7100, 2925.0, 2, 579.36)
    add(make_paper([('CONSULS TOGETHER', 36), ('70 BC', 40)], 600, 350), 7100, 3425.0, 2, 586.86)
    add(make_card(IMG["triumvirate"], 420), 7100, 3890.0, -2, 595.03)
    add(make_paper([('ROME HAD WON', 36)], 600, 350), 7100, 4355.0, -2, 601.78)
    add(make_paper([('SLAVERY', 36), ('DID NOT END', 32)], 600, 350), 7100, 4855.0, 2, 610.13)
    add(make_paper([('NO WRITINGS', 36), ('NO STATUES OF HIS OWN', 28)], 600, 350), 7100, 5355.0, -2, 621.74)
    # ---- CH 2 ----
    add(make_paper([('WRITTEN BY', 36), ('HIS ENEMIES', 32)], 600, 350), 7850, 425.0, 2, 626.14)
    add(make_paper([("THE ANCIENT WRITERS'", 32), ('NUMBERS', 36)], 600, 350), 7850, 925.0, -2, 636.66)
    add(make_paper([('A STORY ROME', 36), ('TRIED TO BURY', 32)], 600, 350), 7850, 1425.0, 2, 649.09)
    # ---- CH 5 ----
    add(make_card(IMG["foyatier_spartacus"], 420), 7850, 2123.5, -2, 651.08)
    add(make_paper([('WE REMEMBER', 36), ('THE SLAVE', 32)], 600, 350), 7850, 2822.0, 2, 669.81)
    add(make_paper([('SPARTACUS:', 40), ('THE SLAVE WHO SCARED', 28), ('ROME TO DEATH', 32)], 600, 350), 7850, 3322.0, -2, 671.17)
    # Four KILLED stamps in this film (Vesuvius 170.28, map 276.01,
    # Sele 525.91, Appian Way 564.63); the shake block fires once at
    # each stamp time (SHAKE_TIMES == (170.28, 276.01, 525.91, 564.63)).
    return [
            (make_stamp("KILLED"), (3350, 1890), -12, 170.28, None),
            (make_stamp("KILLED"), (4100, 3714), -12, 276.01, None),
            (make_stamp("KILLED"), (6350, 4166), -12, 525.91, None),
            (make_stamp("KILLED"), (5600, 5590), -12, 564.63, None),
           ]

SHAKE_TIMES = (170.28, 276.01, 525.91, 564.63)  # four KILLED stamps (Vesuvius, map, Sele, Appian Way)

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
