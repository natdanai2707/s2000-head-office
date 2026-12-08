"""Fabrication data: cut lengths, chord field splices, shop butt splices (stock 12 m), part marks and assembly marks.
Reads members.json + connections.json, writes members.json (fields: pieces, part, assembly_mark) and model/assemblies.json.
Run after connections.py."""
import os, sys, json, math, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
MJ = os.path.join(SD, 'model', 'members.json')
D = json.load(open(MJ)); M = D['members']
C = json.load(open(os.path.join(SD, 'model', 'connections.json')))
STOCK = 12.0; XSPLICE = 10.30; GAP = 0.010
CH = {mk: sec(next(m for m in M if m['mark'] == mk)['profile'])['H'] / 1000 for mk in ('BC1', 'BC2', 'TC1', 'TC2')}
def faces(y):                   # (top of bottom chord, underside of top chord) for the plane at y; chord tops fixed at +3.59 / +7.19
    f = 'BC1' if y < 3 else 'BC2'; t = 'TC1' if y < 3 else 'TC2'; return 3.59, 7.19 - CH[t]
hc = CH['BC1']; BCW = sec(next(m for m in M if m['mark'] == 'BC1')['profile'])['B'] / 1000
G1H = sec(next(m for m in M if m['mark'] == 'G1')['profile'])['H'] / 1000
ep = {t: 0.02 for t in C['types']}
def cut(m):
    a, b = np.array(m['a']), np.array(m['b']); L = m['L']; d = (b - a) / max(L, 1e-9)
    r = m['role']; mk = m['mark']
    if m['group'] == 'BAR':
        if mk in ('PV', 'PB', 'IC', 'DB'):        # door-head bay 17.45-23.25 back (rev F)
            hic = sec(next(x for x in M if x['mark'] == 'IC')['profile'])['H'] / 1000; zic = 6.00; ztc = 7.19 - CH['TC2']
            if mk == 'PV': return np.array([a[0], a[1], 3.59]), np.array([b[0], b[1], zic - hic / 2]), 'square both ends, full-strength welds to the chord and IC (rigid)'
            if mk == 'PB': return np.array([a[0], a[1], zic + hic / 2]), np.array([b[0], b[1], ztc]), 'square both ends, fillet welded all round'
            if mk == 'IC':
                hp = sec(next(x for x in M if x['mark'] == 'PM' and x['a'][1] > 3)['profile'])['H'] / 1000
                return a + d * (hp / 2 + 0.020), b - d * (hp / 2 + 0.020), 'square, extended end plates PL20 to the post flanges (moment)'
            lo, hi = (a, b) if a[2] < b[2] else (b, a); dd = (hi - lo) / np.linalg.norm(hi - lo)
            p0 = lo + dd * ((zic + hic / 2 + GAP - lo[2]) / dd[2]); p1 = lo + dd * ((ztc - GAP - lo[2]) / dd[2])
            return p0, p1, f'mitre {math.degrees(math.asin(abs(dd[2]))):.1f} deg both ends'
        if mk in ('PM', 'PS'):
            zb, zt = faces(a[1]); return np.array([a[0], a[1], zb]), np.array([b[0], b[1], zt]), 'square both ends, milled'
        if mk == 'DG':
            zb, zt = faces(a[1]); s = abs(d[2])
            lo, hi = (a, b) if a[2] < b[2] else (b, a); dd = (hi - lo) / np.linalg.norm(hi - lo)
            p0 = lo + dd * ((zb + GAP * s - lo[2]) / dd[2]); p1 = lo + dd * ((zt - GAP * s - lo[2]) / dd[2])
            return (p0, p1, f'mitre {math.degrees(math.asin(s)):.1f} deg both ends') if a[2] < b[2] else (p1, p0, f'mitre {math.degrees(math.asin(s)):.1f} deg both ends')
        if r in ('cross beam', 'bracket'):
            Hb = sec(m['profile'])['H'] / 1000; zc = (7.19 if a[2] > 5 else 3.59) - Hb / 2      # top flush with the chord top
            a = np.array([a[0], a[1], zc]); b = np.array([b[0], b[1], zc])
            off = BCW / 2 + 0.010                 # beam stops 10 mm from the chord flange tips (extended fin plate)
            if r == 'bracket': return a + d * off, b, 'square, fin plate at the chord, gusset at the tip'
            return a + d * off, b - d * off, 'square both ends, bolted to extended fin plates (no cope)'
        if mk == 'RJ':                      # rev E6: 5 deg to the back, top +7.02 at the front chord web line, hanger HG at the back
            Hb = sec(m['profile'])['H'] / 1000; sl = math.tan(math.radians(5.0)); zt = lambda y: 7.02 - sl * (y - 0.15)
            po = next((x for x in M if x['mark'] in ('PM', 'PS', 'PB') and x['a'][1] > 3 and abs(x['a'][0] - a[0]) < 0.01), None)
            hb = sec(po['profile'])['B'] / 1000 if po else sec(next(x for x in M if x['mark'] == 'HG')['profile'])['B'] / 1000
            y0 = 0.15 + BCW / 2 + 0.010; y1 = 6.05 - hb / 2 - 0.010
            return np.array([a[0], y0, zt(y0) - Hb / 2]), np.array([a[0], y1, zt(y1) - Hb / 2]), ('square both ends (5 deg), front: extended fin plate on the chord web, back: ' + ('extended fin plate on the back post web' if po else 'fin plate on hanger HG'))
        if mk == 'HG':
            hj = sec(next(x for x in M if x['mark'] == 'RJ')['profile'])['H'] / 1000; zf = 7.02 - math.tan(math.radians(5.0)) * (6.05 - 0.15) - hj - 0.010
            return np.array([a[0], a[1], 7.19 - hc]), np.array([a[0], a[1], zf]), 'square, top fillet welded under the back ring bottom flange'
        if mk == 'RU':
            sl = math.tan(math.radians(5.0)); zc = 7.02 - sl * (a[1] - 0.15) + 0.075
            return np.array([a[0], a[1], zc]), np.array([b[0], b[1], zc]), 'square, cleats on the joists (stock 12 m, lapped at joists)'
        if mk in ('FJ', 'RJ'):
            Hb = sec(m['profile'])['H'] / 1000; zc = (7.19 if a[2] > 5 else 3.59) - Hb / 2; a = np.array([a[0], a[1], zc]); b = np.array([b[0], b[1], zc])
            off = BCW / 2 + 0.010; return a + d * off, b - d * off, 'square both ends, 10 mm from the chord flange tips, bolted to extended fin plates (no cope)'
        if mk == 'AP': return a + d * 0.075, b - d * 0.075, 'square'
        if mk == 'AE': return a, b, 'square'
        if mk == 'RB':        # rev E6: X brace plane 80 mm under the joist centre plane (clears the joists), gussets under the joist / chord bottom flanges
            hj = sec(next(x for x in M if x['mark'] == 'RJ')['profile'])['H'] / 1000; sl = math.tan(math.radians(5.0))
            zr = lambda p: np.array([p[0], p[1], 7.02 - sl * (p[1] - 0.15) - hj / 2 - 0.08])        # joist centre line - 80 mm
            p0, p1 = zr(a + d * 0.25), zr(b - d * 0.25)
            return p0, p1, 'to gusset (plane 80 mm below the joist centre: under the joist bottom flange)'
    if mk in ('C1', 'C4'): return a, np.array([b[0], b[1], 3.59 - CH['BC2']]), 'milled base, cap plate under BC2'
    if mk in ('C2', 'C3'): return a, np.array([b[0], b[1], 4.19 - G1H]), 'milled base, cap plate under G1 (top of G1 at +4.19 in the plaster band)'
    if mk == 'G1':
        zc = 4.19 - G1H / 2; pm = sec(next(x for x in M if x['mark'] == 'PM' and x['a'][1] > 3)['profile'])['H'] / 1000
        return np.array([a[0], 6.05 + pm / 2 + 0.025, zc]), np.array([b[0], b[1], zc]), 'end plate to the back truss post flange at y 6.05, square on the columns'
    if mk == 'EB': return np.array([a[0], 6.05 + BCW / 2 + 0.010, a[2]]), b, 'fin plate to the bar top chord (outer side) at y 6.05, square end at y 33.18'
    if mk == 'KC': return a + d * 0.02, b, 'base plate + cap plate (KP2)'
    if mk in ('KK', 'KN'): return a + d * 0.06, b - d * 0.06, 'to gussets, 1 row of bolts each end'
    if mk in ('PU', 'BT', 'KB', 'SB'): return a, b, 'square'
    if mk in ('XR', 'XW'): return a + d * 0.05, b - d * 0.05, '1 hole each end'
    return a, b, 'square'

