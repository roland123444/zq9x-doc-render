"""Sun Off — vintage 2D inserts (adapted from Kaz's vintage_engine.py).

Silent-film inserts, sepia paper + ink, red only for the route / target
circles / subject labels / intertitle accents. Animate on twos (12 fps
steps) with boiling lines; full 30 fps ONLY for the impact moment. Film
treatment: sepia grade (red preserved), grain sigma~13, flicker +/-7%,
0-2 vertical scratches, dust, gate weave, heavy vignette, iris in/out.

TWO INSERTS (selected by CLI arg; the board renders through both ranges and
splice.sh replaces those frames at the end):
  opening: T0 21.0 - T1 33.6 (frames 630-1008). L5-L6, the sun goes out.
    schematic street map (the sun's path + event circled) -> side-view
    sepia street at noon, light fading, figures pointing up -> intertitle
    "The sun is gone."
  twist: T0 589.0 - T1 599.7 (frames 17670-17991). L102-L103, the dark shape.
    schematic map (whole-planet shadow vs the narrow real-eclipse path,
    red dashed route + event circled) -> side-view sky, the dark shape
    sliding across the sun disc, white flash + frame jump -> intertitle
    "It was never the sun."

ADAPTATION NOTES (Kaz's film()/frame()/iris/twos machinery kept as-is):
 1. Paths: Kaz hardcoded system font paths — they do not exist on GitHub
    runners. Fonts now resolve from the SUNOFF_FONTS env var, else
    ../../fonts, else the local doc-engine cache.
 2. RED (178,40,32) -> Sun Off red (208,49,45). PAPER/INK/MID/DARK kept
    (they already match the style guide's vintage palette).
 3. frame()/map_scene()/street()/intertitle() are parameterised by the
    selected insert (T0/T1/S2/IMPACT/IT0 globals); Kaz hardcoded one insert
    (1896-2149, impact 69.25, intertitle 70.0).
 4. car() (Kaz's 1914 touring car with plumed-helmet passengers) is REMOVED:
    wrong era for a present-day street. The opening street draws a simple
    modern car silhouette instead. figure() is kept and gains point-up arms
    (Kaz's arm only swung down->forward; Sun Off figures point UP at the sky).
 5. The post-impact smoke block is removed (no gunshot in either insert).
 6. CLI: `stills <insert> <t1,t2,...>` and `full <insert> <out.mp4>`.
    Kaz's `full` hardcoded one frame range.

Figures are flat silhouettes, never cartoon people with faces. No gore.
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
INK = (52, 38, 26); PAPER = (226, 208, 172); MID = (150, 124, 92); DARK = (88, 66, 46); RED = (208, 49, 45)

# inserts: T0/T1 = insert range (s), S2 = side-view start, IMPACT = white
# flash + frame jump, IT0 = intertitle start. All frame-aligned (x30 int).
INSERTS = {
    "opening": dict(T0=21.0, T1=33.6, S2=23.2, IMPACT=27.0, IT0=29.6),
    "twist":   dict(T0=589.0, T1=599.7, S2=591.0, IMPACT=595.6, IT0=596.8),
}
INSERT = "opening"
T0, T1, S2, IMPACT, IT0 = (INSERTS["opening"][k] for k in ("T0", "T1", "S2", "IMPACT", "IT0"))
def select_insert(name):
    global INSERT, T0, T1, S2, IMPACT, IT0
    if name not in INSERTS: raise ValueError(f"unknown insert {name!r} (want opening|twist)")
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

# ---------------- scene 1: schematic map ----------------
def map_opening(t):
    """Opening map: a street plan with the sun's path arcing across the sky
    and the event (the sun going out) circled in red."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(214, 195, 158), width=1)
    # streets + blocks
    for x0 in range(80, W, 300):
        for y0 in (480, 700):
            wpoly(d, [(x0, y0), (x0+220, y0), (x0+220, y0+150), (x0, y0+150)], t, x0+y0, (205, 184, 146), DARK, 3)
    wline(d, [(0, 640), (W, 640)], t, 10, INK, 34); d.line([(0, 640), (W, 640)], fill=PAPER, width=24)
    wline(d, [(930, 640), (930, 420)], t, 20, INK, 30); d.line([(930, 626), (930, 420)], fill=PAPER, width=20)
    f = F(MONO, 26)
    d.text((1300, 670), "HIGH STREET", font=f, fill=INK)
    d.text((990, 460), "MARKET SQ", font=f, fill=INK)
    d.text((70, 920), "NOON - BUT MIDNIGHT", font=F(SERIF, 54), fill=INK)
    # the sun's path: red dashed arc across the sky
    A, C, B = (300, 220), (960, 60), (1620, 220)
    arc = [_bez(A, C, B, i/40) for i in range(41)]
    for i in range(len(arc)-1):
        if i % 2 == 0:
            d.line([arc[i], arc[i+1]], fill=RED, width=7)
    # sun disc travels the arc and dims as it goes
    u = ease((t-T0)/1.2)
    sx, sy = _bez(A, C, B, u)
    d.ellipse([sx-42, sy-42, sx+42, sy+42], fill=(240, 234, 214), outline=INK, width=4)
    dr = 44*ease((t-T0)/3.2)
    if dr > 2: d.ellipse([sx-dr, sy-dr, sx+dr, sy+dr], fill=INK)
    # event circled at the arc end + label
    if t > T0+1.3:
        u2 = cl((t-T0-1.3)/.3); pts = []
        for i in range(int(60*u2)+2):
            th = -1.6 + 2*math.pi*1.05*i/60
            pts.append((B[0]+120*math.cos(th)+J(t, i, 2), B[1]+95*math.sin(th)+J(t, i+9, 2)))
        d.line(pts, fill=RED, width=7)
        d.text((1150, 330), "THE SUN GOES OUT"[:max(0, int((t-T0-1.35)*30))], font=F(MONO, 30), fill=RED)
    return im

