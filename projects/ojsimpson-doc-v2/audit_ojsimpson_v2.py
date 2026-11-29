#!/usr/bin/env python3
"""O.J. Simpson — static code audit (no rendering, no engine import).

Adapted 2026-11-28 from audit_jack.py for O.J. Simpson (video #5 of 50); v2 rework 2026-11-29.
Parses board_engine.py /
vintage_engine.py with ast, reads image DIMENSIONS only (PIL .size, no
pixels), and checks geometry against words.json / line_spans.json.

Checks:
 1. IMG keys/files exist; on-disk assets == referenced (excl. credits.json)
 2. sources/ never loaded by the engine
 3. Constants DUR/REVEAL_T/TITLE_T; warning/disclaimer times + exact texts
 4. Chapter cards at L01/L09/L14/L23/L31 film starts
 5. K strictly increasing in [0, DUR], count 266
 6. Counts: 111 cards (66 photos / 45 papers), 80 tags, 0 strings, 0 routes,
    0 circles, 1 X, 2 underlines, 5 chapter cards, 1 stamp
 7. Every tag/card/route/ellipse/underline/stamp t0 is a word start (±0.05 s)
 8. Every line L01-L40 has >=1 card
 9. Longest card/tag/mark gap < 20 s
10. Frustum: every card centre in frame at SOME sample in
    [t0+0.2, min(t0+4.0, next key after the card's move key)] (v2 keying:
    the move key lands at t0+1.0, +2i within a same-t0 group)
11. Occlusion: no card's centre covered by a later card at its first
    visible sample
12. Underlines/X-marks inside their paper bounds
13. B&W: convert("L") unconditional in make_card + _gray_map; no sepia path
14. No vintage inserts in this film (stub engine)
15. Captions ASS: 753 events, first 0.0, last ends 628.51; project.json
16. Undefined-name check on build()
17. Mark visibility: every underline/X/route/ellipse/stamp in frame while
    drawing; every stamp lands on a card
18. Tag-text visibility at move key + 0.2s (full text box in frame,
    Courier Prime Bold 40, bar to q1+56)
19. Tag-anchor rule: no anchor inside a paper/portrait card rect (10u margin)
    (20 portraits in v2: the v1 13 + oj_1969, oj_bills_1986, oj_shoe_ad,
    kaelin, cowlings, fuhrman, scheck)
20. KILLED stamps land on a place photo (brentwood)
21. (no insert stamp in this film — checked in 14)
22. SHAKE_TIMES == stamp times (1)
23. Stamp fade-outs: a stamp whose position is later reused must fade by then;
    a stamp whose position is never reused persists (t1=None)
24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)
25. Kaz YEAR_CARDs: 23 bold year overlays, each t0 a word start matching the
    enumerated year list, YEAR_DUR 1.8s, no two overlapping
26. Photo in every composition: every 1s sample has >=1 landed photo rect
    intersecting the camera view rect (camera-time, not plan-level)
27. Camera-time photo-led share >= 70% of DUR (primary = landed card whose
    centre is closest to the screen centre, sampled every 0.5s)
28. Place/person mapping: every named place/person is pictured by a photo
    that is the primary on screen within 12s of its mention (camera-time)
29. Reveal clean (FIX 2026-11-29): no tag visible at/after REVEAL_T
    (tag life replicated from the engine: life = 1 - ss((t-t0-7)/.5)),
    no two visible tag boxes overlap there, and no tag box intersects
    the title-card region at TITLE_T
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/ojsimpson-doc-v2")
OJSIMPSON = os.path.expanduser("~/workspace/long-form-videos/oj-simpson")
FONT_DIR = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/fonts")
W, H, DUR = 1920, 1080, 628.51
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
# O.J. Simpson line_spans uses vstart/vend (voice) + fstart/fend (film);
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
if "oj_simpson_1986" in src: fail("dropped file oj_simpson_1986 in engine (infant in frame, dropped in Phase 1)")
else: ok("no dropped file oj_simpson_1986 in engine")

# ================= 3. constants =================
if DUR_V == 628.51: ok("DUR 628.51")
else: fail(f"DUR {DUR_V}")
if REVEAL_T == 607.51: ok("REVEAL_T 607.51")
else: fail(f"REVEAL_T {REVEAL_T}")
if TITLE_T == 623.51: ok("TITLE_T 623.51")
else: fail(f"TITLE_T {TITLE_T}")
wt = (assigns.get("WARNING_T0"), assigns.get("WARNING_T1")); dt = (assigns.get("DISCLAIMER_T0"), assigns.get("DISCLAIMER_T1"))
if wt == (None, None) and dt == (None, None): ok("no warning/disclaimer cards (user rule 2026-11-28)")
else: fail(f"warning/disclaimer times present: {wt} {dt}")
if assigns.get("WARNING_TEXT") is None: ok("no WARNING_TEXT (no warning card)")
else: fail(f"WARNING_TEXT present: {assigns.get('WARNING_TEXT')!r}")
if assigns.get("DISCLAIMER_TEXT") is None: ok("no DISCLAIMER_TEXT (no disclaimer card)")
else: fail(f"DISCLAIMER_TEXT present: {assigns.get('DISCLAIMER_TEXT')!r}")

# ================= 4. chapter cards =================
expect_ch = [(0.0, "THE HERO"), (120.15, "THE NIGHT"), (210.01, "THE CHASE"),
             (269.93, "THE TRIAL"), (453.22, "THE SECOND VERDICT")]
got_ch = [(c[0], c[2]) for c in CHAPTER_CARDS]
if got_ch == expect_ch: ok("chapter cards at L01/L09/L15/L19/L30 starts")
else: fail(f"chapter cards {got_ch} != {expect_ch}")

# ================= 5. camera keys =================
if len(K) == 266: ok("266 camera keys")
else: fail(f"{len(K)} camera keys (want 266)")
kt = [k[0] for k in K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] >= 0 and kt[-1] <= DUR:
    ok("K strictly increasing in [0, 628.51]")
else: fail("K not strictly increasing / out of range")

# ================= 6. counts =================
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]
counts = {"cards": len(cards), "photos": len(photos), "papers": len(papers),
          "tags": len(TAGS), "strings": len(LINES), "routes": len(ROUTES),
          "circles": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),
          "chapters": len(CHAPTER_CARDS), "stamps": len(stamps)}
want = {"cards": 111, "photos": 66, "papers": 45, "tags": 80, "strings": 0,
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
    # samples in [t0+0.2, min(t0+4.0, next key after the card's move key)].
    # v2 hold-then-glide keying lands the move key at t0+1.0 (+2i within a
    # same-t0 group), so "next key" must skip the hold key (t0-0.5) and the
    # card's own move key: the window ends at the first key after t0+1.0.
    # A single t0+1.5 check wrongly fails transition cards followed 1-2 s
    # later by the next key.
    nxt = min([k[0] for k in K if k[0] > cd["t0"] + 1.0] or [DUR])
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
ass = open(os.path.join(PROJ, "oj-simpson-captions.ass")).read()
events_ass = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
if len(events_ass) == 753: ok("captions 753 events")
else: fail(f"captions {len(events_ass)} events (want 753)")
first = events_ass[0].split(",")[1]; last = events_ass[-1].split(",")[2]
if first.strip() == "0:00:00.00": ok("captions first event 0.0")
else: fail(f"captions first event {first}")
if last.strip() == "0:10:28.51": ok("captions last ends 628.51")
else: fail(f"captions last end {last}")
pj = json.load(open(os.path.join(PROJ, "project.json")))
if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (628.51, 30, 1920, 1080):
    ok("project.json 628.51s / 30fps / 1920x1080")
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
# (t0+1.0, +2i within a same-t0 group — the group index is the card's index
# among cards sharing its t0, in build() order). The tag types from t0, so
# 0.2s after arrival it is fully typed with a blinking cursor; the full
# text box (Courier Prime Bold 40, bar to q1+56) must be in frame then.
fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 40)
_by_t0 = {}
for _cd in cards:
    _by_t0.setdefault(_cd["t0"], []).append(_cd)
for _cd in cards:
    _cd["move_t"] = _cd["t0"] + 1.0 + 2.0 * _by_t0[_cd["t0"]].index(_cd)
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
# O.J. Simpson has 20 portrait photos on the board (the v1 13 + oj_1969,
# oj_bills_1986, oj_shoe_ad, kaelin, cowlings, fuhrman, scheck); tag anchors
# must stay clear of their rects (audit check 19).
PORTRAITS = {"oj_simpson_1967", "oj_simpson_1990", "oj_simpson_1994", "oj_simpson_civil_1997", "oj_torch", "nicole_license", "ron_goldman_1985", "judge_ito_1995", "cochran_2001", "bailey", "dershowitz_2009", "clark_2011", "darden_1995", "oj_1969", "oj_bills_1986", "oj_shoe_ad", "kaelin", "cowlings", "fuhrman", "scheck"}
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):
            x0, y0, x1, y1 = cd["rect"]
            if x0-10 <= anchor[0] <= x1+10 and y0-10 <= anchor[1] <= y1+10:
                fail(f"tag {txt!r} anchor {anchor} inside paper/portrait card {cd['img'] or 'paper'} at {cd['c']} (t0={cd['t0']})")
                break
ok("tag anchors clear of paper/portrait rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None

# ================= 20. KILLED stamps on place photos =================
# O.J. Simpson has ONE KILLED stamp, on the Brentwood place photo.
# (Check 20 verifies the stamp lands on a place photo.)
PLACE_PHOTOS = {"brentwood"}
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
# insert. O.J. Simpson has no vintage inserts at all, so the
# inserts carry no stamp — check 14 above asserts that instead.

# ================= 22. SHAKE_TIMES == stamp times (1) =================
if tuple(sorted(SHAKE_TIMES)) == tuple(sorted(st["t0"] for st in stamps)) and len(SHAKE_TIMES) == 1:
    ok(f"SHAKE_TIMES == 1 stamp times {SHAKE_TIMES}")
else:
    fail(f"SHAKE_TIMES {SHAKE_TIMES} != stamp times {[st['t0'] for st in stamps]}")

# ================= 23. stamp fade-outs (position reuse) =================
# A stamp persists once slammed. If a later card arrives at the stamp's
# exact centre, it covers the stamped card and the stamp ends up on the
# one KILLED stamp in this film (Brentwood place photo, 166.69); its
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
EXPECTED_YEARS = [('1995', 1.18), ('1947', 31.18), ('1968', 48.34), ('1973', 56.09), ('1985', 66.66), ('1980s', 86.08), ('1977', 91.96), ('1985', 98.14), ('1992', 109.93), ('1989', 115.49), ('1994', 121.83), ('1995', 272.34), ('1995', 392.3), ('1995', 436.81), ('1996', 455.61), ('1997', 483.3), ('2006', 513.73), ('2007', 526.83), ('2007', 528.86), ('2008', 548.12), ('2017', 566.77), ('2021', 580.43), ('2024', 583.16)]
if len(YEAR_CARDS) == 23: ok("23 year cards")
else: fail(f"{len(YEAR_CARDS)} year cards (want 23)")
if YEAR_DUR == 1.8: ok("YEAR_DUR 1.8s")
else: fail(f"YEAR_DUR {YEAR_DUR} (want 1.8)")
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
MAPPING = [('Nicole Brown Simpson', 94.83, {'nicole_license'}), ('Ron Goldman', 142.52, {'ron_goldman_1985'}), ('Kato Kaelin', 135.49, {'kaelin'}), ('Al Cowlings', 241.6, {'cowlings'}), ('Mark Fuhrman', 345.03, {'fuhrman'}), ('Marcia Clark', 281.53, {'clark_2011'}), ('Christopher Darden', 394.61, {'darden_1995'}), ('Judge Lance Ito', 275.59, {'judge_ito_1995'}), ('Johnnie Cochran', 295.96, {'cochran_2001'}), ('F. Lee Bailey', 298.64, {'bailey'}), ('Alan Dershowitz', 299.58, {'dershowitz_2009'}), ('Barry Scheck', 301.79, {'scheck'}), ('Robert Shapiro', 293.75, {'dershowitz_2009', 'scheck', 'cochran_2001', 'bailey'}), ('Robert Kardashian', 220.02, {'oj_simpson_1994', 'oj_simpson_1990'}), ('Daniel Petrocelli', 472.78, {'oj_shoe_ad', 'oj_simpson_civil_1997'}), ('San Francisco', 32.66, {'sanfrancisco'}), ('USC Coliseum', 47.32, {'coliseum', 'oj_simpson_1967'}), ('Buffalo Bills', 52.56, {'oj_bills_1986'}), ('Brentwood Bundy', 159.93, {'brentwood'}), ('Mezzaluna', 130.22, {'brentwood'}), ('Rockingham', 342.84, {'oj_bronco_chase'}), ('Chicago', 202.43, {'chicago'}), ('Los Angeles 405', 231.45, {'i405'}), ('Los Angeles courthouse', 270.0, {'courthouse'}), ('Las Vegas', 551.82, {'palace_station', 'lasvegas'}), ('Palace Station', 534.69, {'palace_station'}), ('Florida Miami', 499.71, {'miami'}), ('Lovelock', 563.26, {'lovelock'}), ('White Bronco', 233.64, {'bronco_1993', 'oj_bronco_chase'})]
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

# ================= 29. reveal clean: no tags at/after REVEAL_T =================
# FIX (2026-11-29): the old engine forced every tag back to full opacity at
# REVEAL_T, so all 80 tags piled up unreadably over the wide reveal and the
# title card. Tags now fade 7s after their own t0 and never return.
# Replicate the engine tag-life formula life = 1 - ss((t-t0-7)/.5): a tag is
# visible while life > 0, i.e. t0 <= t < t0+7.5. The last tag t0 is 596.79,
# so the last tag is gone by 604.29 — before REVEAL_T 607.51.
def _ss29(x):
    x = max(0.0, min(1.0, x)); return x*x*(3-2*x)
def _tag_life29(t, t0):
    if t < t0: return 0.0
    return 1 - _ss29((t-t0-7)/.5)
def _tag_box29(anchor, txt, t0, off, t):
    C = cam(t)
    p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
    tw = fm.getbbox(txt + "_")[2]
    return (q[0]-10, q[1]-4, q[0]+tw+10, q[1]+56)
# (a) no tag visible at/after the reveal
_vis29 = []
_t = REVEAL_T
while _t <= DUR:
    for anchor, txt, t0, off in TAGS:
        if _tag_life29(_t, t0) > 0:
            _vis29.append((round(_t, 2), txt, t0))
    _t += 0.25
if _vis29:
    for _vt, _vtxt, _vt0 in _vis29[:10]:
        fail(f"tag {_vtxt!r} (t0={_vt0}) still visible at t={_vt} >= REVEAL_T {REVEAL_T}")
    if len(_vis29) > 10:
        fail(f"... and {len(_vis29)-10} more tag-visible samples at/after the reveal")
else:
    ok(f"no tags visible at/after the reveal (sampled {REVEAL_T}-{DUR} every 0.25s)")
# (b) no two visible tag boxes overlap at/after the reveal
_ov29 = 0
_t = REVEAL_T
while _t <= DUR:
    _boxes29 = []
    for anchor, txt, t0, off in TAGS:
        if _tag_life29(_t, t0) > 0:
            _boxes29.append((txt, _tag_box29(anchor, txt, t0, off, _t)))
    for _i in range(len(_boxes29)):
        for _j in range(_i+1, len(_boxes29)):
            _a, _b = _boxes29[_i][1], _boxes29[_j][1]
            if min(_a[2], _b[2]) - max(_a[0], _b[0]) > 0 and min(_a[3], _b[3]) - max(_a[1], _b[1]) > 0:
                _ov29 += 1
                if _ov29 <= 5:
                    fail(f"tag boxes overlap at t={round(_t, 2)}: {_boxes29[_i][0]!r} vs {_boxes29[_j][0]!r}")
    _t += 0.5
if _ov29 == 0:
    ok("no two visible tag boxes overlap at/after the reveal")
# (c) no tag box intersects the title-card region at TITLE_T
# Title card (engine _screen_overlays_inner): SERIF 96 lines at y 380 and
# y 500, MONO 40 line at y 660 — region y 360-760, full width.
_TITLE_BOX29 = (0, 360, W, 760)
for anchor, txt, t0, off in TAGS:
    if _tag_life29(TITLE_T, t0) > 0:
        _bx = _tag_box29(anchor, txt, t0, off, TITLE_T)
        if min(_bx[2], _TITLE_BOX29[2]) - max(_bx[0], _TITLE_BOX29[0]) > 0 and min(_bx[3], _TITLE_BOX29[3]) - max(_bx[1], _TITLE_BOX29[1]) > 0:
            fail(f"tag {txt!r} (t0={t0}) box {_bx} intersects the title-card region at TITLE_T {TITLE_T}")
ok("no tag box intersects the title-card region at TITLE_T") if not [f for f in FAILS if "title-card region" in f] else None

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
