# Michael Jordan — SHORT (vertical 9:16, #39)

Documentary short #39 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 57.9 s = 1,737 frames (voice 55.87 s + 2.03 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Boudica scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/michael-jordan-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `michael-jordan-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (BANNED stamp slam at 14.09), 14 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (57.90 s) + `voice/sfx_cues.json`.
- `audit_shorts_michael_jordan.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 10 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the 2014 DoD portrait is the hub photo card (jordan2014, 1000w) and
  the blank US map is a Row A photo card (us_map, 700w).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/michael-jordan-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-michael-jordan.yml` — proof: FULL film 0–1737 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-michael-jordan-proof`.
- `render-kaz-shorts-michael-jordan-full.yml` — full render, 3-chunk matrix
  [0,1,2], 579 frames each (0–579, 579–1158, 1158–1737), artifacts
  `shorts-michael-jordan-part-*`.
- `join-kaz-shorts-michael-jordan.yml` — concat `-an`, verify 1,737 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `michael-jordan-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-michael-jordan-final` +
  `shorts-michael-jordan-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings** (90 ok lines). Run 1 had
17 failures: HOOK_WORD still "A" (Boudica leftover); 13 first-pass Cap1
caption placements; 2 caption events with NO free slot (event 9
"rookie signed with" straddled the nike_paris snap, event 44
"murdered he" caught a mid-whip sample at the statue snap); 1 sampled
frame mid pull-back (54.5). Fixes: every snap window now ENDS on a
caption-event boundary and STARTS on (or just after) the previous
event's last 0.1s sample — the nike_paris snap ends at event 9's start
(6.39, "rookie"; tag still lands on "signed" 6.68) and the statue
re-punch snap ends at event 44's end (32.9, "walked"); F_SAMPLES 54.5
moved to 53.5. After slots were written, `make_captions.py` was re-run
and the audit re-run to confirm 0/0.
- 14 cards (10 photos, 4 papers), 19 tags, 14 ropes, 10 ovals, 1 stamp
  (BANNED on aj1_banned @14.09).
- 3 year cards: 1984 @5.64, 1993 @30.69, 2023 @42.18.
- 76 caption events, max rendered width 1017 px — the single word
  "five-thousand-dollar" alone is 1017 px at 100px (cannot split
  further; fits the 1080 frame with 31px margins). 1 event out of
  0.1–2.5s range: the standalone "A" at 48.88–48.92 (0.04s, 1 frame)
  before "five-thousand-dollar".
- SFX bed: 408 clicks (19 tags), 1 thud, 14 rope scratches, 57.90 s.
- Photo-led 100.0% of runtime; all 14 punch-ins ≥432px (491–823px).

## Fact notes (from BEAT-NOTES.md — hold these)

- THE $5,000 FINE IS LEGEND, NOT DOCUMENTED FACT. The documented core:
  in October 1984 the NBA warned Nike that Jordan's black-and-red shoe
  violated the uniformity rule; Nike turned the warning into the
  "Banned" ad. The shoe flagged in the 1984 preseason was the Nike Air
  Ship, NOT the retail Air Jordan 1. The short uses the famous $5,000
  figure because it is the title's premise; the long must carry the full
  nuance. No photo is presented as the 1984 preseason moment.
- The AJ1 "Banned" photo is a 2020 RETRO Mid — its tag always says
  "2020 RETRO", never presented as the 1985 original.
- NO gambling claim anywhere in the short, tags, papers, or description.
- The 2023 $3B figure is the Hornets-SALE valuation (Forbes, Oct 2023),
  presented as the sale — NOT a net-worth estimate.
- NO KILLED stamps in this story (nobody is killed on screen; the
  father's murder is narration only, no image attached to it).
- No free-footage clip exists for this topic — do not add one.
- The nike_paris photo is Jordan at the Paris 06 Jordan event (2006),
  used illustratively for the Nike deal, NOT as the 1984 signing.
- The jordan2014 hub portrait is a small 398x568 DoD photo — it
  upscales ~2x at the hub punch and reads soft at full punch. Named
  blemish, not hidden.

## Known deviations from the brief (named, not hidden)

- (TBD after proof.)

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/michael-jordan-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/michael-jordan-s1/`.
