# S-2000 Head Office: design state (Phase 1 rev 3, 30 Nov 2026)

Live 3D model: https://s2000-hq.vercel.app/model/
Repo: github.com/natdanai2707/s2000-head-office, branch `main`
Drawings: Studio US Architects PRELIM 3 (30/11/2569), 37 pages. Brief: `S2000-HQ_3D-Walk-BIM_Brief.md` (Project knowledge).

## GEOMETRY SOURCE (from 1 Dec 2026): the SketchUp model, exactly
- Surf's SketchUp file `S-2000_HEAD-OFFICE_OPA_25691125.skp` (205 MB) was stripped in SketchUp (trees, plants, furniture, chairs, computers, lights, urinals, cars, fixtures < 25 cm removed; 34 M faces -> 0.4 M) and exported to `design/source/S2000_HQ_lite3.dae` (20 MB, no textures, no edges, double-sided faces).
- Colours: SketchUp's DAE exporter writes a painted group's colour over every face inside it, so before export every default face (front and back) got its inherited group colour baked on, then all group/component colours were cleared (1988 instances). The orange common floor (Concrete_Reflective_A01_2m#1, Group#624/#445) only comes through this way. Textured colours use `texture_avg.json`, the rest `sketchup_materials.json`; viewer renders FrontSide because both sides are real faces.
- `design/tools/import_dae.py` converts that DAE into `model/` (geo.json/bin, objects.json). Nothing is redrawn by hand. Same DAE -> byte-identical output.
- Frame: x_local = y_dae - 117.886 - 1.90, y_local = 246.357 - x_dae, z_local = z_dae - 18.80 (bar front ring face = y 0, bar Sadao end = x -1.90, road = z 0). 1F +0.59, 2F +3.69 in this model.
- Types come from the geometry: glass = material alpha < 0.5; slab (walkable) = faces facing up; ceiling = faces facing down; steel = material __Color_M07_4 / Color_I05; door = component 1.9-2.7 m high, < 0.45 thick, 0.6-2.0 wide, not a repeated unit (>= 8 copies = cabinets); factory = instance_944. Colours = the SketchUp material colours.
- `design/params.yaml` + `build_model.py` are now the PRELIM 3 reconstruction only (kept for the [ASSUMED] structural list). Do not use them to build model/.
- Walk bot test on this model (design/walk-tools/BOT_REPORT.md): stairs and spiral reach 2F +3.69, spiral guard holds, 16 doors pass; 8 exterior doors fail because the SketchUp model has no step between the 1F floor +0.59 and the outside (0.44-0.59 m drop): wing end doors, the 2 doors under the bar front, the factory-side door.

## Status
- Phase 1 (architectural model, viewer, checks): done.
- Phase 2 (walk mode): first cut live at https://s2000-hq.vercel.app/. Bot test 20/28 on the SketchUp model (the 8 failures are exterior doors with no step, known). Lightmap + 360° still to do. See design/walk-tools/README.md.
- Phase 3 (steel BIM LOD 400): done 1 Dec 2026, rev B (sections minimised) same day, see below and `structure/README.md`. Live: https://s2000-hq.vercel.app/structure/ and /model/?steel.
- Phase 4 BOQ (1 Dec 2026): https://s2000-hq.vercel.app/boq/ + boq/out/S2000_HQ_BOQ.xlsx (ปร.4 with live formulas, ปร.5 summary, steel by section, model quantities, sources). Total 19,465,327 THB incl. VAT 7 % (26,883 /m2 on GFA 724 m2), direct cost 14,859,017; preliminary ±15-20 %. Quantities: steel from the Phase 3 BOM, glass / plaster faces / bar cladding / carport sheets from the DAE, rooms floors doors from the PRELIM 3 schedule, RC wings + foundations + MEP + sanitary by ratio [ASSUMED]. Rates: Songkhla Commerce Office Aug 2569 (excl. VAT), labour ว480 (26 Jun 2569), market 2569 with URL, else [ASSUMED] (red in the Excel). Rebuild: `python3 boq/tools/boq.py && python3 boq/tools/export.py`. Personal cloud environment `s2000-head-office` opens yotathai / tpso / moc / cgd for price sources.
- Phase 4 walk-mode steel (1 Dec 2026): walk mode (https://s2000-hq.vercel.app/) draws the BIM steel + PV and drops the architect's old frame (same list as /model/, shared code design/viewer/steel_build.js); BIM members are obstacles (not the stairs, not the plates), the old frame is neither drawn nor collided except the DAE spiral treads (walkable). Bot test 18/28: the 8 known exterior-door fails + 2 new REAL clashes found by walking: the 2F core doors on the back line y 6.05 (x 17.6-18.5 and 22.2-23.1) are crossed by the back truss diagonals DG in bay 17.45-23.25, and back mid post PS at x 20.35 stands inside the third core door (x 19.6-20.5, clear width 0.90 -> 0.69). Open: bay 17.45-23.25 back truss vs the 3 core doors (move doors, or a door-head truss / Vierendeel bay; this is the root bay of the 11.6 m back cantilever).
- Rev F (2 Dec 2026), core doors: the back truss bay 17.45-23.25 is now a door-head truss. Bottom chord IC H-150 at +6.00 (above the 2F door heads +5.89), Warren diagonals DB H-100 between IC and the top chord in 4 panels, mid posts PB H-100 at x 18.90/20.35/21.80 from IC up only, rigid posts PV H-125 at x 19.05/21.35 from the 2F floor beam to IC (between the doors). Nothing crosses the 3 core doors under +5.89. Check: IC u 0.31, PV 0.20, PB 0.17, DB 0.23, ring 0.85, max u 0.891 overall; steel 43,339 kg (+454 kg). BOQ 19.50 M THB incl. VAT (+29,805).
- Walk mode (2 Dec 2026, Surf: faster, no bounce on stairs, every room enterable, mesh see-through, tables and chairs): speed 2.6 m/s (Shift 5.5), camera height eased over stair steps (no bounce), step-up 0.65. Expanded metal mesh (Metal_Pattern_F, the main stair side wall) drawn see-through: diamond 60x30 mm cut in the shader from world coordinates. Door openings (params doors_1f/2f + every DAE door leaf, design/tools/walk_openings.py -> design/viewer/openings.json) are never blockers, so the aluminium-glass door units and uncut walls the DAE has across the manager, meeting 1F, CEO 20 B, Document and Water System doors no longer seal those rooms. Bot test adds a flood fill from the bar: all 26 rooms reached (1F floors +0.59, Water System +0.00). Bot 49/53: left are 2 test targets too deep (2F glass strip doors, restroom door Component_427) and 1 REAL: east service door group_237 (x 27.3, y 6.2-6.8) opens onto a steel member 0.37 m outside.
- Furniture (2 Dec 2026): the SketchUp furniture was stripped from the lite DAE, so design/tools/furniture.py lays out tables and chairs from the room plan: workstation benches in Engineering (28) and Accounting (28) and Procurement (2), meeting tables 1F (12+2 chairs) and 2F (16+2), CEO desks + executive chair + 2 guest chairs + sofa, CEO 30 small meeting table, manager desks, 4 long tables in the common space, storage shelf. Each set is SAT-tested against the DAE vertical faces and the BIM steel and kept out of door swing zones: 74 sets, 0 clashes, ~123 chairs (design/tools/FURNITURE.md). Viewer layer 'เฟอร์นิเจอร์' (on); walk mode draws it and collides with it (low rays: chairs are not steps). Replace with the real SketchUp furniture when a furniture-only DAE is exported.
- Rev G architecture (2 Dec 2026, Surf walk review), all in design/tools/arch_changes.py: (a) main stair handrails + posts removed on both sides (they doubled the mesh guard walls); (b) wall Procurement / Engineering removed east of x 3.75 (open plan, end cap at x 3.75); (c) windows to the main road: Manager R. 1 and 2 (2 x 2.60 m) and Accounting (2 x 2.10 m in the bays between columns C4 x 20.35 / 23.25 / 26.15), sill +0.80, head +2.40 [ASSUMED], alu frame + clear glass; the 8 tall cabinets on the Accounting front wall moved to its east wall; (d) Water System walls + end louvers removed, 3 x 2,000 L stainless tanks D 1.30 on plinths + booster pump [ASSUMED, no tank in the SketchUp model]. import_dae.py applies removals, box cuts (exact triangle clipping) and new geometry.
- Door positions (2 Dec 2026): params doors_1f/2f now hold the SketchUp door leaves, not the drawing table: Engineering and Accounting glass doors y 12.70-13.69, Manager doors x 2.97-3.89 / 4.11-5.02, Meeting 1F x 6.93-7.85, Storage on x 3.65, CEO 20 A/B glass doors x 11.85-12.75 / 17.65-18.55 (Component_290), CEO 30 and Meeting 2F x 23.35 / 9.95. The old table positions had walk mode opening glass beside the real doors. Bot 50/53 (rooms 26/26).
- Viewer materials: stair treads (Metal_Pattern_B, texture average near black) drawn as galvanised perforated sheet; expanded mesh lighter. CEO rooms: one desk each (desk, executive chair, 2 guest chairs, sofa), no coffee / meeting tables. BOQ 19.54 M THB incl. VAT (glass doors counted as glass).
- Furniture = Studio US plan PRELIM 3 (2 Dec 2026, Surf: match the plan; positions read off p8/p9 at ~27 px/m): Engineering (centred in the room) and Accounting 2 clusters x 8 desks each (2 columns x 4 rows back to back, long side along y, chairs on the outer sides, low screen on the spine), Procurement 2 desks, Meeting 1F one table 4.4 m with 12 chairs all round, Meeting 2F two tables 4.0 m x 12 chairs + an end chair each, CEO 20 A / B / 30 sofa on the west wall + 2 guest chairs + desk long along y + executive chair east, Manager rooms desk along y with executive chair west and 2 guest chairs east, common space 2 long tables x 12 chairs. 51 sets, ~104 chairs, 0 clashes, out of door zones.
- BOQ in S-2000's quotation format (2 Dec 2026, Surf, template = quote SA69-10/304-R6, sanitised copy in boq/template/): ปก, ใบเสนอราคา (6 sections + contingency 5% + OH&P 10% + discount + VAT 7% + BAHTTEXT), one sheet per section with MATERIAL / LABOUR split and Total rows: 1 เตรียมการ+งานดิน 1.10 M (preliminaries 6% now a line here; backfill and sand fill added), 2 คสล. 2.94 M (itemised per element: concrete, formwork, nails 51.40 บ./กก. Songkhla, rebar, tie wire), 3 เหล็ก 2.48 M (by section from the BIM BOM), 4 สถาปัตย์ 6.28 M (roof, walls incl. expanded-metal walls 43.7 m2, floors, ceilings, doors/windows, paint, external), 5 ไฟฟ้า 2.28 M, 6 ประปา 0.97 M (3 stainless tanks 2,000 L at 15,000 market price + booster set [ASSUMED]). Total 19.82 M THB incl. VAT. boq/tools/boq.py -> xlsx_s2k.py (via export.py).
- Cost budget (2 Dec 2026, Surf: use the internal cost unit rates behind 10 past S-2000 BOQs): cost/ (INTERNAL, excluded from Vercel). Direct cost 12.84 M + contingency 5% + VAT 7% = 14.43 M THB (19,924 /m2 GFA) vs sell estimate 17.29 M (after the 2 Dec quantity fix below). By section (cost vs sell estimate): prelim+earthwork 0.84 (76%), RC 2.39 (81%), steel 2.19 (88%), architecture 6.74 (107%: S-2000's real paint, plaster, granito, tile and ceiling costs exceed the market rates used before), electrical 2.16 (95%), plumbing 0.68 (71%). 14 lines (3.16 M) have no past-job equivalent and keep market rates: AC, solar, louvers, fence, sign, landscape, waterproofing, carpet, screed, polycarbonate, walkways, bolts, stair treads, site supervision 8 months [ASSUMED].
- BOQ quantity fix (2 Dec 2026): glass and plastered walls are drawn in the DAE as boxes whose every face exists in both windings, so the old /2 counted them twice. Now: glass = one face per pane (173.9 m2, was 340.4); walls split by the outward winding into exterior side 327.4 m2 and interior side 813.5 m2 (partitions one side 243.1 m2; was 451 + 690). Glass spec (Surf: too expensive): aluminium 2"x4" + clear tempered 6 mm (110 บ./ตร.ฟุต) instead of tempered 10 mm. Clerestory louver: metal sheet (Z blades + C frame) instead of aluminium. Sell BOQ 17.29 M incl. VAT.
- Scope decisions (Surf 3 Dec 2026): solar is a separate budget (not in the totals); site supervision by S-2000's own engineers; front fence 140 m exists (removed); gutters stay stainless; landscaping inside the building only (planter in the common space); common space floor granito tile 60x60 (was SPC); parking stays RC. Per-m2 basis = usable area the usual way (carports excluded): 1F interior 539.8 + 1F covered front under the bar 31.1x3.6 = 112.0 + 2F bar 31.1x6.25 = 194.4 + 2F core 17.9 = 864.1 m2 (architect: 863). Sell BOQ 15.66 M incl. VAT = 18,127 /m2; cost budget figures in cost/ only.
- Budget rules (Surf 3 Dec 2026): usable area for per-m2 prices = 864 m2 (carports excluded). Solar budget 500,000 THB, recorded as a separate line, not in the per-m2 price. Electrical <= 15% of the building budget (direct cost): boq.py and cost_budget.py scale the electrical lines down if it is exceeded (now 13.1% sell, 13.9% cost: no cut).

## Phase 3: steel BIM (1 Dec 2026)
- Source: every steel member measured on the DAE (`structure/tools/extract_steel.py`, `layout.py`), STOP 1 confirmed by Surf. Single source of truth `structure/model/members.json` (412 members, 78 [ASSUMED]) + `connections.json` (25 types, 507 instances) + `assemblies.json`.
- Structural grid: x 1..12 = bar truss nodes -1.75, 1.15, 4.05, 6.95, 9.85, 11.65, 14.55, 17.45, 20.35, 23.25, 26.15, 29.05; y A 0.15, B 6.05, C 10.48, D 15.00, E 19.18, F 23.45, G 28.33, H 33.00. Chords +3.39 / +6.99 (truss depth 3.60).
- Bar: front truss on RC piers 4.05/23.25 (span 19.2 + 2 x 5.8), back truss on C1 9.85/17.45 (span 7.6 + 2 x 11.6). Chords H-390x300, posts H-300x300 / H-200x200, front diagonals H-200x200, back H-250x250 (hidden), XB H-400x200, FJ H-300x150 @ 1.475, XT H-350x175, RJ H-150x75.
- Common roof: rafters RHS-250x150x6 (DAE 100x150), purlins C-125x50, eave beams H-300x150, round columns PIPE-165 (+2 new at y 33.00), G1 H-250x125 in the plaster band, bracing L50.
- Carports: KC RHS-200x200x6, KB / KR RHS-200x100x3.2. Spiral: folded plate PL12 / PL10 / PL8. Main stair: spine RHS-300x100x9 + landing post PIPE-114.
- Rev A total 62.2 t (DAE look kept). Rev B (Surf 1 Dec 2026: minimise sections, load-bearing t >= 3.2 mm, front verticals one section and front diagonals one section, carports one column line + cantilever frames + knee braces, common roof portal knees): 47.7 t, max utilisation 0.90, all deflections pass. Sizes in `structure/README.md`. Architecture to be adjusted to rev B later.
- Rev C (Surf 1 Dec 2026): ring beams one section on all 4 sides, top and bottom (H-250x250x9x14); 6 hidden columns C4 (H-125x125x6.5x9) in the walls on the back line at grids 2, 3, 4, 9, 10, 11 (100 mm wing walls at 2/3/4 to be thickened). Total 47.0 t. /model/: the "เหล็ก BIM" button now hides the DAE steel; mobile layout fixed.
- Rev D (Surf 1 Dec 2026, "connections must be standard and buildable"): interior cross beams removed; floor joists FJ H-244x175 and roof joists RJ H-100x100 along y at every node and mid-panel (~1.45 m), top flush, extended fin plates to the chord webs (no copes); ring H-294x200 (one section, 4 sides, top + bottom); ring end beams pinned + end wall X-bracing EV; column caps CC1; pier stool PB1; cover-plate splices SP1; annex pinned + diagonal AD. Total 39.7 t, max u 0.89. Close-ups: structure/out/connections_closeup.png.
- Rev E (Surf 1 Dec 2026, "why do the members look like this" / "show only the designed steel, cut the old frame"): truss diagonals double cut onto the chord flange and the post flange (10 mm gap, no overlap); post flange >= diagonal flange (front posts H-175x175); outer node stiffeners dropped (J10 checks OK). /model/ opens with the BIM steel on and hides every DAE face in the steel colours (incl. faces sorted into slab / ceiling) and every face of the DAE steel objects in other materials (aluminium faces of the old diagonals); `?steel=0` shows the original. Total 40.3 t, max u 0.89.
- Rev E2 (Surf 1 Dec 2026, "the round pipe is the gutter downpipe, not a column"): DAE Component_437 (6 pipes from the eave gutter to the wing roofs) treated as downpipes; eave beams on brackets CR12 at the portal post heads; CP RHS-200x100x4.5, G1 H-350x175; end columns at y 33.00 H-100x100 (EC, [ASSUMED], open item). Viewer hides the architect's steel by object (any material); the existing factory frame stays. Total 40.4 t, max u 0.89.
- Rev E3 (Surf 1 Dec 2026, "can't you tell floor from roof" / "remove the old grey structure now"): import_dae.py adds a roof class (up face above +2.0 with nothing over it, and the faces inside the roof build-up < 1 m under it); viewer layer "หลังคา"; walk mode no longer walks on roofs. Viewer with the BIM steel on also hides the architect's frames drawn in other colours: carport Component_367 members, common roof purlins group_560, old columns Component_1671..1673/385; roof sheets that share an object with old purlins stay (wide faces).
- PV (Surf 1 Dec 2026, 34 panels 88 m2 on a south slope): common roof south slope (x 9.79-13.65) is the only south slope without shade (0.4 % annual loss vs north carport 6.5 %); 33 panels fit (3 landscape rows x 11, y 6.30-31.48) before the factory eave at y 31.9, the 34th does not. Common roof DL +0.15 kPa -> CP RHS-200x100x6, G1 H-400x200, RF-S RHS-250x150x6, all u <= 0.89. Viewer layer "โซลาร์". structure/out/pv/.
- Rev E4 (Surf 1 Dec 2026, "where did the 2F walls go, the DAE has walls and louvers, fix the flickering floor, check before sending"): the viewer hid every steel-coloured object, which took the 2F slab (group_506), 2F walls (group_507..529), clerestory louver blades (group_553/556, Component_370) and the gable infill. Now it hides only the explicit list from structure/tools/old_frames.py (DAE objects measured as BIM members + old frames checked one by one; report structure/out/OLD_FRAMES.md): 159 hidden, 57 steel-coloured architecture objects kept. Flicker: BIM steel polygonOffset (joist tops = floor top +3.59), camera near 0.3, import moves the smaller of two coplanar overlapping surfaces 6 mm (visible coplanar overlap from above 0.4 m2, was ~260 m2). Open: bar roof joists RJ (top +7.19) stick through the architect's mono-pitch roof sheet (+7.19 front to +6.73 back, gutter y 5.55-5.85): roof build-up to be agreed (raise the sheet onto the joists, or sloped joists on hangers + gutter beam).
- Rev E5 (Surf 1 Dec 2026, "lift the roof sheet onto the joists"): first architecture change, in design/tools/arch_changes.py (used by import_dae.py and structure extract_steel.py): bar roof sheet + gutter group_644 +0.76 m, gutter sole +7.20 on the joists, sheet 5 deg +7.95 (front) to +7.49 (gutter), front/back closures stretched (fascia 0.76 m above the ring). Steel: 5 lines of bar roof purlins RU C-100x50x20x3.2 on 105 stools RT RHS-75x75x3.2 (0.22-0.64 m) welded to the joists (RT1). Clash hard 337 -> 121, bar roof 0. PV loss 0.56 % (east end slightly shaded by the higher bar roof). Total 42.7 t, max u 0.89.
- Rev E6 (Surf 1 Dec 2026, "not above the front ring: slope the joists 5 deg to the back, hidden gutter inside"): rev E5 lift undone. Sheet as drawn (+7.19 front -> +6.73 back), never above the front ring. Joists RJ H-100 at 5 deg: top +7.02 at the front chord web (standard fin plate FP2), back end on the back truss posts (HG3, 8) or on hanger posts HG RHS-100x100x4.5 under the back ring (HG1/HG2, 13). Purlins RU C-150x50x20x3.2 on the joists (sheet +7.17 at the front). Hidden box gutter inside the back ring on the joists: arch_changes.py raises the DAE gutter sole +6.44 -> +6.56 (only DAE edit). Roof X-braces RB L-50x50x4 80 mm under the joists. Total 42.9 t, max u 0.89. Coordination: soffit strip of the roof box at +6.79 (y 0.3-1.1) 30 mm down; end-wall window head at the back corner x 29.05 vs RB gusset (77 mm).
- Rev A sizes listed above are superseded by rev B / C / D for: chords (BC1/TC1 H-200x200, TC2 H-250x250, BC2 H-390x300), front verticals H-200x200, back posts H-250x250 / H-150x150, carports (KC H-300x150, KF H-200x100, KK RHS-100x100x3.2, KP C-100x50x20x3.2), common roof (rafters RHS-150x100x3.2 portal / RHS-250x150x4.5 simple, posts RHS-200x100x3.2, eave beams H-200x100, G1 H-300x150). Outputs: calc PDF, IFC4 (0 errors), DXF, 23 A3 shop drawings, BOM xlsx, clash report (222 hard / 102 soft, mostly bar roof slope and wing wall tops), web layer.
- Rebuild: `sh structure/tools/run_all.sh` (80 s). `params.yaml` / `build_model.py` are not used by Phase 3.

## Rev 2 changes (Surf review 30/11/2569)
- No glass in openings: main entrance (y 5.85) and factory entrance (y 23.60) are open; Landing 2F (x 10.00-11.50) is an open slot through the bar curtain wall to the spiral (p19, p20, p22, p23, p26). Offices facing the common space keep glass (p23).
- Spiral stair is the U shape of p9: centre (12.80, -0.10), R 1.30-3.00, 180°, starts on the west (building) side at x 14.15-15.80 and ends on the west side at the landing x 9.80-11.50.
- Colours sampled from the PDF renders (`lin()` in build_model.py converts sRGB to linear): all steel = spiral blue 108/140/174 (rev 4), louvers navy 40/58/92, bar end walls light blue 126/156/190, spiral 108/140/174, under-bar soffit 46/54/70, grey plaster 150/148/146, cork-orange floor 176/116/66, terrazzo 199/194/190, white roofs, white carport steel, pale turf.
- 2F structure: every member is an H/I beam. Truss chords H-300x300 (bottom chord top = +3.70 floor beam, top chord top = +6.30 roof beam), posts H-300x300, diagonals H-250x250, cross beams H-350x175 (floor) / H-300x150 (roof), joists H-200x100 @ 1.5. End posts at x -1.75 / 29.05 inside the end-wall cladding. Still placeholders for Phase 3.
- Carport roofs mono-slope toward the building: +2.90 outer edge to +2.50 with a gutter at the building side.

## Rev 3 (Surf, 30/11/2569): top-most and bottom-most members of the 2F are steel beams
- Ring beams all four sides of the bar, H-600x300 placeholder: bottom ring +3.10 to +3.70 (top flange = 2F level), top ring +6.70 to +7.30 (top = parapet level). No parapet or fascia cladding; the ring beams are the exposed navy bands of p20.
- Truss posts and diagonals H-300x300 between the rings (+3.70 to +6.70) on the front (y 0.15) and back (y 6.10) planes; one mid post on each end frame.
- Curtain glass +3.70 to +6.70. End walls: light-blue cladding between the rings with the sign plate at the front top. Back cladding outside the back truss (y 6.31).
- RC piers and back columns stop under the bottom ring (+3.10). Inner soffit stays +3.30, roof +6.30 inside the ring.

## Rev 4 (Surf, 30/11/2569): steel colour
- Every steel frame member (bar ring beams, truss, floor/roof beams, columns, common-roof frames and purlins, carports, guards, stair stringers) uses the spiral-stair blue `stair_blue` sRGB 108/140/174. One material (`NAVY = SKY` in build_model.py).
- Louver cladding stays navy (`louver_navy` 40/58/92). Existing factory columns stay navy.

## Rev 5 (Surf, 30/11/2569): roof inside the ring, every truss post
- Nothing crosses the curtain glass (+3.70 to +6.70): bar roof deck top moved to +7.15 with roof beams +6.80 to +7.10, all inside the top ring beam [A17]. Section p36 labels ROOF +6.30; flagged for the architect.
- Truss posts read from p20 at 150 dpi: x -1.75, 1.19, 4.13, 7.06, 10.00 (4 bays of 2.94 over the meeting room), slot 10.00-11.50, 11.50, 14.425, 17.35, 20.275, 23.20, 26.125, 29.05 (6 bays of 2.925). One diagonal per bay, alternating / and \, pairs form peaks. Floor and roof cross beams on every post.

## Where the data is
| Path | What |
|---|---|
| `design/params.yaml` | Every dimension, room, door, level and assumption. The only place to change geometry |
| `design/tools/build_model.py` | Builds everything from params.yaml. Output byte-identical on rebuild |
| `model/geo.json` + `geo.bin` | Geometry (gym format + `ty` per chunk) |
| `model/objects.json` | One entry per object: name, type, floor, room, bbox, triangle ranges per chunk, extra fields (door clear_w/kind/axis/s/z, stair riser/going, guard h). Also `rooms` (rect, table area, finish) |
| `model/geo.glb` | Same geometry for Blender / walk mode, three.js y-up, one node per (material, type), `extras.type` |
| `design/tools/check_model.py` | Auto checks, writes `design/CHECK_REPORT.md` |
| `design/tools/shots.py` | Headless screenshots of the viewer (Chrome SwiftShader) |
| `design/viewer/` | Viewer source (`app.src.js`, `index.html`), `bundle.sh` bundles to `model/app.js` and stamps the cache-bust version |
| `design/compare/` | 7 side-by-side images: architect perspective vs model render |

### geo format
- `geo.json`: `{mats:{key:{color,rough,metal,glass,emit,names}}, chunks:[{k,ty,p,n,i,c,b,mn,ex}], frame}`.
- Vertices u16 quantized in `mn..mn+ex`; indices u16 (u32 when `b=1`). Same as the gym (`climbing-gym-projection/virtual-walk/design/tools/geo.py`).
- Material key `name#(r, g, b)|rough|metal|glass|emit`. One material per substance for the whole building (lesson C4): `steel_navy` (all blue steel, louvers, rails), `panel_blue` (bar cladding), `stair_blue` (spiral), `plaster_grey`, `paint_white`, `concrete`, `wood_orange` (common floor), `terrazzo`, `tile`, `carpet`, `glass`, `steel_mesh` (guard infill), `alu_black` (frames), `roof_sheet`, `ceiling_board`, `gypsum`, site and furniture materials.
- Chunk = (material, type). Types: site, tree, fence, parking, factory, slab, wall, glass, window, door, stair, guard, roof, ceiling, steel_placeholder, structure_rc, furniture, sanitary, sign.
- Walk mode rules come from metadata, not lists: `walkable: true` on slabs/stairs, doors carry `open: true` + `z` (cut the collider only over the door height), guards carry `h`.

## Coordinate system
- Origin: outer face of the Sadao-side wing (x = 0) on the front face of the 2F bar (y = 0), z = 0 at road level.
- x along the road, +x toward Hat Yai = **true north**. y away from the road, +y toward the factory = **true west**. z up. Metres.
- Orientation follows the PDF north arrow. Road on the east, factory on the west. Confirmed by Surf 30/11/2569. Afternoon sun comes from the factory side (+y).
- Viewer / glTF use three.js `(x, z, -y)`.

## Grid (architectural, from the walls; Phase 3 sets the structural grid)
| x line | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| x (m) | 0.00 | 3.95 | 7.90 | 10.00 | 17.30 | 19.30 | 23.05 | 27.30 |

| y line | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| y (m) | 0.00 bar front | 3.60 wing front | 6.25 bar back | 14.90 | 19.40 | 23.60 building back | 32.45 factory columns |

Bar: x -1.90 to 29.20, y 0 to 6.25. Glass line y 0.90. Supports: RC piers 0.30 x 2.0 at x 4.05 / 23.05 (y 0 to 2.0) + back columns at the same x on y 6.25.

## Levels
| Point | Level |
|---|---|
| Road / drop-off under the bar | ±0.00 |
| Footpath / apron | +0.15 |
| 1F (common space, wings) | +0.60 |
| Bar soffit [ASSUMED] | +3.30 |
| Wing ceiling [ASSUMED] | +3.60 |
| 2F | +3.70 |
| Wing roof [ASSUMED] | +4.20 |
| Bar roof | +6.30 |
| Common roof eave [ASSUMED] / ridge | +6.80 / +7.30 |
| Bar parapet / sign box | +7.30 |
| Carport roof [ASSUMED] | +2.70 |

## Checks on the PDF (p8, p9, p10, p36 at 200 dpi) vs brief section B
1. North arrow points right on the sheet: road on the **east**. Brief said south. Kept the PDF (Surf confirmed).
2. **1F width is 27.30, not 26.20.** Drawn walls on p9 run 1.0 m past the 26.20 dimension line; the right wing is drawn 8.0 m but labelled 6.90; layout p8 gives 8.00 + 10.20 + 9.11 = 27.31; bar overhang becomes equal both ends (1.9 / 1.9). Model uses 27.30 [A01].
3. Right side chain 3.20 + 4.40 = 7.60 but written 7.70; 7.70 + 9.00 + 1.50 + 1.40 + 1.50 = 21.10 does not reach 22.60. 22.60 kept [A08].
4. Left wing depth 20.00 (17.35 + 2.65); the bar overhangs the wing front by 3.60. Right wing starts 1.0 m forward of the left wing back; water system 2.0 m behind it.
5. Parking: A1-A8 left, A9-A13 front, A14-A17 right; B1-B9 left, B10-B18 right. Stall about 2.75 x 6.00, aisle 6.00 (brief 2.4 x 4.2 was wrong).
6. Area table: main function items add up to 333 (managers x2), table says 324. EE / Security / System room 22 m² missing from the brief.
7. Levels on p36 and 2F dimensions on p10 match the brief.

## [ASSUMED] (full list in params.yaml `assumed:`)
| ID | Value | Affects structure |
|---|---|---|
| A01 | 1F width 27.30 (drawn) instead of 26.20 (dimension text) | yes |
| A02 | Bar x -1.90 to 29.20 (11.90 meeting bay ends on the common-space line x 10.00) | yes |
| A03 | Bar supports: RC piers x 4.05 / 23.05 front + columns on y 6.25. Cantilevers 5.95 and 6.15 m, main span 19.0 m | yes |
| A04 | Bar ring beams H-600x300: bottom +3.10/+3.70, top +6.70/+7.30; inner soffit +3.30, roof +6.30 | yes |
| A05 | Common roof gable, eave +6.80, ridge +7.30, x 7.90-19.30, from the bar to the factory; frames y 6.25 / 14.90 / 23.60 / 32.45 | yes |
| A06 | Wing roofs +4.20, ceilings +3.60; rooms under the bar use the bar soffit +3.30 | yes |
| A07 | Right wing y 5.85-22.60, water system behind, roof +3.20 | yes |
| A08 | Right depth chain does not close; 22.60 kept | yes |
| A09 | Carports mono-slope +2.90 to +2.50 toward the building, 2 column lines, bay 5.8-5.95 | yes |
| A10 | Spiral U-shape: centre (12.80, -0.10), R 1.30-3.00, 180°, 20 risers 0.178, both ends on the building side | yes |
| A11 | Main stair 1.50 wide, 18 risers 0.172 x 0.28, landing 1.20, x 10.00-11.50 | yes |
| A12 | Factory 90 x 40 m, eave +6.50, ridge +9.00 | no |
| A13 | Parking stall 2.75 x 6.00 | no |
| A14-A16 | Room partitions scaled at 24 px/m, pantry location, window sills | no |

## Objects (251)
slab 31 · wall 62 · glass 11 · window 8 · door 22 · stair 4 · guard 13 · roof 9 · ceiling 7 · steel_placeholder 9 · structure_rc 2 · furniture 20 · sanitary 4 · sign 7 · parking 35 · site/fence/tree/factory 7. 24k triangles, geo.bin 0.24 MB.

## How to rebuild
```
pip install pyyaml numpy            # build
python3 design/tools/build_model.py # writes model/geo.json, geo.bin, objects.json, geo.glb
python3 design/tools/check_model.py # writes design/CHECK_REPORT.md
sh design/viewer/bundle.sh          # (npm i in design/viewer once) bundles model/app.js + index.html, new cache-bust version
python3 design/tools/shots.py /tmp/shots p11,p12,p16,p18,p20,p22,p24
```
Phase 2/3 must confirm the rebuild is byte-identical to the committed `model/geo.bin` before starting.

## Check results (design/CHECK_REPORT.md)
- Guards: every edge with a drop > 0.5 m has a guard or wall reaching +1.05. One guard height for the whole building (1.05).
- Doors: all pass (≥ 0.80, exits and offices ≥ 0.90).
- Stairs: main riser 0.172 / going 0.28; spiral riser 0.178 / going 0.34 at the walk line; headroom ≥ 2.10 everywhere.
- Clashes: none (furniture/sanitary vs walls, glass, doors, stairs, guards). No floating furniture.
- Room areas: 12 rooms differ > 5% from the architect's table (scaled plan vs table numbers, e.g. Accounting 62.8 vs 70, Document 4.0 vs 7). Model follows the drawn plan.
- Comparison renders: `design/compare/compare_p11..p24.jpg`.

## Rev H (2026-12-03): water tank yard fence + factory machinery
- Water tank yard (x 17.30-27.30, y 22.60-24.60): steel frame (posts □50 @ ≤2.5 m, 3 rails □40, building steel colour) + galvanised chain-link mesh, height 2.40 [ASSUMED], on the 3 open sides. Gate 1.0 x 2.1 m on the factory side (x 25.60-26.60), classed as a door so walk mode passes it. `arch_changes.water_yard_fence()`; viewers cut 50 mm diamonds into `chain_link_mesh` (`steel_build.js chainLink`).
- Factory machinery from the DWG `S2000…_BP.01-12-69.dwg` (sheet แปลนพื้นชั้นที่1, metres, grid 1-13 @7.5 x A-C @20): 17 machine types, 49 units incl. 20 welders. DWG → model: x − 325.14, y − 589.06, no rotation. Sizes from the DWG outlines where drawn, else typical [ASSUMED]. `arch_changes.MACHINES` / `factory_machines()`; layer "เครื่องจักร" (type `machine`).
- The existing factory (instance_2434) now has its own layer "โรงงานเดิม" (type `factory`; was mis-keyed to instance_944). Hide it to see the machines.
- Factory grid B (y 53.60): a column at every grid line, like the side rows (H 300x300, +0.11..+9.87, base plate); 10 added to the existing 3 (`arch_changes.factory_mid_columns`). Compressors moved 0.11 m off the new columns, as in the DWG.
- Machine labels (number + Thai name) in /model/ (within 45 m) and walk mode (within 28 m), walk spot "ในโรงงาน". `design/tools/plan_labels.py` -> `model/labels.json` (run by bundle.sh).
- /model/ floor-plan buttons: แปลนออฟฟิศ ชั้น 1 (cut +2.00), ชั้น 2 (cut +5.20) with room names + areas, แปลนโรงงาน (cut +3.20) with machine labels and the machine list; orthographic top view, pan/zoom; "3D" returns. URL `?plan=office1|office2|factory`.
- 4 overhead cranes 5 t (CRANE 5 TONS 1-4 in the DWG) not modelled.
- BOQ: fence 13.9 m + gate added in section 4 (rates [ASSUMED], no installed price found online). Cost budget 12,521,427 incl. VAT (14,492 /m² on 864).

## Known gaps for later phases
- Mesh screen around the main stair (p24) not modelled. Bar end wall sign plates are plain white panels, no logo.
- Viewer lighting: NeutralToneMapping exposure 1.2, hemisphere 2.0, ambient 0.6, sun from the factory side. Phase 2 lightmap should match the PDF brightness.
- Steel BIM done in Phase 3 (`structure/`). The DAE steel stays in the architectural model; the BIM layer is a separate toggle in /model/.
- Pantry (9 m²) placed behind the meeting room [A15]; EE/Security room = water system strip.
- Walk mode (Phase 2): use `model/geo.glb` only, collisions from `objects.json` metadata.

## Executive deck (2026-12-04)
- Slides artifact https://claude.ai/artifact/3DFXfkjJnD8we2gu2EUv91, 13 slides, Thai, first executive presentation.
- Sections: overview, site, front, 1F and 2F plans, hall, budget (12.52 M incl. VAT, 14,492 per m2), factory machine plan, 17 machine types / 49 units, 6 production zones, 4 decisions.
- Images rendered from the viewer: `?plan=factory&shot=1&lb=num` shows machine numbers only (new `lb=num` URL option).
- Viewer `?elev=front|back|left|right` gives an orthographic office elevation (near/far clipped to the office). Deck cut to pictures only: plans, elevations, 3D, price.
- Existing factory cladding: olive `material_0` faces of type factory -> `aluzinc_sheet` (178/182/186 [ASSUMED]) in import_dae.py. Office faces using material_0 unchanged.
- Office moved 15 m left on the site (Surf 4 Dec): implemented as site +15 m in x (arch_changes.SITE_DX, is_site): factory, machines, mid columns, ground, roads, boundary fence, factory plan label centre and walk spot 'fab' shift; office, its carports, the kerbed concrete yard and the water yard keep their coordinates, so steel BIM, drawings and BOQ are unchanged.
- Yard surfaces (arch_changes.yard_surfaces): concrete over the kerbed yard x -18.4..45.5, y -7.4..24.6 incl. the whole office front (Surf: front beds -> concrete); garden = strip along the road fence + ground outside the yard. Zones [ASSUMED], not in BOQ.
- Front letters (Surf 4 Dec): "2000" one post right (posts 17.45/20.35/23.25/26.15), "S" on post 14.55 (arch_changes.SIGN_MOVE).
- Front bar truss check (4 Dec): diagonals form a Warren pattern that meets as a V at the bottom node over each support (piers x 4.05 / 23.25): those 4 diagonals are compression struts straight into the bearing, cantilever tip diagonals in tension. Max util 0.734 (DG 4.05-6.95, H1-1a C). Direction is correct; no change.

## Feng shui round 2 (6 Dec 2026): options A, B, C, waiting for Surf's choice
- Page (artifact, same link as round 1): https://claude.ai/artifact/SCQhwhm81Hea7jVCbHMzsi. Source `design/fengshui/`: `fs_data.py` (one data source: rooms, items, desks, change points, scores) -> `options.json` + `model/fengshui.json`; `page.html` + `build_page.py` -> `fengshui.html`; `shots.py` -> `shots/*.jpg` (walk-mode views from the road and the hall).
- Walk mode layer: `design/viewer/fs_layer.js`, `?fs=O|A|B|C` and the "ผังฮวงจุ้ย" buttons; option rooms as tinted floors, moved rooms as green see-through walls, new doors green, removed items red boxes, desk facing arrows, numbered points open a Thai explanation. Separate layer: the DAE and BIM are not changed, new walls do not collide. `?at=x,y,yawdeg,z,pitchdeg` places the camera.
- Orientation checked on the model frame: +x = north (Hat Yai), +y = west (factory), road east. House sits West (Dui), faces East. [ASSUMED] facing 82.5-112.5 deg (E2), to be checked with a compass on site.
- Ba Zhai by 45 deg wedges from the footprint centre; flying stars Period 9, sit W2 face E2: E 9-9 (facing), SE 1-8, SW 8-1, S 6-3, C 2-7, W 4-5, NE 5-4, N 7-2, NW 3-6. Executives' personal gua not in the repo [ASSUMED]: need birth year and gender of 3 CEOs + 2 managers.
- Scores (own 22-item checklist, form 40 / Ba Zhai 25 / flying stars 35): original 26, A 49, B 78, C 95. Recommended C (B if the 2F rooms must stay).
  - A: glass front + double door 2.40 x 2.70 at the hall centre, entry screen planter, back louvres, 1 HVLS 4.9 m, rooms unchanged.
  - B: main door to the north bay of the hall front (1.60 x 2.70 double, in; NE by Ba Zhai and E 9-9 by flying stars), restrooms to the north wing middle, accounting to the north-back corner, lower stair flight turned 90 deg, spiral to the south bar end, 2F restroom to the north end of the annex, 1 HVLS.
  - C: B's door + pond in front, back closed with an offset door, main stair moved to a U stair in the south front corner of the hall, accounting to the south-back corner, meeting 1F + procurement to the north-back corner, real kitchen at the back of Engineering, 2F: CEO 30 to the middle of the bar, CEO 20 A/B to the south end, meeting 2F to the north end, no HVLS.
- Not done on purpose (Surf: after the choice): no structural calc, no BIM or DAE changes.
- Round 2b (6 Dec 2026, Surf's 3 room rules, checked by geometry in `fs_data.rules()`, all of A/B/C pass, scores unchanged):
  - R1 accounting files touch accounting. A: files room cut from the back corner of accounting. B: old document room widened into accounting files at the front of accounting. C: files in the old pantry beside accounting (as before).
  - R2 small meeting room (ห้องประชุมย่อย) and procurement touch engineering. A/B: meeting room is a strip along engineering's back wall (door from engineering), store moved behind procurement. C: engineering front, meeting + procurement in the next row, accounting at the back (still SW, 8-1), real kitchen is now a one-row galley open to the hall (S, Liu Sha, 6-3); north-back corner (NW) becomes a client lounge + no-stove pantry. Meeting room in C now sits in Liu Sha (listed under remaining points).
  - R3 every restroom opens off a corridor. B/C 1F: men/women stacked in the north wing middle, 1.50 m corridor along the hall side; server + store at the wing head. B 2F: short corridor off the executive corridor to the restroom at the north end. C 2F: the old 2F service room becomes the corridor to the restroom (no service room on 2F).
- Round 2c (6 Dec 2026, Surf: no client lounge, where is the meeting room): C reworked. South wing: small meeting room back at full size 33.6 m2 behind the managers (touches engineering), engineering in the middle (~79 m2, open to procurement as in rev G), one-row kitchen open to the hall (S, 6-3), procurement + original store size at the back, old pantry kept without stove. Accounting moved to the north-back corner like B (NW Sheng Qi, water 6, mountain 3), files room next to it. No client lounge. C score 95 -> 93 (S5 0.6 like B). Superseded the 2b C layout below.
- Round 2d (6 Dec 2026, Surf): procurement room removed, procurement sits in engineering; both manager rooms enter from engineering; small meeting room has doors to the hall and to engineering. Now 5 rules in `fs_data.rules()`, all pass in A/B/C. A/B south wing: managers, engineering (whole old engineering + procurement area), meeting room 33.6 m2, store along the back wall (door from pantry). C south wing: managers, engineering with the one-row kitchen cut in on the hall side, meeting room at its original place; old pantry removed so the hall reaches the meeting room door (C has a real kitchen). Scores unchanged (A 49, B 78, C 93). B still has a leftover store at the north wing head.
- Round 2e (6 Dec 2026, Surf: no kitchen cut into engineering): C south wing now the same as A/B (engineering, meeting room with doors to hall + engineering, store at the back wall, old pantry without stove). No real kitchen in C: the only spots that meet both schools (bad Ba Zhai sector, not on star 2/5) are inside the engineering wing or beside the entrance. C score 93 -> 90 (B4 and S6 now 0.5 like A/B). C now also has the leftover store at the north wing head, like B.
- Round 2f (6 Dec 2026, Surf: how do you enter the store; where is the accounting files room): the after plan no longer draws removed items or move arrows, only the new layout. South-wing store now runs the full back wall and reaches the hall at its east end (door from the hall); the pantry is shortened to make room. Door symbols drawn for every changed room (items with lite=True, no label in walk mode). Rule 6 added: south store opens straight to the hall. Accounting files room in B/C is the old document room widened, next to the front of accounting, door into accounting.
- Round 2g (7 Dec 2026, Surf: unclear plan): every room now labelled (smaller sizes + short names `s`, vertical fallback), doors drawn with leaf and arc on both wall directions (`sw` sets the swing side), room parts (`join`) drawn as one room with the main room (south store tail, accounting entry). North wing head of B/C is one room "ไฟฟ้า server และเก็บของ" 17.7 m2, entered from the restroom corridor, which now runs to the front wall (the old leftover store had no door). C has no kitchen (Surf refused one inside engineering); old pantry kept without stove.
- Round 2h (7 Dec 2026, Surf: pantry too small, store too slender, keep original sizes): south wing back to the architect grid in A, B, C. Store [0,3.65,15.1,19.35] 15.5 m2 (original), door from engineering. Pantry 2.10 x 4.25 = 8.9 m2 (original size) moved into the front slot of the old procurement room, door from hall, no stove in B and C. Middle slot [3.65,5.8] joined to engineering as the procurement corner (eng 79.8 m2), leads to the meeting room door. Meeting room back at its original place 33.6 m2, doors from hall and from the procurement corner. B/C north: service and housekeeping rooms merged into accounting (acc 60.0 + files 9.8 = 69.8 m2 vs 76.8 original), wing head becomes "ห้องบริการ แม่บ้าน ไฟฟ้า server" 17.7 m2. New rule 7 checks area within 15% of the original and short side >= 2.0 m (pantry, store, meeting, eng+procurement, accounting+files). All 7 rules pass in A, B, C. Scores unchanged: O 26, A 49, B 78, C 90.
- Round 2i (7 Dec 2026, Surf: restrooms running east-west need no corridor; drop the service room; how is housekeeping entered?): B/C restroom corridor removed. Men 19.35-27.3 x 8.65-11.8 and women 11.8-14.95, 25.0 m2 each, doors straight from the hall on the side wall (not facing the main door). Wing head [19.35,27.3,5.9,8.65] 21.9 m2 = "ห้องแม่บ้าน ไฟฟ้า server", door from the hall. Service room name dropped. A: doors drawn for files, accounting, restrooms, electrical, housekeeping (all off hall or the existing corridor); A svc short label now "ไฟฟ้า". Rules 7/7 in A, B, C. Scores unchanged.
- Round 2j (7 Dec 2026, Surf: do not merge housekeeping with electrical): B/C wing head split. Housekeeping [19.35,22.0,5.9,8.65] 7.3 m2, door from hall. Electrical + server [22.0,27.3,5.9,8.65] 14.6 m2, steel door from outside on the north gable wall x=27.3 [ASSUMED walkway along the north side]. Rules 7/7, scores unchanged.
- Round 2k (7 Dec 2026, Surf: server room must not open from outside): 2j outside door dropped. B/C north wing, all doors off the hall: electrical + server [19.35,27.3,5.9,8.4] 19.9 m2; men [8.4,11.25] and women [11.25,14.1] 22.7 m2 each (45.4 total = original); accounting starts at y 14.2 (64.8 m2 incl. parts) with files [19.35,21.65,14.2,17.3] 7.1 m2 entered from accounting (total 71.9 vs 76.8); housekeeping [17.3,19.35,15.05,17.3] 4.6 m2 (orig 5.0) at the hall corner, door from hall. Rules 7/7, scores unchanged.
- Round 2l (7 Dec 2026, Surf sketch): South (A, B, C): kitchen "ห้องครัว" back at the old pantry slot [7.9,10,19.35,23.6] 8.9 m2, door from hall, electric stove only (Tian Yi good sector, noted in remain). Corridor corrS [3.65,7.9,18.25,19.35] 1.10 m wide, open to the hall (join hall), meeting door off it; second meeting door from engineering. Store [3.65,7.9,15.1,18.25] 13.4 m2 in the old procurement slot, door from corridor. Old store joins engineering (eng 86.2 m2) with the procurement desk. North B/C: housekeeping [17.3,19.35,19.35,22.45] 6.4 m2 by the tank yard, door from hall; accounting files [22.8,27.3,14.2,16.4] 9.9 m2 on the north gable wall, door from accounting; accounting front strip accF joins accounting, with a service counter desk and a glass window to the hall at x=19.35. Accounting net 55.7 + files 9.9 = 65.6 m2. Rule 2 and 6 accept any hall-kind room. Rules 7/7, scores unchanged.
- Round 2m (7 Dec 2026, Surf: 2F CEO rooms on whole truss bays, no landing between CEO rooms once the front spiral is gone): CEO walls on truss posts (-1.75 1.19 4.13 7.06 10.00 11.50 14.425 17.35 20.275 23.20 26.125 29.05), asserted in fs_data. A keeps the spiral and landing: CEO 20 A 11.5-17.35, 20 B 17.35-23.2, CEO 30 23.2-29.2. B: landing removed, CEO 20 A 10.0-17.35 (27.2 m2), 20 B 17.35-23.2 (21.6), CEO 30 23.2-29.2 (32.1), corridor runs the whole bar, main stair lands in it. C: landing removed, CEO 20 A -1.9-4.13 (22.3), 20 B 4.13-10.0 (21.7), CEO 30 10.0-17.35 (27.2), meeting L 17.35-29.2 (58.6) with corridor to 20.275 so it meets the restroom corridor. 2F doors drawn for every room. Scores unchanged.
- Round 2n (7 Dec 2026, Surf: server upstairs? exec restroom too far; why meeting room at the north head?): server moved to 2F. B: 2F service room becomes server 7.7 m2. C: 2F back wing split on posts: server [17.35,20.275] 5.4 m2, exec restroom [20.275,23.2] 5.4 m2 off the CEO corridor (about 5 m from CEO 30, not over the main door 17.6-19.2), meeting store [23.2,27.05] from the meeting room; restroom corridor removed; meeting room L [17.35,23.2]+[23.2,29.2] 53.7 m2. 1F wing head is now electrical (MDB) only. Restroom now in NE Yan Nian (good Ba Zhai sector): C B2 = .75, C total 90 -> 88, still top. Meeting room kept at the north head (NE: Yan Nian good for talks, mountain 5 harmless where nobody sits; SE 1-8 and E 9-9 go to the CEO rooms).
- Round 2o (7 Dec 2026, Surf sketch): C 2F meeting room takes the corridor end [18.9,23.2,4.6,6.25] (join), total 60.8 m2, door from the corridor end at x 18.9. Exec restroom moved to the old server slot [17.35,20.275,6.25,8.1], about 2 m from CEO 30. 2F back wing past 20.275 (old restroom + store) removed from the plan, Surf: cut that structure (BIM/DAE not edited in this work; walk mode still shows the old slab). Server back down: 1F wing head "ห้องไฟฟ้า server" in B and C; B 2F service room back to its original use. Restroom now over the main-door bay: C F6 = .5, C total 88 -> 86, still top.
- Round 2p (7 Dec 2026, Surf: CEO A, B, 30 and meeting room walls on 2F truss posts): C corridor end and meeting room wall moved from 18.9 to post 20.275 (meeting 58.6 m2, door at x 20.275). fs_data asserts every CEO and meeting wall in A, B, C sits on a post line (bar end walls -1.90 / 29.20 are the exterior edges, 0.15 beyond end posts -1.75 / 29.05).
- Round 2q (7 Dec 2026, Surf: with the spiral gone the front truss runs unbroken; use 12 bays): B and C use 12 equal bays of 2.567 m between end posts -1.75 and 29.05 (posts -1.75 0.817 3.383 5.95 8.517 11.083 13.65 16.217 18.783 21.35 23.917 26.483 29.05); A keeps the original posts and landing slot. C: CEO 20 A 2 bays 19.5, 20 B 2 bays 19.0, CEO 30 3 bays 28.5 (8.517-16.217), meeting 5 bays 65.2 (corridor to post 18.783, restroom door on it). B: meeting 5 bays 48.0, CEO 20 A 19.0, 20 B 19.0, CEO 30 3 bays full depth 42.0; back wing service 17.35-19.85, corridor 19.85-23.0, restroom 23.0-27.05. Plan data only; params.yaml truss.posts and BIM not changed (needs Surf go-ahead for the truss redesign). Scores unchanged: A 49, B 78, C 86.
  - Checked: Surf's idea of pulling the accounting front wall to the managers' line and shifting restrooms + tanks with it puts the front restroom set in N (Huo Hai, 7-2, good) but the back set stays NW (Sheng Qi), so it was not adopted as is.

## Option C 3D model (7 Dec 2026, Surf: "แก้ไขแบบ 3d เป็นอีก option คือแก้ฮวงจุ้ยแบบ C อย่าลบอันเก่า")
- Separate model: `model_c/` (walk mode `https://s2000-hq.vercel.app/?m=C`, orbit viewer `/model_c/`). `model/` and the default walk mode are unchanged. Walk panel "แบบ 3D: ปัจจุบัน / C ใหม่" switches.
- Build: `python3 design/tools/option_c.py` (runs import_dae.py with S2K_OPT=C into model_c/, then steel, furniture, old frames, openings), then `sh design/viewer/bundle.sh`. arch_changes.apply_all/extra call option_c only when S2K_OPT=C.
- DAE edits for C: removed 1F partitions/doors of the south store, procurement, meeting-room front, manager front, whole north wing interior (old accounting, restrooms, service, doc room, cubicles, cabinets), pantry back door, old main stair + its side mesh, front spiral, 2F partitions/doors/CEO units, annex partitions and end wall. Clipped: annex walls/roof past x 20.275 (annex slab kept as the 1F electrical room roof), carport roof around the new spiral, 2F south end wall door.
- New: all C walls and doors (door leaves are door objects, walk passes them), accounting counter glass, kitchen walls, closed north-end exterior doors (server room, accounting files: no outside door), restroom WCs, hall front glass + double door, hall back glass + steel louvre band + door, pond 5.6 x 2.6 m, U stair x 10.05-13.65 y 6.30-8.85 (2 x 9 risers 0.172, going 0.28) to a 2F landing x 13.65-16.15, spiral centre (-3.45, 5.75) r 1.30, 20 risers, landing + 0.90 door in the bar end wall, 2F walls on P12 posts (3.383 / 8.517 / 16.217 / 18.783), front facade infill where the old partitions stood, back core door holes closed, annex end wall at x 20.275, restroom floor.
- Placed against the real model, the fs plan moved (round 2r): main stair 2.05 m north (x 8.0-11.6 hit the south wing roof +3.19 and the hall beam at x 9.7-10.0), spiral centre y 5.30 -> 5.75 (door clear of the back chord post), 2F restroom door reuses the old hole x 17.6-18.5.
- Steel (model_c/steel.json, geometry only, NOT analysed [ASSUMED]): bar truss posts on P12 (13 front, back except over the hall), Lambda diagonals in the 6 front double bays and the back bays clear of hall/doors, joists at nodes and mid-panels, roof braces remapped, south end X brace kept out of the spiral door + door post, annex brackets for x 17.35-20.275 only, new stair stringers/landing beams/posts, spiral landing beams, carport members trimmed around the spiral well. Bar plates dropped (connections not designed).
- Walk bot (model_c): all 24 C rooms reached from the hall; spiral climbs from the yard into the 2F corridor.
- Open: structural calc of the 12-bay truss, back chord span 8.517-18.783 over the hall (10.3 m, was 7.6 m), annex cut, stairs, carport trim; BOQ for C.
- Walk title link goes to /model_c/ when ?m=C. Production deploy of cd55da3 did not trigger from the main push (only the branch preview built); the next main push redeploys.

### Option C south wing change (8 Dec 2026, Surf sketch on model C)
- Small meeting room: x 0..4.50, y 15.10..23.60 (4.50 x 8.50 = 38.3 m2, +14% vs 33.6, rule 10 limit 15%). Table along y, 16 seats.
  Doors: from engineering (procurement corner) x 4.50 y 16.2..17.1; from the hall corridor x 4.50 y 18.35..19.25.
- Store: x 4.50..7.90, y 19.35..23.60 (14.5 m2), door from the corridor y 19.35 x 5.8..6.7, steel shelving.
- Corridor from the hall unchanged in use: x 4.50..7.90, y 18.25..19.35.
- Bay x 4.50..7.90, y 15.10..18.25 (old C store) joins engineering as the procurement corner (eng 81.4 m2).
- C only; A and B keep the previous south wing. Rules 1..7 pass, C score 86 unchanged.

### Option C manager rooms extended to the front (8 Dec 2026)
- Not into engineering: C4 bar columns stand on the manager/engineering wall line (x 1.15, 4.05, 6.95; y 6.05).
- Front facade moves from y 3.61 to y 2.87 (old canopy beam line group_565/group_577 at y 2.85). Rooms 3.95 x 3.30 = 13.0 m2 and 3.85 x 3.30 = 12.7 m2 (were 10.5 / 10.2).
- Floor raised from terrace +0.14 to +0.59 over the strip; wall + glass like the old windows (sill 1.39, head 2.99), wall top 3.14 under the canopy beam.
- [ASSUMED] new front wall is non-load-bearing, deflection head under the bar, light strip footing. Not designed.
- Feng shui: extension in SE (Wu Gui in Ba Zhai, 8/8 flying stars). South wing (tiger side) now 3.0 m in front of the hall front; tall planting on the north front recommended. C score 86 unchanged.

### Option C fixes (8 Dec 2026, Surf phone review)
- Manager front floor strip: same finish as the room floor (material_28), no overlap with the old slab (was a lighter concrete overlapping y 3.61..3.84).
- Bench chairs face the desks (+x / -x, were sideways). Engineering benches spread to x 1.25..2.85 and 5.05..6.65 (chairs between rows 1.5 m apart).
- Restrooms: men 4 WC cubicles + 4 urinals with screens + basin counter; women 6 WC cubicles + basin. Architect's plan had 12 cubicles in 2 sets. [ASSUMED split]
- 2F CEO 30 door moved from x 15.1..16.0 (facing the stair landing, beside the CEO chair) to x 8.80..9.70, clear of the stair x 10.05..16.15; small table moved to x 10.9..12.3.

### Option C dragon side planting (8 Dec 2026)
- Planter x 20.6..27.0, y -2.5..-0.9 (h 0.60), 3 trees about 6 m (x 21.6 / 23.8 / 26.0, y -1.7), in front of the bar edge, clear of the main door and the north carport entry.
- Purpose: north side (dragon, facing the road) taller than the south wing (tiger) that sticks out 3.0 m past the hall front after the manager rooms grew.

### Option C small meeting room trimmed (8 Dec 2026)
- Meeting room y 15.85..23.60 (4.50 x 7.75 = 34.9 m2, was 38.3), table 14 seats. Strip x 0..4.50 y 15.10..15.85 joins engineering (84.8 m2).
- (8 Dec, later) Planter in front of the north wing removed (it sat on the parking yard). Dragon trees moved to the garden strip along the front fence: x 20.0 / 23.85 / 27.6, y -7.9, about 7 m, small tree pits, between the garden lights. Yard stays free for parking.

### C: carport cut at the spiral (8 Dec 2026)
- South carport roof removed on the road side of the spiral: the whole first bay to y 4.45, posts at y 0.1 removed.
- Roof under the 2F bar cut (x > -1.95, y < 6.30). Inner post at (-1.4, 5.9) removed; new post at (-1.4, 6.45) carries the new roof edge [ASSUMED, not designed, not in steel.json].
- Spiral guard and 2F landing guard are solid steel plate (was mesh).
- Revised same day (Surf): south carport now cut back past the spiral, roof starts at y 7.25; both posts at y 5.9 removed; new posts at (-1.4, 7.9) and (-5.4, 7.9) under the y 7.9 rafter [ASSUMED, not designed]. North carport: first post bay (y 0.1 to 5.9) removed, frame at y 6.0 stays. Carport plates in the cut bays removed from steel.json.
- Spiral outer wall: one smooth helical steel band (no steps), 0.25 below to 1.0 above the nosing line.

### C: trees, meeting door, furniture (8 Dec 2026)
- Dragon trees replaced by the Indian Ashoka line Surf has already planted along the front fence. Modelled only in front of the lawns: right x 23.85 to 71.0 (24 trees), left x -38.0 to -18.8 (10 trees), none in front of the office. 2.0 m spacing, about 6.5 m tall [ASSUMED].
- Small meeting room: door from engineering moved to the y 15.85 wall at the building-wall corner (x 0.30 to 1.20); the x 4.50 wall stub y 15.10 to 15.85 removed.
- Furniture: old model/ engineering workstations dropped (they sat under the benches). Accounting: double bench x 22.45 to 24.05 plus a single row against the north end wall x 26.25 to 27.05 (chairs were through the wall); 12 seats [ASSUMED headcount]. Procurement and accounting front desk chairs now face their desks. CEO 30: small table and 2 chairs replaced by a sofa and coffee table. Walnut shelving in CEO 20 A, CEO 20 B and CEO 30. Chair audit: 79 chairs, all inside their room, facing a table, no collisions.

### C: structure redesign + BIM (8 Dec 2026, Surf: "Redesign โครงสร้าง และทำ bim ตามแบบ C ล่าสุด", full run without stops)
- Output folder `structure/c/` (base `structure/` unchanged). Live https://s2000-hq.vercel.app/structure/c/ , 3D /model_c/?steel (steel + RC foundations). Summary: `structure/c/README.md`; assumptions `structure/c/ASSUMPTIONS.md`.
- Pipeline: shared tools in structure/tools with S2K_OPT=C (SD = structure/c, MD = model_c) + C-only tools structure/c/tools: layout_c.py (C bar on P12, U stair, spiral, carport trims), rc_c.py / rc_out.py / rc_ifc.py (RC), docs_c.py. Layout per STOP1_C.md, self-approved.
- Steel 42.2 t (members 40.0 + plates 2.2; base 40.4 t), 1086 bolts, max u 0.89, all deflections OK. Ring H-250x250 (was H-390x300), FJ H-200x200, front posts/diagonals H-175x175. Piers moved onto nodes 3 / 11 (x 3.383 / 23.917), C4 on nodes 2,3,4,10,11,12.
- U stair: C-150 stringers, H-150x75 landing beams, RHS-100 posts. Spiral: PIPE-216.3x6 centre column, PL-1250x8 helical band (20 segments), RHS-100x50 tread carriers, H-150x75 landing beams; south end door post DP H-125. Spiral fn 33 Hz.
- RC (ACI 318-19, fc' 240 ksc, SD40/SR24, piles I-0.26 x 16 m 245 kN [ASSUMED, no soil report]): 25 caps, 60 piles, 2 blade piers 300x2110, 23 pedestals, 9 ground beams 300x600, 6 pads; concrete 35.14 m3, formwork 161.8 m2, rebar 2760 kg, max pile 0.81 x safe load. Sheets RC-01..03, S2000_HQ_C_RC.xlsx (BBS), IFC has IfcFooting / IfcPile / IfcReinforcingBar.
- 26 steel sheets (S-701 spiral and S-702 U stair redrawn for C), calc report section 8 = RC. Clash: Result: 199 hard, 32 soft (< 20 mm), 551 expected (designed embedment).. Remaining hard clashes are architecture coordination: front aluminium fin screen still on the old post spacing, 2F partitions up into the roof steel, hall back louvre vs carport purlins, light fittings.
- model_c/steel.json now comes from the BIM (web_export); option_c.py no longer overwrites it once structure/c exists. Placeholder carport posts and the arch spiral column are hidden behind the BIM layer (old_frames).
- Fix (9 Dec 2026, Surf: "โครงเดิมซ้อน"): the 13 old DAE bar posts at the base grid (x -1.9, 3.9, 9.7, 11.5, 17.3, 23.1, 28.9, front and back) showed through the C BIM layer. C old_frames now also hides every DAE frame the base BIM hides (model_c/old_frames.json: 125 hidden). The "front aluminium fin screen" clash item is really these old diagonals (Component_330/331), hidden in the viewer: not an architect action.
- Round 2s (11 Dec 2026, Surf: 1F restrooms in C felt "at the front, by the main door"): position kept (N palace, Huo Hai, water star 2 suppressed). Hall wall x 19.35 now solid along the restrooms; one entry deep in the hall y 13.2-14.1 (7.4 m behind the front glass) into a toilet lobby x 19.35-20.90, y 8.4-14.1. Men door x 20.90 y 9.0-9.9, women y 11.95-12.85, not in line with the lobby entry. Basins shifted east (men 21.2-23.2, women 21.1-22.6). No restroom door visible from the main door. F6 stays 0.5 (2F executive WC still above the main door span); C score 86. Files: design/tools/option_c.py, design/fengshui/fs_data.py.
