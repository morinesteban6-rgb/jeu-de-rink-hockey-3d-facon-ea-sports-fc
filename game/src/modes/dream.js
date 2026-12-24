// Ultimate Pro : l'équipe du joueur, ses cartes, ses pièces et ses jetons, les divisions. Cartes : cards.js, marché : market.js, compétitions et progression : events.js.
import {clamp,rng} from '../sim/const.js'; import {buildWorld,allOf,ovrOf} from '../data/world.js'; import {strength} from './compet.js';
import {catalog,src,ovrC,bonus,tierOf,value,draw,PACKS,EVTS,chemOf,roll,weekOf,seedOf} from './cards.js'; import {TRADES,GOALS,WEEKLY,KITS,QP,QUAL,season} from './events.js';
export * from './cards.js'; export {TRADES,GOALS};
/** boutique de jetons (argent réel). false : tout le jeu reste jouable, sans jetons à vendre */
export const SHOP=true;
/** jetons : identifiants à créer à l'identique dans App Store Connect et la Play Console (achats « consommables »). eur : prix conseillé, le vrai prix vient du store */
export const OFFERS=[
 {id:'fr.hc27.jetons100',n:'Poignée',jet:100,eur:.99},
 {id:'fr.hc27.jetons530',n:'Bourse',jet:530,eur:4.99},
 {id:'fr.hc27.jetons1150',n:'Sacoche',jet:1150,eur:9.99},
 {id:'fr.hc27.jetons2400',n:'Coffre',jet:2400,eur:19.99},
 {id:'fr.hc27.jetons6500',n:'Trésor',jet:6500,eur:49.99}];
/** plafond d'achats par mois, en euros ; -1 : aucun */
export const LIMITS=[0,10,20,50,100,-1];
/** pièces d'un match : volontairement peu, avant le bonus de difficulté */
export const GAIN={w:200,d:110,l:60,but:15};
export const SEASON=8,UP=14,DOWN=6;
export const today=(now=Date.now())=>{const d=new Date(now);return[d.getFullYear(),d.getMonth()+1,d.getDate()].join('-')};
const month=now=>{const d=new Date(now);return d.getFullYear()+'-'+(d.getMonth()+1)};

