import bpy,sys,json,math,time,os
from mathutils import Vector as V
H=os.path.dirname(os.path.abspath(__file__))+'/';G='/home/user/jeu-de-rink-hockey-3d-facon-ea-sports-fc/game/assets/'
shot,f0,f1,step,spp,W=sys.argv[1],*map(int,sys.argv[2:7])
out=sys.argv[7] if len(sys.argv)>7 else H+'r/'
P=lambda x,y,z:V((x,-z,y))
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;C=s.collection;s.render.fps=30
def imp(f):
    a=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);return[o for o in bpy.data.objects if o not in a]
def pr(m):
    m.use_nodes=True
    return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mat(n,col,r=.5,me=0,em=None,es=0):
    m=bpy.data.materials.new(n);b=pr(m);b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=me
    if em:b.inputs['Emission Color'].default_value=(*em,1);b.inputs['Emission Strength'].default_value=es
    return m
def light(kind,loc,to,e,col=(1,1,1),size=1,spot=.6,blend=.6):
    l=bpy.data.lights.new('l',kind);l.energy=e;l.color=col
    if kind=='AREA':l.size=size
    if kind=='SPOT':l.spot_size=spot;l.spot_blend=blend;l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);o.location=loc;o.rotation_euler=(V(to)-V(loc)).to_track_quat('-Z','Y').to_euler();C.objects.link(o);return o
