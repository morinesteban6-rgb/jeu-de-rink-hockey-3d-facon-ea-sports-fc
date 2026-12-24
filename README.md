# HC 27

Simulation 3D de rink hockey (patins quad), pour iPhone, Android et navigateur.

| Besoin | Commande |
|---|---|
| Jouer sur ordinateur | `npm start`, puis http://localhost:8080/game/ |
| Tests (règles, carrières, ateliers) | `npm test` |
| Préparer iOS et Android | `npm run mobile` (Node 24 ou plus) |
| Ouvrir le projet Android / iOS | `npm run android` / `npm run ios` (Mac avec Xcode) |
| Refabriquer les modèles Blender | voir `docs/BLENDER.md` |

- `blender/` : scripts Python qui produisent tous les modèles et animations
- `game/src/sim/` : règles, physique, IA (sans aucune dépendance graphique)
- `game/src/render/` : affichage ; `audio/`, `ui/`, `modes/`, `core/`, `data/`
- `mobile/` : lien avec le téléphone ; `android/`, `ios/` : projets natifs
- `docs/` : architecture, choix du moteur, publication ; `store/` : captures et textes

## Crédits

- Corps et visages : MakeHuman / MPFB (CC0)
- Voix : inventées avec Qwen3-TTS (Apache 2.0), sans imiter personne ; crosse et balle : enregistrements de l’auteur du jeu
- Affichage : three.js (MIT) ; polices Barlow et Barlow Condensed (SIL OFL 1.1)
- 24 clubs français, 12 grands clubs européens et leurs joueurs réels, réserve, logos (feuilles de match publiques, `game/src/data/france.js` et `europe.js`) ; 90 autres clubs d’Espagne, du Portugal et d’Italie, 1re et 2e divisions (`abroad.js`), en match rapide et en équipe de rêve ; le reste est fictif. `REEL=false` remet tout en fictif, à utiliser pour les stores tant qu'il n'y a pas d'accord des clubs et des joueurs. Projet sans lien avec Electronic Arts.
