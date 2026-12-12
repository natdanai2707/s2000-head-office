"""Architecture changes agreed with Surf: the only edits to the DAE geometry (everything else is as drawn).
Used by design/tools/import_dae.py (model/) and structure/tools/extract_steel.py (clash work), so both see the same building."""
import os
import numpy as np
# 1 Dec 2026 (rev E6, Surf: roof not above the front ring; joists sloped 5 deg to the back, hidden gutter inside): the sheet stays as drawn
# (+7.19 front -> +6.73 at the gutter); the hidden gutter sole (SketchUp group_644, +6.44) rises to +6.56 so the sloped joists pass under it.
LIFTS = [('group_644', 0.12, lambda z: np.abs(z - 6.44) < 0.005)]
def apply(key, V):
    """key: SketchUp node path ('a/b/c'); V (..., 3) local metres. Returns V (copied if changed)."""
    k = '/' + key + '/'
    for name, dz, sel in LIFTS:
        if '/' + name + '/' in k:
            V = V.copy(); m = sel(V[..., 2]); V[..., 2] = np.where(m, V[..., 2] + dz, V[..., 2])
    return V

# ------------------------------------------------------------------------------------------------------------------------------
# 2 Dec 2026 (Surf, walk-mode review):
#  (a) the stair handrails double the mesh guards they run beside (Surf, twice): both handrails + posts of the main stair go
#      (tread / landing instances of group_276, x 10.03-10.16 and 11.60-11.76, incl. the top tie instance_1596 and landing rails 1593/1597).
#  (b) the wall between Procurement and Engineering goes (group_219 east of the storage partition x 3.75); end cap at x 3.75.
#  (c) windows to the main road: Manager R. 1 + 2 (front wall group_230, y 3.61-3.81) and Accounting (front wall group_275, y 5.9-6.2; 2 windows in the bays between columns C4),
#      sill +0.80, head +2.40 over the floor +0.59 [ASSUMED sizes], aluminium frame 50 mm + clear glass like the office glass walls.
#      The 8 tall cabinets on the Accounting front wall (group_565 Component_428 x 20.26-27.10) move to the east wall (back at x 27.10).
#  (d) Water System: walls and end louvers removed (group_273, group_266, louver blades instance_1653..1659); the tanks stand in the open:
#      3 x 2,000 L stainless tanks D 1.30 x H 1.85 on the +0.14 slab + booster pump set [ASSUMED, no tank in the SketchUp model].
import re as _re
import option_c
REMOVE = [r'^group_211/group_273$', r'^group_211/group_266$', r'^group_211/instance_165[3-9]/']
HANDRAIL = r'^group_211/group_276/instance_15(2[89]|[3-9]\d)$'          # tread instances (not 1566 mesh wall, 1594 guard rail)
def _boxes():
    W = []
    for x0, x1 in ((0.80, 3.40), (4.60, 7.20)): W.append(('group_230', (x0, x1, 3.55, 3.87, 1.39, 2.99), 'y', 3.71))
    for x0, x1 in ((20.75, 22.85), (23.65, 25.75)): W.append(('group_275', (x0, x1, 5.84, 6.26, 1.39, 2.99), 'y', 6.05))   # between columns C4 x 20.35 / 23.25 / 26.15
    return W
WINDOWS = _boxes()
CUTS = [('group_219', (3.75, 7.85, 14.85, 15.15, 0.50, 3.50))] + [(k, b) for k, b, _, _ in WINDOWS]
def _clip(poly, ax, val, keep_ge):
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        pin = (p[ax] >= val) if keep_ge else (p[ax] <= val); qin = (q[ax] >= val) if keep_ge else (q[ax] <= val)
        if pin: out.append(p)
        if pin != qin:
            t = (val - p[ax]) / (q[ax] - p[ax]); out.append(p + (q - p) * t)
    return out
def _fan(poly):
    return [np.array([poly[0], poly[i], poly[i + 1]]) for i in range(1, len(poly) - 1)]
