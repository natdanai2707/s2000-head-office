"""Option C structure, STOP 1 package (Phase 1 check + Phase 2 layout proposal).
Reads the C architecture (design/fengshui/options.json rooms, model_c/steel.json as built by option_c.py) and draws
the proposed C structural layout: 12-bay truss on P12, supports moved onto truss nodes, back truss, carports, stairs.
Usage: python3 structure/c/tools/stop1_c.py  ->  structure/c/stop1/*.png"""
import os, json
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Polygon
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'structure', 'c', 'stop1'); os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'font.family': ['DejaVu Sans', 'Loma'], 'font.size': 8})
OPT = json.load(open(os.path.join(ROOT, 'design', 'fengshui', 'options.json')))['opts']['C']
R1 = [r for r in OPT['rooms'] if r.get('fl') == 1]; R2 = [r for r in OPT['rooms'] if r.get('fl') == 2]

P12 = [round(-1.75 + k * 30.80 / 12, 3) for k in range(13)]
YF, YB, ZB, ZT = 0.15, 6.05, 3.39, 6.99
OPEN = (9.9, 17.4)                                  # back plane open over the hall (no back posts / diagonals)
# supports: old (model_c as built) and proposed
OLD = dict(pier=[4.05, 23.25], C1=[9.85, 17.45], C4=[1.15, 4.05, 6.95, 20.35, 23.25, 26.15])
NEW = dict(pier=[P12[2], P12[10]], C1=[9.85, 17.45], C4=[P12[1], P12[2], P12[3], P12[9], P12[10], P12[11]])
BACKX = sorted([x for x in P12 if not (OPEN[0] < x < OPEN[1])] + NEW['C1'])
BLUE, RED, GREEN, GREY, ORG, PUR = '#1f5fa8', '#c2410c', '#15803d', '#9ca3af', '#d97706', '#7c3aed'

def rooms(ax, R, ls='-', lab=True):
    for r in R:
        x0, x1, y0, y1 = r['r']
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fill=False, ec='#9ca3af', lw=0.6, ls=ls, zorder=1))
        if lab and r.get('n') and (x1 - x0) > 2.2: ax.text((x0 + x1) / 2, (y0 + y1) / 2, r['n'], ha='center', va='center', fontsize=6.5, color='#6b7280', zorder=1)

def grid(ax, y0, y1, lab_y):
    for k, x in enumerate(P12):
        ax.plot([x, x], [y0, y1], color='#cbd5e1', lw=0.6, ls=(0, (6, 3)), zorder=0)
        ax.text(x, lab_y, f'{k + 1}', ha='center', va='center', fontsize=7.5, weight='bold', color=BLUE,
                bbox=dict(boxstyle='circle,pad=0.25', fc='white', ec=BLUE, lw=0.8), zorder=5)
        ax.text(x, lab_y - 0.9, f'{x:.3f}', ha='center', va='center', fontsize=5.8, color=BLUE, zorder=5)

def col(ax, x, y, c, s=0.32, old=False):
    if old: ax.plot(x, y, 'x', color=RED, ms=7, mew=1.6, zorder=6)
    else: ax.add_patch(Rectangle((x - s / 2, y - s / 2), s, s, fc=c, ec='black', lw=0.6, zorder=6))

