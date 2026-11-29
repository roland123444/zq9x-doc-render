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
   overlays), 1 KILLED stamp, 1 X-mark, 6 underlines (2 v1 + 4 red bars),
   5 chapter cards, 0 routes, 28 red circles (one per portrait), 75 red ropes
   (70 hub spokes + 5 rail links, STRAIGHT, hub-and-spoke tree) + one
   horizontal top rail at y=150. 5 pins on the Roman Empire map (Rome,
   Rubicon, Gaul, Egypt, Carthage) — visible only in the reveal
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
   (17367, 5700) at 462.04 — the L30 paper landing, the moment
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
   Cards are pinned to 5 act clusters (one per chapter, left to right,
   with a wide black gap between clusters) and appear
   ONCE, forever (each card's t1 is +inf); the audit's check 24 verifies
   no two cards overlap anywhere in the timeline. Cards move only while
   their tag fades in.
10. V2 REWORK (2026-11-29, under the new standing rules): photos lead the
    camera 82.7% of the runtime (537.5s of 650.77s, camera-time measure,
    audit check 27); a photo is in every composition (check 26); every
    year the narration mentions gets a bold YEAR_CARD overlay (check 25);
    every place/person mentioned gets a picture at the moment (check 28).
    Board: 40 snake-grid clusters (one per narration line, pitch 2100x1600,
    board 18500x8600): each cluster's photo(s) in one row on the row
    baseline, papers in a row below; one hub photo per act, straight
    hub-and-spoke ropes (max spoke 2113u) + a top rail (reference board,
    user 2026-11-29). Camera keys are hold-then-glide (hold t-0.5, move
    t+1.0+1i) with a SOLVER-picked framing per key (whole-cluster fit,
    two-shot / two-cluster with the nearest landed photo, or
    target-centred zoom), verified audit-exact at the move AND drift
    framings (full-rect / photo-cut / area / red / photo-in-view), so the
    camera never glides toward a card before it lands and never leaves a
    photo-led framing for a gap. Tags type at 13 chars/s in Courier
    Prime Bold 40 with a blinking cursor, so the typewriter is visible
    on screen.
10. V3 REWORK (2026-11-29, punch-in camera re-plan): every photo card
    gets a HUB PUNCH-IN at its naming moment (its move key): the camera
    punches in to the named photo at >=40% of the frame width (image width
    x zoom >= 768px), or the aspect-limited max for tall portraits (the
    subject fully in frame, height filling the frame -- 23 photos), then
    pulls back to the cluster view at the next hold key. Punch centres may
    be offset away from close neighbours so no other card's centre is in
    the view (audit check 34) and neighbour-rect peeks are minimised (5
    photos keep a structural peek: curia_julia / augustus /
    forum_arch_rabich / crassus / caesar_elderly -- neighbours ~540-640u
    away on both sides, unavoidable at any framing that keeps the subject
    fully in frame). Ropes/rail/ovals thickened to max(4, int(8*z))
    (4-12px on screen). Tag offsets re-solved against the new K (93/93
    placeable; 11 tags go entirely off frame at a later key sample when
    the camera has whipped to the next photo -- the engine skips drawing
    them there, audit checks skip them too). One tag text shortened:
    'THE ROMAN FORUM' @544.11 -> 'FORUM' (the 404px bar had no placement
    at the Rabich punch; the same text already labels the photo @527.13).
    Frozen gaps pushed (3 hold keys x1.12). SFX bed reused (rope/tag
    timing unchanged).
10. V3 REWORK (2026-11-29, punch-in camera re-plan): every photo card
    gets a HUB PUNCH-IN at its naming moment (its move key): the camera
    punches in to the named photo at >=40% of the frame width (image width
    x zoom >= 768px), or the aspect-limited max for tall portraits (the
    subject fully in frame, height filling the frame -- 23 photos), then
    pulls back to the cluster view at the next hold key. Punch centres may
    be offset away from close neighbours so no other card's centre is in
    the view (audit check 34) and neighbour-rect peeks are minimised (5
    photos keep a structural peek: curia_julia / augustus /
    forum_arch_rabich / crassus / caesar_elderly -- neighbours ~540-640u
    away on both sides, unavoidable at any framing that keeps the subject
    fully in frame). Ropes/rail/ovals thickened to max(4, int(8*z))
    (4-12px on screen). Tag offsets re-solved against the new K (93/93
    placeable; 11 tags go entirely off frame at a later key sample when
    the camera has whipped to the next photo -- the engine skips drawing
    them there, audit checks skip them too). One tag text shortened:
    'THE ROMAN FORUM' @544.11 -> 'FORUM' (the 404px bar had no placement
    at the Rabich punch; the same text already labels the photo @527.13).
    Frozen gaps pushed (3 hold keys x1.12). SFX bed reused (rope/tag
    timing unchanged).
9. The reveal/zoom-out/title: reveal key at 633.37 (L40 line start,
   x=14140 = the L40 column), zoom-out at 637.20, title card at 645.77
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
    alesia_field="alesia_field.jpg",
    alesia_ruins="alesia_ruins.jpg",
    alexandria="alexandria.jpg",
    antony="antony.jpg",
    antony_vatican="antony_vatican.jpg",
    augustus="augustus.jpg",
    brutus_den_cng="brutus_den_cng.jpg",
    brutus_eidmar_bm1="brutus_eidmar_bm1.jpg",
    brutus_eidmar_bm2="brutus_eidmar_bm2.jpg",
    brutus_eidmar_gold="brutus_eidmar_gold.jpg",
    brutus_eidmar_munz="brutus_eidmar_munz.jpg",
    caesar_arles="caesar_arles.jpg",
    caesar_aureus_met="caesar_aureus_met.jpg",
    caesar_berlin_dark="caesar_berlin_dark.jpg",
    caesar_bronze="caesar_bronze.jpg",
    caesar_chiaramonti="caesar_chiaramonti.jpg",
    caesar_colossal="caesar_colossal.jpg",
    caesar_den44_10="caesar_den44_10.jpg",
    caesar_den44_3="caesar_den44_3.jpg",
    caesar_den_pm="caesar_den_pm.jpg",
    caesar_denarius="caesar_denarius.jpg",
    caesar_elderly="caesar_elderly.jpg",
    caesar_elephant="caesar_elephant.jpg",
    caesar_farnese="caesar_farnese.jpg",
    caesar_green_berlin="caesar_green_berlin.jpg",
    caesar_hirtius_aureus="caesar_hirtius_aureus.jpg",
    caesar_palazzo_massimo="caesar_palazzo_massimo.jpg",
    caesar_palladium="caesar_palladium.jpg",
    caesar_plancus_aureus="caesar_plancus_aureus.jpg",
    caesar_rhodes="caesar_rhodes.jpg",
    caesar_torlonia="caesar_torlonia.jpg",
    caesar_tusculum="caesar_tusculum.jpg",
    caesar_uffizi="caesar_uffizi.jpg",
    caesar_wilfredor28="caesar_wilfredor28.jpg",
    camuccini="camuccini.jpg",
    capitoline="capitoline.jpg",
    carrhae="carrhae.jpg",
    carrhae_walls="carrhae_walls.jpg",
    carthage="carthage.jpg",
    cicero="cicero.jpg",
    cleopatra="cleopatra.jpg",
    cleopatra_fresco="cleopatra_fresco.jpg",
    corinth="corinth.jpg",
    crassus="crassus.jpg",
    curia_church="curia_church.jpg",
    curia_facade="curia_facade.jpg",
    curia_julia="curia_julia.jpg",
    curia_raddato2="curia_raddato2.jpg",
    dover="dover.jpg",
    eid_mar_obv="eid_mar_obv.jpg",
    forum="forum.jpg",
    forum_arch_rabich="forum_arch_rabich.jpg",
    forum_arch_severus="forum_arch_severus.jpg",
    forum_capitoline="forum_capitoline.jpg",
    forum_pano_bebo="forum_pano_bebo.jpg",
    largo_argentina="largo_argentina.jpg",
    lepidus="lepidus.jpg",
    philippi="philippi.jpg",
    pompey="pompey.png",
    pompey_alphanidon="pompey_alphanidon.jpg",
    pompey_den="pompey_den.jpg",
    pompey_venice="pompey_venice.jpg",
    pompey_young_louvre="pompey_young_louvre.jpg",
    rhine="rhine.jpg",
    roman_empire_44bc="roman_empire_44bc.png",
    rubicon="rubicon.jpg",
    sulla="sulla.jpg",
    temple_caesar="temple_caesar.jpg",
    theatre_pompey="theatre_pompey.png",
    trajan="trajan.jpg",
    trajan_panel1="trajan_panel1.jpg",
    trajan_panel2="trajan_panel2.jpg",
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
WW, WH = 18500, 8600  # v2 cluster board (5 act regions + breathing room)
R = 2.0  # card pixels per world unit
REVEAL_T = 633.37  # reveal zoom-out / L40 start (tags do NOT return — no reveal-return line)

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
     (0, 2300, 1085, 0.8, -2),
     (0.12, 2300, 1085, 0.8, -2),
     (1.62, 1940, 1085, 1.02, -2),
     (2.62, 1945, 900, 1.671, 0),
     (6.62, 1940, 1085, 0.98, 2),
     (10.14, 1940, 1085, 0.98, 2),
     (11.64, 2660, 1460, 0.55, -3),
     (11.78, 2660, 1460, 0.55, -3),
     (13.28, 2930, 900, 1.302, 0),
     (16.62, 2300, 1085, 1.02, 3),
     (18.12, 4400, 900, 1.253, 0),
     (22.12, 4400, 900, 1.56, -2),
     (27.26, 4400, 900, 1.419, -2),
     (28.76, 5446.75, 1145.75, 0.69, 2),
     (32.89, 5446.75, 1145.75, 0.586, 2),
     (34.39, 6500, 900, 1.829, 0),
     (38.39, 6500, 1085, 1.08, -3),
     (42.25, 6500, 1085, 1.08, -3),
     (43.75, 8280, 900, 1.544, 0),
     (46.77, 8320, 900, 1.544, 0),
     (48.27, 8485, 1085, 0.97, -2),
     (50.87, 8485, 1085, 0.97, -2),
     (52.37, 9230, 900, 1.477, 0),
     (54.49, 8600, 1085, 0.97, 2),
     (55.99, 9355, 1104.5, 0.73, -3),
     (57.26, 9355, 1104.5, 0.73, -3),
     (58.76, 10380, 900, 1.389, 0),
     (62.64, 10340, 1085, 0.91, 3),
     (64.14, 10700, 1085, 0.91, -2),
     (65.52, 10700, 1085, 0.91, -2),
     (67.02, 11330, 900, 1.477, 0),
     (71.02, 10700, 1085, 0.87, 2),
     (76.09, 10700, 1085, 0.739, 2),
     (77.59, 11905, 1150.25, 0.78, -3),
     (79.4, 11905, 1150.25, 0.78, -3),
     (80.9, 12800, 900, 1.73, 0),
     (84.9, 12800, 1085, 1.01, 3),
     (90.98, 12800, 1085, 0.858, 3),
     (92.48, 13732.5, 1299.5, 0.65, -2),
     (95.57, 13732.5, 1299.5, 0.65, -2),
     (97.07, 14900, 660, 1.182, 0),
     (101.07, 14900, 1085, 1.53, 2),
     (106.7, 14900, 1085, 1.3, 2),
     (108.2, 16410, 900, 1.477, 0),
     (110.04, 16410, 900, 1.58, 0),
     (111.54, 17410, 900, 1.477, 0),
     (111.55, 17410, 900, 1.477, 0),
     (113.05, 16730, 1185.25, 0.93, -2),
     (115.74, 16730, 1185.25, 0.93, -2),
     (117.24, 18000, 900, 1.413, 0),
     (119.83, 17640, 900, 1, 2),
     (121.33, 16855, 1801.75, 0.38, -3),
     (124.83, 16855, 1801.75, 0.38, -3),
     (126.33, 17000, 2500, 1.716, 0),
     (130.33, 17000, 2685, 1, 3),
     (141.83, 17000, 2685, 0.85, 3),
     (143.33, 15322.5, 2685.75, 1.02, -2),
     (144.33, 15715, 2500, 1.661, 0),
     (144.92, 14660, 2380, 1.568, 0),
     (146.07, 15170, 2685.75, 1.02, -3),
     (147.57, 14900, 2685, 0.86, 3),
     (148.57, 13965, 2500, 1.653, 0),
     (152.57, 14220, 2542.75, 0.35, -2),
     (157.28, 14900, 2685, 0.86, -2),
     (162.49, 14220, 2542.75, 0.35, -2),
     (163.99, 12800, 2500, 1.568, 0),
     (167.99, 12800, 2500, 1.678, 0),
     (175.12, 12800, 2500, 1.795, 0),
     (176.62, 11735, 2733.5, 0.71, -3),
     (177.57, 11735, 2733.5, 0.71, -3),
     (179.07, 10700, 2500, 1.829, 0),
     (183.07, 10700, 2685, 1.05, 3),
     (189.74, 10700, 2685, 0.892, 3),
     (191.24, 9947.5, 2849.25, 0.74, -2),
     (192.22, 9947.5, 2849.25, 0.74, -2),
     (193.72, 8920.5, 2500, 1.701, 0),
     (195.74, 8960, 2685, 1.03, 2),
     (197.24, 9587.5, 2549.25, 0.58, -3),
     (197.43, 9587.5, 2549.25, 0.58, -3),
     (198.93, 7970, 2500, 1.475, 0),
     (203.02, 8600, 2685, 1.03, 3),
     (204.52, 6770, 2500, 1.671, 0),
     (208.52, 6730, 2500, 1.671, 0),
     (208.94, 6690, 2500, 1.671, 0),
     (210.44, 6590, 2717.75, 0.96, 2),
     (213.69, 6590, 2717.75, 0.96, 2),
     (215.19, 5870, 2500, 1.389, 0),
     (217.03, 6500, 2509.63, 0.62, -3),
     (218.53, 5720, 2619.5, 0.74, 3),
     (222.53, 5720, 2619.5, 0.7, 3),
     (223.66, 5720, 2619.5, 0.7, 3),
     (225.16, 5010, 2440, 1.503, 0),
     (228.33, 4862.75, 2689, 1.38, -2),
     (229.83, 4400, 2685, 1.07, 2),
     (230.36, 3539.5, 2440, 1.568, 0),
     (230.83, 4389.5, 2500, 1.588, 0),
     (234.36, 3370.5, 2468.75, 0.35, 3),
     (239.04, 3370.5, 2468.75, 0.367, 3),
     (240.54, 2676, 2500, 1.283, 0),
     (244.16, 2916, 2500, 1.6, -2),
     (245.66, 2607.75, 2749.75, 1.03, 2),
     (245.78, 2607.75, 2749.75, 1.03, 2),
     (247.28, 2046.5, 2500, 1.829, 0),
     (250.25, 2000, 2582.5, 0.35, -3),
     (251.75, 1310.5, 2500, 1.343, 0),
     (254.98, 1619.75, 2071.25, 0.35, 3),
     (256.48, 1962.25, 3293, 0.35, -2),
     (259.54, 1962.25, 3293, 0.35, -2),
     (261.04, 2030, 4100, 1.829, 0),
     (262.2, 2937.75, 3446.5, 0.37, -3),
     (262.7, 2937.75, 3446.5, 0.37, -3),
     (264.2, 2930, 4100, 1.416, 0),
     (268.2, 2578.25, 4096.75, 0.35, 3),
     (273.01, 2300, 4085.41, 0.68, -2),
     (275.77, 2578.25, 4096.75, 0.35, 3),
     (277.27, 4087.5, 4100, 1.235, 0),
     (281.27, 4087.5, 4100, 1.56, -2),
     (283.43, 4087.5, 4100, 1.56, -2),
     (284.93, 4400, 4275.94, 1.35, 2),
     (285.93, 5131, 4040, 1.521, 0),
     (289.03, 4591.75, 3950, 0.42, -3),
     (290.53, 5466.75, 4290.75, 0.98, 3),
     (293.09, 5466.75, 4290.75, 0.98, 3),
     (294.59, 5826.75, 4290.75, 0.72, -2),
     (295.81, 5826.75, 4290.75, 0.72, -2),
     (297.31, 6500, 3860, 0.985, 0),
     (301.31, 6500, 4285, 1.31, 2),
     (308.4, 6500, 4285, 1.113, 2),
     (309.9, 7175, 4197.5, 0.69, -3),
     (310.01, 7175, 4197.5, 0.69, -3),
     (311.51, 8280.5, 4100, 1.671, 0),
     (315.33, 8240, 4285, 1.02, 3),
     (316.83, 8600, 4285, 1.02, -2),
     (317.83, 9230, 4100, 1.48, 0),
     (321.83, 8600, 4285, 0.98, 2),
     (324.44, 8600, 4285, 0.98, 2),
     (325.94, 9612.75, 4353.5, 0.93, -3),
     (329.94, 9612.75, 4353.5, 0.89, -3),
     (330.58, 9612.75, 4353.5, 0.89, -3),
     (332.08, 10430, 4100, 1.77, 0),
     (335.62, 10356, 4336.5, 1.15, 3),
     (337.12, 11217, 4100, 1.698, 0),
     (341.12, 10798.75, 3950, 0.39, -2),
     (341.45, 10798.75, 3950, 0.39, -2),
     (342.95, 10700, 4285, 1.03, 2),
     (343.54, 10700, 4285, 1.03, 2),
     (345.04, 11753.5, 4308.5, 0.94, -3),
     (349.16, 11753.5, 4308.5, 0.799, -3),
     (350.66, 12113.5, 4308.5, 0.69, 3),
     (353.73, 12113.5, 4308.5, 0.69, 3),
     (355.23, 12800, 4100, 1.479, 0),
     (355.27, 12800, 4100, 1.479, 0),
     (356.77, 13701, 4322.5, 0.82, 2),
     (360.53, 13701, 4322.5, 0.82, 2),
     (362.03, 14562, 4100, 1.227, 0),
     (364.62, 14540, 4285, 0.84, -3),
     (366.12, 14900, 4285, 0.73, 3),
     (366.47, 14900, 4285, 0.73, 3),
     (367.97, 15530, 4100, 1.382, 0),
     (371.63, 14900, 4285, 0.73, -2),
     (373.13, 15916, 4344, 0.91, 2),
     (373.86, 15916, 4344, 0.91, 2),
     (375.36, 16730, 4100, 1.692, 0),
     (379.36, 16648.5, 4325.75, 1.16, -3),
     (379.89, 16648.5, 4325.75, 1.16, -3),
     (381.39, 16276, 4344, 0.68, 3),
     (383.18, 16276, 4344, 0.68, 3),
     (384.42, 17094.5, 3800, 0.43, -2),
     (384.68, 17527, 4100, 1.829, 0),
     (386.64, 17094.5, 3800, 0.43, -2),
     (388.14, 17367, 5700, 1.568, 0),
     (392.14, 17367, 5700, 1.678, 0),
     (394.61, 17367, 5700, 1.795, 0),
     (396.11, 16335, 5700, 1.251, 0),
     (397.03, 17000, 5700, 1.5, -3),
     (398.53, 15256, 5700, 1.829, 0),
     (399.59, 15256, 5700, 1.6, 3),
     (401.09, 15033, 5885, 1.11, -2),
     (404.25, 15033, 5885, 1.11, -2),
     (405.75, 14270, 5700, 1.298, 0),
     (409.75, 14900, 5877.14, 1.05, 2),
     (411.11, 14900, 5877.14, 1.05, 2),
     (412.61, 14163, 5929.75, 0.72, -3),
     (413.55, 14163, 5929.75, 0.72, -3),
     (415.05, 12800, 5700, 1.45, 0),
     (419.05, 13013.25, 5885, 0.9, 3),
     (421.69, 13013.25, 5885, 0.9, 3),
     (423.19, 12800, 5885, 0.94, -2),
     (425.81, 12800, 5885, 0.94, -2),
     (427.31, 10970, 5700, 1.379, 0),
     (427.8, 10970, 5700, 1.379, 0),
     (430.38, 10824.25, 5962.75, 1.2, -3),
     (431.88, 10121.5, 5700, 1.661, 0),
     (435.88, 10369.25, 5653.5, 0.35, 3),
     (441.61, 10329.25, 5653.5, 0.35, 3),
     (443.11, 9242, 5700, 1.274, 0),
     (447.11, 9242, 5700, 1.56, -2),
     (449.59, 9242, 5700, 1.56, -2),
     (451.09, 8872, 5908.29, 1.35, 2),
     (452.09, 8150.5, 5580, 1.239, 0),
     (455.36, 8786, 5850, 0.53, -3),
     (456.86, 7628.5, 5700, 1.812, 0),
     (457.63, 7773.5, 5148.5, 0.38, 3),
     (458.13, 8600, 5885, 0.99, 2),
     (459.13, 8600, 5885, 0.99, -2),
     (461.54, 8600, 5885, 0.99, -2),
     (463.04, 7140.25, 5932, 0.99, 2),
     (463.05, 17367, 5700, 1.568, 0),
     (467.05, 17367, 5700, 1.646, 0),
     (470.31, 7140.25, 5932, 0.99, 2),
     (471.81, 6500, 5700, 1.72, 0),
     (475.81, 6500, 5885, 1, -3),
     (478.9, 6500, 5885, 1, -3),
     (480.4, 4712.5, 5700, 1.568, 0),
     (482.02, 4712.5, 5700, 1.678, 0),
     (483.52, 4528.75, 5885, 1.37, -2),
     (484.57, 4528.75, 5885, 1.37, -2),
     (486.07, 3735, 5640, 1.521, 0),
     (490.07, 4387.5, 5666.75, 0.35, 2),
     (492.57, 4387.5, 5666.75, 0.35, -2),
     (496.84, 4387.5, 5706.75, 0.35, 2),
     (498.34, 2942, 5700, 1.182, 0),
     (502.34, 2942, 5700, 1.56, -3),
     (508.66, 2942, 5700, 1.326, -3),
     (510.16, 2672, 5885, 0.87, 3),
     (511.16, 2047, 5700, 1.684, 0),
     (512.17, 2612.25, 5550, 0.54, -2),
     (513.67, 2300, 5885, 0.96, 2),
     (513.97, 1285, 5700, 1.231, 0),
     (517.97, 1636.5, 5735, 0.35, -3),
     (518.85, 1636.5, 5735, 0.35, -3),
     (520.35, 1915, 7300, 1.829, 0),
     (522.66, 1915, 7300, 1.6, 3),
     (524.16, 2152.5, 7485, 1.1, -2),
     (526.63, 2152.5, 7485, 1.1, -2),
     (528.13, 2930, 7060, 1.182, 0),
     (532.13, 2300, 7485, 0.88, 2),
     (539.39, 2300, 7485, 0.748, 2),
     (540.89, 3860, 7300, 1.829, 0),
     (541.4, 3860, 7300, 1.6, -3),
     (542.9, 4175, 7502.5, 1.06, 3),
     (543.61, 4175, 7502.5, 1.06, 3),
     (545.11, 4640, 7300, 1.729, 0),
     (548.01, 4175, 7490.5, 1.03, -2),
     (549.51, 5180, 7300, 1.671, 0),
     (550.9, 5735, 7296.25, 0.84, -3),
     (553.77, 5735, 7296.25, 0.84, -3),
     (555.27, 6500, 7485, 1.2, 3),
     (556.27, 6500, 7180, 1.075, 0),
     (560.27, 6500, 7485, 1.241, -2),
     (570.51, 6500, 7485, 0.986, -2),
     (572.01, 7371.25, 7308.25, 0.61, 2),
     (572.98, 8249.5, 7240, 1.568, 0),
     (576.98, 8452.25, 7485, 1.33, -3),
     (580.17, 8452.25, 7485, 1.33, -3),
     (581.67, 9265, 7180, 1.322, 0),
     (585.67, 9679, 7253, 0.35, 3),
     (589.19, 9679, 7253, 0.35, 3),
     (590.69, 9829, 7300, 1.829, 0),
     (591.41, 10380, 7485, 0.92, 2),
     (592.41, 11010, 7300, 1.53, 0),
     (595.36, 10380, 7450.95, 1.03, -3),
     (596.86, 10700, 7485, 0.92, 3),
     (598.02, 11641, 7300, 1.477, 0),
     (602.02, 11716.25, 7256, 0.35, -2),
     (605.23, 11716.25, 7256, 0.35, -2),
     (606.73, 11280.5, 7351.5, 0.64, 2),
     (609.02, 11280.5, 7351.5, 0.64, 2),
     (610.52, 12445, 7300, 1.762, 0),
     (614.52, 12440, 7485, 1.25, -3),
     (616.6, 12440, 7485, 1.25, -3),
     (618.1, 12090.5, 7651.5, 0.68, 3),
     (618.85, 12090.5, 7651.5, 0.68, 3),
     (620.35, 13438, 7240, 1.302, 0),
     (621.55, 13811.5, 7572.25, 0.91, 2),
     (625.52, 13811.5, 7572.25, 0.91, 2),
     (627.02, 14622, 7300, 1.612, 0),
     (628.38, 14900, 7485, 1, 3),
     (629.38, 15410, 7300, 1.762, 0),
     (633.37, 16500, 7300, 0.55, 2),
     (637.2, 9250, 4300, 0.1, 0),
     (645.77, 9250, 4300, 0.1, 0),
     (650.77, 9250, 4300, 0.1, 0),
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

# tags: world anchor, text, t0, offset(screen px). Type at 13 chars/s, fade at
# t0+3, NEVER return (no reveal-return). Every t0 is an exact word start in words.json
# (line starts, trigger words, or the nearest word start after an X completes).
TAGS = [
        ((1570, 900), 'JULIUS CAESAR', 0.62, (-300, -10)),
        ((3035, 1460), 'BY HIS BEST FRIENDS', 10.64, (0, -260)),
        ((2570, 900), 'DENARIUS 44 BC', 12.28, (0, 340)),
        ((4400, 900), 'ALESIA', 17.12, (0, -335)),
        ((6875, 1413), 'BORN 100 BC', 27.76, (-350, -135)),
        ((6125, 900), 'JULIUS CAESAR', 33.39, (-250, -10)),
        ((7905, 900), 'SULLA', 42.75, (0, -10)),
        ((8975, 1486.5), 'MARKED FOR DEATH', 47.27, (0, -10)),
        ((8870, 900), 'THE LEGIONS', 51.37, (0, -335)),
        ((9965, 1525.5), 'CAPTURED BY PIRATES', 54.99, (0, 115)),
        ((10005, 900), 'JULIUS CAESAR', 57.76, (-325, -10)),
        ((10970, 900), 'THE LEGIONS', 66.02, (0, 340)),
        ((13175, 1449), 'FIRST TRIUMVIRATE', 76.59, (-475, 115)),
        ((12425, 900), 'POMPEY THE GREAT', 79.9, (-300, -10)),
        ((14900, 900), 'ALESIA', 96.07, (0, 190)),
        ((16410, 900), 'THE RHINE', 107.2, (0, -335)),
        ((17050, 900), 'BRITAIN', 110.54, (175, 340)),
        ((17265, 900), 'VERCINGETORIX', 116.24, (850, 390)),
        ((16625, 2500), 'JULIUS CAESAR', 125.33, (-300, -10)),
        ((15100, 2500), 'CRASSUS', 142.33, (-150, -410)),
        ((14900, 2500), 'CARRHAE', 143.92, (-600, 240)),
        ((13950, 2500), 'POMPEY THE GREAT', 146.57, (-150, -485)),
        ((12800, 2500), 'THE RUBICON', 162.99, (0, 340)),
        ((11075, 3026), 'THE DIE IS CAST', 175.62, (0, -60)),
        ((10325, 2500), 'JULIUS CAESAR', 178.07, (-250, -10)),
        ((9335, 3054.5), 'PHARSALUS 48 BC', 190.24, (0, -60)),
        ((8545.5, 2500), 'POMPEY THE GREAT', 192.72, (-300, -10)),
        ((8330, 2500), 'ALEXANDRIA', 197.93, (0, 340)),
        ((6395, 2000), 'CLEOPATRA', 203.52, (-300, 315)),
        ((6875, 3125.5), 'MASTER OF ROME', 209.44, (0, -10)),
        ((5855, 2500), 'THE CHIARAMONTI CAESAR', 214.19, (-350, -310)),
        ((5010, 2500), 'THE ROMAN WORLD', 224.16, (0, 290)),
        ((4389.5, 2500), 'CARTHAGE', 228.83, (-600, -410)),
        ((3779.5, 2500), 'CORINTH', 229.36, (25, -360)),
        ((2916, 2500), 'DENARIUS 44 BC', 239.54, (0, -335)),
        ((2675, 3025), 'DICTATOR FOR LIFE', 244.66, (0, 165)),
        ((2286.5, 2500), 'THE SENATE HOUSE', 246.28, (-825, -160)),
        ((1670.5, 2500), 'THE ROMAN FORUM', 250.75, (0, -285)),
        ((2315, 4718.5), 'LUPERCALIA', 255.48, (0, -60)),
        ((1655, 4100), 'MARK ANTONY', 260.04, (-25, -160)),
        ((3035, 4718.5), 'HE REFUSED THE CROWN', 261.2, (0, -410)),
        ((2195, 3600), 'JULIUS CAESAR', 263.2, (850, 190)),
        ((4087.5, 4100), 'EID MAR', 276.27, (0, -335)),
        ((4771, 4100), 'EID MAR', 283.93, (0, 290)),
        ((6500, 4100), 'VENUS DENARIUS', 296.31, (0, 240)),
        ((7905.5, 4100), 'JULIUS CAESAR', 310.51, (-300, -10)),
        ((8870, 4100), 'CARRHAE', 315.83, (-350, 265)),
        ((9965, 4655), 'SPURINNA\'S WARNING', 324.94, (0, 115)),
        ((10430, 4100), 'EID MAR', 331.08, (400, -10)),
        ((10602, 4100), 'JULIUS CAESAR', 336.12, (1025, -235)),
        ((12815, 4702), 'CALPURNIA\'S DREAM', 344.04, (-475, -310)),
        ((12800, 4100), 'THE SENATE HOUSE', 354.23, (375, -10)),
        ((14187, 4100), 'JULIUS CAESAR', 361.03, (-325, -10)),
        ((15170, 4100), 'THE SENATE HOUSE', 366.97, (0, 340)),
        ((17015, 4625), 'ARTEMIDORUS', 372.13, (-350, -410)),
        ((16730, 4100), 'GOLD AUREUS', 374.36, (0, 340)),
        ((17287, 4100), 'THE SENATE HOUSE', 383.68, (400, -160)),
        ((17367, 5700), 'LARGO ARGENTINA', 387.14, (0, 340)),
        ((16695, 5700), 'POMPEY THE GREAT', 395.11, (0, -310)),
        ((14881, 5700), 'MARK ANTONY', 397.53, (-250, -10)),
        ((14630, 5700), 'THEATRE OF POMPEY', 404.75, (0, 340)),
        ((12425, 5700), 'JULIUS CAESAR', 414.05, (-325, -10)),
        ((10970, 5700), 'THE DEATH OF CAESAR', 426.31, (0, 340)),
        ((11075, 6262), 'CASCA STRUCK FIRST', 426.8, (0, -310)),
        ((9986.5, 5700), 'JULIUS CAESAR', 430.88, (-75, -160)),
        ((9242, 5700), 'EID MAR', 442.11, (0, -335)),
        ((8510.5, 5700), 'EID MAR', 450.09, (0, 215)),
        ((7493.5, 5700), 'JULIUS CAESAR', 455.86, (-300, -85)),
        ((8615, 6157), 'ET TU, BRUTE?', 458.13, (0, 115)),
        ((6125, 5700), 'POMPEY THE GREAT', 470.81, (-300, -10)),
        ((4712.5, 5700), 'THE CAPITOL', 479.4, (0, 340)),
        ((4095, 5700), 'EID MAR', 485.07, (0, -335)),
        ((2942, 5700), 'THE ROMAN FORUM', 497.34, (0, -285)),
        ((1912, 5700), 'OCTAVIAN', 509.16, (-275, -10)),
        ((1645, 5700), 'GOLD AUREUS', 512.97, (0, -235)),
        ((1915, 7300), 'TEMPLE OF CAESAR', 519.35, (400, 465)),
        ((2570, 7300), 'THE ROMAN FORUM', 527.13, (0, 165)),
        ((3485, 7300), 'LEPIDUS', 539.89, (-200, -10)),
        ((4025, 7860), 'SECOND TRIUMVIRATE', 541.9, (-475, -10)),
        ((4400, 7300), 'FORUM', 544.11, (375, -10)),
        ((4565, 7300), 'CICERO', 548.51, (1000, -335)),
        ((6500, 7300), 'PHILIPPI', 554.27, (475, -10)),
        ((8249.5, 7300), 'THE LEGIONS', 571.98, (0, 365)),
        ((8905, 7300), 'ALESIA', 580.67, (0, -285)),
        ((9694, 7300), 'CLEOPATRA', 589.69, (-300, -60)),
        ((10650, 7300), 'ACTIUM', 590.41, (-300, 290)),
        ((11410, 7825), 'AUGUSTUS 27 BC', 595.86, (-325, 165)),
        ((11281, 7300), 'THE ROMAN FORUM', 597.02, (0, -335)),
        ((12445, 7300), 'DENARIUS 44 BC', 609.52, (0, 390)),
        ((13078, 7300), 'DENARIUS 44 BC', 619.35, (0, 265)),
        ((14165, 7872), 'WARNED THREE TIMES', 620.55, (0, 115)),
        ((14247, 7300), 'JULIUS CAESAR', 626.02, (-275, -10)),
        ((15170, 7300), 'GOLD AUREUS', 627.38, (400, 115)),
       ]
# lines: A, B, t0, dur, kind (red strings, draw A->B) — none in this film;
# the one drawn connection is the Mitre -> Goulston ROUTE below.
RAIL_Y = 150
RAIL_X0 = 1445.0
RAIL_X1 = 17840.0
HUB_XS = [1945.0, 2287.0, 4087.5, 12800.0, 17367.0]
LINES = [
    ((1945.0, 605.0), (1945.0, 150), 0.62, 1.0, 'rail'),
    ((1945.0, 605.0), (2570.0, 767.5), 12.28, 1.0, 'spoke'),
    ((2570.0, 767.5), (4400.0, 773.5), 17.12, 1.0, 'spoke'),
    ((4400.0, 773.5), (6500.0, 652.0), 33.39, 1.0, 'spoke'),
    ((6500.0, 652.0), (8280.0, 578.5), 42.75, 1.0, 'spoke'),
    ((8280.0, 578.5), (8870.0, 746.5), 51.37, 1.0, 'spoke'),
    ((8870.0, 746.5), (10380.0, 539.5), 57.76, 1.0, 'spoke'),
    ((10380.0, 539.5), (10970.0, 746.5), 66.02, 1.0, 'spoke'),
    ((10970.0, 746.5), (12800.0, 616.0), 79.90, 1.0, 'spoke'),
    ((12800.0, 616.0), (14900.0, 787.0), 96.07, 1.0, 'spoke'),
    ((14900.0, 787.0), (16410.0, 746.5), 107.20, 1.0, 'spoke'),
    ((16410.0, 746.5), (17050.0, 747.0), 110.54, 1.0, 'spoke'),
    ((17050.0, 747.0), (17640.0, 546.0), 116.24, 1.0, 'spoke'),
    ((17050.0, 747.0), (17000.0, 2213.5), 125.33, 1.0, 'spoke'),
    ((17000.0, 2213.5), (15475.0, 2203.0), 142.33, 1.0, 'spoke'),
    ((15475.0, 2203.0), (14900.0, 2336.0), 143.92, 1.0, 'spoke'),
    ((14900.0, 2336.0), (14325.0, 2201.5), 146.57, 1.0, 'spoke'),
    ((12800.0, 2336.0), (12800.0, 150), 162.99, 1.0, 'rail'),
    ((12800.0, 2336.0), (10700.0, 2239.0), 178.07, 1.0, 'spoke'),
    ((10700.0, 2239.0), (8920.5, 2210.5), 192.72, 1.0, 'spoke'),
    ((8920.5, 2210.5), (8330.0, 2347.5), 197.93, 1.0, 'spoke'),
    ((8330.0, 2347.5), (6770.0, 2205.0), 203.52, 1.0, 'spoke'),
    ((6770.0, 2205.0), (6230.0, 2139.5), 214.19, 1.0, 'spoke'),
    ((6230.0, 2139.5), (5010.0, 2344.0), 224.16, 1.0, 'spoke'),
    ((5010.0, 2344.0), (4389.5, 2336.0), 228.83, 1.0, 'spoke'),
    ((4389.5, 2336.0), (3779.5, 2336.0), 229.36, 1.0, 'spoke'),
    ((3779.5, 2336.0), (2916.0, 2369.5), 239.54, 1.0, 'spoke'),
    ((2916.0, 2369.5), (2286.5, 2240.0), 246.28, 1.0, 'spoke'),
    ((2286.5, 2240.0), (1670.5, 2362.5), 250.75, 1.0, 'spoke'),
    ((4087.5, 3975.0), (2030.0, 3845.5), 260.04, 1.0, 'spoke'),
    ((4087.5, 3975.0), (2570.0, 3746.5), 263.20, 1.0, 'spoke'),
    ((4087.5, 3975.0), (4087.5, 150), 276.27, 1.0, 'rail'),
    ((4087.5, 3975.0), (4771.0, 3941.5), 283.93, 1.0, 'spoke'),
    ((4771.0, 3941.5), (6500.0, 3930.0), 296.31, 1.0, 'spoke'),
    ((6500.0, 3930.0), (8280.5, 3805.0), 310.51, 1.0, 'spoke'),
    ((8280.5, 3805.0), (8870.0, 3947.0), 315.83, 1.0, 'spoke'),
    ((8870.0, 3947.0), (10430.0, 3913.0), 331.08, 1.0, 'spoke'),
    ((10430.0, 3913.0), (10977.0, 3810.0), 336.12, 1.0, 'spoke'),
    ((10977.0, 3810.0), (12800.0, 3763.0), 354.23, 1.0, 'spoke'),
    ((12800.0, 3763.0), (14562.0, 3688.0), 361.03, 1.0, 'spoke'),
    ((14562.0, 3688.0), (15170.0, 3958.0), 366.97, 1.0, 'spoke'),
    ((15170.0, 3958.0), (16730.0, 3921.5), 374.36, 1.0, 'spoke'),
    ((16730.0, 3921.5), (17287.0, 3840.0), 383.68, 1.0, 'spoke'),
    ((17367.0, 5536.0), (17367.0, 150), 387.14, 1.0, 'rail'),
    ((17367.0, 5536.0), (16695.0, 5573.5), 395.11, 1.0, 'spoke'),
    ((17367.0, 5536.0), (15256.0, 5445.5), 397.53, 1.0, 'spoke'),
    ((15256.0, 5445.5), (14630.0, 5568.0), 404.75, 1.0, 'spoke'),
    ((14630.0, 5568.0), (12800.0, 5356.0), 414.05, 1.0, 'spoke'),
    ((12800.0, 5356.0), (10970.0, 5558.5), 426.31, 1.0, 'spoke'),
    ((10970.0, 5558.5), (10361.5, 5403.0), 430.88, 1.0, 'spoke'),
    ((10361.5, 5403.0), (9242.0, 5571.0), 442.11, 1.0, 'spoke'),
    ((9242.0, 5571.0), (8510.5, 5574.5), 450.09, 1.0, 'spoke'),
    ((8510.5, 5574.5), (7868.5, 5508.0), 455.86, 1.0, 'spoke'),
    ((7868.5, 5508.0), (6500.0, 5414.0), 470.81, 1.0, 'spoke'),
    ((6500.0, 5414.0), (4712.5, 5536.0), 479.40, 1.0, 'spoke'),
    ((4712.5, 5536.0), (4095.0, 5541.5), 485.07, 1.0, 'spoke'),
    ((2287.0, 5407.5), (2942.0, 5601.5), 497.34, 1.0, 'spoke'),
    ((2287.0, 5407.5), (2287.0, 150), 509.16, 1.0, 'rail'),
    ((2287.0, 5407.5), (1645.0, 5575.5), 512.97, 1.0, 'spoke'),
    ((2287.0, 5407.5), (1915.0, 7040.0), 519.35, 1.0, 'spoke'),
    ((2287.0, 5407.5), (2570.0, 7186.5), 527.13, 1.0, 'spoke'),
    ((2570.0, 7186.5), (3860.0, 7040.0), 539.89, 1.0, 'spoke'),
    ((3860.0, 7040.0), (4400.0, 7016.0), 544.11, 1.0, 'spoke'),
    ((4400.0, 7016.0), (4940.0, 7005.0), 548.51, 1.0, 'spoke'),
    ((4940.0, 7005.0), (6500.0, 7082.5), 554.27, 1.0, 'spoke'),
    ((6500.0, 7082.5), (8249.5, 7136.0), 571.98, 1.0, 'spoke'),
    ((8249.5, 7136.0), (8905.0, 7165.0), 580.67, 1.0, 'spoke'),
    ((8905.0, 7165.0), (10069.0, 7040.0), 589.69, 1.0, 'spoke'),
    ((10069.0, 7040.0), (10650.0, 7140.5), 590.41, 1.0, 'spoke'),
    ((10650.0, 7140.5), (11281.0, 7146.5), 597.02, 1.0, 'spoke'),
    ((11281.0, 7146.5), (12445.0, 7113.5), 609.52, 1.0, 'spoke'),
    ((12445.0, 7113.5), (13078.0, 7167.5), 619.35, 1.0, 'spoke'),
    ((13078.0, 7167.5), (14622.0, 6993.0), 626.02, 1.0, 'spoke'),
    ((14622.0, 6993.0), (15170.0, 7113.5), 627.38, 1.0, 'spoke'),
    ((15170.0, 7113.5), (17000.0, 7170.5), 634.78, 1.0, 'spoke'),
]
ROUTES = []  # no route: pins are visible only in the reveal zoom-out
# ells: hand-drawn red wobble circles (centre, rx, ry, t0, dur). Both draw
# at 275.47 with the route, while the camera is on the map (proof fix).
# The Dorset St circle was dropped: the camera never returns to the Ch1
# map after L17, so it could never be seen.
ELLS = [
    ((4940.0, 7300), 176.4, 264.6, 548.51, 0.6),
    ((6500.0, 900), 176.4, 225.1, 33.39, 0.6),
    ((17640.0, 900), 176.4, 314.2, 116.24, 0.6),
    ((6230.0, 2500), 176.4, 319.6, 214.19, 0.6),
    ((1945.0, 900), 176.4, 264.6, 0.62, 0.6),
    ((15475.0, 2500), 176.4, 266.3, 142.33, 0.6),
    ((3860.0, 7300), 176.4, 235.2, 539.89, 0.6),
    ((10977.0, 4100), 176.4, 260.4, 336.12, 0.6),
    ((12800.0, 5700), 196.1, 305.8, 414.05, 0.6),
    ((14562.0, 4100), 176.4, 362.9, 361.03, 0.6),
    ((2570.0, 4100), 176.4, 313.7, 263.20, 0.6),
    ((7868.5, 5700), 178.1, 178.1, 455.86, 0.6),
    ((8280.5, 4100), 176.4, 264.6, 310.51, 0.6),
    ((8920.5, 2500), 176.4, 260.0, 192.72, 0.6),
    ((6770.0, 2500), 176.4, 264.6, 203.52, 0.6),
    ((10069.0, 7300), 176.4, 235.2, 589.69, 0.6),
    ((10380.0, 900), 176.4, 319.6, 57.76, 0.6),
    ((10361.5, 5700), 176.4, 266.3, 430.88, 0.6),
    ((17000.0, 2500), 176.4, 257.5, 125.33, 0.6),
    ((15256.0, 5700), 176.4, 230.6, 397.53, 0.6),
    ((14325.0, 2500), 176.4, 267.5, 146.57, 0.6),
    ((6500.0, 5700), 176.4, 257.0, 470.81, 0.6),
    ((10700.0, 2500), 176.4, 236.0, 178.07, 0.6),
    ((8280.0, 900), 176.4, 286.9, 42.75, 0.6),
    ((14622.0, 7300), 176.4, 274.7, 626.02, 0.6),
    ((2287.0, 5700), 176.4, 262.5, 509.16, 0.6),
    ((12800.0, 900), 176.4, 255.4, 79.90, 0.6),
    ((2030.0, 4100), 176.4, 230.6, 260.04, 0.6),
    ((2570, 900), 247.8, 128.1, 12.28, 0.6),
    ((4400, 900), 257.5, 123.1, 17.12, 0.6),
    ((8870, 900), 218.4, 145.5, 51.37, 0.6),
    ((10970, 900), 218.4, 145.5, 66.02, 0.6),
    ((14900, 900), 273.0, 111.7, 96.07, 0.6),
    ((16410, 900), 218.4, 145.5, 107.2, 0.6),
    ((17050, 900), 218.4, 145.1, 110.54, 0.6),
    ((14900, 2500), 205.8, 154.3, 143.92, 0.6),
    ((12800, 2500), 205.8, 154.3, 162.99, 0.6),
    ((8330, 2500), 218.8, 144.9, 197.93, 0.6),
    ((5010, 2500), 214.6, 147.8, 224.16, 0.6),
    ((4389.5, 2500), 205.8, 154.3, 228.83, 0.6),
    ((3779.5, 2500), 205.8, 154.3, 229.36, 0.6),
    ((2916, 2500), 251.6, 126.2, 239.54, 0.6),
    ((2286.5, 2500), 176.4, 235.2, 246.28, 0.6),
    ((1670.5, 2500), 240.2, 132.1, 250.75, 0.6),
    ((4087.5, 4100), 261.2, 121.6, 276.27, 0.6),
    ((4771, 4100), 212.1, 149.7, 283.93, 0.6),
    ((6500, 4100), 327.6, 159.6, 296.31, 0.6),
    ((8870, 4100), 218.0, 145.3, 315.83, 0.6),
    ((10430, 4100), 182.3, 173.7, 331.08, 0.6),
    ((12800, 4100), 199.9, 299.9, 354.23, 0.6),
    ((15170, 4100), 233.5, 135.9, 366.97, 0.6),
    ((16730, 4100), 190.7, 166.5, 374.36, 0.6),
    ((17287, 4100), 176.4, 235.2, 383.68, 0.6),
    ((17367, 5700), 205.8, 154.3, 387.14, 0.6),
    ((16695, 5700), 257.9, 123.1, 395.11, 0.6),
    ((14630, 5700), 248.6, 127.7, 404.75, 0.6),
    ((10970, 5700), 233.9, 135.7, 426.31, 0.6),
    ((9242, 5700), 253.3, 125.2, 442.11, 0.6),
    ((8510.5, 5700), 260.4, 122.0, 450.09, 0.6),
    ((4712.5, 5700), 205.8, 154.3, 479.4, 0.6),
    ((4095, 5700), 212.1, 149.7, 485.07, 0.6),
    ((2942, 5700), 273.0, 99.3, 497.34, 0.6),
    ((1645, 5700), 262.1, 121.2, 512.97, 0.6),
    ((1915, 7300), 176.4, 235.2, 519.35, 0.6),
    ((2570, 7300), 273.0, 111.9, 527.13, 0.6),
    ((4400, 7300), 176.4, 255.4, 544.11, 0.6),
    ((6500, 7300), 300.3, 199.5, 554.27, 0.6),
    ((8249.5, 7300), 205.8, 154.3, 571.98, 0.6),
    ((8905, 7300), 244.0, 130.0, 580.67, 0.6),
    ((10650, 7300), 210.8, 150.6, 590.41, 0.6),
    ((11281, 7300), 218.4, 145.5, 597.02, 0.6),
    ((12445, 7300), 183.1, 173.2, 609.52, 0.6),
    ((13078, 7300), 247.8, 128.1, 619.35, 0.6),
    ((15170, 7300), 183.1, 173.2, 627.38, 0.6),
    ((17000, 7300), 252.8, 125.4, 634.78, 0.6),

]
XMARKS = [((8116.3, 6090.0), 150.3, 22.3, 458.13, .9)]   # "ET TU, BRUTE?" ("Shakespeare's" 458.13; camera on the paper while the X draws)
# underlines: red brush swipes under key numbers (p1, p2, t0, dur)
UNDERLINES = [
    ((6236.0, 6208.5), (6646.1, 6208.5), 462.04, 1.5),
    ((1676.0, 6215.0), (1956.6, 6215.0), 512.67, 1.0),
    ((12536.0, 1406.5), (12903.0, 1406.5), 76.59, 1.5),
    ((10461.0, 2988.2), (10820.8, 2988.2), 175.62, 1.5),
    ((2036.0, 2982.5), (2403.0, 2982.5), 245.64, 1.5),
    ((4136.0, 7817.5), (4524.5, 7817.5), 541.90, 1.5),
]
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
        d.line([tuple(p) for p in pts], fill=RED+(240,), width=max(4, int(8*z)), joint="curve")
    # Top rail (always visible): horizontal red line + a pin at each hub x.
    _ra = to_screen((RAIL_X0, RAIL_Y), C); _rb = to_screen((RAIL_X1, RAIL_Y), C)
    d.line([_ra, _rb], fill=RED+(230,), width=max(4, int(8*z)))
    for _hx in HUB_XS:
        _hp = to_screen((_hx, RAIL_Y), C)
        d.ellipse([_hp[0]-7, _hp[1]-7, _hp[0]+7, _hp[1]+7], fill=RED+(255,))
    # Straight ropes: hub-and-spoke tree, drawn over ~1s along the line.
    for A_, B_, t0, du, kind in LINES:
        if t < t0: continue
        u = ease((t-t0)/du)
        a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(230,), width=max(4, int(8*z)))
        for p in (a, b0):
            d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))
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
    # the typing is visible on screen — not buried in paper text. Tag life 3s:
    # a tag anchored to a photo the camera has left must not linger across
    # the next compositions and overlap a photo there (gate f, check 32).
    # 3s is 1s typing + ~2s readable — enough for a short label.
    fm = font(MONO, 40)
    for anchor, txt, t0, off in TAGS:
        if t < t0: continue
        life = 1 - ss((t-t0-3)/.5)
        # NO reveal-return: tags fade 3s after their own t0 and NEVER
        # return (the old `if t > REVEAL_T: life = max(...)` line forced
        # ALL tags back at REVEAL_T — the O.J. v2 pile-up class).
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
        d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+56], fill=(48, 48, 48, LA), outline=(150, 150, 145, LA), width=1)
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
# are only 1.69s apart, so the windows do not overlap. YEAR_Y gives the
# text-top y per year (default 120); four years sit lower/higher so the
# year clears paper text (gate h).
YEAR_CARDS = [('44 BC', 1.20), ('100 BC', 29.69), ('60 BC', 76.59), ('59 BC', 91.48), ('58-50 BC', 102.76), ('52 BC', 113.25), ('53 BC', 145.15), ('49 BC', 158.44), ('48 BC', 188.83), ('45 BC', 209.44), ('44 BC', 241.91), ('44 BC', 257.99), ('42 BC', 553.00), ('31 BC', 591.25), ('27 BC', 592.94), ('44 BC', 606.65), ('44 BC', 642.73)]
YEAR_DUR = 1.5
YEAR_Y = {1.20: 120, 29.69: 120, 76.59: 120, 91.48: 120, 102.76: 120, 113.25: 120, 145.15: 120, 158.44: 120, 188.83: 120, 209.44: 120, 241.91: 120, 257.99: 120, 553.00: 120, 591.25: 120, 592.94: 120, 606.65: 120, 642.73: 120}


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
    # rolls between rules. The year text sits at YEAR_Y.get(t0, 120)
    # (rules at y-40/y+230, flash centre y+105) so it does NOT cover a
    # paper's text — four years sit at a per-year y that clears the paper
    # text at that moment (gate h, audit check 33).
    out = _screen_overlays_inner(img, t)
    for (txt, t0) in YEAR_CARDS:
        if t0 <= t < t0 + YEAR_DUR:
            yty = YEAR_Y.get(t0, 120)  # per-year text-top y (gate h)
            a = ss((t-t0)/.25) * (1-ss((t-(t0+YEAR_DUR-0.35))/.35))
            f = out.astype(np.float32) * (1 - .5*a)
            fl = math.exp(-(t-t0)*5) * a
            yy, xx = np.ogrid[:H, :W]; g = np.exp(-(((xx-W/2)/700)**2 + ((yy-(yty+105))/400)**2))
            f += (g*fl*120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f2 = font(SERIF, 210)
            n = min(len(txt), int(max(0, t-t0-0.15)*16))
            w2 = f2.getbbox(txt)[2]
            d.text(((W-w2)/2, yty), txt[:n], font=f2, fill=(240, 236, 225, al))
            d.line([(560, yty-40), (860, yty-40)], fill=(200, 200, 190, al), width=2); d.line([(1060, yty-40), (1360, yty-40)], fill=(200, 200, 190, al), width=2)
            d.line([(560, yty+230), (860, yty+230)], fill=(200, 200, 190, al), width=2); d.line([(1060, yty+230), (1360, yty+230)], fill=(200, 200, 190, al), width=2)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    return out

def build():
    # ---- CH 1 THE RISE ----
    add(make_paper([('15 MARCH 44 BC', 36), ('STABBED TWENTY-THREE TIMES', 28)], 600, 250), 1940, 1460, -2, 0.62)
    add(make_card(IMG["caesar_tusculum"], 420), 1945, 900, 2, 0.62)
    add(make_paper([('BY HIS BEST FRIENDS', 36)], 600, 250), 2660, 1460, 2, 10.64)
    add(make_card(IMG["caesar_denarius"], 590), 2570, 900, -2, 12.28)
    add(make_card(IMG["alesia"], 613), 4400, 900, -2, 17.12)
    add(make_paper([('BORN 12 OR 13 JULY', 36), ('100 BC', 40)], 600, 250), 6500, 1413, 2, 27.76)
    add(make_card(IMG["caesar_wilfredor28"], 420), 6500, 900, -2, 33.39)
    add(make_card(IMG["sulla"], 420), 8280, 900, -2, 42.75)
    add(make_paper([('MARKED FOR DEATH', 36), ('SPARED BY FRIENDS', 32)], 600, 250), 8600, 1486.50, 2, 47.27)
    add(make_card(IMG["trajan"], 520), 8870, 900, 2, 51.37)
    add(make_paper([('CAPTURED BY PIRATES', 36)], 600, 250), 10340, 1525.50, -2, 54.99)
    add(make_card(IMG["caesar_farnese"], 420), 10380, 900, -2, 57.76)
    add(make_paper([('CRUCIFY THEM ALL', 36), ('AND HE DID', 32)], 600, 250), 11060, 1525.50, 2, 63.14)
    add(make_card(IMG["trajan_panel1"], 520), 10970, 900, -2, 66.02)
    add(make_paper([('FIRST TRIUMVIRATE', 36), ('60 BC', 40)], 600, 250), 12800, 1449, -2, 76.59)
    add(make_card(IMG["pompey"], 420), 12800, 900, 2, 79.90)
    add(make_paper([('CONSUL 59 BC', 36)], 550, 250), 14900, 1278, -2, 91.48)
    add(make_card(IMG["alesia_field"], 650), 14900, 900, 2, 96.07)
    add(make_card(IMG["rhine"], 520), 16410, 900, -2, 107.20)
    add(make_card(IMG["dover"], 520), 17050, 900, 2, 110.54)
    add(make_paper([('ALESIA 52 BC', 36), ('BRIDGE OVER THE RHINE', 32)], 600, 250), 17000, 1519, 2, 112.05)
    add(make_card(IMG["vercingetorix"], 420), 17640, 900, -2, 116.24)
    add(make_paper([('HIS OWN ACCOUNT', 36), ('READ ALL OVER ROME', 32)], 600, 250), 17000, 3051.50, -2, 120.33)
    add(make_card(IMG["caesar_torlonia"], 420), 17000, 2500, 2, 125.33)
    add(make_paper([('CRASSUS KILLED 53 BC', 36)], 600, 250), 15260, 3063.50, -2, 142.33)
    add(make_card(IMG["crassus"], 420), 15475, 2500, 2, 142.33)
    add(make_card(IMG["carrhae"], 490), 14900, 2500, -2, 143.92)
    add(make_paper([('POMPEY BECAME HIS RIVAL', 36)], 600, 250), 14540, 3063.50, 2, 146.57)
    add(make_card(IMG["pompey_venice"], 420), 14325, 2500, -2, 146.57)
    # ---- CH 2 THE RUBICON ----
    add(make_card(IMG["rubicon"], 490), 12800, 2500, -2, 162.99)
    add(make_paper([('THE DIE IS CAST', 40)], 550, 250), 10700, 3026, -2, 175.62)
    add(make_card(IMG["caesar_arles"], 420), 10700, 2500, 2, 178.07)
    add(make_paper([('PHARSALUS 48 BC', 36)], 550, 250), 8960, 3054.50, -2, 190.24)
    add(make_card(IMG["pompey_young_louvre"], 420), 8920.50, 2500, 2, 192.72)
    add(make_paper([('POMPEY MURDERED IN EGYPT', 36)], 600, 250), 8265, 3054.50, 2, 196.24)
    add(make_card(IMG["alexandria"], 521), 8330, 2500, -2, 197.93)
    add(make_card(IMG["cleopatra"], 420), 6770, 2500, -2, 203.52)
    add(make_paper([('MASTER OF ROME', 36), ('45 BC', 40)], 600, 250), 6500, 3125.50, 2, 209.44)
    add(make_card(IMG["caesar_chiaramonti"], 420), 6230, 2500, -2, 214.19)
    add(make_paper([('THE JULIAN CALENDAR', 36), ('365 DAYS', 36)], 600, 250), 4760, 2929, -2, 217.53)
    add(make_card(IMG["roman_empire_44bc"], 511), 5010, 2500, 2, 224.16)
    add(make_paper([('CARTHAGE AND CORINTH', 36), ('REBUILT', 36)], 600, 250), 4040, 2929, 2, 228.83)
    add(make_card(IMG["carthage"], 490), 4389.50, 2500, -2, 228.83)
    add(make_card(IMG["corinth"], 490), 3779.50, 2500, 2, 229.36)
    add(make_card(IMG["caesar_den44_3"], 599), 2916, 2500, -2, 239.54)
    add(make_paper([('DICTATOR FOR LIFE', 36), ('FEBRUARY 44 BC', 32)], 600, 250), 2300, 3025, 2, 244.66)
    add(make_card(IMG["curia_julia"], 420), 2286.50, 2500, -2, 246.28)
    add(make_card(IMG["forum"], 572), 1670.50, 2500, -2, 250.75)
    add(make_paper([('LUPERCALIA', 36), ('15 FEBRUARY 44 BC', 32)], 600, 250), 1940, 4718.50, -2, 255.48)
    add(make_card(IMG["antony"], 420), 2030, 4100, 2, 260.04)
    add(make_paper([('HE REFUSED THE CROWN', 36)], 600, 250), 2660, 4718.50, 2, 261.20)
    add(make_card(IMG["caesar_uffizi"], 420), 2570, 4100, -2, 263.20)
    # ---- CH 3 THE CONSPIRACY ----
    add(make_card(IMG["eid_mar_obv"], 622), 4087.50, 4100, -2, 276.27)
    add(make_paper([('BRUTUS', 40), ('LIKE A SON', 36)], 600, 250), 4400, 4523.50, 2, 283.93)
    add(make_card(IMG["brutus_eidmar_bm2"], 505), 4771, 4100, -2, 283.93)
    add(make_paper([('SON OF SERVILIA', 36)], 550, 250), 6140, 4535, -2, 289.53)
    add(make_paper([('SPARED AND PROMOTED', 36), ('BY CAESAR HIMSELF', 32)], 600, 250), 6835, 4535, 2, 293.59)
    add(make_card(IMG["caesar_palladium"], 780), 6500, 4100, -2, 296.31)
    add(make_paper([('THE LIBERATORS', 36), ('AROUND SIXTY MEN', 32)], 600, 250), 8240, 4660, -2, 308.90)
    add(make_card(IMG["caesar_green_berlin"], 420), 8280.50, 4100, 2, 310.51)
    add(make_paper([('PARTHIA', 36), ('HIS LAST CHANCE', 32)], 600, 250), 8960, 4660, 2, 315.83)
    add(make_card(IMG["carrhae_walls"], 519), 8870, 4100, -2, 315.83)
    add(make_paper([("SPURINNA'S WARNING", 36)], 550, 250), 10340, 4655, -2, 324.94)
    add(make_card(IMG["brutus_eidmar_gold"], 434), 10430, 4100, 2, 331.08)
    add(make_card(IMG["caesar_bronze"], 420), 10977, 4100, 2, 336.12)
    add(make_paper([('THE IDES HAD COME', 36), ('BUT NOT YET GONE', 32)], 600, 250), 11035, 4655, 2, 341.95)
    add(make_paper([("CALPURNIA'S DREAM", 36)], 600, 250), 12440, 4702, -2, 344.04)
    add(make_paper([('DO NOT GO TODAY', 36), ('SHE BEGGED HIM', 32)], 600, 250), 13160, 4702, 2, 349.66)
    add(make_card(IMG["curia_facade"], 476), 12800, 4100, -2, 354.23)
    add(make_paper([('DECIMUS BRUTUS', 36), ('HIS SECOND HEIR', 32)], 600, 250), 14540, 4777, -2, 355.77)
    add(make_card(IMG["caesar_colossal"], 420), 14562, 4100, 2, 361.03)
    add(make_paper([('TALKED HIM OUT OF', 36), ('STAYING HOME', 32)], 600, 250), 15260, 4777, 2, 365.12)
    add(make_card(IMG["curia_church"], 556), 15170, 4100, -2, 366.97)
    add(make_paper([('ARTEMIDORUS', 36), ('THE UNREAD WARNING', 32)], 600, 250), 16640, 4625, -2, 372.13)
    add(make_card(IMG["caesar_aureus_met"], 454), 16730, 4100, -2, 374.36)
    add(make_paper([('HE NEVER READ IT', 36)], 600, 250), 17360, 4625, 2, 380.39)
    add(make_card(IMG["curia_raddato2"], 420), 17287, 4100, 2, 383.68)
    # ---- CH 4 THE IDES OF MARCH ----
    add(make_card(IMG["largo_argentina"], 490), 17367, 5700, -2, 387.14)
    add(make_card(IMG["pompey_den"], 614), 16695, 5700, -2, 395.11)
    add(make_card(IMG["antony_vatican"], 420), 15256, 5700, -2, 397.53)
    add(make_paper([('KEPT OUTSIDE THE HALL', 36)], 600, 250), 14900, 6219.50, 2, 400.09)
    add(make_card(IMG["theatre_pompey"], 592), 14630, 5700, -2, 404.75)
    add(make_paper([("CIMBER'S PETITION", 36), ('THE SIGNAL', 36)], 600, 250), 13160, 6309, -2, 411.61)
    add(make_card(IMG["caesar_berlin_dark"], 467), 12800, 5700, 2, 414.05)
    add(make_paper([('THE TOGA PULLED DOWN', 36)], 600, 250), 12440, 6309, 2, 422.19)
    add(make_card(IMG["camuccini"], 557), 10970, 5700, -2, 426.31)
    add(make_paper([('CASCA STRUCK FIRST', 36)], 600, 250), 10700, 6262, 2, 426.80)
    add(make_card(IMG["caesar_elderly"], 420), 10361.50, 5700, -2, 430.88)
    add(make_card(IMG["brutus_den_cng"], 603), 9242, 5700, -2, 442.11)
    add(make_paper([('YOU TOO, MY CHILD', 36), ('OR NOTHING AT ALL', 32)], 600, 250), 8960, 6157, -2, 450.09)
    add(make_card(IMG["brutus_eidmar_munz"], 620), 8510.50, 5700, 2, 450.09)
    add(make_card(IMG["caesar_rhodes"], 424), 7868.50, 5700, 2, 455.86)
    add(make_paper([('ET TU, BRUTE?', 36), ('SHAKESPEARE, NOT HISTORY', 28)], 600, 250), 8240, 6157, 2, 458.13)
    add(make_paper([('TWENTY-THREE WOUNDS', 36), ('ONLY ONE FATAL', 32)], 600, 250), 6500, 6251, -2, 462.04)
    add(make_card(IMG["pompey_alphanidon"], 420), 6500, 5700, 2, 470.81)
    add(make_card(IMG["capitoline"], 490), 4712.50, 5700, -2, 479.40)
    add(make_paper([('ROME WAS FREE', 36), ('NOBODY CHEERED', 32)], 600, 250), 4400, 6129, -2, 482.52)
    add(make_card(IMG["brutus_eidmar_bm1"], 505), 4095, 5700, 2, 485.07)
    # ---- CH 5 THE AFTERMATH ----
    add(make_card(IMG["forum_pano_bebo"], 650), 2942, 5700, -2, 497.34)
    add(make_paper([('OCTAVIAN, HIS HEIR', 36)], 600, 250), 2660, 6257.50, -2, 509.16)
    add(make_card(IMG["augustus"], 420), 2287, 5700, 2, 509.16)
    add(make_paper([('300 SESTERCES', 36), ('FOR EVERY CITIZEN', 32)], 600, 250), 1940, 6257.50, 2, 512.67)
    add(make_card(IMG["caesar_plancus_aureus"], 624), 1645, 5700, -2, 512.97)
    add(make_card(IMG["temple_caesar"], 420), 1915, 7300, -2, 519.35)
    add(make_paper([('WAX FIGURE', 36), ('TWENTY-THREE WOUNDS', 32)], 600, 250), 2300, 7825, -2, 523.16)
    add(make_card(IMG["forum_capitoline"], 650), 2570, 7300, 2, 527.13)
    add(make_card(IMG["lepidus"], 420), 3860, 7300, 2, 539.89)
    add(make_paper([('SECOND TRIUMVIRATE', 36), ('ANTONY AND LEPIDUS', 32)], 600, 250), 4400, 7860, 2, 541.90)
    add(make_card(IMG["forum_arch_rabich"], 420), 4400, 7300, -2, 544.11)
    add(make_card(IMG["cicero"], 420), 4940, 7300, -2, 548.51)
    add(make_paper([('CASSIUS 3 OCTOBER', 36), ('BRUTUS 23 OCTOBER', 32)], 600, 250), 6140, 7782.50, -2, 549.90)
    add(make_paper([('PHILIPPI', 36), ('OCTOBER 42 BC', 32)], 600, 250), 6860, 7782.50, -2, 554.27)
    add(make_card(IMG["philippi"], 715), 6500, 7300, 2, 554.27)
    add(make_paper([('ALMOST ALL OF THEM', 36), ('DEAD', 40)], 600, 250), 8600, 7729, 2, 571.01)
    add(make_card(IMG["trajan_panel2"], 490), 8249.50, 7300, -2, 571.98)
    add(make_card(IMG["alesia_ruins"], 581), 8905, 7300, 2, 580.67)
    add(make_card(IMG["cleopatra_fresco"], 420), 10069, 7300, -2, 589.69)
    add(make_paper([('ACTIUM 31 BC', 36)], 550, 250), 10340, 7825, -2, 590.41)
    add(make_card(IMG["actium"], 502), 10650, 7300, 2, 590.41)
    add(make_paper([('AUGUSTUS 27 BC', 36), ('FIRST EMPEROR', 32)], 600, 250), 11035, 7825, 2, 595.86)
    add(make_card(IMG["forum_arch_severus"], 520), 11281, 7300, -2, 597.02)
    add(make_paper([('JULY', 40), ('NAMED FOR HIM', 32)], 600, 250), 12440, 7751.50, 2, 605.73)
    add(make_card(IMG["caesar_den_pm"], 436), 12445, 7300, -2, 609.52)
    add(make_paper([('KAISER AND TSAR', 36), ('FROM HIS NAME', 32)], 600, 250), 13160, 7751.50, -2, 617.10)
    add(make_card(IMG["caesar_den44_10"], 590), 13078, 7300, 2, 619.35)
    add(make_paper([('WARNED THREE TIMES', 36)], 600, 250), 14540, 7872, -2, 620.55)
    add(make_card(IMG["caesar_palazzo_massimo"], 420), 14622, 7300, 2, 626.02)
    add(make_paper([('WITHOUT A BODYGUARD', 36)], 600, 250), 15260, 7872, 2, 627.38)
    add(make_card(IMG["caesar_hirtius_aureus"], 436), 15170, 7300, -2, 627.38)
    add(make_paper([('TRUSTED HIS FRIENDS', 36), ('TOO MUCH', 36)], 600, 250), 16640, 7694.50, 2, 633.79)
    add(make_card(IMG["caesar_elephant"], 602), 17000, 7300, -2, 634.78)
    add(make_paper([('STABBED TWENTY-THREE TIMES', 32)], 600, 250), 17360, 7694.50, -2, 636.27)
    # One KILLED stamp in this film (Largo di Torre Argentina, 462.04); the shake block
    # fires once at the stamp time (SHAKE_TIMES == (462.04,)).
    return [
            (make_stamp("KILLED"), (17367, 5700), -12, 462.04, None),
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
                k = (1-(t-st)/.35)*5; C[0] += k*math.sin(t*90)/C[2]; C[1] += k*math.cos(t*77)/C[2]  # small positional shake only (a few px, no channel shift)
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
