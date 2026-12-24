// Animateur : mélange des actions Blender, IK temps réel des deux mains sur la crosse, lame collée à la balle, regard.
import * as THREE from 'three'; import {A} from './assets.js';
const V=()=>new THREE.Vector3(),Q=()=>new THREE.Quaternion(),M=()=>new THREE.Matrix4();
export let CLIPS=null,B={},NB=0; let REST,GR,PAR;
const b2g=a=>new THREE.Vector3(a[0],a[2],-a[1]);
export function initAnim(){const R=A.chars;NB=R.names.length;R.names.forEach((n,i)=>B[n]=i);PAR=R.rest.map(r=>r.parent);REST=R.rest;
  // rotations de repos en repère personnage
  const gq=[],gp=[];for(let i=0;i<NB;i++){const p=PAR[i];gq[i]=REST[i].q.clone();gp[i]=REST[i].p.clone();if(p>=0){gp[i].applyQuaternion(gq[p]).add(gp[p]);gq[i].premultiply(gq[p])}}REST.gq=gq;REST.gp=gp;
  CLIPS={};for(const c of A.anim.animations){const meta=A.animMeta.clips[c.name];if(!meta)continue;const N=Math.max(2,Math.round(meta.dur*30)),q=new Float32Array((N+1)*NB*4),pv=new Float32Array((N+1)*3),st=new Float32Array((N+1)*3);for(let f=0;f<=N;f++)for(let i=0;i<NB;i++)REST[i].q.toArray(q,(f*NB+i)*4);
    for(let f=0;f<=N;f++){REST[B.pelvis].p.toArray(pv,f*3);REST[B.stick].p.toArray(st,f*3)}
    for(const t of c.tracks){const k=t.name.lastIndexOf('.'),b=B[t.name.slice(0,k)],pr=t.name.slice(k+1);if(b==null)continue;const I=t.createInterpolant();for(let f=0;f<=N;f++){const r=I.evaluate(Math.min(f/30,t.times[t.times.length-1]));if(pr==='quaternion')for(let j=0;j<4;j++)q[(f*NB+b)*4+j]=r[j];else if(pr==='position'){const D=b===B.pelvis?pv:b===B.stick?st:null;if(D)for(let j=0;j<3;j++)D[f*3+j]=r[j]}}}
    CLIPS[c.name]={n:N,q,pv,st,dur:meta.dur,loop:meta.loop,ev:meta.event??.5}}
  GR={};const S=A.animMeta;for(const s of['l','r']){const g=S.grip[s],h=b2g(S.skeleton['hand_'+s][0]);GR[s]={off:b2g(g.point).sub(h),axis:b2g(g.axis).normalize(),fwd:b2g(g.fwd).normalize(),h,sh:b2g(S.skeleton['upperarm_'+s][0]),el:b2g(S.skeleton['lowerarm_'+s][0])};const r=GR[s];r.L1=r.el.distanceTo(r.sh);r.L2=r.h.distanceTo(r.el);r.r0=V().crossVectors(V().subVectors(r.el,r.sh),V().subVectors(r.h,r.el)).normalize();r.fu=frame(V().subVectors(r.el,r.sh),r.r0,Q());r.fl=frame(V().subVectors(r.h,r.el),r.r0,Q());r.fh=frame(r.axis,r.fwd,Q())}}
