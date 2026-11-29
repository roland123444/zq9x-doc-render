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
 5. K strictly increasing in [0, DUR], count 62 (77 before the wide-hold
    removal, audit fix 2026-11-29)
 6. Counts: 126 cards (58 photos / 68 papers), 74 tags, 105 ropes, 0 routes,
    74 ovals, 2 X, 3 underlines, 5 chapter cards, 0 stamps
    (75 v3 tags minus the 708.6 reveal-clean skip — see check 18)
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
34. Felt motion (gates m/o): every hold >=6s drifts >=50 world units or
    pushes >=1.05x (v4: drift IS the motion, push ~0 by design)
35. Photos big (gate n): subject photo >=768px (40% of 1920) at every
    cluster hold mid, measured from geometry + cross-checked vs v4_meta
36. Ropes thick (gate p) + ovals visible (gate q): rope width
    max(7,16*z) (~8px at holds), oval width max(5,12*z)
37. Crops: all 33 ar-0.70 crops in bounds, aspect 0.70 (face-intact is
    a proof-gate, verified in pixels)
38. SFX bed (gate k): sfx_events.json 74 type + 105 scratch
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.dirname(os.path.abspath(__file__))
ADAM = os.path.expanduser("~/workspace/long-form-videos/adam-neumann")
FONT_DIR = os.path.expanduser("~/workspace/github-render/doc-render/fonts")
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
YEAR_CARDS = get("YEAR_CARDS")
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
        kind = None; imgkey = None; wworld = None; hworld = None; _crop = None; _lines = None
        first = a[0]
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name):
            kind = first.func.id  # make_card / make_paper
            if kind == "make_card":
                sub = first.args[0]
                imgkey = sub.slice.value if isinstance(sub, ast.Subscript) else None
                wworld = ast.literal_eval(first.args[1])
                for _kw in first.keywords:
                    if _kw.arg == "crop": _crop = ast.literal_eval(_kw.value)
            elif kind == "make_paper":
                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])
                _lines = ast.literal_eval(first.args[0])
        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld, crop=_crop, lines=_lines,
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
        if cd.get("crop"):
            _x0, _y0, _x1, _y1 = cd["crop"]
            cd["h"] = cd["w"] * (_y1 - _y0) / (_x1 - _x0)
        else:
            path = os.path.join(PROJ, "assets", img_map[cd["img"]])
            iw, ih = Image.open(path).size
            cd["h"] = cd["w"] * ih / iw
    # v3 VISUAL rects (see above).
    _vw = cd["w"] + (128 if cd["kind"] == "make_card" else 100)
    _vh = cd["h"] + (128 if cd["kind"] == "make_card" else 100)
    cd["rect"] = (cd["c"][0]-_vw/2, cd["c"][1]-_vh/2,
                  cd["c"][0]+_vw/2, cd["c"][1]+_vh/2)

_META = json.load(open(os.path.join(PROJ, "v4_meta.json")))
CARD_DEP = _META["CARD_DEP"]
CARD_HOLD = _META["CARD_HOLD"]
HOLDS_META = _META["HOLDS"]
WIDE_META = _META["WIDE_HOLDS"]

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
if len(K) == 62: ok("62 camera keys")
else: fail(f"{len(K)} camera keys (want 62)")
kt = [k[0] for k in K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] >= 0 and kt[-1] <= DUR:
    ok("K strictly increasing in [0, 725.78]")
else: fail("K not strictly increasing / out of range")

# ================= 6. counts =================
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]
counts = {"cards": len(cards), "photos": len(photos), "papers": len(papers),
          "tags": len(TAGS), "ropes": len(LINES), "routes": len(ROUTES),
          "ovals": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),
          "chapters": len(CHAPTER_CARDS), "stamps": len(stamps)}
want = {"cards": 126, "photos": 58, "papers": 68, "tags": 74, "ropes": 105,
        "routes": 0, "ovals": 74, "x": 2, "underlines": 3, "chapters": 5, "stamps": 0}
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
# longs scale: 56px at 1080p == 100px at 1920-high (shorts), MarginV 260 ==
# 460*1080/1920 (make_captions.py header). Noto Sans Bold, outline 3.
_style = [l for l in ass.splitlines() if l.startswith("Style:")][0].split(",")
if _style[1] == "Noto Sans" and _style[2] == "56" and _style[7] == "-1" and _style[16] == "3" and _style[21] == "260":
    ok("captions style: Noto Sans Bold 56, outline 3, MarginV 260 (=100px/460 scaled)")
