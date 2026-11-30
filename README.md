# S-2000 Head Office

3D model, walk mode and steel BIM for the new S-2000 Steel Fabricated head office (Studio US Architects, PRELIM 3).

| Phase | Output | Status |
|---|---|---|
| 1 | Architectural model + viewer `/model/` | done |
| 2 | Walk mode `/` + 360° + lightmap | walk live, lightmap/360 next |
| 3 | Steel BIM LOD 400 `/structure/` (calc, shop drawings, BOM, IFC/DXF) | after layout confirmation |
| 4 | Real steel in walk mode + BOQ | last |

Start every new chat with `design/DESIGN_STATE.md`. Geometry has one source: `design/params.yaml` -> `design/tools/build_model.py` -> `model/`.

Live: https://s2000-hq.vercel.app/ (walk) · https://s2000-hq.vercel.app/model/ (model)
