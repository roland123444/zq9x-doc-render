#!/usr/bin/env python3
"""Caesar v3 analysis: classify v2 K keys, compute punch-in framings.

Loads the V2 engine (read-only), builds the card list, and for every photo
card computes:
  - z_need  = 768 / w        (image width >= 40% of 1920)
  - z_fit   = 1080*0.96 / h  (full image height fits the frame)
  - z_clear = smallest z pushing every OTHER landed card's CENTRE out of
              the view rect (check 34 trigger) at the punch moment
  - z_rect  = smallest z pushing every other landed card's full RECT out
              of the view (no edge sliver in pixels)
  - v2 move-key framing + the photo's screen-width % there
Also classifies each K key as: open / chapter / stamp-visit / x-visit /
reveal / title / hold (t0-0.5) / move (card move_t) / drift (same framing
as previous key) / duplicate (<=0.5s after an identical key) / other.
"""
import importlib.util, math, os, sys

V2 = os.path.expanduser("~/workspace/github-render/doc-render/projects/julius-doc-v2")
spec = importlib.util.spec_from_file_location("be_v2", os.path.join(V2, "board_engine.py"))
be = importlib.util.module_from_spec(spec)
spec.loader.exec_module(be)
be.build()
CARDS = be.CARDS
K = be.K
TAGS = be.TAGS
W, H, DUR, REVEAL_T = 1920, 1080, 650.77, 633.37

# card rects (audit style: image w/h only, from aspect)
from PIL import Image
for cd in CARDS:
    pass
# rebuild rects like the audit does: need img key + wworld; recover from build order
# Instead re-derive: CARDS entries have img (BGRA array) and c, rot, t0. Image
# size in px / R = world w/h of the rendered card incl border+pad; image-only
# world w = (px_w - 2*14*R - 2*50*R)/R ; image-only h likewise.
R = be.R
for cd in CARDS:
    ph, pw = cd["img"].shape[:2]
    cd["w_img"] = (pw - 2*14*R - 2*50*R) / R
    cd["h_img"] = (ph - 2*14*R - 2*50*R) / R
    cd["w_card"] = pw / R
    cd["h_card"] = ph / R
    cd["rect_img"] = (cd["c"][0]-cd["w_img"]/2, cd["c"][1]-cd["h_img"]/2,
                      cd["c"][0]+cd["w_img"]/2, cd["c"][1]+cd["h_img"]/2)

# move_t per card (audit check 10/18 logic)
by_t0 = {}
for cd in CARDS:
    by_t0.setdefault(cd["t0"], []).append(cd)
for cd in CARDS:
    cd["move_t"] = cd["t0"] + 1.0 + 1.0 * by_t0[cd["t0"]].index(cd)
    cd["kind"] = "photo" if cd["w_img"] > 0 and True else "paper"
# kind: distinguish photo vs paper by matching build order is hard from the
# imported module; use image aspect vs paper: papers are make_paper (cream,
# 600x250 etc). Recover kind from the v2 audit parse instead: re-parse
# board_engine.py build() with ast like the audit does.
import ast
src = open(os.path.join(V2, "board_engine.py")).read()
tree = ast.parse(src)
build_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build")
kinds, imgkeys = [], []
for node in ast.walk(build_fn):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "add":
        first = node.args[0]
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name):
            kinds.append(first.func.id)
            if first.func.id == "make_card":
                sub = first.args[0]
                imgkeys.append(sub.slice.value if isinstance(sub, ast.Subscript) else None)
            else:
                imgkeys.append(None)
assert len(kinds) == len(CARDS), (len(kinds), len(CARDS))
for cd, k, ik in zip(CARDS, kinds, imgkeys):
    cd["kind"] = "make_card" if k == "make_card" else "make_paper"
    cd["imgkey"] = ik

photos = [c for c in CARDS if c["kind"] == "make_card"]
print(f"cards={len(CARDS)} photos={len(photos)} papers={len(CARDS)-len(photos)} keys={len(K)}")

# ---- classify K keys ----
def key_class(t, i):
    if t >= 645.77: return "title"
    if t >= 637.20: return "reveal-zoomout"
    if abs(t - 633.37) < 0.01: return "reveal"
    if t in (0.0, 0.12): return "open"
    if t in (157.28, 273.01, 384.42, 492.57): return "chapter"
    if abs(t - 458.13) < 0.01: return "x-visit"
    if abs(t - 463.05) < 0.01: return "stamp-visit"
    if abs(t - 467.05) < 0.01: return "stamp-push"
    for cd in CARDS:
        if abs(t - (cd["t0"] - 0.5)) < 0.011: return "hold"
    for cd in CARDS:
        if abs(t - cd["move_t"]) < 0.011: return "move"
    if i > 0:
        pt = K[i-1]
        if abs(t - pt[0]) <= 0.5 and abs(K[i][1]-pt[1]) < 1 and abs(K[i][2]-pt[2]) < 1 and abs(K[i][3]-pt[3]) < 0.01:
            return "dup"
    if i > 0:
        pt = K[i-1]
        if abs(K[i][1]-pt[1]) < 60 and abs(K[i][2]-pt[2]) < 60 and abs(K[i][3]-pt[3]) < 0.12 and 1.5 < t - pt[0] < 6.5:
            return "drift"
    return "other"

