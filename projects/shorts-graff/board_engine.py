"""Graff Diamonds Heist — SHORT (vertical 9:16, #28). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Frank Abagnale vertical short engine
(projects/shorts-frank-abagnale/board_engine.py), itself forked from Troy/Lincoln.
ONE continuous camera over one 3600x6400 board world (9:16 exactly —
compact, no strips), typewriter tags, red rope network, verdict stamps,
YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/graff-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.10s, film DUR 57.1s = 1,713 frames.
12 photos, each once; NO background map (bare board — Theranos/Abagnale
precedent; no clean 2009 London map cleared). Two YEAR_CARDs (2009 at
L2, 2010 at L8). Three stamps: 23 YEARS on Woolwich Crown Court
(Kassaye, L8), 21 YEARS on the same court (Calderwood, L8 — the first
stamp fades as the second slams), NEVER FOUND on the closing diamond
(L9, fades before the CTA). No KILLED stamps — nobody is killed in
this story.

CCTV: the Metropolitan Police CCTV still of the two robbers entering
Graff (File:Graff.cctv.jpg on Wikipedia) is NON-FREE (fair use only,
copyrighted, credited Metropolitan Police) — it is NOT used, and NO
fake CCTV still is ever generated. The L3 "faces were not their own"
beat uses the New Bond Street hub photo + a "CAUGHT ON CCTV" paper
card instead. The police-released photos of the stolen items are also
not used; the L5 jewellery photos are generic verified-free diamond
pieces, never presented as the stolen items. The Asprey shopfront
(mayfair_street) is a New Bond Street shopfront, NOT Graff's store —
tagged "NEW BOND STREET · 6 AUGUST 2009", never "the Graff store".
The blue BMW photo is a silver 5-series saloon (F10, CC BY-SA 2.0) —
in B&W it reads as a BMW saloon; the tag says BLUE BMW per the
narration. A French funeral-parlour sign is visible in the background
of the BMW crop (named blemish). The latex-mask photo is the right
panel of a real latex-mask-making triptych (sculpt/mould/finished mask),
cropped to the finished mask — NOT the gory Halloween mask first
found (rejected: bloody horror mask, broadcast-unclean). No gun photo,
no hostage photo (the assistant is a private individual, unnamed).
No £26m / £6.6m figures anywhere (they contradict the narrated £40m);
no 2003 (£23m) or 2007 (£10m) earlier Graff raids on any card; no
sentencing day/month on any card (6 Aug vs 7 Aug 2010 discrepancy —
year only, on the year card).

ADAPTATION NOTES (machinery kept from the Abagnale engine):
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
    ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A and C. Every rope draws progressively
    on its photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: 23 YEARS / 21 YEARS on Woolwich Crown Court, NEVER FOUND on
    the closing diamond. Each stamp's t0 must also appear in SHAKE_TIMES
    (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person, any CCTV
still (real or fake), any gun photo, the £26m/£6.6m figures, the 2003 or
2007 Graff raids, any sentencing day/month. Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    new_bond_street="new_bond_street.jpg", mayfair_street="mayfair_street.jpg",
    black_cab="black_cab.jpg", latex_mask="latex_mask.jpg",
    diamond_ring="diamond_ring.jpg", diamond_necklace="diamond_necklace.jpg",
    blue_bmw="blue_bmw.jpg", silver_mercedes="silver_mercedes.jpg",
    dover_street="dover_street.jpg", mobile_phone="mobile_phone.jpg",
    woolwich_court="woolwich_court.jpg",
    diamonds_close="diamonds_close.jpg").items()}
# Crops (briefed): latex_mask is the right panel of a real latex-mask-making
# triptych (sculpt / mould / finished mask) — crop (3000,0,3989,1353) keeps
# only the finished mask on its stand. blue_bmw is cropped to the car
# (450,380,1500,1050) to drop most of the street background. Every other
# photo is used full-frame as gathered.
CROPS = {"latex_mask": (3000, 0, 3989, 1353),
         "blue_bmw": (450, 380, 1500, 1050)}

W, H, FPS = 1080, 1920, 30
DUR = 57.1  # 1,713 frames; voice 55.10 + 2.0 tail (film 57.1s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.1-57.1)
CTA_TITLE = "GRAFF DIAMONDS"   # red serif title
CTA_SUB1 = "\u00a340 MILLION \u00b7 TWO MINUTES"  # mono (600px at 40px mono; <=1000px, >=40px margins)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (839px at 40px mono; spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO background map
# (MAP_KEY None — bare board, Theranos/Abagnale precedent; no clean 2009
# London map cleared). Layout: hub row y~800 — mayfair_street (550w) at
# (1200,800), new_bond_street (650w) at (2400,800); two columns x=900 /
# x=2700, rows A-E y 1900-5100. World heights h are measured from the real
# image aspect (latex_mask / blue_bmw from their CROPS).
LAYOUT = [
    ("mayfair_street", 1200, 800, 550), ("new_bond_street", 2400, 800, 650),
    ("black_cab", 900, 1900, 600), ("latex_mask", 2700, 1900, 500),
    ("diamond_ring", 900, 2700, 600), ("diamond_necklace", 2700, 2700, 550),
    ("blue_bmw", 900, 3500, 650), ("silver_mercedes", 2700, 3500, 600),
    ("dover_street", 900, 4300, 600), ("mobile_phone", 2700, 4300, 600),
    ("woolwich_court", 900, 5100, 650), ("diamonds_close", 2700, 5100, 550),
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
# while the camera is still on the photo. Cluster holds z=0.43-0.55, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the hub + hook z~0.60; punch new_bond_street at "forty"
# (1.53); punch mayfair_street at the L2 start (3.16) and hold it through
# the 2009 year card (4.25) and "Graff" (6.09); glide down; punch black_cab
# at "taxi" (9.46); punch latex_mask at "masks" (17.03, z=0.90 — the mask
# is 500w, so 0.85 would give only 425px); punch diamond_ring at
# "forty-three" (24.95) and diamond_necklace at "necklaces" (27.99);
# punch blue_bmw at "escaped" (33.11) and silver_mercedes at "Mercedes"
# (35.40); punch mobile_phone at "phone" (37.87); punch woolwich_court at
# "Kassaye" (43.46, 23 YEARS stamp) and hold it through "Calderwood"
# (47.39, 21 YEARS stamp); punch diamonds_close at L9 (50.94, NEVER FOUND
# stamp). Pull-back to full board z=0.30 completes at 56.0 (CTA text
# appears at CTA_T 53.1 over the settling board). NEVER FROZEN: drift keys
# ~4s apart. Deliberate skips: dover_street is NOT punched — the getaway
# route through Dover Street is not narrated (omitted for duration); it
# rides the Row D cluster holds and the full-board reveal. L6 "hostage"
# (30.76) is NOT punched on any photo — the assistant is a private
# individual with no photo; the blue_bmw punch at 33.11 covers L6.
K = [
     (0.0, 2200, 1100, 0.60, 0),     # opening: hub row, camera already near new_bond_street (hook tag fits in frame)
     (1.53, 2400, 1224, 0.85, 0),    # new_bond punch ("forty") + hook oval
     (2.2, 2400, 1224, 0.86, 0),     # new_bond hold
     (3.16, 1200, 1224, 0.85, 0),    # mayfair punch (L2 start)
     (4.25, 1200, 1224, 0.86, 0),    # mayfair hold (2009 year card appears at 4.25)
     (6.09, 1200, 1210, 0.87, 0),    # mayfair drift ("Graff")
     (7.54, 1800, 1500, 0.55, 0),    # L2 tail glide toward Row A
     (9.46, 900, 2324, 0.85, 0),     # black_cab punch ("taxi")
     (10.1, 900, 2324, 0.86, 0),     # black_cab hold
     (11.0, 900, 2310, 0.87, 0),     # black_cab drift
     (12.9, 900, 2310, 0.87, 0),     # black_cab hold — glide only after tag 3 dies (12.88)
     (14.29, 1800, 1900, 0.53, 0),   # Row A cluster arrival (glide 12.9-14.29)
     (17.03, 2700, 2300, 0.90, 0),   # latex_mask punch ("masks") — z 0.90: 500w * 0.90 = 450px
     (17.7, 2700, 2300, 0.91, 0),    # latex_mask hold
     (21.1, 2700, 2300, 0.91, 0),    # latex_mask hold — move only after tag 4 dies (21.03)
     (21.15, 1800, 2700, 0.55, 0),   # Row B cluster arrival (0.05s snap — a glide here sweeps photos across the frame and leaves caption 28 with no free slot)
     (22.5, 1800, 2700, 0.56, 0),    # Row B cluster drift
     (24.95, 900, 3124, 0.85, 0),    # diamond_ring punch ("forty-three")
     (25.6, 900, 3124, 0.86, 0),     # diamond_ring hold
     (27.99, 2700, 3124, 0.85, 0),   # diamond_necklace punch ("necklaces")
     (28.6, 2700, 3124, 0.86, 0),    # diamond_necklace hold
     (29.68, 1800, 3500, 0.50, 0),   # L6 glide to Row C cluster
     (33.11, 900, 3924, 0.85, 0),    # blue_bmw punch ("escaped")
     (33.8, 900, 3924, 0.86, 0),     # blue_bmw hold
     (35.40, 2700, 3924, 0.85, 0),   # silver_mercedes punch ("Mercedes")
     (36.0, 2700, 3924, 0.86, 0),    # silver_mercedes hold
     (37.2, 2700, 3924, 0.86, 0),    # silver_mercedes hold — glide only after tag 6 dies (37.11)
     (37.87, 2700, 4724, 0.85, 0),   # mobile_phone punch ("phone", 0.67s whip down)
     (38.5, 2700, 4724, 0.86, 0),    # mobile_phone hold
     (39.5, 2700, 4710, 0.87, 0),    # mobile_phone drift
     (41.9, 2700, 4710, 0.87, 0),    # mobile_phone hold — glide only after tag 7 dies (41.87)
     (43.4, 1800, 5100, 0.50, 0),    # Row E cluster arrival (glide 41.9-43.4; 2010 year card at 42.14, mid-glide)
     (43.46, 900, 5524, 0.85, 0),    # woolwich_court punch ("Kassaye") + 23 YEARS stamp
     (44.1, 900, 5524, 0.86, 0),     # woolwich_court hold
     (45.0, 900, 5510, 0.87, 0),     # woolwich_court drift
     (47.39, 900, 5524, 0.85, 0),    # woolwich_court re-punch ("Calderwood") + 21 YEARS stamp
     (48.0, 900, 5524, 0.86, 0),     # woolwich_court hold
     (49.0, 900, 5460, 0.89, 0),     # woolwich_court drift — a real 50px push-up (the 5510/0.87 drift left the 44.5/45.0 5s windows under the motion thresholds)
     (50.89, 900, 5524, 0.86, 0),    # woolwich_court hold (red stays on screen through 50.0)
     (50.94, 2700, 5524, 0.85, 0),   # diamonds_close punch (L9 "Forty") + NEVER FOUND stamp (0.05s snap)
     (51.6, 2700, 5524, 0.86, 0),    # diamonds_close hold
     (52.52, 2700, 5510, 0.87, 0),   # diamonds_close drift ("two minutes")
     (53.1, 2700, 5524, 0.86, 0),    # hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (57.1, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json — the PUNCH word for
# tags 4-8 (they type while the camera is on their photo; at the line-start
# cluster framings the wide tags ran off the frame edge). Tag 1 is the hook tag; tag 2
# names the street + date (the year itself is on the YEAR_CARD, never only
# small paper text). Tag 6 names the hostage beat + the BMW (no hostage
# photo exists — the assistant is a private individual, unnamed).
TAGS = [
        ("new_bond_street", "\u00a340 MILLION \u00b7 TWO MINUTES", 0.0, "below1", 0),
        ("mayfair_street", "NEW BOND STREET \u00b7 6 AUGUST 2009", 3.16, "below1", 0),
        ("black_cab", "ARRIVED BY TAXI", 8.88, "below1", 0),
        ("latex_mask", "FOUR HOURS \u00b7 LATEX MASKS", 17.03, "below1", 0),
        ("diamond_ring", "43 PIECES", 24.95, "below1", 0),
        ("blue_bmw", "HOSTAGE \u00b7 BLUE BMW", 33.11, "below1", 0),
        ("mobile_phone", "THE FORGOTTEN PHONE", 37.87, "below1", 0),
        ("woolwich_court", "23 YEARS \u00b7 21 YEARS", 43.46, "below1", 0),
        ("diamonds_close", "NEVER FOUND", 50.94, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the new_bond_street hub to every photo —
# the rail is the spoke distributor (new_bond -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, new_bond -> mayfair
# opening rope). Direct centre-to-centre spokes were rejected: they would
# cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1489, 800), (2061, 800), 0.0, 1.2),       # mayfair -> new_bond (the street + the shop)
    ((2400, 1030), (2400, 1320), 0.0, 1.2),     # new_bond -> rail
    ((1200, 1020), (1200, 1320), 0.0, 1.2),     # mayfair -> rail
    ((900, 1320), (900, 1661), 7.54, 1.2),      # rail -> black_cab
    ((2700, 1320), (2700, 1544), 14.29, 1.2),   # rail -> latex_mask
    ((900, 2139), (900, 2466), 18.72, 1.2),     # black_cab -> diamond_ring
    ((2700, 2256), (2700, 2503), 18.72, 1.2),   # latex_mask -> diamond_necklace
    ((900, 2933), (900, 3279), 29.68, 1.2),     # diamond_ring -> blue_bmw
    ((2700, 2897), (2700, 3286), 29.68, 1.2),   # diamond_necklace -> silver_mercedes
    ((900, 3721), (900, 4061), 36.49, 1.2),     # blue_bmw -> dover_street
    ((2700, 3714), (2700, 4083), 36.49, 1.2),   # silver_mercedes -> mobile_phone
    ((900, 4539), (900, 4869), 42.05, 1.2),     # dover_street -> woolwich_court
    ((2700, 4517), (2700, 4903), 42.05, 1.2),   # mobile_phone -> diamonds_close
    ((1214, 1900), (2436, 1900), 14.29, 1.2),   # cross-link Row A
    ((1239, 3500), (2386, 3500), 29.68, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: new_bond (hook), mayfair, black_cab, latex_mask, diamond_ring,
# blue_bmw, mobile_phone, woolwich_court, diamonds_close. Each draws on its
# narration beat (t0 = the naming word start). Dover Street has no oval —
# it is not named in the narration.
ELLS = [
    ((2400, 800), 280, 180, 1.53, 0.5),    # new_bond_street (forty million pounds)
    ((1200, 800), 260, 200, 6.09, 0.5),    # mayfair_street (Graff)
    ((900, 1900), 260, 170, 9.46, 0.5),    # black_cab (taxi)
    ((2700, 1900), 220, 280, 17.03, 0.5),  # latex_mask (masks — tall photo, tall oval)
    ((900, 2700), 260, 170, 24.95, 0.5),   # diamond_ring (forty-three)
    ((900, 3500), 280, 170, 33.97, 0.5),   # blue_bmw (BMW)
    ((2700, 4300), 260, 170, 37.87, 0.5),  # mobile_phone (phone)
    ((900, 5100), 280, 180, 43.46, 0.5),   # woolwich_court (Kassaye)
    ((2700, 5100), 240, 160, 50.94, 0.5),  # diamonds_close (forty million, gone)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "2009" at L2 (spoken "two thousand and nine", "two"
# 4.25-4.41), "2010" at L8 (spoken "two thousand and ten", "two"
# 42.14-42.30). 2.5s each. Never only small paper text.
YEAR_CARDS = [(4.25, 6.75, "2009"), (42.14, 44.64, "2010")]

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
    # either photo column). "6 AUGUST" sits at y=2400 (between Rows A and B)
    # so the Row B cluster framing keeps it clear of the 43 PIECES tag;
    # "CAUGHT ON CCTV" sits at y=3300 (between Rows B and C) — the CCTV
    # still itself is non-free and is never used; the paper says only that
    # the men were caught on camera. "43 PIECES" sits at y=3900 (between
    # Rows C and D); "DOVER STREET" at y=4700 (between Rows D and E);
    # "GONE IN TWO MINUTES" at y=5900 (below Row E). NO £26m / £6.6m,
    # NO 2003/2007 raids, NO sentencing day/month anywhere on a card.
    add(make_paper([('\u00a340,000,000', 36)], 600, 200), 1800, 1550, 0, 0.0, "make_paper", 600, 200)
    add(make_paper([('6 AUGUST', 36)], 600, 200), 1800, 2400, 0, 3.16, "make_paper", 600, 200)
    add(make_paper([('CAUGHT ON CCTV', 36)], 700, 200), 1800, 3300, 0, 8.88, "make_paper", 700, 200)
    add(make_paper([('43 PIECES', 36)], 600, 200), 1800, 3900, 0, 19.92, "make_paper", 600, 200)
    add(make_paper([('DOVER STREET', 36)], 600, 200), 1800, 5100, 0, 29.68, "make_paper", 600, 200)
    add(make_paper([('GONE IN', 36), ('TWO MINUTES', 36)], 600, 260), 1800, 5900, 0, 50.94, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["mayfair_street"], 550), 1200, 800, -2, 0.0, "make_card", 550, PHOTO["mayfair_street"]["h"])
    add(make_card(IMG["new_bond_street"], 650), 2400, 800, 2, 0.0, "make_card", 650, PHOTO["new_bond_street"]["h"])
    add(make_card(IMG["black_cab"], 600), 900, 1900, -2, 7.54, "make_card", 600, PHOTO["black_cab"]["h"])
    add(make_card(IMG["latex_mask"], 500), 2700, 1900, 2, 14.29, "make_card", 500, PHOTO["latex_mask"]["h"])
    add(make_card(IMG["diamond_ring"], 600), 900, 2700, -2, 18.72, "make_card", 600, PHOTO["diamond_ring"]["h"])
    add(make_card(IMG["diamond_necklace"], 550), 2700, 2700, 2, 18.72, "make_card", 550, PHOTO["diamond_necklace"]["h"])
    add(make_card(IMG["blue_bmw"], 650), 900, 3500, -2, 29.68, "make_card", 650, PHOTO["blue_bmw"]["h"])
    add(make_card(IMG["silver_mercedes"], 600), 2700, 3500, 2, 29.68, "make_card", 600, PHOTO["silver_mercedes"]["h"])
    add(make_card(IMG["dover_street"], 600), 900, 4300, -2, 36.49, "make_card", 600, PHOTO["dover_street"]["h"])
    add(make_card(IMG["mobile_phone"], 600), 2700, 4300, 2, 36.49, "make_card", 600, PHOTO["mobile_phone"]["h"])
    add(make_card(IMG["woolwich_court"], 650), 900, 5100, -2, 42.05, "make_card", 650, PHOTO["woolwich_court"]["h"])
    add(make_card(IMG["diamonds_close"], 550), 2700, 5100, 2, 42.05, "make_card", 550, PHOTO["diamonds_close"]["h"])
    # Three stamps: 23 YEARS on the court (Kassaye, L8) — it fades as
    # 21 YEARS slams on the same court (Calderwood, L8); NEVER FOUND on
    # the closing diamond (L9) — it fades before the CTA at 53.1.
    # All on photos/objects, never bodies. No KILLED stamps.
    return [(make_stamp("23 YEARS"), (900, 5100), -12, 43.46, 47.39),
            (make_stamp("21 YEARS"), (900, 5100), -12, 47.39, None),
            (make_stamp("NEVER FOUND"), (2700, 5100), -12, 50.94, 53.1)]

SHAKE_TIMES = (43.46, 47.39, 50.94)  # stamp slams: 23 YEARS (Kassaye) + 21 YEARS (Calderwood) + NEVER FOUND (closing); shake 0.35 s, RGB split 0.2 s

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
