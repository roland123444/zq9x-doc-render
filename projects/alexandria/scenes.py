"""Alexandria documentary — scenes.py.
The Library That Held All Human Knowledge — Then Burned.
8 parts, 98 shots, 1920x1080 30fps. Voice: our Liam take (674.91s), split into
8 parts of <=90s; word timings from our own words.json (adapted into the
engine's partN_v01_words.json format — Whisper NOT re-run).

LOOK — Alexandria's own, NOT the repo default:
  GOLD  #d9b380 papyrus gold (scrolls, scholars, the dream, numbers)
  LAPIS #1f4e79 lapis blue (the sea, the city, Egypt)
  PAPER #f5efe3 paper (cut scenes)
  EMBER #c24201 ember orange — ONLY where fire is named
Shot starts come from shots.json (line starts + cut-log trigger words).
Paper cut scenes use endpoint-growing X lines — NEVER strokeDasharray
(the dash technique fragments into scattered slashes).
Hypatia is NEVER depicted: instruments on an empty desk only.
"""
import json as _json
import os as _os
import numpy as np
import cv2
import re as _re
from docukit import *

# ---------------- Alexandria palette ----------------
GOLD = (217, 179, 128)    # #d9b380 papyrus gold
LAPIS = (31, 78, 121)     # #1f4e79 lapis blue
PAPYRUS = (245, 239, 227) # #f5efe3 paper
EMBER = (194, 66, 1)      # #c24201 ember — fire only
INK = (24, 24, 26)
CREAM = (240, 230, 207)

EGYPT = {"Egypt": (LAPIS, 0.42)}
GREECE = {"Greece": (GOLD, 0.38)}
EGYPT_GREECE = {"Egypt": (LAPIS, 0.42), "Greece": (GOLD, 0.38)}

# ---------------- Alexandria overrides of the repo defaults ----------------
# The repo is read-only, so these shadow the imported names in THIS module.
# kinetic: (1) key words in muted GOLD, not the repo's bright YELLOW;
# (2) pop scale 1.10 (not 1.35) + a wider word gap, so a popping word never
# touches its neighbour ("GREATESTLIBRARY" was the 1.35 pop eating the gap);
# (3) auto-fit to at most 3 lines (shrink, floor 72) — the 4-5 line titles at
# y=170 had their first line clipped off the top edge (p2_074.61, p5_072.58,
# p6_003.94, p8_010.12, p8_026.08, p8_041.25);
# (4) the title block is clamped into the frame.
_kinetic_repo = kinetic
def kinetic(fr, t, words, x=W / 2, y=H / 2, size=120, col=WHITE, keys=None,
            key_col=None, font_name="bebas", max_w=W * 0.8, line_h=1.0,
            upper=True, t1=None, pop=0.22, track=2):
    if key_col is None: key_col = GOLD
    if isinstance(words, tuple):
        s, t0, gap = words
        words = [(w, t0 + i * gap) for i, w in enumerate(s.split())]
    if not words: return
    keys = {k.lower() for k in (keys or [])}
    out = 1 - (ramp(t, t1, 0.3) if t1 is not None else 0)
    toks = [(w.upper() if upper else w, at) for w, at in words]
    sz = size
    while True:
        sp = text_w(" ", font_name, sz) + sz * 0.10
        widths = [text_w(w, font_name, sz) + track * len(w) for w, _ in toks]
        lines, cur, cw = [], [], 0
        for i, wd in enumerate(widths):
            if cur and cw + sp + wd > max_w: lines.append(cur); cur, cw = [], 0
            cur.append(i); cw += (sp if len(cur) > 1 else 0) + wd
        if cur: lines.append(cur)
        if len(lines) <= 3 or sz <= 72: break
        sz -= 4
    lh = sz * line_h
    y = max(y, lh * (len(lines) - 1) / 2 + sz * 0.67 + 42)
    y0 = y - lh * (len(lines) - 1) / 2
    for li, ln in enumerate(lines):
        tot = sum(widths[i] for i in ln) + sp * (len(ln) - 1); xx = x - tot / 2
        for i in ln:
            w, at = toks[i]
            p = clamp((t - at) / pop)
            if p > 0:
                k = eout(p); sc = 1.0 + 0.10 * (1 - k)
                c = key_col if _re.sub(r"[^\w]", "", w).lower() in keys else col
                patch = text_patch(w, font_name, max(8, int(sz * sc)), tuple(c), 400, True, track)
                blit(fr, patch, xx + widths[i] / 2, y0 + li * lh + 18 * (1 - k), k * out, "cm")
            xx += widths[i] + sp

_photoscene_repo = photoscene
def photoscene(name, nm=None, line=None, fx=0.5, fy=0.36, fallback=None,
               z0=1.03, z1=1.12, extra=None, desat=0.55, layout=None):
    """As the repo's photoscene, but the name bar is Alexandria GOLD,
    not the repo's orange (the orange bar read as fire-ember on every photo)."""
    if layout is None: layout = "portrait" if name.startswith("p_") else "cover"
    def f(t, T):
        p = asset(name)
        if not p:
            return fallback(t, T) if fallback else blackcard(nm or "", line)(t, T)
        if layout == "portrait":
            fr = portrait(load_img(p), t, T, "right", 1.0, 1.05, fy)
        else:
            fr = kenburns(load_img(p), t, T, z0, z1, fx, fy, desat=desat)
        shade(fr, 0, H - 330, W, 330, 0.35)
        if nm: namebar(fr, t, 0.25, nm, line, col=GOLD)
        credit(fr, ("" if name in CREDIT_OVERRIDE else "Photo: ") + credit_for(name))
        if extra: extra(fr, t, T)
        return fr
    return f

# Full credit lines with a date on every photo where the source gives one.
# The repo's credit_for truncates the artist to 60 chars, which cut
# "Wellcome Collection" to "Collecti" (p1_013.41, p6_011.51) and
# "Pauly, Real-Encycl." to "in" (p1_080.56). These override it.
CREDIT_OVERRIDE.update({
  "i_harbour": "David Roberts, Wellcome Collection, 1849 · CC BY 4.0 · via Wikimedia Commons",
  "i_pharos": "Philip Galle, 1572 engraving · Public domain · via Wikimedia Commons",
  "i_papyrus": "Ancient Egyptian papyrus, Book of the Dead · CC0 · via Wikimedia Commons",
  "i_ship": "Wellcome Collection L0000572, trade ship relief, Hatshepsut expedition · CC BY 4.0 · via Wikimedia Commons",
  "i_ruins": "Hatem Moushir, Pompey's Pillar, Alexandria 2017 · CC BY-SA 4.0 · via Wikimedia Commons",
  "i_library": "Diliff, Long Room Interior, Trinity College Dublin · CC BY-SA 4.0 · via Wikimedia Commons",
  "i_biblio_ext": "Hassan Hamdy Wahidy, 2026 · Public domain · via Wikimedia Commons",
  "i_biblio_room": "Argenberg, 2007 · CC BY 2.0 · via Wikimedia Commons",
  "i_aswan": "Vyacheslav Argenberg, 2007 · CC BY 4.0 · via Wikimedia Commons",
  "i_map_old": "F. W. Putzger (after O. Puchstein), 1901 · Public domain · via Wikimedia Commons",
  "i_astrolabe": "Daderot, 2016 · Public domain · via Wikimedia Commons",
  "i_euclid": "Euclid, Boethius, A.D. 1200 · Public domain · via Wikimedia Commons",
  "i_septuagint": "Unknown author, 5th century · Public domain · via Wikimedia Commons",
  "i_caesar": "Unknown author, 2008 · Public domain · via Wikimedia Commons",
  "i_serapeum": "Institute for the Study of the Ancient World, 2009 · CC BY 2.0 · via Wikimedia Commons",
  "i_harbour_now": "Vyacheslav Argenberg, 2007 · CC BY 4.0 · via Wikimedia Commons",
})


# ---------------- places (lon, lat) ----------------
ALEX = (29.92, 31.20)
ATHENS = (23.73, 37.98)
ROME = (12.50, 41.90)
SYENE = (32.90, 24.09)     # Aswan
BAGHDAD = (44.36, 33.31)
PERGAMUM = (27.18, 39.13)
CYPRUS = (33.0, 35.0)
NILE_MID = (31.2, 27.0)
MED = (20.0, 35.0)

# ---------------- line timings (part-relative) ----------------
_SENTS = _json.load(open(_os.path.join(ROOT, "sentences.json")))
_FIRST = {1: 1, 2: 15, 3: 27, 4: 39, 5: 52, 6: 65, 7: 77, 8: 89}
LT = {}  # absolute line no -> (start, end) in part-relative seconds
for _s in _SENTS:
    LT[_FIRST[_s["part"]] + _s["k"]] = (_s["s"], _s["e"])

def lw(a, b=None):
    """Part-relative (start, end) window covering narration lines a..b."""
    return LT[a][0], LT[b or a][1]

# ---------------- paper cut-scene helpers ----------------
def paper_frame():
    """Full-frame paper background, aged at the edges."""
    fr = np.full((H, W, 3), PAPYRUS, np.uint8)
    return (fr.astype(np.float32) * VIG[..., None]).astype(np.uint8)

def papercut(draw):
    """A paper cut scene: NO character, just a drawing + (usually) an X.
    draw(fr, t, T) draws on the paper."""
    def f(t, T):
        fr = paper_frame()
        draw(fr, t, T)
        return fr
    return f

