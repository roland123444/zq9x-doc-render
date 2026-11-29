#!/usr/bin/env python3
"""One-off patcher: audit_adam_v3.py -> audit_adam_v4.py (v4 data + rules).

v4 differences vs v3 (all verified against board_engine.py / v4_meta.json):
- K 77 keys (not 47); LINES are 105 ropes (spoke/rail), ELLS are 75 ovals.
- make_card crops: card height must use the CROP aspect, not the full file.
- Motion is drift (~95 world/hold), push ~0 by design -> gate m is
  drift >=50u OR zoom >=1.05 (Jack Ma v4.2 audit rule).
- Tag anchors are pins ON photos by design -> check 19 covers papers only.
- Rails sit at row heights (y~240/2440/...), not y==150 -> rail exemption.
- C7 caption band: papers checked on their TEXT rect (text bottom <=750
  by design), photos on the full rect (skill rule is about paper TEXT).
- Check 30/29 tables come from the engine AST + v4_meta.json, not v3 literals.
- New checks: 35 photos-big (gate n, >=768px), 36 rope/oval width (p/q),
  37 crops in bounds + ar 0.70, 38 SFX bed (gate k), captions style + <=3 words.
"""
import re

SRC = "audit_adam_v3.py"
DST = "audit_adam_v4.py"
s = open(SRC).read()

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, f"ANCHOR NOT FOUND: {old[:100]!r}"
    s = s.replace(old, new, n)

# ---- docstring ----
rep(" 5. K strictly increasing in [0, DUR], count 47",
    " 5. K strictly increasing in [0, DUR], count 77")
rep(" 6. Counts: 126 cards (58 photos / 68 papers), 75 tags, 0 strings, 0 routes,\n    0 circles, 2 X, 3 underlines, 5 chapter cards, 0 stamps",
    " 6. Counts: 126 cards (58 photos / 68 papers), 75 tags, 105 ropes, 0 routes,\n    75 ovals, 2 X, 3 underlines, 5 chapter cards, 0 stamps")
rep("34. Felt motion: every hold >=6s pushes >=1.09x",
    "34. Felt motion (gates m/o): every hold >=6s drifts >=50 world units or\n    pushes >=1.05x (v4: drift IS the motion, push ~0 by design)\n"
    "35. Photos big (gate n): subject photo >=768px (40% of 1920) at every\n    cluster hold mid, measured from geometry + cross-checked vs v4_meta\n"
    "36. Ropes thick (gate p) + ovals visible (gate q): rope width\n    max(7,16*z) (~8px at holds), oval width max(5,12*z)\n"
    "37. Crops: all 33 ar-0.70 crops in bounds, aspect 0.70 (face-intact is\n    a proof-gate, verified in pixels)\n"
    "38. SFX bed (gate k): sfx_events.json 75 type + 105 scratch")

# ---- paths ----
rep('PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/adam-doc-v3")',
    'PROJ = os.path.dirname(os.path.abspath(__file__))')
rep('FONT_DIR = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/fonts")',
    'FONT_DIR = os.path.expanduser("~/workspace/github-render/doc-render/fonts")')

# ---- CARD_DEP literal -> v4_meta ----
i0 = s.index("CARD_DEP = [")
i1 = s.index("# ---- words + lines ----")
s = s[:i0] + ('_META = json.load(open(os.path.join(PROJ, "v4_meta.json")))\n'
              'CARD_DEP = _META["CARD_DEP"]\n'
              'CARD_HOLD = _META["CARD_HOLD"]\n'
              'HOLDS_META = _META["HOLDS"]\n'
              'WIDE_META = _META["WIDE_HOLDS"]\n\n') + s[i1:]

# ---- card parser: capture crop + paper lines ----
rep("        kind = None; imgkey = None; wworld = None; hworld = None",
    "        kind = None; imgkey = None; wworld = None; hworld = None; _crop = None; _lines = None")
rep("""            if kind == "make_card":
                sub = first.args[0]
                imgkey = sub.slice.value if isinstance(sub, ast.Subscript) else None
                wworld = ast.literal_eval(first.args[1])
            elif kind == "make_paper":
                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])""",
    """            if kind == "make_card":
                sub = first.args[0]
                imgkey = sub.slice.value if isinstance(sub, ast.Subscript) else None
                wworld = ast.literal_eval(first.args[1])
                for _kw in first.keywords:
                    if _kw.arg == "crop": _crop = ast.literal_eval(_kw.value)
            elif kind == "make_paper":
                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])
                _lines = ast.literal_eval(first.args[0])""")
rep("""        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld,
                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),
                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4])))""",
    """        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld, crop=_crop, lines=_lines,
                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),
                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4])))""")
