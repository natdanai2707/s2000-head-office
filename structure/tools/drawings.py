"""A3 shop drawings (PDF + PNG per sheet) generated from members.json / connections.json / assemblies.json.
Every view is at a true scale on A3 (420 x 297 mm). Writes structure/drawings/S2000_HQ_steel_shop_drawings.pdf and S-xxx.png."""
import os, sys, json, math, collections, datetime
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Polygon, Rectangle, Circle
from scipy.spatial import ConvexHull
sys.path.insert(0, os.path.dirname(__file__))
from sections import sec
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
OPTC = os.environ.get('S2K_OPT') == 'C'
D = json.load(open(os.path.join(SD, 'model', 'members.json'))); MALL = D['members']
M = [m for m in MALL if not m.get('nonstructural') and m['role'] != 'deck']
C = json.load(open(os.path.join(SD, 'model', 'connections.json')))
A = json.load(open(os.path.join(SD, 'model', 'assemblies.json')))
RS = json.load(open(os.path.join(SD, 'calc', 'results.json')))
BOM = json.load(open(os.path.join(SD, 'out', 'bom_summary.json')))
GX, GY = D['grids']['x'], D['grids']['y']
PIERX = [p[0] for p in D.get('supports', {}).get('piers', [])] or [4.05, 23.25]
OUT = os.path.join(SD, 'drawings'); os.makedirs(OUT, exist_ok=True)
MM = 1 / 25.4; W, H = 420, 297
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 6, 'figure.max_open_warning': 0})
DATE = '08/12/2026' if os.environ.get('S2K_OPT') == 'C' else '01/12/2026'; SHEETS = []
COL = dict(BAR='#1f3f75', CR='#9a3412', CP='#166534', SS='#5b21b6', SP='#5b21b6', MS='#86198f', CONN='#b45309')

# ------------------------------------------------------------------ sheet + viewport helpers
def sheet(no, title, scale_txt):
    fig = plt.figure(figsize=(W * MM, H * MM))
    bg = fig.add_axes([0, 0, 1, 1]); bg.set_xlim(0, W); bg.set_ylim(0, H); bg.axis('off')
    bg.add_patch(Rectangle((10, 10), W - 20, H - 20, fill=False, lw=0.8))
    tb = [(W - 190, 10, 180, 28)]
    bg.add_patch(Rectangle((W - 190, 10), 180, 28, fill=False, lw=0.6))
    for x in (W - 190 + 60, W - 52): bg.plot([x, x], [10, 38], 'k-', lw=0.4)
    bg.plot([W - 190, W - 10], [24, 24], 'k-', lw=0.4)
    bg.text(W - 188, 34, 'S-2000 HEAD OFFICE, HAT YAI', fontsize=7, weight='bold'); bg.text(W - 188, 29, ('Option C (latest) · steel BIM LOD 400' if OPTC else 'Studio US PRELIM 3 · Phase 3 steel BIM LOD 400'), fontsize=5)
    import textwrap
    bg.text(W - 188, 19.5, '\n'.join(textwrap.wrap(title, 36)), fontsize=6.0 if len(title) > 36 else 7.0, weight='bold', va='center'); bg.text(W - 188, 13, f'scale {scale_txt} on A3 · units mm, levels m', fontsize=5)
    bg.text(W - 128, 34, 'S-2000 Steel Fabricated Co.', fontsize=5.5); bg.text(W - 128, 30, 'steel contractor / shop drawings', fontsize=4.5)
    bg.text(W - 128, 19, f'date {DATE}  rev D', fontsize=5.5); bg.text(W - 128, 14, 'generated: structure/tools/drawings.py', fontsize=4.2)
    bg.text(W - 31, 31, no, fontsize=13, weight='bold', ha='center', va='center'); bg.text(W - 31, 17, 'FOR APPROVAL\nnot for construction until\nsigned by licensed engineer', fontsize=4.5, ha='center', va='center', color='#b91c1c')
    SHEETS.append((no, title, fig)); return fig, bg
def vp(fig, x, y, scale, xlim, ylim, title=None, frame=False):
    w = (xlim[1] - xlim[0]) * 1000 / scale; h = (ylim[1] - ylim[0]) * 1000 / scale
    if x + w > W - 9 or y + h > H - 14 or x < 10 or y < 10: print(f'WARNING viewport outside border: {title} x {x:.0f}+{w:.0f} y {y:.0f}+{h:.0f}')
    ax = fig.add_axes([x / W, y / H, w / W, h / H]); ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.axis('off')
    if frame: ax.add_patch(Rectangle((xlim[0], ylim[0]), xlim[1] - xlim[0], ylim[1] - ylim[0], fill=False, lw=0.3, ls=':'))
    if title: fig.axes[0].text(x, y + h + 3, title, fontsize=7, weight='bold'); fig.axes[0].plot([x, x + min(w, 4 * len(title) * 0.9 + 10)], [y + h + 2, y + h + 2], 'k-', lw=0.5)
    ax._scale = scale; return ax
def dim(ax, p, q, off, txt=None, fs=5, vertical=None):
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d)
    if L < 1e-6: return
    u = d / L; n = np.array([-u[1], u[0]]) * off
    a, b = p + n, q + n
    ax.annotate('', a, b, arrowprops=dict(arrowstyle='<|-|>', lw=0.35, color='k', mutation_scale=4), annotation_clip=False)
    ax.plot([p[0], a[0] + n[0] * 0.15], [p[1], a[1] + n[1] * 0.15], 'k-', lw=0.2); ax.plot([q[0], b[0] + n[0] * 0.15], [q[1], b[1] + n[1] * 0.15], 'k-', lw=0.2)
    ang = math.degrees(math.atan2(u[1], u[0]))
    if ang > 90 or ang < -90: ang += 180
    m = (a + b) / 2 + n / max(np.linalg.norm(n), 1e-9) * 0.0
    ax.text(m[0], m[1], txt if txt is not None else f'{L * 1000:.0f}', fontsize=fs, ha='center', va='bottom', rotation=ang, rotation_mode='anchor', clip_on=False)
def gridline(ax, val, axis, lo, hi, label, r=0.35):
    if axis == 'x':
        ax.plot([val, val], [lo, hi], color='#888', lw=0.3, ls=(0, (8, 2, 1, 2))); ax.add_patch(Circle((val, hi + r), r, fill=False, lw=0.4)); ax.text(val, hi + r, label, ha='center', va='center', fontsize=5.5)
    else:
        ax.plot([lo, hi], [val, val], color='#888', lw=0.3, ls=(0, (8, 2, 1, 2))); ax.add_patch(Circle((lo - r, val), r, fill=False, lw=0.4)); ax.text(lo - r, val, label, ha='center', va='center', fontsize=5.5)
def note(bg, x, y, lines, fs=5.2, title=None, w=None):
    if title: bg.text(x, y, title, fontsize=6.5, weight='bold'); y -= 4.5
    for l in lines: bg.text(x, y, l, fontsize=fs, va='top'); y -= fs * 0.55 + 0.9
    return y
def table(bg, x, y, cols, rows, widths, fs=4.8, rh=3.6, head='#1f2937'):
    tw = sum(widths)
    bg.add_patch(Rectangle((x, y - rh), tw, rh, color=head))
    cx = x
    for c, w in zip(cols, widths): bg.text(cx + 1, y - rh / 2, c, color='white', fontsize=fs, va='center', weight='bold'); cx += w
    for i, r in enumerate(rows):
        yy = y - rh * (i + 2)
        if i % 2: bg.add_patch(Rectangle((x, yy), tw, rh, color='#f1f5f9', lw=0))
        cx = x
        for c, w in zip(r, widths): bg.text(cx + 1, yy + rh / 2, str(c), fontsize=fs, va='center', clip_on=True); cx += w
    bg.add_patch(Rectangle((x, y - rh * (len(rows) + 1)), tw, rh * (len(rows) + 1), fill=False, lw=0.4))
    return y - rh * (len(rows) + 1)

# ------------------------------------------------------------------ 3D -> 2D member outlines
def wdir(m, d):
    if abs(d[2]) > 0.95: return np.array([1.0, 0, 0])
    if m['group'] == 'BAR' and m['role'] == 'diagonal': v = np.cross(d, [0, 1, 0]); return v / np.linalg.norm(v)
    v = np.array([0, 0, 1.0]) - d * d[2]; return v / np.linalg.norm(v)
