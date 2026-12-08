"""Option C RC outputs from structure/c/model/rc.json:
  out/S2000_HQ_C_RC.xlsx  (Summary, Pile caps, Piles, Piers + pedestals, Ground beams, BBS, Concrete & formwork)
  out/S2000_HQ_C_RC.dxf   (pile + foundation plan, layers RC-CAP / RC-PILE / RC-PIER / RC-PED / RC-GB / RC-PAD / RC-TEXT / RC-GRID)
  drawings/RC-01..RC-03 .pdf + .png (A3: foundation plan + pile coordinates, pile cap schedule + details, pier / pedestal / ground beam details + notes)
Run after rc_c.py: python3 structure/c/tools/rc_out.py"""
import os, json, collections, math
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c')
RC = json.load(open(os.path.join(SD, 'model', 'rc.json'))); D = json.load(open(os.path.join(SD, 'model', 'members.json')))
OUT = os.path.join(SD, 'out'); DR = os.path.join(SD, 'drawings'); os.makedirs(OUT, exist_ok=True); os.makedirs(DR, exist_ok=True)
GX = D['grids']['x']; GY = {k: v for k, v in D['grids']['y'].items() if v < 34}
B = RC['basis']
# ====================================================================== Excel
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
wb = Workbook(); hdr = Font(bold=True, color='FFFFFF'); fill = PatternFill('solid', fgColor='334155'); asm = PatternFill('solid', fgColor='FDE68A')
def sheet(name, cols, rows, widths=None):
    ws = wb.create_sheet(name); ws.append(cols)
    for c in ws[1]: c.font = hdr; c.fill = fill; c.alignment = Alignment(wrap_text=True, vertical='center')
    for r in rows: ws.append(r)
    for i, w in enumerate(widths or [14] * len(cols)): ws.column_dimensions[chr(65 + i) if i < 26 else 'A' + chr(65 + i - 26)].width = w
    ws.freeze_panes = 'A2'; return ws
ws = wb.active; ws.title = 'Summary'
S = RC['summary']
rows = [('S-2000 Head Office, option C: RC foundations', ''), ('Status', 'preliminary design for production planning; soil, piles and concrete values are [ASSUMED] (yellow) until a soil report and a pile load test exist; a licensed engineer must check and sign'),
        ('Code', B['code']), ('Concrete', f"fc' {B['fc_ksc']} ksc cylinder ({B['fc_MPa']} MPa) [ASSUMED]"), ('Reinforcement', B['bars']),
        ('Cover (m)', ', '.join(f'{k} {v}' for k, v in B['cover'].items())), ('Piles', f"{B['pile']['type']}, L {B['pile']['L']} m, safe load {B['pile']['Pa']:.0f} kN (25 t), uplift {B['pile']['Pt']:.0f} kN, spacing {B['pile']['spacing']} [ASSUMED]"),
        ('Cap top', f"{B['cap_top']} (site grade 0.00, 1F +0.59)"), ('Pads under stair posts', f"bearing on compacted fill qa {B['pad_qa_kPa']} kPa [ASSUMED]"), ('', ''),
        ('Pile caps', S['caps']), ('Cap types', S['cap_types']), ('Piles (no.)', S['piles']), ('Piles (m)', S['pile_m']), ('RC piers', S['piers']), ('Pedestals', S['pedestals']),
        ('Ground beams', S['ground_beams']), ('Pad footings', S['pads']), ('Concrete fc 240 (m3)', S['concrete_m3']), ('Lean concrete (m3)', S['lean_m3']), ('Formwork (m2)', S['formwork_m2']),
        ('Reinforcement (kg)', S['rebar_kg']), ('Max pile utilisation', S['max_pile_util'])]
