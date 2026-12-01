"""Architecture changes agreed with Surf: the only edits to the DAE geometry (everything else is as drawn).
Used by design/tools/import_dae.py (model/) and structure/tools/extract_steel.py (clash work), so both see the same building."""
import numpy as np
# 1 Dec 2026 (rev E6, Surf: roof not above the front ring; joists sloped 5 deg to the back, hidden gutter inside): the sheet stays as drawn
# (+7.19 front -> +6.73 at the gutter); the hidden gutter sole (SketchUp group_644, +6.44) rises to +6.56 so the sloped joists pass under it.
LIFTS = [('group_644', 0.12, lambda z: np.abs(z - 6.44) < 0.005)]
def apply(key, V):
    """key: SketchUp node path ('a/b/c'); V (..., 3) local metres. Returns V (copied if changed)."""
    k = '/' + key + '/'
    for name, dz, sel in LIFTS:
        if '/' + name + '/' in k:
            V = V.copy(); m = sel(V[..., 2]); V[..., 2] = np.where(m, V[..., 2] + dz, V[..., 2])
    return V
