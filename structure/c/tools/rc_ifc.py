"""Option C: RC foundations into the steel IFC4 (called from structure/tools/ifc_export.py when S2K_OPT=C).
IfcPile (precast, driven), IfcFooting (pile caps PILE_CAP, pads PAD_FOOTING, ground beams STRIP_FOOTING), IfcWall for the blade piers,
IfcColumn for the pedestals, IfcReinforcingBar for every bar set (one swept-disk polyline per bar, shape from the BBS)."""
import numpy as np


def add(f, api, body, ST, bld, pset, placement, pt, dr, RC):
    n = 0
    found = api('root.create_entity', f, ifc_class='IfcBuildingStorey', name='Foundation -0.30')
    found.Elevation = -0.30
    api('aggregate.assign_object', f, relating_object=bld, products=[found])
    conc = api('material.add_material', f, name='Concrete fc 240 ksc (cylinder)', category='concrete')
    steel = api('material.add_material', f, name='SD40 / SR24 reinforcement', category='steel')
    pile_m = api('material.add_material', f, name='Precast prestressed concrete pile', category='concrete')

    def box(cls, name, c, L, W, H, ptype=None, mat=conc, props=None, ax=(1, 0, 0)):
        nonlocal n
        prof = f.createIfcRectangleProfileDef('AREA', name, None, float(L), float(W))
        sol = f.createIfcExtrudedAreaSolid(prof, None, dr([0, 0, 1]), float(H))
        el = api('root.create_entity', f, ifc_class=cls, name=name)
        if ptype: el.PredefinedType = ptype
        el.ObjectPlacement = placement([c[0], c[1], c[2] - H / 2], [0, 0, 1], list(ax))
        el.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'SweptSolid', [sol])])
        api('spatial.assign_container', f, relating_structure=found, products=[el])
        api('material.assign_material', f, products=[el], material=mat)
        if props: pset(el, 'S2000_RC', props)
        n += 1
        return el

    def bar(host, mark, d, pts):
        nonlocal n
        poly = f.createIfcPolyline([pt(p) for p in pts])
        sol = f.createIfcSweptDiskSolid(poly, d / 2000.0, None, None, None)
        el = api('root.create_entity', f, ifc_class='IfcReinforcingBar', name=mark)
        el.NominalDiameter = d / 1000.0; el.SteelGrade = 'SR24' if d < 12 else 'SD40'
        el.ObjectPlacement = placement([0, 0, 0], [0, 0, 1], [1, 0, 0])
        el.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'AdvancedSweptSolid', [sol])])
        api('spatial.assign_container', f, relating_structure=found, products=[el])
        api('material.assign_material', f, products=[el], material=steel)
        n += 1
        return el

    for c in RC['caps']:
        top = c['top']; h = c['h']
        el = box('IfcFooting', f"{c['mark']} pile cap {c['type']}", [c['x'], c['y'], top - h / 2], c['Lx'], c['Ly'], h, 'PILE_CAP',
                 props=dict(Mark=c['mark'], Type=c['type'], Support=c['sup'], Piles=c['n'], Thickness_m=h, Concrete_m3=round(c['Lx'] * c['Ly'] * h, 3),
                            MaxPileLoad_kN=c['q_service_max'], PileUtil=c['util_pile'], Assumed=True))
        cov = RC['basis']['cover']['cap']
        for b in c['bars']:
            zb = top - h + cov + (b['d'] / 2000 if b['dir'] == 'x' else b['d'] / 1000 * 1.5) if b['pos'].startswith('bottom') else top - cov - 0.012
            ln = b['B'] if b['shape'] == '21' else b['L']
            for i in range(b['n']):
                o = (i - (b['n'] - 1) / 2) * b['s'] if b['n'] > 1 else 0
                if b['dir'] == 'x':
                    x0, x1, y = c['x'] - ln / 2, c['x'] + ln / 2, c['y'] + o
                    P = [[x0, y, zb], [x1, y, zb]]
                    if b['shape'] == '21': P = [[x0, y, zb + b['A']], [x0, y, zb], [x1, y, zb], [x1, y, zb + b['A']]]
                else:
                    y0, y1, x = c['y'] - ln / 2, c['y'] + ln / 2, c['x'] + o
                    P = [[x, y0, zb], [x, y1, zb]]
                    if b['shape'] == '21': P = [[x, y0, zb + b['A']], [x, y0, zb], [x, y1, zb], [x, y1, zb + b['A']]]
                bar(el, f"{c['mark']}-{b['mark']} {('RB' if b['d'] < 12 else 'DB')}{b['d']}", b['d'], P)
    for p in RC['piles']:
        L = p['L']
        prof = f.createIfcRectangleProfileDef('AREA', 'I-0.26', None, 0.26, 0.26)
        sol = f.createIfcExtrudedAreaSolid(prof, None, dr([0, 0, 1]), float(L))
        el = api('root.create_entity', f, ifc_class='IfcPile', name=f"pile {p['id']}")
        el.PredefinedType = 'DRIVEN'; el.ConstructionType = 'PRECAST_CONCRETE'
        el.ObjectPlacement = placement([p['x'], p['y'], p['cutoff'] - L], [0, 0, 1], [1, 0, 0])
        el.Representation = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(body, 'Body', 'SweptSolid', [sol])])
        api('spatial.assign_container', f, relating_structure=found, products=[el]); api('material.assign_material', f, products=[el], material=pile_m)
        pset(el, 'S2000_RC', dict(Mark=p['id'], Cap=p['cap'], Length_m=L, CutOff=p['cutoff'], SafeLoad_kN=RC['basis']['pile']['Pa'], Assumed=True)); n += 1
    for p in RC['piers']:
        H = p['z1'] - p['z0']
        el = box('IfcWall', f"{p['mark']} RC blade pier 300x2110", [p['x'], 1.055, (p['z0'] + p['z1']) / 2], 0.30, 2.11, H, None,
                 props=dict(Mark=p['mark'], Pu_kN=p['Pu'], Mu_in_kNm=p['Mu_in'], Util_PM=max(p['u_PM_in'], p['u_PM_out']), Assumed=True))
        cov = RC['basis']['cover']['pier']
        for b in p['bars']:
            if b['mark'] in ('V1', 'V2'):
                ys = ([cov + 0.03, cov + 0.09, 2.11 - cov - 0.09, 2.11 - cov - 0.03] if b['mark'] == 'V1' else list(np.linspace(cov + 0.2, 2.11 - cov - 0.2, b['n'] // 2)))
                for y in ys:
                    for xo in (-0.30 / 2 + cov + 0.01, 0.30 / 2 - cov - 0.01):
                        z0 = p['z0'] - 0.0; P = [[p['x'] + xo + 0.25 * np.sign(xo), y, z0 - 0.55], [p['x'] + xo, y, z0 - 0.55], [p['x'] + xo, y, p['z1'] - 0.05]]
                        bar(el, f"{p['mark']}-{b['mark']}", b['d'], P)
            elif b['mark'] == 'H1':
                for k in range(b['n']):
                    z = p['z0'] + 0.10 + k * b['s']; x0, x1 = p['x'] - 0.15 + cov, p['x'] + 0.15 - cov
                    P = [[x0, cov + 0.10, z + 0.012], [x0, cov, z + 0.012], [x1, cov, z], [x1, 2.11 - cov, z], [x0, 2.11 - cov, z], [x0, cov + 0.02, z]]   # lapped, not a closed curve (OCC sweep)
                    bar(el, f"{p['mark']}-H1", b['d'], P)
    for p in RC['pedestals']:
        H = p['z1'] - p['z0']
        el = box('IfcColumn', f"{p['mark']} pedestal {p['w']}", [p['x'], p['y'], (p['z0'] + p['z1']) / 2], p['w'], p['w'], H, None,
                 props=dict(Mark=p['mark'], Type=p.get('type'), Pu_kN=p['Pu'], Util=p['u'], Assumed=True))
        cov = RC['basis']['cover']['ped']; w = p['w'] / 2 - cov - 0.012
        v = p['bars'][0]; nb = v['n']
        pos = [(-w, -w), (w, -w), (w, w), (-w, w)] + ([(0, -w), (w, 0), (0, w), (-w, 0)] if nb == 8 else [])
        for dx, dy in pos:
            bar(el, f"{p['mark']}-V", v['d'], [[p['x'] + dx, p['y'] + dy, p['z0'] - 0.40], [p['x'] + dx, p['y'] + dy, p['z1'] - 0.05]])
    for g in RC['ground_beams']:
        a, b = np.array(g['a']), np.array(g['b']); dv = (b - a) / np.linalg.norm(b - a); mid = (a + b) / 2
        box('IfcFooting', f"{g['mark']} ground beam 300x600", [mid[0], mid[1], g['top'] - g['h'] / 2], g['L_clear'], g['bw'], g['h'], 'STRIP_FOOTING',
            props=dict(Mark=g['mark'], Bars=g['bars'][0]['pos'] + ' / ' + g['bars'][1]['pos'], Util=max(g['u_flex'], g['u_shear']), Assumed=True), ax=(dv[0], dv[1], 0))
    for p in RC['pads']:
        box('IfcFooting', f"{p['mark']} pad {p['B']}", [p['x'], p['y'], p['top'] - p['h'] / 2], p['B'], p['B'], p['h'], 'PAD_FOOTING', props=dict(Mark=p['mark'], Support=p['sup'], Assumed=True))
    return n
