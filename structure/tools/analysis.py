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
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
MJ = os.path.join(SD, 'model', 'members.json')
OPTC = os.environ.get('S2K_OPT') == 'C'
D = json.load(open(MJ)); M = D['members']; BYID = {m['id']: m for m in M}
UTIL_MAX = 0.90
# ------------------------------------------------------------------ loads [ASSUMED], kPa / kN/m
Q = dict(LL_officeC=3.0, floor_D=2.5, floor_SDL=2.5, LL_office=2.5, LL_meeting=4.0, LL_stair=4.0, roof_D=0.6, roof_Lr=0.5,
         glass=0.5, panel=0.8, cr_roof_D=0.25, cr_louver=0.3, cp_roof_D=0.10, annex_D=1.0, annex_L=3.0, annex_wall=0.5,
         stair_D=1.0, q_wind=0.56, Ce=0.9, Cp_wall=1.3, Cp_roof=-0.9, Cp_soffit=0.8, Cn_canopy=1.2)
# PV on the common roof south slope (Surf 1 Dec 2026): 33 x 2278x1134 panels ~32 kg + rails/clamps -> 0.15 kPa [ASSUMED], applied to both slopes (conservative)
Q['cr_pv'] = 0.15; Q['cr_roof_D'] = round(Q['cr_roof_D'] + Q['cr_pv'], 3)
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
    if k in ('TC1', 'TC2', 'BC1', 'BC2') or (k in ('XB', 'XT') and m['a'][0] in (-1.75, 29.05)): return 'RING'   # ring beams: one section, 4 sides, top + bottom
    if k in ('C1', 'C2'): return 'C12'
    if k in ('PM', 'PS') and m['group'] == 'BAR' and m['a'][1] < 3: return 'V-F'        # all front verticals one section (seen through the glass)
    if k in ('PM', 'PS'): return k + '-B'
    if k == 'DG': return 'DG-F' if m['a'][1] < 3 else 'DG-B'
    if k in ('PV', 'PB', 'IC', 'DB'): return k
    if k == 'RF': return 'RF-P' if m.get('portal') else 'RF-S'
    if k == 'CP' and abs(m['a'][0] - 13.65) < 1: return 'CP-R'
    return k
H = lambda *n: ['H-' + x for x in n]
# Every list starts at the smallest section allowed; minimum wall thickness 3.2 mm for load-bearing hollow / cold-formed sections (Surf 1 Dec 2026)
CHORD = H('175x175x7.5x11','194x150x6x9','200x200x8x12','244x175x7x11','250x250x9x14','294x200x8x12','300x300x10x15','340x250x9x14','390x300x10x16','400x400x13x21')
CAND = {
    'RING': (CHORD, True),
    'C4': (['RHS-100x100x3.2', 'H-100x100x6x8', 'RHS-125x125x3.2', 'RHS-150x150x3.2', 'H-125x125x6.5x9', 'H-150x150x7x10', 'H-175x175x7.5x11', 'H-200x200x8x12', 'H-250x250x9x14'], True),
    'V-F': (H('125x125x6.5x9', '150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14', '300x300x10x15', '350x350x12x19'), True),
    'PM-B': (H('150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14', '300x300x10x15', '350x350x12x19'), True),
    'PS-B': (H('125x125x6.5x9', '150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14'), True),
    'DG-F': (H('125x125x6.5x9', '150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14', '300x300x10x15'), True),
    'IC': (H('150x150x7x10', '175x175x7.5x11', '200x200x8x12'), True),          # underside >= +5.90 over the door heads: depth <= 200
    'PV': (H('125x125x6.5x9', '150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14', '300x300x10x15'), True),
    'PB': (H('100x100x6x8', '125x125x6.5x9', '150x150x7x10', '175x175x7.5x11'), True),
    'DB': (H('100x100x6x8', '125x125x6.5x9', '150x150x7x10'), True),
    'DG-B': (H('125x125x6.5x9', '150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14', '300x300x10x15'), True),
    'XB': (H('200x100x5.5x8', '250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13', '450x200x9x14', '500x200x10x16'), True),
    'XT': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13'), True),
    'FJ': (H('150x75x5x7', '175x90x5x8', '200x100x5.5x8', '250x125x6x9', '200x200x8x12', '244x175x7x11', '300x150x6.5x9', '250x250x9x14', '350x175x7x11'), True),
    'RJ': (H('100x100x6x8',), True),     # rev E6: top +7.02 / bottom >= +6.92 inside the ring web at the front -> H-100 only
    'HG': (['RHS-100x100x4.5', 'RHS-125x125x4.5', 'RHS-150x150x6'], True),
    'EV': (['L-40x40x4', 'L-45x45x4', 'L-50x50x4', 'L-50x50x5', 'L-65x65x6', 'L-75x75x6'], True),
    'AD': (['L-40x40x4', 'L-50x50x5', 'L-65x65x6', 'L-75x75x6', 'RHS-100x100x3.2', 'RHS-100x100x4.5'], True),
    'RB': (['L-40x40x4', 'L-45x45x4', 'L-50x50x4', 'L-50x50x5', 'L-65x65x6'], True),
    'AB': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13'), True),
    'AE': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9'), True),
    'AP': (['RHS-100x100x3.2', 'RHS-100x100x4.5', 'RHS-150x150x4.5'], True),
    'C12': (H('150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14', '300x300x10x15', '350x350x12x19'), True),
    'C3': (H('150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14'), True),
    'G1': (H('200x100x5.5x8', '250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13', '450x200x9x14'), True),
    'B4': (H('150x150x7x10', '175x175x7.5x11', '200x200x8x12', '250x250x9x14'), True),
    'EB': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9', '300x150x6.5x9', '350x175x7x11', '400x200x8x13'), True),
    'RF-P': (['RHS-100x100x3.2', 'RHS-125x75x3.2', 'RHS-150x100x3.2', 'RHS-150x100x4.5', 'RHS-200x100x3.2', 'RHS-200x100x4.5', 'RHS-250x150x4.5', 'RHS-250x150x6'], True),
    'RF-S': (['RHS-150x100x3.2', 'RHS-150x100x4.5', 'RHS-200x100x3.2', 'RHS-200x100x4.5', 'RHS-200x100x6', 'RHS-250x150x4.5', 'RHS-250x150x6', 'RHS-300x150x9'], True),
    'KN': (['RHS-75x75x3.2', 'RHS-100x100x3.2', 'RHS-100x100x4.5'], True),
    'CP': (['RHS-100x100x3.2', 'RHS-125x75x3.2', 'RHS-150x100x3.2', 'RHS-150x100x4.5', 'RHS-200x100x3.2', 'RHS-200x100x4.5', 'RHS-150x150x4.5', 'RHS-200x100x6', 'RHS-250x150x4.5', 'RHS-200x200x6'], True),
    'CP-R': (['RHS-100x100x3.2', 'RHS-125x75x3.2', 'RHS-150x100x3.2', 'RHS-150x100x4.5'], True),
    'SB': (['RHS-100x100x3.2', 'RHS-100x100x4.5'], True), 'TR': (['C-100x50x20x3.2', 'C-125x50x20x3.2', 'C-150x50x20x3.2'], True),
    'RU': (['C-150x50x20x3.2', 'C-150x65x20x3.2'], True),     # depth 150 fixed: sheet +0.15 above the joists (hidden gutter depth)
    'PU': (['C-100x50x20x3.2', 'C-125x50x20x3.2', 'C-150x50x20x3.2', 'C-150x65x20x3.2'], True),
    'EC': (H('100x100x6x8', '125x125x6.5x9', '150x150x7x10', '175x175x7.5x11', '200x200x8x12'), True),
    'XR': (['L-40x40x4', 'L-45x45x4', 'L-50x50x4', 'L-50x50x5'], True), 'XW': (['L-40x40x4', 'L-45x45x4', 'L-50x50x4', 'L-50x50x5'], True),
    'KC': (['RHS-150x150x3.2', 'H-200x100x5.5x8', 'RHS-150x150x4.5', 'H-250x125x6x9', 'H-300x150x6.5x9', 'H-350x175x7x11', 'H-294x200x8x12', 'RHS-200x200x6', 'H-400x200x8x13', 'RHS-250x250x9'], True),
    'KF': (['RHS-125x75x3.2', 'H-150x75x5x7', 'RHS-150x100x3.2', 'H-200x100x5.5x8', 'RHS-200x100x3.2', 'H-250x125x6x9', 'RHS-200x100x4.5', 'H-300x150x6.5x9', 'RHS-250x150x4.5', 'H-350x175x7x11'], True),
    'KK': (['RHS-75x75x3.2', 'RHS-100x100x3.2', 'RHS-100x100x4.5', 'RHS-125x125x4.5'], True),
    'KP': (['C-100x50x20x3.2', 'C-125x50x20x3.2', 'C-150x50x20x3.2', 'C-150x65x20x3.2'], True),
    'MS': (['RHS-200x100x3.2', 'RHS-200x100x4.5', 'RHS-250x150x4.5', 'RHS-300x100x9', 'RHS-300x150x9'], True), 'MP': (['PIPE-89.1x3.2', 'PIPE-101.6x3.2', 'PIPE-114.3x3.2', 'PIPE-114.3x4.5'], True),
    'SO': (['PL-1470x6', 'PL-1470x8', 'PL-1470x10', 'PL-1470x12'], True), 'SI': (['PL-1270x6', 'PL-1270x8', 'PL-1270x10'], True),
}
if OPTC:     # option C: new stair / spiral / door post groups
    CAND.update({'DP': (H('125x125x6.5x9', '150x150x7x10', '175x175x7.5x11', '200x200x8x12'), True),
                 'MS': (['C-150x50x20x3.2', 'C-150x65x20x3.2', 'H-150x75x5x7', 'H-200x100x5.5x8', 'H-250x125x6x9'], True),
                 'ML': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9', '300x150x6.5x9'), True),
                 'MP': (['RHS-100x100x3.2', 'RHS-100x100x4.5', 'RHS-125x125x3.2', 'RHS-150x150x4.5'], True),
                 'SC': (['PIPE-216.3x6'], True),            # architect's 200 dia column
                 'SO': (['PL-1250x8', 'PL-1250x10', 'PL-1250x12'], True),   # 8 min: rolled band, guard impact, buckling of the 1.25 deep plate
                 'ST': (['RHS-100x50x3.2', 'RHS-125x75x3.2', 'RHS-150x100x3.2', 'RHS-150x100x4.5'], True),
                 'SL': (H('150x75x5x7', '200x100x5.5x8', '250x125x6x9'), True)})
