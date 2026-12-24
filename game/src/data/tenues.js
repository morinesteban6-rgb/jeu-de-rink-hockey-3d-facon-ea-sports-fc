// Tenues à domicile de la N1 Élite, saison 2026-2027, redessinées d'après des photos publiques des clubs fournies par un joueur.
// Seul le dessin est repris (couleurs, bandes, cols, manches). Pas de partenaires ni d'équipementiers : le sponsor affiché est inventé.
// Non visibles sur les photos, donc estimés : le dos de la plupart des maillots, les chaussettes de Nantes et de Coutras.
// a, b : couleurs du maillot ; col, poi : col et bas de manche ; sho, our : short et son liseré ; soc : chaussettes ; num : numéro ; nf : place du numéro devant
export const TENUES={
 LVR:{a:'#f0401f',b:'#141519',col:'#f6f3ef',poi:'#f6f3ef',sho:'#141519',our:'#f0401f',soc:'#d8262a',num:'#f6f3ef'},
 DQV:{a:'#12284f',b:'#f3d9cf',col:'#f3d9cf',poi:'#f3d9cf',sho:'#12284f',soc:'#101c36',num:'#d9b777',creux:true,enc:'#f7f4f0'},
 SAM:{a:'#26357c',b:'#e3262b',col:'#26357c',poi:'#e3262b',sho:'#2b3f92',our:'#e3262b',soc:'#c81f2c',num:'#ffffff'},
 SCR:{a:'#d3121f',b:'#ffffff',col:'#d3121f',poi:'#d3121f',sho:'#d3121f',soc:'#c4101c',num:'#ffffff'},
 CPR:{a:'#17181c',b:'#e64a8d',col:'#f4f2f3',poi:'#17181c',sho:'#17181c',soc:'#141519',num:'#ffffff'},
 NLG:{a:'#141416',b:'#f0813a',col:'#f0813a',poi:'#f0813a',sho:'#141416',soc:'#111113',num:'#f0813a'},
 COU:{a:'#0f33b8',b:'#ffffff',col:'#0f33b8',poi:'#ffffff',sho:'#0f33b8',our:'#ffffff',soc:'#0f33b8',num:'#ffffff'},
 NAR:{a:'#f5f6f9',b:'#25409c',col:'#25409c',poi:'#25409c',sho:'#1a2450',soc:'#1a2450',num:'#1a2450',nd:'#ffffff',nf:[256,200]},
 CRE:{a:'#141418',b:'#cf2130',col:'#4d3fa0',poi:'#4d3fa0',sho:'#141418',soc:'#8c1a2b',num:'#ffffff',gk:'#e8333c'},
 PLO:{a:'#ffd900',b:'#131417',col:'#ffd900',poi:'#ffd900',sho:'#131417',soc:'#131417',num:'#131417',nf:[256,196]},
 POI:{a:'#f7931e',b:'#1b1b1e',col:'#f7931e',poi:'#1b1b1e',sho:'#f7931e',our:'#1b1b1e',soc:'#f4532a',num:'#1b1b1e',nf:[256,150]},
 VIL:{a:'#f4e61c',b:'#1c1e21',col:'#1c1e21',poi:'#f4e61c',sho:'#17181b',soc:'#17181b',num:'#17181b',nf:[256,205],man:'#1c1e21'}};
