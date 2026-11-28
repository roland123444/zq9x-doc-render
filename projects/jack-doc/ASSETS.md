# Jack the Ripper — ASSETS

Source: Wikimedia Commons, fetched 2026-11-28. Every file is a real file (no symlinks) in `assets/`. All files are delivered **as-is from the source — no grading, no conversion** (the render pipeline converts every image to black-and-white; the render pipeline grayscales unconditionally — see BEAT-LIST.md). Full author / licence / source URL / date for every file: `credits.json` in this directory. All 1888 files are public domain; modern location photos are CC BY-SA 2.0 (credited in the description).

## BANNED — verified by viewing, never on screen

- **The Mitre Square plan's mortuary sketch panel** — STAYS OUT (user, 2026-11-28 ~01:14 PST). The plan file as downloaded contained a full mortuary sketch of Eddowes's mutilated body (Foster, 3:45 A.M. 30 Sep 1888). The panel was CROPPED OUT of `mitre_plan.jpg` in place; only the plan + title remain. A graphic sketch of a mutilated body is a drawing, not a photo — it stays out.
- **Full newspaper pages** (`nichols_engraving.jpg`, `stride_eddowes.jpg`, `eddowes_sketch.jpg`, `tabram_sketch.jpg`, `berner_discovery.jpg`) contain body depictions (drawings). They live in `sources/` for provenance ONLY — the engine never loads them. Only the verified-safe crops listed below are used, each viewed after cropping.
- **FACT-NOTES corrections found at build:** (1) Annie Chapman DOES have a life portrait — `chapman_1869.jpg` (1869 studio portrait) + `chapman_husband.jpg` (with John Chapman). The 'only a mortuary photo survives' line was wrong for her. (2) George Lusk DOES have a portrait — `lusk.jpg` (c.1885). (3) Nichols, Stride, Eddowes have NO life portrait: their people-pictures are the 1888 newspaper engraved portraits (labelled as engravings). Kelly's only image is the Penny Illustrated Paper artist's impression (labelled as such).

## MORTUARY PHOTOS — BANNED (ban stands) + KILLED STAMP GOES ON PLACE PICTURES (resolved, user 2026-11-28 ~01:17 PST)

RESOLVED: mortuary photos stay OUT — the ASSETS.md ban stands (no dead bodies,
no gore, ever). The user's follow-up "What we don't want in is gore dead bodies
etc." is the line. The red **KILLED** stamp does NOT go on a body photo — it goes
on a PLACE picture. His example: when the narration says "16 girls were killed",
the scene shows a GRAVEYARD pic with the stamp on it. So: for every killing the
narration reports, the scene shows the relevant place (graveyard/cemetery, or
the location where the killing happened) with a red KILLED stamp pasted on it
(Kaz stamp grammar: diagonal red stamp, like FAILED/HANGED). The stamp marks
the place, never a body. No mortuary photos are added.

- **PROOF NOTE:** the Ripper proof (GitHub run 46127684720, 00:50 PST) was
  rendered with NO stamps — add the KILLED stamps to the place pictures where
  the narration reports killings and RE-RUN the proof before the full render.

## Files

