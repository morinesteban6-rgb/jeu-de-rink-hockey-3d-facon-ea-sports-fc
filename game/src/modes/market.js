// Marché des transferts d'Ultimate Pro. Sans serveur, les autres clubs sont tenus par le jeu : ils mettent en vente, surenchérissent et achètent vos cartes selon le prix demandé.
import {rng,clamp} from '../sim/const.js'; import {catalog,src,ovrC,draw,mv,value,weekOf,weekTeam,eventOf,seedOf} from './cards.js';
export const HOUR=36e5,TAX=.05,MAXTR=30,MAXBID=5,PER=30;
export const DUR=[[1,'1 heure'],[6,'6 heures'],[24,'24 heures']];
const r10=x=>Math.max(20,Math.round(x/10)*10);
/** offres d'une tranche d'une heure ; elles finissent entre 10 min et 2 h après l'heure pile */
function slot(d,h){const s=d.s,r=rng(seedOf('m'+h+'/'+(s.uid0??=Math.floor(Math.random()*1e6)))),t0=h*HOUR,W=weekOf(t0),L=[];
  for(let i=0;i<PER;i++){const u=r();let c;if(r()<.16){const x=r();c=x<.45?{k:draw(r()<.5?'or':'argent',r),v:'feu'}:x<.72?{...weekTeam(W)[Math.floor(r()*12)]}:x<.93?{...eventOf(W).cards[Math.floor(r()*12)]}:{k:draw('or',r),v:'champ'}}else c={k:draw(u<.15?'bronze':u<.5?'argent':'or',r)};
    const m=mv(c,t0),buy=r10(m*(.92+r()*.5)),from=r10(m*(.4+r()*.25)),max=Math.min(buy-10,r10(m*(.7+r()*.38)));L.push({id:h*100+i,c,buy,from,max:Math.max(from,max),t0,end:t0+(10+Math.floor(r()*110))*6e4})}return L}
let memo={};
export function offers(d,now=Date.now()){const h=Math.floor(now/HOUR),key=h+'/'+d.s.uid0;if(memo.key!==key||d.s.uid0==null)memo={L:[...slot(d,h-1),...slot(d,h)],key:h+'/'+d.s.uid0};const no=new Set(d.s.mk.no);return memo.L.filter(o=>o.end>now&&!no.has(o.id)&&catalog().has(o.c.k)).sort((a,b)=>a.end-b.end)}
/** enchère affichée des autres clubs à cet instant */
export const cur=(o,now=Date.now())=>r10(o.from+(o.max-o.from)*Math.pow(clamp((now-o.t0)/(o.end-o.t0),0,1),1.4));
export const step=p=>p<500?20:p<2000?50:p<8000?100:250;
export const bidOf=(d,id)=>d.s.mk.bids.find(b=>b.id===id);
/** montant minimal pour prendre la tête */
export const minBid=(o,now=Date.now())=>{const c=cur(o,now);return c+step(c)};
export function buyNow(d,o,now=Date.now()){const s=d.s;if(now>=o.end||s.mk.no.includes(o.id)||s.coins+(bidOf(d,o.id)?.x||0)<o.buy)return null;const b=bidOf(d,o.id);if(b){s.coins+=b.x;s.mk.bids=s.mk.bids.filter(x=>x!==b)}s.coins-=o.buy;s.mk.no.push(o.id);d.bump('buy',1);return d.gain(o.c)}
/** les pièces sont bloquées tant que l'enchère court, rendues si un autre club l'emporte */
export function bid(d,o,x,now=Date.now()){const s=d.s,b=bidOf(d,o.id);if(now>=o.end||x<minBid(o,now)||x>=o.buy||b&&x<=b.x||!b&&s.mk.bids.length>=MAXBID||s.coins+(b?.x||0)<x)return false;if(b){s.coins-=x-b.x;b.x=x}else{s.coins-=x;s.mk.bids.push({id:o.id,c:o.c,x,max:o.max,from:o.from,t0:o.t0,end:o.end,buy:o.buy})}return true}
export const leads=(b,now=Date.now())=>b.x>=cur(b,now);
/** agent : n'importe quel joueur du catalogue, tout de suite, plus cher que le marché */
export const agentPrice=(c,now=Date.now())=>r10(mv(c,now)*1.6);
export function agent(d,k,now=Date.now()){const c={k},p=agentPrice(c,now);if(!catalog().has(k)||d.s.coins<p)return null;d.s.coins-=p;d.bump('buy',1);return d.gain(c)}
// ---------------------------------------------------------------- vente
/** chance de vente (0 à 1) selon le rapport entre prix demandé et cours */
export const odds=(c,p,now=Date.now())=>clamp((1.46-p/mv(c,now))/.5,0,1);
export function list(d,u,p,h,now=Date.now(),r=Math.random){const s=d.s,c=d.card(u);if(!c||s.ten.includes(u)||s.mk.tr.length>=MAXTR||!DUR.some(x=>x[0]===h))return false;p=Math.round(p);if(!(p>=value(c)&&p<=mv(c,now)*5))return false;const q=odds(c,p,now),T=h*HOUR;s.cards=s.cards.filter(x=>x!==c);s.mk.tr.push({c,p,end:now+T,at:r()<q?now+Math.round(T*clamp(.04+r()*.9*(1.15-q*.7),.02,.97)):0});return true}
/** retirer une carte de la vente */
export function unlist(d,u,now=Date.now()){const s=d.s;settle(d,now);const t=s.mk.tr.find(x=>x.c.u===u);if(!t)return false;s.mk.tr=s.mk.tr.filter(x=>x!==t);s.cards.push(t.c);d.fill();return true}
/** règle tout ce qui est arrivé à terme : ventes, invendus, enchères */
export function settle(d,now=Date.now()){const s=d.s,m=s.mk,out=[],keep=[];
  for(const t of m.tr){if(t.at&&t.at<=now){const g=Math.floor(t.p*(1-TAX));s.coins+=g;d.bump('sell',1);out.push({t:'sold',c:t.c,coins:g})}else if(t.end<=now){s.cards.push(t.c);out.push({t:'back',c:t.c})}else keep.push(t)}m.tr=keep;
  const bs=[];for(const b of m.bids){if(b.end>now){bs.push(b);continue}m.no.push(b.id);if(b.x>=b.max){d.bump('buy',1);out.push({t:'won',c:d.gain(b.c).c,coins:b.x})}else{s.coins+=b.x;out.push({t:'lost',c:b.c,coins:b.x})}}m.bids=bs;
  const lim=(Math.floor(now/HOUR)-2)*100;m.no=m.no.filter(i=>i>=lim);if(out.length)d.fill();return out}
