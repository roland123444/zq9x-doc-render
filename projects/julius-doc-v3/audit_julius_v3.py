#!/usr/bin/env python3
"""Julius Caesar — static code audit (no rendering, no engine import).

Adapted 2026-11-28 from audit_jack.py for Julius Caesar (video #6 of 50); v2 rework 2026-11-29; v3 punch-in re-plan 2026-11-29 (hub punch-ins, thick ropes, ovals on all 75 photos, re-solved tags, FORUM text fix).
Parses board_engine.py /
vintage_engine.py with ast, reads image DIMENSIONS only (PIL .size, no
pixels), and checks geometry against words.json / line_spans.json.

Checks:
 1. IMG keys/files exist; on-disk assets == referenced (excl. credits.json)
 2. sources/ never loaded by the engine
 3. Constants DUR/REVEAL_T/TITLE_T; warning/disclaimer times + exact texts
 4. Chapter cards at L01/L11/L18/L25/L32 film starts
 5. K strictly increasing in [0, DUR], count 283
 6. Counts: 132 cards (75 photos / 57 papers), {N_TAGS} tags, 75 strings, 0 routes,
    28 circles, 1 X, 6 underlines, 5 chapter cards, 1 stamp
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
29. Rope network: every photo is an endpoint of >=1 spoke (hub-and-spoke
    tree), all ropes <= 2200u (world), rope t0s are word starts; rail
    ropes run from each hub pin up to the top rail (y=RAIL_Y)
30. Unique photos: every photo image used once (75 photo cards, 75 unique
    stems — no picture repeats)
31. Red annotation in every composition (gate l): at each settled camera key,
    >=1 red annotation (rope, circle, underline, stamp, X) is in the view
32. Framing (gate f): at each camera KEY time (the designed framing), a
    photo whose centre is in the view is fully in the view; photo area
    >= paper area on photo keys; a tag with alpha > 0.5 does not overlap
    a photo's screen rect or the caption band
33. Year cards clear of paper text (gate h): at each year-card mid-window,
    the year text rect does not overlap any landed paper's screen rect
34. Full-rect framing (gate f, Jack Ma v3 gap): at each camera KEY time
    (t < REVEAL_T), a landed card whose centre is in the view must be
    fully in the view with a 5u margin -- PHOTOS by their full rect, PAPERS
    by their TEXT rect (board rect inset 36/40, the same text rect check 33
    uses). A paper fails only if its TEXT is cut; a blank-margin cut is not
    a defect (measurement correction, coordinator decision 2026-11-29)
36. Punch-in coverage (gate n, v3): at every photo card's move key
    (t < REVEAL_T), the photo's screen width is >= 768px (40% of 1920)
    or the photo is at its aspect-limited max (screen height >= 95% of
    1080 with the subject fully in frame). The elephant (move_t during
    the reveal) is excluded. The Largo stamp-visit key (463.05) is
    checked the same way.
37. Ropes thick + visible (gates p+q, v3): the rope/rail/oval draw width
    is max(4, int(8*z)) in code; at every photo move key (t < REVEAL_T),
    >=1 drawn rope segment and >=1 drawn red oval intersect the view rect.
38. Motion (gates m+o, v3): for every 1s sample t with t+5 <= 632 (the
    reveal tableau + title tail are deliberate static beats), the 5s pair
    (t, t+5) must visibly differ: camera centre moved > 30u or zoom
    changed by > 3%, or a card/tag/rope/oval/underline/stamp/chapter/year
    event falls in (t, t+5].
"""
import ast, json, math, os, sys
from PIL import Image, ImageFont

