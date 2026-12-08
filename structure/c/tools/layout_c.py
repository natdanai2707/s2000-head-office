"""Option C structural layout. Reads structure/c/model/members.json written by tools/layout.py (S2K_OPT=C, base bar on the
base grid) and rebuilds it into the C scheme approved in structure/c/STOP1_C.md (self-approved for the overnight run, 8 Dec 2026):
  - bar truss on 12 equal bays P12 (posts -1.75 .. 29.05 @ 2.567), Lambda diagonals in the double bays
  - front RC piers on truss nodes P12[2] 3.383 and P12[10] 23.917 (cantilevers 5.13, span 20.53)
  - back columns C1 9.85 / 17.45 (kept, extra back posts over them), C4 on P12 0.817 3.383 5.95 21.35 23.917 26.483
  - back plane open over the hall (no posts 9.9-17.4), bays 17.45-18.783 and 18.783-23.917 Vierendeel (2F WC door)
  - south end frame: X brace y 0.15-4.65 + door post DP 4.65 (spiral door 4.75-5.65)
  - annex x 17.35-20.275: brackets at 17.45 / 18.783 / 20.175
  - U stair x 10.05-13.65 y 6.30-8.85 + 2F landing x 13.65-16.15, spiral (-3.45, 5.75) r 1.30 with centre column + helical plate stringer
  - carports: south roof y 7.25-23.5 with a new frame at y 7.55, north roof y 5.90-23.5 (frame y 0.2 removed)
Run: S2K_OPT=C python3 structure/tools/layout.py && python3 structure/c/tools/layout_c.py"""
import os, json, math
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
MJ = os.path.join(ROOT, 'structure', 'c', 'model', 'members.json')
D = json.load(open(MJ)); M0 = D['members']
P12 = [round(-1.75 + k * 30.80 / 12, 3) for k in range(13)]
OPEN = (9.9, 17.4)
C1X = [9.85, 17.45]; C4X = [P12[1], P12[2], P12[3], P12[9], P12[10], P12[11]]; PIER = [P12[2], P12[10]]
BACKX = sorted([x for x in P12 if not (OPEN[0] < x < OPEN[1])] + C1X)
JX = sorted(set(P12[1:-1] + [round((a + b) / 2, 3) for a, b in zip(P12[:-1], P12[1:])]))
YF, YB, ZB, ZT = 0.15, 6.05, 3.39, 6.99
ZRB = round(7.02 - math.tan(math.radians(5.0)) * (YB - YF) - 0.05, 3)      # 6.454, roof joist at the back
F1, F2 = 0.59, 3.69
SX0, SX1, SY0, SYM, SY1 = 10.05, 13.65, 6.30, 7.575, 8.85
NR = 9; RISE = (F2 - F1) / (2 * NR); GO = 0.28; XL = round(SX1 - NR * GO, 3); ZL = round(F1 + NR * RISE, 3)
SC = (-3.45, 5.75); SR1, SN, SZ0 = 1.30, 20, 0.14
GX = {str(k + 1): x for k, x in enumerate(P12)}
GY = D['grids']['y']
def gname(p):
    gx = next((k for k, v in GX.items() if abs(v - p[0]) < 0.02), f'{p[0]:.2f}')
    gy = next((k for k, v in GY.items() if abs(v - p[1]) < 0.02), f'{p[1]:.2f}')
    return f'{gx}/{gy}'

PROF = {m['mark']: m['profile'] for m in M0}       # start sections = base rev sizes (re-sized by analysis)
keep_bar = {'BC1', 'BC2', 'TC1', 'TC2', 'XB', 'XT', 'RU', 'DK1'}
M = []
for m in M0:
    if m['group'] == 'BAR' and m['mark'] not in keep_bar: continue
    if m['group'] == 'MS': continue
    if m['group'] == 'CP':
        x = m['a'][0]; south = x < 13.65
        y0 = 7.25 if south else 5.90
        if m['role'] in ('column', 'cantilever beam', 'knee brace') and m['a'][1] < y0: continue      # frames in the cut bays
        if m['role'] == 'purlin':
            m = dict(m, a=[m['a'][0], y0, m['a'][2]]); m['L'] = round(m['b'][1] - y0, 3)
            m['note'] = 'carport purlin, ' + ('end span 4.25 + 3 spans of 5.80 (frame y 7.55 new)' if south else '3 spans of 5.80 + end cantilever 0.10')
    M.append(m)
