"""Checks for the redesign-light sections, shared by analysis.py (scheme mode) and structure/redesign/tools/opt.py.
AISC 360-16 LRFD: F3 flange local buckling, F4/F5 noncompact / slender web (Rpg), G2.1 web shear buckling (Cv1), E7 slender
elements (Q). Castellated / cellular: AISC DG31 / SCI P355 simplified (tee axial + Vierendeel, tee stem shear, web post shear,
bending and buckling). Truss joists: chord axial + local bending, web diagonal buckling. 2F floor walking vibration: AISC DG11
2nd ed. ch. 4, ap/g <= 0.5 % office [ASSUMED beta 0.03, Po 0.29 kN]."""
import math
import numpy as np
from frame import capacities as cap0, interaction, E as Ek, FY as FYk
import xsec as X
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


def make_check_beam(rec):
  def check_beam(mid, s, combo, N, Mx, My, V, Lx, Ly, Lb):
      if s.get('kind') == 'TJ':
          u, gov = tj_u(s, N, Mx, V, Lx); rec(mid, u, gov, combo, N=N, Mx=Mx, V=V); return u
      c = cap2(s, Lx, Ly, Lb); u, gov = interaction(N, Mx, My, V, c)
      if s.get('kind') in ('CAS', 'CEL'):
          u2, g2 = opening_u(s, N, Mx, V, Lx)
          if u2 > u: u, gov = u2, g2
      rec(mid, u, gov, combo, N=N, Mx=Mx, My=My, V=V, KLr=c['lam'])
      return u
  return check_beam

# ------------------------------------------------------------------ floor vibration (AISC DG11, 2nd ed., ch. 4) [ASSUMED inputs]
VIB = dict(w_kPa=2.5 + 1.0 + 0.5, beta=0.03, Po=0.29, limit=0.005, de=75.0, fc=24.0, Cj=2.0, Cg=1.6, floor_len=31.1, Lj=5.9, Lg=19.2)
def vibration(U, P, F, ZB, YF):
    s = X.xsec(P('FJ')); Sj = 31.1 / 21
    n = 200e3 / (1.35 * 4700 * math.sqrt(VIB['fc'])); de = VIB['de']; b = Sj * 1000 / n
    ys = s['H'] + de / 2; As = s['A']; Ac = b * de; Is = s.get('Ix_gross', s['Ix']) if s.get('kind') != 'TJ' else s['Ix']
    if s.get('kind') in ('CAS', 'CEL'): Is = 0.5 * (s['Ix'] + s['Ix_gross'])
    yb = (As * s['H'] / 2 + Ac * ys) / (As + Ac)
    Ij = Is + As * (yb - s['H'] / 2) ** 2 + b * de ** 3 / 12 + Ac * (ys - yb) ** 2      # mm4 composite (DG11: composite even without studs)
    w = VIB['w_kPa'] * Sj + s['kgm'] * 9.81e-3                                      # kN/m
    Lj = VIB['Lj']; dj = 5 * w * Lj ** 4 / (384 * 200e6 * Ij * 1e-12)
    nd = F.node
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

