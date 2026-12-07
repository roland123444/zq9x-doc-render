# STATE — nero-s1 (Nero short, #41) — PREP DONE, awaiting build

Status as of 2026-12-07 ~08:15 PST. PREP ONLY (research + script +
narration) by the prep agent. No build, render, push of build code, or
dispatch done. Format approved by the user 2026-12-06 ~01:39 PST (Lincoln
pilot); rollout order: Lincoln first, Jack Ma second, then the rest in
TITLES.md order — Nero is #41 ("Nero: He Didn't Fiddle While Rome Burned
— What He Did Was Worse", TITLES.md L73). No Nero long exists yet; no prior
Nero research dir existed — all research done fresh for this prep.

## What exists (prep materials, verified 2026-12-07 ~08:15 PST)
All under `~/workspace/long-form-videos/doc-shorts/nero-s1/`, EXCEPT the
voice wav (see the quota flag below — durable copy is in the repo).
- `script.txt` (1,068 bytes, md5 a821ed26681a53ed35d93327ea8f59e7) — 9 lines,
  **195 words** (verified by count and by alignment: words.json matches
  the script word-for-word, 195/195, zero mismatches).
- `BEAT-NOTES.md` — hook beat, per-line fact citations (Wikipedia "Great
  Fire of Rome" via Tacitus/Suetonius/Dio; Britannica fiddle article;
  History Extra; National Geographic; History.com; BiblicalTraining;
  mass-production ancient-history research file L8), years + times, photo
  plan (12 distinct files, none reused; 4 licences need confirmation at
  build — see BEAT-NOTES.md), KILLED-stamp decision (NONE planned — no
  verified killing-site place photo), tags/stamps plan, year-card placement.
  NOTE: BEAT-NOTES.md and this STATE.md could NOT be written to /home at
  prep time (disk quota EDQUOT, even for ~10 KB text files) — staged in
  /tmp/nero-prep/ and pushed to the repo; retry the /home write when quota
  allows.
- `voice/voice.wav` — **55.83s**, pcm_s16le, 24,000 Hz, mono, 2,679,724
  bytes, md5 992f354cd16d41d0e22500dfc162622c (verified with ffprobe on the
  staged copy). DO NOT regenerate — reuse it. Peak 0.819 (max −1.7 dB),
  RMS 0.0764 (mean −22.3 dB), **0 clipped** samples.
- `voice/words.json` (11,267 bytes, md5 71bb4a8ae3e6617a91347bd20e2c2b32) —
  **195 word entries**, all matching the script words exactly.
- `voice/line_spans.json` (473 bytes, md5 62a294485240e54eb856fa5fe3232a31) —
  9 lines: L1 0.00–5.27, L2 5.79–13.78, L3 14.30–19.31, L4 19.68–24.69,
  L5 25.05–32.90, L6 33.39–36.53, L7 36.93–42.43, L8 42.92–50.81,
  L9 51.15–55.83.
- `voice/_raw_words.json` (11,253 bytes, md5 23263228eb2e4f6e0e696624056c944b)
  — alignment of the raw 53.7s take.
- `voice/spoken.json` (573 bytes, md5 44ef1a6a85e68fc70dce66c313fb88ca) —
  pronunciation overrides written for this short (no long spoken.json
  exists to copy): Nero "nee row", Antium "an tee um", Agrippina "a grip
  pee nah", Octavia "ok tay vee a", Tacitus "tass it us", Suetonius "sway
  toe nee us", Domus "dom us", Aurea "or ay a", Maximus "max im us",
  "Troy's" "troy s", "sixty-four" "sixty four", "thirty-five" "thirty
  five", "fifty-nine" "fifty nine", "sixty-two" "sixty two",
  "sixty-eight" "sixty eight". Every expanded fragment was verified
  against the PocketSphinx CMU dict before generation (224 expanded
  tokens, 0 unknown words; two first-draft fragments, "een" and "mus",
  were caught by the check and replaced).
- `voice/script.txt` — copy of the script (1,068 bytes, md5
  a821ed26681a53ed35d93327ea8f59e7, identical to the project script).
- Narration pipeline: `~/workspace/long-form-videos/doc-shorts/gen_short.py`
  (stock script; aligner `~/workspace/long-form-videos/brinks-mat/
  align_wbeam.py`, wbeam=1e-40 — aligned first try, no override needed).
  The stock script was run as `gen_short.py nero-s1 nero`; the second
  argument is only a fallback for copying a long's spoken.json, and no
  copy happened because `voice/spoken.json` already existed.
