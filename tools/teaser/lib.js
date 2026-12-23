// rejoue une action enregistrée avec une caméra choisie et rend chaque image (dans la page du jeu)
window.setup=()=>{const S=app.session,v=S.v;app.ui.style.display='none';v.lisible=false;S.hud.el.style.display='none'};
window.CAM={
 cote:(o={})=>({f:(t,P,T)=>{const b=app.session.v.ball.position,d=o.d||1;P.set(Math.max(-18,Math.min(18,b.x-d*(o.dx??1.2))),o.h??1.5,(o.z??7.6)*(o.s||1));T.set(b.x+d*.6,.6,b.z)},fov:o.fov||30,k:5}),
 but:(o={})=>({f:(t,P,T)=>{const b=app.session.v.ball.position,d=o.d;P.set(17*d-d*(o.dx??3.4),o.h??.9,(o.s||1)*(o.z??3.6));T.set(b.x*.35+17*d*.65,Math.max(.45,b.y*.6+.25),b.z*.7)},fov:o.fov||40,k:9}),
 arr:(o={})=>({f:(t,P,T)=>{const b=app.session.v.ball.position,d=o.d;P.set(17*d+d*(o.dx??2.3),o.h??1.6,o.z??.5);T.set(b.x*.5+(17*d-d*3)*.5,.6,b.z*.6)},fov:o.fov||50,k:8}),
 suit:(o={})=>({f:(t,P,T)=>{const v=app.session.v,q=o.i!=null?v.views[o.i]:v.views.find(w=>w.p.info.name===o.n&&w.c.root.visible)||v.views[1],p=q.c.root.position;P.set(p.x+(o.x??2.6),o.h??.8,p.z+(o.z??2.6));T.set(p.x,o.ty??.85,p.z)},fov:o.fov||38,k:7}),
 tele:(o={})=>({f:(t,P,T)=>{const b=app.session.v.ball.position;P.set(b.x*.74,o.h??7.5,15);T.set(b.x,.4,b.z*.38-.2)},fov:o.fov||31,k:4})};
window.film=(ev,from,to,step,cam,q=.94)=>{const S=app.session,v=S.v,x=EV[ev],W=app.engine,out=[];const sv=[v.rec,v.ri,v.rn,v.markI];v.rec=x.rec;v.ri=x.ri1;v.rn=x.rn;v.markI=x.ri;v.play={segs:[{from,to:to+9,speed:0,cam}],i:0,t:from,ref:0,done:null};v.dir.cut(cam);v.tp.length=0;v.arena.netS=null;v.conf.visible=false;let last=from-1/30;
 for(let t=from,i=0;t<to-1e-6;t+=step,i++){const dt=step;v.play.t=t;if(last<0&&t>=0){const b0=v.ball.position;v.arena.shake(x.e.side,b0.z,b0.y);if(x.k==='goal'){v.dir.shk=.5}}last=t;v.arena.moods(t>0?1:.45,t>0?1:.45);v.update(dt,0);W.render();out.push(W.canvas.toDataURL('image/jpeg',q))}
 v.play=null;v.dir.shot=null;[v.rec,v.ri,v.rn,v.markI]=sv;return out};
window.CAM.vol=()=>{let n=0;return{f:(t,P,T)=>{const u=Math.max(0,(t+1)/2);P.set(-19+u*9,8.5-u*3.4,13.5-u*2.5);T.set(-2+u*3,.6,-3+u*2)},fov:46,k:60}};
