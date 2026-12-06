# Theranos — SHORT (vertical 9:16, #13 in the doc-shorts run)

13th of the documentary-shorts run (1 short per long, 50 total). 1080x1920,
30 fps, film 54.5 s = 1,635 frames (voice 52.51 s + 1.99 s tail). Kokoro
`am_liam` narration, reused from prep — never regenerate. Kaz evidence-board
style, vertical fork of the Lincoln short engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/theranos-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
  No background map (the Theranos long has no map — bare board).
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `theranos-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (FRAUD slam), 16 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (54.50 s) + `voice/sfx_cues.json`.
- `audit_shorts_theranos.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
  Year cards are matched by exact spoken start time (the word "two" is
  shared by 2002/2014/2015/2022), and the caption-slot screen treats the
  year-card box as a blocker.
- `assets/` — 14 photos (each used once), no map. Copied from the Theranos
  long's assets (`theranos-doc/assets/`). No KILLED stamps, no body photo,
  no logo recreation.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/theranos-s1/voice/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-theranos.yml` — proof: FULL film 0–1635 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-theranos-proof`.
- `render-kaz-shorts-theranos-full.yml` — full render, 3-chunk matrix [0,1,2],
  545 frames each (0–545, 545–1090, 1090–1635), artifacts
  `shorts-theranos-part-*`.
- `join-kaz-shorts-theranos.yml` — concat `-an`, verify 1,635 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `theranos-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-theranos-final` + `shorts-theranos-master`.

## Audit result

Run 4 (2026-12-06): **0 failures, 0 warnings** (run 1 had 22 failures;
fixes: year cards per-card TC/BC/TR (2014 x2 BC, 2015 TR — papers crossed
the TC band), Row B + Row C slide keys (22.4, 27.6) for the mid-whip red
dead zones, Row F cross-link rope at y=5700 (red in frame on the Row F
glide), glide key 47.7 → 47.9, F_SAMPLES 32.0 → 31.0 and 47.5 → 47.0
(mid-whip framings), SFX bed re-run for the 17th rope).

## Known deviations from the brief (named, not hidden)

- holmes_stage is NOT re-punched at L2 "Theranos" (7.7) or L5 "valued"
  (28.65) — punched at its L1 naming (2.19, "nine" / $9bn).
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- Pull-back to the full board completes at 52.5 s (during the CTA), not at
  CTA_T 50.5 — the Row E/F cluster is held while the last captions run;
  the CTA text appears at 50.5 over the settling board.
- The $9 billion valuation is a REPORTED funding-round figure (FACT-NOTES
  #11); the Edison's "15 of 240+" is the WSJ former-employee figure
  (FACT-NOTES #21); "guilty of fraud" is shorthand for the four
  investor-fraud counts — all as in the long.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/theranos-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/theranos-s1/`.
