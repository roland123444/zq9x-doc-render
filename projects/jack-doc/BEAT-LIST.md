# BEAT-LIST — Jack the Ripper (Kaz board build)

Every beat of "Jack the Ripper: 5 Murders in 10 Weeks… And He Was Never
Caught" mapped to the board world. Film time is seconds + frames (30 fps,
DUR 689.28 s = 20,678 frames). ALL times are FILM times = voice time + 10.0
(5.0 s warning + 5.0 s disclaimer prepend the narration). All word times
are exact starts from `voice/words.json` (2,417 words). Cards appear at
their `t0` (card drop-in, back-out settle 0.45 s); marks draw ON the trigger
word in 8-15 frames. Board positions are world coords on the 5000x4100
surface.

## BLACK AND WHITE — BY CONSTRUCTION (user rule, measured)

Do NOT trust any per-image B&W label: Lincoln's parent measured all 38
Lincoln source files and 18 of 38 still carried colour despite being
labelled B&W. Grayscale is therefore BY CONSTRUCTION in `board_engine.py`,
not per-card opt-in and not per-image label checks:

- `make_card()` converts EVERY image unconditionally:
  `im.convert("L").convert("RGB")`. The sepia branch is GONE — there is no
  flag, parameter or code path that can produce a colour photo. (Audit grep:
  `convert("L")` in `make_card`; `sepia` appears only in prose comments.)
- `build_bg()` converts BOTH maps with `.convert("L")` unconditionally via
  `_gray_map()` (`whitechapel_map`, `booth_map`). R == G == B after
  conversion, so RGB/BGR channel order is moot.
- Red marks/pins/strings/stamps and the cream paper stay — red is
  annotation, not a photo. Proof frames must pixel-check ~0 channel spread
  in PHOTO/MAP regions only (median spread ≤ 5, p99 ≤ 10): the whole-frame
  test is WRONG because cream paper measures median spread 28 (Lincoln
  lesson, 2026-11-28).

## Chapter regions (world coords)

| Chapter | Region (x, y) | Surface |
|---|---|---|
| 1 WHITECHAPEL (L01-08) | 150-2650, 150-1950 | Map Board (Whitechapel OS 1894 map at 500,350 size 1500x1022, GRAYSCALE) |
| 2 THE HUNT (L09-13) | 2750-4850, 150-1950 | Paper Press (cream grid paper panel) |
| 3 DOUBLE EVENT (L14-22) | 150-1650, 2050-3950 | Map Board 2 (Booth poverty map sheet 63 at 200,2150 size 1400x926, GRAYSCALE) |
| 4 LAST VICTIM (L23-30) | 1750-3350, 2050-3950 | Scrapbook Dossier (charcoal board) |
| 5 NO NAME (L31-40) | 3450-4850, 2050-3950 | Digital Coda (black board + cream rules) |

Map placement note: the Whitechapel OS map source is 1863x1269 (aspect
1.468), pasted at natural aspect, 1500x1022 — no distortion. The Booth
poverty map source is 1800x1190 after cropping the green binding edge and
black surround (aspect 1.51), pasted at natural aspect, 1400x926. Pins are
estimated off the annotated OS sheet (red dots = murder sites, red triangle
= Goulston Street clue): Dorset (0.30, 0.045), Thrawl (0.63, 0.25), Hanbury
(0.60, 0.42), Castle Alley (0.48, 0.545), Mitre Sq (0.08, 0.865), Berner St
(0.955, 0.86), Goulston triangle (0.315, 0.41) — all to be verified at
stills. The Booth map is 1898-99 and is a board background only — it is
NEVER dated on screen.

Camera keys (`board_engine.py` `K`, 144 keys) glide between beats; the
network reveal pulls back to the whole world at 673.64-689.28. Vintage
inserts replace board frames 6791-7255 ("THE DOUBLE EVENT", L14) and
13848-14324 ("THIRTEEN MILLER'S COURT", L28) at splice; the board renders
THROUGH both ranges (camera keys glide underneath).

## Screen overlays

| What | Film time | Frames | Notes |
|---|---|---|---|
| WARNING | 0.0-5.0 | 0-150 | dim board + centred typewriter warning (exact text below); camera sits on the title area; no narration in this window |
| DISCLAIMER | 5.0-10.0 | 150-300 | dim board + centred typewriter disclaimer (exact text below); camera sits on the title area; no narration in this window |
| CHAPTER "WHITECHAPEL" | 10.0-13.0 | 300-390 | serif "WHITECHAPEL" + mono "LONDON · 1888" (L01 start) |
| CHAPTER "THE HUNT" | 145.75-148.75 | 4373-4463 | "THE HUNT" / "TWO THOUSAND PEOPLE QUESTIONED" (L09 start) |
| CHAPTER "THE DOUBLE EVENT" | 226.35-229.35 | 6791-6881 | "THE DOUBLE EVENT" / "TWO WOMEN · ONE NIGHT" (L14 start) |
| CHAPTER "THE LAST VICTIM" | 372.79-375.79 | 11184-11274 | "THE LAST VICTIM" / "THIRTEEN MILLER'S COURT" (L23 start) |
| CHAPTER "NO NAME" | 499.57-502.57 | 14987-15077 | "NO NAME" / "FIVE NAMES, FIVE DATES" (L31 start) |
| THESIS | 489.5-497.5 | 14685-14925 | mono "THE MURDERS STOPPED." struck in red, serif "NOBODY KNOWS WHY." + red full stop |
| TITLE_GLITCH | 684.28-689.28 | 20528-20678 | red serif "JACK THE RIPPER: / 5 MURDERS IN 10 WEEKS" (the approved title), mono "FIVE WOMEN · 1888 · NEVER CAUGHT", glitch slices, fade to black over the last 0.6 s |

