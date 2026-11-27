"""Sun Off — make the sepia world-map PNG for the board engine.

Runs ON GITHUB as a workflow step (render-kaz.yml prep); NEVER run locally
(the map PNG is generated on the runner). Renders the doc-engine basemap
(vendored at <repo>/engine/docukit) with a fixed full-world camera, applies
a sepia grade, and writes world_map_sepia.png next to this file, where
board_engine.py expects IMG["map"].

Camera + placement constants MUST match board_engine.py exactly (same cam,
same PNG size, same board rect); both files carry the same numbers and this
script prints them so a mismatch is visible in the workflow log.

Usage (from the project dir, with DOC_PROJECT set by the workflow):
    python make_map.py            # render world_map_sepia.png
    python make_map.py --dry-run  # check paths/constants only, render nothing
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ENGINE_DIR = os.path.join(REPO, "engine")
OUT = os.path.join(HERE, "world_map_sepia.png")

# MUST match board_engine.py: cam (lon 0, lat 12, s 5.46) shows the whole
# world in 1920x1080 (360 deg * cos(12.5) * 5.46 = 1920 px wide).
MAP_CLON, MAP_CLAT, MAP_S = 0, 12, 5.46
MAP_COS_DEG = 12.5  # doc-engine relief.json cos_lat
MAP_W, MAP_H = 1920, 1080

_SEPIA = [[0.393, 0.769, 0.189],
          [0.349, 0.686, 0.168],
          [0.272, 0.534, 0.131]]

def city_px(lon, lat):
    """PNG pixel of a lon/lat under the fixed cam (same math as the doc engine
    Cam.p and board_engine.map_xy, minus the board offset)."""
    import math
    cos = math.cos(math.radians(MAP_COS_DEG))
    return ((lon - MAP_CLON) * cos * MAP_S + MAP_W / 2,
            (MAP_CLAT - lat) * MAP_S + MAP_H / 2)

def main(dry_run=False):
    print(f"project dir : {HERE}")
    print(f"engine dir  : {ENGINE_DIR}")
    print(f"output      : {OUT}")
    print(f"camera      : lon={MAP_CLON} lat={MAP_CLAT} s={MAP_S} cos_lat={MAP_COS_DEG}")
    for name, (lon, lat) in {"LONDON": (-0.13, 51.5), "NEW YORK": (-74.0, 40.7),
                             "TOKYO": (139.7, 35.7), "SYDNEY": (151.2, -33.9)}.items():
        px, py = city_px(lon, lat)
        print(f"  {name:9s} lon={lon:7.2f} lat={lat:6.2f} -> png ({px:.1f}, {py:.1f})")
    data = os.path.join(HERE, "data")
    for need in (os.path.join(data, "countries.pkl"), os.path.join(data, "relief.npy"),
                 os.path.join(data, "relief.json"), os.path.join(HERE, "project.json")):
        print(f"  {'OK ' if os.path.exists(need) else 'MISSING'} {need}")
        if not os.path.exists(need):
            raise SystemExit(f"missing input: {need}")
    if dry_run:
        print("dry run: not rendering")
        return
    os.environ["DOC_PROJECT"] = HERE
    sys.path.insert(0, ENGINE_DIR)
    import numpy as np, cv2
    from docukit.engine import basemap, Cam
    cam = Cam(MAP_CLON, MAP_CLAT, MAP_S)
    fr = basemap(cam, fills=None, dim=1.0, borders=True)  # RGB, 1920x1080
    a = fr.astype(np.float32)
    a = np.clip(a @ np.array(_SEPIA, np.float32).T, 0, 255).astype(np.uint8)
    ok = cv2.imwrite(OUT, cv2.cvtColor(a, cv2.COLOR_RGB2BGR))
    if not ok:
        raise SystemExit(f"failed to write {OUT}")
    im = cv2.imread(OUT)
    print(f"wrote {OUT} shape={im.shape} mean_bgr={im.mean(axis=(0, 1)).round(1).tolist()}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    main(dry_run=args.dry_run)