PROF = {}
for m in M:
    g = dgroup(m)
    if g in CAND and g not in PROF:
        PROF[g] = 0
START = {g: CAND[g][0].index(next(m['profile'] for m in M if dgroup(m) == g)) if next(m['profile'] for m in M if dgroup(m) == g) in CAND[g][0] else 0 for g in PROF}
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
PIERS = [4.05, 23.25]; AX = [17.45, 20.35, 23.25, 26.15]; AEX = [17.45, 20.35, 23.25, 26.15, 27.25]; ATRIB = 2.9
if OPTC:
    P12 = [round(-1.75 + k * 30.80 / 12, 3) for k in range(13)]
    XS = P12; XM = P12[0::2]; PIERS = [P12[2], P12[10]]; AX = [17.45, P12[8], 20.175]; AEX = AX; ATRIB = 1.40
    CHX = sorted(set(P12 + [round((a + b) / 2, 3) for a, b in zip(P12[:-1], P12[1:])] + [9.85, 17.45, 20.175, 16.15]))   # chord nodes: posts, joists, C1, annex, stair landing
YF, YB, ZB, ZT = 0.15, 6.05, 3.39, 6.99
ZRB = round(7.02 - math.tan(math.radians(5.0)) * (YB - YF) - 0.05, 3)    # roof joist centre at the back hanger foot (rev E6)
ZIC = 6.00                                                                # door-head chord, back bay 17.45-23.25 (rev F)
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
        if m['role'] in ('deck',) or m['mark'] in ('RU',): continue      # sheet purlins on the roof joists: checked locally (run_secondary)
        s = sec(P(g)) if g in PROF else sec(m['profile'])
        a, b = np.array(m['a']), np.array(m['b'])
        if m['role'] == 'chord' and OPTC:
            pts = [-1.90] + CHX + [29.20]; ids = []
            for p0, p1 in zip(pts[:-1], pts[1:]): ids += F.add([p0, a[1], a[2]], [p1, a[1], a[2]], s, [0, 0, 1], m['id'], nseg=1)
            bay = 30.80 / 12
            for i in ids: F.el[i].update(Lx=bay, Ly=bay / 2, Lb=bay / 2)
            EL[m['id']] += ids; lines[m['mark']] += ids
        elif m['role'] == 'chord':
            xs = [-1.90] + XS + [29.20]
            extra = [19.05, 21.35] if a[1] > 3 and a[2] < 5 else []          # rigid posts PV of the door-head bay land on the back bottom chord
            for x0, x1 in zip(xs[:-1], xs[1:]):
                pts = sorted({x0, (x0 + x1) / 2, x1} | {e for e in extra if x0 < e < x1}); ids = []
                for p0, p1 in zip(pts[:-1], pts[1:]): ids += F.add([p0, a[1], a[2]], [p1, a[1], a[2]], s, [0, 0, 1], m['id'], nseg=1)
                for i in ids: F.el[i].update(Lx=x1 - x0, Ly=(x1 - x0) / 2, Lb=(x1 - x0) / 2)      # joists at every node and mid-panel brace the chords
                EL[m['id']] += ids; lines[m['mark']] += ids
        elif m['role'] == 'door-head chord':                # rigid to the main posts (moment end plates), nodes at every post / band node
            xs = sorted({17.45, 18.90, 19.05, 20.35, 21.35, 21.80, 23.25}); ids = []
            for x0, x1 in zip(xs[:-1], xs[1:]): ids += F.add([x0, YB, ZIC], [x1, YB, ZIC], s, [0, 0, 1], m['id'], nseg=1)
            for i in ids: F.el[i].update(Lx=5.8, Ly=1.6, Lb=1.6)
            EL[m['id']] += ids
        elif m['role'] == 'hanger':                         # roof joist hanger under the back ring: welded at the top (fixed), joist pinned at its foot
            ids = F.add(a, b, s, [1, 0, 0], m['id'], nseg=1)
            for i in ids: F.el[i].update(Lx=2 * m['L'], Ly=2 * m['L'], Lb=m['L'])
            EL[m['id']] += ids
        elif m['role'] in ('cross beam', 'joist'):         # pinned both ends (fin plates to the chord web / hanger)
            if OPTC and m['role'] == 'cross beam' and a[0] < 0:
                ys = [YF, 1.625, 3.10, 4.65, 5.70, YB]; ids = []
                for y0, y1 in zip(ys[:-1], ys[1:]): ids += F.add([a[0], y0, a[2]], [a[0], y1, a[2]], s, [0, 0, 1], m['id'], nseg=1)
                F.el[ids[0]]['rel'] = (True, False); F.el[ids[-1]]['rel'] = (False, True)
            else: ids = F.add([a[0], YF, a[2]], [a[0], YB, b[2]], s, [0, 0, 1], m['id'], nseg=4, rel=(True, True))
            for i in ids: F.el[i].update(Lx=5.9, Ly=5.9 if m['mark'] in ('RJ', 'XT') else 1.0, Lb=2.95 if m['mark'] in ('RJ', 'XT') else 1.0)
            if m['role'] == 'joist': EL[m['id']] += ids; lines[m['mark']].append((a[0], ids)); continue
            EL[m['id']] += ids; lines['XB_end' if m['mark'] == 'XB' and a[0] in (-1.75, 29.05) else ('XT_end' if a[0] in (-1.75, 29.05) else m['mark'])] += ids
        elif m['role'] in ('post', 'diagonal'):
            d = b - a; v = np.cross(d, [0, 1, 0]); v = v / np.linalg.norm(v)
            if m['mark'] == 'AP': v = np.array([0, 1.0, 0])
            if m['role'] == 'post' and m['mark'] in ('PM', 'PS', 'PB', 'PV') and a[1] > 3:   # back post: nodes at the roof joist end (+ZRB) and the door-head chord (+ZIC)
                lo, hi = (a, b) if a[2] < b[2] else (b, a)
                cuts = sorted(z for z in ([ZRB] + ([ZIC] if not OPTC and any(abs(lo[0] - xi) < 0.01 for xi in (17.45, 23.25)) else [])) if lo[2] + 0.05 < z < hi[2] - 0.05)
                zs = [lo[2]] + cuts + [hi[2]]; ids = []
                for z0, z1 in zip(zs[:-1], zs[1:]): ids += F.add([lo[0], lo[1], z0], [lo[0], lo[1], z1], s, v, m['id'], nseg=1 if z1 - z0 < 1.0 else 2)
            else: ids = F.add(a, b, s, v, m['id'], nseg=2, rel=(True, True) if m['mark'] == 'AP' else None)
            for i in ids: F.el[i].update(Lx=m['L'], Ly=m['L'], Lb=m['L'])
            EL[m['id']] += ids
        elif m['role'] == 'brace':
            ids = F.add(a, b, s, [0, 0, 1], m['id'], nseg=1, rel=(True, True))
            for i in ids: F.el[i].update(Lx=m['L'] / 2, Ly=m['L'] / 2, Lb=m['L'], brace=True)
            EL[m['id']] += ids
        elif m['role'] in ('bracket', 'edge beam'):
            if m['role'] == 'edge beam':
                xs = AEX; ids = []
                for x0, x1 in zip(xs[:-1], xs[1:]): ids += F.add([x0, 8.05, a[2]], [x1, 8.05, a[2]], s, [0, 0, 1], m['id'])
            else: ids = F.add(a, b, s, [0, 0, 1], m['id'], nseg=2, rel=(True, True))
            for i in ids: F.el[i].update(Lx=2.0, Ly=2.0, Lb=2.0)
            EL[m['id']] += ids; lines[m['role'] + ('_top' if a[2] > 5 else '_bot')] += ids
        elif m['role'] == 'column':
            ids = F.add([a[0], a[1], 0.59], [a[0], a[1], ZB], s, [1, 0, 0], m['id'], nseg=2, rel=(False, True))   # cap plate to the chord: pinned
            for i in ids: F.el[i].update(Lx=2.8, Ly=2.8, Lb=2.8)
            EL[m['id']] += ids; F.support([a[0], a[1], 0.59], 'xyzZ')
    # floor diaphragm (RC topping): stiff pinned diagonals, not designed
    dia = dict(shape='PL', A=5000, Ix=1, Iy=1, J=1, kgm=0)
    for x0, x1 in zip(XM[:-1], XM[1:]):
        for p, q in (([x0, YF, ZB], [x1, YB, ZB]), ([x0, YB, ZB], [x1, YF, ZB])):
            for i in F.add(p, q, dia, [0, 0, 1], 'diaph', rel=(True, True)): F.el[i]['dummy'] = True
    F.support([PIERS[0], YF, ZB], 'xyz'); F.support([PIERS[1], YF, ZB], 'yz')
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
    regions = dict(L_all=lambda x: True, L_ends=lambda x: x < 9.85 or x > 17.45, L_mid=lambda x: 9.85 <= x <= 17.45)
    qLL = lambda x: Q['LL_meeting'] if x < 9.85 else (Q['LL_stair'] if x < 11.65 else Q['LL_office'])
    if OPTC:   # C: meeting room 16.22-29.05 (4.0); CEO rooms + back corridor 3.0 averaged [ASSUMED]; patterns = cantilevers vs span
        regions = dict(L_all=lambda x: True, L_ends=lambda x: x < PIERS[0] or x > PIERS[1], L_mid=lambda x: PIERS[0] <= x <= PIERS[1])
        qLL = lambda x: Q['LL_meeting'] if x > 16.2 else Q['LL_officeC']
    for mk, lvl in (('FJ', 'floor'), ('RJ', 'roof')):
        js = sorted(lines[mk], key=lambda t: t[0]); xsj = [-1.75] + [x for x, _ in js] + [29.05]
        for k, (x, ids) in enumerate(js):
            t = (xsj[k + 2] - xsj[k]) / 2
            if lvl == 'floor':
                line('D', ids, [0, 0, -(Q['floor_D'] + Q['floor_SDL']) * t])
                for c, f in regions.items():
                    if f(x): line(c, ids, [0, 0, -qLL(x) * t])
                for c in ('Wyp', 'Wym', 'Wx'): line(c, ids, [0, 0, Q['Cp_soffit'] * QW * t])
            else:
                line('D', ids, [0, 0, -Q['roof_D'] * t]); line('Lr', ids, [0, 0, -Q['roof_Lr'] * t])
                for c in ('Wyp', 'Wym', 'Wx'): line(c, ids, [0, 0, -Q['Cp_roof'] * QW * t])
        tend = (xsj[1] - xsj[0]) / 2 + 0.15                      # end ring beams take the first half bay + the 150 overhang
        endk = 'XB_end' if lvl == 'floor' else 'XT_end'
        if lvl == 'floor':
            line('D', lines[endk], [0, 0, -(Q['floor_D'] + Q['floor_SDL']) * tend])
            for c, f in regions.items():
                if c != 'L_mid': line(c, lines[endk], [0, 0, -(qLL(28.0) if OPTC else Q['LL_meeting']) * tend])
        else: line('D', lines[endk], [0, 0, -Q['roof_D'] * tend]); line('Lr', lines[endk], [0, 0, -Q['roof_Lr'] * tend])
    # facades
    for mk in ('TC1', 'BC1'): chord(mk, 'D', [0, 0, -Q['glass'] * 3.2 / 2])
    for mk in ('TC2', 'BC2'): chord(mk, 'D', [0, 0, -Q['panel'] * 3.6 / 2])
    line('D', lines['XB_end'] + lines['XT_end'], [0, 0, -Q['panel'] * 3.6 / 2])
    ww = QW * Q['Cp_wall'] * 4.4 / 2
    chord('TC1', 'Wyp', [0, ww, 0]); chord('BC1', 'Wyp', [0, ww, 0])
    chord('TC2', 'Wym', [0, -ww, 0]); chord('BC2', 'Wym', [0, -ww, 0])
    line('Wx', lines['XB_end'][:4] + lines['XT_end'][:4], [ww, 0, 0])
    # annex
    line('D', lines['bracket_bot'], [0, 0, -Q['annex_D'] * ATRIB]); line('L_all', lines['bracket_bot'], [0, 0, -Q['annex_L'] * ATRIB])
    line('L_mid' if OPTC else 'L_ends', lines['bracket_bot'], [0, 0, -Q['annex_L'] * ATRIB])
    line('D', lines['bracket_top'], [0, 0, -Q['roof_D'] * ATRIB]); line('Lr', lines['bracket_top'], [0, 0, -Q['roof_Lr'] * ATRIB])
    if OPTC:   # stair landings hung on the bar: U-stair 2F landing on BC2 (x 13.65 / 16.15), spiral landing on the south XB (y 4.65 / 5.70)
        Aland = (16.15 - 13.65) * (7.575 - 6.05); Afl = 2.52 * 1.275
        for p, a_ in (([13.65, YB, ZB], Aland / 4 + Afl / 4), ([16.15, YB, ZB], Aland / 4), ([-1.75, 4.65, ZB], 0.93), ([-1.75, 5.70, ZB], 0.47)):
            pt('D', p, [0, 0, -Q['stair_D'] * 1.5 * a_ - (1.9 if p[1] == 4.65 else 0)])
            for c in ('L_all', 'L_mid' if p[0] > 0 else 'L_ends'): pt(c, p, [0, 0, -Q['LL_stair'] * a_])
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
            dcheck(f'bar sway at roof (H 7.0) {cn}', ['C12', 'C4', 'V-F', 'PM-B'], top, 7.0 / 300, cn); continue
        Lf = round(PIERS[0] + 1.75, 2); Lb_ = 2.567 if OPTC else 11.60; xmid = 13.65 if OPTC else 14.55; Ls = round(PIERS[1] - PIERS[0], 2)
        for x, Lc in ((-1.75, Lf), (29.05, Lf)):
            dcheck(f'front cantilever tip x {x} (L {Lc}) {cn}', ['RING', 'DG-F', 'V-F'], u[nd([x, YF, ZB])][2], 2 * Lc / (360 if live else 240), cn)
        for x, Lc in ((-1.75, Lb_), (29.05, Lb_)):
            dcheck(f'back cantilever tip x {x} (L {Lc}) {cn}', ['RING', 'DG-B', 'PS-B', 'PV', 'IC', 'PM-B'], u[nd([x, YB, ZB])][2], 2 * Lc / (360 if live else 240), cn)
        mid = u[nd([xmid, YF, ZB])][2] - (u[nd([PIERS[0], YF, ZB])][2] + u[nd([PIERS[1], YF, ZB])][2]) / 2
        dcheck(f'front span {Ls} mid {cn}', ['RING', 'DG-F'], mid, Ls / (360 if live else 240), cn)
        mid = u[nd([13.65 if OPTC else 11.65, YB, ZB])][2] - (u[nd([9.85, YB, ZB])][2] + u[nd([17.45, YB, ZB])][2]) / 2
        dcheck(f'back span 7.60 mid {cn}', ['RING'], mid, 7.6 / (360 if live else 240), cn)
        for mk, zz, zb in (('FJ', ZB, ZB), ('RJ', ZT, ZRB)):
            worst = 0
            for x, ids in lines[mk]:
                worst = max(worst, abs(u[nd([x, 3.10, (zz + zb) / 2])][2] - (u[nd([x, YF, zz])][2] + u[nd([x, YB, zb])][2]) / 2))
            dcheck(f'{"floor" if mk == "FJ" else "roof"} joist 5.90 mid {cn}', [mk], worst, 5.9 / (360 if live and mk == 'FJ' else 240), cn)
        tip = max(abs(u[nd([x, 8.05, ZB])][2] - u[nd([x, YB, ZB])][2]) for x in AX)
        dcheck(f'annex bracket tip (L 2.0) {cn}', ['AD'], tip, 2 * 2.0 / (360 if live else 240), cn)
    # reactions for connection / foundation design
    reac = {}
    for cn, fac in list(COMBOS.items()) + list(SERV.items()):
        Rr = sum(sol[c][2] * k for c, k in fac.items())
        for p, nm in [([PIERS[0], YF, ZB], 'pier 3/A'), ([PIERS[1], YF, ZB], 'pier 11/A' if OPTC else 'pier 10/A')] + [([m['a'][0], m['a'][1], 0.59], f"{m['mark']} {m['grid']}") for m in M if m['mark'] in ('C1', 'C4')]:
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