| File | Subject | Date | Script lines | Weak spots |
|---|---|---|---|---|
| barnett.jpg | Joseph Barnett, photograph (150x200) | 2006-04-05 12:39:47 | 27 | Tiny — pin size only. |
| berner_discovery_crop.jpg | Penny Illustrated Paper 6 Oct 1888: 'THE DISCOVERY IN BERNER STREET', top 72% | 1888-10-06 | 14 | Crop; the body at bottom-right of the original is excluded. Original in sources/. |
| berner_street.jpg | Berner Street and Dutfield's Yard, c.1909 | circa 1909date QS:P,+1909-00-00T00:00:00Z/9,P1480,Q5727902 | 14 | 800x530. 21 years after the murder; the yard is directly behind the suspended sign. |
| bishopsgate.jpg | Bishopsgate Police Station, modern photo (2012) | 2012-07-21 | 15 | Modern street scene — red bus + Gherkin visible before grayscaling. Contemporary location photo. |
| booth_map.jpg | Charles Booth poverty map, sheet 63 — Spitalfields, Whitechapel, Mile End New Town, St George's in the East | between 1894 and 1898date QS:P571,+1894-00-00T00:00:00Z/8,P1319,+1894-00-00T00:00:00Z/9,P1326,+1898-00-00T00:00:00Z/9 | 2, 16, 26 (board background, ch 3) | 1898–99 sheet, a decade after the murders — used ONLY as the poverty-geography board background, never captioned with a date on screen. Cropped: binding edge + black surround removed. |
| bucks_row.jpg | Buck's Row (now Durward Street), 1888 (Hulton Archive) | 1888 | 5 | 358x539. |
| chapman_1869.jpg | Annie Chapman, studio portrait, 1869 — a LIFE portrait (seated, in Victorian dress) | 1869 | 3, 6–7 | Only 272x352 — pin size only. CORRECTION to FACT-NOTES: a life photo of Chapman DOES survive; the 'only a mortuary photo survives' line was wrong for her. |
| chapman_husband.jpg | Annie Chapman and her husband John Chapman, studio portrait, 1869 | 1869 | 7 | 672x784. John Chapman is never named in the narration ('married a coachman') — shown here as her husband. |
| dear_boss_1.jpg | 'Dear Boss' letter, part 1 — red ink, 25 Sep 1888 (National Archives MEPO 3/3153) | 1888-09-25 | 11–12 | 689x945. Red ink greys out in the pipeline (B&W rule) — still legible as a handwritten letter. |
| dear_boss_2.jpg | 'Dear Boss' letter, part 2 — red ink, 25 Sep 1888 | 1888-09-25 | 11–12 | 708x978. |
| dorset_street.jpg | Dorset Street, Spitalfields, 1902 (Jack London, 'The People of the Abyss') | 1902 | 27–28 | 1276x879. Miller's Court was reached through an alleyway off this street. |
| druitt.jpg | Montague John Druitt, portrait c.1875–76 (William Savage) | circa 1875-1876 | 33–34 | 605x727. |
| dutfields_yard.jpg | Dutfield's Yard (Berner Street, Whitechapel), undated | Unknown date | 14 | 569x477. |
| eddowes_portrait.jpg | Penny Illustrated Paper 13 Oct 1888 oval engraved portrait: 'KATE EDDOWES — THE MITRE SQUARE VICTIM' | 1888-10-13 | 3, 15–16 | Crop. Engraving, not a photo — labelled as such in the description. |
| from_hell.jpg | 'From Hell' letter — postmarked 15 Oct 1888, received by George Lusk 16 Oct | 1888-10-16 | 24–25 | 678x972. The kidney is described in words only; never shown. |
| george_yard.jpg | IPN 18 Aug 1888: George Yard street, 'LODGINGS GOOD BEDS' | 1888-08-18 | 31 | Crop; body panel excluded. |
| graffito.jpg | Copy of the Goulston Street graffito, attachment to Warren's report to the Home Office, 6 Nov 1888 | 1888-11-06 | 17–18 | 480x569. Warren's copy of the chalk writing. |
| hanbury_street.jpg | 29 Hanbury Street, 1888 (centre) — Chapman's murder site | After 1888, probably after 1918 (road markings were introduced in the UK in the 1910s) | 6 | 447x680. |
| kelly_sketch.jpg | Penny Illustrated Paper 24 Nov 1888: 'A LOST WOMAN — MARY KELLY IN MILLER'S COURT' — artist's impression, full-length, broken window at left | 1888-11-24 | 3, 27–29 | Artist's impression, NOT a photograph — labelled as such in the description and on the card tag. No body, no gore. |
| kew.jpg | The National Archives, Kew, modern photo (2019) | 2019-03-12 | 39 | Modern plaza with a globe sculpture in the foreground; the archive building behind. Contemporary location photo. |
| lusk.jpg | George Lusk, portrait photograph, c.1885 | circa 1885date QS:P,+1885-00-00T00:00:00Z/9,P1480,Q5727902 | 23–24 | CORRECTION to FACT-NOTES: a portrait of Lusk DOES exist on Commons (distributed by his grandson Leonard Archer). 465x624. |
| lusk_visitor.jpg | Penny Illustrated Paper 13 Oct 1888: 'SKETCH OF THE MAN WHO VISITED MR LUSK' | 1888-10-13 | 24–25 | Crop. The bearded man in the bowler hat — the suspect sketch, not a portrait of a named person. |
| macnaghten.jpg | Sir Melville Macnaghten, Vanity Fair caricature by Leslie Ward ('Spy'), 1908 | 1908 | 33 | Caricature, not a photo — labelled as such in the description. 300x500. |
| macnaghten_memo.jpg | Macnaghten memorandum page, 23 Feb 1894 (photograph of the document) | 2010-03-17 12:51:47 | 33–34 | 455x857. Handwriting small at board scale — used as a document object, not for reading. |
| mitre_plan.jpg | Plan of Mitre Square and surroundings, 1:45 A.M. Sunday 30 Sep 1888 (City of London Police plan) | 1888 | 15 | Cropped in place: the right-hand mortuary sketch panel (body) REMOVED. Plan + title only, 1400x1329. |
| mitre_square.jpg | Mitre Square, modern photo (Rippers-corner) | 2008-03-27 | 15 | 1570x1074. Modern benches/planters visible; grayscaled. |
| mitre_street_sketch.jpg | Street sketch from the Mitre Square plan ('Sketch taken from point B') | 1888 | 15 | Crop; mortuary panel excluded. |
| nichols_headline.jpg | IPN 8 Sep 1888 headline banner: 'REVOLTING AND MYSTERIOUS MURDER OF A WOMAN — BUCK'S ROW WHITECHAPEL' | 1888-09-08 | 5, 8 | Crop of the full front page (in sources/). The page's mortuary centrepiece + body panel are NOT in this crop and never appear. |
| nichols_inquest.jpg | IPN 8 Sep 1888 inquest panel: men around a table | 1888-09-08 | 5, 9–10 | Crop of the full front page (in sources/). No body in this crop. |
| ostrog.jpg | Michael Ostrog, portrait, 1870s | 1870sdate QS:P,+1870-00-00T00:00:00Z/8 | 33–34 | 349x459 — pin size. |
| saucy_jacky.jpg | 'Saucy Jacky' postcard, front — postmarked 1 Oct 1888 | 1888-11-01 | 20–21 | 873x529. |
| stride_crowd.jpg | IPN 6 Oct 1888: crowd scene, 'THE SCENE ON SUNDAY IN BERNER STREET' | 1888-10-06 | 14 | Crop; no body. Crowd is at the bottom of the panel; building dominates the crop. |
| stride_doom.jpg | IPN 6 Oct 1888: 'GOING TO HER DOOM' — Stride with a man | 1888-10-06 | 14 | Crop; body panel above excluded. |
| stride_headline.jpg | IPN 6 Oct 1888 headline banner: 'TWO MORE WHITECHAPEL HORRORS. WHEN WILL THE MURDERER BE CAPTURED?' | 1888-10-06 | 14 | Crop of the full front page (in sources/). |
| stride_mitre.jpg | IPN 6 Oct 1888: Mitre Square, 'THE FATAL SPOT' | 1888-10-06 | 15 | Crop. Distant aftermath detail — a dark patch on the cobbles with an arrow; no body, no close-up. The only blood-adjacent mark in the film; it reads as a ground stain at board scale. |
| stride_portrait.jpg | IPN 6 Oct 1888 oval engraved portrait: 'THE BERNER ST. VICTIM' — Elizabeth Stride | 1888-10-06 | 3, 14 | Crop of the full front page (in sources/). Engraving, not a photo — labelled as such in the description. Body panels excluded. |
| stride_reid.jpg | IPN 6 Oct 1888 portrait: Inspector Reid | 1888-10-06 | 14–15 | Crop. Reid is not named in the narration; shown as the investigating officer. |
| stride_watkins.jpg | IPN 6 Oct 1888: 'POLICE CONSTABLE WATKINS SIGNALLING FOR ASSISTANCE' | 1888-10-06 | 15 | Crop; the body panel below it excluded. Two head-tops at the bottom edge are the men below the panel boundary. |
| tabram_alive.jpg | IPN 18 Aug 1888: 'THE UNFORTUNATE VICTIM WAS SEEN DRINKING WITH SOLDIERS' — Tabram alive | 1888-08-18 | 31 | Crop; body panel excluded. Commons date field says 1889; the issue is 18 Aug 1888 (Tabram was found 7 Aug 1888). |
| thrawl_street.jpg | Lolesworth Buildings, Thrawl Street (1973 photo of 1885 tenements) | 1973 | 5 | Modern photo (1973) of 1885 buildings — contemporary location photo, not 1888. CC BY-SA 2.0. |
| warren.png | General Sir Charles Warren, engraved portrait (The Graphic, 3 Sep 1887) | 1887-09-03 | 9, 19, 26 | Engraving, not a photo. 1620x2025 PNG. |
| whitechapel_map.jpg | 1894 Ordnance Survey map of Whitechapel, annotated with the 6 murder sites (red dots) + Goulston Street clue (red triangle) | 1894, amended 2009 | 1–2, 5, 14–15, 17 (board background, ch 1) | 1894, not 1888; streets unchanged. Printed red dots turn dark grey after the pipeline grayscales the map — still visible as markers. |
