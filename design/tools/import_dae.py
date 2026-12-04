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
SRC = os.path.join(ROOT, 'design', 'source', 'S2000_HQ_lite3.dae')   # stripped, group colours baked onto faces, double-sided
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
# ---------------- architecture changes agreed with Surf (design/tools/arch_changes.py, shared with structure/tools/extract_steel.py)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import arch_changes
for key in list(objs):
    objs[key] = [(mid, W) for mid, W in ((mid, arch_changes.apply_all(key, V)) for mid, V in objs[key]) if len(W)]
    if not objs[key]: del objs[key]
_byname = {mi['name']: mid for mid, mi in sorted(MINFO.items())}
for key, ms, V in arch_changes.extra():                          # new geometry (windows, tanks, wall end caps)
    if isinstance(ms, str): mid = _byname[ms]
    else:
        mid = 'arch_' + ms['name']
        if mid not in MINFO:
            MINFO[mid] = dict(name=ms['name'], color=ms['color'], alpha=ms['alpha']); col = [srgb2lin(c) for c in ms['color']]
            k = f"{ms['name']}#({col[0]}, {col[1]}, {col[2]})|0.5|0.3|0|0"; MATS[k] = dict(color=col, rough=0.5, metal=0.3, glass=0, emit=0, names=[ms['name']]); mkey[mid] = k
    objs.setdefault(key, []).append((mid, V))
DEFCOUNT = collections.Counter(k.split('/')[-1] for k in objs if 'Component' in k.split('/')[-1])
def classify_obj(key, parts):
    allv = np.concatenate([V.reshape(-1, 3) for _, V in parts]); mn, mx = allv.min(0), allv.max(0); ext = mx - mn
    h = ext[2]; a, b = sorted(ext[:2])
    repeated = DEFCOUNT.get(key.split('/')[-1], 0) >= 8          # rows of identical units are cabinets, not doors
    if 1.9 < h < 2.7 and a < 0.45 and 0.6 < b < 2.0 and mn[2] > 0.0 and not repeated: return 'door', mn, mx
    if 'instance_2434' in key: return 'factory', mn, mx                 # the existing factory shell (its own layer)
    if key.startswith('factory_machines/'): return 'machine', mn, mx     # machinery from the factory layout DWG
    return None, mn, mx

def tri_type(V, mid, objtype, key):
    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12; nz = n[:, 2] / L
    name = MINFO.get(mid, {}).get('name', '')
    glass = MINFO.get(mid, {}).get('alpha', 1) < 0.5
    out = np.empty(len(V), object)
    if objtype in ('door', 'factory', 'machine'):
        out[:] = objtype
        if objtype == 'factory': out[(nz > 0.7) & (V[:, :, 2].max(1) < 1.0)] = 'slab'      # floor only; the roof hides with the shell
        return out
    if glass:
        out[:] = 'glass'; return out
    out[:] = 'steel' if name in STEEL_MATS else 'wall'
    out[nz > 0.7] = 'slab'
    out[nz < -0.7] = 'ceiling'
    return out

