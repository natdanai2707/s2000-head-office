"""Render IFC geometry (iso, flat shaded) for checking: python3 ifc_render.py OUT.png xmin xmax ymin ymax zmin zmax [az]"""
import sys, numpy as np, ifcopenshell, ifcopenshell.geom, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; from matplotlib.collections import PolyCollection
f = ifcopenshell.open(sys.argv[1]); out = sys.argv[2]; lim = list(map(float, sys.argv[3:9])); az = float(sys.argv[9]) if len(sys.argv) > 9 else 35
st = ifcopenshell.geom.settings(); st.set('use-world-coords', True)
col = {'IfcBeam': '#2563eb', 'IfcColumn': '#1e40af', 'IfcMember': '#0891b2', 'IfcPlate': '#f59e0b', 'IfcMechanicalFastener': '#dc2626', 'IfcSlab': '#d4d4d4'}
polys = []; L = np.array([0.4, -0.6, 0.7]); L /= np.linalg.norm(L)
c, s = np.cos(np.radians(az)), np.sin(np.radians(az))
for el in f.by_type('IfcProduct'):
    if not el.Representation or el.is_a() not in col: continue
    sh = ifcopenshell.geom.create_shape(st, el); v = np.array(sh.geometry.verts).reshape(-1, 3); t = np.array(sh.geometry.faces).reshape(-1, 3)
    if v[:, 0].max() < lim[0] or v[:, 0].min() > lim[1] or v[:, 1].max() < lim[2] or v[:, 1].min() > lim[3] or v[:, 2].max() < lim[4] or v[:, 2].min() > lim[5]: continue
    T = v[t]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    sh_ = 0.45 + 0.55 * np.abs(n @ L)
    x, y, z = T[..., 0], T[..., 1], T[..., 2]
    P = np.stack([x * c - y * s, z + 0.5 * (x * s + y * c)], -1); depth = (x * s + y * c).mean(1) - z.mean(1) * 0.3
    base = np.array(matplotlib.colors.to_rgb(col[el.is_a()]))
    for k in range(len(T)): polys.append((depth[k], P[k], np.clip(base * sh_[k], 0, 1)))
polys.sort(key=lambda p: -p[0])
fig, ax = plt.subplots(figsize=(12, 9)); ax.add_collection(PolyCollection([p[1] for p in polys], facecolors=[p[2] for p in polys], edgecolors='none'))
ax.autoscale(); ax.set_aspect('equal'); ax.axis('off'); fig.savefig(out, dpi=110, bbox_inches='tight')
