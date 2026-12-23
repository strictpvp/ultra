"""python3 tools/suntest.py: the rays of shaders/sun.glsl against the real faces of the town, hour by hour: how often both say the same, and
how many texels a ray reads. A copy of sunRay for the baked districts only (no neighbours beyond their edge on either side)."""
import ctypes, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'city')]
import light, shade
N = shade.near().astype(int)
CELL = np.array((.125, .5, 2., 8.))
PART = np.array(((0, 0), (0, 1024), (576, 1024), (720, 1024)))
def ray(o, d):
    n = len(o)
    free, reads, t, lv = np.full(n, -1), np.zeros(n, int), np.zeros(n), np.full(n, 2)
    v = np.where(np.abs(d[[0, 2]]) < 1e-5, 1e-5, d[[0, 2]])
    for _ in range(72):
        k = np.nonzero(free < 0)[0]
        if not len(k): break
        p = o[k] + d * t[k, None]
        q = p[:, [0, 2]] + (144, 64)
        out = (q < 0).any(1) | (q[:, 0] >= 288) | (q[:, 1] >= 128) | (p[:, 1] > 43)
        free[k[out]] = 1
        k, p, q = k[~out], p[~out], q[~out]
        s = CELL[lv[k]]
        c = np.floor(q / s[:, None])
        at = PART[lv[k]] + c.astype(int)
        a, lo, hi = N[at[:, 1], at[:, 0]].T / 6
        reads[k] += 1
        e = ((c + (v > 0)) * s[:, None] - q) / v
        te = np.maximum(e.min(1), 0) + .0012
        y = p[:, 1]
        hit = (a > 0) & (y < a) | (y + d[1] * te > lo) & (y < hi)
        free[k[hit & (lv[k] == 0)]] = 0
        w = CELL[np.minimum(lv[k] + 1, 3)][:, None]
        up = (np.floor((c + .5) * s[:, None] / w) != np.floor((q + v * te[:, None]) / w)).any(1)      # out of the larger square as well
        t[k] = np.where(hit, t[k], t[k] + te)
        lv[k] = np.where(hit, np.maximum(lv[k] - 1, 0), np.minimum(lv[k] + up, 3))
    return free == 1, reads
def main():
    C = dict(np.load(light.W / 'city.npz'))
    mat = C['s_mat']
    kind = np.where(mat == 14, 1, np.where(np.isin(mat, (17, 18, 19)), 2, 0)).astype(np.uint8)
    P = light.f4(C['s_P'].reshape(-1, 12))
    light.LIB.build(len(P), light.ref(P), light.ref(kind))
    r = np.random.default_rng(3)
    o = np.stack([r.uniform(-143, 143, 60000), np.full(60000, .02), r.uniform(-62, 62, 60000)], 1)
    o[:, 1] = np.where(np.abs(o[:, 2]) < 5.5, .0, .15)
    bad = 0
    for hour in (600, 1500, 3000, 6000, 9000, 11400):
        a = hour * np.pi / 12000
        d = np.array((np.cos(a), max(np.sin(a) * .848, .13), np.sin(a) * .53))
        d /= np.linalg.norm(d)
        p = o + (0, .17, 0)
        f, reads = ray(p, d)
        g = np.zeros(len(p), np.uint8)
        P_, D_ = light.f4(p), light.f4(np.broadcast_to(d, p.shape))
        light.LIB.rays(len(p), light.ref(P_), light.ref(D_), ctypes.c_float(170), light.ref(g))
        same = (f == (g > 0)).mean()
        bad += same < .93
        print('hour %5d  lit %.0f%% / %.0f%%  same %.1f%%  wrongly lit %.1f%%  wrongly dark %.1f%%  texels %.1f (95%%: %d, most %d)' % (hour, f.mean() * 100, g.mean() * 100, same * 100, (f & (g == 0)).mean() * 100, (~f & (g > 0)).mean() * 100, reads.mean(), np.percentile(reads, 95), reads.max()))
    return int(bad)
if __name__ == '__main__': sys.exit(main())
