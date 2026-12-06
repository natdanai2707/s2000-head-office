"""Phase 3: steel layout from the SketchUp DAE (design/source/S2000_HQ_lite3.dae).
Every member below is measured on the DAE geometry (centreline, section envelope, length) except those flagged ASSUMED
(members the architect's model does not show but the structure needs: hidden back-truss diagonals, joists, roof beams, ...).
Writes structure/model/members.json = the single source of truth for analysis, IFC, DXF, drawings, BOM and the web layer.
Run: python3 structure/tools/extract_steel.py && python3 structure/tools/layout.py"""
import os, sys, json, pickle, collections, math
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from pieces import split, obb
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
W = os.path.join(ROOT, 'structure', 'work')
S = pickle.load(open(os.path.join(W, 'steel_raw.pkl'), 'rb'))
A = pickle.load(open(os.path.join(W, 'arch_raw.pkl'), 'rb'))

# all candidate solids (steel materials + carport Steel_Brushed + common-roof light steel), split into connected pieces
P = []
SEEN = set()
def add(key, V, mat):
    for T in split(V):
        o = obb(T); o.update(key=key, mat=mat, tris=T, ntri=len(T))
        sig = (key, tuple(np.round(np.minimum(o['a'], o['b']), 2)), tuple(np.round(np.maximum(o['a'], o['b']), 2)))
        if sig in SEEN: continue          # multi-material components come through both dumps
        SEEN.add(sig); P.append(o)
for k, V in S.items(): add(k, V, 'M07_4/I05')
agg = collections.defaultdict(list)
for (ty, k, n), V in A.items():
    if n == 'Steel_Brushed_5cm' and ('instance_2658' in k or 'instance_2686' in k): agg[(k, n)].append(V)
    elif any(s in k for s in ('Steel_angle', 'Gusset_Plate', 'Component_437', 'group_560/')) and n not in ('Plastic_Leather_A01_Black_10cm',):
        agg[(k, n)].append(V)
    elif 'group_276' in k and n.startswith('Aluminum_Brushed_5cm_6') and ('Component_339' in k or k.split('/')[-1].startswith('Component_1') or 'Component_340' in k):
        agg[(k, n)].append(V)
for (k, n), L in agg.items(): add(k, np.concatenate(L), n)

r3 = lambda v: [round(float(x), 3) for x in v]
M = []; used = set()
def mm(o): return f"{round(o['sw']*1000):d}x{round(o['sh']*1000):d}"
def member(mark, asm, group, role, a, b, prof, meas='', src='ASSUMED', note='', roll=0, **kw):
    d = dict(id=len(M) + 1, mark=mark, assembly=asm, group=group, role=role, a=r3(a), b=r3(b), L=round(float(np.linalg.norm(np.subtract(b, a))), 3),
             profile=prof, measured=meas, source=src, note=note, roll=roll, assumed=(src == 'ASSUMED'))
    d.update(kw); M.append(d); return d
def pick(cond):
    out = [o for i, o in enumerate(P) if i not in used and cond(o)]
    for o in out: used.add(next(i for i, p in enumerate(P) if p is o))
    return out
near = lambda v, t, e=0.03: abs(v - t) < e
key2 = lambda o: 'DAE:' + '/'.join(o['key'].split('/')[-2:])

# ---------------------------------------------------------------- GRIDS (from the measured members)
GX = collections.OrderedDict([('1', -1.75), ('2', 1.15), ('3', 4.05), ('4', 6.95), ('5', 9.85), ('6', 11.65), ('7', 14.55), ('8', 17.45),
                              ('9', 20.35), ('10', 23.25), ('11', 26.15), ('12', 29.05)])
GY = collections.OrderedDict([('A', 0.15), ('B', 6.05), ('C', 10.48), ('D', 15.00), ('E', 19.18), ('F', 23.45), ('G', 28.33), ('H', 33.00)])
ZB, ZT = 3.39, 6.99            # bar bottom / top chord centrelines (ring beams 300x400: +3.19..+3.59 and +6.79..+7.19)
YF, YB = 0.15, 6.05
def gx(x): k = min(GX, key=lambda g: abs(GX[g] - x)); return k if abs(GX[k] - x) < 0.35 else f'{x:.2f}'
def gy(y): k = min(GY, key=lambda g: abs(GY[g] - y)); return k if abs(GY[k] - y) < 0.35 else f'{y:.2f}'

