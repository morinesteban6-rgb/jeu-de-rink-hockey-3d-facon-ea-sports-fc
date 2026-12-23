// Entrées : clavier (codes physiques, donc AZERTY/QWERTY), manette, tactile. Chaque appareil produit le même état.
export const ACTIONS=['pass','shoot','lob','through','skill','sprint','switch','shield','precise','push'];
export const KEYS={up:['ArrowUp','KeyW'],down:['ArrowDown','KeyS'],left:['ArrowLeft','KeyA'],right:['ArrowRight','KeyD'],pass:['KeyJ','Numpad1'],shoot:['KeyK','Numpad2'],lob:['KeyL','Numpad3'],through:['KeyI','Numpad5'],skill:['KeyU','KeyE'],sprint:['ShiftLeft','ShiftRight'],switch:['Space'],shield:['KeyO','KeyQ'],precise:['KeyP','KeyF'],push:['KeyH','KeyR'],pause:['Escape'],camera:['KeyC']};
const PAD={pass:0,shoot:1,lob:2,through:3,switch:4,precise:5,shield:6,sprint:7,push:11};
const blank=()=>({x:0,z:0,rx:0,rz:0,stk:{x:0,y:0,on:false},btn:{},down:{},up:{},held:{}});
export class Input{
  constructor(win=window){this.keys=new Set();this.touch={x:0,z:0,btn:{},stk:null};this.crosse=true;this.states=[blank(),blank()];this.device='kb';this.meta=new Set();this.onMeta=()=>{};this.enabled=false;
    win.addEventListener('keydown',e=>{if(e.target&&/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;if(!this.enabled)return;for(const k in KEYS)if(KEYS[k].includes(e.code)){e.preventDefault();if(k==='pause'||k==='camera'){if(!e.repeat)this.onMeta(k)}}this.keys.add(e.code);this.device='kb'});
    win.addEventListener('keyup',e=>this.keys.delete(e.code));win.addEventListener('blur',()=>this.keys.clear());this.padMeta={}}
  k(a){return KEYS[a].some(c=>this.keys.has(c))}
  pads(){try{return[...(navigator.getGamepads?.()||[])].filter(p=>p&&p.connected&&p.buttons.length>9)}catch{return[]}}
  /** lit les appareils ; two=true : manette 2 (ou manette seule) = joueur 2 */
  poll(dt,two=false){const P=this.pads(),raw=[{x:0,z:0,rx:0,rz:0,b:{}},{x:0,z:0,rx:0,rz:0,b:{}}];const r=raw[0];r.x=(this.k('right')?1:0)-(this.k('left')?1:0);r.z=(this.k('down')?1:0)-(this.k('up')?1:0);for(const a of ACTIONS)if(this.k(a))r.b[a]=1;const T=this.touch;if(Math.hypot(T.x,T.z)>.12){r.x=T.x;r.z=T.z}for(const a in T.btn)if(T.btn[a])r.b[a]=1;if(T.tap){T.tap=0;r.b.push=1}
    P.forEach((p,i)=>{const q=raw[two?(P.length>1?i:1):0];if(!q)return;const dz=v=>Math.abs(v)<.18?0:v;let x=dz(p.axes[0]||0),z=dz(p.axes[1]||0);if(p.buttons[14]?.pressed)x=-1;if(p.buttons[15]?.pressed)x=1;if(p.buttons[12]?.pressed)z=-1;if(p.buttons[13]?.pressed)z=1;if(x||z){q.x=x;q.z=z}q.rx=dz(p.axes[2]||0);q.rz=dz(p.axes[3]||0);let any=false;for(const a in PAD)if(p.buttons[PAD[a]]?.pressed){q.b[a]=1;any=true}if(any||x||z)this.device='pad';if(!this.crosse&&Math.hypot(q.rx,q.rz)>.7)q.b.skill=1;for(const[a,n]of[['pause',9],['camera',8]]){const d=p.buttons[n]?.pressed;if(d&&!this.padMeta[i+a]&&this.enabled)this.onMeta(a);this.padMeta[i+a]=d}});
    raw.forEach((q,i)=>{const s=this.states[i],m=Math.hypot(q.x,q.z);if(m>1){q.x/=m;q.z/=m}s.x=q.x;s.z=q.z;s.rx=q.rx;s.rz=q.rz;const K=i===0&&this.touch.stk;s.stk=K?{x:K.x,y:K.y,on:true}:this.crosse&&(q.rx||q.rz)?{x:q.rx,y:q.rz,on:true}:{x:0,y:0,on:false};for(const a of ACTIONS){const d=!!q.b[a];s.down[a]=d&&!s.btn[a];s.up[a]=!d&&!!s.btn[a];s.held[a]=d?(s.held[a]||0)+dt:s.up[a]?s.held[a]||0:0;s.btn[a]=d}});return this.states}
  clear(){this.keys.clear();this.touch.x=this.touch.z=0;this.touch.btn={};this.touch.stk=null;this.states=[blank(),blank()]}
}
