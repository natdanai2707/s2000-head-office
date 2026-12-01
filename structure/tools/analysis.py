"""Phase 3 analysis + sizing. Reads structure/model/members.json, analyses, checks every member to AISC 360-16 LRFD,
steps profiles up (visible members) or up/down (hidden members) until utilisation <= 0.90 and deflections pass,
writes the final profiles + utilisation back to members.json and the full results to structure/calc/results.json.
Run: python3 structure/tools/analysis.py"""
import os, sys, json, math, copy, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
from frame import Frame, capacities, interaction, E, FY, FU
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MJ = os.path.join(ROOT, 'structure', 'model', 'members.json')
D = json.load(open(MJ)); M = D['members']; BYID = {m['id']: m for m in M}
UTIL_MAX = 0.90
# ------------------------------------------------------------------ loads [ASSUMED], kPa / kN/m
Q = dict(floor_D=2.5, floor_SDL=2.5, LL_office=2.5, LL_meeting=4.0, LL_stair=4.0, roof_D=0.6, roof_Lr=0.5,
         glass=0.5, panel=0.8, cr_roof_D=0.25, cr_louver=0.3, cp_roof_D=0.10, annex_D=1.0, annex_L=3.0, annex_wall=0.5,
         stair_D=1.0, q_wind=0.56, Ce=0.9, Cp_wall=1.3, Cp_roof=-0.9, Cp_soffit=0.8, Cn_canopy=1.2)
QW = Q['q_wind'] * Q['Ce']          # 0.504 kPa
G = 9.81e-3
COMBOS = {  # name: {case: factor}
    'U1 1.4D': {'D': 1.4},
    'U2 1.2D+1.6L+0.5Lr (all)': {'D': 1.2, 'L_all': 1.6, 'Lr': 0.5},
    'U2 1.2D+1.6L+0.5Lr (ends)': {'D': 1.2, 'L_ends': 1.6, 'Lr': 0.5},
    'U2 1.2D+1.6L+0.5Lr (mid)': {'D': 1.2, 'L_mid': 1.6, 'Lr': 0.5},
    'U3 1.2D+1.6Lr+L': {'D': 1.2, 'Lr': 1.6, 'L_all': 1.0},
    'U4 1.2D+W+L+0.5Lr (+y)': {'D': 1.2, 'Wyp': 1.0, 'L_all': 1.0, 'Lr': 0.5},
    'U4 1.2D+W+L+0.5Lr (-y)': {'D': 1.2, 'Wym': 1.0, 'L_all': 1.0, 'Lr': 0.5},
    'U4 1.2D+W+L+0.5Lr (x)': {'D': 1.2, 'Wx': 1.0, 'L_all': 1.0, 'Lr': 0.5},
    'U5 0.9D+W (+y)': {'D': 0.9, 'Wyp': 1.0}, 'U5 0.9D+W (-y)': {'D': 0.9, 'Wym': 1.0}, 'U5 0.9D+W (x)': {'D': 0.9, 'Wx': 1.0}}
SERV = {'S1 D+L (all)': {'D': 1, 'L_all': 1}, 'S1 D+L (ends)': {'D': 1, 'L_ends': 1}, 'S1 D+L (mid)': {'D': 1, 'L_mid': 1},
        'S2 L (all)': {'L_all': 1}, 'S2 L (ends)': {'L_ends': 1}, 'S2 L (mid)': {'L_mid': 1}, 'S3 W (+y)': {'Wyp': 1}, 'S3 W (x)': {'Wx': 1}}

# ------------------------------------------------------------------ design groups and candidate profiles
def dgroup(m):
    k = m['mark']
    if k in ('XB', 'XT') and m['a'][0] in (-1.75, 29.05): return k + '-end'
    if k in ('C1', 'C2'): return 'C12'
    if k in ('PS', 'DG'): return k + ('-F' if m['a'][1] < 3 else '-B')
    return k
H = lambda *n: ['H-' + x for x in n]
CAND = {  # (candidate list, can go below the STOP 1 proposal)
    'TC1': (H('390x300x10x16', '400x400x13x21'), False), 'TC2': (H('390x300x10x16', '400x400x13x21'), False),
    'BC1': (H('390x300x10x16', '400x400x13x21'), False), 'BC2': (H('390x300x10x16', '400x400x13x21'), False),
    'PM': (H('300x300x10x15', '350x350x12x19'), False), 'PS-F': (H('200x200x8x12', '250x250x9x14', '300x300x10x15'), False),
    'DG-F': (H('200x200x8x12', '250x250x9x14', '300x300x10x15'), False), 'DG-B': (H('200x200x8x12', '250x250x9x14', '300x300x10x15'), False),
    'PS-B': (H('200x200x8x12', '250x250x9x14', '300x300x10x15'), False), 'AP': (['RHS-100x100x3.2', 'RHS-100x100x4.5', 'RHS-150x150x4.5'], True),
    'XB': (H('250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13', '450x200x9x14', '500x200x10x16'), True),
    'XT': (H('200x100x5.5x8', '250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13'), True),
    'XB-end': (H('390x300x10x16', '400x400x13x21'), False), 'XT-end': (H('390x300x10x16', '400x400x13x21'), False),
    'FJ': (H('150x75x5x7', '175x90x5x8', '200x100x5.5x8', '250x125x6x9', '300x150x6.5x9'), True),
    'RJ': (H('150x75x5x7', '175x90x5x8', '200x100x5.5x8', '250x125x6x9'), True),
    'RB': (['L-50x50x5', 'L-65x65x6', 'L-75x75x6'], True),
    'AB': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9', '300x150x6.5x9', '350x175x7x11'), True),
    'AE': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9', '300x150x6.5x9'), True),
    'C12': (H('300x300x10x15', '350x350x12x19', '400x400x13x21'), False), 'C3': (H('200x200x8x12', '250x250x9x14', '300x300x10x15'), True),
    'G1': (H('250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13', '450x200x9x14', '500x200x10x16'), True),
    'B4': (H('200x200x8x12', '250x250x9x14'), False),
    'EB': (H('300x150x6.5x9', '350x175x7x11', '400x200x8x13', '450x200x9x14', '500x200x10x16'), True),
    'RF': (['RHS-150x100x4.5', 'RHS-200x100x4.5', 'RHS-200x100x6', 'RHS-250x150x6', 'RHS-300x150x9'], False),
    'CP': (['RHS-150x100x4.5', 'RHS-200x100x4.5', 'RHS-200x100x6'], False), 'SB': (['RHS-100x100x3.2', 'RHS-100x100x4.5'], False),
    'TR': (['C-150x50x20x3.2', 'C-150x65x20x3.2'], False),
    'PU': (['C-100x50x20x2.3', 'C-125x50x20x3.2', 'C-150x50x20x3.2', 'C-150x65x20x3.2'], True),
    'RC': (['PIPE-165.2x5', 'PIPE-165.2x6', 'PIPE-216.3x6'], False),
    'XR': (['L-50x50x5', 'L-65x65x6'], False), 'XW': (['L-50x50x5', 'L-65x65x6'], False),
    'KC': (['RHS-200x200x6', 'RHS-200x200x9'], False), 'KB': (['RHS-200x100x3.2', 'RHS-200x100x4.5', 'RHS-200x100x6', 'RHS-250x150x6'], True),
    'KR': (['RHS-200x100x3.2', 'RHS-200x100x4.5', 'RHS-200x100x6'], True),
    'MS': (['RHS-300x100x9', 'RHS-300x150x9', 'RHS-300x200x9'], False), 'MP': (['PIPE-114.3x4.5', 'PIPE-139.8x4.5'], True),
    'SO': (['PL-1470x12', 'PL-1470x16', 'PL-1470x20'], True), 'SI': (['PL-1270x10', 'PL-1270x12', 'PL-1270x16'], True),
}
PROF = {}
for m in M:
    g = dgroup(m)
    if g in CAND and g not in PROF:
        lst = CAND[g][0]; PROF[g] = lst.index(m['profile']) if m['profile'] in lst else 0
