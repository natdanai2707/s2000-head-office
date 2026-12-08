# Option C structure: steel BIM LOD 400 + RC foundations (8 Dec 2026)

Live: https://s2000-hq.vercel.app/structure/c/ · 3D: https://s2000-hq.vercel.app/model_c/?steel (button "เหล็ก BIM": steel + RC foundations)

Built for the latest option C architecture (`model_c/`, `design/tools/option_c.py`). Layout self-approved per `STOP1_C.md` (Surf asked for the full run without stops).
Preliminary: every value tagged [ASSUMED] in `ASSUMPTIONS.md` must be confirmed; a licensed civil engineer (สามัญวิศวกร) checks and signs before construction.

## Result
- Steel 42.2 t (members 40.0 t + plates 2.2 t), 1086 bolts / anchors, welds 224 m, paint 1389 m2. Base design (rev E6) 40.4 t.
- Max utilisation 0.89 (target <= 0.90). Every deflection inside its limit (worst ratio 0.99).
- RC: 25 pile caps (6 types), 60 piles I-0.26 x 16 m (960 m), 2 blade piers, 23 pedestals, 9 ground beams, 6 pads.
  Concrete 35.14 m3 + lean 2.9 m3, formwork 161.8 m2, rebar 2760 kg. Max pile load 0.81 x safe load.
- Clash: Result: 199 hard, 32 soft (< 20 mm), 551 expected (designed embedment).

## Steel by group (t)
| Group | t |
|---|---|
| Bar 2F truss | 27.27 |
| Common roof | 9.02 |
| Carports | 4.15 |
| Spiral stair | 1.34 |
| Main stair | 0.39 |
| **Total** | **42.2** |

## What C changed in the structure
- Bar truss regridded to 13 posts on P12 (12 bays of 2.567 m), lambda diagonals in the double bays. Front ring and back ring H-250x250 (was H-390x300 on the base grid).
- RC blade piers moved onto truss nodes: grids 3 and 11 (x 3.383 / 23.917). Front cantilevers 5.13 m, span 20.53 m.
- Back plane open over the hall (x 9.9..17.4): back chord spans between C1 posts (9.85 / 17.45). C4 hidden columns on nodes 2, 3, 4, 10, 11, 12.
- U main stair: C-150 stringers, landing beams H-150x75, posts RHS-100. Spiral: centre column PIPE-216.3x6, helical band PL-1250, 20 tread carriers RHS-100x50, landing beams to the south end frame (door post DP H-125, X brace beside the door).
- Carports trimmed: south frames from y 7.55 (new frame), north purlins from y 5.90.
- Annex cut at x 20.275: brackets at 17.45, 18.783, 20.175.
- 2F office live load 3.0 kPa, meeting room 4.0 kPa [ASSUMED].
- Spiral fn 33.2 Hz, spiral column Nu 22.5 kN, U stair post Pu 30.2 kN.

## Highest utilisation
| Member | Section | Grid | u | Check |
|---|---|---|---|---|
| KP1 | C-100x50x20x3.2 | -0.44/7.25 | 0.89 | H1-1b (C) |
| BC2-1 | H-250x250x9x14 | -1.90/B | 0.89 | H1-1b (C) |
| ML1 | H-150x75x5x7 | 11.13/6.30 | 0.83 | H1-1b (C) |
| EB1 | H-200x100x5.5x8 | 9.59/B | 0.78 | H1-1b (C) |
| B4-1 | H-150x150x7x10 | 9.85/23.50 | 0.78 | H1-1b (C) |
| PU1 | C-100x50x20x3.2 | 9.84/6.20 | 0.78 | H1-1b (C) |

## Governing deflections
| Check | mm | limit mm | ratio |
|---|---|---|---|
| carport cantilever tip (L 4.48) S D+Lr | 49.2 | 49.8 | 0.99 |
| purlin PU total (L 4.80) | 24.1 | 26.7 | 0.90 |
| purlin PU total (L 4.80) | 24.1 | 26.7 | 0.90 |
| purlin PU total (L 4.80) | 24.1 | 26.7 | 0.90 |
| purlin PU total (L 4.80) | 24.1 | 26.7 | 0.90 |
| purlin PU total (L 4.80) | 24.1 | 26.7 | 0.90 |

## Pile caps
Design: ACI 318-19 strength design (EIT 1008 practice), loads from analysis results (service S*, factored U*). fc' 240 ksc, SD40 (DB12-DB25, TIS 24), SR24 (RB6/RB9, TIS 20). Piles precast prestressed I-0.26x0.26 (driven), safe 245 kN, uplift 50 kN [ASSUMED]. Cap top -0.3.

