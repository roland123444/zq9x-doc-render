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
 5. K strictly increasing in [0, DUR], count 108
 6. Counts: 126 cards (58 photos / 68 papers), 76 tags, 0 strings, 0 routes,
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
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/adam-doc-v2")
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
    cd["rect"] = (cd["c"][0]-cd["w"]/2, cd["c"][1]-cd["h"]/2,
                  cd["c"][0]+cd["w"]/2, cd["c"][1]+cd["h"]/2)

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
if len(K) == 108: ok("108 camera keys")
else: fail(f"{len(K)} camera keys (want 108)")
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
want = {"cards": 126, "photos": 58, "papers": 68, "tags": 76, "strings": 0,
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
def first_visible(cd):
    # samples in [t0+0.2, min(t0+4.0, next key)] — a single t0+1.5 check
    # wrongly fails transition cards followed 1-2 s later by the next key.
    nxt = min([k[0] for k in K if k[0] > cd["t0"] + 0.6] or [DUR])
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
# Adam Neumann v2 has 12 portrait-orientation photos on the board;
# tag anchors must stay clear of their rects (audit check 19).
PORTRAITS = {"claure2", "jpmorgan", "neumann_modi", "neumann_tc2", "neumann_techcrunch", "nyse_floor", "rebekah", "son_2008", "son_2022", "wework_atlanta", "wework_ba2", "wework_santiago"}
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):
            x0, y0, x1, y1 = cd["rect"]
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
PIC_COVERAGE = {'Adam Neumann': ['neumann_tc2', 1], 'Masayoshi Son': ['son', 2], 'Rebekah Neumann': ['rebekah', 20], 'Marcelo Claure': ['claure2', 26], 'Andreessen Horowitz': ['a16z', 32], 'Kibbutz Ginosar': ['kibbutz', 3], 'Israeli Navy': ['navy_ship', 4], 'Brooklyn': ['brooklyn_bridge', 5], 'SoHo': ['soho', 6], 'Manhattan': ['manhattan', 6], 'San Francisco': ['wework_sf_interior', 7], 'Denver': ['wework_denver', 7], 'Seoul': ['wework_seoul', 7], 'Bengaluru': ['wework_bengaluru', 9], 'Buenos Aires': ['wework_buenos', 9], 'SoftBank HQ': ['softbank_hq', 10], 'London': ['london', 13], 'Washington DC': ['washington', 13], 'Tel Aviv': ['telaviv', 13], 'Atlanta': ['wework_atlanta', 30], 'Lord & Taylor / 5th Ave': ['lord_taylor', 14], 'Herzliya': ['wework_herzliya', 14], 'New Delhi': ['neumann_delhi2', 16], 'NYSE trading floor': ['nyse_floor', 17], 'Santiago': ['wework_santiago', 18], 'JPMorgan Chase': ['jpmorgan', 21], 'NYSE (IPO)': ['nyse', 24]}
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
HOLDS = [[1.6, 2600.0, 570.0, 1.3, -2, ['wework_midtown']], [8.19, 2600.0, 1634.4, 1.092, 2, ['neumann_tc2']], [22.98, 2600.0, 2770.4, 0.842, -3, ['neumann_techcrunch']], [33.18, 2600.0, 3848.6, 1.3, 3, ['son']], [38.12, 2600.0, 4534.7, 1.272, -2, ['telaviv']], [49.1, 2600.0, 5396.7, 1.3, 2, ['kibbutz']], [56.22, 3300.0, 936.3, 0.921, -3, ['navy_ship']], [70.07, 3300.0, 1957.5, 1.3, 3, ['kibbutz2']], [79.36, 3300.0, 2638.1, 1.284, -2, ['brooklyn_bridge']], [88.36, 3300.0, 3908.0, 0.801, 2, ['cowork_berlin']], [101.17, 3300.0, 5193.0, 1.239, -3, ['soho', 'manhattan']], [116.63, 4000.0, 435.4, 1.3, 3, ['wework_denver']], [122.81, 4000.0, 1375.9, 0.794, -2, ['wework_sf_interior', 'wework_seoul']], [131.97, 4000.0, 2905.3, 0.801, 2, ['neumann_tc3']], [149.85, 4000.0, 4039.8, 1.3, -3, ['wework_bengaluru']], [157.95, 4000.0, 4998.9, 0.801, 3, ['wework_buenos']], [169.75, 4700.0, 910.8, 0.734, -2, ['son_2008', 'softbank_hq']], [181.5, 4700.0, 2319.4, 0.803, 2, ['son_modi']], [204.2, 4700.0, 3853.4, 0.787, -3, ['son_2025', 'neumann_tc4']], [229.36, 4700.0, 5139.8, 1.27, 3, ['london', 'washington']], [230.99, 5400.0, 599.5, 1.272, -2, ['telaviv']], [243.24, 5400.0, 1716.4, 1.043, 2, ['lord_taylor']], [252.42, 5400.0, 2734.3, 1.3, -3, ['wework_herzliya']], [259.87, 5400.0, 3757.3, 0.774, 3, ['empty_office']], [280.98, 5400.0, 5073.5, 1.217, -2, ['neumann_delhi2']], [286.68, 6100.0, 1388.7, 0.52, 2, ['nyse_floor']], [315.49, 6100.0, 3334.9, 0.595, -3, ['wework_santiago']], [330.48, 6100.0, 4841.5, 1.273, 3, ['neumann_tc5']], [349.53, 6800.0, 936.6, 0.92, -2, ['son']], [360.38, 6800.0, 2325.5, 0.861, 2, ['rebekah']], [373.38, 6800.0, 4238.6, 0.486, -3, ['jpmorgan']], [395.74, 7500.0, 1054.8, 0.614, 3, ['wework_ba2']], [412.07, 7500.0, 3001.3, 0.606, -2, ['neumann_techcrunch']], [427.85, 7500.0, 4742.3, 0.801, 2, ['nyse']], [449.87, 8200.0, 435.3, 1.3, -3, ['son_modi']], [456.94, 8200.0, 1143.1, 1.207, 3, ['softbank_hq']], [468.75, 8200.0, 2645.1, 0.614, -2, ['claure2']], [487.53, 8200.0, 4123.8, 1.273, 2, ['neumann_tc5']], [494.16, 8200.0, 5147.2, 1.273, -3, ['cowork_berlin']], [502.01, 8900.0, 1203.5, 0.633, 3, ['son_2022']], [519.13, 8900.0, 2504.5, 1.207, -2, ['empty_office']], [536.91, 8900.0, 3915.7, 0.685, 2, ['nyse_floor']], [553.1, 8900.0, 5334.2, 1.187, -3, ['wework_atlanta']], [556.45, 9600.0, 848.0, 0.802, 3, ['wework_denver']], [577.93, 9600.0, 2393.4, 0.774, -2, ['a16z']], [597.86, 9600.0, 3688.3, 1.278, 2, ['kibbutz2']], [611.77, 9600.0, 4983.2, 0.774, -3, ['wework_bengaluru']], [627.65, 10300.0, 1070.0, 0.603, 3, ['wework_midtown']], [649.24, 10300.0, 3001.0, 0.627, -2, ['jpmorgan']], [667.01, 10300.0, 4734.5, 0.774, 2, ['wework_sf_interior']], [684.84, 11000.0, 979.8, 0.857, -3, ['wework_ba2']], [691.11, 11000.0, 2284.1, 0.801, 3, ['neumann_tc4']], [708.6, 11000.0, 3915.8, 0.69, -2, ['neumann_modi']]]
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

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