START = dict(PROF)
def P(g): return CAND[g][0][PROF[g]]

R = {}                 # member id -> dict(util, gov, combo, N, M ...)
DEF = []               # deflection checks: dict(name, group(s), value, limit, ratio)
def rec(mid, u, gov, combo, **kw):
    if mid not in R or u > R[mid]['util']: R[mid] = dict(util=round(float(u), 3), gov=gov, combo=combo, **{k: round(float(v), 2) for k, v in kw.items()})
def dcheck(name, groups, val, lim, combo):
    DEF.append(dict(name=name, groups=groups, value_mm=round(abs(val) * 1000, 1), limit_mm=round(lim * 1000, 1), ratio=round(abs(val) / lim, 3), combo=combo))

def check_beam(mid, s, combo, N, Mx, My, V, Lx, Ly, Lb):
    cap = capacities(s, Lx, Ly, Lb); u, gov = interaction(N, Mx, My, V, cap)
    rec(mid, u, gov, combo, N=N, Mx=Mx, My=My, V=V, KLr=cap['lam'])
    return u

# ====================================================================== 1 BAR 3D FRAME
XS = [-1.75, 1.15, 4.05, 6.95, 9.85, 11.65, 14.55, 17.45, 20.35, 23.25, 26.15, 29.05]
XM = [-1.75, 4.05, 9.85, 11.65, 17.45, 23.25, 29.05]
YF, YB, ZB, ZT = 0.15, 6.05, 3.39, 6.99
YJ = [0.15, 1.625, 3.10, 4.575, 6.05]
def module_len(x):
    for a, b in zip(XM[:-1], XM[1:]):
        if a - 1e-6 <= x <= b + 1e-6: return b - a
    return 5.8
def bar_model():
    F = Frame(); EL = collections.defaultdict(list)   # member id -> element ids
    lines = collections.defaultdict(list)             # load routing: name -> element ids
    for m in M:
        if m['group'] != 'BAR' and m['mark'] not in ('C1',): continue
        g = dgroup(m)
        if m['role'] in ('deck',) or m['mark'] in ('FJ', 'RJ'): continue
        s = sec(P(g)) if g in PROF else sec(m['profile'])
        a, b = np.array(m['a']), np.array(m['b'])
        if m['role'] == 'chord':
            xs = [-1.90] + XS + [29.20]
            for x0, x1 in zip(xs[:-1], xs[1:]):
                Ly = module_len((x0 + x1) / 2) if m['mark'].startswith('TC') else module_len((x0 + x1) / 2)
                ids = F.add([x0, a[1], a[2]], [x1, a[1], a[2]], s, [0, 0, 1], m['id'], nseg=2)
                for i in ids: F.el[i].update(Lx=x1 - x0, Ly=Ly, Lb=Ly)
                EL[m['id']] += ids; lines[m['mark']] += ids
        elif m['role'] == 'cross beam':
            ids = []
            for y0, y1 in zip(YJ[:-1], YJ[1:]):
                ids += F.add([a[0], y0, a[2]], [a[0], y1, a[2]], s, [0, 0, 1], m['id'], nseg=1)
            for i in ids: F.el[i].update(Lx=5.9, Ly=5.9 if m['mark'] == 'XT' else 1.475, Lb=1.475 if m['mark'] == 'XB' else 5.9)
            EL[m['id']] += ids; lines['XB_end' if m['mark'] == 'XB' and a[0] in (-1.75, 29.05) else ('XT_end' if a[0] in (-1.75, 29.05) else m['mark'])] += ids
        elif m['role'] in ('post', 'diagonal'):
            d = b - a; v = np.cross(d, [0, 1, 0]); v = v / np.linalg.norm(v)
            if m['mark'] == 'AP': v = np.array([0, 1.0, 0])
            ids = F.add(a, b, s, v, m['id'], nseg=2)
            for i in ids: F.el[i].update(Lx=m['L'], Ly=m['L'], Lb=m['L'])
            EL[m['id']] += ids
        elif m['role'] == 'brace':
            ids = F.add(a, b, s, [0, 0, 1], m['id'], nseg=1, rel=(True, True))
            for i in ids: F.el[i].update(Lx=m['L'] / 2, Ly=m['L'] / 2, Lb=m['L'], brace=True)
            EL[m['id']] += ids
        elif m['role'] in ('bracket', 'edge beam'):
            if m['role'] == 'edge beam':
                xs = [17.45, 20.35, 23.25, 26.15, 27.25]; ids = []
                for x0, x1 in zip(xs[:-1], xs[1:]): ids += F.add([x0, 8.05, a[2]], [x1, 8.05, a[2]], s, [0, 0, 1], m['id'])
            else: ids = F.add(a, b, s, [0, 0, 1], m['id'], nseg=2)
            for i in ids: F.el[i].update(Lx=F_len(F, i), Ly=F_len(F, i), Lb=F_len(F, i))
            EL[m['id']] += ids; lines[m['role'] + ('_top' if a[2] > 5 else '_bot')] += ids
        elif m['role'] == 'column':
            ids = F.add([a[0], a[1], 0.59], [a[0], a[1], ZB], s, [1, 0, 0], m['id'], nseg=2)
            for i in ids: F.el[i].update(Lx=2.8, Ly=2.8, Lb=2.8)
            EL[m['id']] += ids; F.support([a[0], a[1], 0.59], 'xyzZ')
    # floor diaphragm (RC topping): stiff pinned diagonals, not designed
    dia = dict(shape='PL', A=5000, Ix=1, Iy=1, J=1, kgm=0)
    for x0, x1 in zip(XM[:-1], XM[1:]):
        for p, q in (([x0, YF, ZB], [x1, YB, ZB]), ([x0, YB, ZB], [x1, YF, ZB])):
            for i in F.add(p, q, dia, [0, 0, 1], 'diaph', rel=(True, True)): F.el[i]['dummy'] = True
    F.support([4.05, YF, ZB], 'xyz'); F.support([23.25, YF, ZB], 'yz')
    return F, EL, lines
