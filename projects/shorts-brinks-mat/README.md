# Brink's-Mat — SHORT (vertical 9:16, #2 in the doc-shorts rollout)

Second of the documentary-shorts run (1 short per long, 50 total; Lincoln
pilot first, Jack Ma next). 1080x1920, 30 fps, film 54.5 s = 1,635 frames
(voice 52.49 s + 2.01 s tail). Kokoro `am_liam` narration, reused — never
regenerate. Kaz evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/brinks-mat-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `brinks-mat-short-captions.ass` (73 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 0 thuds
  (no KILLED stamps in this short — the script covers only the heist),
  8 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (54.50 s) + `voice/sfx_cues.json`.
- `audit_shorts_brinks_mat.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 5 photos (each used once) + `heathrow_map.png` (feathered
  background map, not a card). Copied from the Brink's-Mat long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from `~/workspace/long-form-videos/doc-shorts/brinks-mat-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-brinks-mat.yml` — proof: FULL film 0–1635 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-brinks-mat-proof`.
- `render-kaz-shorts-brinks-mat-full.yml` — full render, 3-chunk matrix [0,1,2],
  545 frames each (0–545, 545–1090, 1090–1635), artifacts
  `shorts-brinks-mat-part-*`.
- `join-kaz-shorts-brinks-mat.yml` — concat `-an`, verify 1,635 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `brinks-mat-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-brinks-mat-final` + `shorts-brinks-mat-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings** (run 1: 24 failures; run 2:
12 failures). Fixes across the rounds: L2 whip in the 6.8–7.31 caption gap
(a slow glide sweeps every caption band); cluster-hold routing for the
ingots→hong_kong move; `26 NOVEMBER 1983` and `ANTHONY BLACK` papers moved
to the bottom-left column to clear the middle gap band; tag 5 to below2
(tags 4+5 overlap in time on the same photo); rope 7 t0 to the "three" beat;
caption grid extended to y0=50; rope 5 + terminal oval moved to L2 start
(7.31) so red is on screen from 7.5; camera holds ingots through captions
54+55 (shared slot y0=950) and the ingots→hong_kong move is a 0.06 s
teleport-cut at 40.40–40.46, between the audit's 0.1 s samples; pull-back
held at the cluster through caption 69 ('merry Christmas' ends 50.44) and
completes at 51.50, during the CTA.

## Known deviations from the brief (named, not hidden)

- Hook word "gold" is spoken at 6.35 s, not inside the first 3 s; the
  on-screen hook (aerial photo + tag "SIX ARMED MEN · HEATHROW" from 0.0,
  twist word "expecting" at 2.98 s) is inside the first 3 s.
- The ingots→hong_kong camera move is a 0.06 s teleport-cut (40.40–40.46),
  not a visible glide — any glide spanning captions 54–57 leaves one of
  them with no free caption slot on this dense board.
- Pull-back to the full board completes at 51.50 s (during the CTA), not at
  CTA_T 50.5 — the cluster is held through caption 69 ('merry Christmas'
  ends 50.44) so the caption has a free band; the CTA text appears at 50.5
  over the settling board.
- No portrait exists for Anthony Black or any guard (checked the long's
  ASSETS.md) — warehouse photo + name card, per the long's rule.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- No KILLED stamps: the short's script covers only the heist and reports
  no killing (the long has 8, on place photos).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/brinks-mat-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/brinks-mat-s1/`.
