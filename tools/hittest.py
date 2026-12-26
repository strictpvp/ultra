"""Players against each other without the game: does a shot count that goes where the shooter sees the other (two ticks behind), standing, running, crouching, rolling and driving; and does whoever sits beside a driver stay when the driver gets out."""
import sys, math, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); sys.path.insert(0, str(Path(__file__).resolve().parent))
import logic, mc
from simtest import Sim
from one import one
F = one(logic.functions())
class G(Sim):
    def __init__(s, car=None):
        s.F = {'ultra:' + k: v for k, v in F.items()}; s.v = {}; s.wrap = 0; s.count = 0; s.car = car; s.log = []; s.odd = ODD
        for k in mc.CONST: s.v[f'#c{k}', 'v'] = k
    def do(s, t):
        if t[0] == 'execute' and 'ultra:pas/parked' in t:
            if s.car and s.v['@s', 'u.vi'] == s.v['#pvi', 'v']: s.run('ultra:pas/parked')
            return
        if t[0] == 'function':
            s.log.append(t[1])
            if t[1] not in s.F or t[1] in ('ultra:pas/out', 'ultra:facing', 'ultra:front', 'ultra:dir', 'ultra:slot/loud'): return
            return s.run(t[1])
        if t[0] == 'execute' and 'store' in t and t[t.index('store') + 1] == 'success':      # conditions, then: does the rest hold?
            i = t.index('store')
            if i == 1 or s.cond(t[1:i] + ['run', 'x']) is not None: s.v[t[i + 3], t[i + 4]] = int(s.cond(t[i + 5:] + ([] if 'run' in t[i + 5:] else ['run', 'x'])) is not None)
            return
        if t[0] in ('execute', 'return', 'scoreboard'):
            try: return super().do(t)
            except (AssertionError, KeyError, IndexError, ValueError): s.odd.add(' '.join(t)[:150])
    def set(s, **k):
        for a, b in k.items(): s.v[('@s', 'u.' + a[2:]) if a.startswith('s_') else ('#' + a, 'v')] = int(b)
    def get(s, n): return s.v.get(('#' + n, 'v'), 0)
ODD = set(); random.seed(4); fail = 0
def shoot(st, speed, aside, height, dist, roll=0, crouch=0, gun=1, late=2):
    """aside, height: where the bullet passes the body as the shooter sees it, in metres."""
    g = G(); a, w = random.uniform(0, 6.283), random.uniform(0, 6.283); vx, vz = speed * math.cos(w), speed * math.sin(w)      # metres a tick
    X, Z = random.uniform(-400, 400), random.uniform(-400, 400); px, pz = X + dist * math.cos(a), Z + dist * math.sin(a)      # the body now
    sx, sz = px - vx * late, pz - vz * late; tx, tz = sx - X, sz - Z; l = math.hypot(tx, tz); tx, tz = tx - tz / l * aside, tz + tx / l * aside; dy = height - 1.5; n = math.sqrt(tx * tx + tz * tz + dy * dy)
    g.set(slot=0, live=2, wpn=0, gun=gun, rx=X * 1e4, rz=Z * 1e4, ry=15000, dx_=tx / n * 1e4, dz_=tz / n * 1e4, dy_=dy / n * 1e4, rt=1500000, tgt=0)
    g.set(on__1=1, dd__1=0, st__1=st, px__1=px * 1e4, pz__1=pz * 1e4, py__1=0, wx__1=vx * 1e4, wz__1=vz * 1e4, rl__1=roll, cr__1=crouch)
    g.run('ultra:pvp/gun'); assert not g.wrap; return g.get('tgt') == 6, g.get('hdm')
def rate(name, want, **k):
    global fail
    n = 150; q = [shoot(aside=random.uniform(*k['a']) * random.choice((-1, 1)), height=random.uniform(*k['h']), dist=random.uniform(*k['d']), **{x: y for x, y in k.items() if len(x) > 1}) for _ in range(n)]; r = sum(h for h, _ in q) / n; ok = abs(r - want) < .011; fail += not ok
    print('ok ' if ok else 'BAD', f'{name:46s} counted {r * 100:5.1f} %  wanted {want * 100:.0f} %')
rate('standing, near', 1, st=0, speed=0, a=(0, .28), h=(.1, 1.75), d=(3, 60)); rate('standing, 60 to 140 m', 1, st=0, speed=0, a=(0, .25), h=(.2, 1.7), d=(60, 140))
rate('running, near', 1, st=0, speed=.315, a=(0, .28), h=(.1, 1.75), d=(4, 60)); rate('running, seen 4 ticks late', 1, st=0, speed=.315, late=4, a=(0, .28), h=(.1, 1.75), d=(4, 60)); rate('driving fast', 1, st=1, speed=1.3, a=(0, .25), h=(.3, 1.7), d=(15, 90))
rate('beside somebody who stands', 0, st=0, speed=0, a=(.42, 1.5), h=(.1, 1.75), d=(3, 60)); rate('over somebody who stands', 0, st=0, speed=0, a=(0, .2), h=(1.95, 3), d=(3, 60))
rate('over somebody who crouches', 0, st=0, speed=.05, crouch=10000, a=(0, .2), h=(1.52, 1.85), d=(3, 60)); rate('somebody who crouches', 1, st=0, speed=.05, crouch=10000, a=(0, .28), h=(.1, 1.35), d=(3, 60))
rate('over somebody who rolls', 0, st=0, speed=.3, roll=9, a=(0, .2), h=(1.02, 1.85), d=(3, 60)); rate('somebody who rolls', 1, st=0, speed=.3, roll=9, a=(0, .28), h=(.1, .88), d=(3, 60))
# the one beside the driver
def ride():
    g = G(car=True); g.set(slot=0, st=1, pas=1, ph=1, vk=0, kpr=0, on__1=1, st__1=1, pa__1=0, vk__1=0, mx__1=50000, mz__1=70000, sf=0, sl=-3600, hx=0, hz=10000, s_px=50000, s_pz=70000, s_py=5000, s_b=5000, pv__0=0)
    out = lambda: 'ultra:pas/out' in g.log; o = []
    def tick(n):
        for i in range(n): g.set(now=g.get('now') + 1); g.run('ultra:pas/tick')
    tick(5); o.append(('rides along', not out() and g.get('mx') == 50000))
    g.set(st__1=0, pv__0=7, s_vi=7); tick(40); o.append(('stays when the driver has got out', not out()))
    g.set(s_px=90000, s_on=1); tick(5); o.append(('goes along when the car is pushed', not out() and g.get('mx') == 90000))
    g.set(on__2=1, st__2=1, pa__2=0, vi__2=7, vk__2=0, mx__2=90000, mz__2=70000); g.car = None; tick(3); o.append(('another one drives on with it', not out() and g.get('ph') == 2 and g.get('pv__0') == 0))
    g.set(mx__2=130000); tick(1); o.append(('and it rides along with that one', not out() and g.get('mx') == 130000))
    g.set(st__2=0, pv__0=8, s_vi=8); g.car = True; tick(5); o.append(('stays again', not out())); g.car = None; tick(6); o.append(('is out when the car is gone', out())); return o
for n, ok in ride(): fail += not ok; print('ok ' if ok else 'BAD', n)
print('not understood:', *sorted(ODD)[:8], sep='\n  ') if ODD else 0; sys.exit(fail > 0)
