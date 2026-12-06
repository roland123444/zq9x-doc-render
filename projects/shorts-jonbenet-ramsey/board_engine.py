"""JonBenet Ramsey — SHORT (vertical 9:16, #31). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Graff Diamonds Heist vertical short engine
(projects/shorts-graff/board_engine.py), itself forked from
Frank Abagnale / Troy / Lincoln. ONE continuous camera over one
3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card.
NO warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/jonbenet-ramsey-s1/
(BEAT-NOTES.md + STATE.md). Voice 54.657s, film DUR 56.7s = 1,701 frames.
12 photos, each once; Boulder map (DPLA, public domain) as the background
map hub. Three YEAR_CARDs (1996 at L1, 1999 at L7, 2008 at L8). Two stamps:
KILLED on the Ramsey house photo (L1, "dead" — place photo only, never a
body photo) and STILL OPEN on the police-car photo (L9, "open" — fades
before the CTA).

SAFETY (hard lines, from BEAT-NOTES.md): NO portrait of JonBenet anywhere
in the short. No child in distress, no sexual detail ever. KILLED stamp
ONLY on the house photo. Burke Ramsey is NOT named anywhere. No
mortuary / crime-scene / body photos exist in this build at all. No
film/documentary still or poster, no news-agency photo, no fake photo of
a real person. NO free portrait of John or Patsy Ramsey exists (the
Wikipedia Patsy Ramsey image is fair-use, non-free — NOT used); the
parents are carried by the house + the ransom-note document card.
The 2008 family clearance is presented only as the 2008 event, never as
the case being solved. The TITLES.md title ("28 Years") is used verbatim
on the end card; the "nearly 30 years" update is the user's call at
upload time.

ASSETS (all verified on Wikimedia Commons, licence + source in
assets/CREDITS.json): house = "Picture for Seminar.jpg" (Jahnaiyabonaparte,
CC BY-SA 4.0) — the Ramsey house, 755 15th Street, Boulder; flatirons =
"Flatirons Sunrise.jpg" (Tyler Cipriani, CC BY-SA 4.0); christmas_tree =
"1996 U.S. Capitol Christmas Tree" (PD, generic, labelled generic);
staircase = "Old wooden house's steep staircase in Seki-Juku" (Odyssey,
CC BY-SA 2.0, generic); writing_hands = "M. Klein's hands, writing"
(Wellcome, CC BY 4.0, generic); basement_stairs = Stirling Carnegie
Library basement stairs (CC BY-SA 4.0, generic); fingerprint =
"Fingerprint Evidence" (frankieleon, CC BY 2.0, generic); pearl_street =
Pearl Street, Boulder in winter (Tony Webster, CC BY 2.0); courthouse =
Boulder County Historic Courthouse (Tony Webster, CC BY 2.0); dna_lab =
Armed Forces DNA Identification Laboratory analysts 2018 (PD, generic);
police_car = US Park Police car (Tony Hisgett, CC BY 2.0, generic);
grave = JonBenet Ramsey grave, Marietta GA (Taurusrus, CC BY-SA 3.0,
memorial place photo); boulder_map = Map of Boulder Colorado (DPLA, PD).
The ransom note is a PAPER transcription card, never presented as the
original. The grave photo is 329x438 (small source — soft at punch size;
it is never punched, only shown in the Row E cluster + full board).

ADAPTATION NOTES (machinery kept from the Graff engine):
 1. Frame W,H = 1080,1920; board WW,WH = 3600,6400; R = 2.0.
 2. B&W BY CONSTRUCTION: make_card converts EVERY image to pure grayscale
    unconditionally (.convert("L").convert("RGB")); no sepia branch, no
    colour path anywhere. build_bg has the Boulder map (MAP_KEY set).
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
    row + vertical chains down each column (each photo linked to the one
    above it) + cross-links at Rows A and C. Every rope draws progressively
    on its photo's narration beat. Width max(4, int(8*z)) px.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.50-0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: KILLED on the house (L1, "dead") — it stays for the whole film;
    STILL OPEN on the police car (L9, "open") — it fades before the CTA.
    Each stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).
 10. TAG CONTAINMENT (Armstrong rule): the camera never glides away from
    a punch until its tag dies (t0+4.0); every move off a punch is a 0.05s
    snap. Cluster glides happen only while no tag is live.

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person, any
film/documentary still or poster, any news-agency photo, any portrait of
JonBenet, any mention of Burke Ramsey, any sexual detail, any suspect
theory stated as fact, any presentation of the 2008 clearance as the case
being solved. Tags type at 22 chars/s. No child in distress, no blood
close-up, no bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    house="house.jpg", flatirons="flatirons.jpg",
    christmas_tree="christmas_tree.jpg", staircase="staircase.jpg",
    writing_hands="writing_hands.jpg", basement_stairs="basement_stairs.jpg",
    fingerprint="fingerprint.jpg", pearl_street="pearl_street.jpg",
    courthouse="courthouse.jpg", dna_lab="dna_lab.jpg",
    police_car="police_car.jpg", grave="grave.jpg",
    boulder_map="boulder_map.jpg").items()}
# Crops: none. Every photo is used full-frame as gathered (the grave is
# small-source 329x438 and is never punched — cluster + full board only).
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 56.7  # 1,701 frames; voice 54.657 + 2.0 tail (film 56.7s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (53.1-57.1)
CTA_TITLE = "JONBEN\u00c9T RAMSEY"   # red serif title (TITLES.md #31, verbatim)
CTA_SUB1 = "THE 6-YEAR-OLD FOUND IN HER OWN BASEMENT"  # mono (959px at 40px mono; <=1000px, >=40px margins)
CTA_SUB2 = "WATCH THE FULL STORY ON THE CHANNEL"  # mono (839px at 40px mono; spoken in L9 + on screen)

def font(p, s): return ImageFont.truetype(p, int(s))
def clamp(x, a=0, b=1): return max(a, min(b, x))
def ss(x): x = clamp(x); return x * x * (3 - 2 * x)
def ramp(t, t0, dur): return ss((t - t0) / dur)
def ease(x): x = clamp(x); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def backout(x, s=1.7): x = clamp(x) - 1; return 1 + (s+1)*x**3 + s*x**2

# ---------- layout ----------
# key -> (centre world, wworld). h_world is measured from the real image
# aspect at import (PIL .size only, no pixels). Layout: hub row y~800 —
# house (650w) at (1200,800), flatirons (650w) at (2400,800); two columns
# x=900 / x=2700, rows A-E y 1900-5100. World heights h are measured from
# the real image aspect.
LAYOUT = [
    ("house", 1200, 800, 650), ("flatirons", 2400, 800, 650),
    ("christmas_tree", 900, 1900, 550), ("staircase", 2700, 1900, 600),
    ("writing_hands", 900, 2700, 600), ("basement_stairs", 2700, 2700, 600),
    ("fingerprint", 900, 3500, 600), ("pearl_street", 2700, 3500, 600),
    ("courthouse", 900, 4300, 650), ("dna_lab", 2700, 4300, 600),
    ("police_car", 900, 5100, 650), ("grave", 2700, 5100, 500),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Background map: vintage Map of Boulder, Colorado (DPLA, public domain),
# feathered behind the hub row. MAP_* constants are the audit's
# map-inside-board check values; build_bg draws the map when MAP_KEY set.
MAP_KEY = "boulder_map"
MAP_CX, MAP_CY = 1800, 892
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 235, 1600, 1315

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
# while the camera is still on the photo. Cluster holds z=0.43-0.55, cx=1800
# (both columns + papers fully in frame). Final pull-back to full board
# z=0.30.
# Camera: start on the hub + hook z~0.60; punch new_bond_street at "forty"
# (1.53); punch mayfair_street at the L2 start (3.16) and hold it through
# the 2009 year card (4.25) and "Graff" (6.09); glide down; punch black_cab
# at "taxi" (9.46); punch latex_mask at "masks" (17.03, z=0.90 — the mask
# is 500w, so 0.85 would give only 425px); punch diamond_ring at
# "forty-three" (24.95) and diamond_necklace at "necklaces" (27.99);
# punch blue_bmw at "escaped" (33.11) and silver_mercedes at "Mercedes"
# (35.40); punch mobile_phone at "phone" (37.87); punch woolwich_court at
# "Kassaye" (43.46, 23 YEARS stamp) and hold it through "Calderwood"
# (47.39, 21 YEARS stamp); punch diamonds_close at L9 (50.94, NEVER FOUND
# stamp). Pull-back to full board z=0.30 completes at 56.0 (CTA text
# appears at CTA_T 53.1 over the settling board). NEVER FROZEN: drift keys
# ~4s apart. Deliberate skips: dover_street is NOT punched — the getaway
# route through Dover Street is not narrated (omitted for duration); it
# rides the Row D cluster holds and the full-board reveal. L6 "hostage"
# (30.76) is NOT punched on any photo — the assistant is a private
# individual with no photo; the blue_bmw punch at 33.11 covers L6.
K = [
     (0.0, 1200, 1224, 0.60, 0),     # opening: on the house (hook tag fits in frame)
     (1.26, 1200, 1224, 0.85, 0),    # house punch ("dead") + KILLED stamp
     (1.9, 1200, 1224, 0.86, 0),     # house hold
     (2.6, 1200, 1210, 0.87, 0),     # house drift
     (3.5, 1200, 1210, 0.87, 0),     # house hold
     (4.03, 1200, 1210, 0.87, 0),    # house hold — move only after tag 1 dies (4.0)
     (4.08, 900, 2324, 0.85, 0),     # christmas_tree punch (0.05s snap; "nineteen" + 1996 year card)
     (4.7, 900, 2324, 0.86, 0),      # christmas hold
     (5.6, 900, 2310, 0.87, 0),      # christmas drift (L2 start)
     (6.5, 900, 2310, 0.87, 0),      # christmas hold
     (7.5, 900, 2290, 0.88, 0),      # christmas drift
     (8.03, 900, 2290, 0.88, 0),     # christmas hold — move only after tag 2 dies (8.08)
     (8.37, 900, 2290, 0.88, 0),     # pre-snap hold
     (8.42, 2700, 2324, 0.85, 0),    # staircase punch ("found") (0.05s snap)
     (9.1, 2700, 2324, 0.86, 0),     # staircase hold
     (10.02, 2700, 2310, 0.87, 0),   # staircase drift ("hundred" — $118,000 beat)
     (11.0, 2700, 2310, 0.87, 0),    # staircase hold
     (12.0, 2700, 2290, 0.88, 0),    # staircase drift
     (12.42, 2700, 2290, 0.88, 0),   # staircase hold — tag 3 dies 12.42
     (12.56, 2700, 2290, 0.88, 0),   # pre-snap hold
     (12.61, 900, 3124, 0.85, 0),    # writing_hands punch ("two") (0.05s snap)
     (13.3, 900, 3124, 0.86, 0),     # writing hold
     (14.22, 900, 3110, 0.87, 0),    # writing drift ("written")
     (15.2, 900, 3110, 0.87, 0),     # writing hold
     (16.2, 900, 3090, 0.88, 0),     # writing drift
     (16.61, 900, 3090, 0.88, 0),    # writing hold — tag 4 dies 16.61
     (18.77, 1800, 2700, 0.53, 0),   # Row B cluster arrival (glide 16.61-18.77; L4 start)
     (19.5, 1800, 2700, 0.54, 0),    # Row B cluster drift
     (20.5, 1800, 2690, 0.55, 0),    # Row B cluster drift
     (21.73, 1800, 2690, 0.55, 0),   # Row B cluster hold ("father")
     (22.61, 1800, 2690, 0.55, 0),   # pre-snap hold
     (22.66, 2700, 3124, 0.85, 0),   # basement_stairs punch ("basement") (0.05s snap)
     (23.3, 2700, 3124, 0.86, 0),    # basement hold
     (24.83, 2700, 3110, 0.87, 0),   # basement drift (L5 start)
     (26.16, 2700, 3110, 0.87, 0),   # basement hold ("strangulation" — same framing, no move)
     (27.0, 2700, 3090, 0.88, 0),    # basement drift
     (28.31, 2700, 3090, 0.88, 0),   # basement hold ("fractured") — tag 5 died 26.66
     (28.9, 2700, 3080, 0.89, 0),     # basement drift (hold — a glide here sweeps the board and leaves caption 39 with no free slot)
     (29.4, 2700, 3070, 0.89, 0),     # basement drift
     (29.77, 2700, 3070, 0.89, 0),    # pre-snap hold
     (29.82, 1800, 3500, 0.50, 0),   # Row C cluster arrival (0.05s snap; L6 start)
     (30.5, 1800, 3500, 0.51, 0),    # Row C cluster drift
     (32.27, 1800, 3490, 0.52, 0),   # Row C cluster hold ("police")
     (33.5, 1800, 3490, 0.52, 0),    # Row C cluster hold
     (34.55, 1800, 3490, 0.52, 0),   # pre-snap hold
     (34.60, 900, 3924, 0.85, 0),    # fingerprint punch ("charged") (0.05s snap)
     (35.3, 900, 3924, 0.86, 0),     # fingerprint hold
     (35.63, 900, 3910, 0.87, 0),    # fingerprint drift (1999 year card opens)
     (36.77, 900, 3910, 0.87, 0),    # fingerprint hold ("grand")
     (37.5, 900, 3890, 0.88, 0),     # fingerprint drift
     (38.6, 900, 3890, 0.88, 0),     # fingerprint hold — tag 6 dies 38.60
     (38.90, 900, 3890, 0.88, 0),    # pre-snap hold — tag 6 died 38.60
     (38.95, 900, 4724, 0.85, 0),    # courthouse punch ("but") (0.05s snap)
     (39.4, 900, 4724, 0.86, 0),     # courthouse hold
     (39.87, 900, 4710, 0.87, 0),    # courthouse drift ("refused")
     (40.8, 900, 4710, 0.87, 0),     # courthouse hold
     (41.58, 900, 4690, 0.88, 0),    # courthouse drift (2008 year card opens)
     (42.5, 900, 4690, 0.88, 0),     # courthouse hold
     (42.72, 900, 4690, 0.88, 0),    # courthouse hold — tag 7 dies 42.72
     (44.14, 900, 4680, 0.89, 0),    # courthouse drift
     (44.19, 2700, 4724, 0.85, 0),   # dna_lab punch ("unknown") (0.05s snap)
     (44.9, 2700, 4724, 0.86, 0),    # dna hold
     (45.78, 2700, 4710, 0.87, 0),   # dna drift ("cleared")
     (46.8, 2700, 4710, 0.87, 0),    # dna hold
     (47.8, 2700, 4690, 0.88, 0),    # dna drift
     (48.16, 2700, 4690, 0.88, 0),   # dna hold — tag 8 dies 48.19
     (48.21, 1800, 5100, 0.50, 0),   # Row E cluster arrival (0.05s snap; L9 start)
     (49.0, 1800, 5100, 0.51, 0),    # Row E cluster drift
     (50.22, 1800, 5100, 0.51, 0),   # pre-snap hold
     (50.27, 900, 5524, 0.85, 0),    # police_car punch ("open") (0.05s snap) + STILL OPEN stamp
     (51.0, 900, 5524, 0.86, 0),     # police hold
     (51.49, 900, 5510, 0.87, 0),    # police drift ("note")
     (52.5, 900, 5510, 0.87, 0),     # police hold
     (52.7, 900, 5524, 0.86, 0),     # hold through CTA_T
     (54.27, 900, 5524, 0.86, 0),    # police hold — tag 9 dies 54.27
     (56.0, 1800, 3200, 0.30, 0),    # pull-back to full board (CTA text over the settling board)
     (56.7, 1800, 3200, 0.30, 0),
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
# Every t0 is an exact word start in voice/words.json — the PUNCH word for
# tags 3-9 (they type while the camera is on their photo). Tag 1 is the hook
# tag; tag 2 names the day after Christmas (the year itself is on the
# YEAR_CARD, never only small paper text). No tag for L5 (the autopsy beat
# is carried by the STRANGULATION paper + the basement punch) and none for
# the grave (small source, never punched — it rides the Row E cluster).
# Tag 9 ("STILL OPEN") uses slot "above": the police punch centres the
# photo at screen y=600, so a below1 tag (y~800) would sit under the CTA
# title (y 700-810) once the end card opens at 52.7 — proof 1 showed the
# red title striking through the tag. Above the photo (y~345) it is clear.
TAGS = [
        ("house", "BOULDER \u00b7 COLORADO", 0.0, "below1", 0),
        ("christmas_tree", "THE DAY AFTER CHRISTMAS", 4.08, "below1", 0),
        ("staircase", "JONBENET RAMSEY \u2014 6", 8.42, "below1", 0),
        ("writing_hands", "TWO AND A HALF PAGES", 12.61, "below1", 0),
        ("basement_stairs", "THE BASEMENT", 22.66, "below1", 0),
        ("fingerprint", "NO ONE EVER CHARGED", 34.60, "below1", 0),
        ("courthouse", "GRAND JURY \u00b7 1999", 38.95, "below1", 0),
        ("dna_lab", "UNKNOWN MALE DNA", 44.19, "below1", 0),
        ("police_car", "STILL OPEN", 50.27, "above", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the hub row + vertical
# chains down each column (each photo linked to the one above it) +
# cross-links at Rows A and C. A rope's t0 is the later of the two photos
# it joins. Every rope draws progressively on its photo's narration beat.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the house hub to every photo —
# the rail is the spoke distributor (house -> rail spoke, rail -> Row A,
# chains down each column, cross-links at Rows A and C, house -> flatirons
# opening rope). Direct centre-to-centre spokes were rejected: they would
# cross every intermediate photo in the columns. Every rope draws
# progressively on its photo's narration beat (t0 = the later of the two
# photos it joins). du 1.2. Endpoints sit on photo rect edges (border 14)
# so the audit's near_photo (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1539, 800), (2061, 800), 0.0, 1.2),       # house -> flatirons (the house + the city)
    ((1200, 1058), (1200, 1320), 0.0, 1.2),     # house -> rail
    ((2400, 990), (2400, 1320), 0.0, 1.2),      # flatirons -> rail
    ((900, 1320), (900, 1547), 0.0, 1.2),       # rail -> christmas_tree
    ((2700, 1320), (2700, 1685), 5.60, 1.2),    # rail -> staircase
    ((900, 2253), (900, 2465), 12.13, 1.2),     # christmas_tree -> writing_hands
    ((2700, 2115), (2700, 2461), 18.77, 1.2),   # staircase -> basement_stairs
    ((900, 2935), (900, 3261), 29.82, 1.2),     # writing_hands -> fingerprint
    ((2700, 2939), (2700, 3286), 29.82, 1.2),   # basement_stairs -> pearl_street
    ((900, 3739), (900, 4070), 35.54, 1.2),     # fingerprint -> courthouse
    ((2700, 3714), (2700, 4086), 41.47, 1.2),   # pearl_street -> dna_lab
    ((900, 4530), (900, 4871), 48.21, 1.2),     # courthouse -> police_car
    ((2700, 4514), (2700, 4753), 48.21, 1.2),   # dna_lab -> grave
    ((1189, 1900), (2386, 1900), 5.60, 1.2),    # cross-link Row A
    ((1214, 3500), (2386, 3500), 29.82, 1.2),   # cross-link Row C
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: new_bond (hook), mayfair, black_cab, latex_mask, diamond_ring,
# blue_bmw, mobile_phone, woolwich_court, diamonds_close. Each draws on its
# narration beat (t0 = the naming word start). Dover Street has no oval —
# it is not named in the narration.
ELLS = [
    ((1200, 800), 280, 180, 1.26, 0.5),    # house ("dead")
    ((900, 1900), 240, 280, 3.44, 0.5),    # christmas_tree ("Christmas" — tall photo, tall oval)
    ((2700, 1900), 260, 170, 8.42, 0.5),   # staircase ("found")
    ((900, 2700), 260, 180, 14.22, 0.5),   # writing_hands ("written")
    ((2700, 2700), 260, 180, 22.66, 0.5),  # basement_stairs ("basement")
    ((900, 3500), 260, 180, 32.27, 0.5),   # fingerprint ("police" — cluster framing)
    ((900, 4300), 280, 180, 36.77, 0.5),   # courthouse ("grand")
    ((2700, 4300), 260, 170, 44.19, 0.5),  # dna_lab ("unknown")
    ((900, 5100), 280, 180, 50.27, 0.5),   # police_car ("open")
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "2009" at L2 (spoken "two thousand and nine", "two"
# 4.25-4.41), "2010" at L8 (spoken "two thousand and ten", "two"
# 42.14-42.30). 2.5s each. Never only small paper text.
YEAR_CARDS = [(4.08, 6.58, "1996"), (35.63, 38.13, "1999"), (41.58, 44.08, "2008")]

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
    # Papers. P1 "$118,000" sits at (2200,1500) so it is visible during the
    # staircase punch (8.42-12.42); P3 "S.B.T.C." at (1800,3300) rides the
    # Row B/C clusters; P4 "STRANGULATION / SKULL FRACTURE" at (2400,3900)
    # is visible during the basement punch; P5 "NO ONE EVER CHARGED" at
    # (1800,4700) rides the Row C cluster; P6 "UNKNOWN MALE 1 / CODIS" at
    # (2400,5600) is visible during the dna_lab punch. The ransom note is
    # a PAPER transcription card, never presented as the original. No
    # "$118,000 = John's bonus" card (verified but not in the script).
    # No sexual detail, no autopsy detail beyond the narrated cause.
    add(make_paper([('$118,000', 36)], 600, 200), 2200, 1500, 0, 8.42, "make_paper", 600, 200)
    add(make_paper([('S.B.T.C.', 36)], 600, 200), 1800, 3300, 0, 16.38, "make_paper", 600, 200)
    add(make_paper([('STRANGULATION', 36), ('SKULL FRACTURE', 36)], 600, 260), 2400, 3900, 0, 24.83, "make_paper", 600, 260)
    add(make_paper([('NO ONE EVER CHARGED', 36)], 700, 200), 1800, 4700, 0, 29.82, "make_paper", 700, 200)
    add(make_paper([('UNKNOWN MALE 1', 36), ('CODIS', 36)], 600, 260), 2400, 5600, 0, 41.47, "make_paper", 600, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo. The grave (329x438 source) is never punched.
    add(make_card(IMG["house"], 650), 1200, 800, -2, 0.0, "make_card", 650, PHOTO["house"]["h"])
    add(make_card(IMG["flatirons"], 650), 2400, 800, 2, 0.0, "make_card", 650, PHOTO["flatirons"]["h"])
    add(make_card(IMG["christmas_tree"], 550), 900, 1900, -2, 0.0, "make_card", 550, PHOTO["christmas_tree"]["h"])
    add(make_card(IMG["staircase"], 600), 2700, 1900, 2, 5.60, "make_card", 600, PHOTO["staircase"]["h"])
    add(make_card(IMG["writing_hands"], 600), 900, 2700, -2, 12.13, "make_card", 600, PHOTO["writing_hands"]["h"])
    add(make_card(IMG["basement_stairs"], 600), 2700, 2700, 2, 18.77, "make_card", 600, PHOTO["basement_stairs"]["h"])
    add(make_card(IMG["fingerprint"], 600), 900, 3500, -2, 29.82, "make_card", 600, PHOTO["fingerprint"]["h"])
    add(make_card(IMG["pearl_street"], 600), 2700, 3500, 2, 29.82, "make_card", 600, PHOTO["pearl_street"]["h"])
    add(make_card(IMG["courthouse"], 650), 900, 4300, -2, 35.54, "make_card", 650, PHOTO["courthouse"]["h"])
    add(make_card(IMG["dna_lab"], 600), 2700, 4300, 2, 41.47, "make_card", 600, PHOTO["dna_lab"]["h"])
    add(make_card(IMG["police_car"], 650), 900, 5100, -2, 48.21, "make_card", 650, PHOTO["police_car"]["h"])
    add(make_card(IMG["grave"], 500), 2700, 5100, 2, 48.21, "make_card", 500, PHOTO["grave"]["h"])
    # Two stamps: KILLED on the house (L1, "dead") — a PLACE photo only,
    # never a body photo; it stays for the whole film. STILL OPEN on the
    # police car (L9, "open") — it fades before the CTA at 52.7.
    return [(make_stamp("KILLED"), (1200, 800), -12, 1.26, None),
            (make_stamp("STILL OPEN"), (900, 5100), -12, 50.27, 52.7)]

SHAKE_TIMES = (1.26, 50.27)  # stamp slams: KILLED ("dead") + STILL OPEN ("open"); shake 0.35 s, RGB split 0.2 s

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
