"""Cleopatra — SHORT (vertical 9:16). TOPIC-AGNOSTIC TEMPLATE board engine.

Forked from the Troy vertical short engine
(projects/shorts-troy/board_engine.py). ONE continuous camera over one
3600x6400 board world (9:16 exactly — compact, no strips), typewriter
tags, red rope network, verdict stamps, YEAR_CARDs, CTA end card. NO
warning/disclaimer/chapter/thesis code. BGR frames, CRF 18 master.
Renders on GitHub only; never run locally.

STATUS: FILLED from ~/workspace/long-form-videos/doc-shorts/cleopatra-s1/
(BEAT-NOTES.md + STATE.md). Voice 56.67s, film DUR 58.7s = 1,761 frames.
12 photos, each once; roman_republic_44bc is the feathered background map,
not a card. Five YEAR_CARDs (51 BC at L2, 47 BC at L4, 44 BC at L5,
41 BC at L6, 31 BC at L7), one KILLED stamp (rome_forum, L5 — Caesar
murdered in Rome, place photo only, never a body).

LEGEND vs EVIDENCE (standing rule, BEAT-NOTES.md): the bed-sack entry is
Plutarch's account only (script attributes it: "so Plutarch tells it");
Caesarion's paternity is attributed to Cleopatra ("the child she called
Caesar's"); the asp is NOT asserted (script says only "took her own life").
All photos are real (Berlin busts, Antony+Cleopatra tetradrachm, Dendera
relief of Cleopatra + Caesarion, Medinaceli naval relief, Qaitbay Citadel,
Pompey's Pillar, Cleopatra's Gate at Tarsus, Roman Forum, AEGVPTO CAPTA
denarius); no fake photograph of a real person anywhere. The two Actium
map variants on Commons are Russian-labelled — REJECTED; the battle beat
uses the Medinaceli relief instead. The first Dendera candidate was a
stereo pair — REJECTED; the relief used is the 1870s Lechevalier photo
("Ptolomée Césarion et Cléopâtre", CC BY 2.0). Augustus of Prima Porta is
PD per the Commons API (the prep note said CC BY-SA 3.0 — API wins;
see PROOF-REPORT.md).

ADAPTATION NOTES (machinery kept from the Troy engine):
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
    (screen width = wworld * z). Cluster holds: z~0.55, cx=1800.
    Full-board reveal: z=0.30, centre (1800,3200).
 8. YEAR_CARD: screen overlay, big bold serif + red underline (text y=420,
    underline y=670), at each spoken year moment. CTA_T = DUR-4.0: dim
    board + red serif title + mono lines, fade to black over the last 0.6s.
 9. Stamps: verdict stamps on PLACE photos only, never bodies.
    The stamp's t0 must also appear in SHAKE_TIMES (stamp thud + shake).

Forbidden in this build (do not reintroduce): word-timed text, on-screen
photo credits, Bebas/Inter on screen, globes, blue-green maps, colour or
sepia photos, music beds, any mortuary or crime-scene photograph, any
full newspaper page, any fake photograph of a real person. Tags type at
22 chars/s. No child, no blood close-up, no bodies, no gore, no sexual
detail. No Russian-labelled map, no stereo-pair photo, no amateur diagram.
"""
import numpy as np, cv2, math, sys, subprocess, os, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(
    cleopatra_bust="cleopatra_bust.jpg", green_caesar="green_caesar.jpg",
    tetradrachm="tetradrachm.jpg", alexandria_harbour="alexandria_harbour.jpg",
    alexandria_ruins="alexandria_ruins.jpg", dendera_relief="dendera_relief.jpg",
    rome_forum="rome_forum.jpg", tarsus="tarsus.jpg",
    actium_relief="actium_relief.jpg", augustus_prima_porta="augustus_prima_porta.jpg",
    qaitbay="qaitbay.jpg", aegypto_capta="aegypto_capta.jpg",
    roman_republic_44bc="bg_map.jpg").items()}