Warning text (exact, as on screen):
"This video contains real images of victims, including children, and graphic
historical material. Viewer discretion advised."

Disclaimer text (exact, as on screen):
"DISCLAIMER — This documentary presents the events of 1888 and the disputed
claims around them unfiltered, as reported in the historical record,
including contested theories. Viewer discretion is advised."

## The 40-line spine on the board

| Line | Film time (s) | Frames | Board (chapter / card centre) | Card / tag / string / circle / stamp | Trigger word + exact time |
|---|---|---|---|---|---|
| L01 | 10.00-26.25 | 300-787 | Ch 1 / paper (2350,600) | paper "FIVE WOMEN / IN TEN WEEKS / NEVER CAUGHT" 10.00; CHAPTER "WHITECHAPEL" card 10.0-13.0 | "autumn" 10.25 (f307) |
| L02 | 26.62-42.69 | 798-1280 | Ch 1 / paper (2350,1150), george_yard (325,1650) | paper "A BED FOR THE NIGHT / FOUR PENCE" 26.62; red underline "FOUR PENCE" 34.33 (camera HELD on the paper by manual key 34.83 — the pan to george_yard starts after the underline); photo george_yard 39.23; tag "WHITECHAPEL" 27.18 (anchor (1900,850), on the map's visible right edge); tag "THE LODGING HOUSES" 39.23 | "Whitechapel" 27.18 (f815); "four pence" 34.33 (f1029) |
| L03 | 43.04-60.56 | 1291-1816 | Ch 1 / portraits row y1650 | paper "MARY ANN NICHOLS / 43 / 31 AUGUST 1888" 43.77; photo chapman_1869 46.05 (1869 LIFE portrait); photo stride_portrait 48.23 (IPN engraving); photo eddowes_portrait 50.44 (PIP engraving); photo kelly_sketch 53.02 (PIP artist's impression); tag with each name + age at the same five times | "Nichols" 43.77 (f1313); "Chapman" 46.05 (f1381); "Stride" 48.23 (f1446); "Eddowes" 50.44 (f1513); "Kelly" 53.02 (f1590) |
| L04 | 60.93-77.20 | 1827-2316 | Ch 1 / Polly papers (325,650), (325,1150) | paper "POLLY NICHOLS / BORN LONDON 1845 / FIVE CHILDREN / WORKHOUSE" 60.93; paper "WILLIAM NICHOLS / PRINTER'S MACHINIST" 64.62; tag "WILLIAM NICHOLS" 64.62 | "William Nichols" 64.62 (f1938) |
| L05 | 77.57-96.43 | 2327-2892 | Ch 1 / Thrawl (2400,1650), Buck's Row (950,1050) | photo thrawl_street 80.62; photo bucks_row 87.69; **stamp "KILLED" 87.69 on the Buck's Row photo** (Nichols — the killing is reported here: "found her body lying in Buck's Row"); tag "BUCK'S ROW" 87.69 | "Thrawl Street" 80.62 (f2418); "Charles Cross" 85.95 (f2578); "Buck's Row" 87.69 (f2630) |
| L06 | 96.79-109.26 | 2903-3277 | Ch 1 / Hanbury (1500,1050) | photo hanbury_street 102.96; **stamp "KILLED" 102.96 on the Hanbury Street photo** (Chapman — "the body of Annie Chapman was found in the back yard of a house in Hanbury Street"); tag "29 HANBURY STREET" 102.96 | "Hanbury Street" 102.96 (f3088); "Spitalfields" 104.31 (f3129) |
| L07 | 109.64-127.46 | 3289-3823 | Ch 1 / Chapman husband (1950,1050) | photo chapman_husband 112.02 (Annie + John Chapman, 1869); tag "FLOWERS · MATCHES · CROCHET" 112.02 | "coachman" 112.02 (f3360) |
| L08 | 127.80-145.39 | 3834-4361 | Ch 1 / paper (2350,1650), headline (1400,250), papers (2350,600), (2350,1150) | paper "TWO WOMEN DEAD / IN EIGHT DAYS" 127.80; photo nichols_headline 138.51 (IPN banner crop); paper "WHITECHAPEL MURDERER" 138.51; paper "LEATHER APRON" 144.56; tag "WHITECHAPEL MURDERER" 138.51; tag "LEATHER APRON" 144.56 | "Whitechapel Murderer" 138.51 (f4155); "Leather Apron" 144.56 (f4336) |
| L09 | 145.75-162.91 | 4372-4887 | Ch 2 / H Division (3800,650), Warren (3050,650), 2,000 (4500,650) | CHAPTER "THE HUNT" card 145.75-148.75; paper "H DIVISION / WHITECHAPEL" 145.75; photo warren 157.83; paper "2,000 PEOPLE / QUESTIONED" 161.87; tag "DONALD SWANSON" 152.23 (no portrait on Commons — name tag + H Division paper); tag "SIR CHARLES WARREN" 157.83; tag "2,000 QUESTIONED" 161.87 | "Donald Swanson" 152.23 (f4566); "Sir Charles Warren" 157.83 (f4734); "two thousand" 161.87 (f4856) |
| L10 | 163.27-180.08 | 4898-5402 | Ch 2 / inquest (3050,1250), doctors (3800,1250) | photo nichols_inquest 163.89; paper "DOCTORS / SURGEONS / BUTCHERS" 163.89; tag "DOCTORS" 163.89 | "doctors" 163.89 (f4916); "statements" 173.83 (f5214); "contradicted" 177.43 (f5322) |
| L11 | 180.46-195.69 | 5413-5870 | Ch 2 / statements (4500,1250), dear_boss_1 (3050,1720) | paper "STATEMENTS / CONTRADICTED / EACH OTHER" 177.43 (L10 end, carried into L11); photo dear_boss_1 184.28 (red ink, 25 Sep 1888); tag "DEAR BOSS" 184.28 | "Central News Agency" 184.28 (f5528) |
| L12 | 196.07-210.78 | 5882-6323 | Ch 2 / dear_boss_2 (3800,1720), next job (4500,1720) | photo dear_boss_2 194.88 (L11 end, carried into L12); paper "THE NEXT JOB / WILL SEE THE LADY'S / EARS CLIPPED OFF" 203.93; tag "JACK THE RIPPER" 194.88; tag "EARS CLIPPED OFF" 203.93 | "Jack the Ripper" 194.88 (f5846) |
| L13 | 211.13-226.00 | 6333-6780 | Ch 2 / name stuck (4500,1250), hoax (3800,650) | paper "THE NAME STUCK" 211.13; paper "PROBABLY A HOAX / A JOURNALIST" 222.17; tag "PROBABLY A HOAX" 222.17 | "ears clipped" 203.93 (f6117); "hoax" 222.17 (f6665) |
| L14 | 226.35-241.82 | 6790-7254 | Ch 3 / double event (450,3750), Stride (450,3300), Berner (950,3300), Dutfield's (1400,3300), discovery (1400,3750) | CHAPTER "THE DOUBLE EVENT" card 226.35-229.35; paper "THE DOUBLE EVENT / 30 SEPTEMBER 1888" 226.35; photo stride_doom 230.85; photo stride_portrait 232.21 (REUSE); photo berner_street 235.24; photo dutfields_yard 235.24; **stamp "KILLED" 235.24 on the Dutfield's Yard photo** (Stride — "found dead in Dutfield's Yard, off Berner Street"); photo berner_discovery_crop 241.19 (top 72% only — body at bottom-right excluded); tag "DUTFIELD'S YARD" 235.24; **vintage insert "THE DOUBLE EVENT" replaces board 226.37-241.83 (f6791-7255)** | "double event" 230.85 (f6925); "Stride" 232.21 (f6966); "Berner Street" 235.24 (f7057); "interrupted" 241.19 (f7235) |
| L15 | 242.17-257.60 | 7265-7728 | Ch 3 / Eddowes (450,3300), Mitre (950,3300), plan (1400,3300), Bishopsgate (450,3750) | photo eddowes_portrait 243.11 (REUSE, PIP engraving); photo mitre_square 245.06; **stamp "KILLED" 245.06 on the Mitre Square photo** (Eddowes — "found dead in Mitre Square"); photo mitre_plan 245.06 (City Police plan 1:45 A.M. — mortuary panel cropped out); photo mitre_street_sketch 245.06; photo bishopsgate 253.78 (modern — Gherkin visible pre-grayscale); tag "MITRE SQUARE" 245.06; tag "CITY OF LONDON POLICE" 245.06 | "Eddowes" 243.11 (f7293); "Mitre Square" 245.06 (f7351); "Bishopsgate" 253.78 (f7613) |
| L16 | 257.94-272.94 | 7738-8188 | Ch 3 / places (1400,3750) | paper "WOLVERHAMPTON / KENT / BERMONDSEY" 260.50; tag "WOLVERHAMPTON · KENT · BERMONDSEY" 260.50 | "Wolverhampton" 260.50 (f7815); "Kent" 265.29 (f7958); "Bermondsey" 267.79 (f8033) |
| L17 | 273.30-286.54 | 8199-8596 | Ch 1 map / graffito (1200,1000), third of a mile (950,3300) | photo graffito 275.47 (Warren's copy of the Goulston writing, ON the Ch1 map); paper "A THIRD OF A MILE / FROM MITRE SQUARE" 279.89; red dashed ROUTE Mitre Sq → Goulston triangle 275.47; red wobble circle on Mitre Sq pin 275.47; red wobble circle on Goulston triangle 275.47 (all three draw while the camera is on the map for the graffito); tag "GOULSTON STREET" 275.47 | "Alfred Long" 275.47 (f8264); "Goulston Street" 275.47 (f8264) |
| L18 | 286.91-304.61 | 8607-9138 | Ch 1 / Juwes (2350,1150), wording (2350,1650) | paper "THE JUWES ARE THE MEN / THAT WILL NOT BE / BLAMED FOR NOTHING" 290.70; paper "THE WORDING / VARIES" 290.70; tag "PC LONG'S VERSION" 290.70 | "Juwes" 290.70 (f8721) |
| L19 | 304.97-320.45 | 9149-9613 | Ch 1 / Warren (2350,1650), washed (2350,600) | photo warren 305.49 (REUSE); paper "WASHED OFF / BEFORE DAWN" 306.70; **stamp "ERASED" 307.0** on the washed paper; tag "WASHED OFF BEFORE DAWN" 306.70 | "Warren" 305.49 (f9164); "washed" 306.70 (f9201) |
| L20 | 320.82-337.37 | 9624-10121 | Ch 3 / Saucy Jacky (950,3300), codding (1400,3300) | photo saucy_jacky 321.43 (postcard front, postmarked 1 Oct 1888); paper "I WAS NOT CODDING / DEAR OLD BOSS" 335.94; tag "SAUCY JACKY" 335.94 | "postcard" 321.43 (f9642); "Saucy Jacky" 335.94 (f10078) |
| L21 | 337.74-353.25 | 10132-10597 | Ch 3 / postmarked (450,3750), never proved (950,3750) | paper "POSTMARKED / 1 OCTOBER 1888" 344.22; paper "NEVER PROVED" 344.22; tag "POSTMARKED 1 OCTOBER 1888" 344.22 | "postmarked" 344.22 (f10326) |
| L22 | 353.59-372.42 | 10607-11172 | Ch 3 / 80,000 (1400,3750), £100 (450,3300) | paper "80,000 LEAFLETS" 354.47; red underline "80,000" 354.47; paper "£100 REWARD" 370.90; tag "80,000 LEAFLETS" 354.47; tag "£100 REWARD" 370.90 | "eighty thousand" 354.47 (f10634); "hundred pounds" 370.90 (f11127) |
| L23 | 372.79-387.81 | 11183-11634 | Ch 4 / Vigilance (2900,2400), Lusk (2150,2400), detectives (2150,2950) | CHAPTER "THE LAST VICTIM" card 372.79-375.79; paper "WHITECHAPEL / VIGILANCE COMMITTEE" 372.79; photo lusk 377.96 (c.1885 portrait); paper "TWO PRIVATE / DETECTIVES" 379.81; tag "GEORGE LUSK" 379.81 | "Vigilance Committee" 377.96 (f11338); "George Lusk" 379.81 (f11394) |
| L24 | 388.18-401.79 | 11645-12053 | Ch 4 / From Hell (2900,2950), 16 Oct (2900,3400), visitor (2150,3400) | photo from_hell 390.26 (16 Oct 1888); paper "16 OCTOBER 1888" 390.26; photo lusk_visitor 396.04 (sketch of the man who visited Mr Lusk); tag "FROM HELL" 390.26; tag "THE MAN WHO VISITED MR LUSK" 396.04 | "George Lusk" 390.26 (f11707); "kidney" 396.04 (f11881) |
| L25 | 402.14-420.48 | 12064-12614 | Ch 4 / hoax (2150,3800), hundreds (2900,3800) | paper "PROBABLY A HOAX" 403.11; paper "HUNDREDS OF LETTERS" 411.67; tag "HUNDREDS OF LETTERS" 411.67 | "hell" 403.11 (f12093); "hundreds" 411.67 (f12350) |
| L26 | 421.00-444.63 | 12630-13038 | Ch 4 / constables (2150,2400), plain-clothes (2900,2400), bloodhounds (2150,2950) | paper "50 EXTRA CONSTABLES" 425.16; paper "6 TO 20 / PLAIN-CLOTHES" 425.16; paper "BLOODHOUNDS / NEVER USED" 433.07; paper "WARREN RESIGNED / NOVEMBER 1888" 441.75; **stamp "RESIGNED" 442.0** on the Warren Resigned paper; tag "WARREN RESIGNED — NOV 1888" 441.75 | "fifty" 425.16 (f12754); "plain clothes" 428.27 (f12848); "bloodhounds" 433.07 (f12992); "resigned" 441.75 (f13252) |
| L27 | 445.10-461.23 | 13353-13836 | Ch 4 / Kelly (2150,3400), Dorset (2900,3400), Barnett (2150,3800), 13 Miller's (2900,3800) | photo kelly_sketch 446.06 (REUSE, PIP artist's impression); photo dorset_street 454.97 (1902); **stamp "KILLED" 454.97 on the Dorset Street photo** (Kelly — "a single small room at thirteen Miller's Court, off Dorset Street"; her body is found in L28, but the place picture is on camera here at the "Miller's Court" word, and the stamp marks the killing place); paper "13 MILLER'S COURT" 454.97; photo barnett 459.71 (pin-size, 150x200); tag "JOSEPH BARNETT" 459.71 | "Mary Jane Kelly" 446.06 (f13381); "Miller's Court" 454.97 (f13649); "Joseph Barnett" 459.71 (f13791) |
| L28 | 461.60-477.45 | 13848-14323 | Ch 4 / 29 shillings (2150,2400), 10:45 (2900,2400) | paper "29 SHILLINGS / SIX WEEKS BEHIND" 463.91; red underline "29 SHILLINGS" 463.91; paper "10:45 A.M. / 9 NOVEMBER 1888" 470.02; tag "29 SHILLINGS" 463.91; tag "THOMAS BOWYER" 470.02; **vintage insert "THIRTEEN MILLER'S COURT" replaces board 461.60-477.45 (f13848-14324)** | "twenty nine" 463.91 (f13917); "Thomas Bowyer" 470.02 (f14100); "looked through" 474.34 (f14230) |
| L29 | 477.80-487.44 | 14334-14623 | Ch 4 / Kelly (2150,2950), inside (2900,2950) | photo kelly_sketch 477.80 (REUSE); paper "INSIDE HER OWN ROOM" 477.80 | L29 start 477.80 (f14334) |
| L30 | 487.89-499.19 | 14636-14975 | Ch 4 / stopped (2150,3400), died? (2900,3400), screen | paper "THE MURDERS STOPPED" 487.89; paper "DIED? / LOCKED AWAY? / LEFT LONDON? / STOPPED?" 488.24; THESIS overlay 489.5-497.5; tag "NOBODY KNOWS WHY" 488.24 | "stopped" 488.24 (f14647) |
| L31 | 499.57-518.65 | 14987-15559 | Ch 5 / 11 deaths (3750,2950), only five (4350,2950), Tabram (3750,2400), George Yard (4350,2400) | CHAPTER "NO NAME" card 499.57-502.57; paper "11 DEATHS / IN THE FILE" 501.79; paper "ONLY FIVE / LINKED" 501.79; photo tabram_alive 511.75 (IPN, seen drinking with soldiers); photo george_yard 511.75 (REUSE, lodgings); tag "EMMA SMITH — APRIL 1888" 510.49 (document card + map — no portrait); tag "MARTHA TABRAM — AUGUST 1888" 511.75 | "eleven" 501.79 (f15053); "Emma Smith" 510.49 (f15314); "Martha Tabram" 511.75 (f15352) |
| L32 | 519.00-533.08 | 15570-15992 | Ch 5 / suspects (3750,3400), not one (4350,3400) | paper "100+ SUSPECTS" 519.38; paper "NOT ONE / EVER CHARGED" 524.89; tag "100+ SUSPECTS" 519.38 | "hundred suspects" 519.38 (f15581); "charged" 524.89 (f15746) |
| L33 | 533.66-557.71 | 16009-16731 | Ch 5 / Macnaghten (3750,3800), memo (4350,3800), Druitt (3750,2400), Kosminski (3750,2950), Ostrog (4350,2400) | photo macnaghten 538.61 (Vanity Fair caricature, Leslie Ward, 1908); photo macnaghten_memo 538.61 (23 Feb 1894 memorandum); photo druitt 543.56 (c.1875-76); paper "AARON KOSMINSKI / POLISH HAIRDRESSER / COMMITTED 1891 / NO PHOTOGRAPH" 549.24 (no photograph known); photo ostrog 554.15 (1870s); tag "MACNAGHTEN — 23 FEB 1894" 538.61; tag "DRUITT — TIMING ONLY" 543.56 | "Macnaghten" 538.61 (f16158); "Druitt" 543.56 (f16306); "Thames" 546.82 (f16404); "Kosminski" 549.24 (f16477); "Ostrog" 554.15 (f16624) |
| L34 | 558.20-574.77 | 16746-17243 | Ch 5 / Druitt paper (4350,2950), Ostrog paper (3750,3400), closest (4350,3400) | paper "DRUITT — TIMING ONLY" 558.20; paper "OSTROG — IN FRANCE" 558.20; red X over "OSTROG" 566.50 (camera visits the Ostrog paper on manual key 566.50 so the X draws in frame); paper "THE CLOSEST THING / TO AN OFFICIAL SHORTLIST" 558.20; tag "OSTROG — IN FRANCE" 556.83 | "Ostrog" 565.09 (f16952); "ruled out" 566.50 (f16995) |
| L35 | 575.12-592.25 | 17253-17767 | Ch 5 / journal (4350,2400), DNA (3750,2400) | paper "JOURNAL OF / FORENSIC SCIENCES / MARCH 2019" 579.90; paper "DNA / FROM A SHAWL" 585.98; tag "JARI LOUHELAINEN" 579.90; tag "DAVID MILLER" 581.54 | "Louhelainen" 579.90 (f17397); "Miller" 581.54 (f17446); "shawl" 585.98 (f17579) |
| L36 | 592.63-612.63 | 17778-18378 | Ch 5 / not in the (3750,2950), shared by (4350,2950) | paper "NOT IN THE / POLICE INVENTORY" 593.16; paper "SHARED BY / THOUSANDS" 593.16; tag "NOT IN THE INVENTORY" 593.16; tag "EXPRESSION OF CONCERN" 611.41 | "disputed" 593.16 (f17794); "mitochondrial" 599.50 (f17985); "concern" 611.41 (f18342) |
| L37 | 613.00-633.51 | 18390-19005 | Ch 5 / solved (3750,3400), two forces (3750,3800), no weapon (4350,3400) | paper "CASE SOLVED?" 613.07; red X over "SOLVED" 613.92; paper "TWO POLICE FORCES / DIVIDED THE GROUND" 617.95; paper "NO WEAPON / EVER FOUND" 622.96; tag "NO WEAPON EVER FOUND" 622.96 | "case" 613.07 (f18392); "solved" 613.92 (f18417); "forensic" 617.95 (f18538); "weapon" 622.96 (f18688); "divided" 629.73 (f18891) |
| L38 | 633.89-652.81 | 19016-19584 | Ch 5 / The Five (4350,3800), Baillie (3750,2400) | paper "THE FIVE / HALLIE RUBENHOLD / 2019" 639.34; paper "BAILLIE GIFFORD PRIZE / FOR NON-FICTION" 650.84; tag "THE FIVE — HALLIE RUBENHOLD" 639.34 | "Rubenhold" 639.34 (f19180); "Baillie Gifford" 650.84 (f19525) |
| L39 | 653.17-673.28 | 19595-20198 | Ch 5 / Kew (3750,2950), thousands (4350,2950), never closed (3750,3400) | photo kew 655.49 (modern — plaza with globe sculpture + archive building); paper "THOUSANDS OF PAGES" 655.49; paper "NEVER FORMALLY CLOSED / SIMPLY ARCHIVED" 660.59; tag "THE NATIONAL ARCHIVES — KEW" 655.49 | "Kew" 655.49 (f19664); "thousands of pages" 656.14 (f19684); "archived" 660.59 (f19817) |
| L40 | 673.64-689.28 | 20209-20678 | whole world | NETWORK REVEAL 673.64 — camera pulls back to the whole world (zoom 0.26, centre 2500,2050 — fits 5000x4100); paper "FIVE NAMES / FIVE DATES" 673.64; all tags return; TITLE_GLITCH 684.28-689.28 | "Nichols" 673.64 (f20209); "Chapman" 676.09 (f20282); "Stride" 678.23 (f20346); "Eddowes" 679.13 (f20373); "Kelly" 681.82 (f20454) |

## Vintage inserts (vintage_engine.py)

| Insert | Film time | Frames | Structure |
|---|---|---|---|
| THE DOUBLE EVENT | 226.37-241.83 | 6791-7255 | L14 — schematic Whitechapel map, two red dots (Berner St 1:00 A.M., Mitre Sq 1:45 A.M.), night street with PC Watkins signalling, intertitle "THE DOUBLE EVENT." (board renders through; camera glides underneath). **Stride KILLED stamp in the street scene at 235.24** (see KILLED stamps round below) — the board's own Stride stamp at 235.24 is inside this window and is replaced by the insert at the join, so the stamp the viewer sees is the one in the insert. |
| THIRTEEN MILLER'S COURT | 461.60-477.45 | 13848-14324 | L28 — schematic Miller's Court off Dorset Street with the broken window circled, the court at night with Bowyer looking through the window at 474.34, intertitle "THIRTEEN MILLER'S COURT." (board renders through; camera glides underneath) |

## Proof fix round (proof v01, run 46127684720 — 60 s, 1,800 f)

Pixel-check of proof v01 found 7 defects, all fixed in the build (audit
now 100%, incl. new mark-visibility / tag-text / tag-anchor checks):

1. Chapter-card subs duplicated their chapter's first paper ("FIVE WOMEN IN
   TEN WEEKS" over the identical L01 paper; "THIRTY SEPTEMBER 1888" over the
   L14 paper) — subs changed to "LONDON · 1888" and "TWO WOMEN · ONE NIGHT".
2. Tag red anchor dots landed on faces and on paper text (Stride's cheek
   read as a blemish/blood spot) — anchors now step outward to a spot clear
   of every paper/portrait rect (see Verification); map pins, street photos
   and letters keep their anchor.
3. FOUR PENCE underline fired at 34.33 while the camera was mid-pan to
   george_yard — george_yard moved 31.99 → 39.23 ("and", dock workers) and a
   manual camera key at 34.83 holds the L02 paper through the underline.
4. Route (Mitre → Goulston) + both ellipses drew while the camera was off
   the Ch1 map and were never visible — all three now draw at 275.47 with
   the camera on the map for the graffito (graffito moved to (1200,1000));
   the Dorset St ellipse was dropped (camera never returns to the map).
5. ERASED stamp sat on the JUWES paper's position (2350,1150), off-frame at
   307.0 — moved to the WASHED OFF paper (2350,600).
6. RESIGNED stamp sat on the from_hell photo (2900,2950), off-frame at
   442.0 — new paper "WARREN RESIGNED / NOVEMBER 1888" at (2150,3400)
   t0 441.75; stamp and tag moved onto it.
7. OSTROG X drew off-frame at 566.50 — manual camera key 566.50 visits the
   Ostrog paper. Also fixed in the same round: the WHITECHAPEL tag anchored
   off-frame at (1250,850) → (1900,850); the GOULSTON STREET tag fired at
   279.89 after the camera left the map → 275.47; the MARTHA TABRAM tag
   anchored at the TABRAM paper while the camera was on the tabram_alive
   photo → re-anchored to the photo; the NOBODY KNOWS WHY tag anchored at
   the kelly_sketch while the camera was on the DIED? paper → re-anchored
   to that paper. Several other tags (CITY OF LONDON POLICE, £100 REWARD,
   EMMA SMITH) were also never visible in the original and are now in
   frame at t0+0.4.

## KILLED stamps round (user rule 2026-11-28 ~01:17 PST)

The user: when the narration says people were killed, the scene shows a
PLACE picture with a red KILLED stamp pasted on it (his example: narration
"16 girls were killed" → a graveyard pic with the stamp). Mortuary photos,
dead bodies and gore are OUT entirely — the ASSETS.md ban stands. The stamp
marks the place, never a body. Kaz diagonal red stamp grammar, reusing the
engine's existing `make_stamp` machinery (rot -12°, slam 1.6→1.0 over 0.2 s,
camera shake 0.35 s + RGB split 0.2 s via SHAKE_TIMES).