else:
    fail(f"captions style wrong: {_style}")
_long = [l.split(",", 9)[9] for l in events_ass if len(l.split(",", 9)[9].split()) > 3]
if not _long:
    ok("captions: every event <=3 words")
else:
    fail(f"captions: {len(_long)} events over 3 words, e.g. {_long[:3]}")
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

# ================= 18. tag-text visibility, dense (v4.1) =================
# v4.1 (2026-11-29, proof defect 2): the old check sampled t0+0.4 only,
# with the same blind spot as the old generator search — the hold drift
# (~95 world over a tag's 7s life) slid left-aligned bars ~22-49px
# off-frame by t0+7, and the 0.6s pan-in finished after t0+0.4. New rule
# (mirrors the generator search): sample every 0.25s over [t0, t0+7];
# at every sample the box's VISIBLE part must not overlap any card rect
# (photos full rect, papers TEXT rect) or live tag bar; at non-pan
# samples while the anchor photo is visible the box must ALSO be fully
# in frame and clear of the caption band. Pan samples are exempt from
# in-frame/caption-band (the bar sweeps with the anchor during the 0.6s
# pan); anchor-off-frame samples are exempt from in-frame.
fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 44)
_CAP18 = (450, 740, 1470, 850)
def _sr18(_rc, _t):
    _C = cam(_t)
    _pts = [to_screen((_rc[0], _rc[1]), _C), to_screen((_rc[2], _rc[1]), _C),
            to_screen((_rc[0], _rc[3]), _C), to_screen((_rc[2], _rc[3]), _C)]
    return (min(p[0] for p in _pts), min(p[1] for p in _pts),
            max(p[0] for p in _pts), max(p[1] for p in _pts))
def _i18(_a, _b):
    return max(0.0, min(_a[2], _b[2]) - max(_a[0], _b[0])) * \
           max(0.0, min(_a[3], _b[3]) - max(_a[1], _b[1]))
_f18 = {}
def _txt18(_cd):
    _lines = _cd.get("lines") or []
    _wmax = 0
    for _t, _s in _lines:
        if _s not in _f18:
            _f18[_s] = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), int(_s * 2))
        _wmax = max(_wmax, _f18[_s].getbbox(_t)[2] / 2.0)
    _tb = 40 + sum(_s * 1.7 for _, _s in _lines[:-1]) + (_lines[-1][1] if _lines else 0)
    _x0 = _cd["c"][0] - _cd["w"] / 2 + 36
    _y0 = _cd["c"][1] - _cd["h"] / 2 + 40
    return (_x0, _y0, _x0 + _wmax, _y0 + (_tb - 40))
def _pan18(_t):
    return any(_h[0] - 0.1 <= _t <= _h[0] + 0.5 for _h in HOLDS_META)
