"""Clash check: steel pieces (oriented boxes of the real profile envelope, shrunk 5 mm) and connection plates vs the
architectural triangles of the DAE (walls, glass, floors, ceilings, roofs; steel-coloured items excluded).
Separating-axis test triangle vs OBB. Writes structure/out/CLASH_REPORT.md + clash.json + clash.png"""
import os, re, sys, json, pickle, collections
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); M = D['members']
C = json.load(open(os.path.join(SD, 'model', 'connections.json')))
A = pickle.load(open(os.path.join(SD, 'work', 'arch_raw.pkl'), 'rb'))
SRC = {m['source'][4:] for m in M if m['source'].startswith('DAE:')} | {'Component_367/group_671', 'Component_367/group_670'}
SRCPAT = ('Steel_angle', 'Gusset_Plate', 'Component_437', 'Component_387', 'Component_388', 'Component_380', 'Component_379', 'group_276', 'group_430',
          'instance_2658', 'instance_2686', 'group_551', 'group_553', 'group_556', 'Component_370', 'Component_373')
TR = []; INFO = []
for (ty, k, n), V in A.items():
    if 'instance_24' in k: continue                 # existing factory
    if '/'.join(k.split('/')[-2:]) in SRC or any(q in k for q in SRCPAT): continue   # the DAE objects the steel members were measured from
    v = V.reshape(-1, 3)
    if v[:, 2].max() < 0.05 and ty == 'slab': continue   # ground
    e = v.max(0) - v.min(0)
    if e[0] > 45 or e[1] > 45: continue
    for T in V: TR.append(T); INFO.append((ty, '/'.join(k.split('/')[-2:]), n))
TR = np.array(TR); TMIN = TR.min(1); TMAX = TR.max(1)
print('arch triangles', len(TR))
def web_dir(m, d):
    if abs(d[2]) > 0.95: return np.array([1.0, 0, 0])
    if m['group'] == 'BAR' and m['role'] == 'diagonal': v = np.cross(d, [0, 1, 0]); return v / np.linalg.norm(v)
    v = np.array([0, 0, 1.0]) - d * d[2]; return v / np.linalg.norm(v)
def obb_tri(c, ax, h, T):
    """vectorised SAT: c (3,), ax (3,3) rows = box axes, h (3,) half sizes, T (n,3,3). Returns bool mask of intersecting triangles."""
    v = T - c; vl = np.einsum('nij,kj->nik', v, ax)   # triangle verts in box frame
    e = [vl[:, 1] - vl[:, 0], vl[:, 2] - vl[:, 1], vl[:, 0] - vl[:, 2]]
    ok = np.ones(len(T), bool)
    for i in range(3):                                  # box face normals
        ok &= ~((vl[:, :, i].min(1) > h[i]) | (vl[:, :, i].max(1) < -h[i]))
    n = np.cross(e[0], e[1]); d = np.einsum('ni,ni->n', n, vl[:, 0]); r = np.abs(n) @ h
    ok &= np.abs(d) <= r
    for ei in e:                                        # 9 cross axes
        for j in range(3):
            a = np.cross(np.eye(3)[j], ei); p = np.einsum('nki,ni->nk', vl, a); r = np.abs(a) @ h
            ok &= ~((p.min(1) > r) | (p.max(1) < -r))
    return ok
boxes = []
for m in M:
    if m.get('nonstructural') or m['group'] == 'SS' or m['role'] in ('deck', 'gusset') or m['profile'].startswith(('PL', 'DECK')): continue
    s = sec(m['profile'])
    for p in m['pieces']:
        a, b = np.array(p['a']), np.array(p['b']); L = np.linalg.norm(b - a)
        if L < 0.05: continue
        d = (b - a) / L; w = web_dir(m, d); xr = np.cross(w, d)
        boxes.append(dict(kind='member', ref=f"{m['pos']} ({p['assembly_mark']}/{p['part']}) {m['profile']}", mark=m['mark'], group=m['group'], assumed=m['assumed'],
                          c=(a + b) / 2, ax=np.array([d, w, xr]), h=np.array([L / 2 - 0.005, s['H'] / 2000 - 0.005, s['B'] / 2000 - 0.005])))
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] == 'plate':
            boxes.append(dict(kind='plate', ref=f"{i['id']} PL{p['t']}x{p['w']}x{p['h']}", mark=i['type'], group='CONN', assumed=False,
                              c=np.array(p['c']), ax=np.array([p['u'], p['v'], p['n']]), h=np.array([p['w'] / 2000 - 0.003, p['h'] / 2000 - 0.003, max(p['t'] / 2000 - 0.001, 0.001)])))
