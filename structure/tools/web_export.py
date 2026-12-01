"""Export the steel BIM for the /model/ viewer: model/steel.json (members with profile geometry, utilisation, weights,
connection plates, spiral stair meshes). Run after fab.py / connections.py."""
import os, sys, json, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
D = json.load(open(os.path.join(ROOT, 'structure', 'model', 'members.json'))); M = D['members']
C = json.load(open(os.path.join(ROOT, 'structure', 'model', 'connections.json')))
S = pickle.load(open(os.path.join(ROOT, 'structure', 'work', 'steel_raw.pkl'), 'rb'))
r = lambda v, n=3: [round(float(x), n) for x in v]
prof = {}
def pdef(name):
    if name not in prof:
        s = sec(name); prof[name] = dict(shape=s['shape'], H=s['H'], B=s['B'], tw=s['tw'], tf=s['tf'], C=s.get('C', 0), kgm=s['kgm'])
    return name
def web_dir(m, d):
    if abs(d[2]) > 0.95: return np.array([1.0, 0, 0])
    if m['group'] == 'BAR' and m['role'] == 'diagonal': v = np.cross(d, [0, 1, 0]); return v / np.linalg.norm(v)
    v = np.array([0, 0, 1.0]) - d * d[2]; return v / np.linalg.norm(v)
GN = dict(BAR='Bar 2F truss', CR='Common roof', CP='Carports', SS='Spiral stair', MS='Main stair')
out = []
for m in M:
    if m.get('nonstructural') or m['role'] in ('deck', 'gusset') or m['profile'].startswith('PL-1000'): continue
    base = dict(id=m['id'], pos=m['pos'], mark=m['mark'], g=GN[m['group']], role=m['role'], prof=m['profile'], kg=m['kg'], L=m['L'],
                u=m.get('util'), gov=m.get('gov'), combo=m.get('combo'), src='ASSUMED' if m['assumed'] else m['source'], grid=m['grid'])
    if m['group'] == 'SS':
        V = S.get(m['mesh'])
        if V is None: continue
        base['mesh'] = r(V.reshape(-1), 3); out.append(base); continue
    pdef(m['profile']); pcs = []
    for p in m['pieces']:
        a, b = np.array(p['a']), np.array(p['b']); d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        pcs.append(dict(a=r(a), b=r(b), w=r(web_dir(m, d), 4), part=p['part'], asm=p['assembly_mark'], cut=p['cutL']))
    base['pc'] = pcs; out.append(base)
plates = []
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] == 'plate': plates.append(dict(c=r(p['c']), u=r(p['u'], 3), v=r(p['v'], 3), s=[p['w'], p['h'], p['t']], k=i['id'], t=i['type']))
tot = round(sum(m['kg'] for m in M if not m.get('nonstructural')) + sum(i['kg_plates'] for i in C['instances']))
json.dump(dict(profiles=prof, members=out, plates=plates, conn={k: dict(title=v['title'], util=v['util']) for k, v in C['types'].items()}, total_kg=tot),
          open(os.path.join(ROOT, 'model', 'steel.json'), 'w'), separators=(',', ':'))
print('steel.json', len(out), 'members', len(plates), 'plates', f"{os.path.getsize(os.path.join(ROOT, 'model', 'steel.json')) / 1e6:.2f} MB", 'total kg', tot)