# card hit rects in world coords, precomputed once (photos full rect,
# papers TEXT rect) — the per-sample loop below only converts to screen
_hit18 = [_c["rect"] if _c["kind"] == "make_card" else _txt18(_c) for _c in cards]
for _ti, (_anchor, _txt, _t0, _off) in enumerate(TAGS):
    _tw = fm.getbbox(_txt + "_")[2]
    _ph = next((_c for _c in cards if _c["kind"] == "make_card" and
                abs(_c["c"][0] - _anchor[0]) < 1 and abs(_c["c"][1] - _anchor[1]) < 1), None)
    if _ph is None:
        fail(f"tag {_txt!r} t0={_t0}: anchor photo not found")
        continue
    for _k in range(29):
        _tt = round(_t0 + 0.25 * _k, 2)
        _C = cam(_tt)
        _p = to_screen(_anchor, _C); _q = (_p[0] + _off[0], _p[1] + _off[1])
        _box = (_q[0] - 10, _q[1] - 4, _q[0] + _tw + 10, _q[1] + 60)
        _avis = _i18(_sr18(_ph["rect"], _tt), (0, 0, W, H)) > 0
        _pan = _pan18(_tt)
        if _avis and not _pan and not (0 <= _box[0] and _box[2] <= W and 0 <= _box[1] and _box[3] <= H):
            fail(f"tag {_txt!r} t0={_t0} text box ({_box[0]:.0f},{_box[1]:.0f})-({_box[2]:.0f},{_box[3]:.0f}) off frame at t={_tt}")
            break
        _boxv = (max(_box[0], 0), max(_box[1], 0), min(_box[2], W), min(_box[3], H))
        if _boxv[0] >= _boxv[2] or _boxv[1] >= _boxv[3]:
            continue
        if not _pan and _i18(_boxv, _CAP18) > 0:
            fail(f"tag {_txt!r} t0={_t0} text box in caption band at t={_tt}")
            break
        _hit = None
        for _ci, _c in enumerate(cards):
            if _c["t0"] > _tt:
                continue
            _sr = _sr18(_hit18[_ci], _tt)
            if _i18(_boxv, _sr) > 0:
                _hit = _c.get("img") or "paper"
                break
        if _hit:
            fail(f"tag {_txt!r} t0={_t0} text box overlaps {_hit} at t={_tt}")
            break
        for _a2, _t2, _t02, _o2 in TAGS[:_ti]:
            if _t02 <= _tt <= _t02 + 7:
                _p2 = to_screen(_a2, _C); _q2 = (_p2[0] + _o2[0], _p2[1] + _o2[1])
                _tw2 = fm.getbbox(_t2 + "_")[2]
                _b2 = (_q2[0] - 10, _q2[1] - 4, _q2[0] + _tw2 + 10, _q2[1] + 60)
                if _i18(_boxv, _b2) > 0:
                    _hit = f"live tag {_t2!r}"
                    break
        if _hit:
            fail(f"tag {_txt!r} t0={_t0} text box overlaps {_hit} at t={_tt}")
            break
ok("tag-text boxes in frame + clear of cards/captions at every 0.25s sample (dense v4.1 rule)") if not [f for f in FAILS if "text box" in f] else None

# ================= 19. tag-anchor rule =================
# Adam Neumann v3 has 18 portrait-orientation photos on the board;
# tag anchors must stay clear of their rects (audit check 19).
# v4: tag anchors are pins ON the photos by design (pin + leader line
# from the photo centre) — only PAPER rects are off-limits for anchors.
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper":
            # v3: SPEC rect (the anchor is a pin on the card's edge;
            # the visual rect's pad would swallow it).
            x0, y0, x1, y1 = (cd["c"][0]-cd["w"]/2, cd["c"][1]-cd["h"]/2,
                              cd["c"][0]+cd["w"]/2, cd["c"][1]+cd["h"]/2)
            if x0-10 <= anchor[0] <= x1+10 and y0-10 <= anchor[1] <= y1+10:
                fail(f"tag {txt!r} anchor {anchor} inside paper card at {cd['c']} (t0={cd['t0']})")
                break
