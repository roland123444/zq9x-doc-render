# STATE — bernard-arnault-s1 (Bernard Arnault short, #45) — PREP DONE, awaiting build

Status as of 2026-12-07 ~14:30 PST. PREP ONLY (script + narration) by the
prep agent. No build, render, push of build code, or dispatch done. Format
approved by the user 2026-12-06 ~01:39 PST (Lincoln pilot); rollout order:
Lincoln first, Jack Ma second, then the rest in TITLES.md order — Arnault
is #45 (TITLES.md: "Bernard Arnault: The Wolf in Cashmere Who Became the
Richest Man on Earth").

## What exists (prep materials, verified 2026-12-07 ~14:30 PST)

All under `~/workspace/long-form-videos/doc-shorts/bernard-arnault-s1/`
— OR, if the disk-quota failure below still stands at read time, in the
repo backup `roland123444/zq9x-doc-render`, path
`projects/shorts-bernard-arnault/` (same files, same md5s; see DISK NOTE).
- `script.txt` (1,109 bytes) — 9 lines, **184 words** (verified by count).
  Hook: "He bought the house of Dior for one franc" — "one franc" lands
  **1.26–1.88s** (words.json), inside the first 3 seconds.
- `BEAT-NOTES.md` (11,517 bytes) — hook beat, per-line fact citations
  (Wikipedia / Investopedia / Britannica / Forbes-list reporting), years +
  times, photo plan (NO long exists for this topic — no pre-verified
  assets; ONE Commons portrait licence-verified in prep, the rest to
  source + licence-check in build), tags/stamps/year-card plan, build
  flags (L1/L4/L9 portraits must be three DIFFERENT files from the 2017
  Commons series; no photo repeats; no KILLED stamps).
- `voice/voice.wav` — **56.903s**, pcm_s16le, 24,000 Hz, mono,
  2,731,404 bytes, md5 e0d0738a18246642797c2136e1662455 (verified with
  ffprobe + volumedetect). DO NOT regenerate — reuse it. Peak 0.701
  (max −3.1 dB), mean volume −22.4 dB, RMS 0.0761, **0 clipped** samples.
- `voice/words.json` — **184 word entries**, all matching the script
  words exactly (punctuation stripped, as in the Nero short), md5
  41fc982fc852c5c7be63e6ee5f0140d6.
- `voice/line_spans.json` — 9 lines: L1 0.00–4.27, L2 4.80–10.38,
  L3 10.85–18.66, L4 19.03–22.69, L5 23.14–30.83, L6 31.32–38.35,
  L7 38.73–46.14, L8 46.56–52.04, L9 52.44–56.90, md5
  bda59c64f7a717ad6d62f3de7de72c3e.
- `voice/spoken.json` — pronunciation overrides written for this short
  (no long spoken.json exists to copy): hyphenated numbers split
  ("forty-nine" → "forty nine", etc.), "LVMH" → "l v m h", "Roubaix" →
  "rue bay", "Bulgari" → "bull gary", "Arnault" → "ar no", "Boussac" →
  "boo sack", "Moet" → "mo et". Every expanded fragment was verified
  against the PocketSphinx CMU dict before generation (0 unknown words).
- `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` —
  prep intermediates (53.9s raw take).
- Narration pipeline: `~/workspace/long-form-videos/doc-shorts/gen_short.py`
  (stock script, run from a /tmp copy with BASE pointed at the scratch
  dir because /home writes were failing; aligner
  `~/workspace/long-form-videos/brinks-mat/align_wbeam.py`, wbeam=1e-40 —
  aligned first try, 184/184, no override needed).
- Film duration: voice 56.90s + ~2.0s tail ≈ **58.9s** (in the 45–59s
  band, ~0.1s of margin — the build must NOT add tail beyond ~2s).
- Years spoken (7 distinct): 1949 (~5.4s), 1984 (~11.3s), 1987
  (~23.6s), 1989 (~28.0s), 2021 (~36.0s), 2023 (~39.1s), 2024 (~42.6s).
- Hook: "one franc" (L1 words 8–9) lands at **1.26–1.88s** — inside the
  first 3 seconds; L1 spans 0.0–4.27s.

