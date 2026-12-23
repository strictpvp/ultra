"""blender -b --python blend.py -- [look] [bake] [save]: the street in Blender; bakes light; renders pictures to check it."""
import bpy,sys,time,math
import numpy as np
from pathlib import Path
D=Path(__file__).parent;W=D/'work';args=sys.argv[sys.argv.index('--')+1:];Z=np.load(W/'city.npz');T=np.load(W/'tex.npz')
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;sc.render.engine='CYCLES';cy=sc.cycles;cy.device='CPU';sc.render.threads_mode='FIXED';sc.render.threads=5
B=lambda p:np.stack([p[...,0],-p[...,2],p[...,1]],-1)
names=T['names'].tolist()+['sign','glass','glow','clear','rim'];SIZE=T['size'].tolist()+[1,1,1,1,1]
def image(n,a,cs='sRGB'):
    h,w=a.shape[:2];im=bpy.data.images.new(n,w,h);im.colorspace_settings.name=cs;f=np.ones((h,w,4),np.float32);f[...,:3]=a[::-1].astype(np.float32)/255;im.pixels.foreach_set(f.ravel());im.pack();return im
MT=[]
def material(i,n):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;N=t.nodes;L=t.links;b=N['Principled BSDF'];at=N.new('ShaderNodeVertexColor');at.layer_name='tint'
    if i<17:
        uv=N.new('ShaderNodeUVMap');uv.uv_map='tile';im=N.new('ShaderNodeTexImage');im.image=image(n,T['signs'] if i==16 else T['img'][i]);L.new(uv.outputs[0],im.inputs[0]);mx=N.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;L.new(im.outputs[0],mx.inputs[6]);L.new(at.outputs[0],mx.inputs[7]);L.new(mx.outputs[2],b.inputs['Base Color'])
        b.inputs['Roughness'].default_value=.5 if i==16 else float(T['rough'][i])
        if n=='leaf':
            sp=N.new('ShaderNodeSeparateColor');L.new(im.outputs[0],sp.inputs[0]);k=N.new('ShaderNodeMath');k.operation='LESS_THAN';k.inputs[1].default_value=.6;L.new(sp.outputs[2],k.inputs[0]);L.new(k.outputs[0],b.inputs['Alpha'])
    elif n=='clear':g=N.new('ShaderNodeBsdfTransparent');g.inputs[0].default_value=(.86,.88,.88,1);L.new(g.outputs[0],N['Material Output'].inputs[0])
    elif n=='rim':b.inputs['Base Color'].default_value=(.35,.35,.37,1)
    elif n=='glass':b.inputs['Base Color'].default_value=(.03,.035,.04,1);b.inputs['Roughness'].default_value=.05
    else:
        e=N.new('ShaderNodeEmission');e.name='lamp';e.inputs[1].default_value=22.;L.new(at.outputs[0],e.inputs[0]);L.new(e.outputs[0],N['Material Output'].inputs[0])
    return m
MT=[material(i,n) for i,n in enumerate(names)]
def mesh(n,a,light=None):
    P=B(a['P']);f=len(P);me=bpy.data.meshes.new(n);me.vertices.add(f*4);me.vertices.foreach_set('co',P.reshape(-1).astype(np.float32));me.loops.add(f*4);me.loops.foreach_set('vertex_index',np.arange(f*4));me.polygons.add(f);me.polygons.foreach_set('loop_start',np.arange(f)*4)
    for m in MT:me.materials.append(m)
    me.polygons.foreach_set('material_index',a['mat'].astype(int));sz=np.array(SIZE)[a['mat'].astype(int)][:,None,None];t=a['T']/sz;s=a['mat']==16;t[s]=a['T'][s]*128/2048;t[s,:,1]=1-t[s,:,1]
    u=me.uv_layers.new(name='tile');u.data.foreach_set('uv',t.reshape(-1).astype(np.float32))
    if light is not None:u=me.uv_layers.new(name='light');u.data.foreach_set('uv',light.reshape(-1).astype(np.float32));me.uv_layers.active=u
    c=me.color_attributes.new('tint','FLOAT_COLOR','CORNER');k=np.ones((f*4,4),np.float32);k[:,:3]=np.repeat(a['tint'],4,0);c.data.foreach_set('color',k.ravel());me.update();me.validate();me.normals_split_custom_set(B(a['N']).reshape(-1,3).tolist());return me
