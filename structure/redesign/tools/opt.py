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

os.environ['S2K_BASELINE'] = '1'      # the optimiser always starts from the Phase 3 baseline (members_baseline.json), never from model/scheme.json
src = open(AN).read(); src = src[:src.index('\nlog = []')]
src = src.replace("MJ = os.path.join(ROOT, 'structure', 'model', 'members.json')", "MJ = os.path.join(ROOT, 'structure', 'redesign', 'out', 'members_baseline.json')")
ns = {'__file__': AN, '__name__': 'phase3_analysis'}
exec(compile(src, AN, 'exec'), ns)
M, CAND, PROF, START, R, DEF, Q = ns['M'], ns['CAND'], ns['PROF'], ns['START'], ns['R'], ns['DEF'], ns['Q']
for g in PROF: PROF[g] = START[g]
BASE = {g: CAND[g][0][PROF[g]] for g in PROF}
import xchecks as XC
from xchecks import cap2, opening_u, tj_u, vibration as _vib, VIB
ns['capacities'] = cap2
rec = ns['rec']
ns['check_beam'] = XC.make_check_beam(rec)
ns['sec'] = X.xsec
def vibration(U): return _vib(U, ns['P'], ns['F_bar'], ns['ZB'], ns['YF'])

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
