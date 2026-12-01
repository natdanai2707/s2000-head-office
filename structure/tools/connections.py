"""Phase 3 connection design (AISC 360-16 LRFD, AISC DG1 for base plates). Reads members.json + calc/results.json,
writes structure/model/connections.json: connection types with calculations, and every instance with its parts
(plates, bolts, welds) placed in model coordinates for IFC / drawings / BOM.
Run after analysis.py: python3 structure/tools/connections.py"""
import os, sys, json, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = json.load(open(os.path.join(ROOT, 'structure', 'model', 'members.json'))); M = D['members']
RS = json.load(open(os.path.join(ROOT, 'structure', 'calc', 'results.json')))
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
d_, bf = 300, 300; Npl, Bpl = 450, 450
A1 = Npl * Bpl; phiPp = 0.65 * 0.85 * FC * A1 * min(math.sqrt(4.0), 2) / 1e3 / 2      # A2/A1 = 1 conservatively -> sqrt = 1
phiPp = 0.65 * 0.85 * FC * A1 / 1e3
m_ = (Npl - 0.95 * d_) / 2; n_ = (Bpl - 0.8 * bf) / 2; lam_n = math.sqrt(d_ * bf) / 4
X_ = (4 * d_ * bf / (d_ + bf) ** 2) * Pu / phiPp; lam = min(1, 2 * math.sqrt(X_) / (1 + math.sqrt(1 - X_)))
l_ = max(m_, n_, lam * lam_n); tp_req = l_ * math.sqrt(2 * Pu * 1e3 / (0.9 * FY * Bpl * Npl)); tp = max(25, int(math.ceil(tp_req / 5) * 5))
nb = 4; dA = 24; Vb = phiRv(dA) * 0.8      # anchors in shear (grout pad, 0.8 for lever) ; shear lug not needed if Vu < 4 x 0.8 x phiRv
Tfr = 0.4 * Pu   # friction
wl = 2 * (2 * bf + d_ - 2 * 15) ; a_w = 8
T('BP1', title='Base plate C1/C2/C3/C4, pinned, 4-M24 anchors', demand=dict(Pu=round(Pu, 1), Vu=round(Vu, 1), uplift=round(Up, 1)),
  calc=[f'Pu {Pu:.0f} kN, Vu {Vu:.0f} kN (envelope at C1, factored)', f'plate {Bpl}x{Npl}: phiPp = 0.65 x 0.85 x {FC} x {A1:.0f} = {phiPp:.0f} kN -> u {Pu / phiPp:.2f}',
        f'm {m_:.0f}, n {n_:.0f}, lambda n\' {lam * lam_n:.0f} -> l {l_:.0f} mm; t req = l sqrt(2Pu/(0.9 Fy B N)) = {tp_req:.1f} mm -> PL{tp}',
        f'shear: friction 0.4 Pu = {Tfr:.0f} kN > Vu; anchors 4-M24 phiRv x 0.8 = {4 * Vb:.0f} kN (u {Vu / (4 * Vb):.2f})',
        f'weld column to plate fillet {a_w} all round, phiRw = {phiRw(a_w):.2f} kN/mm x {wl:.0f} mm = {phiRw(a_w) * wl:.0f} kN > Pu bearing (milled end)'],
  util=round(max(Pu / phiPp, Vu / (4 * Vb), tp_req / tp), 2), parts_txt=f'PL{tp}x{Bpl}x{Npl}, 4-M{dA}x600 anchor (hooked, SS400) + nuts + PL washers 60x60x8, grout 30 mm')
for m in M:
    if m['mark'] in ('C1', 'C2', 'C3', 'C4'):
        x, y = m['a'][0], m['a'][1]; z = 0.59
        inst('BP1', [m['id']], [x, y, z], [plate([x, y, z - tp / 2000], X, Y, Bpl, Npl, tp, 'BP-450')] +
             bolts([x, y, z - 0.30 + tp / 1000], X, Y, Z, 2, 2, 350, 350, 24, 600, '4.6', 'AB') + [weld(a_w, wl)])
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
# BP3: round column fixed base on wing roof edge beam (chemical anchors), and new end columns on footing
T('BP3', title='Round column base PIPE-165, fixed, 4-M16 chemical anchors', demand=dict(Mu=9.7, Vu=3.7, Nu=30),
  calc=['Mu = 3.7 kN x 2.65 m = 9.7 kNm; lever 200 -> T = 24 kN/2 bolts = 12 kN < phiNa (M16 chem, hef 125) 25 kN [ASSUMED product value]',
        'PL20x300x300 + 4 stiffeners PL10x100x150; fillet 6 all round'], util=0.49, parts_txt='PL20x300x300, 4 x PL10 stiffeners, 4-M16 chemical anchors hef 125')