get=lambda k:{x:Z[k+x] for x in('P','N','T','mat','tint')}
def add(n,me,col):o=bpy.data.objects.new(n,me);col.objects.link(o);return o
def coll(n):c=bpy.data.collections.new(n);sc.collection.children.link(c);return c
CS,CP,CF=coll('Town'),coll('Things'),coll('Far');town=get('s_');g=town['mat']==17;t=town['tint'];town['mat'][g&(t[:,0]>.9)&(t[:,2]<.95)]=19;page=np.where(Z['s_probe']==1,3,Z['page']);TOWN=[]
for i in range(4):q=page==i;TOWN.append(add(['page0','page1','page2','small'][i],mesh(f'town{i}',{k:v[q] for k,v in town.items()},Z['full'][q] if i<3 else None),CS))
fa=get('f_');q=Z['lodc']<0;fa={k:v[q] for k,v in fa.items()};fa['P']=fa['P']*16;add('far',mesh('far',fa),CF)
PM={n:mesh('thing_'+n,get(f'p_{n}_')) for n in Z['prop'].tolist()}
for n,(x,y,z,t) in zip(Z['place_name'].tolist(),Z['place']):
    o=add(n,PM[n],CP);h=Z['h_'+n];o.location=(x,-z,y+h[1]);o.rotation_euler=(0,0,math.radians(t))
SUN=np.array((.66,.44,.40));SUN/=np.linalg.norm(SUN);SC=np.array((1.,.80,.60))*3.1
l=bpy.data.lights.new('sun','SUN');l.energy=math.pi*3.1;l.color=(1,.8,.6);l.angle=math.radians(1.1);sun=bpy.data.objects.new('sun',l);sc.collection.objects.link(sun)
from mathutils import Vector
sun.rotation_euler=Vector(B(SUN)).to_track_quat('Z','Y').to_euler()
w=bpy.data.worlds.new('sky');sc.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');cr=N.new('ShaderNodeValToRGB');L.new(tc.outputs['Generated'],sx.inputs[0]);L.new(sx.outputs[2],cr.inputs[0]);L.new(cr.outputs[0],N['Background'].inputs[0]);e=cr.color_ramp.elements;e[0].position=0;e[0].color=(.92,.64,.52,1);e[1].position=.85;e[1].color=(.16,.28,.55,1);q=e.new(.24);q.color=(.46,.48,.62,1)
ROOM=[]                                                                       # soft helping light in rooms that only have small lamps
DIM={k:e for e,l in((22,'pc pc2 arcade sing bar'),(120,'villa'),(150,'cafe cafe2 cafe3 bbq record toy bakery hotel photo cloth cloth2 book gym flower')) for k in l.split()}
for (x,y,z),k in zip(Z['rooms'],Z['roomk'].tolist()):
    for yy in((2.75,) if k!='villa' else (6.1,9.3)):
        for dx in((-2.6,2.6) if k!='villa' else (-4.2,4.2)):
            l=bpy.data.lights.new('room','AREA');l.energy=DIM.get(k,60)*.5;l.color=(.75,.70,1.) if DIM.get(k)==22 else (1.,.86,.68);l.shape='RECTANGLE';l.size=2.5;l.size_y=6;o=bpy.data.objects.new('room',l);sc.collection.objects.link(o);o.location=(x+dx,-z,yy);o.visible_camera=False;ROOM.append(o)
sc.view_settings.view_transform='AgX';sc.view_settings.exposure=-.6
def look(n,eye,to,lens=24):
    c=bpy.data.cameras.new(n);c.lens=lens;o=bpy.data.objects.new(n,c);sc.collection.objects.link(o);e,t=Vector(B(np.array(eye,float))),Vector(B(np.array(to,float)));o.location=e;o.rotation_euler=(t-e).to_track_quat('-Z','Y').to_euler();sc.camera=o
    sc.render.resolution_x=800;sc.render.resolution_y=450;cy.samples=12;cy.use_denoising=True;sc.render.image_settings.file_format='JPEG';sc.render.filepath=str(W/f'look_{n}.jpg');bpy.ops.render.render(write_still=True)
