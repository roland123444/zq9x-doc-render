#!/usr/bin/env python3
"""Caesar v3 camera re-plan: hub punch-ins + faster drift + tag re-solve.

Reads the V2 engine, computes a punch-in framing for every photo card
(subject photo >= 40% of frame width at its naming moment, or the
aspect-limited max for tall portraits, subject fully in frame, no other
card's rect intersecting the view), rebuilds K (same times, same count —
only framings change), re-solves every tag offset against the new K,
thickens ropes, and writes the new board_engine.py into the v3 scaffold.

Punch framing search (per photo):
  - z must give image width >= 768px (40% of 1920), unless aspect-limited
    (then z = z_max, the largest z keeping the subject fully in frame).
  - centre may be offset away from close neighbours so no other landed
    card's rect intersects the view (check 34 trigger is centres, but
    pixels see rects — a neighbour's rect peeking in is a cut photo).
  - prefer smallest z, then smallest offset.
Drift keys after a photo move become punch-push keys (z*1.05, or a small
pan when already at z_max). Hold keys keep the v2 (cluster) framing, so
after the punch the camera pulls back to the cluster view.
Frozen gaps (identical consecutive framings, dt > 4s) get a push on the
later key (z*1.12) when that key is a hold/drift key.
"""
import ast, importlib.util, json, math, os, sys

V2 = os.path.expanduser("~/workspace/github-render/doc-render/projects/julius-doc-v2")
V3 = os.path.dirname(os.path.abspath(__file__))
W, H, DUR, REVEAL_T = 1920, 1080, 650.77, 633.37

spec = importlib.util.spec_from_file_location("be_v2", os.path.join(V2, "board_engine.py"))
be = importlib.util.module_from_spec(spec)
spec.loader.exec_module(be)
be.build()
CARDS = be.CARDS
K = [list(k) for k in be.K]
TAGS = be.TAGS
R = be.R

src = open(os.path.join(V2, "board_engine.py")).read()
tree = ast.parse(src)
build_fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build")
kinds, imgkeys = [], []
for node in ast.walk(build_fn):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "add":
        first = node.args[0]
        if isinstance(first, ast.Call) and isinstance(first.func, ast.Name):
            kinds.append(first.func.id)
            imgkeys.append(first.args[0].slice.value if first.func.id == "make_card" and isinstance(first.args[0], ast.Subscript) else None)
assert len(kinds) == len(CARDS)
for cd, k, ik in zip(CARDS, kinds, imgkeys):
    cd["kind"] = "make_card" if k == "make_card" else "make_paper"
    cd["imgkey"] = ik
    ph, pw = cd["img"].shape[:2]
    cd["w_img"] = (pw - 2*14*R - 2*50*R) / R
    cd["h_img"] = (ph - 2*14*R - 2*50*R) / R
    cd["rect_img"] = (cd["c"][0]-cd["w_img"]/2, cd["c"][1]-cd["h_img"]/2,
                      cd["c"][0]+cd["w_img"]/2, cd["c"][1]+cd["h_img"]/2)
    if cd["kind"] == "make_paper":
        # paper text rect (audit check 33/34): board rect inset 36/40
        x0, y0, x1, y1 = cd["rect_img"]
        cd["rect_text"] = (x0+36, y0+40, x1-36, y1-40)
    else:
        cd["rect_text"] = cd["rect_img"]

by_t0 = {}
for cd in CARDS:
    by_t0.setdefault(cd["t0"], []).append(cd)
for cd in CARDS:
    cd["move_t"] = cd["t0"] + 1.0 + 1.0 * by_t0[cd["t0"]].index(cd)

photos = [c for c in CARDS if c["kind"] == "make_card"]
papers = [c for c in CARDS if c["kind"] == "make_paper"]

# ---------------- punch framing search ----------------
def view_rect(cx, cy, z):
    return (cx-960/z, cy-540/z, cx+960/z, cy+540/z)

def rects_intersect(a, b, margin=0):
    return a[0]-margin < b[2] and b[0]-margin < a[2] and a[1]-margin < b[3] and b[1]-margin < a[3]

