// Compétitions : championnat aller-retour, coupe à élimination directe, poules + phase finale. État 100 % JSON.
import {rng} from '../sim/const.js'; import {LEAGUES} from '../data/world.js';
const KO=n=>({2:'Finale',4:'Demi-finales',8:'Quarts de finale',16:'Huitièmes de finale',32:'Seizièmes de finale'})[n]||'Tour préliminaire';
const shuf=(a,r)=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(r()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
/** calendrier : méthode du cercle, domicile/extérieur alternés */
export function roundRobin(ids,dbl,r=Math.random){const a=shuf(ids,r);if(a.length%2)a.push(null);const n=a.length,R=[];for(let k=0;k<n-1;k++){const m=[];for(let i=0;i<n/2;i++){const h=a[i],b=a[n-1-i];if(h&&b)m.push((k+i)%2?{h,a:b}:{h:b,a:h})}R.push(m);a.splice(1,0,a.pop())}return dbl?[...R,...R.map(m=>m.map(x=>({h:x.a,a:x.h})))]:R}
export function makeLeague(id,name,teams,seed,dbl=true){return{id,name,type:'league',teams,cur:0,sc:{},rounds:roundRobin(teams,dbl,rng(seed)).map((m,i)=>({n:'Journée '+(i+1),m}))}}
export function makeCup(id,name,teams,seed){const t=shuf(teams,rng(seed));return{id,name,type:'cup',teams,cur:0,sc:{},rounds:[koRound(t)]}}
function koRound(t){const m=[];for(let i=0;i<t.length;i+=2)m.push({h:t[i],a:t[i+1]});return{n:KO(t.length),ko:true,m,neutral:t.length===2}}
/** groups : [[ids]] ; les deux premiers se qualifient */
export function makeGroups(id,name,groups,seed,dbl=false){const r=rng(seed),G=groups.map(g=>roundRobin(g,dbl,r)),n=Math.max(...G.map(g=>g.length)),rounds=[];for(let k=0;k<n;k++)rounds.push({n:'Poules – J'+(k+1),m:G.flatMap((g,i)=>(g[k]||[]).map(x=>({...x,g:i})))});return{id,name,type:'groups',teams:groups.flat(),groups,cur:0,sc:{},rounds}}
export function table(c,g=null){const T={};for(const t of g==null?c.teams:c.groups[g])T[t]={id:t,p:0,w:0,d:0,l:0,f:0,a:0,pts:0,form:[]};for(const R of c.rounds)if(!R.ko)for(const m of R.m){if(!m.s||g!=null&&m.g!==g)continue;const H=T[m.h],A=T[m.a],[x,y]=m.s;if(!H||!A)continue;H.p++;A.p++;H.f+=x;H.a+=y;A.f+=y;A.a+=x;if(x>y){H.w++;A.l++;H.pts+=3;H.form.push('V');A.form.push('D')}else if(y>x){A.w++;H.l++;A.pts+=3;A.form.push('V');H.form.push('D')}else{H.d++;A.d++;H.pts++;A.pts++;H.form.push('N');A.form.push('N')}}
  return Object.values(T).sort((a,b)=>b.pts-a.pts||(b.f-b.a)-(a.f-a.a)||b.f-a.f||(a.id<b.id?-1:1))}
export const round=c=>c.rounds[c.cur]||null;
export const fixtureOf=(c,t)=>{const r=round(c);return r&&r.m.find(m=>(m.h===t||m.a===t)&&!m.s)||null};
export const alive=(c,t)=>{if(c.done||!c.teams.includes(t))return false;if(c.type==='league')return true;for(let i=c.rounds.length-1;i>=0;i--){const R=c.rounds[i];if(!R.ko){return i>=c.cur||false}const m=R.m.find(m=>m.h===t||m.a===t);if(!m)return false;return!m.s||winnerOf(m)===t}return true};
export const winnerOf=m=>!m.s?null:m.s[0]>m.s[1]?m.h:m.s[1]>m.s[0]?m.a:m.so?(m.so[0]>m.so[1]?m.h:m.a):null;
const pois=(l,r)=>{let k=0,p=Math.exp(-l),s=p,u=r();while(u>s&&k<14){k++;p*=l/k;s+=p}return k};
/** score d'un match simulé, d = écart de force : sept fois sur dix c'est serré (3-2, 2-1, 2-0), sinon une équipe s'envole (5-0, 7-1) */
export function drawScore(d,r){if(r()<.22){const a=pois(5.9,r),b=pois(.8,r);return r()<1/(1+Math.exp(-d*.3))?[a,b]:[b,a]}const k=Math.exp(d*.045);return[pois(1.95*k,r),pois(1.95/k,r)]}
export function strength(team){const g=team.squad.filter(p=>p.pos==='G').sort((a,b)=>b.ovr-a.ovr)[0],f=team.squad.filter(p=>p.pos!=='G').sort((a,b)=>b.ovr-a.ovr).slice(0,8);const s=(f.slice(0,4).reduce((x,p)=>x+p.ovr,0)*.65+f.slice(4).reduce((x,p)=>x+p.ovr,0)*.35*4/Math.max(1,f.length-4))/4;return s*.78+(g?g.ovr:50)*.22}
/** résultat simulé d'un match non joué, avec buteurs */
export function simMatch(c,m,W,r,ko){const H=W[m.h],A=W[m.a],d=strength(H)-strength(A)+(c.neutral||round(c)?.neutral?0:1.6),[x,y]=drawScore(d,r);m.s=[x,y];if(ko&&x===y){if(r()<.45){m.s[r()<.5+d*.02?0:1]++;m.ot=true}else{let a=0,b=0;do{a=pois(1.6,r);b=pois(1.6,r)}while(a===b||a>5||b>5);m.so=[a,b]}}credit(c,H,m.s[0],r);credit(c,A,m.s[1],r);return m}
function credit(c,T,n,r){const f=T.squad.filter(p=>p.pos!=='G'),w=f.map(p=>Math.pow(p.attr.tir*(p.pos==='A'?1.12:p.pos==='D'?.86:1)/60,6)),s=w.reduce((a,b)=>a+b,0);for(let i=0;i<n;i++){let u=r()*s,j=0;while(j<f.length-1&&(u-=w[j])>0)j++;c.sc[f[j].id]=(c.sc[f[j].id]||0)+1}}
/** termine le tour courant : simule les autres rencontres puis génère le suivant */
export function finishRound(c,W,r=Math.random){const R=round(c);if(!R)return;for(const m of R.m)if(!m.s)simMatch(c,m,W,r,R.ko);c.cur++;
  if(c.cur<c.rounds.length)return;let q=null;if(c.type==='cup'||R.ko)q=R.m.map(winnerOf);else if(c.type==='groups'){const t=c.groups.map((_,i)=>table(c,i).slice(0,2).map(x=>x.id));q=[];const n=t.length;if(n===1)q=[t[0][0],t[0][1]];else for(let i=0;i<n;i+=2)q.push(t[i][0],t[i+1][1]);if(n>1)for(let i=0;i<n;i+=2)q.push(t[i+1][0],t[i][1])}
  if(!q){c.done=true;c.winner=table(c)[0].id;return}if(q.length===1){c.done=true;c.winner=q[0];return}c.rounds.push(koRound(q))}
export function scorers(c,W,n=10){const P={};for(const id of c.teams)for(const p of [...W[id].squad,...(W[id].reserve||[])])P[p.id]=[p,id];return Object.entries(c.sc).filter(([i])=>P[i]).map(([i,g])=>({p:P[i][0],team:P[i][1],g})).sort((a,b)=>b.g-a.g||b.p.ovr-a.p.ovr).slice(0,n)}
/** enregistre un match réellement joué */
export function record(c,fx,res){fx.s=res.score.slice();if(res.so)fx.so=res.so.slice();fx.played=true;for(const T of res.players)for(const p of T)if(p.g)c.sc[p.id]=(c.sc[p.id]||0)+p.g}
export const TOURNEYS={
 elite:{n:LEAGUES.fr1.name,d:`${LEAGUES.fr1.clubs.length} clubs, ${LEAGUES.fr1.clubs.length*2-2} journées aller-retour`,make:(W,s)=>makeLeague('elite',LEAGUES.fr1.name,ids(W,'fr1'),s)},
 coupe:{n:'Coupe nationale',d:'16 clubs, élimination directe',make:(W,s)=>makeCup('coupe','Coupe nationale',[...ids(W,'fr1'),...ids(W,'fr2').slice(0,16-ids(W,'fr1').length)],s)},
 europe:{n:'Ligue européenne des clubs',d:'16 clubs, 4 poules puis phase finale',make:(W,s)=>makeGroups('europe','Ligue européenne',pots([...ids(W,'eu'),...ids(W,'fr1').slice(0,4)],W,s),s)},
 euro:{n:'Championnat d’Europe des nations',d:'8 sélections, 2 poules puis demi-finales',make:(W,s)=>makeGroups('euro','Championnat d’Europe',pots(['ESP','POR','ITA','FRA','SUI','GER','ENG','AUT'].map(x=>'nat_'+x),W,s),s)},
 monde:{n:'Coupe du monde',d:'16 sélections, 4 poules puis phase finale',make:(W,s)=>makeGroups('monde','Coupe du monde',pots(ids(W,'nat'),W,s),s)}};
export const ids=(W,l)=>Object.values(W).filter(t=>t.league===l).map(t=>t.id);
export function pots(t,W,seed){const r=rng(seed),n=t.length/4,s=t.slice().sort((a,b)=>strength(W[b])-strength(W[a])),G=Array.from({length:n},()=>[]);for(let p=0;p<4;p++)shuf(s.slice(p*n,p*n+n),r).forEach((x,i)=>G[i].push(x));return G}
