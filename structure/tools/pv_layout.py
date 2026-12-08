"""PV layout on the common roof south slope: 3 landscape rows x 11 = 33 panels 2278x1134 (the 34th does not fit before the factory eave).
Reads out/pv/shade.json (solar.py), writes model/pv.json (viewer) + out/pv/PV_LAYOUT.png + out/pv/PV_REPORT.md."""
import os, json, math
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
OUT = os.path.join(SD, 'out', 'pv')
SH = json.load(open(os.path.join(OUT, 'shade.json')))['common roof, south slope']
RS = json.load(open(os.path.join(SD, 'calc', 'results.json')))
M = json.load(open(os.path.join(SD, 'model', 'members.json')))['members']
PL, PW, GAP = 2.278, 1.134, 0.020                      # panel long side (along y), short side (down the slope), clamp gap
XE, XR = 9.79, 13.65                                   # rafter eave / ridge (portal line)
_x = np.array(SH['x']); _z = np.array(SH['z']); _zm = np.array([np.median(r[r > 0]) for r in _z])   # measured roof sheet surface (DAE)
_k, _c = np.polyfit(_x, _zm, 1); SLOPE = math.atan(_k); cs = math.cos(SLOPE)
rows = [9.80 + i * (PW + GAP) * cs for i in range(3)]  # plan x of each row's low edge
Y0 = 6.30; NCOL = 11
zr = lambda x: _c + _k * x + 0.10 + 0.0175                      # sheet + 100 mm rails/L-feet + half panel
P = []
for r, x0 in enumerate(rows):
    for c in range(NCOL):
        y0 = Y0 + c * (PL + GAP); x1 = x0 + PW * cs
        P.append(dict(id=f'PV{r + 1}-{c + 1:02d}', x0=round(x0, 3), x1=round(x1, 3), y0=round(y0, 3), y1=round(y0 + PL, 3),
                      c=[round((x0 + x1) / 2, 3), round(y0 + PL / 2, 3), round(zr((x0 + x1) / 2), 3)], tilt=round(math.degrees(SLOPE), 1)))
x = np.array(SH['x']); y = np.array(SH['y']); S = np.array(SH['shade'])
for p in P:
    m = np.ix_((x >= p['x0']) & (x <= p['x1']), (y >= p['y0']) & (y <= p['y1'])); s = S[m]; s = s[s >= 0]
    p['loss'] = round(float(s.mean()), 4); p['loss_max'] = round(float(s.max()), 4)
n = len(P); area = n * PL * PW; kwp = n * 0.58
pu = [m for m in M if m['mark'] == 'PU' and XE - 0.1 < m['a'][0] < XR]
json.dump(dict(panels=P, panel=dict(L=PL, W=PW, t=0.035, kg=32.0, Wp=580), n=n, area_m2=round(area, 1), kWp=round(kwp, 2)),
          open(os.path.join(MD, 'pv.json'), 'w'), indent=1)
# ---------------- drawing
fig, ax = plt.subplots(figsize=(16.5, 5.2))
X, Y = np.meshgrid(x, y, indexing='ij'); Sm = np.where(S >= 0, S, np.nan)
im = ax.pcolormesh(Y, X, Sm * 100, vmin=0, vmax=30, cmap='magma_r', shading='nearest', alpha=0.85)
for p in P:
    ax.add_patch(Rectangle((p['y0'], p['x0']), PL, p['x1'] - p['x0'], fc='#1e3a8a', ec='white', lw=0.8, alpha=0.9))
    ax.text((p['y0'] + p['y1']) / 2, (p['x0'] + p['x1']) / 2, f"{p['loss'] * 100:.1f}%", color='white', ha='center', va='center', fontsize=6)
for m in pu: ax.plot([m['a'][1], m['b'][1]], [m['a'][0]] * 2, color='#16a34a', lw=1.2)
for m in M:
    if m['mark'] in ('RF',) and m['a'][0] < 13.7: ax.plot([m['a'][1]] * 2, [m['a'][0], m['b'][0]], color='#64748b', lw=1.5)
ax.axhline(XR, color='k', lw=1, ls='--'); ax.text(6.4, XR + 0.08, 'ridge', fontsize=7)
ax.axhline(XE, color='k', lw=1); ax.text(6.4, XE - 0.22, 'eave / portal post line', fontsize=7)
ax.axvline(31.9, color='#b91c1c', lw=1.2, ls=':'); ax.text(31.95, 12.0, 'factory eave\n(shade)', color='#b91c1c', fontsize=7)
ax.set_xlim(33.4, 5.8); ax.set_ylim(9.3, 13.9); ax.set_aspect('equal')
ax.set_xlabel('y (m)  <- west (factory)          east (bar) ->'); ax.set_ylabel('x (m), + = north')
ax.set_title(f'PV on the common roof south slope: {n} panels {PL * 1000:.0f}x{PW * 1000:.0f} = {area:.1f} m2, ~{kwp:.1f} kWp (580 Wp [ASSUMED]); '
             f'tilt {math.degrees(SLOPE):.1f} deg to the south; mean direct-sun loss {np.mean([p["loss"] for p in P]) * 100:.1f} %', fontsize=9)
fig.colorbar(im, ax=ax, label='annual direct-sun loss (%)', shrink=0.8, pad=0.01)
fig.savefig(os.path.join(OUT, 'PV_LAYOUT.png'), dpi=130, bbox_inches='tight')
print('panels', n, 'area', round(area, 1), 'kWp', round(kwp, 1), 'mean loss %.2f %%' % (np.mean([p['loss'] for p in P]) * 100), 'worst %.1f %%' % (max(p['loss'] for p in P) * 100))
