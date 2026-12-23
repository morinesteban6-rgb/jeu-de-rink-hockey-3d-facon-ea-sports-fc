import {App} from './core/app.js';
const app=window.app=new App();app.boot().catch(e=>{console.error(e);const m=document.getElementById('bootmsg');if(m)m.hidden=false,m.textContent='Le jeu n’a pas pu démarrer : '+e.message+'. Rechargez la page ; si cela persiste, vérifiez que l’accélération graphique WebGL est active.'});
