"""Cooper documentary — scenes.py.
The Man Who Jumped Out of a Plane With $200,000 — and Vanished Forever.
9 parts, 99 shots, 1920x1080 30fps. Voice: our Liam take (710.59s), split into
9 parts of <=90s; word timings from our own words.json (partN_v01_words.json).

Template: Alexandria's scenes.py (same project layout, same shot grammar:
cuts on trigger words, paper X cut scenes, kinetic titles, chapter cards).
Alexandria was NOT modified.

LOOK — Cooper's own, NOT Alexandria's gold/lapis and NOT the repo default:
  STORM  #16283f storm blue (night rain, forest, the jump — where he vanishes)
  GREEN  #2e7d4f ransom green (money, the bag, the bills — what he carried)
  PAPER  #f5efe3 paper (cut scenes)
  No ember/fire colours anywhere: fire is never named in this story.
Shot starts come from sentences.json (line starts) and word_at() trigger words.
Paper cut scenes use endpoint-growing X lines — NEVER strokeDasharray
(the dash technique fragments into scattered slashes).
NO clipping() calls: no exact newspaper quote was supplied or verified for
this story, and a clipping must quote its source word for word — so none is
invented. If a verified quote is supplied later, add one clipping then.
NO child is depicted anywhere: the 1980 find is adult hands + drawn bills only.
Cooper's fate is disputed: every theory is attributed ("the FBI believes...",
"some investigators argue..."), never asserted.
Photo rules (PHOTOS-LOG.md) are obeyed throughout: the 4 soft images are
shown small (smallphoto), never full-screen; i_forest is a vertical pan of a
portrait; i_fbi_search is generic only (2002 Amerithrax, never Cooper);
i_night is generic atmosphere (West Virginia), never a location claim;
the rotting Tena Bar bills have NO photo — they are drawn, and clean bills
are never captioned as the rotting find; suspects are file/stamp graphics,
no portraits.
"""
import json as _json
import os as _os
import numpy as np
import cv2
import re as _re
from docukit import *

# ---------------- Cooper palette ----------------
STORM = (22, 40, 63)      # #16283f storm blue
GREEN = (46, 125, 79)     # #2e7d4f ransom green
PAPYRUS = (245, 239, 227) # #f5efe3 paper
INK = (24, 24, 26)
CREAM = (240, 230, 207)

USA = {"United States of America": (STORM, 0.42)}
USA_MEX = {"United States of America": (STORM, 0.42), "Mexico": (GREEN, 0.30)}

# ---------------- Cooper overrides of the repo defaults ----------------
# The repo is read-only, so these shadow the imported names in THIS module.
# kinetic: (1) key words in ransom GREEN, not the repo's bright YELLOW;
# (2) pop scale 1.10 (not 1.35) + a wider word gap, so a popping word never
# touches its neighbour; (3) auto-fit to at most 3 lines (shrink, floor 72);
# (4) the title block is clamped into the frame.
_kinetic_repo = kinetic
def kinetic(fr, t, words, x=W / 2, y=H / 2, size=120, col=WHITE, keys=None,
            key_col=None, font_name="bebas", max_w=W * 0.8, line_h=1.0,
            upper=True, t1=None, pop=0.22, track=2):
    if key_col is None: key_col = GREEN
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
    """As the repo's photoscene, but the name bar is Cooper GREEN,
    not the repo's orange."""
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
        if nm: namebar(fr, t, 0.25, nm, line, col=GREEN)
        credit(fr, ("" if name in CREDIT_OVERRIDE else "Photo: ") + credit_for(name))
        if extra: extra(fr, t, T)
        return fr
    return f

# Full credit lines with a date on every photo where the source gives one.
CREDIT_OVERRIDE.update({
  "i_ticket": "Federal Bureau of Investigation, 2016 · Public domain · via Wikimedia Commons",
  "i_portland": "David Falconer (NARA), May 1973 · Public domain · via Wikimedia Commons",
  "i_portland_dusk": "David Falconer (NARA), May 1973 · Public domain · via Wikimedia Commons",
  "i_727_northwest": "Unknown photographer, 31 January 1970 · Public domain · via Wikimedia Commons",
  "i_727_flight": "ChaosInABottle, 2020 · CC BY-SA 4.0 · via Wikimedia Commons",
  "i_money": "Merzperson, 2007 · Public domain · via Wikimedia Commons",
  "i_twenty": "U.S. Treasury Department, 2013 · Public domain · via Wikimedia Commons",
  "i_airstair": "Robert Rynerson, 1975 · CC BY 2.5 · via Wikimedia Commons",
  "i_parachute_exit": "Rstpch, 2024 · CC BY-SA 4.0 · via Wikimedia Commons",
  "i_canopy": "Rstpch, 2024 · CC BY-SA 4.0 · via Wikimedia Commons",
  "i_night": "ForestWander, West Virginia, 2010 · CC BY-SA 3.0 us · via Wikimedia Commons",
  "i_forest": "Jagstar12, Hoh Rain Forest, Washington, 2007 · CC BY 2.5 · via Wikimedia Commons",
  "i_sketch_a": "Federal Bureau of Investigation, 28 November 1971 · Public domain · via Wikimedia Commons",
  "i_sketch_b": "Roy Rose (FBI), 1973 · Public domain · via Wikimedia Commons",
  "i_fbi_search": "Federal Bureau of Investigation, 2002 Amerithrax search · Public domain · via Wikimedia Commons",
  "i_river": "Hux, Columbia River Gorge, 2009 · Public domain · via Wikimedia Commons",
  "i_vane": "Tank67, 2009 · Public domain · via Wikimedia Commons",
})


# ---------------- places (lon, lat) ----------------
PORTLAND = (-122.68, 45.52)
SEATTLE = (-122.33, 47.61)
RENO = (-119.81, 39.53)
MEXICO_CITY = (-99.13, 19.43)
JUMP = (-122.55, 45.95)       # approximate jump area, southwest Washington (Ariel area) — illustrative only
CASTLE_ROCK = (-122.91, 46.27)
TENA_BAR = (-122.55, 45.72)   # Columbia River near Vancouver, WA — the beach itself, not the Gorge photo

# ---------------- line timings (part-relative) ----------------
_SENTS = _json.load(open(_os.path.join(ROOT, "sentences.json")))
_FIRST = {1: 1, 2: 14, 3: 26, 4: 38, 5: 50, 6: 61, 7: 72, 8: 83, 9: 94}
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

def draw_x(fr, cx, cy, hw, hh, t, t0, dur=0.9, col=GREEN, width=16):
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

def draw_stamp(fr, cx, cy, s, t, t0, col=GREEN, size=64):
    """A rubber stamp slamming down: bordered box + word, slightly rotated."""
    a = ramp(t, t0, 0.25)
    if a <= 0.01: return
    w = text_w(s, "bebas", size) + 60
    h = size + 36
    ov = fr.copy()
    cv2.rectangle(ov, (int(cx - w / 2), int(cy - h / 2)), (int(cx + w / 2), int(cy + h / 2)),
                  tuple(int(c) for c in col), 5, cv2.LINE_AA)
    cv2.addWeighted(ov, a, fr, 1 - a, 0, fr)
    text(fr, s, cx, cy, "bebas", size, col, 400, a, "cm", 4, False)

def draw_file_card(fr, x, y, w, h, t, t0, name, lines, stamp=None, stamp_t=None):
    """A suspect file card on paper: name bar + typed lines + optional stamp.
    No portrait, no photo — the suspects phase is files and stamps only."""
    a = ramp(t, t0, 0.4)
    if a <= 0.01: return
    cv2.rectangle(fr, (x, y), (x + w, y + h), (250, 246, 236), -1, cv2.LINE_AA)
    cv2.rectangle(fr, (x, y), (x + w, y + h), INK, 4, cv2.LINE_AA)
    cv2.rectangle(fr, (x, y), (x + w, y + 84), tuple(int(c) for c in STORM), -1, cv2.LINE_AA)
    text(fr, name, x + 30, y + 42, "bebas", 56, CREAM, 400, a, "lm", 2, False)
    for i, ln in enumerate(lines):
        text(fr, ln, x + 30, y + 140 + i * 52, "inter", 34, INK, 600,
             ramp(t, t0 + 0.5 + i * 0.4, 0.4), "lt", 0, False)
    if stamp:
        draw_stamp(fr, x + w - 190, y + h - 90, stamp, t, stamp_t if stamp_t is not None else t0 + 1.6)

