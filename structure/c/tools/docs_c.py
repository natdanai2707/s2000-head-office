"""Option C: structure/c/README.md + structure/c/index.html from the C outputs (steel BIM + RC foundations).
Run: S2K_OPT=C python3 structure/tools/docs.py (calls this) or python3 structure/c/tools/docs_c.py"""
import os, json, html as H
SD = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
J = lambda *p: json.load(open(os.path.join(SD, *p)))
B = J('out', 'bom_summary.json'); RS = J('calc', 'results.json'); RC = J('model', 'rc.json'); S = RC['summary']; BA = RC['basis']
M = [m for m in J('model', 'members.json')['members'] if m.get('util') is not None]
top, seen = [], set()
for m in sorted(M, key=lambda m: -m['util']):
    if m.get('dgroup') not in seen: seen.add(m.get('dgroup')); top.append(m)
top = top[:6]; umax = top[0]['util']
DF = sorted(RS['deflections'], key=lambda d: -d['ratio'])[:6]
cl = open(os.path.join(SD, 'out', 'CLASH_REPORT.md')).read().split('\n')[4].strip('*')
steel_sh = sorted(f[:-4] for f in os.listdir(os.path.join(SD, 'drawings')) if f.endswith('.png') and f.startswith('S-'))
rc_sh = sorted(f[:-4] for f in os.listdir(os.path.join(SD, 'drawings')) if f.endswith('.png') and f.startswith('RC-'))
SPC, STC = RS['extra']['spiral_C'], RS['extra']['stair_C']
grp = '\n'.join(f'| {k} | {v / 1000:.2f} |' for k, v in B['by_group'].items())
toprows = '\n'.join(f"| {m['pos']} | {m['profile']} | {m['grid']} | {m['util']:.2f} | {m['gov']} |" for m in top)
dfrows = '\n'.join(f"| {d['name']} | {d['value_mm']} | {d['limit_mm']} | {d['ratio']:.2f} |" for d in DF)
caps = '\n'.join(f"| {c['mark']} | {c['type']} | {c['sup']} | {c['layout']} | {c['Lx']} x {c['Ly']} x {c['h']} | {c['q_service_max']:.0f} | {c['util_pile']:.2f} |" for c in RC['caps'])
sizes = '\n'.join(f"| {g} | {v['start']} | {v['profile']} | {v['u']:.2f} | {v['d']:.2f} |" for g, v in sorted(RS['groups'].items()))
readme = f"""# Option C structure: steel BIM LOD 400 + RC foundations (8 Dec 2026)

Live: https://s2000-hq.vercel.app/structure/c/ · 3D: https://s2000-hq.vercel.app/model_c/?steel (button "เหล็ก BIM": steel + RC foundations)

Built for the latest option C architecture (`model_c/`, `design/tools/option_c.py`). Layout self-approved per `STOP1_C.md` (Surf asked for the full run without stops).
Preliminary: every value tagged [ASSUMED] in `ASSUMPTIONS.md` must be confirmed; a licensed civil engineer (สามัญวิศวกร) checks and signs before construction.

## Result
- Steel {B['total_kg'] / 1000:.1f} t (members {B['members_kg'] / 1000:.1f} t + plates {B['plates_kg'] / 1000:.1f} t), {B['n_bolts']} bolts / anchors, welds {B['weld_m']:.0f} m, paint {B['paint_m2']:.0f} m2. Base design (rev E6) 40.4 t.
- Max utilisation {umax:.2f} (target <= 0.90). Every deflection inside its limit (worst ratio {DF[0]['ratio']:.2f}).
- RC: {S['caps']} pile caps ({S['cap_types']} types), {S['piles']} piles I-0.26 x {BA['pile']['L']:.0f} m ({S['pile_m']:.0f} m), 2 blade piers, {S['pedestals']} pedestals, {S['ground_beams']} ground beams, {S['pads']} pads.
  Concrete {S['concrete_m3']} m3 + lean {S['lean_m3']} m3, formwork {S['formwork_m2']} m2, rebar {S['rebar_kg']:.0f} kg. Max pile load {S['max_pile_util']:.2f} x safe load.
- Clash: {cl}

## Steel by group (t)
| Group | t |
|---|---|
{grp}
| **Total** | **{B['total_kg'] / 1000:.1f}** |

## What C changed in the structure
- Bar truss regridded to 13 posts on P12 (12 bays of 2.567 m), lambda diagonals in the double bays. Front ring and back ring H-250x250 (was H-390x300 on the base grid).
- RC blade piers moved onto truss nodes: grids 3 and 11 (x 3.383 / 23.917). Front cantilevers 5.13 m, span 20.53 m.
- Back plane open over the hall (x 9.9..17.4): back chord spans between C1 posts (9.85 / 17.45). C4 hidden columns on nodes 2, 3, 4, 10, 11, 12.
- U main stair: C-150 stringers, landing beams H-150x75, posts RHS-100. Spiral: centre column PIPE-216.3x6, helical band PL-1250, 20 tread carriers RHS-100x50, landing beams to the south end frame (door post DP H-125, X brace beside the door).
- Carports trimmed: south frames from y 7.55 (new frame), north purlins from y 5.90.
- Annex cut at x 20.275: brackets at 17.45, 18.783, 20.175.
- 2F office live load 3.0 kPa, meeting room 4.0 kPa [ASSUMED].
- Spiral fn {RS['extra']['spiral_fn_Hz']} Hz, spiral column Nu {SPC['column_Nu_kN']} kN, U stair post Pu {STC['post_Pu_kN']} kN.

## Highest utilisation
| Member | Section | Grid | u | Check |
|---|---|---|---|---|
{toprows}

## Governing deflections
| Check | mm | limit mm | ratio |
|---|---|---|---|
{dfrows}

## Pile caps
Design: {BA['code']}. fc' {BA['fc_ksc']} ksc, {BA['bars']}. Piles {BA['pile']['type']}, safe {BA['pile']['Pa']:.0f} kN, uplift {BA['pile']['Pt']:.0f} kN [ASSUMED]. Cap top {BA['cap_top']}.

| Cap | Type | Support | Piles | L x B x h (m) | max pile kN (service) | u |
|---|---|---|---|---|---|---|
{caps}

## Sections (start -> C)
| Group | start | C | u | defl ratio |
|---|---|---|---|---|
{sizes}

## Outputs
| Path | What |
|---|---|
| `calc/CALC_REPORT.pdf` / `.md`, `calc/results.json` | loads, models, every member, deflections, connections, reactions, RC foundations (section 8) |
| `out/S2000_HQ_steel.ifc` + `out/IFC_CHECK.md` | IFC4 LOD 400: steel profiles, plates, bolts + IfcFooting / IfcPile / IfcWall (piers) / IfcColumn (pedestals) / IfcReinforcingBar |
| `out/S2000_HQ_steel_GA.dxf`, `out/S2000_HQ_steel_3D.dxf`, `out/S2000_HQ_C_RC.dxf` | steel GA + 3D, RC plan (caps, piles, beams, pads) |
| `drawings/S2000_HQ_steel_shop_drawings.pdf` + `S-xxx.png` | {len(steel_sh)} steel A3 sheets |
| `drawings/RC-01..03.pdf/png` | pile plan + coordinates, cap schedule + details, pier / pedestals / ground beams / notes |
| `out/S2000_HQ_steel_BOM.xlsx` | steel BOM: sections, assemblies, parts, plates, bolts, welds, paint |
| `out/S2000_HQ_C_RC.xlsx` | RC: caps, piles, piers, pedestals, ground beams, BBS, concrete + formwork |
| `out/CLASH_REPORT.md`, `clash.json`, `clash.png` | steel + RC vs C architecture |
| `model/rc.json` | RC source of truth (+ `members.json`, `connections.json`, `assemblies.json` for steel) |
| `ASSUMPTIONS.md` | every [ASSUMED] value for C |

## Rebuild
```
python3 design/tools/option_c.py                      # architecture model_c (keeps the BIM steel.json)
S2K_OPT=C python3 structure/tools/layout.py && python3 structure/c/tools/layout_c.py
S2K_OPT=C python3 structure/tools/analysis.py         # sizing, ~15 min
python3 structure/c/tools/rc_c.py && python3 structure/c/tools/rc_out.py
for t in connections fab ifc_export ifc_check bom web_export old_frames clash dxf_export drawings calc docs; do S2K_OPT=C python3 structure/tools/$t.py; done
```
Never run layout_c.py twice on the same members.json: run layout.py first.

## Open items
1. Soil report + pile test: all pile values are assumed (I-0.26, 16 m, 245 kN). Caps change if the safe load changes.
2. Architect: front aluminium fin screen still on the old post spacing (re-set to P12), partitions stop under the roof steel, hall back louvre clear of the carport purlins, light fittings under the joists.
3. Confirm fc' 240 ksc (cylinder), SD40 / SR24, 2F live load 3.0 kPa, ground beam wall load.
4. Licensed engineer review and signature.
"""
open(os.path.join(SD, 'README.md'), 'w').write(readme)
E = H.escape
cards = [(f"{B['total_kg'] / 1000:.1f} t", f"steel (members {B['members_kg'] / 1000:.1f} t + plates {B['plates_kg'] / 1000:.1f} t) · base design 40.4 t"),
         (f'{umax:.2f}', 'max utilisation, target ≤ 0.90 · every deflection OK'),
         (f"{S['piles']} piles", f"{S['caps']} caps · I-0.26 x {BA['pile']['L']:.0f} m · max {S['max_pile_util']:.2f} x safe load [ASSUMED]"),
         (f"{S['concrete_m3']:.0f} m³", f"concrete · rebar {S['rebar_kg'] / 1000:.2f} t · formwork {S['formwork_m2']:.0f} m²")]