- Film duration: voice 55.83s + ~2.0s tail ≈ **57.8s** (in the 45–59s
  band, ~1.2s of margin).
- Years spoken (4 distinct): 64 AD — word "sixty-four" at **6.14–6.80s**
  (L2); 59 AD — word "fifty-nine" at **39.18–39.83s** (L7); 62 AD — word
  "sixty-two" at **41.82–42.43s** (L7); 68 AD — word "sixty-eight" at
  **43.27–43.86s** (L8). Four big bold year cards, one at each moment.
  "Thirty-five" (14.94–15.44s, L3) is miles, not a year — no card.
- Hook: "fiddled" (L1 word 4) spoken at **1.06–1.43s** — inside the first
  3 seconds; L1 spans 0.0–5.27s.

## ⚠️ DISK QUOTA FLAG — voice wav NOT on /home (EDQUOT)
Writes under /home fail with "Disk quota exceeded" for files larger than
~1 MB, continuously since Dec 6 — and at 08:15 PST even ~10 KB text writes
failed. Timeline for this prep:
- 3 MB quota-test write to /home SUCCEEDED at ~08:10 PST.
- First stock gen_short.py run: Kokoro take completed (53.7s) but the
  `_take1.wav` write failed (LibsndfileError "System error") and the
  process died (Bus error, exit 135) — the take was lost.
- Patched run (wavs staged in /tmp/nero-prep/voice/): take + alignment +
  clean check all SUCCEEDED, but all three wav copies to /home failed
  with Errno 122. Retries at ~08:14 PST also failed.
- DURABLE COPY (repo): `voice.wav` pushed to roland123444/zq9x-doc-render
  via GitHub REST API (blob-less fetch + blob → tree → commit → ref).
  Commit **e49b6909aa0a65d6b7e74eda820c981be793f9b5** ("Nero short (#41):
  backup voice.wav (55.8s, Kokoro am_liam)"), path
  `projects/shorts-nero/voice/voice.wav`, blob SHA
  21dc5908d9ad2408b37643735c1c12cdbdfbb4bd (verified against the local
  hash: sha1 of "blob 2679724\\0" + bytes), size 2,679,724, md5
  992f354cd16d41d0e22500dfc162622c. Verified back from the API: main
  points at e49b6909, recursive tree lists the file at that blob SHA and
  size.
- STAGED COPIES (ephemeral — /tmp is wiped by VM restarts, NOT durable):
  /tmp/nero-prep/voice/voice.wav (md5 992f354cd16d41d0e22500dfc162622c),
  /tmp/nero-prep/voice/_raw.wav and _take1.wav (both md5
  4d275bb3858ec644d77628e86002ee3b, 2,577,004 bytes, 53.7s raw take).
- BEAT-NOTES.md + this STATE.md were also staged in /tmp/nero-prep/ and
  pushed to the repo in the backup commit series (commit SHA in the
  coordinator's handoff report). Retry copying all of them to /home when
  quota allows.
- ⚠️ `voice/_take1.wav` ON /home IS A TRUNCATED PARTIAL (1,794,048
  bytes, md5 e61454c05335b9c2b0c5e493b0e61c3f) — left by the failed first
  copy attempt. It is NOT a valid take. Do NOT let stock gen_short.py
  reuse it as a checkpoint (it reuses any >0-byte _take1.wav). It was NOT
  deleted (standing "delete nothing" rule) — overwrite it with the full
  staged copy (md5 4d275bb3858ec644d77628e86002ee3b) when quota allows.
- Both gen_short.py runs ended with a Bus error (exit 135) at interpreter
  shutdown AFTER all work was done — outputs verified intact; the bus
  error appears to be a kokoro_onnx teardown quirk, not a data loss.

## Open flags for the build
- Pull `voice.wav` from the repo commit above (or retry the /home copy)
  before rendering; do NOT regenerate the voice.
- Confirm 4 photo licences at build (P4 intaglio, P10 aureus, P11
  Glyptothek bust; exact CC versions of P8/P9). Het Valkhof gold-coin
  file NOT verified — do not use unverified.
- Source at build (not sourced in prep — two web searches failed with a
  tool error and were not repeated): Anzio/Antium photo, Octavia portrait
  (coin if verified, else name card — never generate), modern violin
  photo, map of ancient Rome, Forum/Palatine wide for the CTA.
- No KILLED stamp planned — do not improvise one onto a painting or the
  wrong place (see BEAT-NOTES.md).
- CTA wording (spoken + on-screen): "Watch the full story on the
  channel." (L9, 51.15–55.83s).
