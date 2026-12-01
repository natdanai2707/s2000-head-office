# Phase 3 STOP 1: steel layout for confirmation (1 Dec 2026)

Source: `design/source/S2000_HQ_lite3.dae` only (to_local frame of `design/tools/import_dae.py`). Rebuild:
```
pip install pycollada numpy scipy matplotlib
python3 structure/tools/extract_steel.py   # DAE -> structure/work/*.pkl (ignored)
python3 structure/tools/layout.py          # -> structure/model/members.json (single source of truth)
python3 structure/tools/stop1.py           # -> structure/stop1/S1-0x_*.png
```

## Sheets
| Sheet | Content |
|---|---|
| S1-01 | Grid plan: x grids 1-12 (bar truss nodes), y grids A-H, all steel |
| S1-02 | Bar elevations, grids A, B, 1, 12 |
| S1-03 | Front and back truss with marks and sections, 2F floor framing |
| S1-04 | Common roof (side elevation, section, roof plan) + carport |
| S1-05 | Spiral stair plan/elevation, main stair section |
| S1-06 | Member table: measured vs proposed, length, qty, weight |
| S1-07 | Assumptions (also `structure/ASSUMPTIONS.md`) |

## What the DAE shows (measured)
- Bar: ring beams 300x400 = truss chords, centrelines +3.39 / +6.99 (depth 3.60), x -1.90..29.20. Front truss: main posts 300x300 at grids 1,3,5,6,8,10,12, mid posts 200x200 at 2,4,7,9,11, Lambda diagonals 200x200, panel 2.90 (slot 1.80 at grids 5-6). Back plane: posts at 1,3,5,8,10,12 only, 300 mm steel-colour wall panels, no diagonals. Floor cross beams 300x400 on all 7 main post lines; roof cross beams only at the ends.
- Supports: RC blade piers 300x2110 at x 4.05 / 23.25 under the front chord (top +3.19); steel columns 300x300 at 9.85/B and 17.45/B. Front span 19.20 + 2 x 5.80 cantilevers; back span 7.60 + 2 x 11.60 cantilevers.
- Common roof: 7 gable rafters 100x150 at ~4.35 m, clerestory posts 100x150, round columns ø162 on the wing roofs (+4.14), eave beams 400x390 x 27.12 m, purlin ribs 30x52 @ 0.56, L2x2x1/8 X-bracing in roof and wall planes, gussets.
- Carports (Steel_Brushed_5cm, 2 units): columns 200x200 @ 5.80 (h 2.41 / 2.76), beams and rafters 100x200, rafters @ ~1.95, box gutter.
- Spiral stair: folded plate, 18 treads, centre (12.82, -0.40), r 0.90-2.86 (U, not circular), outer side plate 1470 deep, inner 1270 deep.
- Main stair: central sawtooth spine 100x~330, landing +2.24 at y 8.59-11.85, perforated treads 1840 wide.
- Not structure (reported only): clerestory louvers, end-wall sign plates, cladding panels, skylight sheets, existing factory frames.

## Decisions needed from Surf ([ASSUMED] members, dashed/orange on the sheets)
1. G1: back truss diagonals hidden in the back wall panels (needed for the 11.6 m back cantilevers).
2. G4: two new round columns at the factory end (y 33.00). Without them the eave beams cantilever 9.96 m.
3. G2/G3: steel girder inside the 300x1000 plaster band on grids 5 and 8 and a column C3 at 5/F and 8/F.
4. G5/G6: floor joists, roof joists, roof cross beams, annex brackets.
5. All load, material and support values in S1-07.

Total steel at STOP 1 sizes: about 61.6 t (sizes not yet checked; Phase 3 analysis sets the final sizes).
