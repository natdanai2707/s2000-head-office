"""IFC4 export (LOD 400): every steel piece as IfcBeam / IfcColumn / IfcMember with a real profile, plates as IfcPlate,
bolts as IfcMechanicalFastener, spiral stair parts as triangulated solids from the DAE, connections as IfcElementAssembly.
Writes structure/out/S2000_HQ_steel.ifc"""
import os, sys, json, pickle, math
import numpy as np, ifcopenshell, ifcopenshell.api, ifcopenshell.guid
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); M = D['members']
C = json.load(open(os.path.join(SD, 'model', 'connections.json')))
S = pickle.load(open(os.path.join(SD, 'work', 'steel_raw.pkl'), 'rb'))
OUT = os.path.join(SD, 'out'); os.makedirs(OUT, exist_ok=True)
api = ifcopenshell.api.run
f = api('project.create_file', version='IFC4')
proj = api('root.create_entity', f, ifc_class='IfcProject', name='S-2000 Head Office')
api('unit.assign_unit', f, length={'is_metric': True, 'raw': 'METERS'})
ctx = api('context.add_context', f, context_type='Model')
body = api('context.add_context', f, context_type='Model', context_identifier='Body', target_view='MODEL_VIEW', parent=ctx)
site = api('root.create_entity', f, ifc_class='IfcSite', name='Hat Yai, Songkhla')
bld = api('root.create_entity', f, ifc_class='IfcBuilding', name='S-2000 Head Office (steel)')
api('aggregate.assign_object', f, relating_object=proj, products=[site]); api('aggregate.assign_object', f, relating_object=site, products=[bld])
ST = {}
for nm, z in (('1F +0.59', 0.59), ('2F +3.69', 3.69), ('Roof +6.79', 6.79)):
    s = api('root.create_entity', f, ifc_class='IfcBuildingStorey', name=nm); s.Elevation = z
    api('aggregate.assign_object', f, relating_object=bld, products=[s]); ST[nm] = s
def storey(z): return ST['Roof +6.79'] if z > 6.0 else (ST['2F +3.69'] if z > 3.0 else ST['1F +0.59'])
mat = {}
def material(name):
    if name not in mat: mat[name] = api('material.add_material', f, name=name, category='steel')
    return mat[name]
pt = lambda p: f.createIfcCartesianPoint([float(x) for x in p])
dr = lambda v: f.createIfcDirection([float(x) for x in v])
def placement(o, z, x): return f.createIfcLocalPlacement(None, f.createIfcAxis2Placement3D(pt(o), dr(z), dr(x)))
PROF = {}
def profile(name):
    if name in PROF: return PROF[name]
    s = sec(name); k = 1e-3
    if s['shape'] == 'H': p = f.createIfcIShapeProfileDef('AREA', name, None, s['B'] * k, s['H'] * k, s['tw'] * k, s['tf'] * k, None, None, None)
    elif s['shape'] == 'RHS': p = f.createIfcRectangleHollowProfileDef('AREA', name, None, s['B'] * k, s['H'] * k, s['t'] * k, None, None)
    elif s['shape'] == 'PIPE': p = f.createIfcCircleHollowProfileDef('AREA', name, None, s['H'] / 2 * k, s['t'] * k)
    elif s['shape'] == 'C': p = f.createIfcCShapeProfileDef('AREA', name, None, s['H'] * k, s['B'] * k, s['t'] * k, s['C'] * k, None)
    elif s['shape'] == 'L': p = f.createIfcLShapeProfileDef('AREA', name, None, s['H'] * k, s['B'] * k, s['t'] * k, None, None, None)
    else: p = f.createIfcRectangleProfileDef('AREA', name, None, s['B'] * k, s['H'] * k)
    PROF[name] = p; return p
def web_dir(m, d):
    if m.get('wdir'): return np.array(m['wdir'], float)
    if abs(d[2]) > 0.95:                              # vertical: web in the truss / frame plane
        return np.array([1.0, 0, 0])
    if m['group'] == 'BAR' and m['role'] in ('diagonal',): v = np.cross(d, [0, 1, 0]); return v / np.linalg.norm(v)
    v = np.array([0, 0, 1.0]) - d * d[2]; return v / np.linalg.norm(v)
CLS = dict(column='IfcColumn', post='IfcColumn', chord='IfcBeam', **{'cross beam': 'IfcBeam'}, joist='IfcBeam', stringer='IfcMember', tread='IfcMember', hanger='IfcMember', girder='IfcBeam', beam='IfcBeam', rafter='IfcBeam',
           purlin='IfcMember', brace='IfcMember', diagonal='IfcMember', bracket='IfcBeam', trimmer='IfcMember', spine='IfcBeam', **{'cantilever beam': 'IfcBeam', 'knee brace': 'IfcMember', 'eave beam': 'IfcBeam', 'sill beam': 'IfcBeam', 'edge beam': 'IfcBeam', 'landing beam': 'IfcBeam'})
