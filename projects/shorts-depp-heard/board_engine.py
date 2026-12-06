"""Depp v Heard — SHORT (vertical 9:16, #18 in the doc-shorts rollout).

Forked from the Lincoln vertical short engine
(projects/shorts-lincoln/board_engine.py), the proven template. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, VERDICT stamps, YEAR_CARDs, CTA end card.
NO warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/depp-heard-s1/
(BEAT-NOTES.md + STATE.md, 2026-12-06). Voice 53.79s (reused, not
re-recorded), film DUR 55.79s = 1,674 frames. 14 photos, each once, all
Wikimedia Commons, licence-checked per file; virginia_map.png (public-domain
VA locator map) is BOTH the feathered background map and a Row C card.
Three YEAR_CARDs (2015 at L2, 2018 at L3, 2022 at L5), two stamps
(VERDICT — DEPP on the $10.35M card, HEARD — $2M on the counterclaim
card). NO KILLED stamp — nobody died in this story. NO trial footage —
televised trial footage is not free to use. Hook: "ten million" lands
2.43-3.02s (figure inside 3s; full sentence ends 3.57s) — original voice
kept, per coordinator task (reword would need a re-record; Lincoln pilot
precedent: hook word at 3.34s, format approved).

ADAPTATION NOTES (machinery kept from the Lincoln engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch.
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts; camera punch keys land ON the trigger word.
 5. Tags: anchor = photo centre; tag box computed from CURRENT camera.
    Type at 22 chars/s, fade at t0+3.5. Font Courier Prime Bold 38.
 6. Ropes: horizontal red rail under the hub row (y=1400) + vertical chains
    down each column + one cross-link at Row A. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600, z chosen so wworld*z >= 432px.
    Cluster holds z=0.43, cx=1800. Full-board reveal z=0.30.
 8. YEAR_CARD: screen overlay, big bold serif + red underline.
    CTA_T = DUR - 4.0. CTA title "DEPP v HEARD".
 9. Stamps: VERDICT stamps on DOCUMENT cards (the $ figures), never bodies.
    Each stamp's t0 is in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build: word-timed text, on-screen photo credits,
Bebas/Inter on screen, globes, blue-green maps, colour or sepia photos,
music beds, any trial video, any courtroom evidence/injury photograph,
any sexual detail, any AP/Reuters/AFP wire photo or trial still.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    depp_2020="depp_2020.jpg", heard_2018="heard_2018.jpg",
    fairfax_court="fairfax_court.jpg", kate_moss="kate_moss.jpg",
    royal_courts="royal_courts.jpg", washpost="washpost.jpg",
    virginia_map="virginia_map.png", depp_2019="depp_2019.jpg",
    heard_aquaman="heard_aquaman.jpg", strand="strand.jpg",
    depp_cannes="depp_cannes.jpg", fairfax_old="fairfax_old.jpg",
    heard_2018b="heard_2018b.jpg", blackmass="blackmass.jpg").items()}
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 55.79  # 1,674 frames; voice 53.79 + 2.0 tail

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
CTA_TITLE = "DEPP v HEARD"   # red serif title
CTA_SUB1 = "ONE ARTICLE · TWO TRIALS · $10.35M"  # mono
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
# Layout: hub row y~800 — depp_2020 (700w) at (1200,800), heard_2018
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# virginia_map is BOTH the background (build_bg) AND a Row C card — it IS in LAYOUT
# (the audit's rope-connectivity hub is Depp, not the map). World heights h
# are measured from the real (cropped where CROPS applies) image aspect.
LAYOUT = [
    ("depp_2020", 1200, 800, 700), ("heard_2018", 2400, 800, 600),
    ("fairfax_court", 900, 1900, 600), ("strand", 2700, 1900, 500),
    ("royal_courts", 900, 2700, 600), ("washpost", 2700, 2700, 600),
    ("virginia_map", 900, 3500, 600), ("depp_2019", 2700, 3500, 500),
    ("kate_moss", 900, 4300, 500), ("heard_aquaman", 2700, 4300, 500),
    ("depp_cannes", 900, 5100, 500), ("fairfax_old", 2700, 5100, 600),
    ("heard_2018b", 900, 5900, 650), ("blackmass", 2700, 5900, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: virginia_map.png (2000x868, aspect 2.304) feathered behind the
# top area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 694.
# Board px, NOT R-multiplied: a map of world width 1600 occupies 1600
# board px. Covers x 1000-2600, y 235-929 (centre (1800, 582)) — behind the
# Depp+Heard hub row, ending above Row A.
MAP_KEY = "virginia_map"
MAP_CX, MAP_CY = 1800, 582
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 694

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
    # Map hub background (virginia_map, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.43, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the Depp+Heard top row + hook z~0.55; glide down;
# punch-in z 0.85-1.0 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.43 for both columns to fit fully in frame at 1080 wide —
# the brief's 0.5-0.6 applies to single-column holds); pull-back to full
# board z=0.30 completes at 55.79 (CTA text appears at CTA_T over the settling
# board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: no re-punch of a photo already punched at its first
# naming (a whip back to the hub row mid-line would break the glide).
# L9 punches blackmass (48.36) then heard_2018b (50.12), then the Row E/F
# cluster holds through the last caption before the pull-back.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: Depp+Heard hub row + hook
     (1.86, 2400, 1224, 0.85, 0),    # heard punch (Amber)
     (2.6, 2400, 1224, 0.86, 0),     # heard hold
     (3.98, 1200, 1224, 0.85, 0),    # depp punch (Johnny)
     (4.6, 1200, 1224, 0.86, 0),     # depp hold
     (5.14, 1200, 1224, 0.87, 0),    # depp hold (through caption 5, ends 5.14)
     (5.78, 1200, 1224, 0.87, 0),    # depp hold (through caption 6, ends 5.78)
     (6.66, 1200, 1224, 0.88, 0),    # depp drift (through caption 7, ends 6.69)
     (8.33, 1200, 1224, 0.88, 0),    # depp hold (through caption 9, ends 8.33; fairfax 522px wide here so punch (n) passes; z capped so fairfax x0 >= -2)
     (8.51, 900, 2309, 0.88, 0),     # fairfax punch — 0.18s whip in the 8.33-8.51 caption gap
     (9.0, 900, 2309, 0.89, 0),      # fairfax hold
     (10.46, 900, 2309, 0.89, 0),    # fairfax hold (through caption 12, ends 10.46)
     (11.01, 2700, 3109, 0.88, 0),   # washpost punch — 0.55s glide in the 10.46-11.01 caption gap
     (12.86, 2700, 3109, 0.88, 0),   # washpost punch (Washington)
     (13.5, 2700, 3109, 0.89, 0),    # washpost hold
     (16.25, 2700, 3909, 0.88, 0),   # depp_2019 punch (Depp sued)
     (16.9, 2700, 3909, 0.89, 0),    # depp_2019 hold
     (19.32, 2700, 3909, 0.90, 0),   # depp_2019 hold (through caption 23, ends 19.32)
     (19.40, 900, 3109, 0.88, 0),    # royal_courts punch (London) — 0.4s whip, a hard cut on the word
     (20.0, 900, 3109, 0.89, 0),     # royal hold
     (21.0, 1800, 3400, 0.43, 0),    # Rows A/B/C cluster (Strand visible; hub row fully above frame)
     (23.32, 900, 3909, 0.88, 0),    # virginia_map punch (Virginia)
     (24.0, 900, 3909, 0.89, 0),     # virginia hold
     (25.0, 900, 3909, 0.90, 0),     # virginia hold (six weeks beat; YEAR 2022 at 25.83; kate 445px wide below)
     (27.09, 900, 3909, 0.91, 0),    # virginia drift (Kate Moss beat — kate punch (n) passes: 455px, fully in frame)
     (29.0, 900, 3909, 0.92, 0),     # virginia drift (stairs beat)
     (30.24, 900, 3909, 0.93, 0),    # virginia drift (through caption 38, ends 30.24)
     (30.74, 1800, 4200, 0.43, 0),   # Row C/D cluster (L6 start) — 0.5s whip
     (31.28, 1800, 4200, 0.44, 0),   # L6 drift (verdict date: 1 June)
     (33.72, 900, 5500, 0.90, 0),    # depp_cannes punch (Depp, verdict)
     (34.4, 900, 5500, 0.91, 0),     # cannes hold
     (35.36, 1800, 4200, 0.43, 0),   # back to cluster for $10.35M paper
     (38.26, 1800, 5000, 0.43, 0),   # Rows D/E/F cluster (L7 start)
     (39.44, 2700, 4700, 0.90, 0),   # heard_aquaman punch (Heard, counterclaim) — Row D right
     (40.1, 2700, 4700, 0.91, 0),    # aquaman hold
     (41.44, 1800, 5000, 0.43, 0),   # back to cluster for $2M paper
     (43.43, 1800, 5400, 0.43, 0),   # Row E/F cluster (L8 start)
     (45.0, 2700, 5500, 0.90, 0),    # fairfax_old punch (settled)
     (45.6, 2700, 5500, 0.91, 0),    # fairfax_old hold
     (46.5, 2700, 5500, 0.92, 0),    # fairfax_old drift (December / $1M)
     (48.36, 2700, 6291, 0.92, 0),   # blackmass punch (marriage)
     (49.0, 2700, 6291, 0.93, 0),    # blackmass hold
     (49.5, 900, 6324, 0.85, 0),     # heard_2018b punch (article) — 0.5s glide so red is visible at 49.5
     (50.8, 900, 6324, 0.86, 0),     # heard_2018b hold
     (51.5, 1800, 5800, 0.43, 0),    # Row E/F cluster (CTA approaching)
     (53.79, 1800, 5800, 0.43, 0),   # hold cluster through last caption
     (55.79, 1800, 3200, 0.30, 0),   # slow pull-back to full board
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
# Tags (brief): every t0 is an exact word start in voice/words.json.
# Tag 2 dx=+150 and tag 7 dx=-100 keep the tag in frame while the camera
# glides (tag box is full-width from t0, centred on the anchor photo).
# Tags: every t0 is an exact word start in voice/words.json.
# Tag 2 dx=-80 keeps the hook tag in frame while the camera glides to the
# heard punch; every other tag is centred on its photo at its punch key.
TAGS = [
        ("heard_2018", "ONE ARTICLE — NO NAME", 0.0, "below1", -80),
        ("depp_2020", "MARRIED 2015", 3.98, "below1", 0),
        ("washpost", "THE OP-ED — DEC 2018", 12.86, "below1", 0),
        ("royal_courts", "LONDON — SUBSTANTIALLY TRUE", 19.40, "below1", 0),
        ("virginia_map", "FAIRFAX, VIRGINIA — SIX WEEKS", 23.32, "below1", 0),
        ("depp_cannes", "1 JUNE 2022 — $10.35M", 33.72, "below1", 0),
        ("heard_aquaman", "COUNTERCLAIM — $2M", 39.44, "below1", 0),
        ("fairfax_old", "SETTLED — $1M", 45.0, "below1", 0),
        ("blackmass", "TWO TRIALS — ONE ARTICLE", 48.36, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1400, x 300-3300);
# hub-and-spoke straight ropes from the Depp hub to every photo — the rail
# is the spoke distributor (Depp -> rail spoke, rail -> Row A, chains down
# each column, one cross-link at Row A, Depp -> Heard opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1400), (3300, 1400), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # depp -> heard (the couple)
    ((1200, 1339), (1200, 1400), 0.0, 1.2),     # depp -> rail
    ((2400, 1264), (2400, 1400), 0.0, 1.2),     # heard -> rail
    ((900, 1400), (900, 1661), 3.98, 1.2),      # rail -> fairfax_court
    ((2700, 1400), (2700, 1511), 18.46, 1.2),   # rail -> strand
    ((900, 2139), (900, 2486), 18.46, 1.2),     # fairfax -> royal_courts
    ((900, 2914), (900, 3356), 20.85, 1.2),     # royal -> virginia_map (draws on 'wife', L4)
    ((900, 3644), (900, 3911), 23.22, 1.2),     # virginia -> kate_moss
    ((900, 4689), (900, 4910), 30.74, 1.2),     # kate_moss -> depp_cannes (draws at L6 start)
    ((900, 5289), (900, 5669), 48.31, 1.2),     # depp_cannes -> heard_2018b
    ((2700, 2289), (2700, 2461), 18.46, 1.2),   # strand -> washpost
    ((2700, 2939), (2700, 3132), 9.14, 1.2),    # washpost -> depp_2019 (draws on 'abuse', for red at 10.5/11.0)
    ((2700, 3868), (2700, 3911), 38.26, 1.2),   # depp_2019 -> heard_aquaman
    ((2700, 4689), (2700, 4861), 43.43, 1.2),   # heard_aquaman -> fairfax_old
    ((2700, 5339), (2700, 5705), 43.43, 1.2),   # fairfax_old -> blackmass (draws at L8 start)
    ((1214, 1900), (2436, 1900), 23.22, 1.2),   # cross-link Row A (fairfax -> strand)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: heard_2018, depp_2020, washpost, depp_cannes, fairfax_old.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((2400, 800), 260, 380, 1.86, 0.5),    # heard_2018 (Amber)
    ((1200, 800), 300, 420, 3.98, 0.5),    # depp_2020 (Johnny)
    ((2700, 2700), 260, 200, 12.86, 0.5),  # washpost (the op-ed)
    ((900, 5100), 220, 180, 33.72, 0.5),   # depp_cannes (verdict for Depp)
    ((2700, 5100), 260, 200, 45.0, 0.5),   # fairfax_old (settlement)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "2015" at L2 (spoken "twenty" 5.54), "2018" at L3
# (spoken "twenty" 11.48), "2022" at L5 (spoken "twenty" 25.83). ~2.5s each.
YEAR_CARDS = [(5.54, 8.04, "2015"), (11.48, 13.98, "2018"), (25.83, 28.33, "2022")]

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
    # Papers at their line starts (middle column x=1800 — clear of both photo
    # columns; P1/P2 500 wide, P3 900 wide fits the middle gap 1350-2250).
    add(make_paper([('MARRIED', 36), ('FEB 2015', 36)], 500, 200), 1800, 1750, 0, 3.98, "make_paper", 500, 200)
    add(make_paper([('THE OP-ED', 36), ('18 DEC 2018', 36)], 500, 260), 1800, 3220, 0, 11.01, "make_paper", 500, 260)
    add(make_paper([('FAIRFAX', 36), ('11 APR - 1 JUN 2022', 36)], 900, 260), 1800, 4300, 0, 23.22, "make_paper", 900, 260)
    add(make_paper([('$10.35M', 36), ('1 JUNE 2022', 36)], 500, 220), 1800, 3550, 0, 35.36, "make_paper", 500, 220)
    add(make_paper([('$2M', 36), ('COUNTERCLAIM', 36)], 500, 220), 1800, 4700, 0, 41.44, "make_paper", 500, 220)
    add(make_paper([('SETTLED', 36), ('$1M - DEC 2022', 36)], 500, 300), 1800, 5900, 0, 45.0, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["depp_2020"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["depp_2020"]["h"])
    add(make_card(IMG["heard_2018"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["heard_2018"]["h"])
    add(make_card(IMG["fairfax_court"], 600), 900, 1900, 2, 3.98, "make_card", 600, PHOTO["fairfax_court"]["h"])
    add(make_card(IMG["kate_moss"], 500), 900, 4300, 2, 23.22, "make_card", 500, PHOTO["kate_moss"]["h"])
    add(make_card(IMG["royal_courts"], 600), 900, 2700, 2, 18.46, "make_card", 600, PHOTO["royal_courts"]["h"])
    add(make_card(IMG["washpost"], 600), 2700, 2700, -2, 9.14, "make_card", 600, PHOTO["washpost"]["h"])
    add(make_card(IMG["virginia_map"], 600), 900, 3500, 2, 23.22, "make_card", 600, PHOTO["virginia_map"]["h"])
    add(make_card(IMG["depp_2019"], 500), 2700, 3500, -2, 9.14, "make_card", 500, PHOTO["depp_2019"]["h"])
    add(make_card(IMG["heard_aquaman"], 500), 2700, 4300, -2, 38.26, "make_card", 500, PHOTO["heard_aquaman"]["h"])
    add(make_card(IMG["strand"], 500), 2700, 1900, -2, 18.46, "make_card", 500, PHOTO["strand"]["h"])
    add(make_card(IMG["depp_cannes"], 500), 900, 5100, 2, 30.74, "make_card", 500, PHOTO["depp_cannes"]["h"])
    add(make_card(IMG["fairfax_old"], 600), 2700, 5100, -2, 43.43, "make_card", 600, PHOTO["fairfax_old"]["h"])
    add(make_card(IMG["heard_2018b"], 650), 900, 5900, 2, 48.31, "make_card", 650, PHOTO["heard_2018b"]["h"])
    add(make_card(IMG["blackmass"], 500), 2700, 5900, -2, 48.31, "make_card", 500, PHOTO["blackmass"]["h"])
    # Two VERDICT stamps, both on DOCUMENT cards (the $ figures), never bodies.
    return [(make_stamp("VERDICT — DEPP"), (1800, 3550), -12, 35.36, None),    # $10.35M verdict card
            (make_stamp("HEARD — $2M"), (1800, 4700), -12, 41.44, None)]     # $2M counterclaim card

SHAKE_TIMES = (35.36, 41.44)  # stamp slams: VERDICT (awarded) + HEARD $2M (gave); shake 0.35 s, RGB split 0.2 s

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
