# Carlton Cannes Heist — SHORT (vertical 9:16, #46)

One short per long, 50 total plus the Lincoln pilot = 51. Carlton Cannes
Heist is #46. 1080x1920, 30 fps, film 58.2 s = 1,746 frames (voice 56.19 s
+ 2.01 s tail). Kokoro `am_liam` narration, reused — never regenerate. Kaz
evidence-board style, vertical fork of the Tiger Woods engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `projects/shorts-carlton-cannes/` prep: BEAT-NOTES.md + STATE.md).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` (written by the audit). Output:
  `carlton-cannes-short-captions.ass` (73 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (BIGGEST / NEVER FOUND slams), 12 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.20 s) + `voice/sfx_cues.json`.
- `audit_shorts_carlton_cannes.py` — the audit gate. **0 failures, 0 warnings.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 9 photos (each used once) + `cannes_map.jpg` (OpenStreetMap
  tiles z14 around Cannes, feathered background map, not a card).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `script.txt`
  (prep backup in `projects/shorts-carlton-cannes/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-carlton-cannes.yml` — proof: FULL film 0–1746 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-carlton-cannes-proof`.
- `render-kaz-shorts-carlton-cannes-full.yml` — full render, 3-chunk matrix
  [0,1,2], 582 frames each (0–582, 582–1164, 1164–1746), artifacts
  `shorts-carlton-cannes-part-*`.
- `join-kaz-shorts-carlton-cannes.yml` — concat `-an`, verify 1,746 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `carlton-cannes-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-carlton-cannes-final` + `shorts-carlton-cannes-master`.

## Audit result

**0 failures, 0 warnings.** Photo-led 100.0%. All 9 punches 450–595px
wide, fully in frame. Hook "diamonds" at 1.92s. CTA title 942px / sub1
576px / sub2 839px, all ≤1000px with ≥40px margins. Captions ride slot
1 (the house-standard MarginV 460 band) except 6 events on slot 2 and 3
events on grid slots. Audit round 1 found 28 failures (161 tag-containment
failures in total): slow cross-column glides dragged live tags off-frame
and crossed the empty middle gap with no photo on screen. Fix: HOLD +
0.05s SNAP rule — every cross-column move is a hold key at the tag's
death time followed by a 0.05s snap; L6 cluster cy moved 2950→3200 so
the hub row stops peeking half on-screen; tag 2 dx=-20, tag 8 dx=-60,
tag 7 dx=+10 (cluster framings run centred tags off the frame edge).

## Known deviations from the brief (named, not hidden)

- L1 "Cannes" (5.08) is a MAP beat — the Cannes map covers 46% of the
  frame at 5.23 in the carlton punch framing; the croisette photo is the
  hub-row picture for Cannes and gets its own punch at 5.97.
- The croisette punch lands at 5.97, not on "Cannes" (5.08) — the hook
  tag (t0=1.92) lives until 5.92 and the camera cannot leave the carlton
  punch until it dies (t2). The croisette photo is on screen for the
  whole "in Cannes" sentence.
- Tag 8 is "EUR 103 MILLION" at 38.26 ("hundred"), not "BIGGEST IN
  FRANCE" at 40.18 — it types exactly as the total is spoken, and a tag
  at 40.18 would still be alive when the camera snaps to the lloyds
  punch at 42.75 (t2). "Biggest" is carried by the BIGGEST stamp on
  the L7 paper at 40.18.
- The prison card appears at 47.8 ("found", previous word) — its punch
  lands at 48.57, <0.45s after its line start (48.62), so the card must
  be fully opaque first.
- The doors photo is a real French double door (Versailles), used as the
  French-doors object picture — never captioned as the Carlton's own
  doors. The diamonds photo is a real jewellery-display case (Hong Kong
  auction), the exhibition picture — never captioned as the Leviev show
  itself. The prison photo is a real former Swiss prison (Solothurn),
  the place picture for "escaped from a Swiss prison" — no person is
  shown, no named suspect is ever presented as the thief.
- The Pink Panthers link stays attributed ("Some blamed"), never stated
  as fact. No CCTV stills, no footage, no generated face for the thief.
- No Carlton long exists yet — the related long is TBD at upload time;
  do not link an unrelated video. No KILLED stamps — nobody was killed
  or hurt. No `voice/spoken.json` in the repo — the prep agent's copy
  was never pushed; the build does not need it (voice already recorded).

## Photo credits (CC only, for the video description)

- Gilberet Bochenek, CC BY-SA 4.0 (carlton)
- Darifengm, CC BY-SA 4.0 (diamonds display)
- iMahesh, CC BY-SA 4.0 (doors)
- Antorini, CC BY-SA 4.0 (briefcase)
- Jeffrey Beall, CC BY-SA 2.0 (ring)
- Colin, CC BY-SA 4.0 (lloyds)
- Alfred Weyeneth, CC BY-SA 4.0 (prison)
- OpenStreetMap contributors, ODbL (cannes_map tiles)
- Public domain, no credit: croisette (1930s), police

## Delivery

Verified final stays as the GitHub artifact `shorts-carlton-cannes-final`
+ in the delivery loop, with md5 + artifact name + join run reported to
the coordinator. (/home writes currently fail with EDQUOT — do NOT copy
to goal files; the delivery loop handles that.)
