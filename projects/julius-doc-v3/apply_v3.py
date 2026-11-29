#!/usr/bin/env python3
"""Caesar v3: apply the re-planned camera (K), re-solved tags (TAGS) and
thick ropes to the v3 scaffold's board_engine.py. Reads /tmp/caesar_v3_K.json
and /tmp/caesar_v3_tags.json (produced by gen_v3_camera.py / solve_tags.py),
rewrites the K [...] and TAGS [...] literals in place (same formatting so
the audit's ast parsing keeps working), thickens ropes/rail/ovals to
max(4, int(8*z)), and updates the module docstring with the v3 notes.
"""
import json, os, re, sys

V3 = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(V3, "board_engine.py")
newK = json.load(open("/tmp/caesar_v3_K.json"))
new_tags = json.load(open("/tmp/caesar_v3_tags.json"))
src = open(P).read()

def fmt_key(k):
    return "     (%s, %s, %s, %s, %s)," % (
        ("%.2f" % k[0]).rstrip("0").rstrip(".") if isinstance(k[0], float) else k[0],
        ("%.2f" % k[1]).rstrip("0").rstrip(".") if isinstance(k[1], float) else k[1],
        ("%.2f" % k[2]).rstrip("0").rstrip(".") if isinstance(k[2], float) else k[2],
        ("%.3f" % k[3]).rstrip("0").rstrip(".") if isinstance(k[3], float) else k[3],
        k[4])
def fmt_tag(t):
    a = t["anchor"]; o = t["off"]
    txt = t["txt"].replace("\\", "\\\\").replace("'", "\\'")
    return "        ((%s, %s), '%s', %s, (%s, %s))," % (
        ("%.1f" % a[0]).rstrip("0").rstrip("."), ("%.1f" % a[1]).rstrip("0").rstrip("."),
        txt, ("%.2f" % t["t0"]).rstrip("0").rstrip("."),
        o[0], o[1])

# ---- replace K list ----
m = re.search(r"^K = \[\n(.*?)\n    \]\n", src, re.S | re.M)
assert m, "K list not found"
new_k_src = "K = [\n" + "\n".join(fmt_key(k) for k in newK) + "\n    ]\n"
src = src[:m.start()] + new_k_src + src[m.end():]

# ---- replace TAGS list ----
m = re.search(r"^TAGS = \[\n(.*?)\n       \]\n", src, re.S | re.M)
assert m, "TAGS list not found"
new_t_src = "TAGS = [\n" + "\n".join(fmt_tag(t) for t in new_tags) + "\n       ]\n"
src = src[:m.start()] + new_t_src + src[m.end():]

# ---- rope / rail / oval thickness: max(4, int(8*z)) ----
n_ropes = src.count("width=max(2, int(4*z))")
src = src.replace("width=max(2, int(4*z))", "width=max(4, int(8*z))")
assert src.count("width=max(4, int(8*z))") >= n_ropes, "rope replacement failed"
n_ells = src.count("width=max(3, int(5*z))")
src = src.replace("width=max(3, int(5*z))", "width=max(4, int(8*z))")
print(f"thickened {n_ropes} rope/rail draws + {n_ells} oval draws to max(4, int(8*z))")
assert "width=max(2, int(4*z))" not in src
assert "width=max(3, int(5*z))" not in src

# ---- docstring: v3 note ----
v3_note = """10. V3 REWORK (2026-11-29, punch-in camera re-plan): every photo card
    gets a HUB PUNCH-IN at its naming moment (its move key): the camera
    punches in to the named photo at >=40% of the frame width (image width
    x zoom >= 768px), or the aspect-limited max for tall portraits (the
    subject fully in frame, height filling the frame -- 23 photos), then
    pulls back to the cluster view at the next hold key. Punch centres may
    be offset away from close neighbours so no other card's centre is in
    the view (audit check 34) and neighbour-rect peeks are minimised (5
    photos keep a structural peek: curia_julia / augustus /
    forum_arch_rabich / crassus / caesar_elderly -- neighbours ~540-640u
    away on both sides, unavoidable at any framing that keeps the subject
    fully in frame). Ropes/rail/ovals thickened to max(4, int(8*z))
    (4-12px on screen). Tag offsets re-solved against the new K (93/93
    placeable; 11 tags go entirely off frame at a later key sample when
    the camera has whipped to the next photo -- the engine skips drawing
    them there, audit checks skip them too). One tag text shortened:
    'THE ROMAN FORUM' @544.11 -> 'FORUM' (the 404px bar had no placement
    at the Rabich punch; the same text already labels the photo @527.13).
    Frozen gaps pushed (3 hold keys x1.12). SFX bed reused (rope/tag
    timing unchanged).
"""
anchor = "9. The reveal/zoom-out/title:"
assert anchor in src
src = src.replace(anchor, v3_note + anchor, 1)
open(P, "w").write(src)
print(f"wrote {P}: K={len(newK)} keys, TAGS={len(new_tags)} tags")
