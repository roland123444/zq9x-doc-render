"""Brink's-Mat — vintage inserts engine (adapted from the Ripper's
vintage_engine.py). Grayscale (paper 222, ink 40, red 208,49,45 preserved),
film treatment = pure grayscale grade, grain sigma ~13, flicker ±7%,
scratches, dust, gate weave, heavy vignette, iris in/out. Animate on twos
(12fps steps), full 30fps only at IMPACT. Renders on GitHub only; never run
locally.

INSERTS (film times = voice time + 10.0):
  gold: frames [3208, 3649) — 441f — "THE GOLD": a schematic warehouse floor
          plan (grey cardboard boxes in rows, one pulled back to show drawn
          gold bars beneath), then the gold bars close (drawn bars with
          stamped serial numbers, one bar lifted), then the intertitle.
          S2 = 112.0 (plan -> bars close), IT0 = 118.5.
  melt: frames [6215, 6743) — 528f — "THE MELT": a schematic smelter's shed
          (crucible glowing, copper coins going in, the pour), then recast
          bars with the assay stamp being struck, then the intertitle.
          S2 = 213.0, IT0 = 221.0.
IMPACT is parked at T1 in both inserts (no flash — the impact moment is the
intertitle itself, not an explosion or a body).

The board engine renders THROUGH both ranges; the join splices these
vintage segments in at [3208,3649) and [6215,6743). No bodies, no gore,
no blood close-ups in either insert — the only marks are drawn gold bars,
a crucible and an assay stamp.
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
# gold [3208, 3649), melt [6215, 6743).
INSERTS = {
    "gold": dict(T0=3208/30, T1=3649/30, S2=112.0, IMPACT=3649/30, IT0=118.5),
    "melt": dict(T0=6215/30, T1=6743/30, S2=213.0, IMPACT=6743/30, IT0=221.0),
}
INSERT = "gold"
T0, T1, S2, IMPACT, IT0 = (INSERTS["gold"][k] for k in ("T0", "T1", "S2", "IMPACT", "IT0"))
def select_insert(name):
    global INSERT, T0, T1, S2, IMPACT, IT0
    if name not in INSERTS: raise ValueError(f"unknown insert {name!r} (want gold|melt)")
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

# ---------------- scene 1: schematic plans ----------------
def map_gold(t):
    """Schematic warehouse floor plan: rows of grey cardboard boxes, one
    pulled back to show drawn gold bars beneath."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([90, 90, 1830, 990], outline=INK, width=4)
    f = F(MONO, 56)
    tt = "UNIT 7 \u2014 HEATHROW TRADING ESTATE"
    d.text((960 - f.getlength(tt) / 2, 150), tt, fill=INK, font=f)
    # warehouse outline + door
    d.rectangle([220, 320, 1700, 760], outline=INK, width=3)
    d.rectangle([880, 700, 1040, 760], outline=INK, width=3)
    # rows of grey cardboard boxes
    for r in range(3):
        for c in range(5):
            x0, y0 = 300 + c * 260, 360 + r * 130
            d.rectangle([x0, y0, x0 + 200, y0 + 90], fill=BLOCK, outline=INK, width=3)
            d.line([(x0 + 100, y0), (x0 + 100, y0 + 90)], fill=INK, width=2)
    # one box pulled back to show drawn gold bars beneath
    if t > T0 + 4.0:
        x0, y0 = 300 + 2 * 260, 360 + 2 * 130
        d.rectangle([x0, y0 - 70, x0 + 200, y0], fill=PALE, outline=INK, width=3)
        for i in range(3):
            d.polygon([(x0 + 20 + i * 60, y0 + 70), (x0 + 50 + i * 60, y0 + 70),
                       (x0 + 42 + i * 60, y0 + 30), (x0 + 28 + i * 60, y0 + 30)],
                      fill=(150, 150, 150), outline=INK)
        f2 = F(MONO, 44)
        d.text((960 - f2.getlength("GREY CARDBOARD BOXES") / 2, 800), "GREY CARDBOARD BOXES", fill=INK, font=f2)
    f3 = F(SERIF, 64)
    st = "THREE TONNES OF GOLD"
    d.text((960 - f3.getlength(st) / 2, 880), st, fill=INK, font=f3)
    return im

