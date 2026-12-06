"""Julius Caesar — SHORT (vertical 9:16). Second short in the doc-shorts run.

Forked from the Lincoln short engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, KILLED stamp, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master. Renders on
GitHub only; never run locally.

STATUS: built from ~/workspace/long-form-videos/doc-shorts/julius-caesar-s1/
BEAT-NOTES.md (2026-12-06). Voice 56.92s, film DUR 58.9s = 1,767 frames
(voice + 1.98s tail — tight, 0.08s under the 59s cap; never lengthen the
tail). 14 photos, each once; roman_empire_44bc is the feathered background
map, not a card. FIVE year cards (100 BC at L3, 60 BC at L4, 49 BC at L5,
44 BC at L6 and again at L9). ONE stamp (KILLED on largo_argentina, the
murder site, at "daggers" 53.62). No Venus portrait exists (document card
P1 instead); no Cassius portrait exists (the EID MAR coin stands for the
conspiracy); no Calpurnia / soothsayer portrait exists (document card P3).
Disputed items excluded from the script: "Et tu, Brute?", "the die is cast",
birth day 12 vs 13 July, Brutus-as-son.

Machinery kept from the Lincoln engine (see its docstring for the notes):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally; no sepia branch, no colour path anywhere.
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts so each punch-in lands on a fully opaque
    photo. Camera punch keys land ON the trigger word; a short hold key
    follows each fast punch so the tag types while the camera is still on
    the photo.
 5. Tags: anchor = photo centre; tag box computed from the CURRENT camera
    at draw time (slot below1/below2/above). Type at 22 chars/s, fade at
    t0+3.5. Font Courier Prime Bold 38. A tag box counts only when ENTIRELY
    off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + one cross-link. Every rope draws progressively on its
    photo's beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600, z chosen so the subject is
    >=432px wide on screen (screen width = wworld * z). Cluster holds:
    z~0.43-0.44, cx=1800. Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: KILLED on PLACE photos only, never bodies. Each stamp's t0
    must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page. Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    caesar_tusculum="caesar_tusculum.jpg", caesar_chiaramonti="caesar_chiaramonti.jpg",
    caesar_arles="caesar_arles.jpg", forum="forum.jpg",
    pompey_young_louvre="pompey_young_louvre.jpg", crassus="crassus.jpg",
    alesia="alesia.jpg", rubicon="rubicon.jpg", curia_julia="curia_julia.jpg",
    brutus_den_cng="brutus_den_cng.jpg", brutus_eidmar_bm1="brutus_eidmar_bm1.jpg",
    largo_argentina="largo_argentina.jpg", eid_mar_obv="eid_mar_obv.jpg",
    capitoline="capitoline.jpg",
    roman_empire_44bc="roman_empire_44bc.png").items()}
# No crops: every Caesar asset is used whole (no modern intrusions to cut).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.9  # 1,767 frames; voice 56.92 + 1.98 tail (TIGHT: 0.08s under the 59s cap)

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
CTA_TITLE = "JULIUS CAESAR"   # red serif title
CTA_SUB1 = "STABBED 23 TIMES BY HIS BEST FRIENDS"  # the long's title, mono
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
# Layout: hub row y~800 — caesar_tusculum (700w) at (1200,800),
# caesar_chiaramonti (600w) at (2400,800); two columns x=900 / x=2700,
# rows A-F y 1900-5900. roman_empire_44bc is the background (build_bg), NOT
# a card — it is NOT in LAYOUT (the audit's rope-connectivity hub is
# caesar_tusculum, not the map). World heights h are measured from the real
# image aspect.
LAYOUT = [
    ("caesar_tusculum", 1200, 800, 700), ("caesar_chiaramonti", 2400, 800, 600),
    ("forum", 900, 1900, 600), ("pompey_young_louvre", 2700, 1900, 500),
    ("alesia", 900, 2700, 600), ("crassus", 2700, 2700, 500),
    ("rubicon", 900, 3500, 600), ("curia_julia", 2700, 3500, 550),
    ("brutus_den_cng", 900, 4300, 500), ("brutus_eidmar_bm1", 2700, 4300, 550),
    ("largo_argentina", 900, 5100, 600), ("eid_mar_obv", 2700, 5100, 500),
    ("capitoline", 900, 5900, 600), ("caesar_arles", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: roman_empire_44bc (2052x1414, aspect 0.689) feathered behind the
# top area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1600*1414/2052
# = 1102. Board px, NOT R-multiplied: a map of world width 1600 occupies
# 1600 board px. Covers x 1000-2600, y 235-1337 (centre (1800, 786)) — behind
# the Caesar hub row, ending above Row A.
MAP_KEY = "roman_empire_44bc"
MAP_CX, MAP_CY = 1800, 786
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1102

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
    # Map hub background (roman_empire_44bc, feathered behind the top area).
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
# in frame); a short hold key follows each fast L3 punch so the tag types
# while the camera is still on the photo. Cluster holds z=0.43-0.44, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the Caesar hub row + hook z~0.55; glide down; punch-in
# z 0.85-0.91 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.43 for both columns to fit fully in frame at 1080 wide);
# pull-back to full board z=0.30 at CTA_T 54.9. NEVER FROZEN: drift keys
# ~4s apart.
# Deliberate skips: L3 "Rome" (11.43) is NOT re-punched — forum was punched
# at L2 (8.74) 2.7s earlier; L8 has no punches (warnings are document cards,
# the camera holds the L7/L8 cluster on P3); L9 "friends" (51.2) is NOT
# re-punched — largo was punched at "March" (49.36) and again at
# "petitions" (52.52). Tag 10 anchors eid_mar_obv (not largo): the largo->
# eid_mar whip at 49.36-49.87 is 0.51s, so a largo-anchored tag would be
# off-frame at t0+0.4 (audit (e)).
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: Caesar hub row + hook
     (0.18, 1200, 1224, 0.85, 0),    # tusculum punch (stabbed)
     (0.9, 1200, 1224, 0.86, 0),     # tusculum hold
     (1.76, 2400, 1224, 0.85, 0),    # chiaramonti punch (best friends)
     (2.6, 2400, 1224, 0.86, 0),     # chiaramonti hold
     (4.61, 1650, 1000, 0.50, 0),    # L2 pull-back to top row
     (6.9, 1800, 1500, 0.60, 0),     # middle glide down
     (7.37, 900, 3109, 0.88, 0),     # alesia punch (Gaul)
     (8.0, 900, 3109, 0.89, 0),      # alesia hold
     (8.74, 900, 2309, 0.88, 0),     # forum punch (Rome)
     (9.2, 900, 2309, 0.89, 0),      # forum hold
     (9.42, 1200, 1224, 0.85, 0),    # tusculum punch (L3 start — 'Caesar'; run-1 (t) fix)
     (10.6, 1200, 1224, 0.86, 0),    # tusculum hold
     (14.04, 1200, 1224, 0.86, 0),   # tusculum hold (Venus — descent paper in frame)
     (15.25, 1800, 2100, 0.60, 0),   # L4 glide toward pompey/crassus
     (16.63, 2700, 2300, 0.90, 0),   # pompey punch (Pompey)
     (17.2, 2700, 2300, 0.91, 0),    # pompey hold
     (17.49, 2700, 3100, 0.90, 0),   # crassus punch (Crassus)
     (18.5, 2700, 3100, 0.91, 0),    # crassus hold
     (19.45, 2700, 2300, 0.90, 0),   # pompey punch (Triumvirate)
     (20.47, 1800, 2900, 0.60, 0),   # L5 glide toward rubicon
     (22.08, 900, 3909, 0.88, 0),    # rubicon punch (Rubicon)
     (22.8, 900, 3909, 0.89, 0),     # rubicon hold
     (26.0, 900, 3890, 0.90, 0),     # rubicon drift (civil war)
     (27.12, 1800, 3400, 0.55, 0),   # L6 glide toward curia
     (29.16, 2700, 3909, 0.88, 0),   # curia punch (forty-four — 44 BC year card)
     (30.35, 2700, 3909, 0.89, 0),   # curia hold (Senate)
     (30.96, 2700, 3909, 0.90, 0),   # curia drift (dictator)
     (34.06, 1800, 4200, 0.43, 0),   # L7 cluster Rows C/D
     (36.20, 2700, 4709, 0.88, 0),   # eidmar_bm1 punch (Cassius)
     (36.8, 2700, 4709, 0.89, 0),    # eidmar hold
     (37.25, 900, 4700, 0.90, 0),    # brutus_den punch (Brutus)
     (37.9, 900, 4700, 0.91, 0),     # brutus hold
     (40.2, 900, 4690, 0.92, 0),     # brutus drift (son)
     (40.83, 1800, 4200, 0.43, 0),   # L8 cluster (warnings — P3 paper in frame)
     (41.81, 1800, 4200, 0.43, 0),   # L8 drift (soothsayer)
     (44.0, 1800, 4180, 0.43, 0),    # L8 drift 2 (the written note)
     (47.29, 2700, 3909, 0.88, 0),   # curia punch (Senate — walked in unarmed)
     (48.0, 2700, 3909, 0.89, 0),    # curia hold
     (48.74, 1800, 5800, 0.43, 0),   # L9 cluster Rows E/F
     (49.36, 900, 5509, 0.88, 0),    # largo punch (March)
     (49.87, 2700, 5500, 0.90, 0),   # eid_mar_obv punch (forty-four — 44 BC year card)
     (51.5, 2700, 5500, 0.91, 0),    # eid_mar hold
     (52.0, 1800, 5800, 0.43, 0),    # L9 cluster (petitions beat — board as board)
     (52.52, 900, 5509, 0.88, 0),    # largo punch (petitions)
     (53.2, 900, 5509, 0.89, 0),     # largo hold
     (53.62, 900, 5509, 0.90, 0),    # largo drift (daggers — KILLED stamp slams)
     (54.77, 900, 5509, 0.90, 0),    # largo hold through caption 70 (run-1 (t) fix)
     (56.5, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text appears at 54.9 over the settling board)
     (58.9, 1800, 3200, 0.30, 0),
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
# Tag 4 uses slot "above": below1 would put its bar (y 948-996) across the
# top of the crassus photo (y 980+) at the pompey punch; "above" (y 194-242)
# clears the pompey box (y 268+) and the map (ends y 93).
TAGS = [
        ("caesar_tusculum", "STABBED TWENTY-THREE TIMES", 0.18, "below1", 0),
        ("alesia", "CONQUERED GAUL", 7.37, "below1", 0),
        ("caesar_tusculum", "BORN IN ROME · 100 BC", 9.86, "below1", 0),
        ("pompey_young_louvre", "THE FIRST TRIUMVIRATE", 19.45, "above", 0),
        ("rubicon", "THE RUBICON", 22.08, "below1", 0),
        ("curia_julia", "DICTATOR FOR LIFE", 30.96, "below1", 0),
        ("brutus_eidmar_bm1", "THE CONSPIRACY", 36.20, "below1", 0),
        ("brutus_den_cng", "BRUTUS — TRUSTED LIKE A SON", 37.25, "below1", 0),
        ("curia_julia", "HE WALKED IN UNARMED", 47.29, "below1", 0),
        ("eid_mar_obv", "THE IDES OF MARCH", 49.87, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row (y=1400
# — below the hub photos' bottom edges 1339/1358, above P1's top 1420) +
# vertical chains down each column (each photo linked to the one above it)
# + one cross-link at Row A. A rope's t0 is the later of the two photos it
# joins. Endpoints sit on photo rect edges (border 14) so the audit's
# near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1400), (3300, 1400), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # tusculum -> chiaramonti (Caesar + Caesar)
    ((1200, 1339), (1200, 1400), 0.0, 1.2),     # tusculum -> rail
    ((900, 1400), (900, 1721), 5.05, 1.2),      # rail -> forum
    ((2700, 1400), (2700, 1518), 15.25, 1.2),   # rail -> pompey
    ((900, 2079), (900, 2543), 5.05, 1.2),      # forum -> alesia
    ((900, 2857), (900, 3261), 20.47, 1.2),     # alesia -> rubicon
    ((900, 3739), (900, 4162), 34.06, 1.2),     # rubicon -> brutus_den
    ((900, 4438), (900, 4861), 48.74, 1.2),     # brutus_den -> largo
    ((900, 5339), (900, 5661), 48.74, 1.2),     # largo -> capitoline
    ((2700, 2282), (2700, 2309), 15.25, 1.2),   # pompey -> crassus
    ((2700, 3091), (2700, 3120), 27.12, 1.2),   # crassus -> curia
    ((2700, 3880), (2700, 4092), 34.06, 1.2),   # curia -> eidmar_bm1
    ((2700, 4508), (2700, 4970), 48.74, 1.2),   # eidmar_bm1 -> eid_mar_obv
    ((2700, 5230), (2700, 5551), 48.74, 1.2),   # eid_mar_obv -> arles
    ((1214, 1900), (2436, 1900), 15.25, 1.2),   # cross-link Row A
    ((1164, 4438), (2411, 4508), 34.06, 1.2),   # cross-link Row D (the two conspirators; run-1 (l) fix)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 800), 300, 420, 0.18, 0.5),    # tusculum hub (stabbed)
    ((2400, 800), 260, 300, 1.76, 0.5),    # chiaramonti (best friends)
    ((900, 3500), 260, 200, 22.08, 0.5),   # rubicon (Rubicon)
    ((2700, 3500), 240, 320, 30.96, 0.5),  # curia_julia (dictator)
    ((900, 5100), 260, 200, 53.62, 0.5),   # largo_argentina (daggers)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "100 BC" at L3 (spoken "one" 10.16 — the 2nd "one" in the
# voice), "60 BC" at L4 ("sixty" 15.35), "49 BC" at L5 ("forty-nine" 20.57),
# "44 BC" at L6 ("forty-four" 29.16) and again at L9 ("forty-four" 49.87).
# ~2.5s each.
YEAR_CARDS = [(9.86, 12.36, "100 BC"), (15.35, 17.85, "60 BC"),
              (20.57, 23.07, "49 BC"), (29.16, 31.66, "44 BC"),
              (49.87, 52.37, "44 BC")]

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
    # Papers at their line starts. P1 sits at x=1050 (not 1800): at the
    # tusculum punch a paper at x=1800 is half off-frame right; at x=1050
    # it is fully in frame at every L2/L3 framing, clear of tusculum
    # (bottom 1339) and forum (top 1721) in world rects, and clear of the
    # "60 BC" year-card box during the L4 glide (run-1 (h) fix).
    # P2/P3/P4 sit in the middle column x=1800, clear of both photo columns.
    add(make_paper([('CLAIMED DESCENT', 36), ('FROM VENUS', 36)], 500, 260), 1050, 1550, 0, 9.42, "make_paper", 500, 260)
    add(make_paper([('POMPEY · CRASSUS', 36)], 500, 220), 1800, 3200, 0, 16.63, "make_paper", 500, 220)
    add(make_paper([('A DREAM · A NOTE', 36), ('NEVER READ', 36)], 900, 260), 1800, 4300, 0, 40.83, "make_paper", 900, 260)
    add(make_paper([('FIFTEENTH OF MARCH', 36)], 500, 300), 1800, 5900, 0, 48.74, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["caesar_tusculum"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["caesar_tusculum"]["h"])
    add(make_card(IMG["caesar_chiaramonti"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["caesar_chiaramonti"]["h"])
    add(make_card(IMG["forum"], 600), 900, 1900, 2, 5.05, "make_card", 600, PHOTO["forum"]["h"])
    add(make_card(IMG["alesia"], 600), 900, 2700, -2, 5.05, "make_card", 600, PHOTO["alesia"]["h"])
    add(make_card(IMG["pompey_young_louvre"], 500), 2700, 1900, -2, 15.25, "make_card", 500, PHOTO["pompey_young_louvre"]["h"])
    add(make_card(IMG["crassus"], 500), 2700, 2700, 2, 15.25, "make_card", 500, PHOTO["crassus"]["h"])
    add(make_card(IMG["rubicon"], 600), 900, 3500, 2, 20.47, "make_card", 600, PHOTO["rubicon"]["h"])
    add(make_card(IMG["curia_julia"], 550), 2700, 3500, -2, 27.12, "make_card", 550, PHOTO["curia_julia"]["h"])
    add(make_card(IMG["brutus_den_cng"], 500), 900, 4300, 2, 34.06, "make_card", 500, PHOTO["brutus_den_cng"]["h"])
    add(make_card(IMG["brutus_eidmar_bm1"], 550), 2700, 4300, -2, 34.06, "make_card", 550, PHOTO["brutus_eidmar_bm1"]["h"])
    add(make_card(IMG["largo_argentina"], 600), 900, 5100, 2, 48.74, "make_card", 600, PHOTO["largo_argentina"]["h"])
    add(make_card(IMG["eid_mar_obv"], 500), 2700, 5100, -2, 48.74, "make_card", 500, PHOTO["eid_mar_obv"]["h"])
    add(make_card(IMG["capitoline"], 600), 900, 5900, 2, 48.74, "make_card", 600, PHOTO["capitoline"]["h"])
    add(make_card(IMG["caesar_arles"], 500), 2700, 5900, -2, 48.74, "make_card", 500, PHOTO["caesar_arles"]["h"])
    # One stamp, on the murder-site PLACE photo, never a body. Persists.
    return [(make_stamp("KILLED"), (900, 5100), -12, 53.62, None)]     # Largo Argentina — the murder site

SHAKE_TIMES = (53.62,)  # stamp slam: KILLED (daggers); shake 0.35 s, RGB split 0.2 s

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