| Cap | Type | Support | Piles | L x B x h (m) | max pile kN (service) | u |
|---|---|---|---|---|---|---|
| F1 | PC1 | P3/A | 3x2 | 2.2 x 2.41 x 0.8 | 196 | 0.80 |
| F2 | PC1 | P11/A | 3x2 | 2.2 x 2.41 x 0.8 | 198 | 0.81 |
| F3 | PC3 | C1 9.85/B | 1x2 | 1.1 x 1.4 x 0.5 | 126 | 0.51 |
| F4 | PC5 | C1 17.45/B | 1x2 | 0.75 x 1.4 x 0.5 | 139 | 0.57 |
| F5 | PC5 | C4 2/B | 1x2 | 0.75 x 1.4 x 0.5 | 77 | 0.31 |
| F6 | PC5 | C4 3/B | 1x2 | 0.75 x 1.4 x 0.5 | 56 | 0.23 |
| F7 | PC5 | C4 4/B | 1x2 | 0.75 x 1.4 x 0.5 | 41 | 0.17 |
| F8 | PC5 | C4 10/B | 1x2 | 0.75 x 1.4 x 0.5 | 57 | 0.23 |
| F9 | PC5 | C4 11/B | 1x2 | 0.75 x 1.4 x 0.5 | 56 | 0.23 |
| F10 | PC5 | C4 12/B | 1x2 | 0.75 x 1.4 x 0.5 | 88 | 0.36 |
| F11 | PC4 | KC -2.00/11.80 | 2x1 | 1.4 x 0.9 x 0.5 | 68 | 0.28 |
| F12 | PC4 | KC -2.00/17.60 | 2x1 | 1.4 x 0.9 x 0.5 | 68 | 0.28 |
| F13 | PC4 | KC -2.00/23.40 | 2x1 | 1.4 x 0.9 x 0.5 | 39 | 0.16 |
| F14 | PC4 | KC 29.30/6.00 | 2x1 | 1.4 x 0.9 x 0.5 | 39 | 0.16 |
| F15 | PC4 | KC 29.30/11.80 | 2x1 | 1.4 x 0.9 x 0.5 | 68 | 0.28 |
| F16 | PC4 | KC 29.30/17.60 | 2x1 | 1.4 x 0.9 x 0.5 | 68 | 0.28 |
| F17 | PC4 | KC 29.30/23.40 | 2x1 | 1.4 x 0.9 x 0.5 | 39 | 0.16 |
| F18 | PC4 | KC -2.00/7.55 | 2x1 | 1.4 x 0.9 x 0.5 | 33 | 0.14 |
| F19 | PC5 | C2 17.45/D | 1x2 | 0.75 x 1.4 x 0.5 | 35 | 0.14 |
| F20 | PC5 | C2 9.85/D | 1x2 | 0.75 x 1.4 x 0.5 | 35 | 0.14 |
| F21 | PC5 | C3 9.85/F | 1x2 | 0.75 x 1.4 x 0.5 | 48 | 0.20 |
| F22 | PC5 | C3 17.45/F | 1x2 | 0.75 x 1.4 x 0.5 | 48 | 0.20 |
| F23 | PC6 | EC 9.57/H | 1x2 | 0.7 x 1.4 x 0.5 | 16 | 0.07 |
| F24 | PC6 | EC 17.68/H | 1x2 | 0.7 x 1.4 x 0.5 | 16 | 0.07 |
| F25 | PC2 | SC -3.45/5.75 | 2x2 | 1.4 x 1.4 x 0.6 | 12 | 0.05 |

