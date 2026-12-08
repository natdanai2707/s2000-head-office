# Option C structure: assumptions [ASSUMED]

Every value here is [ASSUMED] until Surf / the soil report / the licensed engineer confirms it. Steel items not listed are as the base design (`../ASSUMPTIONS.md`, S1..S5, L1..L12, D1, G1..G14).

| ID | Item | Value [ASSUMED] | Basis / note |
|---|---|---|---|
| C1 | Layout approval | `STOP1_C.md` layout self-approved (Surf, 8 Dec 2026: "do all the work, don't wait for me") | piers and C4 on truss nodes, C1 kept |
| C2 | Truss grid | 13 posts P12 = -1.75 + k x 2.567 (k 0..12) | from the C architecture (2F partitions on posts) |
| C3 | RC piers | blade 300 x 2110 at x 3.383 / 23.917 (grids 3 / 11), front chord bearing at y 0.15, top +3.19; pier 3 pinned, pier 11 slotted in x | moved 0.667 m from the base positions onto truss nodes |
| C4 | 2F live load | office 3.0 kPa; meeting room (x > 16.2) 4.0 kPa; stairs 4.0 kPa | Ministerial Regulation office 250 kg/m2, raised for C open plan |
| C5 | U stair | stringers C-150x50x20x3.2 each side, landing +2.04 on H-150x75 beams and RHS-100 posts, stair LL 4.0 kPa | architect shows plate treads only |
| C6 | Spiral stair | centre column PIPE-216.3x6 (architect 200 dia), outer helical band PL-1250x8 (sized from PL10), 20 RHS-100x50 tread carriers, landing beams to the south end frame | 1 kN point load + 4.0 kPa per tread |
| C7 | South end frame | X brace in y 0.15..4.65 + door post DP H-125 at y 4.65 (spiral door) | full X at the north end |
| C8 | Carports | south frames from y 7.55 (new frame = copy of y 11.80), purlins from y 7.25; north purlins from y 5.90 | architecture cut 8 Dec 2026 |
| R1 | Concrete | fc' 240 ksc (23.5 MPa) cylinder, 28 days, caps / piers / pedestals / ground beams; lean concrete 150 ksc 50 mm | |
| R2 | Reinforcement | SD40 (DB12-DB25, TIS 24), SR24 (RB6/RB9, TIS 20); fy 392 / 235 MPa | Thai stock sizes only |
| R3 | Cover | caps 75, piers / pedestals / ground beams 50 mm | soil contact |
| R4 | Piles | precast prestressed I-0.26x0.26 (driven), L 16 m, safe load 245 kN, uplift 50 kN, spacing 0.8 m, edge 0.3 m | no soil report: Hat Yai alluvium, typical I-0.26 values; confirm by 2 borings (20 m) + static load test 2 x Pa |
| R5 | Pile loads | service reactions S* + cap and pedestal weight; wind cases allowed 1.33 x safe load | |
| R6 | Cap level | top -0.3 m; pedestals up to the column base -0.03 grout | 1F slab +0.59 by others |
| R7 | Pads | stair posts / spiral foot on compacted fill under the 1F slab, qa 50 kPa, 0.25 thick | light loads only (< 35 kN) |
| R8 | Ground beams | 300 x 600, top -0.30, wall load 0.1 x 3 x 20 = 6 kN/m + self weight; tie pier caps to the back line | |
| R9 | Slab on grade | 1F slab, wing RC frames and the existing factory foundations are by others | not in this package |
| R10 | Design code | ACI 318-19 strength design (EIT practice), phi 0.9 flexure / 0.75 shear | |
