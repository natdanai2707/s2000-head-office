"""STOP 1 package: grid plan, elevations, truss layout, member table, assumption table (PNG) from structure/model/members.json.
Usage: python3 structure/tools/stop1.py  ->  structure/stop1/*.png"""
import os, json, pickle, collections
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
OUT = os.path.join(SD, 'stop1'); os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(SD, 'model', 'members.json')))
M = D['members']; GX = D['grids']['x']; GY = D['grids']['y']
A = pickle.load(open(os.path.join(SD, 'work', 'arch_raw.pkl'), 'rb'))
S = pickle.load(open(os.path.join(SD, 'work', 'steel_raw.pkl'), 'rb'))
COL = dict(BAR='#1f5fa8', CR='#c2410c', CP='#15803d', SS='#7c3aed', MS='#a21caf')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 8})

def arch_bg(ax, view, xlim, ylim, zcut=None, depth=None):
    for (ty, k, n), V in A.items():
        v = V.reshape(-1, 3)
        if 'instance_24' in k or v[:, 2].min() < -0.3: continue
        e = v.max(0) - v.min(0)
        if depth is not None:
            dax = 1 if view == 'xz' else 0
            if v[:, dax].max() < depth[0] or v[:, dax].min() > depth[1]: continue
        if e[0] > 45 or e[1] > 45: continue                      # site ground, roads
        if view == 'plan':
            if ty not in ('wall', 'glass'): continue
            if not (v[:, 2].min() < 1.3 < v[:, 2].max()): continue  # plan cut at +1.30
            P = V[..., [0, 1]]
        elif view == 'xz': P = V[..., [0, 2]]
        else: P = V[..., [1, 2]]
        mn, mx = P.reshape(-1, 2).min(0), P.reshape(-1, 2).max(0)
        if mx[0] < xlim[0] or mn[0] > xlim[1] or mx[1] < ylim[0] or mn[1] > ylim[1]: continue
        ax.add_collection(PolyCollection(P, facecolor='#a8a8a8' if view == 'plan' else '#d4d4d4', edgecolor='#a8a8a8' if view == 'plan' else 'none', lw=0.3, alpha=0.8 if view == 'plan' else 0.5, zorder=0))

def draw(ax, view, sel, lw=1.6, label=None):
    i, j = {'plan': (0, 1), 'xz': (0, 2), 'yz': (1, 2)}[view]
    for m in M:
        if not sel(m) or m.get('nonstructural'): continue
        if m['group'] == 'SS':
            V = S.get(m['mesh'])
            if V is not None:
                ax.add_collection(PolyCollection(V[..., [i, j]], facecolor=COL['SS'], edgecolor='none', alpha=0.25, zorder=2))
            continue
        a, b = m['a'], m['b']
        w = lw * (2.2 if m['role'] in ('chord', 'girder', 'eave beam') else 1.6 if m['role'] in ('column', 'post') else 1.0)
        ax.plot([a[i], b[i]], [a[j], b[j]], color=COL[m['group']], lw=w, ls='--' if m['assumed'] else '-', zorder=3, solid_capstyle='butt')
        if label and label(m):
            ax.text((a[i] + b[i]) / 2, (a[j] + b[j]) / 2, label(m), fontsize=6, color=COL[m['group']], ha='center', va='center',
                    bbox=dict(fc='white', ec='none', pad=0.3, alpha=0.85), zorder=5)

