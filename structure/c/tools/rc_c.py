"""Option C RC foundations (strength design ACI 318-19 / EIT practice). Reads structure/c/model/members.json + calc/results.json.
Every steel support gets a pile cap on precast driven piles; the bar's front supports are RC blade piers; the back line and the
pier lines are tied by ground beams. Writes:
  structure/c/model/rc.json             foundations, bars (BBS), quantities, web boxes
  structure/c/out/S2000_HQ_C_RC.xlsx     BBS, concrete, formwork, piles
  structure/c/out/S2000_HQ_C_RC.dxf      pile + footing plan (layers per element)
  structure/c/drawings/RC-0x.pdf/.png    A3 drawings
All soil / pile values are [ASSUMED] until a soil report and a pile load test exist (structure/c/ASSUMPTIONS.md).
Run: python3 structure/c/tools/rc_c.py (after S2K_OPT=C analysis.py)"""
import os, sys, json, math, collections
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c'); sys.path.insert(0, os.path.join(ROOT, 'structure', 'tools'))
from sections import sec
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); M = D['members']
RS = json.load(open(os.path.join(SD, 'calc', 'results.json')))
# ------------------------------------------------------------------ basis [ASSUMED]
FC = 23.5            # MPa = 240 ksc cylinder
FY, FYT = 392.0, 235.0   # SD40 main bars, SR24 ties / stirrups
PILE = dict(type='precast prestressed I-0.26x0.26 (driven)', size=0.26, L=16.0, Pa=245.0, Pt=50.0, spacing=0.80, edge=0.30)
COVER = dict(cap=0.075, pier=0.050, ped=0.050, gb=0.050)
CAP_TOP = -0.30      # top of all pile caps (site grade 0.00, 1F +0.59 on fill)
GAMMA = 24.0         # kN/m3
BARS = {6: 0.222, 9: 0.499, 12: 0.888, 16: 1.578, 20: 2.466, 25: 3.853}
def bar_name(d): return ('RB' if d in (6, 9) else 'DB') + str(d)
def As_bar(d): return math.pi * d * d / 4

# ------------------------------------------------------------------ supports and their loads
reac = RS['reactions']
def serv(name):
    r = reac[name]; s1 = [abs(v[2]) for c, v in r.items() if c.startswith('S1')]
    w = [v for c, v in r.items() if c.startswith('S3')]
    P = max(s1); Pw = max(abs(r['S1 D+L (all)'][2]) + 0.75 * v[2] for v in w) if w else P
    H = [(r[c][0], r[c][1]) for c in r if c.startswith('S')]
    Pu = max(abs(v[2]) for c, v in r.items() if c.startswith('U'))
    Hu = max(math.hypot(v[0], v[1]) for c, v in r.items() if c.startswith('U'))
    Hx = max(abs(r[c][0]) for c in r if c.startswith('S3')) if w else 0; Hy = max(abs(r[c][1]) for c in r if c.startswith('S3')) if w else 0
    return dict(P=P, Pw=Pw, Pu=Pu, Hu=Hu, Hx=Hx, Hy=Hy)
SUP = []
P12 = [round(-1.75 + k * 30.80 / 12, 3) for k in range(13)]
for p, nm in zip(D['supports']['piers'], ('pier 3/A', 'pier 11/A')):
    SUP.append(dict(kind='pier', name=nm.replace('pier ', 'P'), x=p[0], y=0.15, base=3.19, **serv(nm)))
for m in M:
    if m['mark'] in ('C1', 'C4'):
        SUP.append(dict(kind='col', name=f"{m['mark']} {m['grid']}", mark=m['mark'], x=m['a'][0], y=m['a'][1], base=m['a'][2], prof=m['profile'], **serv(f"{m['mark']} {m['grid']}")))
cb = RS['extra']['carport']['base']
for m in M:
    if m['mark'] == 'KC':
        Fz = max(abs(v[2]) for v in cb.values()); My = max(abs(v[4]) for v in cb.values()); Fx = max(abs(v[0]) for v in cb.values())
        trib = 5.80 if 10 < m['a'][1] < 20 or 20 < m['a'][1] else 3.0
        if abs(m['a'][1] - 7.55) < 0.01: trib = 2.43
        if abs(m['a'][1] - 6.0) < 0.01: trib = 3.0
        if m['a'][1] > 23: trib = 3.0
        k = trib / 5.80
        SUP.append(dict(kind='kc', name=f"KC {m['grid']}", mark='KC', x=m['a'][0], y=m['a'][1], base=m['a'][2], prof=m['profile'],
                        P=Fz * k / 1.45, Pw=Fz * k / 1.45, Pu=Fz * k, Hu=Fx * k, Hx=Fx * k / 1.45, Hy=0, Mu=My * k, Ms=My * k / 1.45))
