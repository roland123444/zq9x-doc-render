# JULIUS CAESAR — BEAT LIST v2 (rework)

Title: **"Julius Caesar: Stabbed 23 Times by His Best Friends"**
Film: 650.77s, 19,523 frames, 1920x1080, 30fps. Voice: Liam (Kokoro am_liam, 1.0).
Chapters: The Rise 0:00 / The Rubicon 2:37 / The Conspiracy 4:33 / The Ides of March 6:24 / The Aftermath 8:12.
No warning/disclaimer cards. No vintage inserts. 1 KILLED stamp (Largo di Torre Argentina, slams 462.04).
Burned-in captions: Noto Sans 56 Bold, outline 3, MarginV 260 (749 events).

## v2 result (audit: 0 failures, 0 warnings)
- **132 cards (75 photos, 57 papers), 12 columns, 0 overlaps, 283 camera keys.**
- **Photo-led camera time: 479.0s / 650.77s = 73.7%** (need ≥70% = 455.5s). Composition check: 0 failing 1s samples.
- **93 tags** (74 photo, 19 paper), all fitted; Courier Prime Bold 40, 13 chars/s, cursor while typing + blinking 4s after, 7s life, taller bar.
- **17 year cards** (Kaz YEAR_CARD screen overlays, YEAR_DUR 1.5s, SERIF 210, dim 50%, warm flash).
- Marks: X on "ET TU, BRUTE?" (458.13); underlines on "TWENTY-THREE WOUNDS" (462.04) and "300 SESTERCES" (512.67).
- Longest card/tag/mark gap 17.00s (125.33→142.33) < 20s. Every line L01–L40 has ≥1 card.

