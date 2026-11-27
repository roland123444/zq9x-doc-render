# STYLE GUIDE v2 — Sun Off documentary long (Kaz engines adopted)

Rebuild of "What If the Sun Turned Off for One Day?" (what-if #1). **User order
2026-11-27 ~15:30 PST: "Use get them especially KAZ"** — this build ADOPTS
Kaz's engines directly (not just as reference) and folds in ProvenTube's
supporting rules. v1 (doc-engine `scenes.py`, hard cuts, 10–20 s holds) is
DEAD and must not leak into this build.

## 1. Renderer (adopted, not referenced)

- **Board world:** adapted copy of Kaz's `board_engine.py` in
  `projects/sun-off-doc/` — ONE world surface (5000×4100), camera keyframes,
  pinned cards, tags, strings, circles, stamps, hour/thesis/title cards,
  grain + vignette. Data blocks edited for Sun Off; rendering machinery kept
  as-is. BGR frames, CRF 18 master.
- **Vintage inserts:** adapted copy of Kaz's `vintage_engine.py` — silent-film
  2D inserts. **Must-have, not optional.** Two inserts: OPENING (the sun goes
  out) + TWIST (the dark shape). See §7.
- **Map image:** `make_map.py` (prep step, runs on GitHub) renders the sepia
  world-map PNG from `data/` (doc-engine basemap + sepia grade) for
  `build_bg()`. The doc engine is used ONLY for this prep + the final
  mux/captions — it is NOT the renderer.
- **Render path (GitHub only, never local):** `render-kaz.yml` — prep
  (make_map.py) → board chunks per core (matrix over frame ranges,
  `board_engine.py full START END chunk.mp4`) → concat → vintage inserts
  (`vintage_engine.py full`) → splice inserts into the board master
  (`splice.sh` frame ranges) → mux voice + loudnorm −15 LUFS (+ captions
  burn at join for the FINAL only).
- **Proof first:** frames 0–1800 only (first ~60 s), muxed with the first
  60 s of voice, no captions. The coordinator downloads the proof artifact
  and extracts 6–8 stills for the user to confirm the style. NO full render
  until he confirms.

## 2. The grammar (Kaz board + ProvenTube dossier, fused)

- **One continuous camera over one big world surface.** Pushes, pulls, pans,
  slight tilts; camera keys in pairs (short move key, then a long slow drift
  key), eased, zoom in log space. **NO hard-cut slideshow** — the camera
  glides; prints shrink aside before the next lands. Chapter changes (one
  board world per hour-chapter) are the only breaks.
- **Shallow 3D cards:** rotated ±2–8°, soft drop shadow, cream paper border.
  Cards drop in with a back-out settle (scale 1.12 → 1.0, dy −60 → 0, fade
  0.45 s).
- **One accent red #d0312d (208, 49, 45).** Circles, underlines, strings,
  pins, stamps, key labels — and nothing else.
- **Marks sync to the voiceover:** a circle/underline draws on the spoken
  word in 8–15 frames, with hand-drawn wobble.
- **Two typefaces:** typewriter mono for labels, bold serif for years, names
  and the thesis. Ours: Courier Prime Bold (mono) + SourceSerif4 (serif) —
  the repo equivalents of Kaz's FreeMono/Caladea. Never Bebas/Inter on screen.
- **Texture:** grain, vignette, slight flicker (board: grain σ≈7; vintage
  inserts: σ≈13 — see §7).
- **Archival tactility (ProvenTube):** prints with borders/pins/shadows,
  redaction-tape typewriter labels, red pen, strings, stamps, grain.
- **Living maps:** right-era borders, glowing region highlights, arrows and
  cartoon icons that ACT OUT events. Icons are vehicles/objects ONLY —
  never cartoon people. (Sun Off: sun disc, moon, planes, the dark shape.)
- **Mood:** somber, archival, forensic. 16:9, 1920×1080, 30 fps.

## 3. Palette (Sun Off — the old frost/steel/ember palette is DEAD)

| Name | RGB | Hex | Use |
|---|---|---|---|
| BOARD | (11, 13, 16) | #0B0D10 | near-black board background |
| PAPER | (239, 230, 207) | #EFE6CF | aged-paper cards (cream border #EAE3D2) |
| PAPER_DARK | (216, 201, 163) | #D8C9A3 | aged-paper edges / map land light |
| INK | (26, 23, 18) | #1A1712 | typewriter ink on paper |
| SEPIA_LAND | (138, 111, 77) | #8A6F4D | map land (sepia-tan) |
| MAP_OCEAN | (24, 20, 16) | #181410 | map ocean (deep brown-black) |
| CREAM | (240, 234, 214) | #F0EAD6 | big serif statements |
| TYPE_WHITE | (242, 239, 233) | #F2EFE9 | typewriter labels on black bars |
| GREY | (154, 149, 138) | #9A958A | secondary text only |
| RED | (208, 49, 45) | #D0312D | stamps / string / circles / route / pins ONLY |

NO ember/orange, NO teal-green (Kaz's teal is his WWI palette, not ours),
NO blue ocean, NO bright yellow. Vintage-insert sepia paper (226, 208, 172),
ink (52, 38, 26) — see §7.

## 4. Surfaces — one board world per hour-chapter

| Chapter | Surface | Look (in our palette) |
|---|---|---|
| HOUR 0 — NOON, BUT MIDNIGHT | Map Board | Near-black board, sepia world map, pins + strings (the sunset, the light path) |
| HOUR 1 — THE FIRST HOUR | Paper Press | Cream grid paper, typewriter rules + numbers (desert/coast, traffic, planes, tides) |
| HOUR 6 — THE GRID BREAKS | Scrapbook Dossier | Charcoal board, polaroid photos, masking tape, typewriter (blackout, frost, shops) |
| HOUR 18 — THE LONGEST NIGHT | Chalk Case Board | Dark ink-black top-down board, cream chalk notes, white tape (radio, rumours, cold) |
| HOUR 24 — THE RETURN + THE TWIST | Digital Coda | Black board, counters, the countdown, the return, the network reveal |

Each chapter is ONE continuous board world; the camera glides within it.
The 5 boards live on the same 5000×4100 world surface (separate regions),
or as 5 surfaces if the author finds one surface too crowded — document it.

## 5. Beat recipes (Kaz) — mapped to Sun Off

- **REVEAL_PHOTO** (slide in, back-out settle, slow push) — every photo beat.
- **DOC_FOCUS** (whip to a document, circle the key phrase) — the rules card
  (L7–10), the controller order (L38), the radio message (L88).
- **HOUR_CARD** (Kaz's YEAR_CARD: dim, warm flash, serif hour rolls between
  rules) — HOUR 0 / 1 / 6 / 18 / 24. Big serif "HOUR SIX" + typewriter sub.
- **NAME_TAG** (black-tape mono label types on + red leader line to a pin) —
  every place/person label (LONDON, NEW YORK, TOKYO, DESERT / COAST, etc.).
- **CONNECT** (red string draws A→B) — sunset cities, tides, the shadow path.
- **STAMP** (slams with overshoot, shake, RGB split; ONE or TWO per video —
  use sparingly) — the corrections: "NOT THE SUN" (twist), "NOT THE MOON"
  (L101). Max two stamps in the whole film.
- **HIGHLIGHT_LINE** (red brush swipes words) — the key numbers on paper
  (8:20, 150,000,000 KM, 7.5 MINUTES).
- **THESIS** (mono line, red strike, serif answer, red full stop) — the
  twist (L99–104): mono "THE SUN NEVER WENT OUT." struck through in red,
  serif "SOMETHING PASSED IN FRONT OF IT." + red full stop.
- **NETWORK_REVEAL** (pull out to every item) — the twist: ALL the evidence
  (dark shape, eclipse path, numbers, the "?" card) returns together on one
  board. Tags that faded at t0+7 ALL return here.
- **COUNTER** — the 24-hour countdown (L93–95: 23:55 → 24:00), the power
  numbers (7 / 100, a third, a fifth, 9 / 100).
- **TITLE_GLITCH** (red serif title, glitch slices, fade to black) — end
  title: "WHAT IF THE SUN TURNED OFF FOR ONE DAY?".

## 6. Motion numbers (locked)

- Tags type at **22 chars/s**, fade at **t0+7 s**, ALL return for the network
  reveal (twist). Blinking "_" cursor while typing.
- Print drop: spring {damping 15, stiffness 140, mass .9} (≈0.45 s settle).
- Glide: 0.5–0.9 s, ease-in-out (0.65, 0, 0.35, 1). Camera push 3–7 %/beat.
- Pen ellipse (circle draw): 0.5 s. Strike (red strike-through): 0.3 s.
  String draw: 0.4 s. Stamp: spring {14, 420, .5} + shake 0.45 s.
  Year/hour roll: 0.5–0.8 s.
- Marks draw on the spoken word in **8–15 frames** with hand-drawn wobble.
- Pacing: holds 3–5 s early, faster toward the climax. The camera moves
  between beats; cards stay on the board and the camera returns to them.
- No composition is a standalone slide — everything lives on the board.

## 7. Vintage 2D inserts (silent-film — MUST-HAVE)

Two inserts, both built with the adapted `vintage_engine.py`:

1. **OPENING** (~L5–L6, the sun goes out): schematic street map with the
   sun's path + the event circled → side-view sepia street at noon, light
   fading, figures pointing up → intertitle "THE SUN IS GONE."
2. **TWIST** (~L99–103, the dark shape): schematic map — whole-planet shadow
   vs the narrow real-eclipse path, red dashed route + event circled →
   side-view sky, the dark shape sliding across the sun disc, white flash +
   frame jump → intertitle "IT WAS NEVER THE SUN."

- **Palette:** sepia paper (226, 208, 172), ink (52, 38, 26); red only for
  the route, target circles, the subject label and intertitle accents.
- **Animate on twos** (12 fps steps) with boiling lines (re-jitter outlines
  each step). Full 30 fps ONLY for the impact moment.
- **Film treatment:** sepia grade (red preserved), grain σ≈13, flicker ±7%,
  0–2 vertical scratches, dust specks, gate-weave jitter, heavy vignette.
- **Structure:** iris in → schematic map → iris → side-view flat
  silhouettes (subject steps out, white flash + frame jump on impact,
  smoke) → intertitle card (black, double border, red corner dots, serif
  text) → iris out to the board.
- Keep it non-graphic. Figures are flat silhouettes (never cartoon people
  with faces). The board renders through the insert's time range; the insert
  replaces those frames at splice.

## 8. Photos

- Every photo gets a **sepia grade** (desaturate, warm) — never modern colour.
- **Print treatment (ProvenTube):** thin cream border, tilt ±2–8°, soft drop
  shadow, red pin where pinned; never a flat full-screen photo without the
  print treatment. Photos are cards ON the board, not full-screen slides.
- Photo credit: **NO on-screen credit line.** Full credits live in the
  YouTube description (standing user rule). Do not call any credit helper.
- The 22 photos + match notes + weak spots are in SCENES-LOG.md §4
  (blackout very dark, sunny sky pale grey, empty shop bright, phone map
  camera view, frost car clock 10:05, bedroom no clock at 12). Judge at
  stills; if a photo fails, change the treatment (smaller, darker, tighter
  frame) — do not invent a new photo.

## 9. Paper cut scenes (aged paper, red X)

- Aged-paper card (PAPER bg), INK typewriter text. **The X is RED,
  endpoint-growing lines, NEVER dashes.** X completes on the trigger word;
  correction label in typewriter under the X:
  planes — "PILOTS LAND IN DARKNESS EVERY NIGHT"; plants — "THEY LIVE ON
  STORED FOOD"; earth — "BELOW FREEZING TAKES ABOUT A WEEK"; sun —
  "THE SUN NEVER WENT OUT"; moon — "7.5 MINUTES MAX — A REAL ECLIPSE IS NARROW".
  (Trigger words + frames: SCENES-LOG.md §5, canonical.)
- A cut scene has NO character on screen (standing user rule) — just the
  drawing / card explaining the thing.
- Numbers on paper (8:20, 150,000,000 km, 1 SECOND, thermometers, power
  bars, 24-hour clock): typewriter on paper, numbers assemble/type on at
  their trigger words.

## 10. Quotes (L38 controller order, L88 radio presenter)

- Spoken in am_adam (second voice) in the narration. Visual: a DOC_FOCUS
  evidence card — aged paper, typewriter quote, RED label tag
  ("ORDER — AIR TRAFFIC CONTROL" / "RADIO — 18 HOURS ON AIR"). This is a
  quoted document, not kinetic narration text. No other on-screen words
  repeat the narration.

## 11. FORBIDDEN in this build

- Kinetic word-timed text; progress bar; pill badge; narration band with
  spoken words; hard-cut slideshows; flat full-screen photos without print
  treatment; modern UI / neon / gradients; emojis; stock glitch transitions
  (except the TITLE_GLITCH end title, which is part of the grammar);
  music beds; cartoon people; gore.
- The 4 old globe/map clips; any globe; any blue/teal map; colour photos;
  on-screen photo credits; Bebas/Inter as on-screen text.
- Text below y=860 on maps (captions live there — burned at join, not in scenes).
- No child, no blood, no bodies, no captivity, no sexual content
  (standing respect rules).
- **NOT taken from the plugins:** ElevenLabs (we use Kokoro/Liam); their
  captions ban — our standing rule is burned-in captions on EVERY video and
  it wins; music beds; Kaz's −14 LUFS (ours is −15 LUFS, standing rule).

## 12. Captions, QA and delivery (unchanged)

- Captions are NOT part of the board/vintage engines. The existing
  `sun-off-captions.ass` (846 events, Noto Sans Bold 56, MarginV 260) is
  burned at join time from the CRF-18 joined master, explicit
  `-map 0:v:0 -map 1:a:0`, CRF-30, AAC 192k.
- **Contact-sheet QA (ProvenTube):** one still per beat, tiled into a
  contact sheet; fix layout / colour / camera BEFORE the full render.
  For the proof, the 6–8 extracted frames ARE the contact sheet.
- The 40-beat spine (SCENES-LOG.md §3), the 12 paper-cut moments (§5) and
  the stills check-frame list (§10) are the CONTENT spine — the board
  author maps each beat to a board position + camera key + card/tag/string.
- The 8-part plan is a TIMING/organisation aid only (word timings are
  per-part); the render is ONE board master + inserts, not 8 parts.
