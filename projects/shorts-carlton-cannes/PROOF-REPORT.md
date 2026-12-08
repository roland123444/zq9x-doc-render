# PROOF REPORT — Carlton Cannes Heist short (#46 of 51)

Build commit: `34780360e2fe375c7fd697f67fb7efe2fb0180f1` (main, roland123444/zq9x-doc-render)
Project: `projects/shorts-carlton-cannes/`
Film: 58.2 s, 1,746 frames, 1080x1920, 30 fps. Voice 56.187 s (prep, md5
`8c62557f61dc0752be1f9d2ada6831d2`), 73 caption events, max rendered width 929 px (limit 940).

## Audit

`audit_shorts_carlton_cannes.py` — **0 failures, 0 warnings** (round 5, after the stamp fix below).
Gates (a)–(t) all pass, incl. (s) CTA title + lines ≤1000 px with ≥40 px margins
(title 942 px / 69 px margins; sub1 576 px; sub2 839 px) and (t) every tag fully in
frame for its whole life at 0.1 s samples.

## Proof render 1 — full film (run 47989189901, commit 5e4cba82)

- Artifact `shorts-carlton-cannes-proof`: `proof_v01.mp4`, 4,985,600 B,
  md5 `a2af25aedd7203596910b4e1566d67e9`.
- ffprobe: 1,746 frames, 1080x1920, 30 fps, 58.20 s.
- Audio by measurement (volumedetect): mean −15.8 dB, max −1.3 dB — voice present, not silent.
- Pixel checks (19 frames inspected at 540x960 + full-res red/white analysis):
  hook 2.0 (Carlton punch, tag typing), croisette 6.2 (map + Cannes marker),
  year card 8.5 ("2013" big bold, red underline), diamonds 10.6 (tag typing;
  year card fading out over the photo for its last 0.4 s — designed fade),
  doors 15.8, briefcase 21.0, ring 26.6, L6 cluster 31.0 (5 photos + $53M paper,
  all ovals + ropes), police 33.5, L7 cluster 35.5 (pull-back tag "$53 MILLION"
  fully in frame), BIGGEST stamp 40.5 (fully on the EUR 103M paper),
  Lloyd's 43.0 (tall portrait), L8 cluster 46.0, prison 51.8 ("PINK PANTHERS"
  tag fully typed), CTA 55.5 (title + both subs fully readable over the dimmed
  full board). Pull-back tag 42.0 ("EUR 103 MILLION") fully in frame.
  Camera motion measured in pixels: 0.5 s-apart frames differ by 3.2–3.4 mean
  abs diff, 1.5 s-apart by 9.5 — camera never frozen. Red pixels present in
  every sampled frame (4,415–15,738).
- **One defect found:** at 48.0 the NEVER FOUND stamp was cut at the right
  frame edge — it slams at 47.8 while the camera was still gliding (47.0–48.57)
  to the prison punch, dragging the paper and stamp half off-frame.

## Fix

Camera now holds the L8 cluster through 48.0 (stamp slams in full frame) and
snaps to the prison punch at 48.05 (prison card 97% opaque by then). Re-audit
0/0, slots unchanged. Fix commit: `34780360e2fe375c7fd697f67fb7efe2fb0180f1`.

## Proof render 2 — targeted re-proof, frames 1410–1560 (run 47990807779)

- Artifact: `proof_v01.mp4`, 428,124 B, md5 `740e544e8d8c7166c1c3ff15b4c851ea`,
  150 frames, 5.0 s.
- Pixel check at 48.0: **NEVER FOUND stamp fully in frame** on the
  EUR 1M REWARD paper, L8 cluster framing (briefcase, ring, police, Lloyd's,
  prison fading in — all with red ovals; BIGGEST stamp visible on the
  EUR 103M paper). Fix verified.

## Full render

Dispatched after this report: `render-kaz-shorts-carlton-cannes-full.yml`
(3 chunks x 582 frames), then `join-kaz-shorts-carlton-cannes.yml`.
Final verification (frame count, duration, resolution, audio by measurement,
captions + key frames in pixels incl. CTA subtitle fully readable and every tag
contained at pull-back) is recorded in the delivery report to the coordinator,
not in this file.
