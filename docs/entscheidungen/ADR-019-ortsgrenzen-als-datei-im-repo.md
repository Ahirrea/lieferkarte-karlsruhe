# ADR-019: Ortsgrenzen liegen als Datei im Repo, nicht im Wochenscan

**Status:** ersetzt durch [ADR-020](./ADR-020-stadtteilgrenzen-von-der-stadt.md)
**Datum:** 2026-12-22

## Kontext

[A-13](../anforderungen/A-13-stadtteil-als-startpunkt.md) braucht zu jedem
Restaurant den Stadtteil oder die Nachbargemeinde. Adressen reichen dafür nicht:
217 von 888 Restaurants haben keine, und eine Postleitzahl umfasst oft mehrere
Stadtteile. Nötig sind Flächen. Der Scan stellt bisher bewusst genau eine
Overpass-Anfrage.

## Entscheidung

1. Die Grenzen werden **einmalig von Hand** aus OpenStreetMap geladen und als
   `data/ortsgrenzen.geojson` eingecheckt. Der Wochenscan fragt sie nie ab.
2. **`export.py` rechnet die Zuordnung** bei jedem Lauf aus Koordinaten und Datei.
   Es gibt keine DB-Spalte und keinen Eintrag in `changes`.
3. Fehlt die Datei oder ist sie unlesbar, läuft der Export ohne Orte weiter.
4. Der Browser bekommt nur Ortsnamen und Mittelpunkte, keine Flächen.

## Begründung

- Stadtteilgrenzen ändern sich selten. Wöchentliches Laden machte die Anfrage
  größer und anfälliger, ohne dass jemand etwas davon hätte.
- Eine kaputte Grenze fällt beim Einchecken im Diff auf statt sonntags im Lauf.
- Ein berechneter Wert in der DB könnte veralten; so genügt nach einer neuen
  Grenzdatei ein Export.

**Verworfen:** Grenzen in der Scan-Abfrage (siehe oben) · Grenzen der Stadt
Karlsruhe (Lizenz des Datensatzes nicht bestätigt, und die Nachbarorte fehlten) ·
Zuordnung nach PLZ (zu grob) · Abfrage aus dem Browser (überträgt Nutzerdaten an
Dritte).

## Konsequenzen

- Eine geänderte Grenze kommt erst an, wenn jemand das Werkzeug von Hand startet.
- Die Datei steht unter der ODbL und trägt die Attribution
  ([ADR-001](./ADR-001-openstreetmap-statt-google-places.md)).
- **Offen, vor dem Einchecken zu klären:** die Herkunft der Karlsruher Grenzlinien
  in OSM. Laut einem Suchtreffer nennt mindestens eine Linie eine fremde Datei als
  Quelle.
- Die Datei beschreibt, wo Restaurants liegen. Sie darf nie als Liefergebiet
  dargestellt werden.
