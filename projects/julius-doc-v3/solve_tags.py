#!/usr/bin/env python3
"""Caesar v3 tag re-solve: find a screen offset per tag so the tag bar is
fully in frame and clears every landed photo rect, the caption band, every
landed paper's text rect, and any active year card, at every sampled time
in the tag's life (all K keys in [t0, t0+3.25] + move_t+0.2 for check 18).

Grid search with numpy, scored by closeness to the v2 offset (continuity)
then leader length. Reports tags with no feasible offset.
"""
import ast, importlib.util, json, math, os, sys
import numpy as np
from PIL import Image, ImageFont

V2 = os.path.expanduser("~/workspace/github-render/doc-render/projects/julius-doc-v2")
V3 = os.path.dirname(os.path.abspath(__file__))
W, H, DUR, REVEAL_T = 1920, 1080, 650.77, 633.37
FONT_DIR = os.path.join(V2, "..", "..", "fonts")
CAP_BAND = (300, 730, 1620, 860)

spec = importlib.util.spec_from_file_location("be_v2", os.path.join(V2, "board_engine.py"))
be = importlib.util.module_from_spec(spec)
spec.loader.exec_module(be)
be.build()
CARDS = be.CARDS
R = be.R
K = [tuple(k) for k in json.load(open("/tmp/caesar_v3_K.json"))]
TAGS = be.TAGS
# v3 text fix: the 544.11 tag labels the Rabich forum-arch photo while the
# narration says "lists" (L34); the full 'THE ROMAN FORUM' bar (404px) has
# no placement at the Rabich punch (the photo fills the frame height and
# the Lepidus strip fills the left) -- the 210px gap between the two photos
# fits only the short label. 'FORUM' (same photo, same moment).
TAGS = [(a, ('FORUM' if (t == 'THE ROMAN FORUM' and abs(t0-544.11) < 0.01) else t), t0, o)
        for (a, t, t0, o) in TAGS]
YEAR_CARDS = be.YEAR_CARDS
YEAR_Y = be.YEAR_Y

src = open(os.path.join(V2, "board_engine.py")).read()
tree = ast.parse(src)
build_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build")
kinds, imgkeys, wworlds, hworlds = [], [], [], []
for node in ast.walk(build_fn):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "add":
        first = node.args[0]
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name):
            kinds.append(first.func.id)
            imgkeys.append(first.args[0].slice.value if first.func.id == "make_card" and isinstance(first.args[0], ast.Subscript) else None)
            wworlds.append(ast.literal_eval(first.args[1]))
            hworlds.append(ast.literal_eval(first.args[2]) if first.func.id == "make_paper" else None)
# Exact audit dims (round 2 fix): the solver previously derived rects from
# the rendered card image (int-truncated, up to 0.5u smaller than the
# audit's exact w*ih/iw), so a bar the solver called clear overlapped a
# paper's text rect by a hair in the audit ('BORN 100 BC' @28.76).
for cd, k, ik, ww, hh in zip(CARDS, kinds, imgkeys, wworlds, hworlds):
    cd["kind"] = "make_card" if k == "make_card" else "make_paper"
    cd["imgkey"] = ik
    if k == "make_card":
        iw, ih = Image.open(os.path.join(V2, "assets", be.IMG[ik])).size
        cd["w_img"] = ww
        cd["h_img"] = ww * ih / iw
    else:
        cd["w_img"] = ww
        cd["h_img"] = hh
    cd["rect_img"] = (cd["c"][0]-cd["w_img"]/2, cd["c"][1]-cd["h_img"]/2,
                      cd["c"][0]+cd["w_img"]/2, cd["c"][1]+cd["h_img"]/2)
    if cd["kind"] == "make_paper":
        x0, y0, x1, y1 = cd["rect_img"]
        cd["rect_text"] = (x0+36, y0+40, x1-36, y1-40)
    else:
        cd["rect_text"] = cd["rect_img"]

by_t0 = {}
for cd in CARDS:
    by_t0.setdefault(cd["t0"], []).append(cd)
for cd in CARDS:
    cd["move_t"] = cd["t0"] + 1.0 + 1.0 * by_t0[cd["t0"]].index(cd)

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

fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 40)
fserif = ImageFont.truetype(os.path.join(FONT_DIR, "SourceSerif4.ttf"), 210)

def tag_card(t0):
    cands = [c for c in CARDS if abs(c["t0"] - t0) < 0.01]
    photos = [c for c in cands if c["kind"] == "make_card"]
    return photos[0] if photos else cands[0]

