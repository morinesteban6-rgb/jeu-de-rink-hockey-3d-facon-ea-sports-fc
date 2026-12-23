"""Personnages : joueurs, gardiens, arbitres, entraîneurs, remplaçants.
Lancer : python blender/characters.py   (module bpy)  ou  blender -b -P blender/characters.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from PIL import Image
LIFT=.094                                # hauteur patin (platine + roues) sous la semelle
rng=np.random.default_rng(7)
def sstep(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def vnoise(p,f,seed=0):
    """bruit de valeur 3D lissé"""
    q=p*f+seed*17.3; i=np.floor(q).astype(np.int64); u=q-i; u=u*u*(3-2*u); r=0
    for dx in (0,1):
        for dy in (0,1):
            for dz in (0,1):
                h=(i[...,0]+dx)*374761393+(i[...,1]+dy)*668265263+(i[...,2]+dz)*2147483647+seed*1274126177
                h=(h^(h>>13))*1274126177; h=((h^(h>>16))&0xffffff)/0xffffff
                w=(u[...,0] if dx else 1-u[...,0])*(u[...,1] if dy else 1-u[...,1])*(u[...,2] if dz else 1-u[...,2]); r=r+h*w
    return r
def fbm(p,f,o=4,seed=0): return sum(vnoise(p,f*2**k,seed+k)*.5**(k+1) for k in range(o))

# ------------------------------------------------------------------ PEAU
def remap_uv(uv,group,isface):
    """Atlas peau : visage à gauche (grande résolution), yeux en haut à droite, reste en bas à droite."""
    x,y=uv
    if group.endswith('eye'): return (.55+(x-.7575)*7.2,.76+(y-.930)*7.2)
    if isface: return ((x-.638)*1.45,(y-.142)*1.45)
    return (.53+x*.47,y*.47)
def raster(P,UV,tris,S):
    """position 3D par texel"""
    out=np.full((S,S,3),np.nan,np.float32)
    for t,uvt in zip(tris,UV):
        a=uvt*np.array([S,S]); x0,y0=np.floor(a.min(0)-1.5).astype(int); x1,y1=np.ceil(a.max(0)+1.5).astype(int)
        x0=max(x0,0);y0=max(y0,0);x1=min(x1,S-1);y1=min(y1,S-1)
        if x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-9: continue
        l0=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d; l1=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d; l2=1-l0-l1
        m=(l0>-.08)&(l1>-.08)&(l2>-.08); inside=(l0>=0)&(l1>=0)&(l2>=0)
        sub=out[y0:y1+1,x0:x1+1]; emp=np.isnan(sub[...,0]); m&=emp|inside
        sub[m]=(l0[...,None]*P[t[0]]+l1[...,None]*P[t[1]]+l2[...,None]*P[t[2]])[m]
    return out
def hairmask(p,L,front=0,soft=.007):
    """1 sur le cuir chevelu ; p en repère tête centré entre les yeux"""
    q=p-L['eye']; x,y,z=np.abs(q[...,0]),q[...,1],q[...,2]
    depth=y/.18                                    # 0 devant → 1 derrière
    line=np.interp(depth,[0,.12,.28,.42,.52,.62,.8,1.1],[.072+front,.070+front,.058,.022,.0,-.018,-.052,-.075])
    line=line+np.where(x<.045,.004*np.cos(x*60),0)
    return sstep(-.003 if soft<.01 else -.004,soft,z-line)*sstep(-.0,.02,y+.012)
def paint_skin(H,v,L,tone,hair,beard,S=1024,seed=0):
    P=[];UV=[]; faces=[(f,ft,g) for f,ft,g in zip(H.F,H.FT,H.G) if g=='body' or g in('helper-l-eye','helper-r-eye')]
    tris=[];uvs=[];eyeflag=[]
    for f,ft,g in faces:
        c=H.vt[ft].mean(0); isf=g=='body' and c[0]>.638 and c[1]>.142
        u=np.array([remap_uv(H.vt[i],g,isf) for i in ft])
        for k in ((0,1,2),(0,2,3)):
            tris.append([f[i] for i in k]); uvs.append(u[list(k)]); eyeflag.append(g!='body')
    eyeflag=np.array(eyeflag); T=np.array(tris); 
    bodyP=raster(v,[u for u,e in zip(uvs,eyeflag) if not e],T[~eyeflag],S); eyeP=raster(v,[u for u,e in zip(uvs,eyeflag) if e],T[eyeflag],S)
    col=np.tile(np.array(tone,np.float32),(S,S,1)); ok=~np.isnan(bodyP[...,0]); p=np.where(ok[...,None],bodyP,0); q=p-L['eye']; ax=np.abs(q[...,0]); y=q[...,1]; z=q[...,2]
    n=fbm(p,55,4,seed); n2=fbm(p,420,2,seed+9); n3=fbm(p,14,3,seed+4)
    col*=(1+.13*(n-.47)+.10*(n2-.37)+.10*(n3-.43))[...,None]
    face=(z<.09)&(z>-.13)&(y<.07)
    def tint(m,c,k): col[:]=col*(1-(m*k)[...,None])+np.array(c)*(m*k)[...,None]
    red=np.array(tone)*[1.08,.66,.60]; dark=np.array(tone)*[.62,.50,.46]
    lips=np.array(Image.open(MH+'/mpfb_lips.jpg').convert('L'),np.float32)/255
    yy,xx=np.mgrid[0:S,0:S]; su=np.clip(((xx+.5)/S/1.45+.638)*2048,0,2047).astype(int); sv=np.clip((1-((yy+.5)/S/1.45+.142))*2048,0,2047).astype(int); fa=xx<S*.52
    lm=(lips[sv,su]>.5)&fa&ok&(ax<.012); mz=float(np.median(z[lm])); tint(face*np.exp(-((ax-.043)**2/.00035+(z+.040)**2/.0004)),red,.42)           # pommettes
    tint(face*np.exp(-(ax**2/.00016+(z+.040)**2/.00018)),red,.45)                                                # nez
    earm=(ax>.066)&(y>.05)&(z<.03)&(z>-.06); tint(earm.astype(float),red,.35)
    eyel=np.array(Image.open(MH+'/mpfb_eyelids.jpg').convert('L'),np.float32)/255; inm=np.array(Image.open(MH+'/mpfb_inside-mouth.jpg').convert('L'),np.float32)/255
    tint(lips[sv,su]*fa,np.array(tone)*[.88,.52,.50],.72); tint(eyel[sv,su]*fa,dark,.35); tint(inm[sv,su]*fa,(.12,.02,.02),.9)
    ey=np.hypot(ax-L['ex'],z); tint(face*np.exp(-((ax-L['ex'])**2/.00022+(z+.012)**2/.00005))*(y<.03),dark,.28)  # cernes
    # sourcils
    t=np.clip((ax-.012)/.043,0,1); arc=.0195+.0065*np.sin(t*2.2)-.006*t**3; th=.0052*(1-.65*t)*sstep(-.02,.12,(ax-.012)/.043)*sstep(1.12,.9,(ax-.012)/.043)
    strand=vnoise(np.stack([ax*3+z*1.3,z*.6-ax*.3,y*0],-1),700,3); bm=sstep(1.25,.45,np.abs(z-arc)/np.maximum(th,1e-5))*face*(y<.05); tint(bm*(.55+.6*strand).clip(0,1),np.array(hair)*.75,.93)
    # cils : ourlet de la paupière
    lid=face*(y<.02)*np.exp(-(((ax-L['ex'])/.0155)**2+((z-.0015)/.0062)**2)**3)*sstep(-.004,.003,z); tint(lid,(.05,.03,.03),.45)
    # barbe
    if beard>0:
        jaw=face*sstep(-.034,-.062,z+.5*np.maximum(0,ax-.045)*-1)*sstep(.075,.05,y)*sstep(.0,.012,np.hypot(ax*.62,(z-mz)*1.25)-.010)
        jaw=np.maximum(jaw,face*sstep(.03,.02,ax)*sstep(.0075,.003,np.abs(z-(mz+.0165)))*(y<.02)); side=face*sstep(.058,.066,ax)*sstep(.03,-.02,z)*sstep(.075,.055,y); jaw=np.maximum(jaw,side*.8)
        s=vnoise(p,1500,5)*.5+vnoise(p,800,6)*.5; k=[0,.30,.62,.93][beard]; tint(jaw*(.55+.7*s).clip(0,1),np.array(hair)*(.9 if beard<3 else .7),k)
    hm=hairmask(p,L)*(z>-.09)*ok; s=vnoise(p,900,8); tint(hm*(.75+.4*s).clip(0,1)*(~earm),np.array(hair)*.8,.92)
    # yeux
    eok=~np.isnan(eyeP[...,0]); r=np.where(eok[...,None],eyeP,0); 
    for sx in (1,-1):
        c=np.array([sx*L['exc'][0],L['exc'][1],L['exc'][2]]); m=eok&(np.sign(r[...,0])==sx); d=r-c; rad=np.linalg.norm(d,axis=-1)+1e-9; th=np.arccos(np.clip(-d[...,1]/rad,-1,1)); an=np.arctan2(d[...,2],d[...,0])
        white=np.array([.86,.83,.80])*(1-.25*sstep(.6,1.3,th))[...,None]; white=white*np.array([1,.96,.95]); ir=np.array(L['iris'])*(0.7+.6*vnoise(np.stack([an*3,th*2,0*an],-1),4,2))[...,None]
        k=sstep(.50,.47,th)[...,None]; e=white*(1-k)+ir*k; k=(sstep(.52,.48,th)*sstep(.40,.47,th))[...,None]; e=e*(1-.75*k); k=sstep(.22,.19,th)[...,None]; e=e*(1-k)+.015*k
        col[m]=e[m]
    img=(np.clip(col,0,1)**(1/2.2)*255).astype(np.uint8)
    # débord
    known=ok|eok
    for _ in range(6):
        for ax_,sh in ((0,1),(0,-1),(1,1),(1,-1)):
            r_=np.roll(known,sh,ax_)&~known; img[r_]=np.roll(img,sh,ax_)[r_]; known=known|r_
    return img[::-1]

# ------------------------------------------------------------------ géométrie utilitaire
class Buf:
    """accumulateur de primitives rigides : positions, faces, couleur, matériau, os"""
    def __init__(s): s.V=[];s.F=[];s.C=[];s.W=[];s.M=[]
    def add(s,V,F,color,weights,mat=0):
        o=sum(len(x) for x in s.V); V=np.asarray(V,float); s.V.append(V); s.F+=[[i+o for i in f] for f in F]; s.M+=[mat]*len(F)
        c=np.asarray(color,float); s.C.append(np.tile(c,(len(V),1)) if c.ndim==1 else c)
        if isinstance(weights,str): w=np.zeros((len(V),len(BONES))); w[:,BONES.index(weights)]=1
        else: w=weights
        s.W.append(w)
    def mesh(s,name,arm,mats): return make_mesh(name,np.concatenate(s.V),s.F,W=np.concatenate(s.W),arm=arm,mats=mats,fmat=s.M,colors=np.concatenate(s.C))
def loft(rings,cap=True):
    n=len(rings[0]); V=np.concatenate(rings); F=[]
    for k in range(len(rings)-1):
        for i in range(n): j=(i+1)%n; F.append([k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i])
    if cap:
        c0=len(V); V=np.concatenate([V,[rings[0].mean(0)],[rings[-1].mean(0)]])
        for i in range(n): j=(i+1)%n; F.append([c0,j,i]); F.append([c0+1,(len(rings)-1)*n+i,(len(rings)-1)*n+j])
    return V,F
def cyl(a,b,r0,r1=None,n=12,bev=.18):
    a,b=np.array(a,float),np.array(b,float); r1=r0 if r1 is None else r1; d=b-a; L=np.linalg.norm(d); d/=L; u=np.cross(d,[0,0,1] if abs(d[2])<.9 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u)
    an=np.arange(n)*2*math.pi/n; c=np.cos(an)[:,None]*u+np.sin(an)[:,None]*w; be=min(bev*r0,L*.3)
    return loft([a+c*(r0-be),a+d*be+c*r0,b-d*be+c*r1,b+c*(r1-be)])
def rbox(c,size,R=np.eye(3),bev=.25,n=3):
    """boîte arrondie (superellipsoïde)"""
    U=np.linspace(-math.pi/2,math.pi/2,2*n+3); T=np.arange(4*(n+1))*2*math.pi/(4*(n+1))+math.pi/(4*(n+1)); e=bev
    f=lambda x:np.sign(x)*np.abs(x)**e; rings=[]
    for u in U[1:-1]: rings.append(np.stack([f(np.cos(u))*f(np.cos(T)),f(np.cos(u))*f(np.sin(T)),np.full_like(T,f(np.sin(u)))],1))
    V,F=loft(rings); return (V*np.array(size)/2)@np.asarray(R).T+np.array(c),F
def mirror(V): return V*np.array([-1,1,1])
def flip(F): return [f[::-1] for f in F]

def split(buf,V,F,W,cls,styles):
    """une même surface en plusieurs matières à bords nets ; cls : numéro de style par face"""
    for q,(c,m) in enumerate(styles):
        fs=[f for f,k in zip(F,cls) if k==q]
        if not fs: continue
        u=sorted({i for f in fs for i in f}); r={i:n for n,i in enumerate(u)}; buf.add(V[u],[[r[i] for i in f] for f in fs],c,W[u],m)
def skate(buf,J,colors,gk=False):
    """patin « quad » : botte lacée, platine alu, 2 trucks, 4 roues, frein avant"""
    boot,accent,wheel=colors
    for s,sx in (('l',1),('r',-1)):
        ank=J[f'foot_{s}'][0].copy(); toe=J[f'foot_{s}'][1]; d=toe-ank; d[2]=0; d/=np.linalg.norm(d); X=np.array([-d[1],d[0],0])*1.; z0=LIFT; cx=ank+0; cx[2]=0
        def pt(f,l,z): return cx+d*f+X*l+np.array([0,0,z])
        n=36; an=np.arange(n)*2*math.pi/n; rings=[]; pro=[(0,.186,-.070,.040),(.004,.194,-.077,.047),(.03,.194,-.079,.050),(.052,.176,-.078,.048),(.07,.135,-.075,.044),(.09,.095,-.071,.041),(.115,.070,-.068,.040),(.15,.060,-.068,.042),(.172,.062,-.074,.046),(.178,.054,-.067,.040),(.16,.048,-.06,.036)]; Q=[]
        for a_,b_ in zip(pro[:-1],pro[1:]): Q+=[tuple(np.array(a_)*(1-t)+np.array(b_)*t) for t in (0,.5)]
        for z,ft,bk,wd in Q+[pro[-1]]:
            c=(ft+bk)/2; h=(ft-bk)/2; co=np.cos(an); si=np.sin(an); w=wd*(1+.10*np.clip(co,0,1)*(z<.06)); e=.86
            rings.append(np.array([pt(c+h*np.sign(a)*abs(a)**e,ww*np.sign(b)*abs(b)**e,z0+z) for a,b,ww in zip(co,si,w)]))
        V,F=loft(rings); W=np.zeros((len(V),len(BONES))); k=sstep(z0+.12,z0+.19,V[:,2]); W[:,BONES.index(f'foot_{s}')]=1-k*.6; W[:,BONES.index(f'calf_{s}')]=k*.6
        cls=[]
        for q,f_ in enumerate(F):                                                      # coutures le long du maillage : bords nets
            p=V[f_].mean(0)-cx; h=p[2]-z0; co=math.cos((q%n+.5)*2*math.pi/n)
            if q>=n*(len(rings)-1) or h>.160 or (h>.095 and co>.86): cls.append(1)     # col et languette
            elif co>.90 and h<.075 or co<-.90 and h<.10: cls.append(1)                 # bout et talon renforcés
            elif .010<h<.095 and (.28<co<.44 or -.10<co<.08): cls.append(2)            # bandes latérales
            else: cls.append(0)
        split(buf,V,F,W,cls,[((1,1,1),2) if not gk else (boot,0),((.05,.05,.055),0),(accent,0)])
        ft=f'foot_{s}'
        for i in range(6):                                              # lacets
            f=.135-.0165*i; z=.066+.0145*i if i<3 else .108+.021*(i-3); f=[.128,.108,.090,.077,.069,.063][i]; z=[.080,.093,.106,.122,.142,.163][i]; V,F=rbox(pt(f,0,z0+z),(.010,.050,.005),np.stack([d,X,[0,0,1]],1),.4,1); buf.add(V,F,(.85,.85,.85),ft)
        V,F=rbox(pt(.055,0,z0-.007),(.27,.085,.014),np.stack([d,X,[0,0,1]],1),.3); buf.add(V,F,(.04,.04,.045),ft)        # semelle
        V,F=rbox(pt(.055,0,z0-.024),(.235,.034,.018),np.stack([d,X,[0,0,1]],1),.3); buf.add(V,F,(.62,.64,.67),ft,1)       # platine
        for f in (.135,-.03):
            V,F=cyl(pt(f,-.052,.029),pt(f,.052,.029),.006,n=8); buf.add(V,F,(.7,.7,.72),ft,1)
            V,F=rbox(pt(f,0,.046),(.042,.030,.034),np.stack([d,X,[0,0,1]],1),.4); buf.add(V,F,(.5,.52,.55),ft,1)
            for l in (-.038,.038):
                V,F=cyl(pt(f,l-.0155,.029),pt(f,l+.0155,.029),.029,n=16,bev=.22); buf.add(V,F,wheel,ft)
                V,F=cyl(pt(f,l-.0165,.029),pt(f,l+.0165,.029),.012,n=8); buf.add(V,F,(.75,.75,.78),ft,1)
        V,F=cyl(pt(.178,0,.060),pt(.205,0,.022),.013,.023,n=12); buf.add(V,F,(.10,.10,.11) if not gk else accent,ft)      # frein

def shell_from_body(H,W,v,sel,off,it=2,name='x'):
    F=[f for f,g in zip(H.F,H.G) if g=='body' and all(sel[i] for i in f)]; V,F,(w,o,vi)=compact(v,F,[W,off,np.arange(len(v))])
    o=smooth(np.repeat(o[:,None],3,1),F,8)[:,0] if it<3 else o
    N=vnormals(V,F); N=smooth(N,F,6); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; V=V+N*o[:,None]; bd=np.unique(np.array(boundary(F)))
    V=smooth(V,F,it); E=boundary(F); nb={}
    for a,b in E: nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
    ks=[k for k in nb if len(nb[k])==2]; A=np.array([nb[k] for k in ks]) if ks else np.zeros((0,2),int)
    for _ in range(25 if ks else 0): 
        for lam in (.5,-.53): V[ks]=V[ks]+lam*(.5*(V[A[:,0]]+V[A[:,1]])-V[ks])
    return V,F,w,bd,vi
def arm_t(J,V,s):
    a,b=J[f'upperarm_{s}'][0],J[f'lowerarm_{s}'][0]; d=b-a; L=d@d; return ((V-a)@d)/L

# ------------------------------------------------------------------ TENUES
RG=dict(front=(0,0,.5,.56),back=(.5,0,.5,.56),sl=(0,.56,.25,.21),sr=(.25,.56,.25,.21),shf=(.5,.56,.25,.24),shb=(.75,.56,.25,.24),sock=(0,.78,.5,.22),pantf=(.5,.56,.25,.44),pantb=(.75,.56,.25,.44))
def reg(r,a,b):
    x,y,w,h=RG[r]; m=.012; return (x+w*np.clip(a,m,1-m),1-(y+h*np.clip(b,m,1-m)))
def garment_uv(V,F,W,J,kind,sleeveT):
    N=vnormals(V,F); uv=[]; ua={s:arm_t(J,V,s) for s in 'lr'}; bl,br=BONES.index('upperarm_l'),BONES.index('upperarm_r'); lo={'l':BONES.index('lowerarm_l'),'r':BONES.index('lowerarm_r')}
    z=V[:,2]; zmax,zmin=z.max(),z.min(); cz={s:J[f'calf_{s}'] for s in 'lr'}
    for f in F:
        c=V[f].mean(0); n=N[f].mean(0); w=W[f].mean(0); s='l' if c[0]>0 else 'r'
        if kind=='shirt':
            t=ua[s][f]
            if w[BONES.index(f'upperarm_{s}')]+w[lo[s]]>.62 and t.mean()>.30:
                a,b=J[f'upperarm_{s}'][0],J[f'lowerarm_{s}'][0]; d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,[0,1,0]); u/=np.linalg.norm(u); q=np.cross(d,u); an=[]
                for i in f: r=V[i]-a; an.append(math.atan2(r@u,r@q))
                an=np.array(an); an=np.where(an-an.mean()>2,an-2*math.pi,np.where(an-an.mean()<-2,an+2*math.pi,an)); 
                if an.max()-an.min()>3: an=np.where(an<0,an+2*math.pi,an)
                for i,x in zip(f,an): uv.append(reg('sl' if s=='l' else 'sr',(x/(2*math.pi)+.5)%1.0001,(ua[s][i]-.25)/(sleeveT-.25)))
                continue
            r='front' if n[1]<0 else 'back'
            for i in f: x=V[i,0]*(1 if r=='front' else -1); uv.append(reg(r,.5+x/.62,(zmax-z[i])/(zmax-zmin)))
        elif kind in('shorts','pants'):
            r=('shf' if n[1]<0 else 'shb') if kind=='shorts' else ('pantf' if n[1]<0 else 'pantb')
            for i in f: x=V[i,0]*(1 if n[1]<0 else -1); uv.append(reg(r,.5+x/.56,(zmax-z[i])/(zmax-zmin)))
        else:
            a=J[f'calf_{s}'][0]; b=J[f'foot_{s}'][0]; an=[]
            for i in f: t=np.clip((a[2]-z[i])/(a[2]-b[2]),0,1); ctr=a+(b-a)*t; r=V[i]-ctr; an.append(math.atan2(r[0],-r[1]))
            an=np.array(an)
            if an.max()-an.min()>3: an=np.where(an<0,an+2*math.pi,an)
            for i,x in zip(f,an): uv.append(reg('sock',(x/(2*math.pi)+.5)*(.5)+(0 if s=='l' else .5),(zmax-z[i])/(zmax-zmin)))
    return uv
def cloth_sim(ob,body,pin,frames=22,mass=.18,bend=.25):
    sc=bpy.context.scene; vg=ob.vertex_groups.new(name='pin'); [vg.add([int(i)],float(w),'REPLACE') for i,w in pin]
    if 'Collision' not in body.modifiers: 
        body.modifiers.new('Collision','COLLISION'); body.collision.thickness_outer=.006; body.collision.cloth_friction=8
    m=ob.modifiers.new('Cloth','CLOTH'); s=m.settings; s.quality=6; s.mass=mass; s.vertex_group_mass='pin'; s.tension_stiffness=12; s.compression_stiffness=12; s.shear_stiffness=4; s.bending_stiffness=bend; s.air_damping=2
    m.collision_settings.use_collision=True; m.collision_settings.distance_min=.004; m.collision_settings.use_self_collision=False; m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    sc.frame_start=1; sc.frame_end=frames
    for f in range(1,frames+1): sc.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); e=ob.evaluated_get(dg); me=e.to_mesh(); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); e.to_mesh_clear()
    ob.modifiers.remove(m); co=co.reshape(-1,3); ob.vertex_groups.remove(vg); return co
def apply_mod(ob,typ,**k):
    bpy.context.view_layer.objects.active=ob; [o.select_set(False) for o in bpy.context.selected_objects]; ob.select_set(True)
    m=ob.modifiers.new('m',typ); [setattr(m,a,b) for a,b in k.items()]
    while ob.modifiers[0].name!=m.name: bpy.ops.object.modifier_move_up(modifier=m.name)
    bpy.ops.object.modifier_apply(modifier=m.name)

def garment(name,H,W,v,J,arm,body,kind,sel,off,pinf,mats,tris,sleeveT=.8,frames=22,sim=True,bend=.25,it=2):
    V,F,w,bd,vi=shell_from_body(H,W,v,sel,off,it); uv=garment_uv(V,F,w,J,kind,sleeveT); ob=make_mesh(name,V,F,uv=uv,W=w,arm=None,mats=mats)
    ob.modifiers.clear(); ob.parent=None; apply_mod(ob,'SUBSURF',levels=1,render_levels=1)
    if sim:
        co=np.empty(len(ob.data.vertices)*3,np.float32); ob.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
        new=cloth_sim(ob,body,[(i,p) for i,p in enumerate(pinf(co)) if p>.01],frames,bend=bend); print(name,'sim dépl. max',np.abs(new-co).max().round(3)); ob.data.vertices.foreach_set('co',new.ravel())
    n=sum(len(p.vertices)-2 for p in ob.data.polygons)
    if n>tris: apply_mod(ob,'DECIMATE',ratio=tris/n)
    bind(ob,arm); print(name,len(ob.data.vertices),'v'); return ob

def goalie_mask(G,hc,J,arm):
    """coque paramétrée en polaire autour de l'axe du visage : l'anneau 0 suit le bord de l'ouverture"""
    c0=hc+np.array([0,-.014,-.052]); A0,B0=.080,.080; n=96; PH=np.arange(n)*2*math.pi/n
    def inside(p):
        q=p-c0; x,y,z=q[...,0],q[...,1],q[...,2]
        ax=.120-.026*sstep(-.03,-.155,z); ay=np.where(y<0,.146-.010*sstep(.02,.15,z),.150); az=np.where(z>0,.200,.156)
        return (np.abs(x)/ax)**2.35+(np.abs(y)/ay)**2.2+(np.abs(z)/az)**2.6
    def rad(d):
        lo=np.full(d.shape[:-1],.02); hi=np.full(d.shape[:-1],.32)
        for _ in range(34): m=(lo+hi)/2; k=inside(c0+d*m[...,None])<1; lo=np.where(k,m,lo); hi=np.where(k,hi,m)
        return (lo+hi)/2
    def dr(al,ph): return np.stack([np.sin(al)*np.cos(ph),-np.cos(al),np.sin(al)*np.sin(ph)],-1)
    def surf(al,ph,o=0):
        al,ph=np.broadcast_arrays(al,ph); d=dr(al,ph); return c0+d*(rad(d)+o)[...,None]
    se=(np.abs(np.cos(PH)/A0)**3.2+np.abs(np.sin(PH)/B0)**3.2)**(-1/3.2)                      # ouverture : rectangle très arrondi
    lo=np.full(n,.05); hi=np.full(n,1.4)
    for _ in range(34):
        m=(lo+hi)/2; d=dr(m,PH); k=rad(d)*np.sin(m)<se; lo=np.where(k,m,lo); hi=np.where(k,hi,m)
    a0=(lo+hi)/2; a1=np.interp(np.sin(PH),[-1,-.75,-.35,0,.5,1],[1.30,1.42,1.72,1.86,2.05,2.30]); R_=22; rings=[]; uvr=[]
    for q in range(R_):
        t=q/(R_-1); al=a0+(a1-a0)*t; d=dr(al,PH); r=rad(d); x=d[:,0]*r; up=np.clip(np.sin(PH),0,1)
        o=.0045*np.exp(-(t/.07)**2)                                                              # lèvre du cadre
        o=o+.0040*np.exp(-(x/.022)**2)*up*sstep(.10,.28,t)                                          # arête centrale
        o=o-.0040*np.exp(-((np.abs(x)-.040)/.011)**2)*up*sstep(.18,.34,t)*sstep(1,.8,t)              # gorges latérales
        side=np.abs(np.cos(PH))**2; o=o-.0050*side*np.exp(-((t-.42)/.13)**2)+.0030*side*np.exp(-((t-.72)/.12)**2)   # joues creusées, oreilles
        o=o+.0035*np.exp(-((t-1)/.05)**2); rings.append(c0+d*(r+o)[:,None]); uvr.append(np.stack([.5+.5*(.30+.69*t)*np.cos(PH),.5+.5*(.30+.69*t)*np.sin(PH)],1))
    V=np.concatenate(rings); U=np.concatenate(uvr); F=[[q*n+i,q*n+(i+1)%n,(q+1)*n+(i+1)%n,(q+1)*n+i] for q in range(R_-1) for i in range(n)]
    nn=vnormals(V,F); 
    if ((V-c0)*nn).sum(1).mean()<0: F=flip(F)
    W=np.zeros((len(V),len(BONES))); W[:,BONES.index('head')]=1
    ob=make_mesh('gk_mask',V,F,uv=[U[i] for f in F for i in f],W=W,arm=arm,mats=[mat('mask',(1,1,1),.2)])
    # épaisseur de la coque et mousse intérieure
    inn=[c0+(r-c0)*.955 for r in rings]; L=[rings[0],c0+(rings[0]-c0)*.975]+inn[::3]+[inn[-1],rings[-1]]; VV=np.concatenate(L); FF=[[q*n+i,q*n+(i+1)%n,(q+1)*n+(i+1)%n,(q+1)*n+i] for q in range(len(L)-1) for i in range(n)]
    if (vnormals(VV,FF)[2*n:3*n]*(VV[2*n:3*n]-c0)).sum()>0: FF=flip(FF)
    G.add(VV,FF,(.045,.045,.05),'head')
    # bonnet de mousse sous la coque
    T=np.arange(48)*2*math.pi/48; fr_=np.clip(-np.sin(T),0,1); bk_=np.clip(np.sin(T),0,1); b0=-.060-.035*bk_+.128*sstep(.45,.78,fr_); r=[]; U0=np.arcsin(np.clip(b0/.146,-1,1))
    for t in np.linspace(0,1,12): u=U0+(math.pi/2-.02-U0)*t; r.append(np.stack([np.cos(u)*np.cos(T)*.109,np.cos(u)*np.sin(T)*.131-.014,np.sin(u)*.137],1)+hc)
    V,F=loft(r); G.add(V,F,(.03,.03,.034),'head')
    # plaque arrière
    ph=np.arange(40)*2*math.pi/40; back=np.array([0,1.,.10]); back/=np.linalg.norm(back); ux=np.array([1.,0,0]); uz=np.cross(ux,back)
    def bd(a,p): return back*np.cos(a)+(ux*np.cos(p)+uz*np.sin(p))*np.sin(a)
    rg=[]
    for t in np.linspace(1,0.02,9):
        d=np.array([bd(.60*t*(1-.10*abs(math.sin(q))),q) for q in ph]); rg.append(c0+d*(rad(d)+.001+.004*(1-t**6))[:,None])
    V=np.concatenate(rg); F=[[q*40+i,q*40+(i+1)%40,(q+1)*40+(i+1)%40,(q+1)*40+i] for q in range(8) for i in range(40)]
    V=np.concatenate([V,[rg[-1].mean(0)]]); F+=[[8*40+i,8*40+(i+1)%40,len(V)-1] for i in range(40)]
    if (vnormals(V,F)*(V-c0)).sum()<0: F=flip(F)
    G.add(V,F,(.05,.05,.055),'head')
    def sweep(path,r,c,m=0,k=8,flat=1.0,up=None):
        path=np.asarray(path); tg=np.gradient(path,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); L=[]
        for p,t in zip(path,tg):
            o=p-c0; o=o-t*(o@t); o/=np.linalg.norm(o); b=np.cross(t,o); a=np.arange(k)*2*math.pi/k; L.append(p+np.outer(np.cos(a)*r,o)+np.outer(np.sin(a)*r*flat,b))
        V=np.concatenate(L); F=[[q*k+i,q*k+(i+1)%k,(q+1)*k+(i+1)%k,(q+1)*k+i] for q in range(len(L)-1) for i in range(k)]
        ctr=np.repeat(path,k,0)
        if ((V-ctr)*vnormals(V,F)).sum()<0: F=flip(F)
        G.add(V,F,c,'head',m)
    # sangles entre coque et plaque
    def strap(d0,d1):
        P=[]
        for t in np.linspace(0,1,9): d=d0*(1-t)+d1*t; d/=np.linalg.norm(d); P.append(c0+d*(rad(d)+.004))
        sweep(P,.0022,(.10,.10,.11),0,8,5.0); d=d0*.5+d1*.5; d/=np.linalg.norm(d); B=c0+d*(rad(d)+.007); X=np.cross(d,[0,0,1.]); X/=np.linalg.norm(X); Vb,Fb=rbox(B,(.026,.022,.005),np.stack([X,np.cross(d,X),d],1),.3,1); G.add(Vb,Fb,(.6,.62,.65),'head',1)
    strap(dr(2.22,math.pi/2),bd(.50,math.pi/2 if uz[2]>0 else -math.pi/2))
    for sx in (0,math.pi):
        for h0,h1 in ((.30,.35),(-.18,-.30)):
            a_=np.interp(math.sin(h0),[-1,-.75,-.35,0,.5,1],[1.30,1.42,1.72,1.86,2.05,2.30])-.06; s_=1 if sx==0 else -1; d0=dr(a_,h0 if s_>0 else math.pi-h0); z=1 if uz[2]>0 else -1; strap(d0,bd(.52,z*h1 if s_>0 else math.pi-z*h1))
    # grille « œil de chat » bombée
    def front(x,z,o):
        x=np.atleast_1d(np.asarray(x,float)); z=np.broadcast_to(np.asarray(z,float),x.shape); lo=np.zeros(len(x)); hi=np.full(len(x),.2)
        for _ in range(30): m=(lo+hi)/2; k=inside(c0+np.stack([x,-m,z],1))<1; lo=np.where(k,m,lo); hi=np.where(k,hi,m)
        return c0+np.stack([x,-(lo+hi)/2-o,z],1)
    bul=lambda x,z:.008+.022*np.clip(1-(np.abs(x)/.09)**2.4-(np.abs(z)/.09)**2.4,0,1)
    lim=lambda u,a,b:a*np.clip(1-np.abs(u/b)**3.2,0,1)**(1/3.2); A1,B1=A0*1.13,B0*1.12
    CH=(.78,.80,.83); an=np.linspace(0,2*math.pi,73); q=(np.abs(np.cos(an)/A1)**3.2+np.abs(np.sin(an)/B1)**3.2)**(-1/3.2); lx,lz=q*np.cos(an),q*np.sin(an); sweep(front(lx,lz,.0075),.0032,CH,1)
    for z in (.047,-.016,-.040,-.062): m=lim(z,A1,B1); x=np.linspace(-m,m,21); sweep(front(x,z,bul(x,z)),.0026,CH,1)
    for x in (0,-.027,.027,-.054,.054): m=lim(x,B1,A1); z=np.linspace(-m,m if abs(x)>.04 else m,21); sweep(front(np.full(21,x),z,bul(x,z)+.0035),.0024,CH,1)
    for ang in (.62,math.pi-.62,-.62,math.pi+.62,math.pi/2):                                         # pattes et vis
        q=(abs(math.cos(ang)/A1)**3.2+abs(math.sin(ang)/B1)**3.2)**(-1/3.2)*1.02; p=front([q*math.cos(ang)],q*math.sin(ang),.0085)[0]; d=p-c0; d/=np.linalg.norm(d); X=np.cross(d,[0,0,1.]); X/=np.linalg.norm(X); Rm=np.stack([X,np.cross(d,X),d],1)
        Vb,Fb=rbox(p,(.024,.015,.010),Rm,.4,2); G.add(Vb,Fb,(.10,.10,.11),'head'); Vb,Fb=cyl(p+d*.003,p+d*.0075,.0040,n=10); G.add(Vb,Fb,(.85,.86,.88),'head',1)
    # mentonnière et protège-gorge
    Vb,Fb=rbox(front([0],-.098,-.030)[0],(.062,.030,.034),np.eye(3),.7,3); G.add(Vb,Fb,(.05,.05,.055),'head')
    nk=J['neck_01'][0]; m=48; T=np.arange(m)*2*math.pi/m; L=[]
    for rx,ry,dz,fw in [(.066,.070,.075,0),(.074,.079,.070,0),(.078,.083,.035,-.003),(.080,.084,.005,-.004),(.074,.078,-.012,-.002)]: L.append(nk+np.stack([np.cos(T)*rx,np.sin(T)*ry+fw-.004,dz-.030*np.clip(-np.sin(T),0,1)**2*(dz<.05)+0*T],1))
    V,F=loft(L[::-1],False)
    if (vnormals(V,F)*(V-V.mean(0))*[1,1,0]).sum()<0: F=flip(F)
    wv=np.zeros((len(V),len(BONES))); t=sstep(nk[2]-.03,nk[2]+.07,V[:,2]); wv[:,BONES.index('neck_01')]=t; wv[:,BONES.index('spine_03')]=1-t; G.add(V,F,(.045,.045,.05),wv)
    return ob