const m4=M(),x1=V(),y1=V(),z1=V();
function frame(d,n,out){x1.copy(d).normalize();y1.copy(n).addScaledVector(x1,-n.dot(x1)).normalize();z1.crossVectors(x1,y1);m4.makeBasis(x1,y1,z1);return out.setFromRotationMatrix(m4)}
export const HANDS2=new Set(['idle','ready','skate','sprint','carry','glide','back','turn_l','turn_r','brake','pass','shot_wrist','shot_slap','shot_lob','shot_back','shot_one','miss_knees','receive','duel','block','carry_idle','carry_run','dek_l','dek_r','dek_back']);
const t1=V(),t2=V(),t3=V(),t4=V(),t5=V(),t6=V(),q1=Q(),q2=Q(),q3=Q(),q4=Q(),hp=V(),wr=V();
export class Pose{constructor(){this.q=new Float32Array(NB*4);this.pv=new Float32Array(3);this.st=new Float32Array(3);this.w=0}
  clear(){this.q.fill(0);this.pv.fill(0);this.st.fill(0);this.w=0}
  add(c,ph,w,mask){if(w<=.002)return;ph=c.loop?ph-Math.floor(ph):Math.min(Math.max(ph,0),1);const x=ph*c.n,f=Math.min(Math.floor(x),c.n-1),k=x-f,a=f*NB*4,b=a+NB*4,Q_=this.q;
    for(let i=0;i<NB;i++){const o=i*4,wi=mask?w*mask[i]:w;if(wi<=0)continue;let d=0;const q=c.q;for(let j=0;j<4;j++)d+=Q_[o+j]*q[a+o+j];const s=(d<0?-1:1)*wi;for(let j=0;j<4;j++)Q_[o+j]+=s*(q[a+o+j]*(1-k)+q[b+o+j]*k)}
    for(let j=0;j<3;j++){this.pv[j]+=w*(c.pv[f*3+j]*(1-k)+c.pv[f*3+3+j]*k);this.st[j]+=w*(c.st[f*3+j]*(1-k)+c.st[f*3+3+j]*k)}this.w+=w}
  norm(){for(let i=0;i<NB;i++){const o=i*4;let l=Math.hypot(this.q[o],this.q[o+1],this.q[o+2],this.q[o+3]);if(l<1e-6){this.q[o+3]=1;l=1}for(let j=0;j<4;j++)this.q[o+j]/=l}const w=this.w||1;for(let j=0;j<3;j++){this.pv[j]/=w;this.st[j]/=w}this.w=1}
  mix(p,w,lower){for(let i=0;i<NB;i++){const k=lower&&LOW.has(i)?w*lower:w,o=i*4;let d=0;for(let j=0;j<4;j++)d+=this.q[o+j]*p.q[o+j];const s=d<0?-1:1;let l=0;for(let j=0;j<4;j++){this.q[o+j]=this.q[o+j]*(1-k)+s*p.q[o+j]*k;l+=this.q[o+j]**2}l=Math.sqrt(l)||1;for(let j=0;j<4;j++)this.q[o+j]/=l}const kp=lower!=null?w*lower:w;for(let j=0;j<3;j++){this.pv[j]+=(p.pv[j]-this.pv[j])*kp;this.st[j]+=(p.st[j]-this.st[j])*w}}}
