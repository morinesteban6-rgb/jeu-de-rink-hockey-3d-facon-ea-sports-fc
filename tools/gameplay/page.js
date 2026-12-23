// horloge virtuelle + pilote « joueur au téléphone » : tout passe par de vrais appuis sur les commandes tactiles
window.__pn=performance.now.bind(performance);window.virt=(seed)=>{const V=window.V={t:100000,q:[],id:1e6,log:[],t0:0};performance.now=()=>V.t;const D0=Date.now(),t0=V.t;Date.now=()=>D0+V.t-t0;
 window.setTimeout=(f,ms=0,...a)=>{V.q.push({id:++V.id,at:V.t+ms,f:()=>f(...a)});return V.id};window.clearTimeout=i=>{V.q=V.q.filter(e=>e.id!==i)};
 let s=seed>>>0;V.free=f=>f();V.rnd=()=>{s=(s+0x6D2B79F5)|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 V.step=ms=>{V.t+=ms;for(;;){const r=V.q.filter(e=>e.at<=V.t).sort((a,b)=>a.at-b.at)[0];if(!r)break;V.q.splice(V.q.indexOf(r),1);r.f()}};
 V.css=ms=>{for(const a of document.getAnimations()){if(a.playState!=='paused')a.pause();const e=a.effect.getComputedTiming().endTime,t=(a.currentTime||0)+ms;if(t>=e)a.finish();else a.currentTime=t}};
 Element.prototype.setPointerCapture=()=>{};
 const A=app.audio;A.ctx={currentTime:0,state:'running',suspend(){return Promise.resolve()},resume(){return Promise.resolve()}};A.crowdOn=true;for(const k of['hit','stick','trap','dribble','save','whistle','horn','scrape','roll','skates','push','crowd','roar','chant'])A[k]=(...a)=>{V.log.push([+(V.t-V.t0).toFixed(1),k,a])};A.ui=A.setVol=A.music=()=>{}};
window.pilote=()=>{const S=app.session,m=S.m,el=q=>document.querySelector(q),hyp=Math.hypot;const pe=(e,t,id,x,y)=>e.dispatchEvent(new PointerEvent(t,{pointerId:id,clientX:x,clientY:y,bubbles:true,cancelable:true}));
 let jx=0,jy=0,tx=0,ty=0,dl=0,on=false,pad=null,btn=null,cool=0,aim=null,r=()=>Math.random();const O={x:128,y:innerHeight-112};
 const joy=(x,y)=>{const z=el('.joyz');if(!z)return;const l=hyp(x,y);if(l<.08){if(on){pe(z,'pointerup',11,O.x,O.y);on=false}return}if(!on){pe(z,'pointerdown',11,O.x,O.y);on=true}pe(z,'pointermove',11,O.x+x*46,O.y+y*46)};
 const press=(k,n)=>{const b=el(`.tb[data-a="${k}"]`);if(!b||b.hidden||btn)return;const q=b.getBoundingClientRect();pe(b,'pointerdown',12,q.x+q.width/2,q.y+q.height/2);btn={b,n}};
 // suite de positions du pouce sur le pavé crosse : [x,y,nb d'images]
 const crosse=l=>{if(!pad)pad={l:l.slice(),c:0,d:false}};const padStep=()=>{const e=el('.crs');if(!e){pad=null;return}const q=e.getBoundingClientRect(),cx=q.x+q.width/2,cy=q.y+q.height/2;if(!pad.d){pe(e,'pointerdown',13,cx,cy);pad.d=true}const c=pad.l[0];if(!c){pe(e,'pointerup',13,cx,cy);pad=null;return}pe(e,'pointermove',13,cx+c[0]*46,cy+c[1]*46);if(++pad.c>=c[2]){pad.l.shift();pad.c=0}};
 return()=>{if(S.seq!=='play'||S.v.play||S.paused){joy(0,0);if(pad){pad.l=[];padStep()}return}
  const t=m.teams[0],p=t.ctrl,d=t.dir,b=m.ball;cool--;if(p&&!p.off&&--dl<=0){dl=8+r()*6|0;const own=m.owner===p;let x=0,z=0,k=1;const foe=m.teams[1].on.filter(q=>!q.gk);let e=null,ed=99;for(const q of foe){const D=hyp(q.x-p.x,q.z-p.z);if(D<ed){ed=D;e=q}}
   if(own){const gx=17*d-p.x,gd=hyp(gx,p.z),gk=m.teams[1].on.find(q=>q.gk);const lane=foe.some(q=>{const u=((q.x-p.x)*gx+(q.z-p.z)*-p.z)/(gd*gd);return u>0&&u<1&&hyp(p.x+gx*u-q.x,p.z-p.z*u-q.z)<.55});
     x=gx;z=-p.z*.8;if(aim&&aim.p!==p)aim=null;if(!aim)aim={p,s:r()<.5?1:-1};
     if(e&&ed<3.2&&(e.x-p.x)*d>-.3){const s=(p.z-e.z)>=0?1:-1;z+=s*4.2;x*=.75}else z+=aim.s*1.5;
     if(cool<=0&&!pad&&!btn&&m.state!=='kickoff'){
      if(gd<8.5&&gx*d>1.6&&Math.abs(p.z)<6&&(!lane||gd<4||r()<.25)){x=gx*.5;z=(gk&&gk.z>.05?-1:gk&&gk.z<-.05?1:r()<.5?-1:1)*7;const n=gd>5.5?22:12;crosse([[0,.9,n],[0,.2,1],[0,-.95,5],[0,0,2]]);dl=n+10;cool=45}
      else if(e&&ed<2.3&&(e.x-p.x)*d>0&&r()<.45){const s=r()<.5?1:-1;crosse([[s*.95,0,5],[-s*.95,0,6],[0,0,2]]);cool=40}
      else if((ed<2&&r()<.6)||r()<.12){let B=null,bs=1.2;for(const q of t.on)if(q!==p&&!q.gk){const D=hyp(q.x-p.x,q.z-p.z),sp=Math.min(...foe.map(o=>hyp(o.x-q.x,o.z-q.z)));const pl=foe.some(o=>{const u=((o.x-p.x)*(q.x-p.x)+(o.z-p.z)*(q.z-p.z))/(D*D);return u>.1&&u<1&&hyp(p.x+(q.x-p.x)*u-o.x,p.z+(q.z-p.z)*u-o.z)<.7});const s=(q.x-p.x)*d*.25+sp-(pl?3:0)-(D>10?2:0);if(s>bs){bs=s;B=q}}if(B){x=B.x-p.x;z=B.z-p.z;press('pass',5+r()*5|0);dl=12;cool=22}}}
     if(m.state==='kickoff'&&cool<=0){press('pass',5);cool=40}}
   else if(m.owner&&m.owner.team===t){x=b.x+4*d-p.x;z=p.z*.3-p.z*.2;k=.6}
   else{const o=m.owner;aim=null;if(o){x=o.x+o.vx*.3-d*1.1-p.x;z=o.z+o.vz*.3-p.z;const D=hyp(o.x-p.x,o.z-p.z);if(D<1.7&&cool<=0&&r()<.3){press('pass',5);cool=50}if(D<1.6)k=.7}else{x=b.x+b.vx*.25-p.x;z=b.z+b.vz*.25-p.z}if(hyp(x,z)<.5)k=.35}
   const l=hyp(x,z)||1;tx=z/l*d*k;ty=-x/l*d*k}
  jx+=(tx-jx)*.24;jy+=(ty-jy)*.24;joy(jx,jy);if(pad)padStep();if(btn&&--btn.n<=0){const q=btn.b;pe(q,'pointerup',12,0,0);btn=null}}};