# ---------------- roof vs floor: an up face above +2.0 with nothing over it is roof; the faces right under a roof face (< 1.5 m) are roof too
def roof_pass(items):
    """items: list of (oi, mid, V, tt) -> relabels tt in place."""
    allT = np.concatenate([V for _, _, V, tt in items if len(V)]); glassT = None
    owner = np.concatenate([np.full(len(V), k) for k, (_, _, V, tt) in enumerate(items) if len(V)])
    lid = np.concatenate([np.arange(len(V)) for _, _, V, tt in items if len(V)])
    C = 1.0; mn = allT[..., :2].min(1); mx = allT[..., :2].max(1)
    grid = collections.defaultdict(list)
    for i in range(len(allT)):
        for gx in range(int(np.floor(mn[i, 0] / C)), int(np.floor(mx[i, 0] / C)) + 1):
            for gy in range(int(np.floor(mn[i, 1] / C)), int(np.floor(mx[i, 1] / C)) + 1): grid[(gx, gy)].append(i)
    grid = {k: np.array(v) for k, v in grid.items()}
    A, B, Cc = allT[:, 0], allT[:, 1], allT[:, 2]
    def hits_above(p, skip, lo=0.02):
        cand = grid.get((int(np.floor(p[0] / C)), int(np.floor(p[1] / C))))
        if cand is None: return np.array([], int), np.array([])
        cand = cand[cand != skip]
        a, b, c = A[cand], B[cand], Cc[cand]
        v0 = c[:, :2] - a[:, :2]; v1 = b[:, :2] - a[:, :2]; v2 = p[:2] - a[:, :2]
        d00 = (v0 * v0).sum(1); d01 = (v0 * v1).sum(1); d11 = (v1 * v1).sum(1); d20 = (v2 * v0).sum(1); d21 = (v2 * v1).sum(1)
        den = d00 * d11 - d01 * d01; ok = np.abs(den) > 1e-12; den[~ok] = 1
        u = (d11 * d20 - d01 * d21) / den; v = (d00 * d21 - d01 * d20) / den
        ins = ok & (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        z = a[:, 2] + u * (c[:, 2] - a[:, 2]) + v * (b[:, 2] - a[:, 2])
        sel = ins & (z > p[2] + lo)
        return cand[sel], z[sel]
    roof = np.zeros(len(allT), bool)
    n = np.cross(B - A, Cc - A); nz = n[:, 2] / (np.linalg.norm(n, axis=1) + 1e-12); cen = (A + B + Cc) / 3
    OID = np.array([items[k][0] for k in owner])
    tt_all = np.concatenate([tt for _, _, V, tt in items if len(V)])
    for i in np.where((tt_all == 'slab') & (cen[:, 2] > 2.0))[0]:
        h, _ = hits_above(cen[i], i)
        if len(h) == 0: roof[i] = True
    # small exposed tops (stair treads, landings, sills) are not roof: an object needs >= 4 m2 of exposed top
    area = np.linalg.norm(n, axis=1) / 2; oid = np.array([items[k][0] for k in owner])
    ex = collections.defaultdict(float)
    for i in np.where(roof)[0]: ex[oid[i]] += area[i]
    small = {k for k, v in ex.items() if v < 4.0}
    if small: roof[np.isin(oid, list(small))] = False
    # faces inside the roof build-up: the first face above (same plane included) is roof and less than 1 m up; two passes (layers)
    for _ in range(2):
        for i in np.where(np.isin(tt_all, ('ceiling', 'slab')) & (cen[:, 2] > 2.0) & ~roof)[0]:
            h, z = hits_above(cen[i], i, -0.01)
            dz = z - cen[i, 2]
            near = h[(dz < 1.0) | ((dz < 1.5) & (OID[h] == OID[i]))]      # 1.5 m only inside the roof's own object (lifted bar roof box)
            if len(near) and roof[near].any(): roof[i] = True
    for i in np.where(roof)[0]: items[owner[i]][3][lid[i]] = 'roof'

groups = collections.defaultdict(list); meta = []; ITEMS = []
for oi, (key, parts) in enumerate(objs.items()):
    otype, mn, mx = classify_obj(key, parts)
    o = dict(id=oi, name=key.replace('SketchUp/', ''), type=otype or 'mixed', floor='', room='', ranges=[], bbox=[round(float(v), 3) for v in (*mn, *mx)])
    if otype == 'door': o.update(open=True, clear_w=round(float(max(mx[0] - mn[0], mx[1] - mn[1])), 3), z=[round(float(mn[2]), 3), round(float(mx[2]), 3)])
    meta.append(o)
    for mid, V in parts:
        ITEMS.append((oi, mid, V, tri_type(V, mid, otype, key)))
roof_pass(ITEMS)

# ---------------- coplanar overlaps between different objects (or materials of one object) flicker (z-fighting): the smaller object's faces move 6 mm along their normal (> 2 mm quantisation of geo.bin)
def coplanar_pass(items, step=0.2, tol=0.004, shift=0.006):
    cells = collections.defaultdict(list); area = collections.Counter()
    for k, (oi, mid, V, tt) in enumerate(items):
        if not len(V) or MINFO.get(mid, {}).get('alpha', 1) < 0.5: continue
        n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12; nz = n[:, 2] / L
        for t in np.where(np.abs(nz) > 0.99)[0]:
            tri = V[t]; mn = tri[:, :2].min(0); mx = tri[:, :2].max(0)
            xs = np.arange(np.floor(mn[0] / step) * step + step / 2, mx[0], step); ys = np.arange(np.floor(mn[1] / step) * step + step / 2, mx[1], step)
            if not len(xs) or not len(ys) or len(xs) * len(ys) > 200000: continue
            X, Y = np.meshgrid(xs, ys); P = np.c_[X.ravel(), Y.ravel()]
            a0 = tri[0, :2]; v0 = tri[2, :2] - a0; v1 = tri[1, :2] - a0; v2 = P - a0
            d00 = v0 @ v0; d01 = v0 @ v1; d11 = v1 @ v1; den = d00 * d11 - d01 * d01
            if abs(den) < 1e-12: continue
            u = (d11 * (v2 @ v0) - d01 * (v2 @ v1)) / den; w = (d00 * (v2 @ v1) - d01 * (v2 @ v0)) / den
            ins = (u >= 0) & (w >= 0) & (u + w <= 1)
            zk = int(round(tri[:, 2].mean() / tol)); sg = 1 if nz[t] > 0 else -1
            for px, py in P[ins]: cells[(int(round(px / step)), int(round(py / step)), zk, sg)].append(((oi, mid), k, t))
            area[(oi, mid)] += 0.5 * L[t]
    move = collections.defaultdict(set); pairs = collections.Counter()
    for key, lst in cells.items():
        objs = {x[0] for x in lst}
        if len(objs) < 2: continue
        small = min(objs, key=lambda q: (area[q], q))
        for oi, k, t in lst:
            if oi == small: move[k].add(t)
        pairs[tuple(sorted(objs))] += 1
    for k, ts in move.items():
        oi, mid, V, tt = items[k]; V = V.copy()
        for t in ts:
            n = np.cross(V[t, 1] - V[t, 0], V[t, 2] - V[t, 0]); n /= np.linalg.norm(n) + 1e-12; V[t] = V[t] + n * shift
        items[k] = (oi, mid, V, tt)
    return pairs
_cp = coplanar_pass(ITEMS)
print('coplanar overlaps fixed:', len(_cp), 'object pairs,', round(sum(_cp.values()) * 0.04, 1), 'm2')
# existing factory cladding: olive green in the SketchUp model -> aluzinc sheet (owner, 2026-12-04); colour 178/182/186 [ASSUMED]
ALZ_RGB = [178 / 255, 182 / 255, 186 / 255]; ALZ_C = [srgb2lin(c) for c in ALZ_RGB]
ALZ = f"aluzinc_sheet#({ALZ_C[0]}, {ALZ_C[1]}, {ALZ_C[2]})|0.45|0.5|0|0"
MATS[ALZ] = dict(color=ALZ_C, rough=0.45, metal=0.5, glass=0, emit=0, names=['aluzinc_sheet'])
for oi, mid, V, tt in ITEMS:
    mk_ = mkey.get(mid, DEF)
    for ty in sorted(set(tt)):
        mk2 = ALZ if ty == 'factory' and MATS[mk_]['names'][0] == 'material_0' else mk_
        groups[(mk2, ty)].append((oi, V[tt == ty]))
OCNT = collections.defaultdict(collections.Counter)
for oi, mid, V, tt in ITEMS: OCNT[oi].update(tt)
for o in meta:
    if o['type'] == 'mixed': o['type'] = OCNT[o['id']].most_common(1)[0][0]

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
json.dump(dict(mats=MATS, chunks=js, doublesided=True, source='SketchUp S-2000_HEAD-OFFICE_OPA_25691125 (lite DAE)',
               frame=dict(x='along road, +x = true north (Hat Yai)', y='+y = away from road = true west (factory)', z='up, 0 = road')),
          open(os.path.join(OUT, 'geo.json'), 'w'), separators=(',', ':'))
json.dump(dict(objects=meta, rooms=[]), open(os.path.join(OUT, 'objects.json'), 'w'), separators=(',', ':'))
c = collections.Counter(); [c.update({ty: sum(len(V) for _, V in g)}) for (mk, ty), g in groups.items()]
print('objects', len(meta), 'doors', sum(o['type'] == 'door' for o in meta), 'tris by type', dict(c), f'geo.bin {len(buf)/1e6:.2f} MB')
