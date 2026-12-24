"""Builds the whole map into dist/: python3 build.py
Every stage runs only when something it depends on has changed (all: everything again). At the end there are dist/ULTRA (the world) and dist/ULTRA.zip."""
import ast,hashlib,json,re,subprocess,sys,threading,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent;C=ROOT/'city';W=C/'work';STAMPS=W/'stamps.json'
# name: (what is shown, script, files it reads besides its own code, files it writes)
STAGE=dict(
    motion=('플레이어와 NPC 동작','rig/clips.py',[],['rig/work/clips.npz']),
    arms=('총 모델','gunart.py',[],['city/work/guns.npz']),
    tex=('재질과 간판 그림','city/tex.py',[],['city/work/tex.npz','city/work/icons.npy']),
    props=('소품과 차 모델','city/propdata.py',['city/rays.c','city/work/tex.npz'],['city/work/props.npz']),
    outer=('섬: 도로, 산, 호수, 나무','city/outer.py',['city/work/tex.npz'],['city/work/outer.npz']),
    town=('도시: 거리, 건물, 실내','city/prep.py',['city/rays.c','city/work/tex.npz'],['city/work/city.npz']),
    light=('도시 조명','city/light.py',['city/light.c','city/work/city.npz','city/work/tex.npz'],['city/work/light.npz','city/work/solid.npz','city/work/probe.npz']))
def code(f,seen=None):
    """A script and every script of ours that it imports."""
    seen=set() if seen is None else seen
    if f in seen:return seen
    seen.add(f)
    for n in ast.walk(ast.parse(f.read_text())):
        for m in([a.name for a in n.names] if isinstance(n,ast.Import) else [n.module] if isinstance(n,ast.ImportFrom) and n.module else []):
            g=f.parent/(m.split('.')[0]+'.py')
            if g.exists():code(g,seen)
    return seen
def sign(k):
    """Changes when the code or the data that go into a stage change."""
    _,s,r,_=STAGE[k];h=hashlib.sha1()
    for f in sorted(code(ROOT/s)):h.update(ast.dump(ast.parse(f.read_text())).encode())      # comments and line breaks do not count
    for f in r:h.update((ROOT/f).read_bytes())
    return h.hexdigest()
def run(cmd,cwd):
    """Runs a script and passes on what it says; says itself that it is still at work when nothing comes for a while."""
    p=subprocess.Popen([sys.executable,'-u','-W','ignore',*cmd],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True);t0=last=time.time();done=threading.Event()
    def alive():
        nonlocal last
        while not done.wait(1):
            if time.time()-last>10:last=time.time();print(f'      ... 계산 중 ({last-t0:.0f}초째)',flush=True)
    threading.Thread(target=alive,daemon=True).start()
    try:
        for l in p.stdout:last=time.time();print('      '+l.rstrip(),flush=True)
        if p.wait():sys.exit(f'\n실패: {cmd[0]} (위의 오류를 보세요)')
    finally:
        done.set()
        if p.poll() is None:p.kill()
if __name__=='__main__':
    t0=time.time();every='all' in sys.argv[1:];old=json.loads(STAMPS.read_text()) if STAMPS.exists() else {};n=len(STAGE)+1
    for i,(k,(what,s,_,out)) in enumerate(STAGE.items(),1):
        q=sign(k)
        if not every and old.get(k)==q and all((ROOT/f).exists() for f in out):print(f'[{i}/{n}] {what}: 바뀐 것 없음',flush=True);continue
        print(f'[{i}/{n}] {what} ...',flush=True);t=time.time();run([Path(s).name],(ROOT/s).parent);old[k]=q;STAMPS.write_text(json.dumps(old,indent=1)+'\n');print(f'[{i}/{n}] {what}: {time.time()-t:.0f}초',flush=True)
    print(f'[{n}/{n}] 월드 만들기 ...',flush=True);t=time.time();run(['pack.py'],ROOT);print(f'[{n}/{n}] 월드 만들기: {time.time()-t:.0f}초');z=ROOT/'dist/ULTRA.zip'
    print(f'\n끝: 모두 {time.time()-t0:.0f}초\n  {ROOT/"dist/ULTRA"}\n  {z} ({z.stat().st_size/1e6:.0f} MB)')