# ================================================================= BAR (2F truss bar, x -1.90..29.20, y 0..6.20)
inbar = lambda o: 'group_426' in o['key'] and 'group_430' not in o['key']
for o in pick(lambda o: inbar(o) and near(o['L'], 31.10) and near(o['sw'], 0.30) and near(o['sh'], 0.40)):
    y = (o['a'][1] + o['b'][1]) / 2; z = (o['a'][2] + o['b'][2]) / 2
    top = z > 5; front = y < 3; z = ZT if top else ZB; y = YF if front else YB
    mark = ('TC' if top else 'BC') + ('1' if front else '2')
    member(mark, 'BAR-' + ('FRONT' if front else 'BACK'), 'BAR', 'chord', [-1.90, y, z], [29.20, y, z], 'H-390x300x10x16', mm(o), key2(o),
           ('top' if top else 'bottom') + ' ring beam = truss chord; spliced on site (see assembly)')
for o in pick(lambda o: inbar(o) and near(o['L'], 5.88) and near(o['sw'], 0.30) and near(o['sh'], 0.40)):
    x = round(o['a'][0], 2); top = o['a'][2] > 5; z = ZT if top else ZB
    if x not in (-1.75, 29.05): continue       # rev D: interior cross beams replaced by joists along y (standard fin-plate floor)
    member('XT' if top else 'XB', 'BAR-CROSS', 'BAR', 'cross beam', [x, YF, z], [x, YB, z], 'H-390x300x10x16' if (top or x in (-1.75, 29.05)) else 'H-400x200x8x13',
           mm(o), key2(o), f'grid {gx(x)}, ' + ('roof' if top else 'floor') + ' cross beam (end frame)' if x in (-1.75, 29.05) else f'grid {gx(x)}, floor cross beam')
for o in pick(lambda o: inbar(o) and near(o['L'], 3.20) and near(o['sw'], 0.30) and near(o['sh'], 0.30)):
    x, y = o['a'][0], o['a'][1]
    member('PM', 'BAR-' + ('FRONT' if y < 3 else 'BACK'), 'BAR', 'post', [x, y, ZB], [x, y, ZT], 'H-300x300x10x15', mm(o), key2(o), f'main post {gx(x)}/{gy(y)}', roll=0)
for o in pick(lambda o: inbar(o) and near(o['L'], 3.20) and near(o['sw'], 0.20) and near(o['sh'], 0.20)):
    x = o['a'][0]
    member('PS', 'BAR-FRONT', 'BAR', 'post', [x, YF, ZB], [x, YF, ZT], 'H-200x200x8x12', mm(o), key2(o), f'mid post {gx(x)}/A (DAE face y 0.00-0.20)')
for o in pick(lambda o: inbar(o) and near(o['L'], 4.16, 0.05) and near(o['sw'], 0.20)):
    xa, xb = sorted([o['a'][0], o['b'][0]]); lowx = o['a'][0] if o['a'][2] < o['b'][2] else o['b'][0]
    # node to node: main post bottom node <-> mid post top node
    xs = [v for v in GX.values() if xa - 0.3 < v < xb + 0.3]; x0, x1 = min(xs), max(xs)
    if abs(lowx - xa) < abs(lowx - xb): a, b = [x0, YF, ZB], [x1, YF, ZT]
    else: a, b = [x0, YF, ZT], [x1, YF, ZB]
    member('DG', 'BAR-FRONT', 'BAR', 'diagonal', a, b, 'H-200x200x8x12', '200x200 (DAE 200x226 cut)', key2(o), f'bay {gx(x0)}-{gx(x1)}')
# back plane: the DAE fills grids 1-3, 3-5, 8-10, 10-12 with 300 mm steel-coloured wall panels (group_507/508/517/509) and shows no
# diagonals. A back truss is required for the 11.6 m back cantilevers: same Lambda pattern hidden in those panels. ASSUMED.
for x0, x1 in [(-1.75, 4.05), (4.05, 9.85), (23.25, 29.05)]:
    xm = (x0 + x1) / 2
    member('PS', 'BAR-BACK', 'BAR', 'post', [xm, YB, ZB], [xm, YB, ZT], 'H-200x200x8x12', '', 'ASSUMED', f'back mid post {gx(xm)}/B inside wall panel')
    member('DG', 'BAR-BACK', 'BAR', 'diagonal', [x0, YB, ZB], [xm, YB, ZT], 'H-200x200x8x12', '', 'ASSUMED', f'back diagonal bay {gx(x0)}-{gx(xm)} inside wall panel')
    member('DG', 'BAR-BACK', 'BAR', 'diagonal', [xm, YB, ZT], [x1, YB, ZB], 'H-200x200x8x12', '', 'ASSUMED', f'back diagonal bay {gx(xm)}-{gx(x1)} inside wall panel')