def F_len(F, i): e = F.el[i]; return float(np.linalg.norm(F.X[e['n'][1]] - F.X[e['n'][0]]))

def bar_loads(F, lines):
    cases = {c: collections.defaultdict(lambda: np.zeros(6)) for c in ('D', 'L_all', 'L_ends', 'L_mid', 'Lr', 'Wyp', 'Wym', 'Wx')}
    def pt(case, p, f): cases[case][F.node(p)][:3] += f
    def line(case, ids, w):          # w: global vector kN/m
        for i in ids:
            e = F.el[i]; L = F_len(F, i)
            for n in e['n']: cases[case][n][:3] += np.asarray(w) * L / 2
    def chord(mark, case, w, xr=None):
        ids = [i for i in lines[mark] if xr is None or xr((F.X[F.el[i]['n'][0]][0] + F.X[F.el[i]['n'][1]][0]) / 2)]
        line(case, ids, w)
    # self weight
    for i, e in enumerate(F.el):
        if e.get('dummy'): continue
        line('D', [i], [0, 0, -e['s']['kgm'] * G])
    fj = sec(P('FJ')); rj = sec(P('RJ'))
    regions = dict(L_all=lambda x: True, L_ends=lambda x: x < 9.85 or x > 17.45, L_mid=lambda x: 9.85 <= x <= 17.45)
    qLL = lambda x: Q['LL_meeting'] if x < 9.85 else (Q['LL_stair'] if x < 11.65 else Q['LL_office'])
    for x0, x1 in zip(XM[:-1], XM[1:]):
        Lm = x1 - x0; xc = (x0 + x1) / 2
        for y in YJ[1:-1]:
            for x in (x0, x1):
                pt('D', [x, y, ZB], [0, 0, -((Q['floor_D'] + Q['floor_SDL']) * 1.475 + fj['kgm'] * G) * Lm / 2])
                pt('D', [x, y, ZT], [0, 0, -(Q['roof_D'] * 1.475 + rj['kgm'] * G) * Lm / 2])
                pt('Lr', [x, y, ZT], [0, 0, -Q['roof_Lr'] * 1.475 * Lm / 2])
                pt('Wyp', [x, y, ZT], [0, 0, -Q['Cp_roof'] * QW * 1.475 * Lm / 2]); pt('Wym', [x, y, ZT], [0, 0, -Q['Cp_roof'] * QW * 1.475 * Lm / 2])
                pt('Wx', [x, y, ZT], [0, 0, -Q['Cp_roof'] * QW * 1.475 * Lm / 2])
                for c in ('Wyp', 'Wym', 'Wx'): pt(c, [x, y, ZB], [0, 0, Q['Cp_soffit'] * QW * 1.475 * Lm / 2])
                for c, f in regions.items():
                    if f(xc): pt(c, [x, y, ZB], [0, 0, -qLL(xc) * 1.475 * Lm / 2])
    strip = 0.7375 + 0.15
    for mk in ('BC1', 'BC2'):
        chord(mk, 'D', [0, 0, -(Q['floor_D'] + Q['floor_SDL']) * strip])
        for c, f in regions.items():
            for x0, x1 in zip(XM[:-1], XM[1:]):
                xc = (x0 + x1) / 2
                if f(xc): chord(mk, c, [0, 0, -qLL(xc) * strip], xr=lambda x, a=x0, b=x1: a <= x <= b)
        for c in ('Wyp', 'Wym', 'Wx'): chord(mk, c, [0, 0, Q['Cp_soffit'] * QW * strip])
    for mk in ('TC1', 'TC2'):
        chord(mk, 'D', [0, 0, -Q['roof_D'] * strip]); chord(mk, 'Lr', [0, 0, -Q['roof_Lr'] * strip])
        for c in ('Wyp', 'Wym', 'Wx'): chord(mk, c, [0, 0, -Q['Cp_roof'] * QW * strip])
    # facades
    for mk in ('TC1', 'BC1'): chord(mk, 'D', [0, 0, -Q['glass'] * 3.2 / 2])
    for mk in ('TC2', 'BC2'): chord(mk, 'D', [0, 0, -Q['panel'] * 3.6 / 2])
    line('D', lines['XB_end'] + lines['XT_end'], [0, 0, -Q['panel'] * 3.6 / 2])
    ww = QW * Q['Cp_wall'] * 4.4 / 2
    chord('TC1', 'Wyp', [0, ww, 0]); chord('BC1', 'Wyp', [0, ww, 0])
    chord('TC2', 'Wym', [0, -ww, 0]); chord('BC2', 'Wym', [0, -ww, 0])
    line('Wx', lines['XB_end'][:4] + lines['XT_end'][:4], [ww, 0, 0])
    # annex
    line('D', lines['bracket_bot'], [0, 0, -Q['annex_D'] * 2.9]); line('L_all', lines['bracket_bot'], [0, 0, -Q['annex_L'] * 2.9])
    line('L_mid', [], [0, 0, 0]); line('L_ends', lines['bracket_bot'], [0, 0, -Q['annex_L'] * 2.9])
    line('D', lines['bracket_top'], [0, 0, -Q['roof_D'] * 2.9]); line('Lr', lines['bracket_top'], [0, 0, -Q['roof_Lr'] * 2.9])
    line('D', lines['edge beam_bot'] + lines['edge beam_top'], [0, 0, -Q['annex_wall'] * 3.8 / 2])
    return {c: dict(v) for c, v in cases.items()}