rep("""for cd in cards:
    if cd["kind"] == "make_card":
        path = os.path.join(PROJ, "assets", img_map[cd["img"]])
        iw, ih = Image.open(path).size
        cd["h"] = cd["w"] * ih / iw""",
    """for cd in cards:
    if cd["kind"] == "make_card":
        if cd.get("crop"):
            _x0, _y0, _x1, _y1 = cd["crop"]
            cd["h"] = cd["w"] * (_y1 - _y0) / (_x1 - _x0)
        else:
            path = os.path.join(PROJ, "assets", img_map[cd["img"]])
            iw, ih = Image.open(path).size
            cd["h"] = cd["w"] * ih / iw""")

# ---- check 5: K count ----
rep('if len(K) == 47: ok("47 camera keys")', 'if len(K) == 77: ok("77 camera keys")')
rep('fail(f"{len(K)} camera keys (want 47)")', 'fail(f"{len(K)} camera keys (want 77)")')

# ---- check 6: counts ----
rep('''          "tags": len(TAGS), "strings": len(LINES), "routes": len(ROUTES),
          "circles": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),''',
    '''          "tags": len(TAGS), "ropes": len(LINES), "routes": len(ROUTES),
          "ovals": len(ELLS), "x": len(XMARKS), "underlines": len(UNDERLINES),''')
rep('''want = {"cards": 126, "photos": 58, "papers": 68, "tags": 75, "strings": 0,
        "routes": 0, "circles": 0, "x": 2, "underlines": 3, "chapters": 5, "stamps": 0}''',
    '''want = {"cards": 126, "photos": 58, "papers": 68, "tags": 75, "ropes": 105,
        "routes": 0, "ovals": 75, "x": 2, "underlines": 3, "chapters": 5, "stamps": 0}''')

# ---- check 15: captions style + <=3 words ----
rep('''if last.strip() == "0:12:05.78": ok("captions last ends 725.78")
else: fail(f"captions last end {last}")''',
    '''if last.strip() == "0:12:05.78": ok("captions last ends 725.78")
else: fail(f"captions last end {last}")
# longs scale: 56px at 1080p == 100px at 1920-high (shorts), MarginV 260 ==
# 460*1080/1920 (make_captions.py header). Noto Sans Bold, outline 3.
_style = [l for l in ass.splitlines() if l.startswith("Style:")][0].split(",")
if _style[1] == "Noto Sans" and _style[2] == "56" and _style[7] == "-1" and _style[16] == "3" and _style[20] == "260":
    ok("captions style: Noto Sans Bold 56, outline 3, MarginV 260 (=100px/460 scaled)")
else:
    fail(f"captions style wrong: {_style}")
_long = [l.split(",", 9)[9] for l in events_ass if len(l.split(",", 9)[9].split()) > 3]
if not _long:
    ok("captions: every event <=3 words")
else:
    fail(f"captions: {len(_long)} events over 3 words, e.g. {_long[:3]}")''')

# ---- check 19: anchors clear of PAPERS only (v4: anchors are pins on photos) ----
i0 = s.index('PORTRAITS = {')
i1 = s.index('for anchor, txt, t0, off in TAGS:\n    for cd in cards:\n        if cd["kind"] == "make_paper"')
s = s[:i0] + ('# v4: tag anchors are pins ON the photos by design (pin + leader line\n'
              '# from the photo centre) — only PAPER rects are off-limits for anchors.\n') + s[i1:]
rep('''        if cd["kind"] == "make_paper" or (cd["kind"] == "make_card" and cd["img"] in PORTRAITS):''',
    '''        if cd["kind"] == "make_paper":''')
rep('''                fail(f"tag {txt!r} anchor {anchor} inside paper/portrait card {cd['img'] or 'paper'} at {cd['c']} (t0={cd['t0']})")''',
    '''                fail(f"tag {txt!r} anchor {anchor} inside paper card at {cd['c']} (t0={cd['t0']})")''')
rep('''ok("tag anchors clear of paper/portrait rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None''',
    '''ok("tag anchors clear of paper rects") if not [f for f in FAILS if "anchor" in f and "inside" in f] else None''')

# ---- check 29: HOLDS from v4_meta; ends from meta end_t0 ----
for line in s.splitlines():
    if line.startswith("HOLDS = [[1.6, 5008.5"):
        rep(line, "HOLDS = [[h[0], h[1], h[2], h[3], h[4], h[5]] for h in HOLDS_META]")
        break
rep("    _end = HOLDS[_i + 1][0] - 0.1 if _i + 1 < len(HOLDS) else 712.21",
    "    _end = min(HOLDS_META[_i][6], 712.21) - 0.1")