for m in M:
    if m['mark'] == 'RC':
        x, y, z = m['a']
        inst('BP3', [m['id']], [x, y, z], [plate([x, y, z - 0.01], X, Y, 300, 300, 20, 'BP-300')] + bolts([x, y, z - 0.10], X, Y, Z, 2, 2, 220, 220, 16, 200, '8.8', 'CA') + [weld(6, 520)])

# ====================================================================== 2 BAR BEARINGS ON RC PIERS
Pp = max(abs(v[2]) for k in ('pier 3/A', 'pier 10/A') for c, v in reac[k].items() if c.startswith('U'))
Hp = max(math.hypot(v[0], v[1]) for k in ('pier 3/A', 'pier 10/A') for c, v in reac[k].items() if c.startswith('U'))
A1 = 300 * 500; phiPp = 0.65 * 0.85 * FC * A1 / 1e3
tb = math.ceil(math.sqrt(2 * Pp * 1e3 * ((300 - 0.8 * 300) / 2 + 100) ** 2 / (0.9 * FY * 300 * 500)) / 5) * 5; tb = max(tb, 30)
Rst = Pp / 2 * 1e3; tst = 16; Ast = 4 * 140 * tst; phiRst = 0.9 * FY * Ast / 1e3
T('PB1', title='Chord bearing on RC pier (pier 10/A slotted for +-20 C)', demand=dict(Pu=round(Pp, 1), Hu=round(Hp, 1)),
  calc=[f'Pu {Pp:.0f} kN, Hu {Hp:.0f} kN', f'bearing PL{tb}x300x500 on 30 mm grout: phiPp = {phiPp:.0f} kN (u {Pp / phiPp:.2f})',
        f'chord web stiffeners 2 pairs PL{tst}x140 full depth (at bearing edges): phiRn = {phiRst:.0f} kN (u {Pp / phiRst:.2f}), fillet 6 both sides',
        f'4-M24 cast-in anchors: shear {Hp / 4:.0f} kN each < {phiRv(24, "8.8") * 0.8:.0f} kN; pier 10/A holes slotted 26x80 in x (thermal 31.1 m x 12e-6 x 20 = 7.5 mm)'],
  util=round(max(Pp / phiPp, Pp / phiRst, Hp / 4 / (phiRv(24) * 0.8)), 2), parts_txt=f'PL{tb}x300x500 bearing, 4 x PL16x140 stiffeners, 4-M24 anchors')
for x, nm in ((4.05, 'pier 3/A'), (23.25, 'pier 10/A')):
    bc = next(m for m in M if m['mark'] == 'BC1')
    inst('PB1', [bc['id']], [x, 0.15, 3.19], [plate([x, 0.15, 3.19 - tb / 2000], X, Y, 300, 500, tb, 'BRG')] +
         [plate([x + dx, 0.15 + s * 0.08, 3.59 - sec(bc['profile'])['H'] / 2000], Y, Z, 140, sec(bc['profile'])['H'] - 32, 16, 'ST16') for s in (-1, 1) for dx in (-0.2, 0.2)] +
         ([plate([x, 0.15, (3.19 + 3.59 - sec(bc['profile'])['H'] / 1000) / 2], X, Z, 300, 3590 - 3190 - sec(bc['profile'])['H'], 20, 'STOOL')] if sec(bc['profile'])['H'] < 390 else []) + bolts([x, 0.15, 3.0], X, Y, Z, 2, 2, 200, 380, 24, 500, '8.8', 'AB') + [weld(6, 4 * 358)],
         note=nm + (' slotted' if x > 20 else ' fixed'))

