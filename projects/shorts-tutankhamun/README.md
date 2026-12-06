# Tutankhamun — SHORT (vertical 9:16, #26)

Documentary short #26 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 58.6 s = 1,758 frames (voice 56.61 s + 1.99 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Frank Abagnale scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/tutankhamun-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `tutankhamun-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (NO CURSE stamp slam at 49.98), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.60 s) + `voice/sfx_cues.json`.
- `audit_shorts_tutankhamun.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Abagnale precedent).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/tutankhamun-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-tutankhamun.yml` — proof: FULL film 0–1758 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-tutankhamun-proof`.
- `render-kaz-shorts-tutankhamun-full.yml` — full render, 3-chunk matrix
  [0,1,2], 586 frames each (0–586, 586–1172, 1172–1758), artifacts
  `shorts-tutankhamun-part-*`.
- `join-kaz-shorts-tutankhamun.yml` — concat `-an`, verify 1,758 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `tutankhamun-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-tutankhamun-final` +
  `shorts-tutankhamun-master`.

## Audit result

(TBD — run 1 pending.)

## Fact notes (from BEAT-NOTES.md — hold these)

- The curse is attributed to "the papers" in the script, never asserted
  as fact. No curse inscription exists in KV62; BMJ 2002 found no
  survival effect. NO KILLED stamps — nobody is murdered; Carnarvon
  died of an infected bite. One stamp: NO CURSE on Howard Carter.
- Reign c. 1332–1323 BC, 18th Dynasty (conventional chronology);
  discovery 4 Nov 1922, opening 26 Nov 1922 ("wonderful things");
  5,398 objects catalogued; innermost coffin opened 28 Oct 1925.
- Carnarvon died 5 Apr 1923; Carter died 2 Mar 1939 — sixteen years
  after the discovery. Cause of death is NOT in the script (unsettled).
- The Carnarvon portrait is George Herbert, 5th Earl, reclining
  reading in Egypt (Harry Burton, PD). The 18th-century engravings
  4674085/4674086 are a DIFFERENT (earlier) Earl — banned, wrong person.
- No free-footage clip was found; none is used.

## Known deviations from the brief (named, not hidden)

- L5 "candle" (23.0) is NOT re-punched on the sealed door — the
  tomb-steps hold covers the whole L5 discovery beat.
- L7 "today" (42.31) is NOT re-punched — the mask hold covers it.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- The two BC years land 0.86 s apart, so they get two quick year cards
  ("1332 BC" 8.49–9.32, "1323 BC" 9.35–10.8) instead of one range card —
  each spoken year is big and bold at its moment.
- The gold-coffin slide (ETH-BIB) is cropped on disk to the photo area
  only (caption strip + archive label removed).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/tutankhamun-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/tutankhamun-s1/`.
