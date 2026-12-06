"""Redesign-light optimiser. Loads the Phase 3 analysis (structure/tools/analysis.py, without its sizing loop and without writing
anything), swaps in the redesign section library (xsec.py), adds the checks the light sections need, then searches, per design
group and per option A-E, the lightest section that passes every check. Writes structure/redesign/out/opt_results.json.
Checks added on top of Phase 3 (AISC 360-16 LRFD):
  - F3 flange local buckling, F4/F5 noncompact / slender web (Rpg), G2.1 web shear buckling (Cv1), E7 slender elements (Q)
  - castellated / cellular (AISC DG31 / SCI P355, simplified): net-section global checks, tee axial + Vierendeel bending (H1),
    tee stem shear, web post horizontal shear, web post bending and buckling (strut model), stiffness from the net section
  - truss joists: chord axial + local bending (H1), web diagonal buckling
  - 2F floor walking vibration, AISC DG11 2nd ed. ch. 4: ap/g <= 0.5 % (office) [ASSUMED beta 0.03, Po 0.29 kN]
Run: python3 structure/redesign/tools/opt.py [groups...]"""
import os, sys, json, math, time, copy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'structure', 'tools')); sys.path.insert(0, HERE)
import xsec as X
from frame import capacities as cap0, interaction, E as Ek, FY as FYk
AN = os.path.join(ROOT, 'structure', 'tools', 'analysis.py')
OUT = os.path.join(ROOT, 'structure', 'redesign', 'out'); os.makedirs(OUT, exist_ok=True)

src = open(AN).read(); src = src[:src.index('\nlog = []')]
ns = {'__file__': AN, '__name__': 'phase3_analysis'}
exec(compile(src, AN, 'exec'), ns)
M, CAND, PROF, START, R, DEF, Q = ns['M'], ns['CAND'], ns['PROF'], ns['START'], ns['R'], ns['DEF'], ns['Q']
for g in PROF: PROF[g] = START[g]
BASE = {g: CAND[g][0][PROF[g]] for g in PROF}
sqEF = math.sqrt(200e3 / 245.0)

# ------------------------------------------------------------------ checks
def cap2(s, Lx, Ly, Lb, Fy=FYk):
    c = cap0(s, Lx, Ly, Lb, Fy)
    if s['shape'] != 'H': return c
    hw = s['H'] - 2 * s['tf']; tw, B, tf = s['tw'], s['B'], s['tf']
    lw, lf = hw / tw, B / (2 * tf)
    Sx = s['Sx'] * 1e-9; Mp = Fy * s['Zx'] * 1e-9
    lpf, lrf = 0.38 * sqEF, 1.0 * sqEF
    if lf > lpf:
        if lf < lrf: Mn = Mp - (Mp - 0.7 * Fy * Sx) * (lf - lpf) / (lrf - lpf)
        else:
            kc = min(0.76, max(0.35, 4 / math.sqrt(lw))); Mn = 0.9 * Ek * kc * Sx / lf ** 2
        c['Mcx'] = min(c['Mcx'], 0.9 * Mn)
    if lw > 3.76 * sqEF: c['Mcx'] = min(c['Mcx'], 0.9 * Fy * Sx)
    if lw > 5.70 * sqEF:
        aw = min(10, hw * tw / (B * tf)); c['Mcx'] *= min(1.0, 1 - aw / (1200 + 300 * aw) * (lw - 5.7 * sqEF))
    lim = 1.10 * math.sqrt(5.34) * sqEF; Cv1 = 1.0 if lw <= lim else lim / lw
    phi = 1.0 if lw <= 2.24 * sqEF else 0.9
    Aw = ((s['H'] - s['d0']) if s.get('d0') else s['H']) * tw * 1e-6
    c['Vc'] = phi * 0.6 * Fy * Aw * Cv1
    if lw > 1.49 * sqEF or lf > 0.56 * sqEF:          # E7 slender elements
        A = s['A'] * 1e-6; Fcr = max(c['Pc'] / (0.9 * A), 1.0) / 1e3     # MPa
        be = min(hw, 1.92 * tw * math.sqrt(200e3 / Fcr) * (1 - 0.34 / lw * math.sqrt(200e3 / Fcr)))
        Qa = (s['A'] - (hw - be) * tw) / s['A']
        Qs = 1.0 if lf <= 0.56 * sqEF else (1.415 - 0.65 * lf / sqEF if lf <= 1.03 * sqEF else 0.69 * 200e3 / (245 * lf ** 2))
        c['Pc'] *= Qa * Qs
    return c