def run_bar():
    F, EL, lines = bar_model(); cases = bar_loads(F, lines)
    sol = {c: F.solve(L) for c, L in cases.items()}
    U = {c: s[0] for c, s in sol.items()}; FE = {c: s[1] for c, s in sol.items()}
    for cn, fac in COMBOS.items():
        f = sum(FE[c] * k for c, k in fac.items())
        for i, e in enumerate(F.el):
            if e.get('dummy'): continue
            fa = f[i]; N = fa[6]; V = max(abs(fa[1]), abs(fa[7]), abs(fa[2]), abs(fa[8]))
            Mx = max(abs(fa[5]), abs(fa[11])); My = max(abs(fa[4]), abs(fa[10]))
            if e.get('brace'):       # tension-only X brace, single-bolt angle: U = 0.6 net section
                s = e['s']; cap = 0.75 * FU * 0.6 * s['A'] * 1e-6
                rec(e['tag'], max(N, 0) / cap, 'D3 tension (U 0.6)', cn, N=N); continue
            check_beam(e['tag'], e['s'], cn, N, Mx, My, V, e['Lx'], e['Ly'], e['Lb'])
    # deflections
    nd = lambda p: F.node(p)
    for cn, fac in SERV.items():
        u = sum(U[c] * k for c, k in fac.items()); live = cn.startswith('S2')
        if cn.startswith('S3'):
            top = max(abs(u[nd([x, y, ZT])][1 if '+y' in cn else 0]) for x in (-1.75, 29.05) for y in (YF, YB))
            dcheck(f'bar sway at roof (H 7.0) {cn}', ['C12', 'PM'], top, 7.0 / 300, cn); continue
        for x, Lc in ((-1.75, 5.80), (29.05, 5.80)):
            dcheck(f'front cantilever tip x {x} (L {Lc}) {cn}', ['BC1', 'TC1', 'DG-F', 'PS-F'], u[nd([x, YF, ZB])][2], 2 * Lc / (360 if live else 240), cn)
        for x, Lc in ((-1.75, 11.60), (29.05, 11.60)):
            dcheck(f'back cantilever tip x {x} (L {Lc}) {cn}', ['BC2', 'TC2', 'DG-B', 'PS-B'], u[nd([x, YB, ZB])][2], 2 * Lc / (360 if live else 240), cn)
        mid = u[nd([14.55, YF, ZB])][2] - (u[nd([4.05, YF, ZB])][2] + u[nd([23.25, YF, ZB])][2]) / 2
        dcheck(f'front span 19.20 mid {cn}', ['BC1', 'TC1', 'DG-F'], mid, 19.2 / (360 if live else 240), cn)
        mid = u[nd([11.65, YB, ZB])][2] - (u[nd([9.85, YB, ZB])][2] + u[nd([17.45, YB, ZB])][2]) / 2
        dcheck(f'back span 7.60 mid {cn}', ['BC2', 'TC2'], mid, 7.6 / (360 if live else 240), cn)
        worst = 0
        for x in XM[1:-1]:
            worst = max(worst, abs(u[nd([x, 3.10, ZB])][2] - (u[nd([x, YF, ZB])][2] + u[nd([x, YB, ZB])][2]) / 2))
        dcheck(f'floor cross beam 5.90 mid {cn}', ['XB'], worst, 5.9 / (360 if live else 240), cn)
        tip = max(abs(u[nd([x, 8.05, ZB])][2] - u[nd([x, YB, ZB])][2]) for x in (17.45, 20.35, 23.25, 26.15))
        dcheck(f'annex bracket tip (L 2.0) {cn}', ['AB', 'AP'], tip, 2 * 2.0 / (360 if live else 240), cn)
    # reactions for connection / foundation design
    reac = {}
    for cn, fac in list(COMBOS.items()) + list(SERV.items()):
        Rr = sum(sol[c][2] * k for c, k in fac.items())
        for p, nm in (([4.05, YF, ZB], 'pier 3/A'), ([23.25, YF, ZB], 'pier 10/A'), ([9.85, YB, 0.59], 'C1 5/B'), ([17.45, YB, 0.59], 'C1 8/B')):
            reac.setdefault(nm, {})[cn] = [round(float(v), 1) for v in Rr[nd(p)][:3]]
    # member end forces envelope for connections: per member max |N|, |V|, |M|
    env = {}
    for cn, fac in COMBOS.items():
        f = sum(FE[c] * k for c, k in fac.items())
        for i, e in enumerate(F.el):
            if e.get('dummy'): continue
            d = env.setdefault(e['tag'], dict(Nt=0, Nc=0, V=0, M=0, My=0))
            d['Nt'] = max(d['Nt'], f[i][6]); d['Nc'] = min(d['Nc'], f[i][6]); d['V'] = max(d['V'], abs(f[i][1]), abs(f[i][7]))
            d['M'] = max(d['M'], abs(f[i][5]), abs(f[i][11])); d['My'] = max(d['My'], abs(f[i][4]), abs(f[i][10]))
    return reac, env, F, U

