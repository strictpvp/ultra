"""Solids as pictures of columns, for the rays to the sun and the moon (shaders/sun.glsl). Red: top of what stands on the ground,
green and blue: low and high end of what is overhead (255 0: nothing). Below and beside the full picture lie smaller ones whose
texels hold the outer bounds of 4 x 4 (then 16 x 16, 64 x 64) columns, so that a ray crosses open places in a few steps."""
from pathlib import Path
import numpy as np
import town
ROOT = Path(__file__).parent
def coarse(a, k):
    h, w, _ = a.shape
    b = a.reshape(h // k, k, w // k, k, 3)
    return np.stack([b[..., 0].max((1, 3)), b[..., 1].min((1, 3)), b[..., 2].max((1, 3))], -1)
def near():
    """The districts: 288 x 128 m, columns of 12.5 cm, heights in sixths of a metre."""
    a = np.load(ROOT / 'city/work/solid.npz')['near']
    h, w, _ = a.shape
    out = np.zeros((h + h // 4, w, 3), np.uint8)
    out[:h] = a
    x = 0
    for _ in range(3):
        a = coarse(a, 4)
        out[h:h + a.shape[0], x:x + a.shape[1]] = a
        x += a.shape[1]
    return out
def far():
    """Everything else: 2560 x 1920 m, columns of one metre, quarters of a metre above 16 m under the corner of the 8 m square."""
    T = town.T
    base = np.repeat(np.repeat(T.H[:-1, :-1], 8, 0), 8, 1) - 16
    a = np.zeros((*base.shape, 3), np.uint8)
    a[..., 1] = 255
    nz, nx = base.shape
    grid = lambda x, z: ((np.asarray(x) - T.X0).astype(int), (np.asarray(z) - T.Z0).astype(int))
    def stand(x, z, top):
        i, j = grid(x, z)
        ok = (i >= 0) & (j >= 0) & (i < nx) & (j < nz)
        i, j, top = i[ok], j[ok], np.broadcast_to(top, i.shape)[ok]
        np.maximum.at(a[..., 0], (j, i), np.clip((top - base[j, i]) * 4, 0, 255).astype(np.uint8))
    X0, Z0, X1, Z1, deck = town.U['deck'][0]          # the bridge hangs over the river: only its pillars reach the ground
    for x0, z0, x1, z1, low, high, *_ in town.OUTER:
        if x0 > X0 - 2 and x1 < X1 + 2 and z0 > Z0 - 1 and z1 < Z1 + 1 and low > deck - 1.3: continue
        if high - low < 1.5 or x1 - x0 < .5 and z1 - z0 < .5: continue
        x, z = np.meshgrid(np.arange(np.floor(x0) + .5, max(x1, np.floor(x0) + .6)), np.arange(np.floor(z0) + .5, max(z1, np.floor(z0) + .6)))
        stand(x.ravel(), z.ravel(), high)
    U = town.U
    for k in 'dw':                                    # roofs, bridges
        P = U[k + '_P'].astype(float)
        if k == 'w': P[..., 1] += T.road(P[..., 0], P[..., 2])      # stored from the road level
        up = U[k + '_N'][..., 1].mean(-1) > .7 if U[k + '_N'].ndim == 3 else U[k + '_N'][:, 1] > .7
        P = P[up]
        m = P.mean(1)
        P = P[m[:, 1] > T.height(m[:, 0], m[:, 2]) + 2.2]
        for q in P:
            n = [int(np.linalg.norm(q[u] - q[1]) / .6) + 2 for u in (0, 2)]
            s, t = [v.ravel()[:, None] for v in np.meshgrid(np.linspace(0, 1, n[1]), np.linspace(0, 1, n[0]))]
            v = (q[1] * (1 - s) + q[2] * s) * (1 - t) + (q[0] * (1 - s) + q[3] * s) * t
            stand(v[:, 0], v[:, 2], v[:, 1])
    x, z = [v.ravel() + .5 for v in np.meshgrid(np.arange(X0, X1), np.arange(np.floor(Z0), np.ceil(Z1)))]
    i, j = grid(x, z)
    edge = np.abs(np.abs(z - T.RZ) - 14.5) < .6
    top = np.where(edge, deck + .62, np.where(np.abs(z - T.RZ) < 1, deck + .86, deck - .3))
    a[j, i, 1], a[j, i, 2] = [np.clip((v - base[j, i]) * 4, 1, 254).astype(np.uint8) for v in (deck - 1.25, top)]
    size = dict(zip(town.NAMES, U['lod']))
    for n, x, y, z, _ in town.PUT:                    # crowns of the trees: balls, and their stems
        if n[:4] != 'tree': continue
        H, r, _ = size[n]
        c = y + H - r
        X, Z = [v.ravel() + .5 for v in np.meshgrid(np.arange(np.floor(x - r), np.ceil(x + r)), np.arange(np.floor(z - r), np.ceil(z + r)))]
        h = r * r - (X - x) ** 2 - (Z - z) ** 2
        X, Z, h = X[h > 0], Z[h > 0], np.sqrt(h[h > 0]) * .9
        i, j = grid(X, Z)
        lo, hi = [np.clip((c + s * h - base[j, i]) * 4, 1, 254).astype(np.uint8) for s in (-1, 1)]
        np.minimum.at(a[..., 1], (j, i), lo)
        np.maximum.at(a[..., 2], (j, i), hi)
    out = np.zeros((nz, nx + nx // 4, 3), np.uint8)
    out[:, :nx] = a
    b = coarse(a, 4)
    out[:nz // 4, nx:] = b
    b = coarse(b, 2)
    out[nz // 4:nz // 4 + nz // 8, nx:nx + nx // 8] = b
    return out
