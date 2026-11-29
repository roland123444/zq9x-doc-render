#!/usr/bin/env python3
"""Jack Ma v3 — SFX bed, synthesized (no downloads). SFX ONLY: no drone pad,
no pulse, no music bed — the voice stays the lead. (Gate k, user rule
2026-11-29: typewriter key-clicks under every typing tag, soft draw sound
when a rope draws, soft whoosh on year-card rolls.)
Usage: python3 sfx_bed.py cues.json out.wav
cues.json = {"duration": 648.12, "type": [[start_s, n_chars, text], ...],
             "scratch": [[start_s, dur_s], ...], "whoosh": [[start_s, gain], ...]}
Derived from Kaz sound_bed.py (click / whoosh / scratch); the pad, pulse,
tension, film and engine beds are deliberately NOT built.
"""
import numpy as np, wave, json, sys
c = json.load(open(sys.argv[1])); sr = 48000; D = c["duration"]; n = int(sr*D)
rng = np.random.default_rng(3)
x = np.zeros(n)

def add(s, at, g):
    i = int(at*sr); e = min(n, i+len(s)); x[i:e] += g*s[:e-i]

def whoosh(d=.6):
    L = int(d*sr); r = rng.normal(0, 1, L); env = np.sin(np.linspace(0, np.pi, L))**2
    y = np.zeros(L); a = 0
    for k in range(L):
        a += (.02+.25*env[k])*(r[k]-a); y[k] = a
    return y*env/(np.abs(y).max()+1e-9)

def click():
    L = int(.03*sr)
    return rng.normal(0, 1, L)*np.exp(-np.arange(L)/sr*250)

W = whoosh()
for a, g in c.get("whoosh", []):
    add(W, a, g)
for s, k, txt in c.get("type", []):
    # tag typing is 10 chars/s (board_engine); a click per character,
    # spaces softer (space bar).
    for j, ch in enumerate(txt[:k]):
        add(click(), s+j/10, .05 if ch == ' ' else .12)
for a, d in c.get("scratch", []):
    L = int(d*sr); add(rng.normal(0, 1, L)*.5*(1+np.sin(np.arange(L)/sr*90)), a, .04)

w = wave.open(sys.argv[2], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1)*32767).astype(np.int16).tobytes()); w.close()
print(f"sfx bed written: {sys.argv[2]}, {D}s, "
      f"{len(c.get('type', []))} tag click-trains, "
      f"{len(c.get('scratch', []))} rope scratches, "
      f"{len(c.get('whoosh', []))} whooshes")
