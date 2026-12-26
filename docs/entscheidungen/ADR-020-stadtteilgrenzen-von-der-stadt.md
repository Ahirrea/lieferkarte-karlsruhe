# ADR-020: Stadtteilgrenzen kommen von der Stadt Karlsruhe, nicht aus OpenStreetMap

**Status:** akzeptiert
**Datum:** 2026-12-26

Ersetzt [ADR-019](./ADR-019-ortsgrenzen-als-datei-im-repo.md). Dessen Aufbau
(Datei im Repo, Zuordnung in `export.py`) gilt weiter und steht unten noch einmal
vollständig; geändert ist die Quelle der Stadtteile.

## Kontext

ADR-019 wollte alle Grenzen aus OpenStreetMap laden und ließ die Herkunft der
Karlsruher Linien offen. Die Prüfung ergab: Die OSM-Relationen der 27 Stadtteile
nennen seit dem 2009-01-03 eine private Datei als Quelle
(`http://www.nobbi.com/download/Karlsruhe%20Stadtteile.kmz`). Eine Erlaubnis dafür
war nicht zu finden: nicht in den OSM-Changesets, nicht im OSM-Wiki, und die Seite
selbst war nicht erreichbar.

Die Stadt Karlsruhe veröffentlicht die Grenzen im Transparenzportal als Datensatz
[„Stadtteile Stadt Karlsruhe“](https://transparenz.karlsruhe.de/dataset/stadtteile)
(Liegenschaftsamt) unter **CC0**. Die Lizenz ist über die Schnittstelle des Portals
bestätigt. ADR-019 hatte diese Quelle verworfen, weil die Lizenz unbestätigt war
und die Nachbarorte fehlen; der erste Grund ist entfallen.

## Entscheidung

1. **Stadtteile:** Stadt Karlsruhe, CC0. **Nachbargemeinden und Ortsmitten:**
   OpenStreetMap, ODbL.
2. Beides lädt `tools/hole_grenzen.py` **von Hand** nach
   `data/ortsgrenzen.geojson`. Der Wochenscan fragt keine Grenzen ab.
3. `export.py` rechnet die Zuordnung bei jedem Lauf aus Koordinaten und Datei. Es
   gibt keine DB-Spalte und keinen Eintrag in `changes`.
4. Fehlt die Datei oder ist sie unlesbar, läuft der Export ohne Orte weiter.
5. Der Browser bekommt nur Ortsnamen und Mittelpunkte, keine Flächen.

## Begründung

- CC0 erlaubt die Weitergabe in einem öffentlichen Repo ohne Bedingung. Bei der
  privaten Datei wäre sie eine Vermutung gewesen
  ([ADR-001](./ADR-001-openstreetmap-statt-google-places.md)).
- Es sind die amtlichen Grenzen. Für die Zuordnung macht der Wechsel kaum einen
  Unterschied: 2 von 888 Restaurants landen anders als mit den OSM-Linien.
- Datei statt Wochenabfrage: Grenzen ändern sich selten, und eine kaputte Grenze
  fällt im Diff auf statt sonntags im Lauf.

## Verworfene Alternativen

- **OSM-Grenzen trotzdem nehmen:** Sie stehen dort unter der ODbL, aber die
  Herkunft ist ungeklärt.
- **Zuordnung nach PLZ:** 217 Restaurants haben keine Adresse, und 76131 verteilt
  sich auf acht Stadtteile.
- **Grenzen in der Scan-Abfrage** und **Abfrage aus dem Browser:** wie in ADR-019.

## Konsequenzen

- Die Datei als Ganzes steht unter der ODbL, weil OSM-Daten darin stecken; ihr
  Kopf nennt beide Quellen.
- Karlsruher Stadtteilgrenzen dürfen nicht aus OSM nachgeladen werden, solange die
  Herkunft dort ungeklärt ist.
- Das geladene GeoJSON hat den Stand 2023-03-08. Laut einem Suchtreffer ist das
  Shapefile desselben Datensatzes vom 14.04.2025; ob sich die Grenzen
  unterscheiden, ist nicht geprüft.
- Eine geänderte Grenze kommt erst an, wenn jemand das Werkzeug startet.
- Die Flächen zeigen, wo Restaurants liegen, und nie ein Liefergebiet.
