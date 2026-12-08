"""Close-up contact sheet of typical connections, rendered from the IFC (triangles clipped to a box around each joint).
Usage: python3 structure/tools/conn_views.py OUT.png"""
import sys, os, json, numpy as np, ifcopenshell, ifcopenshell.geom, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
f = ifcopenshell.open(os.path.join(SD, 'out', 'S2000_HQ_steel.ifc'))
st = ifcopenshell.geom.settings(); st.set('use-world-coords', True)
col = {'IfcBeam': '#3b6fb6', 'IfcColumn': '#1e3a8a', 'IfcMember': '#0e7490', 'IfcPlate': '#f59e0b', 'IfcMechanicalFastener': '#dc2626'}
TRI = []
for el in f.by_type('IfcProduct'):
    if not el.Representation or el.is_a() not in col: continue
    sh = ifcopenshell.geom.create_shape(st, el); v = np.array(sh.geometry.verts).reshape(-1, 3); t = np.array(sh.geometry.faces).reshape(-1, 3)
    TRI.append((v[t], col[el.is_a()]))
VIEWS = [('Bar corner 12/A top (ring + end beam + EV)', (29.05, 0.15, 7.0), 0.75, 40, 25), ('Bar corner 1/B bottom + column C4? (ring)', (-1.75, 6.05, 3.45), 0.75, -140, 25),
         ('Truss node 3/A bottom: post, diagonals, joist fin plate', (4.05, 0.15, 3.45), 0.7, 30, 20), ('Joist FJ mid-panel to chord', (5.50, 0.15, 3.45), 0.55, 60, 25),
         ('Pier bearing 10/A (stool + cap)', (23.25, 0.15, 3.25), 0.6, 35, 15), ('Chord splice x 10.30 top front', (10.30, 0.15, 7.05), 0.6, 35, 25),
         ('Column C4 top 10/B (cap under chord)', (23.25, 6.05, 3.30), 0.6, -140, 15), ('Annex bracket 10/B (fin plate, AD gusset)', (23.25, 6.6, 3.5), 0.9, -120, 20),
         ('G1 to back post 5/B + EB to chord', (9.75, 6.3, 4.6), 1.6, -130, 20), ('Portal knee + knee brace (y 14.83)', (10.3, 14.83, 6.7), 0.9, 20, 10),
         ('Carport column top + knee brace', (-2.4, 6.0, 2.3), 0.9, 25, 10), ('Carport base BP2', (-2.0, 6.0, 0.0), 0.5, 30, 25)]
def render(ax, c, R, az, el):
    c = np.array(c); polys = []; L = np.array([0.3, -0.5, 0.8]); L /= np.linalg.norm(L)
    a, e = np.radians(az), np.radians(el)
    right = np.array([np.cos(a), -np.sin(a), 0]); fwd = np.array([np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), np.sin(e)]); up = np.cross(right, fwd)
    for T, cc in TRI:
        m = np.all(T.max(1) >= c - R, axis=1) & np.all(T.min(1) <= c + R, axis=1)
        if not m.any(): continue
        T = T[m]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        sh = 0.45 + 0.55 * np.abs(n @ L); base = np.array(matplotlib.colors.to_rgb(cc))
        P = np.stack([(T - c) @ right, (T - c) @ up], -1); d = ((T - c) @ fwd).mean(1)
        for k in range(len(T)): polys.append((d[k], P[k], np.clip(base * sh[k], 0, 1)))
    polys.sort(key=lambda p: p[0])
    ax.add_collection(PolyCollection([p[1] for p in polys], facecolors=[p[2] for p in polys], edgecolors=[tuple(p[2] * 0.6) for p in polys], linewidths=0.1))
    ax.set_xlim(-R, R); ax.set_ylim(-R, R); ax.set_aspect('equal'); ax.axis('off')
fig, axs = plt.subplots(3, 4, figsize=(20, 15))
for ax, (t, c, R, az, el) in zip(axs.flat, VIEWS): render(ax, c, R, az, el); ax.set_title(t, fontsize=9)
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=90)