# bay 17.45-23.25 back (rev F, Surf 2 Dec 2026 "every room must be enterable"): the 3 core doors of the 2F (x 17.6-18.5, 19.6-20.5,
# 22.2-23.1, head +5.89) stay. Door-head truss: intermediate chord IC at +6.00 (underside >= +5.90), Warren band IC-top chord with short posts
# PB at 18.90 / 20.35 / 21.80 (roof joists land on them); below IC only rigid posts PV at 19.05 / 21.35 between the doors (Vierendeel panels).
ZIC = 6.00
member('IC', 'BAR-BACK', 'BAR', 'door-head chord', [17.45, YB, ZIC], [23.25, YB, ZIC], 'H-150x150x7x10', '', 'ASSUMED', 'door-head chord over the 2F core doors, moment end plates to PM')
for xp in (18.90, 20.35, 21.80):
    member('PB', 'BAR-BACK', 'BAR', 'post', [xp, YB, ZIC], [xp, YB, ZT], 'H-125x125x6.5x9', '', 'ASSUMED', f'door-head band post x {xp:.2f} (roof joist lands here)')
for xa, xb_ in ((17.45, 18.90), (18.90, 20.35), (20.35, 21.80), (21.80, 23.25)):
    lo, hi = (xa, xb_) if xa in (17.45, 20.35) else (xb_, xa)
    member('DB', 'BAR-BACK', 'BAR', 'diagonal', [lo, YB, ZIC], [hi, YB, ZT], 'H-100x100x6x8', '', 'ASSUMED', 'door-head band diagonal (Warren)')
for xp in (19.05, 21.35):
    member('PV', 'BAR-BACK', 'BAR', 'post', [xp, YB, ZB], [xp, YB, ZIC], 'H-150x150x7x10', '', 'ASSUMED', f'rigid post x {xp:.2f} between the core doors (Vierendeel panel)')
# roof cross beams on every main post line (DAE has them only at the two ends)

# floor and roof joists along y, at every truss node and mid-panel (~1.45 m), spanning chord to chord, top flush, extended fin plates (rev D)
SL5 = math.tan(math.radians(5.0)); ZJ = lambda y: 7.02 - SL5 * (y - YF)      # roof joist top line (rev E6)
ZRB = round(ZJ(YB) - 0.05, 3)                                                  # joist centre at the back hanger (H-100)
BACKPOST = {round(m['a'][0], 3) for m in M if m['mark'] in ('PM', 'PS', 'PB') and m['a'][1] > 3}   # roof braces RB land on these posts
XN = list(GX.values()); JX = sorted(set([round(x, 3) for x in XN[1:-1]] + [round((a_ + b_) / 2, 3) for a_, b_ in zip(XN[:-1], XN[1:])]))
for x in JX:
    member('FJ', 'BAR-FLOOR', 'BAR', 'joist', [x, YF, ZB], [x, YB, ZB], 'H-250x125x6x9', '', 'ASSUMED', 'floor joist along y, extended fin plates to the chord webs')
    member('RJ', 'BAR-ROOF', 'BAR', 'joist', [x, YF, ZT], [x, YB, ZRB], 'H-100x100x6x8', '', 'ASSUMED', 'roof joist along y, 5 deg to the back, fin plate at the front chord, hanger HG at the back')
    if round(x, 3) not in BACKPOST:     # where a back truss post stands, the joist lands on the post (fin plate on the post web)
        member('HG', 'BAR-ROOF', 'BAR', 'hanger', [x, YB, ZT], [x, YB, ZRB], 'RHS-100x100x4.5', '', 'ASSUMED', 'hanger post welded under the back ring bottom flange, joist fin plate at its foot')
# bar roof (rev E6, Surf 1 Dec 2026): sheet as drawn (+7.19 front -> +6.73 back, 5 deg), never above the front ring. Joists RJ slope 5 deg to the
# back: top +7.02 at the front chord web line (inside the ring web, standard fin plate), hung at the back from hanger posts HG under the back ring.
# Purlins RU C-150 on the joists carry the sheet (top +7.17 at the front); hidden box gutter inside the back ring sits on the joists.
for yp in (0.40, 1.65, 2.90, 4.15, 5.35):     # purlins on the sloped joists (web vertical), sheet on top
    zc = ZJ(yp) + 0.075
    member('RU', 'BAR-ROOF', 'BAR', 'purlin', [-1.60, yp, zc], [28.90, yp, zc], 'C-150x50x20x3.2', '', 'ASSUMED', f'bar roof purlin y {yp:.2f} on the sloped joists, sheet on top')