let LOW=new Set();
export class Animator{
  constructor(bones){this.b=bones;this.base=new Pose();this.over=new Pose();this.W={};this.act=null;this.ph=Math.random();this.gq=REST.map(()=>Q());this.gp=REST.map(()=>V());this.follow=0;this.look=0;this.lookP=0;if(!LOW.size)for(const n of['pelvis','thigh_l','calf_l','foot_l','thigh_r','calf_r','foot_r'])LOW.add(B[n])}
  play(name,o={}){const c=CLIPS[name];if(!c)return;this.act={c,name,ph:o.from||0,speed:(o.speed||1)/c.dur,w:0,hold:o.hold||0,fade:o.fade||.09,out:false,lower:o.lower,loops:c.loop,until:o.dur||0,t:0}}
  stop(){if(this.act)this.act.out=true}
  /** targets : {clip:poids} ; rate : vitesse de phase ; o.blade : cible locale de la lame ; o.look : direction locale du regard */
  update(dt,targets,rate,o={}){const W=this.W;for(const k in targets)if(!(k in W))W[k]=0;let s=0;const k=1-Math.exp(-dt*(o.snap||8));for(const n in W){W[n]+=((targets[n]||0)-W[n])*k;if(W[n]<.004&&!targets[n])delete W[n];else s+=W[n]}
    this.ph+=dt*rate;const P=this.base;P.clear();for(const n in W)P.add(CLIPS[n],n==='idle'||n==='gk_idle'||n==='glide'||n==='ready'?this.ph*.35+.1:this.ph,W[n]/s);P.norm();let two=o.two!==false?1:0,ow=0,one=(W.carry_run||0)/s;/* une main */
    const a=this.act;if(a){a.t+=dt;if(!a.held)a.ph+=dt*a.speed;const end=a.until?a.t>=a.until:!a.loops&&a.ph>=1-a.fade*a.speed*1.6;if(end)a.out=true;one*=1-a.w;a.w+=((a.out?0:1)-a.w)*(1-Math.exp(-dt/(a.out?a.fade*1.3:a.fade)));this.over.clear();this.over.add(a.c,a.ph,1);this.over.norm();P.mix(this.over,a.w,a.lower);ow=a.w;if(!HANDS2.has(a.name))two*=1-a.w;if(a.out&&a.w<.02)this.act=null}
    // pose locale -> repère personnage
    const gq=this.gq,gp=this.gp;for(let i=0;i<NB;i++){const o4=i*4;q1.set(P.q[o4],P.q[o4+1],P.q[o4+2],P.q[o4+3]);this.b[i].quaternion.copy(q1);if(i===B.pelvis)this.b[i].position.fromArray(P.pv);else if(i===B.stick)this.b[i].position.fromArray(P.st)}
    this.fk();
    // regard vers la balle
    if(o.look!=null){const w=o.lookW??.75;this.look+=(Math.max(-1.05,Math.min(1.05,o.look))*w-this.look)*(1-Math.exp(-dt*7));for(const[n,k]of[['neck_01',.4],['head',.6]]){const i=B[n];q1.setFromAxisAngle(UP,this.look*k);gq[i].premultiply(q1);this.toLocal(i)}this.fk()}
    // lame au contact de la balle
    const bl=o.blade,fw=bl&&two>.5&&(ow<.25||a&&(a.name==='receive'||a.name.startsWith('dek_')))?(o.bladeW??1):0;this.follow+=(fw-this.follow)*(1-Math.exp(-dt*(fw>this.follow?13:16)));
    const si=B.stick;if(this.follow>.01&&(bl||this.lastBl)){if(bl){this.lastBl=this.lastBl||V();this.lastBl.copy(bl)}const T=this.lastBl;t1.set(0,1,0).applyQuaternion(gq[si]);t2.set(0,0,1).applyQuaternion(gq[si]);t3.copy(gp[si]);const LB=.905;t4.copy(t3);const yy=T.y+.035;t5.set(T.x,yy,T.z);t6.subVectors(t5,t4);const d=t6.length();t6.divideScalar(d||1);t4.copy(t5).addScaledVector(t6,-LB);const lift=t4.y-t3.y;t4.lerp(t3,.0);/* pointe vers l'avant */t2.set(o.toe||0,0,1).normalize();const f=this.follow;q2.copy(gq[si]);basisYZ(t6,t2,q3);gq[si].copy(q2.slerp(q3,f));gp[si].lerpVectors(t3,t4,f);this.b[si].position.copy(gp[si]).sub(gp[0]);this.toLocal(si)}
    if(two>.02){/* tir : main basse plus loin sur le manche */const ec=a&&/^shot_(slap|one|wrist)$/.test(a.name)?.12*a.w:0;if(one<.98)this.hand('l',two*(1-one));this.hand('r',two,.33-.21*one+ec)}
    this.b[0].updateMatrixWorld(true)}
  fk(){const gq=this.gq,gp=this.gp;for(let i=0;i<NB;i++){const p=PAR[i],b=this.b[i];if(p<0){gq[i].copy(b.quaternion);gp[i].copy(b.position)}else{gq[i].copy(gq[p]).multiply(b.quaternion);gp[i].copy(b.position).applyQuaternion(gq[p]).add(gp[p])}}}
  toLocal(i){const p=PAR[i];q4.copy(this.gq[p]).invert().multiply(this.gq[i]);this.b[i].quaternion.copy(q4)}
  hand(s,w,g=.33){const G=GR[s],sx=s==='l'?1:-1,gq=this.gq,gp=this.gp,si=B.stick,iu=B['upperarm_'+s],il=B['lowerarm_'+s],ih=B['hand_'+s],cl=B['clavicle_'+s];const d=t1.set(0,1,0).applyQuaternion(gq[si]).clone();const grip=t2.copy(gp[si]).addScaledVector(d,s==='l'?.07:g).clone();const sh=gp[iu];
    q1.copy(gq[B.spine_03]).multiply(q2.copy(REST.gq[B.spine_03]).invert());const pole=t3.set(.75*sx,-.75,-.35).applyQuaternion(q1).clone();wr.copy(grip);let el;
    for(let k=0;k<3;k++){el=ik(sh,G.L1,G.L2,wr,pole);t4.subVectors(grip,el).normalize();frame(d,t4,q2);q3.copy(q2).multiply(q4.copy(G.fh).invert());t5.copy(G.off).applyQuaternion(q3);wr.copy(grip).sub(t5)}
    el=ik(sh,G.L1,G.L2,wr,pole);const w2=ik.w;t4.subVectors(el,sh);t5.subVectors(w2,el);t6.crossVectors(t4,t5);const n=t6.clone();
    const R=(i,dir,fr)=>{frame(dir,n,q1);q1.multiply(q2.copy(fr).invert()).multiply(REST.gq[i]);if(w<.99)q1.slerp(gq[i],1-w);return q1.clone()};const a=t4.clone(),b=t5.clone();gq[iu].copy(R(iu,a,G.fu));this.toLocal(iu);gq[il].copy(R(il,b,G.fl));this.toLocal(il);q1.copy(q3).multiply(REST.gq[ih]);if(w<.99)q1.slerp(gq[ih],1-w);gq[ih].copy(q1);this.toLocal(ih)}
  snapshot(arr,o){for(let i=0;i<NB;i++){this.b[i].quaternion.toArray(arr,o+i*4)}this.b[B.pelvis].position.toArray(arr,o+NB*4);this.b[B.stick].position.toArray(arr,o+NB*4+3)}
  static SIZE(){return NB*4+6}
  restore(a,o,b,o2,k){for(let i=0;i<NB;i++){q1.fromArray(a,o+i*4);q2.fromArray(b,o2+i*4);this.b[i].quaternion.copy(q1.slerp(q2,k))}const e=NB*4;this.b[B.pelvis].position.fromArray(a,o+e).lerp(t1.fromArray(b,o2+e),k);this.b[B.stick].position.fromArray(a,o+e+3).lerp(t1.fromArray(b,o2+e+3),k)}
}
const UP=new THREE.Vector3(0,1,0),ke=V(),kw=V(),ku=V(),kp=V();
function ik(a,L1,L2,t,pole){ku.subVectors(t,a);const D=ku.length(),D2=Math.min(Math.max(D,Math.abs(L1-L2)+.01),(L1+L2)*.998);ku.divideScalar(D||1);kp.copy(pole).addScaledVector(ku,-pole.dot(ku)).normalize();const c=(L1*L1+D2*D2-L2*L2)/(2*L1*D2),s=Math.sqrt(Math.max(0,1-c*c));ke.copy(a).addScaledVector(ku,c*L1).addScaledVector(kp,s*L1);kw.copy(a).addScaledVector(ku,D2);ik.w=kw;return ke}
function basisYZ(y,z,out){y1.copy(y).normalize();z1.copy(z).addScaledVector(y1,-z.dot(y1)).normalize();x1.crossVectors(y1,z1);m4.makeBasis(x1,y1,z1);return out.setFromRotationMatrix(m4)}
