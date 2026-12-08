# Rupert Murdoch short (#48 of 51) — BUILD NOTES

Build agent, 2026-12-07. PREP DONE by the prep agent (STATE.md +
BEAT-NOTES.md in this dir); voice REUSED, never regenerated.

## Film

- 1080×1920, 30 fps, DUR 58.1s = 1,743 frames. Voice 56.06s (Kokoro am_liam,
  prep voice.wav md5 68862832f90be666983a34645cbc2066 — DO NOT regenerate).
- 10 photos, each once; world_map is the feathered background map, not a card.
- Six YEAR_CARDs (1931 at 5.18, 1969 at 11.65, 1985 at 17.89, 1996 at 24.49,
  2011 at 31.84, 2023 at 38.52), two stamps (CLOSED 2011 on Wapping, 36.69;
  SETTLED on the Fox News ticker card, 43.49), no red bars, no route line.
- 14 tags, 15 ropes, 10 ovals. Map view at L5 ("three continents", z=0.60,
  map fills 22.5% of the frame).
- Captions: 77 events, Noto Sans Bold 100, max width 935px (limit 940);
  slots 60× S1, 10× S2, 3× S12, 2× S14, 1× S8, 1× S6.
- SFX bed: 208 typewriter clicks (14 tags), 2 stamp thuds, 15 rope-draw
  scratches. No music bed.

## Photo inventory (licences verified 2026-12-07 via Wikimedia Commons API)

- `murdoch_wef2009.jpg` — Murdoch at World Economic Forum 2009.jpg,
  3005×4096 (1920px thumb used), CC BY-SA 2.0, Monika Flueckiger.
  Hub + hook portrait (L1, re-punched L2 "Rupert").
- `melbourne1935.jpg` — Bourke Street, Melbourne in 1935.tif,
  1922×1328, CC0, State Library of Victoria. L2 place.
- `fleet_street.jpg` — Fleet Street - geograph.org.uk - 1118264.jpg,
  466×640, CC BY-SA 2.0, Simon Carey. L3 place (modern Fleet Street view,
  the newspaper district — not a 1969 photo).
- `fox_entrance.jpg` — Foxstudiosentrance.jpg, 2262×1659, CC BY-SA 4.0,
  Coolcaesar. L4 Fox studio (punched twice: "Twentieth" 20.55, "Fox" 25.95).
- `murdoch_rinaldi.jpg` — Rupert Murdoch - Flickr - Eva Rinaldi Celebrity
  and Live Music Photographer.jpg, 1013×1351, CC BY-SA 2.0, Eva Rinaldi.
  L5 portrait ("three continents").
- `murdoch_shankbone2011.jpg` — Rupert Murdoch 2011 Shankbone 3
  (5663630358).jpg, 2848×4288, CC BY 2.0, David Shankbone. L6 portrait.
- `wapping.jpg` — News International Building, Wapping - geograph.org.uk -
  2478979.jpg, 1280×791, CC BY-SA 2.0, Roger Jones. L6 place (+ CLOSED 2011).
- `fox_ticker.jpg` — Fox News Ticker (2989782731).jpg, 1536×2048,
  CC BY-SA 2.0, James Mitchell. L7 (+ SETTLED, $787.5M tag).
- `lachlan2018.jpg` — Lachlan Murdoch at the 2018 CFC Annual BBQ Fundraiser
  (43880798324).jpg, 774×1101, CC BY 2.0, Canadian Film Centre. L8.
- `murdoch2015.jpg` — Rupert Murdoch 2015.png, 776×651, CC BY 2.0,
  Hudson Institute. L9 closing portrait.
- `world_map.png` — Blank world map Robinson projection.svg, 2048×1039,
  CC0, Justinkunimune. Board background map. PROCESSED DERIVATIVE: the
  Commons file is grey land on a WHITE ocean; the shipped asset repaints
  ocean pixels to board colour so the map reads as grey continents on the
  dark board instead of a white slab.
- No free portrait for Prudence / Elisabeth / James Murdoch — trust paper
  only, never a generated face.

Description credits (CC only, per standing rule): Monika Flueckiger
(CC BY-SA 2.0, WEF 2009 portrait); Simon Carey (CC BY-SA 2.0, Fleet Street);
Coolcaesar (CC BY-SA 4.0, Fox studio entrance); Eva Rinaldi (CC BY-SA 2.0,
Murdoch portrait); David Shankbone (CC BY 2.0, Murdoch 2011); Roger Jones
(CC BY-SA 2.0, Wapping building); James Mitchell (CC BY-SA 2.0, Fox News
ticker); Canadian Film Centre (CC BY 2.0, Lachlan Murdoch); Hudson Institute
(CC BY 2.0, Murdoch 2015). Melbourne 1935 (CC0) and the world map (CC0) get
no credit.

## Safety flags (from prep STATE.md)

- LIVING PERSON: script asserts only admitted/settled/documented facts.
  Phone hacking = admitted liability / settlements, Murdoch himself was
  never charged — no "guilty" stamp anywhere. Dominion = settlement, NO
  admission of liability by Fox — stamp/tag say "SETTLED", never "guilty".
- Milly Dowler (L6): NO photo, no body, no distress imagery — place/document
  treatment only (Wapping building + Shankbone portrait). NO KILLED stamps
  anywhere in this short.