## DISK NOTE (read first)
At prep time (2026-12-07 ~14:07–14:30 PST) **every write under /home
failed with "Disk quota exceeded"**, including 0-byte test writes, even
though df showed 48G free. The prep files were therefore generated in
/tmp/ba-scratch/bernard-arnault-s1/ (NOT durable — VM restarts wipe /tmp)
and backed up to the repo (see below). If you are reading this from the
disk path, the copy landed and the repo backup is redundant. If the disk
path does not exist, pull the files from the repo backup:
`roland123444/zq9x-doc-render`, `projects/shorts-bernard-arnault/`
(script.txt, BEAT-NOTES.md, STATE.md, voice/voice.wav,
voice/words.json, voice/line_spans.json, voice/spoken.json) — verify
md5s against the list above before building. **Delete NOTHING to free
space.**

## What is NOT done (build checklist, for the build agent)
1. Read `BEAT-NOTES.md` fully (script, photo list, board layout, tags,
   stamps, year cards, end card) + the Lincoln scaffold templates.
2. Source + licence-check every photo on Commons (only the Arnault
   2017-series portraits are pre-verified: CC BY-SA 2.0, Jérémy Barande —
   credit in the description). Delphine portrait: free Commons file or
   name card only — never a press photo, never a generated face.
3. Create scaffold `~/workspace/long-form-videos/alexandria/gh-repo/projects/shorts-bernard-arnault/`
   by copying the vertical engine fork — reuse the template in
   `~/workspace/long-form-videos/alexandria/gh-repo/projects/shorts-lincoln/board_engine.py`
   (topic-agnostic fork of the Ripper vertical engine, built 2026-12-05)
   or the Ripper scaffold — do NOT redo the parameterization from scratch.
   Swap in the Arnault data (cards/tags/camera/assets/script). Copy the
   prepped voice files into the scaffold `voice/` (voice.wav, words.json,
   line_spans.json, spoken.json).
4. Adapt `make_captions.py` (Noto Sans Bold 100, MarginV 460, ≤3 words,
   split >940px), `make_sfx_bed.py` (clicks/thuds/draws), and the audit
   script from the Lincoln scaffold templates — same gates (a)–(q) + hook
   in 3s + CTA. Audit → **0 failures** before any render.
5. Write the three workflows named shorts-bernard-arnault:
   `render-kaz-shorts-bernard-arnault.yml` (proof = full film in one dispatch),
   `render-kaz-shorts-bernard-arnault-full.yml` (2–3 chunk matrix),
   `join-kaz-shorts-bernard-arnault.yml` (concat `-an`, mux voice + SFX bed
   loudnorm −15, burn captions, CRF-30). Copy/adapt from the Lincoln
   workflows or the long's `render-kaz-*` / `join-kaz-*` patterns.
6. Push via the plumbing pattern
   (`~/workspace/long-form-videos/hiroshima/push_ass.py`; NEVER `git status` /
   `git diff --cached`; NEVER commit unrelated deleted workflows).
7. GitHub proof of the full film verified in pixels; fix in code, re-prove,
   until 0 failures.
8. Full render (2–3 chunks) → join → verify frame count EXACT, duration
   45–59s, 1080x1920, 30fps, audio volumedetect mean ≈ −15.9/max real,
   SFX clicks measured in delivered audio.
9. Deliver to
   `~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/bernard-arnault-short.mp4`;
   re-check size + md5 60s after copying.
10. Write PROOF-REPORT.md here
    (`~/workspace/long-form-videos/doc-shorts/bernard-arnault-s1/`) and report to
    the coordinator (file + size + md5 + frames + duration + audio numbers +
    proof summary + blemish named). Then STOP.

## Standing constraints (unchanged)
GitHub-only renders; one-at-a-time downloads with sha256; `-an` join +
explicit `-map 0:v:0 -map 1:a:0` mux; verify by frame count + audio
measurement; standing autopilot clearance (2026-11-29) covers the work.
No KILLED stamps (no deaths in this story). Fortune figures are DATED
(Forbes 2023/2024) in narration and on screen — never present $233bn as
current. "Wolf in cashmere" / "the terminator" are press nicknames,
attributed to "the press". "Moet" has no diaeresis in the script/captions
(aligner-safe); cards may use "Moët" if the font supports it.
