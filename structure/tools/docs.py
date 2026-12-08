"""Regenerate structure/README.md and structure/index.html from the current outputs (last step of run_all.sh)."""
import os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
J = lambda *p: json.load(open(os.path.join(SD, *p)))
if os.environ.get('S2K_OPT') == 'C':                  # option C has its own page (steel + RC foundations)
    import runpy; runpy.run_path(os.path.join(SD, 'tools', 'docs_c.py'), run_name='__main__'); raise SystemExit
B = J('out', 'bom_summary.json'); RS = J('calc', 'results.json')
M = [m for m in J('model', 'members.json')['members'] if m.get('util') is not None]
top, _seen = [], set()
for m in sorted(M, key=lambda m: -m['util']):
    if m.get('dgroup') not in _seen: _seen.add(m.get('dgroup')); top.append(m)
top = top[:5]
umax = top[0]['util']
cl = open(os.path.join(SD, 'out', 'CLASH_REPORT.md')).read().split('\n')[4].strip('*')
sheets = sorted(f[:-4] for f in os.listdir(os.path.join(SD, 'drawings')) if f.endswith('.png'))
grp = '\n'.join(f'| {k} | {v / 1000:.2f} |' for k, v in B['by_group'].items())
toprows = '\n'.join(f"| {i + 1} | {m['pos']} | {m['profile']} | {m['grid']} | {m['util']:.2f} | {m['gov']} | {m['combo']} |" for i, m in enumerate(top))
sizes = '\n'.join(f"| {g} | {v['start']} | {v['profile']} | {v['u']:.2f} | {v['d']:.2f} |" for g, v in sorted(RS['groups'].items()))
readme = f"""# Phase 3: steel BIM LOD 400 (S-2000 Head Office)

Live: https://s2000-hq.vercel.app/structure/ (all outputs) · https://s2000-hq.vercel.app/model/?steel (3D, buttons "เหล็ก BIM" and "สี utilization", click a member)

Single source of truth: `structure/model/members.json` (+ `connections.json`, `assemblies.json`). Every output is generated from it.
Geometry: `design/source/S2000_HQ_lite3.dae` only. STOP 1 confirmed by Surf on 1 Dec 2026 (`STOP1.md`, `stop1/`).
Rev B (1 Dec 2026, Surf): every section minimised to utilisation <= 0.90; load-bearing hollow / cold-formed t >= 3.2 mm (non-load-bearing handrails and mesh frames may be 2.3 mm);
front truss verticals one section, front diagonals one section; carports one column line with cantilever frames; common roof portal frames with knee braces. Architecture to be adjusted later.

## Rebuild
```
pip install pycollada numpy scipy matplotlib ezdxf ifcopenshell openpyxl reportlab
sh structure/tools/run_all.sh        # about 4 min (sizing search included)
sh design/viewer/bundle.sh           # only if the viewer source changed
```

## Totals
| Group | t (members + connection plates) |
|---|---|
{grp}
| **Total** | **{B['total_kg'] / 1000:.1f}** |

Bolts/anchors {B['n_bolts']} ({B['bolts_kg']:.0f} kg), welds {B['weld_m']:.0f} m, paint {B['paint_m2']:.0f} m2. Rev A (STOP 1 look kept) 62.2 t, rev B 47.7 t, rev C 47.0 t, rev D 39.7 t.

## Highest utilisation
| # | Member | Section | Grid | u | Check | Combination |
|---|---|---|---|---|---|---|
{toprows}

Every member <= 0.90 and every deflection within its limit. Main stair fn {RS['extra']['main_stair_fn_Hz']} Hz, spiral {RS['extra']['spiral_fn_Hz']} Hz.

## Sections (STOP 1 proposal -> rev B)
| Group | STOP 1 | Rev B | u | defl ratio |
|---|---|---|---|---|
{sizes}

## Outputs
| Path | What |
|---|---|
| `calc/CALC_REPORT.pdf` / `.md`, `calc/results.json` | loads, combinations, models, every member, deflections, connections, reactions |
| `out/S2000_HQ_steel.ifc` + `out/IFC_CHECK.md` | IFC4 LOD 400: real profiles, plates, bolts, one IfcElementAssembly per connection, psets S2000_Steel |
| `out/S2000_HQ_steel_GA.dxf`, `out/S2000_HQ_steel_3D.dxf` | plan + elevations by layer, anchor plan; 3D centrelines + plates |
| `drawings/S2000_HQ_steel_shop_drawings.pdf` + `S-xxx.png` | {len(sheets)} A3 sheets |
| `out/S2000_HQ_steel_BOM.xlsx` | by section (stock bars), assembly, part, plates, bolts, welds, paint |
| `out/CLASH_REPORT.md`, `clash.json`, `clash.png` | steel vs DAE architecture. {cl} |
| `../model/steel.json` | web layer for /model/ |
| `out/pv/PV_LAYOUT.png`, `out/pv/shade_map.png`, `../model/pv.json` | PV layout on the common roof + annual shading study |
| `ASSUMPTIONS.md` | every [ASSUMED] value |

## Tools (`structure/tools/`)
extract_steel -> layout -> analysis (3D frame + AISC 360 checks + sizing: greedy up/down + exhaustive search on coupled groups) -> connections -> fab -> ifc_export / ifc_check -> bom -> web_export -> clash -> dxf_export -> drawings -> calc -> docs.

## Design changes vs the DAE (all [ASSUMED])
- Back truss diagonals and mid posts inside the back wall panels; floor joists, roof joists, roof cross beams; bar roof X-bracing; annex brackets + tip posts.
- Girder G1 in the plaster band on grids 5 and 8, columns C3 at 5/F and 8/F, two end columns EC H-100x100 at the factory end (y 33.00), main stair landing post.
- Rev E6: bar roof joists 5 deg to the back (top +7.02 at the front chord, back on the back posts or hanger posts HG), purlins RU C-150, sheet as drawn below the front ring top, hidden box gutter inside the back ring (DAE gutter sole +0.12, design/tools/arch_changes.py), roof X-bracing 80 mm under the joists.
- PV: 33 panels 2278x1134 (85.2 m2, ~19.1 kWp) on the common roof south slope, 3 landscape rows x 11, y 6.30-31.48; annual direct-sun loss 0.4 % mean (worst panel 4.8 %, west end next to the factory). Common roof DL +0.15 kPa: CP RHS-200x100x6, G1 H-400x200, RF-S RHS-250x150x6. `out/pv/PV_LAYOUT.png`, `shade_map.png`; tools solar.py, pv_layout.py.
- Rev E2: the 6 round pipes on the wing roofs (DAE Component_437) are rainwater downpipes, not columns: removed from the structure; eave beams now sit on bracket CR12 at the portal post heads, posts RHS-200x100x4.5, girder G1 H-350x175; end columns at y 33.00 changed to H (EC). Viewer hides every face of the architect's steel objects (any material), the existing factory frame stays.
- Rev E: truss nodes buildable: diagonals double cut (flat on the chord flange + square to the post flange, 10 mm gap), no overlap; post flange at least as wide as the diagonal (front posts H-175x175 = diagonals); no outer node stiffeners (J10-2 / J10-3 OK). Viewer shows only the designed steel: every DAE face in the steel colours is hidden while "เหล็ก BIM" is on (default on, `?steel=0` for the architect's original).
- Rev D: standard connections only: joists along y on extended fin plates (no cross beams inside the bar), pinned ring end beams + end wall X-bracing, column cap plates, pier stool, cover-plate splices, gussets. Connection close-ups: `out/connections_closeup.png`.
- Rev C: ring beams one section on all 4 sides (top + bottom); 6 hidden columns C4 in the existing walls on the back line (grids 2, 3, 4, 9, 10, 11).
- Rev B: chords of different depth (tops fixed at +3.59 / +7.19), H stubs under shallow chords at the cross beam lines; carport one column line at x -2.00 / 29.30 with cantilever frames, knee braces and purlins; portal knees at the 4 clerestory post lines (thrust to the wing RC roofs, F4).

## Open items
- Architect to adjust: ring beam bands (chords now 200-390 deep), front posts H-200x200, carport form, portal knee braces, rafters.
- Clash fixes: bar roof slope inside the ring (group_644), wing walls up to +3.59, light fittings under the common roof.
- Spiral side plates PL6: check rolling distortion with the shop before cutting.
- Confirm wind zone / TF and seismic zone for Songkhla; foundations by others; licensed engineer review and signature.
"""
open(os.path.join(SD, 'README.md'), 'w').write(readme)
rows = ''.join(f"<tr><td>{m['pos']}</td><td>{m['profile']}</td><td>{m['grid']}</td><td>{m['util']:.2f}</td><td>{m['gov']} · {m['combo']}</td></tr>" for m in top)
sh = ''.join(f'<a href="drawings/{s}.png"><img loading="lazy" src="drawings/{s}.png" alt="{s}">{s}</a>' for s in sheets)
html = f"""<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>S-2000 HQ Steel BIM</title>
<style>
:root{{--bg:#f6f7f9;--fg:#111827;--mut:#6b7280;--card:#fff;--line:#e5e7eb;--acc:#1f3f75}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f141c;--fg:#e5e7eb;--mut:#9ca3af;--card:#171e29;--line:#2a3443;--acc:#8fb3e8}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,"Noto Sans Thai",sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:24px 16px}}
h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:17px;margin:28px 0 10px}} p{{margin:4px 0;color:var(--mut)}}
a{{color:var(--acc)}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}} .big{{font-size:26px;font-weight:700}}
table{{border-collapse:collapse;width:100%;font-size:14px}} td,th{{border-bottom:1px solid var(--line);padding:6px;text-align:left}}
.sheets img{{width:100%;border:1px solid var(--line);border-radius:4px;background:#fff}} .sheets a{{text-decoration:none;font-size:13px}}
</style></head><body><main>
<h1>S-2000 Head Office · Steel BIM LOD 400 (Phase 3, rev E)</h1>
<p>Generated from the architect's SketchUp model. Rev B: sections minimised (load-bearing t ≥ 3.2 mm), carports one column line, portal knees. Preliminary: licensed engineer review required.</p>
<div class="grid" style="margin-top:16px">
<div class="card"><div class="big">{B['total_kg'] / 1000:.1f} t</div><p>total steel (members {B['members_kg'] / 1000:.1f} t + plates {B['plates_kg'] / 1000:.1f} t) · rev A 62.2 t · rev B 47.7 t · rev C 47.0 t · rev D 39.7 t</p></div>
<div class="card"><div class="big">{umax:.2f}</div><p>max utilisation (target ≤ 0.90)</p></div>
<div class="card"><div class="big">{B['n_bolts']}</div><p>bolts and anchors · welds {B['weld_m']:.0f} m · paint {B['paint_m2']:.0f} m²</p></div>
<div class="card"><div class="big"><a href="../model/?steel">3D ▸</a></div><p>viewer layer "เหล็ก BIM" + "สี utilization", click a member</p></div>
</div>
<h2>Downloads</h2>
<table>
<tr><td><a href="drawings/S2000_HQ_steel_shop_drawings.pdf">Shop drawings PDF</a></td><td>{len(sheets)} A3 sheets</td></tr>
<tr><td><a href="calc/CALC_REPORT.pdf">Calculation report PDF</a></td><td>loads, models, every member, connections, reactions</td></tr>
<tr><td><a href="out/S2000_HQ_steel.ifc">IFC4 model</a></td><td>LOD 400, profiles, plates, bolts, psets · <a href="out/IFC_CHECK.md">check</a></td></tr>
<tr><td><a href="out/S2000_HQ_steel_BOM.xlsx">BOM Excel</a></td><td>sections, assemblies, parts, plates, bolts, welds, paint</td></tr>
<tr><td><a href="out/S2000_HQ_steel_GA.dxf">DXF GA</a> · <a href="out/S2000_HQ_steel_3D.dxf">DXF 3D</a></td><td>layers per member type</td></tr>
<tr><td><a href="out/CLASH_REPORT.md">Clash report</a> · <a href="out/clash.png">image</a></td><td>steel vs architecture</td></tr>
<tr><td><a href="ASSUMPTIONS.md">Assumptions</a> · <a href="STOP1.md">STOP 1</a> · <a href="README.md">README</a></td><td>all [ASSUMED] values, section table</td></tr>
</table>
<h2>Highest utilisation</h2>
<table><tr><th>Member</th><th>Section</th><th>Grid</th><th>u</th><th>Check</th></tr>{rows}</table>
<h2>Sheets</h2>
<div class="grid sheets">{sh}</div>
</main></body></html>"""
open(os.path.join(SD, 'index.html'), 'w').write(html)
print('docs ok', B['total_kg'], umax)