def draw_x(fr, cx, cy, hw, hh, t, t0, dur=0.9, col=EMBER, width=16):
    """The X: two lines whose END POINTS grow corner to corner.
    Never a dash — dashes fragment into scattered slashes."""
    p1 = clamp((t - t0) / dur)
    p2 = clamp((t - t0 - 0.25) / dur)
    if p1 > 0:
        cv2.line(fr, (int(cx - hw), int(cy - hh)),
                 (int(cx - hw + 2 * hw * p1), int(cy - hh + 2 * hh * p1)),
                 tuple(int(c) for c in col), width, cv2.LINE_AA)
    if p2 > 0:
        cv2.line(fr, (int(cx + hw), int(cy - hh)),
                 (int(cx + hw - 2 * hw * p2), int(cy - hh + 2 * hh * p2)),
                 tuple(int(c) for c in col), width, cv2.LINE_AA)

def draw_scroll_h(fr, x, y, w, h, t, t0, dur=1.2, col=INK):
    """A horizontal scroll unrolling: the sheet grows left to right."""
    p = eout((t - t0) / dur)
    w2 = max(10, int(w * p))
    cv2.rectangle(fr, (x, y), (x + w2, y + h), (250, 246, 236), -1, cv2.LINE_AA)
    cv2.rectangle(fr, (x, y), (x + w2, y + h), tuple(int(c) for c in col), 3, cv2.LINE_AA)
    # faint writing lines appear on the sheet as it unrolls
    if p > 0.3:
        for i, ly in enumerate((0.28, 0.5, 0.72)):
            lw_ = min(int(w2 * (0.82 - 0.08 * i)), w2 - 60)
            if lw_ > 20:
                cv2.line(fr, (x + 30, int(y + h * ly)), (x + 30 + lw_, int(y + h * ly)), (90, 80, 70), 3, cv2.LINE_AA)
    for lx in (x - 14, x + w2 - 4):
        cv2.rectangle(fr, (lx, y - 16), (lx + 18, y + h + 16), (176, 142, 96), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (lx, y - 16), (lx + 18, y + h + 16), tuple(int(c) for c in col), 2, cv2.LINE_AA)

def draw_tablet(fr, x, y, w, h, col=INK, alpha=1.0):
    """A catalogue tablet: gold-edged clay tablet with writing lines."""
    ov = fr.copy()
    cv2.rectangle(ov, (x, y), (x + w, y + h), (226, 205, 170), -1, cv2.LINE_AA)
    cv2.rectangle(ov, (x, y), (x + w, y + h), tuple(int(c) for c in GOLD), 4, cv2.LINE_AA)
    for i in range(4):
        yy = y + 26 + i * 22
        cv2.line(ov, (x + 18, yy), (x + w - 18, yy), tuple(int(c) for c in col), 3, cv2.LINE_AA)
    cv2.addWeighted(ov, alpha, fr, 1 - alpha, 0, fr)

def shelf_bars(fr, t, t0, n=10, y=700, fade_one=0.45, col=GOLD):
    """A row of shelf bars (scrolls) that fade out one by one — the slow fade."""
    for i in range(n):
        a = 1.0 - ramp(t, t0 + i * fade_one, 0.3)
        if a <= 0.01:
            continue
        x = 210 + i * 152
        bar(fr, x, y, 128, 90, col, a * 0.9)
        bar(fr, x, y + 104, 128, 10, (90, 70, 45), a * 0.9)

def dots_grid(fr, cx, cy, cols, rows, t, t0, gap=0.06, r=11, col=LAPIS):
    """Countable dots appearing one by one (e.g. 72 translators)."""
    total = cols * rows
    for i in range(total):
        if t < t0 + i * gap:
            break
        x = cx + (i % cols - (cols - 1) / 2) * 52
        y = cy + (i // cols - (rows - 1) / 2) * 52
        cv2.circle(fr, (int(x), int(y)), r, tuple(int(c) for c in col), -1, cv2.LINE_AA)

def draw_stick_protractor(fr, cx, cy, t, t0):
    cx, cy = int(cx), int(cy)
    """Eratosthenes: a stick, its shadow, the 7.2-degree angle, the math."""
    p = eout((t - t0) / 0.7)
    # ground line
    cv2.line(fr, (cx - 420, cy + 130), (cx + 420, cy + 130), INK, 4, cv2.LINE_AA)
    # stick (vertical, grows up)
    top = int(cy + 130 - 260 * p)
    cv2.line(fr, (cx, cy + 130), (cx, top), INK, 10, cv2.LINE_AA)
    # sun ray + shadow: shadow grows to the right as the sun tilts
    sh = int(300 * eout((t - t0 - 0.4) / 0.9))
    if sh > 4:
        cv2.line(fr, (cx, cy + 130), (cx + sh, cy + 130), (120, 110, 100), 12, cv2.LINE_AA)
        cv2.line(fr, (cx, top), (cx + sh, cy + 130), (150, 140, 125), 3, cv2.LINE_AA)
        # protractor arc at the base
        cv2.ellipse(fr, (cx, cy + 130), (120, 120), 0, -90, -90 + 76, GOLD, 4, cv2.LINE_AA)
        text(fr, "7.2°", cx + 150, cy + 40, "inter", 54, INK, 700, ramp(t, t0 + 1.0, 0.4), "lt", 0, False)
    text(fr, "1/50 OF A CIRCLE", cx - 420, cy + 190, "inter", 40, INK, 600, ramp(t, t0 + 1.4, 0.4), "lt", 0, False)
    text(fr, "5,000 STADIA × 50 = 252,000", cx - 420, cy + 250, "inter", 40, INK, 600, ramp(t, t0 + 1.8, 0.4), "lt", 0, False)

# ---------------- word lookup (for trigger-word timing) ----------------
WD = {}
for _p in range(1, 9):
    WD[_p] = _json.load(open(_os.path.join(ROOT, "voice", f"part{_p}_v01_words.json")))["words"]

def word_at(part, line, target):
    """Part-relative start time of `target` inside narration line `line`."""
    s0, s1 = lw(line)
    for w in WD[part]:
        if s0 - 0.05 <= w["s"] < s1 and w["w"].lower().strip(".,?!;:") == target.lower():
            return w["s"]
    raise ValueError(f"word {target!r} not found in L{line}")

def kw(part, ss, a, b=None, **k):
    """kinetic() call for words of lines a..b inside a scene starting at ss (part time)."""
    s0, s1 = lw(a, b)
    return lambda fr, t, T: kinetic(fr, t, voice_words(part, s0, s1, ss), **k)

# ================= PART 1 — THE HOOK =================
def d_p1_harbour(fr, cam, t, T):
    label(fr, cam, (24.0, 36.5), "MEDITERRANEAN SEA", t, 0.1, 34, (150, 190, 220), track=6)
    label(fr, cam, (33.0, 29.0), "EGYPT", t, 0.4, 44)
    traffic(fr, cam, [[(28.2, 31.6), (29.9, 31.2)], [(31.6, 30.8), (29.9, 31.2)]], t + 2, n=3, period=8, kind="ship", size=13)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.3, GOLD, 18, -14, 30)

