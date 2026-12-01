# Clash report: steel BIM vs architecture (SketchUp DAE)

Steel: 275 member pieces (profile envelope, shrunk 5 mm) + 688 connection plates. Architecture: 237,646 triangles (walls, glass, floors, ceilings, roofs of the DAE; steel-coloured items and the existing factory excluded). Test: separating axis, triangle vs oriented box.

**Result: 200 hard, 93 soft (< 20 mm), 108 expected (designed embedment).**

| Status | Arch type | Steel mark | Clashes |
|---|---|---|---|
| hard | wall | RF | 13 |
| hard | ceiling | FP2 | 12 |
| hard | slab | FP2 | 12 |
| hard | ceiling | C4 | 9 |
| hard | slab | C4 | 9 |
| hard | wall | CR5 | 8 |
| hard | wall | RB | 8 |
| hard | slab | CR2 | 6 |
| hard | ceiling | CR2 | 6 |
| hard | wall | CR2 | 6 |
| hard | ceiling | RJ | 6 |
| hard | slab | RJ | 6 |
| hard | wall | KN | 6 |
| hard | ceiling | XT | 5 |
| hard | slab | XT | 5 |
| hard | slab | TN1 | 5 |
| hard | ceiling | TN1 | 5 |
| hard | slab | DG | 4 |
| hard | ceiling | DG | 4 |
| hard | ceiling | RB | 4 |
| hard | slab | RB | 4 |
| hard | wall | RJ | 4 |
| hard | wall | BC2 | 3 |
| hard | slab | RF | 3 |
| hard | ceiling | RF | 3 |
| hard | wall | C4 | 3 |
| hard | wall | FJ | 2 |
| hard | wall | SB | 2 |
| hard | wall | XW | 2 |
| hard | wall | CR6 | 2 |
| hard | slab | BC2 | 2 |
| hard | ceiling | BC2 | 2 |
| hard | wall | EP1 | 2 |
| hard | slab | FJ | 2 |
| hard | ceiling | FJ | 2 |
| hard | wall | TN1 | 2 |
| hard | wall | TC2 | 1 |
| hard | wall | XB | 1 |
| hard | wall | G1 | 1 |
| hard | wall | AE | 1 |
| hard | wall | PU | 1 |
| hard | slab | PS | 1 |
| hard | ceiling | PS | 1 |
| hard | wall | DG | 1 |
| hard | wall | TR | 1 |
| hard | slab | C1 | 1 |
| hard | ceiling | C1 | 1 |
| hard | glass | C4 | 1 |
| hard | slab | MS | 1 |
| hard | ceiling | MS | 1 |
| hard | slab | PM | 1 |
| hard | wall | PM | 1 |
| hard | ceiling | TR | 1 |
| hard | slab | AE | 1 |
| hard | ceiling | AE | 1 |
| hard | wall | CR7 | 1 |
| hard | wall | FP1 | 1 |
| soft | wall | EP2 | 20 |
| soft | ceiling | EP2 | 10 |
| soft | slab | EP2 | 10 |
| soft | wall | XT | 10 |
| soft | wall | TN1 | 9 |
| soft | wall | CR9 | 6 |
| soft | slab | CR6 | 5 |
| soft | ceiling | CR6 | 5 |
| soft | wall | FP2 | 4 |
| soft | wall | DG | 4 |
| soft | wall | C4 | 4 |
| soft | wall | CR6 | 2 |
| soft | wall | PS | 1 |
| soft | slab | EP1 | 1 |
| soft | ceiling | EP1 | 1 |
| soft | wall | CR3 | 1 |
| expected | wall | AB | 11 |
| expected | wall | BP3 | 8 |
| expected | wall | RC | 8 |
| expected | slab | AB | 7 |
| expected | wall | EP3 | 6 |
| expected | ceiling | BP2 | 6 |
| expected | wall | BP2 | 5 |
| expected | slab | KC | 5 |
| expected | ceiling | KC | 5 |
| expected | wall | BP1 | 5 |
| expected | wall | AE | 5 |
| expected | slab | RC | 4 |
| expected | ceiling | RC | 4 |
| expected | ceiling | AP | 4 |
| expected | slab | BP2 | 4 |
| expected | slab | AP | 3 |
| expected | slab | EP3 | 3 |
| expected | wall | PB1 | 2 |
| expected | wall | SS1 | 2 |
| expected | slab | FP3 | 2 |
| expected | wall | C3 | 2 |
| expected | slab | PB1 | 2 |
| expected | ceiling | PB1 | 2 |
| expected | slab | AE | 1 |
| expected | wall | FP3 | 1 |
| expected | ceiling | EP3 | 1 |

## Hard and soft clashes (worst 60)

