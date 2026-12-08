"""DXF export (ezdxf, metres): structure/out/S2000_HQ_steel_GA.dxf (plan + 4 bar elevations + common roof section, layers per
member type, grids, marks) and S2000_HQ_steel_3D.dxf (3D centrelines + connection plates as 3DFACE boxes)."""
import os, sys, json
import numpy as np, ezdxf
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); M = [m for m in D['members'] if not m.get('nonstructural') and m['role'] != 'deck']
C = json.load(open(os.path.join(SD, 'model', 'connections.json')))
GX, GY = D['grids']['x'], D['grids']['y']
LAY = {'column': ('S-COLUMN', 1), 'post': ('S-TRUSS-POST', 5), 'chord': ('S-TRUSS-CHORD', 5), 'diagonal': ('S-TRUSS-DIAG', 4), 'cross beam': ('S-BEAM', 3),
       'joist': ('S-JOIST', 8), 'girder': ('S-BEAM', 3), 'beam': ('S-BEAM', 3), 'eave beam': ('S-BEAM', 3), 'rafter': ('S-RAFTER', 30), 'purlin': ('S-PURLIN', 8),
       'brace': ('S-BRACE', 6), 'bracket': ('S-BEAM', 3), 'edge beam': ('S-BEAM', 3), 'sill beam': ('S-BEAM', 3), 'trimmer': ('S-PURLIN', 8), 'gutter': ('S-MISC', 9),
       'spine': ('S-STAIR', 210), 'landing beam': ('S-STAIR', 210), 'landing plate': ('S-STAIR', 210), 'tread': ('S-STAIR', 210), 'stringer': ('S-STAIR', 210),
       'riser': ('S-STAIR', 210), 'landing': ('S-STAIR', 210), 'gusset': ('S-CONN-PLATE', 40), 'cantilever beam': ('S-BEAM', 3), 'knee brace': ('S-BRACE', 6)}
def doc():
    d = ezdxf.new('R2018', setup=True); d.units = ezdxf.units.M
    for n, c in set(LAY.values()) | {('S-GRID', 252), ('S-TEXT', 7), ('S-CONN-PLATE', 40), ('S-BOLT', 1), ('S-DIM', 7), ('S-ASSUMED', 2)}:
        if n not in d.layers: d.layers.add(n, color=c)
    d.layers.get('S-GRID').dxf.linetype = 'DASHDOT'
    return d
def wdir(m, d):
    if abs(d[2]) > 0.95: return np.array([1.0, 0, 0])
    v = np.array([0, 0, 1.0]) - d * d[2]; return v / np.linalg.norm(v)
