"""Spartacus — Kaz-style evidence board, v3 rework (video #8 of 50).

v3 (user rules 2026-11-29: red rope network + no reused pictures, placement
follows the connections; sound + red + felt motion; the v2 pixel-arrangement
audit failed 12 of 12 sampled frames):
- 90 cards (42 photos, 48 papers), 32 tags, 4 KILLED stamps, 2 X-marks,
  3 underlines, 5 chapter cards, 5 year cards, 42 red ovals, 42 rope-graph
  edges (4 hub + 37 spokes + 1 closing loop L40 -> L01, routed as LINES
  segments), 4 map pins, 1 top red rail. Every line L01-L40 has >=1 photo
  AND >=1 paper. The 3 repeated v2 photos are replaced with unique Commons
  photos (pompey_louvre, messina_dinnammare, barrias_spartacus upper crop)
  and the L15 map card is a southern-half crop: 42 photo cards, 42 distinct
  (file, crop) pairs, zero repeats.
- Layout — CLUSTERS + HUB (user reference board-plan-reference.jpg,
  2026-11-29 ~03:15 PST, "Very good"): the board reads as 5 chapter
  clusters around ONE shared hub (the L15 map card), straight ropes, lots
  of black breathing room — NOT a dense tangled web. SEQUENTIAL fill in
  narration order with a 180px vertical gap and an extra 150px breathing
  band wherever the chapter changes inside a column. Rope graph: a
  HUB-AND-SPOKE TREE — the map connects to the 4 other chapter hubs
  (foyatier, appian_road, crassus, sele_river), each hub connects to the
  other photos in its chapter; plus the closing loop L40 -> L01. Board
  10700x9800 (WH 9800: the year plaza strip y 8500-9800 holds the timeline
  rope with 4 pins, 73/72/71/70 BC). A horizontal red rope rail runs
  across the top (y=150) with pins where the hub ropes drop from it.
- Camera SOLVER: every focus key is computed from the subject card's true
  rect (CENTRE-upper at screen (960,380), height cap 620; LEFT for a lone
  portrait at (420,380)) so the subject is fully in frame with margin
  and its bottom stays above the caption band. The solver tries TWO
  groupings (tight single-card, then the wide neighbour group) with
  pan/zoom variants (dcx/dcy/zs, nearest first) until frame_check passes
  at the key time + 0.6. Drift pans and hold keys are VERIFIED the same
  way (a drift/hold that cannot pass is skipped, not forced). Wide holds
  are map-anchored and searched (zoom, centre) so the map + >=3 photos +
  >=1 paper are in frame and no landed card is partially in. Year keys
  frame the plaza (5350, 9150, zoom 0.5) so the year overlay sits over
  clear board. Papers are 480x280 in v3 (small and supporting, per the
  reference) so photos dominate the frame. Every key interval is verified
  in code (no partial cards, photo area >= paper area, no caption
  overlap) — verify_keys checks every key's own camera at key+0.6.
- Tags SOLVER: anchors in clear board gaps, 8 candidate offsets, each
  verified at t0+0.4/+2/+4/+6/+8/+9.5 against the live camera, landed
  cards, the caption box and other live tags.
- REVEAL FIX: tags FADE at REVEAL_T 651.08 and never return (the v2
  reveal-return line is replaced by the fade line), so the 670.7s reveal
  is a clean legible board under the red title.
- STAMP SHAKE: positional shake only. The v2 engine's R/B roll block
  (np.roll R/B +/-10px for 0.2s per slam) is DELETED in v3.
- SOUND (k): sfx_events.json (tag char times at 14 chars/s, stamp thuds,
  rope-draw scratches) drives the SFX bed synth (sfx_bed.py); the bed is
  mixed under the voice in the join/proof workflows. No music bed.
- RED (l): 42 ovals (one per photo) + the rope network + 4 stamps + 2 X + 3 underlines +
  4 map pins + the plaza timeline rope — at least one red annotation in
  every composition.
- The board is BLACK AND WHITE by construction: every photo and paper card
  is converted to L (greyscale) by the engine before drawing; no sepia
  path exists in the code. Only red ink is ever drawn.
- Chapter cards: (0.00, "THE SLAVE", "CAPUA · 73 BC"),
  (163.59, "THE ARMY", "VESUVIUS · 73 BC"),
  (301.70, "THE MARCH NORTH", "72 BC"),
  (351.06, "CRASSUS", "ROME · 71 BC"),
  (499.81, "THE END", "THE SILARUS · 71 BC").
- Year cards (Kaz YEAR_CARD overlays — screen overlays, not board cards):
  73 BC at 89.38, 73-72 BC at 215.98, 72 BC at 234.76, 71 BC at 370.07,
  70 BC at 586.86 — big bold serif year (SERIF 190) on a 45% dim + warm
  flash for 2.6s at the spoken moment, over the empty year plaza. The
  years at 0.39 (73 BC) and 500.37 (71 BC) are covered by chapter cards
  already showing the year then (audit gate 25 accepts chapter coverage).
- Typewriter tags: MONO 44, typing 14 chars/s, life 5s (v3; v2 was 10s —
  the v3 camera leaves a tag's anchor within ~2-4s, so a 10s tag went
  off-screen while still alive), cursor blinks
  5s after typing ends. Small white mono capitals on black bars, typing
  on letter by letter with a blinking cursor, on the narration beat.
- Marks: X1 "DECIMATION" on the L23 paper at 381.72; X2 "SEVENTY
  THOUSAND" on the L12 paper at 193.31; U1 "THIRTY THOUSAND" at 247.45,
  U2 "SIX THOUSAND" at 557.15, U3 "300 FURLONGS" at 442.56. All
  re-measured off the v3 card positions.
- KILLED stamps: 4 stamps, all on PLACE photos only — Vesuvius at
  170.28 (Cossinius, "killing"); the war map card at 276.01 (Crixus,
  "killed"); the Sele river at 525.91 (Spartacus, "killed"); the Appian
  Way at 564.63 (the 6,000, "crosses"). Shake at each stamp time.
  No body/mortuary/crime-scene photos anywhere in this film; every stamp
  sits on a place picture only. No contemporary portrait of Spartacus
  exists: the Foyatier statue (1830) and the Barrias Oath (1869/1871)
  are 19th-century sculptures, never presented as portraits from life.
- NO vintage inserts in this film: every narration line has board cards,
  so no un-actable moment needs an insert. vintage_engine.py is a stub
  that prints "no vintage inserts" and exits 0 for both stills and full.
  The proof + join workflows have no vintage steps. The audit's check 14
  verifies the stub.
- NO STACKING: two cards never occupy the same space at the same time.
  Cards are pinned to a fixed 10-column grid (x = 2600 + 750k) and appear
  ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
  no two cards overlap anywhere in the timeline.
- The reveal/zoom-out/title: reveal key at 651.08 (L40 line start,
  framing the Barrias photo at (9350, 914.5)), zoom-out at 661.17 to
  the full board (5350, 4900, zoom 0.10), title card at 669.74
  ("SPARTACUS:" / "THE SLAVE WHO SCARED" / "ROME TO DEATH"), fade at
  674.14. The L40 thesis paper lands at 671.17, 1.43s AFTER the title
  card starts — ACCEPTED caveat: the thesis sits dimmed under the
  title, same shape as Neumann.
"""