for r in rows: ws.append(list(r))
for r in (4, 7, 9): ws.cell(r, 2).fill = asm
ws.column_dimensions['A'].width = 26; ws.column_dimensions['B'].width = 110
ws.append([]); ws.append(['Reinforcement by size', 'kg'])
for k, v in RC['rebar_kg'].items(): ws.append([k, v])
sheet('Pile caps', ['Mark', 'Type', 'Support', 'x', 'y', 'Piles', 'Layout', 'Lx', 'Ly', 'h', 'Top', 'P service kN', 'Pu kN', 'Max pile kN', 'Min pile kN', 'Pile util', 'Mu x kNm', 'Mu y kNm', 'u flex', 'u shear (max)', 'Bottom x', 'Bottom y'],
      [[c['mark'], c['type'], c['sup'], c['x'], c['y'], c['n'], c['layout'], c['Lx'], c['Ly'], c['h'], c['top'], c['loads']['P'], c['loads']['Pu'], c['q_service_max'], c['q_service_min'], c['util_pile'],
        c['checks'][0]['Mu'], c['checks'][1]['Mu'], max(k.get('u_flex', 0) for k in c['checks']), max(k['u_shear'] for k in c['checks']),
        next(b['pos'] for b in c['bars'] if b['mark'] == 'Bx'), next(b['pos'] for b in c['bars'] if b['mark'] == 'By')] for c in RC['caps']], [6, 6, 16] + [8] * 17 + [26, 26])
sheet('Piles', ['Pile', 'Cap', 'x', 'y', 'Cut-off', 'Length m', 'Tip'], [[p['id'], p['cap'], p['x'], p['y'], p['cutoff'], p['L'], round(p['cutoff'] - p['L'], 2)] for p in RC['piles']], [10, 6, 9, 9, 9, 9, 9])
sheet('Piers + pedestals', ['Mark', 'Kind', 'x', 'y', 'Section', 'Bottom', 'Top', 'Pu kN', 'Mu kNm', 'P-M util', 'Bars'],
      [[p['mark'], 'blade pier', p['x'], '0-2.11', '300x2110', p['z0'], p['z1'], p['Pu'], p['Mu_in'], max(p['u_PM_in'], p['u_PM_out']), '; '.join(b['pos'] for b in p['bars'])] for p in RC['piers']] +
      [[p['mark'], f"pedestal {p.get('type')}", p['x'], p['y'], f"{p['w']}x{p['w']}", p['z0'], p['z1'], p['Pu'], p['Mu'], p['u'], '; '.join(b['pos'] for b in p['bars'])] for p in RC['pedestals']], [8, 14, 8, 8, 10, 8, 8, 8, 8, 8, 60])
sheet('Ground beams', ['Mark', 'Between', 'L c/c', 'L clear', 'b', 'h', 'Wall load kN/m', 'Mu kNm', 'u flex', 'Vu kN', 'u shear', 'Bottom', 'Top', 'Stirrups'],
      [[g['mark'], g['name'], g['L_cc'], g['L_clear'], g['bw'], g['h'], g['w_line'], g['Mu'], g['u_flex'], g['Vu'], g['u_shear'], g['bars'][0]['pos'], g['bars'][1]['pos'], g['bars'][2]['pos']] for g in RC['ground_beams']],
      [6, 34, 8, 8, 6, 6, 10, 8, 8, 8, 8, 16, 16, 16])
ws = sheet('BBS', ['Element', 'Member / type', 'Bar mark', 'Shape code (BS 8666)', 'Size', 'A m', 'B m', 'C m', 'Cut length m', 'No. per member', 'No. of members', 'Total no.', 'Spacing m', 'Position', 'Weight kg'],
           [[r['element'], r['member'], r['bar'], r['shape'], r['size'], r['A'], r['B'], r['C'], r['L'], r['n_per'], r['count'], r['n'], r['s'], r['pos'], r['kg']] for r in RC['bbs']], [12, 10, 12, 10, 7, 7, 7, 7, 9, 9, 9, 8, 8, 34, 9])
n = ws.max_row; ws.append(['Total', '', '', '', '', '', '', '', '', '', '', '', '', '', f'=SUM(O2:O{n})'])
ws.append([]); ws.append(['Shape codes: 00 straight, 11 L-bar (A + B), 21 U-bar (A + B + C), 51 closed link (2(A + B) + hooks). Lengths are cut lengths before bend deductions (conservative).'])
sheet('Concrete & formwork', ['Element', 'No.', 'Concrete fc 240 m3', 'Formwork m2', 'Lean concrete m3'],
      [[k, v['n'], v['conc'], v['form'], v['lean']] for k, v in RC['quantities'].items()] + [['Total', sum(v['n'] for v in RC['quantities'].values()), S['concrete_m3'], S['formwork_m2'], S['lean_m3']]], [18, 8, 18, 14, 16])
