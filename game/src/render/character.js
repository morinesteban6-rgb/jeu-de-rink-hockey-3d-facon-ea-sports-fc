// Personnage 3D : assemble corps, tenue, équipement, coiffure sur un squelette partagé ; choisit les animations selon le jeu.
import * as THREE from 'three'; import {A} from './assets.js'; import {Animator,CLIPS} from './anim.js'; import {kitTexture,fabricNormal} from './kit.js';
import {clamp,wrap,hyp} from '../sim/const.js';
const mats=new Map();const mk=(k,f)=>{if(!mats.has(k))mats.set(k,f());return mats.get(k)};
export const HEADS=['v0','v1','v2','v3','v4','v5','v6','v7'];
function hairMat(col){return mk('hair'+col.join(),()=>{const m=new THREE.MeshStandardMaterial({color:new THREE.Color(...col).multiplyScalar(1.25),roughness:.62,side:THREE.DoubleSide});m.onBeforeCompile=s=>{s.vertexShader='attribute vec3 hcol;varying vec3 vH;varying vec2 vHu;\n'+s.vertexShader.replace('#include <uv_vertex>','#include <uv_vertex>\nvH=hcol;vHu=uv;');
    s.fragmentShader='varying vec3 vH;varying vec2 vHu;\nfloat hh(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}\nfloat hn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\nfloat st=hn(vHu*vec2(260.,34.))*.65+hn(vHu*vec2(120.,60.))*.35;if(vH.x*.62+(1.-vH.z)*1.05>st+.16)discard;diffuseColor.rgb*=vH.y*(.62+.65*st);')};m.customProgramCacheKey=()=>'hair';return m})}
