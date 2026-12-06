# Clash report: steel BIM vs architecture (SketchUp DAE)

Steel: 300 member pieces (profile envelope, shrunk 5 mm) + 533 connection plates. Architecture: 237,646 triangles (walls, glass, floors, ceilings, roofs of the DAE; steel-coloured items and the existing factory excluded). Test: separating axis, triangle vs oriented box.

**Result: 125 hard, 18 soft (< 20 mm), 290 expected (designed embedment).**

| Status | Arch type | Steel mark | Clashes |
|---|---|---|---|
| hard | wall | RF | 13 |
| hard | wall | CR5 | 8 |
| hard | wall | FJ | 7 |
| hard | ceiling | RB | 6 |
| hard | slab | RB | 6 |
| hard | slab | CR2 | 6 |
| hard | ceiling | CR2 | 6 |
| hard | wall | CR2 | 6 |
| hard | wall | XC | 5 |
| hard | ceiling | XC | 4 |
| hard | ceiling | C4 | 4 |
| hard | slab | C4 | 4 |
| hard | wall | BC2 | 3 |
| hard | slab | XC | 3 |
| hard | slab | RF | 3 |
| hard | ceiling | RF | 3 |
| hard | wall | CC1 | 3 |
| hard | wall | FP3 | 3 |
| hard | wall | XW | 2 |
| hard | slab | BC2 | 2 |
| hard | ceiling | BC2 | 2 |
| hard | wall | RB1 | 2 |
| hard | wall | C4 | 2 |
| hard | wall | TC2 | 1 |
| hard | wall | AE | 1 |
| hard | wall | G1 | 1 |
| hard | wall | SB | 1 |
| hard | wall | PU | 1 |
| hard | wall | TR | 1 |
| hard | slab | C1 | 1 |
| hard | ceiling | C1 | 1 |
| hard | slab | C2 | 1 |
| hard | ceiling | C2 | 1 |
| hard | slab | C3 | 1 |
| hard | ceiling | C3 | 1 |
| hard | slab | MS | 1 |
| hard | ceiling | MS | 1 |
| hard | glass | C4 | 1 |
| hard | ceiling | TR | 1 |
| hard | slab | AE | 1 |
| hard | ceiling | AE | 1 |
| hard | wall | PM | 1 |
| hard | wall | CR7 | 1 |
| hard | slab | PM | 1 |
| hard | glass | RB1 | 1 |
| soft | wall | CR9 | 6 |
| soft | wall | KN | 6 |
| soft | wall | C4 | 2 |
| soft | wall | SB | 1 |
| soft | wall | CR6 | 1 |
| soft | wall | CC1 | 1 |
| soft | wall | CR3 | 1 |
| expected | wall | RJ | 68 |
| expected | wall | FP2 | 42 |
| expected | wall | RB1 | 26 |
| expected | wall | FP3 | 16 |
| expected | wall | HG3 | 14 |
| expected | wall | AB | 13 |
| expected | wall | RB | 12 |
| expected | slab | AD | 7 |
| expected | slab | FP3 | 7 |
| expected | ceiling | BP2 | 6 |
| expected | slab | C4 | 5 |
| expected | ceiling | C4 | 5 |
| expected | wall | BP2 | 5 |
| expected | slab | KC | 5 |
| expected | ceiling | KC | 5 |
| expected | wall | BP1 | 5 |
| expected | wall | AE | 5 |
| expected | ceiling | AP | 4 |
| expected | wall | AD | 4 |
| expected | wall | AD1 | 4 |
| expected | slab | BP2 | 4 |
| expected | ceiling | AD | 3 |
| expected | slab | AP | 3 |
| expected | slab | AB | 3 |
| expected | ceiling | FP3 | 3 |
| expected | wall | FP4 | 3 |
| expected | wall | C4 | 3 |
| expected | slab | AD1 | 3 |
| expected | ceiling | AD1 | 3 |
| expected | wall | SS1 | 2 |
| expected | slab | AE | 1 |
| expected | wall | CC1 | 1 |