def subtract_box(V, b):
    """triangles V (n,3,3) minus the axis-aligned box b=(x0,x1,y0,y1,z0,z1): exact polygon clipping, pieces re-triangulated."""
    lo, hi = np.array(b[0::2]), np.array(b[1::2]); out = []
    for t in V:
        if (t.min(0) >= hi).any() or (t.max(0) <= lo).any(): out.append(t); continue
        poly = list(t)
        for ax in range(3):
            for val, high in ((lo[ax], False), (hi[ax], True)):        # the part outside this face is kept, the rest goes on inward
                outside = _clip(poly, ax, val, high)
                if len(outside) >= 3: out += _fan(outside)
                poly = _clip(poly, ax, val, not high)
                if len(poly) < 3: break
            if len(poly) < 3: break
    out = [t for t in out if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-9]
    return np.array(out).reshape(-1, 3, 3)
CAB = r'^group_565/instance_(209[2-9])/'
def _move_cabinet(V):
    W = V.copy(); x, y = V[..., 0], V[..., 1]
    W[..., 0] = 27.10 - (y - 6.20); W[..., 1] = 6.85 + (x - 20.26); return W
# 4 Dec 2026 (Surf): the office moves 15 m to the left (-x) on the site. Done by moving everything that is NOT the office +15 m in x,
# so the office, its steel BIM, drawings and BOQ keep their coordinates. Office = the groups below (incl. its carports and pads);
# the kerbed yard paving moves with the office (Surf); the road-fence items in group_565 stay with the site.
SITE_DX = 15.0
# 4 Dec 2026 (Surf): front letters on the bar posts: "2000" one post to the right (14.55/17.45/20.35/23.25 -> 17.45/20.35/23.25/26.15),
# "S" to where the "2" was (post 6.95 -> 14.55).
SIGN_MOVE = [(r'^group_426/group_427/group_428/', 7.60), (r'^group_426/group_427/(group_429|instance_166[678])/', 2.90)]
OFFICE = r'^(group_565|group_426|group_551|group_211|group_64\d|instance_26(5[78]|8[6-9]|9[01]))(/|$)'
OFFICE_NOT = r'^group_565/group_591(/|$)'
def is_site(key):
    key = key.replace('SketchUp/', '')
    return not _re.search(OFFICE, key) or bool(_re.search(OFFICE_NOT, key))
def apply_all(key, V):
    """apply() + 2 Dec changes + 4 Dec site shift. Returns V (possibly empty)."""
    V = apply(key, V); key = key.replace('SketchUp/', '')
    if is_site(key): V = V.copy(); V[..., 0] += SITE_DX; return V
    for pat, dx in SIGN_MOVE:
        if _re.search(pat, key + '/'): V = V.copy(); V[..., 0] += dx
    if any(_re.search(p, key + '/') or _re.search(p, key) for p in REMOVE): return V[:0]
    if _re.search(HANDRAIL, key) and not key.endswith(('instance_1566', 'instance_1594')):   # both handrails + posts (x 10.07-10.12 and 11.67-11.72); treads, nosings, supports stay
        c = V.mean(1); V = V[~(((c[:, 0] > 11.60) & (c[:, 0] < 11.76)) | ((c[:, 0] > 10.03) & (c[:, 0] < 10.16)))]
    if _re.search(CAB, key + '/'): V = _move_cabinet(V)
    for k, b in CUTS:
        if key.endswith('/' + k) or key == k: V = subtract_box(V, b)
    if option_c.ON: V = option_c.apply(key, V)          # feng shui option C model (model_c/ only, S2K_OPT=C)
    return V
def _quad(a, b, c, d):                                               # both windings (the DAE is double-sided)
    a, b, c, d = map(np.array, (a, b, c, d)); return [np.array([a, b, c]), np.array([a, c, d]), np.array([a, c, b]), np.array([a, d, c])]
def _box(x0, x1, y0, y1, z0, z1):
    P = lambda i, j, k: (x1 if i else x0, y1 if j else y0, z1 if k else z0); T = []
    T += _quad(P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0)); T += _quad(P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1))
    T += _quad(P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)); T += _quad(P(0, 1, 0), P(1, 1, 0), P(1, 1, 1), P(0, 1, 1))
    T += _quad(P(0, 0, 0), P(0, 1, 0), P(0, 1, 1), P(0, 0, 1)); T += _quad(P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1))
    return T
def _cyl(cx, cy, r, z0, z1, n=24):
    T = []; a = np.linspace(0, 2 * np.pi, n + 1)
    for i in range(n):
        p0 = (cx + r * np.cos(a[i]), cy + r * np.sin(a[i])); p1 = (cx + r * np.cos(a[i + 1]), cy + r * np.sin(a[i + 1]))
        T += _quad((*p0, z0), (*p1, z0), (*p1, z1), (*p0, z1))
        for z in (z0, z1): T += [np.array([(cx, cy, z), (*p0, z), (*p1, z)]), np.array([(cx, cy, z), (*p1, z), (*p0, z)])]
    return T