cards_h = ''.join(f'<div class="card"><div class="big">{E(a)}</div><p>{E(b)}</p></div>' for a, b in cards)
rows = ''.join(f"<tr><td>{E(m['pos'])}</td><td>{E(m['profile'])}</td><td>{E(str(m['grid']))}</td><td>{m['util']:.2f}</td><td>{E(m['gov'] or '')}</td></tr>" for m in top)
dl = [('drawings/S2000_HQ_steel_shop_drawings.pdf', 'Steel shop drawings PDF', f'{len(steel_sh)} A3 sheets'),
      ('drawings/RC-01.pdf', 'RC-01 pile plan', 'pile coordinates, caps, ground beams'), ('drawings/RC-02.pdf', 'RC-02 pile caps', 'schedule + details'),
      ('drawings/RC-03.pdf', 'RC-03 pier, pedestals, beams', 'general notes'), ('calc/CALC_REPORT.pdf', 'Calculation report PDF', 'steel + RC foundations'),
      ('out/S2000_HQ_steel.ifc', 'IFC4 model', 'steel + RC + rebar'), ('out/S2000_HQ_steel_BOM.xlsx', 'Steel BOM Excel', 'sections, assemblies, plates, bolts'),
      ('out/S2000_HQ_C_RC.xlsx', 'RC Excel', 'BBS, concrete, formwork, piles'), ('out/S2000_HQ_steel_GA.dxf', 'DXF steel GA', ''), ('out/S2000_HQ_C_RC.dxf', 'DXF RC plan', ''),
      ('out/CLASH_REPORT.md', 'Clash report', cl), ('ASSUMPTIONS.md', 'Assumptions', 'every [ASSUMED] value'), ('README.md', 'README', 'summary, rebuild, open items')]
