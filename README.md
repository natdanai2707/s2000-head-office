# S-2000 Head Office

3D model, walk mode and steel BIM for the new S-2000 Steel Fabricated head office (Studio US Architects, PRELIM 3).

| Phase | Output | Status |
|---|---|---|
| 1 | Architectural model + viewer `/model/` | done |
| 2 | Walk mode `/` + 360° + lightmap | walk live, lightmap/360 next |
| 3 | Steel BIM LOD 400 `/structure/` (calc, shop drawings, BOM, IFC/DXF, clash, web layer) | done, rev E2 (40.4 t, max u 0.89, buildable truss nodes, viewer shows designed steel only) |
| 4 | Real steel in walk mode + BOQ | next |

Start every new chat with `design/DESIGN_STATE.md`. Geometry has one source: the SketchUp DAE `design/source/S2000_HQ_lite3.dae` -> `design/tools/import_dae.py` -> `model/`. Steel: `structure/README.md` (`sh structure/tools/run_all.sh`).

Live: https://s2000-hq.vercel.app/ (walk) · https://s2000-hq.vercel.app/model/ (model, `?steel` for the steel layer) · https://s2000-hq.vercel.app/structure/ (steel outputs)
