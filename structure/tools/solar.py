"""PV study: annual direct-sun shading on the south-facing roofs, from the DAE model (model/geo.json + geo.bin).
Frame: +x = true north, +y = true west, z up (DESIGN_STATE). Hat Yai 7.00 N, 100.47 E, UTC+7.
Writes structure/out/pv/shade_map.png and pv/shade.json. Panel layout + structural check: pv_layout.py."""
import os, json, math
import numpy as np, trimesh
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SD = os.path.join(ROOT, 'structure', 'c') if os.environ.get('S2K_OPT') == 'C' else os.path.join(ROOT, 'structure')   # option C writes to structure/c
MD = os.path.join(ROOT, 'model_c' if os.environ.get('S2K_OPT') == 'C' else 'model')
OUT = os.path.join(SD, 'out', 'pv'); os.makedirs(OUT, exist_ok=True)
g = json.load(open(os.path.join(MD, 'geo.json'))); bin_ = open(os.path.join(MD, 'geo.bin'), 'rb').read()
TR = []
for ch in g['chunks']:
    if ch['ty'] == 'glass': continue                     # skylight / windows do not block (conservative for the panels)
    q = np.frombuffer(bin_, np.uint16, ch['n'] * 3, ch['p']).reshape(-1, 3).astype(float)
    v = np.array(ch['mn']) + q / 65535 * np.array(ch['ex'])
    idx = np.frombuffer(bin_, np.uint32 if ch['b'] else np.uint16, ch['c'], ch['i'])
    TR.append(v[idx].reshape(-1, 3, 3))
T = np.concatenate(TR); T = T[T[:, :, 2].max(1) > 1.5]          # only geometry above +1.5 can shade a roof
mesh = trimesh.Trimesh(vertices=T.reshape(-1, 3), faces=np.arange(len(T) * 3).reshape(-1, 3), process=False)
RI = trimesh.ray.ray_pyembree.RayMeshIntersector(mesh)

def sun_positions(lat=7.00, lon=100.47, tz=7, step_days=4, step_min=15):
    out = []
    for doy in range(1, 366, step_days):
        g_ = 2 * math.pi / 365 * (doy - 1)
        eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g_) - 0.032077 * math.sin(g_) - 0.014615 * math.cos(2 * g_) - 0.040849 * math.sin(2 * g_))
        dec = 0.006918 - 0.399912 * math.cos(g_) + 0.070257 * math.sin(g_) - 0.006758 * math.cos(2 * g_) + 0.000907 * math.sin(2 * g_) - 0.002697 * math.cos(3 * g_) + 0.00148 * math.sin(3 * g_)
        for mins in range(5 * 60, 19 * 60, step_min):
            tst = mins + eqt + 4 * lon - 60 * tz; ha = math.radians(tst / 4 - 180); la = math.radians(lat)
            cz = math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha); alt = math.asin(max(-1, min(1, cz)))
            if alt < math.radians(3): continue
            az = math.atan2(math.sin(ha), math.cos(ha) * math.sin(la) - math.tan(dec) * math.cos(la)) + math.pi   # from north, clockwise
            d = np.array([math.cos(alt) * math.cos(az), -math.cos(alt) * math.sin(az), math.sin(alt)])          # north -> +x, east -> -y
            am = 1 / math.sin(alt); dni = 1353 * 0.7 ** (am ** 0.678)                                               # Meinel clear sky
            out.append((doy, mins, d, dni))
    return out
SUN = sun_positions()

def surface_points(x0, x1, y0, y1, step=0.25):
    xs = np.arange(x0 + step / 2, x1, step); ys = np.arange(y0 + step / 2, y1, step); X, Y = np.meshgrid(xs, ys, indexing='ij')
    o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, 20.0)]
    loc, ir, _ = RI.intersects_location(o, np.tile([0, 0, -1.0], (len(o), 1)), multiple_hits=False)
    z = np.full(len(o), np.nan); z[ir] = loc[:, 2]
    return X, Y, z.reshape(X.shape)

def shade(P, normal):
    """fraction of annual clear-sky beam energy lost to shading, per point (panel plane normal = roof normal)."""
    tot = np.zeros(len(P)); lost = np.zeros(len(P)); orig = P + normal * 0.12      # panel ~120 mm above the sheet
    for doy, mins, d, dni in SUN:
        ci = float(np.dot(d, normal))
        if ci <= 0: continue
        e = dni * ci; tot += e
        hit = RI.intersects_any(orig, np.tile(d, (len(orig), 1)))
        lost[hit] += e
    return lost / np.maximum(tot, 1e-9), tot
def nrm(tilt_deg, toward):                       # unit normal of a plane tilted toward 'toward' (horizontal unit vector)
    t = math.radians(tilt_deg); return np.array([toward[0] * math.sin(t), toward[1] * math.sin(t), math.cos(t)])

ZONES = {
    'common roof, south slope': dict(box=(9.95, 13.55, 6.30, 33.10), n=nrm(math.degrees(math.atan(0.34 / 3.86)), (-1, 0))),
    'north carport': dict(box=(29.45, 35.70, 0.20, 23.40), n=nrm(math.degrees(math.atan(0.54 / 6.04)), (-1, 0))),
    'common roof, north slope (ref.)': dict(box=(13.75, 17.35, 6.30, 33.10), n=nrm(math.degrees(math.atan(0.34 / 3.86)), (1, 0))),
}
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    res = {}
    fig, axs = plt.subplots(1, len(ZONES), figsize=(15, 9), gridspec_kw=dict(width_ratios=[(z['box'][1] - z['box'][0]) + 3 for z in ZONES.values()]))
    for ax, (name, zd) in zip(axs, ZONES.items()):
        X, Y, Z = surface_points(*zd['box']); ok = ~np.isnan(Z)
        P = np.c_[X[ok], Y[ok], Z[ok]]; s, tot = shade(P, zd['n'])
        S = np.full(X.shape, np.nan); S[ok] = s
        res[name] = dict(box=zd['box'], step=0.25, x=X[:, 0].round(3).tolist(), y=Y[0].round(3).tolist(), z=np.where(ok, Z, -1).round(3).tolist(),
                         shade=np.where(ok, S, -1).round(4).tolist(), kwh_m2_beam=round(float(tot.mean() * 0.25 * 4 / 1000 * 15 / 60), 0),
                         mean_loss=round(float(np.nanmean(S)), 4))
        im = ax.pcolormesh(Y, X, S * 100, vmin=0, vmax=30, cmap='magma_r', shading='nearest')
        ax.set_aspect('equal'); ax.invert_xaxis(); ax.set_title(f'{name}\nmean loss {np.nanmean(S) * 100:.1f} %', fontsize=9)
        ax.set_xlabel('y (m, + = west)'); ax.set_ylabel('x (m, + = north)')
        print(name, 'points', ok.sum(), 'mean shading loss %.2f %%' % (np.nanmean(S) * 100), 'max %.1f %%' % (np.nanmax(S) * 100))
    fig.colorbar(im, ax=axs, label='annual direct-sun loss (%)', shrink=0.6)
    fig.savefig(os.path.join(OUT, 'shade_map.png'), dpi=110, bbox_inches='tight')
    json.dump(res, open(os.path.join(OUT, 'shade.json'), 'w'))
