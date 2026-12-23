"""Contact sheet of the motions: blender -b --python sheet.py -- out.jpg clip:frames ..."""
import bpy,sys,os,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from rig import *
a=sys.argv[sys.argv.index('--')+1:];out=a[0];z=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'work/clips.npz'));first=np.cumsum([0]+z['frames'].tolist())
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mat(n,c):
    m=bpy.data.materials.new(n);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.7;return m
M=dict(torso=mat('t',(.05,.35,.38)),head=mat('h',(.5,.3,.2)),larm=mat('a',(.55,.33,.23)),rarm=mat('r',(.42,.24,.16)),lthigh=mat('l',(.09,.10,.35)),lshin=mat('l2',(.09,.10,.35)),rthigh=mat('g',(.05,.055,.22)),rshin=mat('g2',(.05,.055,.22)))
def figure(v,at,yaw):
    c,s=math.cos(yaw),math.sin(yaw);Y=A([[c,0,s],[0,1,0],[-s,0,c]])
    for n,P in solve(v).items():
        L=sum(P[5][:5]);w,d=P[5][5:];N=1 if n=='head' else 26;V=[];F=[]
        for i in range(N+1):
            p,R=centre(P,L*i/N)
            for x,q in((-w,-d),(w,-d),(w,d),(-w,d)):
                e=Y@(p+R@A([x*.985,0,q*.985]));V.append((e[0]+at[0],-e[2]+at[1],e[1]))
            if i:F+=[(4*i-4+k,4*i-4+(k+1)%4,4*i+(k+1)%4,4*i+k) for k in range(4)]
        F+=[(0,1,2,3),(4*N+3,4*N+2,4*N+1,4*N)]
        m=bpy.data.meshes.new(n);m.from_pydata(V,[],F);m.update();m.materials.append(M[n]);o=bpy.data.objects.new(n,m);S.collection.objects.link(o)
        b=o.modifiers.new('b','BEVEL');b.width=.35;b.segments=2;b.limit_method='ANGLE'
def gun(v,at,yaw,long):
    c,s=math.cos(yaw),math.sin(yaw);Y=A([[c,0,s],[0,1,0],[-s,0,c]]);g=lambda *n:[v[K[i]] for i in n];n,Qh=solve(v)['head'][:2];Qc=Qh@turn(*g('hx','hz','hy')).T;p=n+Qc@A(g('gx','gy','gz'));R=Qc@turn(*g('grx','grz','gry'));V=[];F=[]
    for x0,x1,y0,y1,z0,z1 in(((-.4,.4,.5,1.7,-6,7),(-.2,.2,.8,1.2,7,10.2),(-.25,.25,-2,.5,1.8,2.8),(-.3,.3,-2,.4,-.8,.2)) if long else((-.25,.25,.6,1.5,-1,2.4),(-.28,.28,-1.8,.6,-.8,0))):
        b=len(V)
        for i in range(8):e=Y@(p+R@A([(x0,x1)[i&1],(y0,y1)[i>>1&1],(z0,z1)[i>>2]]));V.append((e[0]+at[0],-e[2]+at[1],e[1]))
        F+=[tuple(b+k for k in q) for q in((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5))]
    m=bpy.data.meshes.new('g');m.from_pydata(V,[],F);m.materials.append(mat('gun',(.02,.02,.02)));S.collection.objects.link(bpy.data.objects.new('g',m))
rows=a[1:];x=0;W=0
for r,sp in enumerate(rows):
    n,fr=sp.split(':');n,_,view=n.partition('@');i=z['names'].tolist().index(n);fr=[int(f) for f in fr.split(',')]
    for k,f in enumerate(fr):n[:3] in('smg','pis') and gun(z['data'][first[i]+f],(k*24,r*300),math.radians(float(view or 75)),n[:3]=='smg');figure(z['data'][first[i]+f],(k*22,0-r*0,),math.radians(float(view or 75))) if 0 else figure(z['data'][first[i]+f],(k*24,r*300),math.radians(float(view or 75)))
    W=max(W,len(fr))
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));sun.data.energy=3;sun.rotation_euler=(.8,.3,.5);S.collection.objects.link(sun)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.8
S.render.engine='CYCLES';S.cycles.samples=6;S.cycles.use_denoising=False;S.view_settings.view_transform='Standard';S.render.threads_mode='FIXED';S.render.threads=3
S.render.resolution_x=int(160*W);S.render.resolution_y=270;S.render.image_settings.file_format='JPEG'
bpy.ops.mesh.primitive_plane_add(size=4000)
for r in range(len(rows)):
    cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(cam);cam.data.type='ORTHO';cam.data.ortho_scale=24*max(W,1.69);cam.data.clip_end=200
    cam.location=((W-1)*12,r*300-120,30);cam.rotation_euler=(math.radians(83),0,0);cam.location.z=17+120*math.tan(math.radians(7));S.camera=cam;S.render.filepath=f'{out}.{r}.jpg';bpy.ops.render.render(write_still=True)
