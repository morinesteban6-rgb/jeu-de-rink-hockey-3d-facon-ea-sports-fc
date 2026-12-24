// Ouverture d'un paquet, côté écran : geste de déchirure, annonces, cartes retournées une à une.
import {h,crestEl} from './dom.js'; import {LEAGUES,lgOf,POSF,kitsOf} from '../data/world.js'; import {portrait} from './screens.js'; import {flagEl,country} from './teams.js'; import {Opening} from '../render/opening.js';
import {PACKS,src,ovrC,bonus,value} from '../modes/dream.js'; import {cardEl,backEl,packArt,photo,skin,full} from './ucard.js'; import {load,save,coin} from './dreamstate.js';
const COL={bronze:'#ff9d57',argent:'#cfe0f5',or:'#ffc22e',feu:'#ff5a1f',sem:'#e8b638',evt:'#25d8c4',champ:'#ff2f52',etoile:'#a9c1ff'};
const calm=()=>matchMedia('(prefers-reduced-motion:reduce)').matches,big=c=>ovrC(c)>=85||!!c.v&&ovrC(c)>=80,good=c=>ovrC(c)>=80||!!c.v;
const rank=c=>ovrC(c)+(c.v?6:0),buzz=(app,p,d)=>{if(!app.opt.rumble)return;window.native?window.native.haptic(p):navigator.vibrate?.(d)};
/** interface tournée d'un quart de tour quand le téléphone est tenu droit */
const pos=e=>matchMedia('(orientation:portrait) and (pointer:coarse)').matches?[e.clientY,innerWidth-e.clientX,innerHeight,innerWidth]:[e.clientX,e.clientY,innerWidth,innerHeight];
/** L : [{c,dup,nw}] ; o : {title, pk (type de paquet), done, pick(i) pour choisir une carte sur trois} */
export async function opening(app,L,o){const A=app.audio,M=app.menu,best=L.map(x=>x.c).reduce((a,b)=>rank(b)>rank(a)?b:a),slow=!calm()&&M.a,walk=slow&&!o.pick&&big(best),team=src(best).t;let tm=[],op=null,shut=false;
  const st=h('div.op'),m=app.modal(st);m.classList.add('po');m.setAttribute('aria-label',o.title);app.ui.classList.add('ouvre');
  const later=(f,t)=>tm.push(setTimeout(()=>m.isConnected&&f(),t)),stop=()=>{tm.forEach(clearTimeout);tm=[]};
  const end=()=>{if(shut)return;shut=true;stop();m.close();app.ui.classList.remove('ouvre');op?.dispose();op=null;o.done?.()};
  const foc=e=>app.touchUI||e.querySelector('[data-first]')?.focus({preventScroll:true});
  const put=(...k)=>{st.replaceChildren(...k.flat().filter(Boolean));foc(st)},skip=f=>h('button.b.g.pas',{type:'button','data-back':1,click:f},'Passer'),flash=()=>{const f=h('i.ecl');m.append(f);setTimeout(()=>f.remove(),700)};
  if(slow){let art=null;if(o.pk)try{art=await packArt(app,o.pk)}catch(e){console.error('paquet',e)}if(!m.isConnected){app.ui.classList.remove('ouvre');return}
    op=new Opening(M,{box:m,art,color:COL[skin(best)],colors:[...team.colors,'#ffffff',COL[skin(best)]],end:()=>{stop();app.ui.classList.remove('ouvre')}});
    /* portraits et joueur préparés pendant que le sachet est à l'écran */if(L.length<=6)L.forEach((x,i)=>later(()=>{if(!photo(x.c.k))portrait(app,src(x.c).p,team===src(x.c).t?team:src(x.c).t)},700+i*140));if(walk)later(()=>M.show([{team,kit:kitsOf(team)[0],p:src(best).p,r:.06}]),350)}
  // ------------------------------------------------ 1. le sachet
  function pack(){const go=()=>{if(op.ph!=='pack')return;stop();A?.pack('rip');A?.pack('rise',.95);buzz(app,.4,30);put();op.rip(()=>{A?.pack('boom');buzz(app,1,120);flash();walk?enter():table()})};
    const z=h('div.geste',{},h('div.fil',{'aria-hidden':'true'},h('i'))),b=h('button.b.p',{type:'button','data-first':1,click:go},'Ouvrir');let s=null,last=0;
    z.addEventListener('pointerdown',e=>{s=pos(e);z.setPointerCapture?.(e.pointerId);z.classList.add('tire')});
    z.addEventListener('pointermove',e=>{const q=pos(e);op.tilt(q[0]/q[2]*2-1,-(q[1]/q[3]*2-1));if(!s)return;const d=q[0]-s[0],k=Math.min(1,Math.abs(d)/(q[2]*.26));op.tear(k,Math.sign(d));if(Math.abs(k-last)>.045){last=k;A?.pack('foil',k);buzz(app,.1,6)}if(k>=1){s=null;go()}});
    const up=()=>{if(!s)return;s=null;last=0;z.classList.remove('tire');if(op.ph==='pack')op.k>.5?go():op.tear(0)};z.addEventListener('pointerup',up);z.addEventListener('pointercancel',up);
    put(z,h('h2.op-t',{},PACKS[o.pk].n),h('div.op-b',{},h('p',{},'Glissez le doigt en travers du sachet'),b),skip(()=>{stop();op.table();op.pk.visible=false;table(true)}))}
  // ------------------------------------------------ 2. l'entrée du meilleur joueur
  function enter(){const{p,t}=src(best),gk=p.pos==='G',lg=lgOf(t),c=country(t);op.walk(gk,gk?'gk_cele':['cele_arms','cele_fist','cele_raise','cele_point'][p.num%4]);A?.pack('rise',3.1);
    const L3=[()=>[c!=='EUR'&&flagEl(c,96),h('b',{},(LEAGUES[lg]||LEAGUES[t.league]).name)],()=>[h('b.xl',{},POSF.find(x=>x[0]===(p.pos==='L'?'A':p.pos))[1])],()=>[crestEl(t,150)]];
    const zone=h('div.ann'),hit=h('button.tout',{type:'button','data-first':1,'aria-label':'Montrer le joueur',click:()=>show()});put(zone,hit);
    L3.forEach((f,i)=>later(()=>{A?.pack('step',i);buzz(app,.5,35);zone.replaceChildren(h('div.an',{},f().filter(Boolean)))},450+i*900));later(show,3250);
    let ok=false;function show(){if(ok)return;ok=true;stop();op.reveal();A?.pack('star');buzz(app,1,180);flash();const rest=L.length>1,fin=()=>{stop();if(rest){op.table();table()}else end()};
      put(h('div.omb.dr'),h('div.vue',{},h('div.tomb',{},cardEl(app,best,{big:true}))),h('div.op-n',{},h('span',{},p.first),h('b',{},p.name),h('span',{},t.name)),h('div.op-b.d',{},h('button.b.p',{type:'button','data-first':1,'data-back':1,click:fin},rest?`Voir les ${L.length-1} autres cartes`:'Continuer')))}}
  // ------------------------------------------------ 3. les cartes sur la table
  function table(now){const O=o.pick?L.map((x,i)=>[x,i]):L.map((x,i)=>[x,i]).sort((a,b)=>rank(a[0].c)-rank(b[0].c)),n=O.length,mid=n<=6,left=new Set(),nav=h('div.op-b.t');
    const tag=x=>x.dup?h('span.et.dup',{},'Doublon'):x.nw&&o.pk?h('span.et',{},'Nouveau'):h('span.et.vide');
    const E=O.map(([x,ix],i)=>{const f=h('div.face',{},cardEl(app,x.c,{mid})),e=h('div.cf'+(good(x.c)?'.bon':''),{style:{'--i':i,'--g':COL[skin(x.c)],'--dx':(n-1)/2-i}},h('div.cfi',{},f,h('div.face.ar',{},backEl())),tag(x));const b=h('button.tc2',{type:'button','aria-label':'Retourner la carte',click:()=>left.has(e)?turn(e,x):o.pick&&o.pick(ix,end)});e.append(b);left.add(e);e.x=x;return e});
    function turn(e,x){if(!left.delete(e))return;e.classList.add('vu');const g=big(x.c)?3:x.c.v?2:good(x.c)?1:0;A?.pack('flip',g);if(g>1)buzz(app,.7,60);const q=e.querySelector('.tc2');q.setAttribute('aria-label',(o.pick?'Garder ':'')+full(x.c)+', '+ovrC(x.c));if(!o.pick)q.remove();if(!left.size)finish()}
    function finish(){stop();const d=!o.pick&&load(app),D=d?d.doubles().filter(c=>L.some(x=>x.dup&&x.c.u===c.u)):[],sum=D.reduce((a,c)=>a+value(c),0);nav.replaceChildren(...[o.pick?h('p',{},'Touchez la carte à garder. Les autres repartent.'):h('button.b.p',{type:'button','data-first':1,'data-back':1,click:end},'Continuer'),D.length&&h('button.b',{type:'button',click:e=>{for(const c of D)d.sell(c.u);save(app,d);e.currentTarget.remove();E.forEach(e=>D.some(c=>c.u===e.x.c.u)&&e.classList.add('parti'));app.toast(D.length>1?'Doublons vendus.':'Doublon vendu.')}},D.length>1?`Vendre les ${D.length} doublons`:'Vendre le doublon',coin(sum)),o.pick&&h('button.b',{type:'button','data-back':1,click:end},'Décider plus tard')].filter(Boolean));foc(nav)}
    const all=()=>{stop();E.forEach((e,i)=>setTimeout(()=>e.isConnected&&turn(e,e.x),i*55))};
    nav.append(h('button.b',{type:'button','data-first':1,'data-back':1,click:all},n>1?'Tout retourner':'Retourner'));put(h('div.omb'),h('h2.op-t',{},o.title),h('div.tab.n'+(n>6?'10':''),{style:{'--n':n>6?5:n}},E),nav);
    if(walk&&!now){const e=E.find(e=>e.x.c===best);turn(e,e.x)}
    if(!slow||now){m.classList.toggle('net',!slow);E.forEach(e=>turn(e,e.x));return}
    E.forEach((e,i)=>later(()=>A?.pack('deal'),i*90));let t=600+n*90;for(const e of E){if(!left.has(e))continue;if(good(e.x.c)){later(()=>{e.classList.add('att');A?.pack('rise',.55)},t);t+=620}later(()=>turn(e,e.x),t);t+=o.pick?420:300}}
  if(op?.pk)pack();else if(walk)enter();else{op?.table();table()}
  return end}