ns['capacities'] = cap2

def tee_Pc(s):
    d_t = s['ht'] / s['tw']; Qs = 1.0
    if d_t > 0.75 * sqEF: Qs = 1.908 - 1.22 * d_t / sqEF if d_t <= 1.03 * sqEF else 0.69 * 200e3 / (245 * d_t ** 2)
    return 0.9 * FYk * s['At'] * 1e-6 * Qs

def opening_u(s, N, Mx, V, L=None):
    """DG31 / P355 simplified checks. Openings start one d0 of solid web (or an infill plate) away from each support / node:
    first opening centre x1 = 1.5 d0. V and M are scanned along the span as for a uniformly loaded span L
    (V = Vmax (1 - 2x/L), M = Mmax 4x(L-x)/L2); without L, Vmax and Mmax are taken together (conservative)."""
    if L and L > 3 * s['d0'] * 1e-3:
        x1 = 1.5 * s['d0'] * 1e-3; worst = (0, '')
        for x in np.linspace(x1, L / 2, 9):
            worst = max(worst, opening_u(s, N, abs(Mx) * 4 * x * (L - x) / L ** 2, abs(V) * (1 - 2 * x / L)))
        return worst
    dt = s['dt'] * 1e-3; Mv = abs(V) / 2 * s['le'] * 1e-3 / 2
    C = abs(Mx) / dt - N / 2; T = abs(Mx) / dt + N / 2
    Zt = s['Zt'] * 1e-9; Mpt = 0.9 * FYk * Zt
    res = []
    pr = max(C, 0) / tee_Pc(s); mr = Mv / Mpt
    res.append((pr + 8 / 9 * mr if pr >= 0.2 else pr / 2 + mr, 'DG31 tee C + Vierendeel'))
    pr = max(T, 0) / (0.9 * FYk * s['At'] * 1e-6)
    res.append((pr + 8 / 9 * mr if pr >= 0.2 else pr / 2 + mr, 'DG31 tee T + Vierendeel'))
    res.append((abs(V) / 2 / (0.6 * FYk * (s['ht'] * s['tw']) * 1e-6), 'tee stem shear'))
    Vh = abs(V) * s['pitch'] / s['dt']; w, t = s['post'] * 1e-3, s['tw'] * 1e-3
    res.append((Vh / (0.6 * FYk * w * t), 'web post horizontal shear'))
    res.append((Vh * s['d0'] * 1e-3 / 4 / (0.9 * FYk * t * w ** 2 / 6), 'web post bending'))
    le = 0.5 * math.hypot(s['post'], s['d0']); lam = le * math.sqrt(12) / s['tw']; Fe = math.pi ** 2 * 200e3 / lam ** 2
    Fcr = (0.658 ** (245 / Fe)) * 245 if 245 / Fe <= 2.25 else 0.877 * Fe
    res.append((Vh / (0.9 * Fcr * 1e3 * w * t), 'web post buckling (P355 strut)'))
    return max(res)

def tj_u(s, N, Mx, V, Lx):
    d = s['d'] * 1e-3; c = s['ch_s']; w = s['wb_s']
    p = s['panel'] * 1e-3; wq = 2 * abs(V) / max(Lx, 0.5); Mloc = wq * p ** 2 / 10
    capc = cap0(c, p, p, p); Nc = abs(Mx) / d - N / 2
    pr = max(Nc, 0) / capc['Pc']; mr = Mloc / capc['Mcx']
    u1 = pr + 8 / 9 * mr if pr >= 0.2 else pr / 2 + mr
    capw = cap0(w, s['Ldiag'], s['Ldiag'], s['Ldiag']); Nd = abs(V) * s['Ldiag'] / d
    u2 = Nd / capw['Pc']
    return max((u1, 'TJ chord C + local bending'), (u2, 'TJ web diagonal buckling'))