VIEW=dict(main=((-36,2.4,1),(-70,3,-3)),east=((34,2.6,1),(70,3,-4)),mart=((-83.5,1.9,-11.2),(-81.5,1.2,-18)),pc=((44,1.9,-10.8),(48,1.2,-18)),chicken=((57,1.9,-11),(63,1.2,-18)),park=((-22,3.2,-12),(2,1.5,-27)),alley=((-88,2.2,-22.5),(-60,2,-22)),estate=((104,3,31),(125,12,14)),back=((-88,2.4,41),(-60,3.5,33)),flat=((-52.3,5.2,34),(-49.5,4.5,28)),top=((-60,60,70),(0,0,0)),arcade=((-50,1.9,10.9),(-46,1.2,18)))
VIEW.update(flat=((114.9,5.2,23.8),(118.7,4.5,19.6)),kitchen=((114.9,5.2,19.4),(118.7,4.4,25.0)),lobby=((115.1,1.8,19.0),(112.2,1.6,25.0)),bbq=((-59,1.9,10.4),(-62,1.1,17)),cafe=((-71,1.9,-10.6),(-66,1.2,-17)),cars=((-77,2.2,.5),(-81,.8,4.6)))
VIEW.update(moto=((-91.5,1.5,5.2),(-94,.6,7.6)),north=((-45,2.2,1.5),(-66,3.4,-9.5)))
if 'look' in args:
    for n in args[args.index('look')+1].split(','):look(n,*VIEW[n])
if 'bake' in args:
    t0=time.time();cy.max_bounces=5;cy.diffuse_bounces=4;cy.glossy_bounces=1;cy.sample_clamp_indirect=1.5;CP.hide_render=True;cy.use_denoising=False
    def bake(o,size,filt,smp,sun_on,sky_on):
        sun.hide_render=not sun_on
        for o_ in ROOM:o_.hide_render=not sky_on
        MT[18].node_tree.nodes['lamp'].inputs[1].default_value=22. if sky_on else 0.
        w.node_tree.nodes['Background'].inputs[1].default_value=1. if sky_on else 0.
        im=bpy.data.images.new('bake',size,size,float_buffer=True,alpha=False)
        for m in MT:
            n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n;n.select=True
        for x in bpy.context.selected_objects:x.select_set(False)
        o.select_set(True);bpy.context.view_layer.objects.active=o;cy.samples=smp;bpy.ops.object.bake(type='DIFFUSE',pass_filter=filt,margin=0,use_clear=True)
        a=np.empty(size*size*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im)
        for m in MT:m.node_tree.nodes.remove(m.node_tree.nodes.active)
        print('bake',filt,'%.0fs'%(time.time()-t0),flush=True);return a.reshape(size,size,4)[...,:3].copy()
    # light map pages, then little squares for the light cells: one faces up for the sky, one faces the sun
    I=[];S=[]
    for i in range(3):I.append(bake(TOWN[i],1024,{'INDIRECT'},160,True,True)+bake(TOWN[i],1024,{'DIRECT'},160,False,True));S.append(bake(TOWN[i],2048,{'DIRECT'},12,True,False)[...,0])
    np.savez_compressed(W/'light.npz',ind=np.array(I,np.float16),sun=np.array(S,np.float16))
    g=np.argwhere(Z['need']);C=np.array((-144.,0.,-64.))+(g+.5)*np.array((.5,1.,.5));k=len(C);R=math.ceil(math.sqrt(k));uv=np.stack([np.arange(k)%R,np.arange(k)//R],-1);c=np.array([(0,1),(0,0),(1,0),(1,1)],float);UV=(uv[:,None]+c)/R
    def probe(d):
        d=np.array(d,float);u=np.cross((0,0,1.) if abs(d[1])>.9 else (0,1.,0),d);u/=np.linalg.norm(u);v=np.cross(d,u);q=np.array([-u+v,-u-v,u-v,u+v])*.004;P=C[:,None]+q;a=dict(P=P,N=np.broadcast_to(d,P.shape),T=np.zeros((k,4,2)),mat=np.zeros(k,int),tint=np.ones((k,3)));o=add('probe',mesh('probe',a,UV),CS)
        for f in('visible_camera','visible_diffuse','visible_glossy','visible_shadow'):setattr(o,f,False)
        return o
    o=probe((0,1,0));V=bake(o,R,{'INDIRECT'},48,True,True)+bake(o,R,{'DIRECT'},48,False,True);bpy.data.objects.remove(o);o=probe(SUN);Q=bake(o,R,{'DIRECT'},16,True,False);bpy.data.objects.remove(o)
    np.savez_compressed(W/'probe.npz',ind=V.reshape(-1,3)[:k].astype(np.float16),sun=(Q.reshape(-1,3)[:k,0]/SC[0]).astype(np.float16));print('done',flush=True)
if 'save' in args:bpy.ops.wm.save_as_mainfile(filepath=str(D/'town.blend'),compress=True)
