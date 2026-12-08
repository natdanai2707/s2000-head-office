# Clash report: steel BIM vs architecture (SketchUp DAE)

Steel: 328 member pieces (profile envelope, shrunk 5 mm) + 552 connection plates. Architecture: 212,563 triangles (walls, glass, floors, ceilings, roofs of the DAE; steel-coloured items and the existing factory excluded). Test: separating axis, triangle vs oriented box.

**Result: 199 hard, 32 soft (< 20 mm), 551 expected (designed embedment).**

| Status | Arch type | Steel mark | Clashes |
|---|---|---|---|
| hard | wall | RJ | 20 |
| hard | wall | DG | 16 |
| hard | wall | RF | 13 |
| hard | wall | CR5 | 11 |
| hard | wall | FJ | 10 |
| hard | slab | DG | 6 |
| hard | ceiling | DG | 6 |
| hard | ceiling | RB | 6 |
| hard | slab | RB | 6 |
| hard | slab | CR2 | 6 |
| hard | ceiling | CR2 | 6 |
| hard | wall | PM | 6 |
| hard | wall | CR2 | 6 |
| hard | wall | KN | 6 |
| hard | slab | RF | 5 |
| hard | ceiling | RF | 5 |
| hard | wall | PS | 5 |
| hard | wall | RU | 4 |
| hard | slab | RJ | 3 |
| hard | ceiling | RJ | 3 |
| hard | slab | CP | 3 |
| hard | ceiling | CP | 3 |
| hard | wall | CC1 | 3 |
| hard | wall | G1 | 2 |
| hard | wall | SB | 2 |
| hard | wall | BC2 | 2 |
| hard | wall | XW | 2 |
| hard | wall | RB | 2 |
| hard | slab | KN | 2 |
| hard | ceiling | KN | 2 |
| hard | slab | C1 | 2 |
| hard | slab | PM | 2 |
| hard | wall | CR7 | 2 |
| hard | wall | RB1 | 2 |
| hard | wall | FP3 | 2 |
| hard | wall | XR | 2 |
| hard | wall | TC2 | 1 |
| hard | wall | PU | 1 |
| hard | wall | AE | 1 |
| hard | slab | C4 | 1 |
| hard | ceiling | C4 | 1 |
| hard | wall | TR | 1 |
| hard | ceiling | PM | 1 |
| hard | ceiling | TR | 1 |
| hard | wall | B4 | 1 |
| hard | slab | AE | 1 |
| hard | ceiling | AE | 1 |
| hard | slab | BC2 | 1 |
| hard | ceiling | BC2 | 1 |
| hard | slab | B4 | 1 |
| hard | ceiling | B4 | 1 |
| soft | wall | CR9 | 6 |
| soft | slab | RU | 4 |
| soft | ceiling | RU | 4 |
| soft | wall | CR5 | 4 |
| soft | wall | CP | 3 |
| soft | wall | C4 | 3 |
| soft | wall | RF | 2 |
| soft | wall | KN | 2 |
| soft | wall | PM | 1 |
| soft | wall | DG | 1 |
| soft | wall | CR6 | 1 |
| soft | wall | CR3 | 1 |
| expected | wall | RJ | 74 |
| expected | wall | FP2 | 46 |
| expected | slab | MS | 36 |
| expected | ceiling | MS | 36 |
| expected | wall | MS | 34 |
| expected | wall | RB1 | 26 |
| expected | slab | ST | 21 |
| expected | ceiling | ST | 21 |
| expected | wall | ST | 21 |
| expected | wall | HG3 | 16 |
| expected | slab | SC | 13 |
| expected | ceiling | SC | 13 |
| expected | wall | RB | 12 |
| expected | wall | FP3 | 11 |
| expected | wall | SL1 | 10 |
| expected | wall | AB | 9 |
| expected | slab | SL1 | 9 |
| expected | ceiling | SL1 | 9 |
| expected | slab | C4 | 7 |
| expected | ceiling | C4 | 7 |
| expected | slab | AD | 6 |
| expected | slab | ML | 6 |
| expected | ceiling | ML | 6 |
| expected | slab | FP3 | 5 |
| expected | wall | HG2 | 5 |
| expected | ceiling | AD | 4 |
| expected | ceiling | AP | 4 |
| expected | wall | ML | 4 |
| expected | slab | AD1 | 4 |
| expected | ceiling | AD1 | 4 |
| expected | wall | AD | 4 |
| expected | wall | AD1 | 4 |
| expected | ceiling | BP2 | 4 |
| expected | slab | AP | 3 |
| expected | wall | BP2 | 3 |
| expected | wall | SS2 | 3 |
| expected | slab | KC | 3 |
| expected | ceiling | KC | 3 |
| expected | wall | SL | 3 |
| expected | slab | SL | 3 |
| expected | ceiling | SL | 3 |
| expected | ceiling | MP | 2 |
| expected | slab | MP | 2 |
| expected | wall | AE | 2 |
| expected | slab | AB | 2 |
| expected | wall | SC | 2 |
| expected | ceiling | FP3 | 2 |
| expected | wall | FP4 | 2 |
| expected | wall | C1 | 2 |
| expected | glass | C4 | 2 |
| expected | wall | MP | 2 |
| expected | wall | C4 | 2 |
| expected | slab | SS2 | 2 |
| expected | ceiling | SS2 | 2 |
| expected | slab | BP2 | 2 |
| expected | slab | C3 | 1 |
| expected | ceiling | C3 | 1 |
| expected | slab | C1 | 1 |
| expected | ceiling | C1 | 1 |
| expected | wall | MS1 | 1 |
| expected | slab | AE | 1 |
| expected | wall | AP | 1 |
| expected | wall | C3 | 1 |