def pset(el, name, props):
    ps = api('pset.add_pset', f, product=el, name=name); api('pset.edit_pset', f, pset=ps, properties={k: v for k, v in props.items() if v is not None})
n_el = 0; all_els = []
for m in M:
    if m.get('nonstructural'): continue
    if m['group'] == 'SS':                               # spiral: DAE mesh as triangulated solid
        V = S.get(m['mesh'])
        if V is None: continue
        P = V.reshape(-1, 3); uq, inv = np.unique(np.round(P, 5), axis=0, return_inverse=True)
        tri = inv.reshape(-1, 3) + 1
        pl = f.createIfcCartesianPointList3D([list(map(float, p)) for p in uq])
        fs = f.createIfcTriangulatedFaceSet(pl, None, True, [list(map(int, t)) for t in tri], None)
        rep = f.createIfcShapeRepresentation(body, 'Body', 'Tessellation', [fs])
        el = api('root.create_entity', f, ifc_class='IfcPlate' if m['role'] != 'riser' else 'IfcMember', name=f"{m['pos']} {m['role']}")
        el.ObjectPlacement = placement([0, 0, 0], [0, 0, 1], [1, 0, 0]); el.Representation = f.createIfcProductDefinitionShape(None, None, [rep])
        el.Tag = m['pos']; api('spatial.assign_container', f, relating_structure=ST['1F +0.59'], products=[el])
        api('material.assign_material', f, products=[el], material=material('SS400'))
        pset(el, 'S2000_Steel', dict(Mark=m['pos'], AssemblyMark='SPIRAL', Profile=m['profile'], Grade='SS400', Weight_kg=float(m['kg']),
                                     Utilisation=float(m['util']) if m.get('util') is not None else None, Source=m['source'], Assumed=bool(m['assumed'])))
        all_els.append(el); n_el += 1; continue
    if m['role'] == 'deck':
        el = api('root.create_entity', f, ifc_class='IfcSlab', name='DK1 composite deck 0.9 + RC 100')
        prof = f.createIfcRectangleProfileDef('AREA', 'deck', f.createIfcAxis2Placement2D(pt([0, 0]), None), 31.1, 6.2)
        sol = f.createIfcExtrudedAreaSolid(prof, f.createIfcAxis2Placement3D(pt([13.65, 3.1, 3.59]), None, None), dr([0, 0, 1]), 0.10)
        el.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'SweptSolid', [sol])])
        el.ObjectPlacement = placement([0, 0, 0], [0, 0, 1], [1, 0, 0]); api('spatial.assign_container', f, relating_structure=ST['2F +3.69'], products=[el]); continue
    if m['role'] == 'gusset' or (m['profile'].startswith('PL') and not m.get('wdir')): continue        # gussets/gutter go with connection plates
    for p in m['pieces']:
        a, b = np.array(p['a']), np.array(p['b']); L = float(np.linalg.norm(b - a))
        if L < 1e-3: continue
        d = (b - a) / L; v = web_dir(m, d); xr = np.cross(v, d); xr /= np.linalg.norm(xr)
        prof = profile(m['profile'])
        if p.get('cuts'):                     # mitred ends: extrude long, clip with half spaces at the cut planes (local coordinates)
            ext = 0.4; a = a - d * ext; L = L + 2 * ext
            sol = f.createIfcExtrudedAreaSolid(prof, None, dr([0, 0, 1]), L)
            Rm = np.array([xr, np.cross(d, xr), d])            # rows: local x, y, z in world
            for cp, cn in p['cuts']:
                lp = Rm @ (np.array(cp) - a); ln = Rm @ np.array(cn); ref = np.cross(ln, [0, 0, 1.0]) if abs(ln[2]) < 0.9 else np.cross(ln, [1.0, 0, 0])
                hs = f.createIfcHalfSpaceSolid(f.createIfcPlane(f.createIfcAxis2Placement3D(pt(lp), dr(ln / np.linalg.norm(ln)), dr(ref / np.linalg.norm(ref)))), False)
                sol = f.createIfcBooleanClippingResult('DIFFERENCE', sol, hs)
        else: sol = f.createIfcExtrudedAreaSolid(prof, None, dr([0, 0, 1]), L)
        cls = CLS.get(m['role'], 'IfcMember')
        el = api('root.create_entity', f, ifc_class=cls, name=f"{p['assembly_mark']} / {p['part']} {m['profile']}")
        el.ObjectPlacement = placement(a, d, xr)
        el.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'Clipping' if p.get('cuts') else 'SweptSolid', [sol])])
        el.Tag = p['part']
        api('spatial.assign_container', f, relating_structure=storey((a[2] + b[2]) / 2), products=[el])
        api('material.assign_material', f, products=[el], material=material('SS400' if m['profile'].startswith('H') else 'STKR400'))
        s = sec(m['profile'])
        pset(el, 'S2000_Steel', dict(Mark=m['pos'], AssemblyMark=p['assembly_mark'], PartMark=p['part'], Profile=m['profile'], Grade='SS400' if m['profile'].startswith('H') else 'STKR400',
                                     CutLength_mm=round(p['cutL'] * 1000), Weight_kg=round(s['kgm'] * p['cutL'], 1), Ends=p['ends'], ShopSplices=int(p.get('shop_splices', 0)),
                                     Utilisation=float(m['util']) if m.get('util') is not None else None, Governing=m.get('gov'), Combination=m.get('combo'),
                                     Grid=m['grid'], Source=m['source'], Assumed=bool(m['assumed']), Paint='Sa2.5 + zinc epoxy 75 + MIO 100 + PU 50 um'))
        all_els.append(el); n_el += 1