export class Dream{
  constructor(s){this.s=s;this.migrate();this.ensure();this.fill()}
  /** champs ajoutés au fil des versions ; écarte les cartes de joueurs retirés du jeu et rend l'argent bloqué dessus */
  ensure(){const s=this.s,C=catalog();s.jet??=0;s.st??={};s.ja??={};s.al??={};s.kits??=[];s.kit??='';s.mk??={tr:[],bids:[],no:[]};s.ch??={qp:0,tick:0,run:null};s.dr??=null;s.lim??=50;s.sp??={m:'',e:0};s.tw??={w:0,c:{}};s.tx??=[];
    for(const c of s.cards)if(c.hot){delete c.hot;c.v='feu'}if(s.m){delete s.m}s.cards=s.cards.filter(c=>C.has(c.k));s.mk.tr=s.mk.tr.filter(t=>C.has(t.c.k));s.mk.bids=s.mk.bids.filter(b=>C.has(b.c.k)||(s.coins+=b.x,false));if(s.dr&&[...s.dr.t,...s.dr.o].some(c=>!C.has(c.k))){s.dr=null;s.packs.push('or')}if(s.pick&&s.pick.some(c=>!C.has(c.k))){s.pick=null;s.packs.push('choix')}
    s.packs=s.packs.filter(p=>PACKS[p]);if(!s.seen){s.seen={};for(const c of s.cards)s.seen[c.k]=1}const U=new Set(s.cards.map(c=>c.u));s.ten=s.ten.filter(u=>U.has(u))}
  /** collections d'avant ce choix de clubs : chaque carte retirée est remplacée par une autre de même rang et de même poste */
  migrate(r=Math.random){const s=this.s;if(s.pv>=2)return;s.pv=2;const C=catalog();if(!s.cards.some(c=>!C.has(c.k)))return;const old=new Map();for(const t of Object.values(buildWorld()))for(const p of allOf(t))old.set(t.id+':'+p.first+p.name,p);
    for(const c of s.cards)if(!C.has(c.k)){const p=old.get(c.k);if(!p)continue;const G=p.pos==='G',f=x=>(x.p.pos==='G')===G&&!s.cards.some(q=>q.k===x.k),T=p.ovr>=78?['or','argent','bronze']:p.ovr>=68?['argent','bronze','or']:['bronze','argent','or'],t=T.find(t=>[...C.values()].some(x=>tierOf(x.p.ovr)===t&&f(x)));if(t)c.k=draw(t,r,f)}s.swap=1}
  static create(o={},r=Math.random){const s={v:1,pv:2,uid:1,name:o.name||'Mon équipe',short:(o.short||'MOI').slice(0,3).toUpperCase(),colors:o.colors||['#f5d21f','#111318'],pattern:o.pattern||'flancs',crest:o.crest??2,coins:500,cards:[],ten:[],tac:{form:'carre',def:'individuelle',press:.55,style:'equilibre'},packs:['argent','argent'],div:10,g:0,pts:0,w:0,d:0,l:0,best:10,q:null,gift:'',log:[]};
    const has=new Set(),add=(tier,f)=>{let k;do k=draw(tier,r,f);while(has.has(k));has.add(k);s.cards.push({u:s.uid++,k})};
    const low=x=>x.p.ovr<=68;add('bronze',x=>low(x)&&x.p.pos==='G');add('bronze',x=>low(x)&&x.p.pos==='G');for(let i=0;i<7;i++)add('bronze',x=>low(x)&&x.p.pos!=='G');add('or',x=>x.p.pos!=='G'&&x.p.ovr<=82);return new Dream(s)}
  card(u){return this.s.cards.find(c=>c.u===u)}
  has(k){return this.s.cards.some(c=>c.k===k)}
  // ---------------------------------------------------------------- équipe
  /** complète le dix : deux gardiens (premier et dernier), huit joueurs de champ, jamais deux fois le même joueur */
  fill(auto){const s=this.s,G=u=>src(this.card(u)).p.pos==='G',all=g=>s.cards.filter(c=>(src(c).p.pos==='G')===g).sort((a,b)=>ovrC(b)-ovrC(a)).map(c=>c.u),keep=auto?[]:s.ten,seen=new Set(),take=(L,n)=>{const o=[];for(const u of L){const k=this.card(u).k;if(o.length<n&&!seen.has(k)){seen.add(k);o.push(u)}}return o};const g=take([...keep.filter(G),...all(true)],2),f=take([...keep.filter(u=>!G(u)),...all(false)],8);s.ten=[g[0],...f,g[1]].filter(u=>u!=null)}
  chem(u){return chemOf(this.card(u),this.s.ten.map(x=>this.card(x)))}
  chemTotal(){return this.s.ten.reduce((a,u)=>a+this.chem(u),0)}
  /** joueur prêt à jouer : notes de la carte + bonus de collectif */
  player(c,boost=0){const{p,i}=src(c),b=bonus(c)+boost,foc=c.v==='evt'?EVTS.find(e=>e.k===c.e)?.foc||[]:[],attr={};for(const k in p.attr)attr[k]=k==='ref'&&p.pos!=='G'?p.attr[k]:clamp(p.attr[k]+b+(foc.includes(k)?3:0),1,99);const q={...p,attr,id:c.u?1000000+c.u:900000+i,fit:1,mor:.7};delete q.inj;q.ovr=ovrOf(q);q.card=c.u;return q}
  /** équipe jouable à partir d'une liste de cartes */
  squad(L,o){const us=new Set(),sq=L.map(c=>{const q=this.player(c,chemOf(c,L));let n=q.num||2;while(us.has(n))n=n%98+1;us.add(n);q.num=n;return q});return{city:'',logo:null,league:'reve',arena:'gym',sponsor:'ROLLTECH',squad:sq,reserve:[],tactics:{form:'carre',def:'individuelle',press:.55,style:'equilibre'},budget:0,...o}}
  /** tenue portée : celle du club, ou un maillot débloqué */
  look(){const k=this.s.kits.includes(this.s.kit)&&KITS.find(x=>x.id===this.s.kit);return k||this.s}
  meta(){const s=this.s,k=this.look();return{id:'reve',name:s.name,short:s.short,colors:k.colors,pattern:k.pattern,crest:s.crest,tactics:s.tac}}
  team(){return this.squad(this.s.ten.map(u=>this.card(u)),this.meta())}
  draftTeam(){return this.squad(this.s.dr.t,{...this.meta(),id:'draft'})}
  rivalMake(){return(L,o)=>this.squad(L,o)}
  ready(){const L=this.s.ten.map(u=>src(this.card(u)).p.pos);return L.filter(x=>x==='G').length>=1&&L.filter(x=>x!=='G').length>=5}
  buyKit(id,cur){const s=this.s,k=KITS.find(x=>x.id===id);if(!k||k.pass||s.kits.includes(id))return false;if(cur==='jet'){if(s.jet<k.jet)return false;s.jet-=k.jet}else{if(s.coins<k.coins)return false;s.coins-=k.coins}s.kits.push(id);s.kit=id;return true}
  // ---------------------------------------------------------------- gains
  /** ajoute une carte ; dup : le joueur était déjà dans le club */
  gain(c){const s=this.s,dup=this.has(c.k),nw=!s.seen[c.k],n={u:s.uid++,k:c.k,...(c.v?{v:c.v}:{}),...(c.e?{e:c.e}:{})};s.cards.push(n);s.seen[c.k]=1;this.fill();return{c:n,dup,nw}}
  /** verse une récompense : {coins, jet, packs, card, kit} */
  give(R){const s=this.s;if(R.coins)s.coins+=R.coins;if(R.jet)s.jet+=R.jet;if(R.packs)s.packs.push(...R.packs);if(R.pack)s.packs.push(R.pack);if(R.card)this.gain(R.card);if(R.kit&&!s.kits.includes(R.kit))s.kits.push(R.kit);return R}
  // ---------------------------------------------------------------- paquets
  buyPack(t,cur='coins'){const P=PACKS[t],s=this.s;if(cur==='jet'){if(!P.jet||s.jet<P.jet)return false;s.jet-=P.jet}else{if(!P.price||s.coins<P.price)return false;s.coins-=P.price}s.packs.push(t);return true}
  /** ouvre un paquet gagné ou acheté ; un « Choix du joueur » attend la décision dans s.pick */
  usePack(i,r=Math.random,now=Date.now()){const s=this.s;if(s.pick)return[];const t=s.packs.splice(i,1)[0];if(!t)return[];this.bump('open',1);const L=roll(t,r,now);if(PACKS[t].pick){s.pick=L;return[]}return L.map(c=>this.gain(c))}
  choose(i){const s=this.s,c=s.pick?.[i];if(!c)return null;s.pick=null;return this.gain(c)}
  /** vente rapide au jeu, sous le prix du marché */
  sell(u){const s=this.s,c=this.card(u);if(!c||s.ten.includes(u))return 0;const v=value(c);s.cards=s.cards.filter(x=>x!==c);s.coins+=v;return v}
  /** cartes en double hors du dix : on garde la meilleure de chaque joueur */
  doubles(){const s=this.s,B=new Map(),T=c=>s.ten.includes(c.u);for(const c of s.cards){const b=B.get(c.k);if(!b||(T(c)-T(b)||ovrC(c)-ovrC(b))>0)B.set(c.k,c)}return s.cards.filter(c=>B.get(c.k)!==c&&!T(c))}
  // ---------------------------------------------------------------- jetons achetés
  /** crédite un achat une seule fois : tx = numéro de transaction du store */
  credit(tx,jet,eur=0,now=Date.now()){const s=this.s;if(!tx||!(jet>0)||s.tx.includes(tx))return false;s.tx.push(tx);if(s.tx.length>300)s.tx.shift();s.jet+=jet;if(eur){if(s.sp.m!==month(now))s.sp={m:month(now),e:0};s.sp.e=Math.round((s.sp.e+eur)*100)/100}return true}
  /** achat remboursé par le store : les jetons sont repris, une seule fois */
  revoke(tx,jet){const s=this.s,k='r:'+tx;if(!s.tx.includes(tx)||s.tx.includes(k))return false;s.tx.push(k);s.jet=Math.max(0,s.jet-jet);return true}
  limit(now=Date.now()){const s=this.s;if(s.limN&&s.limN.at<=now){s.lim=s.limN.v;delete s.limN}return s.lim}
  /** baisser le plafond agit tout de suite, le relever attend 24 heures */
  setLimit(v,now=Date.now()){const s=this.s,a=this.limit(now),x=q=>q<0?1e9:q;if(!LIMITS.includes(v))return;delete s.limN;if(x(v)<=x(a))s.lim=v;else s.limN={v,at:now+864e5}}
  canSpend(eur,now=Date.now()){const l=this.limit(now),e=this.s.sp.m===month(now)?this.s.sp.e:0;return l<0||e+eur<=l+1e-6}
  // ---------------------------------------------------------------- jour et semaine
  day(now=Date.now()){const s=this.s,d=today(now),w=weekOf(now),pick=(Q,n,r)=>{Q=Q.slice();const l=[];while(l.length<n)l.push({...Q.splice(Math.floor(r()*Q.length),1)[0],v:0});return l};if(s.q?.d!==d)s.q={d,l:pick(GOALS,3,rng(seedOf(d)*7+3))};if(s.wq?.w!==w)s.wq={w,l:pick(WEEKLY,4,rng(w*53+1))};if(s.tw.w!==w)s.tw={w,c:{}};const n=season(this,now);if(n)this.s.newSeason=n;return s}
  gift(now=Date.now()){const d=today(now);if(this.s.gift===d)return false;this.s.gift=d;this.s.packs.push('bronze');return true}
  /** fait avancer les objectifs et les compteurs */
  bump(t,n,notes){const s=this.s;s.st[t]=(s.st[t]||0)+n;if(n)for(const[Q,x]of[[s.q,'Objectif'],[s.wq,'Objectif de la semaine']])for(const q of Q?.l||[])if(!q.ok&&q.t===t&&q.v<q.n){q.v=Math.min(q.n,q.v+n);if(q.v>=q.n)notes?.push(x+' réussi : '+q.d)}}
  claim(i,wk){const q=(wk?this.s.wq:this.s.q).l[i];if(!q||q.v<q.n||q.ok)return null;q.ok=1;this.give(q);if(this.s.se)this.s.se.xp+=wk?400:150;return q}
  // ---------------------------------------------------------------- défis
  left(ch){return ch.lim-(this.s.tw.c[ch.id]||0)}
  info(c){return{...src(c),o:ovrC(c),v:c.v}}
  can(ch,us){const L=us.map(u=>this.card(u)).filter(Boolean);if(this.left(ch)<1||L.length!==ch.n||new Set(us).size!==ch.n||us.some(u=>this.s.ten.includes(u)))return false;const I=L.map(c=>this.info(c));return(!ch.f||I.every(ch.f))&&(!ch.ok||ch.ok(I))}
  options(ch){return this.s.cards.filter(c=>!this.s.ten.includes(c.u)&&(!ch.f||ch.f(this.info(c)))).sort((a,b)=>ovrC(a)-ovrC(b))}
  trade(ch,us){if(!this.can(ch,us))return false;this.s.cards=this.s.cards.filter(c=>!us.includes(c.u));this.s.packs.push(ch.pack);this.s.tw.c[ch.id]=(this.s.tw.c[ch.id]||0)+1;this.bump('trade',1);return true}
  // ---------------------------------------------------------------- matchs
  /** adversaire de division : un vrai club ou une sélection de la force de la division */
  rival(W,r=Math.random){const T=64+(10-this.s.div)*2.7,L=Object.values(W).map(t=>[t,Math.abs(strength(t)-T)]).sort((a,b)=>a[1]-b[1]).slice(0,5);return L[Math.floor(r()*L.length)][0]}
  /** pièces, expérience et objectifs communs à tous les matchs */
  match(gf,ga,win,diff,ab,now=Date.now()){const s=this.s,res=win>0?'w':win<0?'l':'d',mul={debutant:.8,amateur:1,pro:1.25,mondial:1.5,legende:1.8}[diff]||1,coins=ab?0:Math.round((GAIN[res]+Math.min(gf,6)*GAIN.but)*mul/10)*10,rep={res,coins,xp:0,notes:[]};s.coins+=coins;s[res]++;this.day(now);if(ab)return rep;rep.xp=100+(res==='w'?100:0)+Math.min(gf,5)*20;s.se.xp+=rep.xp;for(const[t,n]of[['play',1],['win',res==='w'?1:0],['goals',gf],['clean',ga===0?1:0],['tight',res==='w'&&gf-ga<=2?1:0],['big',gf-ga>=3?1:0]])this.bump(t,n,rep.notes);return rep}
  /** match de division. gf, ga : mes buts et les siens ; diff : niveau de l'ordinateur ; ab : abandon */
  after(gf,ga,win,diff='amateur',ab=false,now=Date.now()){const s=this.s,rep=this.match(gf,ga,win,diff,ab,now),res=rep.res;s.g++;s.pts+=res==='w'?3:res==='d'?1:0;
    if(!ab&&!s.ch.tick){s.ch.qp+=QP[res];if(s.ch.qp>=QUAL){s.ch.qp=0;s.ch.tick=1;rep.notes.push('Qualifié pour le Week-end Champions !')}}
    if(s.g>=SEASON){if(s.pts>=UP&&s.div>1){s.div--;const pk=s.div<=4?'or':'argent';s.packs.push(pk);rep.up=s.div;rep.notes.push(`Montée en division ${s.div} ! ${PACKS[pk].n} gagné.`)}else if(s.pts>=UP){s.packs.push('or','or');rep.up=1;rep.notes.push('Champion de la division 1 ! Deux paquets Or gagnés.')}else if(s.pts<DOWN&&s.div<10){s.div++;rep.down=s.div;rep.notes.push('Descente en division '+s.div+'.')}else{s.packs.push('bronze');rep.notes.push('Maintien en division '+s.div+'. Paquet Bronze gagné.')}s.best=Math.min(s.best,s.div);s.g=0;s.pts=0}
    return rep}
}
