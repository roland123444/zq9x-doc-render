# Julius Caesar — SHORT (vertical 9:16)

Second batch of the documentary-shorts run (1 short per long, 50 total).
1080x1920, 30 fps, film 58.9 s = 1,767 frames (voice 56.92 s + 1.98 s tail).
Kokoro `am_liam` narration, reused — never regenerate. Kaz evidence-board
style, vertical fork of the long engine.

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/julius-caesar-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
  DUR 58.9 = 1,767 frames; 14 photos each used once + `roman_empire_44bc.png`
  background map; 10 tags, 17 ropes, 5 ovals, 5 year cards, 1 KILLED stamp
  on largo_argentina at 53.62 ("daggers").
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `julius-caesar-short-captions.ass` (74 events, max width 936px).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (KILLED slam), 17 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (58.90 s) + `voice/sfx_cues.json` (188 clicks, 1 thud).
- `audit_shorts_julius_caesar.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 14 photos (each used once) + `roman_empire_44bc.png` (feathered
  background map, not a card). Copied from the Julius Caesar long's v2 assets.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`,
  `script.txt` (copied from `~/workspace/long-form-videos/doc-shorts/julius-caesar-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-julius-caesar.yml` — proof: FULL film 0–1767 in one dispatch,
  voice muxed (loudnorm −15, no adelay). Verify in pixels before the full render.
- `render-kaz-shorts-julius-caesar-full.yml` — full film, 3 chunks × 589 frames
  (0–589, 589–1178, 1178–1767), one job per chunk, CRF-18 silent.
- `join-kaz-shorts-julius-caesar.yml` — concat with `-an`, mux voice + SFX bed
  (amix, loudnorm −15), burn `julius-caesar-short-captions.ass`, CRF-30 final.

## Known design notes (for the proof stage)

- CTA text appears at 54.9 over the settling board (pull-back completes 56.5,
  Lincoln blemish #7 analog); L3 "Rome" (11.43) and L8 have no re-punches
  (deliberate); tag 10 anchors eid_mar_obv, not largo (0.51 s whip).
- No Venus / Cassius / Calpurnia / soothsayer portraits exist — document cards
  P1/P3 + EID MAR coin substitute. Hook: "stabbed" 0.18–0.52 s,
  "twenty-three times" 0.52–1.45 s, "best friends" 1.76–2.34 s.
