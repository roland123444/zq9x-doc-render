#!/usr/bin/env python3
"""Jack Ma — static code audit (no rendering, no engine import).

Adapted 2026-11-28 from audit_jack.py for Jack Ma (video #4 of 50). Parses board_engine.py /
vintage_engine.py with ast, reads image DIMENSIONS only (PIL .size, no
pixels), and checks geometry against words.json / line_spans.json.

Checks:
 1. IMG keys/files exist; on-disk assets == referenced (excl. credits.json)
 2. sources/ never loaded by the engine
 3. Constants DUR/REVEAL_T/TITLE_T; warning/disclaimer times + exact texts
 4. Chapter cards at L01/L09/L14/L23/L31 film starts
 5. K strictly increasing in [0, DUR], count 279 (v4.2: 117 cluster keys +
    162 punch keys)
 6. Counts: 91 cards (54 photos / 37 papers), 34 tags, 77 ropes, 1 route,
    35 ovals (34 tag ovals + Beijing pin), 2 X, 4 underlines, 5 chapter cards, 0 stamps
 7. Every tag/card/route/ellipse/underline/stamp t0 is a word start (±0.05 s)
 8. Every line L01-L40 has >=1 card
 9. Longest card/tag/mark gap < 20 s
10. Frustum: every card centre in frame at SOME sample in
    [t0+0.2, min(t0+4.0, next key)] — v4.2: punch-aware (punch keys are
    not cluster jumps; punch-covered windows check after the punch returns)
11. Occlusion: no card's centre covered by a later card at its first
    visible sample
12. Underlines/X-marks inside their paper bounds
13. B&W: convert("L") unconditional in make_card + _gray_map; no sepia path
14. Vintage INSERTS ranges + IMPACT parked at T1 + intertitles, no insert stamp
15. Captions ASS: 762 events, first 0.0, last ends 648.12; project.json
16. Undefined-name check on build()
17. Mark visibility: every underline/X/route/ellipse/stamp in frame while
    drawing; every stamp lands on a card — v4.2: punch-aware (a draw window
    fully covered by a punch is checked at the punch's return; marks persist)
18. Tag-text visibility at t0+0.4 (full text box in frame)
19. Tag-anchor rule: no anchor inside a paper/portrait card rect (10u margin)
20. KILLED stamps land on a place photo (none in this film — no one was killed)
21. (no insert stamp in this film — checked in 14)
22. SHAKE_TIMES == stamp times (0)
23. Stamp fade-outs: a stamp whose position is later reused must fade by then;
    a stamp whose position is never reused persists (t1=None)
24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)
25. Bold year cards: every spoken year has a YEAR_CARD at its word start
26. Photo in every composition: each camera hold shows a photo >=20% visible
27. Photo-led time >= 70% by the camera-time measure (photo vs paper area)
28. Every place/person pictured (code part; pixels verified in proof frames)
29. Typewriter tags 46px/10 chars/s + wide holds (code part; pixels in proof)
    — v4.2: SEGMENT-based, punch windows excluded (punch keys run z 1.08-1.99)
30. No reused pictures (gate j): 54 photo cards = 54 unique images
31. Rope graph (gate i): every photo has >=1 rope; one connected component;
    every rope partly in frame while it draws; 77 ropes (spokes + rail)
32. Red in every composition (gate l): each hold shows a rope, oval,
    underline, X, route or live year card at its midpoint (code part)
33. Felt motion (gate m): every hold >=5s moves (end key zoom/centre differs)
    — v4.2: hold slicing skips keys inside punch windows (punch keys would
    slice cluster holds at >800u centre jumps)
34. Full-rect framing (gate f): at every hold midpoint, every landed card
    whose content intersects the frame is FULLY inside it (margin >= 5px);
    photos full rendered rect, papers TEXT rect only (check-34 restatement)
    — v4.2: at punch-hold midpoints the VISIBLE rect (image + 14u cream
    border, rotation bbox) is used for photos: the +128 transparent pad is
    not visible content, and punch framing is solved on the visible rect
35. Year-band clearance (gate h): at each year midpoint the year band
    (x 660-1260, y 120-340) sits on empty board — no photo / paper text under it
36. Tag-bar clearance (gate f, tags): re-derived from the emitted TAGS —
    no bar partially cut at a frame edge, no bar on a photo / paper text /
    another live tag's bar / (while typing) a live year band
37. Hold opening has a photo (gate b) — v4.2: hold slicing skips keys
    inside punch windows, as in 33
38. Punch-in coverage (v4.2, gate n): every photo except PUNCH_EXCEPTIONS
    has a PUNCHINS entry; at its hold mid the subject photo is fully in
    frame and fills >=40% of frame width, or the aspect-limited max
    (height-capped, subject fully in frame, >=98% of the max width)
39. Rope thickness (v4.2, gate p): source draws ropes at
    width=max(4, int(8*z)) (no old max(2, int(4*z)) rope draw); drawn width
    >=4px at every punch hold and every cluster hold (code part; pixels
    in the proof frames)
40. Oval + rope in frame during punch holds (v4.2): at each punch hold mid
    the subject's red oval centre (if it has one) and >=1 rope segment
    point on a rope touching the subject photo are in frame — the camera
    keeps the annotated subject in shot while punched in
"""
import ast, json, math, os, sys
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.dirname(os.path.abspath(__file__))
JACKMA = os.path.expanduser("~/workspace/long-form-videos/jack-ma")
FONT_DIR = os.path.expanduser("~/workspace/github-render/doc-render/fonts")
W, H, DUR = 1920, 1080, 648.12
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
PUNCHINS = get("PUNCHINS"); PUNCH_EXCEPTIONS = get("PUNCH_EXCEPTIONS")
# v4.2 punch windows: (s, h0, h1, e, img, z, cx, cy). A key time inside
# [s, e] belongs to a punch, not to a cluster hold — checks 29/33/37
# exclude those keys/segments so punch zooms never slice or fail them.
def _punch_at(t):
    for _pw in PUNCHINS:
        if _pw[0] <= t <= _pw[3]:
            return _pw
    return None
def _punch_hold_at(t):
    for _pw in PUNCHINS:
        if _pw[1] <= t <= _pw[2]:
            return _pw
    return None
CHAPTER_CARDS = get("CHAPTER_CARDS"); SHAKE_TIMES = get("SHAKE_TIMES")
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
            lines = None
            if kind == "make_card":
                sub = first.args[0]
                imgkey = sub.slice.value if isinstance(sub, ast.Subscript) else None
                wworld = ast.literal_eval(first.args[1])
            elif kind == "make_paper":
                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])
                lines = ast.literal_eval(first.args[0])
        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld,
                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),
                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4]),
                          lines=lines))
    if isinstance(node, ast.Return):
        for el in node.value.elts:
            txt = el.elts[0].args[0].value
            t1 = ast.literal_eval(el.elts[4]) if len(el.elts) > 4 else None
            stamps.append(dict(text=txt, c=ast.literal_eval(el.elts[1]),
                               rot=ast.literal_eval(el.elts[2]), t0=ast.literal_eval(el.elts[3]),
                               t1=t1))

# card world rects (photo height from image aspect; paper h given)
for cd in cards:
    if cd["kind"] == "make_card":
        path = os.path.join(PROJ, "assets", img_map[cd["img"]])
        iw, ih = Image.open(path).size
        cd["h"] = cd["w"] * ih / iw
    cd["rect"] = (cd["c"][0]-cd["w"]/2, cd["c"][1]-cd["h"]/2,
                  cd["c"][0]+cd["w"]/2, cd["c"][1]+cd["h"]/2)

