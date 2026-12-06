# Phase 3: steel BIM LOD 400 (S-2000 Head Office)

Live: https://s2000-hq.vercel.app/structure/ (all outputs) · https://s2000-hq.vercel.app/model/?steel (3D, buttons "เหล็ก BIM" and "สี utilization", click a member)

Single source of truth: `structure/model/members.json` (+ `connections.json`, `assemblies.json`). Every output is generated from it.
Geometry: `design/source/S2000_HQ_lite3.dae` only. STOP 1 confirmed by Surf on 1 Dec 2026 (`STOP1.md`, `stop1/`).
Rev B (1 Dec 2026, Surf): every section minimised to utilisation <= 0.90; load-bearing hollow / cold-formed t >= 3.2 mm (non-load-bearing handrails and mesh frames may be 2.3 mm);
front truss verticals one section, front diagonals one section; carports one column line with cantilever frames; common roof portal frames with knee braces. Architecture to be adjusted later.

## Rebuild
```
pip install pycollada numpy scipy matplotlib ezdxf ifcopenshell openpyxl reportlab
sh structure/tools/run_all.sh        # about 4 min (sizing search included)
sh design/viewer/bundle.sh           # only if the viewer source changed
```

## Totals
| Group | t (members + connection plates) |
|---|---|
| Bar 2F truss | 19.39 |
| Common roof | 6.94 |
| Carports | 5.17 |
| Spiral stair | 3.34 |
| Main stair | 0.78 |
| **Total** | **35.6** |

Bolts/anchors 1038 (323 kg), welds 290 m, paint 1620 m2. Rev A (STOP 1 look kept) 62.2 t, rev B 47.7 t, rev C 47.0 t, rev D 39.7 t.

## Highest utilisation
| # | Member | Section | Grid | u | Check | Combination |
|---|---|---|---|---|---|---|
| 1 | RF9 | BU:300x75x4.5x8 | 13.64/B | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 2 | KP1 | C-100x50x20x3.2 | -0.44/A | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 3 | KF1 | CEL:H-175x90x5x8:1.4:0.7:1.5 | -0.44/A | 0.88 | DG31 tee T + Vierendeel | 1.2D+W(down)+0.5Lr |
| 4 | FJ4 | BU:300x125x4.5x9 | 3/A | 0.88 | H1-1b (T) | U2 1.2D+1.6L+0.5Lr (ends) |
| 5 | EB1 | BU:150x125x4.5x6 | 5/B | 0.88 | H1-1b (C) | 1.2D+1.6Lr |

Every member <= 0.90 and every deflection within its limit. Main stair fn 12.3 Hz, spiral 18.6 Hz.

