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
  txt((name||'').toUpperCase(),768,118,'800 52px "Barlow Condensed",sans-serif',235);txt(String(num),768,262,'800 205px "Barlow Condensed",sans-serif',230);
  g.strokeStyle=out;const sc=ink(k.shorts||k.colors[1],k.colors[0],'#ffffff');g.fillStyle=sc;g.font='800 60px "Barlow Condensed",sans-serif';g.fillText(String(num),512+78,574+165);
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.anisotropy=8;cache.set(key,t);if(cache.size>90){const f=cache.keys().next().value;cache.get(f).dispose();cache.delete(f)}return t}
/** plis calés sur l'atlas des tenues (blender/cloth_normal.py) */
let FN=null;export function fabricNormal(){if(FN)return FN;FN=new THREE.TextureLoader().load(new URL('../../assets/cloth_n.webp',import.meta.url).href);FN.flipY=false;FN.anisotropy=4;return FN}
/** peinture du masque de gardien, en polaire autour de l'ouverture : base noire, éclats aux couleurs du club, écusson sur les joues, numéro sur le front */
const MC=new Map();export function maskTexture(team,num,size=1024){const key=team.id+'|'+team.colors.join()+num;if(MC.has(key))return MC.get(key);const c=document.createElement('canvas');c.width=c.height=size;const g=c.getContext('2d');g.scale(size/1024,size/1024);let sd=(num||1)*7919+17;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;
  const[a,b]=team.colors,A=luma(a)<.05?(luma(b)<.05?'#c9ced6':b):a,B=A===a?(luma(b)<.05?'#f2f4f7':b):'#f2f4f7';const P=(r,t)=>[512+512*r*Math.cos(t),512-512*r*Math.sin(t)];
  const G=g.createRadialGradient(512,512,140,512,512,512);G.addColorStop(0,'#1a1c22');G.addColorStop(1,'#08090c');g.fillStyle=G;g.fillRect(0,0,1024,1024);
  const poly=(pts,f)=>{g.beginPath();pts.forEach((p,i)=>g[i?'lineTo':'moveTo'](...P(...p)));g.closePath();g.fillStyle=f;g.fill()};
  // éclats qui partent du cadre vers l'arrière, symétriques
  for(const s of[1,-1]){const T=t=>s>0?t:Math.PI-t;for(const[t0,w,r0,r1,k]of[[.98,.30,.33,.99,0],[.62,.13,.34,.90,1],[-.62,.34,.33,.93,0],[-.98,.12,.33,.86,1],[1.30,.09,.36,.80,1]]){const f=k?B:A;poly([[r0,T(t0-w*.5)],[r0,T(t0+w*.5)],[lerp(r0,r1,.55),T(t0+w*.62)],[r1,T(t0+w*.05)],[lerp(r0,r1,.60),T(t0-w*.10)]],f);poly([[lerp(r0,r1,.12),T(t0-w*.24)],[lerp(r0,r1,.5),T(t0+w*.16)],[lerp(r0,r1,.86),T(t0+w*.08)],[lerp(r0,r1,.45),T(t0-w*.02)]],'rgba(0,0,0,.28)')}
    // aérations
    for(const[r,t]of[[.60,1.36],[.72,1.38],[.84,1.40]]){const[x,y]=P(r,T(t));g.save();g.translate(x,y);g.rotate(s*.18);g.fillStyle='#000';g.beginPath();g.roundRect(-9,-24,18,46,9);g.fill();g.strokeStyle='rgba(255,255,255,.18)';g.lineWidth=2;g.stroke();g.restore()}
    // écusson du club sur la joue, redressé
    const[x,y]=P(.66,T(.06));g.save();g.translate(x,y);g.fillStyle='rgba(8,9,12,.9)';g.beginPath();g.arc(0,0,74,0,7);g.fill();g.lineWidth=6;g.strokeStyle=B;g.stroke();g.rotate(0);crest(g,0,0,45,team);g.restore()}
  // cadre de l'ouverture et numéro
  g.strokeStyle='#050608';g.lineWidth=26;g.beginPath();g.arc(512,512,160,0,7);g.stroke();g.strokeStyle=B;g.lineWidth=5;g.beginPath();g.arc(512,512,178,0,7);g.stroke();
  if(num!=null){g.font='800 92px "Barlow Condensed",sans-serif';g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=12;g.strokeStyle='#08090c';g.strokeText(String(num),512,268);g.fillStyle='#fff';g.fillText(String(num),512,268)}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.anisotropy=8;MC.set(key,t);if(MC.size>12){const f=MC.keys().next().value;MC.get(f).dispose();MC.delete(f)}return t}
const lerp=(a,b,k)=>a+(b-a)*k;
