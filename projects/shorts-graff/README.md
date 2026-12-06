# Graff Diamonds Heist — SHORT (vertical 9:16, #28)

Documentary short #28 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 57.1 s = 1,713 frames (voice 55.10 s + 2.0 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Frank Abagnale scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/graff-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `graff-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 3 thuds
  (stamp slams at 43.46 / 47.39 / 50.94), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (57.10 s) + `voice/sfx_cues.json`.
- `audit_shorts_graff.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos/Abagnale
  precedent).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/graff-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-graff.yml` — proof: FULL film 0–1713 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-graff-proof`.
- `render-kaz-shorts-graff-full.yml` — full render, 3-chunk matrix
  [0,1,2], 571 frames each (0–571, 571–1142, 1142–1713), artifacts
  `shorts-graff-part-*`.
- `join-kaz-shorts-graff.yml` — concat `-an`, verify 1,713 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `graff-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-graff-final` +
  `shorts-graff-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings** (run 1 had 10 failures;
run 2 had 1; fixes: tags 4–8 moved from line starts to their punch
words — at cluster framings the wide tags ran off the frame edge;
DOVER STREET paper moved 4700 → 5100 — its screen box met the 2010
year card mid-glide at 42.4–42.7; court hold key added at 50.89 so red
stays on screen through 50.0; 49.0 drift key enlarged to a 50px
push-up — the 44.5/45.0 5s motion windows were under threshold).
70 caption events, max rendered width 925 px (limit 940), 0 out of
0.1–2.5 s range, 0 internal gaps > 0.4 s. SFX bed: 171 clicks (9 tags),
3 thuds, 16 rope scratches, 57.10 s.

## Fact notes (from BEAT-NOTES.md — hold these)

- The Met Police CCTV still (File:Graff.cctv.jpg) is NON-FREE (fair use
  only, copyrighted) — NEVER used, and no fake CCTV still is ever
  generated. The L3 beat uses the New Bond Street hub photo + a
  "CAUGHT ON CCTV" paper card. The police-released photos of the stolen
  items are not used either; the L5 jewellery photos are generic
  verified-free diamond pieces, never presented as the stolen items.
- The Asprey shopfront (mayfair_street) is a New Bond Street shopfront,
  NOT Graff's store — tagged "NEW BOND STREET · 6 AUGUST 2009".
- No £26m (insurance value) or £6.6m (Graff's loss) on any card — they
  contradict the narrated £40m. No 2003 (£23m) or 2007 (£10m) earlier
  Graff raids on any card. No sentencing day/month on any card (6 Aug
  vs 7 Aug 2010 discrepancy — year only, on the year card).
- "Two minutes" is a press figure (Glasgow Times / PA, 12 Aug 2009),
  not a court finding — no more precise clock time on screen.
- The shop assistant is a private individual (Petra Ehnar) — unnamed,
  no photo. No gun photo. No KILLED stamps — nobody died.

## Known deviations from the brief (named, not hidden)

- Dover Street is NOT punched — the getaway route through Dover Street
  is not narrated (omitted for duration); the photo rides the Row D
  cluster holds and the full-board reveal.
- L6 "hostage" (30.76) is NOT punched on any photo — no hostage photo
  exists; the blue_bmw punch at 33.11 covers L6.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- The blue BMW photo is a silver 5-series saloon (F10, CC BY-SA 2.0) —
  in B&W it reads as a BMW saloon; the tag says BLUE BMW per the
  narration. A French funeral-parlour sign is visible in the background
  of the BMW crop.
- The latex-mask photo is the right panel of a real latex-mask-making
  triptych (sculpt / mould / finished mask), cropped to the finished
  mask — NOT the gory Halloween mask first found (rejected: bloody
  horror mask, broadcast-unclean).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/graff-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/graff-s1/`.