def extra():
    """New geometry: [(object key, material spec, V)]; material spec = DAE material name to reuse, or dict(name, color, alpha) for a new one."""
    out = []
    # (b) end cap of the cut Procurement wall
    out.append(('arch/procurement_wall_end', 'material_27', np.array(_quad((3.75, 14.9, 0.59), (3.75, 15.1, 0.59), (3.75, 15.1, 3.39), (3.75, 14.9, 3.39)))))
    # (c) windows: reveals (plaster), frame (aluminium), glass
    for i, (k, (x0, x1, y0, y1, z0, z1), ax, yc) in enumerate(WINDOWS):
        ya, yb = (3.61, 3.81) if k == 'group_230' else (5.90, 6.20)
        rv = _quad((x0, ya, z0), (x1, ya, z0), (x1, yb, z0), (x0, yb, z0)) + _quad((x0, ya, z1), (x1, ya, z1), (x1, yb, z1), (x0, yb, z1)) \
           + _quad((x0, ya, z0), (x0, yb, z0), (x0, yb, z1), (x0, ya, z1)) + _quad((x1, ya, z0), (x1, yb, z0), (x1, yb, z1), (x1, ya, z1))
        out.append((f'arch/window_{k}_{i}', 'material_27', np.array(rv)))
        f, t = 0.05, 0.03; fr = []
        fr += _box(x0, x1, yc - t, yc + t, z0, z0 + f) + _box(x0, x1, yc - t, yc + t, z1 - f, z1)
        fr += _box(x0, x0 + f, yc - t, yc + t, z0, z1) + _box(x1 - f, x1, yc - t, yc + t, z0, z1)
        xm = (x0 + x1) / 2; fr += _box(xm - f / 2, xm + f / 2, yc - t, yc + t, z0, z1)               # centre mullion
        out.append((f'arch/window_{k}_{i}', 'Aluminum_Anodized_Clear_4', np.array(fr)))
        out.append((f'arch/window_{k}_{i}', 'Glass_Window_Neutral', np.array(_quad((x0 + f, yc, z0 + f), (x1 - f, yc, z0 + f), (x1 - f, yc, z1 - f), (x0 + f, yc, z1 - f)))))
    # (d) water tanks + pump set on the Water System slab (+0.14)
    st = dict(name='stainless_tank', color=[0.78, 0.79, 0.80], alpha=1.0); zb = 0.14
    for j, cx in enumerate((19.2, 21.0, 22.8)):
        T = _box(cx - 0.75, cx + 0.75, 23.6 - 0.75, 23.6 + 0.75, zb, zb + 0.15)                  # concrete plinth
        out.append((f'arch/water_tank_{j + 1}', 'Concrete_Reflective_A01_2m', np.array(T)))
        out.append((f'arch/water_tank_{j + 1}', st, np.array(_cyl(cx, 23.6, 0.65, zb + 0.15, zb + 2.00))))
    pump = dict(name='pump_blue', color=[0.10, 0.25, 0.55], alpha=1.0)
    out.append(('arch/booster_pump', 'Concrete_Reflective_A01_2m', np.array(_box(24.4, 25.8, 23.1, 24.1, zb, zb + 0.15))))
    out.append(('arch/booster_pump', pump, np.array(_box(24.55, 25.65, 23.25, 23.95, zb + 0.15, zb + 0.75))))
    out.append(('arch/booster_pump', st, np.array(_cyl(25.1, 23.6, 0.20, zb + 0.75, zb + 1.35, 16))))
    out += water_yard_fence() + factory_machines() + factory_mid_columns() + yard_surfaces()
    if option_c.ON: out = [o for o in out if not option_c.removed(o[0])] + option_c.extra()
    return out

