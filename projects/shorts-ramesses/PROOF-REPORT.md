# PROOF REPORT — Ramesses II short (#47 of 51)

## Build
- Film: 1080x1920, 30 fps, 1,737 frames (57.9 s). Voice: Kokoro am_liam,
  55.85 s, 178 words, 9 lines (prep voice, md5 f6330e4e983f2d66a62004f837dfb23f).
- Audit gates (a)–(t): **0 failures, 0 warnings** (audit_shorts_ramesses.py,
  confirmed on two consecutive runs — first writes slots.json, second
  re-checks (f) with the assigned slots).
- Captions: 67 events, max rendered width 939 px (limit 940), 0 out-of-range
  events, 0 gaps >0.4 s inside events. SFX bed: 301 clicks (14 tags),
  0 thuds (no stamps), 17 rope scratches, 57.90 s, peak 0.446.
- 18 cards (14 photos + 4 papers), 14 tags, 17 ropes, 10 ovals, 0 stamps.
  Hub: Abu Simbel facade. All 14 photos Commons licence-verified per file
  (assets/ASSETS-MANIFEST.json). Kadesh presented as disputed (both sides
  as reported, never settled). No generated portrait of Ramesses; no KILLED
  stamps; no mummy photo; no film/TV stills.

## Push
- Branch `shorts-ramesses` commit 1ac96581a9310465db23baf6fdb8aa5f4e1c1999
  (parented on main 384bfb40 after a rebase — Machu Picchu #50 landed on
  main mid-push; first branch commit fbfab040 superseded). Main commit
  4bcb6f8d23ceb497da6e304f100b10795ba4c2a5 (workflows registered).
- All 42 blobs verified against local git blob hashes; both API-built
  trees verified byte-identical against pure-Python mktree computation
  (mode-normalised: git stores tree modes without leading zeros).
- Push script: /var/tmp/scratch-ramesses/push_ramesses.py (NOT durable —
  /var/tmp is wiped on VM restart; the repo commits are the durable copy).

## Proof render
- Workflow: render-kaz-shorts-ramesses.yml (proof, full film 0–1737).
- Run: 47985151199 — success (~10 min, dispatched 04:15 UTC, done 04:25 UTC).
- Proof artifact `shorts-ramesses-proof` (proof_v01.mp4): 5,294,655 bytes,
  md5 d354d2ba8defe2082b6c5b6900221951, sha256
  b7d2e5427245c7a1ca1a0dcd0140e2ba395f467e32be08b391ac7ef8626a82df,
  1,737 frames, 57.90 s, 1080x1920 30 fps h264+AAC.
  Audio by measurement: mean −15.9 dB, max −1.3 dB (voice only, loudnorm −15).

## Pixel proof (proof render, 24 frames sampled)
- Red pixels present in every sampled frame (257–19,313) — red annotation
  visible throughout.
- Hook (1.0 s): Abu Simbel facade ~690 px wide, red oval, red rail + spokes,
  tag typing "SI_" (mid-type of "SIXTY-SIX YEARS", correct at 1.0 s).
- Year card (7.6 s): "1279 BC" big bold serif, fully readable, over the
  youthful statue; tag "TOOK THE THRONE" fully visible; red oval on the bust.
- Hittite punch (22.0 s): Yazilikaya photo large, red oval, tag
  "THE HITTITES SAY THEY WON" fully in frame, red rope to Kadesh above.
- CTA (54.5 s and 56.0 s), measured in pixels:
  - Title "RAMESSES II" (red serif): x 220–859, y 740–815, width 640 px,
    margins 220/221 — fully readable end to end.
  - SUB1 "THE PHARAOH WITH 100 CHILDREN": x 194–886, y 888–911, width 692 px.
  - SUB2 "WATCH THE FULL STORY ON THE CHANNEL": x 121–957, y 958–981,
    width 836 px. All ≤1000 px, margins ≥40 px.
  - Full board visible behind, dimmed, all 14 photos + papers + ropes.
- Camera motion: hook / year-card / cluster / CTA framings all visibly
  different (punches, clusters and full board across the timeline).

## Full render + join
- Full render run: 47986703590 — success, all 3 chunks (579 frames each),
  dispatched 04:27 UTC, done 04:32 UTC.
- Join run: 47987402868 — success, dispatched 04:32 UTC, done 04:38 UTC.
  Concat with `-an`, mux voice + SFX bed (amix, loudnorm −15), burn
  ramesses-short-captions.ass, CRF-30, explicit `-map 0:v:0 -map "[aout]"`.
- Artifacts: `shorts-ramesses-final` (ramesses-short.mp4) and
  `shorts-ramesses-master` (board-master.mp4, CRF-18).

## Final file (independent verification)
- File: ramesses-short.mp4, 5,500,658 bytes (<100 MB), md5
  97694ff0d8258658a4938001872ab78f,
  sha256 39f7117147d2ae21dae054e33b60d658afabcf5d02f1c2026816deff47ec1f3b.
- 1,737 frames exact, 57.90 s, 1080x1920, 30 fps, h264 + AAC.
- Audio by measurement: mean −16.4 dB, max −1.3 dB. Typewriter clicks
  confirmed in the delivered audio: high-frequency (9–12 kHz) energy in
  tag-typing windows is 9× (tag 1), 448× (tag 3) and 4,033× (tag 14) the
  voice-only proof, while a no-tag speech window is 0.84× (no added HF).
  Bed itself: 57.9 s, peak 0.446, 915 transient windows >0.15.
- Captions burned in, measured in pixels in the final:
  - 1.5 s "He ruled Egypt": x 219–858, y 1383–1455 (slot 1).
  - 34.5 s "Abu Simbel four": x 248–830, y 143–198 (slot 6, top band).
  - 53.0 s "builder in": fully readable, centred, clear of photos/tags
    (slot 3, y 860–970; visually confirmed).
  - 53.5 s "Egyptian history": x 246–839, y 393–465 (slot 5).
  - 55.5 s "on the channel": x 270–807, y 1383–1438 (slot 1).
- CTA in the final (54.5 s and 56.0 s): title x 220–859 (640 px),
  SUB1 x 194–886 (692 px), SUB2 x 121–957 (836 px) — all ≤1000 px,
  margins ≥40 px, fully readable; caption "on the channel" readable
  below at 55.5 s.
- Tag containment at pull-back: tag 14 "SAVED FROM THE NILE" at 53.0 s
  (L9 cluster, before the 53.9 pull-back): x 102–973, y 1300–1420,
  fully in frame with the typing cursor visible; still fully in frame
  (dimmed) under the CTA at 54.5 s.

## Known blemishes
- None found. (Template comparison: Hatshepsut's known blemish — a year
  card covering a tag's first letter — does not occur here; all five year
  cards were checked in the audit and the 1279 BC card was confirmed in
  pixels to clear its tag.)

## Delivery
- Final kept as GitHub artifact `shorts-ramesses-final` (run 47987402868,
  durable). NOT copied to goal files — /home writes are quota-blocked
  ("Disk quota exceeded" despite 48 GB free); the delivery loop handles
  the copy. Local copies under /var/tmp/scratch-ramesses/ are NOT durable.
