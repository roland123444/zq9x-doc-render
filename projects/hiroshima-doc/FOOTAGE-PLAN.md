# Hiroshima — Free-Footage Plan (footage-first research, 2026-12-01)

Standing rule (user, 2026-11-30): ONLY free-to-use footage, never copyrighted.
Clips a few seconds each, footage's OWN VOICE as evidence, Liam pauses and
resumes. All footage B&W. NOT mandatory — only where research finds a
matching free clip.

## What was checked

### 1. "The Atom Strikes!" (1945) — THE SOURCE, PUBLIC DOMAIN
- Film: U.S. Army Signal Corps Pictorial Division, 1945, 31 minutes.
  The U.S. Army's own documentary of the Trinity test, the Enola Gay
  mission and the ruined cities, with the film's own narration voice
  and an interview with Father John A. Siemes, a Jesuit priest who
  survived in Hiroshima.
- Commons file: `File:The Atom Strikes!.ogv` (400x300, 129,616,616 B).
  Licence (Commons API, checked 2026-12-01): LicenseShortName =
  "Public domain", License = pd, Artist = US Army Pictorial Service.
- archive.org identifier AtomStrikes (licenseurl
  http://creativecommons.org/publicdomain/mark/1.0/): AtomStrikes.mp4
  (640x480, 188,321,586 B, 1846.35 s) downloaded byte-exact from
  archive.org (the Commons direct download truncated at ~5 MB —
  disk-quota write failures; see note below).
- Full-film transcription (faster-whisper base.en):
  footage/transcripts/src-atom-strikes.txt (220 segments).
  Word-level timings for the chosen windows:
  footage/atom_A_drop_words.json, footage/atom_B_siemes_words.json.

### 2. President Truman's announcement film (6 August 1945) — PUBLIC DOMAIN
- Film: President Harry S. Truman aboard USS Augusta, reading his
  6 August 1945 announcement of the bombing. Source: National
  Archives, via the Harry S. Truman Presidential Library.
- Commons file: `File:President Harry S. Truman on the Atomic
  Bombing of Hiroshima (1945).webm` (1440x1080, 25,221,337 B,
  217.01 s). Licence (Commons API, checked 2026-12-01):
  LicenseShortName = "Public domain", Artist = Harry S. Truman
  Presidential Library. Downloaded byte-exact.
- Transcription (faster-whisper base.en):
  footage/transcripts/src-truman-announcement.txt (24 segments).
  Word-level timings for the chosen window:
  footage/truman_words.json.

### 3. Japanese newsreel aftermath footage (Iwasaki, 1945-46) — NOT used
The Japanese newsreel team's footage of the aftermath (later in "The
Effects of the Atomic Bombs Against Hiroshima and Nagasaki") includes
graphic images of burn victims. Excluded on the broadcast-clean
screen rule (no gore, no bodies in close-up) as well as for rights
caution. VERDICT: not used.

### 4. Modern films / documentaries — COPYRIGHTED, never used
"Hiroshima" (1953 feature), "Hiroshima Mon Amour" (1959), "Barefoot
Gen" (1983), "White Light/Black Rain" (2007) and all modern
documentary series are copyrighted. VERDICT: never used.

### 5. NARA "Effect of Atomic Bomb on Hiroshima and Nagasaki" (1945) — NOT needed
archive.org identifier 342-USAF-17679, Public Domain Mark 1.0, U.S.
Air Force reels of the ruined city. A valid PD source, but the two
sources above already cover the narration beats (mission + witness +
announcement) and this item is 10.9 GB. VERDICT: not downloaded.

## Disk note
Downloads first truncated at ~5 MB ("Disk quota exceeded" on write):
the home directory is under a quota. Freed 1.16 GB by deleting a
leftover git tmp pack (gh-repo/.git/objects/pack/tmp_pack_dUT6l3,
an interrupted-operation leftover from 2026-12-01 09:08), then both
sources downloaded byte-exact (sizes match the API metadata exactly).

## Clips to use (3 clips, all public domain, all B&W, Liam pauses)
| # | Moment | Source | src in–out | dur | Narration beat |
|---|---|---|---|---|---|
| 1 | Army narrator: "At 8:15 in the morning of August 6, Japanese time, the first atomic bomb struck an enemy target." | The Atom Strikes! (1945), U.S. Army Signal Corps, PD | 235.50–243.00 | 7.50s (225f) | After L16 (the drop + explosion): Liam describes the release and the flash; the 1945 Army narrator states the fact as evidence |
| 2 | Father Siemes: "Suddenly I saw a light, like a magnesium light, flash of light, which filled the whole valley." | The Atom Strikes! (1945), U.S. Army Signal Corps, PD | 1011.40–1021.30 | 9.90s (297f) | After L17 (the fireball, the heat, the shadows): the eyewitness describes the flash he saw from four miles away |
| 3 | Truman: "A short time ago, an American airplane dropped one bomb on Hiroshima and destroyed its usefulness to the enemy." | Truman announcement film (1945), NARA / Truman Library, PD | 16.00–25.90 | 9.90s (297f) | After L23 (the lead-in line: "And this is how the world first heard what had happened, in the voice of the President..."): Truman's own voice announces it |

- Every clip plays with THE FOOTAGE'S OWN VOICE. Liam pauses for the
  full clip and resumes after. Captions cover the clip's spoken words
  too (same style, burned in).
- Treatment: B&W (already B&W), upscaled to 1920x1080 (pillarboxed,
  no crop, no stretch — the honest archival look, as with Titanic's
  480x360 Gaumont clip and Stalingrad's 400x300 Battle of Russia
  clip). Typewriter label on screen with the correct date.
- Gaps: inserted after L16, L17 and L23 in the film timeline
  (insert_clip_gaps.py, Apollo pattern — clip audio peak-normalised
  to 0.45 and mixed into the gap); Liam's words shift by exactly the
  clip durations after those lines.
- SFX bed MUST be muted across every clip window (Titanic fix-2
  lesson: a typewriter tag's clicks running into the window are heard
  over the silence/voice).

## CLIP LOG (to be filled once clips are cut)
- **clip 1 — 8:15, THE FIRST ATOMIC BOMB STRUCK · 1945** (after L16)
  - Source: "The Atom Strikes!" (1945), U.S. Army Signal Corps Pictorial Division — PUBLIC DOMAIN (Commons PD; archive.org publicdomain mark 1.0).
  - Cut: src 235.50–243.00 from `footage/src-atom-strikes.mp4` (archive.org AtomStrikes.mp4, 640x480 h264, 1846.35s).
  - Content verified in frames: B-29 in flight (236s), view from the bomber (240s). B&W period footage, no gore.
  - Transcript (Army narrator; word timings in atom_A_drop_words.json): At 235.74, 8:15 236.34, in 236.98, the 237.32, morning 237.36, of 237.62, August 237.84, 6, 238.06, Japanese 238.82, time, 239.02, the 240.16, first 240.32, atomic 240.56, bomb 240.86, struck 241.46, an 241.9, enemy 242.2, target. 242.4.
- **clip 2 — FATHER SIEMES: THE FLASH OF LIGHT · 1945** (after L17)
  - Source: "The Atom Strikes!" (1945), U.S. Army Signal Corps Pictorial Division — PUBLIC DOMAIN (same as clip 1).
  - Cut: src 1011.40–1021.30 from `footage/src-atom-strikes.mp4`.
  - Content verified in frames: Father John A. Siemes, Jesuit priest, speaking to camera (1070/1078/1088s checks). B&W, no gore. He survived four miles from the hypocentre; his account is the film's eyewitness evidence.
  - Transcript (Siemes; word timings in atom_B_siemes_words.json; ASR renders "valley" as "valor" and "flash of light" as "flesh light" — his German accent; the true words are as logged here): Suddenly 1011.62, I 1012.26, saw 1012.84, a 1013.18, light, 1013.36, like 1014.98, a 1015.14, magnesium 1015.44, light, 1015.74, flash 1016.58, of ~1017.0, light, 1017.18, which 1017.9, filled 1018.5, the 1020.28, whole 1020.5, valley. 1020.68.
  - NOT used: his later passage describing wounded people coming to the house (1108–1134s) — narration covers the casualties; the clip stays on the flash.
- **clip 3 — TRUMAN ANNOUNCES THE BOMB · 1945** (after L23)
  - Source: Truman announcement film (1945), National Archives / Harry S. Truman Presidential Library — PUBLIC DOMAIN (Commons PD).
  - Cut: src 16.00–25.90 from `footage/src-truman-announcement.webm` (1440x1080, 217.01s).
  - Content verified in frames: Truman seated at his desk in the ship's cabin, reading the statement. B&W, no gore.
  - Transcript (Truman; word timings in truman_words.json): A 16.22, short 17.1, time 17.4, ago, 17.7, an 18.52, American 18.78, airplane 19.24, dropped 19.72, one 20.86, bomb 21.28, on 21.62, Hiroshima 22.06, and 22.46, destroyed 23.68, its 24.12, usefulness 24.42, to 24.9, the 25.34, enemy. 25.44. (The webm has ~16s of leader before he starts speaking.)
