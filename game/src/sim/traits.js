// Atouts : un joueur assez fort dans un domaine y gagne un effet réel en match, signalé à l'écran quand il se déclenche.
export const TRAITS={tir:{n:'Canon',d:'Tirs plus puissants et plus précis',min:85},dri:{n:'Magicien',d:'Ses feintes éliminent plus souvent',min:90},def:{n:'Voleur',d:'Récupère plus de balles à la crosse',min:89},vit:{n:'Fusée',d:'Plus rapide en sprint',min:90},pas:{n:'Vision',d:'Passes nettement plus précises',min:90}};
export const GKTRAIT={n:'Mur',d:'Arrête plus de tirs',min:84};
/** atout d'un joueur (le domaine où il dépasse le plus le seuil), ou null */
export function traitOf(p){if(!p||!p.attr)return null;if(p.pos==='G')return p.attr.ref>=Math.max(GKTRAIT.min,(p.ovr||0)+3)?{k:'ref',...GKTRAIT}:null;let b=null,s=-1;for(const k in TRAITS){const v=p.attr[k]-Math.max(TRAITS[k].min,(p.ovr||0)+(k==='tir'?2:4));if(v>s){s=v;b=k}}return b?{k:b,...TRAITS[b]}:null}
