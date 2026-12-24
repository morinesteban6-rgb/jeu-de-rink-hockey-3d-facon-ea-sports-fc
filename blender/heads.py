"""Têtes, cheveux, sourcils, cils, dents, bras et mains.
Peaux, yeux, cheveux, cils et sourcils : ressources de base MakeHuman (CC0), voir mh_data/LICENSE-CC0.md.
Lancer : python blender/heads.py   → game/assets/heads.glb, game/assets/heads.json, game/assets/poil/*.webp"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from characters import *
from PIL import ImageDraw,ImageFilter
import shutil
S=1024; hx=lambda *c:tuple((x/255)**2.2 for x in c)
# ------------------------------------------------------------------ atlas : traits du visage en grand, crâne en petit
KX=([.638,.76,.955,1.0],[.002,.075,.470,.528]); KY=([.142,.36,.61,.822],[.004,.170,.725,.996])
HANDS={'d':((.361,.012),(.535,.004)),'g':((.570,.011),(.768,.004))}
def atlas(vt,ft,g,isl):
    """coordonnées dans l'atlas du jeu pour une face du maillage MakeHuman"""
    u=vt[ft]; c=u.mean(0)
    if g.endswith('eye'): ox=.541 if c[0]<.7867 else .770; bx=.7600 if c[0]<.7867 else .7880; return np.stack([ox+(u[:,0]-bx)*8.8,.765+(u[:,1]-.932)*8.8],1)
    if g.endswith('teeth'): return np.stack([.860+(u[:,0]-.678)*1.5,.672+(u[:,1]-.876)*1.5],1)
    if isl==0: return np.stack([np.interp(u[:,0],*KX),np.interp(u[:,1],*KY)],1)
    for k,((a,b),(x,y)) in HANDS.items():
        if a-.001<=c[0]<=a+.195 and b-.001<=c[1]<=b+.19: return np.stack([x+(u[:,0]-a)*1.12,y+(u[:,1]-b)*1.12],1)
    if c[1]>.75 and c[0]<.2: return np.stack([.535+(u[:,0]-.009)*1.5,.230+(u[:,1]-.757)*1.5],1)
    if c[1]>.75 and c[0]>.6: return np.stack([.768+(u[:,0]-.607)*1.5,.230+(u[:,1]-.757)*1.5],1)
    if .54<c[1]<.64 and c[0]<.16: return np.stack([.700+(u[:,0]-.012),.430+(u[:,1]-.547)],1)
    if c[0]>.75: return np.stack([.700+(u[:,0]-.758),.525+(u[:,1]-.012)],1)
    return np.stack([.535+(u[:,0]-.13)*.3,.430+(u[:,1]-.239)*.3],1)
def islands(H):
    A=adjacency(len(H.vt),H.FT); r=-np.ones(len(H.vt),int)
    for i in range(len(r)):
        if r[i]<0:
            st=[i]; r[i]=i
            while st:
                for b in A[st.pop()]:
                    if r[b]<0: r[b]=i; st.append(b)
    return r
class Peau:
    """correspondance texel → triangle, calculée une fois et valable pour toutes les têtes (même atlas)"""
    def __init__(s,H,faces):
        tr=np.full((S,S),-1,np.int32); bc=np.zeros((S,S,3),np.float32); s.T=[];s.U=[];s.k=[]; n=0
        for f,ft,g,at in faces:
            for q in ((0,1,2),(0,2,3)):
                a=at[list(q)]*S; s.T.append([f[i] for i in q]); s.U.append(H.vt[[ft[i] for i in q]]); s.k.append(1 if g.endswith('eye') else 2 if g.endswith('teeth') else 0)
                x0,y0=np.maximum(np.floor(a.min(0)-3).astype(int),0); x1,y1=np.minimum(np.ceil(a.max(0)+3).astype(int),S-1)
                X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5); d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
                if abs(d)<1e-9: n+=1; continue
                l0=((a[1,1]-a[2,1])*(X-a[2,0])+(a[2,0]-a[1,0])*(Y-a[2,1]))/d; l1=((a[2,1]-a[0,1])*(X-a[2,0])+(a[0,0]-a[2,0])*(Y-a[2,1]))/d; L=np.stack([l0,l1,1-l0-l1],-1); m=L.min(-1)
                sub=tr[y0:y1+1,x0:x1+1]; sb=bc[y0:y1+1,x0:x1+1]; old=np.where(sub>=0,sb.min(-1),-9); w=(m>-.6)&(m>old)&((m>=0)|(old<0)); sub[w]=n; sb[w]=L[w]; n+=1
        s.tr=tr; s.bc=bc; s.ok=tr>=0; s.T=np.array(s.T); s.U=np.array(s.U); s.k=np.array(s.k); t=np.where(s.ok,tr,0); s.kind=np.where(s.ok,s.k[t],-1); s.uv=(s.U[t]*bc[...,None]).sum(2)
    def pos(s,v): t=np.where(s.ok,s.tr,0); return (v[s.T[t]]*s.bc[...,None]).sum(2)
