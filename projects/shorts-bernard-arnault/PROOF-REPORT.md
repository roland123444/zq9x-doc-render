# Bernard Arnault — SHORT (#45 of 51) — PROOF REPORT

**Status: CLEAN — delivered as GitHub artifact (goal-files copy blocked by EDQUOT).**

## Deliverable

- File: `bernard-arnault-short.mp4`
- Size: 5,176,432 bytes (5.2 MB, < 100 MB)
- md5: `fa731358b0ffeec45d88fb8c56153af6`
- Artifact: `shorts-bernard-arnault-final` (id 16121817298)
- Join run: 47957851628 (`join-kaz-shorts-bernard-arnault.yml`)
- Full render run: 47956439742 (3 chunks × 589 frames, all ✓)
- Proof run: 47954640059 (`shorts-bernard-arnault-proof`)
- Repo commit: `19b216c4f880fe038a2965eed40500bcc7a42d43` (25 files, verified)
- Goal-files target (NOT copied — /home writes fail EDQUOT, retry later):
  `~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/bernard-arnault-short.mp4`
- CRF-18 board master artifact: `shorts-bernard-arnault-master` (571 MB, on GitHub only — too big for /tmp)

## Specs (measured on the delivered file)

- 1080×1920, 30 fps, **1767 frames exact**, 58.90 s (45–59 s ✓)
- Audio: mean −16.3 dB, max −1.3 dB (loudnorm −15; proof voice-only measured −15.8 dB)
- Captions: 76 events, max rendered width 930 px (limit 940), 0 out of 0.1–2.5 s, 0 gaps > 0.4 s
- Audit: **0 failures, 0 warnings** (stable across the caption regeneration)

## Pixel proof (proof render, then re-checked on the final with captions)

- Hook (1.41 s): arnault2c portrait 626 px wide, red oval on the face, rail rope,
  tag "DIOR — ONE FRANC" fully readable, "1 FRANC" paper visible. "One franc" lands 1.26–1.88 s.
- Year cards (big bold serif, all readable): 1949 (5.5 s), 1984 (11.5 s), 1987 (24.4 s),
  2023 (39.9 s) seen in pixels; 1989, 2021, 2024 verified geometrically + same render path.
- Stamp (19.92 s): "WOLF IN CASHMERE" fully readable, diagonal across arnault1.
- Punches (photo widths, audit-measured): dior 534 px, arnault1 553 px, vuitton 460 px,
  sephora 465 px, arnault3 547 px — all ≥ 432 px (40% of frame width).
- L8 cluster (50.0 s / 51.5 s): sephora + bulgari + tiffany + arnault3, red ovals,
  ropes incl. the tiffany→arnault3 cross-link; all 6 papers readable, no overlaps,
  no stacking. "NO SUCCESSOR" tag types clear of the $15.8B paper (clear gap, f51.5).
- CTA (55.5 / 56.5 / 57.5 s): "ARNAULT" + "ONE FRANC BOUGHT DIOR" +
  "WATCH THE FULL STORY ON THE CHANNEL" fully readable end to end, margins ≥ 40 px.
  Caption "Watch the full" burned in at 55.5 s, fully readable, clear of the CTA subs.
- Captions in pixels: "house of Dior" (1.0 s, 480 px core, margins 298–302 px),
  "decades adding" (32.5 s, 562 px, margins 258–260 px, mid-whip, clear of the rope),
  "successor" (51.5 s, 348 px, margins 365–367 px) — all single-line, fully in frame.
- Red annotation present in every sampled frame (0.01–0.05% red px — ropes/pins/ovals/stamp).
- Camera motion: mean abs frame diff 5.2–31.3 between sampled frames (never frozen).
- SFX bed (measured on the delivered audio vs the voice-only proof): 3–6 kHz band
  energy 4.23× during tag-1 typing (0–0.77 s); 8.1× median at the 17 click windows;
  0.80× in the no-typing control window (3.0–4.4 s) — typewriter clicks are in the mix.

## Known blemish (named, not hidden)

- At ~55.5 s the "FULL STORY" tag is still typing behind the dimmed CTA overlay and
  its strip crosses the top edge of the red "ARNAULT" title. The CTA text itself is
  fully readable throughout; by 56.5 s the tag is gone and the CTA frame is clean.
  Same structure as the Lincoln pilot (CTA over the settling board).

## Other notes

- Photo-led 94.6% of runtime (audit gate c). 10 unique photos, each used once;
  L9 CTA returns the hub portrait arnault2c (the one deliberate repeat allowed).
- Fortune figures are dated (Forbes 2023/2024 — $233bn never presented as current).
  Delphine: name card only (no free portrait). No Forbes cover, no KILLED stamps,
  no disclaimer, no free footage.
- /tmp filled to 100% during verification (512 MB tmpfs); viewed proof frames and
  zips deleted to make room. The final mp4 is kept at /tmp/arnault-build/final/
  and durably as the GitHub artifact above.
