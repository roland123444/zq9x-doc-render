# BEAT-LIST — Lincoln (Kaz board build)

Every beat of "What REALLY Happened to Abraham Lincoln? They Tried to KIDNAP
Him First" mapped to the board world. Film time is seconds + frames (30 fps,
DUR 679.47 s = 20,384 frames). ALL times are FILM times = voice time + 5.0
(5.0 s disclaimer prepends the narration). All word times are exact starts
from `voice/words.json` (2,448 words). Cards appear at their `t0` (card
drop-in, back-out settle 0.45 s); marks draw ON the trigger word in 8-15
frames. Board positions are world coords on the 5000x4100 surface.

## BLACK AND WHITE — BY CONSTRUCTION (user rule, measured)

Do NOT trust the ASSETS.md B&W labels: the parent measured all 38 source
files (2000 random pixels each, channel spread > 12 = colour) and **18 of 38
still carry colour** — appomattox, atzerodt, booth (sepia-toned scan, max
spread 46), booth_capture, booth_diary, campbell_hospital, dc_map_1865,
dc_map_1865_defenses, derringer (slight), funeral_train, hanging_1865,
lincoln_funeral_springfield (max spread 254), lincoln_inauguration (slight),
lincoln_young, playbill, reward_poster, trial, us_map_1864. The other 20
measure true grayscale. Grayscale is therefore BY CONSTRUCTION in
`board_engine.py`, not per-card opt-in and not per-image label checks:

- `make_card()` converts EVERY image unconditionally:
  `im.convert("L").convert("RGB")`. The sepia branch is GONE — there is no
  flag, parameter or code path that can produce a colour photo. (Audit grep:
  `convert("L")` in `make_card`; `sepia` appears only in prose comments.)
- `build_bg()` converts BOTH maps with `.convert("L")` unconditionally via
  `_gray_map()` (`us_map_1864`, `dc_map_1865`). R == G == B after conversion,
  so RGB/BGR channel order is moot.
- Red marks/pins/strings/stamps and the cream paper stay — red is
  annotation, not a photo. Proof frames must pixel-check ~0 channel spread
  outside red-mark pixels; any colour in a proof frame fails the audit.

## Chapter regions (world coords)

| Chapter | Region (x, y) | Surface |
|---|---|---|
| 1 THE DEMAND (L01-06) | 150-2650, 150-1950 | Map Board (US 1864 map at 550,380 size 1500x1330, GRAYSCALE) |
| 2 THE PLOT (L07-13) | 2750-4850, 150-1950 | Paper Press (cream grid paper panel) |
| 3 THE WAYS (L14-22) | 150-1650, 2050-3950 | Map Board 2 (DC 1865 map panel at 200,2150 size 1400x1150, GRAYSCALE) + road route |
| 4 THE NIGHT (L23-33) | 1750-3350, 2050-3950 | Scrapbook Dossier (charcoal board) |
| 5 MANHUNT+TRIAL (L34-40) | 3450-4850, 2050-3950 | Digital Coda (black board + cream rules) |

