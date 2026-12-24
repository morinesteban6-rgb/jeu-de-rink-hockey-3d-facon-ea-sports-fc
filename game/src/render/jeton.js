// Les deux monnaies, frappées d'une crosse et d'une balle en relief : pièce d'or ronde à tranche striée, jeton bleu à six pans.
import * as THREE from 'three'; import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const COL={or:{f:'#d98a08',r:'#ffc53d',s:'#ffd560'},jeton:{f:'#1260e0',r:'#cfe3ff',s:'#f4f9ff'}};
/** épaisseur d'une pièce de rayon 1 */
export const EP=.26;
/** crosse de rink-hockey : manche droit, palette courte et recourbée */
function crosse(){const L=[[.44,.62],[-.10,-.24],[-.19,-.37],[-.29,-.45],[-.41,-.46],[-.52,-.39],[-.57,-.28]],w=[.062,.066,.08,.095,.098,.09,.06],a=[],b=[];L.forEach((p,i)=>{const q=L[Math.max(0,i-1)],n=L[Math.min(L.length-1,i+1)],x=n[0]-q[0],y=n[1]-q[1],l=Math.hypot(x,y);a.push(new THREE.Vector2(p[0]-y/l*w[i],p[1]+x/l*w[i]));b.unshift(new THREE.Vector2(p[0]+y/l*w[i],p[1]-x/l*w[i]))});const s=new THREE.Shape();s.moveTo(a[0].x,a[0].y);s.lineTo(a[1].x,a[1].y);s.splineThru(a.slice(2));s.lineTo(b[0].x,b[0].y);s.splineThru(b.slice(1,-1));s.lineTo(b.at(-1).x,b.at(-1).y);return s}
const tint=(g,f)=>{g=g.index?g.toNonIndexed():g;const P=g.attributes.position,c=new Float32Array(P.count*3),k=new THREE.Color();for(let i=0;i<P.count;i++){k.set(f(P.getX(i),P.getY(i),g.attributes.uv.getY(i)));c.set([k.r,k.g,k.b],i*3)}g.setAttribute('color',new THREE.BufferAttribute(c,3));g.deleteAttribute('uv');return g};
/** pièce de rayon 1, face vers +z ; fin : avec la frappe et une tranche soignée */
export function piece(kind,fin=true){const C=COL[kind],h=EP/2,or=kind==='or',n=or?(fin?240:72):fin?120:42;
  const R=fin?[[0,h-.07],[.76,h-.07],[.78,h-.07],[.80,h-.012],[.82,h],[.93,h],[.965,h-.012],[.995,h-.05],[1,h-.06]]:[[0,h-.05],[.77,h-.05],[.81,h],[.95,h],[1,h-.05]],pts=[...R,...R.slice().reverse().map(([x,y])=>[x,-y])].reverse().map(p=>new THREE.Vector2(p[0],p[1]));
  let g=new THREE.LatheGeometry(pts,n);g.rotateX(Math.PI/2);const P=g.attributes.position;for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),r=Math.hypot(x,y);if(r<.01)continue;const t=Math.atan2(y,x);let f=1;if(or){if(r>.985&&fin)f=Math.round(t/(2*Math.PI)*n)%2?.982:1}else f=.97*Math.pow([0,1,2].reduce((s,k)=>s+Math.abs(Math.cos(t+k*Math.PI/3))**14,0),-1/14);P.setX(i,x*f);P.setY(i,y*f)}
  g.computeVertexNormals();/* le fond et le cordon se séparent sur un cercle du profil : bord net */const A=[tint(g,(x,y,j)=>pts[Math.round(j*(pts.length-1))].x<.79?C.f:C.r)];
  if(fin){const o={depth:.045,bevelEnabled:true,bevelThickness:.035,bevelSize:.022,bevelSegments:3,curveSegments:8},z=h-.085;const c=new THREE.ExtrudeGeometry(crosse(),o);c.scale(.86,.86,1);c.translate(.05,-.05,z);const b=new THREE.SphereGeometry(.125,20,12);b.scale(1,1,.8);b.translate(.30,-.34,h-.07);for(let i=0;i<44;i++){const t=i/44*2*Math.PI,q=or?.705:.705*.97*Math.pow([0,1,2].reduce((s,k)=>s+Math.abs(Math.cos(t+k*Math.PI/3))**14,0),-1/14),d=new THREE.SphereGeometry(.021,6,4);d.translate(Math.cos(t)*q,Math.sin(t)*q,h-.07);A.push(tint(d,()=>C.r))}A.push(tint(c,()=>C.s),tint(b,()=>C.s))}
  return mergeGeometries(A)}
export const metal=(o={})=>new THREE.MeshStandardMaterial({vertexColors:true,metalness:.8,roughness:.24,envMapIntensity:1.25,...o});
