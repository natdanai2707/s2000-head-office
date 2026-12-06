"""Steel section library (TIS/JIS sizes sold in Thailand). Properties computed from plate dimensions
(no root fillets: A and I slightly conservative, < 3 %). Units: mm, mm2, mm4, mm3, kg/m."""
import math
RHO = 7850e-9  # kg/mm3

def _h(H, B, tw, tf):
    hw = H - 2 * tf
    A = 2 * B * tf + hw * tw
    Ix = (B * H ** 3 - (B - tw) * hw ** 3) / 12
    Iy = (2 * tf * B ** 3 + hw * tw ** 3) / 12
    Zx = B * tf * (H - tf) + tw * hw ** 2 / 4
    Zy = tf * B ** 2 / 2 + hw * tw ** 2 / 4
    J = (2 * B * tf ** 3 + hw * tw ** 3) / 3
    Cw = Iy * (H - tf) ** 2 / 4
    return dict(shape='H', H=H, B=B, tw=tw, tf=tf, A=A, Ix=Ix, Iy=Iy, Sx=2 * Ix / H, Sy=2 * Iy / B, Zx=Zx, Zy=Zy, J=J, Cw=Cw)

def _rhs(H, B, t):
    A = H * B - (H - 2 * t) * (B - 2 * t)
    Ix = (B * H ** 3 - (B - 2 * t) * (H - 2 * t) ** 3) / 12
    Iy = (H * B ** 3 - (H - 2 * t) * (B - 2 * t) ** 3) / 12
    Zx = B * H ** 2 / 4 - (B - 2 * t) * (H - 2 * t) ** 2 / 4
    Zy = H * B ** 2 / 4 - (H - 2 * t) * (B - 2 * t) ** 2 / 4
    Am = (H - t) * (B - t); J = 4 * Am ** 2 * t / (2 * (H - t + B - t))
    return dict(shape='RHS', H=H, B=B, t=t, tw=t, tf=t, A=A, Ix=Ix, Iy=Iy, Sx=2 * Ix / H, Sy=2 * Iy / B, Zx=Zx, Zy=Zy, J=J, Cw=0)

def _pipe(D, t):
    d = D - 2 * t; A = math.pi / 4 * (D ** 2 - d ** 2); I = math.pi / 64 * (D ** 4 - d ** 4)
    return dict(shape='PIPE', H=D, B=D, t=t, tw=t, tf=t, A=A, Ix=I, Iy=I, Sx=2 * I / D, Sy=2 * I / D, Zx=(D ** 3 - d ** 3) / 6, Zy=(D ** 3 - d ** 3) / 6, J=2 * I, Cw=0)

def _c(H, B, C, t):        # lipped channel (cold formed)
    A = t * (H + 2 * B + 2 * C)
    Ix = t * H ** 3 / 12 + 2 * B * t * (H / 2) ** 2 + 2 * (t * C ** 3 / 12 + C * t * (H / 2 - C / 2) ** 2)
    xb = (2 * B * t * B / 2 + 2 * C * t * B) / A
    Iy = H * t * xb ** 2 + 2 * (t * B ** 3 / 12 + B * t * (B / 2 - xb) ** 2) + 2 * C * t * (B - xb) ** 2
    return dict(shape='C', H=H, B=B, C=C, t=t, tw=t, tf=t, A=A, Ix=Ix, Iy=Iy, Sx=2 * Ix / H, Sy=Iy / max(xb, B - xb), Zx=1.12 * 2 * Ix / H, Zy=1.1 * Iy / max(xb, B - xb), J=A * t ** 2 / 3, Cw=0)

def _l(B, t):
    A = t * (2 * B - t); c = (B ** 2 + B * t - t ** 2) / (2 * (2 * B - t))
    I = (t * (B - c) ** 3 + B * c ** 3 - (B - t) * (c - t) ** 3) / 3
    Iv = I * 0.39   # minor principal axis ~ 0.39 I for equal angles
    return dict(shape='L', H=B, B=B, t=t, tw=t, tf=t, A=A, Ix=I, Iy=I, Iv=Iv, Sx=I / (B - c), Sy=I / (B - c), Zx=1.5 * I / (B - c), Zy=1.5 * I / (B - c), J=A * t ** 2 / 3, Cw=0)