| # | Steel | Architecture | x, y, z (m) | Penetration (mm) | Proposed fix |
|---|---|---|---|---|---|
| 1 | TC2-1 (TB2/tc2-2) H-250x250x9x14 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.34, 6.35, 7.01 | 6990 | adjust architectural element or member position |
| 2 | BC2-1 (TB1/bc2-1) H-250x250x9x14 | wall: Component_181/group_392 [material_27] | 6.36, 6.13, 3.21 | 5945 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 3 | BC2-1 (TB1/bc2-1) H-250x250x9x14 | wall: Component_1460/group_386 [material_27] | 1.64, 6.13, 3.21 | 5845 | adjust architectural element or member position |
| 4 | XB2 (XB2/xb2) H-400x200x8x13 | wall: group_211/group_230 [material_27] | 4.89, 4.01, 2.59 | 2247 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 5 | G1-2 (G1-1/g1-1) H-300x150x6.5x9 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 18.77, 8.04, 5.23 | 2046 | adjust architectural element or member position |
| 6 | AE1 (AN1/ae1) H-150x75x5x7 | wall: group_211/group_216 [material_27] | 19.37, 9.88, 3.22 | 2045 | adjust architectural element or member position |
| 7 | FJ6 (FJ1/fj1) H-300x150x6.5x9 | wall: group_211/group_230 [material_27] | 7.9, 4.94, 2.59 | 2030 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 8 | SB3 (SB1/sb1) RHS-100x100x3.2 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 19.12, 8.05, 5.09 | 1896 | adjust architectural element or member position |
| 9 | PU8 (PU1/pu1) C-100x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.38, 7.34, 6.11 | 1896 | adjust architectural element or member position |
| 10 | BC2-1 (TB1/bc2-1) H-250x250x9x14 | wall: group_211/group_230 [material_27] | 3.31, 5.24, 2.23 | 1895 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 11 | XW18 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1856 | adjust architectural element or member position |
| 12 | XW17 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1853 | adjust architectural element or member position |
| 13 | FJ3 (FJ1/fj1) H-300x150x6.5x9 | wall: group_211/group_230 [material_27] | 1.38, 5.05, 2.59 | 1730 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 14 | RF1 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2104/Component_293 [cable] | 15.9, 14.83, 6.75 | 1556 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 15 | RF5 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2039/Component_293 [cable] | 15.9, 19.18, 6.75 | 1556 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 16 | RF7 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2105/Component_293 [cable] | 15.9, 10.48, 6.75 | 1550 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 17 | RF7 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2105/Component_293 [Metal1] | 15.9, 10.48, 7.16 | 1481 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 18 | RF1 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2104/Component_293 [Metal1] | 15.9, 14.83, 7.16 | 1465 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 19 | RF5 (RF1/rf1) RHS-150x100x3.2 | wall: instance_2039/Component_293 [Metal1] | 15.9, 19.18, 7.16 | 1465 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 20 | RF2 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2035/Component_293 [Metal1] | 10.9, 14.83, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 21 | RF2 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2035/Component_293 [cable] | 10.9, 14.83, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 22 | RF6 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2038/Component_293 [Metal1] | 10.9, 19.18, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 23 | RF6 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2038/Component_293 [cable] | 10.9, 19.18, 6.75 | 1066 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 24 | RF8 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2020/Component_293 [Metal1] | 10.9, 10.48, 6.75 | 1065 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 25 | RF8 (RF2/rf2) RHS-150x100x3.2 | wall: instance_2020/Component_293 [cable] | 10.9, 10.48, 6.75 | 1065 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 26 | PS8 (TB2/ps2) H-125x125x6.5x9 | slab: Component_1583/group_542 [__Color_M07_1] | 20.04, 6.13, 5.87 | 1041 | set slab / deck level to steel top or notch the finish |
| 27 | PS8 (TB2/ps2) H-125x125x6.5x9 | ceiling: Component_1583/group_542 [__Color_M07_1] | 20.04, 6.13, 5.87 | 1041 | drop ceiling below steel or box out around the member |
| 28 | DG18 (TB2/dg2) H-125x125x6.5x9 | wall: instance_1752/Component_1584 [Aluminum_Anodized_Clear_4] | 27.97, 5.98, 5.29 | 925 | wall finish to wrap the truss member (dry lining both sides) |
| 29 | TR2 (TR1/tr1) C-100x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.35, 6.76, 7.06 | 421 | adjust architectural element or member position |
| 30 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_181/group_394 [Aluminum_Anodized_Clear_4] | 4.57, 6.15, 2.94 | 391 | drop ceiling below steel or box out around the member |
| 31 | C1-2 (C1-1/c1-1) H-150x150x7x10 | slab: SketchUp/group_648 [Concrete_Reflective_A01_2m_1] | 16.85, 6.01, 0.94 | 349 | set slab / deck level to steel top or notch the finish |
| 32 | C1-2 (C1-1/c1-1) H-150x150x7x10 | ceiling: SketchUp/group_648 [material] | 16.85, 6.01, 0.94 | 349 | drop ceiling below steel or box out around the member |
| 33 | C4-1 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_1460/group_386 [material_27] | 1.38, 6.13, 2.99 | 341 | set slab / deck level to steel top or notch the finish |
| 34 | C4-1 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_1460/group_386 [material_27] | 1.38, 6.13, 2.99 | 341 | drop ceiling below steel or box out around the member |
| 35 | C4-1 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_1460/group_387 [material_27] | 0.9, 6.13, 2.99 | 341 | set slab / deck level to steel top or notch the finish |
| 36 | C4-1 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_1460/group_387 [material_27] | 0.9, 6.13, 2.99 | 341 | drop ceiling below steel or box out around the member |
| 37 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_181/group_392 [material_27] | 5.97, 6.15, 2.99 | 341 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 38 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_181/group_392 [material_27] | 5.97, 6.15, 2.99 | 341 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 39 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_181/group_394 [Aluminum_Anodized_Clear_4] | 4.93, 6.13, 2.99 | 341 | set slab / deck level to steel top or notch the finish |
| 40 | C4-2 (C4-1/c4-1) H-125x125x6.5x9 | glass: Component_181/group_394 [Glass_Window_Neutral] | 4.52, 6.13, 2.42 | 341 | move glass line / mullion or cope member: glass must clear steel by 25 mm |
| 41 | C4-3 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_181/group_392 [material_27] | 6.62, 6.13, 2.99 | 341 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 42 | C4-3 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_181/group_392 [material_27] | 6.62, 6.13, 2.99 | 341 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 43 | C4-3 (C4-1/c4-1) H-125x125x6.5x9 | slab: Component_181/group_393 [material_27] | 7.1, 6.13, 2.99 | 341 | set slab / deck level to steel top or notch the finish |
| 44 | C4-3 (C4-1/c4-1) H-125x125x6.5x9 | ceiling: Component_181/group_393 [material_27] | 7.1, 6.13, 2.99 | 341 | drop ceiling below steel or box out around the member |
| 45 | XT3 (XT2/xt2) H-300x150x6.5x9 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 46 | XT3 (XT2/xt2) H-300x150x6.5x9 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 47 | XT4 (XT2/xt2) H-300x150x6.5x9 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 48 | XT4 (XT2/xt2) H-300x150x6.5x9 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 49 | XT5 (XT2/xt2) H-300x150x6.5x9 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 50 | XT5 (XT2/xt2) H-300x150x6.5x9 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 51 | XT6 (XT2/xt2) H-300x150x6.5x9 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 52 | XT6 (XT2/xt2) H-300x150x6.5x9 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 53 | XT7 (XT2/xt2) H-300x150x6.5x9 | ceiling: SketchUp/group_644 [material] | 18.73, 2.05, 7.04 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 54 | XT7 (XT2/xt2) H-300x150x6.5x9 | slab: SketchUp/group_644 [material_32] | 18.73, 2.05, 7.04 | 294 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 55 | MS1 (MS1/ms1) RHS-250x150x4.5 | slab: group_211/group_212 [material_28] | 9.23, 13.87, 0.59 | 253 | set slab / deck level to steel top or notch the finish |
| 56 | MS1 (MS1/ms1) RHS-250x150x4.5 | ceiling: group_211/group_212 [Concrete_Reflective_A01_2m_1] | 9.23, 13.87, 0.59 | 253 | drop ceiling below steel or box out around the member |
| 57 | DG18 (TB2/dg2) H-125x125x6.5x9 | slab: Component_368/group_549 [Aluminum_Anodized_Clear_4] | 28.43, 5.97, 3.82 | 228 | set slab / deck level to steel top or notch the finish |
| 58 | DG18 (TB2/dg2) H-125x125x6.5x9 | ceiling: Component_368/group_549 [Aluminum_Anodized_Clear_4] | 28.43, 5.97, 3.82 | 228 | drop ceiling below steel or box out around the member |
| 59 | RB1 (RB1/rb1) L-40x40x4 | ceiling: SketchUp/group_644 [material] | 8.57, 3.8, 6.89 | 216 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 60 | RB1 (RB1/rb1) L-40x40x4 | slab: SketchUp/group_644 [material_32] | 8.57, 3.8, 6.89 | 216 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |

Full list: `structure/out/clash.json`. Image: `structure/out/clash.png` (plan, red = hard, orange = soft).
