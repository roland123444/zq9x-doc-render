# STATE — billion-heist-s1 ($1 Billion Heist short, #49) — PREP DONE 2026-12-07 ~16:22 PST

Status as of 2026-12-07 ~16:22 PST. PREP ONLY (script + narration) by the
prep agent. No build, render, push of build code, or dispatch done.
Format approved by the user 2026-12-06 ~01:39 PST (Lincoln pilot);
rollout order: Lincoln first, Jack Ma second, then the rest in TITLES.md
order — $1 Billion Heist is #49 of 51. This topic is NOT on the SLATE.md
exclusion list (verified 2026-12-07).

## What exists (prep materials, verified on disk 2026-12-07 ~16:22 PST)

- Brief: task from the doc-shorts coordinator ($1 Billion Heist #49,
  script + narration only). NO $1 Billion Heist long exists — research
  was fresh (see BEAT-NOTES.md for per-line sources).
- `script.txt` (1,092 B) — 9 lines, **184 words** (verified by count:
  `wc -w` = 184; words.json = 184 entries, token count match; all
  token diffs are trailing punctuation only, as in prior preps).
- `BEAT-NOTES.md` (7,353 B) — hook beat, per-line fact citations,
  years, photo plan with Commons search terms, disputed-claim
  attributions ($920m letter figure; NYT $950m recovery claim),
  tags/stamps plan, safety flags.
- `voice/voice.wav` — **53.83s**, pcm_s16le, 24,000 Hz, mono,
  2,583,978 bytes (verified with ffprobe). md5
  f814c8943497e45b86e727d3ec0621b6.
- `voice/words.json` — **184 word entries** (matches the script word
  count exactly). md5 92f2f46c3db811a5cf0c23832f24413c.
- `voice/line_spans.json` — 9 lines: L1 0.00–2.68, L2 3.15–8.61,
  L3 9.13–15.92, L4 16.30–21.07, L5 21.49–28.00, L6 28.49–34.16,
  L7 34.54–39.51, L8 39.95–46.25, L9 46.69–53.83.
- `voice/spoken.json` — pronunciation overrides (CMU-dict verified):
  "Qusay"/"qusay" → "koo say", "Mosul"/"mosul" → "moe soul".
- `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` —
  prep intermediates (same as Lincoln/Graff pattern).
- `voice/voice_take2_raw.wav` — pre-attenuation take-2 master (peak
  1.036, 2 clipped samples; see generation notes). Kept for reference.
- Film duration: voice 53.83s + ~2.0s tail ≈ **55.8s** (in the 45–59s band).
- Clean check: peak **0.94** (−0.5 dB max_volume), mean volume
  **−22.8 dB**, RMS 0.0723, **0 clipped** samples (gen clean check +
  independent ffmpeg volumedetect — consistent).
- Punctuation gaps verified: NO violations (comma boundaries ≥0.15s,
  line-end gaps 0.38–0.52s). Zero gaps between ordinary words: 159/183
  — same pattern as the Lincoln pilot's 145/179 and Graff's 155/186;
  normal for continuous Kokoro speech.
- Years spoken (1 distinct): 2003 — "three" at 5.20–5.51s (L2).
  "Four months later" (L9) is not a year — NO year card for it.
- Hook: "A billion dollars walked out of a bank before sunrise."
  lands in full inside the first 3 seconds: "sunrise" ends **2.68s**.
  L1 spans 0.0–2.68s.

## Generation notes (two takes; take 1 rejected on hook timing)
1. Take A (188 words): L1 was "A billion dollars walked out of a bank
   before sunrise, and nobody stopped it." Voice 54.74s, peak 0.917,
   0 clipped — but "it" ended 3.77s, 0.77s past the 3s hook limit.
   Rejected; ", and nobody stopped it" cut from L1.
2. Take B (184 words, FINAL): L1 "A billion dollars walked out of a
   bank before sunrise." Raw take peaked 1.036 with 2 clipped samples
   (Kokoro take variance — take A peaked 0.917). Rather than gamble on
   a third take, the pause-spliced master was attenuated ×0.94
   (ffmpeg volume=0.94) and RE-ALIGNED with align_wbeam.py, giving
   fresh words.json + line_spans.json consistent with the delivered
   file: peak 0.94, 0 clipped, 53.83s, hook 2.68s. PASS.
- Aligner quirk (take A): my first spoken.json used "moh sool" for
  Mosul — PocketSphinx/CMU has neither word, align failed with
  "UNKNOWN WORDS: ['moh', 'sool']". Fixed with CMU words "moe soul"
  (take B aligned first time). Lesson: spoken.json overrides must use
  CMU-dict words only.

## Environment note (EDQUOT)
- /home writes FAIL with EDQUOT (verified 2026-12-07: mkdir + write
  to ~/workspace/long-form-videos/doc-shorts/billion-heist-s1/ failed).
  ALL prep work was done in /tmp/prep-heist/billion-heist-s1/ and
  backed up to the repo via GitHub REST API (see below). The
  ~/workspace copy was ATTEMPTED and did NOT land — the repo is the
  only durable copy. Do NOT delete /tmp/prep-heist until the build
  agent has pulled from the repo.

