"""Sun Off documentary — scenes.py (MAP CLIPS ONLY, hybrid pipeline §4b).

Photo scenes, paper cut scenes and kinetic titles live in Remotion, not here.
Only the four real-map clips are defined; each maps to exactly one Remotion
scene, and its frame count in maps.json equals its Remotion scene span x 30.

Clips (part, scene) -> Remotion scene / frames:
  (1, 0) sun-earth-light-path  S3  L13-14  309f  globe + "light in transit" labels
  (2, 0) globe-open            S4  L15-16  339f  globe, one sunset seen everywhere
  (3, 0) moon-tides            S16 L43-44  246f  world map, two high-tide bulges
  (8, 0) earth-shadow          S38 L104-107 667f dimmed world + narrow real eclipse path

Rules kept: NO kinetic() word text inside a clip (words live in the Remotion
band / burned captions); NOTHING below y=860 (the bottom 220px belong to the
Remotion narration band + progress bar); map clips are used as-is, no re-grade.

PARTS layout: each part holds its clip(s) starting at 0.0s with a SENTINEL
entry at the clip end (same fn, never rendered) so mapclip.py's clip_span()
never needs render.span() — there are no per-part voice files in this long
(the narration is one film-wide voice.wav), so span(part) could not resolve.
The sentinel's only job is to give the clip an exact end: frames =
round((end - start) * 30), which must equal maps.json / the Remotion scene span.
"""
import json as _json
import os as _os
import numpy as np
import cv2
from docukit import *

# ---------------- Sun Off palette (SCRIPT-NOTES.md) ----------------
NIGHT = (11, 27, 51)      # #0B1B33 deep night blue
STEEL = (39, 65, 86)      # #274156 steel blue
FROST = (232, 241, 248)   # #E8F1F8 frost white
EMBER = (232, 93, 31)     # #E85D1F dying-sun ember
EMBER2 = (255, 122, 47)   # #FF7A2F burnt orange
DEEPRED = (143, 29, 29)   # #8F1D1D deep red

# ---------------- clip 1: sun-earth-light-path (part 1, scene 0) ----------------
# Globe, slow turn, Earth labelled; the paper scene next door carries the
# numbers (8:20 / 150M km) — the clip only says the light is still travelling.
def d_light(fr, t, T):
    label(fr, (0, 25), "EARTH", t, 0.3, size=54, color=FROST)
    label(fr, (-40, -25), "LIGHT IN TRANSIT", t, 1.2, size=44, color=EMBER2)

clip_light = globescene((0, 25, 900), (45, 25, 1500), None, draw=d_light)

# ---------------- clip 2: globe-open (part 2, scene 0) ----------------
# One sunset, watched everywhere: globe turning past four cities at once.
def d_globe(fr, t, T):
    pin(fr, (-0.1, 51.5), "LONDON", t, 0.4)
    pin(fr, (-74.0, 40.7), "NEW YORK", t, 1.0)
    pin(fr, (139.7, 35.7), "TOKYO", t, 1.6)
    pin(fr, (151.2, -33.9), "SYDNEY", t, 2.2)

clip_globe = globescene((10, 25, 430), (70, 25, 700), None, draw=d_globe)

# ---------------- clip 3: moon-tides (part 3, scene 0) ----------------
# World map: the Moon pulls a high tide on its side AND on the far side.
def d_tides(fr, cam, t, T):
    pin(fr, cam, (-30, 0), "HIGH TIDE", t, 0.4, col=EMBER2)
    pin(fr, cam, (150, 0), "HIGH TIDE", t, 1.0, col=EMBER2)
    label(fr, cam, (-30, 38), "MOON", t, 1.6, size=54, color=FROST)

clip_tides = mapscene((0, 0, 14), (0, 0, 18), None, draw=d_tides)

# ---------------- clip 4: earth-shadow (part 8, scene 0) ----------------
# The whole planet dark (dim=0.45) with ONE narrow real eclipse path in ember.
# The contrast is the point: a real eclipse is a thin line; this shadow was
# the whole Earth for a day.
def d_shadow(fr, cam, t, T):
    arc(fr, cam, (-100, 20), (-60, 35), t, 0.5, dur=2.0, col=EMBER, width=5)
    label(fr, cam, (-80, 48), "ONE REAL ECLIPSE PATH", t, 1.0, size=46, color=EMBER2)
    label(fr, cam, (0, -38), "THE WHOLE PLANET — DARK FOR A DAY", t, 2.0, size=46, color=FROST)

clip_shadow = mapscene((0, 0, 14), (0, 0, 16), None, dim=0.45, draw=d_shadow)

# ---------------- PARTS (sentinel pattern — see header) ----------------
# Durations in seconds = maps.json frames / 30, exact:
#   309f = 10.3s, 339f = 11.3s, 246f = 8.2s, 667f = 667/30 s
PARTS = {
    1: [(0.0, clip_light), (10.3, clip_light)],
    2: [(0.0, clip_globe), (11.3, clip_globe)],
    3: [(0.0, clip_tides), (8.2, clip_tides)],
    8: [(0.0, clip_shadow), (667 / 30.0, clip_shadow)],
}