## Hard and soft clashes (worst 60)

| # | Steel | Architecture | x, y, z (m) | Penetration (mm) | Proposed fix |
|---|---|---|---|---|---|
| 1 | TC2-1 (TB2/tc2-2) BU:350x250x4.5x9 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.34, 6.35, 7.01 | 6990 | adjust architectural element or member position |
| 2 | BC2-1 (TB1/bc2-1) BU:350x250x4.5x9 | wall: Component_181/group_392 [material_27] | 5.97, 6.13, 3.19 | 5945 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 3 | BC2-1 (TB1/bc2-1) BU:350x250x4.5x9 | wall: Component_1460/group_386 [material_27] | 2.02, 6.13, 3.19 | 5845 | adjust architectural element or member position |
| 4 | FJ2 (FJ1/fj1) BU:300x125x4.5x9 | wall: group_211/group_230 [material_27] | 3.39, 3.71, 2.59 | 2302 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 5 | FJ3 (FJ1/fj1) BU:300x125x4.5x9 | wall: group_211/group_230 [material_27] | 3.39, 3.71, 2.59 | 2302 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 6 | FJ4 (FJ1/fj1) BU:300x125x4.5x9 | wall: group_211/group_230 [material_27] | 4.89, 4.01, 2.59 | 2302 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 7 | FJ5 (FJ1/fj1) BU:300x125x4.5x9 | wall: group_211/group_230 [material_27] | 5.32, 3.71, 2.59 | 2302 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 8 | FJ6 (FJ1/fj1) BU:300x125x4.5x9 | wall: group_211/group_230 [material_27] | 5.32, 3.71, 2.59 | 2302 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 9 | FJ6 (FJ1/fj1) BU:300x125x4.5x9 | wall: instance_1924/Component_291 [Whoite_plastic] | 7.0, 2.86, 3.39 | 2247 | wall finish to wrap the truss member (dry lining both sides) |
| 10 | AE1 (AN1/ae1) BU:175x75x4.5x6 | wall: group_211/group_216 [material_27] | 19.37, 9.88, 3.22 | 2045 | adjust architectural element or member position |
| 11 | G1-2 (G1-1/g1-1) BU:650x175x4.5x6 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 18.77, 8.04, 5.23 | 1896 | adjust architectural element or member position |
| 12 | SB3 (SB1/sb1) RHS-50x50x3.2 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 19.12, 8.05, 5.09 | 1896 | adjust architectural element or member position |
| 13 | PU8 (PU1/pu1) C-100x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.38, 7.34, 6.11 | 1896 | adjust architectural element or member position |
| 14 | BC2-1 (TB1/bc2-1) BU:350x250x4.5x9 | wall: group_211/group_230 [material_27] | 3.31, 5.24, 2.23 | 1895 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 15 | XW18 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1856 | adjust architectural element or member position |
| 16 | XW17 (XW4/xw4) L-40x40x4 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1853 | adjust architectural element or member position |
| 17 | RF1 (RF1/rf1) RHS-150x75x3.2 | wall: instance_2104/Component_293 [cable] | 15.9, 14.83, 6.75 | 1552 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 18 | RF5 (RF1/rf1) RHS-150x75x3.2 | wall: instance_2039/Component_293 [cable] | 15.9, 19.18, 6.75 | 1552 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 19 | RF7 (RF1/rf1) RHS-150x75x3.2 | wall: instance_2105/Component_293 [cable] | 15.9, 10.48, 6.75 | 1546 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 20 | RF7 (RF1/rf1) RHS-150x75x3.2 | wall: instance_2105/Component_293 [Metal1] | 15.9, 10.48, 7.16 | 1475 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 21 | RF1 (RF1/rf1) RHS-150x75x3.2 | wall: instance_2104/Component_293 [Metal1] | 15.9, 14.83, 7.16 | 1460 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 22 | RF5 (RF1/rf1) RHS-150x75x3.2 | wall: instance_2039/Component_293 [Metal1] | 15.9, 19.18, 7.16 | 1460 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 23 | XC2 (XC1/xc1) RHS-50x50x3.2 | wall: group_426/group_520 [Aluminum_Brushed_5cm_4] | 23.25, 4.6, 6.09 | 1456 | adjust architectural element or member position |
| 24 | RF2 (RF2/rf2) RHS-150x75x3.2 | wall: instance_2035/Component_293 [Metal1] | 10.9, 14.83, 6.75 | 1062 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 25 | RF2 (RF2/rf2) RHS-150x75x3.2 | wall: instance_2035/Component_293 [cable] | 10.9, 14.83, 6.75 | 1062 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 26 | RF6 (RF2/rf2) RHS-150x75x3.2 | wall: instance_2038/Component_293 [Metal1] | 10.9, 19.18, 6.75 | 1062 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 27 | RF6 (RF2/rf2) RHS-150x75x3.2 | wall: instance_2038/Component_293 [cable] | 10.9, 19.18, 6.75 | 1062 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 28 | RF8 (RF2/rf2) RHS-150x75x3.2 | wall: instance_2020/Component_293 [Metal1] | 10.9, 10.48, 6.75 | 1061 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 29 | RF8 (RF2/rf2) RHS-150x75x3.2 | wall: instance_2020/Component_293 [cable] | 10.9, 10.48, 6.75 | 1061 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 30 | FJ15 (FJ1/fj1) BU:300x125x4.5x9 | wall: instance_1952/Component_291 [Whoite_plastic] | 18.88, 4.9, 3.39 | 921 | wall finish to wrap the truss member (dry lining both sides) |
| 31 | XC1 (XC1/xc1) RHS-50x50x3.2 | slab: SketchUp/group_645 [Metal_Pattern_B_bmp_5cm] | 19.23, 5.03, 6.28 | 720 | set slab / deck level to steel top or notch the finish |
| 32 | XC1 (XC1/xc1) RHS-50x50x3.2 | ceiling: SketchUp/group_644 [material_26] | 18.73, 4.3, 6.29 | 710 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 33 | XC1 (XC1/xc1) RHS-50x50x3.2 | slab: SketchUp/group_644 [material] | 18.73, 4.3, 6.29 | 710 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 34 | XC1 (XC1/xc1) RHS-50x50x3.2 | ceiling: SketchUp/group_645 [Metal_Pattern_B_bmp_5cm] | 19.23, 5.03, 6.29 | 710 | drop ceiling below steel or box out around the member |
| 35 | XC2 (XC1/xc1) RHS-50x50x3.2 | ceiling: group_426/group_520 [Aluminum_Brushed_5cm_4] | 23.3, 5.03, 6.29 | 710 | drop ceiling below steel or box out around the member |
| 36 | XC2 (XC1/xc1) RHS-50x50x3.2 | ceiling: SketchUp/group_644 [material_26] | 18.73, 4.3, 6.29 | 710 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 37 | XC2 (XC1/xc1) RHS-50x50x3.2 | slab: SketchUp/group_644 [material] | 18.73, 4.3, 6.29 | 710 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 38 | XC1 (XC1/xc1) RHS-50x50x3.2 | wall: SketchUp/group_644 [material] | 13.65, 5.71, 6.8 | 505 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 39 | XC1 (XC1/xc1) RHS-50x50x3.2 | wall: SketchUp/group_644 [Aluminum_Brushed_5cm_3] | 13.65, 5.71, 6.8 | 505 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 40 | XC2 (XC1/xc1) RHS-50x50x3.2 | wall: SketchUp/group_644 [material] | 16.19, 5.71, 6.84 | 505 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 41 | XC2 (XC1/xc1) RHS-50x50x3.2 | wall: SketchUp/group_644 [Aluminum_Brushed_5cm_3] | 16.19, 5.71, 6.84 | 505 | bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel |
| 42 | TR2 (TR1/tr1) C-100x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.35, 6.76, 7.06 | 421 | adjust architectural element or member position |
| 43 | C1-2 (C1-1/c1-1) BU:275x125x6x9 | slab: SketchUp/group_648 [Concrete_Reflective_A01_2m_1] | 16.85, 6.01, 0.94 | 349 | set slab / deck level to steel top or notch the finish |
| 44 | C1-2 (C1-1/c1-1) BU:275x125x6x9 | ceiling: SketchUp/group_648 [material] | 16.85, 6.01, 0.94 | 349 | drop ceiling below steel or box out around the member |
| 45 | C2-1 (C2-1/c2-1) BU:275x125x6x9 | slab: SketchUp/group_649 [material_27] | 17.97, 16.52, 3.19 | 341 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 46 | C2-1 (C2-1/c2-1) BU:275x125x6x9 | ceiling: SketchUp/group_649 [material_27] | 17.97, 16.52, 3.19 | 341 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 47 | C3-2 (C3-1/c3-1) RHS-75x75x3.2 | slab: group_211/group_273 [material_27] | 17.5, 23.27, 3.19 | 341 | set slab / deck level to steel top or notch the finish |
| 48 | C3-2 (C3-1/c3-1) RHS-75x75x3.2 | ceiling: group_211/group_273 [material_27] | 17.5, 23.27, 3.19 | 341 | drop ceiling below steel or box out around the member |
| 49 | C4-2 (C4-1/c4-1) BU:125x150x4.5x8 | ceiling: Component_181/group_394 [Aluminum_Anodized_Clear_4] | 4.57, 6.15, 2.94 | 291 | drop ceiling below steel or box out around the member |
| 50 | MS1 (MS1/ms1) RHS-250x150x4.5 | slab: group_211/group_212 [material_28] | 9.23, 13.87, 0.59 | 253 | set slab / deck level to steel top or notch the finish |
| 51 | MS1 (MS1/ms1) RHS-250x150x4.5 | ceiling: group_211/group_212 [Concrete_Reflective_A01_2m_1] | 9.23, 13.87, 0.59 | 253 | drop ceiling below steel or box out around the member |
| 52 | C4-1 (C4-1/c4-1) BU:125x150x4.5x8 | slab: Component_1460/group_386 [material_27] | 1.38, 6.13, 2.99 | 241 | set slab / deck level to steel top or notch the finish |
| 53 | C4-1 (C4-1/c4-1) BU:125x150x4.5x8 | ceiling: Component_1460/group_386 [material_27] | 1.38, 6.13, 2.99 | 241 | drop ceiling below steel or box out around the member |
| 54 | C4-2 (C4-1/c4-1) BU:125x150x4.5x8 | slab: Component_181/group_392 [material_27] | 5.97, 6.15, 2.99 | 241 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 55 | C4-2 (C4-1/c4-1) BU:125x150x4.5x8 | ceiling: Component_181/group_392 [material_27] | 5.97, 6.15, 2.99 | 241 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 56 | C4-2 (C4-1/c4-1) BU:125x150x4.5x8 | slab: Component_181/group_394 [Aluminum_Anodized_Clear_4] | 4.93, 6.13, 2.99 | 241 | set slab / deck level to steel top or notch the finish |
| 57 | C4-2 (C4-1/c4-1) BU:125x150x4.5x8 | glass: Component_181/group_394 [Glass_Window_Neutral] | 4.52, 6.13, 2.42 | 241 | move glass line / mullion or cope member: glass must clear steel by 25 mm |
| 58 | C4-3 (C4-1/c4-1) BU:125x150x4.5x8 | slab: Component_181/group_392 [material_27] | 6.62, 6.13, 2.99 | 241 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 59 | C4-3 (C4-1/c4-1) BU:125x150x4.5x8 | ceiling: Component_181/group_392 [material_27] | 6.62, 6.13, 2.99 | 241 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 60 | RF9 (RF3/rf3) BU:300x75x4.5x8 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.35, 6.76, 7.06 | 218 | adjust architectural element or member position |

Full list: `structure/out/clash.json`. Image: `structure/out/clash.png` (plan, red = hard, orange = soft).
