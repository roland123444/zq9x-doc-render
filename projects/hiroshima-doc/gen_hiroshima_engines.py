#!/usr/bin/env python3
"""Generate the Hiroshima engines from the Taylor engines.

Reads the Taylor engines (~/workspace/long-form-videos/taylor-swift/gen_taylor_engines.py)
and rewrites only their data sections, producing the Hiroshima board engine,
vintage stub (no inserts) and static audit. (Also prints the derived
inputs for the card plan: CARDS / TAGS / marks / camera keys.)

Film: Hiroshima, DUR 660.68 (19,820 frames), voice Liam 1.0.
Build (2026-12-01): 103 cards (63 photos / 40 papers), a photo in
every line, photos 850 wide (height cap 650), papers 510x260, photo-led
camera (photo hold -> drift -> wide cluster hold -> return, plus paper
visits and pull-backs), 7 bold year cards as screen overlays, typewriter
tags at 46 pt / 8 chars per second, maps are photo cards (1945 city map,
target maps), 2 KILLED stamps on place photos, 3 voiced PD clips: Atom
Strikes drop after L16 (274.08-281.58s), Atom Strikes Siemes after L17
(299.03-308.93s), Truman announcement after L23 (409.95-419.85s).
63 unique photo stems (gate j), 62 red ropes in a planned hub-and-spoke graph (gate i),
17 red ovals + 4 underlines (gate l), push keys for felt motion (gate m),
caption clearance CAP_DY=120 (gate h), tag-aware camera solver keeping
tag bars clear of the caption band (fix B), title over a 225-alpha dimmed
board + an opaque title panel (fixes A + C). Camera verified in the simulator.

Run from ~/workspace/long-form-videos/hiroshima, then run the emitted
gen_hiroshima_engines.py to write the engines into projects/hiroshima-doc/.

Audit checks 25-29 (the five-rule gate): 27 bold year cards at the spoken
moment; 26 every composition shows a photo; 27 photo-led screen time
>= 70% by the camera-time measure; 28 every named place/person is pictured
in frame at the mention; 29 typewriter tags typing + wide dressed-board
holds (photo + papers together).
"""
import ast, math, os, re, sys
from PIL import ImageFont

HOME = os.path.expanduser("~")
JACK = os.path.join(HOME, "workspace/long-form-videos/alexandria/gh-repo/projects/jack-doc")
HIROSHIMA = os.path.join(HOME, "workspace/long-form-videos/alexandria/gh-repo/projects/hiroshima-doc")
FONT = os.path.join(HOME, "workspace/github-render/doc-render/fonts/CourierPrime-Bold.ttf")

# ---------------------------------------------------------------- cards ----
# (kind, content, w, h, cx, cy, rot, t0)
CARDS = [
    ("paper", [('6 AUGUST 1945', 27), ('ONE BOMB · ONE CITY', 24)], 510, 260, 500, 280.0, 2, 1.88),
    ("photo", "mushroom_cloud", 551, None, 500, 785.0, -2, 1.88),
    ("photo", "ruins_aerial", 653, None, 500, 1485.0, -2, 11.97),
    ("paper", [('BUILT IN SECRET', 27), ('FLOWN IN THE DARK', 24)], 510, 260, 500, 1990.0, 2, 19.70),
    ("photo", "enola_crew", 850, None, 500, 2493.0, 2, 24.23),
    ("photo", "szilard_portrait", 507, None, 500, 3191.0, -2, 37.79),
    ("paper", [('1939', 31), ('THE LETTER', 27)], 510, 260, 500, 3696.0, 2, 38.86),
    ("photo", "einstein_letter", 850, None, 500, 4125.5, -2, 38.86),
    ("paper", [('MANHATTAN PROJECT', 24), ('130,000 PEOPLE', 27)], 510, 260, 500, 4555.0, 2, 50.22),
    ("photo", "groves_portrait", 511, None, 500, 5060.0, 2, 54.85),
    ("photo", "oppenheimer_portrait", 525, None, 1450, 5525.0, 2, 59.38),
    ("paper", [('LOS ALAMOS', 27), ('OAK RIDGE · HANFORD', 24)], 510, 260, 1450, 5020.0, 2, 67.87),
    ("photo", "losalamos_d", 850, None, 1450, 4560.0, -2, 67.87),
    ("photo", "calutron", 820, None, 1450, 3905.0, -2, 74.26),
    ("photo", "hanford_tplant", 850, None, 1450, 3245.5, -2, 78.57),
    ("paper", [('LITTLE BOY', 27), ('10 FEET · 5 TONS', 27)], 510, 260, 1450, 2781.0, 2, 88.82),
    ("photo", "littleboy_bomb", 850, None, 1450, 2320.0, 2, 88.82),
    ("photo", "littleboy_pit", 585, None, 1450, 1664.0, 2, 94.67),
    ("photo", "trinity_ctbto", 489, None, 1450, 964.0, -2, 107.80),
    ("paper", [('16 JULY 1945', 27), ('TRINITY', 31)], 510, 260, 1450, 459.0, 2, 112.24),
    ("photo", "trinity_fireball", 850, None, 2400, 436.5, -2, 112.24),
    ("paper", [('POTSDAM', 31), ('26 JULY 1945', 27)], 510, 260, 2400, 903.0, 2, 125.66),
    ("photo", "potsdam_three", 850, None, 2400, 1363.0, 2, 125.66),
    ("photo", "truman_portrait", 518, None, 2400, 2018.0, 2, 127.04),
    ("paper", [('TARGET COMMITTEE', 24), ('HIROSHIMA CHOSEN', 27)], 510, 260, 2400, 2523.0, 2, 140.96),
    ("photo", "strike_mosaic", 850, None, 2400, 2888.5, -2, 147.72),
    ("photo", "hiroshima_map1945", 762, None, 2400, 3449.0, -2, 152.01),
    ("paper", [('KYOTO SPARED', 27), ('STIMSON DECIDES', 27)], 510, 260, 2400, 3954.0, 2, 158.18),
    ("photo", "kyoto_temple", 850, None, 2400, 4373.0, 2, 158.18),
    ("photo", "stimson_portrait", 451, None, 2400, 4987.0, 2, 161.53),
    ("photo", "tinian_prep", 826, None, 3350, 5525.0, -2, 174.59),
    ("paper", [('25 JULY 1945', 27), ('THE ORDER', 31)], 510, 260, 3350, 5020.0, 2, 175.20),
    ("paper", [('TINIAN', 31), ('509TH COMPOSITE GROUP', 24)], 510, 260, 3350, 4710.0, 2, 189.98),
    ("photo", "tinian_airfield", 850, None, 3350, 4208.5, 2, 189.98),
    ("photo", "tibbets_crew", 850, None, 3350, 3518.5, 2, 201.27),
    ("paper", [('5 AUGUST', 31), ('THE BOMB IS LOADED', 24)], 510, 260, 3350, 3020.0, 2, 209.78),
    ("photo", "littleboy_loading", 850, None, 3350, 2516.0, -2, 209.78),
    ("photo", "parsons_loading", 819, None, 3350, 1817.0, -2, 212.09),
    ("photo", "enola_pano", 850, None, 3350, 1302.5, 2, 223.87),
    ("paper", [('02:45', 31), ('SIX HOURS NORTH', 24)], 510, 260, 3350, 983.0, 2, 224.57),
    ("paper", [('A CLEAR MORNING', 24), ('THE WARNING LIFTED', 24)], 510, 260, 3350, 673.0, 2, 243.07),
    ("photo", "aioi_prewar", 850, None, 4300, 399.0, -2, 243.07),
    ("photo", "hiroshima_street_before", 850, None, 4300, 982.0, -2, 251.00),
    ("photo", "ferebee_portrait", 520, None, 4300, 1641.0, 2, 259.35),
    ("paper", [('08:15:17', 31), ('FORTY THREE SECONDS', 24)], 510, 260, 4300, 2146.0, 2, 260.50),
    ("photo", "aioi_aiming", 431, None, 4300, 2651.0, 2, 263.68),
    ("paper", [('THE FIREBALL', 27), ('SHADOWS ON STONE', 27)], 510, 260, 4300, 3156.0, 2, 282.90),
    ("photo", "hiroshima_fireball", 510, None, 4300, 3661.0, -2, 282.90),
    ("photo", "shadow_stone", 543, None, 4300, 4361.0, -2, 289.15),
    ("paper", [('40,000 FEET', 27), ('THE MUSHROOM CLOUD', 24)], 510, 260, 4300, 4866.0, 2, 310.23),
    ("photo", "atomic_bombing_japan", 850, None, 4300, 5298.0, 2, 310.23),
    ("photo", "ruins_hondori", 850, None, 5250, 5533.5, -2, 327.56),
    ("paper", [('4.7 SQUARE MILES', 24), ('NINE OF TEN BUILDINGS', 24)], 510, 260, 5250, 5037.0, 2, 329.92),
    ("photo", "tram_651", 850, None, 5250, 4586.0, -2, 335.43),
    ("photo", "ruins_october", 850, None, 5250, 3959.5, 2, 342.06),
    ("photo", "memorial_mound", 850, None, 5250, 3285.0, 2, 342.34),
    ("paper", [('70,000–80,000', 24), ('MOST OFTEN GIVEN', 24)], 510, 260, 5250, 2786.0, 2, 348.04),
    ("paper", [('BLACK RAIN', 31), ('NO NAME · NO CURE', 24)], 510, 260, 5250, 2476.0, 2, 359.92),
    ("photo", "blackrain_painting", 688, None, 5250, 1971.0, -2, 359.92),
    ("photo", "redcross_hospital", 850, None, 5250, 1305.0, -2, 372.92),
    ("photo", "memorial_hall", 850, None, 5250, 645.0, 2, 375.89),
    ("paper", [('HIBAKUSHA', 31), ('THE SURVIVORS', 27)], 510, 260, 6200, 280.0, 2, 376.87),
    ("paper", [('TRUMAN SPEAKS', 27), ('6 AUGUST 1945', 27)], 510, 260, 6200, 590.0, 2, 394.67),
    ("photo", "truman_kheel", 520, None, 6200, 1095.0, -2, 394.67),
    ("paper", [('9 AUGUST', 31), ('NAGASAKI · SOVIETS', 24)], 510, 260, 6200, 1600.0, 2, 425.20),
    ("photo", "nagasaki_cloud", 544, None, 6200, 2105.0, 2, 425.20),
    ("photo", "hirohito_announce", 544, None, 6200, 2805.0, 2, 434.03),
    ("paper", [('2 SEPTEMBER', 31), ('USS MISSOURI', 27)], 510, 260, 6200, 3310.0, 2, 442.09),
    ("photo", "missouri_surrender", 830, None, 6200, 3815.0, -2, 443.80),
    ("photo", "surrender_document", 850, None, 6200, 4495.5, -2, 446.40),
    ("photo", "dome_1945", 412, None, 6200, 5176.0, 2, 459.21),
    ("paper", [('THE DOME STANDS', 24), ('1996 WORLD HERITAGE', 24)], 510, 260, 6200, 5681.0, 2, 473.54),
    ("photo", "dome_modern", 850, None, 7150, 5567.0, 2, 473.54),
    ("photo", "kokura_map", 760, None, 7150, 4909.0, -2, 482.15),
    ("paper", [('A MILLION MEN', 27), ('THE ARGUMENT', 27)], 510, 260, 7150, 4404.0, 2, 483.73),
    ("photo", "aerial_after", 653, None, 7150, 3899.0, 2, 493.66),
    ("photo", "trinity_jumbo", 472, None, 7150, 3199.0, 2, 496.31),
    ("paper", [('THE ARGUMENT', 27), ('NEVER SETTLED', 27)], 510, 260, 7150, 2694.0, 2, 501.36),
    ("paper", [('1949', 31), ('THE SOVIET BOMB', 27)], 510, 260, 7150, 2384.0, 2, 508.56),
    ("photo", "fatman_mockup", 850, None, 7150, 1932.0, -2, 515.03),
    ("paper", [('1,000 TIMES', 27), ('THE HYDROGEN BOMB', 24)], 510, 260, 7150, 1480.0, 2, 523.82),
    ("photo", "sandstone", 509, None, 7150, 975.0, 2, 523.82),
    ("photo", "oppenheimer_house", 850, None, 8100, 389.0, -2, 534.97),
    ("paper", [('THE SCIENTISTS', 27), ('WARNINGS · PETITIONS', 24)], 510, 260, 8100, 808.0, 2, 542.09),
    ("photo", "e_award", 843, None, 8100, 1313.0, 2, 543.32),
    ("paper", [('CLEARANCE REVOKED', 24), ('THE NEXT BOMB', 27)], 510, 260, 8100, 1818.0, 2, 544.94),
    ("paper", [('THE SURVIVORS', 27), ('TELL THE STORY', 27)], 510, 260, 8100, 2128.0, 2, 556.75),
    ("photo", "hall_inside", 850, None, 8100, 2592.5, -2, 556.75),
    ("paper", [('THE NAMES', 31), ('READ ALOUD', 27)], 510, 260, 8100, 3057.0, 2, 573.79),
    ("photo", "cenotaph", 433, None, 8100, 3562.0, 2, 573.79),
    ("photo", "ruins_elevated", 798, None, 8100, 4262.0, -2, 584.74),
    ("paper", [('LESS THAN 5 TONS', 24), ('140,000 DEAD', 27)], 510, 260, 8100, 4767.0, 2, 585.73),
    ("paper", [('ONLY SCALE', 31), ('THE QUESTION', 27)], 510, 260, 8100, 5077.0, 2, 594.41),
    ("photo", "dome_river", 850, None, 8100, 5540.5, 2, 594.41),
    ("paper", [('WHY IT MATTERS', 27), ('STILL HERE', 31)], 510, 260, 9050, 5720.0, 2, 604.19),
    ("photo", "dome_modern_city", 850, None, 9050, 5221.0, -2, 608.06),
    ("photo", "memorial_hall_2017", 850, None, 9050, 4533.0, 2, 617.61),
    ("paper", [('NINE COUNTRIES', 27), ('STILL HERE', 31)], 510, 260, 9050, 4034.0, 2, 618.13),
    ("paper", [('A CLEAR MORNING', 24), ('BEFORE IT CAME', 27)], 510, 260, 9050, 3724.0, 2, 626.77),
    ("photo", "motoyasu_river", 850, None, 9050, 3301.0, -2, 631.67),
    ("paper", [('6 AUGUST 1945', 27), ('NEVER UNCHANGED', 24)], 510, 260, 9050, 2878.0, 2, 642.24),
    ("photo", "dome_south", 850, None, 9050, 2394.5, 2, 648.97),
    ("photo", "hypocenter", 433, None, 9050, 1716.0, 2, 654.56),
]

# ------------------------------------------------------------------ tags ----
# (anchor, text, t0, offset). Anchors sit on place-photo centres, map points
# or board gaps — NEVER inside a paper rect (audit check 19, Ripper rule).
TAGS = [
    ((500, 1125.0), '6 AUGUST 1945 · ONE BOMB', 1.88, (-345.5, 18)),
    ((500, 2831.0), 'BUILT IN SECRET', 24.23, (-221.5, 18)),
    ((500, 3531.0), 'EINSTEIN · SZILARD · 1939', 37.79, (-359.0, 18)),
    ((500, 5400.0), 'THE MANHATTAN PROJECT', 54.85, (-304.0, 18)),
    ((1450, 4855.0), 'LOS ALAMOS · OAK RIDGE · HANFORD', 67.87, (-456.0, 18)),
    ((1450, 2616.0), 'LITTLE BOY · 10 FEET', 88.82, (-290.5, 18)),
    ((1450, 1304.0), 'TRINITY · 16 JULY 1945', 107.80, (-318.0, 18)),
    ((2400, 1658.0), 'POTSDAM · 26 JULY 1945', 125.66, (-318.0, 18)),
    ((2400, 3089.0), 'THE TARGET COMMITTEE', 147.72, (-290.5, 18)),
    ((2400, 4627.0), 'KYOTO SPARED · STIMSON', 158.18, (-318.0, 18)),
    ((3350, 5865.0), '25 JULY 1945 · THE ORDER', 174.59, (-345.5, 18)),
    ((3350, 4545.0), 'TINIAN · THE 509TH', 189.98, (-262.5, 18)),
    ((3350, 2855.0), 'PARSONS · 5 AUGUST', 209.78, (-262.5, 18)),
    ((3350, 1457.0), '02:45 · SIX HOURS NORTH', 223.87, (-331.5, 18)),
    ((4300, 663.0), 'A CLEAR MORNING', 243.07, (-221.5, 18)),
    ((4300, 1981.0), '08:15:17 · FORTY THREE SECONDS', 259.35, (-428.0, 18)),
    ((4300, 4001.0), 'THE FIREBALL', 282.90, (-180.0, 18)),
    ((4300, 5565.0), 'THE MUSHROOM CLOUD', 310.23, (-262.5, 18)),
    ((5250, 5865.0), '4.7 SQUARE MILES', 327.56, (-235.0, 18)),
    ((5250, 4280.0), '70,000–80,000 DEAD', 342.06, (-262.5, 18)),
    ((5250, 2311.0), 'BLACK RAIN', 359.92, (-152.5, 18)),
    ((5250, 979.0), 'HIBAKUSHA', 375.89, (-138.5, 18)),
    ((6200, 1435.0), 'TRUMAN SPEAKS', 394.67, (-194.0, 18)),
    ((6200, 2445.0), 'NAGASAKI · 9 AUGUST', 425.20, (-276.5, 18)),
    ((6200, 4155.0), 'USS MISSOURI · 2 SEPTEMBER', 443.80, (-373.0, 18)),
    ((6200, 5516.0), 'THE A-BOMB DOME · 1996', 459.21, (-318.0, 18)),
    ((7150, 5249.0), 'A MILLION MEN', 482.15, (-194.0, 18)),
    ((7150, 4239.0), 'THE ARGUMENT · NEVER SETTLED', 493.66, (-400.5, 18)),
    ((7150, 2219.0), '1949 · THE SOVIET BOMB', 515.03, (-318.0, 18)),
    ((7150, 1315.0), 'THE HYDROGEN BOMB', 523.82, (-249.0, 18)),
    ((8100, 643.0), 'THE SCIENTISTS', 534.97, (-207.5, 18)),
    ((8100, 1653.0), 'OPPENHEIMER · CLEARANCE REVOKED', 543.32, (-442.0, 18)),
    ((8100, 2892.0), 'THE SURVIVORS', 556.75, (-194.0, 18)),
    ((8100, 3902.0), 'THE NAMES READ ALOUD', 573.79, (-290.5, 18)),
    ((8100, 4602.0), 'LESS THAN 5 TONS · 140,000', 584.74, (-373.0, 18)),
    ((8100, 5839.0), 'ONLY SCALE', 594.41, (-152.5, 18)),
    ((9050, 5555.0), 'WHY IT MATTERS', 608.06, (-207.5, 18)),
    ((9050, 4867.0), 'NINE COUNTRIES', 617.61, (-207.5, 18)),
    ((9050, 3559.0), 'THE PICTURE THAT STAYS', 631.67, (-318.0, 18)),
]