nid = max(m['id'] for m in M0) + 1
def mem(mark, role, a, b, prof, asm, group='BAR', note='', **kw):
    global nid
    a = [round(float(v), 3) for v in a]; b = [round(float(v), 3) for v in b]
    m = dict(id=nid, mark=mark, assembly=asm, group=group, role=role, a=a, b=b, L=round(float(np.linalg.norm(np.subtract(b, a))), 3), profile=prof,
             measured='', source='ASSUMED', note=note, roll=0, assumed=True, pos='', kg=0, grid=gname(a))
    m.update(kw); M.append(m); nid += 1; return m

# ---------------------------------------------------------------- bar truss
for k, x in enumerate(P12):
    mk = 'PM' if k % 2 == 0 else 'PS'
    mem(mk, 'post', [x, YF, ZB], [x, YF, ZT], PROF['PM'] if mk == 'PM' else PROF['PS'], 'BAR-FRONT', note=f'front {"main" if mk == "PM" else "mid"} post, P12 node {k}')
for x in BACKX:
    k = next((i for i, v in enumerate(P12) if abs(v - x) < 1e-3), None)
    mk = 'PM' if (k is None or k % 2 == 0 or x in C4X) else 'PS'
    mem(mk, 'post', [x, YB, ZB], [x, YB, ZT], PROF['PM'] if mk == 'PM' else PROF['PS'], 'BAR-BACK',
        note='back post over column C1' if x in C1X else f'back post, P12 node {k}')
for k in range(0, 12, 2):
    x0, xm, x1 = P12[k], P12[k + 1], P12[k + 2]
    mem('DG', 'diagonal', [x0, YF, ZB], [xm, YF, ZT], PROF['DG'], 'BAR-FRONT', note='front Lambda diagonal')
    mem('DG', 'diagonal', [xm, YF, ZT], [x1, YF, ZB], PROF['DG'], 'BAR-FRONT', note='front Lambda diagonal')
    if x1 <= OPEN[0] or x0 >= 23.9:          # back plane: Lambda only clear of the hall and the 2F WC door bays
        mem('DG', 'diagonal', [x0, YB, ZB], [xm, YB, ZT], PROF['DG'], 'BAR-BACK', note='back Lambda diagonal')
        mem('DG', 'diagonal', [xm, YB, ZT], [x1, YB, ZB], PROF['DG'], 'BAR-BACK', note='back Lambda diagonal')
backpost = set(BACKX)
for x in JX:
    mem('FJ', 'joist', [x, YF, ZB], [x, YB, ZB], PROF['FJ'], 'BAR-FLOOR', note='floor joist along y, extended fin plates to the chord webs')
    mem('RJ', 'joist', [x, YF, ZT], [x, YB, ZRB], PROF['RJ'], 'BAR-ROOF', note='roof joist 5 deg, fin plates (front chord web / back post or hanger)')
    if not any(abs(x - p) < 1e-3 for p in backpost):
        mem('HG', 'hanger', [x, YB, ZT], [x, YB, ZRB], PROF['HG'], 'BAR-ROOF', note='hanger post welded under the back ring bottom flange, joist fin plate at its foot')
for x0, x1 in ((P12[0], P12[2]), (P12[8], P12[10]), (P12[10], P12[12])):
    mem('RB', 'brace', [x0, YF, ZT], [x1, YB, ZRB], PROF['RB'], 'BAR-ROOF', note='bar roof X brace in the sloped joist plane')
    mem('RB', 'brace', [x0, YB, ZRB], [x1, YF, ZT], PROF['RB'], 'BAR-ROOF', note='bar roof X brace in the sloped joist plane')
YD = 4.65
mem('EV', 'brace', [-1.75, YF, ZB], [-1.75, YD, ZT], PROF['EV'], 'BAR-CROSS', note='south end wall X brace (kept out of the spiral door y 4.75-5.65)')
mem('EV', 'brace', [-1.75, YD, ZB], [-1.75, YF, ZT], PROF['EV'], 'BAR-CROSS', note='south end wall X brace')
mem('DP', 'post', [-1.75, YD, ZB], [-1.75, YD, ZT], 'H-125x125x6.5x9', 'BAR-CROSS', note='door post of the spiral door, rigid to XB/XT (moment end plates)')
for a, b in (([29.05, YF, ZB], [29.05, YB, ZT]), ([29.05, YB, ZB], [29.05, YF, ZT])):
    mem('EV', 'brace', a, b, PROF['EV'], 'BAR-CROSS', note='north end wall X brace')
