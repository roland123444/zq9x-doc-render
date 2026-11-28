"""Lincoln — vintage 2D inserts (adapted from Sun Off's vintage_engine.py,
itself adapted from Kaz's vintage_engine.py).

BLACK AND WHITE (user rule 2026-11-27): every image is grayscale — no sepia
as a substitute. Sepia paper (226,208,172) -> light gray (222,222,222), ink
(52,38,26) -> dark gray (40,40,40), MID/DARK -> grays at the same luminance,
film() sepia grade -> pure grayscale grade. The RED accent marks STAY red:
route lines, target circles, red labels and intertitle accents are
annotation in the Kaz grammar (the user ordered the Kaz grammar with its red
emphasis; the B&W rule targets photos/pictures, not the red marks).
Grayscale values below are Rec. 601 luma of the Sun Off sepia tones.

Silent-film inserts, gray paper + dark-gray ink, red only for the route /
target circles / subject labels / intertitle accents. Animate on twos
(12 fps steps) with boiling lines; full 30 fps ONLY for the impact moment.
Film treatment: grayscale grade (red preserved), grain sigma~13, flicker
+/-7%, 0-2 vertical scratches, dust, gate weave, heavy vignette, iris in/out.

Film timing: the film opens with a 5-second disclaimer card, so ALL film
times = voice time + 5.0. FPS 30, 1920x1080. Voice timings from
~/workspace/long-form-videos/lincoln/voice/words.json (2,448 words).

TWO INSERTS (selected by CLI arg; the board renders through both ranges and
splice.sh replaces those frames at the end):
  opening: T0 296.43 - T1 314.23 (frames 8893-9427). L19, the empty road.
    schematic Washington map (road out to Campbell Hospital, red dashed
    carriage route, ambush point circled) -> side-view dark country road,
    six riders waiting, a seventh rides in with the word ("word" voice
    295.37 -> film 300.37), the road stays empty -> intertitle
    "THE ROAD WAS EMPTY."
  twist: T0 448.43 - T1 468.13 (frames 13453-14044). L28, the shot.
    schematic Tenth Street map (Ford's Theatre, Petersen House across the
    street, red dashed route, theatre circled) -> theatre box side view,
    Booth slips in behind, the shot = white flash + frame jump at "fired"
    (voice 452.5 -> film 457.5), smoke, Booth leaps to the stage ->
    intertitle "THE PRESIDENT IS SHOT."

ADAPTATION NOTES (Kaz's film()/frame()/iris/twos machinery kept as-is):
 1. Paths: Kaz hardcoded system font paths — they do not exist on GitHub
    runners. Fonts now resolve from the SUNOFF_FONTS env var, else
    ../../fonts, else the local doc-engine cache.
 2. RED kept from Sun Off (208,49,45). PAPER/INK/MID/DARK converted to
    grayscale (see B&W note above).
 3. frame()/map_scene()/street()/intertitle() are parameterised by the
    selected insert (T0/T1/S2/IMPACT/IT0 globals); Kaz hardcoded one insert
    (1896-2149, impact 69.25, intertitle 70.0).
 4. _modern_car() (Sun Off's present-day street) is REMOVED: wrong era for
    1865. The road draws horses + riders instead; the box draws seated
    figures, Booth, and the leap. figure() is kept as engine machinery.
 5. Insert 1 has no gunshot, so IMPACT is parked at T1: the flash window
    never fires inside the range. Insert 2 keeps the flash at "fired".
 6. CLI: `stills <insert> <t1,t2,...>` and `full <insert> <out.mp4>`.
    Kaz's `full` hardcoded one frame range.

Figures are flat silhouettes, never cartoon people with faces. No gore, no
blood, no body: Lincoln stays seated throughout; the shot is a flash.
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
# opening [8893, 9427), twist [13453, 14044).
INSERTS = {
    "opening": dict(T0=8893/30, T1=9427/30, S2=299.5, IMPACT=9427/30, IT0=310.5),
    "twist":   dict(T0=13453/30, T1=14044/30, S2=451.5, IMPACT=457.5, IT0=464.5),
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
    """Opening map: the road out of Washington to Campbell Military
    Hospital, red dashed carriage route, ambush point circled in red."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.text((70, 60), "THE ROAD OUT OF WASHINGTON", font=F(SERIF, 44), fill=INK)
    # the city: blocks bottom-left
    for (x0, y0) in ((80, 680), (320, 700)):
        wpoly(d, [(x0, y0), (x0+200, y0), (x0+200, y0+150), (x0, y0+150)], t, x0+y0, BLOCK, DARK, 3)
    d.text((90, 640), "WASHINGTON", font=F(MONO, 26), fill=INK)
    # the road: bezier from the city out to the hospital
    A, C, B = (250, 900), (700, 760), (1480, 300)
    road = [_bez(A, C, B, i/40) for i in range(41)]
    wline(d, road, t, 10, INK, 34)
    d.line(road, fill=PAPER, width=24)
    # the carriage route: red dashes along the road
    for i in range(len(road)-1):
        if i % 2 == 0:
            d.line([road[i], road[i+1]], fill=RED, width=7)
    # Campbell Hospital at the end of the road
    wpoly(d, [(1420, 190), (1620, 190), (1620, 330), (1420, 330)], t, 600, BLOCK, DARK, 3)
    wpoly(d, [(1400, 190), (1520, 120), (1640, 190)], t, 610, BLOCK, DARK, 3)
    d.text((1360, 360), "CAMPBELL HOSPITAL", font=F(MONO, 26), fill=INK)
    # the ambush point, circled in red
    ax, ay = _bez(A, C, B, 0.55)
    if t > T0+1.3:
        u2 = cl((t-T0-1.3)/.3); pts = []
        for i in range(int(60*u2)+2):
            th = -1.6 + 2*math.pi*1.05*i/60
            pts.append((ax+130*math.cos(th)+J(t, i, 2), ay+100*math.sin(th)+J(t, i+9, 2)))
        d.line(pts, fill=RED, width=7)
        d.text((1150, 130), "CAMPBELL HOSPITAL \u00b7 17 MARCH 1865"[:max(0, int((t-T0-1.35)*30))], font=F(MONO, 30), fill=RED)
        d.text((1010, 700), "THE AMBUSH", font=F(MONO, 26), fill=INK)
    d.text((70, 940), "THEY RODE OUT TO WAIT", font=F(SERIF, 48), fill=INK)
    return im

