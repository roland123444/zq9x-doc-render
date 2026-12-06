# Pompeii — SHORT (vertical 9:16)

Third of the documentary-shorts run (1 short per long, 50 total). Lincoln was
the PILOT (format approved by the user 2026-12-06); this short copies the
proven pattern. 1080x1920, 30 fps, film 55.8 s = 1,674 frames (voice 53.80 s
+ 2.00 s tail). Kokoro `am_liam` narration, reused — never regenerate. Kaz
evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/pompeii-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
  NO year card (no year spoken); KILLED stamp on aerial, BURIED stamp on
  house_faun; john_martin + bryullov are paintings (tags say so).
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `pompeii-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (KILLED/BURIED slams), 16 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (55.80 s) + `voice/sfx_cues.json`.
- `audit_shorts_pompeii.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 14 photos (each used once) + `bay_map.png` (1794 map of the
  Gulf of Naples, feathered background map, not a card). Copied from the
  Pompeii long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from `~/workspace/long-form-videos/doc-shorts/pompeii-s1/voice/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-pompeii.yml` — proof: FULL film 0–1674 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-pompeii-proof`.
- `render-kaz-shorts-pompeii-full.yml` — full render, 3-chunk matrix [0,1,2],
  558 frames each (0–558, 558–1116, 1116–1674), artifacts
  `shorts-pompeii-part-*`.
- `join-kaz-shorts-pompeii.yml` — concat `-an`, verify 1,674 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `pompeii-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-pompeii-final` + `shorts-pompeii-master`.

## Audit result

(See PROOF-REPORT.md in ~/workspace/long-form-videos/doc-shorts/pompeii-s1/.)