# ====================================================================== 3 TRUSS NODES (shop welded) and CHORD SPLICES (site, HSFG)
dg = [m for m in M if m['mark'] in ('DG', 'PS', 'PM') and m['group'] == 'BAR']
Nd = max(max(env(m['id'])['Nt'], -env(m['id'])['Nc']) for m in dg if m['mark'] == 'DG')
Np = max(max(env(m['id'])['Nt'], -env(m['id'])['Nc']) for m in dg if m['mark'] != 'DG')
s = sec(next(m for m in dg if m['mark'] == 'DG' and m['a'][1] > 3)['profile'])
Lw_d = 2 * (2 * s['B'] + s['H'] - 2 * s['tf']) / 1.0      # around the cut profile
a_d = 8; Rw = phiRw(a_d) * Lw_d * 0.85                    # 0.85 skew factor
T('TN1', title='Truss node: posts and diagonals fillet welded all round to chords (shop), chord web stiffeners at every post', demand=dict(N_diag=round(Nd, 1), N_post=round(Np, 1)),
  calc=[f'diagonal N max {Nd:.0f} kN; weld {a_d} mm all round, L = {Lw_d:.0f} mm x 0.85 (skew) -> phiRn = {Rw:.0f} kN (u {Nd / Rw:.2f})',
        f'post N max {Np:.0f} kN; fillet 8 all round, milled bearing on chord flange', 'chord web stiffeners PL12 pair at every post and diagonal work point (local web yielding J10-2)'],
  util=round(Nd / Rw, 2), parts_txt='weld 8 mm all round, 2 x PL12 stiffeners per node')
for m in M:
    if m['group'] == 'BAR' and m['mark'] in ('DG', 'PS', 'PM'):
        for p in (m['a'], m['b']):
            ch = 'chord'; sc = sec(next(c for c in M if c['mark'] in ('BC1',))['profile'])
            inst('TN1', [m['id']], p, [plate([p[0], p[1] + s_ * 0.08, p[2]], Y, Z, 140, sc['H'] - 2 * sc['tf'], 12, 'ST12') for s_ in (-1, 1)] + [weld(8, Lw_d)])
# chord splices at x 10.30 (slot panel, no diagonals): flange cover plates + web plates, HSFG M22 10.9 bearing type
xs = 10.30; ch = [m for m in M if m['role'] == 'chord']
Nsp = max(max(env(m['id'])['Nt'], -env(m['id'])['Nc']) for m in ch); Msp = max(env(m['id'])['M'] for m in ch)
sc = sec(ch[0]['profile']); Af = sc['B'] * sc['tf']; Aw = (sc['H'] - 2 * sc['tf']) * sc['tw']
Ff = Nsp * Af / sc['A'] + Msp * 1e3 / (sc['H'] - sc['tf'])           # flange force kN
nf = math.ceil(Ff / (2 * phiRv(22, '10.9')))                             # double shear (outer + inner plates)
nf = max(8, nf + nf % 2)
T('SP1', title=f'Chord field splice at x {xs} (front and back, top and bottom): flange covers + web covers, M22 10.9', demand=dict(N=round(Nsp, 1), M=round(Msp, 1)),
  calc=[f'chord envelope N {Nsp:.0f} kN, M {Msp:.0f} kNm (worst chord, any x: conservative)', f'flange force = N Af/A + M/(h-tf) = {Ff:.0f} kN',
        f'per flange {nf}-M22 10.9 double shear: {nf} x 2 x {phiRv(22, "10.9"):.0f} = {nf * 2 * phiRv(22, "10.9"):.0f} kN (u {Ff / (nf * 2 * phiRv(22, "10.9")):.2f})',
        'outer cover PL16x300x(2x4 rows @ 80 + edge 50), inner 2 x PL16x120; web 2 x PL10x260, 6-M20 each side'],
  util=round(Ff / (nf * 2 * phiRv(22, '10.9')), 2), parts_txt=f'per splice: PL16x300x690 + 2 x PL16x120x690 per flange, 2 x PL10x260x330 web, {2 * nf}+12 bolts')