# ---------------- (e) water tank yard: steel frame + chain-link mesh on the 3 open sides (x 17.30-27.30, y 22.60-24.60), gate 1.0 m on the north side
MESH = dict(name='chain_link_mesh', color=[0.66, 0.68, 0.70], alpha=1.0)     # viewers cut 50 mm diamonds into it (steel_build.js chainLink)
FENCE_H = 2.40                                                               # [ASSUMED] fence height
def water_yard_fence():
    out = []; X0, X1, Y0, Y1 = 17.30, 27.30, 22.60, 24.60; z0, z1 = 0.14, 0.14 + FENCE_H; p, r = 0.025, 0.020   # posts 50x50, rails 40x40
    G0, G1 = 25.60, 26.60                                                    # gate opening on the north side (towards the factory)
    fr, me = [], []
    def post(x, y): return _box(x - p, x + p, y - p, y + p, 0.0, z1)
    def run(ax, c, a, b):                                                    # rails + mesh along one straight run between posts
        q = []
        for zr in (z0 + 0.05, (z0 + z1) / 2, z1 - 0.03):
            q += _box(a, b, c - r, c + r, zr - r, zr + r) if ax == 'y' else _box(c - r, c + r, a, b, zr - r, zr + r)
        m = _quad((a, c, z0 + 0.05), (b, c, z0 + 0.05), (b, c, z1 - 0.03), (a, c, z1 - 0.03)) if ax == 'y' else \
            _quad((c, a, z0 + 0.05), (c, b, z0 + 0.05), (c, b, z1 - 0.03), (c, a, z1 - 0.03))
        return q, m
    open_back = os.environ.get('S2K_OPT') == 'E'                             # option E: the yard grows 2 m to the factory for the AC units (option_c.py)
    for x in ((X0, 24.80, G0 - 0.05, G1 + 0.05, X1) if open_back else (X0, 19.80, 22.30, 24.80, G0 - 0.05, G1 + 0.05, X1)): fr += post(x, Y1)
    fr += post(X0, Y0 + p) + post(X1, Y0 + p)
    for ax, c, a, b in ((() if open_back else (('y', Y1, X0, 24.80),)) + (('y', Y1, 24.80, G0 - 0.05), ('y', Y1, G1 + 0.05, X1), ('x', X0, Y0, Y1), ('x', X1, Y0, Y1))):
        q, m = run(ax, c, a, b); fr += q; me += m
    out.append(('arch/water_yard_fence', '__Color_M07_4', np.array(fr)))
    out.append(('arch/water_yard_fence', MESH, np.array(me)))
    # gate leaf: frame 40x40 + mesh; 1.0 x 2.1 m, so import_dae classes it as a door and walk mode lets you through
    g0, g1, gz0, gz1 = G0 + 0.01, G1 - 0.01, z0 + 0.06, z0 + 2.16
    gf = _box(g0, g0 + 2 * r, Y1 - r, Y1 + r, gz0, gz1) + _box(g1 - 2 * r, g1, Y1 - r, Y1 + r, gz0, gz1) \
       + _box(g0, g1, Y1 - r, Y1 + r, gz0, gz0 + 2 * r) + _box(g0, g1, Y1 - r, Y1 + r, gz1 - 2 * r, gz1)
    out.append(('arch/water_yard_gate', '__Color_M07_4', np.array(gf)))
    out.append(('arch/water_yard_gate', MESH, np.array(_quad((g0, Y1, gz0), (g1, Y1, gz0), (g1, Y1, gz1), (g0, Y1, gz1)))))
    return out

# ---------------- (f) factory machinery from the machine layout drawing (S2000 ... _BP.01-12-69.dwg, sheet 'แปลนพื้นชั้นที่1', metres)
# DWG -> model: grid 1 x 296.79 -> -28.35, grid B y 642.66 -> 53.60 (columns of the existing factory, instance_2434). No rotation, no mirror.
DWG_DX, DWG_DY, FZ = -325.14 + SITE_DX, -589.06, 0.10                                   # factory slab top +0.10
MC = dict(green=dict(name='machine_green', color=[0.27, 0.45, 0.36], alpha=1.0), white=dict(name='machine_white', color=[0.88, 0.89, 0.90], alpha=1.0),
          steel=dict(name='machine_steel', color=[0.30, 0.31, 0.33], alpha=1.0), yellow=dict(name='machine_yellow', color=[0.88, 0.70, 0.12], alpha=1.0),
          blue=dict(name='machine_blue', color=[0.12, 0.30, 0.60], alpha=1.0))
