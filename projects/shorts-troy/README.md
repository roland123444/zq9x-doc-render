# Lincoln — SHORT (vertical 9:16 pilot)

First of the documentary-shorts run (1 short per long, 50 total). Lincoln is
the PILOT; Jack Ma is second. 1080x1920, 30 fps, film 57.9 s = 1,737 frames
(voice 55.85 s + 2.05 s tail). Kokoro `am_liam` narration, reused — never
regenerate. Kaz evidence-board style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/LINCOLN-PILOT-BRIEF.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `lincoln-short-captions.ass` (72 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (KILLED/HANGED slams), 16 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (57.90 s) + `voice/sfx_cues.json`.
- `audit_shorts_lincoln.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 14 photos (each used once) + `dc_map_1865.jpg` (feathered
  background map, not a card). Copied from the Lincoln long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from `~/workspace/long-form-videos/doc-shorts/lincoln/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-lincoln.yml` — proof: FULL film 0–1737 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-lincoln-proof`.
- `render-kaz-shorts-lincoln-full.yml` — full render, 3-chunk matrix [0,1,2],
  579 frames each (0–579, 579–1158, 1158–1737), artifacts
  `shorts-lincoln-part-*`.
- `join-kaz-shorts-lincoln.yml` — concat `-an`, verify 1,737 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `lincoln-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-lincoln-final` + `shorts-lincoln-master`.

## Audit result

Run 3 (2026-12-05): **0 failures, 0 warnings** (audit run 1 had 41 failures;
fixes: L2 key z 0.50/cx 1650, middle-glide key 6.9, L7 cluster cy 4200,
"TO CUT" paper → (1800,4300), slide key 39.6, L9 cluster cy 5800, glide key
51.6, pull-back held at the cluster through caption 68 then slow pull-back
to full board at 55.5, caption grid extended to y0 1700, CTA exemption for
t > CTA_T with a caption-vs-CTA-text check).

## Known deviations from the brief (named, not hidden)

- L7 "Lincoln" (35.32) NOT re-punched — a whip to the top row and back in
  0.65 s would break the glide; punched at L1 naming.
- L9 Mary (50.16) / Powell (51.27) / Atzerodt (53.19) NOT re-punched —
  punched at first naming.
- L2 framing is z=0.50, not the brief's ~0.55 — forced by the three-photo
  fit (booth + Lincoln + us_map all fully in frame is geometrically
  impossible at z=0.55).
- Hook word "steal" measured at 3.34 s, not inside the first 3 s.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- "TO CUT THE HEAD OFF / THE GOVERNMENT" paper is 900 wide, not ~500.
- Pull-back to the full board completes at 55.5 s (during the CTA), not at
  CTA_T 53.9 — the cluster is held through caption 68 ('George Atzerodt'
  ends 53.75) so the caption has a free band; the CTA text appears at 53.9
  over the settling board.
- The four hanged were Mary Surratt, Lewis Powell, David Herold, George
  Atzerodt — John Surratt never appears. No address on screen anywhere.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/lincoln-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/lincoln/`.
