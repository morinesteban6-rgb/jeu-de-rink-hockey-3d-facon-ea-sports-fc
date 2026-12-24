// Ouverture d'un paquet : le sachet en 3D au milieu de la salle, la déchirure, puis l'entrée du meilleur joueur.
import * as THREE from 'three';
export const W=.6,H=.84;const CUT=.855,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},out=x=>1-(1-cl(x))**3;
/** forme du sachet gonflé, soudé en haut et en bas, plissé près des soudures */
function relief(u,v){const e=Math.min(v,1-v),s=Math.min(u,1-u),puff=.085*Math.pow(sm(.045,.42,e),.7)*Math.pow(sm(0,.42,s),.75),pl=Math.exp(-Math.max(0,e-.05)*13);
  return puff+(e>.05?pl*.0075*Math.sin(u*78+Math.sin(v*21)*1.3):.0022*Math.sin(v*900))+sm(0,.1,e)*sm(0,.1,s)*.0045*(Math.sin(u*13+v*19)*Math.sin(u*7-v*23+1)+.5*Math.sin(u*31+v*11))}
export function sheet(v0,v1,nx,ny){const P=[],UV=[],I=[];for(const s of[1,-1]){const o=P.length/3;for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){const u=i/nx;let v=v0+(v1-v0)*j/ny;if((j===0&&v0>0)||(j===ny&&v1<1))v+=(i%2?.006:-.006)+.004*Math.sin(i*2.7);const e=(j===ny&&v1===1||j===0&&v0===0)&&i%2?.006:0;P.push((u-.5)*W,(v-.5)*H-(v0===0?-e:e),s*Math.max(.0012,relief(u,v)));UV.push(s>0?u:1-u,v)}
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const a=o+j*(nx+1)+i,b=a+1,c=a+nx+1,d=c+1;s>0?I.push(a,b,d,a,d,c):I.push(a,d,b,a,c,d)}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('uv',new THREE.Float32BufferAttribute(UV,2));g.setIndex(I);g.computeVertexNormals();return g}
export const glow=(frag,U)=>new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide,vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'uniform vec3 uC;uniform float uA,uT;varying vec2 vUv;'+frag});
const V=new THREE.Vector3(),T=new THREE.Vector3(),O=new THREE.Object3D(),C=new THREE.Color();
export class Opening{
  /** o : {box (élément tenu à l'écran), art (canvas du sachet), color, colors (confettis)} */
  constructor(M,o){M.op?.dispose();this.M=M;this.o=o;this.t0=performance.now();this.ph='idle';this.pt=0;this.k=0;this.want=0;this.dir=1;this.rx=this.ry=this.tx=this.ty=0;this.dark=0;this.col=new THREE.Color(o.color);const g=this.g=new THREE.Group();g.userData.noReflect=true;M.g.add(g);
    const E=M.E,a=M.a;this.keep={fov:E.cam.fov,glow:E.halo??.15,li:a.L.map(l=>l.intensity),m:M.L.map(l=>l.isLight?[l.color.clone(),l.intensity,l.position.clone()]:null),env:E.scene.environmentIntensity,dof:E.dof};
    this.U={uC:{value:this.col},uA:{value:0},uT:{value:0}};
    // halo tournant derrière le sachet ou le joueur
    this.halo=new THREE.Mesh(new THREE.PlaneGeometry(5,5),glow('void main(){vec2 c=vUv-.5;float r=length(c)*2.,a=atan(c.y,c.x);float k=pow(.5+.5*sin(a*9.+uT*.5),3.)*.6+pow(.5+.5*sin(a*14.-uT*.37+1.),4.)*.5;float f=exp(-r*3.4)*1.1+k*exp(-r*2.6)*smoothstep(0.,.18,r);gl_FragColor=vec4(uC*f*uA*(1.-smoothstep(.75,1.,r)),1.);}',this.U));this.halo.position.set(0,1.25,.1);g.add(this.halo);
    // étincelles
    const N=this.N=280;this.sp={p:new Float32Array(N*3).fill(-9),v:new Float32Array(N*3),l:new Float32Array(N),c:new Float32Array(N*3)};const pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(this.sp.p,3));pg.setAttribute('color',new THREE.BufferAttribute(this.sp.c,3));const cv=document.createElement('canvas');cv.width=cv.height=32;const x=cv.getContext('2d'),gr=x.createRadialGradient(16,16,0,16,16,16);gr.addColorStop(0,'#fff');gr.addColorStop(.3,'rgba(255,255,255,.7)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,32,32);this.tex=new THREE.CanvasTexture(cv);this.pts=new THREE.Points(pg,new THREE.PointsMaterial({size:.045,map:this.tex,vertexColors:true,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));this.pts.frustumCulled=false;g.add(this.pts);
    if(o.art)this.pack(o.art);M.op=this}
  pack(art){const t=this.map=new THREE.CanvasTexture(art);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;const m=this.mat=new THREE.MeshStandardMaterial({map:t,emissive:'#fff',emissiveMap:t,emissiveIntensity:.42,metalness:.5,roughness:.3,envMap:this.M.E.scene.environment,envMapIntensity:1.05,side:THREE.DoubleSide});const p=this.pk=new THREE.Group();this.body=new THREE.Mesh(sheet(0,CUT,36,44),m);this.strip=new THREE.Mesh(sheet(CUT,1,36,10),m);this.sb=this.strip.geometry.attributes.position.array.slice();p.add(this.body,this.strip);
    this.BU={uC:{value:this.col},uA:{value:0},uT:this.U.uT,uK:{value:0},uD:{value:1}};const f=new THREE.PlaneGeometry(W*1.7,.95);f.translate(0,.475,0);const bm=glow('uniform float uK,uD;void main(){float x=(vUv.x-.5)*1.7/mix(1.,1.7,vUv.y)+.5;float u=uD>0.?x:1.-x;float open=smoothstep(0.,.05,x)*smoothstep(0.,.05,1.-x)*(1.-smoothstep(uK-.06,uK+.02,u));float s=.65+.35*sin(x*42.+uT*3.)*sin(x*17.-uT*2.);gl_FragColor=vec4(mix(uC,vec3(1.),.35*exp(-vUv.y*7.))*open*s*pow(1.-vUv.y,2.2)*uA,1.);}',this.BU);this.beam=new THREE.Mesh(f,bm);this.beam.position.set(0,(CUT-.5)*H-.01,0);p.add(this.beam);this.g.add(p);this.ph='pack'}
  /** déchirure de 0 à 1, dans le sens du doigt */
  tear(k,dir){this.want=cl(k);if(dir&&this.k<.03)this.dir=dir}
  tilt(x,y){this.tx=x;this.ty=y}
  /** fin de la déchirure ; cb au moment de l'éclat */
  rip(cb){if(this.ph!=='pack')return;this.set('rip');this.cb=cb}
  set(p){this.ph=p;this.pt=0}
  burst(n,x,y,z,pow,up=.6){const S=this.sp;for(let i=0,k=0;i<this.N&&k<n;i++){if(S.l[i]>0)continue;k++;const a=Math.random()*6.283,b=Math.random()*2-1,q=Math.sqrt(1-b*b),v=pow*(.35+Math.random()*.9);S.p.set([x+(Math.random()-.5)*.3,y+(Math.random()-.5)*.3,z],i*3);S.v.set([Math.cos(a)*q*v,b*v+up,Math.sin(a)*q*v*.7],i*3);S.l[i]=.7+Math.random()*1.1}}
  /** entrée du joueur : il arrive dans le noir, à contre-jour ; reveal() rallume la salle */
  walk(gk,clip){this.gk=gk;this.clip=clip;this.set('walk');this.halo.position.set(.62,1.05,-1.7);this.halo.scale.setScalar(1.25)}
  reveal(){if(this.ph==='show')return;this.set('show');this.burst(150,.62,1.1,.1,2.4,1.2);this.flash=1;const n=110,m=this.conf=new THREE.InstancedMesh(new THREE.PlaneGeometry(.035,.055),new THREE.MeshBasicMaterial({side:THREE.DoubleSide}),n);this.cf=Array.from({length:n},(_,i)=>{m.setColorAt(i,C.set(this.o.colors[i%this.o.colors.length]));return[(Math.random()-.5)*4.6,2.3+Math.random()*2.6,(Math.random()-.5)*2.4-.2,Math.random()*6,2+Math.random()*5,.55+Math.random()*.4]});m.frustumCulled=false;this.g.add(m)}
  /** le sachet et le joueur laissent la place aux cartes */
  table(){this.set('table')}
  update(dt,cam){if(!this.o.box.isConnected)return this.dispose();const M=this.M,E=M.E,S=this.sp,t=(performance.now()-this.t0)/1000;this.pt+=dt;this.U.uT.value=t;const pt=this.pt,ph=this.ph,c0=M.ch[0],L0=M.list?.[0];
    // lumière de la salle
    const D={pack:.72,rip:.85,walk:.97,show:.35,table:.8,idle:.7}[ph]??.7;this.dark+=(D-this.dark)*(1-Math.exp(-dt*(ph==='show'?9:4)));const d=1-this.dark;M.a.L.forEach((l,i)=>{if(l.isLight)l.intensity=this.keep.li[i]*(.04+d)});E.scene.environmentIntensity=this.keep.env*(.12+d*.88);
    const key=M.L[0],rim=M.L[2],show=ph==='show',walk=ph==='walk';if(ph==='pack'||ph==='rip'){key.position.set(1.1,2.6,3.6);key.color.set('#fff6ea');key.intensity=19;rim.color.copy(this.col);rim.intensity=130;rim.position.set(-2,2.6,-1.6)}else{key.position.set(2.2,3.4,3.6);key.color.set('#fff3e0');const K=show?44*out(pt/.25):walk?.0:20;key.intensity=K;rim.position.set(-1.6,3.4,-3.6);rim.color.copy(this.col).lerp(C.set('#fff'),.25);rim.intensity=walk?330:show?60:50}
    // caméra
    let fov=34;P0.set(0,1.27,2.95);T.set(0,1.245,-.4);if(walk||show){const q=walk?out(pt/3.2):1,z=show?out(pt/1.1):0;P0.set(.25-.35*z,.62+.45*z,3.3-.35*q+.15*z);T.set(.05,1.16-(this.gk?.3:.06)*z,-.4);fov=36-3*z}else if(ph==='table')P0.set(0,1.45,3.5);
    const sh=ph==='rip'?Math.min(1,pt/.6)*.012:show&&pt<.4?(.4-pt)*.05:0;P0.x+=Math.sin(t*61)*sh+Math.sin(t*.4)*.03;P0.y+=Math.cos(t*53)*sh;if(cam.aspect<1.5){P0.z*=1.35}cam.position.copy(P0).applyMatrix4(M.g.matrixWorld);cam.lookAt(V.copy(T).applyMatrix4(M.g.matrixWorld));if(Math.abs(cam.fov-fov)>.01){cam.fov=fov;cam.updateProjectionMatrix()}cam.updateMatrixWorld();
    // joueur
    if(c0){const vis=walk||show;c0.root.visible=vis;if(vis&&L0){const q=walk?cl(pt/3.3):1,z=-6.6+6.4*(1-(1-q)**2);L0.x=.62;L0.z=z;L0.r=show?-.12:.06;M.clipW=this.gk?(show?{[this.clip]:1}:{gk_stand:1}):show?{[this.clip]:1}:q>.86?{idle:1}:{glide:.35,skate:.65};M.rate=show?1:.9}}
    // sachet
    if(this.pk){const p=this.pk,ent=out(pt/.9);let k=this.want;if(ph==='rip')k=cl(this.k+dt*3.6,0,1);this.k=ph==='rip'?k:this.k+(k-this.k)*(1-Math.exp(-dt*18));this.rx+=(this.ty*.32-this.rx)*(1-Math.exp(-dt*7));this.ry+=(this.tx*.6-this.ry)*(1-Math.exp(-dt*7));
      if(ph==='pack'){const e=t<.95?out(t/.95):1;p.position.set(0,1.27+(1-e)*1.1+Math.sin(t*1.5)*.012,.9);p.rotation.set(-this.rx+Math.sin(t*1.1)*.03,this.ry+(1-e)*5.4+Math.sin(t*.8)*.10,Math.sin(t*.9)*.015);p.scale.setScalar(.6+.4*e);this.U.uA.value=.17*e+this.k*.35+.05*Math.sin(t*3)}
      this.BU.uK.value=this.k*1.08;this.BU.uD.value=this.dir;this.BU.uA.value=sm(0,.12,this.k)*(ph==='rip'?1.6+pt*3:1.25);if(Math.abs(this.k-(this.lk??-1))>.004){this.lk=this.k;const a=this.strip.geometry.attributes.position,B=this.sb;for(let i=0;i<a.count;i++){const X=B[i*3],Y=B[i*3+1],Z=B[i*3+2];let u=X/W+.5;if(this.dir<0)u=1-u;const w=Math.max(0,this.k*1.3-u),r=w*w;a.setXYZ(i,X-this.dir*r*.09,Y+r*.17+w*.02,Z+w*.16+r*.12)}a.needsUpdate=true;this.strip.geometry.computeVertexNormals()}
      if(ph==='rip'){const s=this.strip,q=Math.max(0,pt-.18);s.position.set(this.dir*q*1.5,q*1.5-q*q*2.1,q*.7);s.rotation.set(q*5,q*2,-this.dir*q*7);const w=sm(.15,.8,pt);p.rotation.set(-.04+Math.sin(t*70)*.02*w,Math.sin(t*57)*.03*w,Math.sin(t*63)*.025*w);p.scale.setScalar(1+w*.12);this.mat.emissiveIntensity=.42+w*w*1.6;this.U.uA.value=.6+w*1.5;if(pt>.25&&Math.random()<.7)this.burst(3,0,1.6,.95,1,1.1);
        if(pt>.95){this.burst(220,0,1.35,1,2.6,.7);this.flash=1;this.drop=0;this.set('table');this.k=1;const f=this.cb;this.cb=null;f?.()}}
      else if(this.drop!=null){this.drop+=dt;const q=this.drop;p.visible=q<.45;p.scale.setScalar(Math.max(.01,1.12-q*2.4));p.position.y=1.27-q*q*5;this.beam.visible=this.strip.visible=false}}
    if(ph==='table')this.U.uA.value+=(.42-this.U.uA.value)*(1-Math.exp(-dt*3));if(ph==='table'){this.halo.position.set(0,1.2,-.6);this.halo.scale.setScalar(1.2)}if(walk)this.U.uA.value=.18+.55*cl(pt/3);if(show)this.U.uA.value=1.1*Math.exp(-pt*1.3)+.38;if(ph==='idle')this.U.uA.value=.2;
    this.halo.quaternion.copy(M.g.quaternion).invert().multiply(cam.quaternion);
    this.flash=Math.max(0,(this.flash||0)-dt*2.2);E.glow(.18+this.flash*.9+(ph==='rip'?pt*.5:0));E.dof=ph==='pack'||ph==='table'?.4:0;
    // étincelles et confettis
    for(let i=0;i<this.N;i++){if(!(S.l[i]>0))continue;S.l[i]-=dt;const j=i*3,dr=Math.exp(-dt*1.7);S.v[j]*=dr;S.v[j+1]=S.v[j+1]*dr-dt*1.5;S.v[j+2]*=dr;for(let a=0;a<3;a++)S.p[j+a]+=S.v[j+a]*dt;const f=Math.max(0,S.l[i])*1.4;S.c[j]=(this.col.r*.7+.3)*f;S.c[j+1]=(this.col.g*.7+.3)*f;S.c[j+2]=(this.col.b*.7+.3)*f;if(S.l[i]<=0)S.p[j+1]=-9}
    this.pts.geometry.attributes.position.needsUpdate=true;this.pts.geometry.attributes.color.needsUpdate=true;
    if(this.conf){this.conf.visible=show;if(show){this.cf.forEach((c,i)=>{c[1]-=c[5]*dt;if(c[1]<.01){c[1]=.01}else{c[3]+=c[4]*dt}O.position.set(c[0]+Math.sin(c[3]*.7)*.08,c[1],c[2]);O.rotation.set(c[1]<=.01?1.57:c[3],c[3]*.6,0);O.updateMatrix();this.conf.setMatrixAt(i,O.matrix)});this.conf.instanceMatrix.needsUpdate=true}}}
  dispose(){const M=this.M,E=M.E,K=this.keep;M.op=null;M.clipW=null;M.rate=null;this.g.removeFromParent();this.g.traverse(m=>{m.geometry?.dispose();if(m.material)m.material.dispose()});this.conf?.dispose();this.map?.dispose();this.tex.dispose();M.a.L.forEach((l,i)=>{if(l.isLight)l.intensity=K.li[i]});M.L.forEach((l,i)=>{const k=K.m[i];if(k){l.color.copy(k[0]);l.intensity=k[1];l.position.copy(k[2])}});E.scene.environmentIntensity=K.env;E.glow(K.glow);E.dof=K.dof;for(const c of M.ch)c.root.visible=true;for(const o of M.list||[]){delete o.x;delete o.z}M.key='';this.o.end?.()}
}
const P0=new THREE.Vector3();
