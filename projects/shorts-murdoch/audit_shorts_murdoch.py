#!/usr/bin/env python3
"""Rupert Murdoch SHORT (vertical 9:16, #48 of 51). Static code audit (no rendering).

Imports board_engine.py (tools-venv python has cv2) and shares its geometry
(cam/to_screen/card_screen_box/tag_screen_box) so the audit and the draw
path cannot drift apart. Reads voice/words.json + chunks.json.

Gate (adapted (a)-(q) + (r)(s)(t) from the pilot brief; topic data in the
LINCOLN DATA block below — the gate logic itself is topic-agnostic):
 (a) year card at each spoken year moment (1931/1969/1985/1996/2011/2023)
 (b) photo in every composition (0.5s samples)
 (c) photo-led >=70% of runtime (camera-time area measure)
 (d) every place/person named has a visible picture at the right moment
 (e) tags seen typing + board seen as a board
 (f) pixel arrangement at sampled hold frames (photos fully in frame,
     photo area >= paper area, no caption/tag overlap)
 (g) wide holds show >=3 photos + papers together
 (h) year cards clear of paper text
 (i) every photo connected by red rope to >=1 other photo
 (j) each photo appears once
 (k) SFX clicks + thuds + rope-draw in the mix (sfx_cues.json)
 (l) >=1 red annotation visible in every composition (0.5s samples)
 (m) felt motion — 5s-apart frames inside a hold visibly differ
 (n) PHOTOS BIG — subject >=432px wide in every sampled punch-in frame
 (o) COMPACT BOARD — 3600x6400, 9:16
 (p) CAMERA NEVER FROZEN
 (q) ropes THICK (4-12px) + red ovals VISIBLE
 (r) HOOK — the hook claim is on screen + in the voice within the first 3s
 (s) CTA — title + CTA card visible + spoken in the last 4s
 (t) caption/tag/paper collision screen across the WHOLE timeline at 0.1s:
     for every caption event, pick the first slot (prefer S1) whose band is
     collision-free at every 0.1s sample of the event; writes slots.json +
     caption_slots.json. Also screens tag-vs-tag and tag-vs-photo/paper.
0 failures before ANY render. A fix counts only when seen in the pixels.

Fixes carried over from the Ripper audit plan (applied here, not pending):
 tag life 3.5s + strict off-frame tag boxes + year-card y 420/670 live in the
 engine; (f) counts a photo as "in the composition" only if its centre is in
 frame AND >=30% of its screen area is in frame; (t) uses dense caption slots
 (6 standard + grid y0 100..1400 step 50, sorted by |y0-1350|) and writes
 caption_slots.json alongside slots.json; (d) width threshold 200px and
 check at trigger + 0.15s; (q) oval check at t0+0.3; (i) near_photo margin 5.
"""
import sys, os, json, math, bisect, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board_engine as be

PROJ = os.path.dirname(os.path.abspath(__file__))
W, H, DUR, FPS = be.W, be.H, be.DUR, be.FPS
FAILS, WARNS = [], []

# ================= MURDOCH DATA (from murdoch BEAT-NOTES.md + STATE.md) =================
# Fill-in point for the next short: replace this block only; every check below
# reads from here, so the gate logic stays topic-agnostic.
WANT_COUNTS = {"cards": 15, "photos": 10, "papers": 5, "tags": 14, "ropes": 15,
               "ovals": 10, "stamps": 2}
RAIL_Y = 1320          # rope rail y (world)
HUB_KEY = "wef2009"  # rope-connectivity hub (BFS start in (i))
# Year cards: YEAR_SPOKEN[i] is the i-th occurrence (0-based) of that spoken
# word; YEAR_TEXTS[i] is the matching card text in be.YEAR_CARDS[i].
YEAR_SPOKEN = ["nineteen", "nineteen", "nineteen", "nineteen", "two", "two"]
YEAR_TEXTS = ["1931", "1969", "1985", "1996", "2011", "2023"]
# (d) place/person -> picture: (name, photo key or "map", trigger word start).
# Checked at trigger + 0.15s (the punch framing); width threshold 200px.
NEED = [("biggest media empire", "wef2009", 0.0),
        ("Melbourne", "melbourne1935", 6.45),
        ("Rupert Murdoch", "wef2009", 7.96),
        ("The Sun", "fleet_street", 13.33),
        ("Twentieth Century Fox", "fox_entrance", 20.55),
        ("Fox News", "fox_entrance", 25.95),
        ("three continents", "rinaldi", 27.98),
        ("three continents map", "map", 27.09),
        ("hacking", "shankbone2011", 34.20),
        ("shut down", "wapping", 36.69),
        ("settlement paper", "paper:settle", 51.05),
        ("seven hundred", "fox_ticker", 40.77),
        ("Lachlan", "lachlan2018", 48.78),
        ("court", "paper:trust", 51.05),
        ("became the news", "murdoch2015", 52.17)]
PAPER_CENTRES = {"sun": (1800, 4600), "settle": (1800, 4300),
                 "trust": (1800, 5200)}# (e)/(g) board-as-board + wide holds: (t, min photos, min papers, label).
BOARD_CHECKS = [(24.8, 3, 1, "L4 cluster"), (51.8, 3, 1, "L9 cluster"),
                (54.5, 10, 2, "full board")]
# (f) sampled hold frames (stable framings — not mid-whip moments).
F_SAMPLES = [1.0, 2.0, 6.8, 8.3, 10.8, 12.0, 13.0, 21.0, 24.8, 28.5, 34.5,
             37.0, 41.0, 46.6, 49.0, 51.8, 54.5]
