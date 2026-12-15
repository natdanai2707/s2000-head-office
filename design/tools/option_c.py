"""Feng shui option C as a separate 3D model (Surf 7 Dec 2026: "แก้ไขแบบ 3d เป็นอีก option คือแก้ฮวงจุ้ยแบบ C อย่าลบอันเก่า").
model/ stays as it is. This builds model_c/ from the same DAE: arch_changes.apply_all + extra() call in here when S2K_OPT=C.
Run: python3 design/tools/option_c.py   (import_dae.py into model_c/, then steel, furniture, old frames, viewer files)
Layout source: design/fengshui/fs_data.py option C (rooms, doors, stair, spiral, pond, 12-bay truss).
Geometry only. The 12-bay truss, the cut 2F annex, the new stairs and the trimmed carport are NOT analysed [ASSUMED, needs structural calc]."""
import os, re, sys, json, math, shutil, subprocess
import numpy as np
OPT = os.environ.get('S2K_OPT', '').upper()
ON = OPT in ('C', 'D', 'E', 'F')      # D = C with the north wing of option A (11 Dec 2026, Surf), built into model_d/
OPTD = OPT in ('D', 'E', 'F')
VENT = OPT == 'F'                # F = D with a naturally ventilated hall: jalousie bands at the front, bi-fold back wall, HVLS fan (15 Dec 2026, Surf) -> model_f/
LOW = OPT == 'E'                 # E = D with the hall lowered and air-conditioned, link canopy to the factory cut (11 Dec 2026, Surf) -> model_e/
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
F1, F2 = 0.59, 3.69                     # finished floors 1F / 2F
H1, H2 = 3.39, 6.69                     # partition tops (into the ceiling voids, so no wall piece reads as a door leaf: h > 2.7)
P12 = [round(-1.75 + k * 30.80 / 12, 3) for k in range(13)]   # 12 equal truss bays (round 2q)

# ------------------------------------------------------------------ DAE objects removed in C (names as in model/objects.json)
REMOVE = [
    # south wing: old store / procurement / meeting-room walls and doors, manager walls with the old doors
    'arch/window_group_230_\\d$',
    'group_211/group_219', 'arch/procurement_wall_end', 'group_211/group_239', 'group_211/group_240', 'group_211/instance_1651',
    'group_211/group_248', 'group_211/instance_1662', 'group_211/instance_1645', 'group_211/instance_1647',
    'group_211/group_249/', 'group_211/group_241',
    # pantry back door and side door (kitchen gets a door from the hall)
    'group_211/group_265', 'group_211/group_272',
    # north wing: hall wall with the old doors, accounting / restroom / service partitions, cubicles, cabinets, exterior end doors
    'group_211/group_216', 'group_211/group_217', 'group_211/group_218', 'group_211/instance_1601', 'group_211/group_220',
    'group_211/group_221', 'group_211/group_224', 'group_211/group_227', 'group_211/group_228', 'group_211/group_232',
    'group_211/group_234', 'group_211/group_235', 'group_211/group_255', 'group_211/group_260', 'group_211/group_261',
    'group_211/group_357', 'group_211/instance_1625', 'group_211/instance_1626', 'group_211/instance_1643', 'group_211/instance_1644',
    'group_211/instance_1652', 'group_211/group_237', 'group_211/group_238', 'group_211/group_229', 'group_649',
    'group_565/group_589', 'group_565/group_590', 'group_565/instance_20[4-9]\\d/', 'group_565/instance_209[2-9]/',
    # main stair (moves to the south front corner of the hall) and the sign board on its side
    'group_211/group_276/instance_15([2-5]\\d|6[0-5])$', 'group_211/group_276/instance_159[0-35-9]$', 'group_211/group_276/group_277', 'group_565/group_583/',
    # front spiral (moves to the south head)
    'group_426/group_430/',
    # 2F: room partitions, corridor walls, room doors, CEO units, cabinets, annex partitions and end wall
    'group_426/group_511', 'group_426/group_512', 'group_426/group_527', 'group_426/group_528', 'group_426/group_518',
    'group_426/group_519', 'group_426/group_520', 'group_426/instance_1740/', 'group_426/instance_1743/', 'group_426/instance_1744/',
    'group_426/instance_1745/', 'group_426/instance_1746/', 'group_426/instance_1747/', 'group_426/instance_1750/',
    'group_565/instance_2001/', 'group_565/instance_2008/', 'group_565/instance_210[0-2]/',
    'group_426/group_524', 'group_426/group_525', 'group_426/group_523',
]
_RM = [re.compile('^' + p + ('' if p.endswith(('/', '$')) else '(/|$)')) for p in REMOVE]
# exact clipping (box cut of every triangle): mesh guard of the old stair, 2F edge rail at the new arrival, annex past x 20.275,
# carport roof around the new spiral, 2F south end wall door
CLIPS = [
    ('group_211/group_230', (-0.1, 8.1, 3.55, 3.84, 0.6, 3.6)),       # manager rooms: old front wall goes (rooms extend to y 2.85, 8 Dec 2026)
    ('group_211/group_276/instance_1566', (9.85, 11.95, 6.25, 15.4, 0.3, 4.75)),
    ('group_211/group_276/instance_1566', (13.6, 16.2, 5.9, 6.5, 3.6, 4.8)),
    ('group_211/group_276/instance_1594', (13.6, 16.2, 5.9, 6.5, 3.6, 4.8)),
    ('group_426/group_526', (20.3, 27.6, 5.9, 8.4, 3.0, 7.5)),
    ('group_643', (20.3, 27.6, 5.9, 8.4, 3.0, 7.5)),
    ('group_426/group_510', (-2.0, -1.5, 4.75, 5.65, 3.69, 5.89)),
    ('instance_2658/Component_367/', (-4.95, -1.95, 4.25, 7.25, 2.0, 3.3)),
    # 8 Dec 2026 (Surf): south carport cut back past the spiral, roof now starts at y 7.25 (spiral outer edge 7.07);
    # posts at y 5.9 go, new posts on the y 7.9 rafter line carry the new roof end
    ('instance_2658/Component_367/', (-6.7, 0.2, -0.2, 7.25, -0.1, 3.4)),
    ('instance_2686/Component_367/', (26.5, 34.5, -0.2, 5.90, -0.1, 3.4)),   # north carport: first post bay (y 0.1 to 5.9) goes, frame at y 6.0 stays
]
def removed(name): return any(r.search(name) for r in _RM)
def apply(name, V):
    """name: object key without 'SketchUp/'; V (n,3,3). Called by arch_changes.apply_all when S2K_OPT=C."""
    import arch_changes as ac
    if removed(name + ('/' if not name.endswith('/') else '')) or removed(name): return V[:0]
    for k, b in CLIPS + (LOW_CLIPS if LOW else []):
        if name == k or (k.endswith('/') and name.startswith(k)): V = ac.subtract_box(V, b)
    for pre, cx, k in SIGN_C:                       # S2000 letters centred on the bar: one per P12 post, k = 4..8 (mid letter on 13.65)
        if (name + '/').startswith(pre): V = V.copy(); V[..., 0] += P12[k] - cx
    return V
# letter centres after arch_changes.SIGN_MOVE -> P12 post index (7 Dec 2026, Surf: "ขยับป้าย S2000 ให้เข้ากลาง")
SIGN_C = [('group_426/group_427/group_428/', 14.525, 4), ('group_426/group_427/group_429/', 17.455, 5),
          ('group_426/group_427/instance_1666/', 20.36, 6), ('group_426/group_427/instance_1667/', 23.21, 7),
          ('group_426/group_427/instance_1668/', 26.16, 8)]

# ------------------------------------------------------------------ new geometry
def _q(a, b, c, d):
    a, b, c, d = map(np.array, (a, b, c, d)); return [np.array([a, b, c]), np.array([a, c, d]), np.array([a, c, b]), np.array([a, d, c])]
def _box(x0, x1, y0, y1, z0, z1):
    import arch_changes as ac; return ac._box(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), z0, z1)
WALL, GLASS, ALU, STEEL, MESH, DOOR, CONC, SAN = ('material_27', 'Glass_Window_Neutral', 'Aluminum_Anodized_Clear_4', '__Color_M07_4',
                                                  'Metal_Pattern_F_bmp_5cm_2', 'Veneer_C01_120cm', 'Concrete_Reflective_A01_2m', 'Whoite_plastic')
TREAD = 'Metal_Pattern_B_bmp_5cm'
SAN = dict(name='sanitary_white', color=[0.92, 0.92, 0.90], alpha=1.0)   # the DAE 'Whoite_plastic' is near black (0.008): WCs, basins, AC units showed black
ACU = dict(name='ac_unit_grey', color=[0.80, 0.81, 0.80], alpha=1.0)
FAN = dict(name='ac_fan_grille', color=[0.12, 0.13, 0.14], alpha=1.0)
METAL = 'material_32'                               # roof metal sheet, same colour as the wing roofs
WATER = dict(name='pond_water', color=[0.20, 0.45, 0.62], alpha=0.85)
LEAF = dict(name='tree_leaf', color=[0.10, 0.32, 0.09], alpha=1.0)
BARK = dict(name='tree_bark', color=[0.30, 0.20, 0.12], alpha=1.0)
OUT = []
def add(key, mat, T):
    if len(T): OUT.append(('option_c/' + key, mat, np.array(T).reshape(-1, 3, 3)))
