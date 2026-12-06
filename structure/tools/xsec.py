"""Redesign-light section library: rolled (TIS/JIS + SYS thin series), castellated, cellular, build-up (plate girder) and
open-web truss joists. Every section is a dict compatible with structure/tools/sections.py (mm units) plus:
  kind: 'R' rolled | 'CAS' castellated | 'CEL' cellular | 'BU' build-up | 'TJ' truss joist
  fab:  cut_m / weld_m per metre of member (extra work over a rolled member), plate_kgm for build-up
Names:  CAS:<parent>:<e/b>        hexagonal castellated, expansion 1.5 (cut angle 60 deg, e = post width ratio to b)
        CEL:<parent>:<k>:<a>:<b>  cellular from 2 cut halves of a rolled parent, h = k*H, d0 = a*h, pitch = b*d0
        BU:<h>x<B>x<tw>x<tf>       welded I from plate (web h - 2tf)
        TJ:<h>:<chord>:<web>        Warren truss joist, chords RHS (top + bottom), web angles at ~45 deg
[ASSUMED] availability: SYS thin series H-198x99, 248x124, 298x149, 346x174, 396x199, 446x199 and plate 4.5-25 mm in 4x8, 5x10, 5x20 ft."""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sections as S
RHO = 7850e-9
E = 200e3; FY = 245.0
for H, B, tw, tf in [(148, 100, 6, 9), (198, 99, 4.5, 7), (248, 124, 5, 8), (298, 149, 5.5, 8), (346, 174, 6, 9), (396, 199, 7, 11),
                     (446, 199, 8, 12), (496, 199, 9, 14), (100, 50, 5, 7), (125, 60, 6, 8), (194, 150, 6, 9), (244, 175, 7, 11)]:
    k = f'H-{H}x{B}x{tw:g}x{tf:g}'
    if k not in S.LIB: S.LIB[k] = S._h(H, B, tw, tf); S.LIB[k]['kgm'] = round(S.LIB[k]['A'] * 1e3 * RHO, 2)
for H, B, t in [(50, 50, 3.2), (75, 45, 3.2), (100, 50, 3.2), (125, 75, 3.2), (150, 50, 3.2), (150, 75, 3.2), (175, 175, 4.5), (200, 150, 4.5), (100, 100, 6), (125, 125, 6), (150, 150, 6)]:
    k = f'RHS-{H}x{B}x{t:g}'
    if k not in S.LIB: S.LIB[k] = S._rhs(H, B, t); S.LIB[k]['kgm'] = round(S.LIB[k]['A'] * 1e3 * RHO, 2)
ROLLED_H = sorted([k for k in S.LIB if k.startswith('H-')], key=lambda k: S.LIB[k]['kgm'])
PLATE_T = [4.5, 6, 8, 9, 10, 12, 16, 20, 25]
PLATE_LEN = 6096          # 5 x 20 ft strip length -> butt splice spacing for build-up flanges and webs
for s in S.LIB.values(): s.setdefault('kind', 'R'); s.setdefault('fab', dict(cut_m=0, weld_m=0))

def _tee(B, tf, tw, ht):
    """T: flange B x tf on top, stem tw x (ht - tf). Returns A, y (centroid from flange outer face), I about own centroid, Zp."""
    hs = ht - tf; A = B * tf + tw * hs
    y = (B * tf * tf / 2 + tw * hs * (tf + hs / 2)) / A
    I = B * tf ** 3 / 12 + B * tf * (y - tf / 2) ** 2 + tw * hs ** 3 / 12 + tw * hs * (tf + hs / 2 - y) ** 2
    # plastic neutral axis (equal areas) and plastic modulus about it
    if B * tf >= A / 2: yp = A / 2 / B; Z = B * yp ** 2 / 2 + B * (tf - yp) ** 2 / 2 + tw * hs * (tf + hs / 2 - yp)
    else:
        yp = tf + (A / 2 - B * tf) / tw; Z = B * tf * (yp - tf / 2) + tw * (yp - tf) ** 2 / 2 + tw * (ht - yp) ** 2 / 2
    return A, y, I, Z

