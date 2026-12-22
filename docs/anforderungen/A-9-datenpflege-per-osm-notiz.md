# A-9 Datenpflege per OSM-Notiz anstoßen

[← Anforderungen](./README.md) · [Prozess](../PROZESS.md)
· Status siehe [Übersicht](./README.md#übersicht)

**User Story:** Als Gast, der weiß, ob ein Restaurant liefert oder Abholung
anbietet, möchte ich das im Popup mit einem Tipp beantworten können, um die
Lücke in der Karte zu schließen, ohne ein Konto anzulegen oder OpenStreetMap
verstehen zu müssen.

**Verfeinert am:** 2026-12-22 (Stand `main` 5a39603, `web/restaurants.json` mit
dem Scan vom 20.12.2026, 888 Restaurants)
**Bedient PRD:** §3 Ziele („zeigen, welche Restaurants selbst liefern“ – bei
87,5 % steht das heute nicht in den Daten), §5 Kernschleife Schritt 3
**Eingeschränkt durch:** [ADR-001](../entscheidungen/ADR-001-openstreetmap-statt-google-places.md),
[ADR-002](../entscheidungen/ADR-002-kein-backend-daten-im-repo.md),
[ADR-003](../entscheidungen/ADR-003-scan-darf-db-nie-leeren.md),
[ADR-005](../entscheidungen/ADR-005-cuisine-nicht-protokollieren.md),
[ADR-006](../entscheidungen/ADR-006-pwa-network-first.md),
[ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md),
[ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md),
[ADR-009](../entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md),
[ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md),
[ADR-018](../entscheidungen/ADR-018-osm-notiz-mensch-sendet-pipeline-liest.md)
(mit dieser Anforderung vorgeschlagen)

## Ausgangstext (Zeile in der Übersicht, Stand 2026-12-20)

> Nutzer sollen Datenlücken (`delivery` zu 87,5 % „unbekannt", 143 ohne
> `opening_hours`) aus der App heraus melden — per **anonymer OSM-Notiz**, strikt
> accountfrei (Richtungsentscheidung 2026-08-07: MapComplete-/Editor-Deep-Link
> verworfen, Registrierung ist für schnelles Pflegen zu aufwendig; das Abarbeiten
> der Notiz übernimmt die OSM-Community). Recherche mit Belegen:
> [docs/recherche/nutzer-motivation-datenpflege.md](../recherche/nutzer-motivation-datenpflege.md).
> *Review 2026-12-20:* Die Lücke schließt sich nicht von selbst (Juli 64/47/774,
> Dezember 67/44/777, in 26 Scans zweimal `DELIVERY_CHANGED`). Statt „stimmt
> nicht" eine Frage mit einem Tipp („Liefert dieses Restaurant? Ja / Nein"), aus
> der eine genaue Notiz wird; den Fortschritt sichtbar machen („Karlsruhe zu
> 12,5 % erfasst", aus den Daten gerechnet); dazu ein QR-Flyer für Restaurants und
> ein Mapping-Abend mit der Karlsruher OSM-Community. Die Notizen beginnen
> standardmäßig mit „Lieferkarte Karlsruhe –" und sind öffentlich: ein Maß für
> Nachfrage, das ohne Tracking auskommt.

## Messung

`web/restaurants.json` vom 20.12.2026 und `data/restaurants.db`, ausgezählt am
2026-12-22.

| Befund | Wert |
|---|---|
| Restaurants | 888 |
| Lieferung ja / nein / unbekannt | 67 / 44 / **777** (87,5 %, bestätigt) |
| Abholung ja / nein / unbekannt | 243 / 8 / **637** |
| beides unbekannt | **609** |
| mindestens eines unbekannt (so viele Popups bekämen eine Frage) | **805** |
| nur Lieferung unbekannt / nur Abholung unbekannt | 168 / 28 |
| ohne Öffnungszeiten | ~~143~~ **136** (dazu 64 nur als Text, siehe A-10) |
| `DELIVERY_CHANGED` in 26 Scans (20.07.–20.12.) | 2, beide „unbekannt → ja" (bestätigt) |
| `TAKEAWAY_CHANGED` ohne den Einführungs-Scan | 4 |

Korrigiert gegenüber dem Ausgangstext: „143 ohne `opening_hours`“ stammt aus dem
Juli, heute sind es 136. Der Vorschlag „Karlsruhe zu 12,5 % erfasst“ ist als
fester Text ohnehin unzulässig (Regel aus F6); heute ergäbe die Rechnung
111 von 888, gerundet 13 %.

### Was sich über OpenStreetMap prüfen ließ

`openstreetmap.org`, das OSM-Wiki, das Forum und die Mailinglisten sind aus der
Web-Session gesperrt. Gelesen wurde deshalb der **Quellcode der OSM-Website**
(`openstreetmap/openstreetmap-website`, Zweig `master`, Abruf 2026-12-22 über
`raw.githubusercontent.com`). Live ausprobiert wurde nichts, und es wurde keine
Notiz abgesendet.

| Frage | Befund | Quelle |
|---|---|---|
| Nimmt `note/new` einen vorausgefüllten Text an? | **Nein.** Das Formular liest aus der URL nur `lat` und `lon` für den Marker; das Textfeld startet leer. | `app/assets/javascripts/index_modules/new_note.js`, `app/views/notes/new.html.erb` |
| Lässt sich der Marker genau setzen? | Ja: `note/new?lat=…&lon=…`. Der heutige Link setzt nur den Kartenausschnitt (`#map=19/…`), der Marker landet in dessen Mitte. | dieselbe Datei |
| Ginge direktes Absenden aus dem Browser? | Technisch ja: CORS erlaubt `POST /api/0.6/notes` von jeder Herkunft, anonym. OSM speichert dabei die IP-Adresse (`user_ip`). | `config/initializers/cors.rb`, `app/controllers/api/notes_controller.rb` |
| Bremst OSM anonyme Notizen? | Ja, im Formular: ab **5** anonymen Notizen je Browser eine Aufforderung, sich anzumelden, ab **10** ist das Formular weg. Gezählt wird in einem Cookie mit 14 Tagen Laufzeit. Die API selbst kennt diese Grenze nicht. | `app/helpers/note_helper.rb`, `new_note.js` |
| Weitere Sperren? | IP-Sperrliste und zeitweilige „Moderationszonen“, in denen anonyme Notizen abgelehnt werden. | `notes_controller.rb` |
| Wie liest man offene Notizen? | `GET /api/0.6/notes/search.json` mit `q`, `bbox`, `closed=0`, `limit` (höchstens 10 000). Die Antwort trägt je Notiz Kennung, Status, Datum und die Kommentare. | `notes_controller.rb`, `_note.json.jbuilder`, `config/settings.yml` |

**Nicht prüfbar aus dieser Session** und deshalb offen:

- wie viele offene Notizen es im Raum Karlsruhe gibt und wie lange sie liegen;
- ob die Textsuche (`q=Lieferkarte Karlsruhe`, Postgres-Volltext mit englischer
  Wortstamm-Regel) den deutschen Präfix so findet wie erwartet;
- der Wortlaut des OSM-Wikis zu Notizen. Laut Websuche (nur Zusammenfassungen,
  Seiten nicht selbst gelesen) rät es von automatisch erzeugten Notizen ab, weil
  Notizen ein Austausch zwischen Menschen sein sollen; die Debatte „We don't need
  anonymous notes“ im Forum läuft weiter;
- unter welcher Lizenz Notiztexte stehen. Folge: die Pipeline speichert **keinen
  Notiztext**, nur die Kennung (siehe Datenmodell).

### Prototyp

Drei Plätze für die Frage, als Kopie der Seite im Scratchpad gebaut und mit
echtem Leaflet 1.9.4 und echten Kacheln fotografiert (360 × 740 und 1280 × 800).
Die Bögen lagen der Produktverantwortung vor der Entscheidung vor.

| Variante | Popup am Handy, zugeklappt | nach „Ja“ |
|---|---|---|
| heute (A-10) | 247 px | – |
| **A – Frage offen unter dem Kennzeichen** | **304 px** (+57) | 542 px |
| B – Link „Weißt du es?“ am Kennzeichen | 283 px (+36) | 578 px |
| C – in der Meldezeile am Ende | 247 px (±0) | 540 px |

- In B passt der Link bei 360 px nicht neben „Lieferung und Abholung unbekannt“
  und bricht in eine eigene Zeile um: 36 px für einen Link, der die Frage erst
  noch aufklappen muss.
- **Nach „Ja“ wird es eng.** Der Frageblock ist 289 px hoch. Bei 360 × 740
  liegen Knopf und Hinweis frei, das Popup reicht aber bis y = 622 und damit
  36 px unter die Zoom-Knöpfe (ab 586) und die Knöpfe rechts unten (ab 583):
  „Küche“ und „Falsche Angabe melden“ sind teils verdeckt. Bei **360 × 640**
  verdeckt der Listen-Knopf die rechte untere Ecke von „Text kopieren“. Das muss
  die Umsetzung lösen, siehe Definition of Done.
- Zwei Stellen im Prototyp verstoßen gegen ADR-009 und sind **nicht** das
  Zielbild: der Dank-Kasten war grün (`--zustand-ja-bg`), der Fortschrittsbalken
  nutzte `--zustand-unbekannt` für den *bekannten* Anteil. Beides wird neutral,
  siehe Spezifikation.

## Andockpunkte im Code

**Wiederverwendbar**

- `popupHtml(r)` in `web/index.html` baut das Popup für Karte, Liste und Feed.
  Reihenfolge seit A-10: Name, Adresse, Knöpfe, Zustandszeile, Kennzeichen,
  Küche, Meldezeile.
- `faktenHtml(r)` sammelt die Lücken schon in **einem** gestrichelten Kennzeichen
  („Lieferung und Abholung unbekannt“). Die Frage dockt direkt darunter an.
- `meldeText(r)` und `osmNoteUrl(r)`: der heutige Meldeweg, samt Klick-Behandlung
  für `.meld-copy` (kopiert `data-text`, lässt den Link normal öffnen).
- Der `toggle`-Listener auf `$map` schiebt Aufgeklapptes ins Bild (A-10). Die
  Rechnung braucht die Frage ebenfalls, ausgelöst durch einen Klick statt durch
  `toggle`.
- `prozent()` und das Muster von `filterHinweise()` (F6) für jede Zahl im Text.
- `renderFeed()` und `#feedBody` für den Fortschrittskasten.
- `scanner.py`: `fetch_overpass()` zeigt das Muster für eine Abfrage mit
  `USER_AGENT`, Wartezeit und Wiederholung; `init_db()` das Muster für eine neue
  Spalte.
- `export.py`: Felder je Restaurant, Abdeckungszeile im Log.

**Fehlt**

- die Frage selbst, der genaue Notiztext, der Dank-Zustand;
- Rückmeldung, wenn das Kopieren scheitert (Backlog „P3 – Kopier-Feedback im
  Fehlerfall“, wird hier miterledigt);
- eine Abfrage der offenen Notizen im Scan, eine Spalte dafür, ein Feld im Export;
- der Fortschrittskasten.

## Spannung zu Nicht-Zielen — und Auflösung

1. **„Keine serverseitige Datenerfassung“, „Geolokalisierung bleibt im Browser“
   (PRD §4).** Direktes Absenden an die OSM-API hätte Notiztext und IP-Adresse
   von der Lieferkarte aus an OSM geschickt. **Aufgelöst:** Die Seite sendet
   nichts. Sie kopiert Text in die Zwischenablage und öffnet einen Link; erst im
   OSM-Formular entscheidet der Mensch, ob er absendet. Der Satz in
   `DATENSCHUTZ.md` („die Lieferkarte speichert oder überträgt dabei nichts“)
   bleibt wörtlich wahr. Festgehalten in ADR-018.
2. **„Keine Nutzerinhalte“ (PRD §4).** Die Antwort ist ein Nutzerinhalt, aber
   keiner der Lieferkarte: er entsteht bei OpenStreetMap, wird dort moderiert und
   kommt nur als geprüftes Tag über den Wochenscan zurück. Die Lieferkarte
   speichert und zeigt keinen Notiztext.
3. **„Kein Backend“ (ADR-002) und „eine Abfrage je Scan“ (ADR-001).** Das
   Mitlesen der Notizen ist eine zweite Abfrage je Scan, an einen zweiten Host
   (`api.openstreetmap.org`). **Aufgelöst:** einmal pro Wochenscan, mit demselben
   `User-Agent`, in der Pipeline statt im Browser. Die Regel „eine Abfrage“
   galt Overpass und bleibt dort bestehen. Festgehalten in ADR-018.
4. **„Der Scan darf die DB nie leeren“ (ADR-003).** Eine gescheiterte
   Notiz-Abfrage darf den Scan weder abbrechen noch Vermerke löschen.
   **Aufgelöst:** Sie ist nachrangig; scheitert sie, bleibt der Stand der
   Vorwoche stehen (siehe Randfälle).
5. **„Unbekannt“ nie als „nein“ (ADR-007).** Das gestrichelte Kennzeichen bleibt
   mit seinem Wort stehen; die Frage ersetzt es nicht. Eine vorbereitete oder
   offene Notiz ändert **keinen** Zustand: Das Restaurant bleibt „unbekannt“,
   bis das Tag in OpenStreetMap steht.
6. **Farbrollen (ADR-009).** Ja/Nein-Knöpfe sind Interaktion (`--aktion`), kein
   Zustand. Dank-Kasten, „schon gemeldet“ und Fortschrittsbalken sind weder
   Marke noch Zustand und bekommen neutrale Flächen (`--bg`, `--border`,
   `--muted`). Kein neuer Farbwert.
7. **Popup: Aktionen zuerst (A-10).** Die Frage steht hinter Knöpfen und
   Zustandszeile; der Weg von der Liste zur Website bleibt ein Tab (ADR-013).
   Preis: 805 von 888 Popups werden ~~57~~ 61 px höher (beim Bauen gemessen:
   309 statt 248 px bei 360 px Breite).
8. **Die Community trägt die Arbeit.** Jede Notiz beschäftigt Freiwillige, und
   anonyme Notizen aus Apps sind dort umstritten (Recherche, Abschnitt 8).
   **Aufgelöst** durch vier Vorkehrungen: genauer Text mit Kennung und Tag statt
   „stimmt nicht“; ein Mensch sendet jede Notiz selbst im OSM-Formular, die
   OSM-Bremse (5/10 in 14 Tagen) bleibt wirksam; Doppelte werden über den
   Wochenscan unterdrückt; die Produktverantwortung kündigt den Meldeweg vor dem
   Livegang im Karlsruher OSM-Forum an.

## Entscheidungen (mit Begründung)

Alle sechs Weichen hat die Produktverantwortung am 2026-12-22 nach Ansicht der
Screenshots gestellt, jeweils wie empfohlen.

1. **Weg der Notiz: kopieren und OSM-Formular öffnen.** Die Lieferkarte sendet
   nie selbst. *Verworfen:* direktes Absenden über die API (zwei Tipps statt
   fünf Schritten, aber Datenfluss von der Seite an OSM, Fehl-Tipps werden
   öffentliche Notizen, die OSM-Bremse wäre umgangen, hier nicht testbar);
   „erst kopieren, später direkt“ (hätte die Frage nur vertagt). Der Preis ist
   benannt: Am Handy bleibt Einfügen im fremden Formular mühsam.
2. **Platz: Variante A, die Frage steht offen unter dem Kennzeichen.**
   *Verworfen:* B (ein Tipp mehr und trotzdem 36 px), C (kostet nichts, liegt
   aber dort, wo der heutige Meldeweg in fünf Monaten zwei Änderungen gebracht
   hat).
3. **Erfragt werden Lieferung und Abholung**, beide Antworten in **einer**
   Notiz. Das ist Wissen von Gästen; StreetComplete fragt beides bewusst nicht,
   weil es von der Straße aus nicht zu sehen ist (Recherche, Abschnitt 5).
   *Verworfen:* nur Lieferung (verschenkt die zweite Antwort, wenn jemand schon
   dabei ist); zusätzlich Öffnungszeiten (kein Ein-Tipp-Weg, Freitext macht
   ungenaue Notizen, und Öffnungszeiten kann ein Mapper am Türschild ablesen).
4. **Doppelte: der Wochenscan liest die offenen Notizen mit.** Trägt eine die
   Kennung eines Restaurants, zeigt das Popup „schon gemeldet“ statt der Frage.
   *Verworfen:* nur flüchtig merken (jede Person könnte dasselbe Restaurant
   erneut melden, bis ein Mapper Zeit hat); live im Browser nachfragen (jede
   Popup-Öffnung ginge an OSM, offline tot). Preis: bis zu 7 Tage Lücke, und die
   Abfrage ist erst nach dem ersten echten Scan bestätigt.
5. **Fortschritt: ein Kasten oben im Panel „Diese Woche neu“.** *Verworfen:*
   zusätzlich „N Meldungen warten“ (macht liegen gebliebene Notizen zum Vorwurf
   an Freiwillige), nur im Dank-Zustand, gar nicht.
6. **Schnitt: QR-Flyer und Mapping-Abend sind abgetrennt**, und die Ankündigung
   in der Community ist Bedingung für den Livegang. Der Flyer ist die neue Zeile
   A-21 (baut auf A-16 auf), der Mapping-Abend eine Aufgabe ohne Code im Backlog.

Von der Umsetzung selbst festgelegt, weil nichts davon das Ergebnis kippt:

- Die Meldezeile „⚑ Falsche Angabe melden“ bleibt am Ende als Weg für alles
  andere (falscher Wert, falsche Adresse). Ihr Text bekommt dieselbe Kennung und
  denselben Fehlerpfad beim Kopieren.
- Gespeichert wird je Restaurant nur die Kennung der offenen Notiz, kein Text.
- Notiz-Vermerke werden nicht in `changes` protokolliert (wie `cuisine` und
  `phone`, ADR-005): sonst gäbe es eine neue Änderungsart samt Einführungs-Stoß
  im Feed.

## Umfang / Nicht-Umfang

- **Rein:** Frage im Popup für Lieferung und Abholung · genauer Notiztext mit
  Kennung und Tag · Marker im OSM-Formular genau auf dem Restaurant · Dank-Zustand
  (flüchtig) · Rückmeldung bei gescheitertem Kopieren (P3) · offene Notizen im
  Wochenscan lesen, „schon gemeldet“ im Popup · Fortschrittskasten im Panel
  „Diese Woche neu“ · `DATENSCHUTZ.md`, `web/datenschutz.html`, README.
- **Raus:** direktes Absenden an OSM · Fragen nach Öffnungszeiten oder Küche ·
  eine Frage in der Ergebnisliste oder im Filter-Sheet · Zähler offener oder
  erledigter Meldungen im UI · persönlicher Verlauf, Punkte, Ranglisten (kein
  `localStorage`) · QR-Flyer (A-21) · Mapping-Abend (Backlog) · Editor- oder
  MapComplete-Links (verworfen am 2026-08-07).

## Spezifikation

### Die Frage im Popup

Neuer Baustein `frageHtml(r)`, in `popupHtml()` direkt nach `faktenHtml(r)`:
Name, Adresse, Knöpfe, Zustandszeile, Kennzeichen, **Frage**, Küche, Meldezeile.

| Lage des Restaurants | Anzahl | Was dort steht |
|---|---|---|
| Lieferung unbekannt | 777 | „Liefert dieses Restaurant?“ **Ja** / **Nein** |
| Lieferung bekannt, Abholung unbekannt | 28 | „Kann man hier abholen?“ **Ja** / **Nein** |
| beides bekannt | 83 | keine Frage |
| offene Notiz mit der Kennung des Restaurants (`openNote`) | noch unbekannt | statt der Frage: „Schon gemeldet – wartet auf Freiwillige bei OpenStreetMap.“ mit Link „Notiz ansehen“ |
| `businessStatus` gesetzt und nicht `OPERATIONAL` | 0 | keine Frage |
| Feed-Eintrag eines entfernten Restaurants | – | keine Frage (dort baut `focusPlace()` ein eigenes Popup) |

**Ablauf**

1. Ein Tipp auf **Ja** oder **Nein** markiert den Knopf (`aria-pressed="true"`)
   und klappt darunter auf:
   - falls auch Abholung unbekannt ist (609): eine zweite Zeile „Und Abholung?“
     **Ja** / **Nein**, freiwillig;
   - „Deine öffentliche Notiz an OpenStreetMap:“ und der fertige Text;
   - der Knopf **„📋 Text kopieren & OSM-Notiz öffnen“**;
   - der Hinweis „Dort einfügen und absenden – ohne Konto.“
2. Jede weitere Antwort schreibt den Text neu. Ein zweiter Tipp auf den
   markierten Knopf nimmt die Antwort zurück; ohne Antwort klappt der Block
   wieder zu.
3. Der Knopf ist ein echter Link (`target="_blank" rel="noopener"`) auf das
   OSM-Formular. Beim Klick kopiert die Seite den Text und lässt den Link
   gewähren (kein `preventDefault`, wie heute).
4. Danach steht anstelle der Frage der **Dank-Zustand**: „✔ Text kopiert –
   danke! OpenStreetMap öffnet sich in einem neuen Tab: dort einfügen und
   absenden. Hier erscheint die Angabe, sobald Freiwillige sie eingetragen haben
   und der nächste Wochenabgleich gelaufen ist (sonntags).“
5. Öffnet man dasselbe Popup in derselben Sitzung erneut, steht dort „✔ Notiz
   vorbereitet – danke!“ mit dem zweiten Satz von oben. Gemerkt wird das in
   einem `Set` im Speicher der Seite; nach dem Neuladen ist es weg.

Die Seite weiß nie, ob wirklich abgesendet wurde. Deshalb heißt es „Text
kopiert“ und „vorbereitet“, nie „gemeldet“ oder „gesendet“.

**Der Notiztext**

```
Lieferkarte Karlsruhe – Hinweis eines Gastes: „<Name>“ (<placeId>) <Aussage>.
In OpenStreetMap fehlt das bisher. Bitte prüfen und <Tags> eintragen. Danke!
```

| Antwort | Aussage | Tag |
|---|---|---|
| Lieferung ja | liefert nach Hause | `delivery=yes` |
| Lieferung nein | liefert nicht | `delivery=no` |
| Abholung ja | bietet Abholung an | `takeaway=yes` |
| Abholung nein | bietet keine Abholung an | `takeaway=no` |

Zwei Antworten werden mit „und“ verbunden, die Tags mit Komma. Beispiel:
„Lieferkarte Karlsruhe – Hinweis eines Gastes: „Café Palaver“ (node/454975637)
liefert nicht und bietet Abholung an. In OpenStreetMap fehlt das bisher. Bitte
prüfen und delivery=no, takeaway=yes eintragen. Danke!“

- Der Anfang „Lieferkarte Karlsruhe –“ und die Kennung in Klammern sind fest:
  daran erkennt der Scan die Notiz wieder.
- Die Adresse steht nicht im Text. Die Notiz sitzt auf dem Restaurant und nennt
  dessen Kennung; der Text bleibt kurz genug für das Popup.
- „Hinweis eines Gastes“ sagt dem Mapper, woher das Wissen kommt (nicht aus
  einem fremden Verzeichnis abgeschrieben), „bitte prüfen“ lässt ihm das Urteil.

**Der Link**

`https://www.openstreetmap.org/note/new?lat=<lat>&lon=<lng>#map=19/<lat>/<lng>&layers=N`

`lat`/`lon` setzen den Marker auf das Restaurant, der Hash den Ausschnitt,
`layers=N` blendet vorhandene Notizen ein. Fällt `?lat=&lon=` einmal weg, sitzt
der Marker wie heute in der Kartenmitte, also an derselben Stelle.

**Meldezeile am Ende**

„⚑ Falsche Angabe melden“ bleibt, klein und grau (A-10, R11). `meldeText(r)`
nennt künftig die Kennung (`„<Name>“ (<placeId>)`) und nur noch Werte, die
wirklich eingetragen sind; „gar nicht getaggt“ entfällt dort, weil die Frage
darüber diesen Fall übernimmt. Kopieren, Link und Fehlerpfad sind dieselben wie
bei der Frage.

### Zustände und Aussehen

- **Knöpfe Ja/Nein:** umrandet in `--aktion` auf `--panel`, markiert gefüllt in
  `--aktion` mit `--auf-farbe`. Mindestens 44 × 44 px Trefferfläche (im Prototyp
  36 px hoch, das reicht nicht).
- **Rahmen der Frage:** `--bg` mit `--border`, wie im Prototyp.
- **Dank-Zustand und „schon gemeldet“:** `--bg` mit `--border`, Text in
  `--text` bzw. `--muted`, das „✔“ als Zeichen. **Kein** `--zustand-ja`: Grün
  hieße „liefert“ (ADR-009). „Schon gemeldet“ ist auch kein Kennzeichen
  (`.badge`), sonst läse es sich als vierter Datenzustand.
- **Selektoren** tragen `.leaflet-container`, sonst gewinnt `leaflet.css`
  (blaue Links, fremde Abstände; A-10, F2).
- **Beide Layout-Pfade** (ADR-008): Das Popup ist in beiden dasselbe Element,
  eigene Regeln je Pfad sind nicht nötig. Geprüft wird trotzdem in beiden.

### Leaflet-Fallen (aus A-10)

- Leaflet misst das Popup nur beim Öffnen. Der aufgeklappte Block wächst nach
  oben; die Karte wird wie beim `toggle`-Listener nachgeschoben. Nie
  `popup.update()`: das baut den Inhalt neu, und die Antwort wäre weg.
- Eingaben im Popup heben `listeSortierSperre` nicht auf.
- Am Handy muss der Block über den Knöpfen rechts unten enden. Die feste
  Unterkante von 60 px reicht dafür nicht (gemessen: Listen-Knopf ab 96 px über
  dem Kartenrand). Die Rechnung nimmt für diesen Fall die **gemessene** Oberkante
  von `#mapControls`, oder der Block wird niedriger; welches von beiden, zeigt
  die Messung beim Bauen.

### Fortschrittskasten

Oben in `#feedBody`, vor den Gruppen und auch über „keine Änderungen“:

> **Lieferung: bei 111 von 888 Restaurants bekannt (13 %)**
> ▬▬░░░░░░░░░░░░
> Bei den übrigen 777 steht in OpenStreetMap nichts dazu. Du kennst eines? Im
> Popup des Restaurants kannst du es melden.

- Alle Zahlen kommen aus `restaurants` nach dem Laden (`prozent()`), keine steht
  im Text. „Bekannt“ heißt `delivery !== null`, also ja **und** nein.
- Der Balken ist Beiwerk zum Satz (`role="img"` mit `aria-label`), gefüllt in
  `--muted` auf `--panel` mit Rand in `--muted` (5,33:1, über den geforderten
  3:1 für grafische Elemente).
- Sind alle bekannt, entfällt der zweite Satz. Ohne Daten entfällt der Kasten.
- Ehrlich benannt: Der Balken bewegt sich vorerst kaum (zwei Änderungen in fünf
  Monaten). Er zeigt die Größe der Lücke, keinen Lauf.

### Datenmodell und Pipeline

**`scanner.py`**

- Neue Spalte `restaurants.open_note_id INTEGER` (`NULL` = keine offene Notiz),
  angelegt in `init_db()` nach dem bestehenden Muster.
- Neue Funktion `fetch_notes()`: **eine** Abfrage
  `GET https://api.openstreetmap.org/api/0.6/notes/search.json` mit
  `q=Lieferkarte Karlsruhe`, `closed=0`, `bbox` um Karlsruhe (aus
  `KARLSRUHE_LAT/LNG` und `SEARCH_RADIUS_M` gerechnet), `limit=1000`, mit
  `USER_AGENT`, Zeitlimit und derselben Wiederholungsregel wie Overpass.
- Ausgewertet wird je Notiz nur der **erste** Kommentar (der Meldetext): Beginnt
  er mit „Lieferkarte Karlsruhe –“ und enthält er `(node|way|relation/<Zahl>)`,
  gilt die Notiz für dieses `place_id`. Bei mehreren Notizen zu einem Restaurant
  zählt die älteste.
- Nach erfolgreicher Abfrage werden alle `open_note_id` neu gesetzt: vorhandene
  Treffer eingetragen, alle anderen auf `NULL`. Eine leere Antwort ist hier ein
  gültiges Ergebnis (anders als bei Restaurants).
- Läuft im vollen und im `--light`-Scan, jeweils **nach** `sync_places()`.
  `scan_runs.api_calls` zählt die Abfrage mit.
- `REMOVED` leert die Spalte. Kein Eintrag in `changes`.
- Nach dem Hinzufügen der Spalte einmal `init_db()` gegen die eingecheckte DB
  laufen lassen (CLAUDE.md, „`export.py` does not migrate the DB“).

**`export.py`**

- Je Restaurant `"openNote": <Kennung>` oder `null`.
- Die Abdeckungszeile im Log nennt nur die Anzahl.

**Frontend**

- `r.openNote` → „Schon gemeldet …“ mit Link auf
  `https://www.openstreetmap.org/note/<Kennung>`.
- Fehlt das Feld (alter Cache, alter Export), gilt es als `null`: Die Frage
  erscheint.
- Nichts wird im Browser gespeichert, kein neuer URL-Parameter.

**`web/sw.js`:** `CACHE_VERSION` hochzählen (`index.html` ändert sich).

### Randfälle und Fehlerbehandlung

| Fall | Verhalten |
|---|---|
| `navigator.clipboard` fehlt oder `writeText()` scheitert | Unter dem Knopf steht „Kopieren hat nicht geklappt – bitte den Text oben markieren und kopieren.“ Der Text ist mit einem Tipp ganz markierbar (`user-select: all`). Der OSM-Tab öffnet sich trotzdem. **Kein** Dank-Zustand, kein Eintrag im `Set`. |
| Offline | Die Frage bleibt, der Link führt ins Leere wie jeder externe Link. Kein Sonderfall. |
| OSM-Formular gesperrt (10 anonyme Notizen, Moderationszone, IP-Sperre) | Sieht die Person bei OSM, nicht hier. Der Dank-Zustand verspricht deshalb nichts über das Absenden. |
| Name mit Anführungszeichen, `<`, `&` | Text über `esc()` in `data-text` und in die Vorschau; in die Zwischenablage geht der rohe Text. |
| Restaurant ohne Adresse (217) | Kein Unterschied, die Adresse steht nicht im Text. |
| Notiz-Abfrage scheitert (Netz, 429, 5xx) | Meldung auf stderr, der Scan läuft normal zu Ende, `open_note_id` bleibt **unverändert**. Der Exit-Code des Scans hängt nur an Overpass. |
| Notiz-Antwort ist kein JSON oder hat keine `features` | Wie gescheitert: nichts ändern. |
| Person hat den Text vor dem Absenden umgeschrieben | Ohne Präfix oder Kennung erkennt der Scan die Notiz nicht; die Frage bleibt. Bewusst: lieber eine Frage zu viel als ein falscher Vermerk. |
| Notiz wird geschlossen, das Tag aber nicht gesetzt | Beim nächsten Scan ist `open_note_id` leer, die Frage erscheint wieder. Das ist richtig: Die Lücke besteht ja noch. |
| Tag wird gesetzt | Der Scan liest `delivery`/`takeaway`, das Kennzeichen wechselt, die Frage entfällt, `DELIVERY_CHANGED` steht im Panel „Diese Woche neu“. Die Schleife ist geschlossen. |
| Mehr als 1000 offene Lieferkarte-Notizen | Die ältesten fehlen in der Antwort, ihre Frage erscheint wieder. Die Abdeckungszeile warnt, wenn die Antwort genau 1000 Notizen hat. |

### Barrierefreiheit

- Die Frage steht im Popup, das Karte, **Liste** und Feed teilen: Wer über die
  Ergebnisliste kommt (ADR-013), erreicht sie per Tab nach den Knöpfen und der
  Zustandszeile. In der Liste selbst steht keine Frage.
- Ja/Nein sind `<button type="button">` mit `aria-pressed`, gruppiert
  (`role="group"`, `aria-label` = Fragetext).
- Der aufgeklappte Teil und der Dank-Zustand stehen in einem Bereich mit
  `aria-live="polite"`.
- Schließt der Dank-Zustand die Knöpfe weg, geht der Fokus auf den Dank-Text
  (`tabindex="-1"`), nicht auf `<body>`.
- Fokusrahmen wie bei `.popup-knopf` (2 px `--aktion`).
- Kontraste ergeben sich aus vorhandenen Tokens (`--aktion` auf `--panel`,
  `--auf-farbe` auf `--aktion` 5,85:1, `--muted` 5,33:1); beim Bauen nachrechnen,
  nicht übernehmen. **Nachgerechnet am 2026-12-22:** 5,85:1 stimmt für beide
  Knopfzustände. `--muted` steht in der Frage aber auf `--bg`, nicht auf Weiß:
  ~~5,33:1~~ **4,97:1** (Hinweis, Beschriftung, leiser Dank-Satz; über 4,5:1).
  5,33:1 gilt für den Balken auf `--panel`. Link „Notiz ansehen“ in `--aktion`
  auf `--bg`: 5,46:1.

### Testplan

**Pipeline** (`python3 -m unittest discover -s tests -v`, ohne Netz)

- `fetch_notes()`-Auswertung gegen eine Beispielantwort: Präfix und Kennung
  erkannt; Notiz ohne Präfix, ohne Kennung, mit Kennung nur in einem späteren
  Kommentar wird ignoriert; zwei Notizen zu einem Restaurant → die ältere.
- Gescheiterte Abfrage und kaputte Antwort lassen `open_note_id` unverändert,
  der Scan endet mit 0.
- Leere Antwort setzt alle auf `NULL`.
- `REMOVED` leert die Spalte; `--light` liest Notizen, markiert aber weiterhin
  nichts als `REMOVED`.
- `export.py` schreibt `openNote`; kein neuer Eintrag in `changes`.

**Frontend mit dem `L`-Stub** (`?delivery=0&open=0`, echte `restaurants.json`
und synthetische Daten)

- Über alle 888: Frage vorhanden genau dort, wo die Tabelle oben es sagt
  (777 / 28 / 83), richtige Fragestellung.
- Notiztext für alle acht Antwort-Kombinationen (zwei Fragen, je ja/nein/offen,
  ohne „beide offen“); Präfix und Kennung stimmen mit
  dem Muster überein, das der Scan sucht (ein gemeinsamer Testfall mit demselben
  Beispieltext in `tests/` und im Browser).
- `openNote` gesetzt → keine Knöpfe, Link auf die Notiz; Feld fehlt → Frage.
- Zwischenablage ersetzt per `Object.defineProperty`: Erfolg → Dank-Zustand und
  `Set`; Ablehnung → Fehlersatz, kein Dank.
- `null` wird nirgends zu „nein“: Das Kennzeichen bleibt in jedem Zustand.

**Frontend mit echtem Leaflet** (vendort oder unpkg, 360 × 640, 360 × 740,
1280 × 800)

- Screenshots aller Zustände (zu, nach „Ja“, mit zweiter Antwort, Dank, „schon
  gemeldet“, Kopierfehler) **vor** der Doku der Produktverantwortung zeigen.
- `elementFromPoint` an allen vier Ecken von „Text kopieren“ und am Hinweis.
- Tab-Folge aus der Liste: Zeile → Popup → Website → Zustandszeile → Ja → Nein.
- Popup-Höhe zugeklappt und aufgeklappt gegen die Tabelle im Abschnitt „Prototyp“.

**Nicht prüfbar in der Web-Session** und deshalb als offen zu melden:

- das OSM-Formular selbst (Marker-Position mit `?lat=&lon=`, Einfügen am Handy);
- die echte Notiz-Abfrage. Sie läuft erstmals mit dem nächsten Wochenscan; bis
  dahin ist `openNote` überall `null`.

### Doku- und Backlog-Auswirkungen

- `DATENSCHUTZ.md` und `web/datenschutz.html`, Abschnitt „Fehler melden“: die
  Frage beschreiben; weiterhin „speichert oder überträgt dabei nichts“; neu: Der
  Wochenscan liest die öffentlichen Notizen und merkt sich je Restaurant nur
  deren Nummer.
- `README.md`: „Bereits umgesetzt“, „Offen“ und „Fehler melden?“ (dort steht
  noch der Weg über GitHub-Issues).
- `docs/TECHNICAL.md`: Spalte, Abfrage, Feld `openNote`, Abschnitt „Popup“.
- `docs/UMGESETZT.md`, `CLAUDE.md` (Reihenfolge im Popup, zweite Abfrage je Scan).
- `docs/BACKLOG.md`: „P3 – Kopier-Feedback im Fehlerfall“ abhaken.
- ADR-018 auf `akzeptiert` setzen, in der Datei **und** in
  `docs/entscheidungen/README.md`.

## Definition of Done

- [x] Umgesetzt wie spezifiziert; Nicht-Umfang eingehalten.
- [x] `python3 -m unittest discover -s tests -v` grün, mit den neuen Fällen
      (104 Tests, davon 24 neu in `tests/test_notizen.py`).
- [x] Frage, Notiztext und Zählungen (777 / 28 / 83) mit der dann aktuellen
      `restaurants.json` nachgemessen; Abweichungen von dieser Datei sind hier
      mit `~~…~~` und neuem Wert vermerkt. *Alle Zählungen der Messtabelle
      stimmen (Scan vom 20.12.2026); abgewichen sind nur zwei Maße, siehe
      „Umgesetzt“.*
- [x] Die Seite sendet beim Melden nichts: Im Netzwerkprotokoll von Playwright
      steht nach Ja → „Text kopieren“ keine Anfrage der Seite an
      `openstreetmap.org` außer dem geöffneten Tab.
- [x] `delivery === null` / `takeaway === null` bleiben „unbekannt“, auch im
      Dank-Zustand und bei „schon gemeldet“.
- [x] Kein Farbwert außerhalb von `:root`; Dank, „schon gemeldet“ und Balken ohne
      `--zustand-*`.
- [x] Bei 360 × 640 und 360 × 740 liegen „Text kopieren“ und der Hinweis
      vollständig frei (vier Ecken per `elementFromPoint`)~~; der Popup-Kopf bleibt
      unter der Bedienzeile sichtbar~~. *Die zweite Hälfte gilt bei 360 × 740 und
      am Desktop, bei 360 × 640 nicht: Vom Namen bis zum Hinweis sind es 460 px,
      frei sind 409 px (Bedienzeile endet bei 68, Kartenknöpfe beginnen bei 483).
      Der Name rutscht dort 51 px unter die Bedienzeile. Entscheidung der
      Produktverantwortung vom 2026-12-22: so lassen, Knopf und Hinweis haben
      Vorrang, der Name steht im Notiztext.*
- [x] Ja/Nein haben mindestens 44 × 44 px Trefferfläche (52 × 44 px).
- [x] Scheitert das Kopieren, steht der Fehlersatz da und kein Dank.
- [x] Eine gescheiterte Notiz-Abfrage ändert weder den Exit-Code noch
      `open_note_id` (Test).
- [x] Alle Zahlen im Fortschrittskasten sind gerechnet; im HTML steht keine.
- [x] `CACHE_VERSION` in `web/sw.js` hochgezählt (`v18`).
- [x] „© OpenStreetMap-Mitwirkende“ unverändert sichtbar; keine Cookies, kein
      Tracking, kein `localStorage` dazugekommen.
- [x] Screenshots mit echtem Leaflet (Handy und Desktop) von der
      Produktverantwortung abgenommen, **bevor** die Doku nachgezogen wird
      (2026-12-22).
- [x] Die Produktverantwortung hat das OSM-Formular einmal von Hand geöffnet
      (Marker sitzt auf dem Restaurant, Einfügen klappt), **ohne abzusenden**.
      *Bestätigt am 2026-12-22.*
- [ ] Die Produktverantwortung hat den Meldeweg im Karlsruher OSM-Forum
      angekündigt (Präfix, Textmuster, Ansprechweg). **Vorher geht A-9 nicht
      live.** *Zurückgestellt am 2026-12-22; bis dahin ist die Frage per
      Schalter aus (`NOTIZ_FRAGE_AKTIV = false`, siehe „Umgesetzt“).*
- [ ] Doku nachgezogen (Liste oben), ADR-018 `akzeptiert` an beiden Stellen,
      Status in der Übersicht 🏁. *Doku und ADR-018 sind erledigt; der Status
      bleibt 🚧, bis die beiden Zeilen darüber abgehakt sind.*
- [x] Offen benannt, bis der erste Scan mit Notiz-Abfrage gelaufen ist: „noch
      nicht mit echten Notizen bestätigt“.

## Umsetzungsschritte

1. Zahlen dieser Datei gegen die aktuelle `restaurants.json` nachmessen.
2. Pipeline: Spalte, `fetch_notes()`, Zuordnung, Tests; `export.py` mit
   `openNote`; `init_db()` einmal gegen die eingecheckte DB.
3. Frontend: `frageHtml()`, Notiztext, Link mit `?lat=&lon=`, Klick-Behandlung,
   Dank-Zustand, Fehlerpfad beim Kopieren; `meldeText()` angleichen.
4. Nachschieben der Karte für den aufgeklappten Block, Unterkante gegen
   `#mapControls` gemessen.
5. Fortschrittskasten in `renderFeed()`.
6. Stub-Tests, dann echtes Leaflet in drei Größen; Screenshots vorlegen.
7. Nach Abnahme: `CACHE_VERSION`, Datenschutzseiten, README, TECHNICAL,
   UMGESETZT, CLAUDE.md, Backlog, ADR-018.
8. Ankündigung im Karlsruher OSM-Forum durch die Produktverantwortung, dann
   Livegang.

## Umgesetzt am 2026-12-22

Gebaut auf dem Branch `claude/a-9-osm-notiz`, **nicht live**: Die Frage ist per
Schalter ausgeschaltet, bis der Meldeweg im Karlsruher OSM-Forum angekündigt
ist.

**Schalter `NOTIZ_FRAGE_AKTIV`** (Entscheidung der Produktverantwortung vom
2026-12-22: Die Ankündigung im Forum wird zurückgestellt, das Feature soll
vorerst deaktiviert sein.)

- Eine Konstante in `web/index.html`, Stand `false`. Aus heißt: keine Frage,
  kein „Schon gemeldet“, kein Fortschrittskasten. Das Popup sieht aus wie vor
  A-9 (250 px am Handy), `faktenHtml()` und das Kennzeichen „unbekannt“ sind
  unberührt.
- Eine Konstante im Code und kein URL-Parameter: Mit einem Parameter wäre der
  Meldeweg für jeden mit dem Link offen, also doch live.
- **Bleibt an, weil es das schon vor A-9 gab oder nichts nach außen zeigt:**
  die Meldezeile „⚑ Falsche Angabe melden“ (jetzt mit Kennung, genauem Marker
  und Fehlersatz beim Kopieren) und die Notiz-Abfrage im Wochenscan. Die Abfrage
  liest nur; läuft sie schon vor dem Einschalten, ist sie beim Livegang mit
  echten Antworten der OSM-API bestätigt.
- Mit dem Schalter auf `false` darf der Branch auf `main`. **Einschalten** ist
  der Livegang und braucht die Ankündigung: Konstante auf `true`, den Test
  `test_schalter_ist_aus_bis_zur_ankuendigung` mitziehen, `CACHE_VERSION`
  hochzählen.
- Geprüft in beiden Stellungen: aus → 0 Fragen in 888 Popups, kein Kasten,
  Meldezeile kopiert, keine Anfrage der Seite an OSM; an → alle 113
  Browser-Prüfungen wie zuvor.
- *Ungenau, solange der Schalter aus ist:* `DATENSCHUTZ.md`,
  `web/datenschutz.html` und der Abschnitt „Fehler melden?“ im README
  beschreiben die Frage schon. Sie versprechen nichts Falsches über Daten, nennen
  aber etwas, das man noch nicht sieht.

**Von der Umsetzung festgelegt**

- **Enge bei 360 × 640.** Die Spezifikation ließ offen, ob die gemessene
  Oberkante der Kartenknöpfe genügt oder der Block niedriger werden muss. Die
  Messung: Die Oberkante genügt für Knopf und Hinweis, nicht für den Namen (siehe
  Definition of Done). Zwei Wege, den Block zu kürzen, lagen der
  Produktverantwortung vor und wurden verworfen: Beschriftung streichen und Text
  verkleinern (spart rund 45 px, reicht nicht ganz und liest sich schlechter);
  den Notiztext einklappen (spart rund 95 px, aber man sähe nicht sofort, was
  öffentlich wird).
- **Trefferfläche.** Der Knopf ist 52 × 44 px groß, gezeichnet werden 36 px
  Höhe. So bleiben zwei Fragezeilen bei je 44 px.
- **„Schon gemeldet“ gilt für jede Lieferkarte-Notiz** zum Restaurant, auch für
  eine aus der Meldezeile „Falsche Angabe melden“: Beide tragen Präfix und
  Kennung. Gezeigt wird der Vermerk nur dort, wo sonst die Frage stünde.
- **Meldezeile ohne eingetragene Werte** (609 Restaurants): Der Text lautet dann
  „… mögliche falsche Angabe bei „Name“ (Kennung). Nach meiner Kenntnis stimmt
  hier etwas nicht – bitte prüfen und korrigieren. Danke!“
- **Die älteste Notiz** ist die mit der kleinsten Nummer; ein Vermerk wird nur
  bei aktiven Restaurants gesetzt.
- **Die Warnung bei 1000 Notizen** steht im Log des Scanners, nicht in der
  Abdeckungszeile des Exports: Nur der Scanner kennt die Größe der Antwort.
- **`web/restaurants.json` ist unverändert.** Das Feld `openNote` kommt mit dem
  ersten Scan nach dem Merge; bis dahin fehlt es und gilt als `null`. Die DB ist
  migriert (`open_note_id`). *Folge:* Läuft vor dem Merge ein Wochenscan auf
  `main`, kollidiert die Binärdatei `data/restaurants.db`; dann die Fassung von
  `main` nehmen, der Scanner migriert sie selbst.

**Abweichungen von den Zahlen dieser Datei**

| Stelle | Spezifikation | gemessen |
|---|---|---|
| Popup am Handy, zugeklappt | 304 px (+57) | **309 px** (+61) |
| Popup nach „Ja“ | 542 px | **546 px** |
| Frageblock nach „Ja“ | 289 px | 290 px (bestätigt) |
| `--muted` in der Frage | 5,33:1 | **4,97:1** (steht auf `--bg`) |

**Geprüft**

- Pipeline: 104 Tests grün. Neu: Zuordnung (Präfix, Kennung, späterer
  Kommentar, zwei Notizen), Abfrage (ein `GET`, `User-Agent`, `closed=0`,
  Wiederholung bei 429), gescheiterte und kaputte Antwort lassen alles stehen,
  leere Antwort leert, `REMOVED` leert, `--light` liest mit, nichts in
  `changes`, Export mit `openNote`.
- Browser: 113 Prüfungen mit **echtem Leaflet 1.9.4 und echten Kacheln** an der
  unveränderten Seite, je 360 × 640, 360 × 740 und 1280 × 800. Zählung
  777 / 28 / 83 über alle 888 Popups, acht Antwort-Kombinationen, der gemeinsame
  Beispieltext aus `tests/notiz_beispiel.json`, Zwischenablage (Erfolg,
  abgelehnt, nicht vorhanden), Tab-Folge Website → Zustandszeile → Ja → Nein,
  Sortiersperre der Liste, vier Ecken von Knopf, Hinweis und Fehlersatz,
  Netzwerkprotokoll. Der `L`-Stub war dafür nicht nötig.
- Screenshots aller acht Zustände in drei Größen, abgenommen vor dieser Doku.

**Nicht geprüft, weil aus der Web-Session gesperrt**

- das OSM-Formular: ob der Marker mit `?lat=&lon=` auf dem Restaurant sitzt und
  wie sich das Einfügen am Handy anfühlt;
- die echte Notiz-Abfrage. Antwortformat und Volltextsuche sind aus dem
  Quellcode der OSM-Website abgeleitet. **Noch nicht mit echten Notizen
  bestätigt**, bis der erste Wochenscan nach dem Merge gelaufen ist.

Es wurde keine Notiz abgesendet, auch keine Testnotiz.
