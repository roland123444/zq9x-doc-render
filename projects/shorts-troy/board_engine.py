"""Troy — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Lincoln vertical short engine
(projects/shorts-lincoln/board_engine.py). ONE continuous camera over one
3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/troy-s1/
(BEAT-NOTES.md + STATE.md). Voice 53.04s, film DUR 55.0s = 1,650 frames.
14 photos, each once; troad_map is the feathered background map, not a
card. Two YEAR_CARDs (1870 at L6, 1180 BC at L8), three stamps (MYTH on
horse_replica, REAL on sophia_treasure, BURNED on troy_walls).

LEGEND vs EVIDENCE (standing rule, BEAT-NOTES.md): the wooden horse is
LEGEND — stamped MYTH, never presented as fact; the city is EVIDENCE —
real excavated city at Hisarlik, stamped REAL. The horse image is ONLY
the modern tourist replica at the site, tagged MODERN REPLICA. Troy VIIa
is the most often-cited candidate for Homer's Troy, never asserted as
certain. Priam's Treasure is Troy II gold, c. 2300 BC — tagged as
1,000 YEARS TOO EARLY for Homer's Troy.

ADAPTATION NOTES (machinery kept from the Lincoln engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg converts the map with .convert("L").
    Red marks/pins/strings/stamps and the cream paper stay — red is
    annotation, not a photo.
 3. On-screen photo width = wworld * z — the long's card_M scales image px
    by 1/R into world units, then world_M scales by z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre (or map centre); the tag box is computed
    from the CURRENT camera at draw time (slot below1/below2/above, photo
    screen half-height + 20/80px). Type at 22 chars/s, fade at t0+3.5.
    Font Courier Prime Bold 38. A tag box counts only when ENTIRELY
    off-frame (strict rule) — loose margins hid off-frame collisions.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A. Every rope draws progressively on its
    photo's narration beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: verdict stamps on PLACE photos / the dig only, never bodies.
    Each stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any image of the wooden horse presented as a real
artefact, any fake photograph of a real person. Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    troy_site="troy_site.jpg", horse_replica="horse_replica.jpg",
    schliemann="schliemann.jpg", iliad_vase="iliad_vase.jpg",
    excavation="excavation.jpg", priams_treasure="priams_treasure.jpg",
    hittite_treaty="hittite_treaty.jpg", aeneid_ms="aeneid_ms.jpg",
    troy_walls="troy_walls.jpg", odeon="odeon.jpg",
    schliemann_dig="schliemann_dig.jpg", sophia_treasure="sophia_treasure.jpg",
    troy_ramp="troy_ramp.jpg", hektor_ransom="hektor_ransom.jpg",
    troad_map="troad_map.jpg").items()}
# Crops (briefed): surratt_house tight on the upper floors (modern van /
# shopfront / AC units at the bottom are OUT); hanging_1865 tight on the
# gallows + wall-top soldiers (empty sky / foreground OUT). PHOTO heights
# below are computed from the CROPPED aspect so audit and draw agree.
CROPS = {}  # Troy: no crops — every photo used full-frame as gathered

W, H, FPS = 1080, 1920, 30
DUR = 55.0  # 1,650 frames; voice 53.04 + 1.96 tail (film 55.0s)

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
WW, WH = 3600, 6400
R = 2.0  # card pixels per world unit
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.9-57.9)
CTA_TITLE = "TROY"   # red serif title
CTA_SUB1 = "THE HORSE WAS MYTH \u00b7 THE CITY WAS REAL"  # mono (no long title yet — the Troy long is not built)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). The map is the board
# background (build_bg), not a card — but tags/ropes anchor to it.
# Layout: hub row y~800 — troy_site (700w) at (1200,800), horse_replica
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# troad_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is troy_site, not the map). World
# heights h are measured from the real image aspect.
LAYOUT = [
    ("troy_site", 1200, 800, 700), ("horse_replica", 2400, 800, 600),
    ("schliemann", 900, 1900, 500), ("iliad_vase", 2700, 1900, 500),
    ("excavation", 900, 2700, 600), ("priams_treasure", 2700, 2700, 500),
    ("hittite_treaty", 900, 3500, 500), ("aeneid_ms", 2700, 3500, 500),
    ("troy_walls", 900, 4300, 600), ("odeon", 2700, 4300, 600),
    ("schliemann_dig", 900, 5100, 600), ("sophia_treasure", 2700, 5100, 500),
    ("troy_ramp", 900, 5900, 600), ("hektor_ransom", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: troad_map (1901 Dardanelles/Troad map, cropped to landscape
# 1920x1578, aspect 1.217) feathered behind the top area, like the longs'
# build_bg maps. MAP_W=1600 -> MAP_H = 1315. Board px, NOT R-multiplied:
# a map of world width 1600 occupies 1600 board px. Covers x 1000-2600,
# y 235-1550 (centre (1800, 892)) — behind the troy_site+horse_replica hub
# row, ending above Row A.
MAP_KEY = "troad_map"
MAP_CX, MAP_CY = 1800, 892
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1315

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
    # Map hub background (troad_map, feathered behind the top area).
    # Skipped entirely if MAP_KEY is None — plain board until then.
    if MAP_KEY is not None:
        m = _gray_map(IMG[MAP_KEY], MAP_W, MAP_H)
        fy = np.minimum(np.arange(m.shape[0]), np.arange(m.shape[0])[::-1]) / 280
        fx = np.minimum(np.arange(m.shape[1]), np.arange(m.shape[1])[::-1]) / 280
        f = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * .8
        reg = bg[MAP_Y0:MAP_Y0+m.shape[0], MAP_X0:MAP_X0+m.shape[1]]
        bg[MAP_Y0:MAP_Y0+m.shape[0], MAP_X0:MAP_X0+m.shape[1]] = reg * (1 - f) + m * f
    # faint grid
    for g in range(0, WW, 250): bg[:, g:g+2] += 6
    for g in range(0, WH, 250): bg[g:g+2, :] += 6
    return np.clip(bg, 0, 255).astype(np.uint8)

# ---------- cards ----------
# B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
# unconditionally. There is no sepia branch and no colour path anywhere in
# this file — no per-image label is trusted. Proof frames must pixel-check
# ~0 channel spread outside red-mark pixels.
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

# card: dict(img, c, rot, t0, kind, w, h) — kind/w/h are the audit geometry
# (visible extent: photo w/h in world units + border 14, paper w/h as given).
CARDS = []
def add(img, cx, cy, rot, t0, kind, w, h):
    CARDS.append(dict(img=img, c=(cx, cy), rot=rot, t0=t0, kind=kind, w=w, h=h))

# ---------- timeline ----------
# camera keys: t, cx, cy, zoom, rot. Punch-ins land ON the trigger word
# (photo centre at screen y=600, z chosen so wworld*z >= 432px, photo fully
# in frame); a short hold key follows each fast punch so the tag types
# while the camera is still on the photo. Cluster holds z=0.43-0.44, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the troy_site+horse top row + hook z~0.55; glide down;
# punch-in z 0.85-0.98 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.44 for both columns to fit fully in frame at 1080 wide);
# pull-back to full board z=0.30 completes at 53.0 (CTA text appears at
# CTA_T 51.0 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: L5 "horse" (21.46) and L9 "horse" (49.61) are NOT
# re-punched — punched at the L1 naming (0.35); the horse is in the final
# full-board pull-back. L9 "city was real" (45.47) is NOT re-punched on
# troy_site — punched at its L1 naming (3.03); L9 holds the Rows D/E/F
# cluster instead.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: troy_site+horse hub row + hook
     (0.35, 2400, 1224, 0.85, 0),    # horse punch ("horse")
     (1.0, 2400, 1224, 0.86, 0),     # horse hold (MYTH stamp 1.42)
     (2.2, 2400, 1210, 0.87, 0),     # horse drift
     (3.03, 1200, 1224, 0.85, 0),    # site punch ("Troy")
     (3.7, 1200, 1224, 0.86, 0),     # site hold
     (4.32, 1900, 1000, 0.50, 0),    # L2 pull-back to top row (z 0.50, cx 1900: site+horse+vase all fully in frame)
     (6.5, 1800, 1500, 0.60, 0),     # middle glide down (keeps a free caption band in L2/L3)
     (8.47, 2700, 2309, 0.88, 0),    # vase punch ("stolen")
     (9.1, 2700, 2309, 0.89, 0),     # vase hold
     (10.93, 2700, 2300, 0.89, 0),   # vase drift (Homer tag above)
     (12.5, 1800, 2100, 0.55, 0),    # glide down (L3 tail)
     (15.56, 1800, 2300, 0.44, 0),   # L4 cluster Rows A/B
     (17.5, 1800, 4200, 0.43, 0),    # glide to Rows C/D
     (19.66, 2700, 6309, 0.88, 0),   # hektor punch ("funeral")
     (20.3, 2700, 6309, 0.89, 0),    # hektor hold
     (21.39, 1800, 3900, 0.55, 0),   # L5 glide toward aeneid
     (24.09, 2700, 3909, 0.88, 0),   # aeneid punch ("Virgil's")
     (24.7, 2700, 3909, 0.89, 0),    # aeneid hold
     (26.0, 2700, 3900, 0.90, 0),    # aeneid drift
     (27.46, 1800, 2600, 0.55, 0),   # L6 glide toward schliemann
     (29.22, 900, 2309, 0.88, 0),    # schliemann punch ("Heinrich")
     (29.9, 900, 2309, 0.89, 0),     # schliemann hold
     (30.45, 900, 5524, 0.85, 0),    # dig punch ("dug")
     (31.1, 900, 5524, 0.86, 0),     # dig hold
     (32.5, 900, 5510, 0.87, 0),     # dig drift (Hisarlik beat)
     (33.04, 2700, 5467, 0.98, 0),   # sophia punch ("found") + REAL stamp 33.35
     (33.7, 2700, 5467, 0.99, 0),    # sophia hold
     (34.13, 900, 3124, 0.85, 0),    # excavation punch ("Nine")
     (34.8, 900, 3124, 0.86, 0),     # excavation hold
     (35.47, 900, 6324, 0.85, 0),    # ramp punch ("mound")
     (36.1, 900, 6324, 0.86, 0),     # ramp hold
     (37.49, 900, 6310, 0.87, 0),    # ramp hold (gentle drift; captions 45/46/47 ride y0=100 here)
     (37.59, 2700, 3124, 0.90, 0),   # priams punch ("three") — 0.1s snap; z 0.90: vase ends 93, y0=100 free
     (38.7, 2700, 3124, 0.91, 0),    # priams hold through caption 48 (ends 38.38)
     (38.78, 2700, 4724, 0.95, 0),   # odeon punch ("Rome") — z 0.95: y0=150 free (aeneid ends 127), fixes caption 49
     (39.18, 2700, 4724, 0.96, 0),   # odeon hold (ROME tag on screen at t0+0.4)
     (39.58, 900, 4724, 0.85, 0),    # walls punch ("One")
     (40.2, 900, 4724, 0.86, 0),     # walls hold
     (41.2, 900, 4710, 0.87, 0),     # walls drift (BURNED stamp 41.20)
     (43.0, 900, 4710, 0.88, 0),     # walls drift 2 (arrowheads/bones)
     (45.40, 1800, 5300, 0.43, 0),   # L9 cluster Rows C-F (cy 5300: row C fully in frame, slot-1 band free)
     (47.45, 1800, 5300, 0.43, 0),   # hold the cluster through caption 59 (ends 47.45); slot 1 free
     (47.55, 900, 3867, 0.98, 0),    # hittite punch ("Wilusa") — 0.1s snap; caption 60 rides y0=1700
     (48.1, 900, 3867, 0.99, 0),     # hittite hold
     (51.0, 900, 3867, 0.99, 0),     # hold the punch through captions 60-64 (CTA_T 51.0)
     (53.0, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (55.0, 1800, 3200, 0.30, 0),
    ]
def cam(t):
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]

# tags: (photo key, text, t0, slot, dx). Slot is relative to the photo's
# screen box at draw time: below1 = photo bottom + 20px, below2 = + 80px,
# above = photo top - 70px. dx shifts the centred tag horizontally.
# Every t0 is an exact word start in voice/words.json.
# Tags: every t0 is an exact word start in voice/words.json. Tag 4 ("HOMER")
# uses slot "above" so it cannot collide with tag 3 ("A TEN-YEAR SIEGE",
# below1, still alive until 11.97); tag 7 ("SEVEN CENTURIES") likewise
# "above" vs tag 6 below1. The Priam's Treasure tag carries the BEAT-NOTES
# correction (Troy II, 1,000 years too early for Homer's Troy).
TAGS = [
        ("horse_replica", "THE WOODEN HORSE", 0.0, "below1", 0),
        ("troy_site", "TROY WAS REAL", 3.03, "below1", 0),
        ("iliad_vase", "A TEN-YEAR SIEGE", 8.47, "below1", 0),
        ("iliad_vase", "HOMER \u2014 8TH CENTURY BC", 10.93, "above", 0),
        ("hektor_ransom", "ENDS WITH A FUNERAL", 19.66, "below1", 0),
        ("aeneid_ms", "VIRGIL'S AENEID", 24.09, "below1", 0),
        ("aeneid_ms", "SEVEN CENTURIES AFTER HOMER", 25.46, "above", 0),
        ("schliemann", "HEINRICH SCHLIEMANN", 29.22, "below1", 0),
        ("schliemann_dig", "DUG INTO HISARLIK", 30.45, "below1", 0),
        ("sophia_treasure", "THE GOLD OF TROY II", 33.04, "below1", 0),
        ("excavation", "NINE CITIES \u00b7 ONE MOUND", 34.13, "below1", 0),
        ("troy_ramp", "ONE ON TOP OF THE LAST", 35.47, "below1", 0),
        ("priams_treasure", "TROY II GOLD \u2014 1,000 YEARS TOO EARLY", 37.49, "below1", 0),
        ("odeon", "ROME \u00b7 TROY IX", 38.78, "below1", 0),
        ("troy_walls", "TROY VIIa \u2014 BURNED c. 1180 BC", 39.58, "below1", 0),
        ("hittite_treaty", "WILUSA \u2014 THE HITTITE NAME", 47.45, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the troy_site hub to every photo — the
# rail is the spoke distributor (site -> rail spoke, rail -> Row A, chains
# down each column, one cross-link at Row A, site -> horse opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # troy_site -> horse_replica (city + legend)
    ((1200, 1076), (1200, 1320), 0.0, 1.2),     # troy_site -> rail
    ((900, 1320), (900, 1569), 27.46, 1.2),     # rail -> schliemann
    ((2700, 1320), (2700, 1641), 4.42, 1.2),    # rail -> iliad_vase
    ((900, 2231), (900, 2501), 33.35, 1.2),     # schliemann -> excavation (draws at "city", covers (l) 34.0)
    ((900, 2899), (900, 3144), 45.40, 1.2),     # excavation -> hittite_treaty
    ((900, 3856), (900, 4087), 45.40, 1.2),     # hittite_treaty -> troy_walls
    ((900, 4513), (900, 4902), 39.58, 1.2),     # troy_walls -> schliemann_dig
    ((900, 5298), (900, 5687), 34.13, 1.2),     # schliemann_dig -> troy_ramp
    ((2700, 2159), (2700, 2310), 34.13, 1.2),   # iliad_vase -> priams_treasure
    ((2700, 3090), (2700, 3153), 34.13, 1.2),   # priams_treasure -> aeneid_ms
    ((2700, 3847), (2700, 4061), 34.13, 1.2),   # aeneid_ms -> odeon
    ((2700, 4539), (2700, 4716), 34.13, 1.2),   # odeon -> sophia_treasure
    ((2700, 5484), (2700, 5638), 15.56, 1.2),   # sophia_treasure -> hektor_ransom (draws at L4, covers (l) 17.0-19.66)
    ((1164, 1900), (2436, 1900), 27.46, 1.2),   # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: horse_replica (hook), troy_site, troy_walls, hittite_treaty.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((2400, 800), 260, 220, 0.35, 0.5),    # horse_replica (the horse)
    ((1200, 800), 300, 240, 3.03, 0.5),    # troy_site (the real city)
    ((2700, 1900), 220, 220, 8.47, 0.5),   # iliad_vase (stolen queen) — covers the (l) gap to 17.0
    ((2700, 5900), 220, 220, 19.66, 0.5),  # hektor_ransom (funeral)
    ((2700, 3500), 220, 300, 21.39, 0.5),  # aeneid_ms (Virgil) — covers 21.39-27.55
    ((900, 5100), 260, 180, 30.45, 0.5),   # schliemann_dig (dug) — covers 30.5-32.78
    ((2700, 5100), 220, 320, 32.78, 0.5),  # sophia_treasure (found) — covers 33.0
    ((900, 4300), 260, 200, 41.20, 0.5),   # troy_walls (burned layer)
    ((900, 3500), 220, 300, 47.45, 0.5),   # hittite_treaty (Wilusa) — centre x=900 (was 2700: aeneid's spot)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1870" at L6 (spoken "eighteen" 27.55), "1180 BC" at L8
# (spoken "eleven" 41.74). ~2.5s each. "Eighth century" (L3) is a CENTURY,
# not a year — no year card; the era lives in the HOMER tag instead.
YEAR_CARDS = [(27.55, 30.05, "1870"), (41.74, 44.24, "1180 BC")]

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

# ---------- shared geometry (draw + audit use the same functions) ----------
def card_screen_box(cd, t):
    """Screen box (x0,y0,x1,y1) of a card's visible extent (photo/paper +
    border, NOT the transparent pad) at time t, or None if not yet appeared
    or fully off-frame."""
    if t < cd["t0"]:
        return None
    C = cam(t)
    # world rect of the visible card: centre +- (w/2+14, h/2+14) for photos
    # (border 14); papers have no border.
    if cd["kind"] == "make_card":
        hw, hh = cd["w"]/2 + 14, cd["h"]/2 + 14
    else:
        hw, hh = cd["w"]/2, cd["h"]/2
    cx, cy = cd["c"]
    corners = [to_screen((cx-hw, cy-hh), C), to_screen((cx+hw, cy-hh), C),
               to_screen((cx+hw, cy+hh), C), to_screen((cx-hw, cy+hh), C)]
    xs = [p[0] for p in corners]; ys = [p[1] for p in corners]
    box = (min(xs), min(ys), max(xs), max(ys))
    if box[2] < 0 or box[0] > W or box[3] < 0 or box[1] > H:
        return None
    return box

_TAG_FONT = None
def tag_font():
    global _TAG_FONT
    if _TAG_FONT is None:
        _TAG_FONT = font(MONO, TAG_FONT_PX)
    return _TAG_FONT

def tag_screen_box(tag, t):
    """Screen box of a tag's black bar at time t, or None if not typing /
    faded / off-frame. The box is computed from the CURRENT camera, so the
    audit and the draw path agree exactly."""
    key, txt, t0, slot, dx = tag
    if t < t0:
        return None
    life = 1 - ss((t-t0-3.5)/.5)
    if life <= 0:
        return None
    C = cam(t); z = C[2]
    ph = PHOTO[key]
    ax, ay = to_screen(ph["c"], C)
    # screen half-height = world half-height * z (card_M scales image px by
    # 1/R into world units, world_M scales world by z — no R here).
    half_h = ph["h"] * z / 2
    if slot == "below1":
        ty = ay + half_h + 20
    elif slot == "below2":
        ty = ay + half_h + 80
    else:  # above
        ty = ay - half_h - 70
    fm = tag_font()
    tw = fm.getbbox(txt + "_")[2]
    qx = ax - tw/2 + dx
    box = (qx-10, ty-4, qx+tw+10, ty+44)
    if box[2] < 0 or box[0] > W or box[3] < 0 or box[1] > H:
        return None
    return box

def draw_overlays(img, t, C):
    pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
    z = C[2]
    for c, rx, ry, t0, du in ELLS:
        if t < t0: continue
        pts = wobble_ellipse(c, rx, ry, clamp((t-t0)/du), C, seed=t0)
        d.line([tuple(p) for p in pts], fill=RED+(240,), width=max(4, int(6*z)), joint="curve")
    for A_, B_, t0, du in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(230,), width=max(4, int(8*z)))
        for p in (a, b): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))
    fm = tag_font()
    for tag in TAGS:
        key, txt, t0, slot, dx = tag
        if t < t0: continue
        life = 1 - ss((t-t0-3.5)/.5)
        if life <= 0: continue
        box = tag_screen_box(tag, t)
        if box is None: continue
        LA = int(235*life)
        n = min(len(txt), int((t-t0)*TAG_CPS)); s = txt[:n]
        if n < len(txt) or (int(t*2.5) % 2 == 0 and t-t0 < 3): s += "_"
        d.rectangle([box[0], box[1], box[2], box[3]], fill=(14, 14, 14, LA))
        d.text((box[0]+10, box[1]+6), s, font=fm, fill=(235, 235, 228, LA))
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

def text_center(d, y, s, f, fill):
    w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=fill)

def screen_overlays(img, t):
    out = img.astype(np.float32)
    for (t0, t1, ytxt) in YEAR_CARDS:
        if t0 < t < t1:
            a = ss((t-t0)/.3) * (1-ss((t-(t1-0.4))/.4))
            out *= 1 - .30*a
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f2 = font(SERIF, 200); s2 = ytxt
            w2 = f2.getbbox(s2)[2]
            d.text(((W-w2)/2, 420), s2, font=f2, fill=(240, 236, 225, al))
            d.line([(W/2-180, 670), (W/2+180, 670)], fill=RED+(al,), width=8)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
    # end card (TITLE/CTA): dim board + title + CTA lines, fade to black
    if t > CTA_T:
        a = ss((t-CTA_T)/.6); fade = 1 - ss((t-(DUR-0.6))/.6)
        out *= (1 - .85*a)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 700, CTA_TITLE, font(SERIF, 110), RED+(al,))
        text_center(d, 880, CTA_SUB1, font(MONO, 40), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column). "A FEW WEEKS" is 900 wide (two lines) — it fits
    # the middle gap (1350-2250 clears both columns).
    add(make_paper([('TEN-YEAR SIEGE', 36)], 400, 200), 1800, 2350, 0, 4.42, "make_paper", 400, 200)
    add(make_paper([('A FEW WEEKS', 36), ('IN THE TENTH YEAR', 36)], 900, 260), 1800, 2650, 0, 15.56, "make_paper", 900, 260)
    add(make_paper([('NINE CITIES', 36), ('ONE MOUND', 36)], 900, 260), 1800, 4700, 0, 34.13, "make_paper", 900, 260)
    add(make_paper([('WILUSA', 36), ('THE HITTITE NAME', 36)], 500, 300), 1800, 5900, 0, 45.40, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["troy_site"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["troy_site"]["h"])
    add(make_card(IMG["horse_replica"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["horse_replica"]["h"])
    add(make_card(IMG["iliad_vase"], 500), 2700, 1900, -2, 4.42, "make_card", 500, PHOTO["iliad_vase"]["h"])
    add(make_card(IMG["hektor_ransom"], 500), 2700, 5900, -2, 15.56, "make_card", 500, PHOTO["hektor_ransom"]["h"])
    add(make_card(IMG["aeneid_ms"], 500), 2700, 3500, 2, 21.39, "make_card", 500, PHOTO["aeneid_ms"]["h"])
    add(make_card(IMG["schliemann"], 500), 900, 1900, 2, 27.46, "make_card", 500, PHOTO["schliemann"]["h"])
    add(make_card(IMG["schliemann_dig"], 600), 900, 5100, -2, 27.46, "make_card", 600, PHOTO["schliemann_dig"]["h"])
    add(make_card(IMG["sophia_treasure"], 500), 2700, 5100, 2, 27.46, "make_card", 500, PHOTO["sophia_treasure"]["h"])
    add(make_card(IMG["excavation"], 600), 900, 2700, 2, 33.35, "make_card", 600, PHOTO["excavation"]["h"])  # appears at "city" (33.35) so the L6->L7 whip is never a void
    add(make_card(IMG["troy_ramp"], 600), 900, 5900, -2, 34.13, "make_card", 600, PHOTO["troy_ramp"]["h"])
    add(make_card(IMG["priams_treasure"], 500), 2700, 2700, -2, 34.13, "make_card", 500, PHOTO["priams_treasure"]["h"])
    add(make_card(IMG["odeon"], 600), 2700, 4300, 2, 34.13, "make_card", 600, PHOTO["odeon"]["h"])
    add(make_card(IMG["troy_walls"], 600), 900, 4300, 2, 39.58, "make_card", 600, PHOTO["troy_walls"]["h"])
    add(make_card(IMG["hittite_treaty"], 500), 900, 3500, -2, 45.40, "make_card", 500, PHOTO["hittite_treaty"]["h"])
    # Three verdict stamps, all on place/dig photos, never bodies. All persist.
    # MYTH on the horse (legend, not fact); REAL on the treasure find (the
    # city underneath is real); BURNED on the Troy VIIa walls.
    return [(make_stamp("MYTH"), (2400, 800), -12, 1.42, None),
            (make_stamp("REAL"), (2700, 5100), -12, 33.35, None),
            (make_stamp("BURNED"), (900, 4300), -12, 41.20, None)]

SHAKE_TIMES = (1.42, 33.35, 41.20)  # stamp slams: MYTH (never) + REAL (city) + BURNED (burned); shake 0.35 s, RGB split 0.2 s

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