# expected embedments (structure designed to sit inside architectural envelopes)
def expected(b, ty, obj, mat):
    if b['mark'] in ('G1',) and 'group_551' in obj: return 'G1 is designed inside this plaster band (ASSUMED G2)'
    if b['mark'] in ('C1', 'C2', 'C3') and ty == 'wall': return 'column inside wall / column cladding'
    if b['mark'] in ('BP1', 'BP2', 'BP3', 'MS1', 'SS1') and ty in ('slab', 'ceiling', 'wall'): return 'base plate on / anchored into the slab or footing'
    if b['mark'] in ('KC',) and ty in ('slab', 'ceiling'): return 'column through paving to footing'
    if b['mark'] == 'PB1': return 'bearing on the RC pier'
    if b['mark'] in ('RJ', 'FP2', 'RB1', 'RB', 'RU', 'HG', 'HG2', 'HG3') and ('group_644' in obj or 'group_646' in obj) and ty == 'wall':
        return 'bar roof box closure / gutter wall (inside the ring): flashing cut around the sloped joists and gussets (rev E6, Surf 1 Dec 2026)'
    if b['mark'] in ('AB', 'AE', 'AP', 'AD', 'AD1', 'FP3', 'FP4') and any(g in obj for g in ('group_52', 'group_643', 'group_360')): return 'annex frame inside the annex cladding / floor build-up (G6)'
    if b['mark'] in ('C4', 'BP1', 'CC1') and any(g in obj for g in ('group_275', 'group_230', 'group_387', 'group_393')): return 'column hidden in the existing wall (G14)'
    if os.environ.get('S2K_OPT') == 'C':
        if b['mark'] in ('MS', 'ML', 'MP', 'MS1', 'ST', 'SO', 'SC', 'SL', 'SL1', 'SS1', 'SS2', 'SS3', 'DP', 'DP1') and ('stair_main' in obj or 'spiral_' in obj):
            return 'stair tread / riser / landing plate fixed to its own support steel (stringer, carrier, landing beam, centre column)'
        if b['mark'] in ('C1', 'C2', 'C3', 'C4', 'KC', 'MP') and ty in ('slab', 'ceiling') and ('group_648' in obj or 'kit_back' in obj): return 'column through the slab / paving: slab cast or cut around the column'
        if b['mark'] in ('AB', 'AE', 'AP', 'AD', 'AD1') and any(g in obj for g in ('annex_w_low', 'wc2f_floor')): return 'annex frame inside the annex floor build-up (G6)'
        if b['mark'] in ('BP1', 'BP2', 'SS1', 'MS', 'MS1', 'MP', 'SC', 'DP', 'C1', 'C4') and 'group_211' in obj: return 'base plate on / anchored into the slab or footing'
    return None
rows = []
for b in boxes:
    lo = b['c'] - np.abs(b['ax']).T @ b['h']; hi = b['c'] + np.abs(b['ax']).T @ b['h']
    cand = np.where(np.all(TMAX >= lo, 1) & np.all(TMIN <= hi, 1))[0]
    if not len(cand): continue
    hit = cand[obb_tri(b['c'], b['ax'], b['h'], TR[cand])]
    byobj = collections.defaultdict(list)
    for t in hit: byobj[INFO[t]].append(t)
    for (ty, obj, mat), ts in byobj.items():
        P = TR[ts].reshape(-1, 3); loc = P.mean(0)
        dpt = float(np.max(np.abs((P - b['c']) @ b['ax'][1:].T) - b['h'][1:]).clip(max=0)) if False else None
        # penetration: how far the triangle plane cuts into the box (along the plane normal)
        n = np.cross(TR[ts[0]][1] - TR[ts[0]][0], TR[ts[0]][2] - TR[ts[0]][0]); n /= np.linalg.norm(n) + 1e-12
        r = np.abs(b['ax'] @ n) @ b['h']; dist = abs((b['c'] - TR[ts[0]][0]) @ n); pen = r - dist
        ex = expected(b, ty, obj, mat)
        rows.append(dict(steel=b['ref'], kind=b['kind'], mark=b['mark'], arch=f'{ty}: {obj} [{mat}]', type=ty, loc=[round(float(x), 2) for x in loc], pen_mm=round(float(pen) * 1000),
                         ntri=len(ts), status='expected' if ex else ('hard' if pen > 0.02 else 'soft'), note=ex or ''))
st = collections.Counter(r['status'] for r in rows)
# group hard/soft by (arch type, steel mark) for the summary table
def fix(r):
    t, mk = r['type'], r['mark']
    if 'group_644' in r['arch']: return 'bar roof (joists 5 deg, hidden gutter): adjust the roof box / closure to clear the steel'
    if 'Metal1' in r['arch'] or 'Whoite_plastic' in r['arch'] or 'LED' in r['arch'] or 'cable' in r['arch']: return 'light fitting / cable tray: hang below the steel (MEP coordination)'
    if any(g in r['arch'] for g in ('group_230', 'group_275', 'group_392', 'group_649')): return 'wing wall / frame top above the bar soffit +3.19: stop wall at +3.17 with soft joint under the chord'
    if 'option_c/f2_' in r['arch'] or 'option_c/s_' in r['arch']: return 'C partition head runs into the roof steel: stop the partition at the steel soffit with a deflection head, box around diagonals'
    if 'hall_back_louvre' in r['arch']: return 'hall back louvre: set the louvre frame clear of the carport purlins / knee (25 mm) or fix the louvre to them'
    if os.environ.get('S2K_OPT') == 'C' and ('Component_331' in r['arch'] or re.search(r'Component_15(5[3-9]|6[0-5])\b', r['arch'])): return 'old DAE bar frame (base grid), replaced by the C BIM truss: delete it from the architect model'
    if t == 'glass': return 'move glass line / mullion or cope member: glass must clear steel by 25 mm'
    if t == 'ceiling': return 'drop ceiling below steel or box out around the member'
    if t == 'slab': return 'set slab / deck level to steel top or notch the finish'
    if mk in ('DG', 'PS', 'PM', 'XB', 'XT', 'FJ', 'RJ'): return 'wall finish to wrap the truss member (dry lining both sides)'
    return 'adjust architectural element or member position'
