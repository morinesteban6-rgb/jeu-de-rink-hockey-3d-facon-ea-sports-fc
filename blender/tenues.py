"""Tenues : coupées net (col, manches, ourlets), drapées par simulation sur le corps EN POSITION DE JEU
(blender/pose.json, matrices d'os relevées dans le jeu), puis ramenées en pose de repos.
Les plis fins de la version détaillée sont gravés dans une carte de normales par famille de tenue."""
import bpy,bmesh,json,os,math,numpy as np
from mathutils import Vector
from common import *
HERE=os.path.dirname(os.path.abspath(__file__)); PO=json.load(open(HERE+'/pose.json')); C4=np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1.]]); CI=np.linalg.inv(C4)
MATS={k:np.stack([CI@np.array(PO[k][PO['noms'].index(b)]).reshape(4,4).T@C4 for b in BONES]) for k in('champ','gk','staff')}
TEX=1024; CARTES={}; PORTE={}
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def poser(V,W,pose,inverse=False):
    M=np.einsum('vb,bij->vij',W/W.sum(1,keepdims=True).clip(1e-6),MATS[pose]); M=np.linalg.inv(M) if inverse else M
    return np.einsum('vij,vj->vi',M[:,:3,:3],V)+M[:,:3,3]
def rapporter(r,W,s,pose):
    """ramène en pose de repos l'écart simulé (rotation pure par sommet : pas de division instable aux articulations)"""
    M=np.einsum('vb,bij->vij',W/W.sum(1,keepdims=True).clip(1e-6),MATS[pose]); u,_,vt=np.linalg.svd(M[:,:3,:3]); R=u@vt; return r+np.einsum('vji,vj->vi',R,s-poser(r,W,pose))
def coords(ob): c=np.empty(len(ob.data.vertices)*3,np.float32); ob.data.vertices.foreach_get('co',c); return c.reshape(-1,3).astype(float)
def poids(ob):
    W=np.zeros((len(ob.data.vertices),len(BONES))); m={g.index:BONES.index(g.name) for g in ob.vertex_groups if g.name in BONES}
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group in m: W[v.index,m[g.group]]=g.weight
    return W
def couper(ob,plans):
    """plans : (point, normale vers la partie retirée, filtre sur le centre de face)"""
    bm=bmesh.new(); bm.from_mesh(ob.data)
    for p,n,f in plans:
        fs=[x for x in bm.faces if f(x.calc_center_median())]; g=set(fs); [g.update(x.edges,x.verts) for x in fs]
        r=bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=Vector(p),plane_no=Vector(n),dist=1e-5,clear_outer=False); bm.faces.ensure_lookup_table()
        k=[x for x in bm.faces if f(x.calc_center_median()) and (x.calc_center_median()-Vector(p)).dot(Vector(n))>1e-5]; bmesh.ops.delete(bm,geom=k,context='FACES')
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    # une seule pièce : on retire les miettes
    seen=set(); isl=[]
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); g=[]
        while st:
            a=st.pop(); g.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        isl.append(g)
    m=max(map(len,isl)); bmesh.ops.delete(bm,geom=[v for g in isl if len(g)<.15*m for v in g],context='VERTS'); bm.to_mesh(ob.data); bm.free()
def bords(bm):
    """boucles de bord ordonnées"""
    E={}
    for e in bm.edges:
        if len(e.link_faces)==1: [E.setdefault(v,[]).append(e) for v in e.verts]
    out=[]; left=set(E)
    while left:
        a=next(iter(left)); L=[a]; left.discard(a); 
        while True:
            n=[e.other_vert(L[-1]) for e in E[L[-1]] if e.other_vert(L[-1]) in left]
            if not n: break
            L.append(n[0]); left.discard(n[0])
        if len(L)>8: out.append(L)
    return out
