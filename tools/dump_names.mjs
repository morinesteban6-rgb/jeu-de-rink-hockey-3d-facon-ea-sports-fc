import {buildWorld,LEAGUES,NATIONS} from '../game/src/data/world.js';import * as W from '../game/src/data/world.js';
const n=new Set();const t=buildWorld();for(const k in t)for(const p of t[k].squad)n.add(p.name);for(const L of Object.values(W.NAMES||{}))for(const x of L[0])n.add(x);
console.log(JSON.stringify({names:[...n].sort(),teams:Object.values(t).map(t=>[t.id,t.nation?({'États-Unis':'les États-Unis'}[t.name]||(/^(Portugal|Chili|Mozambique|Brésil)$/.test(t.name)?'le ':/^(Andorre)$/.test(t.name)?'':/^[AEIOUÉ]/.test(t.name)?'l’':'la ')+t.name):t.name])}));