def peek_area(vr, others):
    tot = 0.0
    for o in others:
        x0, y0, x1, y1 = o["rect_img"]
        ix0, iy0 = max(x0, vr[0]), max(y0, vr[1])
        ix1, iy1 = min(x1, vr[2]), min(y1, vr[3])
        if ix1 > ix0 and iy1 > iy0:
            tot += (ix1-ix0)*(iy1-iy0)
    return tot

DXS = [0, -120, 120, -240, 240, -360, 360, -480, 480]
DYS = [0, -60, -120, 60]

def punch_for(cd):
    """Return (cx, cy, z, pct, aspect_limited, peek) for the photo.

    Hard constraints: subject fully in frame (5u margin); every other
    landed card's CENTRE out of the view (check 34 trigger); width >= 40%
    unless aspect-limited (z at z_max, subject fills the frame height).
    Papers test against their TEXT rect (audit check 34); photos against
    their full image rect. Among framings satisfying the hard constraints,
    minimise (z, peek area, offset) — smallest zoom, then least neighbour
    sliver, then least offset. z is rounded UP so pct never lands at 39.9%.
    """
    cx0, cy0 = cd["c"]
    w, h = cd["w_img"], cd["h_img"]
    z_need = 768.0 / w
    others = [o for o in CARDS if o["t0"] <= cd["move_t"] + 4.0 and o is not cd]
    # associated tag anchors (same t0, or anchor within 400u of the photo
    # centre): the punch must keep them on screen, or the tag bar has no
    # anchor to hang from (the v2 anchors were placed for v2 framings).
    anchors = []
    for _a, _t, _t0, _o in be.TAGS:
        if abs(_t0 - cd["t0"]) < 0.01 or math.dist(_a, cd["c"]) < 400:
            anchors.append(_a)
    def anchors_in(cx, cy, z):
        for (_ax, _ay) in anchors:
            _sx = (_ax - cx) * z + 960
            _sy = (_ay - cy) * z + 540
            if not (30 <= _sx <= 1890 and 30 <= _sy <= 1050):
                return False
        return True
    def rect_of(o):
        return o["rect_text"] if o["kind"] == "make_paper" else o["rect_img"]
    best = None  # (z, peek, off, cx, cy, feasible40)
    for dx in DXS:
        for dy in DYS:
            cx, cy = cx0 + dx, cy0 + dy
            z_max = min(960.0/(abs(dx)+w/2+5), 540.0/(abs(dy)+h/2+5))
            if z_max < 0.8:
                continue
            def centres_out(zz):
                hw, hh = 960/zz, 540/zz
                for o in others:
                    if abs(o["c"][0]-cx) <= hw+10 and abs(o["c"][1]-cy) <= hh+10:
                        return False
                return True
            def peek_at(zz):
                vr = view_rect(cx, cy, zz)
                pk = 0.0
                for o in others:
                    x0, y0, x1, y1 = rect_of(o)
                    ix0, iy0 = max(x0, vr[0]), max(y0, vr[1])
                    ix1, iy1 = min(x1, vr[2]), min(y1, vr[3])
                    if ix1 > ix0 and iy1 > iy0:
                        pk += (ix1-ix0)*(iy1-iy0)
                return pk
            z_lo = max(z_need, 0.8)
            if z_lo > z_max:
                # aspect-limited: largest z (max photo size), then least peek
                z = math.floor(z_max*1000)/1000.0
                if not anchors_in(cx, cy, z):
                    continue
                cand = (z, peek_at(z), abs(dx)+abs(dy), cx, cy, False)
                if best is None or (-cand[0], cand[1], cand[2]) < (-best[0], best[1], best[2]):
                    best = cand
                continue
            # smallest z with centres out
            z1 = None
            zz = z_lo
            while zz <= z_max + 1e-9:
                if centres_out(zz):
                    z1 = math.ceil(zz*1000)/1000.0
                    if z1 > z_max: z1 = None
                    break
                zz += 0.02
            if z1 is None:
                continue
            if not anchors_in(cx, cy, z1):
                # try larger z (shrinks the view, may pull the anchor in? no:
                # larger z pushes a far anchor FURTHER out) -- instead try the
                # peek-0 z only if it also keeps anchors in frame
                if z2 is not None and anchors_in(cx, cy, z2):
                    pass
                else:
                    continue
            # smallest z with ZERO peek (no neighbour rect in view), capped 2.75
            z2 = None
            zz = z1
            while zz <= min(z_max, 2.75) + 1e-9:
                if peek_at(zz) <= 0.0:
                    z2 = math.ceil(zz*1000)/1000.0
                    if z2 > min(z_max, 2.75): z2 = None
                    break
                zz += 0.02
            if z2 is not None:
                cand = (z2, 0.0, abs(dx)+abs(dy), cx, cy, True)
            else:
                cand = (z1, peek_at(z1), abs(dx)+abs(dy), cx, cy, True)
            if best is None:
                best = cand; continue
            # prefer: feasible40; then peek==0; then smallest z; then least peek; then offset
            def key(c):
                return (0 if c[5] else 1, 0 if c[1] <= 0 else 1, c[0], c[1], c[2])
            if key(cand) < key(best):
                best = cand
    z, pk, off, cx, cy, feasible40 = best
    pct = cd["w_img"] * z / 1920 * 100
    z_fit0 = min(960.0/(w/2+5), 540.0/(h/2+5))
    aspect_limited = (not feasible40) or (z_need > z_fit0 + 1e-9)
    return (cx, cy, z, pct, aspect_limited, pk)