def map_twist(t):
    """Twist map: Tenth Street — Ford's Theatre on one side, the Petersen
    House across the street, red dashed route between them, theatre circled."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for y in range(0, H, 60): d.line([(0, y), (W, y)], fill=GRID, width=1)
    d.text((70, 60), "TENTH STREET \u2014 WASHINGTON", font=F(SERIF, 44), fill=INK)
    # Tenth Street, vertical
    wline(d, [(930, 120), (930, 1000)], t, 20, INK, 30)
    d.line([(930, 140), (930, 980)], fill=PAPER, width=18)
    d.text((970, 140), "TENTH STREET", font=F(MONO, 26), fill=INK)
    # Ford's Theatre (left) and the Petersen House (right)
    wpoly(d, [(400, 320), (860, 320), (860, 560), (400, 560)], t, 400, BLOCK, DARK, 3)
    d.text((440, 580), "FORD'S THEATRE", font=F(MONO, 26), fill=INK)
    wpoly(d, [(1000, 340), (1480, 340), (1480, 560), (1000, 560)], t, 420, BLOCK, DARK, 3)
    d.text((1040, 580), "PETERSEN HOUSE", font=F(MONO, 26), fill=INK)
    # the route across the street, red dashed
    for i in range(8):
        x0 = 860 + i*18
        d.line([(x0, 440), (x0+9, 440)], fill=RED, width=7)
    # the theatre, circled in red
    if t > T0+1.0:
        u2 = cl((t-T0-1.0)/.3); pts = []
        for i in range(int(60*u2)+2):
            th = -1.6 + 2*math.pi*1.05*i/60
            pts.append((630+290*math.cos(th)+J(t, i, 2), 440+170*math.sin(th)+J(t, i+9, 2)))
        d.line(pts, fill=RED, width=7)
        d.text((70, 980), "FORD'S THEATRE \u00b7 14 APRIL 1865"[:max(0, int((t-T0-1.1)*30))], font=F(MONO, 30), fill=RED)
    d.text((70, 880), "HE WAS CARRIED ACROSS THE STREET", font=F(SERIF, 40), fill=INK)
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

def _horse(d, x, y, t, k, col=INK, s=1.0, facing=-1, gallop=0.0):
    """Flat horse silhouette, side view. y = ground (hooves). facing -1 =
    head left, +1 = head right. gallop 0..1 stretches the legs fore/aft."""
    f = facing
    wpoly(d, [(x-70*s, y-95*s), (x+55*s, y-95*s), (x+75*s, y-60*s), (x+55*s, y-38*s), (x-55*s, y-38*s), (x-75*s, y-62*s)], t, k, col, INK, 3)
    g = gallop*22*s
    for lx, sgn in ((-52, -1), (-38, -1), (38, 1), (52, 1)):
        wline(d, [(x+lx*s, y-42*s), (x+lx*s+sgn*g, y)], t, k+10+lx, col, int(12*s))
    wpoly(d, [(x+f*40*s, y-92*s), (x+f*72*s, y-152*s), (x+f*96*s, y-146*s), (x+f*66*s, y-88*s)], t, k+20, col, INK, 3)
    d.ellipse([x+f*88*s-14*s, y-168*s, x+f*88*s+14*s, y-140*s], fill=col)
    wpoly(d, [(x+f*82*s, y-164*s), (x+f*88*s, y-180*s), (x+f*94*s, y-162*s)], t, k+24, col, INK, 2)
    sw = math.sin(t*2+k)*4*s
    wline(d, [(x-f*70*s, y-88*s), (x-f*96*s+sw, y-42*s)], t, k+30, col, int(10*s))

def _rider(d, x, y, t, k, col=INK, s=1.0, facing=-1):
    """Flat rider silhouette seated on a horse whose back is at y-95*s.
    No face, broad hat. y = the horse's ground."""
    f = facing
    wpoly(d, [(x-20*s, y-98*s), (x+20*s, y-98*s), (x+14*s, y-168*s), (x-14*s, y-168*s)], t, k, col, INK, 3)
    d.ellipse([x-13*s, y-192*s, x+13*s, y-166*s], fill=col)
    d.rectangle([x-26*s, y-196*s, x+26*s, y-190*s], fill=col)
    d.rectangle([x-14*s, y-212*s, x+14*s, y-192*s], fill=col)
    wline(d, [(x+f*12*s, y-152*s), (x+f*52*s, y-118*s)], t, k+9, col, int(12*s))
    wline(d, [(x, y-102*s), (x+f*26*s, y-58*s)], t, k+12, col, int(12*s))

