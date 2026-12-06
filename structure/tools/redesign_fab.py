"""Redesign-light fabrication data (runs after fab.py): build-up (BU) plate strips, shop butt splices from 5 x 20 ft plate strips,
nesting of the strips on 4x8 / 5x10 / 5x20 ft plates (no 6x20 ft), and the cellular (CEL) cutting data.
Writes structure/out/redesign_fab.json (read by bom.py and drawings.py). Does nothing on the baseline (no BU / CEL / CAS members).
[ASSUMED] plate stock 4.5 to 25 mm in 1219x2438, 1524x3048, 1524x6096; kerf 4 mm (plasma); 10 mm edge trim per strip end;
web splices staggered 300 mm from flange splices; all shop splices CJP, UT 100 %, >= 300 mm from a connection plate."""
import os, sys, json, math, collections
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
M = json.load(open(os.path.join(ROOT, 'structure', 'model', 'members.json')))['members']
OUTF = os.path.join(ROOT, 'structure', 'out', 'redesign_fab.json')
STOCK = [('5x20 ft', 1524, 6096), ('5x10 ft', 1524, 3048), ('4x8 ft', 1219, 2438)]
LMAX = 6096 - 20; KERF = 4; STAGGER = 300; RHO = 7.85e-6     # kg / mm3

def splits(L):
    """flange strips: full 6076 strips, the closure strip >= 1500 (else the last two are balanced); web strips: the flange list
    reversed (splices fall elsewhere), else staggered 300. Every flange splice is >= 300 from every web splice."""
    n = max(1, math.ceil(L / LMAX))
    if n == 1: return [round(L, 1)], [round(L, 1)]
    rest = L - (n - 1) * LMAX
    f = [LMAX] * (n - 1) + [rest] if rest >= 1500 else [LMAX] * (n - 2) + [(LMAX + rest) / 2] * 2
    pos = lambda segs: [sum(segs[:i]) for i in range(1, len(segs))]
    ok = lambda w: min(abs(a - b) for a in pos(f) for b in pos(w)) >= STAGGER
    w = f[::-1]
    if not ok(w):
        w = [f[0] - STAGGER] + f[1:-1] + [f[-1] + STAGGER]
        if max(w) > LMAX: w = [f[0] - STAGGER] + f[1:-1] + [f[-1] - STAGGER, 2 * STAGGER] if f[-1] > 2 * STAGGER + 1500 else [L / n - STAGGER] + [L / n] * (n - 2) + [L / n + STAGGER]
    return [round(x, 1) for x in f], [round(x, 1) for x in w]

parts = collections.OrderedDict()
for m in M:
    p = m['profile']
    if not p.startswith('BU:'): continue
    s = sec(p)
    for pc in m.get('pieces', []):
        k = pc['part']
        if k in parts: parts[k]['qty'] += 1; continue
        L = pc['cutL'] * 1000
        fl, wb = splits(L)
        spl_f = [round(sum(fl[:i]), 0) for i in range(1, len(fl))]; spl_w = [round(sum(wb[:i]), 0) for i in range(1, len(wb))]
        parts[k] = dict(part=k, mark=m['mark'], profile=p, qty=1, L=round(L, 1), H=s['H'], B=s['B'], tw=s['tw'], tf=s['tf'],
                        hw=round(s['H'] - 2 * s['tf'], 1), flange_segs=fl, web_segs=wb, splice_flange=spl_f, splice_web=spl_w,
                        kg=round(s['kgm'] * L / 1000, 1))

# strips: (thickness, width, length, label)
strips = collections.defaultdict(list)
for k, d in parts.items():
    for q in range(d['qty']):
        for f in ('T', 'B'):
            for i, l in enumerate(d['flange_segs']): strips[d['tf']].append((d['B'], l, f'{k}-{f}{i + 1}'))
        for i, l in enumerate(d['web_segs']): strips[d['tw']].append((d['hw'], l, f'{k}-W{i + 1}'))