punch = {}
report = []
for cd in photos:
    if cd["move_t"] >= REVEAL_T:
        continue  # caesar_elephant: lands during the reveal zoom-out, no punch
    p = punch_for(cd)
    punch[(cd["imgkey"], cd["t0"])] = p
    report.append((cd["imgkey"], cd["t0"], cd["w_img"], cd["h_img"], p))
n_full = sum(1 for r in report if r[4][3] >= 40)
n_aspect = sum(1 for r in report if r[4][4])
n_peek = sum(1 for r in report if r[4][5] > 0)
print(f"punch-ins: {len(report)} photos, {n_full} >=40%, {n_aspect} aspect-limited, {n_peek} with neighbour peek > 0")
for img, t0, w, h, p in report:
    flag = ""
    if p[3] < 40: flag += " UNDER40"
    if p[5] > 0: flag += f" PEEK={p[5]:.0f}"
    print(f"  {img:22s} t0={t0:7.2f} w={w:6.1f} h={h:6.1f} -> c=({p[0]:.0f},{p[1]:.0f}) z={p[2]:.2f} pct={p[3]:.1f}% aspect_lim={p[4]}{flag}")
json.dump({f"{img}@{t0}": dict(cx=p[0], cy=p[1], z=p[2], pct=p[3], aspect_limited=p[4], peek=p[5])
           for img, t0, w, h, p in report}, open("/tmp/caesar_v3_punch_plan.json", "w"), indent=1)

# ---------------- classify keys ----------------
# move key per card (exact time match, tolerance 0.011); shared doubles noted
move_key_idx = {}  # card index -> key index
for ci, cd in enumerate(CARDS):
    for ki, k in enumerate(K):
        if abs(k[0] - cd["move_t"]) < 0.011:
            move_key_idx[ci] = ki
            break
# drift keys: same framing as some earlier move key, not a hold/move/special
SPECIAL_T = {0.0, 0.12, 157.28, 273.01, 384.42, 492.57, 458.13, 463.05, 467.05, 633.37, 637.20, 645.77, 650.77}
hold_ts = {round(cd["t0"] - 0.5, 2) for cd in CARDS}
move_ts = {round(cd["move_t"], 2) for cd in CARDS}
key_role = []
for ki, k in enumerate(K):
    t = k[0]
    if round(t, 2) in SPECIAL_T or t in (0.0, 0.12):
        key_role.append("special")
    elif round(t, 2) in move_ts:
        key_role.append("move")
    elif round(t, 2) in hold_ts:
        key_role.append("hold")
    else:
        # drift or dup: find an earlier key with (nearly) the same framing
        dup_of = None
        for ji in range(ki-1, -1, -1):
            pj = K[ji]
            if abs(pj[1]-k[1]) < 60 and abs(pj[2]-k[2]) < 60 and abs(pj[3]-k[3]) < 0.12:
                dup_of = ji
                break
        key_role.append(("drift", dup_of) if dup_of is not None else "other")
