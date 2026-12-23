"""Piste réglementaire (40 x 20 m, rayon 3 m, balustrade 1 m), cages, salle, tribunes, vestiaire, trophées, accessoires.
Cotes : règlement World Skate Rink Hockey 2027, titre « piste » art. 2-3. Repère : X longueur, Y largeur, Z haut."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from characters import Buf,cyl,rbox,loft
L,Wd,RC,HB=40.,20.,3.,1.; GOAL_X=L/2-3.0          # ligne de but à 3,00 m du fond (2,70–3,30 admis)
class G:
    """groupe : maillage multi-matériaux avec UV"""
    def __init__(s,name): s.n=name;s.V=[];s.F=[];s.U=[];s.M=[];s.mats=[];s.o=0
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def add(s,V,F,m,uv=None):
        V=np.asarray(V,float); s.V.append(V); k=s.mi(m)
        for f in F:
            s.F.append([i+s.o for i in f]); s.M.append(k)
            if uv is not None: s.U+=[tuple(uv[i]) for i in f]
            else:
                n=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]); a=np.abs(n).argmax(); ax=[(1,2),(0,2),(0,1)][a]; s.U+=[(V[i][ax[0]]*.5,V[i][ax[1]]*.5) for i in f]
        s.o+=len(V)
    def box(s,c,size,m,R=np.eye(3)):
        c=np.array(c,float); h=np.array(size,float)/2; V=np.array([[x,y,z] for z in(-1,1) for y in(-1,1) for x in(-1,1)])*h@np.asarray(R).T+c
        F=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
        for f in F: s.add(V[list(f)],[[0,1,2,3]],m)
    def tube(s,P,r,m,n=8,closed=False):
        P=[np.array(p,float) for p in P]; rings=[]; N=len(P)
        for i in range(N):
            a=P[(i-1)%N] if closed or i>0 else P[i]; b=P[(i+1)%N] if closed or i<N-1 else P[i]; d=b-a; d/=np.linalg.norm(d); u=np.cross(d,[0,0,1] if abs(d[2])<.95 else [1,0,0]); u/=np.linalg.norm(u); w=np.cross(d,u); an=np.arange(n)*2*math.pi/n; rings.append(P[i]+r*(np.cos(an)[:,None]*u+np.sin(an)[:,None]*w))
        V=np.concatenate(rings); F=[]
        for i in range(N if closed else N-1):
            for j in range(n): F.append([i*n+j,i*n+(j+1)%n,((i+1)%N)*n+(j+1)%n,((i+1)%N)*n+j])
        if not closed: F+= [list(range(n))[::-1],[ (N-1)*n+j for j in range(n)]]
        s.add(V,F,m)
    def make(s,smooth=False,auto=True):
        o=make_mesh(s.n,np.concatenate(s.V),s.F,uv=s.U,mats=s.mats,fmat=s.M,smooth=smooth); return o
def perimeter(off=0,n=10):
    """contour arrondi de la piste, décalé de off vers l'extérieur ; renvoie points + abscisse curviligne"""
    P=[]; a,b=L/2-RC,Wd/2-RC; r=RC+off
    for cx,cy,s in [(a,b,0),(-a,b,90),(-a,-b,180),(a,-b,270)]:
        for k in range(n+1): t=math.radians(s+90*k/n); P.append((cx+r*math.cos(t),cy+r*math.sin(t)))
    return np.array(P)
def boards():
    g=G('boards'); lo,ad,rail=mat('board_base',(.10,.11,.13),.5),mat('board_ads',(1,1,1),.35),mat('board_rail',(.85,.86,.88),.35); out=mat('board_out',(.16,.17,.2),.6)
    I=perimeter(0); O=perimeter(.06); n=len(I); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.roll(I,-1,0)-I,axis=1))]); T=s[-1]
    def strip(A,z0,B_,z1,m,inward=True):
        for i in range(n):
            j=(i+1)%n; V=[(*A[i],z0),(*A[j],z0),(*B_[j],z1),(*B_[i],z1)]; uv=[(s[i]/T,0),(s[i+1]/T,0),(s[i+1]/T,1),(s[i]/T,1)]; g.add(V,[[0,1,2,3] if not inward else [3,2,1,0]],m,uv)
    strip(I,0,I,.20,lo); strip(I,.20,I,.94,ad); I2=perimeter(-.015); O2=perimeter(.075); strip(I2,.94,I2,1.0,rail); strip(I2,1.0,O2,1.0,rail); strip(O,0,O,.94,out,False); strip(O2,.94,O2,1.0,rail,False); strip(I2,.94,I,.94,rail,False)
    return g.make()
