// Entrée de l'application iOS/Android : relie le jeu aux fonctions du téléphone, puis lance le jeu.
import {Capacitor,SystemBars} from '@capacitor/core'; import {App} from '@capacitor/app'; import {Haptics,ImpactStyle} from '@capacitor/haptics'; import {Preferences} from '@capacitor/preferences'; import {NativePurchases,PURCHASE_TYPE} from '@capgo/native-purchases';
const K='rinkpro27:';
// iOS peut vider le stockage web : chaque sauvegarde est doublée dans le stockage natif puis restaurée au démarrage.
async function restore(){const{keys}=await Preferences.keys();for(const k of keys)if(k.startsWith(K)){const{value}=await Preferences.get({key:k});const l=localStorage.getItem(k);const at=s=>{try{return JSON.parse(s).at||0}catch{return -1}};if(value&&(!l||at(value)>at(l)))localStorage.setItem(k,value)}
  for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k.startsWith(K)&&!keys.includes(k))await Preferences.set({key:k,value:localStorage.getItem(k)})}}
window.native={mobile:true,
  haptic(p){Haptics.impact({style:p>.6?ImpactStyle.Heavy:p>.3?ImpactStyle.Medium:ImpactStyle.Light}).catch(()=>{})},
  save(k,v){this.saved=(v==null?Preferences.remove({key:k}):Preferences.set({key:k,value:v})).then(()=>true,e=>{console.error('sauvegarde native',e);return false})},
  // achats de pièces : rien n'est terminé automatiquement, le jeu crédite et enregistre d'abord, puis appelle finish()
  shop:{
    async start(cb){await NativePurchases.configure({autoFinishTransactions:false});await NativePurchases.addListener('transactionUpdated',cb);const{transactions}=await NativePurchases.getUnfinishedTransactions();for(const t of transactions)await cb(t)},
    async products(ids){const{isBillingSupported}=await NativePurchases.isBillingSupported();if(!isBillingSupported)return[];return(await NativePurchases.getProducts({productIdentifiers:ids,productType:PURCHASE_TYPE.INAPP})).products},
    buy:id=>NativePurchases.purchaseProduct({productIdentifier:id,productType:PURCHASE_TYPE.INAPP,quantity:1,isConsumable:false,autoAcknowledgePurchases:false}),
    finish:t=>Capacitor.getPlatform()==='android'?NativePurchases.consumePurchase({purchaseToken:t.purchaseToken||t.transactionId}):NativePurchases.finishTransaction({transactionId:t.transactionId})},
  exit(){App.exitApp()}};
const bars=()=>SystemBars.hide().catch(()=>{});bars();
App.addListener('backButton',()=>window.app?.nativeBack?.());
App.addListener('appStateChange',({isActive})=>{window.app?.active?.(isActive);if(isActive)bars()});
restore().catch(e=>console.error('restauration',e)).finally(()=>import('../game/src/main.js'));