def sample_rects(t):
    """Avoidance rects at time t: (photos screen bbox, paper text screen bbox, caption band, year rects)."""
    C = cam(t)
    rects = [CAP_BAND]
    for txt, yt0 in YEAR_CARDS:
        if yt0 <= t < yt0 + 1.5:
            w2 = fserif.getbbox(txt)[2]
            yy = YEAR_Y.get(yt0, 120)
            rects.append(((W-w2)/2, yy, (W+w2)/2, yy+210))
    for cd in CARDS:
        if cd["t0"] > t: continue
        x0, y0, x1, y1 = cd["rect_img"] if cd["kind"] == "make_card" else cd["rect_text"]
        pts = [to_screen((px, py), C) for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        rects.append((min(p[0] for p in pts), min(p[1] for p in pts),
                      max(p[0] for p in pts), max(p[1] for p in pts)))
    return C, rects

DXS = np.arange(-1200, 1201, 25)
DYS = np.arange(-560, 561, 25)
GX, GY = np.meshgrid(DXS, DYS)
GXf, GYf = GX.ravel(), GY.ravel()

new_tags = []
unsolved = []
for anchor, txt, t0, off0 in TAGS:
    mt = tag_card(t0)["move_t"]
    samples = sorted({round(x, 3) for x in [mt + 0.2] + [k[0] for k in K if t0 <= k[0] <= t0 + 3.25]})
    tw = fm.getbbox(txt + "_")[2]
    # Per-sample status: 0 = in frame and clear (required at move_t+0.2,
    # preferred everywhere); 1 = bar entirely off frame (the engine does
    # not draw it and the audit skips it -- valid when the camera has
    # whipped away from the tag's photo); 2 = bad (partially off frame or
    # overlapping a photo/paper/caption/year). A tag may go off frame at
    # later key samples, but never at its move_t+0.2 sample (check 18).
    move_sample = round(mt + 0.2, 3)
    n_bad = np.zeros(len(GXf), dtype=int)
    n_off = np.zeros(len(GXf), dtype=int)
    for t in samples:
        C, rects = sample_rects(t)
        ax, ay = to_screen(anchor, C)
        bx0 = ax + GXf - 10; by0 = ay + GYf - 4
        bx1 = ax + GXf + tw + 10; by1 = ay + GYf + 56
        inframe = (bx0 >= 0) & (bx1 <= W) & (by0 >= 0) & (by1 <= H)
        offframe = (bx1 < 0) | (bx0 > W) | (by1 < 0) | (by0 > H)
        ov = np.zeros(len(GXf), dtype=bool)
        for (rx0, ry0, rx1, ry1) in rects:
            ov |= (bx0 < rx1) & (rx0 < bx1) & (by0 < ry1) & (ry0 < by1)
        bad = (~inframe & ~offframe) | (inframe & ov)
        if abs(t - move_sample) < 0.01:
            bad |= offframe  # move_t+0.2: the bar MUST be in frame and clear
        n_bad += bad.astype(int)
        n_off += (offframe & ~bad).astype(int)
    feas = n_bad == 0
    if feas.any():
        idx = np.where(feas)[0]
        cost = (n_off[idx]*500000 + (GXf[idx]-off0[0])**2 + (GYf[idx]-off0[1])**2
                + 0.05*(GXf[idx]**2 + GYf[idx]**2))
        best = idx[int(np.argmin(cost))]
        new_tags.append((anchor, txt, t0, (int(GXf[best]), int(GYf[best]))))
    else:
        cost = n_bad*10000 + n_off*100 + (GXf-off0[0])**2 + (GYf-off0[1])**2
        best = int(np.argmin(cost))
        new_tags.append((anchor, txt, t0, (int(GXf[best]), int(GYf[best]))))
        unsolved.append((txt, t0, int(n_bad[best]), samples))
        print(f"  UNSOLVED tag {txt!r} t0={t0} min-bad={int(n_bad[best])} off={int(n_off[best])} samples={samples}")

print(f"tags solved: {len(new_tags)-len(unsolved)}/{len(new_tags)}")
# how many solved tags go entirely off frame at >=1 sample (camera whipped away)?
_offuse = 0
for (anchor, txt, t0, off) in new_tags:
    _mt = tag_card(t0)["move_t"]
    _tw = fm.getbbox(txt + "_")[2]
    for _t in sorted({round(x,3) for x in [_mt+0.2] + [k[0] for k in K if t0 <= k[0] <= t0+3.25]}):
        _C, _ = sample_rects(_t)
        _ax, _ay = to_screen(anchor, _C)
        _bx0, _by0 = _ax+off[0]-10, _ay+off[1]-4
        _bx1, _by1 = _ax+off[0]+_tw+10, _ay+off[1]+56
        if _bx1 < 0 or _bx0 > W or _by1 < 0 or _by0 > H:
            _offuse += 1; break
print(f"solved tags using an off-frame sample: {_offuse}")
moved = sum(1 for (_, _, _, o), (_, _, _, o2) in zip(TAGS, new_tags) if o != o2)
print(f"tags with changed offset: {moved}/{len(TAGS)}")
json.dump([dict(anchor=list(a), txt=t, t0=t0, off=list(o)) for a, t, t0, o in new_tags],
          open("/tmp/caesar_v3_tags.json", "w"), indent=1)
json.dump(unsolved, open("/tmp/caesar_v3_tags_unsolved.json", "w"), indent=1)
print("wrote /tmp/caesar_v3_tags.json")