def wall(key, ax, c, a, b, z0, z1, doors=(), t=0.10, mat=WALL, head=2.10, leaf=DOOR):
    """straight wall on line ax=c ('x': x = c, runs along y from a to b; 'y': y = c, runs along x) with door openings
    doors = [(d0, d1)] (head z0 + head; a separate leaf per door, classed as a door by import_dae so walk mode passes)."""
    T = []; segs = []; p = a
    for d0, d1 in sorted(doors):
        if d0 > p: segs.append((p, d0, z0, z1))
        segs.append((d0, d1, z0 + head, z1)); p = d1
    if p < b: segs.append((p, b, z0, z1))
    for s0, s1, za, zb in segs:
        T += _box(c - t / 2, c + t / 2, s0, s1, za, zb) if ax == 'x' else _box(s0, s1, c - t / 2, c + t / 2, za, zb)
    add(key, mat, T)
    for i, (d0, d1) in enumerate(sorted(doors)):
        n = 2 if d1 - d0 > 1.3 else 1; w = (d1 - d0) / n
        for j in range(n):
            e0, e1 = d0 + j * w + 0.01, d0 + (j + 1) * w - 0.01
            L = _box(c - 0.02, c + 0.02, e0, e1, z0 + 0.01, z0 + head - 0.01) if ax == 'x' else _box(e0, e1, c - 0.02, c + 0.02, z0 + 0.01, z0 + head - 0.01)
            add(f'{key}_door{i + 1}{"ab"[j] if n > 1 else ""}', leaf, L)
def glass(key, ax, c, a, b, z0, z1, gaps=(), mull=1.2):
    """glass wall (alu frame + mullions about every 1.2 m) with door gaps; door leaves are glass (classed as doors)."""
    G, F = [], []; p = a; segs = []
    for g0, g1 in sorted(gaps):
        if g0 > p: segs.append((p, g0))
        p = g1
    if p < b: segs.append((p, b))
    f = 0.05
    for s0, s1 in segs:
        G += _q(*[(c, u, z) if ax == 'x' else (u, c, z) for u, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))])
        n = max(1, round((s1 - s0) / mull)); xs = [s0 + (s1 - s0) * k / n for k in range(n + 1)]
        for u in xs: F += _box(c - 0.04, c + 0.04, u - f / 2, u + f / 2, z0, z1) if ax == 'x' else _box(u - f / 2, u + f / 2, c - 0.04, c + 0.04, z0, z1)
        for z in (z0, z1 - f): F += _box(c - 0.04, c + 0.04, s0, s1, z, z + f) if ax == 'x' else _box(s0, s1, c - 0.04, c + 0.04, z, z + f)
    add(key + '_glass', GLASS, G); add(key + '_frame', ALU, F)
    for i, (g0, g1) in enumerate(sorted(gaps)):
        n = 2 if g1 - g0 > 1.3 else 1; w = (g1 - g0) / n
        for j in range(n):
            e0, e1 = g0 + j * w + 0.01, g0 + (j + 1) * w - 0.01
            add(f'{key}_door{i + 1}{"ab"[j] if n > 1 else ""}', GLASS, _box(c - 0.015, c + 0.015, e0, e1, z0 + 0.01, z0 + 2.69) if ax == 'x' else _box(e0, e1, c - 0.015, c + 0.015, z0 + 0.01, z0 + 2.69))
            # door frame: own object, not a door
            fr = _box(c - 0.03, c + 0.03, e0, e0 + 0.04, z0, z0 + 2.7) + _box(c - 0.03, c + 0.03, e1 - 0.04, e1, z0, z0 + 2.7) if ax == 'x' else \
                 _box(e0, e0 + 0.04, c - 0.03, c + 0.03, z0, z0 + 2.7) + _box(e1 - 0.04, e1, c - 0.03, c + 0.03, z0, z0 + 2.7)
            add(f'{key}_doorframe{i + 1}{"ab"[j] if n > 1 else ""}', ALU, fr)
        if z1 > z0 + 2.75: G2 = _q(*[(c, u, z) if ax == 'x' else (u, c, z) for u, z in ((g0, z0 + 2.75), (g1, z0 + 2.75), (g1, z1), (g0, z1))]); add(f'{key}_transom{i + 1}', GLASS, G2)
def mesh_panel(key, pts):
    """vertical see-through guard panel (expanded metal) from 4 corner points, plus a steel top rail."""
    add(key, MESH, _q(*pts))
def flat(key, mat, x0, x1, y0, y1, z, t=0.10):
    add(key, mat, _box(x0, x1, y0, y1, z - t, z))

# ---- main stair: two flights + half landing, south front corner of the hall (x 10.05..13.65, y 6.30..8.85), arrives on a 2F landing
SX0, SX1, SY0, SYM, SY1 = 10.05, 13.65, 6.30, 7.575, 8.85
NR = 9; RISE = (F2 - F1) / (2 * NR); GO = 0.28; XL = SX1 - NR * GO     # landing edge x 11.13
ZL = F1 + NR * RISE
def main_stair():
    for i in range(NR):                                         # lower flight: from x 13.65 going -x, y 7.6..8.85
        z = F1 + (i + 1) * RISE; xa = SX1 - (i + 1) * GO
        add(f'stair_main_l{i + 1:02d}', TREAD, _box(xa, xa + GO + 0.02, SYM + 0.025, SY1, z - 0.04, z))
    flat('stair_main_landing', TREAD, SX0, XL, SY0, SY1, ZL, 0.06)
    for i in range(NR):                                         # upper flight: from x 11.13 going +x, y 6.30..7.55
        z = ZL + (i + 1) * RISE; xa = XL + i * GO
        add(f'stair_main_u{i + 1:02d}', TREAD, _box(xa - 0.02, xa + GO, SY0, SYM - 0.025, z - 0.04, z))
    flat('stair_main_top_landing', TREAD, SX1, 16.15, 6.20, SYM - 0.025, F2, 0.10)
    zl = lambda x: F1 + (SX1 - x) / GO * RISE                  # lower flight walking line
    zu = lambda x: ZL + (x - XL) / GO * RISE
    mesh_panel('stair_main_guard_mid', [(XL, SYM, zl(XL)), (SX1, SYM, F1), (SX1, SYM, zu(SX1) + 1.0), (XL, SYM, zu(XL) + 1.0)])
    mesh_panel('stair_main_guard_out', [(XL, SY1, zl(XL)), (SX1, SY1, F1), (SX1, SY1, F1 + 1.0), (XL, SY1, zl(XL) + 1.0)])
    mesh_panel('stair_main_guard_ld1', [(SX0, SY0, ZL), (SX0, SY1, ZL), (SX0, SY1, ZL + 1.0), (SX0, SY0, ZL + 1.0)])
    mesh_panel('stair_main_guard_ld2', [(SX0, SY1, ZL), (XL, SY1, ZL), (XL, SY1, ZL + 1.0), (SX0, SY1, ZL + 1.0)])
    mesh_panel('stair_main_guard_t1', [(SX1, SYM, F2), (16.15, SYM, F2), (16.15, SYM, F2 + 1.1), (SX1, SYM, F2 + 1.1)])
    mesh_panel('stair_main_guard_t2', [(16.15, 6.2, F2), (16.15, SYM, F2), (16.15, SYM, F2 + 1.1), (16.15, 6.2, F2 + 1.1)])
    mesh_panel('guard_2f_old_arrival', [(9.99, 6.21, F2), (11.68, 6.21, F2), (11.68, 6.21, F2 + 1.0), (9.99, 6.21, F2 + 1.0)])

# ---- spiral: south head, centre (-3.45, 5.75), r 1.30, 20 risers 0.14 -> 3.69, clockwise up, arrives on a landing at the 2F end door
SC = (-3.45, 5.75); SR0, SR1, SN = 0.12, 1.30, 20; SZ0 = 0.14
def spiral():
    cx, cy = SC; rise = (F2 - SZ0) / SN; da = 2 * np.pi / SN
    def P(r, a, z): return (cx + r * np.cos(a), cy + r * np.sin(a), z)
    for i in range(SN):
        z = SZ0 + (i + 1) * rise; a0, a1 = -(i + 1) * da - 0.02, -i * da + 0.02
        T = []
        for zz in (z, z - 0.04):
            T += [np.array([P(SR0, a0, zz), P(SR1, a0, zz), P(SR1, a1, zz)]), np.array([P(SR0, a0, zz), P(SR1, a1, zz), P(SR0, a1, zz)])]
            T += [np.array([P(SR0, a0, zz), P(SR1, a1, zz), P(SR1, a0, zz)]), np.array([P(SR0, a0, zz), P(SR0, a1, zz), P(SR1, a1, zz)])]
        T += _q(P(SR1, a0, z - 0.04), P(SR1, a1, z - 0.04), P(SR1, a1, z), P(SR1, a0, z))
        add(f'spiral_tread_{i + 1:02d}', TREAD, T)
    # outer wall: one smooth helical band (8 Dec 2026, Surf: no steps), bottom 0.25 under the nosing line, top 1.0 over it
    G = []; a_s, a_e = -2 * da, -SN * da; n = 72
    for k in range(n):
        b0, b1 = a_s + (a_e - a_s) * k / n, a_s + (a_e - a_s) * (k + 1) / n
        z0, z1 = SZ0 + (-b0 / da) * rise, SZ0 + (-b1 / da) * rise
        G += _q(P(SR1 + 0.02, b0, z0 - 0.25), P(SR1 + 0.02, b1, z1 - 0.25), P(SR1 + 0.02, b1, z1 + 1.0), P(SR1 + 0.02, b0, z0 + 1.0))
    add('spiral_wall', STEEL, G)
    import arch_changes as ac
    add('spiral_column', STEEL, ac._cyl(cx, cy, 0.10, 0.0, F2 + 1.1, 16))
    flat('spiral_landing', TREAD, cx, -1.90, 4.55, cy, F2, 0.08)
    # guards are solid steel plate (8 Dec 2026, Surf), not see-through mesh
    add('spiral_landing_guard1', STEEL, _box(cx, -1.92, 4.53, 4.57, F2, F2 + 1.1))
    add('spiral_landing_guard2', STEEL, _box(cx - 0.04, cx, 4.55, cy - 0.15, F2, F2 + 1.1))
    add('carport_new_post1', STEEL, _box(-1.50, -1.30, 7.80, 8.00, 0.0, 2.41))         # carry the new carport roof end [ASSUMED]
    add('carport_new_post2', STEEL, _box(-5.50, -5.30, 7.80, 8.00, 0.0, 2.76))
    add('spiral_door_2f', DOOR, _box(-1.77, -1.73, 4.76, 5.64, F2 + 0.01, F2 + 2.15))