def map_twist(t):
    """Twist map: the whole-planet shadow (one vast dark disc swallowing a
    small earth) vs the narrow real-eclipse path (thin red dashed line)."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=(214, 195, 158), width=1)
    f = F(MONO, 26)
    d.text((70, 60), "THE WHOLE PLANET - DARK FOR A DAY", font=F(SERIF, 44), fill=INK)
    # the shadow: vast dark disc with the small earth inside it
    d.ellipse([400, 320, 1000, 920], fill=INK)
    d.ellipse([605, 525, 795, 715], fill=(240, 234, 214), outline=PAPER, width=4)
    d.text((430, 960), "THE SHADOW COVERED THE WHOLE PLANET"[:max(0, int((t-T0-0.3)*30))], font=f, fill=INK)
    # the narrow real-eclipse path: thin red dashed line + event circled
    P0, P1 = (1200, 250), (1800, 950)
    n = 24
    for k in range(0, n, 2):
        p, q = k/n, (k+1)/n
        d.line([(P0[0]+(P1[0]-P0[0])*p, P0[1]+(P1[1]-P0[1])*p),
                (P0[0]+(P1[0]-P0[0])*q, P0[1]+(P1[1]-P0[1])*q)], fill=RED, width=7)
    if t > T0+1.0:
        u2 = cl((t-T0-1.0)/.3); pts = []
        for i in range(int(60*u2)+2):
            th = -1.6 + 2*math.pi*1.05*i/60
            pts.append((1500+110*math.cos(th)+J(t, i, 2), 600+85*math.sin(th)+J(t, i+9, 2)))
        d.line(pts, fill=RED, width=7)
        d.text((1150, 1010), "ONE REAL ECLIPSE PATH - NARROW"[:max(0, int((t-T0-1.1)*30))], font=F(MONO, 30), fill=RED)
    return im

def map_scene(t):
    return map_opening(t) if INSERT == "opening" else map_twist(t)

# ---------------- scene 2: side view ----------------
def figure(d, x, y, t, k, col=INK, arm=0.0, scale=1.0, up=False):
    s = scale
    wpoly(d, [(x-34*s, y), (x+34*s, y), (x+40*s, y-170*s), (x-40*s, y-170*s)], t, k, col, INK, 3)
    d.ellipse([x-26*s, y-230*s, x+26*s, y-172*s], fill=col)
    d.rectangle([x-30*s, y-238*s, x+30*s, y-222*s], fill=col)
    for lx in (-18, 18): wline(d, [(x+lx*s, y), (x+lx*s, y+120*s)], t, k+5+lx, col, int(18*s))
    # arm: 0 = down, 1 = forward (original); up=True raises it to point up
    sx, sy = x+30*s, y-150*s
    if up:
        dn = (sx, sy+120*s); up_ = (sx+70*s, sy-130*s)
        end = (dn[0]+(up_[0]-dn[0])*arm, dn[1]+(up_[1]-dn[1])*arm)
    else:
        end = (sx+120*s*math.sin(arm*math.pi/2), sy+120*s*math.cos(arm*math.pi/2))
    wline(d, [(sx, sy), end], t, k+9, col, int(16*s))

def _modern_car(d, x, y, t):
    """Simple modern car silhouette (parked). Flat, no passengers."""
    wpoly(d, [(x-260, y), (x+260, y), (x+240, y-70), (x+120, y-140), (x-120, y-140), (x-240, y-70)], t, 300, DARK)
    wpoly(d, [(x-100, y-130), (x+100, y-130), (x+90, y-80), (x-90, y-80)], t, 310, (170, 150, 120), INK, 3)
    for wx in (x-160, x+160):
        d.ellipse([wx-45, y-45, wx+45, y+45], fill=(40, 30, 22))
        d.ellipse([wx-20, y-20, wx+20, y+20], fill=(120, 96, 70))

def street_opening(t):
    """Side-view sepia street at noon: the light fades, figures point up."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    lt = t - S2
    for i in range(0, 520, 8): d.rectangle([0, i, W, i+8], fill=tuple(int(c*(0.92+0.08*i/520)) for c in PAPER))
    xs = [-40, 380, 760, 1240, 1640]
    for i, x0 in enumerate(xs):
        top = 150 + (i % 2)*70
        wpoly(d, [(x0, top), (x0+400, top), (x0+400, 760), (x0, 760)], t, 400+i*20, (196, 174, 138) if i % 2 else (182, 158, 122), INK, 4)
        for r in range(3):
            for c in range(3):
                wx, wy = x0+50+c*120, top+50+r*150
                if wy+90 < 640: wpoly(d, [(wx, wy), (wx+70, wy), (wx+70, wy+100), (wx, wy+100)], t, 500+i*30+r*3+c, (98, 76, 54), INK, 3)
    # the sun, high right, dimming to black as the light fades
    d.ellipse([1380, 80, 1620, 320], fill=(240, 234, 214), outline=INK, width=4)
    dr = 125*ease(lt/3.8)
    if dr > 2: d.ellipse([1500-dr, 200-dr, 1500+dr, 200+dr], fill=INK)
    d.text((70, 60), "NOON", font=F(SERIF, 54), fill=INK)
    # sidewalk + road
    d.rectangle([0, 760, W, 820], fill=(170, 146, 110)); d.line([(0, 820), (W, 820)], fill=INK, width=5)
    d.rectangle([0, 820, W, H], fill=(196, 176, 140))
    for k in range(0, W, 140): d.line([(k, 960), (k+70, 960)], fill=(170, 150, 116), width=6)
    _modern_car(d, 1250, 900, t)
    _modern_car(d, 350, 900, t)
    # figures raise their arms to point up at the sky
    raise_ = ease((lt-1.5)/1.0)
    for i, cx in enumerate(range(140, W, 190)):
        if 1150 < cx < 1400: continue
        bob = math.sin(t*3+i)*3
        figure(d, cx, 800+bob, t, 700+i*11, col=(118, 94, 68) if i % 2 else (100, 80, 58), arm=raise_, scale=.9, up=True)
    # the whole scene darkens as the light fades
    dk = 0.5*ease(lt/3.5)
    if dk > 0.01:
        a = np.asarray(im).astype(np.float32) * (1-dk)
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return im

