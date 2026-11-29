#!/usr/bin/env python3
"""Caesar v3 camera fix-up (round 2) — fixes the 5 audit failures of round 1.

Round-1 defects and their fixes:
1. Punch search used the CENTRE-OUT test (any other card centre in view
   fails the candidate) — stricter than the audit's check 34, which only
   fails when a centre-in-view card's RECT is cut. Cleopatra/uffizi got
   shrunk to 26.8%/23.7% and failed check 36. FIX: candidate validity is
   now exactly the audit's check 34 (+ check 32's >=85% cut and photo-area
   rules), with an 8u safety margin.
2. Punch search used rendered-card dims (int-truncated, up to 0.5u smaller
   than the audit's exact w*ih/iw) and margin 5 — aspect-limited punches
   failed check 34 by a hair. FIX: exact audit dims (exec the audit's own
   parse section), margin 8 in the search, z floored for aspect-limited.
3. Drift keys got a punch-push (z*1.05 / 30u pan) that peaks and returns —
   5s windows straddling the peak see no net change (check 38, 10 frozen
   pairs). FIX: post-punch runs get a PROGRESSIVE push (z x1.07^j or a
   pan along the slack axis), monotone from the punch, each key validated
   against checks 32+34.
4. Frozen-gap pushes (z*1.12) cut alesia at 32.89 and broke check 32 at
   496.84. FIX: frozen-gap candidates (zoom-out 0.90, zoom-in 1.05, pan
   40u) are validated against checks 32+34 at that key before use.
5. 'BORN 100 BC' tag fails check 35 by a hair (solver used truncated
   rects). Handled after the camera is final: re-solve tags, then nudge
   any still-failing tag offset by 25u and re-audit.

Rebuilds K from the V2 K (clean rebuild, no compounding), writes
/tmp/caesar_v3_K.json + /tmp/caesar_v3_punch_plan.json.
"""
import ast, json, math, os

V2 = os.path.expanduser("~/workspace/github-render/doc-render/projects/julius-doc-v2")
V3 = os.path.dirname(os.path.abspath(__file__))
W, H, DUR, REVEAL_T = 1920, 1080, 650.77, 633.37
M = 8  # safety margin (u) in the punch search; the audit uses 5

# ---- audit-exact geometry: exec the audit's parse section ----
os.chdir(V3)
audit_src = open("audit_julius_v3.py").read()
cut = audit_src.index("# ================= 1. assets")
ns = {"__file__": os.path.join(V3, "audit_julius_v3.py")}
exec(compile(audit_src[:cut], "audit_parse", "exec"), ns)
cards = ns["cards"]
cam, to_screen = ns["cam"], ns["to_screen"]
K_AUDIT = ns["K"]
# move_t per the audit's rule (t0 + 1 + group index within the t0 group)
_by_t0 = {}
for cd in cards:
    _by_t0.setdefault(cd["t0"], []).append(cd)
for cd in cards:
    cd["move_t"] = cd["t0"] + 1.0 + 1.0 * _by_t0[cd["t0"]].index(cd)
photos = [c for c in cards if c["kind"] == "make_card"]
papers = [c for c in cards if c["kind"] == "make_paper"]

# ---- V2 K ----
v2tree = ast.parse(open(os.path.join(V2, "board_engine.py")).read())
K2 = [list(k) for k in ast.literal_eval(
    next(n for n in v2tree.body if isinstance(n, ast.Assign)
         and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "K").value)]
TAGS_V2 = ast.literal_eval(
    next(n for n in v2tree.body if isinstance(n, ast.Assign)
         and isinstance(n.targets[0], ast.Name) and n.targets[0].id == "TAGS").value)

def view_rect(cx, cy, z):
    return (cx - 960 / z, cy - 540 / z, cx + 960 / z, cy + 540 / z)

def rect_test(o):
    """Rect the audit tests for a card: photo full rect, paper TEXT rect."""
    x0, y0, x1, y1 = o["rect"]
    if o["kind"] != "make_card":
        x0, y0, x1, y1 = x0 + 36, y0 + 40, x1 - 36, y1 - 40
    return (x0, y0, x1, y1)