Map placement note: the Colton US map source is 3000x2659 (aspect 1.13), so
the brief's 1800x1013 placement would squash it 36% vertically. It is pasted
at natural aspect, 1500x1330 — no distortion. Washington/Richmond pins are
estimated off the Colton sheet (DC frac 0.810/0.398, Richmond 0.795/0.438);
the DC road points (theatre / Soldiers' Home / Campbell Hospital) are
estimated off the Mitchell sheet — all to be verified at stills.

Camera keys (`board_engine.py` `K`, 108 keys) glide between beats; the
network reveal pulls back to the whole world at 661.99-674.47. Vintage
inserts replace board frames 8893-9427 ("THE EMPTY ROAD", L19) and
13453-14044 ("THE NIGHT", L28) at splice; the board renders THROUGH both
ranges (camera keys glide underneath).

## Screen overlays

| What | Film time | Frames | Notes |
|---|---|---|---|
| DISCLAIMER | 0.0-5.0 | 0-150 | dim board + centred typewriter disclaimer (exact text below); camera sits on the title area; no narration in this window |
| CHAPTER "THE DEMAND" | 5.0-8.0 | 150-240 | serif "THE DEMAND" + mono "THE PRISONER EXCHANGE" (L01 start) |
| CHAPTER "THE PLOT" | 90.65-93.65 | 2720-2810 | "THE PLOT" / "BOOTH AND HIS SIX MEN" (L07 start) |
| CHAPTER "THE WAYS TO TAKE HIM" | 207.06-210.06 | 6212-6302 | "THE WAYS TO TAKE HIM" / "THREE PLANS, ONE ROAD" (L14 start) |
| CHAPTER "THE PIVOT" | 361.97-364.97 | 10859-10949 | "THE PIVOT" / "FROM KIDNAPPING TO MURDER" (L23 start) |
| CHAPTER "THE MANHUNT" | 554.94-557.94 | 16648-16738 | "THE MANHUNT" / "TWELVE DAYS" (L34 start) |
| THESIS | 28.94-33.41 | 868-1002 | mono "NOT WITH A GUNSHOT IN A THEATRE." struck in red, serif "WITH A KIDNAPPING." + red full stop (timings compressed — window is only 4.47 s) |
| TITLE_GLITCH | 674.47-679.47 | 20234-20384 | red serif "THE KIDNAPPING PLOT / THAT TURNED INTO MURDER" (the picked title, user 2026-11-27 ~19:03 PST), mono "ABRAHAM LINCOLN · 1809–1865", glitch slices, fade to black over the last 0.6 s |

Disclaimer text (exact, as on screen):
"DISCLAIMER — This documentary presents the events of 1864–1865 and the
disputed claims around them unfiltered, as reported in the historical record,
including contested theories. Viewer discretion is advised."

## The 40-line spine on the board

| Line | Film time (s) | Frames | Board (chapter / card centre) | Card / tag / string / circle / stamp | Trigger word + exact time |
|---|---|---|---|---|---|
| L01 | 5.00-17.07 | 150-512 | Ch 1 / Lincoln (350,900), Booth (350,1500) | photo lincoln_1865 5.00; photo booth.jpg 7.39; tag "WASHINGTON" 7.87 | "Washington" 7.87 (f236) |
| L02 | 17.42-28.24 | 523-847 | Ch 1 / demand paper (2350,750) | paper "THE DEMAND / TAKE LINCOLN / TO RICHMOND / FREE THE PRISONERS" 17.42; tag "ABRAHAM LINCOLN" 18.17; red dashed ROUTE Washington→Richmond 20.38; red circle on Richmond 20.88; tag "RICHMOND" 20.38 | "Abraham" 18.17 (f545); "Richmond" 20.38 (f611) |
| L03 | 28.94-38.41 | 868-1152 | screen | THESIS overlay 28.94-33.41 (see above) | — |
| L04 | 38.78-55.26 | 1163-1658 | Ch 1 / numbers paper (2350,1250) | paper "TENS OF THOUSANDS / IN THE PRISONS / MAN FOR MAN" 38.78; tag "THE PRISONER EXCHANGE" 44.05 | "tens of thousands" 44.05 (f1322) |
| L05 | 55.64-75.60 | 1669-2268 | Ch 1 / stopped paper (1150,1800) | paper "THE EXCHANGE WAS STOPPED" 55.64; red underline "STOPPED" 56.31 | "stopped" 56.31 (f1689) |
| L06 | 75.97-90.31 | 2279-2709 | Ch 1 / young Lincoln (2350,1700) | photo lincoln_young 75.97 (pin-size, 629x1024) | — |
| L07 | 90.65-105.07 | 2720-3152 | Ch 2 / Booth (3050,650) | photo booth.jpg 90.65 (REUSE, larger than L01); CHAPTER "THE PLOT" card 90.65-93.65; tag "JOHN WILKES BOOTH" 97.29 | "Booth" 97.29 (f2919) |
| L08 | 105.42-116.94 | 3163-3508 | Ch 2 / Booth (3050,650) | tag "A SMALL PRIVATE ARMY" 110.58 (camera holds on Booth) | "drawing room" 110.58 (f3317) |
| L09 | 117.54-142.71 | 3526-4281 | Ch 2 / cast paper (3800,650) + portraits row y1250 | paper "THE SIX MEN" cast list 117.54; tag "THE SIX MEN" 118.07; small portraits, one per name as spoken: arnold 124.28, olaughlen 125.17, john_surratt 128.03, powell 131.20, herold 134.29, atzerodt 138.50; red string Booth→each portrait at the same six times | "Arnold" 124.28 (f3728); "O'Laughlen" 125.17 (f3755); "Surratt" 128.03 (f3841); "Powell" 131.20 (f3936); "Herold" 134.29 (f4029); "Atzerodt" 138.50 (f4155) |
| L10 | 143.05-158.21 | 4292-4746 | Ch 2 / house (3050,1720), Mary (3550,1720) | photo surratt_house.jpg 143.05 (crop upper floors only — van + modern shopfront cut); photo mary_surratt.jpg 145.99 (pin-size, 400x541); tag "SURRATT BOARDING HOUSE" 144.11 (NO street number on screen — 541 H Street is the correct 1865 address; the same building is 604 H Street NW today after renumbering); tag "MARY SURRATT" 145.99 | "boarding" 144.11 (f4323); "Mary" 145.99 (f4380) |
| L11 | 158.56-175.19 | 4757-5256 | Ch 2 / theatre (4400,1720) | photo fords_theatre.jpg 162.16 (REUSE — theatre a few blocks from the house; c.1868 photo of the same building, NOT labelled with a date) | "Ford's" 162.16 (f4865) |
| L12 | 175.52-190.87 | 5266-5726 | Ch 2 / quote paper (4250,1720) | DOC_FOCUS paper "IT IS TO KIDNAP PRESIDENT LINCOLN, / AND CARRY HIM OFF TO RICHMOND!" 175.52; tag "SURRATT — 1870" 187.53 | quote "it is" 187.53 (f5626) |
| L13 | 191.21-206.69 | 5736-6201 | Ch 2 / letter paper (4500,650), diary (4720,1720) | DOC_FOCUS paper "MY LOVE IS FOR THE SOUTH ALONE..." + "BOOTH'S LETTER / 25 NOV 1864" 191.21; tag "BOOTH'S LETTER — 25 NOV 1864" 195.81; photo booth_diary.jpg 200.10 | "November" 195.81 (f5874); "South" 200.10 (f6003) |
| L14 | 207.06-220.68 | 6212-6620 | Ch 3 / DC map + theatre (400,3600) | CHAPTER "THE WAYS TO TAKE HIM" card 207.06-210.06; red dashed ROUTE on DC map theatre→Soldiers' Home→Campbell Hospital 207.06; photo fords_theatre.jpg 207.06; paper "THREE WAYS TO TAKE HIM / 1. THE THEATRE BOX / 2. THE SOLDIERS' HOME ROAD / 3. THE HOSPITAL ROAD" 207.06; photo ford_theatre_interior.jpg 214.63; red circle on Ford's Theatre 214.63 | "box" 214.63 (f6439) |
| L15 | 221.06-237.63 | 6632-7129 | Ch 3 / DC map | tag "THE SOLDIERS' HOME ROAD" 222.59 on the DC route (NO photo — no period image of the Soldiers' Home exists; see Dropped below) | "road" 222.59 (f6678) |
| L16 | 237.99-258.15 | 7140-7744 | Ch 3 / inauguration (700,3650) | photo lincoln_inauguration.jpg 237.99 (crop (1000,300,1800,1500) — Lincoln seated right-of-centre; verify at stills); paper "4 MARCH 1865 / CLOSE ENOUGH / TO TOUCH HIM" 238.13 | "fourth" 238.13 (f7144) |
| L17 | 258.52-276.51 | 7756-8295 | Ch 3 / Campbell (1250,3650) | photo campbell_hospital.jpg 258.52 (distant view, buildings small in frame); tag "CAMPBELL HOSPITAL" 265.57 | "Campbell" 265.57 (f7967) |
| L18 | 276.87-296.10 | 8306-8883 | Ch 3 / 17 March paper (900,3600) | paper "17 MARCH 1865 / THE ROAD / THE CARRIAGE / THE HANDCUFFS" 276.87 | "seventeenth" 277.01 (f8310) |
| L19 | 296.44-314.23 | 8893-9427 | Ch 3 / National Hotel paper (450,3600) | paper "THE NATIONAL HOTEL / BOOTH LIVED HERE" 296.44 (paper card INSTEAD of a photo — no image of the hotel building exists); tag "THE ROAD WAS EMPTY" 307.20; **stamp "FAILED" 311.0** on the hotel paper; **vintage insert "THE EMPTY ROAD" replaces board 296.43-314.23 (f8893-9427)** | "National" 307.20 (f9216) |
| L20 | 314.66-331.74 | 9440-9952 | Ch 3 / Booth (1550,3650) | photo booth.jpg 318.79 (REUSE — "Booth himself was living at the National Hotel") | "living" 318.79 (f9564) |
| L21 | 332.09-347.41 | 9963-10422 | Ch 3 / National Hotel paper (450,3600) | tag "SOME OF THE MEN WALKED AWAY" 332.69 (camera returns to the hotel paper) | "walked away" 332.69 (f9981) |
| L22 | 347.79-361.61 | 10434-10848 | Ch 3 / Arnold letter (1100,3620), Arnold (1550,3650) | paper "A JOB FOR AN ARMY, / NOT FOR SIX MEN" 347.79; small photo arnold.jpg 347.79 (REUSE); tag "ARNOLD'S LETTER — READ AT THE TRIAL" 354.42 | "army" 354.42 (f10633) |
| L23 | 361.97-379.40 | 10859-11382 | Ch 4 / Appomattox (2150,2400), McLean (2900,2400) | CHAPTER "THE PIVOT" card 361.97-364.97; photo appomattox.jpg 361.97 (1867 chromolithograph, NOT a photo — do not label it as one); photo mclean_house.jpg 370.47; tag "APPOMATTOX" 371.81 | "Appomattox" 371.81 (f11154) |
| L24 | 379.77-396.12 | 11393-11884 | Ch 4 / 11 April paper (2150,2950) | paper "11 APRIL 1865 / THE LAST SPEECH" 379.77; tag "THE LAST SPEECH" 394.41 | "last speech" 394.41 (f11832) |
| L25 | 396.49-412.48 | 11895-12374 | Ch 4 / kill paper (2950,2950) | paper "KILL THREE MEN / LINCOLN / SEWARD / JOHNSON / ONE NIGHT / ONE HOUR" 396.49; tag "KILL THREE MEN" 406.23 | "three" 406.23 (f12187) |
| L26 | 412.86-430.33 | 12386-12910 | Ch 4 / Seward (2100,3400), Johnson (2500,3400) | small photo seward.jpg 412.86; small photo johnson.jpg 419.56 (pre-presidency look, younger than 1865) | "Seward" 415.96 (f12479); "Johnson" 419.56 (f12587) |
| L27 | 430.68-448.09 | 12920-13443 | Ch 4 / playbill (3000,3400), box (2100,3850) | photo playbill.jpg 430.68 (crop to top (0,0,1046,1400) — very tall/narrow 1046x3544); photo fords_box.jpg 433.19 (HABS survey photo of the RESTORED box, not 1865) | "Good Friday" 433.19 (f12996) |
| L28 | 448.45-468.15 | 13454-14044 | Ch 4 / derringer (2750,3850) | photo derringer.jpg 454.95, small (2007 colour photo of the museum artifact, grayscaled by construction); **vintage insert "THE NIGHT" replaces board 448.43-468.13 (f13453-14044)** | "derringer" 454.95 (f13649) |
| L29 | 468.50-485.45 | 14055-14564 | Ch 4 / Petersen (3100,3700) | photo petersen_house.jpg 468.50 (crop right ~15% (0,0,2550,4204) — modern sign at right edge) | L29 start 468.50 (f14055) ("Petersen" is not a token in words.json) |
| L30 | 485.79-504.96 | 14574-15149 | Ch 4 / Seward reuse (2450,3850), collar paper (2550,3000) | photo seward.jpg 485.79 (REUSE — no photo of Seward's house exists; see Dropped below); paper "SEWARD SURVIVED / THE COLLAR TURNED / THE BLADE ASIDE" 485.79; tag "SEWARD SURVIVED" 500.78 | "collar" 500.78 (f15023) |
| L31 | 505.34-520.02 | 15160-15601 | Ch 4 / Atzerodt (3300,3500), Johnson reuse (1850,3400), kill paper (2950,2950) | photo atzerodt.jpg 505.82 (REUSE — he is the subject of the line); photo johnson.jpg 513.80 (REUSE — the target who survived); red X over "THREE" on the KILL THREE paper 517.46; tag "ONLY ONE DIED" 518.60 | "Atzerodt" 505.82 (f15175); "Johnson" 513.80 (f15414); "only" 517.46 (f15524) |
| L32 | 520.42-540.74 | 15613-16222 | Ch 4 / 7:22 paper (2500,2400) | paper "7:22 A.M. / 15 APRIL 1865 / AGED 56" 520.42; red underline "7:22" 521.97; photo stanton.jpg 533.87 (named in this line) | "seven" 521.97 (f15659); "Stanton" 533.87 (f16016) |
| L33 | 541.10-554.57 | 16233-16637 | Ch 4 / Petersen (3100,3700) | tag "CROWDS GATHERED OUTSIDE" 542.16 (camera returns to the Petersen House); tag "STANTON RAN THE GOVERNMENT" 534.60 (carried over from L32) | "crowds" 542.16 (f16265) |
| L34 | 554.94-569.32 | 16648-17080 | Ch 5 / reward (3750,2450), Mudd (4350,2450) | CHAPTER "THE MANHUNT" card 554.94-557.94; photo reward_poster.jpg 554.94 (crop (0,550,1560,1400) — "$100,000 REWARD!" header + "THE MURDERER", verified in the image); photo mudd.jpg 561.37 (pin-size, 600x834; 1860 portrait) | "manhunt" 555.01 (f16650); "Mudd" 561.37 (f16841) |
| L35 | 569.68-586.03 | 17090-17581 | Ch 5 / funeral train (3750,2950), Springfield (4400,2950) | photo funeral_train.jpg 569.68; photo lincoln_funeral_springfield.jpg 574.20 (pin-size, 1024x820); tag "THE FUNERAL TRAIN" 573.47 | "train" 573.47 (f17204) |
| L36 | 586.37-606.52 | 17591-18196 | Ch 5 / Garrett (3750,3450), capture (4400,3450) | photo garrett_farm.jpg 586.37 (crop bottom ~8% (0,0,1536,1069) — caption text); photo booth_capture.jpg 591.23 (crop to the lower engraving (0,1850,2749,4000) — full Harper's Weekly page); paper "TWELVE DAYS / 26 APRIL 1865" 586.37 | "Twelve days" 586.37 (f17591); "Garrett" 591.23 (f17737) |
| L37 | 606.87-628.66 | 18206-18860 | Ch 5 / hanging (3700,3800), four hanged paper (4400,3450) | photo hanging_1865.jpg 606.87 (crop (900,550,2300,1750) — scaffold + condemned, centre-frame; wide shot, figures small); paper "FOUR HANGED / 7 JULY 1865" 606.87; red underline "7 JULY 1865" 614.08; **stamp "HANGED" 616.30** on the paper; tag "MARY SURRATT — FIRST WOMAN EXECUTED" 625.14 | "seventh" 614.08 (f18422); "hanged" 616.30 (f18489); "first woman" 625.14 (f18754) |
| L38 | 629.04-646.52 | 18871-19396 | Ch 5 / John Surratt (3700,2950), John paper (4350,3000), guilty mini (4650,2500) | photo john_surratt.jpg 629.04 (REUSE — 1868 portrait); paper "JOHN SURRATT / FLED / TRIED 1867 / JURY COULD NOT AGREE / WALKED FREE" 629.04; mini-card "MARY SURRATT / GUILTY" 629.13; red X over "GUILTY" 629.80; tag "STILL ARGUED ABOUT" 630.80 | "guilt" 629.13 (f18874); "fled" 639.75 (f19193) |
| L39 | 646.99-661.57 | 19410-19847 | Ch 5 / trial (3800,3500), others paper (4450,3800) | photo trial.jpg 646.99 (pin-size, 1142x831; Harper's Weekly engraving, wide courtroom); paper "THE OTHERS / LIFE IN PRISON / SIX YEARS / PARDONED 1869" 646.99 | "others" 647.12 (f19414); "pardoned" 659.11 (f19773) |
| L40 | 661.99-679.46 | 19860-20384 | whole world | NETWORK REVEAL 661.99 — camera pulls back to the whole world (zoom 0.26, centre 2500,2050 — fits 5000x4100; Ch 5 audit fix, was 0.5 which cropped the portrait), all tags return; photo lincoln_1865b.jpg 663.40 (closing portrait); TITLE_GLITCH 674.47-679.47 | "kidnapping" 663.40 (f19902) |

## Vintage inserts (vintage_engine.py)

| Insert | Film time | Frames | Structure |
|---|---|---|---|
| THE EMPTY ROAD | 296.43-314.23 | 8893-9427 | L19 — the road, the word that Lincoln changed his plans, the empty wait (board renders through; camera glides underneath) |
| THE NIGHT | 448.43-468.13 | 13453-14044 | L28 — the box, the shot, the leap (board renders through; camera glides underneath) |

## Counts

- Cards on the board: 62 (42 photo placements — 34 unique photos + 8 reuses — + 20 paper cards).
- Tags: 26. Red strings: 6 (Booth→each of the six men). Red dashed routes: 2 (Washington→Richmond; DC theatre→Soldiers' Home→Campbell Hospital). Red wobble circles: 2 (Richmond, Ford's Theatre). Red X marks: 2 ("THREE" 517.46, "GUILTY" 629.80). Red underlines: 3 (STOPPED 56.31, 7:22 521.97, 7 JULY 1865 614.08). Stamps: 2 ("FAILED" 311.0, "HANGED" 616.30).
- Camera keys: 108 (pairs: move + slow drift per beat, eased, zoom in log space).
- Chapter cards: 5. Thesis: 1. Disclaimer: 1. End title: 1.
- Dense coverage: every one of the 40 lines gets a visual change (new card, tag, mark or camera move); no 20 s+ stretch without a new card/tag/mark/camera move (longest card/tag/mark gap is 20.3 s, L05→L06, bridged by camera keys at 60.0 and 75.97).

## Dropped / not used (do NOT substitute a wrong image)

| File / wanted | Lines | Why dropped |
|---|---|---|
| soldiers_home.jpg (wanted) | L15 | No period image exists on Commons (only modern photos). Dropped; L15 is covered by the DC map route + tag "THE SOLDIERS' HOME ROAD" only. |
| national_hotel.jpg (wanted) | L19-20 | No image of the hotel building exists on Commons (only a letterhead). Dropped; covered by the paper card "THE NATIONAL HOTEL / BOOTH LIVED HERE" instead. |
| seward_house.jpg (wanted) | L30 | No photo found on Commons. Dropped; L30 keeps seward.jpg (portrait, reuse) + the collar paper. |
| kirkwood_house.jpg (fetched, NOT used) | L31 | It is the INTERIOR oath scene (15 Apr 1865), not an exterior, and it matches nothing the narration says at L31. Not used anywhere. File was NOT copied to `projects/lincoln-doc/assets/`. |
| dc_map_1865_defenses.jpg (fetched, NOT used) | — | A forts/defenses map, not a street map — unusable for the road route. Not used anywhere. File was NOT copied to `projects/lincoln-doc/assets/`. |

Address note: the script/FACT-NOTES say the Surratt boarding house was at
541 H Street. The LOC/HABS record gives the same building as 604 H Street NW
(the street was renumbered after 1865 — 541 H Street is the correct 1865
address). NO street number appears on screen anywhere; the card reads
"SURRATT BOARDING HOUSE" only.

## Photo weak spots (judge at stills)

- Small files, pin-size ONLY (do not blow them up): mary_surratt.jpg
  400x541, olaughlen.jpg 462x600, lincoln_young.jpg 629x1024, mudd.jpg
  600x834, lincoln_funeral_springfield.jpg 1024x820, trial.jpg 1142x831.
- surratt_house.jpg: crop upper floors only (van + modern shopfront at the
  bottom) — crop (0,0,3000,1450).
- petersen_house.jpg: crop right ~15% (modern sign at right edge) — crop
  (0,0,2550,4204).
- booth_capture.jpg: crop to the lower engraving (full Harper's Weekly page)
  — crop (0,1850,2749,4000).
- playbill.jpg: very tall/narrow (1046x3544) — crop to the top
  (0,0,1046,1400).
- garrett_farm.jpg: crop bottom ~8% (caption text) — crop (0,0,1536,1069).
- fords_theatre.jpg is c.1868, not 1865 — fine (same building), but do NOT
  label it with a date.
- appomattox.jpg is an 1867 chromolithograph, not a photo — fine as a period
  illustration; do not label it as a photo.
- fords_box.jpg / ford_theatre_interior.jpg: HABS survey photos of the
  RESTORED theatre/box, not 1865.
- johnson.jpg: pre-presidency look, younger than in 1865. john_surratt.jpg:
  1868 portrait, three years after the events. mudd.jpg: 1860 portrait.
- lincoln_inauguration.jpg: crop (1000,300,1800,1500) puts Lincoln
  (seated right-of-centre) in frame — VERIFY at stills; if the crop misses
  him, re-crop, do not invent a new photo.
- hanging_1865.jpg: crop (900,550,2300,1750) on the scaffold — figures are
  small in the wide shot; verify at stills.
- reward_poster.jpg: crop (0,550,1560,1400) verified in the image — it holds
  "War Department, Washington, April 20, 1865.", "$100,000 REWARD!" and
  "THE MURDERER".
- Map pins are ESTIMATES off the map sheets (Washington/Richmond on the
  Colton, theatre/Soldiers' Home/Campbell on the Mitchell) — verify each pin
  sits on the right place at stills and correct the fractions if not.
- If a photo fails at stills, change the treatment (smaller, darker, tighter
  frame) — do not invent a new photo. No on-screen credit line anywhere.

## X-mark / underline measurement note

X centres/sizes and underline endpoints were measured off the paper cards'
Courier Prime Bold text metrics with PIL (same font/size/positions as
`make_paper`): text starts at card-relative x = 36*R px, lines step
sz*R*1.7, glyph bbox from `font.getbbox`, word offsets from
`font.getlength` (monospace advance). Underline y = line top +
1.15*sz*R px (calibrated against Sun Off's measured underlines, within
~6 px). If a paper card's lines change, re-measure its X/underline.
Correction labels are TAGS (typewriter, appear just after the X completes),
not text on the paper card. XMARKS are word-level (the word itself, not the
whole paper) — "THREE" (2865.9, 2760.2, hw 70.0, hh 21.8) and "GUILTY"
(4548.0, 2478.0, hw 82.0, hh 22.0).

## Verification (local, no rendering)

- `python -m py_compile board_engine.py` — passes.
- Static AST check — 108 camera keys (strictly increasing, all in
  [0, 679.47]); 26 tags; 6 strings; 2 routes; 2 circles; 2 X; 3 underlines;
  5 chapter cards; stamps FAILED 311.0 / HANGED 616.30; 42 photo placements
  + 20 paper cards = 62 cards; all 36 copied asset files exist, no missing
  files; every line L01-L40 has a visual event.
- B&W audit grep: `convert("L")` in `make_card` (unconditional) and in
  `_gray_map` (both maps); no `sepia` code path, no `gray=`/`sepia=` param.
- NOT verified locally (no cv2 on this machine, nothing renders here):
  runtime import of `board_engine.py` and any frame render — that happens
  on GitHub. Proof frames must be pixel-checked for ~0 channel spread
  outside red-mark pixels.
