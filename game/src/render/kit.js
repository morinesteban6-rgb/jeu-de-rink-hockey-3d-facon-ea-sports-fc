// Maillots peints sur l'atlas UV défini dans Blender (characters.py : RG).
import * as THREE from 'three';
const S=1024,RG={front:[0,0,.5,.56],back:[.5,0,.5,.56],sl:[0,.56,.25,.21],sr:[.25,.56,.25,.21],shf:[.5,.56,.25,.24],shb:[.75,.56,.25,.24],sock:[0,.78,.5,.22]};
const px=(r,s=S)=>RG[r].map(v=>v*s);
export const PATTERNS=['uni','rayures','cerceaux','flancs','echarpe','moitie','epaules','chevron','degrade','pinstripe'];
export function luma(h){const c=new THREE.Color(h);return .3*c.r+.59*c.g+.11*c.b}
const ink=(bg,a,b)=>Math.abs(luma(bg)-luma(a))>.22?a:Math.abs(luma(bg)-luma(b))>.22?b:luma(bg)>.35?'#0b0d12':'#ffffff';
/** logos des clubs (assets/logos/SIGLE.webp) ; absent ou illisible : écusson dessiné */
const LOGOS={};
export const loadLogos=(base,L)=>Promise.all(L.map(k=>new Promise(ok=>{const i=new Image();i.onload=()=>{LOGOS[k]=i;ok()};i.onerror=()=>ok();i.src=base+k+'.webp'})));
export function crest(g,x,y,r,t){const L=t.logo&&LOGOS[t.logo];if(L){const s=r*2.5;g.save();g.imageSmoothingQuality='high';g.drawImage(L,x-s/2,y-s/2,s,s);g.restore();return}g.save();g.translate(x,y);const[a,b,c]=t.colors;const P=new Path2D();const k=t.crest??0;if(k%3===0){P.moveTo(-r,-r);P.quadraticCurveTo(0,-r*1.25,r,-r);P.quadraticCurveTo(r*1.05,r*.5,0,r*1.2);P.quadraticCurveTo(-r*1.05,r*.5,-r,-r)}else if(k%3===1)P.arc(0,0,r,0,7);else{for(let i=0;i<6;i++){const q=i*Math.PI/3-Math.PI/2;P.lineTo(Math.cos(q)*r*1.12,Math.sin(q)*r*1.12)}P.closePath()}
  g.fillStyle=a;g.fill(P);g.save();g.clip(P);g.fillStyle=b;if(k%2)g.fillRect(-r*1.2,-r*.18,r*2.4,r*.36);else{g.beginPath();g.moveTo(-r*1.2,r*.7);g.lineTo(r*1.2,-r*.7);g.lineTo(r*1.2,-r*.2);g.lineTo(-r*1.2,r*1.2);g.fill()}g.restore();g.lineWidth=r*.13;g.strokeStyle=luma(a)>.5?b:c||'#fff';g.stroke(P);
  // crosses croisées + balle
  g.strokeStyle=ink(a,'#ffffff',b);g.lineWidth=r*.11;g.lineCap='round';for(const s of[-1,1]){g.beginPath();g.moveTo(-s*r*.45,-r*.62);g.lineTo(s*r*.32,r*.32);g.quadraticCurveTo(s*r*.55,r*.62,s*r*.72,r*.2);g.stroke()}g.beginPath();g.fillStyle=ink(a,'#ffffff',b);g.arc(0,-r*.52,r*.13,0,7);g.fill();
  g.font=`800 ${r*.42}px "Barlow Condensed",sans-serif`;g.textAlign='center';g.fillText((t.short||'').slice(0,3),0,r*.78);g.restore()}