rec = ns['rec']
def check_beam(mid, s, combo, N, Mx, My, V, Lx, Ly, Lb):
    if s.get('kind') == 'TJ':
        u, gov = tj_u(s, N, Mx, V, Lx); rec(mid, u, gov, combo, N=N, Mx=Mx, V=V); return u
    c = cap2(s, Lx, Ly, Lb); u, gov = interaction(N, Mx, My, V, c)
    if s.get('kind') in ('CAS', 'CEL'):
        u2, g2 = opening_u(s, N, Mx, V, Lx)
        if u2 > u: u, gov = u2, g2
    rec(mid, u, gov, combo, N=N, Mx=Mx, My=My, V=V, KLr=c['lam'])
    return u
ns['check_beam'] = check_beam
ns['sec'] = X.xsec

# ------------------------------------------------------------------ floor vibration (AISC DG11, 2nd ed., ch. 4) [ASSUMED inputs]
VIB = dict(w_kPa=2.5 + 1.0 + 0.5, beta=0.03, Po=0.29, limit=0.005, de=75.0, fc=24.0, Cj=2.0, Cg=1.6, floor_len=31.1, Lj=5.9, Lg=19.2)
def vibration(U):
    s = X.xsec(ns['P']('FJ')); Sj = 31.1 / 21
    n = 200e3 / (1.35 * 4700 * math.sqrt(VIB['fc'])); de = VIB['de']; b = Sj * 1000 / n
    ys = s['H'] + de / 2; As = s['A']; Ac = b * de; Is = s.get('Ix_gross', s['Ix']) if s.get('kind') != 'TJ' else s['Ix']
    if s.get('kind') in ('CAS', 'CEL'): Is = 0.5 * (s['Ix'] + s['Ix_gross'])
    yb = (As * s['H'] / 2 + Ac * ys) / (As + Ac)
    Ij = Is + As * (yb - s['H'] / 2) ** 2 + b * de ** 3 / 12 + Ac * (ys - yb) ** 2      # mm4 composite (DG11: composite even without studs)
    w = VIB['w_kPa'] * Sj + s['kgm'] * 9.81e-3                                      # kN/m
    Lj = VIB['Lj']; dj = 5 * w * Lj ** 4 / (384 * 200e6 * Ij * 1e-12)
    nd = ns['F_bar'].node; ZB, YF = ns['ZB'], ns['YF']
    uD = U['D']; dD = abs(uD[nd([14.55, YF, ZB])][2] - (uD[nd([4.05, YF, ZB])][2] + uD[nd([23.25, YF, ZB])][2]) / 2)
    dg = dD * VIB['w_kPa'] / (2.5 + 2.5 + 1.0)                                       # girder (front truss) mid deflection, D case scaled to the vibration load
    fn = 0.18 * math.sqrt(9.81 / (dj + dg))
    Ds = de ** 3 / (12 * n); Dj = Ij / (Sj * 1000)
    Bj = min(VIB['Cj'] * (Ds / Dj) ** 0.25 * Lj, 2 / 3 * VIB['floor_len'])
    Wj = w / Sj * Bj * Lj * 1.5                                                         # 1.5: continuity over the joist ends (DG11 eq. 4-7) [ASSUMED]
    Bg = 2 / 3 * Lj                                                                     # edge girders: Bg limited to 2/3 of the joist span
    Wg = w / Sj * Bg * VIB['Lg']
    W = dj / (dj + dg) * Wj + dg / (dj + dg) * Wg
    ap = VIB['Po'] * math.exp(-0.35 * fn) / (VIB['beta'] * W)
    return dict(fn=round(fn, 2), ap_g=round(ap, 5), dj_mm=round(dj * 1e3, 2), dg_mm=round(dg * 1e3, 2), W_kN=round(W, 1), ratio=round(ap / VIB['limit'], 3))