for x in (-1.75, 29.05):   # end walls: vertical X bracing (the ring end beams are pinned)
    member('EV', 'BAR-CROSS', 'BAR', 'brace', [x, YF, ZB], [x, YB, ZT], 'L-65x65x6', '', 'ASSUMED', 'end wall X brace (in the end wall cladding)')
    member('EV', 'BAR-CROSS', 'BAR', 'brace', [x, YB, ZB], [x, YF, ZT], 'L-65x65x6', '', 'ASSUMED', 'end wall X brace (in the end wall cladding)')
# floor deck (DAE group_506, 100 thick at +3.59..+3.69)
for o in pick(lambda o: inbar(o) and 'group_506' in o['key']):
    member('DK1', 'BAR-FLOOR', 'BAR', 'deck', [-1.90, 3.10, 3.64], [29.20, 3.10, 3.64], 'DECK-0.9+RC100', '6195x100 slab', key2(o),
           'metal deck 0.9 mm + 100 mm RC topping (non-structural steel item, weight in DL)', width=6.20)
# back annex (DAE group_522..529/643: steel-coloured box x 17.4..27.3, y 6.2..8.1, +3.19..+7.19) hangs 1.9 m off the back truss
for x in (17.45, 20.35, 23.25, 26.15):
    for z, zt in ((3.39, 'floor'), (6.99, 'roof')):
        member('AB', 'BAR-ANNEX', 'BAR', 'bracket', [x, YB, z], [x, 8.05, z], 'H-200x100x5.5x8', '', 'ASSUMED', f'annex {zt} bracket 2.0 m (pinned, fin plate)')
    member('AD', 'BAR-ANNEX', 'BAR', 'brace', [x, YB, ZT], [x, 8.05, ZB], 'L-65x65x6', '', 'ASSUMED', 'annex diagonal: top chord node to bottom bracket tip (triangulates the pinned brackets)')
if os.path.exists(os.path.join(ROOT, 'structure', 'model', 'scheme.json')) and not os.environ.get('S2K_BASELINE'):
    # redesign-light: bar cross-frames at x 17.45 / 23.25, one diagonal each (2F floor front -> roof back, tension under gravity), inside the
    # 300 thick steel partitions between the CEO rooms (DAE group_511 / group_512). Stops the bar section racking under the hanging annex
    # (baseline: back top chord +29 mm outward, annex tip 19.3 mm > 2L/240 = 16.7 mm).
    for x in (17.45, 23.25):
        member('XC', 'BAR-XFRAME', 'BAR', 'brace', [x, YF, ZB], [x, YB, ZT], 'RHS-100x50x3.2', '', 'ASSUMED', 'bar cross-frame diagonal in the CEO room partition (redesign-light)')
for x in (17.45, 20.35, 23.25, 26.15):
    member('AP', 'BAR-ANNEX', 'BAR', 'post', [x, 8.05, ZB], [x, 8.05, ZT], 'RHS-100x100x4.5', '', 'ASSUMED', 'annex tip post inside the annex wall, ties floor and roof brackets')
# bar roof plane X-bracing (diaphragm for the metal roof), end modules 1-3 and 10-12
for x0, x1 in ((-1.75, 4.05), (17.45, 23.25), (23.25, 29.05)):
    member('RB', 'BAR-ROOF', 'BAR', 'brace', [x0, YF, ZT], [x1, YB, ZRB], 'L-65x65x6', '', 'ASSUMED', 'bar roof X brace in the sloped joist plane')
    member('RB', 'BAR-ROOF', 'BAR', 'brace', [x0, YB, ZRB], [x1, YF, ZT], 'L-65x65x6', '', 'ASSUMED', 'bar roof X brace in the sloped joist plane')
member('AE', 'BAR-ANNEX', 'BAR', 'edge beam', [17.45, 8.05, 3.39], [27.25, 8.05, 3.39], 'H-150x75x5x7', '', 'ASSUMED', 'annex floor edge beam')
member('AE', 'BAR-ANNEX', 'BAR', 'edge beam', [17.45, 8.05, 6.99], [27.25, 8.05, 6.99], 'H-150x75x5x7', '', 'ASSUMED', 'annex roof edge beam')
# columns under the bar back + common-space columns (DAE instance_2687..2690: 300x300, +0.59..+3.19)
for o in pick(lambda o: o['key'].split('/')[1] in ('instance_2687', 'instance_2688', 'instance_2689', 'instance_2690') and o['ntri'] >= 40):
    x, y = (o['a'][0] + o['b'][0]) / 2, (o['a'][1] + o['b'][1]) / 2
    x = 9.85 if x < 13 else 17.45; y = 6.05 if y < 10 else 15.00
    member('C1' if y < 10 else 'C2', 'COLUMNS', 'BAR' if y < 10 else 'CR', 'column', [x, y, 0.59], [x, y, 3.19 if y > 10 else 3.19], 'H-300x300x10x15', mm(o), key2(o),
           f'column {gx(x)}/{gy(y)}; base plate on RC footing at +0.59 [ASSUMED]')
