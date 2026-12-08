#!/usr/bin/env python3
"""Ramesses II short SFX bed (gate k) — typewriter clicks + rope-draw scratches + stamp thuds.

SFX ONLY: no music bed, no drone, no pulse (user rule "never a music bed";
voice stays the lead, quiet SFX only). Reuses the Kaz sound_bed.py recipes
(click = 30 ms noise burst, gain 0.12; scratch = noise with 90 Hz
modulation, gain 0.05) but WITHOUT sound_bed.py's pad drone + 48 Hz pulse.

- Typewriter clicks: one click per typed character, at the tag's typing
  speed (22 chars/s, matching the board engine's 38 pt / 22 cps tags),
  starting at each tag's t0. One cue per tag in board_engine.TAGS.
- Stamp thuds: one thud per stamp slam (board_engine.SHAKE_TIMES — empty here, no stamps).
- Rope-draw scratches: one soft draw sound per rope (board_engine.LINES),
  over [t0, t0+du] (du = 1.2 s).
- No footage in this pilot, so no clip windows to mute.

Reads TAGS + LINES + DUR + SHAKE_TIMES from board_engine.py (import —
tools-venv python has cv2). Fully data-driven: filling the engine's DATA
section is all this script needs. Writes voice/sfx_bed.wav (24 kHz mono
16-bit, DUR seconds) + voice/sfx_cues.json.
"""
import sys, os, json, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import board_engine as be

PROJ = os.path.dirname(os.path.abspath(__file__))
DUR = be.DUR
CPS = be.TAG_CPS  # tag typing speed (chars/s), matches engine
THUDS = list(be.SHAKE_TIMES)

sr = 24000  # match voice.wav (24 kHz mono)
n = int(sr * DUR)
x = np.zeros(n, dtype=np.float64)
rng = np.random.default_rng(7)

def click():
    L = int(0.03 * sr)
    return rng.normal(0, 1, L) * np.exp(-np.arange(L) / sr * 250)

def thud():
    L = int(0.18 * sr)
    t = np.arange(L) / sr
    env = np.exp(-t * 35)
    return (np.sin(2 * np.pi * 65 * t) * 0.9 + rng.normal(0, 1, L) * 0.4) * env

def add(s, at, g):
    i = int(at * sr)
    if i >= n:
        return
    e = min(n, i + len(s))
    x[i:e] += g * s[:e - i]

# --- typewriter clicks: one per character at 22 cps from each tag's t0 ---
type_cues = []
n_clicks = 0
for _key, txt, t0, _slot, _dx in be.TAGS:
    k = len(txt)
    type_cues.append([round(t0, 2), k])
    for j in range(k):
        add(click(), t0 + j / CPS, 0.12)
        n_clicks += 1

# --- stamp thuds ---
for t0 in THUDS:
    add(thud(), t0, 0.6)

# --- rope-draw scratches: soft draw sound over [t0, t0+du] per rope ---
scratch_cues = []
for _a, _b, t0, du in be.LINES:
    scratch_cues.append([round(t0, 2), round(du, 2)])
    L = int(du * sr)
    add(rng.normal(0, 1, L) * 0.5 * (1 + np.sin(np.arange(L) / sr * 90)), t0, 0.05)

# --- write wav (24 kHz mono 16-bit) + cues ---
out_wav = os.path.join(PROJ, "voice", "sfx_bed.wav")
w = wave.open(out_wav, "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
w.close()

cues = {"duration": DUR, "type": type_cues, "scratch": scratch_cues,
        "thud": THUDS, "whoosh": [], "shot": [], "tension": [],
        "note": "SFX only — no pad/drone/pulse (no music bed). Clicks at 22 cps, one thud per stamp slam (none here), one scratch per rope."}
json.dump(cues, open(os.path.join(PROJ, "voice", "sfx_cues.json"), "w"), indent=1)

peak = np.abs(x).max()
print(f"sfx_bed: {len(be.TAGS)} tags -> {n_clicks} clicks, {len(THUDS)} thuds, {len(be.LINES)} ropes -> {len(scratch_cues)} scratches")
print(f"duration {DUR:.2f}s, peak |x| {peak:.3f}, file {os.path.getsize(out_wav)} bytes")

def rms(a, b):
    i, j = int(a * sr), int(b * sr)
    seg = x[i:j]
    return float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0

t0_first = be.TAGS[0][2]
print(f"RMS at first tag t0={t0_first:.2f} [{t0_first:.2f},{t0_first+0.5:.2f}]: {rms(t0_first, t0_first+0.5):.4f}")
for t0 in THUDS:
    print(f"RMS at stamp thud {t0:.2f} [{t0:.2f},{t0+0.5:.2f}]: {rms(t0, t0+0.5):.4f}")
print(f"RMS at first rope {scratch_cues[0][0]:.2f}: {rms(scratch_cues[0][0], scratch_cues[0][0]+0.5):.4f}")
busy = sorted([t for t, _ in type_cues] + [t for t, _ in scratch_cues] + THUDS)
gap = None
for a, b in zip(busy, busy[1:]):
    if b - a > 2.5:
        gap = (a + 0.2, a + 2.2)
        break
if gap:
    print(f"RMS in gap [{gap[0]:.2f},{gap[1]:.2f}] (no tag/rope/thud): {rms(*gap):.4f}")
print(f"wrote {out_wav} + voice/sfx_cues.json")
