"""Menendez Brothers — SHORT (vertical 9:16, #40). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Boudica vertical short engine
(projects/shorts-boudica/board_engine.py), itself forked from Qin Shi Huang /
Frank Abagnale / Troy / Lincoln. ONE continuous camera over one 3600x6400 board
world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, KILLED stamp, YEAR_CARD, CTA end card. NO warning/disclaimer/
chapter/thesis code. BGR frames, CRF 18 master. Renders on GitHub only;
never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/menendez-brothers-s1/
(BEAT-NOTES.md + STATE.md). Voice 52.37s, film DUR 54.4s = 1,632 frames.
12 photos, each once; the Beverly Hills map is a photo CARD (beverly_map,
Row A) — no background map. The 2023 mugshots are the HUB (1400w at top),
tagged "MUGSHOTS · 2023" — they show the brothers in their 50s, NEVER the
21- and 18-year-olds of 1989. One KILLED stamp, on the PLACE photo only
(the mansion, L4 "killed" 17.55). Four YEAR_CARDs: 1989 / 1990 / 1996 / 2025.

HARD FLAGS (BEAT-NOTES.md): abuse vs money is BOTH SIDES CLAIMED — present
both, attribute each, never assert one as the motive (tag "ABUSE OR MONEY?"
is a question, never a verdict). NO sexual detail ever. NO free portrait of
José or Kitty exists — use name tag + papers, never generate a fake photo of
a real person. NO mansion photo exists on Commons — the place photo is
Greystone Mansion (a Beverly Hills mansion, NOT the Menendez home), tagged
"BEVERLY HILLS", never presented as the house itself. The 2025 resentencing
did NOT overturn the convictions — the short must not read as a release
(both brothers were denied parole in August 2025 and remain in prison).
No free footage exists for this story (Court TV trial footage is
copyrighted) — photos-only build. No body photos anywhere in this story.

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
 6. Ropes: straight hub-and-spoke — a horizontal red rail under the mugshot
    hub + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A and C + diagonal links to the closing
    prison photo. Every rope draws progressively on its photo's narration
    beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). L4/L5 cluster: wide (1800,2600) z=0.39 so
    hub + Rows A-D are FULLY in frame; L8 cluster (1800,4750) z=0.39 for
    Rows B-E + prison. Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
    CTA title at 72px serif ("THE MENENDEZ BROTHERS" = 932px wide, inside
    the <=1000px / >=40px-margin gate (s); 90px rendered 1165px — too wide).
 9. Stamp: KILLED x1, on the PLACE photo only (mansion), never bodies.
    The stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).
    The stamp lands on "killed" (17.55) while the camera holds the mansion
    punch; it persists and is visible again in the L4/L5 cluster pull-back.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any full
newspaper page, any fake photograph of a real person (especially any portrait
of José or Kitty — none exists), any claim that abuse or money IS the motive,
any "Monsters" still, any Court TV / news still or footage, any precise
dollar figure the narration does not say, any implication the convictions
were overturned. Tags type at 22 chars/s. No child, no blood close-up, no
bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    mugshots="mugshots.png", beverly_map="beverly_map.png",
    hollywood="hollywood.jpg", shotgun="shotgun.jpg",
    mansion="mansion.jpg", rodeo="rodeo.jpg",
    beverly_drive="beverly_drive.jpg", police="police.jpg",
    cassette="cassette.jpg", courthouse="courthouse.jpg",
    gavel="gavel.jpg", prison="prison.jpg").items()}
# Crops (briefed): rodeo is a 1920x3413 portrait (Via Rodeo, CC0) — crop the
# centre band (0,850)-(1920,1930) so the luxury street + Dolce & Gabbana
# building read as a landscape card. Every other photo used full-frame.
# PHOTO heights below are computed from the real image aspect so audit and
# draw agree. NOTE: courthouse is a PORTRAIT (1920x2338) — used at 600w so
# its 731 world height fits the Row E slot; the Van Nuys courthouse stays
# fully in frame at the 0.85 punch (510px wide). beverly_map is the 1920px
# PNG render of the Commons SVG "LA County Incorporated Areas Beverly Hills
# highlighted" (Ixnayonthetimmay, PD) — Beverly Hills highlighted in red
# within LA County. mugshots (hub, 1400w) is the 2023 PD mugshot pair
# (Richard J. Donovan Correctional Facility) — men in their 50s, NOT the
# 21- and 18-year-olds of 1989. shotgun is the PD US Navy Mossberg 500
# photo (the brothers' weapon was a Mossberg 12-gauge). mansion is
# Greystone Mansion, Beverly Hills (CC BY-SA 3.0) — a Beverly Hills mansion,
# NEVER presented as the Menendez home. prison is the Donovan facility
# panorama (Don Ramey Logan, CC BY 4.0).
# Crops (briefed): rodeo is a 1920x3413 portrait (Via Rodeo, CC0) — crop the
# centre band (0,850)-(1920,1930) so the luxury street + Dolce & Gabbana
# building read as a landscape card. Every other photo used full-frame.
CROPS = {"rodeo": (0, 850, 1920, 1930)}

W, H, FPS = 1080, 1920, 30
DUR = 54.4  # 1,632 frames; voice 52.37 + 2.03 tail (film 54.4s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (50.4-54.4)
CTA_TITLE = "THE MENENDEZ BROTHERS"   # red serif title (72px: 932px wide, gate (s))
CTA_SUB1 = "TWO BROTHERS · 1989 · STILL IN PRISON"  # mono (887px at 40px mono)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (839px; spoken in L9 + on screen)
CTA_TITLE_PX = 72  # serif px for CTA_TITLE (110px -> 1424px wide, fails gate (s))

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). There is NO background map
# (MAP_KEY None — bare board, Theranos precedent). The 2023 mugshots are the
# HUB photo CARD (mugshots, 1400w at (1800,800)); the Beverly Hills map is a
# Row A photo card (beverly_map, 600w at (900,1950)).
# Layout: mugshots hub y~800 (1400w); two columns x=900 / x=2700, rows A-E
# y 1950-5150; closing prison photo at (1800,5950). Papers at x=1800.
# World heights h are measured from the real image aspect.
LAYOUT = [
    ("mugshots", 1800, 800, 1400),
    ("beverly_map", 900, 1950, 600), ("hollywood", 2700, 1950, 600),
    ("shotgun", 900, 2750, 600), ("mansion", 2700, 2750, 600),
    ("rodeo", 900, 3550, 600), ("beverly_drive", 2700, 3550, 600),
    ("cassette", 900, 4350, 600), ("police", 2700, 4350, 600),
    ("gavel", 900, 5150, 600), ("courthouse", 2700, 5150, 600),
    ("prison", 1800, 5950, 600),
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
# while the camera is still on the photo. Cluster holds z=0.39, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the mugshots hub + hook z~0.70; snap-punch hollywood at
# "Hollywood" 7.80; map punch at "Beverly" 12.15; mansion punch at "mansion"
# 12.81 (KILLED stamp at "killed" 17.55); L4/L5 cluster z=0.39 at
# (1800,2600); rodeo punch at "hundreds" 22.04; cassette punch at
# "therapist" 26.32; courthouse punch at "trial" 31.78; gavel punch at
# "convicted" 39.39; L8 cluster z=0.39 at (1800,4750); prison punch at
# "twenty-five" 44.76; pull-back to full board z=0.30 completes at 54.4
# (CTA text appears at CTA_T 50.4 over the settling board). NEVER FROZEN:
# drift keys ~1s apart. 0.05s snaps (hollywood 7.75->7.8, map 12.10->12.15,
# mansion 12.76->12.81, rodeo 21.99->22.04, cassette 26.27->26.32,
# courthouse 31.73->31.78, gavel 39.34->39.39, prison 44.71->44.76) so no
# 0.1s audit sample lands mid-whip. Deliberate skips: the shotgun is NOT
# punched — it is visible at 510px below the map during the map punch
# (12.15-12.76) and in the clusters (Boudica precedent: balkerne /
# london_wall2 were never punched); the police car is NOT punched — it is
# visible at 234px in the L4/L5 cluster at "police" 20.16 and in the
# full-board reveal.
K = [
     (0.0, 1800, 1314, 0.70, 0),     # opening: mugshots hub punch (hook)
     (1.2, 1800, 1314, 0.71, 0),     # hub hold
     (2.0, 1800, 1300, 0.72, 0),     # hub drift
     (3.06, 1800, 1314, 0.70, 0),    # hub hold
     (4.0, 1800, 1314, 0.70, 0),     # hub hold (L2 line start)
     (5.0, 1800, 1314, 0.70, 0),     # hub hold ("Erik")
     (6.5, 1800, 1314, 0.70, 0),     # hub hold
     (7.75, 1800, 1314, 0.70, 0),    # hub hold (snap setup)
     (7.80, 2700, 2374, 0.85, 0),    # hollywood punch ("Hollywood", snap)
     (8.5, 2700, 2374, 0.86, 0),     # hollywood hold
     (9.45, 2700, 2374, 0.85, 0),    # hollywood hold (L3 line start)
     (10.5, 2700, 2300, 0.88, 0),    # hollywood push-in (motion)
     (11.5, 2700, 2440, 0.84, 0),    # hollywood pull-back
     (11.80, 2700, 2374, 0.85, 0),   # hollywood hold (tag dies)
     (12.10, 2700, 2374, 0.85, 0),   # hollywood hold (snap setup)
     (12.15, 900, 2374, 0.85, 0),    # map punch ("Beverly", snap)
     (12.6, 900, 2374, 0.86, 0),     # map hold
     (12.76, 900, 2374, 0.86, 0),    # map hold (snap setup)
     (12.81, 2700, 3174, 0.85, 0),   # mansion punch ("mansion", snap)
     (13.5, 2700, 3174, 0.86, 0),    # mansion hold
     (14.42, 2700, 3174, 0.85, 0),   # mansion hold (L4 line start)
     (15.0, 2700, 3160, 0.86, 0),    # mansion drift
     (16.0, 2700, 3174, 0.85, 0),    # mansion hold
     (16.81, 2700, 3174, 0.85, 0),   # mansion hold (tag dies)
     (17.55, 2700, 3174, 0.85, 0),   # mansion hold ("killed", KILLED stamp)
     (18.0, 2700, 3160, 0.86, 0),    # mansion drift
     (18.42, 2700, 3174, 0.85, 0),   # mansion hold (tag 5 dies)
     (21.40, 2700, 3174, 0.85, 0),   # mansion hold (snap setup — inside the 21.36-21.58 caption gap)
     (21.45, 1800, 2600, 0.39, 0),   # L4/L5 cluster (hub + Rows A-D fully in frame, snap)
     (21.99, 1800, 2600, 0.39, 0),   # cluster hold (snap setup)
     (22.04, 900, 3974, 0.85, 0),    # rodeo punch ("hundreds", snap)
     (22.6, 900, 3974, 0.86, 0),     # rodeo hold
     (23.5, 900, 3960, 0.86, 0),     # rodeo drift
     (24.5, 900, 3974, 0.85, 0),     # rodeo hold
     (25.5, 900, 3960, 0.86, 0),     # rodeo hold (L6 line start)
     (26.04, 900, 3974, 0.85, 0),    # rodeo hold (tag dies)
     (26.27, 900, 3974, 0.85, 0),    # rodeo hold (snap setup)
     (26.32, 900, 4774, 0.85, 0),    # cassette punch ("therapist", snap)
     (27.0, 900, 4774, 0.86, 0),     # cassette hold
     (28.0, 900, 4760, 0.86, 0),     # cassette drift
     (29.0, 900, 4774, 0.85, 0),     # cassette hold
     (30.0, 900, 4760, 0.86, 0),     # cassette drift
     (31.0, 900, 4774, 0.85, 0),     # cassette hold
     (31.28, 900, 4774, 0.85, 0),    # cassette hold (tag dies)
     (31.73, 900, 4774, 0.85, 0),    # cassette hold (snap setup)
     (31.78, 2700, 5574, 0.85, 0),   # courthouse punch ("trial", snap)
     (32.5, 2700, 5574, 0.86, 0),    # courthouse hold
     (34.0, 2700, 5560, 0.86, 0),    # courthouse drift
     (35.0, 2700, 5574, 0.85, 0),    # courthouse hold
     (36.0, 2700, 5560, 0.86, 0),    # courthouse drift
     (37.0, 2700, 5574, 0.85, 0),    # courthouse hold (L8 line start)
     (37.16, 2700, 5574, 0.85, 0),   # courthouse hold (tag 9 dies)
     (38.0, 2700, 5560, 0.86, 0),    # courthouse drift
     (39.34, 2700, 5574, 0.85, 0),   # courthouse hold (snap setup)
     (39.39, 900, 5574, 0.85, 0),    # gavel punch ("convicted", snap)
     (40.0, 900, 5574, 0.86, 0),     # gavel hold
     (41.0, 900, 5560, 0.86, 0),     # gavel drift
     (42.0, 900, 5574, 0.85, 0),     # gavel hold
     (43.0, 900, 5560, 0.86, 0),     # gavel drift
     (43.39, 900, 5574, 0.85, 0),    # gavel hold (tag dies)
     (44.2, 1800, 4750, 0.39, 0),    # L8 cluster (Rows B-E + prison)
     (44.41, 1800, 4750, 0.39, 0),   # cluster hold (L9 line start)
     (44.71, 1800, 4750, 0.39, 0),   # cluster hold (snap setup)
     (44.76, 1800, 6374, 0.85, 0),   # prison punch ("twenty-five", snap)
     (45.5, 1800, 6340, 0.87, 0),    # prison push-in
     (46.5, 1800, 6300, 0.89, 0),    # prison push-in
     (47.5, 1800, 6260, 0.91, 0),    # prison push-in
     (48.5, 1800, 6220, 0.93, 0),    # prison push-in
     (50.4, 1800, 6180, 0.95, 0),    # prison hold through CTA_T
     (52.5, 1800, 6180, 0.95, 0),    # prison hold before pull-back
     (54.4, 1800, 3200, 0.30, 0),    # pull-back to full board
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
# ("MUGSHOTS · 2023") uses slot "below2" so it cannot collide with tag 1
# ("TWO BROTHERS", below1) on the same photo; tag 6 ("JOSE — 45 · KITTY —
# 47") uses below2 for the same reason vs tag 5 ("BEVERLY HILLS · 1989",
# alive until 16.81); tag 10 ("ABUSE OR MONEY?") uses below2 vs tag 9
# ("AT TRIAL", alive until 35.78). Tag 10 is a QUESTION — it must stay
# neutral: abuse claimed vs money claimed, never a verdict.
TAGS = [
        ("mugshots", "TWO BROTHERS", 0.0, "below1", 0),
        ("mugshots", "MUGSHOTS · 2023", 0.0, "below2", 0),
        ("mugshots", "LYLE · 21 — ERIK · 18", 4.46, "below1", 0),
        ("hollywood", "A RICH HOLLYWOOD EXECUTIVE", 7.80, "below1", 0),
        ("mansion", "BEVERLY HILLS · 1989", 12.81, "below1", 0),
        ("mansion", "JOSE — 45 · KITTY — 47", 14.42, "below2", 0),
        ("rodeo", "HUNDREDS OF THOUSANDS", 22.04, "below1", 0),
        ("cassette", "THE THERAPIST'S TAPES", 27.28, "below1", 0),
        ("courthouse", "AT TRIAL", 31.78, "below1", 0),
        ("courthouse", "ABUSE OR MONEY?", 33.16, "below2", 0),
        ("gavel", "CONVICTED OF MURDER", 39.39, "below1", 0),
        ("prison", "STILL IN PRISON", 44.76, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the mugshots hub (y=1450, x 300-3300);
# hub-and-spoke straight ropes from the mugshots hub to every photo — the
# rail is the spoke distributor (mugshots -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, diagonal links to
# the closing prison photo). Direct centre-to-centre spokes were rejected:
# they would cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),
    ((1800, 1211), (1800, 1450), 0.0, 1.2),
    ((900, 1690), (900, 1450), 9.32, 1.2),
    ((2700, 1732), (2700, 1450), 3.97, 1.2),
    ((900, 2210), (900, 2541), 9.32, 1.2),
    ((2700, 2168), (2700, 2521), 9.32, 1.2),
    ((900, 2959), (900, 3367), 19.74, 1.2),
    ((2700, 2979), (2700, 3337), 19.74, 1.2),
    ((2700, 3763), (2700, 4136), 19.74, 1.2),
    ((900, 3733), (900, 4159), 25.21, 1.2),
    ((900, 4541), (900, 4836), 31.68, 1.2),
    ((2700, 4564), (2700, 4771), 31.68, 1.2),
    ((1200, 5150), (1500, 5950), 44.41, 1.2),
    ((2400, 5150), (2100, 5950), 44.41, 1.2),
    ((1200, 1950), (2400, 1950), 9.32, 1.2),
    ((1200, 3550), (2400, 3550), 19.74, 1.2),
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: mugshots (hook), hollywood, beverly_map, mansion, police,
# rodeo, cassette, courthouse, gavel, prison. Each draws on its
# narration beat (t0 = the naming word start).
ELLS = [
    ((1800, 800), 650, 380, 0.53, 0.5),    # mugshots (the brothers — hook)
    ((2700, 1950), 280, 190, 7.80, 0.5),   # hollywood (Hollywood)
    ((900, 1950), 280, 230, 12.15, 0.5),   # beverly_map (Beverly Hills)
    ((2700, 2750), 280, 200, 12.81, 0.5),  # mansion (the mansion)
    ((2700, 4350), 280, 190, 21.58, 0.5),  # police (cluster reveal, after the snap)
    ((900, 3550), 280, 160, 22.04, 0.5),   # rodeo (the spending)
    ((900, 4350), 280, 170, 27.28, 0.5),   # cassette (the tapes)
    ((2700, 5150), 280, 340, 31.78, 0.5),  # courthouse (the trial)
    ((900, 5150), 280, 280, 39.39, 0.5),   # gavel (the conviction)
    ((1800, 5950), 280, 100, 44.76, 0.5),  # prison (still in prison)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "1989" at L3 (spoken "eighty-nine" 10.87), "1990" at L6
# (spoken "ninety" 30.77), "1996" at L8 (spoken "ninety-six" 41.43),
# "2025" at L9 (spoken "twenty-five" 44.76). Four cards, 1.4s each.
YEAR_CARDS = [(10.87, 12.27, "1989"), (30.77, 32.17, "1990"), (41.43, 42.83, "1996"), (44.76, 46.16, "2025")]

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
        text_center(d, 700, CTA_TITLE, font(SERIF, CTA_TITLE_PX), RED+(al,))
        text_center(d, 880, CTA_SUB1, font(MONO, 40), (220, 220, 212, al))
        text_center(d, 950, CTA_SUB2, font(MONO, 40), (220, 220, 212, al))
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

def build():
    CARDS.clear()
    # Papers at their line starts (x=1800 middle column — no x-overlap with
    # either photo column). P2 sits at y=3000 (not 2750) so it never meets
    # the mansion photo; P4 at y=5500 stays clear of the prison photo
    # (5836-6064) and of Row E.
    add(make_paper([('LYLE · 21', 36), ('ERIK · 18', 36)], 600, 260), 1800, 1900, 0, 3.97, "make_paper", 600, 260)
    add(make_paper([('IN THE DEN', 36), ('WATCHING TV', 36)], 600, 260), 1800, 3000, 0, 14.42, "make_paper", 600, 260)
    add(make_paper([('FIRST TRIAL', 36), ('NO VERDICT', 36)], 700, 260), 1800, 3500, 0, 37.14, "make_paper", 700, 260)
    add(make_paper([('50 YEARS TO LIFE', 36), ('PAROLE DENIED', 36)], 600, 260), 1800, 5150, 0, 44.41, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["mugshots"], 1400), 1800, 800, 0, 0.0, "make_card", 1400, PHOTO["mugshots"]["h"])
    add(make_card(IMG["hollywood"], 600), 2700, 1950, 2, 3.97, "make_card", 600, PHOTO["hollywood"]["h"])
    add(make_card(IMG["beverly_map"], 600), 900, 1950, -2, 9.32, "make_card", 600, PHOTO["beverly_map"]["h"])
    add(make_card(IMG["shotgun"], 600), 900, 2750, -2, 9.32, "make_card", 600, PHOTO["shotgun"]["h"])
    add(make_card(IMG["mansion"], 600), 2700, 2750, 2, 9.32, "make_card", 600, PHOTO["mansion"]["h"])
    add(make_card(IMG["rodeo"], 600, crop=CROPS["rodeo"]), 900, 3550, -2, 19.74, "make_card", 600, PHOTO["rodeo"]["h"])
    add(make_card(IMG["beverly_drive"], 600), 2700, 3550, 2, 19.74, "make_card", 600, PHOTO["beverly_drive"]["h"])
    add(make_card(IMG["police"], 600), 2700, 4350, 2, 19.74, "make_card", 600, PHOTO["police"]["h"])
    add(make_card(IMG["cassette"], 600), 900, 4350, -2, 25.21, "make_card", 600, PHOTO["cassette"]["h"])
    add(make_card(IMG["courthouse"], 600), 2700, 5150, 2, 31.68, "make_card", 600, PHOTO["courthouse"]["h"])
    add(make_card(IMG["gavel"], 600), 900, 5150, -2, 37.14, "make_card", 600, PHOTO["gavel"]["h"])
    add(make_card(IMG["prison"], 600), 1800, 5950, 0, 44.41, "make_card", 600, PHOTO["prison"]["h"])
    # ONE KILLED stamp, on the PLACE photo only (mansion, L4 "killed"
    # 17.55). Never on bodies — there are no body photos in this story.
    # It persists and is visible again in the L4/L5 cluster pull-back.
    return [(make_stamp("KILLED"), (2700, 2750), -12, 17.55, None)]

SHAKE_TIMES = (17.55,)  # stamp slam: KILLED x1 (mansion, "killed"); shake 0.35 s, RGB split 0.2 s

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
