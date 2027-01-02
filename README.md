# Salong Solstråle

Exempelwebbplats med en påhittad salong, demo2.danielssongentry.se. Ren HTML, CSS och JavaScript utan byggsteg.
GitHub Pages publicerar `main` direkt, så arbeta i en gren.

- `script.js`: priser, tider, öppettider och frisyrväljaren. Ändra priser här **och** i `tjanster.html` och `index.html`.
- `film.js`: skrollfilmen på startsidan. Rutorna ligger i `film/` (d = dator, m = mobil).
- `boka.js`: bokningen. Visar bara tider som hinner bli klara före stängning. Inget skickas.
- `styles.css`: bakgrunden följer hårfärgen genom `data-nyans` på `<html>`.
- `verktyg/3d/`: skripten som skapade håret (Blender som Python-paket, `pip install bpy scipy scikit-image`).
  `har.py` är generatorn, `film.py` filmen, `bilder.py` alla 72 frisyrer, `prov.py` färgkartan och `koda.py` packar till sajten.
