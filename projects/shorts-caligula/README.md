# Caligula — SHORT (vertical 9:16, #38)

Documentary short #38 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 56.1 s = 1,683 frames (voice 54.15 s + 1.95 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Boudica scaffold).

## Hard flags

- The horse appointment is a PLAN ("consul", NOT "senator" — the long's
  title says senator; the short says consul, which is accurate). Incitatus
  was NEVER made consul. Never call Caligula mad.
- No certain likeness of Caligula exists: bust/statue photos only, never a
  generated face, never present an illustration as a real likeness. The hub
  is the Louvre bust (Carole Raddato photo, NOT the prep's low-res
  "Caligula bust.jpg" which would upscale 3.3x and read blurry).
- KILLED stamp on the PLACE photo only (Palatine Hill), never a body.
  No disclaimer card. No free footage (none planned).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/caligula-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
  Bust hub punch is z=0.70 (the 1423-tall bust cannot centre at y=600 at
  z=0.85 — it runs off the top of the frame). Germanicus punch is on
  "father" 16.27 (tag dies 20.27) so the map snap (20.27->20.32) lands
  before tag5 starts on "prayed" 20.58 — a tag must never start before
  its camera arrives (tag-containment gate (t)).
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `caligula-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (stamp slam at 45.21), 14 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (56.10 s) + `voice/sfx_cues.json`.
- `audit_shorts_caligula.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit. Gate (t) also screens the (f) sample grid, not just the
  event-anchored 0.1s grid — the two grids can disagree by a few ms and
  pass a slot that collides at an (f) sample by a few px.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the Louvre bust is the hub photo card (bust, 1200w) and the 14 AD
  empire map is a Row A photo card (map, 600w).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/caligula-s1/`).

## Audit

0 failures, 0 warnings (2026-12-06). Photo-led 100% of runtime.
CTA title 436px / sub1 921px / sub2 672px (all ≤1000px, ≥40px margins).
