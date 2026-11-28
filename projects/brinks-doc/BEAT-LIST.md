# BEAT-LIST — Brink's-Mat (Kaz board build)

Every beat of "Brink's-Mat: The £26 Million Gold Heist — Then Everyone
Started Dying" mapped to the board world. Film time is seconds (30 fps,
DUR 677.30 s = 20,319 frames). ALL times are FILM times = voice time + 10.0
(5.0 s warning + 5.0 s disclaimer prepend the narration). All word times
are exact starts from `voice/words.json` (2,415 words). Cards appear at
their `t0` (card drop-in, back-out settle 0.45 s); marks draw ON the trigger
word in 8-15 frames. Board positions are world coords on the 5000x4100
surface.

## BLACK AND WHITE — BY CONSTRUCTION (user rule, measured)

Do NOT trust any per-image B&W label. Grayscale is BY CONSTRUCTION in
`board_engine.py`, not per-card opt-in and not per-image label checks:

- `make_card()` converts EVERY image unconditionally:
  `im.convert("L").convert("RGB")`. The sepia branch is GONE — there is no
  flag, parameter or code path that can produce a colour photo.
- `build_bg()` converts BOTH maps with `.convert("L")` unconditionally via
  `_gray_map()` (`heathrow_map`, `uk_map`). R == G == B after conversion,
  so RGB/BGR channel order is moot.
- Red marks/pins/strings/stamps and the cream paper stay — red is
  annotation, not a photo. Proof frames must pixel-check ~0 channel spread
  in PHOTO/MAP regions only (median spread ≤ 5, p99 ≤ 10): the whole-frame
  test is WRONG because cream paper measures median spread 28 (Ripper
  lesson, 2026-11-28).

## Chapter regions (world coords)

| Chapter | Region (x, y) | Surface |
|---|---|---|
| 1 THE ROBBERY (L01-10) | 150-2650, 150-1950 | Map Board (Heathrow roads/terminals map at 500,350 size 1500x1103, GRAYSCALE) |
| 2 THE MELT (L11-17) | 2750-4850, 150-1950 | Paper Press (cream grid paper panel) |
| 3 THE HUNT (L18-24) | 150-1650, 2050-3950 | Map Board 2 (UK location map at 275,2150 size 1100x1700, GRAYSCALE) + documents |
| 4 THE CURSE (L25-33) | 1750-3350, 2050-3950 | Scrapbook Dossier (charcoal board) |
| 5 THE GOLD TODAY (L34-40) | 3450-4850, 2050-3950 | Digital Coda (black board + cream rules) |

Map placement note: the Heathrow map source is 1170x860 (aspect 1.360),
pasted at natural aspect, 1500x1103 at (500,350) — no distortion. The UK
location map source is 885x1368 (aspect 0.647), pasted at natural aspect,
1100x1700 at (275,2150). Pins are estimates — verify at stills:
Heathrow-map DEPOT frac (0.30, 0.58) → world (950, 989); UK-map LONDON
(0.83, 0.83) → (1188, 3561), BATH (0.60, 0.84) → (935, 3578), BRISTOL
(0.57, 0.84) → (902, 3578), SHEFFIELD (0.72, 0.62) → (1067, 3204), KENT
(0.86, 0.85) → (1221, 3595), HEATHROW (0.80, 0.84) → (1155, 3578). The
Heathrow map is a 2025 schematic — it is a board background only, NEVER
dated on screen. The UK map is a locator — never dated on screen.

Camera keys (`board_engine.py` `K`, ~140 keys) glide between beats; the
network reveal pulls back to the whole world at 660.47–672.30. Vintage
inserts replace board frames [3208,3649) ("THE GOLD", L07) and [6215,6743)
("THE MELT", L13) at splice; the board renders THROUGH both ranges
(camera keys glide underneath).

## Screen overlays

| What | Film time | Frames | Notes |
|---|---|---|---|
| WARNING | 0.0-5.0 | 0-150 | dim board + centred typewriter warning (exact text below); camera sits on the title area; no narration in this window |
| DISCLAIMER | 5.0-10.0 | 150-300 | dim board + centred typewriter disclaimer (exact text below); camera sits on the title area; no narration in this window |
| CHAPTER "THE ROBBERY" | 10.0-13.0 | 300-390 | serif "THE ROBBERY" + mono "HEATHROW · 26 NOVEMBER 1983" (L01 start) |
| CHAPTER "THE MELT" | 177.60-180.60 | 5328-5418 | "THE MELT" / "THIRTEEN MILLION POUNDS" (L11 start) |
| CHAPTER "THE HUNT" | 294.12-297.12 | 8824-8914 | "THE HUNT" / "TEN DAYS LATER" (L18 start) |
| CHAPTER "THE CURSE" | 411.38-414.38 | 12341-12431 | "THE CURSE" / "EVERYONE STARTED DYING" (L25 start) |
| CHAPTER "THE GOLD TODAY" | 562.29-565.29 | 16869-16959 | "THE GOLD TODAY" / "STILL OUT THERE" (L34 start) |
| THESIS | 566.0-574.0 | 16980-17220 | mono "TWENTY MURDERS." struck in red, serif "FANTASY." + red full stop |
| TITLE_GLITCH | 672.30-677.30 | 20169-20319 | red serif "BRINK'S-MAT: / £26 MILLION GOLD HEIST" (the approved title), mono "1983 · SIX MEN · THE CURSE", glitch slices, fade to black over the last 0.6 s |

