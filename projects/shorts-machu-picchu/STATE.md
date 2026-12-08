# STATE — machu-picchu-s1 (Machu Picchu short, #50 of 51 — the FINAL short)

Status as of 2026-12-07 ~16:20 PST. PREP ONLY (script + narration) by the
prep agent. No build, render, push of build code, or dispatch done.
Format approved by the user 2026-12-06 ~01:39 PST (Lincoln pilot);
rollout order: Lincoln first, Jack Ma second, then the rest in TITLES.md
order — Machu Picchu is #50 ("Machu Picchu", TITLES.md #50), the final
short of the 51-short run (Lincoln pilot + 50).

## What exists (prep materials, verified on disk 2026-12-07 ~16:20 PST)
- Brief: task from the doc-shorts coordinator (Machu Picchu #50, script +
  narration only). NO Machu Picchu long exists — research was fresh (see
  BEAT-NOTES.md for per-line sources).
- `script.txt` (1,010 B) — 9 lines, **184 words** (verified by count:
  `wc -w` = 184; words.json = 184 entries, exact token match).
- `BEAT-NOTES.md` (10,271 B) — hook beat, per-line fact citations,
  years + times, photo plan with Commons verification notes, disputed-
  claim attributions, tags/stamps plan, year-card times, safety flags.
- `voice/voice.wav` — **53.035s**, pcm_s16le, 24,000 Hz, mono,
  2,545,730 bytes (verified with ffprobe). md5
  5826ffb019ad98587b37fd966339a6ba.
- `voice/words.json` — **184 word entries** (matches the script word
  count exactly, verified token-by-token). md5
  1e9b317cfb8cbbf08c2cbbbd3e3779be.
- `voice/line_spans.json` — 9 lines: L1 0.00–2.46, L2 2.89–9.57,
  L3 10.08–15.72, L4 16.09–21.30, L5 21.79–27.76, L6 28.23–34.54,
  L7 34.89–39.71, L8 40.26–47.30, L9 47.73–53.03.
- `voice/spoken.json` — pronunciation overrides (all verified against
  the CMU dict via the aligner): "Pachacuti" → "pah cha coo tee",
  "Intihuatana" → "in tee wah ta nah", "Quechua" → "ketch wah",
  "UNESCO" → "you nes koh", "Machu" → "mah choo", "eighty-three" →
  "eighty three". md5 86586974f20332845fec1f11d52ffcfd.
- `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` —
  prep intermediates (same as Lincoln/Theranos pattern).
- Film duration: voice 53.04s + ~2.0s tail ≈ **55.0s** (in the 45–59s band).
- Clean check: peak **0.875** (−1.2 dB max_volume), mean volume
  **−22.3 dB**, RMS 0.0769, **0 clipped** samples (gen clean check +
  independent ffmpeg volumedetect — consistent).
- Punctuation gaps verified: NO violations (comma boundaries ≥0.15s,
  line-end gaps 0.43–0.55s). Zero gaps between ordinary words: 158/183
  — same as the Lincoln pilot's 145/179 and Graff's 155/186; normal
  for continuous Kokoro speech.
- Years spoken (4 distinct): 1450 (~7.98s), 1911 (~29.41s),
  1983 (~41.14s), 2007 (~44.85s). "Five centuries" (L1, L9) is not
  a year — NO year card for it.
- Hook: "A stone city waited five centuries in the clouds." lands in
  full inside the first 3 seconds: "clouds" ends **2.46s**.
  L1 spans 0.0–2.46s.

## Generation notes (one re-take for the hook)
1. Take A (185 words): L1 was "High in Peru's clouds, a stone city
   waited five centuries." Voice 53.6s, but "centuries" ended 3.23s —
   0.23s past the 3s hook limit. Rejected; script trimmed.
2. Take B (184 words, FINAL): L1 "A stone city waited five centuries
   in the clouds." Voice 53.0s, "clouds" ends 2.46s. PASS.
- Align failure on take A (before the hook re-take): align_wbeam.py
  exited 1 with UNKNOWN WORDS ['machu', 'eighty-three', 'tah',
  'chah'] — the PocketSphinx CMU dict lacks 'machu' and hyphenated
  'eighty-three', and my first respellings 'tah'/'chah' are not in
  the dict either. Fixed in spoken.json ('tah'→'ta', 'chah'→'cha',
  'Machu'→'mah choo', 'eighty-three'→'eighty three'); _take1.wav
  deleted so the take re-synthesised with the corrected spoken text.
  Take B aligned first time.

## Backup (repo, the Nero way)
- Prep files pushed via GitHub REST API (`gh api`: blobs → tree with
  base_tree → commit → ref) to `projects/shorts-machu-picchu/` in
  roland123444/zq9x-doc-render.
  Commit b4c6fd316422a40f473b32c5787f697c2c7650de (parent
  7e709a8b52ebbf0294c46a4b75619761005e176b), 2026-12-07 ~16:22 PST.
  Blob SHAs (each verified against local hash-object before the push;
  voice round-tripped back from the repo, md5 matched):
  script.txt e1a7beea618df7975aba945a493de4e488485289;
  voice/voice.wav fee7dec0b09fc7de23054c2da8dffa47e6f2cccf;
  voice/words.json dfa68668cecffb20cd89d5943ee6a88f7d567b0f;
  voice/line_spans.json d41d4ebf1e262367a6e9f305090caa21b48d8136;
  voice/spoken.json 0ed431abb99047215412779934f1e21a81c1d500;
  BEAT-NOTES.md 6e1098db1b87354dd37039e18e4213898790d397;
  STATE.md 8c3e12d4afcb73941b57230e249e1db625608e09 (this file's
  pre-update version; this updated STATE.md is pushed as a follow-up
  commit, see below).
  NOTE: the first ref update failed with "Update is not a fast
  forward" — another agent pushed to main between the HEAD read and
  the update. Retried from the fresh HEAD; no files were lost.
- Workspace copy: FAILED — `mkdir
  ~/workspace/long-form-videos/doc-shorts/machu-picchu-s1/` returned
  "Disk quota exceeded" (EDQUOT), 2026-12-07 ~16:21 PST. NOTHING
  landed in ~/workspace. The prep exists ONLY in /tmp/prep-machu
  (non-durable) and in the repo at projects/shorts-machu-picchu/
  (durable). Do NOT delete /tmp/prep-machu until the build agent has
  pulled the prep from the repo.

## Open items / flags for the build agent + coordinator
1. NO Machu Picchu long exists. The short's CTA ("the full story is
   waiting in the long") points at a long that has not been made.
   Coordinator must confirm which long it links to before posting.
2. Photo licences: NO Machu Picchu long assets exist. The build must
   research photos fresh from Wikimedia Commons per BEAT-NOTES.md.
   Bingham's 1911 photo must be a real PD-verified photograph, not a
   re-enactment still. No free footage was verified in this prep —
   photos + maps only unless research finds a verified free clip.
3. NO KILLED stamps (nobody was killed in this story). Year cards:
   1450, 1911, 1983, 2007 at the times above.
4. Do NOT repeat Bingham's "discovery" framing or his Vilcabamba
   claim as fact — L7 corrects it on screen.
