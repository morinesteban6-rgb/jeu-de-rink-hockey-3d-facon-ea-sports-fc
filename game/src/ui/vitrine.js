// Vitrine de la boutique : le rayon en 3D remplit l'écran, une seule bande en bas décrit l'objet choisi.
import {h} from './dom.js'; import {Rayon} from '../render/rayon.js';
const px=e=>matchMedia('(orientation:portrait) and (pointer:coarse)').matches?[e.clientY,innerHeight]:[e.clientX,innerWidth];
/** items : [{id, label, tag, color, art|pile, info(), acts()}] ; p[key] garde le choix */
export function vitrine(app,p,key,items,foot){const M=app.menu;let i=items.findIndex(x=>x.id===p[key]);if(i<0)i=items.length>2?Math.floor(items.length/2):0;p[key]=items[i].id;const it=items[i],pick=j=>{j=Math.max(0,Math.min(items.length-1,j));if(j===i){if(M.op)M.op.drag=0;return}p[key]=items[j].id;app.audio?.ui?.('move');app.refresh()};
  const spots=items.map((x,j)=>h('button.spot',{type:'button','data-k':'v'+x.id,'aria-pressed':String(i===j),'aria-label':x.label,click:()=>{if(!mv)pick(j)}},x.tag&&h('i.nb',{},x.tag)));let s=null,mv=false;
  const box=h('div.ray',{},spots),id=key+':'+items.map(x=>x.id).join();
  box.addEventListener('pointerdown',e=>{s=px(e);mv=false});box.addEventListener('pointermove',e=>{if(!s)return;const d=(px(e)[0]-s[0])/s[1];if(Math.abs(d)>.015){mv=true;if(M.op?.key===id)M.op.drag=Math.max(-.3,Math.min(.3,d*1.6))}});
  const end=e=>{if(!s)return;const d=(px(e)[0]-s[0])/s[1];s=null;if(mv){setTimeout(()=>mv=false,0);pick(i-Math.sign(d)*(Math.abs(d)<.05?0:Math.max(1,Math.round(Math.abs(d)/.22))))}};box.addEventListener('pointerup',end);box.addEventListener('pointercancel',()=>{s=null;mv=false;if(M.op)M.op.drag=0});box.addEventListener('pointerleave',end);
  if(M.op?.key===id&&!M.op.dead)Object.assign(M.op,{box,spots,sel:i,items,drag:0});else new Rayon(M,{box,key:id,items,sel:i,spots});
  return h('div.vit',{},box,h('div.bas',{},h('div.quoi',{},h('b',{},it.label),it.info),h('div.row',{},it.acts)),foot)}
