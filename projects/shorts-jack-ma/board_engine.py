"""Jack Ma — SHORT (vertical 9:16). Second in the doc-shorts rollout.

Forked from the Lincoln short engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, ONE REJECTED stamp, FIVE YEAR_CARDs,
CTA end card. NO warning/disclaimer/chapter/thesis code. BGR frames, CRF 18
master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/JACK-MA-PILOT-BRIEF.md
(2026-12-05). Voice 55.25s, film DUR 57.3s = 1,719 frames. 11 photo cards,
each once; china_map is the feathered background map (1100x898 world units —
the source is only 549x448, so it stays small per the long's ASSETS.md),
not a card. FIVE YEAR_CARDs (1964 L3, 1995 L6, 1999 L7, 2003 L8, 2014 L9).
ONE stamp (REJECTED on kfc_hangzhou, L5). NO KILLED stamps — nobody was
killed in this story. The KFC / Harvard / 30-jobs rejections are MA'S OWN
ACCOUNT (Davos 2015), presented as his telling. No US photo exists in the
long's assets: L6 gets the "1995 · FIRST TRIP TO AMERICA" paper card.
No eBay photo exists: L8 uses taobao_city.jpg + the EBAY name card.

ADAPTATION NOTES (machinery kept from the Lincoln engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally; no sepia branch, no colour path anywhere.
 3. On-screen photo width = wworld * z (the long's card_M scales image px
    by 1/R into world units, then world_M scales by z).
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre (or PAPER centre — tags 5 and 7 anchor the
    "30 TIMES" / "1995" papers, see PAPERS); the tag box is computed from
    the CURRENT camera at draw time (slot below1/below2/above, photo screen
    half-height + 20/80px). Type at 22 chars/s, fade at t0+3.5.
    Font Courier Prime Bold 38. A tag box counts only when ENTIRELY
    off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A. Every rope draws progressively on its
    photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600, z chosen so the subject is
    >=432px wide on screen (screen width = wworld * z). Cluster holds:
    z=0.43, cx=1800 (two 600-wide columns need z<=0.44 for both to fit
    fully in frame at 1080 wide, and 0.43 so the 650-wide nyse clears the
    left frame edge by 7px). Full-board reveal: z=0.30.
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
    CTA sub1 renders at Mono 36 (the 45-char line is 1079px at 40px —
    exactly the frame width; at 36px it is 972px).
 9. Stamp: REJECTED on a PLACE photo (the KFC storefront), never a body.
    Its t0 also appears in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fabricated image of a real person. Tags type at
22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    jack_ma_2017="jack_ma_2017.jpg", jack_ma_2007="jack_ma_2007.jpg",
    jack_ma_2008="jack_ma_2008.jpg", jack_ma_2018="jack_ma_2018.jpg",
    hangzhou="hangzhou.jpg", kfc_hangzhou="kfc_hangzhou.jpg",
    harvard_yard="harvard_yard.jpg", alibaba_hq="alibaba_hq.jpg",
    alibaba_binjiang="alibaba_binjiang.jpg", taobao_city="taobao_city.jpg",
    nyse="nyse.jpg", china_map="china_map.png").items()}
# No crops: every photo is used whole (checked against the long's ASSETS.md;
# the proof frames are the check — if a photo needs a crop, add it here and
# PHOTO heights below follow the CROPPED aspect so audit and draw agree).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.3  # 1,719 frames; voice 55.25 + 2.05 tail (brief: film 57.3s)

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
CTA_TITLE = "JACK MA"   # red serif title
CTA_SUB1 = "REJECTED EVERYWHERE \u2014 THEN HE BUILT AN EMPIRE"  # echoes the user's long title, mono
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
# Layout (brief): hub jack_ma_2017 (700w) at (1800,800); two columns
# x=900 / x=2700, rows A-E y 1900-5100; Row F (y~5900) holds the $25 BILLION
# paper in the middle column. china_map is the background (build_bg), NOT a
# card — it is NOT in LAYOUT (the audit's rope-connectivity hub is the Ma
# portrait, not the map). World heights h are measured from the real
# (cropped where CROPS applies) image aspect.
LAYOUT = [
    ("jack_ma_2017", 1800, 800, 700),
    ("hangzhou", 900, 1900, 600), ("jack_ma_2007", 2700, 1900, 500),
    ("kfc_hangzhou", 900, 2700, 600), ("harvard_yard", 2700, 2700, 600),
    ("alibaba_hq", 900, 3500, 600), ("jack_ma_2008", 2700, 3500, 500),
    ("taobao_city", 900, 4300, 600), ("alibaba_binjiang", 2700, 4300, 600),
    ("nyse", 900, 5100, 650), ("jack_ma_2018", 2700, 5100, 500),
]
# Paper anchors for tags (centre, height in world units) — tags 5 and 7
# anchor the paper they label, not a photo (their beat has no photo of its
# own: the 30 rejections / the 1995 America trip). tag_screen_box resolves
# a tag key in PHOTO first, then here.
PAPERS = {
    "paper_30times": {"c": (1800, 1700), "h": 220},
    "paper_1995": {"c": (1800, 2558), "h": 160},
    "paper_17friends": {"c": (1800, 5350), "h": 220},
    "paper_ebay": {"c": (2400, 5650), "h": 200},
    "paper_25b": {"c": (2400, 6000), "h": 220},
}
def anchor_geom(key):
    """(centre, height) for a tag anchor: a photo key or a paper key."""
    if key in PHOTO:
        p = PHOTO[key]
        return p["c"], p["h"]
    return PAPERS[key]["c"], PAPERS[key]["h"]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: china_map (549x448, aspect 1.225) feathered behind the top area,
# like the longs' build_bg maps. The source is only 549x448, so per the
# long's ASSETS.md it stays small: MAP_W=1100 -> MAP_H = 1100*448/549 = 898.
# Board px, NOT R-multiplied: a map of world width 1100 occupies 1100 board
# px. Covers x 1250-2350, y 400-1298 (centre (1800, 849)) — behind the Ma
# hub portrait, ending above the rail (y=1450).
MAP_KEY = "china_map"
MAP_CX, MAP_CY = 1800, 849
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1250, 400, 1100, 898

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
    # Map hub background (china_map, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.43, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera (brief: start on the Ma hub portrait + hook z~0.55; glide down;
# punch-in z 0.85-1.0 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.44 for both 600-wide columns to fit fully in frame at
# 1080 wide — the brief's 0.5-0.6 applies to single-column holds — and
# 0.43, not 0.44, so the 650-wide nyse clears the left frame edge by 7px);
# pull-back to full board z=0.30 completes at 55.5 (CTA text appears at
# CTA_T over the settling board). NEVER FROZEN: drift keys ~4s apart.
# FIXES from audit run 1 (2026-12-06), Lincoln-proven patterns:
#  - hub hold 1.1 -> 2.0: the whip to Harvard starts after caption 2
#    ("Chicken rejected" 1.48-2.52) so a free caption band exists.
#  - mid-whip key 2.7 (1800,1800,0.62): keeps the rail in frame at 3.0 (l).
#  - mid-glide key 10.0 (1800,3100,0.55): keeps the 2007->harvard rope in
#    frame at 10.0-10.5 (l).
#  - hold key 15.2 (2700,3900,0.92): the glide to L4 starts AFTER the 1964
#    year card ends (15.14), so no paper sweeps under it (h); also makes
#    15.0 a stable framing (f).
#  - L7 cluster cy 3900 -> 4150 (Lincoln's L7 pattern: Row A centres
#    off-frame at the top, so no photo peeks cut at the edge (f) at 36.0).
#  - arc key 22.5 (1350,2900,0.60) toward the kfc punch: keeps the Row A
#    cross-link in frame at 23.0 (l); 22.5 is now a stable framing (f).
#  - arc key 51.9 (1800,5200,0.62) through the middle (Lincoln's arc
#    pattern): keeps the binjiang->2018 rope in frame at 52.0 (l).
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: Ma hub portrait + hook
     (0.61, 1800, 1224, 0.85, 0),    # hub punch (Kentucky)
     (2.0, 1800, 1224, 0.86, 0),     # hub hold (whip starts after caption 2)
     (2.7, 1800, 1800, 0.62, 0),     # mid-whip (rail stays in frame at 3.0)
     (3.27, 2700, 3124, 0.85, 0),    # harvard punch (Harvard)
     (3.9, 2700, 3124, 0.86, 0),     # harvard hold
     (5.56, 1800, 2300, 0.55, 0),    # L2 glide to Row A
     (6.43, 2700, 2300, 0.90, 0),    # 2007 punch (Jack)
     (7.0, 2700, 2300, 0.91, 0),     # 2007 hold
     (8.16, 900, 2324, 0.85, 0),     # hangzhou punch (Hangzhou)
     (8.8, 900, 2324, 0.86, 0),      # hangzhou hold
     (10.0, 1800, 3100, 0.55, 0),    # mid-glide (2007->harvard rope in frame)
     (11.07, 2700, 3900, 0.90, 0),   # 2008 punch (Jack, L3)
     (11.7, 2700, 3900, 0.91, 0),    # 2008 hold
     (13.0, 2700, 3900, 0.92, 0),    # 2008 drift (year card 1964)
     (15.2, 2700, 3900, 0.92, 0),    # hold through the 1964 year card (ends 15.14)
     (16.64, 1800, 3050, 0.55, 0),   # glide to Row B/C (tour guide / L4 approach)
     (17.64, 1800, 3050, 0.43, 0),   # L4 cluster Rows B/C
     (21.0, 1800, 3030, 0.43, 0),    # L4 drift (tag 5 at 21.92)
     (22.5, 1350, 2900, 0.60, 0),    # arc toward the kfc punch (cross-link in frame)
     (23.44, 900, 3124, 0.85, 0),    # kfc punch (Kentucky, L5)
     (24.0, 900, 3124, 0.86, 0),     # kfc hold
     (26.5, 900, 3110, 0.87, 0),     # kfc drift (numbers beat)
     (28.27, 900, 3124, 0.88, 0),    # kfc hold at REJECTED stamp
     (29.34, 1800, 3100, 0.43, 0),   # L6 cluster (1995 paper + year card)
     (32.5, 1800, 3080, 0.43, 0),    # L6 drift (tag 7 at 32.07)
     (35.45, 1800, 4150, 0.43, 0),   # L7 cluster Rows C/D (Row A off-frame top)
     (38.5, 1800, 4170, 0.43, 0),    # L7 drift (tag 8 at 39.48; cy RISES so Row A centres stay off-frame)
     (40.73, 900, 3924, 0.85, 0),    # alibaba_hq punch (Alibaba founded)
     (41.3, 900, 3924, 0.86, 0),     # hq hold
     (41.78, 1800, 4300, 0.43, 0),   # L8 glide to Row D cluster
     (43.97, 900, 4724, 0.85, 0),    # taobao punch (Taobao)
     (44.6, 900, 4724, 0.86, 0),     # taobao hold
     (46.5, 900, 4710, 0.87, 0),     # taobao drift (passed eBay)
     (48.13, 1800, 5100, 0.43, 0),   # L9 glide to Row E cluster
     (50.89, 900, 5524, 0.85, 0),    # nyse punch (York)
     (51.5, 900, 5524, 0.86, 0),     # nyse hold
     (51.9, 1850, 5200, 0.62, 0),    # arc through the middle (rope in frame at 52.0)
     (52.41, 2700, 5500, 0.90, 0),   # 2018 punch (billion)
     (52.9, 2700, 5500, 0.91, 0),    # 2018 hold (keeps the punch >=432px at the +0.15s check)
     (53.3, 1800, 5800, 0.43, 0),    # Row E/F cluster at CTA_T
     (55.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board (CTA text appears at 53.3 over the settling board)
     (57.3, 1800, 3200, 0.30, 0),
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
# Tag 5 dx=-100: the tag types while the camera whips toward the kfc
# punch, which pushes its centred box off the right frame edge (e).
# Tag 5 slot is "above" (not below1): below the paper it hit hangzhou
# during the kfc arc (t); above it clears the rail by ~27px.
# Tag 8 anchors alibaba_hq, slot above + dx=+230 (see the note after TAGS).
TAGS = [
        ("jack_ma_2017", "REJECTED BY KFC", 0.61, "below1", 0),
        ("harvard_yard", "REJECTED 10 TIMES BY HARVARD", 3.27, "below1", 0),
        ("hangzhou", "ENGLISH TEACHER \u00b7 HANGZHOU", 8.16, "below1", 0),
        ("jack_ma_2008", "BORN MA YUN \u2014 1964", 11.68, "below1", 0),
        ("paper_30times", "TURNED DOWN 30 TIMES", 21.92, "above", -100),
        ("kfc_hangzhou", "24 APPLIED \u00b7 23 HIRED", 24.96, "below1", 0),
        ("paper_1995", "THE INTERNET \u2014 1995", 32.07, "below1", 0),
        ("alibaba_hq", "17 FRIENDS \u00b7 28 JUNE 1999", 39.48, "above", 230),
        ("taobao_city", "TAOBAO BEATS EBAY \u2014 2003", 43.97, "below1", 0),
        ("nyse", "NEW YORK \u00b7 $25 BILLION \u2014 2014", 50.89, "below1", 0),
       ]
# Tags (brief): every t0 is an exact word start in voice/words.json.
# Tag 5 anchors the "30 TIMES" paper (its beat has no photo of its own) and
# is shortened from the brief's "FAILED TWICE · TURNED DOWN 30 TIMES" — the
# full 36-char line cannot sit under the paper in the L4 cluster without
# overlapping a photo; the full phrase is on the paper card + in the voice.
# Tag 7 anchors the "1995 · FIRST TRIP TO AMERICA" paper (no US photo
# exists). Tag 8 anchors alibaba_hq, slot above + dx=+230: below the photo
# it would hit the "17 FRIENDS" paper (4px), above it clears everything.
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes (brief): horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the Ma hub portrait to every photo —
# the rail is the spoke distributor (hub -> rail spoke, rail -> Row A,
# chains down each column, one cross-link at Row A).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1800, 1030), (1800, 1450), 0.0, 1.2),     # hub -> rail
    ((900, 1450), (900, 1687), 5.56, 1.2),      # rail -> hangzhou
    ((2700, 1450), (2700, 1699), 5.56, 1.2),    # rail -> 2007
    ((1214, 1900), (2436, 1900), 5.56, 1.2),    # cross-link Row A
    ((900, 2113), (900, 2486), 23.31, 1.2),     # hangzhou -> kfc
    ((900, 2914), (900, 3354), 35.45, 1.2),     # kfc -> alibaba_hq
    ((900, 3646), (900, 4117), 41.78, 1.2),     # alibaba_hq -> taobao
    ((900, 4483), (900, 4600), 48.13, 1.2),     # taobao -> nyse
    ((2700, 2101), (2700, 2486), 6.43, 1.2),    # 2007 -> harvard
    ((2700, 2914), (2700, 3220), 10.15, 1.2),   # harvard -> 2008 — t0 is
    # "nothing" (10.15), the last word of L2, NOT 11.07: the rope lays down
    # during the glide so it is already drawn when the camera arrives at the
    # 2008 punch (11.07) and the photo pins onto its end (l at 11.0). The
    # other chain ropes keep t0 = the later photo's appearance.
    ((2700, 3780), (2700, 4117), 41.78, 1.2),   # 2008 -> alibaba_binjiang
    ((2700, 4483), (2700, 4920), 48.13, 1.2),   # alibaba_binjiang -> 2018
]
# ropes: straight segments (A, B, t0, du). Rail under the hub + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes (brief): horizontal red rail under the hub (y=1450, x 300-3300);
# hub-and-spoke straight ropes from the Ma hub portrait to every photo — the
# rail is the spoke distributor (hub -> rail spoke, rail -> Row A, chains
# down each column, one cross-link at Row A). Direct centre-to-centre spokes
# were rejected: they would cross every intermediate photo in the columns.
# Every rope draws progressively on its photo's narration beat (t0 = the
# later of the two photos it joins). du 1.2. Endpoints sit on photo rect
# edges (border 14) so the audit's near_photo (margin 5) maps each endpoint
# to its photo.
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals (brief): hub Ma portrait, kfc_hangzhou, nyse, plus taobao_city
# (the L8 beat photo) and harvard_yard (the L1 beat photo — added audit
# run 1: without it the frame has no red during the Harvard hold/glide
# at 3.5-4.5 (l)).
ELLS = [
    ((1800, 800), 300, 230, 0.61, 0.5),    # hub Ma portrait (Kentucky)
    ((2700, 2700), 260, 200, 3.27, 0.5),   # harvard_yard (Harvard)
    ((900, 2700), 260, 200, 23.44, 0.5),   # kfc_hangzhou (Kentucky, L5)
    ((900, 4300), 260, 170, 43.97, 0.5),   # taobao_city (Taobao)
    ((900, 5100), 280, 420, 50.89, 0.5),   # nyse (York)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals (brief): hub Ma portrait, kfc_hangzhou, nyse. Plus taobao_city
# (the L8 beat photo). Each draws on its narration beat (t0 = the naming
# word start).
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. FIVE years, one per line: "1964" at L3 (spoken "nineteen"
# 12.64), "1995" at L6 ("nineteen" 29.43), "1999" at L7 ("nineteen" 36.59),
# "2003" at L8 ("two" 41.87), "2014" at L9 ("two" 48.22). ~2.5s each.
YEAR_CARDS = [(12.64, 15.14, "1964"), (29.43, 31.93, "1995"),
              (36.59, 39.09, "1999"), (41.87, 44.37, "2003"),
              (48.22, 50.72, "2014")]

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
    _ac, _ah = anchor_geom(key)
    ax, ay = to_screen(_ac, C)
    # screen half-height = world half-height * z (card_M scales image px by
    # 1/R into world units, world_M scales world by z — no R here).
    half_h = _ah * z / 2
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
        text_center(d, 880, CTA_SUB1, font(MONO, 36), (220, 220, 212, al))  # 36px: the 45-char line is 1079px at 40px (== frame width); 972px at 36px
        text_center(d, 950, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts, middle column x=1800 (no x-overlap with
    # either photo column; the 700-wide papers span 1450-2150, clearing the
    # left column's max x=1239 and the right column's min x=2386).
    # POSITIONS (audit run 1, 2026-12-06): the middle-column papers must
    # clear the YEAR_CARD screen band (y 420-680) at EVERY year window. At
    # cluster z=0.43 the papers sit 344px apart on screen and the year box
    # is 260px tall, so a paper in the 1850-5080 world band is under the
    # year card in some window. The only clear homes are the top slot
    # (below the rail, above Row A) and the bottom zone (below Row E):
    #  "30 TIMES" at y=1700 (rail 1450 clears by 140; Row A top 1687 clears
    #  in x; its tag sits ABOVE it, clear of the rail by ~27px — below it
    #  the tag hit hangzhou during the kfc arc (t)); "1995" at y=2558,
    #  window band-top 2449 and the 1999 window band-bottom 2653 — a
    #  220-tall paper does not fit, so the paper is 160 tall with 32px
    #  text); "17 FRIENDS" at y=5350, "EBAY" at (2400,5650), "$25 BILLION"
    #  at (2400,6000) (bottom zone; the 2014 window's band reaches world
    #  5190 at most. EBAY/$25B sit at x=2400, not 1800: at x=1800 tag 10
    #  (below nyse) swept across them during the CTA pull-back (t).)
    add(make_paper([('30 TIMES', 36), ('TURNED DOWN', 36)], 700, 220), 1800, 1700, 0, 17.64, "make_paper", 700, 220)
    add(make_paper([('1995 \u00b7 FIRST TRIP', 32), ('TO AMERICA', 32)], 700, 160), 1800, 2558, 0, 29.34, "make_paper", 700, 160)
    add(make_paper([('17 FRIENDS', 36)], 500, 220), 1800, 5350, 0, 35.45, "make_paper", 500, 220)
    add(make_paper([('EBAY', 40)], 400, 200), 2400, 5650, 0, 41.78, "make_paper", 400, 200)
    add(make_paper([('$25 BILLION', 36)], 500, 220), 2400, 6000, 0, 48.13, "make_paper", 500, 220)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. kfc + harvard appear at 0.0: first named in
    # L1 (the hook), so their line start is 0.0.
    add(make_card(IMG["jack_ma_2017"], 700), 1800, 800, -2, 0.0, "make_card", 700, PHOTO["jack_ma_2017"]["h"])
    add(make_card(IMG["kfc_hangzhou"], 600), 900, 2700, -2, 0.0, "make_card", 600, PHOTO["kfc_hangzhou"]["h"])
    add(make_card(IMG["harvard_yard"], 600), 2700, 2700, 2, 0.0, "make_card", 600, PHOTO["harvard_yard"]["h"])
    add(make_card(IMG["hangzhou"], 600), 900, 1900, 2, 5.56, "make_card", 600, PHOTO["hangzhou"]["h"])
    add(make_card(IMG["jack_ma_2007"], 500), 2700, 1900, -2, 5.56, "make_card", 500, PHOTO["jack_ma_2007"]["h"])
    add(make_card(IMG["jack_ma_2008"], 500), 2700, 3500, 2, 11.07, "make_card", 500, PHOTO["jack_ma_2008"]["h"])
    add(make_card(IMG["alibaba_hq"], 600), 900, 3500, -2, 35.45, "make_card", 600, PHOTO["alibaba_hq"]["h"])
    add(make_card(IMG["taobao_city"], 600), 900, 4300, 2, 41.78, "make_card", 600, PHOTO["taobao_city"]["h"])
    add(make_card(IMG["alibaba_binjiang"], 600), 2700, 4300, -2, 41.78, "make_card", 600, PHOTO["alibaba_binjiang"]["h"])
    add(make_card(IMG["nyse"], 650), 900, 5100, 2, 48.13, "make_card", 650, PHOTO["nyse"]["h"])
    add(make_card(IMG["jack_ma_2018"], 500), 2700, 5100, -2, 48.13, "make_card", 500, PHOTO["jack_ma_2018"]["h"])
    # ONE stamp, on a place photo (the KFC storefront), never a body. Persists.
    return [(make_stamp("REJECTED"), (900, 2700), -12, 28.27, None)]  # kfc — "he was the only one rejected"


SHAKE_TIMES = (28.27,)  # stamp slam: REJECTED ("rejected"); shake 0.35 s, RGB split 0.2 s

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
