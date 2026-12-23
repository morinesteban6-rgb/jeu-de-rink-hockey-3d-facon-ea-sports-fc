// Physique de la balle : roulement, rebonds sol/balustrade/poteaux/filet. Intégration 240 Hz.
import {RINK,GOAL,BALL,hyp,clamp} from './const.js';
const G=9.81,R=BALL.R;
export class Ball{
  constructor(){this.x=0;this.y=R;this.z=0;this.vx=this.vy=this.vz=0;this.ev=null;this.inNet=0;this.rx=0;this.rz=0}
  set(x,z,y=R){this.x=x;this.z=z;this.y=y;this.vx=this.vy=this.vz=0;this.inNet=0}
  speed(){return hyp(this.vx,this.vz)}
  /** avance de dt ; hit(type,force) signale les contacts ; renvoie 1/-1 si but (côté x), 'out' si sortie */
  step(dt,hit){
    const px=this.x,pz=this.z,py=this.y;
    this.vy-=G*dt; const k=1-.012*hyp(this.vx,this.vy,this.vz)*dt; this.vx*=k;this.vz*=k;           // traînée d'air
    this.x+=this.vx*dt;this.y+=this.vy*dt;this.z+=this.vz*dt;
    if(this.y<R){this.y=R; if(this.vy<-.6){hit('floor',-this.vy);this.vy*=-.52;const f=1-.10;this.vx*=f;this.vz*=f}else this.vy=0}
    if(this.y<=R+.004&&Math.abs(this.vy)<.3){const s=hyp(this.vx,this.vz);if(s>0){const d=Math.min(s,(.55+.035*s)*dt);this.vx-=this.vx/s*d;this.vz-=this.vz/s*d}} // roulement
    this.rx+=this.vz*dt/R;this.rz-=this.vx*dt/R;
    const g=this.goal(px,py,pz,hit); if(g)return g;
    return this.walls(hit)}
  walls(hit){
    const {HX,HZ,R:C,BOARD,NET}=RINK; let nx=0,nz=0,pen=0; const ax=Math.abs(this.x),az=Math.abs(this.z),sx=Math.sign(this.x),sz=Math.sign(this.z);
    if(ax>HX-C&&az>HZ-C){const dx=ax-(HX-C),dz=az-(HZ-C),d=hyp(dx,dz);if(d>C-R){pen=d-(C-R);nx=-dx/d*sx;nz=-dz/d*sz}}
    else if(ax>HX-R){pen=ax-HX+R;nx=-sx}else if(az>HZ-R){pen=az-HZ+R;nz=-sz}
    if(pen<=0)return 0;
    if(this.y>BOARD+R){ if(ax>HX-C&&this.y<NET){this.x+=nx*pen;this.z+=nz*pen;const vn=this.vx*nx+this.vz*nz;if(vn<0){this.vx-=1.12*vn*nx;this.vz-=1.12*vn*nz;this.vx*=.35;this.vz*=.35;hit('safety',-vn)}return 0} return 'out'}
    this.x+=nx*pen;this.z+=nz*pen; const vn=this.vx*nx+this.vz*nz; if(vn<0){const e=.62;this.vx-=(1+e)*vn*nx;this.vz-=(1+e)*vn*nz;this.vx*=.94;this.vz*=.94;if(-vn>.5)hit('board',-vn)}
    return 0}
  post(ax,ay,az,bx,by,bz,hit,name){ // capsule
    const r=GOAL.POST+R,dx=bx-ax,dy=by-ay,dz=bz-az,l=dx*dx+dy*dy+dz*dz,t=clamp(((this.x-ax)*dx+(this.y-ay)*dy+(this.z-az)*dz)/l,0,1);
    let nx=this.x-ax-dx*t,ny=this.y-ay-dy*t,nz=this.z-az-dz*t;const d=hyp(nx,ny,nz);if(d>=r||d<1e-6)return;nx/=d;ny/=d;nz/=d;
    this.x+=nx*(r-d);this.y+=ny*(r-d);this.z+=nz*(r-d);const vn=this.vx*nx+this.vy*ny+this.vz*nz;if(vn<0){const e=1.66;this.vx-=e*vn*nx;this.vy-=e*vn*ny;this.vz-=e*vn*nz;if(-vn>1.2)hit(name,-vn)}}
  goal(px,py,pz,hit){
    const s=Math.sign(this.x)||1,gx=GOAL.X*s,w=GOAL.HW+GOAL.POST,h=GOAL.H+GOAL.POST; if(Math.abs(this.x-gx)>1.6||Math.abs(this.z)>1.5)return 0;
    const dep=(this.x-gx)*s,pdep=(px-gx)*s;                                                         // >0 : derrière la ligne
    if(this.inNet){ // dans la cage : freinée par les filets
      if(dep>.40-R&&!this.deep){this.x=gx+(.40-R)*s;if(Math.abs(this.vx)>3)hit('net',Math.abs(this.vx));this.vx*=-.08;this.vz*=.4;this.vy*=.5}
      if(Math.abs(this.z)>GOAL.HW-R){this.z=Math.sign(this.z)*(GOAL.HW-R);this.vz*=-.15}
      if(this.y>GOAL.H-R){this.y=GOAL.H-R;this.vy=0} if(dep<.12&&this.vx*s<0)this.vx=0; return 0}
    this.post(gx,0,-w,gx,h,-w,hit,'post');this.post(gx,0,w,gx,h,w,hit,'post');this.post(gx,h,-w,gx,h,w,hit,'bar');
    const d2=(this.x-gx)*s;
    if(pdep<=0&&d2>0){const t=pdep===d2?0:-pdep/(d2-pdep),z=pz+(this.z-pz)*t,y=py+(this.y-py)*t;if(Math.abs(z)<GOAL.HW&&y<GOAL.H){this.inNet=s;return s}}
    if(d2>0){ // extérieur du filet : demi-ellipse
      const e=hyp(d2/GOAL.DEPTH,this.z/w); if(e<1+R&&this.y<h+R){
        if(this.y>h-.08&&py>=h){this.y=h+R;if(this.vy<0)this.vy*=-.3;this.vx*=.9;this.vz*=.9;return 0}
        let nx=d2/(GOAL.DEPTH*GOAL.DEPTH)*s,nz=this.z/(w*w);const l=hyp(nx,nz)||1;nx/=l;nz/=l;const push=(1+R-e)*.9;this.x+=nx*push;this.z+=nz*push;const vn=this.vx*nx+this.vz*nz;if(vn<0){this.vx-=1.25*vn*nx;this.vz-=1.25*vn*nz;this.vx*=.7;this.vz*=.7;if(-vn>1)hit('netout',-vn)}}}
    return 0}
}
/** vitesse initiale pour qu'une balle tirée à v passe à la hauteur h à la distance d */
export function loft(d,v,h){const t=d/v;return (h-R+.5*G*t*t)/t}