# ---------------------------------------------------------------- sheet 1: 1F plan, supports old vs proposed
fig, ax = plt.subplots(figsize=(16.5, 11.7))
ax.set_aspect('equal'); ax.set_xlim(-9, 36); ax.set_ylim(26.5, -5.2)
rooms(ax, R1)
ax.add_patch(Rectangle((-1.90, 0.0), 31.10, 6.25, fc='#dbeafe', ec=BLUE, lw=1.2, alpha=0.45, zorder=1))
ax.text(13.65, 0.55, 'BAR 2F (above)  x -1.90..29.20, y 0..6.25', ha='center', fontsize=8, color=BLUE, zorder=5)
grid(ax, -3.4, 26, -4.4)
for x in OLD['pier']: ax.add_patch(Rectangle((x - 0.15, 0.0), 0.30, 2.11, fc='none', ec=RED, lw=1.2, ls='--', zorder=6))
for x in NEW['pier']: ax.add_patch(Rectangle((x - 0.15, 0.0), 0.30, 2.11, fc='#64748b', ec='black', lw=0.8, zorder=6))
for x in OLD['C4']: col(ax, x, YB, None, old=True)
for x in NEW['C4']: col(ax, x, YB, BLUE)
for x in NEW['C1']: col(ax, x, YB, BLUE, s=0.36)
# common roof (unchanged): G1 girders + C2/C3
for x in (9.85, 17.45):
    ax.plot([x, x], [6.175, 23.45], color=GREEN, lw=2.0, zorder=3)
    for y in (15.0, 23.45): col(ax, x, y, GREEN)
ax.text(9.6, 18.5, 'G1 (common roof, unchanged)', rotation=90, fontsize=6.5, color=GREEN, va='center', ha='right')
# stairs
ax.add_patch(Rectangle((10.05, 6.30), 3.60, 2.55, fc='#f5d0fe', ec=PUR, lw=1, zorder=2)); ax.add_patch(Rectangle((13.65, 6.20), 2.50, 1.375, fc='#f5d0fe', ec=PUR, lw=1, ls='--', zorder=2))
ax.text(11.85, 7.6, 'U stair', ha='center', fontsize=7, color=PUR); ax.text(14.9, 6.9, '2F landing', ha='center', fontsize=6, color=PUR)
ax.add_patch(Circle((-3.45, 5.75), 1.30, fc='#f5d0fe', ec=PUR, lw=1, zorder=2)); ax.text(-3.45, 5.8, 'spiral', ha='center', fontsize=7, color=PUR)
# annex
ax.add_patch(Rectangle((17.35, 6.25), 2.925, 1.85, fc='none', ec=BLUE, lw=1, ls=':', zorder=2)); ax.text(18.8, 7.9, '2F WC annex', ha='center', fontsize=6, color=BLUE)
# carports (cut 8 Dec 2026): frames, column line
for x0, x1, y0, y1, xc, frames, newf in ((-6.53, -0.25, 7.25, 23.5, -2.00, [11.8, 17.6, 23.4], [7.55]), (27.67, 33.78, 5.9, 23.5, 29.30, [6.0, 11.8, 17.6, 23.4], [])):
    ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#ffedd5', ec=ORG, lw=1, alpha=0.6, zorder=1))
    for y in frames + newf:
        ax.plot([x0, x1], [y, y], color=ORG if y not in newf else RED, lw=2.2 if y in newf else 1.4, zorder=3); col(ax, xc, y, ORG if y not in newf else RED, s=0.28)
ax.text(-3.4, 24.6, 'south carport: roof y 7.25..23.5\nnew frame y 7.55 (red)', ha='center', fontsize=6.8, color=ORG)
ax.text(30.7, 24.6, 'north carport: roof y 5.9..23.5\nframes unchanged', ha='center', fontsize=6.8, color=ORG)
# legend
L = [Rectangle((0, 0), 1, 1, fc='#64748b', ec='black'), Rectangle((0, 0), 1, 1, fc='none', ec=RED, ls='--'), Rectangle((0, 0), 1, 1, fc=BLUE, ec='black'),
     plt.Line2D([], [], marker='x', color=RED, ls='', ms=7, mew=1.6), Rectangle((0, 0), 1, 1, fc=GREEN, ec='black'), Rectangle((0, 0), 1, 1, fc=RED, ec='black')]
ax.legend(L, ['RC pier, proposed (on truss node)', 'RC pier, now (off node)', 'steel column, proposed (C1 / C4)', 'C4 now (off node)',
              'common roof column (unchanged)', 'new carport frame'], loc='lower right', fontsize=7.5, framealpha=0.95)