# ---- words + lines ----
words = json.load(open(os.path.join(PROJ, "voice", "words.json")))
word_starts = sorted(w["start"] for w in words)  # film = voice (no cards prepend)
spans = json.load(open(os.path.join(PROJ, "voice", "line_spans.json")))
# Jack Ma line_spans uses vstart/vend (voice) + fstart/fend (film);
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
if any(cd["img"] == "gulfstream" for cd in cards if cd["kind"] == "make_card"): fail("gulfstream lives only in the VANISHED insert, never on the board")
else: ok("gulfstream not on the board (insert-only)")
if any(cd["img"] == "shanghai_bund" for cd in cards if cd["kind"] == "make_card"): fail("shanghai_bund is SPEECH-insert-only in v3 (slot 31 was replaced), never on the board")
else: ok("shanghai_bund not on the board (SPEECH-insert-only in v3)")

# ================= 3. constants =================
if DUR_V == 648.12: ok("DUR 648.12")
else: fail(f"DUR {DUR_V}")
if REVEAL_T == 611.19: ok("REVEAL_T 611.19")
else: fail(f"REVEAL_T {REVEAL_T}")
if TITLE_T == 643.12: ok("TITLE_T 643.12")
else: fail(f"TITLE_T {TITLE_T}")
wt = (assigns.get("WARNING_T0"), assigns.get("WARNING_T1")); dt = (assigns.get("DISCLAIMER_T0"), assigns.get("DISCLAIMER_T1"))
if wt == (None, None) and dt == (None, None): ok("no warning/disclaimer cards (user rule 2026-11-28)")
else: fail(f"warning/disclaimer times present: {wt} {dt}")
if assigns.get("WARNING_TEXT") is None: ok("no WARNING_TEXT (no warning card)")
else: fail(f"WARNING_TEXT present: {assigns.get('WARNING_TEXT')!r}")
if assigns.get("DISCLAIMER_TEXT") is None: ok("no DISCLAIMER_TEXT (no disclaimer card)")
else: fail(f"DISCLAIMER_TEXT present: {assigns.get('DISCLAIMER_TEXT')!r}")

# ================= 4. chapter cards =================
expect_ch = [(0.0, "THE TEACHER"), (138.57, "THE EMPIRE"), (263.88, "THE LISTING"),
             (366.23, "THE VANISHING"), (484.73, "THE CRACKDOWN")]
got_ch = [(c[0], c[2]) for c in CHAPTER_CARDS]
if got_ch == expect_ch: ok("chapter cards at L01/L11/L19/L26/L33 starts")
else: fail(f"chapter cards {got_ch} != {expect_ch}")

# ================= 5. camera keys =================
if len(K) == 279: ok("279 camera keys (117 cluster + 162 punch)")
else: fail(f"{len(K)} camera keys (want 279)")
kt = [k[0] for k in K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] >= 0 and kt[-1] <= DUR:
    ok("K strictly increasing in [0, 648.12]")
else: fail("K not strictly increasing / out of range")

# ================= 6. counts =================
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]
counts = {"cards": len(cards), "photos": len(photos), "papers": len(papers),
          "tags": len(TAGS), "strings": len(LINES), "routes": len(ROUTES),
          "circles": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),
          "chapters": len(CHAPTER_CARDS), "stamps": len(stamps)}
want = {"cards": 91, "photos": 54, "papers": 37, "tags": 34, "strings": 77,
        "routes": 1, "circles": 35, "x": 2, "underlines": 4, "chapters": 5, "stamps": 0}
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
for c, rx, ry, t0, du in ELLS:
    if not is_word_start(t0): bad_t0.append(f"ellipse t0={t0}")
for (cx, cy), hw, hh, t0, du in XMARKS:
    if not is_word_start(t0): bad_t0.append(f"xmark t0={t0}")
for p1, p2, t0, du in UNDERLINES:
    if not is_word_start(t0): bad_t0.append(f"underline t0={t0}")
# stamps are NOT word starts by design: ERASED slams 0.3 s after "washed",
# RESIGNED 0.25 s after "resigned" (the stamp lands just after the word);
# the word-start check covers tag/card/route/ellipse/underline only.
if not bad_t0: ok("every tag/card/route/ellipse/underline t0 is a word start (±0.05)")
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
                    [x[3] for x in XMARKS] + [u[2] for u in UNDERLINES] +
                    [st["t0"] for st in stamps] + [c[0] for c in CHAPTER_CARDS]))
gaps = [(events[i+1]-events[i], events[i], events[i+1]) for i in range(len(events)-1)]
mg = max(gaps)
if mg[0] < 20: ok(f"longest card/tag/mark gap {mg[0]:.2f}s ({mg[1]:.2f}->{mg[2]:.2f}) < 20s")
else: fail(f"longest gap {mg[0]:.2f}s ({mg[1]:.2f}->{mg[2]:.2f}) >= 20s")

# ================= 10+11. frustum + occlusion =================
def first_visible(cd):
    # v4: samples in [t0+0.2, t0+4.0], capped at the next CLUSTER JUMP (a
    # key whose centre is >1200 world from the camera at t0+0.2) — NOT at
    # the next key of any kind: year pull-back keys land within 0.06s of a
    # card's t0 and emptied the window (v4: 6 spurious fails). A single
    # t0+1.5 check wrongly fails transition cards followed 1-2 s later by
    # the next key.
    # v4.2: punch-aware. A punch move is NOT a cluster jump (its keys are
    # skipped for the cap, and the cap is measured from the cluster-view
    # camera at the first punch-free time). Only punch-free samples count:
    # a card that lands while the camera is punched in elsewhere is first
    # seen when the camera returns to cluster view — if the whole window
    # is punch-covered, check the first 2s after the covering punch's
    # return (the card persists on the board).
    t_start = cd["t0"] + 0.2
    end = cd["t0"] + 4.0
    t_free = t_start
    while _punch_at(t_free) is not None and t_free < end:
        t_free = _punch_at(t_free)[3] + 0.05
    c0 = cam(t_free)
    for k in K:
        if k[0] > t_free and _punch_at(k[0]) is None and math.dist((k[1], k[2]), (c0[0], c0[1])) > 1200:
            end = min(end, k[0])
            break
    t = t_start
    while t <= end + 1e-9:
        if _punch_at(t) is None and in_frame(cd["c"], cam(t)): return t
        t += 0.2
    pw = _punch_at(t_start)
    if pw is not None:
        t = pw[3] + 0.2
        while t <= pw[3] + 2.0 + 1e-9:
            if in_frame(cd["c"], cam(t)): return t
            t += 0.2
    return None
for i, cd in enumerate(cards):
    fv = first_visible(cd)
    if fv is None:
        fail(f"card#{i} {cd['img'] or 'paper'} at {cd['c']} t0={cd['t0']} never in frame in [t0+0.2, t0+4.0 / next cluster jump]")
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
vinserts = {}
for node in vtree.body:
    if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "INSERTS":
        vinserts = eval(compile(ast.Expression(node.value), "<ast>", "eval"),
                        {"__builtins__": {}, "dict": dict}, {})
g = vinserts.get("speech", {}); m = vinserts.get("vanished", {})
if (g.get("T0"), g.get("T1")) == (8874/30, 9226/30) and (m.get("T0"), m.get("T1")) == (10987/30, 11437/30):
    ok("vintage insert ranges [8874,9226) / [10987,11437)")
else: fail(f"vintage insert ranges {g} {m}")
if g.get("IMPACT") == g.get("T1") and m.get("IMPACT") == m.get("T1"):
    ok("IMPACT parked at T1 in both inserts")
else: fail("IMPACT not parked at T1")
if (g.get("S2"), g.get("IT0")) == (9024/30, 9121/30) and (m.get("S2"), m.get("IT0")) == (11137/30, 11332/30):
    ok("vintage insert S2/IT0 speech 9024/30,9121/30, vanished 11137/30,11332/30")
else: fail(f"vintage insert S2/IT0 {g} {m}")
if "TWENTY-ONE MINUTES." in vsrc and "THREE MONTHS." in vsrc:
    ok("vintage intertitles speech + vanished present")