def north_a():
    """Option D 1F north wing = option A layout without the documents room (11 Dec 2026, Surf): accounting at the front with its files
    room, men's restroom behind it, corridor, then service / housekeeping / women's restroom along the back. Same partitions as C (F1..H1)."""
    wall('d_hall_acc', 'x', 19.35, 6.20, 15.00, F1, H1, doors=[(9.5, 10.4)])
    wall('d_wc1_hall', 'x', 19.35, 15.05, 17.85, F1, H1)
    wall('d_acc_wc1', 'y', 15.00, 19.40, 27.10, F1, H1)
    wall('d_accdoc_n', 'y', 12.75, 19.40, 21.65, F1, H1, doors=[(20.0, 20.9)])
    wall('d_accdoc_e', 'x', 21.65, 12.80, 14.95, F1, H1)
    wall('d_corr_n', 'y', 17.85, 19.40, 23.55, F1, H1, doors=[(20.5, 21.4)])
    wall('d_wc1b_w', 'x', 23.55, 17.90, 19.30, F1, H1)
    wall('d_corr_s', 'y', 19.35, 17.30, 27.10, F1, H1, doors=[(18.2, 19.1), (20.4, 21.3), (22.3, 23.2)])
    wall('d_svc_w', 'x', 17.30, 19.40, 22.40, F1, 3.19)
    wall('d_svc_jan', 'x', 20.05, 19.40, 22.40, F1, H1)
    wall('d_jan_wc2', 'x', 21.65, 19.40, 22.40, F1, H1)
    add('d_end_infill', WALL, _box(27.10, 27.30, 6.20, 6.80, F1, 3.19) + _box(27.10, 27.30, 14.20, 14.90, F1, 3.19) + _box(27.20, 27.30, 15.10, 16.75, F1, 3.19))
    def cub(nm, yb, yf, xs):            # WC cubicles 0.90 wide, back wall at yb, front panel at yf (either direction)
        P = []; s = 1 if yf > yb else -1
        for x in xs + [xs[-1] + 0.9]: P += _box(x - 0.02, x + 0.02, yb + s * 0.05, yf, F1 + 0.15, F1 + 1.95)
        for i, x in enumerate(xs):
            P += _box(x, x + 0.15, yf - 0.02, yf + 0.02, F1 + 0.15, F1 + 1.95)
            add(f'{nm}_wc{i + 1}', SAN, _box(x + 0.25, x + 0.65, yb + s * 0.08, yb + s * 0.75, F1, F1 + 0.42))
            add(f'{nm}_tank{i + 1}', SAN, _box(x + 0.22, x + 0.68, yb + s * 0.06, yb + s * 0.25, F1 + 0.42, F1 + 0.80))
        add(f'{nm}_cubicles', WALL, P)
    cub('dwcM', 15.05, 16.55, [23.60, 24.50, 25.40, 26.30])                # men: 4 WC on the accounting wall
    for k, x in enumerate([24.20, 25.00, 25.80, 26.60]):                    # 4 urinals on the back wall of the L (y 19.30)
        add(f'dwcM_urinal{k + 1}', SAN, _box(x - 0.18, x + 0.18, 19.30 - 0.35, 19.30, F1 + 0.45, F1 + 1.10))
    add('dwcM_basin', SAN, _box(19.6, 21.6, 15.05, 15.60, F1 + 0.80, F1 + 0.88))
    cub('dwcF', 22.40, 20.90, [21.80, 22.70, 23.60, 24.50, 25.40, 26.30])   # women: 6 WC on the back wall
    add('dwcF_basin', SAN, _box(24.0, 26.0, 19.40, 19.95, F1 + 0.80, F1 + 0.88))

# ------------------------------------------------------------------ option E: lowered, air-conditioned hall (11 Dec 2026, Surf)
# The raised hall roof (group_551, ridge +7.4, clerestory louvres +4.19..+6.94) is cut down behind the front bay; the front bay
# y 6.06..10.50 keeps its height over the main stair and the 2F landing (headroom: 2F floor +3.69 + 2.10 = +5.79). The link roof to
# the factory (y 23.6..33.2) goes. New hall roof +4.80..+4.90 on the existing ring beams (+4.19) with new rafters [ASSUMED, not analysed];
# ceiling +3.69 = 3.10 m clear over the 1F floor (+0.59), 1.1 m plenum for cassette units, drain and refrigerant pipes.
LOW_CLIPS = [
    ('group_551/', (9.0, 18.2, 10.55, 23.75, 4.42, 9.0)),      # raised roof, clerestory, lantern posts above the ring beam
    ('group_551/', (9.0, 18.2, 23.75, 34.0, -1.0, 9.0)),       # link roof to the factory, whole
    ('group_565/', (9.0, 18.2, 10.55, 23.75, 4.42, 9.0)),      # pendant lights hung from the raised roof
    ('group_647', (9.0, 18.2, 10.55, 34.0, -1.0, 9.0)),         # front bay skylight sheet ran on to y 12.28 over the old lantern
]
HALL_CEIL, HALL_ROOF = 3.69, 4.80
HX0, HX1, HXR = 9.45, 17.80, 13.625                              # hall roof eaves and ridge line (gable along y, like the old lantern)
SLOPE = math.tan(math.radians(5.8))                               # same pitch as the old lantern roof (metal sandwich sheet, >= 5 deg)
def roof_top(x):
    """top of the hall roof sheet at x: +4.90 at the eaves, about +5.32 at the ridge"""
    return HALL_ROOF + 0.10 + SLOPE * (HXR - HX0 - abs(x - HXR))
def _prism_y(pts, y0, y1):
    """convex polygon pts [(x, z)] extruded along y (double-sided triangles)"""
    T = []; P0 = [np.array([x, y0, z]) for x, z in pts]; P1 = [np.array([x, y1, z]) for x, z in pts]
    for k in range(1, len(pts) - 1): T += _q(P0[0], P0[k], P0[k + 1], P0[k + 1])[0::2] + _q(P1[0], P1[k], P1[k + 1], P1[k + 1])[0::2]
    for k in range(len(pts)): n = (k + 1) % len(pts); T += _q(P0[k], P0[n], P1[n], P1[k])
    return T
JAL = dict(name='jalousie_blade', color=[0.62, 0.74, 0.80], alpha=0.75)
def jalousie(key, c, a, b, z0, z1, pitch=0.10, mull=0.9):
    """band of glass louvre blades (jalousie) in the wall plane y = c, x from a to b, shown open (blades tilted about 50 deg)"""
    G, F = [], []
    # 100 mm blades opened to about 20 deg off horizontal: 65 mm clear gap between blades, readable as open from the street
    for z in np.arange(z0 + 0.06, z1 - 0.07, pitch):
        G += _q((a, c - 0.05, z), (b, c - 0.05, z), (b, c + 0.05, z + 0.035), (a, c + 0.05, z + 0.035))
    n = max(1, round((b - a) / mull))
    for k in range(n + 1):
        u = a + (b - a) * k / n; F += _box(u - 0.025, u + 0.025, c - 0.05, c + 0.05, z0, z1)
    F += _box(a, b, c - 0.05, c + 0.05, z0, z0 + 0.04) + _box(a, b, c - 0.05, c + 0.05, z1 - 0.04, z1)
    add(key + '_blades', JAL, G); add(key + '_frame', ALU, F)
def vent_hall():
    """F: the hall breathes. Air in low at the front (east, under the 2F bar) and at the back (west, under the link roof to the
    factory), out high through the clerestory louvres of the raised roof (+4.2..+6.9) and the back louvre band; HVLS fan for still days."""
    # front (y 5.86): side panels and the main door as before; over the hall x 10.0-17.3 glass jalousie bands, low +0.65..+1.85
    # (people height, cross ventilation) and high +2.45..+3.15, fixed glass between. About 12 m2 free area.
    jalousie('hall_front_s_jal_low', 5.86, 8.00, 10.00, F1 + 0.06, F1 + 1.26)
    glass('hall_front_s_mid', 'y', 5.86, 8.00, 10.00, F1 + 1.26, F1 + 1.86)
    jalousie('hall_front_s_jal_high', 5.86, 8.00, 10.00, F1 + 1.86, 3.19)
    glass('hall_front_n', 'y', 5.86, 17.30, 19.25, F1, 3.19, gaps=[(17.6, 19.2)])
    jalousie('hall_front_jal_low', 5.86, 10.00, 17.30, F1 + 0.06, F1 + 1.26)
    glass('hall_front_mid', 'y', 5.86, 10.00, 17.30, F1 + 1.26, F1 + 1.86)
    jalousie('hall_front_jal_high', 5.86, 10.00, 17.30, F1 + 1.86, 3.19)
    # back (y 23.55): bi-fold glass doors over the full 7.3 m, shown folded open (5 leaves stacked at each jamb, 0.73 m each),
    # retractable insect screen in the head box; jalousie transom above the leaves
    c, a, b, h = 23.55, 10.00, 17.30, 2.55
    add('hall_back_bifold_frame', ALU, _box(a, a + 0.06, c - 0.06, c + 0.06, F1, 3.19) + _box(b - 0.06, b, c - 0.06, c + 0.06, F1, 3.19)
        + _box(a, b, c - 0.06, c + 0.06, F1 + h, F1 + h + 0.06) + _box(a, b, c - 0.02, c + 0.02, F1 - 0.01, F1 + 0.005))
    add('hall_back_screen_box', ALU, _box(a + 0.06, b - 0.06, c + 0.06, c + 0.16, F1 + h - 0.10, F1 + h + 0.06))
    for side, x0, dx in (('s', a + 0.09, 1), ('n', b - 0.09, -1)):
        for k in range(5):
            x = x0 + dx * k * 0.06; yb, yf = c - 0.73, c - 0.02
            add(f'hall_back_leaf_{side}{k + 1}', GLASS, _box(min(x, x + dx * 0.03), max(x, x + dx * 0.03), yb, yf, F1 + 0.02, F1 + h - 0.02))
            add(f'hall_back_leafframe_{side}{k + 1}', ALU, _box(min(x, x + dx * 0.035), max(x, x + dx * 0.035), yb, yb + 0.05, F1 + 0.02, F1 + h - 0.02)
                + _box(min(x, x + dx * 0.035), max(x, x + dx * 0.035), yb, yf, F1 + 0.02, F1 + 0.07) + _box(min(x, x + dx * 0.035), max(x, x + dx * 0.035), yb, yf, F1 + h - 0.07, F1 + h - 0.02))
    jalousie('hall_back_jal', c, a, b, F1 + h + 0.06, 3.19)
    # HVLS ceiling fan, 3.6 m, under the y 14.82 rafter of the raised roof, blades at +5.6 (about 5 m over the floor)
    xc, yc, zf = 13.63, 14.82, 5.60; FANC = dict(name='hvls_fan', color=[0.72, 0.74, 0.76], alpha=1.0)
    T = _box(xc - 0.03, xc + 0.03, yc - 0.03, yc + 0.03, zf + 0.10, 6.95) + _box(xc - 0.22, xc + 0.22, yc - 0.22, yc + 0.22, zf - 0.05, zf + 0.12)
    for k in range(6):
        a0 = 2 * math.pi * k / 6; ux, uy = math.cos(a0), math.sin(a0); vx, vy = -uy, ux
        P = lambda r, w, dz: (xc + ux * r + vx * w, yc + uy * r + vy * w, zf + dz)
        T += _q(P(0.2, -0.10, 0.01), P(1.8, -0.09, 0.0), P(1.8, 0.09, 0.03), P(0.2, 0.10, 0.04))
    add('hvls_fan', FANC, T)

