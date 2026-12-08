# Delivery loop — 18 quota-blocked documentary shorts

**State (2026-12-08 ~00:05 PST): 51/51 shorts built and verified. 33 in goal files.
18 verified finals blocked from delivery by the disk quota (EDQUOT).**

Goal dir: `~/workspace/goals/free-fast-rig-for-10-20-minute-faceless-videos/files/doc-shorts/`
Repo: `roland123444/zq9x-doc-render`

## How the loop works

`delivery-loop-18.sh` — 16 attempts × 30 min. Downloads artifacts **one at a time**
(`gh run download` first, curl via the artifacts API on timeout — fallback proven),
verifies md5 + size at staging, after copy, and after a 60s re-check, removes any
partial a failed copy leaves. Also replaces `boudica-s1/final/boudica-short.mp4`
(v2 → v3) once v3 lands in goal files.

**If the VM restarts, /tmp is wiped and the loop dies — relaunch from this repo copy:**
`bash projects/delivery-loop/delivery-loop-18.sh` (run it from a fresh blob-less
checkout or any shell with `gh` authenticated as roland123444; it backgrounds
itself per attempt and logs to `/tmp/delivery-loop-18.log`).

## The 18 files

| # | Target file | Size (B) | md5 | Artifact | Join run |
|---|---|---|---|---|---:|
| 32 | great-pyramid-short.mp4 | 5020514 | 187a41483b10889bdf4e030335940762 | shorts-great-pyramid-final | 47719705109 |
| 34 | hatton-garden-short.mp4 | 7690488 | 74496ab32b39804d0783953e00f8cef5 | shorts-hatton-garden-final | 47720500306 |
| 35 | boudica-short.mp4 (v3) | 5705813 | 656167b85c2b7083566e647574e9dc6a | shorts-boudica-final | 47717999876 |
| 36 | mike-tyson-short.mp4 | 4790729 | 4f14a68e6f4af150bc860641fc84d9c8 | shorts-mike-tyson-final | 47750525224 |
| 37 | charles-ponzi-short.mp4 | 5287873 | e8f22391398874de8d07a82c36a8d147 | shorts-charles-ponzi-final | 47750761014 |
| 38 | caligula-short.mp4 | 4418596 | 364f9226cb8533b53902e233d76cf7fb | shorts-caligula-final | 47752073854 |
| 39 | michael-jordan-short.mp4 | 5069164 | 4ab47d4645c60ab27d169a66819d0383 | shorts-michael-jordan-final | 47750863744 |
| 40 | menendez-brothers-short.mp4 | 4720299 | 7848bd410704f24f093368d98781d211 | shorts-menendez-brothers-final | 47751844109 |
| 41 | nero-short.mp4 | 4919432 | ee007d4e3cf642d4e0443df2ad0fc4e1 | shorts-nero-final | 47956914649 |
| 42 | tiger-woods-short.mp4 | 4523165 | 3996cfb0b4e6c4daabee49ccc4671076 | shorts-tiger-woods-final | 47972515363 |
| 43 | onecoin-short.mp4 | 6183497 | 5be0ad99cbaee72e5f683fbd2177cfda | shorts-onecoin-final | 47964325664 |
| 44 | hatshepsut-short.mp4 | 6142232 | f89b8ec8fa366a1b3d6ad5230565d5a2 | shorts-hatshepsut-final | 47966678302 |
| 45 | bernard-arnault-short.mp4 | 5176432 | fa731358b0ffeec45d88fb8c56153af6 | shorts-bernard-arnault-final | 47957851628 |
| 46 | carlton-cannes-short.mp4 | 4941856 | 179a5a1ffaaf10551e05487483d2ef1d | shorts-carlton-cannes-final | 47992375902 |
| 47 | ramesses-short.mp4 | 5500658 | 97694ff0d8258658a4938001872ab78f | shorts-ramesses-final | 47987402868 |
| 48 | rupert-murdoch-short.mp4 | 5649167 | baee559ab7eee1d4397e03cafeddda0d | shorts-rupert-murdoch-final | 47990155192 |
| 49 | billion-heist-short.mp4 | 4161750 | efa5fe0f0cf58f9d3b89003804d26f26 | shorts-billion-heist-final | 47986381499 |
| 50 | machu-picchu-short.mp4 | 6420596 | 5e8276e599fcee808ae5b3e52a9a61b9 | shorts-machu-picchu-final | 47986990399 |

All 18 are 1080×1920, 30fps, audit 0/0, audio measured −16.3…−16.6 / −0.8…−1.3 dB.
Durations/frames: GP 57.80s/1734f, Hatton 58.90s/1767f, Boudica 57.90s/1737f,
Tyson 58.00s/1740f, Ponzi 58.30s/1749f, Caligula 56.10s/1683f, Jordan 57.90s/1737f,
Menendez 54.40s/1632f, Nero 57.80s/1734f, Tiger 58.70s/1761f, OneCoin 57.90s/1737f,
Hatshepsut 54.70s/1641f, Arnault 58.90s/1767f, Carlton 58.20s/1746f,
Ramesses 57.90s/1737f, Murdoch 58.10s/1743f, Heist 55.80s/1674f, Machu 55.00s/1650f.

## Notes

- **Delete nothing** to free space — no deletions without the user's explicit say-so.
- Quota headroom fluctuates minute by minute; a passing 5 MB test write does NOT
  mean the quota cleared. Keep retrying on a schedule.
- /tmp (512 MB tmpfs) is NOT durable — VM restarts wipe it. This repo copy is the
  durable record of the loop + item table.
