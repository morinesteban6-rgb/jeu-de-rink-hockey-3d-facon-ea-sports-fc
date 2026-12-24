// Chargement des ressources produites par Blender (glTF binaire) avec progression réelle.
import * as THREE from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {loadLogos} from './kit.js';
const BASE=new URL('../../assets/',import.meta.url).href;
export const A={};
const SIZES={'characters.glb':7863080,'characters_lod.glb':2953764,'animations.glb':1016384,'props.glb':292720,'crowd.glb':22860,'visage.glb':3736644,'arena_gym.glb':556432,'arena_palais.glb':813132};
async function buf(name,on){const r=await fetch(BASE+name);if(!r.ok)throw Error(name+' : '+r.status);if(!r.body){const b=await r.arrayBuffer();on(b.byteLength);return b}const rd=r.body.getReader(),ch=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);n+=value.length;on(value.length)}const o=new Uint8Array(n);let k=0;for(const c of ch){o.set(c,k);k+=c.length}return o.buffer}
const loader=new GLTFLoader();
async function glb(name,on){const b=await buf(name,on);return new Promise((ok,ko)=>loader.parse(b,'',ok,ko))}
const json=async n=>JSON.parse(new TextDecoder().decode(await buf(n,()=>{})));
export async function loadCore(progress,logos=[]){const L=['characters.glb','characters_lod.glb','animations.glb','props.glb','crowd.glb','visage.glb'];const tot=L.reduce((s,n)=>s+SIZES[n],0);let got=0;const on=n=>{got+=n;progress(Math.min(1,got/tot))};
  const [c,l,a,p,w,f,am,hd]=await Promise.all([...L.map(n=>glb(n,on)),json('anim_meta.json'),json('heads.json'),loadLogos(BASE+'logos/',logos)]);A.chars=index(c);A.lod=index(l);const v=index(f).parts;for(const n of['head_v8','hair_v8']){A.chars.parts[n]=v[n];A.lod.parts[n]=v['lod'+n]}/* mèches : lumière d'une masse de cheveux, pas de rubans séparés */for(const{geo:g}of[...v.hair_v8,...v.lodhair_v8]){g.computeBoundingBox();const b=g.boundingBox,x=(b.min.x+b.max.x)/2,y=b.min.y*.55+b.max.y*.45,z=(b.min.z+b.max.z)/2,P=g.attributes.position,N=g.attributes.normal,n=new THREE.Vector3(),o=new THREE.Vector3();for(let i=0;i<P.count;i++){n.fromBufferAttribute(N,i);o.set(P.getX(i)-x,P.getY(i)-y,P.getZ(i)-z).normalize();if(n.dot(o)<0)n.negate();n.multiplyScalar(.28).add(o).normalize();N.setXYZ(i,n.x,n.y,n.z)}}A.anim=a;A.props=nodes(p);A.crowd=w;A.animMeta=am;A.heads=hd;return A}
export async function loadArena(kind,on=()=>{}){const k='arena_'+kind;if(!A[k]){const g=await glb(k+'.glb',on);A[k]={g:nodes(g),meta:await json(k+'.json')}}return A[k]}
function nodes(g){const o={};g.scene.updateMatrixWorld(true);for(const c of g.scene.children)o[c.name]=c;return o}
/** regroupe les SkinnedMesh par nom d'objet Blender (un objet multi-matériaux = plusieurs primitives) */
function index(g){const parts={};let bones=null,inv=null;g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{if(o.isSkinnedMesh){let n=o.name;const par=o.parent;if(par&&par.type==='Group'&&/^(gear|kit|gk|head|hair|limbs|hands|pants|jacket)/.test(par.name))n=par.name;(parts[n]=parts[n]||[]).push({geo:o.geometry,mat:o.material});if(!bones){bones=o.skeleton.bones;inv=o.skeleton.boneInverses}}});
  // le haut du short passe sous le maillot
  for(const[a,b]of[['kit_shirt','kit_shorts'],['gk_shirt','gk_shorts']]){if(!parts[a]||!parts[b])continue;let y0=9;for(const p of parts[a]){const P=p.geo.attributes.position;for(let i=0;i<P.count;i++)y0=Math.min(y0,P.getY(i))}for(const p of parts[b]){const P=p.geo.attributes.position,N=p.geo.attributes.normal;for(let i=0;i<P.count;i++){const k=Math.max(0,Math.min(1,(P.getY(i)-y0+.005)/.05))*.022;P.setXYZ(i,P.getX(i)-N.getX(i)*k,P.getY(i),P.getZ(i)-N.getZ(i)*k)}}}
  const names=bones.map(b=>b.name),rest=bones.map(b=>({p:b.position.clone(),q:b.quaternion.clone(),parent:b.parent?names.indexOf(b.parent.name):-1}));return{parts,names,inv,rest}}