# ---------------------------------------------------------------- stamps ----
# (text, centre, rot, t0, t1). All KILLED, on place photos only.
STAMPS = [
    ("KILLED", (5250, 3959.5), -12, 348.04, None),
    ("KILLED", (8100, 4262.0), -12, 586.25, None),
]
SHAKE_TIMES = (348.04, 586.25)

# ------------------------------------------------- paper-metric measurement --
# Calibrated against the Ripper's known marks (must reproduce them exactly):
#   underline "FOUR PENCE" ((2111.0,1128.1),(2374.8,1128.1))
#   X "OSTROG" ((3575.8,3308.0),74.8,22.3) ; X "SOLVED" ((3727.9,3310.0),82.0,24.8)
# make_paper geometry: text starts at card-relative (36*R, 40*R) px; lines
# step sz*R*1.7; card image = paper + 50*R pad each side; R = 2.
R = 2.0
def _font(sz_world):
    return ImageFont.truetype(FONT, int(sz_world * R))
def paper_top(cy, hworld):
    return cy - (hworld + 100) / 2 + 50
def line_top(cy, hworld, lines, i):
    y = paper_top(cy, hworld) + 40
    for j in range(i):
        y += lines[j][1] * 1.7
    return y
def text_x(cx, wworld):
    return cx - wworld / 2 + 36
def measure_underline(card, line_i, word, prefix=""):
    # card = (kind, lines, w, h, cx, cy, rot, t0)
    _, lines, w, h, cx, cy, _, _ = card
    sz = lines[line_i][1]
    f = _font(sz)
    x0 = text_x(cx, w) + f.getlength(prefix) / R
    x1 = x0 + f.getlength(word) / R
    y = line_top(cy, h, lines, line_i) + sz * 1.18
    return ((round(x0, 1), round(y, 1)), (round(x1, 1), round(y, 1)))
def measure_x(card, line_i, word, prefix=""):
    _, lines, w, h, cx, cy, _, _ = card
    sz = lines[line_i][1]
    f = _font(sz)
    x0 = text_x(cx, w) + f.getlength(prefix) / R
    cxw = x0 + f.getlength(word) / (2 * R)
    cyw = line_top(cy, h, lines, line_i) + sz / 2
    hw = f.getlength(word) / (2 * R) + 10
    hh = round(sz * 0.62, 1)
    return ((round(cxw, 1), round(cyw, 1)), round(hw, 1), round(hh, 1))

def _find_card(pred):
    for c in CARDS:
        if pred(c):
            return c
    raise ValueError("card not found")

# Calibration: reproduce the Ripper's marks from the Ripper's own cards.
def calibrate():
    ripper_fourpence = ("paper", [("A BED FOR THE NIGHT", 36), ("FOUR PENCE", 44)], 550, 350, 2350, 1150, -2, 26.62)
    assert measure_underline(ripper_fourpence, 1, "FOUR PENCE") == ((2111.0, 1128.1), (2374.8, 1128.1)), measure_underline(ripper_fourpence, 1, "FOUR PENCE")
    ripper_ostrog = ("paper", [("OSTROG \u2014 IN FRANCE", 36)], 550, 300, 3750, 3400, -2, 558.20)
    assert measure_x(ripper_ostrog, 0, "OSTROG") == ((3575.8, 3308.0), 74.8, 22.3), measure_x(ripper_ostrog, 0, "OSTROG")
    ripper_solved = ("paper", [("CASE SOLVED?", 40)], 500, 300, 3750, 3400, -2, 613.07)
    assert measure_x(ripper_solved, 0, "SOLVED", prefix="CASE ") == ((3727.9, 3310.0), 82.0, 24.8), measure_x(ripper_solved, 0, "SOLVED", prefix="CASE ")
    print("calibration: Ripper underline + 2 X-marks reproduced exactly")

# Hiroshima marks, measured off the cards above (computed by this script's
# measure functions, calibrated against the Ripper's marks).
def build_marks():
    c_130k = _find_card(lambda c: c[0] == "paper" and any(t == "130,000 PEOPLE" for t, _ in c[1]))
    c_40kft = _find_card(lambda c: c[0] == "paper" and any(t == "40,000 FEET" for t, _ in c[1]))
    c_70k = _find_card(lambda c: c[0] == "paper" and any(t == "70,000–80,000" for t, _ in c[1]))
    c_140k = _find_card(lambda c: c[0] == "paper" and any(t == "140,000 DEAD" for t, _ in c[1]))
    u1 = measure_underline(c_130k, 1, "130,000 PEOPLE")
    u2 = measure_underline(c_40kft, 0, "40,000 FEET")
    u3 = measure_underline(c_70k, 0, "70,000–80,000")
    u4 = measure_underline(c_140k, 1, "140,000 DEAD")
    # No X in this film (no disputed claim needs one).
    # U1-U4 draw at their card landings (the spoken number IS the landing word).
    xmarks = []
    underlines = [(u1[0], u1[1], c_130k[7], 0.5), (u2[0], u2[1], c_40kft[7], 0.5),
                  (u3[0], u3[1], c_70k[7], 0.5), (u4[0], u4[1], c_140k[7], 0.5)]
    return xmarks, underlines

# No pasted map in this film (Hiroshima: the maps are photo cards). No pins, no route.
# Red ropes (gate i, rope graph — hub-and-spoke tree, STRAIGHT
# per the user reference) and red ovals (gate l) below.
PINS = []
ROUTES = []
ELLS = [((500, 785.0), 184, 217, 1.88, 0.8), ((500, 3191.0), 169, 217, 37.79, 0.8), ((500, 5060.0), 170, 217, 54.85, 0.8), ((1450, 5525.0), 175, 217, 59.38, 0.8), ((1450, 2320.0), 283, 187, 88.82, 0.8), ((2400, 436.5), 283, 191, 112.24, 0.8), ((2400, 2018.0), 173, 217, 127.04, 0.8), ((2400, 3449.0), 254, 217, 152.01, 0.8), ((2400, 4987.0), 150, 217, 161.53, 0.8), ((3350, 3518.5), 283, 212, 201.27, 0.8), ((4300, 1641.0), 173, 217, 259.35, 0.8), ((4300, 2651.0), 144, 217, 263.68, 0.8), ((4300, 4361.0), 181, 217, 289.15, 0.8), ((6200, 2105.0), 181, 217, 425.2, 0.8), ((6200, 2805.0), 181, 217, 434.03, 0.8), ((6200, 3815.0), 277, 217, 443.8, 0.8), ((7150, 5567.0), 283, 189, 473.54, 0.8)]

LINES = [((500, 785.0), (500, 1485.0), 11.97, 1.0, 'spoke'), ((500, 785.0), (500, 2493.0), 24.23, 1.0, 'spoke'), ((500, 785.0), (500, 3191.0), 37.79, 1.0, 'spoke'), ((500, 785.0), (500, 4125.5), 38.86, 1.0, 'spoke'), ((500, 785.0), (500, 5060.0), 54.85, 1.0, 'spoke'), ((500, 785.0), (1450, 5525.0), 59.38, 1.0, 'spoke'), ((500, 785.0), (1450, 4560.0), 67.87, 1.0, 'spoke'), ((500, 785.0), (1450, 3905.0), 74.26, 1.0, 'spoke'), ((500, 785.0), (1450, 3245.5), 78.57, 1.0, 'spoke'), ((500, 785.0), (1450, 2320.0), 88.82, 1.0, 'spoke'), ((500, 785.0), (1450, 1664.0), 94.67, 1.0, 'spoke'), ((500, 785.0), (1450, 964.0), 107.8, 1.0, 'spoke'), ((500, 785.0), (2400, 436.5), 112.24, 1.0, 'spoke'), ((500, 785.0), (2400, 1363.0), 125.66, 1.0, 'spoke'), ((500, 785.0), (2400, 2018.0), 127.04, 1.0, 'spoke'), ((500, 785.0), (2400, 2888.5), 147.72, 1.0, 'spoke'), ((500, 785.0), (2400, 3449.0), 152.01, 1.0, 'spoke'), ((500, 785.0), (2400, 4373.0), 158.18, 1.0, 'spoke'), ((500, 785.0), (2400, 4987.0), 161.53, 1.0, 'spoke'), ((3350, 5525.0), (3350, 1302.5), 174.59, 1.0, 'spoke'), ((3350, 4208.5), (3350, 1302.5), 189.98, 1.0, 'spoke'), ((3350, 3518.5), (3350, 1302.5), 201.27, 1.0, 'spoke'), ((3350, 2516.0), (3350, 1302.5), 209.78, 1.0, 'spoke'), ((3350, 1817.0), (3350, 1302.5), 212.09, 1.0, 'spoke'), ((3350, 1302.5), (4300, 399.0), 243.07, 1.0, 'spoke'), ((3350, 1302.5), (4300, 982.0), 251.0, 1.0, 'spoke'), ((3350, 1302.5), (4300, 1641.0), 259.35, 1.0, 'spoke'), ((3350, 1302.5), (4300, 2651.0), 263.68, 1.0, 'spoke'), ((3350, 1302.5), (4300, 3661.0), 282.9, 1.0, 'spoke'), ((3350, 1302.5), (4300, 4361.0), 289.15, 1.0, 'spoke'), ((3350, 1302.5), (4300, 5298.0), 310.23, 1.0, 'spoke'), ((3350, 1302.5), (5250, 5533.5), 327.56, 1.0, 'spoke'), ((3350, 1302.5), (5250, 4586.0), 335.43, 1.0, 'spoke'), ((3350, 1302.5), (5250, 3959.5), 342.06, 1.0, 'spoke'), ((3350, 1302.5), (5250, 3285.0), 342.34, 1.0, 'spoke'), ((5250, 1971.0), (6200, 2105.0), 359.92, 1.0, 'spoke'), ((5250, 1305.0), (6200, 2105.0), 372.92, 1.0, 'spoke'), ((5250, 645.0), (6200, 2105.0), 375.89, 1.0, 'spoke'), ((6200, 1095.0), (6200, 2105.0), 394.67, 1.0, 'spoke'), ((6200, 2105.0), (6200, 2805.0), 434.03, 1.0, 'spoke'), ((6200, 2105.0), (6200, 3815.0), 443.8, 1.0, 'spoke'), ((6200, 2105.0), (6200, 4495.5), 446.4, 1.0, 'spoke'), ((6200, 2105.0), (6200, 5176.0), 459.21, 1.0, 'spoke'), ((6200, 2105.0), (7150, 5567.0), 473.54, 1.0, 'spoke'), ((6200, 2105.0), (7150, 4909.0), 482.15, 1.0, 'spoke'), ((6200, 2105.0), (7150, 3899.0), 493.66, 1.0, 'spoke'), ((6200, 2105.0), (7150, 3199.0), 496.31, 1.0, 'spoke'), ((6200, 2105.0), (7150, 1932.0), 515.03, 1.0, 'spoke'), ((6200, 2105.0), (7150, 975.0), 523.82, 1.0, 'spoke'), ((8100, 389.0), (9050, 2394.5), 534.97, 1.0, 'spoke'), ((8100, 1313.0), (9050, 2394.5), 543.32, 1.0, 'spoke'), ((8100, 2592.5), (9050, 2394.5), 556.75, 1.0, 'spoke'), ((8100, 3562.0), (9050, 2394.5), 573.79, 1.0, 'spoke'), ((8100, 4262.0), (9050, 2394.5), 584.74, 1.0, 'spoke'), ((8100, 5540.5), (9050, 2394.5), 594.41, 1.0, 'spoke'), ((9050, 5221.0), (9050, 2394.5), 608.06, 1.0, 'spoke'), ((9050, 4533.0), (9050, 2394.5), 617.61, 1.0, 'spoke'), ((9050, 3301.0), (9050, 2394.5), 631.67, 1.0, 'spoke'), ((9050, 2394.5), (9050, 1716.0), 654.56, 1.0, 'spoke'), ((500, 785.0), (3350, 1302.5), 222.87, 1.0, 'rail'), ((3350, 1302.5), (6200, 2105.0), 424.2, 1.0, 'rail'), ((6200, 2105.0), (9050, 2394.5), 647.97, 1.0, 'rail')]


CHAPTER_CARDS = [(0.0, 3.0, "THE PROJECT", "THE PROJECT · 1939–1945"),
                 (173.80, 176.80, "THE MISSION", "THE MISSION · JULY–AUGUST 1945"),
                 (359.63, 362.63, "THE COST", "THE COST · AUGUST–SEPTEMBER 1945"),
                 (534.62, 537.62, "THE LEGACY", "THE LEGACY · 1945–TODAY")]
DUR = 660.68
REVEAL_T = 647.60
TITLE_T = 655.50
THESIS_T0, THESIS_T1 = 0.0, 0.0  # Thesis is the title card itself
# ("THE BLOODIEST BATTLE IN HISTORY. TWO MILLION MEN. ONE CITY."); the L40 paper ("THE RIVER
# IN WINTER") lands at 607.78, 9.2s BEFORE the title card starts (655.50) — fully visible before the title.
# Disabled here (THESIS_T0 == THESIS_T1 == 0.0) because the title does the job.

IMG = {
    "aerial_after": "aerial_after.jpg",
    "aioi_aiming": "aioi_aiming.png",
    "aioi_prewar": "aioi_prewar.jpg",
    "atomic_bombing_japan": "atomic_bombing_japan.jpg",
    "blackrain_painting": "blackrain_painting.jpg",
    "calutron": "calutron.jpg",
    "cenotaph": "cenotaph.jpg",
    "dome_1945": "dome_1945.jpg",
    "dome_modern": "dome_modern.jpg",
    "dome_modern_city": "dome_modern_city.jpg",
    "dome_river": "dome_river.jpg",
    "dome_south": "dome_south.jpg",
    "e_award": "e_award.jpg",
    "einstein_letter": "einstein_letter.png",
    "enola_crew": "enola_crew.jpg",
    "enola_pano": "enola_pano.jpg",
    "fatman_mockup": "fatman_mockup.jpg",
    "ferebee_portrait": "ferebee_portrait.jpg",
    "groves_portrait": "groves_portrait.jpg",
    "hall_inside": "hall_inside.jpg",
    "hanford_tplant": "hanford_tplant.jpg",
    "hirohito_announce": "hirohito_announce.jpg",
    "hiroshima_fireball": "hiroshima_fireball.jpg",
    "hiroshima_map1945": "hiroshima_map1945.jpg",
    "hiroshima_street_before": "hiroshima_street_before.jpg",
    "hypocenter": "hypocenter.jpg",
    "kokura_map": "kokura_map.jpg",
    "kyoto_temple": "kyoto_temple.jpg",
    "littleboy_bomb": "littleboy_bomb.jpg",
    "littleboy_loading": "littleboy_loading.jpg",
    "littleboy_pit": "littleboy_pit.jpg",
    "losalamos_d": "losalamos_d.png",
    "memorial_hall": "memorial_hall.jpg",
    "memorial_hall_2017": "memorial_hall_2017.jpg",
    "memorial_mound": "memorial_mound.jpg",
    "missouri_surrender": "missouri_surrender.jpg",
    "motoyasu_river": "motoyasu_river.jpg",
    "mushroom_cloud": "mushroom_cloud.jpg",
    "nagasaki_cloud": "nagasaki_cloud.jpg",
    "oppenheimer_house": "oppenheimer_house.jpg",
    "oppenheimer_portrait": "oppenheimer_portrait.jpg",
    "parsons_loading": "parsons_loading.jpg",
    "potsdam_three": "potsdam_three.png",
    "redcross_hospital": "redcross_hospital.jpg",
    "ruins_aerial": "ruins_aerial.jpg",
    "ruins_elevated": "ruins_elevated.jpg",
    "ruins_hondori": "ruins_hondori.png",
    "ruins_october": "ruins_october.png",
    "sandstone": "sandstone.jpg",
    "shadow_stone": "shadow_stone.png",
    "stimson_portrait": "stimson_portrait.jpg",
    "strike_mosaic": "strike_mosaic.jpg",
    "surrender_document": "surrender_document.jpg",
    "szilard_portrait": "szilard_portrait.jpg",
    "tibbets_crew": "tibbets_crew.jpg",
    "tinian_airfield": "tinian_airfield.jpg",
    "tinian_prep": "tinian_prep.jpg",
    "tram_651": "tram_651.jpg",
    "trinity_ctbto": "trinity_ctbto.jpg",
    "trinity_fireball": "trinity_fireball.jpg",
    "trinity_jumbo": "trinity_jumbo.jpg",
    "truman_kheel": "truman_kheel.jpg",
    "truman_portrait": "truman_portrait.jpg",
}

