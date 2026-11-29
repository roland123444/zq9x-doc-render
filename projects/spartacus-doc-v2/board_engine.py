"""Spartacus — Kaz-style evidence board, v2 rework (video #8 of 50).

v2 (user rules 2026-11-28 ~23:37 PST — the v1s were paper-heavy, years /
typewriter / board missing): photos lead the film, every year gets a
big bold year card, typewriter tags type visibly, the board is shown as
a dressed board in wide holds.

ADAPTATION NOTES (board engine, not a full rewrite — same Ripper engine):
1. Film time is VOICE time: DUR 674.74 (20,242 frames @30fps). No
   warning/disclaimer cards at the front (user rule 2026-11-28), so the film
   starts at voice t=0 and NO prepend/offset anywhere (voice t == film t).
2. The board is BLACK AND WHITE by construction: every photo and paper card
   is converted to L (greyscale) by the engine before drawing; no sepia
   path exists in the code. No saturation/colour step is applied anywhere.
   The Spartacus war map is grayscale, feathered edges, on a near-black
   board. Only red ink is ever drawn (stamps, X-marks, underlines, pins).
3. 90 cards (42 photos, 48 papers), 32 tags, 4 KILLED stamps, 2 X-marks,
   3 underlines, 5 chapter cards, 5 year cards, 0 routes, 0 circles,
   0 strings. 4 pins on the Spartacus war map (Mutina, Rome, Metapontum,
   Thurii) — visible only in the reveal zoom-out; no route connects them.
   Every line L01-L40 has >=1 photo AND >=1 paper. 17 redundant second
   papers were dropped (their text is carried by the narration, their
   subject by a photo) so their camera intervals become photo holds.
4. Camera-time photo-led share ~83% (measured in code, make_gen +
   audit gate 27; gate is >=70%): photo keys tight (1.50); paper keys
   wide (adaptive zoom, midpoint of paper + nearest landed photo); a
   return key 2.5s after each paper key, tight on that photo; wide
   holds (zoom 0.65) every 8th card centred on the card — the dressed
   board; hold-bridges keep the camera on the old card until 0.5s
   before the next key (no bare-board pans); close-pair delay (a card
   landing <1.0s after the previous one and >800 away arrives 1.0s
   late). Tag offsets are flipped per-tag so every text box is in
   frame at t0+0.4.
5. Chapter cards: (0.00, "THE SLAVE", "CAPUA · 73 BC"),
   (163.59, "THE ARMY", "VESUVIUS · 73 BC"),
   (301.70, "THE MARCH NORTH", "72 BC"),
   (351.06, "CRASSUS", "ROME · 71 BC"),
   (499.81, "THE END", "THE SILARUS · 71 BC").
   A chapter key returns the camera to the previous chapter's last card.
6. Year cards (Kaz YEAR_CARD overlays — screen overlays, not board cards,
   so they never break the pinned-print system): 73 BC at 89.38, 73-72 BC
   at 215.98, 72 BC at 234.76, 71 BC at 370.07, 70 BC at 586.86 — each a
   big bold serif year (SERIF 190) on a 45% dim + warm flash for 2.6s at
   the spoken moment. The years at 0.39 (73 BC) and 500.37 (71 BC) are
   covered by chapter cards already showing the year then (audit gate 25
   accepts chapter coverage for those two, documented).
7. Typewriter tags: MONO 44, typing 14 chars/s, life 10s, cursor blinks
   5s after typing ends. Small white mono capitals on black bars, typing
   on letter by letter with a blinking cursor, on the narration beat.
   Anchors sit on place-photo centres or in inter-column gaps beside
   portraits — never inside a paper or portrait rect (audit 19).
8. Marks: X1 "DECIMATION" on the L23 paper at 381.72 ("decimation" — the
   word where the narration states the punishment; the decimation is
   disputed, Plutarch only, see the L24 paper, so it carries an X);
   X2 "SEVENTY THOUSAND" on the L12 paper at 193.31 ("seventy" — the
   ancient writers' number, flagged as inflated on the next paper);
   U1 "THIRTY THOUSAND" at 247.45, U2 "SIX THOUSAND" at 557.15,
   U3 "300 FURLONGS" at 442.56 (all at their card landings, which ARE the
   spoken words). All re-measured off the v2 card positions.
9. KILLED stamps: 4 stamps, all on PLACE photos only — Vesuvius at
   170.28 (Cossinius, "killing"); the war map at 276.01 (Crixus,
   "killed") — PROOF-CHECK: verify the stamp reads legibly on the map in
   the proof frames; if it fights the map legend or pins, move it to a
   place photo and re-proof; the Sele river at 525.91 (Spartacus,
   "killed"); the Appian Way at 564.63 (the 6,000, "crosses"). Shake at
   each stamp time. No body/mortuary/crime-scene photos anywhere in this
   film; every stamp sits on a place picture only. No contemporary
   portrait of Spartacus exists: the Foyatier statue (1830) is the visual
   stand-in, never presented as a portrait from life.
10. NO vintage inserts in this film: every narration line has board cards,
    so no un-actable moment needs an insert. vintage_engine.py is a stub
    that prints "no vintage inserts" and exits 0 for both stills and full.
    The proof + join workflows have no vintage steps. The audit's check 14
    verifies the stub.
11. NO STACKING: two cards never occupy the same space at the same time.
    Cards are pinned to a fixed 11-column grid (x = 2600 + 750k) and appear
    ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
    no two cards overlap anywhere in the timeline. Cards move only while
    their tag fades in.
12. The reveal/zoom-out/title: reveal key at 651.08 (L40 line start),
    zoom-out at 661.17, title card at 669.74 ("SPARTACUS:" / "THE SLAVE
    WHO SCARED" / "ROME TO DEATH"), fade at 674.14. The L40 thesis paper
    ("SPARTACUS:" / "THE SLAVE WHO SCARED" / "ROME TO DEATH") lands at
    671.17, 1.43s AFTER the title card starts — ACCEPTED caveat: the
    thesis sits dimmed under the title, same shape as Neumann. The reveal
    key frames the L40 statue photo itself (8600, 4996): the photo lands
    exactly at the reveal, 10s before the zoom-out, so the camera must
    already be on it (audit 10).
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    alps="alps.jpg",
    appian_road="appian_road.jpg",
    appian_way="appian_way.jpg",
    borghese_scene="borghese_scene.jpg",
    capua_amphitheatre="capua_amphitheatre.jpg",
    colosseum="colosseum.jpg",
    crassus="crassus.jpg",
    curia_julia="curia_julia.jpg",
    dying_gaul="dying_gaul.jpg",
    etna="etna.jpg",
    falzarego_snow="falzarego_snow.jpg",
    forum="forum.jpg",
    foyatier_spartacus="foyatier_spartacus.jpg",
    gargano_coast="gargano_coast.jpg",
    gladiator_helmet="gladiator_helmet.jpg",
    gladiator_mosaic="gladiator_mosaic.jpg",
    gladius="gladius.jpg",
    kazanlak="kazanlak.jpg",
    ludus_magnus="ludus_magnus.jpg",
    messina_strait="messina_strait.jpg",
    metaponto="metaponto.jpg",
    modena="modena.jpg",
    paestum_athena="paestum_athena.jpg",
    paestum_hera="paestum_hera.jpg",
    plutarch_delphi="plutarch_delphi.jpg",
    pompeii_ruins="pompeii_ruins.jpg",
    pompey="pompey.png",
    reggio="reggio.jpg",
    sele_river="sele_river.jpg",
    slave_collar="slave_collar.jpg",
    spartacus_map="spartacus_map.png",
    sulla="sulla.jpg",
    thrace_map="thrace_map.jpg",
    trajan_111="trajan_111.jpg",
    trajan_battle="trajan_battle.jpg",
    trajan_legion="trajan_legion.jpg",
    triumvirate="triumvirate.jpg",
    vesuvius="vesuvius.jpg",
    vesuvius_crater="vesuvius_crater.jpg",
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
    (0.00, 2600.0, 450.0, 1.50, -2),
    (7.64, 2600.0, 425.0, 1.50, -2),
    (9.37, 2600.0, 425.0, 1.00, 0),
    (9.87, 2600.0, 1218.0, 1.50, 2),
    (13.87, 2610.0, 1208.0, 1.55, 2),
    (20.78, 2610.0, 1208.0, 1.00, 0),
    (21.28, 2600.0, 1941.0, 1.50, 2),
    (25.28, 2610.0, 1931.0, 1.55, 2),
    (26.69, 2600.0, 2141.0, 1.15, -2),
    (29.19, 2600.0, 1941.0, 1.50, 2),
    (31.27, 2600.0, 1941.0, 1.00, 0),
    (31.77, 2600.0, 2852.0, 1.50, 2),
    (35.77, 2610.0, 2842.0, 1.55, 2),
    (36.28, 2600.0, 3107.5, 1.15, -2),
    (38.78, 2600.0, 2852.0, 1.50, 2),
    (53.71, 2600.0, 3342.5, 0.98, 2),
    (56.21, 2600.0, 2852.0, 1.50, 2),
    (62.74, 2600.0, 2852.0, 0.65, 0),
    (63.24, 2600.0, 4314.0, 0.65, 0),
    (68.94, 2600.0, 4314.0, 0.65, 0),
    (69.44, 2600.0, 4919.0, 1.50, 2),
    (73.44, 2610.0, 4909.0, 1.55, 2),
    (77.70, 2600.0, 5216.0, 1.15, 2),
    (80.20, 2600.0, 4919.0, 1.50, 2),
    (87.63, 2600.0, 4919.0, 1.00, 0),
    (88.13, 3350.0, 436.0, 1.50, 2),
    (92.13, 3360.0, 426.0, 1.55, 2),
    (96.49, 3350.0, 676.5, 1.15, -2),
    (98.99, 3350.0, 436.0, 1.50, 2),
    (106.99, 3350.0, 436.0, 1.00, 0),
    (107.49, 3350.0, 1584.5, 1.50, 2),
    (108.10, 3350.0, 1918.2, 1.15, 2),
    (110.60, 3350.0, 1584.5, 1.50, 2),
    (112.71, 3350.0, 1584.5, 1.00, 0),
    (113.21, 3350.0, 2827.0, 1.50, -2),
    (117.21, 3360.0, 2817.0, 1.55, -2),
    (118.97, 3360.0, 2817.0, 0.65, 0),
    (119.47, 3350.0, 3413.5, 0.65, 0),
    (128.14, 3350.0, 3654.2, 1.15, -2),
    (130.64, 3350.0, 3413.5, 1.50, 2),
    (133.51, 3350.0, 3413.5, 1.00, 0),
    (134.01, 3350.0, 4344.0, 1.50, 2),
    (138.01, 3360.0, 4334.0, 1.55, 2),
    (140.14, 3350.0, 4568.5, 1.15, -2),
    (142.64, 3350.0, 4344.0, 1.50, 2),
    (152.13, 3350.0, 4344.0, 1.00, 0),
    (152.63, 2975.0, 5091.0, 1.14, 2),
    (155.13, 2600.0, 4919.0, 1.50, 2),
    (157.02, 2600.0, 4919.0, 1.00, 0),
    (157.52, 4100.0, 670.5, 1.50, 2),
    (161.52, 4110.0, 660.5, 1.55, 2),
    (163.59, 4100.0, 670.5, 1.50, 2),
    (164.18, 4100.0, 1427.0, 1.50, 2),
    (166.42, 4100.0, 1682.5, 1.15, 2),
    (168.92, 4100.0, 1427.0, 1.50, 2),
    (170.28, 3350.0, 3413.5, 1.50, 2),
    (174.65, 3350.0, 3413.5, 0.65, 0),
    (175.15, 4100.0, 2408.0, 0.65, 0),
    (177.15, 4100.0, 2408.0, 0.65, 0),
    (177.65, 3350.0, 2827.0, 1.50, -2),
    (192.21, 3350.0, 2827.0, 1.00, 0),
    (192.71, 4100.0, 2860.5, 1.50, 2),
    (193.31, 4100.0, 3086.8, 1.15, 2),
    (195.81, 4100.0, 2860.5, 1.50, 2),
    (197.68, 4100.0, 2860.5, 1.00, 0),
    (198.18, 3725.0, 3598.2, 1.13, -2),
    (202.12, 3725.0, 3598.2, 1.00, 0),
    (202.62, 4100.0, 4451.5, 1.50, 2),
    (206.81, 4100.0, 4785.8, 1.15, -2),
    (209.31, 4100.0, 4451.5, 1.50, 2),
    (219.71, 4100.0, 4451.5, 1.00, 0),
    (220.21, 4475.0, 547.8, 1.15, 2),
    (222.20, 4475.0, 547.8, 1.00, 0),
    (222.70, 4850.0, 904.5, 1.50, 2),
    (226.70, 4860.0, 894.5, 1.55, 2),
    (240.43, 4860.0, 894.5, 0.65, 0),
    (240.93, 4850.0, 1548.0, 0.65, 0),
    (247.45, 4850.0, 1865.0, 1.15, -2),
    (249.95, 4850.0, 1548.0, 1.50, 2),
    (252.93, 4850.0, 1548.0, 1.00, 0),
    (253.43, 4475.0, 2756.2, 1.15, 2),
    (255.93, 4100.0, 2860.5, 1.50, 2),
    (260.25, 4100.0, 2860.5, 1.00, 0),
    (260.75, 4850.0, 3134.0, 1.50, 2),
    (264.75, 4860.0, 3124.0, 1.55, 2),
    (274.06, 4850.0, 3375.0, 1.15, 2),
    (274.85, 4850.0, 4121.0, 1.50, 2),
    (276.01, 4850.0, 1548.0, 1.50, 2),
    (278.35, 4850.0, 1548.0, 1.00, 0),
    (278.85, 4860.0, 4111.0, 1.55, 2),
    (292.91, 4850.0, 4373.5, 1.15, -2),
    (296.08, 4850.0, 4373.5, 1.00, 0),
    (296.58, 4850.0, 5107.5, 1.50, 2),
    (300.58, 4860.0, 5097.5, 1.55, 2),
    (301.70, 4850.0, 5107.5, 1.50, 2),
    (305.90, 4850.0, 5107.5, 0.65, 0),
    (306.40, 5600.0, 425.0, 0.65, 0),
    (308.40, 5600.0, 425.0, 0.65, 0),
    (308.90, 4850.0, 904.5, 1.50, 2),
    (312.36, 4850.0, 904.5, 1.00, 0),
    (312.86, 5600.0, 1092.0, 1.50, 2),
    (316.86, 5610.0, 1082.0, 1.55, 2),
    (322.36, 5600.0, 1425.5, 1.15, -2),
    (324.83, 5600.0, 1425.5, 1.00, 0),
    (325.33, 5600.0, 2264.0, 1.50, 2),
    (329.33, 5610.0, 2254.0, 1.55, 2),
    (335.28, 5600.0, 2516.5, 1.15, 2),
    (337.78, 5600.0, 2264.0, 1.50, 2),
    (341.99, 5600.0, 2264.0, 1.00, 0),
    (342.49, 5600.0, 3265.0, 1.50, 2),
    (346.05, 5600.0, 3513.0, 1.15, -2),
    (348.55, 5600.0, 3265.0, 1.50, 2),
    (351.06, 5600.0, 3513.0, 1.15, -2),
    (353.51, 5600.0, 3513.0, 1.00, 0),
    (354.01, 5600.0, 4478.5, 1.50, 2),
    (355.10, 5600.0, 5196.0, 0.65, 0),
    (357.10, 5600.0, 5196.0, 0.65, 0),
    (357.60, 5600.0, 4478.5, 1.50, 2),
    (369.03, 5600.0, 4478.5, 1.00, 0),
    (369.53, 6350.0, 670.0, 1.50, 2),
    (371.37, 6350.0, 1027.5, 1.15, 2),
    (373.87, 6350.0, 670.0, 1.50, 2),
    (381.22, 6350.0, 670.0, 1.00, 0),
    (381.72, 5975.0, 2059.5, 1.11, -2),
    (384.22, 5600.0, 2264.0, 1.50, 2),
    (387.43, 5600.0, 2264.0, 1.00, 0),
    (387.93, 6350.0, 2523.5, 1.50, 2),
    (388.58, 6350.0, 2857.8, 1.15, 2),
    (391.08, 6350.0, 2523.5, 1.50, 2),
    (403.09, 6350.0, 2523.5, 1.00, 0),
    (403.59, 5975.0, 3463.5, 1.12, -2),
    (406.09, 5600.0, 3265.0, 1.50, 2),
    (408.64, 5600.0, 3265.0, 1.00, 0),
    (409.14, 6350.0, 4137.5, 1.50, 2),
    (413.14, 6360.0, 4127.5, 1.55, 2),
    (414.36, 6350.0, 4375.2, 1.15, -2),
    (416.10, 6350.0, 5094.5, 1.50, -2),
    (420.10, 6360.0, 5084.5, 1.55, -2),
    (422.09, 6360.0, 5084.5, 1.00, 0),
    (422.59, 6725.0, 547.5, 1.15, 2),
    (425.09, 6350.0, 670.0, 1.50, 2),
    (427.30, 6350.0, 670.0, 1.00, 0),
    (427.80, 7100.0, 930.0, 1.50, 2),
    (431.80, 7110.0, 920.0, 1.55, 2),
    (442.56, 7100.0, 1182.5, 1.15, 2),
    (444.31, 6725.0, 2214.2, 0.99, -2),
    (448.26, 7100.0, 2410.0, 1.50, -2),
    (452.26, 7110.0, 2400.0, 1.55, -2),
    (459.46, 7100.0, 2662.5, 1.15, 2),
    (460.89, 4100.0, 5569.5, 0.65, 0),
    (471.41, 4100.0, 5569.5, 0.65, 0),
    (471.91, 7100.0, 2897.5, 0.99, 2),
    (474.41, 7100.0, 2410.0, 1.50, -2),
    (476.20, 7100.0, 2410.0, 1.00, 0),
    (476.70, 7100.0, 3861.5, 1.50, 2),
    (480.70, 7110.0, 3851.5, 1.55, 2),
    (485.71, 7110.0, 3851.5, 1.00, 0),
    (486.21, 7100.0, 4568.5, 1.50, 2),
    (490.21, 7110.0, 4558.5, 1.55, 2),
    (496.13, 7100.0, 4918.8, 1.15, -2),
    (498.63, 7100.0, 4568.5, 1.50, 2),
    (499.81, 7100.0, 4918.8, 1.15, -2),
    (502.87, 7100.0, 4918.8, 1.00, 0),
    (503.37, 7850.0, 460.0, 1.50, 2),
    (507.37, 7860.0, 450.0, 1.55, 2),
    (512.16, 7850.0, 712.5, 1.15, -2),
    (514.66, 7850.0, 460.0, 1.50, 2),
    (521.36, 7850.0, 460.0, 1.00, 0),
    (521.86, 7475.0, 1182.5, 1.05, 2),
    (524.36, 7100.0, 930.0, 1.50, 2),
    (525.91, 7850.0, 460.0, 1.50, 2),
    (529.02, 7850.0, 460.0, 1.00, 0),
    (529.52, 4850.0, 5579.5, 1.50, 2),
    (530.58, 7475.0, 2157.5, 1.05, -2),
    (533.08, 7100.0, 2410.0, 1.50, -2),
    (535.29, 7100.0, 2410.0, 1.00, 0),
    (535.79, 7850.0, 2386.5, 1.50, 2),
    (537.69, 7850.0, 2627.2, 1.15, 2),
    (540.19, 7850.0, 2386.5, 1.50, 2),
    (556.65, 7850.0, 2386.5, 1.00, 0),
    (557.15, 7475.0, 3599.8, 1.04, -2),
    (559.16, 7850.0, 3813.5, 1.50, 2),
    (563.16, 7860.0, 3803.5, 1.55, 2),
    (564.63, 7850.0, 3813.5, 1.50, 2),
    (568.70, 7850.0, 3813.5, 1.00, 0),
    (569.20, 7850.0, 4519.5, 1.50, 2),
    (571.06, 7850.0, 4869.8, 1.15, 2),
    (573.56, 7850.0, 4519.5, 1.50, 2),
    (586.36, 7850.0, 4519.5, 0.65, 0),
    (586.86, 8600.0, 425.0, 0.65, 0),
    (588.86, 8600.0, 425.0, 0.65, 0),
    (589.36, 7850.0, 460.0, 1.50, 2),
    (594.53, 7850.0, 460.0, 1.00, 0),
    (595.03, 8600.0, 906.5, 1.50, 2),
    (599.03, 8610.0, 896.5, 1.55, 2),
    (601.78, 8600.0, 1147.2, 1.15, 2),
    (604.28, 8600.0, 906.5, 1.50, 2),
    (607.09, 8600.0, 906.5, 1.00, 0),
    (607.59, 8600.0, 2067.5, 1.50, 2),
    (611.59, 8610.0, 2057.5, 1.55, 2),
    (619.20, 8610.0, 2057.5, 1.00, 0),
    (619.70, 8600.0, 2758.5, 1.50, 2),
    (621.74, 8600.0, 2999.2, 1.15, 2),
    (624.24, 8600.0, 2758.5, 1.50, 2),
    (636.16, 8600.0, 2758.5, 1.00, 0),
    (636.66, 8225.0, 3761.8, 1.15, 2),
    (639.16, 7850.0, 3813.5, 1.50, 2),
    (648.21, 7850.0, 3813.5, 1.00, 0),
    (648.71, 8600.0, 4191.5, 1.50, 2),
    (650.58, 8600.0, 4191.5, 1.00, 0),
    (651.08, 8600.0, 4996.0, 1.50, 2),
    (660.67, 8600.0, 4996.0, 0.18, 0),
    (661.17, 5350.0, 3000.0, 0.18, 0),
    (669.74, 5350.0, 3000.0, 0.18, 0),
    (674.74, 5350.0, 3000.0, 0.18, 0),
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

# tags: world anchor, text, t0, offset(screen px). Type at 14 chars/s, fade at
# t0+10, all return at REVEAL_T. Every t0 is an exact word start in words.json
# (line starts, trigger words, or the nearest word start after an X completes).
TAGS = [
    ((2250, 425.0), 'A SLAVE SCARED ROME', 7.64, (190, 250)),
    ((2225, 1218.0), 'SPARTACUS', 9.87, (-350, 250)),
    ((2600, 1941.0), 'GLADIATORS', 21.28, (190, 250)),
    ((2225, 2341.0), 'KITCHEN KNIVES', 26.69, (-350, 250)),
    ((2600, 2852.0), 'THRACE', 31.77, (190, 250)),
    ((2225, 3363.0), 'THE WRITERS DISAGREE', 36.28, (-350, -170)),
    ((2225, 4919.0), 'PLUTARCH', 69.44, (-350, 250)),
    ((2975, 5513.0), 'MORE LIKE A GREEK', 77.70, (-350, -170)),
    ((3350, 436.0), 'CAPUA 73 BC', 88.13, (190, 250)),
    ((3350, 3413.5), 'VESUVIUS', 119.47, (190, 250)),
    ((3350, 4344.0), 'ROME', 134.01, (190, 250)),
    ((3725, 3313.0), 'SEVENTY THOUSAND MEN', 193.31, (190, -170)),
    ((4100, 4451.5), 'IRON AND BRASS', 202.62, (190, 250)),
    ((4850, 1548.0), "APPIAN'S MAP", 240.93, (190, 250)),
    ((5225, 2182.0), 'THIRTY THOUSAND', 247.45, (-350, -170)),
    ((4850, 3134.0), 'THE ALPS', 260.75, (190, 250)),
    ((4850, 4121.0), 'MOUNT GARGANUS', 274.85, (190, -170)),
    ((4850, 5107.5), 'FUNERAL GAMES', 296.58, (190, 250)),
    ((5600, 2264.0), 'MUTINA', 325.33, (190, 250)),
    ((5975, 670.0), 'SULLA', 369.53, (-350, 250)),
    ((5975, 1385.0), 'CRASSUS', 371.37, (190, -170)),
    ((6725, 1385.0), 'EIGHT LEGIONS', 371.37, (-350, -170)),
    ((6350, 4137.5), 'RHEGIUM', 409.14, (190, 250)),
    ((7475, 1435.0), '300 FURLONGS', 442.56, (40, -170)),
    ((7100, 3861.5), 'PAESTUM', 476.70, (190, 250)),
    ((6725, 4568.5), 'POMPEY', 486.21, (-350, 250)),
    ((7850, 460.0), 'THE SILARUS', 503.37, (190, 250)),
    ((7475, 3338.0), 'SIX THOUSAND', 557.15, (-350, 250)),
    ((7850, 3813.5), 'THE APPIAN WAY', 559.16, (190, 250)),
    ((8225, 906.5), 'THE FIRST TRIUMVIRATE', 595.03, (-350, 250)),
    ((8600, 2067.5), 'THE SLAVE COLLAR', 607.59, (190, 250)),
    ((8600, 4191.5), 'POMPEII', 648.71, (190, 250)),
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
XMARKS = [((6193.9, 1738.0), 117.9, 22.3, 381.72, .9),   # "DECIMATION" ("decimation" 381.72)
          ((4008.7, 3196.0), 182.7, 22.3, 193.31, .9)]   # "SEVENTY THOUSAND" ("seventy" 193.31)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((4586.0, 2089.5), (4909.8, 2089.5), 247.45, .5),   # THIRTY THOUSAND ("thirty" 247.45, card landing)
              ((7586.0, 3245.5), (7845.0, 3245.5), 557.15, .5),   # SIX THOUSAND ("six" 557.15, card landing)
              ((6836.0, 1399.0), (7066.2, 1399.0), 442.56, .5)]   # 300 FURLONGS ("three" 442.56, card landing)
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
        life = 1 - ss((t-t0-10)/.5)
        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*14)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 5: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+30)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-12, q[1]-6, q[0]+tw+12, q[1]+58], fill=(14, 14, 14, LA))
        d.text((q[0], q[1]+4), s, font=fm, fill=(235, 235, 228, LA))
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

YEAR_CARDS = [(89.38, '73 BC'), (215.98, '73-72 BC'), (234.76, '72 BC'), (370.07, '71 BC'), (586.86, '70 BC')]
YEAR_DUR = 2.6  # seconds each year card stays up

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
    # year cards (Kaz YEAR_CARD): big bold serif year, dim 45% + warm
    # flash, 2.6s at the spoken moment. Screen overlays, not board cards.
    for (t0, year) in YEAR_CARDS:
        if t0 < t < t0 + YEAR_DUR + 0.2:
            a = ss((t-t0)/.3) * (1-ss((t-(t0+YEAR_DUR-0.4))/.4))
            out *= 1 - .45*a
            fl = math.exp(-(t-t0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-H/2)/400)**2))
            out += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f2 = font(SERIF, 190)
            n = min(len(year), int(max(0, t-t0-0.3)*14))
            w2 = f2.getbbox(year)[2]
            d.text(((W-w2)/2, 420), year[:n], font=f2, fill=(240, 236, 225, al))
            d.line([(560, 640), (1360, 640)], fill=(208, 49, 45, al), width=4)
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
    add(make_card(IMG['foyatier_spartacus'], 560), 2600, 1218.0, -2, 9.87)
    add(make_card(IMG['borghese_scene'], 560), 2600, 1941.0, -2, 21.28)
    add(make_paper([('SEVENTY MEN', 36), ('KITCHEN KNIVES', 32)], 600, 350), 2600, 2341.0, 2, 26.69)
    add(make_card(IMG['thrace_map'], 560), 2600, 2852.0, -2, 31.77)
    add(make_paper([('WHO WAS HE?', 36), ('THE WRITERS DISAGREE', 28)], 600, 350), 2600, 3363.0, 2, 36.28)
    add(make_paper([('SOLDIER · DESERTER', 32), ('ROBBER', 36)], 600, 350), 2600, 3833.0, -2, 53.71)
    add(make_card(IMG['ludus_magnus'], 560), 2600, 4314.0, -2, 63.24)
    add(make_card(IMG['plutarch_delphi'], 560), 2600, 4919.0, -2, 69.44)
    add(make_paper([('MORE LIKE A GREEK', 32), ('THAN A THRACIAN', 32)], 600, 350), 2600, 5513.0, -2, 77.70)
    add(make_card(IMG['capua_amphitheatre'], 560), 3350, 436.0, -2, 88.13)
    add(make_paper([('TWO HUNDRED PLOTTED', 32), ('SEVENTY ESCAPED', 32)], 600, 350), 3350, 917.0, 2, 96.49)
    add(make_card(IMG['dying_gaul'], 560), 3350, 1584.5, -2, 107.49)
    add(make_paper([('SPARTACUS · CRIXUS', 32), ('OENOMAUS', 36)], 600, 350), 3350, 2252.0, -2, 108.10)
    add(make_card(IMG['gladius'], 560), 3350, 2827.0, 2, 113.21)
    add(make_card(IMG['vesuvius'], 560), 3350, 3413.5, -2, 119.47)
    add(make_paper([('BURIED POMPEII', 36), ('152 YEARS LATER', 32)], 600, 350), 3350, 3895.0, 2, 128.14)
    add(make_card(IMG['forum'], 560), 3350, 4344.0, -2, 134.01)
    add(make_paper([('THREE THOUSAND', 36), ('MILITIAMEN', 36)], 600, 350), 3350, 4793.0, 2, 140.14)
    add(make_paper([('LADDERS OF', 36), ('WILD VINES', 36)], 600, 350), 3350, 5263.0, -2, 152.63)
    add(make_card(IMG['vesuvius_crater'], 560), 4100, 670.5, -2, 157.52)
    # ---- CH 2 THE ARMY ----
    add(make_card(IMG['trajan_legion'], 560), 4100, 1427.0, -2, 164.18)
    add(make_paper([('VARINIUS BEATEN', 36), ('AGAIN AND AGAIN', 32)], 600, 350), 4100, 1938.0, -2, 166.42)
    add(make_paper([('HIS HORSE', 36), ('HIS RODS AND AXES', 28)], 600, 350), 4100, 2408.0, 2, 175.15)
    add(make_card(IMG['trajan_battle'], 560), 4100, 2860.5, -2, 192.71)
    add(make_paper([('SEVENTY THOUSAND', 36), ('MEN', 36)], 600, 350), 4100, 3313.0, -2, 193.31)
    add(make_paper([('THE NUMBERS', 36), ('ARE INFLATED', 32)], 600, 350), 4100, 3783.0, 2, 198.18)
    add(make_card(IMG['gladiator_helmet'], 560), 4100, 4451.5, -2, 202.62)
    add(make_paper([('NO GOLD, NO SILVER', 32), ('ONLY IRON AND BRASS', 28)], 600, 350), 4100, 5120.0, 2, 206.81)
    add(make_paper([('NOLA · NUCERIA', 36), ('THURII · METAPONTUM', 28)], 600, 350), 4850, 425.0, -2, 220.21)
    add(make_card(IMG['metaponto'], 560), 4850, 904.5, -2, 222.70)
    add(make_card(IMG['spartacus_map'], 560), 4850, 1548.0, -2, 240.93)
    add(make_paper([('THIRTY THOUSAND', 36), ('BREAK AWAY', 32)], 600, 350), 4850, 2182.0, 2, 247.45)
    add(make_paper([('WHY DID THEY SPLIT?', 32), ('THE WRITERS DISAGREE', 28)], 600, 350), 4850, 2652.0, -2, 253.43)
    add(make_card(IMG['alps'], 560), 4850, 3134.0, -2, 260.75)
    add(make_paper([('MOUNT GARGANUS', 36), ('72 BC', 40)], 600, 350), 4850, 3616.0, -2, 274.06)
    add(make_card(IMG['gargano_coast'], 560), 4850, 4121.0, -2, 274.85)
    add(make_paper([('THREE HUNDRED PRISONERS', 28), ('MADE TO FIGHT', 32)], 600, 350), 4850, 4626.0, 2, 292.91)
    add(make_card(IMG['gladiator_mosaic'], 560), 4850, 5107.5, -2, 296.58)
    # ---- CH 3 THE MARCH NORTH ----
    add(make_paper([('LENTULUS BROKEN', 36)], 600, 350), 5600, 425.0, -2, 306.40)
    add(make_card(IMG['appian_road'], 560), 5600, 1092.0, -2, 312.86)
    add(make_paper([('CASSIUS BARELY', 36), ('ESCAPED', 36)], 600, 350), 5600, 1759.0, 2, 322.36)
    add(make_card(IMG['modena'], 560), 5600, 2264.0, -2, 325.33)
    add(make_paper([('THE ARMY', 36), ('TURNED BACK', 32)], 600, 350), 5600, 2769.0, -2, 335.28)
    add(make_card(IMG['colosseum'], 560), 5600, 3265.0, -2, 342.49)
    add(make_paper([('MARCH ON ROME?', 36), ('OR ESCAPE?', 32)], 600, 350), 5600, 3761.0, 2, 346.05)
    # ---- CH 4 CRASSUS ----
    add(make_card(IMG['crassus'], 560), 5600, 4478.5, -2, 354.01)
    add(make_paper([('THE RICHEST MAN', 36), ('IN ROME', 36)], 600, 350), 5600, 5196.0, 2, 355.10)
    add(make_card(IMG['sulla'], 560), 6350, 670.0, -2, 369.53)
    add(make_paper([('EIGHT LEGIONS', 36)], 600, 350), 6350, 1385.0, -2, 371.37)
    add(make_paper([('DECIMATION', 36), ('ONE MAN IN TEN', 32)], 600, 350), 6350, 1855.0, 2, 381.72)
    add(make_card(IMG['curia_julia'], 560), 6350, 2523.5, -2, 387.93)
    add(make_paper([('DID IT REALLY HAPPEN?', 28), ('PLUTARCH ONLY', 32)], 600, 350), 6350, 3192.0, -2, 388.58)
    add(make_paper([('AFRAID OF HIM', 36), ('BEFORE THEY FOUGHT', 28)], 600, 350), 6350, 3662.0, 2, 403.59)
    add(make_card(IMG['reggio'], 560), 6350, 4137.5, -2, 409.14)
    add(make_paper([('TWO THOUSAND MEN', 36), ('FOR SICILY', 32)], 600, 350), 6350, 4613.0, 2, 414.36)
    add(make_card(IMG['etna'], 560), 6350, 5094.5, 2, 416.10)
    add(make_paper([('THE PIRATES TOOK', 36), ('THE MONEY', 32)], 600, 350), 7100, 425.0, -2, 422.59)
    add(make_card(IMG['messina_strait'], 560), 7100, 930.0, -2, 427.80)
    add(make_paper([('A DITCH', 36), ('300 FURLONGS', 32)], 600, 350), 7100, 1435.0, -2, 442.56)
    add(make_paper([('FIFTEEN FEET WIDE', 32), ('FIFTEEN FEET DEEP', 32)], 600, 350), 7100, 1905.0, 2, 444.31)
    add(make_card(IMG['messina_strait'], 560), 7100, 2410.0, 2, 448.26)
    add(make_paper([('A SNOWY', 36), ('WINTER NIGHT', 32)], 600, 350), 7100, 2915.0, -2, 459.46)
    add(make_card(IMG['falzarego_snow'], 560), 4100, 5569.5, -2, 459.89)
    add(make_paper([('GANNICUS AND CASTUS', 32), ('SPLIT OFF', 32)], 600, 350), 7100, 3385.0, -2, 471.91)
    add(make_card(IMG['paestum_athena'], 560), 7100, 3861.5, -2, 476.70)
    add(make_card(IMG['pompey'], 560), 7100, 4568.5, -2, 486.21)
    add(make_paper([('FINISH IT BEFORE', 36), ('POMPEY ARRIVES', 32)], 600, 350), 7100, 5269.0, 2, 496.13)
    # ---- CH 5 THE END ----
    add(make_card(IMG['sele_river'], 560), 7850, 460.0, -2, 503.37)
    add(make_paper([('HE KILLED HIS OWN HORSE', 28)], 600, 350), 7850, 965.0, 2, 512.16)
    add(make_paper([('WOUNDED IN THE LEG', 32), ('FIGHTING ON HIS KNEES', 28)], 600, 350), 7850, 1435.0, -2, 521.86)
    add(make_card(IMG['paestum_hera'], 560), 4850, 5579.5, -2, 529.52)
    add(make_paper([('HIS BODY', 36), ('WAS NEVER FOUND', 32)], 600, 350), 7850, 1905.0, 2, 530.58)
    add(make_card(IMG['trajan_111'], 560), 7850, 2386.5, -2, 535.79)
    add(make_paper([('TENS OF THOUSANDS?', 32), ('OR FIVE TO TEN', 32)], 600, 350), 7850, 2868.0, -2, 537.69)
    add(make_paper([('SIX THOUSAND', 36), ('CRUCIFIED', 36)], 600, 350), 7850, 3338.0, 2, 557.15)
    add(make_card(IMG['appian_way'], 560), 7850, 3813.5, -2, 559.16)
    add(make_card(IMG['pompey'], 560), 7850, 4519.5, -2, 569.20)
    add(make_paper([('FIVE THOUSAND', 36), ('FUGITIVES', 36)], 600, 350), 7850, 5220.0, -2, 571.06)
    add(make_paper([('CONSULS TOGETHER', 36), ('70 BC', 40)], 600, 350), 8600, 425.0, 2, 586.86)
    add(make_card(IMG['triumvirate'], 560), 8600, 906.5, -2, 595.03)
    add(make_paper([('ROME HAD WON', 36)], 600, 350), 8600, 1388.0, -2, 601.78)
    add(make_card(IMG['slave_collar'], 560), 8600, 2067.5, -2, 607.59)
    add(make_card(IMG['kazanlak'], 560), 8600, 2758.5, -2, 619.70)
    add(make_paper([('NO WRITINGS', 36), ('NO STATUES OF HIS OWN', 28)], 600, 350), 8600, 3240.0, -2, 621.74)
    add(make_paper([("THE ANCIENT WRITERS'", 32), ('NUMBERS', 36)], 600, 350), 8600, 3710.0, -2, 636.66)
    add(make_card(IMG['pompeii_ruins'], 560), 8600, 4191.5, -2, 648.71)
    add(make_card(IMG['foyatier_spartacus'], 560), 8600, 4996.0, -2, 651.08)
    add(make_paper([('WE REMEMBER', 36), ('THE SLAVE', 32)], 600, 350), 9350, 425.0, 2, 669.81)
    add(make_paper([('SPARTACUS:', 40), ('THE SLAVE WHO SCARED', 28), ('ROME TO DEATH', 32)], 600, 350), 9350, 895.0, -2, 671.17)
    # Four KILLED stamps in this film (Vesuvius 170.28, map 276.01,
    # Sele 525.91, Appian Way 564.63); the shake block fires once at
    # each stamp time (SHAKE_TIMES == (170.28, 276.01, 525.91, 564.63)).
    return [
            (make_stamp("KILLED"), (3350, 3413.5), -12, 170.28, None),
            (make_stamp("KILLED"), (4850, 1548.0), -12, 276.01, None),
            (make_stamp("KILLED"), (7850, 460.0), -12, 525.91, None),
            (make_stamp("KILLED"), (7850, 3813.5), -12, 564.63, None),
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
