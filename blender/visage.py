"""Visage v8 : sculpté à la main d'après l'intéressé (aucune photo utilisée comme texture). Coupe courte.
Lancer : python blender/visage.py   → game/assets/visage.glb"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from characters import *
hx=lambda *c:tuple((x/255)**2.2 for x in c)
TONE,HAIR,IRIS=hx(226,180,153),hx(101,75,51),hx(112,92,58)
DET={'head/head-invertedtriangular':.35,'head/head-oval':.2,'head/head-fat-decr':.45,'head/head-scale-horiz-decr':.35,'*cheek/cheek-bones-incr':.3,'*cheek/cheek-volume-decr':.2,'*eyes/eye-trans-out':.25,'*eyes/eye-eyefold-down':.55,'*eyes/eye-height2-decr':.2,'*eyes/eye-scale-incr':.15,'eyebrows/eyebrows-trans-down':.45,
 'chin/chin-triangle':.3,'chin/chin-width-decr':.3,'chin/chin-height-decr':.25,'nose/nose-point-width-incr':.35,'nose/nose-volume-incr':.15,'nose/nose-width1-incr':.15,
 'mouth/mouth-lowerlip-volume-incr':.65,'mouth/mouth-upperlip-volume-incr':.4,'mouth/mouth-angles-up':.35,'mouth/mouth-scale-horiz-incr':.15}
def run():
    reset(); H=Human(); W=collapse_weights(H); vm=H.build(muscle=.72,weight=.52); J0=skeleton(H,vm); J={b:(p[0]+[0,0,LIFT],p[1]+[0,0,LIFT]) for b,p in J0.items()}; arm=make_armature(J)
    BI=lambda b:BONES.index(b); wd=lambda *b:sum(W[:,BI(x)] for x in b); isb=np.zeros(len(vm),bool); isb[list(H.group['body'])]=1
    vv=H.build(race=dict(caucasian=1),muscle=.72,weight=.46,age=0,details=DET); hd=wd('head')+wd('neck_01'); d=J0['neck_01'][0]-skeleton(H,vv)['neck_01'][0]
    k=np.clip(hd,0,1)[:,None]; vf=vm*(1-k)+(vv+d)*k; g=np.zeros(len(vf),bool)
    for n in('helper-l-eye','helper-r-eye'): g[list(H.group[n])]=True
    vf[g]=(vv+d)[g]; E=[H.joint(vv+d,f'joint-{s}-eye') for s in 'lr']; L=dict(ex=abs(E[0][0]),exc=E[0]+[0,0,LIFT],mouth=H.joint(vv+d,'joint-mouth')+[0,0,LIFT],iris=IRIS,ligne=.017,oreille=.012,brow=1.08,levres=1,poil=np.array(hx(58,42,30)),duvet=.16,grain=[(-.041,-.046,.0014,.8),(.043,-.047,.0009,.5)])
    fw=vf[list(H.group['body'])]; fz=fw[(np.abs(fw[:,2]-E[0][2])<.03)&(np.abs(fw[:,0])<.09)&(fw[:,2]>1.5)]; L['eye']=np.array([0,fz[:,1].min()+.02,E[0][2]+LIFT]); vp=vf+[0,0,LIFT]
    p=os.path.join(BLEND,'skin_v8.png'); Image.fromarray(paint_skin(H,curl_fingers(H,vf,J0,dict(l=.35,r=.35))+[0,0,LIFT],L,TONE,HAIR,4,seed=8)).save(p)
    m=mat('skin_v8',(1,1,1),.52); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(p); nt.links.new(t.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    sel=isb&((wd('head')+wd('neck_01'))>.12); F=[];FU=[]
    for f,ft,gn in zip(H.F,H.FT,H.G):
        if (gn=='body' and all(sel[i] for i in f)) or gn in('helper-l-eye','helper-r-eye'): c=H.vt[ft].mean(0); F.append(f); FU+=[remap_uv(H.vt[i],gn,gn=='body' and c[0]>.638 and c[1]>.142) for i in ft]
    V,F,(w,)=compact(vp,F,[W]); ok=w.sum(1)<.5; w[ok]=0; w[ok,BI('head')]=1; head=make_mesh('head_v8',V,F,uv=FU,W=w,arm=arm,mats=[m])
    # coupe courte classique : un peu de longueur dessus, côtés et nuque ras
    hm=hairmask(vp,L,0,.024); q=vp-L['eye']; ear=(np.abs(q[:,0])>.066)&(q[:,1]>.055)&(q[:,1]<.12)&(q[:,2]<.008); hs=isb&(hairmask(vp,L,-.012)>.02)&(wd('head')>.6)&~ear; top=sstep(.035,.095,q[:,2]); fr=sstep(.08,.0,q[:,1]); HV=[];HF=[];HU=[];HC=[];HW=[];nl=0; N=7
    for l in range(N):
        a=l/(N-1); lump=fbm(vp*[1,.55,1],34,2,8)-.38; comb=fbm(vp*[1,.25,1],130,2,8)-.38; V,F,w,bd,ids=shell_from_body(H,W,vp,hs,.0015+(.0055+.017*top+.010*top*fr)*np.clip(hm,0,1)*(a*(1+1.5*lump*top)+.3*comb*a),1); V=V+np.array([0,-.004*a,0]); qq=V-L['eye']; U=np.stack([qq[:,0]*9,qq[:,1]*5+qq[:,2]*5],1); HU+=[U[i] for f in F for i in f]; HF+=[[i+nl for i in f] for f in F]; HV.append(V); HW.append(w); HC.append(np.stack([np.full(len(V),a),np.full(len(V),.55+.45*a),np.clip(hm[ids],0,1)],1)); nl+=len(V)
    hmat=mat('hair_v8',HAIR,.6); ht=hmat.node_tree; n_=ht.nodes.new('ShaderNodeVertexColor'); n_.layer_name='Color'; ht.links.new(n_.outputs['Color'],ht.nodes['Principled BSDF'].inputs['Base Color'])
    hair=make_mesh('hair_v8',np.concatenate(HV),HF,uv=HU,W=np.concatenate(HW),arm=arm,mats=[hmat],colors=np.concatenate(HC)); bake_ao([[head]])
    lod=[]
    for o,ra in((head,.32),(hair,.3)):
        n=o.copy(); n.data=o.data.copy(); n.name='lod'+o.name; bpy.context.collection.objects.link(n); lod.append(n); bpy.context.view_layer.objects.active=n; bpy.ops.object.select_all(action='DESELECT'); n.select_set(True); md=n.modifiers.new('lod','DECIMATE'); md.ratio=ra; bpy.ops.object.modifier_move_to_index(modifier='lod',index=0); bpy.ops.object.modifier_apply(modifier='lod'); n.data.validate()
    export(os.path.join(OUT,'visage.glb'),[arm,head,hair]+lod,export_image_format='JPEG',export_jpeg_quality=90,export_vertex_color='ACTIVE')
    for o in [head,hair]+lod: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),'tris')
    pj=os.path.join(OUT,'heads.json'); h=json.load(open(pj)); h['v8']=dict(hair=HAIR,tone=TONE,style='court',beard=4); json.dump(h,open(pj,'w'))
if __name__=='__main__': run()