mres = RS['members']
for m in M:
    if m['mark'] in ('C2', 'C3', 'EC', 'SC'):
        r = mres.get(str(m['id'])) or {}
        Nu = abs(r.get('N', 0)) or (RS['extra'].get('spiral_C', {}).get('column_Nu_kN', 30) if m['mark'] == 'SC' else 50)
        Mu = RS['extra']['spiral_C']['column_Mu_kNm'] if m['mark'] == 'SC' else 0
        SUP.append(dict(kind='col', name=f"{m['mark']} {m['grid']}", mark=m['mark'], x=m['a'][0], y=m['a'][1], base=m['a'][2], prof=m['profile'],
                        P=Nu / 1.45, Pw=Nu / 1.45, Pu=Nu, Hu=0.05 * Nu, Hx=0.0, Hy=0.0, Mu=Mu, Ms=Mu / 1.45))
for m in M:
    if m['mark'] == 'MP':
        Pu = RS['extra']['stair_C']['post_Pu_kN']
        SUP.append(dict(kind='pad', name=f"MP {m['a'][0]:.2f}/{m['a'][1]:.2f}", mark='MP', x=m['a'][0], y=m['a'][1], base=m['a'][2], prof=m['profile'], P=Pu / 1.45, Pw=Pu / 1.45, Pu=Pu, Hu=0, Hx=0, Hy=0))
so = [m for m in M if m['mark'] == 'SO']
if so:
    Pu = RS['extra']['spiral_C']['stringer_Mu_kNm'] * 8 / 8.17 / 1.3 / 2 * 1.0
    SUP.append(dict(kind='pad', name='SO foot', mark='SO', x=so[0]['a'][0], y=so[0]['a'][1], base=0.0, prof='PL', P=Pu / 1.45, Pw=Pu / 1.45, Pu=Pu, Hu=0, Hx=0, Hy=0))

# ------------------------------------------------------------------ RC section helpers
def flex_As(Mu, b, d):
    """singly reinforced rectangular section: As for Mu (kNm), b, d (m). phi 0.9."""
    Rn = Mu * 1e-3 / (0.9 * b * d * d)                 # MPa
    rho = 0.85 * FC / FY * (1 - math.sqrt(max(0, 1 - 2 * Rn / (0.85 * FC))))
    return rho * b * d * 1e6, Rn
def pick_bars(As_req, width, dset=(12, 16, 20, 25), smax=0.25, smin=0.10):
    for d in dset:
        n = max(2, math.ceil(As_req / As_bar(d)))
        s = (width - 2 * 0.075) / max(n - 1, 1)
        if s > smax: n = math.ceil((width - 0.15) / smax) + 1; s = (width - 0.15) / (n - 1)
        if s >= smin: return d, n, s
    return dset[-1], n, s
def phiVc(b, d): return 0.75 * 0.17 * math.sqrt(FC) * b * d * 1e3          # kN one-way
def phiVc2(b0, d, beta=1.0, alpha_s=40):
    return 0.75 * min(0.33, 0.17 * (1 + 2 / beta), 0.083 * (alpha_s * d / b0 + 2)) * math.sqrt(FC) * b0 * d * 1e3

# ------------------------------------------------------------------ footing design
def ped_size(s):
    if s['kind'] == 'pier': return (0.30, 2.11)
    if s['kind'] == 'pad': return (0.30, 0.30)
    if s.get('prof') in ('PL',): return (0.30, 0.30)
    sc = sec(s['prof']); w = max(sc['H'], sc['B']) / 1000 + 0.15 + 0.15
    w = math.ceil(max(w, 0.40) * 20) / 20
    return (w, w)
