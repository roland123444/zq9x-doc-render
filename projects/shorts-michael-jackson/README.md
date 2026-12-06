# Michael Jackson — SHORT (vertical 9:16, #27)

Documentary short #27 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 56.7 s = 1,701 frames (voice 54.745 s + 1.955 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Frank Abagnale scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/michael-jackson-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `michael-jackson-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (KILLED stamp slam at 40.47), 17 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (56.70 s) + `voice/sfx_cues.json`.
- `audit_shorts_michael_jackson.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/michael-jackson-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-michael-jackson.yml` — proof: FULL film 0–1701 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-michael-jackson-proof`.
- `render-kaz-shorts-michael-jackson-full.yml` — full render, 3-chunk matrix
  [0,1,2], 567 frames each (0–567, 567–1134, 1134–1701), artifacts
  `shorts-michael-jackson-part-*`.
- `join-kaz-shorts-michael-jackson.yml` — concat `-an`, verify 1,701 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `michael-jackson-short-captions.ass`, CRF-30, artifacts
  `shorts-michael-jackson-final` + `shorts-michael-jackson-master`.

## Photo rules (HARD — see board_engine.py docstring)

SOLO MJ PORTRAITS ONLY — never a photo showing any child. The Alan Light
1988 Honolulu set is almost entirely MJ with a child: five frames were
viewed and REJECTED (child present, or a hotel with no MJ). Used: Alan
Light's solo close-up ("Michael Jackson 1988.jpg", cropped left 10% to
remove a stranger's sleeve) as the hub; Zoran Veselinovic's two Vienna
1988 stage shots (solo) for the moonwalk + legacy beats; the PD 1984
White House photo (MJ + the Reagans, adults only) for the Grammys beat.
The 1993 beat gets a document card + LA courthouse place photo only.
Thriller album cover, Motown publicity stills, Jackson 5 press photos
are COPYRIGHTED — never used. No footage. The 1993 settlement figure
(~$15–23m, sources vary) is NOT in the script and must NOT appear on
screen. One stamp: KILLED on Forest Lawn (place photo only, L8).

## Known deviations from the brief (named, not hidden)

- L2 "eleven"/"Jackson" (8.55/9.37) are NOT re-punched — no Jackson 5
  photo exists (copyrighted); the Gary punch + Row A cluster + the
  "NUMBER ONE AT ELEVEN" paper carry the beat.
- L8 "doctor"/"convicted" (44.95/45.69) are NOT re-punched — no doctor
  photo exists; the forest_lawn hold carries the beat.
- o2_arena is NOT a punch-in (hub photo, shown at 357–390px in cluster
  framings — same as Abagnale's hub photos); every other photo is punched.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- The Grammy card is a 2003 Technical Grammy statuette (generic object
  visual, plaque illegible at card size — Abagnale Ford-cheque precedent).
- Year cards are 1.4 s each (no two overlap in time).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/michael-jackson-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/michael-jackson-s1/`.