def bake_ao(groups,rays=56,dist=.30,k=.92):
    """occlusion ambiante par sommet, en pose de repos ; multiplie la couleur de sommet"""
    from mathutils.bvhtree import BVHTree
    r=np.random.default_rng(3); u=r.random((rays,2)); ph=u[:,0]*2*math.pi; ct=np.sqrt(1-u[:,1]*.96); st=np.sqrt(1-ct**2); D=np.stack([st*np.cos(ph),st*np.sin(ph),ct],1); done=set()
    for grp in groups:
        VV=[];FF=[];o=0
        for ob in grp:
            co=np.empty(len(ob.data.vertices)*3,np.float32); ob.data.vertices.foreach_get('co',co); VV.append(co.reshape(-1,3)); FF+=[[i+o for i in p.vertices] for p in ob.data.polygons]; o+=len(ob.data.vertices)
        tree=BVHTree.FromPolygons([tuple(map(float,v)) for v in np.concatenate(VV)],FF)
        for ob,co in zip(grp,VV):
            if ob.name in done or ob.name.startswith('hair'): continue
            done.add(ob.name); me=ob.data; N=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',N); N=N.reshape(-1,3); a=np.where(np.abs(N[:,2:3])<.9,[[0,0,1.]],[[1.,0,0]]); X=np.cross(a,N); X/=np.linalg.norm(X,axis=1,keepdims=True)+1e-9; Y=np.cross(N,X); occ=np.zeros(len(co))
            for i in range(len(co)):
                p=Vector(co[i]+N[i]*.004); dd=D@np.stack([X[i],Y[i],N[i]]); s_=0
                for d in dd:
                    h=tree.ray_cast(p,Vector(d),dist)[3]
                    if h is not None: s_+=1-(h/dist)**1.0
                occ[i]=s_/rays
            ao=np.clip(1-k*occ*1.25,.12,1); A_=[[] for _ in co]
            for e in me.edges: x,y=e.vertices; A_[x].append(y); A_[y].append(x)
            ao=np.array([.5*ao[i]+.5*(ao[q].mean() if q else ao[i]) for i,q in enumerate(A_)])
            c=me.color_attributes.get('Color')
            if c is None: c=me.color_attributes.new('Color','FLOAT_COLOR','POINT'); cc=np.ones((len(co),4),np.float32)
            else: cc=np.empty(len(co)*4,np.float32); c.data.foreach_get('color',cc); cc=cc.reshape(-1,4)
            cc[:,:3]*=ao[:,None]; c.data.foreach_set('color',cc.ravel()); me.color_attributes.active_color=c; print('AO',ob.name,len(co),ao.mean().round(3))

