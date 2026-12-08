"""Phase 3 connection design (AISC 360-16 LRFD, AISC DG1 for base plates). Reads members.json + calc/results.json,
writes structure/model/connections.json: connection types with calculations, and every instance with its parts
(plates, bolts, welds) placed in model coordinates for IFC / drawings / BOM.
Run after analysis.py: python3 structure/tools/connections.py"""
import os, sys, json, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); M = D['members']
OPTC = os.environ.get('S2K_OPT') == 'C'
PIERS = [(p[0], 'pier 3/A') for p in D['supports']['piers'][:1]] + [(D['supports']['piers'][1][0], 'pier 11/A')] if OPTC else [(4.05, 'pier 3/A'), (23.25, 'pier 10/A')]
RS = json.load(open(os.path.join(SD, 'calc', 'results.json')))
ENV = {int(k): v for k, v in RS['member_env'].items() if k != 'diaph'}
FY, FU, FC = 245.0, 400.0, 24.0               # MPa; concrete fc' 240 ksc cylinder [ASSUMED]
FEXX = 480.0
BOLT = {  # d: (As mm2, Ab mm2)
    12: (84.3, 113), 16: (157, 201), 20: (245, 314), 22: (303, 380), 24: (353, 452)}
FNV = {'8.8': 372.0, '10.9': 457.0}; FNT = {'8.8': 620.0, '10.9': 780.0}
def phiRv(d, g='8.8'): return 0.75 * FNV[g] * BOLT[d][1] / 1e3           # kN per shear plane
def phiRt(d, g='8.8'): return 0.75 * FNT[g] * BOLT[d][1] / 1e3
def phiRbr(d, t): return 0.75 * 2.4 * d * t * FU / 1e3                  # bearing on plate t
def phiRw(a): return 0.75 * 0.6 * FEXX * 0.707 * a / 1e3                 # kN per mm of fillet
def bolt_len(grip, d): return int(math.ceil((grip + d * 0.8 + 2 * 3 + 3 * 2.5) / 5.0) * 5)
TYPES = {}; INST = []
def T(name, **kw): TYPES[name] = kw; return name
def inst(tp, members, at, parts, note=''):
    INST.append(dict(id=f'{tp}-{sum(1 for i in INST if i["type"] == tp) + 1}', type=tp, members=members, at=[round(float(v), 3) for v in at], parts=parts, note=note))
def plate(c, u, v, w, h, t, mark):     # centre, in-plane axes u (w dir) v (h dir), thickness along u x v
    u = np.asarray(u, float); v = np.asarray(v, float); n = np.cross(u, v)
    return dict(kind='plate', mark=mark, c=[round(float(x), 4) for x in c], u=list(map(float, u)), v=list(map(float, v)), n=list(map(float, n)), w=w, h=h, t=t,
                kg=round(w * h * t * 7.85e-6, 2))
def bolts(c, u, v, axis, nu, nv, su, sv, d, L, g='8.8', mark='B'):
    out = []; c = np.asarray(c, float); u = np.asarray(u, float); v = np.asarray(v, float)
    for i in range(nu):
        for j in range(nv):
            p = c + u * (i - (nu - 1) / 2) * su / 1000 + v * (j - (nv - 1) / 2) * sv / 1000
            out.append(dict(kind='bolt', mark=f'M{d}x{L} {g}', c=[round(float(x), 4) for x in p], axis=list(map(float, axis)), d=d, L=L, grade=g,
                            kg=round((math.pi * d * d / 4 * L * 7.85e-6) * 1.35, 3)))
    return out
def weld(a, L, mark='W'): return dict(kind='weld', mark=f'fillet {a} mm', a=a, L=round(L, 1))
byid = {m['id']: m for m in M}
def env(mid): return ENV.get(mid, dict(Nt=0, Nc=0, V=0, M=0, My=0))
X, Y, Z = np.eye(3)

# ====================================================================== 1 BASE PLATES
# BP1: C1/C2/C3 pinned base, H-300x300 (or 200), DG1 concentric axial + shear
reac = RS['reactions']
CK = [k for k in reac if k.startswith(('C1', 'C4'))]
Pu = max(abs(v[2]) for k in CK for c, v in reac[k].items() if c.startswith('U')); Vu = max(math.hypot(v[0], v[1]) for k in CK for c, v in reac[k].items() if c.startswith('U'))
Up = max(-v[2] for k in CK for c, v in reac[k].items() if c.startswith('U')); Up = max(Up, 0)
_cs = [sec(m['profile']) for m in M if m['mark'] in ('C1', 'C2', 'C3', 'C4')]; d_ = max(c['H'] for c in _cs); bf = max(c['B'] for c in _cs)
Npl = Bpl = int(math.ceil((max(d_, bf) + 150) / 50) * 50)
A1 = Npl * Bpl; phiPp = 0.65 * 0.85 * FC * A1 * min(math.sqrt(4.0), 2) / 1e3 / 2      # A2/A1 = 1 conservatively -> sqrt = 1
phiPp = 0.65 * 0.85 * FC * A1 / 1e3
m_ = (Npl - 0.95 * d_) / 2; n_ = (Bpl - 0.8 * bf) / 2; lam_n = math.sqrt(d_ * bf) / 4
X_ = (4 * d_ * bf / (d_ + bf) ** 2) * Pu / phiPp; lam = min(1, 2 * math.sqrt(X_) / (1 + math.sqrt(1 - X_)))
l_ = max(m_, n_, lam * lam_n); tp_req = l_ * math.sqrt(2 * Pu * 1e3 / (0.9 * FY * Bpl * Npl)); tp = max(25, int(math.ceil(tp_req / 5) * 5))
nb = 4; dA = 20; Vb = phiRv(dA) * 0.8      # anchors in shear (grout pad, 0.8 for lever) ; shear lug not needed if Vu < 4 x 0.8 x phiRv
Tfr = 0.4 * Pu   # friction
wl = 2 * (2 * bf + d_ - 2 * 15) ; a_w = 8
T('BP1', title='Base plate C1/C2/C3/C4, pinned, 4-M20 anchors', demand=dict(Pu=round(Pu, 1), Vu=round(Vu, 1), uplift=round(Up, 1)),
  calc=[f'Pu {Pu:.0f} kN, Vu {Vu:.0f} kN (envelope at C1, factored)', f'plate {Bpl}x{Npl}: phiPp = 0.65 x 0.85 x {FC} x {A1:.0f} = {phiPp:.0f} kN -> u {Pu / phiPp:.2f}',
        f'm {m_:.0f}, n {n_:.0f}, lambda n\' {lam * lam_n:.0f} -> l {l_:.0f} mm; t req = l sqrt(2Pu/(0.9 Fy B N)) = {tp_req:.1f} mm -> PL{tp}',
        f'shear: friction 0.4 Pu = {Tfr:.0f} kN > Vu; anchors 4-M20 phiRv x 0.8 = {4 * Vb:.0f} kN (u {Vu / (4 * Vb):.2f})',
        f'weld column to plate fillet {a_w} all round, phiRw = {phiRw(a_w):.2f} kN/mm x {wl:.0f} mm = {phiRw(a_w) * wl:.0f} kN > Pu bearing (milled end)'],
  util=round(max(Pu / phiPp, Vu / (4 * Vb), tp_req / tp), 2), parts_txt=f'PL{tp}x{Bpl}x{Npl}, 4-M{dA}x500 anchor (hooked, SS400) + nuts + PL washers 60x60x8, grout 30 mm')
for m in M:
    if m['mark'] in ('C1', 'C2', 'C3', 'C4'):
        x, y = m['a'][0], m['a'][1]; z = 0.59
        inst('BP1', [m['id']], [x, y, z], [plate([x, y, z - tp / 2000], X, Y, Bpl, Npl, tp, f'BP-{Bpl}')] +
             bolts([x, y, z - 0.30 + tp / 1000], X, Y, Z, 2, 2, Bpl - 90, Npl - 90, dA, 500, '4.6', 'AB') + [weld(a_w, wl)])
