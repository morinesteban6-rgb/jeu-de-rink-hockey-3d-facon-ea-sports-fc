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
    line=line-L.get('ligne',0)*np.interp(depth,[0,.28,.42,.6],[1,1.1,1.0,0])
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
    earm=(ax>.066)&(y>.05)&(z<L.get('oreille',.03))&(z>-.06); tint(earm.astype(float),red,.35)
    eyel=np.array(Image.open(MH+'/mpfb_eyelids.jpg').convert('L'),np.float32)/255; inm=np.array(Image.open(MH+'/mpfb_inside-mouth.jpg').convert('L'),np.float32)/255
    tint(lips[sv,su]*fa,np.array(tone)*([.80,.40,.40] if L.get('levres') else [.88,.52,.50]),.72); tint(eyel[sv,su]*fa,dark,.35); tint(inm[sv,su]*fa,(.12,.02,.02),.9)
    ey=np.hypot(ax-L['ex'],z); tint(face*np.exp(-((ax-L['ex'])**2/.00022+(z+.012)**2/.00005))*(y<.03),dark,.28)  # cernes
    # sourcils
    t=np.clip((ax-.012)/.043,0,1); arc=.0195+.0065*np.sin(t*2.2)-.006*t**3; th=.0052*L.get('brow',1)*(1-.65*t)*sstep(-.02,.12,(ax-.012)/.043)*sstep(1.12,.9,(ax-.012)/.043)
    strand=vnoise(np.stack([ax*3+z*1.3,z*.6-ax*.3,y*0],-1),700,3); bm=sstep(1.25,.45,np.abs(z-arc)/np.maximum(th,1e-5))*face*(y<.05); poil=L.get('poil'); tint(bm*((.55+.6*strand) if poil is None else (.78+.4*strand)).clip(0,1),np.array(hair)*.75 if poil is None else poil,.93)
    for gx,gz,gr,gk in L.get('grain',[]): tint(face*(y<.05)*sstep(gr*1.3,gr*.6,np.hypot(q[...,0]-gx,z-gz)),(.10,.045,.028),gk)
    # cils : ourlet de la paupière
    lid=face*(y<.02)*np.exp(-(((ax-L['ex'])/.0155)**2+((z-.0015)/.0062)**2)**3)*sstep(-.004,.003,z); tint(lid,(.05,.03,.03),.45)
    # barbe
    if beard==4:                                 # bouc court, sous la lèvre et au menton, moustache à peine visible
        s=vnoise(p,1500,5)*.5+vnoise(p,800,6)*.5; h=z-mz; bouc=face*(y<.045)*sstep(.027,.019,ax)*sstep(-.027,-.033,h+.005*(ax/.02)**2)*sstep(-.062,-.050,h); mouche=face*(y<.03)*sstep(.012,.004,ax)*np.exp(-((h+.0175)/.004)**2)*.55
        mst=face*(y<.02)*sstep(.026,.018,ax)*np.exp(-((h-.0145)/.0045)**2)*.30; omb=face*sstep(-.034,-.062,z)*sstep(.07,.05,y)*.10; tint(np.maximum.reduce([bouc*.88,mouche,mst,omb])*L.get('duvet',1)*(.5+.8*s).clip(0,1),np.array(hair)*.45,1)
    elif beard>0:
        jaw=face*sstep(-.034,-.062,z+.5*np.maximum(0,ax-.045)*-1)*sstep(.075,.05,y)*sstep(.0,.012,np.hypot(ax*.62,(z-mz)*1.25)-.010)
        jaw=np.maximum(jaw,face*sstep(.03,.02,ax)*sstep(.0075,.003,np.abs(z-(mz+.0165)))*(y<.02)); side=face*sstep(.058,.066,ax)*sstep(.03,-.02,z)*sstep(.075,.055,y); jaw=np.maximum(jaw,side*.8)
        s=vnoise(p,1500,5)*.5+vnoise(p,800,6)*.5; k=[0,.30,.62,.93][beard]; tint(jaw*(.55+.7*s).clip(0,1),np.array(hair)*(.9 if beard<3 else .7),k)
    hm=hairmask(p,L,.003 if L.get('ligne') else 0)*(z>-.09)*ok; s=vnoise(p,900,8); tint(hm*(.75+.4*s).clip(0,1)*(~earm),np.array(hair)*.8,.92)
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

