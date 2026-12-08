# Machu Picchu — SHORT (vertical 9:16, #50 — THE FINAL SHORT of the 51-run)

Documentary short #50 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 55.0 s = 1,650 frames (voice 53.035 s + 1.97 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Qin Shi Huang scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `projects/shorts-machu-picchu/` prep: BEAT-NOTES.md + STATE.md in the
  repo). `python board_engine.py full START END out.mp4` renders CRF-18
  silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `machu-picchu-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (stamp slams at 35.29 / 41.32), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (55.00 s) + `voice/sfx_cues.json`.
- `audit_shorts_machu_picchu.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the classic citadel view is the hub photo card (citadel, 1400w).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from the repo prep `projects/shorts-machu-picchu/voice/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-machu-picchu.yml` — proof: FULL film 0–1650 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-machu-picchu-proof`.
- `render-kaz-shorts-machu-picchu-full.yml` — full render, 3-chunk matrix
  [0,1,2], 550 frames each (0–550, 550–1100, 1100–1650), artifacts
  `shorts-machu-picchu-part-*`.
- `join-kaz-shorts-machu-picchu.yml` — concat `-an`, verify 1,650 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `machu-picchu-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-machu-picchu-final` +
  `shorts-machu-picchu-master`.

## Audit result

Run 2 (2026-12-07): **0 failures, 0 warnings**. Run 1 had 26 failures:
year cards used word END times (audit matches word starts — cards moved
to 7.58 / 29.03 / 40.71 / 44.5); citadel oval t0 0.49 was not a word start
(→0.39 "city"); Row A cross-link endpoint 1214 missed the wall rect edge
(→1189); L8 cluster key 47.0 left no red annotation visible at 47.5
(→47.3); P5 paper at y=5500 collided with the sun_gate tag during the
pull-back (→y=5050); board checks pointed at framings with <3 photos
(L4/L8 clusters → L6 cluster 28.6 / L9 tourists hold 49.0); 3 sampled
frames were mid-glide (removed).
- 17 cards (12 photos, 5 papers), 15 tags, 16 ropes, 8 ovals, 2 stamps
  (NOT DISCOVERED on Bingham @35.29, WORLD HERITAGE on heritage @41.32).
- 4 year cards: 1450 @7.58, 1911 @29.03, 1983 @40.71, 2007 @44.5.
- 71 caption events, max rendered width 923 px (limit 940), 0 out of
  0.1–2.5 s range, 0 internal gaps > 0.4 s.
- SFX bed: 274 clicks (15 tags), 2 thuds, 16 rope scratches, 55.00 s.
- CTA text measured: title "MACHU PICCHU" 837px (margins 122px), sub1
  863px (108px), sub2 839px (120px) — all ≤1000px, ≥40px margins (s).

## Fact notes (from BEAT-NOTES.md — hold these)

- NO Machu Picchu long exists — the short's CTA points at a long that has
  not been made. Coordinator must confirm which long it links to before
  posting.
- Bingham's 1911 photo is a REAL 1911 expedition photograph (the
  three-windowed temple, PD) — NOT a modern re-enactment still, and NOT
  the Espiritu Pampa photo (that is Vilcabamba; Bingham's Vilcabamba
  claim was wrong, Savoy 1964). L7 corrects the "discovery" framing on
  screen ("He did not discover it").
- No portrait of Pachacuti exists — never generate one. The emperor's
  stand-in is the estate itself (citadel, terraces, walls).
- The 1572 abandonment date is a scholarly estimate — never on screen.
  Intihuatana's exact function is unknown — the script says only that it
  "tracked the turning of the year".
- No KILLED stamps — nobody is killed in this story.
- No free-footage clip exists or is specified — do not add one.
- "Five centuries" (L1, L9) is not a year — NO year card for it.
