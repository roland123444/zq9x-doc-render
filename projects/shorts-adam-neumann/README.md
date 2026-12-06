# Adam Neumann / WeWork — SHORT (vertical 9:16)

Third of the documentary-shorts run (1 short per long, 50 total). Lincoln was
the PILOT (format approved by the user 2026-12-06); this copies the proven
pattern (Thermopylae template). 1080x1920, 30 fps, film 56.9 s = 1,707 frames
(voice 54.89 s + 2.01 s tail). Kokoro `am_liam` narration, reused — never
regenerate. Kaz evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/adam-neumann-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `adam-neumann-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (WITHDRAWN slam on empty_office2), 21 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (56.90 s) + `voice/sfx_cues.json`.
- `audit_shorts_adam_neumann.py` — the audit gate. **0 failures, 0 warnings
  before any render** (run 3; run 1 had 14, run 2 had 3 — all first-pass
  caption slots / camera-hold fixes). Re-run after every engine/caption
  change; it re-writes `slots.json` + `caption_slots.json`, then re-run
  `make_captions.py` and re-audit.
- `assets/` — 15 photos (each used once), incl. `wework_logo.png` (board
  anchor card, no map in this story). Copied from the Neumann long's
  `adam-doc-v3/assets/`.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from
  `~/workspace/long-form-videos/doc-shorts/adam-neumann-s1/voice/`).

## Facts held (from the long's verified script.txt + FACT-NOTES.md)

- $47bn valuation (Jan 2019), $4.4bn SoftBank investment, S-1 figures
  ($1.8bn revenue, $1.6bn loss; $47bn owed vs ~$4bn), $5.9m "We" trademark
  sale, 47-day collapse (14 Aug → 30 Sep 2019) — all documented (S-1 /
  SoftBank announcements / Bloomberg).
- NOT used: the 12-minute Son meeting (disputed, accounts differ), the
  $1.7bn exit package, the $700m (REPORTED).
- No McKelvey portrait exists — L4 uses an office photo + name tag.
- WITHDRAWN stamp on `empty_office2.jpg` (a PLACE photo), never a body.
  NO KILLED stamps (no deaths in this story).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-adam-neumann.yml` — proof: FULL film 0–1707 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-adam-neumann-proof`.
- `render-kaz-shorts-adam-neumann-full.yml` — full render, 3-chunk matrix
  [0,1,2], 569 frames each (0–569, 569–1138, 1138–1707), artifacts
  `shorts-adam-neumann-part-*`.
- `join-kaz-shorts-adam-neumann.yml` — concat `-an`, verify 1,707 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `adam-neumann-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-adam-neumann-final` + `shorts-adam-neumann-master`.

## Audit result

`audit_shorts_adam_neumann.py` — **RESULT: 0 failures, 0 warnings**
(run 3). 15 photos each once, 4 papers, 11 tags, 21 ropes, 7 ovals,
1 WITHDRAWN stamp, 3 year cards (2011, 2019 x2). Captions: 71 events,
max rendered width 938 px (limit 940), 0 out of range, 0 internal gaps
>0.4 s. SFX: 116 clicks, 1 thud, 21 scratches, 56.90 s.
