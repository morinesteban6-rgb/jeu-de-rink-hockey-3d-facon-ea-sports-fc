// Réalisation TV : caméra principale intelligente, angles spéciaux, présentations, ralentis.
import * as THREE from 'three'; import {GOAL,clamp,lerp,hyp} from '../sim/const.js';
export const CAMS={tele:{n:'Télé'},large:{n:'Panoramique'},proche:{n:'Latérale proche'},but:{n:'Derrière mon équipe'},haute:{n:'Tactique'}};
export class Director{
  constructor(cam,q){this.cam=cam;this.mode='tele';this.p=new THREE.Vector3(0,10,18);this.t=new THREE.Vector3();this.fov=34;this.shot=null;this.fx=0;this.fz=0;this.zoom=1;this.h=10;this.hz=18.6;this.shk=0;this.k=1}
  setHall(gym){this.h=gym?6.9:9.6;this.hz=gym?16.6:19.2;this.gym=gym}
  cut(s){this.shot=s;this.hard=true;if(s)s.t=0}
  snap(){this.hard=true}
  update(dt,m,view){const b=m.ball,cam=this.cam;const as=clamp(cam.aspect/1.78,.5,1.25);let P=PT,T=TT,F=34,sp=3.2,fix=false;
    if(this.shot){const s=this.shot;s.t+=dt;s.f(s.t,P,T,m);F=s.fov||35;if(s.fovf)F=s.fovf(s.t);sp=s.k||6;if(s.dur&&s.t>s.dur){const n=s.next;this.shot=null;this.hard=true;n&&n()}}
    else{let sx=0,n=0,mi=99,ma=-99;for(const p of m.all)if(!p.gk){const d=hyp(p.x-b.x,p.z-b.z);if(d<11){sx+=p.x;n++;mi=Math.min(mi,p.x);ma=Math.max(ma,p.x)}}const ax=n?sx/n:b.x,spd=clamp(b.vx*.16,-2.6,2.6);const dir=m.lastTeam?m.lastTeam.dir:0;let tx=lerp(b.x,ax,.30)+spd+dir*1.1,lim=13.2,kk=2.4;const tz=b.z;if(this.touch){/* téléphone : balle et cage restent entre le joystick et les boutons */const u=b.x*(dir||1),n=clamp((u-3)/6,0,1);tx=b.x+spd*.35+(dir>0?lerp(1.2,4.6,n):dir<0?lerp(1.2,-1.8,n):1.2);lim=17.5;kk=3.4}const k=this.hard?1:1-Math.exp(-dt*kk);this.fx+=(clamp(tx,-lim,lim)-this.fx)*k;this.fz+=(tz-this.fz)*(1-Math.exp(-dt*1.6));const wide=clamp((ma-mi)/14,0,1),near=clamp((Math.abs(this.fx)-7)/6,0,1);const zt=lerp(1,1.10,wide)-near*.10-(m.owner&&m.owner.charging?.05:0);this.zoom+=(zt-this.zoom)*(1-Math.exp(-dt*1.2));const x=this.fx,z=this.fz;
      if(this.mode==='tele'){P.set(x*.74,this.h,this.hz);T.set(x,.4,z*.38-.2);F=31*this.zoom}
      else if(this.mode==='large'){P.set(x*.42,this.h+1.4,this.hz+1.2);T.set(x*.72,0,z*.15-.8);F=44*this.zoom}
      else if(this.mode==='proche'){P.set(x*.92,this.h*.62,this.hz*.72);T.set(x,.6,z*.5);F=36*this.zoom}
      else if(this.mode==='haute'){P.set(x*.8,this.gym?7.2:14,this.gym?9:11);T.set(x,0,z*.4-1);F=(this.gym?56:46)*this.zoom}
      else{const h=m.teams.find(t=>t.isHuman)||m.teams[0],d=h.dir;/* derrière l'équipe : angle fixe, sans rotation ni zoom ; la caméra glisse avec le porteur, ignore les petits crochets et anticipe les longues balles */const o=m.owner,wd=cam.aspect>1.2;
        const u=clamp((o?o.x+o.vx*.25:b.x+clamp(b.vx*.3,-4,4))*d,-17.5,14),zt=clamp((o?o.z+o.vz*.2:b.z+clamp(b.vz*.15,-1.5,1.5)),-9,9)*(wd?.74:.86);
        if(this.hard||this.fd!==d){this.fu=u;this.gz=zt;this.uv=this.zv=0;this.fd=d}
        const eu=u-this.fu,ez=zt-this.gz,du=Math.sign(eu)*Math.max(0,Math.abs(eu)-.5),dz=Math.sign(ez)*Math.max(0,Math.abs(ez)-.45),w=3.4+Math.min(3,Math.abs(du)*.45),wz=3.2+Math.min(2,Math.abs(dz)*.5);
        this.uv+=(w*w*du-2*w*this.uv)*dt;this.fu+=this.uv*dt;this.zv+=(wz*wz*dz-2*wz*this.zv)*dt;this.gz+=this.zv*dt;
        const H=this.gym?5.7:5.9,x0=Math.max(this.fu-9.4,-24.4);P.set(d*x0,H,this.gz);const v=clamp((-this.fu-6)/11.5,0,1);T.set(d*(x0+13.2-3*v*v*(3-2*v)),.2,this.gz);F=45;fix=true}}
    F=F/Math.pow(as,.55)*(this.shot?1:this.close||1);this.rj=fix?Math.min(60,(this.rj||4)+dt*30):4;const k=this.hard?1:1-Math.exp(-dt*(this.shot?sp:fix?this.rj:4.2));this.hard=false;this.p.lerp(P,k);this.t.lerp(T,k);this.fov+=(F-this.fov)*k;cam.position.copy(this.p);this.shk*=Math.exp(-dt*5);if(this.shk>.002){const q=performance.now()*.03;cam.position.x+=Math.sin(q*1.7)*this.shk*.08;cam.position.y+=Math.sin(q*2.3)*this.shk*.08}cam.up.set(0,1,0);cam.lookAt(this.t);if(Math.abs(cam.fov-this.fov)>.01){cam.fov=this.fov;cam.updateProjectionMatrix()}}
  // ---- plans
  free(kind,taker,d){const f={f:(t,P,T,m)=>{const e=Math.min(1,t/1.2);P.set(taker.x-d*(4.3-.5*e),1.75-.15*e,taker.z+1.35);T.set(GOAL.X*d,.62,0)},fov:34,k:5};this.cut(f)}
  intro(i,done){const S=[{dur:4.2,f:(t,P,T)=>{P.set(-15+t*2.4,this.gym?6.4:11,14-t*.6);T.set(-2+t*.8,.5,-2)},fov:50},{dur:3.6,f:(t,P,T)=>{P.set(6-t*.9,1.2,-1.2+t*.3);T.set(-4,1.1,-4+t*.2)},fov:42},{dur:3.4,f:(t,P,T)=>{P.set(17.6-t*.3,1.5,4.4-t*.5);T.set(4,1,0)},fov:46}];const go=k=>{if(k>=S.length){this.shot=null;this.hard=true;done&&done();return}this.cut({...S[k],next:()=>go(k+1)})};go(0)}
  celebrate(v){const c=v;this.cut({f:(t,P,T)=>{const p=c.c.root.position,a=c.c.root.rotation.y+.45+t*.1;P.set(Math.max(-19.3,Math.min(19.3,p.x+Math.sin(a)*3.1)),1.35,Math.max(-9.4,Math.min(9.4,p.z+Math.cos(a)*3.1)));T.set(p.x,1.12,p.z)},fov:38,k:7})}
  portrait(v,side=1){this.cut({f:(t,P,T)=>{const p=v.c.root.position,h=v.p?v.p.h:v.c.root.rotation.y;P.set(p.x+Math.sin(h+.45*side)*2.2,1.55,p.z+Math.cos(h+.45*side)*2.2);T.set(p.x,1.38,p.z)},fov:28,k:8})}
}
const PT=new THREE.Vector3(),TT=new THREE.Vector3();
