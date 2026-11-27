# WORKFLOW-NOTES — render-kaz.yml (Sun Off, Kaz engines)

Exact GitHub invocation for the coordinator's `render-kaz.yml`. Everything
runs on `ubuntu-latest` runners. NOTHING renders locally. Film: 1920x1080,
30 fps, 19,494 frames (649.8 s), voice `voice/voice.wav` 649.18 s (24 kHz
mono, reused narration). Repo root in the workflow is
`${{ github.workspace }}`; project dir is `projects/sun-off-doc`.

## 0. Shared setup (every job)

```yaml
runs-on: ubuntu-latest
env:
  DOC_PROJECT: ${{ github.workspace }}/projects/sun-off-doc
  SUNOFF_FONTS: ${{ github.workspace }}/.doc-cache/fonts
steps:
  - uses: actions/checkout@v4
  - name: Install ffmpeg
    run: |
      sudo apt-get update -qq
      sudo apt-get install -y -qq ffmpeg
      ffmpeg -version | head -1
  - uses: actions/setup-python@v5
    with:
      python-version: '3.12'
  - name: Install render deps
    run: pip install --quiet numpy opencv-python-headless pillow
  - name: Place fonts
    run: |
      mkdir -p "$SUNOFF_FONTS"
      cp fonts/*.ttf "$SUNOFF_FONTS/"
      ls -la "$SUNOFF_FONTS"
```