# ------------------------------------------------------------- camera keys --
# One move key per card-group t0 (groups of cards sharing a t0 get keys 2 s
# apart, in narration order, so each card is in frame at its own t0 — a
# centroid key fails when the two cards are far apart, e.g. L08/L38).
# Drift key 4 s after a group's last key when the next event is far enough.
# No route, no map visit: the maps are photo cards. The camera holds on each
# line's photo, drifts toward its papers, holds the wide cluster, and
# returns to the photo. Chapter starts are line starts (0.00 / 173.80 /
# 359.63 / 534.62), covered by the line photo keys.
GROUP_ORDER = {}
SPECIAL_KEYS = {}
SPECIAL_DRIFT = {}

def _group_key(card):
    return card[0]

K_LIT = [(0.0, 500, 1100.0, 0.75, -2), (1.88, 500, 930.6, 1.0, -2), (3.13, 500.0, 826.0, 0.7, 0), (4.38, 500.0, 721.3, 0.68, -3), (11.97, 500, 1630.6, 1.08, 2), (24.23, 500, 2637.7, 1.0, -2), (25.48, 500.0, 2537.3, 0.7, 0), (26.73, 500.0, 2436.9, 0.63, 2), (27.86, 500.0, 2487.1, 0.6, 0), (28.98, 500.0, 2537.3, 0.65, 0), (30.11, 500.0, 2581.9, 0.73, 0), (31.23, 500, 2637.7, 0.93, 3), (37.79, 500, 3336.6, 1.08, -2), (38.86, 500.0, 3313.5, 1.18, 2), (40.29, 500.0, 3614.0, 0.68, -3), (54.85, 500, 5205.6, 1.0, -2), (56.1, 500.0, 5101.0, 0.7, 0), (57.35, 500.0, 4996.3, 0.68, -3), (59.38, 1450, 5670.6, 1.08, 2), (61.85, 500, 5205.6, 1.08, -2), (67.87, 1450, 4680.0, 1.1, 2), (69.12, 1383.3, 4818.0, 0.78, 0), (70.37, 1450.0, 5011.6, 0.63, -2), (74.26, 1450, 4050.6, 1.08, -3), (78.57, 1450, 3366.4, 1.18, 3), (88.82, 1300, 2290.0, 1.298, -3), (91.32, 1450.0, 2780.8, 0.68, -2), (94.67, 1450, 1809.6, 1.08, 3), (95.67, 1450, 1664.0, 1.18, 0), (95.82, 1450, 2440.0, 1.18, -3), (107.8, 1450.0, 445.2, 1.08, 3), (109.77, 1334.2, 726.9, 0.72, 0), (111.74, 1450.0, 694.2, 0.68, 2), (112.24, 2400, 559.4, 1.18, -2), (113.24, 1450.0, 481.5, 0.63, -3), (116.24, 1450, 1109.6, 1.08, 3), (125.66, 2550, 1183.0, 1.18, -2), (126.16, 2400.0, 1550.0, 1.15, -2), (126.66, 2400, 1363.0, 1.1, 0), (127.04, 2400, 2050.0, 1.08, 2), (128.16, 2400.0, 1215.4, 0.73, -3), (147.72, 2400, 3008.5, 1.18, -2), (150.22, 2796.5, 2371.4, 0.73, -3), (152.01, 2400, 3594.6, 1.08, 2), (154.72, 2400.0, 2877.6, 1.1, -2), (158.18, 2400.0, 4847.8, 1.18, 2), (160.68, 2400.0, 4273.6, 0.68, 3), (161.53, 2400, 5132.6, 1.08, -3), (162.18, 2400.0, 3888.2, 0.55, -2), (165.18, 2400, 4493.0, 1.18, 2), (174.59, 3350, 5670.6, 1.0, -3), (177.09, 3350.0, 4696.4, 0.68, 3), (181.59, 3350, 5670.6, 1.08, 2), (187.0, 3350, 5680.0, 1.08, 0), (189.98, 3500, 4052.6, 0.926, -3), (192.48, 3350.0, 4629.4, 0.63, -2), (201.27, 3350, 3661.2, 1.1, 3), (209.78, 3350, 2661.2, 1.08, -3), (212.09, 3350, 1962.6, 1.08, 3), (212.59, 3350.0, 1693.8, 0.68, -2), (216.78, 3350, 2661.2, 1.08, -3), (223.87, 3500.0, 1643.5, 0.935, 3), (226.37, 3350.0, 880.8, 0.68, -2), (230.87, 3350, 1872.5, 1.02, -3), (239.67, 3350, 1302.5, 1.1, 0), (243.07, 4300, 519.0, 1.18, 3), (245.57, 3380.0, 912.5, 0.63, 2), (250.07, 4300, 519.0, 1.18, 3), (251.0, 4300, 1102.4, 1.18, -2), (259.35, 4300, 1786.6, 1.08, -2), (261.85, 4300.0, 2591.7, 0.68, -3), (263.68, 4300, 2796.6, 1.08, 2), (282.9, 4300, 4156.6, 1.17, -2), (285.4, 4600.0, 3334.3, 0.802, -3), (289.15, 4300, 4506.6, 1.08, 2), (309.73, 4190.5, 5034.4, 1.18, -3), (310.23, 4450, 5100.0, 1.1, -2), (312.73, 4298.7, 4474.1, 0.68, 2), (317.23, 4300, 5418.0, 1.18, 3), (327.56, 5250, 5675.3, 1.1, -2), (328.99, 4984.1, 5636.1, 0.81, 0), (330.42, 5250.0, 5476.2, 0.68, -3), (335.43, 5250, 4706.0, 1.18, 2), (342.06, 5250, 4096.4, 1.14, -2), (342.34, 5250, 3427.9, 1.1, 2), (347.04, 5250, 4079.5, 1.239, -2), (347.54, 5250.0, 3487.9, 0.68, -3), (349.04, 5250.0, 3610.5, 0.68, 3), (359.92, 5550, 1966.6, 0.918, -2), (362.42, 5550.0, 2244.0, 0.802, -3), (366.92, 5250, 2116.6, 1.08, -2), (372.92, 5250, 1432.4, 1.18, 2), (375.89, 5250, 787.9, 1.1, 2), (378.39, 5820.0, 450.6, 0.68, -3), (379.89, 5725.0, 582.5, 0.73, 3), (382.89, 5250, 787.9, 1.1, -2), (394.67, 6200.0, 1613.8, 1.08, 2), (397.17, 6200.0, 270.6, 0.68, -3), (401.67, 6200, 1240.6, 1.08, -2), (425.2, 6200, 2250.6, 1.08, 2), (427.7, 6200.0, 1591.2, 0.63, 3), (434.03, 6200, 2950.6, 1.08, -3), (438.16, 6200.0, 2991.2, 1.02, -0.5), (442.29, 6200.0, 2927.5, 1.18, 2), (443.8, 6200.0, 4333.8, 1.08, 2), (446.3, 6200.0, 3632.0, 0.68, 3), (446.4, 6200, 4632.4, 1.14, -3), (447.8, 6200.0, 3318.4, 0.535, -2), (450.8, 6200, 3960.6, 1.08, 2), (459.21, 6200, 5321.6, 1.08, -3), (466.12, 6503.6, 5447.5, 0.78, -2.5), (467.85, 6222.4, 5553.5, 0.64, 0), (469.58, 6177.8, 5591.4, 0.59, 0), (473.04, 6200.0, 5599.0, 0.63, -2), (473.54, 7150, 5687.0, 1.18, 3), (474.54, 6200.0, 5848.5, 0.501, 2), (477.54, 6200, 5321.6, 1.08, -3), (482.15, 7150, 5054.6, 1.08, 3), (484.65, 7150.0, 4085.1, 0.68, -2), (489.15, 7150, 5054.6, 1.08, -3), (493.66, 7150, 4044.6, 1.08, 3), (496.31, 7150, 3164.2, 1.08, -2), (497.45, 7008.5, 3063.2, 0.75, 0), (498.59, 7034.2, 3055.1, 0.72, 0), (500.86, 7450.0, 2496.0, 0.802, 2), (502.36, 7150.0, 3579.6, 0.68, -3), (515.03, 7150, 2052.0, 1.1, 3), (516.28, 7023.4, 2129.6, 0.81, 0), (517.53, 7150.0, 2390.8, 0.68, -2), (523.82, 7150, 1120.6, 1.08, -3), (525.07, 7046.2, 1114.1, 0.72, 0), (526.32, 7150.0, 1107.6, 0.73, 3), (527.45, 7095.7, 1135.4, 0.68, 0), (528.57, 7041.4, 1163.2, 0.72, 0), (529.7, 7014.4, 1116.5, 0.75, 0), (530.82, 7150, 1120.6, 1.08, 2), (534.97, 8100, 509.0, 1.1, -3), (536.62, 7943.2, 685.8, 0.84, 0), (538.28, 7800.0, 334.7, 0.861, 0.0), (541.59, 8100.0, 760.4, 0.79, 3), (543.32, 8100, 1171.2, 1.08, -2), (545.82, 8100.0, 2137.0, 0.68, 2), (550.32, 8100, 1458.6, 1.08, 3), (556.75, 8100, 2713.4, 1.1, -2), (559.25, 8100.0, 2137.0, 0.68, 2), (563.75, 8100, 2713.4, 1.18, 3), (573.79, 8100, 4057.6, 1.17, -2), (576.29, 8100.0, 3048.6, 0.63, 2), (580.79, 8100, 3707.6, 1.08, 3), (582.76, 8100.0, 3725.9, 1.02, 0), (584.74, 8100.0, 4098.0, 1.08, -2), (585.25, 8100, 4382.0, 1.05, 2), (587.24, 8100.0, 5106.4, 0.68, 2), (591.74, 8100, 4407.6, 1.08, 3), (594.41, 8100, 5660.5, 1.18, -2), (596.91, 8100.0, 5106.4, 0.68, 2), (601.41, 8100, 5660.5, 1.18, 3), (608.06, 9050.0, 4711.8, 1.1, -2), (610.56, 9050.0, 5640.4, 0.68, 2), (612.81, 8773.7, 5502.1, 0.75, 0), (613.93, 8721.8, 5433.0, 0.85, 0), (615.06, 9050, 5363.9, 1.1, 3), (617.61, 9050, 4675.9, 1.1, -2), (620.11, 9050.0, 4013.6, 0.63, 2), (624.61, 9050, 4675.9, 1.1, 3), (631.67, 9050, 3421.0, 1.1, -2), (632.92, 8977.1, 3446.2, 1.18, 0), (634.17, 9050.0, 3171.3, 0.578, 2), (636.42, 8959.0, 3446.2, 1.18, 0), (638.67, 9050, 3421.0, 1.1, 3), (647.6, 9050, 2514.5, 1.05, 2), (652.3, 5400, 3000, 0.178, 0), (653.9, 5550, 3000, 0.16, 0), (655.5, 5400, 3000, 0.178, 0), (660.68, 5400, 3000, 0.178, 0)]

def build_K():
    # Photo-led camera (Hiroshima v2): keys are precomputed in
    # make_gen_apollo.py from the v2 card plan + line spans (see K_LIT).
    # Per line: photo hold (up to 1.18) -> drift toward papers (0.68) -> wide
    # cluster hold (0.68, photo + papers together) -> return to photo.
    # Reveal at 647.60, zoom-out at 652.30, title at 655.50.
    return [tuple(k) for k in K_LIT]

# ------------------------------------------------------- tag auto-repair --
def _cam(K, t):
    # mirror of the engine cam()
    def ease(x):
        x = max(0, min(1, x)); return 4*x*x*x if x < .5 else 1 - (-2*x+2)**3/2
    for i in range(len(K)-1):
        a, b = K[i], K[i+1]
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            z = math.exp(math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u)
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, z, a[4]+(b[4]-a[4])*u)
    return K[-1][1:]

def _to_screen(p, C):
    cx, cy, z, r = C; a = math.radians(-r)
    x, y = (p[0]-cx)*z, (p[1]-cy)*z
    return (x*math.cos(a) - y*math.sin(a) + 960, x*math.sin(a) + y*math.cos(a) + 540)

def fix_tags(K):
    """Mirror audit checks 18 (tag box in frame at t0+0.4) and 19 (anchor
    clear of every paper rect). Any tag that fails gets the nearest anchor
    + offset that passes both; fail loudly if none exists."""
    global TAGS
    fm = ImageFont.truetype(FONT, 46)
    paper_rects = []
    for kind, content, w, h, cx, cy, rot, t0 in CARDS:
        if kind == "paper":
            paper_rects.append((cx-w/2, cy-h/2, cx+w/2, cy+h/2))
    # All thirty-one height-capped photos are height-capped at 650 (PHOTO_H_MAX), so h=650
    # is exact here (the CARDS tuples carry h=None for photos).
    for kind, content, w, h, cx, cy, rot, t0 in CARDS:
        if kind == "photo" and content in {"aerial_after", "aioi_aiming", "blackrain_painting", "calutron", "cenotaph", "dome_1945", "e_award", "ferebee_portrait", "groves_portrait", "hirohito_announce", "hiroshima_fireball", "hiroshima_map1945", "hypocenter", "kokura_map", "littleboy_pit", "missouri_surrender", "mushroom_cloud", "nagasaki_cloud", "oppenheimer_portrait", "parsons_loading", "ruins_aerial", "ruins_elevated", "sandstone", "shadow_stone", "stimson_portrait", "szilard_portrait", "tinian_prep", "trinity_ctbto", "trinity_jumbo", "truman_kheel", "truman_portrait"}:
            paper_rects.append((cx-w/2, cy-325, cx+w/2, cy+325))
    def anchor_ok(a):
        return not any(x0-10 <= a[0] <= x1+10 and y0-10 <= a[1] <= y1+10
                       for x0, y0, x1, y1 in paper_rects)
    def box_ok(a, txt, t0, off):
        # (Cannae fix B) tag box clear of the caption band (y 745-825) at
        # every sample while the tag is visible, not just at t0+0.4.
        # Full-frame is required only at t0+0.4 (check 18) and at
        # mid-typing (check 29); later samples only fail on a VISIBLE
        # box intersecting the band (check 37) — a tag whose camera has
        # moved on flies off frame and is skipped, not failed.
        tw = fm.getbbox(txt + "_")[2]
        _mid = (len(txt) / 8.0) / 2
        # Sample every 0.5s over [t0, t0+7] like the audit's check 37 (the
        # coarse 1.5/3.0/5.0/6.5 set let the tag drift through the band
        # between samples). Strict (full-frame) only at 0.4 and _mid.
        for _dt in sorted(set([0.4, _mid] + [0.5 * _i for _i in range(15)])):
            C = _cam(K, t0+_dt)
            p = _to_screen(a, C); q = (p[0]+off[0], p[1]+off[1])
            x0, y0, x1, y1 = q[0]-10, q[1]-4, q[0]+tw+10, q[1]+64
            _vis = not (x1 <= 0 or x0 >= 1920 or y1 <= 0 or y0 >= 1080)
            if _dt in (0.4, _mid):
                if not (0 <= x0 and x1 <= 1920 and 0 <= y0 and y1 <= 1080):
                    return False
            if _vis and y1 > 745 and y0 < 825:
                return False
        return True
    OFFSETS = [(190,250),(-350,250),(190,-170),(-350,-170),(40,40),(40,250),(-350,40),(190,40),(40,-35),(-350,-35),(190,-35),(-350,80),(40,80),(190,80),(-350,120),(40,120),(190,120),(-350,-350),(40,-350)]
    fixed = []
    new_tags = []
    for anchor, txt, t0, off in TAGS:
        if anchor_ok(anchor) and box_ok(anchor, txt, t0, off):
            new_tags.append((anchor, txt, t0, off)); continue
        C = _cam(K, t0+0.4)
        cands = []
        for rad in range(0, 1250, 50):
            for dx, dy in ((rad,0),(-rad,0),(0,rad),(0,-rad),(rad,rad),(rad,-rad),(-rad,rad),(-rad,-rad)):
                cands.append((anchor[0]+dx, anchor[1]+dy))
        for f in (0.25, 0.5, 0.75, 1.0):
            cands.append((round(anchor[0]+(C[0]-anchor[0])*f), round(anchor[1]+(C[1]-anchor[1])*f)))
        found = None
        for a in cands:
            if not anchor_ok(a): continue
            for o in OFFSETS:
                if box_ok(a, txt, t0, o):
                    found = (a, o); break
            if found: break
        if not found:
            raise SystemExit(f"fix_tags: no anchor+offset fixes tag {txt!r} t0={t0}")
        fixed.append((txt, anchor, off, found[0], found[1]))
        new_tags.append((found[0], txt, t0, found[1]))
    TAGS = new_tags
    for txt, a0, o0, a1, o1 in fixed:
        print(f"fix_tags: {txt!r} anchor {a0}{o0} -> {a1}{o1}")
    print(f"fix_tags: {len(fixed)} tag(s) moved, {len(TAGS)-len(fixed)} already passing")

