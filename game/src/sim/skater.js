// Patineur : inertie, carres (adhérence latérale), freinage, fatigue, porteur de balle.
import {traitOf} from './traits.js'; import {RINK,GOAL,clamp,hyp,wrap,lerp} from './const.js';
let UID=1;
export class Skater{
  /** atout du joueur en piste (recalculé après un remplacement) */
  has(k){if(this.trI!==this.info){this.trI=this.info;this.tr=traitOf(this.info)}return!!this.tr&&this.tr.k===k}
  constructor(info,team,isGK=false){this.id=UID++;this.info=info;this.team=team;this.gk=isGK;this.a=info.attr;this.x=this.z=this.vx=this.vz=0;this.h=0;this.want={x:0,z:0,sprint:false,face:null,brake:false};
    this.stam=1;this.side=-1;this.sideV=0;this.act=null;this.stun=0;this.cool=0;this.touchCool=0;this.fallT=0;this.speedK=1;this.think=Math.random()*.2;this.spot=0;this.blue=0;this.lean=0;this.phase=Math.random();this.shield=false;this.stats={g:0,a:0,sh:0,sot:0,pa:0,pc:0,tk:0,int:0,sv:0,fo:0,lost:0,t:0,rating:6}}
  fwd(){return[Math.sin(this.h),Math.cos(this.h)]}
  right(){return[-Math.cos(this.h),Math.sin(this.h)]}
  speed(){return hyp(this.vx,this.vz)}
  vmax(ball){const a=this.a;let v=5.5+a.vit*.0165; if(this.want.sprint&&this.stam>.08)v*=this.has('vit')?1.29:1.24; if(ball)v*=.90+.0008*a.dri; return v*(.84+.16*this.stam)*this.speedK}
  /** point de contrôle de la balle devant la lame */
  ballPoint(out){const f=this.fwd(),r=this.right(),s=this.side,sp=Math.min(1,this.speed()/7),dr=this.dragT>0?Math.sin(Math.PI*Math.min(1,this.dragT/.36)):0,reach=(.74+.10*sp)*(1-.5*dr),lat=(-.02-s*.26*(1+.6*(this.wide||0)))*(1+.35*dr);out.x=this.x+f[0]*reach+r[0]*lat;out.z=this.z+f[1]*reach+r[1]*lat;return out}
  move(dt,hasBall){
    if(this.fallT>0){this.fallT-=dt;const k=Math.exp(-2.2*dt);this.vx*=k;this.vz*=k;this.integrate(dt);return}
    if(this.dragT>0)this.dragT-=dt;
    const w=this.want,vm=this.vmax(hasBall)*(this.stun>0?.45:1);let m=hyp(w.x,w.z);const wx=m>1?w.x/m:w.x,wz=m>1?w.z/m:w.z;m=Math.min(m,1);
    const back=w.face!=null&&m>.05&&Math.cos(wrap(Math.atan2(wx,wz)-this.h))<-.25, side=w.face!=null; const lim=vm*(back?.74:side?.86:1);
    const s=this.speed(),dx=wx*lim-this.vx,dz=wz*lim-this.vz; let ux=wx,uz=wz; if(s>.4){ux=this.vx/s;uz=this.vz/s}else if(m>.01){ux=wx/m;uz=wz/m}
    let al=dx*ux+dz*uz,lx=dx-al*ux,lz=dz-al*uz; const agi=this.a.acc*.01;
    // démarrage : coup d'accélérateur au moment où l'on lance le sprint
    if(this.human){this.bCd=(this.bCd||0)-dt;if(w.sprint&&!this.spr0&&this.bCd<=0&&this.stam>.25){this.burst=.55;this.bCd=2;this.stam-=.025}this.spr0=w.sprint;if(this.burst>0)this.burst-=dt}else this.burst=0;
    const hu=this.human?1:0; // joueur tenu au doigt : départs, arrêts et virages plus francs
    const amax=((4.2+3.8*agi)*(1-.55*Math.min(1,s/(vm*1.08)))+1.2)*(1+.8*hu)*(this.burst>0?1.4:1), bmax=w.brake?12:m<.05?(hu?8.5:3.2):8.5+2*agi+6.5*hu, gmax=(9.5+4.5*agi)*(hasBall?.93:1)*(1+.65*hu);
    al=clamp(al,-bmax*dt,amax*dt); const l=hyp(lx,lz),lk=l>0?Math.min(1,gmax*dt/l):0; this.vx+=ux*al+lx*lk;this.vz+=uz*al+lz*lk;
    const latA=(lx*lk*Math.cos(this.h)-lz*lk*Math.sin(this.h))/dt; this.lean+=(clamp(latA/11,-1,1)-this.lean)*Math.min(1,7*dt);
    this.braking=w.brake&&s>2.2||(s>3&&(wx*ux+wz*uz)<-.35);
    let th=w.face; if(th==null&&s>.5)th=Math.atan2(this.vx,this.vz); if(th==null&&m>.05)th=Math.atan2(wx,wz); if(m>.3&&w.face==null)th=Math.atan2(this.vx*.55+wx*s*.45+wx*.4,this.vz*.55+wz*s*.45+wz*.4);
    if(this.spin){const S=this.spin,h=Math.min(dt,S.T-S.t);this.h=wrap(this.h+S.d*2*Math.PI/S.T*h);S.t+=dt;if(S.t>=S.T)this.spin=null}
    else if(th!=null&&!(this.act&&this.act.lock)){const rate=(8.5+3*agi)*(1+.5*hu)*(1-.35*Math.min(1,s/8));this.h=wrap(this.h+clamp(wrap(th-this.h)*9,-rate,rate)*dt)}
    const run=w.sprint&&s>vm*.55; this.stam=clamp(this.stam+(run?-.020*(1.35-this.a.end*.008):.0075)*dt,0.05,1);
    this.integrate(dt)}
  integrate(dt){this.x+=this.vx*dt;this.z+=this.vz*dt;this.phase+=dt*(.35+this.speed()*.115);this.bound()}
  bound(){const r=.32,{HX,HZ,R:C}=RINK;let ax=Math.abs(this.x),az=Math.abs(this.z);const sx=Math.sign(this.x),sz=Math.sign(this.z);
    if(ax>HX-C&&az>HZ-C){const dx=ax-HX+C,dz=az-HZ+C,d=hyp(dx,dz);if(d>C-r){const nx=dx/d*sx,nz=dz/d*sz;this.x-=nx*(d-C+r);this.z-=nz*(d-C+r);this.kill(nx,nz)}}
    else{if(ax>HX-r){this.x=sx*(HX-r);this.kill(sx,0)}if(az>HZ-r){this.z=sz*(HZ-r);this.kill(0,sz)}}
    // cage solide
    const s=Math.sign(this.x)||1,gx=GOAL.X*s,d=(this.x-gx)*s;if(d>-(this.gk?.02:.18)&&d<1.25){const ex=1.0+r*.75,ez=.90+r*.8;if(d<=0){if(Math.abs(this.z)<.92&&!this.gk){this.x=gx-.18*s;this.kill(s,0)}else if(this.gk&&Math.abs(this.z)<.85){this.x=gx-.02*s;this.kill(s,0)}}else{const e=hyp(d/ex,this.z/ez);if(e<1){let nx=d/(ex*ex)*s,nz=(this.z||.01)/(ez*ez);const l=hyp(nx,nz);nx/=l;nz/=l;const p=(1-e)*.95;this.x+=nx*p;this.z+=nz*p;this.kill(-nx,-nz)}}}}
  kill(nx,nz){const v=this.vx*nx+this.vz*nz;if(v>0){this.vx-=v*nx*1.05;this.vz-=v*nz*1.05}}
}
/** collisions entre joueurs : renvoie l'impact */
export function collide(a,b){const dx=b.x-a.x,dz=b.z-a.z,d=hyp(dx,dz),R=.58;if(d>=R||d<1e-6)return 0;const nx=dx/d,nz=dz/d,ma=a.gk?3:.8+a.a.phy*.006,mb=b.gk?3:.8+b.a.phy*.006,t=ma+mb,p=R-d;a.x-=nx*p*mb/t;a.z-=nz*p*mb/t;b.x+=nx*p*ma/t;b.z+=nz*p*ma/t;
  const rv=(a.vx-b.vx)*nx+(a.vz-b.vz)*nz;if(rv<=0)return 0;const j=1.12*rv/(1/ma+1/mb);a.vx-=nx*j/ma;a.vz-=nz*j/ma;b.vx+=nx*j/mb;b.vz+=nz*j/mb;return rv}
