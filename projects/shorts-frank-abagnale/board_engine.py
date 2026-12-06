"""Frank Abagnale — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Troy vertical short engine
(projects/shorts-troy/board_engine.py), itself forked from Lincoln.
ONE continuous camera over one 3600x6400 board world (9:16 exactly —
compact, no strips), typewriter tags, red rope network, verdict stamps,
YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/frank-abagnale-s1/
(BEAT-NOTES.md + STATE.md). Voice 56.11s, film DUR 58.1s = 1,743 frames.
12 photos, each once; NO background map (bare board — Theranos precedent;
no clean 1960s US map cleared). Five YEAR_CARDs (1965, 1968, 1970, 1971,
1974 — the L6 cards are 1.4s each so 1965/1968/1970 never overlap in time).
Two stamps: HIS STORY on the Pan Am 707 (the legend, L1) and THE RECORDS
on Great Meadow (the paper trail, L5). No KILLED stamps — nobody is killed
in this story.

LEGEND vs EVIDENCE (standing rule, BEAT-NOTES.md): L1-L4 are Abagnale's
OWN claims, framed "He said" in the script and stamped HIS STORY; L5-L8
are what the RECORDS show, stamped THE RECORDS. The film Catch Me If You
Can (2002) is named only as the thing the story became — never as a source
of fact, never a film still or poster. Carl Hanratty is NOT named anywhere
(film composite; the real agent was Joseph Shea). No chase montage, no
"most wanted" claims. The 1974 Friendswood arrest photo is NOT used (it
must not stand in for the 1970 arrest). The Ford signed check is a real
American check used as a generic payroll-cheque visual, tagged
"PRINTED PAYROLL CHEQUES" — it is not presented as a Pan Am cheque.
Grady Memorial Hospital is a real Atlanta hospital, tagged
"ATLANTA HOSPITAL" — not "the" hospital of the claim.

ADAPTATION NOTES (machinery kept from the Troy engine):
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
 9. Stamps: HIS STORY / THE RECORDS on the legend/record photos, never
    bodies. Each stamp's t0 must also appear in SHAKE_TIMES (stamp thud +
    shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any film still or poster, any fake photograph of a
real person, naming Carl Hanratty. Tags type at 22 chars/s. No child,
no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    abagnale_2008="abagnale_2008.jpg", panam_707="panam_707.jpg",
    new_rochelle="new_rochelle.jpg", cheque="cheque.jpg",
    hospital="hospital.jpg", louisiana_capitol="louisiana_capitol.jpg",
    great_meadow="great_meadow.jpg", fbi_building="fbi_building.jpg",
    cobb_courthouse="cobb_courthouse.jpg", panam_routes="panam_routes.jpg",
    hollywood_sign="hollywood_sign.jpg",
    fbi_academy="fbi_academy.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: louisiana_capitol is the 2016 frontal (Jim Bowen,
# CC BY 2.0) — the earlier distant park shot showed the tower too small.
# panam_routes is the PD 1960s Pan Am route map ("Jet Clippers to all six
# continents") — the Row D card for "flew more than a million miles".
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.1  # 1,743 frames; voice 56.11 + 1.99 tail (film 58.1s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.1-58.1)
CTA_TITLE = "FRANK ABAGNALE"   # red serif title
CTA_SUB1 = "PILOT \u00b7 DOCTOR \u00b7 LAWYER \u00b7 FORGER"  # mono (<=1000px at 40px mono; the full long title lives in the description, not on the card)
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
# (MAP_KEY None — bare board, Theranos precedent; no clean 1960s US map
# cleared). The Pan Am route map is a photo CARD (panam_routes, Row D).
# Layout: hub row y~800 — abagnale_2008 (550w) at (1200,800), panam_707
# (650w) at (2400,800); two columns x=900 / x=2700, rows A-E y 1900-5100.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("abagnale_2008", 1200, 800, 550), ("panam_707", 2400, 800, 650),
    ("new_rochelle", 900, 1900, 600), ("cheque", 2700, 1900, 600),
    ("hospital", 900, 2700, 600), ("louisiana_capitol", 2700, 2700, 550),
    ("great_meadow", 900, 3500, 650), ("fbi_building", 2700, 3500, 600),
    ("cobb_courthouse", 900, 4300, 600), ("panam_routes", 2700, 4300, 600),
    ("hollywood_sign", 900, 5100, 650), ("fbi_academy", 2700, 5100, 550),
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
# Camera: start near the 707 hub + hook z~0.60; glide down; punch-in
# z 0.85-0.90 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43-0.55;
# pull-back to full board z=0.30 completes at 56.0 (CTA text appears at
# CTA_T 54.1 over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: L1 "doctor"/"law" (3.09/4.25) are NOT re-punched — the
# 707 punch at 2.03 covers the whole L1 legend; L9 "paper trail" (52.4)
# is NOT re-punched on any photo — the hollywood hold covers L9.
K = [
     (0.0, 2200, 1100, 0.60, 0),     # opening: hub row, camera already near the 707 (hook tag fits in frame)
     (2.03, 2400, 1224, 0.85, 0),    # 707 punch ("pilot") + HIS STORY stamp
     (2.7, 2400, 1224, 0.86, 0),     # 707 hold
     (3.5, 2400, 1210, 0.87, 0),     # 707 drift
     (5.5, 1800, 1100, 0.57, 0),     # glide to hub ($2.5M paper on screen at "dollars" 5.92; z 0.57 keeps BOTH hub photos fully in frame — 0.58 left the 707 2px over the right edge at 5.8)
     (7.54, 1800, 1500, 0.55, 0),    # L2 glide down
     (8.06, 1200, 1224, 0.85, 0),    # abagnale punch ("Frank")
     (10.11, 1200, 1224, 0.86, 0),   # abagnale hold (held to 10.11 so caption 11 [8.06-9.46] AND caption 12 [9.46-10.16] sit in static punch framing; the whip to new_rochelle is a 0.05s snap, no 0.1s sample inside it)
     (10.16, 900, 2324, 0.85, 0),    # new_rochelle punch ("New")
     (10.8, 900, 2324, 0.86, 0),     # new_rochelle hold
     (12.0, 1800, 1900, 0.50, 0),    # L2 tail glide
     (12.9, 1800, 2500, 0.53, 0),    # mid-glide brake: at 13.0 the ease curve has the rail + rail->new_rochelle rope still on screen (without it the glide is 96% done by 13.0 and no red is visible)
     (13.26, 1800, 3500, 0.55, 0),   # L3 glide toward the routes map (cx 1800: new_rochelle stays in frame, rail rope on screen at 13.0)
     (14.97, 2700, 4724, 0.85, 0),   # routes punch ("flew")
     (16.59, 2700, 4724, 0.86, 0),   # routes hold (held to 16.59: the whip to the cheque is a 0.1s snap, so caption 21 [15.94-17.04] has a free band)
     (16.69, 2700, 2324, 0.85, 0),   # cheque punch ("printed")
     (17.3, 2700, 2324, 0.86, 0),    # cheque hold
     (18.72, 1800, 2700, 0.55, 0),   # L4 glide to Row B cluster
     (20.09, 900, 3124, 0.85, 0),    # hospital punch ("Atlanta")
     (20.7, 900, 3124, 0.86, 0),     # hospital hold
     (21.75, 2700, 3124, 0.85, 0),   # capitol punch ("Louisiana")
     (22.4, 2700, 3124, 0.86, 0),    # capitol hold
     (24.06, 900, 3924, 0.70, 0),    # L5 approach on great_meadow (tag 8 types here at 24.25)
     (27.99, 900, 3924, 0.85, 0),    # great_meadow punch ("Great") + THE RECORDS stamp
     (28.6, 900, 3924, 0.86, 0),     # great_meadow hold
     (29.54, 1800, 3900, 0.50, 0),   # L6 glide to Row C cluster (INMATE paper)
     (30.30, 900, 3924, 0.85, 0),    # great_meadow re-punch ("inmate", INMATE #25367 tag)
     (31.0, 900, 3924, 0.86, 0),     # hold
     (32.5, 900, 3910, 0.87, 0),     # drift (behind bars beat)
     (34.03, 900, 3924, 0.85, 0),    # hold through the 1965/1968 year cards
     (37.01, 1800, 3900, 0.50, 0),   # L7 glide (held until the 1968 card ends at 37.01 so it never meets the INMATE paper)
     (37.57, 2700, 3924, 0.85, 0),   # fbi_building punch ("FBI")
     (38.2, 2700, 3924, 0.86, 0),    # fbi hold
     (38.81, 900, 4724, 0.85, 0),    # cobb punch ("Georgia")
     (39.5, 900, 4724, 0.86, 0),     # cobb hold (10 CHEQUES tag below2 at 39.81)
     (41.0, 900, 4710, 0.87, 0),     # cobb drift
     (43.31, 2400, 5000, 0.55, 0),   # L8 approach on Rows D/E (academy tag types here at 43.73)
     (46.63, 2400, 5000, 0.56, 0),   # drift (1974 year card at 46.63)
     (48.74, 2700, 5500, 0.90, 0),   # fbi_academy punch ("FBI")
     (49.4, 2700, 5500, 0.91, 0),    # academy hold
     (50.35, 900, 5524, 0.85, 0),    # hollywood punch ("Hollywood")
     (51.0, 900, 5524, 0.86, 0),     # hollywood hold
     (52.0, 900, 5510, 0.87, 0),     # hollywood drift (paper trail beat)
     (54.1, 900, 5524, 0.86, 0),     # hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (58.1, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 12
# ("10 CHEQUES") uses slot "below2" so it cannot collide with tag 11
# ("GEORGIA - 1970", below1, still alive until 42.31) on the same photo.
# Tag 8 ("THE RECORDS DISAGREE") anchors great_meadow at the L5 line
# start, when the camera is already approaching it on the 24.06 key.
TAGS = [
        ("panam_707", "HE SAID: PILOT \u00b7 DOCTOR \u00b7 LAWYER", 0.0, "below1", 0),
        ("abagnale_2008", "FRANK ABAGNALE", 8.06, "below1", 0),
        ("new_rochelle", "NEW ROCHELLE", 10.16, "below1", 0),
        ("panam_routes", "A MILLION MILES", 14.97, "below1", 0),
        ("cheque", "PRINTED PAYROLL CHEQUES", 16.69, "below1", 0),
        ("hospital", "ATLANTA HOSPITAL", 20.09, "below1", 0),
        ("louisiana_capitol", "LOUISIANA BAR EXAM", 21.75, "below1", 0),
        ("great_meadow", "THE RECORDS DISAGREE", 24.25, "below1", 0),
        ("great_meadow", "INMATE #25367", 30.30, "below1", 0),
        ("fbi_building", "THE FBI", 37.57, "below1", 0),
        ("cobb_courthouse", "GEORGIA \u00b7 1970", 38.81, "below1", 0),
        ("cobb_courthouse", "10 CHEQUES \u00b7 $1,448.60", 39.81, "below2", 0),
        ("fbi_academy", "12 YEARS \u00b7 PAROLED 1974", 43.73, "below1", 0),
        ("hollywood_sign", "HOLLYWOOD \u00b7 2002", 50.35, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the abagnale hub to every photo — the
# rail is the spoke distributor (abagnale -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, abagnale -> 707
# opening rope). Direct centre-to-centre spokes were rejected: they would
# cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1489, 800), (2061, 800), 0.0, 1.2),       # abagnale -> 707 (man + legend)
    ((1200, 1179), (1200, 1320), 0.0, 1.2),     # abagnale -> rail
    ((2400, 997), (2400, 1320), 0.0, 1.2),      # 707 -> rail
    ((900, 1320), (900, 1681), 7.54, 1.2),      # rail -> new_rochelle
    ((2700, 1320), (2700, 1747), 13.26, 1.2),   # rail -> cheque
    ((900, 2119), (900, 2514), 18.72, 1.2),     # new_rochelle -> hospital
    ((2700, 2053), (2700, 2377), 18.72, 1.2),   # cheque -> capitol
    ((900, 2886), (900, 3275), 24.06, 1.2),     # hospital -> great_meadow
    ((2700, 3023), (2700, 3317), 36.59, 1.2),   # capitol -> fbi_building
    ((900, 3725), (900, 4086), 36.59, 1.2),     # great_meadow -> cobb
    ((2700, 3683), (2700, 4060), 13.26, 1.2),   # fbi_building -> routes
    ((900, 4514), (900, 4865), 48.74, 1.2),     # cobb -> hollywood (draws at the academy punch so red is on screen through the 49.4-50.35 whip; the rope leads to where Hollywood pops in)
    ((2700, 4540), (2700, 4839), 43.31, 1.2),   # routes -> academy
    ((1214, 1900), (2386, 1900), 13.26, 1.2),   # cross-link Row A
    ((1239, 3500), (2386, 3500), 36.59, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: 707 (hook), abagnale, routes, cheque, hospital, great_meadow,
# fbi_building, hollywood. Each draws on its narration beat (t0 = the
# naming word start).
ELLS = [
    ((2400, 800), 280, 180, 2.03, 0.5),    # panam_707 (the pilot)
    ((1200, 800), 260, 320, 8.06, 0.5),    # abagnale_2008 (the man)
    ((2700, 4300), 260, 200, 14.97, 0.5),  # panam_routes (a million miles)
    ((2700, 1900), 260, 140, 16.69, 0.5),  # cheque (printed cheques)
    ((900, 2700), 260, 170, 20.09, 0.5),   # hospital (Atlanta)
    ((900, 3500), 280, 200, 27.99, 0.5),   # great_meadow (the prison)
    ((2700, 3500), 260, 170, 37.57, 0.5),  # fbi_building (the FBI)
    ((900, 5100), 280, 200, 50.35, 0.5),   # hollywood_sign (Hollywood)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1965" at L6 (spoken "sixty-five" 34.03), "1968" at L6
# (spoken "sixty-eight" 35.61), "1970" at L7 (spoken "seventy" 37.04),
# "1971" at L8 (spoken "seventy-one" 43.73), "1974" at L8 (spoken
# "seventy-four" 46.63). The L6 cards are 1.4s each so 1965/1968/1970
# never overlap in time — the engine shows only the first matching card.
YEAR_CARDS = [(34.03, 35.43, "1965"), (35.61, 37.01, "1968"), (37.04, 38.44, "1970"), (43.73, 45.13, "1971"), (46.63, 48.03, "1974")]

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
    # either photo column). "10 CHEQUES" sits at y=4680 (not 4300) so the
    # 1971/1974 year cards never meet it during the L8 approach framing.
    add(make_paper([('$2,500,000', 36)], 600, 200), 1800, 1550, 0, 0.0, "make_paper", 600, 200)
    add(make_paper([('CATCH ME', 36), ('IF YOU CAN', 36)], 600, 260), 1800, 5900, 0, 7.54, "make_paper", 600, 260)
    add(make_paper([('NO RECORD \u2014', 36), ('LOUISIANA BAR', 36)], 700, 260), 1800, 2500, 0, 18.72, "make_paper", 700, 260)
    add(make_paper([('INMATE #25367', 36), ('GREAT MEADOW', 36), ('1965\u20131968', 36)], 700, 340), 1800, 3800, 0, 29.54, "make_paper", 700, 340)
    add(make_paper([('10 CHEQUES', 36), ('$1,448.60', 36)], 540, 260), 1800, 4680, 0, 36.59, "make_paper", 540, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["abagnale_2008"], 550), 1200, 800, -2, 0.0, "make_card", 550, PHOTO["abagnale_2008"]["h"])
    add(make_card(IMG["panam_707"], 650), 2400, 800, 2, 0.0, "make_card", 650, PHOTO["panam_707"]["h"])
    add(make_card(IMG["new_rochelle"], 600), 900, 1900, -2, 7.54, "make_card", 600, PHOTO["new_rochelle"]["h"])
    add(make_card(IMG["cheque"], 600), 2700, 1900, 2, 13.26, "make_card", 600, PHOTO["cheque"]["h"])
    add(make_card(IMG["panam_routes"], 600), 2700, 4300, -2, 13.26, "make_card", 600, PHOTO["panam_routes"]["h"])
    add(make_card(IMG["hospital"], 600), 900, 2700, 2, 18.72, "make_card", 600, PHOTO["hospital"]["h"])
    add(make_card(IMG["louisiana_capitol"], 550), 2700, 2700, -2, 18.72, "make_card", 550, PHOTO["louisiana_capitol"]["h"])
    add(make_card(IMG["great_meadow"], 650), 900, 3500, 2, 24.06, "make_card", 650, PHOTO["great_meadow"]["h"])
    add(make_card(IMG["fbi_building"], 600), 2700, 3500, -2, 36.59, "make_card", 600, PHOTO["fbi_building"]["h"])
    add(make_card(IMG["cobb_courthouse"], 600), 900, 4300, 2, 36.59, "make_card", 600, PHOTO["cobb_courthouse"]["h"])
    add(make_card(IMG["fbi_academy"], 550), 2700, 5100, -2, 43.31, "make_card", 550, PHOTO["fbi_academy"]["h"])
    add(make_card(IMG["hollywood_sign"], 650), 900, 5100, 2, 50.35, "make_card", 650, PHOTO["hollywood_sign"]["h"])
    # Two stamps: HIS STORY on the legend (the 707, L1) vs THE RECORDS on
    # the paper trail (Great Meadow, L5). Both persist. Never on bodies.
    return [(make_stamp("HIS STORY"), (2400, 800), -12, 2.03, None),
            (make_stamp("THE RECORDS"), (900, 3500), -12, 27.99, None)]

SHAKE_TIMES = (2.03, 27.99)  # stamp slams: HIS STORY (legend) + THE RECORDS (paper trail); shake 0.35 s, RGB split 0.2 s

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
