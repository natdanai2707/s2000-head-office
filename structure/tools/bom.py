"""BOM: steel by section / assembly / part, plates, bolts, welds, paint. Writes structure/out/S2000_HQ_steel_BOM.xlsx
(and bom_summary.json for the report). Steel only: the project has no RC in scope, so the bar bending schedule (BBS) is empty."""
import os, sys, json, math, collections
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); M = [m for m in D['members'] if not m.get('nonstructural') and m['role'] != 'deck']
C = json.load(open(os.path.join(SD, 'model', 'connections.json')))
A = json.load(open(os.path.join(SD, 'model', 'assemblies.json')))
GN = dict(BAR='Bar 2F truss', CR='Common roof', CP='Carports', SS='Spiral stair', MS='Main stair', SP='Spiral stair')
STOCK = 12.0; WASTE = 0.05
def perim(p):
    if p.startswith('PL'): B, t = map(float, p[3:].split('x')); return 2 * (B + t) / 1000
    s = sec(p)
    return {'H': (2 * s['H'] + 4 * s['B'] - 2 * s['tw']), 'RHS': 2 * (s['H'] + s['B']), 'PIPE': math.pi * s['H'], 'C': 2 * (s['H'] + 2 * s['B'] + 2 * s.get('C', 0)), 'L': 4 * s['B']}[s['shape']] / 1000
wb = Workbook(); hdr = Font(bold=True, color='FFFFFF'); fill = PatternFill('solid', fgColor='1F2937'); thin = Side(style='thin', color='BBBBBB')
def sheet(title, cols, rows, widths=None, total=None):
    ws = wb.create_sheet(title); ws.append(cols)
    for c in ws[1]: c.font = hdr; c.fill = fill; c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    for r in rows: ws.append(r)
    if total: ws.append(total); [setattr(c, 'font', Font(bold=True)) for c in ws[ws.max_row]]
    for i, w in enumerate(widths or [16] * len(cols)): ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = 'A2'
    for row in ws.iter_rows(min_row=1, max_row=ws.max_row):
        for c in row: c.border = Border(top=thin, bottom=thin, left=thin, right=thin)
    return ws
# ---------- by section
bysec = collections.OrderedDict()
for m in sorted(M, key=lambda m: m['profile']):
    if m['group'] == 'SS': key = (m['profile'], 'plate (DAE shape)')
    else: key = (m['profile'], 'grade SS400' if m['profile'].startswith('H') else 'STKR400 / SSC400')
    r = bysec.setdefault(key, dict(n=0, L=0.0, kg=0.0, paint=0.0, groups=set()))
    r['n'] += len(m['pieces']); r['L'] += sum(p['cutL'] for p in m['pieces']); r['kg'] += m['kg']; r['groups'].add(GN[m['group']])
    r['paint'] += (perim(m['profile']) * sum(p['cutL'] for p in m['pieces'])) if m['group'] != 'SS' else m.get('area', 0)
rows = []
for (p, g), r in bysec.items():
    kgm = sec(p)['kgm'] if not p.startswith(('PL', 'DECK')) else ''
    bars = math.ceil(r['L'] * (1 + WASTE) / STOCK) if kgm else ''
    rows.append([p, g, ', '.join(sorted(r['groups'])), r['n'], round(r['L'], 2), kgm, round(r['kg'], 1), bars, round(r['paint'], 1)])
tot_mem = round(sum(r['kg'] for r in bysec.values()), 1)
sheet('By section', ['Section', 'Grade', 'Used in', 'Pieces', 'Total cut length (m)', 'kg/m', 'Weight (kg)', f'Stock bars {STOCK:.0f} m (+{WASTE:.0%})', 'Paint area (m2)'], rows,
      [22, 18, 30, 8, 14, 8, 12, 14, 12], ['TOTAL members', '', '', sum(r[3] for r in rows), round(sum(r[4] for r in rows), 1), '', tot_mem, sum(r[7] or 0 for r in rows), round(sum(r[8] for r in rows), 1)])
