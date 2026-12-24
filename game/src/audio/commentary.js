// Réalisation sonore : branche les événements du match sur les bruitages, la foule et les commentateurs.
import {clamp} from '../sim/const.js';
export class MatchSound{
  constructor(A,m,view,o={}){this.A=A;this.m=m;this.o=o;this.heat=.2;this.heatT=.2;this.t=0;this.warn=false;const pan=this.pan=()=>clamp((m.ball.x-(view?.dir.fx||0))/14,-.8,.8);const T=o.training;const c=(s,p,x)=>!T&&A.say(s,p,x);A.crowdOn=!T;A.room(o.room);
    m.on((k,e)=>{switch(k){
      case'hit':A.hit(e.kind,e.f,pan());break;
      case'pass':A.stick(Math.min(.5,.20+e.v*.014),pan());break;
      case'shot':A.stick(e.slap?.95:.55,pan());this.heat+=.25;if(e.xg>.2&&Math.random()<.4)c(['shot'],1);break;
      case'control':A.trap(this.bs||6,pan());break;case'poke':if(Math.random()<.5)A.stick(.2,pan());break;
      case'save':A.save(e.v,pan());A.roar('ooh',.35+(e.great?.5:.15));this.heat+=.3;if(e.great||Math.random()<.45){if(c([e.great?'savebig':'save'],2)&&e.great&&Math.random()<.4)c(['a_save'],1,{queue:true})}break;
      case'wood':A.roar('ooh',.95);c([e.kind==='bar'?'bar':'wood'],2);if(Math.random()<.4)c(['a_wood'],1,{queue:true});break;
      case'wide':A.roar('ooh',.4);if(e.xg>.12||Math.random()<.3)c(['wide'],1);break;
      case'blocked':if(Math.random()<.4)c(['blocked'],1);break;
      case'steal':if(Math.random()<.3)c(['steal'],1);break;case'intercept':if(Math.random()<.18)c(['steal'],1);break;
      case'skill':if(Math.random()<.25){c(['skill'],1);A.roar('ooh',.25)}break;
      case'duel':A.hit('body',9,pan());A.scrape(.6,pan());break;case'fall':A.hit('body',14,pan());A.scrape(1,pan());break;
      case'whistle':A.whistle(e.kind==='long');break;case'horn':A.horn();break;
      case'kickoff':break;
      case'goal':this.goal(e);break;
      case'foul':A.whistle(false);A.roar(e.team.i===0?'boo':'yes',.3);if(e.card==='blue'){c(['blue'],2);c(['a_blue'],1,{queue:true})}else if(e.kind==='penalty')c(['penalty'],2);else if(e.kind==='direct')c([e.due?'tenth':'direct'],2);else if(e.card==='yellow')c(['yellow'],1);else if(Math.random()<.45){c(['foul'],1);if(e.count>6&&Math.random()<.5)c(['a_foul'],1,{queue:true})}break;
      case'return':c(['back_full'],1);break;case'last5':if(Math.random()<.6)c(['five'],0,{gap:.5});break;case'violation':c([/45/.test(e.why)?'viol45':'viol10'],1);break;
      case'halftime':c(['half'],2);c(['a_half'],1,{queue:true});break;case'overtime':c(['ot'],3);break;case'shootout':c(['so'],3);break;case'so':c([e.ok?'so_ok':'so_no'],3);A.roar(e.ok?'yes':'ooh',.8);break;
      case'pull':if(e.on)c(['pull'],2);break;case'sub':if(!e.quiet&&Math.random()<.2)c(['sub'],0);break;
      case'state':if(e.state==='kickoff'&&this.kicked!==m.period){this.kicked=m.period;c([m.period===2?'kick2':'kick'],1,{queue:true})}break;
      case'end':{A.whistle(true);A.whistle(true,1);A.roar('yes',1);const w=e.win;c(['end'],3);if(w>=0)A.has('#'+m.teams[w].data.team.id)&&c(['win','#'+m.teams[w].data.team.id],2,{queue:true});else c(['draw'],2,{queue:true});c([o.trophy&&w===o.side?'trophy':'a_end'],1,{queue:true});break}}})}
  goal(e){const A=this.A,m=this.m;A.hit('net',22);if(this.o.training){A.ui('ok');return}const home=e.team.i===0;setTimeout(()=>A.horn(),250);A.roar('yes',home?1.15:.75);this.heat=1;if(e.so)return;if(this.o.sono&&!A.comm){const t=e.team.data.team,[x,y]=m.teams.map(q=>q.score),N=n=>n===1?'un':String(n);setTimeout(()=>m.state==='goal'&&A.speaker((e.og?'But pour '+t.name+'.':`But pour ${t.name} ! Numéro ${e.p.info.num}, ${e.p.info.first||''} ${e.p.info.name} !`+(e.assist?` Sur une passe de ${e.assist.info.name}.`:''))+` ${N(x)} à ${N(y)}.`,['goal','score','n'+x,'to','n'+y]),1100)}const k=e.og?'og':e.ex?'goalpen':e.ot?'goalot':e.v>28&&Math.random()<.7?'goalpow':'goal';A.say([k],3,{rate:1.04});const nm='@'+e.p.info.name;if(!e.og&&A.has(nm))A.say(['by',nm],3,{queue:true,rate:1.02});const[a,b]=m.teams.map(t=>t.score),d=e.team.score-e.team.opp.score;if(d===0)A.say(['equal'],3,{queue:true});else if(d===1&&e.team.opp.score>0)A.say(['lead'],3,{queue:true});else if(d===-1)A.say(['back'],3,{queue:true});else if(d===4)A.say(['wide_lead'],3,{queue:true});else if(Math.random()<.5)A.say(['a_goal'],2,{queue:true});if(a<16&&b<16&&d!==0)A.say(['score','n'+a,'to','n'+b],2,{queue:true})}
  intro(){const A=this.A,m=this.m;A.roar('yes',.5);A.say(['welcome'],3);const N=m.teams.map(t=>'#'+t.data.team.id);if(N.every(k=>A.has(k)))A.say([N[0],'versus','#'+m.teams[1].data.team.id],3,{queue:true});A.say([Math.random()<.5?'a_welcome':'lineup'],2,{queue:true})}
  update(dt){const m=this.m,A=this.A;if(!A.ctx)return;this.t+=dt;const b=m.ball,near=Math.max(0,1-Math.abs(17-Math.abs(b.x))/9);let base=.24+near*.22+(m.exec?.25:0)+(m.timeLeft01()<.1&&Math.abs(m.teams[0].score-m.teams[1].score)<2?.2:0);this.heatT+=(base-this.heatT)*Math.min(1,dt);this.heat+=(this.heatT-this.heat)*Math.min(1,dt*.5);this.heat=clamp(this.heat,0,1);if(m.state==='goal')this.heat=Math.max(this.heat,.85);A.crowd(this.heat);
    let s=0,n=0;for(const p of m.all){const v=p.speed();s+=v;n++;const ph=p.phase%.5;if(ph<(p._ph??0)&&v>1.5&&!p.gk&&Math.random()<.4)A.push(v,clamp((p.x-b.x)/16,-.8,.8));p._ph=ph;if(p.braking&&v>4)A.scrape(.7,clamp((p.x-b.x)/16,-.8,.8))}{const o=m.owner,sp=b.speed();if(!o)this.bs=sp;A.roll(!o&&b.y<.06&&m.state!=='goal'?sp:0);if(o&&!o.gk&&!o.act){this.dt=(this.dt||0)+dt*(.55+o.speed()*.30);if(this.dt>1&&o.speed()>1.2){this.dt=Math.random()*.25;A.dribble(clamp(o.speed()/8,0,1),this.pan())}}}A.skates(n?s/n:0,m.state==='play'||m.state==='goal'?1:.5);
    if(m.state==='play'&&!this.o.training){if(near>.6&&m.owner&&Math.random()<dt*.10)A.say(['press'],0);if(Math.random()<dt*(this.o.room==='gym'?.03:.06))A.chant(3);if(m.period===2&&m.clock<120&&!this.warn){this.warn=true;A.say(['last'],1);if(Math.abs(m.teams[0].score-m.teams[1].score)<2)A.say(['a_tight'],1,{queue:true})}}}
  stop(){this.A.crowd(0);this.A.roll(0);this.A.skates(0,0);this.A.stopVoice()}
}
