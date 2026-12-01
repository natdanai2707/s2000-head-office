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
| Bar 2F truss | 22.01 |
| Common roof | 8.01 |
| Carports | 5.42 |
| Spiral stair | 4.03 |
| Main stair | 0.78 |
| **Total** | **40.3** |

Bolts/anchors 1054 (332 kg), welds 277 m, paint 1464 m2. Rev A (STOP 1 look kept) 62.2 t, rev B 47.7 t, rev C 47.0 t, rev D 39.7 t.

## Highest utilisation
| # | Member | Section | Grid | u | Check | Combination |
|---|---|---|---|---|---|---|
| 1 | KP1 | C-100x50x20x3.2 | -0.44/A | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 2 | G1-1 | H-300x150x6.5x9 | 5/B | 0.88 | H1-1b (C) | 1.2D+1.6Lr+L |
| 3 | RB6 | L-40x40x4 | 10/B | 0.86 | D3 tension (U 0.6) | U4 1.2D+W+L+0.5Lr (+y) |
| 4 | EV3 | L-40x40x4 | 12/A | 0.80 | D3 tension (U 0.6) | U4 1.2D+W+L+0.5Lr (+y) |
| 5 | BC2-1 | H-294x200x8x12 | 1/B | 0.77 | H1-1b (C) | U2 1.2D+1.6L+0.5Lr (all) |

Every member <= 0.90 and every deflection within its limit. Main stair fn 12.3 Hz, spiral 21.4 Hz.

## Sections (STOP 1 proposal -> rev B)
| Group | STOP 1 | Rev B | u | defl ratio |
|---|---|---|---|---|
| AB | H-150x75x5x7 | H-150x75x5x7 | 0.55 | 0.00 |
| AD | L-40x40x4 | L-40x40x4 | 0.66 | 0.92 |
| AE | H-150x75x5x7 | H-150x75x5x7 | 0.17 | 0.00 |
| AP | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.03 | 0.00 |
| B4 | H-150x150x7x10 | H-150x150x7x10 | 0.70 | 0.55 |
| C12 | H-150x150x7x10 | H-150x150x7x10 | 0.39 | 0.17 |
| C3 | H-150x150x7x10 | H-150x150x7x10 | 0.02 | 0.00 |
| C4 | H-125x125x6.5x9 | H-125x125x6.5x9 | 0.69 | 0.17 |
| CP | RHS-200x100x3.2 | RHS-200x100x3.2 | 0.68 | 0.66 |
| CP-R | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.36 | 0.02 |
| DG-B | H-125x125x6.5x9 | H-125x125x6.5x9 | 0.42 | 0.04 |
| DG-F | H-175x175x7.5x11 | H-175x175x7.5x11 | 0.73 | 0.11 |
| EB | H-200x100x5.5x8 | H-200x100x5.5x8 | 0.72 | 0.07 |
| EV | L-40x40x4 | L-40x40x4 | 0.80 | 0.00 |
| FJ | H-244x175x7x11 | H-244x175x7x11 | 0.69 | 0.70 |
| G1 | H-300x150x6.5x9 | H-300x150x6.5x9 | 0.88 | 0.82 |
| KC | H-300x150x6.5x9 | H-300x150x6.5x9 | 0.57 | 0.99 |
| KF | H-200x100x5.5x8 | H-200x100x5.5x8 | 0.77 | 0.99 |
| KK | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.50 | 0.99 |
| KN | RHS-75x75x3.2 | RHS-75x75x3.2 | 0.26 | 0.66 |
| KP | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.89 | 0.70 |
| MP | PIPE-89.1x3.2 | PIPE-89.1x3.2 | 0.50 | 0.36 |
| MS | RHS-250x150x4.5 | RHS-250x150x4.5 | 0.75 | 0.41 |
| PM-B | H-150x150x7x10 | H-150x150x7x10 | 0.40 | 0.17 |
| PS-B | H-125x125x6.5x9 | H-125x125x6.5x9 | 0.52 | 0.04 |
| PU | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.70 | 0.80 |
| RB | L-40x40x4 | L-40x40x4 | 0.86 | 0.00 |
| RC | PIPE-165.2x4.5 | PIPE-165.2x4.5 | 0.41 | 0.61 |
| RF-P | RHS-150x100x3.2 | RHS-150x100x3.2 | 0.57 | 0.66 |
| RF-S | RHS-250x150x4.5 | RHS-250x150x4.5 | 0.64 | 0.90 |
| RING | H-294x200x8x12 | H-294x200x8x12 | 0.77 | 0.30 |
| RJ | H-100x100x6x8 | H-100x100x6x8 | 0.64 | 0.85 |
| SB | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.18 | 0.05 |
| SI | PL-1270x6 | PL-1270x6 | 0.13 | 0.06 |
| SO | PL-1470x6 | PL-1470x6 | 0.13 | 0.06 |
| TR | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.11 | 0.05 |
| V-F | H-125x125x6.5x9 | H-175x175x7.5x11 | 0.31 | 0.17 |
| XR | L-40x40x4 | L-40x40x4 | 0.32 | 0.00 |
| XW | L-40x40x4 | L-40x40x4 | 0.17 | 0.00 |

