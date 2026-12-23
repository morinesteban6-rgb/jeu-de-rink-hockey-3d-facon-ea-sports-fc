# Vidéo de gameplay
Un pilote joue un vrai match avec les commandes tactiles ; tout est rejoué à l'identique (même numéro = même match).
Servir la racine du projet sur le port 8099, puis dans ce dossier :
1. `node gp.cjs scan 44` : joue le match sans image et note les actions et les bruitages.
2. `sh tourne.sh` : filme les passages choisis (positions en 60e de seconde).
3. `node son.cjs 44 f1:0:420 …` : fabrique le son de chaque passage.
4. `python3 monte.py sortie.mp4` : assemble (logo final pris dans les images du trailer, `../tz`).
