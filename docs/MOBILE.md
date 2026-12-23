# Publier sur l'App Store et Google Play

Identifiant actuel : `fr.rinkpro.mobile`. **Il devient définitif à la première publication.** Pour le changer : `capacitor.config.json`, `android/app/build.gradle` (deux lignes), le dossier Java et Xcode (Signing).

## Google Play
1. Créer un compte Play Console (frais uniques).
2. Créer la clé de signature, à conserver précieusement hors du projet :
   `keytool -genkeypair -v -keystore rinkpro.jks -alias rinkpro -keyalg RSA -keysize 4096 -validity 10000`
3. Créer `android/keystore.properties` : `storeFile=../rinkpro.jks`, `storePassword=…`, `keyAlias=rinkpro`, `keyPassword=…`
4. `npm run mobile`, puis dans `android/` : `./gradlew bundleRelease`. Fichier à envoyer : `android/app/build/outputs/bundle/release/app-release.aab`.
5. Augmenter `versionCode` à chaque envoi.
6. Un compte personnel récent doit d'abord mener un test fermé avec des testeurs avant la production : la Play Console indique le nombre et la durée exigés.

## App Store
1. Compte Apple Developer (abonnement annuel) et Mac avec Xcode 26 ou plus.
2. `npm install && npm run ios`, choisir l'équipe dans Signing, tester sur un iPhone réel.
3. Product > Archive > Distribute App.

## À faire avant l'envoi
- [ ] Tester sur au moins un iPhone et deux Android (un modeste) : fluidité, chauffe, son, encoche.
- [ ] Vérifier que le nom « Rink Pro 27 » est libre (marques et stores).
- [ ] **Voix** : voir ci-dessous.
- [ ] Mettre en ligne la politique de confidentialité (`store/textes/confidentialite.md`) après avoir rempli le contact.
- [ ] Questionnaire d'âge : sport, contacts légers, aucune publicité, aucune donnée collectée. Paquets aléatoires gagnés uniquement en jouant, sans argent. **Quand la boutique sera activée**, déclarer les achats intégrés et les objets aléatoires payants : PEGI 16 par défaut depuis juin 2026.
- [ ] Boutique : voir ci-dessous.

### Retirer un club ou un joueur
`node tools/retirer.mjs club "Nom du club"` ou `joueur "Prénom Nom"` montre ce qui changerait ; ajouter `--ok` pour l'appliquer. Noms et logo sont remplacés par des inventés, les parties en cours sont corrigées à l'ouverture. Ensuite : tests, mise à jour en ligne et envoi aux stores. Adresse de contact affichée dans Options : `CONTACT` dans `game/src/data/retraits.js`.

### Boutique de pièces
**Masquée pour la première sortie.** Pour l'activer : `SHOP=true` dans `game/src/modes/dream.js`, `npm install @capgo/native-purchases@^9.0.1`, dans `mobile/main.js` importer `shop` depuis `./shop.js` et l'ajouter à `window.native`, puis `npm run mobile`. Les gains en jouant restent les mêmes.
Offres : `OFFERS` dans `game/src/modes/dream.js`. Paiement : `@capgo/native-purchases`, branché dans `mobile/main.js` (`native.shop`). Sur la page web, la boutique est un essai sans argent.
1. Apple : signer l'accord « Paid Apps », remplir banque et impôts. Google : créer le profil de paiement.
2. Créer quatre produits **consommables** (Apple) ou **ponctuels** (Google) avec exactement les identifiants de `OFFERS`, puis fixer les prix. Sur Google, un premier envoi en test interne est nécessaire avant que les produits répondent. Dans Xcode, ajouter la capacité « In-App Purchase ».
3. Tester avec un compte Sandbox (Apple) et un testeur de licence (Google) : achat, annulation, paiement en attente, coupure du jeu juste après le paiement (les pièces doivent arriver à la réouverture de l'Équipe de rêve).
4. Limites : les pièces sont comptées sur l'appareil, sans serveur. Un appareil trafiqué peut tricher, une désinstallation perd les pièces, un remboursement ne les retire pas. Un serveur avec comptes et vérification des reçus sera nécessaire avant tout jeu en ligne.
5. Paquets aléatoires payants : interdits ou limités dans certains pays (la Belgique notamment) ; vérifier avant d'y vendre.

### Voix : point juridique à régler
Les commentaires sont synthétisés avec des modèles issus de jeux de données CC BY-SA 4.0 (UPMC Pierre) et CC BY 4.0 (SIWIS). Ces licences autorisent l'usage commercial avec crédit (affiché dans Options), mais interdisent d'ajouter des protections techniques, ce que fait l'App Store. Leur portée sur une voix de synthèse est discutée. Solution sûre : enregistrer deux comédiens avec cession de droits. Le texte des 360 répliques est dans `tools/voice_lines.py` ; il suffit de remplacer les extraits de `voice.bin`.
