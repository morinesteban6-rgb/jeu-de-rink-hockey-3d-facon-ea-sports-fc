// Cartes et sachets d'Ultimate Pro : dessin d'une carte (petite, moyenne, grande), dos de carte, illustration des paquets.
import {h,crestEl,shirtEl} from './dom.js'; import {portrait} from './screens.js'; import {flagEl,country} from './teams.js'; import {kitsOf} from '../data/world.js';
import {PACKS,src,ovrC,bonus,nameV,tierOf,catalog} from '../modes/dream.js';
const PH='rinkpro27:ph:';
/** photos : gardées sur cet appareil, jamais envoyées */
export const photo=k=>{try{return localStorage.getItem(PH+k)}catch{return null}},setPhoto=(k,v)=>v?localStorage.setItem(PH+k,v):localStorage.removeItem(PH+k);
export const POS={G:'GAR',D:'DÉF',M:'MIL',L:'ATT',A:'ATT'},full=c=>src(c).p.first+' '+src(c).p.name,skin=c=>c.v||tierOf(src(c).p.ovr);
const ST=[['vit','VIT'],['tir','TIR'],['pas','PAS'],['dri','DRI'],['def','DÉF'],['phy','PHY']],SG=[['ref','RÉF'],['pla','PLA'],['pas','PAS'],['phy','PHY'],['acc','ACC'],['end','END']];
const flag=t=>{const c=country(t);return c==='EUR'?null:flagEl(c,26)};
/** petite carte au maillot ; mid = portrait 3D ; big = portrait 3D, pays et six notes */
export function cardEl(app,c,o={}){const{p,t}=src(c),ph=photo(c.k),L=o.big||o.mid;const pic=ph?h('img.ph',{src:ph,alt:''}):L?h('img.ph.r',{src:portrait(app,p,t),alt:''}):shirtEl(p.pos==='G'?{colors:[kitsOf(t)[0].gk,'#111318'],pattern:'uni'}:kitsOf(t)[0],p.num,66);
  return h((o.click?'button':'div')+'.uc.'+skin(c)+(o.big?'.big':o.mid?'.mid':''),{type:o.click?'button':null,click:o.click,class:o.on?'on':'','data-k':o.k,'aria-label':`${full(c)}, ${ovrC(c)}, ${nameV(c)}, ${t.name}`},h('span.uo',{},ovrC(c),h('small',{},POS[p.pos]),o.big&&flag(t),o.big&&crestEl(t,36)),!o.big&&h('span.uc-c',{},crestEl(t,28)),pic,h('b',{},p.name),o.big&&h('span.us',{},(p.pos==='G'?SG:ST).map(([k,n])=>h('span',{},h('i',{},n),Math.min(99,p.attr[k]+bonus(c))))),h('span.un',{},o.sub??nameV(c)))}
export const backEl=()=>h('div.uc.dos',{'aria-hidden':'true'},h('img',{src:'assets/hc27.png',alt:'',draggable:'false'}));
// ---------------------------------------------------------------- illustration des sachets
export const PCOL={bronze:['#e09a5c','#7a4320','#2a1208'],argent:['#f2f6fb','#8b98a8','#2c343f'],or:['#ffe27a','#d2940f','#4f2f02'],elite:['#5d74c9','#1d2750','#04060f'],choix:['#6af0ea','#12808f','#04232f'],champion:['#ff6076','#a90f30','#23030d']};
const RK={elite:0,choix:1,champion:2,or:3},art=new Map();let logo;
const im=u=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=u});
/** joueur en couverture : un des meilleurs de la catégorie du paquet */
function cover(t){const L=[...catalog().values()].filter(x=>x.p.pos!=='G'&&(t==='bronze'||t==='argent'?tierOf(x.p.ovr)===t:true)).sort((a,b)=>b.p.ovr-a.p.ovr);const seen=new Set(),U=L.filter(x=>!seen.has(x.t.id)&&seen.add(x.t.id));return U[RK[t]??0]}
/** canvas 512×717 du sachet, dessiné une fois */
export function packArt(app,t){if(!art.has(t))art.set(t,(async()=>{const W=512,H=717,c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d'),[a,b,z]=PCOL[t];logo=logo||await im('assets/hc27.png');let G=g.createLinearGradient(0,0,W*.5,H);G.addColorStop(0,a);G.addColorStop(.42,b);G.addColorStop(1,z);g.fillStyle=G;g.fillRect(0,0,W,H);
  // pans coupés, comme des reflets de projecteur sur le parquet
  for(const[x,w,o]of[[-60,150,.16],[150,46,.22],[230,190,.08],[470,30,.2]]){g.fillStyle=`rgba(255,255,255,${o})`;g.beginPath();g.moveTo(x+250,0);g.lineTo(x+250+w,0);g.lineTo(x+w-60,H);g.lineTo(x-60,H);g.fill()}
  g.save();g.globalAlpha=.17;g.fillStyle='#fff';g.font='800 520px "Barlow Condensed",sans-serif';g.textAlign='center';g.fillText('27',W/2,520);g.restore();
  G=g.createRadialGradient(W/2,350,20,W/2,350,300);G.addColorStop(0,'rgba(255,255,255,.42)');G.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=G;g.fillRect(0,0,W,H);
  try{const x=cover(t),p=await im(app.menu.portrait({team:x.t,kit:kitsOf(x.t)[0],p:x.p},2));g.save();g.shadowColor='rgba(0,0,0,.55)';g.shadowBlur=34;g.shadowOffsetX=12;g.drawImage(p,-24,178,560,607);g.restore()}catch(e){console.error('couverture du paquet',e)}
  G=g.createLinearGradient(0,470,0,650);G.addColorStop(0,'rgba(0,0,0,0)');G.addColorStop(.6,z+'e6');G.addColorStop(1,z);g.fillStyle=G;g.fillRect(0,470,W,H-470);
  const lh=300*logo.naturalHeight/logo.naturalWidth;if(t==='elite'||t==='champion')g.drawImage(logo,W/2-150,112,300,lh);else{/* logo d'une seule couleur : l'or se perd sur un sachet clair */const q=document.createElement('canvas');q.width=600;q.height=lh*2;const r=q.getContext('2d');r.drawImage(logo,0,0,600,lh*2);r.globalCompositeOperation='source-in';r.fillStyle=t==='bronze'||t==='choix'?'#fff':'#14100a';r.fillRect(0,0,600,lh*2);g.drawImage(q,W/2-150,112,300,lh)};const n=PACKS[t].n.replace('Paquet ',''),s=n.length>10?66:104;g.fillStyle='#fff';g.textAlign='center';g.textBaseline='alphabetic';g.font=`800 ${s}px "Barlow Condensed",sans-serif`;g.shadowColor='rgba(0,0,0,.6)';g.shadowBlur=10;g.fillText(n,W/2,626);g.shadowBlur=0;
  // soudures
  for(const y of[0,H-38]){g.fillStyle='rgba(255,255,255,.20)';g.fillRect(0,y,W,38);g.fillStyle='rgba(0,0,0,.22)';for(let i=0;i<W;i+=9)g.fillRect(i,y,3,38)}
  const q=document.createElement('canvas');q.width=200;q.height=280;const r=q.getContext('2d');r.imageSmoothingQuality='high';r.drawImage(c,0,0,200,280);c.small=q.toDataURL('image/webp',.9);return c})());return art.get(t)}
