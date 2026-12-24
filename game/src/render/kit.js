// Maillots peints sur l'atlas UV défini dans Blender (characters.py : RG).
import * as THREE from 'three';
import {dessin,ARBITRE} from '../data/tenues.js';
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
function pattern(g,x,y,w,h,k,back){if(k.club)return dessin(g,k.club.id,x,y,w,h,k.club,back);const[a,b]=k.colors;g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle=a;g.fillRect(x,y,w,h);g.fillStyle=b;const n=k.pattern;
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
  if(gk)k={...k,colors:[k.gk||'#e8b400',luma(k.gk||'#e8b400')<.06?'#8a9099':'#111318'],pattern:'gk',club:null,num:null,shorts:'#15171c',socks:k.gk||'#e8b400'};
  const Q=k.club;const nc=Q?Q.num:k.pattern==='flancs'?ink(k.colors[0],k.colors[1],'#ffffff'):k.pattern==='rayures'||k.pattern==='moitie'||k.pattern==='cerceaux'?(luma(k.colors[0])+luma(k.colors[1])>.9?'#0b0d12':'#ffffff'):ink(k.colors[0],k.num||'#ffffff',k.colors[1]);const out=luma(nc)>.5?'rgba(0,0,0,.55)':'rgba(255,255,255,.6)';
  for(const r of['front','back']){const q=px(r);pattern(g,...q,k,r==='back')}
  for(const r of['sl','sr']){const q=px(r);if(Q){const V=(v,h,c)=>{g.fillStyle=c;g.fillRect(q[0],q[1]+q[3]*v,q[2],q[3]*h)};V(0,1,Q.man||Q.a);if(Q.id==='ARB'){V(0,.5,Q.b);V(.58,.13,Q.or)}if(Q.id==='LVR')for(let i=0;i<6;i++){g.fillStyle=Q.b;g.fillRect(q[0]+q[2]*(i+.5)/6-2,q[1],4,q[3])}if(Q.id==='NLG')for(const u of[.5])V(0,.05,Q.b);if(Q.id==='VIL')for(let i=0;i<5;i++){g.fillStyle='#4b4f55';g.beginPath();g.moveTo(q[0]+q[2]*(i/5),q[1]);g.lineTo(q[0]+q[2]*(i/5+.09),q[1]);g.lineTo(q[0]+q[2]*(i/5+.15),q[1]+q[3]*.6);g.lineTo(q[0]+q[2]*(i/5+.06),q[1]+q[3]*.6);g.fill()}V(.88,.12,Q.poi);if(Q.id==='VIL')for(let i=0;i<14;i++){g.fillStyle=Q.b;g.beginPath();const X=q[0]+q[2]*i/14;g.moveTo(X,q[1]+q[3]*.98);g.lineTo(X+q[2]/28,q[1]+q[3]*.90);g.lineTo(X+q[2]/14,q[1]+q[3]*.98);g.fill()}continue}g.fillStyle=(k.pattern==='moitie'&&r==='sl')?k.colors[1]:k.colors[0];g.fillRect(...q);g.fillStyle=(k.pattern==='moitie'&&r==='sl')?k.colors[0]:k.colors[1];if(k.pattern==='flancs'){for(const u of[.25,.75]){g.beginPath();g.moveTo(q[0]+q[2]*(u-.10),q[1]+q[3]);g.lineTo(q[0]+q[2]*u,q[1]+q[3]*.35);g.lineTo(q[0]+q[2]*(u+.05),q[1]+q[3]);g.fill()}}else g.fillRect(q[0],q[1]+q[3]*.86,q[2],q[3]*.14)}
  for(const r of['shf','shb']){const q=px(r);g.fillStyle=k.shorts||k.colors[1];g.fillRect(...q);if(Q){if(Q.our){g.fillStyle=Q.our;g.fillRect(q[0],q[1]+q[3]*.93,q[2],q[3]*.07)}if(Q.id==='NLG'){g.fillStyle=Q.b;g.fillRect(q[0],q[1],q[2]*.05,q[3]);g.fillRect(q[0]+q[2]*.95,q[1],q[2]*.05,q[3])}continue}g.fillStyle=k.colors[0]===k.shorts?k.colors[1]:k.colors[0];g.fillRect(q[0],q[1],q[2]*.075,q[3]);g.fillRect(q[0]+q[2]*.925,q[1],q[2]*.075,q[3])}
  {const q=px('sock');g.fillStyle=k.socks||k.colors[0];g.fillRect(...q);if(!Q){g.fillStyle=k.colors[1]===(k.socks||k.colors[0])?k.colors[0]:k.colors[1];g.fillRect(q[0],q[1]+q[3]*.05,q[2],q[3]*.07);g.fillRect(q[0],q[1]+q[3]*.17,q[2],q[3]*.04)}}
  {const x=512,y=.82*S,w=512,h=.06*S;if(Q){g.fillStyle=Q.col;g.fillRect(x,y-4,w,h+8);if(Q.id==='LVR'||Q.id==='CPR'){g.fillStyle=Q.id==='LVR'?Q.a:Q.b;g.fillRect(x,y+h*.4,w,h*.2)}}else{const cc=ink(k.colors[0],k.colors[1],'#ffffff');g.fillStyle=k.colors[0];g.fillRect(x,y-4,w,h+8);g.fillStyle=cc;g.fillRect(x,y+h*.22,w,h*.16);g.fillRect(x,y+h*.62,w,h*.45)}}
  const txt=(s,x,y,f,w,c)=>{g.font=f;g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';g.lineWidth=7;g.fillStyle=c||nc;if(Q){if(Q.creux&&s===String(num)){g.lineWidth=x>512?6:3;g.strokeStyle=nc;g.strokeText(s,x,y,w);return}g.fillText(s,x,y,w);return}g.strokeStyle=out;g.strokeText(s,x,y,w);g.fillText(s,x,y,w)};
  // plage utile torse : x .5±.33 (32 cm), y .05(col)→1(ourlet)
  if(Q?.id!=='ARB')crest(g,318,172,27,team);if(Q?.id!=='ARB'){const[nx,ny]=Q?.nf||[200,172];txt(String(num),nx,ny,'800 62px "Barlow Condensed",sans-serif',undefined,Q?.nd);txt(team.sponsor||'ROLLTECH',256,Q?.id==='POI'?325:290,'800 50px "Barlow Condensed",sans-serif',185,Q?.enc);
  txt((name||'').toUpperCase(),768,Q?.id==='NAR'?186:138,'800 50px "Barlow Condensed",sans-serif',235,Q?.enc);txt(String(num),768,Q?.id==='NAR'?300:285,'800 205px "Barlow Condensed",sans-serif',230);
  g.strokeStyle=out;const sc=ink(k.shorts||k.colors[1],k.colors[0],'#ffffff');g.fillStyle=sc;g.font='800 60px "Barlow Condensed",sans-serif';g.fillText(String(num),512+78,574+165)}
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.anisotropy=8;cache.set(key,t);if(cache.size>90){const f=cache.keys().next().value;cache.get(f).dispose();cache.delete(f)}return t}
export const refTexture=()=>kitTexture({id:'arbitre',colors:[ARBITRE.a,ARBITRE.b]},{colors:[ARBITRE.a,ARBITRE.b],pattern:'club',shorts:ARBITRE.sho,socks:ARBITRE.soc,club:ARBITRE},'','');
/** plis de la simulation de tissu + maille, un relief par famille de tenue : champ, gk, staff (blender/tenues.py) */
const FN={};export const chargerTissus=()=>Promise.all(['champ','gk','staff'].map(async f=>{const t=FN[f]=await new THREE.TextureLoader().loadAsync(new URL(`../../assets/cloth_${f}.webp`,import.meta.url).href);t.flipY=false;t.anisotropy=4}));
export const fabricNormal=(f='champ')=>FN[f];
/** coque du casque de gardien : noir mat, aérations, petit marquage du jeu derrière la tempe (u : tour de tête depuis la nuque, v : du haut vers le bord) */
let HT=null;export function helmetTexture(){if(HT)return HT;const c=document.createElement('canvas');c.width=2048;c.height=1024;const g=c.getContext('2d');g.fillStyle='#17181b';g.fillRect(0,0,2048,1024);
  let sd=9;const R=()=>(sd=(sd*16807)%2147483647)/2147483647;for(let i=0;i<9000;i++){g.fillStyle=R()<.5?'rgba(255,255,255,.018)':'rgba(0,0,0,.10)';g.fillRect(R()*2048,R()*1024,2,2)}
  const vent=(x,y,w,h,a)=>{for(const s of[-1,1]){g.save();g.translate(1024+s*x,y);g.rotate(s*a);g.fillStyle='rgba(120,126,136,.35)';g.beginPath();g.roundRect(-w/2-3,-h/2-3,w+6,h+8,h/2+3);g.fill();g.fillStyle='#000';g.beginPath();g.roundRect(-w/2,-h/2,w,h,h/2);g.fill();g.restore()}};
  vent(74,372,84,30,.10);vent(96,300,120,30,.12);vent(250,420,96,24,-.12);vent(300,360,110,24,-.14);vent(560,400,120,24,.10);vent(640,340,140,24,.10);vent(820,470,96,26,0);
  g.font='italic 800 40px "Barlow Condensed",sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillStyle='#dfe3e8';for(const x of[400,1648]){g.save();g.translate(x,215);g.scale(-1.1,-1);g.fillText('HC 27',0,0);g.restore()}
  const t=HT=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.flipY=false;t.anisotropy=8;return t}
