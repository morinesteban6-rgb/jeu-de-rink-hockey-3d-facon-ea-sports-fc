"""Noyau du pipeline : anatomie MakeHuman (CC0), squelette, peau, export glTF.
Repère Blender : Z en haut, le personnage regarde -Y, sa gauche est +X."""
import bpy, bmesh, numpy as np, gzip, json, os, math
from mathutils import Matrix, Vector, Quaternion
HERE=os.path.dirname(os.path.abspath(__file__)); MH=os.path.join(HERE,'mh_data')
OUT=os.path.join(HERE,'..','game','assets'); BLEND=os.path.join(HERE,'..','out'); os.makedirs(OUT,exist_ok=True); os.makedirs(BLEND,exist_ok=True)

BONES=['Root','pelvis','spine_01','spine_02','spine_03','neck_01','head',
 'clavicle_l','upperarm_l','lowerarm_l','hand_l','clavicle_r','upperarm_r','lowerarm_r','hand_r',
 'thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r','stick']
PARENT={'Root':None,'pelvis':'Root','spine_01':'pelvis','spine_02':'spine_01','spine_03':'spine_02','neck_01':'spine_03','head':'neck_01','stick':'Root'}
for s in 'lr':
    PARENT.update({f'clavicle_{s}':'spine_03',f'upperarm_{s}':f'clavicle_{s}',f'lowerarm_{s}':f'upperarm_{s}',f'hand_{s}':f'lowerarm_{s}',
                   f'thigh_{s}':'pelvis',f'calf_{s}':f'thigh_{s}',f'foot_{s}':f'calf_{s}'})

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

class Human:
    """Charge le maillage de base une seule fois et fabrique des variantes."""
    def __init__(self):
        V=[];VT=[];F=[];FT=[];G=[];g=None
        for l in gzip.open(MH+'/base.obj.gz','rt'):
            p=l.split()
            if not p: continue
            if p[0]=='v': V.append([float(x) for x in p[1:4]])
            elif p[0]=='vt': VT.append([float(x) for x in p[1:3]])
            elif p[0]=='g': g=p[1]
            elif p[0]=='f':
                a=[q.split('/') for q in p[1:]]; F.append([int(q[0])-1 for q in a]); FT.append([int(q[1])-1 for q in a]); G.append(g)
        self.base=np.array(V); self.vt=np.array(VT); self.F=F; self.FT=FT; self.G=np.array(G)
        self.group={}
        for f,gn in zip(F,G): self.group.setdefault(gn,set()).update(f)
        rig=json.load(open(MH+'/rig.game_engine.json')); self.rig=rig
        W=json.loads(gzip.open(MH+'/weights.game_engine.json.gz','rt').read())['weights']
        self.fullbones=list(rig); self.W=np.zeros((len(V),len(self.fullbones)))
        for b,l in W.items():
            if b in rig:
                for i,w in l: self.W[i,self.fullbones.index(b)]=w
        self.cache={}
    def target(self,name):
        if name not in self.cache:
            idx=[];d=[]
            for l in gzip.open(f'{MH}/targets/{name}.target.gz','rt'):
                if l.startswith('#') or not l.strip(): continue
                p=l.split(); idx.append(int(p[0])); d.append([float(x) for x in p[1:4]])
            self.cache[name]=(np.array(idx,int),np.array(d,float).reshape(-1,3))
        return self.cache[name]
    def build(self,race=dict(caucasian=1),muscle=.7,weight=.5,age=0.0,details={}):
        v=self.base.copy()
        def add(n,w):
            if abs(w)<1e-4: return
            i,d=self.target(n); v[i]+=d*w
        for r,w in race.items():
            add(f'macrodetails/{r}-male-young',w*(1-age)); add(f'macrodetails/{r}-male-old',w*age)
        m=[('average',1-(muscle-.5)*2),('max',(muscle-.5)*2)] if muscle>=.5 else [('min',1-muscle*2),('average',muscle*2)]
        w_=[('average',1-(weight-.5)*2),('max',(weight-.5)*2)] if weight>=.5 else [('min',1-weight*2),('average',weight*2)]
        for mn,mw in m:
            for wn,ww in w_:
                add(f'macrodetails/universal-male-young-{mn}muscle-{wn}weight',mw*ww*(1-age))
                add(f'macrodetails/universal-male-old-{mn}muscle-{wn}weight',mw*ww*age)
        for n,w in details.items():
            if n.startswith('*'):
                add(n[1:].replace('/','/l-',1),w); add(n[1:].replace('/','/r-',1),w)
            else: add(n,w)
        v=np.stack([v[:,0],-v[:,2],v[:,1]],1)*.1
        body=list(self.group['body']); v[:,2]-=v[body,2].min()
        return v
    def joint(self,v,cube): return v[list(self.group[cube])].mean(0)