def key(o,p,fr,v):
    setattr(o,p,v);o.keyframe_insert(p,frame=fr)
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.010,.016,.035,1);w.node_tree.nodes['Background'].inputs[1].default_value=.22
# ---- salle
if shot!='T':
    A=imp(G+'arena_palais.glb');keep={'boards','goal','goal_inner','stands','roof_truss','benches'}
    for o in A:
        if o.name.split('.')[0] not in keep:bpy.data.objects.remove(o)
    for m in bpy.data.materials:
        if m.name=='lamp':b=pr(m);b.inputs['Emission Color'].default_value=(1,.93,.8,1);b.inputs['Emission Strength'].default_value=14
        if m.name in('concrete','bench_plastic','nosing','steel','wall','door'):
            b=pr(m);[m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)];b.inputs['Base Color'].default_value=(.03,.04,.07,1);b.inputs['Roughness'].default_value=.7
        if m.name in('board_base','board_out'):pr(m).inputs['Base Color'].default_value=(.02,.03,.06,1)
        if m.name=='board_ads':
            b=pr(m);N=m.node_tree.nodes;t=N.new('ShaderNodeTexImage');t.image=bpy.data.images.load(H+'ads.png');u=N.new('ShaderNodeUVMap');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(-3,1,1);L=m.node_tree.links;L.new(u.outputs[0],mp.inputs[0]);L.new(mp.outputs[0],t.inputs[0]);[L.remove(l) for l in list(b.inputs['Base Color'].links)];L.new(t.outputs[0],b.inputs['Base Color']);L.new(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=.9
        if m.name in('plexi','net'):
            b=pr(m);b.inputs['Alpha'].default_value=.10 if m.name=='plexi' else .35
    for n in('goal','goal_inner'):
        for o in[o for o in bpy.data.objects if o.name==n]:
            o.location=P(17,0,0);o.rotation_mode='XYZ';o.rotation_euler=(0,0,math.pi)
bpy.ops.mesh.primitive_plane_add(size=1);fl=bpy.context.object;fl.scale=(40,20,1)
m=bpy.data.materials.new('sol');b=pr(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(H+'floor.jpg');m.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
b.inputs['Roughness'].default_value=.24;b.inputs['Coat Weight'].default_value=.5;b.inputs['Coat Roughness'].default_value=.12;fl.data.materials.append(m)
# lumières de téléphones et projecteurs dans le public
import random;random.seed(4);seats=json.load(open(G+'arena_palais.json'))['seats'];dot=mat('tel',(0,0,0),em=(.75,.86,1),es=22);warm=mat('tel2',(0,0,0),em=(1,.78,.5),es=16)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.028);ic=bpy.context.object;ic.data.materials.append(dot);ic2=ic.data.copy();ic2.materials[0]=warm;ic.location=(0,0,-9)
for q in random.sample(seats,260):
    o=bpy.data.objects.new('t',ic.data if random.random()<.75 else ic2);o.location=(q[0]+random.uniform(-.2,.2),q[1],q[2]+1+random.random()*.5);C.objects.link(o)
# ---- personnage
def fix(objs):
    for m in{sl.material for o in objs if o.type=='MESH' for sl in o.material_slots if sl.material}:
        b=pr(m);N=m.node_tree.nodes;L=m.node_tree.links;us=[o for o in objs if o.type=='MESH' and m.name in[x.material.name for x in o.material_slots if x.material]];at={a.name for o in us for a in o.data.attributes}
        if any(o.name.startswith('hair') for o in us):
            at_=N.new('ShaderNodeVertexColor');h=N.new('ShaderNodeAttribute');h.attribute_name='_HCOL';sp=N.new('ShaderNodeSeparateXYZ');L.new(h.outputs['Vector'],sp.inputs[0]);uv=N.new('ShaderNodeUVMap');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(230,34,1);L.new(uv.outputs[0],mp.inputs[0]);nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1;nz.inputs['Detail'].default_value=1;L.new(mp.outputs[0],nz.inputs['Vector'])
            def mth(op,a,b_):
                n=N.new('ShaderNodeMath');n.operation=op
                for i,x in enumerate((a,b_)):
                    if isinstance(x,(int,float)):n.inputs[i].default_value=x
                    else:L.new(x,n.inputs[i])
                return n.outputs[0]
            lhs=mth('ADD',mth('MULTIPLY',sp.outputs[0],.62),mth('MULTIPLY',mth('SUBTRACT',1,sp.outputs[2]),1.05));L.new(mth('SUBTRACT',1,mth('GREATER_THAN',lhs,mth('ADD',nz.outputs[0],.16))),b.inputs['Alpha'])
            c=(.085,.042,.02);[L.remove(l) for l in list(b.inputs['Base Color'].links)];mx=N.new('ShaderNodeVectorMath');mx.operation='SCALE';mx.inputs[0].default_value=c[:3];L.new(mth('ADD',mth('MULTIPLY',nz.outputs[0],1.0),.3),mx.inputs['Scale']);L.new(mx.outputs[0],b.inputs['Base Color'])
        if any(o.name.startswith('head') or o.name.startswith('limbs') for o in us):b.inputs['Subsurface Weight'].default_value=.0;b.inputs['Roughness'].default_value=.45
def player(n):
    o=imp(H+n+'.glb');fix(o)
    for q in o:
        if q.name.startswith('crosse') and q.type=='MESH':   # l'export retourne la texture de la crosse
            for l in q.data.uv_layers:
                for d in l.data:v_=d.uv.y;d.uv.y=(.5 if v_<.5 else 1.5)-v_
        if q.name.startswith('gk_visor') and q.type=='MESH':   # visière : film transparent, reflets sur les bords
            for sl in q.material_slots:
                m=sl.material;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();O=N.new('ShaderNodeOutputMaterial');T=N.new('ShaderNodeBsdfTransparent');G=N.new('ShaderNodeBsdfGlossy');G.inputs['Roughness'].default_value=.06;X=N.new('ShaderNodeMixShader');F=N.new('ShaderNodeLayerWeight');F.inputs[0].default_value=.12;T.inputs[0].default_value=(.94,.96,.98,1);L.new(F.outputs['Fresnel'],X.inputs[0]);L.new(T.outputs[0],X.inputs[1]);L.new(G.outputs[0],X.inputs[2]);L.new(X.outputs[0],O.inputs[0])
            q.visible_shadow=False
    return o
ballm=mat('balle',(.012,.012,.014),.33)
def ball(path=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.036);o=bpy.context.object;bpy.ops.object.shade_smooth();o.data.materials.append(ballm)
    if path:
        for i,p in enumerate(json.load(open(H+path))):key(o,'location',i,P(*p))
    return o
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));C.objects.link(cam);s.camera=cam;tgt=bpy.data.objects.new('tgt',None);C.objects.link(tgt);k=cam.constraints.new('TRACK_TO');k.target=tgt;k.track_axis='TRACK_NEGATIVE_Z';k.up_axis='UP_Y';cam.data.dof.use_dof=True
def camera(a,b,ta,tb,lens,fst,foc=None,n=74):
    key(cam,'location',0,P(*a));key(cam,'location',n,P(*b));key(tgt,'location',0,P(*ta));key(tgt,'location',n,P(*tb));cam.data.lens=lens;cam.data.dof.aperture_fstop=fst
    if foc:cam.data.dof.focus_object=foc
    else:cam.data.dof.focus_object=tgt
