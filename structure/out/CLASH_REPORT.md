# Clash report: steel BIM vs architecture (SketchUp DAE)

Steel: 273 member pieces (profile envelope, shrunk 5 mm) + 624 connection plates. Architecture: 237,646 triangles (walls, glass, floors, ceilings, roofs of the DAE; steel-coloured items and the existing factory excluded). Test: separating axis, triangle vs oriented box.

**Result: 222 hard, 102 soft (< 20 mm), 158 expected (designed embedment).**

| Status | Arch type | Steel mark | Clashes |
|---|---|---|---|
| hard | wall | RF | 25 |
| hard | slab | RF | 12 |
| hard | ceiling | RF | 12 |
| hard | ceiling | FP2 | 12 |
| hard | slab | FP2 | 12 |
| hard | wall | DG | 9 |
| hard | slab | DG | 8 |
| hard | ceiling | DG | 8 |
| hard | wall | CR5 | 8 |
| hard | wall | RB | 8 |
| hard | slab | CR2 | 6 |
| hard | ceiling | CR2 | 6 |
| hard | wall | CR2 | 6 |
| hard | ceiling | RJ | 6 |
| hard | slab | RJ | 6 |
| hard | ceiling | XT | 5 |
| hard | slab | XT | 5 |
| hard | slab | TN1 | 5 |
| hard | ceiling | TN1 | 5 |
| hard | ceiling | RB | 4 |
| hard | slab | RB | 4 |
| hard | wall | RJ | 4 |
| hard | wall | BC2 | 3 |
| hard | wall | FJ | 2 |
| hard | wall | SB | 2 |
| hard | wall | XW | 2 |
| hard | slab | PS | 2 |
| hard | ceiling | PS | 2 |
| hard | slab | BC2 | 2 |
| hard | ceiling | BC2 | 2 |
| hard | wall | CR6 | 2 |
| hard | wall | EP1 | 2 |
| hard | slab | FJ | 2 |
| hard | ceiling | FJ | 2 |
| hard | wall | TN1 | 2 |
| hard | wall | TC2 | 1 |
| hard | wall | XB | 1 |
| hard | wall | G1 | 1 |
| hard | wall | AE | 1 |
| hard | wall | PU | 1 |
| hard | glass | DG | 1 |
| hard | wall | TR | 1 |
| hard | slab | C1 | 1 |
| hard | ceiling | C1 | 1 |
| hard | slab | MS | 1 |
| hard | ceiling | MS | 1 |
| hard | ceiling | TR | 1 |
| hard | slab | AE | 1 |
| hard | ceiling | AE | 1 |
| hard | wall | CR7 | 1 |
| hard | wall | PM | 1 |
| hard | wall | PS | 1 |
| hard | wall | SP1 | 1 |
| hard | wall | FP1 | 1 |
| soft | wall | EP2 | 28 |
| soft | ceiling | EP2 | 14 |
| soft | slab | EP2 | 14 |
| soft | wall | XT | 10 |
| soft | wall | TN1 | 9 |
| soft | slab | CR6 | 5 |
| soft | ceiling | CR6 | 5 |
| soft | wall | FP2 | 4 |
| soft | wall | EP1 | 2 |
| soft | wall | CR6 | 2 |
| soft | slab | EP1 | 2 |
| soft | ceiling | EP1 | 2 |
| soft | wall | PS | 1 |
| soft | slab | TC2 | 1 |
| soft | slab | PM | 1 |
| soft | ceiling | PM | 1 |
| soft | wall | CR3 | 1 |
| expected | wall | BP2 | 25 |
| expected | ceiling | BP2 | 19 |
| expected | slab | KC | 15 |
| expected | ceiling | KC | 15 |
| expected | wall | AB | 11 |
| expected | slab | BP2 | 10 |
| expected | wall | BP3 | 8 |
| expected | wall | RC | 8 |
| expected | slab | AB | 7 |
| expected | wall | EP3 | 6 |
| expected | wall | AE | 5 |
| expected | slab | RC | 4 |
| expected | ceiling | RC | 4 |
| expected | ceiling | AP | 4 |
| expected | slab | AP | 3 |
| expected | wall | PB1 | 2 |
| expected | wall | SS1 | 2 |
| expected | slab | FP3 | 2 |
| expected | wall | BP1 | 2 |
| expected | wall | C3 | 2 |
| expected | slab | AE | 1 |
| expected | wall | FP3 | 1 |
| expected | slab | EP3 | 1 |
| expected | wall | C2 | 1 |