Warning text (exact, as on screen):
"This video contains real images of victims, including children, and graphic
historical material. Viewer discretion advised."

Disclaimer text (exact, as on screen):
"DISCLAIMER — This documentary presents the events of 1983 and the disputed
claims around them unfiltered, as reported in the historical record,
including contested theories. Viewer discretion is advised."

## The 40-line spine on the board

| Line | Film time (s) | Frames | Board (chapter / card centre) | Card / tag / string / circle / stamp | Trigger word + exact time |
|---|---|---|---|---|---|
| L01 | 10.00-28.37 | 300-851 | Ch 1 / paper (2350,600), aerial (325,1650) | paper "SIX ARMED MEN / EXPECTED £3 MILLION / FOUND THREE TONNES OF GOLD" 10.00; CHAPTER "THE ROBBERY" card 10.0-13.0; photo heathrow_aerial 10.48 (1955 aerial); tag "HEATHROW AIRPORT" 10.48 | "Saturday" 10.48 (f314) |
| L02 | 28.74-47.51 | 862-1425 | Ch 1 / terminal (2400,1650), papers (2350,1150), (325,650) | photo heathrow_terminal 30.18; paper "UNIT SEVEN / HEATHROW TRADING ESTATE" 28.74; paper "ONE OF THE MOST / SECURE FACILITIES / IN THE WORLD" 45.41; red wobble circle on DEPOT pin (950,989) 34.51; tag "BRINK'S-MAT" 34.51 | "Heathrow" 30.18 (f905); "Brink's-Mat" 34.51 (f1035) |
| L03 | 47.88-64.62 | 1436-1938 | Ch 1 / papers (325,1150), (325,1650) | paper "ANTHONY BLACK / SECURITY GUARD / THE INSIDE MAN" 54.31; paper "BRIAN ROBINSON / CAREER ARMED ROBBER" 58.13; tag "ANTHONY BLACK — INSIDE MAN" 54.31; tag "BRIAN ROBINSON" 58.13 | "Anthony Black" 54.31 (f1629); "Brian Robinson" 58.13 (f1743) |
| L04 | 64.99-76.48 | 1949-2294 | Ch 1 / papers (2350,1150), (2350,1650) | paper "£3 MILLION / EXPECTED IN CASH" 67.32; red X over "£3 MILLION" 67.32 (the expectation was wrong — the paper-cut correction); paper "WALK IN / TIE UP THE GUARDS / EMPTY THE SAFE" 71.53; tag "£3 MILLION EXPECTED" 67.32 | "three million" 67.32 (f2019) |
| L05 | 76.83-90.84 | 2304-2725 | Ch 1 / papers (2350,600), (2350,1150) | paper "20 TO 7 / BLACK OPENED THE DOOR" 76.83; paper "PETROL / OVER TWO GUARDS / A LIT MATCH" 87.24; tag "BLACK OPENED THE DOOR" 78.77 | "Black" 78.77 (f2363); "petrol" 87.24 (f2617) |
| L06 | 91.22-106.57 | 2736-3197 | Ch 1 / papers (2350,1650), (325,650) | paper "THE VAULT / WOULD NOT OPEN" 91.22; paper "ONE GUARD / COULD NOT REMEMBER / HIS HALF OF THE CODE" 99.91; tag "THE CODE" 99.91 | "code" 99.91 (f2997) |
| L07 | 106.92-121.64 | 3207-3649 | Ch 1 / gold (325,1150), papers (2350,600), (2350,1150) | paper "GREY CARDBOARD BOXES" 108.62; photo gold_bar 116.27 (real 400-troy-oz bar, serial P70272); paper "6,800 BARS / THREE TONNES / PURE GOLD BULLION" 116.27; red underline "6,800 BARS" 116.27; tag "6,800 GOLD BARS" 116.27; **vintage insert "THE GOLD" replaces board 106.92-121.64 (f3208-3649)** | "cardboard" 108.62 (f3258); "six thousand" 116.27 (f3488) |
| L08 | 122.12-145.60 | 3663-4368 | Ch 1 / ingots (325,1650), papers (2350,600), (2350,1150), (2350,1650), (325,650) | paper "JOHNSON MATTHEY BANKERS" 123.49; photo gold_ingots 123.49 (same bar, two ingots); paper "PLATINUM / 1,000 CARATS OF DIAMONDS / $250,000 TRAVELLER'S CHEQUES" 126.66; paper "£26 MILLION" 132.74; red underline "£26 MILLION" 132.74; paper "£290 MILLION / AT OCTOBER 2025 PRICES" 137.14; tag "£26 MILLION — 1983" 132.74 | "Johnson Matthey" 123.49 (f3704); "platinum" 126.66 (f3799); "twenty six million" 132.74 (f3982); "two hundred" 137.14 (f4114) |
| L09 | 145.98-162.50 | 4379-4875 | Ch 1 / papers (2350,600), (2350,1150), earls (2400,1650) | paper "MORE THAN AN HOUR / TO LOAD IT ALL" 145.98; tag "THE WAREHOUSE FORKLIFT" 149.11; photo earls_court 154.73; paper "THE VAN BROKE DOWN / EARL'S COURT ROAD" 154.73; tag "EARL'S COURT ROAD" 154.73; tag "THREE TONNES IN THE BACK" 160.16 | "forklift" 149.11 (f4473); "Earl's Court" 154.73 (f4641); "three tonnes" 160.16 (f4804) |
| L10 | 162.83-177.22 | 4884-5316 | Ch 1 / papers (2350,1650), (325,650), (325,1150) | paper "A QUARTER PAST EIGHT / THE GANG WERE GONE" 162.83; paper "MERRY CHRISTMAS" 166.86; paper "ONE GUARD / WORKED FREE / RAISED THE ALARM" 171.72; tag "MERRY CHRISTMAS" 166.86 | "merry Christmas" 166.86 (f5005); "handcuffs" 171.72 (f5151) |
| L11 | 177.60-190.78 | 5328-5723 | Ch 2 / papers (3800,650), (4500,650) | CHAPTER "THE MELT" card 177.60-180.60; paper "6,800 BARS / EACH ONE STAMPED / EACH ONE NUMBERED" 179.32; paper "COULD NOT BE SOLD / TO ANYONE" 183.78; tag "STAMPED + NUMBERED" 183.78 | "six thousand" 179.32 (f5379); "serial number" 183.78 (f5513) |
| L12 | 191.14-206.82 | 5734-6204 | Ch 2 / papers (3050,650), (3800,1250), (4500,1250) | paper "KENNETH NOYE / FENCE / PROPERTY DEVELOPER FROM KENT" 192.84; paper "MELTED THEM DOWN / MIXED IN COPPER COINS / RECAST THE GOLD" 200.46; paper "NO ONE COULD TRACE" 201.89; tag "KENNETH NOYE" 192.84 | "Kenneth Noye" 192.84 (f5785); "melted" 200.46 (f6013); "copper coins" 201.89 (f6056) |
| L13 | 207.17-224.78 | 6215-6743 | Ch 2 / papers (3050,1720), (3800,1720), (3050,1250), bath (4500,1720), assay (4500,650) | paper "JOHN PALMER / JEWELLER + BULLION DEALER / 'GOLDFINGER'" 209.61; paper "A SHED AT HIS HOME / OUTSIDE BATH" 213.0; photo bath 218.77 (Royal Crescent — Bath, never captioned as his house); paper "SHEFFIELD ASSAY OFFICE / STAMPED IT LEGITIMATE" 220.52; photo assay_office 220.52; **vintage insert "THE MELT" replaces board 207.17-224.78 (f6215-6743)** | "John Palmer" 209.61 (f6288); "scrap" 218.77 (f6563); "Sheffield" 220.52 (f6615) |
| L14 | 225.15-241.07 | 6754-7232 | Ch 2 / papers (3800,650), (4500,1250), (3050,1250), bank (4500,1720) + UK map route | paper "£13 MILLION / DISPOSED OF THIS WAY" 225.42; red underline "13 MILLION" 225.42; paper "BARCLAYS BANK / BRISTOL AREA" 231.84; photo bank_england 231.84; paper "BANK OF ENGLAND / TIPPED OFF THE POLICE / THE BANK DENIED IT" 240.52; red dashed ROUTE Bath→Sheffield→Bristol→London on the UK map 231.84 (camera visits the map); red wobble circle on Bath pin (935,3578) 231.84 | "thirteen million" 225.42 (f6762); "Barclays" 231.84 (f6955); "denied" 240.52 (f7215) |
| L15 | 241.42-257.07 | 7242-7712 | Ch 2 / hatton (3050,650), papers (3800,650), (4500,650), (3800,1250) | photo hatton_garden 242.75; paper "SOLLY NAHOME / HATTON GARDEN JEWELLER" 244.10; paper "OFFSHORE ACCOUNTS / SOLICITOR + FINANCIAL FIXER" 246.72; paper "THE MONEY CAME BACK / INVESTED IN PROPERTY" 252.84; tag "HATTON GARDEN" 242.75 | "Hatton Garden" 242.75 (f7282); "Solly Nahome" 244.10 (f7323); "offshore" 246.72 (f7401); "property" 252.84 (f7585) |
| L16 | 257.41-274.44 | 7722-8233 | Ch 2 / papers (3050,1250), (4500,1250), (3050,1720), bath (3800,1720) | paper "TWO DAYS AFTER / THE ROBBERY" 257.41; paper "A WHITE-HOT CRUCIBLE / GLOWING IN A GARDEN HUT" 261.01; photo bath 259.81 (REUSE, different treatment/position); paper "JUST OUTSIDE / THEIR AREA / NOBODY FOLLOWED IT UP" 269.35; tag "NEAR BATH" 259.81 | "Bath" 259.81 (f7794); "crucible" 261.01 (f7830) |
| L17 | 274.81-293.75 | 8244-8812 | Ch 2 / papers (3800,650), (4500,650), (3800,1250), (4500,1250), tenerife (3050,1250) | paper "FOURTEEN MONTHS LATER / THE RAID" 274.81; paper "THE FURNACE" 277.99; photo tenerife 280.53 (Sentinel-2 satellite view); paper "GARTH CHAPPELL / TERRENCE PATCH / ARRESTED" 282.46; paper "DEPORTED FROM BRAZIL / TRIED 1987 / WALKED FREE" 286.91; tag "PALMER WALKED FREE" 286.91 | "furnace" 277.99 (f8339); "Tenerife" 280.53 (f8415); "Garth Chappell" 282.46 (f8473); "Brazil" 286.91 (f8607) |
| L18 | 294.12-310.81 | 8823-9324 | Ch 3 / papers (450,3750), (950,3750) | CHAPTER "THE HUNT" card 294.12-297.12; paper "THE POLICE KNEW / IT WAS AN INSIDE JOB" 294.12; paper "BLACK SHOWED UP LATE / FOR WORK" 306.40; tag "INSIDE JOB" 296.55 | "inside job" 296.55 (f8896); "late" 306.40 (f9192) |
| L19 | 311.16-326.56 | 9334-9796 | Ch 3 / papers (1400,3750), (450,3300), (950,3300) | paper "BLACK CRACKED / DECEMBER 1983" 312.61; paper "HE NAMED ROBINSON / AND MICHAEL McAVOY" 321.33; paper "ARRESTED / TEN DAYS AFTER THE ROBBERY" 321.33; tag "MICKY McAVOY" 321.33 | "December" 312.61 (f9378); "Michael McAvoy" 321.33 (f9639) |
| L20 | 326.90-342.98 | 9807-10289 | Ch 3 / kent (1400,3300), rottweiler (950,3300), papers (450,3300), (1400,3750) | paper "COUNCIL HOUSES / TO MANSIONS IN KENT" 331.10; photo kent 330.47; photo rottweiler 333.12; paper "TWO ROTTWEILERS / BRINKS AND MAT" 334.75; tag "BRINKS AND MAT" 334.75 | "mansions" 330.47 (f9914); "Kent" 331.10 (f9933); "Rottweiler" 333.12 (f9993); "Brinks" 334.75 (f10042) |

