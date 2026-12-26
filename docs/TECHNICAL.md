# Lieferkarte Karlsruhe – Technische Dokumentation

Findet Restaurants mit Lieferservice über die **Overpass API**
(OpenStreetMap), speichert sie in SQLite, erkennt Änderungen zwischen Scans
und zeigt alles auf einer Karte (Leaflet + OpenStreetMap). Kostenlos, kein
API-Key, und weil OSM unter der ODbL steht, dürfen die Daten öffentlich
weitergegeben werden.

## Architektur

```
scanner.py  ──>  data/restaurants.db  ──>  export.py  ──>  web/restaurants.json
 (Overpass API)    (SQLite:                                      │
                    restaurants,                                  v
                    changes,                                web/index.html
                    scan_runs)                              (Leaflet-Karte)
```

- **restaurants**: aktueller Bestand, `place_id` als stabiler Schlüssel
- **changes**: Änderungsprotokoll (NEW / REMOVED / ADDRESS_CHANGED / DELIVERY_CHANGED / TAKEAWAY_CHANGED / STATUS_CHANGED)
- **scan_runs**: wann lief welcher Scan mit wie vielen API-Aufrufen (Kostenkontrolle)

## Schnellstart (ohne API-Key)

```bash
python3 scanner.py            # Voll-Scan über Overpass (ein Request, kein Key)
python3 export.py             # erzeugt web/restaurants.json
cd web && python3 -m http.server 8000
# -> http://localhost:8000 im Browser öffnen
```

Tests (nur Standardbibliothek, arbeiten mit Temporär-DBs):

```bash
python3 -m unittest discover -s tests -v
```

## Echter Scan (OpenStreetMap/Overpass)

Kein Setup, kein API-Key, keine Anmeldung. Der Scanner stellt eine einzige
Overpass-Abfrage über das komplette Suchgebiet.

### Scanner laufen lassen

```bash
# Voll-Scan: Bestand + Änderungen + REMOVED-Erkennung
python3 scanner.py

# Refresh ohne REMOVED-Erkennung
python3 scanner.py --light
```

Dann:
```bash
python3 export.py           # erzeugt web/restaurants.json
cd web && python3 -m http.server 8000
```

### Overpass-Abfrage

`scanner.py` fragt alle `amenity=restaurant`/`fast_food` im 12-km-Umkreis um
das Karlsruher Zentrum ab (`nwr(around:...)`, `out center tags`). Aus den Tags
werden Name, Adresse (`addr:*`), Koordinaten, `website`/`contact:website`,
`delivery` und `takeaway` (`yes`/`only` → 1, `no` → 0, sonst unbekannt),
`opening_hours` (Rohtext), `cuisine` (Küchenstil) und `phone`/`contact:phone`
(Telefon, Rohtext) übernommen.

### Offene OSM-Notizen (A-9, ADR-018)

Nach `sync_places()` stellt der Scan eine **zweite Abfrage**, an die OSM-API
statt an Overpass (`fetch_notes()`, in beiden Modi):

```
GET https://api.openstreetmap.org/api/0.6/notes/search.json
    ?q=Lieferkarte Karlsruhe&closed=0&bbox=<Rechteck um den Suchkreis>&limit=1000
```

