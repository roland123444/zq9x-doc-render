"""Spartacus — Kaz-style evidence board, v3 rework (video #8 of 50).

v3 (user rules 2026-11-29: red rope network + no reused pictures, placement
follows the connections; sound + red + felt motion; the v2 pixel-arrangement
audit failed 12 of 12 sampled frames):
- 90 cards (42 photos, 48 papers), 32 tags, 4 KILLED stamps, 2 X-marks,
  3 underlines, 5 chapter cards, 5 year cards, 26 red ovals, 42 rope-graph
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
- RED (l): 26 ovals + the rope network + 4 stamps + 2 X + 3 underlines +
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
    for rpx in (2975, 4475, 5225, 6725, 7475, 8225, 8975):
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
    (2.50, 1327.8005557569038, 1276.6299093910004, 0.9, 0),
    (5.00, 1405.6011115138076, 1295.2598187820008, 0.9, 0),
    (6.64, 1405.6011115138076, 1295.2598187820008, 0.9, 0),
    (7.64, 2600.0, 567.7777777777778, 0.9, -2),
    (9.87, 3537.1612903225805, 1805.6774193548388, 0.5762081784386617, 2),
    (13.87, 3537.1612903225805, 1835.6774193548388, 0.5762081784386617, 2),
    (16.37, 3480.436436698241, 1892.0892176003942, 0.5762081784386617, 2),
    (18.87, 3423.7115830739012, 1948.5010158459497, 0.5762081784386617, 2),
    (20.28, 3423.7115830739012, 1948.5010158459497, 0.5762081784386617, 2),
    (21.28, 2600.0, 2737.6666666666665, 1.5, 2),
    (25.28, 2600.0, 2767.6666666666665, 1.5, 2),
    (26.69, 2600.0, 3297.1290322580644, 0.5794392523364486, -2),
    (29.19, 2600.0, 2737.6666666666665, 1.5, 2),
    (30.69, 2600.0, 3327.1290322580644, 0.5794392523364486, -2),
    (31.77, 2600.0, 4364.129032258064, 1.2109375, 2),
    (35.77, 2600.0, 4394.129032258064, 1.2109375, 2),
    (36.28, 2600.0, 4955.419354838709, 0.47987616099071206, -2),
    (38.78, 2600.0, 4364.129032258064, 1.2109375, 2),
    (40.28, 2600.0, 4985.419354838709, 0.47987616099071206, -2),
    (42.78, 2600.0, 4905.419354838709, 0.47987616099071206, -2),
    (45.28, 2600.0, 4825.419354838709, 0.47987616099071206, -2),
    (47.78, 2600.0, 4905.419354838709, 0.47987616099071206, -2),
    (50.28, 2600.0, 4825.419354838709, 0.47987616099071206, -2),
    (52.71, 2600.0, 4825.419354838709, 0.47987616099071206, -2),
    (53.71, 2600.0, 5466.709677419355, 0.1196911196911197, 2),
    (56.21, 2600.0, 4364.129032258064, 1.2109375, 2),
    (57.71, 2600.0, 5496.709677419355, 0.1137065637065637, 2),
    (60.21, 2600.0, 5576.709677419355, 0.1137065637065637, 2),
    (62.24, 2600.0, 5576.709677419355, 0.1137065637065637, 2),
    (63.24, 2600.0, 6810.645161290323, 1.3716814159292035, 2),
    (67.24, 2600.0, 6840.645161290323, 1.3716814159292035, 2),
    (69.44, 3190.516129032258, 7853.967741935484, 0.9144542772861357, 2),
    (73.44, 3193.5867601194623, 7824.125301942643, 0.9144542772861357, 2),
    (75.94, 3198.1462885772976, 7744.255340754207, 0.9144542772861357, 2),
    (77.70, 2955.0, 1596.967741935484, 0.33405172413793105, 2),
    (80.20, 3537.1612903225805, 1805.6774193548388, 0.5473977695167286, 2),
    (81.70, 2955.0, 1596.967741935484, 0.33405172413793105, 2),
    (84.20, 2930.819242436445, 1520.7096868615931, 0.33405172413793105, 2),
    (86.70, 2955.0, 1596.967741935484, 0.33405172413793105, 2),
    (87.13, 2955.0, 1596.967741935484, 0.33405172413793105, 2),
    (88.13, 3510.0, 1332.6451612903227, 1.6460176991150441, 2),
    (90.38, 5350, 9150, 0.5, 0),
    (92.13, 3510.0, 1332.6451612903227, 1.6460176991150441, 2),
    (94.63, 3590.0, 1332.6451612903227, 1.6460176991150441, 2),
    (95.49, 3590.0, 1332.6451612903227, 1.6460176991150441, 2),
    (96.49, 3350, 1380, 0.65, 0),
    (98.99, 3510.0, 1332.6451612903227, 1.6460176991150441, 2),
    (101.49, 3590.0, 1332.6451612903227, 1.6460176991150441, 2),
    (103.99, 3630.0, 1332.6451612903227, 1.6460176991150441, 2),
    (106.49, 3630.0, 1332.6451612903227, 1.6460176991150441, 2),
    (107.49, 4088.548387096774, 3267.4032258064517, 0.7890909090909091, 2),
    (109.10, 2955.0, 4342.596774193548, 1.0316139767054908, 2),
    (111.60, 2981.2829207454697, 4396.5338493560685, 1.0316139767054908, 2),
    (112.21, 2981.2829207454697, 4396.5338493560685, 1.0316139767054908, 2),
    (113.21, 3330.0, 5112.1612903225805, 0.96875, -2),
    (117.21, 3330.0, 5112.1612903225805, 0.96875, -2),
    (119.47, 3430.0, 6070.403225806452, 1.642384105960265, 2),
    (123.47, 3430.0, 6070.403225806452, 1.642384105960265, 2),
    (125.97, 3459.891938969958, 6043.823685091528, 1.642384105960265, 2),
    (127.14, 3459.891938969958, 6043.823685091528, 1.642384105960265, 2),
    (128.14, 2955.0, 6840.967741935484, 1.2601626016260163, -2),
    (130.64, 2620.0, 6790.645161290323, 0.9601769911504423, 2),
    (132.14, 2955.0, 6870.967741935484, 1.2601626016260163, -2),
    (134.01, 3430.0, 7680.666666666667, 1.7999999999999998, 2),
    (136.51, 3430.504054045299, 7640.669842673762, 1.7999999999999998, 2),
    (139.01, 3429.74797297735, 7700.66507866312, 1.7999999999999998, 2),
    (139.14, 3429.74797297735, 7700.66507866312, 1.7999999999999998, 2),
    (140.14, 3705.0, 1143.9354838709678, 0.5032467532467533, -2),
    (142.64, 3510.0, 1332.6451612903227, 1.6460176991150441, 2),
    (144.14, 3705.0, 1173.9354838709678, 0.5032467532467533, -2),
    (146.64, 3687.77168103904, 1252.0583680073041, 0.5032467532467533, -2),
    (149.14, 3705.0, 1173.9354838709678, 0.5032467532467533, -2),
    (151.63, 3705.0, 1173.9354838709678, 0.5032467532467533, -2),
    (152.63, 3705.0, 1332.6451612903227, 1.3716814159292035, 2),
    (155.13, 3670.0, 1332.6451612903227, 1.3716814159292035, 2),
    (156.63, 3705.0, 1362.6451612903227, 1.3716814159292035, 2),
    (157.52, 4260.0, 2348.1774193548385, 0.4039087947882736, 2),
    (162.59, 4260.0, 2348.1774193548385, 0.4039087947882736, 2),
    (163.59, 4900.0, 2468.1774193548385, 0.8078175895765471, 2),
    (164.18, 4420.0, 3799.1290322580644, 1.2109375, 2),
    (166.42, 4260.0, 4650.419354838709, 0.7198142414860681, 2),
    (168.92, 4420.0, 3799.1290322580644, 1.2109375, 2),
    (170.28, 3430.0, 6070.403225806452, 1.642384105960265, 2),
    (170.42, 4260.0, 4680.419354838709, 0.7198142414860681, 2),
    (172.92, 4336.643655487732, 4657.490114260837, 0.7198142414860681, 2),
    (174.15, 4336.643655487732, 4657.490114260837, 0.7198142414860681, 2),
    (175.15, 4905.0, 5285.580645161291, 0.49387254901960786, -2),
    (177.65, 2750.0, 5132.1612903225805, 0.96875, -2),
    (180.15, 2709.445912555164, 5063.202128556238, 0.96875, -2),
    (182.65, 2750.0, 5132.1612903225805, 0.96875, -2),
    (185.15, 2709.445912555164, 5063.202128556238, 0.96875, -2),
    (187.65, 2750.0, 5132.1612903225805, 0.96875, -2),
    (190.15, 2709.445912555164, 5063.202128556238, 0.96875, -2),
    (191.71, 2709.445912555164, 5063.202128556238, 0.96875, -2),
    (192.71, 4180.0, 6207.166666666667, 1.7999999999999998, 2),
    (193.31, 4080.0, 7393.725806451613, 0.5276595744680851, 2),
    (195.81, 4180.0, 6207.166666666667, 1.7999999999999998, 2),
    (197.31, 4080.0, 7423.725806451613, 0.5276595744680851, 2),
    (198.18, 3705.0, 7742.354838709677, 1.297071129707113, -2),
    (200.68, 3715.9796701078603, 7703.891260556799, 1.297071129707113, -2),
    (201.62, 3715.9796701078603, 7703.891260556799, 1.297071129707113, -2),
    (202.62, 4850.0, 836.9193548387096, 0.8246674727932286, 2),
    (205.12, 4856.882653716012, 876.3227693839677, 0.8246674727932286, 2),
    (205.81, 4856.882653716012, 876.3227693839677, 0.8246674727932286, 2),
    (206.81, 5255.0, 2312.451612903226, 0.6029173419773096, -2),
    (209.31, 5100.0, 2268.1774193548385, 0.6731813246471227, 2),
    (210.81, 5255.0, 2342.451612903226, 0.6029173419773096, -2),
    (213.31, 5333.753878911873, 2328.3865300263237, 0.6029173419773096, -2),
    (215.81, 5255.0, 2342.451612903226, 0.6029173419773096, -2),
    (215.98, 5255.0, 2342.451612903226, 0.6029173419773096, -2),
    (216.98, 5350, 9150, 0.5, 0),
    (220.21, 4775.0, 2428.1774193548385, 0.8751357220412594, 2),
    (222.70, 4850.0, 3357.3709677419356, 0.8975501113585745, 2),
    (226.70, 4850.0, 3387.3709677419356, 0.8975501113585745, 2),
    (229.20, 4857.781794560516, 3466.9915911596026, 0.8975501113585745, 2),
    (231.70, 4865.563589121031, 3546.6122145772697, 0.8975501113585745, 2),
    (234.20, 4873.345383681547, 3626.2328379949367, 0.8975501113585745, 2),
    (234.76, 4873.345383681547, 3626.2328379949367, 0.8975501113585745, 2),
    (235.76, 5350, 9150, 0.5, 0),
    (240.93, 4930.0, 4205.903225806452, 1.7630331753554502, 2),
    (244.93, 4930.0, 4205.903225806452, 1.7630331753554502, 2),
    (247.45, 6050.0, 4717.193548387097, 0.6189683860232945, -2),
    (249.95, 4930.0, 4205.903225806452, 1.7630331753554502, 2),
    (251.45, 6050.0, 4717.193548387097, 0.6189683860232945, -2),
    (253.43, 4775.0, 6126.870967741936, 0.8632911392405064, 2),
    (255.93, 4180.0, 6207.166666666667, 1.7999999999999998, 2),
    (257.43, 4775.0, 6126.870967741936, 0.8632911392405064, 2),
    (259.75, 4775.0, 6126.870967741936, 0.8632911392405064, 2),
    (260.75, 4850.0, 6612.1612903225805, 0.8193832599118942, 2),
    (264.75, 4850.0, 6612.1612903225805, 0.8193832599118942, 2),
    (267.25, 4859.625518601131, 6532.742467669136, 0.8193832599118942, 2),
    (269.75, 4850.0, 6612.1612903225805, 0.8193832599118942, 2),
    (272.25, 4859.625518601131, 6532.742467669136, 0.8193832599118942, 2),
    (273.06, 4859.625518601131, 6532.742467669136, 0.8193832599118942, 2),
    (274.06, 4850.0, 7303.451612903225, 0.3014586709886548, 2),
    (275.85, 5580.0, 589.0322580645161, 0.9299999999999999, 2),
    (276.01, 4930.0, 4205.903225806452, 1.7630331753554502, 2),
    (278.85, 4930.0, 4205.903225806452, 1.7630331753554502, 2),
    (279.85, 5580.0, 619.0322580645161, 0.9299999999999999, 2),
    (282.35, 5584.37888773282, 658.7918524063018, 0.9299999999999999, 2),
    (284.85, 5575.621112267181, 579.2726637227303, 0.9299999999999999, 2),
    (287.35, 5584.37888773282, 658.7918524063018, 0.9299999999999999, 2),
    (289.85, 5575.621112267181, 579.2726637227303, 0.9299999999999999, 2),
    (291.91, 5575.621112267181, 579.2726637227303, 0.9299999999999999, 2),
    (292.91, 6200.0, 1160.3225806451612, 0.5328125, -2),
    (295.58, 6200.0, 1160.3225806451612, 0.5328125, -2),
    (296.58, 5760.0, 2253.4032258064517, 1.5055187637969096, 2),
    (300.58, 5760.0, 2283.4032258064517, 1.5055187637969096, 2),
    (301.70, 5760.0, 2253.4032258064517, 1.5055187637969096, 2),
    (304.20, 5778.853805222307, 2218.1252719451613, 1.5055187637969096, 2),
    (305.40, 5778.853805222307, 2218.1252719451613, 1.5055187637969096, 2),
    (306.40, 5205.0, 3357.6290322580644, 1.3777777777777778, 2),
    (308.90, 5170.0, 3357.3709677419356, 1.3808463251670378, 2),
    (310.40, 5205.0, 3387.6290322580644, 1.3777777777777778, 2),
    (312.86, 5600.0, 4487.645161290323, 0.7900485436893204, 2),
    (316.86, 5600.0, 4487.645161290323, 0.7900485436893204, 2),
    (319.36, 5600.0, 4427.645161290323, 0.7900485436893204, 2),
    (321.36, 5600.0, 4427.645161290323, 0.7900485436893204, 2),
    (322.36, 6600.0, 4958.935483870968, 0.46384039900249374, -2),
    (325.33, 5600.0, 6226.032258064516, 0.806, 2),
    (329.33, 5600.0, 6226.032258064516, 0.806, 2),
    (331.83, 5600.0, 6146.032258064516, 0.806, 2),
    (334.28, 5600.0, 6146.032258064516, 0.806, 2),
    (335.28, 5620.0, 6937.322580645161, 0.5085937500000001, 2),
    (337.78, 5600.0, 6146.032258064516, 0.868, 2),
    (340.28, 5660.0, 6146.032258064516, 0.868, 2),
    (341.49, 5660.0, 6146.032258064516, 0.868, 2),
    (342.49, 5600.0, 7952.387096774193, 1.2863070539419088, 2),
    (345.05, 5600.0, 7952.387096774193, 1.2863070539419088, 2),
    (346.05, 5955.0, 589.0322580645161, 1.24, -2),
    (348.55, 5580.0, 549.0322580645161, 0.9299999999999999, 2),
    (350.05, 5955.0, 619.0322580645161, 1.24, -2),
    (351.06, 5955.0, 589.0322580645161, 1.24, -2),
    (354.01, 7155.645161290323, 1991.2096774193549, 0.8043243243243243, 2),
    (355.10, 7155.0, 3532.5, 0.48571428571428565, -2),
    (357.60, 6200.0, 2093.4032258064517, 0.5474613686534217, 2),
    (360.10, 6204.783608107781, 2053.690292227186, 0.5474613686534217, 2),
    (362.60, 6200.0, 2093.4032258064517, 0.5474613686534217, 2),
    (365.10, 6204.783608107781, 2053.690292227186, 0.5474613686534217, 2),
    (367.60, 6200.0, 2093.4032258064517, 0.5474613686534217, 2),
    (368.53, 6200.0, 2093.4032258064517, 0.5474613686534217, 2),
    (369.53, 7151.290322580645, 4112.419354838709, 0.808695652173913, 2),
    (371.07, 5350, 9150, 0.5, 0),
    (373.17, 7175.0, 4103.709677419355, 0.5105882352941176, 2),
    (375.67, 5280.0, 3887.645161290323, 0.6395631067961165, 2),
    (377.17, 7175.0, 4103.709677419355, 0.5105882352941176, 2),
    (379.67, 7095.0, 4103.709677419355, 0.5105882352941176, 2),
    (380.72, 7095.0, 4103.709677419355, 0.5105882352941176, 2),
    (381.72, 6275.0, 6160.870967741936, 0.8732394366197183, -2),
    (384.22, 5600.0, 6146.032258064516, 0.806, 2),
    (385.72, 6275.0, 6160.870967741936, 0.8732394366197183, -2),
    (387.93, 6370.0, 7021.919354838709, 0.48730350665054417, 2),
    (389.58, 5955.0, 7946.3387096774195, 1.222879684418146, 2),
    (392.08, 5440.0, 7932.387096774193, 1.5435684647302905, 2),
    (393.58, 5958.0445907164985, 7916.493601747157, 1.222879684418146, 2),
    (396.08, 5958.459949609844, 7996.492523471076, 1.222879684418146, 2),
    (398.58, 5958.0445907164985, 7916.493601747157, 1.222879684418146, 2),
    (401.08, 5958.459949609844, 7996.492523471076, 1.222879684418146, 2),
    (402.59, 5958.459949609844, 7996.492523471076, 1.222879684418146, 2),
    (403.59, 7330.0, 929.9193548387098, 0.3401496259351621, -2),
    (406.09, 5920.0, 589.0322580645161, 1.24, 2),
    (408.14, 5920.0, 589.0322580645161, 1.24, 2),
    (409.14, 7260.0, 1324.3064516129032, 1.6870748299319729, 2),
    (413.14, 7260.0, 1354.3064516129032, 1.6027210884353742, 2),
    (414.36, 7025.0, 1991.2096774193549, 0.5362162162162163, -2),
    (416.10, 7260.0, 2974.4032258064517, 1.5055187637969096, -2),
    (420.10, 7260.0, 3004.4032258064517, 1.5055187637969096, -2),
    (422.59, 7025.0, 4132.419354838709, 0.5391304347826087, 2),
    (425.09, 7151.290322580645, 4112.419354838709, 0.808695652173913, 2),
    (426.59, 7025.0, 4132.419354838709, 0.5391304347826087, 2),
    (427.80, 7260.0, 4663.032258064516, 1.488, 2),
    (431.80, 7260.0, 4663.032258064516, 1.488, 2),
    (434.30, 7340.0, 4663.032258064516, 1.488, 2),
    (436.80, 7420.0, 4663.032258064516, 1.488, 2),
    (439.30, 7340.0, 4663.032258064516, 1.488, 2),
    (441.56, 7340.0, 4663.032258064516, 1.488, 2),
    (442.56, 8300.0, 5254.322580645161, 0.5812499999999999, 2),
    (444.31, 7305.0, 6701.8387096774195, 0.696027633851468, -2),
    (447.26, 7305.0, 6701.8387096774195, 0.696027633851468, -2),
    (448.26, 7420.0, 7143.032258064516, 1.302, -2),
    (452.26, 7420.0, 7173.032258064516, 1.302, -2),
    (454.76, 7427.0574786584875, 7093.344166137397, 1.302, -2),
    (457.26, 7420.0, 7173.032258064516, 1.302, -2),
    (458.46, 7420.0, 7173.032258064516, 1.302, -2),
    (459.46, 7020.0, 7774.322580645161, 0.29062499999999997, 2),
    (460.89, 8010.0, 511.1666666666667, 1.5, 2),
    (464.89, 8010.0, 541.1666666666667, 1.5, 2),
    (467.39, 8058.138011935269, 477.2704085061146, 1.5, 2),
    (469.89, 8010.0, 541.1666666666667, 1.5, 2),
    (470.91, 8010.0, 541.1666666666667, 1.5, 2),
    (471.91, 7455.0, 1326.6290322580644, 1.3777777777777778, 2),
    (474.41, 7420.0, 1324.3064516129032, 1.4058956916099774, 2),
    (475.91, 7455.0, 1356.6290322580644, 1.3777777777777778, 2),
    (476.70, 7930.0, 2134.8225806451615, 1.6794582392776525, 2),
    (479.20, 8010.0, 2134.8225806451615, 1.6794582392776525, 2),
    (481.70, 7989.907832083048, 2100.2349414022615, 1.6794582392776525, 2),
    (484.20, 8020.046083958476, 2152.116400266612, 1.6794582392776525, 2),
    (485.21, 8020.046083958476, 2152.116400266612, 1.6794582392776525, 2),
    (486.21, 8646.032258064515, 3337.435483870968, 0.7654320987654322, 2),
    (490.21, 8646.032258064515, 3367.435483870968, 0.7654320987654322, 2),
    (492.71, 8704.475298266037, 3312.805720444761, 0.7654320987654322, 2),
    (495.13, 8704.475298266037, 3312.805720444761, 0.7654320987654322, 2),
    (496.13, 7775.0, 4567.790322580645, 0.9173859432799013, -2),
    (498.63, 7260.0, 4663.032258064516, 1.488, 2),
    (499.81, 7775.0, 4567.790322580645, 0.9173859432799013, -2),
    (500.13, 7775.0, 4567.790322580645, 0.9173859432799013, -2),
    (502.37, 7775.0, 4567.790322580645, 0.9173859432799013, -2),
    (503.37, 7850.0, 5432.032258064516, 0.9299999999999999, 2),
    (507.37, 7850.0, 5432.032258064516, 0.9299999999999999, 2),
    (509.87, 7850.0, 5372.032258064516, 0.9299999999999999, 2),
    (511.16, 7850.0, 5372.032258064516, 0.9299999999999999, 2),
    (512.16, 8650.0, 6103.322580645161, 0.484375, -2),
    (514.66, 7850.0, 5392.032258064516, 0.9299999999999999, 2),
    (516.16, 8650.0, 6133.322580645161, 0.484375, -2),
    (518.66, 8711.834061993442, 6082.562864556602, 0.484375, -2),
    (520.86, 8711.834061993442, 6082.562864556602, 0.484375, -2),
    (521.86, 7455.0, 7140.370967741936, 1.213307240704501, 2),
    (524.36, 7420.0, 7143.032258064516, 1.302, -2),
    (525.91, 7850.0, 5392.032258064516, 0.9299999999999999, 2),
    (528.52, 7850.0, 5392.032258064516, 0.9299999999999999, 2),
    (529.52, 8010.0, 7845.166666666667, 1.5, 2),
    (530.58, 8205.0, 520.6290322580645, 1.3777777777777778, -2),
    (533.08, 7530.0, 511.1666666666667, 1.35, 2),
    (534.58, 8205.0, 550.6290322580645, 1.3777777777777778, -2),
    (535.79, 8760.0, 1333.4032258064517, 1.5055187637969096, 2),
    (537.69, 8205.0, 2136.6290322580644, 1.3777777777777778, 2),
    (540.19, 8170.0, 2134.8225806451615, 1.399548532731377, 2),
    (541.69, 8205.0, 2166.6290322580644, 1.3777777777777778, 2),
    (544.19, 8224.765902174526, 2223.2797966944518, 1.3777777777777778, 2),
    (546.69, 8198.411365941825, 2147.7454441126015, 1.3777777777777778, 2),
    (549.19, 8224.765902174526, 2223.2797966944518, 1.3777777777777778, 2),
    (551.69, 8198.411365941825, 2147.7454441126015, 1.3777777777777778, 2),
    (554.19, 8224.765902174526, 2223.2797966944518, 1.3777777777777778, 2),
    (556.15, 8224.765902174526, 2223.2797966944518, 1.3777777777777778, 2),
    (557.15, 8525.0, 3252.8387096774195, 0.8857142857142858, -2),
    (559.16, 8760.0, 3757.3064516129034, 1.5464852607709754, 2),
    (563.16, 8760.0, 3787.3064516129034, 1.5464852607709754, 2),
    (564.63, 8760.0, 3757.3064516129034, 1.5464852607709754, 2),
    (567.13, 8779.144625698076, 3792.4274326197115, 1.5464852607709754, 2),
    (568.20, 8779.144625698076, 3792.4274326197115, 1.5464852607709754, 2),
    (569.20, 9380.387096774193, 4963.225806451613, 0.8303571428571428, 2),
    (571.06, 9405.0, 4940.564516129032, 0.5126791620727673, 2),
    (573.56, 7530.0, 5432.032258064516, 1.302, 2),
    (575.06, 9405.0, 4970.564516129032, 0.5126791620727673, 2),
    (577.56, 9405.0, 4930.564516129032, 0.5126791620727673, 2),
    (580.06, 9363.86101141932, 4974.2404090055215, 0.5126791620727673, 2),
    (582.56, 9405.0, 4930.564516129032, 0.5126791620727673, 2),
    (585.06, 9363.86101141932, 4974.2404090055215, 0.5126791620727673, 2),
    (586.86, 9363.86101141932, 4974.2404090055215, 0.5126791620727673, 2),
    (587.86, 5350, 9150, 0.5, 0),
    (589.96, 8205.0, 6244.564516129032, 0.08578346592874439, -2),
    (592.46, 8010.0, 7845.166666666667, 1.5, 2),
    (593.96, 8205.0, 6274.564516129032, 0.08578346592874439, -2),
    (595.03, 9043.076923076924, 7517.782051282051, 1.21875, 2),
    (599.03, 9046.274497423512, 7487.95294606084, 1.21875, 2),
    (601.78, 8955.0, 984.6935483870968, 0.32684509326845096, 2),
    (604.28, 8760.0, 1333.4032258064517, 1.5055187637969096, 2),
    (605.78, 8955.0, 1014.6935483870968, 0.32684509326845096, 2),
    (607.59, 9350.0, 1633.5967741935483, 0.8032979976442874, 2),
    (611.59, 9350.0, 1663.5967741935483, 0.8032979976442874, 2),
    (614.09, 9359.320575552709, 1584.1415863744621, 0.8032979976442874, 2),
    (616.59, 9350.0, 1663.5967741935483, 0.8032979976442874, 2),
    (618.70, 9350.0, 1663.5967741935483, 0.8032979976442874, 2),
    (619.70, 9510.0, 2602.4032258064517, 1.5055187637969096, 2),
    (621.74, 9115.0, 3666.9032258064517, 1.0163934426229508, 2),
    (624.24, 8680.0, 3737.3064516129034, 1.8276643990929706, 2),
    (625.74, 9115.0, 3666.9032258064517, 1.0163934426229508, 2),
    (628.24, 9075.008158657462, 3667.711078536359, 1.0163934426229508, 2),
    (630.74, 9154.991841342538, 3666.0953730765445, 1.0163934426229508, 2),
    (633.24, 9075.008158657462, 3667.711078536359, 1.0163934426229508, 2),
    (635.66, 9075.008158657462, 3667.711078536359, 1.0163934426229508, 2),
    (636.66, 9555.0, 4666.596774193548, 0.7302709069493521, 2),
    (639.16, 8600.0, 3677.3064516129034, 2.108843537414966, 2),
    (640.66, 9555.0, 4696.596774193548, 0.6937573616018845, 2),
    (643.16, 9635.0, 4696.596774193548, 0.6937573616018845, 2),
    (645.66, 9636.512712176129, 4656.625388154631, 0.6937573616018845, 2),
    (647.71, 9636.512712176129, 4656.625388154631, 0.6937573616018845, 2),
    (648.71, 9430.0, 5015.403225806452, 1.7792494481236205, 2),
    (651.08, 9510.0, 5885.6612903225805, 1.4657210401891252, 2),
    (660.67, 9350, 5776.5, 0.1, 0),
    (661.17, 5350, 4900, 0.1, 0),
    (663.67, 5350.0, 4980.0, 0.1, 0),
    (669.74, 5350, 4900, 0.1, 0),
    (672.24, 5350.0, 4980.0, 0.1, 0),
    (673.74, 5350.0, 4980.0, 0.1, 0),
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
    ((2250, 390.0), 'A SLAVE SCARED ROME', 7.64, (700, -170)),
    ((2225, 1528.0), 'SPARTACUS', 9.87, (700, 250)),
    ((2600, 2631.0), 'GLADIATORS', 21.28, (190, 250)),
    ((2225, 3376.0), 'KITCHEN KNIVES', 26.69, (190, -170)),
    ((2600, 4232.0), 'THRACE', 31.77, (700, 250)),
    ((2225, 5088.0), 'THE WRITERS DISAGREE', 36.28, (190, -170)),
    ((2225, 7679.0), 'PLUTARCH', 69.44, (700, -170)),
    ((3725, 390.0), 'MORE LIKE A GREEK', 77.70, (190, 250)),
    ((3350, 1216.0), 'CAPUA 73 BC', 88.13, (700, 250)),
    ((3350, 5953.5), 'VESUVIUS', 119.47, (700, 250)),
    ((3350, 7574.0), 'ROME', 134.01, (700, 250)),
    ((3725, 6898.0), 'SEVENTY THOUSAND MEN', 193.31, (190, 250)),
    ((4850, 623.5), 'IRON AND BRASS', 202.62, (350, 250)),
    ((4850, 4097.0), "APPIAN'S MAP", 240.93, (700, 250)),
    ((5225, 4908.0), 'THIRTY THOUSAND', 247.45, (-350, 250)),
    ((4850, 6515.0), 'THE ALPS', 260.75, (350, 250)),
    ((5600, 460.0), 'MOUNT GARGANUS', 274.85, (190, 400)),
    ((5600, 2136.5), 'FUNERAL GAMES', 296.58, (700, 250)),
    ((5600, 6137.0), 'MUTINA', 325.33, (350, -170)),
    ((5975, 3875.0), 'SULLA', 369.53, (190, -400)),
    ((5975, 4935.0), 'CRASSUS', 371.37, (700, -400)),
    ((6725, 4935.0), 'EIGHT LEGIONS', 371.37, (700, -170)),
    ((7100, 1210.5), 'RHEGIUM', 409.14, (700, 250)),
    ((7475, 5384.0), '300 FURLONGS', 442.56, (40, -170)),
    ((7850, 2020.5), 'PAESTUM', 476.70, (700, 250)),
    ((7475, 3107.5), 'POMPEY', 486.21, (700, 250)),
    ((7850, 5303.0), 'THE SILARUS', 503.37, (190, 250)),
    ((8225, 2823.0), 'SIX THOUSAND', 557.15, (190, 250)),
    ((8600, 3643.5), 'THE APPIAN WAY', 559.16, (700, 250)),
    ((8225, 7386.5), 'THE FIRST TRIUMVIRATE', 595.03, (190, -400)),
    ((9350, 1414.5), 'THE SLAVE COLLAR', 607.59, (350, 250)),
    ((9350, 4918.5), 'POMPEII', 648.71, (700, 250)),
]

# lines: A, B, t0, dur, kind — the red rope network (user rules
# 2026-11-29 + reference board-plan-reference.jpg): a hub-and-spoke tree,
# STRAIGHT ropes, barely crossing, drawn on the narration beat. The hub
# ropes run along the top red rail (y=150); the loop runs the perimeter.
LINES = [
    ((4700.2, 3926.0), (4475.0, 3926.0), 240.93, 1.2, 'rope'),
    ((4475.0, 3926.0), (4475.0, 150.0), 241.23, 1.2, 'rope'),
    ((4475.0, 150.0), (2975.0, 150.0), 241.53, 1.2, 'rope'),
    ((2975.0, 150.0), (2975.0, 1847.7), 241.83, 1.2, 'rope'),
    ((2975.0, 1847.7), (2880.0, 1847.7), 242.13, 1.2, 'rope'),
    ((5130.0, 4163.5), (5320.0, 4208.5), 312.86, 1.2, 'rope'),
    ((4959.4, 3926.0), (6079.7, 2175.0), 354.01, 1.2, 'rope'),
    ((5130.0, 4209.6), (5225.0, 4209.6), 503.37, 1.2, 'rope'),
    ((5225.0, 4209.6), (5225.0, 150.0), 503.67, 1.2, 'rope'),
    ((5225.0, 150.0), (7475.0, 150.0), 503.97, 1.2, 'rope'),
    ((7475.0, 150.0), (7475.0, 5190.4), 504.27, 1.2, 'rope'),
    ((7475.0, 5190.4), (7570.0, 5190.4), 504.57, 1.2, 'rope'),
    ((2600.0, 2026.0), (2600.0, 2526.0), 21.28, 1.2, 'rope'),
    ((2600.0, 2026.0), (2225.0, 2026.0), 31.77, 1.2, 'rope'),
    ((2225.0, 2026.0), (2225.0, 4016.0), 32.07, 1.2, 'rope'),
    ((2225.0, 4016.0), (2600.0, 4016.0), 32.37, 1.2, 'rope'),
    ((2600.0, 2026.0), (2225.0, 2026.0), 63.24, 1.2, 'rope'),
    ((2225.0, 2026.0), (2225.0, 6508.0), 63.54, 1.2, 'rope'),
    ((2225.0, 6508.0), (2600.0, 6508.0), 63.84, 1.2, 'rope'),
    ((2600.0, 2026.0), (2225.0, 2026.0), 69.44, 1.2, 'rope'),
    ((2225.0, 2026.0), (2225.0, 7380.0), 69.74, 1.2, 'rope'),
    ((2225.0, 7380.0), (2600.0, 7380.0), 70.04, 1.2, 'rope'),
    ((2880.0, 1411.5), (3070.0, 1332.5), 88.13, 1.2, 'rope'),
    ((2844.7, 2026.0), (3167.0, 2682.0), 107.49, 1.2, 'rope'),
    ((2708.0, 2026.0), (2975.0, 2026.0), 113.21, 1.2, 'rope'),
    ((2975.0, 2026.0), (2975.0, 4707.0), 113.51, 1.2, 'rope'),
    ((2975.0, 4707.0), (3289.3, 4707.0), 113.81, 1.2, 'rope'),
    ((2684.4, 2026.0), (2975.0, 2026.0), 119.47, 1.2, 'rope'),
    ((2975.0, 2026.0), (2975.0, 5767.0), 119.77, 1.2, 'rope'),
    ((2975.0, 5767.0), (3318.4, 5767.0), 120.07, 1.2, 'rope'),
    ((2661.8, 2026.0), (2975.0, 2026.0), 134.01, 1.2, 'rope'),
    ((2975.0, 2026.0), (2975.0, 7420.0), 134.31, 1.2, 'rope'),
    ((2975.0, 7420.0), (3330.9, 7420.0), 134.61, 1.2, 'rope'),
    ((2880.0, 1659.1), (3820.0, 2099.4), 157.52, 1.2, 'rope'),
    ((4570.0, 3936.5), (4380.0, 3827.5), 240.93, 1.2, 'rope'),
    ((4786.0, 4268.0), (4159.0, 5943.0), 240.93, 1.2, 'rope'),
    ((4850.0, 3926.0), (4475.0, 3926.0), 240.93, 1.2, 'rope'),
    ((4475.0, 3926.0), (4475.0, 997.0), 241.23, 1.2, 'rope'),
    ((4475.0, 997.0), (4850.0, 997.0), 241.53, 1.2, 'rope'),
    ((4850.0, 3926.0), (4850.0, 3426.0), 240.93, 1.2, 'rope'),
    ((4850.0, 4268.0), (4850.0, 6328.0), 260.75, 1.2, 'rope'),
    ((4885.3, 3926.0), (5225.0, 3926.0), 274.85, 1.2, 'rope'),
    ((5225.0, 3926.0), (5225.0, 670.0), 275.15, 1.2, 'rope'),
    ((5225.0, 670.0), (5556.7, 670.0), 275.45, 1.2, 'rope'),
    ((4915.4, 3926.0), (5225.0, 3926.0), 296.58, 1.2, 'rope'),
    ((5225.0, 3926.0), (5225.0, 2323.0), 296.88, 1.2, 'rope'),
    ((5225.0, 2323.0), (5528.7, 2323.0), 297.18, 1.2, 'rope'),
    ((5600.0, 4647.0), (5600.0, 5927.0), 325.33, 1.2, 'rope'),
    ((5600.0, 4647.0), (5225.0, 4647.0), 342.49, 1.2, 'rope'),
    ((5225.0, 4647.0), (5225.0, 7627.0), 342.79, 1.2, 'rope'),
    ((5225.0, 7627.0), (5600.0, 7627.0), 343.09, 1.2, 'rope'),
    ((6350.0, 2175.0), (6350.0, 3455.0), 369.53, 1.2, 'rope'),
    ((6350.0, 2175.0), (5975.0, 2175.0), 387.93, 1.2, 'rope'),
    ((5975.0, 2175.0), (5975.0, 6355.0), 388.23, 1.2, 'rope'),
    ((5975.0, 6355.0), (6350.0, 6355.0), 388.53, 1.2, 'rope'),
    ((6630.0, 1550.2), (6850.2, 1391.0), 409.14, 1.2, 'rope'),
    ((6630.0, 2165.0), (6973.4, 2671.0), 416.10, 1.2, 'rope'),
    ((6463.9, 2175.0), (7043.4, 4324.0), 427.80, 1.2, 'rope'),
    ((6410.2, 2175.0), (6725.0, 2175.0), 448.26, 1.2, 'rope'),
    ((6725.0, 2175.0), (6725.0, 6804.0), 448.56, 1.2, 'rope'),
    ((6725.0, 6804.0), (7070.1, 6804.0), 448.86, 1.2, 'rope'),
    ((6630.0, 1500.9), (6725.0, 1500.9), 459.89, 1.2, 'rope'),
    ((6725.0, 1500.9), (6725.0, 150.0), 460.19, 1.2, 'rope'),
    ((6725.0, 150.0), (7475.0, 150.0), 460.49, 1.2, 'rope'),
    ((7475.0, 150.0), (7475.0, 559.0), 460.79, 1.2, 'rope'),
    ((7475.0, 559.0), (7678.1, 559.0), 461.09, 1.2, 'rope'),
    ((6630.0, 1802.5), (7570.0, 1970.5), 476.70, 1.2, 'rope'),
    ((6630.0, 2005.4), (6725.0, 2005.4), 486.21, 1.2, 'rope'),
    ((6725.0, 2005.4), (6725.0, 150.0), 486.51, 1.2, 'rope'),
    ((6725.0, 150.0), (7475.0, 150.0), 486.81, 1.2, 'rope'),
    ((7475.0, 150.0), (7475.0, 2854.6), 487.11, 1.2, 'rope'),
    ((7475.0, 2854.6), (7570.0, 2854.6), 487.41, 1.2, 'rope'),
    ((7850.0, 5513.0), (7850.0, 7573.0), 529.52, 1.2, 'rope'),
    ((7888.5, 5093.0), (8565.8, 1403.0), 535.79, 1.2, 'rope'),
    ((7944.9, 5093.0), (8518.4, 3824.0), 559.16, 1.2, 'rope'),
    ((8125.8, 5093.0), (8320.0, 4945.2), 569.20, 1.2, 'rope'),
    ((7925.6, 5513.0), (8532.9, 7200.0), 595.03, 1.2, 'rope'),
    ((7931.0, 5093.0), (8225.0, 5093.0), 607.59, 1.2, 'rope'),
    ((8225.0, 5093.0), (8225.0, 150.0), 607.89, 1.2, 'rope'),
    ((8225.0, 150.0), (8975.0, 150.0), 608.19, 1.2, 'rope'),
    ((8975.0, 150.0), (8975.0, 1799.0), 608.49, 1.2, 'rope'),
    ((8975.0, 1799.0), (9201.7, 1799.0), 608.79, 1.2, 'rope'),
    ((7961.8, 5093.0), (8225.0, 5093.0), 619.70, 1.2, 'rope'),
    ((8225.0, 5093.0), (8225.0, 150.0), 620.00, 1.2, 'rope'),
    ((8225.0, 150.0), (8975.0, 150.0), 620.30, 1.2, 'rope'),
    ((8975.0, 150.0), (8975.0, 2672.0), 620.60, 1.2, 'rope'),
    ((8975.0, 2672.0), (9250.7, 2672.0), 620.90, 1.2, 'rope'),
    ((8130.0, 5231.2), (8225.0, 5231.2), 648.71, 1.2, 'rope'),
    ((8225.0, 5231.2), (8225.0, 150.0), 649.01, 1.2, 'rope'),
    ((8225.0, 150.0), (8975.0, 150.0), 649.31, 1.2, 'rope'),
    ((8975.0, 150.0), (8975.0, 4990.3), 649.61, 1.2, 'rope'),
    ((8975.0, 4990.3), (9070.0, 4990.3), 649.91, 1.2, 'rope'),
    ((8130.0, 5391.4), (9070.0, 5688.1), 651.08, 1.2, 'rope'),
    ((9077.5, 5605.0), (10500.0, 5605.0), 651.08, 1.2, 'rope'),
    ((10500.0, 5605.0), (10500.0, 8080.0), 651.38, 1.2, 'rope'),
    ((10500.0, 8080.0), (2150.0, 8080.0), 651.68, 1.2, 'rope'),
    ((2150.0, 8080.0), (2150.0, 1704.2), 651.98, 1.2, 'rope'),
    ((2150.0, 1704.2), (2880.0, 1704.2), 652.28, 1.2, 'rope'),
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
    ((2600, 1229.2), 95, 120, 9.87, 0.5),
    ((6350, 1710.2), 110, 130, 354.01, 0.5),
    ((7850, 3075.1), 100, 120, 486.21, 0.5),
    ((8600, 4674.9), 120, 140, 569.20, 0.5),
    ((6350, 3833.0), 110, 130, 369.53, 0.5),
    ((8600, 7386.5), 150, 120, 595.03, 0.5),
    ((2600, 7631.2), 110, 130, 69.44, 0.5),
    ((3350, 3024.7), 120, 110, 107.49, 0.5),
    ((9350, 5701.0), 150, 110, 651.08, 0.5),
    ((9350, 1414.5), 130, 90, 607.59, 0.5),
    ((4850, 601.1), 120, 100, 202.62, 0.5),
    ((3350, 5916.2), 140, 100, 119.47, 0.5),
    ((2600, 2631.0), 150, 120, 21.28, 0.5),
    ((3350, 4987.0), 130, 90, 113.21, 0.5),
    ((4100, 3667.0), 140, 110, 164.18, 0.5),
    ((4100, 6100.5), 150, 120, 192.71, 0.5),
    ((4850, 3241.5), 140, 110, 222.70, 0.5),
    ((7100, 2820.2), 140, 100, 416.10, 0.5),
    ((7100, 4534.0), 150, 110, 427.80, 0.5),
    ((3350, 7574.0), 150, 120, 134.01, 0.5),
    ((7850, 2020.5), 140, 110, 476.70, 0.5),
    ((7850, 5303.0), 140, 110, 503.37, 0.5),
    ((7850, 7738.5), 140, 110, 529.52, 0.5),
    ((8600, 1216.5), 140, 110, 535.79, 0.5),
    ((9350, 2485.5), 140, 110, 619.70, 0.5),
    ((9350, 4918.5), 150, 120, 648.71, 0.5),
]
# xmarks: endpoint-growing red X (centre, hw, hh, t0, dur). Centres/sizes are
# measured off the paper cards' Courier Prime Bold text metrics with PIL.
# Word-level X, never dashes. Exactly 2 in the whole film.
XMARKS = [((6233.0, 5629.5), 97.0, 18.0, 381.72, .9),   # "DECIMATION" ("decimation" 381.72)
          ((4035.1, 6812.5), 149.1, 18.0, 193.31, .9)]   # "SEVENTY THOUSAND" ("seventy" 193.31)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [((4646.0, 4842.2), (4906.9, 4842.2), 247.45, .5),   # THIRTY THOUSAND ("thirty" 247.45, card landing)
              ((8396.0, 2757.2), (8604.7, 2757.2), 557.15, .5),   # SIX THOUSAND ("six" 557.15, card landing)
              ((6896.0, 5364.0), (7083.1, 5364.0), 442.56, .5)]   # 300 FURLONGS ("three" 442.56, card landing)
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
        d.line([a, b], fill=RED+(230,), width=max(2, int(4*z)))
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
    add(make_paper([('A SLAVE SCARED', 29), ('ROME TO DEATH', 29)], 480, 280), 2600, 390.0, 2, 7.64)
    add(make_card(IMG['foyatier_spartacus'], 560), 2600, 1528.0, -2, 9.87)
    add(make_card(IMG['borghese_scene'], 560), 2600, 2631.0, -2, 21.28)
    add(make_paper([('SEVENTY MEN', 29), ('KITCHEN KNIVES', 26)], 480, 280), 2600, 3376.0, 2, 26.69)
    add(make_card(IMG['thrace_map'], 560), 2600, 4232.0, -2, 31.77)
    add(make_paper([('WHO WAS HE?', 29), ('THE WRITERS DISAGREE', 22)], 480, 280), 2600, 5088.0, 2, 36.28)
    add(make_paper([('SOLDIER · DESERTER', 26), ('ROBBER', 29)], 480, 280), 2600, 5868.0, -2, 53.71)
    add(make_card(IMG['ludus_magnus'], 560), 2600, 6694.0, -2, 63.24)
    add(make_card(IMG['plutarch_delphi'], 560), 2600, 7679.0, -2, 69.44)
    add(make_paper([('MORE LIKE A GREEK', 26), ('THAN A THRACIAN', 26)], 480, 280), 3350, 390.0, -2, 77.70)
    add(make_card(IMG['capua_amphitheatre'], 560), 3350, 1216.0, -2, 88.13)
    add(make_paper([('TWO HUNDRED PLOTTED', 26), ('SEVENTY ESCAPED', 26)], 480, 280), 3350, 2042.0, 2, 96.49)
    add(make_card(IMG['dying_gaul'], 560), 3350, 3054.5, -2, 107.49)
    add(make_paper([('SPARTACUS · CRIXUS', 26), ('OENOMAUS', 29)], 480, 280), 3350, 4067.0, -2, 108.10)
    add(make_card(IMG['gladius'], 560), 3350, 4987.0, 2, 113.21)
    add(make_card(IMG['vesuvius'], 560), 3350, 5953.5, -2, 119.47)
    add(make_paper([('BURIED POMPEII', 29), ('152 YEARS LATER', 26)], 480, 280), 3350, 6780.0, 2, 128.14)
    add(make_card(IMG['forum'], 560), 3350, 7574.0, -2, 134.01)
    add(make_paper([('THREE THOUSAND', 29), ('MILITIAMEN', 29)], 480, 280), 4100, 390.0, 2, 140.14)
    add(make_paper([('LADDERS OF', 29), ('WILD VINES', 29)], 480, 280), 4100, 1170.0, -2, 152.63)
    add(make_card(IMG['vesuvius_crater'], 560), 4100, 2230.5, -2, 157.52)
    # ---- CH 2 THE ARMY ----
    add(make_card(IMG['trajan_legion'], 560), 4100, 3667.0, -2, 164.18)
    add(make_paper([('VARINIUS BEATEN', 29), ('AGAIN AND AGAIN', 26)], 480, 280), 4100, 4523.0, -2, 166.42)
    add(make_paper([('HIS HORSE', 29), ('HIS RODS AND AXES', 22)], 480, 280), 4100, 5303.0, 2, 175.15)
    add(make_card(IMG['trajan_battle'], 560), 4100, 6100.5, -2, 192.71)
    add(make_paper([('SEVENTY THOUSAND', 29), ('MEN', 29)], 480, 280), 4100, 6898.0, -2, 193.31)
    add(make_paper([('THE NUMBERS', 29), ('ARE INFLATED', 26)], 480, 280), 4100, 7678.0, 2, 198.18)
    add(make_card(IMG['gladiator_helmet'], 560), 4850, 623.5, -2, 202.62)
    add(make_paper([('NO GOLD, NO SILVER', 26), ('ONLY IRON AND BRASS', 22)], 480, 280), 4850, 1637.0, 2, 206.81)
    add(make_paper([('NOLA · NUCERIA', 29), ('THURII · METAPONTUM', 22)], 480, 280), 4850, 2417.0, -2, 220.21)
    add(make_card(IMG['metaponto'], 560), 4850, 3241.5, -2, 222.70)
    add(make_card(IMG['spartacus_map'], 560, crop=tuple([0, 290, 483, 585])), 4850, 4097.0, -2, 240.93)
    add(make_paper([('THIRTY THOUSAND', 29), ('BREAK AWAY', 26)], 480, 280), 4850, 4908.0, 2, 247.45)
    add(make_paper([('WHY DID THEY SPLIT?', 26), ('THE WRITERS DISAGREE', 22)], 480, 280), 4850, 5688.0, -2, 253.43)
    add(make_card(IMG['alps'], 560), 4850, 6515.0, -2, 260.75)
    add(make_paper([('MOUNT GARGANUS', 29), ('72 BC', 32)], 480, 280), 4850, 7342.0, -2, 274.06)
    add(make_card(IMG['gargano_coast'], 560), 5600, 460.0, -2, 274.85)
    add(make_paper([('THREE HUNDRED PRISONERS', 22), ('MADE TO FIGHT', 26)], 480, 280), 5600, 1310.0, 2, 292.91)
    add(make_card(IMG['gladiator_mosaic'], 560), 5600, 2136.5, -2, 296.58)
    # ---- CH 3 THE MARCH NORTH ----
    add(make_paper([('LENTULUS BROKEN', 29)], 480, 280), 5600, 3263.0, -2, 306.40)
    add(make_card(IMG['appian_road'], 560), 5600, 4275.0, -2, 312.86)
    add(make_paper([('CASSIUS BARELY', 29), ('ESCAPED', 29)], 480, 280), 5600, 5287.0, 2, 322.36)
    add(make_card(IMG['modena'], 560), 5600, 6137.0, -2, 325.33)
    add(make_paper([('THE ARMY', 29), ('TURNED BACK', 26)], 480, 280), 5600, 6987.0, -2, 335.28)
    add(make_card(IMG['colosseum'], 560), 5600, 7828.0, -2, 342.49)
    add(make_paper([('MARCH ON ROME?', 29), ('OR ESCAPE?', 26)], 480, 280), 6350, 390.0, 2, 346.05)
    # ---- CH 4 CRASSUS ----
    add(make_card(IMG['crassus'], 560), 6350, 1752.5, -2, 354.01)
    add(make_paper([('THE RICHEST MAN', 29), ('IN ROME', 29)], 480, 280), 6350, 2815.0, 2, 355.10)
    add(make_card(IMG['sulla'], 560), 6350, 3875.0, -2, 369.53)
    add(make_paper([('EIGHT LEGIONS', 29)], 480, 280), 6350, 4935.0, -2, 371.37)
    add(make_paper([('DECIMATION', 29), ('ONE MAN IN TEN', 26)], 480, 280), 6350, 5715.0, 2, 381.72)
    add(make_card(IMG['curia_julia'], 560), 6350, 6728.5, -2, 387.93)
    add(make_paper([('DID IT REALLY HAPPEN?', 22), ('PLUTARCH ONLY', 26)], 480, 280), 6350, 7742.0, -2, 388.58)
    add(make_paper([('AFRAID OF HIM', 29), ('BEFORE THEY FOUGHT', 22)], 480, 280), 7100, 390.0, 2, 403.59)
    add(make_card(IMG['reggio'], 560), 7100, 1210.5, -2, 409.14)
    add(make_paper([('TWO THOUSAND MEN', 29), ('FOR SICILY', 26)], 480, 280), 7100, 2031.0, 2, 414.36)
    add(make_card(IMG['etna'], 560), 7100, 2857.5, 2, 416.10)
    add(make_paper([('THE PIRATES TOOK', 29), ('THE MONEY', 26)], 480, 280), 7100, 3684.0, -2, 422.59)
    add(make_card(IMG['messina_strait'], 560), 7100, 4534.0, -2, 427.80)
    add(make_paper([('A DITCH', 29), ('300 FURLONGS', 26)], 480, 280), 7100, 5384.0, -2, 442.56)
    add(make_paper([('FIFTEEN FEET WIDE', 26), ('FIFTEEN FEET DEEP', 26)], 480, 280), 7100, 6164.0, 2, 444.31)
    add(make_card(IMG['messina_dinnammare'], 560), 7100, 7014.0, 2, 448.26)
    add(make_paper([('A SNOWY', 29), ('WINTER NIGHT', 26)], 480, 280), 7100, 7864.0, -2, 459.46)
    add(make_card(IMG['falzarego_snow'], 560), 7850, 404.5, -2, 459.89)
    add(make_paper([('GANNICUS AND CASTUS', 26), ('SPLIT OFF', 26)], 480, 280), 7850, 1199.0, -2, 471.91)
    add(make_card(IMG['paestum_athena'], 560), 7850, 2020.5, -2, 476.70)
    add(make_card(IMG['pompey'], 560), 7850, 3107.5, -2, 486.21)
    add(make_paper([('FINISH IT BEFORE', 29), ('POMPEY ARRIVES', 26)], 480, 280), 7850, 4153.0, 2, 496.13)
    # ---- CH 5 THE END ----
    add(make_card(IMG['sele_river'], 560), 7850, 5303.0, -2, 503.37)
    add(make_paper([('HE KILLED HIS OWN HORSE', 22)], 480, 280), 7850, 6153.0, 2, 512.16)
    add(make_paper([('WOUNDED IN THE LEG', 26), ('FIGHTING ON HIS KNEES', 22)], 480, 280), 7850, 6933.0, -2, 521.86)
    add(make_card(IMG['paestum_hera'], 560), 7850, 7738.5, -2, 529.52)
    add(make_paper([('HIS BODY', 29), ('WAS NEVER FOUND', 26)], 480, 280), 8600, 390.0, 2, 530.58)
    add(make_card(IMG['trajan_111'], 560), 8600, 1216.5, -2, 535.79)
    add(make_paper([('TENS OF THOUSANDS?', 26), ('OR FIVE TO TEN', 26)], 480, 280), 8600, 2043.0, -2, 537.69)
    add(make_paper([('SIX THOUSAND', 29), ('CRUCIFIED', 29)], 480, 280), 8600, 2823.0, 2, 557.15)
    add(make_card(IMG['appian_way'], 560), 8600, 3643.5, -2, 559.16)
    add(make_card(IMG['pompey_louvre'], 560), 8600, 4732.0, -2, 569.20)
    add(make_paper([('FIVE THOUSAND', 29), ('FUGITIVES', 29)], 480, 280), 8600, 5780.0, -2, 571.06)
    add(make_paper([('CONSULS TOGETHER', 29), ('70 BC', 32)], 480, 280), 8600, 6560.0, 2, 586.86)
    add(make_card(IMG['triumvirate'], 560), 8600, 7386.5, -2, 595.03)
    add(make_paper([('ROME HAD WON', 29)], 480, 280), 9350, 390.0, -2, 601.78)
    add(make_card(IMG['slave_collar'], 560), 9350, 1414.5, -2, 607.59)
    add(make_card(IMG['kazanlak'], 560), 9350, 2485.5, -2, 619.70)
    add(make_paper([('NO WRITINGS', 29), ('NO STATUES OF HIS OWN', 22)], 480, 280), 9350, 3312.0, -2, 621.74)
    add(make_paper([("THE ANCIENT WRITERS'", 26), ('NUMBERS', 29)], 480, 280), 9350, 4092.0, -2, 636.66)
    add(make_card(IMG['pompeii_ruins'], 560), 9350, 4918.5, -2, 648.71)
    add(make_card(IMG['barrias_spartacus'], 560, crop=tuple([0, 0, 2448, 1500])), 9350, 5776.5, -2, 651.08)
    add(make_paper([('WE REMEMBER', 29), ('THE SLAVE', 26)], 480, 280), 9350, 6588.0, 2, 669.81)
    add(make_paper([('SPARTACUS:', 32), ('THE SLAVE WHO SCARED', 22), ('ROME TO DEATH', 26)], 480, 280), 9350, 7368.0, -2, 671.17)
    # Four KILLED stamps in this film (Vesuvius 170.28, map 276.01,
    # Sele 525.91, Appian Way 564.63); the shake block fires once at
    # each stamp time (SHAKE_TIMES == (170.28, 276.01, 525.91, 564.63)).
    return [
            (make_stamp("KILLED"), (3350, 5953.5), -12, 170.28, None),
            (make_stamp("KILLED"), (4850, 4097.0), -12, 276.01, None),
            (make_stamp("KILLED"), (7850, 5303.0), -12, 525.91, None),
            (make_stamp("KILLED"), (8600, 3643.5), -12, 564.63, None),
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