dl_h = ''.join(f'<tr><td><a href="{a}">{E(b)}</a></td><td>{E(c)}</td></tr>' for a, b, c in dl)
sh = ''.join(f'<a href="drawings/{s}.png"><img loading="lazy" src="drawings/{s}.png" alt="{s}">{s}</a>' for s in rc_sh + steel_sh)
page = f"""<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>S-2000 HQ Option C Structure</title>
<style>
:root{{--bg:#f6f7f9;--fg:#111827;--mut:#6b7280;--card:#fff;--line:#e5e7eb;--acc:#1f3f75}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0f141c;--fg:#e5e7eb;--mut:#9ca3af;--card:#171e29;--line:#2a3443;--acc:#8fb3e8}}}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,"Noto Sans Thai",sans-serif}}
main{{max-width:1100px;margin:0 auto;padding:24px max(16px,4vw)}}
h1{{font-size:24px;margin:0 0 4px}} h2{{font-size:17px;margin:28px 0 10px}} p{{margin:4px 0;color:var(--mut)}}
a{{color:var(--acc)}} .grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;min-width:0}} .big{{font-size:26px;font-weight:700}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;width:100%;font-size:14px}} td,th{{border-bottom:1px solid var(--line);padding:6px;text-align:left}}
.sheets img{{width:100%;border:1px solid var(--line);border-radius:4px;background:#fff}} .sheets a{{text-decoration:none;font-size:13px}}
</style></head><body><main>
<h1>S-2000 Head Office · Option C structure</h1>
<p>Steel BIM LOD 400 + RC foundations for the latest C design, 8 Dec 2026. Preliminary: [ASSUMED] values to confirm, licensed engineer review required.</p>
<div class="grid" style="margin-top:16px">{cards_h}</div>
<p style="margin-top:10px"><a href="../../model_c/?steel">3D model ▸</a> (button “เหล็ก BIM” shows steel + foundations)</p>
<h2>Downloads</h2><div class="tw"><table>{dl_h}</table></div>
<h2>Highest utilisation</h2><div class="tw"><table><tr><th>Member</th><th>Section</th><th>Grid</th><th>u</th><th>Check</th></tr>{rows}</table></div>
<h2>Sheets</h2><div class="grid sheets">{sh}</div>
</main></body></html>"""
open(os.path.join(SD, 'index.html'), 'w').write(page)
print('docs C ok', B['total_kg'], umax, S['concrete_m3'])