| L21 | 343.41-361.93 | 10302-10857 | Ch 3 / old bailey (450,3750), papers (950,3750), (1400,3750), (450,3300) | photo old_bailey 346.79; paper "DECEMBER 1984 / OLD BAILEY" 346.79; paper "25 YEARS EACH" 351.53; paper "TONY WHITE / ACQUITTED — THEN LIABLE / FOR £26 MILLION" 355.23; tag "25 YEARS" 351.53 | "Old Bailey" 346.79 (f10403); "twenty five" 351.53 (f10545); "Tony White" 355.23 (f10656) |
| L22 | 362.31-374.64 | 10869-11239 | Ch 3 / papers (950,3300), (1400,3300) | paper "ANTHONY BLACK / SIX YEARS" 363.66; paper "HE GAVE EVIDENCE / TOOK A NEW IDENTITY" 373.10; tag "AN INFORMER IS NEVER FORGIVEN" 373.10 | "six years" 363.66 (f10909); "informer" 373.10 (f11193) |
| L23 | 375.04-386.78 | 11251-11603 | Ch 3 / papers (450,3750), (950,3750) | paper "ONLY TWO / EVER CONVICTED" 377.54; paper "THE OTHER FOUR / NEVER IDENTIFIED / IN A COURTROOM" 380.94; tag "FOUR NEVER IDENTIFIED" 380.94 | "only two" 377.54 (f11326); "never identified" 380.94 (f11428) |
| L24 | 387.31-411.00 | 11619-12330 | Ch 3 / papers (1400,3750), (450,3300), (950,3300), (1400,3300) | paper "JULY 1986 / NOYE CONVICTED" 388.97; paper "14 YEARS / £500,000 FINE" 397.43; paper "SERVED EIGHT YEARS / RELEASED 1994" 399.67; paper "1992: PARRY 10 / PERRY 9 / CLARK 6 / SAVAGE 5" 407.0; tag "GORDON PARRY — 10 YEARS" 409.47 | "July" 388.97 (f11669); "fourteen years" 397.43 (f11922); "eight years" 399.67 (f11990); "Brian Perry" 407.0 (f12210); "Gordon Parry" 409.47 (f12284) |
| L25 | 411.38-430.17 | 12341-12905 | Ch 4 / west kingsdown (2150,2400), papers (2900,2400), (2150,2950) | CHAPTER "THE CURSE" card 411.38-414.38; photo west_kingsdown 420.14 (1906 postcard — West Kingsdown, not Noye's house); **stamp "KILLED" 420.14 on the West Kingsdown photo** (Fordham — "found an undercover detective named John Fordham hiding in his garden, and Noye stabbed him ten times, and Fordham died"); paper "DC JOHN FORDHAM / UNDERCOVER / WEST KINGSDOWN, KENT" 420.14; paper "STABBED TEN TIMES / NOYE ACQUITTED / SELF-DEFENCE" 429.33; tag "JOHN FORDHAM" 420.14 | "John Fordham" 420.14 (f12604); "self defence" 429.33 (f12879) |
| L26 | 430.54-451.60 | 12916-13548 | Ch 3 spare / papers (450,3750), (950,3750), (450,3300), vienna (1400,3750) | paper "ELEVEN GOLD BARS / BURIED IN THE GARDEN" 432.29; paper "£100,000 / ALMOST ALL EVER RECOVERED" 435.28; photo vienna 447.04 (Belvedere — Vienna, not the police station); paper "TEN BARS / RECOVERED IN VIENNA" 447.04; red X over "RECOVERED" 449.13 (they were gold-coated tungsten counterfeits, not the stolen gold); tag "GOLD-COATED TUNGSTEN" 449.13. NOTE: the camera jumps back to ch3 for this line (the ch4 grid is full of the eight death photos); the L27 papers return it to ch4. | "eleven" 432.29 (f12968); "hundred thousand" 435.28 (f13058); "Vienna" 447.04 (f13411); "counterfeits" 449.13 (f13473) |
| L27 | 451.97-470.66 | 13559-14119 | Ch 4 / papers (2150,2150), (2900,2150), (2900,3850) | paper "THE CURSE / OF BRINK'S-MAT" 455.88; paper "WENSLEY CLARKSON / 'THE CURSE OF BRINK'S-MAT' / 2012" 457.91; paper quote "IT'S A CURSE BECAUSE / EVERYONE CONNECTED TO / BRINK'S-MAT STANDS TO / GET TOPPED SOONER OR LATER" 464.29 (documented quote — Clarkson reporting Francis, spoken attribution in the narration); tag "GEORGE FRANCIS" 464.29; tag "EVERYONE ... GETS TOPPED" 469.40 | "curse" 455.88 (f13676); "Wensley Clarkson" 457.91 (f13737); "George Francis" 464.29 (f13928); "topped" 469.40 (f14082) |
| L28 | 471.04-488.17 | 14131-14645 | Ch 4 / marbella (2900,2400), papers (2150,2950), (2900,2950), (2150,3400) | paper "CHARLIE WILSON / GREAT TRAIN ROBBERY / TREASURER" 472.04; photo marbella 483.71; **stamp "KILLED" 483.71 on the Marbella photo** (Wilson — "shot dead on the doorstep of his home in Marbella"); paper "LOST £3 MILLION / IN A FAILED DRUG DEAL" 480.86; paper "A YELLOW BICYCLE" 487.28; tag "CHARLIE WILSON" 472.04 | "Charlie Wilson" 472.04 (f14161); "drug deal" 480.86 (f14425); "Marbella" 483.71 (f14511); "yellow bicycle" 487.28 (f14618) |
| L29 | 488.52-501.00 | 14655-15030 | Ch 4 / marylebone (2150,2950), papers (2900,2950), (2150,3400) | paper "DONALD URQUHART / LAUNDERER" 492.20; photo marylebone 493.99; **stamp "KILLED" 493.99 on the Marylebone High Street photo** (Urquhart — "shot dead on Marylebone High Street"); paper "THE MAN WHO ORDERED IT / WAS NEVER FOUND" 499.30; tag "MARYLEBONE HIGH STREET" 493.99 | "Donald Urquhart" 492.20 (f14766); "Marylebone" 493.99 (f14819); "ordered" 499.30 (f14979) |
| L30 | 501.35-514.59 | 15040-15437 | Ch 4 / hatton (2900,2950), papers (2150,3400), (2900,3400) | photo hatton_garden 503.11 (REUSE, different treatment/position); **stamp "KILLED" 503.11 on the Hatton Garden photo** (Nahome — "shot dead outside his home in north London"; Hatton Garden is the fallback place picture per FACT-NOTES); paper "SOLLY NAHOME / HATTON GARDEN" 503.11; paper "POLICE DO NOT BELIEVE / IT WAS CONNECTED" 513.07; tag "NOT CONNECTED — POLICE" 513.07 | "Solly Nahome" 503.11 (f15093); "connected" 513.07 (f15392) |
| L31 | 514.99-529.34 | 15449-15880 | Ch 4 / bermondsey (2150,3400), papers (2900,3400), (2150,2950) | paper "BRIAN PERRY / LOOKED AFTER / THE ROBBERS' SHARE" 516.78; photo bermondsey 525.10; **stamp "KILLED" 525.10 on the Bermondsey Street photo** (Perry — "shot dead by two gunmen outside the minicab office he ran in Bermondsey"); paper "NINE YEARS / FOR HANDLING" 516.78 (covers the Urquhart stamp position → Urquhart stamp t1=516.78); tag "BRIAN PERRY" 516.78 | "Brian Perry" 516.78 (f15503); "Bermondsey" 525.10 (f15753) |
| L32 | 529.68-544.71 | 15890-16341 | Ch 4 / bermondsey2 (2900,3400), papers (2150,3400), (2900,2950) | paper "GEORGE FRANCIS / THE MAN WHO SPOKE / OF THE CURSE" 531.34 (covers the Perry stamp position → Perry stamp t1=531.34); photo bermondsey2 536.62; **stamp "KILLED" 536.62 on the second Bermondsey photo** (Francis — "shot dead outside the courier firm he ran in Bermondsey"); paper "KILLED OVER AN OLD DEBT / NEVER PROVED" 540.82 (covers the Nahome stamp position → Nahome stamp t1=540.82); tag "GEORGE FRANCIS" 531.34 | "George Francis" 531.34 (f15940); "Bermondsey" 536.62 (f16098); "debt" 540.82 (f16224) |
| L33 | 545.05-561.95 | 16351-16858 | Ch 4 / essex (2150,3800), papers (2900,3800), (2150,3400), (2900,3400) | paper "JOHN PALMER / 'GOLDFINGER'" 546.83; photo essex 551.33 (Essex countryside — the place, never captioned as his house); **stamp "KILLED" 551.33 on the Essex photo** (Palmer — "shot dead in the garden of his home in Essex"); paper "SIX BULLETS / NO SUSPECT" 553.06 (covers the Francis stamp position → Francis stamp t1=553.06); paper "TIMESHARE FORTUNE / BUILT WITH GOLD MONEY" 557.74; tag "GOLDFINGER" 548.72 | "John Palmer" 546.83 (f16404); "Goldfinger" 548.72 (f16461); "Essex" 551.33 (f16539); "six bullets" 553.06 (f16591); "timeshare" 557.74 (f16732) |
| L34 | 562.29-580.73 | 16868-17421 | Ch 5 / papers (3750,2950), (4350,2950), (4350,3400), scotland yard (3750,3400) | CHAPTER "THE GOLD TODAY" card 562.29-565.29; paper "TWENTY MURDERS? / DISMISSED AS FANTASY" 565.12; paper "ROY RAMM / FORMER SCOTLAND YARD / COMMANDER" 567.61; photo scotland_yard 567.61; paper quote "THERE IS NO DOUBT / IT LED TO BLOODSHED" 570.91 (documented quote — Ramm, spoken attribution in the narration); THESIS overlay 566.0-574.0; tag "ROY RAMM" 567.61 | "fantasy" 565.12 (f16953); "Roy Ramm" 567.61 (f17028); "bloodshed" 570.91 (f17127) |
| L35 | 581.07-596.47 | 17432-17894 | Ch 5 / m25 (3750,2400), papers (4350,2400), (3750,2950), (4350,2950) | paper "STEPHEN CAMERON / YOUNG DRIVER" 586.39; photo m25 588.68; **stamp "KILLED" 588.68 on the M25 photo** (Cameron — "killed a young driver named Stephen Cameron in a road rage fight on the M25 motorway"); paper "ROAD RAGE / ON THE M25" 587.44; paper "MURDER 2000 / LIFE SENTENCE / PAROLE 2019" 593.11; tag "STEPHEN CAMERON" 586.39 | "Stephen Cameron" 586.39 (f17591); "road rage" 587.44 (f17623); "M25" 588.68 (f17660); "life sentence" 593.11 (f17793) |
| L36 | 596.81-611.75 | 17904-18352 | Ch 5 / papers (3750,2950), (4350,2950), (3750,3400) | paper "SIXTEEN YEARS / OF TWENTY-FIVE" 598.32; paper "ROBINSON DIED / PENNILESS / 2021" 602.70; paper "McAVOY DIED IN SPAIN / JANUARY 2023 / AGED 71" 611.14; tag "RELEASED 2000" 598.32 | "sixteen years" 598.32 (f17949); "Robinson" 602.70 (f18081); "seventy one" 611.14 (f18334) |
| L37 | 612.11-629.60 | 18363-18888 | Ch 5 / lloyds (4350,3400), papers (3750,3800), (4350,3800), (3750,2950), (4350,2950) | photo lloyds 613.83; paper "LLOYD'S OF LONDON / PAID OUT" 613.83; paper "JOHNSON MATTHEY BANKERS / COLLAPSED 1984" 618.43; paper "HALF THE MELTED GOLD / BACK IN THE LEGITIMATE MARKET" 620.70; paper "INTO THE RESERVES / OF THE VERY BANK / IT WAS STOLEN FROM" 627.18; tag "LLOYD'S PAID OUT" 613.83 | "Lloyd's" 613.83 (f18414); "collapsed" 618.43 (f18552); "nineteen ninety six" 620.70 (f18621); "reserves" 627.18 (f18815) |
| L38 | 629.94-648.59 | 18898-19457 | Ch 5 / papers (3750,3400), (3750,3800), (4350,3800), ingots (4350,2400) | paper "MOST OF IT / NEVER RECOVERED" 629.94; paper "GOLD JEWELLERY / MADE IN BRITAIN / AFTER 1993" 637.78; photo gold_ingots 644.17 (REUSE — the bar, for the jewellery line); paper "A RING / A NECKLACE / A WATCH" 644.17; tag "IN A RING OR A NECKLACE" 644.17 | "nineteen ninety three" 637.78 (f19133); "ring" 644.17 (f19325) |
| L39 | 648.96-660.10 | 19468-19803 | Ch 5 / papers (3750,2950), (4350,2950), (3750,3400) | paper "MOSTLY DEAD / MOSTLY GONE" 648.96; paper "STILL TALKED ABOUT / FORTY YEARS LATER" 653.81; paper "NOT BECAUSE OF THE MONEY / BECAUSE OF WHAT / THE MONEY DID" 653.81; tag "FORTY YEARS LATER" 654.76 | "talked about" 653.81 (f19614); "forty years" 654.76 (f19642) |
| L40 | 660.47-677.30 | 19814-20319 | whole world | NETWORK REVEAL 660.47 — camera pulls back to the whole world (zoom 0.26, centre 2500,2050 — fits 5000x4100); paper "SIX MEN / £26 MILLION / THE CURSE" 660.47; paper "NOT A SPELL / NOT A GHOST" 671.40; all tags return; TITLE_GLITCH 672.30-677.30 | "curse" 671.40 (f20142) |

## Vintage inserts (vintage_engine.py)

| Insert | Film time | Frames | Structure |
|---|---|---|---|
| THE GOLD | 106.92-121.64 | [3208,3649) — 441f | L07 — schematic warehouse floor plan (grey cardboard boxes in rows, one pulled back to show drawn gold bars beneath), then the gold bars close (drawn bars with stamped serial numbers, one bar lifted), intertitle "SIX THOUSAND EIGHT HUNDRED BARS." S2 = 112.0 (plan → bars close), IT0 = 118.5. |
| THE MELT | 207.17-224.78 | [6215,6743) — 528f | L13 — schematic smelter's shed (crucible glowing, copper coins going in, the pour), then recast bars with the assay stamp being struck, intertitle "MELTED DOWN. MIXED. RECAST." S2 = 213.0, IT0 = 221.0. |

## KILLED stamps round (user rule 2026-11-28 ~01:17 PST)

Eight KILLED stamps, one per killing the narration reports, firing at the
place-name word while the camera is on that place picture. Kaz diagonal red
stamp grammar, reusing the engine's existing `make_stamp` machinery
(rot -12°, slam 1.6→1.0 over 0.2 s, camera shake 0.35 s + RGB split 0.2 s
via SHAKE_TIMES). The stamp marks the place, never a body. No mortuary
photo is used anywhere. The curse link is never presented as proven — L34
(Ramm: "20 murders" is fantasy) is the counterweight, and the THESIS
("TWENTY MURDERS." struck, "FANTASY.") says so on screen.

| Victim | Place picture | Stamp centre | Film t0 | t1 (fade-out) | Word |
|---|---|---|---|---|---|
| Fordham | west_kingsdown.jpg | (2150,2400) | 420.14 | None | "Fordham" (L25) |
| Wilson | marbella.jpg | (2900,2400) | 483.71 | None | "Marbella" (L28) |
| Urquhart | marylebone.jpg | (2150,2950) | 493.99 | 516.78 | "Marylebone" (L29) |
| Nahome | hatton_garden.jpg | (2900,2950) | 503.11 | 540.82 | "Nahome" (L30) |
| Perry | bermondsey.jpg | (2150,3400) | 525.10 | 531.34 | "Bermondsey" (L31) |
| Francis | bermondsey2.jpg | (2900,3400) | 536.62 | 553.06 | "Bermondsey" (L32) |
| Palmer | essex.jpg | (2150,3800) | 551.33 | None | "Essex" (L33) |
| Cameron | m25.jpg | (3750,2400) | 588.68 | None | "M25" (L35) |

Stamp fade-outs (Ripper rule): a stamp fades out (0.5 s, ending at t1)
when the card covering its position arrives, so it never sits on the wrong
card. Urquhart fades at 516.78 ("NINE YEARS" paper covers marylebone),
Nahome at 540.82 ("KILLED OVER AN OLD DEBT" paper covers hatton_garden),
Perry at 531.34 ("GEORGE FRANCIS" paper covers bermondsey), Francis at
553.06 ("SIX BULLETS" paper covers bermondsey2). Fordham, Wilson, Palmer
and Cameron sit on positions never reused, so they persist to the end of
the film (t1=None). The audit checks this: a stamp whose position is
reused by a later card MUST have t1 ≤ that card's t0.

SHAKE_TIMES = (420.14, 483.71, 493.99, 503.11, 525.10, 536.62, 551.33, 588.68).

No stamp for the L27 quote (Francis is quoted alive there; his killing is
reported in L32, where the stamp fires). No stamp for Robinson / McAvoy
(L36): they died of illness/age, not killings. No stamp at L40: it only
recaps the curse. No stamp for the four unidentified raiders (L23): they
were never identified, and no killing of them is reported.

## Counts (to verify in the audit — author to confirm exact numbers)

- Cards on the board: 130 (26 photo placements — 23 unique photos + 3 reuses — + 104 paper cards).
- Tags: 41. Red strings: 0. Red dashed routes: 1 (Bath→Sheffield→Bristol→London on the UK map, drawn 231.84 while the camera is on the map). Red wobble circles: 2 (depot pin 34.51, Bath pin 231.84). Red X marks: 2 ("£3 MILLION" 67.32, "RECOVERED" 449.13). Red underlines: 3 ("6,800 BARS" 116.27, "£26 MILLION" 132.74, "13 MILLION" 225.42). Stamps: 8 (all "KILLED"). Chapter cards: 5. Warning: 1. Disclaimer: 1. Thesis: 1. End title: 1.
- Camera keys: 207 (pairs: move + slow drift per beat, eased, zoom in log space; plus manual keys for the L14 route visit to the UK map, the L26 return to ch3, and the 34.51 depot-pin visit).
- Dense coverage: every one of the 40 lines gets a visual change (new card, tag, mark or camera move); the longest card/tag/mark gap is 18.26 s (L01 10.48 → L02 28.74, bridged by camera drift keys — same as the Ripper's 18.25 s); the L34→L35 gap is 15.48 s (570.91 → 586.39, bridged by drift keys).

## Dropped / not used (do NOT substitute a wrong image)

| File / wanted | Lines | Why dropped |
|---|---|---|
| Portraits of Noye, Palmer, Robinson, McAvoy, Black, Wilson, Urquhart, Nahome, Perry, Francis, Ramm, Fordham, Clarkson, Chappell, Patch, Parry, White, Cameron | — | No free-licence portrait exists on Commons (searched 2026-11-28); press photos are copyrighted. Covered by location photos + name cards. |
| gold_bars.jpg ("Gold bullion bars", CC0) | L07-08 | A 3D render, not a photograph — viewed and dropped. The gold is the real Szaaman bar photos. |
| hong_kong.jpg | L07 | Spare only — the gold's Hong Kong destination is carried by paper + map in the beat list. Do not add without a BEAT-LIST.md entry. |
| Mortuary / crime-scene photos of any victim | — | BANNED by the screen standard (bodies/gore). Never used, never copied to `projects/brinks-doc/assets/`. |
| BBC "The Gold" stills; History Hit / Sun press photos | — | Copyrighted. Never used. |

## Photo weak spots (judge at stills)

- Small files, pin-size ONLY (do not blow them up): heathrow_aerial.jpg
  800x629, hatton_garden.jpg 640x480, bermondsey.jpg 640x480, m25.jpg
  640x427, scotland_yard.jpg 640x450, bristol.jpg 563x750.
- heathrow_map.png: 2025 schematic, modern terminals (T5) visible — never
  dated on screen; depot pin is an estimate.
- uk_map.png pins are ESTIMATES off the locator map — verify each pin sits
  on the right place at stills and correct the fractions if not.
- old_bailey.jpg is 1903; assay_office.jpg / bank_england.jpg /
  heathrow_terminal.jpg / earls_court.jpg are modern — contemporary/period
  location photos; do not label any with a date.
- bath.jpg / kent.jpg / essex.jpg / west_kingsdown.jpg show the PLACE, not
  the person's house — never caption them as the house.
- bristol.jpg is a night shot of a modern sculpture; keep it small.
- lloyds.jpg is a fisheye; keep it small.
- If a photo fails at stills, change the treatment (smaller, darker, tighter
  frame) — do not invent a new photo. No on-screen credit line anywhere.

## X-mark / underline measurement note

X centres/sizes and underline endpoints must be measured off the paper
cards' Courier Prime Bold text metrics with PIL (same font/size/positions
as `make_paper`): text starts at card-relative x = 36*R px, lines step
sz*R*1.7, word offsets from `font.getlength` (monospace advance).
Underline y = baseline + 0.18*sz (just under the baseline). XMARKS are
word-level (the word itself, not the whole paper) — "£3 MILLION" (L04 paper
at (2350,1150), t0 67.32) and "RECOVERED" (L26 paper at (450,3300),
t0 449.13). If a paper card's lines change, re-measure its X/underline.

## Verification (local, no rendering)

- `python -m py_compile board_engine.py` — must pass. Same for
  `vintage_engine.py`.
- Static AST check — camera keys (strictly increasing, all in
  [0, 677.30]); tags; 0 strings; 1 route; 2 circles; 2 X; 3 underlines;
  5 chapter cards; warning 0.0-5.0 + disclaimer 5.0-10.0; stamps 8
  (all KILLED, t0s as above), SHAKE_TIMES = (420.14, 483.71, 493.99,
  503.11, 525.10, 536.62, 551.33, 588.68); 26 photo placements + ~58 paper
  cards; all asset files exist, no missing files; every line L01-L40 has
  a visual event; `hong_kong.jpg` is absent from the IMG dict (spare only).
  The audit also checks every mark (underline / X / route / ellipse /
  stamp) draws in-frame, every tag's text box is in frame at t0+0.4, and
  no tag anchor sits inside a portrait/paper card (red dot on a face or
  on paper text). Every KILLED stamp must land on a place photo
  (west_kingsdown / marbella / marylebone / hatton_garden / bermondsey /
  bermondsey2 / essex / m25 — never a paper, never a portrait, never a
  body photo). Every stamp whose position is reused MUST have t1 ≤ the
  covering card's t0 (Urquhart 516.78, Nahome 540.82, Perry 531.34,
  Francis 553.06).