def goal():
    """cage d'après photo : tubes orange à angles coupés, semelle blanche, plat blanc au sol, filets drapés et enroulés sur la barre"""
    g=G('goal'); red=mat('goal_front',(1.0,.17,.012),.28); wh=mat('goal_rear',(.50,.51,.53),.42); net=mat('net',(1,1,1),.9,double=True); r=.0375; w=.85+r; h=1.05+r; c=.030
    # repère but : ligne de but en x=0, la cage s'ouvre vers +X, fond vers -X
    g.tube([(0,-w,0),(0,-w,h-c*2),(0,-w,h-c),(0,-w+c,h),(0,-w+c*2,h),(0,w-c*2,h),(0,w-c,h),(0,w,h-c),(0,w,h-c*2),(0,w,0)],r,red,20)
    arc=[(-math.cos(t)*.90-.02,math.sin(t)*w,.030) for t in np.linspace(-math.pi/2,math.pi/2,33)]; g.tube(arc,.030,wh,12)
    for s_ in (-1,1): g.tube([(0,s_*w,.034),(-.035,s_*w,.034),(-.062,s_*w,.034),(-.064,s_*w,.034)],.0365,red,14)      # manchon orange au pied du poteau
    y0,y1=-w+.03,w-.03; P=[(-.055,y0),(-.055,y1),(-.185,y1-.05),(-.185,y0+.17)]; top_=[(x,y,.010) for x,y in P]; g.add(top_,[[0,1,2,3]],wh)
    for a,b in zip(top_,top_[1:]+top_[:1]): g.add([(a[0],a[1],0),(b[0],b[1],0),b,a],[[0,1,2,3],[3,2,1,0]],wh)
    dp=.40; ht=h-.012; g.tube([(0,-w,ht),(-dp,-w,ht)],.010,wh,8); g.tube([(0,w,ht),(-dp,w,ht)],.010,wh,8); top=[(-dp-math.cos(t)*.25,math.sin(t)*w,ht) for t in np.linspace(-math.pi/2,math.pi/2,33)]; g.tube(top,.010,wh,8); g.tube([(0,0,ht),(-.65,0,ht)],.010,wh,8)
    # filets : mailles 3,3 cm, UV en mètres/0.4 (texture = 12 mailles)
    k=1/.4; rn=np.random.default_rng(5); ph=rn.random((6,3))*6.28
    wob=lambda a,b:sum(np.sin(a*(7+4*q)+b*(5+3*q)+ph[q,0])*.5**q for q in range(4))
    def sheet(fn,nu,nv,uvf,o=g):
        V=[];U=[]
        for j in range(nv+1):
            for i in range(nu+1): u,v=i/nu,j/nv; V.append(fn(u,v)); U.append(uvf(u,v))
        o.add(V,[[j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i] for j in range(nv) for i in range(nu)],net,U)
    at=lambda A,u:(lambda f:np.array(A[int(f)])*(1-f+int(f))+np.array(A[min(int(f)+1,len(A)-1)])*(f-int(f)))(u*(len(A)-1))
    # fond et côtés : tendu en haut, mou au milieu, plis verticaux
    def back(u,v):
        a,b=at(arc,u),at(top,u); p=a*(1-v)+b*v; n_=np.array([math.cos((u-.5)*math.pi),-math.sin((u-.5)*math.pi),0]); s_=math.sin(math.pi*v); return p+n_*(.055*s_+.016*s_*wob(u*2.4,v*.8))
    warp=lambda u,v,a:(a*wob(u*2,v*2+1),a*wob(u*2+3,v*2))
    sheet(back,44,12,lambda u,v:((u*2.75+warp(u,v,.007)[0])*k,(v*1.10+warp(u,v,.007)[1])*k))
    for s_ in (-1,1):                                                                        # joues : du poteau à l'arceau
        def cheek(u,v): x=-(.02+.38*u) if v>.5 else -(.02+.38*u); return np.array([x,s_*(w-.004+.012*math.sin(math.pi*v)*math.sin(math.pi*u)*(1+.6*wob(u,v))),.045+(ht-.045)*v])
        sheet(cheek,6,10,lambda u,v:((u*.40+warp(u,v,.004)[0])*k,(v*1.05+warp(u+2,v,.004)[1])*k))
    def roof(u,v): y=(u*2-1)*w; e=at(top,u); return np.array([e[0]*v,y,ht+.012-.040*math.sin(math.pi*v)*(.6+.4*abs(math.sin(u*math.pi*2)))+.006*wob(u*3,v)])
    sheet(roof,28,6,lambda u,v:((u*1.77+warp(u,v,.006)[0])*k,v*.6*k))
    # filet enroulé sur la barre, bord irrégulier, avec les plis qui pendent
    ya,yb=-.66,.50
    def wrapn(u,v): y=ya+(yb-ya)*u+.018*wob(u*3,v*2)*(abs(u-.5)>.3); a=-1.7+4.4*v; rr=r+.0065+.0045*max(0,wob(u*9,v*2))+.006*math.exp(-((u-.08)/.05)**2)+.006*math.exp(-((u-.93)/.05)**2); return np.array([math.cos(a)*rr,y,h+math.sin(a)*rr])
    sheet(wrapn,40,12,lambda u,v:((u*1.55+warp(u,v,.03)[0])*k,v*.30*k))
    def swag(u,v): y=ya+.02+(yb+.28-ya)*u; d=.055+.105*abs(math.sin(u*math.pi*2.5+.25))**.8*(1-.35*u); return np.array([-.012-.030*v+.012*wob(u*8,v*2),y+.02*wob(u*4,v),h-.030-d*v])
    sheet(swag,44,4,lambda u,v:((u*1.95+warp(u,v,.03)[0])*k,v*.16*k))
    o=g.make(True)
    q=G('goal_inner')                                                                        # filet intérieur suspendu à 40 cm, froncé au milieu par son cordon
    ga=lambda y,v:math.exp(-((y+.05)/.20)**2)*(.35+.65*math.sin(math.pi*v)**2)
    def inner(u,v): y=-.86+1.72*u; f=ga(y,v); return np.array([-.40-.035*f*math.cos(y*46)-.020*math.sin(math.pi*v)*wob(u*2,v)-.030*(1-v)*math.sin(math.pi*u),y-.055*math.sin(math.pi*v)*math.copysign(f,y+.05)*(abs(y+.05)>.002),.012+(h-.02)*v])
    sheet(inner,56,12,lambda u,v:((u*1.95+warp(u,v,.008)[0])*k,(v*1.12-.13*ga(-.86+1.72*u,v)+warp(u,v,.008)[1])*k),q)
    cd=[inner(.471+.006*math.sin(t*9),t)+np.array([.012,0,0]) for t in np.linspace(.03,.98,18)]; q.tube(cd,.0042,wh,6)
    return [o,q.make(True)]
