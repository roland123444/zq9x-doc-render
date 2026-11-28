# POMPEII — BEAT LIST (film plan for the board + vintage engines)

> v02 LAYOUT (2026-11-28, no-stacking fix — user rule: no card sits on top of another card): the v01 layout reused 39 slots for 113 cards (173 overlapping pairs); the board is now 10700x6000 and every card has its OWN spot (packed in narration order into 11 columns, x = 2600 + 750*k, 150px vertical gaps), 0 overlaps. The slot letters (A–AM) in the card table below are the v01 positions and are SUPERSEDED — the live positions are the explicit (x, y) centres in `card_specs.py`. Herculaneum KILLED stamp slams with its photo at 377.34 (not 380.20). Audit §24 (board-layout, whole timeline) passes.

Film: voice 662.65s → DUR 672.67s = **20,180 frames** (8 chunks: 2523×4 + 2522×4).
Warning 0.0–5.0, disclaimer 5.0–10.0 (79 AD text). Chapters (5):
(10.0, "THE CITY", "POMPEII · BEFORE THE MOUNTAIN WOKE"),
(172.98, "THE ERUPTION", "DAY ONE · THE PUMICE FALLS"),
(317.94, "DAY TWO", "THE SECOND PHASE"),
(442.18, "THE DATE", "AUGUST — OR OCTOBER?"),
(498.74, "LOST AND FOUND", "SEVENTEEN HUNDRED YEARS LATER").
Reveal 652.67 (L40), title 667.67 ("POMPEII:" / "WHAT REALLY HAPPENED" / "79 AD · ONE MOUNTAIN · ONE DAY").
Thesis paper = L39 card ("MOST OF POMPEII RAN." / "THE ONES WHO STAYED" / "ARE THE ONES WE SEE.").

## VINTAGE INSERTS (painting type — Ken Burns over a public-domain painting + intertitle)
- Insert 1 "ERUPTION" (John Martin, 1822): L09 only, frames **[4342, 4767)** (425f). S1 slow zoom 0–150f, S2 slow pan 150–425f, intertitle at 330f: "A CLOUD LIKE A PINE TREE." / "ONE O'CLOCK IN THE AFTERNOON".
- Insert 2 "SURGES" (Bryullov, 1830–33): L21 only, frames **[9951, 10360)** (409f). S1 slow zoom 0–145f, S2 slow pan 145–409f, intertitle at 315f: "SIX SURGES." / "250 — 300 DEGREES".
- Proof stills: insert1 f4402 (S1), f4592 (S2), f4722 (IT); insert2 f10011 (S1), f10191 (S2), f10321 (IT).

## MAPS (board background, fixed)
- bay_map (1794 Gulf of Naples, PD): (500,350) 1500×986. Pins: POMPEII, HERCULANEUM, STABIAE, MISENUM, NAPLES, VESUVIUS (fractions to verify at stills).
- pompeii_plan (Latapie 1776, PD): (275,2150) 1100×1473. Pins: FORUM, AMPHITHEATRE, TEMPLE OF ISIS, HOUSE OF THE FAUN, GARDEN OF THE FUGITIVES (fractions to verify at stills).

## KILLED STAMPS (3 — on place pictures only, where the narration reports deaths)
- riot_fresco (AD 59 riot deaths, L04) — stamp at the "killed" word time.
- fugitives (13 victims, L23) — stamp at the "thirteen" word time.
- herculaneum (300 in the vaults, L24) — stamp at the "three hundred" word time.
Pliny the Elder (L16) gets NO stamp — he died in the eruption, he was not killed by anyone; a KILLED stamp would misread as murder.

## CARDS (kind, content, slot, trigger word)
Slots: left-top A(325,650) B(325,1150) C(325,1650) D(2350,600) E(2350,1150) F(2350,1650);
right-top G(3050,650) H(3800,650) I(4500,650) J(3050,1250) K(3800,1250) L(4500,1250) M(3050,1720) N(3800,1720) O(4500,1720);
bottom-left P(450,3300) Q(950,3300) R(1400,3300) S(450,3750) T(950,3750) U(1400,3750);
centre V(2150,2150) W(2900,2150) X(2150,2400) Y(2900,2400) Z(2150,2950) AA(2900,2950) AB(2150,3400) AC(2900,3400) AD(2150,3800) AE(2900,3800);
bottom-right AF(3750,2400) AG(4350,2400) AH(3750,2950) AI(4350,2950) AJ(3750,3400) AK(4350,3400) AL(3750,3800) AM(4350,3800).
t0 = film time of the trigger word (computed from voice/words.json by the generator; verified word starts).

