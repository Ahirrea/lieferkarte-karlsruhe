# A-10 Popup: Aktionen zuerst

[← Anforderungen](./README.md) · [Prozess](../PROZESS.md)
· Status siehe [Übersicht](./README.md#übersicht)

**User Story:** Als hungrige Person mit einem Restaurant vor Augen möchte ich
sofort auf dessen Website kommen oder dort anrufen können, um zu bestellen, ohne
vorher eine Tabelle und Datenlücken zu lesen.

**Verfeinert am:** 2026-12-21 (Stand `main` 1bdfd77, `web/restaurants.json` mit
dem Scan vom 20.12.2026, 888 Restaurants, noch ohne Telefonnummern)
**Bedient PRD:** §5 Kernschleife Schritt 3, §3 Ziele (direkter Weg zum Restaurant)
**Eingeschränkt durch:** [ADR-004](../entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md),
[ADR-006](../entscheidungen/ADR-006-pwa-network-first.md),
[ADR-007](../entscheidungen/ADR-007-standardfilter-liefert-jetzt.md),
[ADR-008](../entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md),
[ADR-009](../entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md),
[ADR-013](../entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md),
[ADR-015](../entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md),
[ADR-017](../entscheidungen/ADR-017-oeffnungszeiten-nacht-gehoert-zum-vortag.md)

## Ausgangstext (Zeile in der Übersicht, Review 2026-12-20)

> Anrufen (mit A-7) und Website als Knöpfe ganz oben, „offen bis 23:00" statt der
> Wochentabelle (die zum Aufklappen), die „unbekannt"-Kennzeichen leiser – bei
> 87,5 % ist eine Wissenslücke sonst das Erste, was man liest; ADR-007 verlangt
> das ausdrückliche „unbekannt", leiser heißt also nicht weg –, „Falsche Angabe
> melden" klein und grau ans Ende. Schließt die Backlog-Punkte R11, F2 und F7a ein.

## Messung

Chromium mit echtem Leaflet 1.9.4, Uhr auf Freitag, 19:30 Uhr gestellt, alle 888
Popups der Reihe nach geöffnet.

| Befund | Wert |
|---|---|
| ohne Website | 354 von 888, bei den Lieferdiensten 9 von 67 (bestätigt) |
| Website, aber weder Lieferung noch Abholung „ja“ (F7a) | 368 von 534; „bestellen“ passt bei 166 (bestätigt) |
| Lieferung **und** Abholung unbekannt | **609** (69 %), mindestens eines 805 |
| Öffnungszeiten auswertbar / nur als Text / keine | 688 / 64 / 136 |
| ohne Adresse (heute eine leere Zeile) | 217 |
| Höhe der Textlinks | 17 px (bestätigt) |
| „heute“-Balken über den Rand hinaus | 4,8 px (bestätigt) |

Lieferung ist weiter bei 87,5 % (777 von 888) unbekannt, der Ausgangstext stimmt.
Für das Popup zählt aber mehr, dass bei 69 % **beide** Kennzeichen „unbekannt“ sagen.

**Zwei Befunde, die bisher nirgends standen:**

1. **Das Popup ist breiter als ein 360-px-Handy.** `maxWidth: 320` meint nur den
   Inhalt, mit Rand sind es bei den meisten Restaurants **367 px**. Geöffnet
   reicht es bis x = 379, das ✕ liegt dann außerhalb des Bildschirms.
2. **Aufgeklapptes wächst nach oben.** Leaflet verankert Popups unten. Die
   Tabelle schöbe Name und ✕ unter die Bedienzeile (im Prototyp gesehen: Oberkante
   12 px, die Bedienzeile endet bei etwa 68 px). Beim Meldetext ist das schon heute so angelegt.

## Andockpunkte im Code

**Wiederverwendbar** (alles in `web/index.html`)

- `popupHtml(r)` ist die einzige Quelle für Karte, Liste und Feed.
- `parseOpeningHoursCached()`, `openStateAt()`, `zeitPlus()`, `uhrzeit()`,
  `amTag()`, `wiederOffen()`, `formatOpeningHours()`: alles, woraus „offen bis …“
  entsteht, ist da.
- `.badge-*`, `--aktion`, `--aktion-hover`, `--aktion-schwach`, `--auf-farbe`,
  `--muted`: keine neue Farbe nötig.
- `r.phone = { tel, text }` oder `null` aus
  [A-7](./A-7-telefonnummer.md#umfang--nicht-umfang).

**Fehlt**

- `offenBis(r, at)`, das Gegenstück zu `wiederOffen()`; Knopf-Stile mit genug
  Spezifität gegen `leaflet.css`; eine Popup-Breite, die sich nach der Karte
  richtet; das Nachschieben der Karte beim Aufklappen.

## Spannung zu Nicht-Zielen — und Auflösung

1. **ADR-007: „unbekannt“ nie als „nein“, im Popup ausdrücklich ausgewiesen.**
   *Auflösung:* Das Wort bleibt immer stehen, nur Platz und Zahl der Rahmen ändern sich.
2. **ADR-009: „unbekannt“ ist ein gestrichelter Umriss.** Bleibt so, auch das
   gemeinsame Kennzeichen ist gestrichelt und leer.
3. **ADR-013: Aus der Liste führt ein Tab zum Bestell-Link.** Bleibt so, weil die
   Knöpfe vor der aufklappbaren Zeile stehen. Das war ein Grund für Aufbau A.
4. **ADR-004/015: nur ein Öffnungszeiten-Parser.** `offenBis()` liest nur
   `parsed.byDay` und fragt den Zustand über `openStateAt()` ab.
5. **Keine Bestellabwicklung (PRD §4).** Kein Konflikt: Die Knöpfe führen weg von der Karte.
6. **Abgrenzung zu [A-17](./README.md#übersicht) (Design aus einem Guss).** A-17
   will die Interaktionsfarbe auf Blau drehen und dafür ADR-009 ändern. A-10 nimmt
   das nicht vorweg: Die Knöpfe verwenden nur vorhandene Tokens und folgen einem
   späteren Farbwechsel von selbst. Emoji, 🟢/🔴 in den Kennzeichen, Schriftgrößen,
   Eckenradien und Pins bleiben A-17.

## Lösungsraum

Verglichen an Screenshots (360 und 1280 px, echtes Leaflet und echte Kacheln,
erfundene Restaurants und Nummern), gebaut auf einer Kopie außerhalb des Repos.

| Aufbau | Popup-Höhe Median, alle / Lieferdienste | Tabs aus der Liste bis zur Website | |
|---|---|---|---|
| heute | 247 / 248 px | 1 | |
| **A: Knöpfe, dann „offen bis“** | **224 / 244 px** | **1** | gewählt |
| B: „offen bis“, dann Knöpfe | 225 / 249 px | 2 | Zustand vor der Aktion, aber ein Tab mehr |
| C: heutige Reihenfolge mit Knöpfen | 275 / 296 px | 1 | kleinster Umbau, höheres Popup, kein „offen bis“ |

Weil es noch keine Nummern gibt, enthalten diese Höhen keinen Anruf-Knopf. Bei
Restaurants mit Website ändert er nichts an der Höhe, solange die Nummer in eine Zeile passt.

## Entscheidungen (mit Begründung)

Die ersten drei hat die Produktverantwortung am 2026-12-21 nach Ansicht der
Screenshots getroffen, alle wie empfohlen.

1. **Aufbau A: Knöpfe direkt unter Name und Adresse, darunter „offen bis …“.**
   Wer das Popup öffnet, will handeln, und im Standardfilter „Liefert jetzt“
   haben ohnehin alle offen. Bewusster Preis: Bei geschlossenen Restaurants steht
   der Knopf über „Jetzt geschlossen“. *Verworfen:* B und C (siehe Tabelle).
2. **Nebeneinander, Website gefüllt, Anrufen umrandet.** Gibt es nur eines von
   beiden, ist es gefüllt und über die volle Breite. Die Website funktioniert auf
   jedem Gerät, `tel:` am Desktop oft nicht; und die Regel trägt, egal wie viele
   Nummern der Scan bringt. Der Ausgangstext nannte das Anrufen zuerst.
   *Verworfen:* beide gefüllt (wieder zwei gleich laute rote Aktionen, R11);
   untereinander (50 px mehr Höhe).
3. **Ein gemeinsames Kennzeichen „Lieferung und Abholung unbekannt“**, bei nur
   einer Lücke „Lieferung unbekannt“ oder „Abholung unbekannt“. Halbiert die
   Rahmen bei 609 Restaurants. *Verworfen:* reiner grauer Text (weicht von ADR-009
   ab, bräuchte ein neues ADR); zwei Kennzeichen wie heute.

Technische Festlegungen (ohne eigene Rückfrage):

4. **Die Zustandszeile ist selbst der Aufklapper** (`<details>`/`<summary>`).
   Spart eine Zeile „Öffnungszeiten anzeigen“ und funktioniert ohne JavaScript.
5. **Nicht auswertbare Öffnungszeiten (64) bleiben offen sichtbar**, mit
   „🕒 Öffnungszeiten:“ wie heute. Zugeklappt stünde dort nur, dass es etwas gibt.
6. **„und bestellen“ nur bei `delivery === true` oder `takeaway === true`** (F7a),
   als kleine zweite Zeile im Knopf.
7. **Fehlen Website und Nummer, gibt es keine Knopfzeile und keinen Hinweis**
   (wie A-7, Entscheidung 4). Heute betrifft das 354 Restaurants.
8. **Popup-Breite und Nachschieben gehören dazu.** Knöpfe, die am 360-px-Handy
   abgeschnitten sind, und eine Tabelle unter der Bedienzeile wären neue Fehler.

Ein neues ADR ist nicht nötig: Keine Regel wird geändert, die Weichen binden nur diese Anforderung.

**Bis zum Scan offen:** Keine Entscheidung hängt an der Abdeckung. Unbestätigt
bleibt nur, wie echte Nummern im Knopf aussehen (Länge, Umbruch). Der nächste Scan
ist für Sonntag, 27.12.2026, geplant.

## Umfang / Nicht-Umfang

- **Rein:** Umbau von `popupHtml()`, `offenBis()`, Knopf-Stile, Popup-Breite,
  Nachschieben, R11, F2, F7a, Leerzeile über den Links, „heute“-Balken, leere Adresszeile.
- **Raus:** Farbwechsel und alles Übrige aus A-17; Text und Ablauf der Meldung
  ([A-9](./README.md#übersicht)); die Ergebnisliste (dort bleibt „jetzt geöffnet“
  ohne „bis“); das 24-px-✕ und die Zoom-Knöpfe (eigener Backlog-Punkt); das
  Feed-Popup für nicht mehr gelistete Restaurants; Pipeline und JSON.

## Spezifikation

### Reihenfolge im Popup

1. Name; Adresse (Zeile entfällt ohne Adresse)
2. **Knopfzeile** (entfällt ohne Website und Nummer)
3. **Zustandszeile**, aufklappbar zur Wochentabelle
4. Kennzeichen: erst ja/nein und Betriebsstatus, dann das eine „unbekannt“
5. Küche
6. „⚑ Falsche Angabe melden“

### Knopfzeile

| Website | Nummer | Anzeige |
|---|---|---|
| ja | ja | `Zur Website →` gefüllt, `📞 Anrufen` umrandet, je halbe Breite |
| ja | nein | `Zur Website →` gefüllt, volle Breite |
| nein | ja | `📞 Anrufen` gefüllt, volle Breite |
| nein | nein | keine Zeile |

- Zweite, kleinere Zeile: „und bestellen“ (Entscheidung 6) bzw. `phone.text`.
  Die Nummer bleibt also immer lesbar, auch am Desktop.
- Echte `<a>`: Website mit `target="_blank" rel="noopener"`, `tel:` ohne `target`.
  Alles durch `esc()`. Ohne `phone.tel` kein Anruf-Knopf.
- Mindestens 44 px hoch, beide Knöpfe gleich hoch. Lange Nummern brechen um.
- Gefüllt: `--aktion` mit `--auf-farbe`, Hover `--aktion-hover`. Umrandet: Rand
  und Text `--aktion` auf `--panel`, Hover `--aktion-schwach`.
- Selektoren mit `.leaflet-container` davor, sonst gewinnt
  `.leaflet-container a { color: #0078A8 }` (F2). Das gilt auch für den
  Link „📋 Text kopieren …“ in der Meldung.

### Zustandszeile

| Zustand | Zeile |
|---|---|
| offen, Ende bekannt | `🟢 Jetzt geöffnet` bis 23:00 Uhr |
| offen ohne Ende (`24/7`) | `🟢 Jetzt geöffnet` rund um die Uhr |
| geschlossen, Öffnung in 7 Tagen | `🔴 Jetzt geschlossen`, darunter „Öffnet wieder morgen um 11:00 Uhr“ |
| geschlossen, keine Vorhersage | `🔴 Jetzt geschlossen` |
| nicht auswertbar | keine Zeile, Tabelle offen (Entscheidung 5) |
| keine Öffnungszeiten | nichts, wie heute |

- `offenBis(r, at)`: `null`, wenn nicht sicher offen. Sonst alle Intervallenden
  von gestern bis in 7 Tagen sammeln und das **erste** nehmen, an dem
  `openStateAt()` nicht mehr `true` ist. So zählt `11:00–24:00` plus
  `00:00–02:00` am Folgetag als durchgehend. Kein solches Ende: „rund um die Uhr“.
- Bei Betriebsstatus ungleich `OPERATIONAL` keine Vorhersage: kein „bis …“, analog zu `wiederOffen()`.
- Eine Uhrzeit nach Mitternacht steht ohne Tag („bis 1:00 Uhr“).
- Derselbe `at` für alles, wie heute. Die Zeile ist mindestens 44 px hoch, der
  Pfeil per CSS gezeichnet und nicht vorgelesen. Zugeklappt ist der Startzustand, nichts wird gemerkt.
- Der „heute“-Balken bleibt innerhalb des Inhalts, die Uhrzeiten brechen nicht am Gedankenstrich um.

### Falsche Angabe melden

Am Ende, `--muted`, normale Schriftstärke, 0,75 rem, Zeile 32 px hoch. Das
unterschreitet bewusst die 44 px der Hauptbedienung: Es ist eine Nebenaktion
und liegt über den 24 px aus WCAG 2.5.8. Inhalt und Kopierlogik (`.meld-copy`) bleiben.

### Breite und Nachschieben

- `maxWidth` des Inhalts ist das Kleinere aus 320 px und Kartenbreite − 24 px
  Abstand − Popup-Rand (gemessen 47 px); `minWidth` so, dass Knöpfe und Tabelle beim Aufklappen
  passen (Prototyp: 289 px). Beim Öffnen rechnen, weil sich die Kartenbreite durch
  Drehen und das Listen-Panel ändert.
- Beim Aufklappen (`toggle`, auch für die Meldung) die Karte per `map.panBy()` so
  weit schieben, dass die Oberkante unter der Bedienzeile liegt. Passt das Popup
  nicht ganz ins Bild, muss der gerade aufgeklappte Teil sichtbar sein: Mit
  offenem Meldetext wird es bei 360 px bis zu 647 px hoch (Median 460).
- **Nicht `popup.update()`**: Das baut den Inhalt neu und klappt wieder zu.
- **Falle:** Der Tipp ins Popup hebt `listeSortierSperre` auf (`pointerdown` auf
  `#map`), das folgende `moveend` sortiert dann die Liste neu. Vor dem `panBy()`
  die Sperre wieder setzen, wenn sie vor dem Tipp galt.

### Randfälle

| Fall | Verhalten |
|---|---|
| `phone` fehlt ganz (alte JSON im Offline-Cache) | wie ohne Nummer |
| Lieferung „nein“, Abholung unbekannt | „kein Lieferservice“ gefüllt, daneben „Abholung unbekannt“ |
| schließt genau jetzt | geschlossen (Intervallende exklusiv) |
| Popup bleibt über die Schließzeit offen | Stand beim Öffnen, wie heute |
| Feiertag | kann danebenliegen wie „jetzt geöffnet“ (ADR-015) |

### Barrierefreiheit

Tab-Folge: Website, Anrufen, Zustandszeile, Meldung, ✕. Knopf-Name mit Leerzeichen
zwischen den Zeilen („Zur Website und bestellen“); Pfeil → und 📞 sind
`aria-hidden`. Sichtbarer Fokusring in `--aktion` an Knöpfen und beiden
Aufklappern. Der Zustand steht in Worten, Farbe trägt ihn nie allein.

### Testplan

Playwright mit echtem Leaflet, 360 und 1280 px:

- **`offenBis()` gegen einen Minuten-Scan** mit `openStateAt()`: alle echten
  Texte × jede Viertelstunde einer Woche. Der Prototyp stimmte in 424.704 von
  424.704 Vergleichen (632 auswertbare Texte, wenige davon erfunden). `24/7` kommt
  in den Daten nicht vor und braucht einen eigenen Testfall.
- Alle vier Zeilen der Knopf-Tabelle, jede Zeile der Zustandstabelle, alle neun
  Kombinationen aus Lieferung und Abholung (nie „nein“ bei `null`).
- Alle 888 echten Popups: kein Überlauf, „bestellen“ genau bei den 166.
- Bei 360 px liegen Popup und ✕ ganz im Bild (`getBoundingClientRect`,
  `elementFromPoint`), zu und aufgeklappt. Berechnete Farben der Links stammen aus `:root`.
- Aus der Liste: ein Tab zur Website; Aufklappen sortiert die Liste nicht neu.
- Öffnen aus Karte, Liste und Feed; eingeschleustes HTML in Name und Nummer.
- Unittests bleiben grün (keine Pipeline-Änderung).
- **Screenshots zur Abnahme, bevor die Doku nachgezogen wird** (Lehre aus A-5).

### Doku

`docs/UMGESETZT.md`, `README.md`, `CLAUDE.md`, die Übersicht; in `docs/BACKLOG.md`
R11, F2 und F7a abhaken. `DATENSCHUTZ.md` und `docs/TECHNICAL.md` nur, falls sie das Popup beschreiben.

## Definition of Done

- [x] Reihenfolge, Knöpfe, Zustandszeile und Kennzeichen wie oben, in beiden Layout-Pfaden.
- [x] `offenBis()` stimmt in allen Vergleichen mit dem Minuten-Scan überein; kein zweiter Parser.
- [x] `null` erscheint nirgends als „nein“; „unbekannt“ steht bei allen 805 betroffenen Restaurants im Popup.
- [x] Knöpfe und Zustandszeile mindestens 44 px hoch, Popup bei 360 px vollständig im Bild, auch mit offener Tabelle.
- [x] Aus der Liste ein Tab zur Website; Aufklappen lässt die Listenreihenfolge stehen.
- [x] Kein Farbwert außerhalb von `:root`, kein Leaflet-Blau im Popup; R11, F2, F7a erledigt.
- [x] `CACHE_VERSION` erhöht (`v16` → `v17`), Attribution unverändert, Unittests grün.
- [x] Screenshots von der Produktverantwortung abgenommen, danach Doku und Status 🏁.
- [ ] **Nach dem ersten Scan mit Nummern:** Knöpfe mit den längsten echten Nummern ansehen.

## Umsetzungsschritte

1. `offenBis()` samt Vergleich gegen den Minuten-Scan.
2. `popupHtml()` umbauen, Stile ergänzen.
3. Popup-Breite, Nachschieben, Sortiersperre.
4. `CACHE_VERSION`, Browser-Prüfung in beiden Pfaden.
5. Screenshots zur Abnahme, dann Doku und Backlog.

## Umgesetzt am 2026-12-22

Gebaut wie verfeinert. Die Screenshots aus dem gebauten Code hat die
Produktverantwortung am selben Tag abgenommen, vor dieser Doku.

- `offenBis()` gegen den Minuten-Scan: 425.376 Vergleiche (alle echten Texte und
  vier Sonderfälle, darunter `24/7`), keine Abweichung.
- „und bestellen“ bei genau 166, „unbekannt“ bei 805 Restaurants, alle neun
  Kombinationen aus Lieferung und Abholung richtig, eingeschleustes HTML entschärft.
- Alle Popups bei 320, 360 und 1280 px ohne Überlauf, Knöpfe und Zustandszeile
  mindestens 44 px. Höhe im Median 227 px (der Prototyp hatte 224).
- Aus Liste, Karte und Feed geöffnet: im Bild, auch mit offener Tabelle; ein Tab
  zur Website; die Liste sortiert beim Aufklappen nicht neu.
- 80 Unittests grün.

**Beim Bauen dazugekommen:** Lange Tageslisten („Mo–Mi, Fr–So, Feiertags“) ragten
über das Popup hinaus, sie brechen jetzt an den Kommas um. Der Meldetext hatte 17 px
Rand aus `leaflet.css`, dieselbe Spezifitätsfalle wie F2.

**Anders gelöst als beschrieben:** Die Sortiersperre wird nicht vor dem `panBy()`
neu gesetzt, sondern Tippen und Tasten **im** Popup heben sie gar nicht erst auf.

**Nicht mit echten Daten bestätigt:** das Aussehen echter Telefonnummern im Knopf.