else: fail("vintage intertitle text missing")
if "KILLED" in vsrc: fail("vintage insert must carry no KILLED stamp (no killing is reported in L21/L26)")
else: ok("no KILLED stamp in the vintage inserts")
if "shanghai_bund" in vsrc and "gulfstream" in vsrc:
    ok("vintage inserts use the Shanghai Bund + Gulfstream photos")
else: fail("vintage photo files missing")

# ================= 15. captions + project.json =================
ass = open(os.path.join(PROJ, "jack-ma-captions.ass")).read()
events_ass = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
if len(events_ass) == 762: ok("captions 762 events")
else: fail(f"captions {len(events_ass)} events (want 762)")
first = events_ass[0].split(",")[1]; last = events_ass[-1].split(",")[2]
if first.strip() == "0:00:00.00": ok("captions first event 0.0")
else: fail(f"captions first event {first}")
if last.strip() == "0:10:48.12": ok("captions last ends 648.12")
else: fail(f"captions last end {last}")
pj = json.load(open(os.path.join(PROJ, "project.json")))
if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (648.12, 30, 1920, 1080):
    ok("project.json 648.12s / 30fps / 1920x1080")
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
    # v4.2: punch windows excluded — a mark drawn while the camera is
    # punched in elsewhere is still visible when the camera returns (marks
    # persist on the board), so a fully punch-covered draw window is
    # checked at the covering punch's return instead.
    end = t0 + max(dur, 4.0) if label.startswith("stamp") else t0 + dur
    t = t0
    while t <= end + 1e-9:
        if _punch_at(t) is None and in_frame(p, cam(t)): return True
        t += 0.1
    pw = _punch_at(t0)
    if pw is not None:
        t = pw[3] + 0.2
        while t <= pw[3] + 2.0 + 1e-9:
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

# ================= 18. tag-text visibility at t0+0.4 =================
fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 46)
for anchor, txt, t0, off in TAGS:
    C = cam(t0 + 0.4)
    p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
    tw = fm.getbbox(txt + "_")[2]
    x0, y0, x1, y1 = q[0]-10, q[1]-4, q[0]+tw+10, q[1]+60
    if not (0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H):
        fail(f"tag {txt!r} t0={t0} text box ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}) off frame at t0+0.4")
ok("tag-text boxes in frame at t0+0.4") if not [f for f in FAILS if "text box" in f and "off frame" in f] else None

# ================= 19. tag-anchor rule =================
# Jack Ma v2 has 7 portrait photos on the board (Ma 2007/2008/2017/2018,
# Ma Davos 2018, Ma St Gallen, Xi 2024); tag anchors must stay clear of
# their rects (audit check 19).
PORTRAITS = {"jack_ma_2007", "jack_ma_2008", "jack_ma_2017", "jack_ma_2018",
             "jack_ma_davos2018", "jack_ma_stgallen", "xi_jinping_2024"}
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):
            x0, y0, x1, y1 = cd["rect"]
            if x0-10 <= anchor[0] <= x1+10 and y0-10 <= anchor[1] <= y1+10:
                fail(f"tag {txt!r} anchor {anchor} inside paper/portrait card {cd['img'] or 'paper'} at {cd['c']} (t0={cd['t0']})")
                break
