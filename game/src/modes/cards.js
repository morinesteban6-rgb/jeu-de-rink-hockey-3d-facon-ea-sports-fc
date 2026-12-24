// Cartes d'Ultimate Pro : catalogue, versions spéciales, valeurs, paquets et chances exactes.
import {rng} from '../sim/const.js'; import {buildWorld,allOf,lgOf,LEAGUES} from '../data/world.js';
export const TIERS={bronze:{n:'Bronze',min:0},argent:{n:'Argent',min:70},or:{n:'Or',min:80}};
export const tierOf=o=>o>=80?'or':o>=70?'argent':'bronze';
/** versions spéciales : b = bonus de note, foc = 3 points de plus sur ces qualités */
export const VERS={feu:{n:'En feu',b:3},sem:{n:'Équipe de la semaine',b:4},evt:{n:'Événement',b:5},champ:{n:'Champion',b:6},etoile:{n:'Étoile',b:8}};
/** événements : un nouveau toutes les deux semaines */
export const EVTS=[{k:'but',n:'Buteurs',one:'Buteur',pos:['A','L'],foc:['tir','acc']},{k:'mur',n:'Murailles',one:'Muraille',pos:['D'],foc:['def','phy']},{k:'gant',n:'Gants d’or',one:'Gant d’or',pos:['G'],foc:['ref','pla']},{k:'fus',n:'Fusées',one:'Fusée',pos:['A','L','M','D'],foc:['vit','acc']},{k:'maes',n:'Maestros',one:'Maestro',pos:['M'],foc:['pas','dri']}];
const DAY=864e5;
/** numéro de semaine (du lundi au dimanche, heure du téléphone) */
export const weekOf=now=>{const d=new Date(now);return Math.floor((Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/DAY+3)/7)};
export const weekEnd=now=>{const d=new Date(now);d.setHours(24,0,0,0);d.setDate(d.getDate()+(7-(d.getDay()||7)));return+d};
let CAT=null;
/** N1 Élite, Nationale 2, et deux premières divisions d'Espagne, du Portugal et d'Italie ; équipes premières (ni réserves, ni sélections) */
export const POOL=['fr1','fr2','es1','es2','pt1','pt2','it1','it2'].filter(k=>LEAGUES[k]);
/** catalogue de tous les joueurs : clé stable « club:prénom+nom » */
export function catalog(){if(CAT)return CAT;const W=buildWorld(undefined,true);CAT=new Map();let i=0;for(const t of Object.values(W))for(const p of allOf(t)){const n=i++;if((POOL.includes(lgOf(t))||t.league==='eu')&&t.squad.includes(p))CAT.set(t.id+':'+p.first+p.name,{k:t.id+':'+p.first+p.name,p,t,i:n})}return CAT}
export const src=c=>catalog().get(c.k);
export const bonus=c=>c.v?VERS[c.v].b:0;
export const ovrC=c=>Math.min(99,src(c).p.ovr+bonus(c));
export const nameV=c=>c.v==='evt'?EVTS.find(e=>e.k===c.e)?.one||'Événement':c.v?VERS[c.v].n:TIERS[tierOf(src(c).p.ovr)].n;
const RAR={feu:1.3,sem:1.35,evt:1.4,champ:1.45,etoile:1.6};
/** vente rapide, sans attendre */
export const value=c=>Math.max(10,Math.round(40*Math.pow(1.125,ovrC(c)-62)*(c.v?RAR[c.v]:1)/5)*5);
const hash=s=>{let h=2166136261;for(let i=0;i<s.length;i++)h=Math.imul(h^s.charCodeAt(i),16777619);return h>>>0};
export const seedOf=s=>hash(String(s));
/** cours du marché : bouge chaque jour de 12 % au plus autour de la valeur du joueur */
export const mv=(c,now=Date.now())=>{const o=ovrC(c),k=o>=80?2:o>=70?1.8:1.4,h=hash(c.k+(c.v||''))%628/100;return Math.max(20,Math.round(value(c)*k*(1+.12*Math.sin(h+Math.floor(now/DAY)*.7))/10)*10)};
// ---------------------------------------------------------------- tirages
const wOf=(x,m)=>Math.exp(-(x.p.ovr-m)*.16);
const listOf=(tier,f)=>[...catalog().values()].filter(x=>tierOf(x.p.ovr)===tier&&(!f||f(x)));
export function draw(tier,r,f){const L=listOf(tier,f),m=Math.min(...L.map(x=>x.p.ovr)),w=L.map(x=>wOf(x,m));let u=r()*w.reduce((a,b)=>a+b,0),i=0;while(i<L.length-1&&(u-=w[i])>0)i++;return L[i].k}
/** douze joueurs pris au sort pour une graine donnée, sans doublon */
function twelve(seed,f,n=12){const r=rng(seed),out=[];let g=0;while(out.length<n&&g++<400){const k=draw(r()<.45?'or':'argent',r,f);if(!out.includes(k))out.push(k)}return out}
const memo=new Map(),once=(k,f)=>{if(!memo.has(k)){if(memo.size>40)memo.clear();memo.set(k,f())}return memo.get(k)};
/** équipe de la semaine : deux gardiens et dix joueurs de champ */
export const weekTeam=w=>once('s'+w,()=>[...twelve(w*131+5,x=>x.p.pos==='G',2),...twelve(w*131+6,x=>x.p.pos!=='G',10)].map(k=>({k,v:'sem'})));
export function eventOf(w){const n=Math.floor(w/2),E=EVTS[n%EVTS.length];return{...E,id:n,left:w%2?1:2,cards:once('e'+n,()=>twelve(n*977+11,x=>E.pos.includes(x.p.pos)).map(k=>({k,v:'evt',e:E.k})))}}
/** étoile de la saison : connue d'avance, gagnée au dernier palier */
export const starOf=se=>once('t'+se,()=>({k:draw('or',rng(se*613+3),x=>x.p.ovr>=84&&x.p.pos!=='G'),v:'etoile'}));
// ---------------------------------------------------------------- paquets
/** price : pièces ; jet : jetons ; odds : rang d'une carte normale ; sp : cartes spéciales, en % par carte ; sure : garantie sur la dernière carte. Tout est affiché tel quel dans le jeu */
export const PACKS={
 bronze:{n:'Paquet Bronze',price:500,cards:4,odds:{bronze:80,argent:18,or:2},sp:{feu:1}},
 argent:{n:'Paquet Argent',price:1500,jet:40,cards:4,odds:{bronze:25,argent:65,or:10},sp:{feu:2,sem:1},sure:'argent'},
 or:{n:'Paquet Or',price:4500,jet:120,cards:5,odds:{bronze:0,argent:62,or:38},sp:{feu:4,sem:1.5,evt:1},sure:'or'},
 elite:{n:'Paquet Élite',price:13000,jet:300,cards:6,odds:{bronze:0,argent:35,or:65},sp:{feu:7,sem:4,evt:3},sure:'sp'},
 choix:{n:'Choix du joueur',price:9000,jet:220,pick:3,cards:3,odds:{bronze:0,argent:0,or:100},sp:{feu:10,sem:6,evt:4}},
 champion:{n:'Paquet Champion',cards:4,odds:{bronze:0,argent:20,or:80},sp:{feu:6,sem:5,evt:4},sure:'champ'}};
