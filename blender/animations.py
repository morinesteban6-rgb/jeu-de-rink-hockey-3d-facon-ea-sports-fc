"""Animations : solveur de poses (IK jambes, bras, crosse) -> actions Blender -> glTF.
Poses décrites en repère joueur (F avant, L gauche, U haut), 30 images/s."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
from math import sin,cos,pi,radians as rad
SK={k:np.array(v) for k,v in json.load(open(HERE+'/skeleton.json')).items()}; META=json.load(open(HERE+'/character_meta.json')); GR=META['grip']; LIFT=META['lift']
B=lambda f,l,u:np.array([l,-f,u],float)          # joueur -> Blender
def Rz(a): return rotm([0,0,1],a)
def Rpitch(a): return rotm([1,0,0],a)             # + = penché vers l'avant (-Y)
def Rroll(a): return rotm([0,1,0],a)              # + = penche vers la gauche
def frame(d,n):
    d=d/np.linalg.norm(d); n=n-d*(n@d); n=n/np.linalg.norm(n); return np.stack([d,n,np.cross(d,n)],1)
def ss(t): t=np.clip(t,0,1); return t*t*(3-2*t)
P0=dict(p=(0,0,1.0),prot=(0,0,0),lean=10,twist=0,side=0,head=(0,0),fl=(.02,.16,0,8,0),fr=(.02,-.16,0,8,0),knee=.25,top=(.28,.12,.98),blade=(.80,-.30,.02),byaw=0,hands='both',lo=.40,stick=True,knl=0,knr=0,rol=0,ror=0,kz=0)   # knl/knr : genou ouvert en plus ; rol/ror : pied couché
def pose(**k): d=dict(P0); d.update(k); return d
def mix(a,b,t):
    o={}
    for k in {**a,**b}:
        if k not in a or k not in b: o[k]=a.get(k,b.get(k)); continue
        x,y=a[k],b[k]
        if isinstance(x,tuple) and isinstance(y,tuple) and len(x)!=len(y): x,y=x[:3],y[:3]
        if isinstance(x,(str,bool)) or x is None or y is None or isinstance(y,str): o[k]=x if t<.5 else y
        elif isinstance(x,(tuple,list,np.ndarray)): o[k]=tuple(np.array(x,float)*(1-t)+np.array(y,float)*t)
        else: o[k]=x*(1-t)+y*t
    return o
def ik(a,L1,L2,target,pole):
    d=target-a; D=np.linalg.norm(d); D2=min(max(D,abs(L1-L2)+.01),(L1+L2)*.998); u=d/D; pole=pole-u*(pole@u); pole/=np.linalg.norm(pole)
    c=(L1*L1+D2*D2-L2*L2)/(2*L1*D2); s=math.sqrt(max(0,1-c*c)); return a+u*c*L1+pole*s*L1, a+u*D2
def solve(q):
    if 'alt' in q:
        q=dict(q); q2,w=q.pop('alt'); R,X=solve(q); R2,X2=solve(q2); f=lambda M:Matrix(M.tolist()).to_quaternion()
        return {b:np.array(f(R[b]).slerp(f(R2[b]),w).to_matrix()) for b in R},{b:X[b]*(1-w)+X2[b]*w for b in X}
    return solve1(q)
def solve1(q):
    """renvoie {os: (rotation monde relative au repos, position monde)}"""
    R={};X={}; rest=lambda b:SK[b][0]
    R['Root']=np.eye(3); X['Root']=np.zeros(3)
    yaw,pit,rol=[rad(a) for a in q['prot']]; Rp=Rz(yaw)@Rpitch(pit)@Rroll(rol); R['pelvis']=Rp; X['pelvis']=B(*q['p'])
    tw=rad(q['twist']); ln=rad(q['lean']); sd=rad(q['side']); prev='pelvis'; acc=np.eye(3)
    for i,b in enumerate(['spine_01','spine_02','spine_03']):
        X[b]=X[prev]+R[prev]@(rest(b)-rest(prev)); acc=Rz(tw*(i+1)/3)@Rpitch(ln*[.3,.62,1][i])@Rroll(sd*(i+1)/3); R[b]=Rz(yaw)@Rpitch(pit*.5)@acc@Rz(0) if 0 else Rp@acc; prev=b
    X['neck_01']=X[prev]+R[prev]@(rest('neck_01')-rest(prev)); hy,hp=[rad(a) for a in q['head']]; Rh=Rz(yaw*.6+hy)@Rpitch(hp)
    from_q=lambda M:Matrix(M.tolist()).to_quaternion(); Rn=np.array(from_q(R['spine_03']).slerp(from_q(Rh),.5).to_matrix()); R['neck_01']=Rn
    X['head']=X['neck_01']+Rn@(rest('head')-rest('neck_01')); R['head']=Rh
    for s,sx,k in (('l',1,'fl'),('r',-1,'fr')):
        f,l,u,ya,pi_=q[k]; ya=rad(ya)*sx; Rf=Rz(ya)@Rroll(rad(q.get('ro'+s,0)))@Rpitch(rad(pi_))
        hip=X['pelvis']+Rp@(rest(f'thigh_{s}')-rest('pelvis')); A=rest(f'foot_{s}'); ank=B(f,l,u)+Rf@np.array([0,0,A[2]])*1.0; 
        Kr=rest(f'calf_{s}'); L1=np.linalg.norm(Kr-rest(f'thigh_{s}')); L2=np.linalg.norm(A-Kr); kd=Rz(ya*.8)@B(1,(q['knee']+q.get('kn'+s,0))*sx,.15+q.get('kz',0)); kn,an=ik(hip,L1,L2,ank,kd)
        nr=np.array([1.,0,0]); hx=np.cross(kd,an-hip); hx=hx/np.linalg.norm(hx)*1.0
        if hx[0]*1<0 and abs(hx[0])>.2: hx=-hx
        hx=np.cross(an-hip,kd); hx/=np.linalg.norm(hx); r0=np.cross(A-rest(f'thigh_{s}'),B(1,.0,.0)); r0/=np.linalg.norm(r0)
        X[f'thigh_{s}']=hip; R[f'thigh_{s}']=frame(kn-hip,hx)@frame(Kr-rest(f'thigh_{s}'),r0).T; X[f'calf_{s}']=kn; R[f'calf_{s}']=frame(an-kn,hx)@frame(A-Kr,r0).T; X[f'foot_{s}']=an; R[f'foot_{s}']=Rf
    # crosse
    top=B(*q['top']); bl=B(*q['blade']); d=bl-top; d/=np.linalg.norm(d); byw=rad(q['byaw']); toe=Rz(byw)@B(1,0,0); toe=toe-d*(toe@d); toe/=np.linalg.norm(toe)
    X['stick']=top; R['stick']=np.stack([np.cross(d,toe),d,toe],1)                # colonnes X,Y(manche),Z(pointe)
    for s,sx in (('l',1),('r',-1)):
        cl=f'clavicle_{s}'; X[cl]=X['spine_03']+R['spine_03']@(rest(cl)-rest('spine_03')); h=q.get('h'+s); on=q['hands']=='both' or q['hands']==s
        if on: grip=top+d*(.07 if s=='l' else q['lo']); axis=d
        else:
            hh=h or (.15,.32,.85); grip=B(*hh[:3]); axis=None
        sh0=X[cl]+R['spine_03']@(rest(f'upperarm_{s}')-rest(cl)); up=np.clip((grip[2]-sh0[2])*1.2,-.1,.5); fwd=np.clip((-(grip[1]-sh0[1]))*.5,-.2,.3)
        Rc=R['spine_03']@Rroll(-up*sx*1.0)@Rz(-fwd*sx*1); R[cl]=Rc; sh=X[cl]+Rc@(rest(f'upperarm_{s}')-rest(cl)); X[f'upperarm_{s}']=sh
        E=rest(f'lowerarm_{s}'); Hd=rest(f'hand_{s}'); L1=np.linalg.norm(E-rest(f'upperarm_{s}')); L2=np.linalg.norm(Hd-E); pole=R['spine_03']@B(-.35,.75*sx,-.75)
        if q.get('e'+s): pole=B(*q['e'+s])
        ga,gf,gp,gpt=[np.array(GR[s][k]) for k in('axis','fwd','palm','point')]; w=grip.copy()
        for _ in range(3):
            el,w2=ik(sh,L1,L2,w,pole); fd=grip-el; fd/=np.linalg.norm(fd)
            if axis is None:
                Rh=frame(fd,R['spine_03']@B(.6,0,.8) if h is None or len(h)<6 else B(*h[3:6]))@frame(gf,ga).T
            else: Rh=frame(axis,fd)@frame(ga,gf).T
            w=grip-Rh@(gpt-Hd)
        el,w=ik(sh,L1,L2,w,pole); r0=np.cross(E-rest(f'upperarm_{s}'),Hd-E); n=np.cross(el-sh,w-el)
        X[f'lowerarm_{s}']=el; R[f'upperarm_{s}']=frame(el-sh,n)@frame(E-rest(f'upperarm_{s}'),r0).T; R[f'lowerarm_{s}']=frame(w-el,n)@frame(Hd-E,r0).T; X[f'hand_{s}']=w; R[f'hand_{s}']=Rh
    return R,X

# ============================================================ BIBLIOTHÈQUE DE MOUVEMENTS
def loop(fn): fn.loop=True; return fn
CL={}
def clip(name,dur,loop=False,ev=None):
    def d(f): CL[name]=(f,dur,loop,ev); return f
    return d
def keys(*ks):
    """interpolation douce entre poses clés [(t,pose)]"""
    def f(t):
        for (a,p),(b,q) in zip(ks[:-1],ks[1:]):
            if t<=b:
                w=ss((t-a)/(b-a)); m=mix(p,q,w)
                if p['hands']!=q['hands']: m={**m,'hands':p['hands'],'alt':({**m,'hands':q['hands']},w)}      # main qui lâche/reprend la crosse
                return m
        return ks[-1][1]
    return f
wv=lambda t,k=1,ph=0:sin(2*pi*(t*k+ph))
SKATE=pose(p=(-.12,0,.88),prot=(0,22,0),lean=26,head=(0,6),fl=(.0,.17,0,8,0),fr=(.0,-.17,0,8,0),top=(.30,.10,.86),blade=(.85,-.28,.02))
@clip('idle',2.4,True)
def _(t): b=wv(t); return mix(pose(p=(-.04,.015*b,.945+.006*b),prot=(0,12,0),lean=16+1.5*b,head=(6*wv(t,1,.2),2),fl=(.03,.18,0,12,0),fr=(-.04,-.17,0,14,0),top=(.29,.12,.90+.008*b),blade=(.80,-.32,.02)),P0,0)
@clip('ready',1.2,True)
def _(t): b=wv(t); return pose(p=(-.17,.02*b,.80+.012*b),prot=(0,26,2*b),lean=24,head=(0,2),fl=(.03,.27,0,18,0),fr=(.0,-.27,0,18,0),knee=.45,top=(.32,.08,.74),blade=(.95,-.15+.08*b,.02),lo=.36)
def leg(p,side,A=1.0,hi=.07):
    """jambe de patinage : 0-.45 poussée latérale arrière, .45-.78 retour, puis glisse"""
    if p<.45: k=ss(p/.45); return (.10-.46*k*A,side*(.07+.42*k*A),0,8+34*k,-0+10*k*k)
    if p<.78: k=ss((p-.45)/.33); return (-.36*A+.10+(.36*A+.06)*k-.0,side*(.07+.42*A-(.42*A+.02)*k),hi*sin(pi*k),42-36*k,10+18*sin(pi*k)*(1)-10*k)
    k=ss((p-.78)/.22); return (.16-.06*k,side*(.05+.02*k),0,6+2*k,0)
def skating(t,A,low,lean,sway,stk):
    pl=(t)%1; pr=(t+.5)%1; g=wv(t,1,.0); s=cos(2*pi*(t-.22))       # s>0 : poussée gauche, poids à droite
    return pose(p=(-.10-.02*A,-.075*s*sway,low+.022*cos(4*pi*(t-.2))),prot=(7*s*A,24,5*s),lean=lean,twist=-13*s*A,side=-4*s,head=(0,4),fl=leg(pl,1,A),fr=leg(pr,-1,A),top=(.32+.03*s,.10+.05*s*stk,.86),blade=(.86+.03*s,-.28+.16*s*stk,.02+.03*max(0,s)*stk),lo=.40)
@clip('skate',1.15,True)
def _(t): return skating(t,.82,.87,28,1,.5)
@clip('sprint',.86,True)
def _(t): return skating(t,1.12,.82,36,1.25,1.3)
@clip('carry',1.05,True)
def _(t):
    q=skating(t,.9,.80,37,1.1,0); s=wv(t,1); q['top']=(.37,.10+.03*s,.80); q['blade']=(.86,-.20+.0*s,.02); return q
@clip('carry_run',.92,True)
def _(t):      # voie libre : la balle poussée devant à une main, l'autre bras équilibre
    q=skating(t,1.10,.83,34,1.25,0); s=cos(2*pi*(t-.22)); q.update(hands='r',top=(.26,-.26,.86),blade=(.98,-.30,.02),lo=.12,hl=(.10-.20*s,.50,.98-.05*s),el=(-.6,.7,-.4)); return q
@clip('glide',2.0,True)
def _(t): b=wv(t); return pose(p=(-.12,.02*b,.88+.006*b),prot=(0,22,1.5*b),lean=26,head=(0,4),fl=(.12,.13,0,4,0),fr=(-.12,-.15,0,10,0),top=(.30,.10,.86),blade=(.85,-.28,.02))
@clip('carry_idle',2.0,True)
def _(t): b=wv(t); return pose(p=(-.16,.03*b,.80+.006*b),prot=(0,26,2*b),lean=34,head=(0,0),fl=(.10,.24,0,12,0),fr=(-.08,-.24,0,16,0),knee=.35,top=(.36,.10,.80),blade=(.90,-.24,.02),lo=.38)
@clip('back',1.2,True)
def _(t):
    def l(p,s): a=2*pi*p; return (.02+.17*cos(a),s*(.20+.13*max(0,sin(a))),0,-14*cos(a)+6,0)
    s=cos(2*pi*t); return pose(p=(-.16,.05*s,.83),prot=(4*s,18,3*s),lean=24,twist=-5*s,head=(0,0),fl=l(t%1,1),fr=l((t+.5)%1,-1),knee=.4,top=(.34,.06,.78),blade=(1.0,-.15,.02),lo=.36)
def cross(sg):
    def f(t):
        o=(t)%1; i=(t+.5)%1       # pied extérieur croise devant l'intérieur
        def fo(p,ext):
            if ext:
                if p<.5: k=ss(p/.5); return (.0-.18*k,-sg*(.30-.0*k)+sg*0*k-sg*.12*k,0,20*0+(-sg*0)-12*sg*0,0)
                k=ss((p-.5)/.5); return (-.18+.18*k+.22*sin(pi*k),-sg*(.42-.12*k-.52*sin(pi*k)*.9),.09*sin(pi*k),0,12*sin(pi*k))
            if p<.5: k=ss(p/.5); return (.04-.10*k,sg*(.10-.34*k*.9),0,0,0)
            k=ss((p-.5)/.5); return (-.06+.10*k,sg*(-.206+.306*k),.06*sin(pi*k),0,14*sin(pi*k))
        s=cos(2*pi*t); ext=fo(o,True); inn=fo(i,False); 
        q=pose(p=(-.12,sg*.17,.83+.02*s),prot=(sg*8,22,sg*17),lean=28,side=-sg*4,twist=sg*6,head=(sg*22,4),knee=.1,top=(.32,.10+sg*.10,.82),blade=(.84,-.22+sg*.06,.02))
        q['fl'],q['fr']=(inn,ext) if sg>0 else (ext,inn); return q
    return f
CL['turn_l']=(cross(1),1.0,True,None); CL['turn_r']=(cross(-1),1.0,True,None)
@clip('brake',.5,True)
def _(t): b=wv(t)*.4; return pose(p=(-.26,.02,.80+.004*b),prot=(24,8,0),lean=24,twist=-22,head=(-14,4),fl=(.20,.20,0,-58,0),fr=(.02,-.16,0,72,0),knee=.0,top=(.18,.14,.80),blade=(.72,-.34,.02))
S=SKATE; Q=lambda **k:pose(**{**{a:S[a] for a in S},**k})
CL['pass']=(keys((0,Q()),(.32,Q(prot=(-14,22,0),twist=-20,top=(.24,.02,.90),blade=(.42,-.62,.10),fr=(-.08,-.20,0,14,0))),(.5,Q(prot=(4,24,0),twist=6,top=(.36,.12,.88),blade=(.88,-.22,.03),p=(-.06,0,.87))),(.72,Q(prot=(14,24,0),twist=20,top=(.34,.22,.90),blade=(.96,.22,.22),p=(-.03,.02,.88))),(1,Q())),.55,False,.5)
CL['shot_wrist']=(keys((0,Q()),(.35,Q(p=(-.08,-.03,.83),prot=(-26,24,0),lean=30,twist=-22,top=(.16,-.10,.90),blade=(.24,-.72,.04),fl=(.24,.13,0,2,0),fr=(-.22,-.20,0,30,2),lo=.44,head=(8,34))),(.52,Q(p=(.08,.01,.82),prot=(-14,26,0),lean=33,twist=2,top=(.46,.02,.86),blade=(.90,-.28,.03),fl=(.28,.12,0,2,0),fr=(-.28,-.20,.02,28,12),lo=.44,head=(6,38))),(.72,Q(p=(.10,.03,.84),prot=(4,24,0),lean=28,twist=26,top=(.50,.18,.93),blade=(1.04,.44,.32),fl=(.28,.12,0,4,0),fr=(-.28,-.20,.03,24,18),lo=.44,head=(0,14))),(1,Q())),.65,False,.52)
# tir armé (d'après les vidéos de l'auteur) : de profil au but, appuis larges qui restent au sol ; la crosse monte à la verticale, main basse au-dessus de la tête,
# descend en retard bras tendu, touche la balle à hauteur du pied avant, buste plié dessus, et finit basse devant ; seul le talon arrière se lève
CL['shot_slap']=(keys((0,Q()),(.13,Q(p=(-.04,-.02,.85),prot=(-22,20,0),lean=24,twist=-16,top=(.20,-.10,.88),blade=(-.10,-.84,.36),fl=(.24,.12,0,2,0),fr=(-.26,-.19,0,34,0),lo=.44,head=(4,20))),
  (.25,Q(p=(.02,.0,.87),prot=(-36,14,0),lean=20,twist=-28,side=8,top=(.02,-.34,1.02),blade=(-.52,-.72,1.70),fl=(.28,.11,0,0,0),fr=(-.29,-.20,0,38,0),lo=.44,head=(12,22))),
  (.40,Q(p=(.08,.02,.86),prot=(-50,14,0),lean=22,twist=-40,side=20,top=(.00,-.42,1.28),blade=(.13,-.47,2.2),fl=(.30,.11,0,0,0),fr=(-.30,-.20,0,40,0),lo=.46,head=(24,38))),
  (.455,Q(p=(.12,.03,.84),prot=(-46,20,0),lean=28,twist=-30,side=16,top=(.12,-.34,1.04),blade=(-.72,-.66,1.36),fl=(.31,.11,0,0,0),fr=(-.31,-.20,.01,38,6),lo=.46,head=(22,40))),
  (.49,Q(p=(.15,.03,.82),prot=(-40,26,0),lean=36,twist=-14,side=10,top=(.30,-.20,.92),blade=(-.22,-.70,.34),fl=(.32,.11,0,0,0),fr=(-.32,-.20,.02,36,12),lo=.46,head=(16,44))),
  (.52,Q(p=(.16,.03,.80),prot=(-32,30,0),lean=42,twist=2,side=6,top=(.50,-.06,.86),blade=(.78,-.36,.02),fl=(.32,.11,0,0,0),fr=(-.33,-.20,.03,34,16),lo=.46,head=(12,48))),
  (.60,Q(p=(.19,.04,.81),prot=(-18,31,0),lean=42,twist=20,top=(.60,.06,.90),blade=(1.06,.02,.09),fl=(.32,.11,0,2,0),fr=(-.34,-.20,.05,30,24),lo=.46,head=(6,46))),
  (.72,Q(p=(.19,.05,.82),prot=(-6,30,0),lean=38,twist=32,top=(.56,.18,.93),blade=(.98,.52,.20),fl=(.32,.11,0,4,0),fr=(-.34,-.20,.05,28,24),lo=.46,head=(-2,28))),
  (.86,Q(p=(.10,.03,.85),prot=(2,24,0),lean=28,twist=20,top=(.42,.18,.94),blade=(.90,.48,.24),fl=(.24,.13,0,4,0),fr=(-.26,-.19,.02,22,10),lo=.42,head=(-2,4))),(1,Q())),.95,False,.52)
CL['shot_lob']=(keys((0,Q()),(.38,Q(p=(-.18,-.02,.76),prot=(-6,28,0),twist=-12,top=(.26,.04,.80),blade=(.62,-.42,.02),lo=.34)),(.55,Q(p=(-.08,0,.82),top=(.34,.08,.80),blade=(.90,-.24,.05),lo=.34)),(.75,Q(p=(-.02,0,.92),prot=(4,14,0),lean=14,top=(.34,.12,1.0),blade=(1.02,-.10,.80),lo=.34)),(1,Q())),.65,False,.55)
CL['shot_back']=(keys((0,Q()),(.36,Q(p=(-.16,.06,.82),prot=(26,24,0),twist=26,top=(.18,.26,.90),blade=(.34,.74,.05),fl=(-.16,.24,0,20,6),lo=.46)),(.52,Q(p=(-.04,0,.83),prot=(0,26,0),twist=0,top=(.36,.10,.86),blade=(.92,.18,.03),lo=.46)),(.72,Q(p=(.02,-.05,.88),prot=(-22,20,0),twist=-28,top=(.36,-.08,.98),blade=(.84,-.66,1.15),fl=(-.32,.22,.05,20,30),lo=.46)),(1,Q())),.65,False,.52)
CL['shot_one']=(keys((0,Q()),(.32,Q(p=(.02,-.01,.80),prot=(-36,20,0),lean=28,twist=-26,side=8,top=(.10,-.28,.98),blade=(-.62,-.76,1.24),fl=(.30,.12,0,2,0),fr=(-.28,-.20,0,36,0),lo=.44,head=(14,38))),(.42,Q(p=(.10,.01,.77),prot=(-32,26,0),lean=36,twist=-8,side=8,top=(.32,-.16,.86),blade=(-.12,-.72,.26),fl=(.33,.12,0,2,0),fr=(-.32,-.20,.02,34,12),lo=.44,head=(12,42))),(.48,Q(p=(.13,.02,.75),prot=(-24,30,0),lean=40,twist=4,side=4,top=(.52,-.03,.78),blade=(.92,-.30,.02),fl=(.34,.12,0,2,0),fr=(-.34,-.20,.03,32,18),lo=.44,head=(10,44))),(.70,Q(p=(.14,.04,.78),prot=(-2,28,0),lean=35,twist=30,top=(.56,.18,.88),blade=(1.04,.48,.20),fl=(.34,.12,0,4,0),fr=(-.34,-.20,.05,28,24),lo=.44,head=(0,26))),(1,Q())),.68,False,.48)
def bump(sg):
    h=dict(p=(-.14,sg*.14,.80),prot=(sg*14,18,-sg*16),lean=20,side=-sg*18,twist=sg*14,head=(-sg*14,-4),hands='r',top=(.20,-.30,.86),blade=(.80,-.62,.10),lo=.20,hl=(.10,.70,1.06),el=(-.4,.8,-.4))
    h['fl' if sg>0 else 'fr']=(.10,sg*.42,0,14,0); return keys((0,Q()),(.22,Q(**h)),(.5,Q(**{**h,'p':(-.18,sg*.06,.78),'side':-sg*8,'prot':(sg*6,24,-sg*6)})),(1,Q()))
CL['bump_l']=(bump(1),.8,False,None); CL['bump_r']=(bump(-1),.8,False,None)
def dek(sg):
    """crochet : appui d'un côté, puis tout le corps bascule avec la balle de l'autre"""
    a,b=('fl','fr') if sg>0 else ('fr','fl')
    e1=dict(p=(-.14,-sg*.12,.80),prot=(-sg*10,26,sg*8),lean=36,side=-sg*10,twist=-sg*14,top=(.36,.08-sg*.05,.80),blade=(.88,-sg*.42,.02),lo=.38); e1[b]=(.04,-sg*.42,0,16,0); e1[a]=(-.06,sg*.12,0,8,0)
    e2=dict(p=(-.12,sg*.12,.70),prot=(sg*14,28,-sg*12),lean=40,side=sg*12,twist=sg*20,top=(.36,.08+sg*.08,.76),blade=(.84,sg*.46,.02),lo=.38); e2[a]=(.10,sg*.46,0,18,0); e2[b]=(-.32,-sg*.30,.01,24,18)
    return keys((0,Q()),(.18,Q(**e1)),(.50,Q(**e2)),(.68,Q(**e2)),(1,Q()))
CL['dek_l']=(dek(1),.62,False,.4); CL['dek_r']=(dek(-1),.62,False,.4)
dkb=dict(p=(-.26,0,.76),prot=(0,16,0),lean=34,head=(0,8),fl=(.18,.22,0,8,0),fr=(-.10,-.24,0,16,0),top=(.20,.10,.86),blade=(.52,-.16,.02),lo=.38)
CL['dek_back']=(keys((0,Q()),(.35,Q(**dkb)),(.60,Q(**dkb)),(1,Q())),.62,False,.35)
CL['receive']=(keys((0,Q()),(.35,Q(p=(-.16,0,.83),top=(.34,.06,.80),blade=(1.0,-.34,.02))),(.6,Q(top=(.26,.10,.86),blade=(.68,-.34,.02))),(1,Q())),.5,False,.35)
CL['poke']=(keys((0,Q()),(.30,Q(p=(-.16,0,.82),top=(.22,.06,.82),blade=(.62,-.36,.03))),(.5,Q(p=(.05,.0,.76),prot=(-10,34,0),lean=38,twist=-26,top=(.62,.02,.60),blade=(1.55,-.12,.02),hands='l',hr=(-.10,-.52,.95),fl=(.34,.14,0,4,0),fr=(-.36,-.18,0,20,18))),(.68,Q(p=(.05,.0,.76),prot=(-10,34,0),lean=38,twist=-20,top=(.60,.06,.60),blade=(1.48,.26,.02),hands='l',hr=(-.10,-.52,.95),fl=(.34,.14,0,4,0),fr=(-.36,-.18,0,20,18))),(1,Q())),.6,False,.5)
CL['duel']=(keys((0,Q()),(.4,Q(p=(-.02,.12,.82),prot=(-24,22,14),side=14,twist=-8,fr=(-.10,-.32,0,30,8),top=(.20,.0,.82),blade=(.70,-.38,.02))),(1,Q())),.55,False,.4)
CL['block']=(keys((0,Q()),(.3,Q(p=(-.10,0,.52),prot=(0,16,0),lean=22,fl=(.26,.22,0,10,0),fr=(-.42,-.14,.04,6,62),knee=.3,top=(.34,.30,.40),blade=(.46,-.60,.03),lo=.42)),(.7,Q(p=(-.10,0,.52),prot=(0,16,0),lean=22,fl=(.26,.22,0,10,0),fr=(-.42,-.14,.04,6,62),knee=.3,top=(.34,.30,.40),blade=(.46,-.60,.03),lo=.42)),(1,Q())),1.0,False,.3)
dn=dict(hands='l',top=(.45,.30,.30),blade=(1.2,-.15,.03),hr=(.48,-.30,.10))
CL['fall']=(keys((0,Q()),(.16,Q(p=(.10,0,.62),prot=(0,40,8),lean=30,head=(0,-14),fr=(-.30,-.2,.10,10,50),**dn)),(.30,Q(p=(.05,0,.27),prot=(4,72,6),lean=16,head=(0,-6),fl=(-.60,.22,.10,10,80),fr=(-.62,-.24,.10,14,84),**dn)),(.55,Q(p=(.0,0,.30),prot=(4,66,4),lean=14,head=(0,-10),fl=(-.58,.22,.10,10,80),fr=(-.60,-.24,.10,14,84),**dn)),(.76,Q(p=(-.05,0,.55),prot=(0,30,0),lean=30,fl=(.24,.18,0,6,0),fr=(-.42,-.18,.05,8,62),**dn)),(1,Q())),2.0,False,None)
st=dict(p=(-.02,0,1.0),prot=(0,2,0),lean=2,fl=(.04,.17,0,12,0),fr=(-.03,-.17,0,14,0))
@clip('cele_arms',1.6,True)
def _(t): b=wv(t); return pose(**{**st,'p':(-.02,.03*b,.97+.012*b)},side=4*b,head=(8*b,-14),hands='r',top=(.06,-.42,1.62),blade=(.10,-.70,2.55),lo=.10,hr=(0,0,0),hl=(.10,.52+.03*b,1.92),el=(-.2,1,-.2),er=(-.2,-1,-.2))|dict(lo=.12)
@clip('cele_fist',.9,True)
def _(t): b=abs(sin(pi*t)); return pose(p=(-.06,0,.92-.05*b),prot=(0,10,0),lean=14-8*b,head=(0,-4),fl=(.10,.18,0,10,0),fr=(-.12,-.18,0,12,0),hands='r',top=(.10,-.44,.96),blade=(.72,-.72,.70),lo=.12,hl=(.34,.26,1.12+.34*b,-.3,-.3,.9),el=(-.6,.6,-.5))
@clip('cele_raise',1.5,True)
def _(t): b=abs(sin(pi*t)); return pose(p=(-.02,.02*wv(t),.96+.01*b),prot=(-6,4,-3),lean=4,side=-4,head=(10,-8),fl=(.08,.16,0,8,0),fr=(-.10,-.18,0,14,0),hands='r',top=(.10,-.46,.92),blade=(.55,-.86,.22),lo=.12,hl=(.16,.40,1.86+.10*b,-.2,-.6,.4),el=(-.2,1,-.3))
@clip('cele_plane',1.8,True)
def _(t): b=wv(t); return pose(p=(-.08,.03*b,.90),prot=(0,20,9*b),lean=16,head=(0,-6),fl=(.12,.14,0,4,0),fr=(-.12,-.16,0,8,0),hands='r',top=(.02,-.74,1.28-.16*b),blade=(-.45,-1.35,1.30-.35*b),lo=.12,hl=(.0,.82,1.30+.18*b),el=(-.5,.5,-.6))
@clip('cele_slide',1.8,True)
def _(t): b=wv(t); return pose(p=(-.16,0,.50),prot=(0,-10,0),lean=-4+2*b,head=(0,-18),fl=(-.50,.18,.10,8,84),fr=(-.50,-.18,.10,8,84),knee=.35,hands='r',top=(.02,-.48,1.02+.02*b),blade=(-.05,-.85,1.95),lo=.12,hl=(.04,.56,1.30+.03*b),el=(-.4,.8,-.3))
@clip('clap',.7,True)
def _(t): b=abs(sin(pi*t)); return pose(**st,head=(0,-4),hands='none',hl=(.36,.05+.12*b,1.22),hr=(.36,-.05-.12*b,1.22),top=(.1,-.5,.2),blade=(.8,-.6,.02))
@clip('sad',2.6,True)
def _(t): b=wv(t); return pose(p=(-.20,0,.86+.006*b),prot=(0,34,0),lean=30+1.5*b,head=(4*b,40),fl=(.02,.20,0,14,0),fr=(.0,-.20,0,14,0),hands='r',top=(.20,-.22,.62),blade=(.62,-.62,.02),lo=.12,hl=(.16,.24,.62),el=(-.1,1,.1))
# ------------------------------------------------ gardien (accroupi derrière les jambières)
# d'après vidéo : assis très bas, jambière gauche debout, jambière droite couchée (assis sur le talon), mitaine tendue, crosse à plat
GK=dict(p=(-.24,-.06,.31),prot=(0,14,0),lean=24,head=(0,4),fl=(.12,.40,0,18,0),fr=(-.12,.02,.06,40,62),knee=.12,knl=.05,knr=2.2,hands='r',top=(.30,-.46,.17),blade=(.42,.30,.02),lo=.10,hl=(.20,.72,.86,.1,-.3,-1),el=(-.6,.3,-.7),er=(-.6,-.7,-.2),byaw=70)
G=lambda **k:pose(**{**GK,**k})
L0=dict(fl=(.05,.17,0,4,0),fr=(.05,-.17,0,4,0),knl=0,knr=0)          # deux patins au sol
G0=lambda **k:G(**{**L0,**k})
@clip('gk_idle',1.3,True)
def _(t): b=wv(t); return G(p=(-.24,-.06+.015*b,.31+.010*b),hl=(.20,.72,.86+.035*b,.1,-.3,-1))
@clip('gk_move',.62,True)
def _(t):
    s=sin(2*pi*t); c=cos(2*pi*t); return G(p=(-.24,-.03+.03*s,.40+.015*abs(s)),fl=(.10,.38+.09*s,.03*max(0,c),20,0),fr=(-.12,-.18-.07*s,.05+.03*max(0,-c),26,45),knr=1.2,hl=(.24,.66,.84+.02*s,.1,-.3,-1))
@clip('gk_up',1.3,True)
def _(t): b=wv(t); return G(p=(-.22,-.05+.01*b,.32),prot=(0,8,0),lean=18,fl=(.16,.32,0,14,0),hl=(.22,.50,1.10+.03*b,.1,-.3,-1),el=(-.5,.7,-.5))      # un contre un : mitaine haute à côté du casque
@clip('gk_rest',2.6,True)
def _(t): b=wv(t); return G(p=(-.24,-.06+.02*b,.33+.008*b),lean=18+b,head=(8*wv(t,1,.3),2),hl=(.26,.50,.62+.02*b,.1,-.3,-1))      # balle loin : toujours assis bas, mitaine relâchée
@clip('gk_stand',2.4,True)
def _(t): b=wv(t); return pose(p=(-.06,.01*b,.95),prot=(0,10,0),lean=12+b,head=(6*wv(t,1,.3),4),fl=(.03,.20,0,8,0),fr=(.0,-.20,0,8,0),hands='r',top=(.30,-.34,.78),blade=(.75,-.40,.02),lo=.10,hl=(.22,.40,.92),el=(-.5,.8,-.3))
def stack(sg,far):
    """deux jambières couchées et empilées du côté du tir, buste redressé sur l'autre bras"""
    u,d=('l','r') if sg>0 else ('r','l'); x=.10 if far else 0
    e={'f'+u:(.14,sg*(.82+x),.29 if far else .27,6,0),'f'+d:(.10,sg*(.80+x),.09,6,0),'ro'+u:-sg*78,'ro'+d:-sg*86,'knl':0,'knr':0}
    h=dict(p=(-.12,-sg*.02,.24),prot=(0,6,-sg*46),lean=22,side=sg*(20 if far else 28),head=(sg*24,4),knee=0)
    h.update(dict(hl=(.30,.58,.80,.1,-.3,-1),top=(.26,-.52,.13),blade=(.42,.24,.02)) if sg>0 else dict(top=(.40,-.44,.56),blade=(.56,-1.10,.34),hl=(.26,.46,.16,.5,0,.8),el=(-.5,.7,.3)))
    return G(**{**e,**h})
