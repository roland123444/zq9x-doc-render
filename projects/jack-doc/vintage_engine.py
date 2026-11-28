"""Jack the Ripper — vintage inserts engine (adapted from Lincoln's
vintage_engine.py, which was adapted from Sun Off's, which was adapted from
Kaz's). Grayscale (paper 222, ink 40, red 208,49,45 preserved), film treatment
= pure grayscale grade, grain sigma ~13, flicker ±7%, scratches, dust, gate
weave, heavy vignette, iris in/out. Animate on twos (12fps steps), full 30fps
only at IMPACT. Renders on GitHub only; never run locally.

INSERTS (film times = voice time + 10.0):
  double: frames [6791, 7255) — 464f — "THE DOUBLE EVENT": a schematic
          Whitechapel street map with two red dots (Berner Street 1:00 A.M.,
          Mitre Square 1:45 A.M.), then a night street with PC Watkins
          signalling, then the intertitle. S2 = 232.0 (map -> street),
          IT0 = 238.5 (street -> intertitle). Stride KILLED stamp in the
          street scene at 235.24 (user rule 2026-11-28: the stamp marks the
          place, never a body) — the board's own Stride stamp at 235.24 is
          inside this window and is replaced by the insert at the join.
  miller: frames [13848, 14324) — 476f — "THIRTEEN MILLER'S COURT": a
          schematic of Miller's Court off Dorset Street with the broken
          window circled, then the court at night with Thomas Bowyer
          approaching the window and looking through it at film 474.34
          ("looked through"), then the intertitle. S2 = 467.0, IT0 = 474.0.
IMPACT is parked at T1 in both inserts (no flash — the impact moment is the
intertitle itself, not an explosion or a body).

The board engine renders THROUGH both ranges; the join splices these
vintage segments in at [6791,7255) and [13848,14324). No bodies, no gore,
no blood close-ups in either insert — the only mark is the distant ground
stain in the board's stride_mitre photo, which is not in these inserts.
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
# double [6791, 7255), miller [13848, 14324).
INSERTS = {
    "double": dict(T0=6791/30, T1=7255/30, S2=232.0, IMPACT=7255/30, IT0=238.5),
    "miller": dict(T0=13848/30, T1=14324/30, S2=467.0, IMPACT=14324/30, IT0=474.0),
}
INSERT = "double"
T0, T1, S2, IMPACT, IT0 = (INSERTS["double"][k] for k in ("T0", "T1", "S2", "IMPACT", "IT0"))
def select_insert(name):
    global INSERT, T0, T1, S2, IMPACT, IT0
    if name not in INSERTS: raise ValueError(f"unknown insert {name!r} (want double|miller)")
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
def map_double(t):
    """Schematic Whitechapel map: two murder sites, one night, 45 minutes apart."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([90, 90, 1830, 990], outline=INK, width=4)
    f = F(MONO, 56)
    tt = "WHITECHAPEL — THE DOUBLE EVENT"
    d.text((960 - f.getlength(tt) / 2, 150), tt, fill=INK, font=f)
    # street grid: Berner Street (left) and Mitre Square (right)
    d.rectangle([220, 320, 860, 760], outline=INK, width=3)
    d.rectangle([1060, 320, 1700, 760], outline=INK, width=3)
    # street lines inside the blocks
    for x in (380, 540, 700):
        d.line([(x, 320), (x, 760)], fill=INK, width=2)
    for x in (1220, 1380, 1540):
        d.line([(x, 320), (x, 760)], fill=INK, width=2)
    f2 = F(MONO, 44)
    d.text((540 - f2.getlength("BERNER STREET") / 2, 270), "BERNER STREET", fill=INK, font=f2)
    d.text((1380 - f2.getlength("MITRE SQUARE") / 2, 270), "MITRE SQUARE", fill=INK, font=f2)
    # red dots appear: Stride 1:00 A.M., then Eddowes 1:45 A.M.
    if t > T0 + 2.0:
        d.ellipse([520, 520, 560, 560], fill=RED, outline=INK, width=3)
        d.text((540 - f2.getlength("1:00 A.M.") / 2, 600), "1:00 A.M.", fill=RED, font=f2)
    if t > T0 + 6.0:
        d.ellipse([1360, 520, 1400, 560], fill=RED, outline=INK, width=3)
        d.text((1380 - f2.getlength("1:45 A.M.") / 2, 600), "1:45 A.M.", fill=RED, font=f2)
    # red dashed route between the two dots
    if t > T0 + 8.0:
        u = cl((t - (T0 + 8.0)) / 2.0)
        x0, y0, x1, y1 = 560, 540, 1360, 540
        xe = x0 + (x1 - x0) * u
        d.line([(x0, y0), (xe, y1)], fill=RED, width=4)
    f3 = F(SERIF, 64)
    st = "TWO WOMEN IN ONE NIGHT"
    d.text((960 - f3.getlength(st) / 2, 860), st, fill=INK, font=f3)
    return im

