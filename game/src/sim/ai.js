// Intelligence artificielle : démarquage, passes, dribble, tir, pressing, marquage, adaptation au score.
import {RINK,GOAL,clamp,hyp,lerp,wrap} from './const.js';
const FORM={losange:[[7.6,0],[11.6,-5.6],[11.6,5.6],[15.0,1.6]],carre:[[8.2,-3.6],[8.2,3.6],[14.0,-4.8],[14.0,4.8]],'3-1':[[8.6,0],[10.8,-6.6],[10.8,6.6],[15.2,-1.2]]};
const ZONE=[[12.4,0],[14.4,-2.9],[14.4,2.9],[15.8,0]];
export const FORMATIONS=Object.keys(FORM);
export function segDist(px,pz,ax,az,bx,bz){const dx=bx-ax,dz=bz-az,l=dx*dx+dz*dz||1e-6,t=clamp(((px-ax)*dx+(pz-az)*dz)/l,0,1);return[hyp(px-ax-dx*t,pz-az-dz*t),t]}
/** probabilité de but estimée depuis (x,z) vers le but attaqué */
export function xg(m,team,x,z,opp){const gx=GOAL.X*team.dir,d=hyp(gx-x,z),front=(gx-x)*team.dir;if(front<.35)return 0;const ang=Math.atan2(GOAL.W*front,d*d-.72);let v=1.05*Math.exp(-d/5.4)*clamp(ang/.42,.05,1.25);if(d>14)v*=.2;
  let blk=0;for(const o of opp.on)if(!o.gk){const[s,t]=segDist(o.x,o.z,x,z,gx,0);if(t>.05&&s<.75)blk+=(1-s/.75)*.42}return v*Math.max(.12,1-blk)}
function go(p,x,z,o={}){const dx=x-p.x,dz=z-p.z,d=hyp(dx,dz),sp=p.speed(),stop=sp*sp/15+.12;const m=o.pass?1:clamp((d-.05)/Math.max(.6,stop*1.5),0,1);
  // contourne la cage
  let tx=dx/(d||1),tz=dz/(d||1);const s=Math.sign(p.x)||1,gx=GOAL.X*s;if(!p.gk&&Math.abs(p.x)>14.5&&d>1.2){const[q,t]=segDist(gx+.45*s,0,p.x,p.z,x,z);if(q<1.45&&t>0&&t<1){const side=Math.sign(p.z+(z-p.z)*.3||1),ax=gx+.4*s-p.x,az=side*1.9-p.z,l=hyp(ax,az)||1;tx=ax/l;tz=az/l}}
  p.want.x=tx*m;p.want.z=tz*m;p.want.sprint=!!o.sprint&&d>2.5&&p.stam>.18;p.want.face=o.face??null;p.want.brake=d<stop*.8&&sp>2.5}
export function bestPass(m,p,t,opp,o={}){let best=null,bs=-9;const v=o.v||13;
  for(const q of t.on){if(q===p||q.gk||q.fallT>0||q.chg)continue;const d=hyp(q.x-p.x,q.z-p.z);if(d<1.8)continue;const T=d/v,qx=clamp(q.x+q.vx*T*.9,-19.4,19.4),qz=clamp(q.z+q.vz*T*.9,-9.4,9.4);let safe=1;
    for(const e of opp.on){const[s,k]=segDist(e.x+e.vx*T*.35,e.z+e.vz*T*.35,p.x,p.z,qx,qz);const r=.75+k*T*2.6;safe=Math.min(safe,clamp((s-.35)/r,0,1))}
    // la cage coupe la ligne
    const s=Math.sign(qx),[gd,gt]=segDist(GOAL.X*s+.4*s,0,p.x,p.z,qx,qz);if(gd<1&&gt>.02&&gt<.98)safe*=.15;
    const thr=xg(m,t,qx,qz,opp),prog=(qx-p.x)*t.dir;const sc=safe*(.30+thr*2.4+clamp(prog,-8,10)*.022)-(1-safe)*.75-(d>13?.1:0)+(q.role==='cut'?.10:0);if(sc>bs){bs=sc;best={q,sc,safe,thr,d,x:qx,z:qz}}}
  return best}