def frame2d(elems, supports, cases, combos, plane='xz'):
    """elems: list of dict(tag, a, b, s, rel, nseg, Lx, Ly, Lb, v). cases: name -> list of (tag, w_global_vec, 'proj'|'len') or ('pt', p, f).
    Returns (F, ids_by_tag, solutions, factored forces by combo)."""
    F = Frame(); ids = collections.defaultdict(list)
    for e in elems:
        for i in F.add(e['a'], e['b'], e['s'], e.get('v', [0, 0, 1]), e['tag'], nseg=e.get('nseg', 6), rel=e.get('rel')): F.el[i].update(Lx=e['Lx'], Ly=e['Ly'], Lb=e['Lb'], mid=e.get('mid')); ids[e['tag']].append(i)
    for p, d in supports: F.support(p, d)
    lock = 'yXZ' if plane == 'xz' else 'xYZ'
    for n in range(len(F.X)): F.fix[n] = ''.join(sorted(set(F.fix.get(n, '') + lock)))
    sol = {}
    for c, lst in cases.items():
        L = collections.defaultdict(lambda: np.zeros(6))
        for item in lst:
            if item[0] == 'pt': L[F.node(item[1])][:3] += np.asarray(item[2]); continue
            tag, w, mode = item
            for i in ids[tag]:
                e = F.el[i]; pa, pb = F.X[e['n'][0]], F.X[e['n'][1]]
                Ln = abs(pb[0] - pa[0]) if mode == 'proj' else np.linalg.norm(pb - pa)
                for n in e['n']: L[n][:3] += np.asarray(w) * Ln / 2
        sol[c] = F.solve(dict(L))
    fac = {cn: sum(sol[c][1] * k for c, k in f.items()) for cn, f in combos.items()}
    return F, ids, sol, fac
