"""Michael Jordan — SHORT (vertical 9:16, #39). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Boudica vertical short engine
(projects/shorts-boudica/board_engine.py), itself forked from Qin Shi Huang /
Frank Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, BANNED stamp, YEAR_CARDs, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/michael-jordan-s1/
(BEAT-NOTES.md + STATE.md). Voice 55.87s, film DUR 57.9s = 1,737 frames.
10 photos, each once; the US map is a photo CARD (us_map, Row A) — no
background map. The 2014 DoD portrait is the HUB (1000w at top). Three
YEAR_CARDs ("1984" / "1993" / "2023"). One BANNED stamp on the Air Jordan 1
"Banned" (2020 retro) photo.

HARD FLAGS (BEAT-NOTES.md): the $5,000 fine is LEGEND, not documented fact —
the short presents it as the famous story (the documented core is the NBA's
October 1984 warning letter; the shoe flagged in the 1984 preseason was the
Nike Air Ship, NOT the retail Air Jordan 1). The "Banned" shoe photo is a
labelled 2020 RETRO — never presented as the 1985 original. NO gambling claim
anywhere. The 2023 $3B figure is the Hornets-SALE moment — presented as the
sale, not a net-worth estimate. NO KILLED stamps (nobody is killed on screen;
the father's murder is narration only, no image). No free footage exists for
this topic — no clip. No NBA broadcast stills — Commons photos only.

ADAPTATION NOTES (machinery kept from the Boudica engine):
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
    camera at draw time (slot below1/below2/above). Type at 22 chars/s,
    fade at t0+3.5. Font Courier Prime Bold 38. A tag box counts only when
    ENTIRELY off-frame (strict rule).
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the hub
    (y=1650) + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A and C + diagonal links to the closing
    spectrum photo. Every rope draws progressively on its photo's narration
    beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). L6 cluster: wide (1800,2600) z=0.35 so all
    9 photos in view are FULLY in frame (the tall 1427-world hub needs
    cy<=2836 at z=0.35). Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARDs: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamp: BANNED x1, on the AJ1 "Banned" photo (L3, "broke" 14.09).
    Its t0 also appears in SHAKE_TIMES (stamp thud + shake). Persists.
    Never on bodies; no KILLED stamp in this story.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person, any gambling
claim, any presentation of the $5,000 fine as documented fact, any
presentation of the 2020 retro as the 1985 original, any "$3B net worth"
claim (it is the 2023 Hornets sale). Tags type at 22 chars/s. No child,
no blood close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    jordan2014="jordan2014.jpg", jordan2006="jordan2006.jpg",
    nike_paris="nike_paris.jpg", nike_hq="nike_hq.jpg",
    aj1_banned="aj1_banned.jpg", aj1_2="aj1_2.jpg",
    united_center="united_center.jpg", statue="statue.jpg",
    spectrum="spectrum.jpg", us_map="us_map.png").items()}
# Crops (briefed): none — every photo used full-frame as gathered.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: jordan2014 (hub) is a SMALL 398x568 DoD portrait — used
# at 1000w so the punch-in upscale stays ~2x (soft at full punch; named
# blemish). jordan2006 is a tight courtside headshot (NOT game action).
# nike_paris is Jordan at the Paris 06 Jordan event (2006, used
# illustratively for the Nike deal, NOT as the 1984 signing). spectrum is a
# night EXTERIOR of the Spectrum Center (not in-game action). aj1_banned is
# the black-and-red AJ1 Mid 2020 retro — tagged "2020 RETRO" always.
# us_map is the blank US map (blue seas go B&W by construction).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 57.9  # 1,737 frames; voice 55.94 + 1.96 tail (film 57.9s)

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
CTA_TITLE = "MICHAEL JORDAN"   # red serif title (934px at 110px serif, margins 73px)
CTA_SUB1 = "THE $5,000 SHOE DEAL \u00b7 $3 BILLION"  # mono (792px at 40px mono)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (839px at 40px mono; spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO background map
# (MAP_KEY None — bare board, Theranos precedent). The 2014 DoD portrait is
# the HUB photo CARD (jordan2014, 1000w at (1800,820)); the US map is a
# Row A photo card (us_map, 700w at (900,2150)).
# Layout: hub y~820 (1000w, h 1427 — tall portrait); two columns x=900 /
# x=2700, rows A-D y 2150-4800; closing spectrum photo at (1800,5750).
# Papers at x=1800 (middle column, between the photo columns).
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("jordan2014", 1800, 820, 1000),
    ("us_map", 900, 2150, 700), ("nike_paris", 2700, 2150, 700),
    ("jordan2006", 900, 3050, 600), ("nike_hq", 2700, 3050, 700),
    ("aj1_banned", 900, 3950, 700), ("aj1_2", 2700, 3950, 700),
    ("united_center", 900, 4800, 700), ("statue", 2700, 4800, 550),
    ("spectrum", 1800, 5750, 800),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# No background map (MAP_KEY None). MAP_* constants stay defined so the
# audit's map-inside-board check has values to read; build_bg skips the
# map entirely when MAP_KEY is None.
MAP_KEY = None
MAP_CX, MAP_CY = 1800, 800
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1100, 230, 1400, 1140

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
    # Map hub background (troad_map, feathered behind the top area).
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
# while the camera is still on the photo. L6 cluster z=0.35 at (1800,2600)
# so all 9 photos in view are fully in frame (tall hub needs cy<=2836 at
# z=0.35). Final pull-back to full board z=0.30.
# Camera: start on the hub portrait + hook z~0.80; NO glide in L2 (the
# hub stays on screen through the 1984 year card, then a snap to the Nike
# punch — a glide would cut the tall hub mid-frame); punch-in z 0.85 on
# each named photo ON its trigger word; L6 wide cluster z=0.35; pull-back
# to full board z=0.30 completes at 56.0 (CTA text appears at CTA_T 53.9
# over the settling board). NEVER FROZEN: drift keys ~1-2s apart. 0.05s
# snaps (nike_paris 6.34->6.39, aj1_banned 11.49->11.54, aj1_2 16.25->16.3,
# jordan2006 22.99->23.04, united_center 26.64->26.69, statue 27.49->27.54,
# cluster 31.6->31.65, statue 32.89->32.9, aj1_2 37.39->37.44, nike_hq
# 39.55->39.6, us_map 42.94->42.99, spectrum 44.23->44.28, hub 48.87->48.92).
# Every snap window ENDS on a caption-event boundary and STARTS on (or
# just after) the previous event's last 0.1s sample, so no audit sample
# lands mid-whip and no event needs one slot free under two framings:
# the nike_paris snap ends at event 9's start (6.39, "rookie") and the
# statue snap ends at event 44's end (32.9, "walked"). No camera move
# leaves a punch while its tag is alive except via a snap. Deliberate
# skips: the
# L4 numbers beat plays on the aj1_2 punch (no cluster until L6) so the
# "$3M HOPED" tag never renders half off-frame at cluster zoom.
K = [
     (0.0, 1800, 1270, 0.80, 0),     # opening: hub punch (hook)
     (1.2, 1800, 1270, 0.81, 0),     # hub hold
     (2.0, 1800, 1260, 0.82, 0),     # hub drift
     (3.06, 1800, 1270, 0.80, 0),    # hub hold
     (4.0, 1800, 1270, 0.80, 0),     # hub hold
     (5.19, 1800, 1260, 0.81, 0),    # hub drift (L2 line start; 1984 card lands 5.64)
     (6.0, 1800, 1270, 0.80, 0),     # hub hold
     (6.34, 1800, 1270, 0.80, 0),    # hub hold (snap setup)
     (6.39, 2700, 2574, 0.85, 0),    # nike_paris punch ("rookie", snap; tag lands on "signed" 6.68)
     (7.2, 2700, 2574, 0.86, 0),     # nike_paris hold
     (8.5, 2700, 2560, 0.86, 0),     # nike_paris drift
     (9.23, 2700, 2574, 0.85, 0),    # nike_paris hold ("Adidas")
     (10.5, 2700, 2560, 0.86, 0),    # nike_paris drift
     (11.49, 2700, 2574, 0.85, 0),   # nike_paris hold (snap setup)
     (11.54, 900, 4374, 0.85, 0),    # aj1_banned punch ("Air", snap)
     (12.3, 900, 4374, 0.86, 0),     # aj1_banned hold ("black")
     (13.5, 900, 4360, 0.86, 0),     # aj1_banned drift
     (14.09, 900, 4374, 0.85, 0),    # aj1_banned hold ("broke", BANNED stamp)
     (15.2, 900, 4360, 0.86, 0),     # aj1_banned drift
     (16.25, 900, 4374, 0.85, 0),    # aj1_banned hold (snap setup)
     (16.3, 2700, 4374, 0.85, 0),    # aj1_2 punch ("sold", snap)
     (17.0, 2700, 4374, 0.86, 0),    # aj1_2 hold
     (18.0, 2700, 4360, 0.86, 0),    # aj1_2 hold ("three", $3M tag)
     (19.5, 2700, 4374, 0.85, 0),    # aj1_2 hold
     (21.07, 2700, 4360, 0.86, 0),   # aj1_2 hold ("hundred", $126M tag)
     (22.5, 2700, 4374, 0.85, 0),    # aj1_2 hold
     (22.99, 2700, 4374, 0.85, 0),   # aj1_2 hold (snap setup)
     (23.04, 900, 3474, 0.85, 0),    # jordan2006 punch ("Jordan", snap)
     (24.0, 900, 3474, 0.86, 0),     # jordan2006 hold
     (25.33, 900, 3460, 0.86, 0),    # jordan2006 hold ("championships")
     (26.64, 900, 3474, 0.85, 0),    # jordan2006 hold (snap setup)
     (26.69, 900, 5224, 0.85, 0),    # united_center punch ("Bulls", snap)
     (27.49, 900, 5224, 0.85, 0),    # united_center hold (snap setup)
     (27.54, 2700, 5224, 0.85, 0),   # statue punch ("Finals", snap)
     (28.5, 2700, 5224, 0.86, 0),    # statue hold
     (29.5, 2700, 5210, 0.86, 0),    # statue drift
     (30.69, 2700, 5224, 0.85, 0),   # statue hold (1993 year card lands)
     (31.6, 2700, 5224, 0.85, 0),    # statue hold (snap setup; tag died 31.54)
     (31.65, 1800, 2600, 0.35, 0),   # L6 cluster snap (all 9 photos fully in frame)
     (32.5, 1800, 2590, 0.35, 0),    # cluster drift
     (32.89, 1800, 2600, 0.35, 0),   # cluster hold (snap setup)
     (32.9, 2700, 5224, 0.85, 0),    # statue re-punch ("walked", snap)
     (33.98, 2700, 5224, 0.86, 0),   # statue hold ("came")
     (35.0, 2700, 5210, 0.86, 0),    # statue drift
     (36.38, 2700, 5224, 0.85, 0),   # statue hold (L7 line start)
     (37.39, 2700, 5224, 0.85, 0),   # statue hold (snap setup)
     (37.44, 2700, 4374, 0.85, 0),   # aj1_2 re-punch ("shoe", snap)
     (38.5, 2700, 4374, 0.86, 0),    # aj1_2 hold
     (39.55, 2700, 4374, 0.85, 0),   # aj1_2 hold (snap setup)
     (39.6, 2700, 3474, 0.85, 0),    # nike_hq punch ("Nike", snap)
     (40.5, 2700, 3474, 0.86, 0),    # nike_hq hold
     (41.46, 2700, 3460, 0.86, 0),   # nike_hq hold (L7 end)
     (42.18, 2700, 3474, 0.85, 0),   # nike_hq hold (2023 year card lands)
     (42.94, 2700, 3474, 0.85, 0),   # nike_hq hold (snap setup)
     (42.99, 900, 2574, 0.85, 0),    # us_map punch ("sold", snap)
     (43.8, 900, 2574, 0.86, 0),     # us_map hold
     (44.23, 900, 2574, 0.85, 0),    # us_map hold (snap setup)
     (44.28, 1800, 6174, 0.85, 0),   # spectrum punch ("Charlotte", snap)
     (45.15, 1800, 6174, 0.86, 0),   # spectrum hold ("three")
     (46.5, 1800, 6160, 0.86, 0),    # spectrum drift
     (47.48, 1800, 6174, 0.85, 0),   # spectrum hold ("Forbes")
     (48.5, 1800, 6160, 0.86, 0),    # spectrum drift
     (48.87, 1800, 6174, 0.85, 0),   # spectrum hold (snap setup)
     (48.92, 1800, 1270, 0.80, 0),   # hub re-punch ("five-thousand-dollar", snap)
     (50.0, 1800, 1270, 0.81, 0),    # hub hold
     (51.0, 1800, 1260, 0.81, 0),    # hub drift
     (52.4, 1800, 1270, 0.80, 0),    # hub hold ("three-billion-dollar")
     (53.9, 1800, 1270, 0.80, 0),    # hold through CTA_T
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board
     (57.9, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json. Tag 2
# ("MADE HIM A BILLIONAIRE") uses slot "below2" so it cannot collide with
# tag 1 ("$5,000 A GAME", below1, still alive until 4.0) on the same photo;
# tag 4 ("ADIDAS PASSED ON HIM") uses below2 vs tag 3 (below1, alive until
# 10.68); tag 7 ("$3M HOPED · $126M SOLD") uses below2 vs tag 6 (below1,
# alive until 20.3); tag 13 ("THEN CAME BACK") uses below2 vs tag 12
# (below1, alive until 36.9); tag 18 ("FIRST ATHLETE ON THE FORBES 400")
# uses below2 vs tag 17 (below1, alive until 48.28).
TAGS = [
        ("jordan2014", "$5,000 A GAME", 0.0, "below1", 0),
        ("jordan2014", "MADE HIM A BILLIONAIRE", 3.37, "below2", 0),
        ("nike_paris", "NIKE \u00b7 1984 \u00b7 $500,000 A YEAR", 6.68, "below1", 0),
        ("nike_paris", "ADIDAS PASSED ON HIM", 9.23, "below2", 0),
        ("aj1_banned", "AIR JORDAN 1 \u00b7 2020 RETRO", 11.54, "below1", 0),
        ("aj1_2", "SOLD THE BAN", 16.3, "below1", 0),
        ("aj1_2", "$3M HOPED \u00b7 $126M SOLD", 18.0, "below2", 0),
        ("aj1_2", "$126 MILLION IN YEAR ONE", 21.07, "below1", 0),
        ("jordan2006", "SIX CHAMPIONSHIPS", 23.04, "below1", 0),
        ("united_center", "CHICAGO BULLS", 26.69, "below1", 0),
        ("statue", "FINALS MVP \u00b7 EVERY TIME", 27.54, "below1", 0),
        ("statue", "1993 \u00b7 WALKED AWAY", 32.9, "below1", 0),
        ("statue", "THEN CAME BACK", 33.98, "below2", 0),
        ("aj1_2", "THE SHOE KEPT GOING", 37.44, "below1", 0),
        ("nike_hq", "JORDAN BRAND \u00b7 $6.6B A YEAR", 39.6, "below1", 0),
        ("us_map", "CHICAGO TO CHARLOTTE", 42.99, "below1", 0),
        ("spectrum", "$3 BILLION \u00b7 FORBES 400", 44.28, "below1", 0),
        ("spectrum", "FIRST ATHLETE ON THE FORBES 400", 47.48, "below2", 0),
        ("jordan2014", "A $5,000 FINE \u00b7 A $3 BILLION FORTUNE", 48.92, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the hub portrait (y=1650, x 300-3300);
# hub-and-spoke straight ropes from the hub to every photo — the
# rail is the spoke distributor (hub -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, diagonal links to
# the closing spectrum photo). Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1650), (3300, 1650), 0.0, 1.2),      # rail
    ((1800, 1547), (1800, 1650), 0.0, 1.2),     # jordan2014 -> rail
    ((900, 1916), (900, 1650), 0.0, 1.2),       # us_map -> rail
    ((2700, 1904), (2700, 1650), 5.19, 1.2),    # nike_paris -> rail
    ((900, 2384), (900, 2639), 23.04, 1.2),     # us_map -> jordan2006
    ((2700, 2396), (2700, 2807), 5.19, 1.2),    # nike_paris -> nike_hq
    ((900, 3461), (900, 3674), 23.04, 1.2),     # jordan2006 -> aj1_banned
    ((2700, 3293), (2700, 3661), 23.04, 1.2),   # nike_hq -> aj1_2
    ((900, 4226), (900, 4561), 23.04, 1.2),     # aj1_banned -> united_center
    ((2700, 4239), (2700, 4419), 23.04, 1.2),   # aj1_2 -> statue
    ((1200, 5039), (1500, 5469), 41.86, 1.2),   # united_center -> spectrum
    ((2425, 5181), (2100, 5469), 41.86, 1.2),   # statue -> spectrum
    ((1200, 2150), (2400, 2150), 5.19, 1.2),    # cross-link Row A
    ((1200, 3950), (2400, 3950), 23.04, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: statue (hook), revolt_map, iceni_coin, anglesey, colchester,
# london_wall, st_albans, watling, opie, statue2. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1800, 650), 350, 450, 0.0, 0.5),     # jordan2014 (the man — hook)
    ((2700, 2150), 330, 210, 6.68, 0.5),   # nike_paris (the deal)
    ((900, 3950), 330, 230, 11.54, 0.5),   # aj1_banned (the shoe)
    ((2700, 3950), 330, 240, 16.3, 0.5),   # aj1_2 (sold the ban)
    ((900, 3050), 280, 360, 23.04, 0.5),   # jordan2006 (the champion)
    ((900, 4800), 330, 200, 26.69, 0.5),   # united_center (Chicago)
    ((2700, 4800), 260, 330, 27.54, 0.5),  # statue (the Finals MVP)
    ((2700, 3050), 330, 200, 39.6, 0.5),   # nike_hq (the brand)
    ((900, 2150), 330, 200, 42.99, 0.5),   # us_map (Chicago to Charlotte)
    ((1800, 5750), 380, 230, 44.28, 0.5),  # spectrum (Charlotte)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1984" at L2 (spoken "eighty-four" 5.64), "1993" at L6
# (spoken "ninety-three" 30.69), "2023" at L8 (spoken "twenty-three"
# 42.18). Each card 1.4s; windows never overlap, so the engine's
# first-match return is safe. No other year is spoken — do NOT add a 1985
# or 2010 card.
YEAR_CARDS = [(5.64, 7.04, "1984"), (30.69, 32.09, "1993"), (42.18, 43.58, "2023")]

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
    # either photo column). P4 sits at y=3050 (Row B middle) so it never meets
    # the closing spectrum photo at (1800,5750).
    add(make_paper([('$500,000 A YEAR', 36), ('FIVE-YEAR DEAL', 36)], 600, 260), 1800, 2150, 0, 5.19, "make_paper", 600, 260)
    add(make_paper([('$3M HOPED', 36), ('$126M SOLD', 36)], 700, 260), 1800, 3950, 0, 17.39, "make_paper", 700, 260)
    add(make_paper([('SIX TITLES', 36), ('SIX FINALS MVPS', 36)], 600, 260), 1800, 4800, 0, 23.04, "make_paper", 600, 260)
    add(make_paper([('$3 BILLION', 36), ('FORBES 400', 36)], 600, 260), 1800, 3050, 0, 41.86, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["jordan2014"], 1000, crop=CROPS.get("jordan2014")), 1800, 820, 0, 0.0, "make_card", 1000, PHOTO["jordan2014"]["h"])
    add(make_card(IMG["us_map"], 700, crop=CROPS.get("us_map")), 900, 2150, -2, 0.0, "make_card", 700, PHOTO["us_map"]["h"])
    add(make_card(IMG["nike_paris"], 700, crop=CROPS.get("nike_paris")), 2700, 2150, 2, 5.19, "make_card", 700, PHOTO["nike_paris"]["h"])
    add(make_card(IMG["nike_hq"], 700, crop=CROPS.get("nike_hq")), 2700, 3050, 2, 5.19, "make_card", 700, PHOTO["nike_hq"]["h"])
    add(make_card(IMG["aj1_banned"], 700, crop=CROPS.get("aj1_banned")), 900, 3950, -2, 10.8, "make_card", 700, PHOTO["aj1_banned"]["h"])
    add(make_card(IMG["aj1_2"], 700, crop=CROPS.get("aj1_2")), 2700, 3950, 2, 10.8, "make_card", 700, PHOTO["aj1_2"]["h"])
    add(make_card(IMG["jordan2006"], 600, crop=CROPS.get("jordan2006")), 900, 3050, -2, 23.04, "make_card", 600, PHOTO["jordan2006"]["h"])
    add(make_card(IMG["united_center"], 700, crop=CROPS.get("united_center")), 900, 4800, -2, 23.04, "make_card", 700, PHOTO["united_center"]["h"])
    add(make_card(IMG["statue"], 550, crop=CROPS.get("statue")), 2700, 4800, 2, 23.04, "make_card", 550, PHOTO["statue"]["h"])
    add(make_card(IMG["spectrum"], 800, crop=CROPS.get("spectrum")), 1800, 5750, 0, 41.86, "make_card", 800, PHOTO["spectrum"]["h"])
    # One BANNED stamp, on the AJ1 "Banned" (2020 retro) photo only (L3,
    # "broke" 14.09). Persists. NO KILLED stamp in this story — nobody is
    # killed on screen; the father's murder is narration only.
    return [(make_stamp("BANNED"), (900, 3950), -12, 14.09, None)]

SHAKE_TIMES = (14.09,)  # stamp slam: BANNED x1 (aj1_banned); shake 0.35 s, RGB split 0.2 s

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
