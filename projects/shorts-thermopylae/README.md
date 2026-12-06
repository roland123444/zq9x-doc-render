# Thermopylae — SHORT (vertical 9:16)

Second of the documentary-shorts run (1 short per long, 50 total). Lincoln was
the PILOT (format approved by the user 2026-12-06); this copies the proven
pattern. 1080x1920, 30 fps, film 52.5 s = 1,575 frames (voice 50.48 s +
2.02 s tail). Kokoro `am_liam` narration, reused — never regenerate. Kaz
evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/thermopylae-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `thermopylae-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (KILLED slam on Kolonos), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (52.50 s) + `voice/sfx_cues.json`.
- `audit_shorts_thermopylae.py` — the audit gate. **0 failures before any
  render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py` and
  re-audit.
- `assets/` — 14 photos (each used once) + `campaign_map.png` (feathered
  background map, not a card). Copied from the Thermopylae long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from
  `~/workspace/long-form-videos/doc-shorts/thermopylae-s1/voice/`).

## Facts held (from the long's verified script.txt + FACT-NOTES.md)

- NO army number anywhere (Herodotus's figures are flagged INFLATED, #27).
- Ephialtes-for-a-reward follows Herodotus's account only (#17).
- "Three days" follows the long's framing (seven days total, three of
  battle, #9). The 400 Thebans are left out (they surrendered, #24).
- No "molon labe" (attributed to Plutarch, not used).
- Leonidas has NO portrait from life — `leonidas_head.jpg` is an
  uncertain-attribution marble, never presented as a portrait.
- Ephialtes has no portrait anywhere — name card only; the coastline
  stands in for the mountain path.
- KILLED stamp on `kolonos.jpg` (a PLACE photo), never a body.

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-thermopylae.yml` — proof: FULL film 0–1575 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-thermopylae-proof`.
- `render-kaz-shorts-thermopylae-full.yml` — full render, 3-chunk matrix
  [0,1,2], 525 frames each (0–525, 525–1050, 1050–1575), artifacts
  `shorts-thermopylae-part-*`.
- `join-kaz-shorts-thermopylae.yml` — concat `-an`, verify 1,575 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `thermopylae-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-thermopylae-final` + `shorts-thermopylae-master`.

## Audit result

(to be filled)
