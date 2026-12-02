"""Architecture changes agreed with Surf: the only edits to the DAE geometry (everything else is as drawn).
Used by design/tools/import_dae.py (model/) and structure/tools/extract_steel.py (clash work), so both see the same building."""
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
def apply_all(key, V):
    """apply() + 2 Dec changes. Returns V (possibly empty)."""
    V = apply(key, V); key = key.replace('SketchUp/', '')
    if any(_re.search(p, key + '/') or _re.search(p, key) for p in REMOVE): return V[:0]
    if _re.search(HANDRAIL, key) and not key.endswith(('instance_1566', 'instance_1594')):   # both handrails + posts (x 10.07-10.12 and 11.67-11.72); treads, nosings, supports stay
        c = V.mean(1); V = V[~(((c[:, 0] > 11.60) & (c[:, 0] < 11.76)) | ((c[:, 0] > 10.03) & (c[:, 0] < 10.16)))]
    if _re.search(CAB, key + '/'): V = _move_cabinet(V)
    for k, b in CUTS:
        if key.endswith('/' + k) or key == k: V = subtract_box(V, b)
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
    return out
