// Chargement des ressources produites par Blender (glTF binaire) avec progression réelle.
import * as THREE from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {loadLogos,chargerTissus} from './kit.js';
const BASE=new URL('../../assets/',import.meta.url).href;
export const A={};
const SIZES={'characters.glb':2253496,'characters_lod.glb':955708,'animations.glb':1794928,'props.glb':292720,'crowd.glb':22860,'heads.glb':6495240,'arena_gym.glb':556432,'arena_palais.glb':813132};
async function buf(name,on){const r=await fetch(BASE+name);if(!r.ok)throw Error(name+' : '+r.status);if(!r.body){const b=await r.arrayBuffer();on(b.byteLength);return b}const rd=r.body.getReader(),ch=[];let n=0;for(;;){const{done,value}=await rd.read();if(done)break;ch.push(value);n+=value.length;on(value.length)}const o=new Uint8Array(n);let k=0;for(const c of ch){o.set(c,k);k+=c.length}return o.buffer}
const loader=new GLTFLoader();
async function glb(name,on){const b=await buf(name,on);return new Promise((ok,ko)=>loader.parse(b,'',ok,ko))}
const json=async n=>JSON.parse(new TextDecoder().decode(await buf(n,()=>{})));
/** textures des cheveux, sourcils et cils */
async function loadPoil(){A.poil={};await Promise.all(['short01','short02','short04','crepu','poils'].map(async n=>{const t=await new THREE.TextureLoader().loadAsync(BASE+'poil/'+n+'.webp');if(n==='crepu')t.wrapS=t.wrapT=THREE.RepeatWrapping;t.flipY=false;t.anisotropy=4;t.colorSpace=THREE.NoColorSpace;A.poil[n]=t}))}
export async function loadCore(progress,logos=[]){const L=['characters.glb','characters_lod.glb','animations.glb','props.glb','crowd.glb','heads.glb'];const tot=L.reduce((s,n)=>s+SIZES[n],0);let got=0;const on=n=>{got+=n;progress(Math.min(1,got/tot))};
  const [c,l,a,p,w,f,am,hd]=await Promise.all([...L.map(n=>glb(n,on)),json('anim_meta.json'),json('heads.json'),loadLogos(BASE+'logos/',logos),loadPoil(),chargerTissus()]);A.chars=index(c);A.lod=index(l);const v=index(f).parts;for(const n in v)if(n.startsWith('lod'))A.lod.parts[n.slice(3)]=v[n];else A.chars.parts[n]=v[n];A.anim=a;A.props=nodes(p);A.crowd=w;A.animMeta=am;A.heads=hd;return A}
export async function loadArena(kind,on=()=>{}){const k='arena_'+kind;if(!A[k]){const g=await glb(k+'.glb',on);A[k]={g:nodes(g),meta:await json(k+'.json')}}return A[k]}
function nodes(g){const o={};g.scene.updateMatrixWorld(true);for(const c of g.scene.children)o[c.name]=c;return o}
/** regroupe les SkinnedMesh par nom d'objet Blender (un objet multi-matériaux = plusieurs primitives) */
function index(g){const parts={};let bones=null,inv=null;g.scene.updateMatrixWorld(true);g.scene.traverse(o=>{if(o.isSkinnedMesh){let n=o.name;const par=o.parent;if(par&&par.type==='Group'&&/^(lod)?(gear|kit|gk|head|hair|poil|limbs|hands|pants|jacket)/.test(par.name))n=par.name;(parts[n]=parts[n]||[]).push({geo:o.geometry,mat:o.material});if(!bones){bones=o.skeleton.bones;inv=o.skeleton.boneInverses}}});
  // le haut du short passe sous le maillot
  for(const[a,b]of[['kit_shirt','kit_shorts'],['gk_shirt','gk_shorts']]){if(!parts[a]||!parts[b])continue;let y0=9;for(const p of parts[a]){const P=p.geo.attributes.position;for(let i=0;i<P.count;i++)y0=Math.min(y0,P.getY(i))}for(const p of parts[b]){/* haut du short rentré sous le maillot : resserré vers l'axe du bassin */const P=p.geo.attributes.position,Y=y0+.075;let zc=0,n=0;for(let i=0;i<P.count;i++)if(P.getY(i)>Y){zc+=P.getZ(i);n++}zc/=n||1;for(let i=0;i<P.count;i++){const x=P.getX(i),z=P.getZ(i)-zc,r=Math.hypot(x,z)||1,k=Math.max(0,Math.min(1,(P.getY(i)-y0-.03)/.07))*.028/r;P.setXYZ(i,x*(1-k),P.getY(i),zc+z*(1-k))}}}
  const names=bones.map(b=>b.name),rest=bones.map(b=>({p:b.position.clone(),q:b.quaternion.clone(),parent:b.parent?names.indexOf(b.parent.name):-1}));return{parts,names,inv,rest}}