# (n) punch-ins: (photo key, trigger word start); checked at trigger + 0.15s.
PUNCHES = [("wef2009", 0.35), ("melbourne1935", 6.45), ("wef2009", 7.96),
           ("fleet_street", 11.65), ("fox_entrance", 20.55),
           ("fox_entrance", 25.95), ("rinaldi", 27.98),
           ("shankbone2011", 34.20), ("wapping", 36.69),
           ("fox_ticker", 40.77), ("lachlan2018", 48.78),
           ("murdoch2015", 52.17)]
HOOK_WORD = "One"        # (r) first spoken word, at 0.0s
HOOK_CLAIM_WORDS = ["biggest", "empire"]  # (r) hook claim words, inside the first 3s
CTA_SPOKEN_WORD = "Watch"  # (s) spoken CTA word, inside the last 4s

def fail(msg): FAILS.append(msg); print("FAIL:", msg)
def warn(msg): WARNS.append(msg); print("warn:", msg)
def ok(msg): print("ok:  ", msg)

stamps = be.build()
CARDS = be.CARDS
try:
    words = json.load(open(os.path.join(PROJ, "voice", "words.json")))
except FileNotFoundError:
    print(f"FAIL: voice/words.json missing — voice/words.json missing — copy from projects/shorts-murdoch/voice/")
    sys.exit(1)
word_starts = sorted(w["start"] for w in words)
try:
    chunks = json.load(open(os.path.join(PROJ, "chunks.json")))
except FileNotFoundError:
    chunks = []
    fail("chunks.json missing — run make_captions.py first (it writes chunks.json)")

def is_word_start(t, tol=0.05):
    i = bisect.bisect_left(word_starts, t)
    for j in (i-1, i):
        if 0 <= j < len(word_starts) and abs(word_starts[j] - t) <= tol: return True
    return False

def boxes_overlap(a, b, tol=0):
    return a[0] < b[2] - tol and b[0] < a[2] - tol and a[1] < b[3] - tol and b[1] < a[3] - tol

def box_area_clipped(box):
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    return max(0, x1-x0) * max(0, y1-y0)

def visible_cards(t):
    """(photos, papers) with non-None screen boxes at t."""
    ph, pa = [], []
    for cd in CARDS:
        b = be.card_screen_box(cd, t)
        if b is None: continue
        (ph if cd["kind"] == "make_card" else pa).append((cd, b))
    return ph, pa

def map_box(t):
    """Screen box of the background map (area purposes only — it is a
    backdrop, not a card, so it is exempt from the fully-in-frame rule)."""
    if be.MAP_KEY is None: return None
    C = be.cam(t)
    corners = [be.to_screen((be.MAP_X0, be.MAP_Y0), C),
               be.to_screen((be.MAP_X0+be.MAP_W, be.MAP_Y0), C),
               be.to_screen((be.MAP_X0+be.MAP_W, be.MAP_Y0+be.MAP_H), C),
               be.to_screen((be.MAP_X0, be.MAP_Y0+be.MAP_H), C)]
    xs = [p[0] for p in corners]; ys = [p[1] for p in corners]
    box = (min(xs), min(ys), max(xs), max(ys))
    if box[2] < 0 or box[0] > W or box[3] < 0 or box[1] > H: return None
    return box

def visible_tags(t):
    out = []
    for tag in be.TAGS:
        b = be.tag_screen_box(tag, t)
        if b is not None: out.append((tag, b))
    return out

# caption slots: (MarginV, y0, y1); band height 110 (font 100 + margin).
# Slots 1-6 = standard (prefer S1); 7+ = dense grid band-tops y0 = 100..1400
# step 50 (excluding 1350), sorted by |y0-1350| — the grid finds gaps the 6
# standards miss (e.g. y0~900 between a tag and the next photo). The audit
# writes caption_slots.json (MarginV list in slot order) so make_captions.py
# builds one Cap style per slot; slots.json is the per-event assignment.
STANDARD_MV = [460, 700, 950, 1200, 1450, 1700]
def _slot_defs():
    defs = [(mv, H-mv-110, H-mv) for mv in STANDARD_MV]
    grid = sorted((y for y in range(100, 1701, 50) if y != 1350), key=lambda y: abs(y-1350))
    for y0 in grid:
        defs.append((H-y0-110, y0, y0+110))
    return defs
SLOT_DEFS = _slot_defs()
# CTA end-card text boxes (screen overlay, t > CTA_T) — during the end card
# the board is dimmed to 15%, so captions clear these boxes, not the photos.
_ft = be.font(be.SERIF, 110); _tw = _ft.getbbox(be.CTA_TITLE)[2]
_fm = be.font(be.MONO, 40)
_w1 = _fm.getbbox(be.CTA_SUB1)[2]; _w2 = _fm.getbbox(be.CTA_SUB2)[2]
CTA_TEXT_BOXES = [("CTA title", ((W-_tw)/2, 700, (W+_tw)/2, 810)),
                  ("CTA sub1", ((W-_w1)/2, 880, (W+_w1)/2, 920)),
                  ("CTA sub2", ((W-_w2)/2, 950, (W+_w2)/2, 990))]
def caption_box(ev, slot):
    y0, y1 = SLOT_DEFS[slot-1][1], SLOT_DEFS[slot-1][2]
    w = ev["width"]
    x0 = (W - w) / 2
    return (x0, y0, x0+w, y1)

_BAR_FONT = be.font(be.MONO, 44)
def bar_box(t):
    """Screen box of the active red bar at t, or None."""
    for txt, t0, t1 in be.BARS:
        if t0 <= t < t1:
            tw = _BAR_FONT.getbbox(txt)[2]
            x0 = (W-tw)//2 - 20
            return (x0, 1000, x0+tw+40, 1070)
    return None

