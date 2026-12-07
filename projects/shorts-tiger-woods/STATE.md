# STATE — tiger-woods-s1 (Tiger Woods short, #42) — PREP DONE, awaiting build

Status as of 2026-12-07 ~13:52 PST. PREP ONLY (research + script +
narration) by the prep agent. No build, render, or dispatch done. Format
approved by the user 2026-12-06 ~01:39 PST (Lincoln pilot); rollout order:
Lincoln first, Jack Ma second, then the rest in TITLES.md order — Tiger
Woods is #42.

## Disk quota note — READ FIRST (build agent + parent)
All prep files were staged in /tmp/tiger-woods-s1/ because /home writes
fail with "Disk quota exceeded" (EDQUOT) continuously since ~23:47 UTC
Dec 6, despite df showing 48G free — even 1 KB writes to /home fail at
the time of writing. /tmp is NOT durable (VM restarts wipe it). The
voice + all prep files are therefore ALSO backed up in the repo
roland123444/zq9x-doc-render under projects/shorts-tiger-woods/ (see
"Repo backup" below). If the /home copies below are missing, pull the
repo copies — they are the verified originals. DO NOT delete anything to
free space.

## What exists (prep materials, verified)
Staged under /tmp/tiger-woods-s1/ (see quota note) and backed up in the
repo (projects/shorts-tiger-woods/):
- `script.txt` (1,055 bytes) — 9 lines, **177 words** (verified by count).
- `BEAT-NOTES.md` (10,217 bytes) — hook beat, per-line fact citations
  (Wikipedia: Tiger Woods bio, 1997 Masters Tournament), years + times,
  photo plan (TEN Commons files licence-verified via the API in prep:
  TigerWoods1997.jpg PD; two 2015 Masters shots CC BY 2.0 Ryan
  Schreiber; AGNC-11.jpg CC BY-SA 3.0 Florian Fritsch; Augusta aerial PD;
  Tiger Woods 2018.jpg CC BY-SA 2.0 Keith Allison; 2019 BMW chipping
  CC BY-SA 4.0; Tiger Woods Golfing (2022).jpg CC BY-SA 4.0 Jerry
  Steinfield; Palos Verdes Peninsula CC BY-SA 2.0), tags/stamps/rope plan,
  free-footage note (none planned), safety flags.
- `voice/voice.wav` — **56.73s**, pcm_s16le, 24,000 Hz, mono,
  2,722,864 bytes, md5 fcee4e3fe8bd1a08b75bb8397e2b50a1 (verified with
  ffprobe). DO NOT regenerate — reuse it.
- `voice/words.json` — **177 word entries**, all matching the script words
  exactly (verified word-for-word, zero mismatches), md5
  566224f0aac427a2a8abbca96e0bc022.
- `voice/line_spans.json` — 9 lines: L1 0.00–7.40, L2 7.85–13.74,
  L3 14.21–19.82, L4 20.19–26.04, L5 26.52–31.47, L6 31.97–36.80,
  L7 37.17–43.27, L8 43.73–50.11, L9 50.55–56.72, md5
  bd8cd9ddf0a73a11e0825a52615959de.
- `voice/spoken.json` — pronunciation overrides: hyphenated numbers split
  ("twenty-one" → "twenty one", "ninety-seven" → "ninety seven",
  "ninety-six" → "ninety six" incl. the sentence-final "ninety-six."
  form, "eighty-two" → "eighty two"). Every expanded fragment was
  verified against the PocketSphinx CMU dict before generation
  (0 unknown words after overrides).
- `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` — prep
  intermediates (54.1s raw take).
- Narration pipeline: /tmp/gen_tw.py (copy of
  ~/workspace/long-form-videos/doc-shorts/gen_short.py with BASE pointed
  at /tmp staging because /home writes fail; aligner
  ~/workspace/long-form-videos/brinks-mat/align_wbeam.py, wbeam=1e-40 —
  aligned first try, no override needed).
- Film duration: voice 56.73s + ~2.0s tail ≈ **58.7s** (in the 45–59s
  band, ~0.3s of margin).