The engines resolve fonts as: `$SUNOFF_FONTS` first, then
`projects/sun-off-doc/../../fonts`, then the doc-engine cache. They read
CourierPrime-Bold.ttf (mono) + SourceSerif4.ttf (serif) only — no dependency
on runner system fonts. (Kaz's FreeMono/Caladea paths are gone.)

## 1. Prep — make the sepia map (runs first in every render job)

`make_map.py` renders the doc-engine basemap (vendored at `engine/docukit`,
`data/` geo) with the fixed full-world camera and a sepia grade. It is
idempotent and fast (~1 min), so **every render job runs it first** instead
of passing the PNG between jobs.

```bash
cd projects/sun-off-doc
python make_map.py
ls -la world_map_sepia.png
python -c "import cv2; im = cv2.imread('world_map_sepia.png'); print(im.shape); assert im.shape == (1080, 1920, 3)"
```

Expected: `world_map_sepia.png`, 1920x1080. If it is missing, `board_engine.py`
fails at `build_bg()` (cv2.imread returns None) — that is the first thing to
check on a board failure. `--dry-run` only checks paths/constants.

## 2. Board chunks (matrix, 8 jobs)

Board frames cost ~0.15-0.3 s/frame/core at 1080p. Full film 19,494 frames
= ~50-100 core-minutes; split into 8 chunks of ~2,437 frames (~6-12 min each).

| Chunk | Frames (start, end) | Command (in `projects/sun-off-doc`) |
|---|---|---|
| 1 | 0 - 2437 | `python board_engine.py full 0 2437 chunk_1.mp4` |
| 2 | 2437 - 4874 | `python board_engine.py full 2437 4874 chunk_2.mp4` |
| 3 | 4874 - 7311 | `python board_engine.py full 4874 7311 chunk_3.mp4` |
| 4 | 7311 - 9748 | `python board_engine.py full 7311 9748 chunk_4.mp4` |
| 5 | 9748 - 12185 | `python board_engine.py full 9748 12185 chunk_5.mp4` |
| 6 | 12185 - 14622 | `python board_engine.py full 12185 14622 chunk_6.mp4` |
| 7 | 14622 - 17059 | `python board_engine.py full 14622 17059 chunk_7.mp4` |
| 8 | 17059 - 19494 | `python board_engine.py full 17059 19494 chunk_8.mp4` |

Each chunk job: shared setup + `python make_map.py` + its chunk command.
Timeout 90 min per job. Upload each `chunk_N.mp4` as an artifact
(`if-no-files-found: error`). Verify per chunk:

```bash
ffprobe -v error -show_entries stream=nb_frames,width,height,r_frame_rate,codec_name \
  -of default=nw=1 chunk_1.mp4
# expect: 2437 frames (chunk 8: 2435), 1920x1080, 30/1, h264
```

## 3. Concat the board master

```bash
printf "file 'chunk_1.mp4'\nfile 'chunk_2.mp4'\nfile 'chunk_3.mp4'\nfile 'chunk_4.mp4'\nfile 'chunk_5.mp4'\nfile 'chunk_6.mp4'\nfile 'chunk_7.mp4'\nfile 'chunk_8.mp4'\n" > chunks.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i chunks.txt -c copy board.mp4
ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 board.mp4
# expect: 19494
```

All chunks share codec/params (libx264 CRF 18, yuv420p), so `-c copy` concat
is exact. If a chunk is short, the concat frame count will show it — do not
proceed to splice with a short master.

## 4. Vintage inserts (2 jobs, or one job running both)

```bash
cd projects/sun-off-doc
python vintage_engine.py full opening vintage_opening.mp4   # frames 630-1008 (378 f, 12.6 s)
python vintage_engine.py full twist vintage_twist.mp4       # frames 17670-17991 (321 f, 10.7 s)
ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 vintage_opening.mp4  # expect 378
ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 vintage_twist.mp4    # expect 321
```

Stills for a look check without a full insert render:

```bash
python vintage_engine.py stills opening 22.0,26.0,31.0
python vintage_engine.py stills twist 590.0,594.0,598.0
```

## 5. Splice inserts into the board master (Kaz splice.sh pattern)

Each splice replaces frames 1:1, so frame counts never change and the second
splice's frame numbers stay valid. Apply opening first, then twist.

```bash
# opening: replace board frames [630, 1008)
ffmpeg -loglevel error -y -i board.mp4 -i vintage_opening.mp4 -filter_complex \
 "[0:v]trim=end_frame=630,setpts=PTS-STARTPTS[a];[0:v]trim=start_frame=1008,setpts=PTS-STARTPTS[c];[a][1:v][c]concat=n=3:v=1[v]" \
 -map "[v]" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p board_s1.mp4
ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 board_s1.mp4  # expect 19494
# twist: replace board frames [17670, 17991)
ffmpeg -loglevel error -y -i board_s1.mp4 -i vintage_twist.mp4 -filter_complex \
 "[0:v]trim=end_frame=17670,setpts=PTS-STARTPTS[a];[0:v]trim=start_frame=17991,setpts=PTS-STARTPTS[c];[a][1:v][c]concat=n=3:v=1[v]" \
 -map "[v]" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p board_spliced.mp4
ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 board_spliced.mp4  # expect 19494
```

## 6. Mux voice + loudnorm -15 LUFS (final master, no captions yet)

```bash
ffmpeg -y -i board_spliced.mp4 -i voice/voice.wav \
  -map 0:v:0 -map 1:a:0 \
  -filter:a loudnorm=I=-15:TP=-1.5:LRA=11,apad -shortest \
  -ar 48000 -ac 2 -c:v libx264 -preset veryfast -crf 30 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart sun-off-doc_v01.mp4
```

Notes: `-15 LUFS` is the standing rule (NOT Kaz's -14). `apad -shortest`
pads the 649.18 s voice with silence to the 649.8 s video so the title fade
to black keeps its full 0.62 s tail. Explicit `-map 0:v:0 -map 1:a:0`
(no silent-track accidents).

## 7. Captions burn (FINAL only, after the proof is approved)

Burn from the CRF-18 spliced master (not from the CRF-30 mux), same audio
chain, CRF-30 + AAC 192k. Captions file: `projects/sun-off/sun-off-captions.ass`
(846 events, Noto Sans Bold 56, MarginV 260 — reused, never regenerated).

```bash
ffmpeg -y -i board_spliced.mp4 -i voice/voice.wav \
  -map 0:v:0 -map 1:a:0 \
  -vf "ass=projects/sun-off/sun-off-captions.ass" \
  -filter:a loudnorm=I=-15:TP=-1.5:LRA=11,apad -shortest \
  -ar 48000 -ac 2 -c:v libx264 -preset veryfast -crf 30 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart sun-off-doc_final.mp4
```

## 8. Verification (every deliverable)

```bash
# exact frame count + size (final must be < 100 MB)
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames -of default=nw=1 sun-off-doc_final.mp4
# expect: 19494 frames, 1920x1080, 30/1, duration ~649.8 s, size < 100,000,000
# audio by measurement (not by the stream existing)
ffmpeg -i sun-off-doc_final.mp4 -vn -af volumedetect -f null -
# expect: mean_volume and max_volume printed; a silent track reads mean -91 dB (fail)
# stills for the contact sheet (one per beat; full list in BEAT-LIST.md)
ffmpeg -y -ss 2 -i sun-off-doc_final.mp4 -frames:v 1 still_002s.png
```

## 9. Proof first (before any full render)

Render frames 0-1800 only, mux with the first 60 s of voice, NO captions:

```bash
cd projects/sun-off-doc
python make_map.py
python board_engine.py full 0 1800 proof_board.mp4
ffmpeg -y -i proof_board.mp4 -i voice/voice.wav \
  -map 0:v:0 -map 1:a:0 -filter:a loudnorm=I=-15:TP=-1.5:LRA=11 -t 60 \
  -c:v libx264 -preset veryfast -crf 30 -pix_fmt yuv420p -c:a aac -b:a 192k \
  -movflags +faststart proof_v01.mp4
ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 proof_v01.mp4  # expect 1800
```

Extract 6-8 stills for the user to confirm the style (the contact sheet):

```bash
for t in 2 8 16 24 30 36 45 55; do
  ffmpeg -y -loglevel error -ss $t -i proof_v01.mp4 -frames:v 1 proof_still_${t}s.png
done
```

NO full render until the user confirms the proof. Board stills without a
render (layout check only): `python board_engine.py stills 2,8,16,24,30`
writes `stills.mp4` (one frame per timestamp) — needs `world_map_sepia.png`
present, i.e. run `make_map.py` first.

## 10. What could not be verified locally (GitHub-only)

- `make_map.py` output: the sepia PNG is only proven when it renders on the
  runner (basemap + sepia grade + 1920x1080 shape assert in §1). The board
  engine's `build_bg()` (map paste + chapter panels) has never executed
  anywhere yet — the proof render is its first run. If the proof frames show
  a missing/wrong map, check §1 first, then the MAP_* constants shared
  between `make_map.py` and `board_engine.py` (cam lon 0 / lat 12 / s 5.46,
  PNG 1920x1080, board rect 500,350,1800x1013).
- Board/vintage render speed: Kaz's note is 0.15-0.3 s/frame/core; the
  8-chunk split assumes it. If chunks run long, split finer (16 chunks of
  ~1,219 frames) — chunk boundaries are arbitrary, any (start, end) works.
- The vintage `iris()` helper carries Kaz's exact code (verified by a tiny
  numpy broadcast test locally — OpenCV squeezes the singleton dim, so the
  mask broadcasts correctly); it has still never rendered a frame anywhere.
- Font rendering (Courier Prime Bold / SourceSerif4) is only proven by the
  proof stills — check the hour cards, thesis and title first.
