"""Pompeii — vintage inserts engine (adapted from the Ripper's
vintage_engine.py). Grayscale (paper 222, ink 40, red 208,49,45 preserved),
film treatment = pure grayscale grade, grain sigma ~13, flicker ±7%,
scratches, dust, gate weave, heavy vignette, iris in/out. Animate on twos
(12fps steps), full 30fps only at IMPACT. Renders on GitHub only; never run
locally.

INSERTS (film times = voice time + 10.0) — PAINTINGS, not drawn scenes:
  eruption: frames [4342, 4767) — 425f — John Martin, "The Destruction of
          Pompeii and Herculaneum" (1822, public domain). S1 slow zoom into
          the eruption cloud, S2 slow pan across the fleeing figures, then
          the intertitle. S2 = 4492/30, IT0 = 4662/30.
  surges: frames [9951, 10360) — 409f — Karl Bryullov, "The Last Day of
          Pompeii" (1830-33, public domain). S1 slow zoom into the central
          group, S2 slow pan across the falling figures, then the
          intertitle. S2 = 10101/30, IT0 = 10256/30.
IMPACT is parked at T1 in both inserts (no flash — the impact moment is the
intertitle itself, not an explosion or a body).

The board engine renders THROUGH both ranges; the join splices these
vintage segments in at [4342,4767) and [9951,10360). No bodies, no gore,
no blood close-ups in either insert — the paintings are 19th-century art,
used as paintings, never presented as photographs.
"""

import numpy as np, cv2, math, subprocess, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1920, 1080, 30

BASE = os.path.dirname(os.path.abspath(__file__))
def _font_dir():
    for cand in (os.environ.get("SUNOFF_FONTS"),
                 os.path.join(BASE, "..", "..", "fonts"),
                 os.path.expanduser("~/.cache/map-documentary-maker/fonts")):
        if cand and os.path.exists(os.path.join(cand, "CourierPrime-Bold.ttf")):
            return cand
    return os.path.join(BASE, "..", "..", "fonts")
FONT_DIR = _font_dir()
MONO = os.path.join(FONT_DIR, "CourierPrime-Bold.ttf")   # typewriter mono
SERIF = os.path.join(FONT_DIR, "SourceSerif4.ttf")       # bold serif
# B&W palette: Rec. 601 luma of the Sun Off sepia tones (PAPER/INK per brief).
INK = (40, 40, 40); PAPER = (222, 222, 222); MID = (128, 128, 128); DARK = (70, 70, 70); RED = (208, 49, 45)
GRID = (196, 196, 196); BLOCK = (186, 186, 186); PALE = (234, 234, 234)
CARD_BG = (15, 15, 15); CARD_LINE = (181, 181, 181); CARD_TEXT = (219, 219, 219)

# inserts: T0/T1 = insert range (s), S2 = side-view start, IMPACT = white
# flash + frame jump, IT0 = intertitle start. All frame-aligned (x30 int).
# T0/T1 written as frame/30 so range(int(T0*FPS), int(T1*FPS)) is exact:
# eruption [4342, 4767), surges [9951, 10360).
INSERTS = {
    "eruption": dict(T0=4342/30, T1=4767/30, S2=4492/30, IMPACT=4767/30, IT0=4662/30),
    "surges": dict(T0=9951/30, T1=10360/30, S2=10101/30, IMPACT=10360/30, IT0=10256/30),
}
INSERT = "eruption"
T0, T1, S2, IMPACT, IT0 = (INSERTS["eruption"][k] for k in ("T0", "T1", "S2", "IMPACT", "IT0"))
def select_insert(name):
    global INSERT, T0, T1, S2, IMPACT, IT0
    if name not in INSERTS: raise ValueError(f"unknown insert {name!r} (want eruption|surges)")
    INSERT = name
    T0, T1, S2, IMPACT, IT0 = (INSERTS[name][k] for k in ("T0", "T1", "S2", "IMPACT", "IT0"))

