# STATE — hatshepsut-s1 (Hatshepsut short #44) — PREP DONE, build not started

Status as of 2026-12-07 ~22:05 PST. Prep agent (script + narration only).
No build work started: no engine fork, no card/tag/camera plan, no captions,
no SFX, no audit, no workflows, no renders, nothing downloaded.

## Disk-quota situation (read first)
Writes under /home have failed with "Disk quota exceeded" continuously
since ~23:47 UTC Dec 6, despite df showing 48G free — even mkdir and
0-byte writes fail. The prep dir
`~/workspace/long-form-videos/doc-shorts/hatshepsut-s1/` COULD NOT be
created on disk. All prep files below live in the staging dir
`/tmp/hatshepsut-s1/` (NOT durable — VM restarts wipe /tmp) AND in the
repo backup (see below). If /home writes recover, copy the whole staging
dir to `~/workspace/long-form-videos/doc-shorts/hatshepsut-s1/` and
re-verify md5s. Delete NOTHING to free space.

## What exists (prep materials)
- Source: NO long exists for this topic yet — all claims researched fresh
  for this short (Britannica-adjacent: Wikipedia, World History
  Encyclopedia, HistoryThinking, Skeptical Inquirer, Storiascopio) and
  cited per line in BEAT-NOTES.md. Nothing taken from
  `~/workspace/long-form-videos/mixed-50/SLATE.md`.
- Project staging dir: `/tmp/hatshepsut-s1/`
  - `script.txt` (1,022 bytes) — 9 lines, **181 words** (verified by count).
  - `BEAT-NOTES.md` (8,648 bytes) — hook, per-line fact citations with
    sources, years, people/places + photo suggestions, stamp moments,
    disputed claims (erasure attribution) with attribution.
  - `voice/voice.wav` — **52.700s**, pcm_s16le, 24,000 Hz, mono,
    2,529,628 bytes, md5 `026df8506f509a70e66dd935841265dc`
    (verified with ffprobe). DO NOT regenerate — reuse it.
  - `voice/words.json` — **181 word entries** (matches script word count
    exactly; token list verified identical to script).
  - `voice/line_spans.json` — 9 lines: L1 0.00–2.93, L2 3.31–7.43,
    L3 7.96–15.39, L4 15.73–20.41, L5 20.88–26.69, L6 27.15–34.20,
    L7 34.58–42.59, L8 43.03–47.36, L9 47.73–52.70.
  - `voice/spoken.json` — pronunciation overrides (every fragment
    verified against the PocketSphinx CMU dict before generation;
    0 unknown words): Hatshepsut "hat shep soot", Thutmose "tut mose",
    Deir "dare", el-Bahari "el bah har ee", pharaoh's "fair oh s",
    plus hyphenated numbers seventy-nine / fifty-eight / twenty-two /
    thirty-one split. Script spells "chiseled" (American, in dict;
    "chiselled" is NOT in the CMU dict — do not respell it).
  - `voice/script.txt` — copy of script.txt (written by gen_short.py).
  - `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` —
    prep intermediates (same audio as voice.wav before pause splices).
- Voice numbers (from gen_short.py run): 181 words, 52.7s, 206.1 w/min,
  peak 0.788, RMS 0.0773, **0 clipped**. Pause inserts: 17 (commas
  ~0.15s, periods ~0.35s, max gap 0.53s). volumedetect mean −22.2 dB /
  max −2.1 dB. Hook check: "erase" (L1 word 4) ends at **0.88s** —
  inside the first 3 seconds.
- Film duration: voice 52.7s + ~2.0s tail ≈ **54.7s** → expect ~1,641
  frames at 30fps. Inside the 45–59s window with ~4s of margin.
- Years spoken: TWO distinct years — 1479 BC (L3, ~11.2s), 1458 BC
  (L7, ~35.2s). Both get big bold YEAR CARDS. Durations ("seven years",
  "twenty-two years", "ninth year") are NOT year cards.