## Sections (start -> C)
| Group | start | C | u | defl ratio |
|---|---|---|---|---|
| AB | H-200x100x5.5x8 | H-150x75x5x7 | 0.27 | 0.00 |
| AD | L-65x65x6 | L-40x40x4 | 0.41 | 0.87 |
| AE | H-150x75x5x7 | H-150x75x5x7 | 0.30 | 0.00 |
| AP | RHS-100x100x4.5 | RHS-100x100x3.2 | 0.02 | 0.00 |
| B4 | H-200x200x8x12 | H-150x150x7x10 | 0.78 | 0.55 |
| C12 | H-300x300x10x15 | H-150x150x7x10 | 0.55 | 0.14 |
| C3 | H-150x150x7x10 | H-150x150x7x10 | 0.09 | 0.00 |
| C4 | H-150x150x7x10 | RHS-125x125x3.2 | 0.74 | 0.14 |
| CP | RHS-150x100x4.5 | RHS-200x100x6 | 0.76 | 0.57 |
| CP-R | RHS-150x100x4.5 | RHS-100x100x3.2 | 0.36 | 0.02 |
| DG-B | H-200x200x8x12 | H-125x125x6.5x9 | 0.15 | 0.16 |
| DG-F | H-200x200x8x12 | H-175x175x7.5x11 | 0.73 | 0.11 |
| DP | H-125x125x6.5x9 | H-125x125x6.5x9 | 0.25 | 0.00 |
| EB | H-400x200x8x13 | H-200x100x5.5x8 | 0.78 | 0.07 |
| EC | H-150x150x7x10 | H-100x100x6x8 | 0.60 | 0.00 |
| EV | L-65x65x6 | L-40x40x4 | 0.45 | 0.00 |
| FJ | H-250x125x6x9 | H-200x200x8x12 | 0.65 | 0.80 |
| G1 | H-200x100x5.5x8 | H-400x200x8x13 | 0.60 | 0.50 |
| HG | RHS-100x100x4.5 | RHS-100x100x4.5 | 0.18 | 0.00 |
| KC | RHS-150x150x4.5 | H-300x150x6.5x9 | 0.57 | 0.99 |
| KF | RHS-200x100x3.2 | H-200x100x5.5x8 | 0.77 | 0.99 |
| KK | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.50 | 0.99 |
| KN | RHS-100x100x3.2 | RHS-75x75x3.2 | 0.30 | 0.57 |
| KP | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.89 | 0.70 |
| ML | H-150x75x5x7 | H-150x75x5x7 | 0.83 | 0.36 |
| MP | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.07 | 0.00 |
| MS | C-150x50x20x3.2 | C-150x50x20x3.2 | 0.77 | 0.48 |
| PM-B | H-300x300x10x15 | H-150x150x7x10 | 0.42 | 0.16 |
| PU | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.78 | 0.90 |
| RB | L-65x65x6 | L-40x40x4 | 0.62 | 0.00 |
| RF-P | RHS-150x100x4.5 | RHS-150x100x3.2 | 0.70 | 0.57 |
| RF-S | RHS-150x100x4.5 | RHS-250x150x6 | 0.57 | 0.83 |
| RING | H-390x300x10x16 | H-250x250x9x14 | 0.89 | 0.56 |
| RJ | H-100x100x6x8 | H-100x100x6x8 | 0.59 | 0.78 |
| RU | C-150x50x20x3.2 | C-150x50x20x3.2 | 0.06 | 0.02 |
| SB | RHS-100x100x3.2 | RHS-100x100x3.2 | 0.18 | 0.05 |
| SC | PIPE-216.3x6 | PIPE-216.3x6 | 0.05 | 0.00 |
| SL | H-150x75x5x7 | H-150x75x5x7 | 0.63 | 0.35 |
| SO | PL-1250x10 | PL-1250x8 | 0.08 | 0.03 |
| ST | RHS-100x50x3.2 | RHS-100x50x3.2 | 0.17 | 0.04 |
| TR | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.11 | 0.05 |
| V-F | H-300x300x10x15 | H-175x175x7.5x11 | 0.15 | 0.14 |
| XR | L-50x50x5 | L-40x40x4 | 0.32 | 0.00 |
| XW | L-50x50x5 | L-40x40x4 | 0.17 | 0.00 |

## Outputs
| Path | What |
|---|---|
| `calc/CALC_REPORT.pdf` / `.md`, `calc/results.json` | loads, models, every member, deflections, connections, reactions, RC foundations (section 8) |
| `out/S2000_HQ_steel.ifc` + `out/IFC_CHECK.md` | IFC4 LOD 400: steel profiles, plates, bolts + IfcFooting / IfcPile / IfcWall (piers) / IfcColumn (pedestals) / IfcReinforcingBar |
| `out/S2000_HQ_steel_GA.dxf`, `out/S2000_HQ_steel_3D.dxf`, `out/S2000_HQ_C_RC.dxf` | steel GA + 3D, RC plan (caps, piles, beams, pads) |
| `drawings/S2000_HQ_steel_shop_drawings.pdf` + `S-xxx.png` | 26 steel A3 sheets |
| `drawings/RC-01..03.pdf/png` | pile plan + coordinates, cap schedule + details, pier / pedestals / ground beams / notes |
| `out/S2000_HQ_steel_BOM.xlsx` | steel BOM: sections, assemblies, parts, plates, bolts, welds, paint |
| `out/S2000_HQ_C_RC.xlsx` | RC: caps, piles, piers, pedestals, ground beams, BBS, concrete + formwork |
| `out/CLASH_REPORT.md`, `clash.json`, `clash.png` | steel + RC vs C architecture |
| `model/rc.json` | RC source of truth (+ `members.json`, `connections.json`, `assemblies.json` for steel) |
| `ASSUMPTIONS.md` | every [ASSUMED] value for C |

## Rebuild
```
python3 design/tools/option_c.py                      # architecture model_c (keeps the BIM steel.json)
S2K_OPT=C python3 structure/tools/layout.py && python3 structure/c/tools/layout_c.py
S2K_OPT=C python3 structure/tools/analysis.py         # sizing, ~15 min
python3 structure/c/tools/rc_c.py && python3 structure/c/tools/rc_out.py
for t in connections fab ifc_export ifc_check bom web_export old_frames clash dxf_export drawings calc docs; do S2K_OPT=C python3 structure/tools/$t.py; done
```
Never run layout_c.py twice on the same members.json: run layout.py first.

## Open items
1. Soil report + pile test: all pile values are assumed (I-0.26, 16 m, 245 kN). Caps change if the safe load changes.
2. Architect: front aluminium fin screen still on the old post spacing (re-set to P12), partitions stop under the roof steel, hall back louvre clear of the carport purlins, light fittings under the joists.
3. Confirm fc' 240 ksc (cylinder), SD40 / SR24, 2F live load 3.0 kPa, ground beam wall load.
4. Licensed engineer review and signature.