def mid(sg,k=.30):
    """entrée et sortie de l'arrêt : assis, jambière du dessus qui se dresse"""
    if sg>0: return G(p=(-.20,-.04,k),prot=(0,10,-14),fl=(.14,.48,.02,14,0),fr=(-.02,.02,.06,20,40),knr=.9,rol=-14)
    return G(p=(-.20,.04,k),prot=(0,10,14),fr=(.14,-.48,.02,14,0),fl=(-.02,-.02,.06,20,40),knl=.9,knr=0,ror=14)
def low(sg): q=stack(sg,0); return keys((0,G()),(.09,mid(sg,.32)),(.24,q),(.60,q),(.82,mid(sg)),(1,G()))
CL['gk_low_l']=(low(1),.95,False,.24); CL['gk_low_r']=(low(-1),.95,False,.24)
def high(sg):
    e=dict(p=(-.18,sg*.10,.48),prot=(0,8,-sg*8),lean=12,side=-sg*6,head=(sg*20,-8))
    if sg>0: e.update(fl=(.24,.44,.16,16,-10),knl=.1,hl=(.40,.74,1.08,.1,-.3,-1),el=(-.4,.5,-.8))
    else: e.update(fr=(.22,-.44,.14,16,-10),fl=(-.14,.12,.05,24,50),knr=.1,knl=1.2,top=(.42,-.70,.92),blade=(.60,-1.05,.45),er=(-.4,-.5,-.8),hl=(.30,.50,.66,.1,-.3,-1))
    return keys((0,G()),(.26,G(**e)),(.55,G(**e)),(1,G()))
