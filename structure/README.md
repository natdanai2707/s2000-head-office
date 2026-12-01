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
| Bar 2F truss | 29.16 |
| Common roof | 8.32 |
| Carports | 5.42 |
| Spiral stair | 4.03 |
| Main stair | 0.78 |
| **Total** | **47.7** |

Bolts/anchors 1136 (392 kg), welds 338 m, paint 1578 m2. Rev A (STOP 1 look kept) was 62.2 t.

## Highest utilisation
| # | Member | Section | Grid | u | Check | Combination |
|---|---|---|---|---|---|---|
| 1 | XB2 | H-400x200x8x13 | 3/A | 0.90 | H1-1b (T) | U2 1.2D+1.6L+0.5Lr (ends) |
| 2 | KP1 | C-100x50x20x3.2 | -0.44/A | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 3 | G1-1 | H-300x150x6.5x9 | 5/B | 0.88 | H1-1b (C) | 1.2D+1.6Lr+L |
| 4 | PM5 | H-200x200x8x12 | 12/A | 0.85 | H1-1b (C) | U2 1.2D+1.6L+0.5Lr (all) |
| 5 | BC2-1 | H-390x300x10x16 | 1/B | 0.85 | H1-1a (C) | U2 1.2D+1.6L+0.5Lr (all) |

Every member <= 0.90 and every deflection within its limit. Main stair fn 12.3 Hz, spiral 21.4 Hz.

## Sections (STOP 1 proposal -> rev B)
| Group | STOP 1 | Rev B | u | defl ratio |
|---|---|---|---|---|
| AB | H-200x100x5.5x8 | H-350x175x7x11 | 0.62 | 1.00 |
| AE | H-150x75x5x7 | H-150x75x5x7 | 0.76 | 0.00 |
| AP | RHS-100x100x4.5 | RHS-100x100x4.5 | 0.66 | 1.00 |
| B4 | H-200x200x8x12 | H-150x150x7x10 | 0.70 | 0.55 |
| BC1 | H-390x300x10x16 | H-200x200x8x12 | 0.60 | 0.09 |
| BC2 | H-390x300x10x16 | H-390x300x10x16 | 0.85 | 0.40 |
| C12 | H-300x300x10x15 | H-300x300x10x15 | 0.84 | 0.12 |
| C3 | H-150x150x7x10 | H-150x150x7x10 | 0.02 | 0.00 |
| CP | RHS-150x100x4.5 | RHS-200x100x3.2 | 0.68 | 0.66 |
| CP-R | RHS-150x100x4.5 | RHS-100x100x3.2 | 0.36 | 0.02 |
| DG-B | H-200x200x8x12 | H-250x250x9x14 | 0.72 | 0.40 |
| DG-F | H-200x200x8x12 | H-200x200x8x12 | 0.74 | 0.09 |
| EB | H-400x200x8x13 | H-200x100x5.5x8 | 0.72 | 0.07 |
| FJ | H-200x100x5.5x8 | H-300x150x6.5x9 | 0.68 | 0.60 |
| G1 | H-200x100x5.5x8 | H-300x150x6.5x9 | 0.88 | 0.82 |
| KC | RHS-150x150x4.5 | H-300x150x6.5x9 | 0.57 | 0.99 |
| KF | RHS-200x100x3.2 | H-200x100x5.5x8 | 0.77 | 0.99 |
| KK | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.50 | 0.99 |
| KN | RHS-100x100x3.2 | RHS-75x75x3.2 | 0.26 | 0.66 |
| KP | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.89 | 0.70 |
| MP | PIPE-114.3x4.5 | PIPE-89.1x3.2 | 0.50 | 0.36 |
| MS | RHS-300x100x9 | RHS-250x150x4.5 | 0.75 | 0.41 |
| PM-B | H-300x300x10x15 | H-250x250x9x14 | 0.62 | 0.12 |
| PS-B | H-200x200x8x12 | H-150x150x7x10 | 0.40 | 0.40 |
| PU | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.70 | 0.80 |
| RB | L-65x65x6 | L-40x40x4 | 0.48 | 0.00 |
| RC | PIPE-165.2x5 | PIPE-165.2x4.5 | 0.41 | 0.61 |
| RF-P | RHS-150x100x4.5 | RHS-150x100x3.2 | 0.57 | 0.66 |
| RF-S | RHS-150x100x4.5 | RHS-250x150x4.5 | 0.64 | 0.90 |
| RJ | H-150x75x5x7 | H-150x75x5x7 | 0.47 | 0.83 |
| SB | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.18 | 0.05 |
| SI | PL-1270x6 | PL-1270x6 | 0.13 | 0.06 |
| SO | PL-1470x6 | PL-1470x6 | 0.13 | 0.06 |
| TC1 | H-390x300x10x16 | H-200x200x8x12 | 0.56 | 0.09 |
| TC2 | H-390x300x10x16 | H-250x250x9x14 | 0.83 | 0.40 |
| TR | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.11 | 0.05 |
| V-F | H-300x300x10x15 | H-200x200x8x12 | 0.85 | 0.12 |
| XB | H-400x200x8x13 | H-400x200x8x13 | 0.90 | 0.51 |
| XB-end | H-200x100x5.5x8 | H-350x175x7x11 | 0.72 | 0.00 |
| XR | L-50x50x5 | L-40x40x4 | 0.32 | 0.00 |
| XT | H-300x150x6.5x9 | H-350x175x7x11 | 0.53 | 0.00 |
| XT-end | H-150x75x5x7 | H-300x150x6.5x9 | 0.70 | 0.00 |
| XW | L-50x50x5 | L-40x40x4 | 0.17 | 0.00 |