export const PK=Object.keys(PACKS);
const SUREN={argent:'Argent ou mieux',or:'Or ou mieux',sp:'spéciale',champ:'Champion'};
export const sureText=P=>P.sure==='champ'?'une carte Champion':P.sure==='sp'?'au moins une carte spéciale':P.sure?'au moins une carte '+SUREN[P.sure]:'';
/** chances exactes d'une carte du paquet (hors carte garantie), total 100 */
export function chances(k){const P=PACKS[k],S=Object.values(P.sp).reduce((a,b)=>a+b,0),q=(100-S)/100,O=Object.entries(P.odds).filter(x=>x[1]).map(([t,v])=>[t,TIERS[t].n,v*q]);return[...O,...Object.entries(P.sp).map(([v,x])=>[v,VERS[v].n,x])]}
/** chance (en %) qu'une carte Or normale du paquet ait au moins cette note */
export function chanceTop(k,o){const L=listOf('or'),m=Math.min(...L.map(x=>x.p.ovr)),s=f=>L.filter(f).reduce((a,x)=>a+wOf(x,m),0);return(chances(k).find(x=>x[0]==='or')?.[2]||0)*s(x=>x.p.ovr>=o)/s(()=>true)}
const okSure=(s,c)=>s==='sp'?!!c.v:s==='champ'?c.v==='champ':s==='or'?ovrC(c)>=80:ovrC(c)>=70;
/** contenu d'un paquet : cartes sans propriétaire */
export function roll(k,r=Math.random,now=Date.now()){const P=PACKS[k],W=weekOf(now),out=[],no=new Set();
  const one=(sp,odds)=>{let u=r()*100;for(const v in sp)if((u-=sp[v])<0){if(v==='sem'||v==='evt'){const L=v==='sem'?weekTeam(W):eventOf(W).cards;return{...L[Math.floor(r()*L.length)]}}return{k:draw(pick(odds,r),r),v}}return{k:draw(pick(odds,r),r)}};
  for(let i=0;i<P.cards;i++){let c,n=0;const force=i===P.cards-1&&P.sure&&!out.some(x=>okSure(P.sure,x));do{c=force?P.sure==='sp'?one(scale(P.sp),P.odds):P.sure==='champ'?{k:draw('or',r),v:'champ'}:{k:draw(P.sure,r)}:one(P.sp,P.odds)}while(no.has(c.k)&&n++<25);no.add(c.k);out.push(c)}
  return out.sort((a,b)=>ovrC(a)-ovrC(b))}