CL['gk_high_l']=(high(1),.9,False,.26); CL['gk_high_r']=(high(-1),.9,False,.26)
bf=dict(p=(-.12,-.02,.40),prot=(0,12,0),lean=20,head=(0,6),fl=(.16,.17,0,8,0),knl=-.05,fr=(-.34,-.16,.08,12,72),knr=.0,hl=(.40,.20,.84,.1,.3,1),el=(-.2,1,.1),top=(.34,-.36,.16),blade=(.44,.36,.02))
CL['gk_drop']=(keys((0,G()),(.22,G(**bf)),(.65,G(**bf)),(1,G())),.95,False,.22)
CL['gk_clear']=(keys((0,G()),(.3,G0(p=(-.24,0,.42),twist=-24,top=(.24,-.44,.54),blade=(.10,-.90,.10))),(.5,G0(p=(-.24,0,.42),top=(.40,-.16,.46),blade=(.75,-.1,.02),byaw=0)),(.7,G0(p=(-.24,0,.42),twist=22,top=(.40,.05,.55),blade=(.80,.62,.22))),(1,G())),.7,False,.5)
# ------------------------------------------------ célébrations et déceptions supplémentaires
@clip('cele_ear',1.7,True)
def _(t): b=wv(t); return pose(**{**st,'p':(.02,.02*b,.98),'lean':6},side=-8+2*b,head=(-26,2+4*b),hands='r',top=(.06,-.42,.96),blade=(.72,-.66,.40),lo=.12,hl=(.10,.24,1.63+.01*b,0,-.6,.6),el=(-.1,1,-.1))
@clip('cele_point',1.6,True)
def _(t): b=abs(sin(pi*t)); return pose(**{**st,'p':(-.02,.0,.96+.01*b),'lean':4},head=(12,-10),hands='r',top=(.06,-.42,.96),blade=(.70,-.70,.30),lo=.12,hl=(.62+.06*b,.34,1.62+.06*b),el=(-.2,.8,-.5))
@clip('cele_wall',2.4,True)
def _(t): b=wv(t); return pose(p=(-.10,.01*b,.95),prot=(0,-8,0),lean=-2+b,head=(16*wv(t,1,.1),4),fl=(.12,.13,0,8,0),fr=(.02,-.13,0,14,0),hands='r',top=(-.22,-.66,1.08),blade=(-.02,-.92,.20),lo=.12,hl=(-.22,.68,1.09,.2,0,-1),el=(-.7,.6,-.2),er=(-.7,-.6,-.2))
# le coéquipier adossé à côté du buteur, bras passé sur son épaule
def mate(sg,t):
    b=wv(t); o=(.10,sg*.62,1.47+.01*b,.3,-.2,-.9); e=(-.3,sg*1,-.1); q=dict(p=(-.06,sg*.02*b,.95),prot=(0,-4,0),lean=2+b,side=sg*3,head=(sg*22,4),fl=(.10,.14,0,8,0),fr=(.02,-.15,0,12,0),lo=.12,top=(.06,-sg*.40,.96),blade=(.30,-sg*.72,.12))
    q.update(dict(hands='r',hl=o,el=e) if sg>0 else dict(hands='l',hr=o,er=e)); return pose(**q)
