"""S-2000 Head Office: build the whole architectural model from design/params.yaml.
Single source of geometry. Writes model/geo.json + geo.bin (gym format + 'ty'), model/objects.json, model/geo.glb.
Usage: python3 design/tools/build_model.py [OUT_DIR]   (default: model/)
Deterministic: same params -> byte-identical output.
"""
import os, sys, json, math, struct
import numpy as np, yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
P = yaml.safe_load(open(os.path.join(ROOT, 'design', 'params.yaml')))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'model')
L = P['levels']; W = P['walls']; FP = P['footprint']; GH = P['guard_h']

# ---------------------------------------------------------------- materials (one per substance)
MATS = {}
def mat(name, rgb, rough=0.7, metal=0.0, glass=0.0, emit=0.0):
    k = f"{name}#({rgb[0]}, {rgb[1]}, {rgb[2]})|{rough}|{metal}|{glass}|{emit}"
    MATS[k] = dict(color=list(rgb), rough=rough, metal=metal, glass=glass, emit=emit, names=[name])
    return k
NAVY = mat('steel_navy', (0.07, 0.12, 0.24), 0.5, 0.5)        # all blue steel (truss, columns, louvers, rails)
PANEL = mat('panel_blue', (0.24, 0.38, 0.56), 0.6, 0.2)        # bar cladding, end walls, ledge
SKY = mat('stair_blue', (0.34, 0.50, 0.68), 0.5, 0.3)          # spiral stair
WALL = mat('plaster_grey', (0.76, 0.76, 0.74), 0.9)
WHITE = mat('paint_white', (0.92, 0.92, 0.90), 0.8)
RC = mat('concrete', (0.58, 0.58, 0.56), 0.9)
WOOD = mat('wood_orange', (0.76, 0.46, 0.22), 0.6)
TERR = mat('terrazzo', (0.70, 0.70, 0.68), 0.6)
TILE = mat('tile', (0.84, 0.84, 0.82), 0.4)
CARPET = mat('carpet', (0.33, 0.34, 0.37), 0.95)
GLASS = mat('glass', (0.55, 0.66, 0.72), 0.05, 0.0, 1.0)
MESH = mat('steel_mesh', (0.62, 0.64, 0.66), 0.5, 0.6, 0.6)
FRAME = mat('alu_black', (0.05, 0.05, 0.05), 0.4, 0.6)
SHEET = mat('roof_sheet', (0.86, 0.86, 0.84), 0.4, 0.4)
CEIL = mat('ceiling_board', (0.58, 0.44, 0.30), 0.9)
GYP = mat('gypsum', (0.95, 0.95, 0.93), 0.9)
ASPH = mat('asphalt', (0.33, 0.33, 0.34), 0.95)
PAVE = mat('paving', (0.62, 0.62, 0.60), 0.9)
GRASS = mat('grass', (0.32, 0.47, 0.22), 1.0)
LINE = mat('line_white', (0.94, 0.94, 0.94), 0.8)
LETTER = mat('letter_white', (0.97, 0.97, 0.97), 0.5, 0.0, 0.0, 0.4)
DESK = mat('desk_white', (0.90, 0.90, 0.88), 0.5)
DARK = mat('furniture_dark', (0.12, 0.12, 0.13), 0.7)
CERAMIC = mat('ceramic', (0.96, 0.96, 0.96), 0.2)
PLANT = mat('plant', (0.20, 0.42, 0.18), 0.9)
SOIL = mat('soil', (0.25, 0.17, 0.10), 1.0)
TRUNK = mat('trunk', (0.30, 0.22, 0.14), 1.0)
FACT = mat('factory_sheet', (0.78, 0.79, 0.80), 0.5, 0.3)
FLOOR = {'terrazzo': TERR, 'tile': TILE, 'carpet': CARPET, 'wood': WOOD, 'concrete': RC}

# ---------------------------------------------------------------- object store
OBJS = []
def new(name, ty, floor='', room=''):
    o = dict(name=name, type=ty, floor=floor, room=room, parts=[])
    OBJS.append(o); return o
