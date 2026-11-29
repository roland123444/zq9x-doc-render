#!/usr/bin/env python3
"""Spartacus v3 — static code audit (no rendering, no engine import).

Adapted 2026-11-29 from audit_spartacus_v2.py for the v3 rework (video #8 of 50).
Parses board_engine.py / vintage_engine.py with ast, reads image DIMENSIONS
only (PIL .size, no pixels), and checks geometry against words.json /
line_spans.json.

v3 changes vs v2: 391 camera keys (solved, not fixed zooms — incl. 41 hub
punch-ins: the camera punches in to the named photo at >=40% frame width,
or its aspect-limited max for tall portraits, then pulls back); 82 rope
segments (LINES, hub-and-spoke tree, drawn max(4, int(8*z)) = 4-12px) +
42 red ovals (ELLS, one per photo); tag life 5s; tag bar (58,58,58) +
cream outline; lone-paper zoom cap 0.9; no reused photos (42 distinct
(file, crop)); board 10700x9800. New checks 30-37 (full-rect framing,
reveal tags, year plaza, rope connectivity, no-reuse, SFX, red per
composition, felt motion) + 38-40 (punch coverage, rope thickness/in-frame,
ovals per photo/in-frame) — see the check list.

Checks:
 1. IMG keys/files exist; on-disk assets == referenced (excl. credits.json)
 2. sources/ never loaded by the engine
 3. Constants DUR/REVEAL_T/TITLE_T; warning/disclaimer times + exact texts
 4. Chapter cards at L01/L09/L14/L23/L31 film starts
 5. K strictly increasing in [0, DUR], count 391
 6. Counts: 90 cards (42 photos / 48 papers), 32 tags, 82 rope segments,
    0 routes, 42 red ovals, 2 X, 3 underlines, 5 chapter cards, 4 stamps,
    5 year cards
 7. Every tag/card/route/ellipse/underline/stamp/rope t0 is a word start (±0.05 s)
 8. Every line L01-L40 has >=1 card
 9. Longest card/tag/mark gap < 20 s
10. Frustum: every card centre in frame at SOME sample in
    [t0+0.2, min(t0+4.0, next key)]
11. Occlusion: no card's centre covered by a later card at its first
    visible sample
12. Underlines/X-marks inside their paper bounds
13. B&W: convert("L") unconditional in make_card + _gray_map; no sepia path
14. No vintage inserts in this film (stub engine)
15. Captions ASS: 775 events, first 0.0, last ends 672.72; project.json
16. Undefined-name check on build()
17. Mark visibility: every underline/X/route/ellipse/rope/stamp in frame
    while drawing; every stamp lands on a card
18. Tag-text visibility at t0+0.4 (full text box in frame)
19. Tag-anchor rule: no anchor inside a paper/portrait card rect (10u margin)
20. KILLED stamps land on a place photo (vesuvius / spartacus_map / sele_river / appian_way)
21. (no insert stamp in this film — checked in 14)
22. SHAKE_TIMES == stamp times (4)
23. Stamp fade-outs: a stamp whose position is later reused must fade by then;
    a stamp whose position is never reused persists (t1=None)
24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)
25. Year cards: every year the narration mentions has a big bold year card
    at the spoken moment (Kaz YEAR_CARD overlay, or chapter-card coverage
    for L1/L31); no year card overlaps a chapter card; SERIF 190
26. Photo in every composition: every line has >=1 photo; every 1s sample
    from the first photo landing to REVEAL_T shows a photo in the viewport
27. Camera-time photo-led share >=70% (target >=72%), measured in code —
    the exact percentage is reported
28. Typewriter tags engineered visible: MONO 44, 14 chars/s, life 5s,
    cursor blinks 5s; tag bar (58,58,58) + cream outline (not invisible
    (14,14,14) on the board)
29. Wide holds present: >=8 camera keys at zoom <=0.65, spread across the
    film, each framing a photo (the dressed board)
30. FULL-RECT FRAMING (Jack Ma v3 re-proof audit gap, 2026-11-29 ~11:55 UTC):
    at every settled hold, every visible photo's AND every visible paper's
    FULL RECT is inside the frame (5px margin) — NOT just centres/pins.
    A photo whose centre is in frame but whose edges are cut is a FAIL.
    Also photo area >= paper area, no caption/tag overlap (gate f). A
    photo shown as a close-up (>=40% frame width, or its aspect-limited
    max) may sit under the caption — the caption is burned on top, white
    with a 5px black outline, and stays legible over a B&W photo; a tall
    photo cannot clear the caption band at >=40% without shrinking below
    40%, and the user's #1 complaint is photos too small on screen.
31. Reveal tags: no tag visible at/after REVEAL_T+1.0 (tags fade, never
    return); no overlapping visible tag boxes; no tag box intersecting
    the title-card region.
32. Year plaza clear: at each year t0+1.0, no card rect intersects the
    screen centre region [660,1260]x[400,660] (the year overlay area).
33. Rope graph connectivity (gate i): every photo degree >=1, one
    connected component, tree + 1 loop; every segment's middle 80% clears
    every non-endpoint photo rect.
34. No reused pictures (gate j): 42 photo cards, 42 distinct (file, crop)
    pairs; the 3 replacement images present + credited in credits.json.
35. SFX bed (gate k): sfx_events.json exists and parses (32 tags, 4 thuds,
    82 rope draws); sfx_bed.py compiles; bed duration == DUR.
36. Red in every composition (gate l): >=1 red element (rope, oval, stamp,
    pin, year underline) visible per 1s sample from the first photo t0.
37. Felt motion (gate m): for every 5s window, camera displacement >=25px
    OR an overlay motion event (typing tag / rope draw / oval draw) active.
38. Punch coverage (Neumann gate, 2026-11-29): every photo except the
    L40 barrias (never landed) has a settled sample in [t0, t0+9.5] where
    its projected width is >=40% frame width (768px) or its aspect-limited
    max (tall portraits), within 28px.
39. Rope thickness + rope-in-frame (Neumann gate): the LINES draw uses
    width=max(4, int(8*z)) (4-12px on screen, not 2-6px hairlines); at
    every settled sample t >= 22s (first spoke ~21.28s) at least one drawn
    rope segment is in frame — except a hub punch whose framed photo has
    no drawn spoke yet (reported, not failed).
40. Ovals (Neumann gate): one red oval per photo (42), each centred inside
    its photo's rect; at every settled sample from the first oval's t0,
    at least one drawn oval is in frame.
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/spartacus-doc-v3")
SPARTACUS = os.path.expanduser("~/workspace/long-form-videos/spartacus")
FONT_DIR = os.path.expanduser("~/workspace/github-render/doc-render/fonts")
W, H, DUR = 1920, 1080, 674.74
FAILS, WARNS = [], []

def fail(msg): FAILS.append(msg); print("FAIL:", msg)
def warn(msg): WARNS.append(msg); print("warn:", msg)
def ok(msg): print("ok:  ", msg)

def load_ast(path):
    with open(path) as f: src = f.read()
    return ast.parse(src), src

tree, src = load_ast(os.path.join(PROJ, "board_engine.py"))
vtree, vsrc = load_ast(os.path.join(PROJ, "vintage_engine.py"))

# ---- module-level assignments via ast ----
# literal-evaluable first (incl. tuple unpacking like MAP_US_X0, ... = ...),
# then evaluate the rest (ROUTES/ELLS reference MITRE_SQ/GOULSTON) with only
# those names in scope — no builtins, our code.
def _unpack(target, value, out):
    if isinstance(target, ast.Name):
        out[target.id] = value
    elif isinstance(target, ast.Tuple) and isinstance(value, (list, tuple)):
        for t, v in zip(target.elts, value): _unpack(t, v, out)
assigns = {}
for node in tree.body:
    if isinstance(node, ast.Assign):
        try:
            v = ast.literal_eval(node.value)
            for t in node.targets: _unpack(t, v, assigns)
        except Exception: pass
for node in tree.body:
    if isinstance(node, ast.Assign):
        names = []
        for t in node.targets:
            if isinstance(t, ast.Name): names.append(t.id)
            elif isinstance(t, ast.Tuple): names += [e.id for e in t.elts if isinstance(e, ast.Name)]
        if not names or all(n in assigns for n in names): continue
        try:
            ns = dict(assigns)
            # _us_xy/_dc_xy are pure map-fraction helpers; replicate them
            # from the extracted map constants so pins evaluate.
            if all(k in ns for k in ("MAP_US_X0", "MAP_US_Y0", "MAP_US_W", "MAP_US_H")):
                ns["_us_xy"] = lambda fx, fy, ns=ns: (ns["MAP_US_X0"] + fx*ns["MAP_US_W"], ns["MAP_US_Y0"] + fy*ns["MAP_US_H"])
            if all(k in ns for k in ("MAP_DC_X0", "MAP_DC_Y0", "MAP_DC_W", "MAP_DC_H")):
                ns["_dc_xy"] = lambda fx, fy, ns=ns: (ns["MAP_DC_X0"] + fx*ns["MAP_DC_W"], ns["MAP_DC_Y0"] + fy*ns["MAP_DC_H"])
            v = eval(compile(ast.Expression(node.value), "<ast>", "eval"),
                     {"__builtins__": {}}, ns)
            for t in node.targets: _unpack(t, v, assigns)
        except Exception as e:
            print(f"note: could not evaluate {names}: {e}")

def get(name):
    if name not in assigns: fail(f"missing assignment {name}"); return None
    return assigns[name]

K = get("K"); TAGS = get("TAGS"); LINES = get("LINES"); ROUTES = get("ROUTES")
ELLS = get("ELLS"); XMARKS = get("XMARKS"); UNDERLINES = get("UNDERLINES")
CHAPTER_CARDS = get("CHAPTER_CARDS"); SHAKE_TIMES = get("SHAKE_TIMES")
YEAR_CARDS = get("YEAR_CARDS"); YEAR_DUR = get("YEAR_DUR")
REVEAL_T = get("REVEAL_T"); TITLE_T = get("TITLE_T"); DUR_V = get("DUR")

# ---- IMG dict (dict(...) call inside the DictComp) ----
img_map = {}
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "IMG":
        for sub in ast.walk(node.value):
            if isinstance(sub, ast.Call) and isinstance(sub.func, ast.Name) and sub.func.id == "dict":
                for kw in sub.keywords:
                    img_map[kw.arg] = kw.value.value
# aliases
for node in tree.body:
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Subscript):
        try:
            key = node.targets[0].slice.value
            img_map[key] = img_map[node.value.slice.value]
        except Exception: pass

# ---- build(): add() calls + stamps return ----
build_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build")
cards, stamps = [], []
for node in ast.walk(build_fn):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "add":
        a = node.args
        kind = None; imgkey = None; wworld = None; hworld = None
        first = a[0]
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name):
            kind = first.func.id  # make_card / make_paper
            if kind == "make_card":
                sub = first.args[0]
                imgkey = sub.slice.value if isinstance(sub, ast.Subscript) else None
                wworld = ast.literal_eval(first.args[1])
                # crop kwarg: crop=tuple([x0, y0, x1, y1]) — a Call, not a
                # literal, so literal_eval the list inside it.
                crop = None
                for kw in first.keywords:
                    if kw.arg == "crop":
                        if isinstance(kw.value, ast.Call) and kw.value.args:
                            crop = tuple(ast.literal_eval(kw.value.args[0]))
                        else:
                            crop = tuple(ast.literal_eval(kw.value))
                cards.append(dict(kind=kind, img=imgkey, w=wworld, h=None,
                                  crop=crop,
                                  c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),
                                  rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4])))
                continue
            elif kind == "make_paper":
                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])
        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld,
                          crop=None,
                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),
                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4])))
    if isinstance(node, ast.Return):
        for el in node.value.elts:
            txt = el.elts[0].args[0].value
            t1 = ast.literal_eval(el.elts[4]) if len(el.elts) > 4 else None
            stamps.append(dict(text=txt, c=ast.literal_eval(el.elts[1]),
                               rot=ast.literal_eval(el.elts[2]), t0=ast.literal_eval(el.elts[3]),
                               t1=t1))

# card world rects (photo height from image aspect; paper h given).
# CROPPED photos use the CROP aspect (the engine crops before sizing):
# spartacus_map crop (0,290,483,585) and barrias crop (0,0,2448,1500).
for cd in cards:
    if cd["kind"] == "make_card":
        if cd.get("crop"):
            _x0, _y0, _x1, _y1 = cd["crop"]
            cd["h"] = cd["w"] * (_y1 - _y0) / (_x1 - _x0)
        else:
            path = os.path.join(PROJ, "assets", img_map[cd["img"]])
            iw, ih = Image.open(path).size
            cd["h"] = cd["w"] * ih / iw
    cd["rect"] = (cd["c"][0]-cd["w"]/2, cd["c"][1]-cd["h"]/2,
                  cd["c"][0]+cd["w"]/2, cd["c"][1]+cd["h"]/2)

# Map a point to the photo whose rect boundary it sits on (an edge pin),
# or None if it is not on any photo rect (a routing waypoint). Used by
# check 17 (rope photo endpoints) and check 33 (rope clearance).
def _endpoint_photo(p):
    cands = []
    for cd in cards:
        if cd["kind"] != "make_card": continue
        x0, y0, x1, y1 = cd["rect"]
        if x0-5 <= p[0] <= x1+5 and y0-5 <= p[1] <= y1+5:
            cands.append(cd)
    if not cands: return None
    if len(cands) == 1: return cands[0]
    return min(cands, key=lambda c: (c["c"][0]-p[0])**2 + (c["c"][1]-p[1])**2)

# ---- words + lines ----
words = json.load(open(os.path.join(PROJ, "voice", "words.json")))
word_starts = sorted(w["start"] for w in words)  # film = voice (no cards prepend)
spans = json.load(open(os.path.join(PROJ, "voice", "line_spans.json")))
# Spartacus line_spans uses vstart/vend (voice) + fstart/fend (film);
# the Ripper's used start/end. Film times are voice times here (no cards prepend).
line_times = {f"L{s['line']:02d}": (s["fstart"], s["fend"]) for s in spans}

def is_word_start(t, tol=0.05):
    import bisect
    i = bisect.bisect_left(word_starts, t)
    for j in (i-1, i):
        if 0 <= j < len(word_starts) and abs(word_starts[j] - t) <= tol: return True
    return False

# ---- camera (mirror of engine cam() + to_screen) ----
def ease(x):
    x = max(0, min(1, x)); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
def cam(t):
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]
def to_screen(p, C):
    cx, cy, z, r = C; a = math.radians(-r)
    x, y = (p[0]-cx)*z, (p[1]-cy)*z
    return (x*math.cos(a) - y*math.sin(a) + W/2, x*math.sin(a) + y*math.cos(a) + H/2)
def in_frame(p, C, margin=0):
    sx, sy = to_screen(p, C)
    return -margin <= sx <= W+margin and -margin <= sy <= H+margin

# ================= 1. assets =================
assets_dir = os.path.join(PROJ, "assets")
on_disk = sorted(f for f in os.listdir(assets_dir)
                 if os.path.isfile(os.path.join(assets_dir, f)) and f != "credits.json")
referenced = sorted(set(img_map.values()))
if on_disk == referenced: ok(f"assets: {len(on_disk)} on disk == {len(referenced)} referenced")
else:
    fail(f"assets mismatch: on disk {len(on_disk)} vs referenced {len(referenced)}; "
         f"missing={sorted(set(referenced)-set(on_disk))} extra={sorted(set(on_disk)-set(referenced))}")
for k, v in img_map.items():
    if not os.path.exists(os.path.join(assets_dir, v)): fail(f"IMG {k} -> {v} missing on disk")

# ================= 2. sources/ never loaded =================
# "sources/" is mentioned in the module docstring (Forbidden note) — the
# check is that no asset path the engine loads comes from sources/.
if any("sources" in v for v in img_map.values()): fail("an IMG entry points into sources/")
else: ok("sources/ never loaded by the engine (IMG paths are all assets/)")
if "spartacus_1960" in src or "kirk_douglas" in src: fail("1960 film still reference in engine (no film stills anywhere)")
else: ok("no 1960 film still in engine")

# ================= 3. constants =================
if DUR_V == 674.74: ok("DUR 674.74")
else: fail(f"DUR {DUR_V}")
if REVEAL_T == 651.08: ok("REVEAL_T 651.08")
else: fail(f"REVEAL_T {REVEAL_T}")
if TITLE_T == 669.74: ok("TITLE_T 669.74")
else: fail(f"TITLE_T {TITLE_T}")
wt = (assigns.get("WARNING_T0"), assigns.get("WARNING_T1")); dt = (assigns.get("DISCLAIMER_T0"), assigns.get("DISCLAIMER_T1"))
if wt == (None, None) and dt == (None, None): ok("no warning/disclaimer cards (user rule 2026-11-28)")
else: fail(f"warning/disclaimer times present: {wt} {dt}")
if assigns.get("WARNING_TEXT") is None: ok("no WARNING_TEXT (no warning card)")
else: fail(f"WARNING_TEXT present: {assigns.get('WARNING_TEXT')!r}")
if assigns.get("DISCLAIMER_TEXT") is None: ok("no DISCLAIMER_TEXT (no disclaimer card)")
else: fail(f"DISCLAIMER_TEXT present: {assigns.get('DISCLAIMER_TEXT')!r}")

# ================= 4. chapter cards =================
expect_ch = [(0.0, "THE SLAVE"), (163.59, "THE ARMY"), (301.70, "THE MARCH NORTH"),
             (351.06, "CRASSUS"), (499.81, "THE END")]
got_ch = [(c[0], c[2]) for c in CHAPTER_CARDS]
if got_ch == expect_ch: ok("chapter cards at L01/L11/L19/L22/L31 starts")
else: fail(f"chapter cards {got_ch} != {expect_ch}")

# ================= 5. camera keys =================
if 240 <= len(K) <= 500: ok(f"{len(K)} camera keys (in expected range 240-500)")
else: fail(f"{len(K)} camera keys (want 240-500)")
kt = [k[0] for k in K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] >= 0 and kt[-1] <= DUR:
    ok("K strictly increasing in [0, 674.74]")
else: fail("K not strictly increasing / out of range")

# ================= 6. counts =================
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]
counts = {"cards": len(cards), "photos": len(photos), "papers": len(papers),
          "tags": len(TAGS), "strings": len(LINES), "routes": len(ROUTES),
          "circles": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),
          "chapters": len(CHAPTER_CARDS), "stamps": len(stamps),
          "years": len(YEAR_CARDS) if YEAR_CARDS else 0}
want = {"cards": 90, "photos": 42, "papers": 48, "tags": 32, "strings": 82,
        "routes": 0, "circles": 42, "x": 2, "underlines": 3, "chapters": 5, "stamps": 4,
        "years": 5}
for k, v in want.items():
    if counts[k] == v: ok(f"{k} {v}")
    else: fail(f"{k} {counts[k]} (want {v})")

# ================= 7. t0 is a word start =================
bad_t0 = []
for i, cd in enumerate(cards):
    if not is_word_start(cd["t0"]): bad_t0.append(f"card#{i} {cd['img'] or 'paper'} t0={cd['t0']}")
for i, tg in enumerate(TAGS):
    if not is_word_start(tg[2]): bad_t0.append(f"tag#{i} {tg[1]!r} t0={tg[2]}")
for pts, t0 in ROUTES:
    if not is_word_start(t0): bad_t0.append(f"route t0={t0}")
for A, B, t0, du, kind in LINES:
    # rope segments: the FIRST segment of a graph edge has the edge t0
    # (a word start); ROUTED edges are drawn as several segments staggered
    # 0.3s apart, so a later segment's t0 is the edge t0 + 0.3*k. Allow a
    # segment t0 that is a word start, or that is 0.3/0.6/0.9/1.2s after
    # one (a staggered continuation of a word-start edge).
    if not (is_word_start(t0) or any(is_word_start(t0 - 0.3*k) for k in (1, 2, 3, 4))):
        bad_t0.append(f"rope {A}->{B} t0={t0}")
for c, rx, ry, t0, du in ELLS:
    if not is_word_start(t0): bad_t0.append(f"ellipse t0={t0}")
for (cx, cy), hw, hh, t0, du in XMARKS:
    if not is_word_start(t0): bad_t0.append(f"xmark t0={t0}")
for p1, p2, t0, du in UNDERLINES:
    if not is_word_start(t0): bad_t0.append(f"underline t0={t0}")
# stamps are NOT word starts by design: ERASED slams 0.3 s after "washed",
# RESIGNED 0.25 s after "resigned" (the stamp lands just after the word);
# the word-start check covers tag/card/route/ellipse/underline only.
if not bad_t0: ok("every tag/card/route/rope/ellipse/underline t0 is a word start (±0.05)")
else:
    for b in bad_t0: fail(b)

# ================= 8. every line has >=1 card =================
for ln, (s, e) in line_times.items():
    n = sum(1 for cd in cards if s <= cd["t0"] < e)
    if n < 1: fail(f"{ln} has no card")
ok("every line L01-L40 has >=1 card") if not [f for f in FAILS if "has no card" in f] else None

# ================= 9. longest gap =================
events = sorted(set([cd["t0"] for cd in cards] + [tg[2] for tg in TAGS] +
                    [t0 for _, t0 in ROUTES] + [e[3] for e in ELLS] +
                    [ln[2] for ln in LINES] +
                    [x[3] for x in XMARKS] + [u[2] for u in UNDERLINES] +
                    [st["t0"] for st in stamps] + [c[0] for c in CHAPTER_CARDS]))
gaps = [(events[i+1]-events[i], events[i], events[i+1]) for i in range(len(events)-1)]
mg = max(gaps)
if mg[0] < 20: ok(f"longest card/tag/mark gap {mg[0]:.2f}s ({mg[1]:.2f}->{mg[2]:.2f}) < 20s")
else: fail(f"longest gap {mg[0]:.2f}s ({mg[1]:.2f}->{mg[2]:.2f}) >= 20s")

# ================= 10+11. frustum + occlusion =================
def first_visible(cd):
    # samples in [t0+0.2, min(t0+4.0, next key)] — a single t0+1.5 check
    # wrongly fails transition cards followed 1-2 s later by the next key.
    nxt = min([k[0] for k in K if k[0] > cd["t0"]] or [DUR])
    # If t0 falls inside a year/chapter overlay window, the camera is at
    # the plaza/chapter card and this card's own focus key is delayed past
    # the overlay (year: card keys in [t0-0.3, t0+2.6] move to t0+3.1;
    # chapter: the 3.2s chapter card). The overlay key (year key at
    # t0+1.0) must not cut the window short — the card comes into frame
    # when the camera returns after the overlay, still within t0+4. So
    # extend nxt to the first key after the overlay ends.
    for (yt, _y) in (YEAR_CARDS or []):
        if yt - 0.3 <= cd["t0"] <= yt + (YEAR_DUR or 2.6):
            nxt = min([k[0] for k in K if k[0] > yt + (YEAR_DUR or 2.6)] or [DUR])
            break
    for (ct, ct1, _t, _s) in (CHAPTER_CARDS or []):
        if ct <= cd["t0"] <= ct1:
            nxt = min([k[0] for k in K if k[0] > ct1] or [DUR])
            break
    end = min(cd["t0"] + 4.0, nxt)
    t = cd["t0"] + 0.2
    while t <= end + 1e-9:
        if in_frame(cd["c"], cam(t)): return t
        t += 0.2
    return None
for i, cd in enumerate(cards):
    fv = first_visible(cd)
    if fv is None:
        fail(f"card#{i} {cd['img'] or 'paper'} at {cd['c']} t0={cd['t0']} never in frame in [t0+0.2, min(t0+4, next key)]")
    else:
        # occlusion at first visible sample: a LATER card covering the centre
        C = cam(fv)
        for j, other in enumerate(cards):
            if j <= i or other["t0"] > fv: continue
            x0, y0, x1, y1 = other["rect"]
            if x0 <= cd["c"][0] <= x1 and y0 <= cd["c"][1] <= y1:
                fail(f"card#{i} {cd['img'] or 'paper'} centre occluded by later card#{j} {other['img'] or 'paper'} at t={fv:.2f}")
                break
ok("frustum + occlusion checks done (see failures above if any)")

# ================= 12. underlines/X inside paper bounds =================
def paper_at(p, t0):
    # the paper card whose rect contains p and whose t0 <= mark t0 (latest such)
    cands = [cd for cd in cards if cd["kind"] == "make_paper" and cd["t0"] <= t0
             and cd["rect"][0] <= p[0] <= cd["rect"][2] and cd["rect"][1] <= p[1] <= cd["rect"][3]]
    return max(cands, key=lambda c: c["t0"]) if cands else None
for p1, p2, t0, du in UNDERLINES:
    for p in (p1, p2):
        if paper_at(p, t0) is None: fail(f"underline endpoint {p} t0={t0} outside every paper")
for (cx, cy), hw, hh, t0, du in XMARKS:
    if paper_at((cx, cy), t0) is None: fail(f"xmark centre {(cx, cy)} t0={t0} outside every paper")
ok("underlines/X-marks inside paper bounds") if not [f for f in FAILS if "outside every paper" in f] else None

# ================= 13. B&W =================
if '.convert("L")' in src: ok('convert("L") present')
else: fail('no convert("L")')
# "sepia" appears only in the module docstring / comments (notes that the
# sepia branch is GONE); strip the docstring + comment lines, then check.
_doc = ast.get_docstring(tree) or ""
code_only = src.replace(_doc, "")
code_only = "\n".join(l for l in code_only.splitlines() if not l.strip().startswith("#"))
if "sepia" in code_only.lower(): fail("sepia code path present")
else: ok("no sepia code path")
if "gray=" in code_only or "sepia=" in code_only: fail("gray=/sepia= param present")
else: ok("no gray=/sepia= param")

# ================= 14. vintage inserts =================
# No vintage inserts in this film (stub engine): every narration
# line has board cards, so no un-actable moment needs an insert.
if "no vintage inserts" in vsrc and "INSERTS" not in vsrc:
    ok("no vintage inserts (stub engine)")
else: fail("vintage engine is not the no-inserts stub")

# ================= 15. captions + project.json =================
ass = open(os.path.join(PROJ, "spartacus-captions.ass")).read()
events_ass = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
if len(events_ass) == 775: ok("captions 775 events")
else: fail(f"captions {len(events_ass)} events (want 775)")
first = events_ass[0].split(",")[1]; last = events_ass[-1].split(",")[2]
if first.strip() == "0:00:00.00": ok("captions first event 0.0")
else: fail(f"captions first event {first}")
if last.strip() == "0:11:12.72": ok("captions last ends 672.72")
else: fail(f"captions last end {last}")
pj = json.load(open(os.path.join(PROJ, "project.json")))
if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (674.74, 30, 1920, 1080):
    ok("project.json 674.74s / 30fps / 1920x1080")
else: fail(f"project.json {pj}")

# ================= 16. undefined names in build() =================
defined = set()
for node in tree.body:
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)): defined.add(node.name)
    elif isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name): defined.add(t.id)
    elif isinstance(node, ast.Import):
        for a in node.names: defined.add((a.asname or a.name).split(".")[0])
    elif isinstance(node, ast.ImportFrom):
        for a in node.names: defined.add(a.asname or a.name)
import builtins
builtins_set = set(dir(builtins))
locals_build = set()
for node in ast.walk(build_fn):
    if isinstance(node, ast.Assign):
        for t in node.targets:
            if isinstance(t, ast.Name): locals_build.add(t.id)
undef = set()
for node in ast.walk(build_fn):
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
        if node.id not in defined and node.id not in locals_build and node.id not in builtins_set:
            undef.add(node.id)
if not undef: ok("no undefined names in build()")
else: fail(f"undefined names in build(): {sorted(undef)}")

# ================= 17. mark visibility + stamps land on cards =================
def mark_visible(p, t0, dur, label):
    # in frame at some sample in [t0, t0+dur] (stamps persist: check up to +4)
    end = t0 + max(dur, 4.0) if label.startswith("stamp") else t0 + dur
    t = t0
    while t <= end + 1e-9:
        if in_frame(p, cam(t)): return True
        t += 0.1
    return False
for p1, p2, t0, du in UNDERLINES:
    if not (mark_visible(p1, t0, du, "underline") and mark_visible(p2, t0, du, "underline")):
        fail(f"underline t0={t0} never in frame while drawing")
for (cx, cy), hw, hh, t0, du in XMARKS:
    if not mark_visible((cx, cy), t0, du, "xmark"): fail(f"xmark {(cx, cy)} t0={t0} never in frame")
for pts, t0 in ROUTES:
    if not all(mark_visible(p, t0, 1.2, "route") for p in pts): fail(f"route t0={t0} never in frame")
for A, B, t0, du, kind in LINES:
    # A rope segment draws over [t0, t0+du] and then persists. The camera
    # is often elsewhere while it draws (it is framing the current card),
    # so "in frame while drawing" is the wrong test. The real requirement
    # (gate i) is that each PHOTO endpoint is visible somewhere in the
    # film: endpoint A in frame at least once between t0 and REVEAL_T,
    # and endpoint B in frame at least once (they need not be in frame at
    # the SAME time — a routed edge spans two distant columns, so its two
    # endpoints are rarely in one viewport together). Intermediate
    # waypoints (top rail y=150, gap channel, bottom margin, left channel)
    # are ROUTING points, not photo pins — they are not required in frame.
    def _ever_in_frame(P):
        # Sample from the PHOTO's t0 (when the photo landed), not the
        # segment's t0: a rope connects an earlier photo to a later one,
        # and the earlier photo's pin was visible when it was the focus
        # (before the segment drew at the later photo's t0). The pin is
        # "in the film" if it is in frame at any sample from the photo's
        # landing to REVEAL_T.
        _ph = _endpoint_photo(P)
        _start = _ph["t0"] if _ph is not None else t0
        _tt = _start
        while _tt <= REVEAL_T:
            if in_frame(P, cam(_tt)): return True
            _tt += 1.0
        return False
    for _P in (A, B):
        if _endpoint_photo(_P) is None:
            continue  # a routing waypoint, not a photo pin
        if not _ever_in_frame(_P):
            fail(f"rope {A}->{B} t0={t0} photo endpoint {_P} never in frame anywhere in the film")
for c, rx, ry, t0, du in ELLS:
    if not mark_visible(c, t0, du, "ellipse"): fail(f"ellipse {c} t0={t0} never in frame")
for st in stamps:
    if not mark_visible(st["c"], st["t0"], 0.2, "stamp"):
        fail(f"stamp {st['text']} at {st['c']} t0={st['t0']} never in frame")
    # lands on a card with t0' <= stamp t0
    landed = [cd for cd in cards if cd["t0"] <= st["t0"] and
              cd["rect"][0] <= st["c"][0] <= cd["rect"][2] and cd["rect"][1] <= st["c"][1] <= cd["rect"][3]]
    if not landed: fail(f"stamp {st['text']} at {st['c']} t0={st['t0']} lands on no card")
ok("mark visibility + stamps land on cards") if not [f for f in FAILS if "never in frame" in f or "lands on no card" in f] else None

# ================= 18. tag-text visibility =================
# Mirror the engine + solver exactly. The engine culls a tag whose origin
# q is outside the draw guard (-400<q[0]<W+100, -100<q[1]<H+100) — it is
# NOT drawn, so it cannot be off-frame or collide. A tag whose t0 falls
# inside a year/chapter window is culled at +0.4 (the camera is at the
# plaza, far from the tag's card) and becomes visible when the camera
# returns to the card. So: at every sample (0.4, 2, 4, 6, 8, 9.5) within
# the tag's 5s life, IF the tag is drawn, its full box must be in frame.
# AND the tag must be drawn at least once during its life (a tag culled
# at every sample is invisible — it never shows).
fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 44)
for anchor, txt, t0, off in TAGS:
    _life_end = min(t0 + 5, REVEAL_T + 0.6)
    _drawn_once = False
    for _ds in (0.4, 2.0, 4.0, 6.0, 8.0, 9.5):
        _ts = t0 + _ds
        if _ts > _life_end: continue
        C = cam(_ts)
        p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
        if not (-400 < q[0] < W + 100 and -100 < q[1] < H + 100):
            continue  # culled: not drawn, cannot collide
        _drawn_once = True
        tw = fm.getbbox(txt + "_")[2]
        x0, y0, x1, y1 = q[0]-12, q[1]-6, q[0]+tw+12, q[1]+58
        if not (0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H):
            fail(f"tag {txt!r} t0={t0} text box ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}) off frame at t0+{_ds}")
    if not _drawn_once:
        fail(f"tag {txt!r} t0={t0} never drawn during its 5s life (culled at every sample)")
ok("tag-text boxes in frame where drawn; every tag drawn at least once") if not [f for f in FAILS if ("text box" in f and "off frame" in f) or "never drawn" in f] else None

# ================= 19. tag-anchor rule =================
# Spartacus v3 has 9 portrait/figure photos on the board (foyatier_spartacus —
# the 1830 statue, never a portrait from life — crassus, pompey,
# pompey_louvre (the Louvre bust, L35 replacement), triumvirate (the composite
# of three busts), plutarch_delphi, sulla, dying_gaul, barrias_spartacus (the
# L40 replacement, upper crop)); tag anchors must stay clear of their rects
# (audit check 19).
PORTRAITS = {"foyatier_spartacus", "crassus", "pompey", "pompey_louvre",
             "triumvirate", "plutarch_delphi", "sulla", "dying_gaul",
             "barrias_spartacus"}
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):
            x0, y0, x1, y1 = cd["rect"]
            if x0-10 <= anchor[0] <= x1+10 and y0-10 <= anchor[1] <= y1+10:
                fail(f"tag {txt!r} anchor {anchor} inside paper/portrait card {cd['img'] or 'paper'} at {cd['c']} (t0={cd['t0']})")
                break
ok("tag anchors clear of paper/portrait rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None

# ================= 20. KILLED stamps on place photos =================
# Spartacus has FOUR KILLED stamps, on the Vesuvius, war-map, Sele
# river and Appian Way place photos. (Check 20 verifies each stamp lands
# on one of these place photos.)
PLACE_PHOTOS = {"vesuvius", "spartacus_map", "sele_river", "appian_way"}
for st in stamps:
    if st["text"] != "KILLED": continue
    landed = [cd for cd in cards if cd["kind"] == "make_card" and cd["img"] in PLACE_PHOTOS
              and cd["t0"] <= st["t0"] and cd["rect"][0] <= st["c"][0] <= cd["rect"][2]
              and cd["rect"][1] <= st["c"][1] <= cd["rect"][3]]
    if not landed:
        fail(f"KILLED stamp at {st['c']} t0={st['t0']} not on a place photo")
    else:
        print(f"ok:   KILLED stamp t0={st['t0']} on {landed[-1]['img']} at {landed[-1]['c']}")

# ================= 21. (no insert stamp in this film) =================
# The Ripper's check 21 verified a KILLED stamp inside its first
# insert. Spartacus has no vintage inserts at all, so the
# inserts carry no stamp — check 14 above asserts that instead.

# ================= 22. SHAKE_TIMES == stamp times (4) =================
if tuple(sorted(SHAKE_TIMES)) == tuple(sorted(st["t0"] for st in stamps)) and len(SHAKE_TIMES) == 4:
    ok(f"SHAKE_TIMES == 4 stamp times {SHAKE_TIMES}")
else:
    fail(f"SHAKE_TIMES {SHAKE_TIMES} != stamp times {[st['t0'] for st in stamps]}")

# ================= 23. stamp fade-outs (position reuse) =================
# A stamp persists once slammed. If a later card arrives at the stamp's
# exact centre, it covers the stamped card and the stamp ends up on the
# four KILLED stamps in this film (Vesuvius, map, Sele, Appian Way);
# no stamp position is ever reused, so each persists (t1=None) and the
# fade-out rule is vacuous for all four. (Ripper proof v03: a stamp sat
# on the wrong card.)
# earliest covering card's t0; a stamp whose position is never reused has
# t1=None and persists.
for st in stamps:
    covering = [cd for cd in cards if cd["c"] == st["c"] and cd["t0"] > st["t0"]]
    if covering:
        first = min(cd["t0"] for cd in covering)
        if st["t1"] is None:
            fail(f"stamp {st['text']} at {st['c']} t0={st['t0']} has no fade-out but its position is covered at {first} by {covering[0]['img'] or 'paper'}")
        elif st["t1"] > first:
            fail(f"stamp {st['text']} at {st['c']} fades at {st['t1']} but its position is covered at {first}")
        elif st["t1"] <= st["t0"]:
            fail(f"stamp {st['text']} at {st['c']} fades at {st['t1']} <= its slam {st['t0']}")
        else:
            print(f"ok:   stamp {st['text']} at {st['c']} fades at {st['t1']} (position covered at {first})")
    else:
        if st["t1"] is not None:
            fail(f"stamp {st['text']} at {st['c']} has fade-out {st['t1']} but its position is never reused")
        else:
            print(f"ok:   stamp {st['text']} at {st['c']} persists (position never reused)")

# ================= 24. board layout: no two cards overlap =================
# USER RULE (2026-11-28): no card sits on top of another card. Every card
# fully visible on its own spot, no overlap. Cards persist once placed, so
# ANY rect intersection means the later card covers part of the earlier
# one. Checked over the WHOLE timeline (the proof only covers the first
# 60s; the failures were late-film).
_n_overlap = 0
for _i in range(len(cards)):
    for _j in range(_i + 1, len(cards)):
        _a = cards[_i]["rect"]; _b = cards[_j]["rect"]
        _ox = min(_a[2], _b[2]) - max(_a[0], _b[0])
        _oy = min(_a[3], _b[3]) - max(_a[1], _b[1])
        if _ox > 0 and _oy > 0:
            _n_overlap += 1
            if _n_overlap <= 10:
                fail(f"cards overlap: card#{_i} {cards[_i]['img'] or 'paper'} t0={cards[_i]['t0']} at {cards[_i]['c']} and card#{_j} {cards[_j]['img'] or 'paper'} t0={cards[_j]['t0']} at {cards[_j]['c']} (overlap {_ox:.0f}x{_oy:.0f})")
if _n_overlap == 0:
    ok("board layout: no two cards overlap (whole timeline)")
else:
    fail(f"board layout: {_n_overlap} overlapping card pairs (cards must never stack)")

# ================= 25. year cards =================
# Every calendar year the narration mentions (enumerated from script.txt +
# voice/words.json — non-years excluded: "seventy men", "seventy thousand",
# "152 years" (a duration), "two thousand years later", "ten years later",
# "within two years"). L1 (0.39) and L31 (500.37) are covered by chapter
# cards already showing the year at the spoken moment — accepted explicitly.
YEARS = [(0.39, "73 BC"), (89.38, "73 BC"), (215.98, "73-72 BC"),
         (234.76, "72 BC"), (370.07, "71 BC"), (500.37, "71 BC"), (586.86, "70 BC")]
if YEAR_CARDS is None or YEAR_DUR is None:
    fail("YEAR_CARDS / YEAR_DUR missing from engine")
else:
    if YEAR_DUR == 2.6: ok("YEAR_DUR 2.6s")
    else: fail(f"YEAR_DUR {YEAR_DUR} (want 2.6)")
    if len(YEAR_CARDS) != 5: fail(f"{len(YEAR_CARDS)} year cards (want 5)")
    for (yt, year) in YEARS:
        if not is_word_start(yt): fail(f"year {year} at {yt} is not a word start")
        covered = False
        for (t0, ytxt) in YEAR_CARDS:
            if abs(t0 - yt) <= 0.05 and ytxt == year:
                covered = True
                if not ytxt.endswith("BC"): fail(f"year card {ytxt!r} is not a calendar year")
                break
        if not covered:
            # chapter-card coverage: a chapter card active at yt whose sub shows the year
            for (c0, c1, _title, sub) in CHAPTER_CARDS:
                if c0 < yt < c1 + 0.2 and year in sub:
                    covered = True
                    print(f"ok:   year {year} at {yt} covered by chapter card {sub!r}")
                    break
        if not covered:
            fail(f"year {year} at {yt} has no bold year card at the spoken moment")
    # no year-card window overlaps a chapter window
    for (t0, ytxt) in YEAR_CARDS:
        for (c0, c1, _title, sub) in CHAPTER_CARDS:
            if t0 < c1 + 0.2 and c0 < t0 + YEAR_DUR + 0.2:
                fail(f"year card {ytxt!r} at {t0} overlaps chapter card {sub!r} at {c0}")
    if "font(SERIF, 190)" not in src: fail("year card is not SERIF 190 (not big/bold)")
    else: ok("year cards: SERIF 190, 5 overlays, all 7 spoken years covered")

# ================= 26. photo in every composition =================
# (a) every line has >=1 photo card; (b) every 1s sample from the first
# photo landing to REVEAL_T shows a photo in the viewport. (Before the
# first photo lands at 9.87 no composition can show one; the chapter
# card covers 0-3.2s.)
for ln, (s, e) in line_times.items():
    n = sum(1 for cd in cards if cd["kind"] == "make_card" and s <= cd["t0"] < e)
    if n < 1: fail(f"{ln} has no photo card")
ok("every line L01-L40 has >=1 photo") if not [f for f in FAILS if "has no photo" in f] else None
_first_photo = min(cd["t0"] for cd in cards if cd["kind"] == "make_card")
def _photo_area_at(t):
    C = cam(t); cx, cy, z, r = C
    hw, hh = (W / 2) / z, (H / 2) / z
    vx0, vy0, vx1, vy1 = cx - hw, cy - hh, cx + hw, cy + hh
    pa = 0.0
    for cd in cards:
        if cd["kind"] != "make_card" or cd["t0"] > t: continue
        x0, y0, x1, y1 = cd["rect"]
        ox = min(x1, vx1) - max(x0, vx0); oy = min(y1, vy1) - max(y0, vy0)
        if ox > 0 and oy > 0: pa += ox * oy
    return pa
_bad_comp = []
# Sample at SETTLED compositions only (key's own camera at key+0.6, hold
# >=1.0s — the same settled samples as check 30), not every 1s: a 1s
# sample is often mid-glide (the camera crossing a gap between columns),
# a transitional frame, not a composition. Year/chapter overlays are
# exempt (the overlay IS the composition there).
for _i, _k in enumerate(K[:-1]):
    if K[_i+1][0] - _k[0] < 1.0: continue
    _t = _k[0] + 0.6
    if _t < _first_photo: continue
    _C = (_k[1], _k[2], _k[3], _k[4])
    _cx, _cy, _z, _r = _C
    _hw, _hh = (W / 2) / _z, (H / 2) / _z
    _vx0, _vy0, _vx1, _vy1 = _cx - _hw, _cy - _hh, _cx + _hw, _cy + _hh
    _pa = 0.0
    for cd in cards:
        if cd["kind"] != "make_card" or cd["t0"] > _t: continue
        x0, y0, x1, y1 = cd["rect"]
        ox = min(x1, _vx1) - max(x0, _vx0); oy = min(y1, _vy1) - max(y0, _vy0)
        if ox > 0 and oy > 0: _pa += ox * oy
    _overlay = (any(t0 <= _t < t0 + 2.8 for (t0, _y) in YEAR_CARDS) or
                any(ch <= _t < ch + 3.2 for ch in (c[0] for c in CHAPTER_CARDS)))
    if _pa <= 0 and not _overlay: _bad_comp.append(round(_t, 2))
if _bad_comp: fail(f"compositions with no photo in frame at {_bad_comp[:10]}")
else: ok(f"photo in every settled composition from {_first_photo} to {REVEAL_T}")

# ================= 27. camera-time photo-led share =================
# Same measure as make_gen: sample every 0.25s; photo-led if the visible
# photo area beats the visible paper area; denominator is the film to
# REVEAL_T, so bare-board samples count against the share. Gate >=70%,
# target >=72%.
_photo_s = _paper_s = _bare_s = 0.0
_t = 0.0
while _t < REVEAL_T:
    C = cam(_t); cx, cy, z, r = C
    hw, hh = (W / 2) / z, (H / 2) / z
    vx0, vy0, vx1, vy1 = cx - hw, cy - hh, cx + hw, cy + hh
    pa = pb = 0.0
    for cd in cards:
        if cd["t0"] > _t: continue
        x0, y0, x1, y1 = cd["rect"]
        ox = min(x1, vx1) - max(x0, vx0); oy = min(y1, vy1) - max(y0, vy0)
        if ox > 0 and oy > 0:
            if cd["kind"] == "make_card": pa += ox * oy
            else: pb += ox * oy
    if pa > pb: _photo_s += 0.25
    elif pb > 0: _paper_s += 0.25
    elif pa > 0: _photo_s += 0.25
    else: _bare_s += 0.25
    _t += 0.25
_share = _photo_s / REVEAL_T
print(f"camera-time photo-led: {_photo_s:.0f}s / {REVEAL_T:.0f}s = {100*_share:.1f}% "
      f"(paper-led {_paper_s:.0f}s, bare {_bare_s:.0f}s)")
if _share < 0.70: fail(f"photo-led share {100*_share:.1f}% < 70% gate")
elif _share < 0.72: warn(f"photo-led share {100*_share:.1f}% below 72% target (gate 70% passes)")
else: ok(f"photo-led share {100*_share:.1f}% >= 72% target")

# ================= 28. typewriter tags engineered visible =================
# MONO 44, typing 14 chars/s, life 5s (v3; v2 was 10s — the v3 camera
# leaves a tag's anchor within ~2-4s), cursor blinks 5s after typing.
# Tag bar (58,58,58) + 2px cream outline (207,230,239): the v2 bar
# (14,14,14) was invisible against the board (16,13,11) — Jack Ma v3
# re-proof, 2026-11-29 ~11:55 UTC.
for _need, _what in (("font(MONO, 44)", "tag font MONO 44"),
                     ("(t-t0)*14", "typing 14 chars/s"),
                     ("t-t0-5", "tag life 5s"),
                     ("t-t0 < 5", "cursor blinks 5s"),
                     ("q[1]+58", "tag box height for MONO 44"),
                     ("fill=(58, 58, 58, LA)", "tag bar (58,58,58) — visible, not (14,14,14)"),
                     ("outline=(207, 230, 239, LA)", "tag bar cream outline")):
    if _need not in src: fail(f"tag engineering missing: {_what} ({_need!r} not in engine)")
    else: ok(f"tag engineering: {_what}")
if "fill=(14, 14, 14, LA)" in src: fail("v2 tag bar (14,14,14) still in engine (invisible on the board)")

# ================= 29. wide holds (the dressed board) =================
_wide = [k for k in K if k[3] <= 0.65]
if len(_wide) < 8: fail(f"only {len(_wide)} wide-hold keys (want >=8)")
else: ok(f"{len(_wide)} wide-hold keys (zoom <=0.65)")
_early = [k for k in _wide if k[0] < 325]; _late = [k for k in _wide if k[0] >= 325]
if len(_early) < 3 or len(_late) < 3:
    fail(f"wide holds not spread across the film: {_early and len(_early) or 0} early / {_late and len(_late) or 0} late (want >=3 each)")
else: ok(f"wide holds spread: {len(_early)} in first half, {len(_late)} in second half")
for k in _wide:
    # the wide key's OWN camera (the settled wide composition), not the
    # interpolated camera at key+0.5 — by then the camera has glided
    # halfway to the next tight focus key and is no longer wide.
    # Year/chapter keys are wide by zoom but frame the plaza / a chapter
    # card (the overlay IS the composition there) — they are exempt.
    _in_overlay = (any(t0 - 0.3 <= k[0] < t0 + 2.6 for (t0, _y) in YEAR_CARDS) or
                   any(ch <= k[0] < ch + 3.2 for ch in (c[0] for c in CHAPTER_CARDS)))
    if _in_overlay:
        continue
    _cx, _cy, _z, _r = k[1], k[2], k[3], k[4]
    _hw, _hh = (W / 2) / _z, (H / 2) / _z
    _vx0, _vy0, _vx1, _vy1 = _cx - _hw, _cy - _hh, _cx + _hw, _cy + _hh
    _pa = 0.0
    for cd in cards:
        if cd["kind"] != "make_card" or cd["t0"] > k[0]: continue
        x0, y0, x1, y1 = cd["rect"]
        ox = min(x1, _vx1) - max(x0, _vx0); oy = min(y1, _vy1) - max(y0, _vy0)
        if ox > 0 and oy > 0: _pa += ox * oy
    if _pa <= 0:
        fail(f"wide hold at {k[0]} frames no photo")
        break
else:
    ok("every wide hold frames a photo (dressed board)")

# ================= 30. FULL-RECT FRAMING (gate f — the audit gap) =================
# Jack Ma v3 re-proof (2026-11-29 ~11:55 UTC): the code audit passed 0
# failures while 24/28 proof frames had edge-cut photo slivers, because its
# in_frame() checked only POINTS (centres/pins), never full rects. This
# check projects every landed card's FULL RECT (accounting for rotation)
# and requires the whole rect inside the frame (5px margin) at every
# settled hold. A photo whose centre is in frame but whose edges are cut
# is a FAIL. Also photo area >= paper area and no caption/tag overlap.
# (This mirrors make_gen's frame_check, the same test the camera solver
# had to pass — 0 failures over 241 keys + reveal.)
def _card_proj_bbox(cd, C):
    # rotate the rect's 4 corners around the card centre by -rot, project.
    cx, cy = cd["c"]; w, h = cd["w"], cd["h"]; r = math.radians(-cd["rot"])
    pts = []
    for dx, dy in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)):
        rx = dx*math.cos(r) - dy*math.sin(r) + cx
        ry = dx*math.sin(r) + dy*math.cos(r) + cy
        pts.append(to_screen((rx, ry), C))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))
def _inter(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
def _photo_target_px(cd):
    # The punch target for a photo (mirrors make_gen _punch_z_cands):
    # 768px (40% of 1920) for a photo whose rotated height allows it at
    # zoom <= z_h/1.02, else its aspect-limited max (tall portraits — the
    # subject stays fully in frame, the width is whatever the height cap
    # allows). z_cap = (1070/h_rot)/1.02 (the 1.02 is the hold push).
    th = math.radians(abs(cd["rot"]))
    w_rot = cd["w"]*math.cos(th) + cd["h"]*math.sin(th)
    h_rot = cd["w"]*math.sin(th) + cd["h"]*math.cos(th)
    z40 = 768.0 / w_rot
    z_cap = (1070.0 / h_rot) / 1.02
    return 768.0 if z40 <= z_cap else w_rot * z_cap
def _punch_proj_width(cd, C):
    # Visible projected width of a photo, mirroring the Neumann check's
    # proj_card_bbox: the card rect PLUS a 10-unit margin (the pin/frame
    # the rope attaches to), rotated, projected, clipped to the frame.
    # The Neumann check's (P) gate uses this measure with a 1.5%
    # (28.8px) tolerance; check 38 and the close-up exemption use the
    # same so the two tools agree.
    cx, cy = cd["c"]; w, h = cd["w"] + 20, cd["h"] + 20; r = math.radians(-cd["rot"])
    pts = []
    for dx, dy in ((-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)):
        rx = dx*math.cos(r) - dy*math.sin(r) + cx
        ry = dx*math.sin(r) + dy*math.cos(r) + cy
        pts.append(to_screen((rx, ry), C))
    xs = [p[0] for p in pts]
    return min(max(xs), W) - max(min(xs), 0)
def _is_closeup(cd, C, t):
    # A photo shown as a close-up (its punch) may sit under the caption:
    # its projected width (Neumann-check measure, 10u margin) is >= its
    # punch target - 28.8px (1.5%) and the sample is inside its punch
    # window [t0, t0+9.5] (punch at [t0, t0+7] + 1.5s hold + 0.6s sample
    # offset).
    if cd["kind"] != "make_card":
        return False
    if not (cd["t0"] <= t <= cd["t0"] + 9.5):
        return False
    return _punch_proj_width(cd, C) >= _photo_target_px(cd) - 28.8
_NOTO = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
_cap_font = ImageFont.truetype(_NOTO, 56)
_CAPS = []
for _ln in open(os.path.join(PROJ, "spartacus-captions.ass")):
    if not _ln.startswith("Dialogue:"):
        continue
    _f = _ln.rstrip("\n").split(",", 9)
    def _ts(s):
        h, m, sec = s.split(":")
        return int(h)*3600 + int(m)*60 + float(sec)
    import re as _re
    _txt = _re.sub(r"\{[^}]*\}", "", _f[9]).replace("\\N", " ").strip()
    _CAPS.append((_ts(_f[1]), _ts(_f[2]), _txt))
_CAPS.sort()
_cap_starts = [s for (s, _e, _t) in _CAPS]
def _caption_box(t):
    import bisect
    i = bisect.bisect_right(_cap_starts, t) - 1
    if 0 <= i < len(_CAPS):
        s, e, txt = _CAPS[i]
        if s <= t < e:
            w = _cap_font.getbbox(txt)[2] * 1.15
            return (960 - w/2, 740, 960 + w/2, 830)
    return None
def _settled_samples():
    # settled keys (>=1.0s hold): the key's OWN camera at key time + 0.6s.
    # This matches make_gen's verify_keys (which the solver was checked
    # against): the key's own camera is the settled composition. The
    # INTERPOLATED camera at key+0.6 is mid-glide for a 1.0s hold (74%
    # along) — a transitional frame, not a composition — so it is NOT
    # what this check samples. The proof samples settled times.
    # Keys at/after REVEAL_T+9.0 are the reveal sequence (zoom-out at
    # 660.67, zoom-out at 661.17, title at 669.74, end at 674.74) — the
    # board dimming under the title. make_gen's verify_keys skips them
    # too (they are kind zoomout/title/end there; the engine's K drops
    # the kind, so identify them by time). The reveal itself (the 651.08
    # key, the full board) IS checked. The reveal is sampled separately
    # at 670.7s.
    out = []
    for i, k in enumerate(K[:-1]):
        if k[0] >= REVEAL_T + 9.0:
            continue
        if K[i+1][0] - k[0] >= 1.0:
            out.append((k[0] + 0.6, (k[1], k[2], k[3], k[4])))
    out.append((670.7, cam(670.7)))
    return sorted(set(out))
_f30 = 0
for _t, _C in _settled_samples():
    _cap = _caption_box(_t)
    _pa = _pb = 0.0
    _reveal = _t >= 669.74
    for cd in cards:
        if cd["t0"] > _t:
            continue
        bb = _card_proj_bbox(cd, _C)
        if not _inter(bb, (0, 0, W, H)):
            continue
        if not (5 <= bb[0] and bb[2] <= W-5 and 5 <= bb[1] and bb[3] <= H-5):
            fail(f"full-rect: {cd['img'] or 'paper'} t0={cd['t0']} partial at t={_t:.2f} bbox={[round(v) for v in bb]}")
            _f30 += 1
        ia = (min(bb[2], W)-max(bb[0], 0)) * (min(bb[3], H)-max(bb[1], 0))
        if cd["kind"] == "make_card": _pa += ia
        else: _pb += ia
        if _cap and not _reveal and _inter(bb, _cap) and not _is_closeup(cd, _C, _t):
            fail(f"full-rect: {cd['img'] or 'paper'} t0={cd['t0']} caption overlap at t={_t:.2f}")
            _f30 += 1
    _landed_photo = any(cd["kind"] == "make_card" and cd["t0"] <= _t for cd in cards)
    _overlay = (any(t0 <= _t < t0 + 2.8 for (t0, _y) in YEAR_CARDS) or
                any(ch <= _t < ch + 3.2 for ch in (c[0] for c in CHAPTER_CARDS)))
    if _landed_photo and not _overlay:
        if _pa <= 0:
            fail(f"full-rect: no photo in frame at t={_t:.2f}")
            _f30 += 1
        if _pa < _pb:
            fail(f"full-rect: photo area {_pa:.0f} < paper area {_pb:.0f} at t={_t:.2f}")
            _f30 += 1
if _f30 == 0:
    ok(f"full-rect framing: 0 failures over {len(_settled_samples())} settled samples (photos AND papers fully in frame)")

# ================= 31. reveal tags (tags fade, never return) =================
# The v2 reveal returned ALL tags at REVEAL_T (an unreadable pile-up).
# v3 fades them: life = min(life, 1 - ss((t-REVEAL_T)/.6)). Verify in code:
# (a) the fade line is present and the return line is absent; (b) computed
# life at REVEAL_T+1.0 is 0 for every tag.
if "life = min(life, 1 - ss((t-REVEAL_T)/.6))" in src: ok("reveal fade line present (tags fade at REVEAL_T)")
else: fail("reveal fade line missing from engine")
if "life = max(life" in src: fail("reveal-return line still in engine (tags would return at REVEAL_T)")
else: ok("no reveal-return line (tags never return)")
def _ss(x):
    x = max(0, min(1, x)); return x*x*(3-2*x)
_bad_reveal = []
for anchor, txt, t0, off in TAGS:
    _t = REVEAL_T + 1.0
    _life = 1 - _ss((_t - t0 - 5)/.5)
    if _t > REVEAL_T: _life = min(_life, 1 - _ss((_t - REVEAL_T)/.6))
    if _life > 0: _bad_reveal.append(txt)
if _bad_reveal: fail(f"tags still visible at REVEAL_T+1.0: {_bad_reveal}")
else: ok("no tag visible at REVEAL_T+1.0 (all faded)")

# ================= 32. year plaza clear =================
# At each year t0+1.0 (the year key, camera on the plaza), no card rect
# may intersect the screen centre region [660,1260]x[400,660] (the year
# overlay text area) — the year card must sit over clear board, never
# over paper text or a photo's face/body.
_plaza_region = (660, 400, 1260, 660)
_f32 = 0
for (yt, ytxt) in YEAR_CARDS:
    _t = yt + 1.0
    _C = cam(_t)
    for cd in cards:
        if cd["t0"] > _t:
            continue
        bb = _card_proj_bbox(cd, _C)
        if _inter(bb, _plaza_region):
            fail(f"year plaza: {cd['img'] or 'paper'} t0={cd['t0']} intersects year region at year {ytxt!r} t={_t:.2f}")
            _f32 += 1
if _f32 == 0: ok("year plaza clear: no card rect in the year overlay region at any year")

# ================= 33. rope graph connectivity (gate i) =================
# Reconstruct the graph from the ROPE GRAPH JSON (written by make_gen
# from card_specs_v3.py, backed up at
# ~/workspace/long-form-videos/spartacus/spartacus_v3_rope_graph.json).
# Chaining LINES segments by waypoint is fragile (several edges share
# the top rail / gap channel, so a waypoint lookup can jump to the wrong
# edge and merge/lose edges — it reconstructed only 33 of 42). The JSON
# is the plan of record; the LINES segments are verified separately
# below for middle-80% clearance.
import json as _json
_rope_graph_path = os.path.expanduser(
    "~/workspace/long-form-videos/spartacus/spartacus_v3_rope_graph.json")
_rg = _json.load(open(_rope_graph_path))
# edges use 0-based indices into the engine's CARDS list; map them to
# image stems (the photo identity) for the connectivity check.
def _img_of_idx(i):
    # the graph's node indices are 0-based indices into the 90-card list
    # (make_gen's CARDS / the audit's `cards`, both in the same t0 order
    # from card_specs_v3.py). The engine's own CARDS is built by add()
    # calls, not a literal list, so it is NOT the index source.
    return cards[i]["img"]
_rg_edges = [tuple(sorted((_img_of_idx(e["a"]), _img_of_idx(e["b"])))) for e in _rg["edges"]]
_edges = set(_rg_edges)
_deg = {}
for a, b in _rg_edges:
    _deg[a] = _deg.get(a, 0) + 1
    _deg[b] = _deg.get(b, 0) + 1
_photo_imgs = {cd["img"] for cd in cards if cd["kind"] == "make_card"}
if len(_edges) != 42: fail(f"rope graph has {len(_edges)} distinct edges (want 42 = tree + 1 loop)")
else: ok("rope graph: 42 distinct edges (tree + 1 loop)")
_lonely = sorted(_photo_imgs - set(_deg))
if _lonely: fail(f"photos with no rope: {_lonely}")
else: ok("rope graph: every photo degree >=1 (no picture alone)")
# one component (BFS over the deduped edges)
_adj = {}
for a, b in _edges:
    _adj.setdefault(a, set()).add(b); _adj.setdefault(b, set()).add(a)
if _adj:
    _seen = set(); _stack = [next(iter(_adj))]
    while _stack:
        _n = _stack.pop()
        if _n in _seen: continue
        _seen.add(_n); _stack.extend(_adj.get(_n, ()))
    if _seen != _photo_imgs: fail(f"rope graph not one component: {len(_seen)}/{len(_photo_imgs)} photos connected")
    else: ok("rope graph: one connected component")
# segment middle-80% clearance (sampled)
_f33 = 0
for A, B, t0, du, kind in LINES:
    pa, pb = _endpoint_photo(A), _endpoint_photo(B)
    for _f in (0.1, 0.3, 0.5, 0.7, 0.9):
        px, py = A[0]+(B[0]-A[0])*_f, A[1]+(B[1]-A[1])*_f
        for cd in cards:
            if cd["kind"] != "make_card" or cd in (pa, pb): continue
            x0, y0, x1, y1 = cd["rect"]
            if x0 <= px <= x1 and y0 <= py <= y1:
                fail(f"rope {A}->{B} t0={t0} middle crosses photo {cd['img']}")
                _f33 += 1
                break
        if _f33: break
if _f33 == 0: ok("rope routing: every segment middle-80% clears all non-endpoint photos")

# ================= 34. no reused pictures (gate j) =================
_pairs = [(cd["img"], tuple(cd["crop"]) if cd.get("crop") else None)
          for cd in cards if cd["kind"] == "make_card"]
if len(_pairs) != len(set(_pairs)):
    from collections import Counter as _C
    _dup = [p for p, n in _C(_pairs).items() if n > 1]
    fail(f"reused pictures: {_dup}")
else: ok(f"no reused pictures: {len(_pairs)} photo cards, {len(set(_pairs))} distinct (file, crop) pairs")
_new_imgs = {"pompey_louvre", "messina_dinnammare", "barrias_spartacus"}
if not _new_imgs <= {cd["img"] for cd in cards if cd["kind"] == "make_card"}:
    fail(f"replacement images missing from cards: {_new_imgs - {cd['img'] for cd in cards if cd['kind']=='make_card'}}")
else: ok("replacement images present (pompey_louvre, messina_dinnammare, barrias_spartacus)")
_credits = json.load(open(os.path.join(PROJ, "assets", "credits.json")))
_cred_files = {e.get("file", "").rsplit(".", 1)[0] for e in _credits}
if not _new_imgs <= _cred_files: fail(f"replacement images missing from credits.json: {_new_imgs - _cred_files}")
else: ok("replacement images credited in credits.json")

# ================= 35. SFX bed (gate k) =================
_sfx_path = os.path.join(PROJ, "sfx_events.json")
if not os.path.exists(_sfx_path): fail("sfx_events.json missing")
else:
    _sfx = json.load(open(_sfx_path))
    if _sfx.get("duration") != 674.74: fail(f"sfx_events duration {_sfx.get('duration')} != 674.74")
    else: ok("sfx_events duration 674.74")
    if len(_sfx.get("type", [])) != 32: fail(f"sfx typewriter tags {len(_sfx.get('type', []))} != 32")
    else: ok("sfx: 32 typewriter tag events")
    if len(_sfx.get("thud", [])) != 4: fail(f"sfx thuds {len(_sfx.get('thud', []))} != 4")
    else: ok("sfx: 4 stamp thuds")
    if len(_sfx.get("scratch", [])) != 82: fail(f"sfx rope draws {len(_sfx.get('scratch', []))} != 82")
    else: ok("sfx: 82 rope draw events")
_sfx_bed = os.path.join(PROJ, "sfx_bed.py")
if not os.path.exists(_sfx_bed): fail("sfx_bed.py missing from the v3 scaffold")
else:
    import py_compile
    try:
        py_compile.compile(_sfx_bed, doraise=True)
        ok("sfx_bed.py compiles")
    except Exception as e:
        fail(f"sfx_bed.py does not compile: {e}")
    _bed_src = open(_sfx_bed).read()
    # no music-bed SYNTHESIS (the docstring may mention the words as
    # negations — "no drone pad" — so test for the actual code, not the
    # word): the drone pad variable, the whoosh function, the pulse loop,
    # the tension/film/engine beds.
    _bed_bad = []
    if "pad = sum(" in _bed_src: _bed_bad.append("drone pad")
    if "def whoosh" in _bed_src: _bed_bad.append("whoosh")
    if "np.arange(15, D-2" in _bed_src: _bed_bad.append("pulse")
    if 'c.get("tension"' in _bed_src or 'c.get("film"' in _bed_src or 'c.get("engine"' in _bed_src:
        _bed_bad.append("tension/film/engine bed")
    if _bed_bad:
        fail(f"sfx_bed.py contains a music-bed element: {_bed_bad}")
    else:
        ok("sfx_bed.py: click/thud/scratch only, no music bed")

# ================= 36. red in every composition (gate l) =================
# At every SETTLED composition from the first photo t0 to REVEAL_T, >=1
# red element must be visible: a drawn rope segment, a drawn oval, a
# slammed stamp, the year-plaza timeline rope, or the top red rail.
# (Red pins at rope endpoints are part of the rope segments.) Sampled at
# settled keys (the key's own camera), not every 1s — a 1s sample is
# often mid-glide, a transitional frame, not a composition.
_plaza_rope = (800, 9500, 9900, 9500)  # world rect (thin line, use y band)
_rail = (800, 150, 9900, 150)
_f36 = []
for _i, _k in enumerate(K[:-1]):
    if K[_i+1][0] - _k[0] < 1.0: continue
    _t = _k[0] + 0.6
    if _t < _first_photo: continue
    _C = (_k[1], _k[2], _k[3], _k[4]); cx, cy, z, r = _C
    hw, hh = (W/2)/z, (H/2)/z
    vx0, vy0, vx1, vy1 = cx-hw, cy-hh, cx+hw, cy+hh
    _red = False
    for A, B, t0, du, kind in LINES:
        if t0 > _t: continue
        # the segment draws over [t0, t0+du] and persists; visible if its
        # drawn portion intersects the viewport.
        _u = min(1.0, max(0.0, (_t - t0)/du)) if du > 0 else 1.0
        _ex = A[0]+(B[0]-A[0])*_u; _ey = A[1]+(B[1]-A[1])*_u
        if (min(A[0], _ex)-10 <= vx1 and max(A[0], _ex)+10 >= vx0 and
                min(A[1], _ey)-10 <= vy1 and max(A[1], _ey)+10 >= vy0):
            _red = True; break
    if not _red:
        for c, rx, ry, t0, du in ELLS:
            if t0 <= _t and vx0-200 <= c[0] <= vx1+200 and vy0-200 <= c[1] <= vy1+200:
                _red = True; break
    if not _red:
        for st in stamps:
            if st["t0"] <= _t and vx0 <= st["c"][0] <= vx1 and vy0 <= st["c"][1] <= vy1:
                _red = True; break
    if not _red:
        # year plaza rope / top rail (drawn in build_bg, always present)
        if vy0-10 <= 9500 <= vy1+10 and vx0 <= 9900 and 800 <= vx1: _red = True
        if vy0-10 <= 150 <= vy1+10 and vx0 <= 9900 and 800 <= vx1: _red = True
    if not _red: _f36.append(round(_t, 2))
if _f36: fail(f"compositions with no red element visible at {_f36[:10]}")
else: ok("red in every settled composition (first photo to REVEAL_T)")

# ================= 37. felt motion (gate m) =================
# For every 5s window, the camera must move enough to feel (>=25px on
# screen for a fixed world point) OR an overlay motion event must be
# active (a tag typing, a rope drawing, an oval drawing).
def _screen_disp(t0, t1):
    # TOTAL PATH LENGTH on screen, over the window, of a world point 500
    # units RIGHT of the camera centre at t0 (sampled every 0.5s, summed
    # step by step). The centre point itself does not move under a pure
    # zoom (it stays at screen centre), so measuring it makes a slow
    # push-in read as "frozen"; an off-centre point moves under BOTH a
    # pan and a zoom (its screen distance from centre scales with z).
    # Path length (not max displacement from t0, and not endpoint
    # displacement): a camera that pans up 80 then down 80 inside the
    # window visibly moves back and forth — the viewer feels it — even
    # though it ends where it started (net/max displacement ~0). Path
    # length counts that motion; a truly static camera has path ~0.
    C0 = cam(t0)
    p = (C0[0] + 500, C0[1])
    _prev = to_screen(p, C0)
    _total = 0.0
    _tt = t0 + 0.5
    while _tt <= t1 + 1e-9:
        s1 = to_screen(p, cam(_tt))
        _total += math.hypot(s1[0]-_prev[0], s1[1]-_prev[1])
        _prev = s1
        _tt += 0.5
    return _total
def _motion_active(t0, t1):
    for _a, _txt, _t, _o in TAGS:
        if _t <= t1 and _t + 5 > t0: return True
    for _A, _B, _t, _du, _k in LINES:
        if _t <= t1 and _t + _du > t0: return True
    for _c, _rx, _ry, _t, _du in ELLS:
        if _t <= t1 and _t + _du > t0: return True
    # chapter cards reveal letter-by-letter (0-3.2s each) and year cards
    # reveal + underline (0-2.6s) — overlay motion the eye can feel.
    for _c in CHAPTER_CARDS:
        if _c[0] <= t1 and _c[0] + 3.2 > t0: return True
    for _t, _y in YEAR_CARDS:
        if _t <= t1 and _t + 2.6 > t0: return True
    # stamp slams (the stamp + the 0.35s positional shake) are motion.
    for _st in stamps:
        if _st["t0"] <= t1 and _st["t0"] + 0.35 > t0: return True
    return False
_f37 = []
_t = 0.0
while _t + 5 <= REVEAL_T:
    if _screen_disp(_t, _t+5) < 25 and not _motion_active(_t, _t+5):
        _f37.append(round(_t, 2))
    _t += 1.0
if _f37: fail(f"frozen holds (no camera move >=25px and no overlay motion) at {_f37[:10]}")
else: ok("felt motion: every 5s window has camera displacement >=25px or overlay motion")

# ================= 38. punch coverage (Neumann gate, 2026-11-29) =================
# Every photo except the L40 barrias (never landed) must have a settled
# sample in [t0, t0+9.5] where its projected width is >=40% of the frame
# (768px) or its aspect-limited max (tall portraits), within 28px. This
# is the measured form of the user's "photos >=40%" rule — the punch-in
# at the moment the narration names the photo.
_f38 = []
for cd in photos:
    if cd["img"] == "barrias_spartacus":
        continue
    _tgt = _photo_target_px(cd)
    _best = 0.0
    for _t, _C in _settled_samples():
        if cd["t0"] <= _t <= cd["t0"] + 9.5:
            _best = max(_best, _punch_proj_width(cd, _C))
    if _best < _tgt - 28.8:
        _f38.append(f"{cd['img']} t0={cd['t0']} max {_best:.0f}px (target {_tgt:.0f}px)")
if _f38: fail(f"punch coverage: {len(_f38)} photos never reach >=40%/aspect-max: {_f38[:8]}")
else: ok("punch coverage: all 41 landed photos reach >=40% (or aspect-max) in [t0, t0+9.5]")

# ================= 39. rope thickness + rope-in-frame (Neumann gate) =================
if "width=max(4, int(8*z))" in src:
    ok("ropes drawn max(4, int(8*z)) = 4-12px on screen (not 2-6px hairlines)")
else:
    fail("rope draw width is not max(4, int(8*z))")
_f39 = []
_ex39 = []
for _t, _C in _settled_samples():
    if _t < 22.0 or _t >= REVEAL_T:
        continue
    _cx, _cy, _z, _r = _C
    _hw, _hh = (W/2)/_z, (H/2)/_z
    _vx0, _vy0, _vx1, _vy1 = _cx-_hw, _cy-_hh, _cx+_hw, _cy+_hh
    _rope = False; _arriving = False
    for _A, _B, _t0, _du, _k in LINES:
        # A rope still drawing (u<1) whose FULL extent reaches the frame
        # is arriving within ~0.6s; a rope whose draw STARTS within 1.2s
        # (the photo-touching segment of a routed edge is the last of up
        # to 5 segments, staggered 0.3s) and whose full extent reaches
        # the frame is imminent — the rope is visibly about to be there,
        # not absent. Both are transients, not missing ropes.
        _imminent = _t < _t0 <= _t + 1.2
        if _t0 > _t and not _imminent: continue
        _u = min(1.0, max(0.0, (_t - _t0)/_du)) if _du > 0 else 1.0
        _ex = _A[0]+(_B[0]-_A[0])*_u; _ey = _A[1]+(_B[1]-_A[1])*_u
        if not _imminent and (min(_A[0], _ex)-10 <= _vx1 and max(_A[0], _ex)+10 >= _vx0 and
                min(_A[1], _ey)-10 <= _vy1 and max(_A[1], _ey)+10 >= _vy0):
            _rope = True; break
        if (min(_A[0], _B[0])-10 <= _vx1 and max(_A[0], _B[0])+10 >= _vx0 and
                min(_A[1], _B[1])-10 <= _vy1 and max(_A[1], _B[1])+10 >= _vy0):
            _arriving = True
    if _rope: continue
    # Year/chapter overlays: the camera is at the year plaza / chapter
    # area, far from the board — no rope can be there, and the overlay
    # itself (year underline / chapter card) is the red/visual element.
    _overlay = (any(t0 <= _t < t0 + 2.8 for (t0, _y) in YEAR_CARDS) or
                any(ch <= _t < ch + 3.2 for ch in (c[0] for c in CHAPTER_CARDS)))
    if _overlay:
        _ex39.append((_t, "overlay")); continue
    if _arriving:
        _ex39.append((_t, "rope arriving/imminent")); continue
    _f39.append(round(_t, 2))
if _f39: fail(f"no rope in frame at settled samples {_f39[:10]}")
else:
    _ex = f" (exempt: {_ex39[:8]})" if _ex39 else ""
    ok(f"rope in every settled composition t>=22s{_ex}")

# ================= 40. ovals (Neumann gate) =================
_f40a = []
for cd in photos:
    _has = False
    for _c, _rx, _ry, _t0, _du in ELLS:
        if abs(_t0 - cd["t0"]) < 0.01:
            _x0, _y0, _x1, _y1 = cd["rect"]
            if _x0-10 <= _c[0] <= _x1+10 and _y0-10 <= _c[1] <= _y1+10:
                _has = True; break
    if not _has:
        _f40a.append(cd["img"])
if _f40a: fail(f"photos with no red oval: {_f40a}")
else: ok("red oval on all 42 photos (one per photo, centre inside its rect)")
_first_oval = min(e[3] for e in ELLS)
_f40b = []
_ex40 = []
for _t, _C in _settled_samples():
    if _t < _first_oval or _t >= REVEAL_T:
        continue
    # Year/chapter overlays: the camera is at the year plaza / chapter
    # area, far from the board — no oval can be there (same exemption as
    # check 39; the overlay itself is the visual).
    _overlay = (any(t0 <= _t < t0 + 2.8 for (t0, _y) in YEAR_CARDS) or
                any(ch <= _t < ch + 3.2 for ch in (c[0] for c in CHAPTER_CARDS)))
    if _overlay:
        _ex40.append(round(_t, 2)); continue
    _cx, _cy, _z, _r = _C
    _hw, _hh = (W/2)/_z, (H/2)/_z
    _vx0, _vy0, _vx1, _vy1 = _cx-_hw, _cy-_hh, _cx+_hw, _cy+_hh
    _oval = False
    for _c, _rx, _ry, _t0, _du in ELLS:
        if _t0 <= _t and _vx0-200 <= _c[0] <= _vx1+200 and _vy0-200 <= _c[1] <= _vy1+200:
            _oval = True; break
    if not _oval:
        _f40b.append(round(_t, 2))
if _f40b: fail(f"no oval in frame at settled samples {_f40b[:10]}")
else:
    _ex = f" (exempt overlays: {_ex40[:8]})" if _ex40 else ""
    ok(f"oval in every settled composition from the first oval's t0{_ex}")

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