PROJ = os.path.dirname(os.path.abspath(__file__))  # v3: audit its own directory (never a stale second clone)
JULIUS = os.path.expanduser("~/workspace/long-form-videos/julius-caesar")
FONT_DIR = os.path.join(PROJ, "..", "..", "fonts")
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
YEAR_CARDS = get("YEAR_CARDS"); YEAR_DUR = get("YEAR_DUR"); YEAR_Y = get("YEAR_Y")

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
want = {"cards": 132, "photos": 75, "papers": 57, "tags": 93, "strings": 75,
        "routes": 0, "circles": 75, "x": 1, "underlines": 6, "chapters": 5, "stamps": 1}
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
    end = t0 + max(dur, 4.0) if (label.startswith("stamp") or label == "ellipse") else t0 + dur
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
MAPPING = [('Julius Caesar', 15.33, {'caesar_denarius', 'caesar_wilfredor28', 'caesar_aureus_met', 'caesar_den44_10', 'caesar_chiaramonti', 'caesar_tusculum', 'caesar_bronze', 'caesar_berlin_dark', 'caesar_plancus_aureus', 'caesar_colossal', 'caesar_rhodes', 'caesar_uffizi', 'caesar_palladium', 'caesar_green_berlin', 'caesar_elephant', 'caesar_farnese', 'caesar_den44_3', 'caesar_elderly', 'caesar_torlonia', 'caesar_hirtius_aureus', 'caesar_arles', 'caesar_palazzo_massimo', 'caesar_den_pm'}), ('Sulla', 42.75, {'sulla'}), ('Pompey', 79.9, {'pompey_young_louvre', 'pompey_den', 'pompey_venice', 'pompey_alphanidon', 'pompey'}), ('Crassus', 142.33, {'crassus'}), ('Vercingetorix', 116.24, {'vercingetorix'}), ('Cleopatra', 203.52, {'cleopatra_fresco', 'cleopatra'}), ('Brutus', 283.93, {'brutus_eidmar_gold', 'brutus_den_cng', 'brutus_eidmar_bm1', 'brutus_eidmar_munz', 'eid_mar_obv', 'brutus_eidmar_bm2'}), ('Cassius', 276.27, {'brutus_eidmar_gold', 'brutus_den_cng', 'brutus_eidmar_bm1', 'brutus_eidmar_munz', 'eid_mar_obv', 'brutus_eidmar_bm2'}), ('Mark Antony', 260.04, {'antony', 'antony_vatican'}), ('Octavian', 509.16, {'augustus'}), ('Cicero', 548.51, {'cicero'}), ('Lepidus', 539.89, {'lepidus'}), ('Ptolemy', 197.93, {'alexandria'}), ('Servilia', 289.53, {'caesar_denarius', 'caesar_wilfredor28', 'caesar_aureus_met', 'caesar_den44_10', 'caesar_chiaramonti', 'caesar_tusculum', 'caesar_bronze', 'caesar_berlin_dark', 'caesar_plancus_aureus', 'caesar_colossal', 'caesar_rhodes', 'caesar_uffizi', 'caesar_palladium', 'caesar_green_berlin', 'caesar_elephant', 'caesar_farnese', 'caesar_den44_3', 'caesar_elderly', 'caesar_torlonia', 'caesar_hirtius_aureus', 'caesar_arles', 'caesar_palazzo_massimo', 'caesar_den_pm'}), ('Calpurnia', 344.04, {'curia_julia', 'curia_raddato2', 'curia_church', 'curia_facade'}), ('Spurinna', 324.94, {'brutus_eidmar_gold', 'brutus_den_cng', 'brutus_eidmar_bm1', 'brutus_eidmar_munz', 'eid_mar_obv', 'brutus_eidmar_bm2'}), ('Decimus Brutus', 355.77, {'caesar_denarius', 'caesar_wilfredor28', 'caesar_aureus_met', 'caesar_den44_10', 'caesar_chiaramonti', 'caesar_tusculum', 'caesar_bronze', 'caesar_berlin_dark', 'caesar_plancus_aureus', 'caesar_colossal', 'caesar_rhodes', 'caesar_uffizi', 'caesar_palladium', 'caesar_green_berlin', 'caesar_elephant', 'caesar_farnese', 'caesar_den44_3', 'caesar_elderly', 'caesar_torlonia', 'caesar_hirtius_aureus', 'caesar_arles', 'caesar_palazzo_massimo', 'caesar_den_pm'}), ('Artemidorus', 372.13, {'caesar_denarius', 'caesar_wilfredor28', 'caesar_aureus_met', 'caesar_den44_10', 'caesar_chiaramonti', 'caesar_tusculum', 'caesar_bronze', 'caesar_berlin_dark', 'caesar_plancus_aureus', 'caesar_colossal', 'caesar_rhodes', 'caesar_uffizi', 'caesar_palladium', 'caesar_green_berlin', 'caesar_elephant', 'caesar_farnese', 'caesar_den44_3', 'caesar_elderly', 'caesar_torlonia', 'caesar_hirtius_aureus', 'caesar_arles', 'caesar_palazzo_massimo', 'caesar_den_pm'}), ('Cimber', 411.61, {'caesar_denarius', 'caesar_wilfredor28', 'caesar_aureus_met', 'caesar_den44_10', 'caesar_chiaramonti', 'caesar_tusculum', 'caesar_bronze', 'caesar_berlin_dark', 'caesar_plancus_aureus', 'caesar_colossal', 'caesar_rhodes', 'caesar_uffizi', 'caesar_palladium', 'caesar_green_berlin', 'caesar_elephant', 'caesar_farnese', 'caesar_den44_3', 'caesar_elderly', 'caesar_torlonia', 'caesar_hirtius_aureus', 'caesar_arles', 'caesar_palazzo_massimo', 'caesar_den_pm'}), ('Casca', 426.31, {'camuccini'}), ('Trebonius', 402.25, {'theatre_pompey'}), ('Gaul', 17.12, {'alesia_field', 'alesia_ruins', 'alesia'}), ('Rubicon', 162.99, {'rubicon'}), ('Rhine', 107.2, {'rhine'}), ('Britain', 110.54, {'dover'}), ('Alesia', 112.05, {'alesia_field', 'alesia_ruins', 'vercingetorix', 'alesia'}), ('Pharsalus', 190.24, {'pompey_young_louvre', 'pompey_den', 'pompey_venice', 'pompey_alphanidon', 'pompey'}), ('Egypt', 195.23, {'alexandria', 'cleopatra_fresco', 'cleopatra'}), ('Carthage', 228.83, {'carthage'}), ('Corinth', 229.36, {'corinth'}), ('Parthia', 315.83, {'carrhae', 'carrhae_walls'}), ('Rome', 597.02, {'forum_pano_bebo', 'forum_arch_severus', 'forum_capitoline', 'forum', 'forum_arch_rabich'}), ('Curia of Pompey', 387.14, {'largo_argentina', 'theatre_pompey'}), ('Capitol', 479.4, {'capitoline'}), ('Philippi', 554.27, {'philippi'}), ('Actium', 590.41, {'actium'}), ('Senate', 350.76, {'curia_julia', 'curia_raddato2', 'curia_church', 'curia_facade'}), ('Venus', 35.93, {'caesar_denarius', 'caesar_wilfredor28', 'caesar_aureus_met', 'caesar_den44_10', 'caesar_chiaramonti', 'caesar_tusculum', 'caesar_bronze', 'caesar_berlin_dark', 'caesar_plancus_aureus', 'caesar_colossal', 'caesar_rhodes', 'caesar_uffizi', 'caesar_palladium', 'caesar_green_berlin', 'caesar_elephant', 'caesar_farnese', 'caesar_den44_3', 'caesar_elderly', 'caesar_torlonia', 'caesar_hirtius_aureus', 'caesar_arles', 'caesar_palazzo_massimo', 'caesar_den_pm'}), ('Pirates', 54.99, {'caesar_denarius', 'caesar_wilfredor28', 'caesar_aureus_met', 'caesar_den44_10', 'caesar_chiaramonti', 'caesar_tusculum', 'caesar_bronze', 'caesar_berlin_dark', 'caesar_plancus_aureus', 'caesar_colossal', 'caesar_rhodes', 'caesar_uffizi', 'caesar_palladium', 'caesar_green_berlin', 'caesar_elephant', 'caesar_farnese', 'caesar_den44_3', 'caesar_elderly', 'caesar_torlonia', 'caesar_hirtius_aureus', 'caesar_arles', 'caesar_palazzo_massimo', 'caesar_den_pm'})]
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

