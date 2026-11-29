# CANNAE — BUILD BRIEF (Phase 1 → Phase 2 handoff)

Title: "Cannae: The Worst Day in Roman History" (#11 in the 50).
Film: voice 715.12s → DUR 715.12s = 21,453 frames (8 chunks: 2682x5 + 2681x3). (Coordinator correction: the agent used the last-word end 713.09s; the standing convention is film = voice duration.)
NO warning/disclaimer cards (user rule 2026-11-28) — the video starts straight into the story.
Offset 0.0 — film time = voice time.

## Phase 1 numbers (fill from the Phase 1 report)
- Script: 40 lines, 2,447 spoken words.
- FACT-NOTES.md: 36 verified claims (Polybius Histories 3, Livy 22–23, Plutarch Life of Fabius).
- Voice: Kokoro am_liam, speed 1.0, 4 takes (L01–10, L11–20, L21–30, L31–40), spliced pauses
  (commas 0.15s, periods 0.35s; 118 pause inserts). Duration 715.12s (last word ends 713.09s),
  max -0.2 dB, 0 clipped samples (sample-level check). Per-take RMS 0.0779–0.0784 (consistent).
  Rate 205.9 w/min. Take durations: 182.84s / 167.18s / 162.77s / 187.12s.
- Alignment: voice/words.json 2,447 words, exact script-word match; line_spans.json 40/40 lines,
  0 mismatches. 2,585 align tokens, 0 unknown after voice/spoken.json (39 phonetic expansions for
  names: Cannae "can eye", Varro "bar oh", Hasdrubal "has drew bull", etc.).
- ASR (faster-whisper base.en, decoded PCM): opening WER 4.2% (0–60s), mid WER 14.1% (300–360s).
  Mid diffs are almost entirely the deliberate phonetic name spellings heard as separate words
  (Hasdrubal → "his Drew Bowl", Numidians → "new mid-E-Un-S", Mago → "may go", Polybius →
  "Paul Ibe-Us", Paullus → "Paulus") plus homophones (plain/plane, centre/center) and one
  window-edge truncation ("advanced" cut at the 360.0s window end). Only genuine mishearings:
  "thousand" → "zero" once (opening) and "javelins" → "javelin" (mid).
- Captions: cannae-captions.ass, 826 events, Noto Sans 56 Bold, outline 3, MarginV 260, OFFSET 0.0,
  chunks ≤3 words, max rendered width ≤1670px. First event 0:00:00.00, last ends at last word end.
- Assets: 18 Wikimedia Commons files (assets/ + assets/credits.json), all viewed by the Phase 1
  agent. B&W by construction. No body/corpse/wound photo anywhere. Two files viewed and DROPPED
  for showing fallen men: Trumbull's "Death of Paulus Aemilius" and the 14th-century Livy
  manuscript miniature of Cannae (see ASSETS.md).
- Cards: 81 (24 photos, 57 papers), 0 overlapping pairs, every line L01–L40 has ≥1 card,
  max t0 < voice duration. card_specs.py → /tmp/cannae_cards.json (t0 = trigger word start EXACTLY,
  no +10 — film = voice time).
- Map card: cannae_diagram.png (USMA "Destruction of the Roman Army") at L02/L17/L25; second map
  hannibal_route.png at L03. Pins from the maps' own labels (see ASSETS.md).
- Chapters (5): (0.00, "THE ROAD TO CANNAE", "218–216 BC"), (186.64, "THE PLAIN", "THE AUFIDUS · 216 BC"),
  (289.42, "THE CRESCENT", "THE TRAP IS SET"), (422.82, "THE POCKET", "THE CIRCLE CLOSES"),
  (539.95, "ROME REFUSES", "THE AFTERMATH").
- Reveal: 683.72 (L40 first card), title: 712.05 (thesis card "CANNAE: / THE WORST DAY / IN ROMAN HISTORY").
- KILLED stamps: 4 — all on PLACE photos only (see BEAT-LIST.md); no body photo anywhere.

## Standing rules carried into Phase 2
- One voice (Liam) throughout; no second voice for quotes (Maharbal's rebuke is read by the
  narrator with spoken attribution).
- No disclaimer/warning cards. B&W images. Pic-coverage: every named place/person pictured at
  the moment the narration mentions them (see ASSETS.md audit). Cards never stack.
- The Capuan bust of Hannibal is a Roman-era work of uncertain attribution — never present it
  as a portrait from life. The Slodtz statue (1704) and Leutemann woodcut (19th c.) and Cort
  engraving (1567) are later artworks, labelled as such. Gladius/pilum/scutum photos are of
  reconstructions on display, labelled as such.
- Numbers on screen must match the narration exactly; where the sources disagree (Polybius
  70,000 vs Livy ~48,000 dead), the cards show the source with the number.
