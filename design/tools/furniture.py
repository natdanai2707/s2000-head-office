"""Furniture layer (tables + chairs) -> model/furniture.json, for the 3D viewer and walk mode.
The lite DAE had all furniture stripped in SketchUp (DESIGN_STATE), so the layout here follows the room plan in params.yaml
and the drawing furniture of build_model.py: office benches, meeting tables, CEO / manager desks, common-space tables, pantry.
Every set (desk + chair, table + its chairs) is tested against the DAE walls / glass / doors / stairs / steel and the BIM steel;
a set that clashes is dropped, and nothing is placed in a door swing zone. Report: design/tools/FURNITURE.md (via stdout)."""
import os, json, math
import numpy as np, yaml
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
P = yaml.safe_load(open(os.path.join(ROOT, 'design', 'params.yaml')))
g = json.load(open(os.path.join(ROOT, 'model', 'geo.json'))); objs = json.load(open(os.path.join(ROOT, 'model', 'objects.json')))['objects']
binb = open(os.path.join(ROOT, 'model', 'geo.bin'), 'rb').read()
F1, F2 = 0.59, 3.69
# ------------------------------------------------------------------ obstacles: DAE triangles (not floors/ceilings/roof) + BIM steel boxes
CH = {}
def tris(ci):
    if ci not in CH:
        ch = g['chunks'][ci]; q = np.frombuffer(binb, np.uint16, ch['n'] * 3, ch['p']).reshape(-1, 3).astype(float)
        v = np.array(ch['mn']) + q / 65535 * np.array(ch['ex'])
        idx = np.frombuffer(binb, np.uint32 if ch['b'] else np.uint16, ch['c'], ch['i']); CH[ci] = v[idx].reshape(-1, 3, 3)
    return CH[ci]
T = []
for ob in objs:
    if ob['type'] in ('ceiling', 'roof'): continue
    b = ob['bbox']
    if b[4] < 0 or b[1] > 25 or b[5] < 0.3 or b[2] > 5.0: continue
    for ci, a, n in ob['ranges']: T.append(tris(ci)[a:a + n])
T = np.concatenate(T)
nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nl = np.linalg.norm(nrm, axis=1)
T = T[nl > 1e-9]; nrm = nrm[nl > 1e-9] / nl[nl > 1e-9, None]
T = T[np.abs(nrm[:, 2]) < 0.9]                           # vertical faces only: floors under the furniture are not clashes
TMN, TMX = T.min(1), T.max(1)
SB = []                                                  # BIM steel member boxes (axis-aligned hull of each piece)
for m in json.load(open(os.path.join(ROOT, 'model', 'steel.json')))['members']:
    for pc in m.get('pc', []):
        a, b = np.array(pc['a']), np.array(pc['b']); r = 0.12
        SB.append((np.minimum(a, b) - r, np.maximum(a, b) + r))
def tri_box(tri, c, h):
    """SAT triangle vs AABB (centre c, half size h)."""
    v = tri - c; e = [v[1] - v[0], v[2] - v[1], v[0] - v[2]]
    for i in range(3):
        if v[:, i].min() > h[i] or v[:, i].max() < -h[i]: return False
    n = np.cross(e[0], e[1]); r = np.abs(n) @ h
    if abs(n @ v[0]) > r: return False
    for ei in e:
        for ax in np.eye(3):
            a = np.cross(ax, ei)
            if not a.any(): continue
            p = v @ a; r = np.abs(a) @ h
            if p.min() > r or p.max() < -r: return False
    return True
def clash(boxes):
    for b in boxes:
        mn = np.array(b['c']) - np.array(b['s']) / 2 + 0.01; mx = np.array(b['c']) + np.array(b['s']) / 2 - 0.01
        sel = np.where((TMN <= mx).all(1) & (TMX >= mn).all(1))[0]
        c, h = (mn + mx) / 2, (mx - mn) / 2
        for k in sel:
            if tri_box(T[k], c, h): return 'DAE'
        for smn, smx in SB:
            if (smn <= mx).all() and (smx >= mn).all(): return 'steel'
    return None
# door swing zones: 1.0 m deep each side, door width + 0.2
DZ = []
for key, zf in (('doors_1f', F1), ('doors_2f', F2)):
    for ax, c, a, b, room, kind in P[key]:
        DZ.append((zf, (c - 1.0, c + 1.0, a - 0.1, b + 0.1) if ax == 'x' else (a - 0.1, b + 0.1, c - 1.0, c + 1.0)))
for ob in objs:
    if ob['type'] != 'door': continue
    bb = ob['bbox']; DZ.append((ob['z'][0], (bb[0] - 0.9, bb[3] + 0.9, bb[1] - 0.9, bb[4] + 0.9)))
def in_door(boxes, zf):
    for b in boxes:
        x0, x1 = b['c'][0] - b['s'][0] / 2, b['c'][0] + b['s'][0] / 2; y0, y1 = b['c'][1] - b['s'][1] / 2, b['c'][1] + b['s'][1] / 2
        for dz, (a0, a1, b0, b1) in DZ:
            if abs(dz - zf) < 0.6 and x0 < a1 and x1 > a0 and y0 < b1 and y1 > b0: return True
    return False
