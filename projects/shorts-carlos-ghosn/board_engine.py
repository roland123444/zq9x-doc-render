"""Carlos Ghosn — SHORT (vertical 9:16). Third doc short after the Lincoln
pilot (format approved by the user 2026-12-06) and Thermopylae.

Forked from projects/shorts-thermopylae/board_engine.py (the proven
template). ONE continuous camera over one 3600x6400 board world (9:16
exactly — compact, no strips), typewriter tags, red rope network, ESCAPED
stamp, YEAR_CARDs, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/carlos-ghosn-s1/
BEAT-NOTES.md (2026-12-06). Voice 54.56s, film DUR 56.6s = 1,698 frames.
14 photos, each once; NO background map (the long's assets hold no map —
MAP_KEY is None, plain board). THREE YEAR_CARDs (1999 at L3, 2018 at L5,
2019 at L7), ONE stamp (ESCAPED on beirut, the place photo — never a body;
no deaths in this story, so NO KILLED stamp). Carole has NO portrait
anywhere (name card only, per BEAT-NOTES); the music_box image is a display
stand, labelled ILLUSTRATIVE, NOT the actual escape case. "Music box" is
the title's popular telling; L7 uses the long's "audio equipment case"
wording — neither is presented as the settled container (REPORTED,
FACT-NOTES #22). The long's known blemish (caption burned over the typing
"BULLET TRAIN" tag at 400.5s) must NOT be reproduced: the audit's (t)
screen keeps every caption clear of every typing tag.

ADAPTATION NOTES (machinery kept from the Thermopylae template):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. Red marks/pins/strings/stamps and the cream paper
    stay — red is annotation, not a photo.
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
    above it) + one cross-link at Row A. Every rope draws progressively on
    its photo's beat. Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43-0.44, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: ESCAPED on a PLACE photo only, never a body. The stamp's t0
    must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fabricated portrait of a real person, any
presentation of the music box as the actual escape case. Tags type at
22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    ghosn_2014="ghosn_2014.jpg", ghosn_norway="ghosn_norway.jpg",
    music_box="music_box.jpg", nissan_hq="nissan_hq.jpg",
    renault_hq="renault_hq.jpg", tokyo="tokyo.jpg",
    nissan_gtr="nissan_gtr.jpg", haneda="haneda.jpg",
    jet_global="jet_global.jpg", detention="detention.jpg",
    shinkansen="shinkansen.jpg", kansai="kansai.jpg",
    istanbul_terminal="istanbul_terminal.jpg",
    beirut="beirut.jpg").items()}
# No crops: no photo in this set carries unwanted modern content at its
# edges. PHOTO heights below are measured from the real image aspect.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 56.6  # 1,698 frames; voice 54.56 + 2.04 tail (film 56.6s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (52.6-56.6)
CTA_TITLE = "GHOSN"   # red serif title
CTA_SUB1 = "THE CEO WHO ESCAPED JAPAN HIDDEN IN A MUSIC BOX"  # the long's title, mono
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (spoken in L9 + on screen)
# CTA subtitle mono size. SUB1 at 40px measured 1127px wide on a 1080px
# frame (CourierPrime-Bold) — the leading "T" and trailing "X" clipped at
# both edges through the whole CTA hold (v1 defect, seen at 54.0/55.5s).
# At 34px SUB1 is 958px wide (61px margin each side); SUB2 713px. Both
# lines share this size. The audit checks the boxes sit in frame (s).
CTA_SUB_PX = 34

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
# Layout: hub row y~800 — ghosn_2014 (700w) at (1200,800), ghosn_norway
# (600w) at (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# The left column runs the escape chain (music_box -> renault -> haneda ->
# jet -> shinkansen -> istanbul); the right column runs the rise/fall
# (nissan -> tokyo -> nissan_gtr -> detention -> kansai -> beirut). NO
# background map in this short (MAP_KEY is None — the long's assets hold
# no map); the audit's rope-connectivity hub is ghosn_2014. World heights
# h are measured from the real image aspect.
LAYOUT = [
    ("ghosn_2014", 1200, 800, 700), ("ghosn_norway", 2400, 800, 600),
    ("music_box", 900, 1900, 500), ("nissan_hq", 2700, 1900, 600),
    ("renault_hq", 900, 2700, 600), ("tokyo", 2700, 2700, 600),
    ("haneda", 900, 3500, 600), ("nissan_gtr", 2700, 3500, 600),
    ("jet_global", 900, 4300, 550), ("detention", 2700, 4300, 550),
    ("shinkansen", 900, 5100, 600), ("kansai", 2700, 5100, 600),
    ("istanbul_terminal", 900, 5900, 600), ("beirut", 2700, 5900, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No background map in this short: the long's assets hold no map, so the
# board is plain near-black (MAP_KEY is None — build_bg skips the map).
# MAP_X0/Y0/W/H stay defined (0) so the audit's map-inside-board check
# passes trivially and map_box() returns None.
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
# Camera: start on the Ghosn hub row + hook z~0.55; glide down; punch-in
# z 0.85-0.90 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43 (two-column
# clusters need z<=0.43 for both columns to fit fully in frame at 1080
# wide); pull-back to full board z=0.30 completes at 55.5 (CTA text appears
# at CTA_T over the settling board). NEVER FROZEN: drift keys ~4s apart.
# Deliberate moves: the jet->Haneda whip (26.94->27.24) is VERTICAL ONLY
# (same column x=900) so the jet stays fully in frame at trigger+0.15;
# the L7 pan up to the music_box (40.3->42.02, 1.7s) is a fast vertical
# pan, not a whip — the case is punched at its L7 naming (42.02) after
# its L1 hook punch (2.14); the L8 kansai punch lands mid-word (46.35)
# so the jet stays in frame through the 45.88 check; L9 re-names no one
# new (the board pull-back carries the CTA).
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.93, 1200, 1224, 0.85, 0),    # ghosn_2014 punch (escaped)
     (1.5, 1200, 1224, 0.86, 0),     # hold
     (1.8, 1500, 1700, 0.45, 0),     # pull-back: shrinks photos, frees caption band for 'hidden in a'
     (2.14, 900, 2300, 0.90, 0),     # music_box punch (music) — hook word
     (2.8, 900, 2300, 0.91, 0),      # music_box hold
     (4.32, 1650, 1000, 0.50, 0),    # L2 pull-back to top row
     (4.60, 2400, 1224, 0.85, 0),    # ghosn_norway punch (Carlos)
     (5.35, 2400, 1224, 0.86, 0),    # hold (Ghosn) — nissan move starts after caption 6 ends 5.3
     (5.60, 2700, 2324, 0.85, 0),    # nissan_hq punch (Nissan)
     (6.2, 2700, 2324, 0.86, 0),     # hold
     (6.9, 1800, 1500, 0.60, 0),     # middle glide down
     (8.57, 1800, 2100, 0.60, 0),    # L3 glide toward renault (year card 1999 opens 8.67)
     (9.90, 900, 3124, 0.85, 0),     # renault_hq punch (Renault)
     (10.5, 900, 3124, 0.86, 0),     # hold
     (10.89, 2700, 2324, 0.85, 0),   # nissan_hq punch (Nissan — second naming)
     (11.5, 2700, 2324, 0.86, 0),    # hold
     (14.61, 1800, 2900, 0.60, 0),   # L3/L4 glide toward tokyo
     (17.43, 2700, 3124, 0.85, 0),   # tokyo punch (Tokyo)
     (18.0, 2700, 3124, 0.86, 0),    # hold
     (19.9, 1800, 2900, 0.60, 0),    # glide toward nissan_gtr
     (21.88, 2700, 3924, 0.85, 0),   # nissan_gtr punch (Nissan — profitable)
     (22.5, 2700, 3924, 0.86, 0),    # hold
     (23.81, 1800, 3400, 0.55, 0),   # L5 glide toward jet/haneda (year card 2018 opens 25.03)
     (26.94, 900, 4724, 0.85, 0),    # jet_global punch (jet)
     (27.24, 900, 3924, 0.85, 0),    # haneda punch (Haneda) — vertical whip from jet
     (27.9, 900, 3924, 0.86, 0),     # haneda hold
     (30.71, 1800, 4200, 0.43, 0),   # L6 cluster Rows C/D
     (31.69, 2700, 4724, 0.85, 0),   # detention punch (detention)
     (32.3, 2700, 4724, 0.86, 0),    # hold
     (33.29, 1800, 4200, 0.43, 0),   # back to cluster (camera beat)
     (34.0, 1800, 4180, 0.44, 0),    # drift
     (35.50, 1800, 4200, 0.43, 0),   # drift (contact beat)
     (37.24, 1800, 4700, 0.50, 0),   # L7 glide toward shinkansen (year card 2019 opens 38.56)
     (39.90, 900, 5524, 0.85, 0),    # shinkansen punch (bullet)
     (40.3, 900, 5524, 0.86, 0),     # hold
     (41.35, 900, 5524, 0.86, 0),    # cut point: hold shinkansen framing to here
     (41.350001, 900, 2300, 0.90, 0), # HARD CUT to music_box (1us after the cut point) — before 'climbed' 41.37
     (42.8, 900, 2300, 0.91, 0),     # hold (equipment/case)
     (43.5, 900, 2300, 0.91, 0),     # drift (holes beat — still on the case)
     (45.07, 900, 2300, 0.91, 0),    # hold music_box through last L7 caption end (45.07)
     (45.66, 1800, 5100, 0.43, 0),    # L8 cluster Rows D/E/F (jet left Kansai)
     (45.95, 1800, 5100, 0.44, 0),   # cluster drift (holds the jet in frame through 45.88)
     (46.35, 2700, 5524, 0.85, 0),   # kansai punch (Kansai — lands mid-word)
     (46.9, 2700, 5524, 0.86, 0),    # hold
     (47.37, 900, 6324, 0.85, 0),    # istanbul_terminal punch (Istanbul)
     (47.9, 900, 6324, 0.86, 0),     # hold
     (48.31, 1800, 5800, 0.43, 0),   # cluster Rows E/F (morning)
     (49.28, 2700, 6324, 0.85, 0),   # beirut punch (Beirut) + ESCAPED stamp
     (49.9, 2700, 6324, 0.86, 0),    # hold
     (50.5, 2700, 6324, 0.87, 0),    # drift (treaty beat)
     (52.6, 1800, 5800, 0.43, 0),    # Row E/F cluster (CTA_T)
     (53.75, 1800, 5800, 0.43, 0),   # hold the cluster through caption end
     (55.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (56.6, 1800, 3200, 0.30, 0),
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
# Tags: tag 9 types the REPORTED container wording on the L7 case beat
# (the music_box image is a display stand, labelled ILLUSTRATIVE on the
# L7 paper — never the actual escape case). Tag 7 t0 is "detention"
# (31.69, its punch); tag 10 t0 is "Kansai" (46.20, the word start — the
# punch key lands mid-word at 46.35). Every t0 is an exact word start.
TAGS = [
        ("ghosn_2014", "ESCAPED JAPAN IN A MUSIC BOX", 0.0, "below1", 80),
        ("ghosn_norway", "SAVED NISSAN — THEN RAN", 4.60, "below1", 0),
        ("renault_hq", "RENAULT BOUGHT A THIRD OF NISSAN", 9.90, "below1", 0),
        ("tokyo", "FIRST FOREIGNER TO RUN NISSAN", 17.43, "below1", 0),
        ("nissan_gtr", "PROFITABLE AGAIN IN 18 MONTHS", 21.88, "below1", 0),
        ("haneda", "ARRESTED AT HANEDA AIRPORT", 27.24, "below1", 0),
        ("detention", "108 DAYS IN DETENTION", 31.69, "below1", 0),
        ("shinkansen", "THE BULLET TRAIN TO OSAKA", 39.90, "below1", 0),
        ("music_box", "AUDIO EQUIPMENT CASE · REPORTED", 42.02, "below1", 0),
        ("kansai", "THE JET LEFT KANSAI", 46.20, "below1", 0),
        ("beirut", "BEIRUT — NO EXTRADITION TREATY", 49.28, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row +
# vertical chains down each column (each photo linked to the one above it)
# + one cross-link at Row A. A rope's t0 is the later of the two photos it
# joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the ghosn_2014 hub to every photo —
# the rail is the spoke distributor (ghosn_2014 -> rail spoke, rail ->
# Row A, chains down each column, one cross-link at Row A, ghosn_2014 ->
# ghosn_norway opening rope). Left column = the escape chain
# (music_box -> renault -> haneda -> jet -> shinkansen -> istanbul);
# right column = the rise/fall (nissan -> tokyo -> nissan_gtr ->
# detention -> kansai -> beirut). Direct centre-to-centre spokes were
# rejected: they would cross every intermediate photo in the columns.
# Every rope draws progressively on its photo's narration beat
# (t0 = the later of the two photos it joins). du 1.2. Endpoints sit on
# photo rect edges (border 14) so the audit's near_photo (margin 5) maps
# each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 4.60, 1.2),      # ghosn_2014 -> ghosn_norway (saved Nissan)
    ((1200, 1164), (1200, 1320), 0.0, 1.2),     # ghosn_2014 -> rail
    ((900, 1320), (900, 1630), 0.0, 1.2),       # rail -> music_box
    ((2700, 1320), (2700, 1661), 4.60, 1.2),    # rail -> nissan_hq
    ((900, 2170), (900, 2515), 8.57, 1.2),      # music_box -> renault_hq
    ((2700, 2139), (2700, 2517), 14.69, 1.2),   # nissan_hq -> tokyo (early: red present during 14.61 glide)
    ((900, 2885), (900, 3260), 23.81, 1.2),     # renault_hq -> haneda
    ((2700, 2883), (2700, 3261), 16.70, 1.2),   # tokyo -> nissan_gtr
    ((900, 3740), (900, 4103), 23.81, 1.2),     # haneda -> jet_global
    ((2700, 3739), (2700, 4101), 30.71, 1.2),   # nissan_gtr -> detention
    ((900, 4497), (900, 4917), 37.24, 1.2),     # jet_global -> shinkansen
    ((2700, 4499), (2700, 4886), 45.66, 1.2),   # detention -> kansai (kansai top 4886)
    ((900, 5283), (900, 5766), 45.66, 1.2),     # shinkansen -> istanbul_terminal
    ((2700, 5314), (2700, 5717), 45.66, 1.2),   # kansai -> beirut
    ((1164, 1900), (2386, 1900), 4.60, 1.2),    # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: ghosn_2014 (hub), haneda (the arrest), shinkansen (the
# bullet train), music_box (the case), beirut (ESCAPED stamp site).
# Each draws on its narration beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 420, 0.93, 0.5),    # ghosn_2014 hub (escaped)
    ((900, 3500), 260, 300, 27.24, 0.5),   # haneda (Haneda)
    ((900, 5100), 260, 300, 39.90, 0.5),   # shinkansen (bullet)
    ((900, 1900), 260, 300, 42.02, 0.5),   # music_box (audio)
    ((2700, 5900), 260, 300, 49.28, 0.5),  # beirut (Beirut)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. THREE distinct years in this short: 1999 at L3 (spoken
# "nineteen" 8.67), 2018 at L5 (spoken "twenty" 25.03 / "eighteen"
# 25.31), 2019 at L7 (spoken "twenty" 38.56 / "nineteen" 38.83).
# Each card covers its spoken year word. ~2.5s each.
YEAR_CARDS = [(8.67, 10.17, "1999"), (25.03, 27.53, "2018"), (38.56, 41.06, "2019")]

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
        text_center(d, 880, CTA_SUB1, font(MONO, CTA_SUB_PX), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB2, font(MONO, CTA_SUB_PX), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column). P1 sits at y=2500 (not 1550) so the 1999 year
    # card (screen y 420-680) clears it while the camera is low at 8.67.
    # P2 is the Carole name card (no portrait exists anywhere — name card
    # only, per BEAT-NOTES). P4 labels the case ILLUSTRATIVE (the
    # music_box image is a display stand, NOT the actual escape case).
    add(make_paper([('RENAULT · 36.8%', 36), ('$5 BILLION', 36)], 500, 220), 1800, 2500, 0, 8.57, "make_paper", 500, 220)
    add(make_paper([('NO INTERNET', 36), ('NO CONTACT WITH CAROLE', 36)], 900, 260), 1800, 3050, 0, 30.71, "make_paper", 900, 260)
    add(make_paper([('NO EXTRADITION TREATY', 36), ('WITH JAPAN', 36)], 900, 260), 1800, 4300, 0, 45.66, "make_paper", 900, 260)
    add(make_paper([('29 DECEMBER 2019', 36), ('THE CASE: ILLUSTRATIVE', 28)], 500, 300), 1800, 5900, 0, 37.24, "make_paper", 500, 300)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["ghosn_2014"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["ghosn_2014"]["h"])
    add(make_card(IMG["ghosn_norway"], 600), 2400, 800, 2, 4.6, "make_card", 600, PHOTO["ghosn_norway"]["h"])
    add(make_card(IMG["music_box"], 500), 900, 1900, 2, 0.0, "make_card", 500, PHOTO["music_box"]["h"])
    add(make_card(IMG["nissan_hq"], 600), 2700, 1900, -2, 4.6, "make_card", 600, PHOTO["nissan_hq"]["h"])
    add(make_card(IMG["renault_hq"], 600), 900, 2700, 2, 8.57, "make_card", 600, PHOTO["renault_hq"]["h"])
    add(make_card(IMG["tokyo"], 600), 2700, 2700, -2, 16.7, "make_card", 600, PHOTO["tokyo"]["h"])
    add(make_card(IMG["haneda"], 600), 900, 3500, 2, 23.81, "make_card", 600, PHOTO["haneda"]["h"])
    add(make_card(IMG["nissan_gtr"], 600), 2700, 3500, -2, 16.7, "make_card", 600, PHOTO["nissan_gtr"]["h"])
    add(make_card(IMG["jet_global"], 550), 900, 4300, 2, 23.81, "make_card", 550, PHOTO["jet_global"]["h"])
    add(make_card(IMG["detention"], 550), 2700, 4300, -2, 30.71, "make_card", 550, PHOTO["detention"]["h"])
    add(make_card(IMG["shinkansen"], 600), 900, 5100, 2, 37.24, "make_card", 600, PHOTO["shinkansen"]["h"])
    add(make_card(IMG["kansai"], 600), 2700, 5100, -2, 45.66, "make_card", 600, PHOTO["kansai"]["h"])
    add(make_card(IMG["istanbul_terminal"], 600), 900, 5900, 2, 45.66, "make_card", 600, PHOTO["istanbul_terminal"]["h"])
    add(make_card(IMG["beirut"], 600), 2700, 5900, -2, 45.66, "make_card", 600, PHOTO["beirut"]["h"])
    # ONE stamp, on a PLACE photo (Beirut — he escaped there), never a body.
    # No KILLED stamp: no deaths in this story. It persists to the end.
    return [(make_stamp("ESCAPED"), (2700, 5900), -12, 49.28, None)]    # Beirut — he was in Beirut by morning

SHAKE_TIMES = (49.28,)  # stamp slam: ESCAPED on Beirut (Beirut named); shake 0.35 s, RGB split 0.2 s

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