def finitions(ob,col,zone):
    """col côtelé rabattu + ourlets tournés vers l'intérieur"""
    bm=bmesh.new(); bm.from_mesh(ob.data); uv=bm.loops.layers.uv[0]; dl=bm.verts.layers.deform.verify(); bm.normal_update(); avant=[(f,f.normal.copy()) for f in bm.faces]; L=bords(bm); top=max(L,key=lambda l:np.mean([v.co.z for v in l])) if col else None
    for l in L:
        n=len(l); c=sum((v.co for v in l),Vector())/n; P=[v.co.copy() for v in l]
        if l is top:
            up=Vector((0,-.36,.93)); an=[math.atan2(p.x-c.x,-(p.y-c.y)) for p in P]; steps=[(.0,.0022),(col*.55,.0012),(col,-.0028),(col+.0015,-.0055),(col*.6,-.0070),(-.004,-.0065)]; vv=[.0,.10,.55,.95,1.,.9]
            for i in range(n): # bord parfaitement régulier
                l[i].co=.5*l[i].co+.25*(P[i-1]+P[(i+1)%n])
            P=[v.co.copy() for v in l]
        else: steps=[(0,.0006),(-.0008,-.0022),(-.012,-.0030)]; vv=None
        prev=l
        for k,(h,o) in enumerate(steps):
            cur=[]
            for i,v in enumerate(l):
                r=(P[i]-c); q=(r-up*r.dot(up)).normalized() if l is top else v.normal
                d=up if l is top else -(sum((e.other_vert(v).co-v.co for e in v.link_edges if len(e.link_faces)>1),Vector())).normalized()
                w=bm.verts.new(P[i]+q*o+d*(h if l is top else h)); 
                for g,x in v[dl].items(): w[dl][g]=x
                cur.append(w)
            for i in range(n):
                j=(i+1)%n
                if j==0 and not any(e.other_vert(l[-1])==l[0] for e in l[-1].link_edges): continue
                f=bm.faces.new((prev[i],prev[j],cur[j],cur[i])); f.smooth=True
                if l is top:
                    a,b=an[i],an[j]; b=b-2*math.pi if b-a>3 else b+2*math.pi if b-a<-3 else b; x,y,w_,h_=zone; U=lambda t:x+w_*(.06+.88*((t/(2*math.pi)+.5)%1.0001)); 
                    ua,ub=U(a),U(b); ub=ub if abs(ub-ua)<.2*w_ else ua
                    for lo,(q,s) in zip(f.loops,((ua,vv[max(k-1,0)]),(ub,vv[max(k-1,0)]),(ub,vv[k]),(ua,vv[k]))): lo[uv].uv=(q,1-(y+h_*(.08+.84*s)))
                else:
                    for lo,src in zip(f.loops,(l[i],l[j],l[j],l[i])): lo[uv].uv=next(z for z in src.link_loops if z.face is not f)[uv].uv
            prev=cur
    orienter(bm,avant); bm.to_mesh(ob.data); bm.free()