## Repo backup (GitHub REST API, roland123444/zq9x-doc-render)
- Path: projects/shorts-billion-heist/
- Files pushed: script.txt, voice/voice.wav, voice/words.json,
  voice/line_spans.json, voice/spoken.json, BEAT-NOTES.md, STATE.md
- Commit: 0f954faa96f0304a006ce4f17abe88362a3f8ca2 (on main,
  parent b4c6fd316422a40f473b32c5787f697c2c7650de)
- Blob SHAs (all verified against local `git hash-object`):
  script.txt fe3c7825762a99add8453a47a26d0e480fa29a62;
  voice/voice.wav d6a23707e4e6197eb790a5ada75d3300874db6d8;
  voice/words.json eefa58c2e1eed87a35a8d8809fa88f2b8b9a2f1f;
  voice/line_spans.json 7f4a7084d2cf1fa11bc884033f5c444e7a4945c1;
  voice/spoken.json c122c3c051845944696de9996e8d1ba60f91c107;
  BEAT-NOTES.md ac92484b90e688da49e00f0ad448fb3c416e7e8f;
  STATE.md dac42540f3b5e93595a9d6c6d4ec0729eb2b3e7a (this file's
  pre-update version; updated copy pushed as a follow-up commit).
- Voice round-trip: downloaded back from the repo
  (raw.githubusercontent.com), md5 f814c8943497e45b86e727d3ec0621b6 —
  MATCHES local. PASS.

## Open items / flags for the build agent
1. Photo licences: NO $1 Billion Heist long assets exist. The build
   must research photos fresh from Wikimedia Commons per BEAT-NOTES.md.
   Qusay/Saddam portraits must be REAL licence-verified photos — NEVER
   generated. If no verified Qusay portrait is found, use a document
   card (the handwritten note) instead.
2. KILLED stamp (L9): goes on the MOSUL PLACE photo only — never on a
   body photo, never on a portrait. No body photos anywhere.
3. War context (L7, "bombs began to fall"): visuals must be map / date
   card / building — NEVER bombing footage or graphic war imagery.
4. Numbers on screen must match narration exactly: $900m + $100m
   euros, three trucks, five hours, ~$650m recovered, 18 March 2003,
   4 a.m. Disputed figures ($920m letter; NYT $950m recovery) are in
   BEAT-NOTES.md for the long only.
5. Year card: ONE — 2003, timed to L2 (~4.3–5.5s, "three" 5.20–5.51s).

## BUILD DONE — 2026-12-08 ~04:35 UTC (#49 of 51, delivered)
- Engine: board_engine.py adapted from Hatshepsut scaffold; DUR 55.8s =
  1,674 frames; board 3600×6400; 13 photos + 4 papers = 17 cards; 15 tags;
  17 ropes (rail y=1320, hub=bank); 14 ovals; ONE KILLED stamp on
  mosul_house at 48.18s; ONE year card 2003 [4.9, 7.4]; CTA_T=51.8.
  Audit gates (a)–(t): 0 failures, 0 warnings (run twice).
- Photos: 13 licence-verified from Wikimedia Commons + Baghdad 1854 map
  as feathered background (not a card). Manifest:
  projects/shorts-billion-heist/assets/ASSETS-MANIFEST.json. CC credits
  for the description: bank (David Stanley, CC BY 2.0), palace
  (jim.gordon, CC BY 2.0), iraq_map (Masterworld1000, CC BY-SA 4.0),
  bank_tower (Zahraa Alshammari, CC BY-SA 4.0). Rest PD.
- Captions: 70 events, max width 935px (limit 940), 0 out-of-range,
  0 internal gaps >0.4s. SFX bed: 297 clicks, 1 thud, 17 scratches.
- Engine commit: b35104c7bf9a0a4018da04622a237367c104226f (30 files).
- Proof: run 47984123072 (9m12s, success) — pixel-proofed, clean.
- Full: run 47985651412 (chunks 0/1/2, 558 frames each, all success).
- Join: run 47986381499 (2m25s, success).
- Delivered file: billion-heist-short.mp4, 4,161,750 B,
  md5 efa5fe0f0cf58f9d3b89003804d26f26, 1674 frames exact, 1080×1920,
  30fps, 55.80s, audio mean −16.5 dB / max −0.8 dB, PCM peak 0.879,
  RMS 0.1496. Artifact: shorts-billion-heist-final (run 47986381499);
  master artifact shorts-billion-heist-master (CRF-18).
- Full verification in PROOF-REPORT.md (this dir). Known blemishes:
  Qusay portrait 113×117 soft; cash-stack 260×180 soft; bank photos
  contemporary, not 2003; year card covers tower photo at 6.3s (by design).
- /home writes still EDQUOT-blocked — final NOT copied to goal files;
  delivery loop handles that. GitHub artifact is the durable copy.
