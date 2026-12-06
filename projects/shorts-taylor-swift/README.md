# Taylor Swift — SHORT (vertical 9:16)

Doc short in the documentary-shorts run (1 short per long, 50 total). Lincoln was
the PILOT (format approved by the user 2026-12-06); Thermopylae was second; this
copies the proven pattern. 1080x1920, 30 fps, film 53.1 s = 1,593 frames (voice
51.11 s + 1.99 s tail). Kokoro `am_liam` narration, reused — never regenerate. Kaz
evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/taylor-swift-s1/BUILD-PLAN.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `taylor-swift-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 0 thuds
  (no stamps in this story), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (53.10 s) + `voice/sfx_cues.json`.
- `audit_shorts_taylor_swift.py` — the audit gate. **0 failures before any
  render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py` and
  re-audit.
- `assets/` — 14 photos (each used once). No map asset in this set
  (plain board). Copied from the Taylor Swift long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from
  `~/workspace/long-form-videos/doc-shorts/taylor-swift-s1/voice/`).

## Facts held (from the long's verified script.txt + FACT-NOTES.md)

- "Stolen" is SWIFT'S WORD, not a legal finding — the 2019 sale was a legal
  transaction. The short never presents the sale as a crime.
- The "more than three hundred million dollars" sale price is REPORTED
  (Wall Street Journal, citing anonymous sources) — the short keeps the
  long's "reported at" wording.
- "Two billion dollars" is TICKET SALES ONLY (company-confirmed
  $2,077,618,725); it excludes merchandise, which was never disclosed.
- The buyback price is NOT stated anywhere (never disclosed).
- James Taylor has NO photo — name card only; never a fabricated portrait.
- No album-cover artwork anywhere (copyrighted); albums are carried by
  paper cards.
- NO KILLED stamps — nobody was killed in this story.

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-taylor-swift.yml` — proof: FULL film 0–1593 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-taylor-swift-proof`.
- `render-kaz-shorts-taylor-swift-full.yml` — full render, 3-chunk matrix
  [0,1,2], 531 frames each (0–531, 531–1062, 1062–1593), artifacts
  `shorts-taylor-swift-part-*`.
- `join-kaz-shorts-taylor-swift.yml` — concat `-an`, verify 1,593 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `taylor-swift-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-taylor-swift-final` + `shorts-taylor-swift-master`.

## Audit result

(to be filled)