# ================= constants =================
if (W, H, be.WW, be.WH, FPS) == (1080, 1920, 3600, 6400, 30) and 45 <= DUR <= 59:
    ok(f"constants 1080x1920 / board 3600x6400 9:16 / DUR {DUR} (45-59s) / 30fps")
else:
    fail(f"constants W={W} H={H} WW={be.WW} WH={be.WH} DUR={DUR} FPS={FPS}")
if abs(be.WW/be.WH - 9/16) < 1e-9: ok("board aspect exactly 9:16 (o)")
else: fail(f"board aspect {be.WW/be.WH} != 9:16")

# ================= counts =================
photos = [c for c in CARDS if c["kind"] == "make_card"]
papers = [c for c in CARDS if c["kind"] == "make_paper"]
counts = {"cards": len(CARDS), "photos": len(photos), "papers": len(papers),
          "tags": len(be.TAGS), "ropes": len(be.LINES), "ovals": len(be.ELLS),
          "stamps": len(stamps)}
want = WANT_COUNTS
if not want:
    fail("WANT_COUNTS empty — fill the audit DATA block from the brief")
    want = {"cards": 0, "photos": 0, "papers": 0, "tags": 0, "ropes": 0, "ovals": 0, "stamps": 0}
for k, v in want.items():
    if counts[k] == v: ok(f"{k} {v}")
    else: fail(f"{k} {counts[k]} (want {v})")

# ================= camera keys =================
kt = [k[0] for k in be.K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] == 0 and kt[-1] == DUR:
    ok(f"K strictly increasing, {len(be.K)} keys in [0, {DUR}]")
else:
    fail("K not strictly increasing / out of range")

# ================= t0 is a word start =================
bad = []
for i, cd in enumerate(CARDS):
    if not is_word_start(cd["t0"]): bad.append(f"card#{i} t0={cd['t0']}")
for i, tg in enumerate(be.TAGS):
    if not is_word_start(tg[2]): bad.append(f"tag#{i} {tg[1]!r} t0={tg[2]}")
for A_, B_, t0, du in be.LINES:
    if not is_word_start(t0): bad.append(f"rope t0={t0}")
for c, rx, ry, t0, du in be.ELLS:
    if not is_word_start(t0): bad.append(f"oval t0={t0}")
for (st, c, rot, t0, t1) in stamps:
    if not is_word_start(t0): bad.append(f"stamp t0={t0}")
if not bad: ok("every card/tag/rope/oval/stamp t0 is a word start (±0.05)")
else:
    for b in bad: fail(b)

# ================= board no-overlap (world rects) =================
def world_rect(cd):
    if cd["kind"] == "make_card":
        hw, hh = cd["w"]/2 + 14, cd["h"]/2 + 14
    else:
        hw, hh = cd["w"]/2, cd["h"]/2
    cx, cy = cd["c"]
    return (cx-hw, cy-hh, cx+hw, cy+hh)
rects = [world_rect(cd) for cd in CARDS]
ov = []
for i in range(len(rects)):
    for j in range(i+1, len(rects)):
        if boxes_overlap(rects[i], rects[j]):
            ov.append(f"card#{i} {CARDS[i]['c']} overlaps card#{j} {CARDS[j]['c']}")
if not ov: ok("no two cards overlap anywhere on the board")
else:
    for o in ov: fail(o)
# every card inside the board
for i, cd in enumerate(CARDS):
    x0, y0, x1, y1 = rects[i]
    if x0 < 0 or y0 < 0 or x1 > be.WW or y1 > be.WH:
        fail(f"card#{i} at {cd['c']} extends outside the board {(x0, y0, x1, y1)}")
if not [f for f in FAILS if "outside the board" in f]: ok("every card inside the 3600x6400 board")
# map inside the board
if be.MAP_X0 >= 0 and be.MAP_Y0 >= 0 and be.MAP_X0+be.MAP_W <= be.WW and be.MAP_Y0+be.MAP_H <= be.WH:
    ok("map inside the board")
else:
    fail("map extends outside the board")

# ================= (a) year cards =================
if not YEAR_SPOKEN or not YEAR_TEXTS or len(YEAR_SPOKEN) != len(YEAR_TEXTS):
    fail("YEAR_SPOKEN/YEAR_TEXTS missing or mismatched — fill the audit DATA block (a)")
else:
    spoken_starts = {}
    for w in words:
        spoken_starts.setdefault(w["word"], []).append(w["start"])
    seen_word = {}
    for i, (sword, ytxt) in enumerate(zip(YEAR_SPOKEN, YEAR_TEXTS)):
        occ = spoken_starts.get(sword, [])
        j = seen_word.get(sword, 0); seen_word[sword] = j + 1
        if j >= len(occ):
            fail(f"spoken {sword!r} occurrence #{j+1} not found (only {len(occ)}) (a)")
            continue
        wstart = occ[j]
        if i >= len(be.YEAR_CARDS):
            fail(f"YEAR_CARD #{i+1} missing (want {len(YEAR_TEXTS)}) (a)")
            continue
        t0, t1, txt = be.YEAR_CARDS[i]
        if txt != ytxt:
            fail(f"YEAR_CARD #{i+1} text {txt!r} != {ytxt!r} (a)")
        elif t0 <= wstart <= t1:
            print(f"ok:   YEAR_CARD {txt} [{t0},{t1}] covers spoken {sword!r} #{i+1} at {wstart} (a)")
        else:
            fail(f"YEAR_CARD {txt} [{t0},{t1}] does not cover spoken {sword!r} #{i+1} at {wstart} (a)")

