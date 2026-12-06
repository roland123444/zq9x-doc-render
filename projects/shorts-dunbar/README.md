# Dunbar — SHORT (vertical 9:16, #22 in the doc-shorts run)

1080x1920, 30 fps, film 58.6 s = 1,758 frames (voice 56.59 s + ~2.0 s tail).
Kokoro `am_liam` narration, reused — never regenerate. Kaz evidence-board
style, vertical fork of the Lincoln short engine (via Robert Downey Jr.).
NO long exists for this topic — every claim researched fresh from Wikipedia
"Dunbar Armored robbery" (citing LA Times); see
`~/workspace/long-form-videos/doc-shorts/dunbar-s1/BEAT-NOTES.md`.
NO free portrait of Allen Pace exists — do NOT use a fake photo of him;
his tag anchors the vault card. "Largest cash robbery" is past-tense only
("was the largest" at the time — surpassed by the 2024 Easter Sunday heist).
Nobody was killed or injured (no shots fired), so there is NO KILLED stamp;
the short's one stamp is a red CAUGHT on the courthouse (sentencing, L8).

## Files

- `board_engine.py` — the board engine (topic data filled from
  `~/workspace/long-form-videos/doc-shorts/dunbar-s1/BEAT-NOTES.md`).
  `python board_engine.py full START END out.mp4` renders CRF-18 silent.
  Punch-ins put the photo centre at screen y=500; CTA title SERIF 100,
  SUB1 wrapped in two lines. Deliberate choices: the skyline punch lands
  at 3.62 ("stop" — uhaul/mateo are not on the board yet, so no caption
  band is blocked); "Los Angeles" is a Row A cluster at 9.01 (z 0.43 fits
  both columns fully in frame); the L9 cluster comes straight from the
  prison hold (51.7) with NO cash_straps revisit punch — a punch→cluster
  transition mid-caption shares no free caption band, so the cluster
  arrives during the L9 glide instead. Cash_straps is still punched once
  (43.56) and is visible in the cluster for the "five"/"missing" checks.
- `make_captions.py` — Noto Sans Bold 100, MarginV 460, chunks ≤3 words,
  split when rendered width at 100px would exceed 940px. Reads
  `caption_slots.json` + `slots.json` when present (written by the audit).
  Output: `dunbar-short-captions.ass` (76 events, max width 932px).
- `make_sfx_bed.py` — typewriter clicks (22 chars/s per tag), 1 thud
  (CAUGHT slam), 14 rope-draw scratches. Output:
  `voice/sfx_bed.wav` (58.60 s, 165 clicks) + `voice/sfx_cues.json`.
- `audit_shorts_dunbar.py` — gate (a)-(t), 0 failures / 0 warnings
  before any render. Year cards use (word, occurrence) pairs —
  "nineteen" occurrence 0 = 1997, "two" occurrence 1 = 2001 (the other
  "nineteen" = nineteen million, the other "two" = two years later, NO
  card). CTA width gate (s): every CTA line <=1000px with >=40px
  margins. Tag containment in (t).

## Workflows (in `../../.github/workflows/`)

- `render-kaz-shorts-dunbar.yml` — proof: FULL film 0–1758 in one
  dispatch, voice mux loudnorm −15 (no adelay), CRF-30, artifact
  `shorts-dunbar-proof`.
- `render-kaz-shorts-dunbar-full.yml` — full render, 3-chunk matrix
  [0,1,2], 586 frames each (0–586, 586–1172, 1172–1758), artifacts
  `shorts-dunbar-part-*`.
- `join-kaz-shorts-dunbar.yml` — concat `-an`, verify 1,758 frames,
  mux voice + SFX bed via amix (duration=longest) then loudnorm −15, burn
  `dunbar-short-captions.ass`, CRF-30, explicit
  `-map 0:v:0 -map "[aout]"`. Artifacts: `shorts-dunbar-final` +
  `shorts-dunbar-master`.

## Delivery

`~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/dunbar-short.mp4`
PROOF-REPORT.md lives in `~/workspace/long-form-videos/doc-shorts/dunbar-s1/`.
