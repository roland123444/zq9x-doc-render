#!/usr/bin/env python3
"""Julius Caesar — static code audit (no rendering, no engine import).

Adapted 2026-11-28 from audit_jack.py for Julius Caesar (video #6 of 50); v2 rework 2026-11-29.
Parses board_engine.py /
vintage_engine.py with ast, reads image DIMENSIONS only (PIL .size, no
pixels), and checks geometry against words.json / line_spans.json.

Checks:
 1. IMG keys/files exist; on-disk assets == referenced (excl. credits.json)
 2. sources/ never loaded by the engine
 3. Constants DUR/REVEAL_T/TITLE_T; warning/disclaimer times + exact texts
 4. Chapter cards at L01/L11/L18/L25/L32 film starts
 5. K strictly increasing in [0, DUR], count 283
 6. Counts: 132 cards (75 photos / 57 papers), 93 tags, 0 strings, 0 routes,
    0 circles, 1 X, 2 underlines, 5 chapter cards, 1 stamp
 7. Every tag/card/route/ellipse/underline/stamp t0 is a word start (±0.05 s)
 8. Every line L01-L40 has >=1 card
 9. Longest card/tag/mark gap < 20 s
10. Frustum: every card centre in frame at SOME sample in
    [t0+0.2, min(t0+4.0, next key after the card's move key)] (v2 keying:
    the move key lands at t0+1.0, +1i within a same-t0 group)
11. Occlusion: no card's centre covered by a later card at its first
    visible sample
12. Underlines/X-marks inside their paper bounds
13. B&W: convert("L") unconditional in make_card + _gray_map; no sepia path
14. No vintage inserts in this film (stub engine)
15. Captions ASS: 749 events, first 0.0, last ends 650.77; project.json
16. Undefined-name check on build()
17. Mark visibility: every underline/X/route/ellipse/stamp in frame while
    drawing; every stamp lands on a card
18. Tag-text visibility at move key + 0.2s (full text box in frame,
    Courier Prime Bold 40, bar to q1+56)
19. Tag-anchor rule: no anchor inside a paper/portrait card rect (10u margin)
    (11 portraits in v2: the v1 9 + crassus, lepidus)
20. KILLED stamps land on a place photo (largo_argentina)
21. (no insert stamp in this film — checked in 14)
22. SHAKE_TIMES == stamp times (1)
23. Stamp fade-outs: a stamp whose position is later reused must fade by then;
    a stamp whose position is never reused persists (t1=None)
24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)
25. Kaz YEAR_CARDs: 17 bold year overlays, each t0 a word start matching the
    enumerated year list, YEAR_DUR 1.5s, no two overlapping
26. Photo in every composition: every 1s sample has >=1 landed photo rect
    intersecting the camera view rect (camera-time, not plan-level)
27. Camera-time photo-led share >= 70% of DUR (primary = landed card whose
    centre is closest to the screen centre, sampled every 0.5s)
28. Place/person mapping: every named place/person is pictured by a photo
    that is the primary on screen within 12s of its mention (camera-time)
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/julius-doc-v2")
JULIUS = os.path.expanduser("~/workspace/long-form-videos/julius-caesar")
FONT_DIR = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/fonts")
W, H, DUR = 1920, 1080, 650.77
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
YEAR_CARDS = get("YEAR_CARDS"); YEAR_DUR = get("YEAR_DUR")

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
    cd["rect"] = (cd["c"][0]-cd["w"]/2, cd["c"][1]-cd["h"]/2,
                  cd["c"][0]+cd["w"]/2, cd["c"][1]+cd["h"]/2)

# ---- words + lines ----
words = json.load(open(os.path.join(PROJ, "voice", "words.json")))
word_starts = sorted(w["start"] for w in words)  # film = voice (no cards prepend)
spans = json.load(open(os.path.join(PROJ, "voice", "line_spans.json")))
# Julius Caesar line_spans uses vstart/vend (voice) + fstart/fend (film);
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
if "curia_julia" in src: ok("curia_julia used in v2 (the Senate house photo, unused in v1)")
else: fail("curia_julia not in engine (the Senate house photo must be used in v2)")

# ================= 3. constants =================
if DUR_V == 650.77: ok("DUR 650.77")
else: fail(f"DUR {DUR_V}")
if REVEAL_T == 633.37: ok("REVEAL_T 633.37")
else: fail(f"REVEAL_T {REVEAL_T}")
if TITLE_T == 645.77: ok("TITLE_T 645.77")
else: fail(f"TITLE_T {TITLE_T}")
wt = (assigns.get("WARNING_T0"), assigns.get("WARNING_T1")); dt = (assigns.get("DISCLAIMER_T0"), assigns.get("DISCLAIMER_T1"))
if wt == (None, None) and dt == (None, None): ok("no warning/disclaimer cards (user rule 2026-11-28)")
else: fail(f"warning/disclaimer times present: {wt} {dt}")
if assigns.get("WARNING_TEXT") is None: ok("no WARNING_TEXT (no warning card)")
else: fail(f"WARNING_TEXT present: {assigns.get('WARNING_TEXT')!r}")
if assigns.get("DISCLAIMER_TEXT") is None: ok("no DISCLAIMER_TEXT (no disclaimer card)")
else: fail(f"DISCLAIMER_TEXT present: {assigns.get('DISCLAIMER_TEXT')!r}")

# ================= 4. chapter cards =================
expect_ch = [(0.0, "THE RISE"), (157.28, "THE RUBICON"), (273.01, "THE CONSPIRACY"),
             (384.42, "THE IDES OF MARCH"), (492.57, "THE AFTERMATH")]
got_ch = [(c[0], c[2]) for c in CHAPTER_CARDS]
if got_ch == expect_ch: ok("chapter cards at L01/L11/L18/L25/L32 starts")
else: fail(f"chapter cards {got_ch} != {expect_ch}")

# ================= 5. camera keys =================
if len(K) == 283: ok("283 camera keys")
else: fail(f"{len(K)} camera keys (want 283)")
kt = [k[0] for k in K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] >= 0 and kt[-1] <= DUR:
    ok("K strictly increasing in [0, 650.77]")
else: fail("K not strictly increasing / out of range")

# ================= 6. counts =================
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]
counts = {"cards": len(cards), "photos": len(photos), "papers": len(papers),
          "tags": len(TAGS), "strings": len(LINES), "routes": len(ROUTES),
          "circles": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),
          "chapters": len(CHAPTER_CARDS), "stamps": len(stamps)}
want = {"cards": 132, "photos": 75, "papers": 57, "tags": 93, "strings": 0,
        "routes": 0, "circles": 0, "x": 1, "underlines": 2, "chapters": 5, "stamps": 1}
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
# stamps are NOT word-start-checked: the Caesar stamp slams at 462.04, which
# IS the word start "twenty-three" (the L30 paper landing); the word-start
# check covers tag/card/route/ellipse/underline only.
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
    # samples in [t0+0.2, min(t0+4.0, next key after the card's move key)].
    # v2 hold-then-glide keying lands the move key at t0+1.0 (+1i within a
    # same-t0 group). The window ends at the first key AFTER the card's OWN
    # move key: for a group-second card, the next card's move key can
    # precede the group-second card's own move key (L15: corinth's move
    # 230.35 precedes carthage's 230.83), and ending the window at that
    # earlier key would close it before the camera even arrives on the
    # card. (The window can only get longer than the old "after t0+1.0"
    # bound, never shorter, and it is still capped at t0+4.0 — so this
    # fixes the truncation, it does not weaken the check.) A single t0+1.5
    # check wrongly fails transition cards followed 1-2 s later by the
    # next key.
    _gi = [c for c in cards if abs(c["t0"] - cd["t0"]) < 0.01].index(cd)
    _move_t = cd["t0"] + 1.0 + 1.0 * _gi
    nxt = min([k[0] for k in K if k[0] > _move_t] or [DUR])
    end = min(cd["t0"] + 4.0, nxt)
    t = cd["t0"] + 0.2
    while t <= end + 1e-9:
        if in_frame(cd["c"], cam(t)): return t
        t += 0.2
    return None
for i, cd in enumerate(cards):
    fv = first_visible(cd)
    if fv is None:
        fail(f"card#{i} {cd['img'] or 'paper'} at {cd['c']} t0={cd['t0']} never in frame in [t0+0.2, min(t0+4, next key after move key)]")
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
ass = open(os.path.join(PROJ, "julius-caesar-captions.ass")).read()
events_ass = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
if len(events_ass) == 749: ok("captions 749 events")
else: fail(f"captions {len(events_ass)} events (want 749)")
first = events_ass[0].split(",")[1]; last = events_ass[-1].split(",")[2]
if first.strip() == "0:00:00.00": ok("captions first event 0.0")
else: fail(f"captions first event {first}")
if last.strip() == "0:10:50.77": ok("captions last ends 650.77")
else: fail(f"captions last end {last}")
pj = json.load(open(os.path.join(PROJ, "project.json")))
if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (650.77, 30, 1920, 1080):
    ok("project.json 650.77s / 30fps / 1920x1080")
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

# ================= 18. tag-text visibility at move key + 0.2s =================
# v2 hold-then-glide keying: the camera arrives on the card at its move key
# (t0+1.0, +1i within a same-t0 group — the group index is the card's index
# among cards sharing its t0, in build() order). The tag types from t0, so
# 0.2s after arrival it is fully typed with a blinking cursor; the full
# text box (Courier Prime Bold 40, bar to q1+56) must be in frame then.
fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 40)
_by_t0 = {}
for _cd in cards:
    _by_t0.setdefault(_cd["t0"], []).append(_cd)
for _cd in cards:
    _cd["move_t"] = _cd["t0"] + 1.0 + 1.0 * _by_t0[_cd["t0"]].index(_cd)
def _tag_card(t0):
    cands = [c for c in cards if abs(c["t0"] - t0) < 0.01]
    photos = [c for c in cands if c["kind"] == "make_card"]
    return photos[0] if photos else cands[0]
for anchor, txt, t0, off in TAGS:
    C = cam(_tag_card(t0)["move_t"] + 0.2)
    p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
    tw = fm.getbbox(txt + "_")[2]
    x0, y0, x1, y1 = q[0]-10, q[1]-4, q[0]+tw+10, q[1]+56
    if not (0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H):
        fail(f"tag {txt!r} t0={t0} text box ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}) off frame at move key + 0.2s")
ok("tag-text boxes in frame at move key + 0.2s") if not [f for f in FAILS if "text box" in f and "off frame" in f] else None

# ================= 19. tag-anchor rule =================
# Julius Caesar has 11 portrait photos on the board (the v1 9 + crassus,
# lepidus); tag anchors must stay clear of their rects (audit check 19).
PORTRAITS = {"caesar_tusculum", "sulla", "pompey", "vercingetorix", "cleopatra", "antony", "augustus", "cicero", "caesar_chiaramonti", "crassus", "lepidus"}
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):
            x0, y0, x1, y1 = cd["rect"]
            if x0-10 <= anchor[0] <= x1+10 and y0-10 <= anchor[1] <= y1+10:
                fail(f"tag {txt!r} anchor {anchor} inside paper/portrait card {cd['img'] or 'paper'} at {cd['c']} (t0={cd['t0']})")
                break
ok("tag anchors clear of paper/portrait rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None

# ================= 20. KILLED stamps on place photos =================
# Julius Caesar has ONE KILLED stamp, on the Largo di Torre Argentina place photo.
# (Check 20 verifies the stamp lands on a place photo.)
PLACE_PHOTOS = {"largo_argentina"}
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
# insert. Julius Caesar has no vintage inserts at all, so the
# inserts carry no stamp — check 14 above asserts that instead.

# ================= 22. SHAKE_TIMES == stamp times (1) =================
if tuple(sorted(SHAKE_TIMES)) == tuple(sorted(st["t0"] for st in stamps)) and len(SHAKE_TIMES) == 1:
    ok(f"SHAKE_TIMES == 1 stamp times {SHAKE_TIMES}")
else:
    fail(f"SHAKE_TIMES {SHAKE_TIMES} != stamp times {[st['t0'] for st in stamps]}")

# ================= 23. stamp fade-outs (position reuse) =================
# A stamp persists once slammed. If a later card arrives at the stamp's
# exact centre, it covers the stamped card and the stamp ends up on the
# one KILLED stamp in this film (Largo di Torre Argentina place photo, 462.04); its
# position is never reused, so it persists (t1=None) and the fade-out
# rule is vacuous for it. (Ripper proof v03: a stamp sat on the wrong card.)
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


# ================= 25. Kaz YEAR_CARDs =================
EXPECTED_YEARS = [('44 BC', 1.2), ('100 BC', 29.69), ('60 BC', 76.59), ('59 BC', 91.48), ('58-50 BC', 102.76), ('52 BC', 113.25), ('53 BC', 145.15), ('49 BC', 158.44), ('48 BC', 188.83), ('45 BC', 209.44), ('44 BC', 241.91), ('44 BC', 257.99), ('42 BC', 553.0), ('31 BC', 591.25), ('27 BC', 592.94), ('44 BC', 606.65), ('44 BC', 642.73)]
if len(YEAR_CARDS) == 17: ok("17 year cards")
else: fail(f"{len(YEAR_CARDS)} year cards (want 17)")
if YEAR_DUR == 1.5: ok("YEAR_DUR 1.5s")
else: fail(f"YEAR_DUR {YEAR_DUR} (want 1.5)")
if [(t, v) for t, v in YEAR_CARDS] == EXPECTED_YEARS: ok("year cards match the enumerated list (year + spoken time)")
else: fail(f"year cards != enumerated list: {YEAR_CARDS}")
for txt, t0 in YEAR_CARDS:
    if not is_word_start(t0): fail(f"year card {txt!r} t0={t0} is not a word start")
_ys = sorted(v for _, v in YEAR_CARDS)
if all(_ys[i] + YEAR_DUR <= _ys[i+1] + 1e-9 for i in range(len(_ys)-1)): ok("no two year cards overlap")
else: fail("two year cards overlap")

# ================= 26. photo in every composition =================
def _primary_card(t):
    landed = [c for c in cards if c["t0"] <= t]
    if not landed: return None
    C = cam(t)
    return min(landed, key=lambda c: (to_screen(c["c"], C)[0]-W/2)**2 + (to_screen(c["c"], C)[1]-H/2)**2)
_bad_comp = []
_t = min(c["t0"] for c in cards)
while _t <= TITLE_T:
    _C = cam(_t)
    _hw, _hh = 960 / _C[2], 540 / _C[2]
    _vx0, _vy0, _vx1, _vy1 = _C[0]-_hw, _C[1]-_hh, _C[0]+_hw, _C[1]+_hh
    _okc = False
    for _c in cards:
        if _c["kind"] != "make_card" or _c["t0"] > _t: continue
        _x0, _y0, _x1, _y1 = _c["rect"]
        if _x0 < _vx1 and _vx0 < _x1 and _y0 < _vy1 and _vy0 < _y1:
            _okc = True; break
    if not _okc: _bad_comp.append(round(_t, 1))
    _t += 1.0
if not _bad_comp: ok("photo in every composition (0 failing 1s samples)")
else: fail(f"photo missing from composition at {_bad_comp}")

# ================= 27. camera-time photo-led share =================
_n_photo = _n_tot = 0
_t = 0.0
while _t <= DUR:
    _pc = _primary_card(_t)
    if _pc is not None:
        _n_tot += 1
        if _pc["kind"] == "make_card": _n_photo += 1
    _t += 0.5
_pct = 100 * _n_photo / _n_tot if _n_tot else 0
print(f"photo-led camera time: {_n_photo*0.5:.1f}s / {DUR}s = {_pct:.1f}%")
if _pct >= 70: ok(f"photo-led {_pct:.1f}% >= 70%")
else: fail(f"photo-led {_pct:.1f}% < 70%")

# ================= 28. place/person mapping =================
MAPPING = [('Julius Caesar', 15.33, {'caesar_tusculum', 'caesar_chiaramonti', 'caesar_denarius'}), ('Sulla', 42.75, {'sulla'}), ('Pompey', 79.9, {'pompey'}), ('Crassus', 142.33, {'crassus'}), ('Vercingetorix', 116.24, {'vercingetorix'}), ('Cleopatra', 203.52, {'cleopatra'}), ('Brutus', 283.93, {'eid_mar_obv'}), ('Cassius', 276.27, {'eid_mar_obv'}), ('Mark Antony', 260.04, {'antony'}), ('Octavian', 509.16, {'augustus'}), ('Cicero', 548.51, {'cicero'}), ('Lepidus', 539.89, {'lepidus'}), ('Ptolemy', 197.93, {'alexandria'}), ('Servilia', 289.53, {'caesar_chiaramonti'}), ('Calpurnia', 344.04, {'curia_julia'}), ('Spurinna', 324.94, {'eid_mar_obv'}), ('Decimus Brutus', 355.77, {'caesar_tusculum'}), ('Artemidorus', 372.13, {'caesar_denarius'}), ('Cimber', 411.61, {'caesar_tusculum'}), ('Casca', 426.31, {'camuccini'}), ('Trebonius', 402.25, {'theatre_pompey'}), ('Gaul', 17.12, {'alesia'}), ('Rubicon', 162.99, {'rubicon'}), ('Rhine', 107.2, {'rhine'}), ('Britain', 110.54, {'dover'}), ('Alesia', 112.05, {'alesia', 'vercingetorix'}), ('Pharsalus', 190.24, {'pompey'}), ('Egypt', 195.23, {'alexandria', 'cleopatra'}), ('Carthage', 228.83, {'carthage'}), ('Corinth', 229.36, {'corinth'}), ('Parthia', 315.83, {'carrhae'}), ('Rome', 597.02, {'forum'}), ('Curia of Pompey', 387.14, {'theatre_pompey', 'largo_argentina'}), ('Capitol', 479.4, {'capitoline'}), ('Philippi', 554.27, {'philippi'}), ('Actium', 590.41, {'actium'}), ('Senate', 350.76, {'curia_julia'}), ('Venus', 35.93, {'caesar_tusculum'}), ('Pirates', 54.99, {'caesar_tusculum'})]
for _label, _mt, _stems in MAPPING:
    _seen_pic = False
    _t = _mt
    while _t <= _mt + 12.0:
        _pc = _primary_card(_t)
        if _pc is not None and _pc["kind"] == "make_card" and _pc["img"] in _stems:
            _seen_pic = True; break
        _t += 0.5
    if _seen_pic: print(f"ok:   {_label} pictured (mention {_mt}, photo in {_stems})")
    else: fail(f"{_label} (mention {_mt}) never pictured by {_stems} within 12s")

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
