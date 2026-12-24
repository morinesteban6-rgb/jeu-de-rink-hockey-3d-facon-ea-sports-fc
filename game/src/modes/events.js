// Compétitions et progression d'Ultimate Pro : Week-end Champions, Draft, saison, objectifs, défis, album.
import {rng} from '../sim/const.js'; import {LEAGUES,lgOf} from '../data/world.js'; import {catalog,src,tierOf,draw,weekOf,weekTeam,eventOf,starOf,rivalTeam,clubName} from './cards.js';
// ================================================================ Week-end Champions
export const QUAL=16,QP={w:4,d:2,l:1},CMAX=15;
/** paliers : victoires au moins, du plus haut au plus bas */
export const RANKS=[{w:14,n:'Légende',coins:20000,jet:120,packs:['champion','champion','elite','choix']},{w:12,n:'Élite',coins:14000,jet:80,packs:['champion','elite','choix']},{w:10,n:'Platine',coins:10000,jet:50,packs:['champion','or','choix']},{w:8,n:'Or',coins:7000,jet:30,packs:['champion','or','or']},{w:6,n:'Argent',coins:4500,jet:20,packs:['or','or']},{w:4,n:'Bronze',coins:3000,jet:10,packs:['or','argent']},{w:2,n:'Espoir',coins:1500,packs:['argent','argent']},{w:0,n:'Participant',coins:500,packs:['bronze']}];
export const rankOf=w=>RANKS.find(r=>w>=r.w);
/** ouvert du vendredi au dimanche, heure du téléphone */
export const champOpen=now=>[5,6,0].includes(new Date(now).getDay());
/** début (vendredi 0 h) et fin (lundi 0 h) du week-end de la semaine en cours */
export const champSpan=now=>{const d=new Date(now);d.setHours(0,0,0,0);d.setDate(d.getDate()-((d.getDay()||7)-1)+4);const a=+d;d.setDate(d.getDate()+3);return[a,+d]};
export const champState=(d,now=Date.now())=>{const c=d.s.ch,R=c.run;if(R&&(R.w!==weekOf(now)||R.m.length>=CMAX))return'claim';if(R)return'on';if(c.last===weekOf(now))return'done';if(!champOpen(now))return'wait';return c.tick?'ready':'qual'};
export function champStart(d,now=Date.now()){if(champState(d,now)!=='ready')return false;const c=d.s.ch;c.tick=0;c.run={w:weekOf(now),m:[],gf:0,ga:0,seed:Math.floor(Math.random()*1e6)};return true}
export const champWins=R=>R.m.filter(x=>x==='w').length;
export const champDiff=w=>w<4?'amateur':w<10?'pro':'mondial';
export const champRival=(d,make)=>{const R=d.s.ch.run,w=champWins(R);return rivalTeam(70+w*1.25,R.seed+R.m.length*7,make)};
export function champAfter(d,gf,ga,won){const R=d.s.ch.run;if(!R||R.m.length>=CMAX)return null;R.m.push(won?'w':'l');R.gf+=gf;R.ga+=ga;delete R.on;if(won)d.bump('champ',1);return R}
export function champClaim(d,now=Date.now()){if(champState(d,now)!=='claim')return null;const c=d.s.ch,R=c.run,w=champWins(R),k=rankOf(w);c.run=null;c.last=R.w;c.best=Math.max(c.best||0,w);c.hist=[{w:R.w,v:w},...(c.hist||[])].slice(0,8);d.give(k);return{...k,wins:w}}
/** classement contre 99 clubs tenus par le jeu : leurs victoires avancent pendant le week-end */
export function champTable(d,now=Date.now()){const R=d.s.ch.run,W=R?.w??weekOf(now),r=rng(W*71+9),[a,b]=champSpan(now),f=R&&R.w!==weekOf(now)?1:Math.min(1,Math.max(0,(now-a)/(b-a)));const L=[];for(let i=0;i<99;i++){const p=.22+.72*Math.pow(r(),1.1),pace=.75+r()*.6,n=Math.min(CMAX,Math.floor(CMAX*Math.min(1,f*pace)));let w=0,g=0;for(let j=0;j<CMAX;j++){const v=r()<p,x=Math.floor(r()*4);if(j<n){w+=v;g+=v?1+x:-1-x}}L.push({n:clubName(i),w,p:n,g})}if(R)L.push({n:d.s.name,me:1,w:champWins(R),p:R.m.length,g:R.gf-R.ga});return L.sort((x,y)=>y.w-x.w||y.g-x.g||x.p-y.p).map((x,i)=>({...x,i:i+1}))}
// ================================================================ Draft : on choisit dix joueurs, un sur cinq à chaque fois, puis quatre matchs couperets
export const DPRICE={coins:2500,jet:60},DPOS=[['G','Gardien'],['D','Défenseur'],['D','Défenseur'],['M','Milieu'],['M','Milieu'],['A','Attaquant'],['A','Attaquant'],['F','Remplaçant'],['F','Remplaçant'],['G','Gardien remplaçant']],DWIN=4;
export const DREW=[{coins:500,packs:['bronze']},{coins:1000,packs:['argent']},{coins:1500,packs:['or']},{coins:2500,packs:['or','or']},{coins:4000,jet:30,packs:['elite']}];
const fits=(P,x)=>P==='F'?x.p.pos!=='G':P==='A'?['A','L'].includes(x.p.pos):x.p.pos===P;
function five(d,r,now){const D=d.s.dr,P=DPOS[D.t.length][0],out=[],W=weekOf(now),no=k=>D.t.some(c=>c.k===k)||out.some(c=>c.k===k),SP=[...weekTeam(W),...eventOf(W).cards].filter(c=>fits(P,src(c)));if(SP.length&&r()<.3){const c=SP[Math.floor(r()*SP.length)];if(!no(c.k))out.push({...c})}let g=0;while(out.length<5&&g++<200){const k=draw(r()<.62?'or':'argent',r,x=>fits(P,x));if(!no(k))out.push(r()<.08?{k,v:'feu'}:{k})}D.o=out}
export function draftStart(d,pay,now=Date.now(),r=Math.random){const s=d.s;if(s.dr)return false;const free=s.drw!==weekOf(now);if(pay==='free'){if(!free)return false;s.drw=weekOf(now)}else if(pay==='jet'){if(s.jet<DPRICE.jet)return false;s.jet-=DPRICE.jet}else{if(s.coins<DPRICE.coins)return false;s.coins-=DPRICE.coins}s.dr={t:[],o:[],w:0,seed:Math.floor(r()*1e6)};five(d,r,now);return true}
export function draftPick(d,i,now=Date.now(),r=Math.random){const D=d.s.dr;if(!D||!D.o[i]||D.t.length>=DPOS.length)return false;D.t.push(D.o[i]);D.o=[];if(D.t.length<DPOS.length)five(d,r,now);return true}
export const draftReady=d=>d.s.dr?.t.length===DPOS.length&&!d.s.dr.end;
export const draftRival=(d,make)=>rivalTeam(75+d.s.dr.w*3,d.s.dr.seed+d.s.dr.w*13,make);
export const draftDiff=w=>w<2?'amateur':'pro';
export function draftAfter(d,won){const D=d.s.dr;delete D.on;if(won){D.w++;d.bump('draft',1)}if(!won||D.w>=DWIN)D.end=1;return D}
export function draftClaim(d){const D=d.s.dr;if(!D?.end)return null;const k=DREW[D.w];d.s.st.dbest=Math.max(d.s.st.dbest||0,D.w);d.s.dr=null;d.give(k);return{...k,wins:D.w}}
// ================================================================ saison : trente paliers en six semaines
export const LV=500,LEVELS=30,SWEEKS=6,PASS=600;
export const seasonOf=now=>Math.floor(weekOf(now)/SWEEKS);
export const seasonLeft=now=>SWEEKS-weekOf(now)%SWEEKS;
/** récompense gratuite et récompense du pass pour chaque palier ; tout est fixe et visible d'avance */
export function reward(se,l){const F=l===30?{jet:50,packs:['elite']}:l%5===0?{jet:20,packs:['or']}:l%5===3?{packs:['argent']}:l%2?{coins:300+l*20}:{packs:['bronze']};
  const P=l===30?{card:starOf(se)}:l===10?{kit:'pass1'}:l===20?{kit:'pass2'}:l%10===5?{packs:['elite']}:l%3===0?{jet:40}:l%4===0?{packs:['choix']}:l%2?{coins:600+l*30}:{packs:['or']};return{f:F,p:P}}