def lire(n): return (np.asarray(Image.open(MH+f'/peau/{n}.jpg').convert('RGB'),np.float32)/255)**2.2
def prendre(im,u,v):
    """échantillon bilinéaire ; v vers le haut"""
    h,w=im.shape[:2]; x=np.clip(u*w-.5,0,w-1.001); y=np.clip((1-v)*h-.5,0,h-1.001); i=x.astype(int); j=y.astype(int); a=(x-i)[...,None]; b=(y-j)[...,None]
    return (im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b
def poils(P,mask,dens,long_,seed):
    """barbe : vrais traits de poil, tracés vers le bas du visage (axe x de l'atlas) ; renvoie une opacité"""
    K=2; im=Image.new('L',(S*K,S*K)); d=ImageDraw.Draw(im); r=np.random.default_rng(seed); ys,xs=np.nonzero(mask>.03); n=int(mask.sum()*dens); 
    for i in r.integers(0,len(xs),n):
        x,y=xs[i],ys[i]
        if r.random()>mask[y,x]: continue
        a=r.normal(0,.45)+(y/S-.45)*1.2; l=long_*(.6+.8*r.random())*K; X,Y=(x+r.random())*K,(y+r.random())*K; q=a+r.normal(0,.25); mx,my=X+math.cos(a)*l*.5,Y+math.sin(a)*l*.5
        d.line([(X,Y),(mx,my),(mx+math.cos(q)*l*.5,my+math.sin(q)*l*.5)],fill=int(150+105*r.random()),width=1 if long_<4 or r.random()<.6 else 2)
    return np.asarray(im.resize((S,S),Image.LANCZOS),np.float32)/255
def relief(c):
    """grain, ridules et modelé de la photo accentués"""
    def B(x,r):
        for ax in (0,1):
            k=2*r+1; q=np.cumsum(np.pad(x,[(r+1,r) if i==ax else (0,0) for i in (0,1)],mode='edge').astype(np.float64),ax); x=(np.take(q,range(k,q.shape[ax]),ax)-np.take(q,range(0,q.shape[ax]-k),ax))/k
        return x
    f=(c@[.3,.59,.11]).clip(1e-3)**.5; a=B(B(f,3),3).clip(1e-2); b=B(B(f,12),12).clip(1e-2); return c*((f/a)**2.0*(a/b)**.8)[...,None].clip(.45,1.9)
def peindre(P,v,L,src,tone,hair,beard,iris,seed):
    p=P.pos(v); q=p-L['eye']; ax=np.abs(q[...,0]); y=q[...,1]; z=q[...,2]; body=P.kind==0; face=body&(z<.09)&(z>-.14)&(y<.09)
    joue=face&(y<.045)&(ax<.055)&(z>-.075)&(z<-.018)&(ax>.026); cols=[]
    for n,w in src:
        c=prendre(lire(n),P.uv[...,0],P.uv[...,1]); m=np.median(c[joue],0); cols.append((c*(np.array(tone)/m),w))
    cols=[(relief(c),w) for c,w in cols]; lg=sum(np.log(np.maximum(c,1e-4))*w for c,w in cols); col=np.exp(lg)
    # hors du visage le teint suit la même correction ; on resserre l'écart entre bras et visage
    corps=body&~face&(z<-.2); 
    if corps.any(): col[corps]*=(np.array(tone)*.93/np.median(col[corps],0))**.85
    def tint(m,c,k): col[:]=col*(1-(m*k)[...,None])+np.array(c)*(m*k)[...,None]
    mz=L['mouth'][2]-L['eye'][2]
    # lèvres moins roses que sur la photo d'origine
    lum=col@[.3,.59,.11]; lev=face*np.exp(-((ax/.027)**2+((z-mz)/.0115)**2)**2)*(y<.04); col[:]=col*(1-lev[...,None]*L.get('lev',.42))+(lum[...,None]*np.array([1.30,.92,.86]))*lev[...,None]*L.get('lev',.42)
    if any(n=='sombre' and w>.4 for n,w in src): col*=1+lev[...,None]*(np.array([1.22,.80,.74])-1)
    inm=np.array(Image.open(MH+'/mpfb_inside-mouth.jpg').convert('L'),np.float32)/255; h_,w_=inm.shape; dedans=inm[((1-P.uv[...,1])*h_).astype(int).clip(0,h_-1),(P.uv[...,0]*w_).astype(int).clip(0,w_-1)]*body; tint(dedans,(.055,.012,.010),.93)
    # cuir chevelu assombri sous les cheveux
    if L['style']!='bald':
        nu=1-sstep(.058,.068,ax)*sstep(.045,.058,y)*sstep(.040,.022,z); hm=hairmask(p,L,0,.02)*body*(z>-.09)*nu; col*=(1-.62*hm)[...,None]
        if not L.get('photo'): bord=hairmask(p,L,-.007,.018)*body*(z>-.06)*nu*(1-hm*.6); tint(poils(P,bord,.10,5,seed+40),np.array(hair)*.6,.8)
    n=fbm(p,60,3,seed); col*=np.where(body,1+.10*(n-.44),1)[...,None]
    for gx,gz,gr,gk in L.get('grain',[]): tint(face*(y<.05)*sstep(gr*1.3,gr*.6,np.hypot(q[...,0]-gx,z-gz)),(.10,.045,.028),gk)
    if beard:
        machoire=face*sstep(-.034,-.062,z-.5*np.maximum(0,ax-.045)*-1)*sstep(.080,.055,y)*sstep(.0,.010,np.hypot(ax*.62,(z-mz)*1.25)-.012)
        moust=face*sstep(.031,.024,ax)*sstep(.0075,.0035,np.abs(z-(mz+.0165)))*(y<.03); cote=face*sstep(.058,.066,ax)*sstep(.03,-.02,z)*sstep(.080,.062,y)*.85
        b=np.maximum.reduce([machoire,moust,cote]); 
        if beard==4: b=b*.55
        bruit=fbm(p,120,2,seed+3); b=b*(.62+.8*(bruit-.1)).clip(0,1); fond,den,lo=[None,(.24,.055,1.3),(.42,.085,2.4),(.58,.15,4.6),(.10,.02,1.2)][beard]; h=np.array(hair)*(.55 if beard<3 else .42)
        tint(b,np.minimum(h*1.25,np.array(tone)*.55),fond); tint(poils(P,b,den,lo,seed+20),h,.86)
    # dents
    d=P.kind==2; e=np.array([.80,.74,.63])*(1-.5*sstep(.002,.018,p[...,1]-L['dent']))[...,None]; col[d]=e[d]
    g_=np.abs(p[...,2]-L['mouth'][2]); xx=np.abs(p[...,0]); jo=np.min([np.abs(xx-q) for q in(0,.0083,.0146,.0202,.0236)],0); e=e*(1-.55*sstep(.0008,.0001,jo))[...,None]; ge=sstep(.0086,.0096,g_+.0012*np.cos(xx*760))[...,None]; e=e*(1-ge)+np.array([.36,.10,.09])*ge; col[d]=e[d]
    # yeux : iris et blanc photographiés, bord de l'iris foncé, ombre de la paupière
    o=P.kind==1; ei=lire('oeil_'+iris[0])
    for sx in (1,-1):
        c=np.array([sx*L['exc'][0],L['exc'][1],L['exc'][2]]); m=o&(np.sign(p[...,0])==sx); r=p-c; rad=np.linalg.norm(r,axis=-1)+1e-9; th=np.arccos(np.clip(-r[...,1]/rad,-1,1)); an=np.arctan2(r[...,2],r[...,0]*sx)
        k=np.where(th<.46,th/.46*.186,.200+(th-.46)*.24); e=prendre(ei,(.511+np.cos(an)*k).clip(.01,.99),1-(.492-np.sin(an)*k).clip(.01,.99)); irm=sstep(.475,.445,th); g=(e@[.3,.59,.11])
        e=e*(1-irm[...,None])+(np.array(iris[1])*(g/.10)[...,None]*.95+e*.25)*irm[...,None]; e*=(1-.55*irm*sstep(.36,.45,th))[...,None]; e=e*(1-sstep(.19,.165,th))[...,None]+.006*sstep(.19,.165,th)[...,None]
        bl=(1-irm)[...,None]; e=e*(1-bl)+(e*np.array([1.32,1.42,1.55])).clip(0,.86)*bl; e*=(1-.30*sstep(.15,.60,np.sin(an)*th))[...,None]; e*=(1-.40*sstep(.75,1.25,th))[...,None]; col[m]=e[m]
    img=(np.clip(col,0,1)**(1/2.2)*255+.5).astype(np.uint8); kn=P.ok.copy()
    for _ in range(4):
        for a_,sh in ((0,1),(0,-1),(1,1),(1,-1)): r_=np.roll(kn,sh,a_)&~kn; img[r_]=np.roll(img,sh,a_)[r_]; kn|=r_
    img[~kn]=(np.array(tone)**(1/2.2)*200).astype(np.uint8); return img[::-1]
# ------------------------------------------------------------------ poils ajustés à chaque crâne
def ajuster(n,v):
    """place une coiffure MakeHuman sur le visage v (repère Blender, mètres)"""
    q=np.load(MH+f'/poil/{n}.npz'); m=np.stack([v[:,0],v[:,2],-v[:,1]],1)*10; s=[abs(m[int(a),k]-m[int(b),k])/d for k,(a,b,d) in enumerate(q['scale'])]
    p=(m[q['idx']]*q['w'][...,None]).sum(1)+q['off']*np.array(s); p=np.stack([p[:,0],-p[:,2],p[:,1]],1)*.1; F=[];U=[]
    for f,u in zip(q['fvert'],q['fuvs']): k=3 if f[3]==f[0] else 4; F.append(list(map(int,f[:k]))); U+=[q['texco'][i] for i in u[:k]]
    return p,F,np.array(U)
SRC=['eyelashes01','eyebrow001','eyebrow002','eyebrow004','eyebrow008','eyebrow010']
def arcades(H):
    """deux rangées de dents : on réemploie les points des dents d'origine, avec nos propres faces (13 colonnes, 3 lignes)"""
    D={}
    for g in ('helper-upper-teeth','helper-lower-teeth'):
        i=sorted(H.group[g]); assert len(i)>=39,len(i); D[g]=np.array(i[:39]).reshape(3,13)
    k=[n for n,g in enumerate(H.G) if not g.endswith('teeth')]; F=[H.F[n] for n in k]; T=[H.FT[n] for n in k]; G=[H.G[n] for n in k]; base=len(H.vt); uv=[]
    for a,(g,I) in enumerate(D.items()):
        uv+=[(.678+.060*c/12,.876+.020*r/2+.022*a) for r in range(3) for c in range(13)]
        for r in range(2):
            for c in range(12): q=[(r,c),(r,c+1),(r+1,c+1),(r+1,c)]; q=q if a else q[::-1]; F.append([int(I[i]) for i in q]); T.append([base+a*39+i[0]*13+i[1] for i in q]); G.append(g)
    H.vt=np.concatenate([H.vt,np.array(uv)]); H.F,H.FT,H.G=F,T,G; return D
def placer_dents(D,v,z):
    fr=v[D['helper-upper-teeth'].ravel()][:,1].min()+.0005; t=np.linspace(-1,1,13); x=.0245*t; y=fr+36*x**2
    for a,I in enumerate(D.values()):
        for r in range(3):
            h=[.0115,.0095,.0][r]; v[I[r]]=np.stack([x*(1 if not a else .92),y+(.0018 if a else 0)+[.002,.0,.0005][r],np.full(13,z+(h+.0004 if not a else -h-.0004))],1)
def expressions(H,v,L):
    """quatre expressions : yeux fermés, joie, effort, déception. Déplacements des points du maillage entier."""
    T=lambda n:H.target(n); D={}
    def add(o,n,w):
        for m in ([n[1:].replace('/','/l-',1),n[1:].replace('/','/r-',1)] if n[0]=='*' else [n]): i,d=T(m); o[i]+=np.stack([d[:,0],-d[:,2],d[:,1]],1)*.1*w
    Z=lambda:np.zeros_like(v); C=[np.array([s*L['exc'][0],L['exc'][1],L['exc'][2]]) for s in(1,-1)]; R=L['ray']; bd=np.zeros(len(v),bool); bd[list(H.group['body'])]=1
    N=vnormals(v,[f for f,g in zip(H.F,H.G) if g=='body'])
    def sortir(o,k):
        p=v+o
        for c in C: r=p-c; d=np.linalg.norm(r,axis=1); m=bd&(d<R*k)&(p[:,1]<c[1])&(np.linalg.norm(o,axis=1)>1e-5); p[m]=c+r[m]/d[m,None]*R*k
        return p-v
    # mâchoire : tout ce qui est sous la ligne des lèvres tourne autour des condyles
    x,y,z=v.T; m=L['mouth']; il,dl=T('mouth/mouth-lowerlip-height-incr'); iu,du=T('mouth/mouth-upperlip-height-incr'); low=np.zeros(len(v)); up=np.zeros(len(v)); low[il]=np.linalg.norm(dl,axis=1); up[iu]=np.linalg.norm(du,axis=1)
    pr=np.abs(x)<.032; zl=m[2]+np.abs(x)*0; j=sstep(zl+.0012,zl-.0012,z); lip=(low+up)>1e-3; j=np.where(lip,(low>up).astype(float),j); inn=bd&(y>m[1]+.004)&(np.abs(x)<.03)&(np.abs(z-m[2])<.03)&(y<m[1]+.075); j=np.where(inn&~lip,sstep(-.3,.3,N[:,2]),j)
    coin=sstep(.030,.024,np.abs(x)); ext=sstep(m[2]+.012,m[2]-.030,z); j=np.where(lip|inn,j*coin+ext*(1-coin),np.where(np.abs(z-m[2])<.012,j*coin+ext*(1-coin),ext))
    j=j*sstep(m[1]+.105,m[1]+.060,y)*sstep(m[2]-.105,m[2]-.055,z)*np.where(bd,1,0); j[list(H.group['helper-lower-teeth'])]=1; j[list(H.group['helper-tongue'])]=1
    A=adjacency(len(v),[f for f,g in zip(H.F,H.G) if g=='body']); coins=np.nonzero(bd&(np.abs(x)>.013)&(np.abs(x)<.06)&(np.abs(z-m[2])<.035)&(y<m[1]+.06))[0]
    for _ in range(14): k=j.copy(); k[coins]=[.35*j[i]+.65*j[A[i]].mean() for i in coins]; j=k
    piv=np.array([0,m[1]+.085,m[2]+.030])
    def jaw(a):
        r=v-piv; c,s=math.cos(a),math.sin(a); q=np.stack([r[:,0],r[:,1]*c-r[:,2]*s,r[:,1]*s+r[:,2]*c],1); return (q-r)*j[:,None]
    o=Z(); [add(o,'*eyes/eye-height%d-decr'%k,L.get('clin',1.9)) for k in(1,2,3)]; D['clin']=sortir(o,1.045)
    # le fond de la bouche recule derrière les dents
    im=np.array(Image.open(MH+'/mpfb_inside-mouth.jpg').convert('L')); h_,w_=im.shape; fond=np.zeros(len(v),bool)
    for f,ft,g in zip(H.F,H.FT,H.G):
        if g=='body':
            u=H.vt[ft]
            if (im[((1-u[:,1])*h_).astype(int).clip(0,h_-1),(u[:,0]*w_).astype(int).clip(0,w_-1)]>128).all(): fond[f]=True
    fond&=~lip
    def bouche(o,k): o[fond,1]+=.034*k; o[fond,0]+=x[fond]*.45*k; o[fond&(N[:,2]<0),2]+=.010*k; o[fond&(N[:,2]>0),2]-=.012*k
    o=jaw(math.radians(9)); add(o,'mouth/mouth-angles-up',.7); add(o,'mouth/mouth-scale-horiz-incr',.6); add(o,'*cheek/cheek-volume-incr',.45); add(o,'*cheek/cheek-trans-up',.5); add(o,'*eyes/eye-height1-decr',.35); add(o,'*eyes/eye-bag-incr',.5); add(o,'mouth/mouth-upperlip-height-decr',.35)
    bouche(o,1); o[list(H.group['helper-upper-teeth']),2]-=.0055; o[list(H.group['helper-lower-teeth']),2]-=.005; D['joie']=sortir(o,1.03)
    o=jaw(math.radians(5)); add(o,'mouth/mouth-scale-horiz-incr',.45); add(o,'eyebrows/eyebrows-trans-down',.7); add(o,'eyebrows/eyebrows-angle-down',.7); add(o,'*eyes/eye-height2-decr',.5); add(o,'*eyes/eye-bag-incr',.6); bouche(o,.7); D['effort']=sortir(o,1.03)
    o=jaw(math.radians(2)); add(o,'mouth/mouth-angles-down',.9); add(o,'eyebrows/eyebrows-angle-up',.9); add(o,'*eyes/eye-height2-decr',.7); add(o,'mouth/mouth-lowerlip-volume-incr',.2); bouche(o,.5); D['triste']=sortir(o,1.03)
    return D
T1,T2,T3,T4,T5=hx(218,174,150),hx(208,158,130),hx(188,136,104),hx(150,98,70),hx(98,62,46); H1,H2,H3,H4,H5=hx(28,22,20),hx(58,38,26),hx(96,66,40),hx(150,112,66),hx(130,128,126)
BR,VE,BL,GR,NO=('brown',(.19,.095,.042)),('green',(.17,.20,.10)),('blue',(.16,.27,.40)),('grey',(.24,.29,.32)),('brown',(.10,.050,.026))
VAR=[ # nom, peau, race, teint, cheveux, barbe, yeux, coiffure (forme, calvitie), sourcil, détails, réglages
 ('v0',[('clair1',1)],dict(caucasian=1),T2,H2,1,BR,'short02',1,{'nose/nose-hump-incr':.5,'chin/chin-width-incr':.4,'head/head-rectangular':.5},{}),
 ('v1',[('clair2',1)],dict(caucasian=1),T1,H4,2,BL,'short01',5,{'head/head-oval':.7,'nose/nose-point-up':.4,'*cheek/cheek-bones-incr':.6,'mouth/mouth-scale-horiz-incr':.3},{}),
 ('v2',[('clair1',.8),('sombre',.2)],dict(caucasian=.75,african=.25),T3,H1,3,NO,'short04',2,{'head/head-square':.6,'nose/nose-scale-horiz-incr':.4,'chin/chin-prominent-incr':.5},{}),
 ('v3',[('sombre',1)],dict(african=1),T5,H1,0,NO,'crepu',2,{'head/head-oval':.4,'mouth/mouth-lowerlip-volume-incr':.3},dict(vol=(.003,.0095,8),lev=.15,photo=1)),
 ('v4',[('clair1',.45),('sombre',.55)],dict(caucasian=.6,african=.4),T4,H1,1,NO,'crepu',2,{'head/head-diamond':.4,'nose/nose-flaring-incr':.3,'*cheek/cheek-volume-decr':.5},dict(vol=(.007,.031,11),lev=.15,photo=1)),
 ('v5',[('clair1',1)],dict(asian=.7,caucasian=.3),T2,H1,0,NO,'short02',1,{'head/head-round':.4,'nose/nose-hump-decr':.3},{}),
 ('v6',[('age1',1)],dict(caucasian=1),T2,H3,3,VE,'short01',4,{'head/head-triangular':.3,'nose/nose-curve-convex':.5,'forehead/forehead-trans-backward':.3,'*eyes/eye-bag-incr':.3},{}),
 ('v7',[('age2',1)],dict(caucasian=1),T1,H5,2,GR,'bald',4,{'head/head-fat-incr':.4,'nose/nose-volume-incr':.4,'head/head-age-incr':.7},dict(age=.35)),
 # v8 : sculpté à la main d'après l'intéressé, aucune photo de lui n'est utilisée
 ('v8',[('clair2',1)],dict(caucasian=1),hx(224,180,154),hx(101,75,51),4,('brownlight',(.21,.14,.07)),'short02',1,{'head/head-invertedtriangular':.35,'head/head-oval':.2,'head/head-fat-decr':.45,'head/head-scale-horiz-decr':.35,'*cheek/cheek-bones-incr':.3,'*cheek/cheek-volume-decr':.2,'*eyes/eye-trans-out':.25,'*eyes/eye-eyefold-down':.55,'*eyes/eye-height2-decr':.2,'*eyes/eye-scale-incr':.15,'eyebrows/eyebrows-trans-down':.45,
   'chin/chin-triangle':.3,'chin/chin-width-decr':.3,'chin/chin-height-decr':.25,'nose/nose-point-width-incr':.35,'nose/nose-volume-incr':.15,'nose/nose-width1-incr':.15,'mouth/mouth-lowerlip-volume-incr':.65,'mouth/mouth-upperlip-volume-incr':.4,'mouth/mouth-angles-up':.35,'mouth/mouth-scale-horiz-incr':.15},dict(weight=.46,grain=[(-.041,-.046,.0014,.8),(.043,-.047,.0009,.5)]))]
def boucles(p,T=512):
    """motif raccordable de petites boucles : opacité = hauteur du cheveu, clarté = relief"""
    K=2; r=np.random.default_rng(4); W_=T*K; h=np.zeros((W_,W_),np.float32)
    for niveau in range(14):
        im=Image.new('L',(W_,W_)); d=ImageDraw.Draw(im)
        for _ in range(190):
            x,y=r.random(2)*W_; R=r.uniform(7,15)*K; a0=r.uniform(0,6.3); n=26; P_=[(x+math.cos(a0+i*.42)*R*(1-.028*i)+i*.5,y+math.sin(a0+i*.42)*R*(1-.028*i)) for i in range(n)]
            for dx in(-W_,0,W_):
                for dy in(-W_,0,W_):
                    if -40*K<x+dx<W_+40*K and -40*K<y+dy<W_+40*K: d.line([(a+dx,b+dy) for a,b in P_],fill=255,width=3)
        m=np.asarray(im.filter(ImageFilter.GaussianBlur(1.1)),np.float32)/255; h=np.maximum(h,m*(niveau+1)/14)
    h=np.asarray(Image.fromarray((h*255).astype(np.uint8)).resize((T,T),Image.LANCZOS),np.float32)/255; l=(.25+.75*h)
    Image.merge('LA',[Image.fromarray((l*255).astype(np.uint8)),Image.fromarray((np.maximum(h,.02)*255).astype(np.uint8))]).convert('RGBA').save(p,quality=88,exact=True)
def normales(ob,N): ob.data.normals_split_custom_set_from_vertices([tuple(map(float,n)) for n in N])
def main():
    only=os.environ.get('TETES'); reset(); H=Human(); DE=arcades(H); W=collapse_weights(H); vm=H.build(muscle=.72,weight=.52); J0=skeleton(H,vm); up=np.array([0,0,LIFT]); J={b:(p[0]+up,p[1]+up) for b,p in J0.items()}; arm=make_armature(J)
    BI=lambda b:BONES.index(b); wd=lambda *b:sum(W[:,BI(x)] for x in b); v0=vm+up; x,z=v0[:,0],v0[:,2]; at={s:arm_t(J,v0,s) for s in 'lr'}; tt=np.where(x>0,at['l'],at['r']); armw=wd('upperarm_l','lowerarm_l','hand_l','upperarm_r','lowerarm_r','hand_r'); legw=wd('thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r')
    neck=(wd('head')+wd('neck_01'))>.12; fore=(armw>=.5)&(tt>.60); knee=(z<.66+LIFT)&(z>.44+LIFT)&(legw>.5); hands=wd('hand_l','hand_r')>.45; isl=islands(H)
    parts={'tete':[], 'limbs':[], 'hands':[]}; EY=('helper-l-eye','helper-r-eye'); TE=('helper-upper-teeth','helper-lower-teeth')
    for f,ft,g in zip(H.F,H.FT,H.G):
        a=lambda s:all(s[i] for i in f)
        if g in EY or g in TE or g=='body' and a(neck): k='tete'
        elif g!='body': continue
        elif a((fore&~hands)|knee): k='limbs'
        elif a(hands|((armw>=.5)&(tt>1.7))): k='hands'
        else: continue
        parts[k].append((f,ft,g,atlas(H.vt,ft,g,isl[ft[0]])))
    P=Peau(H,[f for k in parts for f in parts[k]]); print('atlas',P.ok.mean().round(3)); objs=[]; ao=[]; meta={}
    def piece(nm,faces,v,m):
        F=[f for f,_,_,_ in faces]; U=np.concatenate([a for *_,a in faces]); V,F,(w,ids)=compact(v,F,[W,np.arange(len(v))]); n=w.sum(1)<.5; w[n]=0; w[n,BI('head')]=1; return make_mesh(nm,V,F,uv=U,W=w,arm=arm,mats=[m]),ids
    for vi,(name,src,race,tone,hair,beard,iris,style,brow,det,opt) in enumerate(VAR):
        if only and name not in only.split(','): continue
        vv=H.build(race=race,muscle=.72,weight=opt.get('weight',.52),age=opt.get('age',0),details=det); hd=wd('head')+wd('neck_01'); d=J0['neck_01'][0]-skeleton(H,vv)['neck_01'][0]
        k=np.clip(hd,0,1)[:,None]; vf=vm*(1-k)+(vv+d)*k; g=np.zeros(len(vf),bool)
        for n in H.group:
            if n.startswith('helper') and any(q in n for q in('eye','teeth','tongue')): g[list(H.group[n])]=True
        vf[g]=(vv+d)[g]; E=[H.joint(vv+d,f'joint-{s}-eye') for s in 'lr']; el=vf[list(H.group['helper-l-eye'])]
        L=dict(ex=abs(E[0][0]),exc=E[0]+up,mouth=H.joint(vv+d,'joint-mouth')+up,style=style,ray=float(np.linalg.norm(el-E[0],axis=1).mean()),dent=float((vf+up)[list(H.group['helper-upper-teeth'])][:,1].min()),**{a:b for a,b in opt.items() if a in('grain','lev','clin','photo')})
        fw=vf[list(H.group['body'])]; fz=fw[(np.abs(fw[:,2]-E[0][2])<.03)&(np.abs(fw[:,0])<.09)&(fw[:,2]>1.5)]; L['eye']=np.array([0,fz[:,1].min()+.02,E[0][2]+LIFT]); 
        il,dl=H.target('mouth/mouth-lowerlip-height-incr'); iu,du=H.target('mouth/mouth-upperlip-height-incr'); c_=lambda I,D_:[i for i,t_ in zip(I,D_) if abs(vf[i,0])<.006 and np.linalg.norm(t_)>.25*np.linalg.norm(D_,axis=1).max()]
        lo,hi=vf[c_(il,dl)],vf[c_(iu,du)]; L['mouth']=np.array([0,min(lo[:,1].min(),hi[:,1].min()),(lo[:,2].mean()+hi[:,2].mean())/2+LIFT]); print(name,'bouche',(L['mouth']-L['eye']).round(4),'lèvres',lo[:,2].max().round(4),hi[:,2].min().round(4))
        placer_dents(DE,vf,L['mouth'][2]-LIFT); L['dent']=float(vf[DE['helper-upper-teeth'].ravel()][:,1].min())
        vp=vf+up; path=os.path.join(BLEND,f'peau_{name}.png'); Image.fromarray(peindre(P,vp,L,src,tone,hair,beard,iris,vi)).save(path)
        m=mat('skin_'+name,(1,1,1),.52); nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); nt.links.new(t.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color'])
        o,ids=piece('head_'+name,parts['tete'],vp,m); objs.append(o); ao.append([o]); X=expressions(H,vp,L); o.shape_key_add(name='Basis')
        for n in X:
            s=o.shape_key_add(name=n); s.data.foreach_set('co',(vp+X[n])[ids].astype(np.float32).ravel())
        if not objs[1:]:
            hv=curl_fingers(H,vf,J0,dict(l=.35,r=.35))+up; q,_=piece('limbs',parts['limbs'],hv,m); objs.append(q); ao.append([q]); q,_=piece('hands',parts['hands'],hv,m); objs.append(q); ao.append([q])
        # sourcils et cils : ils suivent les expressions
        HB=np.zeros(len(BONES)); HB[BI('head')]=1; VV=[];FF=[];UU=[];CC=[];K={n:[] for n in X}; nb=0
        for cell,nn in ((0,SRC[0]),(brow,SRC[brow])):
            V,F,U=ajuster(nn,vp); VV.append(V); FF+=[[i+nb for i in f] for f in F]; nb+=len(V); UU.append(np.stack([(U[:,0]+cell%3)/3,(U[:,1]+1-cell//3)/2],1)); CC.append(np.tile([0 if cell==0 else 1,1,1],(len(V),1)))
            for n in X: K[n].append(ajuster(nn,vp+X[n])[0])
        V=np.concatenate(VV); q=make_mesh('poil_'+name,V,FF,uv=np.concatenate(UU),W=np.tile(HB,(len(V),1)),arm=arm,mats=[mat('poil',(1,1,1),.8,double=True)],colors=np.concatenate(CC)); q.shape_key_add(name='Basis'); objs.append(q)
        for n in X: q.shape_key_add(name=n).data.foreach_set('co',np.concatenate(K[n]).astype(np.float32).ravel())
        if style!='bald':
            hc=L['eye']+[0,.085,.012]
            if style=='crepu':                        # couches fines percées de boucles : bord duveteux, volume réel
                q=vp-L['eye']; hm=np.clip(hairmask(vp,L,0,.030),0,1); ear=(np.abs(q[:,0])>.066)&(q[:,1]>.055)&(q[:,1]<.12)&(q[:,2]<.022); sel=np.zeros(len(vp),bool); sel[list(H.group['body'])]=1; sel&=(hairmask(vp,L,-.012)>.02)&(hd>.6)&~ear
                F0=[f for f,g_ in zip(H.F,H.G) if g_=='body' and all(sel[i] for i in f)]; V0,F0,(h0,)=compact(vp,F0,[hm]); c=make_mesh('c',V0,F0,colors=np.stack([h0]*3,1)); apply_mod(c,'DECIMATE',ratio=min(1,opt.get('tri',620)/(2*len(F0)))); me=c.data; V0=np.array([x.co for x in me.vertices]); h0=np.array([x.color[0] for x in me.color_attributes['Color'].data]); F0=[list(x.vertices) for x in me.polygons]; bpy.data.objects.remove(c)
                r=V0-hc; r/=np.linalg.norm(r,axis=1,keepdims=True); top=sstep(-.35,.75,r[:,2]); ep=opt['vol'][0]+(opt['vol'][1]-opt['vol'][0])*top; NC=opt['vol'][2]; VV=[];FF=[];CC=[]
                po=np.arccos(np.clip(r[:,2],-1,1)); az=np.arctan2(r[:,0],-r[:,1]); U0=np.stack([po*np.cos(az),po*np.sin(az)],1)*.95; UU=[]
                for l in range(NC): k_=.02+.98*l/(NC-1); VV.append(V0+r*(ep*h0*k_+.0012)[:,None]); FF+=[[i+l*len(V0) for i in f] for f in F0]; UU+=[U0[i]+l*.013 for f in F0 for i in f]; CC.append(np.stack([.16+.84*np.full(len(V0),k_)**1.3,np.full(len(V0),k_),h0],1))
                V,F,U,N,co_=np.concatenate(VV),FF,np.array(UU),np.tile(r,(NC,1)),np.concatenate(CC)
            else:
                V,F,U=ajuster(style,vp); N=vnormals(V,F); r=V-hc; r/=np.linalg.norm(r,axis=1,keepdims=True); V=V+r*.0028*sstep(.35,-.2,r[:,1])[:,None]; N=np.where((N*r).sum(1,keepdims=True)<0,-N,N)*.55+r*.45; N/=np.linalg.norm(N,axis=1,keepdims=True)
                R_=np.linalg.norm(V-hc,axis=1); oc=np.ones(len(V)); A_=(V-hc)/R_[:,None]                       # mèches du dessous plus sombres
                for i in range(len(V)): c=A_@A_[i]>.985; oc[i]=np.clip(1-(np.percentile(R_[c],90)-R_[i])/.022,.35,1)
                co_=np.stack([oc]*3,1)
            q=make_mesh('hair_'+name,V,F,uv=U,W=np.tile(HB,(len(V),1)),arm=arm,mats=[mat('hair_'+style,(1,1,1),.6,double=True)],colors=co_); normales(q,N); q['couches']=NC if style=='crepu' else 1; objs.append(q)
        meta[name]=dict(hair=hair,tone=tone,style=style,beard=beard); print(name,'ok')
    bake_ao(ao,rays=40,dist=.16,k=.80); lod=[]
    for o in objs:                                        # l'œil reçoit moins d'ombre que la peau autour
        if not o.name.startswith('head_'): continue
        me=o.data; uv=me.uv_layers[0].data; c=me.color_attributes['Color'].data
        for l in me.loops:
            if uv[l.index].uv.x>.535 and uv[l.index].uv.y>.66: q=c[l.vertex_index]; k=max(q.color[0],.0); q.color=(*[.50+.5*k]*3,1) if k<.499 or True else q.color

    for o in objs:
        n=o.copy(); n.data=o.data.copy(); n.name='lod'+o.name; bpy.context.collection.objects.link(n); lod.append(n)
        if n.data.shape_keys: n.shape_key_clear()
        crepu='crepu' in o.data.materials[0].name; n.data.materials.clear(); n.data.materials.append(mat('l_'+o.data.materials[0].name.split('_')[0],(1,1,1),.6)); bpy.context.view_layer.objects.active=n; bpy.ops.object.select_all(action='DESELECT'); n.select_set(True)
        if o.name.startswith('poil'): continue
        if crepu:                                         # de loin : une couche de boucles sur deux
            nf=len(n.data.polygons)//o['couches']; bm=bmesh.new(); bm.from_mesh(n.data); bmesh.ops.delete(bm,geom=[f for i,f in enumerate(bm.faces) if (i//nf)%2 and i//nf<o['couches']-1],context='FACES'); bm.to_mesh(n.data); bm.free(); continue
        md=n.modifiers.new('lod','DECIMATE'); md.ratio={'head':.18,'hair':.42,'hand':.12}.get(o.name[:4],.4); bpy.ops.object.modifier_move_to_index(modifier='lod',index=0); bpy.ops.object.modifier_apply(modifier='lod')
    export(os.path.join(OUT,'heads.glb'),[arm]+objs+lod,export_image_format='JPEG',export_jpeg_quality=88,export_vertex_color='ACTIVE',export_morph=True,export_morph_normal=True); import compact as CPT; CPT.alleger(os.path.join(OUT,'heads.glb'))
    for o in objs+lod: print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),end=' ; ')
    if not only: json.dump(meta,open(os.path.join(OUT,'heads.json'),'w'))
    os.makedirs(OUT+'/poil',exist_ok=True); boucles(OUT+'/poil/crepu.webp'); [shutil.copy(MH+f'/poil/{f}',OUT+f'/poil/{f}') for f in os.listdir(MH+'/poil') if f.endswith('.webp')]
if __name__=='__main__': main()
