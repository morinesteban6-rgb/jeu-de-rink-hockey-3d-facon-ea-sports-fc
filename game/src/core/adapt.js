// Qualité automatique : si l'image ralentit, on retire d'abord ce qui se voit le moins. La netteté a un plancher : jamais de gros pixels.
// Si une étape n'apporte rien (téléphone bridé à 30 images/s en mode économie d'énergie), elle est annulée et on n'insiste pas.
export const STEPS=['reflets fins','netteté 1,75','halos','netteté 1,5','reflets','ombres fines'];
export class Adapt{
  /** set(n) applique les n premières étapes */
  constructor(set){this.set=set;this.n=0;this.max=STEPS.length;this.reset()}
  reset(){this.f=0;this.s=0;this.skip=45;this.slow=0;this.prev=0}
  frame(dt,target){if(dt>.25)return;if(this.skip>0){this.skip--;return}this.f++;this.s+=dt;if(this.f<90)return;const a=this.s/this.f;this.f=0;this.s=0;
    if(this.prev){/* bilan de la dernière étape */const gain=(this.prev-a)/this.prev;this.prev=0;if(gain<.04){this.miss=(this.miss||0)+1;if(this.miss>=2){/* deux étapes sans effet : ce n'est pas la carte graphique qui limite */this.n=Math.max(0,this.n-2);this.max=this.n;this.set(this.n);this.skip=45;return}}else this.miss=0}
    if(a<=target){this.slow=0;return}if(++this.slow<2&&!this.miss)return;if(this.n>=this.max)return;this.slow=1;this.prev=a;this.n++;this.set(this.n);this.skip=30}
}
