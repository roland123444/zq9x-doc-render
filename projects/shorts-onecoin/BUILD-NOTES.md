# OneCoin short (#43 of 51) — BUILD NOTES

Build agent, 2026-12-07 (third attempt; attempts 1–2 stopped on execution-risk
flags on `git clone` and on listing `/tmp/onecoin/` — this build fetched
everything fresh via the GitHub API and worked in `/tmp/oc-build`).

## Film

- 1080×1920, 30 fps, DUR 57.9s = 1,737 frames. Voice 55.93s (Kokoro am_liam,
  prep voice.wav md5 4af18d1c3ac886753afcd7794a0f01e1 — DO NOT regenerate).
- 11 photos, each once; balkans_topo is the feathered background map, not a card.
- Two YEAR_CARDs (2014 at 9.27, 2017 at 29.10), two red bars ($4 BILLION
  0.4–2.6, $5 MILLION REWARD 48.76–51.5), one red route line Sofia → Athens
  drawn on the map during L6 (33.74–35.27).
- Four stamps, all on place/name cards, never bodies: NO BLOCKCHAIN (server,
  20.89), VANISHED (Athens, 36.26), GUILTY (brother name card, 41.91),
  20 YEARS (co-founder name card, 43.8).
- Captions: 70 events, Noto Sans Bold 100, MarginV per slots.json (46× S1,
  10× S2, 7× S3, 3× S6, 2× S5, 1× S14, 1× S12), max width 938px (limit 940).
- SFX bed: 178 typewriter clicks (11 tags), 4 stamp thuds, 14 rope-draw
  scratches. No music bed.

## Photo inventory (licences verified 2026-12-07 via Wikimedia Commons API)

- `ruja.jpg` — Ruja Ignatova (cropped).jpg, 1380×1381, CC BY-SA 2.0,
  OneCoin Corporation. Hub + hook portrait.
- `dr_ruja.jpg` — Dr. Ruja Ignatova.jpg, 2072×1381, CC BY-SA 2.0,
  OneCoin Corporation. Second portrait (L2 "Cryptoqueen").
- `fbi_poster.jpg` — Ruja Ignatova FBI.jpg, 1753×1108, PUBLIC DOMAIN (FBI).
  Ten Most Wanted poster (L8 punch).
- `office.jpg` — OneCoin office in Sofia, Bulgaria.jpg, 1429×2000,
  CC BY-SA 3.0, Ronny Martin Jansson (RMJJRM). L3 launch.
- `wembley.jpg` — Wembley Arena.jpg, 1280×768, CC BY 2.5, Pmsphoto. L4.
- `wembley_crowd.jpg` — Kiss - Wembley Arena London fin 1997.jpg,
  1734×1170, CC BY-SA 4.0, Tilly_antoine. Packed-arena interior (L4).
- `server.jpg` — BalticServers data center.jpg, 2048×1360, CC BY-SA 3.0,
  Fleshas. L5 database.
- `sofia_airport.jpg` — Sofia Airport Terminal 1 Interior.jpg, 1280×846,
  CC BY-SA 4.0, Margarita_kiril86. L6.
- `athens.jpg` — Acropolis panoramic view from Areopagus hill Athens Greece,
  cropped (310,0,1610,627), CC BY-SA 3.0, Ggia. L6 destination.
- `lisbon.jpg` — Praca do Comercio - Lisbon - Portugal.jpg, 1920×1280 thumb,
  CC BY-SA 4.0, Norbert Nagel. L7.
- `fbi_hq.jpg` — FBI Headquarters - J. Edgar Hoover Building
  (53840035941).jpg, 1920×1080 thumb, CC BY 2.0 (Flickr). L8.
- `balkans_topo.jpg` — Balkan Peninsula topographic map (English).jpg,
  1400×1278, CC BY-SA 4.0, Captain Blood / Boraczek. Board background map
  (Sofia star map-frac 0.56,0.42; Athens star 0.615,0.855).
- No free portrait for Konstantin Ignatov or Karl Sebastian Greenwood —
  name cards only, never a generated face.

Description credits (CC only, per standing rule): OneCoin Corporation
(CC BY-SA 2.0, Ruja portraits); Ronny Martin Jansson (CC BY-SA 3.0, OneCoin
office); Pmsphoto (CC BY 2.5, Wembley Arena); Tilly_antoine (CC BY-SA 4.0,
Wembley concert); Fleshas (CC BY-SA 3.0, data center); Margarita_kiril86
(CC BY-SA 4.0, Sofia Airport); Ggia (CC BY-SA 3.0, Acropolis); Norbert Nagel
(CC BY-SA 4.0, Lisbon); Captain Blood / Boraczek (CC BY-SA 4.0, Balkans map);
FBI Headquarters photo (CC BY 2.0). FBI poster is public domain — no credit.
"Charged, presumed innocent until proven guilty" note required; "$5 million
reward" is "up to $5 million".