def main():
    reset(); H=Human(); W=collapse_weights(H)
    vm=H.build(muscle=.72,weight=.52); J0=skeleton(H,vm)
    J={b:(p[0]+[0,0,LIFT],p[1]+[0,0,LIFT]) for b,p in J0.items()}
    arm=make_armature(J); json.dump({b:[list(J[b][0]),list(J[b][1])] for b in BONES if b in J},open(os.path.join(HERE,'skeleton.json'),'w'))
    BI=lambda b:BONES.index(b); wd=lambda *b:sum(W[:,BI(x)] for x in b)
    # mains : gants fermés sur la crosse
    def pose_hands(v,a=1): return curl_fingers(H,v,J0,dict(l=a,r=a))
    v0=pose_hands(vm)+[0,0,LIFT]; x,y,z=v0[:,0],v0[:,1],v0[:,2]; isb=np.zeros(len(v0),bool); isb[list(H.group['body'])]=1
    at={s:arm_t(J,v0,s) for s in 'lr'}; armw=wd('upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r'); tt=np.where(x>0,at['l'],at['r']); legw=wd('thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r')
    torso=(z>.86+LIFT)&(wd('head')<.4)&(wd('neck_01')<.62)&(armw<.5)
    def sleeve(t): return (armw>=.5)&(tt<t)
    fF=[f for f,g in zip(H.F,H.G) if g=='body']; vs=smooth(v0,fF,18); 
    # corps de collision
    cV,cF,_=compact(v0,fF); body=make_mesh('collision',cV,cF)
    kit=mat('kit',(1,1,1),.78,double=True); gear=mat('gear',(1,1,1),.5); metal=mat('metal',(1,1,1),.25,.9); team=mat('team',(1,1,1),.55); skinm=mat('skin',(1,1,1),.55)
    for m in (gear,metal,team):
        nt=m.node_tree; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Color'; nt.links.new(a.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
    objs=[]
    def pin_shirt(c): return sstep(1.33+LIFT,1.42+LIFT,c[:,2])*(np.abs(c[:,0])<.21)
    def soff(gk=0): return .013+.020*sstep(1.35+LIFT,1.0+LIFT,z)*(armw<.5)+.016*sstep(.25,.8,tt)*(armw>=.5)+gk
    print('--- joueur de champ')
    objs.append(garment('kit_shirt',H,W,vs,J,arm,body,'shirt',isb&(torso|sleeve(.78)),soff(),pin_shirt,[kit],5200,.78,frames=20))
    hips=(z<1.05+LIFT)&(armw<.3)
    objs.append(garment('kit_shorts',H,W,vs,J,arm,body,'shorts',isb&hips&(z>.56+LIFT),.016+.034*sstep(.95+LIFT,.6+LIFT,z),lambda c:sstep(.93+LIFT,1.0+LIFT,c[:,2]),[kit],3000,frames=16))
    # chaussettes + protège-tibias
    fr=np.zeros(len(v0))
    for s in 'lr':
        a,b=J[f'calf_{s}'][0],J[f'foot_{s}'][0]; t=np.clip((a[2]-z)/(a[2]-b[2]),0,1); c=a+(b-a)*t[:,None]; r=v0-c; m=(x>0)==(s=='l'); an=np.arctan2(r[:,0],-r[:,1]); fr[m]=(np.exp(-(an/.85)**2)*sstep(.10+LIFT,.17+LIFT,z)*sstep(.475+LIFT,.42+LIFT,z))[m]
    objs.append(garment('kit_socks',H,W,v0,J,arm,body,'socks',isb&(z<.475+LIFT)&(z>.10+LIFT),.007+.017*fr,None,[kit],2600,sim=False,it=2))
    # équipement joueur : genouillères, gants, patins
    def gloves(buf,accent,gk=False):
        for s in 'lr':
            hb=BI(f'hand_{s}'); sel=isb&(W[:,hb]>.35); V,F,w,bd,_=shell_from_body(H,W,v0,sel,np.full(len(v0),.0075 if not gk else .011),3); ww=np.zeros_like(w); ww[:,hb]=1; buf.add(V,F,(.045,.045,.05),ww)
            h=J[f'hand_{s}'][0]; m=J[f'middle_01_{s}'][0]; i=J[f'index_01_{s}'][0]; p=J[f'pinky_01_{s}'][0]; f=(m-h)/np.linalg.norm(m-h); sd=i-p; sd-=f*(sd@f); sd/=np.linalg.norm(sd); n=np.cross(f,sd); 
            if n[0]*(1 if s=='l' else -1)<0: n=-n      # dos de la main, vers l'extérieur
            R=np.stack([f,sd,n],1)
            if not gk:
                for k in range(4):
                    for j in range(3): c=h+f*(.012+.027*j)+sd*(-.030+.020*k)+n*(.029-.004*abs(k-1.5)); Vb,Fb=rbox(c,(.025,.0185,.018),R,.55,1); buf.add(Vb,Fb,(.075,.075,.082),f'hand_{s}')
                a=J[f'lowerarm_{s}'][0]; d=(h-a)/np.linalg.norm(h-a)
                Vb,Fb=cyl(h-d*.095,h+d*.012,.046,.037,18,.12); buf.add(Vb,Fb,(.04,.04,.045),f'lowerarm_{s}')
                Vb,Fb=cyl(h-d*.042,h-d*.022,.0435,.0415,18,.08); buf.add(Vb,Fb,(.13,.13,.14),f'lowerarm_{s}')
                for k in range(2): Vb,Fb=rbox(h-d*(.030+.036*k)+n*(.038+.003*k),(.030,.052,.014),np.stack([d,np.cross(n,d),n],1),.5,1); buf.add(Vb,Fb,(.075,.075,.082),f'lowerarm_{s}')
            else:
                c=h+f*.030+n*.036; Vb,Fb=rbox(c,(.34,.205,.062),R,.28,3); buf.add(Vb,Fb,(.035,.035,.04),f'hand_{s}')
                Vb,Fb=rbox(c+f*.022+n*.026,(.25,.165,.022),R,.28,2); buf.add(Vb,Fb,(.055,.055,.06),f'hand_{s}')
                Vb,Fb=rbox(c-f*.128+n*.003,(.026,.209,.064),R,.28,2); buf.add(Vb,Fb,(.86,.86,.88),f'hand_{s}')
                a=J[f'lowerarm_{s}'][0]; d=(h-a)/np.linalg.norm(h-a); Vb,Fb=cyl(a+d*.05,h-d*.02,.066,.056,18,.2); buf.add(Vb,Fb,(.045,.045,.05),f'lowerarm_{s}')
                Vb,Fb=rbox(a-n*0+np.array([0,.012,0]),(.112,.112,.15),np.eye(3),.8,3); buf.add(Vb,Fb,(.05,.05,.055),f'lowerarm_{s}')
    G=Buf(); skate(G,J,((1,1,1),(.05,.05,.055),(.10,.10,.11))); gloves(G,None)
    kn=np.zeros(len(v0))
    for s in 'lr':
        k=J[f'calf_{s}'][0]; r=v0-k; m=(x>0)==(s=='l'); an=np.arctan2(r[:,0],-(r[:,1]-.02)); kn[m]=(np.exp(-(an/.8)**2))[m]
        sel=isb&m&(np.abs(z-k[2]-.012)<.115)&(legw>.5); V,F,w,bd,_=shell_from_body(H,W,v0,sel,.010+.022*kn*np.exp(-((z-k[2])/.06)**2),2); c=np.tile([.05,.05,.055],(len(V),1)); G.add(V,F,c,w)
        def both(Vb): wv=np.zeros((len(Vb),len(BONES))); wv[:,BI(f'calf_{s}')]=.5; wv[:,BI(f'thigh_{s}')]=.5; return wv
        for c_,sz,col in [((0,-.050,.002),(.140,.105,.180),(.045,.045,.05)),((0,-.066,.004),(.108,.092,.138),(.085,.085,.092)),((0,-.080,.004),(.070,.076,.092),(.05,.05,.055))]: Vb,Fb=rbox(k+np.array(c_),sz,np.eye(3),.85,5); G.add(Vb,Fb,col,both(Vb))
    objs.append(G.mesh('gear_field',arm,[gear,metal,team]))
    print('--- gardien')
    G=Buf(); sel=isb&(armw>=.5)&(tt>.45)&(wd('hand_l','hand_r')<.6); V,F,w,bd,_=shell_from_body(H,W,v0,sel,np.full(len(v0),.017),2); G.add(V,F,(.04,.04,.045),w); skate(G,J,((.05,.05,.055),(.16,.16,.17),(.10,.10,.11)),gk=True); gloves(G,None,True)
    for s,sx in (('l',1),('r',-1)):               # jambières : planches plates et lisses, genou rond au-dessus
        k=J[f'calf_{s}'][0]; a=J[f'foot_{s}'][0]; cz=f'calf_{s}'; ax=(k-a)/np.linalg.norm(k-a); R=np.stack([[1,0,0]-ax*ax[0],-np.cross([1,0,0]-ax*ax[0],ax),ax],1); R/=np.linalg.norm(R,axis=0)
        base=a-ax*.045; rings=[]; n=24; an=np.arange(n)*2*math.pi/n
        for t,w_,dp in [(0,.112,.036),(.015,.122,.048),(.25,.126,.050),(.5,.130,.050),(.75,.134,.050),(.985,.136,.048),(1,.126,.036)]:
            sg=lambda q,e:np.sign(q)*np.abs(q)**e
            rings.append(base+ax*(.51*t)+np.outer(sg(np.cos(an),.30)*w_,R[:,0])+np.outer(sg(np.sin(an),.45)*dp/2-.095,-R[:,1]*-1))
        V,F=loft(rings); G.add(V,F,(.035,.035,.04),cz)
        for q,hh,col,mt in [(.245,.40,(.055,.055,.06),0),(.40,.012,(1,1,1),2),(.105,.012,(1,1,1),2)]: Vb,Fb=rbox(base+ax*q-R[:,1]*-1*(-.121 if mt==0 else -.127),(.215,.012,hh),R,.25,2); G.add(Vb,Fb,col,cz,mt)
        Vb,Fb=rbox(k+[0,-.062,.045],(.190,.155,.200),np.eye(3),.75,5); wv=np.zeros((len(Vb),len(BONES))); wv[:,BI(f'calf_{s}')]=.5; wv[:,BI(f'thigh_{s}')]=.5; G.add(Vb,Fb,(.06,.06,.065),wv)
        for q in (.15,.36): Vb,Fb=cyl(base+ax*q+R[:,1]*.0,base+ax*(q+.03),.068,n=16); G.add(Vb,Fb,(.05,.05,.05),cz)
        # protège-cuisses
        th=J[f'thigh_{s}'][0]; d=(k-th)/np.linalg.norm(k-th); c=th+d*.27+np.array([0,-.10,0]); Vb,Fb=rbox(c,(.19,.045,.30),np.eye(3),.4,3); G.add(Vb,Fb,(.06,.06,.065),f'thigh_{s}')
    # masque de gardien : coque moulée ouverte sur le visage, grille acier, plaque arrière à sangles, protège-gorge
    hc=(J['head'][0]+[0,0,.09]); objs.append(goalie_mask(G,hc,J,arm))
    objs.append(G.mesh('gear_gk',arm,[gear,metal,team]))
    objs.append(garment('gk_shirt',H,W,vs,J,arm,body,'shirt',isb&(torso|(armw>=.5)&(tt<1.0)),soff(.026),pin_shirt,[kit],5200,1.0,frames=18,bend=.6))
    objs.append(garment('gk_shorts',H,W,vs,J,arm,body,'shorts',isb&hips&(z>.50+LIFT),.030+.030*sstep(.95+LIFT,.6+LIFT,z),lambda c:sstep(.93+LIFT,1.0+LIFT,c[:,2]),[kit],3000,frames=14))
    print('--- arbitre / staff (chaussures, pas de patins : art. règlement)')
    vo=curl_fingers(H,vm,J0,dict(l=.35,r=.35))+[0,0,LIFT]; vso=smooth(vo,fF,8)
    objs.append(garment('pants',H,W,vso,J,arm,body,'pants',isb&hips&(z>.075+LIFT),.012+.020*sstep(.95+LIFT,.5+LIFT,z),lambda c:sstep(.93+LIFT,1.0+LIFT,c[:,2]),[kit],4200,frames=18))
    objs.append(garment('jacket',H,W,vso,J,arm,body,'shirt',isb&(torso|(armw>=.5)&(wd('hand_l','hand_r')<.5)),soff(.008),pin_shirt,[kit],6000,1.95,frames=18,bend=.8))
    G=Buf()
    for s in 'lr':                               # chaussures
        ank=J[f'foot_{s}'][0]; toe=J[f'foot_{s}'][1]; d=toe-ank; d[2]=0; d/=np.linalg.norm(d); X=np.array([-d[1],d[0],0]); cx=ank.copy(); cx[2]=LIFT; an=np.arange(20)*2*math.pi/20; rings=[]
        for zz,ft,bk,wd_ in [(-.012,.186,-.070,.042),(.0,.196,-.078,.049),(.03,.192,-.078,.050),(.052,.165,-.076,.046),(.07,.12,-.072,.042),(.088,.07,-.068,.040),(.08,.05,-.06,.036)]:
            c=(ft+bk)/2; h=(ft-bk)/2; rings.append(np.array([cx+d*(c+h*np.sign(a)*abs(a)**.86)+X*(wd_*np.sign(b)*abs(b)**.86)+[0,0,zz] for a,b in zip(np.cos(an),np.sin(an))]))
        V,F=loft(rings); C=np.tile([.06,.06,.07],(len(V),1)); C[V[:,2]<LIFT+.012]=(.9,.9,.9); G.add(V,F,C,f'foot_{s}')
    objs.append(G.mesh('gear_shoes',arm,[gear,metal,team]))
    # -------------------------------------------------------------- corps et visages
    print('--- visages')
    hx=lambda *c:tuple((x/255)**2.2 for x in c)
    T1,T2,T3,T4,T5=hx(232,190,165),hx(222,172,142),hx(200,146,112),hx(150,98,70),hx(98,62,46); H1,H2,H3,H4,H5=hx(28,22,20),hx(58,38,26),hx(96,66,40),hx(150,112,66),hx(130,128,126)
    VAR=[ # nom, race, tonalité, cheveux, barbe, iris, coiffure, détails
     ('v0',dict(caucasian=1),T2,H2,1,hx(96,70,40),'short',{'nose/nose-hump-incr':.5,'chin/chin-width-incr':.4,'head/head-rectangular':.5}),
     ('v1',dict(caucasian=1),T1,H4,2,hx(80,120,150),'quiff',{'head/head-oval':.7,'nose/nose-point-up':.4,'*cheek/cheek-bones-incr':.6,'mouth/mouth-scale-horiz-incr':.3}),
     ('v2',dict(caucasian=.75,african=.25),T3,H1,3,hx(70,44,24),'fade',{'head/head-square':.6,'nose/nose-scale-horiz-incr':.4,'chin/chin-prominent-incr':.5}),
     ('v3',dict(african=1),T5,H1,0,hx(44,26,16),'crop',{'head/head-oval':.4,'mouth/mouth-lowerlip-volume-incr':.3}),
     ('v4',dict(caucasian=.6,african=.4),T4,H1,1,hx(54,32,20),'curly',{'head/head-diamond':.4,'nose/nose-flaring-incr':.3,'*cheek/cheek-volume-decr':.5}),
     ('v5',dict(asian=.7,caucasian=.3),T2,H1,0,hx(52,32,20),'short',{'head/head-round':.4,'nose/nose-hump-decr':.3}),
     ('v6',dict(caucasian=1),T2,H3,3,hx(90,110,80),'wavy',{'head/head-triangular':.3,'nose/nose-curve-convex':.5,'forehead/forehead-trans-backward':.3,'*eyes/eye-bag-incr':.3}),
     ('v7',dict(caucasian=1),T1,H5,2,hx(110,130,140),'bald',{'head/head-fat-incr':.4,'nose/nose-volume-incr':.4,'head/head-age-incr':.7})]
    fs=set(os.path.relpath(os.path.join(d,f),MH+'/targets').replace('.target.gz','') for d,_,ff in os.walk(MH+'/targets') for f in ff)
    meta={}
    for vi,(name,race,tone,hair,beard,iris,style,det) in enumerate(VAR):
        for k in det: assert (k.replace('*','').replace('/','/l-') if k[0]=='*' else k) in fs,k
        age=.35 if name=='v7' else 0
        vv=H.build(race=race,muscle=.72,weight=.52,age=age,details=det); hd=wd('head')+wd('neck_01'); d=J0['neck_01'][0]-skeleton(H,vv)['neck_01'][0]
        k=np.clip(hd,0,1)[:,None]; vf=vm*(1-k)+(vv+d)*k; g=np.zeros(len(vf),bool); [g.__setitem__(list(H.group[n]),True) for n in('helper-l-eye','helper-r-eye')]; vf[g]=(vv+d)[g]
        E=[H.joint(vv+d,f'joint-{s}-eye') for s in 'lr']; L=dict(ex=abs(E[0][0]),exc=E[0]+[0,0,LIFT],mouth=H.joint(vv+d,'joint-mouth')+[0,0,LIFT],iris=iris)
        fw=vf[list(H.group['body'])]; fz=fw[(np.abs(fw[:,2]-E[0][2])<.03)&(np.abs(fw[:,0])<.09)&(fw[:,2]>1.5)]; L['eye']=np.array([0,fz[:,1].min()+.02,E[0][2]+LIFT])
        vp=curl_fingers(H,vf,J0,dict(l=.35,r=.35))+[0,0,LIFT]
        p=os.path.join(BLEND,f'skin_{name}.png')
        if not(os.environ.get('FAST') and os.path.exists(p)): Image.fromarray(paint_skin(H,vp,L,tone,hair,beard,seed=vi)).save(p)
        im=bpy.data.images.load(p)
        m=mat('skin_'+name,(1,1,1),.52); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; nt.links.new(t.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
        # peau visible : tête+cou, avant-bras+mains (nu pour staff), genoux
        neck=(wd('head')+wd('neck_01'))>.12; fore=(armw>=.5)&(tt>.60); knee=(z<.66+LIFT)&(z>.44+LIFT)&(legw>.5)
        hands=wd('hand_l','hand_r')>.45
        def part(nm,sel,eyes):
            F=[];FU=[]
            for f,ft,g in zip(H.F,H.FT,H.G):
                if (g=='body' and all(sel[i] for i in f)) or (eyes and g in('helper-l-eye','helper-r-eye')):
                    c=H.vt[ft].mean(0); isf=g=='body' and c[0]>.638 and c[1]>.142; F.append(f); FU+=[remap_uv(H.vt[i],g,isf) for i in ft]
            V,F,(w,)=compact(vp,F,[W]); 
            if eyes:
                ok=w.sum(1)<.5; w[ok]=0; w[ok,BI('head')]=1
            return make_mesh(nm,V,F,uv=FU,W=w,arm=arm,mats=[m])
        o=part('head_'+name,isb&neck,True); objs.append(o)
        if name in('v0',): 
            objs.append(part('limbs',isb&((fore&~hands)|knee),False)); objs.append(part('hands',isb&(hands|((armw>=.5)&(tt>1.7))),False))
        # cheveux : volume sculpté + coques
        if style!='bald':
            hm=hairmask(vp,L,0,.024); hsel=isb&(hairmask(vp,L,-.012)>.02)&(wd('head')>.6); q=vp-L['eye']; top=sstep(.04,.10,q[:,2]); fr_=sstep(.07,.0,q[:,1])
            thick={'short':.008+.008*top,'quiff':.007+.020*top+.016*top*fr_,'fade':.004+.018*top,'crop':.005+.002*top,'curly':.014+.022*top,'wavy':.015+.017*top}[style]*np.clip(hm,0,1)
            ear=(np.abs(q[:,0])>.066)&(q[:,1]>.055)&(q[:,1]<.12)&(q[:,2]<.022); hsel&=~ear
            layers={'short':5,'quiff':6,'fade':6,'crop':3,'curly':6,'wavy':6}[style]; HV=[];HF=[];HU=[];HC=[];HW=[]; nl=0
            for l in range(layers):
                a=(l)/(layers-1); lump=fbm(vp,60 if style=='curly' else 28,2,vi)-.38; comb=fbm(vp*[1,.25,1],130,2,vi)-.38; V,F,w,bd,ids=shell_from_body(H,W,vp,hsel,.0015+thick*(a*(1+1.2*lump*(style in('curly','wavy','quiff')))+.25*comb*a),1)
                V=V+np.stack([0*V[:,0],-.004*a*np.ones(len(V)),0*V[:,0]],1)*(style in('quiff','wavy'))
                qq=V-L['eye']; U=np.stack([qq[:,0]*9,qq[:,1]*(5 if style!='curly' else 9)+qq[:,2]*5],1); HU+=[U[i] for f in F for i in f]; HF+=[[i+nl for i in f] for f in F]; HV.append(V); HW.append(w); HC.append(np.stack([np.full(len(V),a),np.full(len(V),.55+.45*a),np.clip(hm[ids],0,1)],1)); nl+=len(V)
            hmt=mat('hair_'+name,hair,.6); ht=hmt.node_tree; hc_=ht.nodes.new('ShaderNodeVertexColor'); hc_.layer_name='Color'; ht.links.new(hc_.outputs['Color'],ht.nodes['Principled BSDF'].inputs['Base Color'])
            o=make_mesh('hair_'+name,np.concatenate(HV),HF,uv=HU,W=np.concatenate(HW),arm=arm,mats=[mat('hair_'+name,hair,.6)],colors=np.concatenate(HC)); objs.append(o)
        meta[name]=dict(hair=hair,tone=tone,style=style,beard=beard)
    # -------------------------------------------------------------- grip : point de prise dans le repère main
    grip={}
    for s in 'lr':
        h=J[f'hand_{s}'][0]; m=J[f'middle_01_{s}'][0]; i=J[f'index_01_{s}'][0]; p=J[f'pinky_01_{s}'][0]; f=(m-h)/np.linalg.norm(m-h); sd=i-p; sd-=f*(sd@f); sd/=np.linalg.norm(sd); n=np.cross(f,sd)
        if n[0]*(1 if s=='l' else -1)>0: n=-n        # paume
        grip[s]=dict(point=list(h+f*.075+n*.030),axis=list(sd),fwd=list(f),palm=list(n))
    json.dump(dict(lift=LIFT,grip=grip,variants=meta,atlas=RG),open(os.path.join(HERE,'character_meta.json'),'w'))
    bpy.data.objects.remove(body)
    O={o.name:o for o in objs}; pick=lambda *n:[O[x] for x in n]
    bake_ao([pick('kit_shirt','kit_shorts','kit_socks','gear_field','limbs','head_v0'),pick('gk_shirt','gk_shorts','gear_gk','gk_mask','head_v0'),pick('jacket','pants','hands','gear_shoes','head_v0')]+[pick('kit_shirt','head_'+m) for m in meta])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND,'characters.blend'))
    export(os.path.join(OUT,'characters.glb'),[arm]+objs,export_image_format='JPEG',export_jpeg_quality=90,export_vertex_color='ACTIVE')
    json.dump(meta,open(os.path.join(OUT,'heads.json'),'w'))
    # niveau de détail réduit : bancs, faible puissance
    for o in objs:
        t=sum(len(p.vertices)-2 for p in o.data.polygons); r={'head':.32,'hair':.45,'gear':.34,'hand':.18,'gk_m':.45}.get(o.name[:4],.45)
        bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); m=o.modifiers.new('lod','DECIMATE'); m.ratio=r; bpy.ops.object.modifier_move_to_index(modifier='lod',index=0); bpy.ops.object.modifier_apply(modifier='lod'); o.data.validate()
    for m in bpy.data.materials:
        if m.name.startswith('skin_'): [m.node_tree.nodes.remove(n) for n in list(m.node_tree.nodes) if n.type=='TEX_IMAGE']
    export(os.path.join(OUT,'characters_lod.glb'),[arm]+objs,export_vertex_color='ACTIVE')
    for o in objs: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),'tris')
if __name__=='__main__': main()
