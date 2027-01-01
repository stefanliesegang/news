# KI-News

`build_site.py` baut aus `news/*.md` die komplette Website nach `_site/` (Startseite mit Themenradar, Tagesseiten, Vorschaubilder, Sitemap, RSS). Beim Push nach `main` läuft das automatisch.

- **Neue Ausgabe:** Datei mit Datum im Namen unter `news/` ablegen.
- **Schlagzeile (optional):** als `# Überschrift` in die Tagesdatei schreiben (oder in `headlines.json`). Steht dort nur „KI-News - Datum“, wird sie aus den Themen des Tages gebildet.
- **Themen im Radar:** Liste `TOPICS` in `build_site.py`.
- **Lokal testen:** `pip install markdown pillow && python build_site.py`

`generate_index.py` und `index.md` werden nicht mehr verwendet.