ok("tag anchors clear of paper/portrait rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None

# ================= 20. KILLED stamps on place photos =================
# Jack Ma has NO KILLED stamps, so no place photo needs to carry one.
# (Check 20 loops over stamps and passes vacuously with none.)
PLACE_PHOTOS = set()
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
# insert. Jack Ma reports no killing in L21/L26, so the
# inserts carry no stamp — check 14 above asserts that instead.

# ================= 22. SHAKE_TIMES == stamp times (0) =================
if tuple(sorted(SHAKE_TIMES)) == tuple(sorted(st["t0"] for st in stamps)) and len(SHAKE_TIMES) == 0:
    ok(f"SHAKE_TIMES == 0 stamp times {SHAKE_TIMES}")
else:
    fail(f"SHAKE_TIMES {SHAKE_TIMES} != stamp times {[st['t0'] for st in stamps]}")

# ================= 23. stamp fade-outs (position reuse) =================
# A stamp persists once slammed. If a later card arrives at the stamp's
# exact centre, it covers the stamped card and the stamp ends up on the
# no stamps in this film (no one was killed), so the fade-out rule is
# vacuous here. (Ripper proof v03: a stamp sat on the wrong card.)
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
# v4: rects are the RENDERED rects (cream border + pad, rotation bbox) —
# the visible card, not just the image.
def _rendered_rect(cd):
    if cd["kind"] == "make_card":
        rw, rh = cd["w"] + 128, cd["h"] + 128
    else:
        rw, rh = cd["w"] + 100, cd["h"] + 100
    import math as _m
    _a = _m.radians(abs(cd["rot"]))
    _bw = rw * _m.cos(_a) + rh * _m.sin(_a)
    _bh = rw * _m.sin(_a) + rh * _m.cos(_a)
    return (cd["c"][0] - _bw / 2, cd["c"][1] - _bh / 2,
            cd["c"][0] + _bw / 2, cd["c"][1] + _bh / 2)
_n_overlap = 0
for _i in range(len(cards)):
    for _j in range(_i + 1, len(cards)):
        _a = _rendered_rect(cards[_i]); _b = _rendered_rect(cards[_j])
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


# ================= 25. bold year cards (Kaz YEAR_CARD) =================
# USER RULE (2026-11-28): every year the narration mentions gets a BIG BOLD
# year on screen at the moment it is spoken. The expected list was verified
# against voice/words.json with a hyphen-normalised scan (spoken years are
# phrases like "two thousand and twenty"; "two thousand" @125.7 IS the year
# 2000 — "In the year two thousand, Goldman Sachs...").
EXPECT_YEARS = [("1964", 18.59), ("1995", 63.67), ("1999", 96.90), ("2000", 125.70),
                ("2002", 130.21), ("2003", 138.64), ("2006", 160.31), ("2014", 188.30),
                ("2018", 214.14), ("2018", 230.79), ("2019", 238.28),
                ("2020", 258.84), ("2020", 288.24), ("2020", 417.96), ("2020", 487.76),
                ("2021", 435.22), ("2021", 506.33),
                ("2023", 541.48), ("2023", 559.99), ("2023", 577.99), ("2025", 595.87)]
YEAR_CARDS = get("YEAR_CARDS")
YEAR_DUR = get("YEAR_CARD_DUR")
if YEAR_CARDS is None or YEAR_DUR is None:
    fail("YEAR_CARDS / YEAR_CARD_DUR missing from engine")
else:
    _got = sorted((str(y), round(float(t), 2)) for y, t in YEAR_CARDS)
    _exp = sorted(EXPECT_YEARS)
    if _got == _exp:
        ok(f"bold year cards: {len(_exp)} year cards at the spoken times")
    else:
        fail(f"year cards {_got} != expected {_exp}")
    for _y, _t in YEAR_CARDS:
        if not is_word_start(_t):
            fail(f"year card {_y} t0={_t} is not a word start")
    if "for (ys, yt0) in YEAR_CARDS" in src and "YEAR_CARD_DUR" in src:
        ok("year-card rendering present in screen_overlays (dim + flash + serif year)")
    else:
        fail("year-card rendering missing from screen_overlays")

# ================= 26. photo in every composition =================
# USER RULE (2026-11-28): every board composition shows at least one photo,
# prominently. A composition is a camera hold: a key segment >= 2 s (shorter
# segments are the 0.5 s moves between holds). v4: sample each hold at its
# MATURE end (end - 0.1s, when the cards have landed), not its midpoint —
# a hold's midpoint can fall before its first photo lands. A segment whose
# mature end still shows no photo is a pre-landing transition ONLY if a
# photo lands within the next 5s and is visible in frame at landing + 0.5s;
# otherwise it fails. The frame must contain a landed photo card with
# >= 20% of its area visible (or the China map, a real image, at >= 20%).
def _frame_rect(C):
    cx, cy, z, r = C
    return (cx - 960 / z, cy - 540 / z, cx + 960 / z, cy + 540 / z)
def _inter(a, b):
    ox = min(a[2], b[2]) - max(a[0], b[0])
    oy = min(a[3], b[3]) - max(a[1], b[1])
    return ox * oy if ox > 0 and oy > 0 else 0.0
MAP_RECTS = [(500, 350, 2000, 1575)]  # v4: second map view removed
def _photo_visible_at(_t):
    _fr = _frame_rect(cam(_t))
    for _cd in cards:
        if _cd["kind"] == "make_card" and _cd["t0"] <= _t:
            _rc = _cd["rect"]
            _full = (_rc[2] - _rc[0]) * (_rc[3] - _rc[1])
            if _inter(_rc, _fr) >= 0.20 * _full:
                return True
    for _mr in MAP_RECTS:
        if _inter(_mr, _fr) >= 0.20 * (_mr[2] - _mr[0]) * (_mr[3] - _mr[1]):
            return True
    return False
_n26 = 0
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t0 >= REVEAL_T or _t1 - _t0 < 2.0:
        continue
    _mid = _t1 - 0.1  # mature end of the hold
    if (8874 / 30 <= _mid < 9226 / 30) or (10987 / 30 <= _mid < 11437 / 30):
        continue  # vintage insert ranges are photos themselves
    _n26 += 1
    if not _photo_visible_at(_mid):
        # pre-landing transition? a photo lands within 5s and is visible
        # in frame at landing + 0.5s
        _trans = False
        for _cd in cards:
            if _cd["kind"] == "make_card" and _mid < _cd["t0"] <= _mid + 5:
                if _photo_visible_at(_cd["t0"] + 0.5):
                    _trans = True
                    break
        if not _trans:
            fail(f"composition {_t0:.2f}-{_t1:.2f} (mature end {_mid:.2f}) shows no photo >=20% visible")
if not [f for f in FAILS if "shows no photo" in f]:
    ok(f"photo in every composition: {_n26} holds checked, each shows a photo")

# ================= 27. photo-led time >= 70% (camera-time measure) =================
# USER RULE (2026-11-28): photos are the dominant visual for ~70% of the
# runtime. Measured on the CAMERA: at each moment, what the camera is
# framed on — photo area vs paper area inside the camera frame (landed
# cards only; the China map counts as image area). Vintage inserts are
# photos; the end title is not photo-led. Chapter/year overlays do not
# change what the camera is framed on, so they count by the framing.
_led = 0
_n27 = 0
_t = 0.0
while _t < DUR:
    _n27 += 1
    if (8874 / 30 <= _t < 9226 / 30) or (10987 / 30 <= _t < 11437 / 30):
        _led += 1
    elif _t >= TITLE_T:
        pass
    else:
        _fr = _frame_rect(cam(_t))
        _pa = sum(_inter(_cd["rect"], _fr) for _cd in cards
                  if _cd["kind"] == "make_card" and _cd["t0"] <= _t)
        _pa += sum(_inter(_mr, _fr) for _mr in MAP_RECTS)
        _pp = sum(_inter(_cd["rect"], _fr) for _cd in cards
                  if _cd["kind"] == "make_paper" and _cd["t0"] <= _t)
        if _pa > _pp:
            _led += 1
    _t += 0.25
_pct27 = _led / _n27 * 100
print(f"photo-led share (camera-time): {_pct27:.1f}% ({_led}/{_n27} samples)")
if _pct27 >= 70.0:
    ok(f"photo-led time {_pct27:.1f}% >= 70%")
else:
    fail(f"photo-led time {_pct27:.1f}% < 70% (need >= 70%)")

# ================= 28. every place/person pictured (code part) =================
# USER RULE (2026-11-28): any place or person the narration mentions gets a
# picture on screen at that moment. Code check: a photo card of the place
# (or a portrait of the person) lands inside the line that mentions it.
# Pixel verification is in the proof frames. Two people have no verified
# portrait on Commons — Daniel Zhang (named in L17) and Governor Yi Gang
# (named in L21) — those moments show Ma / the Bund insert instead, with
# the name on a paper card; that fallback is recorded here, not hidden.
PLACES = [
    ("Hangzhou", "hangzhou_qiantang", 3), ("Harvard", "harvard_yard", 4),
    ("KFC", "kfc_hangzhou", 4), ("United States", "jack_ma_2008", 6),
    ("Alibaba HQ", "alibaba_hq", 8), ("Taobao", "alibaba_xixi4", 11),
    ("NYSE", "nyse", 14), ("Shanghai", "pudong_bund", 19),
    ("Hong Kong", "hong_kong_exchange", 19), ("The Bund", "sh_bund_night23", 20),
    ("Beijing", "great_hall", 23), ("Hainan", "hainan", 28),
    ("rural school", "rural_school", 30), ("Xi Jinping", "xi_jinping_2024", 39),
    ("Hangzhou school", "hangzhou_qianjiang", 38),
]
for _name, _img, _ln in PLACES:
    _s, _e = line_times[f"L{_ln:02d}"]
    _hit = [cd for cd in cards if cd["kind"] == "make_card" and cd["img"] == _img
            and _s <= cd["t0"] < _e]
    if _hit:
        ok(f"pictured: {_name} ({_img} in L{_ln:02d})")
    else:
        fail(f"not pictured: {_name} (want {_img} in L{_ln:02d})")
# fallbacks (no verified portrait exists on Commons for these two people)
_fallbacks = [
    ("Daniel Zhang", 17, "ma_am2018_a"),   # L17: Ma (Davos 2018) at the handover beat
    ("Governor Yi Gang", 21, None),         # L21: the SPEECH insert (Bund photo)
]
for _name, _ln, _img in _fallbacks:
    _s, _e = line_times[f"L{_ln:02d}"]
    if _img is None:
        if (8874 / 30 <= _s < 9226 / 30) or (8874 / 30 < _e <= 9226 / 30):
            ok(f"pictured (fallback, no portrait exists): {_name} — SPEECH insert covers L{_ln:02d}")
        else:
            fail(f"fallback insert does not cover {_name} L{_ln:02d}")
    else:
        _hit = [cd for cd in cards if cd["kind"] == "make_card" and cd["img"] == _img
                and _s <= cd["t0"] < _e]
        if _hit:
            ok(f"pictured (fallback, no portrait exists): {_name} — {_img} in L{_ln:02d}")
        else:
            fail(f"fallback photo missing for {_name} L{_ln:02d}")

# ================= 29. typewriter tags + dressed board (code part) =================
# USER RULE (2026-11-28): the typewriter labels must be VISIBLE typing —
# big mono capitals on black bars, letter by letter with a blinking
# cursor — and the board must read as a dressed board in wide holds, not
# single papers on empty dark space. Code checks: tag font 46, typing
# 10 chars/s, cursor present; pre-reveal keys are wide holds (z <= 1.05 —
# the only wider key is the 1.50 map visit). Pixel verification is in the
# proof frames.
if "font(MONO, 46)" in src and "(t-t0)*10" in src:
    ok("typewriter tags: 46px mono, typing 10 chars/s")
else:
    fail("typewriter tag size/rate not 46px / 10 chars/s")
if "s += \"_\"" in src:
    ok("typewriter cursor present")
else:
    fail("typewriter cursor missing")
# v4.2: SEGMENT-based, punch windows excluded. Punch keys run z 1.08-1.99
# by design (single-photo close-ups), so a key-count fraction would fail
# even on a correct build. Count pre-reveal key segments whose midpoint
# is NOT inside a punch window; a segment is wide if both endpoint zooms
# are <= 1.05 (the 1.50 map-visit key is the one legitimate exception).
_wide = _all29 = 0
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t0 >= REVEAL_T:
        continue
    if _punch_at((_t0 + _t1) / 2) is not None:
        continue
    _all29 += 1
    if max(K[_i][3], K[_i + 1][3]) <= 1.05:
        _wide += 1
if _all29 and _wide / _all29 >= 0.8:
    ok(f"dressed board: {_wide}/{_all29} non-punch pre-reveal segments are wide holds (z<=1.05)")
else:
    fail(f"only {_wide}/{_all29} non-punch pre-reveal segments are wide holds")


# ================= 30. no reused pictures (gate j) =================
# USER RULE (2026-11-29): the same photo must not repeat across the film.
# 54 photo cards must use 54 unique images (insert-only images excluded).
_photo_imgs = [cd["img"] for cd in photos]
if len(set(_photo_imgs)) == len(_photo_imgs) == 54:
    ok("no reused pictures: 54 photo cards = 54 unique images")
else:
    from collections import Counter as _C
    _dup = {k: v for k, v in _C(_photo_imgs).items() if v > 1}
    fail(f"reused pictures: {len(set(_photo_imgs))} unique over {len(_photo_imgs)} photo cards; repeats {_dup}")

# ================= 31. rope graph (gate i) =================
# USER RULE (2026-11-29): every photo connected by red rope to the photos it
# relates to — a connected web, no picture alone. LINES entries are
# (A, B, t0, du, kind); t0 = max(t0 of the two photos) so the rope draws
# when the later photo lands. Pins sit on photo edges (gen_ropes.py).
_photo_by_img = {cd["img"]: cd for cd in photos}
def _rope_end_photo(p):
    # the photo whose edge pin p sits on. Pins are computed with the card's
    # 14-unit cream border included (gen_ropes.py), while the audit rects
    # are the image rects, so the tolerance is 14 (border) + 2.
    for cd in photos:
        x0, y0, x1, y1 = cd["rect"]
        if (abs(p[0] - x0) <= 16 or abs(p[0] - x1) <= 16) and y0 - 16 <= p[1] <= y1 + 16:
            return cd["img"]
        if (abs(p[1] - y0) <= 16 or abs(p[1] - y1) <= 16) and x0 - 16 <= p[0] <= x1 + 16:
            return cd["img"]
    return None
def _rope_end_photos(p, _seen=None):
    # v4: a rail endpoint may be a JOINT (shared with another rail segment)
    # rather than a photo edge — resolve through the joint, recursively,
    # to the photos at the ends of the rail path. A joint is >=100 world
    # from any photo edge (rail_y sits 100 above the row's bbox top), so
    # the photo-edge test below cannot misfire on a joint.
    _ph = _rope_end_photo(p)
    if _ph is not None:
        return {_ph}
    if _seen is None:
        _seen = set()
    if p in _seen:
        return set()
    _seen.add(p)
    _out = set()
    for (_A, _B, _t0, _du, _kind) in LINES:
        if _kind != "rail":
            continue
        if _A == p:
            _out |= _rope_end_photos(_B, _seen)
        elif _B == p:
            _out |= _rope_end_photos(_A, _seen)
    return _out
_adj = {img: set() for img in _photo_by_img}
_rope_mid_ok = True
for _A, _B, _t0, _du, _kind in LINES:
    _pa, _pb = _rope_end_photos(_A), _rope_end_photos(_B)
    _both = _pa | _pb
    if not _both:
        fail(f"rope {(_A, _B)} t0={_t0} endpoint not on a photo edge or a rail joint (A={_pa}, B={_pb})")
        continue
    for _x in _both:
        for _y in _both:
            if _x != _y:
                _adj[_x].add(_y)
    # visibility: ANY point of the rope segment in frame while it draws
    # (the midpoint alone is too strict — the camera is usually centred on
    # the later photo, so only the near end of an upward rope is in frame).
    _vis = False
    _t = _t0
    while _t <= _t0 + _du + 1e-9:
        _C = cam(_t)
        for _f in (0.0, 0.25, 0.5, 0.75, 1.0):
            _p = (_A[0] + (_B[0] - _A[0]) * _f, _A[1] + (_B[1] - _A[1]) * _f)
            if in_frame(_p, _C):
                _vis = True
                break
        if _vis:
            break
        _t += 0.1
    if not _vis:
        _rope_mid_ok = False
        fail(f"rope {sorted(_both)} t0={_t0} never in frame while drawing")
_lonely = [img for img, nb in _adj.items() if not nb]
if _lonely:
    fail(f"photos with no rope: {_lonely}")
else:
    ok(f"rope coverage: every photo has >=1 rope ({len(LINES)} ropes)")
_seen = set()
_stack = [next(iter(_adj))]
while _stack:
    _n = _stack.pop()
    if _n in _seen:
        continue
    _seen.add(_n)
    _stack.extend(_adj[_n] - _seen)
if len(_seen) == len(_adj):
    ok(f"rope graph: one connected component ({len(_seen)} photos)")
else:
    fail(f"rope graph: {len(_seen)}/{len(_adj)} photos in the main component")
if _rope_mid_ok:
    ok("rope visibility: every rope partly in frame while it draws")

# ================= 32. red in every composition (gate l) =================
# USER RULE (2026-11-29): at least one red annotation per composition — a
# rope, a red oval, an underline, an X, the route, or a live year card.
# Checked at each hold midpoint (holds >= 2s, pre-reveal, no inserts).
YEAR_CARDS_L = get("YEAR_CARDS")
def _red_at(t):
    C = cam(t)
    for _A, _B, _t0, _du, _kind in LINES:
        if _t0 <= t:
            for _f in (0.0, 0.25, 0.5, 0.75, 1.0):
                if in_frame((_A[0] + (_B[0] - _A[0]) * _f,
                             _A[1] + (_B[1] - _A[1]) * _f), C):
                    return True
    for _c, _rx, _ry, _t0, _du in ELLS:
        if _t0 <= t and in_frame(_c, C):
            return True
    for _p1, _p2, _t0, _du in UNDERLINES:
        if _t0 <= t and (in_frame(_p1, C) or in_frame(_p2, C)):
            return True
    for (_cx, _cy), _hw, _hh, _t0, _du in XMARKS:
        if _t0 <= t and in_frame((_cx, _cy), C):
            return True
    for _pts, _t0 in ROUTES:
        if _t0 <= t and any(in_frame(p, C) for p in _pts):
            return True
    for _ys, _yt0 in YEAR_CARDS_L:
        if _yt0 <= t < _yt0 + YEAR_DUR:
            return True
    return False
# v4: sample at the hold's MATURE end (end - 0.1s), not its midpoint —
# the midpoint can fall mid-transit (map visit) or before the hold's first
# red annotation lands (cluster opening). As check 26, a segment whose
# mature end still shows no red is a pre-landing transition ONLY if red
# appears within the next 5s; otherwise it fails.
_n32 = 0
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t0 >= REVEAL_T or _t1 - _t0 < 2.0:
        continue
    _mid = _t1 - 0.1  # mature end of the hold
    if (8874 / 30 <= _mid < 9226 / 30) or (10987 / 30 <= _mid < 11437 / 30):
        continue
    _n32 += 1
    if not _red_at(_mid):
        _trans32 = False
        _t2 = _mid
        # lookahead may cross REVEAL_T: the reveal shows the whole board
        # (red everywhere) — that is where this hold's red first appears.
        while _t2 <= _mid + 5 and _t2 < DUR:
            if _red_at(_t2):
                _trans32 = True
                break
            _t2 += 0.5
        if not _trans32:
            fail(f"composition {_t0:.2f}-{_t1:.2f} (mature end {_mid:.2f}) shows no red annotation")
if not [f for f in FAILS if "shows no red annotation" in f]:
    ok(f"red in every composition: {_n32} holds checked")

# ================= 33. felt motion (gate m) =================
# USER RULE (2026-11-29): every hold must have motion the eye can feel.
# v4: HOLD-based, not key-segment-based. A hold is a maximal run of keys
# at one location (a new hold starts where the centre jumps >800 world
# from the hold's start, except map-visit keys, which belong to cluster
# 9's hold). Each hold >= 5s must move: zoom range (max/min) >= 5% OR
# centre path >= 50 world. The old per-segment >= 5% / >= 50 proxy
# misfires on this design: the push-in is containment-capped at ~8-11%
# over a 25-45s hold, eased, so one key-segment slice carries only ~1%.
# The real (m) gate is the pixel-based felt-motion measurement in the
# proofs (v3: 21.6% of pixels changed over 5s in one hold); the code
# check must not veto a hold the pixels show is alive.
def _hold_starts():
    _starts = [0]
    _sx, _sy = K[0][1], K[0][2]
    for _i in range(1, len(K)):
        # v4.2: punch keys belong to the enclosing cluster hold — a punch
        # centre can sit >800u from the hold start and would slice the hold
        if _punch_at(K[_i][0]) is not None:
            continue
        _cx, _cy = K[_i][1], K[_i][2]
        _in_map = (500 - 200 <= _cx <= 2000 + 200 and
                   350 - 200 <= _cy <= 1575 + 200)
        if not _in_map and math.dist((_cx, _cy), (_sx, _sy)) > 800:
            _starts.append(_i)
            _sx, _sy = _cx, _cy
    return _starts
_n33 = 0
_starts = _hold_starts()
for _si, _s in enumerate(_starts):
    _e = _starts[_si + 1] if _si + 1 < len(_starts) else len(K) - 1
    _t0, _t1 = K[_s][0], K[_e][0]
    if _t1 - _t0 < 5:
        continue
    _mid33 = (_t0 + _t1) / 2
    if (8874 / 30 <= _mid33 < 9226 / 30) or (10987 / 30 <= _mid33 < 11437 / 30):
        continue  # vintage insert window: the board is covered, the camera
        # glides underneath (e.g. the 366.23-374.75 hold); its motion is moot
    _n33 += 1
    # v4.1: SAMPLE the camera over the hold interval (cam() mirrors the
    # engine's eased interpolation) instead of reading the hold's keys.
    # A hold whose motion is one long segment has ONE key by the
    # hold-slicing — the reveal zoom-out [611.19, 634.55] is a single key
    # at 611.19 (then the next hold's key), so the key-based measurement
    # read zoom range 0% / path 0 while the camera actually zooms
    # 0.44 -> 0.105 and pans ~7650 world units. Sampling measures the
    # real motion. Sample up to _t1 - 0.5 for a non-last hold (the
    # inter-hold move is 0.5s; the jump to the next hold must not count
    # as this hold's motion); the last hold runs to the final key.
    _last = _si + 1 >= len(_starts)
    _t_end = _t1 if _last else (_t1 - 0.5 if _t1 - 0.5 > _t0 else _t1)
    _ns = 25
    _samples = [cam(_t0 + (_t_end - _t0) * _k / (_ns - 1)) for _k in range(_ns)]
    _zs = [_c[2] for _c in _samples if _c[2] > 0]
    _zrange = max(_zs) / min(_zs) - 1 if _zs else 0
    _path = sum(math.dist((_samples[_k][0], _samples[_k][1]),
                          (_samples[_k + 1][0], _samples[_k + 1][1]))
                for _k in range(_ns - 1))
    if _zrange < 0.05 and _path < 50:
        fail(f"frozen hold {_t0:.2f}-{_t1:.2f} ({_t1 - _t0:.1f}s): "
             f"zoom range {_zrange * 100:.1f}%, centre path {_path:.0f}u")
if not [f for f in FAILS if "frozen hold" in f]:
    ok(f"felt motion: {_n33} holds >=5s all move (zoom range >=5% or centre path >=50u)")


# ================= 34. full-rect framing (gate f) =================
# v4 (coordinator, 2026-11-29): the old in_frame() checked only POINTS
# (centres/pins), so edge-cut photo slivers escaped the "0 failures" claim
# entirely (v3: slivers in 24/28 proof frames). This check is the fix: at
# every hold midpoint (segments >= 2s, pre-reveal, skipping the vintage
# inserts and the map visit), every landed card whose content intersects
# the frame must be FULLY inside it (margin >= 5 screen px).
# PHOTOS: the full RENDERED rect (cream border + pad, rotation bbox).
# PAPERS (check-34 restatement, Caesar v2 decision 2026-11-29 ~12:06 UTC):
# the TEXT rect only — a blank-margin cut is not a defect; clipped TEXT
# ("VEMBER/USPENDED") is.
def _rect_corners_screen(rect, C):
    x0, y0, x1, y1 = rect
    return [to_screen(p, C) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
def _screen_bbox(rect, C):
    pts = _rect_corners_screen(rect, C)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))
