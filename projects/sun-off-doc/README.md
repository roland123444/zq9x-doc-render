# Sun Off — Kaz-engine rebuild (board world + vintage inserts)

Rebuild of "What If the Sun Turned Off for One Day?" (what-if #1) using
KAZ's engines directly (user order, 2026-11-27: "Use get them especially KAZ").
Style rules: `../sun-off/STYLE-GUIDE.md` (v2 — Kaz board grammar +
ProvenTube supporting rules; also committed at `projects/sun-off/STYLE-GUIDE.md`).

## Layout

- `board_engine.py` — ADAPTED copy of Kaz's evidence-board renderer (one
  world surface, camera keyframes, pinned cards, tags, strings, circles,
  stamps, hour/thesis/title cards, grain + vignette). Data blocks edited
  for Sun Off; rendering machinery kept as-is. Renders BGR frames, CRF 18.
- `vintage_engine.py` — ADAPTED copy of Kaz's silent-film 2D insert
  renderer (sepia street, car + figures, intertitle, boiling lines on
  twos, grain/scratches/flicker/gate weave, iris wipes). Two inserts:
  OPENING (the sun goes out) + TWIST (the dark shape). Must-have.
- `make_map.py` — prep script: renders the sepia world-map PNG from
  `data/` (doc-engine basemap + sepia grade) for `board_engine.build_bg()`.
  Runs on GitHub as a workflow step (never locally).
- `assets/` → symlink to `../sun-off/assets` (22 Commons photos + credits.json).
- `data/` → symlink to `../sun-off/data` (geo for make_map.py).
- `voice/` — `voice.wav` (symlink, reused narration, never re-recorded) +
  `words.json` (film-wide word timings, for syncing marks to the voiceover).
- `project.json` — film metadata only (Kaz engines hardcode W/H/FPS/DUR).

## NOT used by this build

- The doc-engine `scenes.py` approach (superseded by the Kaz board world).
- The 4 old globe/map clips in `../sun-off/remotion/public/maps/`.
- The old Remotion build (`../sun-off/remotion/`) — reference only.
- Kaz's `sound_bed.py` (music beds are banned) and ElevenLabs (we use
  Kokoro/Liam). ProvenTube's captions ban is REJECTED — our standing rule
  is burned-in captions on EVERY video.
- `join-doc.yml` is Alexandria-specific; a `join-sun-off-doc.yml` is written
  after the proof passes. Captions: reuse `../sun-off/sun-off-captions.ass`.

## Render path (GitHub only, never local)

`render-kaz.yml`: prep (make_map.py) → board chunks per core (matrix over
frame ranges, `board_engine.py full START END chunk.mp4`) → concat →
vintage inserts (`vintage_engine.py full`) → splice inserts into the board
master (`splice.sh` frame ranges) → mux voice + loudnorm −15 LUFS (+
captions burn at join for the FINAL only). Proof: frames 0–1800 only
(first ~60 s), muxed with the first 60 s of voice, no captions.
The user confirms the style from frames of OUR proof build (6–8 stills
extracted from the proof artifact) before any full render.
