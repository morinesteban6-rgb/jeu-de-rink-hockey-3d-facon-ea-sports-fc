"""Visage v8 : sculpté à la main d'après l'intéressé (aucune photo utilisée comme texture). Cheveux en mèches.
Lancer : python blender/visage.py   → game/assets/visage.glb"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from characters import *
from mathutils.bvhtree import BVHTree
hx=lambda *c:tuple((x/255)**2.2 for x in c)
TONE,HAIR,IRIS=hx(226,180,153),hx(101,75,51),hx(112,92,58)
DET={'head/head-invertedtriangular':.35,'head/head-oval':.2,'head/head-fat-decr':.45,'head/head-scale-horiz-decr':.35,'*cheek/cheek-bones-incr':.3,'*cheek/cheek-volume-decr':.2,'*eyes/eye-trans-out':.25,'*eyes/eye-eyefold-down':.55,'*eyes/eye-height2-decr':.2,'*eyes/eye-scale-incr':.15,'eyebrows/eyebrows-trans-down':.45,
 'chin/chin-triangle':.3,'chin/chin-width-decr':.3,'chin/chin-height-decr':.25,'nose/nose-point-width-incr':.35,'nose/nose-volume-incr':.15,'nose/nose-width1-incr':.15,
 'mouth/mouth-lowerlip-volume-incr':.65,'mouth/mouth-upperlip-volume-incr':.4,'mouth/mouth-angles-up':.35,'mouth/mouth-scale-horiz-incr':.15}
def meches(vp,L,H,n=1450,seed=11):
    """mèches bouclées : racine sur le crâne, montée, puis retombée ; frange sur le front, volume sur les côtés"""
    champ=lambda x:np.array([float(vnoise(np.asarray(x)[None],42,s)[0])-.5 for s in (21,22,23)])*2      # les boucles voisines partent ensemble
    r=np.random.default_rng(seed); F=[f for f,g in zip(H.F,H.G) if g=='body' and vp[f[0]][2]>L['eye'][2]-.16]; tree=BVHTree.FromPolygons([tuple(map(float,v)) for v in vp],F)
    e=L['eye']; T=[]; 
    for f in F:
        for k in ((0,1,2),(0,2,3)): T.append([f[i] for i in k])
    T=np.array(T); a,b,c=vp[T[:,0]],vp[T[:,1]],vp[T[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1); V=[];FF=[];C=[];U=[]; crown=np.array([.012,.125,.135]); k=0; tries=0
    while k<n and tries<n*60:
        tries+=1; i=r.choice(len(T),p=ar/ar.sum()); u,v=r.random(2); 
        if u+v>1: u,v=1-u,1-v
        p=a[i]+(b[i]-a[i])*u+(c[i]-a[i])*v; q=p-e
        if k>n*.72 and not(q[1]<.055 and abs(q[0])<.06): continue                  # dernier quart : frange
        if hairmask(p[None],L)[0]<.6 or q[2]<-.018 or (abs(q[0])>.066 and .05<q[1]<.125 and q[2]<.024): continue
        nn=np.array(tree.find_nearest(Vector(p))[1]); nn*=np.sign(nn@(p-e-[0,.09,.02])) or 1
        d=q-crown; t=d-nn*(d@nn); t/=np.linalg.norm(t)+1e-6; top=float(sstep(.03,.09,q[2])); front=float(sstep(.075,.02,q[1])); nape=float(sstep(-.0,-.06,q[2]))
        ln=(.044+.024*top+.026*front)*(1-.62*nape)*r.uniform(.75,1.25); lift=(1.25*top*(1-.72*math.exp(-(np.linalg.norm(d)/.05)**2))+.20*(1-top))*(1-.85*nape)*(1-.25*front)*r.uniform(.7,1.4)
        t=t+np.array([r.normal(0,.5),-.75*front+r.normal(0,.25),r.normal(0,.35)]); t/=np.linalg.norm(t); dr=nn*lift+t*.65; dr/=np.linalg.norm(dr)
        N=6; st=ln/N; P=[p-nn*.002]; ph=r.uniform(0,6.28); bo=r.uniform(.8,1.25)*(1-.35*nape); am=r.uniform(.3,.8)*(1-.35*front); fr=r.uniform(.75,1.3)*r.choice([-1,1]); side=np.cross(nn,t)
        lo=r.uniform(.013,.034) if front>.4 else r.uniform(-.006,.014) if nape<.5 else -.105                                  # la frange s'arrête au-dessus des sourcils
        for j in range(N):
            g=(j+1)/N; dd=dr+np.array([0,0,-1])*(.16+.80*g*g+.55*front*g)+t*.45*g+champ(P[-1])*(1.5-.8*front)*(1-.7*nape)+(side*math.sin(ph+j*fr)+nn*math.cos(ph+j*fr)*.6)*am; dd/=np.linalg.norm(dd); dr=.55*dr+.45*dd; dr/=np.linalg.norm(dr); x=P[-1]+dr*st
            h,hn,_,ds=tree.find_nearest(Vector(x)); h=np.array(h); hn=np.array(hn); m=.003+(.011*float(sstep(-.005,.045,x[2]-e[2]))+.012*top)*(1-nape)*(1-g*.6); s_=(x-h)@hn
            if s_<m: x=x+hn*(m-s_)
            mx=(.007+.017*float(sstep(-.01,.05,x[2]-e[2]))+.022*top)*bo                                                        # pas d'épi qui dépasse de la masse
            if s_>mx: x=x-hn*(s_-mx)*.55
            if x[2]-e[2]<lo and (x[1]-e[1]<.05 or front<=.4): x[2]=e[2]+lo+(x[2]-e[2]-lo)*.12
            P.append(x)
        P=np.array(P); P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]; w0=r.uniform(.0022,.0044); br=r.uniform(.78,1.18); o=len(V); u0=r.uniform(0,9)
        for j,x in enumerate(P):
            g=j/N; tg=P[min(j+1,N)]-P[max(j-1,0)]; tg/=np.linalg.norm(tg)+1e-9; h=np.array(tree.find_nearest(Vector(x))[0]); out=x-h; out-=tg*(out@tg); out/=np.linalg.norm(out)+1e-9; sd=np.cross(tg,out); w=w0*(1-g**3.5*.85)*(.75+.5*min(1,g*3))+.0004
            for s,al in ((-1,.42),(0,0),(1,.42)): V.append(x+sd*s*w+out*(.0028*(1-abs(s))*(1-g))); C.append((al+.38*g**3,br*(.34+.72*g)*(.72+.56*float(vnoise(P[-1][None],60,31)[0])),1)); U.append((u0+s*w*7,j*st*5))
        for j in range(N):
            for s in (0,1): i0=o+j*3+s; FF.append([i0,i0+1,i0+4,i0+3])
        k+=1
    print('mèches',k); return np.array(V),FF,np.array(C),np.array(U)
def run():
    reset(); H=Human(); W=collapse_weights(H); vm=H.build(muscle=.72,weight=.52); J0=skeleton(H,vm); J={b:(p[0]+[0,0,LIFT],p[1]+[0,0,LIFT]) for b,p in J0.items()}; arm=make_armature(J)
    BI=lambda b:BONES.index(b); wd=lambda *b:sum(W[:,BI(x)] for x in b); isb=np.zeros(len(vm),bool); isb[list(H.group['body'])]=1
    vv=H.build(race=dict(caucasian=1),muscle=.72,weight=.46,age=0,details=DET); hd=wd('head')+wd('neck_01'); d=J0['neck_01'][0]-skeleton(H,vv)['neck_01'][0]
    k=np.clip(hd,0,1)[:,None]; vf=vm*(1-k)+(vv+d)*k; g=np.zeros(len(vf),bool)
    for n in('helper-l-eye','helper-r-eye'): g[list(H.group[n])]=True
    vf[g]=(vv+d)[g]; E=[H.joint(vv+d,f'joint-{s}-eye') for s in 'lr']; L=dict(ex=abs(E[0][0]),exc=E[0]+[0,0,LIFT],mouth=H.joint(vv+d,'joint-mouth')+[0,0,LIFT],iris=IRIS,brow=1.08,levres=1,poil=np.array(hx(58,42,30)),duvet=.16,grain=[(-.041,-.046,.0014,.8),(.043,-.047,.0009,.5)])
    fw=vf[list(H.group['body'])]; fz=fw[(np.abs(fw[:,2]-E[0][2])<.03)&(np.abs(fw[:,0])<.09)&(fw[:,2]>1.5)]; L['eye']=np.array([0,fz[:,1].min()+.02,E[0][2]+LIFT]); vp=vf+[0,0,LIFT]
    p=os.path.join(BLEND,'skin_v8.png'); Image.fromarray(paint_skin(H,curl_fingers(H,vf,J0,dict(l=.35,r=.35))+[0,0,LIFT],L,TONE,HAIR,4,seed=8)).save(p)
    m=mat('skin_v8',(1,1,1),.52); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); nt.links.new(t.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    sel=isb&((wd('head')+wd('neck_01'))>.12); F=[];FU=[]
    for f,ft,gn in zip(H.F,H.FT,H.G):
        if (gn=='body' and all(sel[i] for i in f)) or gn in('helper-l-eye','helper-r-eye'): c=H.vt[ft].mean(0); F.append(f); FU+=[remap_uv(H.vt[i],gn,gn=='body' and c[0]>.638 and c[1]>.142) for i in ft]
    V,F,(w,)=compact(vp,F,[W]); ok=w.sum(1)<.5; w[ok]=0; w[ok,BI('head')]=1; head=make_mesh('head_v8',V,F,uv=FU,W=w,arm=arm,mats=[m])
    # sous-couche : volume plein, pour ne jamais voir le crâne entre les mèches
    hm=hairmask(vp,L,0,.02); q=vp-L['eye']; ear=(np.abs(q[:,0])>.066)&(q[:,1]>.055)&(q[:,1]<.12)&(q[:,2]<.022); hs=isb&(hairmask(vp,L,-.008)>.02)&(wd('head')>.6)&~ear; top=sstep(.02,.09,q[:,2]); HV=[];HF=[];HU=[];HC=[];HW=[];nl=0
    for l in range(5):
        a=l/4; V,F,w,bd,ids=shell_from_body(H,W,vp,hs,.0015+(.009+.022*top)*np.clip(hm,0,1)*a*(1+1.1*(fbm(vp,40,2,8)-.38)),1); qq=V-L['eye']; U=np.stack([qq[:,0]*9,qq[:,1]*7+qq[:,2]*5],1); HU+=[U[i] for f in F for i in f]; HF+=[[i+nl for i in f] for f in F]; HV.append(V); HW.append(w); HC.append(np.stack([np.full(len(V),a*.9),np.full(len(V),.32+.2*a),np.clip(hm[ids],0,1)],1)); nl+=len(V)
    V,F,C,U=meches(vp,L,H); w=np.zeros((len(V),len(BONES))); w[:,BI('head')]=1; HU+=[U[i] for f in F for i in f]; HF+=[[i+nl for i in f] for f in F]; HV.append(V); HW.append(w); HC.append(C)
    hmat=mat('hair_v8',HAIR,.6); ht=hmat.node_tree; n_=ht.nodes.new('ShaderNodeVertexColor'); n_.layer_name='Color'; ht.links.new(n_.outputs['Color'],ht.nodes['Principled BSDF'].inputs['Base Color'])
    hair=make_mesh('hair_v8',np.concatenate(HV),HF,uv=HU,W=np.concatenate(HW),arm=arm,mats=[hmat],colors=np.concatenate(HC)); bake_ao([[head,hair]],rays=40,dist=.10,k=.8)
    lod=[]
    for o,ra in((head,.32),(hair,.3)):
        n=o.copy(); n.data=o.data.copy(); n.name='lod'+o.name; bpy.context.collection.objects.link(n); lod.append(n); bpy.context.view_layer.objects.active=n; bpy.ops.object.select_all(action='DESELECT'); n.select_set(True); md=n.modifiers.new('lod','DECIMATE'); md.ratio=ra; bpy.ops.object.modifier_move_to_index(modifier='lod',index=0); bpy.ops.object.modifier_apply(modifier='lod'); n.data.validate()
    export(os.path.join(OUT,'visage.glb'),[arm,head,hair]+lod,export_image_format='JPEG',export_jpeg_quality=90,export_vertex_color='ACTIVE')
    for o in [head,hair]+lod: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),'tris')
    pj=os.path.join(OUT,'heads.json'); h=json.load(open(pj)); h['v8']=dict(hair=HAIR,tone=TONE,style='meches',beard=4); json.dump(h,open(pj,'w'))
if __name__=='__main__': run()