# ------------------------------------------------------- board generation --
BOARD_DOCSTRING = '''"""Hiroshima — board engine (video #17 of 50).

A noir evidence-board documentary long (ProvenTube/Kaz grammar): near-black
board, real black-and-white photos + papers pinned in thin cream frames,
small white mono capitals on black bars, red reserved for emphasis.

Cards: photo-led. Each line's first card is a photo; the camera holds on
the photo, drifts toward its papers, holds the wide cluster (photo +
papers together) and returns to the photo. The board is the film.

Years: every calendar year the narration mentions gets a big bold serif
year on screen at the spoken moment (YEAR_CARDS, screen overlays).
Numbers on screen match the narration exactly: the 70,000–80,000 day-one
dead is "the figure most often given" (disputed — flagged on the L20 paper);
the 140,000 toll is "by the end of 1945" (an estimate — flagged on the L35
paper); the invasion-casualty debate is presented as the argument it remains
(FACT-NOTES.md). All other figures are verified in FACT-NOTES.md
(130,000 people, 10 feet, 9,700 pounds, 64 kilograms, 15 kilotons,
40,000 feet, 4.7 square miles, 9 countries).

Stamps: 2 KILLED stamps on place photos only (ruins_october L20, ruins_elevated L35); no bodies, no gore — ever.
Marks: no red X (no disputed claim needs one); four red
underlines on the big spoken sums (L4 "130,000 PEOPLE"; L18 "40,000 FEET";
L20 "70,000–80,000"; L35 "140,000 DEAD").

Tags: typewriter labels (Courier Prime Bold 46) typing at 8 chars/s with
a blinking cursor, landing on the narration beat.

The film is the voice timeline (660.68 s, 19,820 frames): no
warning/disclaimer cards, chapters are screen overlays, thesis disabled,
title at 655.50, reveal zoom-out at 652.30.
"""
'''

def _fmt_lines(lines):
    return "[" + ", ".join("(%s, %d)" % (repr(t), s) for t, s in lines) + "]"

def emit_build(xmarks, underlines):
    out = ["def build():",
           "    # ---- CH 1 THE PROJECT: board (photos + papers only, 10800x6000) ----"]
    ch = 1
    for kind, content, w, h, cx, cy, rot, t0 in CARDS:
        nc = 1 if cx < 2650 and cy < 1950 else (2 if cx >= 2750 and cy < 1950 else
                                                (3 if cx < 1750 else (4 if cx < 3450 else 5)))
        if nc != ch:
            ch = nc
            out.append(f"    # ---- CH {ch} ----")
        if kind == "photo":
            out.append(f'    add(make_card(IMG["{content}"], {w}), {cx}, {cy}, {rot}, {t0:.2f})')
        else:
            out.append(f'    add(make_paper({_fmt_lines(content)}, {w}, {h}), {cx}, {cy}, {rot}, {t0:.2f})')
    out.append("    # 2 KILLED stamps on place photos (ruins_october, ruins_elevated), never bodies — see STAMPS.")
    out.append("    # (Hiroshima: two stamps for the dead — the ruined city, the toll.)")
    out.append("    return [")
    for txt, c, rot, t0, t1 in STAMPS:
        out.append(f'            (make_stamp("{txt}"), {c}, {rot}, {t0:.2f}, {t1 if t1 is None else "%.2f" % t1}),')
    out.append("           ]")
    return "\n".join(out)

def emit_K(K):
    lines = ["K = ["]
    for t, cx, cy, z, r in K:
        lines.append(f"     ({t:.2f}, {cx}, {cy}, {z:.2f}, {r}),")
    lines.append("    ]")
    return "\n".join(lines)

def emit_TAGS():
    lines = ["TAGS = ["]
    for anchor, txt, t0, off in TAGS:
        lines.append(f"        ({anchor}, {txt!r}, {t0:.2f}, {off}),")
    lines.append("       ]")
    return "\n".join(lines)

# ---- Hiroshima board-engine extras (five-rule engineering) ----
# Tag typing: Courier Prime Bold 46, typing at 8 chars/s, cursor blinks
# while typing and for 5 s after; tag bar 64 px tall. No map: both map
# paste blocks leave build_bg. Year cards: Kaz YEAR_CARD screen overlays
# (YEAR_CARDS), drawn by the replacement screen_overlays below.
YEAR_CARDS = [('1945', 2.42, 3.2, 'TR'), ('1939', 34.08, 3.2, 'TR'), ('1945', 60.66, 3.2, 'TR'), ('1945', 105.39, 3.2, 'TR'), ('1945', 352.33, 3.2, 'TR'), ('1996', 468.74, 3.2, 'TR'), ('1945', 642.84, 3.2, 'TR')]
SCREEN_OVERLAYS_NEW = '''def screen_overlays(img, t):
    # Chapter cards: 3 s each, serif title + mono sub, 45% dim, fade .6 s.
    # Year cards: big bold serif year at the spoken moment (YEAR_CARDS),
    # fixed position for its whole duration (top, y=120, 170 pt), white
    # on a black bar, red rule underneath, alpha ramp in/out .4 s.
    # Title at 655.50.
    out = img
    for (c0, c1, title, sub) in CHAPTER_CARDS:
        if c0 <= t < c1:
            a = ss((t-c0)/.6) * (1-ss((t-(c1-.6))/.6))
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(115*a)))
            al = int(255*a)
            text_center(d, 420, title, font(SERIF, 92), (242, 238, 228, al))
            text_center(d, 560, sub, font(MONO, 30), (208, 49, 45, al))
            out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).astype(np.float32)
    for (ys, yt0, ydur, ypos) in YEAR_CARDS:
        if yt0 <= t < yt0 + ydur:
            a = ss((t-yt0)/.4) * (1-ss((t-(yt0+ydur-0.4))/.4))
            # (Hiroshima) per-card position (gate h): 'TC' top-centre
            # (default), 'TR' top-right, 'BC' bottom-centre (yy=850).
            # Geometry: all TR initially; corrected per card after the
            # geo run (geo_year_cards.py, 5 samples per card).
            ysize = 170
            yy = 850 if ypos == 'BC' else 120
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
            al = int(255*a)
            f = font(SERIF, ysize)
            w = f.getbbox(ys)[2]
            _x0 = W - w - 60 if ypos == 'TR' else (W - w) / 2
            d.rectangle([(_x0-40, yy-20), (_x0+w+40, yy+ysize+40)], fill=(10, 10, 10, int(160*a)))
            d.text((_x0, yy), ys, font=f, fill=(242, 238, 228, al))
            d.line([(_x0, yy+ysize+20), (_x0+w, yy+ysize+20)], fill=RED+(al,), width=6)
            out = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR).astype(np.float32)
            break
    if t >= TITLE_T:
        a = ss((t-TITLE_T)/1.2)
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        # TITLE DIM (Hiroshima fix A — Enron/Ghosn lesson): the title MUST sit
        # over a DIMMED board. 178 alpha let the red ropes show through
        # the title letters ("DESTROYED ITS WORKERS PENSIONS" had a rope
        # through it on Enron). 225 alpha leaves the board at ~12%, so no
        # rope can read through the title text. Verified in proof pixels.
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))
        # TITLE PANEL (Hiroshima fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        # TITLE PANEL (Hiroshima fix C): dimming alone is NOT enough —
        # Ropes crossed the red title letters through the
        # 225 dim. An OPAQUE panel behind the title text block means
        # no rope can ever read through the letters, whatever its route.
        # (v3, 2026-11-30) the panel is opaque from TITLE_T itself
        # (alpha 255, NOT ramped with the text): during the 1.2 s
        # title fade-in the panel must already hide the ropes, or
        # they read through the faint letters. Only the TEXT fades.
        d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))
        al = int(255*a)
        text_center(d, 300, "THE DAY THE WORLD", font(SERIF, 96), RED+(al,))
        text_center(d, 420, "CHANGED FOREVER", font(SERIF, 96), RED+(al,))
        text_center(d, 540, "AUGUST 6, 1945", font(SERIF, 96), RED+(al,))\n        
        o = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        fade = 1 - ss((t-658.66)/.6)
        return (o * fade).astype(np.uint8)
    return np.clip(out, 0, 255).astype(np.uint8)

'''

def titanic_board_extras(src):
    # tag engine: bigger type, slower typing, blinking cursor, taller bar
    assert "    fm = font(MONO, 30)" in src
    src = src.replace("    fm = font(MONO, 30)", "    fm = font(MONO, 46)")
    assert "int((t-t0)*22)" in src
    src = src.replace("int((t-t0)*22)", "int((t-t0)*8)")
    assert 'if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 3: s += "_"' in src
    src = src.replace('if n < len(txt) or int(t*2.5) % 2 == 0 and t-t0 < 3: s += "_"',
                      'if n < len(txt) or (t - t0 < 5 and int((t - t0) * 2) % 2 == 0): s += "_"')
    assert "d.line([p, (q[0], q[1]+22)], fill=RED+(LA,), width=2)" in src
    src = src.replace("d.line([p, (q[0], q[1]+22)], fill=RED+(LA,), width=2)",
                      "d.line([p, (q[0], q[1]+30)], fill=RED+(LA,), width=2)")
    assert "d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+44], fill=(14, 14, 14, LA))" in src
    src = src.replace("d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+44], fill=(14, 14, 14, LA))",
                      "d.rectangle([q[0]-10, q[1]-4, q[0]+tw+10, q[1]+64], fill=(48, 44, 38, LA), outline=(216, 200, 170, LA), width=2)")
    # v5 TAG BAR CONTRAST (Jack Ma v3 lesson): the old bar fill (14,14,14)
    # is invisible against the board (16,13,11) — tags read as bare
    # floating white text, not pinned labels. Lighter bar (48,44,38) +
    # cream outline (216,200,170) so the tag reads as a label. Typing /
    # cursor behaviour is unchanged (46 pt, 8 chars/s, blinking cursor).
    # v5 REVEAL FIX (Jack Ma v3 lesson — O.J. v2 pile-up class): the base
    # engine forces EVERY tag back to full opacity at REVEAL_T, so all 39
    # tags return at 647.60 and overlap each other running off the edges
    # at reveal zoom. DELETE that line: tags fade 7 s after their own t0
    # (life = 1 - ss((t-t0-7)/.5)) and NEVER return — the reveal shows
    # the board clean (ropes + photos only).
    assert "        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))" in src
    src = src.replace("        if t > REVEAL_T: life = max(life, ss((t-REVEAL_T)/.6))",
                      "        # (v5) tags fade 7 s after their own t0 and NEVER return — reveal-return deleted")
    src = src.replace("# network reveal: every tag returns (L40 start)",
                      "# reveal zoom-out (L40 start); tags fade 7s after t0, never return")
    # no map: remove both map paste blocks from build_bg (the map
    # comments were already rep'd to no-map notes at gen level, so the
    # block starts at the new marker below).
    _a = src.index("    # The maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38) — no pasted map.")
    _b = src.index("    # faint grid")
    src = src[:_a] + "    # Maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38), not a pasted map.\n" + src[_b:]
    # chapter region panels: Ripper background rectangles (the cream CH 2
    # panel is a huge blank lined paper that dominates early frames and
    # clashes with the dark-board Kaz/ProvenTube look — proof f120/f195/
    # f1099). Cannae's cards sit on the dark board; remove the panels so
    # the board is uniformly near-black.
    _a = src.index("    # ---- chapter region panels (BGR) ----")
    _b = src.index("    return bg", _a)
    src = src[:_a] + src[_b:]
    # map aliases point at a real file (never loaded — the paste code is gone)
    src = src.replace('"china_map.png"', '"hiroshima_map_1942.jpg"')
    # year cards: emit the YEAR_CARDS list after the thesis constants
    assert "THESIS_T0, THESIS_T1 = 0.0, 0.0" in src
    src = src.replace("THESIS_T0, THESIS_T1 = 0.0, 0.0",
                      "THESIS_T0, THESIS_T1 = 0.0, 0.0\nYEAR_CARDS = " + repr(YEAR_CARDS), 1)
    # red ropes: STRAIGHT (user reference 2026-11-29 ~03:15 PST —
    # board-plan-reference.jpg shows straight ropes in a hub-and-spoke
    # tree, pins at every connection, ropes barely crossing). This
    # supersedes the skill's "sagging catenary, never a straight line"
    # for this board style: the user's own reference is straight. The
    # rope draws progressively A->B on the narration beat; the pins
    # (red dots) sit at both endpoints from the start.
    _lines_old = """    for A_, B_, t0, du, kind in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u + math.sin(u*math.pi)*25*z)
        d.line([a, b], fill=RED+(230,), width=max(2, int(4*z)))
        for p in (a, b): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))"""
    _lines_new = """    for A_, B_, t0, du, kind in LINES:
        if t < t0: continue
        u = ease((t-t0)/du); a = to_screen(A_, C); b0 = to_screen(B_, C)
        b = (a[0]+(b0[0]-a[0])*u, a[1]+(b0[1]-a[1])*u)
        d.line([a, b], fill=RED+(230,), width=max(8, int(12*z)))
        for p in (a, b0): d.ellipse([p[0]-7, p[1]-7, p[0]+7, p[1]+7], fill=RED+(255,))"""
    assert _lines_old in src, "LINES draw block not found in board engine"
    src = src.replace(_lines_old, _lines_new)
    # NO RGB SPLIT on stamp slams (Cannae — Spartacus v3 lesson): the base
    # engine rolls the R/B channels +/-10px for 0.2s per slam (a
    # whole-frame chromatic aberration, verified as a glitch in O.J. v2).
    # The stamp slam keeps ONLY the small positional shake above it.
    _rgb_old = """        f = frame.astype(np.float32)
        for st in SHAKE_TIMES:  # RGB split on each stamp slam
            if st < t < st+.2:
                k = 1-(t-st)/.2
                f[..., 2] = np.roll(f[..., 2], int(10*k), axis=1); f[..., 0] = np.roll(f[..., 0], -int(10*k), axis=1)
"""
    assert _rgb_old in src, "RGB-split block not found in board engine"
    src = src.replace(_rgb_old, """        f = frame.astype(np.float32)
        # (Hiroshima) NO RGB split on stamp slams (positional shake only).
""")
    # screen overlays: replace the whole function with the year-aware one
    _a = src.index("def screen_overlays(img, t):")
    _b = src.index("def build():", _a)
    src = src[:_a] + SCREEN_OVERLAYS_NEW + "\n" + src[_b:]
    return src