def check_frame(F, ids, fac, tag_to_members, brace_tags=()):
    for cn, f in fac.items():
        for tag, mids in tag_to_members.items():
            for i in ids[tag]:
                e = F.el[i]; fa = f[i]
                for mid in mids:
                    if tag in brace_tags:
                        sB = e['s']; cap = capacities(sB, e['Lx'], e['Ly'], e['Lb'])
                        N = fa[6]; u = max(N, 0) / cap['Pt'] + max(-N, 0) / cap['Pc']; rec(mid, u, 'D2/E3 axial (pinned brace)', cn, N=N)
                    else: check_beam(mid, e['s'], cn, fa[6], max(abs(fa[5]), abs(fa[11])), 0, max(abs(fa[1]), abs(fa[7])), e['Lx'], e['Ly'], e['Lb'])

def run_secondary():
    out = {}
    # ---------------- floor and roof joists (top flange braced by deck / roof sheet)

    # ---------------- common roof: (a) portal frames at the 4 post lines (rafters rigid to the clerestory posts, knee brace
    # triangle at each post head, posts pinned on G1, thrust to the wing RC roofs F4); (b) simple kinked rafters at the 3 frames without posts
    trib = 4.80; sR = sec(P('RF-P')); sP = sec(P('CP')); sK = sec(P('KN'))
    xl, xr, xm, ze, zr, zb = 9.94, 17.36, 13.65, 7.03, 7.36, 4.19
    zk = lambda x: ze + (zr - ze) * (1 - abs(x - xm) / (xm - xl))
    el = [dict(tag='postL', a=[xl, 0, zb], b=[xl, 0, 6.10], s=sP, rel=(True, False), Lx=ze - zb, Ly=ze - zb, Lb=ze - zb, v=[1, 0, 0], nseg=4),
          dict(tag='postL', a=[xl, 0, 6.10], b=[xl, 0, ze], s=sP, Lx=ze - zb, Ly=ze - zb, Lb=ze - zb, v=[1, 0, 0], nseg=2),
          dict(tag='postR', a=[xr, 0, zb], b=[xr, 0, 6.10], s=sP, rel=(True, False), Lx=ze - zb, Ly=ze - zb, Lb=ze - zb, v=[1, 0, 0], nseg=4),
          dict(tag='postR', a=[xr, 0, 6.10], b=[xr, 0, ze], s=sP, Lx=ze - zb, Ly=ze - zb, Lb=ze - zb, v=[1, 0, 0], nseg=2),
          dict(tag='rafL', a=[xl, 0, ze], b=[xm, 0, zr], s=sR, Lx=3.72, Ly=1.12, Lb=1.12, nseg=8), dict(tag='rafR', a=[xm, 0, zr], b=[xr, 0, ze], s=sR, Lx=3.72, Ly=1.12, Lb=1.12, nseg=8),
          dict(tag='knL', a=[xl, 0, 6.10], b=[xl + 1.0, 0, zk(xl + 1.0)], s=sK, rel=(True, True), Lx=1.37, Ly=1.37, Lb=1.37, nseg=1),
          dict(tag='knR', a=[xr, 0, 6.10], b=[xr - 1.0, 0, zk(xr - 1.0)], s=sK, rel=(True, True), Lx=1.37, Ly=1.37, Lb=1.37, nseg=1)]
    # rafter nodes must meet the knee brace tops: add the knee points as rafter nodes (nseg 8 over 3.72: 0.465 grid -> force node)
    el[4:6] = [dict(tag='rafL', a=[xl, 0, ze], b=[xl + 1.0, 0, zk(xl + 1.0)], s=sR, Lx=3.72, Ly=1.12, Lb=1.12, nseg=2), dict(tag='rafL', a=[xl + 1.0, 0, zk(xl + 1.0)], b=[xm, 0, zr], s=sR, Lx=3.72, Ly=1.12, Lb=1.12, nseg=6),
               dict(tag='rafR', a=[xm, 0, zr], b=[xr - 1.0, 0, zk(xr - 1.0)], s=sR, Lx=3.72, Ly=1.12, Lb=1.12, nseg=6), dict(tag='rafR', a=[xr - 1.0, 0, zk(xr - 1.0)], b=[xr, 0, ze], s=sR, Lx=3.72, Ly=1.12, Lb=1.12, nseg=2)]
    swR = sR['kgm'] * G; qD = Q['cr_roof_D'] * trib; qL = Q['roof_Lr'] * trib; qW = -Q['Cp_roof'] * QW * trib
    hw = 0.655 * trib * 0.8 / 1.3; lw = 0.655 * trib * 0.5 / 1.3          # lateral wind on posts (windward 0.8, leeward 0.5 of q Ce)
    cases = {'D': [('rafL', [0, 0, -qD], 'proj'), ('rafR', [0, 0, -qD], 'proj'), ('rafL', [0, 0, -swR], 'len'), ('rafR', [0, 0, -swR], 'len'),
                   ('postL', [0, 0, -sP['kgm'] * G - Q['cr_louver'] * trib / 2.84 * 0], 'len'), ('postR', [0, 0, -sP['kgm'] * G], 'len')],
             'Lr': [('rafL', [0, 0, -qL], 'proj'), ('rafR', [0, 0, -qL], 'proj')],
             'Wu': [('rafL', [0, 0, qW], 'proj'), ('rafR', [0, 0, qW], 'proj'), ('postL', [hw, 0, 0], 'len'), ('postR', [lw, 0, 0], 'len')]}
    combos = {'1.4D': {'D': 1.4}, '1.2D+1.6Lr': {'D': 1.2, 'Lr': 1.6}, '1.2D+1.0W+0.5Lr': {'D': 1.2, 'Wu': 1.0, 'Lr': 0.5}, '0.9D+1.0W': {'D': 0.9, 'Wu': 1.0}}
    Fp, idp, solp, facp = frame2d(el, [([xl, 0, zb], 'xz'), ([xr, 0, zb], 'xz')], cases, combos)
    mp = lambda mk, cond=lambda m: True: [m['id'] for m in M if m['mark'] == mk and cond(m)]
    check_frame(Fp, idp, facp, {'rafL': mp('RF', lambda m: m.get('portal')), 'rafR': mp('RF', lambda m: m.get('portal')),
                                'postL': mp('CP', lambda m: abs(m['a'][0] - 13.65) > 1), 'postR': mp('CP', lambda m: abs(m['a'][0] - 13.65) > 1),
                                'knL': mp('KN'), 'knR': mp('KN')}, brace_tags=('knL', 'knR'))
    us = solp['D'][0] + solp['Lr'][0]
    dcheck('portal rafter ridge (span 7.42)', ['RF-P', 'KN', 'CP'], us[Fp.node([xm, 0, zr])][2], 7.42 / 240, 'S D+Lr')
    dcheck('portal sway at eaves (H 2.84)', ['CP', 'RF-P', 'KN'], solp['Wu'][0][Fp.node([xl, 0, ze])][0] * 0.7, 2.84 / 150, 'S 0.7W')
    Rv = {cn: max(abs(float(sum(solp[c][2][Fp.node([x, 0, zb])][2] * k for c, k in combos[cn].items()))) for x in (xl, xr)) for cn in combos}
    Rh = {cn: max(abs(float(sum(solp[c][2][Fp.node([x, 0, zb])][0] * k for c, k in combos[cn].items()))) for x in (xl, xr)) for cn in combos}
    Mk = max(abs(f[i][s_]) for f in facp.values() for t in ('rafL', 'rafR') for i in idp[t] for s_ in (5, 11))
    out['portal'] = dict(Rv=Rv, Rh=Rh, M_knee=round(float(Mk), 1), Nk=round(float(max(abs(f[i][6]) for f in facp.values() for t in ('knL', 'knR') for i in idp[t])), 1))
    # (b) simple kinked rafters (frames at y 6.25, 28.33, 33.13): pin + roller on the eave beams
    s = sec(P('RF-S')); sw = s['kgm'] * G
    pts = [[9.79, 0, 7.02], [13.65, 0, 7.36], [17.51, 0, 7.02]]
    el = [dict(tag='r', a=pts[0], b=pts[1], s=s, Lx=3.88, Ly=1.12, Lb=1.12), dict(tag='r', a=pts[1], b=pts[2], s=s, Lx=3.88, Ly=1.12, Lb=1.12)]
    cases = {'D': [('r', [0, 0, -Q['cr_roof_D'] * trib], 'proj'), ('r', [0, 0, -sw], 'len')], 'Lr': [('r', [0, 0, -Q['roof_Lr'] * trib], 'proj')], 'W': [('r', [0, 0, -Q['Cp_roof'] * QW * trib], 'proj')]}
    rcomb = {'1.4D': {'D': 1.4}, '1.2D+1.6Lr': {'D': 1.2, 'Lr': 1.6}, '0.9D+W': {'D': 0.9, 'W': 1.0}}
    Fr, idr, solr, facr = frame2d(el, [(pts[0], 'xz'), (pts[2], 'z')], cases, rcomb)
    for cn, f in facr.items():
        for i in idr['r']:
            fa = f[i]
            for mid in mp('RF', lambda m: not m.get('portal')): check_beam(mid, s, cn, fa[6], max(abs(fa[5]), abs(fa[11])), 0, max(abs(fa[1]), abs(fa[7])), 3.88, 1.1, 3.88 if cn.startswith('0.9') else 1.12)
    rf_react = {cn: float(sum(solr[c][2][Fr.node(pts[0])][2] * k for c, k in f.items())) for cn, f in rcomb.items()}
    dcheck('simple rafter ridge (L 7.72)', ['RF-S'], solr['D'][0][Fr.node(pts[1])][2] + solr['Lr'][0][Fr.node(pts[1])][2], 7.72 / 240, 'S D+Lr')
    # ---------------- bar roof (rev E6): purlins RU on the 5 deg joists, continuous (span 1.45, spacing 1.25, checked simply supported)
    for m in M:
        if m['mark'] == 'RU':
            ss_beam(m['id'], sec(P('RU')), 1.45, Q['roof_D'] * 1.25, 0, Q['roof_Lr'] * 1.25, wW=-Q['Cp_roof'] * QW * 1.25, Lb_top=0, Lb_unb=1.45,
                    limL=180, limT=180, name='bar roof purlin RU', groups=['RU'])
    # ---------------- purlins (span 4.80, spacing 1.12; uplift: inner flange unbraced, sag rod at mid)
    for m in M:
        if m['mark'] == 'PU':
            ss_beam(m['id'], sec(P('PU')), 4.80, Q['cr_roof_D'] * 0.6 * 1.12, 0, Q['roof_Lr'] * 1.12, wW=-Q['Cp_roof'] * QW * 1.12, Lb_top=0, Lb_unb=2.4,
                    limL=180, limT=180, name='purlin PU', groups=['PU'])
    for m in M:
        if m['mark'] == 'TR': ss_beam(m['id'], sec(P('TR')), m['L'], 0.3, 0, 0.5 * 1.0, name='trimmer TR', groups=['TR'], limL=180, limT=180)
    # ---------------- eave beams: continuous on the bar chord (y 6.06), brackets at the portal post heads (10.48 / 14.82 / 19.18 / 23.52) and end columns EC (33.00)
    s = sec(P('EB')); sw = s['kgm'] * G
    wD = rf_react['1.4D'] / 1.4 / trib; wLr = (rf_react['1.2D+1.6Lr'] - 1.2 * wD * trib) / 1.6 / trib; wW = (rf_react['0.9D+W'] - 0.9 * wD * trib) / trib
    wD += 0.2  # gutter + fascia
    F = Frame(); ys = [6.06, 10.48, 14.82, 19.18, 23.52, 33.00, 33.18]; ids = []
    for a, b in zip(ys[:-1], ys[1:]): ids += F.add([0, a, 0], [0, b, 0], s, [0, 0, 1], 'eb', nseg=6)
    for y in ys[:-1]: F.support([0, y, 0], 'xyzY' if y == 6.06 else 'xz')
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
        eb_react[cn] = max(abs(float(sum(cs[c][2][F.node([0, y, 0])][2] * k for c, k in fac.items()))) for y in ys[-2:-1])
        eb_react[cn + ' post'] = max(abs(float(sum(cs[c][2][F.node([0, y, 0])][2] * k for c, k in fac.items()))) for y in ys[1:-3])      # posts on G1 span
        eb_react[cn + ' post F'] = abs(float(sum(cs[c][2][F.node([0, 23.52, 0])][2] * k for c, k in fac.items())))                         # last post, over column C3
    us = cs['D'][0] + cs['Lr'][0]
    span_def = max(abs(us[F.node([0, (a + b) / 2, 0])][2]) if F.idx.get(tuple(np.round(np.array([0, (a + b) / 2, 0]) / F.tol).astype(int))) is not None else 0 for a, b in zip(ys[-3:-2], ys[-2:-1]))
    dcheck('eave beam end span (L 9.48)', ['EB'], span_def, 9.48 / 240, 'S D+Lr')
    out['eave_beam_reactions'] = {k: round(v, 1) for k, v in eb_react.items()}
    # ---------------- end columns EC (y 33.00): pinned base, braced at the top by the roof bracing XR, K = 1.0; wind on the column width
    s = sec(P('EC'))
    for m in M:
        if m['mark'] == 'EC':
            L = m['L']; ww = 0.655 * 1.3 * 0.30
            for cn, N, Mx in (('1.2D+1.6Lr', -eb_react['1.2D+1.6Lr'], 0), ('1.2D+1.0W+0.5Lr', -eb_react['1.4D'] / 1.4 * 1.2, ww * L * L / 8), ('0.9D+1.0W', eb_react['0.9D+W'], ww * L * L / 8)):
                check_beam(m['id'], s, cn, N, Mx, 0, ww * L / 2, L, L, L)
    # ---------------- portal posts CP: eave beam reaction on a bracket 0.35 m outside the post face (added to the portal forces, conservative sum)
    sP = sec(P('CP'))
    for m in M:
        if m['mark'] == 'CP' and abs(m['a'][0] - 13.65) > 1:
            Rb = eb_react['1.2D+1.6Lr post F' if m['a'][1] > 23 else '1.2D+1.6Lr post']; Nf = max(abs(f[i][6]) for f in facp.values() for t in ('postL',) for i in idp[t]); Mf = max(abs(f[i][s_]) for f in facp.values() for t in ('postL',) for i in idp[t] for s_ in (5, 11))
            check_beam(m['id'], sP, '1.2D+1.6Lr (+EB bracket)', -(Nf + Rb), Mf + Rb * 0.35, 0, Rb, m['L'], m['L'], m['L'])
    # ---------------- clerestory posts, sill, braces, back beam B4, girders G1, C2/C3 columns
    for m in M:
        if m['mark'] == 'CP' and abs(m['a'][0] - 13.65) < 1:
            ss_beam(m['id'], sec(P('CP-R')), m['L'], 0, 0, 0, wW=0.655 * 4.35, Lb_unb=m['L'], name='gable ridge post CP-R (wind)', groups=['CP-R'], limT=180, limL=180)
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
                pv = dict(out['portal']['Rv']); er = out['eave_beam_reactions']            # + eave beam bracket reaction down the posts (smeared, conservative)
                pv['1.4D'] += er['1.4D post']; pv['1.2D+1.6Lr'] += er['1.2D+1.6Lr post']
                wDp = pv['1.4D'] / 1.4 / 4.35; wLp = max(0, (pv['1.2D+1.6Lr'] - 1.2 * wDp * 4.35) / 1.6 / 4.35)
                ss_beam(m['id'], sec(P('G1')), sp, Q['cr_louver'] * 2.6 + 0.4 + 0.3 + wDp, 0, wLp, Lb_top=sp / 2, name='girder G1 (portal post reactions)', groups=['G1'])
        if m['mark'] in ('C2', 'C3'):
            s = sec(P('C12') if m['mark'] == 'C2' else P('C3')); pv = out['portal']['Rv']; er = out['eave_beam_reactions']
            N = -((sec(P('G1'))['kgm'] * G + 2.0) * 1.2 * 8.7 + pv['1.2D+1.6Lr'] * 2 + (er['1.2D+1.6Lr post F'] if m['mark'] == 'C3' else 0))   # G1 + 2 portal posts + last eave bracket
            check_beam(m['id'], s, '1.2D+1.6Lr', N, 0, 0, 0, 2.6, 2.6, 2.6)
    # ---------------- carports (redesign): one column line, cantilever frame beam + knee brace, purlins 4 x 5.80 continuous
    sC, sF, sKk, sPu = sec(P('KC')), sec(P('KF')), sec(P('KK')), sec(P('KP'))
    xb, xc, xf = -0.44, -2.00, -6.48; xk = xc - 1.60; trib = 5.80
    zz = lambda x: 2.41 + abs(x - xb) * 0.54 / 6.04 - 0.10
    el = [dict(tag='col', a=[xc, 0, 0], b=[xc, 0, 1.95], s=sC, Lx=2 * zz(xc), Ly=2 * zz(xc), Lb=zz(xc), v=[1, 0, 0], nseg=3),
          dict(tag='col', a=[xc, 0, 1.95], b=[xc, 0, zz(xc)], s=sC, Lx=2 * zz(xc), Ly=2 * zz(xc), Lb=zz(xc), v=[1, 0, 0], nseg=2),
          dict(tag='bk', a=[xb, 0, zz(xb)], b=[xc, 0, zz(xc)], s=sF, Lx=1.56, Ly=1.21, Lb=1.56, nseg=3),
          dict(tag='cb', a=[xc, 0, zz(xc)], b=[xk, 0, zz(xk)], s=sF, Lx=1.6, Ly=1.21, Lb=1.6, nseg=3),
          dict(tag='cb', a=[xk, 0, zz(xk)], b=[xf, 0, zz(xf)], s=sF, Lx=2.88, Ly=1.21, Lb=2.88, nseg=6),
          dict(tag='kk', a=[xc, 0, 1.95], b=[xk, 0, zz(xk)], s=sKk, rel=(True, True), Lx=1.7, Ly=1.7, Lb=1.7, nseg=1)]
    qD = (Q['cp_roof_D'] + 6 * sPu['kgm'] * G / 6.04) * trib; qL = Q['roof_Lr'] * trib; qW = Q['Cn_canopy'] * QW * trib
    Hf = 0.655 * 0.6 * trib
    cases = {'D': [(t, [0, 0, -qD], 'proj') for t in ('bk', 'cb')] + [(t, [0, 0, -sF['kgm'] * G], 'len') for t in ('bk', 'cb')] + [('col', [0, 0, -sC['kgm'] * G], 'len')],
             'Lr': [(t, [0, 0, -qL], 'proj') for t in ('bk', 'cb')], 'Wd': [(t, [0, 0, -qW], 'proj') for t in ('bk', 'cb')] + [('pt', [xf, 0, zz(xf)], [Hf, 0, 0])],
             'Wu': [(t, [0, 0, qW], 'proj') for t in ('bk', 'cb')] + [('pt', [xf, 0, zz(xf)], [-Hf, 0, 0])]}
    ccomb = {'1.4D': {'D': 1.4}, '1.2D+1.6Lr': {'D': 1.2, 'Lr': 1.6}, '1.2D+W(down)+0.5Lr': {'D': 1.2, 'Wd': 1.0, 'Lr': 0.5}, '0.9D+W(up)': {'D': 0.9, 'Wu': 1.0}}
    Fc, idc, solc, facc = frame2d(el, [([xc, 0, 0], 'xzY')], cases, ccomb)
    check_frame(Fc, idc, facc, {'col': mp('KC'), 'bk': mp('KF'), 'cb': mp('KF'), 'kk': mp('KK')}, brace_tags=('kk',))
    for cn, U_ in (('S D+Lr', solc['D'][0] + solc['Lr'][0]), ('S Lr', solc['Lr'][0])):
        tip = U_[Fc.node([xf, 0, zz(xf)])][2]
        dcheck(f'carport cantilever tip (L {abs(xf - xc):.2f}) {cn}', ['KF', 'KK', 'KC'], tip, 2 * abs(xf - xc) / 180, cn)
    dcheck('carport sway at beam (H 2.4) 0.7W', ['KC'], solc['Wd'][0][Fc.node([xc, 0, zz(xc)])][0] * 0.7, zz(xc) / 150, 'S 0.7W')
    base = {cn: [float(v) for v in sum(solc[c][2][Fc.node([xc, 0, 0])] * k for c, k in f.items())] for cn, f in ccomb.items()}
    Mtop = max(abs(f[i][s_]) for f in facc.values() for i in idc['col'][-1:] for s_ in (5, 11))
    out['carport'] = dict(base=base, M_col_top=round(float(Mtop), 1), N_brace=round(float(max(abs(f[i][6]) for f in facc.values() for i in idc['kk'])), 1))
    for m in M:                       # purlins: 4 continuous spans 5.80 @ 1.21: M = 0.107 wL2, end-span defl 0.0065 wL4/EI
        if m['mark'] != 'KP': continue
        s = sPu; sw = s['kgm'] * G; sp = 1.21; Lp = 5.80
        for cn, wu, Lb in (('1.2D+1.6Lr', 1.2 * (Q['cp_roof_D'] * sp + sw) + 1.6 * Q['roof_Lr'] * sp, 0), ('1.2D+W(down)', 1.2 * (Q['cp_roof_D'] * sp + sw) + Q['Cn_canopy'] * QW * sp, 0),
                           ('0.9D+W(up)', -0.9 * (Q['cp_roof_D'] * sp + sw) + Q['Cn_canopy'] * QW * sp, Lp / 2)):
            check_beam(m['id'], s, cn, 0, 0.107 * abs(wu) * Lp ** 2, 0, 0.6 * abs(wu) * Lp, Lp, Lp, Lb)
        d = 0.0065 * (Q['cp_roof_D'] * sp + sw + Q['roof_Lr'] * sp) * Lp ** 4 / (E * s['Ix'] * 1e-12)
        dcheck('carport purlin (4 spans 5.80)', ['KP'], d, Lp / 180, 'S D+Lr'); break
    for m in M:
        if m['mark'] == 'KP' and m['id'] not in R:
            src = next(x for x in M if x['mark'] == 'KP' and x['id'] in R); R[m['id']] = dict(R[src['id']])
    if OPTC:
        stairs_c(out); return out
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

