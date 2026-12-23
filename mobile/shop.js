// Paiement Apple/Google de la boutique de pièces. Pas utilisé tant que SHOP vaut false (game/src/modes/dream.js) : voir « Boutique de pièces » dans docs/MOBILE.md.
// Rien n'est terminé automatiquement : le jeu crédite et enregistre d'abord, puis appelle finish().
import {Capacitor} from '@capacitor/core'; import {NativePurchases,PURCHASE_TYPE} from '@capgo/native-purchases';
export const shop={
    async start(cb){await NativePurchases.configure({autoFinishTransactions:false});await NativePurchases.addListener('transactionUpdated',cb);const{transactions}=await NativePurchases.getUnfinishedTransactions();for(const t of transactions)await cb(t)},
    async products(ids){const{isBillingSupported}=await NativePurchases.isBillingSupported();if(!isBillingSupported)return[];return(await NativePurchases.getProducts({productIdentifiers:ids,productType:PURCHASE_TYPE.INAPP})).products},
    buy:id=>NativePurchases.purchaseProduct({productIdentifier:id,productType:PURCHASE_TYPE.INAPP,quantity:1,isConsumable:false,autoAcknowledgePurchases:false}),
    finish:t=>Capacitor.getPlatform()==='android'?NativePurchases.consumePurchase({purchaseToken:t.purchaseToken||t.transactionId}):NativePurchases.finishTransaction({transactionId:t.transactionId})};