const skinMat=(v,lod)=>mk('skin'+v,()=>{const src=A.chars.parts['head_'+v][0].mat;const m=new THREE.MeshStandardMaterial({map:src.map,roughness:.56,metalness:0});m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>','outgoingLight+=diffuseColor.rgb*vec3(.10,.028,.016)*(1.-abs(dot(normalize(vViewPosition),normal)))*2.;\n#include <opaque_fragment>')};return m});
const gearMat=n=>mk(n,()=>new THREE.MeshStandardMaterial({vertexColors:true,roughness:n==='metal'?.28:.52,metalness:n==='metal'?.9:0}));
/** patins des joueurs : surtout blancs, quelques bleus et noirs */
const BOOTS=['#f1f2f3','#eceef0','#2c5fa8','#f1f2f3','#e9ebee','#23262c','#f1f2f3'];
const visorMat=()=>mk('visor',()=>new THREE.MeshStandardMaterial({color:'#dfeaf2',transparent:true,opacity:.20,roughness:.08,metalness:.1,side:THREE.DoubleSide,depthWrite:false}));
const teamMat=c=>mk('team'+c,()=>new THREE.MeshStandardMaterial({color:c,vertexColors:true,roughness:.5}));
function geo(g){if(!g.userData.ok){g.userData.ok=1;if(g.attributes.color){const c=g.attributes.color;const a=new Float32Array(c.count*3);for(let i=0;i<c.count;i++){a[i*3]=c.getX(i);a[i*3+1]=c.getY(i);a[i*3+2]=c.getZ(i)}g.setAttribute('hcol',new THREE.BufferAttribute(a,3))}}return g}
function stickGeo(n){return mk('sg'+n,()=>{const o=A.props[n],L=[];o.traverse(c=>{if(c.isMesh){const g=c.geometry.clone();g.rotateX(Math.PI/2);L.push(g)}});return L})}
/** crosse en bois clair, comme les vraies : fil du bois, bouchon et modèle à la couleur du club */
function stickMat(team){const col=team?team.colors[0]:'#c4182b',k2=team?team.colors[1]:'#fff';return mk('sm'+col+k2,()=>{const W=1024,H=128,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d');let s=7;const R=()=>(s=(s*16807)%2147483647)/2147483647;
  g.fillStyle='#dfb989';g.fillRect(0,0,W,H);for(let i=0;i<150;i++){const y=R()*H,x=R()*W,l=150+R()*600;g.strokeStyle=R()<.5?`rgba(150,98,48,${.10+R()*.16})`:`rgba(255,232,196,${.10+R()*.2})`;g.lineWidth=.6+R()*1.6;g.beginPath();g.moveTo(x-l/2,y);g.quadraticCurveTo(x,y+(R()-.5)*7,x+l/2,y+(R()-.5)*3);g.stroke()}
  const v=(x,a)=>{const n=parseInt(x.slice(1),16);return((n>>16)*.3+(n>>8&255)*.59+(n&255)*.11)>a},cap=/^#[0-9a-f]{6}$/i.test(col)&&v(col,215)?k2:col;
  // deux faces : la face basse se lit de la pointe vers le manche, la face haute du manche vers la pointe
  for(const up of[0,1]){const y=up?32:96,X=u=>up?u*W:(1-u)*W,a=X(0),b=X(.028);g.fillStyle=cap;g.fillRect(Math.min(a,b),up?0:64,Math.abs(a-b),64);
    g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.font='italic 800 36px "Barlow Condensed",sans-serif';g.lineWidth=7;g.strokeStyle='#14110e';g.save();g.translate(X(.645),y+1);g.scale(-1,1);g.strokeText('RINK PRO',0,0);g.fillStyle=cap;g.fillText('RINK PRO',0,0);g.restore();}
  const t=new THREE.CanvasTexture(c);t.flipY=false;t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return new THREE.MeshStandardMaterial({map:t,roughness:.42})})}
let blobT=null;const blob=()=>blobT||(blobT=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d'),G=g.createRadialGradient(64,64,4,64,64,62);G.addColorStop(0,'rgba(0,0,0,.62)');G.addColorStop(.5,'rgba(0,0,0,.25)');G.addColorStop(1,'rgba(0,0,0,0)');g.fillStyle=G;g.fillRect(0,0,128,128);return new THREE.CanvasTexture(c)})());
export class Character{
  constructor(o={}){this.root=new THREE.Group();const R=A.chars;this.bones=R.rest.map((r,i)=>{const b=new THREE.Bone();b.name=R.names[i];b.position.copy(r.p);b.quaternion.copy(r.q);return b});R.rest.forEach((r,i)=>{if(r.parent>=0)this.bones[r.parent].add(this.bones[i])});this.lodd=!!o.lod;this.rig=new THREE.Group();this.rig.add(this.bones[0]);this.root.add(this.rig);
    this.skel=new THREE.Skeleton(this.bones,(this.lodd?A.lod:R).inv.map(m=>m.clone()));this.anim=new Animator(this.bones);this.meshes=[];this.shadow=o.shadow!==false;
    if(o.blob!==false){const m=new THREE.Mesh(mk('blobg',()=>new THREE.PlaneGeometry(1.5,1.5).rotateX(-Math.PI/2)),mk('blobm',()=>new THREE.MeshBasicMaterial({map:blob(),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2})));m.position.y=.004;m.renderOrder=1;m.userData.noReflect=true;this.root.add(m);this.blob=m}}
  part(name,mat){const P=(this.lodd?A.lod:A.chars).parts[name];if(!P)return;for(const p of P){const m=new THREE.SkinnedMesh(geo(p.geo),typeof mat==='function'?mat(p.mat.name):mat);m.bind(this.skel,new THREE.Matrix4());m.frustumCulled=false;m.castShadow=this.shadow&&this.lodd;m.receiveShadow=!this.lodd;m.name=name;if(!this.lodd)m.userData.noReflect=true;this.rig.add(m);this.meshes.push(m)}if(!this.lodd)for(const p of A.lod.parts[name]||[]){/* modèle allégé : ombres et reflets */const m=new THREE.SkinnedMesh(geo(p.geo),typeof mat==='function'?mat(p.mat.name):mat);m.bind(this.skel,new THREE.Matrix4());m.frustumCulled=false;m.castShadow=this.shadow;m.name=name;const G=p.geo;m.onBeforeRender=()=>{if(!A.refl)G.setDrawRange(0,0)};m.onAfterRender=()=>G.setDrawRange(0,Infinity);this.rig.add(m);this.meshes.push(m)}}
  /** o : {kind:'field'|'gk'|'ref'|'coach'|'sub', team, kit, num, name, head, hair} */
  dress(o){for(const m of this.meshes)this.rig.remove(m);this.meshes=[];if(this.stick){this.bones[A.chars.names.indexOf('stick')].remove(this.stick);this.stick=null}this.o=o;const v=o.head||'v0',h=A.heads[v],sk=skinMat(v);this.scale=o.height?o.height/178:1;this.rig.scale.setScalar(this.scale);
    this.part('head_'+v,sk);if(h.style!=='bald'&&o.kind!=='gk')this.part('hair_'+v,hairMat(o.hair||h.hair));const accent=o.team?o.team.colors[0]:'#222';
    const boot=BOOTS[(o.num||0)%BOOTS.length],gm=n=>n==='visor'?visorMat():n==='team'?teamMat(o.kind==='gk'?accent:boot):gearMat(n);
    const cloth=(t)=>{const m=new THREE.MeshStandardMaterial({map:t,roughness:.80,side:THREE.DoubleSide,normalMap:fabricNormal(),normalScale:new THREE.Vector2(.55,.55)});return m};
    if(o.kind==='field'||o.kind==='sub'||o.kind==='gk'){const g=o.kind==='gk',t=kitTexture(o.team,o.kit,o.num,o.name,g,this.lodd?512:o.hi?1024:1024),m=cloth(t);this.part(g?'gk_shirt':'kit_shirt',m);this.part(g?'gk_shorts':'kit_shorts',m);this.part('kit_socks',m);this.part(g?'gear_gk':'gear_field',gm);if(!g)this.part('limbs',sk);if(o.kind!=='sub')this.addStick(g)}
    else{const c=o.kind==='ref'?'#f4682c':o.team?o.team.colors[0]:'#1b2a4a';this.part('jacket',new THREE.MeshStandardMaterial({color:c,roughness:.8,side:THREE.DoubleSide,normalMap:fabricNormal()}));this.part('pants',new THREE.MeshStandardMaterial({color:'#14161b',roughness:.85,side:THREE.DoubleSide,normalMap:fabricNormal()}));this.part('hands',sk);this.part('gear_shoes',gm)}return this}
  addStick(g){const G=new THREE.Group();const m=stickMat(this.o.team);for(const a of stickGeo(g?'stick_gk':'stick')){const k=new THREE.Mesh(a,m);k.castShadow=this.shadow;G.add(k)}this.stick=G;this.bones[A.chars.names.indexOf('stick')].add(G)}
  place(x,z,h,y=0){this.root.position.set(x,y,z);this.root.rotation.y=h}
  dispose(){this.root.removeFromParent();for(const m of this.meshes)if(m.material.map&&m.name.includes('kit'))m.material.dispose();this.skel.dispose()}
}
// --------------------------------------------------------- pilote : état du simulateur -> animation
const bl=new THREE.Vector3();
const LOW=1;
export class PlayerView{
  constructor(p,ch){this.p=p;this.c=ch;this.lastAct=null;this.lastSave=null;this.cel=false;this.roll=0;this.pitch=0;this.slide=0;this.vis=1;this.px=p.x;this.pz=p.z;this.fell=false}
  update(dt,m,cam){const p=this.p,a=this.c.anim,b=m.ball,sp=p.speed(),f=p.fwd(),fw=p.vx*f[0]+p.vz*f[1],r=p.right(),lat=p.vx*r[0]+p.vz*r[1];this.c.root.visible=!p.off;if(p.off)return;const T={};const own=m.owner===p;let rate=.9;
    if(p.gk){const q=clamp(Math.abs(lat)/1.2,0,1),far=hyp(b.x-p.x,b.z-p.z)>19&&!m.shot;if(far){T.gk_stand=1;rate=.8}else{T.gk_idle=1-q;T.gk_move=q;rate=1.1+Math.abs(lat)*.5}
      if(p.save&&p.save!==this.lastSave){const s=p.save;a.play(s.kind,{from:.10,speed:1.15,fade:.055})}this.lastSave=p.save;const ds=p.save?clamp(p.save.dz,-.62,.62)*clamp(p.save.t*7,0,1)*clamp((.85-p.save.t)*3,0,1):0;this.slide+=(ds-this.slide)*(1-Math.exp(-dt*22))}
    else{this.slide=0;const s01=clamp(sp/7.6,0,1),push=hyp(p.want.x,p.want.z)>.25;if(fw<-.6&&sp>.8){T.back=1;rate=.55+sp*.13}
      else if(p.braking&&sp>1.8){T.brake=1;a.wasBrake=1}
      else{const turn=clamp((Math.abs(p.lean)-.32)*2.2,0,1)*clamp((sp-2)/2,0,1);const idle=clamp(1-sp/1.3,0,1),defn=!own&&m.lastTeam!==p.team&&sp<3?1:0;T[defn?'ready':'idle']=idle;const go=(1-idle)*(1-turn);if(turn>.02)T[p.lean>0?'turn_l':'turn_r']=turn*(1-idle);const gl=push?0:.85;T.glide=go*gl;const spr=p.want.sprint?clamp((sp-5)/2,0,1):0;const base=own?'carry':'skate';T.sprint=go*(1-gl)*spr;T[base]=(T[base]||0)+go*(1-gl)*(1-spr);rate=.52+sp*.095}}
    if(p.act&&p.act!==this.lastAct){const A_=p.act,k={gk_clear:'gk_clear'}[A_.kind]||A_.kind,c=CLIPS[k];if(c){const lead=A_.ev/c.dur;a.play(k,{from:Math.max(0,c.ev-lead),fade:Math.min(.07,A_.ev*.7),lower:p.gk||['poke','block','duel'].includes(k)?undefined:1-clamp((sp-1.5)/4,0,.85)})}}
    this.lastAct=p.act;
    if(p.fallT>0&&!this.fell){this.fell=true;a.play('fall',{fade:.10})}if(p.fallT<=0)this.fell=false;
    // célébrations
    if(p.celeb&&!this.cel){this.cel=true;const c=p.celeb;this.celK=c.main?['cele_slide','cele_plane','cele_arms','cele_fist'][c.kind]:['cele_arms','cele_fist','cele_arms','clap'][c.kind];a.play(this.celK,{dur:4.6,fade:.25,lower:this.celK==='cele_plane'||this.celK==='cele_fist'?.25:undefined})}if(!p.celeb&&this.cel){this.cel=false;a.stop()}
    if(m.state==='goal'&&!p.celeb&&!p.gk&&!this.sad){this.sad=true;a.play('sad',{dur:4,fade:.4,lower:.9})}if(m.state!=='goal'&&this.sad){this.sad=false;a.stop()}
    // préparation du tir (bouton maintenu)
    if(p.charging>0&&own){if(!a.act||a.act.name!=='shot_slap'){a.play('shot_slap',{from:.05,fade:.12,lower:.35});a.act.held=true}a.act.ph=.05+.34*Math.min(1,p.charging*1.3)}else if(a.act&&a.act.held){a.act.held=false;if(!p.act)a.stop()}
    const dx=b.x-this.px-0,dz=b.z-this.pz,ch=Math.cos(p.h),sh=Math.sin(p.h),lx=dx*ch-dz*sh,lz=dx*sh+dz*ch,d=hyp(dx,dz);const o={look:d>.4?Math.atan2(lx,lz):0,lookW:p.celeb?0:.8,two:!p.gk};
    if(!p.gk&&p.human&&p.stickAim&&!own&&!p.act){const s=p.stickAim,qx=s.x*ch-s.z*sh,qz=s.x*sh+s.z*ch,an=clamp(Math.atan2(qx,qz),-1.25,1.15),R_=1.2;bl.set(Math.sin(an)*R_,.03,Math.cos(an)*R_-.10).divideScalar(this.c.scale);o.blade=bl;o.toe=0;o.bladeW=1}
    else if(!p.gk){const near=!own&&d<2.1&&b.y<.7&&lz>.05&&(m.passTo===p||m.lastTeam!==p.team||!m.owner);if(own||near){const s=own?p.side:clamp(lx,-1,1);const reach=clamp(hyp(lx,lz),.62,1.35),an=clamp(Math.atan2(lx,lz),-1.0,.95);bl.set(Math.sin(an)*reach+(s>0?.075:-.03)*1,Math.min(b.y,.5)-.01,Math.cos(an)*reach-.10).divideScalar(this.c.scale);o.blade=bl;o.toe=s>0?-.55:.35;o.bladeW=own?1:clamp((2.1-d)*1.4,0,1)}}
    a.update(dt,T,rate,o);this.roll+=(-p.lean*.16*(p.gk?0:1)-this.roll)*(1-Math.exp(-dt*8));this.px=p.x;this.pz=p.z;const c=this.c;c.place(p.x+r[0]*-this.slide*0+Math.cos(p.h)*0,p.z,p.h);if(p.gk&&this.slide){c.root.position.z+=this.slide*.6}c.rig.rotation.z=this.roll}
}
