# Enron — SHORT (vertical 9:16)

Second short in the documentary-shorts run (1 short per long, 50 total).
1080x1920, 30 fps, film 58.4 s = 1,752 frames (voice 56.37 s + 2.03 s tail).
Kokoro `am_liam` narration, reused from prep — never regenerate. Kaz
evidence-board style, vertical fork of the Lincoln short engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/enron-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `enron-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (BANKRUPT slam), 16 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (58.40 s) + `voice/sfx_cues.json`.
- `audit_shorts_enron.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 14 photos (each used once) + `gas_pipelines.jpg` (feathered
  background map, not a card). Copied from the Enron long's assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from `~/workspace/long-form-videos/doc-shorts/enron-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-enron-s1.yml` — proof: FULL film 0–1752 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-enron-s1-proof`.
- `render-kaz-shorts-enron-s1-full.yml` — full render, 3-chunk matrix [0,1,2],
  584 frames each (0–584, 584–1168, 1168–1752), artifacts
  `shorts-enron-s1-part-*`.
- `join-kaz-shorts-enron-s1.yml` — concat `-an`, verify 1,752 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `enron-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-enron-s1-final` + `shorts-enron-s1-master`.

## Audit result

Run 2 (2026-12-06): **0 failures, 0 warnings** (84 ok lines). Run 1 had
13 failures; fixes: P1 paper y 1550 → 280 (clears the 1985 year card and
ken_lay — at 1550 it crossed the card box, at 300 it overlapped ken_lay by
14 px); P3 paper y 4300 → 3600 (cleared the 2001 year card); Row A cluster
z 0.55 → 0.43 (both columns fully in frame — at 0.55 the column photos were
half off-frame); added tag "ANDY FASTOW · CFO" at 29.41 (10 tags, 153
clicks) + slow drift key (33.0, 2700, 4100, 0.85) so a rope stays in frame
at 32.0 (gate (l) — the ethics→jpmorgan glide crossed a rope-free gap);
F_SAMPLES 9.5 → 8.2, 19.8 → 19.5, 51.0 → 50.6 (mid-whip moments replaced
with hold framings); courtroom punch 52.51 → 51.99 ("Skilling") + hold
52.5 (a punch at 52.51 is whipped off-frame by the usp punch 0.53 s later).

## Known deviations from the brief (named, not hidden)

- No Fastow portrait exists on Wikimedia Commons — `ethics_cover.jpg`
  (Enron Code of Ethics cover) is the substitute for the Fastow beat; no
  fabricated portrait of a real person, ever.
- No McKinsey photo exists — `skilling_mug.jpg` carries the Skilling beat.
- No KILLED stamps anywhere — no deaths are staged; Lay's natural death
  after the verdict is not stamped. One red BANKRUPT stamp on `moynihan`
  (the bankruptcy court) at L8.
- The $74bn figure is SHAREHOLDER VALUE LOST, not cash stolen — the short
  says only "vanished", and paper P1 ("SHAREHOLDER VALUE LOST") states it.
- L3 "Houston" (15.51) NOT re-punched — `houston_skyline` was punched at
  its L2 naming (7.30); the Row A cluster hold at 15.0 shows it.
- L9 "Lay" (50.44) NOT re-punched — `ken_lay` was punched at its L3
  naming (13.09); the L9 cluster shows the Rows E/F board instead.
- Courtroom punch lands on "Skilling" (51.99), not "sentenced" (52.51) —
  a punch at 52.51 would be whipped off-frame by the usp punch 0.53 s
  later (audit gate (n) at +0.15 s).
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- Pull-back to the full board completes at 56.5 s (during the CTA), not at
  CTA_T 54.4 — the cluster is held through the last caption so the caption
  has a free band; the CTA text appears at 54.4 over the settling board.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/enron-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/enron-s1/`.
