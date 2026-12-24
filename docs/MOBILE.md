# Publier sur l'App Store et Google Play

Identifiant actuel : `fr.hc27.mobile`. **Il devient définitif à la première publication.** Pour le changer : `capacitor.config.json`, `android/app/build.gradle` (deux lignes), le dossier Java et Xcode (Signing).

## Google Play
1. Créer un compte Play Console (frais uniques).
2. Créer la clé de signature, à conserver précieusement hors du projet :
   `keytool -genkeypair -v -keystore hc27.jks -alias hc27 -keyalg RSA -keysize 4096 -validity 10000`
3. Créer `android/keystore.properties` : `storeFile=../hc27.jks`, `storePassword=…`, `keyAlias=hc27`, `keyPassword=…`
4. `npm run mobile`, puis dans `android/` : `./gradlew bundleRelease`. Fichier à envoyer : `android/app/build/outputs/bundle/release/app-release.aab`.
5. Augmenter `versionCode` à chaque envoi.
6. Un compte personnel récent doit d'abord mener un test fermé avec des testeurs avant la production : la Play Console indique le nombre et la durée exigés.

## App Store
1. Compte Apple Developer (abonnement annuel) et Mac avec Xcode 26 ou plus.
2. `npm install && npm run ios`, choisir l'équipe dans Signing, tester sur un iPhone réel.
3. Product > Archive > Distribute App.

## À faire avant l'envoi
- [ ] Tester sur au moins un iPhone et deux Android (un modeste) : fluidité, chauffe, son, encoche.
- [ ] Vérifier que les noms « HC 27 » et « Ultimate Pro » sont libres (marques et stores).
- [ ] **Voix** : voir ci-dessous.
- [ ] Mettre en ligne la politique de confidentialité (`store/textes/confidentialite.md`) après avoir rempli le contact.
- [ ] Questionnaire d'âge : sport, contacts légers, aucune publicité, aucune donnée collectée, achats intégrés et objets aléatoires payants (PEGI 16 par défaut depuis juin 2026).
- [ ] Boutique : voir ci-dessous.

### Retirer un club ou un joueur
`node tools/retirer.mjs club "Nom du club"` ou `joueur "Prénom Nom"` montre ce qui changerait ; ajouter `--ok` pour l'appliquer. Noms et logo sont remplacés par des inventés, les parties en cours sont corrigées à l'ouverture. Ensuite : tests, mise à jour en ligne et envoi aux stores. Adresse de contact affichée dans Options : `CONTACT` dans `game/src/data/retraits.js`.

### Boutique de jetons
**Active** (`SHOP=true` dans `game/src/modes/dream.js`). `SHOP=false` la masque sans toucher au reste : tout demeure gagnable en jouant. Deux monnaies : les **pièces** se gagnent, les **jetons** s'achètent (et se gagnent un peu). Le marché n'accepte que les pièces.
Offres : `OFFERS` dans `game/src/modes/dream.js`. Paiement : `@capgo/native-purchases`, dans `mobile/shop.js`, piloté par `game/src/ui/jetons.js`. Sur la page web, la boutique est un essai sans argent, annoncé comme tel.
1. Apple : signer l'accord « Paid Apps », remplir banque et impôts. Google : créer le profil de paiement.
2. Créer cinq produits **consommables** (Apple) ou **ponctuels** (Google) avec exactement ces identifiants, puis fixer les prix. Sur Google, un premier envoi en test interne est nécessaire avant que les produits répondent. Dans Xcode, ajouter la capacité « In-App Purchase ».

| Identifiant | Jetons | Prix conseillé |
|---|---|---|
| `fr.hc27.jetons100` | 100 | 0,99 € |
| `fr.hc27.jetons530` | 530 | 4,99 € |
| `fr.hc27.jetons1150` | 1 150 | 9,99 € |
| `fr.hc27.jetons2400` | 2 400 | 19,99 € |
| `fr.hc27.jetons6500` | 6 500 | 49,99 € |

3. Tester avec un compte Sandbox (Apple) et un testeur de licence (Google) : achat, annulation, paiement en attente, coupure du jeu juste après le paiement (les jetons doivent arriver à la réouverture d'Ultimate Pro), remboursement (les jetons sont repris sur iPhone).
4. Déjà dans le jeu : chances exactes de chaque paquet avant l'achat, équivalent en euros des prix en jetons, confirmation avant chaque dépense de jetons, question d'âge ou d'accord parental au premier achat, plafond mensuel (50 € au départ).
5. Questionnaires d'âge des stores : déclarer les achats intégrés et les **objets aléatoires payants**.
6. Pays : en Belgique, les paquets au hasard payés en argent réel sont considérés comme un jeu de hasard interdit. Le jeu n'y vend pas de jetons (`CLOSED` dans `game/src/ui/jetons.js`, d'après le pays du compte du store). Vérifier les autres pays avant d'y ouvrir la vente (Pays-Bas, Brésil, Australie notamment).
7. Limites : pas de serveur. Les jetons sont comptés sur l'appareil : un appareil trafiqué peut tricher, une désinstallation les perd (sauf code de sauvegarde), et un remboursement Google ne les reprend pas. Les autres clubs du marché et du Week-end Champions sont tenus par le jeu. Un marché et un classement entre vrais joueurs demanderont un serveur avec comptes et vérification des reçus.

### Réglage de l'économie
Tout est dans `game/src/modes/` : prix et chances des paquets dans `cards.js` (`PACKS`), marché dans `market.js`, Week-end Champions, Draft, saison, défis et maillots dans `events.js`. Après un changement, lancer `node --test tests/dream.test.mjs` : il vérifie que les chances affichées sont les vraies et qu'aucun paquet ne rapporte plus que son prix.

### Voix : point juridique à régler
Les commentaires sont synthétisés avec des modèles issus de jeux de données CC BY-SA 4.0 (UPMC Pierre) et CC BY 4.0 (SIWIS). Ces licences autorisent l'usage commercial avec crédit (affiché dans Options), mais interdisent d'ajouter des protections techniques, ce que fait l'App Store. Leur portée sur une voix de synthèse est discutée. Solution sûre : enregistrer deux comédiens avec cession de droits. Le texte des 360 répliques est dans `tools/voice_lines.py` ; il suffit de remplacer les extraits de `voice.bin`.