# (no., name, DWG centre x, y, size along x, along y, height, colour); sizes from the DWG outlines where drawn, else typical [ASSUMED]
MACHINES = [
    (1, 'laser cutter', 323.80, 658.60, 9.00, 2.80, 1.90, 'white'),
    (2, 'shear HACO', 348.29, 659.47, 4.00, 2.00, 2.10, 'green'),
    (3, 'press brake', 354.54, 659.47, 4.50, 2.00, 2.35, 'green'),
    (4, 'CNC gas cutter 2', 315.49, 645.81, 6.00, 4.00, 0.75, 'steel'),
    (5, 'CNC gas cutter 1', 329.49, 645.81, 6.00, 4.00, 0.75, 'steel'),
    (6, 'plate roller 1', 342.30, 645.71, 1.02, 3.80, 1.50, 'green'),
    (6, 'plate roller 2', 351.30, 645.71, 1.02, 3.80, 1.50, 'green'),
    (6, 'plate roller 3', 360.30, 645.71, 1.02, 3.80, 1.50, 'green'),
    (7, 'lathe 4', 299.66, 660.35, 2.60, 0.90, 1.30, 'green'),
    (7, 'lathe 3', 302.89, 660.40, 2.60, 0.90, 1.30, 'green'),
    (7, 'lathe 2', 306.13, 660.49, 2.60, 0.90, 1.30, 'green'),
    (7, 'lathe 1', 309.36, 660.49, 2.60, 0.90, 1.30, 'green'),
    (8, 'press brake 8 ft', 314.50, 659.50, 3.00, 1.50, 2.30, 'green'),
    (9, 'radial drill', 298.00, 645.15, 1.00, 2.00, 2.40, 'green'),
    (10, 'punch shear AMADA', 302.10, 644.50, 1.40, 0.90, 1.80, 'blue'),
    (10, 'punch shear KY@WA', 305.60, 644.50, 1.40, 0.90, 1.80, 'blue'),
    (10, 'punch shear AS', 311.10, 654.53, 0.80, 1.40, 1.80, 'blue'),
    (11, 'band saw 1', 308.60, 644.50, 2.20, 0.90, 1.30, 'blue'),
    (11, 'band saw AS', 314.00, 655.90, 2.20, 0.90, 1.30, 'blue'),
    (12, 'drill press BP', 310.90, 658.30, 0.60, 0.90, 1.80, 'green'),
    (12, 'drill press AS', 310.90, 656.75, 0.60, 0.90, 1.80, 'green'),
    (13, 'milling 1', 303.51, 655.46, 1.60, 1.40, 2.00, 'green'),
    (13, 'milling 2', 300.81, 655.46, 1.60, 1.40, 2.00, 'green'),
    (14, 'shaper', 298.43, 655.20, 0.90, 1.60, 1.60, 'green'),
    (15, 'pipe roller 3', 360.99, 657.00, 1.20, 1.00, 1.30, 'blue'),
    (15, 'pipe roller 2', 363.99, 657.00, 1.20, 1.00, 1.30, 'blue'),
    (15, 'pipe roller 1', 367.59, 657.00, 1.20, 1.00, 1.30, 'blue'),
    (16, 'air compressor 1', 311.80, 642.15, 1.20, 0.55, 1.10, 'blue'),                  # beside the grid-B column (DWG outline 0.89 x 0.32)
    (16, 'air compressor 2', 356.80, 642.15, 1.20, 0.55, 1.10, 'blue'),
] + [(17, f'welding machine {i * 5 + j + 1}', x + (j - 2) * 0.80, 641.00, 0.50, 0.70, 0.80, 'yellow')
     for i, x in enumerate((319.32, 334.32, 349.32, 364.32)) for j in range(5)]          # 20 welders, 5 at each of the 4 stations
def factory_machines():
    out = []
    for no, name, cx, cy, sx, sy, h, col in MACHINES:
        x, y = cx + DWG_DX, cy + DWG_DY; key = f"factory_machines/m{no:02d}_{name.replace(' ', '_').replace('@', 'a')}"
        if no in (4, 5):                                                     # CNC cutting table + yellow gantry across it
            out.append((key, MC['steel'], np.array(_box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, FZ, FZ + h))))
            g = _box(x - 1.20, x - 0.70, y - sy / 2 - 0.40, y - sy / 2 - 0.10, FZ, FZ + 1.60) + _box(x - 1.20, x - 0.70, y + sy / 2 + 0.10, y + sy / 2 + 0.40, FZ, FZ + 1.60) \
              + _box(x - 1.20, x - 0.70, y - sy / 2 - 0.40, y + sy / 2 + 0.40, FZ + 1.30, FZ + 1.60)
            out.append((key, MC['yellow'], np.array(g)))
        elif no == 1:                                                        # laser: bed + enclosure housing at one end
            out.append((key, MC['white'], np.array(_box(x - sx / 2, x + sx / 2 - 2.0, y - sy / 2, y + sy / 2, FZ, FZ + 1.00))))
            out.append((key, MC['white'], np.array(_box(x + sx / 2 - 2.0, x + sx / 2, y - sy / 2, y + sy / 2, FZ, FZ + h))))
            out.append((key, MC['blue'], np.array(_box(x - sx / 2 + 0.3, x + sx / 2 - 2.3, y - 0.15, y + 0.15, FZ + 1.00, FZ + 1.25))))
        else:
            out.append((key, MC[col], np.array(_box(x - sx / 2, x + sx / 2, y - sy / 2, y + sy / 2, FZ, FZ + h))))
    return out

