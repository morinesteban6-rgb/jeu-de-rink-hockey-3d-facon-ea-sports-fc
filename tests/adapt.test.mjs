// Qualité automatique : netteté préservée
import test from 'node:test'; import assert from 'node:assert/strict'; import {Adapt,STEPS} from '../game/src/core/adapt.js';
const sim=(ms,sec=120)=>{let n=0,mx=0;const a=new Adapt(k=>{n=k;mx=Math.max(mx,k)});for(let t=0;t<sec;){const d=ms(n,t)/1000;t+=d;a.frame(d,.0205)}return{n,mx}};
test('téléphone rapide : rien ne change',()=>assert.deepEqual(sim(()=>16.7),{n:0,mx:0}));
test('téléphone bridé à 30 images/s : on ne dégrade pas pour rien',()=>assert.equal(sim(()=>33.3).n,0));
test('téléphone un peu lent : on s’arrête dès que c’est fluide',()=>{const r=sim(n=>26*(1-.13*n));assert.ok(r.n>=2&&r.n<=3,'étapes '+r.n)});
test('téléphone qui chauffe en cours de match : allégé puis stable',()=>{const r=sim((n,t)=>t<40?16.7:30*(1-.08*n));assert.ok(r.n>=3&&r.n<=STEPS.length)});
test('un accroc isolé ne déclenche rien',()=>assert.equal(sim((n,t)=>t>10&&t<10.2?60:16.7).mx,0));
