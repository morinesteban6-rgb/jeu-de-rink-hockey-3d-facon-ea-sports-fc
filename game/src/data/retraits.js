// Clubs et joueurs retirés à leur demande. Rempli par tools/retirer.mjs, qui remplace aussi les noms dans les fichiers de données :
// ici ne restent que le nom inventé et une empreinte du vrai nom, pour corriger les sauvegardes déjà commencées.
export const RET={clubs:{},players:{}};
/** adresse affichée dans Options pour demander un retrait ; vide = rien n'est affiché */
export const CONTACT='';
/** empreinte courte d'un nom (prénom collé au nom) */
export const mark=s=>{let a=0x811c9dc5,b=5381;for(const c of s){const n=c.codePointAt(0);a=Math.imul(a^n,16777619);b=Math.imul(b,33)^n}return(a>>>0).toString(36)+(b>>>0).toString(36)};
/** remplace dans une sauvegarde (carrière, tournoi, équipe de rêve) les clubs et joueurs retirés ; vrai si quelque chose a changé */
export function purge(o,R=RET){let n=0;const go=o=>{if(!o||typeof o!=='object')return;
    if(typeof o.name==='string'&&typeof o.first==='string'&&o.pos){const p=R.players[mark(o.first+o.name)];if(p){[o.name,o.first]=p;n++}}
    else if(Array.isArray(o.squad)&&R.clubs[o.id]&&(o.logo||mark(o.name)===R.clubs[o.id].old)){const{old,...c}=R.clubs[o.id];if(mark(o.name)===old)Object.assign(o,c);o.logo=null;n++}
    else if(typeof o.k==='string'&&o.k.includes(':')){const i=o.k.indexOf(':'),p=R.players[mark(o.k.slice(i+1))];if(p){o.k=o.k.slice(0,i+1)+p[1]+p[0];n++}}
    for(const k in o)go(o[k])};go(o);return n>0}
const SAVES=['club','player','tourney','reve'];
/** à appeler au démarrage et à chaque sauvegarde reçue */
export function cleanSaves(store,R=RET){if(!Object.keys(R.clubs).length&&!Object.keys(R.players).length)return;for(const k of SAVES){const v=store.val(k);if(v&&purge(v,R))store.set(k,v)}
  const lk=store.val('look');if(lk){let n=0;for(const k in lk)if(R.players[k]){delete lk[k];n++}if(n)store.set('look',lk)}
  const c=store.val('custom');if(c){let n=0;for(const id in R.clubs)if(c[id]&&mark(c[id].name||'')===R.clubs[id].old){Object.assign(c[id],{name:R.clubs[id].name,short:R.clubs[id].short,logo:false});n++}if(n)store.set('custom',c)}
  try{for(const k of Object.keys(localStorage))if(k.startsWith('rinkpro27:ph:')){const x=k.slice(13);if(R.players[mark(x.slice(x.indexOf(':')+1))])localStorage.removeItem(k)}}catch{}}