/** même dessin sur l'atlas 3D et sur les petits maillots des menus. X(u) : -.33 à .33 d'un flanc à l'autre, Y(v) : 0 épaule, 1 ourlet */
const D={
 LVR(R,P,k){for(const u of[-.27,-.16,-.05,.05,.16,.27])R(u-.007,0,.014,1,k.b)},
 DQV(R,P,k,G){for(let i=0;i<7;i++)R(-.5,.12+i*.13,1,.055,'rgba(255,255,255,.035)');R(-.5,.965,1,.012,'#d9b777')},
 SAM(R,P,k,G){for(const s of[-1,1])P([[s*.075,.03],[s*.20,.03],[s*.20,1],[s*.075,1]],G(.42,1,k.b,'rgba(227,38,43,0)'))},
 SCR(R,P){P([[-.5,0],[-.36,0],[-.30,1],[-.5,1]],'rgba(0,0,0,.10)');P([[.5,0],[.36,0],[.30,1],[.5,1]],'rgba(0,0,0,.10)')},
 CPR(R,P,k){for(const s of[-1,1])for(let i=0;i<3;i++)P([[s*(.12+i*.075),1],[s*(.145+i*.075),1],[s*(.20+i*.075),.88],[s*(.175+i*.075),.88]],i%2?'#f4f2f3':k.b);R(-.012,.90,.024,.1,k.b)},
 NLG(R,P,k){for(const s of[-1,1]){P([[s*.10,.02],[s*.34,.10],[s*.34,.125],[s*.10,.045]],k.b);P([[s*.5,.45],[s*.335,.45],[s*.318,.7],[s*.335,1],[s*.5,1]],k.b)}},
 COU(R,P,k){for(const s of[-1,1])P([[s*.13,0],[s*.40,0],[s*.40,.36],[s*.30,.36],[s*.235,.20]],k.b)},
 NAR(R,P,k,G,back){for(const[u,w]of[[-.05,.10],[-.215,.085],[.13,.085]]){R(u,0,w,.36,k.b);R(u,.60,w,.4,k.b)}for(const s of[-1,1]){P([[s*.27,.04],[s*.285,.04],[s*.33,.40],[s*.315,.40]],k.b);P([[s*.36,.60],[s*.5,.60],[s*.5,1],[s*.30,1]],k.b)}if(back)R(-.24,.27,.48,.42,k.a)},
 CRE(R,P,k){R(-.085,0,.17,1,k.b);R(-.093,0,.008,1,'#4d3fa0');R(.085,0,.008,1,'#4d3fa0')},
 PLO(R,P,k){for(let i=0;i<9;i++)P([[-.4+i*.1,.1+(i%3)*.2],[-.34+i*.1,.2+(i%3)*.2],[-.4+i*.1,.32+(i%3)*.2]],'rgba(190,140,0,.10)');for(const s of[-1,1])P([[s*.5,.74],[s*.40,.74],[s*.345,.90],[s*.27,1],[s*.5,1]],k.b)},
 POI(R,P,k,G,back){for(let i=0;i<26;i++)R(-.42+(i*37%84)/100,.03+(i*13%25)/100,.05,.012,'rgba(190,84,0,.35)');const c=(y,h)=>P([[-.5,y-.06],[0,y+.06],[.5,y-.06],[.5,y-.06+h],[0,y+.06+h],[-.5,y-.06+h]],k.b);if(back)return;c(.34,.042);c(.405,.016)},
 VIL(R,P,k){for(const s of[-1,1]){P([[s*.12,0],[s*.5,0],[s*.5,.42],[s*.335,.42]],k.b);P([[s*.17,.03],[s*.25,.03],[s*.36,.26],[s*.31,.26]],'#4b4f55');P([[s*.5,.42],[s*.325,.42],[s*.30,.7],[s*.325,1],[s*.5,1]],k.b)}},
 ARB(R,P,k){for(const s of[-1,1])P([[s*.13,0],[s*.5,0],[s*.5,.30],[s*.33,.30],[s*.22,.13]],k.b)}};
export function dessin(g,id,x,y,w,h,k,back=false){
  const X=u=>x+w*(.5+u),Y=v=>y+h*v,R=(u,v,a,b,c)=>{g.fillStyle=c;g.fillRect(X(u),Y(v),w*a,h*b)},P=(L,c)=>{g.beginPath();L.forEach(([u,v],i)=>i?g.lineTo(X(u),Y(v)):g.moveTo(X(u),Y(v)));g.closePath();g.fillStyle=c;g.fill()},G=(v0,v1,c0,c1)=>{const q=g.createLinearGradient(0,Y(v0),0,Y(v1));q.addColorStop(0,c0);q.addColorStop(1,c1);return q};
  g.save();g.beginPath();g.rect(x,y,w,h);g.clip();g.fillStyle=k.a;g.fillRect(x,y,w,h);D[id](R,P,k,G,back);g.restore()}
/** tenue des arbitres : polo noir, épaules blanches, liseré doré sur la manche */
export const ARBITRE={id:'ARB',a:'#15161a',b:'#f4f4f2',col:'#f4f4f2',poi:'#15161a',man:'#15161a',or:'#c9a24a',sho:'#15161a',soc:'#15161a',num:'#ffffff'};
/** maillot domicile d'un club de N1 Élite, ou null */
export const tenueDe=t=>{const q=TENUES[t.short];return q&&t.pattern==='club'&&t.colors[0]===q.a&&t.colors[1]===q.b?{colors:[q.a,q.b],pattern:'club',shorts:q.sho,socks:q.soc,num:q.num,gk:q.gk,club:{...q,id:t.short}}:null};
/** couleur principale d'avant les vraies tenues : une carrière commencée plus tôt, non personnalisée, reçoit le nouveau maillot */
export const AVANT={LVR:'#c8102e',DQV:'#ffffff',SAM:'#0073bc',SCR:'#d1122c',CPR:'#f5c518',NLG:'#111318',COU:'#00209f',NAR:'#1d4fc4',CRE:'#d1122c',PLO:'#ffe000',POI:'#ffffff',VIL:'#111318'};