def sky_twist(t):
    """Side-view sky: the dark shape slides across the sun disc and covers it."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    lt = t - S2
    for i in range(0, 520, 8): d.rectangle([0, i, W, i+8], fill=tuple(int(c*(0.92+0.08*i/520)) for c in PAPER))
    # the sun disc
    d.ellipse([780, 240, 1140, 600], fill=(240, 234, 214), outline=INK, width=5)
    # the dark shape slides in from the left and covers the sun at IMPACT
    cov = ease(lt/4.6)
    sx = -300 + 1260*cov
    d.ellipse([sx-230, 190, sx+230, 650], fill=INK)
    # stars appear as the dark covers the sun
    nstars = int(cl((lt-1.0)/3.5)*40)
    for (px, py) in STAR_POS[:nstars]:
        d.ellipse([px-3, py-3, px+3, py+3], fill=INK)
    d.text((70, 60), "SOMETHING PASSED IN FRONT OF IT"[:max(0, int((t-S2-0.5)*22))], font=F(MONO, 30), fill=INK)
    # horizon + tiny figures pointing up
    d.rectangle([0, 880, W, H], fill=(196, 176, 140)); d.line([(0, 880), (W, 880)], fill=INK, width=5)
    for i, cx in enumerate((300, 700, 1300, 1650)):
        figure(d, cx, 980, t, 900+i*13, col=(100, 80, 58), arm=ease((lt-1.0)/1.0), scale=.9, up=True)
    return im

def street(t):
    return street_opening(t) if INSERT == "opening" else sky_twist(t)

def intertitle(t):
    im = Image.new("RGB", (W, H), (18, 14, 10)); d = ImageDraw.Draw(im)
    d.rectangle([180, 140, W-180, H-140], outline=(200, 180, 140), width=4)
    d.rectangle([200, 160, W-200, H-160], outline=(200, 180, 140), width=1)
    for (x, y) in ((200, 160), (W-200, 160), (200, H-160), (W-200, H-160)): d.ellipse([x-12, y-12, x+12, y+12], fill=RED)
    if INSERT == "opening":
        lines = [("The sun is gone.", 330, 96), ("Not hidden. Not low.", 500, 72), ("Just gone.", 600, 72)]
    else:
        lines = [("It was never the sun.", 330, 96), ("Something passed", 500, 72), ("in front of it.", 600, 72)]
    for s, y, sz in lines:
        f = F(SERIF, sz); w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=(232, 218, 190))
    d.line([(W/2-160, 460), (W/2+160, 460)], fill=RED, width=4)
    return im

# --------------- film treatment ---------------
yy, xx = np.ogrid[:H, :W]
VIG = (1 - .62*np.clip(((xx-W/2)/(W*.58))**2 + ((yy-H/2)/(H*.58))**2, 0, 1))[..., None].astype(np.float32)
def film(img, t, fi):
    a = np.asarray(img).astype(np.float32)
    g = a.mean(axis=2, keepdims=True); sep = np.concatenate([g*1.07, g*.95, g*.78], 2)
    redmask = ((a[..., 0] > a[..., 1]*1.6) & (a[..., 0] > 120))[..., None]
    a = np.where(redmask, a, sep*.85 + a*.15)
    r = np.random.default_rng(fi)
    a *= 0.93 + 0.07*r.random()                                    # flicker
    a = a*VIG + r.normal(0, 13, (H, W, 1))                         # grain
    out = np.clip(a, 0, 255).astype(np.uint8)
    for _ in range(r.integers(0, 3)):                              # scratches
        x = int(r.integers(0, W)); cv2.line(out, (x, 0), (x+int(r.integers(-20, 20)), H), (235, 225, 200) if r.random() < .6 else (40, 30, 20), 1)
    for _ in range(r.integers(2, 8)):                              # dust
        cv2.circle(out, (int(r.integers(0, W)), int(r.integers(0, H))), int(r.integers(1, 4)), (25, 18, 12), -1)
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
        print("usage: vintage_engine.py stills <opening|twist> t1,t2,... | full <opening|twist> out.mp4")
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
        print("usage: vintage_engine.py stills <opening|twist> t1,t2,... | full <opening|twist> out.mp4")
        raise SystemExit(2)
