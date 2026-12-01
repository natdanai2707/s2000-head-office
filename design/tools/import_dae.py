"""S-2000 Head Office: import the SketchUp model (OPA 25691125, exported lite DAE) as THE geometry source.
design/source/S2000_HQ_lite.dae  ->  model/geo.json + geo.bin + objects.json + geo.glb  (same format as build_model.py)
Usage: python3 design/tools/import_dae.py [OUT_DIR]
Frame (same as the rest of the repo): x along the road (+x = Hat Yai / true north), y away from the road (+y = factory / true west), z up,
origin: x = 0 is 1.90 m inside the Sadao end of the bar, y = 0 is the bar front ring-beam face, z = 0 is road level.
Deterministic: same DAE -> byte-identical output.
"""
import os, sys, json, re, collections
import numpy as np, collada
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = os.path.join(ROOT, 'design', 'source', 'S2000_HQ_lite.dae')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'model')
sys.path.insert(0, os.path.dirname(__file__))
# anchors measured on the DAE (inches -> m): bar ring beams x 240.157..246.357, y 117.886..148.986, road level z 18.80
INCH = 0.0254; X_FRONT = 246.357; Y_BAR0 = 117.886; Z_ROAD = 18.80; BAR_X0 = -1.90
def to_local(P):        # P (...,3) DAE metres -> local
    return np.stack([P[..., 1] - Y_BAR0 + BAR_X0, X_FRONT - P[..., 0], P[..., 2] - Z_ROAD], -1)

d = collada.Collada(SRC, ignore=[collada.common.DaeUnsupportedError, collada.common.DaeBrokenRefError])
MINFO = {}
for m in d.materials:
    e = m.effect; c = e.diffuse
    col = list(c[:3]) if isinstance(c, tuple) else [0.7, 0.7, 0.7]
    a = c[3] if isinstance(c, tuple) and len(c) > 3 else 1.0
    tr = e.transparency if isinstance(e.transparency, float) else 1.0
    MINFO[m.id] = dict(name=m.name, color=col, alpha=float(min(a, tr)))
prims = []   # (path, material id, tris local)
def walk(node, M, path):
    for ch in node.children:
        if isinstance(ch, collada.scene.NodeNode):
            walk(ch.node, M @ ch.node.matrix, path + [getattr(ch.node, 'name', None) or ch.node.id or ''])
        elif isinstance(ch, collada.scene.Node):
            walk(ch, M @ ch.matrix, path + [getattr(ch, 'name', None) or ch.id or ''])
        elif isinstance(ch, collada.scene.GeometryNode):
            mm = {mn.symbol: mn.target.id for mn in ch.materials}
            for p in ch.geometry.primitives:
                if isinstance(p, collada.lineset.BoundLineSet): continue
                t = p.triangleset() if hasattr(p, 'triangleset') else p
                if getattr(t, 'vertex_index', None) is None or len(t.vertex_index) == 0 or t.vertex_index.ndim != 2 or t.vertex_index.shape[1] != 3: continue
                V = t.vertex[t.vertex_index] @ M[:3, :3].T + M[:3, 3]
                prims.append(('/'.join(path), mm.get(p.material, ''), to_local(V * INCH)))
for n in d.scene.nodes: walk(n, n.matrix, [getattr(n, 'name', None) or n.id or ''])

# true SketchUp colours (textured materials carry their average texture colour), dumped from SketchUp Ruby:
# design/source/sketchup_materials.json  [{name, display_name, rgb[0-255], alpha, textured}]
SUMAT = {}
_mp = os.path.join(ROOT, 'design', 'source', 'sketchup_materials.json')
if os.path.exists(_mp):
    norm = lambda t: re.sub('[^a-z0-9]', '', t.lower())
    for e in json.load(open(_mp)):
        for nm in (e['name'], e.get('display_name', '')):
            SUMAT.setdefault(norm(nm), e)
    for mid, mi in MINFO.items():
        if mi['name'] == 'material': continue      # SketchUp default face material (white) keeps its DAE colour
        base = re.sub(r'_\d+$', '', mi['name'])
        e = SUMAT.get(norm(mi['name'])) or SUMAT.get(norm(base))
        if e: mi['color'] = [c / 255 for c in e['rgb']]; mi['alpha'] = float(e['alpha']); mi['su'] = e['name']