- L01: paper D "A MOUNTAIN / NO ONE ALIVE / HAD EVER SEEN ERUPT" (trig: mountain); photo C vesuvius (trig: alive)
- L02: paper E "FIFTEEN THOUSAND PEOPLE / INSIDE WALLS THREE KM AROUND" (trig: fifteen); photo F forum (trig: Roman); paper A "BATHS AND BARS / BAKERIES AND A FORUM" (trig: baths); photo B house_faun (trig: houses); photo C thermopolium (trig: bars)
- L03: paper D "SEVEN HUNDRED YEARS OLD / OSCAN · SAMNITE · ROMAN" (trig: seven); paper E "SULLA BESIEGED IT / 80 BC · ROMAN COLONY" (trig: Sulla); photo F vettii (trig: veterans)
- L04: photo A amphitheatre (trig: amphitheatre); paper B "AD 59 / RIOT IN THE AMPHITHEATRE" (trig: fifty); paper E "GAMES BANNED / TEN YEARS" (trig: banned); STAMP riot_fresco (trig: killed)
- L05: photo C quake_relief (trig: earthquake); paper D "5 FEBRUARY AD 62 / EARTHQUAKE" (trig: sixty); photo F temple_isis (trig: Isis); paper E "SENECA RECORDED IT / REBUILDING STILL UNFINISHED" (trig: Seneca); paper A "LUCIUS CAECILIUS JUCUNDUS / HAD THE QUAKE PAINTED" (trig: Jucundus, t0 85.60); paper B "SEVENTEEN YEARS LATER / BUILDERS STILL REPAIRING" (trig: seventeen, t0 93.89) — added 2026-11-28 to close the 20.21s gap (81.66→101.87); 113 cards total
- L06: paper A "TREMORS FOR DAYS / NOBODY PANICKED" (trig: trembling); paper B "THEY HAD NO IDEA / IT WAS A VOLCANO" (trig: idea)
- L07: photo C vesuvius_1913 (trig: slopes); paper D "VINES ON ITS SLOPES / VILLAS ON THE MOUNTAIN" (trig: farmed); paper E "NO ONE ALIVE / HAD SEEN IT ERUPT" (trig: seen)
- L08: photo F pliny_reproved (trig: Pliny); paper A "PLINY / SEVENTEEN YEARS OLD" (trig: seventeen); paper B "PLINY THE ELDER / ADMIRAL OF THE FLEET" (trig: Elder)
- L09: INSERT 1 (John Martin) [4342,4767)
- L10: photo C vesuvius (trig: cloud); paper D "33 KILOMETRES / INTO THE SKY" (trig: thirty); paper E "THE PUMICE / BEGAN TO FALL" (trig: pumice)
- L11: paper G "PLINY THE ELDER / ORDERED THE FLEET TO SEA" (trig: Elder); paper H "TO RESCUE / AND TO SEE" (trig: rescue)
- L12: photo I misenum (trig: closer); paper J "ASH AND PUMICE / ON THE SHIPS" (trig: ash); paper K "STABIAE / POMPONIANUS'S HOUSE" (trig: Stabiae)
- L13: paper G "PUMICE ALL AFTERNOON / INTO THE NIGHT" (trig: afternoon); paper H "ROOFS GAVE WAY / UNDER ITS WEIGHT" (trig: roofs); paper I "394 BODIES / IN THE PUMICE" (trig: three)
- L14: paper J "MOST PEOPLE RAN / THE PUMICE GAVE THEM HOURS" (trig: ran); paper K "MOST OF POMPEII / DID NOT DIE" (trig: majority)
- L15: photo M stabiae (trig: Stabiae); paper N "STABIAE THAT NIGHT / DINNER AND A BATH" (trig: dinner); paper O "THE HOUSE SHOOK / THE MOUNTAIN BLAZED" (trig: shook)
- L16: paper G "HE COLLAPSED / ON THE BEACH" (trig: collapsed); paper H "WHOLE AND UNINJURED / MORE ASLEEP THAN DEAD" (trig: whole); paper I "ASTHMA OR HEART / STILL ARGUED" (trig: asthma)
- L17: paper J "MISENUM / THE SHAKING GREW WORSE" (trig: shaking); paper K "READING LIVY / WHILE THE EARTH SHOOK" (trig: Livy)
- L18: paper P "THE DARKNESS CAME / ASH FELL SO THICK" (trig: darkness); paper Q "SHAKE IT OFF / OR BE BURIED" (trig: shake); paper R "RUN ON ALONE / HE REFUSED" (trig: alone)
- L19: paper S "THE SEA SUCKED BACK / A BLACK CLOUD" (trig: sea); paper T "WALKED ON / THROUGH THE DARK" (trig: walked)
- L20: paper U "THE SUN DID NOT RISE / THE SKY STAYED BLACK" (trig: sun); paper P "THE COLUMN COLLAPSED / THE SECOND PHASE" (trig: column)
- L21: INSERT 2 (Bryullov) [9951,10360)
- L22: paper Q "250 — 300 DEGREES / DIED IN SECONDS" (trig: two); paper R "THERMAL SHOCK / NOT SUFFOCATION" (trig: thermal)
- L23: photo S fugitives (trig: thirteen); paper T "650 BODIES / IN THE SURGE DEPOSITS" (trig: six); paper U "THIRTEEN PEOPLE / GARDEN OF THE FUGITIVES" (trig: thirteen); STAMP fugitives (trig: thirteen)
- L24: photo P herculaneum (trig: Herculaneum); paper Q "300 IN THE VAULTS / HERCULANEUM" (trig: three); photo R oplontis (trig: Oplontis); paper S "54 IN ONE STOREROOM / OPLONTIS" (trig: fifty); STAMP herculaneum (trig: three)
- L25: paper X "4 — 6 METRES / OF PUMICE AND ASH" (trig: four); paper Y "20 METRES / AT HERCULANEUM" (trig: twenty); paper Z "GONE FROM THE MAP / A GREY DESERT" (trig: gone)
- L26: paper AA "1,150 BODIES FOUND / ABOUT 2,000 DEAD" (trig: bodies); paper AB "THE TRUE TOLL / NOT KNOWN" (trig: true); paper AC "UP TO 16,000 / ACROSS THE BAY" (trig: sixteen)
- L27: paper AD "172 SURVIVORS / TRACED BY NAME" (trig: seventy); paper AE "ABOUT 3,000 PEOPLE / GOT OUT IN TIME" (trig: three); paper X "SOME CAME BACK / TO LIVE AMONG THE RUINS" (trig: back)
- L28: photo Y pliny_manuscript (trig: letter); paper Z "24 AUGUST / FROM PLINY'S LETTER" (trig: twenty); paper AA "17 OCTOBER / CHARCOAL NOTE, 2018" (trig: seventeen); paper AB "AUTUMN FRUITS / HEAVY CLOTHES" (trig: autumn)
- L29: paper AC "WE TELL IT AS / THE TRADITION GIVES IT" (trig: tell); paper AD "THE MANUSCRIPTS / ALMOST ALL SAY 24 AUGUST" (trig: manuscripts); paper AE "WE DO NOT KNOW / FOR CERTAIN" (trig: know)
- L30: paper X "PLINIAN / NAMED AFTER PLINY" (trig: Plinian); paper Y "THE ONLY EYEWITNESS / ACCOUNT FROM THE ANCIENT WORLD" (trig: only)
- L31: paper AF "1,700 YEARS BURIED / 1599 · FONTANA" (trig: hundred); paper AG "1748 / DIGGING BEGAN" (trig: forty); paper AH "CHARLES OF BOURBON / THE KING'S DIGGERS" (trig: Charles)
- L32: photo AI street (trig: town); paper AJ "NOT A PALACE / A TOWN" (trig: palace); photo AK bread (trig: bread); paper AL "BREAD IN THE OVENS / A CHILD'S DOODLE" (trig: ovens); photo AM villa_mysteries (trig: frescoes)
- L33: photo AF fiorelli (trig: Fiorelli); paper AG "1863 / FIORELLI" (trig: eighteen); paper AH "A HOLLOW IN THE ASH / BONES AT THE BOTTOM" (trig: hollow); paper AI "LIQUID PLASTER / THE SHAPE OF A PERSON" (trig: plaster)
- L34: paper AJ "104 CASTS / SINCE THEN" (trig: hundred); paper AK "A MOTHER AND HER CHILD / A FAMILY THAT DIED TOGETHER" (trig: mother); paper AL "THE STORIES WE INVENTED / BECAME FAMOUS" (trig: stories)
- L35: paper AM "2024 · DNA / ELENA PILLI" (trig: twenty); paper AF "THE 'MOTHER' WAS A MAN / NOT RELATED TO THE CHILD" (trig: mother); paper AG "THREE OF FOUR / NOT A FAMILY" (trig: three)
- L36: paper AH "ALL FIVE WERE MEN / EASTERN MEDITERRANEAN" (trig: five); paper AI "DNA SHOWS SEX AND FAMILY / NOT WHO THEY LOVED" (trig: DNA)
- L37: photo AJ aerial (trig: dug); paper AK "TWO THIRDS DUG / 44 OF 66 HECTARES" (trig: two); paper AL "2.5 MILLION VISITORS / EVERY YEAR" (trig: million); paper AM "APRIL 2024 / A BLUE SHRINE ROOM" (trig: April)
- L38: photo AF vesuvius_1944 (trig: Vesuvius); paper AG "LAST ERUPTED 1944 / WATCHED AROUND THE CLOCK" (trig: nineteen); paper AH "HUNDREDS OF THOUSANDS / IN THE RED ZONE" (trig: hundreds)
- L39: paper AI "MOST OF POMPEII RAN." / "THE ONES WHO STAYED" / "ARE THE ONES WE SEE." (trig: most) — THESIS
- L40: paper AJ "THE MOUNTAIN IS STILL THERE / THE CITY IS STILL BEING DUG" (trig: mountain); paper AK "WILL THEY RUN / IN TIME?" (trig: run)