SEATS=[]
def stand(g,cx,cy,ang,width,rows,z0=.55,depth=.82,rise=.40,aisles=2,conc=None,riser=None):
    """tribune : gradins béton, escaliers, garde-corps ; sièges placés par instance dans le moteur"""
    R=Rot(ang); P=lambda x,y,z:R@np.array([x,y,z])+np.array([cx,cy,0]); aw=1.2; seg=width/(aisles+1)
    for r in range(rows):
        y=r*depth; z=z0+r*rise; g.box(P(0,y+depth/2,z/2),(width,depth,z),conc,R); g.box(P(0,y-.005+.01,z-.05),(width,.03,.06),riser,R)
        n=int(width/.52)
        for i in range(n):
            x=-width/2+(i+.5)*width/n
            if any(abs(x-(-width/2+seg*(a+1)))<aw/2 for a in range(aisles)): continue
            p=P(x,y+.50,z); SEATS.append([round(float(p[0]),2),round(float(p[1]),2),round(float(p[2]),2),round(ang,1)])
        for a in range(aisles): x=-width/2+seg*(a+1); g.box(P(x,y+.2,z+rise*.25),(aw,.4,rise*.5),riser,R)
    rl=mat('steel',(.6,.62,.65),.3,.9)
    for zz in (.55,1.0): g.tube([P(-width/2,-.02,z0+zz),P(width/2,-.02,z0+zz)],.02,rl,6)
    for i in range(int(width/2.5)+1): x=-width/2+i*width/int(width/2.5); g.tube([P(x,-.02,z0),P(x,-.02,z0+1.0)],.02,rl,6)
