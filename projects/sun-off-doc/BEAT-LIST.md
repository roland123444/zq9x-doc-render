# BEAT-LIST — Sun Off (Kaz board build)

Every beat of "What If the Sun Turned Off for One Day?" mapped to the board
world. Film time is seconds + frames (30 fps, DUR 649.8 s = 19,494 frames).
All word times are exact starts from `voice/words.json` (2,470 words,
verified: every script line matches, 0 leftover). Trigger words are the
SCENES-LOG.md §5 canonical list. Board positions are world coords on the
5000x4100 surface; chapters are the five hour-chapter regions (STYLE-GUIDE
v2 §4). Cards appear at their `t0` (card drop-in, back-out settle 0.45 s);
marks draw ON the trigger word in 8-15 frames.

## Chapter regions (world coords)

| Chapter | Region (x, y) | Surface |
|---|---|---|
| HOUR 0 — NOON, BUT MIDNIGHT | 150-2650, 150-1950 | Map Board (sepia world map at 500,350 size 1800x1013) |
| HOUR 1 — THE FIRST HOUR | 2750-4850, 150-1950 | Paper Press (cream grid paper panel) |
| HOUR 6 — THE GRID BREAKS | 150-1650, 2050-3950 | Scrapbook Dossier (charcoal board) |
| HOUR 18 — THE LONGEST NIGHT | 1750-3350, 2050-3950 | Chalk Case Board (ink-black + white tape) |
| HOUR 24 — THE RETURN + THE TWIST | 3450-4850, 2050-3950 | Digital Coda (black board + cream rules) |

Camera keys (board_engine.py `K`) glide between beats; the network reveal
pulls back to the whole world at 610.0-622.0. Vintage inserts replace board
frames 630-1008 (OPENING) and 17670-17991 (TWIST) at splice.

## Hour cards / thesis / title (screen overlays)

| What | Film time | Frames | Notes |
|---|---|---|---|
| HOUR ZERO card | 1.88-4.88 | 56-146 | serif "HOUR ZERO" + mono "NOON, BUT MIDNIGHT" |
| HOUR ONE card | 131.38-134.38 | 3941-4031 | "HOUR ONE" / "THE FIRST HOUR" (L24 start) |
| HOUR SIX card | 259.14-262.14 | 7774-7864 | "HOUR SIX" / "THE GRID BREAKS" (L47 start) |
| HOUR EIGHTEEN card | 404.50-407.50 | 12135-12225 | "HOUR EIGHTEEN" / "THE LONGEST NIGHT" (L71 start) |
| HOUR TWENTY-FOUR card | 538.78-541.78 | 16163-16253 | "HOUR TWENTY-FOUR" / "THE RETURN" (L93 start) |
| THESIS | 600.07-609.50 | 18002-18285 | mono "THE SUN NEVER WENT OUT." struck in red, serif "SOMETHING PASSED IN FRONT OF IT." + red full stop |
| TITLE_GLITCH | 644.09-649.80 | 19323-19494 | red serif "WHAT IF THE SUN TURNED / OFF FOR ONE DAY?", mono "WHAT WOULD YOU DO FIRST?", glitch slices, fade to black |

## The 40-beat spine (SCENES-LOG §3) on the board

