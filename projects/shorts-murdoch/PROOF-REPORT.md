# Rupert Murdoch short (#48 of 51) — PROOF REPORT

Build agent, 2026-12-08. Branch `shorts-murdoch`, main registered.

## Delivered file

- `rupert-murdoch-short.mp4` — GitHub artifact `shorts-rupert-murdoch-final`
  from join run **47990155192** (full render run 47989498930, 3 chunks).
- sha256 `fa09760cb1ae021270ab9c10086eb60bcc2c25d70c73336aa34adb441fce825c`
- 5,649,167 bytes (<100 MB), 1080×1920, 30 fps, **1,743 frames exact**,
  58.10 s (45–59 s).
- Audio (measured, not assumed): mean_volume **−16.3 dB**, max_volume
  **−1.1 dB** — real audio, not silent. Voice (prep take, md5
  68862832f90be666983a34645cbc2066) + SFX bed mixed (`amix`, loudnorm I=−15).
  SFX bed confirmed present in the delivered mix by correlation:
  delivered-vs-voice 0.9611, voice-removed residual vs sfx_bed **0.8456**.
  Bed = 208 typewriter clicks (14 tags), 2 stamp thuds, 15 rope-draw
  scratches. No music bed.

## Audit (before any render)

- `audit_shorts_murdoch.py`, gates (a)–(t): **0 failures, 0 warnings**.
- Photo-led 99.1% of runtime. 10 unique photos, 5 papers, 14 tags, 15 ropes,
  10 ovals, 2 stamps. 77 caption events, max rendered width 935 px
  (limit 940), 0 events out of 0.1–2.5 s, 0 internal gaps >0.4 s.
- CTA title "RUPERT MURDOCH" 997 px, margins 42 px (limit 1000/40);
  sub1 624 px, sub2 839 px.

## Pixel proof (proof render, board only)

- Proof v01 (run 47985605933, sha256
  a8f524b02a8dacbc4e1ceb108b819c9ca652ed790ce5dcce7abaf38b17a75801):
  hook @1.0 s (WEF portrait ~700 px wide, red oval, hook tag typing);
  1931 year card @6.8 s (big bold over Melbourne photo); map view @27.3 s
  (world map visible, grey continents on dark board); CLOSED 2011 stamp
  @37.0 s (fully in frame, rightmost red px x=883); SETTLED stamp @46.6 s
  (fully readable); L9 cluster @51.8 s (all photos fully in frame, ropes +
  ovals); camera motion measured (hook hold 1.0→2.0 mean|diff| 6.91, L3
  hold 1.68, end card 6.26); B&W (channel spread 2.25–8.12, red in every
  frame).
- **1 defect in v01:** on the full-board end card (@54.5 s, @55.5 s) the
  settlement paper P3 sat directly behind CTA sub2 "WATCH THE FULL STORY
  ON THE CHANNEL" — white typewriter text on cream paper, "STORY" washed
  out, "CHANNEL" crossed by the fox_ticker card + CLOSED 2011 stamp.
  Fix: P3 (1800,3300) → (1800,4300); re-audit 0/0.
- Proof v02 (run 47987434401, sha256
  3055885ef6414a0104c0783f4f4bb2ee5d8e3de47887a318c33f211a50b94219):
  CTA verified fixed in pixels @54.5 s — both subtitle lines fully
  readable on clean dark board; L9 cluster @51.8 s re-checked (P3 readable,
  no photo overlap). **Proof clean, 0 defects.**

## Final verification (delivered file, captions burned in)

- Frames/duration/resolution/audio as above (all measured with ffprobe /
  volumedetect on the downloaded artifact).
- Captions in pixels: @6.0 s "thirty-one in", @35.0 s "of a murdered",
  @53.0 s "owned the news", @54.5 s "Watch the full" — all big white
  Noto Sans Bold with black outline, fully readable, matching the narration
  at those moments.
- CTA subtitle fully readable end to end @54.5 s in the final (title,
  sub1, sub2 all clean on dark board; caption "Watch the full" also
  readable over the papers below, kept legible by its black outline).
- Tag containment at pull-back: @53.0 s "BECAME THE NEWS_" fully in frame
  below the murdoch2015 punch while the camera pulls back to the full
  board (map + fleet street visible in the pull-back).
- Safety: no KILLED stamps; "SETTLED" stamp/tag only (Dominion settled, no
  admission of liability); Milly Dowler handled as place/document only
  (Wapping building + Shankbone portrait, no photo of her, no distress
  imagery); no generated face of a real person; no disclaimer card;
  no reused photo.

## Known cosmetic notes (not defects)

- During tight punches, off-subject middle-column papers can be cut at the
  frame edge (e.g. P1/P2 slivers at the right edge @46.6 s) — background
  only; the punched subject is always fully in frame. Same behaviour as
  the OneCoin template.
- On the end card the CTA title's final "H" crosses the dark edge of the
  rinaldi portrait — red on dark suit, fully readable.
- Fleet Street photo is a modern view of the street, not a 1969 photo
  (noted in BUILD-NOTES.md).

## Photo credits (CC only, for the description)

Monika Flueckiger (CC BY-SA 2.0, WEF 2009 portrait); Simon Carey
(CC BY-SA 2.0, Fleet Street); Coolcaesar (CC BY-SA 4.0, Fox studio
entrance); Eva Rinaldi (CC BY-SA 2.0, Murdoch portrait); David Shankbone
(CC BY 2.0, Murdoch 2011); Roger Jones (CC BY-SA 2.0, Wapping building);
James Mitchell (CC BY-SA 2.0, Fox News ticker); Canadian Film Centre
(CC BY 2.0, Lachlan Murdoch); Hudson Institute (CC BY 2.0, Murdoch 2015).
Melbourne 1935 (CC0) and the world map (CC0) get no credit.