rng = np.random.default_rng(7)
STAR_POS = [(int(rng.integers(0, W)), int(rng.integers(0, 420))) for _ in range(40)]
def F(p, s): return ImageFont.truetype(p, int(s))
def cl(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = cl(x); return x*x*(3-2*x)
def J(t, k, a=2.0):  # boiling-line jitter, changes on twos (12 fps)
    q = int(t*12); r = np.random.default_rng(q*97 + k); return r.uniform(-a, a)

def wline(d, pts, t, k, fill=INK, w=5):
    pts = [(x+J(t, k+i), y+J(t, k+i+50)) for i, (x, y) in enumerate(pts)]
    d.line(pts, fill=fill, width=w, joint="curve")

def wpoly(d, pts, t, k, fill, outline=INK, w=4):
    pts = [(x+J(t, k+i, 1.5), y+J(t, k+i+50, 1.5)) for i, (x, y) in enumerate(pts)]
    d.polygon(pts, fill=fill); d.line(pts+[pts[0]], fill=outline, width=w)

def _bez(p0, p1, p2, u):
    return ((1-u)**2*p0[0] + 2*(1-u)*u*p1[0] + u*u*p2[0],
            (1-u)**2*p0[1] + 2*(1-u)*u*p1[1] + u*u*p2[1])

# ---------------- painting inserts (Ken Burns over a public-domain painting) ----------------
_PAINT = {}
def _painting(name):
    # Grayscale by construction (the film() grade forces grayscale too).
    if name not in _PAINT:
        _PAINT[name] = Image.open(os.path.join(BASE, "assets", name)).convert("L").convert("RGB")
    return _PAINT[name]

def _kb(im, u, cx0, cy0, z0, cx1, cy1, z1):
    # Ken Burns: interpolate centre (fractions) + zoom over u in [0,1],
    # crop a 16:9 window, resize to the frame. Clamped inside the painting.
    cx = cx0 + (cx1 - cx0) * u; cy = cy0 + (cy1 - cy0) * u; z = z0 + (z1 - z0) * u
    iw, ih = im.size
    ww = iw / z; wh = ww * 9 / 16
    if wh > ih:
        wh = ih; ww = wh * 16 / 9
    x0 = max(0, min(iw - ww, cx * iw - ww / 2)); y0 = max(0, min(ih - wh, cy * ih - wh / 2))
    return im.crop((int(x0), int(y0), int(x0 + ww), int(y0 + wh))).resize((W, H), Image.LANCZOS)

def map_scene(t):
    # S1: slow zoom into the painting's focal point.
    im = _painting("john_martin.jpg" if INSERT == "eruption" else "bryullov.jpg")
    u = cl((t - T0) / (S2 - T0))
    if INSERT == "eruption":
        return _kb(im, u, 0.5, 0.5, 1.0, 0.62, 0.35, 1.6)
    return _kb(im, u, 0.5, 0.5, 1.0, 0.5, 0.45, 1.5)

def street(t):
    # S2: slow pan across the painting (the fleeing figures / the crowd).
    im = _painting("john_martin.jpg" if INSERT == "eruption" else "bryullov.jpg")
    u = cl((t - S2) / (IT0 - S2))
    if INSERT == "eruption":
        return _kb(im, u, 0.35, 0.72, 1.4, 0.65, 0.72, 1.4)
    return _kb(im, u, 0.3, 0.6, 1.3, 0.7, 0.6, 1.3)

def intertitle(t):
    """Title card at the end of each insert: the intertitle, big serif, red
    rule, letters drawing on left to right."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    # top border: ink top and bottom, red rule
    d.line([(0, 12), (W, 12)], fill=INK, width=12)
    d.line([(0, 1068), (W, 1068)], fill=INK, width=12)
    d.line([(0, 1026), (W, 1026)], fill=RED, width=6)
    title = "A CLOUD LIKE A PINE TREE." if INSERT == "eruption" else "SIX SURGES."
    f = F(SERIF, 108)
    lt = title
    if t < IT0 + 3.0:
        lt = lt[:int((t - IT0) / 3.0 * len(lt))]
    d.text((960 - f.getlength(lt) / 2, 440), lt, fill=INK, font=f)
    f2 = F(MONO, 44)
    sub = "ONE O'CLOCK IN THE AFTERNOON" if INSERT == "eruption" else "FASTER THAN ANY MAN COULD RUN"
    d.text((960 - f2.getlength(sub) / 2, 620), sub, fill=INK, font=f2)
    return im

# --------------- film treatment ---------------
yy, xx = np.ogrid[:H, :W]
VIG = (1 - .62*np.clip(((xx-W/2)/(W*.58))**2 + ((yy-H/2)/(H*.58))**2, 0, 1))[..., None].astype(np.float32)
def film(img, t, fi):
    a = np.asarray(img).astype(np.float32)
    g = a.mean(axis=2, keepdims=True); sep = np.concatenate([g, g, g], 2)  # pure grayscale grade (was sepia)
    redmask = ((a[..., 0] > a[..., 1]*1.6) & (a[..., 0] > 120))[..., None]
    a = np.where(redmask, a, sep*.85 + a*.15)
    r = np.random.default_rng(fi)
    a *= 0.93 + 0.07*r.random()                                    # flicker
    a = a*VIG + r.normal(0, 13, (H, W, 1))                         # grain
    out = np.clip(a, 0, 255).astype(np.uint8)
    for _ in range(r.integers(0, 3)):                              # scratches
        x = int(r.integers(0, W)); cv2.line(out, (x, 0), (x+int(r.integers(-20, 20)), H), (225, 225, 225) if r.random() < .6 else (32, 32, 32), 1)
    for _ in range(r.integers(2, 8)):                              # dust
        cv2.circle(out, (int(r.integers(0, W)), int(r.integers(0, H))), int(r.integers(1, 4)), (19, 19, 19), -1)
    # gate weave
    M = np.float32([[1, 0, r.normal(0, 1.5)], [0, 1, r.normal(0, 2.0)]])
    out = cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return out

def frame(fi):
    t = fi / FPS
    tq = math.floor(t*12)/12 if t < IMPACT-0.4 or t > IMPACT+0.4 else t  # twos, except the impact
    if t < S2: img = map_scene(tq)
    elif t < IT0: img = street(tq)
    else: img = intertitle(tq)
    out = film(img, t, fi)
    # impact flash + frame jump
    st = t - IMPACT
    if 0 <= st < .25:
        k = 1 - st/.25; out = np.clip(out.astype(np.float32) + 230*k, 0, 255).astype(np.uint8)
        sh = int(16*k); out = np.roll(out, sh, axis=0)
    # iris in/out (classic silent-film circle)
    def iris(o, r):
        m = ((xx-W/2)**2 + (yy-H/2)**2 <= r*r).astype(np.float32)[..., None]
        m = cv2.GaussianBlur(m, (0, 0), 6)[..., None] if m.ndim == 3 else m
        return (o*m).astype(np.uint8)
    full = math.hypot(W/2, H/2)
    if t < T0 + .6: out = iris(out, full*ease((t-T0)/.6))
    if S2-.25 < t < S2: out = iris(out, full*(1-ease((t-(S2-.25))/.25)))
    if S2 <= t < S2+.3: out = iris(out, full*ease((t-S2)/.3))
    if t > T1 - .45: out = iris(out, full*(1-ease((t-(T1-.45))/.45)))
    return cv2.cvtColor(out, cv2.COLOR_RGB2BGR)

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("usage: vintage_engine.py stills <eruption|surges> t1,t2,... | full <eruption|surges> out.mp4")
        raise SystemExit(2)
    select_insert(sys.argv[2])
    if sys.argv[1] == "stills":
        for s in sys.argv[3].split(","):
            cv2.imwrite(f"v_{INSERT}_{s}.jpg", frame(int(float(s)*FPS)))
    elif sys.argv[1] == "full":
        out = sys.argv[3]
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30", "-i", "-",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for fi in range(int(T0*FPS), int(T1*FPS)): p.stdin.write(frame(fi).tobytes())
        p.stdin.close(); p.wait()
    else:
        print("usage: vintage_engine.py stills <eruption|surges> t1,t2,... | full <eruption|surges> out.mp4")
        raise SystemExit(2)