def grid_lines(ax, view, ext):
    if view in ('plan', 'xz'):
        for g, x in GX.items():
            if not ax.get_xlim()[0] <= x <= ax.get_xlim()[1] and view != 'plan': pass
            ax.axvline(x, color='#999', lw=0.5, ls='-.', zorder=1)
            ax.text(x, ext[1], g, ha='center', va='center', fontsize=7, bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#333'), zorder=6, clip_on=True)
    if view in ('plan', 'yz'):
        for g, y in GY.items():
            if view == 'plan': ax.axhline(y, color='#999', lw=0.5, ls='-.', zorder=1); ax.text(ext[0], y, g, ha='center', va='center', fontsize=7, bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#333'), zorder=6)
            elif ext[2] <= y <= ext[3]: ax.axvline(y, color='#999', lw=0.5, ls='-.', zorder=1); ax.text(y, ext[1], g, ha='center', va='center', fontsize=7, bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#333'), zorder=6)

def levels(ax, x0, items):
    for name, z in items:
        ax.axhline(z, color='#bbb', lw=0.4, zorder=1); ax.text(x0, z, f' {name} {z:+.2f}', fontsize=6, va='bottom', color='#555')

def legend(ax):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=c, lw=2, label=l) for l, c in (('Bar truss 2F', COL['BAR']), ('Common roof', COL['CR']), ('Carports', COL['CP']), ('Spiral stair', COL['SS']), ('Main stair', COL['MS']))]
    h.append(Line2D([], [], color='k', lw=1.5, ls='--', label='[ASSUMED] not in DAE'))
    ax.legend(handles=h, loc='lower right', fontsize=7, framealpha=0.95)

def dims(ax, vals, y, fmt='{:.2f}', below=True):
    for a, b in zip(vals[:-1], vals[1:]):
        ax.annotate('', (a, y), (b, y), arrowprops=dict(arrowstyle='<->', lw=0.5, color='#333'))
        ax.text((a + b) / 2, y + (-0.35 if below else 0.15), fmt.format(b - a), ha='center', fontsize=6)

def title(fig, t, sub=''):
    fig.text(0.01, 1.0, t, fontsize=13, weight='bold', va='bottom', transform=fig.transFigure)
    fig.text(0.01, 0.995, 'S-2000 Head Office · Phase 3 steel BIM · STOP 1 for confirmation · geometry measured on S2000_HQ_lite3.dae · ' + sub, fontsize=8, va='top', color='#444')

# ---------------------------------------------------------------- 1 GRID PLAN
fig, ax = plt.subplots(figsize=(17, 14.2)); fig.subplots_adjust(top=0.95, bottom=0.04)
xl, yl = (-8, 35.5), (-4, 35)
arch_bg(ax, 'plan', xl, yl, zcut=0.8)
draw(ax, 'plan', lambda m: m['role'] not in ('joist',) and m['mark'] not in ('RJ', 'FJ', 'XR', 'GP', 'PU', 'BT', 'DK1'))
draw(ax, 'plan', lambda m: m['mark'] in ('FJ',), lw=0.6)
draw(ax, 'plan', lambda m: m['mark'] in ('PU', 'XR'), lw=0.6)
for m in M:
    if m['role'] == 'column' or (m['role'] == 'post' and m['group'] == 'BAR' and m['mark'] == 'PM'):
        a = m['a']; ax.plot(a[0], a[1], 's' if m['group'] != 'CR' or m['mark'] != 'RC' else 'o', ms=6 if m['mark'] != 'KC' else 4,
                            mfc='white' if m['assumed'] else COL[m['group']], mec=COL[m['group']], mew=1.4, zorder=6)
        if m['role'] == 'column': ax.text(a[0] + 0.25, a[1] + 0.25, m['mark'] + ('*' if m['assumed'] else ''), fontsize=6.5, color=COL[m['group']], zorder=7)
for x0, y0, nm in ((4.05, 1.05, 'RC pier 300x2110\n(by others)'), (23.25, 1.05, 'RC pier 300x2110\n(by others)')):
    ax.add_patch(plt.Rectangle((x0 - 0.15, 0), 0.3, 2.11, fc='#888', ec='k', zorder=6)); ax.text(x0 + 0.3, 1.3, nm, fontsize=6.5, zorder=7)
grid_lines(ax, 'plan', (-7.5, 34.6))
dims(ax, list(GX.values()), -2.6, '{:.2f}')
dims(ax, [-1.90, 29.20], -3.5)
ax.text(13.65, -3.3, 'bar overall 31.10', ha='center', fontsize=7)
yv = list(GY.values())
for a, b in zip(yv[:-1], yv[1:]):
    ax.annotate('', (-6.9, a), (-6.9, b), arrowprops=dict(arrowstyle='<->', lw=0.5)); ax.text(-6.7, (a + b) / 2, f'{b - a:.2f}', rotation=90, va='center', fontsize=6)
for t, xy in (('BAR 2F TRUSS (+3.19 .. +7.19)', (-1.6, 5.4)), ('COMMON ROOF (+4.19 .. +7.48)', (10.2, 27.0)), ('CARPORT L', (-6.2, 12)), ('CARPORT R', (28.2, 12)),
              ('SPIRAL STAIR', (14.6, -1.6)), ('MAIN STAIR', (10.1, 13.2)), ('BACK ANNEX', (21.0, 7.5)), ('existing factory  y 33.44 ->', (20, 34.2))):
    ax.text(*xy, t, fontsize=8, weight='bold', color='#222', zorder=8)
ax.annotate('N (Hat Yai) +x', (33.5, -2.2), (30.5, -2.2), arrowprops=dict(arrowstyle='->', lw=1.5), fontsize=8, va='center')
ax.text(-7.5, -3.7, 'ROAD (east)', fontsize=8); ax.text(-7.5, 34.6, 'FACTORY (west) +y', fontsize=8)
ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.set_xlabel('x (m)'); ax.set_ylabel('y (m)')
legend(ax)
ax.text(24.5, 31.0, 'Squares = columns/main posts (white = ASSUMED)\nCircles = round columns PIPE-165\nFloor joists, purlins and roof X-bracing thin lines\nGrid x 1..12 = bar truss nodes; y A..H', fontsize=7, bbox=dict(fc='white', ec='#999'))
title(fig, 'S1-01  STRUCTURAL GRID PLAN', 'all steel, plan projection')
fig.savefig(os.path.join(OUT, 'S1-01_grid_plan.png'), dpi=110, bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- 2 ELEVATIONS (bar: front, back, ends)
fig = plt.figure(figsize=(18, 15))
gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1.25], hspace=0.18, top=0.95, bottom=0.03, left=0.03, right=0.99)
axs = [fig.add_subplot(gs[0, :]), fig.add_subplot(gs[1, :]), fig.add_subplot(gs[2, 0]), fig.add_subplot(gs[2, 1])]
DEP = [(-1.0, 0.8), (5.3, 7.0), (-3.0, -0.5), (28.4, 31.0)]
lab = lambda m: m['pos'] if m['group'] == 'BAR' and m['role'] in ('post', 'diagonal') else None
for k, (ax, (nm, sel, view, xl)) in enumerate(zip(axs, [
        ('ELEVATION ON GRID A (front, road side) looking west', lambda m: m['group'] in ('BAR', 'SS') and (m['a'][1] < 0.5 and m['b'][1] < 0.5 or m['role'] in ('cross beam',) or m['group'] == 'SS'), 'xz', (-3, 30.5)),
        ('ELEVATION ON GRID B (back, factory side) looking east (drawn mirrored = same x direction)', lambda m: (m['group'] == 'BAR' and m['a'][1] > 5.5 and m['b'][1] > 5.5 and m['mark'] not in ('AB',)) or m['mark'] in ('C1', 'RC', 'G1') and m['a'][1] < 7, 'xz', (-3, 30.5)),
        ('END ELEVATION GRID 1 (Sadao end) looking north', lambda m: (m['group'] == 'BAR' and abs(m['a'][0] + 1.75) < 0.2 and abs(m['b'][0] + 1.75) < 0.2) or (m['group'] == 'CP' and m['a'][0] < 0 and abs(m['a'][1] - 0.2) < 0.2 and abs(m['b'][1] - 0.2) < 0.3), 'yz', (-1, 9)),
        ('END ELEVATION GRID 12 (Hat Yai end) looking south', lambda m: (m['group'] == 'BAR' and abs(m['a'][0] - 29.05) < 0.2 and abs(m['b'][0] - 29.05) < 0.2) or (m['mark'] == 'AB'), 'yz', (-1, 9))])):
    yl = (-0.4, 8.2)
    arch_bg(ax, view, xl, yl, depth=DEP[k])
    draw(ax, view, sel, label=lab)
    if view == 'xz':
        grid_lines(ax, 'xz', (0, 7.9)); dims(ax, list(GX.values()), 0.25, '{:.2f}', below=False)
        for x in (4.05, 23.25):
            if 'GRID A' in nm: ax.add_patch(plt.Rectangle((x - 0.15, 0), 0.3, 3.19, fc='#888', ec='k', zorder=4)); ax.text(x + 0.2, 1.5, 'RC pier', fontsize=6)
        if 'GRID A' in nm:
            ax.annotate('', (4.05, 1.0), (23.25, 1.0), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text(13.65, 1.1, 'front truss span 19.20 (cantilevers 5.80 each end)', ha='center', fontsize=7)
        else:
            ax.annotate('', (9.85, 1.0), (17.45, 1.0), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text(13.65, 1.1, 'back truss span 7.60 on C1 (cantilevers 11.60 each end)', ha='center', fontsize=7)
    else:
        grid_lines(ax, 'yz', (0, 7.9, xl[0], xl[1]))
    levels(ax, xl[0], [('road', 0.0), ('1F', 0.59), ('BC u/s', 3.19), ('2F', 3.69), ('TC u/s', 6.79), ('TC top', 7.19)])
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal'); ax.set_title(nm, loc='left', fontsize=10, weight='bold')
legend(axs[0])
title(fig, 'S1-02  BAR ELEVATIONS (all four sides)', 'chord centrelines +3.39 / +6.99, truss depth 3.60')
fig.savefig(os.path.join(OUT, 'S1-02_bar_elevations.png'), dpi=100, bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- 3 TRUSS LAYOUT (schematic with sections)
fig, axs = plt.subplots(3, 1, figsize=(18, 12)); fig.subplots_adjust(top=0.95, bottom=0.01, hspace=0.12)
prof_short = lambda p: p.replace('x10x16', '').replace('x10x15', '').replace('x8x12', '').replace('x8x13', '').replace('x6.5x9', '').replace('x5.5x8', '').replace('x5x7', '')
for ax, (nm, ysel) in zip(axs[:2], (('FRONT TRUSS  grid A  (y 0.15)', lambda y: y < 3), ('BACK TRUSS  grid B  (y 6.05)', lambda y: y > 3))):
    for m in M:
        if m['group'] != 'BAR' or m['role'] not in ('chord', 'post', 'diagonal'): continue
        if not (ysel(m['a'][1]) and ysel(m['b'][1])): continue
        a, b = m['a'], m['b']
        ax.plot([a[0], b[0]], [a[2], b[2]], color='#1f5fa8' if not m['assumed'] else '#d97706', lw=3.5 if m['role'] == 'chord' else 2.2, ls='--' if m['assumed'] else '-')
        if m['role'] != 'chord':
            fr = 0.5 if m['role'] == 'post' else (0.25 if a[2] < b[2] else 0.75)
            ax.text(a[0] + (b[0] - a[0]) * fr + (0.08 if m['role'] == 'post' else 0), a[2] + (b[2] - a[2]) * (0.72 if m['role'] == 'post' else fr), f"{m['pos']}\n{prof_short(m['profile'])}", fontsize=6.3, ha='left' if m['role'] == 'post' else 'center', va='center',
                    bbox=dict(fc='white', ec='none', alpha=0.85, pad=0.2))
    ax.text(13.6, 7.25, 'TOP CHORD  ' + ('TC1' if 'FRONT' in nm else 'TC2') + '  H-390x300x10x16  (ring beam 300x400 in DAE)', ha='center', fontsize=7.5, weight='bold')
    ax.text(13.6, 2.95, 'BOTTOM CHORD  ' + ('BC1' if 'FRONT' in nm else 'BC2') + '  H-390x300x10x16  (ring beam 300x400 in DAE)', ha='center', fontsize=7.5, weight='bold')
    sup = [(4.05, 'RC pier'), (23.25, 'RC pier')] if 'FRONT' in nm else [(9.85, 'C1'), (17.45, 'C1')]
    for x, t in sup:
        ax.plot([x - 0.3, x, x + 0.3, x - 0.3], [3.0, 3.19, 3.0, 3.0], 'k-', lw=1.2); ax.text(x, 2.75, t, ha='center', fontsize=7)
    for g, x in GX.items():
        ax.text(x, 7.7, g, ha='center', va='center', fontsize=7, bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#333')); ax.axvline(x, color='#ccc', lw=0.4, zorder=0)
    dims(ax, list(GX.values()), 2.45, '{:.2f}', below=False)
    if 'BACK' in nm:
        ax.text(13.65, 5.0, 'open to common space (no diagonals in DAE or proposed)\nchords span 7.60 between C1', ha='center', fontsize=7, color='#666')
    ax.set_xlim(-3, 30.5); ax.set_ylim(2.2, 8.0); ax.set_aspect('equal'); ax.set_title(nm, loc='left', fontsize=10, weight='bold'); ax.axis('off')
ax = axs[2]
for m in M:
    if m['group'] != 'BAR' or m['role'] not in ('chord', 'cross beam', 'joist'): continue
    if m['role'] == 'chord' and m['a'][2] > 5: continue
    if m['role'] == 'cross beam' and m['a'][2] > 5: continue
    if m['mark'] == 'RJ': continue
    a, b = m['a'], m['b']
    ax.plot([a[0], b[0]], [a[1], b[1]], color='#1f5fa8' if not m['assumed'] else '#d97706', lw=3 if m['role'] == 'chord' else 2 if m['role'] == 'cross beam' else 1, ls='--' if m['assumed'] else '-')
    if m['role'] == 'cross beam': ax.text(a[0] + 0.1, 3.1, f"{m['pos']} {prof_short(m['profile'])}", rotation=90, fontsize=6, va='center')
ax.text(1.2, 2.35, 'FJ  H-200x100 @ 1.475 [ASSUMED]', fontsize=7, color='#d97706')
for g, x in GX.items(): ax.text(x, 6.8, g, ha='center', va='center', fontsize=7, bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#333'))
ax.set_xlim(-3, 30.5); ax.set_ylim(-0.6, 7.2); ax.set_aspect('equal'); ax.axis('off')
ax.set_title('2F FLOOR FRAMING PLAN (+3.59 top of steel, deck 0.9 + RC 100 to +3.69). Roof framing the same at +7.19 with RJ H-150x75 and XT H-300x150 [ASSUMED]', loc='left', fontsize=10, weight='bold')
title(fig, 'S1-03  BAR TRUSS LAYOUT', 'blue = measured in DAE, orange dashed = ASSUMED (back diagonals hidden inside the 300 mm wall panels)')
fig.savefig(os.path.join(OUT, 'S1-03_truss_layout.png'), dpi=100, bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- 4 COMMON ROOF + CARPORT + STAIRS
fig = plt.figure(figsize=(18, 20))
ax1 = fig.add_axes([0.03, 0.70, 0.94, 0.25]); ax2 = fig.add_axes([0.03, 0.40, 0.45, 0.26]); ax3 = fig.add_axes([0.52, 0.40, 0.45, 0.26])
ax4 = fig.add_axes([0.03, 0.05, 0.45, 0.30]); ax5 = fig.add_axes([0.52, 0.05, 0.45, 0.30])
arch_bg(ax1, 'yz', (5, 34), (-0.4, 8.2), depth=(8.8, 10.6))
draw(ax1, 'yz', lambda m: (m['group'] == 'CR' and m['a'][0] < 13.6 and m['b'][0] < 13.7 and m['mark'] not in ('PU', 'XR', 'GP', 'BT', 'RF')) or (m['group'] == 'MS'), label=lambda m: m['mark'] if m['role'] in ('column', 'girder', 'eave beam', 'post') else None)
grid_lines(ax1, 'yz', (0, 7.95, 5, 34.2)); levels(ax1, 5.2, [('1F', 0.59), ('girder top', 4.19), ('eave', 6.79), ('ridge', 7.48)])
ax1.text(28.3, 5.3, 'C/RC at y 33.00 [ASSUMED]\nDAE eave beam cantilevers 9.96 m\npast the last column (y 23.22)', fontsize=7, color=COL['CR'])
ax1.set_xlim(5, 34.2); ax1.set_ylim(-0.4, 8.2); ax1.set_aspect('equal'); ax1.set_title('COMMON ROOF SIDE ELEVATION ON GRID 5 (x 9.57..9.94) looking east, incl. main stair', loc='left', fontsize=10, weight='bold')
arch_bg(ax2, 'xz', (8.5, 19), (-0.4, 8.2), depth=(14.2, 15.4))
draw(ax2, 'xz', lambda m: m['group'] == 'CR' and (abs(m['a'][1] - 14.8) < 0.45 or (m['role'] in ('column', 'girder') and abs(m['a'][1] - 15) < 0.5)) and m['mark'] not in ('PU', 'BT', 'GP'), label=lambda m: m['mark'] if m['role'] in ('column', 'rafter', 'post') else None)
for m in M:
    if m['mark'] in ('PU', 'EB'): ax2.plot(m['a'][0], m['a'][2], 's' if m['mark'] == 'EB' else 'o', ms=8 if m['mark'] == 'EB' else 3, color=COL['CR'])
grid_lines(ax2, 'xz', (0, 7.95)); levels(ax2, 8.6, [('1F', 0.59), ('4.19', 4.19), ('eave', 6.79), ('ridge', 7.48)])
ax2.set_xlim(8.5, 19); ax2.set_ylim(-0.4, 8.2); ax2.set_aspect('equal'); ax2.set_title('COMMON ROOF CROSS SECTION AT GRID D (y 14.8)', loc='left', fontsize=10, weight='bold')
arch_bg(ax3, 'plan', (8.5, 19), (5.5, 34))
draw(ax3, 'plan', lambda m: m['group'] == 'CR' and m['a'][2] > 6.0 and m['mark'] not in ('GP', 'BT'))
for m in M:
    if m['mark'] in ('RC',): ax3.plot(m['a'][0], m['a'][1], 'o', mfc='white' if m['assumed'] else COL['CR'], mec=COL['CR'], ms=6)
ax3.set_xlim(8.5, 19); ax3.set_ylim(5.5, 34); ax3.set_aspect('equal'); ax3.set_title('COMMON ROOF FRAMING PLAN (+6.8..+7.5)', loc='left', fontsize=10, weight='bold')
for g, y in GY.items():
    if y > 5.5: ax3.text(18.6, y, g, fontsize=7, bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec='#333'))
arch_bg(ax4, 'yz', (-0.6, 24.2), (-0.4, 4.0), depth=(-2.0, -1.0))
draw(ax4, 'yz', lambda m: m['group'] == 'CP' and m['a'][0] < 10 and (abs(m['a'][0] + 1.4) < 0.1 or m['role'] in ('beam',)), label=lambda m: m['mark'] if m['role'] == 'column' else None)
dims(ax4, [0.2, 6.0, 11.8, 17.6, 23.4], 0.4, below=False)
ax4.set_xlim(-0.6, 24.2); ax4.set_ylim(-0.4, 4.0); ax4.set_aspect('equal'); ax4.set_title('CARPORT L  ELEVATION ON INNER COLUMN LINE x -1.40 (R carport mirrored at x 28.70)', loc='left', fontsize=10, weight='bold')
ax4b = fig.add_axes([0.03, 0.005, 0.2, 0.045]); ax4b.axis('off')
arch_bg(ax5, 'xz', (-7, 1), (-0.4, 4.0), depth=(5.6, 6.4))
draw(ax5, 'xz', lambda m: m['group'] == 'CP' and m['a'][0] < 10 and (abs(m['a'][1] - 6.0) < 0.1 and abs(m['b'][1] - 6.0) < 0.1 or m['role'] in ('beam', 'gutter')), label=lambda m: m['mark'])
for m in M:
    if m['group'] == 'CP' and m['a'][0] < 10 and m['role'] in ('beam', 'gutter'): ax5.plot(m['a'][0], m['a'][2], 's', color=COL['CP'], ms=6)
ax5.set_xlim(-7, 1); ax5.set_ylim(-0.4, 4.0); ax5.set_aspect('equal'); ax5.set_title('CARPORT SECTION AT y 6.00 (rafter slope 2.94 -> 2.41 to the building)', loc='left', fontsize=10, weight='bold')
title(fig, 'S1-04  COMMON ROOF + CARPORT', 'orange dashed/white = ASSUMED')
fig.savefig(os.path.join(OUT, 'S1-04_common_roof_carport.png'), dpi=100, bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- 5 STAIRS
fig, axs = plt.subplots(1, 3, figsize=(18, 6)); fig.subplots_adjust(top=0.93)
for ax, view in zip(axs[:2], ('plan', 'xz')):
    xl = (9.5, 16.2); yl = (-3.2, 1.8) if view == 'plan' else (-0.2, 5.0)
    arch_bg(ax, view, xl, yl, zcut=0.4 if view == 'plan' else None)
    draw(ax, view, lambda m: m['group'] in ('SS',) or (m['group'] == 'BAR' and m['mark'] in ('BC1', 'PM', 'PS') and m['a'][1] < 0.3 and 9 < m['a'][0] < 13))
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect('equal')
axs[0].plot(12.82, -0.40, 'k+', ms=10); axs[0].text(12.9, -0.3, 'centre (12.82, -0.40)', fontsize=7)
axs[0].set_title('SPIRAL STAIR PLAN (18 treads, U 180°, r 0.90..2.86)', loc='left', fontsize=10, weight='bold')
axs[1].set_title('SPIRAL STAIR ELEVATION (front, looking west)', loc='left', fontsize=10, weight='bold')
levels(axs[1], 9.5, [('ground', 0.14), ('2F', 3.69)])
ax = axs[2]
arch_bg(ax, 'yz', (5.5, 16), (-0.2, 5))
draw(ax, 'yz', lambda m: m['group'] == 'MS' or (m['group'] == 'BAR' and m['mark'] == 'BC2' or m['mark'] == 'C1' and m['a'][0] < 12), label=lambda m: m['pos'] if m['group'] == 'MS' else None)
ax.set_xlim(5.5, 16); ax.set_ylim(-0.2, 5); ax.set_aspect('equal'); levels(ax, 5.6, [('1F', 0.59), ('landing', 2.24), ('2F', 3.69)])
ax.set_title('MAIN STAIR SECTION x 10.90 (central spine)', loc='left', fontsize=10, weight='bold')
title(fig, 'S1-05  STAIRS', 'spiral = folded-plate stair: helical side plates (outer 1470 deep, inner 1270 deep) + tread boxes')
fig.savefig(os.path.join(OUT, 'S1-05_stairs.png'), dpi=100, bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- 6 MEMBER TABLE
rows = collections.OrderedDict()
for m in M:
    if m.get('nonstructural') or m['role'] == 'deck': continue
    meas = '30x52 rib' if m['mark'] == 'PU' else m['measured']
    k = (m['group'], m['mark'], meas if m['group'] not in ('SS', 'CR') or m['mark'] not in ('ST', 'SO', 'SI', 'SR', 'SL', 'GP') else '(per piece)', m['profile'], m['assumed'])
    r = rows.setdefault(k, dict(n=0, L=[], kg=0, role=m['role'], note=m['note']))
    r['n'] += 1; r['L'].append(m['L']); r['kg'] += m['kg']
GN = dict(BAR='Bar 2F truss', CR='Common roof', CP='Carports', SS='Spiral stair', MS='Main stair')
tab = []
for (g, mk, meas, prof, asm), r in rows.items():
    L = r['L']; Ls = f'{min(L):.2f}' if max(L) - min(L) < 0.02 else f'{min(L):.2f}-{max(L):.2f}'
    if g == 'SS': Ls = '-'
    if mk == 'GP': Ls = '0.15x0.15'
    tab.append([GN[g], mk, r['role'], meas or '-', prof, Ls, str(r['n']), f"{r['kg']:,.0f}", '[ASSUMED]' if asm else 'DAE'])
tot = sum(m['kg'] for m in M)
fig, ax = plt.subplots(figsize=(17, 0.28 * len(tab) + 1.8)); ax.axis('off'); fig.subplots_adjust(top=0.96, bottom=0.01, left=0.01, right=0.99)
t = ax.table(cellText=tab + [['TOTAL', '', '', '', '', '', str(sum(int(r[6]) for r in tab)), f'{tot:,.0f}', '']],
             colLabels=['Group', 'Mark', 'Role', 'Measured in DAE (mm)', 'Proposed section', 'Length (m)', 'Qty', 'Weight (kg)', 'Source'],
             loc='upper left', cellLoc='left', colWidths=[0.09, 0.05, 0.08, 0.22, 0.15, 0.09, 0.04, 0.08, 0.07])
t.auto_set_font_size(False); t.set_fontsize(7.5); t.scale(1, 1.25)
for (i, j), c in t.get_celld().items():
    if i == 0: c.set_facecolor('#1f2937'); c.get_text().set_color('white'); c.get_text().set_weight('bold')
    elif i <= len(tab) and tab[i - 1][8] == '[ASSUMED]': c.set_facecolor('#fff4e0')
    if i == len(tab) + 1: c.get_text().set_weight('bold')
title(fig, 'S1-06  MEMBER TABLE', f'{len(M)} members, {tot/1000:.1f} t (spiral weight from DAE surface area x plate t). Orange rows = ASSUMED')
fig.savefig(os.path.join(OUT, 'S1-06_member_table.png'), dpi=110, bbox_inches='tight'); plt.close(fig)
json.dump(tab, open(os.path.join(OUT, 'member_table.json'), 'w'), indent=0)

# ---------------------------------------------------------------- 7 ASSUMPTIONS TABLE
AS = [l.rstrip('\n').split(' | ') for l in open(os.path.join(SD, 'ASSUMPTIONS.md'), encoding='utf-8') if l.startswith('| S') or l.startswith('| L') or l.startswith('| G') or l.startswith('| D') or l.startswith('| F') or l.startswith('| C')]
AS = [[c.strip(' |') for c in r] for r in AS if not r[0].startswith('| ID')]
import textwrap
WR = [6, 30, 78, 62]
AS2 = [['\n'.join(textwrap.wrap(c, w)) or ' ' for c, w in zip(r, WR)] for r in AS]
nl = [max(c.count('\n') + 1 for c in r) for r in AS2]
H = 0.22 * (sum(nl) + 1) + 1.0
fig, ax = plt.subplots(figsize=(17, H)); ax.axis('off'); fig.subplots_adjust(top=1 - 0.6 / H, bottom=0.01, left=0.01, right=0.99)
t = ax.table(cellText=AS2, colLabels=['ID', 'Item', 'Value [ASSUMED]', 'Basis / note'], loc='upper left', cellLoc='left', colWidths=[0.04, 0.17, 0.44, 0.35])
t.auto_set_font_size(False); t.set_fontsize(7.5)
unit = 1.0 / (sum(nl) + 1)
for (i, j), c in t.get_celld().items():
    c.set_height(unit * (1 if i == 0 else nl[i - 1]))
    if i == 0: c.set_facecolor('#1f2937'); c.get_text().set_color('white'); c.get_text().set_weight('bold')
    elif i % 2: c.set_facecolor('#f5f5f5')
title(fig, 'S1-07  DESIGN ASSUMPTIONS [ASSUMED] (all values to be confirmed)', 'from structure/ASSUMPTIONS.md')
fig.savefig(os.path.join(OUT, 'S1-07_assumptions.png'), dpi=110, bbox_inches='tight'); plt.close(fig)
print('ok', len(tab), 'rows', round(tot), 'kg')
