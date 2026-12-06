# S-2000 Head Office: steel calculation report (Phase 3, redesign-light)

## Member groups

| Group | STOP 1 | Final | u max | defl | governing |
|---|---|---|---|---|---|
| RF-S | RHS-150x100x4.5 | BU:300x75x4.5x8 | 0.89 | 0.95 | H1-1b (C) / 1.2D+1.6Lr |
| KP | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.89 | 0.70 | H1-1b (C) / 1.2D+1.6Lr |
| KF | RHS-200x100x3.2 | CEL:H-175x90x5x8:1.4:0.7:1.5 | 0.88 | 0.93 | DG31 tee T + Vierendeel / 1.2D+W(down)+0.5Lr |
| FJ | H-250x125x6x9 | BU:300x125x4.5x9 | 0.88 | 0.72 | H1-1b (T) / U2 1.2D+1.6L+0.5Lr (ends) |
| EB | H-400x200x8x13 | BU:150x125x4.5x6 | 0.88 | 0.14 | H1-1b (C) / 1.2D+1.6Lr |
| B4 | H-200x200x8x12 | BU:200x100x4.5x9 | 0.87 | 0.43 | H1-1b (C) / 1.4D |
| G1 | H-200x100x5.5x8 | BU:650x175x4.5x6 | 0.87 | 0.35 | H1-1b (C) / 1.2D+1.6Lr+L |
| RF-P | RHS-150x100x4.5 | RHS-150x75x3.2 | 0.84 | 0.63 | H1-1b (T) / 1.2D+1.6Lr |
| C3 | H-150x150x7x10 | RHS-75x75x3.2 | 0.83 | 0.00 | H1-1a (C) / 1.2D+1.6Lr |
| SB | RHS-100x100x3.2 | RHS-50x50x3.2 | 0.82 | 0.20 | H1-1b (C) / 0.9D+W |
| CP | RHS-150x100x4.5 | BU:225x150x4.5x6 | 0.80 | 0.63 | H1-1b (C) / 1.2D+1.6Lr (+EB bracket) |
| RJ | H-100x100x6x8 | BU:100x100x4.5x8 | 0.78 | 0.87 | H1-1a (C) / U3 1.2D+1.6Lr+L |
| PU | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.78 | 0.90 | H1-1b (C) / 1.2D+1.6Lr+L |
| AB | H-200x100x5.5x8 | BU:125x75x4.5x6 | 0.77 | 0.00 | H1-1b (C) / U2 1.2D+1.6L+0.5Lr (ends) |
| RING | H-390x300x10x16 | BU:350x250x4.5x9 | 0.76 | 0.21 | H1-1b (C) / U2 1.2D+1.6L+0.5Lr (all) |
| MS | RHS-300x100x9 | RHS-250x150x4.5 | 0.75 | 0.41 | H3 flexure + torsion / 1.2D+1.6L |
| DG-F | H-200x200x8x12 | RHS-175x175x4.5 | 0.69 | 0.11 | H1-1a (C) / U2 1.2D+1.6L+0.5Lr (all) |
| KK | RHS-100x100x3.2 | RHS-150x50x3.2 | 0.68 | 0.93 | D2/E3 axial (pinned brace) / 1.2D+W(down)+0.5Lr |
| C12 | H-300x300x10x15 | BU:275x125x6x9 | 0.62 | 0.11 | H1-1a (C) / U2 1.2D+1.6L+0.5Lr (all) |
| DG-B | H-200x200x8x12 | BU:250x100x4.5x9 | 0.57 | 0.03 | H1-1b (T) / U2 1.2D+1.6L+0.5Lr (mid) |
| CP-R | RHS-150x100x4.5 | RHS-100x50x3.2 | 0.56 | 0.02 | H1-1b (C) / 0.9D+W |
| KC | RHS-150x150x4.5 | BU:300x175x4.5x8 | 0.54 | 0.93 | H1-1b (C) / 1.2D+W(down)+0.5Lr |
| MP | PIPE-114.3x4.5 | PIPE-89.1x3.2 | 0.50 | 0.36 | H1-1a (C) / 1.2D+1.6L |
| C4 | H-150x150x7x10 | BU:125x150x4.5x8 | 0.49 | 0.11 | H1-1a (C) / U2 1.2D+1.6L+0.5Lr (ends) |
| XC | RHS-100x50x3.2 | RHS-50x50x3.2 | 0.48 | 0.00 | D3 tension (U 0.6) / U4 1.2D+W+L+0.5Lr (+y) |
| KN | RHS-100x100x3.2 | RHS-75x45x3.2 | 0.45 | 0.63 | D2/E3 axial (pinned brace) / 1.2D+1.6Lr |
| EC | H-150x150x7x10 | PIPE-114.3x3.2 | 0.45 | 0.00 | H1-1a (C) / 1.2D+1.6Lr |
| PM-B | H-300x300x10x15 | RHS-250x150x6 | 0.43 | 0.11 | H1-1b (C) / U2 1.2D+1.6L+0.5Lr (all) |
| IC | H-150x150x7x10 | RHS-150x50x3.2 | 0.42 | 0.03 | H1-1b (C) / U2 1.2D+1.6L+0.5Lr (all) |
| PS-B | H-200x200x8x12 | BU:250x150x4.5x6 | 0.41 | 0.03 | H1-1a (C) / U2 1.2D+1.6L+0.5Lr (ends) |
| AP | RHS-100x100x4.5 | RHS-50x50x3.2 | 0.37 | 0.00 | H1-1a (C) / U3 1.2D+1.6Lr+L |
| V-F | H-300x300x10x15 | BU:250x175x4.5x6 | 0.36 | 0.11 | H1-1b (C) / U2 1.2D+1.6L+0.5Lr (mid) |
| XR | L-50x50x5 | L-40x40x4 | 0.32 | 0.00 | D3 tension (U 0.6) / W |
| PB | H-125x125x6.5x9 | RHS-125x75x3.2 | 0.30 | 0.00 | H1-1b (C) / U2 1.2D+1.6L+0.5Lr (mid) |
| RB | L-65x65x6 | L-50x50x4 | 0.25 | 0.00 | D3 tension (U 0.6) / U2 1.2D+1.6L+0.5Lr (all) |
| EV | L-65x65x6 | L-40x40x4 | 0.21 | 0.00 | D3 tension (U 0.6) / U4 1.2D+W+L+0.5Lr (-y) |
| DB | H-100x100x6x8 | RHS-125x75x3.2 | 0.21 | 0.00 | H1-1b (T) / U2 1.2D+1.6L+0.5Lr (all) |
| PV | H-150x150x7x10 | RHS-200x100x3.2 | 0.17 | 0.03 | H1-1b (C) / U2 1.2D+1.6L+0.5Lr (all) |
| XW | L-50x50x5 | L-40x40x4 | 0.17 | 0.00 | D3 tension (U 0.6) / W |
| SO | PL-1470x6 | PL-1470x4.5 | 0.17 | 0.08 | F11 plate flexure (helical beam x1.3) / 1.2D+1.6L |
| SI | PL-1270x6 | PL-1270x4.5 | 0.17 | 0.08 | F11 plate flexure (helical beam x1.3) / 1.2D+1.6L |
| AE | H-150x75x5x7 | BU:175x75x4.5x6 | 0.17 | 0.00 | H1-1b (C) / U4 1.2D+W+L+0.5Lr (-y) |
| AD | L-65x65x6 | RHS-100x100x4.5 | 0.12 | 0.25 | D3 tension (U 0.6) / U2 1.2D+1.6L+0.5Lr (ends) |
| TR | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.11 | 0.05 | H1-1b (C) / 1.2D+1.6Lr+L |
| RU | C-150x50x20x3.2 | C-150x50x20x3.2 | 0.06 | 0.02 | H1-1b (C) / 1.2D+1.6Lr+L |
| HG | RHS-100x100x4.5 | RHS-50x50x3.2 | 0.03 | 0.00 | H1-1b (T) / U3 1.2D+1.6Lr+L |

