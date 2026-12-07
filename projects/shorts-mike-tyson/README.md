# Mike Tyson — SHORT (vertical 9:16, #36)

Documentary short #36 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 58.0 s = 1,740 frames (voice 55.98 s + 2.02 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the Boudica engine (itself forked from Qin Shi Huang).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/mike-tyson-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `mike-tyson-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (stamp slams at 26.15 / 31.03), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.00 s) + `voice/sfx_cues.json`.
- `audit_shorts_mike_tyson.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the Feb 1986 Tyson portrait is the hub photo card (tyson86, 1400w,
  cropped to landscape) and the AT&T Stadium photo is the closing card.
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/mike-tyson-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-mike-tyson.yml` — proof: FULL film 0–1740 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-mike-tyson-proof`.
- `render-kaz-shorts-mike-tyson-full.yml` — full render, 3-chunk matrix
  [0,1,2], 580 frames each (0–580, 580–1160, 1160–1740), artifacts
  `shorts-mike-tyson-part-*`.
- `join-kaz-shorts-mike-tyson.yml` — concat `-an`, verify 1,740 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `mike-tyson-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-mike-tyson-final` +
  `shorts-mike-tyson-master`.

## Audit result

Run 4 (2026-12-06): **0 failures, 0 warnings** (slots stable across two
consecutive runs, md5-identical). Run 1 had 11 failures: the D'Amato punch
keys were in the wrong column (cx 2700, D'Amato is x=900) + first-pass
Cap1 caption placements. Run 2 had 4 failures: caption 20
("eighty-five and by") had NO free slot — it spanned the 12.95→13.93 hub
glide, when hub + D'Amato + Brownsville stacked across the whole frame;
fixed by making the hub re-punch a 0.05s snap at 13.93 instead of a glide.
Run 3 had 3 failures: (f) samples still on the run-2 slot file (slots.json
had not been re-written because run 2 left event 20 unassigned). Run 4:
0/0 after re-running make_captions.py with the run-3 slots.
- 16 cards (12 photos, 4 papers), 17 tags, 16 ropes, 10 ovals, 2 stamps
  ("91 SECONDS" on spinks @26.15, "42-1" on tokyo @31.03). No KILLED
  stamps — nobody is killed in this story.
- 8 year cards: 1985 @12.51, 1986 @13.93 AND @18.41, 1990 @29.10,
  1992 @35.30, 1997 @43.37, 2003 @44.85, 2005 @49.77.
- 76 caption events, max rendered width 936 px (limit 940), 0 out of
  0.1–2.5 s range, 0 internal gaps > 0.4 s.
- SFX bed: 260 clicks (17 tags), 2 thuds, 16 rope scratches, 58.00 s.
- Photo-led 100.0% of runtime; all 13 punch-ins ≥432px (460–1014px).

## Fact notes (from BEAT-NOTES.md — hold these)

- The 1992 conviction is presented as a court record (Indianapolis jury,
  10 Feb 1992; six-year sentence; three years served, released Mar 1995).
  Tyson maintains his innocence. The complainant is NOT named or pictured
  anywhere in the build. No sexual detail, ever.
- Do NOT label any specific prison facility (sources differ); the prison
  photo is a GENERIC exterior, tagged only "PRISON".
- The Spinks photo is Tyson celebrating with the belts after the KO
  (Richard Drew, PD) — no body on the floor. The Douglas photo is a modern
  podium portrait, never passed off as 1990. The D'Amato photo is a small
  1959 AP portrait (291px) — used at 500w, softness expected.
- The Holyfield bites are stated as record only (disqualified round 3,
  licence revoked); "retaliation" is Tyson's account, never added as fact.
- The $23M debt figure is from the 2003 bankruptcy filing; the $300–400M
  career-earnings estimate is NOT stated anywhere.
- The 2024 Paul fight was sanctioned (Texas Dept. of Licensing and
  Regulation); the short says only "stepped back into the ring".
- CC credits for the description ONLY: Brownsville Library (QuasyBoy),
  Tokyo Dome (江戸村のとくぞう), Buster Douglas (The Okay-At-Best Mr. IS),
  prison exterior (Behnam oskar), Holyfield + Tyson 2019 (Toglenn),
  Jake Paul (Erik Drost), AT&T Stadium (Michael Barera). Public-domain
  files (tyson86, damato, berbick, spinks) get no credit.