def build_board_engine():
    src = open(os.path.join(JACK, "board_engine.py")).read()
    xmarks, underlines = build_marks()
    K = build_K()
    fix_tags(K)
    # 1. docstring
    src = re.sub(r'^""".*?"""', BOARD_DOCSTRING, src, count=1, flags=re.S)
    # 2. IMG dict + aliases (index-based splice: the dict has nested
    # brackets, so a regex would over-match)
    _a = src.index('IMG = {k: os.path.join(BASE, "assets", v) for k, v in dict(')
    _b = src.index('IMG["dc_map"] = os.path.join(BASE, "assets", "booth_map.jpg")')
    _b = src.index("\n", _b) + 1
    img_lines = ["IMG = {k: os.path.join(BASE, \"assets\", v) for k, v in dict("]
    items = sorted(IMG.items())
    for i, (k, v) in enumerate(items):
        comma = "," if i < len(items) - 1 else ""
        img_lines.append(f'    {k}="{v}"{comma}')
    img_lines.append("    ).items()}")
    img_lines.append('IMG["us_map"] = os.path.join(BASE, "assets", "china_map.png")')
    img_lines.append('IMG["dc_map"] = os.path.join(BASE, "assets", "china_map.png")')
    src = src[:_a] + "\n".join(img_lines) + "\n" + src[_b:]
    # 3. DUR
    src = src.replace('DUR = 689.28  # 20,678 frames; voice 679.28 + 10.0 warning+disclaimer prepend',
                      'DUR = 660.68  # 19,820 frames; voice 660.68, no prepend (no warning/disclaimer cards)')
    src = src.replace('WW, WH = 5000, 4100', 'WW, WH = 10800, 6000')
    # 4. map constants
    src = src.replace("MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1022",
                      "MAP_US_X0, MAP_US_Y0, MAP_US_W, MAP_US_H = 500, 350, 1500, 1225")
    src = src.replace("MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 200, 2150, 1400, 926",
                      "MAP_DC_X0, MAP_DC_Y0, MAP_DC_W, MAP_DC_H = 275, 2150, 1100, 898")
    # 5. pins (index-based splice to the end of the GOULSTON line)
    _a = src.index("# Pins measured off")
    _b = src.index("GOULSTON = _us_xy(0.315, 0.41)")
    _b = src.index("\n", _b) + 1
    src = (src[:_a] +
           "# The maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38), not a pasted map.\n"
           "# No pins, no route, no circles.\n" + src[_b:])

    # 6. build_bg map comments (single lines at module level)
    src = src.replace("# Whitechapel OS map (1894, 1863x1269): natural aspect 1500x1022 at (500,350).",
                      "# The maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38). MAP_US is unused.")
    src = src.replace("# Booth poverty map (sheet 63, cropped 1800x1190): natural aspect 1400x926 at (200,2150).",
                      "# No second map view either (MAP_DC is unused).")
    src = src.replace("# Whitechapel map, grayscale, feathered edges",
                      "# The maps are photo cards (city maps L2/L4/L6/L12, operation maps L22/L24/L28/L35/L38) — no pasted map.")
    src = src.replace("# Booth map, grayscale, feathered edges",
                      "# No second map view (Hiroshima) — the maps are photo cards.")
    # 7. REVEAL_T
    src = src.replace("REVEAL_T = 673.64  # network reveal: every tag returns (L40 start)",
                      "REVEAL_T = 647.60  # network reveal: every tag returns (L40 photo lands)")
    # 8. K list
    src = re.sub(r"K = \[.*?\n    \]\ndef cam", emit_K(K) + "\ndef cam", src, count=1, flags=re.S)
    # 9. TAGS list
    src = re.sub(r"TAGS = \[.*?\n       \]\n# lines:", emit_TAGS() + "\n# lines:", src, count=1, flags=re.S)
    # 10. ROUTES / ELLS / XMARKS / UNDERLINES (single-line ROUTES: the
    # Ripper's route has a nested list, so a non-greedy bracket regex
    # would stop at the inner bracket)
    _a = src.index("ROUTES = [")
    _b = src.index("\n", _a) + 1
    src = (src[:_a] +
           "ROUTES = []  # no route: no map in this film\n" +
           src[_b:])
    # Red ropes (gate i): the Ripper board engine carries LINES = []; write
    # the rope graph (data-section LINES) in its place.
    src = src.replace("LINES = []", "LINES = " + repr(LINES) + "  # red ropes (gate i)", 1)
    src = re.sub(r"ELLS = \[.*?\]          # circle on Goulston St triangle",
                 "ELLS = " + repr(ELLS) + "          # red ovals (gate l)",
                 src, count=1, flags=re.S)
    xm = "XMARKS = []   # no X in this film"
    src = re.sub(r"XMARKS = \[.*?\]   # \"SOLVED\".*?\n",
                 xm + "\n", src, count=1, flags=re.S)
    ul = "UNDERLINES = " + repr(underlines) + "  # 5 underlines (gate l)"
    src = re.sub(r"UNDERLINES = \[.*?\]   # 29 SHILLINGS.*?\n",
                 ul + "\n", src, count=1, flags=re.S)
    # 11. warning / disclaimer / chapters / thesis / title
    src = src.replace('''WARNING_T0, WARNING_T1 = 0.0, 5.0
WARNING_TEXT = ("This video contains real images of victims, including children, "
                "and graphic historical material. Viewer discretion advised.")
DISCLAIMER_T0, DISCLAIMER_T1 = 5.0, 10.0
DISCLAIMER_TEXT = ("DISCLAIMER — This documentary presents the events of 1888 and the "
                   "disputed claims around them unfiltered, as reported in the historical "
                   "record, including contested theories. Viewer discretion is advised.")''', "")
    src = src.replace('''    # warning: dim board + centred typewriter warning, 0.0-5.0 (FIRST card)
    if WARNING_T0 <= t < WARNING_T1:
        a = ss((t-WARNING_T0)/.5) * (1-ss((t-(WARNING_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 330, "WARNING", font(MONO, 54), (220, 220, 212, al))
        d.line([(760, 420), (1160, 420)], fill=(200, 200, 190, al), width=2)
        lines = textwrap.wrap(WARNING_TEXT, 62)
        f1 = font(MONO, 34)
        y = 470
        for ln in lines:
            text_center(d, y, ln, f1, (235, 235, 228, al)); y += 56
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)''', "")
    src = src.replace('''    # disclaimer: dim board + centred typewriter disclaimer, 5.0-10.0
    if DISCLAIMER_T0 <= t < DISCLAIMER_T1:
        a = ss((t-DISCLAIMER_T0)/.5) * (1-ss((t-(DISCLAIMER_T1-0.5))/.5))
        out *= 1 - .55*a
        pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pil, "RGBA")
        al = int(255*a)
        text_center(d, 330, "DISCLAIMER", font(MONO, 54), (220, 220, 212, al))
        d.line([(760, 420), (1160, 420)], fill=(200, 200, 190, al), width=2)
        lines = textwrap.wrap(DISCLAIMER_TEXT, 62)
        f1 = font(MONO, 34)
        y = 470
        for ln in lines:
            text_center(d, y, ln, f1, (235, 235, 228, al)); y += 56
        return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)''', "")
    src = src.replace('''CHAPTER_CARDS = [(10.0, 13.0, "WHITECHAPEL", "LONDON · 1888"),
                 (145.75, 148.75, "THE HUNT", "TWO THOUSAND PEOPLE QUESTIONED"),
                 (226.35, 229.35, "THE DOUBLE EVENT", "TWO WOMEN · ONE NIGHT"),
                 (372.79, 375.79, "THE LAST VICTIM", "THIRTEEN MILLER'S COURT"),
                 (499.57, 502.57, "NO NAME", "FIVE NAMES, FIVE DATES")]''',
                      '''CHAPTER_CARDS = [(0.0, 3.0, "THE PROJECT", "THE PROJECT \u00b7 1939\u20131945"),
                 (173.80, 176.80, "THE MISSION", "THE MISSION \u00b7 JULY\u2013AUGUST 1945"),
                 (359.63, 362.63, "THE COST", "THE COST \u00b7 AUGUST\u2013SEPTEMBER 1945"),
                 (534.62, 537.62, "THE LEGACY", "THE LEGACY \u00b7 1945\u2013TODAY")]''')
    src = src.replace("THESIS_T0, THESIS_T1 = 489.5, 497.5", "THESIS_T0, THESIS_T1 = 0.0, 0.0")
    src = src.replace("TITLE_T = 684.28", "TITLE_T = 655.50")
    src = src.replace('# thesis: mono line, red strike, serif answer, red full stop.\n    # Window is only 4.47 s, so timings are compressed vs Sun Off.',
                      '# thesis: mono line, red strike, serif answer, red full stop.\n    # Disabled for Hiroshima (THESIS_T0 == THESIS_T1 == 0.0).')
    src = src.replace('s1 = "THE MURDERS STOPPED."', 's1 = "THE DAY THE WORLD CHANGED FOREVER."')
    src = src.replace('s2 = "NOBODY KNOWS WHY"', 's2 = "AUGUST 6, 1945."')
    src = src.replace('text_center(d, 380, "JACK THE RIPPER:", font(SERIF, 96), RED+(al,))',
                      'text_center(d, 300, "THE DAY THE WORLD", font(SERIF, 96), RED+(al,))')
    src = src.replace('text_center(d, 500, "5 MURDERS IN 10 WEEKS", font(SERIF, 96), RED+(al,))',
                      'text_center(d, 420, "CHANGED FOREVER", font(SERIF, 96), RED+(al,))')
    src = src.replace('text_center(d, 660, "FIVE WOMEN · 1888 · NEVER CAUGHT", font(MONO, 40), (220, 220, 212, al))',
                      'text_center(d, 540, "AUGUST 6, 1945", font(SERIF, 96), RED+(al,))\n        ')
    src = src.replace("fade = 1 - ss((t-688.68)/.6)", "fade = 1 - ss((t-658.66)/.6)")
    # 12. build() + stamps
    src = re.sub(r"def build\(\):.*?return \[.*?\][^\n]*\n\nSHAKE_TIMES",
                 emit_build(xmarks, underlines) + "\n\nSHAKE_TIMES", src, count=1, flags=re.S)
    src = re.sub(r"SHAKE_TIMES = \(.*?\)  # stamp slams \(shake 0\.35 s, RGB split 0\.2 s\)",
                 "SHAKE_TIMES = (348.04, 586.25)  # 2 KILLED stamps (Hiroshima)",
                 src, count=1, flags=re.S)
    src = titanic_board_extras(src)
    # sanity: no Ripper leftovers
    for bad in ("689.28", "673.64", "684.28", "688.68", "Whitechapel", "WHITECHAPEL",
                "JACK THE RIPPER", "Jack the Ripper", "MITRE_SQ", "GOULSTON",
                "nichols", "chapman", "stride", "eddowes", "kelly", "druitt",
                "ostrog", "macnaghten", "lusk", "barnett", "booth", "Bucks",
                "Mitre Square", "Goulston Street", "1888",
                "677.30", "660.47", "672.30", "Brink's-Mat", "BRINK'S-MAT",
                "BRINK'S", "heathrow", "Heathrow", "26 MILLION", "26 November",
                "THE ROBBERY", "THE MELT", "THE CURSE", "THE GOLD TODAY",
                "THE HUNT", "GOLD HEIST",
                "672.67", "652.74", "667.67", "Pompeii", "POMPEII", "bay_map", "pompeii_plan",
                "THE ERUPTION", "DAY TWO", "THE DATE", "LOST AND FOUND",
                "eruption", "surges", "24 AUGUST", "33 KILOMETRES", "Vesuvius", "VESUVIUS",
                "658.12", "621.19", "653.12", "WARNING_TEXT", "DISCLAIMER_TEXT",
                  "WARNING_T0", "DISCLAIMER_T0", "DISCLAIMER",
                  "Jack Ma", "JACKMA", "jackma", "jack-ma",
                  "648.12", "611.19", "643.12", "647.52", "634.55", "639.51", "647.59",
                  "china_map", "China", "HANGZHOU", "Hangzhou", "BEIJING", "Beijing",
                  "HAINAN", "Hainan", "SHANGHAI", "Shanghai", "THE TEACHER",
                  "THE LISTING", "THE VANISHING", "THE CRACKDOWN", "speech", "vanished",
                  "gulfstream", "shanghai_bund", "8874/30", "10987/30", "TAOBAO",
                  "ANT GROUP", "THE BUND",
                  "Cannae", "CANNAE", "cannae",
                  "715.12", "683.72", "710.12", "714.52", "701.55", "705.84",
                  "216 BC", "Hannibal", "HAMILCAR", "Scipio", "SCIPIO", "Paullus",
                  "PAULLUS", "Varro", "VARRO", "THE ROAD TO CANNAE", "THE PLAIN",
                  "THE CRESCENT", "THE POCKET", "ROME REFUSES", "ofanto", "Trebia", "TREBIA",
                  "Trasimene", "TRASIMENE", "Aufidus", "AUFIDUS", "POLYBIUS", "LIVY",
                  "ROME LOST", "ROME REFUSED",
                  "Taylor", "TAYLOR", "taylor",
                  "216 BC", "Swift", "SWIFT", "Braun", "BRAUN", "Borchetta",
                  "BORCHETTA", "McGraw", "MCGRAW", "THE SONGWRITER", "THE SALE",
                  "TAYLOR'S VERSION", "THE ERAS TOUR", "THE HOMECOMING", "taylor_vma2023", "Nashville", "NASHVILLE",
                  "Reading", "READING", "Bluebird", "BLUEBIRD", "GRAMMY", "Eras",
                  "SHE LOST", "SHE GOT", "VMA",
                  # (bare 3-digit Fall-of-Rome years 235/284/312/330/378/395/410/
               #  451/455/476 dropped: they substring-match Hiroshima's legit
               #  coordinates/times, e.g. '235' x12 — false positives.)
               "480 BC", "490 BC", "479 BC",
                  "Thermopylae", "THERMOPYLAE", "thermopylae",
                  "THE PASS", "TWO DAYS", "THE BETRAYAL", "THE LAST STAND",
                  "Leonidas", "LEONIDAS", "Xerxes", "XERXES",
                  "Darius", "Herodotus", "HERODOTUS", "Spartans", "SPARTANS",
                  "Sparta", "SPARTA", "Marathon", "MARATHON", "Salamis", "SALAMIS",
                  "Plataea", "PLATAEA", "Mycale", "MYCALE", "kolonos", "KOLONOS",
                  "SEVEN THOUSAND MEN", "FOUR THOUSAND GREEKS", "TWO HUNDRED SHIPS",
                  "THE TRUE FIGURE", "THE 300 SPARTANS", "WHO HELD THE WORLD",
                  "FOR 3 DAYS", "THREE HUNDRED MEN HELD THE PASS",
                  "THE EMPIRE THAT KILLED THEM IS DUST",
                  "Titanic", "TITANIC", "titanic", "the Titanic", "THE TITANIC",
                  "titanic_iceberg", "birma_iceberg", "halifax_cemetery",
                  "THE SHIP THEY SAID", "COULD NOT SINK", "THE BUILDING",
                  "THE VOYAGE", "THE NIGHT", "THE AFTERMATH", "route_map",
                  "titanic-doc", "titanic-captions", "1,517", "1,178", "46,000 TONS",
                  "228 FEET", "649.49", "631.52", "639.44", "647.47", "636.25",):
          assert bad not in src, f"Ripper/Brink's/Pompeii/Jack Ma leftover in board engine: {bad!r}"
    assert "660.68" in src and "647.60" in src and "655.50" in src
    assert "mushroom_cloud.jpg" in src
    open(os.path.join(HIROSHIMA, "board_engine.py"), "w").write(src)
    n_photos = sum(1 for c in CARDS if c[0] == "photo")
    n_papers = sum(1 for c in CARDS if c[0] == "paper")
    print(f"board_engine.py: {len(CARDS)} cards ({n_photos} photos, {n_papers} papers), "
          f"{len(TAGS)} tags, {len(K)} camera keys, {len(STAMPS)} stamps")
    return K, xmarks, underlines

# ----------------------------------------------------- vintage generation --
def build_vintage_engine():
    """Write the no-inserts stub vintage_engine.py (Hiroshima: every
    line has board cards, so no vintage inserts exist). The stub prints
    "no vintage inserts" and exits 0 for both `stills` and `full`, so the
    proof + join workflows need no vintage steps."""
    stub = """#!/usr/bin/env python3
# Hiroshima — vintage inserts engine (stub).
# No vintage inserts in this film: every narration line has board cards,
# so no un-actable moment needs an insert. This stub exists so the
# proof + join workflows have a vintage_engine.py to call; it prints
# "no vintage inserts" and exits 0 for both `stills` and `full`.
import sys


def main():
    print("no vintage inserts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
"""
    open(os.path.join(HIROSHIMA, "vintage_engine.py"), "w").write(stub)
    assert "no vintage inserts" in stub and "INSERTS" not in stub
    print("vintage_engine.py: no vintage inserts (stub)")


