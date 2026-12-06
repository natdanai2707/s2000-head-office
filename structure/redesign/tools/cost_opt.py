"""Cheapest scheme (Surf's rates, 6 Dec 2026): pick per design group the option with the lowest material + extra fabrication cost,
not the lowest weight. Ring chord and FJ floor joists are searched together (FJ / AB / RJ must fit inside the ring clear web).
Rates [Surf]: rolled H / I / angle 30 THB/kg, RHS / pipe 26 THB/kg, plate 25 THB/kg + plate fabrication 4 THB/kg.
[ASSUMED] build-up plate bought = net / nesting yield (YIELD, default 0.74 from the lightest-scheme nesting); castellated / cellular
= 30 + 4 THB/kg (cutting + rewelding priced like plate fabrication); truss joist = 26 + 4; cold-formed C = 26; spiral plates 25 + 4.
-> out/schemes.json['cheap'] and out/cost_compare.json"""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opt as O
import xsec as X
import run_opt as RO
import scheme as SC
YIELD = float(os.environ.get('YIELD', 0.74))
RATE = dict(H=30.0, RHS=26.0, PL=25.0, FAB=4.0)
def unit(p):
    if p.startswith('BU:'): return RATE['PL'] / YIELD + RATE['FAB']
    if p.startswith(('CAS:', 'CEL:')): return RATE['H'] + RATE['FAB']
    if p.startswith('TJ:'): return RATE['RHS'] + RATE['FAB']
    if p.startswith(('RHS', 'PIPE', 'C-')): return RATE['RHS']
    if p.startswith('PL'): return RATE['PL'] + RATE['FAB']
    return RATE['H']
def cost(g, p): return O.gweight(g, p) * unit(p)

def cheapest_pass(g, names, max_eval=150):
    """evaluate candidates in ascending cost, return the first that passes every check (others not made worse)"""
    full = g in O.BAR_GROUPS; cur = O.P(g)
    names = sorted({n for n in names if X.valid(n)}, key=lambda n: cost(g, n))
    O.set_list(g, names + [cur], cur); n_eval = 0; best = None
    for nm in names:
        O.PROF[g] = O.CAND[g][0].index(nm); st = O.run(full); n_eval += 1
        if O.ok(st, g): best = dict(profile=nm, kg=round(O.gweight(g, nm), 1), cost=round(cost(g, nm)), u=round(st[g]['u'], 3), d=round(float(st[g]['d']), 3)); break
        if n_eval >= max_eval: break
    O.PROF[g] = O.CAND[g][0].index(best['profile'] if best else cur); O.run(full)
    return best, n_eval

def fj_names(clear):
    sp = RO.spec(clear)['FJ']; out = []
    for k in 'ABCDE':
        v = sp.get(k)
        if isinstance(v, list): out += v
    return out + [O.BASE['FJ']]

if __name__ == '__main__':
    log = []
    # ---- 1 ring + FJ together
    rings = [r for r in X.rolled(('H-',), 400, 300) if X.xsec(r)['H'] >= 290] + [RO.json.load(open(os.path.join(O.OUT, 'opt_results.json')))['groups']['RING']['E']['profile']]
    rings = sorted(set(rings), key=lambda r: cost('RING', r))
    best = None
    for r in rings:
        cr = cost('RING', r)
        if best and cr + 100e3 > best['total']: continue        # FJ never below ~100 k THB
        O.set_list('RING', [r, O.BASE['RING']], r)
        fj, n = cheapest_pass('FJ', fj_names(RO.ring_clear(r)))
        st = O.run(True)
        if not fj or not O.ok(st, 'RING'): log.append(f'ring {r}: no feasible FJ / ring fails ({n} tried)'); continue
        tot = cr + fj['cost']; log.append(f"ring {r} {cr / 1e3:.1f}k + FJ {fj['profile']} {fj['cost'] / 1e3:.1f}k = {tot / 1e3:.1f}k")
        print(log[-1], flush=True)
        if not best or tot < best['total']: best = dict(ring=r, ring_cost=round(cr), fj=fj, total=round(tot))
    print('ring+FJ', best, flush=True)
    # ---- 2 every other group: cheapest of its searched options (A-E) and the baseline
    choice = {}
    for g in SC.G:
        if g in ('RING', 'FJ'): continue
        ops = SC.options(g)
        choice[g] = min(ops, key=lambda o: cost(g, o['profile']))
    choice['RING'] = dict(opt='A' if not best['ring'].startswith('BU') else 'E', profile=best['ring'], kg=round(O.gweight('RING', best['ring']), 1), u=0, d=0, fab=[0, 0])
    choice['FJ'] = dict(opt='-', profile=best['fj']['profile'], kg=best['fj']['kg'], u=best['fj']['u'], d=best['fj']['d'], fab=[0, 0])
    # AB must fit inside the ring as well
    clear = RO.ring_clear(best['ring'])
    if X.xsec(choice['AB']['profile'])['H'] > clear:
        ok_ab = [o for o in SC.options('AB') if X.xsec(o['profile'])['H'] <= clear]; choice['AB'] = min(ok_ab, key=lambda o: cost('AB', o['profile']))
    # ---- 3 all together
    choice, st, vlog = SC.verify(choice, 'light')
    kg = sum(O.gweight(g, o['profile']) for g, o in choice.items()); c = sum(cost(g, o['profile']) for g, o in choice.items())
    out = json.load(open(os.path.join(O.OUT, 'schemes.json')))
    out['cheap'] = dict(choice=choice, log=log + vlog, kg_groups=round(kg, 1), cost_groups=round(c), yield_assumed=YIELD, rates=RATE, vib=dict(O.LAST['vib']),
                        status={g: dict(u=round(v['u'], 3), d=round(float(v['d']), 3)) for g, v in st.items()},
                        fails=[g for g, v in st.items() if v['u'] > 0.9 + 1e-9 or v['d'] > 1.0 + 1e-9])
    cc = {}
    for mode in ('light', 'rolled', 'cheap'):
        ch = out[mode]['choice']
        cc[mode] = dict(kg=round(sum(O.gweight(g, o['profile']) for g, o in ch.items())), thb=round(sum(cost(g, o['profile']) for g, o in ch.items())))
    cc['baseline'] = dict(kg=round(sum(O.gweight(g, O.BASE[g]) for g in SC.G)), thb=round(sum(cost(g, O.BASE[g]) for g in SC.G)))
    out['cost_compare'] = cc
    json.dump(out, open(os.path.join(O.OUT, 'schemes.json'), 'w'), indent=1, ensure_ascii=False, default=float)
    print(json.dumps(cc), vlog, out['cheap']['fails'], out['cheap']['vib'])