@clip('cele_mate_l',2.0,True)
def _(t): return mate(1,t)
@clip('cele_mate_r',2.0,True)
def _(t): return mate(-1,t)
@clip('cele_hug',1.4,True)
def _(t): b=wv(t); return pose(p=(.02,.03*b,.96+.012*b),prot=(0,8,2*b),lean=12,head=(14,-4),fl=(.08,.18,0,10,0),fr=(-.10,-.18,0,12,0),hands='r',top=(.36,-.40,1.34),blade=(.30,-1.05,1.95),lo=.12,hl=(.44,.30,1.42+.03*b,.4,-.7,.2),el=(-.2,1,-.2),er=(-.2,-1,-.2))
mh=dict(p=(-.05,0,.94),prot=(0,6,0),lean=6,head=(0,-20),fl=(.04,.19,0,14,0),fr=(-.04,-.19,0,16,0),hands='r',top=(.10,-.44,.84),blade=(.66,-.66,.03),lo=.12,hl=(.10,.10,1.80,-.2,-.7,.2),el=(.1,1,.1))
CL['miss_head']=(keys((0,Q()),(.16,pose(**mh)),(.42,pose(**{**mh,'head':(8,-24)})),(.74,pose(**{**mh,'head':(-8,10),'lean':14})),(1,Q())),2.2,False,None)
ms=dict(p=(-.10,0,.86),prot=(0,-4,0),lean=-6,head=(0,-34),fl=(.10,.24,0,14,0),fr=(-.06,-.24,0,16,0),hands='r',top=(.12,-.64,1.02),blade=(.55,-1.22,.62),lo=.12,hl=(.22,.70,1.02,.2,0,.9),el=(-.6,.6,-.5))
CL['miss_sky']=(keys((0,Q()),(.18,pose(**ms)),(.60,pose(**{**ms,'p':(-.10,.02,.84)})),(1,Q())),2.0,False,None)
mk_=dict(p=(-.26,0,.80),prot=(0,40,0),lean=30,head=(0,34),fl=(.04,.22,0,14,0),fr=(.02,-.22,0,14,0),top=(.34,.16,.52),blade=(.92,-.20,.02),lo=.36)
CL['miss_knees']=(keys((0,Q()),(.20,pose(**mk_)),(.70,pose(**{**mk_,'head':(6,28)})),(1,Q())),2.4,False,None)
# ------------------------------------------------ gardien : grand écart, mitaine, plongeon crosse, joie et dépit
def split(sg):
    if sg>0:      # allongé sur le coude, jambière du dessus levée
        q={**stack(1,1),'p':(-.12,-.06,.19),'side':4,'fl':(.14,.86,.46,6,0),'rol':-62,'top':(.24,-.70,.10),'blade':(.55,-.02,.02),'hl':(.26,.36,.86,.1,-.3,-1),'el':(-.5,.7,-.3)}; q2={**q,'fl':(.14,.90,.30,6,0),'rol':-78}
    else:         # grand écart côté crosse : une jambe de chaque côté, buste penché, main gauche au sol
        q=G(p=(-.12,-.02,.20),prot=(-8,14,8),lean=30,side=-6,head=(-22,0),fr=(.14,-.88,.09,8,0),ror=80,fl=(-.10,.60,.09,30,0),rol=-74,knl=.5,knr=0,top=(.40,-.34,.36),blade=(.58,-1.05,.03),hl=(.22,.66,.12,.6,.3,.5),el=(-.4,.8,.2)); q2=q
    return keys((0,G()),(.07,mid(sg,.28)),(.18,q),(.60,q2),(.82,mid(sg,.24)),(1,G()))
