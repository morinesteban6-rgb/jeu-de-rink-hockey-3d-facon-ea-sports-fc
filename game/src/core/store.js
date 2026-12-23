// Sauvegardes : navigateur (immédiat) + espace privé du joueur sur la page publiée (si disponible) + code à copier.
const K='rinkpro27:';
const gz=async(s,C)=>new Uint8Array(await new Response(new Blob([s]).stream().pipeThrough(C)).arrayBuffer());
const b64=u=>{let s='';for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode(...u.subarray(i,i+8192));return btoa(s)};
export const pack=async o=>b64(await gz(JSON.stringify(o),new CompressionStream('gzip')));
export const unpack=async s=>JSON.parse(new TextDecoder().decode(await gz(Uint8Array.from(atob(s.trim()),c=>c.charCodeAt(0)),new DecompressionStream('gzip'))));
export class Store{
  constructor(){this.mem={};this.tm={};this.cloud=null;this.status='local'}
  get(k){try{const v=localStorage.getItem(K+k);if(v!=null)return JSON.parse(v)}catch{}return this.mem[k]??null}
  set(k,v){const w=v==null?null:{at:Date.now(),v};this.mem[k]=w;try{w==null?localStorage.removeItem(K+k):localStorage.setItem(K+k,JSON.stringify(w))}catch{this.status='memoire'}window.native?.save(K+k,w==null?null:JSON.stringify(w));if(k!=='opt'){clearTimeout(this.tm[k]);this.tm[k]=setTimeout(()=>this.push(k),1500)}}
  val(k){const w=this.get(k);return w?w.v:null}
  async push(k){if(!this.cloud)return;try{const w=this.get(k);const d=this.cloud.doc(this.base+'/'+k);if(!w)await d.set({at:Date.now(),z:''});else await d.set({at:w.at,z:await pack(w.v)});this.status='cloud'}catch(e){this.status='local'}}
  /** récupère les sauvegardes distantes plus récentes */
  async connect(keys,onNew){try{if(!window.claude?.use)return;const[db,us]=await Promise.all([window.claude.use('db'),window.claude.use('user')]);if(!db||!us)return;const id=await us.id();if(!id)return;this.base='data/users/'+id;for(const k of keys){const s=await db.doc(this.base+'/'+k).get();if(s.exists){const d=s.data(),l=this.get(k);if(d.z&&(!l||d.at>l.at)){const w={at:d.at,v:await unpack(d.z)};this.mem[k]=w;try{localStorage.setItem(K+k,JSON.stringify(w))}catch{}onNew(k)}}else if(this.get(k)){this.cloud=db;await this.push(k)}}this.cloud=db;this.status='cloud'}catch{}}
}