if RC.get('posts_on_caps'): sheet('Notes', ['Support', 'Cap', 'Note'], [[p['sup'], p['cap'], p['note']] for p in RC['posts_on_caps']], [18, 8, 70])
wb.save(os.path.join(OUT, 'S2000_HQ_C_RC.xlsx'))
# ====================================================================== DXF
import ezdxf
doc = ezdxf.new('R2010'); msp = doc.modelspace()
for nm, col in (('RC-CAP', 3), ('RC-PILE', 1), ('RC-PIER', 5), ('RC-PED', 6), ('RC-GB', 4), ('RC-PAD', 2), ('RC-TEXT', 7), ('RC-GRID', 8)): doc.layers.add(nm, color=col)
def rect(x0, y0, x1, y1, layer): msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={'layer': layer})
for k, x in GX.items():
    msp.add_line((x, -3), (x, 26), dxfattribs={'layer': 'RC-GRID'}); msp.add_text(k, height=0.3, dxfattribs={'layer': 'RC-GRID'}).set_placement((x, -3.6))
for k, y in GY.items():
    if y > 26: continue
    msp.add_line((-8, y), (35, y), dxfattribs={'layer': 'RC-GRID'}); msp.add_text(k, height=0.3, dxfattribs={'layer': 'RC-GRID'}).set_placement((-8.8, y))
for c in RC['caps']:
    rect(c['x'] - c['Lx'] / 2, c['y'] - c['Ly'] / 2, c['x'] + c['Lx'] / 2, c['y'] + c['Ly'] / 2, 'RC-CAP')
    msp.add_text(f"{c['mark']} {c['type']}", height=0.18, dxfattribs={'layer': 'RC-TEXT'}).set_placement((c['x'] - c['Lx'] / 2, c['y'] + c['Ly'] / 2 + 0.08))
for p in RC['piles']:
    rect(p['x'] - 0.13, p['y'] - 0.13, p['x'] + 0.13, p['y'] + 0.13, 'RC-PILE'); msp.add_line((p['x'] - 0.13, p['y'] - 0.13), (p['x'] + 0.13, p['y'] + 0.13), dxfattribs={'layer': 'RC-PILE'})
for p in RC['piers']: rect(p['x'] - 0.15, 0.0, p['x'] + 0.15, 2.11, 'RC-PIER')
for p in RC['pedestals']: rect(p['x'] - p['w'] / 2, p['y'] - p['w'] / 2, p['x'] + p['w'] / 2, p['y'] + p['w'] / 2, 'RC-PED')
for g in RC['ground_beams']:
    a, b = np.array(g['a']), np.array(g['b']); dv = (b - a) / np.linalg.norm(b - a); nv = np.array([-dv[1], dv[0]]) * 0.15
    msp.add_lwpolyline([tuple(a + nv), tuple(b + nv)], dxfattribs={'layer': 'RC-GB'}); msp.add_lwpolyline([tuple(a - nv), tuple(b - nv)], dxfattribs={'layer': 'RC-GB'})
for p in RC['pads']: rect(p['x'] - p['B'] / 2, p['y'] - p['B'] / 2, p['x'] + p['B'] / 2, p['y'] + p['B'] / 2, 'RC-PAD')
doc.saveas(os.path.join(OUT, 'S2000_HQ_C_RC.dxf'))
# ====================================================================== drawings (A3 landscape 420 x 297 mm)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon as MPoly
plt.rcParams['font.family'] = ['DejaVu Sans', 'Loma']
def sheet_fig(no, title):
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, 420); bg.set_ylim(0, 297); bg.axis('off')
    bg.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=0.8)); bg.add_patch(Rectangle((290, 10), 120, 26, fill=False, lw=0.6))
    bg.text(293, 31, 'S-2000 HEAD OFFICE  option C', fontsize=7, weight='bold'); bg.text(293, 25, title, fontsize=6.5)
    bg.text(293, 19, 'RC foundations  preliminary, values [ASSUMED] until soil report / pile test', fontsize=5)
    bg.text(293, 13, f'sheet {no}    8 Dec 2026    to be checked + signed by a licensed engineer (สามัญวิศวกร/ภาคีวิศวกร)', fontsize=4.5)
    bg.text(398, 31, no, fontsize=12, weight='bold', ha='right'); return fig, bg
def vp(fig, x, y, w, h, xl, yl, title):
    ax = fig.add_axes([x / 420, y / 297, w / 420, h / 297]); ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, fontsize=7, loc='left', weight='bold'); return ax