def simuler(ob,co,repos,corps,pin,pas,ampleur,marge=.007,laisse=.05):
    """tissu à contraintes de distance (PBD) : longueurs prises en pose de repos, corps posé en obstacle, gravité"""
    from mathutils.bvhtree import BVHTree
    me=ob.data; E=np.array([e.vertices[:] for e in me.edges]); q=[p.vertices[:] for p in me.polygons if len(p.vertices)==4]; D=np.array([(a,c) for a,b,c,d in q]+[(b,d) for a,b,c,d in q]); n=len(co)
    A=[[] for _ in range(n)]; [(A[a].append(b),A[b].append(a)) for a,b in E]; B=set()
    for i in range(n):                                             # flexion : voisins opposés
        for a in A[i]:
            u=co[a]-co[i]; u=u/np.linalg.norm(u).clip(1e-9); k=min(((co[c]-co[i])@u/np.linalg.norm(co[c]-co[i]).clip(1e-9),c) for c in A[i]); 
            if k[0]<-.7: B.add((min(a,k[1]),max(a,k[1])))
    B=np.array(sorted(B)); C=np.concatenate([E,D,B]); L=np.linalg.norm(repos[C[:,0]]-repos[C[:,1]],axis=1)*(1+ampleur); K=np.concatenate([np.full(len(E),1.),np.full(len(D),.35),np.full(len(B),.10)])
    bvhs=[]
    for j,c in enumerate(corps): c.data.update(); bvhs.append((BVHTree.FromPolygons([tuple(v) for v in coords(c)],[p.vertices[:] for p in c.data.polygons]),marge+.004*j))
    w=1-np.clip(pin,0,1); wa,wb=w[C[:,0]],w[C[:,1]]; s=(wa+wb).clip(1e-6); x=co.copy(); v=np.zeros_like(x); val=np.bincount(C.ravel(),np.repeat(K,2),n).clip(1); dt=1/60
    import heapq; far=np.full(n,9.); src=np.full(n,-1); h=[(0.,i,i) for i in np.nonzero(pin>.5)[0]]; [far.__setitem__(i,0) for _,i,_ in h]; [src.__setitem__(i,i) for _,i,_ in h]; heapq.heapify(h)
    while h:                                                        # aucun point ne s'éloigne plus de son attache que la longueur de tissu
        d,i,o=heapq.heappop(h)
        if d>far[i]: continue
        for a in A[i]:
            e=d+np.linalg.norm(repos[a]-repos[i])
            if e<far[a]-1e-9: far[a]=e; src[a]=o; heapq.heappush(h,(e,int(a),o))
    ok=src>=0
    def heurt(x,x0):
        for i in np.nonzero(w>.02)[0]:
            for bvh,mg in bvhs:
                l,nr,_,d=bvh.find_nearest(Vector(x[i]))
                if l is None: continue
                nr=np.array(nr); h=(x[i]-np.array(l))@nr
                if h<mg and d<.09: x[i]+=nr*min(mg-h,.012); u=x[i]-x0[i]; x[i]-=.45*(u-nr*(u@nr))
        return x
    for k in range(pas):
        v[:,2]-=1.6*dt*w; v*=.93; p=x+v*dt
        for it in range(16):
            d=p[C[:,0]]-p[C[:,1]]; l=np.linalg.norm(d,axis=1).clip(1e-7); g=K*(l-L)/l; g=np.where(l<L,g*.55,g)[:,None]*d; dx=np.zeros_like(p)
            for c in range(3): dx[:,c]=np.bincount(C[:,0],-g[:,c]*wa/s,n)+np.bincount(C[:,1],g[:,c]*wb/s,n)
            p+=dx/val[:,None]*1.7
            if ok.any() and it%4==3: u=p-p[src]; l=np.linalg.norm(u,axis=1).clip(1e-9); m=ok&(l>far*1.01)&(far>0); p[m]=p[src[m]]+u[m]*(far[m]*1.01/l[m])[:,None]
        if k%2==0 or k>pas-4: p=heurt(p,x)
        u=p-co; lu=np.linalg.norm(u,axis=1); p=co+u*np.minimum(1,laisse/lu.clip(1e-9))[:,None]   # reste à portée du corps
        p=co*(1-w[:,None])+p*w[:,None]; v=(p-x)/dt; vn=np.linalg.norm(v,axis=1,keepdims=True); v*=np.minimum(1,.9/vn.clip(1e-6)); x=p
    return x
def tableau(ob):
    me=ob.data; me.calc_loop_triangles(); n=len(me.loop_triangles); T=np.empty(n*3,int); me.loop_triangles.foreach_get('vertices',T); Lp=np.empty(n*3,int); me.loop_triangles.foreach_get('loops',Lp); U=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',U); N=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',N)
    U=U.reshape(-1,2)[Lp].reshape(-1,3,2).astype(float); U[...,1]=1-U[...,1]; return coords(ob),N.reshape(-1,3).astype(float),T.reshape(-1,3),U
def carte(raster,haut,bas):
    """normales détaillées exprimées dans le repère de la version légère, par texel"""
    _,Nh,Th,Uh=haut; Pb,Nb,Tb,Ub=bas; H=raster(Nh,Uh,Th,TEX); L=raster(Nb,Ub,Tb,TEX); e1=Pb[Tb[:,1]]-Pb[Tb[:,0]]; e2=Pb[Tb[:,2]]-Pb[Tb[:,0]]; d1=Ub[:,1]-Ub[:,0]; d2=Ub[:,2]-Ub[:,0]; det=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1]; det=np.where(np.abs(det)<1e-12,1e-12,det)[:,None]
    T=(e1*d2[:,1:2]-e2*d1[:,1:2])/det; B=(e2*d1[:,0:1]-e1*d2[:,0:1])/det; n=len(Tb); I=np.arange(3*n).reshape(-1,3); T_=raster(np.repeat(T/np.linalg.norm(T,axis=1,keepdims=True).clip(1e-9),3,0),Ub,I,TEX); B_=raster(np.repeat(B/np.linalg.norm(B,axis=1,keepdims=True).clip(1e-9),3,0),Ub,I,TEX)
    nz=lambda a:a/np.linalg.norm(a,axis=-1,keepdims=True).clip(1e-6); L=nz(L); H=nz(H); T_=nz(T_-L*(T_*L).sum(-1,keepdims=True)); B_=nz(B_-L*(B_*L).sum(-1,keepdims=True)); z=(H*L).sum(-1).clip(.25,1); return np.stack([(H*T_).sum(-1)/z,(H*B_).sum(-1)/z],-1)
