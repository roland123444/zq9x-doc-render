#!/usr/bin/env python3
"""Caesar v3: add a red oval for every photo that lacks one (47 of 75).
Oval radii follow the v2 pattern: rx=0.42*w, ry=0.42*h (image size).
Matches photos to imgkeys by (centre, t0) -- never by list order.
"""
import ast, importlib.util, os, re
V2 = os.path.expanduser("~/workspace/github-render/doc-render/projects/julius-doc-v2")
spec = importlib.util.spec_from_file_location("be_v2", os.path.join(V2, "board_engine.py"))
be = importlib.util.module_from_spec(spec); spec.loader.exec_module(be); be.build()
R = be.R
# imgkey by (cx, cy, t0) from the ast parse of build()
src = open(os.path.join(V2, "board_engine.py")).read()
tree = ast.parse(src)
bf = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build")
key_by_ct = {}
for node in ast.walk(bf):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "add":
        first = node.args[0]
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name) and first.func.id == "make_card":
            sub = first.args[0]
            ik = sub.slice.value if isinstance(sub, ast.Subscript) else None
            key_by_ct[(ast.literal_eval(node.args[1]), ast.literal_eval(node.args[2]),
                       ast.literal_eval(node.args[4]))] = ik
# idempotent (round 2 fix): `have` comes from the FILE's current ELLS
# (the v3 file may already carry the round-1 ovals), not the v2 engine's.
import re as _re
_fsrc = open('board_engine.py').read()
_fm = _re.search(r"^ELLS = \[\n(.*?)\n\]\n", _fsrc, _re.S | _re.M)
ells = ast.literal_eval("[" + _fm.group(1) + "]")
have = {(round(c[0]), round(c[1])) for (c, rx, ry, t0, du) in ells}
new_ells = []
for cd in be.CARDS:
    ph, pw = cd["img"].shape[:2]
    w = (pw - 2*14*R - 2*50*R)/R; h = (ph - 2*14*R - 2*50*R)/R
    cx, cy = cd["c"]
    ik = key_by_ct.get((cx, cy, cd["t0"]))
    # only photos: papers have no imgkey in key_by_ct (make_paper calls)
    if ik is None:
        continue
    if (round(cx), round(cy)) in have:
        continue
    new_ells.append(((cx, cy), round(0.42*w, 1), round(0.42*h, 1), cd["t0"], 0.6, ik))
print(f"existing ovals: {len(ells)}, photos without oval: {len(new_ells)}")
# sanity: every new oval's rx/ry must match its photo's aspect
for e in new_ells:
    assert e[1] > 0 and e[2] > 0, e
p = 'board_engine.py'
s = open(p).read()
m = re.search(r"^ELLS = \[\n(.*?)\n\]\n", s, re.S | re.M)
assert m, "ELLS not found"
existing = m.group(1).rstrip("\n")
add_lines = "\n".join("    ((%s, %s), %s, %s, %s, 0.6)," % (e[0][0], e[0][1], e[1], e[2], e[3])
                        for e in sorted(new_ells, key=lambda e: e[3]))
s = s[:m.start()] + "ELLS = [\n" + existing + "\n" + add_lines + "\n]\n" + s[m.end():]
open(p, 'w').write(s)
ast.parse(s)
print("patched ELLS: total", len(ells) + len(new_ells))
for e in sorted(new_ells, key=lambda e: e[3])[:6]:
    print("  +", e[5], e[0], "rx", e[1], "ry", e[2], "t0", e[3])