# hidden columns in existing walls on the back line (Surf 1 Dec 2026): grids 2, 3, 4 (wing walls / panels, 100 mm: thicken), 9, 10, 11 (wall 300 mm)
for g, wall in (('2', 'panel x 0.10-1.30 (100 mm, thicken)'), ('3', 'wing wall x 3.95-4.05 (100 mm, thicken)'), ('4', 'panel x 6.70-7.90 (100 mm, thicken)'),
                ('9', 'wall x 19.30-27.30 (300 mm)'), ('10', 'wall x 19.30-27.30 (300 mm)'), ('11', 'wall x 19.30-27.30 (300 mm)')):
    member('C4', 'COLUMNS', 'BAR', 'column', [GX[g], YB, 0.59], [GX[g], YB, 3.19], 'H-150x150x7x10', '', 'ASSUMED', f'column {g}/B hidden in the {wall}')
for g in ('5', '8'):
    member('C3', 'COLUMNS', 'CR', 'column', [GX[g], 23.45, 0.59], [GX[g], 23.45, 3.19], 'H-300x300x10x15', '', 'ASSUMED', f'column {g}/F inside back wall, carries girder G1 end')

# ================================================================= COMMON ROOF (x 9.4..17.9, y 6.06..33.18)
for g in ('5', '8'):
    member('G1', 'CR-GIRDER', 'CR', 'girder', [GX[g], 6.05, 3.94], [GX[g], 23.45, 3.94], 'H-500x200x10x16', '300x1000 band (group_551/552/555)', 'ASSUMED',
           f'girder in the 300x1000 plaster band on grid {g}, top +4.19; DAE band is plaster, steel inside ASSUMED')
for o in pick(lambda o: 'Component_373' in o['key']):
    member('B4', 'CR-GIRDER', 'CR', 'beam', [9.85, 23.50, 4.09], [17.45, 23.50, 4.09], 'H-200x200x8x12', mm(o), key2(o), 'back clerestory beam on grid F')
for o in pick(lambda o: any(s in o['key'] for s in ('group_554', 'group_563', 'group_557'))):
    a, b = o['a'], o['b']
    member('SB', 'CR-CLERESTORY', 'CR', 'sill beam', a, b, 'RHS-100x100x3.2', mm(o), key2(o), 'clerestory sill on girder, +4.19..+4.29')
for o in pick(lambda o: any(f'Component_{c}' in o['key'] for c in (1586, 1587, 1588, 1603, 1604, 1605, 1606, 369, 383)) and o['L'] > 2):
    a, b = sorted([o['a'], o['b']], key=lambda v: v[2])
    member('CP', 'CR-CLERESTORY', 'CR', 'post', a, b, 'RHS-150x100x4.5', mm(o), key2(o), f'clerestory post y {a[1]:.2f}')
# Component_437 (6 x pipe 165 from the eave gutter down to the wing roof +4.14) are rainwater downpipes (Surf 1 Dec 2026): not structure.
# The eave beams sit on brackets at the portal post heads (y 10.48 / 14.82 / 19.18 / 23.52) and on the bar top chord at y 6.06.
for x in (9.57, 17.68):
    member('EC', 'CR-COLUMNS', 'CR', 'column', [x, 33.00, 0.15], [x, 33.00, 6.79], 'H-150x150x7x10', '', 'ASSUMED',
           'new end column at the factory end (H, not round: the round pipes are downpipes): the eave beam spans 9.5 m past the last portal at y 23.52')
for o in pick(lambda o: 'Component_439' in o['key']):
    x = (o['a'][0] + o['b'][0]) / 2
    member('EB', 'CR-EAVE', 'CR', 'eave beam', [x, 6.06, 6.985], [x, 33.18, 6.985], 'H-400x200x8x13', mm(o), key2(o), 'eave beam on brackets at the portal post heads + end columns EC, clad to the 400x390 box')
for o in pick(lambda o: 'Component_380' in o['key']):
    a, b = sorted([o['a'], o['b']], key=lambda v: v[0])
    member('RF', 'CR-FRAME', 'CR', 'rafter', a, b, 'RHS-150x100x4.5', mm(o), key2(o), f'gable rafter y {a[1]:.2f}')