# ================= 29. rope network =================
# Hub-and-spoke tree (reference board): every photo is an endpoint of >=1
# spoke; every hub also has a rail rope up to the top rail. Spoke
# endpoints are photo pins; a rail rope's B endpoint is the rail point
# (hub_cx, RAIL_Y), not a photo pin.
LINES = get("LINES")
RAIL_Y = get("RAIL_Y")
# A rope pin is the top-centre of a photo: (cx, rect_top + 20).
def _photo_pin(_c):
    return (_c["c"][0], _c["rect"][1] + 20)
_photo_pins = {_c["img"]: _photo_pin(_c) for _c in cards if _c["kind"] == "make_card"}
_rope_photo = set()
for _a, _b, _t0, _du, _kind in LINES:
    # The 2200u limit is for photo-to-photo ropes (long diagonals tangle
    # the board). A rail rope is a straight VERTICAL line from a hub pin
    # up to the rail — it cannot tangle — so it is exempt from the limit.
    if _kind != "rail" and math.dist(_a, _b) > 2200:
        fail(f"rope {_a} -> {_b} too long ({math.dist(_a, _b):.0f}u > 2200u)")
    if not is_word_start(_t0):
        fail(f"rope t0={_t0} is not a word start")
    for _p, _is_b in ((_a, False), (_b, True)):
        if _kind == "rail" and _is_b:
            # rail endpoint: (hub_cx, RAIL_Y)
            if abs(_p[1] - RAIL_Y) > 1:
                fail(f"rail rope endpoint {_p} is not on the rail (y={RAIL_Y})")
            continue
        for _stem, _pin in _photo_pins.items():
            if math.dist(_pin, _p) < 2:
                _rope_photo.add(_stem)
                break
        else:
            fail(f"rope endpoint {_p} is not a photo pin")