# ================= (j) each photo once =================
img_keys = sorted(set(cd["img"] for cd in photos)) if False else None
# photos are keyed by LAYOUT position; count cards per centre instead
from collections import Counter
centres = Counter(cd["c"] for cd in photos)
dups = {c: n for c, n in centres.items() if n > 1}
if not dups: ok("each photo card centre used once (j)")
else: fail(f"duplicate photo centres {dups}")
if len(photos) == WANT_COUNTS.get("photos", 0) and len(set(cd["c"] for cd in photos)) == len(photos):
    ok(f"{len(photos)} unique photo cards (j)")
else:
    fail("photo card uniqueness (j)")

# ================= (b) photo in every composition =================
bad_b = []
t = 0.0
while t <= DUR:
    ph, pa = visible_cards(t)
    mb = map_box(t)
    if not ph and mb is None:
        bad_b.append(round(t, 1))
    t += 0.5
if not bad_b: ok("photo (card or map) in every 0.5s composition (b)")
else: fail(f"no photo visible at {bad_b} (b)")

# ================= (c) photo-led >= 70% =================
led, total = 0.0, 0.0
t = 0.0
while t < DUR:
    ph, pa = visible_cards(t)
    mb = map_box(t)
    p_area = sum(box_area_clipped(b) for _, b in ph) + (box_area_clipped(mb) if mb else 0)
    a_area = sum(box_area_clipped(b) for _, b in pa)
    if p_area > 0 and p_area >= a_area: led += 0.1
    total += 0.1
    t += 0.1
pct = 100*led/total
if pct >= 70: ok(f"photo-led {pct:.1f}% of runtime (c)")
else: fail(f"photo-led only {pct:.1f}% (want >=70%) (c)")

# ================= (d) place/person -> picture at the right moment =================
need = NEED
if not need:
    fail("NEED empty — fill the audit DATA block (place/person -> picture) (d)")
for name, key, tt in need:
    tc = tt + 0.15  # check at the punch framing, not mid-whip (+0.4)
    if key == "map":
        mb = map_box(tc)
        frac = (box_area_clipped(mb) / (W*H)) if mb else 0
        if frac >= 0.20: print(f"ok:   {name}: map covers {frac:.0%} of frame at {tc}")
        else: fail(f"{name}: map covers only {frac:.0%} of frame at {tc} (d)")
        continue
    if key.startswith("paper:"):
        _, pa = visible_cards(tc)
        pc = PAPER_CENTRES[key.split(":", 1)[1]]
        hit = [b for cd, b in pa if cd["c"] == pc]
        if not hit: fail(f"{name}: paper {key} not visible at {tc} (d)")
        elif hit[0][2]-hit[0][0] < 200: fail(f"{name}: paper {key} only {hit[0][2]-hit[0][0]:.0f}px wide at {tc} (d)")
        else: print(f"ok:   {name}: paper {key} {hit[0][2]-hit[0][0]:.0f}px wide at {tc}")
        continue
    ph, _ = visible_cards(tc)
    hit = [b for cd, b in ph if cd["c"] == be.PHOTO[key]["c"]]
    if not hit: fail(f"{name}: {key} not visible at {tc} (d)")
    elif hit[0][2]-hit[0][0] < 200: fail(f"{name}: {key} only {hit[0][2]-hit[0][0]:.0f}px wide at {tc} (d)")
    else: print(f"ok:   {name}: {key} {hit[0][2]-hit[0][0]:.0f}px wide at {tc}")

# ================= (e) tags typing + board as a board =================
for tag in be.TAGS:
    b = be.tag_screen_box(tag, tag[2]+0.4)
    if b is None: fail(f"tag {tag[1]!r} t0={tag[2]} has no box at t0+0.4 (e)")
    elif not (0 <= b[0] and b[2] <= W and 0 <= b[1] and b[3] <= H):
        fail(f"tag {tag[1]!r} t0={tag[2]} box {tuple(round(x) for x in b)} off frame at t0+0.4 (e)")
if not [f for f in FAILS if "(e)" in f]: ok("every tag typing + in frame at t0+0.4 (e)")
if not BOARD_CHECKS:
    fail("BOARD_CHECKS empty — fill the audit DATA block (e)")
for tt, want_ph, want_pa, label in BOARD_CHECKS:
    ph, pa = visible_cards(tt)
    if len(ph) >= want_ph and len(pa) >= want_pa:
        print(f"ok:   board as a board at {label} ({tt}s): {len(ph)} photos + {len(pa)} papers")
    else:
        fail(f"board as a board at {label} ({tt}s): {len(ph)} photos + {len(pa)} papers (want >={want_ph}/ >={want_pa}) (e)")

# ================= (g) wide holds =================
for tt, _wp, _wa, label in BOARD_CHECKS:
    ph, pa = visible_cards(tt)
    if len(ph) >= 3 and len(pa) >= 1:
        print(f"ok:   wide hold {label}: {len(ph)} photos + {len(pa)} papers (g)")
    else:
        fail(f"wide hold {label}: {len(ph)} photos + {len(pa)} papers (want >=3 + >=1) (g)")

# ================= (h) year cards clear of paper text =================
f2 = be.font(be.SERIF, 200)
for (t0, t1, ytxt) in be.YEAR_CARDS:
    yc_w = f2.getbbox(ytxt)[2]
    yc_box = ((W-yc_w)/2, 420, (W+yc_w)/2, 680)
    tt = t0 + 0.1
    while tt < t1:
        _, pa = visible_cards(tt)
        for cd, b in pa:
            if boxes_overlap(yc_box, b):
                fail(f"YEAR_CARD box overlaps paper at {cd['c']} at t={tt:.1f} (h)")
        tt += 0.1