# ---------------------------------------------------------------- GA 2D
d = doc(); ms = d.modelspace()
def view(off, proj, sel, title, grid_axes):
    ox, oy = off
    P = lambda p: (ox + p[proj[0]], oy + p[proj[1]])
    for m in M:
        if not sel(m): continue
        ly = LAY.get(m['role'], ('S-MISC', 9))[0]
        for pc in m.get('pieces', [dict(a=m['a'], b=m['b'])]):
            a, b = np.array(pc['a']), np.array(pc['b'])
            if m['group'] == 'SS': a, b = np.array(m['a']), np.array(m['b'])
            ms.add_line(P(a), P(b), dxfattribs=dict(layer=ly if not m['assumed'] else ly, color=2 if m['assumed'] else 256))
            if not m['profile'].startswith(('PL', 'DECK')) and m['group'] != 'SS':
                s = sec(m['profile']); dd = (b - a) / max(np.linalg.norm(b - a), 1e-9)
                d2 = np.array([dd[proj[0]], dd[proj[1]]])
                if np.linalg.norm(d2) > 0.2:              # outline of the member in this view
                    d2 /= np.linalg.norm(d2); n2 = np.array([-d2[1], d2[0]])
                    hw = (s['B'] if proj == (0, 1) else s['H']) / 2000
                    p0, p1 = np.array(P(a)), np.array(P(b))
                    ms.add_lwpolyline([tuple(p0 + n2 * hw), tuple(p1 + n2 * hw), tuple(p1 - n2 * hw), tuple(p0 - n2 * hw)], close=True, dxfattribs=dict(layer=ly))
                else:                                     # section cut (column in plan)
                    p0 = np.array(P(a)); hb, hh = s['B'] / 2000, s['H'] / 2000
                    ms.add_lwpolyline([tuple(p0 + q) for q in ((-hb, -hh), (hb, -hh), (hb, hh), (-hb, hh))], close=True, dxfattribs=dict(layer=ly))
        mid = (np.array(m['a']) + np.array(m['b'])) / 2
        if m['role'] in ('column', 'post', 'diagonal', 'chord', 'cross beam', 'girder', 'eave beam', 'rafter', 'bracket', 'beam', 'spine'):
            ms.add_text(f"{m['pos']} {m['profile']}", height=0.08, dxfattribs=dict(layer='S-TEXT')).set_placement(P(mid))
    for ax, vals in grid_axes:
        for g, v in vals.items():
            if ax == 'v': ms.add_line((ox + v, oy - 1), (ox + v, oy + 9 if proj[1] == 2 else oy + 35), dxfattribs=dict(layer='S-GRID')); ms.add_circle((ox + v, oy - 1.4), 0.35, dxfattribs=dict(layer='S-GRID')); ms.add_text(g, height=0.3, dxfattribs=dict(layer='S-GRID')).set_placement((ox + v, oy - 1.4), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
            else: ms.add_line((ox - 8, oy + v), (ox + 36, oy + v), dxfattribs=dict(layer='S-GRID')); ms.add_circle((ox - 8.4, oy + v), 0.35, dxfattribs=dict(layer='S-GRID')); ms.add_text(g, height=0.3, dxfattribs=dict(layer='S-GRID')).set_placement((ox - 8.4, oy + v), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    ms.add_text(title, height=0.5, dxfattribs=dict(layer='S-TEXT')).set_placement((ox - 8, oy - 3))
view((0, 0), (0, 1), lambda m: True, 'GA PLAN - ALL STEEL (plan projection)', [('v', GX), ('h', GY)])
view((0, -20), (0, 2), lambda m: m['group'] in ('BAR', 'SS') and m['a'][1] < 0.5 and m['b'][1] < 0.5, 'ELEVATION GRID A (front)', [('v', GX)])
view((0, -35), (0, 2), lambda m: m['group'] == 'BAR' and m['a'][1] > 5.5 and m['b'][1] > 5.5 and m['role'] != 'bracket', 'ELEVATION GRID B (back)', [('v', GX)])
view((45, -20), (1, 2), lambda m: m['group'] == 'BAR' and abs(m['a'][0] + 1.75) < 0.2 and abs(m['b'][0] + 1.75) < 0.2, 'END ELEVATION GRID 1', [])
view((60, -20), (1, 2), lambda m: m['group'] == 'BAR' and abs(m['a'][0] - 29.05) < 0.2 and abs(m['b'][0] - 29.05) < 0.2, 'END ELEVATION GRID 12', [])
view((45, -35), (1, 2), lambda m: m['group'] in ('CR', 'MS') and m['a'][0] < 10.1 and m['b'][0] < 10.1, 'COMMON ROOF SIDE ELEVATION GRID 5', [])
# anchor bolt plan layer
for i in C['instances']:
    if i['type'] in ('BP1', 'BP2', 'BP3', 'PB1', 'SS1', 'MS1'):
        for p in i['parts']:
            if p['kind'] == 'bolt': ms.add_circle((p['c'][0], p['c'][1]), p['d'] / 2000, dxfattribs=dict(layer='S-BOLT'))
            if p['kind'] == 'plate' and abs(p['n'][2]) > 0.9:
                c, u, v = np.array(p['c']), np.array(p['u']), np.array(p['v'])
                pts = [c + u * sx * p['w'] / 2000 + v * sy * p['h'] / 2000 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                ms.add_lwpolyline([(q[0], q[1]) for q in pts], close=True, dxfattribs=dict(layer='S-CONN-PLATE'))
out = os.path.join(SD, 'out'); d.saveas(os.path.join(out, 'S2000_HQ_steel_GA.dxf'))
# ---------------------------------------------------------------- 3D
d3 = doc(); m3 = d3.modelspace()
for m in M:
    ly = LAY.get(m['role'], ('S-MISC', 9))[0]
    for pc in m.get('pieces', []):
        m3.add_line(tuple(pc['a']), tuple(pc['b']), dxfattribs=dict(layer=ly))
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] != 'plate': continue
        c, u, v, n = map(np.array, (p['c'], p['u'], p['v'], p['n'])); w, h, t = p['w'] / 2000, p['h'] / 2000, p['t'] / 2000
        V = [c + u * sx * w + v * sy * h + n * sz * t for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            m3.add_3dface([tuple(V[k]) for k in f], dxfattribs=dict(layer='S-CONN-PLATE'))
d3.saveas(os.path.join(out, 'S2000_HQ_steel_3D.dxf'))
for f in ('S2000_HQ_steel_GA.dxf', 'S2000_HQ_steel_3D.dxf'):
    dd = ezdxf.readfile(os.path.join(out, f)); a = ezdxf.audit if False else dd.audit()
    print(f, 'entities', len(dd.modelspace()), 'audit errors', len(a.errors), f'{os.path.getsize(os.path.join(out, f)) / 1e6:.1f} MB')