def draw_tie(fr, cx, cy, t, t0, scale=1.0, col=INK):
    """Cooper's black clip-on tie + pearl tie pin, drawn large on paper."""
    cx, cy = int(cx), int(cy)  # cv2.circle rejects float centers (W / 2 == 960.0)
    a = ramp(t, t0, 0.4)
    if a <= 0.01: return
    w = int(70 * scale); h = int(300 * scale)
    pts = np.array([[cx - w // 2, cy - h // 2], [cx + w // 2, cy - h // 2],
                    [cx + w // 2, cy + h // 2 - 60], [cx, cy + h // 2],
                    [cx - w // 2, cy + h // 2 - 60]], np.int32)
    cv2.fillPoly(fr, [pts], tuple(int(c) for c in col), cv2.LINE_AA)
    cv2.polylines(fr, [pts], True, tuple(int(c) for c in col), 3, cv2.LINE_AA)
    cv2.circle(fr, (cx, cy - 20), int(14 * scale), (235, 235, 225), -1, cv2.LINE_AA)
    cv2.circle(fr, (cx, cy - 20), int(14 * scale), col, 3, cv2.LINE_AA)

def draw_bill_stack(fr, x, y, w, h, t, t0, n=5, col=GREEN):
    """A stack of green bills, appearing one by one."""
    for i in range(n):
        a = ramp(t, t0 + i * 0.25, 0.3)
        if a <= 0.01: continue
        yy = y - i * 26
        cv2.rectangle(fr, (x, yy), (x + w, yy + 22), tuple(int(c) for c in col), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (x, yy), (x + w, yy + 22), INK, 2, cv2.LINE_AA)

def draw_parachute(fr, cx, cy, r, t, t0, col=GREEN):
    """A round parachute canopy + lines, growing open."""
    p = eout((t - t0) / 0.9)
    if p <= 0.01: return
    rr = int(r * p)
    cv2.ellipse(fr, (cx, cy), (rr, int(rr * 0.55)), 0, 180, 360, tuple(int(c) for c in col), -1, cv2.LINE_AA)
    cv2.ellipse(fr, (cx, cy), (rr, int(rr * 0.55)), 0, 180, 360, INK, 3, cv2.LINE_AA)
    for dx in (-0.6, -0.2, 0.2, 0.6):
        cv2.line(fr, (int(cx + dx * rr), cy + int(rr * 0.15)),
                 (int(cx + dx * rr * 0.4), cy + int(rr * 1.1)), INK, 3, cv2.LINE_AA)

def draw_stairs(fr, x, y, w, h, t, t0, col=INK):
    """The 727 rear airstair, lowering step by step."""
    p = eout((t - t0) / 1.0)
    if p <= 0.01: return
    n = 5
    for i in range(n):
        if p < (i + 1) / n: break
        sx = x + int(w * i / n); sy = y + int(h * i / n)
        cv2.rectangle(fr, (sx, sy), (sx + int(w / n), sy + 26), tuple(int(c) for c in col), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (sx, sy), (sx + int(w / n), sy + 26), (250, 246, 236), 2, cv2.LINE_AA)

# ---------------- word lookup (for trigger-word timing) ----------------
WD = {}
for _p in range(1, 10):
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

# ---------------- small / soft photo helper ----------------
def smallphoto(name, nm=None, line=None, max_w=880, max_h=760):
    """A soft or documentary photo shown SMALL on dark, with a border —
    never blown up full-screen. Used for the 4 soft images (sketches,
    airstair, period 727) and for the ticket document."""
    _p = asset(name)
    _patch = None
    if _p:
        _img = load_img(_p)
        _h, _w = _img.shape[:2]
        _s = min(max_w / _w, max_h / _h, 1.0)
        _patch = cv2.resize(_img, (int(_w * _s), int(_h * _s)), interpolation=cv2.INTER_AREA)
    def f(t, T):
        fr = dark()
        if _patch is not None:
            ph, pw = _patch.shape[:2]
            x0 = (W - pw) // 2; y0 = max(90, (760 - ph) // 2 + 60)
            fr[y0:y0 + ph, x0:x0 + pw] = _patch
            cv2.rectangle(fr, (x0, y0), (x0 + pw, y0 + ph), (240, 240, 236), 4, cv2.LINE_AA)
        shade(fr, 0, H - 330, W, 330, 0.35)
        if nm: namebar(fr, t, 0.25, nm, line, col=GREEN)
        credit(fr, ("" if name in CREDIT_OVERRIDE else "Photo: ") + credit_for(name))
        return fr
    return f

def forest_pan(name, nm=None, line=None):
    """i_forest is portrait 1920x4624: a slow vertical pan down the tall
    trunks, cropped to 16:9 — never squashed, never a still crop."""
    _p = asset(name)
    def f(t, T):
        if not _p:
            return blackcard(nm or "", line)(t, T)
        img = load_img(_p)
        h, w = img.shape[:2]
        s = W / w
        scaled = cv2.resize(img, (W, int(h * s)), interpolation=cv2.INTER_AREA)
        sh = scaled.shape[0]
        y0 = int((sh - H) * ease(t / max(T, 0.01)))
        fr = scaled[y0:y0 + H].copy()
        o = fr.astype(np.float32); g = o.mean(axis=2, keepdims=True)
        fr = np.clip((o * 0.45 + g * 0.55) * 0.85 * VIG[..., None] ** 0.6, 0, 255).astype(np.uint8)
        shade(fr, 0, H - 330, W, 330, 0.35)
        if nm: namebar(fr, t, 0.25, nm, line, col=GREEN)
        credit(fr, "Photo: " + credit_for(name))
        return fr
    return f

# ================= PART 1 — THE HOOK =================
def g_title(fr, t, T):
    kinetic(fr, t, voice_words(1, *lw(1), 0.0), y=300, size=110, keys={"jumps", "dollars"})

def d_p1_vanish(fr, cam, t, T):
    label(fr, cam, (-122.0, 47.5), "THE PACIFIC NORTHWEST", t, 0.1, 34, (150, 190, 220), track=6)
    pin(fr, cam, PORTLAND, "PORTLAND", t, 0.3, GREEN, 18, -14, 30)
    kinetic(fr, t, voice_words(1, *lw(2), 5.51), y=200, size=100, keys={"never", "name"}, max_w=W * 0.8)

def c_date1971(ss):
    def draw(fr, t, T):
        text(fr, "24 NOVEMBER 1971", W / 2, 300, "bebas", 150, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        text(fr, "THE DAY BEFORE THANKSGIVING", W / 2, 450, "bebas", 84, GREEN, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        bar(fr, W / 2 - 300, 540, 600, 8, GREEN, ramp(t, 1.0, 0.4))
        text(fr, "RAIN FALLING OVER PORTLAND, OREGON", W / 2, 640, "inter", 40, INK, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
        text(fr, "A QUIET MAN IN HIS FORTIES BUYS A TICKET TO SEATTLE", W / 2, 720, "inter", 36, (120, 110, 100), 600,
             ramp(t, 1.9, 0.4), "cm", 0, False)
    return papercut(draw)

def c_desc(ss):
    def draw(fr, t, T):
        text(fr, "ABOUT SIX FEET TALL", W / 2, 230, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "DARK HAIR · BROWN EYES", W / 2, 340, "bebas", 72, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        draw_tie(fr, W / 2, 560, t, 1.0, scale=1.0)
        text(fr, "DARK SUIT · WHITE SHIRT · THIN BLACK TIE", W / 2, 800, "inter", 36, INK, 600,
             ramp(t, 1.6, 0.4), "cm", 0, False)
        text(fr, "BLACK RAINCOAT · DARK SUNGLASSES", W / 2, 860, "inter", 36, INK, 600,
             ramp(t, 2.0, 0.4), "cm", 0, False)
        text(fr, "HE CALLS HIMSELF DAN COOPER — “D.B.” IS A REPORTER'S ERROR THAT STUCK", W / 2, 950, "inter", 30,
             (120, 110, 100), 600, ramp(t, 2.6, 0.4), "cm", 0, False)
    return papercut(draw)

def c_note(ss):
    def draw(fr, t, T):
        text(fr, "HE HANDS HER A FOLDED NOTE", W / 2, 240, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # the folded note, sliding across
        p = eout((t - 0.8) / 1.2)
        x = int(560 + 400 * p)
        cv2.rectangle(fr, (x, 420), (x + 800, 620), (250, 246, 236), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (x, 420), (x + 800, 620), INK, 4, cv2.LINE_AA)
        cv2.line(fr, (x + 40, 480), (x + 760, 480), (120, 110, 100), 3, cv2.LINE_AA)
        cv2.line(fr, (x + 40, 540), (x + 560, 540), (120, 110, 100), 3, cv2.LINE_AA)
        text(fr, "SHE SLIPS IT INTO HER POCKET UNREAD", W / 2, 720, "bebas", 64, INK, 400, ramp(t, 2.2, 0.4), "cm", 3, False)
        text(fr, "MEN TRAVELLING ALONE HAND NOTES TO FLIGHT ATTENDANTS ALL THE TIME", W / 2, 800, "inter", 32,
             (120, 110, 100), 600, ramp(t, 2.8, 0.4), "cm", 0, False)
    return papercut(draw)

def c_bomb_x(ss):
    flirt = word_at(1, 8, "flirting") - ss
    bomb = word_at(1, 10, "bomb") - ss
    def draw(fr, t, T):
        text(fr, "SHE THINKS HE IS ONLY", W / 2, 260, "bebas", 84, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "FLIRTING", W / 2, 380, "bebas", 130, INK, 400, ramp(t, 0.5, 0.4), "cm", 4, False)
        draw_x(fr, W / 2, 380, 320, 110, t, max(flirt, 1.0), 0.9)
        text(fr, "HE SAYS HE HAS A BOMB", W / 2, 560, "bebas", 110, GREEN, 400, ramp(t, bomb, 0.4), "cm", 3, False)
        text(fr, "IN HIS BRIEFCASE", W / 2, 680, "bebas", 84, INK, 400, ramp(t, bomb + 0.5, 0.4), "cm", 3, False)
        text(fr, "WIRES · RED STICKS · A BATTERY", W / 2, 790, "inter", 36, INK, 600,
             ramp(t, bomb + 1.0, 0.4), "cm", 0, False)
    return papercut(draw)

def c_case(ss):
    def draw(fr, t, T):
        text(fr, "HE OPENS THE CASE JUST ENOUGH", W / 2, 240, "bebas", 84, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # briefcase: lid lifting, wires inside
        p = eout((t - 0.8) / 1.0)
        cv2.rectangle(fr, (660, 480), (1260, 700), (40, 40, 44), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (660, 480), (1260, 700), INK, 4, cv2.LINE_AA)
        lid = int(120 * p)
        cv2.rectangle(fr, (660, 480 - lid), (1260, 540 - lid), (70, 70, 76), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (660, 480 - lid), (1260, 540 - lid), INK, 4, cv2.LINE_AA)
        if p > 0.5:
            for i, xx in enumerate((760, 900, 1040, 1160)):
                a = ramp(t, 1.4 + i * 0.2, 0.3)
                cv2.line(fr, (xx, 560), (xx, 660), (200, 60, 60), 8, cv2.LINE_AA)
                cv2.circle(fr, (xx, 560), 10, (220, 220, 210), -1, cv2.LINE_AA)
        text(fr, "THE POLITE BUSINESSMAN IS SUDDENLY", W / 2, 800, "inter", 36, INK, 600,
             ramp(t, 2.6, 0.4), "cm", 0, False)
        text(fr, "THE MOST DANGEROUS MAN ABOARD", W / 2, 860, "bebas", 64, GREEN, 400, ramp(t, 3.0, 0.4), "cm", 3, False)
    return papercut(draw)

def c_demands(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 200000, "$", "", "DOLLARS IN TWENTY-DOLLAR BILLS", "THE RANSOM DEMAND · 24 NOVEMBER 1971",
                x=W / 2, y=380, dur=1.4, col=GREEN, size=200, t1=1.8)
        draw_bill_stack(fr, 660, 520, 600, 22, t, 1.8, n=5)
        for i in range(4):
            draw_parachute(fr, 660 + i * 200, 720, 70, t, 2.6 + i * 0.3)
        text(fr, "FOUR PARACHUTES IN SEATTLE", W / 2, 880, "bebas", 64, INK, 400, ramp(t, 3.4, 0.4), "cm", 3, False)
        text(fr, "AND THE PLANE KEPT IN THE AIR UNTIL EVERYTHING IS READY", W / 2, 960, "inter", 32, (120, 110, 100), 600,
             ramp(t, 4.0, 0.4), "cm", 0, False)
    return papercut(draw)

def c_noteback(ss):
    def draw(fr, t, T):
        text(fr, "HE ASKS FOR HIS NOTE BACK", W / 2, 260, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "EVERY WORD HE WRITES OR SPEAKS", W / 2, 380, "bebas", 72, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        text(fr, "EVIDENCE", W / 2, 560, "bebas", 130, INK, 400, ramp(t, 1.0, 0.4), "cm", 4, False)
        draw_x(fr, W / 2, 560, 360, 110, t, 1.6, 0.9)
        text(fr, "HE WANTS TO LEAVE NO EVIDENCE BEHIND", W / 2, 740, "inter", 40, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
        text(fr, "THE EXACT WORDING OF THE NOTE IS UNKNOWN — HE GOT IT BACK", W / 2, 820, "inter", 30, (120, 110, 100), 600,
             ramp(t, 3.0, 0.4), "cm", 0, False)
    return papercut(draw)

# ================= PART 2 — THE RANSOM =================
def d_p2_circle(fr, cam, t, T):
    pin(fr, cam, SEATTLE, "SEATTLE", t, 0.3, GREEN, 18, -14, 30)
    label(fr, cam, (-122.0, 46.0), "WASHINGTON", t, 0.6, 40, (150, 190, 220), track=6)
    traffic(fr, cam, [[(-123.5, 47.0), (-121.5, 48.0)], [(-121.5, 48.0), (-123.5, 47.0)]], t + 1, n=3, period=9, kind="plane", size=14)
    kinetic(fr, t, voice_words(2, *lw(14), 0.24), y=200, size=100, keys={"circle", "seattle"}, max_w=W * 0.8)

def c_calm(ss):
    def draw(fr, t, T):
        text(fr, "MOST NEVER KNOW", W / 2, 400, "bebas", 150, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE PLANE IS HIJACKED", W / 2, 570, "bebas", 120, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "THE MAN IN THE LAST ROW SITS QUIETLY IN HIS SUNGLASSES AND SMOKES", W / 2, 720, "inter", 32, GREY, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_count(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 10000, "", "", "SEPARATE TWENTY-DOLLAR BILLS", "THE RANSOM · EVERY SERIAL NUMBER RECORDED FIRST",
                x=W / 2, y=360, dur=1.2, col=GREEN, size=190, t1=1.6)
        counter(fr, t, 1.8, 21, "", " POUNDS", "ABOUT THE WEIGHT OF A SMALL SUITCASE FULL OF PAPER", "THE RANSOM",
                x=W / 2, y=360, dur=1.0, col=GREEN, size=190, t1=3.0)
        draw_bill_stack(fr, 760, 560, 400, 22, t, 3.2, n=5)
        text(fr, "TEN THOUSAND BILLS · TWENTY-ONE POUNDS", W / 2, 720, "bebas", 64, INK, 400, ramp(t, 4.2, 0.4), "cm", 3, False)
    return papercut(draw)

def c_serials(ss):
    def draw(fr, t, T):
        text(fr, "NOT IN SEQUENCE", W / 2, 240, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "BUT EVERY ONE BEGINS", W / 2, 360, "bebas", 84, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        text(fr, "WITH THE SAME LETTER", W / 2, 470, "bebas", 84, GREEN, 400, ramp(t, 1.0, 0.4), "cm", 3, False)
        # a bill's serial number, magnified: L + random digits
        for i, s in enumerate(("L 4 8 2 0 1 7 3 6", "L 9 1 5 4 0 2 8 3", "L 2 7 6 3 9 1 5 0")):
            a = ramp(t, 1.6 + i * 0.5, 0.4)
            text(fr, s, W / 2, 600 + i * 70, "inter", 52, INK, 700, a, "cm", 4, False)
        text(fr, "RANDOM NUMBERS, ALL BEGINNING WITH L — SO THE FBI CAN SPOT THEM", W / 2, 860, "inter", 32,
             (120, 110, 100), 600, ramp(t, 3.2, 0.4), "cm", 0, False)
    return papercut(draw)

def c_four(ss):
    def draw(fr, t, T):
        text(fr, "FOUR PARACHUTES", W / 2, 240, "bebas", 120, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        text(fr, "GATHERED IN A HURRY", W / 2, 360, "bebas", 72, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        for i in range(4):
            draw_parachute(fr, 480 + i * 320, 560, 110, t, 1.2 + i * 0.4)
        text(fr, "TWO FROM A MILITARY BASE", 640, 800, "inter", 36, INK, 700, ramp(t, 2.8, 0.4), "cm", 0, False)
        text(fr, "TWO FROM A SKYDIVING SCHOOL", 1280, 800, "inter", 36, INK, 700, ramp(t, 3.2, 0.4), "cm", 0, False)
        text(fr, "HE WANTS CIVILIAN RIGS HE CAN PULL HIMSELF", W / 2, 900, "inter", 34, (120, 110, 100), 600,
             ramp(t, 3.8, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p2_seatac(fr, cam, t, T):
    pin(fr, cam, SEATTLE, "SEA-TAC", t, 0.3, GREEN, 18, -14, 30)
    label(fr, cam, (-122.0, 46.2), "SEATTLE", t, 0.6, 44)
    datecard(fr, t, 1.0, "5:45 P.M.", "THE PLANE LANDS AS DARKNESS FALLS", col=GREEN)
    lower(fr, t, 2.0, "PARKED FAR FROM THE TERMINAL", "WHERE NOBODY CAN GET CLOSE UNSEEN", col=GREEN, size=64)

def c_mucklow(ss):
    def draw(fr, t, T):
        kinetic(fr, t, voice_words(2, *lw(22), ss), y=300, size=100, keys={"carries", "bag"}, max_w=W * 0.85)
        text(fr, "TINA MUCKLOW CARRIES THE MONEY BAG", W / 2, 560, "bebas", 72, GREEN, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "AND THE PARACHUTES, BACK UP THE STAIRS HERSELF", W / 2, 660, "inter", 36, GREY, 600,
             ramp(t, 2.6, 0.4), "cm", 0, False)
        text(fr, "THE MAN COUNTS NOTHING — AND LETS THE PASSENGERS GO", W / 2, 760, "inter", 36, GREY, 600,
             ramp(t, 3.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 60), (SEATTLE[0], SEATTLE[1], 80)), fills=USA)

def c_36(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 36, "", "", "PASSENGERS WALK OFF INTO THE NIGHT", "MOST STILL UNAWARE ANYTHING HAS HAPPENED",
                x=W / 2, y=430, dur=1.2, col=GREEN, size=220, t1=1.6)
        text(fr, "THE MAN KEEPS ONLY FOUR PEOPLE ON BOARD", W / 2, 700, "bebas", 64, WHITE, 400, ramp(t, 2.2, 0.4), "cm", 3)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_crew(ss):
    def draw(fr, t, T):
        board(fr, t, [("1", "PILOT — WILLIAM SCOTT"), ("1", "FIRST OFFICER — BOB RATACZAK"),
                      ("1", "FLIGHT ENGINEER — H. E. ANDERSON"), ("1", "FLIGHT ATTENDANT — TINA MUCKLOW")],
              "FOUR PEOPLE STAY ABOARD", "THE CREW WHO STAYED · 24 NOVEMBER 1971", col=GREEN)
        text(fr, "HE ORDERS MEALS FOR THE CREW — POLITE, EVEN WHILE HOLDING A PLANE HOSTAGE", W / 2, 900, "inter", 32,
             GREY, 600, ramp(t, 2.0, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def d_p2_route(fr, cam, t, T):
    route(fr, cam, [SEATTLE, RENO, MEXICO_CITY], t, 0.3, 2.2, "plane", GREEN, 20, 0.12)
    pin(fr, cam, SEATTLE, "SEATTLE", t, 0.2, STORM, 18, -14, 28)
    pin(fr, cam, RENO, "RENO · FUEL STOP", t, 1.4, GREEN, 18, -14, 28)
    pin(fr, cam, MEXICO_CITY, "MEXICO CITY", t, 2.2, GREEN, 18, -14, 28)
    label(fr, cam, (-112.0, 30.0), "A LONG WAY SOUTH", t, 1.0, 36, CREAM)

# ================= PART 3 — THE JUMP =================
def d_p3_low(fr, cam, t, T):
    route(fr, cam, [SEATTLE, JUMP, RENO], t, 0.3, 2.0, "plane", GREEN, 20, 0.10)
    pin(fr, cam, SEATTLE, "SEATTLE", t, 0.2, STORM, 18, -14, 28)
    pin(fr, cam, JUMP, "SOUTHWEST WASHINGTON", t, 1.2, GREEN, 18, -14, 28)
    pin(fr, cam, RENO, "RENO", t, 1.8, GREEN, 18, -14, 28)
    label(fr, cam, (-121.0, 43.0), "LOW AND SLOW", t, 0.8, 40, CREAM)
    lower(fr, t, 2.2, "A MAN ABOUT TO JUMP WANTS TIME TO THINK", "AND AIR HE CAN BREATHE", col=GREEN, size=60)

def c_limits(ss):
    def draw(fr, t, T):
        text(fr, "HIS RULES FOR THE FLIGHT", W / 2, 220, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        counter(fr, t, 0.6, 10000, "", " FEET", "NO HIGHER THAN TEN THOUSAND FEET", "THE JUMP RULES · 24 NOVEMBER 1971",
                x=W / 2, y=400, dur=1.0, col=GREEN, size=150, t1=1.8)
        counter(fr, t, 2.0, 200, "", " KNOTS", "NO FASTER THAN TWO HUNDRED KNOTS", "THE JUMP RULES · 24 NOVEMBER 1971",
                x=W / 2, y=400, dur=1.0, col=GREEN, size=150, t1=3.2)
        counter(fr, t, 3.4, 15, "", " DEGREES", "FLAPS AT FIFTEEN DEGREES · GEAR DOWN", "THE JUMP RULES · 24 NOVEMBER 1971",
                x=W / 2, y=400, dur=1.0, col=GREEN, size=150, t1=4.6)
        text(fr, "CABIN UNPRESSURIZED · REAR STAIRS LOWERED IN FLIGHT", W / 2, 620, "bebas", 56, INK, 400,
             ramp(t, 4.8, 0.4), "cm", 3, False)
        text(fr, "CREW KEPT IN THE COCKPIT WITH THE DOOR CLOSED", W / 2, 700, "inter", 34, (120, 110, 100), 600,
             ramp(t, 5.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_stairs(ss):
    def draw(fr, t, T):
        text(fr, "THE REAR STAIRS", W / 2, 240, "bebas", 120, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_stairs(fr, 560, 420, 800, 260, t, 0.8)
        text(fr, "LOWERED IN FLIGHT", W / 2, 780, "bebas", 84, GREEN, 400, ramp(t, 1.8, 0.4), "cm", 3, False)
        text(fr, "THE CABIN MUST NOT BE PRESSURIZED", W / 2, 880, "inter", 36, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_argue(ss):
    def draw(fr, t, T):
        kinetic(fr, t, voice_words(3, *lw(29), ss), y=300, size=100, keys={"argue", "stairs"}, max_w=W * 0.85)
        text(fr, "THE PLANE CANNOT TAKE OFF", W / 2, 560, "bebas", 84, WHITE, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "WITH THE STAIRS DOWN", W / 2, 660, "bebas", 84, GREEN, 400, ramp(t, 2.6, 0.4), "cm", 3)
        text(fr, "THE MAN GIVES WAY ON THAT POINT — ON EVERYTHING ELSE, HE DOES NOT MOVE", W / 2, 790, "inter", 32,
             GREY, 600, ramp(t, 3.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 60), (SEATTLE[0], SEATTLE[1], 80)), fills=USA)

def d_p3_takeoff(fr, cam, t, T):
    route(fr, cam, [SEATTLE, JUMP, RENO], t, 0.3, 2.0, "plane", GREEN, 20, 0.10)
    pin(fr, cam, SEATTLE, "SEATTLE", t, 0.2, STORM, 18, -14, 28)
    pin(fr, cam, RENO, "RENO", t, 1.6, GREEN, 18, -14, 28)
    datecard(fr, t, 1.0, "ABOUT 7:40 P.M.", "THE PLANE LIFTS OFF AGAIN", col=GREEN)
    lower(fr, t, 2.2, "ONLY FIVE PEOPLE ON BOARD", "AND TWO HUNDRED THOUSAND DOLLARS IN A CANVAS BAG", col=GREEN, size=60)

def c_cords(ss):
    def draw(fr, t, T):
        text(fr, "ALONE IN THE CABIN NOW", W / 2, 240, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # cords being cut: lines that shorten one by one
        for i in range(5):
            p = clamp((t - (0.8 + i * 0.5)) / 0.6)
            x0 = 480 + i * 200
            if p > 0:
                cv2.line(fr, (x0, 420), (x0, int(420 + 220 * (1 - p * 0.5))), INK, 6, cv2.LINE_AA)
                if p >= 1:
                    cv2.line(fr, (x0 - 24, 660), (x0 + 24, 660), GREEN, 5, cv2.LINE_AA)
        text(fr, "CUTTING CORDS FROM A PARACHUTE HE LEFT BEHIND", W / 2, 760, "bebas", 56, INK, 400,
             ramp(t, 2.6, 0.4), "cm", 3, False)
        text(fr, "NOBODY KNOWS HOW HE TIES THE MONEY BAG TO HIS BODY", W / 2, 840, "inter", 34, (120, 110, 100), 600,
             ramp(t, 3.2, 0.4), "cm", 0, False)
    return papercut(draw)

def c_dressed(ss):
    def draw(fr, t, T):
        text(fr, "DRESSED TO JUMP", W / 2, 220, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # head-to-toe list, appearing down the body
        items = [("A PARACHUTE ON HIS BACK", 0.6), ("A SECOND PACK ON HIS FRONT", 1.2),
                 ("UNDER THE STRAPS: HIS SUIT, HIS TIE", 1.8), ("AND HIS ORDINARY LEATHER SHOES", 2.4)]
        for i, (s, t0) in enumerate(items):
            text(fr, s, W / 2, 360 + i * 90, "bebas" if i < 2 else "inter", 56 if i < 2 else 40, INK, 400 if i < 2 else 600,
                 ramp(t, t0, 0.4), "cm", 3 if i < 2 else 0, False)
        text(fr, "IN LOAFERS, IN A SUIT, WITH A PARACHUTE HE CANNOT STEER", W / 2, 780, "bebas", 52, GREEN, 400,
             ramp(t, 3.2, 0.4), "cm", 3, False)
        text(fr, "AND THE AIR OUTSIDE CLOSE TO FREEZING", W / 2, 860, "inter", 36, INK, 600,
             ramp(t, 3.8, 0.4), "cm", 0, False)
    return papercut(draw)

def c_wind(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 200, "MORE THAN ", " MILES AN HOUR", "THE WIND OUTSIDE THE PLANE",
                "THE STORM OVER SOUTHWEST WASHINGTON", x=W / 2, y=430, dur=1.2, col=GREEN, size=200, t1=1.6)
        text(fr, "THE FOREST BELOW IS THICK AND DARK AND ENDLESS", W / 2, 700, "bebas", 56, WHITE, 400,
             ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "THERE IS NOWHERE SOFT TO LAND", W / 2, 790, "inter", 36, GREY, 600, ramp(t, 2.6, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((JUMP[0], JUMP[1], 60), (JUMP[0], JUMP[1], 90)), fills=USA)

def d_p3_forest(fr, cam, t, T):
    pin(fr, cam, JUMP, "SOUTHWEST WASHINGTON", t, 0.3, GREEN, 18, -14, 30)
    label(fr, cam, (-122.0, 45.2), "THE FOREST BELOW", t, 0.8, 40, (150, 190, 220), track=6)
    kinetic(fr, t, voice_words(3, *lw(36), 67.125), y=200, size=100, keys={"wind", "forest"}, max_w=W * 0.8)

def c_drop(ss):
    def draw(fr, t, T):
        # a warning light, flashing
        ph = 0.5 + 0.5 * np.sin(t * 6.0)
        cv2.circle(fr, (W // 2, 380), 46, GREEN, -1, cv2.LINE_AA)
        cv2.circle(fr, (W // 2, 380), int(46 + 22 * ph), GREEN, 4, cv2.LINE_AA)
        text(fr, "THE PRESSURE DROPS", W / 2, 520, "bebas", 110, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 3)
        text(fr, "A WARNING LIGHT COMES ON", W / 2, 640, "bebas", 72, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "THE TAIL LIFTS AS THE STAIRS FALL OPEN", W / 2, 760, "inter", 36, GREY, 600, ramp(t, 1.4, 0.4), "cm", 0, False)
        datecard(fr, t, 2.0, "ABOUT A QUARTER PAST EIGHT", "24 NOVEMBER 1971", col=GREEN, x=110, y=900)
    return cardscene(draw, bgcam=((JUMP[0], JUMP[1], 90), (JUMP[0], JUMP[1], 120)), fills=USA)

# ================= PART 4 — THE EMPTY PLANE =================
def c_gone(ss):
    def draw(fr, t, T):
        text(fr, "THAT IS THE MOMENT HE GOES", W / 2, 400, "bebas", 120, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "AND NOBODY SEES HIM GO", W / 2, 560, "bebas", 110, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "THE CREW LOCKED IN THE COCKPIT — THE CABIN BEHIND THEM EMPTY", W / 2, 700, "inter", 34, GREY, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((JUMP[0], JUMP[1], 90), (JUMP[0], JUMP[1], 120)), fills=USA)

def d_p4_reno(fr, cam, t, T):
    route(fr, cam, [JUMP, RENO], t, 0.3, 1.8, "plane", GREEN, 20, 0.10)
    pin(fr, cam, JUMP, "THE JUMP", t, 0.2, GREEN, 18, -14, 28)
    pin(fr, cam, RENO, "RENO, NEVADA", t, 1.4, GREEN, 18, -14, 28)
    datecard(fr, t, 1.0, "ABOUT 10:15 P.M.", "THE PLANE LANDS IN RENO", col=GREEN)
    lower(fr, t, 2.2, "THE FBI OPENS THE DOOR ON AN EMPTY CABIN", "AND A MYSTERY", col=GREEN, size=60)

def c_leftbehind(ss):
    def draw(fr, t, T):
        text(fr, "LEFT BEHIND", W / 2, 220, "bebas", 120, INK, 400, ramp(t, 0.2, 0.4), "cm", 4, False)
        draw_tie(fr, 620, 520, t, 0.6, scale=0.9)
        text(fr, "HIS BLACK CLIP-ON TIE", 620, 760, "inter", 32, INK, 700, ramp(t, 1.2, 0.4), "cm", 0, False)
        text(fr, "AND PEARL TIE PIN", 620, 810, "inter", 32, INK, 700, ramp(t, 1.5, 0.4), "cm", 0, False)
        for i in range(8):
            a = ramp(t, 1.8 + i * 0.12, 0.3)
            cv2.circle(fr, (1150 + (i % 4) * 70, 480 + (i // 4) * 70), 12, (220, 220, 210), -1, cv2.LINE_AA)
            cv2.circle(fr, (1150 + (i % 4) * 70, 480 + (i // 4) * 70), 12, INK, 2, cv2.LINE_AA)
        text(fr, "EIGHT CIGARETTE BUTTS", 1300, 760, "inter", 32, INK, 700, ramp(t, 2.8, 0.4), "cm", 0, False)
        text(fr, "AND TWO PARACHUTES HE DID NOT TAKE", W / 2, 920, "bebas", 56, INK, 400, ramp(t, 3.4, 0.4), "cm", 3, False)
    return papercut(draw)

def c_sewn_x(ss):
    def draw(fr, t, T):
        text(fr, "ONE PARACHUTE HE TOOK", W / 2, 240, "bebas", 84, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "WAS A TRAINING RESERVE", W / 2, 350, "bebas", 84, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        text(fr, "SEWN SHUT", W / 2, 470, "bebas", 110, GREEN, 400, ramp(t, 1.0, 0.4), "cm", 3, False)
        # the stitching: a line of X stitches
        for i in range(7):
            a = ramp(t, 1.6 + i * 0.15, 0.3)
            x = 660 + i * 120
            cv2.line(fr, (x, 600), (x + 40, 640), INK, 4, cv2.LINE_AA)
            cv2.line(fr, (x + 40, 600), (x, 640), INK, 4, cv2.LINE_AA)
        text(fr, "HE WAS AN EXPERT", W / 2, 740, "bebas", 72, INK, 400, ramp(t, 2.8, 0.4), "cm", 3, False)
        draw_x(fr, W / 2, 740, 380, 60, t, 3.4, 0.9)
        text(fr, "HE NEVER NOTICED THE STITCHING — THE FIRST CLUE HE MAY NOT HAVE BEEN ONE", W / 2, 860, "inter", 32,
             INK, 600, ramp(t, 4.2, 0.4), "cm", 0, False)
    return papercut(draw)

def c_norjak(ss):
    def draw(fr, t, T):
        text(fr, "NORJAK", W / 2, 420, "bebas", 220, GREEN, 400, ramp(t, 0.2, 0.4), "cm", 6)
        text(fr, "FOR NORTHWEST HIJACKING", W / 2, 600, "bebas", 72, WHITE, 400, ramp(t, 0.7, 0.4), "cm", 3)
        counter(fr, t, 1.4, 45, "", " YEARS", "THE NAME STAYS ON THE FILE", "FBI CASE NORJAK",
                x=W / 2, y=430, dur=1.2, col=GREEN, size=170, t1=2.8)
        text(fr, "THE CASE NAME THE FBI GIVES THE HIJACKING", W / 2, 880, "inter", 34, GREY, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_weeks(ss):
    def draw(fr, t, T):
        text(fr, "WEEKS, THEN MONTHS", W / 2, 400, "bebas", 130, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE FOREST GIVES BACK NOTHING", W / 2, 570, "bebas", 96, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "ALL THE SEARCHERS LEARN IS HOW BIG THE FOREST IS", W / 2, 700, "inter", 36, GREY, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
        text(fr, "AND HOW EASILY A MAN CAN VANISH", W / 2, 770, "inter", 36, GREY, 600, ramp(t, 1.9, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((JUMP[0], JUMP[1], 60), (JUMP[0], JUMP[1], 80)), fills=USA)

# ================= PART 5 — THE SKETCH AND THE TIE =================
def c_tie(ss):
    def draw(fr, t, T):
        text(fr, "THE TIE HE LEFT BEHIND", W / 2, 220, "bebas", 96, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_tie(fr, W / 2, 540, t, 0.6, scale=1.1)
        text(fr, "THE MOST IMPORTANT OBJECT IN THE CASE", W / 2, 790, "bebas", 64, GREEN, 400, ramp(t, 1.6, 0.4), "cm", 3, False)
        text(fr, "A TIE SITS CLOSE TO THE NECK FOR HOURS — AND KEEPS WHAT IT TOUCHES", W / 2, 870, "inter", 32,
             (120, 110, 100), 600, ramp(t, 2.2, 0.4), "cm", 0, False)
        text(fr, "NO PHOTO OF THE TIE SURVIVES UNDER A FREE LICENCE — IT IS DRAWN, NOT SHOWN", W / 2, 950, "inter", 28,
             (120, 110, 100), 600, ramp(t, 2.8, 0.4), "cm", 0, False)
    return papercut(draw)

def c_dna(ss):
    def draw(fr, t, T):
        text(fr, "A PARTIAL DNA PROFILE", W / 2, 240, "bebas", 100, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # DNA bands: rows of short bars, lighting up one by one
        for r in range(4):
            for c in range(9):
                a = ramp(t, 0.8 + (r * 9 + c) * 0.06, 0.3)
                if a <= 0.01: continue
                x = 560 + c * 90; y = 420 + r * 70
                cv2.rectangle(fr, (x, y), (x + 56, y + 34), tuple(int(v) for v in STORM), -1, cv2.LINE_AA)
        text(fr, "LIFTED FROM THAT TIE, YEARS LATER", W / 2, 760, "inter", 36, INK, 600, ramp(t, 3.0, 0.4), "cm", 0, False)
        text(fr, "TESTED AGAINST SUSPECT AFTER SUSPECT — IT MATCHES NO ONE", W / 2, 830, "bebas", 52, GREEN, 400,
             ramp(t, 3.6, 0.4), "cm", 3, False)
    return papercut(draw)

def c_titanium_x(ss):
    def draw(fr, t, T):
        text(fr, "TINY TRACES OF RARE METALS", W / 2, 240, "bebas", 88, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "INCLUDING TITANIUM", W / 2, 350, "bebas", 88, GREEN, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        # metal dust sparkling under the microscope
        for i, (x, y) in enumerate([(700, 520), (850, 580), (1000, 500), (1150, 570), (1300, 520)]):
            a = ramp(t, 1.2 + i * 0.25, 0.3)
            cv2.circle(fr, (x, y), 12, tuple(int(v) for v in STORM), -1, cv2.LINE_AA)
        text(fr, "HE WORKED IN AEROSPACE", W / 2, 700, "bebas", 72, INK, 400, ramp(t, 2.4, 0.4), "cm", 3, False)
        draw_x(fr, W / 2, 700, 420, 60, t, 3.0, 0.9)
        text(fr, "SOME INVESTIGATORS ARGUE THE DUST POINTS THAT WAY", W / 2, 820, "inter", 34, INK, 600,
             ramp(t, 3.8, 0.4), "cm", 0, False)
        text(fr, "OTHERS ARE NOT CONVINCED — THE CLAIM IS DISPUTED, NOT SETTLED", W / 2, 880, "inter", 32,
             (120, 110, 100), 600, ramp(t, 4.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_notconvinced(ss):
    def draw(fr, t, T):
        text(fr, "OTHERS ARE NOT CONVINCED", W / 2, 400, "bebas", 120, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE METALS BECOME ONE MORE ARGUMENT", W / 2, 570, "bebas", 72, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "IN A CASE WHERE EVERY CLUE CAN BE READ TWO WAYS", W / 2, 680, "inter", 36, GREY, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_800(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 800, "MORE THAN ", "", "SUSPECTS IN THE FIRST FIVE YEARS", "FBI CASE NORJAK",
                x=W / 2, y=430, dur=1.2, col=GREEN, size=220, t1=1.6)
        text(fr, "ALMOST EVERY ONE CLEARED", W / 2, 700, "bebas", 72, WHITE, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "BY FINGERPRINTS, DNA, OR A SOLID ALIBI", W / 2, 790, "inter", 36, GREY, 600, ramp(t, 2.6, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_belief(ss):
    def draw(fr, t, T):
        text(fr, "IN THE END THE BUREAU SAYS", W / 2, 300, "bebas", 84, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 3)
        text(fr, "IT BELIEVES", W / 2, 420, "bebas", 130, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "THE MAN DID NOT SURVIVE", W / 2, 570, "bebas", 100, WHITE, 400, ramp(t, 1.2, 0.4), "cm", 3)
        text(fr, "THE BUREAU'S BELIEF — NOT PROOF. THE STORM, THE COLD, THE FOREST", W / 2, 720, "inter", 32, GREY, 600,
             ramp(t, 2.0, 0.4), "cm", 0, False)
        text(fr, "AND THE SEWN-SHUT PARACHUTE WERE AGAINST HIM", W / 2, 780, "inter", 32, GREY, 600,
             ramp(t, 2.5, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((JUMP[0], JUMP[1], 60), (JUMP[0], JUMP[1], 80)), fills=USA)

def c_noproof(ss):
    def draw(fr, t, T):
        text(fr, "BUT BELIEF IS NOT PROOF", W / 2, 240, "bebas", 100, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        for i, s in enumerate(("NO BODY IS FOUND", "NO PARACHUTE IS FOUND", "NO MONEY IS SPENT")):
            x = 360 + i * 560
            a = ramp(t, 0.8 + i * 0.6, 0.4)
            cv2.rectangle(fr, (x, 420), (x + 480, 620), (250, 246, 236), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (x, 420), (x + 480, 620), INK, 4, cv2.LINE_AA)
            text(fr, "EMPTY", x + 240, 480, "bebas", 64, GREEN, 400, a, "cm", 3, False)
            text(fr, s, x + 240, 570, "inter", 26, INK, 700, a, "cm", 0, False)
        text(fr, "WHICH LEAVES THE DOOR OPEN JUST WIDE ENOUGH FOR A LEGEND", W / 2, 740, "inter", 36, INK, 600,
             ramp(t, 3.0, 0.4), "cm", 0, False)
    return papercut(draw)

def c_seven(ss):
    def draw(fr, t, T):
        datecard(fr, t, 0.2, "1978", "SEVEN YEARS AFTER THE JUMP", col=GREEN)
        text(fr, "SEVEN YEARS PASS", W / 2, 420, "bebas", 130, WHITE, 400, ramp(t, 0.6, 0.4), "cm", 4)
        text(fr, "WITH NO NEW CLUE", W / 2, 570, "bebas", 84, GREEN, 400, ramp(t, 1.1, 0.4), "cm", 3)
        text(fr, "THEN A HUNTER NEAR CASTLE ROCK FINDS A SMALL PLASTIC SIGN", W / 2, 700, "inter", 34, GREY, 600,
             ramp(t, 1.8, 0.4), "cm", 0, False)
        text(fr, "BESIDE A LOGGING ROAD", W / 2, 770, "inter", 34, GREY, 600, ramp(t, 2.3, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((CASTLE_ROCK[0], CASTLE_ROCK[1], 60), (CASTLE_ROCK[0], CASTLE_ROCK[1], 90)), fills=USA)

def c_placard(ss):
    def draw(fr, t, T):
        text(fr, "A PLACARD FROM THE REAR STAIRS", W / 2, 240, "bebas", 88, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # the small plastic sign: rectangle + instruction lines
        cv2.rectangle(fr, (660, 400), (1260, 640), (250, 246, 236), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (660, 400), (1260, 640), INK, 4, cv2.LINE_AA)
        for i, ly in enumerate((470, 520, 570)):
            cv2.line(fr, (700, ly), (1220, ly), (120, 110, 100), 4, cv2.LINE_AA)
        text(fr, "WITH THE INSTRUCTIONS FOR LOWERING THEM", W / 2, 720, "inter", 36, INK, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
        text(fr, "THE PLANE HE JUMPED FROM IS MISSING THAT VERY PLACARD", W / 2, 800, "bebas", 52, GREEN, 400,
             ramp(t, 2.0, 0.4), "cm", 3, False)
        text(fr, "NO PHOTO OF THE RECOVERED PLACARD SURVIVES UNDER A FREE LICENCE — IT IS DRAWN", W / 2, 900, "inter", 28,
             (120, 110, 100), 600, ramp(t, 2.6, 0.4), "cm", 0, False)
    return papercut(draw)

def d_p5_castle(fr, cam, t, T):
    pin(fr, cam, CASTLE_ROCK, "CASTLE ROCK", t, 0.3, GREEN, 18, -14, 30)
    pin(fr, cam, JUMP, "THE JUMP", t, 0.9, STORM, 18, -14, 28)
    label(fr, cam, (-122.0, 46.6), "WASHINGTON", t, 0.6, 40, (150, 190, 220), track=6)
    lower(fr, t, 1.6, "THE FIRST THING FROM THAT NIGHT", "FOUND OUTSIDE THE PLANE", col=GREEN, size=60)

# ================= PART 6 — THE MONEY IN THE SAND =================
def c_sand(ss):
    def draw(fr, t, T):
        text(fr, "SMOOTHING THE SAND", W / 2, 240, "bebas", 100, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # an adult hand raking the sand — NO child is ever depicted
        p = eout((t - 0.8) / 1.4)
        x2 = int(560 + 800 * p)
        cv2.line(fr, (560, 520), (x2, 520), INK, 8, cv2.LINE_AA)
        for i in range(6):
            xx = 600 + i * 130
            if x2 > xx:
                cv2.line(fr, (xx, 520), (xx + 40, 580), (150, 140, 125), 4, cv2.LINE_AA)
        text(fr, "A HAND STRIKES SOMETHING SOFT AND STRANGE", W / 2, 680, "bebas", 56, INK, 400,
             ramp(t, 2.4, 0.4), "cm", 3, False)
        text(fr, "JUST UNDER THE SURFACE", W / 2, 760, "bebas", 56, GREEN, 400, ramp(t, 2.9, 0.4), "cm", 3, False)
        text(fr, "THE FIND IS STAGED WITH ADULT HANDS ONLY — NO CHILD IS DEPICTED", W / 2, 880, "inter", 28,
             (120, 110, 100), 600, ramp(t, 3.6, 0.4), "cm", 0, False)
    return papercut(draw)

def c_packets(ss):
    def draw(fr, t, T):
        datecard(fr, t, 0.2, "FEBRUARY 1980", "A COLD SUNDAY · TENA BAR, COLUMBIA RIVER", col=GREEN, x=110, y=180)
        text(fr, "THREE PACKETS OF TWENTY-DOLLAR BILLS", W / 2, 330, "bebas", 72, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        # three rotting packets: browned, frayed bundles — drawn, never a clean-bills photo
        for i in range(3):
            a = ramp(t, 1.2 + i * 0.5, 0.4)
            x = 560 + i * 320
            cv2.rectangle(fr, (x, 480), (x + 260, 640), (120, 105, 70), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (x, 480), (x + 260, 640), INK, 4, cv2.LINE_AA)
            cv2.line(fr, (x + 130, 480), (x + 130, 640), (60, 50, 35), 8, cv2.LINE_AA)
            cv2.line(fr, (x + 20, 560), (x + 240, 560), (90, 80, 55), 3, cv2.LINE_AA)
        text(fr, "STILL HELD BY RUBBER BANDS", W / 2, 730, "bebas", 56, INK, 400, ramp(t, 2.8, 0.4), "cm", 3, False)
        text(fr, "ROTTING AND FALLING APART AFTER YEARS IN THE WET SAND", W / 2, 810, "inter", 34, INK, 600,
             ramp(t, 3.4, 0.4), "cm", 0, False)
        text(fr, "NO PHOTO OF THE ROTTING BILLS EXISTS UNDER A FREE LICENCE — THEY ARE DRAWN", W / 2, 890, "inter", 28,
             (120, 110, 100), 600, ramp(t, 4.0, 0.4), "cm", 0, False)
    return papercut(draw)

def c_290(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 290, "", " BILLS", "TWO BUNDLES OF ONE HUNDRED AND ONE OF NINETY", "THE TENA BAR FIND · FEBRUARY 1980",
                x=W / 2, y=380, dur=1.2, col=GREEN, size=200, t1=1.6)
        counter(fr, t, 1.8, 5800, "$", "", "FIVE THOUSAND EIGHT HUNDRED DOLLARS IN ALL", "THE TENA BAR FIND",
                x=W / 2, y=380, dur=1.2, col=GREEN, size=200, t1=3.0)
        text(fr, "100 + 100 + 90", W / 2, 620, "bebas", 84, INK, 400, ramp(t, 3.4, 0.4), "cm", 3, False)
    return cardscene(draw, bgcam=((TENA_BAR[0], TENA_BAR[1], 60), (TENA_BAR[0], TENA_BAR[1], 90)), fills=USA)

def c_match(ss):
    def draw(fr, t, T):
        text(fr, "THE SERIAL NUMBERS MATCH", W / 2, 240, "bebas", 100, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        for i, s in enumerate(("L 4 8 2 0 1 7 3 6", "L 9 1 5 4 0 2 8 3", "L 2 7 6 3 9 1 5 0")):
            a = ramp(t, 0.8 + i * 0.5, 0.4)
            text(fr, s, W / 2 - 120, 420 + i * 80, "inter", 48, INK, 700, a, "cm", 4, False)
            if a > 0.5:
                cv2.line(fr, (1330, 400 + i * 80), (1360, 430 + i * 80), GREEN, 8, cv2.LINE_AA)
                cv2.line(fr, (1360, 430 + i * 80), (1420, 380 + i * 80), GREEN, 8, cv2.LINE_AA)
        text(fr, "THE BILLS ARE IN THE SAME ORDER AS WHEN HANDED TO THE HIJACKER", W / 2, 720, "bebas", 48, INK, 400,
             ramp(t, 2.6, 0.4), "cm", 3, False)
        text(fr, "AND THE NUMBERS MATCH THE LIST THE BANK RECORDED ON THE NIGHT OF THE CRIME", W / 2, 800, "inter", 32,
             (120, 110, 100), 600, ramp(t, 3.2, 0.4), "cm", 0, False)
    return papercut(draw)

def c_580(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 5800, "$", "", "THE ONLY RANSOM MONEY EVER FOUND", "TENA BAR · FEBRUARY 1980",
                x=W / 2, y=380, dur=1.2, col=GREEN, size=200, t1=1.6)
        counter(fr, t, 1.8, 200000, "$", "", "THE RANSOM HE CARRIED", "24 NOVEMBER 1971",
                x=W / 2, y=380, dur=1.2, col=GREEN, size=200, t1=3.0)
        text(fr, "FIVE THOUSAND EIGHT HUNDRED OUT OF TWO HUNDRED THOUSAND", W / 2, 620, "bebas", 56, WHITE, 400,
             ramp(t, 3.4, 0.4), "cm", 3)
        text(fr, "IT RAISES MORE QUESTIONS THAN ANSWERS", W / 2, 710, "inter", 36, GREY, 600, ramp(t, 4.0, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((TENA_BAR[0], TENA_BAR[1], 60), (TENA_BAR[0], TENA_BAR[1], 90)), fills=USA)

def c_how(ss):
    def draw(fr, t, T):
        text(fr, "HOW DID IT GET TO THE RIVERBANK?", W / 2, 220, "bebas", 88, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        for i, s in enumerate(("DID THE MAN BURY IT?", "DID THE RIVER CARRY IT?", "DID IT WASH DOWN FROM UPSTREAM?")):
            x = 360 + i * 560
            a = ramp(t, 0.8 + i * 0.6, 0.4)
            cv2.rectangle(fr, (x, 380), (x + 480, 620), (250, 246, 236), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (x, 380), (x + 480, 620), INK, 4, cv2.LINE_AA)
            text(fr, "POSSIBLE", x + 240, 450, "bebas", 48, GREEN, 400, a, "cm", 3, False)
            text(fr, s, x + 240, 540, "inter", 26, INK, 700, a, "cm", 0, False)
        text(fr, "NOBODY KNOWS — THE RIVER KEEPS ITS SECRET", W / 2, 740, "bebas", 56, INK, 400,
             ramp(t, 3.0, 0.4), "cm", 3, False)
    return papercut(draw)

def c_sandlayers(ss):
    def draw(fr, t, T):
        text(fr, "THE SAND TELLS THAT PLAINLY", W / 2, 220, "bebas", 88, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # cross-section: sand layers with the bills sitting above the dredge clay
        layers = [((200, 180, 130), 400, 60), ((180, 160, 110), 460, 90), ((150, 130, 90), 550, 90), ((110, 95, 75), 640, 110)]
        for col, y, h in layers:
            cv2.rectangle(fr, (360, y), (1560, y + h), tuple(int(c) for c in col), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (360, y), (1560, y + h), INK, 3, cv2.LINE_AA)
        for i in range(3):
            a = ramp(t, 1.0 + i * 0.4, 0.4)
            cv2.rectangle(fr, (700 + i * 200, 500), (860 + i * 200, 540), (120, 105, 70), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (700 + i * 200, 500), (860 + i * 200, 540), INK, 3, cv2.LINE_AA)
        text(fr, "THE BILLS", 1300, 430, "inter", 32, INK, 700, ramp(t, 2.2, 0.4), "cm", 0, False)
        text(fr, "THE DREDGE CLAY", 1300, 700, "inter", 32, INK, 700, ramp(t, 2.6, 0.4), "cm", 0, False)
        text(fr, "THE BILLS ARRIVED YEARS AFTER THE HIJACKING", W / 2, 840, "bebas", 52, GREEN, 400,
             ramp(t, 3.2, 0.4), "cm", 3, False)
    return papercut(draw)

def c_split(ss):
    def draw(fr, t, T):
        text(fr, "SPLIT IN THE END", W / 2, 400, "bebas", 130, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "BETWEEN THE FAMILY AND THE INSURANCE COMPANY", W / 2, 570, "bebas", 64, GREEN, 400,
             ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "THE FBI KEEPS A FEW BILLS AS EVIDENCE", W / 2, 680, "inter", 36, GREY, 600, ramp(t, 1.4, 0.4), "cm", 0, False)
        text(fr, "THE REST OF THE FORTUNE IS STILL OUT THERE", W / 2, 760, "inter", 36, GREY, 600,
             ramp(t, 2.0, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((TENA_BAR[0], TENA_BAR[1], 60), (TENA_BAR[0], TENA_BAR[1], 90)), fills=USA)

def c_auction(ss):
    def draw(fr, t, T):
        text(fr, "COLLECTORS PAY THOUSANDS", W / 2, 400, "bebas", 120, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "FOR A SINGLE ROTTING TWENTY", W / 2, 550, "bebas", 100, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "THE ONLY PIECE OF THE MYSTERY ANYONE CAN HOLD", W / 2, 700, "inter", 36, GREY, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((TENA_BAR[0], TENA_BAR[1], 60), (TENA_BAR[0], TENA_BAR[1], 90)), fills=USA)

# ================= PART 7 — THE SUSPECTS =================
def c_proves(ss):
    def draw(fr, t, T):
        text(fr, "THE FIND PROVES ONE THING", W / 2, 400, "bebas", 120, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE MAN AND HIS MONEY REALLY DID", W / 2, 570, "bebas", 72, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "COME DOWN NEAR THAT RIVER", W / 2, 660, "bebas", 72, GREEN, 400, ramp(t, 1.1, 0.4), "cm", 3)
        text(fr, "THE REST OF THE STORY IS STILL UNWRITTEN", W / 2, 790, "inter", 36, GREY, 600,
             ramp(t, 1.8, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((TENA_BAR[0], TENA_BAR[1], 60), (TENA_BAR[0], TENA_BAR[1], 90)), fills=USA)

def c_little(ss):
    def draw(fr, t, T):
        text(fr, "NINE YEARS ON", W / 2, 400, "bebas", 130, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE ONLY NEW EVIDENCE", W / 2, 570, "bebas", 84, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "IS A HANDFUL OF RUINED BILLS IN A BAG", W / 2, 680, "inter", 36, GREY, 600, ramp(t, 1.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((TENA_BAR[0], TENA_BAR[1], 60), (TENA_BAR[0], TENA_BAR[1], 90)), fills=USA)

def c_3pct(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 3, "LESS THAN ", "%", "OF THE RANSOM CAME BACK",
                "TENA BAR · $5,800 OF $200,000", x=W / 2, y=430, dur=1.2, col=GREEN, size=220, t1=1.6)
        text(fr, "THE OTHER NINETY-SEVEN PERCENT", W / 2, 700, "bebas", 64, WHITE, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "HAS NEVER BEEN SEEN AGAIN BY ANYONE", W / 2, 790, "inter", 36, GREY, 600, ramp(t, 2.6, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((TENA_BAR[0], TENA_BAR[1], 60), (TENA_BAR[0], TENA_BAR[1], 90)), fills=USA)

def c_names(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 1000, "MORE THAN ", "", "NAMES CHECKED IN FORTY-FIVE YEARS", "FBI CASE NORJAK",
                x=W / 2, y=430, dur=1.2, col=GREEN, size=220, t1=1.6)
        text(fr, "WITH NO BODY AND NO MONEY AND NO NAME", W / 2, 700, "bebas", 56, WHITE, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "THE CASE FILLS UP WITH SUSPECTS — AND ALMOST ALL ARE CLEARED", W / 2, 790, "inter", 34, GREY, 600,
             ramp(t, 2.6, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_mccoy(ss):
    def draw(fr, t, T):
        text(fr, "SUSPECT ONE", W / 2, 180, "bebas", 72, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_file_card(fr, 460, 260, 1000, 520, t, 0.4, "RICHARD McCOY",
                       ["YOUNG ARMY VETERAN AND PILOT",
                        "HIJACKED A PLANE THE SAME WAY",
                        "LESS THAN FIVE MONTHS LATER",
                        "DEMANDED A RANSOM, JUMPED FROM THE REAR STAIRS",
                        "CAUGHT · CONVICTED · SENT TO PRISON FOR 45 YEARS"])
        text(fr, "NO PORTRAIT — THE SUSPECTS ARE FILES AND STAMPS ONLY", W / 2, 880, "inter", 30, (120, 110, 100), 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_mccoy_out(ss):
    def draw(fr, t, T):
        draw_file_card(fr, 460, 220, 1000, 560, t, 0.2, "RICHARD McCOY — CLEARED",
                       ["THE FBI RULED HIM OUT",
                        "HE DID NOT MATCH THE DESCRIPTIONS",
                        "HE WAS HOME WITH HIS FAMILY ON THANKSGIVING DAY"],
                       stamp="RULED OUT", stamp_t=1.6)
        text(fr, "HE LATER ESCAPED PRISON AND DIED IN A SHOOTOUT WITH THE POLICE", W / 2, 860, "inter", 34, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
        text(fr, "HIS NAME STILL COMES UP IN EVERY NEW BOOK — EVEN THOUGH THE EVIDENCE CLEARED HIM", W / 2, 930, "inter", 30,
             (120, 110, 100), 600, ramp(t, 3.0, 0.4), "cm", 0, False)
    return papercut(draw)

def c_weber(ss):
    def draw(fr, t, T):
        text(fr, "SUSPECT TWO", W / 2, 180, "bebas", 72, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_file_card(fr, 460, 260, 1000, 520, t, 0.4, "DUANE WEBER",
                       ["TOLD HIS WIFE ON HIS DEATHBED",
                        "THAT HE WAS D. B. COOPER",
                        "THE STORY SPREAD AROUND THE WORLD",
                        "BEFORE ANYONE CHECKED IT"])
        text(fr, "A CLAIM HIS WIFE REPORTED — NOT A PROVEN FACT", W / 2, 880, "inter", 32, (120, 110, 100), 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_weber_clear(ss):
    def draw(fr, t, T):
        draw_file_card(fr, 460, 220, 1000, 560, t, 0.2, "DUANE WEBER — CLEARED",
                       ["HIS WIFE SAID HE HAD NIGHTMARES",
                        "ABOUT JUMPING FROM A PLANE",
                        "AND KEPT AN OLD TICKET AND A FINGER INJURY",
                        "BUT THE EVIDENCE SAID OTHERWISE"],
                       stamp="CLEARED", stamp_t=1.6)
        text(fr, "THE FBI TESTED HIS DNA AND FINGERPRINTS — BOTH TESTS CLEARED HIM", W / 2, 860, "inter", 34, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
        text(fr, "THE CONFESSION BECAME A STORY WITH NO PROOF", W / 2, 930, "inter", 30, (120, 110, 100), 600,
             ramp(t, 3.0, 0.4), "cm", 0, False)
    return papercut(draw)

# ================= PART 8 — FOUR NAMES, FOUR CLOSED FILES =================
def c_weber_test(ss):
    def draw(fr, t, T):
        text(fr, "DNA AND FINGERPRINTS", W / 2, 260, "bebas", 100, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        text(fr, "TESTED AGAINST THE EVIDENCE", W / 2, 380, "bebas", 72, INK, 400, ramp(t, 0.6, 0.4), "cm", 3, False)
        text(fr, "FROM THE PLANE", W / 2, 470, "bebas", 72, INK, 400, ramp(t, 1.0, 0.4), "cm", 3, False)
        draw_stamp(fr, W / 2, 640, "NO MATCH", t, 1.6, size=84)
        text(fr, "THE CONFESSION BECAME A STORY WITH NO PROOF", W / 2, 820, "inter", 34, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_christiansen(ss):
    def draw(fr, t, T):
        text(fr, "SUSPECT THREE", W / 2, 180, "bebas", 72, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_file_card(fr, 460, 260, 1000, 520, t, 0.4, "KENNETH CHRISTIANSEN",
                       ["A FORMER PARATROOPER",
                        "WHO WORKED FOR THE SAME AIRLINE",
                        "RESEARCHERS ARGUED HIS JOB MADE HIM A PERFECT FIT",
                        "HE KNEW AIRPLANES AND PARACHUTES"])
        text(fr, "NO PORTRAIT — THE SUSPECTS ARE FILES AND STAMPS ONLY", W / 2, 880, "inter", 30, (120, 110, 100), 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_christiansen_out(ss):
    def draw(fr, t, T):
        draw_file_card(fr, 460, 220, 1000, 560, t, 0.2, "KENNETH CHRISTIANSEN — RULED OUT",
                       ["HE WAS QUIET, THE RIGHT AGE",
                        "AND DIED WITHOUT EVER BEING CHARGED",
                        "THE FBI RULED HIM OUT",
                        "ON THE PHYSICAL DESCRIPTION"],
                       stamp="RULED OUT", stamp_t=1.6)
        text(fr, "THE RIGHT SKILLS, THE RIGHT PAST — AND A FACE THAT DOES NOT FIT", W / 2, 880, "inter", 32, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_rackstraw(ss):
    def draw(fr, t, T):
        text(fr, "SUSPECT FOUR", W / 2, 180, "bebas", 72, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        draw_file_card(fr, 460, 260, 1000, 520, t, 0.4, "ROBERT RACKSTRAW",
                       ["A FORMER ARMY PILOT WITH A LONG RECORD",
                        "WRITERS CLAIMED THE CLUES POINTED STRAIGHT AT HIM",
                        "THE FBI INVESTIGATED HIM"])
        text(fr, "NO PORTRAIT — THE SUSPECTS ARE FILES AND STAMPS ONLY", W / 2, 880, "inter", 30, (120, 110, 100), 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_rackstraw_clear(ss):
    def draw(fr, t, T):
        draw_file_card(fr, 460, 220, 1000, 560, t, 0.2, "ROBERT RACKSTRAW — CLEARED",
                       ["THE FBI INVESTIGATED HIM",
                        "AND CLEARED HIM IN 1979",
                        "YET HIS NAME STILL RETURNS",
                        "IN EVERY NEW DOCUMENTARY"],
                       stamp="CLEARED 1979", stamp_t=1.6)
        text(fr, "A CLEARED SUSPECT IS STILL A GOOD STORY", W / 2, 880, "inter", 32, INK, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return papercut(draw)

def c_pattern(ss):
    def draw(fr, t, T):
        text(fr, "EVERY SUSPECT HAS THE SAME SHAPE", W / 2, 220, "bebas", 84, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        for i, (nm, st) in enumerate((("McCOY", "RULED OUT"), ("WEBER", "CLEARED"), ("CHRISTIANSEN", "RULED OUT"), ("RACKSTRAW", "CLEARED"))):
            x = 300 + i * 420
            a = ramp(t, 0.8 + i * 0.5, 0.4)
            cv2.rectangle(fr, (x, 380), (x + 360, 600), (250, 246, 236), -1, cv2.LINE_AA)
            cv2.rectangle(fr, (x, 380), (x + 360, 600), INK, 4, cv2.LINE_AA)
            text(fr, nm, x + 180, 450, "bebas", 44, INK, 400, a, "cm", 3, False)
            text(fr, st, x + 180, 530, "bebas", 40, GREEN, 400, ramp(t, 1.4 + i * 0.5, 0.4), "cm", 3, False)
        text(fr, "THE RIGHT SKILLS AND THE RIGHT PAST —", W / 2, 720, "bebas", 56, INK, 400, ramp(t, 3.0, 0.4), "cm", 3, False)
        text(fr, "AND EVERY ONE BREAKS ON THE SAME ROCKS: A FACE THAT DOES NOT FIT, OR A TEST THAT SAYS NO",
             W / 2, 800, "inter", 32, INK, 600, ramp(t, 3.6, 0.4), "cm", 0, False)
    return papercut(draw)

def c_volumes(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 60, "MORE THAN ", " VOLUMES", "THE FILES GROW — THE TIPS KEEP COMING",
                "FBI CASE NORJAK", x=W / 2, y=380, dur=1.2, col=GREEN, size=190, t1=1.6)
        for i in range(8):
            a = ramp(t, 1.6 + i * 0.25, 0.3)
            bar(fr, 560 + i * 100, 560, 72, 150, GREEN, a * 0.9)
        text(fr, "NOT ONE TIP EVER PRODUCES A NAME THE EVIDENCE CAN HOLD ONTO", W / 2, 800, "bebas", 48, INK, 400,
             ramp(t, 3.6, 0.4), "cm", 3, False)
    return papercut(draw)

def c_mirror(ss):
    def draw(fr, t, T):
        text(fr, "THE SUSPECTS ARE A MIRROR", W / 2, 400, "bebas", 120, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "OF THE MYSTERY", W / 2, 550, "bebas", 120, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "EACH TELLS US MORE ABOUT WHAT PEOPLE WANT COOPER TO BE", W / 2, 700, "inter", 34, GREY, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
        text(fr, "THAN ABOUT WHO HE WAS", W / 2, 770, "inter", 34, GREY, 600, ramp(t, 1.9, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_legacy(ss):
    def draw(fr, t, T):
        kinetic(fr, t, voice_words(8, *lw(91), ss), y=300, size=100, keys={"legacy", "money"}, max_w=W * 0.85)
        text(fr, "NOT THE MONEY — IT WAS NEVER SPENT", W / 2, 560, "bebas", 64, GREEN, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "NOT THE MAN — HE WAS NEVER FOUND", W / 2, 650, "bebas", 64, WHITE, 400, ramp(t, 2.6, 0.4), "cm", 3)
        text(fr, "IT IS A SMALL PIECE OF METAL", W / 2, 760, "inter", 36, GREY, 600, ramp(t, 3.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_copycats(ss):
    def draw(fr, t, T):
        counter(fr, t, 0.2, 5, "", "", "MEN COPIED HIM IN SEVEN MONTHS", "AFTER THE JUMP · 1971–1972",
                x=W / 2, y=430, dur=1.2, col=GREEN, size=220, t1=1.6)
        text(fr, "EVERY ONE WAS CAUGHT", W / 2, 700, "bebas", 72, WHITE, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "BUT THE COPYCATS PROVED THE DOOR COULD BE OPENED AGAIN", W / 2, 790, "inter", 34, GREY, 600,
             ramp(t, 2.6, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

# ================= PART 9 — THE VANE AND THE VERDICT =================
def c_rule(ss):
    def draw(fr, t, T):
        datecard(fr, t, 0.2, "24 NOVEMBER 1972", "EXACTLY ONE YEAR AFTER THE JUMP", col=GREEN)
        text(fr, "THE REAR STAIRS OF A JET", W / 2, 420, "bebas", 110, WHITE, 400, ramp(t, 0.6, 0.4), "cm", 3)
        text(fr, "MUST NEVER OPEN IN FLIGHT", W / 2, 550, "bebas", 110, GREEN, 400, ramp(t, 1.1, 0.4), "cm", 3)
        text(fr, "THE AVIATION AUTHORITY RULES — AND THE WHOLE INDUSTRY OBEYS", W / 2, 700, "inter", 34, GREY, 600,
             ramp(t, 1.8, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_name(ss):
    def draw(fr, t, T):
        text(fr, "ONE MAN WHO WAS NEVER CAUGHT", W / 2, 400, "bebas", 96, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 3)
        text(fr, "CHANGED EVERY AIRPLANE", W / 2, 530, "bebas", 96, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 3)
        text(fr, "WITH REAR STAIRS", W / 2, 640, "bebas", 96, WHITE, 400, ramp(t, 1.2, 0.4), "cm", 3)
        text(fr, "HIS NAME IS NOW BOLTED ONTO THE AIRCRAFT HE ESCAPED IN", W / 2, 780, "inter", 34, GREY, 600,
             ramp(t, 1.9, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_2016(ss):
    def draw(fr, t, T):
        datecard(fr, t, 0.2, "8 JULY 2016", "FORTY-FIVE YEARS AFTER THE JUMP", col=GREEN)
        text(fr, "THE FBI SUSPENDS ITS", W / 2, 420, "bebas", 100, WHITE, 400, ramp(t, 0.6, 0.4), "cm", 3)
        text(fr, "ACTIVE INVESTIGATION", W / 2, 540, "bebas", 100, GREEN, 400, ramp(t, 1.1, 0.4), "cm", 3)
        text(fr, "ITS RESOURCES NEEDED ON OTHER CASES — BUT THE FILE IS NOT CLOSED", W / 2, 680, "inter", 32, GREY, 600,
             ramp(t, 1.8, 0.4), "cm", 0, False)
        text(fr, "THE BUREAU STILL ACCEPTS NEW EVIDENCE, ESPECIALLY ANY RANSOM BILLS", W / 2, 750, "inter", 32, GREY, 600,
             ramp(t, 2.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_only(ss):
    def draw(fr, t, T):
        kinetic(fr, t, voice_words(9, *lw(100), ss), y=300, size=100, keys={"only", "unsolved"}, max_w=W * 0.85)
        text(fr, "THE ONLY UNSOLVED AIR PIRACY", W / 2, 560, "bebas", 84, GREEN, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "IN COMMERCIAL AVIATION", W / 2, 660, "bebas", 84, WHITE, 400, ramp(t, 2.6, 0.4), "cm", 3)
        text(fr, "A SINGLE EMPTY SPACE IN A RECORD THAT COVERS EVERY OTHER CASE", W / 2, 790, "inter", 32, GREY, 600,
             ramp(t, 3.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 55)), fills=USA)

def c_objects(ss):
    def draw(fr, t, T):
        text(fr, "WHAT IS LEFT", W / 2, 220, "bebas", 110, INK, 400, ramp(t, 0.2, 0.4), "cm", 3, False)
        # three objects under glass: tie, placard, bills
        draw_tie(fr, 620, 520, t, 0.6, scale=0.7)
        text(fr, "THE TIE", 620, 720, "inter", 30, INK, 700, ramp(t, 1.2, 0.4), "cm", 0, False)
        text(fr, "IN A LABORATORY", 620, 765, "inter", 26, (120, 110, 100), 600, ramp(t, 1.5, 0.4), "cm", 0, False)
        cv2.rectangle(fr, (860, 400), (1100, 600), (250, 246, 236), -1, cv2.LINE_AA)
        cv2.rectangle(fr, (860, 400), (1100, 600), INK, 4, cv2.LINE_AA)
        for i, ly in enumerate((460, 500, 540)):
            cv2.line(fr, (890, ly), (1070, ly), (120, 110, 100), 4, cv2.LINE_AA)
        text(fr, "THE PLACARD", 980, 720, "inter", 30, INK, 700, ramp(t, 1.8, 0.4), "cm", 0, False)
        text(fr, "IN AN EVIDENCE BOX", 980, 765, "inter", 26, (120, 110, 100), 600, ramp(t, 2.1, 0.4), "cm", 0, False)
        draw_bill_stack(fr, 1200, 560, 260, 22, t, 2.4, n=4)
        text(fr, "THE REST OF THE MONEY", 1330, 720, "inter", 30, INK, 700, ramp(t, 2.8, 0.4), "cm", 0, False)
        text(fr, "STILL SOMEWHERE", 1330, 765, "inter", 26, (120, 110, 100), 600, ramp(t, 3.1, 0.4), "cm", 0, False)
        text(fr, "IN A FOREST, A RIVER, OR A STORY NEVER TOLD", W / 2, 880, "bebas", 52, GREEN, 400,
             ramp(t, 3.6, 0.4), "cm", 3, False)
    return papercut(draw)

def c_why(ss):
    def draw(fr, t, T):
        text(fr, "THAT IS WHY", W / 2, 400, "bebas", 130, WHITE, 400, ramp(t, 0.2, 0.4), "cm", 4)
        text(fr, "THE MYSTERY NEVER DIES", W / 2, 560, "bebas", 130, GREEN, 400, ramp(t, 0.7, 0.4), "cm", 4)
        text(fr, "A MAN CAN JUMP FROM A PLANE WITH A FORTUNE AND VANISH", W / 2, 720, "inter", 34, GREY, 600,
             ramp(t, 1.4, 0.4), "cm", 0, False)
        text(fr, "LEAVING BEHIND ONLY THE QUESTION ITSELF", W / 2, 790, "inter", 34, GREY, 600, ramp(t, 1.9, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((JUMP[0], JUMP[1], 60), (JUMP[0], JUMP[1], 90)), fills=USA)

def c_end(ss):
    def draw(fr, t, T):
        kinetic(fr, t, voice_words(9, *lw(104), ss), y=300, size=100, keys={"money", "waiting", "lie"}, max_w=W * 0.85)
        text(fr, "THE MONEY IS STILL WAITING", W / 2, 560, "bebas", 72, GREEN, 400, ramp(t, 2.0, 0.4), "cm", 3)
        text(fr, "THE NAME IS STILL A LIE", W / 2, 650, "bebas", 72, WHITE, 400, ramp(t, 2.6, 0.4), "cm", 3)
        text(fr, "AND THE SKY IS KEEPING THE ONLY SECRET THAT MATTERS", W / 2, 780, "inter", 34, GREY, 600,
             ramp(t, 3.4, 0.4), "cm", 0, False)
    return cardscene(draw, bgcam=((JUMP[0], JUMP[1], 45), (JUMP[0], JUMP[1], 60)), fills=USA)

# ================= PART LISTS =================
CH = dict(c0=(SEATTLE[0], SEATTLE[1], 45), c1=(SEATTLE[0], SEATTLE[1], 50), fills=USA, col=GREEN)

PART1 = [
    (0.00, globescene((-60, 20, 700), (-122.5, 45.5, 2580), USA, draw=g_title)),
    (5.51, mapscene((-122.5, 45.5, 45), (-122.5, 45.5, 70), USA, draw=d_p1_vanish)),
    (9.94, c_date1971(9.94)),
    (13.79, photoscene("i_portland", "PORTLAND, OREGON", "UNITED JETS AT THE GATE · MAY 1973")),
    (18.45, smallphoto("i_ticket", "THE TICKET", "DAN COOPER · PORTLAND TO SEATTLE · FLIGHT 305 · $20.00")),
    (24.05, smallphoto("i_727_northwest", "THE BOEING 727", "NORTHWEST ORIENT 727 · 1970")),
    (29.99, c_desc(29.99)),
    (37.96, photoscene("i_727_flight", "THE JET LIFTS OFF", "A BOEING 727 IN FLIGHT · PHOTOGRAPHED 2020")),
    (44.33, c_note(44.33)),
    (56.81, c_bomb_x(56.81)),
    (61.98, c_case(61.98)),
    (69.23, c_demands(69.23)),
    (76.40, c_noteback(76.40)),
]

PART2 = [
    (-3.0, chapter(2, "THE RANSOM", **CH)),
    (0.24, mapscene((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 70), USA, draw=d_p2_circle)),
    (6.40, c_calm(6.40)),
    (14.03, photoscene("i_money", "TWO HUNDRED THOUSAND DOLLARS", "TWENTY-DOLLAR BILLS — MODERN BILLS SHOWN FOR SCALE")),
    (21.39, c_count(21.39)),
    (27.18, c_serials(27.18)),
    (34.52, c_four(34.52)),
    (42.01, mapscene((SEATTLE[0], SEATTLE[1], 70), (SEATTLE[0], SEATTLE[1], 120), USA, draw=d_p2_seatac)),
    (48.81, smallphoto("i_airstair", "THE REAR STAIRS", "NORTHWEST 727 · AIRSTAIR DOWN · 1975")),
    (55.02, c_mucklow(55.02)),
    (61.48, c_36(61.48)),
    (67.67, c_crew(67.67)),
    (75.64, mapscene((-112, 34, 30), (-112, 34, 35), USA_MEX, draw=d_p2_route)),
]

PART3 = [
    (-3.0, chapter(3, "THE JUMP", **CH)),
    (0.265, mapscene((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 60), USA, draw=d_p3_low)),
    (6.535, c_limits(6.535)),
    (13.165, c_stairs(13.165)),
    (19.225, c_argue(19.225)),
    (26.285, mapscene((SEATTLE[0], SEATTLE[1], 45), (SEATTLE[0], SEATTLE[1], 60), USA, draw=d_p3_takeoff)),
    (32.725, photoscene("i_night", "A BLACK SKY FULL OF RAIN", "NIGHT FOREST SKY — GENERIC ATMOSPHERE · WEST VIRGINIA")),
    (39.445, c_cords(39.445)),
    (46.285, photoscene("i_parachute_exit", "THE LAST PERSON TO SEE HIM", "SKYDIVER AT AN AIRCRAFT DOOR · 2024, ILLUSTRATIVE ONLY", layout="portrait")),
    (53.955, c_dressed(53.955)),
    (60.735, c_wind(60.735)),
    (67.125, mapscene((JUMP[0], JUMP[1], 60), (JUMP[0], JUMP[1], 90), USA, draw=d_p3_forest)),
    (74.085, c_drop(74.085)),
]

PART4 = [
    (-3.0, chapter(4, "THE EMPTY PLANE", **CH)),
    (0.275, c_gone(0.275)),
    (6.165, smallphoto("i_airstair", "THE REAR STAIRS LOOK DOWN", "NORTHWEST 727 · AIRSTAIR DOWN · 1975")),
    (12.875, photoscene("i_canopy", "THE PARACHUTE OPENS — OR IT DOES NOT", "SPORT CANOPY AT SUNSET · 2024, ILLUSTRATIVE ONLY", layout="portrait")),
    (19.335, mapscene((JUMP[0], JUMP[1], 60), (RENO[0], RENO[1], 45), USA, draw=d_p4_reno)),
    (26.425, c_leftbehind(26.425)),
    (33.305, c_sewn_x(33.305)),
    (45.135, c_norjak(45.135)),
    (51.965, forest_pan("i_forest", "THE FOREST IS FULL OF SEARCHERS", "DOUGLAS FIRS · HOH RAIN FOREST, WASHINGTON")),
    (59.565, photoscene("i_fbi_search", "AGENTS SEARCHING", "FBI EVIDENCE TEAM · GENERIC IMAGE — 2002 AMERITHRAX, NOT COOPER")),
    (66.135, c_weeks(66.135)),
    (72.685, smallphoto("i_sketch_a", "THE COMPOSITE SKETCH", "FBI SKETCH A · 28 NOVEMBER 1971")),
]

PART5 = [
    (-3.0, chapter(5, "THE SKETCH AND THE TIE", **CH)),
    (0.23, smallphoto("i_sketch_b", "THE SECOND SKETCH", "FBI SKETCH B · 1973")),
    (7.03, c_tie(7.03)),
    (14.07, c_dna(14.07)),
    (21.33, c_titanium_x(21.33)),
    (29.14, c_notconvinced(29.14)),
    (34.73, c_800(34.73)),
    (42.62, c_belief(42.62)),
    (49.29, c_noproof(49.29)),
    (56.86, c_seven(56.86)),
    (63.10, c_placard(63.10)),
    (70.91, mapscene((CASTLE_ROCK[0], CASTLE_ROCK[1], 60), (CASTLE_ROCK[0], CASTLE_ROCK[1], 90), USA, draw=d_p5_castle)),
]

PART6 = [
    (-3.0, chapter(6, "THE MONEY IN THE SAND", **CH)),
    (0.195, photoscene("i_river", "THE COLUMBIA RIVER", "COLUMBIA RIVER GORGE — THE RIVER, NOT TENA BAR ITSELF")),
    (7.485, c_sand(7.485)),
    (14.245, c_packets(14.245)),
    (21.745, c_290(21.745)),
    (28.065, c_match(28.065)),
    (35.025, c_580(35.025)),
    (42.315, c_how(42.315)),
    (48.645, c_sandlayers(48.645)),
    (54.905, photoscene("i_fbi_search", "THE DIG", "FBI TEAM SEARCHING A BANK · GENERIC IMAGE — 2002 AMERITHRAX, NOT THE TENA BAR DIG")),
    (62.285, c_split(62.285)),
    (69.495, c_auction(69.495)),
]

PART7 = [
    (-3.0, chapter(7, "THE SUSPECTS", **CH)),
    (0.23, c_proves(0.23)),
    (7.02, c_little(7.02)),
    (14.16, photoscene("i_river", "THE RIVERBANK", "TREASURE HUNTERS COME WITH SHOVELS — AND LEAVE WITH WET FEET")),
    (21.29, c_3pct(21.29)),
    (27.66, c_names(27.66)),
    (35.62, c_mccoy(35.62)),
    (49.25, c_mccoy_out(49.25)),
    (62.09, c_weber(62.09)),
    (69.55, c_weber_clear(69.55)),
]

PART8 = [
    (-3.0, chapter(8, "FOUR NAMES, FOUR CLOSED FILES", **CH)),
    (0.245, c_weber_test(0.245)),
    (7.825, c_christiansen(7.825)),
    (15.435, c_christiansen_out(15.435)),
    (22.855, c_rackstraw(22.855)),
    (29.155, c_rackstraw_clear(29.155)),
    (37.405, c_pattern(37.405)),
    (45.505, c_volumes(45.505)),
    (51.865, c_mirror(51.865)),
    (57.835, c_legacy(57.835)),
    (64.525, photoscene("i_vane", "THE COOPER VANE", "THE SPRING-LOADED PADDLE ON A 727 · 2009")),
    (71.835, c_copycats(71.835)),
]

PART9 = [
    (-3.0, chapter(9, "THE VANE AND THE VERDICT", **CH)),
    (0.175, c_rule(0.175)),
    (5.825, photoscene("i_vane", "NO MOTOR, NO SWITCH, NO ELECTRICITY", "THE COOPER VANE · 2009")),
    (20.575, c_name(20.575)),
    (27.375, c_2016(27.375)),
    (42.685, c_only(42.685)),
    (50.805, c_objects(50.805)),
    (59.755, c_why(59.755)),
    (66.735, photoscene("i_night", "SOMEWHERE OVER SOUTHWEST WASHINGTON", "NIGHT FOREST SKY — GENERIC ATMOSPHERE · WEST VIRGINIA")),
    (73.335, c_end(73.335)),
]

PARTS = {1: PART1, 2: PART2, 3: PART3, 4: PART4, 5: PART5, 6: PART6, 7: PART7, 8: PART8, 9: PART9}
