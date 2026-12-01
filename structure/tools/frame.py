"""Small 3D frame solver (12-dof Euler-Bernoulli beams) + AISC 360-16 LRFD member checks.
Units: kN, m (sections from sections.py are in mm and converted here)."""
import numpy as np
from scipy.sparse import lil_matrix, csr_matrix
from scipy.sparse.linalg import spsolve
E = 200e6; G = 77e6           # kPa
FY = 245e3; FU = 400e3        # kPa

class Frame:
    def __init__(self, tol=0.005):
        self.X = []; self.idx = {}; self.el = []; self.fix = {}; self.tol = tol
    def node(self, p):
        k = tuple(np.round(np.asarray(p, float) / self.tol).astype(int))
        if k not in self.idx: self.idx[k] = len(self.X); self.X.append(np.asarray(p, float))
        return self.idx[k]
    def add(self, a, b, s, v, tag, nseg=1, rel=None):
        """s: section dict (mm); v: vector giving the local y axis (web direction, strong-axis bending plane).
        rel: (relA, relB) True = moment release (pin) at that end. Returns list of element ids."""
        a = np.asarray(a, float); b = np.asarray(b, float); ids = []
        pts = [a + (b - a) * i / nseg for i in range(nseg + 1)]
        for i in range(nseg):
            r = (rel[0] if (rel and i == 0) else False, rel[1] if (rel and i == nseg - 1) else False)
            self.el.append(dict(n=(self.node(pts[i]), self.node(pts[i + 1])), s=s, v=np.asarray(v, float), tag=tag, rel=r, seg=i, nseg=nseg))
            ids.append(len(self.el) - 1)
        return ids
    def support(self, p, dofs):   # dofs string subset of 'xyzXYZ'
        self.fix[self.node(p)] = dofs
    # ------------------------------------------------------------------
    def _local(self, e):
        p1, p2 = self.X[e['n'][0]], self.X[e['n'][1]]; d = p2 - p1; L = np.linalg.norm(d); x = d / L
        y = e['v'] - np.dot(e['v'], x) * x
        if np.linalg.norm(y) < 1e-6: y = np.cross(x, [0, 0, 1.0]) if abs(x[2]) < 0.9 else np.cross(x, [1.0, 0, 0])
        y /= np.linalg.norm(y); z = np.cross(x, y)
        return L, np.array([x, y, z])
    def _k(self, e):
        L, R = self._local(e); s = e['s']
        A = s['A'] * 1e-6; Iz = s['Ix'] * 1e-12; Iy = s['Iy'] * 1e-12; J = max(s['J'], 1) * 1e-12   # Iz: strong (bending in local xy)
        k = np.zeros((12, 12))
        k[0, 0] = k[6, 6] = E * A / L; k[0, 6] = k[6, 0] = -E * A / L
        k[3, 3] = k[9, 9] = G * J / L; k[3, 9] = k[9, 3] = -G * J / L
        def bend(i1, r1, i2, r2, I, sgn):
            c = E * I / L ** 3
            m = np.array([[12, 6 * L * sgn, -12, 6 * L * sgn], [6 * L * sgn, 4 * L * L, -6 * L * sgn, 2 * L * L],
                          [-12, -6 * L * sgn, 12, -6 * L * sgn], [6 * L * sgn, 2 * L * L, -6 * L * sgn, 4 * L * L]]) * c
            ii = [i1, r1, i2, r2]
            for a in range(4):
                for b in range(4): k[ii[a], ii[b]] += m[a, b]
        bend(1, 5, 7, 11, Iz, 1); bend(2, 4, 8, 10, Iy, -1)
        if any(e['rel']):     # static condensation of released end rotations (4,5 / 10,11)
            rd = ([4, 5] if e['rel'][0] else []) + ([10, 11] if e['rel'][1] else [])
            kd = [i for i in range(12) if i not in rd]
            krr = k[np.ix_(rd, rd)] + np.eye(len(rd)) * 1e-9
            kc = k[np.ix_(kd, kd)] - k[np.ix_(kd, rd)] @ np.linalg.solve(krr, k[np.ix_(rd, kd)])
            k = np.zeros((12, 12)); k[np.ix_(kd, kd)] = kc
        T = np.zeros((12, 12))
        for i in range(4): T[3 * i:3 * i + 3, 3 * i:3 * i + 3] = R
        return k, T, L
    def solve(self, loads):
        """loads: dict node -> 6-vector (kN, kNm). Returns displacements (n,6) and element end forces local (n_el,12)."""
        n = len(self.X); N = 6 * n
        K = lil_matrix((N, N)); cache = []
        for e in self.el:
            k, T, L = self._k(e); kg = T.T @ k @ T; cache.append((k, T, L))
            dof = [6 * e['n'][0] + i for i in range(6)] + [6 * e['n'][1] + i for i in range(6)]
            for a in range(12):
                for b in range(12):
                    if kg[a, b] != 0: K[dof[a], dof[b]] += kg[a, b]
        F = np.zeros(N)
        for nd, f in loads.items(): F[6 * nd:6 * nd + 6] += f
        fixed = set()
        for nd, d in self.fix.items():
            for c in d: fixed.add(6 * nd + 'xyzXYZ'.index(c))
        # tiny springs on rotational dofs of nodes where only released/truss elements meet
        K = K.tocsr() + csr_matrix((np.full(N, 1e-6), (np.arange(N), np.arange(N))), shape=(N, N))
        free = np.array([i for i in range(N) if i not in fixed])
        U = np.zeros(N); U[free] = spsolve(K[free][:, free].tocsc(), F[free])
        f = np.zeros((len(self.el), 12))
        for i, (e, (k, T, L)) in enumerate(zip(self.el, cache)):
            dof = [6 * e['n'][0] + j for j in range(6)] + [6 * e['n'][1] + j for j in range(6)]
            f[i] = k @ (T @ U[dof])
        R = (K @ U - F)
        return U.reshape(-1, 6), f, R.reshape(-1, 6)

