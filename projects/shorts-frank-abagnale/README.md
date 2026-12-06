# Frank Abagnale — SHORT (vertical 9:16, #25)

Documentary short #25 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 58.1 s = 1,743 frames (voice 56.11 s + 1.99 s tail). Kokoro
`am_liam` narration, reused — never regenerate. Kaz evidence-board style,
vertical fork of the long engine (copied from the Troy scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/frank-abagnale-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `frank-abagnale-short-captions.ass` (73 events).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 2 thuds
  (stamp slams at 2.03 / 27.99), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.10 s) + `voice/sfx_cues.json`.
- `audit_shorts_frank_abagnale.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the 1960s Pan Am route map is a photo card (panam_routes, Row D).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/frank-abagnale-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-frank-abagnale.yml` — proof: FULL film 0–1743 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-frank-abagnale-proof`.
- `render-kaz-shorts-frank-abagnale-full.yml` — full render, 3-chunk matrix
  [0,1,2], 581 frames each (0–581, 581–1162, 1162–1743), artifacts
  `shorts-frank-abagnale-part-*`.
- `join-kaz-shorts-frank-abagnale.yml` — concat `-an`, verify 1,743 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `frank-abagnale-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-frank-abagnale-final` +
  `shorts-frank-abagnale-master`.

## Audit result

Run 3 (2026-12-06): **0 failures, 0 warnings** (run 1 had 31 failures;
run 2 had 8; fixes: papers moved clear of year cards, cobb→hollywood
rope t0 48.74, 5.5 key z 0.57 (707 was 2px over the right edge at 5.8),
abagnale hold extended to 10.11 with a 0.05 s snap to new_rochelle so
captions 11 + 12 both sit in static framing, mid-glide brake key 12.9
so the rail rope is still on screen at 13.0).

## Fact notes (from BEAT-NOTES.md — hold these)

- Carl Hanratty is NOT named anywhere (film composite; the real agent was
  Joseph Shea). No chase montage, no "most wanted" claims.
- $2.5M / 17,000 cheques are Abagnale's OWN claims, framed "He said";
  the documented federal case is ten cheques, $1,448.60 (L7).
- The 1974 Friendswood arrest photo must NOT stand in for the 1970 arrest.
- No film still/poster (copyrighted). *Catch Me If You Can* (2002) is named
  only as what the story became.
- Great Meadow inmate #25367, 26 July 1965 – 24 Dec 1968. Arrested Cobb
  County, Georgia 2 Nov 1970; sentenced April 1971 to 12 years; paroled
  8 Feb 1974; advised companies/FBI on fraud (lectured at FBI Academy;
  FBI denied employing him — script says "advise", not "employed by").

## Known deviations from the brief (named, not hidden)

- L1 "doctor" (3.09) / "law" (4.25) are NOT re-punched — the 707 punch
  at 2.03 covers the whole L1 legend.
- L9 "paper trail" (52.4) is NOT re-punched on any photo — the hollywood
  hold covers L9.
- Ropes run via the horizontal rail, not direct centre-to-centre spokes
  (direct spokes would cross every intermediate photo).
- The cheque card is a real signed American check (Gerald Ford, NMAH),
  tagged "PRINTED PAYROLL CHEQUES" — not presented as a Pan Am cheque.
- hospital.jpg is Grady Memorial, Atlanta, tagged "ATLANTA HOSPITAL" —
  not "the" hospital he worked at.
- Year cards are 1.4 s each (1965/1968/1970 never overlap in time).

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/frank-abagnale-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/frank-abagnale-s1/`.