# ---- RC-01 foundation plan
fig, bg = sheet_fig('RC-01', 'Foundation + pile plan 1:150, pile coordinates')
ax = vp(fig, 14, 14, 270, 268, (-9.0, 35.0), (-3.2, 34.5), 'FOUNDATION PLAN 1:150  (cap top -0.30, piles I-0.26 L 16 m [ASSUMED])')
for k, x in GX.items():
    ax.plot([x, x], [-2.2, 34.0], color='#bbb', lw=0.3, ls=(0, (6, 3))); ax.text(x, -2.8, k, ha='center', fontsize=4.5, bbox=dict(boxstyle='circle', fc='w', lw=0.4))
for k, y in GY.items():
    ax.plot([-7.5, 34.5], [y, y], color='#bbb', lw=0.3, ls=(0, (6, 3))); ax.text(-8.2, y, k, va='center', fontsize=4.5, bbox=dict(boxstyle='circle', fc='w', lw=0.4))
CT = {t: plt.cm.tab10(i % 10) for i, t in enumerate(sorted({c['type'] for c in RC['caps']}))}
for g in RC['ground_beams']:
    a, b = np.array(g['a']), np.array(g['b']); dv = (b - a) / np.linalg.norm(b - a); nv = np.array([-dv[1], dv[0]]) * 0.15
    ax.add_patch(MPoly([a + nv, b + nv, b - nv, a - nv], fc='#e5e7eb', ec='#475569', lw=0.4)); m = (a + b) / 2; ax.text(m[0], m[1] + 0.25, g['mark'], fontsize=3.5, ha='center')
for c in RC['caps']:
    ax.add_patch(Rectangle((c['x'] - c['Lx'] / 2, c['y'] - c['Ly'] / 2), c['Lx'], c['Ly'], fc=(*CT[c['type']][:3], 0.25), ec='k', lw=0.5))
    ax.text(c['x'] + c['Lx'] / 2 + 0.08, c['y'] + c['Ly'] / 2, f"{c['mark']}\n{c['type']}", fontsize=3.3, va='top')
for p in RC['piles']: ax.add_patch(Rectangle((p['x'] - 0.13, p['y'] - 0.13), 0.26, 0.26, fc='k', ec='k', lw=0.2))
for p in RC['piers']: ax.add_patch(Rectangle((p['x'] - 0.15, 0.0), 0.30, 2.11, fc='#94a3b8', ec='k', lw=0.5)); ax.text(p['x'], 2.3, p['mark'], fontsize=4, ha='center', weight='bold')
for p in RC['pedestals']: ax.add_patch(Rectangle((p['x'] - p['w'] / 2, p['y'] - p['w'] / 2), p['w'], p['w'], fc='none', ec='#7c3aed', lw=0.4))
for p in RC['pads']: ax.add_patch(Rectangle((p['x'] - p['B'] / 2, p['y'] - p['B'] / 2), p['B'], p['B'], fc='#fde68a', ec='k', lw=0.4)); ax.text(p['x'], p['y'] - p['B'] / 2 - 0.25, p['mark'], fontsize=3.3, ha='center')
ax.plot([-1.75, 29.05, 29.05, -1.75, -1.75], [0.15, 0.15, 6.05, 6.05, 0.15], color='#2563eb', lw=0.4, ls='--'); ax.text(13.65, 3.1, 'bar 2F above (steel truss)', fontsize=4.5, color='#2563eb', ha='center')
cs = sorted(RC['piles'], key=lambda p: (p['cap'], p['id']))
t = bg.inset_axes([290 / 420, 40 / 297, 118 / 420, 245 / 297]) if False else None
yy = 282; bg.text(292, yy, 'PILE COORDINATES (m, x along the road, y to the factory)', fontsize=5, weight='bold'); yy -= 4
col = 0
for i, p in enumerate(cs):
    xx = 292 + col * 39; bg.text(xx, yy, f"{p['id']:7s} {p['x']:7.2f} {p['y']:6.2f}", fontsize=3.6, family='monospace'); yy -= 3.1
    if yy < 42: yy = 278; col += 1
