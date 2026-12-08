# STATE — ramesses-s1 (Ramesses II short, #47) — PREP DONE, awaiting build

Status as of 2026-12-07 ~16:20 PST. PREP ONLY (script + narration) by the
prep agent. No build, render, push, or dispatch done. Format approved by
the user 2026-12-06 ~01:39 PST (Lincoln pilot); rollout order: Lincoln
first, Jack Ma second, then the rest in TITLES.md order — Ramesses II is
#47 ("[ANCIENT] Ramesses II: The Pharaoh With 100 Children").

## What exists (prep materials)
All under `ramesses-s1/` in this repo backup (`projects/shorts-ramesses/`
on roland123444/zq9x-doc-render) and in the scratch dir
`/tmp/prep-ramesses/ramesses-s1/` (NOT durable — /tmp is wiped on VM
restart; the repo backup is the durable copy):
- `script.txt` (1,027 bytes) — 9 lines, **178 words** (verified by count).
- `BEAT-NOTES.md` (7,117 bytes) — hook beat, per-line fact citations
  (Britannica "Ramses II"; New World Encyclopedia; thehistoryweb.org;
  TheCollector; Pharaohs' Golden Parade coverage; UNESCO Abu Simbel
  relocation), years + times, photo plan (NO long exists for this topic
  — no pre-verified assets; the build must source + verify every image
  on Commons; NEVER generate a portrait/face of Ramesses; statues,
  reliefs and the mummy are real images), disputed-claim attributions
  (Kadesh victory vs stalemate — both sides as reported), tags/stamps
  plan, year-card placement.
- `voice/voice.wav` — **55.85s**, pcm_s16le, 24,000 Hz, mono,
  2,681,010 bytes, md5 f6330e4e983f2d66a62004f837dfb23f (verified with
  ffprobe). DO NOT regenerate — reuse it.
- `voice/words.json` — **178 word entries**, all matching the script
  words exactly (verified word-for-word, zero mismatches), md5
  9f656a7227cb780508ef65420e415fe1.
- `voice/line_spans.json` — 9 lines: L1 0.00–5.09, L2 5.58–10.30,
  L3 10.75–18.16, L4 18.52–25.46, L5 25.97–32.49, L6 32.97–39.01,
  L7 39.38–45.15, L8 45.60–51.78, L9 52.14–55.85, md5
  39313c6b0e9439ec782f13c176fe0b34.
- `voice/spoken.json` — pronunciation overrides written for this short
  (no long spoken.json exists to copy): Ramesses "ram uh sees", Kadesh
  "kay dish", Hittites "hit tights", Ramesseum "ram uh see um", Simbel
  "sim bell", hyphenated numbers expanded. Every expanded fragment was
  verified against the PocketSphinx CMU dict before generation
  (0 unknown words).
- `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` —
  prep intermediates (53.5s raw take 2).
- Narration pipeline: stock `gen_short.py` (copied to scratch, BASE
  pointed at /tmp/prep-ramesses), aligner `align_wbeam.py` (wbeam=1e-40,
  tmp wav path moved under the scratch dir to avoid collisions with
  other agents — the stock aligner writes a fixed /tmp/_al16.wav).
  Take 1 (200 words) came in at 60.1s voice / 62.0s film — over the
  band; script trimmed to 178 words, take 2 = 55.85s voice / ~57.9s
  film, inside the band.
- Film duration: voice 55.85s + ~2.0s tail ≈ **57.9s** (in the 45–59s
  band, ~1.1s of margin).
- Clean check: peak **0.917** (max −0.8 dB), RMS **0.0771**
  (mean −22.3 dB), **0 clipped** samples. volumedetect mean −22.3 dB /
  max −0.8 dB.
- Years spoken (5 distinct): 1279 BC — words "twelve seventy-nine" at
  **7.44–8.33s** (L2); 1274 BC — **10.86–11.71s** (L3); 1258 BC —
  **26.07–26.76s** (L5); 1213 BC — **43.00–43.74s** (L7); 1968 —
  **47.30–48.23s** (L8). One year card each at those moments.
- Hook: "sixty-six" (L1 word 4) ends at **0.90s** — inside the first 3
  seconds; L1 spans 0.0–5.09s.