def key_problems(cx, cy, z, t, margin=5):
    """Audit-exact checks 32+34 at a single key framing (axis-aligned view).
    Returns a list of problem strings (empty = the framing passes)."""
    vr = view_rect(cx, cy, z)
    probs = []
    landed = [c for c in cards if c["t0"] <= t]
    if not landed:
        return probs
    for c in landed:  # check 34: centre in view -> rect fully in view
        ox, oy = c["c"]
        if not (vr[0] <= ox <= vr[2] and vr[1] <= oy <= vr[3]):
            continue
        x0, y0, x1, y1 = rect_test(c)
        if not (vr[0] + margin <= x0 and x1 <= vr[2] - margin
                and vr[1] + margin <= y0 and y1 <= vr[3] - margin):
            probs.append("34:" + str(c.get("img", "paper")))
    for c in landed:  # check 32: >=85% in view must be fully in view
        if c["kind"] != "make_card":
            continue
        x0, y0, x1, y1 = c["rect"]
        ix0, iy0 = max(x0, vr[0]), max(y0, vr[1])
        ix1, iy1 = min(x1, vr[2]), min(y1, vr[3])
        if ix1 <= ix0 or iy1 <= iy0:
            continue
        area = (ix1 - ix0) * (iy1 - iy0)
        full = (x1 - x0) * (y1 - y0)
        if area >= 0.85 * full and not (vr[0] <= x0 and x1 <= vr[2]
                                        and vr[1] <= y0 and y1 <= vr[3]):
            probs.append("32cut:" + str(c.get("img")))
    nearest = min(landed, key=lambda c: (c["c"][0] - cx) ** 2 + (c["c"][1] - cy) ** 2)
    if nearest["kind"] == "make_card":  # check 32: photo area >= paper area
        pa = pp = 0.0
        for c in landed:
            x0, y0, x1, y1 = c["rect"]
            ix0, iy0 = max(x0, vr[0]), max(y0, vr[1])
            ix1, iy1 = min(x1, vr[2]), min(y1, vr[3])
            if ix1 <= ix0 or iy1 <= iy0:
                continue
            if c["kind"] == "make_card":
                pa += (ix1 - ix0) * (iy1 - iy0)
            else:
                pp += (ix1 - ix0) * (iy1 - iy0)
        if pa < pp:
            probs.append(f"32area:{pa:.0f}<{pp:.0f}")
    return probs

def peek_area(cx, cy, z, t, subject):
    vr = view_rect(cx, cy, z)
    tot = 0.0
    for o in cards:
        if o is subject or o["t0"] > t:
            continue
        x0, y0, x1, y1 = rect_test(o)
        ix0, iy0 = max(x0, vr[0]), max(y0, vr[1])
        ix1, iy1 = min(x1, vr[2]), min(y1, vr[3])
        if ix1 > ix0 and iy1 > iy0:
            tot += (ix1 - ix0) * (iy1 - iy0)
    return tot

# ---------------- punch framing search (audit-exact validity) ----------------
DXS = [0, -120, 120, -240, 240, -360, 360, -480, 480]
DYS = [0, -60, -120, 60, 120, -240, 240]

