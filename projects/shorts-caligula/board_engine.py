"""Caligula — SHORT (vertical 9:16, #38). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Boudica vertical short engine
(projects/shorts-boudica/board_engine.py), itself forked from Qin Shi Huang /
Frank Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400
board world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, KILLED stamps, YEAR_CARD, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/caligula-s1/
(BEAT-NOTES.md + STATE.md). Voice 54.15s, film DUR 56.1s = 1,683 frames.
12 photos, each once; the 14 AD provinces map is a photo CARD (map, Row A) —
no background map. The Louvre marble bust is the HUB (1200w, square crop of
the Raddato 3026x4606 photo), tagged as a bust. One KILLED stamp, on the
PLACE photo only (Palatine Hill, L8 "stabbed" 45.21). Three YEAR_CARDs:
37 AD (L3, "thirty-seven" 13.05), 40 AD (L7, "forty" 35.47), 41 AD (L8,
"forty-one" 43.72).

HARD FLAGS (BEAT-NOTES.md): say "consul" NOT "senator" for the horse
appointment (the long's title says senator — the short says consul, which
is accurate); the horse story is a PLAN, never acted out (Suetonius "it is
said he planned"); NEVER call Caligula mad; no certain likeness of Caligula
exists — bust/statue photos only, never a generated face, never present an
illustration as a real likeness. The hub bust is the Raddato Louvre marble
bust photo (CC BY-SA 2.0) — NOT the prep's "Caligula bust.jpg" (357x600,
which would upscale 3.3x and read blurry at 40% frame width); one bust
only, no second bust photo anywhere in the film. The St Mark's bronze
horses are tagged "NOT INCITATUS, NO IMAGE OF HIM EXISTS". The Domus
Augustana photo is tagged as the Palatine palace area, never "the corridor
where he died". The Turner Bay of Baiae is a PAINTING (1823), tagged so.
No free-footage clip exists or is specified — do not add one. No body
photos anywhere in this story.

ADAPTATION NOTES (machinery kept from the Boudica engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has no map (MAP_KEY None).
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above). Type at 22 chars/s,
    fade at t0+3.5. Font Courier Prime Bold 38. A tag box counts only when
    ENTIRELY off-frame (strict rule). CAMERA NEVER LEAVES A PUNCH UNTIL
    ITS TAG DIES (t0+4.0): every punch-to-punch move is a 0.05s snap at
    exactly the dying tag's t0+4.0 (or later), never a glide mid-tag.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the bust
    hub (y=1620) + vertical chains down each column (each photo linked to
    the one above it) + cross-links at Rows A and C + diagonal links to
    the closing Turner photo. Every rope draws progressively on its
    photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). L3 cluster (1800,3500) z=0.42 and L7
    cluster (1800,4500) z=0.42 so all photos in view are FULLY in frame
    and the year card sits in the middle-column gap over bare board.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARDs: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment (37/40/41 AD). CTA_T =
    DUR-4.0: dim board + red serif title (90px — a 110px title clipped at
    1,108px in an earlier short) + mono subs at 32px (the full 50-char
    SUB1 measures 1,151px at 40px, 921px at 32px — under the 1,000px cap
    with 79px margins), fade to black over the last 0.6s.
 9. Stamps: KILLED x1, on the PLACE photo only (Palatine Hill, L8
    "stabbed" 45.21). Persists. Never on bodies.
10. Crops (briefed, at the make_card call site via CROPS): bust square
    head-and-shoulders (100,60,1820,2100); caliga drops the German museum
    label (650,60,1920,1206); temple drops the modern green roof
    (0,0,1920,1240); jerusalem drops the car/canopy bottom (0,0,1920,1300).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person (especially any
portrait of Caligula — none exists), calling Caligula "mad" or "senator"
for the horse appointment, any claim the horse WAS made consul, any
"61 AD" year card, any pin of the assassination corridor.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    bust="bust.jpg", horses="horses.jpg", map="map.png",
    caliga="caliga.jpg", germanicus="germanicus.jpg",
    baiae="baiae.jpg", denarius="denarius.jpg",
    temple="temple.jpg", jerusalem="jerusalem.jpg",
    palatine="palatine.jpg", claudius="claudius.jpg",
    turner="turner.jpg").items()}
# Crops (briefed): bust = square head-and-shoulders of the Louvre marble
# bust (head + neck + top of shoulders; the full portrait is 0.657 aspect
# and at 1200w would be 1424 world tall with the shoulders cut by the board
# top). caliga drops the German museum label at frame left. temple drops
# the modern green roof at the bottom. jerusalem drops the car + canopy at
# the bottom. All other photos used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect (after
# CROPS) so audit and draw agree. Portraits: germanicus (0.667 aspect) at
# 550w is 825 world tall; claudius (0.757) at 550w is 727. The map is the
# 1920px PNG render of the Commons file "Roman empire 14 AD (provinces)
# en.png" (Homoatrox, CC BY-SA 4.0) — ancient provinces, no modern borders.
# bust (hub, 1200w, square crop) is the Raddato Louvre marble bust photo
# (CC BY-SA 2.0); turner (closing) is Turner's 1823 Bay of Baiae painting.
CROPS = {"bust": (100, 60, 1820, 2100),
         "caliga": (650, 60, 1920, 1206),
         "temple": (0, 0, 1920, 1240),
         "jerusalem": (0, 0, 1920, 1300)}

W, H, FPS = 1080, 1920, 30
DUR = 56.1  # 1,683 frames; voice 54.15 + 1.95 tail (film 56.1s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (52.1-56.1)
CTA_TITLE = "CALIGULA"   # red serif title (90px; 436px wide)
CTA_SUB1 = "THE EMPEROR WHO TRIED TO MAKE HIS HORSE A CONSUL"  # mono (921px at 32px mono)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO background map
# (MAP_KEY None — bare board, Theranos precedent). The Louvre bust is the
# HUB photo CARD (bust, 1200w at (1800,820), square crop); the 14 AD map is
# a Row A photo card (map, 600w at (900,1950)).
# Layout: bust hub y~820 (1200w); two columns x=900 / x=2700, rows A-E
# y 1950-5150; closing Turner photo at (1800,5950). Papers at x=1800
# (P3 sits at (1200,4720) in the left-column gap, visible on the palatine
# punch).
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("bust", 1800, 820, 1200),
    ("map", 900, 1950, 600), ("horses", 2700, 1950, 600),
    ("caliga", 900, 2750, 600), ("germanicus", 2700, 2750, 550),
    ("baiae", 900, 3550, 600), ("denarius", 2700, 3550, 600),
    ("temple", 900, 4350, 600), ("jerusalem", 2700, 4350, 600),
    ("palatine", 900, 5150, 650), ("claudius", 2700, 5150, 550),
    ("turner", 1800, 5950, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No background map (MAP_KEY None). MAP_* constants stay defined so the
# audit's map-inside-board check has values to read; build_bg skips the
# map entirely when MAP_KEY is None.
MAP_KEY = None
MAP_CX, MAP_CY = 1800, 800
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1100, 230, 1400, 1140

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
    # Map hub background (feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.43-0.55, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the HORSES punch (hook, "horse" 0.76); glide to the bust
# for L2 ("Gaius" 5.95); punch-in z 0.85 on each named photo ON its trigger
# word, photo centre at screen y=600, cy = cy_photo + 360/z; L3 cluster
# (1800,3500) z=0.42 and L7 cluster (1800,4500) z=0.42 so all photos in view
# are FULLY in frame and the year card sits in the middle-column gap over
# bare board; pull-back to full board z=0.30 completes at 56.1 (CTA text
# appears at CTA_T 52.1 over the settling board). NEVER FROZEN: drift keys
# ~1s apart. 0.05s snaps at every tag-death boundary (9.38->9.43, 12.82->
# 12.87, 16.61->16.66, 20.66->20.71, 24.64->24.69, 28.69->28.74, 30.94->
# 30.99, 34.99->35.04, 37.76->37.81, 42.0->42.05, 47.81->47.86, 51.86->
# 51.91) so no 0.1s audit sample lands mid-whip and no tag is ever carried
# off-frame alive. Deliberate skips: the caliga and baiae beats have NO tag
# (oval + punch carry them) — a tag there would block the next punch until
# t0+4.0; L6 has one tag ("DRESSED AS THE GODS") so the L7 cluster can open
# in time for the 40 AD year card.
K = [
     (0.0, 2700, 2374, 0.85, 0),     # opening: horses punch (hook)
     (1.2, 2700, 2374, 0.86, 0),     # horses hold
     (2.0, 2700, 2360, 0.86, 0),     # horses drift
     (3.06, 2700, 2374, 0.85, 0),    # horses hold
     (4.0, 2700, 2374, 0.85, 0),     # horses hold (tag1 dies 4.0)
     (4.94, 2400, 1900, 0.70, 0),    # glide toward bust (L2 line start)
     (5.38, 2000, 1450, 0.78, 0),    # glide (tag2 starts typing)
     (5.95, 1800, 1334, 0.70, 0),    # bust punch ("Gaius")
     (6.5, 1800, 1334, 0.71, 0),     # bust hold
     (7.2, 1800, 1320, 0.71, 0),     # bust drift
     (8.2, 1800, 1334, 0.70, 0),     # bust hold
     (9.38, 1800, 1334, 0.70, 0),    # bust hold (snap setup; tag2 dies 9.38)
     (9.43, 900, 3174, 0.85, 0),     # caliga punch ("boots", snap)
     (10.1, 900, 3174, 0.86, 0),     # caliga hold ("wore", oval)
     (11.0, 900, 3160, 0.86, 0),     # caliga drift
     (11.98, 900, 3174, 0.85, 0),    # caliga hold (L3 line start)
     (12.82, 900, 3174, 0.85, 0),    # caliga hold (snap setup)
     (12.87, 1800, 3500, 0.42, 0),   # L3 cluster snap (Rows A/B)
     (13.5, 1800, 3500, 0.43, 0),    # cluster drift (year 37 AD shows 13.05-14.45)
     (14.5, 1800, 3490, 0.43, 0),    # cluster drift
     (15.5, 1800, 3500, 0.42, 0),    # cluster hold
     (16.22, 1800, 3500, 0.42, 0),   # cluster hold (snap setup)
     (16.27, 2700, 3174, 0.85, 0),   # germanicus punch ("father", snap)
     (17.2, 2700, 3174, 0.86, 0),    # germanicus hold
     (18.0, 2700, 3160, 0.86, 0),    # germanicus drift
     (18.71, 2700, 3174, 0.85, 0),   # germanicus hold (L4 line start)
     (19.5, 2700, 3160, 0.86, 0),    # germanicus drift
     (20.27, 2700, 3174, 0.85, 0),   # germanicus hold (snap setup; tag4 dies 20.27)
     (20.32, 900, 2374, 0.85, 0),    # map punch (snap; tag5 starts "prayed" 20.58)
     (21.2, 900, 2374, 0.86, 0),     # map hold
     (22.0, 900, 2360, 0.86, 0),     # map drift
     (23.0, 900, 2374, 0.85, 0),     # map hold
     (23.69, 900, 2374, 0.85, 0),    # map hold (L4 end)
     (24.2, 900, 2374, 0.85, 0),     # map hold (L5 line start)
     (24.64, 900, 2374, 0.85, 0),    # map hold (snap setup; tag5 dies 24.58)
     (24.69, 2700, 3974, 0.85, 0),   # denarius punch ("treasury", snap)
     (25.3, 2700, 3974, 0.86, 0),    # denarius hold
     (26.2, 2700, 3960, 0.86, 0),    # denarius drift
     (27.2, 2700, 3974, 0.85, 0),    # denarius hold
     (28.0, 2700, 3974, 0.85, 0),    # denarius hold
     (28.69, 2700, 3974, 0.85, 0),   # denarius hold (snap setup; tag6 dies 28.69)
     (28.74, 900, 3974, 0.85, 0),    # baiae punch (snap)
     (29.3, 900, 3974, 0.86, 0),     # baiae hold ("ride", oval)
     (30.26, 900, 3974, 0.85, 0),    # baiae hold (L6 line start)
     (30.94, 900, 3974, 0.85, 0),    # baiae hold (snap setup)
     (30.99, 900, 4774, 0.85, 0),    # temple punch ("gods", snap)
     (31.6, 900, 4774, 0.86, 0),     # temple hold
     (32.5, 900, 4760, 0.86, 0),     # temple drift
     (33.5, 900, 4774, 0.85, 0),     # temple hold
     (34.5, 900, 4774, 0.85, 0),     # temple hold ("living god", oval 34.0)
     (34.99, 900, 4774, 0.85, 0),    # temple hold (snap setup; tag8 dies 34.99)
     (35.04, 1800, 4500, 0.42, 0),   # L7 cluster snap (Rows B/C/D)
     (36.0, 1800, 4500, 0.43, 0),    # cluster drift (year 40 AD shows 35.47-36.87)
     (37.0, 1800, 4490, 0.43, 0),    # cluster drift
     (37.76, 1800, 4500, 0.42, 0),   # cluster hold (snap setup)
     (37.81, 2700, 4774, 0.85, 0),   # jerusalem punch ("Jupiter", snap)
     (38.5, 2700, 4774, 0.86, 0),    # jerusalem hold
     (39.5, 2700, 4760, 0.86, 0),    # jerusalem drift ("Jerusalem", oval 39.22)
     (40.5, 2700, 4774, 0.85, 0),    # jerusalem hold
     (41.4, 2700, 4774, 0.85, 0),    # jerusalem hold (L7 end; tag9 dies 41.81)
     (42.0, 2700, 4774, 0.85, 0),    # jerusalem hold (snap setup)
     (42.05, 900, 5574, 0.85, 0),    # palatine punch ("twenty-fourth", snap)
     (43.0, 900, 5574, 0.86, 0),     # palatine hold (year 41 AD shows 43.72-45.12)
     (44.0, 900, 5560, 0.86, 0),     # palatine drift
     (45.0, 900, 5574, 0.85, 0),     # palatine hold ("stabbed", stamp + oval 45.21)
     (46.0, 900, 5574, 0.85, 0),     # palatine hold (tag10 dies 46.05)
     (47.0, 900, 5560, 0.86, 0),     # palatine drift
     (47.81, 900, 5574, 0.85, 0),    # palatine hold (snap setup)
     (47.86, 2700, 5574, 0.85, 0),   # claudius punch ("Claudius", snap)
     (48.5, 2700, 5574, 0.86, 0),    # claudius hold
     (49.5, 2700, 5560, 0.86, 0),    # claudius drift ("curtain")
     (50.5, 2700, 5574, 0.85, 0),    # claudius hold
     (51.5, 2700, 5574, 0.85, 0),    # claudius hold
     (51.86, 2700, 5574, 0.85, 0),   # claudius hold (snap setup; tag12 dies 51.86)
     (51.91, 1800, 6374, 0.85, 0),   # turner punch (snap)
     (52.5, 1800, 6374, 0.86, 0),    # turner hold (CTA_T 52.1)
     (53.5, 1800, 6374, 0.85, 0),    # turner hold
     (54.5, 1800, 6374, 0.85, 0),    # turner hold
     (56.1, 1800, 3200, 0.30, 0),    # pull-back to full board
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
# Every t0 is an exact word start in voice/words.json. Tag 13
# ("80,000 KILLED") uses slot "below2" so it cannot collide with tag 12
# ("SAINT ALBANS BURNS", below1, still alive until 35.67) on the same
# photo; tag 16 ("POISON OR SICKNESS?") uses below2 for the same reason vs
# tag 15 ("THE REVOLT CRUSHED", alive until 49.04).
TAGS = [
        ("horses", "A HORSE FOR CONSUL", 0.0, "below1", 0),
        ("bust", "GAIUS \u00b7 CALIGULA", 5.38, "below1", 0),
        ("germanicus", "HIS FATHER GERMANICUS", 16.27, "below1", 0),
        ("map", "THE EMPIRE PRAYED", 20.58, "below1", 0),
        ("denarius", "THE TREASURY EMPTIED", 24.69, "below1", 0),
        ("temple", "DRESSED AS THE GODS", 30.99, "below1", 0),
        ("jerusalem", "THE STATUE FOR JERUSALEM", 37.81, "below1", 0),
        ("palatine", "24 JANUARY 41 AD", 42.05, "below1", 0),
        ("claudius", "CLAUDIUS \u2014 BEHIND THE CURTAIN", 47.86, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it). NO
# cross-links: the Row A cross-link struck through the P1 paper text
# ("SUETONIUS 55") and the Row C cross-link struck through the "40 AD"
# year digits in the proof frames — ropes must never cross text. The
# network stays connected via rail + chains. A rope's t0 is the later of
# the two photos it joins. Every rope draws progressively on its photo's
# narration beat.
# Ropes: horizontal red rail under the bust hub (y=1620, x 300-3300);
# hub-and-spoke straight ropes from the bust hub to every photo — the
# rail is the spoke distributor (bust -> rail spoke, rail -> Row A,
# chains down each column, diagonal links to the closing Turner photo).
# Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1620), (3300, 1620), 0.0, 1.2),      # rail
    ((1800, 1546), (1800, 1620), 0.0, 1.2),     # bust -> rail
    ((900, 1759), (900, 1620), 0.0, 1.2),       # map -> rail
    ((2700, 1723), (2700, 1620), 0.0, 1.2),     # horses -> rail
    ((900, 2141), (900, 2465), 5.38, 1.2),      # map -> caliga
    ((2700, 2177), (2700, 2324), 11.98, 1.2),   # horses -> germanicus
    ((900, 3035), (900, 3311), 24.20, 1.2),     # caliga -> baiae
    ((2700, 3176), (2700, 3236), 24.20, 1.2),   # germanicus -> denarius
    ((900, 3789), (900, 4142), 30.26, 1.2),     # baiae -> temple
    ((2700, 3864), (2700, 4133), 35.13, 1.2),   # denarius -> jerusalem
    ((900, 4558), (900, 4920), 41.86, 1.2),     # temple -> palatine
    ((2700, 4567), (2700, 4773), 47.47, 1.2),   # jerusalem -> claudius
    ((1225, 5150), (1500, 5950), 47.47, 1.2),   # palatine -> turner
    ((2425, 5150), (2100, 5950), 47.47, 1.2),   # claudius -> turner
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: horses (hook), bust, caliga, germanicus, map, denarius,
# baiae, temple, jerusalem, palatine, claudius, turner. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((2700, 1950), 280, 200, 0.76, 0.5),   # horses (the horse — hook)
    ((1800, 820), 560, 620, 5.95, 0.5),    # bust (Gaius)
    ((900, 2750), 280, 250, 10.1, 0.5),    # caliga (the boots)
    ((2700, 2750), 260, 380, 16.66, 0.5),  # germanicus (the father)
    ((900, 1950), 280, 160, 20.58, 0.5),   # map (the empire)
    ((2700, 3550), 280, 280, 24.69, 0.5),  # denarius (the treasury)
    ((900, 3550), 280, 210, 28.93, 0.5),   # baiae (the bridge)
    ((900, 4350), 280, 180, 34.0, 0.5),    # temple (a living god)
    ((2700, 4350), 280, 190, 39.22, 0.5),  # jerusalem (the statue)
    ((900, 5150), 300, 200, 45.21, 0.5),   # palatine (stabbed)
    ((2700, 5150), 260, 330, 47.86, 0.5),  # claudius (behind the curtain)
    ((1800, 5950), 280, 170, 52.45, 0.5),  # turner (the closing bay)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "60 AD" at L4 (spoken "sixty" 17.90). One card, 1.4s —
# the engine shows only the first matching card. The date is 60 or 61 AD
# (Tacitus 61, modern scholars favour 60); the short says "the year sixty",
# so there is NO 61 card.
YEAR_CARDS = [(13.05, 14.45, "37 AD"), (35.47, 36.87, "40 AD"), (43.72, 45.12, "41 AD")]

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
        text_center(d, 700, CTA_TITLE, font(SERIF, 90), RED+(al,))
        text_center(d, 880, CTA_SUB1, font(MONO, 32), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB2, font(MONO, 32), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers: P1 (L1, consul not senator — Suetonius 55), P2 (L5, the bridge
    # — Suetonius 19), P3 (L8, 30 wounds — Suetonius; placed at (1200,4720)
    # in the left-column gap so it is visible on the palatine punch), P4
    # (L9, Claudius ruled 13 years).
    add(make_paper([('CONSUL, NOT SENATOR', 36), ('SUETONIUS 55', 36)], 700, 260), 1800, 1950, 0, 0.0, "make_paper", 700, 260)
    add(make_paper([('3 MILES OF SHIPS', 36), ('SUETONIUS 19', 36)], 700, 260), 1800, 3000, 0, 24.20, "make_paper", 700, 260)
    add(make_paper([('30 WOUNDS', 36), ('SUETONIUS', 36)], 600, 260), 1200, 4720, 0, 41.86, "make_paper", 600, 260)
    add(make_paper([('CLAUDIUS RULED', 36), ('13 YEARS', 36)], 600, 260), 1800, 5500, 0, 47.47, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. Crops are passed at the make_card call site.
    add(make_card(IMG["bust"], 1200, crop=CROPS["bust"]), 1800, 820, 0, 0.0, "make_card", 1200, PHOTO["bust"]["h"])
    add(make_card(IMG["map"], 600), 900, 1950, -2, 0.0, "make_card", 600, PHOTO["map"]["h"])
    add(make_card(IMG["horses"], 600), 2700, 1950, 2, 0.0, "make_card", 600, PHOTO["horses"]["h"])
    add(make_card(IMG["caliga"], 600, crop=CROPS["caliga"]), 900, 2750, -2, 5.38, "make_card", 600, PHOTO["caliga"]["h"])
    add(make_card(IMG["germanicus"], 550), 2700, 2750, 2, 11.98, "make_card", 550, PHOTO["germanicus"]["h"])
    add(make_card(IMG["baiae"], 600), 900, 3550, -2, 24.20, "make_card", 600, PHOTO["baiae"]["h"])
    add(make_card(IMG["denarius"], 600), 2700, 3550, 2, 24.20, "make_card", 600, PHOTO["denarius"]["h"])
    add(make_card(IMG["temple"], 600, crop=CROPS["temple"]), 900, 4350, -2, 30.26, "make_card", 600, PHOTO["temple"]["h"])
    add(make_card(IMG["jerusalem"], 600, crop=CROPS["jerusalem"]), 2700, 4350, 2, 35.13, "make_card", 600, PHOTO["jerusalem"]["h"])
    add(make_card(IMG["palatine"], 650), 900, 5150, -2, 41.86, "make_card", 650, PHOTO["palatine"]["h"])
    add(make_card(IMG["claudius"], 550), 2700, 5150, 2, 47.47, "make_card", 550, PHOTO["claudius"]["h"])
    add(make_card(IMG["turner"], 600), 1800, 5950, 0, 47.47, "make_card", 600, PHOTO["turner"]["h"])
    # One KILLED stamp, on the PLACE photo only (Palatine Hill, L8
    # "stabbed" 45.21). Persists. Never on bodies.
    return [(make_stamp("KILLED"), (900, 5150), -12, 45.21, None)]

SHAKE_TIMES = (45.21,)  # stamp slam: KILLED x1 (Palatine Hill); shake 0.35 s, RGB split 0.2 s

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
