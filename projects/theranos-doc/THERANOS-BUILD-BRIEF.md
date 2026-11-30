# THERANOS — BUILD BRIEF (Phase 1 complete, for the Phase 2 agent)

Title: "Theranos: A Drop of Blood, a $9 Billion Lie" (#13 in the 50).
Working dir: `~/workspace/long-form-videos/theranos/`

## Film
- **DUR = 735.01s = voice wav duration** (film duration = VOICE duration, not the
  last-word end; the last word ends at 735.01s, so there is no trailing silence —
  the film ends exactly at the last word, as in the Taylor Swift build).
- **Frames = floor(735.01 × 30) = 22,050** (8 chunks: 2756×7 + 2758).
- NO warning/disclaimer cards (user rule 2026-11-28) — the video starts straight
  into the story. OFFSET 0.0: film = voice timeline.
- Chapters (5): (0.00, "THE HOOK", "ONE DROP OF BLOOD"),
  (84.51, "THE FOUNDER", "STANFORD · 2002–2004"),
  (159.23, "THE PEAK", "NINE BILLION DOLLARS · 2014"),
  (351.10, "THE EXPOSÉ", "THE WALL STREET JOURNAL · OCTOBER 2015"),
  (555.07, "THE TRIALS", "SAN JOSE · 2021–2022").
- Reveal 717.99 (L40 first card, photo holmes_2014), title 722.28
  ("THERANOS:" / "A DROP OF BLOOD," / "A 9 BILLION DOLLAR LIE").
  Thesis paper = L40 card at 731.25 ("THE WARNING" / "A STORY NO ONE CHECKED").
- KILLED stamps: NONE — nobody was killed in this story. No body photo anywhere.

## Script
- `script.txt`: 40 lines, **2,495 words**. One voice (Liam) throughout; quotes are
  read by the narrator with spoken attribution — no second voice.
- Numbers are spelled out throughout (no digits in the narration text).

## Fact notes
- `FACT-NOTES.md`: 43 verified claims, sources WSJ (Carreyrou), NYT, SEC complaint
  2018-41, DOJ trial records, CMS letters 2016, Carreyrou "Bad Blood", Fortune, Forbes,
  Arizona AG settlement 2017. Reported-vs-confirmed flagged throughout.
- Known source disagreements recorded in FACT-NOTES: Edison test count (SEC: about
  12 of 200+; WSJ former employee: 15 of 240+ — script uses the WSJ figure with
  attribution); Safeway $350M is reported, never confirmed; $9B is a funding-round-
  implied valuation, not a verified value.
- Patient harm stated only as documented (voided/corrected results, CMS "immediate
  jeopardy"); no individual patient story is invented.

## Narration
- Kokoro `am_liam`, speed 1.0, 4 takes (lines 1–10, 11–20, 21–30, 31–40), joined
  with the spliced-pause method (commas ~0.15s, periods ~0.35s, 141 pause inserts).
- `voice/voice.wav`: 735.01s, 24 kHz. Clean-and-clear check (`check_clean.py`):
  max **−1.0 dB**, **0 clipped samples** (sample-level), per-take RMS 0.0780–0.0783
  (consistent). Takes: −1.0 / −1.7 / −1.9 / −2.1 dB max, 0 clipped each.
- Alignment: `voice/words.json` — **2,495/2,495 words, 0 mismatches**;
  `line_spans.json` — 40/40 lines. Zero gaps at punctuation boundaries: 0
  (2,186 zero gaps overall are ordinary within-phrase word flow, as in prior builds).
- Spoken overrides (`voice/spoken.json`): Theranos → "there uh nose",
  Balwani → "ball wah nee", Carreyrou → "carry rue", Rosendorff → "rose en dorf",
  Walgreens → "wall greens", eighty-four/fifty-two/twenty-six → split, self-made →
  "self made". All override tokens verified in the CMU dict before generation.
- NOTE: the first `gen_narration.py` run was killed (SIGTERM) during take 4;
  takes 1–3 were checkpointed and reused on re-run — no takes were lost.
- ASR check (faster-whisper base.en, decoded-PCM feed, `asr_check.py`):
  opening window 0–61.39s (cut at the comma after "do,"), mid window 293.64–360.88s
  (L17 first word to the comma after "results,") — both cut at phrase boundaries.
  **WER opening 3.8%** (ref 213 / hyp 215), **WER mid 8.8%** (ref 215 / hyp 216).
  All diffs are same-sound name spellings from the spoken overrides
  (Theranos → "their unnose", Rosendorff → "Rose and Dorff", Carreyrou →
  "Kerry Roo"), number-format normalisation ("two thousand and fifteen" →
  Whisper "2015" → "twenty fifteen"; "$9 billion" → "nine billion"),
  spelling ("for ever" → "forever", "Doctor" → "Dr."), or window-edge words
  the skip_last/skip_first trims cut from the reference. One genuine ASR
  confusion: "finger prick" heard as "fingerprint" in the mid window — the
  forced alignment (2,495/2,495) confirms the script words are in the audio.

## Captions
- `theranos-captions.ass`: **846 events**, Noto Sans 56 Bold, outline 3, MarginV 260,
  OFFSET 0.0. First event 0:00:00.00, last ends 0:12:15.01. Chunks ≤3 words,
  max rendered width 912px (limit 1670), 0 events out of 0.1–2.5s range,
  0 events with a >0.4s gap inside.

## Assets
- `assets/`: **18 Wikimedia Commons files**, all viewed, author + licence + source
  URL each in `assets/credits.json` and `ASSETS.md`. 3 Holmes portraits, 8 people
  (Balwani, Tyler Shultz, George Shultz, Kissinger, Mattis, Nunn, Perry, Boies),
  7 places (Stanford Quad, Page Mill Road, Walgreens, Phoenix, WSJ building,
  San Jose Old Courthouse, generic laboratory). Files over 3000px resized to 3000px.
- NOT on Commons (substitutes used, never a fabricated image of a real person):
  the Edison device / MiniLab (paper cards + lab photo); Theranos HQ building
  (Page Mill Road photo — HQ stood at 1701 Page Mill Road); Erika Cheung, John
  Carreyrou, Channing Robertson, Adam Rosendorff (paper cards + the relevant
  place/lab photo at the moment each is named).
- Pic-coverage: every named place/person is pictured at the moment mentioned
  (see ASSETS.md coverage table).

## Cards
- `card_specs.py` → `/tmp/theranos_cards.json`: **88 cards (20 photos, 68 papers)**,
  packed into 9 columns (x = 2600 + 750*k, 150px gaps), **0 overlapping pairs**
  (verified pairwise), every line L01–L40 has ≥1 card (min 2 per line),
  max t0 731.25 < voice duration 735.01.
- Card t0 = trigger word's voice start EXACTLY (no +10 — the fixed convention).
- Full per-line listing in `BEAT-LIST.md` (88 card lines).

## Phase 2 handoff
- Inputs for Phase 2: `script.txt`, `FACT-NOTES.md`, this brief, `BEAT-LIST.md`,
  `ASSETS.md`, `voice/voice.wav`, `voice/words.json`, `line_spans.json`,
  `theranos-captions.ass`, `card_specs.py`, `/tmp/theranos_cards.json`,
  `assets/` + `assets/credits.json`.
- Description note (no on-screen card): events and disputed claims are presented
  unfiltered, as reported. Full photo credits go in the video description only.
