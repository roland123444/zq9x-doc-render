"""Taylor Swift — SHORT (vertical 9:16). Doc short after the Lincoln
pilot (format approved by the user 2026-12-06) and the Thermopylae short —
copy the proven pattern.

Forked from projects/shorts-thermopylae/board_engine.py (the topic-agnostic
template). ONE continuous camera over one 3600x6400 board world (9:16
exactly — compact, no strips), typewriter tags, red rope network, YEAR_CARDs,
CTA end card. NO warning/disclaimer/chapter/thesis code. BGR frames, CRF 18
master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/taylor-swift-s1/
BUILD-PLAN.md (2026-12-06). Voice 51.11s, film DUR 53.1s = 1,593 frames.
14 photos, each once; NO map asset in the Taylor set (plain board).
THREE YEAR_CARDs (1989 at L3, 2019 at L5, 2025 at L9). NO stamps — nobody
was killed in this story. "Stolen" is Swift's word, not a legal finding;
the buyback price is never stated (undisclosed). James Taylor has NO photo
(name card only) — never a fabricated portrait. No album-cover artwork
anywhere (copyrighted); albums are carried by paper cards.

ADAPTATION NOTES (machinery kept from the Thermopylae template):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere.
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above, photo screen half-height
    + 20/80px). Type at 22 chars/s, fade at t0+3.5. Font Courier Prime Bold
    38. A tag box counts only when ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub row
    + vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A. Every rope draws progressively on its
    photo's beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. No stamps in this story (SHAKE_TIMES empty).

Deviations from BUILD-PLAN.md (audit-driven, recorded in PROOF-REPORT.md):
 - Paper "SIX ALBUMS" moved x 1800 -> 2400: at the fearless/nashville
   punch zooms the middle-column paper was half off the left frame edge.
 - Paper "149 SHOWS" moved y 4700 -> 4400: at the L9 cluster the year
   card "2025" (box y 420-680) overlapped the paper.
 - Camera key (21.12, 1800, 2500, 0.55) moved cy 2500 -> 2900: same
   year-card overlap for "2019" (paper "SIX ALBUMS" sat in the card box).
 - Camera hold key (32.0, 2700, 3055, 0.96) inserted so the camera stays
   on Braun while tag 6 ("WORST CASE SCENARIO", t0 31.13) types; the
   whip to the red_set punch now runs 32.0-32.94.
 - Tag 6 dx -100 (keeps the tag in frame while the camera whips away).
 - L8 cluster key z 0.50 -> 0.44: at z>=0.45 the two photo columns clip
   the frame sides mid-glide (audit (f) at 38.2); two-column clusters
   need z<=0.44 for w600 photos to fit fully in frame at 1080 wide.
 - Tag 6 slot "above": the below1 tag clipped the top of the 1989_set
   photo as the camera glided red_set -> 1989_set (audit (t) at 35.1).
 - Speak Now photo appears at 36.47 ("Taylor's Version"), not the L7
   line start 32.68: at the red_set punch its box leaves no 110px
   caption band (red_set bottom 1009, speaknow top 1062 at z=0.88),
   so captions 43-46 had no free slot.
 - Three cross-link ropes added (Row B t0 23.27, Row C t0 32.94, Row E
   t0 39.09): without them the camera whips/glides through the middle
   gap between the columns where no rope or oval is in frame, and the
   (l) red-in-every-composition check failed at 32.5/35.0/35.5/36.0/
   39.0/41.0/41.5. Rope count 16 -> 19. Speaknow->lover rope t0
   39.09 -> 38.55 for the same reason at 39.0.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any album-cover artwork, any portrait presented as
James Taylor, any fabricated portrait of a real person. Tags type at
22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    taylor_vma2023="taylor_vma2023.png", fearless_young="fearless_young.jpg",
    reading_skyline="reading_skyline.jpg",
    nashville_downtown="nashville_downtown.jpg",
    bluebird_nashville="bluebird_nashville.jpg", braun="braun.jpg",
    taylor_red_set="taylor_red_set.jpg",
    taylor_1989_set="taylor_1989_set.jpg",
    taylor_speaknow_set="taylor_speaknow_set.jpg",
    eras_1989_wide="eras_1989_wide.jpg",
    eras_lover_wide="eras_lover_wide.jpg", taylor_london="taylor_london.jpg",
    wembley="wembley.jpg",
    eras_bcplace_landscape="eras_bcplace_landscape.jpg").items()}
# No crops: no photo in this set carries unwanted modern content at its
# edges. PHOTO heights below are measured from the real image aspect.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 53.1  # 1,593 frames; voice 51.11 + 1.99 tail (film 53.1s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (49.1-53.1)
CTA_TITLE = "TAYLOR SWIFT"   # red serif title
# CTA sub1 WRAPPED (v2 fix, 2026-12-06): the single line measured 1583px at
# MONO 40 on a 1080px frame — clipped ~251px at BOTH edges through the whole
# CTA hold ("...ON DOLLAR TOUR THAT STARTED WITH HER MUSIC BE..."). Two
# lines, each <=1000px, so the full text fits with margin on both sides.
CTA_SUB1_LINES = ["THE 2 BILLION DOLLAR TOUR THAT STARTED",  # 911px -> x 84-995
                  "WITH HER MUSIC BEING STOLEN"]              # 648px -> x 216-864
CTA_SUB1 = " ".join(CTA_SUB1_LINES)  # full text, kept for reference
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
# Layout: hub row y~800 — taylor_vma2023 (700w) at (1200,800),
# fearless_young (600w) at (2400,800); two columns x=900 / x=2700,
# rows A-F y 1900-5900. No map in this short. World heights h are
# measured from the real image aspect.
LAYOUT = [
    ("taylor_vma2023", 1200, 800, 700), ("fearless_young", 2400, 800, 600),
    ("reading_skyline", 900, 1900, 600), ("nashville_downtown", 2700, 1900, 600),
    ("bluebird_nashville", 900, 2700, 600), ("braun", 2700, 2700, 500),
    ("taylor_red_set", 900, 3500, 600), ("taylor_1989_set", 2700, 3500, 500),
    ("taylor_speaknow_set", 900, 4400, 500), ("eras_1989_wide", 2700, 4400, 600),
    ("eras_lover_wide", 900, 5100, 600), ("taylor_london", 2700, 5100, 500),
    ("wembley", 900, 5900, 650), ("eras_bcplace_landscape", 2700, 5900, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No map in this short (MAP_KEY None) — plain board.
MAP_KEY = None  # no map asset in the Taylor set; plain board
MAP_CX, MAP_CY = 1800, 1062
MAP_X0, MAP_Y0, MAP_W, MAP_H = 0, 0, 0, 0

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
    # No map in this short (MAP_KEY None) — plain board.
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
# while the camera is still on the photo. Cluster holds z=0.43-0.60, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Deliberate skips: L6 names no new photo (Braun stays on screen); L9
# re-names no one new (Wembley is the image). The year-card glides (11.74,
# 21.25, 44.72) hold their cluster through the spoken year.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.48, 1200, 1224, 0.85, 0),    # vma punch (stolen)
     (1.1, 1200, 1224, 0.86, 0),     # vma hold
     (3.5, 1200, 1224, 0.87, 0),     # vma hold
     (5.56, 1650, 1000, 0.50, 0),    # L2 cluster (six albums paper)
     (6.47, 2400, 1224, 0.85, 0),    # fearless punch (Taylor)
     (7.1, 2400, 1224, 0.86, 0),     # fearless hold
     (8.5, 1800, 1500, 0.60, 0),     # glide toward Row A
     (10.48, 900, 2309, 0.88, 0),    # reading punch (born)
     (11.1, 900, 2309, 0.89, 0),     # reading hold
     (13.5, 900, 2300, 0.90, 0),     # reading hold (Pennsylvania)
     (15.83, 1800, 2100, 0.60, 0),   # L4 cluster
     (16.95, 2700, 2309, 0.88, 0),   # nashville punch (Big)
     (17.6, 2700, 2309, 0.89, 0),    # nashville hold
     (20.10, 900, 3109, 0.88, 0),    # bluebird punch (albums)
     (20.7, 900, 3109, 0.89, 0),     # bluebird hold
     (21.12, 1800, 2900, 0.55, 0),   # L5 cluster (cy 2900, not 2500: keeps the "2019" year card clear of the SIX ALBUMS paper)
     (23.27, 2700, 3079, 0.95, 0),   # braun punch (Scooter)
     (23.9, 2700, 3079, 0.96, 0),    # braun hold
     (26.0, 2700, 3070, 0.97, 0),    # braun drift
     (28.84, 2700, 3060, 0.96, 0),   # braun hold (learned)
     (30.5, 2700, 3050, 0.97, 0),    # braun drift
     (32.0, 2700, 3055, 0.96, 0),    # braun hold through tag 6 typing (worst)
     (32.94, 900, 3909, 0.88, 0),    # red_set punch (recorded)
     (33.6, 900, 3909, 0.89, 0),     # red_set hold
     (36.47, 2700, 3879, 0.95, 0),   # 1989_set punch (Taylor's)
     (37.1, 2700, 3879, 0.96, 0),    # 1989_set hold
     (37.8, 1800, 3900, 0.44, 0),    # L7 cluster Rows C/D
     (38.55, 1800, 4700, 0.44, 0),   # L8 cluster (z 0.44, not 0.50: at z>=0.45 the two columns clip the frame sides)
     (39.09, 900, 5524, 0.85, 0),    # lover punch (Eras)
     (39.8, 900, 5524, 0.86, 0),     # lover hold
     (41.67, 2700, 5479, 0.95, 0),   # london punch (two billion)
     (42.3, 2700, 5479, 0.96, 0),    # london hold
     (43.96, 1800, 5800, 0.43, 0),   # L9 cluster Rows E/F
     (44.5, 1800, 5800, 0.44, 0),    # L9 cluster hold
     (46.18, 900, 6324, 0.85, 0),    # wembley punch (bought)
     (46.8, 900, 6324, 0.86, 0),     # wembley hold
     (48.5, 1800, 5800, 0.43, 0),    # hold the cluster through CTA_T
     (49.49, 1800, 5800, 0.43, 0),   # CTA spoken (Watch) over the cluster
     (51.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (53.1, 1800, 3200, 0.30, 0),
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
# Tag 6 dx=-100 keeps the tag in frame while the camera whips from the
# Braun hold to the red_set punch (tag box is full-width from t0,
# centred on the anchor photo).
# Every t0 is an exact word start in voice/words.json.
TAGS = [
        ("taylor_vma2023", "SHE CALLED IT STOLEN", 0.0, "below1", 0),
        ("fearless_young", "TAYLOR SWIFT — SIX ALBUMS", 6.47, "below1", 0),
        ("reading_skyline", "BORN 13 DECEMBER 1989", 10.48, "below1", 0),
        ("nashville_downtown", "BIG MACHINE RECORDS", 16.95, "below1", 0),
        ("braun", "SCOOTER BRAUN", 23.27, "below1", 0),
        ("braun", "WORST CASE SCENARIO", 31.13, "above", -100),
        ("taylor_red_set", "RECORDED AGAIN — SONG BY SONG", 32.94, "below1", 0),
        ("taylor_1989_set", "TAYLOR'S VERSION", 36.47, "below1", 0),
        ("eras_lover_wide", "ERAS TOUR — 149 SHOWS", 39.09, "below1", 0),
        ("wembley", "BOUGHT BACK — 30 MAY 2025", 46.18, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row +
# vertical chains down each column (each photo linked to the one above
# it) + one cross-link at Row A. A rope's t0 is the later of the two
# photos it joins.
# Ropes: horizontal red rail under the hub row (y=1340, x 300-3300);
# hub-and-spoke straight ropes from the vma hub to every photo — the rail
# is the spoke distributor (vma -> rail spoke, rail -> Row A, chains down
# each column, one cross-link at Row A, vma -> fearless opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1340), (3300, 1340), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # vma -> fearless (the stolen music)
    ((1200, 1311), (1200, 1340), 0.0, 1.2),     # vma -> rail
    ((900, 1340), (900, 1686), 10.48, 1.2),     # rail -> reading
    ((2700, 1340), (2700, 1661), 15.83, 1.2),   # rail -> nashville
    ((1214, 1900), (2386, 1900), 15.83, 1.2),   # cross-link Row A
    ((900, 2114), (900, 2493), 15.83, 1.2),     # reading -> bluebird
    ((2700, 2139), (2700, 2353), 23.27, 1.2),   # nashville -> braun
    ((900, 2907), (900, 3035), 32.94, 1.2),     # bluebird -> red
    ((2700, 3047), (2700, 3093), 36.47, 1.2),   # braun -> 1989
    ((900, 3965), (900, 4025), 38.55, 1.2),     # red -> speaknow
    ((900, 4776), (900, 4941), 38.55, 1.2),     # speaknow -> lover (t0 38.55: keeps red in frame on the L8 whip)
    ((2700, 3907), (2700, 4271), 38.55, 1.2),   # 1989 -> eraswide
    ((2700, 4529), (2700, 4899), 41.67, 1.2),   # eraswide -> london
    ((900, 5259), (900, 5642), 46.18, 1.2),     # lover -> wembley
    ((2700, 5301), (2700, 5661), 43.96, 1.2),   # london -> bcplace
    ((1214, 2700), (2436, 2700), 23.27, 1.2),   # cross-link Row B (keeps red in frame on the Braun->red_set whip)
    ((1214, 3500), (2436, 3500), 32.94, 1.2),   # cross-link Row C (keeps red in frame on the red_set->1989 glide)
    ((1214, 5100), (2436, 5100), 39.09, 1.2),   # cross-link Row E (keeps red in frame on the lover->london glide)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: vma (hub), fearless, braun, lover_wide, wembley. Each draws
# on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 420, 0.48, 0.5),    # vma hub (stolen)
    ((2400, 800), 260, 300, 6.47, 0.5),    # fearless (Taylor)
    ((2700, 2700), 220, 280, 23.27, 0.5),  # braun (Scooter)
    ((900, 5100), 280, 140, 39.09, 0.5),   # lover_wide (Eras)
    ((900, 5900), 280, 200, 46.18, 0.5),   # wembley (bought back)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. THREE distinct years in this short: "1989" at L3
# (spoken "nineteen" 12.04), "2019" at L5 (spoken "twenty" 21.55),
# "2025" at L9 (spoken "twenty" 45.02, second occurrence).
YEAR_CARDS = [(11.74, 14.24, "1989"), (21.25, 23.75, "2019"), (44.72, 47.22, "2025")]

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
        text_center(d, 880, CTA_SUB1_LINES[0], font(MONO, 40), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB1_LINES[1], font(MONO, 40), (220, 220, 212, al))
        text_center(d, 1030, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column — except paper1, moved to x=2400: at the
    # fearless/nashville punch zooms the middle-column paper was half off
    # the left frame edge. Paper3 sits at y=4400, not 4700: at the L9
    # cluster the "2025" year card overlapped it at y=4700.)
    add(make_paper([('SIX ALBUMS', 36)], 400, 200), 2400, 1550, 0, 5.56, "make_paper", 400, 200)
    add(make_paper([('$300 MILLION', 36)], 500, 220), 1800, 3050, 0, 21.12, "make_paper", 500, 220)
    add(make_paper([('149 SHOWS', 36)], 500, 220), 1800, 4400, 0, 38.55, "make_paper", 500, 220)
    add(make_paper([('EVERY RECORDING', 36)], 500, 300), 1800, 5900, 0, 43.96, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["taylor_vma2023"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["taylor_vma2023"]["h"])
    add(make_card(IMG["fearless_young"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["fearless_young"]["h"])
    add(make_card(IMG["reading_skyline"], 600), 900, 1900, 2, 10.24, "make_card", 600, PHOTO["reading_skyline"]["h"])
    add(make_card(IMG["nashville_downtown"], 600), 2700, 1900, -2, 15.83, "make_card", 600, PHOTO["nashville_downtown"]["h"])
    add(make_card(IMG["bluebird_nashville"], 600), 900, 2700, 2, 15.83, "make_card", 600, PHOTO["bluebird_nashville"]["h"])
    add(make_card(IMG["braun"], 500), 2700, 2700, -2, 21.12, "make_card", 500, PHOTO["braun"]["h"])
    add(make_card(IMG["taylor_red_set"], 600), 900, 3500, 2, 32.68, "make_card", 600, PHOTO["taylor_red_set"]["h"])
    add(make_card(IMG["taylor_1989_set"], 500), 2700, 3500, -2, 32.68, "make_card", 500, PHOTO["taylor_1989_set"]["h"])
    add(make_card(IMG["taylor_speaknow_set"], 500), 900, 4400, 2, 36.47, "make_card", 500, PHOTO["taylor_speaknow_set"]["h"])
    add(make_card(IMG["eras_1989_wide"], 600), 2700, 4400, -2, 38.55, "make_card", 600, PHOTO["eras_1989_wide"]["h"])
    add(make_card(IMG["eras_lover_wide"], 600), 900, 5100, 2, 38.55, "make_card", 600, PHOTO["eras_lover_wide"]["h"])
    add(make_card(IMG["taylor_london"], 500), 2700, 5100, -2, 38.55, "make_card", 500, PHOTO["taylor_london"]["h"])
    add(make_card(IMG["wembley"], 650), 900, 5900, 2, 43.96, "make_card", 650, PHOTO["wembley"]["h"])
    add(make_card(IMG["eras_bcplace_landscape"], 600), 2700, 5900, -2, 43.96, "make_card", 600, PHOTO["eras_bcplace_landscape"]["h"])
    # NO stamps in this story — nobody was killed. build() returns [].
    return []

SHAKE_TIMES = ()  # no stamps in this story; no stamp slam, no shake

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
