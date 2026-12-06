"""Adam Neumann / WeWork — SHORT (vertical 9:16). Third doc short after the
Lincoln pilot (format approved by the user 2026-12-06) and Thermopylae.

Forked from projects/shorts-thermopylae/board_engine.py (the topic-agnostic
template). ONE continuous camera over one 3600x6400 board world (9:16
exactly — compact, no strips), typewriter tags, red rope network, WITHDRAWN
stamp, YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/adam-neumann-s1/
BEAT-NOTES.md (2026-12-06). Voice 54.89s, film DUR 56.9s = 1,707 frames.
15 photos, each once; the WeWork logo (wework_logo.png) is the board anchor
card at the top — NO map card in this story (the Neumann long has none).
TWO distinct years: 2011 (L5) + 2019 (L6, L7) — three YEAR_CARDs (2019
spoken twice). ONE stamp: WITHDRAWN on empty_office2, the PLACE photo of
the aftermath — never a body. NO KILLED stamps (no deaths in this story).
No McKelvey portrait exists in the v3 assets — the L4 beat uses an office
photo (wework_office2) + the MIGUEL MCKELVEY name tag. The S-1 is a paper
document card (no document stem in the assets). The $47bn valuation, $4.4bn
SoftBank investment, S-1 figures and the 47-day collapse are all documented
(S-1 / SoftBank announcements / Bloomberg). NOT used: the 12-minute Son
meeting (disputed, accounts differ), the $1.7bn exit package, the $700m
(REPORTED). Only the documented $5.9m trademark sale is used.

ADAPTATION NOTES (machinery kept from the Thermopylae template):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has no map (MAP_KEY is None).
    The logo PNG carries dark glyphs on transparency — make_card composites
    RGBA images onto cream before grayscaling so the glyphs stay visible.
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above, photo screen half-height
    + 20/80px). Type at 22 chars/s, fade at t0+3.5. Font Courier Prime Bold
    38. A tag box counts only when ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A/B/E. Every rope draws progressively
    on its photo's beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). 600w photos punch at z=0.85 (510px);
    the 700w stage punches at z=0.65 (455px); the 450w tall techcrunch
    portrait punches at z=0.98 (441px). Cluster holds: z~0.43, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
    Punch z=0.85 (not 0.75): at z=0.75 the photo directly above a punch
    has its centre exactly at screen y=0 and counts as "in composition"
    while clipped; at z=0.85 its centre is at y=-80, off-frame, exempt.
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: WITHDRAWN on a PLACE photo only, never a body. Its t0 must
    also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any portrait of McKelvey (none exists), any KILLED
stamp (no deaths), any army number, any disputed claim (12-minute meeting,
$1.7bn exit, $700m). Tags type at 22 chars/s. No child, no blood close-up,
no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    neumann_stage="neumann_stage.jpg", wework_midtown="wework_midtown.jpg",
    wework_logo="wework_logo.png", kibbutz="kibbutz.jpg",
    telaviv="telaviv.jpg", wework_office2="wework_office2.jpg",
    brooklyn_bridge="brooklyn_bridge.jpg", soho="soho.jpg",
    neumann_techcrunch="neumann_techcrunch.jpg", son="son.jpg",
    softbank_hq="softbank_hq.jpg", neumann_tc3="neumann_tc3.jpg",
    empty_office="empty_office.jpg", empty_office2="empty_office2.jpg",
    neumann_tc5="neumann_tc5.jpg").items()}
# No crops: no photo in this set carries unwanted modern content at its
# edges. PHOTO heights below are measured from the real image aspect.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 56.9  # 1,707 frames; voice 54.89 + 2.01 tail (film 56.9s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (52.9-56.9)
CTA_TITLE = "ADAM NEUMANN"   # red serif title
CTA_SUB1 = "THE $47 BILLION DREAM THAT COLLAPSED"  # mono
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). NO map in this story —
# MAP_KEY is None and the WeWork logo card is the board anchor.
# Layout: logo strip (800w) at (1350,450); hub row y~900 — neumann_stage
# (700w) at (1200,900), wework_midtown (600w) at (2400,900); two columns
# x=900 / x=2700, rows A-F y 1900-5950. P1 paper sits at (1200,1550) — under
# the stage photo, clear of the kibbutz row (y>=1685) and of the midtown
# punch framing (fully off-frame there).
LAYOUT = [
    ("wework_logo", 1350, 450, 800),
    ("neumann_stage", 1200, 900, 700), ("wework_midtown", 2400, 900, 600),
    ("kibbutz", 900, 1900, 600), ("telaviv", 2700, 1900, 600),
    ("wework_office2", 900, 2700, 600), ("brooklyn_bridge", 2700, 2700, 600),
    ("soho", 900, 3550, 600), ("neumann_techcrunch", 2700, 3550, 450),
    ("son", 900, 4350, 600), ("softbank_hq", 2700, 4350, 600),
    ("neumann_tc3", 900, 5150, 600), ("empty_office", 2700, 5150, 600),
    ("empty_office2", 900, 5950, 600), ("neumann_tc5", 2700, 5950, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No map in this story (the Neumann long has no map card). MAP_KEY None
# means build_bg is a plain board and the audit's map_box returns None.
MAP_KEY = None
MAP_CX, MAP_CY = 1800, 1062
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1050, 150, 1500, 1825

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
    # Map hub background — skipped entirely when MAP_KEY is None (this
    # story has no map; the WeWork logo card is the board anchor).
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
# ~0 channel spread outside red-mark pixels. RGBA sources (the logo PNG:
# dark glyphs on transparency) are composited onto cream first, so the
# glyphs stay visible instead of drowning in a black box.
def make_card(path, wworld, border=14, crop=None):
    im = Image.open(path)
    if crop: im = im.crop(crop)
    if im.mode == "RGBA":
        bg = Image.new("RGB", im.size, (234, 227, 210))
        bg.paste(im, mask=im.split()[3])
        im = bg
    else:
        im = im.convert("RGB")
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
# while the camera is still on the photo. Cluster holds z=0.43, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Punch cy = cy_photo + 360/z (photo centre lands at screen y=600).
# 600w photos punch at z=0.85 (510px); stage 700w at z=0.65 (455px);
# techcrunch 450w tall portrait at z=0.98 (441px).
# Deliberate skips: L1 "Ford" (4.4) / "American Airlines" (5.35) are NOT
# re-punched — the midtown punch at "forty-seven" (2.29) is the L1 image;
# L3 "Israel" (15.54) is NOT re-punched — telaviv was shown in the Row A
# cluster at 14.25 and kibbutz punched at 15.01; L5 "Neumann" (25.03) IS
# punched (techcrunch, 0.99s after the soho punch — a fast whip, accepted);
# L6 "twenty nineteen" (32.51) is a year card over the cluster, not a
# punch; L8 "Neumann" (45.35) IS punched (tc5); L9 "eight billion" (52.2)
# is NOT re-punched — empty_office2 punched at "withdrawn" (50.53).
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (1.5, 1800, 900, 0.55, 0),      # hold the hub row (hook photo + tag settle)
     (2.29, 2400, 1324, 0.85, 0),    # wework_midtown punch (forty-seven)
     (3.0, 2400, 1324, 0.86, 0),     # midtown hold
     (4.5, 1800, 1000, 0.55, 0),     # pull back (more than Ford...)
     (6.74, 1800, 1050, 0.56, 0),    # drift (forty-seven days)
     (10.15, 1200, 1454, 0.65, 0),   # neumann_stage punch (Adam)
     (10.9, 1200, 1454, 0.66, 0),    # stage hold
     (12.02, 1800, 1100, 0.55, 0),   # pull back (forty-seven billion dream)
     (14.25, 1800, 1900, 0.44, 0),   # Row A cluster (L3 start)
     (15.01, 900, 2324, 0.85, 0),    # kibbutz punch (kibbutz)
     (17.2, 900, 2324, 0.86, 0),     # kibbutz hold (long: oval covers the 17.5 red check; fast whip to the punch)
     (17.65, 900, 3124, 0.85, 0),    # wework_office2 punch (Miguel)
     (18.4, 900, 3124, 0.86, 0),     # office2 hold
     (19.6, 2700, 3124, 0.85, 0),    # brooklyn_bridge punch (Brooklyn)
     (20.3, 2700, 3124, 0.86, 0),    # brooklyn hold
     (21.86, 1800, 3550, 0.44, 0),   # Row C cluster (L5 start)
     (24.04, 900, 3974, 0.85, 0),    # soho punch (SoHo)
     (25.03, 2700, 3917, 0.98, 0),   # neumann_techcrunch punch (Neumann)
     (25.7, 2700, 3917, 0.99, 0),    # techcrunch hold
     (27.0, 1800, 3900, 0.43, 0),    # Row C/D cluster drift
     (28.5, 1800, 3900, 0.43, 0),    # cluster hold (Row C rope covers the 29.0 red check)
     (29.43, 900, 4774, 0.85, 0),    # son punch (SoftBank)
     (30.2, 900, 4774, 0.86, 0),     # son hold
     (32.4, 1800, 4200, 0.43, 0),    # year-card cluster (2019 #1)
     (34.0, 1800, 4180, 0.44, 0),    # drift
     (34.93, 1800, 4600, 0.43, 0),   # L7 cluster Rows D/E (cy 4600: office2 fully in frame)
     (36.0, 1800, 4600, 0.43, 0),    # hold for year card 2019 #2
     (37.0, 1800, 4600, 0.43, 0),    # hold through the year card (then fast whip to the punch)
     (37.73, 900, 5574, 0.85, 0),    # neumann_tc3 punch (S-1)
     (38.4, 900, 5574, 0.86, 0),     # tc3 hold
     (39.5, 1800, 5300, 0.43, 0),    # L7/L8 cluster Rows E/F
     (42.57, 2700, 5574, 0.85, 0),   # empty_office punch (forty-seven owed)
     (44.5, 2700, 5574, 0.86, 0),    # empty hold (long: oval covers the 45.0 red check)
     (45.35, 2700, 6374, 0.85, 0),   # neumann_tc5 punch (Neumann)
     (46.1, 2700, 6374, 0.86, 0),    # tc5 hold
     (48.76, 1800, 5800, 0.43, 0),   # L9 cluster Rows E/F
     (50.53, 900, 6374, 0.85, 0),    # empty_office2 punch (withdrawn) + WITHDRAWN stamp
     (51.2, 900, 6374, 0.86, 0),     # empty2 hold
     (52.9, 1800, 5800, 0.43, 0),    # hold the cluster through CTA_T
     (55.0, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (56.9, 1800, 3200, 0.30, 0),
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
TAGS = [
        ("wework_midtown", "FORTY-SEVEN BILLION", 0.0, "below1", -60),
        ("neumann_stage", "ADAM NEUMANN", 10.15, "below1", 0),
        ("kibbutz", "KIBBUTZ", 15.01, "below1", 0),
        ("wework_office2", "MIGUEL MCKELVEY", 17.65, "below1", 0),
        ("brooklyn_bridge", "BROOKLYN", 19.6, "below1", 0),
        ("soho", "SOHO", 24.04, "below1", 0),
        ("son", "SOFTBANK", 29.43, "below1", 0),
        ("neumann_tc3", "THE S-1", 37.73, "below1", 0),
        ("empty_office", "$47 BILLION OWED", 42.57, "below1", 0),
        ("neumann_tc5", "THE WORD WE", 46.35, "below1", 0),
        ("empty_office2", "WITHDRAWN", 50.53, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row (y=1320)
# + vertical chains down each column (each photo linked to the one above
# it) + cross-links at Rows A/B/E. A rope's t0 is the later of the two
# photos it joins (line-start words where the photo appears).
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 900), (2086, 900), 0.0, 1.2),       # neumann_stage -> wework_midtown (hub row)
    ((1200, 1147), (1200, 1320), 0.0, 1.2),     # neumann_stage -> rail
    ((2400, 1083), (2400, 1320), 0.0, 1.2),     # wework_midtown -> rail
    ((1350, 549), (1350, 653), 0.0, 1.2),       # wework_logo -> neumann_stage
    ((900, 1320), (900, 1685), 14.25, 1.2),     # rail -> kibbutz
    ((2700, 1320), (2700, 1685), 14.25, 1.2),   # rail -> telaviv
    ((900, 2115), (900, 2386), 17.56, 1.2),     # kibbutz -> wework_office2
    ((2700, 2115), (2700, 2490), 17.56, 1.2),   # telaviv -> brooklyn_bridge
    ((900, 3014), (900, 3284), 21.86, 1.2),     # wework_office2 -> soho
    ((2700, 2910), (2700, 3212), 21.86, 1.2),   # brooklyn_bridge -> neumann_techcrunch
    ((900, 3816), (900, 4136), 29.18, 1.2),     # soho -> son
    ((2700, 3888), (2700, 4111), 29.18, 1.2),   # neumann_techcrunch -> softbank_hq
    ((900, 4564), (900, 4936), 34.93, 1.2),     # son -> neumann_tc3
    ((2700, 4589), (2700, 4911), 34.93, 1.2),   # softbank_hq -> empty_office
    ((900, 5364), (900, 5711), 48.76, 1.2),     # neumann_tc3 -> empty_office2
    ((2700, 5389), (2700, 5736), 48.76, 1.2),   # empty_office -> neumann_tc5
    ((1214, 3550), (2461, 3550), 21.86, 1.2),   # cross-link Row C (keeps red in frame on the soho->techcrunch whip)
    ((1214, 1900), (2386, 1900), 14.25, 1.2),   # cross-link Row A
    ((1214, 2700), (2386, 2700), 17.56, 1.2),   # cross-link Row B
    ((1214, 5150), (2386, 5150), 42.27, 1.2),   # cross-link Row E
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
ELLS = [
    ((1200, 900), 300, 250, 10.15, 0.5),   # neumann_stage (Adam)
    ((900, 1900), 280, 200, 15.01, 0.5),   # kibbutz (kibbutz)
    ((900, 4350), 280, 200, 29.43, 0.5),   # son (SoftBank)
    ((900, 5150), 280, 200, 37.73, 0.5),   # neumann_tc3 (S-1)
    ((2700, 5150), 280, 200, 42.57, 0.5),  # empty_office (forty-seven owed)
    ((2700, 5950), 280, 200, 45.35, 0.5),  # neumann_tc5 (Neumann)
    ((900, 5950), 280, 200, 50.53, 0.5),   # empty_office2 (withdrawn)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. TWO distinct years: 2011 spoken once (L5 "two" 21.96),
# 2019 spoken twice (L6 "twenty" 32.51, L7 "twenty" 36.12).
YEAR_CARDS = [(21.9, 23.4, "2011"), (32.4, 33.6, "2019"), (36.0, 37.0, "2019")]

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
    # Papers: middle column / left-middle, at their line starts.
    # P1 sits at x=1200 (under the stage photo) so it is fully off-frame
    # during the midtown punch and fully in frame during the kibbutz punch.
    add(make_paper([('$47 BILLION', 36)], 400, 200), 1200, 1550, 0, 0.0, "make_paper", 400, 200)
    add(make_paper([('S-1', 36), ('14 AUGUST 2019', 36)], 500, 220), 1800, 3050, 0, 34.93, "make_paper", 500, 220)
    add(make_paper([('$1.8 BILLION', 36), ('$1.6 LOST', 36)], 500, 220), 1800, 4750, 0, 39.5, "make_paper", 500, 220)
    add(make_paper([('$47BN OWED', 36), ('$4BN IN', 36),
                    ('$5.9M FOR WE', 36)],
                   900, 340), 1800, 6150, 0, 42.27, "make_paper", 900, 340)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["wework_logo"], 800), 1350, 450, 0, 0.0, "make_card", 800, PHOTO["wework_logo"]["h"])
    add(make_card(IMG["neumann_stage"], 700), 1200, 900, -2, 0.0, "make_card", 700, PHOTO["neumann_stage"]["h"])
    add(make_card(IMG["wework_midtown"], 600), 2400, 900, 2, 0.0, "make_card", 600, PHOTO["wework_midtown"]["h"])
    add(make_card(IMG["kibbutz"], 600), 900, 1900, 2, 14.25, "make_card", 600, PHOTO["kibbutz"]["h"])
    add(make_card(IMG["telaviv"], 600), 2700, 1900, -2, 14.25, "make_card", 600, PHOTO["telaviv"]["h"])
    add(make_card(IMG["wework_office2"], 600), 900, 2700, 2, 17.56, "make_card", 600, PHOTO["wework_office2"]["h"])
    add(make_card(IMG["brooklyn_bridge"], 600), 2700, 2700, -2, 17.56, "make_card", 600, PHOTO["brooklyn_bridge"]["h"])
    add(make_card(IMG["soho"], 600), 900, 3550, 2, 21.86, "make_card", 600, PHOTO["soho"]["h"])
    add(make_card(IMG["neumann_techcrunch"], 450), 2700, 3550, -2, 21.86, "make_card", 450, PHOTO["neumann_techcrunch"]["h"])
    add(make_card(IMG["son"], 600), 900, 4350, 2, 29.18, "make_card", 600, PHOTO["son"]["h"])
    add(make_card(IMG["softbank_hq"], 600), 2700, 4350, -2, 29.18, "make_card", 600, PHOTO["softbank_hq"]["h"])
    add(make_card(IMG["neumann_tc3"], 600), 900, 5150, 2, 34.93, "make_card", 600, PHOTO["neumann_tc3"]["h"])
    add(make_card(IMG["empty_office"], 600), 2700, 5150, -2, 34.93, "make_card", 600, PHOTO["empty_office"]["h"])
    add(make_card(IMG["empty_office2"], 600), 900, 5950, 2, 48.76, "make_card", 600, PHOTO["empty_office2"]["h"])
    add(make_card(IMG["neumann_tc5"], 600), 2700, 5950, -2, 42.27, "make_card", 600, PHOTO["neumann_tc5"]["h"])
    # ONE stamp, on a PLACE photo (the empty office — the aftermath), never
    # a body. It persists to the end of the film.
    return [(make_stamp("WITHDRAWN"), (900, 5950), -12, 50.53, None)]    # empty_office2 — the offering withdrawn

SHAKE_TIMES = (50.53,)  # stamp slam: WITHDRAWN on empty_office2; shake 0.35 s, RGB split 0.2 s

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
