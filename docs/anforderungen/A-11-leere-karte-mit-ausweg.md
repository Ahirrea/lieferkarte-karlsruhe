# A-11 Leere Karte mit Ausweg

[← Anforderungen](./README.md) · [Prozess](../PROZESS.md)
· Status siehe [Übersicht](./README.md#übersicht)

**User Story:** Als jemand, der nachts oder früh morgens die Karte öffnet und
„Liefert jetzt" leer vorfindet, möchte ich erfahren, ab wann wieder geliefert
wird und wer jetzt schon geöffnet hat, um ohne Rätselraten zu entscheiden: warten,
anrufen oder abholen.

**Verfeinert am:** 2026-12-20 · **Umgesetzt am:** 2026-12-21 (siehe
[„Umsetzung"](#umsetzung-2026-12-21))
**Bedient PRD:** „Kernschleife" Schritt 1 („muss ohne Interaktion nützlich
sein") · „Erfolgskriterien": in unter 30 Sekunden ein bestellbares Restaurant
**Eingeschränkt durch:** [ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)
(der Standard bleibt „Liefert jetzt", kein automatischer Rückfall, „unbekannt"
ist nie „nein", der Leerzustand darf nie wegfallen) ·
[ADR-004](../entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md) (ein
einziger, konservativer Parser) ·
[ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md)
(Bedienzeile hat drei Elemente, `#empty` liegt in `#map` mit
`pointer-events: none`) ·
[ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)
(der Leerzustand der Liste übernimmt Text und Knopf von `#empty`) · neu:
[ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)
(`vorgeschlagen`)

## Ausgangstext (Review 2026-12-20, Zeile in der Übersicht)

> In der Woche vom 14. bis 20.12. zeigte die Startansicht in **23 von 168
> Stunden** null Treffer (Median 25, höchstens 61; gezählt zur halben Stunde
> mit der seiteneigenen `render()`). Der Leerzustand kennt nur „alles oder
> nichts". Besser ein Ausweg aus den Daten, etwa „Ab 11:30 liefern wieder …"
> oder „Jetzt offen mit Abholung: …". Lässt ADR-007 stehen; A-20 wäre die
> Variante, die es umkehrt.

## Nachmessung (2026-12-20)

Gemessen mit der **seiteneigenen** Logik: die unveränderte `web/index.html` mit
echtem Leaflet 1.9.4 (unpkg erreichbar, Kacheln durch ein 1×1-PNG ersetzt) gegen
`web/restaurants.json` (888 Restaurants, Stand 2026-12-20 11:43 UTC). Die Uhr
wurde im Browser per Ersatz-`Date` gestellt, sodass `berlinNow()` und
`openStateNow()` unverändert liefen. Es gab keinen zweiten Parser in Python.
Woche: Mo 14.12. 00:00 bis So 20.12. 24:00 (MEZ), alle 30 Minuten
`render()` mit dem Standardfilter, dazu ein minutengenauer Verlauf.

**Leere Stunden.** 23 von 168 Stunden bestätigt. Zur vollen und zur halben Stunde
sind es je 23 von 168, minutengenau **1380 Minuten = 23,0 h**. Die
Lücken liegen fest:

| Tag | leer | ab ≥ 1 liefernd | ab ≥ 3 | ab ≥ 10 |
|---|---|---|---|---|
| Mo–Do (je) | 03:00–07:00 | 07:00 (1) | 10:00 (4) | 11:00 (29–34) |
| Sa | 03:00–10:00 | 10:00 (2) | 10:30 (4) | 11:00 (24) |
| Fr, So | nie leer (Minimum 1) | | | |

Das eine Restaurant um 07:00 ist ein Catering-Bistro in der Metro
(`Mo-Fr 07:00-16:00`). Ein Satz „ab 7:00 liefert wieder eins" stimmt also, hilft
aber kaum: erst ab 11:00 hat man echte Auswahl. Daraus folgt Entscheidung 2.

**Median: ~~25~~ → 20.** Zu jeder halben Stunde gemessen sind die beiden
mittleren Werte 15 und 25, der Median ist also **20**; über alle 336 Halbstunden
ist er **17**. Das Maximum **61** stimmt. (Die Verteilung hat ein Loch: 82
der 168 Halbstundenwerte liegen bei 0–8 Treffern, keiner zwischen 9 und 13. Deshalb springt der Median
schon bei kleinen Zählunterschieden zwischen 15 und 25.)

**Was ein Ausweg in den 46 leeren Halbstunden zeigen würde:**

| Ausweg | verfügbar | Treffer (wenn verfügbar) |
|---|---|---|
| „ab wann wieder liefernd" | **46 von 46** | nach 30–420 min |
| jetzt geöffnet, Lieferung **unbekannt** | 38 von 46 | 1–41 |
| jetzt geöffnet, Lieferung **nein** | 2 von 46 (Sa 09:00/09:30) | 3 |
| jetzt geöffnet **mit Abholung** | 20 von 46 | meist 1–2, Sa-Vormittag bis 24 |
| **gar nichts** geöffnet (laut hinterlegten Zeiten) | 8 von 46 | – |

Die Abholung-Treffer sind fast vollständig eine Teilmenge der „Lieferung
unbekannt"-Treffer (bei 20 von 23 bzw. 21 von 24 ist `delivery` ungetaggt).
Ein eigener Abholung-Ausweg bringt also kaum etwas Neues und fehlt in 26 von
46 Fällen.

**Eine Ungenauigkeit im heutigen Text.** „Das heißt nicht, dass nichts geöffnet
hat" stimmt in 8 der 46 leeren Halbstunden nicht (Mo–Do 05:00–06:00): dann hat
laut den hinterlegten Öffnungszeiten kein einziges Restaurant geöffnet. A-11
korrigiert das mit.

**Lieferanten ohne Zeit.** Von den 67 als liefernd getaggten haben 2 keine
`opening_hours`, bei 1 ist die Angabe nicht auswertbar. Diese 3 erscheinen bei
„Liefert jetzt" nie und können auch in „ab wann wieder" nicht vorkommen. Das ist
konsequent nach ADR-004 und wird nicht geändert.

## Andockpunkte im Code

Alles in `web/index.html`; Pipeline, DB und JSON bleiben unberührt.

- **`updateEmptyState(shown)`** (heute ab Zeile ~2205): drei Modi über
  `$emptyReset.dataset.mode`, nämlich `filter` und `suche` (F4, mit Suchtext)
  sowie `alles`. Der neue Ausweg ersetzt nur den Zweig `alles`, und auch den nur
  bei aktivem „Jetzt geöffnet". Die Suchmodi aus F4 bleiben, wie sie sind.
- **`emptyAction()`**: verzweigt nach `dataset.mode`. Es kommt ein Modus
  `offen` dazu (Lieferung/Abholung aus, Küche und „Jetzt geöffnet" bleiben).
  Danach geht der Fokus wie bisher in die Suche.
- **`#empty`** (HTML ~1040, CSS ~426–455, mobil ~753): `<p>` plus **ein**
  `<button>`. Es kommt ein **zweiter** Knopf dazu. Beide brauchen
  `pointer-events: auto`, der Container bleibt `none`.
- **`renderListe()`**, leerer Zweig: kopiert `$emptyText`/`$emptyReset`
  nach `#listeLeer`. Dort kommt der zweite Knopf ebenfalls dazu (ADR-013).
- **`openStateNow(raw)`**, `berlinNow()`, `parseIntervals()`, `expandDays()`:
  Der Parser und die Auswertung „jetzt" stecken heute in **einer** Funktion, und
  die Uhrzeit wird darin über `new Date()` fest verdrahtet. Für „ab wann wieder"
  fehlt genau das: ein Zeitpunkt als Parameter. Siehe
  [Zeitparameter](#zeitparameter-für-openstatenow-vorarbeit-für-a-15-und-den-backlog).
- **`FILTER_DEFAULTS`** bleibt `{ delivery: true, takeaway: false, open: true }`
  und wird nicht angefasst (ADR-007).
- **`activeFilterNames()`**, **`matchesSearch()`**, **`cuisinesOf()`**: werden
  für die Kandidatenmenge wiederverwendet. Es gibt keine eigene Filterlogik,
  dazu unten mehr.

## Spannung zu Nicht-Zielen und ADRs, mit Auflösung

1. **ADR-007, „Automatischer Rückfall … verworfen".** Ein Leerzustand, der von
   selbst auf „Jetzt geöffnet" umschaltet, wäre genau der verworfene Rückfall:
   Chips und Karte würden auseinanderlaufen. **Auflösung:** Der Ausweg ist ein
   **Angebot**, ein Knopf. Erst der Klick ändert die Chips, sichtbar und
   in der URL (`?delivery=0`). Der Standard bleibt unverändert.
2. **ADR-007, „unbekannt ist nie nein".** Ein Knopf „Geöffnete zeigen" darf
   nicht nahelegen, diese Läden lieferten. **Auflösung:** Der Text sagt
   ausdrücklich „ob sie liefern, ist nicht hinterlegt", mit gerechneter Zahl.
   Sind darunter sicher nicht liefernde (`delivery === false`, gemessen 2 von 46
   Fällen), nennt der Text das getrennt. Die Liste und das Popup zeigen danach
   ohnehin „Lieferung: unbekannt" bzw. „nein".
3. **ADR-007, „Der Leerzustand darf nie wieder entfernt werden" und „Alle
   Restaurants" als Ausweg.** **Auflösung:** „Alle Restaurants zeigen"
   bleibt als zweiter Knopf erhalten. A-11 ergänzt, es ersetzt nichts.
4. **ADR-004, ein Parser.** „Ab wann wieder" braucht Öffnungszeiten zu einem
   anderen Zeitpunkt. Eine zweite Auswertung, in JS oder Python, würde
   auseinanderlaufen. **Auflösung:** `openStateNow()` wird in Parser und
   Auswertung zu einem Zeitpunkt getrennt. Die Regeln bleiben Zeichen für
   Zeichen dieselben ([ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)).
5. **ADR-008, drei Elemente in der Bedienzeile.** **Kein Konflikt:** Der
   Ausweg lebt in `#empty`, nicht in der Bedienzeile. Zu beachten ist
   die bewusste Ausnahme, dass `#empty` **in** `#map` liegt: der Container
   bleibt `pointer-events: none`, nur die beiden Knöpfe bekommen `auto`. Ein
   zweiter Knopf darf unter 640 px nicht unter die Bedienzeile (`--kopf-h`) oder
   über `#mapControls` rutschen.
6. **ADR-013, die Liste hat keine eigene Logik.** Die Kandidatenmenge für „ab
   wann wieder" sind die Restaurants, die alle Filter **außer** „Jetzt geöffnet"
   bestehen. **Auflösung:** `render()` sammelt diese Menge in derselben
   Schleife mit, und zwar genau an der Stelle, an der heute `f.open` greift.
   Es gibt keine zweite Filterauswertung, und die Liste übernimmt beide Knöpfe
   von `#empty`.
7. **PRD-Nicht-Ziele.** Nichts wird gespeichert, kein Server, kein Tracking.
   Alles wird im Browser aus `restaurants.json` gerechnet. **Kein Konflikt.**
8. **A-20 als verworfene Alternative** (siehe Entscheidungen): Der Standard
   „Jetzt geöffnet" würde den Leerzustand fast abschaffen, kehrt aber ADR-007
   um. Die Produktverantwortliche hat am 2026-12-20 entschieden, dass ADR-007
   stehen bleibt. A-20 bleibt in der Übersicht als `💡 Idee` stehen und wird
   durch A-11 nicht entschieden.

## Entscheidungen (mit Begründung)

Am 2026-12-20 von der Produktverantwortlichen entschieden, alle drei
entsprechend der Empfehlung:

1. **Ausweg: Zeitpunkt plus „Geöffnete zeigen".** Der Text nennt „ab wann
   wieder", der erste Knopf heißt **„N geöffnete zeigen"** und schaltet nur die
   Fähigkeitsfilter (Lieferung, Abholung) ab. Der zweite Knopf bleibt
   **„Alle Restaurants zeigen"**. Ist jetzt nichts geöffnet (N = 0), entfällt der erste
   Knopf.
   *Begründung:* Den Zeitpunkt gibt es in 46 von 46 Fällen, „geöffnet" in 38 von
   46, und dort ist er der stärkste Sofort-Ausweg (bis 41 Treffer).
   *Verworfen:* **Nur Zeitpunkt**: lässt den Nutzer mit „alles oder nichts"
   zurück, obwohl in 38 Fällen etwas offen ist. **Zeitpunkt plus Abholung**:
   fehlt in 26 von 46 Fällen, und wo es ihn gibt, ist er fast vollständig in
   „geöffnet" enthalten.
2. **Zeitangabe in zwei Stufen.** „Ab 7:00 Uhr liefert wieder 1 Restaurant,
   ab 11:00 Uhr sind es 34." Die erste Stufe ist der früheste Zeitpunkt mit
   mindestens einem Treffer, die zweite der früheste mit mindestens
   `AUSWEG_SCHWELLE = 10`. Fallen beide zusammen oder wird die Schwelle in 7
   Tagen nicht erreicht, gibt es nur einen Satz.
   *Begründung:* Mo–Do ist der erste Zeitpunkt ein einzelnes Catering-Bistro um
   07:00; erst um 11:00 gibt es Auswahl (29–34). Nur einer der beiden Sätze
   wäre entweder dürftig oder verschwiege die Frühen.
   *Verworfen:* **Nur der erste Zeitpunkt** (dürftig), **nur ab Schwelle**
   (verschweigt die Einzelnen, die man vielleicht gerade sucht).
3. **Umfang: jede Filterkombination mit „Jetzt geöffnet", ohne Suchtext.** Auch
   „Thai + Liefert jetzt" oder „Abholung + Jetzt geöffnet" bekommen den Ausweg.
   „Ab wann" wird über die Restaurants gerechnet, die alle übrigen Filter
   bestehen. Ist Lieferung an, heißt es „liefert/liefern", sonst „hat/haben
   geöffnet". Mit Suchtext gelten weiter die F4-Modi `filter`/`suche`.
   *Begründung:* Derselbe Mechanismus, kein Sonderfall für den Standard. Ein
   Leerzustand, der bei Thai anders redet als ohne, wäre schwerer zu verstehen.
   *Verworfen:* **Nur Standardfilter**: kleiner, lässt aber alle Kombinationen
   mit Küche beim alten Text.

**Verworfene Alternative auf Produktebene: A-20 (Standard „Jetzt
geöffnet").** Würde die leeren Stunden von 23 auf die Zeiten senken, in denen
gar nichts offen hat (in dieser Messung 8 von 46 Halbstunden). Es kehrt aber
ADR-007 um. Die Karte wäre dann ein Öffnungszeiten-Verzeichnis, kein
Lieferwerkzeug. Die Produktverantwortliche hat entschieden, ADR-007 stehen zu
lassen.

**Verworfen ohne Rückfrage (nicht entscheidungsrelevant):** ein Knopf „zeig,
wer ab 11:00 liefert" als Vorschau auf einen späteren Zeitpunkt. Das wäre ein
Zeit-Filter und gehört zu [A-15](./README.md) („Spät noch offen"). A-11 legt
dafür nur die Grundlage.

## Zeitparameter für `openStateNow()` (Vorarbeit für A-15 und den Backlog)

Festgehalten, weil drei Vorhaben dieselbe Vorarbeit brauchen: **A-11** („ab
wann wieder"), **A-15** („Spät noch offen", „Sonntag offen") und der
Backlog-Punkt **„Jetzt geschlossen – öffnet wieder um 16:30"**. Alle drei
fragen dieselben Öffnungszeiten zu einem anderen Zeitpunkt als „jetzt" ab.
Wer das je für sich baut, hat danach drei Parser.

Die Aufteilung ([ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)):

```js
// Parser: die heutigen Regeln aus openStateNow(), unverändert, ohne Uhr.
// -> null (nicht auswertbar) | { immer: true } (24/7) | { nie: true } (off)
//    | { byDay: {1..7: [{s,e}]} }
function parseOpeningHours(raw) { … }

// Auswertung zu einem Zeitpunkt in Berliner Wandzeit: { day: 1..7, minutes }.
// Enthält die heutige Logik für Über-Mitternacht und Vortags-Ausläufer.
function openStateAt(parsed, at) { … }  // -> true | false | null

// berlinNow() bekommt das Datum als Parameter, Standard bleibt „jetzt".
function berlinNow(date = new Date()) { … }

// Der bisherige Name bleibt: die drei Aufrufstellen (Popup, render(),
// Liste) ändern sich nicht.
function openStateNow(raw, at = berlinNow()) {
  return openStateAt(parseOpeningHours(raw), at);
}

// Neu für A-11: frühester Zeitpunkt (≤ 7 Tage), ab dem mindestens k der
// Kandidaten geöffnet haben – je Schwelle. Die Zahl kann nur an einem
// Intervallbeginn steigen; geprüft wird deshalb nur dort, mit openStateAt().
function naechsteOeffnungen(kandidaten, at, schwellen) { … } // -> [{ at, n } | null]
```

Regeln für die Umsetzung:

- **Die Parser-Regeln wandern, sie werden nicht neu geschrieben.** Der
  Rest-Check (Ziffern, Tageskürzel oder `off` zwischen den Regeln → `null`),
  `PH`/`SH` → `skip` und „spätere Regel überschreibt frühere" bleiben, wie sie
  sind.
- **Wandzeit, keine Epoch-Rechnung.** `at` ist `{ day, minutes }` in
  Europe/Berlin. Für die Zukunft wird in Wandzeit weitergezählt (Tag + 1,
  Minuten 0). Bei der Zeitumstellung ist die Anzeige deshalb immer die
  Ortszeit auf dem Schild. Die Umstellung fällt auf Sonntag 02:00/03:00, und
  Sonntage hatten in der Messung keine leeren Stunden.
- **Kein Zeit-Cache** (wie bisher, „der Zustand soll minutengenau stimmen").
  Ein Parse-Cache je Restaurant ist erlaubt, wenn die Messung beim Bau ihn
  braucht. Gefordert ist er nicht.
- `PH` bleibt unauswertbar. An Feiertagen kann „ab wann wieder" genauso
  danebenliegen wie heute „jetzt geöffnet". Diese Lücke ist bekannt (ADR-004)
  und wird nicht neu eröffnet.

## Umfang / Nicht-Umfang

- **Rein:**
  - Refactoring `openStateNow()` → `parseOpeningHours()` + `openStateAt()`,
    `berlinNow(date)` und `naechsteOeffnungen()`, verhaltensgleich.
  - Neuer Leerzustand für alle Filterkombinationen mit „Jetzt geöffnet" ohne
    Suchtext: Text mit ein- oder zweistufigem „ab wann", gerechneter Zahl der
    jetzt Geöffneten samt Lieferstatus und zwei Knöpfen.
  - Neuer `emptyAction`-Modus `offen`.
  - Zweiter Knopf in `#empty` und `#listeLeer`, beide Layout-Pfade.
  - Korrektur des Satzes „Das heißt nicht, dass nichts geöffnet hat" für die
    Fälle, in denen tatsächlich nichts geöffnet hat.
- **Raus:**
  - Den Standardfilter ändern (ADR-007; A-20 bleibt Idee).
  - Vorschau auf einen späteren Zeitpunkt, Zeit-Filter-Chips (A-15).
  - „Öffnet wieder um …" im Popup oder in der Liste (Backlog-Punkt). Den nutzt
    die neue Funktion später mit, er ist aber nicht Teil von A-11.
  - Ein Leerzustand, der sich mit der Zeit selbst aktualisiert. Die Seite
    rechnet heute nirgends periodisch neu, auch `#count` nicht. Wer die Seite
    über 07:00 hinweg offen lässt, sieht den alten Text, bis er etwas
    anklickt. Das ist dasselbe Verhalten wie heute bei „jetzt geöffnet".
  - Abholung als eigener Ausweg (Entscheidung 1).
  - Änderungen an Pipeline, DB oder JSON.

## Spezifikation

### UX-Ablauf und Zustände

Voraussetzung: `shown === 0`, Daten geladen, **„Jetzt geöffnet" an, Suchfeld
leer**. Sonst gilt der bisherige Leerzustand unverändert (F4-Modi mit
Suchtext, „Keine Treffer für die gewählten Filter." ohne „Jetzt geöffnet").

Daraus gerechnet (alles in der `render()`-Schleife bzw. danach aus deren Ergebnis):

- `K`: die Kandidaten, die alle Filter **außer** „Jetzt geöffnet" bestehen.
- `stufen = naechsteOeffnungen(K, jetzt, [1, AUSWEG_SCHWELLE])`
- `G`: Restaurants, die alle Filter **außer** Lieferung, Abholung und „Jetzt
  geöffnet" bestehen **und** jetzt sicher geöffnet sind (also die Treffer nach
  einem Klick auf den ersten Knopf). Davon `G_unbekannt` (`delivery == null`) und
  `G_nein` (`delivery === false`).
- Der erste Knopf wird nur angeboten, wenn Lieferung oder Abholung an ist und
  `G > 0`. Sonst würde er nichts ändern.

**Textbausteine** (Beispiel Standardfilter, Mo 04:00):

1. Lage: „Gerade liefert kein erfasstes Restaurant." Ohne Lieferfilter heißt
   es „Gerade hat keines der gefilterten Restaurants geöffnet."
2. Zeitpunkt (falls `stufen[0]`): „Ab 7:00 Uhr liefert wieder 1 Restaurant, ab
   11:00 Uhr sind es 34." Bei einer Stufe: „Ab 11:00 Uhr liefern wieder 34
   Restaurants." Liegt der Zeitpunkt nicht heute, wird „morgen" bzw.
   „am Montag" davorgesetzt. Ohne Lieferfilter: „hat/haben … geöffnet".
3. Geöffnete (falls der erste Knopf angeboten wird): „Geöffnet haben jetzt 5 –
   ob sie liefern, ist in OpenStreetMap nicht hinterlegt." Ist `G_nein > 0`:
   „Geöffnet haben jetzt 44. Bei 41 davon ist nicht hinterlegt, ob sie liefern,
   3 liefern nicht." Ist `G = 0` und Lieferung an: „Laut den hinterlegten
   Öffnungszeiten hat gerade kein Restaurant geöffnet." Dieser Satz ersetzt das
   hier falsche „Das heißt nicht, dass nichts geöffnet hat".
4. Ohne `stufen[0]` (in 7 Tagen öffnet kein Kandidat, etwa eine seltene Küche
   ohne Zeiten) entfällt Baustein 2. Baustein 1 und der Hinweis auf die
   Datenlage (heutiger Satz mit gerechnetem Anteil) bleiben.

Zahlen und Anteile werden **immer aus den Daten gerechnet**, nie als Text
festgeschrieben (F6, CLAUDE.md). Uhrzeiten werden ohne führende Null und mit
„Uhr" geschrieben („7:00 Uhr").

**Knöpfe:**

| Knopf | sichtbar | Aktion | Modus |
|---|---|---|---|
| „N geöffnete zeigen" (primär, `--aktion` gefüllt) | Lieferung oder Abholung an **und** `G > 0` | Lieferung und Abholung aus, Küche und „Jetzt geöffnet" bleiben, `render()`, Fokus in die Suche | `offen` |
| „Alle Restaurants zeigen" (sekundär: Umriss `--aktion`, Text `--aktion`) | immer | `clearFilters()` wie heute | `alles` |

Ohne ersten Knopf wird der zweite wieder primär gezeichnet (heutiges Bild).

### Interaktion mit Bestehendem

- **URL:** Der erste Knopf ändert Chips, `writeUrlState()` schreibt danach
  `?delivery=0` (Standard ist `1`). Es gibt keine neuen Parameter.
- **`#reset` / Filter-Pill / `data-active`:** reagieren wie bei jedem
  Chip-Wechsel. Es ist keine Sonderbehandlung nötig.
- **Liste (ADR-013):** `#listeLeer` übernimmt Text **und beide** Knöpfe
  (Beschriftung, Sichtbarkeit, primär/sekundär). Beide rufen
  `emptyAction(mode)` mit ihrem eigenen Modus auf.
- **`emptyAction`:** bekommt den Modus als Argument statt aus einem einzelnen
  `dataset.mode` zu lesen. Zwei Knöpfe, zwei Modi.
- **Sheets:** unberührt. Der Leerzustand liegt weiterhin über der Karte, unter
  offenen Sheets.

### Datenmodell / Persistenz

Keins. Es wird nichts gespeichert, kein `localStorage`, nichts Neues in der URL.
`restaurants.json` bleibt unverändert.

### Externe Abhängigkeiten und Fallback

Keine neuen. Fehlen bei allen Kandidaten Öffnungszeiten, entfällt Baustein 2.
Der Leerzustand fällt dann auf den heutigen Text zurück.

### Randfälle und Fehlerbehandlung

- **Über Mitternacht:** Ein Kandidat mit `Fr 20:00-04:00` ist Sa 02:00 offen
  (Vortags-Ausläufer). `naechsteOeffnungen` prüft mit `openStateAt`, die Regel
  kommt also mit.
- **Nächster Zeitpunkt an einem anderen Tag:** Präfix „morgen"/„am <Wochentag>".
  Horizont 7 Tage (Öffnungszeiten sind wöchentlich). Darüber gibt es keinen
  Satz.
- **Schwelle nie erreicht** (z. B. Thai + Liefert jetzt): nur Stufe 1.
- **Stufe 1 = Stufe 2** (öffnen zur selben Minute gleich zehn oder mehr,
  in der Messwoche nicht vorgekommen): nur ein Satz mit dieser Zahl.
- **`delivery === false` unter den Geöffneten:** getrennt genannt (Baustein 3).
- **Nichts geöffnet** (`G = 0`): kein erster Knopf, Text sagt es ehrlich.
- **Seite bleibt offen, Zeit vergeht:** kein Selbst-Update (siehe „Raus").
- **Feiertag:** `PH` wird nicht ausgewertet. Die Vorhersage kann wie heute
  „jetzt geöffnet" danebenliegen (ADR-004).
- **`businessStatus` ≠ OPERATIONAL:** wird heute von `render()` nicht gefiltert
  und hier auch nicht. Die Kandidaten folgen exakt `render()`.

### Barrierefreiheit

- Beide Knöpfe sind echte `<button>`, in DOM-Reihenfolge erst der primäre, dann
  „Alle". Beide sind über die Tastatur erreichbar, mindestens 44 px hoch
  auf Mobil (wie die Bedienzeile).
- Nach dem Klick fällt der Fokus nicht ins Leere, sondern geht in die Suche
  (wie heute).
- Die Beschriftung enthält die Zahl („5 geöffnete zeigen"), damit sie ohne den
  Absatz davor verständlich ist.
- Farbe trägt nichts allein: primär/sekundär unterscheiden sich über
  Füllung vs. Umriss (ADR-009), Kontrast ≥ 4,5:1 für Text, ≥ 3:1 für den Umriss.

### Testplan

Playwright, **echtes Leaflet** (unpkg ist in dieser Umgebung erreichbar; sonst
vendort per npm, CLAUDE.md), Uhr per Ersatz-`Date` gestellt wie in der
Nachmessung. Die Prüfskripte bleiben außerhalb des Repos (Scratchpad), wie
bei A-2.

1. **Verhaltensgleichheit des Refactorings:** für alle 888 Restaurants × 336
   Halbstunden der Messwoche liefert das neue `openStateNow(raw)` **dasselbe**
   wie das alte (Kopie der alten Funktion im Prüfskript), plus synthetische
   Fälle: `24/7`, `off`, `Fr 20:00-04:00` (Sa 02:00), `Mo-Fr 12:00-14:00
   17:00-22:00 off`, `PH off`, `18:30+` (→ `null`), Rest-Check-Fälle.
2. **`naechsteOeffnungen` gegen Minuten-Scan:** für alle 46 leeren Halbstunden
   gleich dem minutengenauen Scan der Nachmessung (Mo–Do 07:00/1 und 11:00/29–34,
   Sa 10:00/2 und 11:00/24).
3. **Texte und Knöpfe:** Mo 04:00 (Stufen 7:00/11:00, 1 geöffnet, erster Knopf
   „1 geöffnete zeigen"), Mo 05:00 (nichts offen, nur „Alle", Satz „Laut den
   hinterlegten Öffnungszeiten …"), Sa 09:00 (44 geöffnet, davon 3 „nein"),
   Thai + Liefert jetzt nachts (Kandidatenmenge nur Thai), „Abholung + Jetzt
   geöffnet" (Wortwahl „geöffnet", nicht „liefert"), mit Suchtext (F4-Modi
   unverändert).
4. **Knopf „N geöffnete zeigen":** danach `#count` = N, Chips Lieferung und
   Abholung aus, „Jetzt geöffnet" an, URL `?delivery=0`, Fokus in `#search`.
5. **Layout in beiden Pfaden (1280 px und 360 px):** `elementFromPoint` in der
   Mitte beider Knöpfe trifft den Knopf. Die Karte daneben bleibt ziehbar
   (Container `pointer-events: none`). Keine Überlappung mit der Bedienzeile,
   `#mapControls` und der Fußzeile (`getBoundingClientRect`). Dazu **echte
   Screenshots** beider Pfade, die der Produktverantwortlichen vor dem
   Doku-Nachzug vorgelegt werden (Lehre aus A-5).
6. **Liste:** `#listeLeer` zeigt denselben Text und dieselben Knöpfe, beide
   funktionieren (Sheet mobil, Panel Desktop).
7. **Tempo:** Leerzustand-Berechnung bei 4× CPU-Drosselung, aufgewärmt (20
   Läufe, Median von 20). Ziel < 5 ms; `render()` im Standardfilter bleibt
   in der Größenordnung von heute (3,3 ms real, A-6).
8. `python3 -m unittest discover -s tests -v` grün (Pipeline unberührt, aber
   Pflicht laut DoD).

### Doku- und Backlog-Auswirkungen

- `docs/anforderungen/README.md`: Zeile A-11 (Status, Median-Korrektur). Bei 🏁
  auch die A-15-Zeile („Vorarbeit liegt mit A-11") und der Absatz zu A-11/A-20.
- `docs/BACKLOG.md`: Punkt „öffnet wieder um 16:30" bekommt den Verweis auf
  `naechsteOeffnungen`/`openStateAt`.
- `docs/TECHNICAL.md`: Abschnitt zu Öffnungszeiten um die neue Aufteilung
  ergänzen.
- `docs/UMGESETZT.md`, Root-`README.md` („Bereits umgesetzt"), `CLAUDE.md`
  (Absatz „Jetzt geöffnet exists only in JavaScript": jetzt mit Zeitparameter).
- ADR-015 `vorgeschlagen` → `akzeptiert` in Datei **und** ADR-Übersicht.
- `web/sw.js`: `CACHE_VERSION` `v8` → `v9` (`index.html` ist vorab gecacht).

## Definition of Done

- [x] `FILTER_DEFAULTS` unverändert; der Standard ist weiter „Liefert jetzt".
- [x] `openStateNow()` aufgeteilt in `parseOpeningHours()` + `openStateAt()`,
      `berlinNow(date)`; **verhaltensgleich** über 888 × 336 Halbstunden
      plus synthetische Fälle (Testplan 1). Es gibt keinen zweiten Parser.
- [x] `naechsteOeffnungen()` stimmt in allen 46 leeren Halbstunden mit dem
      Minuten-Scan überein (Testplan 2).
- [x] Leerzustand mit „Jetzt geöffnet" und ohne Suchtext: Zeitpunkt in ein oder
      zwei Stufen (`AUSWEG_SCHWELLE = 10`), Geöffnete mit Lieferstatus in
      Worten, Knöpfe nach Tabelle. Alle Zahlen sind gerechnet.
- [x] „Unbekannt" ist nie „nein": `delivery == null` und `=== false` werden
      getrennt genannt.
- [x] Kein automatischer Rückfall: Chips ändern sich nur durch Klick.
- [x] „Alle Restaurants zeigen" bleibt immer verfügbar.
- [x] F4-Modi mit Suchtext unverändert.
- [x] `#listeLeer` spiegelt Text und beide Knöpfe.
- [x] Beide Layout-Pfade: Knöpfe klickbar, Karte daneben ziehbar, keine
      Überlappung; Screenshots der Produktverantwortlichen vorgelegt.
- [x] Tempo gemessen und notiert (Testplan 7).
- [x] `CACHE_VERSION` hochgezählt; ODbL-Attribution unverändert sichtbar; keine
      Cookies, kein Tracking, nichts gespeichert.
- [x] Doku nach „Doku- und Backlog-Auswirkungen" nachgezogen, ADR-015 in
      beiden Orten `akzeptiert`.

## Umsetzung (2026-12-21)

Gebaut wie spezifiziert. Kurz vor dem Bau wurde nichts nachgemessen, denn die
Zahlen stammten aus derselben Sitzung und derselben `restaurants.json`. Die
Prüfungen unten bestätigen sie trotzdem, weil sie gegen die echte Woche laufen.

**Drei Abweichungen von der Spezifikation, alle klein und benannt:**

1. **Eine Filterauswertung `passt(r, lage, ohne)`.** Die Spezifikation
   sah vor, die Kandidatenmengen „in derselben Schleife" mitzusammeln. Gebaut
   ist stattdessen eine einzige Prädikatfunktion, die `render()` mit allen
   Filtern und der Leerzustand mit ausgelassenen (`faehigkeit`, `offen`) fragt.
   Das erfüllt die Absicht (keine zweite Filterlogik, ADR-013) und hält
   `render()` frei von Code, der nur im Leerfall gebraucht wird. Nebenbei wird
   `berlinNow()` jetzt **einmal je `render()`** gerechnet statt je Restaurant.
2. **Parse-Cache.** Testplan 7 verfehlte sein Ziel zuerst: `ausweg()` kostete
   bei 4× Drosselung **9,5 ms** statt unter 5 ms, fast alles für das erneute
   Parsen von ~750 Öffnungszeiten. ADR-015 erlaubt für diesen Fall einen
   Parse-Cache je Rohtext (`PARSE_CACHE`, `parseOpeningHoursCached()`), aber
   ausdrücklich keinen Zeit-Cache. Mit Cache: **0,35 ms**.
3. **Singular am Knopf:** „1 geöffnetes zeigen", erst ab 2 „N geöffnete
   zeigen". Aufgefallen auf dem Screenshot.

**Geprüft** (Playwright, echtes Leaflet 1.9.4 von unpkg, Uhr im Browser
gestellt; die Skripte liegen außerhalb des Repos):

| Prüfung | Ergebnis |
|---|---|
| Testplan 1: alte gegen neue `openStateNow()` | **0 Abweichungen** in 252.672 Vergleichen (888 Restaurants × 336 Halbstunden) und 5.712 synthetischen (17 Fälle × 336) |
| Testplan 2: `naechsteOeffnungen()` gegen Minuten-Scan mit der **alten** Funktion | **46 von 46** leeren Halbstunden gleich (Zeitpunkt und Zahl, beide Stufen) |
| Vorhersage über Tagesgrenzen (synthetisch) | „morgen ab 0:00 Uhr", „morgen ab 22:00 Uhr", „am Freitag ab 20:00 Uhr", `off` → kein Satz |
| Texte | Mo 04:00, Mo 05:00 (nichts offen), Mo 06:30, Sa 03:00, Sa 09:00 (40 offen, 37 unbekannt, 3 „liefern nicht"), Thai + Liefert jetzt, Abholung + Jetzt geöffnet, nur Jetzt geöffnet + Thai („morgen ab 17:00 Uhr sind es 11"), Suchtext (F4-Modi unverändert) |
| Knopf „geöffnete zeigen" | Chips Lieferung/Abholung aus, „Jetzt geöffnet" an, `?delivery=0`, `#count` = N, Fokus in `#search`; auch aus der Liste |
| Layout 1280 px und 360 px | `elementFromPoint` trifft beide Knöpfe, neben dem Kasten trifft er die Karte, keine Überlappung mit Bedienzeile, `#mapControls` und Fußzeile, Knöpfe 44 px hoch |
| Kontrast sekundärer Knopf | `--aktion` auf `--panel` 5,85:1 (Text und Umriss) |
| Tempo bei 4× Drosselung (Median von 20 nach 20 Aufwärmläufen), alt → neu | leeres `render()` Mo 04:00 2,4 → **1,1 ms** (inkl. Ausweg, `ausweg()` allein 0,35 ms) · Standard Fr 19:30 12,95 → 9,65 ms · nur „Jetzt geöffnet" 130 → 102 ms · ohne Filter 154 → 152 ms |
| Unittests | 59 grün (Pipeline unberührt) |

Screenshots mit echten Kacheln (Mo 06:30 und Mo 05:00, Handy und Desktop) wurden
der Produktverantwortlichen **vor** dieser Doku vorgelegt und freigegeben.

**Eine Falle beim Prüfen, festgehalten für später:** Eine *eingefrorene*
Ersatzuhr (`new Date()` liefert immer denselben Zeitpunkt) lässt Leaflets Kacheln
unsichtbar. Das Einblenden rechnet die Deckkraft aus der vergangenen Zeit, und die
bleibt dann 0. Die Kacheln laden mit HTTP 200, die Karte bleibt trotzdem grau.
Für Screenshots muss die gestellte Uhr deshalb mitlaufen (fester Versatz statt
fester Zeitpunkt). Für Zählungen ist die eingefrorene Uhr richtig.

## Umsetzungsschritte

1. Prüfskript aus der Nachmessung um die alte `openStateNow()` als Referenz
   erweitern (Testplan 1 als Sicherheitsnetz **vor** dem Umbau).
2. `berlinNow(date)`, `parseOpeningHours()`, `openStateAt()`,
   `openStateNow(raw, at)` umbauen; Testplan 1 grün.
3. `naechsteOeffnungen()` schreiben; Testplan 2 grün.
4. `render()`: Kandidaten `K` und `G` in derselben Schleife sammeln, nur wenn
   am Ende `shown === 0` gebraucht (billige Filter zuerst, wie heute).
5. `updateEmptyState()` / `emptyAction(mode)` / zweiter Knopf in `#empty` und
   `#listeLeer`, CSS für primär/sekundär in beiden Pfaden.
6. Testplan 3–7, Screenshots vorlegen.
7. `CACHE_VERSION`, Doku, ADR-015 → `akzeptiert`, Status auf 🏁.