| Schritt | Regel |
|---|---|
| `match_notes()` | Es zählt nur der **erste** Kommentar. Er muss mit `NOTE_PREFIX` („Lieferkarte Karlsruhe –") beginnen und eine Kennung `(node\|way\|relation/<Zahl>)` tragen. Mehrere Notizen zu einem Restaurant: die kleinste Nummer |
| `apply_notes()` | setzt `restaurants.open_note_id` für alle neu: Treffer bei aktiven Restaurants eintragen, alles andere `NULL`. Eine leere Antwort ist gültig |
| `sync_notes()` | fängt jeden Fehler ab (Netz, 429/5xx nach zwei Wiederholungen, kein JSON, keine `features`): Meldung auf stderr, `open_note_id` bleibt **unverändert**, der Exit-Code hängt nur an Overpass |

Gespeichert wird nur die Nummer, nie ein Notiztext. Kein Eintrag in `changes`
(ADR-005), `REMOVED` leert die Spalte, `scan_runs.api_calls` zählt die Abfrage
mit (2 statt 1). `export.py` gibt `"openNote": <Nummer>` oder `null` aus und
nennt im Log nur die Anzahl. Der Endpunkt lässt sich über `NOTES_ENDPOINT`
überschreiben. Der Scanner **liest nur**; es gibt keinen Code, der eine Notiz
anlegt.

Präfix und Kennung sind die Schnittstelle zu `notizText()` im Frontend. Der
gemeinsame Beispieltext liegt in `tests/notiz_beispiel.json`.

**`cuisine` wird normalisiert** (`_osm_cuisine()`): OSM erlaubt mehrere Werte in
einem Tag und beliebige Schreibweise (`pizza;italian`, `Pizza; Kebab`,
`burger, american`, `Ice Cream`). In der Spalte `cuisine` steht daraus eine
kanonische, `;`-getrennte Liste kleingeschriebener Schlüssel mit `_` statt
Leerzeichen/Bindestrich (`"pizza;italian"`, `"ice_cream"`); Dubletten und
nichtssagende Werte (`yes`, `no`, `unknown`, `fixme`, `other`) fallen weg,
`NULL` = nicht getaggt. `export.py` gibt das Feld als Liste `cuisines` aus
(leere Liste = unbekannt), die deutschen Bezeichnungen liegen im Frontend
(`CUISINE_LABELS`). Änderungen am Küchenstil werden **nicht** protokolliert
(siehe [`UMGESETZT.md`](./UMGESETZT.md)).

**`phone` bleibt Rohtext in der DB** (`_osm_phone()`: beide Tags mit `; `
verbunden, `phone` zuerst). Erst `_phone_link()` in `export.py` macht daraus das
JSON-Feld, damit eine nachgebesserte Regel ohne neuen Scan wirkt:

```json
"phone": { "tel": "+497211234567", "text": "0721/1234567" }
```

`tel` ist `+` und 8 bis 15 Ziffern, `text` die Schreibweise aus OSM. Getrennt
wird an `;` und `,`, die erste brauchbare Nummer gewinnt. Ein `/` gilt nur direkt
nach der Vorwahl. Fehlende Vorwahl, fremde Zeichen oder Mehrdeutiges
(`0721 12345/46`) ergeben `null`; alle Fälle stehen in `PhoneLinkTest`.
Änderungen werden nicht protokolliert
([ADR-005](./entscheidungen/ADR-005-cuisine-nicht-protokollieren.md)), und
`REMOVED` leert die Spalte. `export.py` gibt die Abdeckung aus („Telefon: …
getaggt, davon … brauchbar"), im Actions-Log nur als Zahlen, nie als Nummern.

### Stadtteile und Nachbarorte (A-13, ADR-020)

`export.py` ordnet jedes Restaurant per Punkt-in-Fläche (`in_flaeche()`,
`find_ort()`) einem Ort aus `data/ortsgrenzen.geojson` zu. Im JSON steht je
Restaurant `ort` (Schlüssel oder `null`) und oben die Ortsliste:

```json
"orte": [{ "key": "durlach", "name": "Durlach", "gruppe": "karlsruhe", "artikel": null, "lat": 48.99944, "lng": 8.47021 }]
```

Alle 27 Stadtteile stehen darin, Nachbarorte nur mit mindestens einem Restaurant.
Fehlt die Datei oder ist sie kaputt: `ort: null`, `orte: []`, Warnung, Exit-Code 0.
Keine DB-Spalte, kein Eintrag in `changes`.

Die Grenzdatei entsteht **von Hand** mit `python3 tools/hole_grenzen.py`
(Stadtteile: Stadt Karlsruhe, CC0; Nachbargemeinden und Ortsmitten: Overpass).
Das Werkzeug bricht ab und lässt die alte Datei stehen, wenn ein Stadtteil fehlt,
eine Fläche nicht schließt oder eine Ortsmitte außerhalb liegt.

### Overpass-Spiegelserver

Der Endpoint ist per Umgebungsvariable überschreibbar, falls ein Spiegelserver
nötig wird:

```bash
export OVERPASS_ENDPOINT="https://overpass.kumi.systems/api/interpreter"
```

## Änderungs-Feed („Diese Woche neu …")

`export.py` schreibt neben dem Bestand zwei Sichten auf die `changes`-Tabelle
nach `web/restaurants.json`:

- **`recentChanges`** – die rohen letzten `RECENT_CHANGES_LIMIT` (50) Zeilen,
  ungefiltert. Nur zur Kontrolle/Fehlersuche, wird nicht angezeigt.
- **`feed`** – die anzeigefertige Sicht (`build_feed()`), die
  `web/index.html` im Panel „🆕 Diese Woche" darstellt:

```json
"feed": {
  "since": "2026-07-14T16:07:05+00:00",   // Vergleichs-Scan (selbst nicht im Fenster)
  "until": "2026-07-21T16:07:05+00:00",   // Anker = jüngster Scan
  "windowDays": 7,                         // tatsächliche Länge, gerundet
  "total": 245,                            // Änderungen im Fenster (ungekappt)
  "counts": { "NEW": 3, "TAKEAWAY_CHANGED": 242 },
  "items": [
    { "placeId": "node/123", "type": "NEW", "name": "…", "address": "…",
      "lat": 49.0, "lng": 8.4, "oldValue": null, "newValue": "…",
      "detectedAt": "2026-07-21T16:07:05+00:00", "active": true }
  ]
}
```

Vier Regeln, die dabei absichtlich so sind:

1. **Das Fenster läuft von Scan zu Scan** (`_feed_window()`), nicht „minus 7
   Tage" und nicht ab „jetzt". Verglichen wird mit dem jüngsten Scan, der
   mindestens `FEED_MIN_SCAN_GAP_DAYS` (6) Tage vor dem letzten liegt; ohne
   einen solchen mit dem Erstimport. Im Wochentakt sind das genau die
   Änderungen des letzten Scans, unabhängig von der Startzeit. Ein Zusatz-Scan
   unter der Woche kommt hinzu, statt die Sonntagsmeldungen zu verdrängen.
   Ohne `scan_runs` gelten `FEED_FALLBACK_DAYS` (7) vor der jüngsten Änderung.
2. **Der Erstimport bleibt draußen.** Der erste Scan protokolliert jedes
   Restaurant als `NEW`; das Fenster beginnt deshalb frühestens *nach* dem
   ersten `scan_runs`-Eintrag (sonst „883 neu diese Woche").
3. **Pro Änderungsart max. `FEED_MAX_PER_TYPE` (12) Einträge** in `items` –
   `counts` nennt trotzdem die vollständige Zahl, die Anzeige ergänzt „… und N
   weitere". Hält die JSON klein, wenn ein Massen-Ereignis auftritt (z. B. 245
   neu getaggte `takeaway`-Werte auf einen Schlag).
4. **Neu gezeichnet ist nicht neu** (`_redrawn_ids()`). Ein `NEW` und ein
   `REMOVED` aus demselben Scan mit gleichem Namen (getrimmt, ohne
   Groß-/Kleinschreibung) und unter `FEED_REDRAWN_MAX_METERS` (50) Abstand
   fallen aus `items` **und** `counts`. `changes` und `recentChanges` behalten
   beide IDs.

Hat der jüngste Scan nichts gefunden, sagt das Panel das mit Datum
(`feed.until`): als Leerzustand oder, wenn noch ältere Meldungen der Woche im
Fenster liegen, als Hinweis über der Liste (kein Eintrag mit `detectedAt` =
`until`).

Die Einträge sind mit Name/Adresse/Koordinaten aus `restaurants` angereichert
(LEFT JOIN), damit die Karte sie anspringen kann – auch `REMOVED`-Einträge, die
in `restaurants` nur noch mit `active = 0` stehen und im Bestands-Export fehlen.
`items` ist nach Änderungsart gruppiert (Reihenfolge: `FEED_TYPE_ORDER`),
innerhalb einer Gruppe neueste zuerst.

## Filter und URL-Parameter (Frontend)

Die Filter im Kopf sind Chips (`aria-pressed`), UND-verknüpft. Vorbelegt ist
**„Liefert jetzt"** = `delivery` + `open`
([ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)):

| Chip / Feld | Element | Trifft | Standard |
|---|---|---|---|
| 🚴 Lieferung | `#fDelivery` | `delivery === true` | **an** |
| 🥡 Abholung | `#fTakeaway` | `takeaway === true` | aus |
| 🕒 Jetzt geöffnet | `#fOpen` | `openStateNow(openingHours, at) === true` | **an** |
| 🌙 Nach 22 Uhr offen | `#fSpaet` | `openStateNow(openingHours, spaetAt) === true` (A-15) | aus |
| 🍽️ Küche | `#cuisine` | Schlüssel in `cuisines` | leer |
| Suche | `#search` | Name, Adresse, Küchenstil (Schlüssel + Label) | leer |

`null` ist bei allen Filtern **kein Treffer** — aber im Popup ausdrücklich
„unbekannt" (`badge-unknown`) und nie „nein".

Der Zustand steht in der URL (`readUrlState()` / `writeUrlState()`, geschrieben
per `history.replaceState`). Geschrieben wird nur, was vom Standard **abweicht**;
`nearby` und unbekannte Parameter bleiben erhalten. Reine Query-Parameter, nichts
wird gespeichert — das „keine Cookies"-Versprechen bleibt unberührt.

| Parameter | Werte | Bedeutung |
|---|---|---|
| `delivery`, `takeaway`, `open`, `spaet` | `1` / `0` | Chip an/aus; fehlt oder ungültig = Standard |
| `cuisine` | Küchenschlüssel | wird erst nach `buildCuisineOptions()` gesetzt |
| `q` | Freitext | Suchfeld |
| `ort` | Ortsschlüssel, z. B. `durlach` | Startpunkt, **kein** Filter; Unbekanntes wird ignoriert, geht vor `q` (A-13) |
| `nearby` | `1` | fragt beim Laden den Standort ab (nicht gefiltert) |

Beispiele: `?delivery=0&open=0` = alle Restaurants ·
`?delivery=0&takeaway=1` = was jetzt zur Abholung offen hat. Beide sind auch
App-Verknüpfungen im Manifest. `?spaet=1` = „Liefert jetzt“ und um 22 Uhr offen
(kein Manifest-Shortcut).

Alle Filter laufen durch **eine** Funktion, `passt(r, lage, ohne)`. `lage` kommt
aus `filterLage()`, einmal je `render()`, und enthält Chips, Küche, Suchtext und
**einen** Zeitpunkt `at = berlinNow()`, dazu `spaetAt = spaetZeitpunkt(at)`.
`ohne.faehigkeit` lässt Lieferung und Abholung aus, `ohne.offen` „Jetzt
geöffnet", `ohne.spaet` „Nach 22 Uhr offen".

**Zeitpunkt-Regel für „Nach 22 Uhr offen"** (A-15, `spaetZeitpunkt()`):
05:00–21:59 → heute 22:00 (`SPAET_MINUTEN`); 22:00–04:59 → `at` selbst (die
Nacht gehört zum Vortag, ADR-017, dessen 22 Uhr vorbei ist;
`NACHT_ENDE_MINUTEN`). Wer um 22:00 schließt, fällt heraus (Intervallende
exklusiv). Badge, Popup, Liste und Leerzustand bleiben bei `at`. `render()` fragt mit allen Filtern,
der Leerzustand mit ausgelassenen. Eine zweite Filterlogik gibt es nicht.

### Leerzustand (`#empty`, F4, A-11)

Bei null Treffern zeigt `#empty` einen Leerzustand. Beim Standardfilter ist das
der Regelfall (gemessen 23 von 168 Wochenstunden, Mo–Do 03–07 Uhr, Sa 03–10 Uhr),
und er darf nicht entfernt werden
([ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)). Welcher
Text gilt, entscheidet `updateEmptyState()`:

| Lage | Text | Knöpfe (`emptyAction(mode)`) |
|---|---|---|
| Suchtext, mit Filtern gäbe es Treffer | „Keine Treffer für „…“ mit …" | „In allen N suchen" (`filter`) |
| Suchtext, auch ohne Filter nichts | „Kein Restaurant passt zu …" | „Suche leeren" (`suche`) |
| „Nach 22 Uhr offen" an, ohne ihn gäbe es N Treffer (geht allen anderen Zeilen vor) | „Um 22 Uhr hat keins davon mehr offen." (ab 22 Uhr: „Jetzt hat keins davon geöffnet.") „Ohne „Nach 22 Uhr offen“ wären es N." | „„Nach 22 Uhr offen“ ausschalten" (`spaet`: nur dieser Chip aus) |
| „Jetzt geöffnet" an, kein Suchtext | `ausweg()`: Lage · ab wann wieder (ein- oder zweistufig, `AUSWEG_SCHWELLE = 10`) · wer jetzt geöffnet hat, mit Lieferstatus in Worten | „N geöffnete zeigen" (`offen`: Lieferung und Abholung aus), nur wenn Lieferung oder Abholung an ist und N > 0 · „Alle Restaurants zeigen" (`alles`, dann sekundär gezeichnet) |
| sonst | „Keine Treffer für die gewählten Filter." | „Alle Restaurants zeigen" (`alles`) |

Der Ausweg ist ein **Angebot**: die Chips ändern sich nur durch den Klick, nie von
selbst (ADR-007 hat den automatischen Rückfall verworfen). Alle Zahlen werden aus
den Daten gerechnet. `#listeLeer` in der Ergebnisliste spiegelt Text und beide
Knöpfe. Der Leerzustand aktualisiert sich nicht von selbst, wenn Zeit vergeht,
genau wie `#count`.

### Öffnungszeiten (ADR-004, ADR-015, ADR-016, ADR-017)

Ein Parser, auswertbar zu jedem Zeitpunkt:

| Funktion | Aufgabe |
|---|---|
| `parseOpeningHours(raw)` | liest den Text ohne Uhr → `null` · `{ immer }` · `{ nie }` · `{ byDay, zeilen }`; die konservativen Regeln aus ADR-004, Regelgrenzen nach ADR-016 (s. u.). `zeilen[tag]` = Indizes der Regeln (RULE_RE-Reihenfolge), die an diesem Tag gelten |
| `parseOpeningHoursCached(raw)` | Parse-Cache je Rohtext (`PARSE_CACHE`). **Kein Zeit-Cache.** |
| `openStateAt(parsed, at)` | offen/geschlossen/unbekannt zu `at = { day: 1..7, minutes }` in Berliner Wandzeit, inklusive Vortags-Ausläufer |
| `openStateNow(raw, at = berlinNow())` | die alte Schnittstelle, unverändert für Popup, Liste und Filter |
| `berlinNow(date = new Date())` | Wandzeit in Europe/Berlin |
| `zeitPlus(at, delta)` | Wandzeit verschieben, über Tagesgrenzen; zählt `tage` mit |
| `naechsteOeffnungen(kandidaten, at, schwellen)` | je Schwelle k der früheste Zeitpunkt (≤ 7 Tage), ab dem ≥ k geöffnet haben. Geprüft wird nur an Intervallbeginnen, mit `openStateAt()` |
| `abZeit(z)` | „ab 7:00 Uhr" / „morgen ab …" / „am Montag ab …" / „am nächsten Montag ab …" (genau eine Woche) |
| `tagBezug(z)`, `amTag(z)`, `uhrzeit(min)` | Bausteine dafür: `null`/„morgen"/„Mittwoch"/„nächsten Montag", dasselbe mit „am", „17:00 Uhr" |
| `wiederOffen(r, at)` | „öffnet wieder" für **ein** Restaurant: `naechsteOeffnungen([r], at, [1])[0]`; `null` bei Betriebsstatus ≠ `OPERATIONAL` oder ohne Öffnung in 7 Tagen |
| `offenBis(r, at)` | „offen bis" (A-10): das früheste Intervallende, an dem `openStateAt()` nicht mehr `true` ist → `{ delta, at }` · `{ immer }` · `null` (nicht sicher offen oder Betriebsstatus ≠ `OPERATIONAL`) |
| `formatOpeningHours(raw, at = berlinNow())` | Tabelle wie eingetragen; markiert die heute gültigen Zeilen aus `zeilen` (s. u.) |

Wer Öffnungszeiten zu einem anderen Zeitpunkt braucht, nimmt `openStateAt()`
(so A-15: `passt()` fragt `openStateNow(raw, spaetAt)`; `ausweg()` rechnet die
Vorhersage mit `ohne: { offen: true, spaet: true }`). Ein zweiter Parser ist ein Regelbruch.

**Regelgrenzen** (ADR-016, 2026-12-21). Der Trenner zwischen zwei von `RULE_RE`
erkannten Regeln entscheidet:

| Trenner vor der Regel | Wirkung auf die genannten Tage |
|---|---|
| keiner (erste Regel) oder „;" | überschreibt: `byDay[d] = iv`, `zeilen[d] = [i]` |
| „," + Zeiten | ergänzt: Zeiten und Zeilenindex werden angehängt |
| „," + bloßes `off`/`closed` | überschreibt (Tag ganz geschlossen), wie `opening_hours.js` |
| „," + Zeitbereich mit `off` | ganzer Wert `null` (nicht in den Daten, ADR-004) |

Steht danach an **keinem** Tag eine Öffnungszeit (`Tu off`, `PH off`,
`11:00-14:00 off`), ist der Wert `null`. Das ist eine bewusste Abweichung von
der Spezifikation, die nicht genannte Tage als geschlossen liest. Ein ganzer
Wert `closed`/`off` bleibt `{ nie: true }`. Gleichheitstest und Gegencheck
gegen `opening_hours.js` (npm, nur zum Messen) stehen in `UMGESETZT.md`.

**Weitere Fälle, die `null` ergeben** (2026-12-21, Präzisierungen von ADR-004):

| Muster | Beispiel | Warum `null` |
|---|---|---|
| Monatskürzel irgendwo außerhalb der erkannten Regeln (`MONAT_RE`, Rest-Check) | `Apr-Sep Mo-Su 10:00-23:30` | `RULE_RE` beginnt erst beim Tageskürzel; ohne den Check galt der Wert auch im Dezember |
| `off`/`closed` an einem Bereich in einer Liste mehrerer Bereiche (`parseIntervals`) | `We-Fr 11:30-15:00, 17:00-21:00 off` | nach Spezifikation gilt es für die ganze Regel, gemeint ist oft nur der letzte Bereich |

Ein **einzelner** Bereich mit `off` (`Mo-Su 10:00-20:00; Mo 12:00-14:00 off`)
bleibt wie bisher „an dem Tag geschlossen". `opening_hours.js` schnitte nur
12–14 Uhr heraus; das Muster kommt in den Daten nicht vor, die Antwort ist die
vorsichtigere.

**Über Mitternacht** (ADR-017). `openStateAt()` nimmt den Ausläufer aus
`byDay[Vortag]` (Bereiche mit `e < s`), egal ob eine spätere „;"-Regel den
Folgetag nennt: `Mo-Sa 07:00-01:00; Su 07:00-23:00` ist So 00:30 offen,
`…; Tu off` kürzt die Montagnacht nicht. `opening_hours.js` schneidet ab; wir
weichen bewusst ab. Wer gegen die Referenz misst, erwartet an 223 Zeitpunkten
je Woche (0–5 Uhr) `true` bei uns gegen `false` dort.

**„Öffnet wieder" und „heute"** (2026-12-21). Ist ein Restaurant auswertbar
geschlossen, zeigt das Popup unter dem Badge „🔴 Jetzt geschlossen" die Zeile
`.popup-wieder` („Öffnet wieder um 17:00 Uhr" / „… morgen um …" / „… am Mittwoch
um …"), die Liste schreibt statt „jetzt geschlossen" „geschlossen bis 18:00 Uhr"
/ „… bis morgen 17:00 Uhr" / „… bis Mittwoch 14:00 Uhr". Ohne Öffnung in 7 Tagen
(`closed`) bleibt es bei „Jetzt geschlossen". `zeitHtml()` (Popup) und `renderListe()`
lesen die Uhr **einmal** und reichen `at` an Badge, Zeile und Tabelle weiter.
Die Tabelle markiert die Zeilen aus `parsed.zeilen[heute]` — nach „;" die
**letzte**, deren Tage heute enthalten, nach „," auch die ergänzten (ADR-016);
jede davon trägt „· heute". Weil der Parser die Zeilen liefert, passt die
Markierung immer zum Badge. Kein Markieren, wenn
`parseOpeningHoursCached()` `null` liefert, und keine ergänzte Zeile, wenn
heute in keiner Regel steht. „Heute" ist der Kalendertag: um Sa 01:00 ist ein
Restaurant über den Freitags-Ausläufer offen, markiert ist die Samstagszeile.
Markierung = Wort „· heute" + Fettdruck, die Fläche `--heute-bg` ist Zugabe
(ADR-009).

## Farbrollen (Frontend)

Farbe hat **drei getrennte Rollen** mit je eigenem Token-Satz in `:root`
([ADR-009](./entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md), A-4).
Keine Rolle borgt sich die Farbe einer anderen; `--accent` und `--ok` existieren
nicht mehr.

| Rolle | Tokens | Gilt für |
|---|---|---|
| **Marke** | `--marke` `#d64541` | Markenwort im `h1`, PWA-Icons, `manifest.theme_color`, `theme-color`-Metas. **Nie für einen Zustand.** |
| **Interaktion** | `--aktion` `#b8352f`, `--aktion-hover`, `--aktion-schwach` | Links, Knöpfe, aktive Chips, `.pill`, Melde-Flag |
| **Datenzustand** | `--zustand-ja` / `-ja-bg`, `--zustand-nein` / `-nein-bg`, `--zustand-unbekannt` | Badges und „geschlossen" in der Zeitentabelle — **nicht** die Karten-Pins: die sind seit [ADR-011](./entscheidungen/ADR-011-pins-wieder-einheitlich.md) wieder zustandslos, die Tokens leben nur noch in CSS |

Dazu neutrale Tokens (`--bg`, `--panel`, `--text`, `--muted`, `--border`,
`--flaeche-hover`, `--auf-farbe`, `--schatten-weich`, `--schatten-stark`) und
zwei eigenständige Amber-Rollen: `--status*` (Betriebsstatus) und `--hinweis*`
(Hinweisleiste).

**Vier bindende Regeln:**

1. **Kein Farbwert außerhalb von `:root`.** Jede CSS-Regel benutzt `var()`.
   Ausnahmen nur, wo kein `var()` möglich ist: die drei `theme-color`-Metas und
   `manifest.webmanifest`. In JavaScript liest `cssVar(name, fallback)` das
   Token (`getComputedStyle` liefert ohne aufgelöste Custom-Properties einen
   Leerstring — daher der Fallback).
2. **Farbe trägt den Zustand, das Symbol trägt die Fähigkeit.** „🥡 Abholung" ist
   ein *Ja* und deshalb grün wie „✔ Lieferservice"; unterschieden werden sie
   durch Symbol und Text. Zwei grüne Badges nebeneinander sind normal, kein
   Fehler. Blau als „Abholung"-Farbe ist verbraucht.
3. **Ein Zustand wird nie allein über Farbe codiert.** Der Helligkeitsabstand
   „ja" gegen „nein" liegt bei 1,92 — besser als die 1,03 von vorher, aber keine
   tragfähige Einzelcodierung. Symbol, Form oder Text muss mit.
4. **„unbekannt" trennt sich von „nein" über die Form.** `.badge-no` ist gefüllt,
   `.badge-unknown` ein gestrichelter Umriss ohne Füllung (Padding um die
   Rahmenbreite reduziert, damit die Badges gleich groß bleiben). „unbekannt" ist
   mit 87,5 % bei Lieferung der **häufigste** Zustand und darf nach
   [ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md) nie wie
   eine Absage aussehen.

Die Badge-Klassen laufen auf der Zustandsachse, nicht auf der Fähigkeitsachse:
`.badge-yes`, `.badge-no`, `.badge-unknown`, dazu `.badge-status` als eigene
Rolle. Alle Text/Flächen-Paare erreichen 4,5:1 (kleiner Text); `header h1` ist
1,2 rem, weil die Markenfarbe auf Weiß nur 4,39:1 schafft und erst als „großer
Text" (≥ 18,66 px fett) die dann geltende 3:1-Schwelle erfüllt.

**Die Markenfarbe ist an vier Orten gekoppelt** — `--marke` in beiden
`:root`-Blöcken, `manifest.theme_color`, die drei `theme-color`-Metas und
`ACCENT` in `tools/make_icons.py`. Sie zu ändern heißt: alle vier anfassen und
die Icons neu erzeugen. `tests/test_pwa.py` prüft den Gleichlauf
Manifest ↔ Meta.

Dark Mode ist damit vorbereitet, aber **nicht gebaut** (P3 im
[Backlog](./BACKLOG.md)): er wäre ein `@media (prefers-color-scheme: dark)`-Block,
der ausschließlich `:root` überschreibt.

### Pins auf der Karte: bewusst zustandslos

Ein Restaurant-Pin ist **Leaflets Standard-Icon** (`L.marker`, Bild vom CDN) und
trägt **keinen** Zustand — keine Farbe, keine Größenabstufung, keine Strichart,
keine Legende
([ADR-011](./entscheidungen/ADR-011-pins-wieder-einheitlich.md)). Die Zustände
Lieferung, Abholung und „jetzt geöffnet" stehen in **Popup, Badges, Chips und
Filtern**, also überall in Worten.

`render()` erzeugt die Marker deshalb ohne Optik-Optionen — die beiden
Optionen, die stehen, nehmen sie nur aus der Tab-Kette
([ADR-013](./entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md),
benannte Ausnahme von ADR-011s Wortlaut „ohne Optionen"):

```js
L.marker([r.lat, r.lng], { keyboard: false, alt: "" })
  .bindPopup(marker => { /* Maße setzen, s. „Popup" */ return popupHtml(r); },
             POPUP_OPTS).addTo(layer);
```

Drei Dinge sind daran bindend:

1. **Die Pin-Achsen sind geschlossen, nicht frei.** Farbe, Füllung, Strichart und
   Größe wieder zu belegen — ganz oder teilweise — braucht einen **neuen ADR**.
   [ADR-010](./entscheidungen/ADR-010-pin-grammatik-lieferung-und-geschlossen.md)
   hat genau das gebaut (Farbe = Lieferung, Größe = geschlossen) und wurde am
   Tag der Umsetzung zurückgenommen, weil die Kreise schlechter aussahen; seine
   Messwerte (Kontrast 3,32–12,52:1, 64/47/774, 427/248/210) bleiben dort als
   Vorarbeit stehen und sind wiederverwendbar.
2. **Die drei Marker-Grafiken müssen im Service-Worker-Cache bleiben**
   (`marker-icon.png`, `-2x`, `-shadow` in `CDN_FILES`). Ohne sie ist die Karte
   offline pinlos, weil die `cacheFirst`-Regel für unpkg sie erst online
   nachholt.
3. **Der Standort-Marker aus `locateMe()` bleibt ein Kreis** (`L.circleMarker`,
   r 8, Füllung 0,6, `--marke` über `cssVar()`). Er setzt sich über die **Form**
   von den Restaurant-Tropfen ab, nicht nur über die Farbe — Marken-Rot gegen
   Grün hat nur 1,03 Helligkeitsabstand. Würden die Restaurants je wieder Kreise,
   müsste er mit wechseln.

Der Öffnungszustand wird in `render()` **hinter** den billigen Filtern und nur
bei aktivem Filter „jetzt geöffnet" ausgewertet (Kurzschluss über `f.open`), weil
`openStateNow()` der teuerste Schritt der Schleife ist. `berlinNow()` baut seinen
`Intl.DateTimeFormat` **einmal** (`BERLIN_FMT`) statt je Aufruf — gemessen 62,9 →
5,6 ms über 885 Auswertungen. `render()` liegt im Standardfilter bei 0,60 ms
(Median von 20 gewärmten Läufen). Seit A-11 wird `berlinNow()` nur noch einmal je
`render()` gerechnet, und jeder Öffnungszeiten-Text wird nur einmal geparst. Bei 4×
Drosselung mit echtem Leaflet: Standard Fr 19:30 12,95 → 9,65 ms, nur „Jetzt
geöffnet" 130 → 102 ms, leeres `render()` samt Ausweg 1,1 ms.

### Popup (A-10)

`popupHtml(r)` ist die einzige Quelle für Karte, Liste und Feed. Reihenfolge: Name,
Adresse, `aktionenHtml()`, `zeitHtml()`, `faktenHtml()`, `frageHtml()` (A-9), Küche, Meldung.

| Baustein | Was er tut |
|---|---|
| `aktionenHtml(r)` | Website (`.popup-knopf.haupt`) und Anrufen (`.popup-knopf`); steht nur eines da, ist es `.haupt`; ohne beides keine Zeile. „und bestellen" nur bei `delivery`/`takeaway` = `true` |
| `zeitHtml(r)` | `<details class="popup-zeit">`: Badge plus „bis …" bzw. „Öffnet wieder …", darin die Wochentabelle. Nicht auswertbare Zeiten stehen offen als `.popup-hours` da |
| `faktenHtml(r)` | Badges ja/nein und Betriebsstatus, dann **ein** `.badge-unknown` für alle Lücken |
| `popupMasse()` | `maxWidth`/`minWidth` aus der Kartenbreite; wird **beim Öffnen** gesetzt, weil Leaflet den Inhalt vor den Maßen abfragt |
| `frageHtml(r)` | A-9, **nur wenn `NOTIZ_FRAGE_AKTIV` wahr ist** (Stand: `false`, bis der Meldeweg im OSM-Forum angekündigt ist; derselbe Schalter blendet den Fortschrittskasten aus): „Liefert dieses Restaurant?" (bzw. „Kann man hier abholen?", wenn nur Abholung fehlt) mit Ja/Nein. Stattdessen „Schon gemeldet" bei `r.openNote`, „Notiz vorbereitet" bei einem Eintrag in `notizVorbereitet` (ein `Set` im Speicher). Keine Frage, wenn beides bekannt ist oder ein Betriebsstatus gesetzt ist |
| `frageAktualisieren()` | liest die Antworten aus `aria-pressed`, schreibt den Text aus `notizText(r, antworten)` neu und klappt zu, wenn keine Antwort mehr steht |
| Klick auf `.notiz-kopieren` | Frage und Meldezeile: `navigator.clipboard.writeText()`, der Link öffnet das OSM-Formular selbst (`osmNoteUrl()`, mit `?lat=&lon=` für den Marker). Erfolg in der Frage → Dank-Zustand; Fehlschlag → `.kopier-fehler`, kein Dank. **Kein `fetch` an OpenStreetMap** (ADR-018, per Test gesichert) |
| `insBild(block)` | schiebt die Karte per `panBy()` nach, wenn Aufgeklapptes unter die Bedienzeile wüchse; aufgerufen vom `toggle`-Listener auf `#map` und nach jeder Antwort. Unten zählt die **gemessene** Oberkante von `#mapControls` und der Zoom-Knöpfe, sofern sie das Popup waagerecht überlappen. Nie `popup.update()`: das baut den Inhalt neu und klappt wieder zu |

Regeln für Links und Absätze im Popup brauchen `.leaflet-container` bzw. `.meld` davor, sonst
gewinnen `.leaflet-container a` (Leaflet-Blau) und `.leaflet-popup-content p` (17 px Rand).

### Ergebnisliste (A-2)

Die Liste ist der Tastatur- und Screenreader-Weg zu den Daten
([ADR-013](./entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md))
und hat **keine eigene Filterlogik**: `render()` sammelt die Treffer in
`listeTreffer`, `renderListe()` sortiert sie nach Entfernung zur Kartenmitte
(`entfernungKm()`, Haversine), schneidet bei `LISTE_MAX = 300` und baut die
Zeilen. Eine zweite Auswertung würde auseinanderlaufen — die Falle aus
[ADR-004](./entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md).

| Baustein | Was er tut |
|---|---|
| `#kartenbereich` | Hülle um `#map` und `#liste`: über 640 px eine Flex-Zeile, darunter `display: contents` |
| `#liste` | über 640 px Panel (`clamp(16rem, 40vw, 20rem)`, Start offen, `listePanelOffen`), darunter Sheet in `SHEETS.liste` (Start zu, `role="dialog"`) |
| `setListePanel()` | Desktop-Umschalter; ruft `measureChrome()` und `map.invalidateSize()` — Leaflet merkt Breitenänderungen ohne `window.resize` nicht |
| `--liste-b` | gemessene Panelbreite (0 im schmalen Pfad oder bei geschlossenem Panel); `#mapControls` und `#feed` rücken darum nach links |
| `listeSortierSperre` | nach einem Zeilenklick sortiert `moveend` nicht neu; aufgehoben durch `pointerdown`/`wheel`/`keydown` im Kartencontainer (nicht im Popup, A-10), einen Filterwechsel oder „In meiner Nähe" |
| `listeAbOrt` | nach 📍 zählt die Entfernung ab dem eigenen Standort (`meinOrt`) statt ab der Kartenmitte; aufgehoben durch `karteVonHand()` (A-12). Ein gewählter Ort (`ortWahl`, A-13) geht über `bezugsort()` vor und bleibt auch beim Verschieben, bis man ihn löscht oder 📍 antippt |
| `focusPlace(id, "liste")` | Karte auf Zoom 17, Popup, schließt das Sheet (schmal), `fokusInsPopup()` setzt den Fokus in den Popup-Inhalt und beim Schließen zurück auf die Zeile |
| `#listeHinweis` | erscheint ab 301 Treffern, Zahl und Radius gerechnet; der Radius wird **abgerundet**, damit „weiter als …" wahr bleibt |

Die Zeile schreibt die Zustände als Text (`zustandHtml()`), die Farben
`--zustand-*` sind Zugabe. „unbekannt" ist nie „nein", eine fehlende oder nicht
auswertbare Öffnungszeit heißt „Öffnungszeit unbekannt", nie „geschlossen". Die
zweite Zeile fällt von der Adresse auf den Küchenstil und dann auf die bloße
Entfernung zurück. Der Listenzustand landet weder im URL noch im Speicher.

Gemessen bei 4× CPU-Drosselung: 300 Zeilen in 13,5 ms (Desktop) bzw. 14,4 ms
(Handy), Entfernung und Sortierung für 888 Restaurants in 0,9 ms, Scrollen ohne
Frame über 100 ms.

## Kostenübersicht

**0 €.** Die Overpass-API ist kostenlos und ohne API-Key nutzbar. Ein Scan =
ein HTTP-Request. Overpass bittet lediglich um faire Nutzung (deshalb ein
freundlicher `User-Agent` und Retry-Backoff bei `429`/`504`).

Kein Google-Cloud-Projekt, kein Billing, kein Budget-Alarm mehr nötig – die
frühere `PLACES_API_KEY`-Logik entfällt komplett.

## GitHub Actions Workflow

Damit der Scanner automatisch wöchentlich läuft:

### 1. Datei `.github/workflows/weekly-scan.yml` anlegen

```yaml
name: Weekly Restaurant Scan

on:
  schedule:
    # Jeden Sonntag um 06:00 UTC (07:00 MEZ)
    - cron: '0 6 * * 0'
  workflow_dispatch:  # manuell auch triggerbar

jobs:
  scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
        with:
          fetch-depth: 0  # komplette History, wichtig für die DB

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Run scanner
        run: |
          python3 scanner.py

      - name: Export to JSON
        run: python3 export.py

      - name: Commit & Push
        run: |
          git config --local user.email "action@github.com"
          git config --local user.name "Lieferkarte Scanner"
          git add data/restaurants.db web/restaurants.json
          git diff --cached --quiet || git commit -m "🤖 Weekly scan: $(date -I)"
          git push
```

### 2. Kein Secret nötig

Overpass braucht keinen API-Key – Schritt entfällt. (Die tatsächlich im Repo
verwendete Workflow-Datei bietet zusätzlich `workflow_dispatch` mit
Modus-Auswahl `full`/`light`.)

### 3. GitHub Pages konfigurieren

1. Repo → Settings → "Pages"
2. Source: "Deploy from a branch"
3. Branch: `main`
4. Folder: `/ (root)`
5. Speichern

GitHub baut dann automatisch die Seite bei jedem neuen Commit.

**URL der Live-Seite:** `https://dein-github-username.github.io/lieferkarte-karlsruhe/`

(Falls du es später auf `lieferkarte-karlsruhe.github.io` als eigene Org migrierst, ist das nur ein umbenanntes Repo.)

## PWA („zum Homescreen hinzufügen")

Die Seite ist eine installierbare Progressive Web App und funktioniert offline.
Dafür sind keine Abhängigkeiten und kein Build-Schritt nötig – drei statische
Dateien genügen:

| Datei | Zweck |
|---|---|
| `web/manifest.webmanifest` | Name, Icons, Startadresse, `display: standalone`, Farben, App-Verknüpfungen |
| `web/sw.js` | Service Worker: Precache + Caching-Strategien + Update-Logik |
| `web/icons/*.png` | App-Icons (192/512 normal + maskable, Apple-Touch, Favicon) |

Alle Pfade im Manifest und im Service Worker sind **relativ** (`./…`) – die Seite
liegt auf GitHub Pages unter `/<repo>/web/`, absolute Pfade würden dort ins Leere
zeigen.

### Caching-Strategien (in `web/sw.js`)

| Inhalt | Strategie | Warum |
|---|---|---|
| `restaurants.json` | **network first**, Cache nur als Rückfall | Die Daten sind wöchentlich neu – der Sonntags-Scan muss sofort ankommen. Kommt die Kopie aus dem Cache, setzt der Worker den Header `X-Lieferkarte-Cache: hit`; die Seite zeigt daraufhin „📴 Offline – gespeicherte Daten vom …". |
| HTML / Manifest | **network first** | Eine neue Version der Seite darf nicht hinter einem alten Cache hängen bleiben. |
| Icons, Leaflet (CDN) | **cache first** | Stabile bzw. versionierte URLs. |
| Kartenkacheln (`*.tile.openstreetmap.org`) | **cache first**, max. `MAX_TILES` (400) | Bereits besuchte Kacheln kommen aus dem Cache; es wird nichts auf Vorrat geladen (Rücksicht auf die kostenlosen Tile-Server). |

Leaflet und die Kacheln werden teils als `no-cors` angefragt; solche Antworten
sind „opaque" und schlecht cachebar. Beide Server erlauben CORS, deshalb holt
`corsFetch()` sie bewusst als CORS-Anfrage und fällt nur im Fehlerfall auf die
Originalanfrage zurück.

### Update-Strategie

- Der Worker ruft **kein** `skipWaiting()` beim Installieren. Eine neue Version
  wartet, die Seite zeigt „🔄 Neue Version verfügbar." und erst der Klick
  schickt `SKIP_WAITING` – so wird nie mitten im Betrieb die halbe Seite
  ausgetauscht. Danach löst `controllerchange` einen Reload aus (nur wenn das
  Update auch bestätigt wurde, sonst würde die Erstinstallation neu laden).
- Bei jeder Rückkehr zur App (`visibilitychange`) läuft `registration.update()` –
  wichtig, weil eine installierte App oft wochenlang nicht neu geladen wird.
- **Beim Ändern gecachter Dateien `CACHE_VERSION` in `web/sw.js` erhöhen.** Beim
  Aktivieren löscht der Worker dann alle `lieferkarte-*`-Caches der alten
  Version.

### Icons neu erzeugen

Die PNGs liegen fertig im Repo. Wenn sich das Design ändert:

```bash
python3 tools/make_icons.py     # schreibt web/icons/*.png (nur Standardbibliothek)
```

Das Skript zeichnet das Motiv (Teller + Besteck in `--accent`) geometrisch und
schreibt die PNGs selbst – kein Pillow, kein ImageMagick nötig. Die maskierbaren
Varianten füllen die Fläche komplett und halten das Motiv in der Safe Zone
(mittlere 80 %), damit Android es beliebig zuschneiden kann.

### Testen

`tests/test_pwa.py` prüft rein lesend, dass Manifest und Service Worker zu den
tatsächlich vorhandenen Dateien passen (Icon-Größen aus dem PNG-Header, keine
Precache-Pfade ins Leere, `CACHE_VERSION` gesetzt, kein automatisches
`skipWaiting`). Im Browser lokal prüfen:

```bash
cd web && python3 -m http.server 8000
# -> http://localhost:8000 (localhost gilt als sicherer Kontext, SW läuft)
# DevTools -> Application -> Manifest / Service Workers / Cache Storage
# Offline-Test: DevTools -> Network -> "Offline" -> neu laden
```

Service Worker brauchen HTTPS oder `localhost` – über `file://` lässt sich die
PWA nicht testen.

### Automatisiert im Browser prüfen (optional, Playwright)

Update-Flow, Offline-Pfad und Installierbarkeit lassen sich statisch nicht
prüfen – dafür braucht es einen echten Browser. Playwright ist **bewusst keine
Projekt-Abhängigkeit** (die Suite im Repo läuft nur mit der Standardbibliothek);
so ein Skript gehört außerhalb des Repos hingeschrieben, wenn man am Service
Worker etwas Größeres ändert. Drei Fallen, die dabei Zeit gekostet haben:

- **`context.setOffline(true)` taugt nicht für Service-Worker-Tests.** Die
  Navigation scheitert dann mit `ERR_INTERNET_DISCONNECTED`, bevor der Worker
  überhaupt gefragt wird – der Cache-Fallback sieht damit immer kaputt aus.
  Verlässlich ist, den lokalen Testserver zu beenden: Der `fetch` im Worker
  scheitert, der Cache-Zweig greift – genau wie im Funkloch. (Es gibt eine
  zweite, noch verwirrendere Ausprägung: läuft der Worker bereits, kann die
  Navigation *gelingen* und sein eigener `fetch` trotzdem echte Netzdaten
  holen – `X-Lieferkarte-Cache` fehlt dann und der Offline-Hinweis bleibt aus,
  obwohl beides korrekt ist. Auch hier hilft nur, den Server abzuschalten.)
- **Nicht auf `registration.active` warten.** Diese Bedingung ist erfüllt,
  bevor Precache und Aktivierung durch sind (Ergebnis: scheinbar leere Caches,
  scheinbar unkontrollierte Seite – beides nur Timing). Stabil ist das Warten
  auf `navigator.serviceWorker.controller` plus Polling des Cache-Inhalts.
- **Ersatzdateien müssen auch in die Precache-Liste.** Wird Leaflet für den Test
  durch einen lokalen Stub ersetzt (das CDN ist z. B. in einer Sandbox nicht
  erreichbar), muss dieser Stub in `SHELL_FILES` der Testkopie stehen – sonst
  fehlt er offline und der Test misst den falschen Fehler.

Für Tests an Karte und Liste mit **echtem** Leaflet (nicht dem `L`-Stub) zwei
weitere Fallen: `moveend` nach einem Ziehen kommt erst, wenn Leaflets Trägheit
ausgelaufen ist (gut eine Sekunde nach `mouseup`); und ein Ziehen, das auf einem
offenen Popup beginnt, bewegt die Karte gar nicht.

Objektive Installierbarkeitsprüfung ohne DevTools-Augenmaß: per CDP
`Page.getAppManifest` (Feld `errors` muss leer sein) und
`Page.getInstallabilityErrors`. `in-incognito` ist dabei erwartbares Rauschen,
weil Playwright-Kontexte inkognito-artig sind.

## Dateistruktur

```
lieferkarte-karlsruhe/
├── README.md                    # Öffentliche Doku (was ist das?)
├── docs/TECHNICAL.md            # Das hier – technische Doku
├── docs/PRD.md                  # Produktziel & Nicht-Ziele
├── docs/anforderungen/          # was als Nächstes gebaut wird (Status lebt dort)
├── docs/entscheidungen/         # ADRs, append-only
├── DATENSCHUTZ.md               # Datenschutz & Hinweise (kein Impressum – privat)
├── index.html                   # Root-Weiterleitung -> web/index.html (für Pages)
├── .nojekyll                    # Pages statisch ausliefern, ohne Jekyll
├── .gitignore                   # was nicht ins Repo kommt
├── scanner.py                   # Overpass-Scanner (OSM) + Change Detection
├── export.py                    # DB → JSON
├── data/
│   ├── ortsgrenzen.geojson      # Stadtteile und Nachbarorte (von Hand geladen)
│   └── restaurants.db           # SQLite, mit Tabellen: restaurants, changes, scan_runs
├── tools/
│   ├── hole_grenzen.py          # lädt data/ortsgrenzen.geojson (nur bei neuen Grenzen)
│   └── make_icons.py            # erzeugt web/icons/*.png (nur bei Design-Änderung)
├── web/
│   ├── index.html               # Leaflet-Karte
│   ├── datenschutz.html         # Datenschutz & Hinweise (HTML-Fassung)
│   ├── manifest.webmanifest     # PWA-Manifest (installierbar)
│   ├── sw.js                    # Service Worker (Offline-Cache + Updates)
│   ├── icons/                   # App-Icons (192/512, maskable, Apple-Touch, Favicon)
│   └── restaurants.json         # aktuelles Datenpack (wird von export.py generiert)
└── .github/
    └── workflows/
        └── weekly-scan.yml      # GitHub Actions – wöchentlicher Scan
```

## Felder in der DB erweitern

Overpass liefert alle Tags eines Objekts kostenlos mit – zusätzliche Felder
kosten nichts extra. Nützliche OSM-Tags:

Bereits übernommen: `delivery`, `takeaway`, `opening_hours`, `cuisine`, `phone`
(siehe „Overpass-Abfrage" oben). `open_note_id` kommt nicht aus Overpass,
sondern aus der Notiz-Abfrage. Weitere Kandidaten:

- `wheelchair`: Rollstuhl-Zugänglichkeit (`yes`/`limited`/`no`)
- `outdoor_seating`: Außenbereich (`yes`/`no`)

Um sie zu übernehmen, in `scanner.py` einfach in `normalize_osm()` aus `tags`
lesen (der Query holt bereits alle Tags über `out ... tags`):

```python
"wheelchair": tags.get("wheelchair"),
```

Dann die DB-Schema-Spalten hinzufügen (`ALTER TABLE restaurants ADD COLUMN ...`) und `sync_places()` entsprechend anpassen.

## Häufige Probleme

### "Overpass-Abfrage fehlgeschlagen" / 429
Overpass drosselt bei zu häufigen Anfragen. `scanner.py` versucht bei
`429`/`502`/`503`/`504` automatisch erneut (Backoff). Bei anhaltenden Problemen
später erneut laufen lassen oder per `OVERPASS_ENDPOINT` einen Spiegelserver
setzen. Wichtig: Bei endgültigem Fehlschlag **bricht der Scan ab** und lässt die
DB unangetastet – eine leere Antwort wird nie als „alles entfernt" verarbeitet.

### "Restaurant XYZ war hier, jetzt nicht mehr – warum?"
Im Voll-Scan-Modus werden Restaurants mit `last_seen < scan_timestamp` als
"REMOVED" markiert. Im `--light`-Modus werden keine Removals erkannt – das ist
absichtlich, damit eine unvollständige Overpass-Antwort keine Einträge löscht.

### Ist die `restaurants.db` nicht aktuell in GitHub?
GitHub cacht den Workflow-Output. Nach einem Scan:
1. `git log` prüfen – steht dort der neueste Commit?
2. Falls nicht: Workflow manuell triggern (Repo → Actions → "Weekly Restaurant Scan" → "Run workflow")

## Lizenz & Datenherkunft (OpenStreetMap)

Wichtig für Rechtssicherheit:

- **Datenquelle:** OpenStreetMap, lizenziert unter der **ODbL** (Open Database
  License). Weiterverteilung – auch öffentlich und kommerziell – ist erlaubt.
- **Attribution ist Pflicht:** „© OpenStreetMap-Mitwirkende" muss sichtbar sein
  (steht im Frontend-Footer und im `attribution`-Feld der JSON).
- **Share-alike:** Wird die Datenbank verändert und als Datenbank weitergegeben,
  gilt sie ihrerseits als ODbL. Für dieses Projekt unkritisch.
- **Keine 30-Tage-Löschpflicht** wie bei Google – OSM-Daten dürfen dauerhaft
  gespeichert und in der Git-History gehalten werden. Genau deshalb ist der
  öffentliche-Repo-Ansatz hier sauber.

## Lizenz

MIT – du darfst den Code nutzen, ändern, weitergeben. Siehe `LICENSE`.

## Support / Fragen

GitHub Issues oder Discussions im Repo öffnen.
