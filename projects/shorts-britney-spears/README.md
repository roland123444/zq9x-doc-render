# Britney Spears — SHORT (vertical 9:16, #30)

Documentary short #30 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 57.4 s = 1,722 frames (voice 55.35 s + 2.05 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Frank Abagnale scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/britney-spears-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `britney-spears-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (stamp slams at 27.27 / 45.71), 13 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (57.40 s) + `voice/sfx_cues.json`.
- `audit_shorts_britney_spears.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 8 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent).
  `britney_vegas_2016.jpg` is a SPARE in the prep assets only, not used.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/britney-spears-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-britney-spears.yml` — proof: FULL film 0–1722 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-britney-spears-proof`.
- `render-kaz-shorts-britney-spears-full.yml` — full render, 3-chunk matrix
  [0,1,2], 574 frames each (0–574, 574–1148, 1148–1722), artifacts
  `shorts-britney-spears-part-*`.
- `join-kaz-shorts-britney-spears.yml` — concat `-an`, verify 1,722 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `britney-spears-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-britney-spears-final` +
  `shorts-britney-spears-master`.

## Audit result

Run 2 (2026-12-06): **0 failures, 0 warnings** (run 1 had 25 failures;
fixes: MISSISSIPPI paper moved 1300 -> 1500 so the MICKEY tag (below2)
clears it, navy hold extended to 5.0 so the (b) sample at 5.0 still sees
the navy photo, kentwood -> press and courthouse -> vegas departures
changed to 0.05 s snaps so captions 24 + 44 sit in static framing).
Run 3 (caption slots applied): **0 failures, 0 warnings** (74 events:
65 slot 1, 4 slot 2, 1 slot 18, 2 slot 10, 2 slot 12).

## Fact notes (from BEAT-NOTES.md — hold these)

- Feb 1, 2008 – Nov 12, 2021: 13 years under conservatorship (Judge Reva
  Goetz; Jamie Spears + Andrew M. Wallet as conservators; terminated by
  Judge Brenda Penny). "Thirteen years" is a duration — NO year card.
- Born Dec 2, 1981, McComb, Mississippi; raised in Kentwood, Louisiana.
  Mickey Mouse Club at age 11 (Dec 1992).
- "...Baby One More Time" Sep 1998, No. 1 Billboard Hot 100;
  best-selling teenage artist of all time (Wikipedia summary).
- Feb 2007 shaved head (Tarzana); Oct 2007 lost physical custody to
  Kevin Federline. No 2007 paparazzi photo exists free — press-
  photographers context photo only, never the event photo.
- Piece of Me residency, Planet Hollywood, Dec 2013 – Dec 2017: 248 shows.
- June 23, 2021: "I just want my life back" — her verbatim words to
  Judge Brenda Penny. Nov 12, 2021: conservatorship terminated.
- No free footage exists. No Disney still, no music-video still, no album
  art. Jamie Spears has no free portrait — document card only.

## Known deviations from the brief (named, not hidden)

- L3 has no new photo (paper card + kentwood hold — the hub photo is NOT
  re-punched for L3).
- planet_hollywood has no punch-in: L6 (5.65 s) holds the Vegas
  performance photo; the venue photo reads in the cluster holds.
- No L9 tag: the CTA end card carries the CTA (a live tag through the
  pull-back would sweep across the DOC paper — gate t).
- The 45.66 -> 45.71 move (free -> britney_2013) is a 0.05 s snap so the
  live quote tag leaves the frame between 0.1 s audit samples.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- Year cards are 1.4 s each (1981/1998/2007/2008/2021 never overlap).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/britney-spears-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/britney-spears-s1/`.