function pattern(g,x,y,w,h,k,back){const[a,b]=k.colors;g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle=a;g.fillRect(x,y,w,h);g.fillStyle=b;const n=k.pattern;
  if(n==='rayures')for(let i=0;i<3;i++)g.fillRect(x+w*(.235+i*.205),y,w*.12,h);
  else if(n==='cerceaux')for(let i=0;i<3;i++)g.fillRect(x,y+h*(.44+i*.19),w,h*.095);
  else if(n==='flancs'){for(const s of[-1,1]){const X=u=>x+w*(.5+s*u);g.beginPath();g.moveTo(X(.5),y+h*.40);g.lineTo(X(.335),y+h*.40);g.quadraticCurveTo(X(.25),y+h*.66,X(.275),y+h);g.lineTo(X(.5),y+h);g.fill();g.beginPath();g.moveTo(X(.12),y+h*.02);g.lineTo(X(.33),y+h*.10);g.lineTo(X(.27),y+h*.17);g.fill()}}
  else if(n==='echarpe'){g.beginPath();const q=u=>x+w*(back?1-u:u);g.moveTo(q(.24),y);g.lineTo(q(.42),y);g.lineTo(q(.98),y+h);g.lineTo(q(.74),y+h);g.fill()}
  else if(n==='moitie')g.fillRect(back?x:x+w/2,y,w/2,h);
  else if(n==='epaules'){g.beginPath();g.ellipse(x+w/2,y,w*.27,h*.24,0,0,7);g.fill()}
  else if(n==='gk'){g.fillRect(x,y+h*.46,w,h*.05);g.fillRect(x,y+h*.54,w,h*.02)}
  else if(n==='chevron'){for(let i=0;i<2;i++){g.beginPath();const q=y+h*(.30+i*.17);g.moveTo(x,q);g.lineTo(x+w/2,q+h*.16);g.lineTo(x+w,q);g.lineTo(x+w,q+h*.09);g.lineTo(x+w/2,q+h*.25);g.lineTo(x,q+h*.09);g.fill()}}
  else if(n==='degrade'){const G=g.createLinearGradient(0,y+h*.25,0,y+h);G.addColorStop(0,a);G.addColorStop(1,b);g.fillStyle=G;g.fillRect(x,y,w,h)}
  else if(n==='pinstripe'){g.globalAlpha=.8;for(let i=0;i<14;i++)g.fillRect(x+w*(i+.5)/14,y,w*.010,h)}
  g.restore()}
