# Modèles Blender

Blender 4.5 LTS, piloté en Python 3.11, sans interface (méthode utilisée et testée) :

    python3.11 -m venv venv && venv/bin/pip install "bpy==4.5.*" numpy pillow
    venv/bin/python blender/characters.py
    venv/bin/python blender/heads.py       # têtes, cheveux, mains, expressions ; après characters.py
    venv/bin/python blender/animations.py
    venv/bin/python blender/arena.py

Dans l'application Blender, `blender -b -P blender/characters.py` convient aussi si Pillow est installé dans son Python.
Les fichiers sont écrits dans `game/assets/` (glTF binaire). Lancez ensuite `npm test` et vérifiez visuellement avec `tests/view.html`.
Pour les voix : textes dans `tools/voice_lines.py`, fabrication avec `tools/voice.py` (mode d’emploi en tête du fichier).

Les vêtements sont drapés par `blender/tenues.py` (simulation de tissu), appelé par `characters.py`. `blender/compact.py` allège les modèles à la fin de chaque export.
Les maillots des 12 clubs de N1 Élite et la tenue d'arbitre sont dessinés par le code, dans `game/src/data/tenues.js` ; aucune photo n'est utilisée.
Les photos de peau, d'yeux et de cheveux de `blender/mh_data/peau` et `blender/mh_data/poil` viennent des ressources MakeHuman sous licence CC0 (paquet Ubuntu `makehuman-data` 1.1.1, voir `blender/mh_data/LICENSE-CC0.md`).