## Repo backup (voice + script + notes — the durable copy)
Pushed via `gh api` REST (blob-less: blob → tree → commit → ref) to
**roland123444/zq9x-doc-render**, path `projects/shorts-hatshepsut/`:
script.txt, BEAT-NOTES.md, STATE.md, voice/voice.wav, voice/words.json,
voice/line_spans.json, voice/spoken.json, voice/script.txt.
Commit **`3f95976ff4bd0e6128f6764fb064fd7976aa7500`** on main (parent
`c994f6eec9708845e1849227d102bdf4205db96d`), verified by reading the
commit tree back — all 8 paths present with matching blob SHAs:
- script.txt / voice/script.txt — blob `fbde38e5e26f5bf7fdb868303f0cfed4867e13f3`
- BEAT-NOTES.md — blob `97b29b3f0b78268a6ec568342bea0a11f768559d`
- STATE.md — blob `313526f8a00e031d440a72bcfa68497861d9a528` (this file's
  pre-push version; this STATE.md was then updated with the commit SHAs
  and re-pushed as commit `34ad63d3cce762d537938954a551ae7f12674d55`,
  STATE.md blob `38fb7a65a40becfd72141a15a093798a49c53692`)
- voice/voice.wav — blob `bc6b6d764f31ffe11cc3c80e06390ddd9946f63e`
- voice/words.json — blob `9f2af28b58a08573d31b4f003bdb4481c70b10e6`
- voice/line_spans.json — blob `1d462cb8695ea8560c579f2ff9513f119a4b207a`
- voice/spoken.json — blob `d680dedf2035f32d1ad24bba55d483eca35a5256`
URL: https://github.com/roland123444/zq9x-doc-render/commit/3f95976ff4bd0e6128f6764fb064fd7976aa7500

## What is NOT done (build checklist, for the build agent)
1. Read `BEAT-NOTES.md` fully (script, photo suggestions, board layout,
   tags, stamps, year cards, end card) + the pilot briefs for the vertical
   format. NOTE: there is no long assets/ — gather public-domain / CC
   images from Wikimedia Commons per the suggestions in BEAT-NOTES.md and
   verify each licence before use. NEVER generate a fake photograph of a
   real person. NO portrait of Hatshepsut exists — statues only, tagged
   as statues; her statues show male pharaonic regalia (false beard).
2. Create scaffold by copying the vertical engine fork — reuse the template
   in `~/workspace/long-form-videos/alexandria/gh-repo/projects/shorts-lincoln/board_engine.py`
   (topic-agnostic fork of the Ripper vertical engine) or the Ripper
   scaffold — do NOT redo the parameterization from scratch. Swap in the
   Hatshepsut data (cards/tags/camera/assets/script). Copy the prepped voice
   files into the scaffold `voice/` (voice.wav, words.json,
   line_spans.json, spoken.json). If /home is still quota-blocked, fetch
   the voice from the repo backup at `projects/shorts-hatshepsut/voice/`
   (blob SHAs above) instead of the staging dir.
3. Adapt `make_captions.py` (Noto Sans Bold 100, MarginV 460, ≤3 words,
   split >940px), `make_sfx_bed.py` (clicks/thuds/draws), and the audit
   script from the Lincoln scaffold templates — same gates + hook in 3s +
   CTA. Audit → **0 failures** before any render.
4. Write the three workflows named shorts-hatshepsut:
   `render-kaz-shorts-hatshepsut.yml` (proof = full film in one dispatch),
   `render-kaz-shorts-hatshepsut-full.yml` (2–3 chunk matrix),
   `join-kaz-shorts-hatshepsut.yml` (concat `-an`, mux voice + SFX bed
   loudnorm −15, burn captions, CRF-30). Copy/adapt from the Lincoln
   workflows.
5. Push via the plumbing pattern
   (`~/workspace/long-form-videos/hiroshima/push_ass.py`; NEVER `git status` /
   `git diff --cached`; NEVER commit unrelated deleted workflows).
6. GitHub proof of the full film verified in pixels; fix in code, re-prove,
   until 0 failures.
7. Full render (2–3 chunks) → join → verify frame count EXACT, duration
   45–59s, 1080x1920, 30fps, audio volumedetect mean ≈ −15.9/max real,
   SFX clicks measured in delivered audio.
8. Deliver to
   `~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/hatshepsut-short.mp4`;
   re-check size + md5 60s after copying.
9. Write PROOF-REPORT.md here
   (`~/workspace/long-form-videos/doc-shorts/hatshepsut-s1/`) and report to
   the coordinator (file + size + md5 + frames + duration + audio numbers +
   proof summary + blemish named). Then STOP.

## Standing constraints (unchanged)
GitHub-only renders; one-at-a-time downloads with sha256; `-an` join +
explicit `-map 0:v:0 -map 1:a:0` mux; verify by frame count + audio
measurement; standing autopilot clearance (2026-11-29) covers the work.
