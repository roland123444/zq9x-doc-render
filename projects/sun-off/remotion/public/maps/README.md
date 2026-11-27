# Map clips — PENDING (do not use as final footage)

The four map clips for this film do NOT exist yet. They are rendered by
`render-maps.yml` (mapclip.py) AFTER the user gives the plain-words go-ahead
to run `prep_geo.py` (geo data download), which is still pending.

Clips needed (from maps.json at project root):

- `sun-earth-light-path.mp4` — globe, scene 3, frames 2078–2386
- `globe-open.mp4` — globe, scene 4, frames 2387–2725
- `moon-tides.mp4` — map, scene 16, frames 7230–7475
- `earth-shadow.mp4` — map, scene 38, frames 18002–18668

MapClipScene in the Remotion project references these filenames via
`staticFile('maps/<name>.mp4')`. Until the clips are rendered, any part
containing a map scene will fail to render — render map clips FIRST
(render-maps.yml, clips ["globe-open"] test first per the pipeline),
then stills, then parts.