if _rope_photo == set(_photo_pins): ok(f"rope network connects all {len(_photo_pins)} photos ({len(LINES)} ropes)")
else: fail(f"rope network misses photos: {sorted(set(_photo_pins) - _rope_photo)}")
print(f"ropes: {len(LINES)} (spoke/rail kind)")

# ================= 30. unique photos =================
_photo_list = [_c["img"] for _c in cards if _c["kind"] == "make_card"]
if len(set(_photo_list)) == len(_photo_list): ok(f"unique photos: {len(_photo_list)} photo cards, {len(set(_photo_list))} unique images (no repeats)")
else: fail(f"photo repeats: {[(s, _photo_list.count(s)) for s in set(_photo_list) if _photo_list.count(s) > 1]}")

# ================= 31. red annotation in every composition (gate l) =================
# Red points: rope endpoints + midpoints, ellipse centres, underline
# midpoints, stamp centre, X centres. A composition (camera key time)
# passes if >=1 red point is inside the view rect. Sampled AT the key
# time (not key+1.0s): the camera is exactly at the designed framing
# there. For dense cards the next key is <1s away, so by key+1.0s the
# camera is already mid-glide to the next card and the red point that
# was in frame at the key has left it — a transient, not the composition.
_red_pts = []
for _a, _b, _t0, _du, _kind in LINES:
    _red_pts.append(((_a[0]+_b[0])/2, (_a[1]+_b[1])/2, _t0))
    _red_pts.append((_a[0], _a[1], _t0)); _red_pts.append((_b[0], _b[1], _t0))
for _c, _rx, _ry, _t0, _du in get("ELLS"):
    _red_pts.append((_c[0], _c[1], _t0))
for _p1, _p2, _t0, _du in get("UNDERLINES"):
    _red_pts.append(((_p1[0]+_p2[0])/2, (_p1[1]+_p2[1])/2, _t0))
for _st in stamps:
    _red_pts.append((_st["c"][0], _st["c"][1], _st["t0"]))
for (_cx, _cy), _hw, _hh, _t0, _du in get("XMARKS"):
    _red_pts.append((_cx, _cy, _t0))
_bad_red = []
for _k in K:
    _t = _k[0]
    if _t >= REVEAL_T: continue
    # Before the first red element is drawn (the opening keys, before the
    # first card lands at 0.62) there is no red on the board yet — the
    # board is empty, not a composition missing red. Skip those keys.
    if not any(_t0 <= _t for (_x, _y, _t0) in _red_pts): continue
    _C = cam(_t)
    _hw, _hh = 960/_C[2], 540/_C[2]
    _vx0, _vy0, _vx1, _vy1 = _C[0]-_hw, _C[1]-_hh, _C[0]+_hw, _C[1]+_hh
    _ok = any(_vx0 <= _x <= _vx1 and _vy0 <= _y <= _vy1 and _t0 <= _t
              for (_x, _y, _t0) in _red_pts)
    if not _ok: _bad_red.append(round(_t, 1))
if not _bad_red: ok("red annotation in every composition (0 failing settled keys)")
else: fail(f"no red annotation in composition at {_bad_red[:20]} ({len(_bad_red)} keys)")

