# SPARTACUS — BEAT LIST v2 (film plan for the board)

Film: voice 674.74s → DUR 674.74s = **20,242 frames** (8 chunks: 2531x2 + 2530x6).
NO warning/disclaimer cards (user rule 2026-11-28) — the video starts straight into the story.
Chapters (5):
(0.00, "THE SLAVE", "CAPUA · 73 BC"),
(163.59, "THE ARMY", "VESUVIUS · 73 BC"),
(301.70, "THE MARCH NORTH", "72 BC"),
(351.06, "CRASSUS", "ROME · 71 BC"),
(499.81, "THE END", "THE SILARUS · 71 BC").
Reveal 651.08 (L40 first card), title 669.74 ("SPARTACUS:" / "THE SLAVE WHO SCARED" / "ROME TO DEATH").
Thesis paper = L40 card ("SPARTACUS: / THE SLAVE WHO SCARED / ROME TO DEATH").
KILLED stamps: 4 — all on PLACE photos only; no body photo anywhere:
- Stamp 1: vesuvius.jpg (landed 119.47), slamming at 170.28 (L11, the moment the narration says Spartacus was killing Cossinius).
- Stamp 2: spartacus_map.png (landed 240.93), slamming at 276.01 (L17, the moment the narration says Crixus was killed at Mount Garganus). PROOF-CHECK: verify the stamp reads legibly on the map in the proof frames.
- Stamp 3: sele_river.jpg (landed 503.37), slamming at 525.91 (L32, the moment the narration says Spartacus was killed on the Silarus). The L33 battle deaths share this stamp — same battle, same river.
- Stamp 4: appian_way.jpg (landed 559.16), slamming at 564.63 (L34, the moment the narration says travellers would pass a line of crosses — the 6,000 crucified).

## v2 rework (user rules 2026-11-28 ~23:37 PST)
Cards: 90 (42 photos, 48 papers) — 26 new photo cards, 17 redundant second papers dropped (their text is carried by the narration, their subject by a photo). Board 10700x6000, columns x = 2600 + 750*k, 120px gaps, 0 overlaps (audit §card_specs_v2.py). Photos are 560 world wide.
Camera-time photo-led share 83.4% (gate >=70%, target >=72% — measured in code, make_gen + audit gate 27). Every line L01-L40 has >=1 photo AND >=1 paper. A photo is in frame in every 1s sample from the first photo landing (9.87) to REVEAL_T (audit gate 26).
Camera: photo keys tight (1.50); paper keys wide (adaptive zoom, midpoint of paper + nearest landed photo); return key 2.5s after each paper key, tight on that photo; wide holds (0.65) every 8th card centred on the card — the dressed board; hold-bridges keep the camera on the old card until 0.5s before the next key (no bare-board pans); close-pair delay (a card landing <1.0s after the previous one and >800 away arrives 1.0s late — falzarego_snow 459.89 → key 460.89).
Typewriter tags: 32 (24 v1-mapped + 8 new), MONO 44, typing 14 chars/s, life 10s, cursor blinks 5s. 7 offsets flipped above the anchor so the box stays in frame at t0+0.4 (THE WRITERS DISAGREE, MORE LIKE A GREEK, SEVENTY THOUSAND MEN, THIRTY THOUSAND, MOUNT GARGANUS, CRASSUS, EIGHT LEGIONS).
Map card: spartacus_map.png (the war according to Appian) at L15. Pins from the map file itself: Mutina top, Rome left-centre, Metapontum and Thurii bottom-right; legend 1 Gellius defeats Crixus, 2 Spartacus defeats Lentulus, 3 Spartacus defeats Gellius, 4 Spartacus defeats the combined consular legions.