def punch_for(cd):
    cx0, cy0 = cd["c"]
    w, h = cd["w"], cd["h"]
    z_need = 768.0 / w
    # Only the SUBJECT's own tag anchor(s) must stay on screen at the
    # punch: other tags' anchors are solved at their own move times (their
    # bars may legitimately go off frame when the camera has whipped to
    # this photo). Round 1 tested every anchor within 400u and shrank
    # cleopatra/uffizi below the check-36 threshold.
    anchors = [_a for _a, _t, _t0, _o in TAGS_V2 if abs(_t0 - cd["t0"]) < 0.01]
    def anchors_in(cx, cy, z):
        for (_ax, _ay) in anchors:
            _sx = (_ax - cx) * z + 960
            _sy = (_ay - cy) * z + 540
            if not (30 <= _sx <= 1890 and 30 <= _sy <= 1050):
                return False
        return True
    best40 = None   # (z, peek, off, cx, cy)
    best_al = None  # (-z, peek, off, cx, cy)
    for dx in DXS:
        for dy in DYS:
            cx, cy = cx0 + dx, cy0 + dy
            z_max = min(960.0 / (abs(dx) + w / 2 + M),
                        540.0 / (abs(dy) + h / 2 + M))
            if z_max < 0.8:
                continue
            if z_need > z_max:
                # aspect-limited: largest z keeping the subject fully in frame
                z = math.floor(z_max * 1000) / 1000.0
                if not key_problems(cx, cy, z, cd["move_t"], margin=M):
                    # (anchors_in deliberately NOT a gate: the tag solver
                    # places the bar from the anchor with offsets up to
                    # +-1200/+-560, and the audit verifies it at every
                    # sample. Gating on the anchor shrank cleopatra and
                    # uffizi below the check-36 threshold.)
                    cand = (-z, peek_area(cx, cy, z, cd["move_t"], cd),
                            abs(dx) + abs(dy), cx, cy)
                    if best_al is None or cand < best_al:
                        best_al = cand
                continue
            # smallest valid z >= z_need (scan 0.02 steps, cap 2.75)
            zz = max(z_need, 0.8)
            while zz <= min(z_max, 2.75) + 1e-9:
                zc = math.ceil(zz * 1000) / 1000.0
                zf = math.floor(zz * 1000) / 1000.0
                z = None
                if zc <= min(z_max, 2.75) and zc >= z_need \
                        and not key_problems(cx, cy, zc, cd["move_t"], margin=M):
                    z = zc
                elif zf >= z_need \
                        and not key_problems(cx, cy, zf, cd["move_t"], margin=M):
                    z = zf
                if z is not None:
                    cand = (z, peek_area(cx, cy, z, cd["move_t"], cd),
                            abs(dx) + abs(dy), cx, cy)
                    if best40 is None or cand < best40:
                        best40 = cand
                    break
                zz += 0.02
    if best40 is not None:
        z, pk, off, cx, cy = best40
        return (cx, cy, z, w * z / 1920 * 100, False, pk)
    if best_al is not None:
        nz, pk, off, cx, cy = best_al
        z = -nz
        return (cx, cy, z, w * z / 1920 * 100, True, pk)
    return None

punch = {}
report = []
for cd in photos:
    if cd["move_t"] >= REVEAL_T:
        continue
    p = punch_for(cd)
    if p is None:
        print(f"  NO PUNCH for {cd['img']} t0={cd['t0']:.2f} (no valid framing!)")
        continue
    punch[(cd["img"], cd["t0"])] = p
    report.append((cd["img"], cd["t0"], cd["w"], cd["h"], p))
n_full = sum(1 for r in report if r[4][3] >= 40)
n_aspect = sum(1 for r in report if r[4][4])
n_peek = sum(1 for r in report if r[4][5] > 0)
print(f"punch-ins: {len(report)} photos, {n_full} >=40%, {n_aspect} aspect-limited, {n_peek} with neighbour peek > 0")
for img, t0, w, h, p in report:
    flag = ""
    if p[3] < 40 and not p[4]:
        flag += " UNDER40!"
    if p[5] > 0:
        flag += f" PEEK={p[5]:.0f}"
    print(f"  {img:22s} t0={t0:7.2f} w={w:6.1f} h={h:6.1f} -> c=({p[0]:.0f},{p[1]:.0f}) z={p[2]:.2f} pct={p[3]:.1f}% aspect_lim={p[4]}{flag}")
json.dump({f"{img}@{t0}": dict(cx=p[0], cy=p[1], z=p[2], pct=p[3],
                               aspect_limited=p[4], peek=p[5])
           for img, t0, w, h, p in report},
          open("/tmp/caesar_v3_punch_plan.json", "w"), indent=1)

# ---------------- classify keys (against the V2 K) ----------------
move_key_idx = {}
for ci, cd in enumerate(cards):
    for ki, k in enumerate(K2):
        if abs(k[0] - cd["move_t"]) < 0.011:
            move_key_idx[ci] = ki
            break
SPECIAL_T = {0.0, 0.12, 157.28, 273.01, 384.42, 492.57, 458.13, 463.05,
             467.05, 633.37, 637.20, 645.77, 650.77}