- No free footage clip; none added. No disclaimer card. No reused photo.
  Cards never stack. B&W by construction.

## Audit

- `audit_shorts_murdoch.py`: gates (a)–(t), 0 failures, 0 warnings.
  Photo-led 99.1% of runtime. CTA title "RUPERT MURDOCH" 997px, margins
  42px (limit 1000/40 — tight but deterministic, same font file).
- Audit fix rounds (all in code, re-audited to 0/0):
  1. (h) year cards vs papers: middle-column papers sit LOW (P1 4600,
     P2 4900, P4 5200) so they stay below the year-card band (screen y
     420-680) at every cluster cy; P3 ($787.5M) appears at 41.13
     ("hundred"), after the 2023 year card ends (41.02).
  2. (l) no red at 48.5s: the wapping->lachlan rope + Row D cross-link now
     draw at "stepped" (46.33), not at the Lachlan punch (48.78).
  3. (f) Row B photos cut at the top edge of the L8/L9 cluster: cluster cy
     4700 -> 4400 for the 51.15/52.0 keys (L7 cluster stays 4700 — the 2023
     year card needs P3 below its band there).
  4. (t) four captions straddled camera glides with NO free slot: the
     glides became 0.1s snaps landing exactly on event boundaries
     (10.41->10.51, 27.62->27.72, 38.68->38.78, 51.05->51.15, 52.0->52.17),
     so every caption event sees only static framings.
  5. F_SAMPLES 25.0 -> 24.8 and 10.0 -> 10.8 (mid-whip moments are not
     hold frames).

## Proof v01 (run 47985605933, 1,743f, 58.10s, 5.5MB) — 1 defect

- Pixel-verified: hook @1.0s (WEF portrait ~700px wide, red oval, hook tag
  typing), 1931 year card @6.8s (big bold, over Melbourne photo), map view
  @27.3s (world map visible, grey on dark board), CLOSED 2011 stamp @37.0s
  (fully in frame, rightmost red px x=883), SETTLED stamp @46.6s (fully
  readable), L9 cluster @51.8s (all photos fully in frame, ropes + ovals),
  camera motion measured (hook hold 1.0->2.0 mean|diff| 6.91, L3 hold 1.68,
  end card 6.26), B&W (channel spread 2.25-8.12, red in every frame).
- DEFECT: on the full-board end card (@54.5s and @55.5s) the settlement
  paper P3 sat directly behind CTA sub2 "WATCH THE FULL STORY ON THE
  CHANNEL" — white typewriter text on cream paper, "STORY" washed out and
  "CHANNEL" crossed by the fox_ticker card + CLOSED 2011 stamp. FIX: P3
  (1800,3300) -> (1800,4300) in board_engine.py + PAPER_CENTRES in the
  audit; re-audited 0 failures, 0 warnings. Re-prove as proof v02.

## Proof v02 (run 47987434401, 1,743f, 58.10s, 5,502,005 B,
sha256 3055885ef6414a0104c0783f4f4bb2ee5d8e3de47887a318c33f211a50b94219)

- CTA FIXED, verified in pixels @54.5s: "WATCH THE FULL STORY ON THE
  CHANNEL" reads fully on clean dark board, both lines; title + sub1 clean.
  P3 now sits at screen y~1250-1330 on the end card, clear of the CTA.
- L9 cluster @51.8s re-checked: P3 readable at screen y~880-960, no photo
  overlap; all photos fully in frame, ropes + ovals + both stamps visible.
- PROOF CLEAN — 0 defects. Full render dispatched next.

## Full render + join (2026-12-08)

- Full render run 47989498930: chunks 0/1/2 all success (581f each).
- Join run 47990155192: success. `rupert-murdoch-short.mp4`, sha256
  fa09760cb1ae021270ab9c10086eb60bcc2c25d70c73336aa34adb441fce825c,
  5,649,167 B, 1080x1920, 30fps, 1,743f exact, 58.10s.
- Audio measured: mean −16.3 dB, max −1.1 dB (loudnorm −15). SFX bed
  confirmed in the delivered mix by correlation (residual vs bed 0.8456).
- Final pixel checks (captions burned): "thirty-one in" @6.0s,
  "of a murdered" @35.0s, "owned the news" @53.0s, "Watch the full" @54.5s;
  CTA subtitle fully readable end to end @54.5s; "BECAME THE NEWS_" tag
  fully contained @53.0s during the pull-back. PROOF-REPORT.md in this dir.
- DELIVERED. Artifact: `shorts-rupert-murdoch-final` (join run
  47990155192); master: `shorts-rupert-murdoch-master`.

## Render / join

- Proof: one dispatch, full 0–1743 (`render-kaz-shorts-rupert-murdoch.yml`).
- Full: 3-chunk matrix, 581 frames each (0–581, 581–1162, 1162–1743)
  (`render-kaz-shorts-rupert-murdoch-full.yml`).
- Join: concat `-an`, amix voice+SFX, loudnorm −15, burn
  `murdoch-short-captions.ass`, CRF-30
  (`join-kaz-shorts-rupert-murdoch.yml`). Artifacts
  `shorts-rupert-murdoch-final` + `shorts-rupert-murdoch-master`.
  Target: 1,743 frames, <100MB.