for m in M:
    if m['group'] == 'SS' or m['role'] in ('deck', 'gusset') or m.get('nonstructural'):
        m['pieces'] = [dict(a=m['a'], b=m['b'], L=m['L'], cutL=round(m['L'], 3), ends='as DAE mesh' if m['group'] == 'SS' else '')]; continue
    a, b, ends = cut(m)
    segs = [(a, b)]
    if m['role'] == 'chord':          # field splice at x 10.30; chord top fixed at +3.59 / +7.19
        zc = (3.59 if a[2] < 5 else 7.19) - CH[m['mark']] / 2; a = np.array([a[0], a[1], zc]); b = np.array([b[0], b[1], zc])
        p = np.array([XSPLICE, a[1], a[2]]); segs = [(a, p - [GAP / 2, 0, 0]), (p + [GAP / 2, 0, 0], b)]
    pcs = []
    for s0, s1 in segs:
        Lc = float(np.linalg.norm(s1 - s0)); nsp = max(0, math.ceil(Lc / STOCK - 1e-6) - 1)
        pcs.append(dict(a=[round(float(x), 3) for x in s0], b=[round(float(x), 3) for x in s1], cutL=round(Lc, 3), shop_splices=nsp,
                        ends=ends + (f'; {nsp} shop CJP butt splice(s), stock {STOCK:.0f} m' if nsp else '')))
    if m['mark'] == 'DG' and len(pcs) == 1:        # double cut each end: flat on the chord flange + square to the post flange (10 mm gap)
        p0, p1 = np.array(pcs[0]['a']), np.array(pcs[0]['b']); lo, hi = (p0, p1) if p0[2] < p1[2] else (p1, p0)
        cuts = [[list(map(float, lo)), [0.0, 0.0, -1.0]], [list(map(float, hi)), [0.0, 0.0, 1.0]]]
        for node, other in ((m['a'], m['b']), (m['b'], m['a'])):
            po = next((x for x in M if x['mark'] in ('PM', 'PS') and x['group'] == 'BAR' and abs(x['a'][0] - node[0]) < 0.02 and abs(x['a'][1] - node[1]) < 0.02), None)
            if po is None: continue
            sx = 1.0 if other[0] > node[0] else -1.0; xf = node[0] + sx * (sec(po['profile'])['H'] / 2000 + GAP)
            cuts.append([[float(xf), float(node[1]), float(node[2])], [-sx, 0.0, 0.0]])
        pcs[0]['cuts'] = cuts; pcs[0]['ends'] = 'double cut both ends: on the chord flange + square to the post flange, fillet welded all round'
        # cut length = longest edge after both cuts
        d = (p1 - p0) / np.linalg.norm(p1 - p0); sdg = sec(m['profile']); hw = sdg['H'] / 2000
        n = np.cross(d, [0, 1.0, 0]); n /= np.linalg.norm(n); Ls = []
        for off in (-hw, hw):
            q = p0 + n * off; ts = []
            for cp, cn in cuts:
                cp, cn = np.array(cp), np.array(cn); den = np.dot(d, cn)
                ts.append((np.dot(cp - q, cn) / den, den))
            t0 = max(t for t, dn in ts if dn < 0); t1 = min(t for t, dn in ts if dn > 0); Ls.append(t1 - t0)
        pcs[0]['cutL'] = round(float(max(Ls)), 3)
    if m['mark'] == 'RF' and len(pcs) == 1:        # vertical cuts at the eave / knee and at the ridge
        p0, p1 = np.array(pcs[0]['a']), np.array(pcs[0]['b']); sx = 1.0 if p1[0] > p0[0] else -1.0
        pcs[0]['cuts'] = [[list(map(float, p0)), [-sx, 0.0, 0.0]], [list(map(float, p1)), [sx, 0.0, 0.0]]]
    m['pieces'] = pcs
    if not m['profile'].startswith(('PL', 'DECK')):
        m['kg'] = round(sum(p['cutL'] for p in pcs) * sec(m['profile'])['kgm'], 1)