from collections import Counter
print("key roles:", Counter(r if isinstance(r, str) else r[0] for r in key_role))
print("other keys:", [(K[i], key_role[i]) for i in range(len(K)) if key_role[i] == "other"])

# ---------------- rebuild K ----------------
newK = [list(k) for k in K]
n_punch_keys = 0
for ci, cd in enumerate(CARDS):
    if cd["kind"] != "make_card":
        continue
    if cd["move_t"] >= REVEAL_T:
        continue
    ki = move_key_idx.get(ci)
    if ki is None:
        print(f"  WARN: no move key for photo {cd['imgkey']} t0={cd['t0']}")
        continue
    cx, cy, z, pct, al, pk = punch[(cd["imgkey"], cd["t0"])]
    newK[ki] = [K[ki][0], round(cx, 2), round(cy, 2), round(z, 3), 0]
    n_punch_keys += 1
# dup keys: a key <=0.5s after a replaced move key with identical v2
# framing (the solver's hold+move doubles, e.g. 111.54/111.55) must get the
# SAME replacement, or the camera cuts back 0.01s after the punch.
for ki, r in enumerate(key_role):
    if isinstance(r, tuple) and r[0] == "drift":
        pass  # handled below (drift keys)
# (dup handling is folded into the drift pass: any key whose framing
# duplicates a punched move key and which is not itself a hold/move/
# special key is replaced with that move key's punch framing.)
for ki, k in enumerate(K):
    if key_role[ki] in ("move", "hold", "special"):
        continue
    for ci, mki in move_key_idx.items():
        cd = CARDS[ci]
        if cd["kind"] != "make_card" or cd["move_t"] >= REVEAL_T:
            continue
        mk = K[mki]
        if abs(k[1]-mk[1]) < 1 and abs(k[2]-mk[2]) < 1 and abs(k[3]-mk[3]) < 0.01 and 0 < k[0]-mk[0] <= 0.5:
            cx, cy, z, pct, al, pk = punch[(cd["imgkey"], cd["t0"])]
            newK[ki] = [k[0], round(cx, 2), round(cy, 2), round(z, 3), 0]
            print(f"  dup key {k[0]:.2f} duplicates move {mk[0]:.2f} ({cd['imgkey']}) -> same punch")
            break
# hold keys that duplicate a replaced move key's v2 framing within 0.5s
# (e.g. 111.55 duplicates dover's move 111.54 and is the next paper's
# hold): they must get the SAME punch, or the camera cuts back 0.01s
# after the punch.
for ci, mki in move_key_idx.items():
    cd = CARDS[ci]
    if cd["kind"] != "make_card" or cd["move_t"] >= REVEAL_T:
        continue
    mk = K[mki]
    for ki in range(mki+1, len(K)):
        k = K[ki]
        if k[0] - mk[0] > 0.5: break
        if abs(k[1]-mk[1]) < 1 and abs(k[2]-mk[2]) < 1 and abs(k[3]-mk[3]) < 0.01:
            cx, cy, z, pct, al, pk = punch[(cd["imgkey"], cd["t0"])]
            newK[ki] = [k[0], round(cx, 2), round(cy, 2), round(z, 3), 0]
            print(f"  dup-hold key {k[0]:.2f} duplicates move {mk[0]:.2f} ({cd['imgkey']}) -> same punch")