## Safety flags (from prep STATE.md)

- Ignatova charged, never tried/convicted ("prosecutors say"). 2018 murder
  theory NOT used. Script says only "never seen again".
- No disclaimer card. No reused photo. Cards never stack. B&W by construction.

## Audit

- `audit_shorts_onecoin.py`: gates (a)–(t), 0 failures, 0 warnings
  (2026-12-07). Two-pass flow: audit → slots.json/caption_slots.json →
  make_captions.py → audit again.
- GOTCHA (1) CTA: spoken "Watch" starts 53.17, CTA_T 53.9 — the CTA
  SENTENCE (53.17–55.93) overlaps the end-card window; gate (s) accepts
  sentence overlap, does NOT shift the voice. Full-board snap moved to
  54.14 (after caption 66 ends) so no caption event straddles the snap.
- GOTCHA (2) make_captions.py: font path is repo-relative
  (`../../fonts/NotoSans-Bold.ttf`), runs locally, not on GitHub.
- FIX ROUND 2 (2026-12-07, after proof v1 pixel-verified): gate (t) as
  specified ("tags must stay fully in frame during pull-backs") was NOT
  enforced by the audit's (t), which only screens tag-vs-photo/tag
  COLLISIONS. A typed-text containment check (tagtext.py, now folded into
  the audit as (t-contain)) found 114 clipped samples across 7 tags:
  worst ONECOIN LAUNCHED ("N LAUNCHED_" at 13.0s, confirmed in pixels),
  THREE MILLION INVESTORS, NUMBERS IN A DATABASE, NEVER SEEN AGAIN,
  LISBON — EMPTY SEAT ("EAT" off-frame at 41.5s, confirmed in pixels),
  PACKED ARENAS, FOUR BILLION DOLLARS (fading). Root cause: tags lived a
  fixed t0+4.0s while the camera glided away from the punch after ~1s,
  and the tag bar is screen-fixed width while its photo slides. Fix:
  (a) per-tag `die` (6th TAGS element; default t0+4.0) = type_end + 0.7s
  read + 0.5s fade — FOUR BILLION 2.11, RUJA 6.91, ONECOIN 11.97,
  PACKED 16.42, THREE MILLION 18.03, NUMBERS 25.62, NEVER 38.23,
  LISBON 41.07, THE FBI 47.62, TEN MOST WANTED 49.13 (CRYPTOQUEEN
  default — its tag falls below frame at cluster, invisible, no clip);
  (b) camera holds the punch until the tag dies, then moves — office
  hold to 11.97, crowd hold to 18.03, server hold to 25.62 (25.5
  intermediate glide key dropped), athens hold to 37.73 with L7
  cluster arriving 38.23 (was 37.53), lisbon hold to 41.07;
  (c) tag_screen_box CLAMPS a partly-in-frame tag box into the frame
  (safety net; fully-off-frame stays None); (d) audit gains (t-contain).
  Audit after fix: 0 failures, 0 warnings (audit7), captions rebuilt
  (70 events, S1 45 / S3 9 / S2 7 / S6 3 / S5 2 / S12 2 / S8 1 / S16 1).
- RGB SPLIT at stamp slams is DELIBERATE (engine: shake 0.35s + RGB
  split 0.2s after each SHAKE_TIME) — the fringing seen at 42.0s in
  proof v1 is the GUILTY slam effect, not an encode defect.
- Camera: long glides replaced by hold + 0.1s snaps at 7.38, 15.78, 32.10,
  35.27, 47.25, 50.46, 54.14 (glides swept photos through caption bands and
  crossed red voids). L6 cluster cy 2100 so the S1 caption band falls in the
  B→C row gap. $4B bar delayed to 0.4 (hook tag sweeps through y 1000
  mid-whip). GUILTY + 20 YEARS stamps carry red into the bottom region
  (42–46s), where the rope network has no early coverage.

## Render / join

- Proof: one dispatch, full 0–1737 (`render-kaz-shorts-onecoin.yml`).
- Full: 3-chunk matrix, 579 frames each (0–579, 579–1158, 1158–1737)
  (`render-kaz-shorts-onecoin-full.yml`).
- Join: concat `-an`, amix voice+SFX, loudnorm −15, burn
  `onecoin-short-captions.ass`, CRF-30
  (`join-kaz-shorts-onecoin.yml`). Artifacts `shorts-onecoin-final` +
  `shorts-onecoin-master`. Target: 1,737 frames, <100MB.