## TAGS (~40, anchors on photo centres / map points / board gaps — never inside a paper rect)
VESUVIUS (vesuvius photo), POMPEII (forum photo), THE AMPHITHEATRE (amphitheatre photo), AD 59 RIOT (riot_fresco), THE EARTHQUAKE (quake_relief), TEMPLE OF ISIS (temple_isis), PLINY THE YOUNGER (pliny_reproved), THE PINE-TREE CLOUD (insert 1 — tag on board at L10), 33 KM HIGH (vesuvius L10), THE FLEET (misenum photo), STABIAE (stabiae photo), PLINY THE ELDER (stabiae L15), THE SURGES (insert 2 — tag on board at L22), GARDEN OF THE FUGITIVES (fugitives photo), HERCULANEUM (herculaneum photo), OPLONTIS (oplontis photo), THE TOLL (centre), 172 SURVIVORS (centre), THE LETTER (pliny_manuscript), 24 AUGUST? (centre), PLINIAN (centre), FONTANA 1599 (centre), THE DIGGERS (centre), THE CASTS (sommer_cast — L33), FIORELLI (fiorelli photo), THE DNA (centre), THE BLUE ROOM (aerial), 1944 (vesuvius_1944 photo), THE RED ZONE (vesuvius_1944), THE THESIS (L39 paper). Exact anchors + offsets set by the generator (fix_tags auto-repair).