ok("tag anchors clear of paper rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None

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
HOLDS = [[h[0], h[1], h[2], h[3], h[4], h[5]] for h in HOLDS_META]
_fails29 = []
for _i, (_t0, _cx0, _cy0, _z0, _r0, _stems) in enumerate(HOLDS):
    _end = min(HOLDS_META[_i][6], 712.21) - 0.1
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
# C1 full-rect framing — SIBLING formulation (Jack Ma v4.2 check 34, the
# current standard): at every K-segment midpoint (segments >= 2s,
# pre-reveal — pans <2s and the reveal transition are camera moves, not
# compositions), every landed card intersecting the frame must be FULLY
# inside it with margin >= 5 screen px. PHOTOS: the VISIBLE rect (image
# + 14u cream border, w+28/h+28 — the +128 pad is transparent shadow,
# not content). PAPERS: the TEXT rect only (a blank-margin cut is not a
# defect; clipped TEXT is). v4 rot=0 everywhere, so no rotation slack.
# (The old v3 C1 — hold mids + t0+1.0, +128/+100 rects, 60-world shrink
# — flagged fully-in-frame cards and missed the wide-hold cuts; the wide
# holds themselves were removed 2026-11-29 because no 1-row wide can be
# C1-clean on this board.)
# C2 photo>=paper area: at hold mids only (a composition property — a
# card-landing sample catches the transient mid-build moment).
# C7 caption band clear: no PHOTO rect and no PAPER TEXT rect overlaps
# the REAL caption pixels CAP_REAL (500,760,1420,825) — ASS Noto 56,
# MarginV 260 (gen_adam_v4.py:58). NOT the conservative tag band CAP_BAND
# (450,740,1470,850), which the v3 audit wrongly used here: the gen's own
# C7 uses CAP_REAL, and its verified design target is paper text <=750
# vs real captions >=760. (The tag search still uses CAP_BAND.)
# H year-zone clear: no card rect and no active tag box in the year zone
# (540,860)-(1380,1055) during a year/chapter overlay window.
# G wide holds: wide holds (z_end<=0.80) show >=min(3, landed photos in
# this hold) photos and >=min(1, landed papers in this hold) at the mid.
LINES30 = LINES  # v4 engine LINES: (A, B, t0, dur, 'spoke'/'rail'), 105
ELLS30 = ELLS  # v4 engine ELLS: (centre, rx, ry, t0, dur), 74
HOLDS30 = [[h[0], h[1], h[2], h[3], h[4], h[5]] for h in HOLDS_META]  # 29 cluster holds
TAGS30 = TAGS  # v4 engine TAGS: (anchor, text, t0, offset), 74
YEARS30 = YEAR_CARDS  # 22 bold year cards
CHAPTERS30 = CHAPTER_CARDS  # 5 chapter cards
CARD_HOLD30 = CARD_HOLD  # v4_meta: card -> cluster index, 126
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
def _paper_text_rect30(_cd):
    _lines = _cd.get("lines") or []
    if not _lines: return _cd["rect"]
    _cache = {}
    def _tw(_txt, _sz):
        if _sz not in _cache:
            _cache[_sz] = ImageFont.truetype(
                os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), int(_sz * 2))
        return _cache[_sz].getbbox(_txt)[2] / 2.0
    _wmax = max(_tw(_txt, _sz) for _txt, _sz in _lines)
    _total = sum(_sz * 1.7 for _, _sz in _lines[:-1]) + _lines[-1][1] * 0.8
    _x0 = _cd["c"][0] - _cd["w"] / 2 + 36
    _y0 = _cd["c"][1] - _cd["h"] / 2 + 40
    return (_x0, _y0, _x0 + _wmax, _y0 + _total)
def _visible_rect30(_cd):
    if _cd["kind"] == "make_card":
        _rw, _rh = _cd["w"] + 28, _cd["h"] + 28
        return (_cd["c"][0] - _rw / 2, _cd["c"][1] - _rh / 2,
                _cd["c"][0] + _rw / 2, _cd["c"][1] + _rh / 2)
    return _paper_text_rect30(_cd)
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
    _vr = _vr30(_t); _cx, _cy, _z, _r = cam(_t)
    _is_mid = any(abs(_t - round(_m, 2)) < 0.01 for _m in _mids30)
    _pa = 0.0; _pp = 0.0; _nph = 0; _npp = 0
    for _c in cards:
        if _c["t0"] > _t: continue
        _rc = _c["rect"]; _ia = _i30(_vr, _rc)
        if _ia <= 0: continue
        if _c["kind"] == "make_card": _pa += _ia; _nph += 1
        else: _pp += _ia; _npp += 1
        # (C1 moved out of this loop: sibling formulation, K-segment mids,
        # visible rects, 5 screen px — see the C1 section below.)
        # C7 caption band (screen px): photos full rect, papers TEXT rect
        # (see _paper_text_rect30), vs CAP_REAL (500,760,1420,825).
        # Exempt t >= REVEAL_T, exactly as the gen's own C7 does: the reveal
        # is a deliberate full-board pull-back (any whole-board framing puts
        # photos in the band); the closing captions sit over the board.
        # The proof stage verifies the reveal frames in pixels instead
        # (captions over dark background vs over a photo face).
        if _t < REVEAL_T:
            _sr = _screen_rect30(_rc, _t)
            if _c["kind"] == "make_paper":
                _sr = _screen_rect30(_paper_text_rect30(_c), _t)
            if _i30(_sr, (500, 760, 1420, 825)) > 0:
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
    ok("pixel arrangement (code): 0 failures (C2, C7, H, G)")