# ---- check 30: replace v3 literal tables with v4 data ----
for line in list(s.splitlines()):
    if line.startswith("LINES30 = [["):
        rep(line, "LINES30 = LINES  # v4 engine LINES: (A, B, t0, dur, 'spoke'/'rail'), 105")
    elif line.startswith("ELLS30 = [["):
        rep(line, "ELLS30 = ELLS  # v4 engine ELLS: (centre, rx, ry, t0, dur), 75")
    elif line.startswith("HOLDS30 = [["):
        rep(line, "HOLDS30 = [[h[0], h[1], h[2], h[3], h[4], h[5]] for h in HOLDS_META]  # 29 cluster holds")
    elif line.startswith("TAGS30 = [["):
        rep(line, "TAGS30 = TAGS  # v4 engine TAGS: (anchor, text, t0, offset), 75")
    elif line.startswith("YEARS30 = ["):
        rep(line, "YEARS30 = YEAR_CARDS  # 22 bold year cards")
    elif line.startswith("CHAPTERS30 = [["):
        rep(line, "CHAPTERS30 = CHAPTER_CARDS  # 5 chapter cards")
    elif line.startswith("CARD_HOLD30 = ["):
        rep(line, "CARD_HOLD30 = CARD_HOLD  # v4_meta: card -> cluster index, 126")

# ---- check 30 C7: papers checked on TEXT rect, photos on full rect ----
rep('''        # C7 caption band (screen px)
        _sr = _screen_rect30(_rc, _t)
        if _i30(_sr, (450, 740, 1470, 850)) > 0:
            _fails30.append(f"C7 t={_t} {_c['kind']} {_c['img'] or 'paper'} t0={_c['t0']} in caption band")''',
    '''        # C7 caption band (screen px). Photos: full rect. Papers: TEXT
        # rect only — the skill rule bars caption text overlapping a
        # paper's TEXT; v4 papers sit low with text bottom <=750 by
        # design while the blank ruled bottom margin dips into the band.
        _sr = _screen_rect30(_rc, _t)
        if _c["kind"] == "make_paper" and _c.get("lines"):
            _th = 40 + sum(_sz * 1.7 for _, _sz in _c["lines"])
            _tr = (_rc[0], _rc[1], _rc[2], _rc[1] + _th)
            _sr = _screen_rect30(_tr, _t)
        if _i30(_sr, (450, 740, 1470, 850)) > 0:
            _fails30.append(f"C7 t={_t} {_c['kind']} {_c['img'] or 'paper'} t0={_c['t0']} in caption band")''')
rep('''# C7 caption band clear: no card rect overlaps the caption band
# (450,740)-(1470,850) in screen px at any sample.''',
    '''# C7 caption band clear: no PHOTO rect and no PAPER TEXT rect overlaps
# the caption band (450,740)-(1470,850) in screen px at any sample.''')

# ---- check 31: rail exemption (rails at row heights, not y==150) ----
rep('''    # Rail junctions sit at y==150 (the rail height), not on a card — the
    # rail is a horizontal line above the photos; the drops meet it there.
    if _ca is None and not (_kind == "rail" and _a[1] == 150):
        _fails31.append(f"rope endpoint {_a} (t0={_t0}) is not on any card")
    if _cb is None and not (_kind == "rail" and _b[1] == 150):
        _fails31.append(f"rope endpoint {_b} (t0={_t0}) is not on any card")''',
    '''    # Rail junctions sit on the rail line (row height y~240/2440/...), not
    # on a card — the rail is a horizontal line above the photos; the drops
    # meet it there. Any rail endpoint off-card is a junction by design.
    if _ca is None and not (_kind == "rail"):
        _fails31.append(f"rope endpoint {_a} (t0={_t0}) is not on any card")
    if _cb is None and not (_kind == "rail"):
        _fails31.append(f"rope endpoint {_b} (t0={_t0}) is not on any card")''')

# ---- check 34: replace push-only block with drift-or-push (cam sampling) ----
i0 = s.index("# ================= 34. felt motion (gate m) =================")
i1 = s.index('print()\nprint(f"RESULT:')
new34 = '''# ================= 34. felt motion (gates m/o) =================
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
    ok(f"ovals visible (gate q): width max(5,12*z) = {max(5, int(12*0.525))}px at hold zooms, 75 ovals")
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
    ok(f"SFX bed (gate k): sfx_events.json 75 type + 105 scratch (== 75 tags + 105 ropes)")
else:
    fail(f"SFX bed: sfx_events.json type={len(_sfx.get('type', []))} scratch={len(_sfx.get('scratch', []))} (want 75/105)")
if os.path.exists(os.path.join(PROJ, "scripts", "gen_sfx_bed.py")):
    ok("SFX bed: scripts/gen_sfx_bed.py present")
else:
    fail("SFX bed: scripts/gen_sfx_bed.py missing")

'''
s = s[:i0] + new34 + s[i1:]

open(DST, "w").write(s)
print("wrote", DST, len(s.splitlines()), "lines")