## Year cards (Kaz YEAR_CARD — big bold serif year overlays, SERIF 190, dim 45%, 2.6s)
Every calendar year the narration mentions gets a bold year card at the spoken moment. Non-years excluded: "seventy men", "seventy thousand", "152 years" (a duration), "two thousand years later", "ten years later", "within two years".
- 73 BC at 0.39 (L1, "seventy-three") — covered by chapter card 1 ("CAPUA · 73 BC", active 0.0–3.2s).
- 73 BC at 89.38 (L6) — YEAR_CARD overlay.
- 73–72 BC at 215.98 (L14, "seventy-three"; "seventy-two" follows at 216.63) — YEAR_CARD overlay "73-72 BC".
- 72 BC at 234.76 (L15) — YEAR_CARD overlay.
- 71 BC at 370.07 (L23) — YEAR_CARD overlay.
- 71 BC at 500.37 (L31) — covered by chapter card 5 ("THE SILARUS · 71 BC", active 499.81–502.81s).
- 70 BC at 586.86 (L36, "seventy" + "BC" at 587.28) — YEAR_CARD overlay.

## L01 (f 0.00–16.90)
-    7.64 PAPER [A SLAVE SCARED / ROME TO DEATH]  (2600,425.0) 600x350
-    9.87 PHOTO [foyatier_spartacus]  (2600,1218.0) 560x996

## L02 (f 17.27–30.65)
-   21.28 PHOTO [borghese_scene]  (2600,1941.0) 560x210
-   26.69 PAPER [SEVENTY MEN / KITCHEN KNIVES]  (2600,2341.0) 600x350

## L03 (f 31.00–51.00)
-   31.77 PHOTO [thrace_map]  (2600,2852.0) 560x432
-   36.28 PAPER [WHO WAS HE? / THE WRITERS DISAGREE]  (2600,3363.0) 600x350

## L04 (f 51.38–69.10)
-   53.71 PAPER [SOLDIER · DESERTER / ROBBER]  (2600,3833.0) 600x350
-   63.24 PHOTO [ludus_magnus]  (2600,4314.0) 560x372

## L05 (f 69.44–87.22)
-   69.44 PHOTO [plutarch_delphi]  (2600,4919.0) 560x598
-   77.70 PAPER [MORE LIKE A GREEK / THAN A THRACIAN]  (2600,5513.0) 600x350

## L06 (f 87.60–103.10)
-   88.13 PHOTO [capua_amphitheatre]  (3350,436.0) 560x372
-   96.49 PAPER [TWO HUNDRED PLOTTED / SEVENTY ESCAPED]  (3350,917.0) 600x350

## L07 (f 103.44–117.23)
-  107.49 PHOTO [dying_gaul]  (3350,1584.5) 560x745
-  108.10 PAPER [SPARTACUS · CRIXUS / OENOMAUS]  (3350,2252.0) 600x350
-  113.21 PHOTO [gladius]  (3350,2827.0) 560x560

## L08 (f 117.59–131.03)
-  119.47 PHOTO [vesuvius]  (3350,3413.5) 560x373
-  128.14 PAPER [BURIED POMPEII / 152 YEARS LATER]  (3350,3895.0) 600x350

## L09 (f 131.44–146.72)
-  134.01 PHOTO [forum]  (3350,4344.0) 560x308
-  140.14 PAPER [THREE THOUSAND / MILITIAMEN]  (3350,4793.0) 600x350

## L10 (f 147.07–163.19)
-  152.63 PAPER [LADDERS OF / WILD VINES]  (3350,5263.0) 600x350
-  157.52 PHOTO [vesuvius_crater]  (4100,670.5) 560x841

## L11 (f 163.59–181.25)
-  164.18 PHOTO [trajan_legion]  (4100,1427.0) 560x432
-  166.42 PAPER [VARINIUS BEATEN / AGAIN AND AGAIN]  (4100,1938.0) 600x350
-  175.15 PAPER [HIS HORSE / HIS RODS AND AXES]  (4100,2408.0) 600x350