def _open(par, h, d0, pitch, post, le, kind, cut_m, weld_m):
    H, B, tw, tf = par['H'], par['B'], par['tw'], par['tf']
    ht = (h - d0) / 2
    if ht - tf < 20 or post < 30: return None
    At, yt, It, Zt = _tee(B, tf, tw, ht)
    dt = h - 2 * yt
    Ix = 2 * (It + At * (dt / 2) ** 2)          # net section at the opening centre (used for strength and, conservatively, stiffness)
    Ig = (B * h ** 3 - (B - tw) * (h - 2 * tf) ** 3) / 12
    s = dict(shape='H', kind=kind, H=h, B=B, tw=tw, tf=tf, A=2 * At, Ix=Ix, Ix_gross=Ig, Iy=par['Iy'], Sx=2 * Ix / h, Sy=par['Sy'], Zx=At * dt,
             Zy=par['Zy'], J=par['J'], Cw=par['Iy'] * (h - tf) ** 2 / 4, d0=d0, ht=ht, At=At, Zt=Zt, It=It, yt=yt, dt=dt, pitch=pitch, post=post, le=le,
             kgm=par['kgm'], parent_H=H, fab=dict(cut_m=cut_m, weld_m=weld_m))
    return s

def castellated(name):
    _, p, er = name.split(':'); par = S.LIB[p]; er = float(er)
    H = par['H']; hc = H / 2; h = H + hc; d0 = 2 * hc; b = hc / math.tan(math.radians(60)); e = er * b
    pitch = 2 * (e + b)
    cut = (2 * e + 2 * hc / math.sin(math.radians(60))) / pitch       # zigzag cut, m per m of beam
    weld = e / pitch * 2                                                # post butt welds, both faces counted as one CJP run each side
    return _open(par, h, d0, pitch, e, e, 'CAS', cut, weld)

def cellular(name):
    _, p, k, a, b = name.split(':'); par = S.LIB[p]; k, a, b = float(k), float(a), float(b)
    h = k * par['H']; d0 = a * h; pitch = b * d0; post = pitch - d0
    if not (0.55 <= a <= 0.8 and 1.08 <= b <= 1.75) or h - d0 < 2 * par['tf'] + 50: return None
    # manufacturable from one parent with two offset cuts: upper tee depth + lower tee depth (shifted p/2) <= H - 4 (kerf) everywhere.
    # Worst point is the opening edge of one tee over the opening flank of the other: h - r sqrt(1 - (b - 1)^2)
    r = d0 / 2
    if b >= 2 or h - r * math.sqrt(1 - (b - 1) ** 2) > par['H'] - 4: return None
    cut = 2 * (math.pi * d0 / 2 + post) / pitch                          # two offset cuts through the parent web
    weld = post / pitch * 2
    return _open(par, h, d0, pitch, post, 0.45 * d0, 'CEL', cut, weld)

def buildup(name):
    h, B, tw, tf = (float(v) for v in name[3:].split('x'))
    s = S._h(h, B, tw, tf); s['kind'] = 'BU'; s['kgm'] = round(s['A'] * 1e3 * RHO, 2)
    nsp = 1.0 / (PLATE_LEN / 1000)                                      # butt splices per metre (flanges + web strips from 5x20 ft)
    s['fab'] = dict(cut_m=3.0, weld_m=4.0 + nsp * (2 * B + h) / 1000)    # 3 strip cuts, 4 fillet runs (both sides of both flanges) + splices
    return s