cold=(.55,.72,1);hot=(1,.86,.68)
def beam(top,bot,r,col,e):
    '''faisceau de projecteur visible dans l'air : cône lumineux transparent, plus fort en haut et au centre'''
    a,b=V(top),V(bot);h=(b-a).length;bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r,radius2=.10,depth=h,end_fill_type='NOTHING',location=(a+b)/2,rotation=(a-b).to_track_quat('Z','Y').to_euler());o=bpy.context.object;bpy.ops.object.shade_smooth()
    m=bpy.data.materials.new('f');m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();O=N.new('ShaderNodeOutputMaterial');T=N.new('ShaderNodeBsdfTransparent');E=N.new('ShaderNodeEmission');E.inputs[0].default_value=(*col,1);A=N.new('ShaderNodeAddShader');tc=N.new('ShaderNodeTexCoord');sx=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],sx.inputs[0]);lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5
    def M(op,x,y):
        n=N.new('ShaderNodeMath');n.operation=op
        for i,q in enumerate((x,y)):
            if isinstance(q,(int,float)):n.inputs[i].default_value=q
            else:L.new(q,n.inputs[i])
        return n.outputs[0]
    L.new(M('MULTIPLY',M('MULTIPLY',M('POWER',sx.outputs[2],2.2),M('POWER',M('SUBTRACT',1,lw.outputs['Facing']),2.5)),e),E.inputs[1]);L.new(T.outputs[0],A.inputs[0]);L.new(E.outputs[0],A.inputs[1]);L.new(A.outputs[0],O.inputs[0]);o.data.materials.append(m);o.visible_shadow=False;o.visible_diffuse=False
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=a);q=bpy.context.object;q.data.materials.append(mat('spot',(0,0,0),em=col,es=60));q.visible_diffuse=False
if shot=='A':
    player('A');ba=ball('A_ball.json');camera((.62,.10,2.05),(.40,.12,1.62),(.05,.12,.6),(.08,.10,.75),42,2.0,ba)
    l=light('SPOT',P(-1.5,7,-5),P(0,0,.6),0,hot,.25,.5);L=l.data
    for f,e in((0,0),(9,0),(10,5200),(12,300),(16,6200),(18,1500),(22,6500)):L.energy=e;L.keyframe_insert('energy',frame=f)
    light('SPOT',P(4.5,3.2,-4),P(0,.6,.3),700,cold,.4,.6);light('AREA',P(-2,2.4,3.5),P(0,.3,.7),14,cold,1.5)
if shot=='B':
    player('B');camera((.9,1.45,-1.9),(-.55,1.80,6.75),(0,1.28,.2),(0,1.27,9.0),30,3.2,bpy.data.objects.get('root'));[beam(P(x,9.5,z),P(x*.45,0,z-5),1.5,cold if x%2 else hot,.55) for x,z in((-9,16),(-5,19),(-1,17),(4,19),(9,16))]
    for x in(-5,0,5):light('SPOT',P(x,8,13),P(x*.25,.5,3.5),3200,(1,.95,.88),.3,.62)
    light('AREA',P(-2.5,3.2,-2),P(0,1.2,3),110,cold,2)
if shot=='C':
    player('C');[setattr(o,'location',P(0,0,-1.25)) or setattr(o,'rotation_euler',(0,0,-math.pi/2)) for o in bpy.data.objects if o.name in('goal','goal_inner')]
    camera((1.35,.62,3.1),(.50,.86,2.15),(0,.84,0),(0,1.0,0),36,2.2);[beam(P(x,9.5,-11),P(x*.5,0,-4),1.4,cold if x%2 else hot,.5) for x in(-9,-4,3,8)]
    light('SPOT',P(-3.2,4.2,-3.5),P(0,.8,0),2600,cold,.3,.6);light('SPOT',P(3.4,4.2,-3.2),P(0,.8,0),2600,hot,.3,.6);k_=light('AREA',P(1.8,2.6,3.2),P(0,.8,0),75,hot,1.2)
if shot=='D':
    player('D');ba=ball('D_ball.json');camera((2.05,.38,3.35),(1.45,.32,3.25),(.0,.80,.3),(.05,.76,.85),24,2.8);[beam(P(x,9.5,-12),P(x*.5,0,-5),1.5,cold if x%2 else hot,.5) for x in(-13,-8,-3,2)]
    light('SPOT',P(-3.5,5.5,-3.5),P(0,.6,.8),5200,cold,.3,.6);light('SPOT',P(4,5,-2.5),P(0,.6,.8),3600,hot,.3,.6);light('AREA',P(.6,2.4,5),P(0,.7,.8),95,hot,1.4)