def map_miller(t):
    """Schematic of Miller's Court off Dorset Street, room 13, broken window."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    d.rectangle([90, 90, 1830, 990], outline=INK, width=4)
    f = F(MONO, 56)
    tt = "MILLER'S COURT — OFF DORSET STREET"
    d.text((960 - f.getlength(tt) / 2, 150), tt, fill=INK, font=f)
    # Dorset Street across the top, the court alley running down
    d.rectangle([220, 320, 1700, 420], outline=INK, width=3)
    d.rectangle([860, 420, 1060, 820], outline=INK, width=3)
    f2 = F(MONO, 44)
    d.text((960 - f2.getlength("DORSET STREET") / 2, 340), "DORSET STREET", fill=INK, font=f2)
    d.text((960 - f2.getlength("MILLER'S COURT") / 2, 700), "MILLER'S COURT", fill=INK, font=f2)
    # room 13 at the end of the court, broken window circled in red
    d.rectangle([880, 760, 1040, 880], outline=INK, width=4)
    d.text((960 - f2.getlength("13") / 2, 800), "13", fill=INK, font=f2)
    if t > T0 + 2.0:
        d.ellipse([860, 740, 1060, 900], outline=RED, width=5)
        d.text((960 - f2.getlength("BROKEN WINDOW") / 2, 900), "BROKEN WINDOW", fill=RED, font=f2)
    f3 = F(SERIF, 64)
    st = "THE ONLY ONE KILLED INDOORS"
    d.text((960 - f3.getlength(st) / 2, 1000), st, fill=INK, font=f3)
    return im

def map_scene(t):
    return map_double(t) if INSERT == "double" else map_miller(t)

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

def _paste_stamp(im, cx, cy, text, t, t0, rot=-12):
    """Diagonal red rubber stamp, Kaz grammar (like the board engine's
    make_stamp: SERIF capitals, red border + text, rotated). Slams in
    (scale 1.6 -> 1.0 over 0.2 s) at t0, then persists. The red (208,49,45)
    survives film()'s grayscale grade via the redmask. Used for the Stride
    KILLED stamp in the double insert's street scene — the board's own
    Stride stamp at 235.24 is inside this window and is replaced
    by the insert at the join, so the insert stamp is what the viewer sees.
    Position (960,220) sits in the sky above the facades, clear of the
    constable (head ~y470) and both lampposts (x=420, 1500)."""
    if t <= t0: return
    u = cl((t - t0) / 0.2)
    sc = 1.6 - 0.6 * (1 - (1 - u) ** 3)  # ease-out cubic slam
    f = F(SERIF, int(140 * sc))
    tw = int(f.getlength(text) + 80 * sc); th = int(230 * sc)
    layer = Image.new("RGBA", (tw + 80, th + 80), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.rectangle([10, 10, tw + 10, th + 10], outline=RED + (235,), width=10)
    ld.text((40, 28), text, font=f, fill=RED + (235,))
    layer = layer.rotate(rot, resample=Image.BICUBIC, expand=True)
    im.paste(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)), layer)

def street_double(t):
    """Night street: PC Watkins with his lantern, signalling — Berner Street
    to Mitre Square. Two lampposts, one constable walking between them."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    # sky + street + kerb
    d.rectangle([0, 0, W, 760], fill=(200, 200, 200))
    d.rectangle([0, 760, W, H], fill=(150, 150, 150))
    d.line([(0, 760), (W, 760)], fill=INK, width=4)
    # brick facades
    for x0 in (0, 480, 1440):
        d.rectangle([x0, 300, x0 + 480, 760], outline=INK, width=3)
    # two lampposts
    for lx in (420, 1500):
        d.line([(lx, 300), (lx, 760)], fill=INK, width=8)
        d.ellipse([lx - 30, 260, lx + 30, 320], outline=INK, width=4)
        d.ellipse([lx - 18, 272, lx + 18, 308], fill=(255, 255, 255))
    # constable walks from Berner (left) to Mitre (right) across the scene
    u = cl((t - S2) / (IT0 - S2))
    cx = 500 + 900 * u
    # lantern glow at the raised hand (figure's arm end: cx+100, cy-130)
    d.ellipse([cx + 70, 390, cx + 130, 450], outline=(255, 255, 255), width=3)
    figure(d, cx, 700, t, 1, arm=1.0, up=True)  # arm raised, signalling
    f = F(MONO, 44)
    if u < 0.5:
        lbl = "1:00 A.M. — BERNER STREET"
    else:
        lbl = "1:45 A.M. — MITRE SQUARE"
    d.text((960 - f.getlength(lbl) / 2, 820), lbl, fill=INK, font=f)
    f3 = F(SERIF, 56)
    st = "THE CONSTABLE SIGNALLED FOR HELP"
    d.text((960 - f3.getlength(st) / 2, 900), st, fill=INK, font=f3)
    # Stride KILLED stamp: the narration reports her killing at 235.24
    # ("Berner Street") — the board's stamp at the same moment is inside
    # this insert's window and is replaced at the join, so the stamp the
    # viewer sees is this one, on the place (Berner Street), never a body.
    # Centre (960,220): the stamp's rotated bounding box is ~600x316, so
    # at y=180 its top border was clipped by the frame edge (proof v03
    # stills measured red pixels at y=0); at y=220 it sits fully in frame.
    _paste_stamp(im, 960, 220, "KILLED", t, 235.24)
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

