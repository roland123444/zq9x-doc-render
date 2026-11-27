#!/usr/bin/env python3
"""Render ONE engine map/globe scene as a silent video asset for the hybrid Remotion comp.
HYBRID PIPELINE §4 — the engine's render.py cannot render a single scene alone
(it renders whole parts with sound), so this script reuses its machinery for one scene.

  DOC_PROJECT=projects/<slug> DOC_CACHE=<cache> python engine/mapclip.py --part 1 --scene 0 --name globe-open [--crf 20]

Takes scene I from scenes.py PARTS[N] — the (start, fn) pair — renders that scene's
own span (start -> next scene's start, or the part span end), calling the scene
function directly fn(t, T): NO crossfade from the previous scene, WITH grain()
exactly like render.py. Pipes raw RGB frames to ffmpeg: libx264, yuv420p,
1920x1080, 30fps, NO audio track (map clips are silent video assets; the voice is
muxed once at the join).

Output: $DOC_PROJECT/remotion/public/maps/<name>.mp4. Prints the frame count.
Exit non-zero on any failure. Never run on this machine as a video render step
outside the GitHub map-clip workflow — this file is rendered ONLY by render-maps.yml.
"""
import os, sys, argparse, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from project import cfg, root  # noqa: E402  (needs HERE on sys.path; reads DOC_PROJECT)
os.environ["DOC_PROJECT"] = root()
sys.path.insert(0, root())
import numpy as np  # noqa: E402
from docukit import W, H, FPS, grain  # noqa: E402
import scenes as S  # noqa: E402
from render import span  # noqa: E402  (reuses render.py's part-span logic; no render runs on import)


def clip_span(part, idx):
    """(start, end) in seconds of scene idx of part, inside the part's voice time."""
    L = S.PARTS[part]
    if not (0 <= idx < len(L)):
        sys.exit(f"part {part} has {len(L)} scenes (0..{len(L) - 1}); no scene {idx}")
    st = L[idx][0]
    end = L[idx + 1][0] if idx + 1 < len(L) else span(part)[1]
    if end <= st:
        sys.exit(f"scene {idx} of part {part} has non-positive span ({st} -> {end})")
    return st, end


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, required=True)
    ap.add_argument("--scene", type=int, required=True)
    ap.add_argument("--name", required=True, help="clip name, e.g. globe-open")
    ap.add_argument("--crf", type=int, default=20)
    a = ap.parse_args()

    if a.part not in S.PARTS:
        sys.exit(f"no part {a.part} in scenes.py PARTS (have {sorted(S.PARTS)})")
    st, end = clip_span(a.part, a.scene)
    fn = S.PARTS[a.part][a.scene][1]
    T = end - st
    N = int(round(T * FPS))
    out = os.path.join(root(), "remotion", "public", "maps", f"{a.name}.mp4")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print(f"clip {a.name}: part {a.part} scene {a.scene}, {st:.2f}s -> {end:.2f}s, {N} frames -> {out}")

    p = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-an", "-c:v", "libx264", "-preset", "medium", "-crf", str(a.crf),
         "-pix_fmt", "yuv420p", "-movflags", "+faststart", out],
        stdin=subprocess.PIPE)
    for f in range(N):
        p.stdin.write(grain(fn(f / FPS, T), f).tobytes())
    p.stdin.close()
    p.wait()
    if p.returncode != 0:
        sys.exit(f"ffmpeg failed with exit code {p.returncode}")
    print(f"{out}  frames={N}")


if __name__ == "__main__":
    main()