import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    alps="alps.jpg",
    appian_road="appian_road.jpg",
    appian_way="appian_way.jpg",
    barrias_spartacus="barrias_spartacus.jpg",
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
    messina_dinnammare="messina_dinnammare.jpg",
    messina_strait="messina_strait.jpg",
    metaponto="metaponto.jpg",
    modena="modena.jpg",
    paestum_athena="paestum_athena.jpg",
    paestum_hera="paestum_hera.jpg",
    plutarch_delphi="plutarch_delphi.jpg",
    pompeii_ruins="pompeii_ruins.jpg",
    pompey="pompey.png",
    pompey_louvre="pompey_louvre.jpg",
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
WW, WH = 10700, 9800
R = 2.0  # card pixels per world unit
REVEAL_T = 651.08  # network reveal: tags fade here, never return (L40 start)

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
    # CH 2 panel REMOVED in v3 (cluster layout): the solid cream fill sat
    # behind the CH1/CH2 clusters and read as a giant blank paper whenever
    # the camera framed that region (proof A 40/47s). The board is black.
    # CH 4 Scrapbook Dossier: charcoal board
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (36, 32, 30), -1)
    cv2.rectangle(bg, (1750, 2100), (3350, 4000), (70, 66, 62), 3)
    # CH 5 Digital Coda: black board + thin cream rules
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (10, 10, 8), -1)
    cv2.rectangle(bg, (3450, 2100), (4850, 4000), (50, 50, 48), 3)
    for ry in (2300, 3050, 3800):
        cv2.line(bg, (3500, ry), (4800, ry), (214, 234, 240), 2)
    # map pins (red dots + cream rings) on the Spartacus war map
    for (px, py) in (MUTINA, ROME, METAPONTUM, THURII):
        cv2.circle(bg, (int(px), int(py)), 16, (45, 49, 208), -1)
        cv2.circle(bg, (int(px), int(py)), 22, (207, 230, 239), 3)
    # year plaza (y 6000-7400): timeline rope + 4 pins + tick labels above
    cv2.line(bg, (800, 9500), (9900, 9500), (45, 49, 208), 6)
    for (plx, plab) in ((2000, "73 BC"), (4200, "72 BC"), (6400, "71 BC"), (8600, "70 BC")):
        cv2.circle(bg, (plx, 9500), 18, (45, 49, 208), -1)
        cv2.circle(bg, (plx, 9500), 26, (207, 230, 239), 3)
        cv2.putText(bg, plab, (plx - 95, 9400), cv2.FONT_HERSHEY_SIMPLEX, 1.6, (207, 230, 239), 3, cv2.LINE_AA)
    # top red rail (reference board-plan-reference.jpg): the horizontal
    # rope rail the hub ropes drop from, with a pin at each drop point
    cv2.line(bg, (800, 150), (9900, 150), (45, 49, 208), 6)
    for rpx in (855, 1465, 2215, 4355, 4975, 5715, 5725, 6325, 7785):
        cv2.circle(bg, (rpx, 150), 14, (45, 49, 208), -1)
        cv2.circle(bg, (rpx, 150), 20, (207, 230, 239), 3)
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
    (0.00, 1250, 1258, 0.9, 0),
    (2.50, 1305.4174402900078, 1295.6551100344086, 0.9, 0),
    (5.00, 1360.8348805800156, 1333.3102200688172, 0.9, 0),
    (6.64, 1360.8348805800156, 1333.3102200688172, 0.9, 0),
    (7.64, 480.0, 567.7777777777778, 0.9, -2),
    (9.87, 2777.1612903225805, 2295.6774193548385, 0.5762081784386617, 2),
    (11.87, 1840.0, 2012.918699186992, 0.984, 0),
    (13.37, 1840.0, 2012.918699186992, 1.004, 0),
    (13.87, 2765.806856334254, 2267.909149174564, 0.5762081784386617, 2),
    (16.37, 2698.7307999772397, 2188.4308334929224, 0.5762081784386617, 2),
    (18.87, 2631.6547436202254, 2108.952517811281, 0.5762081784386617, 2),
    (20.28, 2631.6547436202254, 2108.952517811281, 0.5762081784386617, 2),
    (21.28, 1320.0, 461.6666666666667, 1.6500000000000001, 2),
    (23.28, 1160.0, 365.1910828025478, 2.355, 0),
    (24.78, 1160.0, 365.1910828025478, 2.402, 0),
    (25.28, 1349.9603404610032, 463.2087430139242, 1.6500000000000001, 2),
    (26.69, 1480.0, 500.10752688172045, 1.453125, -2),
    (29.19, 1500.0, 1988.4193548387098, 0.26427962489343565, 2),
    (30.69, 1509.8143670631086, 503.4397208475973, 1.453125, -2),
    (31.77, 2500.0, 598.1290322580645, 1.029296875, 2),
    (33.77, 2620.0, 466.4574565416286, 2.186, 0),
    (35.27, 2620.0, 466.4574565416286, 2.23, 0),
    (36.28, 2860.0, 598.1290322580645, 1.271484375, -2),
    (38.78, 2440.0, 578.1290322580645, 0.60546875, 2),
    (40.28, 2860.0, 598.1290322580645, 1.271484375, -2),
    (42.78, 2905.341626125616, 610.5038833797892, 1.271484375, -2),
    (45.28, 2860.0, 598.1290322580645, 1.271484375, -2),
    (47.78, 2905.341626125616, 610.5038833797892, 1.271484375, -2),
    (50.28, 2860.0, 598.1290322580645, 1.271484375, -2),
    (52.71, 2860.0, 598.1290322580645, 1.271484375, -2),
    (53.71, 840.0, 921.3548387096774, 0.3399122807017544, 2),
    (56.21, 2360.0, 461.6666666666667, 0.6000000000000001, 2),
    (58.71, 2451.14344379595, 420.522132971235, 0.6000000000000001, 2),
    (61.21, 2360.0, 461.6666666666667, 0.6000000000000001, 2),
    (62.24, 2360.0, 461.6666666666667, 0.6000000000000001, 2),
    (63.24, 1320.0, 1104.6451612903227, 1.6460176991150441, 2),
    (65.24, 1160.0, 1003.3780435711235, 2.341, 0),
    (66.74, 1160.0, 1003.3780435711235, 2.388, 0),
    (67.24, 1349.594166826162, 1109.5630154834937, 1.6460176991150441, 2),
    (69.44, 2750.516129032258, 825.9677419354839, 0.7772861356932154, 2),
    (73.44, 2779.728193438738, 819.137273934557, 0.7772861356932154, 2),
    (74.44, 2140.0, 1106.7215511760967, 1.573, 0),
    (75.94, 2140.0, 1106.7215511760967, 1.589, 0),
    (77.70, 2680.0, 981.3548387096774, 0.3399122807017544, 2),
    (80.20, 3520.0, 438.1290322580645, 0.484375, 2),
    (82.70, 3507.254548876676, 377.45322591267706, 0.484375, 2),
    (85.20, 3520.0, 438.1290322580645, 0.484375, 2),
    (87.13, 3520.0, 438.1290322580645, 0.484375, 2),
    (88.13, 3360.0, 1104.6451612903227, 1.6460176991150441, 2),
    (90.38, 5350, 9150, 0.5, 0),
    (92.13, 3360.0, 1104.6451612903227, 1.6460176991150441, 2),
    (93.13, 3200.0, 1003.3780435711235, 2.341, 0),
    (94.63, 3200.0, 1003.3780435711235, 2.388, 0),
    (96.49, 1500, 2260, 0.65, 0),
    (98.99, 840.0, 1104.6451612903227, 1.3716814159292035, 2),
    (101.49, 806.4868667729593, 1076.1342879030233, 1.3716814159292035, 2),
    (103.99, 840.0, 1104.6451612903227, 1.3716814159292035, 2),
    (106.49, 840.0, 1104.6451612903227, 1.3716814159292035, 2),
    (107.49, 1898.5483870967741, 2105.4032258064517, 0.8266666666666667, 2),
    (109.10, 2240.0, 2295.6774193548385, 0.6338289962825279, 2),
    (110.10, 760.0, 1887.9233409610983, 1.311, 0),
    (111.60, 760.0, 1887.9233409610983, 1.337, 0),
    (113.21, 3200.0, 1965.1612903225807, 0.96875, -2),
    (115.21, 3400.0, 1797.1031286210891, 1.726, 0),
    (116.71, 3400.0, 1797.1031286210891, 1.761, 0),
    (117.21, 3171.9186192969073, 1975.7176181787986, 0.96875, -2),
    (119.47, 480.0, 2939.4032258064517, 1.3686534216335542, 2),
    (121.47, 480.0, 2837.4508756941477, 2.341, 0),
    (122.97, 480.0, 2837.4508756941477, 2.388, 0),
    (123.47, 509.9301028487647, 2937.3565349498817, 1.3686534216335542, 2),
    (125.97, 466.8359293349521, 2946.2386635889757, 1.3686534216335542, 2),
    (127.14, 466.8359293349521, 2946.2386635889757, 1.3686534216335542, 2),
    (128.14, 800.0, 2939.4032258064517, 1.3686534216335542, -2),
    (130.64, 500.0, 2939.4032258064517, 1.0264900662251657, 2),
    (132.14, 829.9936438890902, 2940.0207420041684, 1.3686534216335542, -2),
    (134.01, 2950, 2260, 0.65, 0),
    (136.01, 1840.0, 2803.2139812446717, 2.346, 0),
    (137.51, 1840.0, 2803.2139812446717, 2.393, 0),
    (140.14, 2160.0, 2920.1075268817203, 1.453125, -2),
    (142.64, 1520.0, 2896.6666666666665, 1.5, 2),
    (144.14, 2190.0, 2920.1075268817203, 1.453125, -2),
    (146.64, 2160.2080341544124, 2948.2755720935443, 1.453125, -2),
    (149.14, 2190.0, 2920.1075268817203, 1.453125, -2),
    (151.63, 2190.0, 2920.1075268817203, 1.453125, -2),
    (152.63, 3200.0, 2598.9032258064517, 0.2940379403794038, 2),
    (155.13, 3200.0, 1965.1612903225807, 0.96875, -2),
    (156.63, 3171.144095242053, 2607.109123721993, 0.2940379403794038, 2),
    (157.52, 480.0, 3787.1774193548385, 0.7068403908794788, 2),
    (159.52, 480.0, 3541.8076923076924, 1.17, 0),
    (161.02, 480.0, 3541.8076923076924, 1.193, 0),
    (161.52, 480.0, 3787.1774193548385, 0.7068403908794788, 2),
    (163.59, 480.0, 3787.1774193548385, 0.7068403908794788, 2),
    (164.18, 3980.0, 598.1290322580645, 0.84765625, 2),
    (166.42, 4300.0, 598.1290322580645, 1.2109375, 2),
    (167.42, 4280.0, 492.2449528936743, 1.486, 0),
    (168.42, 4280.0, 492.2449528936743, 1.501, 0),
    (168.92, 3980.0, 598.1290322580645, 0.84765625, 2),
    (170.28, -520.0, 3199.4032258064517, 0.6843267108167771, 2),
    (171.48, 4330.0, 598.1290322580645, 1.2109375, 2),
    (174.15, 4330.0, 598.1290322580645, 1.2109375, 2),
    (175.15, 2900, 1530, 0.35, 0),
    (177.65, 3960.0, 638.1290322580645, 0.908203125, 2),
    (180.15, 3894.084460732354, 641.4669482329512, 0.908203125, 2),
    (182.65, 3960.0, 638.1290322580645, 0.908203125, 2),
    (185.15, 3894.084460732354, 641.4669482329512, 0.908203125, 2),
    (187.65, 3960.0, 638.1290322580645, 0.908203125, 2),
    (190.15, 3894.084460732354, 641.4669482329512, 0.908203125, 2),
    (191.71, 3894.084460732354, 641.4669482329512, 0.908203125, 2),
    (192.71, 5700.0, 514.1666666666666, 1.5, 2),
    (193.31, 6340.0, 517.6075268817204, 1.453125, 2),
    (194.31, 6320.0, 463.64973262032083, 1.496, 0),
    (195.31, 6320.0, 463.64973262032083, 1.496, 0),
    (195.81, 5700.0, 514.1666666666666, 1.5, 2),
    (197.31, 6310.599326574441, 523.574134135731, 1.453125, 2),
    (198.18, 4300.0, 1501.3548387096776, 0.6798245614035088, -2),
    (200.68, 4234.601457853636, 1510.2447591328466, 0.6798245614035088, -2),
    (201.62, 4234.601457853636, 1510.2447591328466, 0.6798245614035088, -2),
    (202.62, 4660.0, 1368.9193548387098, 0.8996372430471584, 2),
    (205.12, 4719.95527892707, 1339.0134268514828, 0.8996372430471584, 2),
    (205.81, 4719.95527892707, 1339.0134268514828, 0.8996372430471584, 2),
    (206.81, 4980.0, 1408.9193548387098, 0.7496977025392987, -2),
    (207.81, 5060.0, 1169.3977879481313, 1.311, 0),
    (208.81, 5060.0, 1169.3977879481313, 1.337, 0),
    (209.31, 4740.0, 1388.9193548387098, 0.8246674727932286, 2),
    (210.81, 5010.0, 1408.9193548387098, 0.7496977025392987, -2),
    (213.31, 4940.249760451071, 1448.0972067817022, 0.7496977025392987, -2),
    (215.81, 5010.0, 1408.9193548387098, 0.7496977025392987, -2),
    (215.98, 5010.0, 1408.9193548387098, 0.7496977025392987, -2),
    (216.98, 5350, 9150, 0.5, 0),
    (220.21, 5700.0, 1021.3548387096774, 0.3399122807017544, 2),
    (222.70, 6680.0, 1122.3709677419356, 1.0356347438752782, 2),
    (224.70, 6700.0, 1003.586715079026, 2.341, 0),
    (226.20, 6700.0, 1003.586715079026, 2.388, 0),
    (226.70, 6668.680693876842, 1150.1535757708853, 1.0356347438752782, 2),
    (229.20, 6647.312926385196, 1204.0740590070632, 1.0356347438752782, 2),
    (231.70, 6625.94515889355, 1257.994542243241, 1.0356347438752782, 2),
    (234.20, 6610.103538166984, 1297.9700729183385, 1.0356347438752782, 2),
    (234.76, 6610.103538166984, 1297.9700729183385, 1.0356347438752782, 2),
    (235.76, 5350, 9150, 0.5, 0),
    (240.93, 5350.0, 4477.777777777777, 0.9, 2),
    (242.93, 5350, 4312.5932835820895, 2.144, 0),
    (244.43, 5350, 4312.5932835820895, 2.187, 0),
    (244.93, 5335.542842601436, 4451.491077719513, 0.9, 2),
    (247.45, 3250.0, 1965.1612903225807, 0.9203125, -2),
    (249.95, 3220.0, 1985.1612903225807, 0.9203125, -2),
    (251.45, 3280.0, 1965.1612903225807, 0.9203125, -2),
    (253.43, 4580.0, 1692.1451612903224, 0.5558272208638957, 2),
    (255.93, 4680.0, 1388.9193548387098, 0.2998790810157195, 2),
    (257.43, 4580.0, 1692.1451612903224, 0.5558272208638957, 2),
    (259.75, 4580.0, 1692.1451612903224, 0.5558272208638957, 2),
    (260.75, 5500.0, 1973.1612903225807, 1.6387665198237884, 2),
    (262.75, 5340.0, 1870.5237078171722, 2.341, 0),
    (264.25, 5340.0, 1870.5237078171722, 2.388, 0),
    (264.75, 5529.928596993833, 1971.0926961185953, 1.6387665198237884, 2),
    (267.25, 5566.910172057894, 1972.2602173309135, 1.6387665198237884, 2),
    (269.75, 5603.891747121955, 1973.4277385432317, 1.6387665198237884, 2),
    (272.25, 5621.882783639606, 1973.9957218357108, 1.6387665198237884, 2),
    (273.06, 5621.882783639606, 1973.9957218357108, 1.6387665198237884, 2),
    (274.06, 5660.0, 1973.1612903225807, 1.3656387665198237, 2),
    (274.85, 6700.0, 2008.032258064516, 0.992, 2),
    (276.01, 5350.0, 4477.777777777777, 0.9, 2),
    (277.31, 6700.0, 1875.5019676432007, 2.287, 0),
    (278.31, 6700.0, 1875.5019676432007, 2.287, 0),
    (278.85, 6670.438081053002, 2013.1403837649166, 0.992, 2),
    (281.35, 6612.2076621715305, 2027.6047647364069, 0.992, 2),
    (283.85, 6670.438081053002, 2013.1403837649166, 0.992, 2),
    (286.35, 6612.2076621715305, 2027.6047647364069, 0.992, 2),
    (288.85, 6670.438081053002, 2013.1403837649166, 0.992, 2),
    (291.35, 6612.2076621715305, 2027.6047647364069, 0.992, 2),
    (291.91, 6612.2076621715305, 2027.6047647364069, 0.992, 2),
    (292.91, 3570.0, 2315.209677419355, 0.23641563393708293, -2),
    (295.58, 3570.0, 2315.209677419355, 0.23641563393708293, -2),
    (296.58, 4580.0, 2532.4032258064517, 1.0949227373068433, 2),
    (298.58, 4760.0, 2407.554244098443, 1.991, 0),
    (300.08, 4760.0, 2407.554244098443, 2.031, 0),
    (300.58, 4580.0, 2532.4032258064517, 1.0949227373068433, 2),
    (301.70, 4580.0, 2532.4032258064517, 1.0949227373068433, 2),
    (304.20, 4534.338162411969, 2563.0625895977028, 1.0949227373068433, 2),
    (305.40, 4534.338162411969, 2563.0625895977028, 1.0949227373068433, 2),
    (306.40, 6910.0, 808.8225806451612, 0.37162837162837165, 2),
    (308.90, 6680.0, 1122.3709677419356, 1.0356347438752782, 2),
    (310.40, 6938.392986215849, 818.5095994717451, 0.37162837162837165, 2),
    (312.86, 8160.0, 834.6451612903226, 0.8276699029126214, 2),
    (314.86, 7860.0, 617.4233409610983, 1.311, 0),
    (316.36, 7860.0, 617.4233409610983, 1.337, 0),
    (316.86, 8188.392986215849, 824.9581424637387, 0.8276699029126214, 2),
    (319.36, 8259.288853679249, 812.3972517066225, 0.8276699029126214, 2),
    (321.36, 8259.288853679249, 812.3972517066225, 0.8276699029126214, 2),
    (322.36, 8480.0, 834.6451612903226, 0.7524271844660194, -2),
    (325.33, 9520.0, 589.0322580645161, 0.992, 2),
    (327.33, 9520.0, 456.5019676432007, 2.287, 0),
    (328.83, 9520.0, 456.5019676432007, 2.287, 0),
    (329.33, 9549.842298966705, 585.9602567002964, 0.9423999999999999, 2),
    (331.83, 9485.844766272823, 586.5222256455125, 0.9423999999999999, 2),
    (334.28, 9485.844766272823, 586.5222256455125, 0.9423999999999999, 2),
    (335.28, 9840.0, 589.0322580645161, 1.302, 2),
    (337.78, 9200.0, 589.0322580645161, 1.302, 2),
    (339.28, 9840.0, 589.0322580645161, 1.302, 2),
    (341.49, 9840.0, 589.0322580645161, 1.302, 2),
    (342.49, 7640.0, 1439.3870967741937, 1.5435684647302905, 2),
    (343.49, 7480.0, 1315.8550662676357, 2.339, 0),
    (344.99, 7480.0, 1315.8550662676357, 2.386, 0),
    (346.05, 8160.0, 1157.8709677419356, 0.5318627450980392, -2),
    (348.55, 8240.0, 1034.6451612903224, 0.3762135922330097, 2),
    (350.05, 8160.0, 1157.8709677419356, 0.5318627450980392, -2),
    (351.06, 8160.0, 1157.8709677419356, 0.5318627450980392, -2),
    (354.01, 2645.6451612903224, 6644.209677419355, 0.6702702702702703, 2),
    (355.10, 2950, 5540, 0.35, 0),
    (356.10, 1840.0, 6398.627147766323, 1.164, 0),
    (357.10, 1840.0, 6398.627147766323, 1.187, 0),
    (357.60, 480.0, 3767.1774193548385, 0.740499457111835, 2),
    (360.10, 561.0, 3767.1774193548385, 0.740499457111835, 2),
    (362.60, 642.0, 3767.1774193548385, 0.740499457111835, 2),
    (365.10, 723.0, 3767.1774193548385, 0.740499457111835, 2),
    (367.60, 804.0, 3767.1774193548385, 0.740499457111835, 2),
    (368.53, 804.0, 3767.1774193548385, 0.740499457111835, 2),
    (369.53, 1961.2903225806451, 5187.419354838709, 0.808695652173913, 2),
    (371.07, 5350, 9150, 0.5, 0),
    (373.17, 1480.0, 5187.419354838709, 0.707608695652174, 2),
    (374.17, 1560.0, 4943.1682322801025, 1.171, 0),
    (375.17, 1560.0, 4943.1682322801025, 1.194, 0),
    (375.67, 1961.2903225806451, 5167.419354838709, 0.808695652173913, 2),
    (377.17, 1510.0, 5187.419354838709, 0.707608695652174, 2),
    (379.67, 1552.0, 5187.419354838709, 0.707608695652174, 2),
    (380.72, 1552.0, 5187.419354838709, 0.707608695652174, 2),
    (381.72, 1660.0, 5147.419354838709, 0.6739130434782609, -2),
    (384.22, 2041.2903225806451, 5187.419354838709, 0.741304347826087, 2),
    (385.72, 1660.0, 5147.419354838709, 0.6739130434782609, -2),
    (387.93, 3200.0, 5096.919354838709, 0.8996372430471584, 2),
    (389.58, 240.0, 5490.645161290323, 0.3757575757575758, 2),
    (390.58, 2900.0, 4897.397787948131, 1.311, 0),
    (391.58, 2900.0, 4897.397787948131, 1.337, 0),
    (392.08, 2281.290322580645, 5107.419354838709, 0.6402173913043477, 2),
    (393.58, 270.0, 5490.645161290323, 0.3757575757575758, 2),
    (396.08, 270.0, 5650.645161290323, 0.3757575757575758, 2),
    (398.58, 270.0, 5810.645161290323, 0.3757575757575758, 2),
    (401.08, 270.0, 5650.645161290323, 0.3757575757575758, 2),
    (402.59, 270.0, 5650.645161290323, 0.3757575757575758, 2),
    (403.59, 2950, 5540, 0.35, 0),
    (406.09, 2281.290322580645, 5107.419354838709, 0.6402173913043477, 2),
    (408.14, 2281.290322580645, 5107.419354838709, 0.6402173913043477, 2),
    (409.14, 2840.0, 6124.306451612903, 0.7029478458049887, 2),
    (411.14, 1840.0, 5691.422288642186, 2.342, 0),
    (412.64, 1840.0, 5691.422288642186, 2.389, 0),
    (413.14, 2869.9469323397675, 6122.522847554432, 0.7029478458049887, 2),
    (414.36, 2520.0, 6152.048387096775, 0.2655246252676659, -2),
    (416.10, 3200.0, 5833.403225806452, 1.0264900662251657, -2),
    (418.10, 3200.0, 5691.450875694148, 2.341, 0),
    (419.60, 3200.0, 5691.450875694148, 2.388, 0),
    (420.10, 3170.3962103930585, 5838.262818475385, 1.0264900662251657, -2),
    (422.59, 820.0, 5864.370967741936, 0.3419746276889134, 2),
    (425.09, 1961.2903225806451, 6387.419354838709, 0.26956521739130435, 2),
    (426.59, 849.8422989667055, 5867.442969106155, 0.3419746276889134, 2),
    (427.80, 1180.0, 6402.032258064516, 0.992, 2),
    (429.80, 860.0, 6225.279757901816, 1.487, 0),
    (431.30, 860.0, 6225.279757901816, 1.502, 0),
    (431.80, 1180.0, 6402.032258064516, 0.992, 2),
    (434.30, 1180.0, 6462.032258064516, 0.992, 2),
    (436.80, 1180.0, 6402.032258064516, 0.992, 2),
    (439.30, 1180.0, 6462.032258064516, 0.992, 2),
    (441.56, 1180.0, 6462.032258064516, 0.992, 2),
    (442.56, 2160.0, 6644.209677419355, 0.7037837837837838, 2),
    (444.31, 3040.0, 6216.629032258064, 0.6178194607268463, -2),
    (447.26, 3040.0, 6216.629032258064, 0.6178194607268463, -2),
    (448.26, 480.0, 7287.032258064516, 1.24, -2),
    (450.26, 480.0, 7154.5019676432, 2.287, 0),
    (451.76, 480.0, 7154.5019676432, 2.287, 0),
    (452.26, 509.8422989667055, 7283.960256700297, 1.24, -2),
    (454.76, 557.7819519334429, 7281.554082677331, 1.24, -2),
    (457.26, 605.7216049001802, 7279.147908654366, 1.24, -2),
    (458.46, 605.7216049001802, 7279.147908654366, 1.24, -2),
    (459.46, 800.0, 7287.032258064516, 1.302, 2),
    (459.89, 2000.0, 7209.166666666667, 1.6500000000000001, 2),
    (461.89, 1840.0, 7114.86146632566, 2.346, 0),
    (463.39, 1840.0, 7114.86146632566, 2.393, 0),
    (463.89, 2029.9931819314088, 7208.5271061696, 1.6500000000000001, 2),
    (466.39, 1993.9932102392347, 7208.572252184499, 1.6500000000000001, 2),
    (468.89, 2029.9931819314088, 7208.5271061696, 1.6500000000000001, 2),
    (470.91, 2029.9931819314088, 7208.5271061696, 1.6500000000000001, 2),
    (471.91, 2160.0, 7232.60752688172, 1.453125, 2),
    (474.41, 1520.0, 7209.166666666667, 1.5, 2),
    (475.91, 2189.94428674701, 7234.435009087604, 1.453125, 2),
    (476.70, 3150, 5790, 0.3, 0),
    (478.70, 3200.0, 7153.932809773124, 2.292, 0),
    (480.20, 3200.0, 7153.932809773124, 2.338, 0),
    (486.21, 1256.032258064516, 8143.435483870968, 0.7654320987654322, 2),
    (488.21, 280.0, 7886.086490939045, 1.214, 0),
    (489.71, 280.0, 7886.086490939045, 1.226, 0),
    (490.21, 1283.977719191831, 8132.524425151406, 0.7654320987654322, 2),
    (492.71, 1211.3195202608122, 8160.893177822267, 0.7654320987654322, 2),
    (495.13, 1211.3195202608122, 8160.893177822267, 0.7654320987654322, 2),
    (496.13, 800.0, 8123.435483870968, 0.7306397306397308, -2),
    (498.63, 1256.032258064516, 8143.435483870968, 0.7654320987654322, 2),
    (499.81, 800.0, 8123.435483870968, 0.7306397306397308, -2),
    (500.13, 828.32419168391, 8113.549121271249, 0.7306397306397308, -2),
    (502.37, 828.32419168391, 8113.549121271249, 0.7306397306397308, -2),
    (503.37, 5340.0, 6298.032258064516, 1.24, 2),
    (505.37, 5340.0, 6181.311135982093, 1.787, 0),
    (506.87, 5340.0, 6181.311135982093, 1.823, 0),
    (507.37, 5319.841958741918, 6275.813946413145, 1.24, 2),
    (509.87, 5284.059099599133, 6243.8204003207275, 1.24, 2),
    (511.16, 5284.059099599133, 6243.8204003207275, 1.24, 2),
    (512.16, 3570.0, 5116.919354838709, 0.7122128174123337, -2),
    (514.66, 3800.0, 4916.919354838709, 0.9746070133010883, 2),
    (517.16, 3859.65211027528, 4900.018889173355, 0.9746070133010883, 2),
    (520.86, 3859.65211027528, 4900.018889173355, 0.9746070133010883, 2),
    (521.86, 5345.0, 4665.887096774193, 0.8961892247043365, 2),
    (524.36, 5350.0, 4477.777777777777, 0.9, 2),
    (525.91, 5340.0, 6298.032258064516, 1.24, 2),
    (528.52, 5340.0, 6298.032258064516, 1.24, 2),
    (529.52, 5500.0, 4822.166666666667, 1.6500000000000001, 2),
    (530.58, 5660.0, 4805.60752688172, 0.7265625, -2),
    (531.58, 5340.0, 4731.320895522388, 2.345, 0),
    (532.58, 5340.0, 4731.320895522388, 2.392, 0),
    (533.08, 5340.0, 4682.166666666667, 0.8999999999999999, 2),
    (534.58, 5689.930102848764, 4807.65421773829, 0.7265625, -2),
    (535.79, 6680.0, 4833.403225806452, 1.0264900662251657, 2),
    (537.69, 4770.0, 5111.145161290323, 0.372965322009908, 2),
    (538.69, 6700.0, 4731.450875694148, 2.341, 0),
    (539.69, 6700.0, 4731.450875694148, 2.388, 0),
    (540.19, 3200.0, 5388.693548387097, 0.06463382851185823, 2),
    (541.69, 4800.0, 5111.145161290323, 0.372965322009908, 2),
    (544.19, 4800.0, 4950.145161290323, 0.372965322009908, 2),
    (546.69, 4800.0, 5111.145161290323, 0.372965322009908, 2),
    (549.19, 4800.0, 4950.145161290323, 0.372965322009908, 2),
    (551.69, 4800.0, 5111.145161290323, 0.372965322009908, 2),
    (554.19, 4800.0, 4950.145161290323, 0.372965322009908, 2),
    (556.15, 4800.0, 4950.145161290323, 0.372965322009908, 2),
    (557.15, 5020.0, 5216.629032258064, 0.4361078546307151, -2),
    (559.16, 5180.0, 5337.306451612903, 1.1950113378684808, 2),
    (561.16, 5440.0, 5216.232615083251, 2.042, 0),
    (562.66, 5440.0, 5216.232615083251, 2.083, 0),
    (563.16, 5208.450022076509, 5346.824657528206, 1.1352607709750566, 2),
    (564.63, 5180.0, 5337.306451612903, 1.1950113378684808, 2),
    (567.13, 5130.239323463077, 5342.192663907492, 1.1950113378684808, 2),
    (568.20, 5130.239323463077, 5342.192663907492, 1.1950113378684808, 2),
    (569.20, 6820.387096774193, 5662.225806451613, 0.8303571428571428, 2),
    (571.06, 7020.0, 5156.629032258064, 0.7268464243845252, 2),
    (572.06, 6445.0, 5440.121061359868, 1.206, 0),
    (573.06, 6445.0, 5440.121061359868, 1.218, 0),
    (573.56, 7300.0, 4833.403225806452, 1.0264900662251657, 2),
    (575.06, 6991.632609732224, 5166.390751850211, 0.7268464243845252, 2),
    (577.56, 7053.553910123002, 5163.26784328366, 0.7268464243845252, 2),
    (580.06, 6970.659266051477, 5167.448511203397, 0.7268464243845252, 2),
    (582.56, 7053.553910123002, 5163.26784328366, 0.7268464243845252, 2),
    (585.06, 6970.659266051477, 5167.448511203397, 0.7268464243845252, 2),
    (586.86, 6970.659266051477, 5167.448511203397, 0.7268464243845252, 2),
    (587.86, 5350, 9150, 0.5, 0),
    (589.96, 4770.0, 5278.435483870968, 0.37394451145958985, -2),
    (592.46, 3200.0, 6561.145161290323, 0.21939136588818117, -2),
    (595.03, 5103.076923076923, 6276.782051282051, 1.21875, 2),
    (597.03, 4360.0, 6173.669014084507, 1.491, 0),
    (598.53, 4360.0, 6173.669014084507, 1.491, 0),
    (599.03, 5133.059402888506, 6275.756915023787, 1.21875, 2),
    (601.78, 6100.0, 5965.451612903225, 0.5262345679012346, 2),
    (604.28, 6820.387096774193, 5642.225806451613, 0.8303571428571428, 2),
    (605.78, 6128.230589467754, 5975.602170439793, 0.5262345679012346, 2),
    (607.59, 6720.0, 6542.596774193548, 0.8763250883392225, 2),
    (611.59, 6720.0, 6542.596774193548, 0.8763250883392225, 2),
    (612.59, 6475.0, 6342.736058059588, 1.309, 0),
    (614.09, 6475.0, 6342.736058059588, 1.309, 0),
    (619.70, 3980.0, 7151.403225806452, 0.8896247240618103, 2),
    (621.74, 4300.0, 7151.403225806452, 1.3686534216335542, 2),
    (622.74, 3980.0, 7049.450875694148, 2.341, 0),
    (623.74, 3980.0, 7049.450875694148, 2.388, 0),
    (624.24, 3980.0, 7151.403225806452, 0.8896247240618103, 2),
    (625.74, 4330.0, 7151.403225806452, 1.3686534216335542, 2),
    (628.24, 4357.664756348767, 7117.188298418492, 1.3686534216335542, 2),
    (630.74, 4371.497134523151, 7100.080834724512, 1.3686534216335542, 2),
    (633.24, 4343.832378174384, 7134.2957621124715, 1.3686534216335542, 2),
    (635.66, 4343.832378174384, 7134.2957621124715, 1.3686534216335542, 2),
    (636.66, 5360.0, 6865.822580645161, 0.5212169735788631, 2),
    (639.16, 5020.0, 6298.032258064516, 1.302, 2),
    (640.66, 5389.930102848764, 6867.8692715017305, 0.5212169735788631, 2),
    (643.16, 5488.968384034264, 6926.319411448713, 0.5212169735788631, 2),
    (645.66, 5389.930102848764, 6867.8692715017305, 0.5212169735788631, 2),
    (647.71, 5389.930102848764, 6867.8692715017305, 0.5212169735788631, 2),
    (648.71, 5940.0, 7231.403225806452, 1.0949227373068433, 2),
    (649.71, 5720.0, 7062.669014084507, 1.491, 0),
    (650.71, 5720.0, 7062.669014084507, 1.491, 0),
    (651.08, 6860.0, 7128.6612903225805, 1.7588652482269502, 2),
    (660.67, 6700.0, 7019.5, 0.1, 0),
    (661.17, 5350, 4900, 0.1, 0),
    (663.67, 5350.0, 5200.0, 0.1, 0),
    (666.17, 5350.0, 5500.0, 0.1, 0),
    (668.67, 5650.0, 5500.0, 0.1, 0),
    (668.74, 5650.0, 5500.0, 0.1, 0),
    (669.74, 5350, 4900, 0.1, 0),
    (672.24, 5350.0, 5200.0, 0.1, 0),
    (673.74, 5350.0, 5200.0, 0.1, 0),
    (674.74, 5350, 4900, 0.1, 0),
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
# t0+5, all fade at REVEAL_T, never return. Every t0 is an exact word start in words.json
# (line starts, trigger words, or the nearest word start after an X completes).
TAGS = [
    ((130.0, 390.0), 'A SLAVE SCARED ROME', 7.64, (190, 250)),
    ((1465.0, 2018.0), 'SPARTACUS', 9.87, (700, 250)),
    ((1160.0, 355.0), 'GLADIATORS', 21.28, (-350, 400)),
    ((1465.0, 390.0), 'KITCHEN KNIVES', 26.69, (-700, 250)),
    ((2520.0, 466.0), 'THRACE', 31.77, (700, 250)),
    ((2825.0, 390.0), 'THE WRITERS DISAGREE', 36.28, (-350, -400)),
    ((1465.0, 1101.0), 'PLUTARCH', 69.44, (700, -170)),
    ((2895.0, 942.0), 'MORE LIKE A GREEK', 77.70, (350, -170)),
    ((3200.0, 988.0), 'CAPUA 73 BC', 88.13, (700, 250)),
    ((480.0, 2822.5), 'VESUVIUS', 119.47, (700, 250)),
    ((1840.0, 2790.0), 'ROME', 134.01, (190, 400)),
    ((6325.0, 390.0), 'SEVENTY THOUSAND MEN', 193.31, (190, 250)),
    ((4660.0, 1175.5), 'IRON AND BRASS', 202.62, (350, 250)),
    ((5350, 4300), "APPIAN'S MAP", 240.93, (-700, 400)),
    ((4355.0, 1809.0), 'THIRTY THOUSAND', 247.45, (-700, 250)),
    ((5340.0, 1856.0), 'THE ALPS', 260.75, (700, 250)),
    ((6700.0, 1879.0), 'MOUNT GARGANUS', 274.85, (190, 250)),
    ((4660.0, 2395.5), 'FUNERAL GAMES', 296.58, (350, 400)),
    ((9520.0, 460.0), 'MUTINA', 325.33, (700, 250)),
    ((785.0, 4950.0), 'SULLA', 369.53, (-350, 250)),
    ((1465.0, 4670.0), 'CRASSUS', 371.37, (190, 250)),
    ((2215.0, 4670.0), 'EIGHT LEGIONS', 371.37, (-350, 400)),
    ((1840.0, 5670.5), 'RHEGIUM', 409.14, (700, 250)),
    ((2895.0, 6123.0), '300 FURLONGS', 442.56, (-350, 400)),
    ((3200.0, 7129.5), 'PAESTUM', 476.70, (700, 250)),
    ((105.0, 7893.5), 'POMPEY', 486.21, (-700, 250)),
    ((5340.0, 6169.0), 'THE SILARUS', 503.37, (-700, 400)),
    ((4285.0, 5163.0), 'SIX THOUSAND', 557.15, (-350, 250)),
    ((5340.0, 5203.5), 'THE APPIAN WAY', 559.16, (190, 400)),
    ((4285.0, 6145.5), 'THE FIRST TRIUMVIRATE', 595.03, (-700, 250)),
    ((6700.0, 6343.5), 'THE SLAVE COLLAR', 607.59, (350, 250)),
    ((6020.0, 7034.5), 'POMPEII', 648.71, (190, 400)),
]