def Rot(a): t=math.radians(a); return np.array([[math.cos(t),-math.sin(t),0],[math.sin(t),math.cos(t),0],[0,0,1]])
def common_rink(objs):
    f=G('floor'); P=perimeter(0,16); c=np.zeros((1,3)); V=np.concatenate([c,np.c_[P,np.zeros(len(P))]]); n=len(P); f.add(V,[[0,i+1,(i+1)%n+1] for i in range(n)],mat('floor',(.72,.5,.3),.25),[(x/L+.5,y/Wd+.5) for x,y,_ in V]); objs.append(f.make())
    objs.append(boards()); a=goal(); objs+=a
    # bancs + table officielle (même côté : +Y = côté tribune présidentielle)
    b=G('benches'); pl=mat('bench_plastic',(.08,.10,.16),.45); st=mat('steel'); wd=mat('wood',(.55,.36,.2),.5); glass=mat('plexi',(.75,.85,.95),.08,alpha=.18,double=True)
    for sx in (-1,1):
        x=sx*7.2; b.box((x,11.75,.42),(7.2,.42,.06),wd); b.box((x,12.02,.80),(7.2,.05,.45),pl)
        for i in range(5): b.box((x-3.2+i*1.6,11.8,.2),(.06,.4,.4),st)
        b.box((x,12.15,1.05),(7.6,.04,2.1),glass); b.box((x,11.70,2.12),(7.6,.95,.05),glass)
        for q in (-3.8,3.8): b.box((x+q,11.70,1.05),(.05,.95,2.1),st)
    b.box((0,11.35,.74),(4.6,.8,.05),wd); b.box((0,10.96,.37),(4.6,.04,.74),pl)
    for i in (-1.6,-.6,.6,1.6): b.box((i,12.0,.46),(.45,.45,.05),pl); b.box((i,12.22,.75),(.45,.05,.55),pl); b.box((i,12.0,.22),(.05,.05,.44),st)
    for i in (-1.2,0,1.2): b.box((i,11.45,.90),(.42,.03,.27),pl)
    objs.append(b.make())
    nt=G('safety_net'); nm=mat('net_big',(1,1,1),.9,double=True)               # filets de protection 4 m derrière les buts
    for sx in (-1,1):
        P=perimeter(.03); P=P[(P[:,0]*sx>L/2-RC-.01)]; an=np.arctan2(P[:,1],1); P=P[np.argsort(P[:,1])]
        for a,b_ in zip(P[:-1],P[1:]): d=np.linalg.norm(b_-a); u0=a[1]; nt.add([(*a,1.0),(*b_,1.0),(*b_,4.0),(*a,4.0)],[[0,1,2,3]],nm,[(a[1]/.8,0),(b_[1]/.8,0),(b_[1]/.8,3/.8),(a[1]/.8,3/.8)])
        for p in P[::5]: nt.tube([(*p,1.0),(*p,4.0)],.03,st,6)
    objs.append(nt.make())
def truss(g,x0,x1,y,z,h,m,step=1.6):
    n=int(abs(x1-x0)/step); xs=np.linspace(x0,x1,n+1); f=(lambda a,b:(a,y,b)) ; g.tube([f(x0,z),f(x1,z)],.06,m,5); g.tube([f(x0,z+h),f(x1,z+h)],.06,m,5)
    for i in range(n): g.tube([f(xs[i],z+(h if i%2 else 0)),f(xs[i+1],z+(0 if i%2 else h))],.035,m,4)
