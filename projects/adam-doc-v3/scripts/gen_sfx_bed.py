"""Adam Neumann v3 SFX bed: typewriter clicks + rope-draw scratch, synthesized.
NO drone pad, NO music bed — voice + quiet SFX only (user rule).

Usage: python3 gen_sfx_bed.py sfx_events.json bed.wav [duration_s]
  sfx_events.json = {"type": [[start_s, n_chars], ...],
                     "scratch": [[start_s, dur_s], ...]}
  - type: one key-click per character at 10 chars/s (matches the MONO 44 /
    10 cps tag typing in board_engine.py). Kaz click recipe: 30ms noise
    burst with exponential decay, gain 0.06.
  - scratch: soft rope-draw noise for the 1.0s a rope draws (Kaz recipe:
    noise * 0.5*(1+sin(90*t)), gain 0.025).
Output: 48kHz mono 16-bit WAV, duration_s (default 725.78 = DUR).
The join workflow generates this on the runner and mixes it under the
loudnormed voice with amix (bed quiet, peaks ~-16 dBFS).
"""
import numpy as np, wave, json, sys

events = json.load(open(sys.argv[1]))
out_path = sys.argv[2]
D = float(sys.argv[3]) if len(sys.argv) > 3 else 725.78
sr = 48000
n = int(sr * D)
x = np.zeros(n, dtype=np.float64)
rng = np.random.default_rng(3)


def add(s, at, g):
    i = int(at * sr)
    if i >= n:
        return
    e = min(n, i + len(s))
    x[i:e] += g * s[:e - i]


def click():
    L = int(0.03 * sr)
    return rng.normal(0, 1, L) * np.exp(-np.arange(L) / sr * 250)


for s, k in events.get("type", []):
    for j in range(int(k)):
        add(click(), s + j / 10.0, 0.06)  # 10 chars/s, matches tag typing
for a, d in events.get("scratch", []):
    L = int(float(d) * sr)
    add(rng.normal(0, 1, L) * 0.5 * (1 + np.sin(np.arange(L) / sr * 90)), a, 0.025)

peak = np.abs(x).max()
print(f"SFX bed: {len(events.get('type', []))} type events, "
      f"{len(events.get('scratch', []))} rope draws, "
      f"duration {D}s, peak {peak:.3f} ({20 * np.log10(peak + 1e-9):.1f} dBFS)")
w = wave.open(out_path, "wb")
w.setnchannels(1)
w.setsampwidth(2)
w.setframerate(sr)
w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
w.close()
print(f"wrote {out_path}")
