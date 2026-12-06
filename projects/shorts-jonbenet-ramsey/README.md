# JonBenét Ramsey — SHORT (vertical 9:16, #31)

Documentary short #31 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 56.7 s = 1,701 frames (voice 54.657 s + 2.0 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Graff Diamonds Heist
scaffold, the most recent proven build).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/jonbenet-ramsey-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `jonbenet-ramsey-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (stamp slams at 1.26 / 50.27), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (56.70 s) + `voice/sfx_cues.json`.
- `audit_shorts_jonbenet.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `boulder_map.jpg` (vintage Boulder map background) + `CREDITS.json`
  (Wikimedia Commons file-page URL + licence per file).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/jonbenet-ramsey-s1/`).

## Safety (hard lines — see BEAT-NOTES.md)

- NO portrait of JonBenét anywhere. No child in distress, no sexual
  detail ever. KILLED stamp ONLY on the house photo (place, never body).
  Burke Ramsey is NOT named anywhere. No mortuary / crime-scene / body
  photos. No film/documentary stills or posters, no news-agency photos,
  no fake photo of a real person.
- NO free portrait of John or Patsy Ramsey exists (the Wikipedia Patsy
  image is fair-use, non-free — NOT used); the parents are carried by
  the house + the ransom-note paper card.
- The 2008 family clearance is presented only as the 2008 event, never
  as the case being solved. The end-card title is the TITLES.md #31
  title verbatim ("28 Years"); the "nearly 30 years" update is the
  user's call at upload time.