LAST = {}
def run(full=True):
    R.clear(); DEF.clear()
    if full:
        reac, env, F, U = ns['run_bar'](); ns['F_bar'] = F
        v = vibration(U); LAST['vib'] = v
        DEF.append(dict(name='2F floor walking vibration DG11 ap/g (limit 0.5 %)', groups=['FJ'], value_mm=v['ap_g'] * 100, limit_mm=0.5, ratio=v['ratio'], combo='walking'))
        if v['fn'] < 3.0: DEF.append(dict(name='2F floor fn >= 3 Hz', groups=['FJ'], value_mm=3.0, limit_mm=v['fn'], ratio=3.0 / v['fn'], combo='walking'))
        LAST['bar'] = (reac, env)
    extra = ns['run_secondary'](); LAST['extra'] = extra
    return ns['group_status']()

def P(g): return CAND[g][0][PROF[g]]
def set_list(g, names, current=None):
    names = [n for n in dict.fromkeys(names) if X.valid(n)]
    CAND[g] = (names, True); PROF[g] = names.index(current) if current in names else 0

def members(g): return [m for m in M if ns['dgroup'](m) == g]
def gweight(g, name=None):
    s = X.xsec(name or P(g)); tot = 0
    for m in members(g):
        if m.get('nonstructural'): continue
        if (name or P(g)).startswith('PL') and m['group'] == 'SS':
            t = float((name or P(g)).split('x')[-1]); tot += m['area'] / 2 * t / 1000 * 7850 if 'area' in m else m['kg']
        else: tot += s['kgm'] * m['L']
    return tot
def gfab(g, name=None):
    s = X.xsec(name or P(g)); L = sum(m['L'] for m in members(g))
    f = s.get('fab', dict(cut_m=0, weld_m=0)); return round(f['cut_m'] * L, 1), round(f['weld_m'] * L, 1)

BAR_GROUPS = {ns['dgroup'](m) for m in M if m['group'] == 'BAR' or m['mark'] == 'C1'}
BASE_ST = run(True); BASE_VIB = dict(LAST['vib'])
BASE_U = {g: (v['u'], v['d']) for g, v in BASE_ST.items()}

def ok(st, g):
    v = st.get(g, dict(u=0, d=0))
    if v['u'] > 0.90 + 1e-9 or v['d'] > 1.0 + 1e-9: return False
    for h, w in st.items():          # no other group may get worse than max(limit, baseline)
        bu, bd = BASE_U.get(h, (0, 0))
        if w['u'] > max(0.90, bu) + 1e-6 or w['d'] > max(1.0, bd) + 1e-6: return False
    return True

def search(g, names, max_eval=80, keep_best=True):
    """lightest passing candidate: evaluate in ascending weight (prefiltered by stiffness/strength vs the baseline demand)."""
    cur = P(g); full = g in BAR_GROUPS
    names = sorted({n for n in names if X.valid(n)}, key=lambda n: gweight(g, n))
    b = X.xsec(BASE[g]); ub, db = BASE_U.get(g, (0, 0))
    def pre(n):              # cheap prefilter against the baseline demand: stiffness (deflection-governed) and strength
        s = X.xsec(n)
        if b['shape'] == 'PL' or s['shape'] == 'PL': return True
        if db > 0.3 and s['Ix'] < 0.92 * db * b['Ix']: return False
        if s['Zx'] < 0.8 * ub * b['Zx'] and s['A'] < 0.8 * ub * b['A']: return False
        return True
    names = [n for n in names if pre(n)]
    set_list(g, names + [cur], cur)
    best = None; n_eval = 0
    for nm in names:
        if gweight(g, nm) >= gweight(g, BASE[g]) * 1.0001 and best is None and nm != BASE[g]: pass
        PROF[g] = CAND[g][0].index(nm)
        st = run(full); n_eval += 1
        if ok(st, g):
            v = st[g]; best = dict(profile=nm, kg=round(gweight(g, nm), 1), u=round(v['u'], 3), d=round(v['d'], 3), vib=dict(LAST.get('vib', {})) if g == 'FJ' else None,
                                   gov=max((R[m['id']] for m in members(g) if m['id'] in R), key=lambda r: r['util'], default={}).get('gov', ''), fab=gfab(g, nm))
            break
        if n_eval >= max_eval: break
    PROF[g] = CAND[g][0].index(cur); run(full)
    return best, n_eval

if __name__ == '__main__':
    print('baseline vibration', BASE_VIB)
    print({g: BASE_U[g] for g in sorted(BASE_U)})