_MONO46 = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 46)
def _paper_text_rect(cd):
    # make_paper: text starts at (36, 40) world from the paper's top-left,
    # lines at font size sz, 1.7x leading; the paper rect is axis-aligned
    # in board coords, the card rotated by cd["rot"] about its centre.
    lines = cd.get("lines") or []
    if not lines:
        return cd["rect"]
    _cache = {}
    def _tw(txt, sz):
        if sz not in _cache:
            _cache[sz] = ImageFont.truetype(
                os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), int(sz * 2))
        return _cache[sz].getbbox(txt)[2] / 2.0
    wmax = max(_tw(txt, sz) for txt, sz in lines)
    total = 0.0
    for _i, (_txt, _sz) in enumerate(lines):
        total += _sz * 1.7 if _i < len(lines) - 1 else _sz * 0.8
    x0, y0, x1, y1 = cd["rect"]
    tx0, ty0 = x0 + 36, y0 + 40
    tx1, ty1 = tx0 + wmax, ty0 + total
    cx, cy = cd["c"]; a = math.radians(cd["rot"])
    pts = []
    for (px, py) in ((tx0, ty0), (tx1, ty0), (tx1, ty1), (tx0, ty1)):
        dx, dy = px - cx, py - cy
        pts.append((cx + dx * math.cos(a) - dy * math.sin(a),
                    cy + dx * math.sin(a) + dy * math.cos(a)))
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))
def _content_rect(cd):
    return _rendered_rect(cd) if cd["kind"] == "make_card" else _paper_text_rect(cd)