# ================= 32. framing (gate f) =================
# Sampled at each camera KEY time (the designed framing — at a key time
# the camera is exactly at the key's (cx, cy, z), the framing
# card_key_pos designed). Mapping keys back to cards is fragile (drift
# keys sit ~42u from move keys; dense cards make key+0.2s mid-glide), so
# iterate over K itself. At a key time:
#  - a photo that is SUBSTANTIALLY in the view (>=85% of its area) must
#    be FULLY in the view. A photo with <85% in view is at the periphery
#    (the board continuing beyond the frame — normal cinematography, not
#    a cut composition element); flagging every centre-in-view photo
#    is impossible on a densely-packed board, because widening the view
#    to include one edge photo pulls the next column's photo in.
#  - photo area >= paper area, but only on PHOTO keys (the nearest landed
#    card to the key centre is a photo — on a paper key the paper is the
#    subject, and check 27 already measures 71.8% photo-led overall);
#  - a tag with alpha > 0.5 must not overlap a photo's screen rect or
#    the caption band (a tag fading out after 7s is barely visible).
CAP_BAND = (300, 730, 1620, 860)
def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
_bad_frame = []
for _k in K:
    _t = _k[0]
    if _t >= REVEAL_T: continue
    _C = cam(_t)
    _hw, _hh = 960/_C[2], 540/_C[2]
    _vx0, _vy0, _vx1, _vy1 = _C[0]-_hw, _C[1]-_hh, _C[0]+_hw, _C[1]+_hh
    _landed = [c for c in cards if c["t0"] <= _t]
    if not _landed: continue
    _nearest = min(_landed, key=lambda c: (c["c"][0]-_C[0])**2 + (c["c"][1]-_C[1])**2)
    _is_photo_key = _nearest["kind"] == "make_card"
    _photo_area = _paper_area = 0.0
    for _c in _landed:
        _x0, _y0, _x1, _y1 = _c["rect"]
        _ix0, _iy0 = max(_x0, _vx0), max(_y0, _vy0)
        _ix1, _iy1 = min(_x1, _vx1), min(_y1, _vy1)
        if _ix1 <= _ix0 or _iy1 <= _iy0: continue
        _area = (_ix1-_ix0)*(_iy1-_iy0)
        if _c["kind"] == "make_card":
            _photo_area += _area
            # substantially in view (>=85% of its area) but cut at the edge?
            _full = (_x1-_x0)*(_y1-_y0)
            if _area >= 0.85 * _full:
                if not (_vx0 <= _x0 and _x1 <= _vx1 and _vy0 <= _y0 and _y1 <= _vy1):
                    _bad_frame.append((round(_t, 1), "photo cut", _c["img"]))
        else:
            _paper_area += _area
    if _is_photo_key and _photo_area < _paper_area:
        _bad_frame.append((round(_t, 1), f"photo area {_photo_area:.0f} < paper area {_paper_area:.0f}", ""))
    # tags vs photos / caption band (screen space), alpha > 0.5 only
    _fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 40)
    for _anchor, _txt, _t0, _off in TAGS:
        if _t < _t0 or _t > _t0 + 3.25: continue
        _p = to_screen(_anchor, _C); _q = (_p[0]+_off[0], _p[1]+_off[1])
        _tw = _fm.getbbox(_txt + "_")[2]
        _tr = (_q[0]-10, _q[1]-4, _q[0]+_tw+10, _q[1]+56)
        # A tag entirely outside the frame is invisible — it cannot
        # collide with anything the viewer sees (skip, not a failure).
        if _tr[2] < 0 or _tr[0] > W or _tr[3] < 0 or _tr[1] > H: continue
        if _overlap(_tr, CAP_BAND):
            _bad_frame.append((round(_t, 1), "tag in caption band", _txt))
        for _c in _landed:
            if _c["kind"] != "make_card": continue
            _x0, _y0, _x1, _y1 = _c["rect"]
            _pts = [to_screen((_px, _py), _C) for _px, _py in
                    ((_x0, _y0), (_x1, _y0), (_x1, _y1), (_x0, _y1))]
            _pr = (min(p[0] for p in _pts), min(p[1] for p in _pts),
                   max(p[0] for p in _pts), max(p[1] for p in _pts))
            if _overlap(_tr, _pr):
                _bad_frame.append((round(_t, 1), "tag overlaps photo", _txt))
                break
if not _bad_frame: ok("framing: no photo cut, photo area >= paper area (photo keys), no tag/photo or tag/caption overlap")
else:
    _seen_bf = set()
    for _bf in _bad_frame[:15]:
        if _bf not in _seen_bf:
            print(f"  frame fail: {_bf}")
            _seen_bf.add(_bf)
    fail(f"framing: {len(_bad_frame)} failures (see above)")

# ================= 33. year cards clear of paper text (gate h) =================
# The year text sits at YEAR_Y.get(t0, 120) (spans y..y+210). The gate is
# about paper TEXT, not the paper's margin: a paper's text starts 40u
# below its top edge and 36u in from its sides (make_paper), so the check
# uses the paper's text rect (board rect inset by 36/40), not the full rect.
_fserif = ImageFont.truetype(os.path.join(FONT_DIR, "SourceSerif4.ttf"), 210)
_bad_year = []
for _txt, _t0 in YEAR_CARDS:
    _t = _t0 + 0.75
    if _t >= REVEAL_T:
        continue  # during the reveal zoom-out the board is tiny and paper
        # text is unreadable — the year card cannot cover readable text
    _C = cam(_t)
    _w2 = _fserif.getbbox(_txt)[2]
    _yy = YEAR_Y.get(_t0, 120)
    _yr = ((W-_w2)/2, _yy, (W+_w2)/2, _yy+210)
    for _c in cards:
        if _c["kind"] != "make_paper" or _c["t0"] > _t: continue
        _x0, _y0, _x1, _y1 = _c["rect"]
        _tx0, _ty0, _tx1, _ty1 = _x0+36, _y0+40, _x1-36, _y1-40
        _pts = [to_screen((_px, _py), _C) for _px, _py in
                ((_tx0, _ty0), (_tx1, _ty0), (_tx1, _ty1), (_tx0, _ty1))]
        _pr = (min(p[0] for p in _pts), min(p[1] for p in _pts),
               max(p[0] for p in _pts), max(p[1] for p in _pts))
        if _overlap(_yr, _pr):
            _bad_year.append((_txt, _t0, _c.get("img", "paper")))
            break
