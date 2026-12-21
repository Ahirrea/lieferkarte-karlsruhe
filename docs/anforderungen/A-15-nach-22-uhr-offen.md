# A-15 „Nach 22 Uhr offen“ (vormals „Spät noch offen“ und „Sonntag offen“)

[← Anforderungen](./README.md) · [Prozess](../PROZESS.md)
· Status siehe [Übersicht](./README.md#übersicht)

**User Story:** Als jemand, der heute Abend spät bestellen will, möchte ich mit
einem Tipp sehen, wer um 22 Uhr noch geöffnet hat, damit ich nicht nach
Feierabend bei einem Restaurant lande, das gerade schließt.

**Verfeinert am:** 2026-12-21 (Stand `main` f57c364, `web/restaurants.json` vom
20.12.2026, 888 Restaurants)
**Bedient PRD:** §2 Zielnutzerin („heute Abend etwas bestellen … wer **jetzt**
geöffnet hat“), §3 Ziele (Filter nach Öffnungszeit)
**Eingeschränkt durch:** [ADR-004](../entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md),
[ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md),
[ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md),
[ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md),
[ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md),
[ADR-016](../entscheidungen/ADR-016-oeffnungszeiten-komma-ergaenzt-nur-off-ist-unbekannt.md),
[ADR-017](../entscheidungen/ADR-017-oeffnungszeiten-nacht-gehoert-zum-vortag.md)

## Ausgangstext

> Öffnungszeiten sind die stärkste Datenquelle (752 von 888). Zwei Zeit-Filter
> für häufige Fragen, ausgewertet mit derselben Logik wie `openStateNow()` für
> einen anderen Zeitpunkt: die Funktion bekommt einen Zeitparameter, es entsteht
> kein zweiter Parser ([ADR-004](../entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md)).
> Die Chips gehören ins Filter-Sheet. Verwandt mit den Backlog-Punkten „öffnet
> wieder um …" und „Heute hervorheben". Der Zeitparameter ist seit
> [A-11](./A-11-leere-karte-mit-ausweg.md) gebaut (`openStateAt()`,
> `naechsteOeffnungen()`, [ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)).

**Korrekturen nach Nachmessung (2026-12-21):**

- „752 von 888“ stimmt für *getaggt*, nicht für *auswertbar*: 752 Restaurants
  haben `opening_hours`, aber nach ADR-016/017 liefert der Parser nur für
  **688** einen Wert (64 sind `null`, z. B. Monatsbereiche, `18:30+`, Freitext).
  Bei den Lieferdiensten sind es **63 von 67**. Für einen Zeitfilter zählt die
  zweite Zahl.
- „Zwei Zeit-Filter“: **„Sonntag offen“ ist verworfen** (Entscheidung 1). A-15
  ist ein einzelner Chip.
- „Spät“ war undefiniert; es heißt jetzt **„um 22 Uhr geöffnet“** (Entscheidung 2).
- Die Backlog-Punkte „öffnet wieder um …“ und „Heute hervorheben“ sind seit dem
  2026-12-21 erledigt (`wiederOffen()`, `formatOpeningHours(raw, at)`); A-15
  hängt nicht mehr von ihnen ab.

## Messung

Alle Zahlen kommen aus `parseOpeningHours()`/`openStateAt()`, **wörtlich aus
`web/index.html` geschnitten** (Zeilen 1333–1736 auf f57c364) und gegen die
echte `web/restaurants.json` ausgewertet. Es gibt keinen Nachbau in Python.
„Lieferdienst“ heißt `delivery === true`, also der Filter „Lieferung“.

### Wer hat abends wann offen? (alle / Lieferdienste)

| Uhrzeit | Mo | Di | Mi | Do | Fr | Sa | So |
|---|---|---|---|---|---|---|---|
| 21:00 | 342 / 45 | 435 / 53 | 496 / 57 | 517 / 57 | 529 / 56 | 497 / 54 | 417 / 55 |
| 21:59 | 323 / 40 | 411 / 45 | 465 / 49 | 486 / 49 | 505 / 52 | 477 / 50 | 388 / 48 |
| **22:00** | **191 / 28** | **241 / 31** | **270 / 34** | **284 / 34** | **305 / 36** | **296 / 35** | **196 / 27** |
| 22:30 | 159 / 25 | 205 / 27 | 227 / 30 | 238 / 30 | 258 / 32 | 250 / 31 | 167 / 25 |
| 23:00 | 74 / 8 | 90 / 8 | 99 / 9 | 103 / 9 | 142 / 16 | 141 / 15 | 78 / 6 |
| 24:00 | 27 / 4 | 29 / 3 | 31 / 4 | 32 / 4 | 59 / 5 | 62 / 4 | 26 / 2 |
| 01:00 | 11 / 2 | 11 / 2 | 11 / 2 | 12 / 3 | 31 / 3 | 34 / 3 | 9 / 1 |

(24:00 und 01:00 sind die Nacht *nach* dem genannten Tag. Sie gehört nach
ADR-017 zum Vortag.)

**22 Uhr ist die Kante:** Zwischen 21:59 und 22:00 schließen freitags 16 von 52
Lieferdiensten und 200 von 505 Restaurants insgesamt. Um 23 Uhr sind unter der
Woche nur noch 8–9 Lieferdienste offen.

### Was der Chip im Standardfilter „Liefert jetzt“ bewirkt

Spalten: „Liefert jetzt“ → mit Chip (22 Uhr) → zum Vergleich mit 23 Uhr.

| Jetzt | Mo | Di | Mi | Do | Fr | Sa | So |
|---|---|---|---|---|---|---|---|
| 12:00 | 39 → 20 (3) | 46 → 23 (3) | 48 → 24 (3) | 48 → 24 (3) | 46 → 25 (10) | 38 → 21 (9) | 49 → 25 (6) |
| 19:30 | 47 → 28 (8) | 55 → 31 (8) | 59 → 34 (9) | 60 → 34 (9) | 60 → 36 (16) | 57 → 35 (15) | 58 → 27 (6) |

Ohne „Jetzt geöffnet“ zeigt der Chip allein die Lieferdienste, die heute um
22 Uhr offen haben: 27 (So) bis 36 (Fr). Mittags fällt das für Lieferdienste
kaum ins Gewicht: fast jeder, der um 22 Uhr offen hat, hat auch mittags offen
(Fr 12:00 Uhr 25 von 36).

### „Sonntag offen“: warum verworfen

| | Ohne Chip | Mit „hat sonntags Öffnungszeiten“ |
|---|---|---|
| Lieferdienste (kein Zeitfilter) | 67 | 58 (von 63 auswertbaren: **92 %**) |
| „Liefert jetzt“, Mi 19:30 | 59 | 56 |
| „Liefert jetzt“, Fr 12:00 | 46 | 43 |
| Alle Restaurants | 888 | 517 |

Im Jetzt-Werkzeug nimmt der Chip fast nichts weg. Am Sonntag beantwortet
„Jetzt geöffnet“ die Frage bereits. An allen anderen Tagen wäre er ein
Planungsfilter, wirksam nur in der aufgeweiteten Ansicht (888 → 517). Das wäre
ein Verzeichnis-Werkzeug. Zusätzlich zählen 109 Restaurants als „sonntags zu“,
weil ihr Wert den Sonntag gar nicht nennt (`Mo-Sa 11:00-22:00`). Das entspricht
der Spezifikation, ist aber eine Aussage, die man auf einem Filter-Chip ungern
ungeprüft trifft.

### Layout (echtes Leaflet 1.9.4, Chromium, Klon von `#fOpen` als vierter Chip)

| Breite | Kopf heute | mit Chip | Folge |
|---|---|---|---|
| 360 × 640 (Sheet) | 448 px Sheet, scrollt | 448 px, scrollt | eine Zeile mehr Scrollweg, Sheet-Höhe unverändert |
| 393 × 851 (Sheet) | 512 px, scrollt | 512 px, scrollt | dto. |
| 641 | 143 px | **184 px** | eine Chipreihe mehr |
| 800 / 1024 | 143 px | 143 px | passt in die vorhandenen Reihen |
| 1280 | 103 px | **127 px** | `#count` bricht in eine eigene Zeile, auch mit dem kurzen Text „🌙 Nach 22 Uhr“ |
| 1366 / 1440 | 103 px | 103 px | — |

Unter 640 px bleibt die Bedienzeile bei drei Elementen (ADR-008), denn der Chip
liegt im Sheet. Auf dem Desktop kostet er bei 1280 × 800 px 24 px Kartenhöhe (668 → 644 px).

## Andockpunkte im Code

Alles in `web/index.html`. Nichts davon ist neu zu erfinden.

- **`openStateAt(parsed, at)`** und **`parseOpeningHoursCached(raw)`**
  (ADR-015): Sie bilden die gesamte Auswertung. Der Chip braucht genau einen
  Aufruf je Restaurant zu einem Zeitpunkt. Es gibt keinen zweiten Parser, auch
  keine Schließzeit-Rechnung.
- **`zeitPlus(at, delta)`**: Damit wird der Zeitpunkt „22 Uhr des laufenden
  Abends“ gebildet, wenn es zwischen 0 und 5 Uhr ist.
- **`filterLage()`**: Sie baut `at` einmal je Auswertung. Dort entsteht auch
  `spaetAt`, damit alle Restaurants zum selben Zeitpunkt gefragt werden.
- **`passt(r, lage, ohne)`**: Die *eine* Filterauswertung. Der Chip ist eine
  weitere Zeile, *nach* den billigen Filtern und neben `f.open`, mit eigenem
  Auslass `ohne.spaet` für den Leerzustand.
- **`FILTER_DEFAULTS`**, **`currentFilters()`**, **`clearFilters()`**,
  **`nonDefaultFilters()`**, **`anyFilterActive()`**,
  **`activeFilterNames()`**, **`URL_CHIPS`**: Hier kommt jeweils der Schlüssel
  `spaet` dazu (Standard `false`).
- **`readUrlState()` / `writeUrlState()`**: Sie tragen `?spaet=1` über
  `URL_CHIPS`, und `writeUrlState()` löscht vorher den Schlüssel `spaet`.
- **Filter-Sheet** (`#filterPanel .filter-list`): Eine neue `.filter-row`
  direkt unter `#fOpen`, gleiche Chip-Klasse und `aria-pressed`.
- **`updateEmptyState()` / `ausweg()`** (A-11): Diese Stellen brauchen einen
  Fall für den Chip (siehe Randfälle).
- **Fehlt:** Es fehlt nur die Zeitpunkt-Regel (unten) und der Chip selbst.
  `export.py`, `scanner.py` und die DB bleiben unberührt.

## Spannung zu Nicht-Zielen — und Auflösung

1. **Jetzt-Werkzeug oder Verzeichnis (ADR-007)?** Ein Zeitfilter für einen
   *anderen Tag* („Sonntag offen“) ist Vorausplanung und gehört zum
   Verzeichnis. **Aufgelöst durch Weglassen:** A-15 fragt nur nach dem
   *laufenden Abend*. Das ist dieselbe Bestellsituation wie „jetzt“, nur
   wenige Stunden voraus („bestelle ich gleich oder nach dem Film?“). Der Chip
   **verengt** nur. Der Standard `FILTER_DEFAULTS` bleibt `{ delivery: true,
   takeaway: false, open: true }`, der Chip ist standardmäßig aus. Damit wird
   ADR-007 nicht verbreitert, und **kein neues ADR** ist nötig.
2. **Zwei Uhrzeiten in einer Oberfläche.** Würde der Chip den Zeitpunkt für
   Badges und Liste mit verschieben, stünden „jetzt geöffnet“ und „um 22 Uhr
   geöffnet“ nebeneinander, und das Popup müsste beides können. **Aufgelöst:**
   Die Anzeige spricht immer über *jetzt* (Entscheidung 3). Der Chip ist ein
   Filter, keine Zeitreise.
3. **„Unbekannt“ ist nie „nein“ (ADR-004, ADR-007).** Wie bei „Jetzt geöffnet“
   fallen bei aktivem Chip Restaurants mit nicht auswertbaren Zeiten heraus
   (200 von 888, bei Lieferdiensten 4 von 67). Der Hinweistext unter dem Chip
   sagt das, ohne eine Zahl hart in den Text zu schreiben (CLAUDE.md:
   Anteile im UI werden gerechnet, nicht getippt).
4. **Bedienzeile auf drei Elemente fest (ADR-008).** Unter 640 px liegt der
   Chip im Sheet, die Zeile bleibt unberührt. Auf dem Desktop ist das Sheet per
   `display: contents` aufgelöst, der Chip steht also in der Kopfleiste. Bei
   641 px kostet das eine Reihe (+41 px), bei 1280 px bricht `#count` um
   (+24 px). Das wird hingenommen, weil ADR-008 die Drei-Elemente-Regel für die
   *mobile* Steuerzeile festlegt und Desktop-Chips seit A-1 inline stehen.
   Die Messung steht oben. Wenn das Desktop-Layout später zu voll wird, ist das
   eine eigene Aufgabe, nicht Teil von A-15.
5. **Feiertage (`PH`).** Wie bei allen Zeitaussagen wertet der Parser Feiertage
   nicht aus (ADR-004). An Feiertagen kann der Chip danebenliegen, genau wie
   „Jetzt geöffnet“. Das ist keine neue Lücke.
6. **Kein Tracking, keine Speicherung.** Der Zustand steht nur in der URL
   (`?spaet=1`, per `history.replaceState`), nie in `localStorage`.

## Entscheidungen (mit Begründung)

Am 2026-12-21 von der Produktverantwortung entschieden, jeweils wie empfohlen.

1. **„Sonntag offen“ ist verworfen.** 92 % der auswertbaren Lieferdienste haben
   sonntags geöffnet, im Standardfilter nimmt der Chip 3 von ~50 weg, und
   wirksam wäre er nur als Planungsfilter in der weiten Ansicht. *Verworfene
   Varianten:* „hat sonntags irgendeine Öffnungszeit“ (888 → 517, Verzeichnis);
   „kommender Sonntag zur aktuellen Uhrzeit“ (Mi 19:30 → So 19:30: 58
   Lieferdienste, 490 insgesamt; verschiebt unsichtbar den Tag und lässt sich
   kaum erklären). Die Nummer A-15 bleibt bei diesem Chip. Wer „Sonntag offen“
   wieder aufgreift, legt eine neue Anforderung an.
2. **„Spät“ heißt: um 22:00 Uhr geöffnet.** Das Etikett lautet
   **„🌙 Nach 22 Uhr offen“** und sagt genau, was geprüft wird. Wer um 22:00
   schließt, fällt heraus, denn um 22:00 liefert er nicht mehr. *Verworfen:*
   „bis mindestens 22 Uhr“ (21:59; Fr 52 statt 36 Lieferdienste, schließt aber
   die ein, bei denen die letzte Bestellung praktisch 21:30 ist); „um 23 Uhr“
   (unter der Woche 8–9 Lieferdienste, mit Küchen- oder Suchfilter fast immer
   leer). Die Schwelle ist eine benannte Konstante (`SPAET_MINUTEN = 22 * 60`),
   kein Nutzer-Regler.
3. **Kombinierbar mit allen Filtern, Anzeige bleibt „jetzt“.** Ein eigener
   Chip, UND-verknüpft wie die anderen, standardmäßig aus. Er ersetzt „Jetzt
   geöffnet“ nicht und schließt ihn nicht aus. „Jetzt geöffnet“ plus Chip
   heißt: jetzt offen *und* um 22 Uhr offen. Badge, Popup, Listenzeile („jetzt
   geöffnet“, „geschlossen bis …“) und die Vorhersage im Leerzustand bleiben
   beim jetzigen Zeitpunkt. *Verworfen:* gegenseitiger Ausschluss mit
   verschobener Anzeige (zwei Uhrzeiten in einer UI, Umbau an
   `zustandHtml()`/Popup); „geöffnet bis 23:00 Uhr“ in der Listenzeile
   (bräuchte eine Schließzeit-Rechnung und gehört eher zu
   [A-10](./README.md), „offen bis 23:00 statt Wochentabelle“).

### Zeitpunkt-Regel (folgt aus 2 und 3)

Geprüft wird **„22 Uhr des laufenden Abends, aber nie in der Vergangenheit“**:

| Jetzt (Berliner Wandzeit) | Geprüfter Zeitpunkt |
|---|---|
| 05:00–21:59 | heute 22:00 |
| 22:00–23:59 | jetzt |
| 00:00–04:59 | jetzt (der Abend gehört zum Vortag, ADR-017, und dessen 22 Uhr ist vorbei) |

So zeigt der Chip um 22:30 Uhr nicht die Läden, die um 22 Uhr offen *waren*
und inzwischen zu sind. Nach 22 Uhr ist er deckungsgleich mit „Jetzt
geöffnet“, und das ist richtig, denn wer jetzt offen hat, hat spät noch offen.
Die Grenze 05:00 ist dieselbe wie das Nachtfenster in ADR-017 (alle
Ausläufer liegen zwischen 0 und 5 Uhr).

## Umfang / Nicht-Umfang

- **Rein:** Chip „🌙 Nach 22 Uhr offen“ im Filter-Sheet mit Hinweiszeile;
  Auswertung in `passt()` über `openStateAt()`; URL-Parameter `?spaet=1`;
  Zurücksetzen-Logik, Filterzählung und Aufzählung im Leerzustand; ein
  Leerzustands-Fall für den Chip.
- **Raus:** „Sonntag offen“ und jeder andere Tag (Entscheidung 1); eine frei
  wählbare Uhrzeit oder ein Regler; Anzeige „geöffnet bis …“ (A-10);
  Verschieben des Zeitpunkts von Badge, Popup oder Liste; Änderung am Parser;
  Änderung an `FILTER_DEFAULTS`-Werten bestehender Schlüssel; ein
  Manifest-Shortcut.

## Spezifikation

### UX-Ablauf & Zustände

- **Ort:** Eine neue `.filter-row` direkt unter „🕒 Jetzt geöffnet“, damit die
  beiden Zeit-Chips nebeneinander gelesen werden. Chip-Text „🌙 Nach 22 Uhr
  offen“ (der Mond ist ein Symbol für Abend, kein Zustandssymbol, deshalb
  bleibt ADR-009 unberührt). Hinweis: „Heute um 22 Uhr noch geöffnet, nach
  den hinterlegten Öffnungszeiten. Ab 22 Uhr: wer jetzt offen hat. Unklare
  oder fehlende Zeiten fallen heraus.“
- **Zustände des Chips:** aus (Standard) · an. Farbe wie alle aktiven Chips
  (`--aktion`), Zustand per `aria-pressed`.
- **Trefferzahl, Filter-Pille, Liste:** wie bei jedem Filter. Die Liste zeigt
  dieselben Treffer (ADR-013, keine eigene Logik), ihre Zustandszeile bleibt
  „jetzt“.
- **Filter-Knopf markiert Abweichung:** `nonDefaultFilters()` meldet `true`,
  sobald der Chip an ist.
- **„✕ Alle zeigen“** (`clearFilters()`) schaltet auch diesen Chip aus.

### Interaktion mit Bestehendem

- **`passt()`:** Nach der Prüfung von „Jetzt geöffnet“ eine weitere Zeile:
  `if (!ohne.spaet && f.spaet && !(r.openingHours &&
  openStateNow(r.openingHours, lage.spaetAt) === true)) return false;` Die
  Kurzschluss-Auswertung hält die Kosten bei abgeschaltetem Chip bei null.
- **`filterLage()`:** liefert zusätzlich `spaetAt` nach der Zeitpunkt-Regel,
  gebildet aus `at` (ein Zeitpunkt für alle Restaurants).
- **Leerzustand (A-11):** Wenn der Chip an ist und es keine Treffer gibt:
  - Ist `passt(r, lage, { spaet: true })` für mindestens ein Restaurant wahr,
    dann ist der Chip der Grund. Text: „Um 22 Uhr hat keins davon mehr offen.
    Ohne „Nach 22 Uhr offen“ wären es N.“ Knopf: „„Nach 22 Uhr offen“
    ausschalten“ (neuer `mode = "spaet"` in `emptyAction()`).
  - Sonst greift die bestehende Logik (Suche, `ausweg()` bei „Jetzt
    geöffnet“, „Keine Treffer für die gewählten Filter.“). `ausweg()` rechnet
    seine Vorhersage („ab 11:00 Uhr liefert wieder …“) dann **mit** `ohne:
    { spaet: true }`, damit sie nicht eine Zahl verspricht, die der Chip gleich
    wieder wegfiltert. Der Text nennt den Chip in der Aufzählung der aktiven
    Filter (`activeFilterNames()`).
- **ADR-011/013:** Pins bleiben unverändert. Keine neue Option an
  `L.marker`.

### Datenmodell / Persistenz

Keine Änderung an DB, `export.py` oder JSON. Zustand nur in der URL:
`?spaet=1`, geschrieben nur bei Abweichung vom Standard (`false`). Unbekannte
Parameter und `nearby` bleiben unberührt.

### Externe Abhängigkeiten & Fallback

Keine. Ohne `restaurants.json` gibt es keine Treffer und den bestehenden
Ladezustand. Offline aus dem Cache gilt dieselbe Wochenzeit, die Auswertung
läuft im Browser.

### Randfälle & Fehlerbehandlung

- **`openingHours` fehlt oder ist `null` nach dem Parser:** fällt bei aktivem
  Chip heraus (wie „Jetzt geöffnet“), wird aber nie als „geschlossen“
  angezeigt.
- **`24/7`:** zählt (`immer`). **`closed`/`off`:** zählt nicht.
- **Über Mitternacht** (`Fr 18:00-02:00`): um 22 Uhr offen, also Treffer.
  Zwischen 0 und 5 Uhr wird „jetzt“ geprüft, inklusive Vortags-Ausläufer
  (ADR-017).
- **Schließt genau um 22:00:** kein Treffer (Intervallende ist exklusiv).
- **Öffnet erst um 22:00 oder später** (`22:00-04:00`): Treffer.
- **„Vorübergehend/dauerhaft geschlossen“** (`businessStatus`): Die
  Öffnungszeiten-Auswertung ignoriert das heute auch bei „Jetzt geöffnet“.
  Gleich behandeln, nicht hier anders lösen.
- **Feiertag:** nicht ermittelbar (ADR-004), wie „jetzt“.
- **Zeitumstellung:** fällt auf Sonntag 02:00/03:00, also außerhalb von 22 Uhr.
  Wandzeit ohne Datum (ADR-015), keine Sonderbehandlung.
- **Seite bleibt über 22 Uhr offen:** Die Auswertung läuft bei jedem
  `render()` neu (kein Zeit-Cache). Ein automatisches Neurendern um 22 Uhr ist
  **nicht** Teil von A-15, genau wie bei „Jetzt geöffnet“ heute.
- **Ungültiger URL-Wert** (`?spaet=ja`): wie bei den anderen Chips, nur `1`
  und `0` zählen, sonst Standard.

### Barrierefreiheit

- `<button class="chip" aria-pressed>` wie die bestehenden Chips. Der Name
  ist der sichtbare Text, das Emoji bleibt im Namen wie bei den anderen Chips.
- Die Trefferänderung kündigt `#count` (`role=status`, `aria-live`) an.
- Die Information „um 22 Uhr offen“ steht in Worten im Chip und im Hinweis,
  nicht in einer Farbe (ADR-009).
- Kontrast und Zielgröße erbt der Chip von `.chip` (44 px auf Mobil).

### Testplan

1. **Gleichheit statt zweiter Logik:** Für alle 888 Restaurants × jede
   Viertelstunde der Woche ist das Ergebnis von `passt()` mit nur dem Chip
   gleich `openStateAt(parse(raw), spaetAt) === true`, wobei `spaetAt` nach der
   Tabelle oben gebildet wird. Kein unabhängiger Nachbau.
2. **Zahlen reproduzieren:** Mit eingefrorener Uhr (`addInitScript`, `Date`
   ersetzt) und `?delivery=1&open=0&spaet=1` ergibt `#count` die
   Lieferdienst-Werte der Zeile 22:00 oben (Mo 28 … Fr 36 … So 27). Mit
   `?spaet=1` (Standard „Liefert jetzt“) Fr 19:30 → 36, Mo 12:00 → 20. Die
   Zahlen gelten für `restaurants.json` vom 20.12.2026, nach dem nächsten Scan
   neu messen.
3. **Zeitpunkt-Regel:** um 21:59, 22:00, 22:30, 23:59, 00:30, 04:59 und 05:00
   jeweils mit synthetischen Werten (`Mo-Su 11:00-22:00`, `… -22:01`,
   `… -23:00`, `Mo-Su 18:00-02:00`, `22:00-04:00`, `24/7`, `closed`, ungültig).
   Um 22:30 darf `…-22:01` nicht erscheinen.
4. **URL:** `?spaet=1` setzt den Chip, Ausschalten entfernt den Parameter,
   `nearby` und fremde Parameter bleiben erhalten.
5. **Leerzustand:** Mit Küchenstil, der um 22 Uhr leer ist, erscheint der
   Spät-Text und der Knopf schaltet nur den Chip aus. Bei „Jetzt geöffnet“
   nachts nennt `ausweg()` den Chip und rechnet ohne ihn.
6. **Layout in beiden Pfaden** mit echtem Leaflet: 360 × 640 und 393 × 851
   (Sheet), 641, 1024 und 1280 px. Bedienzeile mobil bleibt bei drei Elementen
   und 44 px. Screenshot des Sheets und der Desktop-Leiste der
   Produktverantwortung vorlegen, bevor die Doku geschrieben wird (Lehre aus
   A-5).
7. **Leistung:** `render()` mit Chip an, Median aus 20 nach 20 Aufwärmläufen,
   4× gedrosselt: kein messbarer Unterschied zu „Jetzt geöffnet“ allein (der
   Parse-Cache greift).
8. `python3 -m unittest discover -s tests -v` bleibt grün (Pipeline unberührt).

### Doku-/Backlog-Auswirkungen

- `docs/anforderungen/README.md`: Zeile A-15 (Status, Umfang, Verweis).
- `README.md` (Wurzel): „Bereits umgesetzt“/„Offen“ nachziehen.
- `docs/UMGESETZT.md`: Eintrag mit den drei Entscheidungen.
- `docs/TECHNICAL.md`: URL-Parameter `spaet`, Zeitpunkt-Regel.
- `CLAUDE.md`: Der Absatz zu „Jetzt geöffnet“ nennt den Chip als weiteren
  Nutzer von `openStateAt()`; die URL-Beispiele um `spaet` ergänzen.
- `web/sw.js`: `CACHE_VERSION` hochzählen (heute `v12`).
- `docs/PRD.md` §3: „Filter nach … Öffnungszeit“ um „nach 22 Uhr“ ergänzen.

## Umsetzung (2026-12-21)

Gebaut auf `claude/a15-verfeinern` nach den Umsetzungsschritten unten, ohne
Abweichung von den drei Entscheidungen.

**Nachmessung vor dem Bauen** (CLAUDE.md: Zahlen nachrechnen, auch einen Tag
alte): Alle Zahlen dieser Spezifikation reproduzieren mit `web/restaurants.json`
vom 20.12.2026 (888 Restaurants) exakt: die Abendtabelle 21:00–23:00 für alle
sieben Tage, 752 getaggt / 688 auswertbar, 67 / 63 Lieferdienste, Fr 19:30
„Liefert jetzt“ 60 → 36, Mo 12:00 39 → 20, sämtliche Layoutwerte (641 px
143 → 184 px Kopf, 1280 px 103 → 127 px, Karte 668 → 644 px, Sheet 448/512 px
unverändert). Es war nichts zu streichen.

**Kleine Präzisierungen beim Bauen:**

- Der Leerzustand sagt ab 22 Uhr „Jetzt hat keins davon geöffnet.“ statt
  „Um 22 Uhr hat keins davon mehr offen.“, weil der Chip dann „jetzt“ prüft
  (Zeitpunkt-Regel). Der Rest des Satzes und der Knopf bleiben.
- Der Spät-Fall geht allen anderen Leerzustand-Zweigen vor, auch dem mit
  Suchtext: Gibt es ohne den Chip Treffer, ist er der Grund.
- `ausweg()` rechnet die Vorhersage ohne den Chip und hängt dann „Mit „Nach
  22 Uhr offen“ können es weniger sein.“ an. Die Zahl „Geöffnet haben jetzt N“
  rechnet **mit** dem Chip, denn „N geöffnete zeigen“ lässt ihn an.
- Die Grenze 05:00 heißt im Code `NACHT_ENDE_MINUTEN`, die Liste der
  Chip-Schlüssel `FILTER_CHIP_KEYS` (nutzen `nonDefaultFilters()` und
  `writeUrlState()`).

**Geprüft** (Playwright, Chromium, echtes Leaflet 1.9.4 von unpkg, eingefrorene
Uhr; für Screenshots laufende Uhr und echte Kacheln):

1. Gleichheit: `passt()` mit nur dem Chip = `openStateAt(parseOpeningHours(raw),
   spaetAt)` mit **ungecachtem** Parse, 888 × 672 = 596.736 Vergleiche,
   0 Abweichungen; die Zeitpunkt-Regel stimmt in allen 672 Viertelstunden.
2. `#count`: Lieferdienste um 22 Uhr Mo–So 28 · 31 · 34 · 34 · 36 · 35 · 27;
   Standard + Chip Fr 19:30 36, Mo 12:00 20.
3. Zeitpunkt-Regel mit neun synthetischen Werten zu 21:59, 22:00, 22:30, 23:59,
   00:30, 04:59 und 05:00: alle wie erwartet, um 22:30 fehlt `…-22:01`, um 04:59
   bleibt nur `24/7`.
4. URL: `?spaet=1` setzt den Chip und markiert den Filterknopf, Ausschalten
   löscht nur `spaet` (`nearby`, `foo` bleiben), `?spaet=ja` = aus,
   `clearFilters()` schaltet ihn aus, `localStorage`/`sessionStorage` leer.
5. Leerzustand: Fr 19:30 + Eis (3 offen, keins um 22 Uhr) → Spät-Text mit „3“,
   der Knopf schaltet nur den Chip aus (Küche und „Jetzt geöffnet“ bleiben,
   3 Treffer). Mo 04:00 und Sa 08:00: dieselbe Vorhersage wie ohne Chip plus
   Hinweissatz. Suchtext nennt „„Nach 22 Uhr offen““ in der Filteraufzählung.
6. Layout 360 × 640, 393 × 851, 641, 800, 1024, 1280, 1366: Chip unter „Jetzt
   geöffnet“, `elementFromPoint` trifft ihn, mobil 44 px hoch, Bedienzeile
   44 px und unverändert, Klick im Sheet schaltet. Screenshots (360 px Sheet,
   1280 px Desktop) mit echten Kacheln **vor** der Doku vorgelegt und von der
   Produktverantwortung freigegeben.
7. Tempo bei 4× Drosselung (Median aus 20 nach 20 Aufwärmläufen): `passt()`
   über alle 888 mit „Jetzt geöffnet“ 0,10 ms, mit Chip dazu 0,55 ms.
   `render()` wird mit Chip schneller, weil weniger Marker entstehen:
   „Liefert jetzt“ 22,4 → 16,9 ms, „Jetzt geöffnet“ 169 → 74 ms.
8. 59 Unittests grün (Pipeline unberührt). `CACHE_VERSION` → `v13`.

## Definition of Done

- Chip „🌙 Nach 22 Uhr offen“ im Filter-Sheet unter „Jetzt geöffnet“,
  standardmäßig aus; `FILTER_DEFAULTS` bestehender Schlüssel unverändert.
- Auswertung ausschließlich über `passt()` → `openStateAt()`, kein zweiter
  Parser, keine Schließzeit-Rechnung; Gleichheitstest (Testplan 1) grün über
  alle 888 × 672 Viertelstunden.
- Zeitpunkt-Regel wie in der Tabelle, durch Testplan 3 belegt.
- Badge, Popup, Listenzeile und A-11-Vorhersage sprechen weiter über „jetzt“.
- `?spaet=1` liest und schreibt sich wie die anderen Chips; kein
  `localStorage`.
- Leerzustand nennt den Chip als Grund und bietet ihn zum Ausschalten an.
- Bedienzeile mobil bei drei Elementen; Desktop-Kosten gemessen und
  vorgelegt; Screenshots beider Pfade von der Produktverantwortung gesehen.
- Keine Zahl fest im UI-Text.
- `CACHE_VERSION` hochgezählt, Doku laut Liste oben nachgezogen.

## Umsetzungsschritte

1. `SPAET_MINUTEN` und Zeitpunkt-Regel in `filterLage()` (`spaetAt`).
2. Schlüssel `spaet` in `FILTER_DEFAULTS`, `currentFilters()`,
   `clearFilters()`, `anyFilterActive()`, `nonDefaultFilters()`,
   `activeFilterNames()`, `URL_CHIPS`, `writeUrlState()`.
3. Markup: `.filter-row` mit `#fSpaet` unter `#fOpen`, Click-Handler wie
   `#fOpen`.
4. `passt()`: Zeile mit `ohne.spaet`.
5. Leerzustand: Spät-Fall in `updateEmptyState()`, `mode = "spaet"` in
   `emptyAction()`, `ausweg()` rechnet mit `ohne: { spaet: true }`.
6. Tests laut Testplan (Stub für Zählungen, echtes Leaflet für Layout und
   Leistung), Screenshots vorlegen.
7. `CACHE_VERSION`, Doku, Status 🏁.