def stairs_c(out):
    """Option C: U stair (2 flights x 9 risers, stringers C-section, mid landing frame on 4 posts, 2F landing hung on BC2)
    and spiral (centre column + outer helical plate stringer = the band wall, tread carriers between them, landing on the bar end frame)."""
    mp = lambda mk: [m for m in M if m['mark'] == mk]
    def chk(m, s, cases, L, Lb, name, groups, wsl=None, cant=False, Pmid=0.0):
        """cases: list of (combo, w kN/m factored, P factored at mid). Simple span (or cantilever)."""
        for cn, w, P_ in cases:
            if cant: Mu, Vu = w * L * L / 2 + P_ * L, w * L + P_
            else: Mu, Vu = w * L * L / 8 + P_ * L / 4, w * L / 2 + P_ / 2
            check_beam(m['id'], s, cn, 0, Mu, 0, Vu, L, L, Lb)
        if wsl:
            wS, PS_ = wsl; I = s['Ix'] * 1e-12
            d = (wS * L ** 4 / (8 * E * I) + PS_ * L ** 3 / (3 * E * I)) if cant else (5 * wS * L ** 4 / (384 * E * I) + PS_ * L ** 3 / (48 * E * I))
            dcheck(f'{name} (L {L:.2f}, D+L)', groups, d, (2 * L if cant else L) / 240, 'S D+L')
    qD, qL = Q['stair_D'] * 1.5, Q['LL_stair']           # landing / flight finish + structure 1.5 kPa [ASSUMED]
    # stringers: horizontal 2.52, slope 2.96, half of the 1.275 flight + guard 0.3 kN/m
    s = sec(P('MS')); sw = s['kgm'] * G; t = 1.275 / 2; Ls = math.hypot(2.52, 1.55)
    wD = qD * t + 0.3 + sw; wL = qL * t
    for m in mp('MS'): chk(m, s, [('1.4D', 1.4 * wD, 0), ('1.2D+1.6L', 1.2 * wD + 1.6 * wL, 0)], Ls, 0.28, 'U stair stringer', ['MS'], wsl=(wD + wL, 0))
    Rs = {cn: f * Ls / 2 for cn, f in (('1.4D', 1.4 * wD), ('1.2D+1.6L', 1.2 * wD + 1.6 * wL))}; RsS = (wD + wL) * Ls / 2
    s = sec(P('ML')); sw = s['kgm'] * G
    for m in mp('ML'):
        a, b = m['a'], m['b']; L = m['L']
        if abs(a[0] - b[0]) < 0.01 and a[2] < 3:       # mid landing edge beam at XL: 2 stringer reactions near mid + landing strip 0.54
            w = qD * 0.54 + sw; wl = qL * 0.54
            chk(m, s, [('1.4D', 1.4 * w, 2 * Rs['1.4D']), ('1.2D+1.6L', 1.2 * w + 1.6 * wl, 2 * Rs['1.2D+1.6L'])], 2.39, 2.39, 'U stair mid landing edge beam', ['ML'], wsl=(w + wl, 2 * RsS))
        elif a[2] < 3:                                 # mid landing side beams 1.08
            w = qD * 1.275 + sw + 0.3; wl = qL * 1.275
            chk(m, s, [('1.4D', 1.4 * w, 0), ('1.2D+1.6L', 1.2 * w + 1.6 * wl, 0)], L, L, 'U stair mid landing side beam', ['ML'], wsl=(w + wl, 0))
        elif abs(a[0] - SX1C) < 0.01 and abs(b[0] - SX1C) < 0.01:      # 2F arrival beam 1.525: 2 stringer reactions + landing trib 1.25
            w = qD * 1.25 + sw; wl = qL * 1.25
            chk(m, s, [('1.4D', 1.4 * w, 2 * Rs['1.4D']), ('1.2D+1.6L', 1.2 * w + 1.6 * wl, 2 * Rs['1.2D+1.6L'])], L, L, 'U stair 2F arrival beam', ['ML'], wsl=(w + wl, 2 * RsS))
        else:                                          # 2F landing edge / end beams: trib 0.76 / 1.25 + guard
            tr = 0.76 if abs(a[1] - b[1]) < 0.01 else 1.25; w = qD * tr + sw + 0.3; wl = qL * tr
            chk(m, s, [('1.4D', 1.4 * w, 0), ('1.2D+1.6L', 1.2 * w + 1.6 * wl, 0)], L, L, 'U stair 2F landing beam', ['ML'], wsl=(w + wl, 0))
    s = sec(P('MP')); Pmax = (1.2 * qD + 1.6 * qL) * (1.275 * 1.08 / 2 + 1.25 * 1.525 / 2) + Rs['1.2D+1.6L'] * 2
    for m in mp('MP'): check_beam(m['id'], s, '1.2D+1.6L', -Pmax, 0, 0, 0, m['L'], m['L'], m['L'])
    out['stair_C'] = dict(stringer_R_kN=round(Rs['1.2D+1.6L'], 1), post_Pu_kN=round(Pmax, 1))
    # ---------------- spiral
    sT = sec(P('ST')); Lt = 1.18; bt = 2 * math.pi * 1.30 / 20; wD = 0.6 * bt + sT['kgm'] * G; wL = Q['LL_stair'] * bt
    for m in mp('ST'): chk(m, sT, [('1.4D', 1.4 * wD, 0), ('1.2D+1.6L', 1.2 * wD + 1.6 * wL, 1.6 * 1.3)], Lt, 0.3, 'spiral tread carrier', ['ST'], wsl=(wD + wL, 0))
    so = sec(P('SO')); t1, h1 = so['t'], so['B']; Lh = 2 * math.pi * 1.30; amp = 1.3          # helix torsion coupling [ASSUMED]
    a_ = (1.30 ** 2 - 0.11 ** 2) / (2 * 1.30) * 0.55                                        # tread area per m of stringer x share to the stringer
    wSD = 0.6 * a_ + t1 * h1 * 1e-6 * 78.5; wSL = Q['LL_stair'] * a_
    Sx = t1 * h1 ** 2 / 6 * 1e-9; I = t1 * h1 ** 3 / 12 * 1e-12
    Mu = amp * (1.2 * wSD + 1.6 * wSL) * Lh ** 2 / 8; Vu = (1.2 * wSD + 1.6 * wSL) * Lh / 2; Vc = 0.9 * 0.6 * FY * t1 * h1 * 1e-6 * 0.5   # web shear, slender plate: 0.5 Cv [ASSUMED]
    for m in mp('SO'): rec(m['id'], max(Mu / (0.9 * FY * Sx), Vu / Vc), 'F11 plate flexure elastic (helical beam x1.3) / shear', '1.2D+1.6L', Mx=Mu, V=Vu)
    dcheck('spiral helical stringer (arc 8.17)', ['SO'], 5 * amp * (wSD + wSL) * Lh ** 4 / (384 * E * I), Lh / 360, 'S D+L')
    sc = sec(P('SC')); Aspi = math.pi * (1.30 ** 2 - 0.11 ** 2)
    Nc = (1.2 * 0.6 + 1.6 * Q['LL_stair']) * Aspi * 0.45 + 1.2 * sc['kgm'] * G * 4.8 + (1.2 * qD + 1.6 * qL) * 1.86 / 4
    Mc = 1.6 * Q['LL_stair'] * Aspi / 2 * 0.45 * 0.55 * 0.5       # half the turn loaded, lever 0.55, shared with the stringer [ASSUMED]
    for m in mp('SC'): check_beam(m['id'], sc, '1.2D+1.6L (half turn loaded)', -Nc, Mc, 0, Mc / 2.0, 4.8, 4.8, 4.8)
    sl = sec(P('SL')); sw = sl['kgm'] * G; g_ = 1.1 * 0.63                                     # solid guard plate 8 mm, 1.1 high
    m1, m2, m3 = mp('SL')
    w1 = qD * 0.55 + sw; chk(m1, sl, [('1.2D+1.6L', 1.2 * w1 + 1.6 * qL * 0.55, 0)], 1.55, 1.55, 'spiral landing beam', ['SL'], wsl=(w1 + qL * 0.55, 0))
    w3 = qD * 0.6 + sw + g_; R3 = (1.2 * w3 + 1.6 * qL * 0.6) * 1.02 / 2
    chk(m3, sl, [('1.2D+1.6L', 1.2 * w3 + 1.6 * qL * 0.6, 0)], 1.02, 1.02, 'spiral landing edge beam', ['SL'], wsl=(w3 + qL * 0.6, 0))
    w2 = qD * 0.55 + sw + g_; chk(m2, sl, [('1.2D+1.6L', 1.2 * w2 + 1.6 * qL * 0.55, R3)], 1.60, 1.60, 'spiral landing cantilever', ['SL'], wsl=(w2 + qL * 0.55, R3 / 1.45), cant=True)
    out['spiral_C'] = dict(column_Nu_kN=round(Nc, 1), column_Mu_kNm=round(Mc, 1), stringer_Mu_kNm=round(Mu, 1))
    fn = 0.18 * math.sqrt(9.81 / max(5 * amp * wSD * Lh ** 4 / (384 * E * I), 1e-5)); out['spiral_fn_Hz'] = round(fn, 1)