const scale=o=>{const s=Object.values(o).reduce((a,b)=>a+b,0);return Object.fromEntries(Object.entries(o).map(([k,v])=>[k,v/s*100+1e-9]))};
const pick=(o,r)=>{let u=r()*100;for(const k of['or','argent','bronze'])if((u-=o[k])<0)return k;return'argent'};
// ---------------------------------------------------------------- équipes composées de cartes
/** collectif (0 à 3) d'une carte dans un groupe : même club, même championnat, même pays */
export function chemOf(c,L){const me=src(c),O=L.filter(x=>x!==c).map(src),cl=O.filter(x=>x.t.id===me.t.id).length,lg=O.filter(x=>lgOf(x.t)===lgOf(me.t)).length,na=O.filter(x=>me.p.nat&&x.p.nat===me.p.nat).length;return Math.min(3,cl+Math.floor(lg/3)+Math.floor(na/4))}
const ADJ=['Rapides','Crosses','Étoiles','Loups','Requins','Aigles','Cobras','Comètes','Faucons','Pirates'],LIEU=['du Port','du Nord','de la Baie','des Dunes','du Phare','du Canal','des Quais','de la Colline','du Lac','de la Côte'];
export const clubName=n=>{n=((n*37+11)%100+100)%100;return ADJ[n%10]+' '+LIEU[Math.floor(n/10)]};
const COL=[['#d8262c','#ffffff'],['#123c8c','#ffd21f'],['#0f7a45','#ffffff'],['#111318','#e0b13a'],['#f4f5f7','#c01f2e'],['#6b1f3a','#9fd0e8'],['#ff7a1a','#14213d'],['#3aa7d8','#0b1a33'],['#ffd21f','#111318'],['#4b2a7b','#f4f5f7']],PAT=['uni','rayures','flancs','cerceaux','chevron','echarpe','epaules','degrade'];
/** équipe adverse de cartes, tenue par l'ordinateur : note moyenne visée, toujours la même pour une graine */
export function rivalTeam(target,seed,make){const r=rng(seed),all=[...catalog().values()],near=(G,no)=>{const L=all.filter(x=>(x.p.pos==='G')===G&&!no.has(x.k)).map(x=>[x,Math.abs(x.p.ovr-target)+r()*5]).sort((a,b)=>a[1]-b[1]).slice(0,3);return L[Math.floor(r()*L.length)][0]};const no=new Set(),out=[];for(let i=0;i<10;i++){const x=near(i===0||i===9,no);no.add(x.k);out.push({k:x.k})}
  const name=clubName(seed),C=COL[seed%10];return make(out,{id:'ia'+seed,name,short:name.replace(/[^A-Za-zÉ]/g,'').slice(0,3).toUpperCase(),colors:C,pattern:PAT[Math.floor(seed/10)%8],crest:seed%6})}