def arena(kind):
    global SEATS; SEATS=[]; reset(); objs=[]; common_rink(objs); big=kind=='palais'
    conc=mat('concrete',(.30,.31,.34) if big else (.55,.54,.52),.85); ris=mat('nosing',(.75,.65,.1),.6); wall=mat('wall',(.10,.11,.15) if big else (.80,.79,.74),.9); wall2=mat('wall2',(.05,.10,.28) if big else (.10,.28,.50),.7); fl=mat('outer_floor',(.18,.19,.22) if big else (.35,.37,.40),.7); steel=mat('steel'); dark=mat('roof',(.045,.05,.06) if big else (.62,.63,.65),.9); lamp=mat('lamp',(1,1,1),.5,emit=(1,.97,.9),strength=6)
    g=G('stands'); hx,hy,H=(33,25.5,15) if big else (27,18.5,8.6)
    if big:
        stand(g,0,-12.2,180,40,13,aisles=3,conc=conc,riser=ris); stand(g,0,14.4,0,40,11,z0=1.6,aisles=3,conc=conc,riser=ris); stand(g,22.6,0,-90,19,9,aisles=1,conc=conc,riser=ris); stand(g,-22.6,0,90,19,9,aisles=1,conc=conc,riser=ris)
        g.box((0,14.25,.8),(40,.2,1.6),wall2)
    else: stand(g,0,-11.6,180,34,6,z0=.45,aisles=2,conc=conc,riser=ris); stand(g,0,14.0,0,22,3,z0=.45,aisles=1,conc=conc,riser=ris)
    objs.append(g.make())
    s=G('shell')
    s.add([(-hx,-hy,-.01),(hx,-hy,-.01),(hx,hy,-.01),(-hx,hy,-.01)],[[0,1,2,3]],fl)
    for (x0,y0,x1,y1) in [(-hx,-hy,-hx,hy),(-hx,hy,hx,hy),(hx,hy,hx,-hy),(hx,-hy,-hx,-hy)]:
        h1=2.4; s.add([(x0,y0,0),(x1,y1,0),(x1,y1,h1),(x0,y0,h1)],[[0,1,2,3]],wall2); s.add([(x0,y0,h1),(x1,y1,h1),(x1,y1,H),(x0,y0,H)],[[0,1,2,3]],wall)
    s.add([(-hx,-hy,H),(-hx,hy,H),(hx,hy,H),(hx,-hy,H)],[[0,1,2,3]],dark)
    # portes / vomitoires / fenêtres
    door=mat('door',(.35,.06,.06),.5); win=mat('window',(.5,.65,.8),.1,emit=(.55,.75,1),strength=1.2)
    for sx in (-1,1):
        for y in (-hy+3,hy-3): s.box((sx*(hx-.05),y,1.1),(.12,2.2,2.2),door)
        if not big:
            for i in range(9): s.box((-hx+4+i*5.7,sx*(hy-.05),H-1.4),(3.6,.1,1.5),win)
    objs.append(s.make())
    t=G('roof_truss'); zt=H-2.2 if big else H-1.3; hh=1.4 if big else .8
    for y in np.linspace(-hy+3,hy-3,7 if big else 5): truss(t,-hx,hx,y,zt,hh,steel,1.8)
    for x in np.linspace(-hx+4,hx-4,7): t.tube([(x,-hy,zt+hh),(x,hy,zt+hh)],.05,steel,5)
    LP=[]
    for x in np.linspace(-17,17,6):
        for y in (-7.5,0,7.5) if not big else (-9.5,-4,4,9.5): t.box((x,y,zt-.10),(1.5,.55,.10),steel); t.box((x,y,zt-.16),(1.35,.42,.03),lamp); LP.append([float(x),float(y),float(zt-.2)])
    if big:                                                                    # gaines, cube vidéo, bannières
        for y in (-15,15): t.tube([(-hx+1,y,zt+.2),(hx-1,y,zt+.2)],.45,mat('duct',(.45,.47,.5),.4,.7),12)
    objs.append(t.make())
    v=G('screens'); scr=mat('screen',(1,1,1),.4); fr=mat('screen_frame',(.03,.03,.035),.5)
    if big:
        zc=8.6
        for a in (0,90,180,270):
            R=Rot(a); w=3.9; p=[R@np.array(q) for q in [(-w/2,-1.98,-1.1),(w/2,-1.98,-1.1),(w/2,-1.98,1.1),(-w/2,-1.98,1.1)]]; v.add([q+[0,0,zc] for q in p],[[0,1,2,3]],scr,[(0,0),(1,0),(1,1),(0,1)])
        v.box((0,0,zc),(3.92,3.92,2.5),fr); 
        for x in (-1.5,1.5):
            for y in (-1.5,1.5): v.tube([(x,y,zc+1.2),(x,y,zt)],.03,steel,5)
    else:
        for sx in (-1,1): 
            x=sx*(hx-.12); p=[(x,sx*2.6,4.2),(x,-sx*2.6,4.2),(x,-sx*2.6,7.0),(x,sx*2.6,7.0)]; v.add(p,[[0,1,2,3]],scr,[(0,0),(1,0),(1,1),(0,1)]); v.box((x+sx*.08,0,5.6),(.12,5.5,3.1),fr)
    objs.append(v.make())
    bn=G('banners'); bm=mat('banner',(1,1,1),.8,double=True)
    for i in range(8 if big else 5): x=(i-(3.5 if big else 2))*(6 if big else 8); y=hy-.3; z=H-1.0 if big else H-.6; bn.add([(x-1.1,y,z-3.0),(x+1.1,y,z-3.0),(x+1.1,y,z),(x-1.1,y,z)],[[0,1,2,3]],bm,[(i/8,0),((i+1)/8,0),((i+1)/8,1),(i/8,1)])
    objs.append(bn.make())
    json.dump(dict(seats=SEATS,lamps=LP,roof=H,half=[hx,hy]),open(os.path.join(OUT,f'arena_{kind}.json'),'w'),separators=(',',':'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND,f'arena_{kind}.blend')); export(os.path.join(OUT,f'arena_{kind}.glb'),objs); print(kind,len(SEATS),'sièges',sum(len(p.vertices)-2 for o in objs for p in o.data.polygons),'tris')