SCALE=None
def skeleton(H,v):
    """Positions tête/queue des 22 os, depuis les cubes d'articulation."""
    J={}
    for b in H.fullbones:
        r=H.rig[b]
        def pos(e):
            if e['strategy']=='CUBE': return H.joint(v,e['cube_name'])
            if e['strategy']=='VERTEX': return v[e['vertex_index']]
            if e['strategy']=='MEAN': return v[e['vertex_indices']].mean(0)
            d=e['default_position']; return np.array(d)
        J[b]=(pos(r['head']),pos(r['tail']))
    return J

def rotm(axis,a):
    axis=np.asarray(axis,float); axis=axis/np.linalg.norm(axis); K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K

def curl_fingers(H,v,J,amount):
    """Ferme les doigts (LBS numpy), puis fusionne leurs poids dans la main. amount: {l:,r:} 0..1"""
    out=v.copy(); T={b:(np.eye(3),np.zeros(3)) for b in H.fullbones}
    for s in 'lr':
        hand=J[f'hand_{s}'][0]; mid=J[f'middle_01_{s}'][0]; idx=J[f'index_01_{s}'][0]; pk=J[f'pinky_01_{s}'][0]
        fwd=mid-hand; fwd/=np.linalg.norm(fwd); side=idx-pk; side-=fwd*(side@fwd); side/=np.linalg.norm(side)
        n=np.cross(fwd,side); inner=-1 if s=='l' else 1
        if n[0]*inner<0: n=-n                       # normale côté paume (vers le corps)
        ax=np.cross(fwd,n)
        for f in ['index','middle','ring','pinky']:
            R=np.eye(3); t=np.zeros(3)
            for k,ang in enumerate([75,85,55]):
                b=f'{f}_0{k+1}_{s}'; p=R@J[b][0]+t; r=rotm(ax,math.radians(ang*amount[s])); R2=r@R; t=p-R2@J[b][0]; R=R2; T[b]=(R,t)
        R=np.eye(3); t=np.zeros(3)
        for k,ang in enumerate([28,30,35]):
            b=f'thumb_0{k+1}_{s}'; p=R@J[b][0]+t; axis=ax*.45-fwd*.55*(1 if s=='l' else -1)*0+np.cross(J[b][1]-J[b][0],mid-J[b][0])*0
            axis=ax*.6+n*.0+fwd*(.8 if np.dot(np.cross(fwd,n),ax)>0 else -.8)*(-1); r=rotm(axis,math.radians(ang*amount[s])); R2=r@R; t=p-R2@J[b][0]; R=R2; T[b]=(R,t)
    acc=np.zeros_like(v); tot=H.W.sum(1)
    for i,b in enumerate(H.fullbones):
        w=H.W[:,i]; m=w>0
        if m.any(): R,t=T[b]; acc[m]+=w[m,None]*(v[m]@R.T+t)
    m=tot>1e-6; out[m]=acc[m]/tot[m,None]
    return out

def collapse_weights(H):
    W=np.zeros((len(H.base),len(BONES)))
    for i,b in enumerate(H.fullbones):
        t=b
        if b not in BONES:
            t='foot_'+b[-1] if b.startswith('ball') else 'hand_'+b[-1]
        W[:,BONES.index(t)]+=H.W[:,i]
    s=W.sum(1,keepdims=True); s[s==0]=1
    return W/s

def make_armature(J,name='Armature',scale=1.0):
    arm=bpy.data.armatures.new(name); ob=bpy.data.objects.new(name,arm); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob; bpy.ops.object.mode_set(mode='EDIT'); eb={}
    for b in BONES:
        e=arm.edit_bones.new(b); eb[b]=e
        if b=='Root': h,t=(0,0,0),(0,0,.2)
        elif b=='stick': h,t=(0,-.3,.9),(0,-.3,.0)
        else: h,t=J[b]
        e.head=Vector(h); e.tail=Vector(t)
        if (e.tail-e.head).length<.02: e.tail=e.head+Vector((0,0,.05))
        e.align_roll(Vector((0,-1,0)) if not b.startswith('foot') else Vector((0,0,1)))
        if PARENT[b]: e.parent=eb[PARENT[b]]
    bpy.ops.object.mode_set(mode='OBJECT'); return ob