# lines: A, B, t0, dur, kind — the red rope network (user rules
# 2026-11-29 + reference board-plan-reference.jpg): a hub-and-spoke tree,
# STRAIGHT ropes, barely crossing, drawn on the narration beat. The hub
# ropes run along the top red rail (y=150); the loop runs the perimeter.
LINES = [
    ((5087.0, 4129.0), (2120.0, 2200.0), 240.93, 1.2, 'rope'),
    ((5480.6, 4129.0), (5725.0, 4129.0), 312.86, 1.2, 'rope'),
    ((5725.0, 4129.0), (5725.0, 150.0), 313.16, 1.2, 'rope'),
    ((5725.0, 150.0), (7785.0, 150.0), 313.46, 1.2, 'rope'),
    ((7785.0, 150.0), (7785.0, 988.5), 313.76, 1.2, 'rope'),
    ((7785.0, 988.5), (7880.0, 988.5), 314.06, 1.2, 'rope'),
    ((5070.0, 4468.0), (4975.0, 4468.0), 354.01, 1.2, 'rope'),
    ((4975.0, 4468.0), (4975.0, 150.0), 354.31, 1.2, 'rope'),
    ((4975.0, 150.0), (2215.0, 150.0), 354.61, 1.2, 'rope'),
    ((2215.0, 150.0), (2215.0, 6237.5), 354.91, 1.2, 'rope'),
    ((2215.0, 6237.5), (2120.0, 6237.5), 355.21, 1.2, 'rope'),
    ((5349.1, 4471.0), (4975.0, 4471.0), 503.37, 1.2, 'rope'),
    ((4975.0, 4471.0), (4975.0, 5959.0), 503.67, 1.2, 'rope'),
    ((4975.0, 5959.0), (5341.1, 5959.0), 503.97, 1.2, 'rope'),
    ((1636.4, 1520.0), (1465.0, 1520.0), 21.28, 1.2, 'rope'),
    ((1465.0, 1520.0), (1465.0, 460.0), 21.58, 1.2, 'rope'),
    ((1465.0, 460.0), (1202.9, 460.0), 21.88, 1.2, 'rope'),
    ((2058.2, 1520.0), (2215.0, 1520.0), 31.77, 1.2, 'rope'),
    ((2215.0, 1520.0), (2215.0, 682.0), 32.07, 1.2, 'rope'),
    ((2215.0, 682.0), (2425.4, 682.0), 32.37, 1.2, 'rope'),
    ((1560.0, 1593.9), (1282.8, 1174.0), 63.24, 1.2, 'rope'),
    ((1840.0, 1520.0), (1840.0, 1400.0), 69.44, 1.2, 'rope'),
    ((2120.0, 1805.9), (2954.4, 1174.0), 88.13, 1.2, 'rope'),
    ((1560.0, 1966.3), (1440.0, 1944.2), 107.49, 1.2, 'rope'),
    ((2120.0, 1973.1), (2920.0, 1844.9), 113.21, 1.2, 'rope'),
    ((1560.0, 2183.6), (1465.0, 2183.6), 119.47, 1.2, 'rope'),
    ((1465.0, 2183.6), (1465.0, 150.0), 119.77, 1.2, 'rope'),
    ((1465.0, 150.0), (855.0, 150.0), 120.07, 1.2, 'rope'),
    ((855.0, 150.0), (855.0, 2656.9), 120.37, 1.2, 'rope'),
    ((855.0, 2656.9), (760.0, 2656.9), 120.67, 1.2, 'rope'),
    ((1840.0, 2516.0), (1840.0, 2636.0), 134.01, 1.2, 'rope'),
    ((1560.0, 2333.3), (760.0, 3234.2), 157.52, 1.2, 'rope'),
    ((5288.9, 4129.0), (4975.0, 4129.0), 164.18, 1.2, 'rope'),
    ((4975.0, 4129.0), (4975.0, 150.0), 164.48, 1.2, 'rope'),
    ((4975.0, 150.0), (4355.0, 150.0), 164.78, 1.2, 'rope'),
    ((4355.0, 150.0), (4355.0, 682.0), 165.08, 1.2, 'rope'),
    ((4355.0, 682.0), (4057.2, 682.0), 165.38, 1.2, 'rope'),
    ((5379.4, 4129.0), (5992.9, 565.0), 192.71, 1.2, 'rope'),
    ((5312.2, 4129.0), (4975.0, 4129.0), 202.62, 1.2, 'rope'),
    ((4975.0, 4129.0), (4975.0, 1549.0), 202.92, 1.2, 'rope'),
    ((4975.0, 1549.0), (4742.5, 1549.0), 203.22, 1.2, 'rope'),
    ((5419.7, 4129.0), (5725.0, 4129.0), 222.70, 1.2, 'rope'),
    ((5725.0, 4129.0), (5725.0, 150.0), 223.00, 1.2, 'rope'),
    ((5725.0, 150.0), (6325.0, 150.0), 223.30, 1.2, 'rope'),
    ((6325.0, 150.0), (6325.0, 1171.0), 223.60, 1.2, 'rope'),
    ((6325.0, 1171.0), (6624.8, 1171.0), 223.90, 1.2, 'rope'),
    ((5349.3, 4129.0), (5340.8, 2043.0), 260.75, 1.2, 'rope'),
    ((5445.4, 4129.0), (6582.9, 2089.0), 274.85, 1.2, 'rope'),
    ((5288.0, 4129.0), (4727.6, 2582.0), 296.58, 1.2, 'rope'),
    ((8440.0, 588.6), (9240.0, 493.4), 325.33, 1.2, 'rope'),
    ((7880.0, 907.4), (7677.2, 1114.0), 342.49, 1.2, 'rope'),
    ((1642.6, 5983.0), (1465.0, 5983.0), 369.53, 1.2, 'rope'),
    ((1465.0, 5983.0), (1465.0, 5370.0), 369.83, 1.2, 'rope'),
    ((1465.0, 5370.0), (1356.2, 5370.0), 370.13, 1.2, 'rope'),
    ((2120.0, 6096.3), (2920.0, 5212.7), 387.93, 1.2, 'rope'),
    ((1840.0, 5983.0), (1840.0, 5851.0), 409.14, 1.2, 'rope'),
    ((2120.0, 6255.4), (2920.0, 5826.6), 416.10, 1.2, 'rope'),
    ((1560.0, 6318.0), (1440.0, 6280.5), 427.80, 1.2, 'rope'),
    ((1560.0, 6560.4), (760.0, 7003.1), 448.26, 1.2, 'rope'),
    ((1840.0, 6828.0), (1840.0, 6948.0), 459.89, 1.2, 'rope'),
    ((2120.0, 6554.6), (2920.0, 6980.4), 476.70, 1.2, 'rope'),
    ((1560.0, 6711.9), (760.0, 7587.1), 486.21, 1.2, 'rope'),
    ((5340.0, 5959.0), (4965.0, 5959.0), 529.52, 1.2, 'rope'),
    ((4965.0, 5959.0), (4965.0, 4861.0), 529.82, 1.2, 'rope'),
    ((4965.0, 4861.0), (5340.0, 4861.0), 530.12, 1.2, 'rope'),
    ((5536.6, 5959.0), (5715.0, 5959.0), 535.79, 1.2, 'rope'),
    ((5715.0, 5959.0), (5715.0, 150.0), 536.09, 1.2, 'rope'),
    ((5715.0, 150.0), (6325.0, 150.0), 536.39, 1.2, 'rope'),
    ((6325.0, 150.0), (6325.0, 4903.0), 536.69, 1.2, 'rope'),
    ((6325.0, 4903.0), (6525.4, 4903.0), 536.99, 1.2, 'rope'),
    ((5340.0, 5959.0), (5340.0, 5384.0), 559.16, 1.2, 'rope'),
    ((5533.5, 5959.0), (5740.0, 5734.9), 569.20, 1.2, 'rope'),
    ((5060.0, 6159.3), (4940.0, 6155.2), 595.03, 1.2, 'rope'),
    ((5620.0, 6204.9), (6420.0, 6307.6), 607.59, 1.2, 'rope'),
    ((5060.0, 6347.2), (4260.0, 6856.3), 619.70, 1.2, 'rope'),
    ((5505.0, 6379.0), (5873.5, 6848.0), 648.71, 1.2, 'rope'),
    ((5620.0, 6344.1), (6425.8, 6848.0), 651.08, 1.2, 'rope'),
    ((6533.4, 6848.0), (10500.0, 6848.0), 651.08, 1.2, 'rope'),
    ((10500.0, 6848.0), (10500.0, 8080.0), 651.38, 1.2, 'rope'),
    ((10500.0, 8080.0), (2150.0, 8080.0), 651.68, 1.2, 'rope'),
    ((2150.0, 8080.0), (2150.0, 2306.2), 651.98, 1.2, 'rope'),
    ((2150.0, 2306.2), (2120.0, 2306.2), 652.28, 1.2, 'rope'),
]
# routes: (points, t0) — red dashed paths, drawn progressively after t0.
# Drawn at 275.47, when the camera is ON the Ch1 map for the graffito
# (proof fix: at 279.89 the camera had already left the map, so the
# route was never visible).
ROUTES = []  # no route: pins are visible only in the reveal zoom-out
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [
    ((1840.0, 1719.2), 95, 120, 9.87, 0.5),
    ((1840.0, 6363.2), 110, 130, 354.01, 0.5),
    ((480.0, 7861.1), 100, 120, 486.21, 0.5),
    ((6020.0, 5373.9), 120, 140, 569.20, 0.5),
    ((1160.0, 4908.0), 110, 130, 369.53, 0.5),
    ((4660.0, 6145.5), 150, 120, 595.03, 0.5),
    ((1840.0, 1053.2), 110, 130, 69.44, 0.5),
    ((1160.0, 1862.7), 120, 110, 107.49, 0.5),
    ((6700.0, 6944.0), 150, 110, 651.08, 0.5),
    ((6700.0, 6343.5), 130, 90, 607.59, 0.5),
    ((4660.0, 1153.1), 120, 100, 202.62, 0.5),
    ((480.0, 2785.2), 140, 100, 119.47, 0.5),
    ((1160.0, 355.0), 150, 120, 21.28, 0.5),
    ((3200.0, 1800.0), 130, 90, 113.21, 0.5),
    ((3980.0, 466.0), 140, 110, 164.18, 0.5),
    ((6020.0, 407.5), 150, 120, 192.71, 0.5),
    ((6700.0, 986.5), 140, 110, 222.70, 0.5),
    ((3200.0, 5639.2), 140, 100, 416.10, 0.5),
    ((1160.0, 6193.0), 150, 110, 427.80, 0.5),
    ((1840.0, 2790.0), 150, 120, 134.01, 0.5),
    ((3200.0, 7129.5), 140, 110, 476.70, 0.5),
    ((5340.0, 6169.0), 140, 110, 503.37, 0.5),
    ((5340.0, 4695.5), 140, 110, 529.52, 0.5),
    ((6700.0, 4716.5), 140, 110, 535.79, 0.5),
    ((3980.0, 7034.5), 140, 110, 619.70, 0.5),
    ((6020.0, 7034.5), 150, 120, 648.71, 0.5),
    ((3200.0, 988.0), 150, 120, 88.13, 0.5),
    ((480.0, 3465.4), 140, 100, 157.52, 0.5),
    ((8160.0, 622.0), 150, 110, 312.86, 0.5),
    ((7480.0, 1315.0), 150, 120, 342.49, 0.5),
    ((480.0, 7158.0), 150, 110, 448.26, 0.5),
    ((2520.0, 466.0), 140, 110, 31.77, 0.5),
    ((1160.0, 988.0), 140, 110, 63.24, 0.5),
    ((5350, 4300.0), 140, 110, 240.93, 0.5),
    ((5340.0, 1856.0), 140, 110, 260.75, 0.5),
    ((6700.0, 1879.0), 140, 110, 274.85, 0.5),
    ((4660.0, 2395.5), 140, 110, 296.58, 0.5),
    ((9520.0, 460.0), 140, 110, 325.33, 0.5),
    ((3200.0, 4903.5), 140, 110, 387.93, 0.5),
    ((1840.0, 5670.5), 140, 110, 409.14, 0.5),
    ((1840.0, 7102.5), 140, 110, 459.89, 0.5),
    ((5340.0, 5203.5), 140, 110, 559.16, 0.5),
]
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((2403.0, 4584.5), 97.0, 18.0, 381.72, .9),   # "DECIMATION" ("decimation" 381.72)
          ((6635.1, 304.5), 149.1, 18.0, 193.31, .9)]   # "SEVENTY THOUSAND" ("seventy" 193.31)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((3776.0, 1743.2), (4036.9, 1743.2), 247.45, .5),   # THIRTY THOUSAND ("thirty" 247.45, card landing)
              ((4456.0, 5097.2), (4664.7, 5097.2), 557.15, .5),   # SIX THOUSAND ("six" 557.15, card landing)
              ((2316.0, 6103.0), (2503.1, 6103.0), 442.56, .5)]   # 300 FURLONGS ("three" 442.56, card landing)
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
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(230,), width=max(4, int(8*z)))
        d.ellipse([a[0]-7, a[1]-7, a[0]+7, a[1]+7], fill=RED+(255,))
        if u >= 0.95:
            d.ellipse([b0[0]-7, b0[1]-7, b0[0]+7, b0[1]+7], fill=RED+(255,))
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
        life = 1 - ss((t-t0-5)/.5)
        if t > REVEAL_T: life = min(life, 1 - ss((t-REVEAL_T)/.6))
        if life <= 0: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*14)); s = txt[:n]
        if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 5: s += "_"
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W+100 and -100 < q[1] < H+100): continue
        tw = fm.getbbox(txt + "_")[2]
        d.line([p, (q[0], q[1]+30)], fill=RED+(LA,), width=2)
        d.ellipse([p[0]-6, p[1]-6, p[0]+6, p[1]+6], fill=RED+(LA,))
        d.rectangle([q[0]-12, q[1]-6, q[0]+tw+12, q[1]+58], fill=(58, 58, 58, LA), outline=(207, 230, 239, LA), width=2)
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
    add(make_paper([('A SLAVE SCARED', 29), ('ROME TO DEATH', 29)], 480, 280), 480.0, 390.0, 2, 7.64)
    add(make_card(IMG['foyatier_spartacus'], 560), 1840.0, 2018.0, -2, 9.87)
    add(make_card(IMG['borghese_scene'], 560), 1160.0, 355.0, -2, 21.28)
    add(make_paper([('SEVENTY MEN', 29), ('KITCHEN KNIVES', 26)], 480, 280), 1840.0, 390.0, 2, 26.69)
    add(make_card(IMG['thrace_map'], 560), 2520.0, 466.0, -2, 31.77)
    add(make_paper([('WHO WAS HE?', 29), ('THE WRITERS DISAGREE', 22)], 480, 280), 3200.0, 390.0, 2, 36.28)
    add(make_paper([('SOLDIER · DESERTER', 26), ('ROBBER', 29)], 480, 280), 480.0, 942.0, -2, 53.71)
    add(make_card(IMG['ludus_magnus'], 560), 1160.0, 988.0, -2, 63.24)
    add(make_card(IMG['plutarch_delphi'], 560), 1840.0, 1101.0, -2, 69.44)
    add(make_paper([('MORE LIKE A GREEK', 26), ('THAN A THRACIAN', 26)], 480, 280), 2520.0, 942.0, -2, 77.70)
    add(make_card(IMG['capua_amphitheatre'], 560), 3200.0, 988.0, -2, 88.13)
    add(make_paper([('TWO HUNDRED PLOTTED', 26), ('SEVENTY ESCAPED', 26)], 480, 280), 480.0, 1660.0, 2, 96.49)
    add(make_card(IMG['dying_gaul'], 560), 1160.0, 1892.5, -2, 107.49)
    add(make_paper([('SPARTACUS · CRIXUS', 26), ('OENOMAUS', 29)], 480, 280), 2520.0, 1660.0, -2, 108.10)
    add(make_card(IMG['gladius'], 560), 3200.0, 1800.0, 2, 113.21)
    add(make_card(IMG['vesuvius'], 560), 480.0, 2822.5, -2, 119.47)
    add(make_paper([('BURIED POMPEII', 29), ('152 YEARS LATER', 26)], 480, 280), 1160.0, 2776.0, 2, 128.14)
    add(make_card(IMG['forum'], 560), 1840.0, 2790.0, -2, 134.01)
    add(make_paper([('THREE THOUSAND', 29), ('MILITIAMEN', 29)], 480, 280), 2520.0, 2776.0, 2, 140.14)
    add(make_paper([('LADDERS OF', 29), ('WILD VINES', 29)], 480, 280), 3200.0, 2776.0, -2, 152.63)
    add(make_card(IMG['vesuvius_crater'], 560), 480.0, 3549.5, -2, 157.52)
    # ---- CH 2 THE ARMY ----
    add(make_card(IMG['trajan_legion'], 560), 3980.0, 466.0, -2, 164.18)
    add(make_paper([('VARINIUS BEATEN', 29), ('AGAIN AND AGAIN', 26)], 480, 280), 4660.0, 390.0, -2, 166.42)
    add(make_paper([('HIS HORSE', 29), ('HIS RODS AND AXES', 22)], 480, 280), 5340.0, 390.0, 2, 175.15)
    add(make_card(IMG['trajan_battle'], 560), 6020.0, 407.5, -2, 192.71)
    add(make_paper([('SEVENTY THOUSAND', 29), ('MEN', 29)], 480, 280), 6700.0, 390.0, -2, 193.31)
    add(make_paper([('THE NUMBERS', 29), ('ARE INFLATED', 26)], 480, 280), 3980.0, 942.0, 2, 198.18)
    add(make_card(IMG['gladiator_helmet'], 560), 4660.0, 1175.5, -2, 202.62)
    add(make_paper([('NO GOLD, NO SILVER', 26), ('ONLY IRON AND BRASS', 22)], 480, 280), 5340.0, 942.0, 2, 206.81)
    add(make_paper([('NOLA · NUCERIA', 29), ('THURII · METAPONTUM', 22)], 480, 280), 6020.0, 942.0, -2, 220.21)
    add(make_card(IMG['metaponto'], 560), 6700.0, 986.5, -2, 222.70)
    add(make_card(IMG['spartacus_map'], 560, crop=tuple([0, 290, 483, 585])), 5350, 4300, -2, 240.93)
    add(make_paper([('THIRTY THOUSAND', 29), ('BREAK AWAY', 26)], 480, 280), 3980.0, 1809.0, 2, 247.45)
    add(make_paper([('WHY DID THEY SPLIT?', 26), ('THE WRITERS DISAGREE', 22)], 480, 280), 4660.0, 1809.0, -2, 253.43)
    add(make_card(IMG['alps'], 560), 5340.0, 1856.0, -2, 260.75)
    add(make_paper([('MOUNT GARGANUS', 29), ('72 BC', 32)], 480, 280), 6020.0, 1809.0, -2, 274.06)
    add(make_card(IMG['gargano_coast'], 560), 6700.0, 1879.0, -2, 274.85)
    add(make_paper([('THREE HUNDRED PRISONERS', 22), ('MADE TO FIGHT', 26)], 480, 280), 3980.0, 2349.0, 2, 292.91)
    add(make_card(IMG['gladiator_mosaic'], 560), 4660.0, 2395.5, -2, 296.58)
    # ---- CH 3 THE MARCH NORTH ----
    add(make_paper([('LENTULUS BROKEN', 29)], 480, 280), 7480.0, 390.0, -2, 306.40)
    add(make_card(IMG['appian_road'], 560), 8160.0, 622.0, -2, 312.86)
    add(make_paper([('CASSIUS BARELY', 29), ('ESCAPED', 29)], 480, 280), 8840.0, 390.0, 2, 322.36)
    add(make_card(IMG['modena'], 560), 9520.0, 460.0, -2, 325.33)
    add(make_paper([('THE ARMY', 29), ('TURNED BACK', 26)], 480, 280), 10200.0, 390.0, -2, 335.28)
    add(make_card(IMG['colosseum'], 560), 7480.0, 1315.0, -2, 342.49)
    add(make_paper([('MARCH ON ROME?', 29), ('OR ESCAPE?', 26)], 480, 280), 8160.0, 1254.0, 2, 346.05)
    # ---- CH 4 CRASSUS ----
    add(make_card(IMG['crassus'], 560), 1840.0, 6405.5, -2, 354.01)
    add(make_paper([('THE RICHEST MAN', 29), ('IN ROME', 29)], 480, 280), 480.0, 4670.0, 2, 355.10)
    add(make_card(IMG['sulla'], 560), 1160.0, 4950.0, -2, 369.53)
    add(make_paper([('EIGHT LEGIONS', 29)], 480, 280), 1840.0, 4670.0, -2, 371.37)
    add(make_paper([('DECIMATION', 29), ('ONE MAN IN TEN', 26)], 480, 280), 2520.0, 4670.0, 2, 381.72)
    add(make_card(IMG['curia_julia'], 560), 3200.0, 4903.5, -2, 387.93)
    add(make_paper([('DID IT REALLY HAPPEN?', 22), ('PLUTARCH ONLY', 26)], 480, 280), 480.0, 5630.0, -2, 388.58)
    add(make_paper([('AFRAID OF HIM', 29), ('BEFORE THEY FOUGHT', 22)], 480, 280), 1160.0, 5630.0, 2, 403.59)
    add(make_card(IMG['reggio'], 560), 1840.0, 5670.5, -2, 409.14)
    add(make_paper([('TWO THOUSAND MEN', 29), ('FOR SICILY', 26)], 480, 280), 2520.0, 5630.0, 2, 414.36)
    add(make_card(IMG['etna'], 560), 3200.0, 5676.5, 2, 416.10)
    add(make_paper([('THE PIRATES TOOK', 29), ('THE MONEY', 26)], 480, 280), 480.0, 6123.0, -2, 422.59)
    add(make_card(IMG['messina_strait'], 560), 1160.0, 6193.0, -2, 427.80)
    add(make_paper([('A DITCH', 29), ('300 FURLONGS', 26)], 480, 280), 2520.0, 6123.0, -2, 442.56)
    add(make_paper([('FIFTEEN FEET WIDE', 26), ('FIFTEEN FEET DEEP', 26)], 480, 280), 3200.0, 6123.0, 2, 444.31)
    add(make_card(IMG['messina_dinnammare'], 560), 480.0, 7158.0, 2, 448.26)
    add(make_paper([('A SNOWY', 29), ('WINTER NIGHT', 26)], 480, 280), 1160.0, 7088.0, -2, 459.46)
    add(make_card(IMG['falzarego_snow'], 560), 1840.0, 7102.5, -2, 459.89)
    add(make_paper([('GANNICUS AND CASTUS', 26), ('SPLIT OFF', 26)], 480, 280), 2520.0, 7088.0, -2, 471.91)
    add(make_card(IMG['paestum_athena'], 560), 3200.0, 7129.5, -2, 476.70)
    add(make_card(IMG['pompey'], 560), 480.0, 7893.5, -2, 486.21)
    add(make_paper([('FINISH IT BEFORE', 29), ('POMPEY ARRIVES', 26)], 480, 280), 1160.0, 7628.0, 2, 496.13)
    # ---- CH 5 THE END ----
    add(make_card(IMG['sele_river'], 560), 5340.0, 6169.0, -2, 503.37)
    add(make_paper([('HE KILLED HIS OWN HORSE', 22)], 480, 280), 3980.0, 4670.0, 2, 512.16)
    add(make_paper([('WOUNDED IN THE LEG', 26), ('FIGHTING ON HIS KNEES', 22)], 480, 280), 4660.0, 4670.0, -2, 521.86)
    add(make_card(IMG['paestum_hera'], 560), 5340.0, 4695.5, -2, 529.52)
    add(make_paper([('HIS BODY', 29), ('WAS NEVER FOUND', 26)], 480, 280), 6020.0, 4670.0, 2, 530.58)
    add(make_card(IMG['trajan_111'], 560), 6700.0, 4716.5, -2, 535.79)
    add(make_paper([('TENS OF THOUSANDS?', 26), ('OR FIVE TO TEN', 26)], 480, 280), 3980.0, 5163.0, -2, 537.69)
    add(make_paper([('SIX THOUSAND', 29), ('CRUCIFIED', 29)], 480, 280), 4660.0, 5163.0, 2, 557.15)
    add(make_card(IMG['appian_way'], 560), 5340.0, 5203.5, -2, 559.16)
    add(make_card(IMG['pompey_louvre'], 560), 6020.0, 5431.0, -2, 569.20)
    add(make_paper([('FIVE THOUSAND', 29), ('FUGITIVES', 29)], 480, 280), 6700.0, 5163.0, -2, 571.06)
    add(make_paper([('CONSULS TOGETHER', 29), ('70 BC', 32)], 480, 280), 3980.0, 6099.0, 2, 586.86)
    add(make_card(IMG['triumvirate'], 560), 4660.0, 6145.5, -2, 595.03)
    add(make_paper([('ROME HAD WON', 29)], 480, 280), 6020.0, 6099.0, -2, 601.78)
    add(make_card(IMG['slave_collar'], 560), 6700.0, 6343.5, -2, 607.59)
    add(make_card(IMG['kazanlak'], 560), 3980.0, 7034.5, -2, 619.70)
    add(make_paper([('NO WRITINGS', 29), ('NO STATUES OF HIS OWN', 22)], 480, 280), 4660.0, 6988.0, -2, 621.74)
    add(make_paper([("THE ANCIENT WRITERS'", 26), ('NUMBERS', 29)], 480, 280), 5340.0, 6988.0, -2, 636.66)
    add(make_card(IMG['pompeii_ruins'], 560), 6020.0, 7034.5, -2, 648.71)
    add(make_card(IMG['barrias_spartacus'], 560, crop=tuple([0, 0, 2448, 1500])), 6700.0, 7019.5, -2, 651.08)
    add(make_paper([('WE REMEMBER', 29), ('THE SLAVE', 26)], 480, 280), 3980.0, 7481.0, 2, 669.81)
    add(make_paper([('SPARTACUS:', 32), ('THE SLAVE WHO SCARED', 22), ('ROME TO DEATH', 26)], 480, 280), 4660.0, 7481.0, -2, 671.17)
    # Four KILLED stamps in this film (Vesuvius 170.28, map 276.01,
    # Sele 525.91, Appian Way 564.63); the shake block fires once at
    # each stamp time (SHAKE_TIMES == (170.28, 276.01, 525.91, 564.63)).
    return [
            (make_stamp("KILLED"), (480.0, 2822.5), -12, 170.28, None),
            (make_stamp("KILLED"), (5350, 4300), -12, 276.01, None),
            (make_stamp("KILLED"), (5340.0, 6169.0), -12, 525.91, None),
            (make_stamp("KILLED"), (5340.0, 5203.5), -12, 564.63, None),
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
        # v3: NO RGB split on stamp slams (positional shake only) — the v2
        # R/B roll block was deleted here, it read as a chromatic glitch.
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
