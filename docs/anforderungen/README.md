# Anforderungen

Verfeinerte Ideen — Ergebnis des [Refinement-Prozesses](../PROZESS.md). Rein
technische Aufgaben und kleine Fixes laufen über [`BACKLOG.md`](../BACKLOG.md);
die Trennlinie steht im
[Prozess](../PROZESS.md#anforderung-oder-aufgabe-der-test).

Diese Übersicht ist der Einstieg — und die **einzige Quelle für den Status**: die
Anforderungsdateien selbst führen keinen Status, damit nichts auseinanderlaufen
kann. Eine erledigte Anforderung **bleibt liegen, wo sie ist**; sie ist ab dann
das Protokoll, *warum* es so gelöst wurde. Was bereits umgesetzt ist, steht mit
Begründung in [`UMGESETZT.md`](../UMGESETZT.md).

**Zeile oder Datei?** Eine rohe Idee bleibt eine Zeile in der Tabelle. Erst wenn
mehr dazu steht — Optionen, Zahlen, Querverweise — bekommt sie eine eigene Datei.

**Statuslegende:** `💡 Idee` · `✅ bereit` · `🚧 in Umsetzung` · `🏁 erledigt`
· `🧊 zurückgestellt` · `🗑 verworfen`

## Übersicht

Reihenfolge = was als Nächstes sinnvoll wäre. Kein Zeitplan.

| Nr. | Anforderung | Status | Worum es geht |
|---|---|---|---|
| A-1 | [Standardfilter entschärfen](./A-1-standardfilter-entschaerfen.md) | 🏁 erledigt | Entschieden am 2026-07-25 gegen die Empfehlung: Default ist **„Liefert jetzt"** (Lieferung **und** jetzt geöffnet) — die Karte ist ein Jetzt-Werkzeug, kein Verzeichnis ([ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)). Dazu Chips statt Checkboxen, eigener Abholung-Filter, „unbekannt"-Badges, Leerzustand. |
| A-2 | [Ergebnisliste neben der Karte](./A-2-ergebnisliste.md) | 🏁 erledigt | Umgesetzt am 2026-12-20 wie verfeinert, nach Nachmessung (888 Restaurants, Radius beim 300. Treffer 1,64 statt 1,72 km, keine Weiche gekippt): Tab-Stopps ohne Filter 897 → **10** (Handy, Sheet zu) bzw. 901 → **315** (Desktop), vom Listeneintrag ein Tab bis zum Bestell-Link, 300 Zeilen in 13,5 ms bei 4× Drosselung. [ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md) jetzt `akzeptiert`. Verfeinert am 2026-08-09: dieselben gefilterten Restaurants als Liste — mobil Bottom Sheet, auf dem Desktop dauerhaft neben der Karte (75 % Kartenbreite bei 1280 px), sortiert nach Entfernung zur Kartenmitte, Zustände in Worten ([ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)). Der Ausgangstext ist widerlegt: die Karte ist **nicht** leer für die Tastatur, sondern **884 von 894 Tab-Stopps** — alle „Marker" genannt, und der Bestell-Link im offenen Popup liegt 884 Tabs entfernt. Die Marker verlassen dafür die Tab-Kette. Löst R6 **und** R13. |
| A-3 | [Karte im Vollbild: Overlay + Bottom Sheets](./A-3-header-umbau.md) | 🏁 erledigt | Umgesetzt am 2026-07-26 gegen die Empfehlung, wie entschieden: **Karten-Overlay ohne Header** unter 640 px ([ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md), jetzt `akzeptiert`). Bedienzeile 205,7 px → **68 px**, Karte 70,9 % → **96,6 %** (360 px: 62,3 % → 96,1 %), alle Bedienelemente **44 px** statt 32,4 px. Filter und Feed sind Bottom Sheets mit gemeinsamer Mechanik. R2/R3/R4 und zwei P3-Punkte mit erledigt. |
| A-4 | [Farbsystem entflechten](./A-4-farbsystem.md) | 🏁 erledigt | Umgesetzt am 2026-07-25: drei Token-Ebenen **Marke / Interaktion / Zustand** ([ADR-009](../entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md)). `--accent` (fünf Rollen) und `--ok` (zwei) sind weg, kein Farbwert liegt mehr außerhalb von `:root`, „geschlossen" ist Slate statt Rot, „unbekannt" ein gestrichelter Umriss, alle Kontrastpaare ≥ 4,5:1. Entblockt A-5 und liefert A-3 die Tokens. |
| A-5 | [Pins nach Zustand unterscheiden](./A-5-pins-nach-zustand.md) | 🗑 verworfen | Am 2026-07-26 umgesetzt (~~[ADR-010](../entscheidungen/ADR-010-pin-grammatik-lieferung-und-geschlossen.md)~~: Farbe + Strichart = Lieferung, Größe + Füllstärke = geschlossen) und **am selben Tag zurückgenommen** — die Kreise sahen schlechter aus als die blauen Tropfen ([ADR-011](../entscheidungen/ADR-011-pins-wieder-einheitlich.md)). Im Standardbild waren alle 53 Pins ohnehin identisch, aufgeweitet 774 von 885 „unbekannt". Die Messwerte in der Datei bleiben gültig; **R13 ist wieder offen** und wandert zu A-2. |
| A-6 | [Marker-Clustering ab 300 Treffern](./A-6-clustering-oder-canvas.md) | 🗑 verworfen | **Verworfen am 2026-12-20**, bevor gebaut wurde: Zahlenblasen dienen der Übersicht nicht, und seit A-2 trägt die Ergebnisliste die weite Ansicht ([ADR-014](../entscheidungen/ADR-014-kein-clustering-liste-traegt-die-weite-ansicht.md) ersetzt ADR-012). Bewusster Preis: ohne Filter ruckelt die Karte auf schwächeren Handys (`render()` 157 ms bei 4× Drosselung). Verfeinert am 2026-07-26: ab 300 Treffern fasst `markercluster` die Marker zu Blasen zusammen, darunter bleibt das Bild **unverändert** ([ADR-012](../entscheidungen/ADR-012-clustering-ab-schwelle.md)). Erstmals mit echtem Leaflet gemessen statt mit dem `L`-Stub: bei 885 Frames über 100 ms von 9/12 auf **0/142**, `render()` 386 → 68 ms (4× gedrosselt). Canvas ist durch ADR-011 versperrt, Culling messbar wertlos. |
| A-7 | [Telefonnummer in die Pipeline](./A-7-telefonnummer.md) | 🏁 erledigt | **Umgesetzt am 2026-12-21** wie verfeinert, Screenshots abgenommen; **noch nicht mit echten Nummern bestätigt**, die füllt erst der nächste Scan. **Direkt aus dem Popup anrufen**, auch dort, wo es keine Website gibt. Verfeinert am 2026-12-21, alle vier Weichen wie empfohlen: Pipeline plus schlichter Textlink „📞 Anrufen: …“ (der große Knopf bleibt A-10), Mobilnummern werden übernommen, Änderungen nicht protokolliert (ADR-005), ohne Nummer zeigt das Popup nichts. Nachgemessen: **9 der 67** Lieferdienste haben keine Website, zu den Essenszeiten 5 bis 7 der 38 bis 60 Treffer in „Liefert jetzt“. Rohtext in die neue DB-Spalte, Aufbereitung in `export.py`, im Zweifel keine Nummer. `DATENSCHUTZ.md` muss mit. **Wie viele Nummern es gibt, ist unbekannt**, das zeigt erst der erste Scan mit der neuen Spalte. *Review 2026-12-20:* Wer anruft, umgeht die Plattform-Provision (laut Branchenberichten rund 13 % bei eigener Auslieferung, rund 30 % mit Plattform-Fahrern). |
| A-8 | Filterzustand teilbar und wiederherstellbar machen | 🏁 erledigt | Zusammen mit A-1 gebaut: `?delivery=`/`?takeaway=`/`?open=`/`?cuisine=`/`?q=`, geschrieben per `history.replaceState` und nur dort, wo vom Standard abgewichen wird. Reine URL-Parameter, nichts wird gespeichert. `?nearby=1` bleibt erhalten. |
| A-9 | [Datenpflege per OSM-Notiz anstoßen](./A-9-datenpflege-per-osm-notiz.md) | 🚧 in Umsetzung | **Gebaut am 2026-12-22, per Schalter ausgeschaltet** (`NOTIZ_FRAGE_AKTIV = false` in `web/index.html`): Screenshots mit echtem Leaflet abgenommen, 105 Pipeline-Tests und 113 Browser-Prüfungen grün, OSM-Formular von der Produktverantwortung von Hand geprüft. Offen ist die Ankündigung des Meldewegs im Karlsruher OSM-Forum (zurückgestellt); erst danach wird eingeschaltet. Die Notiz-Abfrage ist noch nicht mit echten Notizen bestätigt (erster Scan nach dem Merge). **Verfeinert am 2026-12-22**, alle sechs Weichen nach Ansicht der Screenshots wie empfohlen: Im Popup steht unter dem Kennzeichen offen die Frage **„Liefert dieses Restaurant? Ja / Nein“** (dazu freiwillig „Und Abholung?“); daraus wird ein genauer Notiztext mit OSM-Kennung und Tag, den die Seite kopiert, bevor sie das OSM-Formular mit dem Marker auf dem Restaurant öffnet. **Die Lieferkarte sendet nie selbst** ([ADR-018](../entscheidungen/ADR-018-osm-notiz-mensch-sendet-pipeline-liest.md), akzeptiert); der Wochenscan liest die offenen Notizen mit und zeigt „schon gemeldet“ statt der Frage. Fortschritt als gerechneter Kasten im Panel „Diese Woche neu“. Betroffen sind 805 von 888 Popups (~~+57~~ +61 px am Handy, gemessen beim Bauen). Geprüft am Quellcode der OSM-Website: Vorausfüllen geht nicht, OSM bremst anonyme Notizen selbst (5/10 in 14 Tagen). QR-Flyer abgetrennt (A-21), Mapping-Abend im Backlog; **vor dem Livegang kündigt die Produktverantwortung den Meldeweg im Karlsruher OSM-Forum an.** *Ausgangstext:* Nutzer sollen Datenlücken (`delivery` zu 87,5 % „unbekannt", ~~143~~ 136 ohne `opening_hours`) aus der App heraus melden — per **anonymer OSM-Notiz**, strikt accountfrei (Richtungsentscheidung 2026-08-07: MapComplete-/Editor-Deep-Link verworfen, Registrierung ist für schnelles Pflegen zu aufwendig; das Abarbeiten der Notiz übernimmt die OSM-Community). Recherche mit Belegen: [docs/recherche/nutzer-motivation-datenpflege.md](../recherche/nutzer-motivation-datenpflege.md). *Review 2026-12-20:* Die Lücke schließt sich nicht von selbst (Juli 64/47/774, Dezember 67/44/777, in 26 Scans zweimal `DELIVERY_CHANGED`). Statt „stimmt nicht" eine Frage mit einem Tipp („Liefert dieses Restaurant? Ja / Nein"), aus der eine genaue Notiz wird; den Fortschritt sichtbar machen („Karlsruhe zu 12,5 % erfasst", aus den Daten gerechnet); dazu ein QR-Flyer für Restaurants und ein Mapping-Abend mit der Karlsruher OSM-Community. Die Notizen beginnen standardmäßig mit „Lieferkarte Karlsruhe –" und sind öffentlich: ein Maß für Nachfrage, das ohne Tracking auskommt. |
| A-10 | [Popup: Aktionen zuerst](./A-10-popup-aktionen-zuerst.md) | 🏁 erledigt | **Umgesetzt am 2026-12-22** wie verfeinert, Screenshots vor der Doku abgenommen; echte Telefonnummern im Knopf zeigt erst der nächste Scan. **Ein Tipp vom Restaurant zur Bestellung.** Verfeinert am 2026-12-21, alle drei Weichen nach Ansicht der Screenshots wie empfohlen: Website (gefüllt) und Anrufen (umrandet) als 44-px-Knöpfe direkt unter Name und Adresse, darunter „Jetzt geöffnet bis 23:00 Uhr“ zum Aufklappen der Wochentabelle, **ein** gestricheltes Kennzeichen „Lieferung und Abholung unbekannt“ (betrifft 609 von 888), „Falsche Angabe melden“ klein und grau ans Ende. Neu gemessen: Das Popup war mit 367 px breiter als ein 360-px-Handy, das ist mit behoben. Schließt R11, F2 und F7a ein; Farben bleiben bei ADR-009, der Rest ist A-17. Hängt nicht davon ab, wie viele Nummern der Scan bringt. |
| A-11 | [Leere Karte mit Ausweg](./A-11-leere-karte-mit-ausweg.md) | 🏁 erledigt | **Umgesetzt am 2026-12-21** wie verfeinert: alte und neue `openStateNow()` stimmen in 252.672 Vergleichen überein, die Vorhersage trifft den Minuten-Scan in 46 von 46 leeren Halbstunden, der Leerzustand kostet 0,35 ms bei 4× Drosselung (mit Parse-Cache, ADR-015 jetzt `akzeptiert`). Verfeinert am 2026-12-20, ADR-007 bleibt: Ist die Karte bei „Jetzt geöffnet“ leer, sagt der Leerzustand, **ab wann wieder** geliefert wird, zweistufig („Ab 7:00 Uhr liefert wieder 1 Restaurant, ab 11:00 Uhr sind es 34“), und bietet **„N geöffnete zeigen“** (Lieferung unbekannt, in Worten) neben „Alle Restaurants zeigen“ an. Das gilt für jede Filterkombination mit „Jetzt geöffnet“ ohne Suchtext. Nachgemessen mit der seiteneigenen Logik: **23 von 168 Stunden** bestätigt (minutengenau 23,0 h, Mo–Do 03–07 Uhr, Sa 03–10 Uhr), Median ~~25~~ **20** (zur halben Stunde), höchstens 61. „Ab wann“ gibt es in 46 von 46 leeren Halbstunden, „geöffnet“ in 38, Abholung nur in 20. Braucht einen Zeitparameter für `openStateNow()` ohne zweiten Parser ([ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)). Das ist zugleich die Vorarbeit für A-15 und „öffnet wieder um …“. A-20 bleibt Idee und ist hier verworfen. |
| A-12 | [Standort zuerst](./A-12-standort-zuerst.md) | 🏁 erledigt | Umgesetzt am 2026-12-22, Screenshots und Handytest bestätigt: 📍 ist beim Öffnen groß und beschriftet („Zeig mir, was in meiner Nähe liefert"), bis man etwas tut. Danach zeigt die Karte die drei nächsten Treffer und nennt Anzahl, Umkreis und das nächste Restaurant; „in der Nähe" endet bei 5 km. Behebt nebenbei den festen Zoom, der am Stadtrand eine leere Karte zeigt. Nichts wird gespeichert, kein Orten ohne Tippen. |
| A-13 | [Stadtteil als Startpunkt](./A-13-stadtteil-als-startpunkt.md) | 🏁 erledigt | Wer seinen Standort nicht freigibt, wählt Stadtteil oder Nachbarort: Die Karte springt hin, nennt die liefernden Restaurants von dort und das nächste außerhalb. **Verfeinert am 2026-12-22**, alle drei Weichen wie empfohlen: Startpunkt statt Filter (ein Filter wäre in 11 von 27 Stadtteilen immer leer), Grenzen einmalig als Datei im Repo ([ADR-020](../entscheidungen/ADR-020-stadtteilgrenzen-von-der-stadt.md)), Nachbarorte wählbar. **Gebaut am 2026-12-25** auf `claude/a-13-stadtteile` mit den amtlichen Stadtteilgrenzen der Stadt Karlsruhe (CC0) statt der aus OpenStreetMap, deren Quelle ungeklärt ist. Doku fertig, **Livegang am 2026-12-26 freigegeben**; danach von der Produktverantwortung auf dem Handy bestätigt (Gerät nicht festgehalten). Erledigt auch Backlog F5. |
| A-14 | Gastro-Radar: Feed als RSS und Monatsrückblick | 💡 Idee | „Diese Woche neu" zeigt, was keine Lieferplattform zeigt: Neueröffnungen und Schließungen. `export.py` könnte daraus eine statische RSS-/Atom-Datei schreiben (kein Tracking, Feedreader holen nur die Datei) und einen Monatsrückblick – ein Grund, die Seite auch ohne Hunger zu öffnen, und Stoff für Lokalmedien. ~~Erst nach F3 und dem Feed-Fenster-Punkt im Backlog~~ – beide sind seit dem 2026-12-21 erledigt, der Weg ist frei. |
| A-15 | [„Nach 22 Uhr offen“](./A-15-nach-22-uhr-offen.md) | 🏁 erledigt | **Umgesetzt am 2026-12-21** wie verfeinert: `passt()` mit dem Chip gleich `openStateAt(…, spaetAt)` in 596.736 Vergleichen (888 × 672 Viertelstunden), alle Zahlen der Spezifikation mit der aktuellen `restaurants.json` reproduziert, `?spaet=1`, Leerzustand mit eigenem Ausweg, Screenshots beider Pfade vor der Doku freigegeben. Verfeinert am 2026-12-21, alle drei Weichen wie empfohlen: ein Chip **„🌙 Nach 22 Uhr offen“** im Filter-Sheet, standardmäßig aus und mit allen Filtern kombinierbar. Geprüft wird 22 Uhr des laufenden Abends, nach 22 Uhr „jetzt“ (ADR-017). Badge, Liste und Leerzustand sprechen weiter über jetzt, ADR-007 bleibt, kein neues ADR. Gemessen mit der seiteneigenen Logik: 22 Uhr ist die Kante (Fr 52 Lieferdienste um 21:59 Uhr, 36 um 22:00 Uhr, 16 um 23:00 Uhr), „Liefert jetzt“ Fr 19:30 Uhr 60 → 36. **„Sonntag offen“ ist verworfen**: 58 der 63 auswertbaren Lieferdienste haben sonntags offen, als Planungsfilter wäre er Verzeichnis. Korrektur am Ausgangstext: 752 Restaurants haben Öffnungszeiten, **688** sind auswertbar. |
| A-16 | Link auf ein einzelnes Restaurant | 💡 Idee | `?place=node/123` öffnet die Karte auf dem Restaurant mit offenem Popup, zum Teilen per Messenger. Passt zur Regel „Zustand in die URL" (wie A-8). Offene Frage: Ein Restaurant, das der Standardfilter gerade ausblendet, muss trotzdem erscheinen. |
| A-17 | Design aus einem Guss | 💡 Idee | Im Code ist das Farbsystem sauber, auf dem Bildschirm prägen fremde Farben das Bild: Leaflet-blaue Pins, ein zweites Blau am Bestell-Link (F2), Browser-Blau am ✕ der Suche, Emoji-Farben. Rot hat zu viele Aufgaben: Marke, aktive Filter, ein Fokusrahmen, der wie ein Eingabefehler aussieht, Zählpillen, die wie Benachrichtigungen wirken, und „🔴 Jetzt geschlossen" gegen ADR-009 („geschlossen" ist Slate). Vorschlag: Blau wird die Interaktionsfarbe, dann gehören die blauen Pins aus ADR-011 zum System; Rot bleibt Marke und „neu". Dazu Kacheln entsättigen, 5 statt 12 Schriftgrößen, weniger als 7 Eckenradien, SVG-Icons statt Emoji, ein Symbol und ein Wort für Lieferung (heute 🚴, 🚚 und ✔, „Lieferung" und „Lieferservice"), 🕒 nicht doppelt belegen, die Attribution auf dem Handy nur einmal. **Kehrt [ADR-009](../entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md) teilweise um und braucht ein neues ADR** – und vor dem Bauen echte Screenshots zur Entscheidung (Lehre aus A-5). |
| A-18 | Filter „vegan/vegetarisch" | 💡 Idee | Über `diet:vegan`/`diet:vegetarian`. Die Pipeline liest diese Tags nicht, die Abdeckung in Karlsruhe ist unbekannt: erst messen (aus der Web-Session ist Overpass nicht erreichbar), dann entscheiden. Braucht eine neue DB-Spalte; ungetaggt heißt „unbekannt", nicht „nein" ([ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)). |
| A-19 | Favoriten | 💡 Idee | Stammläden schnell wiederfinden. Lokal gespeichert verstieße das gegen die eigene Regel „kein `localStorage`" und bräuchte ein ADR; die Regel ist strenger als das Versprechen „kein Tracking", denn Daten, die das Gerät nie verlassen, verfolgen niemanden. Variante innerhalb der Regel: die Favoriten als URL (`?fav=…`), die man als Lesezeichen ablegt. |
| A-20 | Startfilter „Jetzt geöffnet" | 💡 Idee | Zur Wiedervorlage mit neuen Zahlen: freitags um 19:30 zeigt „Liefert jetzt" 60 Restaurants; offen sind 614, davon 523 mit unbekanntem Lieferstatus. In 23 von 168 Wochenstunden ist die Startkarte leer (Woche vom 14. bis 20.12.). „Jetzt geöffnet" als Standard mit Lieferung als Schalter würde besser zu den Daten passen. **Kehrt [ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md) um und braucht ein neues ADR;** A-11 ist die Variante, die ADR-007 stehen lässt. |
| A-21 | QR-Flyer für Restaurants | 💡 Idee | Ein Zettel für die Theke oder die Tüte: „Stimmt dein Eintrag?“ mit QR-Code, der die Karte beim eigenen Restaurant öffnet. Abgetrennt aus A-9 am 2026-12-22, weil es keine Softwarefunktion ist; der Software-Anteil ist der Link auf ein einzelnes Restaurant (A-16), ohne den der Code nur auf die Startkarte zeigen kann. Offen: Wer druckt und verteilt, und ob Wirte lieber direkt in OpenStreetMap eintragen (README, „Du bist ein Restaurant“). |

## Abhängigkeiten auf einen Blick

```
A-1 (Standardfilter) 🏁 ─┬──►  A-5 (Pins nach Zustand) 🗑 ◄──  A-4 (Farbsystem) 🏁
                         │     gebaut und zurückgenommen (ADR-011)
                         ├──►  A-6 (Clustering) 🗑 verworfen 2026-12-20 (ADR-014);
                         │     die weite Ansicht trägt die Liste aus A-2
                         └──►  A-8 (Filter in der URL) 🏁 mitgebaut

A-4 (Farbsystem) 🏁 ──────────►  A-3 (Overlay + Sheets) 🏁 ──►  A-2 (Ergebnisliste) 🏁
                                 erbt die Tokens               erbt die Sheet-Mechanik
                                                               — und erbt von A-5 🗑
                                                               den Befund R13 selbst
```

**Keine Anforderung ist mehr blockiert.** A-1 ist am 2026-07-25 entschieden
([ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)) und
umgesetzt, A-8 gleich mit; A-4 ist am selben Tag umgesetzt
([ADR-009](../entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md)). Damit
sind **beide Kanten auf A-5 erledigt** — A-5 ist die nächste Verfeinerung. A-6
ist keine Voraussetzung mehr, weil der Default eng geblieben ist.

**A-6 ist am 2026-12-20 verworfen worden**, nachdem es seit 2026-07-26
verfeinert war und auf grünes Licht wartete
([ADR-014](../entscheidungen/ADR-014-kein-clustering-liste-traegt-die-weite-ansicht.md)
ersetzt [ADR-012](../entscheidungen/ADR-012-clustering-ab-schwelle.md)):
Zahlenblasen dienen der Übersicht nicht, und seit A-2 findet man in vielen
Treffern über die Liste. Die Verfeinerung bleibt als Protokoll gültig. Die Verfeinerung hat den Ausgangstext in zwei Punkten
widerlegt: `L.canvas()` „ohne neue Lib" gibt es nicht — `preferCanvas` wirkt nur
auf Vektorlayer, also wäre es der von
[ADR-011](../entscheidungen/ADR-011-pins-wieder-einheitlich.md) abgewählte
`circleMarker` —, und Sichtfeld-Culling ist messbar wertlos (bei Zoom 12 liegen
618 von 885 im Bild). Erstmals wurde gegen **echtes** Leaflet gemessen statt
gegen den `L`-Stub, der kein DOM erzeugt und die Kosten deshalb nicht sehen kann:
bei 885 Markern und 4× CPU-Drosselung fallen 9 von 12 Frames über 100 ms, mit
Clustering 0 von 142. Das Standardbild (21 Treffer) bleibt dabei unangetastet —
„immer clustern" hätte 14 der 21 Restaurants hinter Zahlen versteckt, ohne dort
etwas zu gewinnen.

**A-5 wurde am 2026-07-26 umgesetzt und am selben Tag zurückgenommen.**
[ADR-010](../entscheidungen/ADR-010-pin-grammatik-lieferung-und-geschlossen.md)
hatte die Pin-Grammatik auf zwei Achsen festgelegt;
[ADR-011](../entscheidungen/ADR-011-pins-wieder-einheitlich.md) kehrt das um,
weil die Kreise schlechter aussahen als Leaflets blaue Tropfen — im Standardbild
waren die 53 sichtbaren Pins ohnehin identisch. Die Pin-Achsen sind seither
**geschlossen, nicht frei**: sie überhaupt wieder zu belegen — farbig, über die
Größe, ganz oder teilweise — braucht einen neuen ADR. Damit sind ~~**vier der
zwanzig Anforderungen erledigt**; offen sind A-2 und A-6 (beide verfeinert,
warten auf Freigabe)~~ seit dem 2026-12-20 **fünf der zwanzig Anforderungen
erledigt** (A-2 dazu), seit dem 2026-12-21 **sechs** (A-11), am selben Tag **sieben** (A-15) und **acht** (A-7), seit dem 2026-12-22 **neun** (A-10) und **zehn** (A-12), seit dem 2026-12-26 **elf** (A-13); offen sind ~~A-6 (verfeinert, wartet auf Freigabe) sowie~~
~~A-9,~~ ~~A-12,~~ ~~A-13,~~ A-14 und A-16 bis A-20 (noch Ideen; seit dem 2026-12-22 ist A-9 ~~verfeinert und wartet auf Freigabe~~ gebaut und wartet auf die Ankündigung im OSM-Forum, neu als Idee ist A-21), verworfen sind A-5 und (seit dem
2026-12-20) A-6.

**Befund R13 war damit wieder offen** („welche Restaurants liefern / geöffnet
sind, ist nur nach Antippen sichtbar") — und wurde nicht erneut über die Pins
gelöst, sondern am 2026-12-20 über **A-2**: auf dem Desktop steht die Liste
dauerhaft neben der Karte, unter 640 px ist sie ein Tipp entfernt. Das war der
bessere Weg:
eine Liste hat beliebig viele Worte, ein 20-px-Punkt vier Kanäle, und für
Screenreader existieren farbige Kreise ohnehin nicht.

**A-2 ist seit 2026-12-20 umgesetzt**
([ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md),
jetzt `akzeptiert`); verfeinert war sie seit dem 2026-08-09. Die Verfeinerung hat den Ausgangstext in zwei Punkten
widerlegt — gemessen gegen echtes Leaflet 1.9.4, nicht gegen den `L`-Stub, der
weder Tab-Ketten noch Zeilenhöhen kennt: die Karte ist für die Tastatur **nicht
leer**, sondern stellt **884 von 894 Tab-Stopps (98,9 %)**, alle mit demselben
Namen „Marker"; und vom fokussierten Marker bis zum Inhalt seines eigenen
offenen Popups sind es **884 Tabs**, weil Leaflets `popupPane` hinter dem
`markerPane` liegt — der Bestell-Link aus Schritt 3 der Kernschleife ist per
Tastatur unerreichbar. Die Liste wird deshalb der barrierefreie Hauptweg, und
die Marker verlassen die Tab-Kette (`keyboard: false`, `alt: ""`) — eine
benannte Ausnahme von ADR-011s Wortlaut, die dessen Gegenstand, das *Aussehen*
der Pins, nicht anfasst. Zwei weitere Messwerte tragen die Form: ein viertes
Element in der Bedienzeile bricht sie von 44 px auf **96 px** (der Öffner sitzt
deshalb in `#mapControls`), und Tempo ist kein Argument — 884 Zeilen kosten
42 ms gegen 386 ms für 884 Marker. **Eine Weiche ging gegen die Empfehlung:**
die Liste deckelt bei 300 Zeilen, obwohl kein Tempo-Grund dafür gemessen wurde;
mit der Entfernungssortierung ist der Deckel ein Radius von 1,72 km, und die
Liste benennt den Unterschied zu `#count` selbst.

**A-4 kam vor A-3**, weil beide denselben `<style>`-Block anfassen, A-4 aber kein
Layout ändert: A-3 hat direkt auf den Farbrollen aufgebaut, statt die alten
Namen erst zu übernehmen und später zu ersetzen — und setzt selbst keinen
Farbwert außerhalb von `:root`. Praktische Folge: A-4 hat `CACHE_VERSION` `v3`
verbraucht, A-3 steht auf `v4`. **A-3 ist seit 2026-07-26 umgesetzt**; damit
sind vier der acht Anforderungen erledigt und keine ist mehr blockiert.

**A-2 erbt die Sheet-Mechanik.** Sie war nie durch A-3 blockiert, aber A-3 ist
der günstigere Weg dorthin: `openSheet()` samt Griff, Wischen, Fokus-Führung,
`Escape` und der Regel „nur eines gleichzeitig" ist bewusst wiederverwendbar
gebaut — die Ergebnisliste wird ihr **dritter** Nutzer und braucht keinen
eigenen Panel-Entwurf mehr
([ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md)).
Mit dem Rückbau von A-5 kommt eine zweite Erbschaft dazu: A-2 ist jetzt der
**einzige** geplante Weg, einen Zustand ohne Antippen zu zeigen — die drei
Lieferzustände müssen dort in Worten stehen, nicht als Farbe. Die Verfeinerung
hat das eingelöst und die Mechanik an einer Stelle erweitert: über 640 px ist
die Liste **kein** Sheet, sondern ein Panel mit eigenem Zustand — die Regel „nur
eines gleichzeitig" bekommt dieselbe Breiten-Ausnahme, die `filter` dort schon
hat.

**Zwei Layout-Pfade, ab jetzt dauerhaft.** Unter und über 640 px sieht die Seite
verschieden aus; jede künftige UI-Änderung ist in **beiden** zu prüfen. Die
Bedienzeile ist außerdem auf drei Elemente fest — neue Bedienelemente gehören
ins Sheet, sonst wächst sie wieder zu, woran der alte Header gescheitert ist.

**A-10 bis A-20 stammen aus dem Review vom 2026-12-20** und sind rohe Ideen
ohne eigene Datei. Die Fehler aus demselben Review (F1–F7) stehen als Aufgaben
in [`BACKLOG.md`](../BACKLOG.md). Drei Abhängigkeiten sind schon absehbar: A-14
(Gastro-Radar) setzte F3 und den Feed-Fenster-Punkt im Backlog voraus (beide
seit dem 2026-12-21 erledigt); A-10
(Popup) bekommt seine Hauptaktion aus A-7 (seit dem 2026-12-21 gebaut) und ist seit dem 2026-12-22 umgesetzt; A-11 und A-20 antworten auf
dieselbe Messung, die leere Startkarte in 23 von 168 Wochenstunden – A-11 lässt
ADR-007 stehen, A-20 kehrt es um. A-11 ist am 2026-12-20 verfeinert und am
2026-12-21 umgesetzt worden; ADR-007 bleibt, A-20 bleibt Idee. Der Zeitparameter für
`openStateNow()`, den A-11 dafür gebaut hat
([ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)),
ist zugleich die Vorarbeit für A-15 und „öffnet wieder um …“. Ein neues ADR brauchen A-17 und A-20, A-19 nur
dann, wenn es doch `localStorage` sein soll. Den größten Hebel sah das Review
trotzdem bei **A-2**: ohne Liste tippt man sich durch lauter gleiche Pins.
A-2 ist seit dem 2026-12-20 gebaut; F1 und F4 aus demselben Review gingen
unmittelbar davor in Betrieb, weil die Liste sonst beide geerbt hätte (F1 hätte
ihr Sheet verdeckt, F4 ihren Leerzustand).

## Neue Anforderung aufnehmen

Schritt 7 des [Refinement-Prozesses](../PROZESS.md):

1. Für eine rohe Idee genügt eine neue Zeile mit Status `💡 Idee`.
2. Zur Verfeinerung [`_vorlage.md`](./_vorlage.md) nach
   `A-<nächste Nr>-<kurz-titel>.md` kopieren und ausfüllen (Nummern werden nicht
   wiederverwendet, auch nicht bei `🗑 verworfen`), dann die Zeile verlinken und
   auf `✅ bereit` setzen.
3. Status ausschließlich hier pflegen — auch später bei `🚧` und `🏁`.

> Diese Liste ersetzt seit 2026-07-25 `backlog/IDEEN.md` und den UX-Teil von
> `backlog/READY-FOR-DEV.md`. Die drei Stufen-Dateien (Ideen → Ready for Dev →
> Done) sind aufgelöst: Statuswechsel sind jetzt ein Wort in der Tabelle oben
> statt eines Textumzugs zwischen Dateien. Die Kürzel `R…`/`P…` aus dem
> UI/UX-Review vom Juli 2026 bleiben erhalten.