def trussjoist(name):
    _, h, ch, wb = name.split(':'); h = float(h); c = S.LIB[ch]; w = S.LIB[wb]
    d = h - c['H']                       # chord centroid distance
    p = 2 * d                            # Warren panel (diagonals ~45 deg)
    Ldiag = math.hypot(p / 2, d) / 1000
    A = 2 * c['A']; Ix = 2 * (c['Ix'] + c['A'] * (d / 2) ** 2)
    kgm = 2 * c['kgm'] + w['kgm'] * 2 * Ldiag / (p / 1000)
    s = dict(shape='TJ', kind='TJ', H=h, B=c['B'], tw=c['t'], tf=c['t'], A=A, Ix=Ix, Iy=2 * c['Iy'], Sx=2 * Ix / h, Sy=2 * c['Iy'] / c['B'], Zx=c['A'] * d,
             Zy=2 * c['Zy'], J=2 * c['J'], Cw=0, kgm=round(kgm, 2), chord=ch, web=wb, d=d, panel=p, Ldiag=Ldiag, ch_s=c, wb_s=w,
             fab=dict(cut_m=2 * 2 / (p / 1000), weld_m=4 * 0.12 * 2 / (p / 1000)))   # 2 end cuts per web bar, 4 x 120 mm fillet per web end
    return s

_cache = {}
def xsec(name):
    if name in _cache: return _cache[name]
    if name.startswith('CAS:'): s = castellated(name)
    elif name.startswith('CEL:'): s = cellular(name)
    elif name.startswith('BU:'): s = buildup(name)
    elif name.startswith('TJ:'): s = trussjoist(name)
    else: s = S.sec(name)
    _cache[name] = s
    return s

def valid(name): return xsec(name) is not None

def bu_names(hmin, hmax, Bs, tws=(4.5, 6, 8), tfs=(6, 8, 9, 10, 12, 16), hstep=25, bmax_ratio=15):
    out = []
    h = hmin
    while h <= hmax + 1e-6:
        for B in Bs:
            for tw in tws:
                for tf in tfs:
                    if B / (2 * tf) > bmax_ratio: continue          # flange b/t well inside the noncompact range
                    if (h - 2 * tf) / tw > 200: continue            # web slenderness cap (handling, distortion)
                    out.append(f'BU:{h:g}x{B:g}x{tw:g}x{tf:g}')
        h += hstep
    return out

def cas_names(hmax, parents=None):
    out = []
    for p in parents or ROLLED_H:
        if S.LIB[p]['H'] * 1.5 > hmax + 1e-6 or S.LIB[p]['H'] < 140: continue
        for er in (1.0, 1.5):
            n = f'CAS:{p}:{er:g}'
            if valid(n): out.append(n)
    return out

def cel_names(hmax, parents=None):
    out = []
    for p in parents or ROLLED_H:
        H = S.LIB[p]['H']
        if H < 140: continue
        for k in (1.3, 1.4, 1.5):
            if k * H > hmax + 1e-6: continue
            for a in (0.6, 0.7, 0.75, 0.8):
                for b in (1.1, 1.2, 1.3, 1.5):
                    n = f'CEL:{p}:{k:g}:{a:g}:{b:g}'
                    if valid(n): out.append(n)
    return out

def tj_names(hmax, hmin=150):
    chords = [k for k in S.LIB if k.startswith('RHS-') and S.LIB[k]['H'] <= 100 and S.LIB[k]['t'] >= 3.2]
    webs = [k for k in S.LIB if k.startswith('L-')] + ['RHS-50x50x3.2']
    out = []
    for h in range(int(hmin), int(hmax) + 1, 50):
        for c in chords:
            if S.LIB[c]['H'] * 2.5 > h: continue
            for w in webs: out.append(f'TJ:{h}:{c}:{w}')
    return out

def rolled(prefixes=('H-',), hmax=1e9, bmax=1e9, hmin=0):
    return [k for k in S.LIB if k.startswith(prefixes) and hmin <= S.LIB[k]['H'] <= hmax and S.LIB[k]['B'] <= bmax and S.LIB[k].get('t', 9) >= 3.2]