# part marks: same profile + cut length (mm) + ends -> same part
parts = collections.OrderedDict(); pcount = collections.Counter()
for m in M:
    for p in m['pieces']:
        k = (m['profile'], round(p['cutL'] * 1000), p['ends'], m['mark'])
        if k not in parts:
            pcount[m['mark']] += 1; parts[k] = f"{m['mark'].lower()}{'-' if m['mark'][-1].isdigit() else ''}{pcount[m['mark']]}"
        p['part'] = parts[k]
# assembly marks
def asm_of(m, p):
    g, mk = m['group'], m['mark']
    if g == 'BAR' and (m['role'] in ('chord', 'post', 'diagonal') and mk != 'AP'):
        y = m['a'][1]; x = (p['a'][0] + p['b'][0]) / 2
        return ('TF' if y < 3 else 'TB') + ('1' if x < XSPLICE else '2')
    if mk in ('AB', 'AP', 'AE'): return 'AN1'
    return None
amarks = collections.OrderedDict(); acount = collections.Counter()
for m in M:
    for p in m['pieces']:
        a = asm_of(m, p)
        if a is None:
            k = (m['mark'], m['profile'], round(p['cutL'] * 1000), p['ends'])
            if k not in amarks: acount[m['mark']] += 1; amarks[k] = f"{m['mark']}{'-' if m['mark'][-1].isdigit() else ''}{acount[m['mark']]}"
            a = amarks[k]
        p['assembly_mark'] = a
