"""Carlton Cannes Heist — SHORT (vertical 9:16, #46 of 51).

Forked from the Tiger Woods vertical short engine
(projects/shorts-tiger-woods/board_engine.py). ONE continuous camera over
one 3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from projects/shorts-carlton-cannes/ (BEAT-NOTES.md +
STATE.md). Voice 56.19s, film DUR 58.2s = 1,746 frames. 9 photos, each
once; cannes_map is the feathered background map, not a card. Three
papers (L6 "$53 MILLION / FIRST ESTIMATE", L7 "EUR 103 MILLION /
BIGGEST IN FRANCE", L8 "EUR 1M REWARD / NEVER CLAIMED"). ONE year card
(2013). Two stamps (BIGGEST on the L7 paper, NEVER FOUND on the L8
paper). NO KILLED stamps — no one was killed or hurt in this story.

LEGEND vs EVIDENCE (standing rule): the doors photo is a real French
double door (Versailles), used as the French-doors object picture — it is
never captioned as the Carlton's own doors. The diamonds photo is a real
jewellery-display case (Hong Kong auction), the exhibition picture — never
captioned as the Leviev show itself. The prison photo is a real former
Swiss prison (Solothurn), the place picture for "escaped from a Swiss
prison" — no person is shown, no named suspect is ever presented as the
thief. The Pink Panthers link stays attributed ("Some blamed"), never
stated as fact. No CCTV stills, no footage, no generated face for the
thief — his identity was never established.

ADAPTATION NOTES (machinery kept from the Tiger engine):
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
    (screen width = wworld * z). Cluster holds: z~0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: verdict stamps on papers only, never bodies. Each stamp's t0
    must also appear in SHAKE_TIMES (stamp thud + shake).

KNOWN DEVIATIONS (named, not hidden):
 - L1 "Cannes" (5.08) is a MAP beat — the (d) check verifies the Cannes
   map covers >=20% of the frame at 5.23 (46% in the carlton punch
   framing); the croisette photo is the hub-row picture for Cannes and
   gets its own punch at 5.97.
 - The croisette punch lands at 5.97, not on "Cannes" (5.08) — the hook
   tag ("$136 MILLION IN DIAMONDS", t0=1.92) lives until 5.92, and the
   camera cannot leave the carlton punch until it dies (t2). The
   croisette photo is on screen for the whole "in Cannes" sentence.
 - Tag 7 ("$53 MILLION") uses dx=+10 — in the L7 cluster framing the
   police photo sits at screen x=144 and a centred tag would start at
   x=-3 (off-frame); dx=+10 keeps it in frame (x0=7).
 - Tag 8 is "EUR 103 MILLION" at 38.26 ("hundred"), not "BIGGEST IN
   FRANCE" at 40.18 — it types exactly as the total is spoken, and a tag
   at 40.18 would still be alive when the camera snaps to the lloyds
   punch at 42.75 (t2). "Biggest" is carried by the BIGGEST stamp on
   the L7 paper at 40.18.
 - The prison card appears at 47.8 ("found", previous word) — its punch
   lands at 48.57, <0.45s after its line start (48.62), so the card must
   be fully opaque first.
 - The doors glide lands at 14.4, not at the L3 line start (12.07) —
   tag 3 ("THE LEVIEV DIAMONDS", t0=10.35) lives until 14.35 and the
   camera cannot leave the diamonds punch until it dies (t2).
 - The ring snap lands at 25.5 — tag 5 ("72 PIECES", t0=21.5) lives
   until 25.5. The ring punch lands on "ring" (26.34).
 - The prison snap lands at 48.05, not 48.57 — the NEVER FOUND stamp
   slams at 47.8 and the old 47.0-48.57 glide dragged the paper (and the
   stamp) half off-frame at the slam moment (proof frame 48.0). The
   camera now holds the L8 cluster through 48.0 so the stamp lands in
   full frame, then snaps to the prison punch.
 - HOLD + 0.05s SNAP RULE (audit round 1): a slow cross-column glide
   while a tag is alive drags the tag off-frame mid-life (t2) and can
   cross the empty middle gap with no photo on screen (b)/(l). Every
   cross-column move is therefore a hold key at the tag's death time
   followed by a 0.05s snap. No slow glide crosses columns.
 - Tag 2 uses dx=-20 and tag 8 uses dx=-60 — centred on their anchors
   in the top-row / L7-cluster framings they run off the right frame
   edge (16px / 49px); the shifts keep them in frame.
 - L6 cluster cy is 3200 (not 2950) — at 2950 the hub-row photos peek
   half on-screen at the top of the frame and fail (f).
 - The L6 cluster snap lands at 30.39 — tag 6 ("55-CARAT RING",
   t0=26.34) lives until 30.34.
 - The lloyds punch is a snap at 42.75 (0.05s before "insurers" 42.8) —
   tag 8 ("EUR 103 MILLION", t0=38.26) dies at 42.26 and the punch
   framing must be settled for the (d) check at 42.95.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
CCTV still, any fake photograph of a real person, any generated face for
the thief. Tags type at 22 chars/s. No child, no blood close-up, no
bodies, no gore, no sexual detail. No KILLED stamps — nobody was killed
or hurt.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    carlton="carlton.jpg", croisette="croisette.jpg",
    diamonds="diamonds.jpg", doors="doors.jpg",
    briefcase="briefcase.jpg", ring="ring.jpg",
    police="police.jpg", lloyds="lloyds.jpg",
    prison="prison.jpg",
    cannes_map="cannes_map.jpg").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.2  # 1,746 frames; voice 56.19 + 2.01 tail (film 58.2s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.2-58.2)
CTA_TITLE = "CARLTON CANNES"   # red serif title (942px, margins 69px)
CTA_SUB1 = "$136 MILLION IN DIAMONDS"  # mono (576px)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (839px, spoken in L9 + on screen)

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
# Layout: hub row y~800 — carlton (700w) at (1200,800), croisette (600w)
# at (2400,800); two columns x=900 / x=2700, rows y 1900-4400.
# cannes_map is the background (build_bg), NOT a card — it is NOT in
# LAYOUT (the audit's rope-connectivity hub is carlton, not the map).
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("carlton", 1200, 800, 700), ("croisette", 2400, 800, 600),
    ("diamonds", 900, 1900, 500), ("doors", 2700, 1900, 500),
    ("briefcase", 900, 2700, 600), ("ring", 2700, 2700, 500),
    ("police", 900, 3600, 500), ("lloyds", 2700, 3600, 500),
    ("prison", 900, 4400, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: cannes_map (OpenStreetMap tiles z14 around Cannes, lat 43.5528
# lon 7.0174, 3x3 tiles, dark marker at the centre) feathered behind the
# top area, like the longs' build_bg maps.
# MAP_W=1600 -> MAP_H = 1600 (square). Board px, NOT R-multiplied: a map
# of world width 1600 occupies 1600 board px. Covers x 1000-2600,
# y 92-1692 (centre (1800, 892)) — behind the carlton+croisette hub row,
# ending above Row A.
MAP_KEY = "cannes_map"
MAP_CX, MAP_CY = 1800, 892
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 92, 1600, 1600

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
    # Map hub background (cannes_map, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.44, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the carlton+croisette top row + hook z~0.55; punch
# carlton on "diamonds" (1.92), croisette at 5.97 (tag 1 lives until
# 5.92); top-row hold for the L2 map beat + 2013 year card (8.21-10.71);
# punch diamonds on "diamonds" (10.35), doors glide 14.4 (tag 3 lives
# until 14.35) punch on "French" (15.5); briefcase glide 19.55 (tag 4
# lives until 19.5) punch on "briefcase" (20.77); ring glide 25.55 (tag
# 5 lives until 25.5) punch on "ring" (26.34); L6 cluster snap 30.39
# (tag 6 lives until 30.34), police punch on "police" (32.49); L7
# cluster snap 35.17; L8 cluster snap 41.96, lloyds punch 42.75
# ("insurers" 42.8), back to L8 cluster 45.45 ("reward"); prison punch
# snap 48.57, punch key on "prison" (51.55); pull-back to full board
# z=0.30 completes at 56.5 (CTA text appears at CTA_T 54.2 over the
# settling board). NEVER FROZEN: drift keys ~4s apart.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: carlton+croisette hub row + hook
     (1.92, 1200, 1224, 0.85, 0),    # carlton punch ("diamonds")
     (2.5, 1200, 1224, 0.86, 0),     # carlton hold
     (4.0, 1200, 1210, 0.87, 0),     # carlton drift
     (5.92, 1200, 1210, 0.87, 0),    # carlton hold (tag 1 dies 5.92)
     (5.97, 2400, 1224, 0.85, 0),    # 0.05s snap to croisette punch
     (6.83, 1650, 1050, 0.50, 0),    # 0.05s snap to top-row pull-back (L2 map beat)
     (8.0, 1650, 1050, 0.50, 0),     # top-row hold (Cannes map + hub row, 2013 year card)
     (10.01, 1650, 1050, 0.50, 0),   # top-row hold (tag 2 dies 10.01)
     (10.06, 900, 2300, 0.90, 0),    # 0.05s snap to diamonds punch
     (10.35, 900, 2300, 0.90, 0),    # diamonds punch ("diamonds" — Leviev)
     (11.0, 900, 2300, 0.91, 0),     # diamonds hold
     (14.35, 900, 2300, 0.91, 0),    # diamonds hold (tag 3 dies 14.35)
     (14.4, 2700, 2300, 0.90, 0),    # 0.05s snap to doors
     (15.5, 2700, 2300, 0.90, 0),    # doors punch ("French")
     (16.1, 2700, 2300, 0.91, 0),    # doors hold
     (19.5, 2700, 2300, 0.91, 0),     # doors hold (tag 4 dies 19.5)
     (19.55, 900, 3100, 0.90, 0),    # 0.05s snap to briefcase
     (20.77, 900, 3100, 0.90, 0),    # briefcase punch ("briefcase")
     (21.4, 900, 3100, 0.91, 0),     # briefcase hold
     (25.45, 900, 3100, 0.91, 0),    # briefcase hold (tag 5 dies 25.5)
     (25.5, 2700, 3100, 0.90, 0),    # 0.05s snap to ring
     (26.34, 2700, 3100, 0.90, 0),   # ring punch ("ring")
     (27.0, 2700, 3100, 0.91, 0),    # ring hold
     (30.34, 2700, 3100, 0.91, 0),   # ring hold (tag 6 dies 30.34)
     (30.39, 1800, 3200, 0.44, 0),   # 0.05s snap to L6 cluster (cy 3200 keeps the hub row out of frame)
     (31.5, 1800, 3220, 0.44, 0),    # L6 cluster drift (police + $53M paper + ring)
     (32.44, 900, 4000, 0.90, 0),    # snap to police punch
     (32.49, 900, 4000, 0.90, 0),    # police punch ("police")
     (33.1, 900, 4000, 0.91, 0),     # police hold
     (34.5, 900, 3990, 0.91, 0),     # police drift
     (35.17, 1800, 3800, 0.44, 0),   # snap to L7 cluster (tag 7 survives on police, dx=+10)
     (37.0, 1800, 3820, 0.44, 0),    # L7 cluster drift
     (39.0, 1800, 3820, 0.44, 0),    # L7 cluster hold (EUR 103M paper + ring)
     (41.96, 1800, 4300, 0.44, 0),   # snap to L8 cluster (tag 8 survives on ring)
     (42.75, 2700, 4000, 0.90, 0),   # snap to lloyds punch (tag 8 dies 42.26)
     (42.8, 2700, 4000, 0.90, 0),    # lloyds punch ("insurers")
     (43.4, 2700, 4000, 0.91, 0),    # lloyds hold
     (44.5, 2700, 3990, 0.91, 0),    # lloyds drift
     (45.45, 1800, 4300, 0.44, 0),   # snap back to L8 cluster ("reward")
     (47.0, 1800, 4320, 0.44, 0),    # L8 cluster drift
     (48.0, 1800, 4320, 0.44, 0),    # L8 cluster hold (NEVER FOUND stamp slams at 47.8 in full frame)
     (48.05, 900, 4800, 0.90, 0),   # 0.05s snap to prison punch (stamp settled; prison card 97% opaque)
     (51.55, 900, 4800, 0.90, 0),    # prison punch ("prison")
     (52.2, 900, 4800, 0.91, 0),     # prison hold
     (53.5, 900, 4790, 0.91, 0),     # prison drift
     (54.15, 1800, 3200, 0.30, 0),   # pull-back to full board (CTA text over the settling board)
     (56.5, 1800, 3200, 0.30, 0),
     (58.2, 1800, 3200, 0.30, 0),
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
# Tag 7 uses dx=+10 (see KNOWN DEVIATIONS). Tag 8 is "EUR 103 MILLION"
# at 38.26, not "BIGGEST IN FRANCE" at 40.18 (see KNOWN DEVIATIONS).
TAGS = [
        ("carlton", "$136 MILLION IN DIAMONDS", 1.92, "below1", 0),
        ("croisette", "CANNES, FRANCE", 6.01, "below1", -20),
        ("diamonds", "THE LEVIEV DIAMONDS", 10.35, "below1", 0),
        ("doors", "FRENCH DOORS", 15.5, "below1", 0),
        ("briefcase", "72 PIECES", 21.5, "below1", 0),
        ("ring", "55-CARAT RING", 26.34, "below1", 0),
        ("police", "$53 MILLION", 33.45, "below1", 10),
        ("ring", "EUR 103 MILLION", 38.26, "below1", -60),
        ("prison", "PINK PANTHERS", 49.21, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the carlton hub to every photo — the
# rail is the spoke distributor (hub -> rail spoke, rail -> Row A, chains
# down each column, one cross-link at Row A, hub -> croisette opening
# rope). Direct centre-to-centre spokes were rejected: they would cross
# every intermediate photo in the columns. Every rope draws progressively
# on its photo's narration beat (t0 = the later of the two photos it
# joins). du 1.2. Endpoints sit on photo rect edges (border 14) so the
# audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # carlton -> croisette (the hotel + the town)
    ((1200, 1116), (1200, 1320), 0.0, 1.2),     # carlton -> rail
    ((2400, 1005), (2400, 1320), 0.0, 1.2),     # croisette -> rail
    ((900, 1320), (900, 1698), 6.88, 1.2),      # rail -> diamonds
    ((2700, 1320), (2700, 1719), 12.07, 1.2),   # rail -> doors
    ((900, 2102), (900, 2486), 17.82, 1.2),     # diamonds -> briefcase
    ((2700, 2081), (2700, 2503), 23.04, 1.2),   # doors -> ring
    ((900, 2914), (900, 3432), 29.47, 1.2),     # briefcase -> police
    ((2700, 2897), (2700, 3166), 42.01, 1.2),   # ring -> lloyds
    ((900, 3768), (900, 4186), 47.8, 1.2),      # police -> prison
    ((1164, 1900), (2436, 1900), 12.07, 1.2),   # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: carlton (hook), diamonds, doors, briefcase, ring, police,
# lloyds, prison. Each draws on its narration beat (t0 = the naming word
# start).
ELLS = [
    ((1200, 800), 300, 240, 1.92, 0.5),    # carlton (the hotel)
    ((900, 1900), 220, 220, 10.35, 0.5),   # diamonds (the Leviev diamonds)
    ((2700, 1900), 220, 220, 15.5, 0.5),   # doors (the French doors)
    ((900, 2700), 260, 200, 20.77, 0.5),   # briefcase (72 pieces)
    ((2700, 2700), 220, 220, 26.34, 0.5),  # ring (55-carat ring)
    ((900, 3600), 220, 220, 32.49, 0.5),   # police (the first estimate)
    ((2700, 3600), 220, 220, 42.8, 0.5),   # lloyds (the insurers)
    ((900, 4400), 260, 200, 51.55, 0.5),   # prison (the Swiss prison)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. ONE spoken year: 2013 at 8.21 ("twenty" 8.21-8.52,
# "thirteen" 8.52-9.00). ~2.5s.
YEAR_CARDS = [(8.21, 10.71, "2013")]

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
    # either photo column). P1 "$53 MILLION / FIRST ESTIMATE" (L6) is 900
    # wide; P2 "EUR 103 MILLION / BIGGEST IN FRANCE" (L7) is 900 wide;
    # P3 "EUR 1M REWARD / NEVER CLAIMED" (L8) is 900 wide — all fit the
    # middle gap (1350-2250 clears both columns).
    add(make_paper([("$53 MILLION", 36), ("FIRST ESTIMATE", 36)], 900, 260), 1800, 2320, 0, 29.47, "make_paper", 900, 260)
    add(make_paper([("EUR 103 MILLION", 36), ("BIGGEST IN FRANCE", 36)], 900, 260), 1800, 3950, 0, 35.22, "make_paper", 900, 260)
    add(make_paper([("EUR 1M REWARD", 36), ("NEVER CLAIMED", 36)], 900, 260), 1800, 4900, 0, 42.01, "make_paper", 900, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. prison appears at 47.8 ("found", previous
    # word) — its punch lands <0.45s after its line start.
    add(make_card(IMG["carlton"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["carlton"]["h"])
    add(make_card(IMG["croisette"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["croisette"]["h"])
    add(make_card(IMG["diamonds"], 500), 900, 1900, -2, 6.88, "make_card", 500, PHOTO["diamonds"]["h"])
    add(make_card(IMG["doors"], 500), 2700, 1900, 2, 12.07, "make_card", 500, PHOTO["doors"]["h"])
    add(make_card(IMG["briefcase"], 600), 900, 2700, -2, 17.82, "make_card", 600, PHOTO["briefcase"]["h"])
    add(make_card(IMG["ring"], 500), 2700, 2700, 2, 23.04, "make_card", 500, PHOTO["ring"]["h"])
    add(make_card(IMG["police"], 500), 900, 3600, -2, 29.47, "make_card", 500, PHOTO["police"]["h"])
    add(make_card(IMG["lloyds"], 500), 2700, 3600, 2, 42.01, "make_card", 500, PHOTO["lloyds"]["h"])
    add(make_card(IMG["prison"], 600), 900, 4400, -2, 47.8, "make_card", 600, PHOTO["prison"]["h"])
    # Two verdict stamps, all on papers, never bodies. All persist.
    # BIGGEST on the L7 paper (the biggest jewel theft in France);
    # NEVER FOUND on the L8 paper (the reward was never claimed, the
    # diamonds were never found). NO KILLED stamps — nobody was killed
    # or hurt in this story.
    return [(make_stamp("BIGGEST"), (1800, 3950), -12, 40.18, None),
            (make_stamp("NEVER FOUND"), (1800, 4900), -12, 47.8, None)]

SHAKE_TIMES = (40.18, 47.8)  # stamp slams: BIGGEST (the total) + NEVER FOUND (the reward); shake 0.35 s, RGB split 0.2 s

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