def _pl(B, t):
    return dict(shape='PL', H=t, B=B, t=t, tw=t, tf=t, A=B * t, Ix=B * t ** 3 / 12, Iy=t * B ** 3 / 12, Sx=B * t ** 2 / 6, Sy=t * B ** 2 / 6, Zx=B * t ** 2 / 4, Zy=t * B ** 2 / 4, J=B * t ** 3 / 3, Cw=0)

LIB = {}
for H, B, tw, tf in [(175, 175, 7.5, 11), (194, 150, 6, 9), (244, 175, 7, 11), (294, 200, 8, 12), (340, 250, 9, 14), (100, 100, 6, 8), (125, 125, 6.5, 9), (150, 75, 5, 7), (150, 150, 7, 10), (175, 90, 5, 8), (200, 100, 5.5, 8),
                     (200, 200, 8, 12), (250, 125, 6, 9), (250, 250, 9, 14), (300, 150, 6.5, 9), (300, 300, 10, 15), (350, 175, 7, 11),
                     (350, 350, 12, 19), (390, 300, 10, 16), (400, 200, 8, 13), (400, 400, 13, 21), (450, 200, 9, 14), (500, 200, 10, 16),
                     (588, 300, 12, 20), (600, 200, 11, 17)]:
    LIB[f'H-{H}x{B}x{tw:g}x{tf:g}'] = _h(H, B, tw, tf)
for H, B, t in [(100, 100, 3.2), (100, 100, 4.5), (150, 100, 4.5), (150, 150, 6), (200, 100, 4.5), (200, 100, 6), (200, 200, 6), (200, 200, 9),
                (250, 150, 6), (300, 100, 9), (300, 150, 9), (300, 300, 12), (100, 50, 3.2), (125, 75, 4.5), (200, 100, 3.2), (300, 200, 9), (150, 150, 4.5), (150, 100, 3.2), (125, 75, 3.2), (150, 150, 3.2), (250, 150, 4.5), (75, 75, 3.2), (125, 125, 3.2), (125, 125, 4.5), (250, 250, 9)]:
    LIB[f'RHS-{H}x{B}x{t:g}'] = _rhs(H, B, t)
for D, t in [(89.1, 3.2), (101.6, 3.2), (114.3, 3.2), (139.8, 3.5), (165.2, 4.5), (114.3, 4.5), (139.8, 4.5), (165.2, 5.0), (165.2, 6.0), (216.3, 6.0)]:
    LIB[f'PIPE-{D:g}x{t:g}'] = _pipe(D, t)
for H, B, C, t in [(100, 50, 20, 3.2), (100, 50, 20, 2.3), (125, 50, 20, 3.2), (150, 50, 20, 3.2), (150, 65, 20, 3.2)]:
    LIB[f'C-{H}x{B}x{C}x{t:g}'] = _c(H, B, C, t)
for B, t in [(40, 4), (45, 4), (50, 4), (50, 5), (65, 6), (75, 6)]:
    LIB[f'L-{B}x{B}x{t}'] = _l(B, t)
for s in LIB.values(): s['kgm'] = round(s['A'] * 1e3 * RHO * 1e0, 2)  # A mm2 * 1000 mm * kg/mm3
def sec(name):
    if name.startswith('PL-'):
        B, t = (float(v) for v in name[3:].split('x'))
        s = _pl(B, t); s['kgm'] = round(s['A'] * 1e3 * RHO, 2); return s
    if name in LIB: return LIB[name]
    import xsec                                      # redesign-light library: BU / CAS / CEL / TJ names + SYS thin and extra RHS sizes
    if name in LIB: return LIB[name]
    if name.split(':')[0] in ('BU', 'CAS', 'CEL', 'TJ'): return xsec.xsec(name)
    raise KeyError(name)