| # | Lines | Film time (s) | Frames | Board (chapter / card centre) | Card / tag / string / circle / stamp | Trigger word + exact time |
|---|---|---|---|---|---|---|
| 1a | 1-3 | 0.00-15.14 | 0-454 | HOUR 0 / bedroom (600,1650) | photo i_bedroom_dark; tag "HOUR 0 - NOON, BUT MIDNIGHT" 0.28 | — |
| 1b | 4-6 | 15.14-33.91 | 454-1017 | HOUR 0 / starry (1700,1650) | photo i_starry_sky; **OPENING vintage insert replaces board 21.0-33.6 (f630-1008)** | — |
| 1c | 7-10 | 33.91-56.03 | 1017-1681 | HOUR 0 / rules paper (1150,1650) | paper "THE RULES / 24 HOURS / WHATEVER IS IN YOUR HOME / WHATEVER WARMTH IS IN YOUR WALLS" | — |
| 2 | 11-12 | 56.03-69.27 | 1681-2078 | HOUR 0 / clock paper (1800,1250) | paper "8:20 / 150,000,000 KM / LIGHT TAKES 8 MIN 20 SEC"; red underlines "8:20" 59.52, "150,000,000 KM" 63.40 | "eight" 59.52 (f1786); "fifty" 63.40 (f1902) |
| 3 | 13-14 | 69.27-79.56 | 2078-2387 | HOUR 0 / map | sun disc (2150,480) + red dashed ROUTE Sun->Earth from 69.27; tags "THE SUN" 69.27, "EARTH" 70.13, "LIGHT IN TRANSIT" 71.96; red circle on sun 70.45 | — |
| 4 | 15-16 | 79.56-90.85 | 2387-2726 | HOUR 0 / map | red pins LONDON 79.56, NEW YORK 80.50, TOKYO 81.42, SYDNEY 82.76; red strings London->NYC 82.10, NYC->Tokyo 82.96, Tokyo->Sydney 83.94 | — |
| 5 | 17-18 | 90.85-101.49 | 2726-3045 | HOUR 0 / sunset street (2250,1650) | photo i_sunset_street | — |
| 6 | 19-20 | 101.49-114.11 | 3045-3423 | HOUR 0 / moon paper (700,850) | paper "THE MOON'S LAST LIGHT / 1 SECOND / TO REACH US"; red underline "1 SECOND" 101.54 | "second" 101.54 (f3046) |
| 7 | 21-23 | 114.11-131.38 | 3423-3941 | HOUR 0 / starry (1700,1650) | photo i_starry_sky (camera returns) | — |
| 8 | 24-27 | 131.38-152.97 | 3941-4589 | HOUR 1 / desert (2900,600) | photo i_desert_night; tag "HOUR 1 - THE FIRST HOUR" 131.38; HOUR ONE card 131.38-134.38 | — |
| 9 | 28-29 | 152.97-166.36 | 4589-4991 | HOUR 1 / thermo paper (3700,600) | paper "DESERT / -15 TO -25 DEGREES / COAST / -5 TO -10 DEGREES"; red circles on desert number 154.96, coast number 163.22 | "fifteen" 154.96 (f4649); "five" 163.22 (f4897) |
| 10 | 30-31 | 166.36-175.92 | 4991-5278 | HOUR 1 / dark house (4500,600) | photo i_dark_house | — |
| 11 | 32-34 | 175.92-192.89 | 5278-5787 | HOUR 1 / traffic (2900,1250) | photo i_traffic_jam | — |
| 12 | 35 | 192.89-198.75 | 5787-5962 | HOUR 1 / planes X paper (3700,1250) | paper "PLANES FALL / OUT OF THE SKY"; red X 193.57; tag "PILOTS LAND IN DARKNESS EVERY NIGHT" 194.62 | "fall" 193.57 (f5807) |
| 13 | 36 | 198.75-205.53 | 5962-6166 | HOUR 1 / planes X paper | holds on the crossed-out claim + correction tag (radio beams / instruments) | — |
| 14 | 37-40 | 205.53-229.06 | 6166-6872 | HOUR 1 / quote paper (4500,1250) + tower (2900,1750) | DOC_FOCUS quote paper (L38 text); tag "ORDER - AIR TRAFFIC CONTROL" 211.66; photo i_control_tower 217.20 | L38 quote start 211.66 |
| 15 | 41-42 | 229.06-241.00 | 6872-7230 | HOUR 1 / phone (3700,1750) | photo i_phone_map | — |
| 16 | 43-44 | 241.00-249.19 | 7230-7476 | HOUR 0 / map | red pins HIGH TIDE (Atlantic) 241.00, HIGH TIDE (Pacific) 242.20; tag "THE MOON" 242.91; red string Atlantic->Pacific 243.53 | — |
| 17 | 45-46 | 249.19-259.14 | 7476-7774 | HOUR 1 / dark city (4500,1750) | photo i_dark_city | — |
| 18 | 47-49 | 259.14-276.20 | 7774-8286 | HOUR 6 / tower blocks (550,2350) | photo i_tower_blocks; tag "HOUR 6 - THE GRID BREAKS" 259.14; HOUR SIX card 259.14-262.14 | — |
| 19 | 50-51 | 276.20-289.68 | 8286-8690 | HOUR 6 / powerbars paper (1300,2850) | paper "SOLAR 7 IN EVERY 100 / COAL ABOUT A THIRD / GAS ABOUT A FIFTH / NUCLEAR 9 IN EVERY 100"; red underline "SOLAR 7 IN EVERY 100" 277.38 | "seven" 277.38 (f8321) |
| 20 | 52-53 | 289.68-302.40 | 8690-9072 | HOUR 6 / power station (1300,2350) | photo i_power_station | — |
| 21 | 54-58 | 302.40-334.70 | 9072-10041 | HOUR 6 / blackout (550,2850) | photo i_blackout (portrait, w450 — very dark frame, judge at stills) | — |
| 22 | 59-61 | 334.70-349.94 | 10041-10498 | HOUR 6 / frost car (550,3350) | photo i_frost_car (dashboard clock reads 10:05, small in frame) | — |
| 23 | 62-64 | 349.94-368.55 | 10498-11056 | HOUR 6 / plants X paper (1300,3350) | paper "THE PLANTS DIE / IN ONE DAY"; red X 350.62; tag "THEY LIVE ON STORED FOOD" 351.47 | "die" 350.62 (f10519) |
| 24 | 65-67 | 368.55-388.18 | 11056-11645 | HOUR 6 / dark forest (550,3800) | photo i_dark_forest | — |
| 25 | 68-69 | 388.18-398.82 | 11645-11965 | HOUR 6 / closed shops (1300,3800) | photo i_closed_shops | — |
| 26 | 70-71 | 398.82-409.38 | 11965-12281 | HOUR 18 / camera to (2150,2350) | HOUR EIGHTEEN card 404.50-407.50; tag "HOUR 18 - THE LONGEST NIGHT" 409.38 | — |
| 27 | 72-73 | 409.38-421.62 | 12281-12649 | HOUR 18 / bedroom reuse (2150,2350) | photo i_bedroom_dark (REUSE — same room, later; red-pinned treatment differs from beat 1a) | — |
| 28 | 74-76 | 421.62-440.64 | 12649-13219 | HOUR 18 / frost window (2950,2350) | photo i_frost_window | — |
| 29 | 77-78 | 440.64-453.90 | 13219-13617 | HOUR 18 / earth X paper (2150,2850) | paper "THE EARTH FREEZES / IN 24 HOURS"; red X 444.18; tag "BELOW FREEZING TAKES ABOUT A WEEK" 445.16 | "freezing" 444.18 (f13325) |
| 30 | 79-80 | 453.90-467.03 | 13617-14011 | HOUR 18 / empty street (2950,2850) | photo i_empty_street (two tiny figures mid-street, small in frame) | — |
| 31 | 81-82 | 467.03-479.15 | 14011-14374 | HOUR 18 / empty shop (2150,3350) | photo i_empty_shop (bright supermarket interior, emptied shelves) | — |
| 32 | 83-85 | 479.15-498.18 | 14374-14945 | HOUR 18 / sun X paper (2950,3350) | paper "THE SUN EXPLODED"; red X 486.26; tag "THE SUN NEVER WENT OUT" 487.05 | "exploded" 486.26 (f14588) |
| 33 | 86-92 | 498.18-538.78 | 14945-16163 | HOUR 18 / radio (2150,3800) + quote (2950,3800) | photo i_radio_studio 498.18; DOC_FOCUS quote paper 511.47; tag "RADIO - 18 HOURS ON AIR" 511.47; camera returns to radio photo 523.61 | L88 quote start 511.47 |
| 34 | 93-95 | 538.78-556.50 | 16163-16695 | HOUR 24 / clock24 paper (3700,2400) | paper "TWENTY-THREE HOURS / FIFTY MINUTES / THEN FIFTY-FIVE / THEN SIXTY / 24:00"; HOUR TWENTY-FOUR card 538.78-541.78; red underline "24:00" 553.89 | — |
| 35 | 96-98 | 556.50-573.20 | 16695-17196 | HOUR 24 / sun return (4500,2400) | photo i_sun_return | — |
| 36 | 99-100 | 573.20-584.69 | 17196-17541 | HOUR 24 / darkshape paper (3700,3100) + "?" (3950,3350) | paper "SOMETHING PASSED / IN FRONT OF IT / SOMETHING VAST AND SLOW / AND DARK"; "?" mini-card appears 578.65; red circle on "?" 578.95. **NO X — the question is left open.** | "Something" 578.65 (f17360) |
| 37 | 101-103 | 584.69-600.07 | 17541-18002 | HOUR 24 / moon X paper (4500,3100) | paper "IT WAS THE MOON"; red X 584.86; tag "7.5 MINUTES MAX - A REAL ECLIPSE IS NARROW" 585.77; **stamp "NOT THE MOON" 585.84**; **TWIST vintage insert replaces board 589.0-599.7 (f17670-17991)** | "not" 584.86 (f17546) |
| 38 | 104-107 | 600.07-622.31 | 18002-18669 | HOUR 0 / map + whole world | whole-planet shadow over map from 600.07; THESIS overlay 600.07-609.5; **stamp "NOT THE SUN" 600.84** (on darkshape card); tag "THE WHOLE PLANET - DARK FOR A DAY" 600.07; red dashed eclipse ROUTE 610.99; tag "ONE REAL ECLIPSE PATH" 612.73; NETWORK REVEAL — camera pulls back, all tags return 610.0-622.0 | — |
| 39 | 108-110 | 622.31-639.15 | 18669-19174 | HOUR 24 / sunny sky (4100,3750) | photo i_sunny_sky (WEAKEST match: pale grey sky, back of head — judge at stills) | — |
| 40 | 111-112 | 639.15-649.80 | 19174-19494 | HOUR 24 / end | TITLE_GLITCH 644.09-649.8; fade to black 648.9-649.8 | — |