def low_hall():
    y0, y1, t = 10.50, 23.65, 0.10
    def slope_box(xa, xb, ya, yb, d0, d1):                           # box that follows one roof slope (x from xa to xb), z = roof_top + d
        P = lambda x, y, d: np.array([x, y, roof_top(x) + d])
        a, b, c, e = P(xa, ya, d0), P(xb, ya, d0), P(xb, yb, d0), P(xa, yb, d0); A, B, C, E = P(xa, ya, d1), P(xb, ya, d1), P(xb, yb, d1), P(xa, yb, d1)
        return _q(a, b, c, e) + _q(A, B, C, E) + _q(a, b, B, A) + _q(e, c, C, E) + _q(a, e, E, A) + _q(b, c, C, B)
    for xa, xb in ((HX0 - 0.05, HXR), (HXR, HX1 + 0.05)):                # two roof slopes: metal sheet roof (Surf), PU foam sandwich 100 mm
        sd = 's' if xa < HXR else 'n'
        add('lowhall_roof_' + sd, METAL, slope_box(xa, xb, y0, y1, -t, 0.0))
        # trapezoidal ribs of the metal sheet, 250 mm pitch, 30 mm high, running down the slope
        add('lowhall_roof_ribs_' + sd, METAL, sum((slope_box(xa, xb, y - 0.02, y + 0.02, 0.0, 0.03) for y in np.arange(y0 + 0.125, y1, 0.25)), []))
    add('lowhall_gable_trim', METAL, slope_box(HX0 - 0.05, HXR, y1 - 0.05, y1 + 0.03, -0.18, 0.05) + slope_box(HXR, HX1 + 0.05, y1 - 0.05, y1 + 0.03, -0.18, 0.05))
    rc = lambda x, d: (x, roof_top(x) + d)                            # ridge capping 300 mm each side, over the sheet ribs
    add('lowhall_ridge', METAL, _prism_y([rc(HXR - 0.30, 0.035), rc(HXR, 0.065), rc(HXR, 0.045), rc(HXR - 0.30, 0.015)], y0 - 0.02, y1 + 0.05)
        + _prism_y([rc(HXR, 0.065), rc(HXR + 0.30, 0.035), rc(HXR + 0.30, 0.015), rc(HXR, 0.045)], y0 - 0.02, y1 + 0.05))
    add('lowhall_fascia', METAL, _box(9.40, 9.50, y0, y1, 4.19, roof_top(9.45)) + _box(17.75, 17.85, y0, y1, 4.19, roof_top(17.8)))
    gable = lambda zb: [(HX0, zb), (HX1, zb), (HX1, roof_top(HX1) - t), (HXR, roof_top(HXR) - t), (HX0, roof_top(HX0) - t)]
    add('lowhall_back_wall', WALL, _prism_y(gable(3.19), 23.55, 23.65))      # full width, closes the corners; insulated wall replaces the louvre band
    add('lowhall_ceiling', 'material_28', _box(9.90, 17.40, 10.55, 23.50, HALL_CEIL, HALL_CEIL + 0.02))
    CL0 = roof_top(HXR) + 0.08                                        # clerestory sill just above the ridge
    add('lowhall_bulkhead', WALL, _prism_y([(HX0, HALL_CEIL), (HX1, HALL_CEIL), (HX1, CL0), (HX0, CL0)], 10.45, 10.55))
    add('lowhall_frontbay_back', WALL, _box(9.96, 17.31, 10.45, 10.55, CL0, 6.93))   # back face of the high front bay above the low roof: solid wall (Surf), gable infill above +6.93 is the DAE's
    # 6 ceiling cassettes 30,000 BTU/h (180,000 BTU/h = 15 TR for about 200 m2 of hall, east glass front) [ASSUMED sizing]
    zs = roof_top(17.35)                                              # outdoor unit stand on the north slope, level top
    for i, (x, y) in enumerate([(x, y) for y in (12.8, 17.2, 21.6) for x in (11.8, 15.5)]):
        add(f'ac_cassette{i + 1}', SAN, _box(x - 0.47, x + 0.47, y - 0.47, y + 0.47, HALL_CEIL - 0.04, HALL_CEIL))
    # outdoor units (Surf: on the ground for service, not in front of the hall glass): in the water / pump service yard behind the
    # north wing, which grows 2.0 m towards the factory (x 17.30-24.80, y 24.60-26.60, same 2.4 m mesh fence). Out of sight from the
    # hall, reached through the yard gate. 30,000 BTU/h side discharge units 0.95 x 0.40 x 0.85 in one row, fans to the factory side.
    AY0, AY1, AX0, AX1 = 24.60, 26.60, 17.30, 24.80
    for i in range(6):
        cx, cy, zb = 17.75 + i * 1.10, 25.00, 0.14 + 0.15 + 0.10
        add(f'ac_cdu{i + 1}', ACU, _box(cx, cx + 0.95, cy, cy + 0.40, zb, zb + 0.85))
        fan = []; xc, yc, zc, r = cx + 0.475, cy + 0.405, zb + 0.43, 0.30
        for k in range(16):
            a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            fan += _q((xc, yc, zc), (xc + r * math.cos(a0), yc, zc + r * math.sin(a0)), (xc + r * math.cos(a1), yc, zc + r * math.sin(a1)), (xc + r * math.cos(a1), yc, zc + r * math.sin(a1)))[0::2]
        add(f'ac_cdu{i + 1}_fan', FAN, fan)
        add(f'ac_cdu{i + 1}_feet', STEEL, _box(cx + 0.05, cx + 0.90, cy - 0.05, cy + 0.45, 0.29, zb))
    add('ac_yard_slab', CONC, _box(AX0, AX1, AY0, AY1, 0.0, 0.14) + _box(17.60, 24.50, 24.80, 25.60, 0.14, 0.29))   # yard slab + 150 mm unit plinth
    fz0, fz1, pp, rr = 0.14, 2.54, 0.025, 0.020
    fr, me = [], []
    for x, y in ((AX0, AY1), (19.80, AY1), (22.30, AY1), (AX1, AY1), (AX0, 25.60), (AX1, 25.60)): fr += _box(x - pp, x + pp, y - pp, y + pp, 0.0, fz1)
    for ax, c, a, b in (('y', AY1, AX0, AX1), ('x', AX0, AY0, AY1), ('x', AX1, AY0, AY1)):
        for zr in (fz0 + 0.05, (fz0 + fz1) / 2, fz1 - 0.03):
            fr += _box(a, b, c - rr, c + rr, zr - rr, zr + rr) if ax == 'y' else _box(c - rr, c + rr, a, b, zr - rr, zr + rr)
        me += _q((a, c, fz0 + 0.05), (b, c, fz0 + 0.05), (b, c, fz1 - 0.03), (a, c, fz1 - 0.03)) if ax == 'y' else _q((c, a, fz0 + 0.05), (c, b, fz0 + 0.05), (c, b, fz1 - 0.03), (c, a, fz1 - 0.03))
    add('ac_yard_fence', STEEL, fr); add('ac_yard_mesh', MESH, me)
    # refrigerant pipes: header behind the units (+0.45), along the yard to the hall's north back corner, riser x 17.45 into the ceiling plenum
    add('ac_pipe_duct', ALU, _box(17.45, 24.30, 24.70, 24.85, 0.45, 0.60) + _box(17.40, 17.55, 23.66, 24.85, 0.45, 0.60)
        + _box(17.40, 17.55, 23.66, 23.80, 0.45, 3.45))