- Punctuation gaps verified: comma gaps min **0.17s** (17 commas, all
  ≥0.15s), period gaps min **0.36s** (9 periods, all ≥0.35s). Zero gaps
  between ordinary words: 151/177 — same pattern as the Lincoln pilot
  and other preps; normal for continuous Kokoro speech.
- No trim needed: take 2 (178 words) came in at 55.85s voice / 57.9s
  film, inside the band.

## Safety flags for the build agent
- NEVER generate a portrait/face of Ramesses II. Statues, reliefs and
  the mummy are real images only.
- NO KILLED stamps anywhere (ancient battle; narration never says
  people were killed).
- Kadesh: present BOTH sides as reported (Egyptian carvings claim
  victory; Hittite records claim a Hittite win; historians call it a
  stalemate). Do not present either side as settled fact.
- NMEC Royal Mummies Hall: photos are NOT allowed inside — use a
  parade/exterior photo or a document card, never a claimed interior
  mummy photo unless licence-verified.
- No film/TV stills, no YouTube rips. Every image licence-verified on
  Commons before use; no photo reused across the film.

## What is NOT done (build checklist, for the build agent)
1. Read `BEAT-NOTES.md` fully. NOTE: there is no long for this topic and
   NO pre-verified asset folder — source every image from Wikimedia
   Commons (or another PD/CC source) and verify licence + source link
   before use. NEVER generate a portrait of Ramesses II; hub image is
   the Abu Simbel facade.
2. Create scaffold by copying the vertical engine fork — reuse the
   template in `~/workspace/long-form-videos/alexandria/gh-repo/projects/shorts-lincoln/board_engine.py`
   (topic-agnostic fork of the Ripper vertical engine) or the Ripper
   scaffold — do NOT redo the parameterization from scratch. Swap in
   the Ramesses II data (cards/tags/camera/assets/script). Copy the
   prepped voice files into the scaffold `voice/` (voice.wav,
   words.json, line_spans.json, spoken.json).
3. Adapt `make_captions.py` (Noto Sans Bold 100, MarginV 460, ≤3 words,
   split >940px), `make_sfx_bed.py` (clicks/thuds/draws), and the audit
   script from the Lincoln scaffold templates — same gates (a)–(q) + (s)
   (t) + hook in 3s + CTA. Audit → **0 failures** before any render.
4. Write the three workflows named shorts-ramesses:
   `render-kaz-shorts-ramesses.yml` (proof = full film in one dispatch),
   `render-kaz-shorts-ramesses-full.yml` (2–3 chunk matrix),
   `join-kaz-shorts-ramesses.yml`. Dispatch proof first, verify frames
   in pixels, then the full run.
5. Join + caption burn + encode on GitHub only (join+burn job), verify
   the delivered file in specs + audio + hook/CTA frames in pixels
   before reporting it clean.

---

## BUILD — 2026-12-07 ~20:0x PST (build agent)
- Audit gates (a)–(t): **0 failures, 0 warnings** (audit_shorts_ramesses.py,
  run after slots.json was written by the (t) pass; two consecutive runs —
  first writes slots.json, second re-checks (f) with the assigned slots).
- Captions rebuilt from final slots: 67 events, max width 939 px.
- SFX bed: 301 clicks, 0 thuds, 17 scratches, 57.90 s, peak 0.446.
- Workflows adapted for Ramesses: proof (0–1737), full (3 x 579), join.
- Photos: 14 unique + Egypt map, all Commons licence-verified
  (assets/ASSETS-MANIFEST.json). Hub: Abu Simbel facade.
- Push: branch `shorts-ramesses` (project + workflows), main (workflows only).
- Proof render: PENDING. Full render + join: PENDING.

## DELIVERED — 2026-12-07 ~20:40 PST
- Proof run 47985151199 success; full run 47986703590 success (3 x 579f);
  join run 47987402868 success.
- Final: ramesses-short.mp4, 5,500,658 bytes, md5 97694ff0d8258658a4938001872ab78f,
  1,737 frames, 57.90 s, 1080x1920 30fps, audio mean -16.4 dB / max -1.3 dB,
  clicks verified by measurement, captions + CTA verified in pixels.
- Artifact: shorts-ramesses-final (run 47987402868). PROOF-REPORT.md has
  the full measurements. NOT copied to goal files (home quota-blocked).