Five KILLED stamps, one per canonical murder, firing at the place-name word
while the camera is on that place picture:

| Victim | Place picture | Stamp centre | Film t0 | Word |
|---|---|---|---|---|
| Nichols | bucks_row.jpg | (950,1050) | 87.69 | "Buck's Row" (L05) |
| Chapman | hanbury_street.jpg | (1500,1050) | 102.96 | "Hanbury Street" (L06) |
| Stride | dutfields_yard.jpg | (1400,3300) | 235.24 | "Berner Street" (L14) |
| Eddowes | mitre_square.jpg | (950,3300) | 245.06 | "Mitre Square" (L15) |
| Kelly | dorset_street.jpg | (2900,3400) | 454.97 | "Miller's Court" (L27) |

No stamp for Emma Smith / Martha Tabram (L31): the narration names them
only as disputed entries in the eleven-death file, never reports their
killing and never names the place of their deaths. No stamp for Druitt
(L33): a suspect whose body was pulled from the Thames, not a Ripper
victim. No new stamp at L40: it only recaps the five names/dates.

Total stamps now 7: 5× KILLED + ERASED (307.0) + RESIGNED (442.0).
SHAKE_TIMES = (87.69, 102.96, 235.24, 245.06, 307.0, 442.0, 454.97).

**Stride stamp vs vintage insert 1 (the catch):** the Stride board stamp at
235.24 (frame 7057) falls INSIDE insert 1 "double" (frames [6791,7255)) —
the board renders through that range but the join SPLICES the vintage
insert in, replacing the board frames, so the board Stride stamp would be
invisible in the final film. Fix: the vintage insert carries its own
KILLED stamp — in `street_double`, a diagonal red "KILLED" stamp slams in
at (960,220) at film 235.24 (the "Berner Street" word), in the sky above
the facades, clear of the constable (head ~y470) and both lampposts
(x=420, 1500), and persists until the intertitle at 238.5. (First placed
at (960,180) — proof v03 stills measured red pixels at y=0, i.e. the
stamp's top border was clipped by the frame edge; moved to y=220.) The
board stamp is kept as well (it is in the full-render parts and the audit
requires it). The insert stamp is verified by vintage stills rendered in
the proof workflow (`vintage_engine.py stills double 235.5,236.5`), not by
the board proof — the board proof does not render vintage inserts. The
other four KILLED stamps are all outside both insert windows (Kelly
454.97 / f13649 is ~200 frames before insert 2 starts at 13848; Eddowes
245.06 / f7351 is 96 frames after insert 1 ends at 7255), so they are
visible on the board.

**Stamp fade-outs (proof v03 defect):** stamps persist once slammed, but
the board reuses positions — a later card arriving at a stamp's position
covers the stamped card, and the stamp ends up on the WRONG card. Proof
v03 caught two cases in pixels: the Stride stamp on the Mitre Square
plan (f460 — two KILLED stamps side by side) and the RESIGNED stamp on
the Kelly sketch (f440/f455 — "ED" on her portrait). Fix: each stamp
carries an optional fade-out time t1 (0.5 s fade ending at t1); the stamp
fades out as the covering card arrives. Stride KILLED fades at 245.06
(mitre_plan covers Dutfield's Yard), Eddowes KILLED at 279.89 (the A
THIRD OF A MILE paper covers Mitre Square — the saucy_jacky letter at
321.43 is a later cover at the same position, so the earliest cover
governs), Kelly KILLED at 488.24 (DIED? paper covers Dorset
Street), RESIGNED at 446.06 (kelly_sketch covers the WARREN RESIGNED
paper). Nichols, Chapman and ERASED sit on positions never reused, so
they persist to the end of the film (t1=None). The audit checks this: a
stamp whose position is reused by a later card MUST have t1 ≤ that
card's t0.

## Counts

- Cards on the board: 102 (41 photo placements — 34 unique photos + 7 reuses — + 61 paper cards).
- Tags: 54. Red strings: 0. Red dashed routes: 1 (Mitre Square → Goulston Street, on the Ch1 map, drawn 275.47 while the camera is on the map for the graffito). Red wobble circles: 2 (Mitre Sq 275.47, Goulston triangle 275.47 — the Dorset St circle was dropped: the camera never returns to the Ch1 map after L17). Red X marks: 2 ("OSTROG" 566.50, "SOLVED" 613.92). Red underlines: 3 (FOUR PENCE 34.33, 80,000 354.47, 29 SHILLINGS 463.91). Stamps: 7 (5× "KILLED" — Nichols 87.69 on bucks_row, Chapman 102.96 on hanbury_street, Stride 235.24 on dutfields_yard, Eddowes 245.06 on mitre_square, Kelly 454.97 on dorset_street — + "ERASED" 307.0 on the WASHED OFF paper (2350,600) and "RESIGNED" 442.0 on the WARREN RESIGNED paper (2150,3400)). Plus 1 KILLED stamp inside vintage insert 1 (street scene, 235.24, for Stride — the board Stride stamp is replaced by the insert at the join).
- Camera keys: 146 (pairs: move + slow drift per beat, eased, zoom in log space; plus 2 manual keys — 34.83 holding the L02 paper for the FOUR PENCE underline, 566.50 visiting the Ostrog paper for its X).
- Chapter cards: 5. Warning: 1. Disclaimer: 1. Thesis: 1. End title: 1.
- Dense coverage: every one of the 40 lines gets a visual change (new card, tag, mark or camera move); the longest card/tag/mark gap is 18.25 s (L36, 593.16 → 611.41, bridged by the camera drift key at 597.16) — the L07→L08 gap was closed by adding the "TWO WOMEN DEAD / IN EIGHT DAYS" paper at 127.80.

## Dropped / not used (do NOT substitute a wrong image)

| File / wanted | Lines | Why dropped |
|---|---|---|
| swanson.jpg (wanted) | L09 | No portrait of Donald Swanson found on Commons. Dropped; L09 is covered by the name tag + H Division paper + map. |
| kosminski.jpg (wanted) | L33 | No photograph of Aaron Kosminski is known. Dropped; covered by the paper card "AARON KOSMINSKI / POLISH HAIRDRESSER / COMMITTED 1891 / NO PHOTOGRAPH". |
| louhelainen.jpg / miller.jpg / edwards.jpg / rubenhold.jpg (wanted) | L35-38 | No photos sourced. Dropped; covered by document/paper cards. |
| emma_smith.jpg (wanted) | L31 | No portrait of Emma Smith. Dropped; covered by the document card + map. |
| thames_1888.jpg (wanted) | L33 | No period engraving of the Thames found; modern Thames photos rejected as era-clashing. Dropped; covered by map + paper card. |
| police_leaflet.jpg (wanted) | L22 | No facsimile of the 80,000-leaflet drop found. Dropped; covered by the "80,000 LEAFLETS" paper card. |
| mortuary photos of Nichols, Chapman, Stride, Eddowes; Kelly's Miller's Court crime-scene photo | — | BANNED by the screen standard (bodies/gore). Never used, never copied to `projects/jack-doc/assets/`. The Commons file "Catherine Eddowes123.jpg" was downloaded to /tmp, VIEWED, and confirmed to be a mortuary photo — it stays out. |
| Full newspaper pages (IPN/PIP) | — | Provenance only, in `projects/jack-doc/sources/` — the engine must NEVER load them (they contain body depictions). Only the verified-safe crops in `assets/` are used. |
| mitre_plan.jpg mortuary panel | L15 | The Foster sketch panel (3:45 A.M., nude mutilated figure) was cropped OUT of the plan in place; the plan crop used is the street plan only. |

FACT-NOTES corrections found at build (recorded in ASSETS.md): (1) Annie
Chapman DOES have a life portrait (chapman_1869.jpg + chapman_husband.jpg) —
the "only a mortuary photo survives" line was wrong for her. (2) George Lusk
DOES have a portrait (lusk.jpg). (3) Nichols, Stride, Eddowes have no life
portrait: engraved newspaper portraits, labelled as engravings. (4) The
Tabram IPN file's Commons date field says 1889 but the issue is 18 Aug 1888.

## Photo weak spots (judge at stills)

- Small files, pin-size ONLY (do not blow them up): chapman_1869.jpg
  272x352, barnett.jpg 150x200, nichols_headline.jpg (1370x50 banner strip),
  macnaghten.jpg 300x500, ostrog.jpg 349x459, bucks_row.jpg 358x539.
- berner_discovery_crop.jpg: top 72% only — the body at bottom-right is
  excluded; verify at stills that no body is visible.
- stride_mitre.jpg: distant aftermath detail with a small dark ground stain
  and an arrow — the only blood-adjacent mark in the film; verify at stills
  it reads as a distant stain, no body.
- mitre_plan.jpg: cropped in place to 1400x1329 — the mortuary sketch panel
  is removed; verify at stills it is gone.
- hanbury_street.jpg: titled 1888 but Commons notes road markings suggest
  after 1918 — it shows the same buildings; do not label it with a date.
- bishopsgate.jpg / kew.jpg / thrawl_street.jpg: modern photos of the
  locations (2012 / 2019 / 1973) — acceptable as contemporary location
  photos; do not label them with a date.
- booth_map.jpg: 1898-99 poverty map, board background only — never dated
  on screen.
- kelly_sketch.jpg: a Penny Illustrated Paper ARTIST'S IMPRESSION (24 Nov
  1888), not a photograph — the broken window is at the left of the image.