hold_ts = {round(cd["t0"] - 0.5, 2) for cd in cards}
move_ts = {round(cd["move_t"], 2) for cd in cards}
key_role = []
for ki, k in enumerate(K2):
    t = k[0]
    if round(t, 2) in SPECIAL_T or t in (0.0, 0.12):
        key_role.append("special")
    elif round(t, 2) in move_ts:
        key_role.append("move")
    elif round(t, 2) in hold_ts:
        key_role.append("hold")
    else:
        dup_of = None
        for ji in range(ki - 1, -1, -1):
            pj = K2[ji]
            if abs(pj[1] - k[1]) < 60 and abs(pj[2] - k[2]) < 60 and abs(pj[3] - k[3]) < 0.12:
                dup_of = ji
                break
        key_role.append(("drift", dup_of) if dup_of is not None else "other")

# ---------------- rebuild K from V2 ----------------
newK = [list(k) for k in K2]
n_punch_keys = 0
for ci, cd in enumerate(cards):
    if cd["kind"] != "make_card" or cd["move_t"] >= REVEAL_T:
        continue
    ki = move_key_idx.get(ci)
    if ki is None:
        print(f"  WARN: no move key for photo {cd['img']} t0={cd['t0']}")
        continue
    cx, cy, z, pct, al, pk = punch[(cd["img"], cd["t0"])]
    newK[ki] = [K2[ki][0], round(cx, 2), round(cy, 2), round(z, 3), 0]
    n_punch_keys += 1
# dup keys (<=0.5s after a move key, identical v2 framing) get the exact punch
for ki, k in enumerate(K2):
    if key_role[ki] in ("move", "hold", "special"):
        continue
    for ci, mki in move_key_idx.items():
        cd = cards[ci]
        if cd["kind"] != "make_card" or cd["move_t"] >= REVEAL_T:
            continue
        mk = K2[mki]
        if abs(k[1] - mk[1]) < 1 and abs(k[2] - mk[2]) < 1 and abs(k[3] - mk[3]) < 0.01 \
                and 0 < k[0] - mk[0] <= 0.5:
            cx, cy, z, pct, al, pk = punch[(cd["img"], cd["t0"])]
            newK[ki] = [k[0], round(cx, 2), round(cy, 2), round(z, 3), 0]
            print(f"  dup key {k[0]:.2f} duplicates move {mk[0]:.2f} ({cd['img']}) -> same punch")
            break
# dup-hold keys (hold role, <=0.5s after a move key, identical v2 framing)
for ci, mki in move_key_idx.items():
    cd = cards[ci]
    if cd["kind"] != "make_card" or cd["move_t"] >= REVEAL_T:
        continue
    mk = K2[mki]
    for ki in range(mki + 1, len(K2)):
        k = K2[ki]
        if k[0] - mk[0] > 0.5:
            break
        if abs(k[1] - mk[1]) < 1 and abs(k[2] - mk[2]) < 1 and abs(k[3] - mk[3]) < 0.01:
            cx, cy, z, pct, al, pk = punch[(cd["img"], cd["t0"])]
            newK[ki] = [k[0], round(cx, 2), round(cy, 2), round(z, 3), 0]
            print(f"  dup-hold key {k[0]:.2f} duplicates move {mk[0]:.2f} ({cd['img']}) -> same punch")
# stamp visit (463.05) + stamp push (467.05): Largo punch
largo = [c for c in photos if c["img"] == "largo_argentina"][0]
lcx, lcy, lz, lpct, lal, lpk = punch[("largo_argentina", 387.14)]
lz_max = min(960.0 / (abs(lcx - largo["c"][0]) + largo["w"] / 2 + M),
             540.0 / (abs(lcy - largo["c"][1]) + largo["h"] / 2 + M))
for ki, k in enumerate(K2):
    if abs(k[0] - 463.05) < 0.005:
        newK[ki] = [k[0], round(lcx, 2), round(lcy, 2), round(lz, 3), 0]
        print(f"  stamp visit 463.05 -> Largo punch z={lz:.2f} pct={lpct:.1f}%")
    if abs(k[0] - 467.05) < 0.005:
        z2 = min(lz * 1.05, lz_max)
        newK[ki] = [k[0], round(lcx, 2), round(lcy, 2), round(z2, 3), 0]