# -------------------------------------------------------- audit generation --
CHECKS_25_29 = '''
# ================= 25. bold year cards (Kaz YEAR_CARD overlays) =================
# Every calendar year the narration mentions gets a big bold serif year
# on screen at the spoken moment (screen overlay YEAR_CARDS, never
# small text inside a paper card).
EXPECTED_YEARS = [('1945', 2.42, 1), ('1939', 34.08, 3), ('1945', 60.66, 4), ('1945', 105.39, 7), ('1945', 352.33, 20), ('1996', 468.74, 26), ('1945', 642.84, 40)]
year_cards = get("YEAR_CARDS")
if year_cards is None:
    fail("YEAR_CARDS missing from board engine")
else:
    if len(year_cards) != len(EXPECTED_YEARS):
        fail(f"YEAR_CARDS has {len(year_cards)} entries, want {len(EXPECTED_YEARS)} spoken years")
    for (ys, yt0, yline) in EXPECTED_YEARS:
        hit = [yc for yc in year_cards if yc[0] == ys and abs(yc[1] - yt0) <= 0.05]
        if not hit:
            fail(f"no bold year card for {ys} at {yt0} (L{yline})")
        elif not is_word_start(yt0):
            fail(f"year card {ys} at {yt0} is not a word start")
    for yc in year_cards:
        # Hiroshima years are 3-digit AD ("235".."476").
        if not ((yc[0].endswith(" BC") and yc[0][:-3].isdigit()) or (yc[0].isdigit() and len(yc[0]) in (3, 4))):
            fail(f"year card {yc} is not a calendar year")
if not [f for f in FAILS if "year card" in f or "YEAR_CARDS" in f]:
    ok(f"bold year cards: {len(EXPECTED_YEARS)} spoken years, all with a YEAR_CARD at the spoken moment")

# ---- shared screen-area helper for checks 26/27/29 ----
def _vis_area(t):
    C = cam(t)
    ph = pa = 0.0
    for cd in cards:
        if cd["t0"] > t:
            continue
        sx, sy = to_screen(cd["c"], C)
        z = C[2]
        hw, hh = cd["w"] * z / 2, cd["h"] * z / 2
        ox = max(0.0, min(W, sx + hw) - max(0.0, sx - hw))
        oy = max(0.0, min(H, sy + hh) - max(0.0, sy - hh))
        a = ox * oy
        if cd["kind"] == "make_card":
            ph += a
        else:
            pa += a
    return ph, pa

# ================= 26. every composition shows a photo =================
# A composition is the interval between two camera keys (sampled at its
# midpoint). A photo must be visible with >= 5% of the screen area.
# Intervals before the first PHOTO lands are skipped: the opening
# 0-4.7 s is chapter + year overlays (the first card is a paper at
# 1.0 s; no photo exists to show before the mushroom cloud at 4.7 s).
_first_card_t0 = min(cd["t0"] for cd in cards)
_first_photo_t0 = min(cd["t0"] for cd in cards if cd["kind"] == "make_card")
_first_red_t0 = min([t0 for _, _, t0, _, _ in LINES] + [t0 for _, _, _, t0, _ in ELLS] + [t0 for _, _, t0, _ in UNDERLINES] + [t0 for _, _, _, t0, _ in XMARKS])
for _i in range(len(K) - 1):
    _t = (K[_i][0] + K[_i + 1][0]) / 2
    if _t >= TITLE_T or _t < _first_photo_t0:
        continue
    _ph, _pa = _vis_area(_t)
    if _ph < 0.05 * W * H:
        fail(f"composition {K[_i][0]:.2f}-{K[_i + 1][0]:.2f}s shows no photo (photo area {_ph:.0f}px)")
if not [f for f in FAILS if "shows no photo" in f]:
    ok(f"every composition shows a photo ({len(K) - 1} key intervals, >= 5% of screen)")

# ================= 27. photo-led screen time (camera-time) =================
# Sample every 0.25 s over [0, TITLE_T); a sample is photo-led when the
# visible photo area exceeds the visible paper area. This is what the
# camera is framed on — not a line-level count.
_n = 0
_ph_led = 0
_t = 0.0
while _t < TITLE_T:
    _ph, _pa = _vis_area(_t)
    _n += 1
    if _ph > _pa:
        _ph_led += 1
    _t += 0.25
_share = 100.0 * _ph_led / _n
print(f"photo-led screen time (camera-time measure): {_share:.1f}% ({_ph_led}/{_n} samples)")
if _share < 70:
    fail(f"photo-led screen time {_share:.1f}% < 70% (camera-time measure)")
else:
    ok(f"photo-led screen time {_share:.1f}% >= 70% (camera-time measure)")

# ================= 28. every named place/person is pictured =================
# (label, photo stem, mention time, photo card t0). The photo card must
# be in frame at some sample in [mention, mention+4]. People with no
# portrait on Commons (Postumus, Zenobia, Maximian, Licinius,
# Valentinian, Ricimer, Nepos, Orestes) are pictured by the place/thing
# where their part of the story happens, never a fabricated face.
PLACE_PERSON = [('Hiroshima', 'mushroom_cloud', 5.88, 1.88), ('the crew of twelve', 'enola_crew', 24.23, 24.23), ('Leo Szilard', 'szilard_portrait', 37.79, 37.79), ('the letter', 'einstein_letter', 38.86, 38.86), ('Leslie Groves', 'groves_portrait', 54.85, 54.85), ('Robert Oppenheimer', 'oppenheimer_portrait', 59.38, 59.38), ('Los Alamos', 'losalamos_d', 67.87, 67.87), ('Oak Ridge', 'calutron', 74.26, 74.26), ('Hanford', 'hanford_tplant', 78.57, 78.57), ('Little Boy', 'littleboy_bomb', 88.82, 88.82), ('uranium', 'littleboy_pit', 94.67, 94.67), ('Trinity', 'trinity_fireball', 112.24, 112.24), ('the plutonium design', 'trinity_ctbto', 107.8, 107.8), ('Potsdam', 'potsdam_three', 125.66, 125.66), ('Truman', 'truman_portrait', 127.04, 127.04), ('Hiroshima', 'hiroshima_map1945', 152.01, 152.01), ('the damage', 'strike_mosaic', 147.72, 147.72), ('Kyoto', 'kyoto_temple', 158.18, 158.18), ('Henry Stimson', 'stimson_portrait', 161.53, 161.53), ('Tinian', 'tinian_prep', 186.65, 174.59), ('Tinian', 'tinian_airfield', 189.98, 189.98), ('Paul Tibbets', 'tibbets_crew', 201.27, 201.27), ('the 509th', 'tinian_airfield', 194.32, 189.98), ('William Parsons', 'parsons_loading', 212.09, 212.09), ('the bomb', 'littleboy_loading', 209.78, 209.78), ('Iwo Jima', 'enola_pano', 239.67, 223.87), ('the streets', 'hiroshima_street_before', 251.0, 251.0), ('the morning', 'aioi_prewar', 243.07, 243.07), ('Thomas Ferebee', 'ferebee_portrait', 260.5, 259.35), ('the plane', 'aioi_aiming', 263.68, 263.68), ('the shadows', 'shadow_stone', 289.15, 289.15), ('the fireball', 'hiroshima_fireball', 282.9, 282.9), ('the mushroom cloud', 'atomic_bombing_japan', 310.23, 310.23), ('the city', 'ruins_hondori', 327.56, 327.56), ('the trams', 'tram_651', 335.43, 335.43), ('the dead', 'ruins_october', 342.06, 342.06), ('the counting', 'memorial_mound', 342.34, 342.34), ('the black rain', 'blackrain_painting', 359.92, 359.92), ('the doctors', 'redcross_hospital', 372.92, 372.92), ('the survivors', 'memorial_hall', 375.89, 375.89), ('President Truman', 'truman_kheel', 394.67, 394.67), ('Nagasaki', 'nagasaki_cloud', 425.2, 425.2), ('the Emperor', 'hirohito_announce', 434.03, 434.03), ('the Missouri', 'missouri_surrender', 443.8, 443.8), ('the surrender', 'surrender_document', 446.4, 446.4), ('the Dome', 'dome_1945', 473.54, 459.21), ('the Dome', 'dome_modern', 473.54, 473.54), ('the invasion', 'kokura_map', 482.15, 482.15), ('the bombing', 'aerial_after', 493.66, 493.66), ('the demonstration', 'trinity_jumbo', 496.31, 496.31), ('the warheads', 'fatman_mockup', 515.03, 515.03), ('the hydrogen bomb', 'sandstone', 523.82, 523.82), ('the scientists', 'oppenheimer_house', 539.25, 534.97), ('Oppenheimer', 'e_award', 543.32, 543.32), ('Hiroshima', 'hall_inside', 566.83, 556.75), ('the dead', 'cenotaph', 573.79, 573.79), ('the killed', 'ruins_elevated', 586.25, 584.74), ('the scale', 'dome_river', 594.41, 594.41), ('the city', 'dome_modern_city', 610.81, 608.06), ('the arsenals', 'memorial_hall_2017', 617.61, 617.61), ('the river', 'motoyasu_river', 631.67, 631.67), ('the dome', 'dome_south', 648.97, 648.97), ('the morning', 'hypocenter', 656.47, 654.56)]
for (label, stem, mt0, pt0) in PLACE_PERSON:
    _cds = [cd for cd in cards if cd["kind"] == "make_card" and cd["img"] == stem and abs(cd["t0"] - pt0) <= 0.05]
    if not _cds:
        fail(f"place/person {label}: no {stem} photo card at {pt0}")
        continue
    _cd = _cds[0]
    _seen = False
    _t = mt0
    while _t <= mt0 + 4.0:
        if in_frame(_cd["c"], cam(_t)):
            _seen = True
            break
        _t += 0.2
    if not _seen:
        fail(f"place/person {label}: {stem} photo not visible in [{mt0}, {mt0 + 4.0}]")
if not [f for f in FAILS if "place/person" in f]:
    ok(f"every named place/person is pictured in frame at the mention ({len(PLACE_PERSON)} entries)")

# ================= 29. typewriter tags + wide dressed-board holds =================
# (a) tag engine: Courier Prime Bold 46, typing at 8 chars/s, cursor
# blinks while typing and 5 s after (source-level check).
if 'fm = font(MONO, 46)' in src and 'int((t-t0)*8)' in src and 'int((t - t0) * 2) % 2 == 0' in src:
    ok("typewriter tags: Courier Prime Bold 46, typing at 8 chars/s, blinking cursor")
else:
    fail("typewriter tag engine is not 46 pt / 8 chars/s / blinking cursor")
# (b) every tag is mid-typing in frame: at t0 + half its typing time the
# typed prefix + cursor box must be fully on screen.
fm29 = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 46)
for anchor, txt, t0, off in TAGS:
    t_mid = t0 + (len(txt) / 8.0) / 2
    C = cam(t_mid)
    p = to_screen(anchor, C)
    q = (p[0] + off[0], p[1] + off[1])
    tw = fm29.getbbox(txt + "_")[2]
    x0, y0, x1, y1 = q[0] - 10, q[1] - 4, q[0] + tw + 10, q[1] + 64
    if not (0 <= x0 and x1 <= W and 0 <= y0 and y1 <= H):
        fail(f"tag {txt!r} t0={t0} mid-typing box off frame at t_mid={t_mid:.2f}")
    n_typed = min(len(txt), int((t_mid - t0) * 8))
    if not (0 < n_typed < len(txt)):
        fail(f"tag {txt!r} not mid-typing at t_mid={t_mid:.2f} (typed {n_typed}/{len(txt)})")
if not [f for f in FAILS if "tag " in f and ("mid-typing" in f or "not mid-typing" in f)]:
    ok(f"all {len(TAGS)} tags are mid-typing in frame (46 pt, 8 chars/s, cursor)")
# (c) wide dressed-board holds: keys with zoom <= 0.85 held >= 2.5 s.
# Wide holds before the first card lands are skipped (nothing to show).
_wide = [(K[i][0], K[i + 1][0] - K[i][0]) for i in range(len(K) - 1) if K[i][3] <= 0.85 and K[i][0] >= _first_card_t0]
_wide_long = [(wt0, wd) for (wt0, wd) in _wide if wd >= 2.5]
_wide_t = sum(wd for _, wd in _wide_long)
if len(_wide_long) < 20:
    fail(f"only {len(_wide_long)} wide holds >= 2.5 s (want >= 20), total {_wide_t:.1f} s")
# (d) each wide hold frames a photo AND a paper (photo + papers together).
for (wt0, wd) in _wide_long:
    _ph, _pa = _vis_area(wt0 + 1.0)
    if _ph <= 0 or _pa <= 0:
        fail(f"wide hold at {wt0} frames no photo/paper (photo {_ph:.0f} / paper {_pa:.0f})")
if not [f for f in FAILS if "wide hold" in f]:
    ok(f"wide dressed-board holds: {len(_wide_long)} holds >= 2.5 s, {_wide_t:.1f} s total, each frames photo + papers")


# --------------------------------------------------- checks 30-35 ---
# 30. Rope network (gate i): every photo has >= 1 rope; each rope's
# endpoints are photo centres; the rope is VISIBLE once drawn (some
# part of the full segment in frame at t0+du). The rope draws
# progressively A->B over du, so mid-draw only the near-A part exists
# — testing the drawn portion at t0+0.5 fails ropes whose A end is far
# from the camera (on B), even though the finished rope plainly crosses
# the frame. The finished rope is what the viewer sees; test it whole
# at t0+du (sampled, as in 32).
_photo_centres = set()
for _cd in cards:
    if _cd["kind"] == "make_card":
        _photo_centres.add((round(_cd["c"][0], 1), round(_cd["c"][1], 1)))
_deg = {}
for _a, _b, _t0, _du, _kind in LINES:
    _deg[_a] = _deg.get(_a, 0) + 1
    _deg[_b] = _deg.get(_b, 0) + 1
    if _a not in _photo_centres or _b not in _photo_centres:
        fail(f"30-rope-endpoint: rope ({_a} -> {_b}) not between photo centres")
for _pc in _photo_centres:
    if _deg.get(_pc, 0) < 1:
        fail(f"30-rope-alone: photo centre {_pc} has no rope (picture alone)")
for _a, _b, _t0, _du, _kind in LINES:
    _vis = any(in_frame((_a[0] + (_b[0] - _a[0]) * _s,
                         _a[1] + (_b[1] - _a[1]) * _s), cam(_t0 + _du))
               for _s in (0.0, 0.25, 0.5, 0.75, 1.0))
    if not _vis:
        fail(f"30-rope-off-frame: rope to {_b} not visible at t0+du ({_t0})")
if not [f for f in FAILS if f.startswith("30-")]:
    ok(f"30-rope-network: {len(LINES)} ropes, every photo connected, all ropes visible once drawn")

# 31. No reused pictures (gate j): every photo card uses a distinct image.
_stems = [c["img"] for c in cards if c["kind"] == "make_card"]
_dupes = sorted({s for s in set(_stems) if _stems.count(s) > 1})
if _dupes:
    fail(f"31-reuse: photo stems repeated: {_dupes}")
else:
    ok(f"31-no-reuse: {len(_stems)} photo cards, {len(set(_stems))} unique stems")

# 32. Red annotation in every composition (gate l) — RESTATED (v5):
# gate (l) is per COMPOSITION (a hold), not per transit. The old
# version sampled EVERY K-interval midpoint, so brief transits
# (0.18-0.78 s pans across empty board, where no rope/oval is in
# frame yet) counted as missing red. A hold is an interval held
# >= 2.0 s with the camera (nearly) stationary (endpoints <= 500
# world apart — the same hold definition as the push-keys pass).
# Only hold centres are sampled; a HOLD with no red is a real
# failure and must be fixed. A rope counts as visible when any part
# of its DRAWN portion crosses the frame — sampling the segment, not
# just its midpoint (a long spoke's midpoint can sit in empty board
# while the rope itself clearly crosses the frame; the midpoint test
# undercounted visible red by 57 intervals).
def _red_visible(t):
    _C = cam(t)
    for _a, _b, _t0, _du, _kind in LINES:
        if t < _t0:
            continue
        _u = ease((t - _t0) / _du)
        if _u <= 0:
            continue
        for _s in (0.0, _u * 0.25, _u * 0.5, _u * 0.75, _u):
            if in_frame((_a[0] + (_b[0] - _a[0]) * _s,
                         _a[1] + (_b[1] - _a[1]) * _s), _C):
                return True
    for _cen, _rx, _ry, _t0, _du in ELLS:
        if t >= _t0 and in_frame(_cen, _C):
            return True
    for _p, _q, _t0, _du in UNDERLINES:
        if t >= _t0 and in_frame(((_p[0] + _q[0]) / 2, _p[1]), _C):
            return True
    for _cen, _rx, _ry, _t0, _du in XMARKS:
        if t >= _t0 and in_frame(_cen, _C):
            return True
    return False
_red_missing = []
_n_holds = 0
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t1 > TITLE_T:
        break
    _tm = (_t0 + _t1) / 2
    if _tm < _first_card_t0:
        continue
    # (Hiroshima) skip holds before the first red annotation exists.
    if _tm < _first_red_t0:
        continue
    if _t1 - _t0 < 2.0 or math.hypot(K[_i + 1][1] - K[_i][1], K[_i + 1][2] - K[_i][2]) > 500:
        continue
    _n_holds += 1
    if not _red_visible(_tm):
        _red_missing.append(round(_tm, 1))
if _red_missing:
    fail(f"32-red-missing: no red annotation visible at hold centres {_red_missing[:8]} ({len(_red_missing)} holds)")
else:
    ok(f"32-red-every-composition: red visible at every hold centre ({_n_holds} holds)")

# 33. Felt motion (gate m): every K interval (after the first card,
# before the title) has either a perceptible camera move (centre moves
# > 40 world or zoom changes > 4%) or in-shot motion (a tag typing or
# a rope drawing during the interval).
def _typing(t0, t1):
    for _an, _txt, _tt, _off in TAGS:
        _te = _tt + len(_txt) / 8.0
        if _tt < t1 and _te > t0:
            return True
    return False
def _drawing(t0, t1):
    for _a, _b, _tt, _du, _kind in LINES:
        if _tt < t1 and _tt + _du > t0:
            return True
    return False
_frozen = []
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t1 > TITLE_T:
        break
    if _t1 < _first_card_t0:
        continue
    _ka, _kb = K[_i], K[_i + 1]
    _dc = math.hypot(_kb[1] - _ka[1], _kb[2] - _ka[2])
    _dz = abs(math.log(_kb[3] / _ka[3]))
    if _dc > 40 or _dz > 0.04 or _typing(_t0, _t1) or _drawing(_t0, _t1):
        continue
    _frozen.append(round((_t0 + _t1) / 2, 1))
if _frozen:
    fail(f"33-frozen: no felt motion in intervals around {_frozen[:8]} ({len(_frozen)} intervals)")
else:
    ok("33-felt-motion: every interval moves (camera / typing / rope draw)")

# 34. Arrangement (gate f): at each camera key (hold) after the first
# card, no landed photo is PARTIALLY in frame — fully inside or fully
# outside. A photo counts as "visible" (and therefore must not be cut)
# when its CENTRE is in frame: a photo whose centre is in frame but
# whose edges are cut is half off-screen, the O.J. defect. A neighbour
# whose centre is off-frame with only a sliver showing at the edge is
# not a presented photo — it is the next photo peeking in, normal board
# language, not a cut. (The any-partial version counted those slivers
# and failed 198 cases on a board where columns are 950 apart; the
# centre test targets the defect itself.) Axis-aligned rects, as in
# _vis_area (rotation is small).
_clipped = []
for _t, _x, _y, _z, _r in K:
    if _t < _first_card_t0 or _t > TITLE_T:
        continue
    _C = cam(_t)
    for _cd in cards:
        if _cd["kind"] != "make_card" or _cd["t0"] > _t:
            continue
        _sx, _sy = to_screen(_cd["c"], _C)
        _hw, _hh = _cd["w"] * _z / 2, _cd["h"] * _z / 2
        _x0, _y0, _x1, _y1 = _sx - _hw, _sy - _hh, _sx + _hw, _sy + _hh
        _inside = 0 <= _x0 and 0 <= _y0 and _x1 <= W and _y1 <= H
        _outside = _x1 <= 0 or _x0 >= W or _y1 <= 0 or _y0 >= H
        _centre_in = 0 <= _sx <= W and 0 <= _sy <= H
        if _centre_in and not _inside and not _outside:
            _clipped.append((_cd["img"], round(_t, 1)))
if _clipped:
    fail(f"34-clipped-photo: photos partly off frame at holds: {_clipped[:8]} ({len(_clipped)} cases)")
else:
    ok("34-no-clipped-photo: no photo partly off frame at any hold")

# 35. Arrangement (gates g/h) — RESTATED (v5): gates (g)/(h) are per
# COMPOSITION (a hold), like 32. The old version sampled EVERY
# K-interval midpoint, so brief transits counted: during a <1 s ease
# the camera sweeps between clusters and a photo slides through the
# caption band (or papers momentarily dominate) — that is the camera
# in transit, not a composition. A hold is an interval held >= 2.0 s
# with the camera (nearly) stationary (endpoints <= 500 world apart).
# Only hold centres are sampled; a HOLD with photo area < paper area
# or a photo in the caption band is a real failure and must be fixed.
_g_fail, _h_fail = [], []
for _i in range(len(K) - 1):
    _t0, _t1 = K[_i][0], K[_i + 1][0]
    if _t1 > TITLE_T:
        break
    _tm = (_t0 + _t1) / 2
    if _tm < _first_card_t0:
        continue
    # (Hiroshima) skip holds before the first photo lands (4.7 s).
    if _tm < _first_photo_t0:
        continue
    if _t1 - _t0 < 2.0 or math.hypot(K[_i + 1][1] - K[_i][1], K[_i + 1][2] - K[_i][2]) > 500:
        continue
    _ph, _pa = _vis_area(_tm)
    if _ph < _pa:
        _g_fail.append(round(_tm, 1))
    _C = cam(_tm)
    # No band check at/after the reveal (REVEAL_T 647.60): the
    # reveal is a full-board zoom-out (z ~0.178) where photos
    # necessarily cross the caption band; the closing narration
    # captions over the whole board by design.
    for _cd in cards:
        if _tm >= 647.60:
            break
        if _cd["kind"] != "make_card" or _cd["t0"] > _tm:
            continue
        _sx, _sy = to_screen(_cd["c"], _C)
        _hw, _hh = _cd["w"] * _C[2] / 2, _cd["h"] * _C[2] / 2
        _cx0 = max(_sx - _hw, 400)
        _cx1 = min(_sx + _hw, 1520)
        _cy0 = max(_sy - _hh, 745)
        _cy1 = min(_sy + _hh, 820)
        if _cx1 > _cx0 and _cy1 > _cy0:
            _h_fail.append((_cd["img"], round(_tm, 1)))
if _g_fail:
    fail(f"35-photo-area: photo area < paper area at hold centres {_g_fail[:8]} ({len(_g_fail)} holds)")
if _h_fail:
    fail(f"35-caption-overlap: photo in caption band at hold centres: {_h_fail[:8]} ({len(_h_fail)} cases)")
if not _g_fail and not _h_fail:
    ok("35-arrangement: photo area >= paper area and caption band clear at every hold centre")

# 36. Full-rect framing (gate f — v3 audit-gap lesson,
# coordinator 2026-11-29): the audit's in_frame() checks only
# POINTS (centres/pins), never full rects, so edge-cut photos and
# clipped paper text escaped the "0 failures" claim. RESTATED (v5):
# sampled at HOLD CENTRES only (same hold definition as 32/35:
# >= 2.0 s, endpoints <= 500 world apart). The dense-sampling
# version (every key + midpoint + 1.0 s) counted transits, where
# cards continuously cross the frame edges — their centres enter
# while their edges are still cut — so no camera can pass it: a
# transit is the camera sweeping between clusters, not a
# composition. At a HOLD the camera is settled and the presented
# cluster must fit fully. Every landed photo AND paper whose
# CENTRE is in frame must have its RECT inside the frame
# (12 px margin). RESTATED (v6, coordinator 2026-11-29, consistent
# with the Caesar/JM decision): the rect is the FULL RECT for
# photos but the TEXT RECT for papers — make_paper draws left-aligned
# text at x+36 world, first line top at y+40 world, 1.7 leading, so
# a blank-margin cut is not a defect; a paper fails only if its TEXT
# is cut at the frame edge. Centre-in-frame is the criterion: a
# neighbour whose centre is off-frame with only a sliver showing is
# the next photo peeking in (normal board language — and a strict
# any-overlap version is geometrically unachievable on this dense
# board: columns 950 apart with 850-wide photos and 100-150 world
# gaps, so no zoom/position frames a hold with zero partial
# neighbours on all four sides). The defect this catches is the
# presented photo/paper cut at the edge (the g1790 case).
def _text_rect36(_cd):
    if _cd["kind"] != "make_paper":
        return (_cd["c"][0] - _cd["w"] / 2, _cd["c"][1] - _cd["h"] / 2,
                _cd["c"][0] + _cd["w"] / 2, _cd["c"][1] + _cd["h"] / 2)
    _lines = _cd.get("lines") or []
    _x0 = _cd["c"][0] - _cd["w"] / 2 + 36
    _maxw = 0.0
    for _txt, _sz in _lines:
        _f = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), int(_sz * 2))
        _maxw = max(_maxw, _f.getlength(_txt) / 2.0)
    _y0 = _cd["c"][1] - _cd["h"] / 2 + 40
    _y1 = _y0
    _y = _y0
    for _txt, _sz in _lines:
        _y1 = _y + _sz
        _y += _sz * 1.7
    return (_x0, _y0, _x0 + _maxw, _y1)
_M36 = 12
_f36 = []
_slivers36 = 0
_samples36 = sorted({(K[i][0] + K[i + 1][0]) / 2 for i in range(len(K) - 1)
                     if _first_card_t0 <= (K[i][0] + K[i + 1][0]) / 2 < TITLE_T
                     and K[i + 1][0] - K[i][0] >= 2.0
                     and math.hypot(K[i + 1][1] - K[i][1], K[i + 1][2] - K[i][2]) <= 500})
for _ts in _samples36:
    _C = cam(_ts)
    for _cd in cards:
        if _cd["t0"] > _ts:
            continue
        _sx, _sy = to_screen(_cd["c"], _C)
        _rx0, _ry0, _rx1, _ry1 = _text_rect36(_cd)
        _rcx, _rcy = (_rx0 + _rx1) / 2, (_ry0 + _ry1) / 2
        _scx, _scy = to_screen((_rcx, _rcy), _C)
        _hw, _hh = (_rx1 - _rx0) * _C[2] / 2, (_ry1 - _ry0) * _C[2] / 2
        _x0, _y0, _x1, _y1 = _scx - _hw, _scy - _hh, _scx + _hw, _scy + _hh
        _inside = _M36 <= _x0 and _M36 <= _y0 and _x1 <= W - _M36 and _y1 <= H - _M36
        _outside = _x1 <= 0 or _x0 >= W or _y1 <= 0 or _y0 >= H
        _centre_in = 0 <= _sx <= W and 0 <= _sy <= H
        if _centre_in and not _inside and not _outside:
            _f36.append((_cd["img"] or f"paper@{_cd['t0']}", round(_ts, 1)))
        elif not _centre_in and not _inside and not _outside:
            _slivers36 += 1
if _f36:
    fail(f"36-full-rect: presented card cut at edge at hold centres: {_f36[:8]} ({len(_f36)} cases; centre-off-frame slivers at holds (info only): {_slivers36})")
else:
    ok(f"36-full-rect: every presented photo (full rect) / paper (text rect) fully in frame at {len(_samples36)} hold centres (12 px margin; centre-off-frame slivers at holds (info only): {_slivers36})")

# 37. Tag-vs-caption-band clearance (Hiroshima fix B): a tag bar must
# NEVER intersect the caption band (screen y 745-825) while the tag
# is visible. Sample every 0.5 s over [t0, t0+7]; skip samples where
# the tag box is fully off frame (nothing visible to collide).
_band_fail = []
for _an, _txt, _tt, _off in TAGS:
    _tw = fm29.getbbox(_txt + "_")[2]
    _t = _tt
    while _t <= _tt + 7.0:
        _C = cam(_t)
        _p = to_screen(_an, _C)
        _q = (_p[0] + _off[0], _p[1] + _off[1])
        _x0, _y0, _x1, _y1 = _q[0] - 10, _q[1] - 4, _q[0] + _tw + 10, _q[1] + 64
        _vis = not (_x1 <= 0 or _x0 >= W or _y1 <= 0 or _y0 >= H)
        if _vis and _y1 > 745 and _y0 < 825:
            _band_fail.append((_txt, round(_t, 1)))
        _t += 0.5
if _band_fail:
    fail(f"37-tag-band: tag bar in caption band: {_band_fail[:8]} ({len(_band_fail)} samples)")
else:
    ok("37-tag-band: every tag bar clear of the caption band while visible")

# 38. Title dim (Hiroshima fix A): the title card must render over a
# DIMMED board (alpha >= 200) so no red rope reads through the title
# letters (Enron/Ghosn shipped ropes through the title at 178 alpha).
if "int(225*a)" in src:
    ok("38-title-dim: title renders over a 225-alpha dimmed board")
else:
    fail("38-title-dim: title dim is not 225 alpha (ropes may show through the title)")

# 39. Title band rope-free (Hiroshima fix C): the title sits on an OPAQUE
# panel (fill alpha 255, NOT ramped with the text fade) spanning the
# title text block, drawn after the 225-alpha dim and before the title
# text — so no rope can ever read through the red title letters,
# whatever its route, INCLUDING during the 1.2 s fade-in (v3: the
# panel used to ramp with the text, so ropes read through the faint
# letters at 688.2). Verify in the board-engine source: the panel
# rectangle exists, spans the full title text block (y 260-780, full
# width), and is drawn after the dim and before the first title
# text_center call (code order = draw order).
_panel39 = "d.rectangle([0, 260, W, 780], fill=(8, 8, 8, 255))"
_dim39 = "d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(225*a)))"
if _panel39 in src:
    _pi39 = src.index(_panel39)
    if _dim39 in src[:_pi39] and 'text_center(d, 300, "THE DAY THE WORLD"' in src[_pi39:]:
        ok("39-title-band-rope-free: opaque panel (260-780) drawn after the dim, before the title text — no rope can read through the letters")
    else:
        fail("39-title-band-rope-free: title panel not drawn between dim and title text")
else:
    fail("39-title-band-rope-free: opaque title panel (260-780) missing from screen_overlays")
'''

