# A-12 Standort zuerst

[← Anforderungen](./README.md) · [Prozess](../PROZESS.md)
· Status siehe [Übersicht](./README.md#übersicht)

**User Story:** Als jemand, der jetzt etwas liefern lassen will, möchte ich
gleich beim Öffnen mit einem Tipp sehen, welche liefernden Restaurants in meiner
Nähe sind, damit ich nicht eine Karte der ganzen Region absuchen muss.

**Verfeinert am:** 2026-12-22 (Stand `main` c6ff528, `web/restaurants.json` vom
20.12.2026, 888 Restaurants, davon 67 mit Lieferung)
**Bedient PRD:** §2 Zielnutzer:in („sucht im eigenen Umkreis“), §5 Kernschleife
Schritt 2, §6 („in unter 30 Sekunden ein Restaurant im eigenen Umkreis“)
**Eingeschränkt durch:** [ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md),
[ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md),
[ADR-009](../entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md),
[ADR-011](../entscheidungen/ADR-011-pins-wieder-einheitlich.md),
[ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)

## Ausgangstext

> Ob geliefert wird, hängt vom Ort ab, „In meiner Nähe" ist aber nur ein 📍 in
> der Ecke. Beim ersten Öffnen ein deutlicher Knopf „Zeig mir, was in meiner
> Nähe liefert" – nicht ungefragt nach dem Standort fragen, die Position bleibt
> wie heute im Browser. Liefergebiete stehen nicht in den Daten, die Entfernung
> ist der Ersatz: heute sieht man aus Neureut Lieferanten in Wörth und
> Ettlingen. Die Bedienzeile bleibt bei drei Elementen (ADR-008).

**Nachgemessen am 2026-12-22:**

- „Nur ein 📍 in der Ecke“ stimmt unter 640 px (44 × 44 px, ohne sichtbaren
  Text). Auf dem Desktop trägt der Knopf bereits „📍 In meiner Nähe“.
- „Aus Neureut sieht man Wörth und Ettlingen“ gilt für die **Startansicht**
  (Zoom 12), nicht nach dem Tippen auf 📍: Dann ist der Zoom fest 14.
- **Neu gefunden:** Dieser feste Zoom ist selbst ein Fehler. Am Stadtrand bei
  Stupferich zeigt die Karte danach **0 Pins**, obwohl 5 Restaurants im Umkreis
  von 5 km gerade liefern.
- „Beim ersten Öffnen“ ist ohne Speicherung nicht erkennbar (Entscheidung 2).

## Messung

Echte Seite mit echtem Leaflet, gestellte Uhr und simulierte Standorte.
Entfernung = Luftlinie über `entfernungKm()`, „liefert jetzt“ = Standardfilter.
Die Orte sind je **ein** Punkt im Stadtteil, keine Flächenauswertung; der Punkt
„Stupferich“ liegt am Rand nördlich des Orts.

**Dienstag 19 Uhr** (55 Treffer) und **alle Halbstunden 11:00–21:30 einer Woche:**

| Ort | nächster | dritter | in 1 / 2 / 3 / 5 km | niemand in 2 / 3 / 5 km (Anteil der Zeit) |
|---|---|---|---|---|
| Marktplatz | 0,1 km | 0,2 km | 10 / 22 / 29 / 40 | 0 / 0 / 0 % |
| Südstadt | 0,2 km | 0,6 km | 7 / 16 / 26 / 39 | 0 / 0 / 0 % |
| Mühlburg | 0,2 km | 0,3 km | 7 / 17 / 22 / 35 | 0 / 0 / 0 % |
| Durlach | 0,9 km | 2,4 km | 1 / 2 / 5 / 17 | 5 / 0 / 0 % |
| Rüppurr | 1,8 km | 2,9 km | 0 / 1 / 3 / 31 | 40 / 3 / 0 % |
| Neureut | 1,1 km | 3,7 km | 0 / 2 / 2 / 28 | 21 / 21 / 0 % |
| Waldstadt | 0,5 km | 2,3 km | 1 / 1 / 4 / 22 | 0 / 0 / 0 % |
| Grötzingen | 0,6 km | 2,4 km | 1 / 1 / 4 / 8 | 45 / 1 / 0 % |
| Oberreut | 1,0 km | 2,2 km | 0 / 1 / 14 / 34 | 3 / 0 / 0 % |
| Stupferich | 3,2 km | 4,4 km | 0 / 0 / 0 / 5 | 100 / 88 / 0 % |

**Pins im Bild nach dem Tippen auf den heutigen 📍** (390 × 844, fester Zoom 14):
Marktplatz 14 · Südstadt 13 · Waldstadt 3 · Durlach 2 · Neureut 2 · Stupferich 0.

**Layout des Entwurfs A:**

| Breite | großer Knopf | Ergebniskarte | Befund |
|---|---|---|---|
| 320 | 296 × 48 | 296 × 225 (34 % der Karte) | frei; die Bedienzeile ist hier im Entwurf 96 px hoch, der Knopf liegt nicht in ihr |
| 360 | 336 × 48 | 336 × 184 (28 %) | frei |
| 390 | 366 × 48 | 366 × 184 (28 %) | frei |
| 641 | 318 × 48 | 385 × 135 (25 %) | **Karte überdeckt Attribution und Kartenknöpfe – beim Bau zu lösen** |
| 1280 | 318 × 48 | 432 × 135 (10 %) | frei |

## Andockpunkte im Code

Alles in `web/index.html`:

- **`#nearMe`** in `#mapControls`: Es ist derselbe Knopf, nur mit zwei Größen.
  Es kommt kein zweiter Knopf dazu.
- **`locateMe()`**: Ortung, Standort-Punkt. Ersetzt werden der feste
  `setView(here, 14)`, das sofort geöffnete Popup „Dein Standort“ (es verdeckt
  Pins) und die zwei `alert()`.
- **`listeTreffer`, `entfernungKm()`, `fmtEntfernung()`**: liefern Anzahl,
  nächstes Restaurant und Entfernung. Keine zweite Filterlogik (ADR-013).
- **`renderListe()`, `listeSortierSperre`, `moveend`**: Bezugspunkt der Sortierung.
- **`measureChrome()`**: misst `--footer-h`; daran hängt auch die Ergebniskarte.
- **`insBild()`, `popupMasse()`, `POPUP_OPTS`**: Popups dürfen nicht unter der
  Ergebniskarte landen.
- **`readUrlState()`, `nonDefaultFilters()`**: erkennen Links mit Filter.
- **Fehlt:** Ergebniskarte, Knopfzustand „groß“, passender Kartenausschnitt.
- `scanner.py`, `export.py` und die DB bleiben unberührt.

## Spannung zu Nicht-Zielen — und Auflösung

1. **Keine Speicherung ↔ „beim ersten Öffnen“.** Kein Cookie, kein
   `localStorage`/`sessionStorage`. Aufgelöst: Der Knopf ist bei *jedem* Öffnen
   groß und wird durch die erste eigene Handlung klein. Das ist vertretbar, weil
   er nichts blockiert und nicht weggetippt werden muss.
2. **Position bleibt im Browser.** Sie steht nur in einer Variablen, nie in der
   URL, und wird nicht übertragen. Wie heute lädt die Karte danach Kacheln für
   den gezeigten Ausschnitt; das ändert A-12 nicht.
3. **Kein Lieferversprechen.** Liefergebiete fehlen in den Daten. Die Texte
   nennen Entfernung, nie „liefert zu dir“ oder „liefert im Umkreis von …“ (das
   läse sich als Liefergebiet).
4. **Bedienzeile (ADR-008).** Unverändert drei Elemente; der Knopf liegt in
   `#mapControls`, Geschwister von `#map`.
5. **Standardfilter und Pins (ADR-007, ADR-011).** Beide unverändert. A-12
   filtert nichts weg, sondern wählt den Ausschnitt.

## Entscheidungen (mit Begründung)

Entschieden von der Produktverantwortung am 2026-12-22 anhand von Screenshots.

1. **Variante A: großer Knopf, danach kurze Ergebniskarte.** Deutlich, aber ohne
   Hürde für alle, die ihn nicht brauchen. *Verworfen:* **B Begrüßungskarte**
   (müsste ohne Speicherung bei jedem Besuch weggetippt werden), **C Liste
   zuerst** (verdeckt die halbe Karte), **Mischung** A-Start mit den drei
   nächsten Namen aus B (nicht gewählt).
2. **Groß bei jedem Öffnen, bis man etwas tut.** Klein bleibt er von Anfang an
   bei Links mit Filter oder Suche, bei bereits abgelehntem Standort und wenn
   gerade niemand liefert (dann spricht der Leerzustand aus
   [A-11](./A-11-leere-karte-mit-ausweg.md)). *Verworfen:* Merken im Browser
   (hartes Nicht-Ziel).
3. **„In der Nähe“ endet bei 5 km.** An allen zehn Messpunkten lieferte zwischen
   11 und 22 Uhr immer jemand in 5 km. *Verworfen:* 3 km (Neureut 21 %, Stupferich
   88 % der Zeit leer), 2 km (Grötzingen 45 %, Rüppurr 40 %).

In der Ausarbeitung festgelegt, **nicht einzeln vorgelegt**:

4. **Die Liste zählt ab dem eigenen Standort, bis man die Karte selbst bewegt.**
   Danach gilt wieder die Kartenmitte wie seit A-2. Nötig, weil der Standort
   wegen der Ergebniskarte nicht mehr genau in der Kartenmitte liegt.
5. **Kein automatisches Orten, auch nicht bei schon erteilter Erlaubnis.**
   „Nicht ungefragt“ gilt auch dann, wenn der Browser nicht mehr nachfragt.

Kein neuer ADR: Keine der Entscheidungen ändert die Architektur oder kehrt einen
bestehenden ADR um.

## Umfang / Nicht-Umfang

- **Rein:** großer Knopf mit Regeln, Ergebniskarte, passender Ausschnitt,
  Sortierung ab Standort, eigene Texte statt `alert()`, beide Layout-Pfade.
- **Raus:** Entfernungsfilter, Umkreis-Kreis auf der Karte, Adresseingabe oder
  Geocoding, Liefergebiete, dauerhaftes Verfolgen des Standorts, Merken des
  Standorts, Änderungen an Standardfilter oder Pins.

## Spezifikation

### Der Knopf

- **Groß:** „📍 Zeig mir, was in meiner Nähe liefert“, gefüllt mit `--aktion`,
  Text `--auf-farbe`, mindestens 48 px hoch. Unter 640 px so breit wie der
  Bildschirm minus Ränder, ☰ und Zoom rücken darüber. Auf dem Desktop am
  heutigen Platz unten rechts.
- **Klein:** exakt wie heute.
- **Wird groß**, sobald die Daten geladen sind und alles zutrifft: mindestens ein
  Treffer, Standardfilter ohne Suche/Küche (`!nonDefaultFilters()`), kein
  `nearby=1`, Standort nicht abgelehnt, seit dem Öffnen noch keine Handlung.
  Er startet klein, damit er nie sichtbar zurückspringt.
- **Abgelehnt?** `navigator.permissions.query({ name: "geolocation" })` fragt den
  Browser, ohne einen Dialog auszulösen. Fehlt die Schnittstelle oder scheitert
  sie, gilt „nicht abgelehnt“. Ohne `navigator.geolocation` bleibt er klein.
- **Wird klein** beim Antippen, bei eigener Kartenbewegung (Ziehen, Zoomen), Pin-,
  Listen- oder Feed-Klick, Suche, Filterwechsel und beim Öffnen eines Sheets. Er
  wird bis zum nächsten Laden nicht wieder groß.

### Nach dem Tippen

1. Während der Ortung ist der Knopf klein, hat `aria-busy="true"`, und die Karte
   zeigt „Standort wird gesucht …“. Weitere Tipps lösen keine zweite Ortung aus.
2. Der Ausschnitt zeigt den Standort und die drei nächsten Treffer innerhalb von
   5 km (weniger, wenn es weniger gibt), frei von Bedienzeile und Ergebniskarte,
   höchstens Zoom 15. Liegt keiner in 5 km, zählt der nächste.
3. Der Standort-Punkt bleibt `L.circleMarker`; sein Popup öffnet nur auf Antippen.
4. Die Ergebniskarte nennt den kleinsten Umkreis aus 1, 2, 3, 5 km mit mindestens
   drei Treffern, ~~sonst 5 km~~ sonst den kleinsten, der alle Treffer in 5 km
   enthält (beim Bau korrigiert: ein einziger Treffer in 170 m hieß sonst
   „höchstens 5 km entfernt“).

### Texte

| Fall | Überschrift | Text |
|---|---|---|
| Treffer in 5 km | „7 Restaurants, die jetzt liefern, höchstens 1 km entfernt“ (Einzahl: „1 Restaurant, das jetzt liefert, …“) | „Am nächsten: **Arzum Kebab Haus**, 170 m“ |
| Keiner in 5 km | „Im Umkreis von 5 km ist gerade keiner dabei“ | „Am nächsten: **Pizzeria Napoli**, 7,3 km entfernt.“ |
| Abgelehnt | „Kein Standort – geht auch ohne“ | „Schieb die Karte dorthin, wo du bist. Die Liste sortiert dann ab der Kartenmitte.“ dazu klein: „Erlauben kannst du den Standort in den Einstellungen deines Browsers.“ |
| Zeitüberschreitung / nicht verfügbar | „Standort nicht gefunden“ | wie bei „Abgelehnt“, ohne den Einstellungs-Hinweis |
| Niemand liefert (nachts) | keine Ergebniskarte | Leerzustand aus A-11; die Karte springt trotzdem zum Standort |

- Unter jedem Ergebnis steht klein: „Entfernung ist Luftlinie. Ob bis zu dir
  geliefert wird, weiß nur das Restaurant.“
- Unter 640 px führt „☰ Als Liste, nächste zuerst“ (bzw. „☰ Liste öffnen“) ins
  Listen-Sheet. Auf dem Desktop entfällt der Knopf, solange die Liste offen ist.
- **Andere Filter:** „die jetzt liefern“ steht nur bei „Lieferung“ **und** „Jetzt
  geöffnet“. Sonst neutral: „7 Treffer, höchstens 1 km entfernt“.
- Alle Zahlen kommen aus den geladenen Daten.

### Die Ergebniskarte

- Geschwister von `#map`, neutrale Fläche (`--panel`), keine `--zustand-*`-Farbe.
- Schließt über ✕ (44 × 44 px), Escape, beim Öffnen eines Sheets und eines Popups.
  Bei eigener Kartenbewegung bleibt sie stehen; ihre Zahlen gelten weiter ab dem
  Standort.
- Ändert sich ein Filter, wird sie neu gerechnet; bei 0 Treffern verschwindet sie.
- Flüchtig wie die Sheets: keine Speicherung, kein URL-Parameter.

### Randfälle & Fehlerbehandlung

| Fall | Verhalten |
|---|---|
| Standort weit weg (~~nächster Treffer~~ nächstes erfasstes Restaurant > 25 km, damit es auch nachts und mit Filter stimmt) | Karte bleibt bei Karlsruhe, Überschrift „Du bist gerade weit weg von Karlsruhe“, keine Ergebniszahlen |
| `?nearby=1` (App-Verknüpfung) | ortet wie heute sofort, aber die Auswertung wartet, bis die Daten da sind |
| Daten nicht ladbar | Knopf bleibt klein, 📍 zentriert nur die Karte |
| Restaurant ohne Koordinaten | steht nicht in `listeTreffer`, zählt nicht |
| Drehen / Breite über 640 px hinweg | Ergebniskarte bleibt, Position neu gemessen |
| Große Schrift, 320 px | Knopftext darf umbrechen, nichts wird abgeschnitten |
| 641 bis rund 800 px mit offener Liste | Ergebniskarte überdeckt weder Attribution noch Kartenknöpfe (im Entwurf bei 641 px verletzt) |
| Offline | Ortung und Ergebnis funktionieren mit gespeicherten Daten |

### Datenmodell / Persistenz

Keine Änderung. Die Position lebt in einer Variablen bis zum Neuladen.

### Barrierefreiheit

- Der zugängliche Name des Knopfs enthält in beiden Größen den sichtbaren Text.
- Nach dem Tippen wandert der Fokus auf die Überschrift der Ergebniskarte
  (`tabindex="-1"`); beim Schließen zurück auf `#nearMe`.
- „Standort wird gesucht …“ wird über `role="status"` vorgelesen, ~~Fehler
  ebenso~~ Fehler über den Fokus auf der Überschrift (sonst doppelt).
- `prefers-reduced-motion`: Größenwechsel ohne Animation.

### Testplan

Playwright mit **echtem Leaflet** bei 320, 360, 390, 641, 800 und 1280 px:

1. Knopf groß im Standard; klein bei `?delivery=0`, `?q=…`, `?nearby=1`, bei
   abgelehntem Standort und nachts (0 Treffer).
2. Jede Handlung aus „Wird klein“ einzeln; danach nie wieder groß.
3. Ohne Tippen wird `getCurrentPosition` **nie** aufgerufen, auch bei erteilter
   Erlaubnis nicht.
4. Zehn Messpunkte oben: Die bis zu drei nächsten liegen frei im Bild; Stupferich
   zeigt mindestens 3 Pins statt 0.
5. Jede Textzeile der Tabelle, auch Einzahl und neutrale Fassung.
6. Überdeckung per `getBoundingClientRect` und `elementFromPoint`: Attribution,
   Fußzeile, Zoom, ☰, 📍, Bedienzeile.
7. Liste: monoton ab Standort, nach Ziehen ab Kartenmitte (Leaflets Nachlauf
   abwarten).
8. Netzwerk: Die Koordinaten stehen in keiner URL; Speicher und Cookies bleiben leer.
9. Screenshots beider Pfade an die Produktverantwortung **vor** der Doku. Ein Test
   auf einem echten Handy (Erlaubnisdialog, iOS und Android) steht aus.

### Doku-Auswirkungen

`DATENSCHUTZ.md` und `web/datenschutz.html` (neuer Knopftext), `README.md`,
`docs/UMGESETZT.md`, `CLAUDE.md`, `CACHE_VERSION` in `web/sw.js`.

## Definition of Done

- [x] Knopf erscheint und schrumpft nach den Regeln oben, in beiden Pfaden.
- [x] Kein Orten ohne Tippen (außer `?nearby=1` wie heute).
- [x] An allen zehn Messpunkten liegen die bis zu drei nächsten Treffer in 5 km frei im Bild.
- [x] Alle fünf Fälle der Texttabelle, kein `alert()` mehr für den Standort.
- [x] Kein Text verspricht eine Lieferung bis zur Position.
- [x] Attribution und Fußzeile bei allen Testbreiten frei, auch bei 641 px.
- [x] Bedienzeile drei Elemente, `FILTER_DEFAULTS` und Pins unverändert.
- [x] Nichts gespeichert, Position in keiner Anfrage und keiner URL.
- [x] `python3 -m unittest discover -s tests -v` grün, `CACHE_VERSION` erhöht.
- [x] Screenshots von der Produktverantwortung bestätigt, Doku nachgezogen.

## Umsetzung (2026-12-22)

Gebaut in `web/index.html`: `knopfGross()`/`knopfKlein()`, `locateMe()`,
`ortAuswerten()`, `naheAuswerten()`, `ausschnitt()`, `karteVonHand()`. `ausschnitt()`
misst, was über der Karte liegt, und nimmt den größten Zoom, bei dem die Ziele frei
liegen. Zwischen 641 und 1180 px steht die Ergebniskarte über den Kartenknöpfen.
Meldet der Browser 20 s lang nichts (weggewischter Dialog), wird 📍 wieder bedienbar.

Geprüft mit echtem Leaflet und simulierten Standorten: 277 Prüfungen, darunter die
zehn Messpunkte bei 360, 390 und 1280 px, dazu Stichproben bei 320, 641, 800, 1000
und 1181 px. Die bis zu drei nächsten Pins liegen überall frei, Attribution und
Fußzeile auch. ~~**Unbestätigt:** echtes Handy.~~ Auf einem echten Handy von der
Produktverantwortung am 2026-12-22 bestätigt; Gerät und Browser sind nicht
festgehalten, iOS **und** Android sind also nicht beide belegt.
Screenshots am 2026-12-22 von der Produktverantwortung bestätigt.

## Umsetzungsschritte

1. `locateMe()` trennen: Ortung, Auswertung, Ausschnitt; `alert()` ersetzen.
2. Bezugspunkt der Liste (Standort bis zur eigenen Kartenbewegung).
3. Ergebniskarte mit Texten, Fokus und Schließen; zuerst mobil, dann 641 px aufwärts.
4. Knopfzustand „groß“ mit seinen Regeln.
5. Testplan, Screenshots vorlegen, dann Doku und `CACHE_VERSION`.