from collections import Counter
cls = [key_class(k[0], i) for i, k in enumerate(K)]
print("key classes:", dict(Counter(cls)))
# any move key missing a card? any card missing a move key?
move_ts = sorted(k[0] for k, c in zip(K, cls) if c == "move")
missing = []
for cd in CARDS:
    if not any(abs(cd["move_t"] - mt) < 0.011 for mt in move_ts):
        missing.append((cd["imgkey"] or "paper", cd["t0"], cd["move_t"]))
print(f"cards without an exact move key: {len(missing)}")
for m in missing[:20]: print("  ", m)
others = [(k, c) for k, c in zip(K, cls) if c in ("other",)]
print(f"'other' keys: {len(others)}")
for k, c in others[:25]: print("  ", k)

# ---- punch numbers per photo ----
def cam_at(t):
    return be.cam(t)

print()
print("photo punch table: img, t0, w, h, z_v2move, pct_v2, z_need, z_fit, z_clear, z_rect")
n_pass_v2 = 0
rows = []
for cd in photos:
    mt = cd["move_t"]
    # v2 framing at move key (exact key if present)
    mk = [k for k in K if abs(k[0] - mt) < 0.011]
    if mk:
        z_v2 = mk[0][3]
    else:
        z_v2 = cam_at(mt)[2]
    pct_v2 = cd["w_img"] * z_v2 / 1920 * 100
    if pct_v2 >= 40: n_pass_v2 += 1
    z_need = 768 / cd["w_img"]
    z_fit = 1080 * 0.96 / cd["h_img"]
    # neighbours landed by punch time (t0+1.0+gi -> use move_t)
    t_p = mt
    landed = [o for o in CARDS if o["t0"] <= t_p and o is not cd]
    # z_clear: smallest z (scan 0.5..4.0 step .01) with all other CENTRES out of view
    def centres_out(z):
        hw, hh = 960/z, 540/z
        for o in landed:
            if abs(o["c"][0]-cd["c"][0]) <= hw+10 and abs(o["c"][1]-cd["c"][1]) <= hh+10:
                return False
        return True
    def rects_out(z):
        hw, hh = 960/z, 540/z
        vx0, vy0, vx1, vy1 = cd["c"][0]-hw, cd["c"][1]-hh, cd["c"][0]+hw, cd["c"][1]+hh
        for o in landed:
            x0, y0, x1, y1 = o["rect_img"]
            if x0 < vx1 and vx0 < x1 and y0 < vy1 and vy0 < y1:
                return False
        return True
    z_clear = next((z/100 for z in range(50, 401) if centres_out(z/100)), None)
    z_rect = next((z/100 for z in range(50, 401) if rects_out(z/100)), None)
    rows.append((cd["imgkey"], cd["t0"], cd["w_img"], cd["h_img"], z_v2, pct_v2, z_need, z_fit, z_clear, z_rect))
    print(f"{cd['imgkey']:22s} t0={cd['t0']:7.2f} w={cd['w_img']:6.1f} h={cd['h_img']:6.1f} z_v2={z_v2:5.2f} pct_v2={pct_v2:5.1f}% z_need={z_need:.2f} z_fit={z_fit:.2f} z_clear={z_clear} z_rect={z_rect}")

print()
print(f"v2 move keys already >=40%: {n_pass_v2}/75")
print("aspect-limited (z_need > z_fit):", sum(1 for r in rows if r[6] > r[7]))
for r in rows:
    if r[6] > r[7]:
        print(f"  aspect-limited: {r[0]} t0={r[1]} z_need={r[6]:.2f} z_fit={r[7]:.2f} max_pct={r[2]*r[7]/1920*100:.1f}%")
print("z_rect is None (cannot clear all rects even at z=4):", sum(1 for r in rows if r[9] is None))
for r in rows:
    if r[9] is None:
        print(f"  rect-blocked: {r[0]} t0={r[1]} z_clear={r[8]}")
import json
json.dump([dict(img=r[0], t0=r[1], w=r[2], h=r[3], z_v2=r[4], pct_v2=r[5], z_need=r[6], z_fit=r[7], z_clear=r[8], z_rect=r[9]) for r in rows],
          open("/tmp/caesar_v3_punch.json", "w"), indent=1)
print("wrote /tmp/caesar_v3_punch.json")
