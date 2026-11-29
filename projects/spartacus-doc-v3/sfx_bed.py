#!/usr/bin/env python3
"""Spartacus v3 — SFX bed synth (Kaz click/thud/scratch recipes ONLY).

Usage: python3 sfx_bed.py sfx_events.json out.wav
sfx_events.json = {"duration": 674.74, "type": [[start_s, n_chars], ...],
                   "thud": [..s], "scratch": [[start_s, dur_s], ...]}
(no "whoosh"/"shot"/"tension"/"film"/"engine" keys — v3 has no music bed,
no drone pad, no pulse, no whoosh. Voice stays the lead; the SFX bed is
quiet and sits UNDER the voice in the join.)

Recipes (from ~/workspace/ref-plugins/kaz/skills/kaz-documentary/scripts/sound_bed.py):
- click: 30ms noise burst, exp decay 250/s. One per typed character.
  Kaz used 22 chars/s; v3 types at 14 chars/s (the engine's (t-t0)*14).
- thud: 70->40 Hz sine sweep (1.2s) + a little noise. One per stamp slam.
- scratch: white noise * 0.5*(1+sin(90*t)) over the rope draw duration.
  One per rope segment draw (du 1.2s).

Output: mono 48kHz 16-bit WAV, duration == sfx_events.json duration.
"""
import numpy as np, wave, json, sys

events_path = sys.argv[1] if len(sys.argv) > 1 else "sfx_events.json"
out_path = sys.argv[2] if len(sys.argv) > 2 else "sfx_bed.wav"
c = json.load(open(events_path))
sr = 48000
D = c["duration"]
n = int(sr * D)
x = np.zeros(n)
rng = np.random.default_rng(3)


def add(s, at, g):
    i = int(at * sr)
    e = min(n, i + len(s))
    if e > i:
        x[i:e] += g * s[:e - i]


def click():
    L = int(.03 * sr)
    return rng.normal(0, 1, L) * np.exp(-np.arange(L) / sr * 250)


tt = np.arange(int(1.2 * sr)) / sr
thud = (np.sin(2 * np.pi * (70 * np.exp(-tt * 6) + 40) * tt) * np.exp(-tt * 7)
        + .3 * rng.normal(0, 1, len(tt)) * np.exp(-tt * 40))

# typewriter key-clicks: one per character, 14 chars/s (v3 typing rate)
for s, k in c.get("type", []):
    for j in range(k):
        add(click(), s + j / 14, .12)
# stamp thuds
for a in c.get("thud", []):
    add(thud, a, .55)
# rope-draw scratch (soft, under the voice)
for a, d in c.get("scratch", []):
    L = int(d * sr)
    add(rng.normal(0, 1, L) * .5 * (1 + np.sin(np.arange(L) / sr * 90)), a, .05)

w = wave.open(out_path, "wb")
w.setnchannels(1)
w.setsampwidth(2)
w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
w.close()
print(f"sfx bed: {out_path} ({D}s, {len(c.get('type', []))} typewriter tags, "
      f"{len(c.get('thud', []))} thuds, {len(c.get('scratch', []))} rope draws)")
