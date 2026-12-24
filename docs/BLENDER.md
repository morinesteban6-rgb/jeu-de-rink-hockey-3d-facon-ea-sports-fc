# Modèles Blender

Blender 4.5 LTS, piloté en Python 3.11, sans interface (méthode utilisée et testée) :

    python3.11 -m venv venv && venv/bin/pip install "bpy==4.5.*" numpy pillow
    venv/bin/python blender/characters.py
    venv/bin/python blender/visage.py      # après characters.py, qui réécrit heads.json
    venv/bin/python blender/animations.py
    venv/bin/python blender/arena.py

Dans l'application Blender, `blender -b -P blender/characters.py` convient aussi si Pillow est installé dans son Python.
Les fichiers sont écrits dans `game/assets/` (glTF binaire). Lancez ensuite `npm test` et vérifiez visuellement avec `tests/view.html`.
Pour les voix : `python tools/voice.py MODELE_1.onnx MODELE_2.onnx`.