## Camera keying (hold-then-glide)
Hold key at t−0.5, move key at t+1.0 (+1i within a same-t0 group — NOT +2i: a 2s
offset let the next card's move key land before the group-second card's, inverting
the camera order and stranding tags, e.g. L10 carrhae 144.92 before crassus 145.33).
Photo keys zoom 0.95 (wide, dressed-board region), paper keys 1.30, isolated papers
a 0.85 two-shot with the nearest landed photo (only 1: L21 'THE IDES HAD COME' @341.95).
Drift +4s after a move key (slow push-in, +0.05 zoom) when it fits before the next
hold. Special keys: X-mark visit on the ET TU paper @458.13; KILLED-stamp visit on
the Largo photo @463.05 (0.01s after the L30 paper's move key @463.04) + a slow
push-in @467.05 on the stamp. Chapter keys point at the previous chapter's last card.
Reveal zoom-out @633.37, title @645.77.

## Dropped paper tags (deliberate — the tag could never be read there)
- **'TWENTY-THREE WOUNDS' (462.04):** the camera leaves for the KILLED-stamp visit
  0.01s after the paper's move key. The stamp IS the visual at that moment.
- **'300 SESTERCES' (512.67):** the denarius lands 0.3s later (512.97) in a distant
  column, so the camera whips away 0.3s after the paper's move key. The denarius's
  "DENARIUS 44 BC" tag types at this moment instead, and the paper's big text is
  readable during its 1.5s hold.

## Year cards (17 — every year spoken, word starts from voice/words.json)
| year | t | line | year | t | line |
|---|---|---|---|---|---|
| 44 BC | 1.20 | L01 | 44 BC | 241.91 | L16 |
| 100 BC | 29.69 | L03 | 44 BC | 257.99 | L17 |
| 60 BC | 76.59 | L06 | 42 BC | 553.00 | L35 |
| 59 BC | 91.48 | L07 | 31 BC | 591.25 | L37 |
| 58-50 BC | 102.76 | L08 | 27 BC | 592.94 | L37 |
| 52 BC | 113.25 | L08 | 44 BC | 606.65 | L38 |
| 53 BC | 145.15 | L10 | 44 BC | 642.73 | L40 |
| 49 BC | 158.44 | L11 | | | |
| 48 BC | 188.83 | L13 | | | |
| 45 BC | 209.44 | L14 | | | |
Excluded (not years): "23 times", "300 sesterces", "365 days", "fifteen hundred
years later", "43 BC" (never spoken), dates without years (15 March, 3/23 October).
YEAR_DUR is 1.5s (not 1.8s) because 31 BC @591.25 and 27 BC @592.94 are 1.69s apart.

## Card plan per line (t0 = trigger word start; paper first in same-t0 groups)
- L01: PAPER '15 MARCH 44 BC / STABBED TWENTY-THREE TIMES'@0.62 | caesar_tusculum@0.62 | PAPER 'BY HIS BEST FRIENDS'@10.64 | caesar_denarius@12.28
- L02: alesia@17.12
- L03: PAPER 'BORN 12 OR 13 JULY / 100 BC'@27.76 | caesar_tusculum@33.39
- L04: sulla@42.75 | PAPER 'MARKED FOR DEATH / SPARED BY FRIENDS'@47.27 | trajan@51.37
- L05: PAPER 'CAPTURED BY PIRATES'@54.99 | caesar_tusculum@57.76 | PAPER 'CRUCIFY THEM ALL / AND HE DID'@63.14 | trajan@66.02
- L06: PAPER 'FIRST TRIUMVIRATE / 60 BC'@76.59 | pompey@79.90
- L07: PAPER 'CONSUL 59 BC'@91.48 | alesia@96.07
- L08: rhine@107.20 | dover@110.54 | PAPER 'ALESIA 52 BC / BRIDGE OVER THE RHINE'@112.05 | vercingetorix@116.24
- L09: PAPER 'HIS OWN ACCOUNT / READ ALL OVER ROME'@120.33 | caesar_tusculum@125.33
- L10: PAPER 'CRASSUS KILLED 53 BC'@142.33 | crassus@142.33 | carrhae@143.92 | PAPER 'POMPEY BECAME HIS RIVAL'@146.57 | pompey@146.57
- L11: rubicon@162.99
- L12: PAPER 'THE DIE IS CAST'@175.62 | caesar_tusculum@178.07
- L13: PAPER 'PHARSALUS 48 BC'@190.24 | pompey@192.72 | PAPER 'POMPEY MURDERED IN EGYPT'@196.24 | alexandria@197.93
- L14: cleopatra@203.52 | PAPER 'MASTER OF ROME / 45 BC'@209.44 | caesar_chiaramonti@214.19
- L15: PAPER 'THE JULIAN CALENDAR / 365 DAYS'@217.53 | roman_empire_44bc@224.16 | PAPER 'CARTHAGE AND CORINTH / REBUILT'@228.83 | carthage@228.83 | corinth@229.36
- L16: caesar_denarius@239.54 | PAPER 'DICTATOR FOR LIFE / FEBRUARY 44 BC'@244.66 | curia_julia@246.28 | forum@250.75
- L17: PAPER 'LUPERCALIA / 15 FEBRUARY 44 BC'@255.48 | antony@260.04 | PAPER 'HE REFUSED THE CROWN'@261.20 | caesar_tusculum@263.20
- L18: eid_mar_obv@276.27 | PAPER 'BRUTUS / LIKE A SON'@283.93 | eid_mar_obv@283.93
- L19: PAPER 'SON OF SERVILIA'@289.53 | PAPER 'SPARED AND PROMOTED / BY CAESAR HIMSELF'@293.59 | caesar_chiaramonti@296.31
- L20: PAPER 'THE LIBERATORS / AROUND SIXTY MEN'@308.90 | caesar_tusculum@310.51 | PAPER 'PARTHIA / HIS LAST CHANCE'@315.83 | carrhae@315.83
- L21: PAPER 'SPURINNA'S WARNING'@324.94 | eid_mar_obv@331.08 | caesar_tusculum@336.12 | PAPER 'THE IDES HAD COME / BUT NOT YET GONE'@341.95
- L22: PAPER 'CALPURNIA'S DREAM'@344.04 | PAPER 'DO NOT GO TODAY / SHE BEGGED HIM'@349.66 | curia_julia@354.23
- L23: PAPER 'DECIMUS BRUTUS / HIS SECOND HEIR'@355.77 | caesar_tusculum@361.03 | PAPER 'TALKED HIM OUT OF / STAYING HOME'@365.12 | curia_julia@366.97
- L24: PAPER 'ARTEMIDORUS / THE UNREAD WARNING'@372.13 | caesar_denarius@374.36 | PAPER 'HE NEVER READ IT'@380.39 | curia_julia@383.68
- L25: largo_argentina@387.14 | pompey@395.11
- L26: antony@397.53 | PAPER 'KEPT OUTSIDE THE HALL'@400.09 | theatre_pompey@404.75
- L27: PAPER 'CIMBER'S PETITION / THE SIGNAL'@411.61 | caesar_tusculum@414.05 | PAPER 'THE TOGA PULLED DOWN'@422.19
- L28: camuccini@426.31 | PAPER 'CASCA STRUCK FIRST'@426.80 | caesar_tusculum@430.88
- L29: eid_mar_obv@442.11 | PAPER 'YOU TOO, MY CHILD / OR NOTHING AT ALL'@450.09 | eid_mar_obv@450.09 | caesar_tusculum@455.86 | PAPER 'ET TU, BRUTE? / SHAKESPEARE, NOT HISTORY'@458.13
- L30: PAPER 'TWENTY-THREE WOUNDS / ONLY ONE FATAL'@462.04 | pompey@470.81
- L31: capitoline@479.40 | PAPER 'ROME WAS FREE / NOBODY CHEERED'@482.52 | eid_mar_obv@485.07
- L32: forum@497.34 | PAPER 'OCTAVIAN, HIS HEIR'@509.16 | augustus@509.16 | PAPER '300 SESTERCES / FOR EVERY CITIZEN'@512.67 | caesar_denarius@512.97
- L33: temple_caesar@519.35 | PAPER 'WAX FIGURE / TWENTY-THREE WOUNDS'@523.16 | forum@527.13
- L34: lepidus@539.89 | PAPER 'SECOND TRIUMVIRATE / ANTONY AND LEPIDUS'@541.90 | forum@544.11 | cicero@548.51
- L35: PAPER 'CASSIUS 3 OCTOBER / BRUTUS 23 OCTOBER'@549.90 | PAPER 'PHILIPPI / OCTOBER 42 BC'@554.27 | philippi@554.27
- L36: PAPER 'ALMOST ALL OF THEM / DEAD'@571.01 | trajan@571.98 | alesia@580.67
- L37: cleopatra@589.69 | PAPER 'ACTIUM 31 BC'@590.41 | actium@590.41 | PAPER 'AUGUSTUS 27 BC / FIRST EMPEROR'@595.86 | forum@597.02
- L38: PAPER 'JULY / NAMED FOR HIM'@605.73 | caesar_denarius@609.52 | PAPER 'KAISER AND TSAR / FROM HIS NAME'@617.10 | caesar_chiaramonti@619.35
- L39: PAPER 'WARNED THREE TIMES'@620.55 | caesar_tusculum@626.02 | PAPER 'WITHOUT A BODYGUARD'@627.38 | caesar_denarius@627.38
- L40 (reveal zoom-out, no camera keys): PAPER 'TRUSTED HIS FRIENDS / TOO MUCH'@633.79 | caesar_tusculum@634.78 | PAPER 'STABBED TWENTY-THREE TIMES'@636.27

## Place/person mapping (audit check 28 — all 40 verified in code)
No portrait exists on Commons for Cassius, Servilia, Calpurnia, Spurinna,
Artemidorus, Decimus Brutus, Cimber, Casca, Trebonius. They are pictured by the
nearest photo that is primary on screen within 12s of the mention:
- Cassius → EID MAR coin (the conspiracy's coin, L18 @276.27); Spurinna → the
  same coin at "danger" (L21 @331.08); Artemidorus → Caesar's denarius, the
  warning pressed into his hand (L24 @374.36).
- Servilia → Chiaramonti Caesar, her lover (L19 @296.31, 6.5s after the mention);
  Calpurnia → the Senate house she begged him not to go to (L22 @354.23, 10.2s
  after — the tightest mapping in the film); Decimus Brutus → Tusculum Caesar,
  who named him heir (L23 @361.03); Cimber → Tusculum Caesar, whose toga he
  seized (L27 @414.05); Casca → Camuccini's painting of the killing (L28
  @426.31); Trebonius → the Theatre of Pompey, whose door he held Antony at
  (L26 @404.75).
- Pharsalus (no battlefield photo on Commons) → Pompey, the defeated general
  (L13 @192.72); Egypt → Alexandria + Cleopatra; Parthia → Carrhae; Rome →
  the Forum (L37 @597.02); the Curia of Pompey → Largo di Torre Argentina +
  the Theatre of Pompey; Venus → Caesar himself (her claimed descendant).

## Lines below 60% photo-led (diagnostic only — the gate is the overall 73.7%)
L22 16%, L23 54%, L24 58%, L27 55%, L38 59%, L39 33%. These are the
conspiracy's paper-heavy stretches (warnings, petitions, dreams — the
un-actable moments, carried by papers + the Senate-house photo). The overall
gate passes with 23.5s of margin, so no further cards were added (adding more
risked spilling to a 13th column).
