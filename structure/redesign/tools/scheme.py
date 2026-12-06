"""Build the lightest scheme and the easier-to-fabricate scheme from out/opt_results.json, re-check them together in one
analysis (all groups changed at once), bump any group that fails to its next lighter-passing option, and write
out/schemes.json. Spiral treads / risers / landing plates are checked by hand here (Phase 3 checks them nominally)."""
import os, sys, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opt as O
import xsec as X
RES = json.load(open(os.path.join(O.OUT, 'opt_results.json')))
G = RES['groups']

def options(g):
    out = []
    for k, v in G[g].items():
        if v.get('profile'): out.append(dict(opt=k, **v))
    b = RES['baseline'][g]
    if not any(o['profile'] == b['profile'] for o in out): out.append(dict(opt='A', profile=b['profile'], kg=b['kg'], u=b['u'], d=b['d'], fab=[0, 0], base=True))
    return out

def pick(g, mode):
    ops = options(g)
    light = min(ops, key=lambda o: o['kg'])
    if mode == 'light': return light
    if mode == 'rolled':          # rolled sections only (H, RHS, pipe, angle, C) - no build-up, no openings, no truss joists
        a = [o for o in ops if o['opt'] == 'A' and not o['profile'].startswith(('BU', 'CAS', 'CEL', 'TJ'))]
        if g in ('FJ', 'AB'):     # FJ / AB A-options were searched inside the deeper build-up ring: keep the baseline (ring stays rolled)
            b = RES['baseline'][g]; return dict(opt='A', profile=b['profile'], kg=b['kg'], u=b['u'], d=b['d'], fab=[0, 0])
        return min(a, key=lambda o: o['kg'])
    # easier: rolled (A) when within 8 % of the lightest, else the option with the least weld + cut within 8 %
    near = [o for o in ops if o['kg'] <= light['kg'] * 1.08]
    a = [o for o in near if o['opt'] == 'A']
    if a: return min(a, key=lambda o: o['kg'])
    return min(near, key=lambda o: (o['fab'][0] + o['fab'][1], o['kg']))

def apply(choice):
    for g, o in choice.items():
        names = list(O.CAND[g][0]) if g in O.CAND else []
        if o['profile'] not in names: names.append(o['profile'])
        O.set_list(g, names, o['profile'])

def verify(choice, mode):
    log = []
    for it in range(12):
        apply(choice); st = O.run(True)
        bad = [g for g, v in st.items() if v['u'] > 0.9 + 1e-9 or v['d'] > max(1.0, O.BASE_U.get(g, (0, 0))[1] if g in ('AD',) and False else 1.0) + 1e-9]
        bad = [g for g in bad if not (g == 'AD' and st[g]['d'] <= O.BASE_U['AD'][1] + 1e-6)]   # pre-existing baseline fail, not made worse
        if not bad: return choice, st, log
        for g in bad:
            if g not in G: log.append(f'{g}: fails (u {st[g]["u"]:.2f} d {st[g]["d"]:.2f}) and is not a searched group'); continue
            ops = sorted(options(g), key=lambda o: o['kg'])
            cur = choice[g]; heavier = [o for o in ops if o['kg'] > cur['kg'] + 1e-6 and (mode == 'light' or o['opt'] in ('A', cur['opt']))]
            if not heavier: log.append(f'{g}: no heavier option left'); continue
            log.append(f'{g}: {cur["profile"]} fails together (u {st[g]["u"]:.2f} d {st[g]["d"]:.2f}) -> {heavier[0]["profile"]}'); choice[g] = heavier[0]
    return choice, st, log

def spiral_plates():
    """hand check of the spiral treads (2 x 200 deep folded box), risers and landing at reduced thickness"""
    FY = 245e3; out = {}
    Mt = (1.2 * 0.6 + 1.6 * 4.0) * 0.33 * 1.53 ** 2 / 8
    for t in (8, 6):
        out[f'ST PL-1530x{t}'] = round(Mt / (0.9 * FY * 2 * t * 200 ** 2 / 6 * 1e-9), 3)
    # landing PL on 2 edge supports 1.5 m wide, 1.38-2.85 radius, one-way span ~1.0 m, 1.2D+1.6L
    for t in (10, 8):
        w = 1.2 * (t * 7.85e-2 + 0.6) + 1.6 * 4.0; M = w * 1.0 ** 2 / 8; u = M / (0.9 * FY * t ** 2 / 4 * 1e-6)
        d = 5 * (t * 7.85e-2 + 0.6 + 4.0) * 1.0 ** 4 / (384 * 200e6 * t ** 3 / 12 * 1e-9); out[f'SL PL-1500x{t}'] = (round(u, 3), round(d / (1.0 / 360), 3))
    return out

if __name__ == '__main__':
    out = {}
    for mode in ('light', 'rolled'):
        choice = {g: pick(g, mode) for g in G}
        choice, st, log = verify(choice, mode)
        kg = sum(O.gweight(g, o['profile']) for g, o in choice.items())
        base_kg = sum(O.gweight(g, RES['baseline'][g]['profile']) for g in G)
        out[mode] = dict(choice=choice, log=log, kg_groups=round(kg, 1), kg_groups_base=round(base_kg, 1), vib=dict(O.LAST['vib']),
                         status={g: dict(u=round(v['u'], 3), d=round(float(v['d']), 3)) for g, v in st.items()},
                         fails=[g for g, v in st.items() if v['u'] > 0.9 + 1e-9 or v['d'] > 1.0 + 1e-9])
        print(mode, round(kg), 'vs', round(base_kg), log, out[mode]['fails'], out[mode]['vib'])
    out['spiral_plates'] = spiral_plates()
    json.dump(out, open(os.path.join(O.OUT, 'schemes.json'), 'w'), indent=1, ensure_ascii=False, default=float)