def build_audit(K):
    src = open(os.path.join(JACK, "audit_jack.py")).read()
    n_photos = sum(1 for c in CARDS if c[0] == "photo")
    n_papers = sum(1 for c in CARDS if c[0] == "paper")
    reps = [
        ('"""Jack the Ripper — static code audit (no rendering, no engine import).',
         '"""Hiroshima — static code audit (no rendering, no engine import).'),
        ('PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/jack-doc")',
         'PROJ = os.path.expanduser("~/workspace/long-form-videos/alexandria/gh-repo/projects/hiroshima-doc")'),
        ('JACK = os.path.expanduser("~/workspace/long-form-videos/jack-the-ripper")',
         'HIROSHIMA = os.path.expanduser("~/workspace/long-form-videos/hiroshima")'),
        ('W, H, DUR = 1920, 1080, 689.28', 'W, H, DUR = 1920, 1080, 660.68'),
        ('if DUR_V == 689.28: ok("DUR 689.28")', 'if DUR_V == 660.68: ok("DUR 660.68")'),
        ('if REVEAL_T == 673.64: ok("REVEAL_T 673.64")', 'if REVEAL_T == 647.60: ok("REVEAL_T 647.60")'),
        ('if TITLE_T == 684.28: ok("TITLE_T 684.28")', 'if TITLE_T == 655.50: ok("TITLE_T 655.50")'),
        ('expect_ch = [(10.0, "WHITECHAPEL"), (145.75, "THE HUNT"), (226.35, "THE DOUBLE EVENT"),\n             (372.79, "THE LAST VICTIM"), (499.57, "NO NAME")]',
         'expect_ch = [(0.0, "THE PROJECT"), (173.80, "THE MISSION"), (359.63, "THE COST"),\n             (534.62, "THE LEGACY")]'),
        ('if len(K) == 146: ok("146 camera keys")', f'if len(K) == {len(K)}: ok("{len(K)} camera keys")'),
        ('else: fail(f"{len(K)} camera keys (want 146)")', f'else: fail(f"{{len(K)}} camera keys (want {len(K)})")'),
        ('ok("K strictly increasing in [0, 689.28]")', 'ok("K strictly increasing in [0, 660.68]")'),
        ('5. K strictly increasing in [0, DUR], count 146', f'5. K strictly increasing in [0, DUR], count {len(K)}'),
        ('6. Counts: 102 cards (41 photos / 61 papers), 54 tags, 0 strings, 1 route,\n    2 circles, 2 X, 3 underlines, 5 chapter cards, 7 stamps',
         f'6. Counts: {len(CARDS)} cards ({n_photos} photos / {n_papers} papers), {len(TAGS)} tags, 62 strings, 0 routes,\n    17 circles, 0 X, 4 underlines, 4 chapter cards, 2 stamps'),
        ('15. Captions ASS: 820 events, first 10.0, last ends 689.28; project.json',
         '15. Captions ASS: 793 events, first 0.0, last ends 658.65; project.json'),
        ('# wrong card (proof v03: Stride stamp on the Mitre Square plan, RESIGNED\n# stamp on the Kelly sketch). Such a stamp MUST have a fade-out t1 <= the',
         '# Hiroshima has 2 stamps (ruins_october L20, ruins_elevated L35); the fade-out rule checks them.\n# (Ripper proof v03: a stamp sat on the wrong card.)'),
        ('want = {"cards": 102, "photos": 41, "papers": 61, "tags": 54, "strings": 0,\n        "routes": 1, "circles": 2, "x": 2, "underlines": 3, "chapters": 5, "stamps": 7}',
         f'want = {{"cards": {len(CARDS)}, "photos": {n_photos}, "papers": {n_papers}, "tags": {len(TAGS)}, "strings": 62,\n        "routes": 0, "circles": 17, "x": 0, "underlines": 4, "chapters": 4, "stamps": 2}}'),
        ('if "Catherine Eddowes123" in src: fail("mortuary photo filename in engine")',
         'if any(cd["img"] in ("mission_map", "oppenheimer_gallery") for cd in cards if cd["kind"] == "make_card"): fail("dropped image on the board (mission_map: labels in Hebrew, wrong language for an English film; oppenheimer_gallery: shows Kai Bird, the biographer, not Oppenheimer — rejected after viewing)")\nelse: ok("no dropped image on the board (mission_map / oppenheimer_gallery excluded)")'),
        # --- Fix 7: NO warning/disclaimer cards (user rule 2026-11-28). The
        # audit's Ripper checks become ABSENCE checks: the engine must not
        # define WARNING_TEXT / DISCLAIMER_TEXT / their time constants at all.
        ("""wt = get("WARNING_T0"), get("WARNING_T1"); dt = get("DISCLAIMER_T0"), get("DISCLAIMER_T1")
if wt == (0.0, 5.0) and dt == (5.0, 10.0): ok("warning 0-5, disclaimer 5-10")
else: fail(f"warning/disclaimer times {wt} {dt}")""",
         """wt = (assigns.get("WARNING_T0"), assigns.get("WARNING_T1")); dt = (assigns.get("DISCLAIMER_T0"), assigns.get("DISCLAIMER_T1"))
if wt == (None, None) and dt == (None, None): ok("no warning/disclaimer cards (user rule 2026-11-28)")
else: fail(f"warning/disclaimer times present: {wt} {dt}")"""),
        ("""if assigns.get("WARNING_TEXT") == ("This video contains real images of victims, including children, "
                                     "and graphic historical material. Viewer discretion advised."):
    ok("warning text exact")
else: fail(f"warning text differs: {assigns.get('WARNING_TEXT')!r}")""",
         """if assigns.get("WARNING_TEXT") is None: ok("no WARNING_TEXT (no warning card)")
else: fail(f"WARNING_TEXT present: {assigns.get('WARNING_TEXT')!r}")"""),
        ("""if assigns.get("DISCLAIMER_TEXT") == ("DISCLAIMER — This documentary presents the events of 1888 and the "
                                      "disputed claims around them unfiltered, as reported in the historical "
                                      "record, including contested theories. Viewer discretion is advised."):
    ok("disclaimer text exact")
else: fail(f"disclaimer text differs: {assigns.get('DISCLAIMER_TEXT')!r}")""",
         """if assigns.get("DISCLAIMER_TEXT") is None: ok("no DISCLAIMER_TEXT (no disclaimer card)")
else: fail(f"DISCLAIMER_TEXT present: {assigns.get('DISCLAIMER_TEXT')!r}")"""),
        # film = voice now (no +10.0 prepend): word starts are voice times.
        ('word_starts = sorted(w["start"] + 10.0 for w in words)  # film times',
         'word_starts = sorted(w["start"] for w in words)  # film = voice (no cards prepend)'),
        ('words = json.load(open(os.path.join(JACK, "voice", "words.json")))',
         'words = json.load(open(os.path.join(PROJ, "voice", "words.json")))'),
        ('spans = json.load(open(os.path.join(JACK, "line_spans.json")))',
         'spans = json.load(open(os.path.join(PROJ, "voice", "line_spans.json")))\n# Hiroshima line_spans uses vstart/vend (voice) + fstart/fend (film);\n# the Ripper\'s used start/end. Film times are voice times here (no cards prepend).'),
        ('line_times = {f"L{s[\'line\']:02d}": (s["start"] + 10.0, s["end"] + 10.0) for s in spans}',
         'line_times = {f"L{s[\'line\']:02d}": (s["fstart"], s["fend"]) for s in spans}'),
        ('ass = open(os.path.join(PROJ, "jack-captions.ass")).read()',
         'ass = open(os.path.join(PROJ, "hiroshima-captions.ass")).read()'),
        ('if len(events_ass) == 820: ok("captions 820 events")',
         'if len(events_ass) == 793: ok("captions 793 events")'),
        ('else: fail(f"captions {len(events_ass)} events (want 820)")',
         'else: fail(f"captions {len(events_ass)} events (want 793)")'),
        ('if last.strip() == "0:11:29.28": ok("captions last ends 689.28")',
         'if last.strip() == "0:10:58.65": ok("captions last ends 658.65")'),
        ('else: fail(f"captions last end {last}")', 'else: fail(f"captions last end {last}")'),
        ('if first.strip() == "0:00:10.00": ok("captions first event 10.0")',
         'if first.strip() == "0:00:00.00": ok("captions first event 0.0")'),
        ('if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (689.28, 30, 1920, 1080):',
         'if (pj.get("duration"), pj.get("fps"), pj.get("width"), pj.get("height")) == (660.68, 30, 1920, 1080):'),
        ('ok("project.json 689.28s / 30fps / 1920x1080")', 'ok("project.json 660.68s / 30fps / 1920x1080")'),
        ('PORTRAITS = {"chapman_1869", "chapman_husband", "stride_portrait", "eddowes_portrait",\n             "kelly_sketch", "warren", "lusk", "lusk_visitor", "druitt", "ostrog",\n             "macnaghten", "barnett", "tabram_alive"}',
         '# Hiroshima has 31 height-capped (650) photos on the board (tall portraits);\n# tag anchors must stay clear of their rects (audit check 19).\nPORTRAITS = {"aerial_after", "aioi_aiming", "blackrain_painting", "calutron", "cenotaph", "dome_1945", "e_award", "ferebee_portrait", "groves_portrait", "hirohito_announce", "hiroshima_fireball", "hiroshima_map1945", "hypocenter", "kokura_map", "littleboy_pit", "missouri_surrender", "mushroom_cloud", "nagasaki_cloud", "oppenheimer_portrait", "parsons_loading", "ruins_aerial", "ruins_elevated", "sandstone", "shadow_stone", "stimson_portrait", "szilard_portrait", "tinian_prep", "trinity_ctbto", "trinity_jumbo", "truman_kheel", "truman_portrait"}'),
        ('PLACE_PHOTOS = {"bucks_row", "hanbury_street", "dutfields_yard", "mitre_square", "dorset_street"}',
         '# Hiroshima has 2 KILLED stamps on 2 place photos. Check 20 verifies each stamp lands on one.\nPLACE_PHOTOS = {"ruins_october", "ruins_elevated"}'),
        ('if tuple(sorted(SHAKE_TIMES)) == tuple(sorted(st["t0"] for st in stamps)) and len(SHAKE_TIMES) == 7:',
         'if tuple(sorted(SHAKE_TIMES)) == tuple(sorted(st["t0"] for st in stamps)) and len(SHAKE_TIMES) == 2:'),
        ('ok(f"SHAKE_TIMES == 7 stamp times {SHAKE_TIMES}")',
         'ok(f"SHAKE_TIMES == 2 stamp times {SHAKE_TIMES}")'),
        ('if got_ch == expect_ch: ok("chapter cards at L01/L09/L14/L23/L31 starts")',
         'if got_ch == expect_ch: ok("chapter cards at L01/L11/L21/L31 starts")'),
        # --- Fix 24: board-layout audit (USER RULE 2026-11-28, no stacking).
        ('print()\nprint(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")',
         '# ================= 24. board layout: no two cards overlap =================\n# USER RULE (2026-11-28): no card sits on top of another card. Every card\n# fully visible on its own spot, no overlap. Cards persist once placed, so\n# ANY rect intersection means the later card covers part of the earlier\n# one. Checked over the WHOLE timeline (the proof only covers the first\n# 60s; the failures were late-film).\n_n_overlap = 0\nfor _i in range(len(cards)):\n    for _j in range(_i + 1, len(cards)):\n        _a = cards[_i]["rect"]; _b = cards[_j]["rect"]\n        _ox = min(_a[2], _b[2]) - max(_a[0], _b[0])\n        _oy = min(_a[3], _b[3]) - max(_a[1], _b[1])\n        if _ox > 0 and _oy > 0:\n            _n_overlap += 1\n            if _n_overlap <= 10:\n                fail(f"cards overlap: card#{_i} {cards[_i][\'img\'] or \'paper\'} t0={cards[_i][\'t0\']} at {cards[_i][\'c\']} and card#{_j} {cards[_j][\'img\'] or \'paper\'} t0={cards[_j][\'t0\']} at {cards[_j][\'c\']} (overlap {_ox:.0f}x{_oy:.0f})")\nif _n_overlap == 0:\n    ok("board layout: no two cards overlap (whole timeline)")\nelse:\n    fail(f"board layout: {_n_overlap} overlapping card pairs (cards must never stack)")\n\nprint()\nprint(f"RESULT: {len(FAILS)} failures, {len(WARNS)} warnings")'),
        # --- docstring: list sections 23 + 24.
        ('22. SHAKE_TIMES == stamp times\n"""',
         '22. SHAKE_TIMES == stamp times\n23. Stamp fade-outs: a stamp whose position is later reused must fade by then;\n    a stamp whose position is never reused persists (t1=None)\n24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)\n"""'),

        # --- Cannae v2: 46 pt tags, 64 px bar (check 18) ---
        ('fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 30)',
         'fm = ImageFont.truetype(os.path.join(FONT_DIR, "CourierPrime-Bold.ttf"), 46)'),
        ('    x0, y0, x1, y1 = q[0]-10, q[1]-4, q[0]+tw+10, q[1]+44',
         '    x0, y0, x1, y1 = q[0]-10, q[1]-4, q[0]+tw+10, q[1]+64'),
        # --- check 8: every line has >=1 card AND >=1 photo ---
        ("""for ln, (s, e) in line_times.items():
    n = sum(1 for cd in cards if s <= cd["t0"] < e)
    if n < 1: fail(f"{ln} has no card")
ok("every line L01-L40 has >=1 card") if not [f for f in FAILS if "has no card" in f] else None""",
         """for ln, (s, e) in line_times.items():
    n = sum(1 for cd in cards if s <= cd["t0"] < e)
    if n < 1: fail(f"{ln} has no card")
    np_ = sum(1 for cd in cards if cd["kind"] == "make_card" and s <= cd["t0"] < e)
    if np_ < 1: fail(f"{ln} has no photo")
ok("every line L01-L40 has >=1 card and >=1 photo") if not [f for f in FAILS if "has no card" in f or "has no photo" in f] else None"""),
        # --- docstring: check 4 line (chapter starts) ---
        ('4. Chapter cards at L01/L09/L14/L23/L31 film starts',
         '4. Chapter cards at L01/L11/L17/L26/L32 film starts'),
        # --- docstring: checks 25-29 (appended after the 24 line) ---
        ('24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)\n"""',
         '24. Board layout: no two cards overlap anywhere in the film (USER RULE 2026-11-28)\n25. Bold year cards: every spoken calendar year has a big bold serif YEAR_CARD at the spoken moment\n26. Every composition (between camera keys) shows at least one photo (>= 5% of screen)\n27. Photo-led screen time >= 70% by the camera-time measure\n28. Every named place/person is pictured in frame at the mention\n29. Typewriter tags typing (46 pt, 8 chars/s, blinking cursor) + wide dressed-board holds\n30. Rope network (gate i): every photo has >= 1 rope; ropes are chain + short return loops, drawn on the beat\n31. No reused pictures (gate j): every photo card uses a distinct image\n32. Red annotation in every composition (gate l, RESTATED v5: hold centres only — a hold is >= 2.0 s, endpoints <= 500 world apart)\n33. Felt motion (gate m): every hold moves (camera push, typing, or rope drawing)\n34. Arrangement (gate f): no photo clipped by the frame edge at a hold (see also 36: full-rect, hold-centre sampling incl. papers)\n35. Arrangement (gates g/h, RESTATED v5: hold centres only): photo area >= paper area; caption band clear of photos\n36. Full-rect framing (gate f, RESTATED v5: hold centres only; v6: papers use the TEXT rect — a blank-margin cut is not a defect): at every hold centre, every presented photo (full rect) / paper (text rect) fully in frame (12 px margin)\n37. Tag bars clear of the caption band at every sample while visible (Hiroshima fix B)\n38. Title card renders over a dimmed board, 225 alpha (Hiroshima fix A)\n"""'),
        # --- check 36 (v6): capture paper lines for the text-rect test ---
        ('        kind = None; imgkey = None; wworld = None; hworld = None',
         '        kind = None; imgkey = None; wworld = None; hworld = None; plines = None'),
        ('            elif kind == "make_paper":\n                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])',
         '            elif kind == "make_paper":\n                wworld = ast.literal_eval(first.args[1]); hworld = ast.literal_eval(first.args[2])\n                plines = ast.literal_eval(first.args[0])'),
        ('        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld,\n                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),\n                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4])))',
         '        cards.append(dict(kind=kind, img=imgkey, w=wworld, h=hworld,\n                          c=(ast.literal_eval(a[1]), ast.literal_eval(a[2])),\n                          rot=ast.literal_eval(a[3]), t0=ast.literal_eval(a[4]), lines=plines))'),
    ]
    for old, new in reps:
        assert old in src, f"audit replacement target missing: {old[:80]!r}"
        src = src.replace(old, new)
        # Check 14 (vintage inserts) — no inserts in this film (stub engine).
    _a = src.index("# ================= 14. vintage inserts =================")
    _b = src.index("# ================= 15. captions + project.json =================")
    src = (src[:_a] +
           '# ================= 14. vintage inserts =================\n'
           '# No vintage inserts in this film (stub engine): every narration\n'
           '# line has board cards, so no un-actable moment needs an insert.\n'
           'if "no vintage inserts" in vsrc and "INSERTS" not in vsrc:\n'
           '    ok("no vintage inserts (stub engine)")\n'
           'else: fail("vintage engine is not the no-inserts stub")\n'
           '\n' + src[_b:])