if shot=='T':
    def txt(t,f,size,x,z,m,ex=.05):
        c=bpy.data.curves.new(t,'FONT');c.body=t;c.font=bpy.data.fonts.load(H+f);c.size=size;c.extrude=ex;c.bevel_depth=.008;c.bevel_resolution=2;c.align_x='CENTER';c.space_character=1.02;o=bpy.data.objects.new(t,c);o.location=(x,0,z);o.rotation_euler=(math.pi/2,0,0);C.objects.link(o);c.materials.append(m);return o
    met=mat('metal',(.9,.92,.96),.28,.55,(.8,.88,1),.10);org=mat('orange',(1,.10,.005),.35,0,(1,.09,.004),.35)
    fl.scale=(40,40,1);fl.data.materials[0]=mat('noir',(.012,.014,.02),.16);bois=mat('bois',(.4,.17,.05),.36);N=bois.node_tree.nodes;L=bois.node_tree.links;tc=N.new('ShaderNodeTexCoord');mp=N.new('ShaderNodeMapping');mp.inputs['Rotation'].default_value=(0,0,.42);mp.inputs['Scale'].default_value=(900,45,45);nz=N.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=1;nz.inputs['Detail'].default_value=3;rp=N.new('ShaderNodeValToRGB');rp.color_ramp.elements[0].position=.3;rp.color_ramp.elements[1].position=.7;rp.color_ramp.elements[0].color=(.26,.095,.025,1);rp.color_ramp.elements[1].color=(.50,.235,.075,1);L.new(tc.outputs['Object'],mp.inputs[0]);L.new(mp.outputs[0],nz.inputs['Vector']);L.new(nz.outputs[0],rp.inputs[0]);L.new(rp.outputs[0],pr(bois).inputs['Base Color'])
    import addon_utils;addon_utils.enable('io_curve_svg');av=set(bpy.data.objects);bpy.ops.import_curve.svg(filepath=H+'logo.svg');G_=[o for o in bpy.data.objects if o not in av];bpy.context.view_layer.update()
    P_=[o.matrix_world@V(c) for o in G_ for c in o.bound_box];x0,x1=min(p.x for p in P_),max(p.x for p in P_);y0,y1=min(p.y for p in P_),max(p.y for p in P_);k_=1.12/(y1-y0);lo=bpy.data.objects.new('logo',None);C.objects.link(lo)
    G_.sort(key=lambda o:min((o.matrix_world@V(c)).x for c in o.bound_box));print('LOGO',[(o.name,len(o.data.splines)) for o in G_],(x1-x0)*k_)
    for i,o in enumerate(G_):
        big=(o.dimensions.y>.8*(y1-y0));w7=i>=len(G_)-2;c=o.data;c.dimensions='2D';c.fill_mode='BOTH';c.extrude=(.085 if w7 and not big else .08)/k_;c.bevel_depth=.007/k_;c.bevel_resolution=2;c.materials.clear();c.materials.append(bois if w7 and big else met);o.parent=lo
    lo.scale=(k_,)*3;lo.rotation_euler=(math.pi/2,0,0);lo.location=(.55-(x0+x1)/2*k_,0,.012-y0*k_);a=G_[0]
    tr=imp(H+'p_trophy_world.glb');ba=ball();key(ba,'location',0,(-3.6,-1.0,.036));ba.scale=(2.4,)*3;ba.location.z=.087;key(ba,'location',0,(-4.2,-.62,.087));key(ba,'location',60,(2.62,-.62,.087));key(ba,'rotation_euler',0,(0,0,0));key(ba,'rotation_euler',60,(0,70,0))
    root=[o for o in tr if o.parent is None][0];root.location=(-3.05,.05,0);root.scale=(1.9,)*3
    key(cam,'location',0,(-1.3,-5.4,.32));key(cam,'location',74,(0,-7.6,.72));key(tgt,'location',0,(-.7,0,.5));key(tgt,'location',74,(-.25,0,.58));cam.data.lens=38;cam.data.dof.aperture_fstop=5.6;cam.data.dof.focus_object=a
    light('AREA',(0,3.5,3.2),(0,0,.5),420,cold,3);lx=light('AREA',(-6,-2.5,2.2),(0,0,.5),520,(1,1,1),1.0);key(lx,'location',0,(-6,-2.5,2.4));key(lx,'location',60,(4.5,-3.2,2.4));light('AREA',(4,-3,3),(0,0,.4),90,hot,2)
    lx.constraints.new('TRACK_TO').target=a;lx.constraints[0].track_axis='TRACK_NEGATIVE_Z';lx.constraints[0].up_axis='UP_Y'
    bpy.data.worlds['w'].node_tree.nodes['Background'].inputs[1].default_value=.25