export const level=d=>Math.min(LEVELS,Math.floor(d.s.se.xp/LV));
export const toClaim=d=>{const S=d.s.se,n=level(d),L=[];for(let l=1;l<=n;l++){if(!S.f.includes(l))L.push([l,'f']);if(S.pass&&!S.p.includes(l))L.push([l,'p'])}return L};
export function claimLevel(d,l,w){const S=d.s.se;if(l>level(d)||l<1||S[w].includes(l)||w==='p'&&!S.pass)return null;S[w].push(l);const R=reward(S.id,l)[w];d.give(R);return R}
export function buyPass(d){const s=d.s;if(s.se.pass||s.jet<PASS)return false;s.jet-=PASS;s.se.pass=1;return true}
/** nouvelle saison : ce qui était gagné et pas encore pris est donné */
export function season(d,now=Date.now()){const s=d.s,id=seasonOf(now);if(s.se?.id===id)return 0;let n=0;if(s.se){const L=toClaim(d);n=L.length;for(const[l,w]of L)claimLevel(d,l,w)}s.se={id,xp:0,pass:0,f:[],p:[]};return n}
// ================================================================ objectifs
export const GOALS=[{t:'play',n:3,d:'Jouer 3 matchs',coins:150},{t:'win',n:2,d:'Gagner 2 matchs',pack:'bronze'},{t:'goals',n:6,d:'Marquer 6 buts',coins:200},{t:'clean',n:1,d:'Finir un match sans encaisser',pack:'bronze'},{t:'tight',n:1,d:'Gagner un match serré (2 buts d’écart au plus)',coins:150},{t:'big',n:1,d:'Gagner avec 3 buts d’écart',coins:200},{t:'open',n:2,d:'Ouvrir 2 paquets',coins:100},{t:'sell',n:1,d:'Vendre un joueur sur le marché',coins:150}];
export const WEEKLY=[{t:'play',n:12,d:'Jouer 12 matchs',pack:'argent'},{t:'win',n:7,d:'Gagner 7 matchs',pack:'or'},{t:'goals',n:25,d:'Marquer 25 buts',coins:1200},{t:'clean',n:3,d:'Finir 3 matchs sans encaisser',pack:'argent'},{t:'sell',n:4,d:'Vendre 4 joueurs sur le marché',coins:800},{t:'trade',n:3,d:'Réussir 3 échanges',pack:'argent'}];
/** jalons : une seule fois ; v lit la valeur atteinte */
export const JALONS=[{k:'m10',d:'Jouer 10 matchs',n:10,v:d=>d.s.w+d.s.d+d.s.l,packs:['argent']},{k:'w25',d:'Gagner 25 matchs',n:25,v:d=>d.s.w,packs:['or']},{k:'w100',d:'Gagner 100 matchs',n:100,v:d=>d.s.w,packs:['elite'],jet:30},{k:'b100',d:'Marquer 100 buts',n:100,v:d=>d.s.st.goals||0,packs:['or']},{k:'b500',d:'Marquer 500 buts',n:500,v:d=>d.s.st.goals||0,packs:['elite'],jet:30},{k:'p25',d:'Ouvrir 25 paquets',n:25,v:d=>d.s.st.open||0,coins:2000},{k:'v20',d:'Vendre 20 joueurs sur le marché',n:20,v:d=>d.s.st.sell||0,coins:2500},{k:'c300',d:'Découvrir 300 joueurs',n:300,v:d=>Object.keys(d.s.seen).length,packs:['choix']},{k:'c800',d:'Découvrir 800 joueurs',n:800,v:d=>Object.keys(d.s.seen).length,packs:['elite','choix'],jet:50},{k:'d5',d:'Atteindre la division 5',n:6,v:d=>11-d.s.best,packs:['or'],coins:1500},{k:'d1',d:'Atteindre la division 1',n:10,v:d=>11-d.s.best,packs:['elite','elite'],jet:50},{k:'ch8',d:'Gagner 8 matchs dans un Week-end Champions',n:8,v:d=>Math.max(d.s.ch.best||0,d.s.ch.run?champWins(d.s.ch.run):0),packs:['champion']},{k:'dr4',d:'Gagner une Draft entière',n:4,v:d=>Math.max(d.s.st.dbest||0,d.s.dr?.w||0),packs:['choix']}];
export function claimJalon(d,k){const J=JALONS.find(x=>x.k===k);if(!J||d.s.ja[k]||J.v(d)<J.n)return null;d.s.ja[k]=1;d.give(J);return J}
// ================================================================ défis : on rend des cartes contre un paquet, un nombre limité de fois par semaine
const one=(L,f)=>new Set(L.map(f)).size===1;
export const TRADES=[
 {id:'recyclage',lim:5,n:4,t:'Recyclage',d:'4 cartes Bronze',f:x=>tierOf(x.p.ovr)==='bronze',pack:'bronze'},
 {id:'n2',lim:2,n:5,t:'La Nationale 2',d:'5 joueurs de '+LEAGUES.fr2.name,f:x=>x.t.league==='fr2',pack:'argent'},
 {id:'club',lim:2,n:3,t:'Esprit de club',d:'3 joueurs différents du même club',ok:L=>one(L,x=>x.t.id)&&new Set(L.map(x=>x.k)).size===3,pack:'argent'},
 {id:'elite',lim:2,n:5,t:'L’Élite',d:'5 joueurs de '+LEAGUES.fr1.name+' de 3 clubs différents au moins',f:x=>x.t.league==='fr1',ok:L=>new Set(L.map(x=>x.t.id)).size>=3,pack:'or'},
 ...[['es','Espagne','espagnols'],['pt','Portugal','portugais'],['it','Italie','italiens']].map(([k,n,a])=>({id:k,lim:2,n:5,t:n,d:`5 joueurs de clubs ${a}, de 3 clubs différents au moins`,f:x=>lgOf(x.t).startsWith(k),ok:L=>new Set(L.map(x=>x.t.id)).size>=3,pack:'argent'})),
 {id:'gardiens',lim:1,n:4,t:'La muraille',d:'4 gardiens',f:x=>x.p.pos==='G',pack:'argent'},
 {id:'or',lim:3,n:6,t:'Grand échange',d:'6 cartes Argent ou mieux',f:x=>x.o>=70,pack:'or'},
 {id:'special',lim:1,n:3,t:'Collection spéciale',d:'3 cartes spéciales',f:x=>!!x.v,pack:'elite'},
 {id:'choix',lim:1,n:5,t:'Le recruteur',d:'5 cartes notées 82 ou plus',f:x=>x.o>=82,pack:'choix'}];