# les vêtements sont fabriqués dans tenues.py
def goalie_mask(G,hc,J,arm):
    """casque intégral de gardien (photo de référence) : coque noire en deux parties, visière transparente, grille fil au menton, sangle arrière"""
    HB=BONES.index('head'); n=176; R_=46; AZ=np.arange(n)*2*math.pi/n                        # azimut 0 = nuque, pi = visage (-Y)
    fr=lambda a:np.abs((a-math.pi+math.pi)%(2*math.pi)-math.pi)                                  # écart angulaire au visage
    ell=lambda a,rx,ry:np.stack([np.sin(a)*rx,np.cos(a)*ry],-1)
    # bord inférieur : au-dessus des sourcils, descend devant l'oreille jusqu'à la mâchoire, remonte un peu sur la nuque
    d=fr(AZ); edge=.024-.004*np.cos(d*2)*(d<.8)+(-.116)*sstep(1.02,1.34,d)+.022*sstep(2.0,3.0,d)
    TOP=.147; rings=[]; g=lambda x,s:np.exp(-(x/s)**2)
    V=[];U=[]
    for q in range(R_):
        t=q/(R_-1); el=(t**.92)*math.pi/2; ze=edge*(1-np.sin(el))**1.0+TOP*np.sin(el)
        zz=np.clip(ze/TOP,-1,1); k=np.where(ze>0,(1-np.clip(zz,0,1)**2.35)**(1/2.35),1-.055*sstep(0,-.10,ze))    # profil bombé, joues légèrement rentrées
        p=ell(AZ,.117,.146)*k[:,None]; p[:,1]+=.004; x=p[:,0]; y=p[:,1]
        o=np.zeros(n); up=sstep(.045,.085,ze)
        # calotte centrale surélevée, bordée de deux gorges, qui file du front vers l'arrière
        o+=.0075*up*sstep(.056,.049,np.abs(x))*sstep(.128,.112,y); o-=.0038*up*g(np.abs(x)-.061,.0050)*sstep(-.13,-.09,y)
        # bandeau frontal renflé et pli au-dessus
        f=sstep(1.25,.85,d); o+=.0075*f*sstep(.076,.066,ze)*sstep(.020,.045,ze); o-=.0038*f*g(ze-.080,.0045); o+=.0022*f*g(ze-.026,.005)
        # nervures latérales inclinées
        sd=g(d-1.62,.42); o-=.0042*sd*g(ze-.046-.034*(d-1.62),.0040); o+=.0038*sd*g(ze-.063-.034*(d-1.62),.009); o-=.0034*sd*g(ze-.012-.02*(d-1.62),.0036)*(d>1.3)
        # jonction coque avant / coque arrière : marche nette
        jn=1.86+.22*sstep(.02,.12,ze); o-=.0042*g(d-jn,.022)*(ze<.128); o-=.0022*sstep(jn,jn+.03,d)*(ze<.128)
        # oreille et bosse occipitale
        o+=.0045*g(d-1.55,.22)*g(ze+.045,.034); o+=.0060*sstep(2.35,3.0,d)*g(ze+.010,.030); o+=.0022*g(t,.035)
        nn=np.stack([x/.117**2,y/.146**2,np.clip(ze,0,1)/TOP**2],1); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9
        V.append(hc+np.stack([x,y,ze],1)+nn*o[:,None]); U.append(t)
    rings=V; V=np.concatenate(V); F=[];uv=[]
    for q in range(R_-1):
        for i in range(n):
            a=[(q,i),(q,i+1),(q+1,i+1),(q+1,i)]; F.append([r*n+(c%n) for r,c in a]); uv+=[(c/n,1-U[r]) for r,c in a]
    if (vnormals(V,F)*(V-hc)).sum()<0: F=flip(F); uv=[uv[4*f+3-k] for f in range(len(F)) for k in range(4)]
    W=np.zeros((len(V),len(BONES))); W[:,HB]=1; ob=make_mesh('gk_mask',V,F,uv=uv,W=W,arm=arm,mats=[mat('mask',(1,1,1),.4)])
    # tranche de la coque et mousse intérieure
    c0=hc+np.array([0,.0,.02]); cx=lambda r,k:np.stack([hc[0]+(r[:,0]-hc[0])*k,hc[1]+(r[:,1]-hc[1])*k,r[:,2]],1)
    L=[rings[0],cx(rings[0],.968)-[0,0,.001],cx(rings[0],.95)+[0,0,.004]]+[hc+(r-hc)*.94 for r in rings[3::3]]
    VV=np.concatenate(L); FF=[[q*n+i,q*n+(i+1)%n,(q+1)*n+(i+1)%n,(q+1)*n+i] for q in range(len(L)-1) for i in range(n)]
    if (vnormals(VV,FF)[4*n:5*n]*(VV[4*n:5*n]-hc)).sum()>0: FF=flip(FF)
    G.add(VV,FF,(.05,.05,.055),'head')
    def sweep(path,r,c,m=0,k=8,flat=1.0,ctr0=None):
        path=np.asarray(path); tg=np.gradient(path,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); L=[]
        for p,t in zip(path,tg):
            o=p-(c0 if ctr0 is None else ctr0); o=o-t*(o@t); o/=np.linalg.norm(o); b=np.cross(t,o); a=np.arange(k)*2*math.pi/k; L.append(p+np.outer(np.cos(a)*r,o)+np.outer(np.sin(a)*r*flat,b))
        Vv,Ff=loft(L); ctr=np.concatenate([np.repeat(path,k,0),path[:1],path[-1:]])
        if ((Vv-ctr)*vnormals(Vv,Ff)).sum()<0: Ff=flip(Ff)
        G.add(Vv,Ff,c,'head',m)
    # ---- visière : écran bombé, plus bas devant, qui passe devant la coque aux tempes
    def scr(a,z,o=0):
        """a : angle depuis le visage (+ = gauche du gardien), z relatif à hc"""
        a,z=np.broadcast_arrays(np.asarray(a,float),np.asarray(z,float)); lo=sstep(-.055,-.158,z); rx=.122-.030*lo+o; ry=.163-.024*lo+o
        e=2.35; c,s=np.cos(a),np.sin(a); r=(np.abs(s/rx)**e+np.abs(c/ry)**e)**(-1/e); return hc+np.stack([s*r,-c*r+.004,z],-1)
    AM=1.24; zt=lambda a:.027-.006*sstep(.75,AM,np.abs(a)); zb=lambda a:-.100+.004*np.cos(a*2)
    na,nz=49,15; A_=np.linspace(-AM,AM,na); P=np.array([[scr(a,zb(a)+(zt(a)-zb(a))*v) for a in A_] for v in np.linspace(0,1,nz)]).reshape(-1,3)
    F=[[q*na+i,q*na+i+1,(q+1)*na+i+1,(q+1)*na+i] for q in range(nz-1) for i in range(na-1)]
    if (vnormals(P,F)*(P-hc)).sum()<0: F=flip(F)
    W=np.zeros((len(P),len(BONES))); W[:,HB]=1; vis=make_mesh('gk_visor',P,F,uv=[((i%na)/(na-1),(i//na)/(nz-1)) for f in F for i in f],W=W,arm=arm,mats=[mat('visor',(1,1,1),.05)])
    CL=(.80,.83,.86); a=np.linspace(-AM,AM,41)
    sweep(scr(a,zt(a),.001),.0024,CL,1); sweep(scr(a,zt(a)-.013,.0015)[6:-6],.0015,CL,1,6)                    # cadre haut : double jonc et entretoises
    for q in np.linspace(-.92,.92,9): sweep([scr(q,zt(q)-.013+.013*u,.0015) for u in np.linspace(0,1,3)],.0018,CL,1,6)
    for s_ in (-1,1): sweep([scr(s_*AM,zb(AM)+(zt(AM)-zb(AM))*u,.001) for u in np.linspace(0,1,9)],.0032,CL,1)
    # grille du menton : fils qui prolongent l'écran et passent sous la mâchoire
    for z,w,r in ((-.100,AM,.0024),(-.118,1.12,.0020),(-.136,1.02,.0020),(-.152,.92,.0026)): b=np.linspace(-w,w,33); sweep(scr(b,z+.012*sstep(.55,1.25,np.abs(b)),.001),r,CL,1,7)
    for q in np.linspace(-.88,.88,7): sweep([scr(q,-.100+(-.152+.012*float(sstep(.55,1.25,abs(q)))+.100)*u,.0032) for u in np.linspace(0,1,7)],.0017,CL,1,6)
    for s_ in (-1,1): sweep([scr(s_*(AM+(.92-AM)*u),-.100+.012-.052*u,.001) for u in np.linspace(0,1,7)],.0026,CL,1)
    # attaches noires sur la coque, montant latéral, vis
    for s_ in (-1,1):
        sweep([scr(s_*(AM+.035),-.086+.104*u,.003) for u in np.linspace(0,1,9)],.0030,(.05,.05,.055),0,8,3.4)
        for z in (.010,-.064):
            p=scr(s_*(AM+.10),z,.0045); dd=np.array([p[0]-hc[0],(p[1]-hc[1])*.5,0]); dd/=np.linalg.norm(dd); X=np.cross([0,0,1.],dd); Rm=np.stack([X,[0,0,1.],dd],1)
            Vb,Fb=rbox(p,(.034,.016,.007),Rm,.35,2); G.add(Vb,Fb,(.06,.06,.065),'head'); Vb,Fb=cyl(p+dd*.002,p+dd*.0052,.0042,n=10); G.add(Vb,Fb,(.75,.77,.8),'head',1)
    for q in (-.42,.42):                                                                              # deux vis du bandeau
        p=scr(q,.047,-.009); dd=p-hc; dd[2]=0; dd/=np.linalg.norm(dd); Vb,Fb=cyl(p,p+dd*.0055,.0052,n=10); G.add(Vb,Fb,(.07,.07,.075),'head')
    # sangle arrière : passe sur la nuque, la languette dépasse
    ed=lambda q,z,o:hc+np.array([math.sin(q)*(.113+o),math.cos(q)*(.142+o)+.004,z])
    sweep([ed(q,-.052-.014*math.cos(q),.004) for q in np.linspace(-1.15,1.15,25)],.0020,(.05,.05,.055),0,8,5.0)
    b=ed(.10,-.066,.006); sweep([b+np.array([.010*u,.040*u,-.020*u**2]) for u in np.linspace(0,1,7)],.0018,(.06,.06,.065),0,8,4.5)
    Vb,Fb=rbox(ed(.03,-.066,.007),(.030,.007,.022),np.eye(3),.35,2); G.add(Vb,Fb,(.09,.09,.095),'head')
    # jugulaire et tour de cou
    for s_ in (-1,1): sweep([hc+np.array([s_*(.098-.052*u**1.6),-.020-.052*u,-.085-.060*u]) for u in np.linspace(0,1,9)],.0015,(.05,.05,.055),0,6,4.5)
    nk=J['neck_01'][0]; m=48; T=np.arange(m)*2*math.pi/m; L=[]
    for rx,ry,dz,fw in [(.062,.066,.050,0),(.069,.074,.047,0),(.076,.081,.022,-.003),(.080,.084,.002,-.004),(.074,.078,-.012,-.002)]: L.append(nk+np.stack([np.cos(T)*rx,np.sin(T)*ry+fw-.004,dz-.026*np.clip(-np.sin(T),0,1)**2*(dz<.04)+0*T],1))
    V,F=loft(L[::-1],False)
    if (vnormals(V,F)*(V-V.mean(0))*[1,1,0]).sum()<0: F=flip(F)
    wv=np.zeros((len(V),len(BONES))); t=sstep(nk[2]-.03,nk[2]+.07,V[:,2]); wv[:,BONES.index('neck_01')]=t; wv[:,BONES.index('spine_03')]=1-t; G.add(V,F,(.045,.045,.05),wv)
    return [ob,vis]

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
    import tenues as TN, sys as _s; X=_s.modules[__name__]; CP={}
    for k in ('champ','gk','staff'): V_,F_,(w_,)=compact(TN.poser(v0,np.where(W.sum(1,keepdims=True)>0,W,1/len(BONES)),k),fF,[W]); CP[k]=make_mesh('collision_'+k,V_,F_)
    nk=J['neck_01'][0]; col_=[(nk+[0,0,.012],(0,-.36,.93),lambda c:c.z>1.30+LIFT and abs(c.x)<.17)]
    def manche(t):
        o=[]
        for s in 'lr': a,b=J[f'upperarm_{s}'][0],J[f'lowerarm_{s}'][0]; d=(b-a); q=1 if s=='l' else -1; o.append((a+d*t,d/np.linalg.norm(d),lambda c,a=a,d=d,q=q:c.x*q>.12 and ((np.array(c)-a)@d)/(d@d)>.35 and np.linalg.norm(np.cross(np.array(c)-a,d))/np.linalg.norm(d)<.115))
        return o
    bas=lambda h:[((0,0,h+LIFT),(0,0,-1),lambda c:abs(c.x)<.34)]; haut=lambda h:[((0,0,h+LIFT),(0,0,1),lambda c:True)]
    torso=(z>.86+LIFT)&(wd('head')<.75)&(armw<.5)
    def pin_shirt(c): t=np.maximum(ss_(c,'l'),ss_(c,'r')); return np.maximum(sstep(1.37+LIFT,1.44+LIFT,c[:,2])*(np.abs(c[:,0])<.19),0*t)
    def ss_(c,s): return arm_t(J,c,s)
    def pin_long(c): t=np.where(c[:,0]>0,ss_(c,'l'),ss_(c,'r')); return np.maximum(pin_shirt(c),sstep(1.70,1.86,t)*(np.abs(c[:,0])>.2))
    l_bas=lambda c:.004+.046*sstep(.92+LIFT,.76+LIFT,c[:,2]); l_haut=lambda c:.045+.045*sstep(1.10+LIFT,.95+LIFT,c[:,2])
    def taille(c): return sstep(.90+LIFT,.94+LIFT,c[:,2])
    def pin_shirt_(c): return sstep(1.33+LIFT,1.42+LIFT,c[:,2])*(np.abs(c[:,0])<.21)
    def soff(gk=0): return .013+.020*sstep(1.35+LIFT,1.0+LIFT,z)*(armw<.5)+.014*sstep(1.12+LIFT,.98+LIFT,z)*(armw<.5)+.012*sstep(.25,.8,tt)*(armw>=.5)+gk
    print('--- joueur de champ')
    hips=(z<1.05+LIFT)&(armw<.3)
    objs.append(TN.vetement(X,'kit_shorts',H,W,vs,J,arm,CP['champ'],'shorts',isb&hips&(z>.52+LIFT),.004+.058*sstep(.93+LIFT,.66+LIFT,z),bas(.585)+haut(.955),taille,[kit],3400,'champ','champ',it=8,laisse=l_bas,doux=(.93+LIFT,.80+LIFT,6,0),frames=22))
    objs.append(TN.vetement(X,'kit_shirt',H,W,vs,J,arm,[CP['champ'],TN.PORTE['kit_shorts']],'shirt',isb&(torso|sleeve(1.0)),soff(),col_+manche(.74)+bas(.885),pin_shirt,[kit],6200,'champ','champ',.74,frames=26,ampleur=.045,col=.017,bas=.068,laisse=l_haut,doux=(1.12+LIFT,.98+LIFT,14,30)))
    # chaussettes + protège-tibias
    fr=np.zeros(len(v0))
    for s in 'lr':
        a,b=J[f'calf_{s}'][0],J[f'foot_{s}'][0]; t=np.clip((a[2]-z)/(a[2]-b[2]),0,1); c=a+(b-a)*t[:,None]; r=v0-c; m=(x>0)==(s=='l'); an=np.arctan2(r[:,0],-r[:,1]); fr[m]=(np.exp(-(an/.85)**2)*sstep(.10+LIFT,.17+LIFT,z)*sstep(.475+LIFT,.42+LIFT,z))[m]
    objs.append(TN.vetement(X,'kit_socks',H,W,v0,J,arm,CP['champ'],'socks',isb&(z<.50+LIFT)&(z>.08+LIFT),.007+.017*fr,haut(.468)+bas(.11),None,[kit],2600,'champ','champ',frames=0))
    # équipement joueur : genouillères, gants, patins
    def gloves(buf,accent,gk=False):
        for s in 'lr':
            hb=BI(f'hand_{s}'); sel=isb&(W[:,hb]>.35); h=J0[f'hand_{s}'][0]; m=J0[f'middle_01_{s}'][0]; i=J0[f'index_01_{s}'][0]; p=J0[f'pinky_01_{s}'][0]; f=(m-h)/np.linalg.norm(m-h); sd=i-p; sd-=f*(sd@f); sd/=np.linalg.norm(sd); n=np.cross(f,sd); n=n if n[0]*(1 if s=='l' else -1)>0 else -n
            # doigts rembourrés : un boudin par phalange côté dos de la main, paume fine et souple
            dos=sstep(-.25,.55,vnormals(vm,fF)@n); off=np.full(len(v0),.0045 if not gk else .009); ton=np.zeros(len(v0)); wm=np.zeros(len(v0))
            for k_,b_ in enumerate(H.fullbones):
                if not b_.endswith('_'+s) or b_[:5] not in('index','middl','ring_','pinky','thumb'): continue
                a_,e_=J0[b_]; d_=e_-a_; t_=np.clip((vm-a_)@d_/(d_@d_),0,1); w_=H.W[:,k_]; g_=np.sqrt(np.sin(np.pi*np.clip(t_,.02,.98))); up=w_>wm; wm=np.maximum(wm,w_); off=np.where(up&(w_>.3),(.0045 if not gk else .009)+.0062*g_*dos,off); ton=np.where(up&(w_>.3),g_*dos,ton)
            V,F,w,bd,vi=shell_from_body(H,W,v0,sel,off,1); ww=np.zeros_like(w); ww[:,hb]=1; k_=(ton[vi]*.55+.30*dos[vi])[:,None]; buf.add(V,F,np.array([.022,.022,.025])*(1-k_)+np.array([.095,.095,.105])*k_,ww)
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
    # casque intégral de gardien : coque noire, visière transparente, grille au menton, tour de cou
    hc=(J['head'][0]+[0,0,.09]); objs+=goalie_mask(G,hc,J,arm)
    objs.append(G.mesh('gear_gk',arm,[gear,metal,team]))
    objs.append(TN.vetement(X,'gk_shorts',H,W,vs,J,arm,CP['gk'],'shorts',isb&hips&(z>.46+LIFT),.006+.048*sstep(.93+LIFT,.66+LIFT,z),bas(.525)+haut(.955),taille,[kit],3200,'gk','gk',it=8,laisse=l_bas,doux=(.93+LIFT,.80+LIFT,6,0),frames=16))
    objs.append(TN.vetement(X,'gk_shirt',H,W,vs,J,arm,[CP['gk'],TN.PORTE['gk_shorts']],'shirt',isb&(torso|(armw>=.5)&(tt<1.2)),soff(.022),col_+manche(.94)+bas(.885),pin_shirt,[kit],6200,'gk','gk',.94,frames=22,ampleur=.045,bas=.06,laisse=l_haut,doux=(1.12+LIFT,.98+LIFT,14,30),col=.017))
    print('--- arbitre / staff (chaussures, pas de patins : art. règlement)')
    vo=curl_fingers(H,vm,J0,dict(l=.35,r=.35))+[0,0,LIFT]; vso=smooth(vo,fF,8)
    objs.append(TN.vetement(X,'pants',H,W,vso,J,arm,CP['staff'],'pants',isb&hips&(z>.05+LIFT),.004+.026*sstep(.93+LIFT,.66+LIFT,z),bas(.085)+haut(.955),taille,[kit],4600,'staff','staff',it=6,laisse=l_bas,frames=22))
    objs.append(TN.vetement(X,'jacket',H,W,vso,J,arm,[CP['staff'],TN.PORTE['pants']],'shirt',isb&(torso|(armw>=.5)&(wd('hand_l','hand_r')<.7)),soff(.006),col_+manche(1.93)+bas(.885),pin_long,[kit],7000,'staff','staff',1.93,frames=22,bas=.03,laisse=l_haut,doux=(1.12+LIFT,.98+LIFT,14,30),col=.034,zone=(0,.82,.5,.06)))
    G=Buf()
    for s in 'lr':                               # chaussures
        ank=J[f'foot_{s}'][0]; toe=J[f'foot_{s}'][1]; d=toe-ank; d[2]=0; d/=np.linalg.norm(d); X=np.array([-d[1],d[0],0]); cx=ank.copy(); cx[2]=LIFT; an=np.arange(20)*2*math.pi/20; rings=[]
        for zz,ft,bk,wd_ in [(-.012,.186,-.070,.042),(.0,.196,-.078,.049),(.03,.192,-.078,.050),(.052,.165,-.076,.046),(.07,.12,-.072,.042),(.088,.07,-.068,.040),(.08,.05,-.06,.036)]:
            c=(ft+bk)/2; h=(ft-bk)/2; rings.append(np.array([cx+d*(c+h*np.sign(a)*abs(a)**.86)+X*(wd_*np.sign(b)*abs(b)**.86)+[0,0,zz] for a,b in zip(np.cos(an),np.sin(an))]))
        V,F=loft(rings); C=np.tile([.06,.06,.07],(len(V),1)); C[V[:,2]<LIFT+.012]=(.9,.9,.9); G.add(V,F,C,f'foot_{s}')
    objs.append(G.mesh('gear_shoes',arm,[gear,metal,team]))
    # -------------------------------------------------------------- corps et visages
    if os.environ.get('TENUES'): TN.apercu(objs); return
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
    for vi,(name,race,tone,hair,beard,iris,style,det) in enumerate(VAR[:1]):
        for k in det: assert (k.replace('*','').replace('/','/l-') if k[0]=='*' else k) in fs,k
        age=.35 if name=='v7' else 0
        vv=H.build(race=race,muscle=.72,weight=.52,age=age,details=det); hd=wd('head')+wd('neck_01'); d=J0['neck_01'][0]-skeleton(H,vv)['neck_01'][0]
        k=np.clip(hd,0,1)[:,None]; vf=vm*(1-k)+(vv+d)*k; g=np.zeros(len(vf),bool); [g.__setitem__(list(H.group[n]),True) for n in('helper-l-eye','helper-r-eye')]; vf[g]=(vv+d)[g]
        E=[H.joint(vv+d,f'joint-{s}-eye') for s in 'lr']; L=dict(ex=abs(E[0][0]),exc=E[0]+[0,0,LIFT],mouth=H.joint(vv+d,'joint-mouth')+[0,0,LIFT],iris=iris)
        fw=vf[list(H.group['body'])]; fz=fw[(np.abs(fw[:,2]-E[0][2])<.03)&(np.abs(fw[:,0])<.09)&(fw[:,2]>1.5)]; L['eye']=np.array([0,fz[:,1].min()+.02,E[0][2]+LIFT])
        vp=curl_fingers(H,vf,J0,dict(l=.35,r=.35))+[0,0,LIFT]
        m=mat('skin_'+name,(1,1,1),.52)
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
        if False:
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
    json.dump(dict(lift=LIFT,grip=grip,variants=json.load(open(os.path.join(OUT,'heads.json'))),atlas=RG),open(os.path.join(HERE,'character_meta.json'),'w'))
    bpy.data.objects.remove(body); [bpy.data.objects.remove(o) for o in CP.values()]
    import cloth_normal; TN.ecrire(cloth_normal.DETAIL,OUT)
    O={o.name:o for o in objs}; pick=lambda *n:[O[x] for x in n]
    bake_ao([pick('kit_shirt','kit_shorts','kit_socks','gear_field','limbs','head_v0'),pick('gk_shirt','gk_shorts','gear_gk','gk_mask','head_v0'),pick('jacket','pants','hands','gear_shoes','head_v0')]+[pick('kit_shirt','head_'+m) for m in meta])
    for o in objs: 
        if o.name.startswith(('head_','limbs','hands')): bpy.data.objects.remove(o)
    objs=[o for o in bpy.data.objects if o.type=='MESH' and o.name in bpy.context.view_layer.objects]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND,'characters.blend'))
    export(os.path.join(OUT,'characters.glb'),[arm]+objs,export_image_format='JPEG',export_jpeg_quality=90,export_vertex_color='ACTIVE')
    # niveau de détail réduit : bancs, faible puissance
    for o in objs:
        t=sum(len(p.vertices)-2 for p in o.data.polygons); r={'head':.32,'hair':.45,'gear':.34,'hand':.18,'gk_m':.45,'gk_v':.5}.get(o.name[:4],.45)
        bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); m=o.modifiers.new('lod','DECIMATE'); m.ratio=r; bpy.ops.object.modifier_move_to_index(modifier='lod',index=0); bpy.ops.object.modifier_apply(modifier='lod'); o.data.validate()
    for m in bpy.data.materials:
        if m.name.startswith('skin_'): [m.node_tree.nodes.remove(n) for n in list(m.node_tree.nodes) if n.type=='TEX_IMAGE']
    export(os.path.join(OUT,'characters_lod.glb'),[arm]+objs,export_vertex_color='ACTIVE')
    import compact as CPT; [CPT.alleger(os.path.join(OUT,f)) for f in('characters.glb','characters_lod.glb')]
    for o in objs: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),'tris')
if __name__=='__main__': main()
