# PROOF REPORT — Machu Picchu short (#50 of 51 — THE FINAL SHORT)

Build: 2026-12-07. Film 1080x1920, 30 fps, 55.0 s = 1,650 frames.
Voice: repo prep, reused — never regenerated (voice.wav 53.035 s,
pcm_s16le 24 kHz mono, 2,545,730 B, md5 5826ffb019ad98587b37fd966339a6ba;
words.json md5 1e9b317cfb8cbbf08c2cbbbd3e3779be; spoken.json md5
86586974f20332845fec1f11d52ffcfd).

## Audit (gates a–t)

- Run 2: **0 failures, 0 warnings** (run 1: 26 failures, all fixed — see
  README.md for the fix list).
- 17 cards (12 photos, 5 papers), 15 tags, 16 ropes, 8 ovals, 2 stamps
  (NOT DISCOVERED @35.29, WORLD HERITAGE @41.32). No KILLED stamps.
- 4 year cards: 1450 @7.58, 1911 @29.03, 1983 @40.71, 2007 @44.5.
- 71 caption events, max rendered width 923 px (limit 940), 0 out of
  0.1–2.5 s range, 0 internal gaps > 0.4 s. Slots: 67× S1, 1× S6, 1× S3,
  1× S14, 1× S18.
- SFX bed: 274 clicks (15 tags), 2 thuds, 16 rope scratches, 55.00 s.
- CTA text measured in pixels: title "MACHU PICCHU" 837px (margins
  122px), sub1 863px (108px), sub2 839px (120px) — all ≤1000px, ≥40px
  margins (gate s). CTA spoken "full" at 51.32, inside the last 4 s.
- Hook: "clouds" ends 2.46 s, inside the first 3 s (gate r).

## Photos (all licence-verified per file, Wikimedia Commons)

- citadel — DD 47, CC BY-SA 4.0 (Diego Delso) — hub, hook
- wall_closeup — Perfectwall.jpg, CC BY-SA 2.5 (Rubyk)
- terraces — DD 44, CC BY-SA 4.0 (Diego Delso)
- intihuatana — Intihuatana in Machu Picchu.jpg, CC BY-SA 4.0 (Alesegura)
- temple_sun — Machu Picchu 37 - Temple of the Sun.jpg, CC BY 2.0 (Apollo)
- valley — DD 34 (Valle del Alto Urubamba), CC BY-SA 4.0 (Diego Delso)
- bingham — Portrait of Hiram Bingham III.jpg, Public domain
- photo1911 — The three-windowed temple facing the plaza in Machu Picchu
  1911.jpg, Public domain (real 1911 expedition photograph)
- heritage — DD 60, CC BY-SA 4.0 (Diego Delso)
- tourists — Tourists at Inti Punku.jpg, CC0 (Mx. Granger)
- sunrise — Peru Machu Picchu Sunrise.jpg, Public domain (Allard Schmidt)
- sun_gate — Intipunku (Sun Gate).jpg, CC BY-SA 4.0 (Steve FUNG)
- Full per-file credits: `assets/CREDITS.json`. Description credits CC
  photos only (PD/CC0 get no credit).

## Proof render (GitHub)

- Proof workflow: `render-kaz-shorts-machu-picchu.yml`, full film 0–1650.
- (to be filled after the proof run: run id, artifact, frame checks)

## Final render (GitHub)

- (to be filled after the full + join runs: run ids, artifact, md5, size,
  frames, duration, audio volumedetect, caption/CTA pixel checks)