# portal frames: rafters rigid to the clerestory posts, triangular knee brace at each post head (Surf 1 Dec 2026)
cps = [m for m in M if m['mark'] == 'CP' and abs(m['a'][0] - 13.65) > 1.0]
for r in [m for m in M if m['mark'] == 'RF']:
    y = r['a'][1]; xe = r['a'][0] if r['a'][0] < 13 else r['b'][0]
    post = next((p for p in cps if abs(p['a'][1] - y) < 0.12 and abs(p['a'][0] - xe) < 0.4), None)
    r['portal'] = bool(post)
    if not post: continue
    xp = post['a'][0]; sg = 1 if xp < 13 else -1; xk = xp + sg * 1.00
    lo, hi = sorted([r['a'], r['b']], key=lambda v: v[0]); zk = lo[2] + (xk - lo[0]) * (hi[2] - lo[2]) / (hi[0] - lo[0])
    member('KN', 'CR-FRAME', 'CR', 'knee brace', [xp, y, 6.10], [xk, y, zk - 0.05], 'RHS-100x100x3.2', '', 'ASSUMED', 'portal knee brace (triangle at the post head)')
for o in pick(lambda o: 'Component_379' in o['key']):
    a, b = sorted([o['a'], o['b']], key=lambda v: v[0])
    member('TR', 'CR-FRAME', 'CR', 'trimmer', a, b, 'C-150x50x20x3.2', mm(o), key2(o), 'skylight trimmer')
pl = sorted(pick(lambda o: ('Component_387' in o['key'] or 'Component_388' in o['key']) and o['L'] > 20), key=lambda o: o['a'][0])
pl = [o for i, o in enumerate(pl) if not (i and abs(o['a'][0] - pl[i - 1]['a'][0]) < 0.05)]      # ridge pair 13.637/13.664 -> one line
for i, o in enumerate(pl):
    a, b = sorted([o['a'], o['b']], key=lambda v: v[1])
    if i % 2 == 0 or i == len(pl) - 1:
        member('PU', 'CR-PURLIN', 'CR', 'purlin', a, b, 'C-100x50x20x2.3', mm(o), key2(o), 'purlin (every 2nd DAE rib line, ~1.1 m) spans 4.35-4.80 between rafters')
    else:
        member('BT', 'CR-PURLIN', 'CR', 'batten', a, b, 'RHS-100x50x3.2' if False else 'C-100x50x20x2.3', mm(o), key2(o), 'DAE rib line between purlins: sheet batten, not structural steel', nonstructural=True)
for o in pick(lambda o: 'Steel_angle' in o['key']):
    a, b = sorted([o['a'], o['b']], key=lambda v: (v[1], v[0]))
    member('XR' if abs(a[2] - b[2]) < 0.6 or (a[2] > 6.5 and b[2] > 6.5) else 'XW', 'CR-BRACING', 'CR', 'brace', a, b, 'L-50x50x5', 'L2x2x1/8 (51x51x3.2)', key2(o),
           'roof plane X brace' if a[2] > 6.5 and b[2] > 6.5 else 'wall plane X brace')
gs = {}
for o in pick(lambda o: 'Gusset_Plate' in o['key']):
    c = (np.array(o['a']) + np.array(o['b'])) / 2; gs.setdefault(tuple(np.round(c / 0.15).astype(int)), (o, c))
for o, c in gs.values():
    member('GP', 'CR-BRACING', 'CR', 'gusset', c, c + [0, 0, 0.001], 'PL-150x8', f"{mm(o)} (DAE 66x6)", key2(o), 'brace gusset 150x150x8', plate=[150, 150, 8])

# ================================================================= CARPORTS (redesign per Surf 1 Dec 2026)
# DAE: 2 column lines (x -5.40 outer / -1.40 inner), beams and rafters @ 1.95. Redesign: outer columns removed, inner line moved 0.60 m
# toward the aisle, one cantilever frame per column (beam + knee brace above door height), purlins along y. The DAE gutter is kept.
CPT = dict(L=dict(xc=-2.00, xb=-0.44, xf=-6.48, s=-1), R=dict(xc=29.30, xb=27.67, xf=33.78, s=1))
def cp_z(side, x):              # roof slope: +2.41 at the building edge -> +2.95 at the aisle edge (DAE), top of steel
    c = CPT[side]; return 2.41 + abs(x - c['xb']) * (0.54 / 6.04)