## Top 5 utilisation

| # | Member | Section | Grid | u | Check | Combination |
|---|---|---|---|---|---|---|
| 1 | RF9 | BU:300x75x4.5x8 | 13.64/B | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 2 | RF10 | BU:300x75x4.5x8 | 5/B | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 3 | RF11 | BU:300x75x4.5x8 | 13.64/H | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 4 | RF12 | BU:300x75x4.5x8 | 5/H | 0.89 | H1-1b (C) | 1.2D+1.6Lr |
| 5 | RF13 | BU:300x75x4.5x8 | 13.64/G | 0.89 | H1-1b (C) | 1.2D+1.6Lr |

## Deflections

| Check | value mm | limit mm | ratio |
|---|---|---|---|
| simple rafter ridge (L 7.72) | 30.5 | 32.2 | 0.95 |
| carport cantilever tip (L 4.48) S D+Lr | 46.1 | 49.8 | 0.93 |
| purlin PU total (L 4.80) | 24.1 | 26.7 | 0.90 |
| roof joist 5.90 mid S1 D+L (all) | 21.4 | 24.6 | 0.87 |
| floor joist 5.90 mid S1 D+L (all) | 17.8 | 24.6 | 0.72 |
| carport purlin (4 spans 5.80) | 22.6 | 32.2 | 0.70 |
| 2F floor walking vibration AISC DG11 ap/g (limit 0.5 %g office) [ASSUM | 0.35 | 0.5 | 0.70 |
| portal sway at eaves (H 2.84) | 12.0 | 18.9 | 0.63 |
| portal rafter ridge (span 7.42) | 18.7 | 30.9 | 0.61 |
| purlin PU live (L 4.80) | 15.2 | 26.7 | 0.57 |
| back beam B4 total (L 7.60) | 13.7 | 31.7 | 0.43 |
| main stair natural frequency >= 5 Hz (5 / fn) | 0.4 | 1.0 | 0.41 |
| main stair spine live (L 4.93) | 4.9 | 13.7 | 0.36 |
| girder G1 (portal post reactions) total (L 8.95) | 13.0 | 37.3 | 0.35 |
| main stair spine total (L 4.93) | 6.5 | 20.5 | 0.32 |
| girder G1 (portal post reactions) total (L 8.45) | 10.3 | 35.2 | 0.29 |
| annex bracket tip (L 2.0) S1 D+L (all) | 4.2 | 16.7 | 0.25 |
| carport sway at beam (H 2.4) 0.7W | 4.0 | 16.3 | 0.24 |
| girder G1 (portal post reactions) live (L 8.95) | 5.3 | 24.9 | 0.21 |
| back span 7.60 mid S1 D+L (mid) | 6.5 | 31.7 | 0.21 |
| sill SB (wind) total (L 4.35) | 4.9 | 24.2 | 0.20 |
| girder G1 (portal post reactions) live (L 8.45) | 4.2 | 23.5 | 0.18 |
| eave beam end span (L 9.48) | 5.3 | 39.5 | 0.14 |
| front span 19.20 mid S1 D+L (mid) | 9.0 | 80.0 | 0.11 |
| bar sway at roof (H 7.0) S3 W (+y) | 2.5 | 23.3 | 0.11 |
| spiral stair helical beam (L 7.15) | 1.6 | 19.9 | 0.08 |
| front cantilever tip x -1.75 (L 5.8) S1 D+L (ends) | 3.1 | 48.3 | 0.07 |
| trimmer TR total (L 1.82) | 0.5 | 10.1 | 0.05 |
| front cantilever tip x 29.05 (L 5.8) S1 D+L (ends) | 1.9 | 48.3 | 0.04 |
| trimmer TR live (L 1.82) | 0.3 | 10.1 | 0.03 |
| back cantilever tip x 29.05 (L 11.6) S1 D+L (ends) | 2.6 | 96.7 | 0.03 |
| back cantilever tip x -1.75 (L 11.6) S1 D+L (all) | 2.4 | 96.7 | 0.03 |
| gable ridge post CP-R (wind) total (L 3.24) | 0.4 | 18.0 | 0.02 |
| bar roof purlin RU total (L 1.45) | 0.1 | 8.1 | 0.02 |
| bar roof purlin RU live (L 1.45) | 0.1 | 8.1 | 0.01 |
| back beam B4 live (L 7.60) | 0.0 | 21.1 | 0.00 |
| gable ridge post CP-R (wind) live (L 3.24) | 0.0 | 18.0 | 0.00 |

Floor joist fn 6.5 Hz, main stair 12.3 Hz, spiral 18.6 Hz.

## Redesign-light

Floor vibration DG11 ap/g 0.35 % (limit 0.5 %), fn 6.64 Hz

| Group | Baseline | Redesign | u | defl | Governing |
| AB | H-200x100x5.5x8 | BU:125x75x4.5x6 | 0.77 | 0.00 | H1-1b (C) |
| AD | L-65x65x6 | RHS-100x100x4.5 | 0.12 | 0.25 | D3 tension (U 0.6) |
| AE | H-150x75x5x7 | BU:175x75x4.5x6 | 0.17 | 0.00 | H1-1b (C) |
| AP | RHS-100x100x4.5 | RHS-50x50x3.2 | 0.37 | 0.00 | H1-1a (C) |
| B4 | H-200x200x8x12 | BU:200x100x4.5x9 | 0.87 | 0.43 | H1-1b (C) |
| C12 | H-300x300x10x15 | BU:275x125x6x9 | 0.62 | 0.11 | H1-1a (C) |
| C3 | H-150x150x7x10 | RHS-75x75x3.2 | 0.83 | 0.00 | H1-1a (C) |
| C4 | H-150x150x7x10 | BU:125x150x4.5x8 | 0.49 | 0.11 | H1-1a (C) |
| CP | RHS-150x100x4.5 | BU:225x150x4.5x6 | 0.80 | 0.63 | H1-1b (C) |
| CP-R | RHS-150x100x4.5 | RHS-100x50x3.2 | 0.56 | 0.02 | H1-1b (C) |
| DB | H-100x100x6x8 | RHS-125x75x3.2 | 0.21 | 0.00 | H1-1b (T) |
| DG-B | H-200x200x8x12 | BU:250x100x4.5x9 | 0.57 | 0.03 | H1-1b (T) |
| DG-F | H-200x200x8x12 | RHS-175x175x4.5 | 0.69 | 0.11 | H1-1a (C) |
| EB | H-400x200x8x13 | BU:150x125x4.5x6 | 0.88 | 0.14 | H1-1b (C) |
| EC | H-150x150x7x10 | PIPE-114.3x3.2 | 0.45 | 0.00 | H1-1a (C) |
| EV | L-65x65x6 | L-40x40x4 | 0.21 | 0.00 | D3 tension (U 0.6) |
| FJ | H-250x125x6x9 | BU:300x125x4.5x9 | 0.88 | 0.72 | H1-1b (T) |
| G1 | H-200x100x5.5x8 | BU:650x175x4.5x6 | 0.87 | 0.35 | H1-1b (C) |
| HG | RHS-100x100x4.5 | RHS-50x50x3.2 | 0.03 | 0.00 | H1-1b (T) |
| IC | H-150x150x7x10 | RHS-150x50x3.2 | 0.42 | 0.03 | H1-1b (C) |
| KC | RHS-150x150x4.5 | BU:300x175x4.5x8 | 0.54 | 0.93 | H1-1b (C) |
| KF | RHS-200x100x3.2 | CEL:H-175x90x5x8:1.4:0.7:1.5 | 0.88 | 0.93 | DG31 tee T + Vierendeel |
| KK | RHS-100x100x3.2 | RHS-150x50x3.2 | 0.68 | 0.93 | D2/E3 axial (pinned brace) |
| KN | RHS-100x100x3.2 | RHS-75x45x3.2 | 0.45 | 0.63 | D2/E3 axial (pinned brace) |
| KP | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.89 | 0.70 | H1-1b (C) |
| MP | PIPE-114.3x4.5 | PIPE-89.1x3.2 | 0.50 | 0.36 | H1-1a (C) |
| MS | RHS-300x100x9 | RHS-250x150x4.5 | 0.75 | 0.41 | H3 flexure + torsion |
| PB | H-125x125x6.5x9 | RHS-125x75x3.2 | 0.30 | 0.00 | H1-1b (C) |
| PM-B | H-300x300x10x15 | RHS-250x150x6 | 0.43 | 0.11 | H1-1b (C) |
| PS-B | H-200x200x8x12 | BU:250x150x4.5x6 | 0.41 | 0.03 | H1-1a (C) |
| PU | C-100x50x20x3.2 | C-100x50x20x3.2 | 0.78 | 0.90 | H1-1b (C) |
| PV | H-150x150x7x10 | RHS-200x100x3.2 | 0.17 | 0.03 | H1-1b (C) |
| RB | L-65x65x6 | L-50x50x4 | 0.25 | 0.00 | D3 tension (U 0.6) |
| RF-P | RHS-150x100x4.5 | RHS-150x75x3.2 | 0.84 | 0.63 | H1-1b (T) |
| RF-S | RHS-150x100x4.5 | BU:300x75x4.5x8 | 0.89 | 0.95 | H1-1b (C) |
| RING | H-390x300x10x16 | BU:350x250x4.5x9 | 0.76 | 0.21 | H1-1b (C) |
| RJ | H-100x100x6x8 | BU:100x100x4.5x8 | 0.78 | 0.87 | H1-1a (C) |
| RU | C-150x50x20x3.2 | C-150x50x20x3.2 | 0.06 | 0.02 | H1-1b (C) |
| SB | RHS-100x100x3.2 | RHS-50x50x3.2 | 0.82 | 0.20 | H1-1b (C) |
| SI | PL-1270x6 | PL-1270x4.5 | 0.17 | 0.08 | F11 plate flexure (helical beam x1.3) |
| SO | PL-1470x6 | PL-1470x4.5 | 0.17 | 0.08 | F11 plate flexure (helical beam x1.3) |
| TR | C-150x50x20x3.2 | C-100x50x20x3.2 | 0.11 | 0.05 | H1-1b (C) |
| V-F | H-300x300x10x15 | BU:250x175x4.5x6 | 0.36 | 0.11 | H1-1b (C) |
| XC | RHS-100x50x3.2 | RHS-50x50x3.2 | 0.48 | 0.00 | D3 tension (U 0.6) |
| XR | L-50x50x5 | L-40x40x4 | 0.32 | 0.00 | D3 tension (U 0.6) |
| XW | L-50x50x5 | L-40x40x4 | 0.17 | 0.00 | D3 tension (U 0.6) |

## Connections

- **BP1** Base plate C1/C2/C3/C4, pinned, 4-M20 anchors (x12), u 0.78: PL25x450x450, 4-M20x500 anchor (hooked, SS400) + nuts + PL washers 60x60x8, grout 30 mm
- **BP2** Carport column base, fixed (cantilever canopy), 4-M24 (x10), u 0.72: PL20x560x560, 4-M24x600 anchors, 4 x PL10 stiffeners
- **KP2** Carport beam over column: cap plate PL20 + moment bolts, column web stiffeners (x10), u 0.61: PL20x235x400 cap, 4-M16 8.8, 2 x PL8 beam web stiffeners
- **KP3** Carport knee brace: gusset PL12 each end, 2-M20 8.8 (x20), u 0.65: 2 x PL12x200x200 gussets, 4-M20 per brace
- **KP1** Carport purlin on frame beam: cleat L75x75x6, 2-M12 (x60), u 0.16: L75x75x6x100 cleat, 2-M12
- **BP3** End column EC base, pinned: PL16x250x250, 4-M16 cast-in anchors (x2), u 0.10: PL16x250x250, 4-M16 cast-in anchors L 300
- **CR12** Eave beam bracket at the portal post head: RHS stub + seat PL12, 2-M16 (x8), u 0.25: RHS-100x100x3.2 x 350 stub, PL12x150x200 seat, 2-M16 8.8
- **PB1** Chord bearing on RC pier: base plate on grout, PL16 stool, cap bolted to the chord bottom flange (pier 10/A slotted) (x2), u 0.38: PL30x300x450 base, 2 x PL16 stool webs, PL20x250x300 cap, 4-M24 anchors, 4-M20
- **TN1** Truss node (shop): posts and diagonals fillet welded all round to the chord flange; web stiffener on the outer side, extended fin plate of the joist on the inner side (x74), u 1.75: fillet 6 all round, mitred ends, no stiffener (inner joist fin plate)
- **SP1** Chord field splice at x 10.3: flange covers (outer + 2 inner) + 2 web plates, M20 10.9 double shear (x4), u 0.58: per flange PL12x250x380 + 2 x PL12x100, web 2 x PL8; 24 bolts M20 10.9
- **FP1** Floor joist FJ to chord web: extended fin plate (pinned) (x42), u 0.39: PL10 extended fin plate, 2-M16 8.8
- **FP2** Roof joist RJ (5 deg) to the front chord web: extended fin plate (pinned), joist top +7.02 (x21), u 0.05: PL10 extended fin plate, 2-M16 8.8
- **HG1** Roof joist hanger top: RHS hanger fillet welded all round under the back ring bottom flange, stiffener pair PL10 in the ring above (x11), u 0.10: fillet 6 all round, 2 x PL10 stiffeners in the ring
- **HG2** Roof joist to hanger foot: PL10 fin plate welded to the hanger, 2-M16 8.8 to the joist web (pinned) (x11), u 0.05: PL10x100x150 fin plate, 2-M16 8.8, fillet 6 both sides
- **HG3** Roof joist to the back truss post (5 deg): extended PL10 fin plate welded to the post web, 2-M16 8.8 (pinned); roof brace gusset on the same node (x10), u 0.05: PL10 extended fin plate, 2-M16 8.8, fillet 6 both sides
- **RE1** Ring end beam to chord web: extended fin plate (pinned, end wall braced by EV) (x8), u 0.28: PL10 extended fin plate, 2-M16 8.8
- **FP4** Annex bracket AB to the back chord web, outer side: extended fin plate (pinned) (x8), u 0.08: PL10 extended fin plate, 2-M16 8.8
- **FP3** Annex tip: post AP, edge beam AE and diagonal AD on a PL10 gusset at the bracket tip, M16 (x8), u 0.30: PL10x200x200 gusset, 2-M16 per member
- **CC1** Column C1 / C4 top: cap plate PL20 bolted to the back chord bottom flange (4-M20), chord stiffeners above from TN1 / FP1 (x8), u 0.37: PL20 cap (col B + 60), 4-M20 8.8, fillet 8 all round
- **EV1** End wall X brace EV to corner node: gusset PL8 welded to chord and post, M16 (x8), u 0.21: PL8x150x150 gussets, 1-M16 per end
- **AD1** Annex diagonal AD: gusset PL8 at the top chord node (outer side) and at the bracket tip, M16 (x8), u 0.65: PL8x150x150 gussets, 1-M16 per end
- **RB1** Bar roof X brace RB 80 mm under the 5 deg joists: gusset PL8 welded under the chord / to the back post, M16 (x12), u 0.31: PL8x150x150 gussets, 1-M16 per end
- **DH1** Door-head chord IC to the main posts: extended end plate PL20, 8-M20 8.8 (moment), post stiffeners PL10 x 2 (x2), u 0.13: PL20 extended end plate, 8-M20 8.8, 4 x PL10 stiffeners
- **DH2** Rigid post PV to the bottom chord and to IC: complete-penetration welded flanges + fillet web, chord stiffeners PL10 (moment) (x4), u 0.08: CJP flange welds, fillet 6 web, 4 x PL10 stiffeners per joint
- **DH3** Door-head band: posts PB and diagonals DB fillet welded all round to IC and the top chord (shop) (x7), u 0.09: fillet 6 all round
- **CR1** Rafter to eave beam: seat plate + 2-M16 (x6), u 0.35: PL10x150x200 seat welded to EB, 2-M16 8.8
- **CR2** Rafter ridge splice: end plates PL16, 4-M16 8.8 (x7), u 0.42: 2 x PL16x200x330, 4-M16 8.8
- **CR3** Purlin cleat on rafter: L75x75x6 x 120, 2-M12 (x56), u 0.30: L75x75x6x120 cleat, 2-M12 4.6
- **CR4** Eave beam on end column EC: cap plate PL16x250x250, 4-M16 (x2), u 0.28: PL16x250x250 cap, 4-M16 8.8
- **CR5** X-brace angle to gusset PL150x150x8: 1-M16 (U 0.6 net section in member check) (x78), u 0.30: 1-M16 8.8 each end
- **CR6** Girder G1 on column C2/C3: cap plate PL20x300x300, 4-M20 (column extended to the G1 underside inside the band) (x4), u 0.22: PL20x300x300 cap, 4-M20 8.8
- **CR7** Portal post base on G1 (pinned): PL12x200x250, 4-M16 (thrust to the wing RC roof, F4) (x9), u 0.30: PL12x200x250, 4-M16 8.8
- **CR10** Girder G1 to the back truss post (grid 5/B, 8/B): end plate PL12 bolted to the post outer flange, 4-M20 (pinned) (x2), u 0.11: PL12 end plate, 4-M20 8.8
- **CR11** Eave beam EB to the bar top chord (outer side): extended fin plate PL10, 2-M16 (pinned) (x2), u 0.13: PL10 extended fin plate, 2-M16 8.8
- **CR8** Portal knee: rafter end plate to post (moment), triangle with knee brace KN (x8), u 0.64: 2 x PL16x125x250, 4-M16 8.8
- **CR9** Portal knee brace KN: gusset PL10 each end, 2-M16 (x16), u 0.48: 2 x PL10x120x120, 2-M16 per end
- **SS1** Spiral stair bottom: outer and inner stringer feet on RC slab +0.14, PL20 base plates, 4-M16 chemical anchors each (x2), u 0.66: 2 x PL20x300x250 base, 8-M16 chemical anchors
- **SS2** Spiral stair top: stringers bolted to bottom chord BC1 (grid 5-6) through PL20 end plates and a PL16 seat on the chord web (x2), u 0.10: 2 x PL20x250x350 end plates, 10-M20, PL16 seat
- **SS3** Spiral tread boxes: fillet 6 continuous to both stringers (shop) (x18), u 0.05: weld 6 mm
- **MS1** Main stair spine: base PL20x300x250 on 1F slab (4-M16 chem), top end plate PL20 bolted to a stiffener plate on the BC2 outer side (4-M20), landing post PIPE-114 base PL16x250x250 (x3), u 0.20: PL20x300x250 base, PL20x200x400 end plate, PL16x250x250 post base, 4+6+4 bolts
