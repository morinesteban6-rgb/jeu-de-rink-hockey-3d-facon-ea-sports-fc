# Teaser (30 s)
Scripts de travail, chemins à adapter (dossier de travail, `GLTFExporter.js` de three à servir sous `/tz/exporters/`).
1. `export2.cjs` : exporte les joueurs animés du jeu en GLB pour Blender. `all.sh` + `scene.py` : plans Blender (Cycles).
2. `srv.cjs`, `play.cjs`, `noms.cjs`, `film.cjs` (`lib.js`, `plans.json`) : jouent un vrai match et refilment les actions choisies.
3. `mur.py` (logos), `music.py` (musique et bruitages synthétisés), `montage.py` / `montage_v.py` (horizontal, vertical), puis ffmpeg.