## Hard and soft clashes (worst 60)

| # | Steel | Architecture | x, y, z (m) | Penetration (mm) | Proposed fix |
|---|---|---|---|---|---|
| 1 | TC2-1 (TB2/tc2-2) H-390x300x10x16 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.35, 6.42, 7.0 | 6990 | adjust architectural element or member position |
| 2 | BC2-1 (TB1/bc2-1) H-390x300x10x16 | wall: Component_181/group_392 [material_27] | 5.97, 6.13, 3.19 | 5945 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 3 | BC2-1 (TB1/bc2-1) H-390x300x10x16 | wall: Component_1460/group_386 [material_27] | 2.02, 6.13, 3.19 | 5845 | adjust architectural element or member position |
| 4 | XB2 (XB2/xb2) H-400x200x8x13 | wall: group_211/group_230 [material_27] | 4.89, 4.01, 2.59 | 2247 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 5 | G1-2 (G1-1/g1-1) H-250x125x6x9 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 18.77, 8.04, 5.23 | 2046 | adjust architectural element or member position |
| 6 | AE1 (AN1/ae1) H-150x75x5x7 | wall: group_211/group_216 [material_27] | 19.37, 9.88, 3.22 | 2045 | adjust architectural element or member position |
| 7 | FJ6 (FJ1/fj1) H-300x150x6.5x9 | wall: group_211/group_230 [material_27] | 7.9, 4.94, 2.59 | 2030 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 8 | SB3 (SB1/sb1) RHS-100x100x3.2 | wall: group_426/group_526 [Aluminum_Brushed_5cm_4] | 19.12, 8.05, 5.09 | 1896 | adjust architectural element or member position |
| 9 | PU8 (PU1/pu1) C-125x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.38, 7.34, 6.11 | 1896 | adjust architectural element or member position |
| 10 | BC2-1 (TB1/bc2-1) H-390x300x10x16 | wall: group_211/group_230 [material_27] | 3.31, 5.24, 2.23 | 1895 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 11 | XW18 (XW4/xw4) L-50x50x5 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.33, 8.1, 6.19 | 1859 | adjust architectural element or member position |
| 12 | XW17 (XW4/xw4) L-50x50x5 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.35, 8.1, 5.69 | 1856 | adjust architectural element or member position |
| 13 | FJ3 (FJ1/fj1) H-300x150x6.5x9 | wall: group_211/group_230 [material_27] | 1.38, 5.05, 2.59 | 1730 | wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord |
| 14 | RF1 (RF1/rf1) RHS-250x150x6 | wall: instance_2104/Component_293 [cable] | 15.9, 14.83, 6.75 | 1567 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 15 | RF5 (RF1/rf1) RHS-250x150x6 | wall: instance_2039/Component_293 [cable] | 15.9, 19.18, 6.75 | 1567 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 16 | RF7 (RF1/rf1) RHS-250x150x6 | wall: instance_2105/Component_293 [cable] | 15.9, 10.48, 6.75 | 1561 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 17 | RF7 (RF1/rf1) RHS-250x150x6 | wall: instance_2105/Component_293 [Metal1] | 15.9, 10.48, 7.16 | 1495 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 18 | RF1 (RF1/rf1) RHS-250x150x6 | wall: instance_2104/Component_293 [Metal1] | 15.9, 14.83, 7.16 | 1480 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 19 | RF5 (RF1/rf1) RHS-250x150x6 | wall: instance_2039/Component_293 [Metal1] | 15.9, 19.18, 7.16 | 1480 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 20 | RF2 (RF2/rf2) RHS-250x150x6 | wall: instance_2035/Component_293 [cable] | 10.9, 14.83, 6.75 | 1078 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 21 | RF6 (RF2/rf2) RHS-250x150x6 | wall: instance_2038/Component_293 [cable] | 10.9, 19.18, 6.75 | 1078 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 22 | RF8 (RF2/rf2) RHS-250x150x6 | wall: instance_2020/Component_293 [cable] | 10.9, 10.48, 6.75 | 1078 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 23 | RF8 (RF2/rf2) RHS-250x150x6 | wall: instance_2020/Component_293 [Metal1] | 10.9, 10.48, 7.16 | 1027 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 24 | RF2 (RF2/rf2) RHS-250x150x6 | wall: instance_2035/Component_293 [Metal1] | 10.9, 14.83, 7.16 | 1026 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 25 | RF6 (RF2/rf2) RHS-250x150x6 | wall: instance_2038/Component_293 [Metal1] | 10.9, 19.18, 7.16 | 1026 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 26 | DG18 (TB2/dg2) H-250x250x9x14 | glass: Component_368/group_550 [Glass_Window_Neutral] | 28.28, 5.95, 4.81 | 978 | move glass line / mullion or cope member: glass must clear steel by 25 mm |
| 27 | DG18 (TB2/dg2) H-250x250x9x14 | wall: instance_1752/Component_1584 [Aluminum_Anodized_Clear_4] | 27.97, 5.97, 5.29 | 978 | wall finish to wrap the truss member (dry lining both sides) |
| 28 | DG15 (TB2/dg2) H-250x250x9x14 | slab: Component_1583/group_542 [__Color_M07_1] | 19.9, 6.13, 5.89 | 964 | set slab / deck level to steel top or notch the finish |
| 29 | DG15 (TB2/dg2) H-250x250x9x14 | ceiling: Component_1583/group_542 [__Color_M07_1] | 19.9, 6.13, 5.89 | 964 | drop ceiling below steel or box out around the member |
| 30 | PS8 (TB2/ps1) H-200x200x8x12 | slab: Component_1583/group_542 [__Color_M07_1] | 20.09, 6.14, 5.88 | 896 | set slab / deck level to steel top or notch the finish |
| 31 | PS8 (TB2/ps1) H-200x200x8x12 | ceiling: Component_1583/group_542 [__Color_M07_1] | 20.09, 6.14, 5.88 | 896 | drop ceiling below steel or box out around the member |
| 32 | TR2 (TR1/tr1) C-150x50x20x3.2 | wall: group_426/group_529 [Aluminum_Brushed_5cm_4] | 17.35, 6.76, 7.06 | 423 | adjust architectural element or member position |
| 33 | XT3 (XT2/xt2) H-350x175x7x11 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 34 | XT3 (XT2/xt2) H-350x175x7x11 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 35 | XT4 (XT2/xt2) H-350x175x7x11 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 36 | XT4 (XT2/xt2) H-350x175x7x11 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 37 | XT5 (XT2/xt2) H-350x175x7x11 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 38 | XT5 (XT2/xt2) H-350x175x7x11 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 39 | XT6 (XT2/xt2) H-350x175x7x11 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 40 | XT6 (XT2/xt2) H-350x175x7x11 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 41 | XT7 (XT2/xt2) H-350x175x7x11 | ceiling: SketchUp/group_644 [material] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 42 | XT7 (XT2/xt2) H-350x175x7x11 | slab: SketchUp/group_644 [material_32] | 13.65, 2.93, 6.96 | 369 | bar roof slopes +6.29..+7.19 inside the ring: architect to confirm roof build-up; set RJ on sloping seats (or flat roof at +7.19 with tapered insulation) |
| 43 | C1-2 (C1-1/c1-1) H-300x300x10x15 | slab: SketchUp/group_648 [Concrete_Reflective_A01_2m_1] | 16.85, 6.01, 0.94 | 349 | set slab / deck level to steel top or notch the finish |
| 44 | C1-2 (C1-1/c1-1) H-300x300x10x15 | ceiling: SketchUp/group_648 [material] | 16.85, 6.01, 0.94 | 349 | drop ceiling below steel or box out around the member |
| 45 | DG18 (TB2/dg2) H-250x250x9x14 | slab: instance_1755/Component_334 [Aluminum_Anodized_Clear_4] | 28.42, 5.95, 3.87 | 322 | set slab / deck level to steel top or notch the finish |
| 46 | DG18 (TB2/dg2) H-250x250x9x14 | ceiling: instance_1755/Component_334 [Aluminum_Anodized_Clear_4] | 28.42, 5.95, 3.87 | 322 | drop ceiling below steel or box out around the member |
| 47 | MS1 (MS1/ms1) RHS-300x100x9 | slab: group_211/group_212 [material_28] | 9.23, 13.87, 0.59 | 275 | set slab / deck level to steel top or notch the finish |
| 48 | MS1 (MS1/ms1) RHS-300x100x9 | ceiling: group_211/group_212 [Concrete_Reflective_A01_2m_1] | 9.23, 13.87, 0.59 | 275 | drop ceiling below steel or box out around the member |
| 49 | DG18 (TB2/dg2) H-250x250x9x14 | slab: Component_368/group_549 [Aluminum_Anodized_Clear_4] | 28.42, 5.95, 3.82 | 272 | set slab / deck level to steel top or notch the finish |
| 50 | DG18 (TB2/dg2) H-250x250x9x14 | ceiling: Component_368/group_549 [Aluminum_Anodized_Clear_4] | 28.42, 5.95, 3.82 | 272 | drop ceiling below steel or box out around the member |
| 51 | RF1 (RF1/rf1) RHS-250x150x6 | slab: instance_2104/Component_293 [Metal1] | 15.9, 14.83, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 52 | RF1 (RF1/rf1) RHS-250x150x6 | ceiling: instance_2104/Component_293 [Metal1] | 15.9, 14.83, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 53 | RF2 (RF2/rf2) RHS-250x150x6 | slab: instance_2035/Component_293 [Metal1] | 10.9, 14.83, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 54 | RF2 (RF2/rf2) RHS-250x150x6 | ceiling: instance_2035/Component_293 [Metal1] | 10.9, 14.83, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 55 | RF5 (RF1/rf1) RHS-250x150x6 | slab: instance_2039/Component_293 [Metal1] | 15.9, 19.18, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 56 | RF5 (RF1/rf1) RHS-250x150x6 | ceiling: instance_2039/Component_293 [Metal1] | 15.9, 19.18, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 57 | RF6 (RF2/rf2) RHS-250x150x6 | slab: instance_2038/Component_293 [Metal1] | 10.9, 19.18, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 58 | RF6 (RF2/rf2) RHS-250x150x6 | ceiling: instance_2038/Component_293 [Metal1] | 10.9, 19.18, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 59 | RF7 (RF1/rf1) RHS-250x150x6 | slab: instance_2105/Component_293 [Metal1] | 15.9, 10.48, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |
| 60 | RF7 (RF1/rf1) RHS-250x150x6 | ceiling: instance_2105/Component_293 [Metal1] | 15.9, 10.48, 7.22 | 247 | light fitting / cable tray: hang below the steel (MEP coordination) |

Full list: `structure/out/clash.json`. Image: `structure/out/clash.png` (plan, red = hard, orange = soft).