# ---------------- progressive run pushes ----------------
# After a punch move key, the following keys that keep ~the punch framing
# (v2 centre within 80u, v2 z within 12%) form a run. Each run key j gets
# a monotone push from the punch (zoom x1.07^j capped at the subject's
# z_max, else a pan j*40u along the max-slack axis toward the next photo),
# validated against checks 32+34 at that key. Dup keys (<=0.5s after the
# move) keep the exact punch framing — a push 0.01s after the punch would
# be a visible cut.
photo_move_kis = {move_key_idx[ci] for ci, cd in enumerate(cards)
                  if cd["kind"] == "make_card" and cd["move_t"] < REVEAL_T}
def next_move_centre(mki):
    for kj in range(mki + 1, len(K2)):
        if key_role[kj] == "move":
            return (K2[kj][1], K2[kj][2])
    return None
n_run = n_run_unpushed = 0
run_report = []
for ci, mki in move_key_idx.items():
    cd = cards[ci]
    if cd["kind"] != "make_card" or cd["move_t"] >= REVEAL_T:
        continue
    cx, cy, z, pct, al, pk = punch[(cd["img"], cd["t0"])]
    z_max = min(960.0 / (abs(cx - cd["c"][0]) + cd["w"] / 2 + M),
                540.0 / (abs(cy - cd["c"][1]) + cd["h"] / 2 + M))
    nmc = next_move_centre(mki)
    j = 0
    for ki in range(mki + 1, len(K2)):
        k = K2[ki]
        if key_role[ki] == "special":
            break
        # another photo's move key starts its own punch -- never push it
        if ki in photo_move_kis:
            break
        if not (abs(k[1] - cx) < 80 and abs(k[2] - cy) < 80
                and abs(k[3] - z) < 0.12 * z):
            break
        if k[0] - K2[mki][0] <= 0.5 and abs(k[1] - K2[mki][1]) < 1 \
                and abs(k[2] - K2[mki][2]) < 1 and abs(k[3] - K2[mki][3]) < 0.01:
            continue  # dup key: exact punch framing (already set)
        j += 1
        # slack axes at the punch framing
        slack_x = 960.0 / z - (abs(cx - cd["c"][0]) + cd["w"] / 2 + M)
        slack_y = 540.0 / z - (abs(cy - cd["c"][1]) + cd["h"] / 2 + M)
        # pan direction: toward the next move key's centre (or +x fallback)
        if nmc is not None:
            dxn, dyn = nmc[0] - cx, nmc[1] - cy
        else:
            dxn, dyn = 1.0, 0.0
        cands = []
        z1 = min(z * (1.07 ** j), z_max)
        if z1 > z + 0.005:
            cands.append((cx, cy, round(z1, 3)))
        if slack_x >= slack_y and slack_x >= 40 * j:
            cands.append((round(cx + (40 * j if dxn >= 0 else -40 * j), 2), cy, round(z, 3)))
        if slack_y > slack_x and slack_y >= 40 * j:
            cands.append((cx, round(cy + (40 * j if dyn >= 0 else -40 * j), 2), round(z, 3)))
        z3 = min(z * (1.03 ** j), z_max)
        if slack_x >= slack_y and slack_x >= 20 * j and z3 > z + 0.005:
            cands.append((round(cx + (20 * j if dxn >= 0 else -20 * j), 2), cy, round(z3, 3)))
        elif slack_y > slack_x and slack_y >= 20 * j and z3 > z + 0.005:
            cands.append((cx, round(cy + (20 * j if dyn >= 0 else -20 * j), 2), round(z3, 3)))
        placed = False
        for (pcx, pcy, pz) in cands:
            if not key_problems(pcx, pcy, pz, k[0], margin=5):
                newK[ki] = [k[0], pcx, pcy, pz, 0]
                placed = True
                n_run += 1
                break
        if not placed:
            n_run_unpushed += 1
            run_report.append((cd["img"], k[0], j, "no valid push (left at punch framing)"))
            newK[ki] = [k[0], round(cx, 2), round(cy, 2), round(z, 3), 0]
print(f"run pushes: {n_run} keys pushed, {n_run_unpushed} left at punch framing")
for r in run_report:
    print(f"  run unpushed: {r}")

