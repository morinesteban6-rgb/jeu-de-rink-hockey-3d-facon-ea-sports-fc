# Architecture et choix du moteur

| Critère | Unreal Engine 5 | Unity | Three.js + Capacitor (retenu) |
|---|---|---|---|
| Rendu maximal | Le meilleur | Très bon | Bon |
| Fabrication dans cet environnement (sans carte graphique, éditeur ni licence) | Impossible | Impossible | Possible et testable |
| Poids sur téléphone | Souvent plusieurs centaines de Mo | Quelques dizaines de Mo ou plus | Environ 14 Mo de contenu |
| iOS et Android | Oui | Oui | Oui |

UE5 donnerait une image plus proche d'un jeu de console. Pour y passer plus tard : les modèles sont en glTF, importables dans UE5 et Unity ; `game/src/sim/` ne dépend d'aucun moteur et se traduit fichier par fichier ; les tests servent de référence.

## Déroulement d'une image
1. `core/input.js` lit clavier, manette ou tactile ; `core/control.js` le traduit en intentions.
2. `sim/match.js` avance à pas fixe (joueurs, balle, IA, arbitrage) et émet des événements.
3. `core/session.js` relie ces événements au son, à l'affichage du score et à la réalisation.
4. `render/matchview.js` anime les personnages ; `render/director.js` choisit la caméra.

Les carrières et tournois (`modes/`) ne connaissent que des données : ils se testent sans affichage.
Sauvegardes (`core/store.js`) : navigateur, stockage natif sur téléphone, code à copier.
