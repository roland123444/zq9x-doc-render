# PROOF REPORT — $1 Billion Heist documentary short (#49 of 51)

- File: `billion-heist-short.mp4`
- Size: 4,161,750 bytes (4.0 MB, < 100 MB)
- md5: `efa5fe0f0cf58f9d3b89003804d26f26`
- Duration: 55.80 s (45–59 s required)
- Resolution: 1080x1920, 30 fps, h264 + AAC
- Frames: **1674 exact** (expected 1674)
- Voice: prep voice md5 f814c8943497e45b86e727d3ec0621b6 (Kokoro am_liam, NOT regenerated)
- Audit gates (a)–(t): **0 failures, 0 warnings** (audit_shorts_billion_heist.py, pre-render, run twice)
- Engine commit: b35104c7bf9a0a4018da04622a237367c104226f (proof run 47984123072,
  full run 47985651412 and join run 47986381499 all ran on this identical commit)
- Proof render: run 47984123072 (9m12s, success; proof_v01.mp4, 1674 frames,
  mean −15.9 dB / max −1.1 dB)
- Full render: run 47985651412 (chunk 0 2m55s, chunk 1 2m55s, chunk 2 5m4s,
  558 frames each, all success, verified in-workflow)
- Join: run 47986381499 (2m25s, success; concat -an, mux voice + SFX bed
  loudnorm −15, captions burned, CRF-30)
- Artifacts: `shorts-billion-heist-final` (this file), `shorts-billion-heist-master`
  (CRF-18 board master, 537,647,946 B, for caption re-burns)

## Audio (measured on the delivered file, not the stream list)
- volumedetect: mean_volume -16.5 dB, max_volume -0.8 dB
- PCM peak 0.879, RMS 0.1496 — real audio, not silent, not clipped
- SFX typewriter clicks measured: tag-typing windows show dense transients
  (tag1 0.0–1.0 s: 437 samples >0.5, max 0.874; tag2 5.96–6.7 s: 286 samples
  >0.5, max 0.879); the 2.75–3.05 s voice pause between L1/L2 is true
  digital silence (max 0.000) — clicks are tied to tag typing, as designed.
  297 clicks, 1 thud, 17 scratches in the bed.

## Pixel proof (frames extracted from the delivered file, viewed + measured)
- 1.0 s (hook): Baghdad bank photo (641 px wide) + red rail/rope, tag
  "$1 BILLION — BEFORE SU_" typing with cursor, caption "walked out of"
  fully readable (x 290–793, y 1383–1438). Hook word "sunrise" spoken
  2.0–2.68 s (inside first 3 s).
- 6.3 s: year card "2003" big bold serif, fully readable, over the CBI
  tower photo with red oval; tag "18 MARC_" typing. Caption present
  (x 216–861, y 1383–1438).
- 11.7 s: Qusay portrait punch + red oval around the face, rope rail +
  spoke, tag "QUSAY — T_" typing (portrait soft — known blemish).
- 17.2 s: $100 bill punch + red oval, tag "$900 MIL_" typing.
- 25.2 s: truck convoy punch + red oval, rope chain, tag "THREE TRUC_"
  typing. Caption at 25.5 s is absent for 0.20 s — a genuine inter-chunk
  word gap ("onto three trucks" ends 25.38, "box after box" starts 25.58);
  caption resumes at 25.9 s ("box after box", x 302–782), verified in
  pixels. Not a defect.
- 32.6 s: bank re-punch + red oval, tag "THE BIGG_" typing, Qusay below
  with oval, ropes + map visible.
- 35.6 s: Iraq map card + red oval, tag "BOMBS OVE_" typing — map/date
  card only, no graphic war imagery.
- 41.8 s: $100 bill (full scan) punch + oval, tag "$650 MILLI_" typing,
  previous tag "PALACES AND HIDING PLACES" fading at top, rope chain down
  the column, bank tower + Saddam portrait below.
- 48.6 s: Mosul house (rubble aftermath, PLACE photo) with big red KILLED
  stamp + red oval, rope spoke; caption "in a gun" fully readable.
  The stamp is on the place photo only — no body photo anywhere.
- 52.5 s + 53.5 s (CTA, gate (s) measured in pixels on the proof frame
  and re-checked on the final):
  - Title "$1 BILLION HEIST": red, x 94–989, width 896 px (limit 1000),
    margins L94/R90 (>= 40)
  - SUB1 "THE BIGGEST BANK HEIST IN HISTORY": x 148–933, width 786 px,
    margins L148/R146
  - SUB2 "WATCH THE FULL STORY ON THE CHANNEL": x 127–956, width 830 px,
    margins L127/R123
  - Caption "Watch the full" (52.5 s) and "channel" (53.5 s) fully readable
    (y 1383–1438), no overlap with the CTA lines
- Captions present and fully readable at all sampled times (1.0, 6.5,
  25.9, 48.6, 49.5, 52.5, 53.5 s; 70 events, max width 935 px); red pixels
  present in every sampled frame (4,511–36,708 px); photos B&W
  (median channel spread 0–6 outside red marks); all sampled tags fully
  in frame (gate (t)). Camera motion measured: same-hold mean|diff|
  3.31 (tag typing) and 3.50 (drift); 5 s-apart frames 33.25 and 56.98.

## Known blemishes (named, not hidden)
- Qusay portrait is 113×117 px (only verified portrait found) — soft at
  punch-in (visible at 11.7 s).
- Cash-stack photo is 260×180 px — soft at punch-in.
- Bank photos are contemporary Baghdad (2016 skyline / modern CBI tower),
  not 2003 — no free 2003 bank HQ photo exists on Commons.
- At 6.3 s the "2003" year card covers most of the CBI tower photo (by
  design, same as the Hatshepsut year cards); the tower is visible around
  the year text.
- The 25.5 s caption gap (0.20 s) is a genuine word gap, not a missing
  caption (see 25.2 s above).

## Credits (description — CC photos only, per user rule)
- Central Bank of Iraq skyline (bank): David Stanley, CC BY 2.0
- Republican Palace aerial (palace): jim.gordon, CC BY 2.0
- Iraq location map (iraq_map): Masterworld1000, CC BY-SA 4.0
- Baghdad CBI tower (bank_tower): Zahraa Alshammari, CC BY-SA 4.0
- All other photos are public domain (no credit).