# ---------- by assembly
rows = []
for a in A['assemblies']:
    ms = [m for m in M if m['id'] in a['members']]
    g = GN[ms[0]['group']] if ms else ''
    rows.append([a['mark'], g, a['qty'], a['kg_each'], a['kg'], ', '.join(f'{k} x{v}' for k, v in a['parts'].items())[:200]])
sheet('By assembly', ['Assembly mark', 'Group', 'Qty', 'Weight each incl. shop plates (kg)', 'Weight total (kg)', 'Parts'], rows, [14, 16, 6, 16, 14, 90],
      ['TOTAL', '', sum(r[2] for r in rows), '', round(sum(r[4] for r in rows), 1), ''])
# ---------- parts list
pc = collections.Counter(p['part'] for m in M for p in m['pieces'])
rows = []
for k, v in A['parts'].items():
    if v['profile'].startswith('PL') and v['mark'] in ('ST', 'SO', 'SI', 'SR', 'SL'): kg = next(m['kg'] for m in M for p in m['pieces'] if p['part'] == k)
    elif v['profile'].startswith(('PL', 'DECK')): continue
    else: kg = round(sec(v['profile'])['kgm'] * v['cut_mm'] / 1000, 1)
    rows.append([k, v['profile'], v['cut_mm'], v['ends'], pc[k], kg, round(kg * pc[k], 1)])
sheet('Parts', ['Part mark', 'Profile', 'Cut length (mm)', 'End cuts / notes', 'Qty', 'kg each', 'kg total'], rows, [10, 20, 12, 52, 6, 10, 12],
      ['TOTAL', '', '', '', sum(r[4] for r in rows), '', round(sum(r[6] for r in rows), 1)])
# ---------- plates
pl = collections.OrderedDict()
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] != 'plate': continue
        k = (p['t'], p['w'], p['h'], p['mark'], i['type'])
        r = pl.setdefault(k, [0, 0.0]); r[0] += 1; r[1] += p['kg']
gus = [m for m in M if m['role'] == 'gusset']
rows = [[f'PL{t}x{w}x{h}', mk, tp, n, round(kg / n, 2), round(kg, 1)] for (t, w, h, mk, tp), (n, kg) in sorted(pl.items())]
gut = [m for m in M if m['mark'] == 'KG']
rows.append(['PL2 folded gutter girth 1000', 'KG', 'carport gutter', len(gut), round(gut[0]['kg'], 1) if gut else 0, round(sum(m['kg'] for m in gut), 1)])
tot_pl = round(sum(r[5] for r in rows), 1)
sheet('Plates', ['Plate', 'Mark', 'Connection type', 'Qty', 'kg each', 'kg total'], rows, [22, 8, 14, 6, 10, 12], ['TOTAL', '', '', sum(r[3] for r in rows), '', tot_pl])
# ---------- bolts
bl = collections.Counter(); bk = collections.Counter()
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] == 'bolt': bl[(p['mark'], 'anchor' if p['L'] >= 150 else 'bolt')] += 1; bk[(p['mark'], 'anchor' if p['L'] >= 150 else 'bolt')] += p['kg']
rows = [[k, t, n, math.ceil(n * 1.05), round(bk[(k, t)], 1)] for (k, t), n in sorted(bl.items())]
sheet('Bolts', ['Bolt (size x length, grade)', 'Type', 'Qty net', 'Qty order (+5 %)', 'kg'], rows, [26, 10, 10, 14, 10], ['TOTAL', '', sum(r[2] for r in rows), sum(r[3] for r in rows), round(sum(r[4] for r in rows), 1)])
tot_bolt = round(sum(r[4] for r in rows), 1)
# ---------- welds
wl = collections.Counter()
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] == 'weld': wl[p['mark']] += p['L']
rows = [[k, round(v / 1000, 1), round(v / 1000 * (int(k.split()[1]) ** 2 / 2 * 7.85e-3) * 1.1, 1)] for k, v in sorted(wl.items())]
sheet('Welds', ['Weld', 'Length (m)', 'Deposited metal (kg, +10 %)'], rows, [20, 12, 22], ['TOTAL', round(sum(r[1] for r in rows), 1), round(sum(r[2] for r in rows), 1)])
# ---------- paint
area = sum(r[8] for r in [[0] * 8 + [x['paint']] for x in bysec.values()]) + sum(p['w'] * p['h'] * 2 / 1e6 for i in C['instances'] for p in i['parts'] if p['kind'] == 'plate')
coats = [('Zinc-rich epoxy primer', 75, 0.60), ('Epoxy MIO intermediate', 100, 0.80), ('Polyurethane top coat (steel 108/140/174, carports white)', 50, 0.55)]
rows = [[n, dft, vs, round(area, 1), round(area * dft / (vs * 1000), 1), round(area * dft / (vs * 1000) * 1.4, 1)] for n, dft, vs in coats]
sheet('Paint', ['Coat', 'DFT (um)', 'Volume solids', 'Area (m2)', 'Theoretical (L)', 'Order (L, loss 40 %)'], rows, [52, 10, 12, 12, 14, 18])
# ---------- summary (first sheet)
grp = collections.defaultdict(float)
for m in M: grp[GN[m['group']]] += m['kg']
pl_by_group = collections.defaultdict(float)
for i in C['instances']:
    m = next(x for x in M if x['id'] == i['members'][0]) if any(x['id'] == i['members'][0] for x in M) else None
    pl_by_group[GN[m['group']] if m else 'Bar 2F truss'] += i['kg_plates']
