# Alexander the Great — SHORT (vertical 9:16, #17 in the doc-shorts run)

1080x1920, 30 fps, film 57.0 s = 1,710 frames (voice 54.97 s + 2.03 s tail).
Kokoro `am_liam` narration, reused — never regenerate. Kaz evidence-board
style, vertical fork of the Lincoln short engine. NO long exists for this
topic — every image gathered fresh from Wikimedia Commons (PD/CC, see
ASSETS.md). NEVER a generated fake photograph of a real person.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/alexander-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `alexander-short-captions.ass` (72 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (KILLED slam), 19 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (57.00 s) + `voice/sfx_cues.json`.
- `audit_shorts_alexander.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 14 photos (each used once) + `empire_map.png` (feathered
  background map, not a card). Gathered from Wikimedia Commons (see ASSETS.md).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from `~/workspace/long-form-videos/doc-shorts/alexander-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-alexander.yml` — proof: FULL film 0–1710 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-alexander-proof`.
- `render-kaz-shorts-alexander-full.yml` — full render, 3-chunk matrix [0,1,2],
  570 frames each (0–570, 570–1140, 1140–1710), artifacts
  `shorts-alexander-part-*`.
- `join-kaz-shorts-alexander.yml` — concat `-an`, verify 1,710 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `alexander-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-alexander-final` + `shorts-alexander-master`.

## Audit result

Run 4: **0 failures, 0 warnings**. Fixes along the way: L5 cluster cy 4200
(Row A centres off-frame at the top) + z 0.43/0.44 (z 0.45 clipped the
columns by 6-8px); hydaspes punch at the L6 line start 29.33, settled before
"India" 29.95 (a whip during caption 37 leaves no free caption slot);
mid-glide key 22.2 (Row B rope out of frame at 22.5-23.0); tag 6 dx +150
(ran 4px off the left edge at t0+0.4); 3 extra cross-link ropes (Rows B/D/E)
for the red-annotation gaps; F_SAMPLES moved off mid-whip moments
(2.2→2.5, 24.5→24.2, 38.0→35.0).

## Known deviations from the brief (named, not hidden)

- L4 "Issus" (16.93) NOT re-punched — the Issus mosaic was punched at the L1
  hook, and a whip to the top row and back inside 0.78s would break the glide
  to Gaugamela.
- L7 "Alexander" (38.62) NOT re-punched — the bust was punched at its L2
  naming; the mutiny beat holds the D/E cluster instead.
- Hydaspes punched at the L6 line start (29.33), 0.62s before "India" (29.95)
  is spoken — the camera is settled when the word lands.
- Babylon + Susa cards appear at L5 (named there as capitals seized) and are
  punched again at L8 (Babylon, death) — same card, camera revisit, not a
  photo reuse.
- Ropes run via the horizontal rail + column chains + cross-links, not direct
  centre-to-centre spokes (direct spokes would cross every intermediate photo).
- Pull-back to the full board completes at 55.5 s (during the CTA), not at
  CTA_T 53.0 — the cluster is held through the last caption ('channel' ends
  54.97) so the caption has a free band; the CTA text appears at 53.0 over the
  settling board.
- ONE stamp only: KILLED on Babylon (the death place). No HANGED equivalent —
  the story has no execution beat.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/alexander-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/alexander-s1/`.

NOTE (2026-12-06): the build ran from /var/tmp/alexander-build because the
home filesystem hit its disk quota (EDQUOT) mid-build; the scaffold + proof
report were copied back to the workspace paths when the quota allowed.