# ====================================================================== 2 SIMPLE BEAMS AND 2D MODELS
def ss_beam(mid, s, L, wD, wL, wLr=0, wW=0, Lb_top=0.0, Lb_unb=None, limL=360, limT=240, name='', groups=None, extra_M=0):
    """simply supported beam, w in kN/m (gravity +). wW = wind (uplift +)."""
    sw = s['kgm'] * G
    for cn, wu, Lb in (('1.4D', 1.4 * (wD + sw), Lb_top), ('1.2D+1.6L+0.5Lr', 1.2 * (wD + sw) + 1.6 * wL + 0.5 * wLr, Lb_top),
                       ('1.2D+1.6Lr+L', 1.2 * (wD + sw) + 1.6 * wLr + wL, Lb_top), ('0.9D+W', 0.9 * (wD + sw) - wW, Lb_unb or L)):
        if cn == '0.9D+W' and wW == 0: continue
        Mu = abs(wu) * L * L / 8 + extra_M; Vu = abs(wu) * L / 2
        check_beam(mid, s, cn, 0, Mu, 0, Vu, L, L, Lb if wu > 0 else (Lb_unb or L))
    I = s['Ix'] * 1e-12
    dL = 5 * (wL + wLr) * L ** 4 / (384 * E * I); dT = 5 * (wD + sw + wL + wLr) * L ** 4 / (384 * E * I)
    if groups:
        dcheck(f'{name} live (L {L:.2f})', groups, dL, L / limL, 'S2 L'); dcheck(f'{name} total (L {L:.2f})', groups, dT, L / limT, 'S1 D+L')
    return dT

def beam2d(supports, spans_pts, s, loads, name, mid_list, groups, lim=(360, 240), Lb=None, v=(0, 0, 1)):
    """generic 2D beam in the xz plane through points; loads: case -> (w kN/m list per segment or 'pts') ; returns envelope."""
    F = Frame(); ids = []
    for p, q in zip(spans_pts[:-1], spans_pts[1:]): ids += F.add(p, q, s, v, 'b', nseg=6)
    for p, d in supports: F.support(p, d)
    # lock out-of-plane dofs everywhere
    for n in range(len(F.X)): F.fix[n] = ''.join(sorted(set(F.fix.get(n, '') + 'yXZ')))
    res = {}
    for c, fn in loads.items():
        L = collections.defaultdict(lambda: np.zeros(6))
        for i in ids:
            e = F.el[i]; pa, pb = F.X[e['n'][0]], F.X[e['n'][1]]; Ln = np.linalg.norm(pb - pa)
            w = fn((pa + pb) / 2)
            for n in e['n']: L[n][:3] += np.asarray(w) * Ln / 2
        res[c] = F.solve(dict(L))
    return F, ids, res