def orienter(bm,avant):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.normal_update()
    if sum(f.normal.dot(n) for f,n in avant)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
def jupe(ob,rangs,pasz,evase):
    """allonge le bas du maillot : il passe par-dessus le short et bouge avec le bassin"""
    bm=bmesh.new(); bm.from_mesh(ob.data); bm.normal_update(); avant=[(f,f.normal.copy()) for f in bm.faces]; dl=bm.verts.layers.deform.verify(); l=min(bords(bm),key=lambda l:np.mean([v.co.z for v in l])); c=sum((v.co for v in l),Vector())/len(l); g={x.name:x.index for x in ob.vertex_groups}; n=len(l); prev=l
    for k in range(1,rangs+1):
        cur=[]
        for v in l:
            r=v.co-c; r.z=0; w=bm.verts.new(v.co+r.normalized()*evase*k+Vector((0,0,-pasz*k))); q=dict(v[dl].items()); cu=sum(x for a,x in q.items() if a in(g.get('thigh_l'),g.get('thigh_r'))); 
            for a,x in q.items(): w[dl][a]=x*(.6 if a in(g.get('thigh_l'),g.get('thigh_r')) else 1)
            if 'pelvis' in g: w[dl][g['pelvis']]=q.get(g['pelvis'],0)+.4*cu
            cur.append(w)
        for i in range(n): j=(i+1)%n; bm.faces.new((prev[i],prev[j],cur[j],cur[i])).smooth=True
        prev=cur
    orienter(bm,avant); bm.to_mesh(ob.data); bm.free()
def lisser(ob,d,_,k,it=6):
    """adoucit l'écart simulé, surtout sur le bas du vêtement"""
    E=np.array([e.vertices[:] for e in ob.data.edges]); n=len(d); v=np.bincount(E.ravel(),minlength=n).clip(1)
    for _ in range(it): m=np.stack([np.bincount(E[:,0],d[E[:,1],c],n)+np.bincount(E[:,1],d[E[:,0],c],n) for c in range(3)],1)/v[:,None]; d=d+(m-d)*(.5*k)[:,None]
    return d
def assouplir(ob,h0,h1,nx,nw):
    """tend le tissu (forme et poids d'os) sous la hauteur h0 : il ne moule plus le corps"""
    x=coords(ob); W=poids(ob); W/=W.sum(1,keepdims=True).clip(1e-6); k=ss(h0,h1,x[:,2]); E=np.array([e.vertices[:] for e in ob.data.edges]); n=len(x); v=np.bincount(E.ravel(),minlength=n).clip(1); cnt={}
    for p in ob.data.polygons:
        q=p.vertices[:]
        for a,b in zip(q,q[1:]+q[:1]): cnt[(min(a,b),max(a,b))]=cnt.get((min(a,b),max(a,b)),0)+1
    B=np.array([e for e,c in cnt.items() if c==1]); bo=np.zeros(n,bool); bo[B]=True; vb=np.bincount(B.ravel(),minlength=n).clip(1)
    def tour(d): 
        f=lambda E,v:np.stack([np.bincount(E[:,0],d[E[:,1],c],n)+np.bincount(E[:,1],d[E[:,0],c],n) for c in range(d.shape[1])],1)/v[:,None]
        m=f(E,v); m[bo]=f(B,vb)[bo]; return m
    z=x[:,2].copy()
    for _ in range(nx): x=x+(tour(x)-x)*(.6*k)[:,None]; x[bo,2]=z[bo]
    for _ in range(nw): W=W+(tour(W)-W)*(.7*k)[:,None]
    ob.data.vertices.foreach_set('co',x.astype(np.float32).ravel()); ob.data.update(); [ob.vertex_groups.remove(g) for g in list(ob.vertex_groups)]; set_weights(ob,W)
