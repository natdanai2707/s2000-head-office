# S-2000 Head Office

3D model, walk mode and steel BIM for the new S-2000 Steel Fabricated head office (Studio US Architects, PRELIM 3).

| Phase | Output | Status |
|---|---|---|
| 1 | Architectural model + viewer `/model/` | done |
| 2 | Walk mode `/` + 360° + lightmap | walk live, lightmap/360 next |
| 3 | Steel BIM LOD 400 `/structure/` (calc, shop drawings, BOM, IFC/DXF, clash, web layer) | done, rev E6 (42.9 t, max u 0.89, bar roof joists 5 deg + hidden gutter, PV 33 panels) |
| 4 | BOQ `/boq/` (Excel in the S-2000 quotation format, 6 sections, 15.66 MB incl. VAT, solar separate) · real steel in walk mode | BOQ done (preliminary ±15-20 %), walk-mode steel done; rev F door-head truss clears the 3 core doors; walk mode: faster, all 26 rooms enterable, see-through expanded mesh, furniture layer; rev G: windows to the road, open Procurement/Engineering, water tanks in the open, no stair handrails; rev H: chain-link fence + gate round the tank yard, factory machinery (49 units from the machine-layout DWG, layer เครื่องจักร, labels), factory grid-B columns at every grid, /model/ floor-plan buttons (office 1F/2F, factory) |

Start every new chat with `design/DESIGN_STATE.md`. Geometry has one source: the SketchUp DAE `design/source/S2000_HQ_lite3.dae` -> `design/tools/import_dae.py` -> `model/`. Steel: `structure/README.md` (`sh structure/tools/run_all.sh`).

Feng shui round 2 (options A/B/C, waiting for a choice): `design/fengshui/`, walk mode `?fs=C`.

Live: https://s2000-hq.vercel.app/ (walk) · https://s2000-hq.vercel.app/model/ (model, `?steel` for the steel layer) · https://s2000-hq.vercel.app/structure/ (steel outputs)
