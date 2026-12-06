# Carlos Ghosn — SHORT (vertical 9:16)

Third of the documentary-shorts run (1 short per long, 50 total). Lincoln was
the PILOT (format approved by the user 2026-12-06); this copies the proven
Thermopylae pattern. 1080x1920, 30 fps, film 56.6 s = 1,698 frames (voice
54.56 s + 2.04 s tail). Kokoro `am_liam` narration, reused — never regenerate.
Kaz evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/carlos-ghosn-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `carlos-ghosn-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (ESCAPED slam on Beirut), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (56.60 s) + `voice/sfx_cues.json`.
- `audit_shorts_carlos_ghosn.py` — the audit gate. **0 failures before any
  render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py` and
  re-audit.
- `assets/` — 14 photos (each used once). No background map in this short
  (the long's assets hold no map — MAP_KEY is None, plain board). Copied
  from the Carlos Ghosn long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from
  `~/workspace/long-form-videos/doc-shorts/carlos-ghosn-s1/voice/`).

## Facts held (from the long's verified script.txt + FACT-NOTES.md)

- "Music box" is the title's popular telling; L7 uses the long's "audio
  equipment case" wording — neither presented as the settled container
  (REPORTED, FACT-NOTES #22). The music_box image is a display stand,
  labelled ILLUSTRATIVE, NOT the actual escape case.
- Holes drilled so he could breathe: REPORTED (FACT-NOTES #23); the "70"
  count is not used. The charges are ALLEGED, denied by Ghosn (#13).
- 108 days is the FIRST detention only (FACT-NOTES #16); the ~130-day
  total across both spells is NOT used here.
- Carole has no portrait anywhere — name card only. No Osaka photo —
  the shinkansen stands in for the bullet-train-to-Osaka beat.
- No deaths in this story — NO KILLED stamp; one ESCAPED stamp on the
  Beirut place photo.
- The long's known blemish (caption burned over the typing "BULLET
  TRAIN" tag at 400.5s) must NOT be reproduced — the audit's (t) screen
  keeps every caption clear of every typing tag.

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-carlos-ghosn.yml` — proof: FULL film 0–1698 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-carlos-ghosn-proof`.
- `render-kaz-shorts-carlos-ghosn-full.yml` — full render, 3-chunk matrix
  [0,1,2], 566 frames each (0–566, 566–1132, 1132–1698), artifacts
  `shorts-carlos-ghosn-part-*`.
- `join-kaz-shorts-carlos-ghosn.yml` — concat `-an`, verify 1,698 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `carlos-ghosn-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-carlos-ghosn-final` + `shorts-carlos-ghosn-master`.

## Audit result

(to be filled)
