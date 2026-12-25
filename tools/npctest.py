"""Runs the generated commands of people and of a car on its way back to the lane without the game: walls, sight and motion are stand-ins."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, logic, mc
from simtest import Sim
F = logic.functions()
sys.path.insert(0, str(Path(__file__).resolve().parent))
from one import one
F = one(F)
class G(Sim):
    """Scores of one entity; commands that are not about scores do nothing."""
    def __init__(s, stub):
        s.F = {'ultra:' + k: v for k, v in F.items()}
        s.v = {}; s.wrap = 0; s.count = 0; s.stub = stub; s.log = []
        for k in mc.CONST: s.v[f'#c{k}', 'v'] = k
    def do(s, t):
        if t[0] == 'execute':
            if t[1:3] == ['store', 'success'] and t[3] == 'score' and t[6] in ('if', 'unless'):
                try: s.v[t[4], t[5]] = int(s.cond(t[6:] + ['run', 'x']) is not None)
                except AssertionError: pass
                return
            try: u = s.cond(t[1:])
            except AssertionError: return
            return s.do(u) if u else None
        if t[0] == 'function':
            n = t[1].replace('ultra:', '')
            s.log.append(n)
            if n in s.stub: return s.stub[n](s)
            return s.run(t[1]) if t[1] in s.F else None
        if t[0] == 'return': return super().do(t)
        if t[0] == 'scoreboard' and t[1] == 'players' and t[2] in ('set', 'add', 'remove', 'operation'):
            if t[2] == 'operation' and '@s' not in t[3] and not t[3].startswith('#'): return
            return super().do(t)
    def set(s, **k):
        for a, b in k.items(): s.v[('@s', 'u.' + a[2:]) if a.startswith('s_') else ('#' + a, 'v')] = int(b)
nop = lambda s: None
def world(seen):
    def see(s): s.set(s_n4=int(seen(s)))
    def step(s):
        v = s.v; p = v['#stp', 'v']
        s.set(s_nx=v['@s', 'u.nx'] + v['#mvx_', 'v'] * p // 10000, s_nz=v['@s', 'u.nz'] + v['#mvz_', 'v'] * p // 10000)
    return {'npc/see': see, 'npc/step': step, 'npc/put': nop, 'npc/tint': nop, 'npc/face': nop, 'npc/gone': lambda s: s.log.append('GONE'), 'game/hurt': nop, 'npc/near': nop}
def base(g, **k):
    names = 'ns nt nf ni nr nj nk nm nl mt n4 oc nx ny nz nh tx tz ty th nw nc bl sd ng hx_ hz_ hh'.split()
    g.set(**{'s_' + n: 0 for n in names}); g.set(s_nr=1, s_nj=7, s_sd=1)
    g.set(st=0, dead=0, aim=0, wpn=2, alarm=0, x=0, y=0, z=0, fx=0, fz=10000, heat=0, mcar=0, **k)
def owner(seen, ticks=3000):
    g = G(world(seen)); base(g, s_oc=5, s_ns=17, s_nx=200000)
    for n in range(ticks):
        g.set(now=n); g.set(x=0)
        if g.v['@s', 'u.nx'] < 60000: g.set(s_nx=200000)      # the player keeps his distance
        g.run('ultra:npc/tick')
        if g.v['@s', 'u.oc'] == 0: return n
    return None
now = lambda s: s.v['#now', 'v']
o = [owner(lambda s: 0), owner(lambda s: 1), owner(lambda s: now(s) < 600)]
print('owner gives up at tick: hidden', o[0], ' in sight', o[1], ' hidden after 600', o[2])
fail = not (o[0] and o[0] < 200 and o[1] is None and o[2] and 600 < o[2] < 850)
# aiming
def aimed(along, right, yaw, **k):
    a = math.radians(yaw); f = (-math.sin(a), math.cos(a)); r = (-f[1], f[0])
    hit = []
    w = world(lambda s: 1); w['npc/afraid'] = lambda s: hit.append(1)
    g = G(w); base(g, s_nx=(f[0] * along + r[0] * right) * 1e4, s_nz=(f[1] * along + r[1] * right) * 1e4)
    g.set(s_nj=0, aim=1, wide_=1, wpn=1, fx=f[0] * 1e4, fz=f[1] * 1e4, **k)
    for n in (2, 3): g.set(now=n); g.run('ultra:npc/tick')
    return bool(hit)
bad = 0
for yaw in range(0, 360, 15):
    for d in (2, 5, 10, 18):
        for off, want in ((.5, 1), (.2, 1), (.8, 1), (3.5, 0), (-3., 0)): bad += aimed(d, off, yaw) != bool(want)
    bad += aimed(-6, .5, yaw)
print('aimed at: wrong answers', bad, 'of', 24 * 21)
r = np.random.default_rng(1); e = [0, 0, 0, 0]; n = 0; wrap = 0
for _ in range(3000):
    d = r.uniform(4.1, 20) ; a = r.uniform(0, 2 * math.pi); gm = r.integers(-9e6, 9e6, 2); bb = gm + np.array((math.cos(a), math.sin(a))) * d * 1e4
    g = G({}); h = int(r.integers(-18000, 18000)); dh = int(r.integers(-9000, 9000)); gy = 900000; by = gy + int(r.integers(-8000, 8000))
    g.set(gmx=gm[0], gmz=gm[1], gmy=gy, gmh=h, bbx=bb[0], bbz=bb[1], bby=by, bbh=h + dh, s_bx=bb[0], s_bz=bb[1], s_by=by, s_bh=h + dh, s_ax=gm[0], s_az=gm[1], s_ay=gy, s_ah=h, s_cf=0)
    g.run('ultra:own/join'); v = lambda q: g.v['@s', 'u.' + q]
    k = v('cf') // 40; t = (v('bh') - v('ah') + 18000) % 36000 - 18000
    nx = v('ax') + (v('bx') - v('ax')) * k // 1000; nz = v('az') + (v('bz') - v('az')) * k // 1000; ny = v('ay') + (by - v('ay')) * k // 1000; nh = v('ah') + t * k // 1000
    e = [max(a, b) for a, b in zip(e, (math.hypot(nx - gm[0], nz - gm[1]) / 1e4, abs(math.hypot(v('bx') - v('ax'), v('bz') - v('az')) / 4e4 - 1), abs(ny - gy) / 1e4, abs((nh - h + 18000) % 36000 - 18000) / 100))]
    wrap += g.wrap
print('join: largest error at the start %.3f m, piece length %.2f%%, height %.3f m, heading %.2f deg, overflow %d' % (e[0], e[1] * 100, e[2], e[3], wrap))
sys.exit(bool(fail or bad or wrap or e[0] > .1 or e[1] > .02 or e[2] > .05 or e[3] > 2))