fig.savefig(os.path.join(DR, 'RC-01.pdf')); fig.savefig(os.path.join(DR, 'RC-01.png'), dpi=110); plt.close(fig)
# ---- RC-02 pile cap schedule + typical details
fig, bg = sheet_fig('RC-02', 'Pile cap schedule + details 1:25')
ctypes = collections.OrderedDict()
for c in RC['caps']: ctypes.setdefault(c['type'], []).append(c)
yy = 282; bg.text(14, yy, 'PILE CAP SCHEDULE', fontsize=6, weight='bold'); yy -= 5
hd = f"{'type':5s} {'no':>3s} {'piles':>5s} {'Lx x Ly x h (m)':>17s}  {'bottom along x':22s} {'bottom along y':22s} {'top':18s} {'used at':s}"
bg.text(14, yy, hd, fontsize=4.2, family='monospace', weight='bold'); yy -= 3.6
for t_, cs in ctypes.items():
    c = cs[0]; top = ', '.join(b['pos'].replace('top ', '') for b in c['bars'] if b['mark'].startswith('T')) or '-'
    bx = next(b['pos'].replace('bottom ', '') for b in c['bars'] if b['mark'] == 'Bx'); by = next(b['pos'].replace('bottom ', '') for b in c['bars'] if b['mark'] == 'By')
    bg.text(14, yy, f"{t_:5s} {len(cs):3d} {c['n']:5d} {c['Lx']:5.2f} x {c['Ly']:4.2f} x {c['h']:4.2f}  {bx:22s} {by:22s} {top:18s} {', '.join(x['mark'] for x in cs)}", fontsize=4.0, family='monospace'); yy -= 3.4
# details: plan + section of each cap type
k = 0
for t_, cs in ctypes.items():
    c = cs[0]; col_ = k % 5; row = k // 5; ox = 14 + col_ * 80; oy = 205 - row * 100
    sc = 1 / 25 * 1000  # mm on paper per m
    w = 62
    axp = fig.add_axes([ox / 420, (oy - 2) / 297, w / 420, 46 / 297]); axp.set_aspect('equal'); axp.axis('off')
    L = max(c['Lx'], c['Ly']) / 2 + 0.25; axp.set_xlim(-L, L); axp.set_ylim(-L, L)
    axp.set_title(f"{t_}  plan  {c['Lx']}x{c['Ly']}  ({len(cs)} no.)", fontsize=5, loc='left')
    axp.add_patch(Rectangle((-c['Lx'] / 2, -c['Ly'] / 2), c['Lx'], c['Ly'], fc='#f1f5f9', ec='k', lw=0.6))
    px, py = c['ped']; axp.add_patch(Rectangle((-px / 2, -py / 2 + (1.055 - c['y'] if c['kind'] == 'pier' else 0)), px, py, fc='#cbd5e1', ec='k', lw=0.5))
    for p in [p for p in RC['piles'] if p['cap'] == c['mark']]:
        axp.add_patch(Rectangle((p['x'] - c['x'] - 0.13, p['y'] - c['y'] - 0.13), 0.26, 0.26, fc='none', ec='k', lw=0.5, ls='--'))
    for b in c['bars']:
        if not b['mark'].startswith('B'): continue
        for i in range(b['n']):
            o = (i - (b['n'] - 1) / 2) * b['s']
            if b['dir'] == 'x': axp.plot([-b['B'] / 2, b['B'] / 2], [o, o], color='#dc2626', lw=0.35)
            else: axp.plot([o, o], [-b['B'] / 2, b['B'] / 2], color='#2563eb', lw=0.35)
    axp.text(-L + 0.02, -L + 0.02, f"x: {next(b['pos'] for b in c['bars'] if b['mark'] == 'Bx')}\ny: {next(b['pos'] for b in c['bars'] if b['mark'] == 'By')}", fontsize=3.6, color='#334155')
    axs = fig.add_axes([ox / 420, (oy - 48) / 297, w / 420, 42 / 297]); axs.set_aspect('equal'); axs.axis('off')
    axs.set_xlim(-L, L); axs.set_ylim(-c['h'] - 1.0, 0.9)
    axs.set_title(f"{t_}  section x  (top -0.30, h {c['h']})", fontsize=5, loc='left')
    axs.add_patch(Rectangle((-c['Lx'] / 2, -c['h']), c['Lx'], c['h'], fc='#f1f5f9', ec='k', lw=0.6))
    axs.add_patch(Rectangle((-c['Lx'] / 2 - 0.05, -c['h'] - 0.05), c['Lx'] + 0.1, 0.05, fc='#d6d3d1', ec='k', lw=0.3))
    axs.add_patch(Rectangle((-px / 2, 0), px, min(c['hp'], 0.85), fc='#cbd5e1', ec='k', lw=0.5))
    for p in [p for p in RC['piles'] if p['cap'] == c['mark']]:
        dx = p['x'] - c['x']; axs.add_patch(Rectangle((dx - 0.13, -c['h'] - 0.95), 0.26, 0.95 + 0.05, fc='#e7e5e4', ec='k', lw=0.4))
    cov = B['cover']['cap']; bx = next(b for b in c['bars'] if b['mark'] == 'Bx')
    axs.plot([-bx['B'] / 2, -bx['B'] / 2, bx['B'] / 2, bx['B'] / 2], [-cov - bx['A'] + c['h'] - c['h'] + (-c['h'] + cov + bx['A']), -c['h'] + cov, -c['h'] + cov, -c['h'] + cov + bx['A']], color='#dc2626', lw=0.6)
    if any(b['mark'] == 'Tx' for b in c['bars']): axs.plot([-bx['B'] / 2, bx['B'] / 2], [-cov, -cov], color='#16a34a', lw=0.5)
    axs.text(-L + 0.02, 0.6, f"piles: {c['n']} x I-0.26, max {max(x['q_service_max'] for x in cs):.0f} kN / {B['pile']['Pa']:.0f}", fontsize=3.6)
    k += 1
