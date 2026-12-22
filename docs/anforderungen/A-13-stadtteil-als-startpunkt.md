# A-13 Stadtteil als Startpunkt

[← Anforderungen](./README.md) · [Prozess](../PROZESS.md)
· Status siehe [Übersicht](./README.md#übersicht)

**User Story:** Als jemand, der jetzt etwas liefern lassen will und seinen
Standort nicht freigeben möchte, möchte ich meinen Stadtteil oder Nachbarort
wählen, um zu sehen, welche liefernden Restaurants dort und in der Nähe liegen.

**Verfeinert am:** 2026-12-22 (`web/restaurants.json` vom 21.12.2026, letzter
Scan 20.12.2026, 888 Restaurants, davon 67 mit Lieferung)
**Bedient PRD:** §2 Zielnutzer:in, §5 Kernschleife Schritt 2, §6
**Eingeschränkt durch:** [ADR-001](../entscheidungen/ADR-001-openstreetmap-statt-google-places.md),
[ADR-003](../entscheidungen/ADR-003-scan-darf-db-nie-leeren.md),
[ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md),
[ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md),
[ADR-011](../entscheidungen/ADR-011-pins-wieder-einheitlich.md),
[ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md),
[ADR-019](../entscheidungen/ADR-019-ortsgrenzen-als-datei-im-repo.md)

## Ausgangstext

> **Stadtteile statt Freitext.** Die Suche vergleicht nur Text (Backlog F5:
> „Durlach" findet 9 Restaurants an der Durlacher Allee, aber nur 2 der 47 mit
> PLZ 76227; 217 haben keine Adresse). Stadtteile aus den OSM-Grenzen einmal pro
> Scan zuordnen (Punkt in Fläche in der Pipeline, keine Abfrage zur Laufzeit),
> dann lassen sich „Durlach" oder „Südstadt" suchen und filtern. Braucht ein
> neues Feld und eine Antwort auf die Regel „eine Overpass-Anfrage pro Scan":
> Grenzen in dieselbe Abfrage oder einmalig als Datei ins Repo. Issue #3 „[A5]
> Stadtteil-Filter" wurde am 2026-07-25 geschlossen, am Tag des Umzugs nach
> `docs/`, und taucht dort nirgends auf.

**Nachgemessen am 2026-12-22:** 11 Treffer für „Durlach“ ohne Filter, 9 davon an
der Durlacher Allee, 2 der 47 mit PLZ 76227, 217 ohne Adresse: stimmt. Mit dem
Standardfilter (Dienstag 19 Uhr) bleiben **2 Treffer, beide an der Durlacher
Allee und keiner in Durlach**. Zwei Annahmen haben sich geändert: Gefiltert wird
nicht (Entscheidung 1), und die Datenbank braucht kein neues Feld (Entscheidung 4).

## Messung

> **⚠️ Alle Zahlen je Stadtteil sind eine Näherung.** Overpass, OSM-API und das
> Karlsruher Transparenzportal waren in der Web-Session gesperrt. Zugeordnet
> wurde nach dem nächsten Ortsnamen auf den OSM-Kacheln, eingeschränkt durch die
> PLZ, wo eine Adresse vorliegt. Ohne diese Einschränkung passte der nächste Name
> bei 610 von 643 Restaurants zur PLZ (selbst angelegte Zuordnung PLZ → Stadtteil).
> **Vor dem Bauen mit den echten Grenzen neu rechnen.**

„Liefert jetzt“, alle Halbstunden 11:00–21:30 einer Woche (154 Zeitpunkte):

| | Näherung |
|---|---|
| Karlsruhe / Nachbarorte | 643 / 245 Restaurants, davon 50 / 17 mit Lieferung |
| Stadtteile mit mindestens einem Restaurant | 26 (keins in Hohenwettersbach) |
| davon ohne einen einzigen Lieferanten | **11**: Daxlanden, Grünwettersbach, Hagsfeld, Knielingen, Nordstadt, Nordweststadt, Oberreut, Palmbach, Rüppurr, Stupferich, Wolfartsweier |
| zeitweise leer | Beiertheim-Bulach 51 %, Grötzingen 45 %, Weiherfeld-Dammerstock 40 %, Neureut 21 %, Südweststadt 18 %, Oststadt 10 % |
| Durlach | 55 Restaurants, 2 mit Lieferung; die heutige Suche findet 2 der 55 |

Ein harter Stadtteil-Filter wäre mit dem Standardfilter also in 11 von 26
Stadtteilen **immer** leer.

**Umkreis:** Ab der angenäherten Ortsmitte liefert in Palmbach zu keinem der 154
Zeitpunkte jemand in 5 km, in Waldbronn zu 61 %, in Eggenstein-Leopoldshafen zu
40 % der Zeitpunkte nicht. Die 5-km-Grenze aus A-12 taugt hier nicht; genannt
wird immer der nächste Treffer.

**Layout des Entwurfs** (echtes Leaflet):

| Breite × Höhe | „oder Stadtteil wählen“ | Ergebniskarte mit langem Namen | Attribution und Knöpfe frei |
|---|---|---|---|
| 320 × 640 | 296 × 44 | 296 × 223 (34 % der Karte) | ja |
| 360 × 740 | 336 × 44 | 336 × 205 (27 %) | ja |
| 390 × 844 | 366 × 44 | 366 × 205 (24 %) | ja |
| 641 × 800 | 321 × 44 | 360 × 153 (25 %) | ja |
| 1280 × 800 | 321 × 44 | 432 × 133 (9 %) | ja |

## Andockpunkte im Code

- **`export.py`, `export()`**: ordnet zu; `lat`/`lng` stehen für jedes Restaurant
  bereit. Fehlt: Punkt-in-Fläche (Standardbibliothek genügt).
- **`web/index.html`, aus A-12 wiederverwendbar:** `meinOrt`/`listeAbOrt` (Bezugspunkt
  der Liste), `trefferAbOrt()`, `ausschnitt()`, `naheZeigen()`/`#nahe`,
  `ortungFehler()`, `knopfGross()`/`knopfKlein()`, `SHEETS`/`openSheet()`.
- **`filterLage()`, `matchesSearch()`, `nonDefaultFilters()`, `readUrlState()`,
  `writeUrlState()`**: müssen den gewählten Ort vom Suchtext unterscheiden.
- **`measureChrome()`**: `--gross-h` muss beide Knöpfe messen, sonst verdeckt der
  zweite den Zoom (im Entwurf passiert).
- `scanner.py` und die DB bleiben unberührt.

## Spannung zu Nicht-Zielen — und Auflösung

1. **Eine Overpass-Anfrage pro Scan.** Bleibt: Die Grenzen kommen einmalig als
   Datei ins Repo ([ADR-019](../entscheidungen/ADR-019-ortsgrenzen-als-datei-im-repo.md)).
2. **Kein Lieferversprechen.** Ein Stadtteil sagt, wo das Restaurant **liegt**.
   Alle Texte sagen „**aus** Durlach“, nie „in Durlach liefert …“ – das läse sich
   als Liefergebiet.
3. **Keine Speicherung.** Der Ort steht nur in der URL (`?ort=durlach`). Das ist
   eine Wahl, kein Standort; die GPS-Position bleibt weiter aus jeder URL heraus.
4. **Standardfilter, Pins, Bedienzeile, eine Filterauswertung.** Alle
   unverändert: Der Ort filtert nicht, `passt()` bekommt keine neue Bedingung.
5. **Nur lizenzierte Daten (ADR-001).** Offene Prüfung, siehe Schritt 1.

## Entscheidungen (mit Begründung)

Entschieden von der Produktverantwortung am 2026-12-22 anhand von Screenshots:

1. **Variante C: Der Stadtteil ist ein Startpunkt, kein Filter.** Die Karte
   springt hin, Nachbarn bleiben sichtbar, die Liste zählt ab dort. *Verworfen:*
   **A Suche filtert auf den Stadtteil** und **B Auswahl im Filter-Sheet**: beide
   mit „Liefert jetzt“ in 11 von 26 Stadtteilen immer leer (Näherung), B zudem erst
   nach Scrollen erreichbar.
2. **Grenzen einmalig als Datei im Repo.** *Verworfen:* bei jedem Scan mitladen
   (größere, anfälligere Anfrage für Daten, die sich kaum ändern).
3. **Nachbarorte sind mit auswählbar**, jeweils als ganze Gemeinde. Dort liegen
   245 der 888 Restaurants (Näherung).

In der Ausarbeitung festgelegt, **nicht einzeln vorgelegt**:

4. **Keine DB-Spalte.** Der Ort folgt aus Koordinaten und Grenzdatei; `export.py`
   rechnet ihn jedes Mal neu. Keine Migration, kein Eintrag in `changes`.
5. **Bezugspunkt ist der Ortsname-Punkt aus OSM (`place=*`)**, nicht der
   Flächenschwerpunkt: Der läge bei Orten mit viel Wald neben der Bebauung.
6. **Der gewählte Ort gilt, bis man ihn löscht**, einen anderen wählt oder 📍
   antippt. Anders als bei A-12 hebt Verschieben der Karte ihn nicht auf, weil er
   sichtbar im Suchfeld steht.
7. **Grenzen werden nicht auf der Karte gezeichnet.** Eine Linie sähe nach
   Liefergebiet aus.
8. **Alle 27 Stadtteile sind wählbar**, auch ohne Restaurant: Dort wohnt trotzdem
   jemand. Nachbarorte nur mit mindestens einem Restaurant.

## Umfang / Nicht-Umfang

- **Rein:** Grenzdatei und Werkzeug, Zuordnung im Export, Knopf „oder Stadtteil
  wählen“, Auswahl-Sheet, Vorschläge im Suchfeld, Ergebniskarte, Ausweg bei
  abgelehntem Standort, URL-Parameter, beide Layout-Pfade.
- **Raus:** Filtern nach Stadtteil, Grenzlinien, Liefergebiete, Adresseingabe und
  Geocoding, Ortsteile der Nachbargemeinden, Stadtteil in Popup oder Listenzeile,
  Merken des Stadtteils.

## Spezifikation

### Daten

- **`data/ortsgrenzen.geojson`**: je Ort Name, Gruppe (`karlsruhe`/`nachbarort`),
  OSM-Relation, Mittelpunkt, Fläche; im Kopf Abrufdatum, `attribution`, Lizenz ODbL.
- **`tools/hole_grenzen.py`**: lädt sie von Hand über Overpass, läuft **nie** im
  Wochenscan. Welche `admin_level` Karlsruhe benutzt (9 und/oder 10), klärt der
  erste Abruf; der Wert ist nicht belegt. Das Werkzeug bricht ab und lässt die alte
  Datei stehen, wenn einer der 27 Stadtteile fehlt oder eine Fläche nicht schließt.
- **`export.py`** ergänzt je Restaurant `ort` (Schlüssel oder `null`) und oben
  `orte`: `[{key, name, gruppe, lat, lng}]`. Fehlt die Datei oder ist sie kaputt:
  `ort: null`, `orte: []`, Warnung, Exit-Code 0 – der Wochenlauf darf daran nicht
  scheitern. Die Abdeckungszeile nennt nur Anzahlen.

### Wege zum Stadtteil

1. **Beim Öffnen:** unter dem großen 📍 ein zweiter Knopf „oder Stadtteil wählen“
   (≥ 44 px). Er erscheint und verschwindet zusammen mit dem großen Knopf.
2. **Suchfeld:** ab zwei Buchstaben bis zu vier passende Orte, darunter immer
   „„Durl“ in Name oder Straße – N Treffer“. So bleibt die Durlacher Allee
   findbar. Ohne passenden Ort keine Vorschläge.
3. **Standort abgelehnt oder nicht gefunden:** Die Meldung aus A-12 bekommt den
   Knopf „📍 Stadtteil wählen“ statt „Liste öffnen“.

Fehlen `orte` (älteres JSON), gibt es keinen dieser Wege; alles andere läuft wie heute.

### Auswahl-Sheet „Wo bist du?“

Vierter Nutzer von `SHEETS`. Zwei Gruppen, „Karlsruhe“ und „Nachbarorte“,
alphabetisch, zweispaltig, Zeilen ≥ 44 px. Rechts die Zahl der jetzt
Liefernden, „–“ bei null; für Screenreader ausgeschrieben („Durlach, 2 liefern
jetzt“). Auf dem Desktop ein Kasten über den Kartenknöpfen.

### Nach der Wahl

- Suchfeld zeigt den Namen mit ✕; er wirkt **nicht** als Suchtext. Der
  Filter-Knopf wird davon nicht rot.
- Ausschnitt: Ortsmitte und die drei nächsten Treffer, wie A-12.
- Liste sortiert ab Ortsmitte. Weiterschreiben im Feld oder ✕ hebt die Wahl auf.
- 📍 ersetzt die Wahl. Der Standort-Punkt erscheint **nur** bei echter Ortung.

| Fall | Überschrift | Text |
|---|---|---|
| Treffer im Ort | „2 Restaurants aus Durlach liefern jetzt“ (Einzahl: „1 Restaurant aus Grötzingen liefert jetzt“) | „Am nächsten außerhalb: **Visconti …** (Rintheim), 2,3 km.“ |
| Keiner im Ort | „Kein Restaurant aus Knielingen liefert gerade“ | „Am nächsten: **Art of Pizza** (Grünwinkel), 1,8 km.“ |
| Andere Filter | „12 Treffer aus Durlach“ / „Kein Treffer aus Durlach“ | wie oben |
| Niemand liefert (nachts) | keine Ergebniskarte | Leerzustand aus A-11; die Karte springt trotzdem hin |

- Immer klein darunter: „Der Stadtteil sagt, wo das Restaurant liegt. Ob bis zu
  dir geliefert wird, weiß nur das Restaurant.“ Bei Nachbarorten „Der Ort sagt …“.
- „aus **der** Südstadt“, aber „aus Durlach“: der Artikel ist eine Angabe je Ort,
  keine Regel über die Wortendung (`Nordstadt`, aber `Innenstadt-West`).
- Bei Filterwechsel neu gerechnet. Kein Treffer außerhalb: Zeile entfällt.

### URL

`?ort=durlach`; ohne Wahl kein Parameter. Unbekannter Schlüssel: ignorieren. Mit
`ort` und `q` zugleich gewinnt `ort`. `nearby=1` und `ort` zugleich: Der Ort gilt,
bis die Ortung gelingt.

### Randfälle

| Fall | Verhalten |
|---|---|
| Restaurant außerhalb aller Flächen | `ort: null`; auf Karte und Liste unverändert, in Texten ohne Ort in Klammern |
| Punkt genau auf einer Grenze | genau ein Ort, bei gleichen Daten immer derselbe |
| Exklaven, Löcher (MultiPolygon) | werden berücksichtigt |
| Langer Name (Eggenstein-Leopoldshafen) | bricht um; im Suchfeld gekürzt |
| Offline | funktioniert mit gespeicherten Daten |

### Platzhalter im Suchfeld

„Name oder Ort“ braucht 100 px; frei sind im Entwurf 106 px bei 390 und nur 76 px
bei 360 px Breite. Passt er bei 360 px nicht ganz, wird es „Suchen …“; das `aria-label`
nennt immer Name, Straße und Stadtteil. Damit ist auch Backlog F5 erledigt.

### Barrierefreiheit

- Vorschläge als Combobox (`role="listbox"`, Pfeiltasten, Enter, Escape).
- Nach der Wahl Fokus auf die Überschrift der Ergebniskarte, beim Schließen zurück
  auf den Auslöser.

### Testplan

1. **Pipeline (`unittest`):** Punkt in Fläche, Loch, Exklave, Grenzpunkt, außerhalb;
   fehlende und kaputte Grenzdatei; `orte` im JSON. Grenzdatei: 27 Stadtteile,
   Attribution, jeder Mittelpunkt in seiner Fläche.
2. **Plausibilität:** echte Zuordnung gegen die PLZ aller Restaurants mit Adresse;
   jede Abweichung ansehen.
3. **Browser, echtes Leaflet**, 320 bis 1280 px, laufende verschobene Uhr: alle drei
   Wege, jede Textzeile, URL, ✕, 📍 nach Wahl, nachts, Überdeckung per
   `elementFromPoint`.
4. **Texte:** nirgends „in ⟨Ort⟩ liefert“. Speicher und Cookies bleiben leer.
5. Screenshots mit **echten** Grenzen an die Produktverantwortung vor der Doku.

### Doku-Auswirkungen

`README.md`, `docs/TECHNICAL.md` (Export, URL-Parameter), `docs/UMGESETZT.md`,
`docs/BACKLOG.md` (F5), `DATENSCHUTZ.md`/`web/datenschutz.html` (Ort in der URL),
`CLAUDE.md`, ADR-019 auf `akzeptiert`, `CACHE_VERSION`.

## Definition of Done

- [ ] Herkunft und Lizenz der Grenzlinien geprüft und in ADR-019 festgehalten.
- [ ] Messung mit echten Grenzen wiederholt, Näherungswerte oben ersetzt.
- [ ] Alle drei Wege führen in beiden Layout-Pfaden zum selben Ergebnis.
- [ ] „Durlach“ zeigt Restaurants, die in Durlach liegen; die Durlacher Allee
      bleibt über „in Name oder Straße“ findbar.
- [ ] Alle Fälle der Texttabelle; kein Text verspricht eine Lieferung in den Ort.
- [ ] `FILTER_DEFAULTS`, Pins, `passt()` und Bedienzeile (drei Elemente) unverändert.
- [ ] Weiter eine Overpass-Anfrage pro Scan; fehlende Grenzdatei bricht nichts ab.
- [ ] Nichts gespeichert; nur der gewählte Ort steht in der URL, nie die Position.
- [ ] Attribution bei allen Testbreiten frei, Platzhalter ab 360 px ganz sichtbar.
- [ ] Tests grün, `CACHE_VERSION` erhöht, Screenshots bestätigt.

## Umsetzungsschritte

1. **Voraussetzung:** Zugriff auf `overpass-api.de` freigeben (Netzwerkeinstellungen
   der Umgebung) oder `tools/hole_grenzen.py` lokal laufen lassen. Dann die Herkunft
   prüfen: Laut einem Suchtreffer nennt eine Karlsruher Grenzlinie
   ([way 4303949](https://www.openstreetmap.org/way/4303949)) als `source` eine
   fremde KMZ-Datei (nobbi.com). Nicht selbst nachgesehen. Lässt sich das nicht
   klären: anhalten und vorlegen.
2. Grenzdatei, Zuordnung im Export, Tests; Messung wiederholen.
3. Ortswahl samt Ergebniskarte und URL, danach Sheet, Vorschläge, Ausweg.
4. Testplan, Screenshots, dann Doku und `CACHE_VERSION`.
