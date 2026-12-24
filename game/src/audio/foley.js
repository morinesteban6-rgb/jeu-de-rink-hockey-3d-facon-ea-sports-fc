// Bruitages : chaque choc est modélisé (modes de résonance du bois, du métal, du panneau + claquement du contact),
// calculé une seule fois en plusieurs variantes, puis rejoué avec de légères différences de hauteur et de timbre.
const R=(a,b)=>a+Math.random()*(b-a);
/** m : [fréquence, niveau, durée] ; n : [filtre, niveau, durée, retard] ; k : saturation */
const SPEC={
  // crosse en bois sur balle dure : « toc » sec, corps boisé
  tap:{d:.16,n:[[5200,.55,.0016],[2600,.30,.006]],m:[[610,.75,.026],[1090,.80,.021],[1840,.55,.013],[2950,.34,.008],[4700,.18,.005]],k:1.3,v:5},
  pass:{d:.26,n:[[6200,.80,.0018],[2400,.45,.009]],m:[[268,.42,.050],[522,.95,.044],[968,.95,.032],[1615,.62,.019],[2640,.42,.012],[4150,.24,.007]],k:1.35,v:5},
  // frappe : claquement, coup de poing dans le bas, retour de salle
  slap:{d:.75,n:[[7000,1.1,.0022],[2100,.95,.016],[900,.55,.040],[1500,.16,.10,.036],[1100,.11,.16,.071]],m:[[92,.85,.110],[176,1.0,.085],[331,.95,.060],[618,.95,.044],[1120,.80,.028],[1880,.52,.017],[3050,.34,.010]],k:1.9,at:.009,pu:.9,v:4},
  // réception amortie : feutrée, plus grave
  trap:{d:.20,n:[[2300,.30,.004],[900,.22,.014]],m:[[214,.60,.040],[402,.90,.034],[735,.62,.022],[1290,.30,.012]],k:1.2,v:5},
  floor:{d:.14,n:[[4200,.34,.0018]],m:[[418,.72,.024],[803,.66,.019],[1490,.40,.012],[2700,.22,.007]],k:1.2,v:5},
  // balustrade : grand panneau qui sonne, puis vibre dans ses fixations
  board:{d:.85,n:[[3800,.75,.003],[1100,.70,.022],[2600,.20,.020,.031],[2300,.13,.022,.058],[2100,.08,.022,.092]],m:[[78,.75,.20],[121,1.0,.17],[187,.90,.13],[296,.72,.095],[455,.52,.065],[742,.38,.040],[1230,.26,.022]],k:1.7,at:.010,v:4},
  // poteau : tube d'acier, battement entre deux modes voisins
  post:{d:2.4,n:[[7600,.9,.0016],[3300,.45,.007]],m:[[588,.36,.42],[1174,.80,.95],[1181,.55,1.05],[2622,.62,.70],[2640,.35,.75],[4395,.36,.42],[6530,.20,.24],[208,.40,.060]],k:1.2,at:.012,pu:.8,v:3},
  // jambière du gardien : cuir et mousse
  pad:{d:.38,n:[[1500,.75,.007],[620,.90,.034],[2900,.25,.004]],m:[[98,.95,.090],[164,.85,.065],[287,.50,.038]],k:1.7,at:.008,v:4},
  // filet qui se tend : froissement rapide qui retombe
  net:{d:.62,n:[[3400,.42,.050],[1900,.50,.110,.012],[5200,.22,.070,.030],[1300,.30,.170,.055]],m:[[110,.45,.080]],k:1.2,v:3},
  body:{d:.28,n:[[700,.80,.030],[1700,.25,.008]],m:[[104,.80,.070],[178,.50,.045]],k:1.8,v:3}};
export function render(sr,s){const N=sr*s.d|0,o=new Float32Array(N),T=R(.975,1.025);
  for(const[f,v,t]of s.m){const w=2*Math.PI*f*T*R(.988,1.012)/sr,a=v*R(.82,1.12),ph=R(0,.6),k=Math.exp(-1/(t*sr)),L=Math.min(N,t*sr*8|0),at=sr*.0006;let e=1;for(let i=0;i<L;i++){o[i]+=Math.sin(w*i*(1+.012*e)+ph)*a*e*(i<at?i/at:1);e*=k}}
  for(const[f,v,t,dl=0]of s.n){const i0=dl*sr*R(.9,1.1)|0,g=2*Math.sin(Math.PI*Math.min(.24,f/sr)),k=Math.exp(-1/(t*sr));let lo=0,bd=0,e=1;for(let i=i0;i<N&&e>.0008;i++){const x=Math.random()*2-1;lo+=g*bd;const hi=x-lo-.75*bd;bd+=g*hi;o[i]+=bd*v*2.1*e*(i-i0<12?(i-i0)/12:1);e*=k}}
  // saturation douce, puis attaque renforcée : le claquement reste devant le corps du son
  let q=0;for(const v of o)q=Math.max(q,Math.abs(v));const A=sr*(s.at||.0045);let p=0;for(let i=0;i<N;i++){o[i]=Math.tanh(o[i]/q*s.k)*(1+(s.pu||1.1)*Math.exp(-i/A));p=Math.max(p,Math.abs(o[i]))}const F=Math.min(N,sr*.012|0);for(let i=0;i<N;i++){o[i]*=.95/p;if(i>N-F)o[i]*=(N-i)/F}return o}