for o in pick(lambda o: o['mat'] == 'Steel_Brushed_5cm'):
    side = 'L' if o['a'][0] < 10 else 'R'
    if near(o['sw'], 0.391, 0.02):
        a, b = sorted([o['a'], o['b']], key=lambda v: v[1])
        member('KG', f'CARPORT-{side}', 'CP', 'gutter', a, b, 'PL-1000x2', mm(o), key2(o), 'box gutter 390x310, folded PL2 (non-structural)', plate=[1000, 0, 2])
for side, c in CPT.items():
    asm = f'CARPORT-{side}'; xc, xb, xf, sg = c['xc'], c['xb'], c['xf'], c['s']
    xk = xc + sg * 1.60                                   # knee brace top, 1.6 m toward the aisle
    for y in (0.20, 6.00, 11.80, 17.60, 23.40):
        zt = cp_z(side, xc) - 0.10                        # beam centreline under the sheet
        member('KC', asm, 'CP', 'column', [xc, y, 0.0], [xc, y, zt], 'RHS-150x150x4.5', '', 'ASSUMED', f'carport column (one line, moved 0.60 toward the aisle), fixed base')
        member('KF', asm, 'CP', 'cantilever beam', [xb, y, cp_z(side, xb) - 0.10], [xf, y, cp_z(side, xf) - 0.10], 'RHS-200x100x3.2', '', 'ASSUMED',
               f'cantilever frame beam {abs(xf - xc):.2f} m to the aisle, {abs(xc - xb):.2f} m back span')
        member('KK', asm, 'CP', 'knee brace', [xc, y, 1.95], [xk, y, cp_z(side, xk) - 0.20], 'RHS-100x100x3.2', '', 'ASSUMED',
               'knee brace: +1.95 at the column (above the car bonnet, ahead of the door hinge), > +2.4 where doors open')
    for i in range(6):
        x = xb + (xf - xb) * i / 5
        member('KP', asm, 'CP', 'purlin', [x, 0.10, cp_z(side, x) + 0.05], [x, 23.50, cp_z(side, x) + 0.05], 'C-150x50x20x3.2', '', 'ASSUMED', 'carport purlin, 4 spans of 5.80')

# ================================================================= SPIRAL STAIR (group_430)
SPC = (12.82, -0.40)
for o in pick(lambda o: 'group_430' in o['key']):
    v = o['tris'].reshape(-1, 3); r = np.hypot(v[:, 0] - SPC[0], v[:, 1] - SPC[1]); n = o['ntri']; e = v.max(0) - v.min(0)
    if n == 232: role, mark, prof, note = 'tread', 'ST', 'PL-1530x8', 'folded tread PL8, 200 deep box'
    elif n == 200 and e[2] > 1.4: role, mark, prof, note = 'stringer', 'SO', 'PL-1470x16', 'outer helical stringer/guard plate segment'
    elif n == 200: role, mark, prof, note = 'stringer', 'SI', 'PL-1270x12', 'inner helical stringer/guard plate segment'
    elif n == 12: role, mark, prof, note = 'riser', 'SR', 'PL-350x10', 'tread support block'
    else: role, mark, prof, note = 'landing', 'SL', 'PL-1500x10', 'landing / start plate'
    c = v.mean(0)
    member(mark, 'SPIRAL', 'SS', role, v.min(0), v.max(0), prof, f"{e[0]*1000:.0f}x{e[1]*1000:.0f}x{e[2]*1000:.0f} bbox, r {r.min():.2f}-{r.max():.2f}",
           key2(o), note, mesh=o['key'], centroid=r3(c), area=round(float(np.sum(np.linalg.norm(np.cross(o['tris'][:, 1] - o['tris'][:, 0], o['tris'][:, 2] - o['tris'][:, 0]), axis=1)) / 2), 3))

# ================================================================= MAIN STAIR (group_276, central spine stair)
sp = pick(lambda o: 'group_276' in o['key'] and near(o['sw'], 0.113, 0.008))
f1 = sorted([o for o in sp if (o['a'][1] + o['b'][1]) / 2 > 11.8], key=lambda o: -o['a'][1])
f2 = sorted([o for o in sp if (o['a'][1] + o['b'][1]) / 2 < 8.7], key=lambda o: -o['a'][1])
for f, nm in ((f1, 'flight 1'), (f2, 'flight 2')):
    pts = np.concatenate([o['tris'].reshape(-1, 3) for o in f]); ys = pts[:, 1]
    y0, y1 = ys.max(), ys.min(); z0 = pts[ys > y0 - 0.3][:, 2].min(); z1 = pts[ys < y1 + 0.3][:, 2].max()
    member('MS', 'MAIN-STAIR', 'MS', 'spine', [10.90, y0, z0], [10.90, y1, z1], 'RHS-300x100x9', f'100x~330 sawtooth ({len(f)} pieces)', 'DAE:group_276 spine', f'central spine {nm}')
