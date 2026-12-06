"""Kanye West — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Lincoln short engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. NO KILLED stamps (no deaths in this
story). NO map background (no Atlanta/Chicago map photo in the long's
assets — MAP_KEY is None, plain board). BGR frames, CRF 18 master. Renders
on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/kanye-west-s1/
BEAT-NOTES.md (2026-12-06). Voice 53.12s, film DUR 55.1s = 1,653 frames.
14 photos, each once. Five YEAR_CARDs (1977 at L3, 2001 at L4, 2004 at L6,
2020 at L7, 2022 at L8). No album-cover art anywhere (copyrighted) — The
Blueprint / The College Dropout are paper cards. No photo of Donda West
exists — donda_stem*.jpg are the Stem Player DEVICE, never used for her;
Atlanta has no photo — the BORN 1977 paper covers the birth. yeezy_redoctober
is the NIKE Air Yeezy, never used on the Adidas line. Screen rule: remarks
stay in narration only — never hate symbols/slurs on screen. $2bn is
Forbes's ESTIMATE, not cash — L9 states the scope (Adidas stake $1.5bn).

ADAPTATION NOTES (machinery kept from the Lincoln engine):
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
    camera at draw time (slot below1, photo screen half-height + 20px).
    Type at 22 chars/s, fade at t0+3.5. Font Courier Prime Bold 38. A tag
    box counts only when ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    row + vertical chains down each column (each photo linked to the one
    above it) + one cross-link at Row A. Every rope draws progressively
    on its photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600, z chosen so the subject is
    >=432px wide on screen (screen width = wworld * z). Cluster holds:
    z~0.43-0.45, cx~1820. Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. No stamps in this short (no deaths). SHAKE_TIMES is empty; the SFX
    bed has clicks + rope scratches only, no thuds.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, album-cover art, any hate symbol or slur on
screen, any fabricated image presented as a real person. Tags type at
22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    kanye_shankbone="kanye_shankbone.jpg", kanye_2007="kanye_2007.jpg",
    chicago_downtown="chicago_downtown.jpg", jayz_kanye_wtt="jayz_kanye_wtt.jpg",
    kanye_portland2005="kanye_portland2005.jpg", kanye_tribeca2009="kanye_tribeca2009.jpg",
    yeezy_zebra="yeezy_zebra.jpg", adidas_hq="adidas_hq.jpg",
    yeezy_oxford="yeezy_oxford.jpg", yeezy_sesame="yeezy_sesame.jpg",
    paris_eiffel="paris_eiffel.jpg", gap_store="gap_store.jpg",
    kanye_metgala2019_solo="kanye_metgala2019_solo.png",
    kanye_coachella2011="kanye_coachella2011.jpg").items()}
# No crops in this short — every photo is used whole. PHOTO heights below
# are computed from the real image aspect so audit and draw agree.
CROPS = {}
W, H, FPS = 1080, 1920, 30
DUR = 55.1  # 1,653 frames; voice 53.12 + 1.98 tail (film 55.1s)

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
CTA_TITLE = "KANYE WEST"   # red serif title
CTA_SUB1 = "THE WEEK HE LOST TWO BILLION DOLLARS"  # mono
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO map background
# in this short (MAP_KEY None) — the hub row is the two Kanye portraits.
# Layout: hub row y~800 — kanye_shankbone (700w) at (1200,800),
# kanye_2007 (600w) at (2400,800); two columns x=900 / x=2700, rows A-F.
# Row A y1850/1900: chicago_downtown (600w, tall) L / jayz_kanye_wtt (500w) R
# Row B y2750/2700: kanye_portland2005 (600w) L / kanye_tribeca2009 (500w) R
# Row C y3500: yeezy_zebra (600w) L / adidas_hq (700w, panorama) R
# Row D y4300: yeezy_oxford (600w) L / yeezy_sesame (500w) R
# Row E y5100: paris_eiffel (600w, tall) L / gap_store (500w) R
# Row F y5950/5900: kanye_metgala2019_solo (500w) L / kanye_coachella2011 (650w) R
# Papers sit in the middle column x=1800 (gap 1214-2436 between the columns).
LAYOUT = [
    ("kanye_shankbone", 1200, 800, 700), ("kanye_2007", 2400, 800, 600),
    ("chicago_downtown", 900, 1850, 600), ("jayz_kanye_wtt", 2700, 1900, 500),
    ("kanye_portland2005", 900, 2750, 600), ("kanye_tribeca2009", 2700, 2700, 500),
    ("yeezy_zebra", 900, 3500, 600), ("adidas_hq", 2700, 3500, 700),
    ("yeezy_oxford", 900, 4300, 600), ("yeezy_sesame", 2700, 4300, 500),
    ("paris_eiffel", 900, 5100, 600), ("gap_store", 2700, 5100, 500),
    ("kanye_metgala2019_solo", 900, 5950, 500), ("kanye_coachella2011", 2700, 5900, 650),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No map background in this short (no Atlanta/Chicago map photo in the
# long's assets). MAP_KEY is None — build_bg draws a plain board; the audit's
# map_box returns None and the rope-connectivity hub is kanye_shankbone.
MAP_KEY = None
MAP_CX, MAP_CY = 1800, 892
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
    # Map hub background (dc_map_1865, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.43-0.44, cx~1820
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30. NEVER FROZEN: drift keys ~4s apart.
# Camera: start on the shankbone hub portrait + hook z 0.85; glide down the
# board; PUNCH-IN (z 0.85-0.90) on each named photo ON its trigger word,
# photo centre at screen y=600, cy = cy_photo + 360/z; pull back to cluster
# holds (z 0.43) for the L7 shoe cluster and the L9 fall cluster. L8 adidas
# NO adidas_hq punch: the 40.8 up-whip swept every caption band and left
# captions 52/54 with no free slot (audit run 1). The HQ panorama is seen
# in the L7 cluster instead. Final pull-back to full board z=0.30 completes
# at 53.5
# (CTA text appears at CTA_T 51.1 over the settling board).
# Deliberate skips: L2 "Kanye" is punched on kanye_2007 (8.19), not
# re-punched on shankbone; L7 "Forbes" (32.81) is NOT punched — the shoe
# cluster holds through it (oxford/sesame checked there in the audit);
# L9 "Forbes" (42.53) is NOT punched — the L9 cluster holds, then the
# metgala punch lands on "Adidas" (48.41, the stake).
K = [
     (0.0, 1200, 1224, 0.85, 0),     # shankbone punch (Two)
     (0.6, 1200, 1224, 0.86, 0),     # shankbone hold
     (3.84, 1800, 1000, 0.55, 0),    # L2 pull-back to hub row
     (6.9, 1800, 1400, 0.60, 0),     # middle glide down
     (8.19, 2400, 1224, 0.85, 0),    # 2007 punch (Kanye)
     (8.8, 2400, 1224, 0.86, 0),     # 2007 hold
     (9.54, 1800, 2100, 0.55, 0),    # L3 glide toward chicago
     (12.02, 900, 2259, 0.88, 0),    # chicago punch (Chicago)
     (12.6, 900, 2259, 0.89, 0),     # chicago hold
     (13.94, 1800, 2300, 0.55, 0),   # L4 glide toward jayz
     (16.89, 2700, 2300, 0.90, 0),   # jayz punch (Jay-Z)
     (17.5, 2700, 2300, 0.91, 0),    # jayz hold
     (18.56, 1800, 2900, 0.55, 0),   # L5 glide toward portland
     (19.07, 900, 3159, 0.88, 0),    # portland punch (crashed)
     (19.7, 900, 3159, 0.89, 0),     # portland hold
     (21.0, 900, 3150, 0.89, 0),     # portland drift (jaw / wired shut)
     (24.07, 2700, 3100, 0.90, 0),   # tribeca punch (The College Dropout)
     (24.7, 2700, 3100, 0.91, 0),    # tribeca hold
     (27.0, 2700, 3090, 0.91, 0),    # tribeca drift (Grammy)
     (29.04, 900, 3900, 0.90, 0),    # zebra punch (Adidas)
     (29.7, 900, 3900, 0.91, 0),     # zebra hold
     (31.5, 1820, 4200, 0.43, 0),    # L7 cluster Rows B/C/D (shoes + adidas_hq; cy 4200 keeps Row A centres off-frame)
     (33.0, 1820, 4180, 0.43, 0),    # L7 drift (z 0.43: both columns fit fully in frame; 0.44 clipped 5px each side)
     (34.76, 1800, 4700, 0.55, 0),   # L8 glide toward paris
     (37.63, 900, 5509, 0.88, 0),    # paris punch (Balenciaga)
     (38.2, 900, 5509, 0.89, 0),     # paris hold
     (39.56, 2700, 5500, 0.90, 0),   # gap punch (Gap)
     (40.2, 2700, 5500, 0.91, 0),    # gap hold
     (41.5, 2200, 5650, 0.60, 0),    # glide toward the L9 cluster (no adidas_hq punch: the 40.8 whip swept every caption band and left captions 52/54 with no free slot; the HQ panorama is seen in the L7 cluster instead)
     (42.53, 1810, 5800, 0.43, 0),   # L9 cluster Rows E/F
     (45.0, 1810, 5780, 0.44, 0),    # L9 drift
     (48.41, 900, 6350, 0.90, 0),    # metgala punch (Adidas stake)
     (49.0, 900, 6350, 0.91, 0),     # metgala hold
     (50.27, 2700, 6324, 0.85, 0),   # coachella punch (billion)
     (51.1, 1810, 5800, 0.43, 0),    # hold the L9 cluster (CTA text appears)
     (53.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (55.1, 1800, 3200, 0.30, 0),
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
# screen box at draw time: below1 = photo bottom + 20px. dx shifts the
# centred tag horizontally. Every t0 is an exact word start in voice/words.json.
# Tag 2 anchors shankbone (dx +200) — anchored on 2007 it would run off the
# right edge during the L2 glide. Tag 3 dx +200 / tag 5 dx +200 / tag 8
# dx +250 / tag 9 dx +200 keep left-column tags in frame at their glide t0.
# Tag 4 types at the Jay-Z punch (16.89), not the L4 line start: at 13.94
# it would collide with the BORN paper during the glide. It sits "above"
# the photo — safe here because the 2001 year card ends at 16.44, before
# the tag starts. Tag 2 is below2 so it never shares tag 1's bar (both
# anchor shankbone).
# Tag 7 dx +180 keeps it in frame at the L7 cluster (zebra sits at x~140
# there). All tag texts are short enough to fit 1080 wide at both ends.
TAGS = [
        ("kanye_shankbone", "TWO BILLION DOLLARS — GONE", 0.0, "below1", 0),
        ("kanye_shankbone", "THE RICHEST MUSICIAN IN THE WORLD", 3.84, "below2", 200),
        ("chicago_downtown", "BORN 1977 · ATLANTA", 9.54, "below1", 200),
        ("jayz_kanye_wtt", "FOUR TRACKS · BLUEPRINT", 16.89, "above", -250),
        ("kanye_portland2005", "JAW WIRED SHUT", 18.56, "below1", 200),
        ("kanye_tribeca2009", "THE COLLEGE DROPOUT — GRAMMY", 24.07, "below1", 0),
        ("yeezy_zebra", "ADIDAS · 15% · 2020", 29.04, "below1", 180),
        ("paris_eiffel", "SEVEN DAYS · OCT 2022", 34.76, "below1", 250),
        ("kanye_metgala2019_solo", "$1.5 BILLION ADIDAS STAKE", 42.53, "below1", 200),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row +
# vertical chains down each column (each photo linked to the one above it)
# + one cross-link at Row A. A rope's t0 is the later of the two photos it
# joins. Endpoints sit on photo rect edges (border 14) so the audit's
# near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # shankbone -> 2007
    ((1200, 1255), (1200, 1320), 0.0, 1.2),     # shankbone -> rail
    ((900, 1320), (900, 1357), 9.54, 1.2),      # rail -> chicago
    ((2700, 1320), (2700, 1720), 13.94, 1.2),   # rail -> jayz
    ((900, 2343), (900, 2361), 18.56, 1.2),     # chicago -> portland
    ((2700, 2080), (2700, 2353), 24.07, 1.2),   # jayz -> tribeca
    ((900, 3139), (900, 3261), 29.04, 1.2),     # portland -> zebra
    ((2700, 3047), (2700, 3402), 29.04, 1.2),   # tribeca -> adidas_hq
    ((900, 3739), (900, 4117), 29.04, 1.2),     # zebra -> oxford
    ((2700, 3598), (2700, 4101), 29.04, 1.2),   # adidas_hq -> sesame
    ((900, 4483), (900, 4636), 34.76, 1.2),     # oxford -> paris
    ((2700, 4499), (2700, 4899), 34.76, 1.2),   # sesame -> gap
    ((900, 5564), (900, 5611), 42.53, 1.2),     # paris -> metgala
    ((2700, 5301), (2700, 5645), 42.53, 1.2),   # gap -> coachella
    ((1214, 1900), (2436, 1900), 13.94, 1.2),   # cross-link Row A
    ((1214, 2750), (2436, 2700), 18.56, 1.2),   # portland -> tribeca diagonal (keeps red in frame through the L5->L6 glide, 22.5-24.0)
    ((2436, 2700), (1214, 3500), 24.07, 1.2),   # tribeca -> zebra diagonal (keeps red in frame through the L6->L7 glide, 28.0-29.0)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Ovals on the hub portrait, the 2007 portrait, Chicago, the Zebra Yeezy,
# Paris (Balenciaga), and the Met Gala portrait (the stake).
ELLS = [
    ((1200, 800), 300, 420, 0.0, 0.5),     # shankbone hub (Two)
    ((2400, 800), 260, 300, 8.19, 0.5),    # 2007 (Kanye)
    ((900, 1850), 260, 400, 12.02, 0.5),   # chicago (Chicago)
    ((900, 3500), 260, 200, 29.04, 0.5),   # zebra (Adidas)
    ((900, 5100), 260, 380, 37.63, 0.5),   # paris (Balenciaga)
    ((900, 5950), 220, 280, 48.41, 0.5),   # metgala (Adidas stake)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. Each covers its spoken word start (audit (a) checks the
# occurrence): 1977 "nineteen" 9.82; 2001 "two" occ0 14.05; 2004 "two" occ1
# 25.53; 2020 "two" occ2 31.78; 2022 "twenty" occ1 35.73. ~2.5s each. — big bold serif year + red underline,
# screen overlay. "1864" at L2 (spoken "eighteen" 4.84), "1865" at L5
# (spoken "eighteen" 21.40). ~2.5s each.
YEAR_CARDS = [(9.54, 12.04, "1977"), (13.94, 16.44, "2001"), (24.07, 26.57, "2004"), (29.04, 32.04, "2020"), (34.76, 37.26, "2022")]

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
    # Papers in the middle column x=1800 (no x-overlap with either photo
    # column). "BORN 1977 / ATLANTA" is the document card for the birth
    # (no Atlanta photo exists); "THE BLUEPRINT" / "THE COLLEGE DROPOUT"
    # are paper cards (no album-cover art); "15% OF REVENUE" and
    # "$1.5 BILLION / ADIDAS STAKE" are the money papers. No "$2 BILLION"
    # hook paper — the hook tag carries it and the paper would collide
    # with the year-card band during the L3 glide.
    add(make_paper([('BORN 1977', 36), ('ATLANTA', 36)], 500, 220), 1800, 2100, 0, 9.54, "make_paper", 500, 220)
    add(make_paper([('THE BLUEPRINT', 36)], 500, 220), 1800, 2400, 0, 13.94, "make_paper", 500, 220)
    add(make_paper([('THE COLLEGE DROPOUT', 36)], 600, 220), 1800, 5150, 0, 24.07, "make_paper", 600, 220)
    add(make_paper([('15% OF REVENUE', 36)], 500, 220), 1800, 4900, 0, 29.04, "make_paper", 500, 220)
    add(make_paper([('$1.5 BILLION', 36), ('ADIDAS STAKE', 36)], 600, 260), 1800, 5550, 0, 42.53, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["kanye_shankbone"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["kanye_shankbone"]["h"])
    add(make_card(IMG["kanye_2007"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["kanye_2007"]["h"])
    add(make_card(IMG["chicago_downtown"], 600), 900, 1850, 2, 9.54, "make_card", 600, PHOTO["chicago_downtown"]["h"])
    add(make_card(IMG["jayz_kanye_wtt"], 500), 2700, 1900, -2, 13.94, "make_card", 500, PHOTO["jayz_kanye_wtt"]["h"])
    add(make_card(IMG["kanye_portland2005"], 600), 900, 2750, 2, 18.56, "make_card", 600, PHOTO["kanye_portland2005"]["h"])
    add(make_card(IMG["kanye_tribeca2009"], 500), 2700, 2700, -2, 24.07, "make_card", 500, PHOTO["kanye_tribeca2009"]["h"])
    add(make_card(IMG["yeezy_zebra"], 600), 900, 3500, 2, 29.04, "make_card", 600, PHOTO["yeezy_zebra"]["h"])
    add(make_card(IMG["adidas_hq"], 700), 2700, 3500, -2, 29.04, "make_card", 700, PHOTO["adidas_hq"]["h"])
    add(make_card(IMG["yeezy_oxford"], 600), 900, 4300, 2, 29.04, "make_card", 600, PHOTO["yeezy_oxford"]["h"])
    add(make_card(IMG["yeezy_sesame"], 500), 2700, 4300, -2, 29.04, "make_card", 500, PHOTO["yeezy_sesame"]["h"])
    add(make_card(IMG["paris_eiffel"], 600), 900, 5100, 2, 34.76, "make_card", 600, PHOTO["paris_eiffel"]["h"])
    add(make_card(IMG["gap_store"], 500), 2700, 5100, -2, 34.76, "make_card", 500, PHOTO["gap_store"]["h"])
    add(make_card(IMG["kanye_metgala2019_solo"], 500), 900, 5950, 2, 42.53, "make_card", 500, PHOTO["kanye_metgala2019_solo"]["h"])
    add(make_card(IMG["kanye_coachella2011"], 650), 2700, 5900, -2, 42.53, "make_card", 650, PHOTO["kanye_coachella2011"]["h"])
    # No stamps in this story (no deaths) — return an empty stamp list.
    return []

SHAKE_TIMES = ()  # no stamp slams in this short; SFX bed has no thuds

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