## Outputs
| Path | What |
|---|---|
| `calc/CALC_REPORT.pdf` / `.md`, `calc/results.json` | loads, combinations, models, every member, deflections, connections, reactions |
| `out/S2000_HQ_steel.ifc` + `out/IFC_CHECK.md` | IFC4 LOD 400: real profiles, plates, bolts, one IfcElementAssembly per connection, psets S2000_Steel |
| `out/S2000_HQ_steel_GA.dxf`, `out/S2000_HQ_steel_3D.dxf` | plan + elevations by layer, anchor plan; 3D centrelines + plates |
| `drawings/S2000_HQ_steel_shop_drawings.pdf` + `S-xxx.png` | 25 A3 sheets |
| `out/S2000_HQ_steel_BOM.xlsx` | by section (stock bars), assembly, part, plates, bolts, welds, paint |
| `out/CLASH_REPORT.md`, `clash.json`, `clash.png` | steel vs DAE architecture. Result: 337 hard, 15 soft (< 20 mm), 149 expected (designed embedment). |
| `../model/steel.json` | web layer for /model/ |
| `ASSUMPTIONS.md` | every [ASSUMED] value |

## Tools (`structure/tools/`)
extract_steel -> layout -> analysis (3D frame + AISC 360 checks + sizing: greedy up/down + exhaustive search on coupled groups) -> connections -> fab -> ifc_export / ifc_check -> bom -> web_export -> clash -> dxf_export -> drawings -> calc -> docs.

## Design changes vs the DAE (all [ASSUMED])
- Back truss diagonals and mid posts inside the back wall panels; floor joists, roof joists, roof cross beams; bar roof X-bracing; annex brackets + tip posts.
- Girder G1 in the plaster band on grids 5 and 8, columns C3 at 5/F and 8/F, two round columns at the factory end (y 33.00), main stair landing post.
- Rev E: truss nodes buildable: diagonals double cut (flat on the chord flange + square to the post flange, 10 mm gap), no overlap; post flange at least as wide as the diagonal (front posts H-175x175 = diagonals); no outer node stiffeners (J10-2 / J10-3 OK). Viewer shows only the designed steel: every DAE face in the steel colours is hidden while "เหล็ก BIM" is on (default on, `?steel=0` for the architect's original).
- Rev D: standard connections only: joists along y on extended fin plates (no cross beams inside the bar), pinned ring end beams + end wall X-bracing, column cap plates, pier stool, cover-plate splices, gussets. Connection close-ups: `out/connections_closeup.png`.
- Rev C: ring beams one section on all 4 sides (top + bottom); 6 hidden columns C4 in the existing walls on the back line (grids 2, 3, 4, 9, 10, 11).
- Rev B: chords of different depth (tops fixed at +3.59 / +7.19), H stubs under shallow chords at the cross beam lines; carport one column line at x -2.00 / 29.30 with cantilever frames, knee braces and purlins; portal knees at the 4 clerestory post lines (thrust to the wing RC roofs, F4).

## Open items
- Architect to adjust: ring beam bands (chords now 200-390 deep), front posts H-200x200, carport form, portal knee braces, rafters.
- Clash fixes: bar roof slope inside the ring (group_644), wing walls up to +3.59, light fittings under the common roof.
- Spiral side plates PL6: check rolling distortion with the shop before cutting.
- Confirm wind zone / TF and seismic zone for Songkhla; foundations by others; licensed engineer review and signature.
