# Tiger Woods — SHORT (vertical 9:16, #42)

One short per long, 50 total plus the Lincoln pilot = 51. Tiger Woods is
#42. 1080x1920, 30 fps, film 58.7 s = 1,761 frames (voice 56.73 s + 1.97 s
tail). Kokoro `am_liam` narration, reused — never regenerate. Kaz
evidence-board style, vertical fork of the Troy engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `projects/shorts-tiger-woods/` prep: BEAT-NOTES.md + STATE.md).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` (written by the audit). Output:
  `tiger-woods-short-captions.ass` (73 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (FALL/COMEBACK slams), 12 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.70 s) + `voice/sfx_cues.json`.
- `audit_shorts_tiger_woods.py` — the audit gate. **0 failures, 0 warnings.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 9 photos (each used once) + `cypress_map.jpg` (OpenStreetMap
  tiles, Cypress CA, feathered background map, not a card).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (prep backup in `projects/shorts-tiger-woods/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-tiger-woods.yml` — proof: FULL film 0–1761 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-tiger-woods-proof`.
- `render-kaz-shorts-tiger-woods-full.yml` — full render, 3-chunk matrix
  [0,1,2], 587 frames each (0–587, 587–1174, 1174–1761), artifacts
  `shorts-tiger-woods-part-*`.
- `join-kaz-shorts-tiger-woods.yml` — concat `-an`, verify 1,761 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `tiger-woods-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-tiger-woods-final` + `shorts-tiger-woods-master`.

## Audit result

**0 failures, 0 warnings.** Photo-led 100.0%. All 8 punches 475–619px
wide, fully in frame. Hook "twelve" at 1.41s. CTA title 729px / sub1
576px / sub2 839px, all ≤1000px with ≥40px margins. Captions ride slot
1 (the house-standard MarginV 460 band) except 5 events on grid slots.
Rebuild note: the first build reached 0/0 on 2026-12-07 ~01:48 PST, then
an exec-service restart wiped /tmp and the push had not landed (main HEAD
unchanged), so the project was rebuilt from the repo prep + Troy scaffold
and re-audited to 0/0. One deliberate change from the lost first build:
F_SAMPLES uses 48.0 (a stable palos hold) instead of 49.5 (0.2s into the
L8→L9 glide, where two photos are legitimately half off-frame mid-glide);
the (l) red check still samples 49.5 at 0.5s and passes.

## Known deviations from the brief (named, not hidden)

- L2 "Cypress" is a MAP beat — the camera frames the top row + map with
  the tag anchored on tiger1997 (the map is a background, not a card, so no
  photo anchor exists for it).
- L5 is a PAPER beat — the camera holds the L5 cluster with the newspaper
  card as the focus and the tag anchored on masters2015b; the (d) check
  verifies masters2015b is on screen, the paper is the primary visual.
- Tag 5 is "THE FALL", not "2009 / THE FALL" — the full text is 384px wide
  and cannot sit centred on the right-column photo in the L5 cluster
  framing without running off-frame or onto the paper; 2009 already has
  its own year card at 26.83.
- The augusta_hole11 snap lands at 41.84 ("again", a caption boundary),
  not on "Augusta" (42.45) — the two framings share no free caption band,
  so a snap on the trigger word would leave caption 53 with no slot. The
  Augusta photo is on screen for the whole "Augusta roared" sentence,
  including the trigger word (verified by (n)/(d) at 42.60).
- The palos_verdes card appears at 42.86 ("roared", previous word) and the
  tiger2022 card at 49.68 ("golf", previous word) — their punches land
  <0.45s after their line starts, so the cards must be fully opaque first.
- The 2008 year card is cut short (18.73–20.15) so it never overlaps the
  2001 card (20.29–22.79).
- The 2015 Masters shots are 2015 and are never tagged 1997/2001/2008;
  only TigerWoods1997.jpg is a 1997 photo. No KILLED stamps — nobody is
  killed in this story. No crash-wreck photo, no fake childhood photo.

## Photo credits (CC only, for the video description)

- Ryan Schreiber, CC BY 2.0 (masters2015a, masters2015b)
- Florian Fritsch, CC BY-SA 3.0 (augusta_hole11)
- Keith Allison, CC BY-SA 2.0 (tiger2018)
- CC BY-SA 4.0 (bmw2019)
- Jerry Steinfield, CC BY-SA 4.0 (tiger2022)
- CC BY-SA 2.0 (palos_verdes, per file page)
- OpenStreetMap contributors, CC BY-SA 2.0 (cypress_map tiles)
- Public domain, no credit: tiger1997 (U.S. Army), augusta_aerial (U.S.
  Information Agency / DPLA)

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/tiger-woods-short.mp4`
(/home writes currently fail with EDQUOT — if the goal-files copy fails,
the verified final stays as the GitHub artifact `shorts-tiger-woods-final`
+ in /tmp, with md5 + artifact name + join run reported to the coordinator.)