# connections
n_pl = n_b = 0
for i in C['instances']:
    kids = []
    for p in i['parts']:
        if p['kind'] == 'plate':
            prof = f.createIfcRectangleProfileDef('AREA', p['mark'], None, p['w'] / 1000, p['h'] / 1000)
            n = np.array(p['n']); c = np.array(p['c']) - n * p['t'] / 2000
            sol = f.createIfcExtrudedAreaSolid(prof, None, dr([0, 0, 1]), p['t'] / 1000)
            el = api('root.create_entity', f, ifc_class='IfcPlate', name=f"{i['id']} {p['mark']} PL{p['t']}x{p['w']}x{p['h']}")
            el.ObjectPlacement = placement(c, n, p['u']); n_pl += 1
            el.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'SweptSolid', [sol])])
            pset(el, 'S2000_Steel', dict(Connection=i['id'], Type=i['type'], Weight_kg=p['kg'], Grade='SS400'))
        elif p['kind'] == 'bolt':
            ax = np.array(p['axis']); c = np.array(p['c']) - ax * p['L'] / 2000
            prof = f.createIfcCircleProfileDef('AREA', p['mark'], None, p['d'] / 2000)
            sol = f.createIfcExtrudedAreaSolid(prof, None, dr([0, 0, 1]), p['L'] / 1000)
            ref = np.cross(ax, [0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0])
            el = api('root.create_entity', f, ifc_class='IfcMechanicalFastener', name=f"{i['id']} {p['mark']}")
            el.PredefinedType = 'ANCHORBOLT' if p['L'] >= 150 else 'BOLT'; el.NominalDiameter = p['d'] / 1000; el.NominalLength = p['L'] / 1000
            el.ObjectPlacement = placement(c, ax, ref / np.linalg.norm(ref)); n_b += 1
            el.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'SweptSolid', [sol])])
            pset(el, 'S2000_Bolt', dict(Connection=i['id'], Grade=p['grade'], Size=p['mark']))
        else: continue
        kids.append(el)
    if not kids: continue
    asm = api('root.create_entity', f, ifc_class='IfcElementAssembly', name=f"{i['id']} {C['types'][i['type']]['title'][:60]}")
    asm.ObjectPlacement = placement(i['at'], [0, 0, 1], [1, 0, 0]); asm.PredefinedType = 'USERDEFINED'; asm.ObjectType = 'Steel connection'
    api('spatial.assign_container', f, relating_structure=storey(i['at'][2]), products=[asm])
    api('aggregate.assign_object', f, relating_object=asm, products=kids)
    pset(asm, 'S2000_Connection', dict(Type=i['type'], Utilisation=float(C['types'][i['type']]['util']), Bolts=int(i['n_bolts']), Weld_mm=float(i['weld_mm']), PlatesWeight_kg=float(i['kg_plates'])))
if os.environ.get('S2K_OPT') == 'C' and os.path.exists(os.path.join(SD, 'model', 'rc.json')):      # option C: RC foundations in the same file
    sys.path.insert(0, os.path.join(SD, 'tools')); import rc_ifc
    n_rc = rc_ifc.add(f, api, body, ST, bld, pset, placement, pt, dr, json.load(open(os.path.join(SD, 'model', 'rc.json')))); print('IFC RC elements', n_rc)
path = os.path.join(OUT, 'S2000_HQ_steel.ifc'); f.write(path)
print('IFC', path, 'members', n_el, 'plates', n_pl, 'bolts', n_b, f'{os.path.getsize(path) / 1e6:.1f} MB')
