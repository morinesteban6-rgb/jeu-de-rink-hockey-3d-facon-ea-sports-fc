// Construit www/ (jeu autonome, hors ligne) pour Capacitor : node tools/build_mobile.mjs
import {build} from 'esbuild'; import fs from 'node:fs'; import path from 'node:path';
const R=path.resolve(import.meta.dirname,'..'),W=path.join(R,'www');fs.rmSync(W,{recursive:true,force:true});fs.mkdirSync(W);
for(const d of['assets','css','fonts'])fs.cpSync(path.join(R,'game',d),path.join(W,d),{recursive:true});
await build({entryPoints:[path.join(R,'mobile/main.js')],outfile:path.join(W,'app.js'),bundle:true,minify:true,format:'esm',target:['safari16.4','chrome111'],legalComments:'linked',alias:{three:path.join(R,'game/lib/three/three.module.js'),'three/addons':path.join(R,'game/lib/three/addons')},logLevel:'warning'});
let h=fs.readFileSync(path.join(R,'game/index.html'),'utf8');h=h.replace(/<script type="importmap">.*?<\/script>\n/s,'').replace('src="src/main.js"','src="app.js"').replace(/<meta name="claude:search"[^>]*>\n/,'').replace('viewport-fit=cover','viewport-fit=cover,user-scalable=no');fs.writeFileSync(path.join(W,'index.html'),h);
const size=d=>fs.readdirSync(d,{withFileTypes:true}).reduce((s,e)=>s+(e.isDirectory()?size(path.join(d,e.name)):fs.statSync(path.join(d,e.name)).size),0);console.log('www/',(size(W)/1e6).toFixed(1),'Mo');
