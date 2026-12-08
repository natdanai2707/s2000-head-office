# Option C structure: STOP 1 (Phase 1 check + Phase 2 layout), 8 Dec 2026

Sheets: `stop1/C-S1_supports_plan.png`, `stop1/C-S2_truss_elevations.png`, `stop1/C-S3_2F_framing.png` (built by `tools/stop1_c.py`).
Base for comparison: the Phase 3 steel BIM of the current design (`structure/`, 40.4 t, rev E2-E6).

## Phase 1: what C changes for the structure
| # | Finding | Effect |
|---|---|---|
| 1 | C puts the bar truss on 13 equal posts P12 = -1.75 + k x 2.567 (2F partitions sit on posts 3 / 5 / 8 / 9) | new truss geometry, the base 12-node grid no longer applies |
| 2 | Supports were left on the base grid: RC piers 4.05 / 23.25, C1 9.85 / 17.45, C4 1.15 / 4.05 / 6.95 / 20.35 / 23.25 / 26.15. None is on a P12 node | piers and C4 must move onto nodes (C1 kept, see 5) |
| 3 | model_c/steel.json today is geometry only: not analysed, no connections, bar plates dropped | full re-analysis needed |
| 4 | Back plane open over the hall (no posts 9.9..17.4) | back chords span between the C1 posts |
| 5 | C1 at 9.85 / 17.45 also carry the common roof G1 girders | C1 kept; extra back posts over C1 |
| 6 | New U stair x 10.05..13.65 + 2F landing x 13.65..16.15 hung off the back chord; spiral at (-3.45, 5.75) with landing beams to the end frame | new stair framing |
| 7 | Back annex cut at x 20.275 (2F WC x 17.35..20.275) | brackets at 17.45 / 18.783 / 20.175 only |
| 8 | Carports cut (8 Dec 2026): south roof y 7.25..23.5, north y 5.9..23.5 | south needs a new frame near y 7.55; north first frame at y 6.0 stays |
| 9 | Manager rooms extended to y 2.87 under the bar | non-load-bearing wall, deflection head under the bar, light strip footing |

## Phase 2: proposed C layout [ASSUMED until Surf confirms]
- Front truss y 0.15: 13 posts, Lambda diagonals in each double bay, on 2 RC piers moved to nodes 3 / 11 (x 3.383 / 23.917, 0.667 m each). Span 20.53 + 2 cantilevers 5.13 (was 19.20 + 2 x 5.80).
- Back truss y 6.05: posts on P12 outside the hall + posts over C1 (9.85 / 17.45). Columns C4 move to nodes 2, 3, 4 (0.817 / 3.383 / 5.950, in the manager/engineering wall y 6.15) and 10, 11, 12 (21.350 / 23.917 / 26.483, in the server-room wall). Hall span 7.6 m between C1 posts unchanged. WC door bay 18.783..21.350 Vierendeel.
- 2F floor: joists along y at every node and mid-panel (1.283 m), metal deck + 100 mm topping. Roof joists 5 deg to the back, hidden gutter (as rev E6). Roof X braces in bays 1-3, 9-11, 11-13.
- Stairs: U stair stringers + landing posts, 2F landing beams on the back chord; spiral landing beams to the end frame.
- Carports: single column line with cantilever frames (as rev B). South: new frame at y 7.55 replaces the two placeholder posts in the 3D model; north unchanged.
- Common roof: unchanged from the base BIM.

## Open for Surf
1. Move the front RC piers 0.67 m and the 6 C4 columns onto truss nodes (this sheet), keep C1?
2. Scope: steel only as before (foundations and RC by others), or steel + RC (piles, footings, ground beams, piers, slab on grade)?
3. If RC is in: soil report or pile type and safe load to use.