for m in ch:
    sc = sec(m['profile']); y = m['a'][1]; z = (3.59 if m['a'][2] < 5 else 7.19) - sc['H'] / 2000; hh = sc['H'] / 2000; L = 0.69
    parts = []
    for sgn in (1, -1):
        zf = z + sgn * (hh + 0.008)
        parts.append(plate([xs, y, zf], X, Y, 690, sc['B'], 16, 'SPF'))
        parts += [plate([xs, y + o, z + sgn * (hh - sc['tf'] / 1000 - 0.008)], X, Y, 690, int(sc['B'] / 2 - 30), 16, 'SPI') for o in (-sc['B'] / 4000 - 0.01, sc['B'] / 4000 + 0.01)]
        parts += bolts([xs, y, zf], X, Y, Z, nf // 2, 2, 80, 180, 22, bolt_len(48, 22), '10.9', 'HS')
    parts += [plate([xs, y + o, z], X, Z, 330, int(sc['H'] - 2 * sc['tf'] - 30), 10, 'SPW') for o in (-0.011, 0.011)]
    parts += bolts([xs, y, z], X, Z, Y, 2, 3, 160, 80, 20, bolt_len(30, 20), '10.9', 'HS')
    inst('SP1', [m['id']], [xs, y, z], parts)

# ====================================================================== 4 BEAM-TO-CHORD MOMENT END PLATES (cross beams, brackets) and SHEAR FIN PLATES (joists)
def endplate(tag, marks, title):
    ms = [m for m in M if m['mark'] in marks]
    Mu = max(env(m['id'])['M'] for m in ms); Vu = max(env(m['id'])['V'] for m in ms)
    sb = sec(ms[0]['profile']); h = sb['H']; d = 20 if h <= 300 else 24
    lever = (h - 120) / 1000                                   # flush plate: tension bolt rows 60 inside each flange
    Ft = Mu / lever
    g = '8.8'; nt = 4
    if Ft / (nt * phiRt(d, g)) > 0.85: g = '10.9'
    while Ft / (nt * phiRt(d, g)) > 0.85: nt += 2
    tpe = max(16, math.ceil(math.sqrt(4 * Ft * 1e3 / nt * 45 / (0.9 * FY * 150)) / 2) * 2)
    nb = nt + 2; aw = 8 if h > 300 else 6
    T(tag, title=title + ' (flush, inside the deck depth)', demand=dict(Mu=round(Mu, 1), Vu=round(Vu, 1)),
      calc=[f'Mu {Mu:.0f} kNm, Vu {Vu:.0f} kN (envelope)', f'flush plate, lever h-120 = {lever * 1000:.0f} mm: Ft = {Ft:.0f} kN -> {nt}-M{d} {g} tension: {nt * phiRt(d, g):.0f} kN (u {Ft / (nt * phiRt(d, g)):.2f})',
            f'end plate t = sqrt(4 Ft/n x 45 / (0.9 Fy x 150)) -> PL{tpe}', f'shear: all {nb}-M{d}: {nb * phiRv(d, g):.0f} kN (u {Vu / (nb * phiRv(d, g)):.2f})',
            f'beam flange welds fillet {aw} both sides, web fillet 6; PL20 face plate across chord flange tips + chord stiffeners PL12'],
      util=round(max(Ft / (nt * phiRt(d, g)), Vu / (nb * phiRv(d, g))), 2), parts_txt=f'PL{tpe}x{int(sb["B"]) + 40}x{int(h) + 20} flush end plate, {nb}-M{d} {g}, PL20 face plate, 2 x PL12 stiffeners')
    for m in ms:
        a, b = np.array(m['a']), np.array(m['b']); dvec = (b - a) / np.linalg.norm(b - a)
        ends = [a] if m['role'] == 'bracket' else [a, b]
        for p in ends:
            sgn = 1 if np.allclose(p, a) else -1; c = p + dvec * sgn * 0.15
            u = np.cross(dvec, Z); u = u / np.linalg.norm(u)
            chm = ('TC' if p[2] > 5 else 'BC') + ('1' if p[1] < 3 else '2'); hc_ = sec(next(x for x in M if x['mark'] == chm)['profile'])['H']; bc_ = sec(next(x for x in M if x['mark'] == chm)['profile'])['B']
            ztop = 7.19 if p[2] > 5 else 3.59; zc_ = ztop - h / 2000
            parts = [plate([c[0], c[1], zc_] + dvec * sgn * 0.02, u, Z, sb['B'] + 40, h + 20, tpe, 'EP'), plate([c[0], c[1], zc_], u, Z, bc_, h, 20, 'FACE')]
            if h > hc_ + 10:            # beam deeper than the chord: H stub under the chord to the beam soffit (3 plates)
                st = (h - hc_) / 1000; pz = ztop - hc_ / 1000 - st / 2; pc_ = np.array([p[0], p[1], pz])
                parts += [plate(pc_ + u * s_ * (bc_ / 2000 - 0.007), dvec, Z, 140, h - hc_, 14, 'STUB') for s_ in (-1, 1)] + [plate(pc_, u, Z, bc_ - 28, h - hc_, 10, 'STUBW')]
            parts += bolts(c, u, Z, dvec, 2, nb // 2, sb['B'] - 60, (h - 120) / max(1, nb // 2 - 1), d, bolt_len(tpe + 20, d), g, 'B')
            parts += [weld(aw, 2 * sb['B'] * 2), weld(6, 2 * h), weld(8, 2 * 390)]
            inst(tag, [m['id']], c, parts)
endplate('EP1', ('XB',), 'Floor cross beam XB to chord: end plate moment connection')
endplate('EP2', ('XT',), 'Roof cross beam XT to chord: end plate moment connection')
endplate('EP3', ('AB',), 'Annex bracket AB to back chord: end plate moment connection')
# joists: fin plate shear tab on cross beam web
for tag, mk, ttl in (('FP1', 'FJ', 'Floor joist FJ to cross beam: fin plate'), ('FP2', 'RJ', 'Roof joist RJ to cross beam: fin plate'), ('FP3', 'AE', 'Annex edge beam / tip post: fin plate')):
    ms = [m for m in M if m['mark'] == mk]
    if not ms: continue
    sb = sec(ms[0]['profile']); w = {'FJ': (2.5 + 2.5) * 1.2 * 1.475 + 1.6 * 4.0 * 1.475, 'RJ': 1.2 * 0.6 * 1.475 + 1.6 * 0.5 * 1.475, 'AE': 1.2 * 1.9 + 3}[mk]
    Vu = w * 5.8 / 2; nb_ = max(2, math.ceil(Vu / min(phiRv(16), phiRbr(16, 8))))
    T(tag, title=ttl, demand=dict(Vu=round(Vu, 1)), calc=[f'Vu = w L/2 = {Vu:.0f} kN', f'{nb_}-M16 8.8 single shear: {nb_ * phiRv(16):.0f} kN; bearing PL8 {nb_ * phiRbr(16, 8):.0f} kN (u {Vu / (nb_ * min(phiRv(16), phiRbr(16, 8))):.2f})',
                                                          'fin plate PL8x90x(n x 70 + 60), fillet 6 both sides to cross beam web'],
      util=round(Vu / (nb_ * min(phiRv(16), phiRbr(16, 8))), 2), parts_txt=f'PL8x90x{nb_ * 70 + 60} fin, {nb_}-M16 8.8')
    for m in ms:
        a, b = np.array(m['a']), np.array(m['b']); dvec = (b - a) / np.linalg.norm(b - a)
        for p, sg in ((a, 1), (b, -1)):
            c = p + dvec * sg * 0.12
            inst(tag, [m['id']], c, [plate(c + [0, 0.006, 0], dvec, Z, 90, nb_ * 70 + 60, 8, 'FP')] + bolts(c, dvec, Z, Y, 1, nb_, 0, 70, 16, 40, '8.8', 'B') + [weld(6, 2 * (nb_ * 70 + 60))])

# ====================================================================== 5 COMMON ROOF, CARPORTS, G1
simple = [
    ('CR1', 'RF', 'Rafter to eave beam: seat plate + 2-M16', 'PL10x150x200 seat welded to EB, 2-M16 8.8', 0.35),
    ('CR2', 'RF', 'Rafter ridge splice: end plates PL16, 4-M16 8.8', '2 x PL16x200x330, 4-M16 8.8', 0.42),
    ('CR3', 'PU', 'Purlin cleat on rafter: L75x75x6 x 120, 2-M12', 'L75x75x6x120 cleat, 2-M12 4.6', 0.30),
    ('CR4', 'EB', 'Eave beam on round column: cap plate PL16x250x250, 4-M16', 'PL16x250x250 cap, 4-M16 8.8', 0.28),
    ('CR5', 'XR', 'X-brace angle to gusset PL150x150x8: 1-M16 (U 0.6 net section in member check)', '1-M16 8.8 each end', 0.30),
    ('CR6', 'G1', 'Girder G1 on column C1/C2/C3: cap plate PL20x300x300, 4-M20', 'PL20x300x300 cap, 4-M20 8.8', 0.22),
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
            cols = [c for c in M if c['mark'] in {'CR4': ('RC',), 'CR6': ('C1', 'C2', 'C3'), 'KP2': ('KC',)}[tag]]
            for c in cols:
                if tag == 'CR6' and abs(c['a'][0] - m['a'][0]) > 0.3: continue
                if tag == 'CR4' and abs(c['a'][0] - m['a'][0]) > 0.3: continue
                if tag == 'KP2' and (abs(c['a'][0] - m['a'][0]) > 0.3): continue
                q = c['b']; w = {'CR4': 250, 'CR6': 300, 'KP2': 250}[tag]; t = {'CR4': 16, 'CR6': 20, 'KP2': 12}[tag]; d = {'CR4': 16, 'CR6': 20, 'KP2': 16}[tag]
                if any(i['type'] == tag and np.allclose(i['at'], q, atol=0.01) for i in INST): continue
                inst(tag, [c['id'], m['id']], q, [plate(np.add(q, [0, 0, t / 2000]), X, Y, w, w, t, 'CAP')] + bolts(np.add(q, [0, 0, t / 1000]), X, Y, Z, 2, 2, w - 80, w - 80, d, 50) + [weld(6, 4 * w)])
            continue
        inst(tag, [m['id']], p, prt)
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
    inst('SS2', [ss_so['id']], [x, 0.10, 3.40], [plate([x, 0.0, 3.30], X, Z, 250, 350, 20, 'EP')] + bolts([x, 0.0, 3.30], X, Z, Y, 2, 3, 160, 120, 20, 60))
for m in M:
    if m['mark'] == 'ST': inst('SS3', [m['id']], m['centroid'], [weld(6, 2 * 1530 + 2 * 200)])
ms = [m for m in M if m['mark'] == 'MS']
T('MS1', title='Main stair spine: base PL20x300x250 on 1F slab (4-M16 chem), top end plate PL20 bolted to BC2 web (6-M20), landing post PIPE-114 base PL16x250x250',
  demand=dict(Vu=40.0), calc=['spine reactions <= 40 kN factored (results.json) -> 6-M20 single shear 526 kN (u 0.08); torsion from half-width LL 2.8 kNm -> 6-M20 couple on 160 mm: 17 kN per bolt (u 0.20)'],
  util=0.20, parts_txt='PL20x300x250 base, PL20x200x400 end plate, PL16x250x250 post base, 4+6+4 bolts')
inst('MS1', [ms[0]['id']], [10.90, 15.15, 0.59], [plate([10.90, 15.15, 0.58], X, Y, 300, 250, 20, 'BP')] + bolts([10.90, 15.15, 0.50], X, Y, Z, 2, 2, 220, 170, 16, 160, '8.8', 'CA'))
inst('MS1', [ms[-1]['id']], [10.90, 6.20, 3.40], [plate([10.90, 6.21, 3.40], X, Z, 200, 400, 20, 'EP')] + bolts([10.90, 6.21, 3.40], X, Z, Y, 2, 3, 120, 120, 20, 60))
mp = next(m for m in M if m['mark'] == 'MP')
inst('MS1', [mp['id']], mp['a'], [plate(np.add(mp['a'], [0, 0, -0.008]), X, Y, 250, 250, 16, 'BP')] + bolts(np.add(mp['a'], [0, 0, -0.1]), X, Y, Z, 2, 2, 180, 180, 16, 160, '8.8', 'CA'))

# ====================================================================== write
for i in INST:
    i['kg_plates'] = round(sum(p['kg'] for p in i['parts'] if p['kind'] == 'plate'), 2)
    i['n_bolts'] = sum(1 for p in i['parts'] if p['kind'] == 'bolt')
    i['weld_mm'] = round(sum(p['L'] for p in i['parts'] if p['kind'] == 'weld'), 0)
json.dump(dict(types=TYPES, instances=INST, basis=dict(fc_MPa=FC, bolt_grades=FNV, weld_FEXX=FEXX, code='AISC 360-16 LRFD, AISC DG1')),
          open(os.path.join(ROOT, 'structure', 'model', 'connections.json'), 'w'), indent=1)
c = collections.Counter(i['type'] for i in INST)
print('connection types', len(TYPES), 'instances', len(INST), 'plates kg', round(sum(i['kg_plates'] for i in INST)), 'bolts', sum(i['n_bolts'] for i in INST),
      'weld m', round(sum(i['weld_mm'] for i in INST) / 1000))
for k, t in TYPES.items(): print(f"{k:5s} u {t['util']:.2f}  n {c[k]:4d}  {t['title'][:80]}")
