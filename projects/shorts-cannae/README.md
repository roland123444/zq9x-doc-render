# Cannae — SHORT (vertical 9:16)

Doc short in the run (1 short per long, 50 total). Lincoln was the PILOT
(format approved by the user 2026-12-06); this copies the proven pattern
from the Thermopylae short. 1080x1920, 30 fps, film 58.5 s = 1,755 frames
(voice 56.52 s + 1.98 s tail). Kokoro `am_liam` narration, reused — never
regenerate. Kaz evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/cannae-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `cannae-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 3 thuds
  (KILLED slams on battlefield / legion_attack / curia_julia), 18 rope-draw
  scratches. Output: `voice/sfx_bed.wav` (58.50 s) + `voice/sfx_cues.json`.
- `audit_shorts_cannae.py` — the audit gate. **0 failures before any
  render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py` and
  re-audit.
- `assets/` — 14 photos (each used once) + `hannibal_route.png` (feathered
  background map, not a card). Copied from the Cannae long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from
  `~/workspace/long-form-videos/doc-shorts/cannae-s1/voice/`).

## Facts held (from the long's verified script.txt + FACT-NOTES.md)

- The 70,000 dead is POLYBIUS'S figure and DISPUTED (Livy ~48,000, #24);
  the voice attributes it ("Polybius says...").
- The blame question (Varro reckless vs Paullus cautious) is DISPUTED (#12);
  the short never declares Varro guilty, only that he escaped.
- No contemporary portrait of Hannibal exists (#36) — `hannibal_bust.jpg`
  is a later work, never presented as a portrait from life. Paullus and
  Varro have NO portrait anywhere — substitutes only, never fabricated.
- KILLED stamps on PLACE photos only (battlefield, legion_attack,
  curia_julia), never bodies.

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-cannae.yml` — proof: FULL film 0-1755 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-cannae-proof`.
- `render-kaz-shorts-cannae-full.yml` — full render, 3-chunk matrix
  [0,1,2], 585 frames each (0–585, 585–1170, 1170–1755), artifacts
  `shorts-cannae-part-*`.
- `join-kaz-shorts-cannae.yml` — concat `-an`, verify 1,755 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `cannae-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-cannae-final` + `shorts-cannae-master`.

## Audit result

 — run 5: **0 failures, 0 warnings** (run 1: 18,
run 2: 9, run 3: 9, run 4: 8 — fixed in code: P1 paper 1550->1750, rope
endpoint onto the battlefield bottom edge, cross-links Rows C/D added +
Row E t0 41.17, L2 cluster z 0.55, static map hold through the year card,
legion punch z 0.95 + hold through caption 18, early memorial arrival).
- 14 photos each once, 4 papers, 10 tags, 20 ropes, 5 ovals, 3 KILLED stamps, 1 year card.
- Captions: 74 events, max rendered width 940 px (limit 940), 0 out-of-range, 0 internal gaps >0.4 s.
- SFX bed: 128 clicks, 3 thuds, 20 rope scratches, 58.50 s.