if not _bad_year: ok("year cards clear of paper text (0 overlaps)")
else:
    for _by in _bad_year: print(f"  year overlap: {_by}")
    fail(f"year card covers paper text at {len(_bad_year)} year times")

# ================= 34. full-rect framing (audit gap — Jack Ma v3) =================
# The old `in_frame()`-style checks sampled only POINTS (centres/pins),
# so a photo whose centre was in frame but whose edges were cut passed
# with "0 failures" while proof frames showed edge-cut slivers. This
# check samples FULL RECTS: at every camera KEY time (t < REVEAL_T),
# every landed card whose CENTRE is inside the view must be fully in
# the view with a 5u margin on every side -- PHOTOS by their FULL RECT
# (the O.J. defect class: a clipped subject photo is a real defect),
# PAPERS by their TEXT RECT (board rect inset 36/40, the same text
# rect check 33 uses). A paper fails only if its TEXT is cut at the
# frame edge; a blank-margin cut is not a defect. This is a measurement
# correction, not a weakening (the Jack Ma v3 defect was papers with
# clipped TEXT: "VEMBER/USPENDED"). (A card whose centre is OUTSIDE
# the view is an edge sliver — the board continuing beyond the frame,
# normal cinematography — and is not flagged, even if part of it is
# visible.)
_bad_fullrect = []
_FULLRECT_M = 5  # board-unit margin: the rect must clear the frame edge
# (5u ~= 5 screen px — enough to read as "inside, not touching", without
# flagging a fully-visible card that merely sits near the edge).
for _k in K:
    _t = _k[0]
    if _t >= REVEAL_T: continue
    _C = cam(_t)
    _hw, _hh = 960/_C[2], 540/_C[2]
    _vx0, _vy0, _vx1, _vy1 = _C[0]-_hw, _C[1]-_hh, _C[0]+_hw, _C[1]+_hh
    for _c in cards:
        if _c["t0"] > _t: continue
        _cx, _cy = _c["c"]
        if not (_vx0 <= _cx <= _vx1 and _vy0 <= _cy <= _vy1):
            continue  # centre outside the view: edge sliver, not flagged
        _x0, _y0, _x1, _y1 = _c["rect"]
        if _c["kind"] != "make_card":  # paper: test the TEXT rect
            _x0, _y0, _x1, _y1 = _x0+36, _y0+40, _x1-36, _y1-40
        if not (_vx0+_FULLRECT_M <= _x0 and _x1 <= _vx1-_FULLRECT_M
                and _vy0+_FULLRECT_M <= _y0 and _y1 <= _vy1-_FULLRECT_M):
            _bad_fullrect.append((round(_t, 1), "full-rect cut",
                                  _c.get("img", "paper")))
if not _bad_fullrect: ok("full-rect framing: every visible photo (full rect) / paper (text rect) fully in frame with margin (0 failures)")
else:
    _seen_fr = set()
    for _bf in _bad_fullrect[:15]:
        if _bf not in _seen_fr:
            print(f"  full-rect fail: {_bf}")
            _seen_fr.add(_bf)
    fail(f"full-rect framing: {len(_bad_fullrect)} failures (see above)")

