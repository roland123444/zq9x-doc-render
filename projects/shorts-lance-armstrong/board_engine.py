"""Lance Armstrong — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Troy vertical short engine
(projects/shorts-troy/board_engine.py), itself forked from the Lincoln
vertical short engine. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/lance-armstrong-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.84s, film DUR 57.8s = 1,734 frames.
14 photos, each once; france_map (Route of the 1999 Tour de France) is the
feathered background map, not a card. Eight YEAR_CARDs (1971, 1993, 1996,
1999 x2, 2005, 2012, 2013), two stamps (STRIPPED on the 2005 yellow jersey,
CONFESSED on Armstrong 2010). NO free photo of the Oprah interview exists
— the confession beat is carried by the TV paper card + CONFESSED stamp +
year card + tags, never a press still. No KILLED stamps — nobody dies in
this story. The 1990 Worlds photo is young Armstrong (1990, NOT 1993) —
tagged "THE YOUNG CYCLIST" with no year claim; the 1993 year card carries
the championship year.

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
 9. Stamps: verdict stamps on the yellow jersey (STRIPPED) and the 2010
    portrait (CONFESSED). Each stamp's t0 must also appear in SHAKE_TIMES
    (stamp thud + shake).
10. TAG CONTAINMENT (new gate (t), 2026-12-06): pull-back/cluster camera
    keys (z <= 0.6) are timed AFTER every live tag has faded (t0+4.0), so
    no tag is ever partially off-frame at a settled pull-back framing.
    The final pull-back key (55.2) is after the last tag fades (54.98).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any photo of the Oprah interview (no free one
exists), any fake photograph of a real person. Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    armstrong_2009="armstrong_2009.jpg", armstrong_tdu2009="armstrong_tdu2009.jpg",
    texas_map="texas_map.png", armstrong_1990="armstrong_1990.jpg",
    wristband="wristband.jpg", paris_champs="paris_champs.jpg",
    lemond="lemond.jpg", yellow_paris="yellow_paris.jpg",
    freiburg_2000="freiburg_2000.jpg", madone="madone.jpg",
    yellow_jersey_2005="yellow_jersey_2005.jpg", armstrong_2010="armstrong_2010.jpg",
    medal_2000="medal_2000.jpg", paris_2010="paris_2010.jpg",
    france_map="france_map.png").items()}
# Crops: none — every photo used full-frame as gathered.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.8  # 1,734 frames; voice 55.84 + 1.96 tail (film 57.8s)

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
CTA_TITLE = "ARMSTRONG"   # red serif title
CTA_SUB1 = "SEVEN TOURS \u00b7 SEVEN LIES"  # mono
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
# Layout: hub row y~800 — armstrong_2009 (600w) at (1200,800),
# armstrong_tdu2009 (500w) at (2400,800); two columns x=900 / x=2700,
# rows A-F y 1900-5900; medal_2000 in the middle at (1800,5900).
# france_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is armstrong_2009, not the map). World
# heights h are measured from the real image aspect.
LAYOUT = [
    ("armstrong_2009", 1200, 800, 600), ("armstrong_tdu2009", 2400, 800, 500),
    ("texas_map", 900, 1900, 600), ("armstrong_1990", 2700, 1900, 600),
    ("wristband", 900, 2700, 600), ("paris_champs", 2700, 2700, 500),
    ("lemond", 900, 3500, 600), ("yellow_paris", 2700, 3500, 650),
    ("freiburg_2000", 900, 4300, 600), ("madone", 2700, 4300, 600),
    ("yellow_jersey_2005", 900, 5100, 550), ("armstrong_2010", 2700, 5100, 500),
    ("medal_2000", 1800, 5900, 500), ("paris_2010", 900, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: france_map (Route of the 1999 Tour de France, square 3198x3204,
# CC BY-SA 3.0, Andrei I. Loas) feathered behind the top area, like the longs'
# build_bg maps. MAP_W=1400 -> MAP_H = 1402. Board px, NOT R-multiplied.
# Covers x 1100-2500, y 200-1602 (centre (1800, 901)) — behind the hub-row
# portraits, ending above Row A (top 1612).
MAP_KEY = "france_map"
MAP_CX, MAP_CY = 1800, 901
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1100, 200, 1400, 1402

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
    # Map hub background (france_map, feathered behind the top area).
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
# Camera: opens punched on the hook portrait (armstrong_2009, "Seven" at
# 0.0); glides down the board; PUNCH-IN (z 0.85-0.93) on each named photo ON
# its trigger word, photo centre at screen y=600, cy = cy_photo + 360/z;
# cluster holds z 0.43-0.44, cx=1800 (both columns fully in frame).
# Pull-back/cluster keys (z <= 0.6) are timed AFTER every live tag fades
# (tag life 3.5s + 0.5s fade = gone at t0+4.0): L3 glide 10.8 (tag 4 fades
# 10.63), L4 glide 15.7 (tag 5 fades 15.58), L6 cluster 31.7 (tags 9/10 fade
# 28.06/31.52), final pull-back 55.2 (last tag fades 54.98). NO cluster key
# at 25.58 (tag 9 alive) — the L6 wide hold is 31.7 instead. Final
# pull-back to full board z=0.30 starts at 55.2 (CTA_T 53.8, text appears
# over the settling board). NEVER FROZEN: drift keys ~4s apart at most.
# Deliberate skips: L2 "world champion" is punched on armstrong_1990, not
# re-punched; the medal is punched at 40.45 on "medal" (not 39.78 on
# "Olympic") so the BANNED tag has faded first.
K = [
     (0.0, 1200, 1223, 0.85, 0),     # armstrong_2009 punch ("Seven") — hook
     (0.7, 1200, 1223, 0.86, 0),     # hold
     (1.5, 1200, 1210, 0.87, 0),     # drift ("lie" 2.04)
     (2.5, 1200, 1210, 0.87, 0),     # hold through L1 end (2.42)
     (3.19, 2410, 1209, 0.88, 0),    # tdu2009 punch ("Lance")
     (4.50, 2410, 1209, 0.89, 0),    # hold to the cut (caption 5 spans to 4.53)
     (4.53, 900, 2309, 0.88, 0),     # texas punch ("Texas")
     (5.2, 900, 2309, 0.89, 0),      # hold (1971 card 5.05-7.50)
     (6.0, 900, 2300, 0.90, 0),      # drift
     (6.63, 2700, 2309, 0.88, 0),    # armstrong_1990 punch ("world")
     (7.3, 2700, 2309, 0.89, 0),     # hold (1993 card 7.52-9.35)
     (8.2, 2700, 2300, 0.90, 0),     # drift
     (10.8, 1800, 2400, 0.55, 0),    # L3 glide down (tag 4 faded 10.63)
     (11.58, 900, 3109, 0.88, 0),    # wristband punch ("cancer")
     (12.2, 900, 3109, 0.89, 0),     # hold
     (13.0, 900, 3100, 0.90, 0),     # drift
     (15.7, 1800, 2600, 0.55, 0),    # L4 glide (tag 5 faded 15.58)
     (17.12, 2700, 3109, 0.88, 0),   # paris_champs punch ("Tour")
     (17.8, 2700, 3109, 0.89, 0),    # hold
     (18.6, 2700, 3100, 0.90, 0),    # drift
     (19.28, 900, 3909, 0.88, 0),    # lemond punch ("Greg")
     (19.9, 900, 3909, 0.89, 0),     # hold (L4 ends 19.90)
     (20.29, 2700, 3909, 0.88, 0),   # yellow_paris punch ("Seven")
     (21.0, 2700, 3909, 0.89, 0),    # hold (1999 card 21.78-23.30)
     (21.8, 2700, 3900, 0.90, 0),    # drift (2005 card 23.38-25.88)
     (24.06, 2700, 4709, 0.88, 0),   # madone punch ("record")
     (24.7, 2700, 4709, 0.89, 0),    # hold
     (26.0, 2700, 4690, 0.90, 0),    # drift (no cluster at 25.58 — tag 9 alive)
     (27.52, 900, 4709, 0.88, 0),    # freiburg punch ("using")
     (28.2, 900, 4709, 0.89, 0),     # hold
     (29.0, 900, 4700, 0.90, 0),     # drift
     (30.5, 900, 4690, 0.91, 0),     # drift 2 ("most sophisticated" 30.81)
     (31.7, 1812, 4200, 0.44, 0),    # L6 cluster Rows B-E (tags 9/10 faded)
     (33.79, 1812, 4900, 0.44, 0),   # L7 cluster Rows C-F (2012 card 33.89-36.39)
     (35.5, 1812, 5000, 0.44, 0),    # drift
     (36.80, 900, 5509, 0.88, 0),    # yellow_jersey punch ("banned")
     (37.4, 900, 5509, 0.89, 0),     # hold (STRIPPED stamp 37.71)
     (38.5, 900, 5500, 0.90, 0),     # drift
     (40.45, 1800, 6309, 0.88, 0),   # medal punch ("medal")
     (41.1, 1800, 6309, 0.89, 0),    # hold (L7 ends 40.51)
     (41.66, 1800, 5200, 0.55, 0),   # L8 glide up (2013 card 41.66-44.16)
     (43.72, 2700, 5509, 0.88, 0),   # armstrong_2010 punch ("Oprah")
     (44.4, 2700, 5509, 0.89, 0),    # hold (CONFESSED stamp 45.40)
     (45.5, 2700, 5500, 0.90, 0),    # drift
     (47.0, 2700, 5490, 0.91, 0),    # drift 2
     (48.5, 2700, 5480, 0.92, 0),    # drift 3
     (50.0, 2700, 5470, 0.93, 0),    # drift 4
     (50.98, 900, 6309, 0.88, 0),    # paris_2010 punch ("Seven" L9)
     (51.6, 900, 6309, 0.89, 0),     # hold
     (53.8, 900, 6309, 0.91, 0),     # hold paris_2010 through the CTA start (caption 66 ends 53.76)
     (56.5, 1800, 3200, 0.30, 0),    # pull-back lands on the full board
     (57.8, 1800, 3200, 0.30, 0),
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
# Tags: every t0 is an exact word start in voice/words.json. All tags
# use slot "below1". The 1990 Worlds photo is young Armstrong (1990, NOT
# 1993) — tagged "THE YOUNG CYCLIST" with no year claim; the 1993 year
# card carries the championship year.
TAGS = [
        ("armstrong_2009", "SEVEN TOUR WINS", 0.0, "below1", 0),
        ("armstrong_tdu2009", "LANCE ARMSTRONG", 3.19, "below1", 0),
        ("texas_map", "BORN IN TEXAS \u00b7 1971", 4.53, "below1", 0),
        ("armstrong_1990", "THE YOUNG CYCLIST", 6.63, "below1", 0),
        ("wristband", "CANCER \u00b7 OCTOBER 1996", 11.58, "below1", 0),
        ("paris_champs", "TOUR DE FRANCE \u00b7 1999", 17.12, "below1", 0),
        ("lemond", "FIRST AMERICAN SINCE LEMOND", 19.28, "below1", 0),
        ("yellow_paris", "SEVEN IN A ROW \u00b7 1999-2005", 20.29, "below1", 0),
        ("madone", "A RECORD NEVER MATCHED", 24.06, "below1", 0),
        ("freiburg_2000", "USADA \u00b7 EPO \u00b7 BLOOD DOPING", 27.52, "below1", 0),
        ("yellow_jersey_2005", "BANNED FOR LIFE \u00b7 2012", 36.80, "below1", 0),
        ("medal_2000", "OLYMPIC BRONZE \u00b7 SYDNEY 2000", 40.12, "below1", 0),
        ("armstrong_2010", "OPRAH \u00b7 JANUARY 2013", 43.72, "below1", 0),
        ("paris_2010", "SEVEN TOURS \u00b7 SEVEN LIES", 50.98, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1250, x 300-3300);
# hub-and-spoke straight ropes from the armstrong_2009 hub to every photo
# — the rail is the spoke distributor (2009 -> rail spoke, rail -> Row A,
# chains down each column, one cross-link at Row A, 2009 -> tdu opening
# rope, paris_2010 -> medal_2000 at Row F).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its photo's narration beat. Default
# t0 = the later of the two photos it joins; the four ropes into a punch-in
# photo draw at the START of the camera move toward it instead, so red is
# already on screen when the camera arrives (gate (l)). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1250), (3300, 1250), 0.0, 1.2),      # rail
    ((1514, 800), (2136, 800), 0.0, 1.2),       # armstrong_2009 -> armstrong_tdu2009
    ((1200, 1216), (1200, 1250), 0.0, 1.2),     # armstrong_2009 -> rail
    ((900, 1250), (900, 1612), 4.53, 1.2),      # rail -> texas_map
    ((2700, 1250), (2700, 1686), 6.63, 1.2),    # rail -> armstrong_1990
    ((900, 2188), (900, 2515), 11.58, 1.2),     # texas_map -> wristband
    ((2700, 2114), (2700, 2311), 17.12, 1.2),   # armstrong_1990 -> paris_champs
    ((900, 2885), (900, 3294), 19.28, 1.2),     # wristband -> lemond
    ((2700, 3089), (2700, 3276), 20.29, 1.2),   # paris_champs -> yellow_paris
    ((900, 3706), (900, 4091), 25.81, 1.2),     # lemond -> freiburg_2000 (anti-doping)
    ((2700, 3724), (2700, 4061), 24.06, 1.2),   # yellow_paris -> madone
    ((900, 4509), (900, 4781), 35.62, 1.2),     # freiburg_2000 -> yellow_jersey_2005 (the charges)
    ((2700, 4539), (2700, 4672), 43.72, 1.2),   # madone -> armstrong_2010 (2010 punch)
    ((900, 5419), (900, 5510), 50.98, 1.2),     # yellow_jersey_2005 -> paris_2010
    ((1164, 5900), (1536, 5900), 38.39, 1.2),    # paris_2010 -> medal_2000 (seven)
    ((1214, 1900), (2386, 1900), 6.63, 1.2),    # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: one per named photo, each draws on its narration beat
# (t0 = the naming word start).
ELLS = [
    ((1200, 800), 280, 360, 2.04, 0.5),    # armstrong_2009 (the lie)
    ((2400, 800), 220, 320, 3.19, 0.5),    # armstrong_tdu2009 (Lance)
    ((900, 1900), 280, 260, 4.53, 0.5),    # texas_map (Texas)
    ((2700, 1900), 280, 200, 6.95, 0.5),   # armstrong_1990 (champion)
    ((900, 2700), 280, 180, 11.58, 0.5),   # wristband (cancer)
    ((2700, 2700), 220, 340, 17.12, 0.5),  # paris_champs (Tour win)
    ((900, 3500), 280, 200, 19.28, 0.5),   # lemond (Greg)
    ((2700, 3500), 300, 220, 20.29, 0.5),  # yellow_paris (seven in a row)
    ((2700, 4300), 280, 220, 24.06, 0.5),  # madone (record)
    ((900, 4300), 280, 200, 27.81, 0.5),   # freiburg_2000 (banned drugs)
    ((900, 5100), 260, 290, 37.71, 0.5),   # yellow_jersey_2005 (stripped)
    ((1800, 5900), 220, 300, 40.12, 0.5),  # medal_2000 (medal)
    ((2700, 5100), 220, 380, 45.40, 0.5),  # armstrong_2010 (admitted)
    ((900, 5900), 220, 340, 50.98, 0.5),   # paris_2010 (seven Tours)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1870" at L6 (spoken "eighteen" 27.55), "1180 BC" at L8
# (spoken "eleven" 41.74). ~2.5s each. "Eighth century" (L3) is a CENTURY,
# not a year — no year card; the era lives in the HOMER tag instead.
YEAR_CARDS = [(5.05, 7.50, "1971"), (7.52, 9.35, "1993"), (9.39, 11.89, "1996"), (16.03, 18.53, "1999"), (21.78, 23.30, "1999"), (23.38, 25.88, "2005"), (33.89, 36.39, "2012"), (41.66, 44.16, "2013")]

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
    # Papers: P0 in the hub->Row A gap (x=1800 middle column); P1 USADA in
    # the Row C/D gap; P2 TV/Oprah in Row F right (no x-overlap with the
    # medal photo at (1800,5900) or paris_2010 at (900,5900)).
    add(make_paper([('SEVEN WINS', 36), ('SEVEN LIES', 36)], 400, 200), 3000, 1420, 0, 0.0, "make_paper", 400, 200)
    add(make_paper([('USADA', 36), ('REASONED DECISION', 36), ('10 OCT 2012', 36)], 500, 260), 600, 3890, 0, 25.58, "make_paper", 500, 260)
    add(make_paper([('ON TELEVISION', 36), ('WITH OPRAH WINFREY', 36)], 500, 300), 2700, 5900, 0, 40.84, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["armstrong_2009"], 600), 1200, 800, -2, 0.0, "make_card", 600, PHOTO["armstrong_2009"]["h"])
    add(make_card(IMG["armstrong_tdu2009"], 500), 2400, 800, 2, 2.90, "make_card", 500, PHOTO["armstrong_tdu2009"]["h"])
    add(make_card(IMG["texas_map"], 600), 900, 1900, 2, 2.90, "make_card", 600, PHOTO["texas_map"]["h"])
    add(make_card(IMG["armstrong_1990"], 600), 2700, 1900, -2, 2.90, "make_card", 600, PHOTO["armstrong_1990"]["h"])
    add(make_card(IMG["wristband"], 600), 900, 2700, -2, 8.87, "make_card", 600, PHOTO["wristband"]["h"])
    add(make_card(IMG["paris_champs"], 500), 2700, 2700, 2, 14.25, "make_card", 500, PHOTO["paris_champs"]["h"])
    add(make_card(IMG["lemond"], 600), 900, 3500, 2, 14.25, "make_card", 600, PHOTO["lemond"]["h"])
    add(make_card(IMG["yellow_paris"], 650), 2700, 3500, -2, 20.29, "make_card", 650, PHOTO["yellow_paris"]["h"])
    add(make_card(IMG["madone"], 600), 2700, 4300, 2, 20.29, "make_card", 600, PHOTO["madone"]["h"])
    add(make_card(IMG["freiburg_2000"], 600), 900, 4300, -2, 25.58, "make_card", 600, PHOTO["freiburg_2000"]["h"])
    add(make_card(IMG["yellow_jersey_2005"], 550), 900, 5100, 2, 33.79, "make_card", 550, PHOTO["yellow_jersey_2005"]["h"])
    add(make_card(IMG["armstrong_2010"], 500), 2700, 5100, -2, 40.84, "make_card", 500, PHOTO["armstrong_2010"]["h"])
    add(make_card(IMG["medal_2000"], 500), 1800, 5900, 2, 33.79, "make_card", 500, PHOTO["medal_2000"]["h"])
    add(make_card(IMG["paris_2010"], 500), 900, 5900, -2, 50.98, "make_card", 500, PHOTO["paris_2010"]["h"])
    # Two verdict stamps, both on photos, never bodies. All persist.
    # STRIPPED on the signed 2005 yellow jersey (seven titles stripped);
    # CONFESSED on the 2010 portrait (the Oprah admission).
    return [(make_stamp("STRIPPED"), (900, 5100), -12, 37.71, None),
            (make_stamp("CONFESSED"), (2700, 5100), -12, 45.40, None)]

SHAKE_TIMES = (37.71, 45.40)  # stamp slams: STRIPPED (jersey) + CONFESSED (2010 portrait); shake 0.35 s, RGB split 0.2 s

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
