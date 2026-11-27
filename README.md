# Documentary render pipeline

Renders map-based documentary longs (Python + OpenCV + ffmpeg engine) on GitHub
runners, one job per part, all in parallel. Every render goes to GitHub — never
local.

## Layout

- `engine/` — the docukit render engine (`render.py`, `project.py`, `docukit/`).
  Render-only; narration and timings already exist, so no voice/speech tools.
- `projects/<name>/` — one documentary long per folder: `scenes.py`,
  `project.json`, `voice/` (wavs + word timings), `assets/` (real photos +
  `credits.json`), `data/` (prebuilt geo data, so geo prep never runs).
- `fonts/` — OFL fonts the engine reads from `DOC_CACHE/fonts/`.
- `.github/workflows/render-doc.yml` — the part-matrix workflow.

## How to render

Dispatch `render-doc.yml` (Actions tab → Run workflow) with:

- `project`: folder name under `projects/` (default `alexandria`)
- `parts`: JSON array, e.g. `[3]` to test one part, `[1,2,3,4,5,6,7,8]` for all

Each job renders its part and uploads an artifact named `part-N`.
Download with `gh run download <run-id>`.

The engine auto-versions outputs (`part3_v01.mp4`, `v02`, …) and never
overwrites — a re-render uploads the newest take.

## Projects

- `alexandria` — "The Library That Held All Human Knowledge — Then Burned"
  (11 min, 8 parts, 673.98s). First long on this pipeline.