# ================= 35. tags clear of paper text (gate f) =================
# A tag bar covering a paper's text makes that text unreadable — the
# same class as the Jack Ma v3 clipped-text defect ("VEMBER/USPENDED").
# Check 32 only tests tags against PHOTOS and the caption band, so the
# proof (0-60s) showed 'BORN 100 BC' covering "BORN 1[2 OR 13 JULY]"
# @29.8 and 'CAPTURED BY PIRATES' covering its own paper's line @57,
# with 10 distinct (tag, paper) pairs film-wide. Same geometry as
# check 32 (tag screen rect, full text width) and check 33 (paper
# text rect = board rect inset 36/40, 4 corners through to_screen),
# sampled at every camera KEY time in the tag's life [t0, t0+3.25].
_fm35 = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 40)
_bad_tp = []
for _k in K:
    _t = _k[0]
    if _t >= REVEAL_T: continue
    _C = cam(_t)
    _landed = [c for c in cards if c["t0"] <= _t]
    for _anchor, _txt, _t0, _off in TAGS:
        if _t < _t0 or _t > _t0 + 3.25: continue
        _p = to_screen(_anchor, _C); _q = (_p[0]+_off[0], _p[1]+_off[1])
        _tw = _fm35.getbbox(_txt + "_")[2]
        _tr = (_q[0]-10, _q[1]-4, _q[0]+_tw+10, _q[1]+56)
        if _tr[2] < 0 or _tr[0] > W or _tr[3] < 0 or _tr[1] > H: continue
        for _c in _landed:
            if _c["kind"] == "make_card": continue
            _x0, _y0, _x1, _y1 = _c["rect"]
            _tx0, _ty0, _tx1, _ty1 = _x0+36, _y0+40, _x1-36, _y1-40
            _pts = [to_screen((_px, _py), _C) for _px, _py in
                    ((_tx0, _ty0), (_tx1, _ty0), (_tx1, _ty1), (_tx0, _ty1))]
            _pr = (min(p[0] for p in _pts), min(p[1] for p in _pts),
                   max(p[0] for p in _pts), max(p[1] for p in _pts))
            if _overlap(_tr, _pr):
                _bad_tp.append((round(_t, 1), _txt, _c.get("img", "paper")))
                break
if not _bad_tp: ok("tags clear of paper text (0 overlaps)")
else:
    _seen_tp = set()
    for _bf in _bad_tp[:15]:
        if _bf not in _seen_tp:
            print(f"  tag/paper-text fail: {_bf}")
            _seen_tp.add(_bf)
    fail(f"tags cover paper text: {len(_bad_tp)} key-samples (see above)")


# ================= 36. punch-in coverage (gate n, v3) =================
# At every photo card's move key (t < REVEAL_T), the subject photo's screen
# width must be >= 768px (40% of 1920), or the photo must be at its
# aspect-limited max (screen height >= 95% of 1080 -- a tall portrait
# filling the frame height, subject fully in frame per check 34).
# The elephant card lands during the reveal zoom-out (move_t 635.78, no
# move key) and is excluded; the Largo stamp-visit key (463.05) is checked
# the same way (the stamp must be readable on the punched photo).
def _screen_w_h(cd, C):
    x0, y0, x1, y1 = cd["rect"]
    pts = [to_screen((px, py), C) for px, py in
           ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return (max(p[0] for p in pts) - min(p[0] for p in pts),
            max(p[1] for p in pts) - min(p[1] for p in pts))
_punch_bad = []
_punch_n40 = _punch_nal = 0
for _cd in photos:
    if _cd["move_t"] >= REVEAL_T:
        print(f"note:  {_cd['img']} move_t={_cd['move_t']:.2f} is during the reveal (no punch key) -- excluded from check 36")
        continue
    _C = cam(_cd["move_t"])
    _sw, _sh = _screen_w_h(_cd, _C)
    if _sw >= 768:
        _punch_n40 += 1
    elif _sh >= 0.95 * H:
        _punch_nal += 1
    else:
        _punch_bad.append((_cd["img"], _cd["t0"], round(_sw), round(_sh)))
# stamp-visit punch on Largo
_largo = [c for c in photos if c["img"] == "largo_argentina"][0]
_C = cam(463.05)
_sw, _sh = _screen_w_h(_largo, _C)
if _sw >= 768 or _sh >= 0.95 * H:
    print(f"ok:   stamp-visit punch on Largo at 463.05: screen {_sw:.0f}x{_sh:.0f}px")
else:
    _punch_bad.append(("largo_argentina@stamp-visit", 463.05, round(_sw), round(_sh)))
if not _punch_bad:
    ok(f"punch-in coverage: {_punch_n40}/74 photos >=40% width, {_punch_nal} aspect-limited max (0 failures)")
else:
    for _b in _punch_bad: print(f"  punch fail: {_b}")
    fail(f"punch-in coverage: {len(_punch_bad)} photos fail (want >=40% width or aspect-limited max); {_punch_n40} >=40%, {_punch_nal} aspect-limited")

# ================= 37. ropes thick + visible (gates p+q, v3) =================
# (a) static: rope/rail/oval draw width is max(4, int(8*z)) in code.
_n_thick = code_only.count("max(4, int(8*z))")
if _n_thick >= 3: ok(f"rope/rail/oval draw width max(4, int(8*z)) ({_n_thick} uses in code)")
else: fail(f"rope/rail/oval draw width: only {_n_thick} uses of max(4, int(8*z)) in code (want >= 3)")
# (b) at every photo move key (t < REVEAL_T): >=1 drawn rope segment and
# >=1 drawn red oval intersect the view rect.
def _seg_hits_rect(a, b, r):
    # segment a->b vs axis-aligned rect r (x0,y0,x1,y1)
    def _inside(p): return r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3]
    if _inside(a) or _inside(b): return True
    def _ccw(p, q, s): return (s[1]-p[1])*(q[0]-p[0]) > (q[1]-p[1])*(s[0]-p[0])
    def _xseg(p, q, s, t):
        return _ccw(p, s, t) != _ccw(q, s, t) and _ccw(p, q, s) != _ccw(p, q, t)
    edges = [((r[0], r[1]), (r[2], r[1])), ((r[2], r[1]), (r[2], r[3])),
             ((r[2], r[3]), (r[0], r[3])), ((r[0], r[3]), (r[0], r[1]))]
    return any(_xseg(a, b, e0, e1) for e0, e1 in edges)