## L12 (f 181.63–198.78)
-  192.71 PHOTO [trajan_battle]  (4100,2860.5) 560x315
-  193.31 PAPER [SEVENTY THOUSAND / MEN]  (4100,3313.0) 600x350
-  198.18 PAPER [THE NUMBERS / ARE INFLATED]  (4100,3783.0) 600x350

## L13 (f 199.13–215.00)
-  202.62 PHOTO [gladiator_helmet]  (4100,4451.5) 560x747
-  206.81 PAPER [NO GOLD, NO SILVER / ONLY IRON AND BRASS]  (4100,5120.0) 600x350

## L14 (f 215.38–233.86)
-  220.21 PAPER [NOLA · NUCERIA / THURII · METAPONTUM]  (4850,425.0) 600x350
-  222.70 PHOTO [metaponto]  (4850,904.5) 560x369

## L15 (f 234.22–252.22)
-  240.93 PHOTO [spartacus_map]  (4850,1548.0) 560x678
-  247.45 PAPER [THIRTY THOUSAND / BREAK AWAY]  (4850,2182.0) 600x350

## L16 (f 252.60–268.22)
-  253.43 PAPER [WHY DID THEY SPLIT? / THE WRITERS DISAGREE]  (4850,2652.0) 600x350
-  260.75 PHOTO [alps]  (4850,3134.0) 560x374

## L17 (f 268.60–285.38)
-  274.06 PAPER [MOUNT GARGANUS / 72 BC]  (4850,3616.0) 600x350
-  274.85 PHOTO [gargano_coast]  (4850,4121.0) 560x420

## L18 (f 285.77–301.32)
-  292.91 PAPER [THREE HUNDRED PRISONERS / MADE TO FIGHT]  (4850,4626.0) 600x350
-  296.58 PHOTO [gladiator_mosaic]  (4850,5107.5) 560x373

## L19 (f 301.70–316.45)
-  306.40 PAPER [LENTULUS BROKEN]  (5600,425.0) 600x350
-  312.86 PHOTO [appian_road]  (5600,1092.0) 560x744

## L20 (f 316.83–332.89)
-  322.36 PAPER [CASSIUS BARELY / ESCAPED]  (5600,1759.0) 600x350
-  325.33 PHOTO [modena]  (5600,2264.0) 560x420

## L21 (f 333.26–350.72)
-  335.28 PAPER [THE ARMY / TURNED BACK]  (5600,2769.0) 600x350
-  342.49 PHOTO [colosseum]  (5600,3265.0) 560x402
-  346.05 PAPER [MARCH ON ROME? / OR ESCAPE?]  (5600,3761.0) 600x350

## L22 (f 351.06–368.43)
-  354.01 PHOTO [crassus]  (5600,4478.5) 560x845
-  355.10 PAPER [THE RICHEST MAN / IN ROME]  (5600,5196.0) 600x350

## L23 (f 368.77–387.25)
-  369.53 PHOTO [sulla]  (6350,670.0) 560x840
-  371.37 PAPER [EIGHT LEGIONS]  (6350,1385.0) 600x350
-  381.72 PAPER [DECIMATION / ONE MAN IN TEN]  (6350,1855.0) 600x350

## L24 (f 387.62–405.86)
-  387.93 PHOTO [curia_julia]  (6350,2523.5) 560x747
-  388.58 PAPER [DID IT REALLY HAPPEN? / PLUTARCH ONLY]  (6350,3192.0) 600x350
-  403.59 PAPER [AFRAID OF HIM / BEFORE THEY FOUGHT]  (6350,3662.0) 600x350

## L25 (f 406.23–422.14)
-  409.14 PHOTO [reggio]  (6350,4137.5) 560x361
-  414.36 PAPER [TWO THOUSAND MEN / FOR SICILY]  (6350,4613.0) 600x350
-  416.10 PHOTO [etna]  (6350,5094.5) 560x373