else:
    for _m in _fails30[:10]: fail(f"pixel arrangement: {_m}")
    if len(_fails30) > 10: fail(f"pixel arrangement: ... +{len(_fails30) - 10} more")

# ================= 30b. C1 full-rect framing (gate f, sibling form) =================
# See the check-30 header: K-segment mids (>=2s, pre-reveal), visible
# rects (photo image + 14u border; paper TEXT rect), margin >= 5 screen px.
_fails_c1 = []; _min_margin_c1 = 1e9; _n_c1 = 0
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t0 >= REVEAL_T or _t1 - _t0 < 2.0: continue
    _mid = (_t0 + _t1) / 2; _n_c1 += 1
    for _cd in cards:
        if _cd["t0"] > _mid: continue
        _rc = _visible_rect30(_cd)
        _sb = _screen_rect30(_rc, _mid)
        if _sb[2] < 0 or _sb[0] > W or _sb[3] < 0 or _sb[1] > H: continue  # not visible
        _margin = min(_sb[0], _sb[1], W - _sb[2], H - _sb[3])
        _min_margin_c1 = min(_min_margin_c1, _margin)
        if _margin < 5:
            _kind = "photo" if _cd["kind"] == "make_card" else "paper-text"
            _fails_c1.append(f"C1 seg {_t0:.2f}-{_t1:.2f} (mid {_mid:.2f}): {_kind} "
                             f"{_cd['img'] or 'paper'} t0={_cd['t0']} cut at frame edge "
                             f"(screen bbox {_sb[0]:.0f},{_sb[1]:.0f}-{_sb[2]:.0f},{_sb[3]:.0f})")
if not _fails_c1:
    ok(f"C1 full-rect (gate f): {_n_c1} K-segments checked, no photo / paper text cut at the edge (min margin {_min_margin_c1:.0f}px)")
else:
    for _m in _fails_c1[:10]: fail(f"C1 full-rect: {_m}")
    if len(_fails_c1) > 10: fail(f"C1 full-rect: ... +{len(_fails_c1) - 10} more")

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
    # Rail junctions sit on the rail line (row height y~240/2440/...), not
    # on a card — the rail is a horizontal line above the photos; the drops
    # meet it there. Any rail endpoint off-card is a junction by design.
    if _ca is None and not (_kind == "rail"):
        _fails31.append(f"rope endpoint {_a} (t0={_t0}) is not on any card")
    if _cb is None and not (_kind == "rail"):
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

# ================= 34. felt motion (gates m/o) =================
# v4: push ~0 by design (vertical packing leaves no headroom); the motion
# IS the ~95-world horizontal drift (50+ screen px per hold, >=10px per
# 5s). Same rule as Jack Ma v4.2's audit: zoom range >=5% or centre path
# >=50u. Sample cam() every 0.5s over each hold (29 cluster + 4 wide).
_holds34 = [(HOLDS_META[i][0], min(HOLDS_META[i][6], 712.21)) for i in range(len(HOLDS_META))]
_holds34 += [(w[0], w[1]) for w in WIDE_META]
_fails34 = []
for _t0, _t1 in _holds34:
    _dur = _t1 - _t0
    if _dur < 6: continue
    _xs, _ys, _zs = [], [], []
    _t = _t0
    while _t <= _t1 + 1e-9:
        _cx, _cy, _z, _r = cam(_t); _xs.append(_cx); _ys.append(_cy); _zs.append(_z)
        _t = round(_t + 0.5, 2)
    import math as _m34
    _path = max(_m34.hypot(_xs[i] - _xs[j], _ys[i] - _ys[j])
                for i in range(len(_xs)) for j in range(len(_xs)))
    _ratio = max(_zs) / min(_zs) if min(_zs) > 0 else 1.0
    if _path < 50 and _ratio < 1.05:
        _fails34.append(f"hold {_t0}-{_t1} ({_dur:.1f}s): centre path {_path:.1f}u < 50u and zoom ratio {_ratio:.3f} < 1.05")
if not _fails34:
    ok(f"felt motion: all {len(_holds34)} holds >=6s drift >=50u or push >=1.05x (gates m/o)")
