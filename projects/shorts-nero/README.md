# Nero — SHORT (vertical 9:16, #41)

One short per long, 51 total. Nero is #41 ("Nero: He Didn't Fiddle While
Rome Burned — What He Did Was Worse", TITLES.md L73). 1080x1920, 30 fps,
film 57.8 s = 1,734 frames (voice 55.83 s + 1.97 s tail). Kokoro `am_liam`
narration, reused from prep — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (Troy scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/nero-s1/` BEAT-NOTES.md +
  STATE.md). `python board_engine.py full START END out.mp4` renders
  CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `nero-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (LIE/RUMOUR slams), 16 rope-draw scratches. Output: `voice/sfx_bed.wav`
  (57.80 s) + `voice/sfx_cues.json`.
- `audit_shorts_nero.py` — the audit gate. **0 failures before any render.**
  Re-run after every engine/caption change; it re-writes `slots.json` +
  `caption_slots.json`, then re-run `make_captions.py` and re-audit.
- `assets/` — 14 photos (each used once) + `rome_map.jpg` (Lanciani Forma
  Urbis Romae Tav. 01, cropped to the map frame; feathered background map,
  not a card). `assets/MANIFEST.json` (licences + source URLs) and
  `assets/CREDITS.json` (CC-only description credits).
- `voice/` — `voice.wav` (md5 992f354cd16d41d0e22500dfc162622c, pulled from
  repo commit e49b690 — never the truncated /home `_take1.wav`),
  `words.json`, `line_spans.json`, `spoken.json`, `script.txt`.

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-nero.yml` — proof: FULL film 0–1734 in one dispatch,
  voice mux loudnorm −15 (no adelay), CRF-30, artifact `shorts-nero-proof`.
- `render-kaz-shorts-nero-full.yml` — full render, 3-chunk matrix [0,1,2],
  578 frames each (0–578, 578–1156, 1156–1734), artifacts
  `shorts-nero-part-*`.
- `join-kaz-shorts-nero.yml` — concat `-an`, verify 1,734 frames, mux
  voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `nero-short-captions.ass`, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
  Artifacts: `shorts-nero-final` + `shorts-nero-master`.

## Audit result

Run 3 (2026-12-07): **0 failures, 0 warnings** (audit run 1 had 25
failures; run 2 had 7; fixes: Octavia tag dx −60, L9 tag dx +110,
TACITUS paper 4700 → 5000, L9 cluster cy 5300 → 5490, pull-back delayed
53.8 → 53.9–57.8 so caption 67 has a free slot, F-sample times moved
off mid-glide/pull-back moments, full-board check 55.0 → 57.5).
71 caption events, max rendered width 925px (limit 940), slots: 63×S1
+ 8 grid slots. CTA widths measured: NERO 293px, sub1 480px, sub2
839px (all ≤1000px, margins ≥120px).

## Known deviations from the brief (named, not hidden)

- No KILLED stamp — deliberate (prep decision): no verified killing-site
  place photo exists; deaths are carried by narration + the Siemiradzki
  painting + the Sebasteion relief. Never improvise one onto a painting.
- Octavia has no portrait — she gets a name/document paper
  ("OCTAVIA / WIFE — 62 AD") + a tag, never a generated likeness.
- L9 "fiddle" (51.22) NOT re-punched — punched at the L1 naming (3.83);
  L9 holds the Rows E/F cluster instead. L4 "Tacitus" (23.01) NOT
  re-punched — the intaglio punch at "sang" (20.45) covers the beat.
- Anzio photo is the Grotta di Nerone cliff at Anzio, cropped tight on
  the cliff + grotto arches (modern beachgoers at the bottom are OUT).
- Rome map is Lanciani Tav. 01 (Piazza del Popolo / Pincio sheet) — a
  vintage Rome map used as feathered backdrop, not the Forum sheet.
- Year cards are 1.4 s each (59/62/68 are spoken 1.45 s apart, so longer
  cards would overlap each other).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/nero-short.mp4`
(goal-files copy blocked by EDQUOT at build time — verified final kept as
the GitHub join artifact + /tmp copy; see coordinator report.)