ax.set_title('C-S1  Option C · 1F plan · supports moved onto the 12-bay truss nodes (P12 = -1.75 + k x 2.567)', fontsize=11, loc='left', weight='bold')
ax.text(-8.7, 26.2, 'Rooms: option C (fengshui options.json). Coordinates m: +x north (along the road), +y west (to the factory). Proposal for review, not designed.', fontsize=7, color='#6b7280')
ax.set_xticks([]); ax.set_yticks([])
fig.savefig(os.path.join(OUT, 'C-S1_supports_plan.png'), dpi=110, bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- sheet 2: front and back truss elevations
fig, axs = plt.subplots(2, 1, figsize=(16.5, 11.7))
def truss(ax, front):
    ax.set_aspect('equal'); ax.set_xlim(-3.5, 31); ax.set_ylim(-0.8, 9.6)
    ax.add_patch(Rectangle((-3.5, -0.8), 34.5, 0.8, fc='#e5e7eb', ec='none'))
    ax.plot([-1.90, 29.20], [ZB, ZB], color=BLUE, lw=3); ax.plot([-1.90, 29.20], [ZT, ZT], color=BLUE, lw=3)
    xs = P12 if front else BACKX
    for x in xs: ax.plot([x, x], [ZB, ZT], color=BLUE, lw=2.0 if x in P12 else 2.6)
    for k in range(0, 12, 2):
        x0, xm, x1 = P12[k], P12[k + 1], P12[k + 2]
        if not front and not (x1 <= OPEN[0] or x0 >= 18.7): continue
        if not front and 18.7 <= x0 < 19: continue                          # restroom door bay: Vierendeel
        ax.plot([x0, xm, x1], [ZB, ZT, ZB], color=BLUE, lw=1.6)
    if not front:
        ax.add_patch(Rectangle((OPEN[0], ZB), OPEN[1] - OPEN[0], ZT - ZB, fc='#fef3c7', ec='none', zorder=0))
        ax.text(13.65, 5.2, 'open to the hall: chords span 9.85..17.45 (7.6 m) between the C1 posts', ha='center', fontsize=8, color='#92400e')
        ax.text(20.07, 5.2, 'WC door bay\n(Vierendeel)', ha='center', fontsize=6.5, color='#92400e')
        for x in NEW['C4'] + NEW['C1']:
            ax.plot([x, x], [0.59, ZB - 0.2], color=BLUE, lw=2.4); ax.add_patch(Rectangle((x - 0.2, 0.55), 0.4, 0.06, fc='black'))
        for x in OLD['C4']: ax.plot(x, 1.8, 'x', color=RED, ms=7, mew=1.6)
        ax.text(1.15, 1.2, 'C4 in the\nmanager / eng wall', ha='center', fontsize=6.5); ax.text(23.917, 1.2, 'C4 in the server-room wall', ha='center', fontsize=6.5)
    else:
        for x in NEW['pier']: ax.add_patch(Rectangle((x - 0.15, 0.0), 0.3, ZB - 0.2, fc='#64748b', ec='black', lw=0.8))
        for x in OLD['pier']: ax.add_patch(Rectangle((x - 0.15, 0.0), 0.3, ZB - 0.2, fc='none', ec=RED, lw=1.2, ls='--'))
        ax.annotate('', (P12[2], 8.5), (-1.75, 8.5), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text(0.8, 8.75, 'cantilever 5.13 (was 5.80)', ha='center', fontsize=7.5)
        ax.annotate('', (P12[10], 8.5), (P12[2], 8.5), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text(13.65, 8.75, 'span 20.53 (was 19.20)', ha='center', fontsize=7.5)
        ax.annotate('', (29.05, 8.5), (P12[10], 8.5), arrowprops=dict(arrowstyle='<->', lw=0.8)); ax.text(26.48, 8.75, 'cantilever 5.13', ha='center', fontsize=7.5)
        for x, n in ((P12[2], 'CEO 20 A | CEO 20 B'), (P12[4], 'CEO 20 B | CEO 30'), (P12[7], 'CEO 30 | stair'), (P12[8], '| meeting 2F')):
            ax.text(x, 7.45, n, ha='center', fontsize=6.3, color='#6b7280')
    for k, x in enumerate(P12):
        ax.text(x, -0.4, f'{k + 1}', ha='center', va='center', fontsize=7, weight='bold', color=BLUE, bbox=dict(boxstyle='circle,pad=0.2', fc='white', ec=BLUE, lw=0.7))
    ax.text(-3.3, ZB, '+3.39', va='center', fontsize=7); ax.text(-3.3, ZT, '+6.99', va='center', fontsize=7)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(('C-S2a  Front truss (y 0.15, behind the glass): 13 equal posts, Lambda diagonals in each double bay, on 2 RC piers moved onto nodes 3 / 11' if front
                  else 'C-S2b  Back truss (y 6.05, in the walls): posts on P12 + over the C1 columns, 6 hidden C4 on nodes 2-4 / 10-12'), loc='left', fontsize=10, weight='bold')
truss(axs[0], True); truss(axs[1], False)
fig.savefig(os.path.join(OUT, 'C-S2_truss_elevations.png'), dpi=110, bbox_inches='tight'); plt.close(fig)

# ---------------------------------------------------------------- sheet 3: 2F plan, framing
fig, ax = plt.subplots(figsize=(16.5, 7.0))
ax.set_aspect('equal'); ax.set_xlim(-6, 31.5); ax.set_ylim(9.5, -3.6)
rooms(ax, R2)
grid(ax, -1.6, 8.6, -2.5)
ax.plot([-1.90, 29.20], [YF, YF], color=BLUE, lw=3); ax.plot([-1.90, 29.20], [YB, YB], color=BLUE, lw=3)
ax.plot([-1.75, -1.75], [YF, YB], color=BLUE, lw=3); ax.plot([29.05, 29.05], [YF, YB], color=BLUE, lw=3)
JX = sorted(set(P12[1:-1] + [round((a + b) / 2, 3) for a, b in zip(P12[:-1], P12[1:])]))
for x in JX: ax.plot([x, x], [YF, YB], color='#60a5fa', lw=1.0)
for x0, x1 in ((P12[0], P12[2]), (P12[8], P12[10]), (P12[10], P12[12])):
    ax.plot([x0, x1], [YF, YB], color=GREEN, lw=0.8, ls='--'); ax.plot([x0, x1], [YB, YF], color=GREEN, lw=0.8, ls='--')
for x in (17.45, P12[8], 20.175): ax.plot([x, x], [YB, 8.05], color=BLUE, lw=1.8)
ax.plot([17.45, 20.175], [8.05, 8.05], color=BLUE, lw=1.8)
ax.add_patch(Rectangle((13.65, 6.05), 2.50, 1.525, fc='#f5d0fe', ec=PUR, lw=1)); ax.text(14.9, 6.85, 'stair landing\nhung off back chord', ha='center', fontsize=6.3, color=PUR)
ax.add_patch(Circle((-3.45, 5.75), 1.30, fc='#f5d0fe', ec=PUR, lw=1)); ax.plot([-3.45, -1.85], [4.60, 4.60], color=PUR, lw=1.6); ax.plot([-3.45, -1.85], [5.70, 5.70], color=PUR, lw=1.6)
ax.text(-3.45, 7.6, 'spiral landing beams\nto end frame (node 1)', ha='center', fontsize=6.3, color=PUR)
ax.text(30.0, 3.1, 'floor joists FJ at every\nnode + mid-panel (1.28 m)\nroof braces (dashed)', fontsize=6.5, color=BLUE)
ax.set_title('C-S3  2F framing: chords y 0.15 / 6.05, joists along y at 1.283 m, 2F partitions on posts 3 / 5 / 8 / 9, WC annex brackets, stair landings', loc='left', fontsize=10, weight='bold')
ax.set_xticks([]); ax.set_yticks([])
fig.savefig(os.path.join(OUT, 'C-S3_2F_framing.png'), dpi=110, bbox_inches='tight'); plt.close(fig)
print('stop1 C sheets ->', OUT)