AX = [17.45, P12[8], 20.175]
for x in AX:
    for z in (ZB, ZT): mem('AB', 'bracket', [x, YB, z], [x, 8.05, z], PROF['AB'], 'BAR-ANNEX', note=f'annex {"floor" if z < 5 else "roof"} bracket 2.0 m (pinned, fin plate)')
    if x != P12[8]: mem('AD', 'brace', [x, YB, ZT], [x, 8.05, ZB], PROF['AD'], 'BAR-ANNEX', note='annex diagonal (tension hanger), pinned')
    mem('AP', 'post', [x, 8.05, ZB], [x, 8.05, ZT], PROF['AP'], 'BAR-ANNEX', note='annex tip post, pinned')
for z in (ZB, ZT): mem('AE', 'edge beam', [17.45, 8.05, z], [20.175, 8.05, z], PROF['AE'], 'BAR-ANNEX', note='annex edge beam (end wall x 20.275)')
for x in C1X: mem('C1', 'column', [x, YB, F1], [x, YB, 3.19], PROF['C1'], 'COLUMNS', note='column C1 under the back chord (kept from the base)')
for x in C4X: mem('C4', 'column', [x, YB, F1], [x, YB, 3.19], PROF['C4'], 'COLUMNS', note='column C4 on a P12 node, in the 1F back wall')
# ---------------------------------------------------------------- U stair (group MS)
for y in (SYM + 0.05, SY1 - 0.05):
    mem('MS', 'stringer', [SX1, y, F1 - 0.10], [XL, y, ZL - 0.10], 'C-150x50x20x3.2', 'MAIN-STAIR', group='MS', note='lower flight stringer (9 risers), base plate on the 1F slab')
for y in (SY0 + 0.05, SYM - 0.05):
    mem('MS', 'stringer', [XL, y, ZL - 0.10], [SX1, y, F2 - 0.10], 'C-150x50x20x3.2', 'MAIN-STAIR', group='MS', note='upper flight stringer (9 risers)')
mem('ML', 'landing beam', [XL, SY0, ZL - 0.12], [XL, SY1, ZL - 0.12], 'H-150x75x5x7', 'MAIN-STAIR', group='MS', note='mid landing edge beam, carries both flights')
for y in (SY0 + 0.05, SY1 - 0.05):
    mem('ML', 'landing beam', [SX0, y, ZL - 0.12], [XL, y, ZL - 0.12], 'H-150x75x5x7', 'MAIN-STAIR', group='MS', note='mid landing side beam')
for y in (SY0 + 0.08, SY1 - 0.08):
    mem('MP', 'post', [SX0 + 0.08, y, F1], [SX0 + 0.08, y, ZL - 0.19], 'RHS-100x100x3.2', 'MAIN-STAIR', group='MS', note='mid landing post (back wall side)')
for y in (SY0 + 0.08, SY1 - 0.08):
    mem('MP', 'post', [XL, y, F1], [XL, y, ZL - 0.19], 'RHS-100x100x3.2', 'MAIN-STAIR', group='MS', note='mid landing post (flight side)')
mem('ML', 'landing beam', [SX1, YB, F2 - 0.15], [SX1, SYM, F2 - 0.15], 'H-150x75x5x7', 'MAIN-STAIR', group='MS', note='2F arrival beam (upper flight bears on it), fin plate to BC2')
mem('ML', 'landing beam', [SX1, SYM, F2 - 0.15], [16.15, SYM, F2 - 0.15], 'H-150x75x5x7', 'MAIN-STAIR', group='MS', note='2F landing edge beam')
mem('ML', 'landing beam', [16.15, YB, F2 - 0.15], [16.15, SYM, F2 - 0.15], 'H-150x75x5x7', 'MAIN-STAIR', group='MS', note='2F landing end beam, fin plate to BC2')
for x in (SX1, 16.15):
    mem('MP', 'post', [x, SYM, F1], [x, SYM, F2 - 0.225], 'RHS-100x100x3.2', 'MAIN-STAIR', group='MS', note='2F landing post')
