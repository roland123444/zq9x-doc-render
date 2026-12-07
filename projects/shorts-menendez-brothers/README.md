# Menendez Brothers — SHORT (vertical 9:16, #40)

Documentary short #40 of the 51-short run (1 short per long). 1080x1920,
30 fps, film 54.4 s = 1,632 frames (voice 52.37 s + 2.03 s tail). Kokoro
`am_liam` narration, reused — never regenerate (take 1 clipped at peak
1.044; the stored take was attenuated x0.94 in place, peak 0.940, 0
clipped). Kaz evidence-board style, vertical fork of the long engine
(copied from the Boudica scaffold).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/menendez-brothers-s1/`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `menendez-brothers-short-captions.ass`.
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (KILLED stamp slam at 17.55), 16 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (54.40 s) + `voice/sfx_cues.json`.
- `audit_shorts_menendez_brothers.py` — the audit gate. **0 failures before
  any render.** Re-run after every engine/caption change; it re-writes
  `slots.json` + `caption_slots.json`, then re-run `make_captions.py`
  and re-audit.
- `assets/` — 12 photos (each used once, all B&W by construction) +
  `CREDITS.json` (Wikimedia Commons file-page URL + licence per file).
  No background map (MAP_KEY None — bare board, Theranos precedent);
  the 2023 mugshots are the hub photo card (mugshots, 1400w) and the
  Beverly Hills map is a Row A photo card (beverly_map, 600w).
- `voice/` — `voice.wav`, `words.json`, `line_spans.json`, `spoken.json`
  (copied from `~/workspace/long-form-videos/doc-shorts/menendez-brothers-s1/`).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-menendez-brothers.yml` — proof: FULL film 0–1632 in one
  dispatch, voice mux loudnorm −15, CRF-30, artifact
  `shorts-menendez-brothers-proof`.
- `render-kaz-shorts-menendez-brothers-full.yml` — full render, 3-chunk matrix
  [0,1,2], 544 frames each (0–544, 544–1088, 1088–1632), artifacts
  `shorts-menendez-brothers-part-*`.
- `join-kaz-shorts-menendez-brothers.yml` — concat `-an`, verify 1,632 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `menendez-brothers-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-menendez-brothers-final` +
  `shorts-menendez-brothers-master`.

## Audit result

Run 4 (2026-12-06): **0 failures, 0 warnings** (53 sampled hold frames).
Run 1 had 21 failures (prison hold frozen 46–52s; courthouse punch cy
copied from the cassette punch; caption 26 straddling the mansion→cluster
glide with no free slot). Run 2: 20 (P4 paper bigger than the panorama
prison photo in the punch framing; caption 27 straddling the snap). Run 3:
13 (police oval off-frame before the snap; caption 28 straddling the
snap). Fixes: courthouse punch cy 4774→5574; prison hold → visible
push-in (z 0.85→0.95); P4 moved to (1800,5150); cluster snap moved into
the 21.36–21.58 caption gap (21.40→21.45); police oval t0 20.16→21.58.
- 16 cards (12 photos, 4 papers), 12 tags, 16 ropes, 10 ovals, 1 stamp
  (KILLED on the mansion place photo @17.55).
- 4 year cards: 1989 @10.87, 1990 @30.77, 1996 @41.43, 2025 @44.76.
- 70 caption events, max rendered width 927 px (limit 940), 0 out of
  0.1–2.5 s range, 0 internal gaps > 0.4 s.
- SFX bed: 215 clicks (12 tags), 1 thud, 16 rope scratches, 54.40 s.
- CTA title "THE MENENDEZ BROTHERS" at 72px serif = 932px wide
  (margins 74px); subs 887px / 839px at 40px mono — all inside gate (s).

## Hard flags

- Abuse vs money is BOTH SIDES CLAIMED — tag "ABUSE OR MONEY?" is a
  question, never a verdict. No sexual detail ever.
- NO free portrait of José or Kitty exists — name tag + papers only, never
  generate a fake photo of a real person.
- NO mansion photo on Commons — the place photo is Greystone Mansion
  (a Beverly Hills mansion, NOT the Menendez home), tagged "BEVERLY
  HILLS", never presented as the house itself.
- ONE KILLED stamp only, on the place photo. No body photos anywhere.
- The 2025 resentencing did NOT overturn the convictions — the short must
  not read as a release (both brothers denied parole Aug 2025, still in
  prison). No free footage exists — photos-only build.

## Photo credits (CC only, for the video description)

- Hollywood Sign.jpg — Thomas Wolf, www.foto-tw.de — CC BY-SA 3.0 —
  https://commons.wikimedia.org/wiki/File:Hollywood_Sign.jpg
- Greystone Mansion.JPG — CC BY-SA 3.0 —
  https://commons.wikimedia.org/wiki/File:Greystone_Mansion.JPG
- Ford Crown Victoria Beverly Hills Police Car.jpg — Supermac1961 —
  CC BY 2.0 —
  https://commons.wikimedia.org/wiki/File:Ford_Crown_Victoria_Beverly_Hills_Police_Car.jpg
- Van Nuys Courthouse.JPG — Cbl62 — CC BY-SA 3.0 —
  https://commons.wikimedia.org/wiki/File:Van_Nuys_Courthouse.JPG
- CourtGavel.JPG — Jonathunder — CC BY-SA 4.0 —
  https://commons.wikimedia.org/wiki/File:CourtGavel.JPG
- Beverly Drive Looking North From Wilshire 2015.jpg — Toglenn —
  CC BY-SA 3.0 —
  https://commons.wikimedia.org/wiki/File:Beverly_Drive_Looking_North_From_Wilshire_2015.jpg
- CDCR - Richard J. Donovan Correctional Facility by Don Ramey Logan.jpg —
  Don Ramey Logan — CC BY 4.0 —
  https://commons.wikimedia.org/wiki/File:CDCR_-_Richard_J._Donovan_Correctional_Facility_by_Don_Ramey_Logan.jpg
- Public domain (no credit): Menendez brothers 2023.png (mugshots);
  LA County Incorporated Areas Beverly Hills highlighted.svg (map);
  180308-N-LI768-2658 (US Navy Mossberg 500 photo).
- CC0 (no credit): Via Rodeo Drive (Beverly Hills), Sept. 2024.jpg;
  Digital8 & Compact Cassette hor.jpg.