def make_mesh(name,V,F,uv=None,W=None,arm=None,mats=None,fmat=None,smooth=True,colors=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in V],[],[tuple(int(i) for i in f) for f in F]); 
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',np.asarray(uv,dtype=np.float32).ravel())
    if colors is not None:
        c=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); cc=np.ones((len(V),4),np.float32); cc[:,:3]=colors; c.data.foreach_set('color',cc.ravel())
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    if mats:
        for m in mats: me.materials.append(m)
        if fmat is not None: me.polygons.foreach_set('material_index',np.asarray(fmat,dtype=np.int32))
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    me.update()
    if W is not None: set_weights(ob,W); bind(ob,arm)
    return ob

def set_weights(ob,W):
    for j,b in enumerate(BONES):
        idx=np.nonzero(W[:,j]>.004)[0]
        if len(idx)==0: continue
        g=ob.vertex_groups.new(name=b)
        for i in idx: g.add([int(i)],float(W[i,j]),'REPLACE')
def bind(ob,arm):
    ob.parent=arm; m=ob.modifiers.new('Armature','ARMATURE'); m.object=arm

def mat(name,color=(.8,.8,.8),rough=.6,metal=0,**k):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if 'emit' in k: b.inputs['Emission Color'].default_value=(*k['emit'],1); b.inputs['Emission Strength'].default_value=k.get('strength',1)
    if 'alpha' in k: b.inputs['Alpha'].default_value=k['alpha']; m.blend_method='BLEND'
    if k.get('double'): m.use_backface_culling=False
    else: m.use_backface_culling=True
    return m
def tex_mat(name,path,rough=.6,alpha=False,normal=None):
    m=mat(name,(1,1,1),rough); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'],b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); m.blend_method='CLIP'
    return m

def compact(V,F,extra=[]):
    used=np.unique(np.concatenate([np.asarray(f) for f in F])); mp=-np.ones(len(V),int); mp[used]=np.arange(len(used))
    return V[used],[[mp[i] for i in f] for f in F],[e[used] for e in extra]

def vnormals(V,F):
    N=np.zeros_like(V)
    for f in F:
        a,b,c=V[f[0]],V[f[1]],V[f[2]]; n=np.cross(b-a,c-a)
        if len(f)==4: n=n+np.cross(c-a,V[f[3]]-a)
        for i in f: N[i]+=n
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def adjacency(n,F):
    A=[set() for _ in range(n)]
    for f in F:
        for i in range(len(f)): a,b=f[i],f[(i+1)%len(f)]; A[a].add(b); A[b].add(a)
    return [np.array(sorted(a),int) for a in A]
def smooth(V,F,it,lam=.5,fixed=None):
    A=adjacency(len(V),F); V=V.copy()
    for _ in range(it):
        M=np.array([V[a].mean(0) if len(a) else V[i] for i,a in enumerate(A)]); d=lam*(M-V)
        if fixed is not None: d[fixed]=0
        V+=d
    return V
def boundary(F):
    from collections import Counter
    c=Counter()
    for f in F:
        for i in range(len(f)): c[tuple(sorted((f[i],f[(i+1)%len(f)])))]+=1
    return [e for e,k in c.items() if k==1]

def export(path,objs,anims=False,**k):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    kw=dict(filepath=path,export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_animations=anims,export_skins=True,export_def_bones=False,export_tangents=False,export_image_format='AUTO')
    kw.update(k); bpy.ops.export_scene.gltf(**kw); print('EXPORT',path,os.path.getsize(path)//1024,'Ko')

def preview(path,cam,look,size=(700,900),samples=24,lens=60):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=samples; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
    c=bpy.data.objects.get('PvCam')
    if not c:
        c=bpy.data.objects.new('PvCam',bpy.data.cameras.new('PvCam')); sc.collection.objects.link(c)
        for n,l,e,s in [('k',(2,-3,3.5),160,2),('f',(-3,-2,2),70,3),('b',(0,3,3),120,2)]:
            L=bpy.data.lights.new(n,'AREA'); L.energy=e; L.size=s; o=bpy.data.objects.new('Pv'+n,L); o.location=l; sc.collection.objects.link(o)
            o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.38,.42,1)
    c.location=cam; c.rotation_euler=(Vector(look)-Vector(cam)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens
    sc.camera=c; sc.render.resolution_x,sc.render.resolution_y=size; sc.render.filepath=path; sc.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True)
