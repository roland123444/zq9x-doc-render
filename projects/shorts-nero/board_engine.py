"""Nero — SHORT (vertical 9:16, #41). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Troy vertical short engine
(projects/shorts-troy/board_engine.py). ONE continuous camera over one
3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/nero-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.83s, film DUR 57.8s = 1,734 frames.
14 photos, each once; rome_map (Lanciani Forma Urbis Romae Tav. 01,
cropped to the map frame) is the feathered background map, not a card.
Four YEAR_CARDs (64 AD at L2, 59 AD + 62 AD at L7, 68 AD at L8), two
stamps (LIE on the violin, RUMOUR on the intaglio). NO KILLED stamp —
no verified killing-site place photo exists (prep decision).

LEGEND vs EVIDENCE (standing rule, BEAT-NOTES.md): the fiddle is LEGEND —
stamped LIE, never presented as fact; Nero played the cithara/lyre
(intaglio), not a bowed fiddle (invented ~11th century). The fire is
EVIDENCE — Tacitus, Annals 15.38-44. The song of Troy's fall is RUMOUR
per Tacitus (Suetonius/Dio state it as fact) — stamped RUMOUR, never
asserted. The blame of the Christians is ATTRIBUTED to Tacitus
(Annals 15.44). The last words are ATTRIBUTED to Suetonius. Busts,
coins and reliefs are ancient artefacts, labelled as such, never as
photographs of the man. NEVER generate a likeness of Nero. NEVER use a
film/TV still or poster. No free footage planned.

ADAPTATION NOTES (machinery kept from the Troy engine):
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
full newspaper page, any image of Nero presented as a photograph of the
man, any fake photograph of a real person, any film/TV still. Tags type
at 22 chars/s. No child, no blood close-up, no bodies, no gore, no
sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    nero_bust="nero_bust.jpg", violin="violin.jpg",
    fire_painting="fire_painting.jpg", circus_maximus="circus_maximus.jpg",
    anzio="anzio.jpg", intaglio="intaglio.jpg",
    torches="torches.jpg", domus_aurea="domus_aurea.jpg",
    piranesi="piranesi.jpg", sebasteion="sebasteion.jpg",
    waterhouse="waterhouse.jpg", glyptothek="glyptothek.jpg",
    forum="forum.jpg", aureus="aureus.png",
    rome_map="rome_map.jpg").items()}
# Crops (briefed): anzio tight on the cliff + grotto arches (modern
# beachgoers at the bottom are OUT). PHOTO heights below are computed from
# the CROPPED aspect so audit and draw agree. rome_map is pre-cropped to
# the map frame (assets/rome_map.jpg IS the crop; the full Tavola 01 sheet
# is NOT in the repo).
CROPS = {"anzio": (0, 200, 1920, 1100)}  # on the 1920x1440 download

W, H, FPS = 1080, 1920, 30
DUR = 57.8  # 1,734 frames; voice 55.83 + 1.97 tail (film 57.8s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.8-57.8)
CTA_TITLE = "NERO"   # red serif title
CTA_SUB1 = "THE FIDDLE WAS A LIE"  # mono (spoken in L9 + on screen)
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
# Layout: hub row y~800 — nero_bust (700w) at (1200,800), violin (600w)
# at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# rome_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is nero_bust, not the map). World
# heights h are measured from the real image aspect.
LAYOUT = [
    ("nero_bust", 1200, 800, 700), ("violin", 2400, 800, 600),
    ("fire_painting", 900, 1900, 600), ("circus_maximus", 2700, 1900, 600),
    ("anzio", 900, 2700, 600), ("intaglio", 2700, 2700, 500),
    ("torches", 900, 3500, 600), ("domus_aurea", 2700, 3500, 600),
    ("piranesi", 900, 4300, 600), ("sebasteion", 2700, 4300, 500),
    ("waterhouse", 900, 5100, 600), ("glyptothek", 2700, 5100, 500),
    ("forum", 900, 5900, 600), ("aureus", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: rome_map (Lanciani Forma Urbis Romae Tav. 01, cropped to the
# map frame 3470x2240, aspect 1.549) feathered behind the top area, like
# the longs' build_bg maps. MAP_W=2000 -> MAP_H = 1291. Board px, NOT
# R-multiplied: a map of world width 2000 occupies 2000 board px. Covers
# x 800-2800, y 150-1441 (centre (1800, 795)) — behind the nero_bust+violin
# hub row, ending above Row A.
MAP_KEY = "rome_map"
MAP_CX, MAP_CY = 1800, 795
MAP_X0, MAP_Y0, MAP_W, MAP_H = 800, 150, 2000, 1291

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
# Camera: start on the nero_bust+violin top row + hook z~0.55; punch-in
# z 0.85-0.95 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.44 for both columns to fit fully in frame at 1080 wide);
# pull-back to full board z=0.30 completes at 53.8 (CTA text appears at
# CTA_T 53.8 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: L1 "fiddle" (3.83) IS punched (violin + LIE stamp);
# L9 "fiddle" (51.22) is NOT re-punched — punched at the L1 naming (3.83);
# L9 holds the Rows E/F cluster instead. L4 "Tacitus" (23.01) is NOT
# re-punched — the intaglio punch at "sang" (20.45) covers the beat.
# Snaps (0.05s keys) are used to leave a punch while its tag is still
# alive; glides only after the tag dies (t0+4.0).
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: nero_bust+violin hub row + hook
     (1.06, 1200, 1224, 0.85, 0),    # bust punch ("fiddled")
     (1.7, 1200, 1224, 0.86, 0),     # bust hold
     (3.83, 2400, 1224, 0.85, 0),    # violin punch ("fiddle") + LIE stamp 3.83
     (4.5, 2400, 1224, 0.86, 0),     # violin hold
     (5.0, 1800, 1100, 0.50, 0),     # pull-back to top row (L2 starts 5.79)
     (6.96, 900, 2324, 0.85, 0),     # fire punch ("fire")
     (7.87, 900, 2324, 0.86, 0),     # fire hold
     (7.92, 2700, 2324, 0.85, 0),    # circus punch ("Circus") — 0.05s snap
     (8.6, 2700, 2324, 0.86, 0),     # circus hold
     (10.0, 1800, 2100, 0.55, 0),    # glide down (L2 tail)
     (12.5, 1800, 2600, 0.50, 0),    # glide (L2 tail / L3 approach)
     (14.3, 1800, 2650, 0.51, 0),    # L3 drift (L3 starts 14.30)
     (16.12, 900, 3124, 0.85, 0),    # anzio punch ("Antium")
     (16.8, 900, 3124, 0.86, 0),     # anzio hold
     (18.2, 900, 3110, 0.87, 0),     # anzio drift ("gardens")
     (20.40, 900, 3110, 0.87, 0),    # anzio hold (tag dies 20.12)
     (20.45, 2700, 3079, 0.95, 0),   # intaglio punch ("sang") — 0.05s snap
     (21.1, 2700, 3079, 0.96, 0),    # intaglio hold
     (23.0, 2700, 3070, 0.96, 0),    # intaglio drift ("Tacitus")
     (24.23, 2700, 3079, 0.95, 0),   # intaglio hold at RUMOUR stamp
     (25.5, 2700, 3060, 0.96, 0),    # intaglio drift (L5 starts 25.05)
     (27.0, 2700, 3050, 0.97, 0),    # intaglio drift 2
     (27.72, 2700, 3050, 0.97, 0),   # hold (rumour tag dies 27.01)
     (27.77, 900, 3924, 0.85, 0),    # torches punch ("blamed") — 0.05s snap
     (28.4, 900, 3924, 0.86, 0),     # torches hold
     (30.5, 900, 3910, 0.87, 0),     # torches drift ("torn")
     (32.0, 900, 3900, 0.88, 0),     # torches drift 2 ("gardens" 32.35)
     (34.57, 900, 3900, 0.88, 0),    # hold (L6 starts 33.39)
     (34.62, 2700, 3924, 0.85, 0),   # domus punch ("golden") — 0.05s snap
     (35.3, 2700, 3924, 0.86, 0),    # domus hold
     (36.0, 2700, 3910, 0.87, 0),    # domus drift
     (38.09, 2700, 3910, 0.87, 0),   # hold (domus tag dies 38.62; L7 starts 36.93)
     (38.14, 2700, 4679, 0.95, 0),   # sebasteion punch ("Agrippina") — 0.05s snap
     (38.8, 2700, 4679, 0.96, 0),    # sebasteion hold
     (40.49, 2700, 4679, 0.96, 0),   # hold
     (40.54, 1800, 5100, 0.43, 0),   # cluster snap ("Octavia") — 0.05s snap; paper 4 + Rows E/F
     (41.5, 1800, 5100, 0.43, 0),    # cluster hold
     (42.87, 1800, 5100, 0.43, 0),   # cluster hold (L8 starts 42.92)
     (45.93, 1800, 5100, 0.43, 0),   # hold (Octavia tag dies 44.54)
     (45.98, 2700, 5479, 0.95, 0),   # glyptothek punch ("Nero") — 0.05s snap
     (46.6, 2700, 5479, 0.96, 0),    # glyptothek hold
     (48.0, 2700, 5470, 0.96, 0),    # glyptothek drift ("Suetonius" 47.38)
     (49.8, 2700, 5460, 0.97, 0),    # glyptothek drift 2 ("artist" 49.80)
     (51.10, 2700, 5460, 0.97, 0),   # hold (Public Enemy tag dies 49.98; L9 starts 51.15)
     (51.15, 1800, 5490, 0.43, 0),   # L9 cluster snap — 0.05s snap
     (53.0, 1800, 5490, 0.43, 0),    # cluster hold
     (53.9, 1800, 5490, 0.43, 0),    # cluster hold through caption 67 (ends 53.87)
     (57.8, 1800, 3200, 0.30, 0),    # pull-back to full board (runs 53.9-57.8, behind the CTA text)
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
        ("nero_bust", "THE FIDDLE — A LIE", 0.0, "below1", 0),
        ("fire_painting", "THE FIRE — 64 AD", 6.96, "below1", 0),
        ("circus_maximus", "CIRCUS MAXIMUS", 7.92, "below1", 0),
        ("anzio", "ANTIUM — 35 MILES", 16.12, "below1", 0),
        ("intaglio", "HE SANG OF TROY'S FALL", 20.45, "below1", 0),
        ("intaglio", "TACITUS CALLS IT A RUMOUR", 23.01, "above", 0),
        ("torches", "TACITUS, ANNALS 15.44", 27.77, "below1", 0),
        ("domus_aurea", "DOMUS AUREA — THE GOLDEN HOUSE", 34.62, "below1", 0),
        ("sebasteion", "AGRIPPINA — 59 AD", 38.14, "below1", 0),
        ("sebasteion", "OCTAVIA — 62 AD", 40.54, "above", -60),
        ("glyptothek", "PUBLIC ENEMY — 68 AD", 45.98, "below1", 0),
        ("forum", "THE FIDDLE WAS A LIE", 51.15, "below1", 110),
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
    ((1564, 800), (2086, 800), 0.0, 1.2),       # nero_bust -> violin (emperor + legend)
    ((1200, 1280), (1200, 1320), 0.0, 1.2),     # nero_bust -> rail
    ((900, 1320), (900, 1647), 5.79, 1.2),      # rail -> fire_painting
    ((2700, 1320), (2700, 1687), 5.79, 1.2),    # rail -> circus_maximus
    ((900, 2153), (900, 2546), 14.30, 1.2),     # fire_painting -> anzio
    ((2700, 2113), (2700, 2306), 19.68, 1.2),   # circus_maximus -> intaglio
    ((900, 2854), (900, 3328), 25.05, 1.2),     # anzio -> torches
    ((2700, 3094), (2700, 3261), 33.39, 1.2),   # intaglio -> domus_aurea
    ((900, 3672), (900, 4118), 33.39, 1.2),     # torches -> piranesi
    ((2700, 3739), (2700, 3910), 36.93, 1.2),   # domus_aurea -> sebasteion
    ((900, 4482), (900, 4917), 36.93, 1.2),     # piranesi -> waterhouse
    ((2700, 4690), (2700, 4746), 42.92, 1.2),   # sebasteion -> glyptothek
    ((900, 5283), (900, 5686), 51.15, 1.2),     # waterhouse -> forum
    ((2700, 5454), (2700, 5763), 51.15, 1.2),   # glyptothek -> aureus
    ((1214, 1900), (2386, 1900), 5.79, 1.2),    # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: horse_replica (hook), troy_site, troy_walls, hittite_treaty.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 750), 280, 350, 1.06, 0.5),    # nero_bust (the emperor's face)
    ((2400, 800), 260, 180, 3.83, 0.5),    # violin (the instrument that did not exist)
    ((900, 1900), 260, 200, 6.96, 0.5),    # fire_painting (the burning city)
    ((2700, 1900), 260, 170, 7.92, 0.5),   # circus_maximus (where the fire started)
    ((750, 2700), 200, 100, 16.12, 0.5),   # anzio (the grotto arches, left of centre)
    ((2700, 2700), 200, 300, 20.45, 0.5),  # intaglio (the lyre he actually played)
    ((900, 3500), 260, 140, 27.77, 0.5),   # torches (the gardens)
    ((2700, 3500), 260, 190, 34.62, 0.5),  # domus_aurea (the golden palace)
    ((2700, 4300), 200, 300, 38.14, 0.5),  # sebasteion (Agrippina crowning Nero)
    ((2700, 5100), 200, 280, 45.98, 0.5),  # glyptothek (the fallen emperor)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1870" at L6 (spoken "eighteen" 27.55), "1180 BC" at L8
# (spoken "eleven" 41.74). ~2.5s each. "Eighth century" (L3) is a CENTURY,
# not a year — no year card; the era lives in the HOMER tag instead.
YEAR_CARDS = [(6.14, 7.54, "64 AD"), (39.18, 40.58, "59 AD"), (41.82, 43.22, "62 AD"), (43.27, 44.67, "68 AD")]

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
    # either photo column). "SIX DAYS" is 900 wide (two lines) — it fits
    # the middle gap (1350-2250 clears both columns).
    add(make_paper([('SIX DAYS', 36), ('TEN OF FOURTEEN', 36)], 900, 260), 1800, 2350, 0, 5.79, "make_paper", 900, 260)
    add(make_paper([('35 MILES', 36), ('TO ANTIUM', 36)], 500, 300), 1800, 3150, 0, 14.30, "make_paper", 500, 300)
    add(make_paper([('TACITUS', 36), ('ANNALS 15.44', 36)], 900, 260), 1800, 5000, 0, 25.05, "make_paper", 900, 260)
    add(make_paper([('OCTAVIA', 36), ('WIFE — 62 AD', 36)], 500, 300), 1800, 5550, 0, 36.93, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["nero_bust"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["nero_bust"]["h"])
    add(make_card(IMG["violin"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["violin"]["h"])
    add(make_card(IMG["fire_painting"], 600), 900, 1900, -2, 5.79, "make_card", 600, PHOTO["fire_painting"]["h"])
    add(make_card(IMG["circus_maximus"], 600), 2700, 1900, 2, 5.79, "make_card", 600, PHOTO["circus_maximus"]["h"])
    add(make_card(IMG["anzio"], 600, crop=CROPS["anzio"]), 900, 2700, -2, 14.30, "make_card", 600, PHOTO["anzio"]["h"])
    add(make_card(IMG["intaglio"], 500), 2700, 2700, 2, 19.68, "make_card", 500, PHOTO["intaglio"]["h"])
    add(make_card(IMG["torches"], 600), 900, 3500, -2, 25.05, "make_card", 600, PHOTO["torches"]["h"])
    add(make_card(IMG["domus_aurea"], 600), 2700, 3500, 2, 33.39, "make_card", 600, PHOTO["domus_aurea"]["h"])
    add(make_card(IMG["piranesi"], 600), 900, 4300, -2, 33.39, "make_card", 600, PHOTO["piranesi"]["h"])
    add(make_card(IMG["sebasteion"], 500), 2700, 4300, 2, 36.93, "make_card", 500, PHOTO["sebasteion"]["h"])
    add(make_card(IMG["waterhouse"], 600), 900, 5100, -2, 36.93, "make_card", 600, PHOTO["waterhouse"]["h"])
    add(make_card(IMG["glyptothek"], 500), 2700, 5100, 2, 42.92, "make_card", 500, PHOTO["glyptothek"]["h"])
    add(make_card(IMG["forum"], 600), 900, 5900, -2, 51.15, "make_card", 600, PHOTO["forum"]["h"])
    add(make_card(IMG["aureus"], 500), 2700, 5900, 2, 51.15, "make_card", 500, PHOTO["aureus"]["h"])
    # Two verdict stamps, both on the legend/rumour, never on bodies.
    # LIE on the violin (the fiddle did not exist yet); RUMOUR on the
    # intaglio (Tacitus reports the song as rumour only). NO KILLED stamp.
    return [(make_stamp("LIE"), (2400, 800), -12, 3.83, None),
            (make_stamp("RUMOUR"), (2700, 2700), -12, 24.23, None)]

SHAKE_TIMES = (3.83, 24.23)  # stamp slams: LIE (fiddle) + RUMOUR (song); shake 0.35 s, RGB split 0.2 s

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