/** vrais coups enregistrés (assets/crosse.bin, découpés par tools/crosse.py) : 12 claquements du plus sourd au plus vif, puis 6 chocs sourds
    [première case, dernière case, durée gardée, hauteur, niveau, plafond de brillance] */
const CASES=18,VRAI={tap:[0,11,.12,1.03,.78],pass:[3,11,.20,.98,1],slap:[5,11,.30,.86,1.05],trap:[0,4,.13,.88,1,3200],floor:[12,17,.16,1.1,1]};
export class Foley{
  constructor(ctx){this.c=ctx;this.b={};this.last={};this.todo=Object.keys(SPEC).flatMap(k=>Array.from({length:SPEC[k].v},()=>k));fetch(new URL('../../assets/crosse.bin',import.meta.url)).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(b=>this.vrais(b)).catch(()=>{/* sans le fichier, les sons calculés prennent le relais */});const go=()=>{const k=this.todo.shift();if(!k)return;this.make(k);setTimeout(go,12)};setTimeout(go,30)}
  make(k){const d=render(this.c.sampleRate,SPEC[k]),B=this.c.createBuffer(1,d.length,this.c.sampleRate);B.copyToChannel(d,0);(this.b[k]=this.b[k]||[]).push(B);return B}
  vrais(b){const a=new Int16Array(b),n=a.length/CASES|0;this.v=Array.from({length:CASES},(_,i)=>{const B=this.c.createBuffer(1,n,44100),d=B.getChannelData(0);for(let j=0;j<n;j++)d[j]=a[i*n+j]/32768;return B})}
  /** force 0..1 : plus fort = plus brillant et un peu plus aigu */
  play(k,force,vol,pan,rev,A,{t=0,rate=1,cut=0}={}){const V=this.v&&!cut&&VRAI[k],c=this.c;if(V){const[a,z,du,h,nv,bri]=V;/* fort = coup plus vif, jamais deux fois le même de suite */let i=a+Math.min(z-a,Math.max(0,Math.round((z-a)*(k==='floor'?Math.random():force)+R(-3,3))));if(this.last[k]===i)i=i<z?i+1:a;this.last[k]=i;
      const T=c.currentTime+t,s=c.createBufferSource(),F=c.createBiquadFilter(),g=c.createGain(),v=vol*1.45*nv*R(.90,1.06),q=h*rate*(.96+.07*force)*R(.97,1.03),e=du/q;s.buffer=this.v[i];s.playbackRate.value=q;F.type='lowpass';F.frequency.value=Math.min(bri||2e4,2600+16000*force);F.Q.value=.3;g.gain.setValueAtTime(v,T);g.gain.setValueAtTime(v,T+e*.5);g.gain.linearRampToValueAtTime(0,T+e);s.connect(F);F.connect(g);A.send(g,pan,rev);s.start(T);s.stop(T+e+.02);
      /* la frappe garde le coup de poing dans le bas, qu'un téléphone n'enregistre pas */if(k==='slap')this.play(k,force,vol*.55,pan,rev*.5,A,{t,rate,cut:420});return}
    const L=this.b[k]||[this.make(k)];let i=Math.random()*L.length|0;if(L.length>1&&this.last[k]===i)i=(i+1)%L.length;this.last[k]=i;const T=c.currentTime+t,s=c.createBufferSource(),F=c.createBiquadFilter(),g=c.createGain();s.buffer=L[i];s.playbackRate.value=rate*(.95+.09*force)*R(.965,1.035);F.type='lowpass';F.frequency.value=cut||1500+15000*Math.pow(force,1.2);F.Q.value=.3;g.gain.value=vol*1.45*R(.92,1.06);s.connect(F);F.connect(g);A.send(g,pan,rev);s.start(T)}
}