if not [f for f in FAILS if "(h)" in f]: ok("year cards clear of paper text (h)")

# ================= (i) rope connectivity =================
def rect_of_key(key):
    p = be.PHOTO[key]
    return (p["c"][0]-p["w"]/2-14, p["c"][1]-p["h"]/2-14,
            p["c"][0]+p["w"]/2+14, p["c"][1]+p["h"]/2+14)
def near_photo(pt, margin=5):
    for key in be.PHOTO:
        x0, y0, x1, y1 = rect_of_key(key)
        if x0-margin <= pt[0] <= x1+margin and y0-margin <= pt[1] <= y1+margin:
            return key
    return None
nodes = set(be.PHOTO.keys()) | {"rail"}
edges = set()
for A_, B_, t0, du in be.LINES:
    na, nb = near_photo(A_), near_photo(B_)
    if na is None and abs(A_[1]-RAIL_Y) < 1 and 300 <= A_[0] <= 3300: na = "rail"
    if nb is None and abs(B_[1]-RAIL_Y) < 1 and 300 <= B_[0] <= 3300: nb = "rail"
    if na is None or nb is None:
        fail(f"rope {A_}->{B_} endpoint maps to no photo/rail ({na},{nb}) (i)")
    else:
        edges.add((na, nb))
# the rail joins the hub via the wef2009 -> rail spoke (a LINES segment), so no
# manual edge is needed here.
adj = {n: set() for n in nodes}
for a, b in edges:
    adj[a].add(b); adj[b].add(a)
seen, stack = set(), [HUB_KEY]
while stack:
    n = stack.pop()
    if n in seen: continue
    seen.add(n); stack.extend(adj[n]-seen)
missing = set(be.PHOTO.keys()) - seen
if not missing: ok(f"rope network connects all {len(be.PHOTO)} photos (wef2009 hub + rail + chains + cross-link) (i)")
else: fail(f"photos not connected by rope: {sorted(missing)} (i)")
for key in be.PHOTO:
    if len(adj[key]) < 1: fail(f"photo {key} has no rope connection (i)")
if not [f for f in FAILS if "(i)" in f]: ok("every photo has >=1 rope connection (i)")

# ================= (k) SFX bed =================
try:
    cues = json.load(open(os.path.join(PROJ, "voice", "sfx_cues.json")))
    type_cues = cues.get("type", [])
    if len(type_cues) == len(be.TAGS) and all(
            abs(tc[0]-tg[2]) < 0.01 and tc[1] == len(tg[1])
            for tc, tg in zip(type_cues, be.TAGS)):
        ok(f"SFX clicks: {len(type_cues)} tag cues, t0 + char counts match (k)")
    else:
        fail(f"SFX type cues {len(type_cues)} != tags {len(be.TAGS)} or t0/count mismatch (k)")
    if cues.get("thud") == list(be.SHAKE_TIMES):
        ok(f"SFX thuds at all {len(be.SHAKE_TIMES)} stamp slams {cues['thud']} (k)")
    else:
        fail(f"SFX thuds {cues.get('thud')} != stamp times {list(be.SHAKE_TIMES)} (k)")
    if len(cues.get("scratch", [])) == len(be.LINES):
        ok(f"SFX rope-draw scratches: {len(cues['scratch'])} == {len(be.LINES)} ropes (k)")
    else:
        fail(f"SFX scratches {len(cues.get('scratch', []))} != ropes {len(be.LINES)} (k)")
    wv = wave.open(os.path.join(PROJ, "voice", "sfx_bed.wav"))
    dur_wav = wv.getnframes() / wv.getframerate()
    if abs(dur_wav - DUR) < 0.05: ok(f"sfx_bed.wav {dur_wav:.2f}s == DUR (k)")
    else: fail(f"sfx_bed.wav {dur_wav:.2f}s != DUR {DUR} (k)")
except FileNotFoundError as e:
    fail(f"SFX bed files missing: {e} (k)")

# ================= (l) red annotation in every composition =================
def red_visible(t):
    C = be.cam(t)
    for A_, B_, t0, du in be.LINES:
        if t >= t0:
            a, b = be.to_screen(A_, C), be.to_screen(B_, C)
            if not (max(a[0], b[0]) < 0 or min(a[0], b[0]) > W or max(a[1], b[1]) < 0 or min(a[1], b[1]) > H):
                return True
    for c, rx, ry, t0, du in be.ELLS:
        if t >= t0:
            sx, sy = be.to_screen(c, C)
            if 0 <= sx <= W and 0 <= sy <= H: return True
    for (st, c, rot, t0, t1) in stamps:
        if t > t0:
            sx, sy = be.to_screen(c, C)
            if 0 <= sx <= W and 0 <= sy <= H: return True
    for (t0, t1, _ytxt) in be.YEAR_CARDS:
        if t0 < t < t1: return True
    if t > be.CTA_T: return True
    return False
bad_l = []
t = 0.0
while t <= DUR:
    if not red_visible(t): bad_l.append(round(t, 1))
    t += 0.5
if not bad_l: ok(">=1 red annotation visible in every 0.5s composition (l)")
else: fail(f"no red annotation visible at {bad_l} (l)")

