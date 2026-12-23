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
- [ ] Questionnaire d'âge : sport, contacts légers, aucun achat, aucune publicité, aucune donnée collectée.

### Voix : point juridique à régler
Les commentaires sont synthétisés avec des modèles issus de jeux de données CC BY-SA 4.0 (UPMC Pierre) et CC BY 4.0 (SIWIS). Ces licences autorisent l'usage commercial avec crédit (affiché dans Options), mais interdisent d'ajouter des protections techniques, ce que fait l'App Store. Leur portée sur une voix de synthèse est discutée. Solution sûre : enregistrer deux comédiens avec cession de droits. Le texte des 360 répliques est dans `tools/voice_lines.py` ; il suffit de remplacer les extraits de `voice.bin`.