# ---------------------------------------------------------------------- AISC 360-16 LRFD checks (kN, m)
def capacities(s, Lx, Ly, Lb, Fy=FY):
    A = s['A'] * 1e-6; rx = np.sqrt(s['Ix'] / s['A']) * 1e-3; ry = np.sqrt(s['Iy'] / s['A']) * 1e-3
    if s['shape'] == 'L': ry = np.sqrt(s['Iv'] / s['A']) * 1e-3; rx = ry
    lam = max(Lx / rx, Ly / ry, 1e-6)
    Fe = np.pi ** 2 * E / lam ** 2
    Fcr = (0.658 ** (Fy / Fe)) * Fy if Fy / Fe <= 2.25 else 0.877 * Fe
    Qs = 1.0
    if s['shape'] in ('RHS',):           # slender wall reduction (E7) simplified
        bt = (max(s['H'], s['B']) - 3 * s['t']) / s['t']
        if bt > 1.40 * np.sqrt(E / Fy): Qs = 0.85
    Pc = 0.9 * Fcr * A * Qs
    Pt = 0.9 * Fy * A
    Zx = s['Zx'] * 1e-9; Zy = s['Zy'] * 1e-9; Sx = s['Sx'] * 1e-9; Sy = s['Sy'] * 1e-9
    Mpx = Fy * Zx
    if s['shape'] == 'H':
        Iy = s['Iy'] * 1e-12; J = s['J'] * 1e-12; Cw = s['Cw'] * 1e-18; h0 = (s['H'] - s['tf']) * 1e-3
        rts = np.sqrt(np.sqrt(Iy * Cw) / Sx); Lp = 1.76 * ry * np.sqrt(E / Fy)
        c = 1.0; jc = J * c / (Sx * h0)
        Lr = 1.95 * rts * E / (0.7 * Fy) * np.sqrt(jc + np.sqrt(jc ** 2 + 6.76 * (0.7 * Fy / E) ** 2))
        Cb = 1.0
        if Lb <= Lp: Mn = Mpx
        elif Lb <= Lr: Mn = min(Mpx, Cb * (Mpx - (Mpx - 0.7 * Fy * Sx) * (Lb - Lp) / (Lr - Lp)))
        else:
            Fcr_l = Cb * np.pi ** 2 * E / (Lb / rts) ** 2 * np.sqrt(1 + 0.078 * jc * (Lb / rts) ** 2); Mn = min(Mpx, Fcr_l * Sx)
        Vn = 0.6 * Fy * s['H'] * s['tw'] * 1e-6
        Mny = min(Fy * Zy, 1.6 * Fy * Sy)
    elif s['shape'] == 'C':
        Mn = 0.85 * Fy * Sx; Mny = Fy * Sy; Vn = 0.6 * Fy * (s['H'] - 2 * s['t']) * s['t'] * 1e-6
    elif s['shape'] == 'L':
        Mn = 0.8 * Fy * Sx; Mny = Mn; Vn = 0.6 * Fy * s['B'] * s['t'] * 1e-6
    elif s['shape'] == 'PL':
        Mn = Fy * Zx; Mny = Fy * Zy; Vn = 0.6 * Fy * A
    else:     # RHS / PIPE
        Mn = Mpx; Mny = Fy * Zy
        Vn = 0.6 * Fy * (2 * (s['H'] - 3 * s['t']) * s['t'] * 1e-6 if s['shape'] == 'RHS' else A / 2)
    return dict(Pc=Pc, Pt=Pt, Mcx=0.9 * Mn, Mcy=0.9 * Mny, Vc=(1.0 if s['shape'] == 'H' else 0.9) * Vn, lam=lam)

def interaction(N, Mx, My, V, cap):
    """N + tension. Returns utilisation and governing clause."""
    Pc = cap['Pt'] if N > 0 else cap['Pc']
    pr = abs(N) / Pc; mx = abs(Mx) / cap['Mcx']; my = abs(My) / cap['Mcy']
    h = pr + 8 / 9 * (mx + my) if pr >= 0.2 else pr / 2 + mx + my
    v = abs(V) / cap['Vc']
    if v > h: return v, 'G shear'
    return h, ('H1-1a' if pr >= 0.2 else 'H1-1b') + (' (T)' if N > 0 else ' (C)')