def map_melt(t):
    """Schematic smelter's shed: crucible glowing, copper coins going in,
    the pour."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([90, 90, 1830, 990], outline=INK, width=4)
    f = F(MONO, 56)
    tt = "THE SMELTER'S SHED \u2014 NEAR BATH"
    d.text((960 - f.getlength(tt) / 2, 150), tt, fill=INK, font=f)
    # shed outline
    d.rectangle([220, 320, 1700, 760], outline=INK, width=3)
    d.polygon([(220, 320), (960, 220), (1700, 320)], outline=INK, width=3)
    # crucible (bowl) with glow
    cx, cy = 700, 600
    d.polygon([(cx - 160, cy - 60), (cx + 160, cy - 60), (cx + 110, cy + 90), (cx - 110, cy + 90)],
              fill=(150, 150, 150), outline=INK, width=4)
    if t > T0 + 2.0:
        d.ellipse([cx - 150, cy - 90, cx + 150, cy - 30], outline=RED, width=5)
        d.ellipse([cx - 110, cy - 80, cx + 110, cy - 40], fill=RED)
    # copper coins dropping in, one at a time
    for i in range(5):
        if t > T0 + 2.0 + i * 0.8:
            coin_y = cy - 60 - max(0, 200 - (t - (T0 + 2.0 + i * 0.8)) * 260)
            d.ellipse([cx - 130 + i * 55 - 18, coin_y - 18, cx - 130 + i * 55 + 18, coin_y + 18],
                      outline=INK, width=3)
    # the pour: red arc from the crucible to a mould
    if t > T0 + 7.0:
        u = cl((t - (T0 + 7.0)) / 2.0)
        for k in range(int(20 * u)):
            px = cx + 160 + k * 14
            py = cy + 90 + int(0.012 * (k * 14) ** 2 * 0.12)
            d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED)
        d.rectangle([cx + 160, cy + 200, cx + 460, cy + 280], outline=INK, width=4)
        d.text((cx + 310 - F(MONO, 40).getlength("MOULD") / 2, cy + 300), "MOULD", fill=INK, font=F(MONO, 40))
    f2 = F(MONO, 44)
    d.text((960 - f2.getlength("CRUCIBLE  \u00b7  COPPER COINS  \u00b7  THE POUR") / 2, 800),
           "CRUCIBLE  \u00b7  COPPER COINS  \u00b7  THE POUR", fill=INK, font=f2)
    f3 = F(SERIF, 64)
    st = "NO ONE COULD TRACE IT"
    d.text((960 - f3.getlength(st) / 2, 880), st, fill=INK, font=f3)
    return im

def map_scene(t):
    return map_gold(t) if INSERT == "gold" else map_melt(t)

# ---------------- scene 2: close views ----------------
def street_gold(t):
    """Gold bars close: drawn bars with stamped serial numbers, one bar
    lifted above the row."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 760], fill=(200, 200, 200))
    d.rectangle([0, 760, W, H], fill=(150, 150, 150))
    d.line([(0, 760), (W, 760)], fill=INK, width=4)
    f = F(MONO, 44)
    # rows of bars on the bench
    for r in range(2):
        for c in range(4):
            x0, y0 = 240 + c * 380, 420 + r * 190
            d.polygon([(x0, y0), (x0 + 300, y0), (x0 + 270, y0 - 90), (x0 + 30, y0 - 90)],
                      fill=(170, 170, 170), outline=INK, width=4)
            d.text((x0 + 150 - F(MONO, 36).getlength("P7027%d" % (r * 4 + c)) / 2, y0 - 70),
                   "P7027%d" % (r * 4 + c), fill=INK, font=F(MONO, 36))
    # one bar lifted above the row, rising with time
    lift = cl((t - S2) / (IT0 - S2)) * 160
    x0, y0 = 810, 300 - lift
    d.polygon([(x0, y0), (x0 + 300, y0), (x0 + 270, y0 - 90), (x0 + 30, y0 - 90)],
              fill=(190, 190, 190), outline=RED, width=5)
    d.text((x0 + 150 - F(MONO, 36).getlength("P70272") / 2, y0 - 70), "P70272", fill=RED, font=F(MONO, 36))
    d.text((960 - f.getlength("EACH ONE STAMPED. EACH ONE NUMBERED.") / 2, 820),
           "EACH ONE STAMPED. EACH ONE NUMBERED.", fill=INK, font=f)
    f3 = F(SERIF, 56)
    st = "6,800 BARS"
    d.text((960 - f3.getlength(st) / 2, 900), st, fill=INK, font=f3)
    return im