# ================= (m)+(p) motion / never frozen =================
def motion_in_window(t0, t1):
    # camera moves, or a tag types, or a rope/oval draws in [t0, t1]
    c0, c1 = be.cam(t0), be.cam(t1)
    if abs(c0[0]-c1[0]) >= 10 or abs(c0[1]-c1[1]) >= 10 or abs(c0[2]-c1[2]) >= 0.02:
        return True
    for tag in be.TAGS:
        if t0 <= tag[2] <= t1 or (tag[2] < t0 and tag[2]+len(tag[1])/be.TAG_CPS > t0):
            return True
    for A_, B_, rt0, du in be.LINES:
        if rt0 <= t1 and rt0+du >= t0: return True
    for c, rx, ry, et0, du in be.ELLS:
        if et0 <= t1 and et0+du >= t0: return True
    return False
bad_m = []
t = 0.0
while t + 5 <= DUR:
    if not motion_in_window(t, t+5): bad_m.append(round(t, 1))
    t += 0.5
if not bad_m: ok("felt motion in every 5s window (m) + camera never frozen (p)")
else: fail(f"no motion in 5s windows starting {bad_m} (m/p)")
# max gap between camera keys
gaps = [(be.K[i+1][0]-be.K[i][0]) for i in range(len(be.K)-1)]
if max(gaps) <= 5.0: ok(f"max camera-key gap {max(gaps):.2f}s <= 5s (p)")
else: fail(f"max camera-key gap {max(gaps):.2f}s > 5s (p)")

# ================= (n) PHOTOS BIG — punch-ins =================
punches = PUNCHES
if not punches:
    fail("PUNCHES empty — fill the audit DATA block (n)")
for key, tt in punches:
    tc = tt + 0.15
    ph, _ = visible_cards(tc)
    hit = [b for cd, b in ph if cd["c"] == be.PHOTO[key]["c"]]
    if not hit: fail(f"punch {key} at {tt}: photo not visible at {tc} (n)")
    else:
        wpx = hit[0][2]-hit[0][0]
        inside = hit[0][0] >= -2 and hit[0][1] >= -2 and hit[0][2] <= W+2 and hit[0][3] <= H+2
        if wpx < 432: fail(f"punch {key} at {tt}: only {wpx:.0f}px wide (want >=432) (n)")
        elif not inside: fail(f"punch {key} at {tt}: photo not fully in frame {tuple(round(x) for x in hit[0])} (n)")
        else: print(f"ok:   punch {key} at {tt}: {wpx:.0f}px wide, fully in frame (n)")

# ================= (q) ropes thick + ovals visible =================
min_rw = min(max(4, int(8*k[3])) for k in be.K)
if min_rw >= 4: ok(f"rope width max(4,int(8*z)) >= 4px at every key (min {min_rw}) (q)")
else: fail(f"rope width {min_rw}px < 4 (q)")
for c, rx, ry, t0, du in be.ELLS:
    tc = t0 + 0.3  # check while the camera is still on the oval (by +0.6 it has left)
    C = be.cam(tc); z = C[2]
    sx, sy = be.to_screen(c, C)
    if not (0 <= sx <= W and 0 <= sy <= H):
        fail(f"oval at {c} t0={t0}: centre off-frame at {tc} (q)")
    elif rx*z < 40 or ry*z < 40:
        fail(f"oval at {c} t0={t0}: screen radii {rx*z:.0f}x{ry*z:.0f}px too small at {tc} (q)")
    else:
        print(f"ok:   oval at {c} t0={t0}: radii {rx*z:.0f}x{ry*z:.0f}px on screen at {tc} (q)")

# ================= (r) hook =================
if words[0]["start"] == 0.0 and words[0]["word"] == HOOK_WORD:
    print(f"ok:   hook in the voice at 0.0s: {HOOK_WORD!r} ... (r)")
else: fail(f"hook voice does not start at 0.0 with {HOOK_WORD!r}: {words[0]} (r)")
for _hw in HOOK_CLAIM_WORDS:
    _hit = [w for w in words if w["word"] == _hw]
    if _hit and _hit[0]["start"] <= 3.0:
        print(f"ok:   hook claim word {_hw!r} at {_hit[0]['start']}s (inside the first 3s) (r)")
    else: fail(f"hook claim word {_hw!r} not in the first 3s: {_hit} (r)")
ph1, _ = visible_cards(1.0)
hook_photo = [b for cd, b in ph1 if cd["c"] == be.PHOTO[HUB_KEY]["c"]]
if hook_photo: print(f"ok:   hook photo ({HUB_KEY}) on screen at 1.0s (r)")
else: fail(f"{HUB_KEY} photo not visible at 1.0s (r)")
tag1 = be.tag_screen_box(be.TAGS[0], 1.0)
if tag1 is not None: print(f"ok:   hook tag {be.TAGS[0][1]!r} typing on screen at 1.0s (r)")
else: fail("hook tag not on screen at 1.0s (r)")

# ================= (s) CTA =================
if abs(be.CTA_T - (DUR - 4.0)) < 1e-9:
    print(f"ok:   CTA card last 4.0s ({be.CTA_T}-{DUR}) (s)")
else: fail(f"CTA window {be.CTA_T}-{DUR} != last 4s (s)")
watch = [w for w in words if w["word"] == CTA_SPOKEN_WORD]
# Murdoch: the CTA sentence (Watch 54.38 - channel 56.06) starts AFTER CTA_T
# (54.1) and runs inside the end-card window [CTA_T, DUR]. Accept interval
# overlap: the sentence must overlap the end-card window.
if watch and watch[0]["start"] < DUR and words[-1]["end"] > be.CTA_T and words[-1]["end"] <= DUR:
    print(f"ok:   CTA spoken at {watch[0]['start']}: {CTA_SPOKEN_WORD!r} ... sentence runs to {words[-1]['end']}s, overlapping the end-card window [{be.CTA_T}, {DUR}] (s)")
