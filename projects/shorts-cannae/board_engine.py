"""Cannae — SHORT (vertical 9:16). Doc short after the Lincoln pilot
(format approved by the user 2026-12-06) and the Thermopylae short —
copy the proven pattern.

Forked from projects/shorts-thermopylae/board_engine.py (the topic-agnostic
template). ONE continuous camera over one 3600x6400 board world (9:16
exactly — compact, no strips), typewriter tags, red rope network, KILLED
stamps, YEAR_CARD, CTA end card. NO warning/disclaimer/chapter/thesis code.
BGR frames, CRF 18 master. Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/cannae-s1/
BEAT-NOTES.md (2026-12-06). Voice 56.52s, film DUR 58.5s = 1,755 frames.
14 photos, each once; hannibal_route is the feathered background map, not a
card. ONE YEAR_CARD (216 BC at L3), THREE KILLED stamps (battlefield L1,
legion_attack L7, curia_julia L8 — all PLACE photos, never bodies). The
70,000 dead is POLYBIUS'S figure and DISPUTED (Livy ~48,000) — the voice
attributes it ("Polybius says..."). No portrait exists for Paullus or Varro
(substitutes only, never fabricated); the Hannibal bust is a later work,
never a portrait from life.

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
full newspaper page, any unattributed 70,000 figure, any portrait presented
as Hannibal/Paullus/Varro from life, any portrait of Paullus or Varro
(none exists). Tags type at 22 chars/s. No child, no blood close-up, no
bodies, no gore, no sexual detail.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    battlefield="cannae_battlefield.jpg", hannibal_bust="hannibal_bust.jpg",
    ofanto="ofanto.jpg", memorial="cannae_memorial.jpg",
    legion_attack2="legion_attack2.jpg", crescent_diagram="crescent_diagram.jpg",
    traj_battle="traj_battle.jpg", circle_diagram="circle_diagram.jpg",
    cavalry_carnuntum="cavalry_carnuntum.jpg", legion_attack="legion_attack.jpg",
    roman_camp="roman_camp.jpg", curia_julia="curia_julia.jpg",
    scipio_bust="scipio_bust.jpg", zama_engraving="zama_engraving.jpg",
    hannibal_route="hannibal_route.png").items()}
# No crops: no photo in this set carries unwanted modern content at its
# edges. PHOTO heights below are measured from the real image aspect.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.5  # 1,755 frames; voice 56.52 + 1.98 tail (film 58.5s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.5-58.5)
CTA_TITLE = "CANNAE"   # red serif title
CTA_SUB1 = "THE WORST DAY IN ROMAN HISTORY"  # the short's thesis (L2), mono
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
    ("battlefield", 1200, 800, 700), ("hannibal_bust", 2400, 800, 500),
    ("ofanto", 900, 1900, 600), ("memorial", 2700, 1900, 600),
    ("legion_attack2", 900, 2700, 600), ("crescent_diagram", 2700, 2700, 600),
    ("traj_battle", 900, 3550, 600), ("circle_diagram", 2700, 3550, 600),
    ("cavalry_carnuntum", 900, 4350, 500), ("legion_attack", 2700, 4350, 600),
    ("roman_camp", 900, 5150, 500), ("curia_julia", 2700, 5150, 550),
    ("scipio_bust", 900, 5950, 600), ("zama_engraving", 2700, 5950, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: hannibal_route (3840x2920, aspect 0.760) feathered behind the top
# area, like the longs' build_bg maps. MAP_W=1500 -> MAP_H = 1500*2920/3840
# = 1140. Board px, NOT R-multiplied: a map of world width 1500 occupies
# 1500 board px. Covers x 1050-2550, y 150-1290 (centre (1800, 720)) —
# behind the hub row. Wide enough that the map still covers >=20% of the
# frame at the z=0.55 year-card glide (825x627 = 25%).
MAP_KEY = "hannibal_route"
MAP_CX, MAP_CY = 1800, 720
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1050, 150, 1500, 1140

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
# Camera: start on the battlefield+bust hub row + hook z~0.55; glide down;
# punch-in z 0.85-0.90 on each named photo ON its trigger word, photo centre
# at screen y=600, cy = cy_photo + 360/z; cluster holds z 0.43-0.44 (two-column
# clusters need z<=0.44 for both columns to fit fully in frame at 1080
# wide); pull-back to full board z=0.30 completes at 56.5 (CTA text appears
# at CTA_T over the settling board). NEVER FROZEN: drift keys ~3s apart.
# Deliberate skips: L2 "Hannibal" (18.33) is NOT re-punched — Hannibal was
# punched at its L2 naming (9.14); L4 "Hannibal" (19.16) likewise; L5
# "crescent" (26.30) is NOT re-punched — the crescent was punched at 22.41.
# The year-card glide (12.6) holds the map through "BC" (13.79) before the
# legion punch at 15.38.
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: hub row + hook
     (1.00, 1200, 1224, 0.85, 0),    # battlefield punch (seventy)
     (1.7, 1200, 1224, 0.86, 0),     # battlefield hold
     (2.6, 1800, 1000, 0.55, 0),     # pull back (single afternoon...)
     (4.6, 1800, 1050, 0.55, 0),     # drift
     (6.11, 1800, 1100, 0.55, 0),    # L2 cluster (This is Cannae)
     (9.14, 2400, 1200, 0.90, 0),    # hannibal_bust punch (Hannibal)
     (9.8, 2400, 1200, 0.91, 0),     # bust hold
     (12.6, 1800, 720, 0.55, 0),     # map hold for year card (216 BC)
     (15.2, 1800, 720, 0.55, 0),     # hold the map through the year card (static camera; the card is the motion)
     (15.38, 900, 3079, 0.95, 0),    # legion_attack2 punch (Romans) — z 0.95 so the ofanto photo clears the top caption band (its box bottom sits at y~66, above slot y0=100)
     (15.9, 900, 3079, 0.96, 0),     # legion hold through caption 18 (ends 15.79) — the whip must not sweep photos through the caption bands mid-event
     (16.14, 2700, 2323, 0.85, 0),   # memorial punch (plain) — arrives 0.18s early so the +0.15 punch check lands on a settled framing
     (16.32, 2700, 2323, 0.85, 0),   # memorial hold at the trigger word
     (17.40, 900, 2323, 0.85, 0),    # ofanto punch (Aufidus)
     (18.1, 900, 2323, 0.86, 0),     # ofanto hold
     (19.16, 1800, 1900, 0.44, 0),   # L4 cluster Row A (Hannibal had only...)
     (21.0, 1800, 1950, 0.44, 0),    # drift
     (22.41, 2700, 3123, 0.85, 0),   # crescent_diagram punch (crescent)
     (23.1, 2700, 3123, 0.86, 0),    # crescent hold
     (25.16, 1800, 2700, 0.44, 0),   # L5 cluster Rows B/C
     (25.63, 900, 3973, 0.85, 0),    # traj_battle punch (smashed)
     (26.3, 900, 3973, 0.86, 0),     # traj hold
     (29.5, 900, 3973, 0.86, 0),     # traj hold (tag types through here)
     (31.03, 2700, 3973, 0.85, 0),   # circle_diagram punch (Then / trap closed)
     (31.7, 2700, 3973, 0.86, 0),    # circle hold
     (34.82, 900, 4750, 0.90, 0),    # cavalry punch (Hasdrubal's) — w500 needs z>=0.864
     (35.5, 900, 4750, 0.91, 0),     # cavalry hold
     (37.55, 2700, 4773, 0.85, 0),   # legion_attack punch (Paullus)
     (38.2, 2700, 4773, 0.86, 0),    # legion hold
     (40.3, 2700, 4773, 0.86, 0),    # legion hold through KILLED stamp 2 (40.01)
     (41.17, 900, 5550, 0.90, 0),    # roman_camp punch (Varro) — w500 needs z>=0.864
     (41.8, 900, 5550, 0.91, 0),     # roman_camp hold
     (43.67, 2700, 5573, 0.85, 0),   # curia_julia punch (Livy)
     (44.3, 2700, 5573, 0.86, 0),    # curia hold
     (45.3, 2700, 5573, 0.86, 0),    # curia hold through KILLED stamp 3 (45.27)
     (46.0, 1800, 5300, 0.43, 0),    # L8 cluster Rows E/F
     (48.5, 1800, 5450, 0.44, 0),    # slow drift (camera never frozen)
     (49.43, 1800, 5800, 0.43, 0),   # L9 cluster Rows E/F lower
     (52.5, 1800, 5850, 0.435, 0),   # slow drift through "fourteen years later"
     (53.02, 900, 6350, 0.90, 0),    # scipio_bust punch (Scipio)
     (53.7, 900, 6350, 0.91, 0),     # scipio hold
     (54.09, 2700, 6350, 0.90, 0),   # zama_engraving punch (Zama)
     (54.5, 2700, 6350, 0.90, 0),    # hold through CTA_T
     (56.5, 1800, 3200, 0.30, 0),    # slow pull-back to full board
     (58.5, 1800, 3200, 0.30, 0),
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
        ("battlefield", "SEVENTY THOUSAND", 0.0, "below1", 0),
        ("hannibal_bust", "HANNIBAL", 9.14, "below1", 0),
        ("ofanto", "THE RIVER AUFIDUS", 17.02, "below1", 0),
        ("crescent_diagram", "THE CRESCENT", 22.41, "below1", 0),
        ("traj_battle", "BENT BACKWARD", 27.10, "below1", 0),
        ("circle_diagram", "THE TRAP CLOSED", 31.03, "below1", 0),
        ("cavalry_carnuntum", "HASDRUBAL'S CAVALRY", 34.82, "below1", 0),
        ("legion_attack", "PAULLUS", 37.55, "below1", 0),
        ("curia_julia", "EIGHTY SENATORS", 43.67, "below1", 0),
        ("scipio_bust", "SCIPIO", 53.02, "below1", 0),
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
    ((1564, 800), (2136, 800), 0.0, 1.2),       # battlefield -> hannibal_bust
    ((1200, 1137), (1200, 1320), 0.0, 1.2),     # battlefield -> rail
    ((900, 1320), (900, 1662), 12.6, 1.2),      # rail -> ofanto
    ((2700, 1320), (2700, 1661), 12.6, 1.2),    # rail -> memorial
    ((900, 2138), (900, 2440), 12.6, 1.2),      # ofanto -> legion_attack2
    ((2700, 2139), (2700, 2480), 19.16, 1.2),   # memorial -> crescent_diagram
    ((900, 2960), (900, 3311), 25.16, 1.2),     # legion_attack2 -> traj_battle
    ((2700, 2920), (2700, 3330), 31.03, 1.2),   # crescent_diagram -> circle_diagram
    ((900, 3789), (900, 3961), 31.03, 1.2),     # traj_battle -> cavalry_carnuntum
    ((2700, 3770), (2700, 4136), 37.55, 1.2),   # circle_diagram -> legion_attack
    ((900, 4739), (900, 4759), 37.55, 1.2),     # cavalry_carnuntum -> roman_camp (short: tall photos nearly touch)
    ((2700, 4564), (2700, 4770), 43.67, 1.2),   # legion_attack -> curia_julia
    ((900, 5541), (900, 5555), 49.43, 1.2),     # roman_camp -> scipio_bust (short: tall photos nearly touch)
    ((2700, 5530), (2700, 5705), 49.43, 1.2),   # curia_julia -> zama_engraving
    ((1164, 1900), (2386, 1900), 12.6, 1.2),    # cross-link Row A
    ((1214, 2700), (2461, 2700), 19.16, 1.2),   # cross-link Row B
    ((1214, 3550), (2386, 3550), 25.16, 1.2),   # cross-link Row C (keeps red in frame on the traj->circle whip)
    ((1164, 4350), (2386, 4350), 31.03, 1.2),   # cross-link Row D (keeps red in frame on the cavalry->legion whip)
    ((1164, 5150), (2411, 5150), 41.17, 1.2),   # cross-link Row E (t0 Varro: keeps red in frame on the roman_camp->curia whip)
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# Red ovals: helmet (hub), xerxes, leonidas_head, kolonos (KILLED stamp
# site), epitaph. Each draws on its narration beat (t0 = the naming word
# start).
ELLS = [
    ((1200, 800), 300, 320, 1.00, 0.5),    # battlefield hub (seventy)
    ((2400, 800), 220, 300, 9.14, 0.5),    # hannibal_bust (Hannibal)
    ((2700, 2700), 280, 200, 22.41, 0.5),  # crescent_diagram (crescent)
    ((2700, 4350), 280, 200, 37.55, 0.5),  # legion_attack (Paullus)
    ((2700, 5150), 260, 340, 43.67, 0.5),  # curia_julia (senators)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. ONE distinct year in this short: "480 BC" at L3 (spoken
# "four" 8.57, "Christ" ends 10.15). Card 8.46-11.0 covers it. ~2.5s.
YEAR_CARDS = [(12.6, 15.2, "216 BC")]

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
    # either photo column). P4 is 750 wide (20 chars) — it fits the middle
    # gap (1350-2250 clears both columns).
    add(make_paper([('SEVENTY THOUSAND', 36)], 650, 220), 1800, 1750, 0, 0.0, "make_paper", 650, 220)
    add(make_paper([('EIGHTY-SIX THOUSAND', 36)], 700, 220), 1800, 3050, 0, 12.6, "make_paper", 700, 220)
    add(make_paper([('ONE IN FIVE', 36)], 500, 220), 1800, 4750, 0, 43.67, "make_paper", 500, 220)
    add(make_paper([('FOURTEEN YEARS LATER', 36)], 750, 220), 1800, 6150, 0, 49.43, "make_paper", 750, 220)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["battlefield"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["battlefield"]["h"])
    add(make_card(IMG["hannibal_bust"], 500), 2400, 800, 2, 0.0, "make_card", 500, PHOTO["hannibal_bust"]["h"])
    add(make_card(IMG["ofanto"], 600), 900, 1900, 2, 12.6, "make_card", 600, PHOTO["ofanto"]["h"])
    add(make_card(IMG["memorial"], 600), 2700, 1900, -2, 12.6, "make_card", 600, PHOTO["memorial"]["h"])
    add(make_card(IMG["legion_attack2"], 600), 900, 2700, 2, 12.6, "make_card", 600, PHOTO["legion_attack2"]["h"])
    add(make_card(IMG["crescent_diagram"], 600), 2700, 2700, -2, 19.16, "make_card", 600, PHOTO["crescent_diagram"]["h"])
    add(make_card(IMG["traj_battle"], 600), 900, 3550, 2, 25.16, "make_card", 600, PHOTO["traj_battle"]["h"])
    add(make_card(IMG["circle_diagram"], 600), 2700, 3550, -2, 31.03, "make_card", 600, PHOTO["circle_diagram"]["h"])
    add(make_card(IMG["cavalry_carnuntum"], 500), 900, 4350, 2, 31.03, "make_card", 500, PHOTO["cavalry_carnuntum"]["h"])
    add(make_card(IMG["legion_attack"], 600), 2700, 4350, -2, 37.55, "make_card", 600, PHOTO["legion_attack"]["h"])
    add(make_card(IMG["roman_camp"], 500), 900, 5150, 2, 37.55, "make_card", 500, PHOTO["roman_camp"]["h"])
    add(make_card(IMG["curia_julia"], 550), 2700, 5150, -2, 43.67, "make_card", 550, PHOTO["curia_julia"]["h"])
    add(make_card(IMG["scipio_bust"], 600), 900, 5950, 2, 49.43, "make_card", 600, PHOTO["scipio_bust"]["h"])
    add(make_card(IMG["zama_engraving"], 600), 2700, 5950, -2, 49.43, "make_card", 600, PHOTO["zama_engraving"]["h"])
    # THREE stamps, all on PLACE photos, never bodies. Each persists to the
    # end of the film.
    return [(make_stamp("KILLED"), (1200, 800), -12, 2.17, None),    # battlefield — the 70,000 dead
            (make_stamp("KILLED"), (2700, 4350), -12, 40.01, None),  # legion_attack — Paullus died
            (make_stamp("KILLED"), (2700, 5150), -12, 45.27, None)]  # curia_julia — eighty senators

SHAKE_TIMES = (2.17, 40.01, 45.27)  # stamp slams: KILLED on battlefield / legion_attack / curia_julia; shake 0.35 s, RGB split 0.2 s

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