/** meilleur point d'interception : [temps, x, z] */
export function chase(m,p){const b=m.ball;let x=b.x,z=b.z,vx=b.vx,vz=b.vz;const v=p.vmax(false)*1.05;for(let t=.05;t<2.2;t+=.1){const s=hyp(vx,vz),k=s>0?Math.max(0,1-.09*(.55+.035*s)/Math.max(s,.1)):0;x+=vx*.1;z+=vz*.1;vx*=k;vz*=k;if(Math.abs(x)>19.9){x=Math.sign(x)*19.8;vx*=-.6}if(Math.abs(z)>9.9){z=Math.sign(z)*9.8;vz*=-.6}
    const rx=x-(p.x+p.vx*Math.min(t,.4)),rz=z-(p.z+p.vz*Math.min(t,.4)),d=hyp(rx,rz);if(d-.85<=v*Math.max(0,t-.12)*.85)return[t,x,z]}return[3+hyp(x-p.x,z-p.z)/v,x,z]}

/** répartit les joueurs sur n places au moindre trajet total : personne ne se croise pour rien */
function match(ps,n,cost){const C=ps.map(p=>Array.from({length:n},(_,j)=>cost(p,j)));let best=null,bs=1e9;const cur=[],used=[];const K=Math.min(n,ps.length);(function rec(i,c){const k=cur.filter(j=>j>=0).length;if(i===ps.length||k===n){if(k===K&&c<bs){bs=c;best=cur.slice()}return}for(let j=0;j<n;j++)if(!used[j]){used[j]=1;cur[i]=j;rec(i+1,c+C[i][j]);used[j]=0}if(ps.length>n){cur[i]=-1;rec(i+1,c)}cur.length=i})(0,0);return best||[]}
export class Brain{
  constructor(m,t){this.m=m;this.t=t;this.cutW=3;this.spT=0;this.adT=0;this.risk=0;this.press=t.tactics.press}
  update(dt){const m=this.m,t=this.t,o=t.opp,D=t.diff;this.adT-=dt;if(this.adT<0){this.adT=1;this.adapt()}
    const own=m.owner,loose=!own,attacking=own?own.team===t:m.lastTeam===t&&!!m.passTo&&m.passTo.team===t;
    // qui va à la balle libre ?
    let first=null,ft=9,fpt=null;if(loose)for(const p of t.on)if(!p.gk&&!p.chg&&p.fallT<=0){const c=chase(m,p);let k=c[0]-(p===m.passTo?.45:0);if(k<ft){ft=k;first=p;fpt=c}}
    if(attacking)this.spots(dt,own||m.passTo||first);else{this.lead=null;this.assign(first)}
    for(const p of t.on){if(p.gk||p.human||p.fallT>0)continue;p.shield=false;p.want.brake=false;if(m.fixed&&m.fixed(p))continue;
      if(p.chg&&own!==p){p.role='change';go(p,7.2*(t.i?1:-1),-9.5,{sprint:true,pass:true});continue}
      if(own===p)this.carrier(p,dt,D);else if(p===first){p.role='chase';const near=hyp(m.ball.x-p.x,m.ball.z-p.z)<1.5;go(p,fpt[1],fpt[2],{sprint:true,pass:!near,face:near?Math.atan2(m.ball.x-p.x,m.ball.z-p.z):null})}
      else if(attacking)this.support(p,dt);else this.defend(p,dt,D)}}
  adapt(){const m=this.m,t=this.t,T=t.tactics,diff=t.score-t.opp.score,left=m.timeLeft01();let pr=T.press,rk=0;
    if(!t.humanTactics||true){if(diff<0&&left<.4){pr+=.25+.25*(1-left/.4);rk=.5+.5*(1-left/.4)}else if(diff>0&&left<.25){pr-=.2;rk=-.4}if(t.on.length<t.opp.on.length)pr-=.5;else if(t.on.length>t.opp.on.length)rk+=.3}
    this.press=clamp(pr,0,1.3);this.risk=rk;const pull=diff<0&&diff>=-2&&m.knockTime()<62&&m.period>=2&&!t.isHuman;if(pull&&!t.pulled&&m.owner&&m.owner.team===t&&!m.isTraining)m.pullGoalie(t,true);else if(t.pulled&&(diff>=0||diff<-2))m.pullGoalie(t,false)}
  // --------------------------------------------------------------- porteur
  carrier(p,dt,D){const m=this.m,t=this.t,o=t.opp,dir=t.dir,b=m.ball;if(p.act&&p.act.lock)return;if(m.exec&&m.exec.taker===p){this.solo(p,m.exec,dir);return}
    p.think-=dt;if(p.think>0&&p.plan){this.drive(p);return}p.think=D.think*(.7+.6*m.rand());p.hold=(p.hold||0)+p.think;
    let nd=9,ne=null;for(const e of o.on){const d=hyp(e.x-p.x,e.z-p.z);if(!e.gk&&d<nd){nd=d;ne=e}} const pres=clamp((2.6-nd)/2,0,1);
    const g=xg(m,t,p.x,p.z,o),u=p.x*dir,clk=m.shotClock,late=clk<7?(7-clk)/7:0;
    let sh=g*(1+.5*this.risk)+late*.35-.02*(p.a.tir<60);const facing=Math.cos(wrap(Math.atan2(GOAL.X*dir-p.x,-p.z)-p.h));if(facing<.1)sh*=.3;
    const pa=bestPass(m,p,t,o),ps=pa?pa.sc+pres*.16+(p.hold>1.6?.06:0)+(t.tactics.style==='possession'?.04:t.tactics.style==='direct'&&pa.thr>.12?.08:0)+(m.rand()-.5)*.12*D.err:-1;
    // conduite : échantillonne 9 directions
    let bd=null,bs=-9;const base=Math.atan2(dir,0);const mz=m.exitClock<5&&u<0;for(let i=-4;i<=4;i++){const a=base+i*.42,cx=Math.sin(a),cz=Math.cos(a);const L=2.6,x=p.x+cx*L,z=p.z+cz*L;if(Math.abs(z)>9.2||Math.abs(x)>19.2)continue;let c=1;for(const e of o.on)if(!e.gk){const[s]=segDist(e.x+e.vx*.25,e.z+e.vz*.25,p.x+cx*.3,p.z+cz*.3,x,z);c=Math.min(c,clamp((s-.35)/1.5,0,1))}
      const nx=x*dir;let val=c*.55+xg(m,t,x,z,o)*1.6+(u<8?cx*dir*.16*(mz?2.5:1):0)+(p.lastA!=null?Math.cos(a-p.lastA)*.07:0)-(nx>16.2?.35:0);if(u>9)val+=-.02*Math.abs(z);if(val>bs){bs=val;bd=[cx,cz,c,a]}}
    const drib=(bs*.55)*(.75+p.a.dri*.004)-(p.hold>3.5?(p.hold-3.5)*.05:0)-pres*.10;
    const wantShot=sh>.140+.05*m.rand()&&sh*1.55>Math.max(ps,drib*.7)*(.82+.25*m.rand());
    if(wantShot||late>.75&&u>5){m.aiShoot(p,g);return}
    if(pa&&ps>drib&&pa.safe>(pres>.6?.30:.46)&&(p.hold>.45||pres>.5)){m.aiPass(p,pa);return}
    if(this.wrap(p,u,nd,mz))return;p.plan=bd?{x:bd[0],z:bd[1]}:{x:dir,z:0};p.lastA=bd?bd[3]:null;p.plan.sprint=bd&&bd[2]>.75&&u<9;p.shield=nd<1.7;p.pressBy=ne;
    // pas de contre : il temporise pour laisser monter ses partenaires
    let up=0,df=0;for(const q of t.on)if(!q.gk&&q!==p&&q.x*dir>u-3.5)up++;for(const e of o.on)if(!e.gk&&e.x*dir>u+.5)df++;p.wait=u>-2&&u<12.5&&df>=2&&df>up&&up<2&&m.shotClock>10&&nd>1.6;if(p.wait)p.plan.sprint=false;
    if(ne&&nd<1.9&&nd>.8&&m.rand()<.16+.002*p.a.dri&&p.cool<=0){const g=m.rand(),d=p.a.dri;m.skill(p,m.rand()<.5?-1:1,g<.7||d<70?'feinte':g<.88||d<78?'rateau':'pivot')}this.drive(p)}
  /** tour de cage : il passe derrière le but, sert un partenaire devant ou ressort de l'autre côté */
  wrap(p,u,nd){const m=this.m,t=this.t,dir=t.dir;let w=p.wr;if(w&&(m.t-w.t>3.4||w.id!==p.info)){p.wr=w=null}
    if(!w){if(u<11.2||u>17||Math.abs(p.z)<1.7||Math.abs(p.z)>8||m.shotClock<6||m.t<(this.wrT||0)||nd<.8||m.rand()>.5)return false;const s=Math.sign(p.z);for(const e of t.opp.on)if(!e.gk&&segDist(e.x,e.z,p.x,p.z,18.6*dir,s*2.1)[0]<.6)return false;w=p.wr={t:m.t,s,k:0,id:p.info};this.wrT=m.t+3;this.cutW=Math.min(this.cutW,.5)}
    const P=[[18.7,w.s*2.0],[18.75,-w.s*1.7],[16.5,-w.s*2.0]];while(w.k<3&&hyp(P[w.k][0]*dir-p.x,P[w.k][1]-p.z)<.75)w.k++;if(w.k>=3){p.wr=null;return false}
    const dx=P[w.k][0]*dir-p.x,dz=P[w.k][1]-p.z,l=hyp(dx,dz)||1;p.plan={x:dx/l,z:dz/l,sprint:w.k===0&&l>2};p.think=Math.min(p.think,.1);this.drive(p);return true}
  /** face au gardien : une fois sur deux tir direct, une fois sur deux dribble (décalage, feinte, crochet, tir) */
  solo(p,E,dir){const m=this.m,g=xg(m,this.t,p.x,p.z,this.t.opp);if(!E.plan){E.plan=m.rand()<.5?'tir':'dribble';E.s=m.rand()<.5?-1:1;E.w=.25+.6*m.rand();E.cut=2.7+.7*m.rand()}p.want.sprint=false;p.want.face=null;
    if(E.plan==='tir'){p.want.x=p.want.z=0;if(E.t>=E.w)m.aiShoot(p,g);return}
    const d=GOAL.X-p.x*dir;if(!E.turn){if(d<E.cut){E.turn=E.t;m.skill(p,m.rand()<.5?-1:1,m.rand()<.6?'feinte':'rateau')}p.want.x=dir*.8;p.want.z=clamp((E.s*1.0-p.z)*.9,-.6,.6);return}
    const side=-E.s;p.want.x=dir*(d>1.5?.45:-.1);p.want.z=side*.9;if(p.z*side>.55||d<1.25||E.t-E.turn>.9)m.aiShoot(p,g)}
  drive(p){const k=p.wait?.42:1;p.want.x=p.plan.x*k;p.want.z=p.plan.z*k;p.want.sprint=!!p.plan.sprint;p.want.face=null;if(p.pressBy&&p.shield)p.sideWish=this.m.sideAway(p,p.pressBy)}
  // --------------------------------------------------------------- sans ballon, attaque
  /** places de l'équipe : chacun prend la plus proche ; le passeur coupe vers la cage, les autres comblent le vide */
  spots(dt,lead){const m=this.m,t=this.t,dir=t.dir,F=FORM[t.tactics.form]||FORM.carre,b=m.ball,u=b.x*dir,field=t.on.filter(p=>!p.gk&&!p.chg),can=p=>!p.human&&p!==lead&&p.fallT<=0&&p.x*dir>5&&!field.some(q=>q.cutT>0);
    for(const p of field)if(p.cutT>0){p.cutT-=dt;if(p===lead||p.human||!p.tgt||hyp(p.tgt[0]-p.x,p.tgt[1]-p.z)<.8)p.cutT=0}
    const cut=(p,T,z)=>{p.cutT=T;p.tgt=[15.5*dir,z];this.cutW=2.6+2.6*m.rand();this.spT=0},back=p=>!field.some(q=>q!==p&&q!==lead&&q.x*dir<p.x*dir+1);
    if(lead!==this.lead){const a=this.lead;this.lead=lead;this.spT=0;if(a&&lead&&a.team===t&&!a.gk&&u>5&&u<14.5&&can(a)&&m.rand()<.42)cut(a,1.7,clamp(lead.z*.25,-1.3,1.3))}   // passe et va
    this.cutW-=dt;if(this.cutW<0&&u>6){const L=field.filter(p=>can(p)&&!back(p)&&p.x*dir<14.2);let c=null,bd=1.4;for(const p of L){let e=9;for(const o of t.opp.on)if(!o.gk)e=Math.min(e,hyp(o.x-p.x,o.z-p.z));if(e>bd){bd=e;c=p}}if(c)cut(c,1.7,-Math.sign(c.z||1)*(.4+m.rand()));else this.cutW=.8}
    this.spT-=dt;if(this.spT>0)return;this.spT=.25;const shift=clamp(u-8.5,-17,0),pos=F.map((q,j)=>[clamp(q[0]+shift*(q[0]>13?.62:.86)+this.risk*.6,-18.6,18.4)*dir,clamp(q[1]*(shift<-6?1.12:1),-9,9)]);
    let free=[0,1,2,3];if(lead&&!lead.gk){const d=j=>hyp(pos[j][0]-lead.x,pos[j][1]-lead.z)-(j===this.used?2.6:0);this.used=free.slice().sort((a,b)=>d(a)-d(b))[0];free=free.filter(j=>j!==this.used)}
    const ps=field.filter(p=>p!==lead&&!(p.cutT>0)),low=Math.min(...free.map(j=>F[j][0])),R=match(ps,free.length,(p,k)=>{const j=free[k];return hyp(pos[j][0]-p.x-p.vx*.3,pos[j][1]-p.z-p.vz*.3)-(p.slotK===j?2.6:0)-(F[j][0]===low?4:0)});ps.forEach((p,i)=>{p.slotK=R[i]>=0?free[R[i]]:null;p.home=p.slotK!=null?pos[p.slotK]:[p.x,p.z]})}
  support(p,dt){const m=this.m,t=this.t,o=t.opp,b=m.ball,own=m.owner||this.lead;p.think-=dt;if(p.cutT>0)p.role='cut';else if(p.think<=0||!p.tgt||p.role==='cut'){p.role='spot';p.think=.30+.25*m.rand();const[hx,hz]=p.home||[p.x,p.z];let bs=-9,bt=null;
      // porteur pressé : le partenaire le plus proche vient se montrer, plus vite et plus loin de son marqueur
      let hot=false;if(own&&own!==p&&!own.gk){const od=hyp(own.x-p.x,own.z-p.z);let e=9;for(const q of o.on)if(!q.gk)e=Math.min(e,hyp(q.x-own.x,q.z-own.z));if(e<2.1){hot=true;for(const q of t.on)if(q!==p&&q!==own&&!q.gk&&hyp(own.x-q.x,own.z-q.z)<od)hot=false}}if(hot)p.think=.14;
      // autour de sa place : démarqué, ligne de passe ouverte, loin des coéquipiers, sans gigoter
      for(let c=0;c<8;c++){const a=c*1.047,r=c===6?0:hot?2.5:1.7,x=c===7?(p.tgt?p.tgt[0]:hx):clamp(hx+Math.cos(a)*r,-18.8,18.6),z=c===7?(p.tgt?p.tgt[1]:hz):clamp(hz+Math.sin(a)*r,-9.2,9.2);if(c===7&&hyp(x-hx,z-hz)>2)continue;let op=9,ln=9,sm=9;for(const e of o.on){op=Math.min(op,hyp(e.x-x,e.z-z));if(own){const[s]=segDist(e.x,e.z,own.x,own.z,x,z);ln=Math.min(ln,s)}}for(const q of t.on)if(q!==p&&!q.gk){const T=q===own||q.human||!q.tgt?[q.x,q.z]:q.tgt;sm=Math.min(sm,hyp(T[0]-x,T[1]-z))}
        const s=Math.min(op,2.6)*.20+Math.min(ln,1.5)*(hot?.55:.36)+Math.min(sm,4.5)*.24-(c===6?0:.06)-hyp(x-p.x,z-p.z)*.03+(c===7?.14:0);if(s>bs){bs=s;bt=[x,z]}}p.tgt=bt}
    const far=hyp(p.tgt[0]-p.x,p.tgt[1]-p.z);go(p,p.tgt[0],p.tgt[1],{sprint:far>3.2||p.cutT>0,face:far<2.2?Math.atan2(b.x-p.x,b.z-p.z):null});
    if(own&&own!==p&&own.team===t){const dx=p.x-own.x,dz=p.z-own.z,d=hyp(dx,dz)||1;if(d<2.6){const k=(1-d/2.6)*.9;p.want.x+=dx/d*k;p.want.z+=dz/d*k;const l=hyp(p.want.x,p.want.z);if(l>1){p.want.x/=l;p.want.z/=l}}}}   // laisse de l'air au porteur
  // --------------------------------------------------------------- défense
  assign(chaser){const m=this.m,t=this.t,o=t.opp,gx=-GOAL.X*t.dir,own=m.owner,ds=t.on.filter(p=>!p.gk&&!p.chg&&p!==chaser&&p.fallT<=0&&!(p.human&&!(own&&hyp(p.x-own.x,p.z-own.z)<2.6))),th=o.on.filter(q=>!q.gk).sort((a,b)=>hyp(a.x-gx,a.z)-hyp(b.x-gx,b.z));for(const p of ds)p.mark=null;const free=new Set(ds);
    // un défenseur par attaquant, au moindre trajet, côté but ; on garde son joueur tant que l'échange n'apporte rien
    const T=th.slice(0,Math.max(ds.length,own&&own.team===o?1:0));if(own&&own.team===o&&!own.gk&&!T.includes(own))T[T.length-1]=own;const R=match(ds,T.length,(p,j)=>{const q=T[j],dx=gx-q.x,l=hyp(dx,q.z)||1,k=Math.min(1.2,l*.3),d=hyp(p.x-q.x-dx/l*k,p.z-q.z+q.z/l*k);return d*(q===own?1.5:1)+(q===own&&l<9&&((p.x-q.x)*dx-(p.z-q.z)*q.z)/l<-.2?2.2*t.diff.press:0)-(p.lastMark===q?1.5:0)});
    this.wall=null;if(own&&own.team===o&&!own.gk){const l=hyp(gx-own.x,own.z);if(l<10.5){let open=true,b=null,bd=99;for(const p of t.on){if(p.gk||p.fallT>0)continue;const[s,k]=segDist(p.x,p.z,own.x,own.z,gx,0);if(s<.75&&k>.04)open=false}if(open){const e=Math.min(l*.5,2.6),x=own.x+(gx-own.x)/l*e,z=own.z-own.z/l*e;for(const p of ds){const d=hyp(p.x-x,p.z-z);if(d<bd){bd=d;b=p}}if(b)this.wall={p:b,x:x+own.vx*.2,z:z+own.vz*.2}}}}
    // attaquants lancés contre défenseurs revenus : le dernier homme gère le surnombre
    this.under=null;if(own&&own.team===o&&!own.gk){const s=Math.sign(gx),up=th.filter(q=>q.x*s>2&&q.x*s>own.x*s-3),bk=t.on.filter(p=>!p.gk&&p.fallT<=0&&p.x*s>own.x*s+.4);if(up.length>bk.length&&bk.length===1&&!bk[0].human&&own.x*s<12.5)this.under=bk[0]}
    let i=0;ds.forEach((p,n)=>{const q=R[n]>=0?T[R[n]]:null;p.press=!!q&&q===own;p.mark=q;if(q)p.lastMark=q;else p.zoneI=i++})}
  defend(p,dt,D){const m=this.m,t=this.t,b=m.ball,gx=-GOAL.X*t.dir,q=p.mark,f=Math.atan2(b.x-p.x,b.z-p.z);
    if(this.wall&&this.wall.p===p&&!p.press){go(p,this.wall.x,this.wall.z,{sprint:true,face:hyp(p.x-this.wall.x,p.z-this.wall.z)<2?f:null});if(hyp(b.x-p.x,b.z-p.z)<1.5&&!p.act&&p.cool<=0&&m.rand()<dt*1.6*D.poke)m.poke(p);return}
    if(q&&p.press){const dx=gx-q.x,dz=-q.z*.85,l=hyp(dx,dz)||1,u=q.x*-t.dir,high=clamp((u+17)/20,0,1);        // u : profondeur vers notre but
      let gap=lerp(1.05,3.4,clamp((1-this.press)*(1-high)*1.4,0,1));if(u>5)gap=1.0;const lead=.28;const tx=q.x+q.vx*lead+dx/l*gap,tz=q.z+q.vz*lead+dz/l*gap,d=hyp(q.x-p.x,q.z-p.z);
      go(p,tx,tz,{sprint:d>3.2,face:d<4?Math.atan2(q.x-p.x,q.z-p.z):null});const bd=hyp(b.x-p.x,b.z-p.z);
      if(q.act&&q.act.kind.startsWith('shot')&&q.act.t<q.act.ev&&d<4.5&&!p.act&&m.rand()<dt*7*D.press*(p.a.def*.01)){m.block(p);return}
      if(bd<1.65&&!p.act&&p.cool<=0){const open=q.shield?.4:1;if(m.rand()<dt*2.3*D.poke*open*(.5+p.a.def*.007)*(q.act?1.6:1))m.poke(p)}return}
    if(q){const zone=t.tactics.def==='zone',danger=clamp((q.x*-t.dir+2)/14,0,1);const gl=hyp(gx-q.x,q.z)||1;let k=Math.max(lerp(.36,.12,danger)+(zone?.07:0),danger>.6?Math.min(.5,(gl>7?1.9:1.05)*Math.min(1,D.press*1.15)/gl):0);const px=q.x+q.vx*.22,pz=q.z+q.vz*.22;let tx=lerp(px,gx,k),tz=lerp(pz,0,k*.9);const bx=b.x-tx,bz=b.z-tz,bl=hyp(bx,bz)||1;
      const o=m.owner;let ln=.65;if(o&&o.team!==t&&!o.gk){const oq=hyp(q.x-o.x,q.z-o.z),of=o.fwd();
        // il lit la passe : quand le porteur regarde son joueur, il glisse sur la ligne pour la couper
        if(oq>2.6&&oq<10&&danger<.9&&((q.x-o.x)*of[0]+(q.z-o.z)*of[1])/oq>.88)ln=.65+.75*D.read*(.4+p.a.def*.006);
        const u=gl,bd=hyp(gx-b.x,b.z);
        // côté opposé à la balle, loin du but : il se resserre devant sa cage
        if(bd<9.5&&u>8){tx=lerp(tx,gx-Math.sign(gx)*3.2,.30*Math.min(1,D.press));tz=lerp(tz,b.z*.25,.30*Math.min(1,D.press))}
        // surnombre : le dernier défenseur reste au milieu, entre le tireur et l'appel
        if(this.under===p){const mx=(o.x+q.x)*.5,mz=(o.z+q.z)*.5;tx=lerp(mx,gx,.34);tz=mz*.66;ln=0}}
      const sh=Math.min(ln,bl*.12*(ln/.65));tx+=bx/bl*sh;tz+=bz/bl*sh;
      const d=hyp(tx-p.x,tz-p.z);go(p,tx,tz,{sprint:d>1.9,face:d<3.5?f:null});return}
    const z=ZONE[(p.zoneI||0)%4],ub=clamp(b.x*-t.dir,-6,17),sh=clamp((ub-9)*.35,-6,0);go(p,-(z[0]+sh)*t.dir,z[1]+b.z*.28,{sprint:hyp(p.x-gx,p.z)>9,face:hyp(p.x-gx,p.z)<9?f:null})}
}
// ------------------------------------------------------------------ gardien
export function goalie(m,p,dt){const t=p.team,b=m.ball,gx=-GOAL.X*t.dir,out=t.dir,D=t.diff,a=p.a,q=a.ref*.01;p.want.sprint=false;p.want.brake=false;if(p.human)return;
  const s=m.shot;
  if(p.save){p.save.t+=dt;p.want.x=p.want.z=0;p.vx*=.86;p.vz*=.86;p.h=wrap(p.h+wrap(p.save.h-p.h)*Math.min(1,10*dt));if(p.save.t>(p.save.kind.startsWith('gk_split')?1.05:.85))p.save=null;return}
  const d=hyp(b.x-gx,b.z),own=m.owner,one=m.exec&&m.exec.team!==t;
  // balle libre toute proche : dégage
  if(!own&&!s&&d<2.6&&b.y<.4&&b.speed()<7&&(b.x-gx)*out>-.2){let e=9;for(const o of t.opp.on)e=Math.min(e,hyp(o.x-b.x,o.z-b.z));const me=hyp(b.x-p.x,b.z-p.z);if(me<.95&&p.cool<=0){m.gkClear(p);return}if(me<e-.1){go(p,b.x,b.z,{face:Math.atan2(b.x-p.x,b.z-p.z)});return}}
  // porteur adverse à portée de crosse : le gardien couvre la balle, sauf si on l'a vraiment décalé
  if(own&&own.team!==t&&!own.act&&!m.exec){const bx=b.x-p.x,bz=b.z-p.z,fr=bx*out;if(fr>-.25&&fr<1.05&&Math.abs(bz)<.72&&p.cool<=0){const k=(own.skillT>0?2.2:6.5)*(.6+.5*q)*D.gk*(1.15-Math.abs(bz)*.7);if(m.rand()<k*dt){m.smother(p,own);return}}}
  if(own===p){p.holdT=(p.holdT||0)+dt;p.want.x=p.want.z=0;if(p.holdT>.55){p.holdT=0;const pa=bestPass(m,p,t,t.opp,{v:12});if(pa&&pa.safe>.35)m.aiPass(p,pa);else m.gkClear(p)}return}
  const depth=one?clamp(1.55-(5-d)*.12,.5,1.35):clamp(.32+(d-3)*.075,.28,.95)*(.7+a.pla*.004);let vx=b.x-gx,vz=b.z;const beh=vx*out<.4;const l=hyp(vx,vz)||1;let tx=gx+out*(beh?.22:.12+depth*Math.max(.25,vx*out/l)),tz=beh?Math.sign(b.z)*.62:clamp(vz/l*(depth+.42)*1.05,-.78,.78);
  const f=Math.atan2(b.x-p.x,b.z-p.z),fh=beh?Math.atan2(out,Math.sign(b.z)*.9):f;const dx=tx-p.x,dz=tz-p.z,dd=hyp(dx,dz);const k=clamp(dd/.35,0,1)*(one&&m.exec.plan==='dribble'?.95:.62);p.want.x=dx/(dd||1)*k;p.want.z=dz/(dd||1)*k;p.want.face=fh}
