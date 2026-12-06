"""Enron — SHORT (vertical 9:16). Second short in the doc-shorts rollout.

Forked from the Lincoln short engine (projects/shorts-lincoln/board_engine.py),
itself forked from the Jack the Ripper vertical short engine. ONE continuous
camera over one 3600x6400 board world (9:16 exactly — compact, no strips),
typewriter tags, red rope network, BANKRUPT stamp, YEAR_CARDs, CTA end card.
NO warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: filled from ~/workspace/long-form-videos/doc-shorts/enron-s1/
(BEAT-NOTES.md + STATE.md, prep 2026-12-06). Voice 56.37s, film DUR 58.4s =
1,752 frames (voice 56.37 + 2.03 tail). 14 photos, each once; gas_pipelines
is the feathered background map, not a card. Four YEAR_CARDs (1985 at L3,
1990 at L4, 1992 at L5, 2001 at L8), one stamp (BANKRUPT on moynihan).
NO KILLED stamps anywhere (no deaths staged; Lay's natural death after the
verdict is not stamped). The $74bn figure is SHAREHOLDER VALUE LOST, not
cash stolen — the short says only "vanished", matching the long's L1 wording.

Photo gaps (from the long's ASSETS.md, carried in BEAT-NOTES.md): no Fastow
portrait exists on Wikimedia Commons — ethics_cover is the substitute used
(houston_court unused); no McKinsey photo — skilling_mug carries the
Skilling beat. NEVER a fabricated portrait of a real person.

ADAPTATION NOTES (machinery kept from the Lincoln engine):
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
    (screen width = wworld * z). Cluster holds: z~0.43-0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: BANKRUPT on the bankruptcy-court photo (moynihan). The stamp's
    t0 must also appear in SHAKE_TIMES (stamp thud + shake).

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
    enron_hq="enron_hq.jpg", ken_lay="ken_lay.jpg",
    houston_skyline="houston_skyline.jpg", pipeline_finland="pipeline_finland.jpg",
    skilling_mug="skilling_mug.jpg", tickers_sf="tickers_sf.jpg",
    stock_chart="stock_chart.png", ethics_cover="ethics_cover.jpg",
    jpmorgan_tower="jpmorgan_tower.jpg", nyse_floor="nyse_floor.jpg",
    moynihan="moynihan.jpg", bell_office="bell_office.jpg",
    usp_tucson="usp_tucson.jpg", courtroom_milw="courtroom_milw.jpg",
    gas_pipelines="gas_pipelines.jpg").items()}
# No crops: every photo is used whole (no modern intrusions to cut out).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.4  # 1,752 frames; voice 56.37 + 2.03 tail (film 58.4s, in 45-59s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.4-58.4)
CTA_TITLE = "ENRON"   # red serif title
CTA_SUB1 = "THE COMPANY THAT FAKED $74 BILLION"  # the long's title, mono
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
# Layout: hub row y~800 — enron_hq (700w) at (1200,800), ken_lay (600w) at
# (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# gas_pipelines is the background (build_bg), NOT a card — it is NOT in
# LAYOUT (the audit's rope-connectivity hub is enron_hq, not the map).
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("enron_hq", 1200, 800, 700), ("ken_lay", 2400, 800, 600),
    ("houston_skyline", 900, 1900, 600), ("pipeline_finland", 2700, 1900, 600),
    ("skilling_mug", 900, 2700, 500), ("tickers_sf", 2700, 2700, 600),
    ("stock_chart", 900, 3500, 600), ("ethics_cover", 2700, 3500, 500),
    ("jpmorgan_tower", 900, 4300, 550), ("nyse_floor", 2700, 4300, 600),
    ("moynihan", 900, 5100, 600), ("bell_office", 2700, 5100, 550),
    ("usp_tucson", 900, 5900, 600), ("courtroom_milw", 2700, 5900, 550),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: gas_pipelines (1280x670, aspect 1.910) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1600 -> MAP_H = 1600*670/1280
# = 837. Board px, NOT R-multiplied: a map of world width 1600 occupies
# 1600 board px. Covers x 1000-2600, y 235-1072 (centre (1800, 654)) — behind
# the enron_hq+ken_lay hub row, ending above Row A.
MAP_KEY = "gas_pipelines"
MAP_CX, MAP_CY = 1800, 654
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 837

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
    # Map hub background (gas_pipelines, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.43-0.55,
# cx=1800. Final pull-back to full board z=0.30.
# Camera: start on the enron_hq+ken_lay top row + hook z~0.55; glide down;
# punch-in z 0.85-0.92 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43-0.55 (two-
# column clusters need z<=0.55 for both columns to fit fully in frame at
# 1080 wide); pull-back to full board z=0.30 completes at 56.5 (CTA text
# appears at CTA_T 54.4 over the settling board). NEVER FROZEN: drift keys
# ~4s apart.
# Deliberate skips: L3 "Houston" (15.51) is NOT re-punched — houston_skyline
# was punched at its L2 naming (7.30); the Row A cluster hold at 15.0 shows
# it. L9 "Lay" (50.44) is NOT re-punched — ken_lay was punched at its L3
# naming (13.09); the L9 cluster shows the Rows E/F board instead.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: enron_hq+ken_lay top row + hook
     (1.39, 1200, 1224, 0.85, 0),    # enron_hq punch (vanished)
     (2.0, 1200, 1224, 0.86, 0),     # enron_hq hold
     (5.63, 1650, 1000, 0.50, 0),    # L2 pull-back to top row
     (7.30, 900, 2309, 0.88, 0),     # houston punch (Houston)
     (8.0, 900, 2309, 0.89, 0),      # houston hold
     (10.78, 1800, 2100, 0.60, 0),   # L3 glide toward ken_lay
     (13.09, 2400, 1224, 0.85, 0),   # ken_lay punch (Ken)
     (13.7, 2400, 1224, 0.86, 0),    # ken_lay hold
     (15.0, 1800, 2100, 0.43, 0),    # Row A cluster (z 0.43: both columns fully in frame)
     (17.03, 1800, 2500, 0.43, 0),   # L4 drift down at cluster zoom
     (18.62, 900, 3109, 0.88, 0),    # skilling punch (Jeff)
     (19.3, 900, 3109, 0.89, 0),     # skilling hold
     (20.55, 2700, 2309, 0.88, 0),   # pipeline punch (Gas)
     (21.2, 2700, 2309, 0.89, 0),    # pipeline hold
     (23.29, 1800, 2900, 0.55, 0),   # L5 glide toward tickers
     (25.45, 2700, 3109, 0.88, 0),   # tickers punch (mark)
     (26.1, 2700, 3109, 0.89, 0),    # tickers hold
     (29.17, 1800, 3300, 0.55, 0),   # L6 glide toward ethics
     (29.41, 2700, 3909, 0.88, 0),   # ethics punch (Fastow — substitute, no portrait exists)
     (30.1, 2700, 3909, 0.89, 0),    # ethics hold
     (33.0, 2700, 4100, 0.85, 0),    # slow drift down the right column (keeps a rope in frame; never frozen)
     (33.77, 900, 4700, 0.90, 0),    # jpmorgan punch (Chewco)
     (34.4, 900, 4700, 0.91, 0),     # jpmorgan hold
     (37.42, 1800, 3900, 0.50, 0),   # L7 glide toward stock_chart
     (38.49, 900, 3909, 0.88, 0),    # stock_chart punch (ninety)
     (39.1, 900, 3909, 0.89, 0),     # stock_chart hold
     (40.47, 2700, 4724, 0.85, 0),   # nyse punch (while — real business lost money)
     (41.1, 2700, 4724, 0.86, 0),    # nyse hold
     (42.49, 1800, 4700, 0.50, 0),   # L8 glide toward moynihan
     (45.68, 900, 5500, 0.90, 0),    # moynihan punch (bankruptcy — BANKRUPT stamp)
     (46.3, 900, 5500, 0.91, 0),     # moynihan hold
     (46.64, 2700, 5500, 0.90, 0),   # bell_office punch (one — $1.2bn savings)
     (47.3, 2700, 5500, 0.91, 0),    # bell_office hold
     (50.44, 1800, 5800, 0.43, 0),   # L9 cluster Rows E/F
     (51.99, 2700, 6291, 0.92, 0),   # courtroom punch (Skilling)
     (52.5, 2700, 6291, 0.93, 0),    # courtroom hold
     (53.04, 900, 6300, 0.90, 0),    # usp punch (twenty-four — 24 years)
     (53.7, 900, 6300, 0.91, 0),     # usp hold
     (54.4, 1800, 5800, 0.43, 0),    # Row E/F cluster (CTA text appears at 54.4)
     (56.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (58.4, 1800, 3200, 0.30, 0),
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
# Tag 1 dx=+80 keeps the hook tag in frame while the camera glides from the
# opening wide (anchor at screen x=210 at t=0). No two tags are alive at
# once (each lives 3.5s; gaps between t0s are >= 0.53s after the previous
# tag's fade — tag 6 at 33.77 vs the Fastow tag faded at 33.41, tag 8 at
# 46.64 vs tag 7 faded at 41.99, tag 9 at 53.04 vs tag 8 faded at 50.14).
TAGS = [
        ("enron_hq", "$74 BILLION VANISHED", 0.0, "below1", 80),
        ("houston_skyline", "HOUSTON · TEXAS", 7.30, "below1", 0),
        ("ken_lay", "KEN LAY · FOUNDER", 13.09, "below1", 0),
        ("skilling_mug", "JEFF SKILLING", 18.62, "below1", 0),
        ("tickers_sf", "MARK TO MARKET", 25.45, "below1", 0),
        ("ethics_cover", "ANDY FASTOW · CFO", 29.41, "below1", 0),
        ("jpmorgan_tower", "CHEWCO · LJM · RAPTOR", 33.77, "below1", 0),
        ("stock_chart", "$90.75", 38.49, "below1", 0),
        ("bell_office", "$1.2 BILLION WIPED OUT", 46.64, "below1", 0),
        ("usp_tucson", "24 YEARS", 53.04, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the enron_hq hub to every photo — the
# rail is the spoke distributor (enron_hq -> rail spoke, rail -> Row A,
# chains down each column, one cross-link at Row A, enron_hq -> ken_lay
# opening rope). Direct centre-to-centre spokes were rejected: they would
# cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # enron_hq -> ken_lay
    ((1200, 1047), (1200, 1320), 0.0, 1.2),     # enron_hq -> rail
    ((900, 1320), (900, 1661), 5.63, 1.2),      # rail -> houston
    ((2700, 1320), (2700, 1686), 17.03, 1.2),   # rail -> pipeline
    ((900, 2139), (900, 2408), 17.03, 1.2),     # houston -> skilling
    ((900, 2992), (900, 3295), 23.29, 1.2),     # skilling -> stock_chart
    ((900, 3705), (900, 4080), 29.17, 1.2),     # stock_chart -> jpmorgan
    ((900, 4520), (900, 4861), 42.49, 1.2),     # jpmorgan -> moynihan
    ((900, 5339), (900, 5738), 50.44, 1.2),     # moynihan -> usp
    ((2700, 2114), (2700, 2517), 23.29, 1.2),   # pipeline -> tickers
    ((2700, 2883), (2700, 3135), 29.17, 1.2),   # tickers -> ethics
    ((2700, 3865), (2700, 3910), 37.42, 1.2),   # ethics -> nyse
    ((2700, 4690), (2700, 4804), 42.49, 1.2),   # nyse -> bell_office
    ((2700, 5396), (2700, 5703), 50.44, 1.2),   # bell_office -> courtroom
    ((1214, 1900), (2386, 1900), 17.03, 1.2),   # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: enron_hq (hub), ken_lay, stock_chart, moynihan.
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 200, 1.39, 0.5),    # enron_hq hub (vanished)
    ((2400, 800), 260, 320, 13.09, 0.5),   # ken_lay (Ken)
    ((900, 3500), 260, 160, 38.49, 0.5),    # stock_chart (ninety)
    ((900, 5100), 260, 190, 45.68, 0.5),    # moynihan (bankruptcy)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1985" at L3 (spoken "nineteen" 11.68), "1990" at L4
# (spoken "nineteen" 17.12), "1992" at L5 (spoken "nineteen" 23.38),
# "2001" at L8 (spoken "two" 43.59). ~2.5s each.
YEAR_CARDS = [(11.38, 13.88, "1985"), (16.82, 19.32, "1990"),
              (23.08, 25.58, "1992"), (43.29, 45.79, "2001")]
# ---------- shared geometry (draw + audit use the same functions) ----------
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
    # either photo column). P1 "SHAREHOLDER VALUE LOST" is the fact
    # clarification for the hook number: $74bn is shareholder value lost,
    # not cash stolen (FACT-NOTES #1). P1 sits at y=280, above the hub row,
    # so it is visible in the opening frame and stays clear of every
    # YEAR_CARD box (audit gate h) and of ken_lay (top 416; P1 bottom 410).
    add(make_paper([('SHAREHOLDER VALUE', 36), ('LOST', 36)], 900, 260), 1800, 280, 0, 0.0, "make_paper", 900, 260)
    add(make_paper([('THE GAS BANK', 36)], 650, 220), 1800, 3050, 0, 17.03, "make_paper", 650, 220)
    add(make_paper([('HUNDREDS OF', 36), ('PARTNERSHIPS', 36)], 700, 260), 1800, 3600, 0, 29.17, "make_paper", 700, 260)
    add(make_paper([('CHAPTER 11', 36)], 550, 220), 1800, 5900, 0, 42.49, "make_paper", 550, 220)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["enron_hq"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["enron_hq"]["h"])
    add(make_card(IMG["ken_lay"], 600), 2400, 800, 2, 10.78, "make_card", 600, PHOTO["ken_lay"]["h"])
    add(make_card(IMG["houston_skyline"], 600), 900, 1900, 2, 5.63, "make_card", 600, PHOTO["houston_skyline"]["h"])
    add(make_card(IMG["pipeline_finland"], 600), 2700, 1900, -2, 17.03, "make_card", 600, PHOTO["pipeline_finland"]["h"])
    add(make_card(IMG["skilling_mug"], 500), 900, 2700, 2, 17.03, "make_card", 500, PHOTO["skilling_mug"]["h"])
    add(make_card(IMG["tickers_sf"], 600), 2700, 2700, -2, 23.29, "make_card", 600, PHOTO["tickers_sf"]["h"])
    add(make_card(IMG["stock_chart"], 600), 900, 3500, 2, 37.42, "make_card", 600, PHOTO["stock_chart"]["h"])
    add(make_card(IMG["ethics_cover"], 500), 2700, 3500, -2, 29.17, "make_card", 500, PHOTO["ethics_cover"]["h"])
    add(make_card(IMG["jpmorgan_tower"], 550), 900, 4300, 2, 29.17, "make_card", 550, PHOTO["jpmorgan_tower"]["h"])
    add(make_card(IMG["nyse_floor"], 600), 2700, 4300, -2, 37.42, "make_card", 600, PHOTO["nyse_floor"]["h"])
    add(make_card(IMG["moynihan"], 600), 900, 5100, 2, 42.49, "make_card", 600, PHOTO["moynihan"]["h"])
    add(make_card(IMG["bell_office"], 550), 2700, 5100, -2, 42.49, "make_card", 550, PHOTO["bell_office"]["h"])
    add(make_card(IMG["usp_tucson"], 600), 900, 5900, 2, 50.44, "make_card", 600, PHOTO["usp_tucson"]["h"])
    add(make_card(IMG["courtroom_milw"], 550), 2700, 5900, -2, 50.44, "make_card", 550, PHOTO["courtroom_milw"]["h"])
    # One stamp, on the bankruptcy-court photo, never a body. Persists.
    return [(make_stamp("BANKRUPT"), (900, 5100), -12, 45.68, None)]  # moynihan — Enron filed for bankruptcy there

SHAKE_TIMES = (45.68,)  # stamp slam: BANKRUPT (bankruptcy); shake 0.35 s, RGB split 0.2 s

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
