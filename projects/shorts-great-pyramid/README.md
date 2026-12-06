# Great Pyramid — SHORT (vertical 9:16, #32)

Documentary short #32 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 57.8 s = 1,734 frames (voice 55.83 s + 1.97 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Qin Shi Huang scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/great-pyramid-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `great-pyramid-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (stamp slam at 20.64), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (57.80 s) + `voice/sfx_cues.json`.
- `audit_shorts_great_pyramid.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the ground-level pyramid photo is the hub card (pyramid_ground, 1400w).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/great-pyramid-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-great-pyramid.yml` — proof: FULL film 0–1734 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-great-pyramid-proof`.
- `render-kaz-shorts-great-pyramid-full.yml` — full render, 3-chunk matrix
  [0,1,2], 578 frames each (0–578, 578–1156, 1156–1734), artifacts
  `shorts-great-pyramid-part-*`.
- `join-kaz-shorts-great-pyramid.yml` — concat `-an`, verify 1,734 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `great-pyramid-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-great-pyramid-final` +
  `shorts-great-pyramid-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings**. Run 1 had 19 failures
(all (f): first-pass Cap1 caption placements + cluster holds at cx=1800
cutting both photo columns at the frame edges); run 2 had 2 (L4 cluster
board check: only 2 photos visible at cy=3950). Fixes: cluster holds cx
1800→900 (Qin precedent — left column centred); L4 cluster cy 3950→3750
(Row A photo stays in the composition). After slots were written,
`make_captions.py` was re-run and the audit re-run to confirm 0/0.
- 17 cards (12 photos, 5 papers), 13 tags, 16 ropes, 8 ovals, 1 stamp
  (NOT SLAVES on town_plan @20.64).
- 2 year cards: 2560 BC @4.59, 1990 @34.96.
- 75 caption events, max rendered width 934 px (limit 940), 0 out of
  0.1–2.5 s range, 0 internal gaps > 0.4 s.
- SFX bed: 229 clicks (13 tags), 1 thud, 16 rope scratches, 57.80 s.

## Fact notes (from BEAT-NOTES.md — hold these)

- Labour was organised state service (corvée/bak) — NEVER "paid wages",
  "volunteers", or "free men" anywhere. Herodotus NEVER wrote "slaves" —
  do NOT add "Herodotus said slaves" anywhere.
- NO long exists for this topic; every image was sourced from Wikimedia
  Commons and licence-verified (see `assets/CREDITS.json`). AERA excavation
  photos of Heit el-Ghurab are copyrighted — never pulled. Photos of the
  Merer papyrus are licence-unverified — never pulled; the logbook beat is
  a paper card ("FRIENDS OF KHUFU / INSPECTOR MERER / LOGBOOK · TURA →
  GIZA"), never a faked papyrus photo.
- Never a generated face of Khufu — the only likeness is the ivory
  statuette photo. The Herodotus bust is a later Roman-era bust, tagged
  as such. The Meketre model is ~600 years later than Giza, tagged as a
  tomb model of bakers, NOT as Giza bakeries.
- The town plan + pyramid cross-section are labelled generated DIAGRAMS
  (place/scene only), never presented as photographs.
- The cemetery beat uses a 1903 photo of Giza mastaba tombs (Western
  necropolis, CC0) — tombs beside the pyramid, place only. No free photo
  of the workers' cemetery itself exists; no bodies/skeletons shown.
- The 20,000–30,000 figure is Lehner's total-workforce estimate, NOT the
  town headcount — tag reads "20,000–30,000 WORKERS". The town served
  mainly Khafre's/Menkaure's pyramids — never tag it "KHUFU'S TOWN".
- Merer's crew hauled casing stone by boat; they did not set blocks —
  never claim "Merer built the pyramid".
- No KILLED stamps — nobody is killed in this story. No free-footage
  clip exists or is specified — do not add one.

## Known deviations from the brief (named, not hidden)

- (TBD after proof.)

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/great-pyramid-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/great-pyramid-s1/`.