def road_opening(t):
    """Side-view dark country road at night: six riders wait by the
    roadside; a seventh rides in with the word; the road stays empty —
    no carriage ever comes."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    lt = t - S2
    # night sky: dark top to lighter horizon
    for i in range(0, 560, 8):
        g = int(28 + (110-28)*i/560)
        d.rectangle([0, i, W, i+8], fill=(g, g, g))
    # moon + stars
    d.ellipse([1480, 110, 1660, 290], fill=PALE, outline=INK, width=4)
    for (px, py) in STAR_POS[:25]:
        d.ellipse([px-2, py-2, px+2, py+2], fill=PALE)
    d.text((70, 60), "THEY WAITED ON THE ROAD"[:max(0, int((lt-0.3)*22))], font=F(MONO, 30), fill=PALE)
    # bare trees + fence
    for tx in (90, 1830):
        wline(d, [(tx, 760), (tx, 480)], t, tx, INK, 14)
        wline(d, [(tx, 620), (tx-70, 520)], t, tx+1, INK, 8)
        wline(d, [(tx, 580), (tx+70, 470)], t, tx+2, INK, 8)
    for fx in range(0, W, 160):
        d.rectangle([fx, 730, fx+12, 800], fill=DARK)
    d.line([(0, 745), (W, 745)], fill=DARK, width=6)
    d.line([(0, 785), (W, 785)], fill=DARK, width=6)
    # the road
    d.rectangle([0, 800, W, H], fill=(178, 178, 178))
    d.line([(0, 800), (W, 800)], fill=INK, width=5)
    for k in range(0, W, 160):
        d.line([(k, 960), (k+80, 960)], fill=(152, 152, 152), width=6)
    # six riders waiting by the roadside, facing the city (left)
    for i, cx in enumerate((260, 490, 720, 950, 1180, 1410)):
        bob = math.sin(t*2+i*1.3)*2
        col = INK if i % 2 == 0 else MID
        _horse(d, cx, 860+bob, t, 700+i*17, col=col, s=1.0, facing=-1)
        _rider(d, cx, 860+bob, t, 720+i*17, col=col, s=1.0, facing=-1)
    # the seventh rider rides in from the city with the word
    # ("word" spoken film 300.37) and pulls up at the end of the line
    u = ease((t-299.5)/2.0)
    rx = -250 + (1650+250)*u
    gal = 1-u
    ry = 980 + (abs(math.sin(t*10))*8*gal if gal > 0 else math.sin(t*2)*2)
    _horse(d, rx, ry, t, 900, col=INK, s=1.15, facing=1, gallop=gal)
    _rider(d, rx, ry, t, 920, col=INK, s=1.15, facing=1)
    return im

def _seated(d, x, y, t, k, col=INK, s=1.0, slump=0.0):
    """Flat seated figure in an armchair, side view facing left (toward the
    stage). y = floor. slump 0..1 bows the head/shoulders forward."""
    wpoly(d, [(x+28*s, y-190*s), (x+52*s, y-190*s), (x+52*s, y-70*s), (x+28*s, y-70*s)], t, k, DARK, INK, 3)
    d.rectangle([x-70*s, y-78*s, x+52*s, y-58*s], fill=DARK)
    for lx in (-60, 40):
        wline(d, [(x+lx*s, y-58*s), (x+lx*s, y)], t, k+3+lx, DARK, int(10*s))
    lean = slump*14*s
    wpoly(d, [(x-24*s, y-78*s), (x+24*s, y-78*s), (x+18*s-lean, y-168*s), (x-18*s-lean, y-168*s)], t, k+6, col, INK, 3)
    hx, hy = x-8*s-lean, y-192*s+slump*12*s
    d.ellipse([hx-16*s, hy-16*s, hx+16*s, hy+16*s], fill=col)
    wline(d, [(x-10*s, y-80*s), (x-62*s, y-72*s)], t, k+10, col, int(14*s))
    wline(d, [(x-62*s, y-72*s), (x-62*s, y)], t, k+12, col, int(14*s))

def _standing(d, x, y, t, k, col=INK, s=1.0, facing=-1, reach=0.0):
    """Flat standing figure, side view. y = floor (feet). facing -1 = faces
    left, +1 = faces right. reach 0..1 raises the arm from down to level
    forward (in the facing direction). Returns the hand position."""
    f = facing
    wpoly(d, [(x-34*s, y), (x+34*s, y), (x+40*s, y-170*s), (x-40*s, y-170*s)], t, k, col, INK, 3)
    d.ellipse([x-26*s, y-230*s, x+26*s, y-172*s], fill=col)
    d.rectangle([x-30*s, y-238*s, x+30*s, y-222*s], fill=col)
    for lx in (-16, 16):
        wline(d, [(x+lx*s, y-46*s), (x+lx*s, y)], t, k+5+lx, col, int(16*s))
    sx, sy = x+f*30*s, y-150*s
    end = (sx+f*120*s*math.sin(reach*math.pi/2), sy+120*s*math.cos(reach*math.pi/2))
    wline(d, [(sx, sy), end], t, k+9, col, int(15*s))
    return end

def _leap_figure(d, x, y, t, k):
    """Flat leaping figure, tucked mid-air, head leading left. y = feet."""
    wpoly(d, [(x+30, y-30), (x-30, y-60), (x-10, y-120), (x+40, y-90)], t, k, INK, INK, 3)
    d.ellipse([x-52, y-136, x-20, y-104], fill=INK)
    d.rectangle([x-56, y-144, x-16, y-136], fill=INK)
    wline(d, [(x+25, y-40), (x+70, y-10)], t, k+5, INK, 14)
    wline(d, [(x+70, y-10), (x+95, y-35)], t, k+6, INK, 12)
    wline(d, [(x+15, y-35), (x+55, y+5)], t, k+7, INK, 14)
    wline(d, [(x+55, y+5), (x+85, y-15)], t, k+8, INK, 12)
    wline(d, [(x-25, y-95), (x-75, y-110)], t, k+9, INK, 12)

def box_twist(t):
    """Theatre box, side view: Lincoln seated, Booth slips in behind, the
    shot (flash + jump at IMPACT), smoke, Booth leaps to the stage.
    Flat silhouettes only. No faces, no blood, no body."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    lt = t - S2
    # dark curtain backdrop, vertical folds
    for i in range(0, 760, 8):
        g = int(25 + (70-25)*i/760)
        d.rectangle([0, i, W, i+8], fill=(g, g, g))
    for fx in range(60, W, 170):
        wline(d, [(fx, 0), (fx-24, 740)], t, fx, (48, 48, 48), 10)
    # the box: floor, front panel, rail with the draped flag
    d.rectangle([0, 700, W, 780], fill=(110, 110, 110))
    d.line([(0, 700), (W, 700)], fill=INK, width=5)
    d.rectangle([0, 780, W, 950], fill=(150, 150, 150))
    d.line([(0, 780), (W, 780)], fill=INK, width=6)
    for bx in range(40, W, 120):
        d.line([(bx, 790), (bx, 940)], fill=(110, 110, 110), width=8)
    # the flag draped over the rail (Booth's boot catches it on the leap)
    wpoly(d, [(700, 760), (1000, 760), (1010, 830), (985, 880), (950, 830), (920, 880), (880, 830), (850, 880), (820, 830), (790, 880), (760, 830), (700, 830)], t, 50, (190, 190, 190), INK, 3)
    # the stage below, with footlights
    d.rectangle([0, 950, W, H], fill=(160, 160, 160))
    d.line([(0, 950), (W, 950)], fill=INK, width=5)
    for fx in range(80, W, 220):
        d.ellipse([fx-8, 962, fx+8, 978], fill=PALE)
    d.text((70, 60), "FORD'S THEATRE"[:max(0, int((lt-0.3)*22))], font=F(MONO, 30), fill=PALE)
    # Lincoln seated (taller), companion beside him; both bow after the shot
    slump = ease((t-IMPACT)/1.5)
    _seated(d, 760, 700, t, 100, col=INK, s=1.15, slump=slump)
    _seated(d, 1060, 700, t, 120, col=(98, 98, 98), s=1.0, slump=slump*0.5)
    # Rathbone standing by the door; he reaches for Booth as the struggle
    # is narrated ("stabbed Major Rathbone", film 458.6-459.8)
    lunge = ease((t-458.6)/0.6)*(1-ease((t-459.8)/0.8))
    _standing(d, 1620-60*lunge, 700, t, 140, col=INK, s=0.95, facing=-1, reach=lunge)
    # Booth slips in from the door (right) behind the chairs
    # ("Booth" film 452.6, "slipped" 452.8)
    bx = 2050 - (2050-1380)*ease((t-452.3)/1.5)
    # his arm rises as he puts the pistol to the president's head
    # (narrated film 454.4-457.0)
    aim = ease((t-454.4)/2.4)
    if t < 461.9:
        hand = _standing(d, bx, 700, t, 200, col=INK, s=1.0, facing=-1, reach=aim)
        if aim > 0.8:
            d.rectangle([hand[0]-26, hand[1]-6, hand[0]+6, hand[1]+6], fill=INK)
    # smoke after the shot, drifting up and fading to the backdrop
    if IMPACT < t < 464.0:
        shade = int(205 - 150*cl((t-IMPACT)/4.0))
        ph = cl((t-IMPACT)/3.0)
        for i, (ox, oy, r0) in enumerate(((0, 0, 26), (-40, -30, 34), (30, -55, 30), (-10, -90, 38))):
            r = r0*(0.5+0.8*math.sin(math.pi*ph))
            cx, cy = 1230+ox+J(t, 300+i, 6), 545+oy-40*ease(ph)+J(t, 310+i, 6)
            d.ellipse([cx-r, cy-r*0.8, cx+r, cy+r*0.8], fill=(shade, shade, shade))
    # Booth leaps from the box to the stage ("leapt" film 462.03)
    if 461.9 <= t < 463.1:
        u = ease((t-461.9)/1.2)
        lx = 1380 + (1240-1380)*u
        ly = 700 + (1040-700)*u - 120*math.sin(math.pi*u)
        _leap_figure(d, lx, ly, t, 210)
    elif t >= 463.1:
        # he runs off across the stage, out frame right before the intertitle
        rx = 1240 + (2050-1240)*ease((t-463.1)/1.4)
        bob = abs(math.sin(t*11))*10
        _standing(d, rx, 1040-bob, t, 220, col=INK, s=1.0, facing=1, reach=0.0)
    return im

def street(t):
    return road_opening(t) if INSERT == "opening" else box_twist(t)

def intertitle(t):
    im = Image.new("RGB", (W, H), CARD_BG); d = ImageDraw.Draw(im)
    d.rectangle([180, 140, W-180, H-140], outline=CARD_LINE, width=4)
    d.rectangle([200, 160, W-200, H-160], outline=CARD_LINE, width=1)
    for (x, y) in ((200, 160), (W-200, 160), (200, H-160), (W-200, H-160)): d.ellipse([x-12, y-12, x+12, y+12], fill=RED)
    if INSERT == "opening":
        lines = [("THE ROAD WAS EMPTY.", 420, 96)]
    else:
        lines = [("THE PRESIDENT IS SHOT.", 420, 96)]
    for s, y, sz in lines:
        f = F(SERIF, sz); w = f.getbbox(s)[2]; d.text(((W-w)/2, y), s, font=f, fill=CARD_TEXT)
    d.line([(W/2-160, 560), (W/2+160, 560)], fill=RED, width=4)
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