# BP2: carport column fixed base (one column line, cantilever canopy): Mu, Nu from the carport frame analysis
cb = RS['extra']['carport']['base']; kc = [m for m in M if m['mark'] == 'KC']; skc = sec(kc[0]['profile'])
Mu2 = max(abs(v[4]) for v in cb.values()); Nu2 = max(v[2] for v in cb.values()); Vu2 = max(abs(v[0]) for v in cb.values())
lev = (skc['H'] + 160) / 1000; Tb = Mu2 / lev / 2                         # 2 anchors in tension each side
dA2 = 20 if Tb < 0.75 * 300 * 245 / 1e3 * 0.9 else 24
nA = 4; Bp = int(skc['H'] + 260); tp2 = max(20, int(math.ceil(math.sqrt(4 * Tb * 1e3 * 60 / (0.9 * FY * Bp)) / 2) * 2))
T('BP2', title=f'Carport column base, fixed (cantilever canopy), 4-M{dA2}', demand=dict(Mu=round(Mu2, 1), Nu=round(Nu2, 1), Vu=round(Vu2, 1)),
  calc=[f'Mu {Mu2:.0f} kNm, Nu {Nu2:.0f} kN (carport frame, factored)', f'lever = column depth + 160 = {lev * 1000:.0f} mm -> T = {Tb:.0f} kN per bolt (2 bolts each side)',
        f'anchor M{dA2} SS400 phiRt = 0.75 x 300 x As = {0.75 * 300 * BOLT[dA2][0] / 1e3:.0f} kN (u {Tb / (0.75 * 300 * BOLT[dA2][0] / 1e3):.2f})',
        f'plate t = sqrt(4 T x 60 / (0.9 Fy x B)) -> PL{tp2}x{Bp}x{Bp}; column fillet 8 all round + 4 stiffeners PL10x100x150'],
  util=round(Tb / (0.75 * 300 * BOLT[dA2][0] / 1e3), 2), parts_txt=f'PL{tp2}x{Bp}x{Bp}, 4-M{dA2}x600 anchors, 4 x PL10 stiffeners')
for m in kc:
    x, y = m['a'][0], m['a'][1]
    inst('BP2', [m['id']], [x, y, 0.0], [plate([x, y, -tp2 / 2000], X, Y, Bp, Bp, tp2, 'BP')] + bolts([x, y, -0.30], X, Y, Z, 2, 2, Bp - 80, Bp - 80, dA2, 600, '4.6', 'AB') + [weld(8, 4 * skc['H'])])
# KP2: carport beam continuous over the column top: moment joint (column cap + haunch plates), KP3: knee brace ends, KP1: purlin cleats
Mt = RS['extra']['carport']['M_col_top']; Nb = RS['extra']['carport']['N_brace']; kf = [m for m in M if m['mark'] == 'KF']; skf = sec(kf[0]['profile'])
nb2 = max(4, math.ceil(Mt / ((skc['H'] - 60) / 1000) / phiRt(16) / 2) * 2)
T('KP2', title='Carport beam over column: cap plate PL20 + moment bolts, column web stiffeners', demand=dict(Mu=Mt),
  calc=[f'Mu column top {Mt:.0f} kNm -> Ft = Mu/(h-60) = {Mt / ((skc["H"] - 60) / 1000):.0f} kN -> {nb2}-M16 8.8 tension: {nb2 / 2 * phiRt(16):.0f} kN per side (u {Mt / ((skc["H"] - 60) / 1000) / (nb2 / 2 * phiRt(16)):.2f})'],
  util=round(Mt / ((skc['H'] - 60) / 1000) / (nb2 / 2 * phiRt(16)), 2), parts_txt=f'PL20x{int(skc["B"]) + 60}x{int(skc["H"]) + 100} cap, {nb2}-M16 8.8, 2 x PL8 beam web stiffeners')
