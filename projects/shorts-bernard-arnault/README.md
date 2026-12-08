# Bernard Arnault — SHORT (vertical 9:16, #45 of 51)

One short per long. 1080x1920, 30 fps, film 58.9 s = 1,767 frames
(voice 56.90 s + 2.0 s tail). Kokoro `am_liam` narration, reused — never
regenerate. Kaz evidence-board style, vertical fork of the long engine.

Hook: "He bought the house of Dior for one franc" ("one franc" 1.26–1.88 s).
CTA (spoken + on-screen): "One franc bought Dior. Watch the full story on
the channel." Title on screen: ARNAULT.

## Files

- `board_engine.py` — the board engine.
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
  Board 3600x6400, R=2.0. Layout: hub row (arnault2c + dior) + columns
  x=900/2700, rows A–D. 10 photos, 8 papers, 10 tags, 12 ropes, 10 ovals,
  1 stamp ("WOLF IN CASHMERE" on arnault1), 7 year cards (1949, 1984,
  1987, 1989, 2021, 2023, 2024).
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px, never spanning a
  narration line. Reads `caption_slots.json` + `slots.json` when present
  (written by the audit). Output: `bernard-arnault-short-captions.ass`
  (76 events, max width 930px).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (WOLF IN CASHMERE stamp slam), 12 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.90 s) + `voice/sfx_cues.json`.
- `audit_shorts_bernard_arnault.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 10 photos, each used once (L9 CTA returns the hub portrait
  arnault2c — the one deliberate repeat allowed):
  `arnault1.jpg`, `arnault2c.jpg`, `arnault3.jpg` (three DIFFERENT files
  from the 2017 Jérémy Barande CC BY-SA 2.0 series — credit in the
  description), `roubaix.jpg`, `dior.jpg`, `vuitton.jpg`, `moet.jpg`,
  `sephora.jpg`, `bulgari.jpg`, `tiffany.jpg`.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (prep, md5-verified), `sfx_bed.wav`, `sfx_cues.json`.

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-bernard-arnault.yml` — proof: FULL film 0–1767 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-bernard-arnault-proof`.
- `render-kaz-shorts-bernard-arnault-full.yml` — full render, 3-chunk
  matrix [0,1,2], 589 frames each (0–589, 589–1178, 1178–1767),
  artifacts `shorts-bernard-arnault-part-*`.
- `join-kaz-shorts-bernard-arnault.yml` — concat `-an`, verify 1,767
  frames, mux voice + SFX bed via amix (duration=longest) then
  loudnorm −15, burn `bernard-arnault-short-captions.ass`, CRF-30,
  explicit `-map 0:v:0 -map "[aout]"`. Artifacts:
  `shorts-bernard-arnault-final` + `shorts-bernard-arnault-master`.

## Audit result

**0 failures, 0 warnings** (stable across the caption regeneration).
Run 1 found: year-card/paper overlaps, cluster z 0.50 photo clipping,
tag containment at pull-back, caption slots. Fixes: cluster z → 0.44;
"1 FRANC" paper → (1800,1700); middle papers 900w → 700w (photo area
beats paper area in the dense L8 framing); 9K cluster cy → 3000 (hub
photos leave the frame); arnault1 appears at 17.53 ("nine") so the card
is on screen for the 19.03 whip; L8 camera static cy 5200 with ±20 cx
drifts only (cy drift slid the $15.8B paper into the NO SUCCESSOR tag);
$15.8B paper → (1800,4850); line-boundary caption splitting.

## Known deviations / hard flags (named, not hidden)

- Fortune figures are DATED (Forbes 2023/2024 — $233bn is never presented
  as current; Forbes real-time Nov 2026 ~$117bn).
- Delphine Arnault: NO free portrait found — name card only.
- No Forbes cover reproduction; no KILLED stamps; no disclaimer; no free
  footage. Nicknames "wolf in cashmere" / "the terminator" attributed to
  "the press".
- Photo-led 94.6% of runtime (audit gate c).
- L9 CTA returns the hub portrait arnault2c (the one deliberate repeat).
- Film has only ~0.1 s margin under 59 s — the build adds no tail
  beyond ~2 s.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/bernard-arnault-short.mp4`