LAYOUTS = [(1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (2, 3), (3, 3), (4, 2), (2, 4), (4, 3), (3, 4)]
def pile_xy(nx, ny, sx, sy):
    xs = [(i - (nx - 1) / 2) * sx for i in range(nx)]; ys = [(j - (ny - 1) / 2) * sy for j in range(ny)]
    return [(a, b) for a in xs for b in ys]
CAPS = []; PILES = []; PADS = []
def layout_for(s, px, py, Wp, e_y, h_force=None):
    sp, ed = PILE['spacing'], PILE['edge']
    # no single-pile caps; a pile pair is set across the direction the ground beams do not restrain:
    # back line columns (tied along x) -> pair along y; carport fixed bases (moment about y) -> pair along x
    order = {'pier': [(2, 2), (3, 2), (2, 3), (3, 3), (4, 3), (3, 4)], 'kc': [(2, 1), (2, 2), (3, 2), (3, 3)]}.get(s['kind'], [(1, 2), (2, 2), (2, 3), (3, 2), (3, 3), (4, 3), (3, 4)])
    for nx, ny in order:
        sx = sp; sy = sp
        if s['kind'] == 'pier': sy = max(sp, (2.11 + 0.30 - 2 * ed) / (ny - 1))
        Lx = max((nx - 1) * sx + 2 * ed, px + 0.30, s.get('minLx', 0)); Ly = max((ny - 1) * sy + 2 * ed, py + 0.30, s.get('minLy', 0))
        h = h_force or (0.50 if nx * ny <= 2 else (0.60 if nx * ny <= 4 else 0.80))
        Wc = Lx * Ly * h * GAMMA; pts = pile_xy(nx, ny, sx, sy); n = len(pts)
        Sx2 = sum(a * a for a, b in pts); Sy2 = sum(b * b for a, b in pts)
        zlev = s['base'] - (CAP_TOP - h)
        worst = 0; worst_min = 1e9
        for P, H_x, H_y, allow in ((s['P'], 0, 0, 1.0), (s['Pw'], s['Hx'], s['Hy'], 1.33)):
            V = P + Wp + Wc; Mx = P * e_y + H_y * zlev; My = H_x * zlev + s.get('Ms', 0)
            for a, b in pts:
                ta = My * a / Sx2 if Sx2 > 0 else (0 if abs(My) < 1e-6 else 1e9)
                tb = Mx * b / Sy2 if Sy2 > 0 else (0 if abs(Mx) < 1e-6 else 1e9)
                worst = max(worst, (V / n + abs(ta) + abs(tb)) / allow); worst_min = min(worst_min, V / n - abs(ta) - abs(tb))
        if worst <= PILE['Pa'] and worst_min >= -PILE['Pt']:
            return dict(nx=nx, ny=ny, sx=sx, sy=sy, Lx=Lx, Ly=Ly, h=h, pts=pts, worst=worst, worst_min=worst_min)
    raise SystemExit(f'no pile layout for {s["name"]}')
def design_cap(s, idx):
    px, py = ped_size(s)
    if s['kind'] == 'pier':      # pier centroid y 1.055, truss reaction at y 0.15 -> eccentricity e
        cx, cy = s['x'], 1.055; e_y = 0.15 - 1.055; hp = s['base'] - CAP_TOP; Wp = 0.30 * 2.11 * hp * GAMMA
    else: cx, cy = s['x'], s['y']; e_y = 0.0; hp = max(s['base'] - 0.03 - CAP_TOP, 0.0); Wp = px * py * hp * GAMMA
    L = layout_for(s, px, py, Wp, e_y); h = L['h']
    for _ in range(8):
        L = layout_for(s, px, py, Wp, e_y, h_force=h) if h != L['h'] else L
        nx, ny, sx, sy, Lx, Ly, pts, worst, worst_min = L['nx'], L['ny'], L['sx'], L['sy'], L['Lx'], L['Ly'], L['pts'], L['worst'], L['worst_min']
        n = len(pts); gam = s['Pu'] / max(s['P'], 1e-6); d = h - COVER['cap'] - 0.02; qmax = worst * gam
        bars = []; checks = []
        for axis, (nn, ss, Lcap, pw, Lw) in (('x', (nx, sx, Lx, px, Ly)), ('y', (ny, sy, Ly, py, Lx))):
            offs = [(i - (nn - 1) / 2) * ss for i in range(nn)]; npl = len(pts) // nn
            Mu = sum(qmax * npl * (o - pw / 2) for o in offs if o - pw / 2 > 0)
            Vu = sum(qmax * npl for o in offs if o > pw / 2 + d - 0.13)        # piles whose centre is past d from the face
            As_req = flex_As(Mu, Lw, d)[0] if Mu > 0 else 0.0
            As_min = 0.0018 * Lw * h * 1e6; As = max(As_req, As_min)
            db, nb, sb = pick_bars(As, Lw, dset=(16, 20, 25), smax=0.20)
            Lb = Lcap - 2 * COVER['cap']; leg = h - 2 * COVER['cap']
            bars.append(dict(mark=f'B{axis}', pos=f'bottom {nb}-{bar_name(db)} (along {axis})', dir=axis, d=db, n=nb, s=round(sb, 3), shape='21', A=round(leg, 3), B=round(Lb, 3), C=round(leg, 3), L=round(Lb + 2 * leg, 3)))
            if h >= 0.6:
                dt, nt, st = pick_bars(0.0009 * Lw * h * 1e6, Lw, dset=(12,), smax=0.25)
                bars.append(dict(mark=f'T{axis}', pos=f'top {nt}-DB12 (along {axis})', dir=axis, d=dt, n=nt, s=round(st, 3), shape='00', A=round(Lb, 3), L=round(Lb, 3)))
            Vc = phiVc(Lw, d)
            checks.append(dict(axis=axis, Mu=round(Mu, 1), As_req=round(As_req), As_min=round(As_min), As_prov=round(nb * As_bar(db)), u_flex=round(As_req / (nb * As_bar(db)), 2),
                               Vu=round(Vu, 1), phiVc=round(Vc, 1), u_shear=round(Vu / Vc, 2)))
        if n > 1:
            b0 = 2 * (px + d) + 2 * (py + d)
            Vp = min(sum(qmax for a, b in pts if abs(a) > (px + d) / 2 - 0.13 or abs(b) > (py + d) / 2 - 0.13), s['Pu'])
            pc = phiVc2(b0, d, beta=max(px, py) / min(px, py)); checks.append(dict(axis='punching', Vu=round(Vp, 1), phiVc=round(pc, 1), u_shear=round(Vp / pc, 2), b0=round(b0, 2)))
            b1 = 2 * (PILE['edge'] + 0.13 + d / 2); pc1 = phiVc2(b1, d, alpha_s=20)
            checks.append(dict(axis='corner pile', Vu=round(qmax, 1), phiVc=round(pc1, 1), u_shear=round(qmax / pc1, 2)))
        if all(c['u_shear'] <= 1.0 for c in checks): break
        h = round(h + 0.10, 2)
    mk = 'F' + str(idx)
    cap = dict(mark=mk, sup=s['name'], kind=s['kind'], x=round(cx, 3), y=round(cy, 3), top=CAP_TOP, ped=(px, py), hp=round(hp, 3), layout=f'{nx}x{ny}', n=n, Lx=round(Lx, 2), Ly=round(Ly, 2), h=h,
               d=round(d, 3), q_service_max=round(worst, 1), q_service_min=round(worst_min, 1), util_pile=round(worst / PILE['Pa'], 2), gamma=round(gam, 2), checks=checks, bars=bars,
               loads={k: round(float(v), 1) for k, v in s.items() if k in ('P', 'Pw', 'Pu', 'Hu', 'Hx', 'Hy', 'Mu', 'Ms')}, piles=[])
    for a, b in pts:
        pid = f'{mk}-{len(cap["piles"]) + 1}'; cap['piles'].append(pid)
        PILES.append(dict(id=pid, cap=mk, x=round(cx + a, 3), y=round(cy + b, 3), cutoff=round(CAP_TOP - h + 0.05, 3), L=PILE['L']))
    return cap
# a stair post whose own pad would overlap a cap is moved onto that cap: widen the cap to take the post base (0.25 clear)
for s in SUP:
    if s['kind'] == 'pad': continue
    for q in SUP:
        if q['kind'] != 'pad': continue
        dx, dy = abs(q['x'] - s['x']), abs(q['y'] - s['y'])
        if dx < 1.2 and dy < 1.2:
            s['minLx'] = max(s.get('minLx', 0), math.ceil(2 * (dx + 0.25) * 20) / 20)
            s['minLy'] = max(s.get('minLy', 0), math.ceil(2 * (dy + 0.25) * 20) / 20)
for s in SUP:
    if s['kind'] == 'pad': continue
    CAPS.append(design_cap(s, len(CAPS) + 1))
# pads under stair posts / spiral stringer foot (no piles, on compacted fill under the 1F slab) [ASSUMED qa 50 kPa]
QA = 50.0
ONCAP = []
for s in SUP:
    if s['kind'] != 'pad': continue
    c = next((c for c in CAPS if abs(s['x'] - c['x']) < c['Lx'] / 2 - 0.15 and abs(s['y'] - c['y']) < c['Ly'] / 2 - 0.15), None)
    if c: ONCAP.append(dict(sup=s['name'], cap=c['mark'], note=f"post base on pile cap {c['mark']} (4-M12 chemical anchors), no own footing")); c.setdefault('extra_posts', []).append(s['name']); continue
    A = (s['P'] + 3.0) / QA; B = max(0.60, math.ceil(math.sqrt(A) * 20) / 20); h = 0.25
    db, nb, sb = pick_bars(0.0018 * B * h * 1e6, B, dset=(12,), smax=0.20)
    PADS.append(dict(mark=f'FP{len(PADS) + 1}', sup=s['name'], x=round(s['x'], 3), y=round(s['y'], 3), B=B, h=h, top=round(min(s['base'], 0.59) - 0.10 - 0.0, 3) if s['mark'] == 'MP' else -0.10,
                     q=round((s['P'] + B * B * h * GAMMA) / (B * B), 1), bars=[dict(mark='Bxy', pos='bottom', dir='x+y', d=db, n=2 * nb, s=round(sb, 3), shape='00', A=round(B - 0.15, 3), L=round(B - 0.15, 3))]))

# ------------------------------------------------------------------ group identical caps into types (same layout, size, h, bars)
def sig(c): return (c['layout'], c['Lx'], c['Ly'], c['h'], tuple((b['mark'], b['d'], b['n']) for b in c['bars']), c['ped'])
types_ = collections.OrderedDict()
for c in CAPS:
    types_.setdefault(sig(c), []).append(c)
for k, (sg, cs) in enumerate(sorted(types_.items(), key=lambda t: (-t[1][0]['n'], -t[1][0]['Lx'] * t[1][0]['Ly']))):
    for c in cs: c['type'] = f'PC{k + 1}'
# ------------------------------------------------------------------ RC piers (blade 300 x 2110), pedestals, ground beams
def pm_check(b, h, Pu, Mu, bars):
    """rectangular section, bars: list of (y from the compression face m, As mm2). Returns u = demand / capacity along the ray e = Mu/Pu (fiber method)."""
    ecu = 0.003; beta1 = 0.85; Es = 200000
    caps = []
    for c in np.linspace(0.05 * h, 3 * h, 300):
        a = min(beta1 * c, h); Cc = 0.85 * FC * a * b * 1e3
        F = Cc; Mo = Cc * (h / 2 - a / 2)
        et_max = 0
        for y, As in bars:
            es = ecu * (c - y) / c; fs = max(-FY, min(FY, es * Es)); F += fs * As * 1e-3; Mo += fs * As * 1e-3 * (h / 2 - y)
            et_max = max(et_max, -es)
        phi = 0.65 if et_max <= FY / Es else (0.9 if et_max >= 0.005 else 0.65 + 0.25 * (et_max - FY / Es) / (0.005 - FY / Es))
        caps.append((phi * F, phi * Mo))
    Pmax = 0.8 * 0.65 * (0.85 * FC * (b * h * 1e6 - sum(a for _, a in bars)) + FY * sum(a for _, a in bars)) * 1e-3
    # ray intersection
    ang = math.atan2(Mu, Pu); best = None
    for (P1, M1), (P2, M2) in zip(caps[:-1], caps[1:]):
        P1 = min(P1, Pmax); P2 = min(P2, Pmax)
        a1, a2 = math.atan2(M1, P1), math.atan2(M2, P2)
        if (a1 - ang) * (a2 - ang) <= 0:
            t = 0 if a2 == a1 else (ang - a1) / (a2 - a1); Pc, Mc = P1 + t * (P2 - P1), M1 + t * (M2 - M1)
            best = math.hypot(Pc, Mc); break
    if best is None: best = math.hypot(min(caps[-1][0], Pmax), caps[-1][1])
    return math.hypot(Pu, Mu) / best
PIERS = []
for c in CAPS:
    if c['kind'] != 'pier': continue
    s = next(t for t in SUP if t['name'] == c['sup']); Hh = 3.19 - CAP_TOP
    Pu = s['Pu'] + 1.2 * 0.30 * 2.11 * Hh * GAMMA
    Mu_in = s['Pu'] * 0.905 + s['Hu'] * Hh                      # in plane (y): eccentric bearing + horizontal at the top
    Mu_out = s['Hu'] * Hh                                       # out of plane (x), conservative: all of Hu
    cov = COVER['pier']; nv = int(round((2.11 - 2 * cov) / 0.20)) + 1
    bars_in = [(cov + 0.02, 4 * As_bar(20))] + [(y, 2 * As_bar(16)) for y in np.linspace(cov + 0.2, 2.11 - cov - 0.2, nv - 2)] + [(2.11 - cov - 0.02, 4 * As_bar(20))]
    u_in = pm_check(0.30, 2.11, Pu, Mu_in, bars_in)
    As_face = 2 * 4 * As_bar(20) / 2 + (nv - 2) * As_bar(16)
    u_out = pm_check(2.11, 0.30, Pu, Mu_out, [(cov + 0.008, As_face), (0.30 - cov - 0.008, As_face)])
    Vc = phiVc(0.30, 0.8 * 2.11); u_v = s['Hu'] / Vc
    hb = Hh + 0.30 - 0.05                                       # bars from the cap bottom mat (hook 0.30) to the pier top
    PIERS.append(dict(mark='RP' + c['sup'][1:], cap=c['mark'], x=c['x'], y0=0.0, y1=2.11, t=0.30, z0=CAP_TOP, z1=3.19, Pu=round(Pu, 1), Mu_in=round(Mu_in, 1), Mu_out=round(Mu_out, 1),
                      u_PM_in=round(u_in, 2), u_PM_out=round(u_out, 2), u_shear=round(u_v, 2),
                      bars=[dict(mark='V1', pos='end zones 2 x 4-DB20', d=20, n=8, shape='11', A=round(hb, 3), B=0.30, L=round(hb + 0.30, 3)),
                            dict(mark='V2', pos='faces DB16@0.20 EF', d=16, n=2 * (nv - 2), s=0.20, shape='11', A=round(hb, 3), B=0.30, L=round(hb + 0.30, 3)),
                            dict(mark='H1', pos='horizontal closed links RB9@0.20', d=9, n=int(Hh / 0.20) + 1, s=0.20, shape='51', A=round(2.11 - 2 * cov, 3), B=round(0.30 - 2 * cov, 3), L=round(2 * (2.11 + 0.30 - 4 * cov) + 0.20, 3)),
                            dict(mark='H2', pos='end zone ties RB9@0.15', d=9, n=2 * (int(Hh / 0.15) + 1), s=0.15, shape='51', A=0.25, B=round(0.30 - 2 * cov, 3), L=round(2 * (0.25 + 0.30 - 2 * cov) + 0.20, 3))]))
PEDS = []
for c in CAPS:
    if c['kind'] == 'pier' or c['hp'] <= 0.05: continue
    s = next(t for t in SUP if t['name'] == c['sup']); w = c['ped'][0]
    nbar = 8 if w >= 0.5 else 4; db = 16
    As = nbar * As_bar(db); Pn = 0.8 * 0.65 * (0.85 * FC * (w * w * 1e6 - As) + FY * As) * 1e-3
    Mu = s.get('Mu', 0) + s['Hu'] * c['hp']
    side = [(COVER['ped'] + 0.02, (3 if nbar == 8 else 2) * As_bar(db)), (w - COVER['ped'] - 0.02, (3 if nbar == 8 else 2) * As_bar(db))]
    u = pm_check(w, w, s['Pu'], Mu, side) if Mu > 0 else s['Pu'] / Pn
    if u > 0.9 and nbar == 8:
        db = 20; As = nbar * As_bar(db); side = [(COVER['ped'] + 0.02, 3 * As_bar(db)), (w - COVER['ped'] - 0.02, 3 * As_bar(db))]; u = pm_check(w, w, s['Pu'], Mu, side) if Mu > 0 else u
    hb = c['hp'] + c['h'] - COVER['cap'] - 0.03
    PEDS.append(dict(mark='PD' + c['mark'][1:], cap=c['mark'], x=c['x'], y=c['y'], w=w, z0=CAP_TOP, z1=round(CAP_TOP + c['hp'], 3), Pu=round(s['Pu'], 1), Mu=round(Mu, 1), u=round(u, 2),
                     bars=[dict(mark='V', pos=f'{nbar}-DB{db}', d=db, n=nbar, shape='11', A=round(hb, 3), B=0.30, L=round(hb + 0.30, 3)),
                           dict(mark='T', pos='ties RB9@0.15', d=9, n=int(c['hp'] / 0.15) + 2, s=0.15, shape='51', A=round(w - 2 * COVER['ped'], 3), B=round(w - 2 * COVER['ped'], 3), L=round(4 * (w - 2 * COVER['ped']) + 0.20, 3))]))
# ground beams: back line (y 6.05) between consecutive caps, pier lines (x 3.383 / 23.917) pier cap -> C4 cap
GB = []
def gb(a, b, w_line, name):
    ca, cb_ = a, b
    if abs(ca['y'] - cb_['y']) < 0.01: L_c = abs(cb_['x'] - ca['x']); Lclr = L_c - ca['Lx'] / 2 - cb_['Lx'] / 2
    else: L_c = abs(cb_['y'] - ca['y']); Lclr = L_c - ca['Ly'] / 2 - cb_['Ly'] / 2
    if Lclr <= 0.05: return
    bw, hh = 0.30, 0.60; d = hh - COVER['gb'] - 0.009 - 0.008
    wD = bw * hh * GAMMA + w_line; wu = 1.4 * wD + 0.2 * 0.0
    T_tie = 0.10 * max(ca['loads']['Pu'], cb_['loads']['Pu'])
    Mu = wu * Lclr ** 2 / 10 + 0.0; Mu_end = wu * Lclr ** 2 / 10
    As_req, _ = flex_As(Mu, bw, d); As_min = max(1.4 / FY, 0.25 * math.sqrt(FC) / FY) * bw * d * 1e6
    As_t = T_tie * 1e3 / (0.9 * FY) / 2
    db, n_, _ = pick_bars(1.08 * (max(As_req, As_min) + As_t), bw, dset=(16, 20), smax=0.25, smin=0.04)
    n_ = max(n_, 2)
    Vu = wu * Lclr / 2; Vc = phiVc(bw, d)
    L_bar = L_c + 2 * 0.0                                       # bars run into the caps (ld) : c/c length
    nst = int(Lclr / 0.15) + 1
    GB.append(dict(mark=f'GB{len(GB) + 1}', name=name, a=[ca['x'], ca['y']], b=[cb_['x'], cb_['y']], bw=bw, h=hh, top=CAP_TOP, L_cc=round(L_c, 3), L_clear=round(Lclr, 3),
                   w_line=w_line, Mu=round(Mu, 1), As_req=round(max(As_req, As_min) + As_t), u_flex=round((max(As_req, As_min) + As_t) / (n_ * As_bar(db)), 2), Vu=round(Vu, 1), phiVc=round(Vc, 1), u_shear=round(Vu / Vc, 2),
                   bars=[dict(mark='B', pos=f'bottom {n_}-DB{db}', d=db, n=n_, shape='11', A=round(L_c, 3), B=0.30, L=round(L_c + 0.30, 3)),
                         dict(mark='T', pos=f'top {n_}-DB{db}', d=db, n=n_, shape='11', A=round(L_c, 3), B=0.30, L=round(L_c + 0.30, 3)),
                         dict(mark='S', pos='stirrups RB9@0.15', d=9, n=nst, s=0.15, shape='51', A=round(bw - 2 * COVER['gb'], 3), B=round(hh - 2 * COVER['gb'], 3), L=round(2 * (bw + hh - 4 * COVER['gb']) + 0.20, 3))]))
back = sorted([c for c in CAPS if c['kind'] == 'col' and abs(c['y'] - 6.05) < 0.01], key=lambda c: c['x'])
for a, b in zip(back[:-1], back[1:]): gb(a, b, 0.10 * 3.0 * 20.0, f"back line {a['sup']} - {b['sup']}")      # 1F back wall 100 block x 3.0 m [ASSUMED]
for c in CAPS:
    if c['kind'] == 'pier':
        c4 = next(b for b in back if abs(b['x'] - c['x']) < 0.01); gb(c, c4, 0.0, f"pier line {c['sup']} - {c4['sup']}")

# ------------------------------------------------------------------ BBS, quantities, boxes
BBS = []
def add_bars(elem, el_mark, count, bars):
    for b in bars:
        n = b['n'] * count; L = b['L']; kg = n * L * BARS[b['d']]
        BBS.append(dict(element=elem, member=el_mark, bar=f"{el_mark}-{b['mark']}", shape=b['shape'], size=bar_name(b['d']), d=b['d'], A=b.get('A'), B=b.get('B'), C=b.get('C'),
                        L=round(L, 3), n_per=b['n'], count=count, n=n, s=b.get('s'), pos=b['pos'], kg=round(kg, 1)))
ctype = collections.OrderedDict()
for c in CAPS: ctype.setdefault(c['type'], []).append(c)
for t, cs in ctype.items(): add_bars('pile cap', t, len(cs), cs[0]['bars'])
for p in PIERS: add_bars('pier', p['mark'], 1, p['bars'])
pt_ = collections.OrderedDict()
for p in PEDS: pt_.setdefault((p['w'], p['bars'][0]['pos'], round(p['z1'] - p['z0'], 2)), []).append(p)
for k, (key, ps) in enumerate(pt_.items()):
    for p in ps: p['type'] = f'PD{k + 1}'
    add_bars('pedestal', f'PD{k + 1}', len(ps), ps[0]['bars'])
for g in GB: add_bars('ground beam', g['mark'], 1, g['bars'])
for p in PADS: add_bars('pad footing', p['mark'], 1, p['bars'])
Q = collections.defaultdict(lambda: dict(conc=0.0, form=0.0, lean=0.0, n=0))
for c in CAPS: q = Q['pile caps']; q['conc'] += c['Lx'] * c['Ly'] * c['h']; q['form'] += 2 * (c['Lx'] + c['Ly']) * c['h']; q['lean'] += (c['Lx'] + 0.1) * (c['Ly'] + 0.1) * 0.05; q['n'] += 1
for p in PIERS: q = Q['RC piers']; h_ = p['z1'] - p['z0']; q['conc'] += 0.30 * 2.11 * h_; q['form'] += 2 * (2.11 + 0.30) * h_; q['n'] += 1
for p in PEDS: q = Q['pedestals']; h_ = p['z1'] - p['z0']; q['conc'] += p['w'] ** 2 * h_; q['form'] += 4 * p['w'] * h_; q['n'] += 1
for g in GB: q = Q['ground beams']; q['conc'] += g['bw'] * g['h'] * g['L_clear']; q['form'] += 2 * g['h'] * g['L_clear']; q['lean'] += (g['bw'] + 0.1) * g['L_clear'] * 0.05; q['n'] += 1
for p in PADS: q = Q['pad footings']; q['conc'] += p['B'] ** 2 * p['h']; q['form'] += 4 * p['B'] * p['h']; q['lean'] += (p['B'] + 0.1) ** 2 * 0.05; q['n'] += 1
QS = {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in Q.items()}
steel_by = collections.defaultdict(float)
for r in BBS: steel_by[r['size']] += r['kg']
BOX = []
X3, Y3 = [1, 0, 0], [0, 1, 0]
for c in CAPS: BOX.append(dict(c=[c['x'], c['y'], c['top'] - c['h'] / 2], u=X3, v=Y3, s=[round(c['Lx'] * 1000), round(c['Ly'] * 1000), round(c['h'] * 1000)], k=c['mark'], t=c['type'],
                               title=f"{c['mark']} pile cap {c['type']} {c['Lx']}x{c['Ly']}x{c['h']} m, {c['n']} piles ({c['sup']}), max pile {c['q_service_max']} kN / {PILE['Pa']:.0f}", util=c['util_pile']))
for p in PILES: BOX.append(dict(c=[p['x'], p['y'], p['cutoff'] - 3.0 / 2], u=X3, v=Y3, s=[260, 260, 3000], k=p['id'], t='PILE', title=f"pile {p['id']} I-0.26 L {p['L']} m (top 3 m drawn), cut-off {p['cutoff']}", util=None))
for p in PIERS: BOX.append(dict(c=[p['x'], 1.055, (p['z0'] + p['z1']) / 2], u=X3, v=Y3, s=[300, 2110, round((p['z1'] - p['z0']) * 1000)], k=p['mark'], t='PIER',
                                title=f"{p['mark']} RC blade pier 300x2110, Pu {p['Pu']} kN, P-M u {max(p['u_PM_in'], p['u_PM_out'])}", util=max(p['u_PM_in'], p['u_PM_out'])))
for p in PEDS: BOX.append(dict(c=[p['x'], p['y'], (p['z0'] + p['z1']) / 2], u=X3, v=Y3, s=[round(p['w'] * 1000)] * 2 + [round((p['z1'] - p['z0']) * 1000)], k=p['mark'], t=p['type'], title=f"{p['mark']} pedestal {p['w']} sq, {p['bars'][0]['pos']}", util=p['u']))
for g in GB:
    a, b = np.array(g['a'] + [0.0]), np.array(g['b'] + [0.0]); dv = (b - a) / np.linalg.norm(b - a); mid = (a + b) / 2
    BOX.append(dict(c=[round(mid[0], 3), round(mid[1], 3), g['top'] - g['h'] / 2], u=[round(dv[0], 4), round(dv[1], 4), 0], v=[round(-dv[1], 4), round(dv[0], 4), 0], s=[round(g['L_clear'] * 1000), 300, 600], k=g['mark'], t='GB',
                    title=f"{g['mark']} ground beam 300x600 {g['bars'][0]['pos']} / {g['bars'][1]['pos']}", util=max(g['u_flex'], g['u_shear'])))
for p in PADS: BOX.append(dict(c=[p['x'], p['y'], p['top'] - p['h'] / 2], u=X3, v=Y3, s=[round(p['B'] * 1000)] * 2 + [round(p['h'] * 1000)], k=p['mark'], t='PAD', title=f"{p['mark']} pad {p['B']} sq x {p['h']} ({p['sup']})", util=None))
# clash: caps / pads overlapping each other
CL = []
fp = [(c['mark'], c['x'] - c['Lx'] / 2, c['x'] + c['Lx'] / 2, c['y'] - c['Ly'] / 2, c['y'] + c['Ly'] / 2) for c in CAPS] + [(p['mark'], p['x'] - p['B'] / 2, p['x'] + p['B'] / 2, p['y'] - p['B'] / 2, p['y'] + p['B'] / 2) for p in PADS]
for i in range(len(fp)):
    for j in range(i + 1, len(fp)):
        a, b = fp[i], fp[j]; ox = min(a[2], b[2]) - max(a[1], b[1]); oy = min(a[4], b[4]) - max(a[3], b[3])
        if ox > 0 and oy > 0: CL.append(dict(a=a[0], b=b[0], overlap=[round(ox, 3), round(oy, 3)], note='footprints overlap: combine into one cap or shift'))
out = dict(basis=dict(code='ACI 318-19 strength design (EIT 1008 practice), loads from analysis results (service S*, factored U*)', fc_MPa=FC, fc_ksc=240, fy_main=FY, fy_ties=FYT,
                      bars='SD40 (DB12-DB25, TIS 24), SR24 (RB6/RB9, TIS 20)', cover=COVER, pile=PILE, cap_top=CAP_TOP, pad_qa_kPa=QA,
                      lean='lean concrete 50 mm (fc 150 ksc) under caps, pads and ground beams'),
           caps=CAPS, piles=PILES, piers=PIERS, pedestals=PEDS, ground_beams=GB, pads=PADS, bbs=BBS, quantities=QS,
           posts_on_caps=ONCAP, rebar_kg={k: round(v, 1) for k, v in sorted(steel_by.items(), key=lambda t: int(t[0][2:]))}, boxes=BOX, clash=CL,
           summary=dict(caps=len(CAPS), cap_types=len(ctype), piles=len(PILES), pile_m=round(len(PILES) * PILE['L'], 1), piers=len(PIERS), pedestals=len(PEDS), ground_beams=len(GB), pads=len(PADS),
                        concrete_m3=round(sum(v['conc'] for v in QS.values()), 2), formwork_m2=round(sum(v['form'] for v in QS.values()), 2), lean_m3=round(sum(v['lean'] for v in QS.values()), 2),
                        rebar_kg=round(sum(steel_by.values()), 1), max_pile_util=max(c['util_pile'] for c in CAPS)))
json.dump(out, open(os.path.join(SD, 'model', 'rc.json'), 'w'), indent=1, default=float)
print(json.dumps(out['summary'], indent=0))
for c in CAPS: print(f"{c['mark']:4s} {c['type']:4s} {c['sup']:16s} {c['layout']} {c['Lx']}x{c['Ly']}x{c['h']} q {c['q_service_max']:6.1f}/{c['q_service_min']:6.1f} u {c['util_pile']}  " + ' '.join(f"{k['axis']}:{k.get('u_flex', '')}/{k['u_shear']}" for k in c['checks']))
for p in PIERS: print(p['mark'], p['Pu'], p['Mu_in'], p['Mu_out'], p['u_PM_in'], p['u_PM_out'], p['u_shear'])
for p in PEDS: print(p['mark'], p['type'], p['w'], p['Pu'], p['Mu'], p['u'])
for g in GB: print(g['mark'], g['name'], g['L_clear'], g['u_flex'], g['u_shear'])
print('clash', CL)