# Crops: none — every photo used full-frame as gathered.
CROPS = {}

W, H, FPS = 1080, 1920, 30
DUR = 58.7  # 1,761 frames; voice 56.67 + 2.03 tail (film 58.7s)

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
CTA_T = DUR - 4.0  # end card: dim board + title + CTA, last ~4s (54.7-58.7)
CTA_TITLE = "CLEOPATRA"   # red serif title
CTA_SUB1 = "THE QUEEN WHO SEDUCED TWO EMPIRES"  # mono (TITLES.md #23)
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
# Layout: hub row y~800 — cleopatra_bust (700w) at (1200,800),
# green_caesar (600w) at (2400,800); two columns x=900 / x=2700,
# rows A-E y 1900/2800/3700/4600/5500 (spread so the bottom strip is not
# empty). roman_republic_44bc is the background (build_bg), NOT a card —
# it is NOT in LAYOUT (the audit's rope-connectivity hub is
# cleopatra_bust, not the map). World heights h are measured from the
# real image aspect.
LAYOUT = [
    ("cleopatra_bust", 1200, 800, 700), ("green_caesar", 2400, 800, 600),
    ("tetradrachm", 900, 1900, 500), ("alexandria_harbour", 2700, 1900, 600),
    ("alexandria_ruins", 900, 2800, 600), ("dendera_relief", 2700, 2800, 500),
    ("rome_forum", 900, 3700, 600), ("tarsus", 2700, 3700, 500),
    ("actium_relief", 900, 4600, 600), ("augustus_prima_porta", 2700, 4600, 500),
    ("aegypto_capta", 900, 5500, 500), ("qaitbay", 2700, 5500, 600),
]
PHOTO = {}
for _k, _cx, _cy, _w in LAYOUT:
    _iw, _ih = Image.open(IMG[_k]).size
    if _k in CROPS:
        _x0, _y0, _x1, _y1 = CROPS[_k]
        _iw, _ih = _x1 - _x0, _y1 - _y0
    PHOTO[_k] = dict(c=(_cx, _cy), w=_w, h=_w * _ih / _iw)
