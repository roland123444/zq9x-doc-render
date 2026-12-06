# Qin Shi Huang — SHORT (vertical 9:16, #29)

Documentary short #29 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 57.3 s = 1,719 frames (voice 55.28 s + 2.02 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Frank Abagnale scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/qin-shi-huang-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `qin-shi-huang-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (stamp slams at 10.38 / 41.31), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (57.30 s) + `voice/sfx_cues.json`.
- `audit_shorts_qin_shi_huang.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the Qin empire map is a photo card (qin_map, hub, 1400w).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/qin-shi-huang-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-qin-shi-huang.yml` — proof: FULL film 0–1719 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-qin-shi-huang-proof`.
- `render-kaz-shorts-qin-shi-huang-full.yml` — full render, 3-chunk matrix
  [0,1,2], 573 frames each (0–573, 573–1146, 1146–1719), artifacts
  `shorts-qin-shi-huang-part-*`.
- `join-kaz-shorts-qin-shi-huang.yml` — concat `-an`, verify 1,719 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `qin-shi-huang-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-qin-shi-huang-final` +
  `shorts-qin-shi-huang-master`.

## Audit result

(TBD — run 1 pending.)

## Fact notes (from BEAT-NOTES.md — hold these)

- NO portrait of Qin Shi Huang exists — never generate one. Same for Li Si
  and Sima Qian: no faces, ever. The emperor's stand-in is his army, his
  map, his wall and his tomb.
- The standing Wall is mostly Ming rebuild — tag it "THE GREAT WALL",
  never "QIN'S WALL, 221 BC".
- Mercury poisoning as the cause of death is NOT claimed anywhere. The
  script says only that he drank mercury-laced potions (L5) and died (L6).
- The 700,000 workers (L7) is Sima Qian's figure, attributed in the
  script ("Sima Qian says"). The 8,000 soldiers is an estimate.
- No KILLED stamps — nobody is killed in this story. The one stamp besides
  FIRST EMPEROR is SEALED on the tomb mound (L8, "a tomb still sealed").
- No free-footage clip exists or is specified — do not add one.
- Two mound photos are DIFFERENT Panoramio views (sylvannus, CC BY-SA 3.0):
  tomb_mound is the closer stele view, mound_park the wider plaza view.
  The blossom-tree "Park at the Mausoleum" shots were rejected (no mound
  in frame). The Asia-wide relief map was rejected (empire unreadably
  small); the hub map is the focused heartland-and-expansion map.

## Known deviations from the brief (named, not hidden)

- (TBD after proof.)

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/qin-shi-huang-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/qin-shi-huang-s1/`.
