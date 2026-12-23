// Équipe de rêve : cartes de joueurs, paquets gagnés en jouant, collectif, divisions, défis, marché. Les pièces se gagnent un peu en jouant ; les grosses quantités se vendent en boutique (ui/dreamui.js).
import {rng,clamp} from '../sim/const.js'; import {buildWorld,allOf,ovrOf,lgOf,LEAGUES} from '../data/world.js'; import {strength} from './compet.js';
export const TIERS={bronze:{n:'Bronze',min:0},argent:{n:'Argent',min:70},or:{n:'Or',min:80}};
export const tierOf=o=>o>=80?'or':o>=70?'argent':'bronze';
/** paquets : prix en pièces du jeu, chances affichées telles quelles à l'écran */
export const PACKS={
 bronze:{n:'Paquet Bronze',price:500,cards:4,odds:{bronze:80,argent:18,or:2},hot:1},
 argent:{n:'Paquet Argent',price:1500,cards:4,odds:{bronze:25,argent:65,or:10},hot:3,sure:'argent'},
 or:{n:'Paquet Or',price:4500,cards:5,odds:{bronze:0,argent:62,or:38},hot:6,sure:'or'}};
/** boutique masquée pour la première sortie (jeu gratuit). true : l'afficher, et rebrancher le paiement (docs/MOBILE.md). Les gains en jouant ne changent pas */
export const SHOP=false;
/** boutique de pièces : identifiants à créer à l'identique dans App Store Connect et la Play Console (achats « consommables »). eur : prix conseillé, le vrai prix vient du store */
export const OFFERS=[
 {id:'fr.rinkpro.pieces5000',n:'Poignée de pièces',coins:5000,eur:1.99},
 {id:'fr.rinkpro.pieces15000',n:'Sac de pièces',coins:15000,eur:4.99},
 {id:'fr.rinkpro.pieces35000',n:'Coffre de pièces',coins:35000,eur:9.99},
 {id:'fr.rinkpro.pieces80000',n:'Trésor de pièces',coins:80000,eur:19.99}];
/** pièces d'un match : volontairement peu, avant le bonus de difficulté */
export const GAIN={w:200,d:110,l:60,but:15};
export const HOT=3;                                                         // bonus de note d'une carte « En feu »
let CAT=null;
/** N1 Élite, Nationale 2, et deux premières divisions d'Espagne, du Portugal et d'Italie ; équipes premières (ni réserves, ni sélections) */
export const POOL=['fr1','fr2','es1','es2','pt1','pt2','it1','it2'].filter(k=>LEAGUES[k]);
/** catalogue de toutes les cartes : clé stable « club:prénom+nom » */
export function catalog(){if(CAT)return CAT;const W=buildWorld(undefined,true);CAT=new Map();let i=0;for(const t of Object.values(W))for(const p of allOf(t)){const n=i++;if((POOL.includes(lgOf(t))||t.league==='eu')&&t.squad.includes(p))CAT.set(t.id+':'+p.first+p.name,{k:t.id+':'+p.first+p.name,p,t,i:n})}return CAT}
export const src=c=>catalog().get(c.k);
export const ovrC=c=>src(c).p.ovr+(c.hot?HOT:0);
export const value=c=>Math.max(10,Math.round((40*Math.pow(1.125,ovrC(c)-62)*(c.hot?1.5:1))/5)*5);   // revente immédiate
export const buyPrice=c=>Math.round(value(c)*3.2/10)*10;
const best=(L,f)=>L.reduce((a,b)=>a==null||f(b)>f(a)?b:a,null);
function draw(tier,r,filter){const L=[...catalog().values()].filter(x=>tierOf(x.p.ovr)===tier&&(!filter||filter(x))),m=Math.min(...L.map(x=>x.p.ovr)),w=L.map(x=>Math.exp(-(x.p.ovr-m)*.16));let u=r()*w.reduce((a,b)=>a+b,0),i=0;while(i<L.length-1&&(u-=w[i])>0)i++;return L[i].k}
const pickTier=(o,r)=>{let u=r()*100;for(const k of['or','argent','bronze'])if((u-=o[k])<0)return k;return'argent'};