CL['gk_split_l']=(split(1),1.2,False,.18); CL['gk_split_r']=(split(-1),1.2,False,.18)
CL['gk_glove']=(keys((0,G(p=(-.18,.10,.46),lean=12,fl=(.24,.44,.12,16,-6),hl=(.40,.74,1.06,.1,-.3,-1),el=(-.4,.5,-.8))),(.28,G(p=(-.20,.02,.38),lean=14,hl=(.38,.26,.86,.3,-.2,.9),el=(-.4,.8,-.5))),(.60,G(p=(-.22,0,.34),lean=16,head=(0,-2),hl=(.34,.20,.74,.3,-.3,.9),el=(-.4,.8,-.5))),(1,G())),1.3,False,.05)
gp_=dict(p=(.16,0,.36),prot=(0,56,0),lean=26,head=(0,-16),fl=(-.40,.22,.10,14,80),fr=(-.42,-.24,.10,16,84),top=(.72,-.22,.22),blade=(1.34,-.06,.02),hl=(.70,.36,.16,.4,0,.8),byaw=20)
CL['gk_poke']=(keys((0,G()),(.24,G0(**gp_)),(.58,G0(**gp_)),(1,G())),1.1,False,.22)
@clip('gk_cele',1.1,True)
def _(t): b=abs(sin(pi*t)); return G(p=(-.22,-.04,.36+.05*b),prot=(0,8,0),lean=14-8*b,head=(0,-6),hl=(.36,.38,.86+.36*b,-.3,-.3,.9),el=(-.6,.6,-.5))
# but encaissé : il reste assis par terre, bras tombés (vidéos)
as0=dict(kz=2,p=(-.26,0,.08),prot=(0,2,0),lean=22,head=(0,30),fl=(.44,.34,.05,14,-52),fr=(.44,-.34,.05,14,-52),knee=.2,knl=0,knr=0,top=(-.02,-.56,.14),blade=(.86,-.66,.02),hl=(-.02,.54,.13,.7,.2,.4),el=(-.5,.8,.2),er=(-.5,-.8,.2))
A0=lambda **k:G(**{**as0,**k})
CL['gk_sad']=(keys((0,A0(lean=10,head=(0,8))),(.16,A0(lean=12,head=(0,-10))),(.36,A0(lean=30,head=(0,44))),(.70,A0(lean=32,head=(6,46))),(1,A0(lean=28,head=(-6,40)))),4.6,False,None)
# il va chercher la balle dans son but et la sort en la faisant rouler avec le gant (le trajet du gant suit match.js : FETCH)
kf=dict(p=(-.14,.02,.36),prot=(0,34,0),lean=34,head=(8,18),fl=(-.40,.20,.09,14,76),fr=(-.36,-.22,.09,14,76),knl=.1,knr=.3,top=(.16,-.46,.17),blade=(.42,-.95,.02),el=(-.2,.9,.3))
def fk(f,l,u=.10,**k): return G(**{**kf,'hl':(f,l,u,.1,-.3,-1),**k})
CL['gk_fetch']=(keys((0,A0(lean=16,head=(0,10))),(.30,fk(.50,.42,.40,lean=22)),(.50,fk(.74,.36)),(.55,fk(.74,.36)),(.68,fk(.56,.56,twist=8)),(.82,fk(.18,.66,twist=26,head=(40,20))),(.92,fk(-.10,.68,.22,twist=36,lean=24,head=(52,14))),(1,A0(lean=24,head=(0,34)))),2.2,False,None)
g3=dict(p=(-.24,0,.08),fl=(.20,.27,0,8,0),fr=(.20,-.27,0,8,0),lean=34,hl=(.26,.42,.46,.6,.2,.6),el=(-.2,1,.1),top=(.20,-.42,.36),blade=(.80,-.62,.02))
CL['gk_sad3']=(keys((0,A0()),(.22,A0(**g3,head=(0,20))),(.38,A0(**g3,head=(16,34))),(.52,A0(**g3,head=(-16,36))),(.66,A0(**g3,head=(10,40))),(1,A0(**g3,head=(0,44)))),4.6,False,None)
# ------------------------------------------------ arbitre, entraîneur, banc
hd=dict(hands='none',stick=False,top=(0,-.4,.8),blade=(0,-.4,0)); sh=-LIFT
SR=dict(p=(0,0,1.02+sh),prot=(0,0,0),lean=2,fl=(.02,.12,sh,10,0),fr=(.0,-.12,sh,10,0),hl=(.04,.27,.86+sh),hr=(.04,-.27,.86+sh),**hd)
Rf=lambda **k:pose(**{**SR,**k})
@clip('ref_idle',2.6,True)
def _(t): b=wv(t); return Rf(p=(0,.012*b,1.02+sh),head=(18*wv(t,1,.1),3),hl=(-.12,.10,.92+sh),hr=(-.13,-.08,.90+sh),el=(-.6,1,0),er=(-.6,-1,0))
def walk(A,hgt,lean,armA):
    def f(t):
        def l(p,s):
            if p<.55: k=p/.55; return (A*(.5-k),s*.09,sh,6,(18*(k-.7)/.3 if k>.7 else -14*(1-k/.25) if k<.25 else 0))
            k=(p-.55)/.45; return (A*(-.5+k),s*.09,sh+hgt*sin(pi*k),6,24*(1-k)-14*k)
        s=cos(2*pi*t); return Rf(p=(.0,-.02*sin(2*pi*t),1.0+sh-.02*abs(s)-lean*.002),prot=(-6*s,lean*.4,0),lean=lean,twist=12*s,fl=l(t%1,1),fr=l((t+.5)%1,-1),hl=(-armA*s+.05,.27,.90+sh+.10*(lean>6)),hr=(armA*s+.05,-.27,.90+sh+.10*(lean>6)))
    return f