## Sections (STOP 1 proposal -> rev B)
| Group | STOP 1 | Rev B | u | defl ratio |
|---|---|---|---|---|
| AB | H-200x100x5.5x8 | BU:125x75x4.5x6 | 0.77 | 0.00 |
| AD | L-65x65x6 | RHS-100x100x4.5 | 0.12 | 0.25 |
| AE | H-150x75x5x7 | BU:175x75x4.5x6 | 0.17 | 0.00 |
| AP | RHS-100x100x4.5 | RHS-50x50x3.2 | 0.37 | 0.00 |
| B4 | H-200x200x8x12 | BU:200x100x4.5x9 | 0.87 | 0.43 |
| C12 | H-300x300x10x15 | BU:275x125x6x9 | 0.62 | 0.11 |
| C3 | H-150x150x7x10 | RHS-75x75x3.2 | 0.83 | 0.00 |
| C4 | H-150x150x7x10 | BU:125x150x4.5x8 | 0.49 | 0.11 |
| CP | RHS-150x100x4.5 | BU:225x150x4.5x6 | 0.80 | 0.63 |
| CP-R | RHS-150x100x4.5 | RHS-100x50x3.2 | 0.56 | 0.02 |
| DB | H-100x100x6x8 | RHS-125x75x3.2 | 0.21 | 0.00 |
| DG-B | H-200x200x8x12 | BU:250x100x4.5x9 | 0.57 | 0.03 |
| DG-F | H-200x200x8x12 | RHS-175x175x4.5 | 0.69 | 0.11 |
| EB | H-400x200x8x13 | BU:150x125x4.5x6 | 0.88 | 0.14 |
| EC | H-150x150x7x10 | PIPE-114.3x3.2 | 0.45 | 0.00 |
| EV | L-65x65x6 | L-40x40x4 | 0.21 | 0.00 |
| FJ | H-250x125x6x9 | BU:300x125x4.5x9 | 0.88 | 0.72 |
| G1 | H-200x100x5.5x8 | BU:650x175x4.5x6 | 0.87 | 0.35 |
| HG | RHS-100x100x4.5 | RHS-50x50x3.2 | 0.03 | 0.00 |
| IC | H-150x150x7x10 | RHS-150x50x3.2 | 0.42 | 0.03 |
| KC | RHS-150x150x4.5 | BU:300x175x4.5x8 | 0.54 | 0.93 |
| KF | RHS-200x100x3.2 | CEL:H-175x90x5x8:1.4:0.7:1.5 | 0.88 | 0.93 |
| KK | RHS-100x100x3.2 | RHS-150x50x3.2 | 0.68 | 0.93 |
| KN | RHS-100x100x3.2 | RHS-75x45x3.2 | 0.45 | 0.63 |
| KP | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.89 | 0.70 |
| MP | PIPE-114.3x4.5 | PIPE-89.1x3.2 | 0.50 | 0.36 |
| MS | RHS-300x100x9 | RHS-250x150x4.5 | 0.75 | 0.41 |
| PB | H-125x125x6.5x9 | RHS-125x75x3.2 | 0.30 | 0.00 |
| PM-B | H-300x300x10x15 | RHS-250x150x6 | 0.43 | 0.11 |
| PS-B | H-200x200x8x12 | BU:250x150x4.5x6 | 0.41 | 0.03 |
| PU | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.78 | 0.90 |
| PV | H-150x150x7x10 | RHS-200x100x3.2 | 0.17 | 0.03 |
| RB | L-65x65x6 | L-50x50x4 | 0.25 | 0.00 |
| RF-P | RHS-150x100x4.5 | RHS-150x75x3.2 | 0.84 | 0.63 |
| RF-S | RHS-150x100x4.5 | BU:300x75x4.5x8 | 0.89 | 0.95 |
| RING | H-390x300x10x16 | BU:350x250x4.5x9 | 0.76 | 0.21 |
| RJ | H-100x100x6x8 | BU:100x100x4.5x8 | 0.78 | 0.87 |
| RU | C-150x50x20x3.2 | C-150x50x20x3.2 | 0.06 | 0.02 |
| SB | RHS-100x100x3.2 | RHS-50x50x3.2 | 0.82 | 0.20 |
| SI | PL-1270x6 | PL-1270x4.5 | 0.17 | 0.08 |
| SO | PL-1470x6 | PL-1470x4.5 | 0.17 | 0.08 |
| TR | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.11 | 0.05 |
| V-F | H-300x300x10x15 | BU:250x175x4.5x6 | 0.36 | 0.11 |
| XC | RHS-100x50x3.2 | RHS-50x50x3.2 | 0.48 | 0.00 |
| XR | L-50x50x5 | L-40x40x4 | 0.32 | 0.00 |
| XW | L-50x50x5 | L-40x40x4 | 0.17 | 0.00 |

## Outputs
| Path | What |
|---|---|
| `calc/CALC_REPORT.pdf` / `.md`, `calc/results.json` | loads, combinations, models, every member, deflections, connections, reactions |
| `out/S2000_HQ_steel.ifc` + `out/IFC_CHECK.md` | IFC4 LOD 400: real profiles, plates, bolts, one IfcElementAssembly per connection, psets S2000_Steel |
| `out/S2000_HQ_steel_GA.dxf`, `out/S2000_HQ_steel_3D.dxf` | plan + elevations by layer, anchor plan; 3D centrelines + plates |
| `drawings/S2000_HQ_steel_shop_drawings.pdf` + `S-xxx.png` | 32 A3 sheets |
| `out/S2000_HQ_steel_BOM.xlsx` | by section (stock bars), assembly, part, plates, bolts, welds, paint |
| `out/CLASH_REPORT.md`, `clash.json`, `clash.png` | steel vs DAE architecture. Result: 125 hard, 18 soft (< 20 mm), 290 expected (designed embedment). |
| `../model/steel.json` | web layer for /model/ |
| `out/pv/PV_LAYOUT.png`, `out/pv/shade_map.png`, `../model/pv.json` | PV layout on the common roof + annual shading study |
| `ASSUMPTIONS.md` | every [ASSUMED] value |