def street_miller(t):
    """Miller's Court at night: brick wall, door, broken window. Bowyer
    approaches the window and looks through it at film 474.34. The window
    stays dark — no body, nothing inside is shown."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    # brick wall + door + window
    d.rectangle([0, 0, W, H], fill=(190, 190, 190))
    for y in range(0, 700, 60):
        d.line([(0, y), (W, y)], fill=(160, 160, 160), width=2)
    d.rectangle([300, 380, 560, 760], outline=INK, width=5)  # door
    d.ellipse([520, 560, 545, 585], fill=INK)
    # broken window: dark panes, cracked lines
    d.rectangle([1300, 380, 1620, 640], outline=INK, width=5)
    d.rectangle([1310, 390, 1610, 630], fill=(40, 40, 40))
    d.line([(1300, 380), (1620, 640)], fill=(220, 220, 220), width=3)
    d.line([(1620, 380), (1300, 640)], fill=(220, 220, 220), width=3)
    d.line([(1460, 380), (1460, 640)], fill=(220, 220, 220), width=3)
    # Bowyer walks to the window, then leans in to look through it
    u = cl((t - S2) / (474.34 - S2))
    bx = 700 + 560 * u
    figure(d, bx, 700, t, 2, arm=(1.0 if t >= 474.34 else 0.0), up=(t >= 474.34))
    if t >= 474.34:
        d.ellipse([1280, 360, 1640, 660], outline=RED, width=5)
    f = F(MONO, 44)
    lbl = "HE LOOKED THROUGH THE BROKEN WINDOW"
    d.text((960 - f.getlength(lbl) / 2, 820), lbl, fill=INK, font=f)
    f3 = F(SERIF, 56)
    st = "10:45 A.M. — 9 NOVEMBER 1888"
    d.text((960 - f3.getlength(st) / 2, 900), st, fill=INK, font=f3)
    return im

def street(t):
    return street_double(t) if INSERT == "double" else street_miller(t)

def intertitle(t):
    """Title card at the end of each insert: the intertitle, big serif, red
    rule, letters drawing on left to right."""
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    # top border: ink top and bottom, red rule
    d.line([(0, 12), (W, 12)], fill=INK, width=12)
    d.line([(0, 1068), (W, 1068)], fill=INK, width=12)
    d.line([(0, 1026), (W, 1026)], fill=RED, width=6)
    title = "THE DOUBLE EVENT." if INSERT == "double" else "THIRTEEN MILLER'S COURT."
    f = F(SERIF, 118)
    lt = title
    if t < IT0 + 3.0:
        lt = lt[:int((t - IT0) / 3.0 * len(lt))]
    d.text((960 - f.getlength(lt) / 2, 440), lt, fill=INK, font=f)
    f2 = F(MONO, 44)
    sub = "30 SEPTEMBER 1888" if INSERT == "double" else "9 NOVEMBER 1888"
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
        print("usage: vintage_engine.py stills <double|miller> t1,t2,... | full <double|miller> out.mp4")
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
        print("usage: vintage_engine.py stills <double|miller> t1,t2,... | full <double|miller> out.mp4")
        raise SystemExit(2)