CL['ref_walk']=(walk(.68,.07,3,.22),1.05,True,None); CL['ref_run']=(walk(1.05,.20,10,.34),.68,True,None)
wh=(.17,-.03,1.56+sh,-.2,.6,.6)
CL['ref_whistle']=(keys((0,Rf()),(.2,Rf(hr=wh,er=(-.1,-1,-.6),head=(0,-2))),(.45,Rf(hr=wh,er=(-.1,-1,-.6),hl=(.06,.26,2.02+sh),el=(0,1,0),head=(0,-2))),(.8,Rf(hr=wh,er=(-.1,-1,-.6),hl=(.06,.26,2.02+sh),el=(0,1,0))),(1,Rf())),1.6,False,.3)
CL['ref_point']=(keys((0,Rf()),(.25,Rf(hr=(.68,-.20,1.40+sh),prot=(8,2,0))),(.75,Rf(hr=(.68,-.20,1.40+sh),prot=(8,2,0))),(1,Rf())),1.7,False,.3)
CL['ref_card']=(keys((0,Rf()),(.2,Rf(hr=(.16,-.12,1.25+sh))),(.4,Rf(hr=(.16,-.30,2.05+sh),head=(0,-4))),(.82,Rf(hr=(.16,-.30,2.05+sh),head=(0,-4))),(1,Rf())),2.4,False,.4)
CL['ref_goal']=(keys((0,Rf()),(.25,Rf(hr=wh,er=(-.1,-1,-.6))),(.5,Rf(hr=(.50,-.46,1.10+sh),hl=(.50,.46,1.10+sh))),(.8,Rf(hr=(.50,-.46,1.10+sh),hl=(.50,.46,1.10+sh))),(1,Rf())),2.0,False,.2)
@clip('coach_idle',3.0,True)
def _(t): b=wv(t); return Rf(p=(0,.02*b,1.02+sh),head=(22*b,4),hl=(.05,.24,1.04+sh,.2,-1,0),hr=(.05,-.24,1.04+sh,.2,1,0),el=(-.5,1,0),er=(-.5,-1,0))
@clip('coach_shout',1.4,True)
def _(t): b=wv(t); return Rf(p=(.05,0,1.0+sh),lean=10,head=(0,-2),hl=(.20,.11,1.52+sh,-.2,-.4,.8),hr=(.52,-.34+.16*b,1.42+sh+.12*wv(t,2)),el=(0,1,-.4),er=(-.3,-1,-.4),fl=(.22,.13,sh,8,0))
@clip('sit',3.0,True)
def _(t): b=wv(t); return Rf(p=(-.0,0,.50),prot=(0,6,0),lean=14+2*b,head=(16*wv(t,1,.3),2),fl=(.42,.17,0,10,0),fr=(.40,-.17,0,10,0),knee=.2,hl=(.36,.14,.66),hr=(.36,-.14,.66))
@clip('bench_cheer',.8,True)
def _(t): b=abs(sin(pi*t)); return pose(**{**SR,'fl':(.02,.15,.05*b,10,10*b),'fr':(.0,-.15,.05*b,10,10*b),'p':(0,0,.98+.06*b)},)|dict(hl=(.10,.42,1.78+.14*b),hr=(.10,-.42,1.78+.14*b),el=(0,1,-.2),er=(0,-1,-.2),head=(0,-10))

