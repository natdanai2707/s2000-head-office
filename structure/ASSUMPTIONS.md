# Phase 3 steel BIM: design assumptions [ASSUMED]

Every value below is [ASSUMED] until Surf confirms (STOP 1). Geometry comes from `design/source/S2000_HQ_lite3.dae`; members the DAE does not show are flagged `assumed: true` in `structure/model/members.json`.

| ID | Item | Value [ASSUMED] | Basis / note |
|---|---|---|---|
| S1 | Steel grade, rolled H and plate | SS400 (TIS 1227 / JIS G3101), Fy 245 MPa, Fu 400 MPa | Common Thai stock |
| S2 | Steel grade, RHS / pipe / C | STKR400 / STK400 / SSC400, Fy 245 MPa | Thai cold-formed stock |
| S3 | Bolts / anchors / welds | Gr 8.8 (M16-M24) for connections, F10T HSFG at chord splices, anchor bolts SS400 M24 hooked, weld E70XX (Fu 480 MPa) | |
| S5 | Minimum thickness (Surf, 1 Dec 2026) | load-bearing RHS / pipe / C >= 3.2 mm; non-load-bearing (handrails, mesh frames for boards) may be 2.3 mm | sections minimised to utilisation <= 0.90 (rev B) |
| S4 | Design code | AISC 360-16 LRFD (+ EIT 011038 for detailing). Loads per Ministerial Regulation on building loads + DPT 1311-50 (wind) | LRFD combos 1.4D, 1.2D+1.6L+0.5Lr, 1.2D+1.6Lr+L, 1.2D+1.0W+L+0.5Lr, 0.9D+1.0W |
| L1 | Floor dead load, bar 2F | metal deck 0.9 mm + 100 mm RC topping = 2.5 kPa | DAE floor plate 100 thick at +3.59..+3.69 |
| L2 | Floor superimposed dead load | finishes 1.0 + ceiling/MEP 0.5 + light partitions 1.0 = 2.5 kPa | |
| L3 | Floor live load | office 2.5 kPa; meeting room (grids 1-5) 4.0 kPa; corridors/stairs 4.0 kPa | Ministerial Regulation: office 250 kg/m2, assembly 400 kg/m2 |
| L4 | Bar roof | roof sheet + insulation + ceiling + MEP 0.6 kPa; roof live 0.5 kPa | |
| L5 | Facade loads on bar | curtain glass 0.5 kPa x 3.2 m on the front chords; 300 mm wall panels 0.8 kPa on back/ends | DAE glass +3.70..+6.70 |
| L6 | Common roof | metal sheet / polycarbonate + purlins 0.25 kPa; louvers 0.3 kPa on clerestory walls; roof live 0.5 kPa | |
| L7 | Carports | metal sheet 0.10 kPa; roof live 0.5 kPa | |
| L8 | Wind, Hat Yai (Songkhla) | DPT 1311-50: V50 25 m/s, typhoon factor TF 1.2 (south), Iw 1.0, open terrain -> q = 0.56 kPa; Ce 0.9 (h < 10 m); walls Cp +0.8/-0.5; roofs -0.9; open canopies Cn +-1.2 | Zone and TF to be checked against DPT 1311-50 tables |
| L9 | Seismic | not designed: 2-storey office < 15 m outside the regulated building types; to recheck if Songkhla zone requires it (Ministerial Regulation 2564) | wind and gravity govern this light frame |
| L10 | Temperature | +-20 C on the 31.1 m bar: one RC pier bearing slotted in x | |
| D1 | Deflection limits | floor beams/truss L/360 live, L/240 total; cantilevers 2L/360 live, 2L/240 total; roof L/240; purlins/carport L/180; storey drift H/300 | |
| F1 | Bar supports | front chord BC1 seats on the two RC blade piers (300x2110, x 4.05 and 23.25, top +3.19, by RC contractor); back chord BC2 on steel columns C1 at 9.85/B and 17.45/B | DAE group_641/642 (piers), instance_2689/2690 (C1) |
| F2 | Column bases | C1, C2, C3 base plates on RC pedestals at +0.59, pinned (4 x M24); carport columns fixed base on footing at 0.00 (cantilever columns) | foundations and soil by others |
| F3 | Round columns of the common roof | fixed base plate on the wing RC roof edge beam at +4.14 (wing structure RC by others, takes about 30 kN + 20 kNm per column); new end columns fixed on footings at +0.15 | DAE shows the columns standing on the wing roofs |
| G1 | Back truss diagonals | Lambda pattern like the front, hidden inside the 300 mm steel-colour wall panels on grid B (bays 1-5 and 8-12) | needed for the 11.6 m back cantilevers; DAE shows only panels |
| G2 | Girder G1 on grids 5 and 8 | H-500x200 inside the 300x1000 plaster band (+3.19..+4.19), on C1 (y 6.05), C2 (y 15.00), C3 (y 23.45) | DAE band is plaster (group_551) |
| G3 | Column C3 at 5/F and 8/F | H-300x300 inside the back wall | DAE has no support for the girder end |
| G4 | Common roof end columns | 2 x PIPE-165 at y 33.00 (x 9.57 / 17.68) from +0.15 | DAE eave beam cantilevers 9.96 m past y 23.22 |
| G5 | Floor and roof secondary framing | floor joists FJ H-200x100 and roof joists RJ H-150x75 at 1.475 m, roof cross beams XT H-300x150 on every main post line | DAE shows only the 100 mm deck and the end frames |
| G6 | Back annex | cantilever brackets AB H-200x100 (floor and roof) at x 17.45/20.35/23.25/27.25 | DAE box x 17.4..27.3, y 6.2..8.1 shows cladding only |
| G8 | Bar roof bracing | L-65x65x6 X-bracing in the roof plane, modules 1-3 and 10-12 | metal roof is no diaphragm |
| G9 | Main stair landing post | PIPE-114.3x4.5 under the landing at y 10.22 | spine alone 9 m span deflects L/155 |
| L12 | PV panels (Surf 1 Dec 2026) | 33 x 2278x1134 (~32 kg, 580 Wp) on the common roof south slope, rails across the purlins with L-feet through the sheet: +0.15 kPa DL on the common roof, applied to both slopes (conservative); wind on the panels = roof pressure (flush-mounted, 5 deg) | 34 requested, 33 fit before the factory eave (y 31.9), see out/pv/ |
| L11 | Back annex use | AC ledge / plant: DL 1.0 kPa + equipment 3.0 kPa, walls 0.5 kPa | function not shown in DAE |
| G10 | Carports (Surf, 1 Dec 2026) | outer column line removed; one line moved 0.60 m toward the aisle (x -2.00 / 29.30), fixed bases; cantilever frame at every column + knee brace from +1.95 (ahead of the door hinge, > +2.4 where doors open); purlins along y | replaces the DAE 2-line carport |
| G11 | Common roof portals (Surf, 1 Dec 2026) | rafters rigid to the clerestory posts at the 4 post lines with a triangular knee brace at each post head; posts pinned on G1; frames without posts stay simple rafters on the eave beams | |
| F4 | Portal thrust | horizontal thrust at the post bases (about 9 kN per frame ULS) taken by G1 bolted to the wing RC roof edge at 1.5 m centres | wing RC roofs by others |
| G13 | Ring beams (Surf, 1 Dec 2026) | top and bottom ring beams on all 4 sides (front/back chords + end cross beams) one section | corners consistent |
| G14 | Hidden columns (Surf, 1 Dec 2026) | 6 columns C4 on the back line at grids 2, 3, 4 (in 100 mm wing walls / panels, to be thickened to 150-200 mm) and 9, 10, 11 (in the 300 mm wall x 19.3-27.3), pinned on footings at +0.59 | back truss cantilevers 11.6 m -> 2.9 m |
| G15 | Bar floor / roof framing (rev D, standard connections) | interior cross beams removed; floor and roof joists along y at every node and mid-panel (~1.45 m), top flush, extended fin plates PL10 to the chord webs (no copes); ring end beams pinned on extended fin plates; end walls X-braced (EV); bar roof bracing modules 1-3, 8-10, 10-12; annex brackets pinned + diagonal AD; columns C1/C4 cap plates to the chord flange; pier stool + cap | joist depth limited to the ring clear web |
| G12 | Chords | chord tops fixed at +3.59 / +7.19, chords may be shallower than the cross beams: H stubs under the chord at cross beam lines, stool plate on the piers | architecture to be adjusted later (Surf) |
| G7 | Purlins | C-100x50x20x2.3 on every 2nd DAE rib line (~1.1 m); other rib lines = sheet battens | DAE ribs are 30x52 |
| C1 | Paint system | blast Sa 2.5; zinc-rich epoxy 75 um + epoxy MIO 100 um + PU top 50 um (DFT 225 um); colour SketchUp steel 108/140/174 (bar, common roof, stairs); carports white | |
| C2 | Fire protection | none (2-storey office, steel exposed) | |
| C3 | Fabrication | AWS D1.1, EN 1090-2 EXC2 tolerances; max transport length 12 m, chords spliced on site | |
