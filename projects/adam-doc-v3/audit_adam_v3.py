#!/usr/bin/env python3
"""Adam Neumann — static code audit (no rendering, no engine import).

Adapted 2026-11-29 from audit_jack.py for Adam Neumann (video #7 of 50). Parses board_engine.py /
vintage_engine.py with ast, reads image DIMENSIONS only (PIL .size, no
pixels), and checks geometry against words.json / line_spans.json.

Checks:
 1. IMG keys/files exist; on-disk assets == referenced (excl. credits.json)
 2. sources/ never loaded by the engine
 3. Constants DUR/REVEAL_T/TITLE_T; warning/disclaimer times + exact texts
 4. Chapter cards at 6.50/L10/L16/L21/L29 overlay starts (ch1 moved to 6.50 so the 2019 year card is not hidden)
 5. K strictly increasing in [0, DUR], count 47
 6. Counts: 126 cards (58 photos / 68 papers), 75 tags, 0 strings, 0 routes,
    0 circles, 2 X, 3 underlines, 5 chapter cards, 0 stamps
 7. Every tag/card/route/ellipse/underline/stamp t0 is a word start (±0.05 s)
 8. Every line L01-L40 has >=1 card
 9. Longest card/tag/mark gap < 20 s
10. Frustum: every card centre in frame at SOME sample in
    [t0+0.2, min(t0+4.0, next key)]
11. Occlusion: no card's centre covered by a later card at its first
    visible sample
12. Underlines/X-marks inside their paper bounds
13. B&W: convert("L") unconditional in make_card + _gray_map; no sepia path
14. No vintage inserts in this film (stub engine)
15. Captions ASS: 846 events, first 0.0, last ends 725.78; project.json
16. Undefined-name check on build()
17. Mark visibility: every underline/X/route/ellipse/stamp in frame while
    drawing; every stamp lands on a card
18. Tag-text visibility at t0+0.4 (full text box in frame)
19. Tag-anchor rule: no anchor inside a paper/portrait card rect (10u margin)
20. KILLED stamps land on a place photo (none in this film — no one was killed)
21. (no insert stamp in this film — checked in 14)
22. SHAKE_TIMES == stamp times (0)
23. Stamp fade-outs: a stamp whose position is later reused must fade by then;
    a stamp whose position is never reused persists (t1=None)
24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)
25. Bold year cards: YEAR_CARDS == plan, each t0 a word start, SERIF 190 branch in screen_overlays
26. Photo in every composition (camera-time gate b, >=10% of a photo in frame)
27. Photo-led >=70% of runtime (camera-time, 0.25s samples)
28. Every place/person pictured (pic-coverage table, photo inside its line)
29. Typewriter tags (MONO 44 / 10 cps / 60px box) + dressed holds
30. Pixel arrangement (code): C1 full-rect framing, C2 photo>=paper at hold mids, C7 caption band, H year-zone, G wide holds
31. Rope graph: every photo degree>=1, edges valid, no rope crosses a non-endpoint photo, t0 word starts
32. Uniqueness: 58 photo cards use 58 distinct files
33. Reveal fix (no tag returns) + tag bar contrast + red annotation in every hold
34. Felt motion: every hold >=6s pushes >=1.09x
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/adam-doc-v3")
ADAM = os.path.expanduser("~/workspace/long-form-videos/adam-neumann")
FONT_DIR = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/fonts")
W, H, DUR = 1920, 1080, 725.78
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
            elif kind == "make_paper":
                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])
        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld,
                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),
                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4])))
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
    # v3 VISUAL rects (see above).
    _vw = cd["w"] + (128 if cd["kind"] == "make_card" else 100)
    _vh = cd["h"] + (128 if cd["kind"] == "make_card" else 100)
    cd["rect"] = (cd["c"][0]-_vw/2, cd["c"][1]-_vh/2,
                  cd["c"][0]+_vw/2, cd["c"][1]+_vh/2)

CARD_DEP = [38.02, 38.02, 38.02, 38.02, 38.02, 38.02, 69.97, 69.97, 69.97, 69.97, 69.97, 69.97, 101.07, 101.07, 101.07, 101.07, 101.07, 101.07, 125.01, 125.01, 125.01, 125.01, 157.85, 157.85, 157.85, 157.85, 157.85, 157.85, 169.65, 169.65, 204.1, 204.1, 204.1, 204.1, 204.1, 204.1, 229.92, 229.92, 229.92, 229.92, 252.32, 252.32, 252.32, 252.32, 252.32, 280.88, 280.88, 280.88, 280.88, 315.39, 315.39, 315.39, 315.39, 315.39, 315.39, 349.54, 349.54, 349.54, 349.54, 349.54, 373.28, 373.28, 373.28, 373.28, 373.28, 411.97, 411.97, 411.97, 411.97, 411.97, 411.97, 411.97, 456.84, 456.84, 456.84, 456.84, 456.84, 456.84, 456.84, 494.06, 494.06, 494.06, 494.06, 494.06, 494.06, 519.03, 519.03, 519.03, 519.03, 519.03, 519.03, 556.35, 556.35, 556.35, 556.35, 556.35, 556.35, 597.76, 597.76, 597.76, 597.76, 597.76, 597.76, 649.14, 649.14, 649.14, 649.14, 649.14, 649.14, 649.14, 649.14, 685.09, 685.09, 685.09, 685.09, 685.09, 685.09, 685.09, 725.78, 725.78, 725.78, 725.78, 725.78, 725.78, 725.78, 725.78]

# ---- words + lines ----
words = json.load(open(os.path.join(PROJ, "voice", "words.json")))
word_starts = sorted(w["start"] for w in words)  # film = voice (no cards prepend)
spans = json.load(open(os.path.join(PROJ, "voice", "line_spans.json")))
# Adam Neumann line_spans uses vstart/vend (voice) + fstart/fend (film);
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
if "ANeumann" in src: fail("dropped file ANeumann in engine (wrong person, dropped in Phase 1)")
else: ok("no dropped file ANeumann in engine")

# ================= 3. constants =================
if DUR_V == 725.78: ok("DUR 725.78")
else: fail(f"DUR {DUR_V}")
if REVEAL_T == 707.48: ok("REVEAL_T 707.48")
else: fail(f"REVEAL_T {REVEAL_T}")
if TITLE_T == 720.78: ok("TITLE_T 720.78")
else: fail(f"TITLE_T {TITLE_T}")
wt = (assigns.get("WARNING_T0"), assigns.get("WARNING_T1")); dt = (assigns.get("DISCLAIMER_T0"), assigns.get("DISCLAIMER_T1"))
if wt == (None, None) and dt == (None, None): ok("no warning/disclaimer cards (user rule 2026-11-28)")
else: fail(f"warning/disclaimer times present: {wt} {dt}")
if assigns.get("WARNING_TEXT") is None: ok("no WARNING_TEXT (no warning card)")
else: fail(f"WARNING_TEXT present: {assigns.get('WARNING_TEXT')!r}")
if assigns.get("DISCLAIMER_TEXT") is None: ok("no DISCLAIMER_TEXT (no disclaimer card)")
else: fail(f"DISCLAIMER_TEXT present: {assigns.get('DISCLAIMER_TEXT')!r}")

# ================= 4. chapter cards =================
expect_ch = [(6.50, "THE RISE"), (164.24, "THE MONEY"), (277.14, "THE S-1"),
             (369.68, "THE COLLAPSE"), (518.90, "THE AFTERMATH")]
got_ch = [(c[0], c[2]) for c in CHAPTER_CARDS]
if got_ch == expect_ch: ok("chapter cards at 6.50/L10/L16/L21/L29 starts")
else: fail(f"chapter cards {got_ch} != {expect_ch}")

# ================= 5. camera keys =================
if len(K) == 47: ok("47 camera keys")
else: fail(f"{len(K)} camera keys (want 47)")
kt = [k[0] for k in K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] >= 0 and kt[-1] <= DUR:
    ok("K strictly increasing in [0, 725.78]")
else: fail("K not strictly increasing / out of range")

# ================= 6. counts =================
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]
counts = {"cards": len(cards), "photos": len(photos), "papers": len(papers),
          "tags": len(TAGS), "strings": len(LINES), "routes": len(ROUTES),
          "circles": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),
          "chapters": len(CHAPTER_CARDS), "stamps": len(stamps)}
want = {"cards": 126, "photos": 58, "papers": 68, "tags": 75, "strings": 0,
        "routes": 0, "circles": 0, "x": 2, "underlines": 3, "chapters": 5, "stamps": 0}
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
def first_visible(cd, i):
    # samples in [t0+0.2, min(t0+4.0, next key)] — a single t0+1.5 check
    # wrongly fails transition cards followed 1-2 s later by the next key.
    # v3: window ends at the DEPARTURE from the card's own hold
    # (CARD_DEP[i]), not at the next K key.
    _dep = CARD_DEP[i] if i < len(CARD_DEP) else DUR
    end = min(cd["t0"] + 4.0, _dep)
    t = cd["t0"] + 0.2
    while t <= end + 1e-9:
        if in_frame(cd["c"], cam(t)): return t
        t += 0.2
    return None
for i, cd in enumerate(cards):
    fv = first_visible(cd, i)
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
ass = open(os.path.join(PROJ, "adam-neumann-captions.ass")).read()
events_ass = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
if len(events_ass) == 846: ok("captions 846 events")
else: fail(f"captions {len(events_ass)} events (want 846)")
first = events_ass[0].split(",")[1]; last = events_ass[-1].split(",")[2]
if first.strip() == "0:00:00.00": ok("captions first event 0.0")
else: fail(f"captions first event {first}")
if last.strip() == "0:12:05.78": ok("captions last ends 725.78")
else: fail(f"captions last end {last}")
pj = json.load(open(os.path.join(PROJ, "project.json")))
if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (725.78, 30, 1920, 1080):
    ok("project.json 725.78s / 30fps / 1920x1080")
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
fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 44)
for anchor, txt, t0, off in TAGS:
    C = cam(t0 + 0.4)
    p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
    tw = fm.getbbox(txt + "_")[2]
    x0, y0, x1, y1 = q[0]-10, q[1]-4, q[0]+tw+10, q[1]+60
    if not (0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H):
        fail(f"tag {txt!r} t0={t0} text box ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}) off frame at t0+0.4")
ok("tag-text boxes in frame at t0+0.4") if not [f for f in FAILS if "text box" in f and "off frame" in f] else None

# ================= 19. tag-anchor rule =================
# Adam Neumann v3 has 18 portrait-orientation photos on the board;
# tag anchors must stay clear of their rects (audit check 19).
PORTRAITS = {"claure2", "cowork_melbourne", "jpmorgan", "jpmorgan2", "neumann_modi", "neumann_tc2", "neumann_tc5_tight", "neumann_techcrunch", "nyse_floor", "rebekah", "son_2008", "son_2017", "son_2022", "son_2025b", "wework_atlanta", "wework_ba2", "wework_ba3", "wework_santiago"}
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):
            # v3: SPEC rect (the anchor is a pin on the card's edge;
            # the visual rect's pad would swallow it).
            x0, y0, x1, y1 = (cd["c"][0]-cd["w"]/2, cd["c"][1]-cd["h"]/2,
                              cd["c"][0]+cd["w"]/2, cd["c"][1]+cd["h"]/2)
            if x0-10 <= anchor[0] <= x1+10 and y0-10 <= anchor[1] <= y1+10:
                fail(f"tag {txt!r} anchor {anchor} inside paper/portrait card {cd['img'] or 'paper'} at {cd['c']} (t0={cd['t0']})")
                break
ok("tag anchors clear of paper/portrait rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None

# ================= 20. KILLED stamps on place photos =================
# Adam Neumann has NO KILLED stamps, so no place photo needs to carry one.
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
# insert. Adam Neumann has no vintage inserts at all, so the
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

# ================= 25. bold year cards =================
# Every year the narration speaks gets a Kaz YEAR_CARD overlay (SERIF 190)
# at the spoken moment. The engine's YEAR_CARDS must equal the expected
# list (same source of truth as the plan), each t0 a word start, and the
# year branch must be present in screen_overlays (before the chapter
# branch, reverse iteration so the latest year wins an overlap).
EXPECT_YEARS = [(0.62, '2019'), (38.64, '1979'), (75.99, '2008'), (89.37, '2010'), (104.88, '2011'), (156.15, '2019'), (177.3, '2016'), (197.62, '2017'), (211.49, '2018'), (217.53, '2019'), (241.21, '2019'), (262.64, '2016'), (268.61, '2017'), (279.76, '2019'), (295.87, '2018'), (305.15, '2019'), (407.65, '2019'), (525.5, '2021'), (541.81, '2023'), (556.76, '2024'), (576.09, '2022'), (609.62, '2025')]
_YC = get("YEAR_CARDS")
if _YC is not None and [tuple(x) for x in _YC] == [tuple(x) for x in EXPECT_YEARS]:
    ok(f"year cards: {len(EXPECT_YEARS)} YEAR_CARDS match the plan")
else:
    fail(f"YEAR_CARDS {_YC} != expected {EXPECT_YEARS}")
for _t0, _y in EXPECT_YEARS:
    if not is_word_start(_t0):
        fail(f"year card {_y} t0={_t0} is not a word start")
if "YEAR_CARDS" in src and "font(SERIF, 190)" in src and "reversed(YEAR_CARDS)" in src:
    ok("year overlay branch present (SERIF 190, reverse iteration, before chapters)")
else:
    fail("year overlay branch missing from screen_overlays")

# ================= 26. photo in every composition =================
# Camera-time gate (b): at every 1.0s sample from the first photo landing
# and every card t0+0.5, at least one landed photo has >=10% of its area
# inside the visible rect (axis-aligned approx, rotation <=3deg ignored).
def _inter(_a, _b):
    # rects are (x0, y0, x1, y1) — the audit builds cards[].rect as
    # (c[0]-w/2, c[1]-h/2, c[0]+w/2, c[1]+h/2). (An earlier v2 draft used
    # (x0, x1, y0, y1) here, so every intersection came out 0.)
    _x0 = max(_a[0], _b[0]); _x1 = min(_a[2], _b[2])
    _y0 = max(_a[1], _b[1]); _y1 = min(_a[3], _b[3])
    return max(0.0, _x1 - _x0) * max(0.0, _y1 - _y0)
def _vis_rect(_t):
    _cx, _cy, _z, _r = cam(_t)
    return (_cx - 960 / _z, _cy - 540 / _z, _cx + 960 / _z, _cy + 540 / _z)
_first_photo = min(c["t0"] for c in cards if c["kind"] == "make_card")
_test26 = sorted(set([round(float(x), 2) for x in range(int(math.ceil(_first_photo)), int(REVEAL_T) + 1)] +
                      [round(c["t0"] + 0.5, 2) for c in cards if c["t0"] + 0.5 <= REVEAL_T]))
_worst26 = (1.0, None); _fails26 = []
for _t in _test26:
    _vr = _vis_rect(_t)
    _best = 0.0
    for _c in cards:
        if _c["kind"] == "make_card" and _c["t0"] <= _t:
            _rc = _c["rect"]; _area = (_rc[2] - _rc[0]) * (_rc[3] - _rc[1])
            _best = max(_best, _inter(_vr, _rc) / _area)
    if _best < _worst26[0]: _worst26 = (_best, _t)
    if _best < 0.10: _fails26.append((_t, round(_best, 3)))
if not _fails26:
    ok(f"photo in every composition (worst {_worst26[0]*100:.0f}% of a photo in frame at t={_worst26[1]})")
else:
    fail(f"photo missing from composition at {_fails26[:5]}")

# ================= 27. photo-led >= 70% (camera-time) =================
# At each moment, what the camera is framed on: sum the intersection areas
# of landed photo vs paper cards with the visible rect; photo-led if the
# photo area is larger. Sampled every 0.25s over [0, REVEAL_T].
_n27 = 0; _led27 = 0; _t27 = 0.0
while _t27 <= REVEAL_T:
    _vr = _vis_rect(_t27)
    _pa = sum(_inter(_vr, _c["rect"]) for _c in cards if _c["kind"] == "make_card" and _c["t0"] <= _t27)
    _pp = sum(_inter(_vr, _c["rect"]) for _c in cards if _c["kind"] == "make_paper" and _c["t0"] <= _t27)
    _n27 += 1
    if _pa > _pp: _led27 += 1
    _t27 = round(_t27 + 0.25, 2)
_pct27 = 100.0 * _led27 / _n27
if _pct27 >= 70:
    ok(f"photo-led camera-time {_pct27:.1f}% ({_led27}/{_n27} samples, gate >=70%)")
else:
    fail(f"photo-led camera-time {_pct27:.1f}% (<70%)")

# ================= 28. every place/person pictured =================
# Each named place/person maps to a photo card whose t0 falls inside the
# line where the name is spoken (pic-coverage table from the plan).
PIC_COVERAGE = {'Adam Neumann': ['neumann_tc2', 1], 'Masayoshi Son': ['son', 2], 'Rebekah Neumann': ['rebekah', 20], 'Marcelo Claure': ['claure2', 26], 'Andreessen Horowitz': ['a16z', 32], 'Kibbutz Ginosar': ['kibbutz', 3], 'Israeli Navy': ['navy_ship', 4], 'Brooklyn': ['brooklyn_bridge', 5], 'SoHo': ['soho', 6], 'Manhattan': ['manhattan', 6], 'San Francisco': ['wework_sf_interior', 7], 'Denver': ['wework_denver', 7], 'Seoul': ['wework_seoul', 7], 'Bengaluru': ['wework_bengaluru', 9], 'Buenos Aires': ['wework_buenos', 9], 'SoftBank HQ': ['softbank_hq', 10], 'London': ['london', 13], 'Washington DC': ['washington', 13], 'Tel Aviv': ['telaviv3', 13], 'Atlanta': ['wework_atlanta', 30], 'Lord & Taylor / 5th Ave': ['lord_taylor', 14], 'Herzliya': ['wework_herzliya', 14], 'New Delhi': ['neumann_delhi2', 16], 'NYSE trading floor': ['nyse_floor', 17], 'Santiago': ['wework_santiago', 18], 'JPMorgan Chase': ['jpmorgan', 21], 'NYSE (IPO)': ['nyse', 24]}
_fails28 = []
for _ent, (_stem, _li) in sorted(PIC_COVERAGE.items()):
    _hit = [c for c in cards if c["kind"] == "make_card" and c["img"] == _stem]
    if not _hit:
        _fails28.append(f"{_ent}: no photo card for {_stem}"); continue
    _ls, _le = line_times[f"L{_li:02d}"]
    if not any(_ls <= c["t0"] <= _le for c in _hit):
        _fails28.append(f"{_ent}: photo {_stem} not inside L{_li:02d} span")
if not _fails28:
    ok(f"pic-coverage: {len(PIC_COVERAGE)} places/people each have a photo in their line")
else:
    for _m in _fails28: fail(f"pic-coverage: {_m}")

# ================= 29. typewriter tags + dressed holds =================
# (a) Typewriter engineering in the engine source: MONO 44, 10 chars/s,
#     60px tag box (v2 spec — v1 was MONO 30 / 22 cps / 44px, invisible).
if "font(MONO, 44)" in src and "(t-t0)*10" in src and "q[1]+60" in src:
    ok("typewriter tags: MONO 44, 10 chars/s, 60px box in engine")
else:
    fail("typewriter tag rendering not at v2 spec (MONO 44 / 10 cps / 60px box)")
# (b) Dressed holds: at each hold midpoint, >=2 landed cards in the visible
#     rect, OR one photo covering >=15% of the frame (a single portrait
#     filling the frame is dressed, not empty board; a portrait at 16%
#     spans 63% of frame height and is clearly the dominant visual).
HOLDS = [[1.6, 5008.5, 1694.4, 0.339, -2, ['wework_midtown', 'neumann_tc2', 'neumann_techcrunch', 'son']], [38.12, 9854.0, 1407.2, 0.419, 2, ['telaviv', 'kibbutz', 'navy_ship']], [70.07, 14828.0, 1773.9, 0.322, -3, ['kibbutz2', 'brooklyn_bridge', 'cowork_berlin']], [101.17, 19892.0, 1461.8, 0.401, 3, ['soho', 'manhattan', 'wework_denver', 'wework_sf_interior']], [125.11, 24956.0, 1773.9, 0.322, -2, ['wework_seoul', 'neumann_tc3', 'wework_bengaluru']], [157.95, 29562.3, 1289.1, 0.464, 2, ['wework_buenos']], [169.75, 32395.5, 1716.9, 0.334, -3, ['son_2008', 'softbank_hq', 'son_modi']], [204.2, 37299.5, 1421.9, 0.414, 3, ['son_2025', 'neumann_tc4', 'london']], [230.02, 42248.5, 1744.9, 0.328, -2, ['washington', 'telaviv3', 'lord_taylor']], [252.42, 46998.5, 1336.1, 0.445, 2, ['wework_herzliya', 'empty_office']], [280.98, 52142.0, 1681.2, 0.342, -3, ['neumann_delhi2', 'nyse_floor']], [315.49, 56693.0, 1336.1, 0.445, 3, ['wework_santiago', 'neumann_tc5']], [349.64, 61556.5, 1867.6, 0.304, -2, ['son_2017', 'rebekah']], [373.38, 68095.0, 1960.8, 0.288, 2, ['jpmorgan', 'wework_ba2']], [412.07, 73860.0, 1703.4, 0.337, -3, ['neumann_stage', 'nyse', 'son_2025b']], [456.94, 79156.5, 1672.6, 0.344, 3, ['shiodome', 'claure2', 'neumann_modi_full']], [494.16, 84879.0, 1960.8, 0.288, -2, ['cowork_melbourne', 'son_2022']], [519.13, 91089.0, 1668.3, 0.345, 2, ['empty_office2', 'nyse_floor2', 'wework_atlanta']], [556.45, 96359.0, 1694.4, 0.339, -3, ['wework_austin', 'a16z']], [597.86, 102459.4, 2151.5, 0.26, 3, ['kibbutz4', 'bengaluru_skyline', 'wework_umeda']], [649.24, 108906.5, 1948.6, 0.29, -2, ['jpmorgan2', 'wework_office2']], [685.19, 115695.5, 2297.4, 0.242, 2, ['wework_ba3', 'neumann_tc5_tight', 'neumann_modi']]]
_fails29 = []
for _i, (_t0, _cx0, _cy0, _z0, _r0, _stems) in enumerate(HOLDS):
    _end = HOLDS[_i + 1][0] - 0.1 if _i + 1 < len(HOLDS) else 712.21
    _mid = (_t0 + _end) / 2
    _vr = _vis_rect(_mid)
    _ra = (_vr[2] - _vr[0]) * (_vr[3] - _vr[1])  # (x0, y0, x1, y1): (x1-x0)*(y1-y0)
    _cnt = sum(1 for _c in cards if _c["t0"] <= _mid and _inter(_vr, _c["rect"]) > 0)
    _pa = sum(_inter(_vr, _c["rect"]) for _c in cards if _c["kind"] == "make_card" and _c["t0"] <= _mid)
    if _cnt < 2 and _pa / _ra < 0.15:
        _fails29.append((_t0, round(_mid, 2), _cnt, round(_pa / _ra, 2), _stems))
if not _fails29:
    ok(f"dressed holds: 0 failing of {len(HOLDS)}")
else:
    fail(f"dressed holds failing: {_fails29[:5]}")

# ================= 30. pixel arrangement (code) =================
# The planner's pixel check, re-run against the generated engine (v3
# audit-gap fix: the old audit checked only centres/pins, so edge slivers
# and clipped paper text escaped a "0 failures" claim).
# C1 full-rect framing: at every hold mid + every card t0+1.0, every
# visible photo AND paper's FULL RECT inside the frame (60px shrink for
# rotation slack). Skipped during pan windows (a card exiting during a
# 0.6s pan is camera movement, not a composition defect).
# C2 photo>=paper area: at hold mids only (a composition property — a
# card-landing sample catches the transient mid-build moment).
# C7 caption band clear: no card rect overlaps the caption band
# (450,740)-(1470,850) in screen px at any sample.
# H year-zone clear: no card rect and no active tag box in the year zone
# (540,860)-(1380,1055) during a year/chapter overlay window.
# G wide holds: wide holds (z_end<=0.80) show >=min(3, landed photos in
# this hold) photos and >=min(1, landed papers in this hold) at the mid.
LINES30 = [[[3101.5, 806.3], [3101.5, 980.3], 3.81, 1.0, 'rope'], [[3401.5, 1155.3], [4167.0, 1024.1], 8.19, 1.0, 'rope'], [[4717.0, 1024.1], [5345.0, 710.9], 22.98, 1.0, 'rope'], [[5895.0, 710.9], [6638.0, 1275.0], 30.53, 1.0, 'rope'], [[6938.0, 1100.0], [6938.0, 926.0], 33.18, 1.0, 'rope'], [[7353.0, 649.4], [7981.0, 591.1], 38.12, 1.0, 'rope'], [[8396.0, 868.2], [8396.0, 1042.2], 38.64, 1.0, 'rope'], [[8696.0, 1217.2], [9439.0, 1158.0], 49.1, 1.0, 'rope'], [[9854.0, 880.0], [9854.0, 706.0], 56.22, 1.0, 'rope'], [[10154.0, 531.0], [10897.0, 590.1], 57.48, 1.0, 'rope'], [[11312.0, 866.2], [11312.0, 1040.2], 68.54, 1.0, 'rope'], [[11612.0, 1215.2], [12355.0, 1162.0], 70.07, 1.0, 'rope'], [[13185.0, 1162.0], [13813.0, 585.5], 79.36, 1.0, 'rope'], [[14228.0, 856.9], [14228.0, 1030.9], 85.99, 1.0, 'rope'], [[14528.0, 1205.9], [15271.0, 1159.2], 88.36, 1.0, 'rope'], [[15686.0, 882.3], [15686.0, 708.3], 93.22, 1.0, 'rope'], [[15986.0, 533.3], [16715.0, 475.0], 99.92, 1.0, 'rope'], [[17015.0, 650.0], [18434.0, 816.8], 101.17, 1.0, 'rope'], [[18434.0, 816.8], [18434.0, 628.8], 101.97, 1.0, 'rope'], [[18939.0, 489.0], [19567.0, 588.9], 116.63, 1.0, 'rope'], [[20397.0, 588.9], [21025.0, 1124.8], 122.81, 1.0, 'rope'], [[21855.0, 1124.8], [22483.0, 547.5], 125.11, 1.0, 'rope'], [[22898.0, 780.9], [22898.0, 954.9], 127.21, 1.0, 'rope'], [[23198.0, 1129.9], [23941.0, 1158.9], 131.97, 1.0, 'rope'], [[24356.0, 881.8], [24356.0, 707.8], 137.63, 1.0, 'rope'], [[24656.0, 532.8], [25385.0, 475.0], 145.86, 1.0, 'rope'], [[25685.0, 650.0], [27014.0, 813.5], 149.85, 1.0, 'rope'], [[27429.0, 1124.8], [28057.0, 590.6], 157.95, 1.0, 'rope'], [[28472.0, 867.3], [28472.0, 1041.3], 159.57, 1.0, 'rope'], [[30660.0, 746.9], [31288.0, 1124.8], 170.49, 1.0, 'rope'], [[31703.0, 813.5], [33161.0, 650.0], 171.5, 1.0, 'rope'], [[33161.0, 650.0], [33161.0, 824.0], 181.5, 1.0, 'rope'], [[33576.0, 1098.7], [34190.0, 1275.0], 182.24, 1.0, 'rope'], [[34490.0, 1100.0], [34490.0, 940.0], 200.3, 1.0, 'rope'], [[34790.0, 765.0], [35404.0, 590.8], 204.2, 1.0, 'rope'], [[36234.0, 590.8], [36862.0, 1158.9], 204.69, 1.0, 'rope'], [[37277.0, 881.8], [37277.0, 707.8], 215.56, 1.0, 'rope'], [[37577.0, 532.8], [38320.0, 529.1], 229.36, 1.0, 'rope'], [[38757.5, 744.2], [40238.0, 882.4], 230.02, 1.0, 'rope'], [[40653.0, 1159.2], [41281.0, 590.6], 230.99, 1.0, 'rope'], [[41696.0, 867.3], [41696.0, 1041.3], 238.77, 1.0, 'rope'], [[41996.0, 1216.3], [42739.0, 1068.5], 243.24, 1.0, 'rope'], [[43474.0, 1068.5], [44088.0, 475.0], 247.83, 1.0, 'rope'], [[44388.0, 650.0], [45669.5, 778.6], 252.42, 1.0, 'rope'], [[46037.0, 1107.3], [46665.0, 625.2], 259.87, 1.0, 'rope'], [[47080.0, 936.5], [48409.0, 1100.0], 262.91, 1.0, 'rope'], [[48409.0, 1100.0], [48409.0, 940.0], 268.86, 1.0, 'rope'], [[50833.0, 685.9], [51447.0, 1275.0], 283.29, 1.0, 'rope'], [[51747.0, 1100.0], [51747.0, 940.0], 286.68, 1.0, 'rope'], [[52047.0, 765.0], [52647.0, 475.0], 296.17, 1.0, 'rope'], [[52947.0, 650.0], [52947.0, 810.0], 301.66, 1.0, 'rope'], [[53247.0, 985.0], [53861.0, 1059.5], 303.39, 1.0, 'rope'], [[54461.0, 1059.5], [55089.0, 726.5], 315.49, 1.0, 'rope'], [[55639.0, 726.5], [56253.0, 1275.0], 316.31, 1.0, 'rope'], [[56553.0, 1100.0], [56553.0, 940.0], 324.06, 1.0, 'rope'], [[56853.0, 765.0], [57467.0, 590.6], 330.48, 1.0, 'rope'], [[57882.0, 867.3], [57882.0, 1041.3], 335.18, 1.0, 'rope'], [[58182.0, 1216.3], [58911.0, 1275.0], 349.53, 1.0, 'rope'], [[59211.0, 1100.0], [60425.0, 972.1], 349.64, 1.0, 'rope'], [[60425.0, 972.1], [61639.0, 1100.0], 350.35, 1.0, 'rope'], [[61939.0, 1275.0], [62553.0, 784.9], 360.38, 1.0, 'rope'], [[62988.0, 784.9], [63602.0, 1275.0], 361.41, 1.0, 'rope'], [[66046.0, 800.9], [66660.0, 1275.0], 378.01, 1.0, 'rope'], [[66960.0, 1100.0], [66960.0, 940.0], 383.86, 1.0, 'rope'], [[67260.0, 765.0], [67860.0, 475.0], 388.79, 1.0, 'rope'], [[68460.0, 475.0], [69074.0, 1015.6], 395.74, 1.0, 'rope'], [[69674.0, 1015.6], [70288.0, 475.0], 399.61, 1.0, 'rope'], [[70588.0, 650.0], [70588.0, 810.0], 406.32, 1.0, 'rope'], [[70888.0, 985.0], [71502.0, 1159.3], 412.07, 1.0, 'rope'], [[71917.0, 882.7], [71917.0, 708.7], 415.3, 1.0, 'rope'], [[72217.0, 533.7], [73075.0, 475.0], 426.03, 1.0, 'rope'], [[73375.0, 650.0], [73375.0, 824.0], 427.85, 1.0, 'rope'], [[73790.0, 1101.1], [74404.0, 1275.0], 435.57, 1.0, 'rope'], [[74704.0, 1100.0], [74704.0, 940.0], 446.0, 1.0, 'rope'], [[75004.0, 765.0], [75618.0, 709.6], 449.87, 1.0, 'rope'], [[76218.0, 709.6], [76846.0, 1135.5], 456.94, 1.0, 'rope'], [[77261.0, 835.1], [77261.0, 661.1], 462.0, 1.0, 'rope'], [[77561.0, 486.1], [78304.0, 734.0], 468.75, 1.0, 'rope'], [[78904.0, 734.0], [79518.0, 1275.0], 471.5, 1.0, 'rope'], [[79818.0, 1100.0], [79818.0, 940.0], 476.44, 1.0, 'rope'], [[80118.0, 765.0], [80732.0, 650.7], 487.53, 1.0, 'rope'], [[81099.5, 987.4], [82381.0, 1100.0], 493.35, 1.0, 'rope'], [[82681.0, 1275.0], [83295.0, 807.4], 494.16, 1.0, 'rope'], [[84035.0, 807.4], [84649.0, 1275.0], 495.46, 1.0, 'rope'], [[84949.0, 1100.0], [84949.0, 940.0], 502.01, 1.0, 'rope'], [[85249.0, 765.0], [85849.0, 475.0], 509.74, 1.0, 'rope'], [[86449.0, 475.0], [87063.0, 1043.8], 510.44, 1.0, 'rope'], [[89228.5, 970.2], [90709.0, 1100.0], 522.54, 1.0, 'rope'], [[90709.0, 1100.0], [90709.0, 926.0], 536.91, 1.0, 'rope'], [[91124.0, 651.3], [91738.0, 475.0], 538.98, 1.0, 'rope'], [[92038.0, 650.0], [92038.0, 810.0], 540.6, 1.0, 'rope'], [[92338.0, 985.0], [92952.0, 977.0], 553.1, 1.0, 'rope'], [[93387.0, 977.0], [94015.0, 625.2], 556.45, 1.0, 'rope'], [[94430.0, 936.5], [95759.0, 1100.0], 558.52, 1.0, 'rope'], [[95759.0, 1100.0], [95759.0, 940.0], 566.81, 1.0, 'rope'], [[96059.0, 765.0], [96673.0, 625.2], 577.93, 1.0, 'rope'], [[97088.0, 936.5], [98417.0, 1100.0], 580.39, 1.0, 'rope'], [[98417.0, 1100.0], [98417.0, 940.0], 596.43, 1.0, 'rope'], [[98717.0, 765.0], [99331.0, 588.0], 597.86, 1.0, 'rope'], [[99746.0, 862.1], [99746.0, 1036.1], 606.31, 1.0, 'rope'], [[100046.0, 1211.1], [100789.0, 1224.3], 611.77, 1.0, 'rope'], [[101226.5, 1012.6], [101226.5, 838.6], 613.2, 1.0, 'rope'], [[101526.5, 663.6], [102278.0, 475.0], 620.06, 1.0, 'rope'], [[102578.0, 650.0], [103907.0, 813.5], 627.65, 1.0, 'rope'], [[103907.0, 813.5], [105236.0, 650.0], 630.0, 1.0, 'rope'], [[105236.0, 650.0], [105236.0, 810.0], 638.46, 1.0, 'rope'], [[105536.0, 985.0], [106136.0, 1275.0], 646.66, 1.0, 'rope'], [[106736.0, 1275.0], [107350.0, 732.6], 649.24, 1.0, 'rope'], [[107900.0, 732.6], [108514.0, 1275.0], 656.94, 1.0, 'rope'], [[108814.0, 1100.0], [108814.0, 940.0], 663.47, 1.0, 'rope'], [[109114.0, 765.0], [109728.0, 681.5], 667.01, 1.0, 'rope'], [[110463.0, 681.5], [111077.0, 1275.0], 673.05, 1.0, 'rope'], [[111377.0, 1100.0], [111377.0, 940.0], 678.72, 1.0, 'rope'], [[111677.0, 765.0], [112277.0, 475.0], 684.84, 1.0, 'rope'], [[112877.0, 475.0], [113491.0, 1015.7], 685.19, 1.0, 'rope'], [[114091.0, 1015.7], [114719.0, 726.5], 691.11, 1.0, 'rope'], [[115319.0, 726.5], [115933.0, 1275.0], 694.88, 1.0, 'rope'], [[116233.0, 1100.0], [116233.0, 940.0], 696.22, 1.0, 'rope'], [[116533.0, 765.0], [117147.0, 682.4], 708.6, 1.0, 'rope'], [[117747.0, 682.4], [118361.0, 1275.0], 711.12, 1.0, 'rope'], [[118661.0, 1100.0], [118661.0, 940.0], 725.04, 1.0, 'rope'], [[3101.5, 150], [30337.5, 150], 169.75, 1.0, 'rail'], [[30337.5, 150], [50328.0, 150], 280.98, 1.0, 'rail'], [[50328.0, 150], [65681.0, 150], 373.38, 1.0, 'rail'], [[65681.0, 150], [89228.5, 150], 519.13, 1.0, 'rail'], [[3101.5, 150], [3101.5, 250], 1.6, 1.0, 'rail'], [[30337.5, 150], [30337.5, 250], 169.75, 1.0, 'rail'], [[50328.0, 150], [50328.0, 250], 280.98, 1.0, 'rail'], [[65681.0, 150], [65681.0, 250], 373.38, 1.0, 'rail'], [[89228.5, 150], [89228.5, 250], 519.13, 1.0, 'rail']]
ELLS30 = [[[4442.0, 859.3], 192.5, 205.9, 8.19, 1.2], [[5620.0, 552.1], 192.5, 198.4, 22.98, 1.2], [[6938.0, 538.7], 290.5, 138.3, 33.18, 1.2], [[24356.0, 1048.1], 290.5, 138.6, 131.97, 1.2], [[30337.5, 573.7], 225.7, 216.4, 169.75, 1.2], [[32953.5, 1043.7], 290.5, 137.3, 181.5, 1.2], [[35819.0, 480.1], 290.5, 138.4, 204.2, 1.2], [[37277.0, 1048.1], 290.5, 138.6, 204.69, 1.2], [[50580.5, 611.5], 353.5, 185.9, 280.98, 1.2], [[57882.0, 480.0], 290.5, 138.3, 330.48, 1.2], [[60425.0, 511.4], 210.0, 164.5, 349.64, 1.2], [[62770.5, 596.5], 152.2, 235.4, 360.38, 1.2], [[71709.5, 1076.4], 290.5, 138.3, 412.07, 1.2], [[75918.0, 551.4], 210.0, 197.8, 449.87, 1.2], [[78604.0, 566.0], 210.0, 210.0, 468.75, 1.2], [[81305.3, 583.4], 257.2, 168.3, 487.53, 1.2], [[87363.0, 887.0], 210.0, 196.1, 510.44, 1.2], [[115019.0, 561.5], 210.0, 206.2, 691.11, 1.2], [[117447.0, 535.0], 210.0, 184.2, 708.6, 1.2]]
HOLDS30 = [[1.6, 5008.5, 1694.4, 0.339, -2, ['wework_midtown', 'neumann_tc2', 'neumann_techcrunch', 'son']], [38.12, 9854.0, 1407.2, 0.419, 2, ['telaviv', 'kibbutz', 'navy_ship']], [70.07, 14828.0, 1773.9, 0.322, -3, ['kibbutz2', 'brooklyn_bridge', 'cowork_berlin']], [101.17, 19892.0, 1461.8, 0.401, 3, ['soho', 'manhattan', 'wework_denver', 'wework_sf_interior']], [125.11, 24956.0, 1773.9, 0.322, -2, ['wework_seoul', 'neumann_tc3', 'wework_bengaluru']], [157.95, 29562.3, 1289.1, 0.464, 2, ['wework_buenos']], [169.75, 32395.5, 1716.9, 0.334, -3, ['son_2008', 'softbank_hq', 'son_modi']], [204.2, 37299.5, 1421.9, 0.414, 3, ['son_2025', 'neumann_tc4', 'london']], [230.02, 42248.5, 1744.9, 0.328, -2, ['washington', 'telaviv3', 'lord_taylor']], [252.42, 46998.5, 1336.1, 0.445, 2, ['wework_herzliya', 'empty_office']], [280.98, 52142.0, 1681.2, 0.342, -3, ['neumann_delhi2', 'nyse_floor']], [315.49, 56693.0, 1336.1, 0.445, 3, ['wework_santiago', 'neumann_tc5']], [349.64, 61556.5, 1867.6, 0.304, -2, ['son_2017', 'rebekah']], [373.38, 68095.0, 1960.8, 0.288, 2, ['jpmorgan', 'wework_ba2']], [412.07, 73860.0, 1703.4, 0.337, -3, ['neumann_stage', 'nyse', 'son_2025b']], [456.94, 79156.5, 1672.6, 0.344, 3, ['shiodome', 'claure2', 'neumann_modi_full']], [494.16, 84879.0, 1960.8, 0.288, -2, ['cowork_melbourne', 'son_2022']], [519.13, 91089.0, 1668.3, 0.345, 2, ['empty_office2', 'nyse_floor2', 'wework_atlanta']], [556.45, 96359.0, 1694.4, 0.339, -3, ['wework_austin', 'a16z']], [597.86, 102459.4, 2151.5, 0.26, 3, ['kibbutz4', 'bengaluru_skyline', 'wework_umeda']], [649.24, 108906.5, 1948.6, 0.29, -2, ['jpmorgan2', 'wework_office2']], [685.19, 115695.5, 2297.4, 0.242, 2, ['wework_ba3', 'neumann_tc5_tight', 'neumann_modi']]]
TAGS30 = [[[3101.5, 560.1], 'WEWORK · MIDTOWN', 1.6, [190, 250]], [[2751.5, 1155.3], 'FORTY-SEVEN BILLION', 3.81, [190, 250]], [[4137.0, 1024.1], 'ADAM NEUMANN', 8.19, [-580, 420]], [[5315.0, 710.9], 'ADAM NEUMANN', 22.98, [-350, 420]], [[6938.0, 649.4], 'MASAYOSHI SON', 33.18, [-580, 250]], [[8396.0, 591.1], 'TEL AVIV', 38.12, [190, 250]], [[9854.0, 1158.0], 'KIBBUTZ GINOSAR', 49.1, [190, 420]], [[11312.0, 590.1], 'ISRAELI NAVY', 57.48, [-350, 250]], [[10962.0, 1215.2], 'MIGUEL MCKELVEY', 68.54, [0, 420]], [[12770.0, 1162.0], 'THE COMMUNE', 70.07, [190, 250]], [[14228.0, 585.5], 'BROOKLYN', 79.36, [190, 250]], [[13878.0, 1205.9], 'GREENDESK', 85.99, [190, 250]], [[15686.0, 1159.2], 'THE TENANTS', 88.36, [190, 250]], [[18434.0, 1126.4], 'SOHO', 101.17, [190, -420]], [[18434.0, 489.0], 'MANHATTAN', 101.97, [420, 250]], [[19982.0, 588.9], 'WEWORK · DENVER', 116.63, [190, 420]], [[21440.0, 1124.8], 'SAN FRANCISCO', 122.81, [-350, -250]], [[22898.0, 547.5], 'SEOUL', 125.11, [190, 250]], [[24356.0, 1158.9], 'THE PITCH', 131.97, [190, 250]], [[27014.0, 1124.8], 'BENGALURU', 149.85, [-580, 250]], [[28472.0, 590.6], 'BUENOS AIRES', 157.95, [420, 250]], [[29985.0, 746.9], 'MASAYOSHI SON', 169.75, [190, 420]], [[31703.0, 1124.8], 'SOFTBANK HQ', 170.49, [190, 250]], [[33161.0, 1098.7], 'MASAYOSHI SON', 181.5, [190, 250]], [[34140.0, 1275.0], 'TWELVE MINUTES', 182.24, [-580, 80]], [[34140.0, 765.0], '$4.4 BILLION', 200.3, [-580, 250]], [[35819.0, 590.8], 'MASAYOSHI SON', 204.2, [190, 420]], [[37277.0, 1158.9], 'ADAM NEUMANN', 204.69, [190, -250]], [[36927.0, 532.8], 'THE NEXT ALIBABA', 215.56, [420, 250]], [[38757.5, 529.1], 'LONDON', 229.36, [0, 250]], [[40238.0, 1159.2], 'WASHINGTON', 230.02, [190, 250]], [[41696.0, 590.6], 'TEL AVIV', 230.99, [190, 250]], [[43106.5, 1068.5], 'LORD & TAYLOR', 243.24, [190, 250]], [[45669.5, 1107.3], 'HERZLIYA', 252.42, [190, 420]], [[47080.0, 625.2], 'LOSING MONEY', 259.87, [190, 420]], [[48059.0, 1275.0], '$436 MILLION IN', 262.91, [0, 420]], [[50328.0, 685.9], 'NEW DELHI', 280.98, [190, 420]], [[51397.0, 1275.0], 'THE S-1', 283.29, [190, 250]], [[53831.0, 1059.5], 'THE TRADING FLOOR', 303.39, [-350, 250]], [[55059.0, 726.5], 'SANTIAGO', 315.49, [190, 250]], [[56203.0, 1275.0], '$47 BILLION OWED', 316.31, [190, 420]], [[57532.0, 1216.3], 'THE WORD WE', 335.18, [190, 250]], [[60095.0, 643.0], 'MASAYOSHI SON', 349.64, [-350, 420]], [[61289.0, 1275.0], 'TWENTY VOTES', 350.35, [190, 250]], [[62523.0, 784.9], 'REBEKAH NEUMANN', 360.38, [-350, 250]], [[65286.0, 800.9], 'JPMORGAN CHASE', 373.38, [190, 250]], [[66610.0, 1275.0], 'BELOW TWENTY BILLION', 378.01, [190, 250]], [[69044.0, 1015.6], 'BUENOS AIRES', 395.74, [-350, 250]], [[70238.0, 985.0], 'NEUMANN STEPS DOWN', 406.32, [-580, 250]], [[71917.0, 1159.3], 'ADAM NEUMANN', 412.07, [190, 250]], [[73025.0, 475.0], 'IPO WITHDRAWN', 426.03, [190, 420]], [[73375.0, 1101.1], 'NEW YORK STOCK EXCHANGE', 427.85, [190, 80]], [[75588.0, 709.6], 'MASAYOSHI SON', 449.87, [-350, 420]], [[77261.0, 1135.5], 'SHIODOME · TOKYO', 456.94, [190, 250]], [[76911.0, 486.1], 'SOFTBANK WINS', 462.0, [420, 250]], [[78274.0, 734.0], 'MARCELO CLAURE', 468.75, [-350, 420]], [[81099.5, 650.7], 'ADAM NEUMANN', 487.53, [-350, 420]], [[83265.0, 807.4], 'THE WORKFORCE', 494.16, [-350, 250]], [[87033.0, 1043.8], 'MASAYOSHI SON', 510.44, [-350, 250]], [[89228.5, 642.1], 'THE OFFICES EMPTIED', 519.13, [190, 420]], [[90709.0, 651.3], 'NEW YORK STOCK EXCHANGE', 536.91, [190, 250]], [[91688.0, 985.0], 'BANKRUPT', 540.6, [190, 250]], [[92922.0, 977.0], 'ATLANTA', 553.1, [-350, 250]], [[94430.0, 625.2], 'WEWORK · AUSTIN', 556.45, [190, 420]], [[97088.0, 625.2], 'ANDREESSEN HOROWITZ', 577.93, [0, 420]], [[98067.0, 1275.0], '$350 MILLION FOR FLOW', 580.39, [-350, 420]], [[99746.0, 588.0], 'THE KIBBUTZ DREAM', 597.86, [190, 250]], [[101226.5, 1224.3], 'BENGALURU', 611.77, [190, 250]], [[100876.5, 663.6], 'FLOW: $2.5 BILLION', 613.2, [190, 250]], [[103907.0, 1124.8], 'WEWORK · OSAKA', 627.65, [0, 250]], [[107320.0, 732.6], 'JPMORGAN CHASE', 649.24, [-350, 250]], [[110095.5, 681.5], 'WEWORK OFFICE', 667.01, [190, 420]], [[113461.0, 1015.7], 'BUENOS AIRES', 685.19, [-350, 250]], [[114689.0, 726.5], 'ADAM NEUMANN', 691.11, [-350, 250]], [[117117.0, 682.4], 'ADAM NEUMANN', 708.6, [-350, 250]]]
YEARS30 = [(0.62, '2019'), (38.64, '1979'), (75.99, '2008'), (89.37, '2010'), (104.88, '2011'), (156.15, '2019'), (177.3, '2016'), (197.62, '2017'), (211.49, '2018'), (217.53, '2019'), (241.21, '2019'), (262.64, '2016'), (268.61, '2017'), (279.76, '2019'), (295.87, '2018'), (305.15, '2019'), (407.65, '2019'), (525.5, '2021'), (541.81, '2023'), (556.76, '2024'), (576.09, '2022'), (609.62, '2025')]
CHAPTERS30 = [[6.5, 9.5, 'THE RISE', 'NEW YORK · 2010'], [164.24, 167.24, 'THE MONEY', 'TOKYO · 2016'], [277.14, 279.76, 'THE S-1', 'THE FILING · 14 AUGUST 2019'], [369.68, 372.68, 'THE COLLAPSE', 'NEW YORK · SEPTEMBER 2019'], [518.9, 521.9, 'THE AFTERMATH', 'THE RECKONING · 2021–2024']]
CARD_HOLD30 = [0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 8, 8, 8, 8, 8, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 13, 13, 13, 13, 13, 13, 13, 14, 14, 14, 14, 14, 14, 14, 15, 15, 15, 15, 15, 15, 16, 16, 16, 16, 16, 16, 17, 17, 17, 17, 17, 17, 18, 18, 18, 18, 18, 18, 19, 19, 19, 19, 19, 19, 19, 19, 20, 20, 20, 20, 20, 20, 20, 21, 21, 21, 21, 21, 21, 21, 21]
def _i30(_a, _b):
    _x0 = max(_a[0], _b[0]); _x1 = min(_a[2], _b[2])
    _y0 = max(_a[1], _b[1]); _y1 = min(_a[3], _b[3])
    return max(0.0, _x1 - _x0) * max(0.0, _y1 - _y0)
def _vr30(_t):
    _cx, _cy, _z, _r = cam(_t)
    return (_cx - 960 / _z, _cy - 540 / _z, _cx + 960 / _z, _cy + 540 / _z)
def _screen_rect30(_rc, _t):
    # card world rect -> screen rect (axis-aligned bbox of the 4 corners)
    _C = cam(_t)
    _pts = [to_screen((_rc[0], _rc[1]), _C), to_screen((_rc[2], _rc[1]), _C),
            to_screen((_rc[0], _rc[3]), _C), to_screen((_rc[2], _rc[3]), _C)]
    return (min(p[0] for p in _pts), min(p[1] for p in _pts),
            max(p[0] for p in _pts), max(p[1] for p in _pts))
def _tag_box30(_anchor, _txt, _off, _t):
    # tag screen box at time _t (MONO 44, 60px box, full text + "_")
    _C = cam(_t); _p = to_screen(_anchor, _C)
    _q = (_p[0] + _off[0], _p[1] + _off[1])
    _fm30 = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 44)
    _tw = _fm30.getbbox(_txt + "_")[2]
    return (_q[0] - 10, _q[1] - 4, _q[0] + _tw + 10, _q[1] + 60)
_hold_ends30 = [HOLDS30[i + 1][0] - 0.1 if i + 1 < len(HOLDS30) else 712.21 for i in range(len(HOLDS30))]
_mids30 = [(HOLDS30[i][0] + _hold_ends30[i]) / 2 for i in range(len(HOLDS30))]
_samples30 = sorted(set([round(_m, 2) for _m in _mids30] +
                        [round(c["t0"] + 1.0, 2) for c in cards if c["t0"] + 1.0 <= 712.21]))
def _in_pan30(_t):
    return any(HOLDS30[i + 1][0] - 0.1 <= _t <= HOLDS30[i + 1][0] + 0.5
               for i in range(len(HOLDS30) - 1))
_fails30 = []
for _t in _samples30:
    _vr = _vr30(_t); _cx, _cy, _z, _r = cam(_t); _sh = 60.0  # 60 WORLD units (planner/snap_cx) — NOT 60/z screen px; 60/z over-shrinks ~3x at low zoom and flags cards that are fully in frame
    _is_mid = any(abs(_t - round(_m, 2)) < 0.01 for _m in _mids30)
    _pa = 0.0; _pp = 0.0; _nph = 0; _npp = 0
    for _c in cards:
        if _c["t0"] > _t: continue
        _rc = _c["rect"]; _ia = _i30(_vr, _rc)
        if _ia <= 0: continue
        if _c["kind"] == "make_card": _pa += _ia; _nph += 1
        else: _pp += _ia; _npp += 1
        # C1 full-rect (skip during pans)
        if not _in_pan30(_t):
            if not (_vr[0] + _sh <= _rc[0] and _vr[1] + _sh <= _rc[1] and
                    _rc[2] <= _vr[2] - _sh and _rc[3] <= _vr[3] - _sh):
                _fails30.append(f"C1 t={_t} {_c['kind']} {_c['img'] or 'paper'} t0={_c['t0']} rect clipped")
        # C7 caption band (screen px)
        _sr = _screen_rect30(_rc, _t)
        if _i30(_sr, (450, 740, 1470, 850)) > 0:
            _fails30.append(f"C7 t={_t} {_c['kind']} {_c['img'] or 'paper'} t0={_c['t0']} in caption band")
    # C2 at hold mids only
    if _is_mid and _pa < _pp:
        _fails30.append(f"C2 t={_t} photo area {_pa:.0f} < paper area {_pp:.0f}")
    # G wide holds at mids
    if _is_mid:
        _hi = [i for i, _m in enumerate(_mids30) if abs(_t - round(_m, 2)) < 0.01][0]
        _z_end = [k[3] for k in K if abs(k[0] - (HOLDS30[_hi + 1][0] - 0.1 if _hi + 1 < len(HOLDS30) else 711.21)) < 0.01]
        if _z_end and _z_end[0] <= 0.80:
            _landed_ph = sum(1 for _c in cards if _c["kind"] == "make_card" and _c["t0"] <= _t and
                             any(_c["img"] == _s for _s in HOLDS30[_hi][5]))
            # Papers in THIS hold only (CARD_HOLD), not anywhere in the film.
            _landed_pp = sum(1 for _j, _c in enumerate(cards) if _c["kind"] == "make_paper" and _c["t0"] <= _t and
                             _j < len(CARD_HOLD30) and CARD_HOLD30[_j] == _hi)
            if _nph < min(3, max(1, _landed_ph)) or (_landed_pp > 0 and _npp < 1):
                _fails30.append(f"G t={_t} wide hold: {_nph} photos (need {min(3, max(1, _landed_ph))}), {_npp} papers")
# H year-zone clear (cards + active tags) during year/chapter windows
for _t0, _y in YEARS30:
    for _t in [_t0 + 0.5, _t0 + 1.5]:
        _vr = _vr30(_t)
        for _c in cards:
            if _c["t0"] > _t: continue
            if _i30(_screen_rect30(_c["rect"], _t), (540, 860, 1380, 1055)) > 0:
                _fails30.append(f"H year {_y} t={_t} {_c['kind']} {_c['img'] or 'paper'} in year zone")
        for _anchor, _txt, _tt0, _off in TAGS30:
            if _tt0 <= _t <= _tt0 + 7:
                if _i30(_tag_box30(_anchor, _txt, _off, _t), (540, 860, 1380, 1055)) > 0:
                    _fails30.append(f"H year {_y} t={_t} tag {_txt!r} in year zone")
for _t0, _t1, _title, _sub in CHAPTERS30:
    _t = (_t0 + _t1) / 2
    for _c in cards:
        if _c["t0"] > _t: continue
        if _i30(_screen_rect30(_c["rect"], _t), (540, 860, 1380, 1055)) > 0:
            _fails30.append(f"H chapter {_title} t={_t:.2f} {_c['kind']} {_c['img'] or 'paper'} in year zone")
if not _fails30:
    ok("pixel arrangement (code): 0 failures (C1 full-rect, C2, C7, H, G)")
else:
    for _m in _fails30[:10]: fail(f"pixel arrangement: {_m}")
    if len(_fails30) > 10: fail(f"pixel arrangement: ... +{len(_fails30) - 10} more")

# ================= 31. rope graph (gate i) =================
# Every photo is connected by red rope (degree >=1); every edge's t0 is a
# word start; no rope (sagged curve) crosses a non-endpoint photo.
def _card_at30(_p):
    # Rope endpoints sit on a card's SPEC edge (the pin) — inside the
    # visual rect. The chain follows the serpentine, so a rope may end on
    # a PAPER as well as a photo; match any card.
    for _c in cards:
        _rc = _c["rect"]
        if _rc[0] - 5 <= _p[0] <= _rc[2] + 5 and _rc[1] - 5 <= _p[1] <= _rc[3] + 5:
            return _c
    return None
def _photo_at30(_p):
    _c = _card_at30(_p)
    return _c if (_c is not None and _c["kind"] == "make_card") else None
_fails31 = []
_deg31 = {}
for _a, _b, _t0, _du, _kind in LINES30:
    _ca = _card_at30(_a); _cb = _card_at30(_b)
    # Rail junctions sit at y==150 (the rail height), not on a card — the
    # rail is a horizontal line above the photos; the drops meet it there.
    if _ca is None and not (_kind == "rail" and _a[1] == 150):
        _fails31.append(f"rope endpoint {_a} (t0={_t0}) is not on any card")
    if _cb is None and not (_kind == "rail" and _b[1] == 150):
        _fails31.append(f"rope endpoint {_b} (t0={_t0}) is not on any card")
    for _cc in (_ca, _cb):
        if _cc is not None and _cc["kind"] == "make_card":
            _deg31[_cc["img"]] = _deg31.get(_cc["img"], 0) + 1
    if not is_word_start(_t0):
        _fails31.append(f"rope t0={_t0} is not a word start")
    # sagged curve vs non-endpoint photos (20 samples; rail is straight)
    _pa = _photo_at30(_a); _pb = _photo_at30(_b)
    if _pa is not None and _pb is not None:
        for _k in range(21):
            _u = _k / 20.0
            _sag = 0 if _kind == "rail" else math.sin(_u * math.pi) * 25
            _p = (_a[0] + (_b[0] - _a[0]) * _u, _a[1] + (_b[1] - _a[1]) * _u + _sag)
            _hit = _photo_at30(_p)
            if _hit is not None and _hit is not _pa and _hit is not _pb:
                _fails31.append(f"rope {_a}->{_b} (t0={_t0}) crosses photo {_hit['img']}")
                break
for _c in cards:
    if _c["kind"] == "make_card" and _deg31.get(_c["img"], 0) < 1:
        _fails31.append(f"photo {_c['img']} (t0={_c['t0']}) has no rope (degree 0)")
if not _fails31:
    ok(f"rope graph: {len(LINES30)} ropes, every photo degree>=1, 0 crossings, all t0 word starts")
else:
    for _m in _fails31[:10]: fail(f"rope graph: {_m}")
    if len(_fails31) > 10: fail(f"rope graph: ... +{len(_fails31) - 10} more")

# ================= 32. no reused pictures (gate j) =================
# 58 photo cards use 58 distinct files. The only parent-sharing files are
# the 3 documented Neumann re-framings (neumann_stage, neumann_modi_full,
# neumann_tc5_tight) — different files, so they count as distinct.
_photos32 = [c for c in cards if c["kind"] == "make_card"]
_imgs32 = [c["img"] for c in _photos32]
if len(_photos32) == 58 and len(set(_imgs32)) == 58:
    ok("uniqueness: 58 photo cards use 58 distinct files (0 repeats)")
else:
    fail(f"uniqueness: {len(_photos32)} photo cards, {len(set(_imgs32))} distinct files")
for _rf in ("neumann_stage", "neumann_modi_full", "neumann_tc5_tight"):
    if _rf not in _imgs32:
        fail(f"uniqueness: documented re-framing {_rf} missing from the plan")

# ================= 33. reveal fix + red annotation (gates k/l) =================
# (a) No tag returns at REVEAL_T: the engine source must not contain the
# reveal-return line, and tags fade 7s after their own t0.
if "if t > REVEAL_T: life = max(life" not in src:
    ok("reveal fix: no tag returns at REVEAL_T in the engine source")
else:
    fail("reveal fix: reveal-return line still in the engine source")
# (b) Tag bar contrast: the bar must be light (56,56,56) with an outline,
# not the invisible (14,14,14) on the near-black board.
if "fill=(56, 56, 56, LA)" in src and "outline=(200, 200, 190, LA)" in src:
    ok("tag bar contrast: light bar (56,56,56) + outline in the engine")
else:
    fail("tag bar contrast: engine still uses the invisible (14,14,14) bar")
# (c) Red annotation (l): >=1 red annotation (rope or oval) intersecting
# the visible rect at every hold midpoint.
_fails33 = []
for _i, _m in enumerate(_mids30):
    _vr = _vr30(_m); _red = False
    for _a, _b, _t0, _du, _kind in LINES30:
        if _t0 > _m: continue
        for _k in range(11):
            _u = _k / 10.0
            _sag = 0 if _kind == "rail" else math.sin(_u * math.pi) * 25
            _p = (_a[0] + (_b[0] - _a[0]) * _u, _a[1] + (_b[1] - _a[1]) * _u + _sag)
            if _vr[0] <= _p[0] <= _vr[2] and _vr[1] <= _p[1] <= _vr[3]:
                _red = True; break
        if _red: break
    if not _red:
        for _cc, _rx, _ry, _t0, _du in ELLS30:
            if _t0 > _m: continue
            if _i30(_vr, (_cc[0] - _rx, _cc[1] - _ry, _cc[0] + _rx, _cc[1] + _ry)) > 0:
                _red = True; break
    if not _red:
        _fails33.append(f"no red annotation in frame at hold mid {_m:.2f}")
if not _fails33:
    ok(f"red annotation: >=1 red rope/oval in frame at all {len(_mids30)} hold mids")
else:
    for _m in _fails33[:5]: fail(f"red annotation: {_m}")

# ================= 34. felt motion (gate m) =================
# Every hold >=6s has push ratio >=1.09 (planner factor 1.10; K zooms are
# rounded to 3dp, so 1.09 is the floor that still proves a visible push —
# a 3-7% push over 20s is imperceptible and fails).
_fails34 = []
for _i, (_t0, _cx0, _cy0, _z0, _r0, _stems) in enumerate(HOLDS30):
    _end = _hold_ends30[_i]
    _dur = _end - _t0
    if _dur < 6: continue
    _arr = [k for k in K if abs(k[0] - (_t0 + 0.5)) < 0.01]
    if not _arr and _i == 0: _arr = [K[0]]  # first hold: arrival key is at t=0
    _dep_t = HOLDS30[_i + 1][0] - 0.1 if _i + 1 < len(HOLDS30) else 711.21
    _dep = [k for k in K if abs(k[0] - _dep_t) < 0.01]
    if not _arr or not _dep:
        _fails34.append(f"hold {_t0}: arrival/departure key missing"); continue
    _ratio = _dep[0][3] / _arr[0][3]
    if _ratio < 1.09:
        _fails34.append(f"hold {_t0} ({_dur:.1f}s): push ratio {_ratio:.3f} < 1.09")
if not _fails34:
    ok(f"felt motion: all holds >=6s push >=1.09x ({len(HOLDS30)} holds)")
else:
    for _m in _fails34[:5]: fail(f"felt motion: {_m}")

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
