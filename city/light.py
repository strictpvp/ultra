"""python3 light.py: light of the town that does not depend on the hour (share of the sky, lamps; about two minutes) and the solids the
sun and the moon are traced through in the game (shaders/sun.glsl). Writes work/light.npz, work/probe.npz and work/solid.npz."""
import ctypes, subprocess, time
from pathlib import Path
import numpy as np
import keep
D = Path(__file__).parent
W = D / 'work'
SIZE = 1024
STEP, UP = .125, 1 / 6           # columns of the solids, their unit of height
def library():
    so, c = W / 'light.so', D / 'light.c'
    if not so.exists() or so.stat().st_mtime < c.stat().st_mtime:
        subprocess.run(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-o', so, c, '-lm'], check=True)
    return ctypes.CDLL(str(so))
LIB = library()
f4 = lambda a: np.ascontiguousarray(a, np.float32)
i4 = lambda a: np.ascontiguousarray(a, np.int32)
ref = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def lamps(C):
    """Glowing faces, small ones near each other taken together, and the soft lights under the ceilings: place, way, strength, size."""
    g = np.nonzero(C['s_mat'] == 18)[0]
    P = C['s_P'][g].astype(float)
    n = C['s_N'][g][:, 0].astype(float)
    area = np.linalg.norm(np.cross(P[:, 2] - P[:, 1], P[:, 0] - P[:, 1]), axis=1)
    e = C['s_tint'][g].astype(float) * 22 * area[:, None] / np.pi
    key = np.concatenate([np.round(P.mean(1) / .6), np.round(n)], 1).astype(int)
    _, k = np.unique(key, axis=0, return_inverse=True)
    k = k.ravel()
    m = k.max() + 1
    s = np.bincount(k, area, m)
    mean = lambda v: np.stack([np.bincount(k, v[:, i] * area, m) for i in range(3)], 1) / s[:, None]
    way = mean(n)
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-6)
    sums = np.stack([np.bincount(k, e[:, i], m) for i in range(3)], 1)
    L = [np.concatenate([mean(P.mean(1)) + way * .03, way, sums, np.sqrt(s)[:, None] * .5], 1)]
    dim = {k: e for e, l in ((22, 'pc pc2 arcade sing bar'), (120, 'villa'), (150, 'cafe cafe2 cafe3 bbq record toy bakery hotel photo cloth cloth2 book gym flower')) for k in l.split()}
    for (x, y, z), k in zip(C['rooms'], C['roomk'].tolist()):
        for yy in (2.75,) if k != 'villa' else (6.1, 9.3):
            for dx in (-2.6, 2.6) if k != 'villa' else (-4.2, 4.2):
                c = np.array((.75, .70, 1.) if dim.get(k) == 22 else (1., .86, .68)) * dim.get(k, 60) * .5 / np.pi ** 2
                L += [[[x + dx + a, yy, z + b, 0, -1, 0, *(c / 3), 1.2]] for a, b in ((0, -2), (0, 0), (0, 2))]
    L = np.concatenate(L)
    size = np.array((40, 20))
    lists = [[] for _ in range(size.prod())]
    for i, (x, _, z) in enumerate(L[:, :3]):
        for cz in range(max(int((z + 80 - 14) // 8), 0), min(int((z + 80 + 14) // 8) + 1, 20)):
            for cx in range(max(int((x + 160 - 14) // 8), 0), min(int((x + 160 + 14) // 8) + 1, 40)):
                lists[cz * 40 + cx].append(i)
    return f4(L), i4(np.cumsum([0] + [len(l) for l in lists])), i4(sum(lists, [])), i4(size)
def texels(C):
    """Middle of every texel of the light pages: page and place on it, place in the town, way it looks, its face."""
    uv = C['full'].astype(float) * SIZE
    out = []
    P = C['s_P'].astype(float)
    N = C['s_N'].astype(float)
    use = np.nonzero(C['page'] < 3)[0]
    lo = np.floor(uv[use].min(1) + 1e-6).astype(int)
    hi = np.ceil(uv[use].max(1) - 1e-6).astype(int)
    w, h = np.maximum(hi - lo, 1).T
    n = w * h
    f = np.repeat(np.arange(len(use)), n)
    i = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    x, y = lo[f, 0] + i % w[f], lo[f, 1] + i // w[f]
    q = use[f]
    o = uv[q, 1]
    a, b = uv[q, 2] - o, uv[q, 0] - o
    d = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    e = np.stack([x + .5, y + .5], 1) - o
    s = np.clip((e[:, 0] * b[:, 1] - e[:, 1] * b[:, 0]) / d, .004, .996)[:, None]
    t = np.clip((a[:, 0] * e[:, 1] - a[:, 1] * e[:, 0]) / d, .004, .996)[:, None]
    mix = lambda v: (v[q, 1] * (1 - s) + v[q, 2] * s) * (1 - t) + (v[q, 0] * (1 - s) + v[q, 3] * s) * t
    ok = (x >= 0) & (y >= 0) & (x < SIZE) & (y < SIZE) & (np.abs(d) > 1e-9)
    n_ = mix(N)
    n_ /= np.maximum(np.linalg.norm(n_, axis=1, keepdims=True), 1e-6)
    return (C['page'][q][ok].astype(int) * SIZE + y[ok]) * SIZE + x[ok], f4(mix(P)[ok]), f4(n_[ok]), q[ok]
def solids(C):
    """Two pieces of solid for every column of the town, from the ground and overhead: top, low, high in units of UP (0, 255, 0: nothing)."""
    nx, nz, ny, part = int(288 / STEP), int(128 / STEP), 256, 32
    hard = ~np.isin(C['s_mat'], (17, 18, 19))
    P, N = C['s_P'][hard], C['s_N'][hard][:, 0]
    k = np.arange(ny)
    name = keep.names(P, np.round(N * 1e3))
    zs = np.arange(0, nz, part)
    use = lambda z: (P[..., 2].max(1) >= z * STEP - 64.2) & (P[..., 2].min(1) <= (z + part) * STEP - 63.8)
    def strip(z):
        z0 = z * STEP - 64
        q = use(z)
        g = np.zeros((part, nx, ny), np.uint8)
        LIB.columns(int(q.sum()), ref(f4(P[q])), ref(f4(N[q])), ctypes.c_float(STEP), ctypes.c_float(UP), nx, part, ny, ctypes.c_float(z0), ref(g))
        any_ = g.any(2)
        top = np.where(any_, ny - g[:, :, ::-1].argmax(2), 0)
        # from the ground up as long as nothing larger than two units is open; a floor alone is no solid
        y, gap, go = np.zeros((part, nx), int), np.zeros((part, nx), int), np.ones((part, nx), bool)
        for i in range(ny):
            hit = g[:, :, i] > 0
            gap = np.where(hit, 0, gap + 1)
            y = np.where(go & hit, i + 1, y)
            go &= gap <= 2
            if not go.any(): break
        y[y < 3] = 0
        # overhead: from the first face above that up to the highest one; whatever is between them is inside a house
        above = (g > 0) & (k >= np.maximum(y + 2, 9)[..., None])
        some = above.any(2)
        return np.stack([y, np.where(some, above.argmax(2), 255), np.where(some, top, 0)], -1).clip(0, 255).astype(np.uint8)
    code = keep.rule(solids, D / 'light.c')
    key = [keep.mix(z, code, name[use(z)].sum(dtype=np.uint64)) for z in zs]
    return keep.recall('solids', key, lambda w: np.stack([strip(z) for z in zs[w]])).reshape(nz, nx, 3)
def spread(m, at, face, hid):
    """Texels inside furniture are dark and would show as a black rim round it: they take over what the open ones of the same face beside them have."""
    own = np.full(len(m), -1)
    own[at] = face
    ok = np.zeros(len(m), bool)
    ok[at] = ~hid
    for _ in range(24):
        w = np.unique(at[~ok[at]])
        s, c = np.zeros((len(w), 4), np.float32), np.zeros(len(w), np.float32)
        for o in (-1, 1, -SIZE, SIZE):
            q = np.clip(w + o, 0, len(m) - 1)
            g = ok[q] & (own[q] == own[w])
            s[g] += m[q[g]]
            c[g] += 1
        g = c > 0
        if not g.any(): break
        m[w[g]] = s[g] / c[g, None]
        ok[w[g]] = True
def main():
    t0 = time.time()
    say = lambda *a: print(*a, '%.0fs' % (time.time() - t0), flush=True)
    C = dict(np.load(W / 'city.npz'))
    X = np.load(W / 'tex.npz')
    mat = C['s_mat'].astype(int)
    kind = np.where(mat == 14, 1, np.where(np.isin(mat, (17, 18, 19)), 2, 0)).astype(np.uint8)
    P = f4(C['s_P'].reshape(-1, 12))
    LIB.build(len(P), ref(P), ref(kind))
    col = ((X['img'].astype(float) / 255) ** 2.2).mean((1, 2))
    col = np.vstack([col, np.full((22 - len(col), 3), .5)])[np.minimum(mat, 21)] * C['s_tint']
    col = f4(np.clip(col, .02, .85))
    np.savez_compressed(W / 'solid.npz', near=solids(C))
    say('solids')
    L, cell, items, size = lamps(C)
    uv = f4(C['full'].reshape(-1, 8))
    page = i4(np.where(C['page'] < 3, C['page'], -1))
    at, p, n, face = texels(C)
    # a face keeps its light as long as nothing changes within 20 m of it and it has as many texels as before
    name = keep.names(C['s_P'], np.round(C['s_N'].reshape(len(P), -1) * 100), kind, np.round(col * 24))
    near = keep.Round(20., 4.).faces(name, C['s_P'])
    near.add(keep.names(np.c_[C['rooms'], C['rooms']], np.unique(C['roomk'], return_inverse=True)[1]), *C['rooms'][:, [0, 2, 0, 2]].T)
    code = keep.rule(main, lamps, texels, spread, D / 'light.c')
    def direct(p, n):
        o = np.zeros((len(p), 3), np.float32)
        LIB.direct(len(p), ref(p), ref(n), len(L), ref(L), ref(cell), ref(items), ref(size), ref(o))
        return o
    def gather(p, n, rays, m):
        o = np.zeros((len(p), 4), np.float32)
        LIB.gather(len(p), ref(p), ref(n), rays, ref(m), SIZE, ref(uv), ref(page), ref(col), ref(o))
        return o
    start = np.r_[0, np.flatnonzero(face[1:] != face[:-1]) + 1]
    many = np.diff(np.r_[start, len(face)])
    who = face[start]
    mid = C['s_P'].mean(1)
    wide = np.ptp(C['full'][who], 1) * SIZE
    m = np.zeros((3 * SIZE * SIZE, 4), np.float32)
    half = lambda a: a.astype(np.float16).astype(np.float32)
    def bake(w):
        # the light after every step: lamps alone, handed on once, twice. All three are remembered, so that new faces see round them what they would see if everything was new
        step = [np.zeros_like(m) for _ in range(3)]
        t = np.repeat(start[w] - np.r_[0, np.cumsum(many[w])[:-1]], many[w]) + np.arange(many[w].sum())
        # what is known already lights the new ones
        if len(w) < len(who):
            z = np.load(keep.DIR / 'light.npz')
            o = np.argsort(z['key'], kind='stable')
            i = o[np.minimum(np.searchsorted(z['key'][o], key), len(o) - 1)]
            ok = (z['key'][i] == key) & (z['size'][i] == many)
            b = np.r_[0, np.cumsum(z['size'])]
            rows = lambda a, c: np.repeat(a - np.r_[0, np.cumsum(c)[:-1]], c) + np.arange(c.sum())
            v, q = z['value'][rows(b[i[ok]], many[ok])], at[rows(start[ok], many[ok])]
            step[0][q, :3], step[1][q], step[2][q] = v[:, :3], v[:, 3:7], v[:, 7:]
        at_, p_, n_, face_ = at[t], f4(p[t]), f4(n[t]), face[t]
        hid = np.zeros(len(p_), np.uint8)
        LIB.buried(len(p_), ref(p_), ref(n_), ref(f4(C['s_N'][:, 0])), ref(hid))
        say('texels inside furniture', int(hid.sum()))
        say('lamps', len(L), 'texels', len(at_), 'of', len(at))
        d = half(direct(p_, n_))
        say('direct')
        step[0][at_, :3] = d
        for rays, a, b in ((12, step[0], step[1]), (40, step[1], step[2])):      # what the walls hand on: twice
            g = gather(p_, n_, rays, a)
            g[:, :3] += d
            b[at_] = g
            spread(b, at_, face_, hid > 0)
            b[at_] = half(b[at_])
            say('gathered with', rays, 'rays')
        return np.concatenate([d, step[1][at_], step[2][at_]], 1).astype(np.float16)
    key = keep.mix(name[who], near.at(mid[who, 0], mid[who, 2]), *np.round(wide).T, np.full(len(who), code))
    m[at] = keep.recall('light', key, bake, many)[:, 7:]
    M = m.reshape(3, SIZE, SIZE, 4)
    np.savez_compressed(W / 'light.npz', lamp=M[..., :3].astype(np.float16), sky=M[..., 3].astype(np.float16))
    c = np.array((-144., 0., -64.)) + (np.argwhere(C['need']) + .5) * np.array((.5, 1., .5))
    def cells(w):
        p = f4(c[w])
        n = f4(np.broadcast_to((0, 1, 0), p.shape))
        g = gather(p, n, 40, m)
        g[:, :3] += direct(p, n)
        return g
    g = keep.recall('probe', keep.mix(*np.round(c * 100).T, near.at(c[:, 0], c[:, 2]), np.full(len(c), code)), cells)
    np.savez_compressed(W / 'probe.npz', lamp=g[:, :3].astype(np.float16), sky=g[:, 3].astype(np.float16))
    say('done')
if __name__ == '__main__': main()
