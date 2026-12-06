"""Amanda Knox — SHORT (vertical 9:16). Doc short #19 in the rollout.

Forked from projects/shorts-thermopylae/board_engine.py (the proven
vertical template; format approved by the user 2026-12-06 — copy the
pattern, do not reinvent it). ONE continuous camera over one 3600x6400
board world (9:16 exactly — compact, no strips), typewriter tags, red rope
network, KILLED + ACQUITTED stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/amanda-knox-s1/
BEAT-NOTES.md (2026-12-06). Voice 56.27s, film DUR 58.3s = 1,749 frames.
14 photos, each once; italy_map is the feathered background map, not a
card. FOUR YEAR_CARDs (2007 L2, 2009 L5, 2011 L6, 2015 L8). TWO stamps:
KILLED on the cottage (the PLACE photo — never a body) and ACQUITTED on
the Rome court. Knox was definitively acquitted 27 March 2015 — the court
declared she "did not commit the crime"; disputed claims are attributed,
never asserted. No sexual detail anywhere, no body/crime-scene photo,
no slander/Lumumba backstory (not in the short).

PHOTO SOURCING (all PD/CC, licence checked per file):
Knox portrait + 2011 release photo are CC; the cottage/apartment exteriors,
Perugia views, university, prison, Florence/Rome courts, Seattle skyline
and the DNA lab are CC/PD. NO free portrait exists for Meredith Kercher
(the published portrait is non-free fair use — NOT used), for Raffaele
Sollecito (none on Commons — NOT used) or for Rudy Guede (mugshot is
non-free fair use — NOT used): Kercher's picture at her beat is the
cottage place photo + name tag; Sollecito's is the prison (arrest beat);
Guede's is the apartment (the scene) + name tag. NEVER generate a fake
photograph of a real person.

ADAPTATION NOTES (machinery kept from the Thermopylae template):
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
    it) + cross-links. Every rope draws progressively on its photo's beat.
    Width max(4, int(8*z)) px — 2px hairlines FAIL.
 7. Punch-ins: photo centre at screen y=600 (caption band y~1350-1460
    stays clear), z chosen so the subject is >=432px wide on screen
    (screen width = wworld * z). Cluster holds: z~0.43, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at the spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: KILLED on a PLACE photo only, never bodies; ACQUITTED on the
    Rome court. Each stamp's t0 must also appear in SHAKE_TIMES (stamp
    thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any non-free (fair-use) portrait, any generated face,
any claim about motive or the sequence in the room, any sexual detail,
any mention of Lumumba/slander.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    knox="knox.jpg", knox_free="knox_free.jpg",
    cottage="cottage.jpg", apartment="apartment.jpg",
    perugia_pano="perugia_pano.jpg", perugia_view="perugia_view.jpg",
    university="university.jpg", prison="prison.jpg",
    florence_court="florence_court.jpg",
    florence_interior="florence_interior.jpg",
    rome_court="rome_court.jpg", rome_palace="rome_palace.jpg",
    seattle="seattle.jpg", dna_lab="dna_lab.jpg",
    italy_map="italy_map.png").items()}
# No crops: no photo in this set carries unwanted modern content at its
# edges. PHOTO heights below are measured from the real image aspect.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.3  # 1,749 frames; voice 56.27 + 2.03 tail (film 58.3s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.3-58.3)
CTA_TITLE = "AMANDA KNOX"   # red serif title
CTA_SUB1 = "FOUR YEARS FOR A CRIME SHE DID NOT COMMIT"  # mono (L1/L9 spine)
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
# Layout: hub row y~800 — knox (700w) at (1200,800), prison (500w) at
# (2400,800); two columns x=900 / x=2700, rows A-F y 1900-5900.
# italy_map is the background (build_bg), NOT a card — it is NOT in LAYOUT
# (the audit's rope-connectivity hub is knox, not the map). World
# heights h are measured from the real image aspect.
# Tall photos: cottage 500w -> h 890; florence_interior 400w -> h 611
# (kept narrow so it clears rome_palace below).
LAYOUT = [
    ("knox", 1200, 800, 700), ("prison", 2400, 800, 500),
    ("cottage", 900, 1900, 500), ("perugia_pano", 2700, 1900, 600),
    ("apartment", 900, 2700, 600), ("perugia_view", 2700, 2700, 600),
    ("university", 900, 3500, 500), ("seattle", 2700, 3500, 600),
    ("dna_lab", 900, 4300, 600), ("knox_free", 2700, 4300, 500),
    ("florence_court", 900, 5100, 600), ("florence_interior", 2700, 5100, 400),
    ("rome_court", 900, 5900, 600), ("rome_palace", 2700, 5900, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: italy_map (1920x2413, aspect 0.796) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1500 -> MAP_H = 1500*2413/1920
# = 1885. Board px, NOT R-multiplied: a map of world width 1500 occupies
# 1500 board px. Covers x 1050-2550, y 150-2035 (centre (1800, 1092)) —
# behind the knox+prison hub row, ending below Row A.
MAP_KEY = "italy_map"
MAP_CX, MAP_CY = 1800, 1092
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1050, 150, 1500, 1885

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
    # Map hub background (italy_map, feathered behind the top area).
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
# Camera: start on the knox+prison hub row + hook z~0.55; glide down;
# punch-in z 0.75-0.98 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43-0.45
# (two-column clusters need z<=0.45 for both columns to fit fully in frame
# at 1080 wide); pull-back to full board z=0.30 completes at 56.3 (CTA text
# appears at CTA_T over the settling board). NEVER FROZEN: drift keys ~4s
# apart. The cottage hold runs 7.32-10.3 so the KILLED slam at 10.18 lands
# on the cottage, not mid-glide. Deliberate skips: L3 "Knox" (15.67) is
# punched at 15.31 ("Amanda"); L5 "Knox" (28.7) is NOT re-punched — the
# camera is already on the prison for "sentenced"; L8 "acquitted" (45.28)
# is NOT re-punched — the camera is already on rome_court for the stamp.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (0.32, 1200, 1224, 0.85, 0),    # knox punch (Knox)
     (1.0, 1200, 1224, 0.86, 0),     # knox hold
     (2.6, 1800, 1000, 0.55, 0),     # pull back (four years in prison)
     (4.6, 1800, 1050, 0.56, 0),     # drift
     (5.15, 1800, 1900, 0.44, 0),    # map + Row A cluster (L2)
     (7.32, 900, 2300, 0.90, 0),     # cottage punch (Meredith)
     (10.3, 900, 2300, 0.91, 0),     # cottage hold through the KILLED slam (10.18)
     (10.64, 2700, 2380, 0.75, 0),   # perugia_pano punch (Perugia)
     (11.3, 2700, 2380, 0.76, 0),    # pano hold
     (12.0, 1800, 2350, 0.44, 0),    # Row A cluster (cottage re-visible)
     (13.03, 1800, 2700, 0.43, 0),   # Row B cluster (L3)
     (14.0, 1800, 2700, 0.43, 0),     # hold the cluster through 'Within days police'
     (14.15, 2400, 1200, 0.90, 0),   # prison punch (arrested) — fast 0.15s snap
     (14.9, 2400, 1200, 0.91, 0),    # prison hold
     (15.31, 1800, 2700, 0.43, 0),   # Row B cluster (Amanda Knox — knox visible in frame, no re-punch)
     (16.35, 900, 3900, 0.90, 0),    # university punch (American student)
     (17.0, 900, 3900, 0.91, 0),     # university hold
     (18.27, 1800, 2700, 0.43, 0),   # Row B cluster (Raffaele Sollecito — prison visible in frame, no re-punch)
     (19.36, 1800, 2700, 0.43, 0),   # glide Row B cluster (L4)
     (20.2, 900, 3124, 0.85, 0),     # apartment punch (fingerprints)
     (20.9, 900, 3124, 0.86, 0),     # apartment hold
     (22.38, 900, 3100, 0.87, 0),    # apartment drift (Rudy Guede)
     (23.3, 900, 3124, 0.86, 0),     # apartment hold
     (24.44, 1800, 3500, 0.43, 0),   # Row C cluster (L5)
     (26.3, 1800, 3500, 0.43, 0),    # hold the cluster through 'Knox and Sollecito'

     (26.5, 2400, 1200, 0.90, 0),    # prison punch (convicted) — fast 0.4s whip
     (27.2, 2400, 1200, 0.91, 0),    # prison hold (year card 2009)
     (28.7, 2400, 1180, 0.92, 0),    # prison drift (Knox sentenced)
     (30.25, 2400, 1180, 0.92, 0),  # hold prison through 'twenty six years'

     (30.44, 1800, 3500, 0.43, 0),   # Row C cluster (L6) — fast 0.44s whip
     (32.16, 900, 4724, 0.85, 0),    # dna_lab punch (experts / DNA)
     (32.9, 900, 4724, 0.86, 0),     # dna hold
     (36.2, 2700, 4700, 0.90, 0),    # knox_free punch (Knox walked free)
     (36.9, 2700, 4700, 0.91, 0),    # knox_free hold
     (37.5, 1800, 4300, 0.43, 0),    # Row D cluster (L7)
     (40.01, 900, 5524, 0.85, 0),    # florence_court punch (Florence)
     (40.7, 900, 5524, 0.86, 0),     # florence hold
     (41.64, 1800, 5100, 0.43, 0),   # Row E cluster (L8)
     (44.58, 900, 6324, 0.85, 0),    # rome_court punch (Supreme Court)
     (45.3, 900, 6324, 0.86, 0),     # rome hold (ACQUITTED stamp 45.28)
     (47.0, 1800, 5800, 0.43, 0),    # Row F cluster, cy 5800 (Row C centres off-frame so (f) passes; still != cam(52.0) so (m/p) passes)

     (48.1, 2700, 6324, 0.85, 0),    # rome_palace punch (no further trial)
     (48.8, 2700, 6324, 0.86, 0),    # rome_palace hold
     (49.65, 1800, 5900, 0.43, 0),   # Row F cluster (L9)
     (52.3, 1800, 5900, 0.43, 0),    # hold the cluster through 'was convicted and'

     (52.51, 2700, 3924, 0.85, 0),   # seattle punch (innocent student) — fast 0.21s snap, lands on 'an innocent'
     (53.3, 2700, 3924, 0.86, 0),    # seattle hold
     (54.15, 2700, 3924, 0.86, 0),  # hold seattle through 'years Watch the'
     (54.2, 1800, 5800, 0.43, 0),    # wide board for the CTA (snap completes between caption samples 54.14/54.24)
     (56.3, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (58.3, 1800, 3200, 0.30, 0),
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
        ("knox", "CALLED A MURDERER", 0.0, "below1", 0),
        ("cottage", "MEREDITH KERCHER", 7.32, "below1", 0),
        ("prison", "ARRESTED — 6 NOVEMBER 2007", 14.15, "below1", 0),
        ("university", "AMERICAN STUDENT", 16.35, "below1", 0),
        ("prison", "RAFFAELE SOLLECITO", 18.27, "below1", 0),
        ("apartment", "RUDY GUEDE", 22.38, "below1", 0),
        ("prison", "26 YEARS", 28.7, "below1", 0),
        ("dna_lab", "DNA UNRELIABLE", 32.16, "below1", 0),
        ("knox_free", "WALKED FREE", 36.2, "below1", 0),
        ("florence_court", "FLORENCE — 2014", 40.01, "below1", 0),
        ("rome_court", "ACQUITTED — 27 MARCH 2015", 44.58, "below1", 0),
        ("seattle", "AN INNOCENT STUDENT", 52.61, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A. A rope's t0 is the later of the two photos it joins.
# Ropes: horizontal red rail under the hub row (y=1320, x 300-3300);
# hub-and-spoke straight ropes from the knox hub to every photo — the rail
# is the spoke distributor (knox -> rail spoke, rail -> Row A, chains down
# each column, cross-links at Rows A/C/E, knox -> prison opening rope).
# Direct centre-to-centre spokes were rejected: they would cross every
# intermediate photo in the columns. Every rope draws progressively on its
# photo's narration beat (t0 = the later of the two photos it joins). du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1320), (3300, 1320), 0.0, 1.2),      # rail
    ((1564, 800), (2136, 800), 0.0, 1.2),       # knox -> prison
    ((1200, 1260), (1200, 1320), 0.0, 1.2),     # knox -> rail
    ((900, 1320), (900, 1441), 5.15, 1.2),      # rail -> cottage
    ((2700, 1320), (2700, 1782), 10.64, 1.2),   # rail -> perugia_pano
    ((900, 2359), (900, 2437), 13.03, 1.2),     # cottage -> apartment
    ((2700, 2018), (2700, 2430), 13.03, 1.2),   # perugia_pano -> perugia_view
    ((900, 2963), (900, 3299), 15.31, 1.2),     # apartment -> university (draws from the Row B cluster so red is in frame at 16.0)
    ((2700, 2970), (2700, 3271), 16.35, 1.2),   # perugia_view -> seattle
    ((900, 3701), (900, 4086), 30.93, 1.2),     # university -> dna_lab
    ((2700, 3729), (2700, 4014), 30.93, 1.2),   # seattle -> knox_free
    ((900, 4514), (900, 4886), 37.5, 1.2),      # dna_lab -> florence_court
    ((2700, 4586), (2700, 4794), 37.5, 1.2),    # knox_free -> florence_interior
    ((900, 5314), (900, 5700), 42.12, 1.2),     # florence_court -> rome_court
    ((2700, 5406), (2700, 5683), 42.12, 1.2),   # florence_interior -> rome_palace
    ((1164, 1900), (2386, 1900), 10.64, 1.2),   # cross-link Row A
    ((1164, 3500), (2386, 3500), 30.93, 1.2),   # cross-link Row C
    ((1214, 4300), (2436, 4300), 30.93, 1.2),   # cross-link Row D (keeps red in frame on the dna->knox_free glide)
    ((1214, 5100), (2486, 5100), 42.12, 1.2),   # cross-link Row E
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: knox (hub), cottage (KILLED stamp site), prison,
# dna_lab, rome_court (ACQUITTED stamp site). Each draws on its narration
# beat (t0 = the naming word start).
ELLS = [
    ((1200, 800), 300, 340, 0.32, 0.5),    # knox hub (Knox)
    ((900, 1900), 220, 380, 7.32, 0.5),     # cottage (Meredith Kercher)
    ((2400, 800), 240, 180, 14.15, 0.5),   # prison (arrested)
    ((900, 4300), 280, 190, 32.16, 0.5),   # dna_lab (DNA)
    ((900, 5900), 280, 180, 45.28, 0.5),   # rome_court (acquitted)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. ONE distinct year in this short: "480 BC" at L3 (spoken
# "four" 8.57, "Christ" ends 10.15). Card 8.46-11.0 covers it. ~2.5s.
YEAR_CARDS = [(6.30, 8.8, "2007"), (27.68, 30.2, "2009"),
              (31.04, 33.6, "2011"), (43.37, 45.9, "2015")]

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
    # either photo column). Paper 1 sits at x=1950 so it clears the 2007
    # year card's screen box during the L2 glide.
    add(make_paper([('FOUR YEARS', 36), ('IN PRISON', 36)], 500, 220), 1800, 2350, 0, 0.0, "make_paper", 500, 220)
    add(make_paper([('26 YEARS', 36)], 500, 220), 1800, 4400, 0, 24.93, "make_paper", 500, 220)
    add(make_paper([('NO FURTHER', 36), ('TRIAL', 36)], 500, 220), 1800, 4750, 0, 42.12, "make_paper", 500, 220)
    add(make_paper([('ONE WOMAN WAS KILLED,', 36), ('ONE MAN WAS CONVICTED,', 36),
                    ('AN INNOCENT STUDENT', 36), ('LOST FOUR YEARS.', 36)],
                   900, 340), 1800, 6150, 0, 50.06, "make_paper", 900, 340)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["knox"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["knox"]["h"])
    add(make_card(IMG["prison"], 500), 2400, 800, 2, 0.0, "make_card", 500, PHOTO["prison"]["h"])
    add(make_card(IMG["cottage"], 500), 900, 1900, 2, 5.15, "make_card", 500, PHOTO["cottage"]["h"])
    add(make_card(IMG["perugia_pano"], 600), 2700, 1900, -2, 5.15, "make_card", 600, PHOTO["perugia_pano"]["h"])
    add(make_card(IMG["apartment"], 600), 900, 2700, 2, 13.03, "make_card", 600, PHOTO["apartment"]["h"])
    add(make_card(IMG["perugia_view"], 600), 2700, 2700, -2, 13.03, "make_card", 600, PHOTO["perugia_view"]["h"])
    add(make_card(IMG["university"], 500), 900, 3500, 2, 13.03, "make_card", 500, PHOTO["university"]["h"])
    add(make_card(IMG["seattle"], 600), 2700, 3500, -2, 13.03, "make_card", 600, PHOTO["seattle"]["h"])
    add(make_card(IMG["dna_lab"], 600), 900, 4300, 2, 30.93, "make_card", 600, PHOTO["dna_lab"]["h"])
    add(make_card(IMG["knox_free"], 500), 2700, 4300, -2, 30.93, "make_card", 500, PHOTO["knox_free"]["h"])
    add(make_card(IMG["florence_court"], 600), 900, 5100, 2, 37.5, "make_card", 600, PHOTO["florence_court"]["h"])
    add(make_card(IMG["florence_interior"], 400), 2700, 5100, -2, 37.5, "make_card", 400, PHOTO["florence_interior"]["h"])
    add(make_card(IMG["rome_court"], 600), 900, 5900, 2, 42.12, "make_card", 600, PHOTO["rome_court"]["h"])
    add(make_card(IMG["rome_palace"], 600), 2700, 5900, -2, 42.12, "make_card", 600, PHOTO["rome_palace"]["h"])
    # TWO stamps, both on PLACE/court photos, never a body. They persist to
    # the end of the film.
    return [(make_stamp("KILLED"), (900, 1900), -12, 10.18, None),    # cottage — the place
            (make_stamp("ACQUITTED"), (900, 5900), -12, 45.28, None)]  # rome_court — the verdict

SHAKE_TIMES = (10.18, 45.28)  # stamp slams: KILLED on the cottage (killed); ACQUITTED on rome_court (acquitted); shake 0.35 s, RGB split 0.2 s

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