# ---------------- frozen gaps (validated candidates) ----------------
n_frozen = 0
for i in range(len(newK) - 1):
    a, b = newK[i], newK[i + 1]
    if b[0] >= REVEAL_T:
        continue
    if abs(a[1] - b[1]) < 1 and abs(a[2] - b[2]) < 1 and abs(a[3] - b[3]) < 0.005 \
            and b[0] - a[0] > 4.0:
        r = key_role[i + 1]
        if r in ("hold",) or (isinstance(r, tuple) and r[0] == "drift"):
            t = b[0]
            cands = [(b[1], b[2], round(b[3] * 0.85, 3)),
                     (b[1], b[2], round(b[3] * 0.90, 3)),
                     (b[1], b[2], round(b[3] * 1.05, 3))]
            nxt = newK[i + 2] if i + 2 < len(newK) else None
            if nxt is not None:
                dxn = 40 if nxt[1] >= b[1] else -40
                dyn = 40 if nxt[2] >= b[2] else -40
                cands.append((round(b[1] + dxn, 2), b[2], b[3]))
                cands.append((b[1], round(b[2] + dyn, 2), b[3]))
            placed = False
            for (pcx, pcy, pz) in cands:
                if not key_problems(pcx, pcy, pz, t, margin=5):
                    newK[i + 1] = [t, pcx, pcy, pz, b[4]]
                    n_frozen += 1
                    print(f"  frozen gap {a[0]:.2f}->{t:.2f}: -> ({pcx:.0f},{pcy:.0f},z={pz:.2f})")
                    placed = True
                    break
            if not placed:
                print(f"  frozen gap {a[0]:.2f}->{t:.2f}: NO valid push candidate!")
        else:
            print(f"  frozen gap {a[0]:.2f}->{b[0]:.2f}: NOT pushed (role {r})")
print(f"frozen gaps pushed: {n_frozen}")


# ---------------- check-38 repair loop ----------------
# For any 5s pair still frozen, push the first non-special, non-punch key
# after the window's end (the key cam(t+5) is gliding toward) by a
# validated amount; re-check after each repair. This fixes pairs whose
# endpoints are two nearly-identical cluster keys bracketing a punch
# (e.g. 555.27/560.27 around philippi's punch) without touching any
# card's move framing more than a 7% push / 40u pan.
ns["K"] = newK
_events38 = sorted(set([cd["t0"] for cd in cards] + [tg[2] for tg in ns["TAGS"]] +
                       [t0 for _, _, t0, _, _ in ns["LINES"]] + [e[3] for e in ns["ELLS"]] +
                       [u[2] for u in ns["UNDERLINES"]] + [x[3] for x in ns["XMARKS"]] +
                       [st["t0"] for st in ns["stamps"]] + [c[0] for c in ns["CHAPTER_CARDS"]] +
                       [t0 for _, t0 in ns["YEAR_CARDS"]]))
def _frozen_pairs(Kcur):
    ns["K"] = Kcur
    _bad = []
    _t = 0.0
    while _t + 5.0 <= 632.0:
        _c1, _c2 = ns["cam"](_t), ns["cam"](_t + 5.0)
        _moved = (math.dist((_c1[0], _c1[1]), (_c2[0], _c2[1])) > 30
                  or abs(math.log(_c2[2] / _c1[2])) > 0.03)
        _i = _bisect.bisect_right(_events38, _t)
        _ev = _i < len(_events38) and _events38[_i] <= _t + 5.0
        if not (_moved or _ev):
            _bad.append(round(_t, 1))
        _t += 1.0
    return _bad