def nest(items):
    """lanes: same width strips packed along 6096 (first fit decreasing); lanes packed across 1524 (first fit decreasing by width)"""
    lanes = []
    for w, l, lab in sorted(items, key=lambda r: (-r[0], -r[1])):
        for ln in lanes:
            if ln['w'] == w and ln['used'] + l + KERF <= LMAX: ln['pieces'].append((lab, l)); ln['used'] += l + KERF; break
        else: lanes.append(dict(w=w, used=l + KERF, pieces=[(lab, l)]))
    plates = []
    # short lanes (<= 3000) pair end to end in one row (row width = wider lane), then rows go across the plate width (best fit decreasing)
    rows = []; short = sorted([l for l in lanes if l['used'] <= 3000], key=lambda r: -r['w'])
    for ln in [l for l in lanes if l['used'] > 3000]: rows.append(dict(w=ln['w'], lanes=[ln]))
    while short:
        a = short.pop(0); b = next((x for x in short if a['used'] + x['used'] + KERF <= LMAX), None)
        if b: short.remove(b); b['x0'] = a['used'] + KERF
        rows.append(dict(w=a['w'], lanes=[a] + ([b] if b else [])))
    for rw in sorted(rows, key=lambda r: -r['w']):
        fit = [pl for pl in plates if pl['wused'] + rw['w'] + KERF <= 1524 - 10]
        if fit: pl = min(fit, key=lambda pl: 1524 - pl['wused']); pl['rows'].append(rw); pl['wused'] += rw['w'] + KERF
        else: plates.append(dict(rows=[rw], wused=rw['w'] + KERF))
    for pl in plates: pl['lanes'] = [dict(ln, y=sum(r['w'] + KERF for r in pl['rows'][:i])) for i, r in enumerate(pl['rows']) for ln in r['lanes']]
    for pl in plates:
        pl.pop('rows', None)
    for pl in plates:                     # smallest stock size that holds the plate's lanes
        Lu = max(ln.get('x0', 0) + ln['used'] for ln in pl['lanes']) + 10
        pl['stock'], pl['sw'], pl['sl'] = next((n, w, l) for n, w, l in reversed(STOCK) if pl['wused'] + 10 <= w and Lu <= l)
    return plates

nesting = {}
for t, items in sorted(strips.items()):
    pls = nest(items)
    net = sum(w * l for w, l, _ in items) * t * RHO
    gross = sum(p['sw'] * p['sl'] for p in pls) * t * RHO
    nesting[f'{t:g}'] = dict(t=t, plates=pls, net_kg=round(net, 1), gross_kg=round(gross, 1), yield_pct=round(100 * net / gross, 1),
                             count={n: sum(1 for p in pls if p['stock'] == n) for n, _, _ in STOCK})

# cellular (CEL) members: cutting data
cel = {}
for m in M:
    p = m['profile']
    if not p.startswith(('CEL:', 'CAS:')) or p in cel: continue
    s = sec(p); par = p.split(':')[1]; ps = sec(par)
    L = max(pc['cutL'] for pc in m['pieces']) * 1000
    x1 = 1.5 * s['d0']; n = int((L - 2 * x1) // s['pitch']) + 1; x1 = (L - (n - 1) * s['pitch']) / 2     # symmetric, first centre >= 1.5 d0
    cel[p] = dict(kind=s['kind'], parent=par, parent_H=ps['H'], B=s['B'], tw=s['tw'], tf=s['tf'], h=round(s['H'], 1), d0=round(s['d0'], 1),
                  pitch=round(s['pitch'], 1), post=round(s['post'], 1), ht=round(s['ht'], 1), x1=round(x1, 1), L=round(L, 1), n_open=n,
                  scrap_min=round(ps['H'] - (s['H'] - s['d0'] / 2 * math.sqrt(max(0, 1 - (s['pitch'] / s['d0'] - 1) ** 2))), 1) if s['kind'] == 'CEL' else 0,   # thinnest scrap between the two cuts
                  members=sorted({pc['part'] for mm in M if mm['profile'] == p for pc in mm['pieces']}),
                  qty=sum(len(mm['pieces']) for mm in M if mm['profile'] == p),
                  cut_m=round(s['fab']['cut_m'] * L / 1000, 2), weld_m=round(s['fab']['weld_m'] * L / 1000, 2))

out = dict(parts=list(parts.values()), nesting=nesting, cellular=cel,
           totals=dict(bu_parts=sum(d['qty'] for d in parts.values()), bu_kg=round(sum(d['kg'] * d['qty'] for d in parts.values()), 1),
                       plate_net_kg=round(sum(v['net_kg'] for v in nesting.values()), 1), plate_gross_kg=round(sum(v['gross_kg'] for v in nesting.values()), 1),
                       plates={n: sum(v['count'][n] for v in nesting.values()) for n, _, _ in STOCK},
                       shop_splices_flange=sum(2 * len(d['splice_flange']) * d['qty'] for d in parts.values()),
                       shop_splices_web=sum(len(d['splice_web']) * d['qty'] for d in parts.values()),
                       bu_fillet_m=round(sum(4 * d['L'] * d['qty'] for d in parts.values()) / 1000, 1)))
if parts or cel:
    json.dump(out, open(OUTF, 'w'), indent=1)
    t = out['totals']; print('redesign fab: BU parts', t['bu_parts'], 'kg', t['bu_kg'], 'plates', t['plates'], 'net', t['plate_net_kg'], 'gross', t['plate_gross_kg'],
                             'yield', round(100 * t['plate_net_kg'] / max(t['plate_gross_kg'], 1), 1), '% splices F/W', t['shop_splices_flange'], t['shop_splices_web'])
    for k, v in cel.items(): print(k, v)
elif os.path.exists(OUTF): os.remove(OUTF)
