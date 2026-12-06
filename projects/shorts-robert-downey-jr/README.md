# Robert Downey Jr. — SHORT (vertical 9:16, #21 in the doc-shorts run)

1080x1920, 30 fps, film 56.8 s = 1,704 frames (voice 54.75 s + 2.05 s tail).
Kokoro `am_liam` narration, reused — never regenerate. Kaz evidence-board
style, vertical fork of the Lincoln short engine (via Alexander). NO long
exists for this topic — every image gathered fresh from Wikimedia Commons
(PD/CC, see ASSETS.md). NEVER a generated fake photograph of a real person —
the Iron Man helmet is a generated ILLUSTRATION of an object, not a person.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/robert-downey-jr-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
  Punch-ins put the photo centre at screen y=500 (tall portraits — see the
  engine docstring); CTA title SERIF 100, SUB1 wrapped in two lines.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `robert-downey-jr-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (PRISON + COMEBACK slams), 13 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (56.80 s) + `voice/sfx_cues.json`.
- `audit_shorts_robert_downey_jr.py` — gate (a)-(t), 0 failures / 0 warnings
  before any render. Year cards use (word, occurrence) pairs — "nineteen"
  is spoken 5 times, "two" 3 times. CTA width gate (s): every CTA line
  <=1000px with >=40px margins. Tag containment in (t).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-robert-downey-jr.yml` — proof: FULL film 0–1704 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-robert-downey-jr-proof`.
- `render-kaz-shorts-robert-downey-jr-full.yml` — full render, 3-chunk matrix
  [0,1,2], 568 frames each (0–568, 568–1136, 1136–1704), artifacts
  `shorts-robert-downey-jr-part-*`.
- `join-kaz-shorts-robert-downey-jr.yml` — concat `-an`, verify 1,704 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `robert-downey-jr-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-robert-downey-jr-final` +
  `shorts-robert-downey-jr-master`.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/robert-downey-jr-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/robert-downey-jr-s1/`.