/** le gardien lit le tir puis plonge */
export function readShot(m,s,dt){const b=m.ball,p=s.gk;if(!p||p.save||p.human&&!p.assist)return;s.delay-=dt;if(s.delay>0)return;const dirv=Math.sign(b.vx)||1;if(b.vx*(-p.team.dir)<=2){return}
  const T=(p.x-b.x)/b.vx;if(T<-.02||T>1.3)return;let z=b.z+b.vz*T,y=Math.max(.036,b.y+b.vy*T-4.9*T*T);const e=s.readErr;z+=e*Math.min(1,T*3);const gz=(b.z+b.vz*((-GOAL.X*p.team.dir-b.x)/b.vx));if(Math.abs(gz)>GOAL.HW+.45){return}
  const right=[-Math.cos(p.h),Math.sin(p.h)],dz=z-p.z,side=dz*right[1]>0?-1:1;const hi=y>.62;const kind=Math.abs(dz)<.24&&!hi?'gk_drop':hi?(side>0?'gk_high_l':'gk_high_r'):(Math.abs(dz)>.60&&p.a.ref>62?'gk_split_':'gk_low_')+(side>0?'l':'r');
  p.save={t:0,z,y,dz,kind,h:p.h,side,T};m.emit('gkdive',{p,kind})}