export class Dream{
  constructor(s){this.s=s;this.migrate();s.cards=s.cards.filter(c=>catalog().has(c.k));const U=new Set(s.cards.map(c=>c.u));s.ten=s.ten.filter(u=>U.has(u));this.fill()}
  /** collections d'avant ce choix de clubs : chaque carte retirée est remplacée par une autre de même rang et de même poste */
  migrate(r=Math.random){const s=this.s;if(s.pv>=2)return;s.pv=2;const C=catalog();if(!s.cards.some(c=>!C.has(c.k)))return;const old=new Map();for(const t of Object.values(buildWorld()))for(const p of allOf(t))old.set(t.id+':'+p.first+p.name,p);
    for(const c of s.cards)if(!C.has(c.k)){const p=old.get(c.k);if(!p)continue;const G=p.pos==='G',f=x=>(x.p.pos==='G')===G&&!s.cards.some(q=>q.k===x.k),T=p.ovr>=78?['or','argent','bronze']:p.ovr>=68?['argent','bronze','or']:['bronze','argent','or'],t=T.find(t=>[...C.values()].some(x=>tierOf(x.p.ovr)===t&&f(x)));if(t)c.k=draw(t,r,f)}s.m=null;s.swap=1}
  static create(o={},r=Math.random){const s={v:1,pv:2,uid:1,name:o.name||'Mon équipe',short:(o.short||'MOI').slice(0,3).toUpperCase(),colors:o.colors||['#f5d21f','#111318'],pattern:o.pattern||'flancs',crest:o.crest??2,coins:500,cards:[],ten:[],tac:{form:'carre',def:'individuelle',press:.55,style:'equilibre'},packs:['argent'],div:10,g:0,pts:0,w:0,d:0,l:0,best:10,q:null,m:null,gift:'',done:{},log:[]};
    const has=new Set(),add=(tier,f)=>{let k;do k=draw(tier,r,f);while(has.has(k));has.add(k);s.cards.push({u:s.uid++,k})};
    const low=x=>x.p.ovr<=68;add('bronze',x=>low(x)&&x.p.pos==='G');add('bronze',x=>low(x)&&x.p.pos==='G');for(let i=0;i<7;i++)add('bronze',x=>low(x)&&x.p.pos!=='G');add('or',x=>x.p.pos!=='G'&&x.p.ovr<=82);return new Dream(s)}
  card(u){return this.s.cards.find(c=>c.u===u)}
  has(k){return this.s.cards.some(c=>c.k===k)}
  // ---------------------------------------------------------------- équipe
  /** complète le dix : deux gardiens (premier et dernier), huit joueurs de champ */
  fill(auto){const s=this.s,G=u=>src(this.card(u)).p.pos==='G',sort=L=>L.sort((a,b)=>ovrC(b)-ovrC(a)).map(c=>c.u),all=g=>sort(s.cards.filter(c=>(src(c).p.pos==='G')===g));const keep=auto?[]:s.ten;const g=[...new Set([...keep.filter(G),...all(true)])].slice(0,2),f=[...new Set([...keep.filter(u=>!G(u)),...all(false)])].slice(0,8);s.ten=[g[0],...f,g[1]].filter(u=>u!=null)}
  /** collectif d'un joueur (0 à 3) : même club, même championnat, même pays parmi les dix */
  chem(u){const me=src(this.card(u)),L=this.s.ten.filter(x=>x!==u).map(x=>src(this.card(x)));const cl=L.filter(x=>x.t.id===me.t.id).length,lg=L.filter(x=>lgOf(x.t)===lgOf(me.t)).length,na=L.filter(x=>me.p.nat&&x.p.nat===me.p.nat).length;return Math.min(3,cl+Math.floor(lg/3)+Math.floor(na/4))}
  chemTotal(){return this.s.ten.reduce((a,u)=>a+this.chem(u),0)}
  /** joueur prêt à jouer : notes de la carte + bonus de collectif */
  player(c,boost=0){const{p,i}=src(c),b=(c.hot?HOT:0)+boost,attr={};for(const k in p.attr)attr[k]=k==='ref'&&p.pos!=='G'?p.attr[k]:clamp(p.attr[k]+b,1,99);const q={...p,attr,id:900000+i,fit:1,mor:.7};delete q.inj;q.ovr=ovrOf(q);q.card=c.u;return q}
  team(){const s=this.s,us=new Set(),sq=s.ten.map(u=>{const q=this.player(this.card(u),this.chem(u));let n=q.num||2;while(us.has(n))n=n%98+1;us.add(n);q.num=n;return q});return{id:'reve',name:s.name,short:s.short,city:'',colors:s.colors,pattern:s.pattern,crest:s.crest,logo:null,league:'reve',arena:'gym',sponsor:'ROLLTECH',squad:sq,reserve:[],tactics:s.tac,budget:0}}
  ready(){const L=this.s.ten.map(u=>src(this.card(u)).p.pos);return L.filter(x=>x==='G').length>=1&&L.filter(x=>x!=='G').length>=5}
  // ---------------------------------------------------------------- paquets
  open(type,r=Math.random){const P=PACKS[type],out=[],seen=new Set();for(let i=0;i<P.cards;i++){let tier=pickTier(P.odds,r),k,n=0;if(i===P.cards-1&&P.sure&&!out.some(o=>tierOf(src(o.c).p.ovr)===P.sure))tier=P.sure;do k=draw(tier,r);while(seen.has(k)&&n++<20);seen.add(k);const c={k};if(r()*100<P.hot)c.hot=1;out.push(this.gain(c))}
    return out.sort((a,b)=>ovrC(a.c)-ovrC(b.c))}
  /** ajoute une carte ; un doublon est remboursé (la version « En feu » remplace la normale) */
  gain(c){const s=this.s,old=s.cards.find(x=>x.k===c.k);if(old){if(c.hot&&!old.hot){const v=value(old);old.hot=1;s.coins+=v;return{c:old,up:true,coins:v}}const v=value(c);s.coins+=v;return{c,dup:true,coins:v}}const n={u:s.uid++,...c};s.cards.push(n);this.fill();return{c:n}}
  buyPack(t){const P=PACKS[t];if(this.s.coins<P.price)return false;this.s.coins-=P.price;this.s.packs.push(t);return true}
  /** crédite un achat une seule fois : tx = numéro de transaction du store */
  credit(tx,coins){const s=this.s;s.tx??=[];if(!tx||!(coins>0)||s.tx.includes(tx))return false;s.tx.push(tx);if(s.tx.length>300)s.tx.shift();s.coins+=coins;return true}
  usePack(i,r){const t=this.s.packs.splice(i,1)[0];return t?this.open(t,r):[]}
  sell(u){const s=this.s,c=this.card(u);if(!c||s.ten.includes(u))return 0;const v=value(c);s.cards=s.cards.filter(x=>x!==c);s.coins+=v;return v}
  // ---------------------------------------------------------------- jour : cadeau, marché, objectifs
  day(d=today()){const s=this.s;if(s.m?.d!==d){const r=rng(seedOf(d)+(s.uid0??=Math.floor(Math.random()*1e6))),L=[];const T=['bronze','argent','argent','argent','or','or','or','or'];for(const t of T){let k,n=0;do k=draw(t,r);while((L.some(x=>x.k===k)||this.has(k))&&n++<30);L.push({k,...(r()<.08?{hot:1}:{})})}s.m={d,l:L}}
    if(s.q?.d!==d){const r=rng(seedOf(d)*7+3),Q=GOALS.slice();const l=[];while(l.length<3)l.push({...Q.splice(Math.floor(r()*Q.length),1)[0],v:0});s.q={d,l}}return s}
  gift(d=today()){if(this.s.gift===d)return false;this.s.gift=d;this.s.packs.push('bronze');return true}
  buy(k){const s=this.s,i=s.m.l.findIndex(c=>c.k===k&&!c.sold);if(i<0||this.has(k))return false;const c=s.m.l[i],p=buyPrice(c);if(s.coins<p)return false;s.coins-=p;this.gain({k:c.k,...(c.hot?{hot:1}:{})});c.sold=1;return true}
  claim(i){const q=this.s.q.l[i];if(!q||q.v<q.n||q.ok)return null;q.ok=1;if(q.pack)this.s.packs.push(q.pack);if(q.coins)this.s.coins+=q.coins;return q}
  // ---------------------------------------------------------------- défis d'équipe : on rend des cartes contre un paquet
  can(ch,us){const L=us.map(u=>this.card(u)).filter(Boolean);return L.length===ch.n&&new Set(us).size===ch.n&&!us.some(u=>this.s.ten.includes(u))&&ch.ok(L.map(c=>({...src(c),o:ovrC(c)})))}
  options(ch){return this.s.cards.filter(c=>!this.s.ten.includes(c.u)&&(!ch.f||ch.f({...src(c),o:ovrC(c)}))).sort((a,b)=>ovrC(a)-ovrC(b))}
  trade(ch,us){if(!this.can(ch,us))return false;this.s.cards=this.s.cards.filter(c=>!us.includes(c.u));this.s.packs.push(ch.pack);this.s.done[ch.id]=(this.s.done[ch.id]||0)+1;return true}
  // ---------------------------------------------------------------- divisions
  /** adversaire : un vrai club ou une sélection de la force de la division */
  rival(W,r=Math.random){const T=64+(10-this.s.div)*2.7,L=Object.values(W).map(t=>[t,Math.abs(strength(t)-T)]).sort((a,b)=>a[1]-b[1]).slice(0,5);return L[Math.floor(r()*L.length)][0]}
  /** gf, ga : mes buts et les siens ; diff : niveau de l'ordinateur ; ab : abandon */
  after(gf,ga,win,diff='amateur',ab=false){const s=this.s,res=win>0?'w':win<0?'l':'d',mul={debutant:.8,amateur:1,pro:1.25,mondial:1.5,legende:1.8}[diff]||1;const coins=ab?0:Math.round((GAIN[res]+Math.min(gf,6)*GAIN.but)*mul/10)*10;s.coins+=coins;s[res]++;s.g++;s.pts+=res==='w'?3:res==='d'?1:0;const rep={res,coins,notes:[]};
    if(!ab){this.day();for(const q of s.q.l)if(!q.ok){const add={play:1,win:res==='w'?1:0,goals:gf,clean:ga===0?1:0,tight:res==='w'&&gf-ga<=2?1:0,big:gf-ga>=3?1:0}[q.t]||0;if(add&&q.v<q.n){q.v=Math.min(q.n,q.v+add);if(q.v>=q.n)rep.notes.push('Objectif réussi : '+q.d)}}}
    if(s.g>=SEASON){if(s.pts>=UP&&s.div>1){s.div--;const pk=s.div<=4?'or':'argent';s.packs.push(pk);rep.up=s.div;rep.notes.push(`Montée en division ${s.div} ! ${PACKS[pk].n} gagné.`)}else if(s.pts>=UP){s.packs.push('or','or');rep.up=1;rep.notes.push('Champion de la division 1 ! Deux paquets Or gagnés.')}else if(s.pts<DOWN&&s.div<10){s.div++;rep.down=s.div;rep.notes.push('Descente en division '+s.div+'.')}else{s.packs.push('bronze');rep.notes.push('Maintien en division '+s.div+'. Paquet Bronze gagné.')}s.best=Math.min(s.best,s.div);s.g=0;s.pts=0}
    return rep}
}
export const SEASON=8,UP=14,DOWN=6;
export const today=()=>{const d=new Date();return[d.getFullYear(),d.getMonth()+1,d.getDate()].join('-')};
const seedOf=d=>[...d].reduce((a,c)=>(a*31+c.charCodeAt(0))%2147483647,7);
export const GOALS=[{t:'play',n:3,d:'Jouer 3 matchs',coins:150},{t:'win',n:2,d:'Gagner 2 matchs',pack:'bronze'},{t:'goals',n:6,d:'Marquer 6 buts',coins:200},{t:'clean',n:1,d:'Finir un match sans encaisser',pack:'bronze'},{t:'tight',n:1,d:'Gagner un match serré (2 buts d’écart au plus)',coins:150},{t:'big',n:1,d:'Gagner avec 3 buts d’écart',coins:200}];
const one=(L,f)=>new Set(L.map(f)).size===1;
export const TRADES=[
 {id:'recyclage',n:4,t:'Recyclage',d:'4 cartes Bronze',f:x=>tierOf(x.p.ovr)==='bronze',ok:L=>L.every(x=>tierOf(x.p.ovr)==='bronze'),pack:'bronze'},
 {id:'n2',n:5,t:'La Nationale 2',d:'5 joueurs de '+LEAGUES.fr2.name,f:x=>x.t.league==='fr2',ok:L=>L.every(x=>x.t.league==='fr2'),pack:'bronze'},
 {id:'club',n:3,t:'Esprit de club',d:'3 joueurs du même club',ok:L=>one(L,x=>x.t.id),pack:'argent'},
 {id:'elite',n:5,t:'L’Élite',d:'5 joueurs de '+LEAGUES.fr1.name+' de 3 clubs différents au moins',f:x=>x.t.league==='fr1',ok:L=>L.every(x=>x.t.league==='fr1')&&new Set(L.map(x=>x.t.id)).size>=3,pack:'argent'},
 ...[['es','Espagne','espagnols'],['pt','Portugal','portugais'],['it','Italie','italiens']].map(([k,n,a])=>({id:k,n:5,t:n,d:`5 joueurs de clubs ${a}, de 3 clubs différents au moins`,f:x=>lgOf(x.t).startsWith(k),ok:L=>L.every(x=>lgOf(x.t).startsWith(k))&&new Set(L.map(x=>x.t.id)).size>=3,pack:'argent'})),
 {id:'or',n:6,t:'Grand échange',d:'6 cartes Argent ou mieux',f:x=>tierOf(x.p.ovr)!=='bronze',ok:L=>L.every(x=>tierOf(x.p.ovr)!=='bronze'),pack:'or'}];