def lathe(prof,n=36):
    rings=[np.stack([r*np.cos(np.arange(n)*2*math.pi/n),r*np.sin(np.arange(n)*2*math.pi/n),np.full(n,z)],1) for r,z in prof]; return loft(rings)
def props():
    reset(); objs=[]; M=lambda n:mat(n)
    # crosse : manche + lame courbe bois ; repère os « stick » : Y manche (haut->bas), Z pointe de lame
    # section plate en bois (manche 3,3 cm, lame 5 cm), grande lame arrondie ; UV : u le long de la crosse, une demi-image par face
    wood=mat('stick_wood',(.80,.60,.38),.42)
    def stick(name,gk=False):
        g=G(name); w=.0110; nr=16; an=(np.arange(nr)+.5)*2*math.pi/nr; sg=lambda q:np.sign(q)*np.abs(q)**.45; Y0,R_=.775,.160
        P=[(y,0) for y in np.linspace(0,Y0,10)]+[(Y0+R_*math.sin(a),R_*(1-math.cos(a))) for a in np.linspace(0,1.74,19)[1:]]
        P=np.array(P); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); S/=S[-1]; rings=[]; big=.034 if gk else .025
        for i,(p,t) in enumerate(zip(P,T)):
            k=min(1,max(0,(p[0]-.55)/(Y0-.55))) if i<10 else 1; k=k*k*(3-2*k); hh=.0150+.0015*min(1,p[0]/.5)+(big-.0165)*k; n_=np.array([-t[1],t[0]]); c=1-.16*max(0,(i-25)/2)
            rings.append(np.stack([w*(1-.12*k)*sg(np.cos(an)),p[0]+n_[0]*hh*c*sg(np.sin(an)),p[1]+n_[1]*hh*c*sg(np.sin(an))],1))
        V,F=loft(rings); vv=np.sign(np.sin(an))*np.abs(np.sin(an))**.45
        for f in F:
            f=list(f); X=V[f][:,0].mean(); side=X>0; uv=[]
            for q in f:
                r,j=divmod(q,nr) if q<nr*len(P) else (0 if V[q][1]<.4 else len(P)-1,0); v=.5+.42*(vv[j] if q<nr*len(P) else 0); u=S[r]
                uv.append((u,.5+.5*v) if side else (1-u,.5*v))
            g.add(V[f],[list(range(len(f)))],wood,uv)
        o=g.make(); apply_weld(o); return o
    objs+= [stick('stick'),stick('stick_gk',True)]
    b=bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=16,radius=.036); o=bpy.context.object; o.name='ball'; o.data.materials.append(mat('ball',(.02,.02,.022),.5)); [setattr(p,'use_smooth',True) for p in o.data.polygons]; objs.append(o)
    g=G('seat'); s=mat('seat_plastic',(1,1,1),.5); g.box((0,0,.40),(.44,.40,.04),s); g.box((0,.20,.62),(.44,.04,.40),s,Rot(0)@rotm([1,0,0],-.18)); g.box((0,.05,.19),(.06,.30,.38),mat('seat_leg',(.2,.2,.22),.5)); objs.append(g.make())
    g=G('card'); g.box((0,0,.05),(.07,.002,.10),mat('card',(.1,.3,1),.5)); objs.append(g.make())
    gold,silv,base=mat('gold',(1,.70,.25),.18,1),mat('silver',(.9,.91,.94),.16,1),mat('plinth',(.03,.03,.035),.25)
    g=G('trophy_league'); V,F=lathe([(.001,.0),(.11,0),(.11,.02),(.10,.09),(.045,.10),(.03,.13),(.022,.20),(.03,.24),(.075,.29),(.115,.38),(.125,.47),(.13,.50),(.122,.50),(.105,.40),(.06,.31),(.001,.29)]); 
    for f in F: g.add(V[f],[list(range(len(f)))],base if V[f][:,2].max()<=.0901 else silv)
    for sx in (-1,1): g.tube([(sx*(.118+.075*math.sin(t)),0,.46-.15*t/math.pi*1.0) for t in np.linspace(0,math.pi,12)],.008,silv,8)
    o=g.make(True); apply_weld(o); objs.append(o)
    g=G('trophy_cup'); V,F=lathe([(.001,0),(.10,0),(.10,.06),(.05,.07),(.028,.10),(.02,.22),(.035,.26),(.06,.30),(.085,.42),(.10,.56),(.093,.56),(.05,.32),(.001,.30)]); 
    for f in F: g.add(V[f],[list(range(len(f)))],base if V[f][:,2].max()<=.0601 else gold)
    o=g.make(True); apply_weld(o); objs.append(o)
    g=G('trophy_world')
    V,F=lathe([(.001,0),(.13,0),(.13,.05),(.12,.09),(.06,.10),(.045,.13),(.001,.13)]); [g.add(V[f],[list(range(len(f)))],base if V[f][:,2].max()<=.0901 else gold) for f in F]
    for k in range(3):
        P=[((.035+.05*math.sin(t*math.pi))*math.cos(k*2.094+t*2.6),(.035+.05*math.sin(t*math.pi))*math.sin(k*2.094+t*2.6),.12+.30*t) for t in np.linspace(0,1,16)]; g.tube(P,.012,gold,10)
    V,F=lathe([(.09*math.sin(t)+1e-3,.48-.09*math.cos(t)) for t in np.linspace(0,math.pi,18)]); [g.add(V[f],[list(range(len(f)))],gold) for f in F]
    for t in (0,60,120): R=Rot(t); g.tube([R@np.array([.092*math.cos(a),0,.092*math.sin(a)])+[0,0,.48] for a in np.linspace(0,2*math.pi,29)[:-1]],.004,silv,6,True)
    o=g.make(True); apply_weld(o); objs.append(o)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND,'props.blend')); export(os.path.join(OUT,'props.glb'),objs)
