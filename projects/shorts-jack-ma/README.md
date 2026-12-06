# Jack Ma — SHORT (vertical 9:16)

Second short in the doc-shorts rollout (Lincoln pilot approved 2026-12-06).
Forked from `projects/shorts-lincoln/`; topic data from
`~/workspace/long-form-videos/doc-shorts/JACK-MA-PILOT-BRIEF.md`.

- Film: 1080x1920, 30fps, 1,719 frames, 57.3s (voice 55.25s + 2.05s tail).
- Voice: Kokoro am_liam, prepped (never regenerate) — `voice/voice.wav`,
  `words.json`, `line_spans.json`, `spoken.json`.
- 11 photo cards (each once) + china_map background; 5 papers; 10 tags;
  13 ropes; 5 red ovals; ONE REJECTED stamp (kfc_hangzhou, L5); FIVE
  YEAR_CARDs (1964, 1995, 1999, 2003, 2014).
- Captions: `make_captions.py` → `jack-ma-short-captions.ass` (Noto Sans
  Bold 100, MarginV 460 slot 1, chunks ≤3 words, split >940px).
- SFX: `make_sfx_bed.py` → `voice/sfx_bed.wav` + `voice/sfx_cues.json`
  (clicks at 22 cps, 1 thud, 13 rope scratches; no music bed).
- Audit: `audit_shorts_jack_ma.py` — 0 failures / 0 warnings before any render.
- Workflows: `render-kaz-shorts-jack-ma.yml` (proof = full film 0–1719),
  `render-kaz-shorts-jack-ma-full.yml` (3 chunks × 573),
  `join-kaz-shorts-jack-ma.yml` (concat -an, voice+SFX amix, loudnorm -15,
  captions burned, CRF-30).

Renders on GitHub only; nothing renders on this machine.