- B&W audit grep: `convert("L")` in `make_card` (unconditional) and in
  `_gray_map` (both maps); no `sepia` code path, no `gray=`/`sepia=` param.
- NOT verified locally (nothing renders on this machine): runtime import of
  `board_engine.py` / `vintage_engine.py` and any frame render — that
  happens on GitHub. Proof frames must be pixel-checked for ~0 channel
  spread in photo/map regions (median ≤ 5, p99 ≤ 10).

## Build corrections (2026-11-28, verified against voice/words.json)

Four BEAT-LIST times were not word starts and were corrected in the engine
(and in the table above): L02 "ONE OF THE MOST" paper 38.74 -> 45.41
("one of the most secure"), L04 "WALK IN" paper 68.99 -> 71.53 ("walk"),
L16 "JUST OUTSIDE" paper 268.0 -> 269.35 ("just"), L36 "ROBINSON DIED"
paper 606.81 -> 602.70 ("Robinson"). Audit `audit_brinks.py` passes 0
failures: 130 cards (26 photos, 104 papers), 41 tags, 207 camera keys,
8 KILLED stamps, 821 captions, inserts gold [3208,3649) + melt [6215,6743).
Tag anchors sit clear of every paper rect (the board reuses slots, so
photo-centre anchors fail the audit — anchors were moved to board gaps);
the 34.51 depot-pin visit is an explicit camera key (the L02 drift key
that would have landed at 34.18 is suppressed); L07/L13 group order is
paper-first at 116.27 (the 6,800 BARS underline draws there) and
photo-first at 447.04 (the RECOVERED X draws on the paper at 449.13).