def apply_weld(o):
    bpy.context.view_layer.objects.active=o; m=o.modifiers.new('w','WELD'); m.merge_threshold=1e-5; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.modifier_apply(modifier='w'); o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool)); o.data.set_sharp_from_angle(angle=.7)
def locker():
    reset(); g=G('locker_room'); w1=mat('lk_wall',(.055,.07,.11),.8); fl=mat('lk_floor',(.10,.105,.12),.28); wd=mat('lk_wood',(.42,.27,.15),.45); st=mat('steel',(.6,.62,.65),.3,.9); acc=mat('lk_accent',(.0,.55,.9),.4,emit=(0,.5,1),strength=3); dk=mat('lk_dark',(.03,.032,.04),.6); sh=mat('lk_shirt',(1,1,1),.8,double=True); lt=mat('lamp',(1,1,1),.5,emit=(1,.97,.9),strength=6)
    X,Y,Z=5.2,4.2,3.0
    g.add([(-X,-Y,0),(X,-Y,0),(X,Y,0),(-X,Y,0)],[[0,1,2,3]],fl); g.add([(-X,-Y,Z),(-X,Y,Z),(X,Y,Z),(X,-Y,Z)],[[0,1,2,3]],dk)
    for a,b_ in [((-X,-Y),(-X,Y)),((-X,Y),(X,Y)),((X,Y),(X,-Y))]: g.add([(*a,0),(*b_,0),(*b_,Z),(*a,Z)],[[0,1,2,3]],w1)
    def cubby(c,ang,i):
        R=Rot(ang); P=lambda x,y,z:R@np.array([x,y,z])+np.array([*c,0]); b=lambda p,s,m:g.box(P(*p),s,m,R)
        b((0,-.02,1.15),(.98,.04,2.3),wd); b((-.49,-.30,1.15),(.03,.60,2.3),wd); b((.49,-.30,1.15),(.03,.60,2.3),wd); b((0,-.30,2.28),(1.0,.6,.04),wd); b((0,-.30,1.92),(.95,.56,.03),wd); b((0,-.38,.44),(.98,.72,.06),wd); b((0,-.34,.20),(.95,.60,.38),dk); b((0,-.605,2.28),(.98,.012,.025),acc)
        g.tube([P(-.45,-.28,1.80),P(.45,-.28,1.80)],.012,st,6)
        V=[(-.21,-.30,1.72),(.21,-.30,1.72),(.23,-.30,1.05),(-.23,-.30,1.05),(-.36,-.29,1.50),(.36,-.29,1.50),(-.24,-.30,1.42),(.24,-.30,1.42)]; V=[P(*q) for q in V]; g.add(V,[[3,2,7,6],[6,7,1,0],[0,4,6],[1,7,5]],sh,[(.25,1),(.75,1),(.8,0),(.2,0),(0,.7),(1,.7),(.2,.55),(.8,.55)])
        for q in (-.12,.12): V2,F2=rbox(P(q,-.35,.52),(.10,.28,.12),R,.5,2); g.add(V2,F2,dk)
        for q in (-.17,-.07,.07,.17):
            for y in (-.44,-.26): V2,F2=cyl(P(q-.02,y,.49),P(q+.02,y,.49),.028,n=10); g.add(V2,F2,st)
    for i in range(8): cubby((-3.85+i*1.1,Y-.03),0,i)
    for i in range(5): cubby((X-.03,Y-1.6-i*1.1),-90,i)
    for i in range(5): cubby((-X+.03,Y-1.6-i*1.1),90,i)
    g.box((0,.0,Z-.03),(4.2,.12,.03),lt); g.box((0,-2.2,Z-.03),(4.2,.12,.03),lt); g.box((0,2.2,Z-.03),(4.2,.12,.03),lt)
    bpy.context.view_layer.update(); o=g.make(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND,'locker.blend')); export(os.path.join(OUT,'locker.glb'),[o])