SX1C = 13.65

# ====================================================================== SIZING LOOP
def run_all():
    R.clear(); DEF.clear()
    reac, env, F, U = run_bar(); extra = run_secondary()
    return reac, env, extra
def fits():
    r = sec(P('RING')); clear = r['H'] - 2 * r['tf'] - 20
    return all(sec(P(g))['H'] <= clear for g in ('FJ', 'RJ', 'AB') if g in PROF)
NODE_PAIRS = (('V-F', 'DG-F'), ('PS-B', 'DG-B'), ('PM-B', 'DG-B'))   # post flange at least as wide as the diagonal welded to it
def group_status():
    st = {}
    for m in M:
        g = dgroup(m)
        if g not in PROF or m['id'] not in R: continue
        st.setdefault(g, dict(u=0, d=0)); st[g]['u'] = max(st[g]['u'], R[m['id']]['util'])
    for d in DEF:
        for g in d['groups']:
            if g in st: st[g]['d'] = max(st[g]['d'], d['ratio'])
    if 'RING' in st and not fits(): st['RING']['u'] = max(st['RING']['u'], 9.99); st['RING']['fit'] = False
    for po, dg in NODE_PAIRS:
        if po in st and dg in PROF and sec(P(po))['B'] < sec(P(dg))['B']: st[po]['u'] = max(st[po]['u'], 9.99); st[po]['fit'] = False
    return st
