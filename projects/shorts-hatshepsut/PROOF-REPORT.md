# PROOF REPORT — Hatshepsut documentary short (#44 of 51)

- File: `hatshepsut-short.mp4`
- Size: 6,142,232 bytes (6.1 MB, < 100 MB)
- md5: `f89b8ec8fa366a1b3d6ad5230565d5a2`
- Duration: 54.70 s (45–59 s required)
- Resolution: 1080x1920, 30 fps, h264 + AAC
- Frames: **1641 exact** (expected 1641)
- Voice: prep voice md5 026df8506f509a70e66dd935841265dc (Kokoro am_liam, NOT regenerated)
- Audit gates (a)–(t): **0 failures, 0 warnings** (audit_shorts_hatshepsut.py, pre-render)
- Engine commit: 656499ece0bc50082f18edfb131c9ac6bae76883 (proof run 47964116451
  and full run 47965051988 ran on this identical commit)
- Full render: run 47965051988 (chunks 0/1/2, 547 frames each, all success)
- Join: run 47966678302 (2m42s, success)
- Artifacts: `shorts-hatshepsut-final` (this file), `shorts-hatshepsut-master`
  (CRF-18 board master, for caption re-burns)

## Audio (measured on the delivered file, not the stream list)
- volumedetect: mean_volume -16.5 dB, max_volume -1.2 dB
- PCM peak 0.858, RMS 0.1496 — real audio, not silent, not clipped
- SFX typewriter clicks measured: tag-typing windows 0.53–2.93 s and
  3.40–7.43 s show dense transients (p95 0.59/0.54, hundreds of 5 ms windows
  >0.10); the 2.93–3.31 s voice pause is near-silent (median 0.0002, max
  0.0349) — clicks are tied to tag typing, as designed. 287 clicks, 2 thuds,
  17 scratches in the bed.

## Pixel proof (frames extracted from the delivered file, viewed + measured)
- 1.0 s (hook): defaced Amun relief + red oval + rope rail, tag
  "ERASED FRO_" typing, caption "erase her from" fully readable.
  Hook word "erase" spoken 0.53–0.88 s (inside first 3 s).
- 8.5 s: kneeling statue punch (false beard visible), tag "HATSHEPSUT _"
  typing, caption "Hatshepsut was a" readable; ERASED stamp on defaced Amun.
- 12.0 s: year card "1479 BC" big bold serif, fully readable, over sphinx
  statue + map; ERASED stamp on cartouche; caption "seventy-nine" readable
  (assigned bottom slot, y 1748–1789).
- 23.8 s: temple exterior punch + red oval, tag "DEIR _" typing, caption
  "temple at Deir" readable.
- 35.8 s: year card "1458 BC" big bold, fully readable; caption
  "fifty-eight before" readable.
- 44.8–45.5 s: temple pano punch; oval draws on over ~1 s and is a complete
  closed loop by 45.5 s; tags "SMASHED, NOT ERASED" and
  "HER TEMPLE STILL STA_" visible; caption "temple still stands" readable.
- 49.5 s: temple pano punch + oval, tag "THE T_" typing, caption
  "the temple that" readable.
- 51.5 s + 52.5 s (CTA, gate (s) measured in pixels):
  - Title "HATSHEPSUT": red, x 198–869, width 671 px (limit 1000),
    margins L198/R211 (>= 40)
  - SUB1 "THE WOMAN THEY TRIED TO DELETE": x 184–894, width 710 px,
    margins L184/R186
  - SUB2 "WATCH THE FULL STORY ON THE CHANNEL": x 139–955, width 816 px,
    margins L139/R125
  - Caption "Watch the full" readable (y 1383–1438)
- Captions present and fully readable at all 9 sampled times; red pixels
  present in every sampled frame (4,527–44,578 px); all sampled tags fully
  in frame (gate (t)).

## Known blemish (named, not hidden)
- At ~35.8 s the "1458 BC" year card covers the first letter of the
  "THIRTY-ONE MYRRH TREES" tag: it reads "HIRTY-ONE MYRRH TREES" for the
  ~1.7 s the year card overlaps the tag's life (35.15–36.84 s). The tag stays
  legible in context and the narration says "thirty-one" at that moment.
  Not an audit-gate failure (gates check year-card vs papers, not vs tags).
  Rework (shift year card 2 or the tag) would need a fresh proof + full
  render + join; coordinator to decide.

## Delivery note
- Goal-files copy (`.../files/doc-shorts/hatshepsut-short.mp4`) could NOT be
  written: /home is EDQUOT-blocked at delivery time (writes fail with
  "Disk quota exceeded" despite 48G free). The verified final lives as the
  GitHub artifact `shorts-hatshepsut-final` from join run 47966678302
  (durable) and in /tmp/hat-final/hatshepsut-short.mp4 (tmpfs, NOT durable).
  Re-copy to goal files once the quota clears and re-check size + md5 60 s
  after copying.