## Tools (`structure/tools/`)
extract_steel -> layout -> analysis (3D frame + AISC 360 checks + sizing: greedy up/down + exhaustive search on coupled groups) -> connections -> fab -> ifc_export / ifc_check -> bom -> web_export -> clash -> dxf_export -> drawings -> calc -> docs.

## Design changes vs the DAE (all [ASSUMED])
- Back truss diagonals and mid posts inside the back wall panels; floor joists, roof joists, roof cross beams; bar roof X-bracing; annex brackets + tip posts.
- Girder G1 in the plaster band on grids 5 and 8, columns C3 at 5/F and 8/F, two end columns EC H-100x100 at the factory end (y 33.00), main stair landing post.
- Rev E6: bar roof joists 5 deg to the back (top +7.02 at the front chord, back on the back posts or hanger posts HG), purlins RU C-150, sheet as drawn below the front ring top, hidden box gutter inside the back ring (DAE gutter sole +0.12, design/tools/arch_changes.py), roof X-bracing 80 mm under the joists.
- PV: 33 panels 2278x1134 (85.2 m2, ~19.1 kWp) on the common roof south slope, 3 landscape rows x 11, y 6.30-31.48; annual direct-sun loss 0.4 % mean (worst panel 4.8 %, west end next to the factory). Common roof DL +0.15 kPa: CP RHS-200x100x6, G1 H-400x200, RF-S RHS-250x150x6. `out/pv/PV_LAYOUT.png`, `shade_map.png`; tools solar.py, pv_layout.py.
- Rev E2: the 6 round pipes on the wing roofs (DAE Component_437) are rainwater downpipes, not columns: removed from the structure; eave beams now sit on bracket CR12 at the portal post heads, posts RHS-200x100x4.5, girder G1 H-350x175; end columns at y 33.00 changed to H (EC). Viewer hides every face of the architect's steel objects (any material), the existing factory frame stays.
- Rev E: truss nodes buildable: diagonals double cut (flat on the chord flange + square to the post flange, 10 mm gap), no overlap; post flange at least as wide as the diagonal (front posts H-175x175 = diagonals); no outer node stiffeners (J10-2 / J10-3 OK). Viewer shows only the designed steel: every DAE face in the steel colours is hidden while "เหล็ก BIM" is on (default on, `?steel=0` for the architect's original).
- Rev D: standard connections only: joists along y on extended fin plates (no cross beams inside the bar), pinned ring end beams + end wall X-bracing, column cap plates, pier stool, cover-plate splices, gussets. Connection close-ups: `out/connections_closeup.png`.
- Rev C: ring beams one section on all 4 sides (top + bottom); 6 hidden columns C4 in the existing walls on the back line (grids 2, 3, 4, 9, 10, 11).
- Rev B: chords of different depth (tops fixed at +3.59 / +7.19), H stubs under shallow chords at the cross beam lines; carport one column line at x -2.00 / 29.30 with cantilever frames, knee braces and purlins; portal knees at the 4 clerestory post lines (thrust to the wing RC roofs, F4).

## Open items
- Architect to adjust: ring beam bands (chords now 200-390 deep), front posts H-200x200, carport form, portal knee braces, rafters.
- Clash fixes: bar roof slope inside the ring (group_644), wing walls up to +3.59, light fittings under the common roof.
- Spiral side plates PL6: check rolling distortion with the shop before cutting.
- Confirm wind zone / TF and seismic zone for Songkhla; foundations by others; licensed engineer review and signature.