## L26 (f 422.51–435.71)
-  422.59 PAPER [THE PIRATES TOOK / THE MONEY]  (7100,425.0) 600x350
-  427.80 PHOTO [messina_strait]  (7100,930.0) 560x420

## L27 (f 436.08–452.64)
-  442.56 PAPER [A DITCH / 300 FURLONGS]  (7100,1435.0) 600x350
-  444.31 PAPER [FIFTEEN FEET WIDE / FIFTEEN FEET DEEP]  (7100,1905.0) 600x350
-  448.26 PHOTO [messina_strait]  (7100,2410.0) 560x420

## L28 (f 452.99–468.20)
-  459.46 PAPER [A SNOWY / WINTER NIGHT]  (7100,2915.0) 600x350
-  459.89 PHOTO [falzarego_snow]  (4100,5569.5) 560x309

## L29 (f 468.55–484.57)
-  471.91 PAPER [GANNICUS AND CASTUS / SPLIT OFF]  (7100,3385.0) 600x350
-  476.70 PHOTO [paestum_athena]  (7100,3861.5) 560x363

## L30 (f 484.91–499.42)
-  486.21 PHOTO [pompey]  (7100,4568.5) 560x811
-  496.13 PAPER [FINISH IT BEFORE / POMPEY ARRIVES]  (7100,5269.0) 600x350

## L31 (f 499.81–517.00)
-  503.37 PHOTO [sele_river]  (7850,460.0) 560x420
-  512.16 PAPER [HE KILLED HIS OWN HORSE]  (7850,965.0) 600x350

## L32 (f 517.36–534.82)
-  521.86 PAPER [WOUNDED IN THE LEG / FIGHTING ON HIS KNEES]  (7850,1435.0) 600x350
-  529.52 PHOTO [paestum_hera]  (4850,5579.5) 560x331
-  530.58 PAPER [HIS BODY / WAS NEVER FOUND]  (7850,1905.0) 600x350

## L33 (f 535.17–551.72)
-  535.79 PHOTO [trajan_111]  (7850,2386.5) 560x373
-  537.69 PAPER [TENS OF THOUSANDS? / OR FIVE TO TEN]  (7850,2868.0) 600x350

## L34 (f 552.06–568.26)
-  557.15 PAPER [SIX THOUSAND / CRUCIFIED]  (7850,3338.0) 600x350
-  559.16 PHOTO [appian_way]  (7850,3813.5) 560x361

## L35 (f 568.63–583.48)
-  569.20 PHOTO [pompey]  (7850,4519.5) 560x811
-  571.06 PAPER [FIVE THOUSAND / FUGITIVES]  (7850,5220.0) 600x350

## L36 (f 583.83–601.01)
-  586.86 PAPER [CONSULS TOGETHER / 70 BC]  (8600,425.0) 600x350
-  595.03 PHOTO [triumvirate]  (8600,906.5) 560x373

## L37 (f 601.35–618.87)
-  601.78 PAPER [ROME HAD WON]  (8600,1388.0) 600x350
-  607.59 PHOTO [slave_collar]  (8600,2067.5) 560x769

## L38 (f 619.22–635.74)
-  619.70 PHOTO [kazanlak]  (8600,2758.5) 560x373
-  621.74 PAPER [NO WRITINGS / NO STATUES OF HIS OWN]  (8600,3240.0) 600x350

## L39 (f 636.08–650.72)
-  636.66 PAPER [THE ANCIENT WRITERS' / NUMBERS]  (8600,3710.0) 600x350
-  648.71 PHOTO [pompeii_ruins]  (8600,4191.5) 560x373

## L40 (f 651.08–672.72)
-  651.08 PHOTO [foyatier_spartacus]  (8600,4996.0) 560x996
-  669.81 PAPER [WE REMEMBER / THE SLAVE]  (9350,425.0) 600x350
-  671.17 PAPER [SPARTACUS: / THE SLAVE WHO SCARED / ROME TO DEATH]  (9350,895.0) 600x350
