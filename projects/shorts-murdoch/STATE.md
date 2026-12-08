# STATE — rupert-murdoch-s1 (Rupert Murdoch short, #48) — PREP DONE 2026-12-07 ~16:20 PST

Status as of 2026-12-07 ~16:20 PST. PREP ONLY (research + script +
narration) by the prep agent. No build, render, push of build code, or
dispatch done. Format approved by the user 2026-12-06 ~01:39 PST (Lincoln
pilot); rollout order: Lincoln first, Jack Ma second, then the rest in
TITLES.md order — Murdoch is #48 ("The Man Who Owned the News",
TITLES.md #48). No Murdoch long exists — research was fresh (see
BEAT-NOTES.md for per-line sources).

## What exists (prep materials, verified on disk 2026-12-07 ~16:20 PST)

- `script.txt` — 9 lines, **185 words** (verified by count: `wc -w` =
  185; words.json = 185 entries, exact token match).
- `BEAT-NOTES.md` — hook beat, per-line fact citations, years + times,
  photo plan (Commons search terms — licences NOT verified in prep, see
  below), disputed-claim attributions, tags/stamps plan, footage: NONE.
- `voice/voice.wav` — **56.06s**, pcm_s16le, 24,000 Hz, mono,
  2,691,016 bytes, md5 **68862832f90be666983a34645cbc2066**
  (verified with ffprobe). DO NOT regenerate — reuse it.
- `voice/words.json` — **185 word entries** (matches the script word
  count exactly, verified token-by-token).
- `voice/line_spans.json` — 9 lines: L1 0.00–4.36, L2 4.89–11.02,
  L3 11.56–17.45, L4 17.79–26.63, L5 27.09–30.94, L6 31.39–38.05,
  L7 38.42–46.97, L8 47.35–51.69, L9 52.09–56.06.
- `voice/spoken.json` — pronunciation overrides (all hyphenated
  number-words: thirty-one, sixty-nine, eighty-five, eighty-seven,
  ninety-six, best-selling; "twenty-one" and "twenty-three" are IN the
  CMU dict and need no override; "Murdoch", "Lachlan", "Dominion",
  "Melbourne", "Adelaide" all verified IN the dict).
- `voice/_raw.wav`, `voice/_take1.wav`, `voice/_raw_words.json` —
  prep intermediates (same as Lincoln/Theranos/RDJ pattern).
- `voice/script.txt` — copy of the script (written by gen_short.py).
- Film duration: voice 56.06s + ~2.0s tail ≈ **58.1s** (in the 45–59s
  band).
- Clean check: peak **0.816** (max_volume −1.8 dB), mean volume
  **−22.2 dB**, RMS 0.0773, **0 clipped** samples (gen clean check +
  independent ffmpeg volumedetect — consistent).
- Punctuation gaps verified: NO violations (comma boundaries ≥0.15s,
  period boundaries ≥0.35s). Zero gaps between ordinary words: 156/184
  — same as the Lincoln pilot's 145/179 and Britney's 157/192; normal
  for continuous Kokoro speech.
- Years spoken (6 distinct): 1931 (5.18–6.13s), 1969 (11.65–12.71s),
  1985 (17.89–18.75s), 1996 (24.49–25.37s), 2011 (31.84–32.87s),
  2023 (38.52–39.69s). "A year later" (L4) carries no year — NO extra
  card. "$787.5 million" (L7) is a sum — NO year card.
- Hook: "One man built the biggest media empire on earth" lands in full
  inside the first 3 seconds: "earth" ends **2.34s**. L1 spans 0.0–4.36s.
- CTA: "Watch the full story on the channel" 54.38–56.06s.
- FIRST TAKE REJECTED: the 199-word script produced a 60.0s voice
  (film ~62s, over the 45–59s band). Script trimmed 199 → 185 words
  and voice regenerated from scratch; the 60.0s take was deleted. Do
  NOT restore it.

## Durable backup (repo — the /tmp copy is NOT durable)

- Pushed to roland123444/zq9x-doc-render, `projects/shorts-murdoch/`
  (script.txt, voice/voice.wav, voice/words.json,
  voice/line_spans.json, voice/spoken.json, BEAT-NOTES.md, STATE.md)
  via the GitHub REST API (`gh api` blobs → tree → commit → ref).
  Commit + blob SHAs: see the coordinator's prep report.
- Voice round-tripped: downloaded back from the repo, md5 matches the
  local file.
- /home write: TRY writing the prep files to
  ~/workspace/long-form-videos/doc-shorts/rupert-murdoch-s1/ — see the
  coordinator's prep report for whether they landed there or only in
  the repo (EDQUOT was blocking /home writes at prep time).