## Vintage inserts (vintage_engine.py)

| Insert | Film time | Frames | Structure |
|---|---|---|---|
| OPENING | 21.0-33.6 | 630-1008 | map 21.0-23.2 (sun's path + event circled) -> street 23.2-29.6 (light fades, figures point up, sun fully out = impact 27.0, white flash + frame jump) -> intertitle "The sun is gone." 29.6-33.6 |
| TWIST | 589.0-599.7 | 17670-17991 | map 589.0-591.0 (whole-planet shadow vs narrow eclipse path, event circled) -> sky 591.0-596.8 (dark shape slides across the sun disc, covers it = impact 595.6, white flash + frame jump) -> intertitle "It was never the sun." 596.8-599.7 |

## Counts

- Cards on the board: 37 (22 photo placements — 21 unique photos + bedroom reuse — + 15 paper cards).
- Tags: 24. Red strings: 4. Red dashed routes: 2. Red wobble circles: 4. Red X marks: 5. Red underlines: 5. Stamps: 2 ("NOT THE MOON" 585.84, "NOT THE SUN" 600.84).
- Camera keys: 101 (pairs: move + slow drift per beat, eased, zoom in log space).
- Hour cards: 5. Thesis: 1. End title: 1.

## Photo weak spots (SCENES-LOG §4 — judge at stills)

blackout (very dark), sunny sky (pale grey, weakest match), empty shop (bright
supermarket, no broken door), phone map (camera view, not a map), frost car
(dashboard clock 10:05), bedroom (no clock at 12). If a photo fails at
stills, change the treatment (smaller, darker, tighter frame) — do not invent
a new photo. All 22 photos are used; no on-screen credit line anywhere.

## X-mark measurement note

X centres/sizes and underline endpoints were measured off the paper cards'
Courier Prime Bold text metrics (same font/size/positions as make_paper):
text starts at card-relative x = 36*R px, lines step sz*R*1.7. If a paper
card's lines change, re-measure its X/underline (see board_engine.py
XMARKS/UNDERLINES comments). Correction labels are TAGS (typewriter, appear
just after the X completes), not text on the paper card.