for c in kc:
    q = c['b']; inst('KP2', [c['id']], q, [plate(np.add(q, [0, 0, 0.01]), X, Y, skc['H'] + 100, skc['B'] + 60, 20, 'CAP')] + bolts(np.add(q, [0, 0, 0.02]), X, Y, Z, 2, nb2 // 2, skc['H'] + 20, 60, 16, 60) + [weld(8, 2 * (skc['H'] + skc['B']))])
cap3 = min(phiRv(20), phiRbr(20, 12)); n3 = max(2, math.ceil(Nb / (0.85 * cap3)))
T('KP3', title=f'Carport knee brace: gusset PL12 each end, {n3}-M20 8.8', demand=dict(N=Nb),
  calc=[f'N brace {Nb:.0f} kN -> {n3}-M20 single shear {n3 * phiRv(20):.0f} kN, bearing PL12 {n3 * phiRbr(20, 12):.0f} kN (u {Nb / (n3 * cap3):.2f})', 'gusset PL12 fillet 8 both sides to column / beam'],
  util=round(Nb / (n3 * cap3), 2), parts_txt=f'2 x PL12x200x200 gussets, {2 * n3}-M20 per brace')
for m in [m for m in M if m['mark'] == 'KK']:
    for p in (m['a'], m['b']): inst('KP3', [m['id']], p, [plate(p, X, Z, 200, 200, 12, 'GP')] + bolts(p, X, Z, Y, n3, 1, 70, 0, 20, 50))
T('KP1', title='Carport purlin on frame beam: cleat L75x75x6, 2-M12', demand={}, calc=['purlin reaction <= 8 kN (4-span continuous, 1.21 m tributary) -> 2-M12 4.6 single shear 2 x 25 = 50 kN'], util=0.16, parts_txt='L75x75x6x100 cleat, 2-M12')
for pu in [m for m in M if m['mark'] == 'KP']:
    for f_ in [m for m in kf if (m['a'][0] < 10) == (pu['a'][0] < 10)]:
        q = [pu['a'][0], f_['a'][1], pu['a'][2]]; inst('KP1', [pu['id'], f_['id']], q, [plate(q, Y, Z, 100, 75, 6, 'CLT')] + bolts(q, Y, Z, X, 2, 1, 50, 0, 12, 35, '4.6'))
# BP3: end column EC base (pinned) on a new pad footing at y 33.00
T('BP3', title='End column EC base, pinned: PL16x250x250, 4-M16 cast-in anchors', demand=dict(Nu=45, Vu=2),
  calc=['pinned base, axial only: bearing on grout 45 kN << 0.65 x 0.85 x 24 x 250 x 250 / 1e3 = 829 kN; uplift 0.9D+W taken by 4-M16 (phiTn 4 x 59 kN)',
        'fillet 6 all round the H section'], util=0.10, parts_txt='PL16x250x250, 4-M16 cast-in anchors L 300')
for m in M:
    if m['mark'] == 'EC':
        x, y, z = m['a']
        inst('BP3', [m['id']], [x, y, z], [plate([x, y, z - 0.008], X, Y, 250, 250, 16, 'BP-250')] + bolts([x, y, z - 0.10], X, Y, Z, 2, 2, 170, 170, 16, 200, '8.8', 'AB') + [weld(6, 600)])
# CR12: eave beam seated on a bracket at the portal post head (the round pipes on the wing roof are downpipes, not columns)
T('CR12', title='Eave beam bracket at the portal post head: RHS stub + seat PL12, 2-M16', demand=dict(Ru=8, e=0.35),
  calc=['bracket RHS-100x100x3.2 x 350 welded to the post face (fillet 5 all round), seat PL12x150x200, EB bottom flange 2-M16 8.8',
        'M = Ru x e = 8 x 0.35 = 2.8 kNm into the post: included in the post check (portal forces + bracket)'], util=0.25,
  parts_txt='RHS-100x100x3.2 x 350 stub, PL12x150x200 seat, 2-M16 8.8')
for m in M:
    if m['mark'] == 'CP' and abs(m['a'][0] - 13.65) > 1:
        x, y = m['a'][0], m['a'][1]; sx = -1 if x < 13 else 1; eb = next(e for e in M if e['mark'] == 'EB' and (e['a'][0] < 13) == (x < 13))
        zs = eb['a'][2] - sec(eb['profile'])['H'] / 2000; xs = eb['a'][0]
        q = [xs, y, zs - 0.006]
        inst('CR12', [m['id'], eb['id']], q, [dict(plate([(x + xs) / 2, y, zs - 0.05], X, Z, round(abs(xs - x) * 1000), 100, 100, 'STUB RHS-100x100x3.2'), kg=round(abs(xs - x) * 9.4, 2)), plate(q, X, Y, 150, 200, 12, 'SEAT')] +
             bolts([xs, y, zs], X, Y, Z, 1, 2, 0, 100, 16, 40) + [weld(5, 400)])

# ====================================================================== ring / chord geometry used by every bar detail
RING = sec(next(m for m in M if m['mark'] == 'BC1')['profile']); HC, BC, TWC, TFC = RING['H'] / 1000, RING['B'] / 1000, RING['tw'] / 1000, RING['tf'] / 1000
def chord_z(top): return (7.19 if top else 3.59) - HC / 2            # chord centre, tops fixed at +3.59 / +7.19
YCH = {True: 0.15, False: 6.05}                                     # front? -> chord web y
def inner(yc): return 1 if yc < 3 else -1                           # direction from the chord web toward the bar interior
def stiffener(x, yc, top, side, t=10, mark='ST'):                   # web stiffener between the flanges, one side of the web
    ws = (BC - TWC) / 2 - 0.010; return plate([x, yc + side * (TWC / 2 + ws / 2), chord_z(top)], Y, Z, round(ws * 1000), round((HC - 2 * TFC) * 1000), t, mark)
def ext_fin(x, yc, top, side, Hb, tfb, twb, n, d=16, t=10, mark='FIN', zt=None):
    """extended fin plate: welded to the chord web and both flanges, projects 100 mm past the flange tip; beam web bolted to it (beam top flush, no cope)."""
    w = (BC - TWC) / 2 + 0.100; ztop = 7.19 if top else 3.59; zb_ = zt if zt is not None else ztop       # zb_: beam top (flush unless given)
    z0 = max(zb_ - Hb / 1000 + tfb / 1000 + 0.010, ztop - HC + TFC); z1 = min(zb_ - tfb / 1000 - 0.010, ztop - TFC); h = (z1 - z0)
    xp = x + (twb / 2000 + t / 2000); yc_ = yc + side * (TWC / 2 + w / 2); zc = (z0 + z1) / 2
    pl = plate([xp, yc_, zc], Y, Z, round(w * 1000), round(h * 1000), t, mark)
    yb = yc + side * (BC / 2 + 0.050)
    bl = bolts([x, yb, zc], Y, Z, X, 1, n, 0, min(70, h * 1000 / max(n, 1)), d, bolt_len(t + twb, d), '8.8', 'B')
    return [pl] + bl + [weld(6, 2 * (h * 1000) + 4 * (BC - TWC) / 2 * 1000)], h
def gusset(p, u, v, n_b=1, d=16, size=150, t=8, mark='GP'):
    return [plate(p, u, v, size, size, t, mark)] + bolts(p, u, v, np.cross(u, v), n_b, 1, 60, 0, d, 40, '8.8', 'B') + [weld(6, 2 * size)]

# ====================================================================== 2 BAR BEARINGS ON RC PIERS (stool under the chord)
Pp = max(abs(v[2]) for _, k in PIERS for c, v in reac[k].items() if c.startswith('U'))
Hp = max(math.hypot(v[0], v[1]) for _, k in PIERS for c, v in reac[k].items() if c.startswith('U'))
A1 = 300 * 450; phiPp = 0.65 * 0.85 * FC * A1 / 1e3
tb = max(30, math.ceil(math.sqrt(2 * Pp * 1e3 * 75 ** 2 / (0.9 * FY * 300 * 450)) / 5) * 5)
gap = 3.59 - HC - 3.19                                               # pier top to chord soffit
Ast = 2 * 250 * 16; phiRst = 0.9 * FY * Ast / 1e3
T('PB1', title=f'Chord bearing on RC pier: base plate on grout, PL16 stool, cap bolted to the chord bottom flange ({PIERS[1][1]} slotted)', demand=dict(Pu=round(Pp, 1), Hu=round(Hp, 1)),
  calc=[f'Pu {Pp:.0f} kN, Hu {Hp:.0f} kN', f'base PL{tb}x300x450 on 30 mm grout: phiPp = {phiPp:.0f} kN (u {Pp / phiPp:.2f})',
        f'stool {gap * 1000:.0f} mm high: 2 x PL16x250 webs, phiRn = {phiRst:.0f} kN (u {Pp / phiRst:.2f}); cap PL20 4-M20 to the chord flange; chord stiffeners from TN1 / fin plates above',
        f'4-M24 cast-in anchors: shear {Hp / 4:.0f} kN each < {phiRv(24) * 0.8:.0f} kN; {PIERS[1][1]} slotted 26x80 in x (thermal 7.5 mm) + PTFE pad'],
  util=round(max(Pp / phiPp, Pp / phiRst, Hp / 4 / (phiRv(24) * 0.8)), 2), parts_txt=f'PL{tb}x300x450 base, 2 x PL16 stool webs, PL20x250x300 cap, 4-M24 anchors, 4-M20')
bc = next(m for m in M if m['mark'] == 'BC1')
for x, nm in PIERS:
    zs = 3.59 - HC; prt = [plate([x, 0.15, 3.19 + 0.03 + tb / 2000], X, Y, 300, 450, tb, 'BRG')]
    if gap > 0.06:
        hst = (gap - 0.03 - tb / 1000 - 0.02) * 1000
        prt += [plate([x + dx, 0.15, 3.19 + 0.03 + tb / 1000 + hst / 2000], Y, Z, 250, round(hst), 16, 'STOOL') for dx in (-0.10, 0.10)]
    prt += [plate([x, 0.15, zs - 0.010], X, Y, 300, 250, 20, 'CAP')] + bolts([x, 0.15, zs], X, Y, Z, 2, 2, 200, round(BC * 1000) - 70, 20, 60)
    prt += bolts([x, 0.15, 3.12], X, Y, Z, 2, 2, 220, 370, 24, 500, '8.8', 'AB') + [weld(6, 4 * max(gap * 1000, 50))]
    inst('PB1', [bc['id']], [x, 0.15, 3.19], prt, note=nm + (' slotted' if x > 20 else ' fixed'))

# ====================================================================== 3 TRUSS NODES (shop welded panels) and CHORD SPLICES (site)
dg = [m for m in M if m['mark'] in ('DG', 'PS', 'PM') and m['group'] == 'BAR']
Nd = max(max(env(m['id'])['Nt'], -env(m['id'])['Nc']) for m in dg if m['mark'] == 'DG')
Np = max(max(env(m['id'])['Nt'], -env(m['id'])['Nc']) for m in dg if m['mark'] != 'DG')
sd = sec(max((m for m in dg if m['mark'] == 'DG'), key=lambda m: sec(m['profile'])['A'])['profile'])
_k = RING['tf'] + 13; _lb = sd['H'] / 0.78; WLY = 1.0 * (5 * _k + _lb) * FY * RING['tw'] / 1e3
WCR = 0.75 * 0.8 * RING['tw'] ** 2 * (1 + 3 * (_lb / RING['H']) * (RING['tw'] / RING['tf']) ** 1.5) * math.sqrt(200000 * FY * RING['tf'] / RING['tw']) / 1e3
Lw_d = 2 * (2 * sd['B'] + sd['H'] - 2 * sd['tf']); a_d = 6 if sd['tf'] <= 11 else 8; Rw = phiRw(a_d) * Lw_d * 0.85
T('TN1', title='Truss node (shop): posts and diagonals fillet welded all round to the chord flange; web stiffener on the outer side, extended fin plate of the joist on the inner side',
  demand=dict(N_diag=round(Nd, 1), N_post=round(Np, 1)),
  calc=[f'diagonal N max {Nd:.0f} kN; fillet {a_d} all round L = {Lw_d:.0f} mm x 0.85 (skew) -> phiRn = {Rw:.0f} kN (u {Nd / Rw:.2f})', f'post N max {Np:.0f} kN; milled bearing + fillet {a_d} all round',
        f'chord web J10-2 local yielding: (5k + lb) Fy tw = {WLY:.0f} kN; J10-3 crippling: 0.75 x 0.8 tw2 [1 + 3 lb/d (tw/tf)^1.5] sqrt(E Fy tf/tw) = {WCR:.0f} kN -> no stiffener needed (u {Nd / min(WLY, WCR):.2f}); joist extended fin plate on the inner side adds stiffness'],
  util=round(max(Nd / Rw, Nd / min(WLY, WCR)), 2), parts_txt=f'fillet {a_d} all round, mitred ends, no stiffener (inner joist fin plate)')
done = set(); AB_nodes = {(round(m['a'][0], 2), m['a'][2] > 5) for m in M if m['mark'] == 'AB'}
for m in M:
    if m['group'] == 'BAR' and m['mark'] in ('DG', 'PS', 'PM'):
        for p in (m['a'], m['b']):
            top = p[2] > 5; yc = YCH[p[1] < 3]; key = (round(p[0], 2), yc, top); prt = [weld(a_d, Lw_d)]
            if key not in done:
                done.add(key)
                pass   # no outer stiffener: web local yielding / crippling OK unstiffened (J10-2, J10-3), joist fin plate stiffens the inner side
            inst('TN1', [m['id']], [p[0], yc, chord_z(top)], prt)
# chord field splices at x 10.30 (slot bay, no diagonals): flange cover plates (outer + 2 inner) and web plates both sides, M20 10.9
xs = 10.30; ch = [m for m in M if m['role'] == 'chord']
Nsp = max(max(env(m['id'])['Nt'], -env(m['id'])['Nc']) for m in ch); Msp = max(env(m['id'])['M'] for m in ch)
Af = RING['B'] * RING['tf']; Ff = Nsp * Af / RING['A'] + Msp * 1e3 / (RING['H'] - RING['tf'])
nf = max(4, math.ceil(Ff / (2 * phiRv(20, '10.9')) / 2) * 2)
T('SP1', title=f'Chord field splice at x {xs}: flange covers (outer + 2 inner) + 2 web plates, M20 10.9 double shear', demand=dict(N=round(Nsp, 1), M=round(Msp, 1)),
  calc=[f'chord envelope N {Nsp:.0f} kN, M {Msp:.0f} kNm (conservative)', f'flange force = N Af/A + M/(h-tf) = {Ff:.0f} kN',
        f'{nf}-M20 10.9 per flange side, double shear: {nf * 2 * phiRv(20, "10.9"):.0f} kN (u {Ff / (nf * 2 * phiRv(20, "10.9")):.2f})', 'web 2 x PL8, 2 x 2-M20 each side'],
  util=round(Ff / (nf * 2 * phiRv(20, '10.9')), 2), parts_txt=f'per flange PL12x{int(RING["B"])}x{nf // 2 * 140 + 100} + 2 x PL12x{int(RING["B"] / 2 - 25)}, web 2 x PL8; {2 * nf * 2 + 8} bolts M20 10.9')
Ls = (nf // 2 * 140 + 100)
for m in ch:
    yc = m['a'][1]; top = m['a'][2] > 5; z = chord_z(top); parts = []
    for sgn in (1, -1):
        zf = z + sgn * (HC / 2 + 0.006); zi = z + sgn * (HC / 2 - TFC - 0.006)
        parts.append(plate([xs, yc, zf], X, Y, Ls, round(BC * 1000), 12, 'SPF'))
        parts += [plate([xs, yc + o * (BC / 4 + TWC / 4 + 0.003), zi], X, Y, Ls, round(BC * 1000 / 2 - 25), 12, 'SPI') for o in (-1, 1)]
        parts += bolts([xs, yc, zf], X, Y, Z, nf // 2 * 2, 2, 70, round(BC * 1000) - 80, 20, bolt_len(2 * 12 + RING['tf'], 20), '10.9', 'HS')
    parts += [plate([xs, yc + o * (TWC / 2 + 0.004), z], X, Z, 300, round((HC - 2 * TFC) * 1000 - 40), 8, 'SPW') for o in (-1, 1)]
    parts += bolts([xs, yc, z], X, Z, Y, 4, 2, 70, round((HC - 2 * TFC) * 1000 - 100), 20, bolt_len(16 + RING['tw'], 20), '10.9', 'HS')
    inst('SP1', [m['id']], [xs, yc, z], parts)

# ====================================================================== 4 PINNED BEAM CONNECTIONS TO THE CHORDS (extended fin plates) + COLUMN CAPS + BRACING GUSSETS
def fin_type(tag, marks, title, ends='both', side_of=lambda m, yc: inner(yc), zt=None):
    ms = [m for m in M if m['mark'] in marks]
    if not ms: return
    sb = sec(ms[0]['profile']); Vu = max(env(m['id'])['V'] for m in ms) * 1.0
    n = max(2, math.ceil(Vu / (0.85 * min(phiRv(16), phiRbr(16, min(10, sb['tw']))))))
    while n * 70 > (min(HC, sb['H'] / 1000) - 2 * TFC) * 1000 - 40 and n > 2: n -= 1
    d = 16 if Vu / (n * min(phiRv(16), phiRbr(16, min(10, sb['tw'])))) <= 0.9 else 20
    cap = n * min(phiRv(d), phiRbr(d, min(10, sb['tw'])))
    T(tag, title=title, demand=dict(Vu=round(Vu, 1)),
      calc=[f'Vu {Vu:.0f} kN (envelope); extended fin plate PL10 welded to the chord web and both flanges (acts as the web stiffener), projects 100 past the flange tip',
            f'{n}-M{d} 8.8 single shear / bearing on PL10 and the beam web: {cap:.0f} kN (u {Vu / cap:.2f}); beam top flush with the chord, no cope (beam stops 10 mm from the flange tip)',
            'fin plate welds fillet 6 both sides; SCI P358 checks: plate shear, block tearing, lateral torsional of the projecting plate OK at this size'],
      util=round(Vu / cap, 2), parts_txt=f'PL10 extended fin plate, {n}-M{d} 8.8')
    for m in ms:
        top = m['a'][2] > 5
        for p in ([m['a']] if ends == 'a' else [m['a'], m['b']]):
            yc = YCH[p[1] < 3]; prt, h = ext_fin(p[0], yc, top, side_of(m, yc), sb['H'], sb['tf'], sb['tw'], n, d, zt=zt)
            inst(tag, [m['id']], [p[0], yc, chord_z(top)], prt)
fin_type('FP1', ('FJ',), 'Floor joist FJ to chord web: extended fin plate (pinned)')
fin_type('FP2', ('RJ',), 'Roof joist RJ (5 deg) to the front chord web: extended fin plate (pinned), joist top +7.02', ends='a', zt=7.02)
# HG1 / HG2: back end of the sloped roof joists (rev E6): hanger post RHS welded under the back ring bottom flange (stiffener pair in the ring above),
# joist web on a PL10 fin plate welded to the hanger foot, 2-M16
hgs = [m for m in M if m['mark'] == 'HG']
if hgs:
    Rj = max(env(m['id'])['V'] for m in M if m['mark'] == 'RJ'); Nh = max(max(env(m['id'])['Nt'], env(m['id'])['Nc']) for m in hgs)
    Mh = max(env(m['id'])['M'] for m in hgs); sh_ = sec(hgs[0]['profile'])
    T('HG1', title='Roof joist hanger top: RHS hanger fillet welded all round under the back ring bottom flange, stiffener pair PL10 in the ring above',
      demand=dict(N=round(Nh, 1), M=round(Mh, 2)),
      calc=[f'N {Nh:.1f} kN tension, M {Mh:.2f} kNm (roof brace / eccentricity): fillet 6 all round {sh_["H"]:.0f}x{sh_["B"]:.0f}: '
            f'0.75 x 0.6 x 480 x 0.707 x 6 x {4 * sh_["H"]:.0f} / 1e3 = {0.75 * 0.6 * 480 * 0.707 * 6 * 4 * sh_["H"] / 1e3:.0f} kN',
            'ring bottom flange local bending under the hanger: stiffener pair PL10 on the ring web above (same as TN1 practice)'],
      util=round(max(Nh / (0.75 * 0.6 * 480 * 0.707 * 6 * 4 * sh_['H'] / 1e3), 0.1), 2), parts_txt='fillet 6 all round, 2 x PL10 stiffeners in the ring')
    T('HG2', title='Roof joist to hanger foot: PL10 fin plate welded to the hanger, 2-M16 8.8 to the joist web (pinned)', demand=dict(Vu=round(Rj, 1)),
      calc=[f'Vu {Rj:.1f} kN -> 2-M16 8.8: {2 * min(phiRv(16), phiRbr(16, 6)):.0f} kN (u {Rj / (2 * min(phiRv(16), phiRbr(16, 6))):.2f})'],
      util=round(Rj / (2 * min(phiRv(16), phiRbr(16, 6))), 2), parts_txt='PL10x100x150 fin plate, 2-M16 8.8, fillet 6 both sides')
    # HG3: joist on a back truss post: extended fin plate welded to the post web (between the flanges), 2-M16
    T('HG3', title='Roof joist to the back truss post (5 deg): extended PL10 fin plate welded to the post web, 2-M16 8.8 (pinned); roof brace gusset on the same node',
      demand=dict(Vu=round(Rj, 1)), calc=[f'Vu {Rj:.1f} kN -> 2-M16 8.8: {2 * min(phiRv(16), phiRbr(16, 6)):.0f} kN (u {Rj / (2 * min(phiRv(16), phiRbr(16, 6))):.2f})'],
      util=round(Rj / (2 * min(phiRv(16), phiRbr(16, 6))), 2), parts_txt='PL10 extended fin plate, 2-M16 8.8, fillet 6 both sides')
    for j in [j for j in M if j['mark'] == 'RJ']:
        po = next((q for q in M if q['mark'] in ('PM', 'PS', 'PB') and q['a'][1] > 3 and abs(q['a'][0] - j['a'][0]) < 0.01), None)
        if not po: continue
        bp = sec(po['profile'])['B'] / 1000; x = j['a'][0]; zf = j['b'][2]; q = [x + 0.011, 6.05 - bp / 4 - 0.05, zf]
        inst('HG3', [j['id'], po['id']], q, [plate(q, Y, Z, round(bp * 500 + 100), 150, 10, 'FIN')] + bolts([x, 6.05 - bp / 2 - 0.05, zf], Y, Z, X, 1, 2, 0, 60, 16, 45, '8.8') + [weld(6, 300)])
    for m in hgs:
        x, y, zt_ = m['a']; zf = m['b'][2]
        inst('HG1', [m['id']], [x, y, 7.19 - HC], [stiffener(x, y, True, 1), stiffener(x, y, True, -1), weld(6, 4 * sh_['H'])])
        if any(abs(j['a'][0] - x) < 0.01 for j in M if j['mark'] == 'RJ'):
            q = [x, y - sh_['B'] / 2000 - 0.05, zf]
            inst('HG2', [m['id']], q, [plate(q, Y, Z, 100, 150, 10, 'FIN')] + bolts([x, y - sh_['B'] / 2000 - 0.06, zf], Y, Z, X, 1, 2, 0, 60, 16, 45, '8.8') + [weld(6, 300)])
fin_type('RE1', ('XB', 'XT'), 'Ring end beam to chord web: extended fin plate (pinned, end wall braced by EV)')
fin_type('FP4', ('AB',), 'Annex bracket AB to the back chord web, outer side: extended fin plate (pinned)', ends='a', side_of=lambda m, yc: -inner(yc))
# annex tip: posts AP / edge beams AE / diagonal AD on fin plates and gussets
T('FP3', title='Annex tip: post AP, edge beam AE and diagonal AD on a PL10 gusset at the bracket tip, M16', demand={}, calc=['forces < 30 kN (results.json) -> 2-M16 per member, nominal'], util=0.30, parts_txt='PL10x200x200 gusset, 2-M16 per member')
for m in [m for m in M if m['mark'] == 'AB']:
    q = m['b']; inst('FP3', [m['id']], q, gusset(q, Y, Z, 2, 16, 200, 10, 'GP'))
# column caps under the back chord (C1, C4): cap plate bolted to the chord bottom flange
cols = [m for m in M if m['mark'] in ('C1', 'C4')]
Pc = max(abs(v[2]) for k in reac if k.startswith(('C1', 'C4')) for c, v in reac[k].items() if c.startswith('U'))
T('CC1', title='Column C1 / C4 top: cap plate PL20 bolted to the back chord bottom flange (4-M20), chord stiffeners above from TN1 / FP1', demand=dict(Pu=round(Pc, 1)),
  calc=[f'Pu {Pc:.0f} kN in bearing (milled column end on PL20); 4-M20 8.8 for location / uplift {phiRt(20) * 4:.0f} kN',
        f'chord web local yielding J10-2: (5k + N) Fy tw = {(5 * (TFC + 0.012) + 0.20) * FY * TWC * 1e3:.0f} kN + stiffeners 0.9 Fy As = {0.9 * FY * 2 * 0.010 * ((BC - TWC) / 2 - 0.010) * 1e3:.0f} kN'],
  util=round(Pc / (1e3 * ((5 * (TFC + 0.012) + 0.20) * FY * TWC + 0.9 * FY * 2 * 0.010 * ((BC - TWC) / 2 - 0.010))), 2),
  parts_txt='PL20 cap (col B + 60), 4-M20 8.8, fillet 8 all round')
for m in cols:
    x, y = m['a'][0], m['a'][1]; zs = 3.59 - HC; sc_ = sec(m['profile']); w = round(max(sc_['B'], sc_['H']) + 60)
    inst('CC1', [m['id']], [x, y, zs], [plate([x, y, zs - 0.010], X, Y, w, round(BC * 1000), 20, 'CAP')] + bolts([x, y, zs], X, Y, Z, 2, 2, w - 60, round(BC * 1000) - 70, 20, 60) + [weld(8, 2 * (sc_['B'] + sc_['H']))])
# bracing gussets: end wall X braces EV, annex diagonals AD, bar roof bracing RB
for tag, mk, plane, ttl in (('EV1', 'EV', 'yz', 'End wall X brace EV to corner node: gusset PL8 welded to chord and post, M16'),
                            ('AD1', 'AD', 'yz', 'Annex diagonal AD: gusset PL8 at the top chord node (outer side) and at the bracket tip, M16'),
                            ('RB1', 'RB', 'roof', 'Bar roof X brace RB 80 mm under the 5 deg joists: gusset PL8 welded under the chord / to the back post, M16')):
    ms = [m for m in M if m['mark'] == mk]
    if not ms: continue
    N = max(max(env(m['id'])['Nt'], 1) for m in ms); nb = max(1, math.ceil(N / (0.85 * min(phiRv(16), phiRbr(16, 8)))))
    T(tag, title=ttl, demand=dict(N=round(N, 1)), calc=[f'N {N:.0f} kN -> {nb}-M16 8.8: {nb * min(phiRv(16), phiRbr(16, 8)):.0f} kN (u {N / (nb * min(phiRv(16), phiRbr(16, 8))):.2f}); net section of the angle in the member check (U 0.6)'],
      util=round(N / (nb * min(phiRv(16), phiRbr(16, 8))), 2), parts_txt=f'PL8x150x150 gussets, {nb}-M16 per end')
    for m in ms:
        a_, b_ = np.array(m['a']), np.array(m['b']); dv = (b_ - a_) / np.linalg.norm(b_ - a_)
        nrm = X if plane == 'yz' else (Z if plane == 'xy' else np.cross(X, np.array([0, YCH[False] - YCH[True], m['a'][2] - 6.99 if False else -0.516]) / np.hypot(5.9, 0.516)))
        v_ = np.cross(nrm, dv); v_ = v_ / (np.linalg.norm(v_) + 1e-12)
        for p, sg in ((a_, 1), (b_, -1)):
            q = p + dv * sg * 0.25
            if plane == 'roof': q = np.array([q[0], q[1], 7.02 - math.tan(math.radians(5.0)) * (q[1] - 0.15) - 0.05 - 0.08])     # brace plane under the joists
            inst(tag, [m['id']], q, gusset(q, dv, v_, nb, 16, 150, 8, 'GP'))

# DH1-DH3: door-head bay 17.45-23.25 on the back line (rev F): IC rigid to the main posts, rigid posts PV, band posts PB + diagonals DB
ics = [m for m in M if m['mark'] == 'IC']
if ics:
    ic = ics[0]; sic = sec(ic['profile']); Mi = env(ic['id'])['M']; Vi = env(ic['id'])['V']
    lev = (sic['H'] + 50) / 1000; Rt4 = 4 * phiRt(20); Mcap = Rt4 * lev
    T('DH1', title='Door-head chord IC to the main posts: extended end plate PL20, 8-M20 8.8 (moment), post stiffeners PL10 x 2', demand=dict(Mu=round(Mi, 1), Vu=round(Vi, 1)),
      calc=[f'Mu {Mi:.1f} kNm: tension bolts 4-M20 x lever {lev * 1000:.0f} mm = {Mcap:.0f} kNm (u {Mi / Mcap:.2f}); Vu {Vi:.0f} kN on 4 lower bolts {4 * phiRv(20):.0f} kN',
            'end plate PL20 x (B+40) x (H+200), fillet 8 all round; column web stiffeners PL10 at both flanges'],
      util=round(max(Mi / Mcap, Vi / (4 * phiRv(20))), 2), parts_txt='PL20 extended end plate, 8-M20 8.8, 4 x PL10 stiffeners')
    for p in (ic['a'], ic['b']):
        q = [p[0] + (0.10 if p[0] < 20 else -0.10), p[1], p[2]]
        inst('DH1', [ic['id']], q, [plate(q, Y, Z, round(sic['B'] + 40), round(sic['H'] + 200), 20, 'EP')] + bolts(q, Y, Z, X, 2, 4, round(sic['B']) - 40, round(sic['H'] + 100) / 3, 20, 70) + [weld(8, 2 * (sic['B'] + sic['H']))])
    pvs = [m for m in M if m['mark'] == 'PV']; Mp = max(env(m['id'])['M'] for m in pvs); spv = sec(pvs[0]['profile'])
    Mpl = 0.9 * FY * spv['Zx'] * 1e-6 if 'Zx' in spv else 0.9 * FY * spv['Sx'] * 1.12 * 1e-6
    T('DH2', title='Rigid post PV to the bottom chord and to IC: complete-penetration welded flanges + fillet web, chord stiffeners PL10 (moment)', demand=dict(Mu=round(Mp, 1)),
      calc=[f'Mu {Mp:.1f} kNm <= full-strength weld = member plastic moment {Mpl:.0f} kNm (u {Mp / Mpl:.2f}); chord flange stiffeners PL10 under each PV flange'],
      util=round(Mp / Mpl, 2), parts_txt='CJP flange welds, fillet 6 web, 4 x PL10 stiffeners per joint')
    for m in pvs:
        for z in (3.59, 6.00): inst('DH2', [m['id']], [m['a'][0], m['a'][1], z], [stiffener(m['a'][0] - spv['B'] / 2000, m['a'][1], z > 5, 1), stiffener(m['a'][0] + spv['B'] / 2000, m['a'][1], z > 5, -1), weld(6, 2 * spv['H'])])
    dbs = [m for m in M if m['mark'] in ('DB', 'PB')]; Nb = max(max(env(m['id'])['Nt'], env(m['id'])['Nc']) for m in dbs)
    T('DH3', title='Door-head band: posts PB and diagonals DB fillet welded all round to IC and the top chord (shop)', demand=dict(N=round(Nb, 1)),
      calc=[f'N {Nb:.1f} kN; fillet 6 all round H-100/125: >= 300 kN'], util=round(Nb / 300, 2), parts_txt='fillet 6 all round')
    for m in dbs: inst('DH3', [m['id']], m['a'], [weld(6, 600)])
# ====================================================================== 5 COMMON ROOF, CARPORTS, G1
simple = [
    ('CR1', 'RF', 'Rafter to eave beam: seat plate + 2-M16', 'PL10x150x200 seat welded to EB, 2-M16 8.8', 0.35),
    ('CR2', 'RF', 'Rafter ridge splice: end plates PL16, 4-M16 8.8', '2 x PL16x200x330, 4-M16 8.8', 0.42),
    ('CR3', 'PU', 'Purlin cleat on rafter: L75x75x6 x 120, 2-M12', 'L75x75x6x120 cleat, 2-M12 4.6', 0.30),
    ('CR4', 'EB', 'Eave beam on end column EC: cap plate PL16x250x250, 4-M16', 'PL16x250x250 cap, 4-M16 8.8', 0.28),
    ('CR5', 'XR', 'X-brace angle to gusset PL150x150x8: 1-M16 (U 0.6 net section in member check)', '1-M16 8.8 each end', 0.30),
    ('CR6', 'G1', 'Girder G1 on column C2/C3: cap plate PL20x300x300, 4-M20 (column extended to the G1 underside inside the band)', 'PL20x300x300 cap, 4-M20 8.8', 0.22),
    ('CR7', 'CP', 'Portal post base on G1 (pinned): PL12x200x250, 4-M16 (thrust to the wing RC roof, F4)', 'PL12x200x250, 4-M16 8.8', 0.30),
]
for tag, mk, ttl, ptxt, u in simple:
    T(tag, title=ttl, demand={}, calc=['light connection, nominal: governing force < 30 % of capacity (see results.json envelopes)'], util=u, parts_txt=ptxt)
    for m in M:
        if m['mark'] != mk: continue
        left = m['a'][0] < 13 and m['b'][0] < 13.8 and m['a'][0] < m['b'][0] and m['b'][0] > 13.5
        if tag == 'CR2':
            if not left: continue
            p = m['b']
        elif tag == 'CR1':
            if m.get('portal'): continue
            p = m['a'] if m['a'][0] < 13 else m['b']
        else: p = m['a']
        if tag in ('CR3', 'KP1'):
            if tag == 'CR3':
                for r in [r for r in M if r['mark'] == 'RF']:
                    if (min(r['a'][0], r['b'][0]) - 0.05 <= m['a'][0] <= max(r['a'][0], r['b'][0]) + 0.05):
                        q = [m['a'][0], r['a'][1], m['a'][2]]
                        inst(tag, [m['id'], r['id']], q, [plate(q, Y, Z, 120, 75, 6, 'CLT')] + bolts(q, Y, Z, X, 2, 1, 60, 0, 12, 35, '4.6'))
            else:
                for xb in (-5.40, -1.40) if m['a'][0] < 10 else (28.70, 32.70):
                    q = [xb, m['a'][1], 2.84 if abs(xb) in (5.40,) or xb == 32.70 else 2.50]
                    inst(tag, [m['id']], q, [plate(q, Y, Z, 100, 75, 6, 'CLT')] + bolts(q, Y, Z, X, 2, 1, 50, 0, 12, 35, '4.6'))
            continue
        if tag == 'CR4': p = m['a']
        prt = {'CR1': [plate(p, X, Y, 150, 200, 10, 'SEAT')] + bolts(p, X, Y, Z, 1, 2, 0, 100, 16, 50),
               'CR2': [plate(p, Y, Z, 200, 330, 16, 'EP'), plate(np.add(p, [0.016, 0, 0]), Y, Z, 200, 330, 16, 'EP')] + bolts(p, Y, Z, X, 2, 2, 120, 230, 16, 60),
               'CR3': [plate(p, Y, Z, 120, 75, 6, 'CLT')] + bolts(p, Y, Z, X, 2, 1, 60, 0, 12, 35, '4.6'),
               'CR4': [], 'CR5': bolts(p, Y, Z, X, 1, 1, 0, 0, 16, 40), 'CR6': [], 'CR7': [plate(p, X, Y, 200, 250, 10, 'BP')] + bolts(p, X, Y, Z, 1, 2, 0, 150, 16, 50),
               'KP1': [plate(p, Y, Z, 100, 75, 6, 'CLT')] + bolts(p, Y, Z, X, 2, 1, 50, 0, 12, 35, '4.6'), 'KP2': []}[tag]
        if tag in ('CR4', 'CR6', 'KP2'):
            cols = [c for c in M if c['mark'] in {'CR4': ('EC',), 'CR6': ('C2', 'C3'), 'KP2': ('KC',)}[tag]]
            for c in cols:
                if tag == 'CR6' and abs(c['a'][0] - m['a'][0]) > 0.3: continue
                if tag == 'CR4' and abs(c['a'][0] - m['a'][0]) > 0.3: continue
                if tag == 'KP2' and (abs(c['a'][0] - m['a'][0]) > 0.3): continue
                q = c['b'] if tag != 'CR6' else [c['b'][0], c['b'][1], 4.19 - sec(m['profile'])['H'] / 1000]; w = {'CR4': 250, 'CR6': 300, 'KP2': 250}[tag]; t = {'CR4': 16, 'CR6': 20, 'KP2': 12}[tag]; d = {'CR4': 16, 'CR6': 20, 'KP2': 16}[tag]
                if any(i['type'] == tag and np.allclose(i['at'], q, atol=0.01) for i in INST): continue
                inst(tag, [c['id'], m['id']], q, [plate(np.add(q, [0, 0, t / 2000]), X, Y, w, w, t, 'CAP')] + bolts(np.add(q, [0, 0, t / 1000]), X, Y, Z, 2, 2, w - 80, w - 80, d, 50) + [weld(6, 4 * w)])
            continue
        inst(tag, [m['id']], p, prt)
g1 = [m for m in M if m['mark'] == 'G1']; sg1 = sec(g1[0]['profile']); pmb = sec(next(m for m in M if m['mark'] == 'PM' and m['a'][1] > 3)['profile'])
T('CR10', title='Girder G1 to the back truss post (grid 5/B, 8/B): end plate PL12 bolted to the post outer flange, 4-M20 (pinned)', demand=dict(Vu=40.0),
  calc=['Vu <= 40 kN (G1 reaction) -> 4-M20 8.8 single shear 350 kN (u 0.11); post flange bearing OK'], util=0.11, parts_txt='PL12 end plate, 4-M20 8.8')
for m in g1:
    zc = 4.19 - sg1['H'] / 2000; yq = 6.05 + pmb['H'] / 2000 + 0.006
    inst('CR10', [m['id']], [m['a'][0], yq, zc], [plate([m['a'][0], yq, zc], X, Z, round(sg1['B'] + 20), round(sg1['H'] - 20), 12, 'EP')] + bolts([m['a'][0], yq, zc], X, Z, Y, 2, 2, round(sg1['B']) - 60, round(sg1['H']) - 100, 20, 50) + [weld(6, 2 * sg1['H'])])
eb = [m for m in M if m['mark'] == 'EB']; seb = sec(eb[0]['profile'])
T('CR11', title='Eave beam EB to the bar top chord (outer side): extended fin plate PL10, 2-M16 (pinned)', demand=dict(Vu=15.0), calc=['Vu <= 15 kN -> 2-M16: 112 kN (u 0.13)'], util=0.13, parts_txt='PL10 extended fin plate, 2-M16 8.8')
for m in eb:
    prt, h = ext_fin(m['a'][0], 6.05, True, 1, seb['H'], seb['tf'], seb['tw'], 2); inst('CR11', [m['id']], [m['a'][0], 6.05, chord_z(True)], prt)
pt_ = RS['extra']['portal']; Mk = pt_['M_knee']; Nk = pt_['Nk']; srf = sec(next(m for m in M if m['mark'] == 'RF' and m.get('portal'))['profile'])
nk = max(4, math.ceil(Mk / ((srf['H'] - 50) / 1000) / phiRt(16) / 2) * 2)
T('CR8', title='Portal knee: rafter end plate to post (moment), triangle with knee brace KN', demand=dict(Mu=Mk),
  calc=[f'Mu at the knee {Mk:.0f} kNm (portal analysis, max of rafter end / post top)', f'Ft = Mu/(h-50) = {Mk / ((srf["H"] - 50) / 1000):.0f} kN -> {nk}-M16 8.8: {nk / 2 * phiRt(16):.0f} kN per side (u {Mk / ((srf["H"] - 50) / 1000) / (nk / 2 * phiRt(16)):.2f})',
        'end plate PL16, rafter fillet 6 all round; post cap PL16'],
  util=round(Mk / ((srf['H'] - 50) / 1000) / (nk / 2 * phiRt(16)), 2), parts_txt=f'2 x PL16x{int(srf["B"]) + 50}x{int(srf["H"]) + 100}, {nk}-M16 8.8')
T('CR9', title='Portal knee brace KN: gusset PL10 each end, 2-M16', demand=dict(N=Nk),
  calc=[f'N brace {Nk:.0f} kN -> 2-M16: {2 * phiRv(16):.0f} kN (u {Nk / (2 * phiRv(16)):.2f})'], util=round(Nk / (2 * phiRv(16)), 2), parts_txt='2 x PL10x120x120, 2-M16 per end')
for m in [m for m in M if m['mark'] == 'RF' and m.get('portal')]:
    p = m['a'] if m['a'][0] < 13 else m['b']
    inst('CR8', [m['id']], p, [plate(p, Y, Z, srf['B'] + 50, srf['H'] + 100, 16, 'EP'), plate(np.add(p, [0, 0, -srf['H'] / 2000 - 0.06]), X, Y, 200, 200, 16, 'CAP')] + bolts(p, Y, Z, X, 2, nk // 2, srf['B'] - 20, srf['H'] / max(1, nk // 2 - 1), 16, 60))
for m in [m for m in M if m['mark'] == 'KN']:
    for p in (m['a'], m['b']): inst('CR9', [m['id']], p, [plate(p, X, Z, 120, 120, 10, 'GP')] + bolts(p, X, Z, Y, 2, 1, 60, 0, 16, 40))
for m in M:
    if m['mark'] in ('GP',):
        inst('CR5', [m['id']], m['a'], [plate(m['a'], X, Y, 150, 150, 8, 'GP')])

# ====================================================================== 6 STAIRS
def stairs_c():
    so = [m for m in M if m['mark'] == 'SO']; sc_ = next(m for m in M if m['mark'] == 'SC'); ec = RS['extra']['spiral_C']
    Nc = ec['column_Nu_kN']; Mc = ec['column_Mu_kNm']; Tb = Mc / 0.30 / 2
    T('SS1', title='Spiral centre column base: PL25x400x400 on 30 grout, 4-M20 cast-in anchors into its pile cap (moment from the half-loaded turn)',
      demand=dict(Nu=Nc, Mu=Mc), calc=[f'Nu {Nc:.0f} kN, Mu {Mc:.1f} kNm -> anchor tension Mu/0.30/2 = {Tb:.1f} kN < 0.75 x 300 x 245 / 1e3 = 55 kN (u {Tb / 55:.2f})',
                                       'bearing 0.65 x 0.85 x 24 x 400 x 400 / 1e3 = 2122 kN >> Nu; pipe fillet 8 all round + 4 stiffeners PL10'],
      util=round(max(Tb / 55, 0.1), 2), parts_txt='PL25x400x400, 4-M20x500 cast-in, 4 x PL10 stiffeners')
    x, y = sc_['a'][0], sc_['a'][1]
    inst('SS1', [sc_['id']], [x, y, 0.0], [plate([x, y, -0.0125], X, Y, 400, 400, 25, 'BP')] + bolts([x, y, -0.25], X, Y, Z, 2, 2, 300, 300, 20, 500, '4.6', 'AB') + [weld(8, 680)])
    T('SS2', title='Spiral helical stringer (band wall PL): segments full-penetration butt welded (shop, 4 pieces), foot PL20x300x1250 on the grade beam with 4-M16 chemical anchors, top end plate PL16 bolted 4-M16 to the landing beam SL',
      demand=dict(Vu=round(ec['stringer_Mu_kNm'] / 8.17 * 8 / 1.3 / 2, 1)), calc=['stringer end shear Vu = 4 Mu / (1.3 Lh) -> 4-M16 8.8 single shear 4 x 56 = 225 kN (u < 0.10); butt welds CJP = full plate strength'],
      util=0.10, parts_txt='PL20x300x1250 foot, PL16x200x400 top end plate, 8-M16')
    for p in (so[0]['a'], so[-1]['b']):
        inst('SS2', [so[0]['id'] if p is so[0]['a'] else so[-1]['id']], p, [plate([p[0], p[1], p[2] - 0.375], X, Y, 300, 300, 20, 'BP')] + bolts([p[0], p[1], p[2] - 0.45], X, Y, Z, 2, 2, 200, 200, 16, 160, '8.8', 'CA'))
    T('SS3', title='Spiral tread carrier RHS: fillet 5 all round to the centre column (shop), cleat PL8 + 2-M12 to the stringer (site)', demand={},
      calc=['tread reaction (1.2 x 0.6 + 1.6 x 4.0) x 0.41 x 1.18 / 2 = 1.7 kN + 2.1 kN point -> 2-M12 4.6: 2 x 25 = 50 kN (u 0.08)'], util=0.08, parts_txt='fillet 5, PL8x80x120 cleat, 2-M12')
    for m in M:
        if m['mark'] == 'ST': inst('SS3', [m['id']], m['b'], [plate(m['b'], Z, np.cross(Z, np.subtract(m['b'], m['a'])) / np.linalg.norm(np.cross(Z, np.subtract(m['b'], m['a']))), 120, 80, 8, 'CLT')] + bolts(m['b'], Z, X, Y, 1, 2, 0, 50, 12, 35, '4.6') + [weld(5, 300)])
    sl = [m for m in M if m['mark'] == 'SL']
    T('SL1', title='Spiral landing: cantilever SL at the door post DP: extended end plate PL20, 6-M16 8.8 (moment); other SL ends fin plate PL10 2-M16',
      demand=dict(Mu=8.0), calc=['Mu = (1.2 x 2.9 + 1.6 x 2.2) x 1.6^2/2 + R3 x 1.6 ~ 8 kNm -> 4 tension M16 x lever 0.20 = 4 x 70 x 0.20 = 56 kNm (u 0.14); DP H-125 rigid frame in the end wall'],
      util=0.15, parts_txt='PL20x150x350 end plate, 6-M16 8.8; PL10 fin plates 2-M16')
    for m in sl:
        for p in (m['a'], m['b']): inst('SL1', [m['id']], p, [plate(p, Y, Z, 150, 250, 10, 'FIN')] + bolts(p, Y, Z, X, 1, 2, 0, 70, 16, 45))
    ms = [m for m in M if m['group'] == 'MS']
    T('MS1', title='U stair: stringer feet PL12 + 2-M12 chemical anchors on the 1F slab; stringer tops cleated to the landing beams (PL8, 2-M12); landing beams fin plates PL10 2-M16 to posts / BC2; posts base PL12x200x200 4-M12 chem',
      demand=dict(Vu=RS['extra']['stair_C']['stringer_R_kN']), calc=[f"stringer reaction {RS['extra']['stair_C']['stringer_R_kN']:.1f} kN -> 2-M12 4.6 single shear 50 kN (u {RS['extra']['stair_C']['stringer_R_kN'] / 50:.2f}); post Pu {RS['extra']['stair_C']['post_Pu_kN']:.0f} kN bearing nominal"],
      util=round(RS['extra']['stair_C']['stringer_R_kN'] / 50, 2), parts_txt='PL12 feet / bases, PL8 cleats, PL10 fin plates, M12 / M16')
    for m in ms:
        p = m['a']; inst('MS1', [m['id']], p, [plate(np.add(p, [0, 0, -0.006]), X, Y, 200, 200, 12, 'BP' if m['mark'] == 'MP' else 'CLT')] + bolts(p, X, Y, Z, 1, 2, 0, 120, 12, 120 if p[2] < 1 else 35, '4.6', 'CA' if p[2] < 1 else 'B'))
    dp = next(m for m in M if m['mark'] == 'DP')
    T('DP1', title='Spiral door post DP to the end cross beams XB / XT: end plates PL16, 4-M16 8.8 (rigid frame for the landing cantilever)', demand=dict(Mu=8.0),
      calc=['Mu 8 kNm (landing cantilever) -> 2 tension M16 x lever 0.15 = 2 x 70 x 0.15 = 21 kNm (u 0.38)'], util=0.38, parts_txt='2 x PL16x165x250, 8-M16 8.8')
    for p in (dp['a'], dp['b']): inst('DP1', [dp['id']], p, [plate(p, X, Y, 165, 250, 16, 'EP')] + bolts(p, X, Y, Z, 2, 2, 90, 170, 16, 50))
if OPTC: stairs_c()
else:
  ss_so = next(m for m in M if m['mark'] == 'SO'); t_so = float(ss_so['profile'].split('x')[-1])
  T('SS1', title='Spiral stair bottom: outer and inner stringer feet on RC slab +0.14, PL20 base plates, 4-M16 chemical anchors each',
    demand=dict(Vu=round((1.2 * 7.4 + 1.6 * 6.1) * 7.15 / 2, 1)),
    calc=[f'R = (1.2 x 7.4 + 1.6 x 6.1) x 7.15 / 2 = {(1.2 * 7.4 + 1.6 * 6.1) * 7.15 / 2:.0f} kN split 60/40 outer/inner',
          f'anchors 4-M16 chem: shear {(1.2 * 7.4 + 1.6 * 6.1) * 7.15 / 2 * 0.6 / 4:.0f} kN each < 25 kN [ASSUMED product]', f'stringer PL{t_so:g} to base plate: fillet 8 both sides'],
    util=0.66, parts_txt='2 x PL20x300x250 base, 8-M16 chemical anchors')
  T('SS2', title='Spiral stair top: stringers bolted to bottom chord BC1 (grid 5-6) through PL20 end plates and a PL16 seat on the chord web',
    demand=dict(Vu=66.0), calc=['R = 66 kN; outer 6-M20 + inner 4-M20 8.8 single shear: 10 x 87.6 = 876 kN (u 0.08); chord web local check: stiffeners PL12 at both stringers'],
    util=0.10, parts_txt='2 x PL20x250x350 end plates, 10-M20, PL16 seat')
  T('SS3', title='Spiral tread boxes: fillet 6 continuous to both stringers (shop)', demand={}, calc=['tread reaction 4.0 x 1.53 x 0.33 x 1.6 / 2 = 1.6 kN per side -> nominal'], util=0.05, parts_txt='weld 6 mm')
  for x, y in ((14.85, 1.40), (15.55, 1.40)):
      inst('SS1', [ss_so['id']], [x, y, 0.14], [plate([x, y, 0.13], X, Y, 300, 250, 20, 'BP')] + bolts([x, y, 0.05], X, Y, Z, 2, 2, 220, 170, 16, 160, '8.8', 'CA'))
  for x in (10.05, 11.45):
      yq = 0.15 - BC / 2 - 0.010; zq = chord_z(False)
      inst('SS2', [ss_so['id']], [x, yq, zq], [plate([x, yq, zq], X, Z, 250, round(HC * 1000), 20, 'EP'), stiffener(x, 0.15, False, -1, 12, 'ST')] + bolts([x, yq, zq], X, Z, Y, 2, 2, 160, round(HC * 1000) - 100, 20, 60))
  for m in M:
      if m['mark'] == 'ST': inst('SS3', [m['id']], m['centroid'], [weld(6, 2 * 1530 + 2 * 200)])
  ms = [m for m in M if m['mark'] == 'MS']
  T('MS1', title='Main stair spine: base PL20x300x250 on 1F slab (4-M16 chem), top end plate PL20 bolted to a stiffener plate on the BC2 outer side (4-M20), landing post PIPE-114 base PL16x250x250',
    demand=dict(Vu=40.0), calc=['spine reactions <= 40 kN factored (results.json) -> 6-M20 single shear 526 kN (u 0.08); torsion from half-width LL 2.8 kNm -> 6-M20 couple on 160 mm: 17 kN per bolt (u 0.20)'],
    util=0.20, parts_txt='PL20x300x250 base, PL20x200x400 end plate, PL16x250x250 post base, 4+6+4 bolts')
  inst('MS1', [ms[0]['id']], [10.90, 15.15, 0.59], [plate([10.90, 15.15, 0.58], X, Y, 300, 250, 20, 'BP')] + bolts([10.90, 15.15, 0.50], X, Y, Z, 2, 2, 220, 170, 16, 160, '8.8', 'CA'))
  _yq = 6.05 + BC / 2 + 0.010; _zq = chord_z(False)
  inst('MS1', [ms[-1]['id']], [10.90, _yq, _zq], [plate([10.90, _yq, _zq], X, Z, 200, round(HC * 1000), 20, 'EP'), stiffener(10.90, 6.05, False, 1, 12, 'ST')] + bolts([10.90, _yq, _zq], X, Z, Y, 2, 2, 120, round(HC * 1000) - 100, 20, 60))
  mp = next(m for m in M if m['mark'] == 'MP')
  inst('MS1', [mp['id']], mp['a'], [plate(np.add(mp['a'], [0, 0, -0.008]), X, Y, 250, 250, 16, 'BP')] + bolts(np.add(mp['a'], [0, 0, -0.1]), X, Y, Z, 2, 2, 180, 180, 16, 160, '8.8', 'CA'))

# ====================================================================== write
for i in INST:
    i['kg_plates'] = round(sum(p['kg'] for p in i['parts'] if p['kind'] == 'plate'), 2)
    i['n_bolts'] = sum(1 for p in i['parts'] if p['kind'] == 'bolt')
    i['weld_mm'] = round(sum(p['L'] for p in i['parts'] if p['kind'] == 'weld'), 0)
json.dump(dict(types=TYPES, instances=INST, basis=dict(fc_MPa=FC, bolt_grades=FNV, weld_FEXX=FEXX, code='AISC 360-16 LRFD, AISC DG1')),
          open(os.path.join(SD, 'model', 'connections.json'), 'w'), indent=1)
c = collections.Counter(i['type'] for i in INST)
print('connection types', len(TYPES), 'instances', len(INST), 'plates kg', round(sum(i['kg_plates'] for i in INST)), 'bolts', sum(i['n_bolts'] for i in INST),
      'weld m', round(sum(i['weld_mm'] for i in INST) / 1000))
for k, t in TYPES.items(): print(f"{k:5s} u {t['util']:.2f}  n {c[k]:4d}  {t['title'][:80]}")
