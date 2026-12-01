# Clash report: steel BIM vs architecture (SketchUp DAE)

Steel: 281 member pieces (profile envelope, shrunk 5 mm) + 537 connection plates. Architecture: 237,646 triangles (walls, glass, floors, ceilings, roofs of the DAE; steel-coloured items and the existing factory excluded). Test: separating axis, triangle vs oriented box.

**Result: 345 hard, 17 soft (< 20 mm), 149 expected (designed embedment).**

| Status | Arch type | Steel mark | Clashes |
|---|---|---|---|
| hard | wall | FP2 | 84 |
| hard | wall | RJ | 42 |
| hard | wall | RB1 | 24 |
| hard | ceiling | RJ | 21 |
| hard | slab | RJ | 21 |
| hard | wall | RF | 13 |
| hard | wall | RB | 12 |
| hard | wall | FJ | 8 |
| hard | wall | CR5 | 8 |
| hard | ceiling | RB | 6 |
| hard | slab | RB | 6 |
| hard | slab | CR2 | 6 |
| hard | ceiling | CR2 | 6 |
| hard | wall | CR2 | 6 |
| hard | wall | KN | 6 |
| hard | ceiling | C4 | 4 |
| hard | slab | C4 | 4 |
| hard | slab | DG | 4 |
| hard | ceiling | DG | 4 |
| hard | wall | BC2 | 3 |
| hard | slab | C3 | 3 |
| hard | ceiling | C3 | 3 |
| hard | slab | RF | 3 |
| hard | ceiling | RF | 3 |
| hard | wall | CC1 | 3 |
| hard | slab | TN1 | 3 |
| hard | ceiling | TN1 | 3 |
| hard | wall | FP3 | 3 |
| hard | wall | SB | 2 |
| hard | wall | XW | 2 |
| hard | slab | BC2 | 2 |
| hard | ceiling | BC2 | 2 |
| hard | wall | C4 | 2 |
| hard | wall | TN1 | 2 |
| hard | wall | TC2 | 1 |
| hard | wall | AE | 1 |
| hard | wall | G1 | 1 |
| hard | wall | PU | 1 |
| hard | slab | PS | 1 |
| hard | ceiling | PS | 1 |
| hard | wall | DG | 1 |
| hard | slab | C2 | 1 |
| hard | ceiling | C2 | 1 |
| hard | wall | TR | 1 |
| hard | slab | C1 | 1 |
| hard | ceiling | C1 | 1 |
| hard | glass | C4 | 1 |
| hard | slab | MS | 1 |
| hard | ceiling | MS | 1 |
| hard | slab | PM | 1 |
| hard | ceiling | TR | 1 |
| hard | slab | AE | 1 |
| hard | ceiling | AE | 1 |
| hard | wall | PM | 1 |
| hard | wall | CR7 | 1 |
| soft | wall | CR9 | 6 |
| soft | wall | DG | 4 |
| soft | wall | C4 | 2 |
| soft | wall | TN1 | 2 |
| soft | wall | PS | 1 |
| soft | wall | CR6 | 1 |
| soft | wall | CR3 | 1 |
| expected | wall | FP3 | 16 |
| expected | wall | AB | 13 |
| expected | wall | BP3 | 8 |
| expected | wall | RC | 8 |
| expected | slab | AD | 7 |
| expected | slab | FP3 | 7 |
| expected | ceiling | BP2 | 6 |
| expected | slab | C4 | 5 |
| expected | ceiling | C4 | 5 |
| expected | wall | BP2 | 5 |
| expected | slab | KC | 5 |
| expected | ceiling | KC | 5 |
| expected | wall | AE | 5 |
| expected | slab | RC | 4 |
| expected | ceiling | RC | 4 |
| expected | ceiling | AP | 4 |
| expected | wall | AD | 4 |
| expected | wall | AD1 | 4 |
| expected | slab | BP2 | 4 |
| expected | ceiling | AD | 3 |
| expected | slab | AP | 3 |
| expected | slab | AB | 3 |
| expected | ceiling | FP3 | 3 |
| expected | wall | C4 | 3 |
| expected | wall | FP4 | 3 |
| expected | slab | AD1 | 3 |
| expected | ceiling | AD1 | 3 |
| expected | wall | SS1 | 2 |
| expected | wall | C3 | 2 |
| expected | wall | CC1 | 1 |
| expected | slab | AE | 1 |

## Hard and soft clashes (worst 60)

