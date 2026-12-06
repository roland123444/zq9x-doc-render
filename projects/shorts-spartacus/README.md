# Spartacus — SHORT (vertical 9:16)

Second of the documentary-shorts run (1 short per long, 50 total); Lincoln was
the pilot. 1080x1920, 30 fps, film 58.5 s = 1,755 frames
(voice 56.52 s + 1.98 s tail). Kokoro `am_liam` narration, reused — never
regenerate. Kaz evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/spartacus-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `spartacus-short-captions.ass` (69 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (KILLED slams), 22 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (58.50 s) + `voice/sfx_cues.json`.
- `audit_shorts_spartacus.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 14 photos (each used once) + `spartacus_map.png` (feathered
  background map, not a card). Copied from the Spartacus long's v3 assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from `~/workspace/long-form-videos/doc-shorts/spartacus-s1/voice/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-spartacus.yml` — proof: FULL film 0–1755 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-spartacus-proof`.
- `render-kaz-shorts-spartacus-full.yml` — full render, 3-chunk matrix [0,1,2],
  585 frames each (0–585, 585–1170, 1170–1755), artifacts
  `shorts-spartacus-part-*`.
- `join-kaz-shorts-spartacus.yml` — concat `-an`, verify 1,755 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `spartacus-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-spartacus-final` + `shorts-spartacus-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings** (run 1: 42 failures; run 2: 25
failures; run 3: 1 failure — paper2/paper4 20px world overlap — fixed by
moving paper4 to (1800,2600), then re-audited 0/0, captions re-run with the
assigned slots, re-audited 0/0). Fixes along the way: foyatier oval t0 to the
"crucified" word start; year-card windows (73 BC 7.0–8.2, 71 BC 41.38–43.88);
paper1 t0 moved to L2 (7.15) so it stays off the opening punches; paper4 to
the Row A/B gap; tag5 slot "above" the mosaic; cross-link ropes Rows B–F so
red stays visible during the cross-column whips; cluster keys z 0.43/0.44 so
both columns sit fully in frame; L8 cluster held through CTA_T (54.5) with
the pull-back completing at 56.0 so captions 65/66 sit in a static band.

## Known deviations from the brief (named, not hidden)

- L5 "Rome" (26.86) / L8 "Spartacus" (39.23, 44.30) NOT re-punched — punched
  at first naming (forum / barrias).
- Ropes run via the horizontal rail + column chains + row cross-links, not
  direct centre-to-centre spokes (direct spokes would cross every
  intermediate photo).
- "SIX THOUSAND CRUCIFIED" paper is 900 wide, not ~500 (two lines, fits the
  middle gap).
- Pull-back to the full board completes at 56.0 s (during the CTA), not at
  CTA_T 54.5 — the cluster is held through captions 65/66 ('men who
  crucified him' / 'him Watch the') so they have a free band; the CTA text
  appears at 54.5 over the cluster, then the board pulls back behind it.
- The 70,000 figure is attributed to "the ancient writers" (FACT-NOTES #13:
  inflated); the Alps turn-back gives no explanation (FACT-NOTES #23:
  disputed); Spartacus's death uses only the agreed facts — fell fighting,
  body never found (FACT-NOTES #35: manner disputed). Pompey is not named.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/spartacus-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/spartacus-s1/`.