- Map pins are ESTIMATES off the annotated OS sheet — verify each pin sits
  on the right place at stills and correct the fractions if not.
- If a photo fails at stills, change the treatment (smaller, darker, tighter
  frame) — do not invent a new photo. No on-screen credit line anywhere.

## X-mark / underline measurement note

X centres/sizes and underline endpoints were measured off the paper cards'
Courier Prime Bold text metrics with PIL (same font/size/positions as
`make_paper`): text starts at card-relative x = 36*R px, lines step
sz*R*1.7, word offsets from `font.getlength` (monospace advance).
Underline y = baseline + 0.18*sz (just under the baseline). XMARKS are
word-level (the word itself, not the whole paper) — "OSTROG" (3575.8,
3308.0, hw 74.8, hh 22.3) and "SOLVED" (3727.9, 3310.0, hw 82.0, hh 24.8).
UNDERLINES — "FOUR PENCE" (2111.0, 1128.1)-(2374.8, 1128.1), "80,000"
(1161.0, 3662.2)-(1304.9, 3662.2), "29 SHILLINGS" (1911.0, 2312.2)-(2198.8,
2312.2). If a paper card's lines change, re-measure its X/underline.

## Verification (local, no rendering)

- `python -m py_compile board_engine.py` — passes. Same for
  `vintage_engine.py`.
