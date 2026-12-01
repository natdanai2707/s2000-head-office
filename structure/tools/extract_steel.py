"""Phase 3 step 1: pull every steel triangle out of the SketchUp DAE (materials __Color_M07_4 / Color_I05),
grouped by leaf node path, in the repo local frame (to_local of design/tools/import_dae.py). Writes structure/work/steel_raw.pkl.
Also dumps every non-steel triangle grouped by material type for clash work (arch_raw.pkl)."""
import os, sys, pickle, collections
import numpy as np, collada
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'design', 'tools')); import arch_changes
SRC = os.path.join(ROOT, 'design', 'source', 'S2000_HQ_lite3.dae')
INCH = 0.0254; X_FRONT = 246.357; Y_BAR0 = 117.886; Z_ROAD = 18.80; BAR_X0 = -1.90
def to_local(P): return np.stack([P[..., 1] - Y_BAR0 + BAR_X0, X_FRONT - P[..., 0], P[..., 2] - Z_ROAD], -1)
STEEL = {'__Color_M07_4', 'Color_I05'}
d = collada.Collada(SRC, ignore=[collada.common.DaeUnsupportedError, collada.common.DaeBrokenRefError])
MN = {m.id: m.name for m in d.materials}
ALPHA = {}
for m in d.materials:
    c = m.effect.diffuse; a = c[3] if isinstance(c, tuple) and len(c) > 3 else 1.0
    tr = m.effect.transparency if isinstance(m.effect.transparency, float) else 1.0
    ALPHA[m.id] = min(a, tr)
steel = collections.defaultdict(list); arch = collections.defaultdict(list)
def walk(node, M, path):
    for ch in node.children:
        if isinstance(ch, collada.scene.NodeNode): walk(ch.node, M @ ch.node.matrix, path + [ch.node.name or ch.node.id or ''])
        elif isinstance(ch, collada.scene.Node): walk(ch, M @ ch.matrix, path + [ch.name or ch.id or ''])
        elif isinstance(ch, collada.scene.GeometryNode):
            mm = {mn.symbol: mn.target.id for mn in ch.materials}
            for p in ch.geometry.primitives:
                if isinstance(p, collada.lineset.BoundLineSet): continue
                t = p.triangleset() if hasattr(p, 'triangleset') else p
                if getattr(t, 'vertex_index', None) is None or len(t.vertex_index) == 0 or t.vertex_index.ndim != 2 or t.vertex_index.shape[1] != 3: continue
                V = to_local((t.vertex[t.vertex_index] @ M[:3, :3].T + M[:3, 3]) * INCH)
                if V[..., 2].max() > 40: continue
                mid = mm.get(p.material, ''); name = MN.get(mid, '')
                key = '/'.join(path); V = arch_changes.apply(key, V)      # agreed architecture changes (design/tools/arch_changes.py)
                if name in STEEL: steel[key].append(V)
                else:
                    n = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]); nz = n[:, 2] / (np.linalg.norm(n, axis=1) + 1e-12)
                    ty = np.where(ALPHA.get(mid, 1) < 0.5, 'glass', np.where(nz > 0.7, 'slab', np.where(nz < -0.7, 'ceiling', 'wall')))
                    for tt in ('glass', 'slab', 'ceiling', 'wall'):
                        s = ty == tt
                        if s.any(): arch[(tt, key, name)].append(V[s])
for n in d.scene.nodes: walk(n, n.matrix, [n.name or n.id or ''])
os.makedirs(os.path.join(ROOT, 'structure', 'work'), exist_ok=True)
steel = {k: np.concatenate(v) for k, v in steel.items()}
arch = {k: np.concatenate(v) for k, v in arch.items()}
pickle.dump(steel, open(os.path.join(ROOT, 'structure', 'work', 'steel_raw.pkl'), 'wb'))
pickle.dump(arch, open(os.path.join(ROOT, 'structure', 'work', 'arch_raw.pkl'), 'wb'))
print('steel nodes', len(steel), 'tris', sum(len(v) for v in steel.values()), '| arch groups', len(arch))