# ------------------------------------------------------------------ parts
def bx(m, x0, x1, y0, y1, z0, z1): return dict(m=m, c=[round((x0 + x1) / 2, 3), round((y0 + y1) / 2, 3), round((z0 + z1) / 2, 3)], s=[round(x1 - x0, 3), round(y1 - y0, 3), round(z1 - z0, 3)])
def chair(cx, cy, z, face, kind='task'):
    """face: direction the sitter looks, (fx, fy) unit axis. Task chair: seat, back, gas post, star base."""
    fx, fy = face; w = 0.48; o = []
    o.append(bx('fabric', cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2, z + 0.42, z + 0.48))
    bxo, byo = cx - fx * 0.24, cy - fy * 0.24                      # backrest behind the sitter
    if fx: o.append(bx('fabric', bxo - 0.03, bxo + 0.03, cy - w / 2, cy + w / 2, z + 0.50, z + (1.05 if kind == 'exec' else 0.92)))
    else: o.append(bx('fabric', cx - w / 2, cx + w / 2, byo - 0.03, byo + 0.03, z + 0.50, z + (1.05 if kind == 'exec' else 0.92)))
    if kind == 'guest':
        for sx in (-1, 1):
            for sy in (-1, 1): o.append(bx('frame', cx + sx * 0.21 - 0.015, cx + sx * 0.21 + 0.015, cy + sy * 0.21 - 0.015, cy + sy * 0.21 + 0.015, z, z + 0.42))
    else:
        o.append(bx('frame', cx - 0.025, cx + 0.025, cy - 0.025, cy + 0.025, z + 0.06, z + 0.42))
        o.append(bx('frame', cx - 0.30, cx + 0.30, cy - 0.025, cy + 0.025, z, z + 0.06)); o.append(bx('frame', cx - 0.025, cx + 0.025, cy - 0.30, cy + 0.30, z, z + 0.06))
    return o
def desk(x0, x1, y0, y1, z, top='desk', h=0.75, legs='panel'):
    o = [bx(top, x0, x1, y0, y1, z + h - 0.03, z + h)]
    if legs == 'panel':
        if x1 - x0 >= y1 - y0: o += [bx('frame', x0 + 0.02, x0 + 0.05, y0 + 0.05, y1 - 0.05, z, z + h - 0.03), bx('frame', x1 - 0.05, x1 - 0.02, y0 + 0.05, y1 - 0.05, z, z + h - 0.03)]
        else: o += [bx('frame', x0 + 0.05, x1 - 0.05, y0 + 0.02, y0 + 0.05, z, z + h - 0.03), bx('frame', x0 + 0.05, x1 - 0.05, y1 - 0.05, y1 - 0.02, z, z + h - 0.03)]
    else:
        for xx in (x0 + 0.06, x1 - 0.06):
            for yy in (y0 + 0.06, y1 - 0.06): o.append(bx('frame', xx - 0.025, xx + 0.025, yy - 0.025, yy + 0.025, z, z + h - 0.03))
    return o
SETS = []; DROP = []
def place(name, room, zf, parts):
    why = clash(parts) or ('door zone' if in_door(parts, zf) else None)
    (DROP if why else SETS).append(dict(name=name, room=room, z=zf, parts=parts, why=why))
# Layout = Studio US plan PRELIM 3 (1F p8, 2F p9 furniture, read off the plan at ~27 px/m; Surf 2 Dec 2026: "match the plan").
# office cluster: 2 columns x n rows of desks back to back (long side along y), a task chair at the outer side of every desk, low screen on the spine
def cluster(room, zf, cx, y0, n=4, dw=0.80, dl=1.10):
    for i in range(n):
        yc = y0 + (i + 0.5) * dl
        for sd in (-1, 1):
            xa, xb = (cx, cx + dw) if sd > 0 else (cx - dw, cx)
            p = desk(xa + 0.005, xb - 0.005, yc - dl / 2 + 0.01, yc + dl / 2 - 0.01, zf)
            p += chair(cx + sd * (dw + 0.36), yc, zf, (-sd, 0))
            place(f'workstation {room} x{cx:.1f} {i + 1}{"E" if sd > 0 else "W"}', room, zf, p)
    place(f'screen {room} x{cx:.1f}', room, zf, [bx('screen', cx - 0.015, cx + 0.015, y0 + 0.03, y0 + n * dl - 0.03, zf + 0.75, zf + 1.12)])
cluster('Engineering Office', F1, 2.55, 8.35); cluster('Engineering Office', F1, 5.45, 8.35)        # plan: 2 clusters x 8 desks, centred in the room (Surf 2 Dec)
cluster('Accounting Office', F1, 21.35, 8.05); cluster('Accounting Office', F1, 25.00, 8.05)        # plan: 2 clusters x 8 desks
# procurement: desks along the south side (plan), chairs facing them
for i, cx in enumerate((4.45, 5.85)):
    place(f'workstation Procurement Office {i + 1}', 'Procurement Office', F1, desk(cx - 0.69, cx + 0.69, 15.30, 16.00, F1) + chair(cx, 16.35, F1, (0, -1)))
