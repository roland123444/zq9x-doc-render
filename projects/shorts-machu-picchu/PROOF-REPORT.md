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

## Proof render (GitHub) — PASS

- Proof workflow: `render-kaz-shorts-machu-picchu.yml`, full film 0–1650.
- Run 47984894877, success. Artifact `shorts-machu-picchu-proof`
  (6,295,569 B): proof_v01.mp4, 1,650 frames, 1080x1920, 30 fps, 55.0 s,
  audio mean −16.0 dB / max −1.1 dB.
- Frames checked in pixels: hook @1.0 (citadel + red oval + tag typing
  "A STONE CITY IN THE CL_"); year cards 1450 @7.8, 1911 @29.2,
  1983 @41.0/@42.0 (WORLD HERITAGE stamp fully in frame at its hold,
  overlapping the 1983 card, both readable); red annotation @47.5
  (WORLD HERITAGE stamp + oval + rope); CTA @51.5/53.5/54.5 (title +
  both subs fully readable end to end); tag "WALK ITS TERRACES" fully
  in frame and clear of papers at pull-back @53.5; full board @54.5
  (all 12 photos + 5 papers + ropes). Camera visibly moving throughout
  (zoom progression 51.5 → 53.5 → 54.5). No captions in the proof
  (burned at join only) — verified on the final below.

## Final render (GitHub) — CLEAN

- Full render: `render-kaz-shorts-machu-picchu-full.yml`, run
  47986303412, success (3 chunks x 550 frames).
- Join: `join-kaz-shorts-machu-picchu.yml`, run 47986990399, success.
  Artifacts: `shorts-machu-picchu-final` (6,364,763 B) +
  `shorts-machu-picchu-master` (548,471,715 B, CRF-18, no captions).
- Final file: machu-picchu-short.mp4, 6,420,596 bytes,
  md5 5e8276e599fcee808ae5b3e52a9a61b9, 1,650 frames, 1080x1920,
  30 fps, 55.000 s. Audio by measurement: mean −16.5 dB, max −1.2 dB
  (voice + SFX bed, loudnorm −15 target — real audio, not silence).
  Size < 100 MB.
- Captions checked in pixels on the final: @1.0 "waited five", @12.5
  "the walls fit", @30.0 "Bingham followed", @48.0 "Today only a",
  @51.5 "full story is" — all big white bold, fully readable,
  bottom-centre, no collisions with tags/papers/CTA text.
- CTA on the final: title "MACHU PICCHU" + sub1 "ROYAL ESTATE · 1450 ·
  WORLD HERITAGE" + sub2 "WATCH THE FULL STORY ON THE CHANNEL" fully
  readable end to end at 51.5 and through the pull-back at 53.5;
  tag "WALK ITS TERRACES" fully in frame at pull-back, clear of papers.
- Known minor items (not defects): at cluster framings some paper cards
  sit partly off-frame at the edges (audit gates photos only); the
  WORLD HERITAGE stamp is clipped at the right edge in mid-glide frames
  (fully in frame at its hold @42.0); the P5 paper is partly off-frame
  left at 47.5 (mid-glide).

## Build / push record

- Branch `shorts-machu-picchu` @ fc7ac9c65fdc0da6eafc6157d6323e33a87cf69e
  (30 build files merged over the 3 prep files; both API trees verified
  byte-identical against local plumbing trees). Main
  @ 384bfb40a9b7c0fc2db403fb7ee2031455f66066 (workflows registered).
- Push notes: the blob-less clone's `mktree` needs `--missing`
  (existing blobs absent); `ls-tree` needs a trailing slash to list a
  tree's contents; the API tree call MERGES over an existing dir, so the
  local verification tree must merge too (prep files survive).
- NOTE: the short's CTA points at a long that has NOT been made — the
  coordinator must confirm which long it links to before posting.
