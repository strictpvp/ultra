"""blender -b --python pv.py -- out.jpg 'expr' az el dist h [...]: draws meshes made by the town's own code"""
import sys,os
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'city'));import bpy,math,numpy as np,importlib
a=sys.argv[sys.argv.index('--')+1:];out=a[0];from shapes import *
bpy.ops.wm.read_factory_settings(use_empty=True);S_=bpy.context.scene;MM={}
def mat(m,t):
    k=(m,)+tuple(round(float(v),2) for v in t)
    if k in MM:return MM[k]
    b=bpy.data.materials.new('m');b.use_nodes=True;p=b.node_tree.nodes['Principled BSDF'];n=[x for x,i in MAT.items() if i==m][0];c=t if t[0]<1.9 else A(.13,.22,.36)*t[1]
    p.inputs['Base Color'].default_value=(*[min(float(v),1) for v in c],1);p.inputs['Roughness'].default_value=.55
    if t[0]>=1.9:p.inputs['Roughness'].default_value=.35;p.inputs['Coat Weight'].default_value=1.;p.inputs['Coat Roughness'].default_value=.05
    if n=='glass':p.inputs['Base Color'].default_value=(.02,.025,.03,1);p.inputs['Roughness'].default_value=.05;p.inputs['Alpha'].default_value=.45
    if n=='glow':p.inputs['Emission Color'].default_value=(*[min(float(v),1) for v in c],1);p.inputs['Emission Strength'].default_value=1.
    b.use_backface_culling=True;MM[k]=b;return b
def draw(arr,at,yaw=0):
    P=arr['P'];N=arr['N'];R=rot((0,1,0),yaw);P=P@R.T+A(*at);N=N@R.T;V=P.reshape(-1,3)[:,[0,2,1]]*A(1,-1,1);n=len(P);me=bpy.data.meshes.new('m');me.from_pydata(V.tolist(),[],[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)]);keys=[];idx=[]
    for i in range(n):
        m=mat(int(arr['mat'][i]),arr['tint'][i])
        if m not in keys:keys.append(m);me.materials.append(m)
        idx.append(keys.index(m))
    me.polygons.foreach_set('material_index',idx);me.polygons.foreach_set('use_smooth',[True]*n);ln=[]
    for p in me.polygons:
        for l in p.loop_indices:v=N[me.loops[l].vertex_index//4][me.loops[l].vertex_index%4];ln.append((v[0],-v[2],v[1]))
    me.normals_split_custom_set(ln);o=bpy.data.objects.new('o',me);S_.collection.objects.link(o)
exec(a[1]);W,H_=int(a[6]) if len(a)>6 else 1600,int(a[7]) if len(a)>7 else 700
s=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN'));s.data.energy=3.;s.data.angle=.05;s.rotation_euler=(.75,.35,.6);S_.collection.objects.link(s)
w=bpy.data.worlds.new('w');S_.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.72,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
bpy.ops.mesh.primitive_plane_add(size=200);g=bpy.context.object;g.data.materials.append(mat(0,(.22,.22,.22)))
c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S_.collection.objects.link(c);S_.camera=c;az,el,d,h=[float(v) for v in a[2:6]];c.data.lens=50
from mathutils import Vector
c.location=(d*math.sin(math.radians(az))*math.cos(math.radians(el)),-d*math.cos(math.radians(az))*math.cos(math.radians(el)),h+d*math.sin(math.radians(el)));c.rotation_euler=(Vector((0,0,h))-c.location).to_track_quat('-Z','Y').to_euler()
S_.render.engine='CYCLES';S_.cycles.samples=6;S_.cycles.max_bounces=2;S_.cycles.use_denoising=False;S_.view_settings.view_transform='Standard';S_.render.threads_mode='FIXED';S_.render.threads=4;S_.render.resolution_x=W;S_.render.resolution_y=H_;S_.render.image_settings.file_format='JPEG';S_.render.filepath=out;bpy.ops.render.render(write_still=True)