ws = wb.active; ws.title = 'Summary'
ws.append(['S-2000 Head Office · Phase 3 steel BOM']); ws['A1'].font = Font(bold=True, size=14)
ws.append(['Source: structure/model/members.json + connections.json (generated from S2000_HQ_lite3.dae). Weights = cut lengths x nominal kg/m (plate model, no root fillets).'])
ws.append([]); ws.append(['Group', 'Members (kg)', 'Connection plates (kg)', 'Total (kg)'])
for c in ws[4]: c.font = hdr; c.fill = fill
for g in GN.values(): ws.append([g, round(grp[g], 1), round(pl_by_group[g], 1), round(grp[g] + pl_by_group[g], 1)])
tot = round(sum(grp.values()) + sum(pl_by_group.values()), 1)
ws.append(['TOTAL steel', round(sum(grp.values()), 1), round(sum(pl_by_group.values()), 1), tot]); [setattr(c, 'font', Font(bold=True)) for c in ws[ws.max_row]]
ws.append([]); ws.append(['Bolts and anchors (kg)', tot_bolt]); ws.append(['Paint area (m2)', round(area, 1)]); ws.append(['Weld length (m)', round(sum(wl.values()) / 1000, 1)])
ws.append(['BBS (rebar)', 'none: RC (piers, footings, wing structure) by others, outside the steel scope'])
for col, w in zip('ABCD', (34, 16, 22, 14)): ws.column_dimensions[col].width = w
os.makedirs(os.path.join(SD, 'out'), exist_ok=True)
wb.save(os.path.join(SD, 'out', 'S2000_HQ_steel_BOM.xlsx'))
summ = dict(total_kg=tot, members_kg=round(sum(grp.values()), 1), plates_kg=round(sum(pl_by_group.values()), 1), bolts_kg=tot_bolt, paint_m2=round(area, 1),
            weld_m=round(sum(wl.values()) / 1000, 1), by_group={g: round(grp[g] + pl_by_group[g], 1) for g in GN.values()},
            by_section=[dict(section=k[0], L=round(v['L'], 1), kg=round(v['kg'], 1)) for k, v in bysec.items()], n_bolts=sum(bl.values()))
json.dump(summ, open(os.path.join(SD, 'out', 'bom_summary.json'), 'w'), indent=1)
print(json.dumps({k: v for k, v in summ.items() if k != 'by_section'}, indent=1))