def crowd():
    """spectateurs légers : même topologie, 3 poses (assis, debout, bras levés) en morph targets"""
    import animations as A; from characters import shell_from_body
    reset(); H=Human(); W=collapse_weights(H); v=H.build(muscle=.5,weight=.6); J0=skeleton(H,v); v=curl_fingers(H,v,J0,dict(l=.5,r=.5)); v[:,2]+=A.LIFT; fF=[f for f,g in zip(H.F,H.G) if g=='body']; z=v[:,2]-A.LIFT
    wd=lambda *b:sum(W[:,BONES.index(x)] for x in b); head=wd('head')>.5; hand=wd('hand_l','hand_r')>.5; N=vnormals(v,fF); v=v+N*np.where(head|hand,0,.016)[:,None]; q=v-np.array([0,-.12,1.665+A.LIFT]); hair=head&((q[:,2]>.065)|((q[:,1]>.09)&(q[:,2]>-.05))); v=v+N*np.where(hair,.014,0)[:,None]
    C=np.zeros((len(v),3)); C[:]=(1,0,0); C[(z<.95)&(wd('upperarm_l','lowerarm_l','upperarm_r','lowerarm_r','hand_l','hand_r')<.4)]=(0,1,0); C[head|hand|(wd('neck_01')>.6)]=(0,0,1); C[hair]=(0,0,0); C[z<.07]=(0,0,0)
    V,F,(w,c)=compact(v,fF,[W,C]); o=make_mesh('spectator',V,F,colors=c); set_weights(o,w)
    # vers couleurs dures : décimation planaire
    bpy.context.view_layer.objects.active=o; o.select_set(True); m=o.modifiers.new('d','DECIMATE'); m.ratio=430/sum(len(f)-2 for f in F); bpy.ops.object.modifier_apply(modifier='d')
    me=o.data; n=len(me.vertices); base=np.empty(n*3,np.float32); me.vertices.foreach_get('co',base); base=base.reshape(-1,3); w=np.zeros((n,len(BONES)))
    for i,vv in enumerate(me.vertices):
        for g in vv.groups: w[i,BONES.index(o.vertex_groups[g.group].name)]=g.weight
    w/=w.sum(1,keepdims=True)
    def posed(p):
        R,X=A.solve(p); out=np.zeros_like(base)
        for j,b in enumerate(BONES):
            if b in('stick',): continue
            r0=A.SK[b][0] if b in A.SK else np.zeros(3); out+=w[:,j:j+1]*((base-r0)@R[b].T+X[b])
        return out
    sit=posed(A.CL['sit'][0](0)); up=posed(A.CL['bench_cheer'][0](.5)); st=posed(A.Rf(hl=(.36,.05,1.15),hr=(.36,-.05,1.15)))
    me.vertices.foreach_set('co',sit.ravel()); o.vertex_groups.clear(); o.shape_key_add(name='Basis')
    for nm,co in (('stand',st),('cheer',up)): k=o.shape_key_add(name=nm); k.data.foreach_set('co',co.astype(np.float32).ravel())
    m=mat('crowd',(1,1,1),.8); nt=m.node_tree; a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Color'; nt.links.new(a.outputs['Color'],nt.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(m); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    export(os.path.join(OUT,'crowd.glb'),[o]); print('spectateur',sum(len(p.vertices)-2 for p in me.polygons),'tris')
if __name__=='__main__':
    a=sys.argv[-1]
    if a in('gym','palais'): arena(a)
    elif a=='props': props()
    elif a=='locker': locker()
    elif a=='crowd': crowd()
    else: arena('gym'); arena('palais'); props(); locker(); crowd()