else:
    for _m in _fails34[:5]: fail(f"felt motion: {_m}")

# ================= 35. photos big (gate n) =================
# Subject photo >=768px (40% of 1920) at every cluster hold mid: photo
# world width 1500 * hold zoom; cross-check vs v4_meta min_n_px.
_fails35 = []
for _i, _h in enumerate(HOLDS_META):
    _mid = (_h[0] + min(_h[6], 712.21)) / 2
    _cx, _cy, _z, _r = cam(_mid)
    for _stem in _h[5]:
        _cd = next((_c for _c in cards if _c["kind"] == "make_card" and _c["img"] == _stem), None)
        if _cd is None:
            _fails35.append(f"hold {_i+1} stem {_stem} has no photo card"); continue
        _sw = _cd["w"] * _z  # full photo width in screen px (photo fully in frame: check C1)
        if _sw < 768:
            _fails35.append(f"hold {_i+1} photo {_stem} {_sw:.0f}px < 768px at mid {_mid:.2f}")
if not _fails35:
    _min35 = min(min(_h[5] and [1500 * cam((_h[0] + min(_h[6], 712.21)) / 2)[2] for _ in [0]][0] for _h in HOLDS_META), _META["min_n_px"])
    ok(f"photos big (gate n): subject photo >=768px at all 29 cluster hold mids (min {_META['min_n_px']:.0f}px = {_META['min_n_px']/19.2:.1f}%)")
else:
    for _m in _fails35[:5]: fail(f"photos big: {_m}")

# ================= 36. ropes thick (gate p) + ovals visible (gate q) =================
# Engine draws ropes max(7, int(16*z)) -> ~8px at hold zooms (floor 4-12px);
# ovals max(5, int(12*z)) -> ~6px at hold zooms.
if "max(7, int(16*z))" in src:
    ok(f"ropes thick (gate p): width max(7,16*z) = {max(7, int(16*0.525))}px at hold zooms (floor 4-12px)")
else:
    fail("ropes thick: engine does not draw ropes at max(7,16*z)")
if "max(5, int(12*z))" in src:
    ok(f"ovals visible (gate q): width max(5,12*z) = {max(5, int(12*0.525))}px at hold zooms, {len(ELLS)} ovals")
else:
    fail("ovals visible: engine does not draw ovals at max(5,12*z)")

# ================= 37. crops in bounds + ar 0.70 =================
_fails37 = []
for _stem, _cr in _META["crops"].items():
    _p = os.path.join(PROJ, "assets", _stem + ".jpg")
    _iw, _ih = Image.open(_p).size
    _x0, _y0, _x1, _y1 = _cr
    if not (0 <= _x0 < _x1 <= _iw and 0 <= _y0 < _y1 <= _ih):
        _fails37.append(f"crop {_stem} {_cr} outside {_iw}x{_ih}")
    elif abs((_y1 - _y0) / (_x1 - _x0) - 0.70) > 0.01:
        _fails37.append(f"crop {_stem} aspect {(_y1-_y0)/(_x1-_x0):.3f} != 0.70")
if not _fails37:
    ok(f"crops: all {len(_META['crops'])} ar-0.70 crops in bounds (face-intact is a proof-gate, in pixels)")
else:
    for _m in _fails37[:5]: fail(f"crops: {_m}")

# ================= 38. SFX bed (gate k) =================
_sfx = json.load(open(os.path.join(PROJ, "sfx_events.json")))
if (len(_sfx.get("type", [])), len(_sfx.get("scratch", []))) == (len(TAGS), len(LINES)):
    ok(f"SFX bed (gate k): sfx_events.json {len(_sfx.get('type', []))} type + {len(_sfx.get('scratch', []))} scratch (== {len(TAGS)} tags + {len(LINES)} ropes)")
else:
    fail(f"SFX bed: sfx_events.json type={len(_sfx.get('type', []))} scratch={len(_sfx.get('scratch', []))} (want {len(TAGS)}/{len(LINES)})")
if os.path.exists(os.path.join(PROJ, "scripts", "gen_sfx_bed.py")):
    ok("SFX bed: scripts/gen_sfx_bed.py present")
else:
    fail("SFX bed: scripts/gen_sfx_bed.py missing")

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