# ---------------- (g) factory middle row of columns on grid B (y 53.60) at every grid line, same section and height as the existing
# grid-B columns at grids 1, 11, 13 (instance_2435/2472/2436: 300 x 300, +0.11 .. +9.87). DWG shows a column at every grid on B.
TH = {1: 'เครื่องตัด LASER', 2: 'เครื่องตัด HACO', 3: 'เครื่องพับ', 4: 'เครื่องตัด CNC แก๊ส 2', 5: 'เครื่องตัด CNC แก๊ส 1', 6: 'เครื่องม้วนแผ่นเหล็ก/สแตนเลส',
      7: 'เครื่องกลึง', 8: 'เครื่องพับ 8 ฟุต', 9: 'สว่านเจาะแขนเรเดียล', 10: 'เครื่องตัด/ปั๊มรูเอนกประสงค์', 11: 'เครื่องเลื่อยสายพาน', 12: 'สว่านแท่น',
      13: 'เครื่อง Milling', 14: 'เครื่องไส', 15: 'เครื่องม้วนแป๊ป', 16: 'เครื่องปั๊มลม', 17: 'ตู้เชื่อม'}
def factory_mid_columns():
    out = []; y = 53.60; z0, z1 = 0.114, 9.874; b, tf, tw = 0.15, 0.015, 0.010
    for g in range(1, 13):
        if g in (10,): continue                                              # grid 11 (index 10) already has one
        x = -28.35 + SITE_DX + 7.5 * g
        if g == 12: continue                                                 # grid 13 = gable column, already there
        H = _box(x - b, x + b, y - b, y - b + tf, z0, z1) + _box(x - b, x + b, y + b - tf, y + b, z0, z1) + _box(x - tw / 2, x + tw / 2, y - b + tf, y + b - tf, z0, z1)
        H += _box(x - 0.25, x + 0.25, y - 0.25, y + 0.25, z0 - 0.02, z0 + 0.0)          # base plate
        out.append((f'factory/instance_2434_gridB_col_{g + 1}', '__Color_M07_4', np.array(H)))
    return out

# ---------------- yard surfaces (owner 2026-12-04): the SketchUp site ground is one tan face; split it into concrete and garden.
# Concrete = the kerbed yard (x -18.4..45.5, y -7.4..24.6), office coordinates: it moves with the office (Surf); the whole front
# of the office is concrete (Surf).
# Garden = a strip along the road fence and the ground outside the yard. Zones [ASSUMED], confirm with the owner.
CONC = dict(name='yard_concrete', color=[0.67, 0.67, 0.65], alpha=1.0)
GRASS = dict(name='garden_grass', color=[0.38, 0.50, 0.25], alpha=1.0)
def _flat(x0, x1, y0, y1, z):
    return _quad((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
def yard_surfaces():
    zc, zg = 0.012, 0.024; X0, X1 = -18.4, 45.5
    conc = _flat(X0, X1, -7.4, 24.6, zc)
    gr = []
    gr += _flat(-47.6 + SITE_DX, X0, -8.6, 24.6, zg) + _flat(-53.6 + SITE_DX, -47.6 + SITE_DX, -8.6, 18.6, zg)   # west (inside the rounded ground corner)
    gr += _flat(X1, 56.5 + SITE_DX, -8.6, 24.6, zg)                                                               # east
    gr += _flat(X0, X1, -8.0, -7.4, zg)                                                                           # strip along the road fence
    return [('arch/yard_concrete', CONC, np.array(conc)), ('arch/garden', GRASS, np.array(gr))]
