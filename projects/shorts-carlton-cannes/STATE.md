# STATE — carlton-cannes-s1 (Carlton Cannes Heist short, #46) — PREP DONE 2026-12-07 ~16:25 PST

Status as of 2026-12-07 ~16:25 PST. PREP ONLY (script + narration) by the
prep agent. No build, render, push, or dispatch done. Format approved by
the user 2026-12-06 ~01:39 PST (Lincoln pilot); rollout order: Lincoln
first, Jack Ma second, then the rest in TITLES.md order — Carlton is #46.
No Carlton long exists — research was fresh (see BEAT-NOTES.md for
per-line sources).

## What exists (prep materials, verified on disk 2026-12-07 ~16:25 PST)

- `script.txt` — 9 lines, **193 words** (verified by count: `wc -w` =
  193; words.json = 193 entries, exact token match).
- `BEAT-NOTES.md` — hook beat, per-line fact citations, year card,
  photo plan notes, disputed-claim attributions (Pink Panthers link is
  attributed only), safety flags, footage: NONE found.
- `voice/voice.wav` — **56.187s**, pcm_s16le, 24,000 Hz, mono,
  2,697,030 bytes, md5 **8c62557f61dc0752be1f9d2ada6831d2**
  (verified with ffprobe). DO NOT regenerate — reuse it.
- `voice/words.json` — **193 word entries** (matches the script word
  count exactly, verified token-by-token).
- `voice/line_spans.json` — 9 lines: L1 0.00–6.32, L2 6.88–11.59,
  L3 12.07–17.47, L4 17.82–22.58, L5 23.04–28.99, L6 29.47–34.82,
  L7 35.22–41.63, L8 42.01–48.23, L9 48.62–56.19.
- `voice/spoken.json` — pronunciation overrides (all hyphenated
  number-words; "Cannes"→"can", "Carlton"→"carl ton",
  "Leviev"→"leh vee ev", "organisers"→"organizers").
- `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` —
  prep intermediates (same as Lincoln/Theranos/RDJ pattern).
- `voice/script.txt` — copy of the script (written by gen_short.py).
- Film duration: voice 56.19s + ~2.0s tail ≈ **58.2s** (in the 45–59s band).
- Clean check: peak **0.626** (max_volume −4.1 dB), mean volume
  **−22.4 dB**, RMS 0.0762, **0 clipped** samples (gen clean check +
  independent ffmpeg volumedetect — consistent).
- Punctuation gaps verified: NO violations (comma boundaries 0.15–0.29s,
  ≥0.15s; period boundaries 0.35–0.56s, ≥0.35s). One boundary first
  measured 0.34s and was fixed by re-running with GAP_PERIOD 0.37.
  Zero gaps between ordinary words: 165/192 — same pattern as the
  Lincoln pilot's 145/179 and RDJ's 159/185; normal for continuous
  Kokoro speech.
- Year spoken (1 distinct): **2013** ("twenty" 8.21–8.52s, "thirteen"
  8.52–9.00s). "Fifty-three million" is money, not a year;
  "fifty-five carat" is a size — NO other year cards.
- Hook: "A hundred and thirty-six million dollars in diamonds" — the
  word "diamonds" ends **2.48s**, inside the first 3 seconds.
  L1 spans 0.0–6.32s.
- CTA: "Watch the full story on the channel" 54.51–56.19s.

## Repo backup
- Pushed via GitHub REST API (`gh api` blobs → tree → commit → ref) to
  roland123444/zq9x-doc-render, `projects/shorts-carlton-cannes/`
  (script.txt, voice/voice.wav, voice/words.json, voice/line_spans.json,
  BEAT-NOTES.md, STATE.md). Every blob SHA verified against local
  `git hash-object`; voice round-tripped (downloaded back from the repo,
  md5 match). Commit SHA in the coordinator report.
- Workspace copy: attempted at
  ~/workspace/long-form-videos/doc-shorts/carlton-cannes-s1/ — see
  coordinator report for whether /home writes worked (EDQUOT).

## Open items / flags for the build agent
1. No Carlton long exists and no Carlton long assets exist: the build
   must research photos fresh from Wikimedia Commons per BEAT-NOTES.md
   (confirmed starting points: the Carlton hotel itself — Commons has
   a free photo; the Croisette; Leviev exhibition images ONLY if
   freely licensed). Verify EVERY licence per file before use.
2. NO Carlton long to link as the related video yet — link the long
   once it exists; do not link an unrelated video.
3. Safety: NO KILLED stamps (no one was killed or hurt); NO fake photo
   of a real person; NO generated face for the thief — his identity was
   never established. Never present a named suspect (incl. Milan
   Poparic) as the thief. The Pink Panthers link stays attributed
   ("Some blamed"), never stated as fact.
4. No free footage of this heist is known — do not use news clips.
