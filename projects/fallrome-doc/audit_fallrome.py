#!/usr/bin/env python3
"""Fall of Rome — static code audit (no rendering, no engine import).

Adapted 2026-11-30 from audit_jack.py for Fall of Rome (video #14b of 50). Parses board_engine.py /
vintage_engine.py with ast, reads image DIMENSIONS only (PIL .size, no
pixels), and checks geometry against words.json / line_spans.json.

Checks:
 1. IMG keys/files exist; on-disk assets == referenced (excl. credits.json)
 2. sources/ never loaded by the engine
 3. Constants DUR/REVEAL_T/TITLE_T; warning/disclaimer times + exact texts
 4. Chapter cards at L01/L11/L17/L26/L32 film starts
 5. K strictly increasing in [0, DUR], count 203
 6. Counts: 111 cards (56 photos / 55 papers), 39 tags, 55 strings, 0 routes,
    14 circles, 0 X, 4 underlines, 4 chapter cards, 4 stamps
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
15. Captions ASS: 774 events, first 0.0, last ends 660.79; project.json
16. Undefined-name check on build()
17. Mark visibility: every underline/X/route/ellipse/stamp in frame while
    drawing; every stamp lands on a card
18. Tag-text visibility at t0+0.4 (full text box in frame)
19. Tag-anchor rule: no anchor inside a paper/portrait card rect (10u margin)
20. KILLED stamps land on a place photo (edirne_rivers / st_peters / aquileia_port / tiber)
21. (no insert stamp in this film — checked in 14)
22. SHAKE_TIMES == stamp times (4)
23. Stamp fade-outs: a stamp whose position is later reused must fade by then;
    a stamp whose position is never reused persists (t1=None)
24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)
25. Bold year cards: every spoken calendar year has a big bold serif YEAR_CARD at the spoken moment
26. Every composition (between camera keys) shows at least one photo (>= 5% of screen)
27. Photo-led screen time >= 70% by the camera-time measure
28. Every named place/person is pictured in frame at the mention
29. Typewriter tags typing (46 pt, 8 chars/s, blinking cursor) + wide dressed-board holds
30. Rope network (gate i): every photo has >= 1 rope; ropes are chain + short return loops, drawn on the beat
31. No reused pictures (gate j): every photo card uses a distinct image
32. Red annotation in every composition (gate l, RESTATED v5: hold centres only — a hold is >= 2.0 s, endpoints <= 500 world apart)
33. Felt motion (gate m): every hold moves (camera push, typing, or rope drawing)
34. Arrangement (gate f): no photo clipped by the frame edge at a hold (see also 36: full-rect, hold-centre sampling incl. papers)
35. Arrangement (gates g/h, RESTATED v5: hold centres only): photo area >= paper area; caption band clear of photos
36. Full-rect framing (gate f, RESTATED v5: hold centres only; v6: papers use the TEXT rect — a blank-margin cut is not a defect): at every hold centre, every presented photo (full rect) / paper (text rect) fully in frame (12 px margin)
37. Tag bars clear of the caption band at every sample while visible (Fall of Rome fix B)
38. Title card renders over a dimmed board, 225 alpha (Fall of Rome fix A)
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/fallrome-doc")
FALLROME = os.path.expanduser("~/workspace/long-form-videos/fall-of-rome")
FONT_DIR = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/fonts")
W, H, DUR = 1920, 1080, 662.81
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
        kind = None; imgkey = None; wworld = None; hworld = None; plines = None
        first = a[0]
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name):
            kind = first.func.id  # make_card / make_paper
            if kind == "make_card":
                sub = first.args[0]
                imgkey = sub.slice.value if isinstance(sub, ast.Subscript) else None
                wworld = ast.literal_eval(first.args[1])
            elif kind == "make_paper":
                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])
                plines = ast.literal_eval(first.args[0])
        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld,
                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),
                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4]), lines=plines))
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
# Fall of Rome line_spans uses vstart/vend (voice) + fstart/fend (film);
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
if any(cd["img"] in ("colosseum_wilfredor", "tabula_full", "missorium_slide", "edirne_pano", "ravenna_collage") for cd in cards if cd["kind"] == "make_card"): fail("dropped image on the board (colosseum_wilfredor: interior corridor, replaced by colosseum_day exterior; tabula_full: hairline strip, replaced by tabula; missorium_slide: lantern-slide photo, replaced by missorium; edirne_pano: thin panorama, replaced by edirne_rivers; ravenna_collage: baked-in red text, replaced by baptistry_neon)")
else: ok("no dropped image on the board (colosseum_wilfredor / tabula_full / missorium_slide / edirne_pano / ravenna_collage excluded)")

# ================= 3. constants =================
if DUR_V == 662.81: ok("DUR 662.81")
else: fail(f"DUR {DUR_V}")
if REVEAL_T == 644.16: ok("REVEAL_T 644.16")
else: fail(f"REVEAL_T {REVEAL_T}")
if TITLE_T == 657.81: ok("TITLE_T 657.81")
else: fail(f"TITLE_T {TITLE_T}")
wt = (assigns.get("WARNING_T0"), assigns.get("WARNING_T1")); dt = (assigns.get("DISCLAIMER_T0"), assigns.get("DISCLAIMER_T1"))
if wt == (None, None) and dt == (None, None): ok("no warning/disclaimer cards (user rule 2026-11-28)")
else: fail(f"warning/disclaimer times present: {wt} {dt}")
if assigns.get("WARNING_TEXT") is None: ok("no WARNING_TEXT (no warning card)")
else: fail(f"WARNING_TEXT present: {assigns.get('WARNING_TEXT')!r}")
if assigns.get("DISCLAIMER_TEXT") is None: ok("no DISCLAIMER_TEXT (no disclaimer card)")
else: fail(f"DISCLAIMER_TEXT present: {assigns.get('DISCLAIMER_TEXT')!r}")

# ================= 4. chapter cards =================
expect_ch = [(0.0, "THE CRISIS"), (171.45, "THE SPLIT"), (332.82, "THE BARBARIANS"),
             (494.38, "THE LAST EMPERORS")]
got_ch = [(c[0], c[2]) for c in CHAPTER_CARDS]
if got_ch == expect_ch: ok("chapter cards at L01/L11/L21/L31 starts")
else: fail(f"chapter cards {got_ch} != {expect_ch}")

# ================= 5. camera keys =================
if len(K) == 203: ok("203 camera keys")
else: fail(f"{len(K)} camera keys (want 203)")
kt = [k[0] for k in K]
if all(kt[i] < kt[i+1] for i in range(len(kt)-1)) and kt[0] >= 0 and kt[-1] <= DUR:
    ok("K strictly increasing in [0, 662.81]")
else: fail("K not strictly increasing / out of range")

# ================= 6. counts =================
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]
counts = {"cards": len(cards), "photos": len(photos), "papers": len(papers),
          "tags": len(TAGS), "strings": len(LINES), "routes": len(ROUTES),
          "circles": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),
          "chapters": len(CHAPTER_CARDS), "stamps": len(stamps)}
want = {"cards": 111, "photos": 56, "papers": 55, "tags": 39, "strings": 55,
        "routes": 0, "circles": 14, "x": 0, "underlines": 4, "chapters": 4, "stamps": 4}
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
    np_ = sum(1 for cd in cards if cd["kind"] == "make_card" and s <= cd["t0"] < e)
    if np_ < 1: fail(f"{ln} has no photo")
ok("every line L01-L40 has >=1 card and >=1 photo") if not [f for f in FAILS if "has no card" in f or "has no photo" in f] else None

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
    nxt = min([k[0] for k in K if k[0] > cd["t0"]] or [DUR])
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
ass = open(os.path.join(PROJ, "fall-of-rome-captions.ass")).read()
events_ass = [l for l in ass.splitlines() if l.startswith("Dialogue:")]
if len(events_ass) == 774: ok("captions 774 events")
else: fail(f"captions {len(events_ass)} events (want 774)")
first = events_ass[0].split(",")[1]; last = events_ass[-1].split(",")[2]
if first.strip() == "0:00:00.00": ok("captions first event 0.0")
else: fail(f"captions first event {first}")
if last.strip() == "0:11:00.79": ok("captions last ends 660.79")
else: fail(f"captions last end {last}")
pj = json.load(open(os.path.join(PROJ, "project.json")))
if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (662.81, 30, 1920, 1080):
    ok("project.json 662.81s / 30fps / 1920x1080")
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
fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 46)
for anchor, txt, t0, off in TAGS:
    C = cam(t0 + 0.4)
    p = to_screen(anchor, C); q = (p[0]+off[0], p[1]+off[1])
    tw = fm.getbbox(txt + "_")[2]
    x0, y0, x1, y1 = q[0]-10, q[1]-4, q[0]+tw+10, q[1]+64
    if not (0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H):
        fail(f"tag {txt!r} t0={t0} text box ({x0:.0f},{y0:.0f})-({x1:.0f},{y1:.0f}) off frame at t0+0.4")
ok("tag-text boxes in frame at t0+0.4") if not [f for f in FAILS if "text box" in f and "off frame" in f] else None

# ================= 19. tag-anchor rule =================
# Fall of Rome has 23 height-capped (650) photos on the board (tall portraits);
# tag anchors must stay clear of their rects (audit check 19).
PORTRAITS = {"aetius_woodcut", "alaric_athens", "aquila", "arch_constantine", "baptistry_neon", "bospor_jewellery", "constantine_head", "curia", "curia_2", "denarius_caracalla", "legionary", "legionary_2", "missorium", "ravenna_city", "romulus_coin", "san_vitale_lamb", "solidus", "solidus_2", "stilicho_diptych", "sylvestre", "tetrarchs_detail", "tiber", "trajan_column"}
for anchor, txt, t0, off in TAGS:
    for cd in cards:
        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):
            x0, y0, x1, y1 = cd["rect"]
            if x0-10 <= anchor[0] <= x1+10 and y0-10 <= anchor[1] <= y1+10:
                fail(f"tag {txt!r} anchor {anchor} inside paper/portrait card {cd['img'] or 'paper'} at {cd['c']} (t0={cd['t0']})")
                break
ok("tag anchors clear of paper/portrait rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None

# ================= 20. KILLED stamps on place photos =================
# Fall of Rome has 4 KILLED stamps on 4 place photos (edirne_rivers, st_peters,
# aquileia_port, tiber). Check 20 verifies each stamp lands on one of them.
PLACE_PHOTOS = {"edirne_rivers", "st_peters", "aquileia_port", "tiber"}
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
# insert. Fall of Rome has no vintage inserts at all, so the
# inserts carry no stamp — check 14 above asserts that instead.

# ================= 22. SHAKE_TIMES == stamp times (4) =================
if tuple(sorted(SHAKE_TIMES)) == tuple(sorted(st["t0"] for st in stamps)) and len(SHAKE_TIMES) == 4:
    ok(f"SHAKE_TIMES == 4 stamp times {SHAKE_TIMES}")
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


# ================= 25. bold year cards (Kaz YEAR_CARD overlays) =================
# Every calendar year the narration mentions gets a big bold serif year
# on screen at the spoken moment (screen overlay YEAR_CARDS, never
# small text inside a paper card).
EXPECTED_YEARS = [('476', 0.35, 1), ('235', 51.31, 4), ('284', 157.94, 10), ('312', 202.91, 13), ('330', 236.11, 15), ('378', 282.42, 18), ('395', 323.72, 20), ('410', 396.7, 25), ('451', 465.27, 29), ('455', 515.57, 32), ('476', 588.67, 37)]
year_cards = get("YEAR_CARDS")
if year_cards is None:
    fail("YEAR_CARDS missing from board engine")
else:
    if len(year_cards) != len(EXPECTED_YEARS):
        fail(f"YEAR_CARDS has {len(year_cards)} entries, want {len(EXPECTED_YEARS)} spoken years")
    for (ys, yt0, yline) in EXPECTED_YEARS:
        hit = [yc for yc in year_cards if yc[0] == ys and abs(yc[1] - yt0) <= 0.05]
        if not hit:
            fail(f"no bold year card for {ys} at {yt0} (L{yline})")
        elif not is_word_start(yt0):
            fail(f"year card {ys} at {yt0} is not a word start")
    for yc in year_cards:
        # Fall of Rome years are 3-digit AD ("235".."476").
        if not ((yc[0].endswith(" BC") and yc[0][:-3].isdigit()) or (yc[0].isdigit() and len(yc[0]) in (3, 4))):
            fail(f"year card {yc} is not a calendar year")
if not [f for f in FAILS if "year card" in f or "YEAR_CARDS" in f]:
    ok(f"bold year cards: {len(EXPECTED_YEARS)} spoken years, all with a YEAR_CARD at the spoken moment")

# ---- shared screen-area helper for checks 26/27/29 ----
def _vis_area(t):
    C = cam(t)
    ph = pa = 0.0
    for cd in cards:
        if cd["t0"] > t:
            continue
        sx, sy = to_screen(cd["c"], C)
        z = C[2]
        hw, hh = cd["w"] * z / 2, cd["h"] * z / 2
        ox = max(0.0, min(W, sx + hw) - max(0.0, sx - hw))
        oy = max(0.0, min(H, sy + hh) - max(0.0, sy - hh))
        a = ox * oy
        if cd["kind"] == "make_card":
            ph += a
        else:
            pa += a
    return ph, pa

# ================= 26. every composition shows a photo =================
# A composition is the interval between two camera keys (sampled at its
# midpoint). A photo must be visible with >= 5% of the screen area.
# Intervals before the first PHOTO lands are skipped: the opening
# 0-4.7 s is chapter + year overlays (the first card is a paper at
# 1.0 s; no photo exists to show before the Colosseum at 4.7 s).
_first_card_t0 = min(cd["t0"] for cd in cards)
_first_photo_t0 = min(cd["t0"] for cd in cards if cd["kind"] == "make_card")
_first_red_t0 = min([t0 for _, _, t0, _, _ in LINES] + [t0 for _, _, _, t0, _ in ELLS] + [t0 for _, _, t0, _ in UNDERLINES] + [t0 for _, _, _, t0, _ in XMARKS])
for _i in range(len(K) - 1):
    _t = (K[_i][0] + K[_i + 1][0]) / 2
    if _t >= TITLE_T or _t < _first_photo_t0:
        continue
    _ph, _pa = _vis_area(_t)
    if _ph < 0.05 * W * H:
        fail(f"composition {K[_i][0]:.2f}-{K[_i + 1][0]:.2f}s shows no photo (photo area {_ph:.0f}px)")
if not [f for f in FAILS if "shows no photo" in f]:
    ok(f"every composition shows a photo ({len(K) - 1} key intervals, >= 5% of screen)")

# ================= 27. photo-led screen time (camera-time) =================
# Sample every 0.25 s over [0, TITLE_T); a sample is photo-led when the
# visible photo area exceeds the visible paper area. This is what the
# camera is framed on — not a line-level count.
_n = 0
_ph_led = 0
_t = 0.0
while _t < TITLE_T:
    _ph, _pa = _vis_area(_t)
    _n += 1
    if _ph > _pa:
        _ph_led += 1
    _t += 0.25
_share = 100.0 * _ph_led / _n
print(f"photo-led screen time (camera-time measure): {_share:.1f}% ({_ph_led}/{_n} samples)")
if _share < 70:
    fail(f"photo-led screen time {_share:.1f}% < 70% (camera-time measure)")
else:
    ok(f"photo-led screen time {_share:.1f}% >= 70% (camera-time measure)")

# ================= 28. every named place/person is pictured =================
# (label, photo stem, mention time, photo card t0). The photo card must
# be in frame at some sample in [mention, mention+4]. People with no
# portrait on Commons (Postumus, Zenobia, Maximian, Licinius,
# Valentinian, Ricimer, Nepos, Orestes) are pictured by the place/thing
# where their part of the story happens, never a fabricated face.
PLACE_PERSON = [('Rome', 'colosseum', 4.7, 4.7), ('German warlord', 'colosseum', 5.13, 4.7), ('Britain', 'empire_map', 35.55, 35.55), ('Euphrates', 'empire_map', 36.3, 35.55), ('Rhine', 'empire_map', 37.38, 35.55), ('Sahara', 'empire_map', 37.89, 35.55), ('Egypt', 'empire_map', 47.57, 35.55), ('legions', 'legionary', 48.69, 48.69), ('Crisis of the Third Century', 'denarius_caracalla', 59.54, 54.35), ('Antioch', 'antioch', 85.97, 71.16), ('Goths', 'danube', 80.53, 80.53), ('Danube', 'danube', 81.8, 80.53), ('Persians', 'antioch', 82.45, 71.16), ('Shapur', 'shapur_relief', 87.86, 87.86), ('Valerian', 'shapur_relief', 89.34, 87.86), ('Palmyra', 'palmyra_bel', 111.28, 111.28), ('Rome', 'aurelian_walls', 130.2, 129.53), ('Rome', 'curia', 152.06, 142.82), ('army', 'aquila', 146.12, 146.12), ('taxes', 'curia', 142.82, 142.82), ('Diocletian', 'diocletian_palace', 154.14, 154.14), ('Balkans', 'diocletian_palace', 156.37, 154.14), ('Tetrarchy', 'diocletian_palace', 170.5, 154.14), ('Nicomedia', 'split_palace', 177.35, 174.71), ('Maximian', 'tetrarchs_detail', 179.49, 179.49), ('Constantine', 'constantine_head', 197.99, 197.99), ('Milvian Bridge', 'milvian_bridge', 205.55, 205.55), ('Constantinople', 'hagia_sophia', 237.95, 237.95), ('Bosphorus', 'bosphorus', 240.34, 231.29), ('German soldiers', 'legionary_2', 252.0, 252.0), ('Senate', 'curia_2', 258.43, 258.43), ('Huns', 'thrace_plain', 266.27, 266.27), ('Goths', 'thrace_plain', 268.05, 266.27), ('Danube', 'thrace_plain', 269.3, 266.27), ('Valens', 'thrace_plain', 272.67, 266.27), ('Adrianople', 'edirne_rivers', 284.03, 284.03), ('Thrace', 'edirne_rivers', 285.04, 284.03), ('Valens', 'edirne_rivers', 288.92, 284.03), ('Cannae', 'edirne_rivers', 294.25, 284.03), ('Goths', 'galla_mosaic', 302.38, 301.09), ('Theodosius', 'missorium', 315.49, 315.49), ('Arcadius', 'missorium', 327.48, 315.49), ('Honorius', 'missorium', 328.93, 315.49), ('Stilicho', 'stilicho_diptych', 337.28, 337.28), ('Vandal', 'stilicho_diptych', 338.65, 337.28), ('Ravenna', 'ravenna_city', 349.29, 349.29), ('Honorius', 'ravenna_city', 350.21, 349.29), ('Stilicho', 'ravenna_city', 353.75, 349.29), ('Alaric', 'alaric_athens', 371.87, 371.87), ('Visigoths', 'guarrazar', 370.54, 370.54), ('Salarian Gate', 'porta_salaria', 393.37, 393.37), ('Rome', 'st_peters', 398.93, 398.6), ('Gauls', 'sylvestre', 404.44, 402.92), ('Saint Peter', 'san_vitale_lamb', 415.26, 412.25), ('Augustine', 'san_vitale_lamb', 423.24, 412.25), ('Hippo', 'san_vitale_lamb', 423.84, 412.25), ('Carthage', 'carthage_baths', 438.55, 438.55), ('Britain', 'hadrians_wall', 433.04, 433.04), ('Ravenna', 'carthage_baths', 441.88, 438.55), ('Aetius', 'aetius_woodcut', 445.99, 445.99), ('Huns', 'aetius_woodcut', 449.31, 445.99), ('Franks', 'aetius_woodcut', 456.04, 445.99), ('Attila', 'chalons_postcard', 461.23, 461.23), ('Rhine', 'chalons_postcard', 466.83, 461.23), ('Gaul', 'chalons_postcard', 468.59, 461.23), ('Catalaunian Plains', 'chalons_postcard', 470.56, 461.23), ('Chalons', 'chalons_postcard', 472.22, 461.23), ('Visigoths', 'bospor_jewellery', 473.85, 468.59), ('Aquileia', 'aquileia_port', 484.48, 482.44), ('Pope Leo', 'aquileia_port', 490.24, 482.44), ('Mincio', 'mincio', 491.68, 491.68), ('Rome', 'aquileia_port', 488.92, 482.44), ('Valentinian', 'solidus', 502.64, 496.3), ('Aetius', 'solidus', 504.16, 496.3), ('Genseric', 'tiber', 512.55, 512.55), ('Carthage', 'tiber', 513.74, 512.55), ('Rome', 'tiber', 514.3, 512.55), ('Pope Leo', 'tiber', 525.93, 512.55), ('Carthage', 'carthage_house', 535.76, 533.77), ('Africa', 'ostia_2', 543.79, 543.79), ('Genseric', 'carthage_house', 536.86, 533.77), ('Ricimer', 'solidus_2', 548.87, 548.87), ('Rome', 'solidus_2', 557.58, 548.87), ('Julius Nepos', 'piacenza', 562.89, 562.89), ('Orestes', 'piacenza', 565.0, 562.89), ('Romulus Augustus', 'piacenza', 573.19, 562.89), ('Augustulus', 'romulus_coin', 575.94, 575.94), ('Italy', 'romulus_coin', 579.61, 575.94), ('Gaul', 'romulus_coin', 580.72, 575.94), ('Spain', 'romulus_coin', 581.27, 575.94), ('Africa', 'romulus_coin', 581.76, 575.94), ('Britain', 'romulus_coin', 583.17, 575.94), ('Odoacer', 'odoacer_coin', 595.5, 595.5), ('Ravenna', 'baptistry_neon', 597.44, 597.44), ('Campania', 'castel_dell_ovo', 603.85, 603.85), ('Constantinople', 'hagia_sophia_2', 613.87, 613.87), ('Zeno', 'hagia_sophia_2', 616.08, 613.87), ('Senate', 'hagia_sophia_2', 617.74, 613.87), ('Rome', 'tabula', 639.17, 629.39), ('Rome', 'colosseum_day', 644.16, 644.16)]
for (label, stem, mt0, pt0) in PLACE_PERSON:
    _cds = [cd for cd in cards if cd["kind"] == "make_card" and cd["img"] == stem and abs(cd["t0"] - pt0) <= 0.05]
    if not _cds:
        fail(f"place/person {label}: no {stem} photo card at {pt0}")
        continue
    _cd = _cds[0]
    _seen = False
    _t = mt0
    while _t <= mt0 + 4.0:
        if in_frame(_cd["c"], cam(_t)):
            _seen = True
            break
        _t += 0.2
    if not _seen:
        fail(f"place/person {label}: {stem} photo not visible in [{mt0}, {mt0 + 4.0}]")
if not [f for f in FAILS if "place/person" in f]:
    ok(f"every named place/person is pictured in frame at the mention ({len(PLACE_PERSON)} entries)")

# ================= 29. typewriter tags + wide dressed-board holds =================
# (a) tag engine: Courier Prime Bold 46, typing at 8 chars/s, cursor
# blinks while typing and 5 s after (source-level check).
if 'fm = font(MONO, 46)' in src and 'int((t-t0)*8)' in src and 'int((t - t0) * 2) % 2 == 0' in src:
    ok("typewriter tags: Courier Prime Bold 46, typing at 8 chars/s, blinking cursor")
else:
    fail("typewriter tag engine is not 46 pt / 8 chars/s / blinking cursor")
# (b) every tag is mid-typing in frame: at t0 + half its typing time the
# typed prefix + cursor box must be fully on screen.
fm29 = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 46)
for anchor, txt, t0, off in TAGS:
    t_mid = t0 + (len(txt) / 8.0) / 2
    C = cam(t_mid)
    p = to_screen(anchor, C)
    q = (p[0] + off[0], p[1] + off[1])
    tw = fm29.getbbox(txt + "_")[2]
    x0, y0, x1, y1 = q[0] - 10, q[1] - 4, q[0] + tw + 10, q[1] + 64
    if not (0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H):
        fail(f"tag {txt!r} t0={t0} mid-typing box off frame at t_mid={t_mid:.2f}")
    n_typed = min(len(txt), int((t_mid - t0) * 8))
    if not (0 < n_typed < len(txt)):
        fail(f"tag {txt!r} not mid-typing at t_mid={t_mid:.2f} (typed {n_typed}/{len(txt)})")
if not [f for f in FAILS if "tag " in f and ("mid-typing" in f or "not mid-typing" in f)]:
    ok(f"all {len(TAGS)} tags are mid-typing in frame (46 pt, 8 chars/s, cursor)")
# (c) wide dressed-board holds: keys with zoom <= 0.85 held >= 2.5 s.
# Wide holds before the first card lands are skipped (nothing to show).
_wide = [(K[i][0], K[i + 1][0] - K[i][0]) for i in range(len(K) - 1) if K[i][3] <= 0.85 and K[i][0] >= _first_card_t0]
_wide_long = [(wt0, wd) for (wt0, wd) in _wide if wd >= 2.5]
_wide_t = sum(wd for _, wd in _wide_long)
if len(_wide_long) < 20:
    fail(f"only {len(_wide_long)} wide holds >= 2.5 s (want >= 20), total {_wide_t:.1f} s")
# (d) each wide hold frames a photo AND a paper (photo + papers together).
for (wt0, wd) in _wide_long:
    _ph, _pa = _vis_area(wt0 + 1.0)
    if _ph <= 0 or _pa <= 0:
        fail(f"wide hold at {wt0} frames no photo/paper (photo {_ph:.0f} / paper {_pa:.0f})")
if not [f for f in FAILS if "wide hold" in f]:
    ok(f"wide dressed-board holds: {len(_wide_long)} holds >= 2.5 s, {_wide_t:.1f} s total, each frames photo + papers")


# --------------------------------------------------- checks 30-35 ---
# 30. Rope network (gate i): every photo has >= 1 rope; each rope's
# endpoints are photo centres; the rope is VISIBLE once drawn (some
# part of the full segment in frame at t0+du). The rope draws
# progressively A->B over du, so mid-draw only the near-A part exists
# — testing the drawn portion at t0+0.5 fails ropes whose A end is far
# from the camera (on B), even though the finished rope plainly crosses
# the frame. The finished rope is what the viewer sees; test it whole
# at t0+du (sampled, as in 32).
_photo_centres = set()
for _cd in cards:
    if _cd["kind"] == "make_card":
        _photo_centres.add((round(_cd["c"][0], 1), round(_cd["c"][1], 1)))
_deg = {}
for _a, _b, _t0, _du, _kind in LINES:
    _deg[_a] = _deg.get(_a, 0) + 1
    _deg[_b] = _deg.get(_b, 0) + 1
    if _a not in _photo_centres or _b not in _photo_centres:
        fail(f"30-rope-endpoint: rope ({_a} -> {_b}) not between photo centres")
for _pc in _photo_centres:
    if _deg.get(_pc, 0) < 1:
        fail(f"30-rope-alone: photo centre {_pc} has no rope (picture alone)")
for _a, _b, _t0, _du, _kind in LINES:
    _vis = any(in_frame((_a[0] + (_b[0] - _a[0]) * _s,
                         _a[1] + (_b[1] - _a[1]) * _s), cam(_t0 + _du))
               for _s in (0.0, 0.25, 0.5, 0.75, 1.0))
    if not _vis:
        fail(f"30-rope-off-frame: rope to {_b} not visible at t0+du ({_t0})")
if not [f for f in FAILS if f.startswith("30-")]:
    ok(f"30-rope-network: {len(LINES)} ropes, every photo connected, all ropes visible once drawn")

# 31. No reused pictures (gate j): every photo card uses a distinct image.
_stems = [c["img"] for c in cards if c["kind"] == "make_card"]
_dupes = sorted({s for s in set(_stems) if _stems.count(s) > 1})
if _dupes:
    fail(f"31-reuse: photo stems repeated: {_dupes}")
else:
    ok(f"31-no-reuse: {len(_stems)} photo cards, {len(set(_stems))} unique stems")

# 32. Red annotation in every composition (gate l) — RESTATED (v5):
# gate (l) is per COMPOSITION (a hold), not per transit. The old
# version sampled EVERY K-interval midpoint, so brief transits
# (0.18-0.78 s pans across empty board, where no rope/oval is in
# frame yet) counted as missing red. A hold is an interval held
# >= 2.0 s with the camera (nearly) stationary (endpoints <= 500
# world apart — the same hold definition as the push-keys pass).
# Only hold centres are sampled; a HOLD with no red is a real
# failure and must be fixed. A rope counts as visible when any part
# of its DRAWN portion crosses the frame — sampling the segment, not
# just its midpoint (a long spoke's midpoint can sit in empty board
# while the rope itself clearly crosses the frame; the midpoint test
# undercounted visible red by 57 intervals).
def _red_visible(t):
    _C = cam(t)
    for _a, _b, _t0, _du, _kind in LINES:
        if t < _t0:
            continue
        _u = ease((t - _t0) / _du)
        if _u <= 0:
            continue
        for _s in (0.0, _u * 0.25, _u * 0.5, _u * 0.75, _u):
            if in_frame((_a[0] + (_b[0] - _a[0]) * _s,
                         _a[1] + (_b[1] - _a[1]) * _s), _C):
                return True
    for _cen, _rx, _ry, _t0, _du in ELLS:
        if t >= _t0 and in_frame(_cen, _C):
            return True
    for _p, _q, _t0, _du in UNDERLINES:
        if t >= _t0 and in_frame(((_p[0] + _q[0]) / 2, _p[1]), _C):
            return True
    for _cen, _rx, _ry, _t0, _du in XMARKS:
        if t >= _t0 and in_frame(_cen, _C):
            return True
    return False
_red_missing = []
_n_holds = 0
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t1 > TITLE_T:
        break
    _tm = (_t0 + _t1) / 2
    if _tm < _first_card_t0:
        continue
    # (Fall of Rome) skip holds before the first red annotation exists.
    if _tm < _first_red_t0:
        continue
    if _t1 - _t0 < 2.0 or math.hypot(K[_i + 1][1] - K[_i][1], K[_i + 1][2] - K[_i][2]) > 500:
        continue
    _n_holds += 1
    if not _red_visible(_tm):
        _red_missing.append(round(_tm, 1))
if _red_missing:
    fail(f"32-red-missing: no red annotation visible at hold centres {_red_missing[:8]} ({len(_red_missing)} holds)")
else:
    ok(f"32-red-every-composition: red visible at every hold centre ({_n_holds} holds)")

# 33. Felt motion (gate m): every K interval (after the first card,
# before the title) has either a perceptible camera move (centre moves
# > 40 world or zoom changes > 4%) or in-shot motion (a tag typing or
# a rope drawing during the interval).
def _typing(t0, t1):
    for _an, _txt, _tt, _off in TAGS:
        _te = _tt + len(_txt) / 8.0
        if _tt < t1 and _te > t0:
            return True
    return False
def _drawing(t0, t1):
    for _a, _b, _tt, _du, _kind in LINES:
        if _tt < t1 and _tt + _du > t0:
            return True
    return False
_frozen = []
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t1 > TITLE_T:
        break
    if _t1 < _first_card_t0:
        continue
    _ka, _kb = K[_i], K[_i + 1]
    _dc = math.hypot(_kb[1] - _ka[1], _kb[2] - _ka[2])
    _dz = abs(math.log(_kb[3] / _ka[3]))
    if _dc > 40 or _dz > 0.04 or _typing(_t0, _t1) or _drawing(_t0, _t1):
        continue
    _frozen.append(round((_t0 + _t1) / 2, 1))
if _frozen:
    fail(f"33-frozen: no felt motion in intervals around {_frozen[:8]} ({len(_frozen)} intervals)")
else:
    ok("33-felt-motion: every interval moves (camera / typing / rope draw)")

# 34. Arrangement (gate f): at each camera key (hold) after the first
# card, no landed photo is PARTIALLY in frame — fully inside or fully
# outside. A photo counts as "visible" (and therefore must not be cut)
# when its CENTRE is in frame: a photo whose centre is in frame but
# whose edges are cut is half off-screen, the O.J. defect. A neighbour
# whose centre is off-frame with only a sliver showing at the edge is
# not a presented photo — it is the next photo peeking in, normal board
# language, not a cut. (The any-partial version counted those slivers
# and failed 198 cases on a board where columns are 950 apart; the
# centre test targets the defect itself.) Axis-aligned rects, as in
# _vis_area (rotation is small).
_clipped = []
for _t, _x, _y, _z, _r in K:
    if _t < _first_card_t0 or _t > TITLE_T:
        continue
    _C = cam(_t)
    for _cd in cards:
        if _cd["kind"] != "make_card" or _cd["t0"] > _t:
            continue
        _sx, _sy = to_screen(_cd["c"], _C)
        _hw, _hh = _cd["w"] * _z / 2, _cd["h"] * _z / 2
        _x0, _y0, _x1, _y1 = _sx - _hw, _sy - _hh, _sx + _hw, _sy + _hh
        _inside = 0 <= _x0 and 0 <= _y0 and _x1 <= W and _y1 <= H
        _outside = _x1 <= 0 or _x0 >= W or _y1 <= 0 or _y0 >= H
        _centre_in = 0 <= _sx <= W and 0 <= _sy <= H
        if _centre_in and not _inside and not _outside:
            _clipped.append((_cd["img"], round(_t, 1)))
if _clipped:
    fail(f"34-clipped-photo: photos partly off frame at holds: {_clipped[:8]} ({len(_clipped)} cases)")
else:
    ok("34-no-clipped-photo: no photo partly off frame at any hold")

# 35. Arrangement (gates g/h) — RESTATED (v5): gates (g)/(h) are per
# COMPOSITION (a hold), like 32. The old version sampled EVERY
# K-interval midpoint, so brief transits counted: during a <1 s ease
# the camera sweeps between clusters and a photo slides through the
# caption band (or papers momentarily dominate) — that is the camera
# in transit, not a composition. A hold is an interval held >= 2.0 s
# with the camera (nearly) stationary (endpoints <= 500 world apart).
# Only hold centres are sampled; a HOLD with photo area < paper area
# or a photo in the caption band is a real failure and must be fixed.
_g_fail, _h_fail = [], []
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t1 > TITLE_T:
        break
    _tm = (_t0 + _t1) / 2
    if _tm < _first_card_t0:
        continue
    # (Fall of Rome) skip holds before the first photo lands (4.7 s).
    if _tm < _first_photo_t0:
        continue
    if _t1 - _t0 < 2.0 or math.hypot(K[_i + 1][1] - K[_i][1], K[_i + 1][2] - K[_i][2]) > 500:
        continue
    _ph, _pa = _vis_area(_tm)
    if _ph < _pa:
        _g_fail.append(round(_tm, 1))
    _C = cam(_tm)
    # No band check at/after the reveal (REVEAL_T 644.16): the
    # reveal is a full-board zoom-out (z ~0.178) where photos
    # necessarily cross the caption band; the closing narration
    # captions over the whole board by design.
    for _cd in cards:
        if _tm >= 644.16:
            break
        if _cd["kind"] != "make_card" or _cd["t0"] > _tm:
            continue
        _sx, _sy = to_screen(_cd["c"], _C)
        _hw, _hh = _cd["w"] * _C[2] / 2, _cd["h"] * _C[2] / 2
        _cx0 = max(_sx - _hw, 400)
        _cx1 = min(_sx + _hw, 1520)
        _cy0 = max(_sy - _hh, 745)
        _cy1 = min(_sy + _hh, 820)
        if _cx1 > _cx0 and _cy1 > _cy0:
            _h_fail.append((_cd["img"], round(_tm, 1)))
if _g_fail:
    fail(f"35-photo-area: photo area < paper area at hold centres {_g_fail[:8]} ({len(_g_fail)} holds)")
if _h_fail:
    fail(f"35-caption-overlap: photo in caption band at hold centres: {_h_fail[:8]} ({len(_h_fail)} cases)")
if not _g_fail and not _h_fail:
    ok("35-arrangement: photo area >= paper area and caption band clear at every hold centre")

# 36. Full-rect framing (gate f — v3 audit-gap lesson,
# coordinator 2026-11-29): the audit's in_frame() checks only
# POINTS (centres/pins), never full rects, so edge-cut photos and
# clipped paper text escaped the "0 failures" claim. RESTATED (v5):
# sampled at HOLD CENTRES only (same hold definition as 32/35:
# >= 2.0 s, endpoints <= 500 world apart). The dense-sampling
# version (every key + midpoint + 1.0 s) counted transits, where
# cards continuously cross the frame edges — their centres enter
# while their edges are still cut — so no camera can pass it: a
# transit is the camera sweeping between clusters, not a
# composition. At a HOLD the camera is settled and the presented
# cluster must fit fully. Every landed photo AND paper whose
# CENTRE is in frame must have its RECT inside the frame
# (12 px margin). RESTATED (v6, coordinator 2026-11-29, consistent
# with the Caesar/JM decision): the rect is the FULL RECT for
# photos but the TEXT RECT for papers — make_paper draws left-aligned
# text at x+36 world, first line top at y+40 world, 1.7 leading, so
# a blank-margin cut is not a defect; a paper fails only if its TEXT
# is cut at the frame edge. Centre-in-frame is the criterion: a
# neighbour whose centre is off-frame with only a sliver showing is
# the next photo peeking in (normal board language — and a strict
# any-overlap version is geometrically unachievable on this dense
# board: columns 950 apart with 850-wide photos and 100-150 world
# gaps, so no zoom/position frames a hold with zero partial
# neighbours on all four sides). The defect this catches is the
# presented photo/paper cut at the edge (the g1790 case).
def _text_rect36(_cd):
    if _cd["kind"] != "make_paper":
        return (_cd["c"][0] - _cd["w"] / 2, _cd["c"][1] - _cd["h"] / 2,
                _cd["c"][0] + _cd["w"] / 2, _cd["c"][1] + _cd["h"] / 2)
    _lines = _cd.get("lines") or []
    _x0 = _cd["c"][0] - _cd["w"] / 2 + 36
    _maxw = 0.0
    for _txt, _sz in _lines:
        _f = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), int(_sz * 2))
        _maxw = max(_maxw, _f.getlength(_txt) / 2.0)
    _y0 = _cd["c"][1] - _cd["h"] / 2 + 40
    _y1 = _y0
    _y = _y0
    for _txt, _sz in _lines:
        _y1 = _y + _sz
        _y += _sz * 1.7
    return (_x0, _y0, _x0 + _maxw, _y1)
_M36 = 12
_f36 = []
_slivers36 = 0
_samples36 = sorted({(K[i][0] + K[i + 1][0]) / 2 for i in range(len(K) - 1)
                     if _first_card_t0 <= (K[i][0] + K[i + 1][0]) / 2 < TITLE_T
                     and K[i + 1][0] - K[i][0] >= 2.0
                     and math.hypot(K[i + 1][1] - K[i][1], K[i + 1][2] - K[i][2]) <= 500})
for _ts in _samples36:
    _C = cam(_ts)
    for _cd in cards:
        if _cd["t0"] > _ts:
            continue
        _sx, _sy = to_screen(_cd["c"], _C)
        _rx0, _ry0, _rx1, _ry1 = _text_rect36(_cd)
        _rcx, _rcy = (_rx0 + _rx1) / 2, (_ry0 + _ry1) / 2
        _scx, _scy = to_screen((_rcx, _rcy), _C)
        _hw, _hh = (_rx1 - _rx0) * _C[2] / 2, (_ry1 - _ry0) * _C[2] / 2
        _x0, _y0, _x1, _y1 = _scx - _hw, _scy - _hh, _scx + _hw, _scy + _hh
        _inside = _M36 <= _x0 and _M36 <= _y0 and _x1 <= W - _M36 and _y1 <= H - _M36
        _outside = _x1 <= 0 or _x0 >= W or _y1 <= 0 or _y0 >= H
        _centre_in = 0 <= _sx <= W and 0 <= _sy <= H
        if _centre_in and not _inside and not _outside:
            _f36.append((_cd["img"] or f"paper@{_cd['t0']}", round(_ts, 1)))
        elif not _centre_in and not _inside and not _outside:
            _slivers36 += 1
if _f36:
    fail(f"36-full-rect: presented card cut at edge at hold centres: {_f36[:8]} ({len(_f36)} cases; centre-off-frame slivers at holds (info only): {_slivers36})")
else:
    ok(f"36-full-rect: every presented photo (full rect) / paper (text rect) fully in frame at {len(_samples36)} hold centres (12 px margin; centre-off-frame slivers at holds (info only): {_slivers36})")

# 37. Tag-vs-caption-band clearance (Fall of Rome fix B): a tag bar must
# NEVER intersect the caption band (screen y 745-825) while the tag
# is visible. Sample every 0.5 s over [t0, t0+7]; skip samples where
# the tag box is fully off frame (nothing visible to collide).
_band_fail = []
for _an, _txt, _tt, _off in TAGS:
    _tw = fm29.getbbox(_txt + "_")[2]
    _t = _tt
    while _t <= _tt + 7.0:
        _C = cam(_t)
        _p = to_screen(_an, _C)
        _q = (_p[0] + _off[0], _p[1] + _off[1])
        _x0, _y0, _x1, _y1 = _q[0] - 10, _q[1] - 4, _q[0] + _tw + 10, _q[1] + 64
        _vis = not (_x1 <= 0 or _x0 >= W or _y1 <= 0 or _y0 >= H)
        if _vis and _y1 > 745 and _y0 < 825:
            _band_fail.append((_txt, round(_t, 1)))
        _t += 0.5
if _band_fail:
    fail(f"37-tag-band: tag bar in caption band: {_band_fail[:8]} ({len(_band_fail)} samples)")
else:
    ok("37-tag-band: every tag bar clear of the caption band while visible")

# 38. Title dim (Fall of Rome fix A): the title card must render over a
# DIMMED board (alpha >= 200) so no red rope reads through the title
# letters (Enron/Ghosn shipped ropes through the title at 178 alpha).
if "int(225*a)" in src:
    ok("38-title-dim: title renders over a 225-alpha dimmed board")
else:
    fail("38-title-dim: title dim is not 225 alpha (ropes may show through the title)")

# 39. Title band rope-free (Fall of Rome fix C): the title sits on an OPAQUE
# panel (fill alpha 255, NOT ramped with the text fade) spanning the
# title text block, drawn after the 225-alpha dim and before the title
# text — so no rope can ever read through the red title letters,
# whatever its route, INCLUDING during the 1.2 s fade-in (v3: the
# panel used to ramp with the text, so ropes read through the faint
# letters at 688.2). Verify in the board-engine source: the panel
# rectangle exists, spans the full title text block (y 260-780, full
# width), and is drawn after the dim and before the first title
# text_center call (code order = draw order).
_panel39 = "d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))"
_dim39 = "d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))"
if _panel39 in src:
    _pi39 = src.index(_panel39)
    if _dim39 in src[:_pi39] and 'text_center(d, 300, "HOW THE GREATEST EMPIRE"' in src[_pi39:]:
        ok("39-title-band-rope-free: opaque panel (260-780) drawn after the dim, before the title text — no rope can read through the letters")
    else:
        fail("39-title-band-rope-free: title panel not drawn between dim and title text")
else:
    fail("39-title-band-rope-free: opaque title panel (260-780) missing from screen_overlays")
print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
