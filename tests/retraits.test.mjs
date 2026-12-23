import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import os from 'node:os';import path from 'node:path';import {execFileSync} from 'node:child_process';import {pathToFileURL} from 'node:url';
const R=path.resolve(import.meta.dirname,'..');
test('retrait d’un club puis d’un joueur : données, logo et sauvegardes, sans rien changer d’autre',async()=>{const T=fs.mkdtempSync(path.join(os.tmpdir(),'ret-'));try{
  for(const d of['game/src','game/assets/logos','tools'])fs.cpSync(path.join(R,d),path.join(T,d),{recursive:true});for(const d of['docs','store','tests','mobile'])fs.mkdirSync(path.join(T,d));fs.writeFileSync(path.join(T,'package.json'),'{"type":"module"}');
  const {buildWorld,allOf}=await import('../game/src/data/world.js'),{Dream}=await import('../game/src/modes/dream.js'),{Career}=await import('../game/src/modes/career.js');const A=buildWorld(undefined,true);
  const run=(...a)=>execFileSync('node',[path.join(T,'tools/retirer.mjs'),...a],{encoding:'utf8'});
  const X=['fr1_0','eu_4','it1_0'].map(i=>A[i]),J=A.es1_3.squad[2],f0=fs.readFileSync(path.join(T,'game/src/data/france.js'),'utf8');run('club',X[0].name);assert.equal(fs.readFileSync(path.join(T,'game/src/data/france.js'),'utf8'),f0,'sans --ok rien ne change');
  for(const t of X)run('club',t.name,'--ok');run('joueur',J.first+' '+J.name,'--ok');
  const u=f=>pathToFileURL(path.join(T,'game/src',f)).href,B=(await import(u('data/world.js'))).buildWorld(undefined,true),{purge,RET}=await import(u('data/retraits.js')),D2=await import(u('modes/dream.js'));
  const gone=new Set([...X.flatMap(allOf),J].map(p=>p.first+p.name));
  for(const id in A){const a=A[id],b=B[id],r=X.includes(a);assert.equal(b.nl,a.nl);assert.deepEqual(b.colors,a.colors);if(r){assert.notEqual(b.name,a.name);assert.equal(b.logo,null);assert.ok(!fs.existsSync(path.join(T,'game/assets/logos',a.short+'.webp')))}else{assert.equal(b.name,a.name);assert.equal(b.logo,a.logo)}
    allOf(a).forEach((p,i)=>{const q=allOf(b)[i];assert.deepEqual([q.id,q.num,q.ovr,q.attr],[p.id,p.num,p.ovr,p.attr],a.name);if(gone.has(p.first+p.name))assert.ok(!gone.has(q.first+q.name));else assert.equal(q.first+q.name,p.first+p.name)})}
  const c=JSON.parse(JSON.stringify(Career.create({kind:'club',club:'fr1_0'}).s));assert.ok(purge(c,RET));assert.equal(c.teams.fr1_0.name,B.fr1_0.name);assert.equal(c.teams.fr1_0.logo,null);for(const k in c.teams)for(const p of allOf(c.teams[k]))assert.ok(!gone.has(p.first+p.name));assert.equal(purge(c,RET),false);
  const s=Dream.create({}).s,L=[...allOf(X[0]).filter(p=>X[0].squad.includes(p)).map(p=>'fr1_0:'+p.first+p.name),'es1_3:'+J.first+J.name];s.cards.push(...L.map((k,i)=>({u:900+i,k})));const n=s.cards.length;purge(s,RET);assert.equal(new D2.Dream(s).s.cards.length,n,'aucune carte perdue');
 }finally{fs.rmSync(T,{recursive:true,force:true})}});