## Open items / flags for the build agent
1. No Murdoch long assets exist: the build must research photos fresh
   from Wikimedia Commons per BEAT-NOTES.md. VERIFY EVERY LICENCE per
   file before use — prep could NOT verify licences (web-search tool
   failed on a local disk-quota spool error, EDQUOT). Portraits of
   Murdoch must be real, licence-verified photos — NEVER a generated
   fake photo of a real person. Same for Lachlan / other family members:
   no free portrait = NAME CARD, never a generated face.
2. LIVING PERSON — attribute every contested claim. Do not add claims at
   build time (captions, cards, tags) beyond the script's careful
   wording: phone hacking = admitted liability / settlements, Murdoch
   himself was never charged; Dominion = settlement, NO admission of
   liability by Fox (stamp/tag must say "SETTLED", never "guilty").
3. Milly Dowler (L6): narration references a murdered schoolgirl. The
   screen must NOT show her photo, no body, no gore, no distress
   imagery. Place/document treatment only (News of the World masthead
   or Wapping building). NO KILLED stamps anywhere in this short.
4. "CLOSED 2011" stamp on the News of the World card (L6); "$787.5M
   SETTLEMENT" tag (L7). Year cards: 1931, 1969, 1985, 1996, 2011, 2023
   (bold, at the moment each year is spoken).
5. NO free footage clip was found; do not add one unless a verified
   public-domain/CC clip turns up in the build pass. Leveson Inquiry /
   Parliamentary footage is NOT assumed free — check the licence.
6. The succession outcome: the script claims only that the children
   "went to court over the inheritance". Do not add an outcome claim
   (e.g. the reported September 2025 settlement leaving Lachlan in
   control) at build time without re-verifying it.
7. Listening pass at build time: confirm "Murdoch", "Lachlan",
   "Dominion", "eighty-seven point five" and the $787.5M line sound
   clean in the delivered voice (alignment is exact, 185/185).

## What is NOT done (build checklist, for the build agent)
1. Read `BEAT-NOTES.md` fully (script, photo plan, board layout notes,
   tags, "CLOSED 2011" / "SETTLED" stamps, year cards per-card TC/TR/BC,
   end card/CTA).
2. Research + verify every photo licence on Commons before use; gather
   enough UNIQUE photos (no reuse) — Murdoch portrait(s), The Sun /
   News of the World / The Times, New York Post, Fox / Fox News
   building exteriors, Wapping, Lachlan portrait if free, court/trust
   document cards.
3. Create scaffold by copying the vertical engine fork — reuse the
   template in `~/workspace/long-form-videos/alexandria/gh-repo/projects/shorts-lincoln/board_engine.py`
   (topic-agnostic fork of the Ripper vertical engine) or the Ripper
   scaffold — do NOT redo the parameterization from scratch. Swap in
   the Murdoch data (cards/tags/camera/assets/script). Copy the
   prepped voice files into the scaffold `voice/` (voice.wav,
   words.json, line_spans.json, spoken.json).
4. Adapt `make_captions.py` (Noto Sans Bold 100, MarginV 460, ≤3 words,
   split >940px), `make_sfx_bed.py` (clicks/thuds/draws), and the audit
   script from the Lincoln scaffold templates — same gates (a)–(q) +
   hook in 3s + CTA. Audit → **0 failures** before any render.
5. Write the three workflows named shorts-rupert-murdoch:
   `render-kaz-shorts-rupert-murdoch.yml` (proof = full film in one
   dispatch), `render-kaz-shorts-rupert-murdoch-full.yml` (2–3 chunk
   matrix), `join-kaz-shorts-rupert-murdoch.yml` (concat `-an`, mux
   voice + SFX bed loudnorm −15, burn captions, CRF-30). Copy/adapt
   from the Lincoln workflows.
6. Push via the REST-API pattern (`gh api` blobs → tree → commit →
   ref; NEVER `git status` / `git diff --cached`; NEVER a full clone;
   NEVER plain `git push` from a blob-less clone).
7. GitHub proof of the full film verified in pixels; fix in code, re-prove,
   until 0 failures.
8. Full render (2–3 chunks) → join → verify frame count EXACT, duration
   45–59s, 1080x1920, 30fps, audio volumedetect mean ≈ −15.9/max real,
   SFX clicks measured in delivered audio.
9. Deliver to
   `~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/rupert-murdoch-short.mp4`;
   re-check size + md5 60s after copying.
10. Write PROOF-REPORT.md here
    (`~/workspace/long-form-videos/doc-shorts/rupert-murdoch-s1/`) and
    report to the coordinator (file + size + md5 + frames + duration +
    audio numbers + proof summary + blemish named). Then STOP.

## Standing constraints (unchanged)
GitHub-only renders; one-at-a-time downloads with sha256; `-an` join +
explicit `-map 0:v:0 -map 1:a:0` mux; verify by frame count + audio
measurement; standing autopilot clearance (2026-11-29) covers the work.
No KILLED stamps, no body photo. No disclaimer card. Broadcast-clean,
no sexual detail ever.