- Clean check: peak **0.771** (max −2.3 dB), RMS **0.0762**
  (mean −22.4 dB), **0 clipped** samples.
- Years spoken (8 distinct): 1997 (~4.98s), 1996 (~12.73s),
  2008 (~18.73s), 2001 (~20.29s), 2009 (~26.83s), 2017 (~34.41s),
  2019 (~37.66s), 2021 (~44.49s). NOTE: spoken order is NOT
  chronological (1997 in L1 comes before 1996 in L2) — year cards land
  at spoken times.
- Hook: "twelve" (L1 word 7) lands at **1.41–1.73s** — inside the first
  3 seconds; the full hook phrase "Tiger Woods won the Masters by twelve
  shots" runs 0.00–2.11s.
- Punctuation gaps verified: comma gaps min **0.17s** (21 commas, all
  ≥0.17s), period gaps **0.37–0.50s** (8 line-final periods, from line
  spans). Zero gaps between ordinary words: 146/176 — same pattern as
  the Lincoln pilot and other shorts; normal for continuous Kokoro
  speech.

## Trim history (why 177 words)
- First take (180 words): voice 57.0s, film estimate 59.0s — inside the
  band but with ZERO margin. Per PILOT-BRIEF ("if the measured voice
  runs over 57s, trim wording and re-generate — never slow the audio"),
  3 words were cut (L1 "and golf was never the same again" → "and golf
  changed forever") and the voice was re-generated from scratch (old take
  deleted first so the generator could not reuse it). Second take: 54.1s
  raw → 56.7s final, film 58.7s. No audio was slowed. No facts were lost
  in the trim.

## Repo backup (voice + prep files, pushed via gh api REST)
- Repo: roland123444/zq9x-doc-render, path projects/shorts-tiger-woods/
  (voice/voice.wav, voice/words.json, voice/line_spans.json,
  voice/spoken.json, script.txt, BEAT-NOTES.md, STATE.md).
- Push method (Nero pattern): blob-less, `gh api` REST only — create blob
  → tree with base_tree → commit → ref. NEVER a full `git clone`,
  NEVER plain `git push` from a blob-less clone.
- Blob SHA verified against local `git hash-object` for every file
  (voice.wav blob sha: c8dc340f37eaffa357ae923c9b9f5d5cfea16e36).
- Commit: 808ecc7f22f12b34b2f14816931384234c55c97e. Base HEAD at push time: 2a2aaf6465649870217f760d9f0c9e0c86a35d80.

## What is NOT done (build checklist, for the build agent)
1. Read `BEAT-NOTES.md` fully. NOTE: there is no long for this topic and
   NO pre-verified asset folder — TEN Commons files are licence-verified
   in BEAT-NOTES.md (reuse them); a Cypress map + two newspaper-style
   document cards (L5 2009, L8 Feb 23 2021) still need sourcing/making.
   Never a film/TV still, never a fake photo of a real person, never a
   photo standing in for the wrong year/place (2015 Masters photos are
   2015 — never tag them 1997/2001/2008).
2. Create scaffold by copying the vertical engine fork — reuse the template
   in `~/workspace/long-form-videos/alexandria/gh-repo/projects/shorts-lincoln/board_engine.py`
   (topic-agnostic fork of the Ripper vertical engine) or the Ripper
   scaffold — do NOT redo the parameterization from scratch. Swap in the
   Tiger Woods data (cards/tags/camera/assets/script). Copy the prepped
   voice files into the scaffold `voice/` (voice.wav, words.json,
   line_spans.json, spoken.json).
3. If /home copies of the prep files are missing (disk quota), pull them
   from the repo: projects/shorts-tiger-woods/ in
   roland123444/zq9x-doc-render. Verify md5s against this STATE.md.
4. Audit gates (s)+(t): CTA line "Watch the full story on the channel."
   ≤1000px, ≥40px margins, bbox measured; tags stay fully in frame
   during pull-backs, not just at anchor.
5. Safety: no sexual detail (L5 one restrained sentence only); no graphic
   crash imagery (L8 place pic + 2022 golf photo only); no KILLED stamps
   (nobody is killed in this story); no other real person pictured.