// ================================================================ album : tous les joueurs d'un club, une récompense
let CL=null;
export const clubs=()=>CL||(CL=Object.values([...catalog().values()].reduce((a,x)=>((a[x.t.id]??={t:x.t,L:[]}).L.push(x),a),{})).map(c=>({...c,avg:c.L.reduce((a,x)=>a+x.p.ovr,0)/c.L.length})).map(c=>({...c,r:{coins:Math.round(c.avg)*20,packs:[c.avg>=78?'elite':c.avg>=70?'or':'argent']}})));
export const albumOf=(d,c)=>c.L.filter(x=>d.s.seen[x.k]).length;
export function claimClub(d,id){const c=clubs().find(x=>x.t.id===id);if(!c||d.s.al[id]||albumOf(d,c)<c.L.length)return null;d.s.al[id]=1;d.give(c.r);return c.r}
// ================================================================ maillots de l'équipe
export const KITS=[{id:'nuit',n:'Nuit',colors:['#0c1226','#38c6ff'],pattern:'chevron',coins:3000,jet:80},{id:'braise',n:'Braise',colors:['#d5351c','#ffb000'],pattern:'degrade',coins:3000,jet:80},{id:'banquise',n:'Banquise',colors:['#f4f8fb','#4aa8d8'],pattern:'epaules',coins:3000,jet:80},{id:'foret',n:'Forêt',colors:['#0f5a37','#e9d27a'],pattern:'echarpe',coins:4500,jet:120},{id:'corsaire',n:'Corsaire',colors:['#14161c','#f4f5f7'],pattern:'cerceaux',coins:4500,jet:120},{id:'violette',n:'Violette',colors:['#5a2a86','#f3e9ff'],pattern:'rayures',coins:4500,jet:120},{id:'retro',n:'Rétro',colors:['#f2e4c4','#8c1f28'],pattern:'moitie',coins:7000,jet:180},{id:'or',n:'Lingot',colors:['#e0b13a','#1b1407'],pattern:'pinstripe',coins:9000,jet:220},{id:'pass1',n:'Horizon',colors:['#ff7a45','#33206b'],pattern:'degrade',pass:10},{id:'pass2',n:'Prestige',colors:['#101216','#e0b13a'],pattern:'pinstripe',pass:20}];
