"""Thermopylae — SHORT (vertical 9:16). Second doc short after the Lincoln
pilot (format approved by the user 2026-12-06 — copy the proven pattern).

Forked from projects/shorts-lincoln/board_engine.py (the topic-agnostic
template). ONE continuous camera over one 3600x6400 board world (9:16
exactly — compact, no strips), typewriter tags, red rope network, KILLED
stamp, YEAR_CARD, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/thermopylae-s1/
BEAT-NOTES.md (2026-12-06). Voice 50.48s, film DUR 52.5s = 1,575 frames.
14 photos, each once; campaign_map is the feathered background map, not a
card. ONE YEAR_CARD (480 BC at L3), ONE stamp (KILLED on kolonos, the place
photo — never a body). No army number is given anywhere (Herodotus's figures
are flagged INFLATED, FACT-NOTES #27); Ephialtes-for-a-reward follows
Herodotus only (#17); "three days" follows the long's framing (#9). The 400
Thebans are left out (they surrendered, #24); no "molon labe" (attributed to
Plutarch, not used). Leonidas has NO portrait from life — leonidas_head is
an uncertain-attribution marble, NEVER presented as a portrait; Ephialtes has
no portrait anywhere (name card only).

ADAPTATION NOTES (machinery kept from the Lincoln template):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg converts the map with .convert("L").
 3. On-screen photo width = wworld * z.
 4. Cards appear at LINE starts (not trigger words) so each punch-in lands
    on a fully opaque photo. Camera punch keys land ON the trigger word;
    a short hold key follows each fast punch so the tag types while the
    camera is still on the photo.
 5. Tags: anchor = photo centre; the tag box is computed from the CURRENT
    camera at draw time (slot below1/below2/above, photo screen half-height
    + 20/80px). Type at 22 chars/s, fade at t0+3.5. Font Courier Prime Bold
    38. A tag box counts only when ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the map +
    vertical chains down each column (each photo linked to the one above
    it) + one cross-link at Row A. Every rope draws progressively on its
    photo's beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: KILLED on PLACE photos only, never bodies. Each stamp's t0
    must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any army number, any portrait presented as Leonidas
from life, any portrait of Ephialtes (none exists). Tags type at 22 chars/s.
No child, no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    helmet="helmet.jpg", hoplite_vase="hoplite_vase.jpg",
    xerxes="xerxes.jpg", pass_1890s="pass_1890s.jpg",
    hotspring="hotspring.jpg", leonidas_head="leonidas_head.jpg",
    monument="monument.jpg", archers="archers.jpg",
    persian_guards="persian_guards.jpg", coastline="coastline.jpg",
    thespians="thespians.jpg", kolonos="kolonos.jpg",
    epitaph="epitaph.jpg", sparta_ruins="sparta_ruins.jpg",
    campaign_map="campaign_map.png").items()}
# No crops: no photo in this set carries unwanted modern content at its
# edges. PHOTO heights below are measured from the real image aspect.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 52.5  # 1,575 frames; voice 50.48 + 2.02 tail (film 52.5s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (48.5-52.5)
CTA_TITLE = "THERMOPYLAE"   # red serif title
CTA_SUB1 = "THE THREE HUNDRED WHO HELD THE WORLD"  # the long's thesis, mono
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
# Layout: hub row y~800 — helmet (700w) at (1200,800), hoplite_vase
# (500w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5950.
# campaign_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is the helmet, not the map). World
# heights h are measured from the real image aspect.
LAYOUT = [
    ("helmet", 1200, 800, 700), ("hoplite_vase", 2400, 800, 500),
    ("xerxes", 900, 1900, 500), ("pass_1890s", 2700, 1900, 600),
    ("hotspring", 900, 2700, 600), ("leonidas_head", 2700, 2700, 450),
    ("monument", 900, 3550, 600), ("archers", 2700, 3550, 500),
    ("persian_guards", 900, 4350, 600), ("coastline", 2700, 4350, 600),
    ("thespians", 900, 5150, 600), ("kolonos", 2700, 5150, 600),
    ("epitaph", 900, 5950, 600), ("sparta_ruins", 2700, 5950, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: campaign_map (822x1000, aspect 0.822) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1500 -> MAP_H = 1500*1000/822
# = 1825. Board px, NOT R-multiplied: a map of world width 1500 occupies
# 1500 board px. Covers x 1050-2550, y 150-1975 (centre (1800, 1062)) —
# behind the helmet+hoplite hub row, ending below Row A. Wide enough that
# the map still covers >=20% of the frame at the z=0.44 cluster zoom
# (the (d) Greece check) — a 1300-wide map only reached 19.2% there.
MAP_KEY = "campaign_map"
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
    # Map hub background (campaign_map, feathered behind the top area).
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
# Camera: start on the helmet+hoplite top row + hook z~0.55; glide down;
# punch-in z 0.72-0.98 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.43 for both columns to fit fully in frame at 1080
# wide); pull-back to full board z=0.30 completes at 50.5 (CTA text appears
# at CTA_T over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate skips: L7 "Leonidas" (37.18) is NOT re-punched — Leonidas was
# punched at its L5 naming; L9 re-names no one new (the epitaph is the
# image). The monument punch at 23.51 (second "Spartans") is the Sparta
# picture for L5. The year-card glide (8.46) holds the map through the
# "Greece" word (11.76) before the pass punch.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.82, 1200, 1224, 0.85, 0),    # helmet punch (stayed)
     (1.5, 1200, 1224, 0.86, 0),     # helmet hold
     (2.6, 1800, 1000, 0.55, 0),     # pull back (their stand outlived...)
     (4.6, 1800, 1050, 0.56, 0),     # drift
     (6.12, 2400, 1200, 0.90, 0),    # hoplite_vase punch (Spartans)
     (6.8, 2400, 1200, 0.91, 0),     # hoplite hold
     (8.46, 1800, 1062, 0.55, 0),    # map glide for year card (480 BC)
     (10.32, 900, 2300, 0.90, 0),    # xerxes punch (Xerxes)
     (11.0, 900, 2300, 0.91, 0),     # xerxes hold
     (11.76, 1800, 1900, 0.44, 0),   # map+Row A cluster (Greece) — z 0.44 keeps both columns fully in frame
     (13.5, 1800, 1950, 0.44, 0),    # drift (greatest army...)
     (15.84, 2700, 2324, 0.85, 0),   # pass_1890s punch (Thermopylae)
     (17.2, 900, 3124, 0.85, 0),     # hotspring punch (Gates)
     (17.9, 900, 3124, 0.86, 0),     # hotspring hold
     (19.9, 2000, 2400, 0.60, 0),    # arc toward Leonidas via the pass (keeps a photo + the rail in frame)
     (20.72, 2700, 3067, 0.98, 0),   # leonidas_head punch (Leonidas)
     (21.4, 2700, 3067, 0.99, 0),    # leonidas hold
     (23.51, 900, 4050, 0.72, 0),    # monument punch (Spartans - Sparta)
     (24.2, 900, 4050, 0.73, 0),     # monument hold
     (26.35, 1800, 4200, 0.43, 0),   # L6 cluster Rows C/D (cy 4200: Row A centres off-frame at the top)
     (28.72, 900, 4774, 0.85, 0),    # persian_guards punch (Medes)
     (29.4, 900, 4774, 0.86, 0),     # persian hold
     (30.15, 2700, 3950, 0.90, 0),   # archers punch (Immortals)
     (30.8, 2700, 3950, 0.91, 0),    # archers hold
     (31.63, 1800, 4200, 0.43, 0),   # L7 cluster Rows C/D (cy 4200: Row A centres off-frame at the top)
     (34.0, 1800, 4180, 0.44, 0),    # L7 drift
     (35.13, 2700, 4774, 0.85, 0),   # coastline punch (mountain path)
     (35.8, 2700, 4774, 0.86, 0),    # coastline hold
     (37.18, 1800, 4700, 0.43, 0),   # glide to cluster (Leonidas sent the rest away)
     (38.97, 1800, 5300, 0.43, 0),   # L8 cluster Rows E/F
     (40.51, 900, 5574, 0.85, 0),    # thespians punch (Thespians)
     (41.2, 900, 5574, 0.86, 0),     # thespians hold
     (42.86, 2700, 5574, 0.85, 0),   # kolonos punch (Kolonos) + KILLED stamp
     (43.5, 2700, 5574, 0.86, 0),    # kolonos hold
     (43.92, 900, 6374, 0.85, 0),    # epitaph punch (Go tell...)
     (44.6, 900, 6374, 0.86, 0),     # epitaph hold
     (46.0, 1800, 5800, 0.43, 0),    # L9 cluster Rows E/F (epitaph quote paper)
     (48.5, 1800, 5800, 0.43, 0),    # hold the cluster through CTA_T
     (50.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (52.5, 1800, 3200, 0.30, 0),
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
# Tag 4 dx=-100 keeps the tag in frame while the camera whips from the
# pass punch to the hotspring punch (tag box is full-width from t0,
# centred on the anchor photo). Tag 5 t0 is "Gates" (17.2, its punch) —
# "Hot" (16.92) lands mid-whip, so the tag types once the camera settles.
# Tag 8 anchors coastline (the mountain ground that stands in for the
# Anopaea path — Ephialtes has no portrait anywhere, name card only).
# Every t0 is an exact word start in voice/words.json.
TAGS = [
        ("helmet", "THREE HUNDRED", 0.0, "below1", 0),
        ("hoplite_vase", "THREE DAYS", 5.49, "below1", 0),
        ("xerxes", "XERXES OF PERSIA", 10.32, "below1", 0),
        ("pass_1890s", "THERMOPYLAE", 15.84, "below1", -100),
        ("hotspring", "THE HOT GATES", 17.2, "below1", 0),
        ("leonidas_head", "LEONIDAS", 20.72, "below1", 0),
        ("archers", "THE IMMORTALS", 30.15, "below1", 0),
        ("coastline", "EPHIALTES", 32.41, "below1", 0),
        ("thespians", "SEVEN HUNDRED THESPIANS", 40.51, "below1", 0),
        ("kolonos", "KOLONOS", 42.86, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the helmet hub to every photo — the rail
# is the spoke distributor (helmet -> rail spoke, rail -> Row A, chains down
# each column, one cross-link at Row A, helmet -> hoplite opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2136, 800), 0.0, 1.2),       # helmet -> hoplite_vase (the three hundred)
    ((1200, 1116), (1200, 1320), 0.0, 1.2),     # helmet -> rail
    ((900, 1320), (900, 1509), 8.46, 1.2),      # rail -> xerxes
    ((2700, 1320), (2700, 1735), 15.16, 1.2),   # rail -> pass_1890s
    ((900, 2291), (900, 2461), 15.16, 1.2),     # xerxes -> hotspring
    ((2700, 2065), (2700, 2285), 19.74, 1.2),   # pass_1890s -> leonidas_head (draws on the arc in, t0 'abreast')
    ((900, 2939), (900, 3311), 20.72, 1.2),     # hotspring -> monument
    ((2700, 3115), (2700, 3203), 26.35, 1.2),   # leonidas_head -> archers
    ((900, 3789), (900, 4136), 26.35, 1.2),     # monument -> persian_guards
    ((2700, 3897), (2700, 4111), 26.35, 1.2),   # archers -> coastline
    ((900, 4564), (900, 4911), 38.97, 1.2),     # persian_guards -> thespians
    ((2700, 4589), (2700, 4951), 38.97, 1.2),   # coastline -> kolonos
    ((900, 5389), (900, 5737), 43.92, 1.2),     # thespians -> epitaph
    ((2700, 5349), (2700, 5737), 43.92, 1.2),   # kolonos -> sparta_ruins
    ((1164, 1900), (2386, 1900), 15.16, 1.2),   # cross-link Row A
    ((1214, 2700), (2461, 2700), 20.72, 1.2),   # cross-link Row B (keeps red in frame on the Leonidas->monument glide)
    ((1214, 5150), (2386, 5150), 38.97, 1.2),   # cross-link Row E (keeps red in frame on the thespians->kolonos glide)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: helmet (hub), xerxes, leonidas_head, kolonos (KILLED stamp
# site), epitaph. Each draws on its narration beat (t0 = the naming word
# start).
ELLS = [
    ((1200, 800), 300, 340, 0.82, 0.5),    # helmet hub (stayed)
    ((900, 1900), 260, 380, 10.32, 0.5),   # xerxes (Xerxes)
    ((2700, 2700), 220, 400, 20.72, 0.5),  # leonidas_head (Leonidas)
    ((2700, 5150), 280, 200, 42.86, 0.5),  # kolonos (Kolonos)
    ((900, 5950), 280, 220, 43.92, 0.5),   # epitaph (Go tell...)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. ONE distinct year in this short: "480 BC" at L3 (spoken
# "four" 8.57, "Christ" ends 10.15). Card 8.46-11.0 covers it. ~2.5s.
YEAR_CARDS = [(8.46, 11.0, "480 BC")]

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
    # either photo column). The epitaph quote paper is 900 wide (four
    # lines) — it fits the middle gap (1350-2250 clears both columns).
    add(make_paper([('THREE DAYS', 36)], 400, 200), 1800, 1550, 0, 5.49, "make_paper", 400, 200)
    add(make_paper([('TEN THOUSAND', 36)], 500, 220), 1800, 3050, 0, 26.35, "make_paper", 500, 220)
    add(make_paper([('SEVEN HUNDRED', 36)], 500, 220), 1800, 4750, 0, 38.97, "make_paper", 500, 220)
    add(make_paper([('GO TELL THE SPARTANS,', 36), ('STRANGER PASSING BY,', 36),
                    ('THAT HERE, OBEDIENT', 36), ('TO THEIR LAWS, WE LIE.', 36)],
                   900, 340), 1800, 6150, 0, 43.92, "make_paper", 900, 340)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["helmet"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["helmet"]["h"])
    add(make_card(IMG["hoplite_vase"], 500), 2400, 800, 2, 0.0, "make_card", 500, PHOTO["hoplite_vase"]["h"])
    add(make_card(IMG["xerxes"], 500), 900, 1900, 2, 8.46, "make_card", 500, PHOTO["xerxes"]["h"])
    add(make_card(IMG["pass_1890s"], 600), 2700, 1900, -2, 15.16, "make_card", 600, PHOTO["pass_1890s"]["h"])
    add(make_card(IMG["hotspring"], 600), 900, 2700, 2, 15.16, "make_card", 600, PHOTO["hotspring"]["h"])
    add(make_card(IMG["leonidas_head"], 450), 2700, 2700, -2, 20.72, "make_card", 450, PHOTO["leonidas_head"]["h"])
    add(make_card(IMG["monument"], 600), 900, 3550, 2, 20.72, "make_card", 600, PHOTO["monument"]["h"])
    add(make_card(IMG["archers"], 500), 2700, 3550, -2, 26.35, "make_card", 500, PHOTO["archers"]["h"])
    add(make_card(IMG["persian_guards"], 600), 900, 4350, 2, 26.35, "make_card", 600, PHOTO["persian_guards"]["h"])
    add(make_card(IMG["coastline"], 600), 2700, 4350, -2, 26.35, "make_card", 600, PHOTO["coastline"]["h"])
    add(make_card(IMG["thespians"], 600), 900, 5150, 2, 38.97, "make_card", 600, PHOTO["thespians"]["h"])
    add(make_card(IMG["kolonos"], 600), 2700, 5150, -2, 38.97, "make_card", 600, PHOTO["kolonos"]["h"])
    add(make_card(IMG["epitaph"], 600), 900, 5950, 2, 43.92, "make_card", 600, PHOTO["epitaph"]["h"])
    add(make_card(IMG["sparta_ruins"], 600), 2700, 5950, -2, 43.92, "make_card", 600, PHOTO["sparta_ruins"]["h"])
    # ONE stamp, on a PLACE photo (the hill of Kolonos), never a body.
    # It persists to the end of the film.
    return [(make_stamp("KILLED"), (2700, 5150), -12, 42.86, None)]    # Kolonos — the last stand

SHAKE_TIMES = (42.86,)  # stamp slam: KILLED on Kolonos (Kolonos named); shake 0.35 s, RGB split 0.2 s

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