def run_secondary():
    out = {}
    # ---------------- floor and roof joists (top flange braced by deck / roof sheet)
    for m in M:
        if m['mark'] == 'FJ':
            x = m['a'][0]; ql = Q['LL_meeting'] if x < 9.85 else (Q['LL_stair'] if x < 11.65 else Q['LL_office'])
            ss_beam(m['id'], sec(P('FJ')), m['L'], (Q['floor_D'] + Q['floor_SDL']) * 1.475, ql * 1.475, Lb_top=0.0, name='floor joist FJ', groups=['FJ'] if m['L'] > 5 else None)
        if m['mark'] == 'RJ':
            ss_beam(m['id'], sec(P('RJ')), m['L'], Q['roof_D'] * 1.475, 0, Q['roof_Lr'] * 1.475, wW=(-Q['Cp_roof'] * QW) * 1.475, Lb_top=0.0, Lb_unb=m['L'] / 2,
                    limT=240, limL=240, name='roof joist RJ', groups=['RJ'] if m['L'] > 5 else None)
    # ---------------- common roof rafter frame (kinked beam, pin + roller, tributary 4.80 = worst frame)
    s = sec(P('RF')); trib = 4.80; sw = s['kgm'] * G
    F = Frame(); pts = [[9.79, 0, 7.02], [13.65, 0, 7.36], [17.51, 0, 7.02]]
    ids = F.add(pts[0], pts[1], s, [0, 0, 1], 'r', nseg=6) + F.add(pts[1], pts[2], s, [0, 0, 1], 'r', nseg=6)
    F.support(pts[0], 'xyzX'); F.support(pts[2], 'yzX')
    for n in range(len(F.X)): F.fix[n] = ''.join(sorted(set(F.fix.get(n, '') + 'yXZ')))
    cases = {}
    for c, w in (('D', -(Q['cr_roof_D'] * trib + sw)), ('Lr', -Q['roof_Lr'] * trib), ('W', -Q['Cp_roof'] * QW * trib)):
        L = collections.defaultdict(lambda: np.zeros(6))
        for i in ids:
            e = F.el[i]; Ln = F_len(F, i)
            for n in e['n']: L[n][2] += w * (abs(F.X[e['n'][1]][0] - F.X[e['n'][0]][0])) / 2
        cases[c] = F.solve(dict(L))
    rf_react = {}
    for cn, fac in (('1.4D', {'D': 1.4}), ('1.2D+1.6Lr', {'D': 1.2, 'Lr': 1.6}), ('0.9D+W', {'D': 0.9, 'W': 1.0})):
        f = sum(cases[c][1] * k for c, k in fac.items())
        for i in ids:
            fa = f[i]; Mx = max(abs(fa[5]), abs(fa[11])); up = cn.startswith('0.9')
            for m in M:
                if m['mark'] == 'RF': check_beam(m['id'], s, cn, fa[6], Mx, 0, max(abs(fa[1]), abs(fa[7])), 3.88, 1.1, 3.88 if up else 1.12)
        rf_react[cn] = float(sum(cases[c][2][F.node(pts[0])][2] * k for c, k in fac.items()))
    u = cases['D'][0][F.node(pts[1])][2] + cases['Lr'][0][F.node(pts[1])][2]
    dcheck('common roof rafter ridge (L 7.72)', ['RF'], u, 7.72 / 240, 'S D+Lr')
    # ---------------- purlins (span 4.80, spacing 1.12; uplift: inner flange unbraced, sag rod at mid)
    for m in M:
        if m['mark'] == 'PU':
            ss_beam(m['id'], sec(P('PU')), 4.80, Q['cr_roof_D'] * 0.6 * 1.12, 0, Q['roof_Lr'] * 1.12, wW=-Q['Cp_roof'] * QW * 1.12, Lb_top=0, Lb_unb=2.4,
                    limL=180, limT=180, name='purlin PU', groups=['PU'])
    for m in M:
        if m['mark'] == 'TR': ss_beam(m['id'], sec(P('TR')), m['L'], 0.3, 0, 0.5 * 1.0, name='trimmer TR', groups=['TR'], limL=180, limT=180)
    # ---------------- eave beams: continuous on columns y 6.62 / 14.62 / 23.22 / 33.00, rafter reactions as UDL
    s = sec(P('EB')); sw = s['kgm'] * G
    wD = rf_react['1.4D'] / 1.4 / trib; wLr = (rf_react['1.2D+1.6Lr'] - 1.2 * wD * trib) / 1.6 / trib; wW = (rf_react['0.9D+W'] - 0.9 * wD * trib) / trib
    wD += 0.2  # gutter + fascia
    F = Frame(); ys = [6.06, 6.62, 14.62, 23.22, 33.00, 33.18]; ids = []
    for a, b in zip(ys[:-1], ys[1:]): ids += F.add([0, a, 0], [0, b, 0], s, [0, 0, 1], 'eb', nseg=6)
    for y in ys[1:-1]: F.support([0, y, 0], 'xyzY' if y == 6.62 else 'xz')
    for n in range(len(F.X)): F.fix[n] = ''.join(sorted(set(F.fix.get(n, '') + 'xXZ')))
    cs = {}
    for c, w in (('D', wD + sw), ('Lr', wLr), ('W', wW)):
        L = collections.defaultdict(lambda: np.zeros(6))
        for i in ids:
            for n in F.el[i]['n']: L[n][2] -= w * F_len(F, i) / 2
        cs[c] = F.solve(dict(L))
    eb_react = {}
    for cn, fac in (('1.4D', {'D': 1.4}), ('1.2D+1.6Lr', {'D': 1.2, 'Lr': 1.6}), ('0.9D+W', {'D': 0.9, 'W': 1.0})):
        f = sum(cs[c][1] * k for c, k in fac.items())
        for i in ids:
            fa = f[i]
            for m in M:
                if m['mark'] == 'EB': check_beam(m['id'], s, cn, 0, max(abs(fa[5]), abs(fa[11])), 0, max(abs(fa[1]), abs(fa[7])), 8.6, 4.35, 4.35 if cn != '0.9D+W' else 8.6)
        eb_react[cn] = max(abs(float(sum(cs[c][2][F.node([0, y, 0])][2] * k for c, k in fac.items()))) for y in ys[1:-1])
    us = cs['D'][0] + cs['Lr'][0]
    span_def = max(abs(us[F.node([0, (a + b) / 2, 0])][2]) if F.idx.get(tuple(np.round(np.array([0, (a + b) / 2, 0]) / F.tol).astype(int))) is not None else 0 for a, b in zip(ys[1:-2], ys[2:-1]))
    dcheck('eave beam span (L 9.78)', ['EB'], span_def, 9.78 / 240, 'S D+Lr')
    # ---------------- round columns: axial + cantilever wind on clerestory (fixed base)
    s = sec(P('RC')); Pw = 0.655 * 1.3 * 8.6 * 0.5
    for m in M:
        if m['mark'] == 'RC' and m['L'] > 5:     # new end columns: braced at the top by roof bracing XR, K = 1.0
            L = m['L']; ww = 0.655 * 0.17 * 1.0
            check_beam(m['id'], s, '1.2D+1.6Lr', -eb_react['1.2D+1.6Lr'] * 0.6, ww * L * L / 8, 0, ww * L / 2, L, L, L)
        elif m['mark'] == 'RC':
            L = m['L']
            for cn, N, Mx in (('1.2D+1.6Lr', -eb_react['1.2D+1.6Lr'], 0), ('1.2D+W+0.5Lr', -eb_react['1.4D'] / 1.4 * 1.2, Pw * L), ('0.9D+W', eb_react['0.9D+W'] * 0.0, Pw * L)):
                check_beam(m['id'], s, cn, N, Mx, 0, Pw, 2.1 * L, 2.1 * L, L)
            dcheck(f'round column sway (H {L:.2f})', ['RC'], Pw / 1.0 * L ** 3 / (3 * E * s['Ix'] * 1e-12) * 0.7, L / 150, 'S 0.7W')
    # ---------------- clerestory posts, sill, braces, back beam B4, girders G1, C2/C3 columns
    for m in M:
        if m['mark'] == 'CP':
            ss_beam(m['id'], sec(P('CP')), m['L'], 0, 0, 0, wW=0.655 * 4.35, Lb_unb=m['L'], name='clerestory post CP (wind)', groups=['CP'], limT=180, limL=180)
        if m['mark'] == 'SB':
            ss_beam(m['id'], sec(P('SB')), 4.35, 0, 0, 0, wW=0.655 * 1.3, Lb_unb=4.35, name='sill SB (wind)', groups=['SB'], limL=180, limT=180)
        if m['mark'] in ('XR', 'XW'):
            Nt = 17.7 if m['mark'] == 'XR' else 9.6
            s = sec(P(m['mark'])); rec(m['id'], Nt * 1.0 / (0.75 * FU * 0.6 * s['A'] * 1e-6), 'D3 tension (U 0.6)', 'W', N=Nt)
        if m['mark'] == 'B4':
            ridge = 1.25 * (Q['cr_roof_D'] + Q['roof_Lr'] * 1.6 / 1.2) * 2.4 * 3.86 * 1.2
            ss_beam(m['id'], sec(P('B4')), 7.6, 0.3 * 2.6 + 0.2, 0, 0, name='back beam B4', groups=['B4'], extra_M=ridge * 7.6 / 4)
        if m['mark'] == 'G1':
            for sp in (8.95, 8.45):
                ss_beam(m['id'], sec(P('G1')), sp, Q['cr_louver'] * 2.6 + 0.4 + 0.3, 0, 0, Lb_top=sp / 2, name='girder G1', groups=['G1'])
        if m['mark'] in ('C2', 'C3'):
            s = sec(P('C12') if m['mark'] == 'C2' else P('C3')); N = -(sec(P('G1'))['kgm'] * G + 2.0) * 8.7 * 1.4
            check_beam(m['id'], s, '1.4D', N, 0, 0, 0, 2.6, 2.6, 2.6)
    # ---------------- carports: rafter on two beams with overhangs, beams continuous 4 x 5.80, cantilever columns
    s = sec(P('KR')); sp = 1.95
    F = Frame(); pts = [[-6.48, 0, 2.95], [-5.40, 0, 2.84], [-1.40, 0, 2.50], [-0.44, 0, 2.41]]; ids = []
    for a, b in zip(pts[:-1], pts[1:]): ids += F.add(a, b, s, [0, 0, 1], 'kr', nseg=6)
    F.support(pts[1], 'xyzX'); F.support(pts[2], 'yzX')
    for n in range(len(F.X)): F.fix[n] = ''.join(sorted(set(F.fix.get(n, '') + 'yXZ')))
    cs = {}
    for c, w in (('D', (Q['cp_roof_D'] * sp + s['kgm'] * G)), ('Lr', Q['roof_Lr'] * sp), ('Wd', Q['Cn_canopy'] * QW * sp), ('Wu', -Q['Cn_canopy'] * QW * sp)):
        L = collections.defaultdict(lambda: np.zeros(6))
        for i in ids:
            for n in F.el[i]['n']: L[n][2] -= w * F_len(F, i) / 2
        cs[c] = F.solve(dict(L))
    kreac = {}
    for cn, fac in (('1.4D', {'D': 1.4}), ('1.2D+1.6Lr', {'D': 1.2, 'Lr': 1.6}), ('1.2D+W(down)+0.5Lr', {'D': 1.2, 'Wd': 1.0, 'Lr': 0.5}), ('0.9D+W(up)', {'D': 0.9, 'Wu': 1.0})):
        f = sum(cs[c][1] * k for c, k in fac.items())
        for i in ids:
            fa = f[i]
            for m in M:
                if m['mark'] == 'KR': check_beam(m['id'], s, cn, fa[6], max(abs(fa[5]), abs(fa[11])), 0, max(abs(fa[1]), abs(fa[7])), 4.0, 1.0, 4.0)
        kreac[cn] = [abs(float(sum(cs[c][2][F.node(p)][2] * k for c, k in fac.items()))) for p in (pts[1], pts[2])]
    u = (cs['D'][0] + cs['Lr'][0])
    dcheck('carport rafter span (L 4.0)', ['KR'], u[F.node([-3.40, 0, 2.67])][2] if False else max(abs(x) for x in u[:, 2]), 4.0 / 180, 'S D+Lr')
    sb = sec(P('KB'))
    for m in M:
        if m['mark'] == 'KB':
            R1 = max(kreac[c][0] for c in kreac) / sp; R1u = max(kreac[c][1] for c in kreac) / sp
            ss_beam(m['id'], sb, 5.80, (max(R1, R1u)) / 1.45, max(R1, R1u) * 0.45 / 1.6, 0, name='carport beam KB (5.80, factored reaction / 1.45 as D)', groups=['KB'], limL=180, limT=180)
    sc = sec(P('KC'))
    for m in M:
        if m['mark'] == 'KC':
            N = -max(max(v) for v in kreac.values()) * 5.8 / sp; Hh = 0.655 * 0.6 * 5.8
            check_beam(m['id'], sc, 'max', N, Hh * m['L'], 0, Hh, 2 * m['L'], 2 * m['L'], m['L'])
            dcheck('carport column sway', ['KC'], Hh * 0.7 * m['L'] ** 3 / (3 * E * sc['Ix'] * 1e-12), m['L'] / 150, 'S 0.7W')
    # ---------------- main stair spine: 2-span inclined beam (1F y 15.15 -> landing post y 10.22 -> 2F y 6.20), torsion from half-width LL
    s = sec(P('MS')); w = 1.84; sw = s['kgm'] * G
    F = Frame(); pts = [[0, 15.15, 0.59], [0, 11.85, 2.24], [0, 10.22, 2.24], [0, 8.59, 2.24], [0, 6.20, 3.69]]; ids = []
    for a, b in zip(pts[:-1], pts[1:]): ids += F.add(a, b, s, [0, 0, 1], 'ms', nseg=6)
    F.support(pts[0], 'xyzY'); F.support(pts[2], 'xz'); F.support(pts[4], 'xz')
    for n in range(len(F.X)): F.fix[n] = ''.join(sorted(set(F.fix.get(n, '') + 'xYZ')))
    cs = {}
    for c, q in (('D', Q['stair_D'] * w + sw + 0.3), ('L', Q['LL_stair'] * w)):
        L = collections.defaultdict(lambda: np.zeros(6))
        for i in ids:
            e = F.el[i]; dy = abs(F.X[e['n'][1]][1] - F.X[e['n'][0]][1])
            for n in e['n']: L[n][2] -= q * dy / 2
        cs[c] = F.solve(dict(L))
    Am = (s['H'] - s['t']) * (s['B'] - s['t']) * 1e-6; tq = Q['LL_stair'] * (w / 2) * (w / 4) * 1.6 * 4.93 / 2   # torque at support kNm
    for cn, fac in (('1.4D', {'D': 1.4}), ('1.2D+1.6L', {'D': 1.2, 'L': 1.6})):
        f = sum(cs[c][1] * k for c, k in fac.items())
        for i in ids:
            fa = f[i]
            for m in M:
                if m['mark'] == 'MS':
                    u = check_beam(m['id'], s, cn, fa[6], max(abs(fa[5]), abs(fa[11])), 0, max(abs(fa[1]), abs(fa[7])), 4.93, 4.93, 0.5)
                    tau = tq / (2 * Am * s['t'] * 1e-3); ut = tau / (0.9 * 0.6 * FY)
                    if cn != '1.4D': rec(m['id'], R[m['id']]['util'] + ut ** 2 * 0.5, 'H3 flexure + torsion', cn)
        msr = max(abs(float(sum(cs[c][2][F.node(pts[2])][2] * k for c, k in fac.items()))) for _ in [0])
    for m in M:
        if m['mark'] == 'MP': check_beam(m['id'], sec(P('MP')), '1.2D+1.6L', -msr, 0, 0, 0, 1.5, 1.5, 1.5)
    u = cs['D'][0][:, 2] + cs['L'][0][:, 2]; ul = cs['L'][0][:, 2]
    dcheck('main stair spine total (L 4.93)', ['MS', 'MP'], max(abs(u)), 4.93 / 240, 'S D+L')
    dcheck('main stair spine live (L 4.93)', ['MS', 'MP'], max(abs(ul)), 4.93 / 360, 'S L')
    dD = max(abs(cs['D'][0][:, 2])) + 0.1 * max(abs(ul)); fn = 0.18 * math.sqrt(9.81 / max(dD, 1e-4))
    out['main_stair_fn_Hz'] = round(fn, 1)
    dcheck('main stair natural frequency >= 5 Hz (5 / fn)', ['MS'], 5.0 / fn * 0.001, 0.001, 'D + 0.1L')
    # ---------------- spiral stair: two helical side plates + tread boxes as one curved beam, top pinned at bar, bottom fixed
    so, si = sec(P('SO')), sec(P('SI')); Lh = 7.15; wS = 4.0 * 1.53; wD = 53.0 / Lh + 0.5 * 1.53
    t1, h1, t2, h2 = so['t'], so['B'], si['t'], si['B']
    I = (t1 * h1 ** 3 + t2 * h2 ** 3) / 12 * 1e-12; Z = (t1 * h1 ** 2 + t2 * h2 ** 2) / 4 * 1e-9; amp = 1.3   # helix torsion coupling [ASSUMED]
    Mu = amp * (1.2 * wD + 1.6 * wS) * Lh ** 2 / 8; Vu = (1.2 * wD + 1.6 * wS) * Lh / 2
    Vc = 0.9 * 0.6 * FY * (t1 * h1 + t2 * h2) * 1e-6
    for m in M:
        if m['mark'] in ('SO', 'SI'):
            u = max(Mu / (0.9 * FY * Z), Vu / Vc); rec(m['id'], u, 'F11 plate flexure (helical beam x1.3)', '1.2D+1.6L', Mx=Mu, V=Vu)
        if m['mark'] in ('ST',):
            s = sec('PL-1530x8'); Ib = 2 * 8 * 200 ** 3 / 12; Mt = (1.2 * 0.6 + 1.6 * 4.0) * 0.33 * 1.53 ** 2 / 8
            rec(m['id'], Mt / (0.9 * FY * 2 * 8 * 200 ** 2 / 6 * 1e-9), 'F11 tread box 2x(200x8)', '1.2D+1.6L', Mx=Mt)
        if m['mark'] in ('SR', 'SL'):
            rec(m['id'], 0.25, 'nominal (bearing block / landing PL)', '-')
    dsp = 5 * amp * (wD + wS) * Lh ** 4 / (384 * E * I)
    dcheck('spiral stair helical beam (L 7.15)', ['SO', 'SI'], dsp, Lh / 360, 'S D+L')
    fn = 0.18 * math.sqrt(9.81 / max(5 * amp * wD * Lh ** 4 / (384 * E * I), 1e-5)); out['spiral_fn_Hz'] = round(fn, 1)
    return out

