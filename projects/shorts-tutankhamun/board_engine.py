"""Tutankhamun — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Frank Abagnale vertical short engine
(projects/shorts-frank-abagnale/board_engine.py), itself forked from Troy /
Lincoln. ONE continuous camera over one 3600x6400 board world (9:16
exactly — compact, no strips), typewriter tags, red rope network, verdict
stamp, YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/tutankhamun-s1/
(BEAT-NOTES.md + STATE.md). Voice 56.61s, film DUR 58.6s = 1,758 frames.
12 photos, each once; NO background map (bare board — Abagnale precedent).
Three YEAR_CARDs (1332 BC, 1323 BC as two quick cards 0.86s apart so each
spoken year is big and bold at its moment; 1922). One stamp: NO CURSE on
Howard Carter (the man who opened the tomb and lived sixteen more years),
slamming at "lived" (49.98). NO KILLED stamps — nobody is murdered in
this story; Carnarvon died of an infected bite. The curse is attributed to
"the papers" in the script, never asserted.

Fact holds (BEAT-NOTES.md): reign c. 1332-1323 BC, 18th Dynasty
(conventional chronology); discovery 4 Nov 1922, opening 26 Nov 1922
(Carter's "wonderful things"); 5,398 objects catalogued; innermost
coffin opened 28 Oct 1925 ("three years later"); Carnarvon died 5 Apr
1923; Carter died 2 Mar 1939, sixteen years after the discovery. Cause of
death is NOT in the script (unsettled). No free-footage clip was found;
none is used. The Carnarvon portrait is George Herbert, 5th Earl,
reclining reading in Egypt (Harry Burton, PD) — NOT the 18th-century
engraving of an earlier Earl (4674085/4674086), which is the WRONG PERSON
and is banned from this build. The gold-coffin slide (ETH-BIB) is cropped
to the photo area only (caption strip + archive label removed).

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
    ENTIRELY off-frame (strict rule). Tag 1 (hook) uses slot "above" so it
    cannot collide with tag 2 (same photo, below1) during 3.49-4.0.
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A and C + the bottom-centre exterior
    linked from the coffin and the throne. Every rope draws progressively
    on its photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: NO CURSE on Howard Carter (the man who lived), never on a
    body. The stamp's t0 must also appear in SHAKE_TIMES (stamp thud +
    shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person, the wrong
Carnarvon engraving (4674085/4674086), any KILLED stamp, asserting the
curse as fact. Tags type at 22 chars/s. No child, no blood close-up, no
bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    gold_mask="gold_mask.jpg", valley_009="valley_009.jpg",
    carter_1924="carter_1924.jpg", dig_016="dig_016.jpg",
    sealed_door="sealed_door.jpg", tomb_steps="tomb_steps.jpg",
    carnarvon="carnarvon.jpg", antechamber_011="antechamber_011.jpg",
    chariots_035="chariots_035.jpg", gold_coffin="gold_coffin.jpg",
    throne_back="throne_back.jpg",
    tomb_exterior="tomb_exterior.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered, EXCEPT
# gold_coffin, which was cropped on disk to the slide's photo area only
# (caption strip + archive label removed before the build).
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: carnarvon is George Herbert, 5th Earl, reclining
# reading in Egypt (Harry Burton, PD) — the 18th-century engravings
# 4674085/4674086 are a DIFFERENT (earlier) Earl and are banned.
# gold_coffin is the ETH-BIB hand-coloured lantern slide of the innermost
# solid-gold coffin (Leo Wehrli, CC BY-SA 4.0), cropped to the photo area.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.6  # 1,758 frames; voice 56.61 + 1.99 tail (film 58.6s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.6-58.6)
CTA_TITLE = "TUTANKHAMUN"   # red serif title
CTA_SUB1 = "A BOY KING \u00b7 5,000 TREASURES"  # mono (<=1000px at 40px mono)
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
# (MAP_KEY None — bare board, Abagnale precedent).
# Layout: hub photo gold_mask (650w) at (2400,800); two columns x=900 /
# x=2700, rows A-E y 1900-5100; bottom-centre tomb_exterior (600w) at
# (1800,5900). World heights h are measured from the real image aspect.
LAYOUT = [
    ("gold_mask", 2400, 800, 650),
    ("valley_009", 900, 1900, 600), ("carter_1924", 2700, 1900, 550),
    ("dig_016", 900, 2700, 600), ("sealed_door", 2700, 2700, 520),
    ("tomb_steps", 900, 3520, 650), ("carnarvon", 2700, 3520, 520),
    ("antechamber_011", 900, 4300, 650), ("chariots_035", 2700, 4300, 600),
    ("gold_coffin", 900, 5100, 650), ("throne_back", 2700, 5100, 550),
    ("tomb_exterior", 1800, 5900, 600),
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
# Camera: start ON the gold mask (hook punch at 0.0, tag above the mask);
# punch the tomb exterior at "forgot" (5.9); glide to the hub for the L3
# year cards; punch the throne at "eighteenth" (11.1); glide to Row A for
# the 1922 card; punch valley / Carter / staircase / sealed door down
# column A/B; L5 cluster (date paper) then a long tomb-steps hold through
# "wonderful things"; L6 antechamber + chariots; L7 gold coffin, then a
# long whip back to the mask for "the gold mask"; L8 Carnarvon, then
# Carter again for the NO CURSE stamp at "lived" (49.98); L9 pull-back to
# the full board, completing at CTA_T 54.6. NEVER FROZEN: drift keys ~4s
# apart. Deliberate skips: L5 "candle" (23.0) is NOT re-punched on the
# sealed door — the tomb-steps hold covers the whole L5 discovery beat;
# L7 "today" (42.31) is NOT re-punched — the mask hold covers it.
K = [
     (0.0, 2400, 1224, 0.85, 0),     # mask punch at the hook ("A boy became king")
     (1.5, 2400, 1224, 0.86, 0),     # mask hold
     (2.5, 2400, 1210, 0.87, 0),     # mask drift
     (3.49, 2400, 1224, 0.85, 0),    # mask re-centre ("Tutankhamun")
     (4.5, 2400, 1224, 0.86, 0),     # mask hold
     (5.5, 2400, 1210, 0.87, 0),     # mask drift
     (5.9, 1800, 6324, 0.85, 0),     # tomb_exterior punch ("forgot")
     (6.6, 1800, 6324, 0.86, 0),     # exterior hold
     (7.91, 1800, 1100, 0.57, 0),    # L3 glide to hub (1332 BC card at 8.49)
     (9.0, 1800, 1500, 0.55, 0),     # hub glide down (1323 BC card at 9.35)
     (10.0, 1800, 4300, 0.55, 0),    # mid-glide brake: the throne is on screen at 10.0 (b)
     (11.1, 2700, 5524, 0.85, 0),    # throne punch ("eighteenth")
     (11.8, 2700, 5524, 0.86, 0),    # throne hold
     (12.5, 1800, 1900, 0.50, 0),    # glide to Row A cluster (1922 card at 12.6)
     (13.79, 900, 2324, 0.85, 0),    # valley punch ("Valley")
     (14.5, 900, 2324, 0.86, 0),     # valley hold
     (15.85, 2700, 2324, 0.85, 0),   # carter punch ("Howard")
     (16.5, 2700, 2324, 0.86, 0),    # carter hold
     (16.75, 900, 3124, 0.85, 0),    # dig punch ("staircase")
     (17.4, 900, 3124, 0.86, 0),     # dig hold
     (18.6, 900, 3124, 0.86, 0),     # dig hold (valley->dig rope on screen at 18.0/18.5)
     (18.72, 2700, 3124, 0.85, 0),   # sealed_door punch ("sealed") — 0.12s snap
     (19.4, 2700, 3124, 0.86, 0),    # sealed hold
     (19.85, 2700, 3124, 0.86, 0),   # sealed hold (HOWARD CARTER tag fades by 19.85)
     (19.9, 1800, 3100, 0.43, 0),    # L5 cluster — 0.05s snap at the caption boundary
     (21.23, 900, 3944, 0.85, 0),    # tomb_steps punch ("Carter")
     (23.5, 900, 3900, 0.86, 0),     # tomb_steps drift down (continuous motion)
     (25.5, 900, 3860, 0.87, 0),     # tomb_steps drift down
     (27.87, 900, 3820, 0.88, 0),    # tomb_steps drift down (WONDERFUL THINGS)
     (29.97, 900, 3820, 0.88, 0),    # tomb_steps hold
     (30.02, 900, 4724, 0.85, 0),    # antechamber punch — 0.05s snap at the caption boundary
     (30.52, 900, 4724, 0.86, 0),    # antechamber hold ("five")
     (31.2, 900, 4724, 0.86, 0),     # antechamber hold
     (32.88, 2700, 4724, 0.85, 0),   # chariots punch ("chariots")
     (33.6, 2700, 4724, 0.86, 0),    # chariots hold
     (34.5, 2700, 4710, 0.87, 0),    # chariots drift
     (35.85, 2700, 4710, 0.87, 0),   # chariots hold
     (35.9, 1800, 4600, 0.43, 0),    # L7 cluster — 0.05s snap at the caption boundary
     (38.02, 900, 5524, 0.85, 0),    # gold_coffin punch ("solid") — snap at the boundary
     (38.7, 900, 5524, 0.86, 0),     # gold_coffin hold
     (40.59, 900, 5524, 0.86, 0),    # gold_coffin hold
     (40.64, 2400, 1224, 0.85, 0),   # mask re-punch — 0.05s snap at the caption boundary
     (40.98, 2400, 1224, 0.86, 0),   # mask hold ("gold" — the mask)
     (43.09, 2400, 1224, 0.86, 0),   # mask hold
     (43.14, 1800, 2700, 0.85, 0),   # L8 hold (papers column) — snap at the caption boundary
     (45.68, 1800, 2700, 0.85, 0),   # L8 hold (papers column)
     (45.73, 1800, 2700, 0.85, 0),   # L8 hold through the end of caption 58 (45.73)
     (45.78, 2700, 3944, 0.85, 0),   # carnarvon punch ("Lord") — 0.05s snap, lands 0.05s after the word
     (46.7, 2700, 3944, 0.86, 0),    # carnarvon hold ("died months later")
     (48.6, 2700, 3944, 0.86, 0),    # carnarvon hold
     (48.65, 2700, 2324, 0.85, 0),   # carter re-punch — 0.05s snap at the caption boundary
     (49.14, 2700, 2324, 0.86, 0),   # carter hold ("Howard")
     (49.98, 2700, 2324, 0.86, 0),   # carter hold + NO CURSE stamp
     (50.8, 2700, 2310, 0.87, 0),    # carter drift
     (54.55, 2700, 2310, 0.87, 0),   # carter hold through L9
     (54.6, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (58.6, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 1 (hook) uses
# slot "above" so it cannot collide with tag 2 (same photo, below1) during
# 3.49-4.0. Tag 13 ("THE GOLD MASK") re-anchors the mask at 40.98.
TAGS = [
        ("gold_mask", "A BOY KING AT NINE", 0.0, "above", 0),
        ("gold_mask", "TUTANKHAMUN \u00b7 KING OF EGYPT", 3.49, "below1", 0),
        ("tomb_exterior", "FORGOTTEN FOR 3,000 YEARS", 5.9, "below1", 0),
        ("throne_back", "EIGHTEENTH DYNASTY", 11.1, "below1", 0),
        ("valley_009", "VALLEY OF THE KINGS \u00b7 1922", 13.79, "below1", 0),
        ("carter_1924", "HOWARD CARTER", 15.85, "below1", 0),
        ("dig_016", "THE STAIRCASE", 16.75, "below1", 0),
        ("sealed_door", "A SEALED DOOR", 18.72, "below1", 0),
        ("tomb_steps", "WONDERFUL THINGS", 27.87, "below1", 0),
        ("antechamber_011", "5,000 TREASURES", 30.52, "below1", 0),
        ("chariots_035", "CHARIOTS AND STATUES", 32.88, "below1", 0),
        ("gold_coffin", "SOLID GOLD COFFIN", 38.02, "below1", 0),
        ("gold_mask", "THE GOLD MASK", 40.98, "below1", 0),
        ("carnarvon", "LORD CARNARVON", 45.73, "below1", 0),
        ("carter_1924", "LIVED 16 MORE YEARS", 49.98, "above", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C + the bottom-centre exterior linked from the
# gold coffin and the throne. A rope's t0 is the later of the two photos
# it joins, or its photo's narration beat. Every rope draws progressively
# on its photo's narration beat. Width max(4, int(8*z)) px.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the gold_mask hub to every photo — the
# rail is the spoke distributor (mask -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, coffin/throne ->
# exterior). Direct centre-to-centre spokes were rejected: they would
# cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((2400, 1220), (2400, 1320), 0.0, 1.2),     # gold_mask -> rail
    ((900, 1320), (900, 1651), 13.79, 1.2),     # rail -> valley_009
    ((2700, 1320), (2700, 1545), 15.85, 1.2),   # rail -> carter_1924
    ((900, 2149), (900, 2457), 16.75, 1.2),     # valley -> dig_016
    ((2700, 2255), (2700, 2319), 18.72, 1.2),   # carter -> sealed_door
    ((900, 2943), (900, 3279), 27.87, 1.2),     # dig -> tomb_steps
    ((2700, 3081), (2700, 3311), 46.0, 1.2),    # sealed_door -> carnarvon
    ((900, 3761), (900, 4047), 30.52, 1.2),     # tomb_steps -> antechamber
    ((2700, 3729), (2700, 4067), 32.88, 1.2),   # carnarvon -> chariots
    ((900, 4553), (900, 4895), 38.02, 1.2),     # antechamber -> gold_coffin
    ((2700, 4533), (2700, 4811), 32.88, 1.2),   # chariots -> throne_back
    ((1214, 1900), (2411, 1900), 15.85, 1.2),   # cross-link Row A
    ((1239, 3520), (2426, 3520), 46.0, 1.2),    # cross-link Row C
    ((900, 5305), (1486, 5714), 5.9, 1.2),      # gold_coffin -> tomb_exterior
    ((2411, 5389), (2114, 5714), 10.96, 1.2),   # throne_back -> tomb_exterior
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: gold_mask (hook), valley_009, sealed_door, tomb_steps,
# antechamber_011, gold_coffin, carnarvon, carter_1924. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((2400, 800), 280, 320, 0.0, 0.5),     # gold_mask (the boy king, hook)
    ((900, 1900), 280, 200, 13.79, 0.5),   # valley_009 (the Valley)
    ((2700, 2700), 200, 300, 18.72, 0.5),  # sealed_door (the sealed door)
    ((900, 3520), 280, 200, 19.77, 0.5),   # tomb_steps (L5 cluster — covers the whole hold)
    ((900, 4300), 280, 200, 30.52, 0.5),   # antechamber_011 (the treasures)
    ((900, 5100), 280, 170, 38.02, 0.5),   # gold_coffin (solid gold)
    ((2700, 3520), 240, 160, 45.73, 0.5),  # carnarvon (Lord Carnarvon)
    ((2700, 1900), 220, 280, 49.98, 0.5),  # carter_1924 (the man who lived)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1332 BC" at L3 (spoken "thirteen" 8.49), "1323 BC" at L3
# (spoken "thirteen" 9.35) — two quick cards 0.86s apart so each spoken year
# is big and bold at its moment; "1922" at L4 (spoken "nineteen" 12.60).
# The engine shows only the first matching card, so the cards never overlap
# in time.
YEAR_CARDS = [(8.49, 9.32, "1332 BC"), (9.35, 10.8, "1323 BC"), (12.60, 14.6, "1922")]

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
    # either photo column). No paper exists during any year-card window
    # (8.49-10.8, 12.6-14.6), so year cards can never meet paper text (h).
    add(make_paper([('26 NOVEMBER', 36), ('1922', 36)], 600, 260), 1800, 3100, 0, 19.77, "make_paper", 600, 260)
    add(make_paper([('5,398 OBJECTS', 36)], 600, 200), 1800, 3900, 0, 29.31, "make_paper", 600, 200)
    add(make_paper([('OCT 1925', 36), ('GOLD COFFIN', 36)], 600, 260), 1800, 4700, 0, 36.65, "make_paper", 600, 260)
    add(make_paper([('THE PAPERS', 36), ('SAID CURSED', 36)], 600, 260), 1800, 2700, 0, 43.14, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["gold_mask"], 650), 2400, 800, -2, 0.0, "make_card", 650, PHOTO["gold_mask"]["h"])
    add(make_card(IMG["tomb_exterior"], 600), 1800, 5900, 2, 2.98, "make_card", 600, PHOTO["tomb_exterior"]["h"])
    add(make_card(IMG["throne_back"], 550), 2700, 5100, -2, 7.91, "make_card", 550, PHOTO["throne_back"]["h"])
    add(make_card(IMG["valley_009"], 600), 900, 1900, -2, 12.5, "make_card", 600, PHOTO["valley_009"]["h"])
    add(make_card(IMG["carter_1924"], 550), 2700, 1900, 2, 12.5, "make_card", 550, PHOTO["carter_1924"]["h"])
    add(make_card(IMG["dig_016"], 600), 900, 2700, -2, 12.5, "make_card", 600, PHOTO["dig_016"]["h"])
    add(make_card(IMG["sealed_door"], 520), 2700, 2700, 2, 12.5, "make_card", 520, PHOTO["sealed_door"]["h"])
    add(make_card(IMG["tomb_steps"], 650), 900, 3520, -2, 19.77, "make_card", 650, PHOTO["tomb_steps"]["h"])
    add(make_card(IMG["carnarvon"], 520), 2700, 3520, 2, 19.77, "make_card", 520, PHOTO["carnarvon"]["h"])
    add(make_card(IMG["antechamber_011"], 650), 900, 4300, -2, 29.31, "make_card", 650, PHOTO["antechamber_011"]["h"])
    add(make_card(IMG["chariots_035"], 600), 2700, 4300, 2, 29.31, "make_card", 600, PHOTO["chariots_035"]["h"])
    add(make_card(IMG["gold_coffin"], 650), 900, 5100, -2, 36.65, "make_card", 650, PHOTO["gold_coffin"]["h"])
    # One stamp: NO CURSE on Howard Carter (the man who opened the tomb and
    # lived sixteen more years), slamming at "lived" (49.98). It answers the
    # "THE PAPERS SAID CURSED" paper. Never on a body; no KILLED stamp.
    return [(make_stamp("NO CURSE"), (2700, 1900), -12, 49.98, None)]

SHAKE_TIMES = (49.98,)  # stamp slam: NO CURSE on Carter at "lived"; shake 0.35 s, RGB split 0.2 s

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
