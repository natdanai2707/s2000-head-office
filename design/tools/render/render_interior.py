"""Photoreal interior renders (Blender Cycles) of a themed viewer scene.

Input: a GLB from export.src.js (viewer page opened with ?export&theme=<palette>): faces carry material names
slot_<floor|ceil|wall|wallp|wet|pantry|door|frame|steel|soffit>, f_<furniture part>, steel_bim, or the DAE key.
Blender coordinates after glTF import are the project's local ones (x along the road, y away from it, z up).

usage: python render_interior.py scene.glb out_dir [view ...] [--samples N] [--res W H]
"""
import sys, math, os
import bpy, bmesh
from mathutils import Vector

args = sys.argv[1:]
def opt(name, n, default):
    if name in args:
        i = args.index(name); v = args[i + 1:i + 1 + n]; del args[i:i + 1 + n]; return v
    return default
SAMPLES = int(opt('--samples', 1, ['128'])[0])
RES = [int(v) for v in opt('--res', 2, ['1600', '1000'])]
PEN = float(opt('--pendant', 1, ['4'])[0])
EXPO = float(opt('--exposure', 1, ['0.3'])[0])
DLW = float(opt('--downlight', 1, ['10'])[0])
DIAG = opt('--diag', 1, [''])[0]
CHAIRS = opt('--chairs', 1, [''])[0]
PLAN = opt('--plan', 1, ['D'])[0]                              # fengshui plan key: D = model_d, O = the architect's original (model/)                          # placements json from the export: Blender chair assets go there
GLB, OUT = args[0], args[1]
VIEWS = {   # eye (x, y, z), target, lens fov (deg)
    '1_eng':   ((0.7, 6.5, 1.65), (7.2, 14.5, 1.1), 62),
    '2_acc':   ((26.9, 6.2, 1.65), (20.2, 13.5, 1.1), 62),
    '3_hall':  ((16.5, 21.0, 1.75), (10.6, 9.0, 2.6), 64),
    '4_mgr':   ((3.85, 5.25, 1.6), (0.3, 3.4, 1.0), 64),
    '5_ceo':   ((8.9, 4.3, 5.3), (15.6, 1.4, 4.4), 62),
    '6_meet2': ((19.1, 6.0, 5.3), (28.5, 1.3, 4.4), 62),
    '7_meet1': ((4.3, 16.1, 1.65), (0.4, 23.3, 1.0), 62),
    '8_store': ((7.7, 19.5, 1.6), (4.7, 23.4, 1.1), 64),
}
if PLAN == 'O':                              # original plan: CEO rooms and 2F meeting on the other side, store at the west wing
    VIEWS.update({
        '5_ceo':   ((11.9, 4.3, 5.3), (17.0, 1.4, 4.4), 62),
        '6_meet2': ((9.2, 5.7, 5.3), (-1.5, 1.6, 4.4), 62),
        '7_meet1': ((7.5, 19.7, 1.65), (0.4, 23.3, 1.0), 62),
        '8_store': ((3.3, 15.35, 1.6), (0.5, 19.0, 1.0), 66),
    })
EXV = {'3_hall': 0.9, '8_store': -0.1}      # per-view exposure offset (double-height hall is daylight only)
want = args[2:] or list(VIEWS)
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene

# ------------------------------------------------------------------ materials
def hexrgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (a,)

def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs[0], out.inputs[0]); return m, nt, bsdf

