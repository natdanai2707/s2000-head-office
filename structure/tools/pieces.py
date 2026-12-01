"""Split steel nodes into connected solids and fit an oriented box (PCA) to each: centreline, length, section extents."""
import numpy as np, pickle, collections
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def split(V):
    v = V.reshape(-1, 3); q = np.round(v, 3); uq, inv = np.unique(q, axis=0, return_inverse=True)
    f = inv.reshape(-1, 3); n = len(uq)
    r = np.concatenate([f[:, 0], f[:, 1], f[:, 2]]); c = np.concatenate([f[:, 1], f[:, 2], f[:, 0]])
    g = coo_matrix((np.ones(len(r)), (r, c)), shape=(n, n))
    k, lab = connected_components(g, directed=False)
    tl = lab[f[:, 0]]
    return [V[tl == i] for i in range(k)]
def obb(T):
    p = np.unique(np.round(T.reshape(-1, 3), 4), axis=0); c = p.mean(0)
    # prefer world axes when the box is axis aligned
    ext = p.max(0) - p.min(0)
    u, s, vt = np.linalg.svd(p - c, full_matrices=False)
    ax = vt[0]
    # snap near-axis directions
    for i in range(3):
        if abs(ax[i]) > 0.999: ax = np.eye(3)[i] * np.sign(ax[i])
    t = (p - c) @ ax; L = t.max() - t.min()
    a = c + ax * t.min(); b = c + ax * t.max()
    # section: project onto plane perpendicular
    perp = (p - c) - np.outer(t, ax)
    w = np.cross(ax, [0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.array([1.0, 0, 0])
    w /= np.linalg.norm(w); h = np.cross(ax, w)
    sw = perp @ w; sh = perp @ h
    # centreline = through section middle
    mid = (sw.max() + sw.min()) / 2 * w + (sh.max() + sh.min()) / 2 * h
    return dict(a=a + mid, b=b + mid, L=L, sw=sw.max() - sw.min(), sh=sh.max() - sh.min(), axis=ax, npts=len(p), ext=ext)
