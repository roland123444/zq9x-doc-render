# Will Smith — SHORT (vertical 9:16, #33)

Documentary short #33 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 56.2 s = 1,686 frames (voice 54.18 s + 2.02 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Frank Abagnale scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/will-smith-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px (lone-short-word
  escape: a single word under 0.15s may join the next word up to 1050px,
  so no caption flashes for 2 frames). Reads `caption_slots.json` +
  `slots.json` when present (written by the audit).
  Output: `will-smith-short-captions.ass` (70 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (stamp slam BANNED 10 YEARS at 42.93), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (56.20 s) + `voice/sfx_cues.json`.
- `audit_shorts_will_smith.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 11 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent).
  rock + oscar are CROPS (passed at the make_card call site): rock is
  tightened on Rock with the mic; oscar is the left statuette only, the
  Chaplin certificate cropped out.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/will-smith-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-will-smith.yml` — proof: FULL film 0–1686 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-will-smith-proof`.
- `render-kaz-shorts-will-smith-full.yml` — full render, 3-chunk matrix
  [0,1,2], 562 frames each (0–562, 562–1124, 1124–1686), artifacts
  `shorts-will-smith-part-*`.
- `join-kaz-shorts-will-smith.yml` — concat `-an`, verify 1,686 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `will-smith-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-will-smith-final` +
  `shorts-will-smith-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings** (run 1 had 30 failures;
run 2 had 9; fixes: Row A cluster hold key at 6.0 so Philadelphia is
visible at 5.94, smith_2019 punch moved to 8.74 ("stars") with a hold at
8.44 so caption 10 sits in static framing, jada card at 17.32 with the
punch at the 18.16 line start, jada hold extended to 23.83 so the glide
to L5 sits in the 23.83–24.33 gap, L5 approach cx 2300, cluster z 0.44
(the 14px card border overflowed the frame at 0.45), RESIGNED paper
moved to y=4750 clear of the BEST ACTOR tag sweep, rope/oval t0s moved
earlier (17.32 / 30.04 / 40.7 / 45.45) so red is on screen through the
glides, lone-short-word caption escape for "The" 0.06s).

## Fact notes (from BEAT-NOTES.md — hold these)

- The famous Oscars broadcast frame grab of the slap is NON-FREE
  (fair-use TV screenshot) — NEVER used, nor any ABC/Academy frame/clip,
  film still, TV still or poster. Every image is Commons, licence-verified.
- The shout in L5 is paraphrased — the verbatim expletive appears NOWHERE
  (no tag, no paper card).
- L2 says "one of the biggest movie stars" — NEVER upgraded to "the
  biggest" anywhere.
- Smith was 53 on 27 March 2022; first Oscar (Best Actor, *King Richard*),
  third nomination (*Ali*, *The Pursuit of Happyness* before it).
- Apologised to Rock 28 March; resigned from the Academy 1 April 2022;
  banned 10 years from 8 April 2022; kept the Oscar; video apology
  29 July 2022 ("It's Been A Minute").
- Do NOT claim he was asked to leave (sources differ; the short does not
  claim it).

## Known deviations from the brief (named, not hidden)

- L2 "rapper" (5.24) is NOT re-punched — the Row A cluster covers it.
- L9 "greatest" (50.1) is NOT re-punched — the smith_2018 hold covers L9.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo); two diagonals run
  into the bottom-centre smith_2018 photo.
- The oscar card is a crop of the left statuette in the PD "Honorary
  Academy Award" photo (Waltramp) — the Chaplin certificate is cropped
  out; it is the statuette as an object, not Smith's own Oscar.
- The rock card is a crop of the Orpheum stage photo (Andy Witch, CC BY
  2.0) tightened on Rock with the mic.
- The smith_1993 photo (Emmy Awards 1993, Alan Light, CC BY 2.0) is a
  real 1993 red-carpet portrait used for the Fresh Prince era.
- The jada portrait (Greg2600, CC BY-SA 2.0) shows her with hair; it is
  a portrait of her, not a 2022 photo.
- Year card is 1.4 s (2022 only).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/will-smith-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/will-smith-s1/`.