# ---------------------------------------------------------------- spiral (group SP)
cx, cy = SC; rise = (F2 - SZ0) / SN; da = 2 * np.pi / SN
mem('SC', 'column', [cx, cy, 0.0], [cx, cy, F2 + 1.10], 'PIPE-216.3x6', 'SPIRAL', group='SP', note='spiral centre column, base plate on its own footing, top braced by the landing')
nseg = SN
for i in range(nseg):
    a0, a1 = -i * da, -(i + 1) * da; z0, z1 = SZ0 + i * rise + 0.375, SZ0 + (i + 1) * rise + 0.375
    p0 = [cx + SR1 * math.cos(a0), cy + SR1 * math.sin(a0), z0]; p1 = [cx + SR1 * math.cos(a1), cy + SR1 * math.sin(a1), z1]
    am = (a0 + a1) / 2
    mem('SO', 'stringer', p0, p1, 'PL-1250x10', 'SPIRAL', group='SP', note='outer helical stringer = smooth band wall PL10, 1.25 deep (0.25 under the nosing line, 1.0 over), rolled in segments',
        wdir=[round(math.cos(am), 4), round(math.sin(am), 4), 0.0])
for i in range(SN):
    am = -(i + 0.5) * da; z = SZ0 + (i + 1) * rise - 0.06
    mem('ST', 'tread', [cx + 0.11 * math.cos(am), cy + 0.11 * math.sin(am), z], [cx + (SR1 - 0.01) * math.cos(am), cy + (SR1 - 0.01) * math.sin(am), z],
        'RHS-100x50x3.2', 'SPIRAL', group='SP', note=f'tread {i + 1} carrier (checker plate tray on top), welded to the column, bolted to the stringer')
mem('SL', 'landing beam', [cx + 0.11, 5.70, F2 - 0.12], [-1.85, 5.70, F2 - 0.12], 'H-150x75x5x7', 'SPIRAL', group='SP', note='spiral landing beam, column to the bar end cross beam XB')
mem('SL', 'landing beam', [-1.85, 4.62, F2 - 0.12], [cx, 4.62, F2 - 0.12], 'H-150x75x5x7', 'SPIRAL', group='SP', note='spiral landing cantilever 1.60 from the door post DP (moment end plate)')
mem('SL', 'landing beam', [cx, 4.62, F2 - 0.12], [cx, cy - 0.11, F2 - 0.12], 'H-150x75x5x7', 'SPIRAL', group='SP', note='spiral landing edge beam, cantilever tip to the column')
# ---------------------------------------------------------------- south carport frame y 7.55 (copy of the y 11.80 frame)
for m in [m for m in M if m['group'] == 'CP' and abs(m['a'][1] - 11.8) < 0.01 and m['a'][0] < 13.65 and m['role'] in ('column', 'cantilever beam', 'knee brace')]:
    a = list(m['a']); b = list(m['b']); a[1] = b[1] = 7.55
    mem(m['mark'], m['role'], a, b, m['profile'], m['assembly'], group='CP', note=m['note'] + '; new end frame y 7.55 (option C)')

# ---------------------------------------------------------------- renumber pos marks, grid, kg placeholders
import sys
sys.path.insert(0, os.path.join(ROOT, 'structure', 'tools'))
from sections import sec
cnt = {}
for m in M:
    if m['group'] != 'CR' or not m.get('pos'):
        cnt[m['mark']] = cnt.get(m['mark'], 0) + 1; m['pos'] = f"{m['mark']}{'-' if m['mark'][-1].isdigit() else ''}{cnt[m['mark']]}"
    m['grid'] = gname(m['a'])
    if not m['profile'].startswith(('DECK',)) and not m.get('nonstructural') and m['role'] != 'gutter':
        m['kg'] = round(sec(m['profile'])['kgm'] * m['L'], 1)
D['members'] = M
D['grids']['x'] = GX
D['option'] = 'C'
D['supports'] = dict(piers=[[x, YF, ZB] for x in PIER], C1=C1X, C4=C4X, note='RC blade piers 300x2110 on truss nodes P12[2] / P12[10] (pinned / slotted in x)')
json.dump(D, open(MJ, 'w'), indent=1)
import collections
print(len(M), 'members', round(sum(m['kg'] for m in M)), 'kg')
print(collections.Counter(m['mark'] for m in M if m['group'] in ('BAR', 'MS', 'SP')))
