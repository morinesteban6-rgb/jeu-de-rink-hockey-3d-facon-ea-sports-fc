import {buildWorld} from '../game/src/data/world.js';
// joueurs (dans l'ordre : N1 Élite, N2, Europe, nations), équipes et numéros portés
const t=Object.values(buildWorld()),J={fr1:[],fr2:[],eu:[],nat:[]},vu=new Set(),N=new Set(),o=['fr1','fr2','eu','nat'];
for(const q of [...t].sort((a,b)=>o.indexOf(a.id.split('_')[0])-o.indexOf(b.id.split('_')[0])))for(const p of q.squad){N.add(p.num);const n=((p.first||'')+' '+p.name).trim();if(!vu.has(n)){vu.add(n);J[q.id.split('_')[0]].push(n)}}
console.log(JSON.stringify({joueurs:J,equipes:t.map(q=>[q.id,q.name]),nums:[...N].sort((a,b)=>a-b)}));