if shot=='K':
    fl.data.materials[0]=mat('noir',(.012,.014,.02),.14)
    X=[(-2,.75),(2,.75),(-1,.32),(1,.32),(0,0)]
    for i,(x,y) in enumerate(X):
        bpy.ops.mesh.primitive_plane_add(size=1);o=bpy.context.object;bpy.ops.object.mode_set(mode='OBJECT');o.scale=(.95,1.742,1);m=bpy.data.materials.new('c%d'%i);b=pr(m);t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(H+'carte%d.png'%[3,4,1,2,0][i]);L=m.node_tree.links;L.new(t.outputs[0],b.inputs['Base Color']);L.new(t.outputs[0],b.inputs['Emission Color']);L.new(t.outputs[1],b.inputs['Alpha']);b.inputs['Emission Strength'].default_value=.42;b.inputs['Roughness'].default_value=.3;o.data.materials.append(m)
        f=2+i*4;key(o,'location',0,(x*1.02,y+1.2,-1.2));key(o,'location',f,(x*1.02,y+1.2,-1.2));key(o,'location',f+11,(x*1.02,y,.95));o.rotation_mode='XYZ';key(o,'rotation_euler',f,(math.pi/2,0,-x*.16+math.pi*1.5));key(o,'rotation_euler',f+15,(math.pi/2,0,-x*.16))
    key(cam,'location',0,(-1.5,-5.6,.75));key(cam,'location',60,(.35,-4.9,1.05));key(tgt,'location',0,(0,0,.9));key(tgt,'location',60,(0,0,.93));cam.data.lens=33;cam.data.dof.aperture_fstop=5.6
    light('AREA',(-4,-4,4),(0,0,.9),220,cold,2);light('AREA',(4,-4,3),(0,0,.9),160,hot,2)
    for x in(-6,-2.4,1.6,5.4):beam((x,6,9.5),(x*.6,2,0),1.3,cold if x<0 else hot,.5)
if shot=='W':
    tr=imp(H+'p_trophy_world.glb');root=[o for o in tr if o.parent is None][0];root.location=(0,0,0);root.scale=(2.2,)*3
    for f in(0,75):
        a_=-.55+f/75*.95;key(cam,'location',f,(math.sin(a_)*3.5,-math.cos(a_)*3.5,.45+f*.004))
    tgt.location=(0,0,.80);cam.data.lens=34;cam.data.dof.aperture_fstop=2.2
    light('AREA',(-2.5,-2.5,2.6),(0,0,.6),120,(1,1,1),1.2);light('SPOT',(3,3.5,4.5),(0,0,.6),2600,cold,.3,.4);light('SPOT',(-3,3.5,4.5),(0,0,.6),2600,hot,.3,.4)
    for x in(-9,-5,-1,3,7):beam((x,9,9.5),(x*.5,4,0),1.5,cold if x%4 else hot,.5)
    gm=[mat('cf%d'%i,c,.35,.3,c,.25) for i,c in enumerate([(1,.55,.08),(1,.12,.01),(.9,.9,.95),(.05,.2,.9)])];bpy.ops.mesh.primitive_plane_add(size=1,location=(0,0,-9));q0=bpy.context.object.data;D=[q0.copy() for _ in gm];[d.materials.append(m) for d,m in zip(D,gm)]
    for i in range(420):
        o=bpy.data.objects.new('q',random.choice(D));C.objects.link(o);x,y,z=random.uniform(-3.5,3.5),random.uniform(-2.2,4),random.uniform(.3,5);v_=random.uniform(.5,1);o.scale=(.022,.036,1);r_=[random.uniform(0,6) for _ in'xyz'];key(o,'location',0,(x,y,z));key(o,'location',75,(x+random.uniform(-.3,.3),y,z-v_*2.5));key(o,'rotation_euler',0,r_);key(o,'rotation_euler',75,[q+random.uniform(-14,14) for q in r_])
s.render.fps=30;s.render.engine='CYCLES';c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.04;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE';c.max_bounces=3;c.diffuse_bounces=1;c.glossy_bounces=2;c.transparent_max_bounces=8;c.transmission_bounces=1;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=3;c.seed=1
s.render.use_persistent_data=True;s.render.use_motion_blur=shot in'BD';s.render.motion_blur_shutter=.4
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.75
s.render.resolution_x=W;s.render.resolution_y=int(W*816/1920)//2*2;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=95
os.makedirs(out,exist_ok=True)
for f in range(f0,f1,step):
    p=f'{out}{shot}{f:03d}.jpg'
    if os.path.exists(p):continue
    t=time.time();s.frame_set(f);s.render.filepath=p;bpy.ops.render.render(write_still=True);print('OK',shot,f,round(time.time()-t,1),flush=True)