- Static AST check — 146 camera keys (strictly increasing, all in
  [0, 689.28]); 54 tags; 0 strings; 1 route; 2 circles; 2 X; 3 underlines;
  5 chapter cards; warning 0.0-5.0 + disclaimer 5.0-10.0; stamps 7
  (5× KILLED 87.69 / 102.96 / 235.24 / 245.06 / 454.97 + ERASED 307.0 /
  RESIGNED 442.0), SHAKE_TIMES = (87.69, 102.96, 235.24, 245.06, 307.0,
  442.0, 454.97); 41 photo placements + 61 paper cards = 102 cards;
  all 42 copied asset files exist, no missing files; every line L01-L40 has
  a visual event; `sources/` files are absent from the IMG dict. The audit
  also checks every mark (underline / X / route / ellipse / stamp) draws
  in-frame, every tag's text box is in frame at t0+0.4, and no tag anchor
  sits inside a portrait/paper card (red dot on a face or on paper text).
  Every KILLED stamp must land on a place photo (bucks_row /
  hanbury_street / dutfields_yard / mitre_square / dorset_street — never a
  paper, never a portrait, never a body photo). The audit also checks
  vintage_engine.py carries the Stride KILLED stamp in the double insert's
  street scene (235.24) — the board Stride stamp is replaced by the insert
  at the join, so the insert stamp is what the viewer sees.
  Tag anchors are placed by a step-outward rule in the build script: from
  the card centre, step out in the four directions until >=10 world units
  clear of every paper/portrait rect, keeping the spot with the shortest
  leader line to the text (text stays where the original design put it,
  clamped in-frame).
- B&W audit grep: `convert("L")` in `make_card` (unconditional) and in
  `_gray_map` (both maps); no `sepia` code path, no `gray=`/`sepia=` param.
- NOT verified locally (nothing renders on this machine): runtime import of
  `board_engine.py` / `vintage_engine.py` and any frame render — that
  happens on GitHub. Proof frames must be pixel-checked for ~0 channel
  spread in photo/map regions (median ≤ 5, p99 ≤ 10).
