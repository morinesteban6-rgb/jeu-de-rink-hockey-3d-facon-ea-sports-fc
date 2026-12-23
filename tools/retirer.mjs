// Retire un club ou un joueur du jeu, à sa demande : vrais noms et logo sont remplacés par des inventés, sans casser les parties en cours.
//   node tools/retirer.mjs club "SPRS Ploufragan" ["Nom inventé"]      le club, son logo et tous ses joueurs
//   node tools/retirer.mjs joueur "Prénom Nom"                         un joueur, dans tous les clubs où il apparaît
// Sans --ok : montre ce qui changerait, n'écrit rien.
import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';
const R=path.resolve(import.meta.dirname,'..'),D=path.join(R,'game/src/data/'),arg=process.argv.slice(2).filter(a=>a!=='--ok'),ok=process.argv.includes('--ok'),[mode,who,alias]=arg;
const imp=f=>import(pathToFileURL(path.join(D,f)).href);const{buildWorld,allOf,NAMES}=await imp('world.js'),{RET,mark}=await imp('retraits.js');
const plain=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[’']/g,"'").toLowerCase().trim(),stop=m=>{console.error(m);process.exit(1)};
if(!['club','joueur'].includes(mode)||!who)stop('Usage : node tools/retirer.mjs club|joueur "nom" ["nom inventé"] [--ok]');
const W=Object.values(buildWorld(undefined,true)),real=W.filter(t=>t.league!=='nat'),taken=new Set(W.flatMap(t=>allOf(t).map(p=>p.name+'|'+p.first))),shorts=new Set(W.map(t=>t.short)),names=new Set(W.map(t=>t.name));
let club=null,pl=[];
if(mode==='club'){const L=real.filter(t=>plain(t.name)===plain(who)),M=L.length?L:real.filter(t=>plain(t.name).includes(plain(who)));if(M.length!==1)stop(M.length?'Plusieurs clubs : '+M.map(t=>t.name).join(', '):'Club introuvable.');club=M[0];if(RET.clubs[club.id])stop('Ce club est déjà retiré.');pl=allOf(club).map(p=>[p,club])}
else{for(const t of real)for(const p of allOf(t))if([p.first+' '+p.name,p.name+' '+p.first].some(n=>plain(n)===plain(who)))pl.push([p,t]);if(!pl.length)stop('Joueur introuvable. Écrire « Prénom Nom » comme dans le jeu.')}
// ---- noms inventés, stables et jamais déjà pris
const nb=s=>parseInt(mark(s).slice(0,6),36),ren=new Map();
for(const[p]of pl){const o=p.name+'|'+p.first;if(ren.has(o)||RET.players[mark(p.first+p.name)])continue;const N=NAMES[p.nat]||NAMES.FRA;let i=nb(o),n;do{n=N[0][i%N[0].length]+'|'+N[1][(i>>5)%N[1].length];i+=37}while(taken.has(n));taken.add(n);ren.set(o,n)}
let c2=null;if(club){const A=['Cormorans','Lynx','Faucons','Renards','Bisons','Requins','Panthères','Castors','Milans','Sangliers','Goélands','Vipères','Albatros','Hérons','Loups','Chamois'],B=['RH','Roller','Hockey Club','Patins'];let i=nb(club.name),n=alias;while(!n||names.has(n)){n=A[i%A.length]+' '+B[(i>>4)%B.length];i+=7}
  const l=plain(n).replace(/[^a-z]/g,'').toUpperCase();let s=l.slice(0,3);for(let k=3;shorts.has(s)||s.length<3;k++)s=l.slice(0,2)+String.fromCharCode(65+k%26);c2={name:n,short:s,city:'',old:mark(club.name)}}
console.log(club?`Club : ${club.name} (${club.short}) devient ${c2.name} (${c2.short}), logo supprimé.`:'Joueur trouvé dans : '+pl.map(x=>x[1].name).join(', '));for(const[a,b]of ren)console.log('  '+a.split('|').reverse().join(' ')+' devient '+b.split('|').reverse().join(' '));
if(!ok){console.log('\nRien n’est modifié. Ajouter --ok pour appliquer.');process.exit(0)}
// ---- fichiers de données
const esc=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
for(const f of['france.js','europe.js','abroad.js']){let t=fs.readFileSync(D+f,'utf8');
  for(const[a,b]of ren)t=t.replace(new RegExp('([GDMLA] \\d+ )'+esc(a)+'(?=[;\'" /])','g'),(m,x)=>x+b);
  if(club)t=t.split('\n').map(l=>{const m=l.match(/^( (?:T\(|E\('\w+',))(['"])(.*?)\2,(['"])(.*?)\4,(['"])(.*?)\6/);return m&&m[3]===club.name?m[1]+[c2.name,c2.short,''].map(x=>JSON.stringify(x)).join()+l.slice(m[0].length):l}).join('\n').replace(new RegExp(`([{,])${club.short}:'`),`$1${c2.short}:'`);
  fs.writeFileSync(D+f,t)}
let st=fs.readFileSync(D+'stats.js','utf8');for(const[a,b]of ren)st=st.replace(`'${a}':`,`'${b}':`);fs.writeFileSync(D+'stats.js',st);
if(club){RET.clubs[club.id]=c2;fs.rmSync(path.join(R,'game/assets/logos',club.short+'.webp'),{force:true})}
for(const[a,b]of ren){const[n,f]=a.split('|');RET.players[mark(f+n)]=b.split('|')}
const rf=fs.readFileSync(D+'retraits.js','utf8').replace(/export const RET=.*;/,()=>'export const RET='+JSON.stringify(RET)+';');fs.writeFileSync(D+'retraits.js',rf);
// ---- ce qu'il reste à la main
const left=[];const scan=d=>{for(const e of fs.readdirSync(d,{withFileTypes:true})){const p=path.join(d,e.name);if(e.isDirectory()){if(!/^(node_modules|lib|www|build)$/.test(e.name))scan(p)}else if(/\.(m?js|md|json|html)$/.test(e.name)){const t=fs.readFileSync(p,'utf8');if(club&&t.includes(club.name)||[...ren.keys()].some(k=>t.includes(k)||t.includes(k.split('|').reverse().join(' '))))left.push(path.relative(R,p))}}};for(const d of['game/src','docs','store','tests','mobile'])scan(path.join(R,d));
console.log('\nFait. Reste à lancer les tests, puis à mettre le jeu à jour'+(club?` (retirer aussi assets/logos/${club.short}.webp en ligne)`:'')+'. L’historique Git garde les anciens noms.'+(left.length?'\nLe vrai nom apparaît encore, à relire : '+left.join(', '):''));