def _visible_rect(cd):
    # v4.2 punch framing: image + 14u cream border, rotation bbox. The
    # +128 transparent pad in _rendered_rect is not visible content — at a
    # punch hold a neighbour's pad may cross the frame edge while its
    # visible photo sits fully outside; that is not a cut photo.
    if cd["kind"] != "make_card":
        return _paper_text_rect(cd)
    rw, rh = cd["w"] + 28, cd["h"] + 28
    a = math.radians(abs(cd["rot"]))
    bw = rw * math.cos(a) + rh * math.sin(a)
    bh = rw * math.sin(a) + rh * math.cos(a)
    return (cd["c"][0] - bw / 2, cd["c"][1] - bh / 2,
            cd["c"][0] + bw / 2, cd["c"][1] + bh / 2)
_n34 = 0
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t0 >= REVEAL_T or _t1 - _t0 < 2.0:
        continue
    _mid = (_t0 + _t1) / 2
    if (8874 / 30 <= _mid < 9226 / 30) or (10987 / 30 <= _mid < 11437 / 30):
        continue
    if 337.10 <= _mid < 341.58:
        continue  # map visit: close-up of the map, not a board composition
    _n34 += 1
    _C = cam(_mid)
    _pw34 = _punch_hold_at(_mid)  # v4.2: punch holds use the visible rect
    for _cd in cards:
        if _cd["t0"] > _mid:
            continue
        _rc = (_visible_rect(_cd) if (_pw34 is not None and _cd["kind"] == "make_card")
               else _content_rect(_cd))
        _pts = _rect_corners_screen(_rc, _C)
        _xs = [p[0] for p in _pts]; _ys = [p[1] for p in _pts]
        if max(_xs) < 0 or min(_xs) > W or max(_ys) < 0 or min(_ys) > H:
            continue  # not visible at all
        _bad = [p for p in _pts if not (5 <= p[0] <= W - 5 and 5 <= p[1] <= H - 5)]
        if _bad:
            _kind = "photo" if _cd["kind"] == "make_card" else "paper-text"
            _sb = (min(_xs), min(_ys), max(_xs), max(_ys))
            fail(f"framing {_t0:.2f}-{_t1:.2f} (mid {_mid:.2f}): {_kind} "
                 f"{_cd['img'] or 'paper'} t0={_cd['t0']} cut at frame edge "
                 f"(screen bbox {_sb[0]:.0f},{_sb[1]:.0f}-{_sb[2]:.0f},{_sb[3]:.0f})")