for o in pick(lambda o: 'Component_339' in o['key']):
    member('MS', 'MAIN-STAIR', 'MS', 'landing beam', o['a'], o['b'], 'RHS-300x100x9', mm(o), key2(o), 'landing spine')
member('MP', 'MAIN-STAIR', 'MS', 'post', [10.90, 10.22, 0.59], [10.90, 10.22, 2.09], 'PIPE-114.3x4.5', '', 'ASSUMED',
       'landing post: the 9 m spine alone deflects L/155; post under the landing gives 2 spans')
for o in pick(lambda o: 'group_302' in o['key']):
    member('ML', 'MAIN-STAIR', 'MS', 'landing plate', o['a'], o['b'], 'PL-1840x10', '1835x165 envelope', key2(o), 'landing chequer PL10 + 2 edge flats', plate=[1840, 3260, 10])
for o in pick(lambda o: 'group_276' in o['key'] and 'Component_340' in o['key'] and o['L'] < 0.6):
    pass

# ================================================================= unused steel-coloured items = cladding / non-structural (reported)
rest = [o for i, o in enumerate(P) if i not in used]
nonstruct = collections.Counter()
for o in rest:
    k = o['key']
    if 'instance_24' in k: nonstruct['existing factory (portal frames, out of scope)'] += 1
    elif any(f'Component_{c}' in k for c in range(1589, 1633)) or 'Component_371' in k or 'Component_284' in k: nonstruct['clerestory louver blades'] += 1
    elif any(s in k for s in ('Component_150', 'Component_1647')): nonstruct['end-wall sign plates'] += 1
    elif any(s in k for s in ('group_507', 'group_508', 'group_509', 'group_510', 'group_511', 'group_512', 'group_517', 'group_518', 'group_519', 'group_521',
                              'group_527', 'group_528', 'group_520', 'group_522', 'group_523', 'group_524', 'group_525', 'group_526', 'group_529', 'group_643', 'group_645', 'group_646')):
        nonstruct['bar wall/roof cladding panels (steel colour)'] += 1
    elif 'Component_37' in k: nonstruct['skylight sheets'] += 1
    else: nonstruct['other: ' + '/'.join(k.split('/')[-2:])] += 1

# marks with running numbers per (mark, profile)
cnt = collections.Counter()
for m in M:
    cnt[m['mark']] += 1; m['pos'] = f"{m['mark']}{'-' if m['mark'][-1].isdigit() else ''}{cnt[m['mark']]}"
for m in M:
    s = sec(m['profile']) if not m['profile'].startswith('DECK') else None
    if m['role'] in ('tread', 'stringer', 'riser', 'landing') and m['group'] == 'SS':
        t = float(m['profile'].split('x')[-1]); m['kg'] = round(m['area'] / 2 * t / 1000 * 7850, 1) if m['role'] != 'tread' else round(m['area'] / 2 * t / 1000 * 7850 * 0.62, 1)
    elif m.get('plate'):
        pw, pl, t = m['plate']; m['kg'] = round(pw * (pl or m['L'] * 1000) * t * 7.85e-6, 1)
    elif s and not m.get('nonstructural'): m['kg'] = round(s['kgm'] * m['L'], 1)
    else: m['kg'] = 0.0
    m['grid'] = f"{gx(m['a'][0])}/{gy(m['a'][1])}"
os.makedirs(os.path.join(ROOT, 'structure', 'model'), exist_ok=True)
json.dump(dict(grids=dict(x=GX, y=GY), levels={'road': 0.0, '1F': 0.59, 'bar soffit (bottom chord underside)': 3.19, '2F': 3.69, 'clerestory base': 4.19,
                                                'bar top chord top': 7.19, 'common roof eave': 6.79, 'common roof ridge': 7.48},
               members=M, nonstructural=dict(nonstruct), source='design/source/S2000_HQ_lite3.dae'),
          open(os.path.join(ROOT, 'structure', 'model', 'members.json'), 'w'), indent=1)
c = collections.Counter((m['group'], m['mark']) for m in M)
print('members', len(M), 'assumed', sum(m['assumed'] for m in M), 'kg', round(sum(m['kg'] for m in M)))
for k, v in sorted(c.items()): print(' ', k, v)
print('non-structural', dict(nonstruct))