log = []
for it in range(40):
    reac, env, extra = run_all(); st = group_status(); changed = False
    for g, v in st.items():
        if (v['u'] > UTIL_MAX or v['d'] > 1.0) and PROF[g] < len(CAND[g][0]) - 1:
            PROF[g] += 1; changed = True; log.append(f'it{it}: {g} up -> {P(g)} (u {v["u"]:.2f}, defl {v["d"]:.2f})')
    if not changed: break
# downsizing pass for hidden groups
for it in range(30):
    moved = False
    for g, (lst, down) in CAND.items():
        if not down or g not in PROF or PROF[g] == 0: continue
        PROF[g] -= 1; run_all(); st = group_status()
        if any(v['u'] > UTIL_MAX or v['d'] > 1.0 for v in st.values()): PROF[g] += 1
        else: moved = True; log.append(f'down: {g} -> {P(g)}')
    if not moved: break
import itertools
def gweight(g): return sum(sec(P(g))['kgm'] * m['L'] for m in M if dgroup(m) == g and not P(g).startswith('PL'))
def search(groups, full=False, ranges=None):
    best = None; keep = {g: PROF[g] for g in groups}
    for combo in itertools.product(*[ranges[g] if ranges else range(len(CAND[g][0])) for g in groups]):
        for g, i in zip(groups, combo): PROF[g] = i
        if full: run_all()
        else: R.clear(); DEF.clear(); run_secondary()
        st = group_status()
        if all(st.get(g, dict(u=0, d=0))['u'] <= UTIL_MAX and st.get(g, dict(u=0, d=0))['d'] <= 1.0 for g in groups):
            w = sum(gweight(g) for g in groups)
            if best is None or w < best[0]: best = (w, combo)
    for g, i in zip(groups, best[1] if best else [keep[g] for g in groups]): PROF[g] = i
    log.append(f'search {groups}: ' + ', '.join(P(g) for g in groups) + (f' ({best[0]:.0f} kg)' if best else ' (no feasible combo, kept)'))
search(['RING', 'FJ'], full=True, ranges={'RING': range(len(CAND['RING'][0])), 'FJ': range(len(CAND['FJ'][0]))})
search(['KC', 'KF', 'KK']); search(['RF-P', 'CP', 'KN']); search(['G1', 'C3'])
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
os.makedirs(os.path.join(SD, 'calc'), exist_ok=True)
json.dump(dict(loads=Q, q_wind_design=QW, combos=COMBOS, service=SERV, groups={g: dict(profile=P(g), start=CAND[g][0][START.get(g, 0)], **v) for g, v in st.items()},
               deflections=DEF, reactions=reac, member_env=env, extra=extra, sizing_log=log,
               members={m['id']: R.get(m['id']) for m in M if m['id'] in R}),
          open(os.path.join(SD, 'calc', 'results.json'), 'w'), indent=1, default=float)
print('\n'.join(log))
for g, v in sorted(st.items(), key=lambda x: -x[1]['u']): print(f'{g:7s} {P(g):22s} u {v["u"]:.2f}  defl {v["d"]:.2f}')
print('fn', extra, 'total kg', round(sum(m['kg'] for m in M)))