bg.text(14, 14, 'Bottom bars U-shaped (shape 21) with legs up to the top mat; cover 75 bottom and sides; lean concrete 50 under every cap; pile heads cut to expose 0.60 m of strand and anchored in the cap (uplift up to 50 kN at the carport caps).', fontsize=4.5)
fig.savefig(os.path.join(DR, 'RC-02.pdf')); fig.savefig(os.path.join(DR, 'RC-02.png'), dpi=110); plt.close(fig)
# ---- RC-03 pier, pedestal, ground beam details + notes
fig, bg = sheet_fig('RC-03', 'RC pier, pedestals, ground beams, general notes')
p = RC['piers'][0]; H = p['z1'] - p['z0']
ax = vp(fig, 14, 40, 110, 240, (-0.6, 2.7), (-1.4, 3.6), f"RC BLADE PIER {', '.join(q['mark'] for q in RC['piers'])}  elevation 1:40")
ax.add_patch(Rectangle((0, p['z0']), 2.11, H, fc='#e2e8f0', ec='k', lw=0.7))
cap = next(c for c in RC['caps'] if c['mark'] == p['cap'])
ax.add_patch(Rectangle((1.055 - cap['Ly'] / 2, p['z0'] - cap['h']), cap['Ly'], cap['h'], fc='#f1f5f9', ec='k', lw=0.6))
for yq in sorted({q['y'] - cap['y'] for q in RC['piles'] if q['cap'] == cap['mark']}): ax.add_patch(Rectangle((1.055 + yq - 0.13, p['z0'] - cap['h'] - 0.6), 0.26, 0.6, fc='#e7e5e4', ec='k', lw=0.4))
for yb in np.linspace(0.07, 2.04, 11): ax.plot([yb, yb], [p['z0'] - cap['h'] + 0.1, p['z1'] - 0.05], color='#dc2626', lw=0.4)
for zh in np.arange(p['z0'] + 0.1, p['z1'], 0.20): ax.plot([0.05, 2.06], [zh, zh], color='#2563eb', lw=0.25)
ax.add_patch(Rectangle((0.0, p['z1']), 0.45, 0.04, fc='#475569')); ax.text(0.5, p['z1'] + 0.1, 'bearing PB1 at y 0.15 (truss front chord), PL on 30 grout, 4-M24 cast in', fontsize=4)
ax.text(2.2, 1.5, '\n'.join(f"{b['mark']}: {b['pos']}" for b in p['bars']) + f"\nPu {p['Pu']} kN, Mu in-plane {p['Mu_in']} kNm\nP-M u {max(p['u_PM_in'], p['u_PM_out'])}, shear u {p['u_shear']}", fontsize=4.2, va='center')
ax.text(0, -1.35, 'y 0.00', fontsize=4); ax.text(2.0, -1.35, 'y 2.11', fontsize=4)
for z_, t_ in ((p['z1'], '+3.19'), (0.0, '+0.00'), (p['z0'], f"{p['z0']:+.2f}")): ax.text(-0.55, z_, t_, fontsize=4, va='center')
# pedestals
yy = 280; bg.text(135, yy, 'PEDESTAL SCHEDULE (top = column base -0.03 grout)', fontsize=5.5, weight='bold'); yy -= 4
pts = collections.OrderedDict()
for q in RC['pedestals']: pts.setdefault(q.get('type'), []).append(q)
for t_, qs in pts.items():
    q = qs[0]; bg.text(135, yy, f"{t_:5s} {q['w']:.2f} sq  {q['bars'][0]['pos']:9s} ties RB9@0.15  top {q['z1']:+.2f}  max u {max(x['u'] for x in qs):.2f}  at {', '.join(x['cap'] for x in qs)}", fontsize=4.0, family='monospace'); yy -= 3.4
