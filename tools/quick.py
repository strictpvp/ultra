"""quick.py [d] [s] : d = datapack only into the test world, s = shaders into the test world's pack (constants of the last full build)"""
import sys,pickle,shutil,zipfile,time
from pathlib import Path
S=Path(__file__).parent;R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R));a=sys.argv[1:];sys.argv=['x']
import pack as build,world
K=S/'const.pkl';W=S/'mc/saves/U'
if 'full' in a:
    st=build.street
    def f(s,u,m):o=st(s,u,m);pickle.dump((o,world.FARS),open(K,'wb'));return o
    build.street=f;src=(R/"pack.py").read_text();exec(compile(src[src.index("if __name__=='__main__':"):].replace("if __name__=='__main__':","if 1:"),'b','exec'),{**vars(build),'sys':sys})
t=time.time()
if 'd' in a:
    c,F=pickle.load(open(K,'rb'));world.FARS[:]=F;dp=W/'datapacks/ultra';shutil.rmtree(dp,ignore_errors=True);build.datapack(dp)
    import os;os.chdir(S/'mc');exec(open('dbg.py').read(),{'__file__':str(S/'mc/dbg.py')})
if 's' in a:
    c,F=pickle.load(open(K,'rb'))
    class Stop(Exception):pass
    class Sh:
        a=None;n=0;rows=0;s=None;room=0
        def __init__(s,*k):pass
        def quads(s,*k,**q):return build.np.zeros(1,int)
        def model(s,*k):return {}
        def pad(s):pass
        def finish(s):pass
    tmp=S/'rp';shutil.rmtree(tmp,ignore_errors=True)
    build.sheet.Sheet=Sh;build.street=lambda *k:c;png=build.sheet.png
    def p2(p,x):
        Path(p).parent.mkdir(parents=True,exist_ok=True)
        if x is None or not any(k in str(p) for k in('ui.png','anim.png')):return
        png(p,x)
    build.sheet.png=p2;q=build.subprocess.run
    class A:shape=0
    Sh.a=build.np.zeros((1,1,3));build.sheet.STEP=[]
    build.resources(tmp)
    z=W/'resourcepacks/resources.zip';keep={}
    new={str(f.relative_to(tmp)):f.read_bytes() for f in tmp.rglob('*') if f.is_file() and('shaders' in str(f) or 'post_effect' in str(f) or f.name in('ui.png','anim.png'))}
    old=zipfile.ZipFile(z);out=S/'n.zip'
    with zipfile.ZipFile(out,'w',zipfile.ZIP_STORED) as o:
        for i in old.infolist():
            if i.filename not in new:o.writestr(i,old.read(i.filename),zipfile.ZIP_STORED)
        for n,b in new.items():o.writestr(n,b)
    shutil.move(out,z);shutil.rmtree(tmp)
print('done %.0f s'%(time.time()-t))
