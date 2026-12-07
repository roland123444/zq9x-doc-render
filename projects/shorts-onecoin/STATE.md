# OneCoin short (#43 of 51) — STATE

Prep agent, 2026-12-07. Research + script + narration ONLY. No build yet.

## Script

- File: `script.txt` (also `voice/script.txt`, `voice/spoken.json`)
- 9 lines, **183 words**. Hook = the $4 billion (previous round's prep was 180
  words / 9 lines with the same hook, but its files were wiped by VM restarts;
  this script was rebuilt from scratch and re-verified).
- Years spoken (each gets a big bold year card in the build):
  - **2014** — word "fourteen", 9.27–9.74s (line 3, 8.50–13.55)
  - **2017** — word "seventeen", 29.10–29.74s (line 6, 27.65–37.17);
    "October" spoken 27.75–28.24s
- No other years are spoken. The FBI listing (June 2022) and the $5M reward
  rise (June 2024) are NOT spoken as years — do not add year cards for them.

## Hook timing (first 3 seconds)

- "Four" 0.00–0.26, "billion" 0.26–0.64, "dollars" 0.64–1.14,
  "three" 1.32–1.51, "million" 1.51–1.81, "people" 1.81–2.19,
  "and" 2.19–2.38, "one" 2.38–2.56, "woman" 2.56–2.82, "who" 2.82–3.02.
- "$4 billion" lands in the first ~1.1s. Full hook line ends 4.21s.

## Voice

- Kokoro `am_liam`, speed 1.0, ONE continuous take, spliced pauses
  (commas ~0.15s, periods ~0.35s, zero zero-gaps within sentences).
- `voice/voice.wav`: **55.93s**, 24 kHz mono, md5
  `4af18d1c3ac886753afcd7794a0f01e1`, peak 0.838, rms 0.0779,
  clipped samples 0. Film estimate (voice + 2s): **57.9s** — inside 45–59s.
- `voice/words.json`: 183 words, real timings, matches script exactly
  (verified after punctuation strip). `voice/line_spans.json`: 9 spans.
- Line spans: L1 0.00–4.21, L2 4.64–8.04, L3 8.50–13.55, L4 13.94–18.79,
  L5 19.17–27.07, L6 27.65–37.17, L7 37.53–41.52, L8 41.91–50.46,
  L9 50.85–55.93.
- Pronunciation overrides (`voice/spoken.json`, all fragments verified in the
  CMU dict): Ignatova → "in nat ova", Ruja → "rue ja",
  Cryptoqueen → "crypto queen", OneCoin → "one coin", FBI → "f b i",
  co-founder → "co founder", cryptocurrency → "crypto currency".
  ("cryptocurrency" itself is NOT in the CMU dict; the split is required.)

## Fact base (verified 2026-12-07, primary/reputable sources)

- OneCoin launched 2014, founded by Ruja Ignatova, who called herself the
  "Cryptoqueen" and promised it would beat Bitcoin.
- US prosecutors say investors put in more than $4 billion worldwide
  (State Dept: "more than $4 billion defrauded"); ~3–3.5 million victims.
- Prosecutors say there was no real blockchain: coins were entries in a
  company database, price set by the company.
- 25 October 2017: Ignatova boarded a Ryanair flight Sofia → Athens instead
  of speaking to investors in Lisbon; no confirmed sighting since. A sealed
  US arrest warrant had been signed days before.
- Brother Konstantin Ignatov pleaded guilty to fraud (Nov 2019).
  Co-founder Karl Sebastian Greenwood sentenced to 20 years (2023).
- FBI added Ignatova to the Ten Most Wanted Fugitives list June 2022;
  State Dept reward up to $5 million (June 2024).
- Sources: FBI Ten Most Wanted listing; US State Dept Rewards Program
  (26 June 2024); US DOJ/SDNY filings; BBC "The Missing Cryptoqueen";
  Wikipedia "Ruja Ignatova"/"OneCoin" cross-checked against the above.
- Consulted only (NOT copied unchecked): the old stickman short script
  `~/workspace/shorts-batch-4/scripts/crime-37-onecoin.md` — every claim in
  the new script was re-verified above.

## Safety flags for the build agent

- Ignatova is CHARGED, never tried or convicted in the US case — the script
  never calls her convicted and attributes the fraud claims to prosecutors
  ("prosecutors say"). Description must carry "charged, presumed innocent
  until proven guilty". No disclaimer card at the start (standing rule).
- The 2018 murder theory (unconfirmed, from Bulgarian police files) is NOT
  used anywhere. Script says only "never seen again".
- No sexual detail, no child in distress, no gore — nothing of that kind in
  this story. Broadcast-clean throughout.
- "More than four billion dollars" (L4) is the prosecutors' figure; "$5
  million reward" (L8) is "up to $5 million" — keep the on-screen bar as
  "$5 MILLION REWARD" (matches narration), note "up to" in the description
  if the description mentions it.
- Ruja photos: free portrait EXISTS — FBI photo (public domain) and
  "Dr. Ruja Ignatova.jpg" (CC BY-SA 2.0, OneCoin Corporation — credit in
  description). Never use a press photo; never generate a face.
- No free portrait confirmed for Konstantin Ignatov or Karl Sebastian
  Greenwood — name cards only.
- CTA at end is spoken AND on-screen; related video = the OneCoin long.

## Where the files live (DISK QUOTA — READ THIS)

- /home writes are BLOCKED by EDQUOT (even 0-byte touch fails, checked
  2026-12-07 ~13:57 PST; df shows 48G free). The prep dir
  `~/workspace/long-form-videos/doc-shorts/onecoin-s1/` could NOT be created.
- Staging (NOT durable — /tmp is wiped on VM restart):
  `/tmp/onecoin-prep/onecoin-s1/` — script.txt, BEAT-NOTES.md, STATE.md,
  voice/voice.wav, voice/words.json, voice/line_spans.json,
  voice/spoken.json, voice/script.txt.
- Durable backup: pushed to `roland123444/zq9x-doc-render` under
  `projects/shorts-onecoin/` via `gh api` REST push (blob-less fetch +
  create blob → tree with base_tree → commit → ref; verified every blob
  SHA against local hash-object). Commit: fcb187d6cfe699ff56ef5193bd27bb393f44074f (8 files: script.txt, BEAT-NOTES.md, STATE.md, voice/voice.wav, voice/words.json, voice/line_spans.json, voice/spoken.json, voice/script.txt).
- The build agent MUST pull the prep from the repo if /home is still
  quota-blocked; if /home headroom returns, copy the files into
  `~/workspace/long-form-videos/doc-shorts/onecoin-s1/` first.