for r in rows:
    if r['status'] != 'expected': r['fix'] = fix(r)
rows.sort(key=lambda r: ({'hard': 0, 'soft': 1, 'expected': 2}[r['status']], -r['pen_mm']))
json.dump(rows, open(os.path.join(SD, 'out', 'clash.json'), 'w'), indent=1)
summ = collections.Counter((r['status'], r['type'], r['mark']) for r in rows)
L = ['# Clash report: steel BIM vs architecture (SketchUp DAE)', '',
     f'Steel: {sum(1 for b in boxes if b["kind"] == "member")} member pieces (profile envelope, shrunk 5 mm) + {sum(1 for b in boxes if b["kind"] == "plate")} connection plates. '
     f'Architecture: {len(TR):,} triangles (walls, glass, floors, ceilings, roofs of the DAE; steel-coloured items and the existing factory excluded). Test: separating axis, triangle vs oriented box.', '',
     f'**Result: {st["hard"]} hard, {st["soft"]} soft (< 20 mm), {st["expected"]} expected (designed embedment).**', '',
     '| Status | Arch type | Steel mark | Clashes |', '|---|---|---|---|']
L += [f'| {s} | {t} | {mk} | {n} |' for (s, t, mk), n in sorted(summ.items(), key=lambda x: ({'hard': 0, 'soft': 1, 'expected': 2}[x[0][0]], -x[1]))]
if os.environ.get('S2K_OPT') == 'C' and os.path.exists(os.path.join(SD, 'model', 'rc.json')):
    RCJ = json.load(open(os.path.join(SD, 'model', 'rc.json')))
    L += ['', '## RC foundations', '', f"Pile caps, pads and ground beams checked against each other in plan (rc_c.py): {len(RCJ['clash'])} overlaps. "
          f"Stair posts that fell on a cap footprint bear on the cap ({', '.join(o['sup'] + ' on ' + o['cap'] for o in RCJ['posts_on_caps']) or 'none'}). "
          'Anchor bolts sit inside the pedestal ties; cap bottom bars run under the pile heads (cut-off 50 mm into the cap), so bolts and bars do not cross.']
L += ['', '## Hard and soft clashes (worst 60)', '', '| # | Steel | Architecture | x, y, z (m) | Penetration (mm) | Proposed fix |', '|---|---|---|---|---|---|']
for i, r in enumerate([r for r in rows if r['status'] != 'expected'][:60]):
    L.append(f"| {i + 1} | {r['steel']} | {r['arch']} | {r['loc'][0]}, {r['loc'][1]}, {r['loc'][2]} | {r['pen_mm']} | {r['fix']} |")
L += ['', 'Full list: `structure/out/clash.json`. Image: `structure/out/clash.png` (plan, red = hard, orange = soft).']
open(os.path.join(SD, 'out', 'CLASH_REPORT.md'), 'w').write('\n'.join(L) + '\n')
# image
fig, axs = plt.subplots(1, 2, figsize=(18, 8.5))
for ax, (i, j, nm) in zip(axs, ((0, 1, 'plan'), (0, 2, 'elevation looking west'))):
    for b in boxes:
        if b['kind'] != 'member': continue
        a = b['c'] - b['ax'][0] * b['h'][0]; e = b['c'] + b['ax'][0] * b['h'][0]
        ax.plot([a[i], e[i]], [a[j], e[j]], color='#94a3b8', lw=0.8)
    for r in rows:
        if r['status'] == 'expected': continue
        ax.plot(r['loc'][i], r['loc'][j], 'o', ms=4 + min(r['pen_mm'], 200) / 25, color='#dc2626' if r['status'] == 'hard' else '#f59e0b', alpha=0.7)
    ax.set_aspect('equal'); ax.set_title(nm); ax.grid(alpha=0.3)
fig.suptitle(f'S-2000 steel vs architecture clashes: {st["hard"]} hard (red), {st["soft"]} soft (orange); size = penetration', x=0.01, ha='left')
fig.savefig(os.path.join(SD, 'out', 'clash.png'), dpi=90, bbox_inches='tight')
print(dict(st)); print('\n'.join(L[7:40]))