def box_pts(c, ax3, h):
    return np.array([c + ax3[0] * sx * h[0] + ax3[1] * sy * h[1] + ax3[2] * sz * h[2] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
def piece_box(m, p):
    a, b = np.array(p['a']), np.array(p['b']); L = np.linalg.norm(b - a); d = (b - a) / max(L, 1e-9)
    if m['profile'].startswith('PL') and m.get('wdir'): s = sec(m['profile'])   # H = thickness along wdir, B = plate depth
    elif m['profile'].startswith(('PL', 'DECK')): s = dict(H=100, B=100)
    else: s = sec(m['profile'])
    if m.get('wdir'):
        w = np.array(m['wdir'], float); w = w - d * (w @ d); w = w / max(np.linalg.norm(w), 1e-9)
    else: w = wdir(m, d)
    return (a + b) / 2, np.array([d, w, np.cross(d, w)]), np.array([L / 2, s['H'] / 2000, s['B'] / 2000])
PROJ = {'xz': (0, 2), 'xy': (0, 1), 'yz': (1, 2), 'zy': (1, 2)}
def draw_box(ax, pts, view, fc='white', ec='k', lw=0.4, z=2, ls='-'):
    i, j = PROJ[view]; P = pts[:, [i, j]]
    try: hull = ConvexHull(P); poly = P[hull.vertices]
    except Exception: return
    ax.add_patch(Polygon(poly, closed=True, fc=fc, ec=ec, lw=lw, zorder=z, ls=ls))
import pickle
SR = pickle.load(open(os.path.join(SD, 'work', 'steel_raw.pkl'), 'rb'))
from matplotlib.collections import PolyCollection
def draw_members(ax, view, sel, color=True, label=None, lw=0.35, fill=True, cl=False):
    for m in M:
        if not sel(m): continue
        if m['group'] == 'SS' and m['mark'] in ('SO', 'SI', 'ST'):
            V = SR.get(m['mesh']); i, j = PROJ[view]
            if V is not None: ax.add_collection(PolyCollection(V[..., [i, j]], fc=matplotlib.colors.to_rgba(COL['SS'], 0.25), ec='none'))
        for p in m['pieces']:
            if m['group'] == 'SS': continue
            c, a3, h = piece_box(m, p)
            col = COL.get(m['group'], 'k') if color else 'k'
            draw_box(ax, box_pts(c, a3, h), view, fc=(matplotlib.colors.to_rgba(col, 0.12) if fill else 'none'), ec=col, lw=lw, ls='--' if m['assumed'] else '-')
            if cl:
                i, j = PROJ[view]; ax.plot([p['a'][i], p['b'][i]], [p['a'][j], p['b'][j]], color=col, lw=0.15, ls=(0, (6, 2, 1, 2)))
            if label and label(m, p):
                i, j = PROJ[view]; ax.text(c[i], c[j], label(m, p), fontsize=4.2, ha='center', va='center', color=col, zorder=6, clip_on=True,
                                           bbox=dict(fc='white', ec='none', pad=0.15, alpha=0.85))
def draw_parts(ax, view, parts, lw=0.3):
    i, j = PROJ[view]
    for p in parts:
        if p['kind'] == 'plate':
            c, u, v, n = map(np.array, (p['c'], p['u'], p['v'], p['n']))
            draw_box(ax, box_pts(c, np.array([u, v, n]), np.array([p['w'] / 2000, p['h'] / 2000, p['t'] / 2000])), view, fc='#fde68a', ec='#92400e', lw=lw, z=4)
        elif p['kind'] == 'bolt':
            c, a = np.array(p['c']), np.array(p['axis']); L = p['L'] / 1000
            if abs(a[i]) + abs(a[j]) < 0.2: ax.add_patch(Circle((c[i], c[j]), p['d'] / 2000, fc='white', ec='#b91c1c', lw=0.3, zorder=5)); ax.plot(c[i], c[j], '+', color='#b91c1c', ms=1.5, mew=0.2, zorder=5)
            else:
                e = c + a * L / 2; s_ = c - a * L / 2; ax.plot([s_[i], e[i]], [s_[j], e[j]], color='#b91c1c', lw=max(0.3, p['d'] / 1000 * 72 / ax._scale * 0.03 * 1000 / 25.4), zorder=5, solid_capstyle='butt')
def sheets_index(): return [(n, t) for n, t, f in SHEETS]

# ======================================================================= S-000 COVER + NOTES
fig, bg = sheet('S-000', 'COVER, INDEX, GENERAL NOTES', 'NTS')
bg.text(20, 275, 'S-2000 HEAD OFFICE  ·  STEEL STRUCTURE  ·  SHOP DRAWINGS (LOD 400)', fontsize=13, weight='bold')
bg.text(20, 268, f'Total steel {BOM["total_kg"] / 1000:.1f} t (members {BOM["members_kg"] / 1000:.1f} t + connection plates {BOM["plates_kg"] / 1000:.1f} t) · {BOM["n_bolts"]} bolts / anchors · paint {BOM["paint_m2"]:.0f} m2 · welds {BOM["weld_m"]:.0f} m', fontsize=7.5)
y = note(bg, 20, 258, [
    '1. Geometry: SketchUp model S-2000_HEAD-OFFICE_OPA_25691125 exported as design/source/S2000_HQ_lite3.dae. Frame: x along the road (+x north, Hat Yai), y to the factory (+y west), z = 0 road.',
    '   1F +0.59, 2F +3.69, bar truss chords centre +3.39 / +6.99 (ring beams 300x400 in the DAE), common roof eave +6.79, ridge +7.48.',
    '2. Steel: SS400 (Fy 245 MPa) rolled H and plates; STKR400 / SSC400 hollow and cold-formed sections. Bolts ISO 8.8 (connections), 10.9 (chord splices), anchors SS400 / 4.6.',
    '   Welds E70XX, fillet sizes as shown, shop welds unless noted. AWS D1.1, tolerances EN 1090-2 EXC2.',
    '3. Design: AISC 360-16 LRFD. Loads: office 2.5 kPa, meeting room / stairs 4.0 kPa, floor DL+SDL 5.0 kPa, roof 0.6 + 0.5 kPa, wind DPT 1311-50 q 0.56 kPa (TF 1.2) [ASSUMED].',
    f'   Every member checked: max utilisation {max((m.get("util") or 0) for m in M):.2f}, all deflections within limits (calc: structure/calc/CALC_REPORT.pdf). Sections minimised (rev B, 1 Dec 2026):',
    '   hollow / cold-formed load-bearing members t >= 3.2 mm; front truss verticals one section, front diagonals one section; carports one column line + cantilever frames; portal knees.',
    '4. Paint: blast Sa 2.5, zinc-rich epoxy 75 um + epoxy MIO 100 um + PU 50 um. Colour: SketchUp steel 108/140/174 (bar, common roof, stairs); carports white.',
    '5. Members marked [ASSUMED] (dashed) are not in the architect\'s model but needed by the structure: back truss diagonals inside the back wall panels, joists, roof cross beams,',
    '   roof bracing, girder G1 in the plaster band, columns C3 and the 2 end columns EC at the factory end, annex brackets and tip posts, main stair landing post.',
    '6. Erection: 4 shop-welded truss panels TF1/TF2 (front) and TB1/TB2 (back), max 6.9 t, field splice at x 10.30 (slot bay, no diagonals). Fabrication in the S-2000 factory next door.',
    '   Members longer than 12 m stock get shop CJP butt splices (marked in the parts list). Bearing on pier 10/A slotted for +-20 C.',
    '7. RC piers, footings, pedestals and the wing structure are by others; base plate and bearing reactions on S-103.',
    '8. All dimensions in mm unless noted, levels in m. Do not scale; check against the DAE and site before fabrication.'], fs=5.6, title='GENERAL NOTES')
if OPTC:
    y = note(bg, 20, y - 4, [
        'OPTION C (8 Dec 2026): bar truss regridded to 13 posts / 12 bays of 2.567 m (P12 grid 1..13, x -1.75..29.05); lambda diagonals in the double bays;',
        '   RC blade piers 300x2110 at grids 3 and 11 (x 3.383 / 23.917): front cantilevers 5.13 m, span 20.53 m. Back plane open over the hall (x 9.9..17.4), C1 columns at 9.85 / 17.45.',
        '   U main stair (C-150 stringers, H-150 landing beams, RHS posts) and spiral stair (PIPE-216.3 centre column, PL helical stringer band, RHS tread carriers).',
        '   Carports trimmed: L frames from y 7.55 (new frame), R purlins from y 5.90. Office 2F live load 3.0 kPa, meeting room 4.0 kPa [ASSUMED].',
        '   Item 7 is superseded: RC piers, pile caps, pedestals and ground beams are designed in this package (structure/c, sheets RC-01..03).'], fs=5.6, title='OPTION C CHANGES')
SHEETNOTE = (bg, 20, y - 6)

# ======================================================================= S-101 GA PLAN
fig, bg = sheet('S-101', 'GA PLAN, ALL STEEL', '1:175')
ax = vp(fig, 25, 42, 175, (-7.5, 35), (-3.5, 34.2), 'GA PLAN  1:175 (plan projection of all levels)')
draw_members(ax, 'xy', lambda m: m['mark'] not in ('FJ', 'RJ', 'XR', 'PU', 'RB'), label=lambda m, p: m['mark'] if m['role'] in ('column',) else None)
draw_members(ax, 'xy', lambda m: m['mark'] in ('FJ', 'PU', 'XR', 'RB'), lw=0.15, fill=False)
for g, v in GX.items(): gridline(ax, v, 'x', -3.3, 33.6, g)
for g, v in GY.items(): gridline(ax, v, 'y', -7.3, 34.5, g)
xs = list(GX.values()); [dim(ax, (a, -2.6), (b, -2.6), 0) for a, b in zip(xs[:-1], xs[1:])]
ys = list(GY.values()); [dim(ax, (-6.4, a), (-6.4, b), 0) for a, b in zip(ys[:-1], ys[1:])]
for t, xy in ((('BAR TRUSS', (2.5, 4.6)), ('COMMON ROOF', (10.5, 27)), ('CARPORT L', (-6.0, 15.5)), ('CARPORT R', (28.0, 15.5)), ('SPIRAL', (-6.4, 7.2)), ('U STAIR', (12.0, 9.6))) if OPTC else
              (('BAR TRUSS', (2.5, 4.6)), ('COMMON ROOF', (10.5, 27)), ('CARPORT L', (-6.0, 12.5)), ('CARPORT R', (28.0, 12.5)), ('SPIRAL', (13.6, -2.2)), ('MAIN STAIR', (10.95, 13)))):
    ax.text(*xy, t, fontsize=5, weight='bold')
note(bg, 300, 280, ['Colours: blue bar truss, brown common roof, green carports, purple stairs.', 'Dashed = [ASSUMED] member (not in the DAE).', 'Thin = joists, purlins, roof bracing.',
                    'Column marks: C1/C2/C3 H-300/H-200, RC PIPE-165, KC RHS-200.', 'North (+x) = Hat Yai; road east (bottom).'], title='LEGEND')

# ======================================================================= S-102 BAR FLOOR + ROOF FRAMING
fig, bg = sheet('S-102', 'BAR 2F FLOOR FRAMING (+3.59) AND ROOF FRAMING (+7.19)', '1:100')
for k, (zsel, ttl, y0) in enumerate(((lambda z: z < 5, '2F FLOOR FRAMING TOS +3.59  1:100', 190), (lambda z: z > 5, 'ROOF FRAMING TOS +7.19  1:100', 95))):
    ax = vp(fig, 25, y0, 100, (-2.5, 30.0), (-0.6, 8.6), ttl)
    sel = lambda m, zs=zsel: m['group'] == 'BAR' and m['role'] in ('chord', 'cross beam', 'joist', 'brace', 'bracket', 'edge beam') and zs((m['a'][2] + m['b'][2]) / 2)
    draw_members(ax, 'xy', sel, label=lambda m, p: (f"{p['assembly_mark']}" if m['role'] in ('cross beam', 'bracket') else (m['mark'] if m['role'] in ('joist', 'brace') and p['a'][0] < 0 else None)))
    for g, v in GX.items(): gridline(ax, v, 'x', -0.4, 8.2, g, 0.3)
    for g in ('A', 'B'): gridline(ax, GY[g], 'y', -2.3, 29.8, g, 0.3)
    xs = [-1.90] + list(GX.values()) + [29.20]; [dim(ax, (a, -0.35), (b, -0.35), 0, fs=4.3) for a, b in zip(xs[:-1], xs[1:])]
    for y_ in (1.625, 3.10, 4.575): ax.text(30.0, y_, f'y {y_:.3f}', fontsize=4, va='center')
    if k == 0:
        ax.text(14.0, 7.5, 'deck: metal deck 0.9 mm + RC 100 mm topping to +3.69 (shear studs ø19 @ 300 on joists)', fontsize=4.5)
rows = []
for mk in ('RING', 'XB', 'FJ', 'AB', 'AE', 'XT', 'RJ', 'RB', 'C4', 'C12'):
    ms = [m for m in M if (m.get('dgroup') == mk)]
    if ms: rows.append([mk, ms[0]['profile'], len(ms), f"{max(m['util'] or 0 for m in ms):.2f}", ms[0]['note'][:48]])
table(bg, 300, 70, ['Mark', 'Section', 'Qty', 'u max', 'Note'], rows, [14, 30, 8, 10, 48][:4] + [0] if False else [12, 26, 8, 9, 50], fs=4.4)

# ======================================================================= S-103 ANCHOR / BASE PLAN + REACTIONS
fig, bg = sheet('S-103', 'ANCHOR BOLT AND BASE PLATE PLAN, SUPPORT REACTIONS', '1:175')
ax = vp(fig, 25, 42, 175, (-7.5, 35), (-3.5, 34.2), 'ANCHOR BOLT PLAN  1:175')
draw_members(ax, 'xy', lambda m: m['role'] in ('column',) or m['mark'] in ('MP',), label=lambda m, p: m['pos'])
bt = collections.Counter()
for i in C['instances']:
    if i['type'] in ('BP1', 'BP2', 'BP3', 'PB1', 'SS1', 'MS1'):
        draw_parts(ax, 'xy', [p for p in i['parts'] if p['kind'] == 'plate' and abs(p['n'][2]) > 0.9])
        ax.text(i['at'][0] + 0.35, i['at'][1] - 0.45, i['type'], fontsize=3.8, color='#92400e')
for g, v in GX.items(): gridline(ax, v, 'x', -3.3, 33.6, g)
for g, v in GY.items(): gridline(ax, v, 'y', -7.3, 34.5, g)
rows = []
for k, v in RS['reactions'].items():
    U = [c for c in v if c.startswith('U')]; S_ = [c for c in v if c.startswith('S1')]
    rows.append([k, f"{max(v[c][2] for c in U):.0f}", f"{min(v[c][2] for c in U):.0f}", f"{max(math.hypot(v[c][0], v[c][1]) for c in U):.0f}", f"{max(v[c][2] for c in S_):.0f}"])
rows += ([['EC end col.', '~45', '-', '4', '22'], ['KC carport col.', '~40', '-', '2', '28'], ['spiral column SC', f"{RS['extra']['spiral_C']['column_Nu_kN']:.0f}", '-', '3', '16'], ['U stair post MP', f"{RS['extra']['stair_C']['post_Pu_kN']:.0f}", '-', '2', '21']] if OPTC else
         [['EC end col.', '~45', '-', '4', '22'], ['KC carport col.', '~40', '-', '2', '28'], ['spiral feet', '66', '-', '5', '45'], ['main stair', '40', '-', '3', '28']])
y = table(bg, 300, 250, ['Support', 'Fz max ULS', 'Fz min ULS', 'H max ULS', 'Fz SLS'], rows, [26, 16, 16, 14, 14], fs=4.6)
bg.text(300, y - 4, 'kN, +z = compression on the support. Fixed bases: RC 10 kNm, KC 6 kNm (ULS).', fontsize=4.5)
note(bg, 300, y - 12, [f"BP1 {C['types']['BP1']['parts_txt']}", f"PB1 {C['types']['PB1']['parts_txt']}", f"BP2 {C['types']['BP2']['parts_txt']}", f"BP3 {C['types']['BP3']['parts_txt']}",
                       'Anchors set with template; grout 30 mm non-shrink (min 40 MPa).', ('Pier 11/A: slotted holes 26x80 in x, PTFE slide pad. Foundations: RC-01..03.' if OPTC else 'Pier 10/A: slotted holes 26x80 in x, PTFE slide pad.')], fs=4.6, title='BASES')

# ======================================================================= S-201 ELEVATIONS A, B
fig, bg = sheet('S-201', 'BAR ELEVATIONS GRID A (FRONT) AND GRID B (BACK)', '1:100')
for (sel, ttl, y0) in ((lambda m: m['group'] in ('BAR',) and m['a'][1] < 0.5 and m['b'][1] < 0.5, 'ELEVATION GRID A (road side, looking west)  1:100', 175),
                       (lambda m: m['group'] in ('BAR',) and m['a'][1] > 5.5 and m['b'][1] > 5.5 and m['mark'] not in ('AE', 'AP') or m['mark'] == 'C1', 'ELEVATION GRID B (factory side, looking east, drawn in +x)  1:100', 65)):
    ax = vp(fig, 25, y0, 100, (-2.6, 30.2), (-0.3, 8.4), ttl)
    draw_members(ax, 'xz', sel, label=lambda m, p: f"{m['pos']}" if m['role'] in ('post', 'diagonal') else None, cl=True)
    for g, v in GX.items(): gridline(ax, v, 'x', 0, 7.9, g, 0.3)
    for z, t in ((0.59, '1F +0.59'), (3.19, 'u/s chord +3.19'), (3.69, '2F +3.69'), (7.19, 'top +7.19')):
        ax.plot([-2.6, -2.0], [z, z], 'k-', lw=0.3); ax.text(-2.6, z + 0.05, t, fontsize=4.2)
    xs = list(GX.values()); [dim(ax, (a, 0.6), (b, 0.6), 0, fs=4.3) for a, b in zip(xs[:-1], xs[1:])]
    dim(ax, (30.0, 3.39), (30.0, 6.99), 0, '3600 c/l chords', fs=4.3)
    if 'GRID A' in ttl:
        for x in PIERX: ax.add_patch(Rectangle((x - 0.15, 0), 0.3, 3.19, fc='#d4d4d4', ec='k', lw=0.3)); ax.text(x + 0.2, 1.5, 'RC pier\n(RC-03)' if OPTC else 'RC pier\n(by others)', fontsize=4)
        ax.text(13.6, 1.4, 'field splice x 10.30 (SP1) in bay 5-6' if OPTC else 'field splice x 10.30 (SP1) in slot bay 5-6', fontsize=4.3, ha='center')
note(bg, 300, 50, ['Truss panels shop-welded: TF1, TF2, TB1, TB2 (see S-301..S-304).', 'Ring beams (chords + end cross beams, top and bottom) one section; tops +3.59 / +7.19.', 'H stubs under shallow chords at cross beam lines (EP1/EP2).'], title='NOTES')

# ======================================================================= S-202 END ELEVATIONS + SECTIONS
fig, bg = sheet('S-202', 'BAR END FRAMES, CROSS SECTION, ANNEX', '1:75')
for k, (xg, ttl) in enumerate(((-1.75, 'END FRAME GRID 1  1:75'), (29.05, 'END FRAME GRID 13  1:75'), (18.783, 'SECTION GRID 9 (with annex)  1:75')) if OPTC else ((-1.75, 'END FRAME GRID 1  1:75'), (29.05, 'END FRAME GRID 12  1:75'), (23.25, 'SECTION GRID 10 (with annex)  1:75'))):
    ax = vp(fig, 20 + k * 128, 110, 75, (-0.6, 8.8), (2.8, 7.9), ttl)
    draw_members(ax, 'yz', lambda m, xg=xg: m['group'] == 'BAR' and abs((m['a'][0] + m['b'][0]) / 2 - xg) < 0.2 and m['role'] != 'joist' or (m['group'] == 'BAR' and m['role'] == 'chord'),
                 label=lambda m, p: m['mark'] if m['role'] in ('cross beam', 'post', 'bracket') else None)
    for g in ('A', 'B'): gridline(ax, GY[g], 'x', 2.9, 7.6, g, 0.2)
    dim(ax, (0.15, 7.45), (6.05, 7.45), 0, fs=4.5); dim(ax, (-0.4, 3.39), (-0.4, 6.99), 0, fs=4.5)
    for i in C['instances']:
        if i['type'] in ('RE1', 'FP1', 'FP2', 'FP4', 'FP3', 'TN1', 'EV1', 'AD1', 'CC1') and abs(i['at'][0] - xg) < 0.3: draw_parts(ax, 'yz', i['parts'])
note(bg, 25, 260, ['End frames 1 and 12: cross beams XB/XT H-390x300 moment-connected (EP1/EP2) = portal frame for transverse stability.',
                   'Interior cross beams XB H-400x200, XT H-350x175 with flush end plates on face plates welded across the chord flange tips.',
                   ('Annex brackets AB at x 17.45, 18.78, 20.18 (bottom and roof), tip posts AP in the annex wall, edge beams AE. South end: X brace in y 0.15..4.65 + door post DP H-125 at y 4.65 (spiral door).' if OPTC else 'Annex brackets AB at grids 8, 9, 10, 11 (bottom and roof), tip posts AP RHS-100x100x3.2 in the annex wall, edge beams AE.')], title='NOTES', fs=5.3)

# ======================================================================= S-203 COMMON ROOF
fig, bg = sheet('S-203', 'COMMON ROOF: SIDE ELEVATION, FRAMING PLAN, GABLE SECTION', '1:150 / 1:50')
ax = vp(fig, 100, 215, 150, (5.6, 34.0), (-0.2, 8.0), 'SIDE ELEVATION GRID 5 (x 9.57-9.98)  1:150')
draw_members(ax, 'yz', lambda m: m['group'] in ('CR', 'MS') and max(m['a'][0], m['b'][0]) < 10.2, label=lambda m, p: m['mark'] if m['role'] in ('column', 'girder', 'eave beam', 'post', 'spine') else None)
for g, v in GY.items():
    if v > 5: gridline(ax, v, 'x', 0, 7.6, g, 0.3)
ys = [6.62, 14.62, 23.22, 33.0]; [dim(ax, (a, 0.3), (b, 0.3), 0, fs=4.3) for a, b in zip(ys[:-1], ys[1:])]
ax2 = vp(fig, 20, 40, 150, (8.8, 18.4), (5.8, 33.6), 'ROOF FRAMING PLAN  1:150')
draw_members(ax2, 'xy', lambda m: m['group'] == 'CR' and (m['a'][2] + m['b'][2]) / 2 > 6.0, label=lambda m, p: m['mark'] if m['role'] in ('rafter',) and p['a'][0] < 12 else None)
for g, v in GY.items():
    if v > 5: gridline(ax2, v, 'y', 8.9, 18.2, g, 0.3)
ax3 = vp(fig, 100, 60, 50, (8.9, 18.4), (3.8, 7.8), 'GABLE FRAME SECTION y 14.83  1:50')
draw_members(ax3, 'xz', lambda m: m['group'] == 'CR' and (abs((m['a'][1] + m['b'][1]) / 2 - 14.83) < 0.3 or m['role'] in ('eave beam', 'purlin', 'girder')), label=lambda m, p: m['mark'] if m['role'] in ('rafter', 'post', 'column') else None)
for i in C['instances']:
    if i['type'] in ('CR1', 'CR2', 'CR3', 'CR4') and abs(i['at'][1] - 14.83) < 0.5: draw_parts(ax3, 'xz', i['parts'])
dim(ax3, (9.79, 7.65), (17.51, 7.65), 0, fs=4.5); dim(ax3, (18.2, 6.79), (18.2, 7.48), 0, fs=4.5)
rows = [[g, v['profile'], f"{v['u']:.2f}", f"{v['d']:.2f}"] for g, v in RS['groups'].items() if g in ('EB', 'RF-P', 'RF-S', 'KN', 'PU', 'EC', 'CP', 'CP-R', 'SB', 'XR', 'XW', 'G1', 'B4', 'C3', 'TR')]
table(bg, 300, 120, ['Mark', 'Section', 'u', 'defl ratio'], rows, [14, 32, 10, 14], fs=4.6)

# ======================================================================= S-204 CARPORTS
fig, bg = sheet('S-204', 'CARPORTS L AND R: PLAN, ELEVATION, SECTION', '1:150 / 1:50')
ax = vp(fig, 22, 60, 150, (-7.0, 0.2), (-0.5, 24.0), 'CARPORT L PLAN  1:150 (R mirrored about x 13.65)')
draw_members(ax, 'xy', lambda m: m['group'] == 'CP' and m['a'][0] < 10, label=lambda m, p: m['mark'] if m['role'] in ('column', 'beam') else None)
ys = sorted({round(m['a'][1], 2) for m in M if m['mark'] == 'KC' and m['a'][0] < 10}) if OPTC else [0.2, 6.0, 11.8, 17.6, 23.4]; [dim(ax, (-6.8, a), (-6.8, b), 0, fs=4.3) for a, b in zip(ys[:-1], ys[1:])]
ax2 = vp(fig, 100, 200, 150, (-0.6, 24.0), (-0.3, 3.4), 'ELEVATION ON THE COLUMN LINE x -2.00  1:150')
draw_members(ax2, 'yz', lambda m: m['group'] == 'CP' and m['a'][0] < 10 and (m['role'] == 'column' or (m['role'] == 'purlin' and abs(m['a'][0] + 2.05) < 0.6)), label=lambda m, p: m['mark'])
YS_ = 11.8 if OPTC else 6.0
ax3 = vp(fig, 100, 60, 50, (-7.0, 0.3), (-0.3, 3.4), f'SECTION y {YS_:.2f}  1:50')
draw_members(ax3, 'xz', lambda m: m['group'] == 'CP' and m['a'][0] < 10 and (abs(m['a'][1] - YS_) < 0.12 and abs(m['b'][1] - YS_) < 0.12 or m['role'] in ('purlin', 'gutter')), label=lambda m, p: m['mark'] if m['role'] != 'purlin' else None)
for i in C['instances']:
    if i['type'] in ('BP2', 'KP1', 'KP2', 'KP3') and abs(i['at'][1] - YS_) < 0.15 and i['at'][0] < 10: draw_parts(ax3, 'xz', i['parts'])
dim(ax3, (-6.48, 0.15), (-2.00, 0.15), 0, fs=4.5); dim(ax3, (-2.00, 0.15), (-0.44, 0.15), 0, fs=4.5)
ax3.plot([-6.0, -1.6], [1.45, 1.45], color='#999', lw=0.4, ls=':'); ax3.text(-5.9, 1.5, 'car door top (open) ~ +1.45', fontsize=4, color='#666')
_cp = {mk: next(m['profile'] for m in M if m['mark'] == mk) for mk in ('KC', 'KF', 'KK', 'KP')}
note(bg, 100, 270, [f"Redesign (Surf 1 Dec 2026): outer column line removed; columns KC {_cp['KC']} moved 0.60 m toward the aisle (x -2.00), fixed base BP2.",
                    f"Cantilever frame KF {_cp['KF']} at every column, 4.48 m to the aisle; knee brace KK {_cp['KK']} from +1.95 at the column",
                    "(ahead of the door hinge, above the bonnet) to the beam 1.60 m out (> +2.4 where doors open).", f"Purlins KP {_cp['KP']} along y, 4 continuous spans of 5.80; KG box gutter PL2 on the building side.",
                    ('Option C: L frames at y 7.55 (new, copy of 11.80), 11.80, 17.60, 23.40; purlins from y 7.25. R frames at y 6.00..23.40, purlins from y 5.90 (column line x 29.30). Paint: white PU.' if OPTC else 'R carport mirrored (column line x 29.30). Paint: white PU top coat.')], fs=4.6, title='NOTES')

# ======================================================================= S-301..304 TRUSS ASSEMBLIES
asmp = collections.defaultdict(list)
for m in M:
    for p in m['pieces']: asmp[p['assembly_mark']].append((m, p))
for no, am in (('S-301', 'TF1'), ('S-302', 'TF2'), ('S-303', 'TB1'), ('S-304', 'TB2')):
    items = asmp[am]; xs_ = [v for m, p in items for v in (p['a'][0], p['b'][0])]; x0, x1 = min(xs_) - 0.4, max(xs_) + 0.4
    sc = 50 if x1 - x0 < 13.5 else 75
    a_ = next(a for a in A['assemblies'] if a['mark'] == am)
    fig, bg = sheet(no, f'ASSEMBLY {am}: TRUSS PANEL {"FRONT" if am.startswith("TF") else "BACK"} ({a_["kg"]:.0f} kg)', f'1:{sc}')
    ax = vp(fig, 20, 120, sc, (x0, x1), (2.7, 7.9), f'{am} ELEVATION  1:{sc}  (looking {"west" if am.startswith("TF") else "east"}, drawn in +x)')
    sel_ids = {m['id'] for m, p in items}
    for m, p in items:
        c, a3, h = piece_box(m, p); draw_box(ax, box_pts(c, a3, h), 'xz', fc=matplotlib.colors.to_rgba('#1f3f75', 0.1), ec='#1f3f75', lw=0.4, ls='--' if m['assumed'] else '-')
        ax.plot([p['a'][0], p['b'][0]], [p['a'][2], p['b'][2]], color='#1f3f75', lw=0.15, ls=(0, (6, 2, 1, 2)))
        if m['role'] != 'chord': ax.text(c[0], c[2], p['part'], fontsize=4.6, ha='center', va='center', bbox=dict(fc='white', ec='#1f3f75', lw=0.2, pad=0.3))
        else: ax.text(c[0], c[2] + (0.32 if c[2] > 5 else 0.0), f"{p['part']}  {m['profile']}  L {p['cutL'] * 1000:.0f}", fontsize=4.6, ha='center', va='center',
                      bbox=dict(fc='white', ec='none', pad=0.2) if c[2] < 5 else None)
    for i in C['instances']:
        if i['type'] in ('TN1', 'SP1', 'PB1', 'CC1') and x0 <= i['at'][0] <= x1 and abs(i['at'][1] - (0.15 if am.startswith('TF') else 6.05)) < 0.3: draw_parts(ax, 'xz', i['parts'])
    nodes = sorted({round(v, 3) for m, p in items if m['role'] == 'post' for v in (m['a'][0],)})
    pts = [x0 + 0.4] + nodes + [x1 - 0.4]; [dim(ax, (a, 2.95), (b, 2.95), 0, fs=4.3) for a, b in zip(pts[:-1], pts[1:])]
    dim(ax, (x0 + 0.4, 2.75), (x1 - 0.4, 2.75), 0, fs=4.5); dim(ax, (x1 - 0.1, 3.195), (x1 - 0.1, 7.185), 0, '3990 o/a', fs=4.5)
    for g, v in GX.items():
        if x0 < v < x1: gridline(ax, v, 'x', 7.4, 7.5, g, 0.15)
    cnt = collections.Counter(p['part'] for m, p in items); first = {}
    for m, p in items: first.setdefault(p['part'], (m, p))
    rows = [[k, first[k][0]['profile'], f"{first[k][1]['cutL'] * 1000:.0f}", v, f"{sec(first[k][0]['profile'])['kgm'] * first[k][1]['cutL']:.0f}", first[k][1]['ends'][:46]] for k, v in sorted(cnt.items())]
    y = table(bg, 20, 105, ['Part', 'Section', 'Cut L (mm)', 'Qty', 'kg ea', 'Ends / notes'], rows, [14, 34, 18, 8, 12, 80], fs=4.6)
    note(bg, 210, 105, ['Shop: assemble flat on jig, chords camber 0 (dead load deflection < 6 mm, see calc).', 'Posts milled to bear on chord flanges; welds TN1: fillet 8 all round.',
                        'Chord web stiffener PL10 on the outer side at every node (TN1); joist extended fin plates PL10 on the inner side (FP1/FP2).',
                        'Pier bearing PB1: stool + cap bolted to the chord bottom flange. Columns C1/C4: cap plates CC1.', f'Field splice SP1 at x 10.30: {C["types"]["SP1"]["parts_txt"]}.',
                        'Lifting: 4 points at main posts, spreader beam; panel weight incl. shop plates as titled.'], fs=4.8, title='ASSEMBLY NOTES')

# ======================================================================= S-401 TYPICAL ASSEMBLIES (beams, columns)
def assembly_box(fig, bg, x, y, am, sc=25, w_mm=125):
    a_ = next(a for a in A['assemblies'] if a['mark'] == am); mid = a_['members'][0]; m = next(mm for mm in M if mm['id'] == mid)
    p = next(pp for pp in m['pieces'] if pp['assembly_mark'] == am); L = p['cutL']
    s = sec(m['profile']); Hs, Bs = s['H'] / 1000, s['B'] / 1000
    sc = max(sc, math.ceil(L * 1000 / (w_mm - 10) / 5) * 5)
    ax = vp(fig, x, y, sc, (-0.15, L + 0.15), (-0.45, 0.35), f"{am}  ({a_['qty']} No, {a_['kg_each']:.0f} kg each)  1:{sc}")
    ax.add_patch(Rectangle((0, -Hs / 2), L, Hs, fc='#e0e7ff', ec='#1f3f75', lw=0.4))
    if s['shape'] == 'H':
        for z_ in (-Hs / 2 + s['tf'] / 1000, Hs / 2 - s['tf'] / 1000): ax.plot([0, L], [z_, z_], color='#1f3f75', lw=0.2)
    dim(ax, (0, -Hs / 2 - 0.12), (L, -Hs / 2 - 0.12), 0, f"{L * 1000:.0f}", fs=4.6)
    ins = [i for i in C['instances'] if mid in i['members']][:2]
    for k, i in enumerate(ins):
        tp = C['types'][i['type']]
        ax.add_patch(Rectangle((-0.02 if k == 0 else L, -Hs / 2 - 0.05), 0.02, Hs + 0.1, fc='#fde68a', ec='#92400e', lw=0.3))
    ax.text(L / 2, 0.02, f"{m['profile']}  part {p['part']}", fontsize=4.6, ha='center', va='center')
    ax.text(0, Hs / 2 + 0.06, (C['types'][ins[0]['type']]['parts_txt'][:70] if ins else p['ends']), fontsize=4.0)
    # section
    axs = vp(fig, x + w_mm - 4, y - 6, 20, (-Bs / 2 - 0.02, Bs / 2 + 0.02), (-Hs / 2 - 0.02, Hs / 2 + 0.02))
    fig.axes[0].text(x + w_mm - 4, y - 9, f'section 1:20', fontsize=4)
    k = 1 / 1000
    if s['shape'] == 'H':
        for r in ((-Bs / 2, Hs / 2 - s['tf'] * k, Bs, s['tf'] * k), (-Bs / 2, -Hs / 2, Bs, s['tf'] * k), (-s['tw'] * k / 2, -Hs / 2, s['tw'] * k, Hs)):
            axs.add_patch(Rectangle(r[:2], r[2], r[3], fc='#1f3f75', lw=0))
    else: axs.add_patch(Rectangle((-Bs / 2, -Hs / 2), Bs, Hs, fc='none', ec='#1f3f75', lw=1.0))
for no, marks, ttl in (('S-401', ('FJ1', 'FJ2', 'RJ1', 'XB1', 'XT1', 'AB1', 'C1-1', 'C4-1'), 'TYPICAL BEAM AND COLUMN ASSEMBLIES (BAR)'),
                       ('S-402', ('G1-1', 'B4-1', 'EB1', 'RF1', 'PU1', 'RC1', 'KC1', 'KF1'), 'TYPICAL ASSEMBLIES (COMMON ROOF, CARPORTS)')):
    fig, bg = sheet(no, ttl, 'as noted')
    marks = [mk for mk in marks if any(a['mark'] == mk for a in A['assemblies'])]
    alt = [a['mark'] for a in A['assemblies'] if a['mark'][:2] in {mk[:2] for mk in marks} and a['mark'] not in marks]
    for k, mk in enumerate(marks[:8]):
        assembly_box(fig, bg, 20 + (k % 2) * 140, 225 - (k // 2) * 55, mk, w_mm=112)
    rows = [[a['mark'], a['qty'], f"{a['kg_each']:.0f}", f"{a['kg']:.0f}"] for a in A['assemblies'] if a['mark'][:2] in {mk[:2] for mk in marks}][:34]
    table(bg, 305, 270, ['Assembly', 'Qty', 'kg each', 'kg total'], rows, [20, 10, 14, 14], fs=4.5)

# ======================================================================= S-501/502 PART DRAWINGS
parts_all = collections.OrderedDict()
for m in M:
    for p in m['pieces']:
        if m['group'] in ('BAR',) and m['role'] in ('post', 'diagonal', 'chord'): parts_all.setdefault(p['part'], (m, p, []))[2].append(p)
pl = list(parts_all.items())
for s_i in range(0, len(pl), 12):
    no = f'S-5{s_i // 12 + 1:02d}'
    fig, bg = sheet(no, 'SINGLE-PART DRAWINGS: TRUSS POSTS, DIAGONALS, CHORD PIECES', 'NTS (dims true)')
    for k, (pm, (m, p, lst)) in enumerate(pl[s_i:s_i + 12]):
        x0 = 20 + (k % 3) * 128; y0 = 234 - (k // 3) * 60
        bg.add_patch(Rectangle((x0 - 2, y0 - 7), 124, 56, fill=False, lw=0.3))
        bg.text(x0, y0 + 45, f"{pm}   {m['profile']}   qty {len(lst)}   {sec(m['profile'])['kgm'] * p['cutL']:.1f} kg", fontsize=6, weight='bold')
        L = p['cutL']; s = sec(m['profile']); hh = 14
        a3 = np.array(p['b']) - np.array(p['a']); ang = math.degrees(math.atan2(abs(a3[2]), abs(a3[0]) + 1e-9)) if m['role'] == 'diagonal' else 90 if m['role'] == 'post' else 0
        wpx = 100; xa = x0 + 8; ya = y0 + 15
        if m['role'] == 'diagonal':
            off = hh / math.tan(math.radians(ang)); pts = [(xa, ya), (xa + wpx - off, ya), (xa + wpx, ya + hh), (xa + off, ya + hh)]
            bg.add_patch(Polygon(pts, fc='#e0e7ff', ec='#1f3f75', lw=0.5)); bg.text(xa + 2, ya - 5, f'mitre {ang:.1f} deg both ends (to chord flanges)', fontsize=4.6)
        else:
            bg.add_patch(Rectangle((xa, ya), wpx, hh, fc='#e0e7ff', ec='#1f3f75', lw=0.5))
        for z_ in (ya + hh * s['tf'] / s['H'], ya + hh - hh * s['tf'] / s['H']): bg.plot([xa, xa + wpx], [z_, z_], color='#1f3f75', lw=0.2)
        bg.annotate('', (xa, ya + hh + 5), (xa + wpx, ya + hh + 5), arrowprops=dict(arrowstyle='<|-|>', lw=0.3, mutation_scale=4))
        bg.text(xa + wpx / 2, ya + hh + 6, f"L = {L * 1000:.0f} (cut){'  c/l ' + format(m['L'] * 1000, '.0f') if m['role'] != 'chord' else ''}", fontsize=5, ha='center')
        bg.text(x0, y0 - 5, p['ends'][:70], fontsize=4.4)
        if m['role'] == 'chord':
            nodes = sorted({round(q['a'][0], 3) for q in [pp for mm in M if mm['role'] in ('post',) and mm['group'] == 'BAR' for pp in mm['pieces']] if p['a'][0] - 0.01 <= q['a'][0] <= p['b'][0] + 0.01})
            bg.text(x0, y0 - 1, 'stiffener pairs PL12 at x: ' + ', '.join(f'{(n - p["a"][0]) * 1000:.0f}' for n in nodes)[:110], fontsize=4.2)
        bg.text(x0, y0 + 39, f"used in: {', '.join(sorted({q['assembly_mark'] for q in lst}))} · grade SS400 · paint system C1", fontsize=4.5)

# ======================================================================= S-6xx CONNECTION DETAILS (generated from 3D parts)
def conn_detail(fig, bg, x, y, tp, wmm=125, hmm=78):
    inst = next((i for i in C['instances'] if i['type'] == tp and any(p['kind'] == 'plate' for p in i['parts'])), None)
    t = C['types'][tp]
    bg.add_patch(Rectangle((x - 2, y - 2), wmm + 4, hmm + 4, fill=False, lw=0.3))
    bg.text(x, y + hmm - 3, f"{tp}  {t['title'][:78]}", fontsize=5.4, weight='bold')
    yy = y + hmm - 8
    for l in t['calc'][:5]:
        bg.text(x, yy, l[:105], fontsize=3.9); yy -= 2.9
    bg.text(x, yy, f"parts: {t['parts_txt'][:100]}", fontsize=4.0, color='#92400e'); yy -= 2.9
    bg.text(x, yy, f"utilisation {t['util']:.2f}   instances {sum(1 for i in C['instances'] if i['type'] == tp)}", fontsize=4.6, weight='bold', color='#166534' if t['util'] <= 0.9 else '#b91c1c')
    if not inst: return
    c = np.array(inst['at']); P = np.array([q['c'] for q in inst['parts'] if q['kind'] in ('plate', 'bolt')]); R = max(0.25, np.abs(P - c).max() + 0.15) if len(P) else 0.4
    R = min(R, 0.9)
    views = (('xz', (0, 2)), ('xy', (0, 1))) if tp not in ('EP1', 'EP2', 'EP3', 'SS2', 'MS1') else (('yz', (1, 2)), ('xz', (0, 2)))
    sc = max(5, math.ceil(2 * R * 1000 / ((wmm - 10) / 2) / 5) * 5)
    sc = {10: 10, 15: 15, 20: 20, 25: 25}.get(sc, sc)
    for k, (vw, (i, j)) in enumerate(views):
        ax = vp(fig, x + 2 + k * (wmm / 2), y + 2, sc, (c[i] - R, c[i] + R), (c[j] - R, c[j] + R))
        for m in M:
            if m['group'] == 'SS': continue
            for pc in m['pieces']:
                cc, a3, h = piece_box(m, pc)
                if np.linalg.norm(np.clip(c, cc - np.abs(a3).T @ h, cc + np.abs(a3).T @ h) - c) > R: continue
                draw_box(ax, box_pts(cc, a3, h), vw, fc=matplotlib.colors.to_rgba('#1f3f75', 0.08), ec='#1f3f75', lw=0.35)
        draw_parts(ax, vw, inst['parts'])
        if k == 0:
            seen = set()
            for q in inst['parts']:
                if q['kind'] != 'plate': continue
                key = (q['mark'], q['t'], q['w'], q['h'])
                if key in seen: continue
                seen.add(key); ax.annotate(f"{q['mark']} PL{q['t']}x{q['w']}x{q['h']}", (q['c'][i], q['c'][j]), (c[i] - R * 0.95, c[j] + R * (0.9 - 0.12 * len(seen))),
                                           fontsize=3.8, color='#92400e', arrowprops=dict(arrowstyle='-', lw=0.2, color='#92400e'), annotation_clip=False)
        ax.set_xlim(c[i] - R, c[i] + R); ax.set_ylim(c[j] - R, c[j] + R)
        bg.text(x + 2 + k * (wmm / 2), y + 2 + 2 * R * 1000 / sc + 1, f"{'ELEVATION' if k == 0 else 'PLAN / SIDE'} ({vw}) 1:{sc}", fontsize=4.2)
types_order = [t for t in ['BP1', 'PB1', 'CC1', 'TN1', 'SP1', 'FP1', 'FP2', 'RE1', 'FP4', 'FP3', 'EV1', 'AD1', 'RB1', 'BP2', 'BP3', 'KP1', 'KP2', 'KP3', 'CR1', 'CR2', 'CR3', 'CR4', 'CR5', 'CR6', 'CR7', 'CR8', 'CR9', 'CR10', 'CR11', 'CR12', 'HG1', 'HG2', 'HG3', 'DH1', 'DH2', 'DH3', 'SS1', 'SS2', 'SS3', 'SL1', 'DP1', 'MS1'] if t in C['types']]
for s_i in range(0, len(types_order), 6):
    fig, bg = sheet(f'S-6{s_i // 6 + 1:02d}', 'CONNECTION DETAILS', 'as noted')
    for k, tp in enumerate(types_order[s_i:s_i + 6]):
        conn_detail(fig, bg, 16 + (k % 3) * 131, 166 - (k // 3) * 122, tp, wmm=125, hmm=112)

# ======================================================================= S-701 / S-702 STAIRS (option C)
if OPTC:
    from matplotlib.collections import PolyCollection
    fig, bg = sheet('S-701', 'SPIRAL STAIR: PLAN, ELEVATION, PARTS', '1:50')
    sp = [m for m in M if m['group'] == 'SP']
    for k, (vw, lim, ttl) in enumerate((('xy', ((-6.6, -0.6), (2.6, 8.4)), 'PLAN  1:50'), ('yz', ((2.4, 9.0), (-0.2, 5.1)), 'ELEVATION (looking north, drawn in +y)  1:50'))):
        ax = vp(fig, 20 + k * 150, 100 if k == 0 else 75, 50, lim[0], lim[1], ttl)
        draw_members(ax, vw, lambda m: m['group'] == 'SP' or m['mark'] in ('DP',) or (m['mark'] in ('XB', 'XT') and min(m['a'][0], m['b'][0]) < -1.5), label=lambda m, p: m['pos'] if m['mark'] in ('SC', 'SL', 'DP') else None)
        for ii in C['instances']:
            if ii['type'] in ('SS1', 'SL1', 'DP1'): draw_parts(ax, vw, ii['parts'])
        if k == 0:
            ax.plot(-3.45, 5.75, 'k+', ms=5); ax.text(-3.35, 5.85, 'centre (-3.45, 5.75)', fontsize=4.5)
        else:
            for z, t in ((0.0, 'ground +0.00'), (3.69, '2F +3.69'), (4.79, 'column top +4.79')): ax.plot([2.4, 9.0], [z, z], 'k-', lw=0.2); ax.text(2.45, z + 0.05, t, fontsize=4.3)
    cnt = collections.OrderedDict()
    for m in sp: cnt.setdefault(m['mark'], []).append(m)
    nm = dict(SC='centre column', SO='helical stringer band (segment)', ST='tread carrier', SL='landing beam')
    rows = [[mk, nm.get(mk, mk), ms[0]['profile'], len(ms), f"{sum(m['kg'] for m in ms):.0f}", f"{max(m.get('util') or 0 for m in ms):.2f}"] for mk, ms in cnt.items()]
    table(bg, 20, 38, ['Mark', 'Part', 'Section', 'Qty', 'kg', 'u'], rows, [12, 50, 30, 10, 14, 10], fs=4.8)
    note(bg, 200, 80, ['Centre column SC PIPE-216.3x6 (architect 200 dia) on base SS1, top at +4.79 tied to the landing beams.',
                       'Outer helical stringer band PL 1250 high in 20 rolled segments, CJP at segment joints, ground flush (SS2).',
                       'Tread carriers ST RHS-100x50 welded to the column (shop) and bolted to the band cleats (SS3). Treads by architect.',
                       f"Landing beams SL: column to XB at y 5.70, cantilever from door post DP (SL1). fn = {RS['extra']['spiral_fn_Hz']} Hz > 5 Hz."], fs=4.8, title='NOTES')
    fig, bg = sheet('S-702', 'U MAIN STAIR: PLAN, SECTION, PARTS', '1:50')
    ax = vp(fig, 20, 170, 50, (9.6, 16.6), (5.8, 9.4), 'PLAN  1:50')
    draw_members(ax, 'xy', lambda m: m['group'] == 'MS', label=lambda m, p: m['pos'])
    ax = vp(fig, 200, 150, 50, (9.6, 16.6), (0.2, 4.2), 'SECTION (looking west, drawn in +x)  1:50')
    draw_members(ax, 'xz', lambda m: m['group'] == 'MS', label=lambda m, p: m['pos'] if m['mark'] in ('MP', 'ML') else None)
    for ii in C['instances']:
        if ii['type'] == 'MS1': draw_parts(ax, 'xz', ii['parts'])
    for z, t in ((0.59, '1F +0.59'), (2.04, 'landing +2.04'), (3.69, '2F +3.69')): ax.plot([9.6, 16.6], [z, z], 'k-', lw=0.15); ax.text(9.65, z + 0.04, t, fontsize=4.3)
    rows = [[m['pos'], m['role'], m['profile'], f"{m['L']:.2f}", f"{m['kg']:.0f}", f"{(m.get('util') or 0):.2f}"] for m in M if m['group'] == 'MS']
    table(bg, 20, 100, ['Mark', 'Role', 'Section', 'L (m)', 'kg', 'u'], rows, [14, 26, 30, 12, 12, 10], fs=4.6)
    note(bg, 200, 100, ['Two flights of C-150x50x20x3.2 stringers each side, landing +2.04 framed by H-150x75 landing beams ML.',
                        'Landing posts MP RHS-100x100x3.2 on 1F slab pads FP (RC-03) or on pile cap F3.',
                        f"Stringer feet MS1 PL12 + 2-M12 chemical anchors; top to the 2F edge beam. Post Pu {RS['extra']['stair_C']['post_Pu_kN']} kN.",
                        'Treads / risers: architect\'s chequer plate on L-50 cleats to the stringer webs.'], fs=4.8, title='NOTES')
else:
    # ======================================================================= S-701 SPIRAL STAIR
    fig, bg = sheet('S-701', 'SPIRAL STAIR: PLAN, ELEVATION, TREAD UNIT, PARTS', '1:50')
    from matplotlib.collections import PolyCollection
    for k, (vw, (i, j), lim, ttl) in enumerate((('xy', (0, 1), ((9.4, 16.0), (-3.2, 1.9)), 'PLAN  1:50'), ('xz', (0, 2), ((9.4, 16.0), (-0.1, 5.0)), 'ELEVATION (front, looking west)  1:50'))):
        ax = vp(fig, 20 + k * 145, 140 if k == 0 else 120, 50, lim[0], lim[1], ttl)
        for m in M:
            if m['group'] != 'SS': continue
            V = SR.get(m['mesh'])
            if V is None: continue
            ax.add_collection(PolyCollection(V[..., [i, j]], fc={'ST': '#c7d2fe', 'SO': '#6366f1', 'SI': '#818cf8', 'SR': '#312e81', 'SL': '#a5b4fc'}[m['mark']], ec='none', alpha=0.55))
        if k == 0:
            ax.plot(12.82, -0.40, 'k+', ms=4); ax.text(12.9, -0.3, 'c (12.82, -0.40)', fontsize=4.5)
            for r in (0.90, 2.86): ax.add_patch(Circle((12.82, -0.40), r, fill=False, lw=0.2, ls=':'))
        else:
            for z, t in ((0.14, 'ground +0.14'), (3.69, '2F +3.69')): ax.plot([9.4, 16], [z, z], 'k-', lw=0.2); ax.text(9.45, z + 0.05, t, fontsize=4.3)
        for ii in C['instances']:
            if ii['type'] in ('SS1', 'SS2'): draw_parts(ax, vw, ii['parts'])
    rows = []
    for mk, nm in (('SO', 'outer helical stringer / guard'), ('SI', 'inner helical stringer / guard'), ('ST', 'tread box (folded)'), ('SR', 'tread support block'), ('SL', 'landing / start plates')):
        ms = [m for m in M if m['mark'] == mk]
        rows.append([mk, nm, ms[0]['profile'], len(ms), f"{sum(m['kg'] for m in ms):.0f}", f"{max(m.get('util') or 0 for m in ms):.2f}"])
    table(bg, 20, 60, ['Mark', 'Part', 'Plate', 'Qty', 'kg', 'u'], rows, [12, 50, 26, 10, 14, 10], fs=4.8)
    note(bg, 175, 60, ['Folded-plate stair, 18 tread units, shapes from the DAE (U plan, radius 0.90-2.86, not circular).', 'Helical side plates rolled and welded in 3 segments; segment joints CJP, ground flush.',
                       'Treads: PL8 folded boxes 200 deep, fillet 6 continuous both sides (SS3). Anti-slip finish by architect.',
                       f'Supports: bottom SS1 on RC slab +0.14, top SS2 bolted to BC1 at grid 5-6. fn = {RS["extra"]["spiral_fn_Hz"]} Hz.'], fs=4.8, title='NOTES')

    # ======================================================================= S-702 MAIN STAIR
    fig, bg = sheet('S-702', 'MAIN STAIR: SECTION, SPINE, LANDING POST', '1:50')
    ax = vp(fig, 20, 120, 50, (5.6, 15.8), (0.2, 4.4), 'SECTION ON SPINE x 10.90  1:50')
    draw_members(ax, 'yz', lambda m: m['group'] == 'MS' or m['mark'] == 'BC2' and False, label=lambda m, p: m['pos'])
    for ii in C['instances']:
        if ii['type'] == 'MS1': draw_parts(ax, 'yz', ii['parts'])
    for z, t in ((0.59, '1F +0.59'), (2.24, 'landing +2.24'), (3.69, '2F +3.69')): ax.plot([5.6, 15.8], [z, z], 'k-', lw=0.15); ax.text(5.65, z + 0.04, t, fontsize=4.3)
    dim(ax, (6.20, 0.45), (10.22, 0.45), 0, fs=4.5); dim(ax, (10.22, 0.45), (15.15, 0.45), 0, fs=4.5)
    rows = [[m['pos'], m['role'], m['profile'], f"{m['L']:.2f}", f"{m['kg']:.0f}", f"{(m.get('util') or 0):.2f}", 'ASSUMED' if m['assumed'] else 'DAE'] for m in M if m['group'] == 'MS']
    table(bg, 20, 100, ['Mark', 'Role', 'Section', 'L (m)', 'kg', 'u', 'Source'], rows, [14, 24, 28, 12, 12, 10, 16], fs=4.8)
    note(bg, 175, 100, ['Central spine RHS-300x100x9, 2 spans on the landing post MP PIPE-114.3x4.5 [ASSUMED].', 'Treads 1840 wide perforated chequer PL on welded cantilever brackets PL12 to the spine.',
                        f'Torsion from half-width live load checked (H3). fn = {RS["extra"]["main_stair_fn_Hz"]} Hz > 5 Hz.', 'Top: end plate MS1 bolted to BC2 web; bottom: base plate on 1F slab.'], fs=4.8, title='NOTES')


# ======================================================================= S-801 MATERIAL LIST
fig, bg = sheet('S-801', 'MATERIAL LIST: SECTIONS, PLATES, BOLTS, PAINT', 'NTS')
rows = [[r['section'], f"{r['L']:.1f}", f"{r['kg']:.0f}"] for r in BOM['by_section']]
y = table(bg, 20, 280, ['Section', 'Length (m)', 'kg'], rows, [40, 18, 18], fs=4.8)
rows = [[g, f"{v:.0f}"] for g, v in BOM['by_group'].items()] + [['TOTAL steel', f"{BOM['total_kg']:.0f}"]]
y2 = table(bg, 120, 280, ['Group (members + plates)', 'kg'], rows, [44, 18], fs=5.2)
bc = collections.Counter()
for i in C['instances']:
    for p in i['parts']:
        if p['kind'] == 'bolt': bc[p['mark']] += 1
rows = [[k, v] for k, v in sorted(bc.items())]
table(bg, 200, 280, ['Bolt / anchor', 'Qty'], rows, [40, 12], fs=4.8)
note(bg, 120, y2 - 8, [f"Connection plates {BOM['plates_kg']:.0f} kg, bolts {BOM['bolts_kg']:.0f} kg, welds {BOM['weld_m']:.0f} m.",
                       f"Paint area {BOM['paint_m2']:.0f} m2: zinc-rich epoxy 75 um + MIO 100 um + PU 50 um.", 'Full lists: structure/out/S2000_HQ_steel_BOM.xlsx.'], fs=5, title='TOTALS')

# index on the cover
bgc, xi, yi = SHEETNOTE
yi = note(bgc, xi, yi, [f'{n}  {t}' for n, t in sheets_index()], fs=5.4, title='DRAWING INDEX')
# ------------------------------------------------------------------ write
pdfp = os.path.join(OUT, 'S2000_HQ_steel_shop_drawings.pdf')
with PdfPages(pdfp) as pdf:
    for no, t, f in SHEETS:
        pdf.savefig(f); f.savefig(os.path.join(OUT, f'{no}.png'), dpi=110); plt.close(f)
plt.rcParams['figure.max_open_warning'] = 0
print('sheets', len(SHEETS), pdfp)