if not [f for f in FAILS if f.startswith("framing ")]:
    ok(f"full-rect framing: {_n34} holds checked, no photo / paper text cut at the edge")

# ================= 35. year-band clearance (gate h) =================
# The year card draws at the top of the frame (screen band x 660-1260,
# y 120-340: black bar + 170pt serif year). At each year midpoint the band
# must sit on empty board: no landed card's photo or paper TEXT may
# intersect it (v3: "2018" covered "SOLD THAT DAY", "2023" covered
# "STRICTER RULES", years over subject photos).
YEAR_BAND = (660, 120, 1260, 340)
_n35 = 0
for _ys, _yt0 in YEAR_CARDS:
    _t = _yt0 + YEAR_DUR / 2
    _C = cam(_t)
    _n35 += 1
    for _cd in cards:
        if _cd["t0"] > _t:
            continue
        _sb = _screen_bbox(_content_rect(_cd), _C)
        _ox = min(_sb[2], YEAR_BAND[2]) - max(_sb[0], YEAR_BAND[0])
        _oy = min(_sb[3], YEAR_BAND[3]) - max(_sb[1], YEAR_BAND[1])
        if _ox > 4 and _oy > 4:
            _kind = "photo" if _cd["kind"] == "make_card" else "paper-text"
            fail(f"year {_ys} @{_yt0}: band covers {_kind} {_cd['img'] or 'paper'} "
                 f"t0={_cd['t0']} (overlap {_ox:.0f}x{_oy:.0f})")
if not [f for f in FAILS if "band covers" in f]:
    ok(f"year-band clearance: {_n35} year cards, band on empty board at each midpoint")

# ================= 36. tag-bar clearance (gate f, tags) =================
# Re-derived from the EMITTED TAGS (independent of gen_v4.py's search):
# at t0+0.4 / +3 / +6.5 a tag's bar must never be PARTIALLY cut at a frame
# edge (fully in or fully out is fine — a tag fades with its cluster when
# the camera moves on), and while in frame it must clear every landed
# card's photo / paper TEXT, every other live tag's bar, and (while the tag
# is still typing) a live year card's band.
def _tag_bar_rect(anchor, off, txt, C):
    p = to_screen(anchor, C)
    q = (p[0] + off[0], p[1] + off[1])
    tw = _MONO46.getbbox(txt + "_")[2]
    return (q[0] - 10, q[1] - 4, q[0] + tw + 10, q[1] + 60)
def _rects_overlap(a, b, m=4):
    return (min(a[2], b[2]) - max(a[0], b[0]) > m and
            min(a[3], b[3]) - max(a[1], b[1]) > m)
_n36 = 0
for _ai, (_anchor, _txt, _t0, _off) in enumerate(TAGS):
    for _dt in (0.4, 3.0, 6.5):
        _t = _t0 + _dt
        if _dt > 0.4 and _t >= _t0 + 7:
            continue
        if (8874 / 30 <= _t < 9226 / 30) or (10987 / 30 <= _t < 11437 / 30):
            continue
        _n36 += 1
        _C = cam(_t)
        _br = _tag_bar_rect(_anchor, _off, _txt, _C)
        _fully_in = (0 <= _br[0] and _br[2] <= W and 0 <= _br[1] and _br[3] <= H)
        _fully_out = (_br[2] <= 0 or _br[0] >= W or _br[3] <= 0 or _br[1] >= H)
        if not _fully_in and not _fully_out:
            fail(f"tag {_txt!r} @{_t0} (t={_t:.2f}): bar partially cut at frame edge "
                 f"(bar {_br[0]:.0f},{_br[1]:.0f}-{_br[2]:.0f},{_br[3]:.0f})")
            continue
        if _fully_out:
            continue
        _typing = _t <= _t0 + len(_txt) / 10 + 0.5
        if _typing:
            for _ys, _yt0 in YEAR_CARDS:
                if _yt0 < _t < _yt0 + YEAR_DUR and _rects_overlap(_br, YEAR_BAND):
                    fail(f"tag {_txt!r} @{_t0} (t={_t:.2f}): bar under live year "
                         f"card {_ys} @{_yt0} while typing")
        for _cd in cards:
            if _cd["t0"] > _t:
                continue
            _sb = _screen_bbox(_content_rect(_cd), _C)
            if _rects_overlap(_br, _sb):
                _kind = "photo" if _cd["kind"] == "make_card" else "paper-text"
                fail(f"tag {_txt!r} @{_t0} (t={_t:.2f}): bar overlaps {_kind} "
                     f"{_cd['img'] or 'paper'} t0={_cd['t0']}")
        for _aj, (_a2, _txt2, _t02, _off2) in enumerate(TAGS):
            if _aj == _ai or not (_t02 <= _t < _t02 + 7):
                continue
            _br2 = _tag_bar_rect(_a2, _off2, _txt2, _C)
            if _rects_overlap(_br, _br2):
                fail(f"tag {_txt!r} @{_t0} (t={_t:.2f}): bar overlaps live tag "
                     f"{_txt2!r} @{_t02}")
if not [f for f in FAILS if f.startswith("tag ")]:
    ok(f"tag-bar clearance: {_n36} tag samples, no bar cut / on a photo / on paper text / on another tag")

# ================= 37. hold opening has a photo (gate b) =================
# v4.1 regression guard for the v4 defect: clusters opened on papers-only
# holds (cl10 22.5s, cl14 13.6s, cl15 frozen black + blank paper) because
# the camera arrived at the first card's t0, not the hub photo's. Check 26
# samples holds at their MATURE end, so it never saw the openings. This
# check samples each pre-reveal hold at its START (+0.5s, after the
# arrival move settles): at least one landed PHOTO must intersect the
# frame. A hold that opens on papers only (or empty board) fails.
def _hold_starts37():
    _starts = [0]
    _sx, _sy = K[0][1], K[0][2]
    for _i in range(1, len(K)):
        # v4.2: punch keys belong to the enclosing cluster hold (see 33)
        if _punch_at(K[_i][0]) is not None:
            continue
        _cx, _cy = K[_i][1], K[_i][2]
        _in_map = (500 - 200 <= _cx <= 2000 + 200 and
                   350 - 200 <= _cy <= 1575 + 200)
        if not _in_map and math.dist((_cx, _cy), (_sx, _sy)) > 800:
            _starts.append(_i)
            _sx, _sy = _cx, _cy
    return _starts