# Map hub: roman_republic_44bc (Roman Republic 44 BC, English-labelled,
# Alexandria + Actium marked) feathered behind the top area, like the
# longs' build_bg maps. MAP_W=1600 -> MAP_H = 990 (aspect 1.616). Board
# px, NOT R-multiplied: a map of world width 1600 occupies 1600 board
# px. Covers x 1000-2600, y 300-1290 (centre (1800, 795)) — behind the
# bust hub row, ending above Row A.
MAP_KEY = "roman_republic_44bc"
MAP_CX, MAP_CY = 1800, 795
MAP_X0, MAP_Y0, MAP_W, MAP_H = 1000, 300, 1600, 990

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
    # Map hub background (roman_republic_44bc, feathered behind the top area).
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
# while the camera is still on the photo. Cluster holds z=0.55, cx=1800.
# Final pull-back to full board z=0.30.
# Camera: start on the bust hub row + hook z~0.55; glide down; punch-in
# z 0.85-0.90 on each named photo ON its trigger word, photo centre at
# screen y=600, cy = cy_photo + 360/z; cluster holds z 0.55 (two-column
# clusters need z<=0.55 for both columns to fit fully in frame at 1080
# wide); pull-back to full board z=0.30 starting at 57.1 (CTA text appears
# at CTA_T 54.7 over the settling aegypto punch; pull-back waits until tag 18 has faded). NEVER FROZEN: drift keys
# ~4s apart. Deliberate skips: L1 "Rome" (3.45) is NOT re-punched — the
# tetradrachm hold carries the tail; L4 "Caesar" (18.55) punches the
# Dendera relief (the mother+son image) rather than a third bust punch;
# L8 "Octavian" (46.16) is NOT re-punched — punched at its L7 naming
# (38.30), the qaitbay punch carries "took Alexandria".
K = [
     (0.0, 1800, 900, 0.55, 0),      # opening: bust hub row + hook
     (0.47, 2400, 1224, 0.85, 0),    # caesar punch ("Julius")
     (1.27, 2400, 1224, 0.86, 0),    # caesar hold — 0.1s snap 1.27->1.37 to the tetradrachm punch; the old 0.37s whip slid live tag 1 off-frame right at 1.2 (t)
     (1.37, 900, 2309, 0.88, 0),     # tetradrachm punch ("Mark")
     (2.0, 900, 2309, 0.89, 0),      # tetradrachm hold
     (3.0, 900, 2300, 0.89, 0),      # tetradrachm drift
     (5.37, 900, 2300, 0.89, 0),     # tetradrachm HOLD until tag 2 ("MARK ANTONY", t0 1.37) has faded (t0+4.0) — the old 4.5 cluster glide slid the live tag off-frame left (t) and left no caption slot in the whip
     (5.94, 1200, 1224, 0.85, 0),    # bust punch ("Cleopatra")
     (7.9, 1200, 1224, 0.86, 0),     # bust hold — 0.11s snap 7.9->8.01 to the harbour punch (Troy pattern); the old slow whip left caption 10 slotless and slid tag 3 off-frame left (t)
     (8.01, 2700, 2309, 0.88, 0),    # harbour punch ("Egypt")
     (8.7, 2700, 2309, 0.89, 0),     # harbour hold (year card 51 BC 8.85)
     (12.26, 2700, 2309, 0.89, 0),   # harbour hold until tag 4 ("QUEEN OF EGYPT · 51 BC", alive until 12.01) has faded — 0.1s snap 12.26->12.36 to the ruins punch; the old 8.7->10.5 glide + 10.5 cluster slid live tags 3/4 off-frame (t) at 9.6-11.1 (the 10.5 cluster framing puts the harbour's 546px tag past the right edge while it is still alive)
     (12.36, 900, 3209, 0.88, 0),    # ruins punch ("Three")
     (15.33, 900, 3209, 0.89, 0),    # ruins hold — 0.1s snap 15.33->15.43 to the caesar re-punch, so the 15.35 caption-grid sample lands at the ruins-hold endpoint (the old 0.13s snap put it mid-whip and left caption 20 slotless)
     (15.43, 2400, 1224, 0.85, 0),   # caesar re-punch ("Caesar" — bedroll)
     (18.4, 2400, 1224, 0.86, 0),    # caesar hold (bedroll 16.22, Plutarch 17.08) — 0.15s snap 18.4->18.55 to the dendera punch; the old 2.45s glide left caption 22 slotless and the 18.0/18.5 frames red-less (l)
     (18.55, 2700, 3209, 0.88, 0),   # dendera punch ("Caesar" L4)
     (19.2, 2700, 3209, 0.89, 0),    # dendera hold
     (20.35, 2700, 3200, 0.90, 0),   # dendera drift (year card 47 BC 20.35)
     (22.22, 2700, 3200, 0.90, 0),   # dendera hold ("Caesarion")
     (25.2, 2700, 3200, 0.90, 0),    # dendera hold — 0.16s snap 25.2->25.36 to the forum punch; the old 22.22->24.5 glide + cluster slid live tag 7 ("CAESARION", alive until 26.22) off-frame right at 23.6-24.8 (t), and the 24.5 cluster only ever shows 2 appeared photos (forum/tarsus not yet appeared) so it failed (e)/(g) too
     (25.36, 900, 4109, 0.88, 0),    # forum punch ("Caesar" L5)
     (26.0, 900, 4109, 0.89, 0),     # forum hold (year card 44 BC 26.32; KILLED 25.89)
     (28.6, 900, 4109, 0.90, 0),     # forum hold — 0.12s snap 28.6->28.72 to the dendera re-punch; the old drift+whip left caption 34 slotless and swept paper P2 through the 44 BC year card (h)
     (28.72, 2700, 3209, 0.88, 0),   # dendera re-punch ("Caesarion" — heir)
     (30.8, 2700, 3209, 0.89, 0),    # dendera hold — 0.13s snap 30.8->30.93 to the tetradrachm re-punch; the old 1.53s glide slid live tag 9 ("CAESARION — HER HEIR", alive until 32.72) off-frame right at 30.0-30.1 (t)
     (30.93, 900, 2309, 0.88, 0),    # tetradrachm re-punch ("Mark" L6)
     (31.9, 900, 2309, 0.89, 0),     # tetradrachm hold — 0.11s snap 31.9->32.01 to the tarsus punch; the old 0.51s whip left caption 38 slotless
     (32.01, 2700, 4109, 0.88, 0),   # tarsus punch ("Tarsus")
     (32.6, 2700, 4109, 0.89, 0),    # tarsus hold (year card 41 BC 32.59)
     (34.77, 2700, 4100, 0.90, 0),   # tarsus drift ("won him too")
     (35.82, 1800, 4200, 0.55, 0),   # glide to Row D (L7 starts)
     (38.30, 2700, 5009, 0.88, 0),   # augustus punch ("Octavian")
     (41.07, 2700, 5009, 0.89, 0),   # augustus hold — 0.1s snap 41.07->41.17 to the actium punch; the run-3 middle arc (40.0, 1900, 4700) fixed (l) at 40.0/40.5 but slid live tag 12 ("OCTAVIAN — THE THIRD MAN", alive until 42.30) off-frame right at 39.5-40.5 (t); holding augustus keeps the oval centred (l) and the tag in frame (t)
     (41.17, 900, 5009, 0.88, 0),    # actium punch ("Actium")
     (41.8, 900, 5009, 0.89, 0),     # actium hold (year card 31 BC 41.94)
     (43.47, 900, 5000, 0.90, 0),    # actium drift ("At Actium" L8)
     (47.07, 900, 5000, 0.90, 0),    # actium hold — 0.1s snap 47.07->47.17 to the qaitbay punch; the old 43.47->45.5 glide + 45.5 cluster slid live tags 13/14 off-frame left at 44.4-44.9 (t) — the 591px tag 14 on the left-column actium cannot sit in a two-column cluster framing while alive, and no single dx fits both the punch and the cluster (5px conflict each way)
     (47.17, 2700, 5909, 0.88, 0),   # qaitbay punch ("Alexandria" — took Alexandria)
     (47.95, 2700, 5909, 0.89, 0),   # qaitbay hold — 0.12s snap 47.95->48.07 to the bust re-punch; the old 0.27s snap left caption 57 slotless (it spans the whip)
     (48.07, 1200, 1224, 0.85, 0),   # bust re-punch ("Cleopatra" — took her own life; 0.12s snap, Troy pattern)
     (48.7, 1200, 1224, 0.86, 0),    # bust hold
     (50.36, 1200, 1224, 0.86, 0),   # bust hold — 0.1s snap 50.36->50.46 to the L9 cluster, aligned to caption 61's grid (its samples are at 50.36+k*0.1, so no sample lands mid-snap); the old 50.4->50.5 snap put a sample mid-whip and left caption 61 slotless
     (50.46, 1800, 3300, 0.55, 0),    # L9 cluster Rows A-D (8 photos + 3 papers) — cy 3300 (not 3200) so live tag 16's box is FULLY off-frame here (at cy 3200 its bottom edge sat at y=19 and failed (t))
     (51.06, 1800, 3300, 0.55, 0),    # cluster hold — 0.1s snap 51.06->51.16 back to the bust, again grid-aligned (caption 61's samples at 51.06/51.16 are the endpoints)
     (51.16, 1200, 1224, 0.86, 0),   # bust hold ("The last queen of Egypt")
     (52.9, 1200, 1224, 0.86, 0),    # bust hold — 0.11s snap 52.9->53.01 to the aegypto punch; the old 1.79s glide left captions 62/63 slotless
     (53.01, 900, 5909, 0.88, 0),    # aegypto punch ("Egypt" — became a Roman province)
     (53.7, 900, 5909, 0.89, 0),     # aegypto hold
     (54.7, 900, 5909, 0.89, 0),     # hold the punch through CTA_T (CTA text over the settling board)
     (57.1, 900, 5909, 0.89, 0),     # HOLD the aegypto punch until 57.1 — tag 18 ("EGYPT — A ROMAN PROVINCE", alive until 57.01) must have faded before the pull-back starts; the run-2 edit only moved the pull-back TARGET to 57.1, so the glide still ran 54.7->57.1 and swept the live tag across paper P5 (t)/(f)
     (58.7, 1800, 3200, 0.30, 0),    # pull-back to full board (57.1->58.7, 1.6s)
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
# Tag 1 ("SHE WON OVER CAESAR") has dx=-40: at the 0.0s hub framing its
# box would otherwise end at x=1088, past the 1080 frame edge (t) — dx=-20
# measured 8px too far right in audit run 1.
# ("THE FLEET BROKE AND FLED") uses slot "below2" so it cannot collide
# with tag 13 ("ACTIUM · 31 BC", below1, still alive until 45.17); tag 16
# ("SHE TOOK HER OWN LIFE") likewise "below2" vs tag 17 below1. Tag 11
# ("TARSUS · 41 BC") uses slot "above" with dx=-140: below1 puts its
# 363px box past the right edge during the 34.77->35.82 cluster glide
# (t, 35.4-35.8) and any dx that fixes containment collides with paper P3;
# above the photo it clears the year card (bottom 409 < card top 420),
# the dendera photo and P3 at every framing.
TAGS = [
        ("green_caesar", "SHE WON OVER CAESAR", 0.0, "below1", -40),
        ("tetradrachm", "MARK ANTONY", 1.37, "below1", 0),
        ("cleopatra_bust", "CLEOPATRA VII", 5.94, "below1", 0),
        ("alexandria_harbour", "QUEEN OF EGYPT \u00b7 51 BC", 8.01, "below1", -20),
        ("alexandria_ruins", "DRIVEN FROM THE THRONE", 12.36, "below1", 0),
        ("green_caesar", "HIDDEN IN A BEDROLL", 15.43, "below1", 0),
        ("dendera_relief", "CAESARION", 22.22, "below1", 0),
        ("rome_forum", "MURDERED IN ROME \u00b7 44 BC", 25.89, "below1", 0),
        ("dendera_relief", "CAESARION \u2014 HER HEIR", 28.72, "below1", 0),
        ("tetradrachm", "MARK ANTONY", 30.93, "below1", 0),
        ("tarsus", "TARSUS \u00b7 41 BC", 32.01, "above", -140),
        ("augustus_prima_porta", "OCTAVIAN \u2014 THE THIRD MAN", 38.30, "below1", 0),
        ("actium_relief", "ACTIUM \u00b7 31 BC", 41.17, "below1", 0),
        ("actium_relief", "THE FLEET BROKE AND FLED", 43.47, "below2", 0),
        ("qaitbay", "ALEXANDRIA TAKEN", 47.17, "below1", 0),
        ("cleopatra_bust", "SHE TOOK HER OWN LIFE", 48.07, "below2", 0),
        ("cleopatra_bust", "THE LAST QUEEN OF EGYPT", 51.22, "below1", 0),
        ("aegypto_capta", "EGYPT \u2014 A ROMAN PROVINCE", 53.01, "below1", 0),
       ]
TAG_FONT_PX = 38
TAG_CPS = 22  # typing speed, chars/s
# ropes: straight segments (A, B, t0, du). Rail under the map + vertical
# chains down each column (each photo linked to the one above it) + one
# cross-link at Row A + the hub pair link (bust <-> caesar). A rope's t0
# is normally the later of the two photos it joins (its narration beat);
# eight chain ropes draw ONE WORD EARLIER (the word before the later
# photo is named) so red is already on screen when the camera arrives at
# the next punch — audit run 1 failed (l) at 12.0/18.0/18.5/25.0/32.0/
# 37.5/38.0/40.0/40.5/41.0/47.0/53.0 because the camera arrived just
# before the rope/oval started. du 1.2.
# Endpoints sit on photo rect edges (border 14) so the audit's near_photo
# (margin 5) maps each endpoint to its photo.
LINES = [
    ((300, 1450), (3300, 1450), 0.0, 1.2),      # rail
    ((1564, 800), (2086, 800), 0.0, 1.2),       # bust -> caesar (the two conquests)
    ((1200, 1278), (1200, 1450), 0.0, 1.2),     # bust -> rail
    ((2400, 1282), (2400, 1450), 0.0, 1.2),     # caesar -> rail
    ((900, 1450), (900, 1766), 1.37, 1.2),      # rail -> tetradrachm
    ((2700, 1450), (2700, 1661), 8.01, 1.2),    # rail -> harbour
    ((900, 2034), (900, 2588), 10.92, 1.2),     # tetradrachm -> ruins (draws at "to" 10.92, one word before "Three" — ruins also appears here; (b)/(l) at 12.0)
    ((900, 3012), (900, 3486), 24.22, 1.2),     # ruins -> forum (draws at "Caesar's" 24.22, one word before "murdered" — (l) at 25.0)
    ((900, 3914), (900, 4357), 39.47, 1.2),     # forum -> actium (draws at "Rome" 39.47 — (l) at 40.5/41.0, with the 40.2 middle arc)
    ((900, 4843), (900, 5250), 52.45, 1.2),     # actium -> aegypto (draws at "dead" 52.45 — (l) at 53.0)
    ((2700, 2139), (2700, 2453), 17.08, 1.2),   # harbour -> dendera (draws at "Plutarch" 17.08 — dendera also appears here; (l) at 18.0/18.5)
    ((2700, 3147), (2700, 3499), 31.20, 1.2),   # dendera -> tarsus (draws at "Antony" 31.20 — (l) at 32.0)
    ((2700, 3901), (2700, 4211), 37.11, 1.2),   # tarsus -> augustus (draws at "Alexandria" 37.11 — (l) at 37.5/38.0)
    ((2700, 4989), (2700, 5286), 46.16, 1.2),   # augustus -> qaitbay (draws at "Octavian" 46.16 — (l) at 47.0)
    ((1164, 1900), (2386, 1900), 5.94, 1.2),    # cross-link Row A
]
# red ovals: (centre, rx, ry, t0, du) — draw on the narration beat.
# One per named photo: bust (the queen), caesar, tetradrachm (the pair),
# harbour (Egypt), dendera (Caesarion), forum (the murder), tarsus,
# augustus (the third man), actium (the battle), qaitbay (Alexandria
# taken), aegypto (the province).
ELLS = [
    ((2400, 800), 260, 300, 0.47, 0.5),    # green_caesar (Julius)
    ((900, 1900), 260, 160, 1.37, 0.5),    # tetradrachm (Mark Antony)
    ((1200, 800), 300, 320, 5.94, 0.5),    # cleopatra_bust (the queen)
    ((2700, 1900), 280, 220, 8.01, 0.5),   # alexandria_harbour (Egypt)
    ((2700, 2800), 220, 300, 22.22, 0.5),  # dendera_relief (Caesarion)
    ((900, 3700), 280, 200, 25.89, 0.5),   # rome_forum (murdered)
    ((2700, 3700), 240, 200, 32.01, 0.5),  # tarsus (the meeting)
    ((2700, 4600), 220, 320, 38.30, 0.5),  # augustus (the third man)
    ((900, 4600), 280, 220, 41.17, 0.5),   # actium_relief (the battle)
    ((2700, 5500), 280, 200, 47.17, 0.5),  # qaitbay (Alexandria taken)
    ((900, 5500), 240, 220, 53.01, 0.5),   # aegypto_capta (the province)
]
# year cards: (t0, t1, "YEAR") — big bold serif year + red underline,
# screen overlay. "51 BC" at L2 (spoken "fifty-one" 8.85), "47 BC" at L4
# ("forty-seven" 20.35), "44 BC" at L5 ("forty-four" 26.32), "41 BC" at
# L6 ("forty-one" 32.59), "31 BC" at L7 ("thirty-one" 41.94). ~2.5s each.
YEAR_CARDS = [(8.85, 11.35, "51 BC"), (20.35, 22.85, "47 BC"),
              (26.32, 28.82, "44 BC"), (32.59, 35.09, "41 BC"),
              (41.94, 44.44, "31 BC")]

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
    # either photo column).
    add(make_paper([('EIGHTEEN', 36), ('QUEEN OF EGYPT', 36)], 500, 260), 1800, 2350, 0, 5.94, "make_paper", 500, 260)
    add(make_paper([('BEDROLL', 36), ('SO PLUTARCH TELLS IT', 36)], 700, 260), 1800, 2950, 0, 12.36, "make_paper", 700, 260)
    add(make_paper([('CAESARION', 36), ('HEIR OF CAESAR', 36)], 700, 260), 1800, 4050, 0, 18.55, "make_paper", 700, 260)
    add(make_paper([('ACTIUM', 36), ('2 SEPTEMBER 31 BC', 36)], 700, 260), 1800, 4950, 0, 35.82, "make_paper", 700, 260)
    add(make_paper([('EGYPT', 36), ('A ROMAN PROVINCE', 36)], 700, 260), 1800, 5900, 0, 51.22, "make_paper", 700, 260)
    # Photos appear at LINE starts (not trigger words) so each punch-in lands
    # on a fully opaque photo.
    add(make_card(IMG["cleopatra_bust"], 700), 1200, 800, -2, 0.0, "make_card", 700, PHOTO["cleopatra_bust"]["h"])
    add(make_card(IMG["green_caesar"], 600), 2400, 800, 2, 0.0, "make_card", 600, PHOTO["green_caesar"]["h"])
    add(make_card(IMG["tetradrachm"], 500), 900, 1900, -2, 0.0, "make_card", 500, PHOTO["tetradrachm"]["h"])
    add(make_card(IMG["alexandria_harbour"], 600), 2700, 1900, 2, 5.94, "make_card", 600, PHOTO["alexandria_harbour"]["h"])
    add(make_card(IMG["alexandria_ruins"], 600), 900, 2800, 2, 10.92, "make_card", 600, PHOTO["alexandria_ruins"]["h"])
    add(make_card(IMG["dendera_relief"], 500), 2700, 2800, -2, 17.08, "make_card", 500, PHOTO["dendera_relief"]["h"])
    add(make_card(IMG["rome_forum"], 600), 900, 3700, 2, 25.25, "make_card", 600, PHOTO["rome_forum"]["h"])
    add(make_card(IMG["tarsus"], 500), 2700, 3700, -2, 30.52, "make_card", 500, PHOTO["tarsus"]["h"])
    add(make_card(IMG["actium_relief"], 600), 900, 4600, 2, 35.82, "make_card", 600, PHOTO["actium_relief"]["h"])
    add(make_card(IMG["augustus_prima_porta"], 500), 2700, 4600, -2, 35.82, "make_card", 500, PHOTO["augustus_prima_porta"]["h"])
    add(make_card(IMG["qaitbay"], 600), 2700, 5500, 2, 43.37, "make_card", 600, PHOTO["qaitbay"]["h"])
    add(make_card(IMG["aegypto_capta"], 500), 900, 5500, -2, 51.22, "make_card", 500, PHOTO["aegypto_capta"]["h"])
    # One verdict stamp, on a PLACE photo, never a body. KILLED on the
    # Roman Forum at "murdered" (L5) — Caesar was murdered in Rome.
    return [(make_stamp("KILLED"), (900, 3700), -12, 25.89, None)]

SHAKE_TIMES = (25.89,)  # stamp slams: KILLED (forum); shake 0.35 s, RGB split 0.2 s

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
