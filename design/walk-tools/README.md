# Walk mode (Phase 2, first cut, 30 Nov 2026)

Live: https://s2000-hq.vercel.app/ (walk) and /model/ (viewer).

## Pipeline (single source)
`design/params.yaml` -> `design/tools/build_model.py` -> `model/geo.json + geo.bin + objects.json` -> `walk.js` reads the same files. Nothing is edited in walk mode.

- Source: `design/viewer/walk.src.js` + `walk.html`, bundled by `design/viewer/bundle.sh` into `/walk.js` + `/index.html` with a new cache-bust version every build.
- Collision is built at load time from chunk types, never from a hand list:
  - walkable: slab, stair, site, parking (floor = highest surface under the feet, step-up ≤ 0.40 m)
  - blockers: wall, glass, window, guard, structure_rc, steel_placeholder, furniture, sanitary, fence, factory, tree (rays at +0.45 / +1.0 / +1.7)
  - doors are not blockers: the wall builder already cut the opening to the door height, so the wall above the door still blocks.
- Rendering: NeutralToneMapping exposure 1.15, AmbientLight 1.0 + hemisphere + sun from the factory side, three-mesh-bvh for raycasts.
- Controls: desktop click + mouse look, WASD, Shift run; mobile left-half joystick, right-half drag look. Spawn spots in `SPOTS`.

## Tests
- `python3 design/walk-tools/bot_test.py` -> `BOT_REPORT.md`: every door both ways, main stair up and down, spiral from the foot (west side) through the front to the 2F landing, 5 guard pushes (void edge, stair landing, spiral landing, spiral outer, stair top). 27/27 pass.
- `python3 design/walk-tools/wshots.py OUT start,entrance,common,f2,ceo,factory` for screenshots.

## Not done yet (next chat)
- Lightmap bake (Blender Cycles) and the 10 x 360° panoramas from Prompt 2.
- Screenshots matched to the architect perspectives.