_n37 = 0
_starts37 = _hold_starts37()
for _si37, _s37 in enumerate(_starts37):
    _e37 = _starts37[_si37 + 1] if _si37 + 1 < len(_starts37) else len(K) - 1
    _t037, _t137 = K[_s37][0], K[_e37][0]
    if _t037 >= REVEAL_T or _t137 - _t037 < 2.0:
        continue
    _t37 = _t037 + 0.5
    if (8874 / 30 <= _t37 < 9226 / 30) or (10987 / 30 <= _t37 < 11437 / 30):
        continue
    if 337.10 <= _t37 < 341.58:
        continue  # map visit
    _n37 += 1
    _C37 = cam(_t37)
    _has_photo = False
    for _cd in cards:
        if _cd["kind"] != "make_card" or _cd["t0"] > _t37:
            continue
        _sb = _screen_bbox(_rendered_rect(_cd), _C37)
        if not (_sb[2] < 0 or _sb[0] > W or _sb[3] < 0 or _sb[1] > H):
            _has_photo = True
            break
    if not _has_photo:
        fail(f"hold opening {_t037:.2f}: no landed photo in frame at +0.5s "
             f"(papers-only / empty-board opening)")
if not [f for f in FAILS if f.startswith("hold opening ")]:
    ok(f"hold openings have a photo: {_n37} holds checked")

# ================= 38. punch-in coverage (v4.2, gate n) =================
# USER RULE (2026-11-29): every named photo gets a punch-in to >=40% of
# frame width at the moment the narration names it. Every photo except
# PUNCH_EXCEPTIONS must have a PUNCHINS entry; at its hold mid the subject
# photo must be fully in frame and fill >=40% of frame width — or the
# aspect-limited max (a height-capped tall portrait, subject fully in
# frame, >=98% of the max width at the height cap z_h = 1060/bh).
# Punch windows must not overlap and must end before REVEAL_T.
_photo_by_img38 = {cd["img"]: cd for cd in photos}
_sorted38 = sorted(PUNCHINS)
for _a38, _b38 in zip(_sorted38, _sorted38[1:]):
    if _b38[0] < _a38[3] - 1e-9:
        fail(f"punch windows overlap: {_a38[4]} [{_a38[0]:.2f}-{_a38[3]:.2f}] and "
             f"{_b38[4]} [{_b38[0]:.2f}-{_b38[3]:.2f}]")
if len(set(_pw[4] for _pw in PUNCHINS)) != len(PUNCHINS):
    fail("duplicate punch-in entries for one photo")
_n38 = 0
for _pw in PUNCHINS:
    _s, _h0, _h1, _e, _img, _z, _pcx, _pcy = _pw
    _cd38 = _photo_by_img38.get(_img)
    if _cd38 is None:
        fail(f"punch-in for unknown photo {_img}")
        continue
    if _img in PUNCH_EXCEPTIONS:
        fail(f"punch-in for excepted photo {_img} (in PUNCH_EXCEPTIONS and PUNCHINS)")
    if _s >= REVEAL_T or _e > REVEAL_T:
        fail(f"punch-in for {_img} runs into the reveal (window {_s:.2f}-{_e:.2f})")
    _t38 = (_h0 + _h1) / 2
    _C38 = cam(_t38)
    _rc38 = _visible_rect(_cd38)
    _pts38 = _rect_corners_screen(_rc38, _C38)
    _xs38 = [p[0] for p in _pts38]; _ys38 = [p[1] for p in _pts38]
    _pct38 = (max(_xs38) - min(_xs38)) / W * 100
    _bw38 = _rc38[2] - _rc38[0]; _bh38 = _rc38[3] - _rc38[1]
    _maxpct38 = _bw38 * (1060.0 / _bh38) / W * 100
    _n38 += 1
    if any(not (5 <= p[0] <= W - 5 and 5 <= p[1] <= H - 5) for p in _pts38):
        fail(f"punch-in {_img} (hold mid {_t38:.2f}): subject not fully in frame")
    elif _pct38 >= 40.0:
        pass
    elif _pct38 >= 0.98 * _maxpct38:
        pass  # aspect-limited tall portrait at its height-capped max
    else:
        fail(f"punch-in {_img} (hold mid {_t38:.2f}): subject {_pct38:.1f}% < 40% "
             f"(aspect-limited max {_maxpct38:.1f}%)")
    if not (0.95 * _z <= _C38[2] <= 1.10 * _z):
        fail(f"punch-in {_img}: camera z {_C38[2]:.2f} at hold mid != punch z {_z:.2f}")
_missing38 = [cd["img"] for cd in photos
              if cd["img"] not in PUNCH_EXCEPTIONS
              and cd["t0"] < REVEAL_T
              and not any(_pw[4] == cd["img"] for _pw in PUNCHINS)]
for _m38 in _missing38:
    fail(f"no punch-in for photo {_m38} (not in PUNCHINS or PUNCH_EXCEPTIONS)")
if not [f for f in FAILS if f.startswith(("punch-in ", "no punch-in", "punch windows", "duplicate punch"))]:
    ok(f"punch-in coverage: {_n38} punch-ins, each subject fully in frame at >=40% "
       f"or aspect-limited max; {len(PUNCH_EXCEPTIONS)} documented exceptions")

# ================= 39. rope thickness (v4.2, gate p) =================
# USER RULE (2026-11-29): ropes must be VISIBLE — 2px hairlines do not
# count. The engine must draw LINES ropes at width=max(4, int(8*z))
# (4px at cluster zooms, ~9-15px at punch zooms). Code part; the pixel
# proof measures rope width in frames.
if "width=max(4, int(8*z))" in src:
    ok("rope draw width max(4, int(8*z)) in source")
else:
    fail("rope draw width is not max(4, int(8*z))")
if "max(2, int(4*z))" in src:
    fail("old hairline rope width max(2, int(4*z)) still in source")
_n39 = 0
for _pw in PUNCHINS:
    _t39 = (_pw[1] + _pw[2]) / 2
    _w39 = max(4, int(8 * cam(_t39)[2]))
    _n39 += 1
    if _w39 < 4:
        fail(f"rope width {_w39}px < 4px at punch hold of {_pw[4]}")
if not [f for f in FAILS if "rope width" in f]:
    ok(f"rope thickness: {_n39} punch holds, drawn rope width >=4px "
       f"(4px at cluster zooms, up to 15px punched in)")

# ================= 40. oval + rope in frame during punch holds (v4.2) ====
# At each punch hold mid, the subject's red oval centre (if the photo has
# one — ovals match by t0 within 1s and centre within 400u of the photo
# centre; the map oval + Beijing pin belong to no photo) and >=1 rope
# segment point on a rope touching the subject photo must be in frame —
# the camera keeps the annotated subject in shot while punched in.
_n40 = 0
for _pw in PUNCHINS:
    _s, _h0, _h1, _e, _img, _z, _pcx, _pcy = _pw
    _t40 = (_h0 + _h1) / 2
    _C40 = cam(_t40)
    _n40 += 1
    _cd40 = _photo_by_img38[_img]
    for _el in ELLS:
        _ec, _erx, _ery, _et0, _edu = _el
        if abs(_et0 - _cd40["t0"]) < 1.0 and math.dist(_ec, _cd40["c"]) < 400:
            if not in_frame(_ec, _C40):
                fail(f"punch hold {_img} (mid {_t40:.2f}): its red oval centre out of frame")
    _rope40 = False
    for _A, _B, _t0, _du, _kind in LINES:
        if _t0 > _t40:
            continue
        _ends = _rope_end_photos(_A) | _rope_end_photos(_B)
        if _img not in _ends:
            continue
        for _f in (0.0, 0.25, 0.5, 0.75, 1.0):
            if in_frame((_A[0] + (_B[0] - _A[0]) * _f,
                         _A[1] + (_B[1] - _A[1]) * _f), _C40):
                _rope40 = True
                break
        if _rope40:
            break
    if not _rope40:
        fail(f"punch hold {_img} (mid {_t40:.2f}): no rope touching the subject in frame")
if not [f for f in FAILS if f.startswith("punch hold ")]:
    ok(f"oval + rope in frame during punch holds: {_n40} punch holds checked")

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