## RC foundations

Pile caps, pads and ground beams checked against each other in plan (rc_c.py): 0 overlaps. Stair posts that fell on a cap footprint bear on the cap (MP 10.13/6.38 on F3). Anchor bolts sit inside the pedestal ties; cap bottom bars run under the pile heads (cut-off 50 mm into the cap), so bolts and bars do not cross.

## Hard and soft clashes (worst 60)

| # | Steel | Architecture | x, y, z (m) | Penetration (mm) | Proposed fix |
|---|---|---|---|---|---|
| 1 | RU4 (RU1/ru1) C-150x50x20x3.2 | wall: option_c/f2_x3 [material_27] | 16.22, 2.15, 5.69 | 12728 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 2 | RU5 (RU1/ru1) C-150x50x20x3.2 | wall: option_c/f2_meet_end [material_27] | 18.78, 5.2, 6.39 | 10162 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 3 | RU4 (RU1/ru1) C-150x50x20x3.2 | wall: option_c/f2_x2 [material_27] | 8.52, 2.15, 5.69 | 10062 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 4 | TC2-1 (TB2/tc2-2) H-250x250x9x14 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.34, 6.35, 7.01 | 6990 | adjust architectural element or member position |
| 5 | RU4 (RU1/ru1) C-150x50x20x3.2 | wall: option_c/f2_x1 [material_27] | 3.38, 2.15, 5.69 | 4928 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 6 | FJ11 (FJ1/fj1) H-200x200x8x12 | wall: instance_1928/Component_291 [Whoite_plastic] | 12.28, 2.86, 3.39 | 2332 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 7 | FJ12 (FJ1/fj1) H-200x200x8x12 | wall: instance_1929/Component_291 [Whoite_plastic] | 13.6, 2.86, 3.39 | 2314 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 8 | FJ13 (FJ1/fj1) H-200x200x8x12 | wall: instance_1930/Component_291 [Whoite_plastic] | 14.92, 2.86, 3.39 | 2296 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 9 | FJ14 (FJ1/fj1) H-200x200x8x12 | wall: instance_1931/Component_291 [Whoite_plastic] | 16.24, 2.86, 3.39 | 2279 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 10 | G1-2 (G1-1/g1-1) H-400x200x8x13 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 17.85, 8.04, 5.22 | 1946 | adjust architectural element or member position |
| 11 | SB3 (SB1/sb1) RHS-100x100x3.2 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 17.97, 8.05, 5.49 | 1896 | adjust architectural element or member position |
| 12 | PU8 (PU1/pu1) C-100x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.38, 7.34, 6.11 | 1896 | adjust architectural element or member position |
| 13 | BC2-1 (TB1/bc2-1) H-250x250x9x14 | wall: group_211/group_230 [material_27] | 3.27, 5.17, 2.22 | 1895 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 14 | XW18 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1856 | adjust architectural element or member position |
| 15 | XW17 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1853 | adjust architectural element or member position |
| 16 | RF1 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2104/Component_293 [cable] | 15.9, 14.83, 6.75 | 1556 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 17 | RF5 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2039/Component_293 [cable] | 15.9, 19.18, 6.75 | 1556 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 18 | RF7 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2105/Component_293 [cable] | 15.9, 10.48, 6.75 | 1550 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 19 | RF7 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2105/Component_293 [Metal1] | 15.9, 10.48, 7.16 | 1481 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 20 | RF1 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2104/Component_293 [Metal1] | 15.9, 14.83, 7.16 | 1465 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 21 | RF5 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2039/Component_293 [Metal1] | 15.9, 19.18, 7.16 | 1465 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 22 | RJ1 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | -0.33, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 23 | RJ3 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 0.3, 4.6, 5.19 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 24 | RJ5 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 4.5, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 25 | RJ7 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 5.2, 4.6, 5.19 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 26 | RJ9 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 12.73, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 27 | RJ10 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 12.73, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 28 | RJ11 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 12.73, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 29 | RJ12 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 12.73, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 30 | RJ13 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 12.73, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 31 | RJ14 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 12.73, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 32 | RJ15 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 12.73, 4.6, 5.69 | 1439 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 33 | RJ2 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | -0.33, 4.6, 5.69 | 1414 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 34 | RJ4 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 4.5, 4.6, 5.69 | 1414 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 35 | RJ6 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 4.5, 4.6, 5.69 | 1414 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 36 | RJ8 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 8.4, 4.6, 5.69 | 1414 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 37 | RJ16 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_corr [material_27] | 17.27, 4.6, 4.94 | 1414 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 38 | RJ14 (RJ1/rj1) H-100x100x6x8 | wall: option_c/f2_x3 [material_27] | 16.22, 4.6, 5.19 | 1389 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 39 | RJ4 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_x1 [material_27] | 3.38, 4.6, 5.19 | 1364 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 40 | RJ8 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_x2 [material_27] | 8.52, 4.6, 5.19 | 1364 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 41 | RB1 (RB1/rb1) L-40x40x4 | wall: option_c/f2_corr [material_27] | 0.93, 4.6, 4.69 | 1319 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 42 | RB2 (RB1/rb1) L-40x40x4 | wall: option_c/f2_corr [material_27] | -0.33, 4.6, 5.69 | 1319 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 43 | RJ16 (RJ2/rj2) H-100x100x6x8 | wall: option_c/f2_meet_end [material_27] | 18.78, 5.21, 5.61 | 1314 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 44 | RF2 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2035/Component_293 [Metal1] | 10.9, 14.83, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 45 | RF2 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2035/Component_293 [cable] | 10.9, 14.83, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 46 | RF6 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2038/Component_293 [Metal1] | 10.9, 19.18, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 47 | RF6 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2038/Component_293 [cable] | 10.9, 19.18, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 48 | RF8 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2020/Component_293 [Metal1] | 10.9, 10.48, 6.75 | 1065 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 49 | RF8 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2020/Component_293 [cable] | 10.9, 10.48, 6.75 | 1065 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 50 | FJ16 (FJ1/fj1) H-200x200x8x12 | wall: instance_1952/Component_291 [Whoite_plastic] | 18.88, 4.9, 3.39 | 1011 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 51 | FJ15 (FJ1/fj1) H-200x200x8x12 | wall: instance_1951/Component_291 [Whoite_plastic] | 17.56, 4.9, 3.39 | 987 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 52 | FJ14 (FJ1/fj1) H-200x200x8x12 | wall: instance_1950/Component_291 [Whoite_plastic] | 16.24, 4.9, 3.39 | 972 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 53 | FJ13 (FJ1/fj1) H-200x200x8x12 | wall: instance_1949/Component_291 [Whoite_plastic] | 14.92, 4.9, 3.39 | 957 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 54 | DG18 (TB2/dg3) H-125x125x6.5x9 | wall: instance_1752/Component_1584 [Aluminum_Anodized_Clear_4] | 27.97, 5.98, 5.29 | 946 | wall finish to wrap the truss member (dry lining both sides) |
| 55 | FJ12 (FJ1/fj1) H-200x200x8x12 | wall: instance_1948/Component_291 [Whoite_plastic] | 13.6, 4.9, 3.39 | 942 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 56 | FJ11 (FJ1/fj1) H-200x200x8x12 | wall: instance_1947/Component_291 [Whoite_plastic] | 12.28, 4.9, 3.39 | 927 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 57 | AE1 (AN1/ae1) H-150x75x5x7 | wall: option_c/n_hall_a [material_27] | 19.35, 8.2, 2.46 | 870 | adjust architectural element or member position |
| 58 | C4-2 (C4-1/c4-1) RHS-125x125x3.2 | slab: option_c/s_mgr_eng [material_27] | 3.2, 6.13, 2.69 | 645 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 59 | C4-2 (C4-1/c4-1) RHS-125x125x3.2 | ceiling: option_c/s_mgr_eng [material_27] | 3.2, 6.13, 2.69 | 645 | C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals |
| 60 | DG2 (TF1/dg2) H-175x175x7.5x11 | wall: instance_1729/Component_331 [Aluminum_Brushed_5cm_4] | 2.08, 0.16, 5.59 | 446 | front aluminium fin screen still on the option A/B post spacing: re-set the fin panels to the C bays (P12 grid) clear of the lambda diagonals |

Full list: `structure/out/clash.json`. Image: `structure/out/clash.png` (plan, red = hard, orange = soft).
