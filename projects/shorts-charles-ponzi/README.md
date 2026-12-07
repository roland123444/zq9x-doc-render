# Charles Ponzi — SHORT (vertical 9:16, #37)

Documentary short #37 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 58.3 s = 1,749 frames (voice 56.33 s + 1.97 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Boudica scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/charles-ponzi-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `charles-ponzi-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 0 thuds
  (NO stamps in this story), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.30 s) + `voice/sfx_cues.json`.
- `audit_shorts_charles_ponzi.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the Ponzi 1920 portrait is the hub photo card (ponzi1920, 1100w).
  The ONLY CC photo is tremont.jpg (CC BY 2.0, Boston Public Library)
  — credited in the video description, never on screen.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/charles-ponzi-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-charles-ponzi.yml` — proof: FULL film 0–1749 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-charles-ponzi-proof`.
- `render-kaz-shorts-charles-ponzi-full.yml` — full render, 3-chunk matrix
  [0,1,2], 583 frames each (0–583, 583–1166, 1166–1749), artifacts
  `shorts-charles-ponzi-part-*`.
- `join-kaz-shorts-charles-ponzi.yml` — concat `-an`, verify 1,749 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `charles-ponzi-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-charles-ponzi-final` +
  `shorts-charles-ponzi-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings**. Run 1 had 42 failures:
cluster zooms 0.45 clipped photos by 6px (the +14px card border — clusters
now z=0.42, L7 cy 4100 so the coupon top clears); tag 7 anchored to the
wrong photo (washington_st, off-frame at its t0 — re-anchored to
kings_chapel); L2 approach cy 1700 put the hub top 4px off-frame (now
1680); F_SAMPLES 55.0 was mid pull-back (now 54.5). After slots were
written, `make_captions.py` was re-run and the audit re-run to confirm 0/0.
- 16 cards (12 photos, 4 papers), 11 tags, 16 ropes, 11 ovals, 0 stamps.
- 3 year cards: 1920 @9.40, 1934 @51.11, 1949 @53.16.
- 72 caption events, max rendered width 935 px (limit 940), 0 out of
  0.1–2.5 s range, 0 internal gaps > 0.4 s.
- SFX bed: 225 clicks (11 tags), 0 thuds, 16 rope scratches, 58.30 s.
- Photo-led 100.0% of runtime; all 12 punch-ins ≥432px (478–790px).
- CTA title 682px wide (margins 199px), sub1 744px, sub2 839px (all ≤1000px,
  margins ≥40px). CTA title drawn at 90px serif (110px clipped at 1,108px).

## Fact notes (from BEAT-NOTES.md — hold these)

- $15M taken in vs $20M lost/owed — keep the two figures distinct and
  exact. The short says only "investors lost twenty million dollars".
- Ponzi did NOT invent the method: William "520% Miller" ran the same
  pay-old-with-new deception in Brooklyn in 1899. The short says he
  "built" the scheme, never that he invented it; the CTA line reads
  "THE MAN BEHIND THE PONZI SCHEME", never "invented".
- NO KILLED stamps: nobody was killed in this story. The red annotation
  is the red oval on the coupon (L3/L4) and the red circle on the
  160,000,000-vs-27,000 numbers paper (L7).
- The 160-million vs 27,000 coupon figures are CLARENCE BARRON'S
  calculation as reported by the *Boston Post* (July 1920). The short
  attributes the sums to Barron.
- The $2.50-in-his-pocket arrival story is PONZI'S OWN ACCOUNT — not used
  in the short.
- The 1921 Pulitzer for the *Boston Post* is verified but NOT a spoken
  line — available as a paper prop for the long.
- No free-footage clip exists or is specified — do not add one.

## Known deviations from the brief (named, not hidden)

- (TBD after proof.)

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/charles-ponzi-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/charles-ponzi-s1/`.