# ====================================================================== SIZING LOOP
def run_all():
    R.clear(); DEF.clear()
    reac, env, F, U = run_bar(); extra = run_secondary()
    return reac, env, extra
def group_status():
    st = {}
    for m in M:
        g = dgroup(m)
        if g not in PROF or m['id'] not in R: continue
        st.setdefault(g, dict(u=0, d=0)); st[g]['u'] = max(st[g]['u'], R[m['id']]['util'])
    for d in DEF:
        for g in d['groups']:
            if g in st: st[g]['d'] = max(st[g]['d'], d['ratio'])
    return st
log = []
for it in range(12):
    reac, env, extra = run_all(); st = group_status(); changed = False
    for g, v in st.items():
        if (v['u'] > UTIL_MAX or v['d'] > 1.0) and PROF[g] < len(CAND[g][0]) - 1:
            PROF[g] += 1; changed = True; log.append(f'it{it}: {g} up -> {P(g)} (u {v["u"]:.2f}, defl {v["d"]:.2f})')
    if not changed: break
# downsizing pass for hidden groups
for it in range(10):
    moved = False
    for g, (lst, down) in CAND.items():
        if not down or g not in PROF or PROF[g] == 0: continue
        PROF[g] -= 1; run_all(); st = group_status()
        if any(v['u'] > UTIL_MAX or v['d'] > 1.0 for v in st.values()): PROF[g] += 1
        else: moved = True; log.append(f'down: {g} -> {P(g)}')
    if not moved: break