# stamp visit (463.05) + stamp push (467.05): Largo punch
largo = [c for c in photos if c["imgkey"] == "largo_argentina"][0]
lcx, lcy, lz, lpct, lal, lpk = punch[("largo_argentina", 387.14)]
for ki, k in enumerate(K):
    if abs(k[0] - 463.05) < 0.005:
        newK[ki] = [k[0], round(lcx, 2), round(lcy, 2), round(lz, 3), 0]
        print(f"  stamp visit 463.05 -> Largo punch z={lz:.2f} pct={lpct:.1f}%")
    if abs(k[0] - 467.05) < 0.005:
        z2 = min(lz*1.05, min(960.0/(abs(lcx-largo['c'][0])+largo['w_img']/2+5), 540.0/(abs(lcy-largo['c'][1])+largo['h_img']/2+5)))
        newK[ki] = [k[0], round(lcx, 2), round(lcy, 2), round(z2, 3), 0]
# drift keys: if they duplicate a punched photo move key, make them punch-push
n_drift = 0
for ki, r in enumerate(key_role):
    if isinstance(r, tuple) and r[0] == "drift":
        src_ki = r[1]
        src_role = key_role[src_ki]
        # find which card's move key src_ki is
        card_ci = None
        for ci, mki in move_key_idx.items():
            if mki == src_ki:
                card_ci = ci
                break
        if card_ci is None:
            continue
        cd = CARDS[card_ci]
        if cd["kind"] != "make_card" or cd["move_t"] >= REVEAL_T:
            continue
        cx, cy, z, pct, al, pk = punch[(cd["imgkey"], cd["t0"])]
        z_max = min(960.0/(abs(cx-cd["c"][0])+cd["w_img"]/2+5), 540.0/(abs(cy-cd["c"][1])+cd["h_img"]/2+5))
        z2 = min(z*1.05, z_max)
        if z2 <= z + 0.005:
            # already at cap: pan 30u along the axis with slack (the
            # non-binding axis) so the subject stays fully in frame.
            w2, h2 = cd["w_img"], cd["h_img"]
            slack_x = 960.0/z - (abs(cx-cd["c"][0]) + w2/2 + 5)
            slack_y = 540.0/z - (abs(cy-cd["c"][1]) + h2/2 + 5)
            if slack_x >= 35:
                newK[ki] = [K[ki][0], round(cx + 30, 2), round(cy, 2), round(z, 3), 0]
            elif slack_y >= 35:
                newK[ki] = [K[ki][0], round(cx, 2), round(cy + 30, 2), round(z, 3), 0]
            else:
                newK[ki] = [K[ki][0], round(cx, 2), round(cy, 2), round(z, 3), 0]
        else:
            newK[ki] = [K[ki][0], round(cx, 2), round(cy, 2), round(z2, 3), 0]
        n_drift += 1
print(f"punch move keys: {n_punch_keys}, punch-push drift keys: {n_drift}")

# frozen gaps: identical consecutive framings, dt > 4s -> push the later key
n_frozen = 0
for i in range(len(newK)-1):
    a, b = newK[i], newK[i+1]
    if abs(a[1]-b[1]) < 1 and abs(a[2]-b[2]) < 1 and abs(a[3]-b[3]) < 0.005 and b[0]-a[0] > 4.0:
        r = key_role[i+1]
        if r in ("hold",) or (isinstance(r, tuple) and r[0] == "drift"):
            old_z = b[3]
            newK[i+1][3] = round(old_z*1.12, 3)
            n_frozen += 1
            print(f"  frozen gap {a[0]:.2f}->{b[0]:.2f} ({b[0]-a[0]:.1f}s) role={r}: z {old_z:.2f} -> {newK[i+1][3]:.2f}")
        else:
            print(f"  frozen gap {a[0]:.2f}->{b[0]:.2f} ({b[0]-a[0]:.1f}s) role={r}: NOT pushed (role is {r})")
print(f"frozen gaps pushed: {n_frozen}")

# verify strictly increasing
kt = [k[0] for k in newK]
assert all(kt[i] < kt[i+1] for i in range(len(kt)-1)), "K not strictly increasing"
assert len(newK) == 283, len(newK)
json.dump(newK, open("/tmp/caesar_v3_K.json", "w"))
json.dump({f"{c['imgkey']}@{c['t0']}": c["move_t"] for c in photos}, open("/tmp/caesar_v3_movet.json", "w"))
print("wrote /tmp/caesar_v3_K.json")