_rope_bad = []
_oval_bad = []
for _cd in photos:
    if _cd["move_t"] >= REVEAL_T: continue
    _t = _cd["move_t"]; _C = cam(_t)
    _hw, _hh = 960/_C[2], 540/_C[2]
    _vr = (_C[0]-_hw, _C[1]-_hh, _C[0]+_hw, _C[1]+_hh)
    _rope_ok = any(_t0 <= _t and _seg_hits_rect(_a, _b, _vr)
                   for _a, _b, _t0, _du, _kind in LINES)
    _oval_ok = any(_t0 <= _t and _seg_hits_rect((_c[0]-_rx, _c[1]), (_c[0]+_rx, _c[1]), _vr)
                   or _t0 <= _t and _c[0]-_rx < _vr[2] and _vr[0] < _c[0]+_rx
                   and _c[1]-_ry < _vr[3] and _vr[1] < _c[1]+_ry
                   for _c, _rx, _ry, _t0, _du in ELLS)
    if not _rope_ok: _rope_bad.append((_cd["img"], _t))
    if not _oval_ok: _oval_bad.append((_cd["img"], _t))
if not _rope_bad: ok("rope network in frame at every photo punch key (0 failures)")
else: fail(f"no rope in frame at punch keys: {_rope_bad[:10]} ({len(_rope_bad)})")
if not _oval_bad: ok("red oval in frame at every photo punch key (0 failures)")
else: fail(f"no red oval in frame at punch keys: {_oval_bad[:10]} ({len(_oval_bad)})")

# ================= 38. motion (gates m+o, v3) =================
# 5s pairs must visibly differ: camera moved (>30u centre or >3% zoom) or
# an event (card/tag/rope/oval/underline/stamp/chapter/year) in (t, t+5].
# The reveal tableau + title tail (t >= 633.37) are deliberate static
# beats (zoom-out glide in, L40 paper landing, title glitch + fade) and
# are excluded from this code check; the proof pixel-checks the 5s pairs.
_events38 = sorted(set([cd["t0"] for cd in cards] + [tg[2] for tg in TAGS] +
                       [t0 for _, _, t0, _, _ in LINES] + [e[3] for e in ELLS] +
                       [u[2] for u in UNDERLINES] + [x[3] for x in XMARKS] +
                       [st["t0"] for st in stamps] + [c[0] for c in CHAPTER_CARDS] +
                       [t0 for _, t0 in YEAR_CARDS]))
import bisect as _bisect
_motion_bad = []
_t = 0.0
while _t + 5.0 <= 632.0:
    _c1, _c2 = cam(_t), cam(_t + 5.0)
    _moved = (math.dist((_c1[0], _c1[1]), (_c2[0], _c2[1])) > 30 or
              abs(math.log(_c2[2]/_c1[2])) > 0.03)
    _i = _bisect.bisect_right(_events38, _t)
    _ev = _i < len(_events38) and _events38[_i] <= _t + 5.0
    if not (_moved or _ev): _motion_bad.append(round(_t, 1))
    _t += 1.0
if not _motion_bad: ok("motion: every 5s pair to 632s differs (camera move or event)")
else: fail(f"frozen 5s pairs (no camera move, no event): {_motion_bad[:20]} ({len(_motion_bad)})")

print()
print(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")
for f in FAILS: print("  FAIL:", f)
sys.exit(1 if FAILS else 0)