reac, env, extra = run_all(); st = group_status()
# write back
for m in M:
    g = dgroup(m)
    if g in PROF:
        m['profile'] = P(g)
        if not m['profile'].startswith('PL') and not m.get('nonstructural'): m['kg'] = round(sec(m['profile'])['kgm'] * m['L'], 1)
        elif m['group'] == 'SS' and m['role'] == 'stringer':
            t = float(m['profile'].split('x')[-1]); m['kg'] = round(m['area'] / 2 * t / 1000 * 7850, 1)
    r = R.get(m['id'])
    if r: m['util'] = r['util']; m['gov'] = r['gov']; m['combo'] = r['combo']
    elif m['role'] not in ('deck',) and not m.get('nonstructural'): m['util'] = None
    m['dgroup'] = g
json.dump(D, open(MJ, 'w'), indent=1)
os.makedirs(os.path.join(ROOT, 'structure', 'calc'), exist_ok=True)
json.dump(dict(loads=Q, q_wind_design=QW, combos=COMBOS, service=SERV, groups={g: dict(profile=P(g), start=CAND[g][0][START.get(g, 0)], **v) for g, v in st.items()},
               deflections=DEF, reactions=reac, member_env=env, extra=extra, sizing_log=log,
               members={m['id']: R.get(m['id']) for m in M if m['id'] in R}),
          open(os.path.join(ROOT, 'structure', 'calc', 'results.json'), 'w'), indent=1, default=float)
print('\n'.join(log))
for g, v in sorted(st.items(), key=lambda x: -x[1]['u']): print(f'{g:7s} {P(g):22s} u {v["u"]:.2f}  defl {v["d"]:.2f}')
print('fn', extra, 'total kg', round(sum(m['kg'] for m in M)))