def c_fire_x(ss):
    nev = word_at(1, 4, "never") - ss
    def draw(fr, t, T):
        text(fr, "THE FAMOUS FIRE", W / 2, 300, "bebas", 130, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        text(fr, "KILLED THE LIBRARY", W / 2, 450, "bebas", 130, INK, 400, ramp(t, 0.5, 0.4), "cm", 4, False)
        draw_x(fr, W / 2, 380, 780, 150, t, nev, 0.9)
        text(fr, "PROBABLY NEVER KILLED IT AT ALL", W / 2, 640, "inter", 44, INK, 600,
             ramp(t, nev + 0.6, 0.4), "cm", 0, False)
        text(fr, "THE STORY WE ALL KNOW IS WRONG", W / 2, 900, "inter", 36, (120, 110, 100), 600,
             ramp(t, nev + 1.0, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p1_what(fr, cam, t, T):
    label(fr, cam, (30.0, 26.0), "EGYPT", t, 0.1, 52)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.4, GOLD, 18, -14, 30)
    kinetic(fr, t, voice_words(1, *lw(5), 21.05), y=200, size=100, keys={"what", "did"}, max_w=W * 0.8)

def c_idea_big(ss):
    def draw(fr, t, T):
        text(fr, "AN IDEA SO BIG", W / 2, 380, "bebas", 150, CREAM, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        text(fr, "IT CHANGED WHAT", W / 2, 560, "bebas", 120, CREAM, 400, ramp(t, 0.7, 0.4), "cm", 4, False)
        text(fr, "A LIBRARY WAS", W / 2, 700, "bebas", 120, GOLD, 400, ramp(t, 1.2, 0.4), "cm", 4, False)
        bar(fr, W / 2 - 300, 850, 600, 8, GOLD, ramp(t, 1.6, 0.4))
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def c_shelf_fade(ss):
    def draw(fr, t, T):
        shelf_bars(fr, t, 0.6, n=10, y=620, fade_one=0.45)
        kinetic(fr, t, voice_words(1, *lw(8), ss), y=300, size=92, keys={"flames", "shelf"}, max_w=W * 0.85)
        text(fr, "NO FLAMES. JUST FORGETTING.", W / 2, 900, "inter", 36, GREY, 600, ramp(t, 4.0, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def c_scroll_story(ss):
    def draw(fr, t, T):
        text(fr, "THE STORY OF THE LIBRARY", W / 2, 260, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        draw_scroll_h(fr, 360, 420, 1200, 150, t, 0.8, 1.4)
        text(fr, "THAT HELD ALL HUMAN KNOWLEDGE", W / 2, 680, "bebas", 84, INK, 400, ramp(t, 2.0, 0.4), "cm", 3, False)
        text(fr, "THEN BURNED, OR FADED, OR WAS SIMPLY LEFT BEHIND", W / 2, 790, "inter", 40, (120, 110, 100), 600,
             ramp(t, 2.6, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p1_noaddress(ss):
    def draw(fr, cam, t, T):
        pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, GOLD, 18, -14, 32)
        kinetic(fr, t, voice_words(1, 71.13, 76.25, ss), y=180, size=104, keys={"address"}, max_w=W * 0.8)
    return draw

# ================= PART 2 — FOUNDING =================
def d_p2_empire(fr, cam, t, T):
    label(fr, cam, (20.0, 38.0), "THE MEDITERRANEAN", t, 0.2, 40, (150, 190, 220), track=6)
    label(fr, cam, (30.0, 26.0), "EGYPT", t, 0.6, 48)
    kinetic(fr, t, voice_words(2, *lw(15), 0.0), y=170, size=96, keys={"carved"}, max_w=W * 0.85)

def d_p2_ptolemy(fr, cam, t, T):
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, GOLD, 18, -14, 32)
    label(fr, cam, (30.0, 26.0), "EGYPT FALLS TO PTOLEMY", t, 0.5, 40, GOLD)
    kinetic(fr, t, voice_words(2, 6.11, 8.27, 6.11), y=180, size=100, keys={"ptolemy"}, max_w=W * 0.8)

def d_p2_pharos(fr, cam, t, T):
    pin(fr, cam, ALEX, "THE PHAROS", t, 0.3, GOLD, 18, -14, 30)
    traffic(fr, cam, [[(28.2, 31.6), (29.9, 31.2)], [(31.6, 30.8), (29.9, 31.2)]], t + 1, n=3, period=8, kind="ship", size=13)
    kinetic(fr, t, voice_words(2, *lw(16), 8.27), y=170, size=92, keys={"cleverest"}, max_w=W * 0.85)

def c_demetrius(ss):
    def draw(fr, t, T):
        text(fr, "A LIBRARY THAT WOULD COLLECT", W / 2, 250, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "EVERY BOOK IN THE KNOWN WORLD", W / 2, 370, "bebas", 96, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        draw_scroll_h(fr, 460, 500, 1000, 130, t, 1.2, 1.4)
        text(fr, "DEMETRIUS TO PTOLEMY — THE STORY GOES", W / 2, 720, "inter", 36, (120, 110, 100), 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
        for i in range(8):
            a = ramp(t, 3.4 + i * 0.25, 0.3)
            bar(fr, 560 + i * 100, 820, 72, 130, GOLD, a * 0.9)
        text(fr, "THE MOUSEION", W / 2, 990, "bebas", 72, LAPIS, 400, ramp(t, 10.4, 0.4), "cm", 3, False)
    return papercut(draw)

def c_museum(ss):
    def draw(fr, t, T):
        a1 = 1 - ramp(t, 2.2, 0.5)
        a2 = ramp(t, 2.6, 0.5)
        text(fr, "MOUSEION", W / 2, 430, "bebas", 190, CREAM, 400, a1, "cm", 6, False)
        text(fr, "MUSEUM", W / 2, 430, "bebas", 190, GOLD, 400, a2, "cm", 6, False)
        text(fr, "SHRINE OF THE MUSES — THE WORD WE STILL USE", W / 2, 640, "inter", 38, CREAM, 600,
             ramp(t, 3.2, 0.4), "cm", 0, False)
        text(fr, "A HOME FOR SCHOLARS, WITH LECTURE HALLS AND GARDENS", W / 2, 710, "inter", 34, (120, 110, 100), 600,
             ramp(t, 3.8, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def c_paid(ss):
    def draw(fr, t, T):
        text(fr, "THEY WERE PAID", W / 2, 400, "bebas", 150, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "TO THINK", W / 2, 580, "bebas", 150, GOLD, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "WHICH HAD NEVER HAPPENED BEFORE", W / 2, 760, "inter", 38, GREY, 600, ramp(t, 1.4, 0.4), "cm")
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def d_p2_pergamum(fr, cam, t, T):
    route(fr, cam, [ALEX, (28.5, 34.5), PERGAMUM], t, 0.3, 1.6, "ship", GOLD, 20, 0.15)
    pin(fr, cam, PERGAMUM, "PERGAMUM", t, 1.6, GOLD, 18, -14, 28)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, LAPIS, 18, -14, 28)
    label(fr, cam, (18.0, 38.0), "THE PAPYRUS BAN", t, 0.8, 40, CREAM)
    lower(fr, t, 2.2, "PERGAMUM ANSWERED WITH PARCHMENT", "A RIVAL LIBRARY, A NEW WRITING SURFACE", col=GOLD, size=64)

def c_dream(ss):
    def draw(fr, t, T):
        text(fr, "GATHER EVERY BOOK,", W / 2, 400, "bebas", 140, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "GATHER EVERY IDEA", W / 2, 570, "bebas", 140, GOLD, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "AND YOU COULD KNOW EVERYTHING", W / 2, 740, "inter", 40, GREY, 600, ramp(t, 1.4, 0.4), "cm")
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def d_p2_scale(fr, cam, t, T):
    traffic(fr, cam, [[ATHENS, (26.5, 34.0), ALEX], [ROME, (20.0, 36.5), ALEX]], t + 1, n=4, period=9, kind="ship", size=14)
    pin(fr, cam, ATHENS, "ATHENS", t, 0.4, GOLD, 18, -14, 28)
    pin(fr, cam, ROME, "ROME", t, 0.8, GOLD, 18, -14, 28)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, LAPIS, 18, -14, 30)
    kinetic(fr, t, voice_words(2, *lw(25), 70.81), y=170, size=92, keys={"scale"}, max_w=W * 0.85)

# ================= PART 3 — THE HUNT =================
def d_p3_hunt(fr, cam, t, T):
    route(fr, cam, [(33.5, 31.8), ALEX], t, 0.2, 1.4, "ship", GOLD, 20, 0.1)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.6, GOLD, 18, -14, 30)
    kinetic(fr, t, voice_words(3, *lw(27), 0.0), y=170, size=96, keys={"hunting"}, max_w=W * 0.85)

def d_p3_search(fr, cam, t, T):
    traffic(fr, cam, [[(28.2, 31.6), (29.9, 31.2)], [(31.6, 30.8), (29.9, 31.2)]], t + 1, n=4, period=8, kind="ship", size=13)
    pin(fr, cam, ALEX, "THE HARBOUR", t, 0.3, GOLD, 18, -14, 30)
    kinetic(fr, t, voice_words(3, *lw(28), 4.66), y=170, size=96, keys={"searched"}, max_w=W * 0.85)

def c_scroll_pov(ss):
    def draw(fr, t, T):
        text(fr, "THINK OF THE LABOUR", W / 2, 240, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # a reed pen writes one long line across the paper
        p = eout((t - 0.8) / 2.2)
        if p > 0:
            x2 = int(360 + 1200 * p)
            cv2.line(fr, (360, 470), (x2, 470), INK, 6, cv2.LINE_AA)
            cv2.circle(fr, (x2, 470), 12, GOLD, -1, cv2.LINE_AA)
        text(fr, "EVERY COPY MADE BY A HUMAN HAND", W / 2, 600, "bebas", 72, INK, 400, ramp(t, 2.6, 0.4), "cm", 3, False)
        text(fr, "A SINGLE LONG BOOK COULD TAKE A SCRIBE WEEKS", W / 2, 700, "inter", 36, (120, 110, 100), 600,
             ramp(t, 3.2, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p3_athens(fr, cam, t, T):
    route(fr, cam, [ALEX, (26.5, 34.5), ATHENS], t, 0.3, 1.6, "ship", GOLD, 20, 0.12)
    pin(fr, cam, ATHENS, "ATHENS", t, 1.6, GOLD, 18, -14, 30)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, LAPIS, 18, -14, 28)
    label(fr, cam, (16.5, 38.0), "THE OFFICIAL COPIES", t, 0.8, 38, CREAM)
    lower(fr, t, 2.4, "AESCHYLUS · SOPHOCLES · EURIPIDES", "THE PLAYS ATHENS WOULD NOT SELL", col=GOLD, size=60)

def c_talents(ss):
    def draw(fr, t, T):
        text(fr, "FIFTEEN TALENTS", W / 2, 260, "bebas", 130, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        text(fr, "OF SILVER", W / 2, 400, "bebas", 130, GOLD, 400, ramp(t, 0.6, 0.4), "cm", 4, False)
        # a silver chest: lid + coins
        cv2.rectangle(fr, (760, 560), (1160, 720), (150, 150, 160), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (760, 560), (1160, 720), INK, 4, cv2.LINE_AA)
        cv2.rectangle(fr, (740, 520), (1180, 580), (120, 120, 130), -1, cv2.LINE_AA)
        for i in range(6):
            a = ramp(t, 1.4 + i * 0.18, 0.3)
            cv2.circle(fr, (820 + i * 72, 520), 22, (210, 210, 220), -1, cv2.LINE_AA)
            cv2.circle(fr, (820 + i * 72, 520), 22, INK, 2, cv2.LINE_AA)
        text(fr, "A FORTUNE — JUST TO BORROW THE PLAYS", W / 2, 800, "inter", 40, INK, 600,
             ramp(t, 2.6, 0.4), "cm", 0, False)
        text(fr, "THE STORY GOES · GALEN, WRITING 400 YEARS LATER", W / 2, 880, "inter", 30, (120, 110, 100), 600,
             ramp(t, 3.2, 0.4), "cm", 0, False)
    return papercut(draw)

def c_400years(ss):
    def draw(fr, t, T):
        text(fr, "WHETHER EVERY DETAIL IS TRUE,", W / 2, 260, "bebas", 84, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "NOBODY CAN PROVE", W / 2, 370, "bebas", 84, GOLD, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        # timeline: the plays ——— 400 years ——— written down
        y = 560
        cv2.line(fr, (360, y), (1560, y), INK, 5, cv2.LINE_AA)
        cv2.circle(fr, (420, y), 16, LAPIS, -1, cv2.LINE_AA)
        cv2.circle(fr, (1500, y), 16, GOLD, -1, cv2.LINE_AA)
        text(fr, "THE PLAYS", 420, y + 40, "inter", 34, INK, 700, ramp(t, 1.2, 0.4), "cm", 0, False)
        text(fr, "3rd CENTURY BCE", 420, y + 90, "inter", 28, (120, 110, 100), 600, ramp(t, 1.4, 0.4), "cm", 0, False)
        text(fr, "WRITTEN DOWN", 1500, y + 40, "inter", 34, INK, 700, ramp(t, 1.8, 0.4), "cm", 0, False)
        text(fr, "GALEN · 400 YEARS LATER", 1500, y + 90, "inter", 28, (120, 110, 100), 600, ramp(t, 2.0, 0.4), "cm", 0, False)
        text(fr, "400 YEARS", W / 2, y - 70, "bebas", 64, GOLD, 400, ramp(t, 2.4, 0.4), "cm", 3, False)
    return papercut(draw)

def c_tally(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 40000, "", "", "SCROLLS — THE LOW ESTIMATE", "WIKIPEDIA · LIBRARY OF ALEXANDRIA",
                x=W / 2, y=430, dur=1.0, col=GOLD, size=200, t1=1.5)
        counter(fr, t, 1.7, 400000, "", "", "SCROLLS — THE HIGH ESTIMATE", "WIKIPEDIA · LIBRARY OF ALEXANDRIA",
                x=W / 2, y=430, dur=1.0, col=GOLD, size=200, t1=3.0)
        counter(fr, t, 3.2, 700000, "", "", "SCROLLS — SOME ANCIENT WRITERS CLAIM", "ATTRIBUTED, NOT ASSERTED",
                x=W / 2, y=430, dur=1.0, col=GOLD, size=200, t1=4.5)
        title(fr, t, 4.6, "?", None, y=430, size=260, col=GOLD)
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def c_pinakes(ss):
    def draw(fr, t, T):
        text(fr, "THE PINAKES", W / 2, 220, "bebas", 130, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        for i in range(5):
            a = ramp(t, 0.8 + i * 0.5, 0.4)
            draw_tablet(fr, 810, 620 - i * 72, 300, 62, alpha=a)
        text(fr, "120 BOOKS — THE FIRST LIBRARY CATALOGUE", W / 2, 800, "bebas", 64, INK, 400, ramp(t, 3.2, 0.4), "cm", 3, False)
        text(fr, "A CATALOGUE OF EVERY AUTHOR AND EVERY WORK", W / 2, 880, "inter", 34, (120, 110, 100), 600,
             ramp(t, 3.8, 0.4), "cm", 0, False)
    return papercut(draw)

# ================= PART 4 — THE SCHOLARS =================
def c_crumble(ss):
    def draw(fr, t, T):
        text(fr, "THE FIRST LIBRARY CATALOGUE", W / 2, 240, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # the tablet and its crack fade TOGETHER (the catalogue crumbles);
        # before this the tablet faded out at 2.8s while the crack stayed,
        # leaving a lone diagonal floating on empty paper (p4_003.48).
        a = 1 - ramp(t, 2.8, 1.2)
        draw_tablet(fr, 760, 420, 400, 260, alpha=max(a, 0.0))
        if t > 1.6:
            p = clamp((t - 1.6) / 0.8)
            ov = fr.copy()
            cv2.line(ov, (800, 440), (800 + int(320 * p), 440 + int(220 * p)), INK, 5, cv2.LINE_AA)
            cv2.addWeighted(ov, max(a, 0.0), fr, 1 - max(a, 0.0), 0, fr)
        text(fr, "IT HAS NOT SURVIVED", W / 2, 760, "bebas", 84, EMBER, 400, ramp(t, 2.6, 0.4), "cm", 3, False)
        text(fr, "THE CATALOGUE OF THE GREATEST LIBRARY IS ITSELF A LOST BOOK", W / 2, 860, "inter", 34, (120, 110, 100), 600,
             ramp(t, 3.2, 0.4), "cm", 0, False)
    return papercut(draw)

def f_ruins_dots(ss):
    """L41 temple (ruins photo) then L42 translators (72 dots on paper).
    Switches at t=3.4 — when L42 begins (21.51 part-rel minus shot start 17.99)."""
    def f(t, T):
        if t < 3.4:
            fr = kenburns(load_img(asset("i_serapeum")), t, T, 1.03, 1.10, 0.5, 0.36, desat=0.55)
            shade(fr, 0, H - 330, W, 330, 0.35)
            namebar(fr, t, 0.25, "THE SERAPEUM", "A SECOND, SMALLER LIBRARY ACROSS THE CITY")
            credit(fr, "Photo: " + credit_for("i_serapeum"))
            if t > 3.1:
                a = clamp((t - 3.1) / 0.3)
                fr = cv2.addWeighted(fr, 1 - a, paper_frame(), a, 0)
            return fr
        fr = paper_frame()
        text(fr, "THE TRANSLATION OF THE SEVENTY", W / 2, 250, "bebas", 96, INK, 400, ramp(t, 3.6, 0.4), "cm", 3, False)
        dots_grid(fr, W / 2, 580, 12, 6, t, 3.8, gap=0.06)
        text(fr, "TRADITION SAYS · 72 TRANSLATORS, 72 DESKS", W / 2, 940, "inter", 36, (120, 110, 100), 600,
             ramp(t, 8.2, 0.4), "cm", 0, False)
        return fr
    return f

def d_p4_nile(fr, cam, t, T):
    route(fr, cam, [SYENE, NILE_MID, (30.0, 31.2)], t, 0.3, 2.0, None, LAPIS, 20, 0.0, line_alpha=0.95)
    pin(fr, cam, SYENE, "SYENE", t, 1.0, GOLD, 18, -14, 28)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 1.6, GOLD, 18, -14, 28)
    label(fr, cam, (33.5, 27.5), "THE NILE", t, 0.5, 36, (150, 190, 220), track=6)
    lower(fr, t, 2.4, "THE MEMORY OF EGYPT AS WELL AS GREECE", "THE PRIESTS WROTE DOWN THE RECORDS OF THEIR PAST", col=GOLD, size=58)

def d_p4_eratosthenes(fr, cam, t, T):
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, GOLD, 18, -14, 32)
    label(fr, cam, (30.0, 26.0), "EGYPT", t, 0.5, 48)
    kinetic(fr, t, voice_words(4, *lw(46), 49.78), y=170, size=96, keys={"stick", "earth"}, max_w=W * 0.85)

def d_p4_stick(fr, cam, t, T):
    pin(fr, cam, SYENE, "SYENE", t, 0.2, GOLD, 18, -14, 28)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.6, GOLD, 18, -14, 28)
    label(fr, cam, (31.0, 27.5), "SAME DAY · SAME NOON", t, 1.0, 32, GOLD)

def c_measure(ss):
    def draw(fr, t, T):
        text(fr, "HE MEASURED THE EARTH", W / 2, 220, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_stick_protractor(fr, W / 2, 560, t, 0.8)
    return papercut(draw)

def d_p4_paced(fr, cam, t, T):
    route(fr, cam, [SYENE, NILE_MID, ALEX], t, 0.3, 2.0, "ship", GOLD, 20, 0.0)
    pin(fr, cam, SYENE, "SYENE", t, 0.5, GOLD, 18, -14, 28)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 1.0, GOLD, 18, -14, 28)
    label(fr, cam, (34.5, 27.8), "5,000 STADIA", t, 1.4, 40, GOLD)
    lower(fr, t, 2.6, "ONE FIFTIETH OF THE WAY AROUND THE EARTH", "", col=GOLD, size=58)

def d_p4_globe(fr, t, T):
    kinetic(fr, t, voice_words(4, *lw(51), 82.75), y=180, size=100, keys={"fifty", "percent"}, max_w=W * 0.85)
    text(fr, "WITHIN A FEW PERCENT OF THE TRUE SIZE", W / 2, 900, "inter", 36, GREY, 600, ramp(t, 2.0, 0.4), "cm", 0, False)

# ================= PART 5 — GOLDEN AGE / THE TURN =================
def d_p5_shadow(fr, cam, t, T):
    # a long shadow stretches across the map as the scene plays
    w = int(W * 0.85 * eout((t - 0.3) / 2.5))
    if w > 10:
        shade(fr, W // 2 - w // 2, 640, w, 90, 0.45)
    label(fr, cam, (30.0, 26.0), "EGYPT", t, 0.2, 44)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.5, GOLD, 18, -14, 30)
    kinetic(fr, t, voice_words(5, *lw(53), 4.56), y=170, size=92, keys={"planet", "library"}, max_w=W * 0.85)

def d_p5_grid(fr, cam, t, T):
    a = ramp(t, 0.4, 0.8)
    for lat in (22, 26, 30, 34, 38, 42):
        x0, y0 = cam.p(8, lat); x1, y1 = cam.p(46, lat)
        cv2.line(fr, (int(x0), int(y0)), (int(x1), int(y1)), (217, 179, 128), 2, cv2.LINE_AA)
    for lon in (12, 20, 28, 44):  # no 36: it crossed the ALEXANDRIA pin label
        x0, y0 = cam.p(lon, 22); x1, y1 = cam.p(lon, 42)
        cv2.line(fr, (int(x0), int(y0)), (int(x1), int(y1)), (217, 179, 128), 2, cv2.LINE_AA)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 1.0, GOLD, 18, -14, 30)
    lower(fr, t, 1.6, "THE FIRST MAP WITH LATITUDE AND LONGITUDE", "ERATOSTHENES DREW IT — SCRIBES COPIED IT FOR CENTURIES", col=GOLD, size=58)

def c_herophilus(ss):
    def draw(fr, t, T):
        text(fr, "HEROPHILUS", W / 2, 400, "bebas", 150, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE FOUNDATIONS OF ANATOMY", W / 2, 580, "bebas", 84, GOLD, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "THE DOCTOR WHO WORKED IN THE LIBRARY", W / 2, 700, "inter", 36, GREY, 600, ramp(t, 1.4, 0.4), "cm")
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def d_p5_net(fr, cam, t, T):
    route(fr, cam, [ALEX, (20.0, 36.5), ROME], t, 0.3, 1.6, "ship", GOLD, 20, 0.1)
    route(fr, cam, [ALEX, (38.0, 34.0), BAGHDAD], t, 0.8, 1.6, "ship", GOLD, 20, 0.1)
    pin(fr, cam, ROME, "ROME", t, 1.8, GOLD, 18, -14, 28)
    pin(fr, cam, BAGHDAD, "BAGHDAD", t, 2.2, GOLD, 18, -14, 28)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, LAPIS, 18, -14, 30)
    kinetic(fr, t, voice_words(5, *lw(57), 29.73), y=170, size=92, keys={"net", "stronger"}, max_w=W * 0.85)

def c_dimming(ss):
    def draw(fr, t, T):
        shade(fr, 0, 0, W, H, ramp(t, 0.5, 5.0) * 0.55)
        text(fr, "GOLDEN AGES END", W / 2, 430, "bebas", 140, WHITE, 400, ramp(t, 0.3, 0.4), "cm", 4)
        text(fr, "THIS ONE BEGAN TO ROT LONG BEFORE ANY FIRE", W / 2, 600, "inter", 38, GOLD, 600,
             ramp(t, 1.2, 0.4), "cm")
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def d_p5_expel(fr, cam, t, T):
    route(fr, cam, [ALEX, (31.5, 33.5), CYPRUS], t, 0.3, 1.6, "ship", GOLD, 20, 0.1)
    pin(fr, cam, CYPRUS, "CYPRUS", t, 1.6, GOLD, 18, -14, 28)
    datecard(fr, t, 0.5, "145 BCE", "PTOLEMY VIII DRIVES THE SCHOLARS OUT", col=GOLD)
    pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.2, GOLD, 18, -14, 28)

def c_coins(ss):
    def draw(fr, t, T):
        text(fr, "THE MONEY GREW THINNER", W / 2, 260, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        for i in range(5):
            a = 1 - ramp(t, 0.8 + i * 0.7, 0.4)
            if a <= 0.01:
                continue
            cv2.circle(fr, (560 + i * 200, 520), 62, (200, 170, 90), -1, cv2.LINE_AA)
            cv2.circle(fr, (560 + i * 200, 520), 62, INK, 4, cv2.LINE_AA)
            # a coin's inner ring, not a modern £ (anachronism for 145 BCE)
            cv2.circle(fr, (560 + i * 200, 520), 38, INK, 3, cv2.LINE_AA)
            cv2.circle(fr, (560 + i * 200, 520), 8, INK, -1, cv2.LINE_AA)
        text(fr, "THE KINGS CARED LESS — THE MACHINE SLOWED DOWN", W / 2, 700, "inter", 38, INK, 600,
             ramp(t, 3.6, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p5_fire(fr, cam, t, T):
    flash(fr, cam, (29.9, 31.35), t, 0.6, EMBER, 1.2)
    glow_dot(fr, *cam.p(29.9, 31.35), EMBER, 10, ramp(t, 0.5, 0.5))
    glow_dot(fr, *cam.p(30.1, 31.15), EMBER, 7, ramp(t, 1.2, 0.5))
    pin(fr, cam, ALEX, "ALEXANDRIA · 48 BCE", t, 0.3, EMBER, 18, -14, 30)
    kinetic(fr, t, voice_words(5, *lw(63), 69.01), y=170, size=96, keys={"fire", "ships"}, max_w=W * 0.85)

# ================= PART 6 — THE BURNING QUESTION =================
def d_p6_spread(fr, cam, t, T):
    glow_dot(fr, *cam.p(29.85, 31.3), EMBER, 12, ramp(t, 0.4, 0.5))
    glow_dot(fr, *cam.p(30.05, 31.25), EMBER, 9, ramp(t, 1.0, 0.5))
    glow_dot(fr, *cam.p(29.95, 31.1), EMBER, 8, ramp(t, 1.6, 0.5))
    flash(fr, cam, (29.9, 31.3), t, 2.0, EMBER, 1.0)
    pin(fr, cam, ALEX, "THE DOCKS", t, 0.3, EMBER, 18, -58, 30)
    kinetic(fr, t, voice_words(6, *lw(65), 0.0), y=170, size=96, keys={"fire", "library"}, max_w=W * 0.85)

def c_warehouse(ss):
    def draw(fr, t, T):
        text(fr, "40,000 SCROLLS", W / 2, 260, "bebas", 130, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        text(fr, "BURNED — SAYS SENECA, QUOTING LIVY", W / 2, 400, "inter", 38, INK, 600, ramp(t, 0.6, 0.4), "cm", 0, False)
        # grain sacks + scroll bundles, ember glow pulsing
        for i in range(3):
            cv2.rectangle(fr, (560 + i * 260, 540), (740 + i * 260, 680), (190, 165, 120), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (560 + i * 260, 540), (740 + i * 260, 680), INK, 3, cv2.LINE_AA)
        ph = 0.5 + 0.5 * np.sin(t * 5.0)
        for i in range(3):
            cv2.circle(fr, (650 + i * 260, 510), int(14 + 8 * ph), EMBER, -1, cv2.LINE_AA)
        text(fr, "DIO SAYS: WAREHOUSES HOLDING GRAIN AND BOOKS", W / 2, 780, "inter", 36, INK, 600,
             ramp(t, 2.0, 0.4), "cm", 0, False)
        text(fr, "ATTRIBUTED — NOT EVERY WRITER AGREES", W / 2, 850, "inter", 30, (120, 110, 100), 600,
             ramp(t, 2.6, 0.4), "cm", 0, False)
    return papercut(draw)

def c_two_writers(ss):
    def draw(fr, t, T):
        # two mini cards: eyewitnesses vs later writers
        cv2.rectangle(fr, (140, 300), (900, 700), (250, 246, 236), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (140, 300), (900, 700), GOLD, 6, cv2.LINE_AA)
        text(fr, "THE MEN WHO", 520, 380, "bebas", 64, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "WERE THERE", 520, 460, "bebas", 64, INK, 400, ramp(t, 0.4, 0.4), "cm", 3, False)
        text(fr, "WROTE ABOUT SHIPS", 520, 580, "bebas", 56, GOLD, 400, ramp(t, 0.8, 0.4), "cm", 3, False)
        cv2.rectangle(fr, (1020, 300), (1780, 700), (250, 246, 236), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (1020, 300), (1780, 700), LAPIS, 6, cv2.LINE_AA)
        text(fr, "THE MEN WHO", 1400, 380, "bebas", 64, INK, 400, ramp(t, 1.2, 0.4), "cm", 3, False)
        text(fr, "WROTE LATER", 1400, 460, "bebas", 64, INK, 400, ramp(t, 1.4, 0.4), "cm", 3, False)
        text(fr, "WROTE ABOUT A LIBRARY", 1400, 580, "bebas", 52, LAPIS, 400, ramp(t, 1.8, 0.4), "cm", 3, False)
        text(fr, "THAT IS THE POINT", W / 2, 820, "inter", 40, INK, 600, ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_plutarch(ss):
    def draw(fr, t, T):
        text(fr, "A HISTORIAN WRITING", W / 2, 250, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "A CENTURY AND A HALF LATER", W / 2, 370, "bebas", 96, GOLD, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        y = 580
        cv2.line(fr, (360, y), (1560, y), INK, 5, cv2.LINE_AA)
        cv2.circle(fr, (420, y), 16, LAPIS, -1, cv2.LINE_AA)
        cv2.circle(fr, (1500, y), 16, GOLD, -1, cv2.LINE_AA)
        text(fr, "48 BCE · THE FIRE", 420, y + 40, "inter", 34, INK, 700, ramp(t, 1.2, 0.4), "cm", 0, False)
        text(fr, "PLUTARCH · c. 100 CE", 1500, y + 40, "inter", 34, INK, 700, ramp(t, 1.6, 0.4), "cm", 0, False)
        text(fr, "150 YEARS", W / 2, y - 70, "bebas", 64, GOLD, 400, ramp(t, 2.0, 0.4), "cm", 3, False)
        text(fr, "LATER IS NOT EYEWITNESS", W / 2, 780, "inter", 38, INK, 600, ramp(t, 2.6, 0.4), "cm", 0, False)
    return papercut(draw)

def c_caesar_page(ss):
    def draw(fr, t, T):
        text(fr, "CAESAR'S OWN ACCOUNT", W / 2, 240, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # the page
        cv2.rectangle(fr, (560, 340), (1360, 780), (250, 246, 236), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (560, 340), (1360, 780), INK, 4, cv2.LINE_AA)
        text(fr, "I BURNED THE SHIPS", 960, 430, "bebas", 72, INK, 400, ramp(t, 0.8, 0.4), "cm", 3, False)
        text(fr, "BECAUSE I COULD NOT DEFEND THEM", 960, 520, "inter", 36, INK, 600, ramp(t, 1.2, 0.4), "cm", 0, False)
        text(fr, "BOOKS", 780, 650, "bebas", 64, INK, 400, ramp(t, 1.8, 0.4), "cm", 3, False)
        text(fr, "LIBRARY", 1140, 650, "bebas", 64, INK, 400, ramp(t, 2.0, 0.4), "cm", 3, False)
        draw_x(fr, 780, 650, 110, 42, t, 2.4, 0.7, width=10)
        draw_x(fr, 1140, 650, 130, 42, t, 2.8, 0.7, width=10)
        text(fr, "HE SAYS NOTHING AT ALL ABOUT BOOKS", W / 2, 880, "inter", 38, INK, 600, ramp(t, 3.4, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p6_two(fr, cam, t, T):
    # the two pins are ~26px apart at this zoom, so their labels get opposite
    # vertical offsets (one above, one below) instead of both sitting on the
    # pins; "TWO DIFFERENT BUILDINGS" moves to a bottom caption.
    pin(fr, cam, (29.92, 31.28), "THE WAREHOUSE · BY THE DOCKS", t, 0.3, EMBER, 18, -70, 28)
    pin(fr, cam, (29.98, 31.18), "THE MOUSEION · ACROSS THE CITY", t, 0.8, GOLD, 18, 70, 28)
    x0, y0 = cam.p(29.95, 31.32); x1, y1 = cam.p(29.95, 31.05)
    cv2.line(fr, (int(x0), int(y0)), (int(x1), int(y1)), (240, 240, 236), 3, cv2.LINE_AA)
    lower(fr, t, 1.4, "TWO DIFFERENT BUILDINGS", "", col=GOLD, size=58)

def c_luckily(ss):
    def draw(fr, t, T):
        text(fr, "LUCKILY, THE LIBRARY", W / 2, 400, "bebas", 120, GOLD, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "SURVIVED CAESAR", W / 2, 540, "bebas", 120, GOLD, 400, ramp(t, 0.6, 0.4), "cm", 4)
        text(fr, "BUT SURVIVING WAS NOT THE SAME AS BEING SAVED", W / 2, 700, "inter", 38, GREY, 600,
             ramp(t, 1.4, 0.4), "cm")
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def c_three(ss):
    def draw(fr, t, T):
        text(fr, "A LIBRARY IS NOT ITS BUILDING", W / 2, 230, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # coin
        cv2.circle(fr, (480, 520), 70, (200, 170, 90), -1, cv2.LINE_AA)
        cv2.circle(fr, (480, 520), 70, INK, 4, cv2.LINE_AA)
        cv2.circle(fr, (480, 520), 42, INK, 3, cv2.LINE_AA)
        cv2.circle(fr, (480, 520), 9, INK, -1, cv2.LINE_AA)
        text(fr, "THE MONEY", 480, 640, "inter", 34, INK, 700, ramp(t, 1.0, 0.3), "cm", 0, False)
        # pen
        cv2.line(fr, (900, 440), (1020, 600), INK, 10, cv2.LINE_AA)
        cv2.circle(fr, (1020, 600), 12, GOLD, -1, cv2.LINE_AA)
        text(fr, "THE SCRIBES", 960, 640, "inter", 34, INK, 700, ramp(t, 1.4, 0.3), "cm", 0, False)
        # crown
        pts = np.array([[1380, 600], [1400, 470], [1440, 560], [1480, 470], [1500, 600]], np.int32)
        cv2.polylines(fr, [pts], False, GOLD, 8, cv2.LINE_AA)
        cv2.line(fr, (1380, 600), (1500, 600), GOLD, 8, cv2.LINE_AA)
        text(fr, "THE KINGS WHO CARE", 1440, 640, "inter", 34, INK, 700, ramp(t, 1.8, 0.3), "cm", 0, False)
        text(fr, "TAKE THOSE AWAY, AND THE SHELVES EMPTY THEMSELVES", W / 2, 780, "inter", 36, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_empty_shelves(ss):
    def draw(fr, t, T):
        shelf_bars(fr, t, 0.6, n=10, y=620, fade_one=0.3)
        text(fr, "WITHOUT A SINGLE FLAME BEING LIT", W / 2, 350, "bebas", 88, WHITE, 400, ramp(t, 0.3, 0.4), "cm", 3)
        text(fr, "ONE SCROLL AT A TIME", W / 2, 880, "inter", 38, GREY, 600, ramp(t, 2.0, 0.4), "cm")
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def d_p6_models(fr, cam, t, T):
    glow_dot(fr, *cam.p(29.92, 31.28), EMBER, 10, ramp(t, 0.5, 0.5))
    pin(fr, cam, (29.92, 31.28), "WAREHOUSE · BURNED", t, 0.4, EMBER, 18, -14, 28)
    pin(fr, cam, (29.98, 31.18), "MOUSEION · UNTOUCHED", t, 0.9, GOLD, 18, -14, 28)
    lower(fr, t, 1.6, "A WAREHOUSE FULL OF BOOKS IS NOT A LIBRARY", "", col=GOLD, size=62)

# ================= PART 7 — THE LONG DECLINE =================
def c_chairs(ss):
    def draw(fr, t, T):
        text(fr, "BY THE 260s, THE MEMBERSHIP", W / 2, 240, "bebas", 92, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "HAD SIMPLY STOPPED", W / 2, 350, "bebas", 92, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        for i in range(3):
            a = 1 - ramp(t, 1.2 + i * 0.9, 0.5)
            x = 620 + i * 340
            cv2.rectangle(fr, (x, 520), (x + 160, 700), (200, 170, 120), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (x, 520), (x + 160, 700), INK, 4, cv2.LINE_AA)
            cv2.rectangle(fr, (x, 430), (x + 160, 520), (200, 170, 120), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (x, 430), (x + 160, 520), INK, 4, cv2.LINE_AA)
        text(fr, "THE FUNDING DRIED UP · THE GREAT LIBRARIANS WERE GONE", W / 2, 800, "inter", 34, (120, 110, 100), 600,
             ramp(t, 3.6, 0.4), "cm", 0, False)
        datecard(fr, t, 4.2, "260s CE", "UNDER ROMAN RULE", col=LAPIS)
    return papercut(draw)

def d_p7_wars(fr, cam, t, T):
    flash(fr, cam, (29.95, 31.22), t, 0.8, EMBER, 0.8)
    pin(fr, cam, (29.95, 31.22), "THE PALACE QUARTER", t, 0.3, EMBER, 18, -14, 30)
    lower(fr, t, 1.6, "EACH TIME, FEWER PEOPLE CAME BACK TO REBUILD", "", col=EMBER, size=58)

def c_hypatia(ss):
    # NO person: only her instruments on an empty desk — the real astrolabe photo
    _p = asset("i_astrolabe")
    _patch = None
    if _p:
        _img = load_img(_p)
        _th = 420  # was 560: the captions at y800/860 crossed the photo's right edge
        _tw = int(_img.shape[1] * _th / _img.shape[0])
        _patch = cv2.resize(_img, (_tw, _th), interpolation=cv2.INTER_AREA)
    def draw(fr, t, T):
        text(fr, "415 CE", W / 2, 210, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        if _patch is not None:
            ph, pw = _patch.shape[:2]
            fr[330:330 + ph, 330:330 + pw] = _patch
            cv2.rectangle(fr, (330, 330), (330 + pw, 330 + ph), INK, 4, cv2.LINE_AA)
            text(fr, "HER ASTROLABE", 330 + pw // 2, 930, "inter", 30, INK, 600, ramp(t, 0.8, 0.4), "cm", 0, False)
        else:
            cx, cy = 700, 560
            for r in (150, 110, 70):
                cv2.circle(fr, (cx, cy), r, INK, 4, cv2.LINE_AA)
            cv2.line(fr, (cx - 150, cy), (cx + 150, cy), INK, 3, cv2.LINE_AA)
            cv2.line(fr, (cx, cy - 150), (cx, cy + 150), INK, 3, cv2.LINE_AA)
        # star chart: small dots + lines (right side)
        pts = [(1150, 460), (1250, 520), (1180, 600), (1300, 640), (1240, 480)]
        for x, y in pts:
            cv2.circle(fr, (x, y), 7, INK, -1, cv2.LINE_AA)
        cv2.polylines(fr, [np.array(pts, np.int32)], False, INK, 2, cv2.LINE_AA)
        text(fr, "HER INSTRUMENTS, ON AN EMPTY DESK", W / 2, 800, "inter", 36, INK, 600, ramp(t, 1.0, 0.4), "cm", 0, False)
        text(fr, "HYPATIA WAS MURDERED BY A MOB IN THE STREETS", W / 2, 860, "inter", 34, (120, 110, 100), 600,
             ramp(t, 1.6, 0.4), "cm", 0, False)
        credit(fr, "Photo: " + credit_for("i_astrolabe"))
    return papercut(draw)

def c_hypatia_x(ss):
    def draw(fr, t, T):
        text(fr, "HYPATIA KILLED", W / 2, 300, "bebas", 120, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        text(fr, "THE LIBRARY", W / 2, 440, "bebas", 120, INK, 400, ramp(t, 0.5, 0.4), "cm", 4, False)
        draw_x(fr, W / 2, 370, 620, 150, t, 1.2, 0.9)
        text(fr, "THE LIBRARY WAS ALREADY LONG GONE", W / 2, 640, "bebas", 72, LAPIS, 400, ramp(t, 2.2, 0.4), "cm", 3, False)
        text(fr, "BY THE TIME SHE DIED", W / 2, 730, "inter", 40, INK, 600, ramp(t, 2.8, 0.4), "cm", 0, False)
        text(fr, "SHE IS OFTEN LINKED TO IT IN FILMS — WRONGLY", W / 2, 860, "inter", 32, (120, 110, 100), 600,
             ramp(t, 3.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_shrug(ss):
    def draw(fr, t, T):
        text(fr, "NOT WITH A BANG", W / 2, 400, "bebas", 130, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "BUT WITH A SHRUG, A BUDGET CUT,", W / 2, 570, "bebas", 72, GOLD, 400, ramp(t, 0.8, 0.4), "cm", 3)
        text(fr, "AND A DOOR NOBODY OPENS ANY MORE", W / 2, 670, "bebas", 72, GOLD, 400, ramp(t, 1.3, 0.4), "cm", 3)
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

def c_lamp(ss):
    def draw(fr, t, T):
        a = 1 - ramp(t, 2.0, 2.5)
        if a > 0.01:
            glow_dot(fr, W / 2, 420, GOLD, 26, a)
            cv2.circle(fr, (W // 2, 420), 14, GOLD, -1, cv2.LINE_AA)
        text(fr, "THE DUST SETTLES", W / 2, 600, "bebas", 100, WHITE, 400, ramp(t, 0.3, 0.4), "cm", 3)
        text(fr, "THE LAMPS GO OUT ONE BY ONE", W / 2, 720, "inter", 40, GREY, 600, ramp(t, 1.0, 0.4), "cm")
        text(fr, "THE ROOMS HOLD ONLY SHADOWS NOW", W / 2, 800, "inter", 36, GREY, 600, ramp(t, 3.4, 0.4), "cm")
    return cardscene(draw, bgcam=None, fills=None)

# ================= PART 8 — WHAT SURVIVED =================
def c_twist(ss):
    def draw(fr, t, T):
        text(fr, "THE LIBRARY LOST ITS BUILDING", W / 2, 240, "bebas", 92, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_scroll_h(fr, 560, 420, 800, 130, t, 0.6, 1.0)
        a2 = ramp(t, 2.6, 0.8)
        if a2 > 0:
            cv2.rectangle(fr, (560, 600), (1360, 730), (250, 246, 236), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (560, 600), (1360, 730), GOLD, 4, cv2.LINE_AA)
            text(fr, "AND KEPT ITS IDEA", 960, 665, "bebas", 64, INK, 400, a2, "cm", 3, False)
        text(fr, "THE IDEA TURNED OUT TO BE INDESTRUCTIBLE", W / 2, 830, "inter", 38, INK, 600,
             ramp(t, 3.6, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p8_copies(fr, cam, t, T):
    route(fr, cam, [ALEX, (20.0, 36.5), ROME], t, 0.3, 1.6, "ship", GOLD, 20, 0.1)
    route(fr, cam, [ALEX, (38.0, 34.0), BAGHDAD], t, 0.8, 1.6, "ship", GOLD, 20, 0.1)
    traffic(fr, cam, [[ALEX, (20.0, 36.5), ROME], [ALEX, (38.0, 34.0), BAGHDAD]], t + 1, n=3, period=9, kind="ship", size=12)
    pin(fr, cam, ROME, "ROME", t, 1.8, GOLD, 18, -14, 28)
    pin(fr, cam, BAGHDAD, "BAGHDAD", t, 2.2, GOLD, 18, -14, 28)
    kinetic(fr, t, voice_words(8, *lw(90), 6.46), y=170, size=92, keys={"copied"}, max_w=W * 0.85)

def f_shadow_sept(ss):
    """L92 shadow experiment (map) then L93 head — the Greek Bible survives
    (Codex Alexandrinus photo). Switches at t=7.30, when L93 begins."""
    def f(t, T):
        if t < 7.3:
            cam = cam_lerp((29.9, 31.2, 45), (29.9, 31.2, 55), t / max(T, 0.01))
            fr = basemap(cam, EGYPT, 1.0, True, None)
            fr[:] = (fr.astype(np.float32) * BOTTOM[..., None]).astype(np.uint8)
            w = int(W * 0.7 * eout((t - 0.3) / 2.5))
            if w > 10:
                shade(fr, W // 2 - w // 2, 700, w, 70, 0.4)
            if w > 300:
                text(fr, "THE SHADOW AT NOON", W / 2, 735, "bebas", 44, CREAM, 400, ramp(t, 0.8, 0.4), "cm", 2, False)
            pin(fr, cam, ALEX, "ALEXANDRIA", t, 0.4, GOLD, 18, -14, 30)
            kinetic(fr, t, voice_words(8, *lw(92), ss), y=170, size=92, keys={"shadow"}, max_w=W * 0.85)
            if t > 7.05:
                a = clamp((t - 7.05) / 0.25)
                ph = kenburns(load_img(asset("i_septuagint")), 0, 1, 1.03, 1.06, 0.5, 0.36, desat=0.55)
                fr = cv2.addWeighted(fr, 1 - a, ph, a, 0)
            return fr
        fr = kenburns(load_img(asset("i_septuagint")), t - 7.3, T - 7.3, 1.03, 1.08, 0.5, 0.36, desat=0.55)
        shade(fr, 0, H - 330, W, 330, 0.35)
        namebar(fr, t - 7.3, 0.25, "THE GREEK BIBLE SURVIVED", "CODEX ALEXANDRINUS — NAMED FOR ALEXANDRIA")
        credit(fr, "Photo: " + credit_for("i_septuagint"))
        return fr
    return f

def c_catalogue(ss):
    def draw(fr, t, T):
        text(fr, "THE CATALOGUE IDEA SURVIVED", W / 2, 250, "bebas", 100, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        for i in range(5):
            a = ramp(t, 0.8 + i * 0.5, 0.4)
            draw_tablet(fr, 660 + i * 90, 420, 220, 300, alpha=a)
        text(fr, "IN EVERY LIBRARY THAT CAME AFTER", W / 2, 800, "inter", 38, INK, 600, ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p8_museums(fr, cam, t, T):
    pin(fr, cam, (13.4, 52.5), "BERLIN", t, 0.4, GOLD, 18, -14, 26)
    pin(fr, cam, (2.35, 48.86), "PARIS", t, 0.8, GOLD, 18, -14, 26)
    pin(fr, cam, ROME, "ROME", t, 1.2, GOLD, 18, -14, 26)
    pin(fr, cam, (-0.13, 51.5), "LONDON", t, 1.6, GOLD, 18, -14, 26)
    kinetic(fr, t, voice_words(8, *lw(94), 37.00), y=170, size=110, keys={"museum"}, max_w=W * 0.85)

def biblio_scene(ss, name, line, z0=1.03, z1=1.12, fy=0.36):
    """Modern library: real footage if the fetcher found it, else the photo."""
    if asset("v_biblio"):
        return videoscene("v_biblio", 0.0, lab=name, sub=line, credit_s="Bibliotheca Alexandrina · via Wikimedia Commons")
    return photoscene("i_biblio_ext", name, line, fy=fy, z0=z0, z1=z1)

def c_biblio8(ss):
    def extra(fr, t, T):
        counter(fr, t, 0.5, 8, "", " MILLION BOOKS", "THE NEW LIBRARY'S CAPACITY", "BIBLIOTHECA ALEXANDRINA · OPENED 2002",
                x=W / 2, y=400, dur=1.4, col=GOLD, size=190, decimals=0)
    return photoscene("i_biblio_room", "A GREAT TILTED DISC OF GLASS AND STONE", "BUILT TO HOLD EIGHT MILLION BOOKS",
                      fy=0.4, z0=1.02, z1=1.08, extra=extra)

def c_end(ss):
    def draw(fr, t, T):
        text(fr, "THE IDEA OUTLIVED", W / 2, 400, "bebas", 140, GOLD, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE BUILDING", W / 2, 570, "bebas", 140, GOLD, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "THE LIBRARY THAT HELD ALL HUMAN KNOWLEDGE — THEN BURNED", W / 2, 740, "inter", 32, GREY, 600,
             ramp(t, 1.6, 0.4), "cm")
        bar(fr, W / 2 - 300, 820, 600, 8, GOLD, ramp(t, 2.0, 0.4))
    return cardscene(draw, bgcam=((29.9, 31.2, 45), (29.9, 31.2, 48)), fills=EGYPT)

# ================= PART LISTS =================
def g_title(fr, t, T):
    kinetic(fr, t, voice_words(1, *lw(1), 0.0), y=300, size=110, keys={"library"})

def dim_extra(fr, t, T):
    shade(fr, 0, 0, W, H, ramp(t, 1.0, 4.0) * 0.45)

CH = dict(c0=(29.9, 31.2, 45), c1=(29.9, 31.2, 50), fills=EGYPT, col=GOLD)

PART1 = [
    (0.00, globescene((5, 18, 330), (29.9, 31.2, 2580), EGYPT, draw=g_title)),
    (7.26, mapscene((29.9, 31.2, 45), (29.9, 31.2, 120), EGYPT, draw=d_p1_harbour)),
    (11.47, photoscene("i_harbour", "ALEXANDRIA", "THE CITY THAT HELD EVERY BOOK")),
    (15.34, c_fire_x(15.34)),
    (21.05, mapscene((29.9, 31.2, 45), (29.9, 31.2, 60), EGYPT, draw=d_p1_what)),
    (25.70, photoscene("i_library", "THE READING HALL", "THE DREAM WAS NEVER JUST A BUILDING")),
    (30.70, c_idea_big(30.70)),
    (36.79, c_shelf_fade(36.79)),
    (43.09, photoscene("i_papyrus", "EVERY BOOK IN THE WORLD", "PAPYRUS AND INK — BEFORE THE PRINTING PRESS")),
    (52.06, photoscene("i_ship", "PAPYRUS, INK AND SHIPS", "THEY TRIED TO OWN EVERY BOOK THAT EXISTED")),
    (57.70, c_scroll_story(57.70)),
    (63.79, photoscene("i_ruins", "POMPEY'S PILLAR · ALEXANDRIA", "ARCHAEOLOGISTS DUG — AND FOUND NO ADDRESS")),
    (71.13, mapscene((29.9, 31.2, 60), (29.9, 31.2, 140), EGYPT, draw=d_p1_noaddress(71.13))),
    (76.73, photoscene("i_map_old", "331 BCE · ALEXANDER FOUNDS THE CITY", "THE ANCIENT CITY PLAN — PUTZGER, 1901")),
]

PART2 = [
    (-3.0, chapter(2, "FOUNDING", **CH)),
    (0.00, mapscene((20, 35, 25), (29.9, 31.2, 45), EGYPT_GREECE, draw=d_p2_empire)),
    (6.11, mapscene((29.9, 31.2, 45), (29.9, 31.2, 80), EGYPT, draw=d_p2_ptolemy)),
    (8.27, mapscene((29.9, 31.2, 80), (29.9, 31.2, 150), EGYPT, draw=d_p2_pharos)),
    (14.52, c_demetrius(14.52)),
    (27.54, photoscene("i_library", "THE MOUSEION", "SHRINE OF THE MUSES — HOME OF THE WORD MUSEUM", fy=0.5)),
    (35.04, c_museum(35.04)),
    (41.00, c_paid(41.00)),
    (47.17, photoscene("i_pharos", "THE PHAROS", "ONE OF THE WONDERS OF THE ANCIENT WORLD")),
    (56.51, mapscene((28, 33, 40), (27.5, 35, 55), EGYPT_GREECE, draw=d_p2_pergamum)),
    (62.38, c_dream(62.38)),
    (70.81, mapscene((22, 36, 35), (26, 34, 45), EGYPT_GREECE, draw=d_p2_scale)),
    (76.56, photoscene("i_library", "THE DEAL", "EVERYTHING THEY NEEDED — FOR ALL HUMAN KNOWLEDGE", fy=0.6)),
]

PART3 = [
    (-3.0, chapter(3, "THE HUNT", **CH)),
    (0.00, mapscene((29.9, 31.2, 60), (29.9, 31.2, 140), EGYPT, draw=d_p3_hunt)),
    (4.66, mapscene((29.9, 31.2, 140), (29.9, 31.2, 200), EGYPT, draw=d_p3_search)),
    (11.77, photoscene("i_papyrus", "THE LIBRARY KEPT THE ORIGINAL", "COPIES WENT BACK — ORIGINALS STAYED", fy=0.4)),
    (18.32, photoscene("i_papyrus", "THE COPYISTS' WORKSHOP", "THE ENGINE OF THE WHOLE LIBRARY", fy=0.65)),
    (25.99, c_scroll_pov(25.99)),
    (34.12, mapscene((27, 34, 40), (24, 37, 70), EGYPT_GREECE, draw=d_p3_athens)),
    (39.74, c_talents(39.74)),
    (47.45, photoscene("i_library", "THE KING KEPT THE ORIGINALS", "AND TOLD ATHENS TO KEEP THE SILVER TOO", fy=0.5)),
    (55.14, c_400years(55.14)),
    (66.25, c_tally(66.25)),
    (71.70, photoscene("i_library", "PICTURE THE SHELVES INSTEAD", "ROOM AFTER ROOM, EVERY SHELF FULL", fy=0.45)),
    (78.86, c_pinakes(78.86)),
]

PART4 = [
    (-3.0, chapter(4, "THE SCHOLARS", **CH)),
    (0.00, c_crumble(0.00)),
    (6.96, photoscene("i_papyrus", "ZENODOTUS · FIRST HEAD LIBRARIAN", "FIXING THE TRUE TEXT OF HOMER", fy=0.4)),
    (17.99, f_ruins_dots(17.99)),
    (29.57, mapscene((31.5, 27, 60), (31.5, 27, 80), EGYPT, draw=d_p4_nile)),
    (36.36, photoscene("i_library", "THE CLEVEREST ADDRESS ON EARTH", "TWO HUNDRED YEARS OF SCHOLARS", fy=0.5)),
    (43.36, photoscene("i_euclid", "EUCLID'S ELEMENTS", "STILL TAUGHT IN SCHOOLS TODAY", fy=0.4)),
    (49.78, mapscene((29.9, 31.2, 45), (29.9, 31.2, 70), EGYPT, draw=d_p4_eratosthenes)),
    (59.38, photoscene("i_aswan", "SYENE · FAR UP THE NILE", "THE SUN SHONE STRAIGHT DOWN A DEEP WELL")),
    (66.97, mapscene((31.5, 27.5, 55), (31.5, 27.5, 65), EGYPT, draw=d_p4_stick)),
    (69.61, c_measure(69.61)),
    (75.93, mapscene((31.5, 27.5, 55), (31.5, 27.5, 65), EGYPT, draw=d_p4_paced)),
    (82.75, globescene((0, 25, 700), (70, 25, 700), EGYPT, draw=d_p4_globe)),
]

PART5 = [
    (-3.0, chapter(5, "THE GOLDEN AGE", **CH)),
    (0.00, photoscene("i_library", "HOW BIG IS A BALL?", "MEASURING THE CURVE OF ONE TINY PATCH", fy=0.5)),
    (4.56, mapscene((29.9, 31.2, 45), (29.9, 31.2, 55), EGYPT, draw=d_p5_shadow)),
    (9.62, mapscene((25, 32, 35), (25, 32, 40), EGYPT, draw=d_p5_grid)),
    (17.52, photoscene("i_library", "POETS, DOCTORS AND ASTRONOMERS", "MAPPING THE STARS, WRITING POEMS", fy=0.6)),
    (24.06, c_herophilus(24.06)),
    (29.73, mapscene((25, 33, 28), (28, 33, 32), EGYPT_GREECE, draw=d_p5_net)),
    (35.18, photoscene("i_library", "NOT A QUIET ROOM — A WORKSHOP", "EVERY SCROLL WAS A TOOL", fy=0.45)),
    (42.28, photoscene("i_library", "A GOLDEN AGE", "A ROOM FULL OF PEOPLE TRYING TO FIND THINGS OUT", fy=0.5)),
    (48.78, c_dimming(48.78)),
    (56.97, mapscene((30, 32, 45), (31.5, 33.5, 60), EGYPT, draw=d_p5_expel)),
    (62.96, c_coins(62.96)),
    (69.01, mapscene((29.9, 31.2, 120), (29.9, 31.2, 160), EGYPT, draw=d_p5_fire, dim=0.7)),
    (76.14, photoscene("i_caesar", "JULIUS CAESAR · 48 BCE", "HE BURNED HIS OWN ESCAPE ROUTE")),
]

PART6 = [
    (-3.0, chapter(6, "THE BURNING QUESTION", **CH)),
    (0.00, mapscene((29.9, 31.2, 140), (29.9, 31.2, 170), EGYPT, draw=d_p6_spread, dim=0.7)),
    (7.88, photoscene("i_harbour", "THE HARBOUR THAT NIGHT", "THE SHIPS ARE BURNING ON THE WATER", fy=0.5)),
    (15.13, c_warehouse(15.13)),
    (24.81, c_two_writers(24.81)),
    (31.44, c_plutarch(31.44)),
    (38.26, c_caesar_page(38.26)),
    (46.20, mapscene((29.95, 31.22, 200), (29.95, 31.22, 260), EGYPT, draw=d_p6_two)),
    (54.55, photoscene("i_library", "STRABO VISITS · c. 20 BCE", "THE MOUSEION STILL WORKING", fy=0.5)),
    (60.11, c_luckily(60.11)),
    (66.50, c_three(66.50)),
    (73.80, c_empty_shelves(73.80)),
    (79.58, mapscene((29.95, 31.22, 200), (29.95, 31.22, 240), EGYPT, draw=d_p6_models)),
]

PART7 = [
    (-3.0, chapter(7, "THE LONG DECLINE", **CH)),
    (0.00, photoscene("i_library", "IT FADED OVER CENTURIES", "A SLOW DIMMING OF THE LIGHTS", fy=0.5, extra=dim_extra)),
    (5.99, c_chairs(5.99)),
    (14.04, mapscene((29.9, 31.2, 70), (29.9, 31.2, 90), EGYPT, draw=d_p7_wars)),
    (21.65, photoscene("i_ruins", "391 CE · THE GREAT TEMPLE TORN DOWN", "NOBODY RECORDED WHETHER ANY BOOKS WERE STILL INSIDE", fy=0.4)),
    (26.88, c_hypatia(26.88)),
    (32.74, c_hypatia_x(32.74)),
    (39.52, photoscene("i_ruins", "NO SINGLE DATE FOR THE END", "NO LAST DAY, NO RUINED SHELL YOU CAN VISIT", fy=0.6)),
    (47.16, photoscene("i_library", "THE SHELVES EMPTIED", "THE GREATEST COLLECTION QUIETLY CEASED TO EXIST", fy=0.6)),
    (54.12, c_shrug(54.12)),
    (61.54, photoscene("i_library", "ONLY SILENCE", "NO FIRE TO BLAME AND NO VILLAIN TO CURSE", fy=0.8)),
    (68.53, photoscene("i_ruins", "THE LAST SCHOLAR LEAVES", "HE SIMPLY FINDS HIS PAY HAS STOPPED", fy=0.5)),
    (75.51, c_lamp(75.51)),
]

PART8 = [
    (-3.0, chapter(8, "WHAT SURVIVED", **CH)),
    (0.00, c_twist(0.00)),
    (6.46, mapscene((25, 33, 28), (28, 33, 32), EGYPT_GREECE, draw=d_p8_copies)),
    (13.78, photoscene("i_euclid", "EUCLID SURVIVED", "STILL TAUGHT MORE THAN TWO THOUSAND YEARS LATER", fy=0.6)),
    (21.67, f_shadow_sept(21.67)),
    (30.49, c_catalogue(30.49)),
    (37.00, mapscene((15, 45, 18), (15, 45, 22), EGYPT, draw=d_p8_museums)),
    (45.49, biblio_scene(45.49, "IN 2002, A NEW LIBRARY ROSE", "A GREAT TILTED DISC OF GLASS AND STONE")),
    (53.04, c_biblio8(53.04)),
    (59.40, photoscene("i_biblio_room", "THE SAME IMPOSSIBLE DREAM", "A DREAM THAT OUTLIVES ITS BUILDING IS NOT REALLY DEAD", fy=0.6)),
    (66.53, photoscene("i_harbour_now", "THE SAME SHORE, TODAY", "ITS BOOKS ARE STILL HERE")),
    (73.51, c_end(73.51)),
]

PARTS = {1: PART1, 2: PART2, 3: PART3, 4: PART4, 5: PART5, 6: PART6, 7: PART7, 8: PART8}