| # | Steel | Architecture | x, y, z (m) | Penetration (mm) | Proposed fix |
|---|---|---|---|---|---|
| 1 | TC2-1 (TB2/tc2-2) H-294x200x8x12 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.34, 6.35, 7.01 | 6990 | adjust architectural element or member position |
| 2 | BC2-1 (TB1/bc2-1) H-294x200x8x12 | wall: Component_181/group_392 [material_27] | 6.36, 6.13, 3.21 | 5945 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 3 | BC2-1 (TB1/bc2-1) H-294x200x8x12 | wall: Component_1460/group_386 [material_27] | 1.64, 6.13, 3.21 | 5845 | adjust architectural element or member position |
| 4 | FJ7 (FJ1/fj1) H-244x175x7x11 | wall: instance_1925/Component_291 [Whoite_plastic] | 8.32, 2.86, 3.39 | 2344 | wall finish to wrap the truss member (dry lining both sides) |
| 5 | FJ2 (FJ1/fj1) H-244x175x7x11 | wall: group_211/group_230 [material_27] | 3.39, 3.71, 2.59 | 2327 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 6 | FJ3 (FJ1/fj1) H-244x175x7x11 | wall: group_211/group_230 [material_27] | 3.39, 3.71, 2.59 | 2327 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 7 | FJ4 (FJ1/fj1) H-244x175x7x11 | wall: group_211/group_230 [material_27] | 4.89, 4.01, 2.59 | 2327 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 8 | FJ5 (FJ1/fj1) H-244x175x7x11 | wall: group_211/group_230 [material_27] | 5.32, 3.71, 2.59 | 2327 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 9 | FJ6 (FJ1/fj1) H-244x175x7x11 | wall: group_211/group_230 [material_27] | 5.32, 3.71, 2.59 | 2327 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 10 | FJ6 (FJ1/fj1) H-244x175x7x11 | wall: instance_1924/Component_291 [Whoite_plastic] | 7.0, 2.86, 3.39 | 2281 | wall finish to wrap the truss member (dry lining both sides) |
| 11 | AE1 (AN1/ae1) H-150x75x5x7 | wall: group_211/group_216 [material_27] | 19.37, 9.88, 3.22 | 2045 | adjust architectural element or member position |
| 12 | G1-2 (G1-1/g1-1) H-300x150x6.5x9 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 18.77, 8.04, 5.23 | 1946 | adjust architectural element or member position |
| 13 | SB3 (SB1/sb1) RHS-100x100x3.2 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 19.12, 8.05, 5.09 | 1896 | adjust architectural element or member position |
| 14 | PU8 (PU1/pu1) C-100x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.38, 7.34, 6.11 | 1896 | adjust architectural element or member position |
| 15 | BC2-1 (TB1/bc2-1) H-294x200x8x12 | wall: group_211/group_230 [material_27] | 3.31, 5.24, 2.23 | 1895 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 16 | XW18 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1856 | adjust architectural element or member position |
| 17 | XW17 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1853 | adjust architectural element or member position |
| 18 | RF1 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2104/Component_293 [cable] | 15.9, 14.83, 6.75 | 1556 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 19 | RF5 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2039/Component_293 [cable] | 15.9, 19.18, 6.75 | 1556 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 20 | RF7 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2105/Component_293 [cable] | 15.9, 10.48, 6.75 | 1550 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 21 | RF7 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2105/Component_293 [Metal1] | 15.9, 10.48, 7.16 | 1481 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 22 | RF1 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2104/Component_293 [Metal1] | 15.9, 14.83, 7.16 | 1465 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 23 | RF5 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2039/Component_293 [Metal1] | 15.9, 19.18, 7.16 | 1465 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 24 | RF2 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2035/Component_293 [Metal1] | 10.9, 14.83, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 25 | RF2 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2035/Component_293 [cable] | 10.9, 14.83, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 26 | RF6 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2038/Component_293 [Metal1] | 10.9, 19.18, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 27 | RF6 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2038/Component_293 [cable] | 10.9, 19.18, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 28 | RF8 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2020/Component_293 [Metal1] | 10.9, 10.48, 6.75 | 1065 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 29 | RF8 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2020/Component_293 [cable] | 10.9, 10.48, 6.75 | 1065 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 30 | PS8 (TB2/ps1) H-125x125x6.5x9 | slab: Component_1583/group_542 [__Color_M07_1] | 20.04, 6.13, 5.87 | 997 | set slab / deck level to steel top or notch the finish |
| 31 | PS8 (TB2/ps1) H-125x125x6.5x9 | ceiling: Component_1583/group_542 [__Color_M07_1] | 20.04, 6.13, 5.87 | 997 | drop ceiling below steel or box out around the member |
| 32 | FJ15 (FJ1/fj1) H-244x175x7x11 | wall: instance_1952/Component_291 [Whoite_plastic] | 18.88, 4.9, 3.39 | 954 | wall finish to wrap the truss member (dry lining both sides) |
| 33 | DG18 (TB2/dg2) H-125x125x6.5x9 | wall: instance_1752/Component_1584 [Aluminum_Anodized_Clear_4] | 27.97, 5.98, 5.29 | 925 | wall finish to wrap the truss member (dry lining both sides) |
| 34 | C2-1 (C2-1/c2-1) H-150x150x7x10 | slab: SketchUp/group_649 [material_27] | 17.97, 16.52, 3.19 | 691 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 35 | C2-1 (C2-1/c2-1) H-150x150x7x10 | ceiling: SketchUp/group_649 [material_27] | 17.97, 16.52, 3.19 | 691 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 36 | C3-1 (C3-1/c3-1) H-150x150x7x10 | slab: group_211/group_265 [material_27] | 9.27, 23.53, 3.19 | 691 | set slab / deck level to steel top or notch the finish |
| 37 | C3-1 (C3-1/c3-1) H-150x150x7x10 | ceiling: group_211/group_265 [material_27] | 9.27, 23.53, 3.19 | 691 | drop ceiling below steel or box out around the member |
| 38 | C3-1 (C3-1/c3-1) H-150x150x7x10 | slab: group_211/group_272 [material_27] | 9.93, 23.27, 3.19 | 691 | set slab / deck level to steel top or notch the finish |
| 39 | C3-1 (C3-1/c3-1) H-150x150x7x10 | ceiling: group_211/group_272 [material_27] | 9.93, 23.27, 3.19 | 691 | drop ceiling below steel or box out around the member |
| 40 | C3-2 (C3-1/c3-1) H-150x150x7x10 | slab: group_211/group_273 [material_27] | 17.5, 23.27, 3.19 | 691 | set slab / deck level to steel top or notch the finish |
| 41 | C3-2 (C3-1/c3-1) H-150x150x7x10 | ceiling: group_211/group_273 [material_27] | 17.5, 23.27, 3.19 | 691 | drop ceiling below steel or box out around the member |
| 42 | TR2 (TR1/tr1) C-100x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.35, 6.76, 7.06 | 421 | adjust architectural element or member position |
| 43 | C1-2 (C1-1/c1-1) H-150x150x7x10 | slab: SketchUp/group_648 [Concrete_Reflective_A01_2m_1] | 16.85, 6.01, 0.94 | 349 | set slab / deck level to steel top or notch the finish |
| 44 | C1-2 (C1-1/c1-1) H-150x150x7x10 | ceiling: SketchUp/group_648 [material] | 16.85, 6.01, 0.94 | 349 | drop ceiling below steel or box out around the member |
| 45 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_181/group_394 [Aluminum_Anodized_Clear_4] | 4.57, 6.15, 2.94 | 347 | drop ceiling below steel or box out around the member |
| 46 | C4-1 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_1460/group_386 [material_27] | 1.38, 6.13, 2.99 | 297 | set slab / deck level to steel top or notch the finish |
| 47 | C4-1 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_1460/group_386 [material_27] | 1.38, 6.13, 2.99 | 297 | drop ceiling below steel or box out around the member |
| 48 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_181/group_392 [material_27] | 5.97, 6.15, 2.99 | 297 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 49 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_181/group_392 [material_27] | 5.97, 6.15, 2.99 | 297 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 50 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_181/group_394 [Aluminum_Anodized_Clear_4] | 4.93, 6.13, 2.99 | 297 | set slab / deck level to steel top or notch the finish |
| 51 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | glass: Component_181/group_394 [Glass_Window_Neutral] | 4.52, 6.13, 2.42 | 297 | move glass line / mullion or cope member: glass must clear steel by 25 mm |
| 52 | C4-3 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_181/group_392 [material_27] | 6.62, 6.13, 2.99 | 297 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 53 | C4-3 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_181/group_392 [material_27] | 6.62, 6.13, 2.99 | 297 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 54 | MS1 (MS1/ms1) RHS-250x150x4.5 | slab: group_211/group_212 [material_28] | 9.23, 13.87, 0.59 | 253 | set slab / deck level to steel top or notch the finish |
| 55 | MS1 (MS1/ms1) RHS-250x150x4.5 | ceiling: group_211/group_212 [Concrete_Reflective_A01_2m_1] | 9.23, 13.87, 0.59 | 253 | drop ceiling below steel or box out around the member |
| 56 | DG18 (TB2/dg2) H-125x125x6.5x9 | slab: Component_368/group_549 [Aluminum_Anodized_Clear_4] | 28.43, 5.97, 3.82 | 228 | set slab / deck level to steel top or notch the finish |
| 57 | DG18 (TB2/dg2) H-125x125x6.5x9 | ceiling: Component_368/group_549 [Aluminum_Anodized_Clear_4] | 28.43, 5.97, 3.82 | 228 | drop ceiling below steel or box out around the member |
| 58 | RB1 (RB1/rb1) L-40x40x4 | ceiling: SketchUp/group_644 [material] | 8.57, 3.8, 6.89 | 216 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 59 | RB1 (RB1/rb1) L-40x40x4 | slab: SketchUp/group_644 [material_32] | 8.57, 3.8, 6.89 | 216 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 60 | RB2 (RB1/rb1) L-40x40x4 | ceiling: SketchUp/group_644 [material] | 8.57, 3.8, 6.89 | 216 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |

Full list: `structure/out/clash.json`. Image: `structure/out/clash.png` (plan, red = hard, orange = soft).
