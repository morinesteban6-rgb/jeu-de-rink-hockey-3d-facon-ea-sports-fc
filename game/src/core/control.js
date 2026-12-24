// Contrôle humain : traduit les intentions (stick + boutons) en actions de rink hockey, avec assistances réglables.
import {GOAL,clamp,hyp,wrap,lerp} from '../sim/const.js'; import {chase,xg,segDist} from '../sim/ai.js';
export class HumanControl{
  constructor(m,team,o={}){this.m=m;this.t=team;this.o={passAssist:.8,shotAssist:.7,autoSwitch:true,moveAssist:true,...o};this.auto=0;this.rot=o.rot||null;this.cur=null}
  /** cible de passe : cône autour de la visée, distance attendue selon l'appui */
  target(p,ax,az,hold,far,wide){let best=null,bs=9;const a0=Math.atan2(ax,az),want=far?9:lerp(4,13,clamp(hold/.45,0,1));for(const q of p.team.on){if(q===p||q.gk&&Math.abs(q.x-p.x)>9||q.fallT>0)continue;const dx=q.x+q.vx*.3-p.x,dz=q.z+q.vz*.3-p.z,d=hyp(dx,dz);if(d<1)continue;const a=Math.abs(wrap(Math.atan2(dx,dz)-a0));if(a>(wide?2.1:.55+.5*this.o.passAssist))continue;let ln=2;for(const e of p.team.opp.on)if(!e.gk){const[k,u]=segDist(e.x,e.z,p.x,p.z,p.x+dx,p.z+dz);if(u>.08)ln=Math.min(ln,k)}let s=a*1.5+Math.abs(d-want)*.045+(q.gk?.5:0)+(ln<1.1?(1.1-ln)*1.8*this.o.passAssist:0);if(s<bs){bs=s;best=q}}return best||wide||!this.o.passAssist?best:this.target(p,ax,az,hold,far,true)}
  update(dt,s){const m=this.m,t=this.t,b=m.ball;let p=t.ctrl;if(!p||p.off||!t.on.includes(p)){if(!t.lockPlayer||!t.lockPlayer.off){if(t.lockPlayer){t.ctrl=t.lockPlayer;p=t.ctrl;p.human=true}else m.switchPlayer(t);p=t.ctrl}if(!p||p.off)return}
    let x=s.x,z=s.z;if(this.rot){const r=this.rot();[x,z]=[x*r[0]+z*r[1],x*r[2]+z*r[3]]}this.wz=z;const mag=hyp(x,z),own=m.owner===p,w=p.want;if(this.cur!==p){this.cur=p;p.charging=0;p.wide=0;this.sk=null;this.ph=0}
    if(p.gk){this.goalkeeper(dt,s,p,x,z);return}
    m.aimDir=null;p.stickAim=null;w.face=null;w.brake=false;w.sprint=!!s.btn.sprint&&mag>.3;w.x=x;w.z=z;const f=p.fwd(),ax=mag>.25?x/mag:f[0],az=mag>.25?z/mag:f[1];
    const free=m.state==='play'||m.state==='indirect'||m.state==='kickoff';if(!free){p.charging=0;w.x=w.z=0;return}
    if(own)this.attack(dt,s,p,ax,az,mag,x,z);else this.defend(dt,s,p,ax,az,mag);}
  shotAim(p,x,z,pow,precise){const m=this.m,t=p.team,gk=t.opp.on.find(q=>q.gk);let side;if(Math.abs(z)>.2)side=Math.sign(z);else{const o=gk?gk.z:0;side=o>.06?-1:o<-.06?1:(p.z>0?-1:1)}const k=this.o.shotAssist;const co=lerp(.45,.70,k),az=side*(Math.abs(z)>.2?lerp(.10+.62*Math.min(1,Math.abs(z)),co,k*.4):co)*(precise?1.04:1);let ay=pow<.33?.10:pow<.85?lerp(.16,.80,(pow-.33)/.52):lerp(.80,1.12,(pow-.85)/.15);if(precise)ay=pow<.3?.08:.80;return[az,ay]}
  fire(p,s,pow,o={}){const pr=!!s.btn.precise,x=s.x,z=s.wz??this.wz;const[az,ay]=this.shotAim(p,x,z,pow,pr);return this.m.shoot(p,pr?Math.min(pow,.62):pow,az,ay,{...o})}
  /** crosse au pouce : gauche-droite déplace la balle, coup sec d'un côté à l'autre = feinte, tirer vers soi arme, pousser tire */
  crosse(dt,s,p){const k=s.stk,m=this.m,S=this.sk=this.sk||{back:0,shot:false,lx:0,lt:9};S.lt+=dt;if(!k||!k.on){if(S.back&&!s.btn.shoot)p.charging=0;S.back=0;S.shot=false;S.lx=0;p.wide=Math.max(0,(p.wide||0)-dt*4);return false}
    const R=this.rot?this.rot():[1,0,0,1],wx=k.x*R[0],wz=k.x*R[2],r=p.right(),lat=clamp(R[0]?k.x:wx*r[0]+wz*r[1],-1,1),up=-k.y;p.wide=Math.min(1,(p.wide||0)+dt*6);
    if(!(p.skillT>0)&&!p.act)p.sideWish=clamp(-lat*1.25,-1,1);
    // gestes : coup sec d'un côté à l'autre = feinte ; côté puis bas = râteau ; côté, bas, autre côté (demi-cercle) = pivot
    if(S.arc&&(S.arc.t+=dt)>.42)S.arc=null;
    if(Math.abs(lat)>.7&&Math.abs(k.y)<.65){const g=Math.sign(lat);if(S.arc&&S.arc.g!==g&&!p.act){m.skill(p,-g,'pivot');S.arc=null;S.back=0;p.charging=0}else if(S.lx&&S.lx!==g&&S.lt<.28&&!p.act&&!S.back)m.skill(p,-g);S.lx=g;S.lt=0}
    else if(k.y>.7&&Math.abs(lat)<.6&&S.lx&&S.lt<.25&&!S.arc&&!p.act&&S.back<.15){m.skill(p,-S.lx,'rateau');S.arc={g:S.lx,t:0};S.lx=0}
    const z=clamp((this.wz||0)*.6+(R[0]?0:wz),-1,1),st={btn:{precise:s.btn.precise},x:s.x,wz:z};
    if(k.y>.42&&!S.shot&&!p.act){S.back+=dt;p.charging=Math.min(1,.40+S.back/.95)}
    else if(up>.5&&!S.shot&&!p.act){const pow=S.back>.05?Math.max(.55,p.charging):.42;S.shot=true;S.back=0;p.charging=0;this.fire(p,st,pow)}
    if(Math.hypot(k.x,k.y)<.3){S.shot=false;if(S.back){S.idle=(S.idle||0)+dt;if(S.idle>.25){S.back=0;S.idle=0;p.charging=0}}}else S.idle=0;
    this.skz=z;return true}
  /** appui donné pendant un geste : il part dès que le geste est fini, aucun appui n'est perdu */
  early(s,p,ax,az,exec){const m=this.m;if(p.act){for(const k of['pass','lob','through'])if(s.up[k]){this.lastP=k;this.nx={t:m.t,p,k,ax,az,h:s.held[k]}}if(s.up.shoot)this.nx={t:m.t,p,k:'shoot',c:clamp(s.held.shoot/.72,.3,1)};return}
    const n=this.nx;if(!n)return;if(n.p!==p||m.t-n.t>.45){this.nx=null;return}this.nx=null;if(n.k==='shoot'){this.fire(p,s,n.c);return}const q=exec?null:this.target(p,n.ax,n.az,n.h,n.k==='lob'),o=n.k==='lob'?{lob:true}:n.k==='through'?{lead:1.9}:{};if(q)m.pass(p,q.x,q.z,{to:q,...o});else{const d=lerp(4,13,clamp(n.h/.5,0,1));m.pass(p,p.x+n.ax*d,p.z+n.az*d,o)}}
  attack(dt,s,p,ax,az,mag,x,z){const m=this.m,w=p.want,exec=m.exec&&m.exec.taker===p;let e=null,ed=9;for(const q of p.team.opp.on){if(q.gk)continue;const d=hyp(q.x-p.x,q.z-p.z);if(d<ed){ed=d;e=q}}
    p.shield=!!s.btn.shield;if(p.shield){w.sprint=false;w.x*=.62;w.z*=.62;if(e&&ed<3){p.sideWish=m.sideAway(p,e)>0?-1:1}}else if(!(p.skillT>0)&&p.speed()>.5)p.sideWish=p.side>0.1&&ed<1.8?1:-1;
    if(p.shield)p.sideWish=e&&ed<3?p.sideWish:-1;if(mag<.15&&p.speed()>3)w.brake=!!s.btn.shield;
    const q0=this.order;this.order=null;if(q0&&!p.act&&!exec&&q0.team===p.team&&q0!==p&&!q0.off){m.pass(p,q0.x,q0.z,{to:q0});return}
    this.early(s,p,ax,az,exec);if(s.down.push&&!exec&&m.push(p,ax,az))return;
    const SK=this.crosse(dt,s,p),arm=SK&&this.sk.back>0;if(SK){z=this.skz;/* balle tenue du côté opposé au défenseur : protégée */if(e&&ed<2.3&&Math.abs(p.side)>.5&&p.wide>.6&&Math.sign(p.side)===(m.sideAway(p,e)>0?-1:1))p.shield=true}
    if(s.down.skill){const r=p.right();let sd;if(hyp(s.rx,s.rz)>.6)sd=(s.rx*r[0]+s.rz*r[1])>0?-1:1;else if(e&&ed<3.5){const c=mag>.3?(ax*r[0]+az*r[1]):0;sd=Math.abs(c)>.3?(c>0?-1:1):m.sideAway(p,e)>0?-1:1}else sd=p.side>0?-1:1;const f=p.fwd();m.skill(p,sd,s.btn.shield?'pivot':mag>.3&&ax*f[0]+az*f[1]<-.2?'rateau':'feinte')}
    const passing=s.btn.pass||s.btn.lob||s.btn.through;m.aimDir=(passing||s.btn.shoot||arm)?{x:ax,z:az}:null;m.aimTo=passing?this.target(p,ax,az,s.held.pass||s.held.lob||s.held.through,s.btn.lob):null;
    p.hint={t:m.t,passing,pass:passing?m.aimTo:s.btn.shoot||exec?null:this.target(p,ax,az,.2),dx:ax,dz:az,len:lerp(4,13,clamp((s.held.pass||s.held.lob||s.held.through||0)/.5,0,1)),shot:null,on:!!s.btn.shoot||arm};if(!passing&&(s.btn.shoot||exec||p.x*p.team.dir>4&&ax*p.team.dir>-.35)){const c=p.charging||0,[hz,hy]=this.shotAim(p,x,z,c,!!s.btn.precise);p.hint.shot={z:hz,y:hy,pow:c}}
    if(s.btn.shoot&&!p.act){p.charging=Math.min(1,(p.charging||0)+dt/.72);this.kind='shoot'}else if(s.up.shoot&&p.charging>0){const c=p.charging;p.charging=0;this.fire(p,s,c)}else if(!s.btn.shoot&&!arm)p.charging=0;
    if(p.act)return;for(const[k,o]of[['pass',{}],['lob',{lob:true}],['through',{lead:1.9}]]){if(!(s.up[k]||s.held[k]>.55&&s.btn[k]&&this.lastP!==k))continue;if(s.held[k]>.55)this.lastP=k;const h=s.held[k];if(k==='lob'&&p.x*p.team.dir>GOAL.X-4.2&&p.x*p.team.dir<GOAL.X-1.2&&Math.abs(p.z)<2.6&&!exec){this.fire(p,s,.3,{lob:true});return}
      const q=exec?null:this.target(p,ax,az,h,k==='lob');if(q)m.pass(p,q.x,q.z,{to:q,...o});else{const d=lerp(4,13,clamp(h/.5,0,1));m.pass(p,p.x+ax*d,p.z+az*d,o)}return}
    if(!s.btn.pass&&!s.btn.lob&&!s.btn.through)this.lastP=null}
  /** crosse défensive au pouce : face à la balle, la lame va où pointe le pouce ; petit coup sec = harponner */
  baton(dt,s,p){const k=s.stk,S=this.bt=this.bt||{r:9};if(!k||!k.on){S.r=0;return false}const m=this.m,b=m.ball,R=this.rot?this.rot():[1,0,0,1],x=k.x*R[0]+k.y*R[1],z=k.x*R[2]+k.y*R[3],l=hyp(x,z);
    if(hyp(b.x-p.x,b.z-p.z)<9){p.want.face=Math.atan2(b.x-p.x,b.z-p.z);p.want.sprint=false}if(l>.35)p.stickAim={x:x/l,z:z/l};if(l<.35)S.r=0;else{const was=S.r;S.r+=dt;if(l>.85&&!S.hit&&was<.12){S.hit=true;this.lunge(p,x/l,z/l)}}if(l<.35)S.hit=false;return true}
  /** harponner : élan vers la balle, ou dans la direction demandée */
  lunge(p,ux,uz){const m=this.m,b=m.ball;if(p.act||p.cool>0)return;m.poke(p);if(!m.owner)return;let dx=b.x-p.x,dz=b.z-p.z;const d=hyp(dx,dz);if(ux!=null&&(dx*ux+dz*uz)/(d||1)<.45){dx=ux*d;dz=uz*d}if(d<2.8&&d>.7){p.vx+=dx/d*2.2;p.vz+=dz/d*2.2}if(d<2.8)p.h=wrap(p.h+clamp(wrap(Math.atan2(dx,dz)-p.h),-.8,.8))}
  defend(dt,s,p,ax,az,mag){const m=this.m,w=p.want,b=m.ball,opp=m.owner&&m.owner.team!==p.team;p.shield=false;if(p.gk)return;const mine=m.passTo===p||(!m.owner&&hyp(b.x-p.x,b.z-p.z)<3.2);
    // reprise : appui avant la réception
    if(mine){const K=s.stk;if(K&&K.on&&K.y<-.5){if(!this.ot){this.ot=true;const st={btn:{},x:s.x,wz:this.wz};p.buffer={t:m.t,run:q=>this.fire(q,st,.62,{quick:true,oneTimer:true})}}}else this.ot=false;if(s.btn.shoot){p.charging=Math.min(1,(p.charging||0)+dt/.6)}if(s.up.shoot){const c=Math.max(.35,p.charging||0);p.charging=0;const st={btn:{...s.btn},x:s.x,wz:this.wz};p.buffer={t:m.t,run:q=>this.fire(q,st,c,{quick:true,oneTimer:true})}}
      if(s.up.pass){const q=this.target(p,ax,az,s.held.pass);p.buffer={t:m.t,run:r=>q?m.pass(r,q.x,q.z,{to:q}):m.pass(r,r.x+ax*7,r.z+az*7)}}
      if(this.o.moveAssist!==false&&(mag<.2||m.passTo===p||!m.owner&&p.team.help>.5&&hyp(b.x-p.x,b.z-p.z)<2.2)){/* la balle arrive : il va la chercher, le doigt nuance */const c=chase(m,p),dx=c[1]-p.x,dz=c[2]-p.z,d=hyp(dx,dz);if(d>.35){w.x=dx/d*Math.min(1,d);w.z=dz/d*Math.min(1,d);w.sprint=d>2}if(mag>=.2&&d<.9){w.x=w.x*.6+ax*.4;w.z=w.z*.6+az*.4}}}
    else{p.charging=0;if(m.lastTeam!==p.team||opp){this.baton(dt,s,p);if(s.down.pass)this.lunge(p);if(s.down.shoot)m.block(p);if(s.down.lob||s.down.skill)m.duel(p);if(s.btn.shield){w.face=Math.atan2(b.x-p.x,b.z-p.z);w.sprint=false}
        if(s.btn.through||s.held.pass>.22&&s.btn.pass){const c=chase(m,p),dx=(m.owner?m.owner.x+m.owner.vx*.25-p.team.dir*.7:c[1])-p.x,dz=(m.owner?m.owner.z+m.owner.vz*.25:c[2])-p.z,d=hyp(dx,dz)||1;w.x=dx/d;w.z=dz/d;w.sprint=d>2.5;if(d<1)w.face=Math.atan2(b.x-p.x,b.z-p.z)}}
      else if((s.down.pass||s.down.through)&&m.owner&&!m.owner.human&&!m.owner.gk){/* appel de balle (carrière joueur) */const o=m.owner;if(!o.act)m.pass(o,p.x,p.z,{to:p,lob:s.down.through})}}
    const q0=this.order;this.order=null;if(p.team.lockPlayer)return;if(q0&&q0!==p&&!q0.gk&&!q0.off&&!(m.owner&&m.owner.team===p.team)){m.pickHuman(p.team,q0);this.auto=2.5;return}if(s.down.switch)m.switchPlayer(p.team,s.x,s.z);
    this.auto-=dt;if(this.o.autoSwitch&&this.auto<0&&m.state==='play'&&m.lastTeam!==p.team&&!p.act&&!p.stickAim){const d=hyp(b.x-p.x,b.z-p.z);if((d>7||(b.x-p.x)*-p.team.dir>4.5)&&(mag<.3||(ax*(b.x-p.x)+az*(b.z-p.z))/d<.6||d>11)){let n=99;for(const q of p.team.on)if(!q.gk&&q!==p)n=Math.min(n,hyp(b.x-q.x,b.z-q.z)+((b.x-q.x)*-p.team.dir>1?3:0));if(n<d*.45){m.switchPlayer(p.team);this.auto=1.8}}}
    if(!m.owner&&m.passTo&&m.passTo.team===p.team&&m.passTo!==p&&!m.passTo.gk)m.pickHuman(p.team,m.passTo)}
  goalkeeper(dt,s,p,x,z){const m=this.m,b=m.ball,w=p.want,gx=-GOAL.X*p.team.dir;if(p.save){p.save.t+=dt;w.x=w.z=0;p.vx*=.86;p.vz*=.86;if(p.save.t>.72)p.save=null;return}w.sprint=w.brake=false;w.face=Math.atan2(b.x-p.x,b.z-p.z);w.x=x*.75;w.z=z*.75;p.x=clamp(p.x,Math.min(gx,gx+p.team.dir*3),Math.max(gx,gx+p.team.dir*3));p.z=clamp(p.z,-1.6,1.6);
    if(m.owner===p){if(s.up.pass||s.up.shoot)m.gkClear(p);return}const low=s.down.pass,hi=s.down.shoot||s.down.lob;if(low||hi){const r=p.right(),l=x*r[0]+z*r[1];let side=0;if(Math.abs(l)>.25)side=l>0?-1:1;const kind=!side?(hi?(b.z-p.z)*r[1]>0?'gk_high_r':'gk_high_l':'gk_drop'):(hi?'gk_high_':'gk_low_')+(side>0?'l':'r');if(!side)side=kind.endsWith('l')?1:-1;p.save={t:0,z:p.z,y:hi?.8:.2,dz:-side*r[1]*.5,kind,h:p.h,side,T:.3};m.emit('gkdive',{p,kind})}}
}
