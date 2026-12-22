# A-7 Telefonnummer in die Pipeline

[← Anforderungen](./README.md) · [Prozess](../PROZESS.md)
· Status siehe [Übersicht](./README.md#übersicht)

**User Story:** Als Nutzerin möchte ich ein Restaurant direkt aus der Karte
anrufen können, um auch dort ohne Plattform zu bestellen, wo es keine Website
gibt oder das Telefon der schnellere Weg ist.

**Verfeinert am:** 2026-12-21 (Stand `main` b023e73, `web/restaurants.json` mit
dem Scan vom 20.12.2026, 888 Restaurants)
**Bedient PRD:** §3 Ziele (direkter Weg zum Restaurant), §5 Kernschleife Schritt 3
**Eingeschränkt durch:** [ADR-001](../entscheidungen/ADR-001-openstreetmap-statt-google-places.md),
[ADR-002](../entscheidungen/ADR-002-kein-backend-daten-im-repo.md),
[ADR-005](../entscheidungen/ADR-005-cuisine-nicht-protokollieren.md),
[ADR-006](../entscheidungen/ADR-006-pwa-network-first.md),
[ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)

## Ausgangstext (aus `backlog/IDEEN.md`, Idee 7)

> Die OSM-Tags `phone`/`contact:phone` kommen beim Scan kostenlos mit; eine
> Nummer im Popup wäre für „schnell bestellen" mindestens so nützlich wie die
> Website. Die Spalte existiert in `restaurants` noch nicht. Vor dem Bau: Abdeckung
> zählen und entscheiden, ob Änderungen protokolliert werden sollen (Vorsicht,
> siehe „Massen-Ereignisse" in
> [ADR-005](../entscheidungen/ADR-005-cuisine-nicht-protokollieren.md)).
>
> **Zusätzlich zu beachten:** `export.py` migriert die DB nicht. Nach dem Hinzufügen
> einer Spalte muss `init_db()` einmal gegen die committete `data/restaurants.db`
> laufen, sonst scheitert ein lokales `python3 export.py` an der fehlenden Spalte.
> In CI passiert das nicht — dort läuft `scanner.py` (das migriert) zuerst.

**Korrekturen nach Nachmessung (2026-12-21):**

- ~~„Vor dem Bau: Abdeckung zählen“~~ geht nicht: Overpass ist aus der
  Web-Session gesperrt (403 vom Proxy), und in der DB steht bisher kein
  Telefon-Tag. **Wie viele Restaurants eine Nummer haben, ist unbekannt** und
  zeigt erst der erste Scan mit der neuen Spalte. Alle Entscheidungen unten
  tragen auch bei schlechter Abdeckung.
- „9 der 67 liefernden Restaurants haben keine Website“ (Zeile in der Übersicht,
  Review 2026-12-20) **stimmt**. Eines der neun (Nordsee) ist mit
  `opening_hours=closed` getaggt und erscheint nie in „Liefert jetzt“.
- Migration: stimmt weiterhin, beides im Code nachgesehen.

## Messung

| Gruppe | Restaurants | ohne Website |
|---|---|---|
| alle aktiven | 888 | 354 (40 %) |
| Lieferung „ja“ | 67 | **9** (13 %) |
| Abholung „ja“ | 243 | 95 (39 %) |
| Lieferung oder Abholung „ja“ | 263 | 97 (37 %) |

**Im Standardfilter „Liefert jetzt“** (mit `openStateNow()` der Seite
ausgewertet, alle sieben Tage um 12:30 und 19:30 Uhr): 5 bis 7 der 38 bis 60
Treffer haben keine Website. Über die ganze Woche in halben Stunden sind es
13,8 % der Treffer. Bei ihnen bietet das Popup heute keinen Weg zur Bestellung.

**Popup-Höhe** (Chromium, Inhalt 260 px breit, 67 Lieferdienste, Median): 259 px
heute, 283 px mit einer Anruf-Zeile, also **24 px** mehr. Der bestehende
Website-Link ist nur 17 px hoch; die Anruf-Zeile erbt das. Große Tippflächen sind Sache von A-10.

**JSON-Größe:** heute 465,5 KB. Ohne eine einzige Nummer kommen 18,6 KB dazu,
wenn alle 888 eine hätten 81,7 KB (unkomprimiert).

## Andockpunkte im Code

**Wiederverwendbar**

- `scanner.py`: `OVERPASS_QUERY` holt mit `out center tags` schon alle Tags, die
  Abfrage bleibt unverändert. `normalize_osm()` zeigt mit
  `website`/`contact:website` das Muster für zwei Tag-Namen, `init_db()` das für
  nachgezogene Spalten.
- `export.py`: `export()` liest die Spalten einzeln und baut das Dict je Restaurant.
- `web/index.html`: `popupHtml()` mit der Klasse `.popup-link` und `esc()`. Karte,
  Ergebnisliste und Feed benutzen dieselbe Funktion, eine Änderung wirkt überall.
- `.github/workflows/weekly-scan.yml`: Tests → Scanner (migriert) → Export. Keine
  Änderung nötig.

**Fehlt**

- Spalte `phone`, das Lesen der Tags, eine Funktion, die aus dem Rohtext eine
  wählbare Nummer macht, das JSON-Feld und die Zeile im Popup.

## Spannung zu Nicht-Zielen — und Auflösung

1. **„Es werden keine personenbezogenen Daten … gespeichert“** (erster Absatz von
   `DATENSCHUTZ.md`). Die Nummer eines Einzelunternehmens kann personenbezogen
   sein, eine Mobilnummer erst recht. Der Satz wäre so nicht mehr haltbar.
   *Auflösung:* Er wird auf Besucher:innen eingegrenzt, und ein eigener Absatz
   nennt die Nummern, ihre Quelle und den Weg zur Löschung (siehe
   Spezifikation). Das Versprechen „kein Tracking, keine Cookies“ bleibt
   unberührt: Ein `tel:`-Link überträgt nichts, bevor jemand anruft.
   Das ist eine redaktionelle, keine juristische Prüfung.
2. **Die Git-Historie vergisst nichts** ([ADR-002](../entscheidungen/ADR-002-kein-backend-daten-im-repo.md)).
   Eine in OSM gelöschte Nummer verschwindet mit dem nächsten Scan von der
   Karte, bleibt aber in alten Commits. *Auflösung:* bewusst akzeptiert (siehe
   Entscheidung 2) und in `DATENSCHUTZ.md` offen gesagt. Vermeidbare Kopien
   entstehen nicht: kein Eintrag in `changes`, und `REMOVED` leert die Spalte.
3. **Keine Bestellabwicklung.** Kein Konflikt: Die Karte führt zum Restaurant, das
   Gespräch läuft ohne sie.
4. **Weiterverbreitung.** Kein Konflikt: Die Nummern stehen unter derselben ODbL
   wie der Rest, die Attribution bleibt unverändert.

## Entscheidungen (mit Begründung)

Die ersten vier hat die Produktverantwortung am 2026-12-21 getroffen, alle wie
empfohlen.

1. **A-7 umfasst Pipeline und einen schlichten Textlink im Popup.**
   Damit nützt die Nummer ab dem ersten Scan, ohne dem Popup-Umbau vorzugreifen.
   *Verworfen:* nur die Pipeline (kein sichtbarer Nutzen bis A-10) und der große
   Knopf gleich mit (zieht A-10 samt R11, F2 und F7a vor und braucht vorher
   Screenshots zur Abnahme).
2. **Mobilnummern werden übernommen wie jede andere Nummer.** Sie stehen schon
   öffentlich am Restaurant in OSM, und bei einem kleinen Laden kann es die
   einzige Nummer sein. *Verworfen:* erst zählen und vorläufig weglassen; dauerhaft weglassen.
3. **Änderungen der Nummer werden nicht protokolliert**, aus demselben Grund wie
   beim Küchenstil ([ADR-005](../entscheidungen/ADR-005-cuisine-nicht-protokollieren.md)):
   Eine nachgetragene Nummer ist eine Neuigkeit über die Datenlage. Zum Vergleich:
   `takeaway` erzeugte beim ersten Lesen 245 Einträge auf einmal, in allen Scans
   danach 4. *Verworfen:* nur echte Wechsel A → B protokollieren (alte Nummern
   stünden dann dauerhaft in `changes`).
4. **Ohne Nummer zeigt das Popup nichts**, wie heute bei der fehlenden Website.
   Bis zum ersten Scan sieht die Seite damit genauso aus wie jetzt. Die Regel
   „`null` nie als ‚nein‘ zeigen“ ([ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md))
   ist nicht verletzt: Es wird nichts behauptet. *Verworfen:* „Telefon unbekannt“
   (888-mal bis zum Scan) und ein Hinweis nur bei fehlender Nummer *und* Website
   (354-mal bis zum Scan).

Technische Festlegungen aus der Verfeinerung (ohne eigene Rückfrage):

5. **Rohtext in die DB, Aufbereitung in `export.py`.** Die echten Schreibweisen
   sehen wir erst nach dem Scan. Steht der Rohtext in der DB, lässt sich eine
   Regel nachbessern und sofort neu exportieren; bei Normalisierung im Scanner
   (wie `cuisine`) wäre dafür jedes Mal ein neuer Scan nötig.
6. **Nur die erste brauchbare Nummer wird angezeigt.** OSM kennt keine Rangfolge
   unter mehreren Nummern, und A-10 braucht genau eine Hauptaktion. Die übrigen
   bleiben im Rohtext der DB erhalten.
7. **Im Zweifel keine Nummer.** Eine falsch zusammengesetzte Nummer klingelt bei
   Fremden. Was nicht eindeutig ist, fällt weg, ganz im Sinn von
   [ADR-004](../entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md).

Ein neues ADR ist nicht nötig: Entscheidung 3 wendet ADR-005 an, die übrigen
binden nur diese Anforderung.

## Umfang / Nicht-Umfang

- **Rein:** Spalte `phone`, Lesen von `phone` und `contact:phone`, Aufbereitung im
  Export, JSON-Feld, Textlink im Popup, `DATENSCHUTZ.md`, Tests, Doku.
- **Bleibt [A-10](./README.md#übersicht):** „Anrufen“ als großer Knopf, 44 px Tippfläche, Reihenfolge
  der Aktionen, Umbau des Popups, Farbe des Links (F2), zwei rote Aktionen (R11),
  „& bestellen“ (F7a). A-10 bekommt mit `phone.tel` und `phone.text` alles, was
  der Knopf braucht, und ersetzt den Textlink.
- **Raus:** Nummern in der Ergebnisliste (die Zeilen sind selbst Knöpfe, ein Link
  darin wäre ungültiges HTML), Filter „hat Telefon“, Suche nach Nummern,
  `contact:mobile`, `mobile`, `fax` und WhatsApp, die Nummer im Meldetext, eine
  Rufnummern-Bibliothek.

## Spezifikation

### Scanner und Datenbank

- Neue Spalte `phone TEXT` (Rohtext, `NULL` = nicht getaggt) in `CREATE TABLE`
  **und** als `ALTER TABLE` in der Migration von `init_db()`.
- `normalize_osm()`: `phone` und `contact:phone` lesen, getrimmt mit `; `
  verbinden, `phone` zuerst. Sind beide gleich, nur einmal; sind beide leer, `None`.
- `sync_places()`: Spalte in `INSERT` und `UPDATE` über `p.get("phone")`. Ein in
  OSM entferntes Tag setzt sie zurück auf `NULL`. **Kein** `log_change()`, mit
  Kommentar und Verweis auf ADR-005.
- Beim Markieren als `REMOVED` wird `phone` auf `NULL` gesetzt. Sonst bliebe die
  Nummer eines aus OSM gelöschten Restaurants in der DB stehen (heute 26 inaktive
  Zeilen). Taucht das Restaurant wieder auf, füllt der Scan sie neu.
- `--light` füllt die Spalte ebenso, markiert aber weiter nichts als entfernt.

### Export

Eine Funktion `_phone_link(raw)` liefert `{"tel": …, "text": …}` oder `None`,
das JSON-Feld heißt `phone`:

```json
"phone": { "tel": "+497211234567", "text": "0721/1234567" }
```

`text` ist die Schreibweise aus OSM (nur Leerraum bereinigt), `tel` besteht
ausschließlich aus `+` und Ziffern. Regeln der Reihe nach:

1. Am `;` und `,` trennen, **nie** am `/`: Der trennt meist die Vorwahl ab.
2. Je Teil `(0)` entfernen. Danach sind nur `+` am Anfang, Ziffern, Leerzeichen,
   `(`, `)`, `.`, `/`, `-` und die typografischen Striche U+2010 bis U+2013
   erlaubt. Alles andere: Teil verwerfen.
3. Ein `/` ist nur einmal und nur direkt nach der Vorwahl erlaubt (davor höchstens
   `+49` und fünf Ziffern). Sonst könnte `0721 12345/46` eine falsche Nummer ergeben.
4. `00…` wird `+…`, `0…` wird `+49…`, `+490…` wird `+49…`. Ohne `0` oder `+` am
   Anfang fehlt die Vorwahl: verwerfen, nicht 0721 raten.
5. Ergebnis `+` und 8 bis 15 Ziffern, die erste nicht 0. Der erste brauchbare Teil gewinnt.

Mit einem Wegwerf-Prototyp durchgespielt, die Nummern sind erfunden:

| Rohtext | `tel` | |
|---|---|---|
| `+49 721 1234567` · `0049 721 1234567` | `+497211234567` | |
| `0721/1234567` · `(0721) 1234567` · `0721 - 123 45 67` | `+497211234567` | |
| `+49 (0)721 1234567` · `+49 0721 1234567` | `+497211234567` | überzählige 0 |
| `0721 1234567; 0170 1234567` | `+497211234567` | die erste |
| `siehe Website; 0721 1234567` | `+497211234567` | die erste brauchbare |
| `+33 3 88 12 34 56` | `+33388123456` | Ausland bleibt |
| `0721 12345/46` · `0721/12345/46` | keine | mehrdeutig |
| `1234567` · `110` | keine | Vorwahl fehlt |
| `0721 1234567 ext. 4` · `javascript:alert(1)` | keine | fremde Zeichen |

`export()` gibt zusätzlich eine Zeile aus: Restaurants mit Rohtext, davon mit
brauchbarer Nummer, davon Lieferdienste. **Nur Zahlen, keine Nummern** (das Actions-Log ist
öffentlich). Damit ist die unbekannte Abdeckung nach dem ersten Scan bekannt.

### Popup

- Bei vorhandener Nummer steht unter dem Website-Link und über „⚑ Falsche Angabe
  melden“ eine eigene Zeile: **`📞 Anrufen: 0721/1234567`**, als
  `<a class="popup-link" href="tel:+497211234567">`, ohne `target`.
- Ohne Website steht die Zeile an deren Stelle.
- Die Nummer ist immer ausgeschrieben: Am Desktop öffnet `tel:` je nach System
  nichts, dann kann man sie ablesen und kopieren.
- `text` und `tel` laufen durch `esc()`. Fehlt `phone` (alte JSON im
  Offline-Cache, Zeit vor dem Scan) oder `phone.tel`, entfällt die Zeile.
- Keine neue Farbe, keine neue CSS-Regel.
- `CACHE_VERSION` in `web/sw.js` erhöhen (heute `v15`), weil `index.html`
  vorgecacht ist.

### Randfälle

| Fall | Verhalten |
|---|---|
| Nur `contact:phone` gesetzt | wird benutzt |
| `phone` unbrauchbar, `contact:phone` gut | `contact:phone` gewinnt (Regel 5) |
| Nummer in OSM geändert oder gelöscht | nach dem nächsten Scan übernommen, ohne Feed-Eintrag |
| Scan schlägt fehl | DB unverändert ([ADR-003](../entscheidungen/ADR-003-scan-darf-db-nie-leeren.md)), alte Nummern bleiben |
| Restaurant hat geschlossen | Zeile bleibt, wie der Website-Link; „Jetzt geschlossen“ steht darüber |
| Offline | Anrufen geht, die Nummer kommt aus der gecachten JSON |
| Sehr lange Schreibweise | bricht im Popup um |

### Barrierefreiheit

Ein echter Link mit sprechendem Text („Anrufen“ und Nummer), per Tastatur
erreichbar. Aus der Ergebnisliste führt weiterhin **ein** Tab zum Website-Link
([ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md));
der Anruf-Link ist der nächste Stopp und ohne Website der erste.

### Datenschutz

`DATENSCHUTZ.md` ändern:

- Erster Absatz: „Es werden keine personenbezogenen Daten **der Besucherinnen und
  Besucher** erhoben, gespeichert oder verarbeitet.“
- „Externe Inhalte → OpenStreetMap“: Telefonnummern in die Aufzählung aufnehmen.
- Neuer Abschnitt „Telefonnummern der Restaurants“: Quelle sind die öffentlichen
  OSM-Tags `phone`/`contact:phone`, darunter können Mobilnummern sein. Wer eine
  Nummer entfernt haben möchte, löscht sie in OSM oder meldet sie per OSM-Notiz;
  sobald sie dort gelöscht ist, verschwindet sie mit dem nächsten Scan von der
  Karte. In älteren Versionen des öffentlichen Repos bleibt sie enthalten. Der Anruf-Link
  überträgt nichts an die Lieferkarte.

### Testplan

- **`tests/test_scanner.py`:** beide Tags einzeln, zusammen, gleich und leer;
  Spalte wird gespeichert, aktualisiert und bei entferntem Tag geleert; eine
  geänderte Nummer erzeugt **keinen** `changes`-Eintrag; `REMOVED` leert sie,
  `--light` nicht; die Migration einer Alt-DB legt sie an.
- **`tests/test_export.py`:** jede Zeile der Tabelle oben; `phone` ist `null` oder
  ein Objekt mit genau `tel` und `text`; `tel` passt immer auf `^\+[1-9][0-9]{7,14}$`.
- **Browser** (Playwright, echtes Leaflet, 360 px und 1280 px): Popup mit Nummer
  und Website, nur Nummer, nur Website, keins von beiden; `phone` fehlt ganz;
  Sonderzeichen in `text` sind entschärft. Mit der echten `restaurants.json` ohne
  Nummern ist das HTML aller 888 Popups identisch zum Stand davor.
- **Screenshot** des Popups mit einer erfundenen Nummer zur Abnahme, **bevor** die
  Doku nachgezogen wird (Lehre aus A-5).
- **Erst nach dem Scan prüfbar:** Abdeckung und echte Schreibweisen. Bis dahin
  gilt A-7 als gebaut, aber nicht mit echten Daten bestätigt.

### Doku

`docs/TECHNICAL.md` (Abfrage, Schema, JSON-Feld; `phone` von „Weitere
Kandidaten“ zu „Bereits übernommen“), `README.md`, `docs/UMGESETZT.md`,
`CLAUDE.md` (Regel „Rohtext in der DB, Aufbereitung im Export, kein Protokoll“),
`DATENSCHUTZ.md`, die Übersicht.

## Definition of Done

- [x] `init_db()` legt `phone` in neuen und bestehenden DBs an; die committete
      `data/restaurants.db` ist migriert, `python3 export.py` läuft lokal.
- [x] Alle Fälle der Regel-Tabelle stehen als Test und sind grün, ebenso die
      gesamte Suite.
- [x] Keine Änderung der Nummer erzeugt einen Eintrag in `changes`.
- [x] Ohne Nummern sind alle 888 Popups unverändert (HTML-Vergleich alt gegen neu).
- [x] Mit Nummer: Link mit gültigem `tel:`, in beiden Layout-Pfaden geprüft,
      Screenshot abgenommen.
- [x] `DATENSCHUTZ.md` angepasst, `CACHE_VERSION` erhöht, Attribution unverändert.
- [x] Doku nachgezogen, Status 🏁.
- [ ] **Nach dem ersten Scan:** Abdeckung hier eintragen (gesamt, Lieferdienste,
      die 9 ohne Website) und die verworfenen Schreibweisen durchsehen.

## Umsetzungsschritte

1. `scanner.py`: Spalte, Migration, Tags, `sync_places()`, `REMOVED`; Tests.
2. `export.py`: `_phone_link()`, JSON-Feld, Zählzeile; Tests.
3. Committete DB mit `init_db()` migrieren, `export.py` laufen lassen. Kommt vor
   dem Merge ein Scan-Commit dazwischen, die DB von `main` nehmen und neu migrieren.
4. `web/index.html`: Zeile im Popup; `CACHE_VERSION`; Browser-Prüfung.
5. Screenshot zur Abnahme, danach die Doku samt `DATENSCHUTZ.md`.
6. Nach Freigabe auf `main`. Nummern füllt der Scan am Sonntag, 27.12.2026
   (06:00 UTC, startet oft Stunden später). Wird es später, muss man keine Woche
   warten: Der Workflow lässt sich im „Actions“-Tab auch von Hand starten
   (`workflow_dispatch`).

## Umgesetzt am 2026-12-21

Gebaut wie verfeinert, nach Nachmessung ohne Abweichung (888/354, 67/9, 243/95,
263/97). Die Screenshots hat die Produktverantwortung am selben Tag abgenommen.

- 80 Unittests grün, jede Zeile der Regel-Tabelle ist ein Testfall.
- Migration: alle bisherigen Spalten, `changes` und `scan_runs` unverändert. Die
  JSON unterscheidet sich nur in `phone: null` und `generatedAt` (484,2 KB).
- Alle 888 Popups alt gegen neu gleich, zu drei Uhrzeiten.
- 360 und 1280 px mit echtem Leaflet: alle Kombinationen aus Nummer und Website,
  fehlendes Feld, eingeschleustes HTML, Umbruch, Klickziel und Tabfolge.

**Über die Spezifikation hinaus:** Die Datenschutzseite gibt es zweimal. Verlinkt
ist `web/datenschutz.html`, nicht `DATENSCHUTZ.md`; beide sind angepasst.

**Nicht mit echten Daten bestätigt:** Overpass ist aus der Web-Session gesperrt.
Die Abdeckung steht nach dem ersten Scan im Actions-Log („Telefon: …“).

**Seit dem 2026-12-22** ersetzt der Knopf aus [A-10](./A-10-popup-aktionen-zuerst.md) den Textlink.
