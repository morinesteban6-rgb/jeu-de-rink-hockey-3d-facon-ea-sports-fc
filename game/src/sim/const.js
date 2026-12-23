// Constantes officielles — World Skate, « Rules of the Game » 2027 (n° d'article entre parenthèses)
export const RINK={L:40,W:20,HX:20,HZ:10,R:3,BOARD:1.0,NET:4.0};                 // piste 40×20, coins r=3, balustrade 1 m, filets 4 m
export const GOAL={X:17,W:1.70,H:1.05,HW:.85,POST:.0375,DEPTH:.92};              // cage 170×105 cm, poteaux Ø 7,5 cm
export const AREA={HZ:4.5,DEPTH:5.40};                                          // surface de réparation 9 × 5,40 m
export const SPOT={PENALTY:5.40,DIRECT:7.40};                                   // points de penalty / coup franc direct
export const CENTER_R=3;                                                        // rond central
export const BALL={R:.036,M:.150};                                              // Ø 72 mm, 150 g
export const RULES={
  HALF:25*60,OT:5*60,                     // 2×25 min ; prolongation 2×5
  POSSESSION:45,EXIT:10,BACK:5,LAST5:5,   // 45 s d'attaque, 10 s pour sortir, 5 s après retour (art. 4)
  MAX_HEIGHT:1.50,                        // hauteur maxi de la balle (art. 6)
  FIRST_DIRECT:10,NEXT_DIRECT:5,          // 10e faute d'équipe, puis toutes les 5 (art. 23)
  BLUE:120,RED:240,                       // infériorité 2 / 4 min (art. 31)
  WALL:3,                                 // distance réglementaire 3 m (art. 27)
  EXEC:5,SHOOTOUT:5};
export const DIFF={                       // niveaux de difficulté
  debutant:  {n:'Débutant',  react:.42,think:.34,err:2.3,press:.40,poke:.45,gk:.72,speed:.88,read:.35,help:1},
  amateur:   {n:'Amateur',   react:.32,think:.27,err:1.55,press:.6,poke:.65,gk:.90,speed:.94,read:.55,help:.6},
  pro:       {n:'Professionnel',react:.24,think:.20,err:1.0,press:.85,poke:.85,gk:1.0,speed:.99,read:.75,help:.25},
  mondial:   {n:'Classe mondiale',react:.17,think:.15,err:.78,press:1.0,poke:1.0,gk:1.07,speed:1.03,read:.9},
  legende:   {n:'Légende',   react:.11,think:.11,err:.6,press:1.15,poke:1.2,gk:1.13,speed:1.06,read:1}};
export const clamp=(x,a,b)=>x<a?a:x>b?b:x, lerp=(a,b,t)=>a+(b-a)*t, hyp=Math.hypot;
export const wrap=a=>{while(a>Math.PI)a-=2*Math.PI;while(a<-Math.PI)a+=2*Math.PI;return a};
export function rng(seed){let s=seed>>>0||1;return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
