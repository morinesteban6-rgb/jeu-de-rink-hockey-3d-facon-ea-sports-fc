// Apparence choisie par l'utilisateur pour chaque joueur : visage et couleur de cheveux. Reste dans sa sauvegarde ; clé = empreinte du nom, jamais le nom.
import {mark,RET} from './retraits.js'; import {HD} from './world.js';
export const FACES=['v0','v1','v2','v3','v4','v5','v6','v7'],HAIRS=[[null,'Naturels'],[0,'Noirs'],[1,'Bruns'],[2,'Châtains'],[3,'Blonds']];
const HC=[[.012,.008,.007],[.042,.019,.01],[.117,.055,.021],[.305,.162,.054]];
let L={};
const key=p=>mark((p.first||'')+(p.name||''));
/** charge les choix enregistrés, en écartant toute valeur inconnue et les joueurs retirés à leur demande */
export function loadLooks(v,R=RET){L={};for(const k in v||{}){const x=v[k];if(!R.players[k]&&x&&FACES.includes(x.f))L[k]={f:x.f,h:[0,1,2,3].includes(x.h)?x.h:null}}return L}
/** p.essai : aperçu dans l'écran de choix */
export const lookOf=p=>p&&(p.essai||L[key(p)]);
export const headOf=p=>lookOf(p)?.f||p.head||HD[p.id%8];
export const hairOf=p=>{if(!p)return null;const l=lookOf(p),i=l?l.h:p.hair;return i!=null?HC[i]:null};
/** l=null : retour à l'apparence d'origine */
export function setLook(store,p,l){const k=key(p);if(l)L[k]={f:l.f,h:l.h??null};else delete L[k];store.set('look',L)}
/** le joueur est renommé dans l'éditeur : son apparence le suit */
export function moveLook(store,p,name){const l=L[key(p)];if(!l)return;const n={...p,name};delete L[key(p)];L[key(n)]=l;store.set('look',L)}
