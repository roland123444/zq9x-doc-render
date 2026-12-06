# Boudica — SHORT (vertical 9:16, #35)

Documentary short #35 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 57.9 s = 1,737 frames (voice 55.94 s + 1.96 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Qin Shi Huang scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/boudica-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `boudica-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 3 thuds
  (stamp slams at 29.44 / 30.93 / 31.67), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (57.90 s) + `voice/sfx_cues.json`.
- `audit_shorts_boudica.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the Thornycroft statue is the hub photo card (statue, 1400w) and the
  revolt map is a Row A photo card (revolt_map, 600w).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/boudica-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-boudica.yml` — proof: FULL film 0–1737 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-boudica-proof`.
- `render-kaz-shorts-boudica-full.yml` — full render, 3-chunk matrix
  [0,1,2], 579 frames each (0–579, 579–1158, 1158–1737), artifacts
  `shorts-boudica-part-*`.
- `join-kaz-shorts-boudica.yml` — concat `-an`, verify 1,737 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `boudica-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-boudica-final` +
  `shorts-boudica-master`.

## Audit result

Run 2 (2026-12-06): **0 failures, 0 warnings** (83 ok lines). Run 1 had
23 failures: L2 glide cx 1580→1560 (map card, rot −2, was 7px off-frame
left at 5.5/6.5); tag 5 ("THE WILL TORN UP") below1→below2 (tag 4 alive
until 13.45); the rest were first-pass Cap1 caption placements, fixed by
the audit's slot assignment. After slots were written, `make_captions.py`
was re-run and the audit re-run to confirm 0/0.
- 16 cards (12 photos, 4 papers), 17 tags, 16 ropes, 10 ovals, 3 stamps
  (KILLED on colchester @29.44, KILLED on london_wall @30.93, KILLED on
  st_albans @31.67).
- 1 year card: 60 AD @17.90.
- 73 caption events, max rendered width 932 px (limit 940), 0 out of
  0.1–2.5 s range, 0 internal gaps > 0.4 s.
- SFX bed: 292 clicks (17 tags), 3 thuds, 16 rope scratches, 57.90 s.
- Photo-led 99.7% of runtime; all 12 punch-ins ≥432px (492–1008px).

## Fact notes (from BEAT-NOTES.md — hold these)

- NO portrait of Boudica exists — never generate one. The hub image is
  the Thornycroft statue "Boadicea and Her Daughters" (Victoria
  Embankment, installed 1902), a Victorian imagining, NOT a likeness; its
  scythed chariot wheels are anachronistic and are never presented as
  evidence of her chariot.
- The final battle's site is UNKNOWN — no false location is pinned on the
  map; the Watling Street photo is tagged "WATLING STREET — BATTLE SITE
  UNKNOWN".
- Boudica's death is DISPUTED: poison (Tacitus) vs sickness (Dio). The
  short states the disagreement ("POISON OR SICKNESS?"); never pick one
  as fact.
- The revolt date is 60 or 61 AD (Tacitus 61, modern scholars favour 60).
  The short says "the year sixty"; the year card reads "60 AD". Do NOT
  add a 61 card.
- The 120,000 / 230,000 army figures are Dio's; the 80,000 city toll is
  attributed to "the historians" (Tacitus AND Dio agree).
- KILLED stamps on PLACE photos only (Colchester / London / St Albans),
  never bodies — no body photos in this story.
- No free-footage clip exists or is specified — do not add one.

## Known deviations from the brief (named, not hidden)

- (TBD after proof.)

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/boudica-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/boudica-s1/`.
