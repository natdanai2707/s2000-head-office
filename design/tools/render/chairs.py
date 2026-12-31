"""Photoreal chair assets for the Cycles interior renders.

    office_chair(): task chair. Polished aluminium 5-star base, twin-wheel casters, gas lift, synchro mechanism,
                    woven-fabric seat cushion on a plastic pan, curved mesh back in a moulded frame, T-arms with PU pads.
    dining_chair(): moulded birch-ply seat and back shells (7-ply edge visible) on a satin steel tube frame with glides.

Local frame of every chair: origin on the floor under the seat centre, +X = the way the sitter faces, Z up.
Run on its own for a studio check:  bpyenv/bin/python chairs.py out_dir [--samples 128]
"""
import math, sys, os
import bpy, bmesh

# ---------------------------------------------------------------- materials
def _mat(name):
    m = bpy.data.materials.get(name)
    if m: return m, None, None
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    return m, nt, b

def _rgb(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c) + (1.0,)

def m_plain(name, col, rough, metal=0.0, coat=0.0, sheen=0.0, bump=0.0, bscale=400.0):
    m, nt, b = _mat(name)
    if not nt: return m
    b.inputs['Base Color'].default_value = _rgb(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    b.inputs['Sheen Weight'].default_value = sheen
    if bump:
        tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bscale
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.0005
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def m_fabric(name, col):
    """woven upholstery: basket weave bump at 1.2 mm, a little sheen"""
    m, nt, b = _mat(name)
    if not nt: return m
    b.inputs['Base Color'].default_value = _rgb(col); b.inputs['Roughness'].default_value = 0.92
    b.inputs['Sheen Weight'].default_value = 0.25; b.inputs['Sheen Roughness'].default_value = 0.4
    tc = nt.nodes.new('ShaderNodeTexCoord')
    w1 = nt.nodes.new('ShaderNodeTexWave'); w1.bands_direction = 'X'; w1.inputs['Scale'].default_value = 260
    w2 = nt.nodes.new('ShaderNodeTexWave'); w2.bands_direction = 'Y'; w2.inputs['Scale'].default_value = 260
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY'
    for w in (w1, w2): nt.links.new(tc.outputs['Object'], w.inputs['Vector'])
    nt.links.new(w1.outputs['Fac'], mx.inputs[0]); nt.links.new(w2.outputs['Fac'], mx.inputs[1])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; bp.inputs['Distance'].default_value = 0.0006
    nt.links.new(mx.outputs['Value'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90
    mc = nt.nodes.new('ShaderNodeMix'); mc.data_type = 'RGBA'
    nt.links.new(nz.outputs['Fac'], mc.inputs[0]); mc.inputs[6].default_value = _rgb(col)
    c2 = _rgb(col); mc.inputs[7].default_value = tuple(min(1, v * 1.2) for v in c2[:3]) + (1,)
    nt.links.new(mc.outputs[2], b.inputs['Base Color'])
    return m

def m_mesh(name, col):
    """3D-knit mesh: a 2.2 mm open grid of dark yarn, light passes through the holes"""
    m, nt, b = _mat(name)
    if not nt: return m
    b.inputs['Base Color'].default_value = _rgb(col); b.inputs['Roughness'].default_value = 0.75
    b.inputs['Sheen Weight'].default_value = 0.4
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = 0.0022; br.inputs['Row Height'].default_value = 0.0022
    br.inputs['Mortar Size'].default_value = 0.0006; br.offset = 0.5
    nt.links.new(tc.outputs['UV'], br.inputs['Vector'])
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs['Fac'], inv.inputs[1])                                       # mortar (yarn) = 1, holes = 0
    mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs['To Min'].default_value = 0.55; mp.inputs['To Max'].default_value = 1.0
    nt.links.new(br.outputs['Fac'], mp.inputs['Value']); nt.links.new(mp.outputs['Result'], b.inputs['Alpha'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.4; bp.inputs['Distance'].default_value = 0.0005
    nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
    return m

def m_birch(name):
    """birch-faced moulded ply, clear satin lacquer, grain along U"""
    m, nt, b = _mat(name)
    if not nt: return m
    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 70
    wv.inputs['Distortion'].default_value = 1.6; wv.inputs['Detail'].default_value = 4; wv.inputs['Detail Scale'].default_value = 1.5
    nt.links.new(tc.outputs['UV'], wv.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6; nt.links.new(tc.outputs['UV'], nz.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = _rgb('#d3b484'); cr.color_ramp.elements[1].color = _rgb('#c29c68')
    cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[1].position = 0.9
    ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = 0.35
    nt.links.new(wv.outputs['Fac'], ad.inputs[0]); nt.links.new(nz.outputs['Fac'], ad.inputs[2])
    nt.links.new(ad.outputs['Value'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.42; b.inputs['Coat Weight'].default_value = 0.25; b.inputs['Coat Roughness'].default_value = 0.3
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08; bp.inputs['Distance'].default_value = 0.0004
    nt.links.new(wv.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def m_plyedge(name, plies=7):
    """exposed ply edge: alternating light face veneers and darker glue lines across the thickness (UV v 0..1)"""
    m, nt, b = _mat(name)
    if not nt: return m
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['UV'], sp.inputs[0])
    mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = plies
    nt.links.new(sp.outputs['Y'], mu.inputs[0])
    fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(mu.outputs['Value'], fr.inputs[0])
    cr = nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'EASE'
    e = cr.color_ramp.elements; e[0].position = 0.0; e[0].color = _rgb('#8f6a3f'); e[1].position = 0.18; e[1].color = _rgb('#e2cba3')
    e.new(0.85).color = _rgb('#d8bd90'); e.new(1.0).color = _rgb('#8f6a3f')
    nt.links.new(fr.outputs['Value'], cr.inputs['Fac']); nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.5; b.inputs['Coat Weight'].default_value = 0.2
    return m

def mats():
    return dict(
        alu=m_plain('ch_alu_polished', '#d7dadc', 0.17, metal=1.0),
        steel=m_plain('ch_steel_satin', '#c3c6c8', 0.28, metal=1.0),
        chrome=m_plain('ch_chrome', '#e6e8ea', 0.06, metal=1.0),
        plastic=m_plain('ch_plastic_black', '#161719', 0.45, bump=0.15, bscale=900),
        rubber=m_plain('ch_rubber', '#141414', 0.7),
        pu=m_plain('ch_pu_pad', '#1d1e20', 0.55, bump=0.25, bscale=600),
        fabric=m_fabric('ch_fabric', '#242528'),
        mesh=m_mesh('ch_mesh', '#1e1f22'),
        birch=m_birch('ch_birch'),
        plyedge=m_plyedge('ch_plyedge'),
        glide=m_plain('ch_glide', '#202020', 0.5),
    )

# ---------------------------------------------------------------- geometry helpers
def _obj(name, me, mat, parent, smooth=True):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if isinstance(mat, (list, tuple)):
        for mm in mat: me.materials.append(mm)
    else: me.materials.append(mat)
    if smooth and hasattr(me, 'polygons'):
        for p in me.polygons: p.use_smooth = True
    o.parent = parent
    return o

def _bevel(o, w, seg=3, angle=40):
    md = o.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'
    md.angle_limit = math.radians(angle); md.harden_normals = False
    return md

def _subsurf(o, lv=1):
    md = o.modifiers.new('sub', 'SUBSURF'); md.levels = lv; md.render_levels = lv
    return md

def box(name, size, loc, mat, parent, bev=0.004, seg=3, rot=(0, 0, 0), taper=None):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        x, y, z = v.co
        sx, sy, sz = size
        if taper:                                                    # taper=(y factor at +x, z factor at +x)
            t = x + 0.5
            sy *= 1 + (taper[0] - 1) * t; sz *= 1 + (taper[1] - 1) * t
        v.co = (x * size[0], y * sy, z * sz)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = _obj(name, me, mat, parent); o.location = loc; o.rotation_euler = rot
    if bev: _bevel(o, bev, seg)
    return o

def cyl(name, r, h, loc, mat, parent, rot=(0, 0, 0), n=40, bev=0.0015):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=h)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = _obj(name, me, mat, parent); o.location = loc; o.rotation_euler = rot
    if bev: _bevel(o, bev, 2)
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    return o

def fillet(pts, r, n=8):
    """polyline with every inner corner rounded to radius r (n segments per arc)"""
    import mathutils as mu
    P = [mu.Vector(p) for p in pts]; out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        u = (a - b).normalized(); w = (c - b).normalized()
        ang = u.angle(w)
        if ang > math.pi - 1e-3: out.append(b); continue
        d = min(r / math.tan(ang / 2), (a - b).length * 0.45, (c - b).length * 0.45)
        p0, p1 = b + u * d, b + w * d
        for k in range(n + 1):                                      # quadratic bezier through the corner = smooth bend
            t = k / n; out.append((1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p1)
    out.append(P[-1])
    return [tuple(p) for p in out]

def tube(name, pts, r, mat, parent, bend=0.04, cyclic=False, caps=True):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = caps
    pp = pts if cyclic or bend <= 0 else fillet(pts, bend)
    sp = cu.splines.new('POLY'); sp.points.add(len(pp) - 1)
    for i, p in enumerate(pp): sp.points[i].co = (p[0], p[1], p[2], 1)
    sp.use_cyclic_u = cyclic; sp.use_smooth = True
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(mat); o.parent = parent
    return o

def se_ring(t, n):
    c, d = math.cos(t), math.sin(t)
    return math.copysign(abs(c) ** (2 / n), c), math.copysign(abs(d) ** (2 / n), d)

def superellipse(a, b, n):
    """map a point of the square [-1,1]^2 onto the rounded square |x|^n + |y|^n <= r^n"""
    r = max(abs(a), abs(b))
    if r < 1e-9: return 0.0, 0.0
    s = (abs(a / r) ** n + abs(b / r) ** n) ** (-1.0 / n)
    return a * s, b * s

def shell(name, mid, N, M, t, mats2, parent, uvscale=(1, 1), n_round=5):
    """thick moulded shell. mid(x, y) -> 3D point of the mid-surface for (x, y) on the rounded square;
    faces get material 0 with UV in metres (grain along U), the rim gets material 1 with V = 0..1 across the thickness."""
    import mathutils as mu
    A = [[None] * (M + 1) for _ in range(N + 1)]
    for i in range(N + 1):
        for j in range(M + 1):
            a, b = -1 + 2 * i / N, -1 + 2 * j / M
            A[i][j] = superellipse(a, b, n_round)
    def P(x, y): return mu.Vector(mid(x, y))
    def nrm(x, y):
        e = 1e-3; du = P(x + e, y) - P(x - e, y); dv = P(x, y + e) - P(x, y - e)
        return du.cross(dv).normalized()
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    top = [[None] * (M + 1) for _ in range(N + 1)]; bot = [[None] * (M + 1) for _ in range(N + 1)]
    for i in range(N + 1):
        for j in range(M + 1):
            x, y = A[i][j]; p = P(x, y); nn = nrm(x, y)
            top[i][j] = bm.verts.new(p + nn * t / 2); bot[i][j] = bm.verts.new(p - nn * t / 2)
    def face(vs, uvs, mi):
        f = bm.faces.new(vs); f.material_index = mi
        for l, c in zip(f.loops, uvs): l[uv].uv = c
        return f
    U = lambda i, j: (A[i][j][0] * uvscale[0], A[i][j][1] * uvscale[1])
    for i in range(N):
        for j in range(M):
            face([top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]], [U(i, j), U(i + 1, j), U(i + 1, j + 1), U(i, j + 1)], 0)
            face([bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j], bot[i][j]], [U(i, j + 1), U(i + 1, j + 1), U(i + 1, j), U(i, j)], 0)
    ring = [(i, 0) for i in range(N)] + [(N, j) for j in range(M)] + [(i, M) for i in range(N, 0, -1)] + [(0, j) for j in range(M, 0, -1)]
    s = 0.0
    for k in range(len(ring)):
        (i0, j0), (i1, j1) = ring[k], ring[(k + 1) % len(ring)]
        L = (top[i1][j1].co - top[i0][j0].co).length
        face([bot[i0][j0], bot[i1][j1], top[i1][j1], top[i0][j0]], [(s * 20, 0), ((s + L) * 20, 0), ((s + L) * 20, 1), (s * 20, 1)], 1)
        s += L
    bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = _obj(name, me, list(mats2), parent)
    md = _bevel(o, t * 0.22, 2, 50); md.harden_normals = False
    return o

def _empty(name):
    e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); return e

# ---------------------------------------------------------------- office chair
def office_chair(M, name='office_chair', headrest=False):
    root = _empty(name)
    # base: hub + 5 tapered arms + twin-wheel casters
    cyl(name + '_hub', 0.042, 0.07, (0, 0, 0.105), M['alu'], root)
    for k in range(5):
        a = k * 2 * math.pi / 5 + math.pi / 10
        arm = box(name + f'_arm{k}', (0.30, 0.050, 0.034), (0.165 * math.cos(a), 0.165 * math.sin(a), 0.093), M['alu'], root,
                  bev=0.009, seg=4, rot=(0, 0.06, a), taper=(0.62, 0.72))
        cx, cy = 0.305 * math.cos(a), 0.305 * math.sin(a)
        cyl(name + f'_stem{k}', 0.006, 0.03, (cx, cy, 0.07), M['chrome'], root)
        hood = box(name + f'_hood{k}', (0.052, 0.046, 0.028), (cx, cy, 0.055), M['plastic'], root, bev=0.012, seg=4, rot=(0, 0, a + 0.4))
        for s in (-1, 1):
            ox, oy = -math.sin(a + 0.4) * 0.016 * s, math.cos(a + 0.4) * 0.016 * s
            cyl(name + f'_wheel{k}{s}', 0.025, 0.013, (cx + ox, cy + oy, 0.025), M['rubber'], root, rot=(math.pi / 2, 0, a + 0.4), bev=0.004)
    # gas lift: black outer tube, chrome piston, bellows-free
    cyl(name + '_gas', 0.026, 0.17, (0, 0, 0.205), M['plastic'], root)
    cyl(name + '_piston', 0.014, 0.06, (0, 0, 0.315), M['chrome'], root)
    # synchro mechanism + levers
    box(name + '_mech', (0.25, 0.20, 0.055), (0.0, 0, 0.365), M['plastic'], root, bev=0.012, seg=4)
    box(name + '_mechplate', (0.30, 0.26, 0.012), (0.01, 0, 0.396), M['plastic'], root, bev=0.004)
    tube(name + '_lever', [(0.05, -0.10, 0.37), (0.10, -0.20, 0.375), (0.14, -0.215, 0.375)], 0.0045, M['plastic'], root, bend=0.02)
    box(name + '_knob', (0.04, 0.016, 0.016), (0.155, -0.215, 0.375), M['plastic'], root, bev=0.006)
    # seat pan + cushion with a soft dish and a waterfall front
    box(name + '_pan', (0.36, 0.38, 0.018), (0.0, 0, 0.412), M['plastic'], root, bev=0.006)
    # cushion: rounded-square plan, pillow edge (quarter ellipse), dish in the middle, waterfall front
    bm = bmesh.new(); R, T, Hc, s0 = 14, 96, 0.072, 0.80
    def cz(a, b, s):
        X, Y = a * 0.245, b * 0.25
        e = 1.0 if s <= s0 else math.sqrt(max(0.0, 1 - ((s - s0) / (1 - s0)) ** 2))
        z = Hc * e - 0.011 * (1 - a * a) * (1 - b ** 4) * (s < 0.98) + 0.007 * b ** 4 * e
        if a > 0.45: z -= 0.03 * ((a - 0.45) / 0.55) ** 2 * e; X -= 0.0
        return X, Y, z
    rows_t, rows_b = [], []
    ss = [i / R * s0 for i in range(1, R + 1)] + [s0 + (1 - s0) * k / 8 for k in range(1, 9)]
    for s in ss:
        rt, rb = [], []
        for k in range(T):
            a, b = se_ring(2 * math.pi * k / T, 3.6); a, b = a * s, b * s
            X, Y, z = cz(a, b, s)
            rt.append(bm.verts.new((X, Y, z)))
            if s < 1: rb.append(bm.verts.new((X * 0.985, Y * 0.985, 0.004 if s > s0 else 0.0)))
        rows_t.append(rt); rows_b.append(rb)
    ct = bm.verts.new(cz(0, 0, 0)); cb = bm.verts.new((0, 0, 0))
    for k in range(T):
        k2 = (k + 1) % T
        bm.faces.new([ct, rows_t[0][k], rows_t[0][k2]]); bm.faces.new([cb, rows_b[0][k2], rows_b[0][k]])
    for i in range(len(ss) - 1):
        for k in range(T):
            k2 = (k + 1) % T
            bm.faces.new([rows_t[i][k], rows_t[i + 1][k], rows_t[i + 1][k2], rows_t[i][k2]])
            if rows_b[i + 1]: bm.faces.new([rows_b[i][k2], rows_b[i + 1][k2], rows_b[i + 1][k], rows_b[i][k]])
    i = len(ss) - 2                                                  # close the last bottom ring to the top edge
    for k in range(T):
        k2 = (k + 1) % T
        bm.faces.new([rows_b[i][k2], rows_t[-1][k2], rows_t[-1][k], rows_b[i][k]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name + '_cushion'); bm.to_mesh(me); bm.free()
    c = _obj(name + '_cushion', me, M['fabric'], root); c.location = (0.005, 0, 0.419)
    # back: superellipse frame (moulded plastic, oval tube) + tensioned mesh, wrapped and with a lumbar bulge
    H = 0.62 if headrest else 0.52
    def back(u, v):                                                  # u -1..1 across, v 0..1 up
        w = 0.47 - 0.04 * v
        y = u * w / 2
        tilt = 0.20
        z = 0.565 + v * H * math.cos(tilt)
        x = -0.235 - v * H * math.sin(tilt) + y * y / (2 * 0.55) + 0.028 * math.exp(-((v - 0.24) / 0.16) ** 2)
        return (x, y, z)
    ring = []
    for k in range(120):
        t = 2 * math.pi * k / 120
        a, b = se_ring(t, 4.5)
        ring.append(back(a, 0.5 + 0.5 * b))
    tube(name + '_backframe', ring, 0.013, M['plastic'], root, cyclic=True)
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); R = 16; T = 120; rows = []
    for i in range(1, R + 1):
        s = i / R * 0.985; row = []
        for k in range(T):
            t = 2 * math.pi * k / T; a, b = se_ring(t, 4.5); a, b = a * s, b * s
            row.append((bm.verts.new(back(a, 0.5 + 0.5 * b)), (a * 0.23, b * H / 2)))
        rows.append(row)
    cen = bm.verts.new(back(0, 0.5))
    for k in range(T):
        f = bm.faces.new([cen, rows[0][k][0], rows[0][(k + 1) % T][0]])
        for l, c2 in zip(f.loops, [(0, 0), rows[0][k][1], rows[0][(k + 1) % T][1]]): l[uv].uv = c2
    for i in range(R - 1):
        for k in range(T):
            q = [rows[i][k], rows[i + 1][k], rows[i + 1][(k + 1) % T], rows[i][(k + 1) % T]]
            f = bm.faces.new([p[0] for p in q])
            for l, p in zip(f.loops, q): l[uv].uv = p[1]
    me = bpy.data.meshes.new(name + '_mesh'); bm.to_mesh(me); bm.free()
    mo = _obj(name + '_mesh', me, M['mesh'], root)
    sd = mo.modifiers.new('sol', 'SOLIDIFY'); sd.thickness = 0.0025
    # spine: flat moulded bar from the mechanism up behind the back
    sp = [(-0.06, 0, 0.375), (-0.20, 0, 0.40), (-0.27, 0, 0.47), back(0, 0.16)]
    sx = tube(name + '_spine', [(p[0] - 0.025, p[1], p[2]) for p in sp], 0.022, M['plastic'], root, bend=0.06)
    sx.scale = (1, 1.6, 1) if False else (1, 1, 1)
    box(name + '_spineplate', (0.03, 0.16, 0.10), (back(0, 0.16)[0] - 0.028, 0, back(0, 0.16)[2]), M['plastic'], root, bev=0.01, seg=3, rot=(0, -0.2, 0))
    if headrest:
        def hr(u, v):
            return (-0.235 - (0.62 + 0.05 + v * 0.13) * math.sin(0.2) + (u * 0.15) ** 2 / 1.0 + 0.01, u * 0.15, 0.565 + (0.62 + 0.06 + v * 0.13) * math.cos(0.2))
        r2 = [hr(a, 0.5 + 0.5 * b) for a, b in [se_ring(2 * math.pi * k / 80, 4) for k in range(80)]]
        tube(name + '_hrframe', r2, 0.012, M['plastic'], root, cyclic=True)
        box(name + '_hrpad', (0.035, 0.28, 0.11), (hr(0, 0.5)[0] + 0.004, 0, hr(0, 0.5)[2]), M['fabric'], root, bev=0.015, seg=4, rot=(0, -0.2, 0))
        for s in (-1, 1): tube(name + f'_hrpost{s}', [back(s * 0.25, 0.95), hr(s * 0.4, 0.05)], 0.008, M['plastic'], root, bend=0)
    # T-arms: moulded post from under the seat, PU pad on top
    for s in (-1, 1):
        tube(name + f'_armpost{s}', [(-0.02, s * 0.15, 0.392), (-0.02, s * 0.258, 0.40), (-0.03, s * 0.262, 0.63)], 0.016, M['plastic'], root, bend=0.05)
        box(name + f'_armpad{s}', (0.25, 0.078, 0.026), (0.0, s * 0.262, 0.652), M['pu'], root, bev=0.011, seg=4)
    return root

# ---------------------------------------------------------------- dining chair
def dining_chair(M, name='dining_chair'):
    root = _empty(name)
    t = 0.011                                                        # 7-ply, 11 mm
    W, D, zs = 0.43, 0.42, 0.445                                     # seat shell, top of shell at the centre ~ 0.45
    def seat(x, y):                                                  # x -1..1 front(+)/back, y -1..1 across
        X = x * D / 2; Y = y * (W / 2) * (1 + 0.05 * x)
        Z = zs + 0.010 * y * y - 0.007 * (1 - x * x) * (1 - y * y)
        if x > 0.62: Z -= 0.032 * ((x - 0.62) / 0.38) ** 2           # waterfall front edge
        if x < -0.7: Z += 0.012 * ((-x - 0.7) / 0.3) ** 2            # small rear lip
        return (X, Y, Z)
    shell(name + '_seat', seat, 22, 22, t, (M['birch'], M['plyedge']), root, uvscale=(D / 2, W / 2))
    # back shell: wraps around the sitter, tilted back 10 deg
    tilt, Hb, Wb, Rb = math.radians(10), 0.20, 0.45, 0.42
    def post_x(z): return -0.205 - max(0.0, z - 0.46) * math.tan(tilt)
    def backp(v, u):                                                 # v -1..1 bottom->top, u -1..1 across
        z = 0.785 + v * Hb / 2 * math.cos(tilt)
        y = u * Wb / 2
        x = post_x(z) + 0.0135 + (y * y - 0.212 ** 2) / (2 * Rb)
        x += 0.006 * (1 - v * v)                                     # slight vertical belly
        return (x, y, z)
    shell(name + '_back', backp, 14, 26, t, (M['birch'], M['plyedge']), root, uvscale=(Hb / 2, Wb / 2), n_round=6)
    # frame: satin steel 16 mm tube. Each side: one rear leg running up to the back, one front leg turning into the seat rail.
    r = 0.008; yb = 0.205
    for s in (-1, 1):
        zt = 0.785 + Hb / 2 - 0.02
        yy = s * 0.212
        tube(name + f'_rear{s}', [(-0.245, s * 0.225, 0.0), (-0.205, yy, 0.425), (post_x(0.5) + 0.002, yy, 0.50),
                                  (post_x(zt) + 0.0, yy, zt)], r, M['steel'], root, bend=0.06)
        tube(name + f'_front{s}', [(0.215, s * 0.222, 0.0), (0.175, s * 0.195, 0.415), (0.14, s * 0.19, 0.425), (-0.19, s * 0.205, 0.425)],
             r, M['steel'], root, bend=0.05)
        cyl(name + f'_glideF{s}', 0.0095, 0.008, (0.215, s * 0.222, 0.004), M['glide'], root, n=24)
        cyl(name + f'_glideR{s}', 0.0095, 0.008, (-0.245, s * 0.225, 0.004), M['glide'], root, n=24)
        for zz in (0.73, 0.83):                                      # bolt heads through the shell into the posts
            cyl(name + f'_bolt{s}{zz}', 0.0055, 0.004, (backp((zz - 0.785) / (Hb / 2 * math.cos(tilt)), yy / (Wb / 2))[0] + 0.0065, yy, zz), M['steel'], root, rot=(0, math.pi / 2 - tilt, 0), n=20, bev=0.001)
    for xx in (0.10, -0.15):                                         # cross rails under the seat
        tube(name + f'_cross{xx}', [(xx, -0.20, 0.425), (xx, 0.20, 0.425)], 0.007, M['steel'], root, bend=0)
    tube(name + '_stretcher', [(-0.232, -0.222, 0.16), (-0.232, 0.222, 0.16)], 0.007, M['steel'], root, bend=0)
    return root

# ---------------------------------------------------------------- studio check
if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    out = args[0]; samples = int(args[args.index('--samples') + 1]) if '--samples' in args else 128
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; M = mats()
    oc = office_chair(M); dc = dining_chair(M); oc.location = (0, 0.45, 0); dc.location = (0, -0.45, 0)
    fl = bpy.data.meshes.new('floor'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); bm.to_mesh(fl); bm.free()
    _obj('floor', fl, m_plain('studio_floor', '#e4e2de', 0.6), None)
    bd = bpy.data.meshes.new('bd'); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=6); bm.to_mesh(bd); bm.free()
    b2 = _obj('backdrop', bd, m_plain('studio_bd', '#e9e7e3', 0.8), None); b2.rotation_euler = (0, math.pi / 2, 0); b2.location = (-2.2, 0, 2)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.8, 0.8, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.2
    def area(nm, loc, size, power, look=(0, 0, 0.5)):
        import mathutils as mu
        L = bpy.data.lights.new(nm, 'AREA'); L.size = size; L.energy = power; o = bpy.data.objects.new(nm, L); sc.collection.objects.link(o)
        o.location = loc; o.rotation_euler = (mu.Vector(look) - mu.Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area('key', (2.4, -1.8, 2.6), 1.6, 170); area('fill', (2.0, 2.4, 1.6), 2.0, 55); area('rim', (-1.6, 0.4, 2.8), 1.2, 120); area('top', (0, 0, 3.2), 2.0, 50)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
    cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
    import mathutils as mu
    shots = {'office_34': (oc, (1.55, -0.55, 1.05), 0.52, 60), 'office_back': (oc, (-1.05, -1.25, 1.15), 0.55, 60),
             'dining_34': (dc, (1.45, -0.85, 0.95), 0.45, 58), 'dining_back': (dc, (-1.0, -1.25, 1.05), 0.45, 58)}
    only = [a for a in args[1:] if a in shots]
    for k, (ob, rel, zl, mm) in shots.items():
        if only and k not in only: continue
        for o2 in (oc, dc):
            for ch in o2.children: ch.hide_render = (o2 is not ob)
        tgt = mu.Vector((ob.location.x, ob.location.y, zl)); pos = tgt + mu.Vector(rel) - mu.Vector((0, 0, zl - 0.0)) + mu.Vector((0, 0, 0))
        pos = mu.Vector((ob.location.x + rel[0], ob.location.y + rel[1], rel[2]))
        cam.location = pos; cam.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler(); cam_d.lens = mm
        sc.render.resolution_x, sc.render.resolution_y = 1000, 1200
        sc.render.filepath = os.path.join(out, k + '.jpg'); bpy.ops.render.render(write_still=True); print('done', k, flush=True)