# Check 21 (vintage Stride stamp) — Cannae has no insert stamp; drop it
    _a = src.index("# ================= 21. vintage insert Stride stamp =================")
    _b = src.index("# ================= 22. SHAKE_TIMES == stamp times =================")
    src = (src[:_a] +
           '# ================= 21. (no insert stamp in this film) =================\n'
           '# The Ripper\'s check 21 verified a KILLED stamp inside its first\n'
           '# insert. Hiroshima has no vintage inserts at all, so the\n'
           '# inserts carry no stamp — check 14 above asserts that instead.\n'
           '\n' + src[_b:])
    # Check 9 (longest gap) — the clip windows are visual events: the
    # Atom Strikes! footage plays 274.08-281.58 (clip 1), 299.03-308.93
    # (clip 2, Siemes), and the Truman announcement 409.95-419.85 (clip 3),
    # so the gap check must count the clip start/end as events, else the
    # L16->L18 / L17->L18 / L23->L24 gaps fail although the screen is never
    # empty for 20s. (Hiroshima only: the clip windows are 7.50s / 9.90s /
    # 9.90s.)
    _a = src.index("# ================= 9. longest gap =================")
    _b = src.index("# ================= 10+11. frustum + occlusion =================")
    _seg = src[_a:_b]
    _seg = _seg.replace("[c[0] for c in CHAPTER_CARDS]))",
                        "[c[0] for c in CHAPTER_CARDS] + [274.08, 281.58, 299.03, 308.93, 409.95, 419.85]))  # clip windows count as visual events")
    src = src[:_a] + _seg + src[_b:]
    # docstring checklist lines 14/20/21/22
    src = src.replace("14. Vintage INSERTS ranges + IMPACT parked at T1",
                      "14. No vintage inserts in this film (stub engine)")
    src = src.replace("20. KILLED stamps land on a place photo (bucks_row / hanbury_street /\n    dutfields_yard / mitre_square / dorset_street)",
                      "20. KILLED stamps land on a place photo (ruins_october, ruins_elevated)")
    src = src.replace("21. Vintage insert: Stride KILLED stamp in street_double at 235.24",
                      "21. (no insert stamp in this film — checked in 14)")
    src = src.replace("22. SHAKE_TIMES == stamp times", "22. SHAKE_TIMES == stamp times (2)")
    src = src.replace("Rebuilt 2026-11-28 after /tmp was cleaned; covers the full checklist from\nthe proof fix round + the KILLED-stamp round.",
                      "Adapted 2026-12-01 from audit_jack.py for Hiroshima (video #17 of 50).")
    for bad in ("jack-doc", "Jack the Ripper", "689.28", "673.64", "684.28",
                "WHITECHAPEL", "double", "miller", "Stride", "Catherine",
                "brinks-doc", "Brink's-Mat", "677.30", "660.47", "672.30",
                "brinks-captions", "brinks-mat", "HEATHROW", "26 MILLION",
                "THE ROBBERY", "THE MELT", "THE CURSE",
                "pompeii-doc", "Pompeii", "672.67", "652.74", "667.67",
                "pompeii-captions", "pompeii", "bay_map", "pompeii_plan",
                "THE ERUPTION", "DAY TWO", "THE DATE", "LOST AND FOUND",
                "eruption", "surges", "john_martin", "bryullov",
                "658.12", "621.19", "653.12",
                "Jack Ma", "JACKMA", "jackma", "jack-ma", "jackma-doc",
                "648.12", "611.19", "643.12", "647.52", "634.55", "639.51", "647.59",
                "762", "jack-ma-captions", "china_map", "China", "HANGZHOU", "Hangzhou",
                "BEIJING", "Beijing", "HAINAN", "Hainan", "SHANGHAI", "Shanghai",
                "THE TEACHER", "THE LISTING", "THE VANISHING",
                "THE CRACKDOWN", "speech", "vanished", "gulfstream", "shanghai_bund",
                "8874/30", "10987/30", "TAOBAO", "ANT GROUP", "THE BUND",
                "Cannae", "CANNAE", "cannae",
                "715.12", "683.72", "710.12", "714.52", "701.55", "705.84", "826",
                "216 BC", "Hannibal", "Scipio", "Paullus", "Varro", "THE ROAD TO CANNAE",
                "THE PLAIN", "THE CRESCENT", "THE POCKET", "ROME REFUSES", "ofanto",
                "Trebia", "Trasimene", "Aufidus", "POLYBIUS", "LIVY",
                "Taylor", "TAYLOR",
                "216 BC", "Swift", "Braun", "Borchetta", "McGraw", "THE SONGWRITER",
                "THE SALE", "TAYLOR'S VERSION", "THE ERAS TOUR", "THE HOMECOMING", "taylor_vma2023",
                "Nashville", "Reading", "Bluebird", "GRAMMY", "Eras",
                # (bare 3-digit Fall-of-Rome years 235/284/312/330/378/395/410/
               #  451/455/476 dropped: they substring-match Hiroshima's legit
               #  coordinates/times, e.g. '235' x12 — false positives.)
               "480 BC", "490 BC", "479 BC",
                "Thermopylae", "THERMOPYLAE", "thermopylae",
                "THE PASS", "TWO DAYS", "THE BETRAYAL", "THE LAST STAND",
                "Leonidas", "LEONIDAS", "Xerxes", "XERXES",
                "Darius", "Herodotus", "HERODOTUS", "Spartans", "SPARTANS",
                "Sparta", "SPARTA", "Marathon", "MARATHON", "Salamis", "SALAMIS",
                "Plataea", "PLATAEA", "Mycale", "MYCALE", "kolonos", "KOLONOS",
                "SEVEN THOUSAND MEN", "FOUR THOUSAND GREEKS", "TWO HUNDRED SHIPS",
                "THE TRUE FIGURE", "THE 300 SPARTANS", "WHO HELD THE WORLD",
                "FOR 3 DAYS", "THREE HUNDRED MEN HELD THE PASS",
                "THE EMPIRE THAT KILLED THEM IS DUST",
                "Titanic", "TITANIC", "titanic", "the Titanic", "THE TITANIC",
                "titanic_iceberg", "birma_iceberg", "halifax_cemetery",
                "THE SHIP THEY SAID", "COULD NOT SINK", "THE BUILDING",
                "THE VOYAGE", "THE NIGHT", "THE AFTERMATH", "route_map",
                "titanic-doc", "titanic-captions", "1,517", "1,178", "46,000 TONS",
                "228 FEET", "649.49", "631.52", "639.44", "647.47", "636.25",
                "ruins_bombing", "pows_march", "civilians_monument", "mosru_ruins",
                "battle_of_russia", "soviet_stalingrad_png", "soviet_ppsh",
                "609.04", "613.77", "616.96", "623.33", "621.31",
                ):
        assert bad not in src, f"Ripper/Brink's/Pompeii leftover in audit: {bad!r}"
    # Hiroshima checks 25-29 (five-rule gate): insert before the RESULT print.
    _a = src.index('print()\nprint(f"RESULT:')
    src = src[:_a] + CHECKS_25_29 + src[_a:]
    open(os.path.join(HIROSHIMA, "audit_hiroshima.py"), "w").write(src)
    print(f"audit_hiroshima.py: expects {len(CARDS)} cards ({n_photos} photos, {n_papers} papers), "
          f"{len(TAGS)} tags, {len(K)} keys, 2 stamps, 793 captions")

# ------------------------------------------------------------------- main ---
if __name__ == "__main__":
    calibrate()
    K, xmarks, underlines = build_board_engine()
    print("marks: X", xmarks)
    print("marks: underlines", underlines)
    build_vintage_engine()
    build_audit(K)
