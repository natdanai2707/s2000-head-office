"""Architecture changes agreed with Surf: the only edits to the DAE geometry (everything else is as drawn).
Used by design/tools/import_dae.py (model/) and structure/tools/extract_steel.py (clash work), so both see the same building."""
import numpy as np
# 1 Dec 2026: bar roof sheet + gutter (SketchUp group_644) lifted onto the steel roof joists: +0.76 m so the gutter sole (+6.44 -> +7.20)
# sits on the joists (top +7.19); slope 5 deg and gutter depth as drawn. The box under the sheet (+6.29 / +6.79) stays; closures stretch.
LIFTS = [('group_644', 0.76, lambda z: (z > 6.43) & (np.abs(z - 6.79) > 0.005))]
def apply(key, V):
    """key: SketchUp node path ('a/b/c'); V (..., 3) local metres. Returns V (copied if changed)."""
    k = '/' + key + '/'
    for name, dz, sel in LIFTS:
        if '/' + name + '/' in k:
            V = V.copy(); m = sel(V[..., 2]); V[..., 2] = np.where(m, V[..., 2] + dz, V[..., 2])
    return V