## Outputs
| Path | What |
|---|---|
| `calc/CALC_REPORT.pdf` / `.md`, `calc/results.json` | loads, combinations, models, every member, deflections, connections, reactions |
| `out/S2000_HQ_steel.ifc` + `out/IFC_CHECK.md` | IFC4 LOD 400: real profiles, plates, bolts, one IfcElementAssembly per connection, psets S2000_Steel |
| `out/S2000_HQ_steel_GA.dxf`, `out/S2000_HQ_steel_3D.dxf` | plan + elevations by layer, anchor plan; 3D centrelines + plates |
| `drawings/S2000_HQ_steel_shop_drawings.pdf` + `S-xxx.png` | 24 A3 sheets |
| `out/S2000_HQ_steel_BOM.xlsx` | by section (stock bars), assembly, part, plates, bolts, welds, paint |
| `out/CLASH_REPORT.md`, `clash.json`, `clash.png` | steel vs DAE architecture. Result: 195 hard, 86 soft (< 20 mm), 107 expected (designed embedment). |
| `../model/steel.json` | web layer for /model/ |
| `ASSUMPTIONS.md` | every [ASSUMED] value |

## Tools (`structure/tools/`)
extract_steel -> layout -> analysis (3D frame + AISC 360 checks + sizing: greedy up/down + exhaustive search on coupled groups) -> connections -> fab -> ifc_export / ifc_check -> bom -> web_export -> clash -> dxf_export -> drawings -> calc -> docs.

## Design changes vs the DAE (all [ASSUMED])
- Back truss diagonals and mid posts inside the back wall panels; floor joists, roof joists, roof cross beams; bar roof X-bracing; annex brackets + tip posts.
- Girder G1 in the plaster band on grids 5 and 8, columns C3 at 5/F and 8/F, two round columns at the factory end (y 33.00), main stair landing post.
- Rev B: chords of different depth (tops fixed at +3.59 / +7.19), H stubs under shallow chords at the cross beam lines; carport one column line at x -2.00 / 29.30 with cantilever frames, knee braces and purlins; portal knees at the 4 clerestory post lines (thrust to the wing RC roofs, F4).

## Open items
- Architect to adjust: ring beam bands (chords now 200-390 deep), front posts H-200x200, carport form, portal knee braces, rafters.
- Clash fixes: bar roof slope inside the ring (group_644), wing walls up to +3.59, light fittings under the common roof.
- Spiral side plates PL6: check rolling distortion with the shop before cutting.
- Confirm wind zone / TF and seismic zone for Songkhla; foundations by others; licensed engineer review and signature.