## MAP PINS (fractions to verify at stills)
- bay_map (500,350) 1500×986: VESUVIUS (on the cone), POMPEII (south-east of the cone), HERCULANEUM (north-west), STABIAE (south), MISENUM (west, across the bay), NAPLES (north-west).
- pompeii_plan (275,2150) 1100×1473: FORUM (centre), AMPHITHEATRE (east), TEMPLE OF ISIS (south), HOUSE OF THE FAUN (north), GARDEN OF THE FUGITIVES (south-east).
- Route: none (no journey to draw — the fleet's route Misenum→Stabiae is a straight line on the bay map; draw it at L11 as a red dashed line if the pins verify, else skip).

## PHOTO WEAK SPOTS (judge at stills)
- temple_isis.jpg 960×1280, pliny_reproved.jpg 952×779, fugitives.jpg 580×852 — pin-size only.
- bay_map.png is a 1794 map — vintage, never dated on screen; pins are estimates.
- pompeii_plan.png is the 1776 Latapie plan (photo dated 2018) — never dated on screen.
- vesuvius_1944.jpg is a 1944 USAAF photo (B-24 wing visible) — real eruption photo, not 79 AD; never captioned as 79 AD.
- fugitives.jpg / sommer_cast.jpg show plaster casts of real dead people — brief evidence use only, never lingering, never a spectacle.
- john_martin.jpg / bryullov.jpg are 19th-century paintings, not photographs — used only inside the vintage inserts, never presented as photographs.
- No portrait of Pliny the Elder or Younger from life exists — the manuscript page + Kauffmann print stand in; never present a fabricated portrait.