ASM = collections.OrderedDict()
for m in M:
    if m.get('nonstructural') or m['role'] == 'deck': continue
    for p in m['pieces']:
        A = ASM.setdefault(p['assembly_mark'], dict(mark=p['assembly_mark'], members=[], parts=collections.Counter(), kg=0.0, group=m['group'], qty_instances=set()))
        A['members'].append(m['id']); A['parts'][p['part']] += 1
        A['kg'] += m['kg'] * (p['cutL'] / max(sum(q['cutL'] for q in m['pieces']), 1e-9))
# connection plates welded in the shop count with the assembly of the first member
for i in C['instances']:
    mid = i['members'][0]; m = next(x for x in M if x['id'] == mid)
    am = m['pieces'][0]['assembly_mark']
    if am in ASM: ASM[am]['kg'] += i['kg_plates'] * 0.5   # half the plates are shop-welded to this side
for A in ASM.values(): A['kg'] = round(A['kg'], 1); A['parts'] = dict(A['parts']); A.pop('qty_instances')
# instance count of identical assemblies (non-truss): number of pieces carrying the mark
cnt = collections.Counter(p['assembly_mark'] for m in M for p in m['pieces'])
for k, A in ASM.items():
    A['qty'] = 1 if k.startswith(('TF', 'TB', 'AN')) else cnt[k]
    A['kg_each'] = round(A['kg'] / A['qty'], 1)
json.dump(D, open(MJ, 'w'), indent=1)
json.dump(dict(assemblies=list(ASM.values()), parts={v: dict(profile=k[0], cut_mm=k[1], ends=k[2], mark=k[3]) for k, v in parts.items()}, stock_m=STOCK, field_splice_x=XSPLICE),
          open(os.path.join(SD, 'model', 'assemblies.json'), 'w'), indent=1)
print('parts', len(parts), 'assemblies', len(ASM), 'steel kg (members, cut)', round(sum(m['kg'] for m in M)))
for k in ('TF1', 'TF2', 'TB1', 'TB2', 'AN1'): print(k, ASM[k]['kg'], 't', len(ASM[k]['members']), 'members')
print('shop CJP splices', sum(p.get('shop_splices', 0) for m in M for p in m['pieces']))
