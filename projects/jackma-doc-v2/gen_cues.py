#!/usr/bin/env python3
"""Generate cues.json for sfx_bed.py from the board plan in board_engine.py.
- type: one click-train per typewriter tag (t0, n_chars, text) — 34 tags.
- scratch: one soft draw sound per rope (rope t0, rope du) — 79 ropes.
- whoosh: one soft whoosh per year card (21), per chapter card (5), the
  map-route visit (337.10) and the reveal (611.19).
Run on GitHub in the join workflow (no local render needed).
"""
import re, json, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else '.'
src = open(f'{BASE}/board_engine.py').read()

def fnum(s):
    return float(s)

# tags: ((ax, ay), 'TEXT', t0, (ox, oy))
tags = re.findall(r"\(\([\d.]+,\s*[\d.]+\),\s*'([^']+)',\s*([\d.]+),", src)
# ropes: ((ax, ay), (bx, by), t0, du, "kind")
ropes = re.findall(r"\(\([\d.]+,\s*[\d.]+\),\s*\([\d.]+,\s*[\d.]+\),\s*([\d.]+),\s*([\d.]+),", src)
years = re.findall(r'\("(\d{4})",\s*([\d.]+)\)', src)
chapters = re.findall(r'CHAPTER_CARDS = \[(.*?)\]', src, re.S)[0]
chap_t0s = [float(t) for t in re.findall(r'\(([\d.]+),', chapters)]

cues = {
    "duration": 648.12,
    "type": [[float(t0), len(txt), txt] for txt, t0 in tags],
    "scratch": [[float(t0), float(du)] for t0, du in ropes],
    "whoosh": [[float(t0), 0.18] for _, t0 in years]
              + [[t, 0.15] for t in chap_t0s]
              + [[337.10, 0.15], [611.19, 0.20]],
}
json.dump(cues, open(f'{BASE}/cues.json', 'w'), indent=1)
print(f"cues: {len(cues['type'])} tags, {len(cues['scratch'])} ropes, "
      f"{len(cues['whoosh'])} whooshes")
