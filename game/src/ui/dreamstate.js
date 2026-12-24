// Sauvegarde vivante d'Ultimate Pro, partagée par ses écrans et la boutique.
import {h} from './dom.js'; import {Dream} from '../modes/dream.js';
export const nf=n=>n.toLocaleString('fr-FR'),coin=n=>h('span.coin',{},nf(n)),jet=n=>h('span.coin.jt',{},nf(n));
// une seule instance vivante par sauvegarde : un achat livré pendant qu'un écran est ouvert ne peut pas être écrasé par une copie ancienne
let live=null;
export const load=app=>{const w=app.store.get('reve');if(!w)return live=null;if(!live||live.at!==w.at)live={at:w.at,d:new Dream(w.v)};return live.d};
export const save=(app,d)=>{app.store.set('reve',d.s);live={at:app.store.get('reve').at,d}};
/** rafraîchit l'écran sans fermer une fenêtre ouverte (paquet, carte) ni toucher à un match */
export const soft=app=>{if(!app.session&&app.stack.at(-1)?.n==='reve'&&!app.ui.querySelector('.modal'))app.refresh()};