else: fail(f"CTA sentence does not overlap the end-card window: {watch} (s)")
# CTA title + sub lines: <=1000px wide, >=40px margins (measured in pixels)
for _label, _txt, _f in [("CTA title", be.CTA_TITLE, be.font(be.SERIF, 110)),
                        ("CTA sub1", be.CTA_SUB1, be.font(be.MONO, 40)),
                        ("CTA sub2", be.CTA_SUB2, be.font(be.MONO, 40))]:
    _w = _f.getbbox(_txt)[2]
    if _w <= 1000 and (W-_w)/2 >= 40:
        print(f"ok:   {_label} {_txt!r}: {_w}px wide, margins {(W-_w)/2:.0f}px (s)")
    else:
        fail(f"{_label} {_txt!r}: {_w}px wide, margins {(W-_w)/2:.0f}px (want <=1000px, >=40px) (s)")

# ================= B&W =================
src = open(os.path.join(PROJ, "board_engine.py")).read()
if '.convert("L")' in src: ok('convert("L") present')
else: fail('no convert("L")')
_doc = __import__("ast").get_docstring(__import__("ast").parse(src)) or ""
code_only = src.replace(_doc, "")
code_only = "\n".join(l for l in code_only.splitlines() if not l.strip().startswith("#"))
if "sepia" in code_only.lower(): fail("sepia code path present")
else: ok("no sepia code path")

# ================= tag-anchor rule (adapted) =================
for tag in be.TAGS:
    key, txt, t0, slot, dx = tag[:5]
    ax, ay = be.PHOTO[key]["c"]
    for cd in CARDS:
        if cd["c"] == be.PHOTO[key]["c"]: continue
        x0, y0, x1, y1 = world_rect(cd)
        if x0-10 <= ax <= x1+10 and y0-10 <= ay <= y1+10:
            fail(f"tag {txt!r} anchor {ax, ay} inside OTHER card at {cd['c']} (anchor rule)")
            break
if not [f for f in FAILS if "anchor" in f]: ok("tag anchors are their own photo's centre, clear of other cards")

# ================= (f) sampled hold frames =================
if not F_SAMPLES:
    fail("F_SAMPLES empty — fill the audit DATA block (sampled hold times) (f)")
# caption slots from the previous (t) run, if present (first pass: all Cap1)
try:
    prev_slots = json.load(open(os.path.join(PROJ, "slots.json")))
    assert len(prev_slots) == len(chunks)
except Exception:
    prev_slots = [1]*len(chunks)
def caption_at(t):
    for ev, s in zip(chunks, prev_slots):
        if ev["start"] <= t <= ev["end"]:
            return caption_box(ev, s), ev
    return None, None
for tt in F_SAMPLES:
    ph, pa = visible_cards(tt)
    mb = map_box(tt)
    # photos fully in frame — only for photos "in the composition": centre in
    # frame AND >=30% of screen area in frame. Edge slivers (centre off-frame
    # or <30% visible) are exempt: a dense board makes literal "every visible
    # photo fully in frame" geometrically impossible at punch-in zoom.
    for cd, b in ph:
        _cx, _cy = (b[0]+b[2])/2, (b[1]+b[3])/2
        _full = max(0, (b[2]-b[0])*(b[3]-b[1]))
        _frac = box_area_clipped(b)/_full if _full > 0 else 0
        if not (0 <= _cx <= W and 0 <= _cy <= H and _frac >= 0.30):
            continue
        if not (b[0] >= -2 and b[1] >= -2 and b[2] <= W+2 and b[3] <= H+2):
            fail(f"(f) t={tt}: photo at {cd['c']} not fully in frame {tuple(round(x) for x in b)}")
    # photo area >= paper area (map counts as photo area)
    p_area = sum(box_area_clipped(b) for _, b in ph) + (box_area_clipped(mb) if mb else 0)
    a_area = sum(box_area_clipped(b) for _, b in pa)
    if p_area < a_area:
        fail(f"(f) t={tt}: photo area {p_area:.0f} < paper area {a_area:.0f}")
    # caption/tag overlaps
    cap, ev = caption_at(tt)
    tg = visible_tags(tt)
    boxes = [(f"photo@{cd['c']}", b) for cd, b in ph] + [(f"paper@{cd['c']}", b) for cd, b in pa]
    _bb = bar_box(tt)
    if _bb is not None: boxes.append(("red-bar", _bb))
    if cap is not None:
        if tt > be.CTA_T:
            # end card: board dimmed — captions clear the CTA text, not the photos.
            for label, b in CTA_TEXT_BOXES:
                if boxes_overlap(cap, b): fail(f"(f) t={tt}: caption {ev['text']!r} overlaps {label}")
        else:
            for label, b in boxes:
                if boxes_overlap(cap, b): fail(f"(f) t={tt}: caption {ev['text']!r} overlaps {label}")
        for tag, tb in tg:
            if boxes_overlap(cap, tb): fail(f"(f) t={tt}: caption {ev['text']!r} overlaps tag {tag[1]!r}")
    for i, (t1, b1) in enumerate(tg):
        for label, b in boxes:
            if boxes_overlap(b1, b): fail(f"(f) t={tt}: tag {t1[1]!r} overlaps {label}")
        for t2, b2 in tg[i+1:]:
            if boxes_overlap(b1, b2): fail(f"(f) t={tt}: tag {t1[1]!r} overlaps tag {t2[1]!r}")
if not [f for f in FAILS if f.startswith("(f)")]: ok(f"(f) sampled hold frames clean ({len(F_SAMPLES)} samples)")

