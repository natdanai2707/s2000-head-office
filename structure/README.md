# Phase 3: steel BIM LOD 400 (S-2000 Head Office)

Live: https://s2000-hq.vercel.app/structure/ (all outputs) · https://s2000-hq.vercel.app/model/?steel (3D, button "เหล็ก BIM", "สี utilization")

Single source of truth: `structure/model/members.json` (+ `connections.json`, `assemblies.json`). Everything below is generated from it; nothing is drawn by hand.
Geometry source: `design/source/S2000_HQ_lite3.dae` only (to_local of `design/tools/import_dae.py`). STOP 1 confirmed by Surf on 1 Dec 2026 (`STOP1.md`, `stop1/`).

## Rebuild
```
pip install pycollada numpy scipy matplotlib ezdxf ifcopenshell openpyxl reportlab
sh structure/tools/run_all.sh        # about 80 s
sh design/viewer/bundle.sh           # only if the viewer source changed
```

## Totals
| Group | t (members + connection plates) |
|---|---|
| Bar 2F truss | 36.89 |
| Common roof | 10.52 |
| Carports | 8.24 |
| Spiral stair | 5.49 |
| Main stair | 1.05 |
| **Total** | **62.2** |

Bolts/anchors 1084 (397 kg), welds 370 m, paint 1752 m2.

## Highest utilisation
| # | Member | Section | Grid | u | Check | Combination |
|---|---|---|---|---|---|---|
| 1 | XB2 | H-400x200x8x13 | 3/A | 0.78 | H1-1b (T) | U2 1.2D+1.6L+0.5Lr (ends) |
| 2 | BC2-1 | H-390x300x10x16 | 1/B | 0.77 | H1-1a (C) | U2 1.2D+1.6L+0.5Lr (all) |
| 3 | AB5 | H-300x150x6.5x9 | 10/B | 0.75 | H1-1b (T) | U2 1.2D+1.6L+0.5Lr (all) |
| 4 | C1-2 | H-300x300x10x15 | 8/B | 0.74 | H1-1a (C) | U2 1.2D+1.6L+0.5Lr (all) |
| 5 | KB1 | RHS-200x100x3.2 | -1.40/A | 0.69 | H1-1b (C) | 1.2D+1.6L+0.5Lr |

Every member <= 0.90 and every deflection within its limit (calc report section 5). Floor fn 7.1 Hz, main stair 18.0 Hz, spiral 29.3 Hz.

## Outputs
| Path | What |
|---|---|
| `calc/CALC_REPORT.pdf` / `.md`, `calc/results.json` | loads, combinations, models, every member utilisation, deflections, connections, reactions |
| `out/S2000_HQ_steel.ifc` + `out/IFC_CHECK.md` | IFC4: IfcBeam/IfcColumn/IfcMember with real profiles, IfcPlate, IfcMechanicalFastener, IfcElementAssembly per connection, psets S2000_Steel (mark, part, assembly, cut length, weight, utilisation). 0 schema errors, all geometry builds |
| `out/S2000_HQ_steel_GA.dxf`, `out/S2000_HQ_steel_3D.dxf` | plan + elevations with layers per member type, anchor plan; 3D centrelines + plates |
| `drawings/S2000_HQ_steel_shop_drawings.pdf` + `S-xxx.png` | 23 A3 sheets: GA plan, framing plans, anchor plan + reactions, elevations, truss assemblies TF1/TF2/TB1/TB2, typical assemblies, single-part drawings, 24 connection details, spiral stair, main stair, material list |
| `out/S2000_HQ_steel_BOM.xlsx` | by section (stock bars), by assembly, parts, plates, bolts, welds, paint. No BBS: RC is by others |
| `out/CLASH_REPORT.md`, `clash.json`, `clash.png` | steel vs DAE architecture. Result: 222 hard, 102 soft (< 20 mm), 158 expected (designed embedment). |
| `../model/steel.json` | web layer for /model/ |
| `ASSUMPTIONS.md` | every [ASSUMED] value |

## Tools (`structure/tools/`)
extract_steel (DAE) -> layout (members) -> analysis (3D frame + AISC 360 checks + sizing) -> connections -> fab (cut lengths, splices, marks) -> ifc_export / ifc_check -> bom -> web_export -> clash -> dxf_export -> drawings -> calc. `frame.py` = stiffness solver + AISC checks, `sections.py` = TIS/JIS section library.

## Design changes vs the DAE (all [ASSUMED], confirmed at STOP 1 unless noted)
- Back truss diagonals and mid posts inside the 300 mm back wall panels; floor joists, roof joists, roof cross beams; roof X-bracing modules 1-3 / 10-12.
- Girder G1 H-250x125 inside the plaster band on grids 5 and 8, columns C3 at 5/F and 8/F, two PIPE-165 columns at the factory end (y 33.00).
- Added after STOP 1 by the analysis: annex tip posts AP RHS-100x100 (the 2 m brackets twist the back truss without them), main stair landing post MP PIPE-114 (9 m spine deflects L/155 alone).
- Visible size changes vs the DAE: common roof rafters 100x150 -> RHS-250x150x6 (7.7 m span), back diagonals 200 -> H-250x250 (hidden in walls). Front truss keeps the DAE look (chords 300x400 envelope -> H-390x300, posts 300/200, diagonals 200).
- Cross beam end plates are flush (the 2F deck sits on the chord top), with PL20 face plates across the chord flange tips.

## Open items (next)
- Clash fixes with the architect: bar roof slope inside the ring (group_644) vs roof framing, wing walls up to +3.59 into the bottom chord, light fittings under the common roof.
- Confirm wind zone / TF and seismic zone for Songkhla (DPT 1311-50, Ministerial Regulation 2564), soil data for the foundations (by others).
- Licensed engineer review and signature before fabrication.