def main():
    reset(); FPS=30; bpy.context.scene.render.fps=FPS
    arm=make_armature(SK|{}); names=BONES; rest={b:np.array(arm.data.bones[b].matrix_local.to_3x3()) for b in names}; restp={b:np.array(arm.data.bones[b].head_local) for b in names}
    for pb in arm.pose.bones: pb.rotation_mode='QUATERNION'
    ad=arm.animation_data_create(); meta={}
    for n,(fn,dur,lp,ev) in CL.items():
        N=max(2,round(dur*FPS)); act=bpy.data.actions.new(n); Qs={b:[] for b in names}; Ps={b:[] for b in('pelvis','stick')}
        for i in range(N+1):
            R,X=solve(fn(i/N if not lp or i<N else 0)); M={}
            for b in names: M[b]=R[b] if b=='stick' else R[b]@rest[b]
            for b in names:
                p=PARENT[b]
                if p: L=(rest[p].T@rest[b]).T@(M[p].T@M[b])
                else: L=rest[b].T@M[b]
                q=Matrix(L.tolist()).to_quaternion()
                if Qs[b] and q.dot(Qs[b][-1])<0: q.negate()
                Qs[b].append(q)
            for b in Ps: Ps[b].append(rest[b].T@(X[b]-restp[b]))         # parents = Root (identité)
        fr=np.arange(N+1,dtype=np.float32)
        def fc(path,idx,vals):
            c=act.fcurves.new(path,index=idx,action_group=path.split('"')[1]); c.keyframe_points.add(N+1); c.keyframe_points.foreach_set('co',np.stack([fr,np.array(vals,np.float32)],1).ravel()); c.keyframe_points.foreach_set('interpolation',[1]*(N+1)); c.update()
        for b in names:
            if b=='Root': continue
            for k in range(4): fc(f'pose.bones["{b}"].rotation_quaternion',k,[q[k] for q in Qs[b]])
        for b in Ps:
            for k in range(3): fc(f'pose.bones["{b}"].location',k,[p[k] for p in Ps[b]])
        tr=ad.nla_tracks.new(); tr.name=n; s=tr.strips.new(n,0,act); s.name=n; tr.mute=True; act.use_fake_user=True
        meta[n]=dict(dur=dur,loop=lp,event=ev)
    json.dump(dict(clips=meta,lift=LIFT,grip=GR,skeleton={b:SK[b].tolist() for b in SK}),open(os.path.join(OUT,'anim_meta.json'),'w'))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLEND,'animations.blend'))
    # petit maillage porteur pour que l'exporteur écrive le squelette
    export(os.path.join(OUT,'animations.glb'),[arm],anims=True,export_animation_mode='NLA_TRACKS',export_optimize_animation_size=True,export_force_sampling=True,export_frame_range=False)
    print(len(CL),'clips')
if __name__=='__main__': main()