import bisect as _bisect
_n_repair = 0
for _it in range(12):
    _bad = _frozen_pairs(newK)
    if not _bad:
        break
    _t = _bad[0]
    # first key after t+5 that is pushable (not special, not a photo punch)
    _ki = None
    for _j, _k in enumerate(newK):
        if _k[0] > _t + 5.0 and key_role[_j] != "special" and _j not in photo_move_kis:
            _ki = _j
            break
    if _ki is None:
        print(f"  repair: pair {_t} has no pushable key after it")
        break
    _k = newK[_ki]
    _nxt = newK[_ki + 1] if _ki + 1 < len(newK) else None
    _cands = [(_k[1], _k[2], round(_k[3] * 1.07, 3)),
              (_k[1], _k[2], round(_k[3] * 0.93, 3)),
              (_k[1], _k[2], round(_k[3] * 1.03, 3))]
    if _nxt is not None:
        _cands.append((round(_k[1] + (40 if _nxt[1] >= _k[1] else -40), 2), _k[2], _k[3]))
        _cands.append((_k[1], round(_k[2] + (40 if _nxt[2] >= _k[2] else -40), 2), _k[3]))
    _placed = False
    for (_pcx, _pcy, _pz) in _cands:
        if key_problems(_pcx, _pcy, _pz, _k[0], margin=5):
            continue
        _trial = [list(x) for x in newK]
        _trial[_ki] = [_k[0], _pcx, _pcy, _pz, _k[4]]
        _bad2 = _frozen_pairs(_trial)
        if _t not in _bad2 and len(_bad2) <= len(_bad):
            newK = _trial
            _n_repair += 1
            print(f"  repair: pair {_t}: key {_k[0]:.2f} -> ({_pcx:.0f},{_pcy:.0f},z={_pz:.2f}); frozen now {len(_bad2)}")
            _placed = True
            break
    if not _placed:
        print(f"  repair: pair {_t}: no candidate fixes it (key {_k[0]:.2f})")
        break
print(f"check-38 repairs: {_n_repair}")

# ---------------- validate the final K (audit-exact) ----------------
ns["K"] = newK
cam2 = ns["cam"]
# check 36: punch coverage at move keys
_n40 = _nal = 0
_bad36 = []
for cd in photos:
    if cd["move_t"] >= REVEAL_T:
        continue
    C = cam2(cd["move_t"])
    x0, y0, x1, y1 = cd["rect"]
    pts = [to_screen((px, py), C) for px, py in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    sw = max(p[0] for p in pts) - min(p[0] for p in pts)
    sh = max(p[1] for p in pts) - min(p[1] for p in pts)
    if sw >= 768:
        _n40 += 1
    elif sh >= 0.95 * H:
        _nal += 1
    else:
        _bad36.append((cd["img"], cd["t0"], round(sw), round(sh)))
print(f"check 36: {_n40} >=40%, {_nal} aspect-limited, {_bad36 if _bad36 else '0 failures'}")
# checks 32+34 over all keys
_bad_keys = []
for k in newK:
    t = k[0]
    if t >= REVEAL_T:
        continue
    probs = key_problems(k[1], k[2], k[3], t, margin=5)
    if probs:
        _bad_keys.append((round(t, 2), probs[:3]))
print(f"checks 32+34: {len(_bad_keys)} failing keys: {_bad_keys[:15]}")
# check 38: motion
_events38 = sorted(set([cd["t0"] for cd in cards] + [tg[2] for tg in ns["TAGS"]] +
                       [t0 for _, _, t0, _, _ in ns["LINES"]] + [e[3] for e in ns["ELLS"]] +
                       [u[2] for u in ns["UNDERLINES"]] + [x[3] for x in ns["XMARKS"]] +
                       [st["t0"] for st in ns["stamps"]] + [c[0] for c in ns["CHAPTER_CARDS"]] +
                       [t0 for _, t0 in ns["YEAR_CARDS"]]))
_motion_bad = []
_t = 0.0
while _t + 5.0 <= 632.0:
    _c1, _c2 = cam2(_t), cam2(_t + 5.0)
    _moved = (math.dist((_c1[0], _c1[1]), (_c2[0], _c2[1])) > 30
              or abs(math.log(_c2[2] / _c1[2])) > 0.03)
    _i = _bisect.bisect_right(_events38, _t)
    _ev = _i < len(_events38) and _events38[_i] <= _t + 5.0
    if not (_moved or _ev):
        _motion_bad.append(round(_t, 1))
    _t += 1.0
print(f"check 38: frozen 5s pairs: {_motion_bad if _motion_bad else 'none'}")

json.dump(newK, open("/tmp/caesar_v3_K.json", "w"))
print("wrote /tmp/caesar_v3_K.json + /tmp/caesar_v3_punch_plan.json")
print(f"punch move keys: {n_punch_keys}")