HEX = np.array([[0,2,1],[1,2,3],[4,5,6],[5,7,6],[0,1,4],[1,5,4],[2,6,3],[3,6,7],[0,4,2],[2,4,6],[1,3,5],[3,7,5]])
def box(o, m, x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    if x1 - x0 < 1e-4 or y1 - y0 < 1e-4 or z1 - z0 < 1e-4: return
    o['parts'].append((m, np.array([[x, y, z] for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], float), HEX))
def hexa(o, m, pts):
    """8 corners: bottom [y0x0,y0x1,y1x0,y1x1] then top, same order"""
    o['parts'].append((m, np.asarray(pts, float), HEX))
def bar(o, m, a, b, w, h):
    """beam from a to b, width w (horizontal), depth h (vertical-ish)"""
    a = np.array(a, float); b = np.array(b, float); d = b - a; Ln = np.linalg.norm(d)
    if Ln < 1e-6: return
    u = d / Ln; up = np.array([0, 0, 1.0])
    s = np.cross(u, up); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-6 else np.array([1.0, 0, 0])
    v = np.cross(s, u)
    pts = [p + s * ds + v * dv for p in (a, b) for dv in (-h / 2, h / 2) for ds in (-w / 2, w / 2)]
    # order: a(dv-,ds-),a(dv-,ds+),a(dv+,ds-),a(dv+,ds+), b(...)
    F = np.array([[0,2,1],[1,2,3],[4,5,6],[5,7,6],[0,1,4],[1,5,4],[2,6,3],[3,6,7],[0,4,2],[2,4,6],[1,3,5],[3,7,5]])
    o['parts'].append((m, np.array(pts), F))
def quad(o, m, pts):
    o['parts'].append((m, np.asarray(pts, float), np.array([[0, 1, 2], [0, 2, 3]])))
def prism(o, m, poly, z0, z1):
    """extrude a convex/simple polygon (fan triangulation, convex only)"""
    n = len(poly); V = [[x, y, z0] for x, y in poly] + [[x, y, z1] for x, y in poly]; F = []
    for i in range(1, n - 1): F += [[0, i + 1, i], [n, n + i, n + i + 1]]
    for i in range(n):
        j = (i + 1) % n; F += [[i, j, n + j], [i, n + j, n + i]]
    o['parts'].append((m, np.array(V, float), np.array(F)))

# ---------------------------------------------------------------- helpers
def zf(floor): return L['ground'] if floor == '1F' else L['f2']
def under2f(x, y):
    b, c = P['bar'], P['core_2f']
    return (b['x0'] <= x <= b['x1'] and b['y0'] <= y <= b['y1'] + 1e-6) or (c['x0'] <= x <= c['x1'] and c['y0'] <= y <= c['y1'] + 1e-6)
def under_bar(y0, y1): return y1 <= P['bar']['y1'] + 1e-6
ROOMS = []   # (name, floor, x0,x1,y0,y1, area_table, finish)
for fl, key in (('1F', 'rooms_1f'), ('2F', 'rooms_2f')):
    for n, r in P[key].items(): ROOMS.append((n, fl, *r))
def room_at(x, y, fl):
    for r in ROOMS:
        if r[1] == fl and r[2] < x < r[3] and r[4] < y < r[5]: return r
    return None

GLAZED = {'Engineering Office', 'Accounting Office'}   # storefront to the common space
def wall_run(name, fl, axis, c, s0, s1, z0, z1, t, m, room='', openings=(), ty='wall'):
    """axis 'x': wall on x=c running along y; 'y': wall on y=c running along x. openings: (a,b,zb,zt,kind,room)"""
    o = new(name, ty, fl, room)
    ops = sorted([op for op in openings if op[1] > s0 and op[0] < s1])
    cur = s0
    def piece(a, b, za, zb_):
        if b - a < 1e-4 or zb_ - za < 1e-4: return
        if axis == 'x': box(o, m, c - t / 2, c + t / 2, a, b, za, zb_)
        else: box(o, m, a, b, c - t / 2, c + t / 2, za, zb_)
    for a, b, zb, zt, kind, rm in ops:
        a = max(a, s0); b = min(b, s1)
        piece(cur, a, z0, z1); piece(a, b, z0, zb); piece(a, b, zt, z1); cur = b
        insert(fl, axis, c, a, b, zb, zt, kind, rm or room, t)
    piece(cur, s1, z0, z1)
    return o
def insert(fl, axis, c, a, b, zb, zt, kind, room, t):
    def bx(o, m, a_, b_, za, zb_, tt):
        if axis == 'x': box(o, m, c - tt / 2, c + tt / 2, a_, b_, za, zb_)
        else: box(o, m, a_, b_, c - tt / 2, c + tt / 2, za, zb_)
    if kind == 'window':
        o = new(f'window {room}', 'window', fl, room)
        bx(o, GLASS, a, b, zb, zt, 0.012)
        bx(o, FRAME, a, b, zb, zb + 0.05, t); bx(o, FRAME, a, b, zt - 0.05, zt, t)
        bx(o, FRAME, a, a + 0.05, zb, zt, t); bx(o, FRAME, b - 0.05, b, zb, zt, t)
        return
    o = new(f'door {room}', 'door', fl, room)
    o['clear_w'] = round(b - a - 0.10, 3); o['kind'] = kind; o['axis'] = axis; o['c'] = c; o['s'] = [a, b]; o['z'] = [zb, zt]
    bx(o, FRAME, a, a + 0.05, zb, zt, t + 0.02); bx(o, FRAME, b - 0.05, b, zb, zt, t + 0.02); bx(o, FRAME, a, b, zt - 0.05, zt, t + 0.02)
    leaf = GLASS if kind.startswith('glass') else DESK
    if kind in ('glass2', 'double'):
        mid = (a + b) / 2; bx(o, leaf, a + 0.05, mid - 0.005, zb, zt - 0.05, 0.04); bx(o, leaf, mid + 0.005, b - 0.05, zb, zt - 0.05, 0.04)
    else:
        bx(o, leaf, a + 0.05, b - 0.05, zb, zt - 0.05, 0.04)
    o['open'] = True   # walk mode: collider cut over [zb, zt]

def edges_of(rect):
    x0, x1, y0, y1 = rect
    return [('y', y0, x0, x1), ('y', y1, x0, x1), ('x', x0, y0, y1), ('x', x1, y0, y1)]
def union(iv):
    iv = sorted(iv); out = []
    for a, b in iv:
        if out and a <= out[-1][1] + 1e-6: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out

# ================================================================= 1F slabs, rooms, walls
def build_rooms(fl):
    zfl = zf(fl); rooms = [r for r in ROOMS if r[1] == fl]
    for n, _, x0, x1, y0, y1, area, fin in rooms:
        o = new(f'floor {n}', 'slab', fl, n); o['walkable'] = True
        box(o, RC, x0, x1, y0, y1, zfl - (0.15 if fl == '1F' else 0.40), zfl - 0.02)
        box(o, FLOOR[fin], x0, x1, y0, y1, zfl - 0.02, zfl)
    # walls from room edges (common space and corridors are bounded by their neighbours)
    lines = {}
    for n, _, x0, x1, y0, y1, *_ in rooms:
        if n.startswith('Common') or n.startswith('Landing'): continue
        for ax, c, a, b in edges_of((x0, x1, y0, y1)):
            if fl == '2F' and ax == 'y' and abs(c - P['bar']['y1']) < 1e-3: continue   # bar back wall is built with the bar
            lines.setdefault((ax, round(c, 3)), []).append((a, b))
    doors = P['doors_1f' if fl == '1F' else 'doors_2f']
    for (ax, c), iv in sorted(lines.items()):
        for a, b in union(iv):
            # split the run where its classification changes (sample every 0.05)
            ss = np.arange(a, b + 1e-9, 0.05); segs = []
            for s in ss[:-1] + 0.025:
                p1 = (c - 0.06, s) if ax == 'x' else (s, c - 0.06); p2 = (c + 0.06, s) if ax == 'x' else (s, c + 0.06)
                r1 = room_at(*p1, fl); r2 = room_at(*p2, fl)
                n1 = r1[0] if r1 else None; n2 = r2[0] if r2 else None
                if fl == '2F' and ax == 'y' and abs(c - P['bar']['glass_y']) < 1e-3: kind = 'curtain'
                elif fl == '2F' and ax == 'x' and abs(c - P['bar']['x0']) < 1e-3 or fl == '2F' and ax == 'x' and abs(c - P['bar']['x1']) < 1e-3: kind = 'end'
                elif {n1, n2} & GLAZED and {n1, n2} & {'Common Space', None} and fl == '1F': kind = 'glazed'
                elif n1 is None or n2 is None or 'Common Space' in (n1, n2) or (n1 or '').startswith('Landing') and fl == '2F' and False: kind = 'ext'
                else: kind = 'int'
                if fl == '2F' and ax == 'y' and abs(c - P['bar']['y1']) < 1e-3 and None in (n1, n2): kind = 'back'
                if fl == '1F':
                    px, py = (c, s) if ax == 'x' else (s, c)
                    zone = 'bar' if (under2f(px, py) and not (ax == 'y' and abs(c - P['core_2f']['y1']) < 1e-3)) else 'wing'
                else: zone = '2f'
                rm = n2 if n1 in (None, 'Common Space') else n1
                key = (kind, zone, rm)
                if segs and segs[-1][2] == key: segs[-1][1] = s + 0.025
                else: segs.append([s - 0.025, s + 0.025, key])
            for s0, s1, (kind, zone, rm) in segs:
                if kind == 'curtain' or kind == 'end' or kind == 'back': continue   # bar envelope built separately
                if fl == '1F':
                    top = L['bar_soffit'] if zone == 'bar' else (L['wing_roof'] if kind != 'int' else L['wing_ceiling'])
                    if rm == 'Water System': top = P['footprint']['water']['top']
                    z0 = zfl
                else:
                    top = L['roof_bar']; z0 = zfl
                t = W['ext'] if kind == 'ext' else (W['glass'] if kind == 'glazed' else W['int'])
                ops = [(d[2], d[3], z0, z0 + (2.40 if d[5].startswith('glass') else 2.10), d[5], d[4])
                       for d in doors if d[0] == ax and abs(d[1] - c) < 1e-3]
                if kind == 'glazed':
                    o = wall_run(f'glass wall {rm}', fl, ax, c, s0, s1, z0, top, W['glass'], GLASS, rm, ops, ty='glass')
                    # mullions + transom
                    n = max(1, int((s1 - s0) / 1.2))
                    for i in range(n + 1):
                        s = s0 + (s1 - s0) * i / n
                        if any(op[0] - 0.02 < s < op[1] + 0.02 for op in ops): continue
                        if ax == 'x': box(o, FRAME, c - 0.04, c + 0.04, s - 0.025, s + 0.025, z0, top)
                        else: box(o, FRAME, s - 0.025, s + 0.025, c - 0.04, c + 0.04, z0, top)
                    continue
                if kind == 'ext' and rm in ('Engineering Office', 'Accounting Office', 'Meeting R. 1F', 'Manager R. 1', 'Manager R. 2',
                                            'Procurement Office', 'Meeting R. 2F') and s1 - s0 > 2.0 and fl == '1F':
                    k = int((s1 - s0 - 0.6) / 3.0)
                    for i in range(k):
                        a_ = s0 + 0.6 + i * 3.0; b_ = a_ + 1.8
                        if not any(op[0] < b_ and op[1] > a_ for op in ops): ops.append((a_, b_, z0 + 1.2, z0 + 2.4, 'window', rm))
                if kind == 'ext' and rm and rm.startswith('Restroom') and s1 - s0 > 2.0:
                    ops.append((s0 + 0.8, min(s1 - 0.5, s0 + 2.0), z0 + 1.9, z0 + 2.5, 'window', rm))
                wall_run(f'wall {rm}', fl, ax, c, s0, s1, z0, top, t, WALL if kind != 'int' else WHITE, rm, ops)

build_rooms('1F')
# main + factory entrance glass lines (common space)
cs = P['rooms_1f']['Common Space']
for yy, x0, x1, nm in ((FP['front_glass_y'], FP['x']['C'], FP['x']['F'], 'main entrance'),
                       (FP['back_glass_y'], 9.90, FP['x']['E'], 'factory entrance')):
    ops = [(d[2], d[3], L['ground'], L['ground'] + 2.40, d[5], 'Common Space') for d in P['doors_1f'] if d[0] == 'y' and abs(d[1] - yy) < 1e-3]
    top = L['bar_soffit'] if yy <= P['bar']['y1'] else 4.40
    o = wall_run(f'glass {nm}', '1F', 'y', yy, x0, x1, L['ground'], top, W['glass'], GLASS, 'Common Space', ops, ty='glass')
    for s in np.arange(x0, x1 + 1e-6, 1.2):
        if any(op[0] - 0.02 < s < op[1] + 0.02 for op in ops): continue
        box(o, FRAME, s - 0.025, s + 0.025, yy - 0.04, yy + 0.04, L['ground'], top)
    if yy > P['bar']['y1']:   # solid band above the factory-entrance glass up to the louver
        box(new('wall above factory entrance', 'wall', '1F', 'Common Space'), WALL, x0, x1, yy - 0.1, yy + 0.1, top, 4.60)
# RC piers under the bar
for i, (px, py0, py1) in enumerate(FP['piers']):
    box(new(f'RC pier P{i+1}', 'structure_rc', '1F'), RC, px - 0.15, px + 0.15, py0, py1, 0.0, L['bar_soffit'])
# front steps footpath +0.15 -> +0.60
st = P['steps_front']; n = st['n']; rise = (L['ground'] - L['footpath']) / n; dep = (st['y1'] - st['y0']) / n
o = new('main entrance steps', 'stair', '1F', 'Common Space'); o['walkable'] = True
for i in range(n):
    box(o, TERR, st['x0'], st['x1'], st['y0'] + i * dep, st['y1'], L['footpath'], L['footpath'] + rise * (i + 1))
# factory-side steps +0.60 -> +0.15 (y 23.60-24.60)
o = new('factory entrance steps', 'stair', '1F', 'Common Space'); o['walkable'] = True
for i in range(3):
    box(o, TERR, 9.90, 17.30, 23.60, 23.60 + (i + 1) * 0.333, L['footpath'], L['footpath'] + rise * (3 - i))
# planter
pl = P['planter']; o = new('planter box', 'furniture', '1F', 'Common Space')
box(o, WOOD, pl['x0'], pl['x1'], pl['y0'], pl['y1'], L['ground'], L['ground'] + pl['h'])
box(o, SOIL, pl['x0'] + 0.1, pl['x1'] - 0.1, pl['y0'] + 0.1, pl['y1'] - 0.1, L['ground'] + pl['h'], L['ground'] + pl['h'] + 0.01)
cx = (pl['x0'] + pl['x1']) / 2
for yy in (9.0, 10.8):
    bar(o, TRUNK, [cx - 0.2, yy, L['ground'] + pl['h']], [cx - 0.2, yy, 5.8], 0.12, 0.12)
    box(o, PLANT, cx - 0.8, cx + 0.4, yy - 0.6, yy + 0.6, 5.2, 6.2)
for yy in np.arange(pl['y0'] + 0.6, pl['y1'] - 0.3, 1.1):
    box(o, PLANT, cx - 0.55, cx + 0.55, yy - 0.5, yy + 0.5, L['ground'] + pl['h'], L['ground'] + pl['h'] + 0.6)

# ================================================================= main stair (common space)
S = P['stair_main']; nR = S['risers']; R = (L['f2'] - L['ground']) / nR; G = S['going']; half = nR // 2
x0s, x1s = S['x0'], S['x1']
o = new('main stair', 'stair', '1F', 'Common Space'); o['walkable'] = True
o['riser'] = round(R, 4); o['going'] = G; o['width'] = x1s - x0s
y = S['y_top']   # build from the top down: flight 2 then landing then flight 1
f2_y0 = S['y_top']; f2_y1 = f2_y0 + (nR - half - 1) * G      # treads of flight 2 between top and landing
land_y0 = f2_y1; land_y1 = land_y0 + S['landing']; f1_y1 = land_y1 + (half - 1) * G
z_land = L['ground'] + half * R
for i in range(nR - half - 1):   # flight 2 treads (top tread = slab)
    yy0 = f2_y0 + i * G; zt = L['f2'] - (i + 1) * R
    box(o, TERR, x0s, x1s, yy0, yy0 + G, zt - 0.05, zt)
    box(o, NAVY, x0s, x1s, yy0 + G - 0.006, yy0 + G + 0.006, zt - R, zt)   # riser plate
box(o, TERR, x0s, x1s, land_y0, land_y1, z_land - 0.15, z_land)
for i in range(half - 1):
    yy0 = land_y1 + i * G; zt = z_land - (i + 1) * R
    box(o, TERR, x0s, x1s, yy0, yy0 + G, zt - 0.05, zt)
    box(o, NAVY, x0s, x1s, yy0 - 0.006, yy0 + 0.006, zt, zt + R)
box(o, NAVY, x0s, x1s, f1_y1 - 0.006, f1_y1 + 0.006, L['ground'], L['ground'] + R)
o['stair_y'] = [round(S['y_top'], 3), round(f1_y1, 3)]
so = new('main stair stringers', 'steel_placeholder', '1F', 'Common Space')
for xx in (x0s - 0.05, x1s + 0.05):
    bar(so, NAVY, [xx, f2_y0, L['f2'] - 0.25], [xx, land_y0, z_land - 0.25], 0.012, 0.30)
    bar(so, NAVY, [xx, land_y1, z_land - 0.25], [xx, f1_y1, L['ground'] + 0.05], 0.012, 0.30)
    bar(so, NAVY, [xx, land_y0, z_land - 0.25], [xx, land_y1, z_land - 0.25], 0.012, 0.30)
# landing posts
for xx in (x0s, x1s):
    for yy in (land_y0, land_y1): box(so, NAVY, xx - 0.05, xx + 0.05, yy - 0.05, yy + 0.05, L['ground'], z_land - 0.15)

# ---------------------------------------------------------------- guards (one rule for the whole building: top +1.05)
def guard(name, fl, room, p0, p1, z0, z1=None, solid=None):
    z1 = z0 if z1 is None else z1; p0 = np.array(p0, float); p1 = np.array(p1, float); Ln = np.hypot(*(p1 - p0))
    if Ln < 0.05: return
    o = new(name, 'guard', fl, room); o['h'] = GH; o['p'] = [p0.tolist(), p1.tolist(), [z0, z1]]
    zz = lambda t: z0 + (z1 - z0) * t
    if solid:
        a = np.array([*p0, 0]); b = np.array([*p1, 0]); d = b - a; u = d / np.linalg.norm(d); s = np.array([-u[1], u[0], 0]) * 0.025
        hexa(o, solid, [a - s + [0, 0, zz(0) - 0.15], a + s + [0, 0, zz(0) - 0.15], b - s + [0, 0, zz(1) - 0.15], b + s + [0, 0, zz(1) - 0.15],
                        a - s + [0, 0, zz(0) + GH], a + s + [0, 0, zz(0) + GH], b - s + [0, 0, zz(1) + GH], b + s + [0, 0, zz(1) + GH]])
        return o
    bar(o, NAVY, [*p0, zz(0) + GH], [*p1, zz(1) + GH], 0.05, 0.05)
    bar(o, NAVY, [*p0, zz(0) + 0.10], [*p1, zz(1) + 0.10], 0.04, 0.04)
    n = max(1, math.ceil(Ln / 1.2))
    for i in range(n + 1):
        t = i / n; p = p0 + (p1 - p0) * t; box(o, NAVY, p[0] - 0.025, p[0] + 0.025, p[1] - 0.025, p[1] + 0.025, zz(t), zz(t) + GH)
    a = np.array([*p0, 0]); b = np.array([*p1, 0]); d = b - a; u = d / np.linalg.norm(d); s = np.array([-u[1], u[0], 0]) * 0.006
    hexa(o, MESH, [a - s + [0, 0, zz(0) + 0.12], a + s + [0, 0, zz(0) + 0.12], b - s + [0, 0, zz(1) + 0.12], b + s + [0, 0, zz(1) + 0.12],
                   a - s + [0, 0, zz(0) + GH - 0.04], a + s + [0, 0, zz(0) + GH - 0.04], b - s + [0, 0, zz(1) + GH - 0.04], b + s + [0, 0, zz(1) + GH - 0.04]])
    return o
for xx in (x0s - 0.03, x1s + 0.03):
    guard('guard main stair flight 2', '1F', 'Common Space', (xx, f2_y0), (xx, land_y0), L['f2'], z_land)
    guard('guard main stair landing', '1F', 'Common Space', (xx, land_y0), (xx, land_y1), z_land)
    guard('guard main stair flight 1', '1F', 'Common Space', (xx, land_y1), (xx, f1_y1), z_land, L['ground'])
guard('guard main stair landing end', '1F', 'Common Space', (x0s, land_y1), (x1s, land_y1), z_land)
guard('guard 2F void edge', '2F', 'Corridor 2F', (x1s, P['bar']['y1'] + 0.03), (P['void']['x1'], P['bar']['y1'] + 0.03), L['f2'])
guard('guard 2F stair opening west', '2F', 'Landing 2F', (x0s - 0.03, P['bar']['y1']), (x0s - 0.03, P['bar']['y1'] + 0.05), L['f2'])
cf = P['core_2f']
guard('guard 2F core front', '2F', 'Corridor 2F', (P['void']['x1'] + 0.03, cf['y0']), (P['void']['x1'] + 0.03, cf['y1']), L['f2'])

# ================================================================= 2F bar
B = P['bar']
build_rooms('2F')
o = new('core slab 2F', 'slab', '2F', 'Restroom 2F')
# bar slab zone (structure) under the rooms and the front ledge
o = new('bar floor zone', 'slab', '2F', ''); box(o, RC, B['x0'], B['x1'], B['y0'], B['glass_y'], L['bar_soffit'], L['f2'])
o['walkable'] = False
o = new('bar soffit', 'ceiling', '1F', ''); box(o, PANEL, B['x0'], B['x1'], B['y0'], B['y1'], L['bar_soffit'] - 0.02, L['bar_soffit'])
o = new('bar roof', 'roof', '2F', ''); box(o, SHEET, B['x0'], B['x1'], B['y0'], B['y1'], L['roof_bar'], L['roof_bar'] + 0.25)
o = new('bar ceiling 2F', 'ceiling', '2F', ''); box(o, GYP, B['x0'] + 0.2, B['x1'] - 0.2, B['glass_y'], B['y1'] - 0.1, 6.00, 6.02)
o = new('bar parapet', 'wall', '2F', '')
for (a, b_, c0, c1) in ((B['x0'], B['x1'], B['y0'], B['y0'] + 0.15), (B['x0'], B['x1'], B['y1'] - 0.15, B['y1']),
                        (B['x0'], B['x0'] + 0.15, B['y0'], B['y1']), (B['x1'] - 0.15, B['x1'], B['y0'], B['y1'])):
    box(o, PANEL, a, b_, c0, c1, L['roof_bar'], L['parapet'])
box(o, PANEL, B['x0'], B['x1'], B['y0'] - 0.05, B['y0'] + 0.05, L['roof_bar'] + 0.25, L['parapet'])
box(o, PANEL, B['x0'], B['x1'], B['y0'] - 0.05, B['y0'] + 0.05, L['bar_soffit'], L['f2'] - 0.25)      # bottom fascia
# end walls (solid blue, with sign plate)
for xx, sgn in ((B['x0'], 1), (B['x1'], -1)):
    o = new('bar end wall', 'wall', '2F', 'Meeting R. 2F' if sgn > 0 else 'CEO R. 30')
    box(o, PANEL, xx, xx + sgn * 0.20, B['y0'], B['y1'], L['bar_soffit'], L['parapet'])
    so_ = new('S2000 sign plate', 'sign', '2F', '')
    box(so_, LETTER, xx - sgn * 0.05, xx, 2.2, 5.2, 6.30, 7.05)
# front curtain wall y = glass_y
cw = new('bar curtain wall', 'glass', '2F', '')
box(cw, GLASS, B['x0'] + 0.2, B['x1'] - 0.2, B['glass_y'] - 0.006, B['glass_y'] + 0.006, L['f2'], L['roof_bar'])
for s in np.arange(B['x0'] + 0.2, B['x1'] - 0.1, 1.475):
    box(cw, FRAME, s - 0.03, s + 0.03, B['glass_y'] - 0.05, B['glass_y'] + 0.05, L['f2'], L['roof_bar'])
box(cw, FRAME, B['x0'], B['x1'], B['glass_y'] - 0.05, B['glass_y'] + 0.05, L['f2'], L['f2'] + 0.08)
box(cw, FRAME, B['x0'], B['x1'], B['glass_y'] - 0.05, B['glass_y'] + 0.05, L['roof_bar'] - 0.08, L['roof_bar'])
# spiral door in the curtain wall
for d in P['doors_2f']:
    if d[0] == 'y' and abs(d[1] - B['glass_y']) < 1e-3: insert('2F', 'y', d[1], d[2], d[3], L['f2'], L['f2'] + 2.4, d[5], d[4], 0.06)
# back wall y = bar y1 (blue cladding) except the stair arrival and the void
bw_ops = [(d[2], d[3], L['f2'], L['f2'] + 2.10, d[5], d[4]) for d in P['doors_2f'] if d[0] == 'y' and abs(d[1] - B['y1']) < 1e-3]
bw_ops.append((S['x0'], P['void']['x1'], L['f2'], 5.90, 'open', ''))
def _ins(fl, axis, c, a, b, zb, zt, kind, room, t, _orig=insert):
    if kind != 'open': _orig(fl, axis, c, a, b, zb, zt, kind, room, t)
insert_bak = insert; insert = _ins
wall_run('bar back wall', '2F', 'y', B['y1'], B['x0'], B['x1'], L['f2'], L['roof_bar'], 0.20, PANEL, '', bw_ops)
insert = insert_bak
# core (restroom + service) walls are from rooms_2f; core roof
o = new('core roof', 'roof', '2F', ''); box(o, SHEET, cf['x0'], cf['x1'], cf['y0'], cf['y1'], L['roof_bar'], L['roof_bar'] + 0.2)
o = new('core soffit', 'ceiling', '1F', ''); box(o, PANEL, cf['x0'], cf['x1'], cf['y0'], cf['y1'], L['bar_soffit'] - 0.02, L['bar_soffit'])
o = new('core floor zone', 'slab', '2F', ''); box(o, RC, cf['x0'], cf['x1'], cf['y0'], cf['y1'], L['bar_soffit'], L['f2'] - 0.42)
# front ledge (blue) between facade truss and glass
o = new('bar front ledge', 'wall', '2F', ''); box(o, PANEL, B['x0'], B['x1'], B['y0'], B['glass_y'], L['f2'] - 0.25, L['f2'] + 0.05)

# truss placeholder (front + back) and floor/roof beams
T = P['truss']; posts = T['posts']
for yy, side in ((T['y_front'], 'front'), (T['y_back'], 'back')):
    o = new(f'bar truss {side}', 'steel_placeholder', '2F', ''); o['assembly'] = f'TR-{side}'
    bar(o, NAVY, [B['x0'], yy, T['z_bot']], [B['x1'], yy, T['z_bot']], 0.20, 0.30)
    bar(o, NAVY, [B['x0'], yy, T['z_top']], [B['x1'], yy, T['z_top']], 0.20, 0.30)
    for px in posts: bar(o, NAVY, [px, yy, T['z_bot']], [px, yy, T['z_top']], 0.20, 0.25)
    for i, pt in enumerate(T['pattern']):
        a, b_ = posts[i], posts[i + 1]; m_ = (a + b_) / 2; zb, zt = T['z_bot'], T['z_top']
        segs = {'/': [((a, zb), (b_, zt))], '\\': [((a, zt), (b_, zb))], 'V': [((a, zt), (m_, zb)), ((m_, zb), (b_, zt))],
                'A': [((a, zb), (m_, zt)), ((m_, zt), (b_, zb))], '-': []}[pt]
        for (x_a, z_a), (x_b, z_b) in segs: bar(o, NAVY, [x_a, yy, z_a], [x_b, yy, z_b], 0.20, 0.22)
o = new('bar floor beams', 'steel_placeholder', '2F', ''); o['assembly'] = 'FB'
for px in posts + [7.05, 14.35, 20.10, 26.10]:
    bar(o, NAVY, [px, T['y_front'], T['z_bot']], [px, T['y_back'], T['z_bot']], 0.15, 0.30)
    bar(o, NAVY, [px, T['y_front'], T['z_top']], [px, T['y_back'], T['z_top']], 0.15, 0.25)
o = new('bar back columns', 'steel_placeholder', '1F', ''); o['assembly'] = 'C-bar'
for px, *_ in FP['piers']:
    box(o, NAVY, px - 0.15, px + 0.15, B['y1'] - 0.15, B['y1'] + 0.15, L['ground'], T['z_bot'] - 0.15)
# letters "S 2000"
LT = P['letters']; h = LT['h']; w = 0.62 * h; th = 0.22
STROKES = {'S': ['t', 'm', 'b', 'ul', 'lr'], '2': ['t', 'm', 'b', 'ur', 'll'], '0': ['t', 'b', 'ul', 'll', 'ur', 'lr']}
for ch, xc in LT['text']:
    o = new(f'letter {ch}', 'sign', '2F', '')
    z0 = LT['zc'] - h / 2; x0 = xc - w / 2; y0 = LT['y'] - 0.12; y1 = LT['y'] + 0.12
    for s_ in STROKES[ch]:
        if s_ == 't': box(o, LETTER, x0, x0 + w, y0, y1, z0 + h - th, z0 + h)
        if s_ == 'm': box(o, LETTER, x0, x0 + w, y0, y1, z0 + h / 2 - th / 2, z0 + h / 2 + th / 2)
        if s_ == 'b': box(o, LETTER, x0, x0 + w, y0, y1, z0, z0 + th)
        if s_ == 'ul': box(o, LETTER, x0, x0 + th, y0, y1, z0 + h / 2, z0 + h)
        if s_ == 'll': box(o, LETTER, x0, x0 + th, y0, y1, z0, z0 + h / 2)
        if s_ == 'ur': box(o, LETTER, x0 + w - th, x0 + w, y0, y1, z0 + h / 2, z0 + h)
        if s_ == 'lr': box(o, LETTER, x0 + w - th, x0 + w, y0, y1, z0, z0 + h / 2)

# ================================================================= spiral stair (front)
SP = P['spiral']; nS = SP['risers']; zt0 = L['f2']; zb0 = L['footpath']; RS = (zt0 - zb0) / nS
o = new('spiral stair', 'stair', 'EXT', ''); o['walkable'] = True; o['riser'] = round(RS, 4)
o['spiral'] = dict(cx=SP['cx'], cy=SP['cy'], r_in=SP['r_in'], r_out=SP['r_out'])
dA = math.radians(SP['sweep']) / nS; a_top = math.radians(SP['a_top'])
pol = lambda r, a: (SP['cx'] + r * math.cos(a), SP['cy'] + r * math.sin(a))
for i in range(nS):
    a0 = a_top + i * dA; a1 = a_top + (i + 1) * dA     # tread i (from the top), descending counter-clockwise
    zt = zt0 - (i + 1) * RS
    if i == nS - 1: break   # bottom tread is the ground pad
    pts = [pol(SP['r_in'], a0), pol(SP['r_out'], a0), pol(SP['r_in'], a1), pol(SP['r_out'], a1)]
    hexa(o, SKY, [[*p, zt - 0.06] for p in pts] + [[*p, zt] for p in pts])
pad = new('spiral pad', 'slab', 'EXT', ''); pad['walkable'] = True
box(pad, PAVE, SP['cx'] - 3.3, SP['cx'] + 3.3, SP['cy'] - 3.3, 2.0, L['road'], L['footpath'])
# landing at the bar front ledge for the spiral (between the stair top and the door)
lp = new('spiral landing', 'slab', '2F', 'Landing 2F'); lp['walkable'] = True
LX0, LX1 = SP['cx'] - SP['r_out'], SP['cx'] - SP['r_in']
box(lp, SKY, LX0, LX1, SP['cy'], B['glass_y'], L['f2'] - 0.06, L['f2'])
# stringer skirt (solid blue) inner + outer, and solid guard on the outer edge
so = new('spiral stringers', 'steel_placeholder', 'EXT', '')
sg = new('guard spiral outer', 'guard', 'EXT', ''); sg['h'] = GH; sg['spiral'] = True
for r in (SP['r_in'], SP['r_out']):
    so_t = sg if r == SP['r_out'] else so
    for i in range(nS):
        a0 = a_top + (i + 1) * dA; a1 = a_top + i * dA; z_a = zt0 - (i + 1) * RS; z_b = zt0 - i * RS
        p0 = pol(r, a0); p1 = pol(r, a1); t_ = 0.012
        n0 = np.array([math.cos(a0), math.sin(a0)]) * t_; n1 = np.array([math.cos(a1), math.sin(a1)]) * t_
        hexa(so_t, SKY, [[*(np.array(p0) - n0), z_a - 0.45], [*(np.array(p0) + n0), z_a - 0.45], [*(np.array(p1) - n1), z_b - 0.45], [*(np.array(p1) + n1), z_b - 0.45],
                       [*(np.array(p0) - n0), z_a + (GH if r == SP['r_out'] else 0.05)], [*(np.array(p0) + n0), z_a + (GH if r == SP['r_out'] else 0.05)],
                       [*(np.array(p1) - n1), z_b + (GH if r == SP['r_out'] else 0.05)], [*(np.array(p1) + n1), z_b + (GH if r == SP['r_out'] else 0.05)]])
g2 = new('guard spiral inner', 'guard', 'EXT', ''); g2['h'] = GH; g2['spiral'] = True
for i in range(nS - 1):
    a0 = a_top + (i + 1) * dA; a1 = a_top + i * dA; z_a = zt0 - (i + 1) * RS; z_b = zt0 - i * RS
    p0 = pol(SP['r_in'], a0); p1 = pol(SP['r_in'], a1)
    bar(g2, NAVY, [*p0, z_a + GH], [*p1, z_b + GH], 0.05, 0.05)
    box(g2, NAVY, p0[0] - 0.02, p0[0] + 0.02, p0[1] - 0.02, p0[1] + 0.02, z_a, z_a + GH)
for xx in (LX0, LX1):   # both sides of the landing; they also close the outside ledge
    guard('guard spiral landing side', '2F', 'Landing 2F', (xx, SP['cy']), (xx, B['glass_y'] - 0.05), L['f2'], solid=SKY)

# ================================================================= wing roofs, ceilings, covered roof
for nm, (x0, x1, y0, y1) in (('left wing roof', (FP['left_wing']['x0'], FP['left_wing']['x1'], B['y1'], FP['left_wing']['y1'])),
                             ('right wing roof', (FP['right_wing']['x0'], FP['right_wing']['x1'], P['core_2f']['y1'], FP['right_wing']['y1'])),
                             ('service block roof', (FP['service_block']['x0'], FP['right_wing']['x0'], FP['service_block']['y0'], FP['service_block']['y1']))):
    o = new(nm, 'roof', '1F', ''); box(o, SHEET, x0 - 0.1, x1 + 0.1, y0, y1 + 0.1, L['wing_roof'] - 0.25, L['wing_roof'] - 0.05)
    c = new(nm.replace('roof', 'ceiling'), 'ceiling', '1F', ''); box(c, GYP, x0 + 0.1, x1 - 0.1, y0 + 0.1, y1 - 0.1, L['wing_ceiling'], L['wing_ceiling'] + 0.02)
wa = FP['water']; o = new('water system roof', 'roof', '1F', 'Water System'); box(o, RC, wa['x0'], wa['x1'], wa['y0'], wa['y1'], wa['top'] - 0.15, wa['top'])

CR = P['covered_roof']; xm = (CR['x0'] + CR['x1']) / 2; ze, zr = L['covered_eave'], L['covered']
def zroof(x): return zr - (zr - ze) * abs(x - xm) / (xm - CR['x0'])
o = new('covered roof', 'roof', 'ROOF', 'Common Space'); sk = new('skylight', 'glass', 'ROOF', 'Common Space')
cl = new('common ceiling', 'ceiling', 'ROOF', 'Common Space')
for xa, xb in ((CR['x0'] - 0.4, xm), (xm, CR['x1'] + 0.4)):
    for ya, yb, tgt in ((CR['skylight_y0'], CR['skylight_y1'], sk), (CR['skylight_y1'], CR['y1'] + 0.4, o)):
        m_ = GLASS if tgt is sk else SHEET
        hexa(tgt, m_, [[xa, ya, zroof(xa)], [xb, ya, zroof(xb)], [xa, yb, zroof(xa)], [xb, yb, zroof(xb)],
                       [xa, ya, zroof(xa) + 0.05], [xb, ya, zroof(xb) + 0.05], [xa, yb, zroof(xa) + 0.05], [xb, yb, zroof(xb) + 0.05]])
    xa2, xb2 = max(xa, CR['x0']), min(xb, CR['x1'])
    hexa(cl, CEIL, [[xa2, CR['skylight_y1'], zroof(xa2) - 0.33], [xb2, CR['skylight_y1'], zroof(xb2) - 0.33], [xa2, CR['y1'], zroof(xa2) - 0.33], [xb2, CR['y1'], zroof(xb2) - 0.33],
                    [xa2, CR['skylight_y1'], zroof(xa2) - 0.31], [xb2, CR['skylight_y1'], zroof(xb2) - 0.31], [xa2, CR['y1'], zroof(xa2) - 0.31], [xb2, CR['y1'], zroof(xb2) - 0.31]])
# louver clerestory on both wing sides (y bar back -> back of the building) and the gable band over the factory entrance
lv = new('louver walls', 'wall', 'ROOF', 'Common Space')
for xx, y0_, y1_ in ((CR['x0'], B['y1'], FP['left_wing']['y1']), (CR['x1'], P['core_2f']['y1'], FP['right_wing']['y1'])):
    for z in np.arange(L['wing_roof'], ze - 0.05, 0.18):
        box(lv, NAVY, xx - 0.06, xx + 0.06, y0_, y1_, z, z + 0.12)
for z in np.arange(4.60, ze - 0.05, 0.18):
    box(lv, NAVY, CR['x0'], CR['x1'], FP['back_glass_y'] - 0.06, FP['back_glass_y'] + 0.06, z, z + 0.12)
# steel placeholder: frames, purlins, rod bracing
o = new('covered roof frames', 'steel_placeholder', 'ROOF', 'Common Space'); o['assembly'] = 'RF'
for yy in CR['frames_y']:
    for xx in (CR['x0'], CR['x1']):
        zbase = L['ground'] if yy <= FP['back_glass_y'] else L['road']
        box(o, NAVY, xx - 0.10, xx + 0.10, yy - 0.10, yy + 0.10, zbase, ze - 0.15)
    bar(o, NAVY, [CR['x0'], yy, ze - 0.15], [xm, yy, zr - 0.15], 0.15, 0.30)
    bar(o, NAVY, [xm, yy, zr - 0.15], [CR['x1'], yy, ze - 0.15], 0.15, 0.30)
for xx in np.linspace(CR['x0'], CR['x1'], 11):
    bar(o, NAVY, [xx, CR['y0'], zroof(xx) - 0.08], [xx, CR['y1'], zroof(xx) - 0.08], 0.075, 0.15)
fy = CR['frames_y']
for ya, yb in ((fy[0], fy[1]), (fy[-2], fy[-1])):
    for xa, xb in ((CR['x0'], xm), (xm, CR['x1'])):
        bar(o, NAVY, [xa, ya, zroof(xa) - 0.2], [xb, yb, zroof(xb) - 0.2], 0.02, 0.02)
        bar(o, NAVY, [xa, yb, zroof(xa) - 0.2], [xb, ya, zroof(xb) - 0.2], 0.02, 0.02)
    for xx in (CR['x0'], CR['x1']):
        bar(o, NAVY, [xx, ya, L['wing_roof']], [xx, yb, ze - 0.2], 0.02, 0.02)
        bar(o, NAVY, [xx, yb, L['wing_roof']], [xx, ya, ze - 0.2], 0.02, 0.02)

# ================================================================= carports
for side, c in P['carports'].items():
    o = new(f'carport {side}', 'steel_placeholder', 'EXT', ''); o['assembly'] = f'CP-{side}'
    r = new(f'carport {side} roof', 'roof', 'EXT', ''); box(r, SHEET, c['x0'], c['x1'], c['y0'], c['y1'], L['carport_roof'] - 0.12, L['carport_roof'])
    yy = c['y0'] + 0.3
    while yy <= c['y1'] - 0.2:
        for xx in c['cols_x']: box(o, NAVY, xx - 0.08, xx + 0.08, yy - 0.08, yy + 0.08, L['road'], L['carport_roof'] - 0.12)
        bar(o, NAVY, [c['x0'], yy, L['carport_roof'] - 0.27], [c['x1'], yy, L['carport_roof'] - 0.27], 0.1, 0.25)
        yy += c['bay']

# ================================================================= furniture + sanitary
def desk_cluster(room, fl, x0, x1, y0, y1, along='y'):
    o = new(f'desks {room}', 'furniture', fl, room); z = zf(fl)
    nx = max(1, int((x1 - x0) / 3.4)); ny = max(1, int((y1 - y0) / 3.2))
    for i in range(nx):
        for j in range(ny):
            cx = x0 + (i + 0.5) * (x1 - x0) / nx; cy = y0 + (j + 0.5) * (y1 - y0) / ny
            box(o, DESK, cx - 0.6, cx + 0.6, cy - 1.2, cy + 1.2, z + 0.72, z + 0.75)
            for sx in (-0.55, 0.55):
                box(o, DARK, cx + sx - 0.05, cx + sx + 0.05, cy - 1.15, cy + 1.15, z, z + 0.72)
            for sx in (-1.0, 1.0):
                for sy in (-0.6, 0.6):
                    box(o, DARK, cx + sx - 0.25, cx + sx + 0.25, cy + sy - 0.25, cy + sy + 0.25, z, z + 0.45)
                    box(o, DARK, cx + sx * 1.18 - 0.03, cx + sx * 1.18 + 0.03, cy + sy - 0.25, cy + sy + 0.25, z + 0.45, z + 0.95)
desk_cluster('Engineering Office', '1F', 0.8, 7.1, 7.2, 14.2)
desk_cluster('Accounting Office', '1F', 20.1, 26.5, 6.8, 13.2)
def table(room, fl, cx, cy, lx, ly, seats=True):
    o = new(f'table {room}', 'furniture', fl, room); z = zf(fl)
    box(o, DESK, cx - lx / 2, cx + lx / 2, cy - ly / 2, cy + ly / 2, z + 0.72, z + 0.75)
    box(o, DARK, cx - lx / 2 + 0.2, cx + lx / 2 - 0.2, cy - 0.05, cy + 0.05, z, z + 0.72)
    if seats:
        n = max(1, int(lx / 0.7))
        for i in range(n):
            xx = cx - lx / 2 + (i + 0.5) * lx / n
            for sy in (-1, 1): box(o, DARK, xx - 0.22, xx + 0.22, cy + sy * (ly / 2 + 0.35) - 0.22, cy + sy * (ly / 2 + 0.35) + 0.22, z, z + 0.45)
table('Meeting R. 1F', '1F', 3.95, 21.5, 4.2, 1.2)
table('Meeting R. 2F', '2F', 1.8, 3.6, 4.6, 1.2); table('Meeting R. 2F', '2F', 6.8, 3.6, 4.6, 1.2)
for cx in (12.6, 14.9):
    table('Common Space', '1F', cx, 19.0, 0.9, 6.0, seats=False)
    o = new('chairs Common Space', 'furniture', '1F', 'Common Space')
    for yy in np.arange(16.5, 21.8, 0.75):
        for sx in (-0.72, 0.72):
            box(o, WOOD, cx + sx - 0.2, cx + sx + 0.2, yy - 0.2, yy + 0.2, L['ground'] + 0.42, L['ground'] + 0.46)
            box(o, FRAME, cx + sx - 0.02, cx + sx + 0.02, yy - 0.02, yy + 0.02, L['ground'], L['ground'] + 0.42)
            box(o, WOOD, cx + sx * 1.27 - 0.02, cx + sx * 1.27 + 0.02, yy - 0.2, yy + 0.2, L['ground'] + 0.46, L['ground'] + 0.85)
for nm, (x0, x1) in (('CEO R. 20 A', (11.5, 17.2)), ('CEO R. 20 B', (17.2, 23.0)), ('CEO R. 30', (23.0, 29.2))):
    table(nm, '2F', (x0 + x1) / 2, 2.6, 1.8, 0.8, seats=False)
    o = new(f'sofa {nm}', 'furniture', '2F', nm); box(o, DARK, x0 + 0.4, x0 + 1.2, 1.4, 3.6, L['f2'], L['f2'] + 0.42)
for nm, x0 in (('Manager R. 1', 0.0), ('Manager R. 2', 3.95)):
    table(nm, '1F', x0 + 1.9, 4.9, 1.4, 0.7, seats=False)
o = new('pantry counter', 'furniture', '1F', 'Pantry'); box(o, DESK, 9.15, 9.78, 20.0, 23.3, L['ground'], L['ground'] + 0.9)
o = new('storage shelves', 'furniture', '1F', 'Storage R.')
for yy in (15.3, 18.9): box(o, FRAME, 0.3, 3.1, yy - 0.2, yy + 0.2, L['ground'], L['ground'] + 2.0)
def wc_row(room, fl, x0, x1, yb, face, n):
    o = new(f'sanitary {room}', 'sanitary', fl, room); z = zf(fl)
    for i in range(n):
        cx = x0 + (i + 0.5) * (x1 - x0) / n
        box(o, CERAMIC, cx - 0.2, cx + 0.2, yb, yb + face * 0.7, z, z + 0.42)
        box(o, CERAMIC, cx - 0.22, cx + 0.22, yb, yb + face * 0.18, z + 0.42, z + 0.85)
        if i: box(o, PANEL, cx - (x1 - x0) / n / 2 - 0.02, cx - (x1 - x0) / n / 2 + 0.02, yb, yb + face * 1.5, z + 0.1, z + 2.0)
wc_row('Restroom 1F', '1F', 22.0, 27.2, 13.95, 1, 4)
wc_row('Restroom 1F back', '1F', 22.0, 27.2, 22.55, -1, 4)
wc_row('Restroom 2F', '2F', 18.0, 20.5, 7.98, -1, 2)
o = new('basins', 'sanitary', '1F', 'Corridor R'); box(o, CERAMIC, 21.0, 21.6, 17.65, 19.15, L['ground'], L['ground'] + 0.85)

# ================================================================= site
SI = P['site']; RD = P['road']
o = new('site ground', 'site', 'EXT', ''); box(o, GRASS, SI['x0'], SI['x1'], SI['y0'], SI['y1'], -0.12, -0.02)
o = new('verge', 'site', 'EXT', ''); box(o, GRASS, SI['x0'] - 20, SI['x1'] + 20, RD['y1'], SI['y0'], -0.12, -0.02)
o = new('road Kanjanavanich', 'site', 'EXT', ''); box(o, ASPH, SI['x0'] - 20, SI['x1'] + 20, RD['y0'], RD['y1'], -0.10, 0.0)
for xx in np.arange(SI['x0'] - 18, SI['x1'] + 18, 6.0):
    box(o, LINE, xx, xx + 3.0, (RD['y0'] + RD['y1']) / 2 - 0.06, (RD['y0'] + RD['y1']) / 2 + 0.06, 0.0, 0.005)
o = new('driveway', 'site', 'EXT', ''); o['walkable'] = True
box(o, ASPH, -21.0, 48.0, SI['y0'], P['factory']['y0'], -0.02, 0.0)
box(o, ASPH, 4.0, 10.5, RD['y1'], SI['y0'], -0.02, 0.0)                 # entrance from the road
ap = new('footpath apron', 'slab', 'EXT', ''); ap['walkable'] = True
for x0, x1, y0, y1 in ((-1.40, 28.70, 2.0, 3.6), (-1.40, 0.0, 3.6, 24.6), (27.30, 28.70, 5.85, 24.6), (0.0, 27.30, 23.6, 24.6),
                       (19.30, 27.30, 3.6, 5.85), (-1.40, 7.90, 2.0, 3.6)):
    box(ap, PAVE, x0, x1, y0, y1, 0.0, L['footpath'])
FE = P['fence']; o = new('front fence', 'fence', 'EXT', '')
for xx in np.arange(SI['x0'], SI['x1'] + 0.01, FE['post']):
    if 3.5 < xx < 11.0: continue
    box(o, WHITE, xx - 0.15, xx + 0.15, FE['y'] - 0.15, FE['y'] + 0.15, 0.0, FE['h'] + 0.1)
for a, b_ in ((SI['x0'], 3.5), (11.0, SI['x1'])):
    box(o, WHITE, a, b_, FE['y'] - 0.08, FE['y'] + 0.08, 0.0, FE['wall_h'])
    for xx in np.arange(a + 0.1, b_, 0.20): box(o, FRAME, xx - 0.015, xx + 0.015, FE['y'] - 0.015, FE['y'] + 0.015, FE['wall_h'], FE['h'])
    box(o, FRAME, a, b_, FE['y'] - 0.03, FE['y'] + 0.03, FE['h'] - 0.05, FE['h'])
# parking stalls (lines + metadata)
PK = P['parking']
def stalls(prefix, x0, x1, y0, n, first, w):
    for i in range(n):
        ya = y0 + i * w; o = new(f'stall {prefix}{first + n - 1 - i}', 'parking', 'EXT', ''); o['bbox2d'] = [x0, x1, ya, ya + w]
        box(o, LINE, x0, x1, ya - 0.05, ya + 0.05, 0.0, 0.006)
        if i == n - 1: box(o, LINE, x0, x1, ya + w - 0.05, ya + w + 0.05, 0.0, 0.006)
for key, pre in (('A_left', 'A'), ('A_right', 'A'), ('B_left', 'B'), ('B_right', 'B')):
    s_ = PK[key]; stalls(pre, s_['x0'], s_['x1'], s_['y0'], s_['n'], s_['ids'], PK['stall_w'] if pre == 'A' else 2.70)
for nm, x0, x1 in PK['A_front']:
    o = new(f'stall {nm}', 'parking', 'EXT', ''); o['bbox2d'] = [x0, x1, *PK['A_front_y']]
    box(o, LINE, x0 - 0.05, x0 + 0.05, PK['A_front_y'][0], PK['A_front_y'][1], 0.0, 0.006)
    box(o, LINE, x1 - 0.05, x1 + 0.05, PK['A_front_y'][0], PK['A_front_y'][1], 0.0, 0.006)
# factory (existing, simple)
F = P['factory']; o = new('existing factory', 'factory', 'EXT', ''); ymid = (F['y0'] + F['y1']) / 2
for xx in np.arange(F['x0'], F['x1'] + 0.01, F['bay']):
    for yy in (F['y0'], F['y1']): box(o, NAVY, xx - 0.15, xx + 0.15, yy - 0.15, yy + 0.15, 0.0, F['eave'])
box(o, FACT, F['x0'], F['x1'], F['y1'] - 0.1, F['y1'], 0.0, F['eave'])
for xx in (F['x0'], F['x1']):
    box(o, FACT, xx - 0.05, xx + 0.05, F['y0'], F['y1'], 0.0, F['eave'])
    o['parts'].append((FACT, np.array([[xx, F['y0'], F['eave']], [xx, F['y1'], F['eave']], [xx, ymid, F['ridge']]]), np.array([[0, 1, 2]])))
for ya, yb in ((F['y0'] - 1.0, ymid), (ymid, F['y1'] + 0.5)):
    za = F['eave'] if ya < ymid else F['ridge']; zb = F['ridge'] if ya < ymid else F['eave']
    hexa(o, FACT, [[F['x0'] - 0.5, ya, za], [F['x1'] + 0.5, ya, za], [F['x0'] - 0.5, yb, zb], [F['x1'] + 0.5, yb, zb],
                   [F['x0'] - 0.5, ya, za + 0.1], [F['x1'] + 0.5, ya, za + 0.1], [F['x0'] - 0.5, yb, zb + 0.1], [F['x1'] + 0.5, yb, zb + 0.1]])
box(o, RC, F['x0'], F['x1'], F['y0'], F['y1'], -0.02, 0.15)
# trees (deterministic)
rng = np.random.RandomState(2000); o = new('trees', 'tree', 'EXT', '')
spots = [(x, RD['y0'] - 4.0) for x in np.arange(SI['x0'] + 4, SI['x1'], 9.0)]
spots += [(-26.0, y) for y in np.arange(2, 30, 7.0)] + [(52.0, y) for y in np.arange(2, 30, 7.0)] + [(x, 80.0) for x in np.arange(-40, 70, 10.0)]
for x, y in spots:
    hgt = 5.0 + rng.rand() * 2.5; r = 1.6 + rng.rand() * 0.8
    bar(o, TRUNK, [x, y, 0], [x, y, hgt - r], 0.25, 0.25)
    box(o, PLANT, x - r, x + r, y - r, y + r, hgt - 2 * r * 0.8, hgt)
    box(o, PLANT, x - r * 0.7, x + r * 0.7, y - r * 1.15, y + r * 1.15, hgt - r * 1.3, hgt - r * 0.2)

# ================================================================= export
def export():
    os.makedirs(OUT, exist_ok=True)
    groups = {}   # (mat, type) -> list of (obj index, V, F)
    for oi, o in enumerate(OBJS):
        for m, V, F in o['parts']: groups.setdefault((m, o['type']), []).append((oi, V, F))
    chunks = []; objmeta = [dict(id=i, name=o['name'], type=o['type'], floor=o['floor'], room=o['room'], ranges=[],
                               **{k: v for k, v in o.items() if k not in ('name', 'type', 'floor', 'room', 'parts')}) for i, o in enumerate(OBJS)]
    for (m, ty) in sorted(groups):
        Vs = []; Fs = []; nv = 0; nf = 0; ranges = {}
        for oi, V, F in groups[(m, ty)]:
            Vs.append(V); Fs.append(F + nv); r = ranges.setdefault(oi, [nf, 0]); r[1] += len(F); nv += len(V); nf += len(F)
        V = np.concatenate(Vs); F = np.concatenate(Fs)
        ci = len(chunks); chunks.append(dict(k=m, ty=ty, v=V, f=F))
        for oi, (a, c) in ranges.items(): objmeta[oi]['ranges'].append([ci, a, c])
    # bbox per object
    for oi, o in enumerate(OBJS):
        if o['parts']:
            allv = np.concatenate([V for _, V, _ in o['parts']]); objmeta[oi]['bbox'] = [round(float(x), 3) for x in (*allv.min(0), *allv.max(0))]
    buf = bytearray(); js = []
    def pad():
        while len(buf) % 4: buf.append(0)
    for c in chunks:
        v, f = c['v'], c['f']; mn = v.min(0); ex = np.maximum(v.max(0) - mn, 1e-5)
        q = np.round((v - mn) / ex * 65535).astype(np.uint16)
        e = dict(k=c['k'], ty=c['ty'], p=len(buf), n=len(v)); buf += q.tobytes(); pad()
        b = len(v) > 65535; e['i'] = len(buf); e['c'] = int(f.size); e['b'] = 1 if b else 0
        buf += f.astype(np.uint32 if b else np.uint16).tobytes(); pad()
        e['mn'] = [round(float(x), 5) for x in mn]; e['ex'] = [round(float(x), 6) for x in ex]; js.append(e)
    open(os.path.join(OUT, 'geo.bin'), 'wb').write(bytes(buf))
    json.dump(dict(mats=MATS, chunks=js, frame=dict(x='along road, +x = true north (Hat Yai)', y='+y = away from road = true west (factory)', z='up'),
                   version=P.get('version', 1)), open(os.path.join(OUT, 'geo.json'), 'w'), separators=(',', ':'))
    rooms = [dict(name=r[0], floor=r[1], rect=r[2:6], area_table=r[6], finish=r[7]) for r in ROOMS]
    json.dump(dict(objects=objmeta, rooms=rooms), open(os.path.join(OUT, 'objects.json'), 'w'), separators=(',', ':'))
    write_glb(chunks)
    tri = sum(len(c['f']) for c in chunks)
    print(f'objects {len(OBJS)}  chunks {len(chunks)}  tris {tri}  geo.bin {len(buf)/1e6:.2f} MB')

def write_glb(chunks):
    """one node per chunk, three.js y-up: (x, z, -y)"""
    bin_ = bytearray(); views = []; accs = []; meshes = []; nodes = []; mats = []; mi = {}
    def add(data, target):
        while len(bin_) % 4: bin_.append(0)
        views.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(data), target=target)); bin_.extend(data); return len(views) - 1
    for c in chunks:
        k = c['k']
        if k not in mi:
            M = MATS[k]; a = 0.35 if M['glass'] >= 1 else (0.6 if M['glass'] > 0 else 1.0)
            mt = dict(name=M['names'][0], pbrMetallicRoughness=dict(baseColorFactor=[*M['color'], a], metallicFactor=M['metal'], roughnessFactor=M['rough']))
            if a < 1: mt['alphaMode'] = 'BLEND'; mt['doubleSided'] = True
            if M['emit']: mt['emissiveFactor'] = [M['emit']] * 3
            mi[k] = len(mats); mats.append(mt)
        V = c['v'][c['f'].reshape(-1)]           # non-indexed -> flat shading
        V = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1).astype(np.float32)
        tri = V.reshape(-1, 3, 3); n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        N = np.repeat(n, 3, axis=0).astype(np.float32)
        pv = add(V.tobytes(), 34962); nv = add(N.tobytes(), 34962)
        accs.append(dict(bufferView=pv, componentType=5126, count=len(V), type='VEC3', min=V.min(0).tolist(), max=V.max(0).tolist()))
        accs.append(dict(bufferView=nv, componentType=5126, count=len(N), type='VEC3'))
        meshes.append(dict(name=f"{c['ty']}|{MATS[k]['names'][0]}", primitives=[dict(attributes=dict(POSITION=len(accs) - 2, NORMAL=len(accs) - 1), material=mi[k])]))
        nodes.append(dict(mesh=len(meshes) - 1, name=meshes[-1]['name'], extras=dict(type=c['ty'])))
    while len(bin_) % 4: bin_.append(0)
    gl = dict(asset=dict(version='2.0', generator='s2000 build_model.py'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes,
              meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(bin_))])
    j = json.dumps(gl, separators=(',', ':')).encode()
    while len(j) % 4: j += b' '
    out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(bin_)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_)
    open(os.path.join(OUT, 'geo.glb'), 'wb').write(out)

export()