# texture average colours of the SketchUp textured export (file stem = DAE material name); they win over the name-matched list
_tp = os.path.join(ROOT, 'design', 'source', 'texture_avg.json')
TEXAVG = json.load(open(_tp)) if os.path.exists(_tp) else {}
for mid, mi in MINFO.items():
    if mi['name'] in TEXAVG and mi['name'] != 'material': mi['color'] = [c / 255 for c in TEXAVG[mi['name']]]; mi['tex_avg'] = True
def srgb2lin(c): return round(((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92, 4)
MATS = {}; mkey = {}
for mid, mi in sorted(MINFO.items()):
    glass = 1.0 if mi['alpha'] < 0.5 else 0.0
    col = [srgb2lin(c) for c in mi['color']]
    k = f"{re.sub('[^A-Za-z0-9_.-]', '_', mi['name'])}#({col[0]}, {col[1]}, {col[2]})|0.6|0.2|{glass}|0"
    MATS[k] = dict(color=col, rough=0.6, metal=0.2, glass=glass, emit=0.0, names=[mi['name']]); mkey[mid] = k
# site ground: SketchUp paints it with the textured 'Material' (texture average 142/134/96); the untextured DAE calls it 'material'
# like the white default faces, so flat top-level site groups (whole group within 1.5 m of road level) get the ground colour.
GCOL = [srgb2lin(c / 255) for c in (142, 134, 96)]
GROUND = f"site_ground#({GCOL[0]}, {GCOL[1]}, {GCOL[2]})|0.9|0|0|0"
MATS[GROUND] = dict(color=GCOL, rough=0.9, metal=0, glass=0, emit=0, names=['Material (site ground)'])
TOPZ = collections.defaultdict(lambda: [1e9, -1e9])
for path, mid, V in prims:
    t = path.split('/')[1] if '/' in path else path; zz = TOPZ[t]; zz[0] = min(zz[0], V[..., 2].min()); zz[1] = max(zz[1], V[..., 2].max())
FLAT_SITE = {t for t, (a, b) in TOPZ.items() if b < 1.5 and b - a < 2.0}
DEF = 'default#(0.5, 0.5, 0.5)|0.7|0|0|0'; MATS[DEF] = dict(color=[0.5, 0.5, 0.5], rough=0.7, metal=0, glass=0, emit=0, names=['default'])
STEEL_MATS = {'__Color_M07_4', 'Color_I05'}

# ---------------- objects = node path up to depth 3; doors found by their size, never by a list
objs = collections.OrderedDict()
for path, mid, V in prims:
    zmax = V[..., 2].max()
    if zmax > 40: continue                                   # stray geometry floating at +54 m in the SketchUp file
    key = '/'.join(path.split('/')[:4])
    objs.setdefault(key, []).append((mid, V))
DEFCOUNT = collections.Counter(k.split('/')[-1] for k in objs if 'Component' in k.split('/')[-1])
def classify_obj(key, parts):
    allv = np.concatenate([V.reshape(-1, 3) for _, V in parts]); mn, mx = allv.min(0), allv.max(0); ext = mx - mn
    h = ext[2]; a, b = sorted(ext[:2])
    repeated = DEFCOUNT.get(key.split('/')[-1], 0) >= 8          # rows of identical units are cabinets, not doors
    if 1.9 < h < 2.7 and a < 0.45 and 0.6 < b < 2.0 and mn[2] > 0.0 and not repeated: return 'door', mn, mx
    if 'instance_944' in key: return 'factory', mn, mx
    return None, mn, mx

def tri_type(V, mid, objtype, key):
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12; nz = n[:, 2] / L
    name = MINFO.get(mid, {}).get('name', '')
    glass = MINFO.get(mid, {}).get('alpha', 1) < 0.5
    out = np.empty(len(V), object)
    if objtype in ('door', 'factory'):
        out[:] = objtype
        if objtype == 'factory': out[nz > 0.7] = 'slab'
        return out
    if glass:
        out[:] = 'glass'; return out
    out[:] = 'steel' if name in STEEL_MATS else 'wall'
    out[nz > 0.7] = 'slab'
    out[nz < -0.7] = 'ceiling'
    return out

groups = collections.defaultdict(list); meta = []
for oi, (key, parts) in enumerate(objs.items()):
    otype, mn, mx = classify_obj(key, parts)
    o = dict(id=oi, name=key.replace('SketchUp/', ''), type=otype or 'mixed', floor='', room='', ranges=[], bbox=[round(float(v), 3) for v in (*mn, *mx)])
    if otype == 'door': o.update(open=True, clear_w=round(float(max(mx[0] - mn[0], mx[1] - mn[1])), 3), z=[round(float(mn[2]), 3), round(float(mx[2]), 3)])
    meta.append(o)
    for mid, V in parts:
        tt = tri_type(V, mid, otype, key)
        mk_ = mkey.get(mid, DEF)
        if MINFO.get(mid, {}).get('name') == 'material' and key.split('/')[1] in FLAT_SITE: mk_ = GROUND
        for ty in sorted(set(tt)):
            groups[(mk_, ty)].append((oi, V[tt == ty]))
    if not otype:
        cnt = collections.Counter(); [cnt.update(tri_type(V, mid, None, key)) for mid, V in parts]; o['type'] = cnt.most_common(1)[0][0]

os.makedirs(OUT, exist_ok=True)
buf = bytearray(); js = []
def pad():
    while len(buf) % 4: buf.append(0)
for ci, (mk, ty) in enumerate(sorted(groups)):
    T = np.concatenate([V for _, V in groups[(mk, ty)]]).astype(np.float64)
    # weld identical vertices to keep geo.bin small
    v = T.reshape(-1, 3); q = np.round(v, 4); uq, inv = np.unique(q, axis=0, return_inverse=True); f = inv.reshape(-1, 3)
    nf = 0
    for oi, V in groups[(mk, ty)]:
        meta[oi]['ranges'].append([ci, nf, len(V)]); nf += len(V)
    mn = uq.min(0); ex = np.maximum(uq.max(0) - mn, 1e-5)
    qv = np.round((uq - mn) / ex * 65535).astype(np.uint16)
    e = dict(k=mk, ty=ty, p=len(buf), n=len(uq)); buf += qv.tobytes(); pad()
    big = len(uq) > 65535; e['i'] = len(buf); e['c'] = int(f.size); e['b'] = 1 if big else 0
    buf += f.astype(np.uint32 if big else np.uint16).tobytes(); pad()
    e['mn'] = [round(float(x), 5) for x in mn]; e['ex'] = [round(float(x), 6) for x in ex]; js.append(e)
open(os.path.join(OUT, 'geo.bin'), 'wb').write(bytes(buf))
json.dump(dict(mats=MATS, chunks=js, source='SketchUp S-2000_HEAD-OFFICE_OPA_25691125 (lite DAE)',
               frame=dict(x='along road, +x = true north (Hat Yai)', y='+y = away from road = true west (factory)', z='up, 0 = road')),
          open(os.path.join(OUT, 'geo.json'), 'w'), separators=(',', ':'))
json.dump(dict(objects=meta, rooms=[]), open(os.path.join(OUT, 'objects.json'), 'w'), separators=(',', ':'))
c = collections.Counter(); [c.update({ty: sum(len(V) for _, V in g)}) for (mk, ty), g in groups.items()]
print('objects', len(meta), 'doors', sum(o['type'] == 'door' for o in meta), 'tris by type', dict(c), f'geo.bin {len(buf)/1e6:.2f} MB')
