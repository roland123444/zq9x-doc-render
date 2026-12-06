# Lance Armstrong — SHORT (vertical 9:16, #24)

Documentary short #24 of the 51-short rollout (one per long). 1080x1920,
30 fps, film 57.8 s = 1,734 frames (voice 55.84 s + 1.96 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine. No Armstrong long exists — all 14 photos
were gathered fresh from Wikimedia Commons for this short (see
`~/workspace/long-form-videos/doc-shorts/lance-armstrong-s1/BEAT-NOTES.md`).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/lance-armstrong-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `lance-armstrong-short-captions.ass` (70 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (STRIPPED/CONFESSED slams), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (57.80 s) + `voice/sfx_cues.json`.
- `audit_shorts_lance_armstrong.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py` and
  re-audit.
- `assets/` — 14 photos (each used once) + `france_map.png` (1999 Tour
  route, feathered background map, not a card).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/lance-armstrong-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-lance-armstrong.yml` — proof: FULL film 0–1734 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-lance-armstrong-proof`.
- `render-kaz-shorts-lance-armstrong-full.yml` — full render, 3-chunk matrix
  [0,1,2], 578 frames each (0–578, 578–1156, 1156–1734), artifacts
  `shorts-lance-armstrong-part-*`.
- `join-kaz-shorts-lance-armstrong.yml` — concat `-an`, verify 1,734 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `lance-armstrong-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-lance-armstrong-final` +
  `shorts-lance-armstrong-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings** (audit run 1 had 49 failures;
fixes: tdu punch cx 2410, 1-frame cut to the texas punch at 4.53, cluster
keys cx 1812, pull-back held at paris_2010 through the CTA start then slow
pull-back landing at 56.5, four ropes redrawn at the start of the camera
move toward their destination photo, medal oval t0 40.12, papers 1+2 moved
clear of the year-card box, cluster thresholds 8 photos + 1 paper; run 2
had 10 failures — three rope t0s were not word starts, fixed to 25.81 /
35.62 / 38.39, and the (f) caption overlaps cleared on the 2-pass slot
flow).

## Known deviations from the brief (named, not hidden)

- No free photo or video of the Oprah interview exists — the Oprah beat
  uses a document paper ("ON TELEVISION / WITH OPRAH WINFREY"), never a
  copyrighted Oprah photo or a YouTube rip.
- The 1990 Worlds photo is young Armstrong (1990, NOT 1993) — tagged
  "THE YOUNG CYCLIST" with no year claim; the 1993 year card carries the
  championship year.
- L2→L3 is a 1-frame cut (hold tdu until 4.50, punch texas at 4.53) — the
  caption spanning the old glide had no free slot anywhere mid-glide; the
  cut lands exactly on the word "Texas".
- Pull-back held at paris_2010 through the CTA start (53.8), then a slow
  pull-back landing on the full board at 56.5 — caption 66 spans the old
  pull-back glide.
- Four ropes draw at the start of the camera move toward their destination
  photo (lemond→freiburg 25.81, freiburg→jersey 35.62, paris_2010→medal
  38.39, madone→2010 43.72) so red is already on screen when the camera
  arrives (gate l); all four t0s are word starts.
- Cluster holds show 8 photos + 1 paper, not 10 + 2 — only 10 photos have
  appeared by 31.7 and the Row A centres sit above the frame at z 0.44.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/lance-armstrong-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/lance-armstrong-s1/`.