def principled(name, col, rough=0.6, metal=0.0, trans=0.0, alpha=1.0, emit=None, estr=0.0, coat=0.0):
    m, nt, b = new_mat(name)
    b.inputs['Base Color'].default_value = hexrgb(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Transmission Weight'].default_value = trans
    b.inputs['Alpha'].default_value = alpha; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = hexrgb(emit); b.inputs['Emission Strength'].default_value = estr
    if alpha < 1: m.blend_method = 'BLEND'
    return m

def noise_color(name, c1, c2, scale, rough, bump=0.0, detail=6.0):
    m, nt, b = new_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail; nz.inputs['Roughness'].default_value = 0.6
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = hexrgb(c1); ramp.color_ramp.elements[1].color = hexrgb(c2)
    ramp.color_ramp.elements[0].position = 0.35; ramp.color_ramp.elements[1].position = 0.7
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if bump:
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.01
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def tiled_wall(name, wall, tile, grout, wain):
    """paint above, 48 mm mosaic below floor + wain (both levels: 0.59, 3.69); wain >= 9 means tiles everywhere"""
    m, nt, b = new_mat(name)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
    nsep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'], nsep.inputs[0])
    absx = nt.nodes.new('ShaderNodeMath'); absx.operation = 'ABSOLUTE'; nt.links.new(nsep.outputs['X'], absx.inputs[0])
    gtx = nt.nodes.new('ShaderNodeMath'); gtx.operation = 'GREATER_THAN'; gtx.inputs[1].default_value = 0.7; nt.links.new(absx.outputs[0], gtx.inputs[0])
    u = nt.nodes.new('ShaderNodeMix'); u.data_type = 'FLOAT'; nt.links.new(gtx.outputs[0], u.inputs[0])
    nt.links.new(sep.outputs['X'], u.inputs[2]); nt.links.new(sep.outputs['Y'], u.inputs[3])          # across the wall: x, or y on x-facing walls
    vec = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(u.outputs[0], vec.inputs['X']); nt.links.new(sep.outputs['Z'], vec.inputs['Y'])
    br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = 0.048; br.inputs['Row Height'].default_value = 0.048
    br.inputs['Mortar Size'].default_value = 0.0025; br.inputs['Mortar Smooth'].default_value = 0.2
    br.inputs['Color1'].default_value = hexrgb(tile); br.inputs['Color2'].default_value = hexrgb('#e2dccf'); br.inputs['Mortar'].default_value = hexrgb(grout)
    nt.links.new(vec.outputs[0], br.inputs['Vector'])
    # height over the level below
    hi = nt.nodes.new('ShaderNodeMath'); hi.operation = 'GREATER_THAN'; hi.inputs[1].default_value = 3.62; nt.links.new(sep.outputs['Z'], hi.inputs[0])
    lv = nt.nodes.new('ShaderNodeMapRange'); lv.inputs['From Min'].default_value = 0; lv.inputs['From Max'].default_value = 1
    lv.inputs['To Min'].default_value = 0.59; lv.inputs['To Max'].default_value = 3.69; nt.links.new(hi.outputs[0], lv.inputs['Value'])
    h = nt.nodes.new('ShaderNodeMath'); h.operation = 'SUBTRACT'; nt.links.new(sep.outputs['Z'], h.inputs[0]); nt.links.new(lv.outputs['Result'], h.inputs[1])
    below = nt.nodes.new('ShaderNodeMath'); below.operation = 'LESS_THAN'; below.inputs[1].default_value = wain; nt.links.new(h.outputs[0], below.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = hexrgb(wall)          # 6/7 = colour A/B
    nt.links.new(below.outputs[0], mix.inputs[0]); nt.links.new(br.outputs['Color'], mix.inputs[7]); nt.links.new(mix.outputs[2], b.inputs['Base Color'])
    rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.85; rg.inputs['To Max'].default_value = 0.18
    nt.links.new(below.outputs[0], rg.inputs['Value']); nt.links.new(rg.outputs['Result'], b.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.002
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; nt.links.new(br.outputs['Fac'], mul.inputs[0]); nt.links.new(below.outputs[0], mul.inputs[1])
    nt.links.new(mul.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def tile_floor(name, c1, c2, grout, size=0.6, joint=0.003):
    m, nt, b = new_mat(name)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); br = nt.nodes.new('ShaderNodeTexBrick'); br.offset = 0.0; br.squash = 1.0
    br.inputs['Scale'].default_value = 1.0; br.inputs['Brick Width'].default_value = size; br.inputs['Row Height'].default_value = size
    br.inputs['Mortar Size'].default_value = joint; br.inputs['Mortar Smooth'].default_value = 0.1; br.inputs['Bias'].default_value = 0.0
    br.inputs['Color1'].default_value = hexrgb(c1); br.inputs['Color2'].default_value = hexrgb(c2); br.inputs['Mortar'].default_value = hexrgb(grout)
    nt.links.new(geo.outputs['Position'], br.inputs['Vector']); nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
    rg = nt.nodes.new('ShaderNodeMapRange'); rg.inputs['To Min'].default_value = 0.6; rg.inputs['To Max'].default_value = 0.28
    nt.links.new(br.outputs['Fac'], rg.inputs['Value']); nt.links.new(rg.outputs['Result'], b.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.3; bp.inputs['Distance'].default_value = 0.002; bp.invert = True
    nt.links.new(br.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def birch(name, base='#d6b88a'):
    m, nt, b = new_mat(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.0, 1.0, 8.0)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 3.0; wv.inputs['Distortion'].default_value = 6.0; wv.inputs['Detail'].default_value = 3.0
    nt.links.new(mp.outputs[0], wv.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = hexrgb('#c9a676'); ramp.color_ramp.elements[1].color = hexrgb('#e2c79c')
    nt.links.new(wv.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.5; b.inputs['Coat Weight'].default_value = 0.2
    return m

GLASS = principled('glass', '#f4f8f8', rough=0.0, trans=1.0)
b = GLASS.node_tree.nodes['Principled BSDF']; b.inputs['IOR'].default_value = 1.5
STEEL = principled('steel_paint', '#d0d2d2', 0.45, 0.25)
LIB = {
    'slot_floor': noise_color('raw_concrete_floor', '#85827c', '#aeaba4', 1.6, 0.5, bump=0.12),     # hall, corridors, service: raw trowelled concrete
    'slot_floort': tile_floor('porcelain_60', '#dad5cb', '#d3cec3', '#a7a297'),                       # offices, meeting, CEO, pantry, WC: 600 x 600 porcelain
    'slot_ceil': noise_color('raw_concrete', '#76746f', '#a19e98', 2.5, 0.92, bump=0.35),
    'slot_wall': principled('wall_white', '#eeede9', 0.88),                                         # painted concrete, matt white
    'slot_wet': tiled_wall('wall_tiled', '#eeede9', '#ebe6dc', '#b9b4a9', 99),                        # WC: mosaic full height
    'slot_wallp': principled('wall_paint', '#eeede9', 0.88),
    'slot_pantry': principled('wall_white2', '#eeede9', 0.88), 'slot_door': birch('birch_door'),
    'slot_frame': principled('alu_silver', '#b3b6b8', 0.3, 1.0),
    'slot_steel': STEEL, 'steel_bim': STEEL, 'slot_soffit': principled('soffit', '#d6d8d9', 0.6, 0.2),
    'f_top': principled('lino_black', '#222325', 0.7), 'f_wood': birch('birch_ply'),
    'f_leg': principled('chrome', '#e6e8ea', 0.08, 1.0), 'f_seat': principled('leather_black', '#1d1e20', 0.38, coat=0.15),
    'f_lamp': principled('lamp_black', '#141516', 0.45, 0.3), 'f_dark': principled('black_matte', '#1c1d1f', 0.5),
    'f_glow': principled('led_strip', '#ffffff', 0.5, emit='#ffe0bd', estr=6.0),
    'f_ghost': principled('acrylic', '#f2f6f7', 0.02, trans=1.0), 'f_glass': principled('glass_table', '#e3efec', 0.0, trans=1.0),
    'f_box': noise_color('kraft', '#b9996f', '#cfb187', 40, 0.85), 'f_file': principled('paper_white', '#ece9e2', 0.7),
    'f_scr': principled('screen_off', '#0b0d10', 0.08, coat=1.0), 'f_bindb': principled('binder_navy', '#27344b', 0.45, coat=0.2), 'f_bindr': principled('binder_red', '#6e2a25', 0.45, coat=0.2),
    'f_tape': principled('packing_tape', '#a9824f', 0.25, coat=0.5), 'f_pull': principled('satin_pull', '#d8dadc', 0.25, 1.0), 'f_screen': principled('screen_panel', '#d5d7d8', 0.8),
    'f_leaf': principled('leaf', '#2f4a22', 0.5, coat=0.3), 'f_stem': principled('stem', '#4a3b2a', 0.7), 'f_pot': principled('ceramic_white', '#ecebe6', 0.25, coat=0.4),
    'f_soil': principled('soil', '#2e241c', 0.95), 'f_coffee': principled('coffee', '#3a2212', 0.1), 'f_dev': principled('device_grey', '#dcdcd8', 0.4),
    'f_devd': principled('device_dark', '#36383b', 0.5), 'f_water': principled('water_bottle', '#cfe4f0', 0.05, trans=1.0), 'f_board': principled('whiteboard', '#f7f7f4', 0.08, coat=0.6),
    'f_art': noise_color('canvas_art', '#a8916f', '#cdbb9c', 3.0, 0.85), 'f_art2': principled('canvas_blue', '#4f5f69', 0.85),
}
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    for i, ms in enumerate(o.material_slots):
        m = ms.material; n = m.name if m else ''
        key = n.split('#')[0].split('.')[0] if n.startswith(('slot_', 'f_', 'steel_bim')) else n
        if key in LIB: ms.material = LIB[key]; continue
        if n.startswith(('Glass', 'PolyCarbonate')): ms.material = GLASS; continue
        if n.startswith(('Metal_Pattern', 'chain_link')): ms.material = principled('mesh_' + n[:20], '#c8cacb', 0.45, 0.4, alpha=0.45); continue
        if n.startswith('LED'): ms.material = principled('led_' + n[:10], '#ffffff', emit='#fff0dc', estr=6.0); continue
        if m and m.node_tree:                                  # anything else: its viewer colour, a little rougher
            bs = m.node_tree.nodes.get('Principled BSDF')
            if bs: bs.inputs['Roughness'].default_value = max(0.55, bs.inputs['Roughness'].default_value)
    o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
    # coplanar back-to-back faces (walls modelled twice, different triangulation) block each other's light in Cycles:
    # push every face 0.8 mm along its own normal (vertices are per face in the export) so twins separate
    me = o.data; n = len(me.vertices)
    if n:
        import numpy as np
        co = np.empty(n * 3); nv = np.empty(n * 3); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', nv)
        me.vertices.foreach_set('co', co + nv * 0.0008); me.update()

# ------------------------------------------------------------------ chairs
if CHAIRS:
    import json
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import chairs as CH
    CM = CH.mats(); protos = {}
    def proto(key):
        if key in protos: return protos[key]
        root = CH.office_chair(CM, 'p_' + key, headrest=(key == 'high')) if key in ('office', 'high') else CH.dining_chair(CM, 'p_' + key)
        col = bpy.data.collections.new('proto_' + key)
        for o in [root] + list(root.children_recursive):
            for c in list(o.users_collection): c.objects.unlink(o)
            col.objects.link(o)
        protos[key] = col; return col
    pl = json.load(open(CHAIRS))
    for i, c in enumerate(pl):
        key = {'meet': 'office', 'ply': 'dining'}.get(c['kind'], c['kind'])
        e = bpy.data.objects.new(f'chair{i}', None); e.instance_type = 'COLLECTION'; e.instance_collection = proto(key)
        e.location = c['c']; e.rotation_euler = (0, 0, math.atan2(c['f'][1], c['f'][0])); sc.collection.objects.link(e)
    print('chairs placed', len(pl), {k: sum(1 for c in pl if c['kind'] == k) for k in set(c['kind'] for c in pl)}, flush=True)

# ------------------------------------------------------------------ lights
world = bpy.data.worlds.new('sky'); sc.world = world; world.use_nodes = True
wn = world.node_tree; wn.nodes.clear()
sky = wn.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'NISHITA'; sky.sun_elevation = math.radians(38); sky.sun_rotation = math.radians(250)
sky.altitude = 50; sky.air_density = 1.4; sky.dust_density = 2.0
bg = wn.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = 0.35
wo = wn.nodes.new('ShaderNodeOutputWorld'); wn.links.new(sky.outputs[0], bg.inputs[0]); wn.links.new(bg.outputs[0], wo.inputs[0])
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(1.5); sun.color = (1.0, 0.95, 0.88)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(90 - 38), 0, math.radians(250 - 90))
# an area light under every pendant strip (loose parts of the LED strip mesh)
for o in list(bpy.data.objects):
    if o.type != 'MESH' or not any(ms.material and ms.material.name == 'led_strip' for ms in o.material_slots): continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world)
    seen = set()
    for f in bm.faces:
        if f.index in seen or f.material_index >= len(o.material_slots) or o.material_slots[f.material_index].material.name != 'led_strip': continue
        stack, isl = [f], []
        while stack:
            g = stack.pop()
            if g.index in seen: continue
            seen.add(g.index); isl.append(g)
            for e in g.edges:
                for h in e.link_faces:
                    if h.index not in seen: stack.append(h)
        vs = [v.co for g in isl for v in g.verts]
        lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))); hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
        L = bpy.data.lights.new('pendant', 'AREA'); L.shape = 'RECTANGLE'; L.size = max(hi.x - lo.x, 0.03); L.size_y = max(hi.y - lo.y, 0.03)
        L.energy = PEN * max(hi.x - lo.x, hi.y - lo.y); L.color = (1.0, 0.93, 0.84); L.spread = math.radians(150)
        lo_ = bpy.data.objects.new('pendant', L); lo_.location = ((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z - 0.006); sc.collection.objects.link(lo_)
    bm.free()

# recessed LED downlights on a grid in every office-type room: ceiling found by a ray up from 1.5 m over the floor
import json as _json
_rooms = _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../' + ('model' if PLAN == 'O' else 'model_d') + '/fengshui.json')))[PLAN]['rooms']
dl_mat = principled('downlight', '#ffffff', 0.5, emit='#fff1e0', estr=12.0); dg = bpy.context.evaluated_depsgraph_get(); ndl = 0
for rm in _rooms:
    if rm['k'] not in ('office', 'mgr', 'exec', 'meet', 'food'): continue
    x0, x1, y0, y1 = rm['r']; fl = 0.59 if rm['fl'] == 1 else 3.69
    nx = max(1, round((x1 - x0) / 1.9)); ny = max(1, round((y1 - y0) / 1.9))
    for i in range(nx):
        for j in range(ny):
            x = x0 + (x1 - x0) * (i + 0.5) / nx; y = y0 + (y1 - y0) * (j + 0.5) / ny
            hit, loc, nrm, *_ = sc.ray_cast(dg, Vector((x, y, fl + 2.3)), Vector((0, 0, 1)), distance=3.0)
            if not hit or loc.z - fl < 2.3: continue
            L = bpy.data.lights.new('downlight', 'AREA'); L.shape = 'DISK'; L.size = 0.14; L.energy = DLW; L.color = (1.0, 0.94, 0.86); L.spread = math.radians(110)
            lo_ = bpy.data.objects.new('downlight', L); lo_.location = (x, y, loc.z - 0.012); sc.collection.objects.link(lo_)
            bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.075, fill_type='NGON', location=(x, y, loc.z - 0.004))
            ob = bpy.context.active_object; ob.data.materials.append(dl_mat); ob.visible_shadow = False; ndl += 1
print('downlights', ndl, flush=True)

# store room: surface LED battens (no pendants there)
for (x, y) in ([(1.8, 16.2), (1.8, 18.3)] if PLAN == 'O' else [(6.2, 20.4), (6.2, 22.5)]):
    L = bpy.data.lights.new('batten', 'AREA'); L.shape = 'RECTANGLE'; L.size = 1.2; L.size_y = 0.08; L.energy = 45; L.color = (1.0, 0.95, 0.88)
    lo_ = bpy.data.objects.new('batten', L); lo_.location = (x, y, 3.05); sc.collection.objects.link(lo_)
    bat = bpy.data.meshes.new('batten'); bat.from_pydata([(x - 0.6, y - 0.05, 3.06), (x + 0.6, y - 0.05, 3.06), (x + 0.6, y + 0.05, 3.06), (x - 0.6, y + 0.05, 3.06)], [], [(0, 1, 2, 3)])
    bo = bpy.data.objects.new('batten_body', bat); bo.data.materials.append(LIB['f_glow']); sc.collection.objects.link(bo)

# ------------------------------------------------------------------ render
sc.render.engine = 'CYCLES'; cy = sc.cycles
cy.device = 'CPU'; cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.02
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 6; cy.diffuse_bounces = 3; cy.glossy_bounces = 3; cy.transmission_bounces = 6; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 1.0; cy.sample_clamp_indirect = 8.0
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'; sc.view_settings.exposure = EXPO
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
if DIAG == 'white':
    wm = principled('diag_white', '#bbbbbb', 0.8); sc.view_layers[0].material_override = wm
if DIAG == 'nowall':
    for o in bpy.data.objects:
        for ms in getattr(o, 'material_slots', []):
            if ms.material and ms.material.name in ('wall_wainscot', 'wall_tiled'): ms.material = LIB['slot_wallp']
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.clip_start = 0.1; cam_d.clip_end = 500; cam_d.sensor_fit = 'VERTICAL'
if DIAG == 'list':
    from collections import Counter
    print('MATS', Counter(ms.material.name for o in bpy.data.objects if o.type == 'MESH' for ms in o.material_slots).most_common(60)); want = []
for k in want:
    eye, tgt, fov = VIEWS[k]
    cam.location = eye; d = Vector(tgt) - Vector(eye); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam_d.angle = math.radians(fov); sc.view_settings.exposure = EXPO + EXV.get(k, 0.0)
    sc.render.filepath = os.path.join(OUT, f'{PLAN}_{k}.jpg'); bpy.ops.render.render(write_still=True)
    print('done', k, flush=True)
