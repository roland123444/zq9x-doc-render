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

GLOBE PINS (fix for render-maps run 46078255133): engine pin()/label() need
a cam with .p(lon, lat), but globescene's draw callback gets only (fr, t, T)
— no cam exists on a globe, and Alexandria only ever pinned inside mapscene
callbacks. Globe clips here use _globescene_cam, which mirrors the engine's
globescene interpolation exactly and hands draw a _GlobeCam (orthographic
projection inverting docukit.engine.globe()), so globe draw functions take
(fr, cam, t, T) exactly like mapscene ones. _GlobeCam hides anything on the
far side or outside the safe zone (below y=860 / off-frame) by projecting it
off-frame, so pin()/label() draw nothing for it. Consequence, by geometry:
on the globe-open path (lon 10->70) Sydney stays on the far side the whole
clip — its pin is intentionally never drawn (no single globe view shows all
four cities at once; they span 225 deg of longitude). Narration L15-16 names
no cities, so there is no narration mismatch. Do NOT "fix" Sydney by moving
the pin: the pin is at the true city position.

PARTS layout: each part holds its clip(s) starting at 0.0s with a SENTINEL
entry at the clip end (same fn, never rendered) so mapclip.py's clip_span()
never needs render.span() — there are no per-part voice files in this long
(the narration is one film-wide voice.wav), so span(part) could not resolve.
The sentinel's only job is to give the clip an exact end: frames =
round((end - start) * 30), which must equal maps.json / the Remotion scene span.
"""
import json as _json
import math as _math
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


# ---------------- globe cam (see header) ----------------
class _GlobeCam:
    """Minimal cam for globe clips: orthographic projection matching globe().

    globe(lon0, lat0, R) renders an orthographic globe centred on (lon0, lat0)
    with radius R. This inverts that mapping: a lon/lat on the near side
    returns its pixel; a far-side point, or anything outside the safe zone
    (below y=860, the Remotion band, or off-frame), returns (-9999, -9999)
    so pin()/label() draw nothing for it (their drawing calls clip safely).
    """

    def __init__(self, lon0, lat0, R, cx=W / 2, cy=H / 2):
        self.lon0, self.lat0, self.R, self.cx, self.cy = lon0, lat0, R, cx, cy
        self._p0 = _math.radians(lat0)
        self._l0 = _math.radians(lon0)

    def p(self, lon, lat):
        ph = _math.radians(lat)
        dlam = _math.radians(lon) - self._l0
        cosc = _math.sin(self._p0) * _math.sin(ph) + _math.cos(self._p0) * _math.cos(ph) * _math.cos(dlam)
        if cosc <= 0:
            return (-9999.0, -9999.0)  # far side of the globe
        x = self.cx + self.R * _math.cos(ph) * _math.sin(dlam)
        y = self.cy - self.R * (_math.cos(self._p0) * _math.sin(ph) - _math.sin(self._p0) * _math.cos(ph) * _math.cos(dlam))
        if y > 860 or y < 0 or x < 0 or x > W:
            return (-9999.0, -9999.0)  # outside the safe zone (band / frame edge)
        return (x, y)


def _globescene_cam(g0, g1, fills=None, draw=None):
    """globescene that passes a globe cam to draw: draw(fr, cam, t, T).

    Interpolation mirrors docukit.scenes.globescene exactly (same ease /
    log-zoom); if the engine changes its easing, update here too.
    """
    def f(t, T):
        x = ease(t / T)
        lon = lerp(g0[0], g1[0], x)
        lat = lerp(g0[1], g1[1], x)
        R = _math.exp(lerp(_math.log(g0[2]), _math.log(g1[2]), ease(clamp(t / T * 1.1 - 0.1))))
        fr = globe(lon, lat, R, fills)
        if draw:
            draw(fr, _GlobeCam(lon, lat, R), t, T)
        return fr
    return f


# ---------------- clip 1: sun-earth-light-path (part 1, scene 0) ----------------
# Globe, slow turn, Earth labelled; the paper scene next door carries the
# numbers (8:20 / 150M km) — the clip only says the light is still travelling.
# NOTE: "LIGHT IN TRANSIT" was at (-40, -25); at R=900-1500 that projects
# below the frame (y>1080) for the whole clip, so it could never be seen.
# (-40, 25) is the same longitude mirrored north: it renders left-centre
# for the first ~6s, then drifts off the left edge as the globe turns.
def d_light(fr, cam, t, T):
    label(fr, cam, (0, 25), "EARTH", t, 0.3, size=54, color=FROST)
    label(fr, cam, (-40, 25), "LIGHT IN TRANSIT", t, 1.2, size=44, color=EMBER2)

clip_light = _globescene_cam((0, 25, 900), (45, 25, 1500), None, draw=d_light)

# ---------------- clip 2: globe-open (part 2, scene 0) ----------------
# One sunset, watched everywhere: globe turning past four cities at once.
# Sydney's pin is at the true city position; on this path it stays on the
# far side, so _GlobeCam hides it (see header). London / New York / Tokyo
# rotate into view in turn as the globe turns.
def d_globe(fr, cam, t, T):
    pin(fr, cam, (-0.1, 51.5), "LONDON", t, 0.4)
    pin(fr, cam, (-74.0, 40.7), "NEW YORK", t, 1.0)
    pin(fr, cam, (139.7, 35.7), "TOKYO", t, 1.6)
    pin(fr, cam, (151.2, -33.9), "SYDNEY", t, 2.2)

clip_globe = _globescene_cam((10, 25, 430), (70, 25, 700), None, draw=d_globe)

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