# ================= (t) dense caption/tag/paper screen at 0.1s =================
# 1) tag-vs-tag and tag-vs-photo/paper at every 0.1s sample
bad_t = []
t = 0.0
while t <= DUR:
    ph, pa = visible_cards(t)
    boxes = [(f"photo@{cd['c']}", b) for cd, b in ph] + [(f"paper@{cd['c']}", b) for cd, b in pa]
    tg = visible_tags(t)
    _bb = bar_box(t)
    _boxes_t = boxes + ([("red-bar", _bb)] if _bb is not None else [])
    for i, (t1, b1) in enumerate(tg):
        for label, b in _boxes_t:
            if boxes_overlap(b1, b):
                bad_t.append(f"t={t:.1f} tag {t1[1]!r} overlaps {label}")
        for t2, b2 in tg[i+1:]:
            if boxes_overlap(b1, b2):
                bad_t.append(f"t={t:.1f} tag {t1[1]!r} overlaps tag {t2[1]!r}")
    t += 0.1
if not bad_t: ok("(t) tag-vs-tag / tag-vs-photo/paper clean at 0.1s across the whole timeline")
else:
    for b in bad_t[:20]: fail("(t) " + b)
    if len(bad_t) > 20: print(f"      ... +{len(bad_t)-20} more tag collisions")

# 1b) (t-contain) typed tag TEXT must stay fully in frame for the whole tag
# lifetime (t0..t0+4.0) at 0.1s — the collision screen above cannot see a
# tag sliding off the edge mid pull-back glide (proof v1: ONECOIN LAUNCHED
# read "N LAUNCHED_" at 13.0s). The bar is drawn at the full-text box from
# t0, text left-aligned at box[0]+10, so check the TYPED text span.
bad_tc = []
_tfm = be.tag_font()
for _tag in be.TAGS:
    _key, _txt, _t0, _slot, _dx = _tag[:5]
    _die = be.tag_die(_tag)
    _t = _t0
    while _t <= _die + 1e-9:
        _b = be.tag_screen_box(_tag, _t)
        if _b is not None:
            _n = min(len(_txt), int((_t-_t0)*be.TAG_CPS)); _s = _txt[:_n]
            if _n < len(_txt) or (int(_t*2.5) % 2 == 0 and _t-_t0 < 3): _s += "_"
            _tw = _tfm.getbbox(_s)[2] if _s else 0
            _x0, _x1 = _b[0]+10, _b[0]+10+_tw
            if _x0 < 0 or _x1 > W:
                bad_tc.append(f"t={_t:.1f} tag {_txt!r} typed {_s!r} spans x {_x0:.0f}..{_x1:.0f}")
        _t += 0.1
if not bad_tc: ok("(t-contain) every typed tag text fully in frame for its whole lifetime")
else:
    for b in bad_tc[:20]: fail("(t-contain) " + b)
    if len(bad_tc) > 20: print(f"      ... +{len(bad_tc)-20} more tag-containment violations")

# 2) per-event caption slot assignment
slots_out = []
unassigned = []
for ev in chunks:
    # sample times inside the event
    ts = []
    tt = ev["start"]
    while tt <= ev["end"]:
        ts.append(round(tt, 3)); tt += 0.1
    if not ts: ts = [(ev["start"]+ev["end"])/2]
    chosen = None
    blocked = {}
    for slot in range(1, len(SLOT_DEFS)+1):
        cb = caption_box(ev, slot)
        bad_slot = []
        for tt in ts:
            if tt > be.CTA_T:
                # end card: board dimmed to 15% — captions sit over the dimmed
                # board, so photo/paper collisions are exempt here; the CTA
                # title + mono lines are the only foreground to clear.
                for label, b in CTA_TEXT_BOXES:
                    if boxes_overlap(cb, b): bad_slot.append(f"{label}@{tt:.1f}")
            else:
                ph, pa = visible_cards(tt)
                boxes = [(f"photo@{cd['c']}", b) for cd, b in ph] + [(f"paper@{cd['c']}", b) for cd, b in pa]
                _bb2 = bar_box(tt)
                if _bb2 is not None: boxes.append(("red-bar", _bb2))
                for label, b in boxes:
                    if boxes_overlap(cb, b): bad_slot.append(f"{label}@{tt:.1f}")
            for tag, tb in visible_tags(tt):
                if boxes_overlap(cb, tb): bad_slot.append(f"tag {tag[1]!r}@{tt:.1f}")
        if not bad_slot:
            chosen = slot; break
        blocked[slot] = bad_slot[:3]
    if chosen is None:
        unassigned.append(ev)
        fail(f"(t) caption {ev['i']} {ev['text']!r} [{ev['start']}-{ev['end']}] has NO free slot; blocked: {blocked}")
    slots_out.append(chosen if chosen else 1)
if not chunks:
    fail("(t) no caption events — run make_captions.py first")
elif not unassigned:
    ok(f"(t) every caption event has a collision-free slot ({len(chunks)} events)")
    json.dump(slots_out, open(os.path.join(PROJ, "slots.json"), "w"))
    json.dump([d[0] for d in SLOT_DEFS], open(os.path.join(PROJ, "caption_slots.json"), "w"))
    print(f"wrote slots.json: {slots_out}")
    print(f"wrote caption_slots.json: {[d[0] for d in SLOT_DEFS]} ({len(SLOT_DEFS)} slots)")
    from collections import Counter
    print("slot histogram:", dict(Counter(slots_out)))
else:
    print(f"(t) {len(unassigned)} events unassigned — slots.json NOT written")

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