def vetement(X,name,H,W,v,J,arm,corps,kind,sel,off,plans,pin,mats,tris,pose,famille,sleeveT=.8,frames=24,ampleur=.03,col=0,zone=(.5,.82,.5,.06),it=2,bas=0,laisse=None,doux=None):
    V,F,w,bd,vi=X.shell_from_body(H,W,v,sel,off,it); ob=make_mesh(name,V,F,uv=np.zeros((sum(map(len,F)),2)),W=w,arm=None,mats=mats); ob.modifiers.clear(); ob.parent=None; couper(ob,plans)
    if doux: assouplir(ob,*doux)
    if bas: jupe(ob,4,bas/4,.001)
    r0=coords(ob); w0=poids(ob); uv=X.garment_uv(r0,[list(p.vertices) for p in ob.data.polygons],w0,J,kind,sleeveT); ob.data.uv_layers[0].data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    fin=ob.copy(); fin.data=ob.data.copy(); fin.name='fin_'+name; bpy.context.collection.objects.link(fin); X.apply_mod(fin,'SUBSURF',levels=1,render_levels=1); w=poids(fin); r=coords(fin); n0=len(r0); co=r
    if frames: s=simuler(fin,poser(r,w,pose),r,corps if isinstance(corps,list) else [corps],pin(r),frames*2,ampleur,laisse=laisse(r) if laisse else .05); fin.data.vertices.foreach_set('co',s.astype(np.float32).ravel()); fin.data.update(); PORTE[name]=bpy.data.objects.new('porte_'+name,fin.data.copy()); p0=poser(r,w,pose); s=p0+lisser(fin,s-p0,3+0*r[:,2],np.where(r[:,2]<1.16,1.,.45)); s=p0+lisser(fin,s-p0,0,ss(1.,.9,r[:,2]),30) if bas else s; co=rapporter(r,w,s,pose); print(name,'drapé, écart médian/99 %',np.percentile(np.linalg.norm(co-r,axis=1),[50,99]).round(3))
    assert np.linalg.norm(r[:n0]-r0,axis=1).max()<.03; ob.data.vertices.foreach_set('co',co[:n0].astype(np.float32).ravel()); ob.data.update(); fin.data.vertices.foreach_set('co',co.astype(np.float32).ravel()); fin.data.update()
    for o in (ob,fin): finitions(o,col,zone); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool))
    X.apply_mod(fin,'SUBSURF',levels=1,render_levels=1); q=carte(X.raster,tableau(fin),tableau(ob)); M=CARTES.setdefault(famille,np.full((TEX,TEX,2),np.nan)); m=~np.isnan(q[...,0]); M[m]=q[m]; bpy.data.objects.remove(fin); bind(ob,arm); print(name,sum(len(p.vertices)-2 for p in ob.data.polygons),'triangles'); return ob
def ecrire(detail,dossier):
    from PIL import Image
    for f,M in CARTES.items():
        M=np.nan_to_num(M); a,b,c=int(.56*TEX),int(.775*TEX),int(.5*TEX); m=M[a:b,:c].clip(-.5,.5)   # manches : plis larges seulement, le dessous de bras se recouvre sur la carte
        for _ in range(3):
            for ax in(0,1): q=TEX//64; k=np.cumsum(np.concatenate([np.repeat(m.take([0],ax),q+1,ax),m,np.repeat(m.take([-1],ax),q,ax)],ax),ax); n=m.shape[ax]; m=(k.take(range(2*q+1,2*q+1+n),ax)-k.take(range(0,n),ax))/(2*q+1)
        M[a:b,:c]=m; s=np.clip(M*1.35,-1.6,1.6)+detail; n=np.concatenate([s,np.ones(s.shape[:2]+(1,))],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); p=f'{dossier}/cloth_{f}.webp'; Image.fromarray(((n*.5+.5)*255).round().astype(np.uint8)).save(p,quality=90,method=6); print(p,os.path.getsize(p)//1024,'Ko')