FRONT_Y, BACK_Y = 10.48, 23.60                                    # front bay frame line / back of the hall
def low_steel(path):
    """steel.json of option E: hall roof steel ('Common roof') behind the front bay drops to the new roof, link roof members go."""
    s = json.load(open(path)); M = []
    def clipy(pc, y0, y1):                                         # keep the part of a piece with y0 <= y <= y1 (straight members)
        a, b = np.array(pc['a'], float), np.array(pc['b'], float)
        if abs(b[1] - a[1]) < 1e-6: return dict(pc) if y0 - 1e-6 <= a[1] <= y1 + 1e-6 else None
        t0, t1 = sorted(((y0 - a[1]) / (b[1] - a[1]), (y1 - a[1]) / (b[1] - a[1])))
        t0, t1 = max(t0, 0.0), min(t1, 1.0)
        if t1 - t0 < 1e-3: return None
        A, B = a + (b - a) * t0, a + (b - a) * t1
        return dict(pc, a=[round(float(v), 3) for v in A], b=[round(float(v), 3) for v in B], cut=round(float(np.linalg.norm(B - A)), 3))
    for m in s['members']:
        if m['g'] != 'Common roof': M.append(m); continue
        if m['mark'] in ('EC',): continue                                   # link roof columns at y 33
        if m['mark'] in ('C2', 'C3', 'G1', 'B4', 'SB'): M.append(m); continue   # 1F frame and ring beams stay
        if 'pc' not in m:                                                    # mesh member (high rafters): keep only over the front bay or below the ring
            v = np.array(m['mesh']).reshape(-1, 3)
            if v[:, 2].max() <= 4.42 or v[:, 1].max() <= FRONT_Y + 0.12: M.append(m)
            continue
        pcs = []
        for pc in m['pc']:
            hi = max(pc['a'][2], pc['b'][2]) > 4.42
            if not hi: pcs.append(pc); continue
            q = clipy(pc, -99, FRONT_Y + 0.02)                               # high parts survive only over the front bay
            if q: pcs.append(q)
        if pcs:
            L = round(sum(p['cut'] for p in pcs), 3)
            M.append(dict(m, pc=pcs, L=L, kg=round(m['kg'] * L / max(sum(p['cut'] for p in m['pc']), 1e-6), 1)))
    nid = max(m['id'] for m in s['members']) + 1
    def mem(mark, role, a, b, prof, w):
        nonlocal nid
        L = float(np.linalg.norm(np.subtract(b, a)))
        M.append(dict(id=nid, kg=round(L * s['profiles'][prof]['kgm'], 1), pos=f'{mark}E-{nid}', mark=mark, g='Hall low roof (option E)', role=role, prof=prof, L=round(float(np.linalg.norm(np.subtract(b, a))), 3),
                      src='OPTION E [ASSUMED, not analysed]', pc=[dict(a=[round(v, 3) for v in a], b=[round(v, 3) for v in b], w=w, part=f'e{nid}', asm='OPT-E', cut=round(float(np.linalg.norm(np.subtract(b, a))), 3))]))
        nid += 1
    zr = lambda x: roof_top(x) - 0.30                                    # rafter centre: sheet 100 + purlin 100 + half H-200
    for y in (FRONT_Y, 14.82, 19.18, 23.52):
        for x in (9.94, 17.36):
            if y != FRONT_Y: mem('CP', 'post', [x, y, 4.19], [x, y, round(zr(x) - 0.10, 3)], 'RHS-200x100x6', [1, 0, 0])
        mem('RF', 'rafter', [9.94, y, zr(9.94)], [HXR, y, zr(HXR)], 'H-200x100x5.5x8', [-SLOPE, 0, 1])
        mem('RF', 'rafter', [HXR, y, zr(HXR)], [17.36, y, zr(17.36)], 'H-200x100x5.5x8', [SLOPE, 0, 1])
    for x in (9.84, 10.86, 11.97, 13.08, 14.22, 15.33, 16.44, 17.40):
        mem('PU', 'purlin', [x, FRONT_Y, roof_top(x) - 0.15], [x, BACK_Y, roof_top(x) - 0.15], 'C-100x50x20x3.2', [0, 0, 1])
    s['total_kg'] = round(s['total_kg'] - sum(m.get('kg', 0) for m in s['members']) + sum(m.get('kg', 0) for m in M))   # plates kept as before
    s['members'] = M
    # plates of removed members (knee, apex, purlin cleats of the old lantern) would float: keep a plate only near a kept member
    seg = np.array([(p['a'], p['b']) for m in M for p in m.get('pc', [])], float)
    box = [(np.array(m['mesh']).reshape(-1, 3).min(0), np.array(m['mesh']).reshape(-1, 3).max(0)) for m in M if 'mesh' in m]
    def near(c):
        A, d = seg[:, 0], seg[:, 1] - seg[:, 0]; t = np.clip(((c - A) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1)
        if np.linalg.norm(A + d * t[:, None] - c, axis=1).min() < 0.35: return True
        return any(np.linalg.norm(np.maximum(0, np.maximum(lo - c, c - hi))) < 0.35 for lo, hi in box)
    s['plates'] = [p for p in s['plates'] if near(np.array(p['c'], float))]
    json.dump(s, open(path, 'w'), separators=(',', ':')); return len(M)

def low_pv(path):
    """pv.json of option E: panels over the front bay stay; the rest move onto the low roof (south half as before, plus the north
    half in front of the AC units) so the count stays 33."""
    p = json.load(open(path)); out = []; deg = round(math.degrees(math.atan(SLOPE)), 1)
    zl = lambda x: round(roof_top(x) + 0.10, 3)                              # rails 100 mm over the sheet
    for q in p['panels']:
        if q['y0'] < FRONT_Y: out.append(q)                                   # front bay, unchanged
        elif q['y1'] <= 22.4: out.append(dict(q, c=[q['c'][0], q['c'][1], zl(q['c'][0])], tilt=deg, loss=0.0, loss_max=0.0))
    k = 0
    for y0 in (10.896, 13.194, 15.492, 17.79):
        for x0 in (14.10, 15.25, 16.40):
            if len(out) >= p['n']: break
            k += 1; y1, x1 = round(y0 + 2.278, 3), round(x0 + 1.13, 3)
            xc = round((x0 + x1) / 2, 3)                                    # north slope: faces north, tilt negative
            out.append(dict(id=f'PVE-{k:02d}', x0=x0, x1=x1, y0=y0, y1=y1, c=[xc, round((y0 + y1) / 2, 3), zl(xc)], tilt=-deg, loss=0.0, loss_max=0.0))
    p['panels'] = out; p['n'] = len(out); p['area_m2'] = round(len(out) * p['panel']['L'] * p['panel']['W'], 1); p['kWp'] = round(len(out) * p['panel']['Wp'] / 1000, 2)
    json.dump(p, open(path, 'w')); return p['n'], p['kWp']


def extra():
    del OUT[:]
    # ---------------- 1F south wing
    # 8 Dec 2026 (Surf): manager rooms extend 0.65 m to the front under the bar, new facade on the old canopy beam line y 2.85
    # (wall + glass like the old windows, floor raised from the terrace +0.14 to +0.59); one object so no piece reads as a door
    Y0, Y1, ZT = 2.87, 2.97, 3.14
    T = _box(0.0, 8.0, Y0, Y1, F1, 1.39) + _box(0.0, 8.0, Y0, Y1, 2.99, ZT)
    for a, b in ((0.0, 0.8), (3.4, 4.6), (7.2, 8.0)): T += _box(a, b, Y0, Y1, 1.39, 2.99)
    for a, b in ((0.0, 0.1), (3.95, 4.05), (7.9, 8.0)): T += _box(a, b, Y1, 3.90, F1, 3.19)
    add('mgr_front', WALL, T)
    glass('mgr_front_w1', 'y', 2.92, 0.8, 3.4, 1.39, 2.99); glass('mgr_front_w2', 'y', 2.92, 4.6, 7.2, 1.39, 2.99)
    add('mgr_ext_floor', 'material_28', _box(0.0, 8.0, Y0, 3.608, 0.14, F1 + 0.004))
    wall('s_mgr_eng', 'y', 6.15, 0.20, 7.85, F1, H1, doors=[(2.6, 3.5), (6.5, 7.4)])
    # 8 Dec 2026 (Surf): meeting room x 0..4.50 y 15.10..23.60, store x 4.50..7.90 y 19.35..23.60, corridor y 18.25..19.35
    wall('s_meet1_n', 'y', 15.85, 0.20, 4.55, F1, H1, doors=[(0.30, 1.20)])           # door from engineering at the building-wall corner (8 Dec 2026, Surf)
    wall('s_meet1_e', 'x', 4.50, 15.90, 23.50, F1, H1, doors=[(18.35, 19.25)])        # stub y 15.10..15.85 removed
    wall('s_corr_n', 'y', 18.25, 4.55, 7.85, F1, H1)
    wall('s_store_n', 'y', 19.35, 4.55, 7.85, F1, H1, doors=[(5.8, 6.7)])
    wall('s_store_e', 'x', 7.90, 15.10, 18.25, F1, H1)
    # ---------------- kitchen (old pantry): east wall with a door from the hall, back wall closed except the window
    wall('kit_e', 'x', 10.00, 19.35, 23.50, F1, 3.19, doors=[(20.4, 21.3)])
    add('kit_back', WALL, _box(8.0, 8.8, 23.50, 23.60, F1, H1) + _box(8.8, 9.7, 23.50, 23.60, F1, 1.49) + _box(8.8, 9.7, 23.50, 23.60, 2.20, H1)
        + _box(9.7, 9.95, 23.50, 23.60, F1, H1))
    if not OPTD:
        # ---------------- 1F north wing
        # 11 Dec 2026 (Surf: restrooms read as 'at the front'): hall wall solid along the restrooms; one entry mid-wing at y 10.9..11.8 (2.9 m clear of the cash window)
        # into a toilet lobby x 19.40..20.90 inside the wing, so no restroom door is seen from the main door (feng shui F6)
        wall('n_hall_a', 'x', 19.35, 6.20, 14.70, F1, H1, doors=[(6.7, 7.6), (10.9, 11.8)])
        wall('n_wc_lob', 'x', 20.90, 8.45, 14.10, F1, H1, doors=[(9.0, 9.9), (13.1, 14.0)])
        add('n_counter_sill', WALL, _box(19.30, 19.40, 14.70, 16.80, F1, 1.39) + _box(19.30, 19.40, 14.70, 16.80, 2.79, H1))
        glass('n_counter', 'x', 19.35, 14.70, 16.80, 1.39, 2.79)
        wall('n_hall_b', 'x', 19.35, 16.80, 22.40, F1, H1, doors=[(18.0, 18.9)])
        wall('n_ee_wc', 'y', 8.40, 19.40, 27.10, F1, H1)
        wall('n_wc_wc', 'y', 11.25, 20.95, 27.10, F1, H1)
        wall('n_wc_acc', 'y', 14.15, 19.40, 27.10, F1, H1)
        wall('n_accdoc_w', 'x', 22.80, 14.20, 16.40, F1, H1)
        wall('n_accdoc_s', 'y', 16.40, 22.80, 27.10, F1, H1, doors=[(24.6, 25.5)])
        wall('n_jan_n', 'y', 19.35, 17.25, 19.30, F1, H1)
        wall('n_jan_w', 'x', 17.30, 19.40, 22.40, F1, 3.19, doors=[(21.45, 22.35)])   # 11 Dec 2026: off the kitchen door line
        add('n_end_infill', WALL, _box(27.10, 27.30, 6.20, 6.80, F1, 3.19) + _box(27.10, 27.30, 14.20, 14.90, F1, 3.19) + _box(27.20, 27.30, 15.10, 16.75, F1, 3.19))   # old exterior end doors closed (server, accounting files)
        # restrooms (8 Dec 2026, Surf: count + urinals). Architect's plan had 12 cubicles in 2 sets; C keeps 10 WC + 4 urinals:
        # men 4 WC cubicles on the south wall + 4 urinals with screens on the north wall, women 6 WC cubicles; basin counter by the door.
        # cubicles 0.90 x 1.50, partitions h 1.80 (all panels of one room in one object so none reads as a door)
        def cubicles(nm, y0, xs):
            P = []
            for x in xs + [xs[-1] + 0.9]: P += _box(x - 0.02, x + 0.02, y0 + 0.05, y0 + 1.50, F1 + 0.15, F1 + 1.95)
            for x in xs:
                P += _box(x, x + 0.15, y0 + 1.48, y0 + 1.52, F1 + 0.15, F1 + 1.95)                       # front panel, 0.60 door gap
                add(f'{nm}_wc{xs.index(x) + 1}', SAN, _box(x + 0.25, x + 0.65, y0 + 0.08, y0 + 0.75, F1, F1 + 0.42))
                add(f'{nm}_tank{xs.index(x) + 1}', SAN, _box(x + 0.22, x + 0.68, y0 + 0.06, y0 + 0.25, F1 + 0.42, F1 + 0.80))
            add(f'{nm}_cubicles', WALL, P)
        cubicles('wcM', 8.45, [23.60, 24.50, 25.40, 26.30])
        cubicles('wcF', 11.30, [21.80, 22.70, 23.60, 24.50, 25.40, 26.30])
        S = []
        for k, x in enumerate([23.95, 24.75, 25.55, 26.35]):                                               # urinals on the north wall of wcM
            add(f'wcM_urinal{k + 1}', SAN, _box(x - 0.18, x + 0.18, 11.20 - 0.35, 11.20, F1 + 0.45, F1 + 1.10))
            S += _box(x + 0.38, x + 0.42, 11.20 - 0.55, 11.20, F1 + 0.40, F1 + 1.60)
        S += _box(23.53, 23.57, 11.20 - 0.55, 11.20, F1 + 0.40, F1 + 1.60)
        add('wcM_urinal_screens', WALL, S)
        add('wcM_basin', SAN, _box(21.2, 23.2, 11.20 - 0.55, 11.20, F1 + 0.80, F1 + 0.88))
        add('wcF_basin', SAN, _box(22.6, 24.1, 14.05 - 0.55, 14.05, F1 + 0.80, F1 + 0.88))
    else: north_a()
    add('wc2f_wc', SAN, _box(19.55, 20.15, 7.40, 7.80, F2, F2 + 0.42))
    add('wc2f_basin', SAN, _box(17.60, 18.40, 7.45, 7.95, F2 + 0.80, F2 + 0.88))
    # ---------------- hall front: glass wall + double main door; back: glass + steel louvre band + single door to the factory
    if VENT: vent_hall()
    else:
        glass('hall_front', 'y', 5.86, 8.00, 19.25, F1, 3.19, gaps=[(17.6, 19.2)])
        glass('hall_back', 'y', 23.55, 10.00, 17.30, F1, 3.19, gaps=[(10.2, 11.4)])
    L = []
    for z in np.arange(3.30, 7.0, 0.25): L += _box(10.0, 17.3, 23.50, 23.65, z, z + 0.04)
    L += _box(10.0, 10.08, 23.50, 23.65, 3.19, 7.0) + _box(17.22, 17.30, 23.50, 23.65, 3.19, 7.0)
    if LOW: low_hall()
    else: add('hall_back_louvre', STEEL, L)
    # ---------------- pond in front (shallow, 0.30 deep water over the yard)
    px0, px1, py0, py1 = 10.6, 16.2, -3.4, -0.8; k = 0.20
    add('pond_kerb', CONC, _box(px0, px1, py0, py0 + k, 0.0, 0.45) + _box(px0, px1, py1 - k, py1, 0.0, 0.45)
        + _box(px0, px0 + k, py0, py1, 0.0, 0.45) + _box(px1 - k, px1, py0, py1, 0.0, 0.45))
    add('pond_water', WATER, _q((px0 + k, py0 + k, 0.30), (px1 - k, py0 + k, 0.30), (px1 - k, py1 - k, 0.30), (px0 + k, py1 - k, 0.30)))
    # ---------------- Indian Ashoka line (Polyalthia longifolia, 8 Dec 2026, Surf: already planted along the front fence)
    # modelled only in front of the lawns, not in front of the office yard: left x -38.0..-18.8, right x 23.85..71.0.
    # 2.0 m spacing, about 6.5 m tall, narrow column [ASSUMED]. Crown faces steeper than 45 deg (not read as roof).
    import arch_changes as ac
    ASH = dict(name='ashoka_leaf', color=[0.07, 0.24, 0.06], alpha=1.0)
    def ashoka(tag, xs, ty=-7.9):
        TR, CR = [], []
        n = 8; R, ZB, ZM, ZT = 0.70, 0.7, 2.2, 6.5
        for tx in xs:
            TR += ac._cyl(tx, ty, 0.09, 0.0, 1.2, 8)
            for j in range(n):
                a0, a1 = 2 * np.pi * j / n, 2 * np.pi * (j + 1) / n
                p0 = (tx + R * np.cos(a0), ty + R * np.sin(a0), ZM); p1 = (tx + R * np.cos(a1), ty + R * np.sin(a1), ZM)
                CR += [np.array([p0, p1, (tx, ty, ZT)]), np.array([p1, p0, (tx, ty, ZT)]), np.array([p0, p1, (tx, ty, ZB)]), np.array([p1, p0, (tx, ty, ZB)])]
        add(f'ashoka_{tag}_trunks', BARK, TR); add(f'ashoka_{tag}_crowns', ASH, CR)
    ashoka('left', np.arange(-38.0, -18.7, 2.0))
    ashoka('right', np.arange(23.85, 71.1, 2.0))
    # ---------------- stairs
    main_stair(); spiral()
    # ---------------- 2F: CEO rooms and meeting room walls on the 12-bay truss posts, corridor wall with doors
    for i, x in enumerate((P12[2], P12[4], P12[7])): wall(f'f2_x{i + 1}', 'x', x, 0.92, 4.60, F2, H2)        # 3.383 / 8.517 / 16.217
    wall('f2_corr', 'y', 4.60, -1.60, P12[8], F2, H2, doors=[(2.2, 3.1), (7.3, 8.2), (8.80, 9.70), (16.4, 17.3)])   # meeting door on the side (11 Dec 2026)   # CEO 30 door at its south end, clear of the stair (x 10.05..16.15) and of the desk
    wall('f2_meet_end', 'x', P12[8], 4.65, 6.20, F2, H2)   # 11 Dec 2026: no door at the corridor end
    # front facade infill where the old partitions / spiral landing stood (x 9.7-11.8, 17.3-17.6, 23.1-23.4)
    for i, (a, b) in enumerate(((9.70, 11.80), (17.30, 17.60), (23.10, 23.40))):
        add(f'f2_front_infill{i + 1}', WALL, _box(a, b, 0.80, 0.90, F2, F2 + 0.10) + _box(a, b, 0.80, 0.90, 6.69, 6.79))
        glass(f'f2_front_glass{i + 1}', 'y', 0.85, a, b, F2 + 0.10, 6.69, mull=2.5)
    # back wall: old core door holes closed (x 19.6-20.5, 22.2-23.1); restroom door reuses the hole at 17.6-18.5
    add('f2_back_infill', STEEL, _box(19.6, 20.5, 6.10, 6.20, F2, 5.89) + _box(22.2, 23.1, 6.10, 6.20, F2, 5.89))
    add('wc2f_door', DOOR, _box(17.61, 18.49, 6.13, 6.17, F2 + 0.01, F2 + 2.18))
    # 11 Dec 2026: dry vestibule over the main door span, WC cell x 19.30..20.225 beside it (not above the door, edge 19.20)
    wall('wc2f_cell', 'x', 19.30, 6.25, 8.00, F2, H2, doors=[(6.35, 7.05)])
    # 2F annex cut at x 20.275: new end wall; the annex floor stays as the roof of the 1F electrical room
    add('annex_end_wall', WALL, _box(20.225, 20.325, 6.20, 8.10, F2, 7.19))
    add('annex_w_low', WALL, _box(17.35, 17.45, 6.20, 8.05, F2, 4.19))
    for i, (a, b) in enumerate(((17.45, 18.85), (18.85, 20.225))):          # the cut annex slab reads as roof; own floor finish in 2 tiles
        flat(f'wc2f_floor{i + 1}', CONC, a, b, 6.20, 8.00, F2 + 0.05, 0.10)    # 50 mm tile bed over the slab (< 4 m2 each: not roof)
    return list(OUT)

# ------------------------------------------------------------------ steel (geometry only) and the rest of model_c/
def steel(src, dst):
    s = json.load(open(src)); M = []
    drop_marks = {'PM', 'PS', 'DG', 'FJ', 'RJ', 'HG', 'AB', 'AD', 'AP', 'AE', 'IC', 'PB', 'DB', 'PV', 'RB'}
    for m in s['members']:
        if m['g'] in ('Spiral stair', 'Main stair'): continue
        if m['g'] == 'Bar 2F truss' and m['mark'] in drop_marks: continue
        if m['g'] == 'Bar 2F truss' and m['mark'] == 'EV' and 'pc' in m and m['pc'][0]['a'][0] < 0: continue
        if m['g'] == 'Carports' and 'pc' in m:                   # trim carport members inside the spiral well [ASSUMED detail]
            pcs = []
            for pc in m['pc']:
                q = [pc]
                for bx_ in ((-6.7, 0.2, -0.2, 7.25, -0.1, 3.4), (26.5, 34.5, -0.2, 5.90, -0.1, 3.4)):
                    q = [r for p_ in q for r in _clip_seg(p_, bx_)]
                pcs += q
            if not pcs: continue
            m = dict(m, pc=pcs)
        M.append(m)
    nid = max(m['id'] for m in s['members']) + 1
    def mem(mark, role, a, b, prof, w, g='Bar 2F truss (option C)'):
        nonlocal nid
        M.append(dict(id=nid, pos=f'{mark}C-{nid}', mark=mark, g=g, role=role, prof=prof, L=round(float(np.linalg.norm(np.subtract(b, a))), 3),
                      src='OPTION C [ASSUMED, not analysed]', pc=[dict(a=[round(v, 3) for v in a], b=[round(v, 3) for v in b], w=w, part=f'c{nid}', asm='OPT-C', cut=0)]))
        nid += 1
    ZB, ZT, YF, YB = 3.59, 6.896, 0.15, 6.05; ZBn, ZTn = 3.443, 7.04
    OPEN = (9.9, 17.4)                                            # back plane open to the hall (no back posts, as before)
    for k, x in enumerate(P12):
        prof = 'H-175x175x7.5x11'
        mem('PM' if k % 2 == 0 else 'PS', 'post', [x, YF, ZB], [x, YF, ZT], prof, [1, 0, 0])
        if not (OPEN[0] < x < OPEN[1]): mem('PM' if k % 2 == 0 else 'PS', 'post', [x, YB, ZB], [x, YB, ZT], 'H-200x200x8x12', [1, 0, 0])
    for k in range(0, 12, 2):                                     # Lambda diagonals in every double bay: main bottom -> mid top -> main bottom
        x0, xm, x1 = P12[k], P12[k + 1], P12[k + 2]
        mem('DG', 'diagonal', [x0, YF, ZBn], [xm, YF, ZTn], 'H-175x175x7.5x11', [0, 1, 0]); mem('DG', 'diagonal', [xm, YF, ZTn], [x1, YF, ZBn], 'H-175x175x7.5x11', [0, 1, 0])
        if x1 <= OPEN[0] or x0 >= 18.7:                           # back plane: not over the hall, not across the 2F restroom door
            if x0 >= 18.7 and x0 < 19: continue                   # bay 18.783-23.917 holds the restroom door edge: posts only (Vierendeel) [ASSUMED]
            mem('DG', 'diagonal', [x0, YB, ZBn], [xm, YB, ZTn], 'H-175x175x7.5x11', [0, 1, 0]); mem('DG', 'diagonal', [xm, YB, ZTn], [x1, YB, ZBn], 'H-175x175x7.5x11', [0, 1, 0])
    JX = sorted(set(P12[1:-1] + [round((a + b) / 2, 3) for a, b in zip(P12[:-1], P12[1:])]))
    sl = np.tan(np.radians(5.0))
    for x in JX:
        mem('FJ', 'joist', [x, 0.26, 3.468], [x, 5.94, 3.468], 'H-244x175x7x11', [0, 0, 1])
        mem('RJ', 'joist', [x, 0.26, 6.96], [x, 5.99, 6.96 - sl * 5.73], 'H-100x100x6x8', [0, 0.0871, 0.9962])
    for x0, x1 in ((P12[0], P12[2]), (P12[8], P12[10]), (P12[10], P12[12])):
        mem('RB', 'brace', [x0, YF, ZTn], [x1, YB, 6.5], 'L-50x50x4', [0, 0, 1]); mem('RB', 'brace', [x0, YB, 6.5], [x1, YF, ZTn], 'L-50x50x4', [0, 0, 1])
    # south end frame: X brace kept out of the spiral door (y 4.75-5.65): X in y 0.15..4.50, door post at 4.65
    mem('EV', 'brace', [-1.75, YF, ZBn], [-1.75, 4.5, ZTn], 'L-40x40x4', [1, 0, 0]); mem('EV', 'brace', [-1.75, 4.5, ZBn], [-1.75, YF, ZTn], 'L-40x40x4', [1, 0, 0])
    mem('DP', 'door post', [-1.75, 4.65, ZB], [-1.75, 4.65, ZT], 'H-125x125x6.5x9', [0, 1, 0])
    # 2F annex x 17.35..20.275: brackets from the back chords at both ends and at post 18.783, tip posts, edge beams
    for x in (17.45, P12[8], 20.175):
        for z in (3.39, 6.99): mem('AB', 'bracket', [x, YB, z], [x, 8.05, z], 'H-150x75x5x7', [0, 0, 1])
        if x != P12[8]: mem('AD', 'brace', [x, YB, 6.99], [x, 8.05, 3.39], 'RHS-100x100x4.5', [1, 0, 0])
        mem('AP', 'post', [x, 8.05, 3.39], [x, 8.05, 6.99], 'RHS-100x100x3.2', [1, 0, 0])
    for z in (3.39, 6.99): mem('AE', 'edge beam', [17.45, 8.05, z], [20.175, 8.05, z], 'H-150x75x5x7', [0, 0, 1])
    # main stair: stringers, landing frame and posts; 2F landing beams and post
    G = 'Main stair (option C)'
    zl = lambda x: F1 + (SX1 - x) / GO * RISE; zu = lambda x: ZL + (x - XL) / GO * RISE
    for y in (SYM + 0.05, SY1 - 0.05): mem('MS', 'stringer', [SX1, y, F1 - 0.15], [XL, y, ZL - 0.15], 'C-150x50x20x3.2', [0, 0, 1], G)
    for y in (SY0 + 0.05, SYM - 0.05): mem('MS', 'stringer', [XL, y, ZL - 0.15], [SX1, y, F2 - 0.15], 'C-150x50x20x3.2', [0, 0, 1], G)
    for y in (SY0 + 0.05, SY1 - 0.05): mem('ML', 'landing beam', [SX0, y, ZL - 0.12], [XL, y, ZL - 0.12], 'H-150x75x5x7', [0, 0, 1], G)
    for y in (SY0 + 0.08, SY1 - 0.08): mem('MP', 'post', [SX0 + 0.08, y, F1], [SX0 + 0.08, y, ZL - 0.2], 'RHS-100x100x4.5', [1, 0, 0], G)
    mem('ML', 'landing beam', [SX1, SYM, F2 - 0.15], [16.15, SYM, F2 - 0.15], 'H-150x75x5x7', [0, 0, 1], G)
    mem('ML', 'landing beam', [16.15, 6.05, F2 - 0.15], [16.15, SYM, F2 - 0.15], 'H-150x75x5x7', [0, 0, 1], G)
    mem('MP', 'post', [16.1, SYM - 0.05, F1], [16.1, SYM - 0.05, F2 - 0.23], 'RHS-100x100x4.5', [1, 0, 0], G)
    # spiral: landing beams to the bar end frame (the centre column is in the architecture)
    G = 'Spiral stair (option C)'
    for y in (4.60, SC[1] - 0.05): mem('SL', 'landing beam', [SC[0], y, F2 - 0.12], [-1.85, y, F2 - 0.12], 'H-150x75x5x7', [0, 0, 1], G)
    s['total_kg'] = round(s['total_kg'] - sum(m.get('kg', 0) for m in s['members']) + sum(m.get('kg', 0) for m in M))   # plates kept as before
    s['members'] = M
    s['plates'] = [p for p in s['plates'] if not (-2.1 < p['c'][0] < 29.4 and -0.3 < p['c'][1] < 8.3 and p['c'][2] > 3.0)
                   and not (9.8 < p['c'][0] < 11.9 and 6.0 < p['c'][1] < 15.3) and not (8.5 < p['c'][0] < 17 and -3.5 < p['c'][1] < 0.5)]
    def _cut(p):                                                     # carport plates in the bays cut on 8 Dec 2026
        x, y, z = p['c']
        return p['t'].startswith(('BP2', 'KP')) and ((-6.7 < x < 0.2 and -0.2 < y < 7.25) or (26.5 < x < 34.5 and -0.2 < y < 5.9))
    s['plates'] = [p for p in s['plates'] if not _cut(p)]
    s['note'] = 'Option C (feng shui): 12-bay bar truss, new stairs, cut annex. Geometry only, not analysed [ASSUMED].'
    json.dump(s, open(dst, 'w'), separators=(',', ':'))
    return len(M)
def _clip_seg(pc, b):
    a, c = np.array(pc['a']), np.array(pc['b']); d = c - a; lo, hi = np.array(b[0::2]), np.array(b[1::2])
    t0, t1 = 0.0, 1.0
    for i in range(3):
        if abs(d[i]) < 1e-9:
            if a[i] < lo[i] or a[i] > hi[i]: return [pc]
            continue
        u0, u1 = sorted(((lo[i] - a[i]) / d[i], (hi[i] - a[i]) / d[i])); t0, t1 = max(t0, u0), min(t1, u1)
    if t0 >= t1: return [pc]
    out = []
    if t0 > 0.02: out.append(dict(pc, b=[round(float(v), 3) for v in a + d * t0]))
    if t1 < 0.98: out.append(dict(pc, a=[round(float(v), 3) for v in a + d * t1]))
    return out

def furniture(src, dst):
    f = json.load(open(src)); keep = []
    KEEP = [(0, 7.9, 2.85, 6.15, 0, 2), (11.5, 16.0, 15.5, 21.5, 0, 2)]          # engineering workstations of model/ dropped: the benches replace them
    for s in f['sets']:
        P = np.array([p['c'] for p in s['parts']])
        if any((P[:, 0] >= x0).all() and (P[:, 0] <= x1).all() and (P[:, 1] >= y0).all() and (P[:, 1] <= y1).all() and (P[:, 2] < z1).all() for x0, x1, y0, y1, _, z1 in KEEP):
            keep.append(s)
    def bx(m, x0, x1, y0, y1, z0, z1): return dict(m=m, c=[round((x0 + x1) / 2, 3), round((y0 + y1) / 2, 3), round((z0 + z1) / 2, 3)], s=[round(x1 - x0, 3), round(y1 - y0, 3), round(z1 - z0, 3)])
    def chair(x, y, z, f):
        dx, dy = {'N': (1, 0), 'S': (-1, 0), 'E': (0, -1), 'W': (0, 1)}[f]          # facing direction
        P = [bx('fabric', x - .24, x + .24, y - .24, y + .24, z + .42, z + .48), bx('frame', x - .03, x + .03, y - .03, y + .03, z, z + .42)]
        bxx, byy = x - dx * .24, y - dy * .24
        P.append(bx('fabric', bxx - (.03 if dx else .24), bxx + (.03 if dx else .24), byy - (.24 if dx else .03), byy + (.24 if dx else .03), z + .48, z + 1.0))
        return P
    def desk(x0, x1, y0, y1, z, m='desk', h=.75):
        return [bx(m, x0, x1, y0, y1, z + h - .03, z + h), bx('frame', x0 + .03, x0 + .07, y0 + .03, y1 - .03, z, z + h - .03), bx('frame', x1 - .07, x1 - .03, y0 + .03, y1 - .03, z, z + h - .03)]
    new = []
    d = json.load(open(os.path.join(ROOT, 'design', 'fengshui', 'options.json')))['opts']['D' if OPTD else 'C']['desks']
    for k in d:
        z = F1 if k['fl'] == 1 else F2; x0, x1, y0, y1 = k['desk']
        if k['cl']:                                                  # benches: rows of desks back to back, chairs both sides
            P = []; n = max(1, round((y1 - y0) / 1.2)); w = (y1 - y0) / n; xm = (x0 + x1) / 2
            for j in range(n):
                ya, yb = y0 + j * w, y0 + (j + 1) * w
                if k['f'] == 'NS':
                    P += desk(x0, xm - .01, ya + .02, yb - .02, z) + desk(xm + .01, x1, ya + .02, yb - .02, z)
                    P += chair(x0 - .40, (ya + yb) / 2, z, 'N') + chair(x1 + .40, (ya + yb) / 2, z, 'S')
                else:                                                # single row against a wall, chairs on one side
                    P += desk(x0, x1, ya + .02, yb - .02, z)
                    P += chair(x0 - .40, (ya + yb) / 2, z, 'N') if k['f'] == 'N' else chair(x1 + .40, (ya + yb) / 2, z, 'S')
            new.append(dict(name=f"bench {k['room']}", room=k['room'], parts=P))
        elif k['room'].startswith(('CEO', 'ผู้จัดการ')) and k['fl'] == 1: continue      # manager desks kept from model/
        else:
            P = desk(x0, x1, y0, y1, z, 'walnut' if k['fl'] == 2 else 'desk') + chair(k['x'], k['y'], z, k['f'][0])
            new.append(dict(name=f"desk {k['room']}", room=k['room'], parts=P))
    # small meeting room 1F (option C, x 0..4.50 y 15.85..23.60): table along y, 6 chairs a side + 1 at each end; store: steel shelving on 3 walls
    P = desk(1.55, 2.95, 16.9, 22.4, F1, 'oak')
    for y in np.arange(17.35, 22.1, 0.85): P += chair(1.1, y, F1, 'N') + chair(3.4, y, F1, 'S')
    P += chair(2.25, 16.45, F1, 'W') + chair(2.25, 22.85, F1, 'E')
    new.append(dict(name='meeting table 1F (option C)', room='ห้องประชุมย่อย', parts=P))
    P = []
    for x0, x1, y0, y1 in [(4.65, 5.15, 19.9, 23.4), (7.25, 7.75, 19.9, 23.4), (5.15, 7.25, 22.9, 23.4)]:
        for z in (0.05, 0.75, 1.45, 2.15): P.append(bx('frame', x0, x1, y0, y1, F1 + z, F1 + z + 0.03))
        for xx, yy in [(x0, y0), (x1 - .04, y0), (x0, y1 - .04), (x1 - .04, y1 - .04)]: P.append(bx('frame', xx, xx + .04, yy, yy + .04, F1, F1 + 2.2))
    new.append(dict(name='store shelving (option C)', room='ห้องเก็บของ', parts=P))
    # meeting room 2F: table along x in the main part, 14 chairs; CEO 30 small table
    P = desk(21.0, 27.2, 2.8, 4.0, F2, 'oak')
    for x in np.arange(21.5, 27.0, 0.9): P += chair(x, 2.35, F2, 'W') + chair(x, 4.45, F2, 'E')
    new.append(dict(name='meeting table 2F (option C)', room='ห้องประชุม ชั้น 2', parts=P))
    # CEO 30 (8 Dec 2026, Surf): sofa on the west partition facing the desk, low coffee table; no extra chairs
    P = [bx('fabric', 8.62, 9.47, 1.55, 3.65, F2 + .05, F2 + .45),             # seat
         bx('fabric', 8.62, 8.82, 1.55, 3.65, F2 + .45, F2 + .85),             # back on the partition
         bx('fabric', 8.82, 9.47, 1.55, 1.75, F2 + .45, F2 + .65), bx('fabric', 8.82, 9.47, 3.45, 3.65, F2 + .45, F2 + .65),   # arms
         bx('oak', 9.85, 10.65, 2.15, 3.05, F2 + .38, F2 + .42), bx('frame', 9.9, 10.6, 2.2, 3.0, F2, F2 + .38)]
    new.append(dict(name='CEO 30 sofa', room='CEO 30', parts=P))
    # shelving in every CEO room: walnut open shelf 0.40 deep, 2.0 high [ASSUMED sizes]
    def shelf(x0, x1, y0, y1, z):
        S = [bx('walnut', x0, x1, y0, y1, z + zz, z + zz + .03) for zz in (0.0, 0.40, 0.80, 1.20, 1.60, 1.97)]
        if x1 - x0 < y1 - y0: S += [bx('walnut', x0, x1, y0, y0 + .03, z, z + 2.0), bx('walnut', x0, x1, y1 - .03, y1, z, z + 2.0)]
        else: S += [bx('walnut', x0, x0 + .03, y0, y1, z, z + 2.0), bx('walnut', x1 - .03, x1, y0, y1, z, z + 2.0)]
        return S
    for nm, r in (('CEO 20 A', (2.90, 3.30, 1.15, 3.55)), ('CEO 20 B', (8.05, 8.45, 1.15, 3.55)), ('CEO 30', (11.0, 14.2, 4.13, 4.53))):
        new.append(dict(name=f'{nm} shelf', room=nm, parts=shelf(*r, F2)))
    f['sets'] = keep + new; json.dump(f, open(dst, 'w'), separators=(',', ':'))
    return len(keep), len(new)

def old_frames(src_obj, src, dst_obj, dst):
    a = json.load(open(src_obj))['objects']; b = json.load(open(dst_obj))['objects']; o = json.load(open(src))
    nm = {x['id']: x['name'] for x in a}; ids = {x['name']: x['id'] for x in b}
    out = {k: [ids[nm[i]] for i in v if nm[i] in ids] for k, v in o.items()}
    json.dump(out, open(dst, 'w'))

def openings(src, dst):
    """walk-mode door openings for model_c: every door object of model_c (DAE doors left + the new leaves), same rule as walk_openings.py"""
    out = []
    for ob in json.load(open(src))['objects']:
        if ob['type'] != 'door': continue
        bb = ob['bbox']; z = ob['z'][0]
        if bb[3] - bb[0] < bb[4] - bb[1]: ax, c, a, b = 'x', (bb[0] + bb[3]) / 2, bb[1], bb[4]
        else: ax, c, a, b = 'y', (bb[1] + bb[4]) / 2, bb[0], bb[3]
        out.append(dict(ax=ax, c=round(c, 3), a=round(a + 0.03, 3), b=round(b - 0.03, 3), z0=round(z - 0.75, 3), z1=round(z + 2.15, 3), room=ob['name'][-30:], fl='C'))
    json.dump(out, open(dst, 'w'), indent=0); return len(out)

if __name__ == '__main__':
    OPT = (sys.argv[1:] or ['C'])[0].upper(); OPTD = OPT in ('D', 'E', 'F'); LOW = OPT == 'E'; VENT = OPT == 'F'   # python3 option_c.py D|E -> model_d/ | model_e/
    M, C = os.path.join(ROOT, 'model'), os.path.join(ROOT, 'model_' + OPT.lower())
    os.makedirs(C, exist_ok=True)
    env = dict(os.environ, S2K_OPT=OPT)
    subprocess.run([sys.executable, os.path.join(ROOT, 'design', 'tools', 'import_dae.py'), C], check=True, env=env)
    for f in ('geo.glb',):
        p = os.path.join(C, f)
        if os.path.exists(p): os.remove(p)                       # not served for C
    if OPTD: shutil.copy(os.path.join(ROOT, 'model_c', 'steel.json'), os.path.join(C, 'steel.json')); print('steel: copied from model_c (same structure as C)')
    elif os.path.exists(os.path.join(ROOT, 'structure', 'c', 'model', 'members.json')):
        print('steel: model_c/steel.json comes from the C structure BIM (S2K_OPT=C structure/tools/web_export.py), not overwritten')
    else: print('steel members', steel(os.path.join(M, 'steel.json'), os.path.join(C, 'steel.json')))
    print('furniture kept/new', furniture(os.path.join(M, 'furniture.json'), os.path.join(C, 'furniture.json')))
    old_frames(os.path.join(M, 'objects.json'), os.path.join(M, 'old_frames.json'), os.path.join(C, 'objects.json'), os.path.join(C, 'old_frames.json'))
    for f in ('pv.json', 'labels.json', 'fengshui.json'): shutil.copy(os.path.join(M, f), os.path.join(C, f))
    print('openings', openings(os.path.join(C, 'objects.json'), os.path.join(C, 'openings.json')))
    if LOW: print('E steel members', low_steel(os.path.join(C, 'steel.json')), 'PV', low_pv(os.path.join(C, 'pv.json')))
    print(os.path.basename(C), 'built')