def street_melt(t):
    """Recast bars with the assay stamp being struck."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 760], fill=(200, 200, 200))
    d.rectangle([0, 760, W, H], fill=(150, 150, 150))
    d.line([(0, 760), (W, 760)], fill=INK, width=4)
    # recast bars in a row
    for c in range(4):
        x0, y0 = 240 + c * 380, 620
        d.polygon([(x0, y0), (x0 + 300, y0), (x0 + 270, y0 - 90), (x0 + 30, y0 - 90)],
                  fill=(170, 170, 170), outline=INK, width=4)
    # the assay stamp press descends onto the second bar
    u = cl((t - S2) / (IT0 - S2))
    press_y = 120 + u * 330
    d.rectangle([560, 60, 760, press_y], fill=DARK, outline=INK, width=4)
    d.rectangle([520, press_y, 800, press_y + 60], fill=(120, 120, 120), outline=INK, width=4)
    # the struck assay mark appears once the press lands
    if u > 0.95:
        d.ellipse([590, 480, 730, 560], outline=RED, width=5)
        d.text((660 - F(MONO, 36).getlength("ASSAY") / 2, 500), "ASSAY", fill=RED, font=F(MONO, 36))
    f = F(MONO, 44)
    d.text((960 - f.getlength("SHEFFIELD ASSAY OFFICE") / 2, 820), "SHEFFIELD ASSAY OFFICE", fill=INK, font=f)
    f3 = F(SERIF, 56)
    st = "STAMPED IT LEGITIMATE"
    d.text((960 - f3.getlength(st) / 2, 900), st, fill=INK, font=f3)
    return im

def street(t):
    return street_gold(t) if INSERT == "gold" else street_melt(t)

def intertitle(t):
    """Title card at the end of each insert: the intertitle, big serif, red
    rule, letters drawing on left to right."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    # top border: ink top and bottom, red rule
    d.line([(0, 12), (W, 12)], fill=INK, width=12)
    d.line([(0, 1068), (W, 1068)], fill=INK, width=12)
    d.line([(0, 1026), (W, 1026)], fill=RED, width=6)
    title = "SIX THOUSAND EIGHT HUNDRED BARS." if INSERT == "gold" else "MELTED DOWN. MIXED. RECAST."
    f = F(SERIF, 108)
    lt = title
    if t < IT0 + 3.0:
        lt = lt[:int((t - IT0) / 3.0 * len(lt))]
    d.text((960 - f.getlength(lt) / 2, 440), lt, fill=INK, font=f)
    f2 = F(MONO, 44)
    sub = "26 NOVEMBER 1983" if INSERT == "gold" else "1983 \u2014 1984"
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
        print("usage: vintage_engine.py stills <gold|melt> t1,t2,... | full <gold|melt> out.mp4")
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
        print("usage: vintage_engine.py stills <gold|melt> t1,t2,... | full <gold|melt> out.mp4")
        raise SystemExit(2)
