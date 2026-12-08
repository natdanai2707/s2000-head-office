"""Export the steel BIM for the /model/ viewer: model/steel.json (members with profile geometry, utilisation, weights,
connection plates, spiral stair meshes). Run after fab.py / connections.py."""
import os, sys, json, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); M = D['members']
C = json.load(open(os.path.join(SD, 'model', 'connections.json')))
S = pickle.load(open(os.path.join(SD, 'work', 'steel_raw.pkl'), 'rb'))
r = lambda v, n=3: [round(float(x), n) for x in v]
prof = {}
def pdef(name):
    if name not in prof:
        s = sec(name); prof[name] = dict(shape=s['shape'], H=s['H'], B=s['B'], tw=s['tw'], tf=s['tf'], C=s.get('C', 0), kgm=s['kgm'])
    return name
def web_dir(m, d):
    if m.get('wdir'): return np.array(m['wdir'], float)
    if abs(d[2]) > 0.95: return np.array([1.0, 0, 0])
    if m['group'] == 'BAR' and m['role'] == 'diagonal': v = np.cross(d, [0, 1, 0]); return v / np.linalg.norm(v)
    v = np.array([0, 0, 1.0]) - d * d[2]; return v / np.linalg.norm(v)
from shapely.geometry import Polygon
from shapely.ops import triangulate
def outline(name):
    sc = sec(name); k = 0.001; H, B, tw, tf = sc['H'] * k, sc['B'] * k, sc['tw'] * k, sc['tf'] * k
    if sc['shape'] == 'H':
        return Polygon([(-B / 2, -H / 2), (B / 2, -H / 2), (B / 2, -H / 2 + tf), (tw / 2, -H / 2 + tf), (tw / 2, H / 2 - tf), (B / 2, H / 2 - tf), (B / 2, H / 2), (-B / 2, H / 2),
                        (-B / 2, H / 2 - tf), (-tw / 2, H / 2 - tf), (-tw / 2, -H / 2 + tf), (-B / 2, -H / 2 + tf)])
    if sc['shape'] == 'RHS':
        return Polygon([(-B / 2, -H / 2), (B / 2, -H / 2), (B / 2, H / 2), (-B / 2, H / 2)], [[(-B / 2 + tw, -H / 2 + tw), (B / 2 - tw, -H / 2 + tw), (B / 2 - tw, H / 2 - tw), (-B / 2 + tw, H / 2 - tw)]])
    return Polygon([(-B / 2, -H / 2), (B / 2, -H / 2), (B / 2, H / 2), (-B / 2, H / 2)])
def clipped_mesh(name, a, b, xr, w, cuts):
    """Extruded profile clipped by planes; a plane whose normal points against the axis trims the start, else the end.
    Several planes at one end (double cut) give a creased end: the outline is split along each crease."""
    from shapely.geometry import LineString
    from shapely.ops import split
    d = (b - a) / np.linalg.norm(b - a)
    P = [(np.array(cp), np.array(cn)) for cp, cn in cuts]
    def tt(q2, k):
        cp, cn = P[k]; base = a + xr * q2[0] + w * q2[1]; return np.dot(cp - base, cn) / np.dot(d, cn)
    S = [k for k in range(len(P)) if np.dot(d, P[k][1]) < 0]; E = [k for k in range(len(P)) if np.dot(d, P[k][1]) > 0]
    def tend(q2, end): return max(tt(q2, k) for k in S) if end == 0 else min(tt(q2, k) for k in E)
    def pt(q2, end): return a + xr * q2[0] + w * q2[1] + d * tend(q2, end)
    poly = outline(name)
    lines = []                                         # crease lines in profile coordinates (linear: tt_i = tt_j)
    for grp in (S, E):
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                f = lambda q, i=grp[i], j=grp[j]: tt(q, i) - tt(q, j)
                c0 = f((0, 0)); gx = f((1, 0)) - c0; gy = f((0, 1)) - c0
                if abs(gx) + abs(gy) < 1e-12: continue
                if abs(gy) > abs(gx): L = LineString([(-5, -(c0 + gx * -5) / gy), (5, -(c0 + gx * 5) / gy)])
                else: L = LineString([(-(c0 + gy * -5) / gx, -5), (-(c0 + gy * 5) / gx, 5)])
                lines.append(L)
    pieces = [poly]
    for L in lines:
        nxt = []
        for pg in pieces:
            try: nxt += list(split(pg, L).geoms)
            except Exception: nxt.append(pg)
        pieces = nxt
    out = []
    for pg in pieces:
        rings = [list(pg.exterior.coords)[:-1]] + [list(r.coords)[:-1] for r in pg.interiors]
        tris = [t for t in triangulate(pg) if pg.contains(t.representative_point())]
        for ring in rings:
            for i in range(len(ring)):
                p0, p1 = ring[i], ring[(i + 1) % len(ring)]
                if not poly.exterior.distance(LineString([p0, p1]).centroid) < 1e-7 and not any(r.distance(LineString([p0, p1]).centroid) < 1e-7 for r in poly.interiors): continue   # internal split edge
                A0, A1, B0, B1 = pt(p0, 0), pt(p1, 0), pt(p0, 1), pt(p1, 1)
                out += [A0, A1, B1, A0, B1, B0]
        for t in tris:
            c = list(t.exterior.coords)[:3]
            out += [pt(c[0], 0), pt(c[1], 0), pt(c[2], 0), pt(c[0], 1), pt(c[1], 1), pt(c[2], 1)]
    return r(np.array(out).reshape(-1), 4)
GN = dict(BAR='Bar 2F truss', CR='Common roof', CP='Carports', SS='Spiral stair', MS='Main stair', SP='Spiral stair')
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
    if len(m['pieces']) == 1 and m['pieces'][0].get('cuts'):
        p = m['pieces'][0]; a, b = np.array(p['a']), np.array(p['b']); d = (b - a) / np.linalg.norm(b - a); w = web_dir(m, d); xr = np.cross(w, d)
        base.update(mesh=clipped_mesh(m['profile'], a, b, xr, w, p['cuts']), part=p['part'], asm=p['assembly_mark'], cut=p['cutL']); out.append(base); continue
    for p in m['pieces']:
        a, b = np.array(p['a']), np.array(p['b']); d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        pcs.append(dict(a=r(a), b=r(b), w=r(web_dir(m, d), 4), part=p['part'], asm=p['assembly_mark'], cut=p['cutL']))
    base['pc'] = pcs; out.append(base)
plates = []
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] == 'plate': plates.append(dict(c=r(p['c']), u=r(p['u'], 3), v=r(p['v'], 3), s=[p['w'], p['h'], p['t']], k=i['id'], t=i['type']))
tot = round(sum(m['kg'] for m in M if not m.get('nonstructural')) + sum(i['kg_plates'] for i in C['instances']))
_rcp = os.path.join(SD, 'model', 'rc.json'); RCB = json.load(open(_rcp))['boxes'] if os.path.exists(_rcp) and os.environ.get('S2K_OPT') == 'C' else []
json.dump(dict(profiles=prof, members=out, plates=plates, rc=RCB, conn={k: dict(title=v['title'], util=v['util']) for k, v in C['types'].items()}, total_kg=tot),
          open(os.path.join(MD, 'steel.json'), 'w'), separators=(',', ':'))
print('steel.json', len(out), 'members', len(plates), 'plates', f"{os.path.getsize(os.path.join(MD, 'steel.json')) / 1e6:.2f} MB", 'total kg', tot)