const cache=new Map();
/** k : {colors:[a,b],pattern,shorts,socks,num color} */
export function kitTexture(team,k,num,name,gk=false,size=S){const key=[team.id,JSON.stringify(k),num,name,gk,size].join('|');if(cache.has(key))return cache.get(key);const c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d');const K=size/S;g.scale(K,K);
  if(gk)k={...k,colors:[k.gk||'#e8b400',luma(k.gk||'#e8b400')<.06?'#8a9099':'#111318'],pattern:'gk',shorts:'#15171c',socks:k.gk||'#e8b400'};
  const nc=k.pattern==='flancs'?ink(k.colors[0],k.colors[1],'#ffffff'):k.pattern==='rayures'||k.pattern==='moitie'||k.pattern==='cerceaux'?(luma(k.colors[0])+luma(k.colors[1])>.9?'#0b0d12':'#ffffff'):ink(k.colors[0],k.num||'#ffffff',k.colors[1]);const out=luma(nc)>.5?'rgba(0,0,0,.55)':'rgba(255,255,255,.6)';
  for(const r of['front','back']){const q=px(r);pattern(g,...q,k,r==='back')}
  for(const r of['sl','sr']){const q=px(r);g.fillStyle=(k.pattern==='moitie'&&r==='sl')?k.colors[1]:k.colors[0];g.fillRect(...q);g.fillStyle=(k.pattern==='moitie'&&r==='sl')?k.colors[0]:k.colors[1];if(k.pattern==='flancs'){for(const u of[.25,.75]){g.beginPath();g.moveTo(q[0]+q[2]*(u-.10),q[1]+q[3]);g.lineTo(q[0]+q[2]*u,q[1]+q[3]*.35);g.lineTo(q[0]+q[2]*(u+.05),q[1]+q[3]);g.fill()}}else g.fillRect(q[0],q[1]+q[3]*.86,q[2],q[3]*.14)}
  for(const r of['shf','shb']){const q=px(r);g.fillStyle=k.shorts||k.colors[1];g.fillRect(...q);g.fillStyle=k.colors[0]===k.shorts?k.colors[1]:k.colors[0];g.fillRect(q[0],q[1],q[2]*.075,q[3]);g.fillRect(q[0]+q[2]*.925,q[1],q[2]*.075,q[3])}
  {const q=px('sock');g.fillStyle=k.socks||k.colors[0];g.fillRect(...q);g.fillStyle=k.colors[1]===(k.socks||k.colors[0])?k.colors[0]:k.colors[1];g.fillRect(q[0],q[1]+q[3]*.05,q[2],q[3]*.07);g.fillRect(q[0],q[1]+q[3]*.17,q[2],q[3]*.04)}
  const txt=(s,x,y,f,w)=>{g.font=f;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=7;g.strokeStyle=out;g.strokeText(s,x,y,w);g.fillStyle=nc;g.fillText(s,x,y,w)};
  // plage utile torse : x .5±.33 (32 cm), y .05(col)→1(ourlet)
  crest(g,335,150,27,team);txt(String(num),180,150,'800 58px "Barlow Condensed",sans-serif');txt(team.sponsor||'ROLLTECH',256,275,'800 50px "Barlow Condensed",sans-serif',185);
  txt((name||'').toUpperCase(),768,118,'700 42px "Barlow Condensed",sans-serif',215);txt(String(num),768,262,'800 205px "Barlow Condensed",sans-serif',230);
  g.strokeStyle=out;const sc=ink(k.shorts||k.colors[1],k.colors[0],'#ffffff');g.fillStyle=sc;g.font='800 60px "Barlow Condensed",sans-serif';g.fillText(String(num),512+78,574+165);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.anisotropy=8;cache.set(key,t);if(cache.size>90){const f=cache.keys().next().value;cache.get(f).dispose();cache.delete(f)}return t}
let FN=null;export function fabricNormal(){if(FN)return FN;const n=512,h=new Float32Array(n*n);const R=(i)=>{const x=Math.sin(i*127.1)*43758.5453;return x-Math.floor(x)};
  // plis diagonaux doux + mailles
  const W=Array.from({length:26},(_,i)=>({x:R(i)*n,y:R(i+50)*n,a:(R(i+90)-.5)*1.6+1.2,l:60+R(i+130)*130,w:9+R(i+170)*16,h:.5+R(i+200)}));for(const w of W){const c=Math.cos(w.a),s=Math.sin(w.a);for(let j=-w.l*1.3|0;j<w.l*1.3;j++)for(let i=-w.w*3|0;i<w.w*3;i++){const x=((w.x+c*j-s*i+Math.sin(j*.03)*8)|0)&(n-1),y=((w.y+s*j+c*i)|0)&(n-1);const v=w.h*Math.exp(-(i*i)/(w.w*w.w)-(j*j)/(w.l*w.l*.5))*1.1;if(v>h[y*n+x])h[y*n+x]=v}}
  const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),I=g.createImageData(n,n);for(let y=0;y<n;y++)for(let x=0;x<n;x++){const e=(a,b)=>h[((b+n)&(n-1))*n+((a+n)&(n-1))]*5+((a^b)&1)*.10,dx=e(x-1,y)-e(x+1,y),dy=e(x,y-1)-e(x,y+1),l=Math.hypot(dx,dy,1),o=(y*n+x)*4;I.data[o]=(dx/l*.5+.5)*255;I.data[o+1]=(dy/l*.5+.5)*255;I.data[o+2]=(1/l*.5+.5)*255;I.data[o+3]=255}g.putImageData(I,0,0);FN=new THREE.CanvasTexture(c);FN.wrapS=FN.wrapT=THREE.RepeatWrapping;FN.repeat.set(2,2);return FN}