# meeting tables
def meeting(room, zf, cx, cy, lx, ly, top='walnut', sides=(-1, 1), ends=(-1, 1), n=None):
    p = desk(cx - lx / 2, cx + lx / 2, cy - ly / 2, cy + ly / 2, zf, top=top, legs='post'); n = n or max(1, int(lx / 0.66))
    for i in range(n):
        xx = cx - lx / 2 + (i + 0.5) * lx / n
        for sd in sides: p += chair(xx, cy + sd * (ly / 2 + 0.38), zf, (0, -sd), 'exec')
    for sd in ends: p += chair(cx + sd * (lx / 2 + 0.38), cy, zf, (-sd, 0), 'exec')
    place(f'meeting table {room} x{cx:.1f}', room, zf, p)
meeting('Meeting R. 1F', F1, 4.20, 21.50, 4.40, 1.00, n=5)                   # plan table, chairs all round (Surf 2 Dec)
meeting('Meeting R. 2F', F2, 1.80, 3.57, 4.00, 1.00, n=6, ends=(-1,))                               # plan: 2 tables x 12 + an end chair each
meeting('Meeting R. 2F', F2, 6.30, 3.57, 4.00, 1.00, n=6, ends=(1,))
# CEO rooms (2F), plan: sofa against the west wall facing east, 2 guest chairs, desk with its long side along y, executive chair east of it
def ceo(room, x0, dl=1.80, sy=(1.45, 3.05)):
    zf = F2; dx = x0 + 3.45
    p = desk(dx - 0.375, dx + 0.375, 2.40 - dl / 2, 2.40 + dl / 2, zf, top='walnut')
    p += chair(dx + 0.80, 2.40, zf, (-1, 0), 'exec')
    for yy in (2.00, 2.80): p += chair(dx - 0.85, yy, zf, (1, 0), 'guest')
    place(f'desk {room}', room, zf, p)
    place(f'sofa {room}', room, zf, [bx('sofa', x0 + 0.40, x0 + 1.20, sy[0], sy[1], zf, zf + 0.42), bx('sofa', x0 + 0.40, x0 + 0.60, sy[0], sy[1], zf + 0.42, zf + 0.80)])
ceo('CEO R. 20 A', 11.50); ceo('CEO R. 20 B', 17.20); ceo('CEO R. 30', 23.15, dl=2.0, sy=(1.90, 3.60))
# manager rooms (1F), plan: desk long side along y, executive chair on the west, 2 guest chairs on the east
def manager(room, dx, gx):
    p = desk(dx - 0.35, dx + 0.35, 4.65 - 0.70, 4.65 + 0.70, F1, top='walnut') + chair(dx - 0.72, 4.65, F1, (1, 0), 'exec')
    for yy in (4.30, 5.00): p += chair(gx, yy, F1, (-1, 0), 'guest')
    place(f'desk {room}', room, F1, p)
manager('Manager R. 1', 1.90, 2.60); manager('Manager R. 2', 5.85, 6.60)
# common space: two long tables (plan: 6 pairs of seats each side)
for k, cx in enumerate((12.90, 15.15)):
    p = desk(cx - 0.45, cx + 0.45, 16.20, 21.10, F1, top='oak', legs='post')
    for yy in np.linspace(16.60, 20.70, 6):
        for sd in (-1, 1): p += chair(cx + sd * 0.80, yy, F1, (-sd, 0), 'guest')
    place(f'long table Common Space {k + 1}', 'Common Space', F1, p)
# ------------------------------------------------------------------ output
COL = dict(desk=[0.93, 0.93, 0.91], walnut=[0.42, 0.29, 0.20], oak=[0.78, 0.64, 0.45], frame=[0.17, 0.18, 0.20], fabric=[0.24, 0.26, 0.30],
           screen=[0.55, 0.62, 0.58], sofa=[0.55, 0.57, 0.60])
json.dump(dict(colors=COL, sets=[dict(name=s['name'], room=s['room'], parts=s['parts']) for s in SETS]), open(os.path.join(ROOT, 'model', 'furniture.json'), 'w'))
nch = sum(1 for s in SETS for p in s['parts'] if p['m'] == 'fabric') // 2
L = ['# Furniture layer', '', f'{len(SETS)} sets placed, {len(DROP)} dropped (clash or door zone), ~{nch} chairs.', '',
     'Layout from the room plan (params.yaml) and the drawing furniture; the SketchUp furniture was stripped from the lite DAE.', '',
     '| set | room | result |', '|---|---|---|']
L += [f"| {s['name']} | {s['room']} | {'placed' if not s['why'] else 'dropped: ' + s['why']} |" for s in SETS + DROP]
open(os.path.join(ROOT, 'design', 'tools', 'FURNITURE.md'), 'w').write('\n'.join(L) + '\n')
print(f'placed {len(SETS)} dropped {len(DROP)} chairs ~{nch}')
for s in DROP: print('DROP', s['name'], s['why'])
