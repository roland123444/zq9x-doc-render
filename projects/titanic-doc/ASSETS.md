# TITANIC — ASSETS

58 photo cards (56 real photos + 2 generated illustrations), all viewed
2026-12-01. Full credits (author + licence + source link) in
`assets/credits.json`. All photos are converted to black and white by the
board engine at render time; downloads are kept as-is.

## Real photos — Wikimedia Commons (public domain unless noted)

| Stem | What it shows | Use |
|---|---|---|
| titanic_iceberg | Prinz Adalbert iceberg, 1912 | L01 hook |
| titanic_departing | Titanic departing Southampton, tug alongside | L02 |
| titanic_gantry | Olympic + Titanic under the Arrol gantry, Belfast | L03 |
| titanic_launch | Launch day, 31 May 1911 | L04, Act 1 hub |
| titanic_newspaper | NYT front page, 16 Apr 1912 | L05 |
| titanic_dock44 | Southampton dock 44, crowds | L06 |
| smith_portrait | Captain Edward J. Smith, famous portrait | L07 |
| mcelroy_smith | Chief Purser McElroy + Captain Smith, 11 Apr 1912 | L07 |
| ismay_portrait | J. Bruce Ismay, engraved portrait | L08 |
| grand_staircase | Grand staircase, 1912 promotional booklet drawing | L08 |
| titanic_southampton_apr10 | Titanic at Southampton, 10 Apr 1912 | L09 |
| titanic_newyork_incident | New York incident, Southampton | L09 |
| titanic_crew | Titanic crew group, bowler hats | L09 |
| astor_portrait | John Jacob Astor IV (not Astor III the fur trader) | L10 |
| titanic_cherbourg | Titanic portside at Cherbourg | L10 |
| queenstown_cobh | Titanic at Cobh harbour, 1912 | L10 |
| titanic_coming_out | Titanic leaving Southampton with tugs | L11 |
| marconi_room | Wireless (Marconi) room with operator | L12 |
| phillips_portrait | Jack Phillips, senior wireless operator | L13 |
| bride_cottam | Bride & Cottam, 1912 (newspaper halftone) | L13 |
| californian_ship | SS Californian at sea | L14 |
| crows_nest | Bridge and crow's nest (F.G.O. Stuart) | L15, Act 2 hub |
| fleet_portrait | Frederick Fleet, lookout | L15 |
| iceberg_1912 | North Atlantic iceberg, 1912 | L16 |
| titanic_cropped | RMS Titanic 3, iconic broadside | L17 |
| bulkheads_diagram | Bulkheads and longitudinals diagram | L18 |
| andrews_portrait | Thomas Andrews, ship's designer | L19 |
| bride_portrait | Harold Bride, junior wireless operator | L20 |
| lifeboat_6 | Lifeboat No. 6 with survivors at sea | L21, Act 3 hub |
| lifeboats_starboard | Lifeboat at sea with survivors (Louis Ogden 7) | L21 |
| lifeboats_survivors | Two lifeboats carrying survivors (NARA) | L22 |
| titanic_band | "Heroic Musicians of the Titanic" memorial card | L23 |
| sinking_diagram | Three-stage sinking diagram | L24 |
| engineers_memorial | Engineers' Memorial inscription, Southampton | L24 |
| birma_iceberg | Possible Titanic iceberg from SS Birma | L25 |
| carpathia_ship | RMS Carpathia | L26 |
| rostron_portrait | Captain Arthur Rostron | L26 |
| survivors_carpathia | Survivors on Carpathia's deck | L26 |
| guggenheim_portrait | Benjamin Guggenheim, engraved portrait | L27 |
| straus_couple | Ida and Isidor Straus | L27 |
| senate_inquiry | US Senate inquiry witnesses (sketches) | L28 |
| surviving_officers | Titanic's surviving officers | L28 |
| californian_arriving | SS Californian arriving in port | L29 |
| ice_patrol | Ice Patrol aircraft + iceberg (USCG DVIDS1113964) | L30 |
| wreath_laying | Franconia wreath laying at the site, 1913 | L31 |
| wreck_bow | Titanic wreck bow (NOAA) | L32, Act 4 hub |
| ballard_portrait | Dr Robert Ballard (US Navy photo) | L32 |
| wreck_rusticles | Detached rusticles (NOAA) | L33 |
| wreck_depth | Wreck depth to scale diagram (12,000 ft) | L33 |
| life_vest | Titanic life vest, museum display (CC0) | L34 |
| mackay_bennett | Deck of the Mackay-Bennett, 1912 | L35 |
| halifax_cemetery | Titanic graves, Fairview Cemetery, Halifax | L35 |
| first_class_lounge | First-class lounge | L36 |
| ice_patrol_sea | Ice Patrol at sea (USCG DVIDS1113963) | L37 |
| buckley_emigrant | Daniel Buckley, third-class survivor | L39 |
| titanic_southampton | RMS Titanic 3, 5000×3677 (F.G.O. Stuart) | L40 reveal |

## Generated illustrations (NOT photographs, never presented as such)

| Stem | What it shows | Use |
|---|---|---|
| route_map | Vintage nautical chart: Southampton → Cherbourg → Queenstown → iceberg → New York, red dashed route | L11 |
| atlantic_night | Empty dark Atlantic at night, moonless calm sea, engraving style | L38 |

## Swaps after viewing (2026-12-01)

- `ice_patrol`: original pick was a modern aircraft interior — swapped to
  DVIDS1113964 (aircraft + iceberg at sea).
- `lifeboats_starboard`: original pick was a colour photo of a museum
  MODEL — swapped to Louis Ogden 7 (real lifeboat at sea).
- `queenstown_cobh`: original pick was a modern colour photo of Cobh —
  swapped to Titanic-Cobh-Harbour-1912 (the ship at anchor, 1912).
- `ships_around`: original pick had Armenian labels — swapped to the
  Franconia wreath laying 1913, stem renamed `wreath_laying`.

## Not used (deliberate)

- Molly Brown, Marconi, Madeleine Astor, David Blair portraits — not
  named in the narration.
- "Smith Titanic bridge.jpg" — unverified whether Smith is on Titanic's
  or Olympic's bridge.
- Colourised photos — skipped.
- "Titanic voyage map Arabic antique-look.png" — Arabic labels, rejected.
- Stanley Lord portrait — no verified portrait on Commons.
- Engine-room / boiler-room photo — none exists on Commons; the
  engineers' beat is carried by the memorial + the sinking diagram.

## Footage

One clip, `footage/clips/clip-1.mp4` (7.0s, 210 frames, silent, B&W,
pillarboxed 1920×1080): Gaumont newsreel 1912, the only genuine moving
picture of Titanic — the ship moored at Belfast, March 1912, slow pan
along her side. Source: Wikimedia Commons,
`Titanic Disaster - Genuine Footage (1911-1912).webm`, public domain
(verified via Commons API 2026-12-01; Copyrighted False, Licence pd).
The file's modern music track was stripped; the original is silent.
Source file kept at `footage/src-gaumont-titanic-1912.webm`. Full
research in `FOOTAGE-PLAN.md`.