yy -= 3; bg.text(135, yy, 'GROUND BEAMS 300 x 600 (top -0.30)', fontsize=5.5, weight='bold'); yy -= 4
for g in RC['ground_beams']:
    bg.text(135, yy, f"{g['mark']:5s} {g['name'][:36]:36s} L {g['L_clear']:5.2f}  {g['bars'][0]['pos']:16s} {g['bars'][1]['pos']:13s} RB9@0.15  u {max(g['u_flex'], g['u_shear']):.2f}", fontsize=4.0, family='monospace'); yy -= 3.4
yy -= 3; bg.text(135, yy, 'PAD FOOTINGS (stair posts, spiral stringer foot) on compacted fill', fontsize=5.5, weight='bold'); yy -= 4
for q in RC['pads']: bg.text(135, yy, f"{q['mark']:5s} {q['B']:.2f} sq x {q['h']}  {q['bars'][0]['pos']}  ({q['sup']})", fontsize=4.0, family='monospace'); yy -= 3.4
for q in RC.get('posts_on_caps', []): bg.text(135, yy, f"{q['sup']}: {q['note']}", fontsize=4.0, family='monospace'); yy -= 3.4
gb = RC['ground_beams'][0]
axg = vp(fig, 135, 40, 60, 60, (-0.25, 0.25), (-0.68, 0.08), 'GB typical section 1:20')
axg.add_patch(Rectangle((-0.15, -0.60), 0.30, 0.60, fc='#f1f5f9', ec='k', lw=0.6)); axg.add_patch(Rectangle((-0.20, -0.65), 0.40, 0.05, fc='#d6d3d1', ec='k', lw=0.3))
axg.add_patch(Rectangle((-0.15 + 0.05, -0.60 + 0.05), 0.20, 0.50, fill=False, ec='#2563eb', lw=0.6))
for zz in (-0.60 + 0.067, -0.067):
    for xx in (-0.08, 0.08): axg.add_patch(Circle((xx, zz), 0.009, color='#dc2626'))
axg.text(-0.24, 0.03, f"{gb['bars'][1]['pos']}, {gb['bars'][0]['pos']}, RB9@0.15", fontsize=3.8)
notes = ["GENERAL NOTES", f"1. Concrete fc' {B['fc_ksc']} ksc (cylinder 28 d) for caps, piers, pedestals, ground beams [ASSUMED]; lean concrete 150 ksc 50 thick.",
         f"2. Reinforcement SD40 deformed (TIS 24) DB12-DB25, SR24 round (TIS 20) RB9 ties / stirrups.",
         f"3. Cover: caps 75, ground beams 50, piers / pedestals 50 (in contact with soil).",
         "4. Laps 40 db (DB) / 48 db (RB), hooks 135 deg on all ties, no laps in the pier end zones.",
         f"5. Piles {B['pile']['type']}, L {B['pile']['L']} m, safe load {B['pile']['Pa']:.0f} kN [ASSUMED]: confirm by soil boring (min 2 holes, 20 m)",
         "   and a static load test to 2 x safe load before driving the rest; set-out tolerance 75 mm, re-check caps for any pile > 75 mm off.",
         "6. Anchor bolts and bearing plates per the steel connection drawings (BP1, BP2, PB1, SS1); set with templates before casting.",
         "7. Slab on grade 1F +0.59, wing RC frames and the existing factory foundations are by others.",
         "8. Preliminary design for production planning; a licensed civil engineer must check and sign before construction."]
for i, t_ in enumerate(notes): bg.text(205, 98 - i * 4.6, t_, fontsize=4.6 if i else 5.5, weight='bold' if i == 0 else None)
fig.savefig(os.path.join(DR, 'RC-03.pdf')); fig.savefig(os.path.join(DR, 'RC-03.png'), dpi=110); plt.close(fig)
print('RC outputs: xlsx, dxf, RC-01..03')
