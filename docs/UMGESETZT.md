# ✅ Umgesetzt

Fertig und live. Die Abschnitte bleiben als Kurzprotokoll stehen – interessant
ist jeweils **der Haken**: warum es so gelöst ist und nicht anders.

Die Architekturentscheidungen, die in diesen Haken stecken, sind zusätzlich als
ADRs herausgezogen: [ADR-004](./entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md)
(Öffnungszeiten-Parser, Europe/Berlin), [ADR-005](./entscheidungen/ADR-005-cuisine-nicht-protokollieren.md)
(Küchenstil wird nicht protokolliert), [ADR-006](./entscheidungen/ADR-006-pwa-network-first.md)
(PWA network-first). Der Text hier bleibt unverändert.

**Doku:** [PRD](./PRD.md) · [Anforderungen](./anforderungen/README.md) ·
[Entscheidungen](./entscheidungen/README.md) · [Backlog](./BACKLOG.md) ·
✅ Umgesetzt · [Technik](./TECHNICAL.md)

> Hieß bis 2026-07-25 `backlog/DONE.md`. Inhaltlich unverändert bis auf diesen
> Kopf und die aktualisierten Querverweise.

---

## Öffnungszeiten + „jetzt geöffnet" ✅

**Was:** Öffnungszeiten im Popup, dazu ein Badge „🟢 Jetzt geöffnet" / „🔴 Jetzt
geschlossen" und der optionale Filter „nur jetzt geöffnet".

**Umsetzung:**
- `scanner.py` liest das OSM-Tag `opening_hours` (DB-Spalte `opening_hours TEXT`
  inkl. Migration), `export.py` exportiert `openingHours`.
- `web/index.html` zeigt die Zeiten als Text (Wochentags-Kürzel eingedeutscht,
  eine Regel pro Zeile) und wertet sie in `openStateNow()` aus.

**Der Haken:** Das OSM-Format ist mächtig und komplex
(`Mo-Fr 11:00-14:30,17:00-23:00; Sa 17:00-23:00; PH off`). Gewählt wurde ein
**eigener Mini-Parser** statt einer Lib – leichtgewichtig, keine Abhängigkeit,
kein Request. Er deckt die häufigen Muster ab (Tagesbereiche/-listen, mehrere
Intervalle, Über-Mitternacht wie `Fr 20:00-04:00`, `off`/`closed`, `24/7`) und
ist **bewusst konservativ**: alles Unsichere ergibt „unbekannt" (kein Badge),
statt eine falsche Aussage zu riskieren. Nicht ausgewertet werden offene Zeiten
ohne Ende (`18:30+`), Feiertags-/Ferienregeln (`PH`/`SH` – clientseitig nicht
ermittelbar), Monats-/Wochenregeln, Freitext und `sunrise`/`sunset`.

Die Uhrzeit wird über `Intl` fest in **Europe/Berlin** gerechnet – unabhängig von
der Zeitzone des Nutzers, inklusive Sommer-/Winterzeit, komplett im Browser
(passt zum „kein Server, keine Datenerfassung"-Prinzip).

**Abdeckung:** 741 Restaurants haben Zeiten, davon sind ~90 % eindeutig
auswertbar; ~10 % bleiben „unbekannt". (Volle Abdeckung wäre
[Ausbau von bereits Umgesetztem](./BACKLOG.md#ausbau-von-bereits-umgesetztem).)

## Filter nach Küchenstil ✅

**Was:** Nach Küchenstil filtern und den Stil im Popup zeigen. Datenquelle ist
das OSM-Tag `cuisine`, das beim Scan kostenlos mitkommt.

**Umsetzung:**
- `scanner.py`: `_osm_cuisine()` normalisiert das Tag, DB-Spalte `cuisine TEXT`
  inkl. Migration.
- `export.py`: Feld `cuisines` in `restaurants.json` – immer eine **Liste**
  (`["pizza","italian"]`), leere Liste = nicht getaggt.
- `web/index.html`: Auswahlliste „🍽️ Alle Küchen" im Kopf, Küchenzeile im
  Popup, Küchenstil zusätzlich über das Suchfeld auffindbar.

**Der Haken – Normalisierung:** `cuisine` ist ein Freitext-Tag mit
Mehrfachwerten und wechselnder Schreibweise (`pizza;italian`, `Pizza; Kebab`,
`burger, american`, `Ice Cream`, `coffee-shop`). `_osm_cuisine()` macht daraus
eine kanonische, `;`-getrennte Liste kleingeschriebener Schlüssel mit `_` statt
Leerzeichen/Bindestrich, verwirft Dubletten und nichtssagende Werte (`yes`, `no`,
`unknown`, `fixme`, `other`). Die OSM-Reihenfolge bleibt erhalten (der erste Wert
ist meist der Hauptstil).

Die **deutschen Bezeichnungen** liegen bewusst im Frontend (`CUISINE_LABELS`),
nicht in der DB: die DB bleibt roh und verlustfrei, Übersetzungen sind
Anzeige-Sache. Für nicht übersetzte Werte greift ein Rückfall (`ice_cream` →
„Ice Cream"), damit auch seltene Stile filterbar bleiben.

Die Auswahlliste baut sich aus den tatsächlich vorhandenen Werten – häufigste
zuerst, mit Anzahl („Pizza (148)"). Ohne getaggte Küchenstile bleibt der Filter
komplett versteckt. Bei aktivem Filter fallen ungetaggte Restaurants heraus
(„unbekannt" ist kein Treffer – wie beim Lieferfilter).

**Bewusst nicht gemacht:** kein `CUISINE_CHANGED` im Änderungsprotokoll –
Umtaggen in OSM (`pizza` → `pizza;italian`) ist häufig und für den Feed ohne
Aussagekraft; der aktuelle Wert genügt. (Zur Abdeckung siehe
[A-8](./anforderungen/README.md#übersicht).)

## Änderungs-Feed „Diese Woche neu …" ✅

**Was:** Zeigen, was sich seit dem letzten Scan geändert hat – neue Restaurants,
verschwundene, geänderte Liefer-/Abhol-/Adressangaben.

**Umsetzung:** `export.py` (`build_feed()`) schreibt den Block `feed` nach
`web/restaurants.json`, `web/index.html` zeigt ihn über den Knopf „🆕 Diese
Woche" in einem Panel – gruppiert nach Änderungsart; ein Klick zentriert die
Karte auf das Restaurant und öffnet das Popup (auch wenn der Marker gerade
weggefiltert ist). Datenquelle ist die `changes`-Tabelle, die `scanner.py`
ohnehin füllt – reine Export- und Anzeigearbeit, kein neuer Request.
Feldbeschreibung: [`TECHNICAL.md`](./TECHNICAL.md).

**Die drei Haken:**

1. **Der Erstimport ist keine Neuigkeit.** Der allererste Scan protokolliert
   *jedes* Restaurant als `NEW` (hier: 883 Zeilen). Ungefiltert hätte der Feed
   „883 neu diese Woche" gemeldet. Er blendet daher alles aus, was am Zeitstempel
   des ersten `scan_runs`-Eintrags protokolliert wurde.
2. **Massen-Ereignisse.** Kommt ein Feld neu in die Pipeline, ändern sich auf
   einen Schlag hunderte Werte (bei `takeaway`: 245 × „unbekannt → ja"). Pro
   Änderungsart landen deshalb nur `FEED_MAX_PER_TYPE` Einträge in der JSON; die
   vollständige Zahl steht in `counts`, die Anzeige ergänzt „… und N weitere".
3. **Zeitfenster ab Scan, nicht ab „jetzt".** Sonst wäre der Feed leer, sobald
   der Export Tage nach dem Scan läuft. Anker ist der jüngste
   `scan_runs`-Zeitstempel.

**Nachgebessert am 2026-12-21** – drei Fehler, durch die „neu" nicht neu hieß:

- **Fenster von Scan zu Scan** statt „minus 7 Tage". Der Sonntags-Scan startet
  um Stunden versetzt; lag er früher als in der Vorwoche, standen deren
  Meldungen ein zweites Mal im Feed (2026-08-02 wegen 1 min 59 s). Vergleich ist
  jetzt der jüngste Scan, der mindestens 6 Tage zurückliegt.
- **Neu gezeichnete Restaurants** (neue OSM-ID, gleicher Name, gleicher Scan,
  unter 50 m) sind keine Meldung mehr. Das Protokoll `changes` bleibt, wie es
  ist.
- **Ein leerer Scan wird genannt:** „Beim Scan am … gab es keine Änderungen in
  OpenStreetMap."

Geprüft: `build_feed()` für jeden echten Scan seit Juli nachgerechnet – ab dem
2026-08-02 zeigt jede Woche genau ihren eigenen Scan, abzüglich der fünf
bekannten Phantom-Paare. Feed vom 20.12.: 9 → 2 Meldungen (Wegahta neu,
Waldschänke weg). Panel mit echtem Leaflet bei 390 und 1280 px in drei Fällen
(echt, leerer Scan, leerer Zusatz-Scan am Mittwoch). 67 Unittests grün.
`CACHE_VERSION` → `v15`.

**Bewusst nicht gemacht:** „neu" heißt *neu in OpenStreetMap erfasst*, nicht „neu
eröffnet" – das lässt sich aus OSM-Daten nicht unterscheiden. Ein Hinweis dazu
steht im Panel, statt eine Aussage zu treffen, die die Daten nicht tragen.

## PWA „zum Homescreen hinzufügen" ✅

**Was:** Die Karte lässt sich wie eine App auf den Homescreen legen, startet im
Vollbild und funktioniert auch ohne Netz (unterwegs im Funkloch ist eine
Lieferkarte sonst wenig wert).

**Umsetzung – drei statische Dateien**, kein Build-Schritt, keine Abhängigkeit:
- `web/manifest.webmanifest` – Name, Icons, `display: standalone`, Farben und
  zwei App-Verknüpfungen („Jetzt geöffnet" → `?open=1`, „In meiner Nähe" →
  `?nearby=1`). *(Die Verknüpfungen sind mit
  [A-1](./anforderungen/A-1-standardfilter-entschaerfen.md) neu belegt worden –
  siehe „Standardfilter „Liefert jetzt"" unten.)*
- `web/sw.js` – Service Worker mit Precache und pro Inhalt passender Strategie.
- `web/icons/*.png` – erzeugt von `tools/make_icons.py` (nur Standardbibliothek).

Dazu im Frontend der `📲 App installieren`-Button (`beforeinstallprompt`, auf iOS
stattdessen die Anleitung übers Teilen-Menü) und eine Hinweisleiste für „Offline
– gespeicherte Daten vom …" bzw. „Neue Version verfügbar". Geprüft wird das
Zusammenspiel von Manifest, Icons und Precache-Liste durch `tests/test_pwa.py`.

**Der Haken – wöchentlich neue Daten:** Ein naiver „cache first"-Worker hätte die
installierte App auf dem Datenstand des Installationstags eingefroren. Deshalb:

- `restaurants.json` läuft **network first** – der Cache greift nur ohne Netz und
  wird dann sichtbar als Offline-Stand ausgewiesen (Datum aus `lastScanAt`).
- Auch HTML/Manifest kommen network first, damit neue Versionen nicht hinter
  einem alten Cache hängen bleiben.
- Eine neue Worker-Version übernimmt **nicht** von selbst (kein `skipWaiting`
  beim Installieren): die Seite fragt erst („Jetzt neu laden").
- Bei jeder Rückkehr zur App wird nach Updates gesucht – eine installierte App
  wird oft wochenlang nicht neu geladen.

**Bewusste Einschränkungen:**
- **Kartenkacheln** werden nur *nachträglich* gecacht (max. 400, cache first) –
  besuchte Gegenden funktionieren offline, es wird aber nichts auf Vorrat
  geladen (Rücksicht auf die kostenlosen OSM-Tile-Server).
- **Leaflet kommt weiterhin vom CDN** (mit `integrity`-Hash), der Worker cacht es
  „best effort" mit. Vendoren wäre der nächste Schritt
  ([Ausbau von bereits Umgesetztem](./BACKLOG.md#ausbau-von-bereits-umgesetztem)).
- **Keine Push-Nachrichten, keine Background-Sync-Registrierung** – das würde
  dem „kein Tracking, keine Datenerfassung"-Versprechen widersprechen. Der
  Worker cacht ausschließlich, er sendet nichts.

---

## Standardfilter „Liefert jetzt" ✅

**Was:** Der Default „nur mit Lieferservice" ist ersetzt durch **„Liefert
jetzt"** — liefert **und** hat gerade geöffnet. Die zwei Checkboxen sind drei
Chips geworden (🚴 Lieferung · 🥡 Abholung · 🕒 Jetzt geöffnet), „unbekannt" ist
ein sichtbarer dritter Zustand, und der Filterzustand steht in der URL.

Anforderung: [A-1](./anforderungen/A-1-standardfilter-entschaerfen.md) (mit der
Abdeckungstabelle und den verworfenen Optionen) und
[A-8](./anforderungen/README.md#übersicht). Grundsatz:
[ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md).

**Umsetzung:**
- `web/index.html` — `FILTER_DEFAULTS` (`delivery` und `open` an, `takeaway`
  aus), Chips mit `aria-pressed` statt Checkboxen, `takeaway` als eigener
  Filter, Zurücksetzen-Chip, Leerzustand `#empty`,
  `readUrlState()`/`writeUrlState()` über `history.replaceState`.
- Popup: `delivery`/`takeaway` werden als **drei** Zustände gezeigt — ja / nein /
  „unbekannt" (blasses `badge-unknown`). Der Meldetext für die OSM-Notiz nennt
  jetzt auch „ist gar nicht getaggt", damit sich fehlende Tags melden lassen.
- `web/manifest.webmanifest` — „Jetzt geöffnet" (`?open=1`) entsprach dem neuen
  Default und ist ersetzt durch „Alle Restaurants" (`?delivery=0&open=0`) und
  „Abholung jetzt" (`?delivery=0&takeaway=1`); `CACHE_VERSION` → `v2`.
- Mitgenommen: **R7** (150 ms Debounce auf die Suche, `bindPopup(() => …)` statt
  vorab gebautem Popup-HTML) und der `aria-live`/Leerzustand-Teil von **R5**.

**Der Haken:** Der neue Default ist **enger** als der alte, nicht weiter — statt
63 zeigt er tageszeitabhängig etwa 25–40 von 883, nachts null. Das ist die
bewusste Antwort auf die Frage, ob diese Karte ein Verzeichnis oder ein
Jetzt-Werkzeug ist: wer sie öffnet, will bestellen, und ein geschlossenes
Restaurant ist kein Treffer, sondern ein Fehlklick. Der Gegenvorschlag „alles
zeigen, nur Badges" war die Empfehlung der Analyse und wurde mit Zahlen
vorgelegt und verworfen.

Der Preis dafür wird nicht versteckt, sondern bedient: der Zurücksetzen-Chip ist
sichtbar, sobald irgendein Filter greift, und bei null Treffern erscheint kein
stummes Loch, sondern der Satz, dass „gerade liefert niemand" eine Aussage über
die **Datenlage** ist — bei 87 % der Läden steht in OpenStreetMap gar nicht, ob
sie liefern — plus ein Knopf „Alle Restaurants zeigen". Ein *automatischer*
Rückfall auf „alle" wurde abgelehnt: er hätte den Filterzustand hinter dem
Rücken der Nutzerin geändert.

„Liefert jetzt" ist deshalb **kein eigener Filter**, sondern die Vorbelegung von
zwei getrennten Chips. Ein einziger kombinierter Chip hätte „liefert, egal wann"
unmöglich gemacht.

**Zahlen (echte `web/restaurants.json`, Playwright mit `L`-Stub):** Default 35,
nur Lieferung 63, nur Abholung 237, ohne Filter 883 von 883 in 197 ms.

---

## Farbsystem entflechten ✅

**Was:** Farbe hat jetzt **drei getrennte Rollen** — Marke, Interaktion,
Datenzustand — mit je eigenem Token-Satz. `--accent`, das fünf Bedeutungen
gleichzeitig trug, und `--ok`, das zwei trug, existieren nicht mehr. „Nicht
geöffnet / liefert nicht" ist **Slate statt Rot**, „unbekannt" ein gestrichelter
Umriss ohne Füllung, und kein Farbwert steht mehr außerhalb von `:root`.

Anforderung: [A-4](./anforderungen/A-4-farbsystem.md) (mit der vollständigen
Zuordnungstabelle aller 15 Stellen). Grundsatz:
[ADR-009](./entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md). Löst
**R12** aus dem UI/UX-Review vom Juli 2026.

**Umsetzung:**
- `web/index.html` — neuer `:root`-Block mit `--marke` / `--aktion*` /
  `--zustand-*` plus neutralen Tokens (`--flaeche-hover`, `--auf-farbe`,
  `--schatten-weich`/`-stark`) und den beiden Amber-Rollen `--status*` und
  `--hinweis*`. Die 15 `var(--accent)`-Stellen sind nach Rolle umgehängt, die 16
  rohen Hex-Werte und die zwei `rgba()`-Schatten sind Tokens.
- Badge-Klassen laufen auf der **Zustandsachse**: `.badge-yes` / `.badge-no` /
  `.badge-unknown` ersetzen die sechs alten (`badge-delivery`, `-nodelivery`,
  `-takeaway`, `-open`, `-closed`). `.badge-status` bleibt eine eigene Rolle.
- `cssVar(name, fallback)` liest ein Token in JavaScript; der Standort-Marker in
  `locateMe()` nutzt es statt eines Farbliterals. Der Fallback ist nötig, weil
  `getComputedStyle` ohne aufgelöste Custom-Properties einen Leerstring liefert.
- `header h1` von 1,15 auf **1,2 rem** — auch in `web/datenschutz.html`.
- Mitgezogen: `web/datenschutz.html` (eigener `:root`), das Wurzel-`index.html`,
  ein Kopplungs-Kommentar an `ACCENT` in `tools/make_icons.py`,
  `CACHE_VERSION` → `v3`.

**Der Haken:** „Geschlossen" verliert die gewohnte Signalfarbe Rot. Das ist der
Preis für zwei Dinge, die schwerer wiegen. Erstens war *keine* Farbe für „Zustand"
frei: solange Markenfarbe und „geschlossen" derselbe Wert `#d64541` waren, hätte
ein roter Pin gleichzeitig „geschlossen" und „das ist unsere Farbe" bedeutet —
und genau das blockierte [A-5](./anforderungen/A-5-pins-nach-zustand.md).
Zweitens, und wichtiger: Rot `#d64541` und Grün `#2e8b4f` haben zueinander einen
Helligkeitskontrast von **1,03**, sind also praktisch gleich hell. Bei
Rot-Grün-Blindheit (rund 8 % der Männer) war die Unterscheidung damit nicht schwer,
sondern unmöglich — es blieb keine Rückfallebene. Slate `#33333b` bringt den
Abstand auf 1,92.

Die Marke behält das Rot, weil der Zustand es billiger abgeben kann: `#d64541`
steckt in den PWA-Icons, im Manifest, in drei Metas und in `make_icons.py`. Die
Verwechslung löst sich genauso auf, wenn der *Zustand* wechselt — nur ohne
Icon-Neugenerierung. Ein dunkleres Rot für den Zustand wurde geprüft und
verworfen: 1,07 zu Grün und 1,59 zur Marke hätten R12 halb gelöst und das
Rot-Grün-Problem gar nicht.

1,92 ist besser, aber nicht genug, deshalb die bindende Regel: **Farbe allein
trägt einen Zustand nie.** Jeder Zustand führt Symbol, Form oder Text mit
(✔ / 🥡 / 🟢 / 🔴). Und weil „nein" jetzt ebenfalls im Graubereich liegt, trennt
sich „unbekannt" davon über die **Form** statt über den Farbton — gefüllt gegen
gestrichelten Umriss. Das war kein Detail, sondern Pflicht: „unbekannt" ist mit
87,5 % bei Lieferung der häufigste Zustand, und
[ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md) verbietet, ihn
wie eine Absage aussehen zu lassen. Der gestrichelte Rahmen nutzt
`--zustand-unbekannt` (5,33:1) statt `--border` (1,15:1) — ein unsichtbarer
Rahmen hätte die Formtrennung als Mechanismus wertlos gemacht.

Sichtbare Nebenwirkung, gewollt: Badges und Links sind **merklich dunkler**, weil
alle acht Kontrastverstöße im selben Schritt behoben wurden statt in einem
zweiten Durchgang, den A-5 sonst mit den falschen Werten geerbt hätte. Und wer
liefert *und* abholen lässt (47 Restaurants), hat jetzt **zwei grüne Badges**
nebeneinander — Farbe codiert den Zustand, Symbol und Text die Fähigkeit.

**Kontrast vorher / nachher** (WCAG 2.1, Badges sind 0,72 rem ≈ 11,5 px → kleiner
Text, Schwelle 4,5:1):

| Paar | Vorher | Nachher |
|---|---|---|
| Badge „ja" (Lieferung / Abholung / geöffnet) | 3,76 ❌ | **5,75** ✔ |
| Badge „nein" | 3,62 ❌ | **9,16** ✔ |
| Badge „unbekannt" | 4,63 ✔ | **5,33** ✔ |
| Aktiver Filter-Chip | 4,39 ❌ | **5,85** ✔ |
| Aktiver Chip, Hover | 5,28 ✔ | **7,53** ✔ |
| `.popup-link` / `.meld summary` / `#install` | 4,39 ❌ | **5,85** ✔ |
| `#empty button` | 4,39 ❌ | **5,85** ✔ |
| „geschlossen" in der Zeitentabelle | 4,39 ❌ | **12,52** ✔ |
| `header h1 .accent` | 4,39 ❌ (Schwelle 4,5) | 4,39 ✔ (Schwelle 3,0 bei 1,2 rem fett) |

Und der Punkt, um den es in R12 eigentlich ging — die Unterscheidbarkeit
untereinander:

| Unterscheidbarkeit | Vorher | Nachher |
|---|---|---|
| „ja" gegen „nein" | 1,03 | **1,92** + Symbol |
| „nein" gegen „unbekannt" | 1,21 | **2,35** + Formunterschied |
| Marke gegen Datenzustand | Marke *war* der Datenzustand | **2,85** |

**Geprüft:** 59 Unittests grün · 82 Browser-Prüfungen (Playwright mit `L`-Stub)
gegen synthetische Daten **und** die echte `restaurants.json` — alle neun
Kombinationen `delivery` × `takeaway`, jedes der 773 `delivery === null` rendert
`badge-unknown` und keines `badge-no`, jede Rolle über `getComputedStyle`
nachgewiesen (kein `var()` fällt auf `initial` zurück) · Kontrastwerte
nachgerechnet, nicht geschätzt · PWA-Update `v2` → `v3` durchgespielt: der neue
Worker wartet, die Seite fragt, erst der Klick schaltet um, danach sind die
`v2`-Caches aufgeräumt.

---

## Karte im Vollbild: Overlay + Bottom Sheets ✅

**Was:** Unter 640 px ist die Karte das Vollbild. Statt einer Kopfleiste, die
vier bis fünf Zeilen und bis zu **35 % des Bildschirms** fraß, schwebt eine
einzige Zeile über der Karte: `[🔍 Suche] [⚙ Filter · 35] [🆕 3]`. Alles Weitere
liegt in zwei **Bottom Sheets** mit gemeinsamer Mechanik — Filter und
Änderungs-Feed. „In meiner Nähe" ist ein runder Karten-Knopf unten rechts. Über
640 px bleibt der bisherige Aufbau.

Anforderung: [A-3](./anforderungen/A-3-header-umbau.md). Grundsatz:
[ADR-008](./entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md).
Löst **R2**, **R3**, **R4** und zwei **P3**-Punkte (Fußzeile zu klein,
Fokus-Verwaltung im Feed-Panel) aus dem UI/UX-Review vom Juli 2026 mit.

| | vorher | nachher |
|---|---|---|
| Bedienzeile 393 × 851 | 205,7 px (4 Zeilen) | **68 px, eine Zeile** |
| Bedienzeile 360 × 740, mit Install-Knopf | 261,1 px (**35,3 %**) | **68 px (9,2 %)** |
| `#map` 393 × 851 | 603,5 px (70,9 %) | **822,2 px (96,6 %)**, davon 88,6 % unverdeckt |
| `#map` 360 × 740 | 461,1 px (62,3 %) | **711,2 px (96,1 %)** |
| Bedienelemente | 32,4 px | **44 px** |
| Feed verdeckt die Karte | 77 % / 88 % | **54 % / 64 %** |

**Der Haken — warum es so gelöst ist:**

- **Die Empfehlung war eine andere.** A-3 empfahl eine Ein-Zeilen-Kopfzeile im
  normalen Fluss (Option 2); entschieden wurde das Overlay (Option 4). Gemessen
  bringt das Overlay gegenüber Option 2 rund 12 px mehr sichtbare Kachelfläche
  und 5 px **weniger** unverdeckte Karte — der Unterschied ist optisch, nicht
  funktional. Ausschlaggebend war, dass die Seite wie eine Karten-App wirken
  soll und nicht wie ein Formular mit Karte darunter. Die Zahlen und die
  verworfene Empfehlung stehen in A-3 und in ADR-008; der Rückweg ist ein
  Wechsel von `position: fixed` auf `static` in einer Media-Query.
- **Overlay-Elemente sind Geschwister von `#map`, niemals Kinder.** Nur so
  bekommt Leaflet ihre Pointer-Events nie und man braucht kein
  `L.DomEvent.disableClickPropagation` — was Gesten-Konflikte zur Dauerbaustelle
  machte und die Frontend-Tests bräche (der `L`-Stub kennt kein `DomEvent`).
- **„Ohne Header" heißt nicht „ohne Fußzeile".** Die `<footer>` mit
  „© OpenStreetMap-Mitwirkende" bleibt im Fluss, und **jedes** Sheet endet
  oberhalb von ihr — an ihrer *gemessenen* Höhe (`--footer-h`, in JS gesetzt),
  nicht an einem festen Wert, denn bei großer Schrift wird sie zweizeilig.
  Vollbild endet dort, wo die Attribution beginnt (ODbL,
  [ADR-001](./entscheidungen/ADR-001-openstreetmap-statt-google-places.md)).
- **`100dvh` und `viewport-fit=cover` sind Voraussetzung, nicht Feinschliff.**
  Mit `100vh` liegen auf Android Chrome Fußzeile und untere Controls unter der
  URL-Leiste — beim alten Header ein Schönheitsfehler, beim Overlay ein
  Lizenzproblem.
- **`#filterPanel` ist auf Mobil ein Sheet und auf Desktop die Chip-Reihe.** CSS
  hängt keine Knoten um, also gibt es genau eine Hülle, die am Desktop per
  `display: contents` verschwindet — die Chips werden dort wieder direkte
  Flex-Elemente von `.controls`. Die Filterlogik (`render()`,
  `FILTER_DEFAULTS`, `writeUrlState()`) ist unangetastet: der Umbau verschiebt
  nur, *wo* die Chips stehen, nicht *was* sie tun.
- **Die Sheets sind bewusst nicht modal** — `role="dialog"` und
  `aria-labelledby`, aber kein `aria-modal`, kein Scrim, kein Fokus-Käfig. Die
  Filter wirken sofort; man *soll* die Karte dahinter sehen. Ein Scrim würde
  genau die Rückmeldung verdecken, die das Sheet gerade auslöst.
- **Der Sheet-Zustand ist flüchtig** — weder `localStorage` (hartes Nicht-Ziel)
  noch URL-Parameter: ein geteilter Link soll die Karte zeigen, kein offenes
  Filterpanel. Die Filter selbst bleiben in der URL wie in A-8.
- **Die Trefferzahl steht an zwei Orten, aber hat eine Quelle** (`updateCount`).
  `#count` bleibt der vorgelesene Volltext mit `role="status"` und ist auf Mobil
  nur *visuell* versteckt; sichtbar ist dort die Kurzform am Filter-Knopf. So
  ist „0 von 885" ohne Öffnen des Sheets zu sehen — Voraussetzung dafür, dass
  der enge Standardfilter aus
  [ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md) tragbar
  bleibt.
- **Die Zeile ist auf drei Elemente fest.** Neue Bedienelemente gehören ins
  Sheet. Genau daran ist der alte Header gescheitert: `.controls` war ein
  `flex-wrap`-Container, in dem jede neue Funktion eine weitere Zeile kostete.
- **`header` darf niemals `transform`, `filter` oder `will-change` bekommen** —
  sonst wird es zum Containing Block und die `position: fixed`-Sheets richten
  sich an ihm statt am Viewport aus. Steht als Kommentar im Code.

**Vier Abweichungen von der Spezifikation**, alle gemessen und in A-3 an ihrer
Stelle mit `~~…~~` eingetragen:

1. **Der Datenschutz-Link entfällt in der Mobil-Fußzeile.** Attribution, Stand
   und Link brauchen bei 360 px zusammen 369,3 px — verfügbar sind 337,6 px, und
   unter 0,8 rem zu gehen verbietet der P3-Punkt, der die Schriftgröße gerade
   erst angehoben hat. Zweizeilig misst die Fußzeile 43,8 px und drückt die
   Karte auf 94,1 %, unter die geforderten 95 %. Von den dreien kann nur der
   Link weichen: die Attribution ist Pflicht, der Stand eine eigene Zeile der
   Definition of Done — und der Link steht auf Mobil ohnehin im
   Sheet-Abschnitt „Mehr".
2. **„In meiner Nähe" wird auch am Desktop Karten-Control**, wie es die
   Strukturskizze („≤640 **und** >640") und Entscheidung 4 vorgeben. Die
   Desktop-Kopfleiste wird dadurch bei 1024 px von 125 px auf 101 px kürzer und
   von zwei Zeilen auf eine.
3. **Suchfeld `flex: 1 1 8rem` statt `1 1 auto`** — mit `auto` ist die Basis die
   intrinsische Feldbreite (≈ 211 px) und die Zeile bricht schon bei 393 px um.
4. **Feed-Einträge auf 44 px** statt 39,6 px — die 44-px-Regel gilt für *jedes*
   interaktive Element im Sheet, nicht nur für Griff, Chips und ✕.

**Zwei Fallen für den nächsten Umbau** (beide im Code kommentiert): Das
Filter-Sheet liegt im DOM in `header`, und `header` ist unter 640 px
`pointer-events: none` — ohne ein ausdrückliches `pointer-events: auto` am Sheet
ist es sichtbar, aber komplett durchklickbar. Und `setPointerCapture` beim
Wischen leitet in Chromium auch das folgende `click` auf das fangende Element
um; das ✕ im Sheet-Kopf war dadurch tot. Dazu eine Spezifitätsfalle:
`.controls button` (0,1,1) trifft auch Griff und ✕, weil `#filterPanel` in
`.controls` liegt — die Sheet-Regeln tragen deshalb `#filterPanel`/`#feed` im
Selektor.

**Geprüft:** 59 Unittests unverändert grün (kein Python berührt) · 145
Browser-Prüfungen (Playwright mit `L`-Stub) gegen synthetische Daten mit allen
neun `delivery` × `takeaway`-Kombinationen **und** die echte
`restaurants.json`: Geometrie bei 393 × 851 und 360 × 740 mit und ohne
Install-Weg, Touch-Targets in beiden Sheets, Attribution auch bei offenem Sheet
(Rechtecke überschneiden sich nicht), Übereinstimmung von `#count`,
Filter-Knopf und `window.__markers.length`, nie zwei Sheets gleichzeitig,
Leerzustand klickbar, Desktop-Vergleich gegen `origin/main`, Tab-Reihenfolge,
640-px-Wechsel in beide Richtungen, Wischen über und unter der 60-px-Schwelle,
`prefers-reduced-motion`, 200 % Zoom, Ladefehler, Hinweisleiste,
`localStorage`/`sessionStorage`/Cookies leer. `CACHE_VERSION` → `v4`.
**Nicht prüfbar in der Web-Session** (unpkg gesperrt): das Verhalten mit echtem
Leaflet — Gesten über den Pillen, Auto-Pan-Padding, Position des
Attribution-Controls.

---

## Pins nach Zustand unterscheiden ↩ *am selben Tag zurückgenommen*

> **Diese Umsetzung ist nicht mehr im Produkt.** Sie stand am 2026-07-26 live und
> wurde am selben Tag zurückgebaut: die Produktverantwortung hat die fertigen
> Pins auf dem Telefon angesehen und die dunkelgrün gefüllten Kreise abgelehnt —
> der vertraute blaue Leaflet-Tropfen sah besser aus.
> [ADR-011](./entscheidungen/ADR-011-pins-wieder-einheitlich.md) kehrt
> [ADR-010](./entscheidungen/ADR-010-pin-grammatik-lieferung-und-geschlossen.md)
> um; die Pins sind wieder `L.marker` ohne Zustand, die Legende ist weg,
> `CACHE_VERSION` steht auf `v6`. Der Abschnitt bleibt vollständig stehen: die
> Messwerte und die Begründungen darunter sind weiter gültig und die Grundlage,
> falls die Frage je wiederkommt — **die Entscheidung ist es nicht.**
>
> Zwei Dinge sind aus diesem Rückbau zu behalten:
>
> 1. **Die letzte Zeile dieses Abschnitts hat den Ausgang vorhergesagt.** „Nicht
>    prüfbar in der Web-Session: wie die Kreise mit echtem Leaflet über echten
>    Kacheln aussehen." Genau dort lag der Einwand. Kontrast und Geometrie waren
>    gerechnet und stimmten; *ob es gut aussieht* kann keine Rechnung beantworten.
>    Wo eine Prüfung nachweislich fehlt, ist die Umsetzung nicht fertig, sondern
>    unbestätigt — ein Screenshot der echten Karte hätte die Frage vorher gestellt.
> 2. **Die zwei Tempo-Verbesserungen sind geblieben** (`BERLIN_FMT` einmal statt
>    je Aufruf, Zeitauswertung hinter den billigen Filtern). Ein Rückbau der Optik
>    ist kein Grund, unsichtbare Technik mitzureißen; `render()` liegt im
>    Standardfilter jetzt bei **0,60 ms**.

**Was:** Die Karte zeigte 885 identische blaue Tropfen — ob ein Restaurant
liefert oder gerade geschlossen ist, stand ausschließlich im Popup. Jetzt trägt
jeder Pin **zwei Achsen**: Farbe und Strichart sagen, was OpenStreetMap über die
**Lieferung** weiß (grün gefüllt = liefert · slate gefüllt = liefert nicht ·
grau **gestrichelt** = nicht eingetragen), Größe und Füllstärke sagen, was
**gerade geschlossen** ist. Dazu eine Legende im Filter-Sheet.

Anforderung: [A-5](./anforderungen/A-5-pins-nach-zustand.md). Grundsatz:
~~[ADR-010](./entscheidungen/ADR-010-pin-grammatik-lieferung-und-geschlossen.md)~~
→ [ADR-011](./entscheidungen/ADR-011-pins-wieder-einheitlich.md).
Sollte **R13** aus dem UI/UX-Review vom Juli 2026 lösen — der Befund ist mit dem
Rückbau **wieder offen** und wandert zu
[A-2](./anforderungen/A-2-ergebnisliste.md).

| | vorher | nachher |
|---|---|---|
| Pin | Leaflet-Standard-Icon (Bild vom CDN), 885 × identisch | `L.circleMarker` (SVG), **6 Varianten** |
| Zustand ohne Antippen erkennbar | nichts | Lieferung (3 Zustände) + „jetzt geschlossen" |
| ohne Filter unterscheidbar | 0 von 885 | 64 grün · 47 slate · 774 gestrichelt, davon **248 klein und blass** |
| Umriss-Kontrast auf Kacheln | — | **3,32–12,52:1** (nötig: 3:1) |
| `render()`, alle 885 Pins | 0,4 ms | 5,6 ms |
| `render()`, Standardfilter (44 Pins) | 4,2 ms | **0,8 ms** |
| Trefferfläche je Pin | 25 × 41 px | 20 px (geschlossen 14 px) |
| CDN-Dateien im Service Worker | 5 | **2** |

**Der Haken — warum es so gelöst ist:**

- **Die Farbe trägt die Lieferung, nicht „Lieferung oder Abholung".** Die
  Sammelachse sähe besser aus — 258 grüne Pins statt 64 —, aber **194 davon
  liefern nicht**, sie lassen nur abholen. Auf einer Karte namens „Lieferkarte"
  wäre Grün dann in drei von vier Fällen die falsche Auskunft. Die 774 grauen,
  gestrichelten Pins sind kein Schönheitsfehler: sie sind der ehrliche Zustand
  der OSM-Abdeckung, dieselbe Aussage wie im Leerzustand und in den
  Filter-Hinweisen.
- **„Blass = geschlossen" (die Idee aus dem Ausgangstext) funktioniert nur zur
  Hälfte.** Sie zielt richtig — Helligkeit statt Farbton, also auch bei
  Rot-Grün-Blindheit lesbar —, aber reine Deckkraft reißt den Kontrast:
  gemessen **2,59:1** bei 60 % auf heller Kachel, nötig sind 3:1 für grafische
  Objekte (WCAG 1.4.11). Deshalb bleibt der **Umriss voll deckend** und blass
  wird nur die Füllung; die zweite Hälfte der Aussage trägt die **Größe** — ein
  Kanal, der überhaupt keinen Kontrast kostet.
- **Abgewertet wird nur, was sicher geschlossen ist.** 210 der 885 Restaurants
  haben keine oder unlesbare Öffnungszeiten; sie sehen aus wie die offenen. Der
  Pin behauptet damit nie „offen", nur „nicht bekannt zu" — ein „unbekannt" darf
  nie wie eine Absage aussehen
  ([ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)).
- **Legende und Pins hängen an einer Funktion.** Die Farbmuster in der Legende
  sind Inline-SVG aus derselben `pinStyle()`-Tabelle wie die Marker. Eine zweite,
  handgepflegte Legende wäre binnen eines Feinschliffs falsch. Der Anteil
  „nicht eingetragen (87 %)" kommt aus den geladenen Daten, nicht aus dem Text —
  er ändert sich mit jedem Sonntags-Scan.
- **`L.circleMarker` statt `L.divIcon`.** Der gestrichelte Umriss ist in SVG ein
  Attribut und kostet nichts; `divIcon` bräuchte eigenes Markup und 885
  DOM-Knoten. Nebeneffekt:
  [A-6](./anforderungen/A-6-clustering-oder-canvas.md) (Canvas-Renderer) ist
  damit künftig `preferCanvas: true` — eine Zeile. Zweiter Nebeneffekt: die drei
  Leaflet-Marker-Grafiken sind aus dem Service-Worker-Cache raus, weil
  `L.marker` nirgends mehr entsteht.
- **Der Standort-Marker musste die Form wechseln.** Seit die Restaurants Kreise
  sind, reicht „rot" nicht mehr: Marken-Rot gegen Zustands-Grün hat 1,03
  Helligkeitsabstand — bei Rot-Grün-Blindheit wäre der eigene Standort ein
  „liefert"-Pin gewesen. Er ist jetzt ein deutlich größerer, dünn gefüllter Ring.
- **Schneller im Normalfall, langsamer im Ausnahmefall.** Der Pin braucht den
  Öffnungszustand jedes Markers, also läuft `openStateNow()` jetzt auch ohne
  aktiven Zeitfilter. Zwei Änderungen zahlen das über: der `Intl.DateTimeFormat`
  in `berlinNow()` wird **einmal** gebaut statt bei jedem Aufruf (dieselbe
  Fassung ohne diese Änderung braucht 62,9 ms statt 5,6 ms für 885 Pins), und die
  Zeitauswertung steht jetzt **hinter** den billigen Filtern. Unterm Strich ist
  der Standardfall — der Standardfilter — von 4,2 ms auf 0,8 ms gefallen.
- **Beim Standardfilter sehen alle Pins gleich aus**, weil „Liefert jetzt" genau
  danach filtert. Die Grammatik zahlt sich beim Aufweiten aus, also nach „Alle
  Restaurants zeigen" — nach ADR-007 der übliche Weg aus dem nächtlichen
  Leerzustand. Kein Fehler, und kein Grund, den Default anzufassen.
- **Der Pin ist damit voll.** Zwei Achsen sind belegt; eine dritte (Abholung,
  Küchenstil, …) braucht einen neuen ADR und muss sagen, welche der beiden dafür
  weicht.

**Bewusst in Kauf genommen:** Die Trefferfläche schrumpft von 25 × 41 px auf
20 px (14 px bei geschlossenen). Auf einer Karte mit 885 Punkten stehlen große
Trefferflächen einander die Klicks, und die 44-px-Regel aus
[ADR-008](./entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md) gilt
für Bedienelemente, nicht für Datenpunkte. Die barrierefreie Antwort ist nicht
ein größerer Pin, sondern [A-2](./anforderungen/A-2-ergebnisliste.md). Am
Desktop kostet die Legendenzeile 34 px Kopfhöhe (`#map` 85,4 % → 81,8 %); unter
640 px liegt sie im Sheet, dort bleibt `#map` unverändert bei 96,1 % (360 px)
bzw. 96,6 % (390 px).

**Geprüft:** 59 Unittests unverändert grün (kein Python berührt) · 36
Browser-Prüfungen (Playwright mit `L`-Stub) gegen synthetische Daten mit allen
sechs Zustandskombinationen **und** die echte `restaurants.json`: Farbe, Radius,
Füllung und Strichart je Pin, kein `--marke`/`--aktion` auf Pins, kein `L.marker`
mehr, Umriss-Kontrast gegen fünf typische Kachelfarben, Legende in beiden
Layout-Pfaden (Muster, Farben, Strichart, Anteil aus den Daten), Legende im
Sheet scrollbar erreichbar und nicht durchklickbar (`elementFromPoint`),
Sheet weiterhin über der Fußzeile, 640-px-Wechsel in beide Richtungen,
`render()`-Dauer, Screenshots beider Pfade. `CACHE_VERSION` → `v5`.
**Nicht prüfbar in der Web-Session** (unpkg gesperrt): wie die Kreise mit echtem
Leaflet über echten Kacheln aussehen — Kontrast und Geometrie sind deshalb
gerechnet und aus den Legenden-SVGs abgelesen, nicht am gerenderten Marker.

---

## Ergebnisliste neben der Karte ✅

**Was:** Dieselben gefilterten Restaurants wie auf der Karte, als Liste: nach
Entfernung zur Kartenmitte sortiert, je Zeile Name, Entfernung, Adresse (oder
Küche) und die drei Zustände **in Worten** — „Lieferung: unbekannt · Abholung:
ja · jetzt geöffnet". Über 640 px steht die Liste dauerhaft rechts neben der
Karte (Karte bei 1280 px 75 % breit), unter 640 px ist sie ein drittes Bottom
Sheet, geöffnet über „☰" unten rechts. Ein Klick auf eine Zeile springt zur
Karte und öffnet das Popup.

Anforderung: [A-2](./anforderungen/A-2-ergebnisliste.md). Grundsatz:
[ADR-013](./entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md).
Löst **R6** (Tastatur und Screenreader) und **R13** (Zustand nur nach Antippen
sichtbar) aus dem UI/UX-Review vom Juli 2026.

| | vorher | nachher |
|---|---|---|
| Tab-Stopps ohne Filter, Handy | 897, davon 888 Marker „Marker" | **10** (Liste zu) · 312 (offen) |
| Tab-Stopps ohne Filter, Desktop | 901 | **315** (Liste offen) |
| vom Restaurant zum Bestell-Link per Tastatur | so viele Tabs, wie es Treffer gibt | **Enter, 1 Tab** |
| Zustand ohne Antippen sichtbar | nirgends | Desktop: in jeder Zeile |

**Der Haken:** Die Karte war für die Tastatur nie „leer", wie der Befund R6
annahm — sie war das Gegenteil: 888 fokussierbare Marker, alle gleich benannt,
und Leaflets `popupPane` liegt im DOM **hinter** dem `markerPane`, also lag das
geöffnete Popup so viele Tabs entfernt, wie Marker sichtbar waren. Die Lösung
ist deshalb nicht „Marker benennen", sondern die Marker **aus der Tab-Kette
nehmen** (`keyboard: false`, `alt: ""`) und die Liste zum Tastaturweg machen.
Das sind zwei Optionen an `L.marker`, die ADR-011s Wortlaut („ohne Optionen")
widersprechen, nicht aber seinem Gegenstand, dem Aussehen — die Ausnahme steht in
ADR-013 und im Code-Kommentar, damit niemand sie „aufräumt".

Drei Entscheidungen tragen die Form: Der **Öffner** sitzt in `#mapControls`,
nicht in der Bedienzeile (ein viertes Element bräche sie von 44 auf 96 px). Die
Liste **deckelt bei 300** — gegen die Empfehlung der Anforderung, nach Entscheidung
der Produktverantwortung; mit der Entfernungssortierung ist der Deckel ein
Radius (1,64 km), und die Liste nennt Zahl und Radius selbst, gerechnet. Und
nach einem **Zeilenklick sortiert sie nicht neu**, bis die Karte wieder von Hand
bewegt wird — sonst spränge die eben angeklickte Zeile weg.

**Unmittelbar davor** gingen zwei Backlog-Fehler in Betrieb, die die Liste
sonst geerbt hätte: **F1** (Leaflets Controls lagen über den Sheets;
`#map { isolation: isolate }`) und **F4** (der Leerzustand nannte bei einer
Suche den falschen Grund und löschte beim Ausweg den Suchtext).

**Geprüft:** 59 Unittests unverändert grün (kein Python berührt) · 53
Browser-Prüfungen gegen **echtes Leaflet 1.9.4** (erstmals in einer Web-Session
erreichbar) in beiden Layout-Pfaden, mit der echten `restaurants.json` und
synthetischen Randfällen: Tab-Kette, Marker-Optionen und -Bild, Gleichstand
Liste/Karte in fünf Filterzuständen, Deckel bei 300 und 301, Radius wahr,
Sortierung, keine Neusortierung nach Zeilenklick, Fokus ins Popup und zurück,
Zustände und Adress-Fallkette, Leerzustand, Sheet-Mechanik (Griff, ✕, Wischen,
`Escape`, nur eines gleichzeitig), Panel-Eigenständigkeit gegenüber dem Feed,
`elementFromPoint` für Knöpfe, Attribution und Fußzeile, `invalidateSize`,
640-px-Wechsel in beide Richtungen, kein Speicher, kein URL-Parameter · Tempo
bei 4× Drosselung: 300 Zeilen 13,5 ms, Scrollen ohne Frame über 100 ms · fünf
Screenshots mit echten Kacheln, **vor** dieser Doku vorgelegt und freigegeben.
`CACHE_VERSION` → `v8`.

## Leere Karte mit Ausweg ✅

**Was:** Ist die Karte bei „Jetzt geöffnet" leer, sagt der Leerzustand jetzt,
**ab wann wieder** geliefert wird, und bietet die jetzt Geöffneten an:

> Gerade liefert kein erfasstes Restaurant. Ab 7:00 Uhr liefert wieder 1
> Restaurant, ab 11:00 Uhr sind es 29. Geöffnet haben jetzt 5 – ob sie liefern,
> ist in OpenStreetMap nicht hinterlegt.
>
> **[5 geöffnete zeigen]** · [Alle Restaurants zeigen]

Das gilt für jede Filterkombination mit „Jetzt geöffnet" ohne Suchtext, also auch
für „Thai + Liefert jetzt". Mit Suchtext bleiben die F4-Texte.

Anforderung: [A-11](./anforderungen/A-11-leere-karte-mit-ausweg.md). Grundsatz:
[ADR-015](./entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md).
Der Standardfilter bleibt „Liefert jetzt"
([ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)); A-20,
das ihn umkehren würde, bleibt Idee.

**Warum:** Die Startkarte war in **23 von 168 Wochenstunden** leer (Mo–Do 03–07
Uhr, Sa 03–10 Uhr, gemessen mit der seiteneigenen Logik). Der alte Leerzustand
kannte nur „alles oder nichts". Ein Zeitpunkt existiert in allen 46 leeren
Halbstunden, jetzt Geöffnete gibt es in 38 davon. Der alte Satz „Das heißt
nicht, dass nichts geöffnet hat" war in 8 davon falsch und ist ersetzt.

**Der Haken:** Der erste Zeitpunkt allein ist oft dürftig. Mo–Do liefert um
07:00 genau ein Catering-Bistro, Auswahl gibt es erst ab 11:00 (29–34). Deshalb
nennt der Text zwei Stufen: den ersten Lieferanten und den Zeitpunkt, ab dem es
mindestens zehn sind. Und für „ab wann" brauchte `openStateNow()` einen
Zeitpunkt als Parameter, ohne zweiten Parser. Die Funktion ist jetzt in
`parseOpeningHours()` und `openStateAt()` geteilt. Darauf bauen später auch
A-15 und „öffnet wieder um …" auf.

**Geprüft:** alte gegen neue `openStateNow()` ohne Abweichung in 252.672 echten
und 5.712 synthetischen Vergleichen · `naechsteOeffnungen()` gegen einen
Minuten-Scan in 46 von 46 leeren Halbstunden gleich · Texte in zwölf Lagen,
Knopf aus Karte und Liste, beide Layout-Pfade mit `elementFromPoint` und ohne
Überlappung · Tempo bei 4× Drosselung: Leerzustand 0,35 ms (ohne Parse-Cache
waren es 9,5 ms), Standard 12,95 → 9,65 ms · 59 Unittests grün · Screenshots mit
echten Kacheln **vor** dieser Doku vorgelegt und freigegeben. `CACHE_VERSION` →
`v9`.

---

## „Öffnet wieder um …" und „heute" in den Öffnungszeiten ✅

**Was:** Zwei Feinschliff-Punkte aus dem [Backlog](./BACKLOG.md), gemeinsam
umgesetzt am 2026-12-21.

- **Popup:** unter „🔴 Jetzt geschlossen" eine eigene Zeile „Öffnet wieder um
  17:00 Uhr" / „… morgen um 11:00 Uhr" / „… am Mittwoch um 14:00 Uhr" / „… am
  nächsten Montag um 11:00 Uhr".
- **Ergebnisliste:** „geschlossen bis 18:00 Uhr" / „… bis morgen 17:00 Uhr" /
  „… bis Mittwoch 14:00 Uhr" statt „jetzt geschlossen".
- **Öffnungszeiten-Tabelle:** die heute gültige Zeile trägt „· heute", ist fett
  und liegt auf einer Fläche.

**Warum:** „Jetzt geschlossen" allein lässt offen, ob sich Warten lohnt. Gemessen
am Mo 15:00 mit der echten `restaurants.json`: 404 Restaurants sind zu, davon
öffnen 148 noch heute, 189 morgen, 62 später in der Woche; nur 5 nicht innerhalb
von 7 Tagen (3 × `closed`, 2 × nur eine „off"-Regel). In der Tabelle musste man
bei „Di–Fr / Sa / Mo" selbst suchen, was gilt.

**Entscheidungen der Produktverantwortung** (2026-12-21, jeweils die Empfehlung):
eigene Zeile statt längerem Badge · in der Liste „geschlossen bis …" statt
„jetzt geschlossen, öffnet um …" (bei 360 px ist die Zustandszeile ohnehin
meist zweizeilig, geschlossene Zeilen werden im Mittel ~4 px höher; im
Desktop-Panel hätte die lange Fassung 7 von 300 Zeilen dreizeilig gemacht, die
kurze keine) · „heute" über Wort + fett + Fläche · keine ergänzte Zeile, wenn
heute in keiner Regel steht (je nach Wochentag 12 bis 120 von 752 Werten).

**Der Haken:** Kein zweiter Parser. „Öffnet wieder" ist
`naechsteOeffnungen([r], at, [1])` aus A-11
([ADR-015](./entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)),
und die Heute-Markierung folgt der Überschreib-Regel des Parsers: markiert wird
die **letzte** Zeile, deren Tage heute enthalten (`Mo-Fr 17-23; We off` am
Mittwoch → „Mi geschlossen"). So kann die Tabelle dem Badge nicht
widersprechen. Wo der Parser den Text nicht auswerten kann (50 von 752), wird
nichts markiert. Bei „vorübergehend/dauerhaft geschlossen" gibt es kein „öffnet
wieder" — die Wochenzeiten gelten dann nicht (derzeit hat kein Restaurant
diesen Status). Ein Nebenfund: an genau eine Woche entfernten Öffnungen hätte
`abZeit()` „am Montag" gesagt, wenn heute Montag ist; es heißt jetzt „am
nächsten Montag". Zwei echte Parser-Ungenauigkeiten, die beim Messen auffielen
(„Tu off" allein, Komma als Zusatzregel), stehen als Aufgabe im
[Backlog](./BACKLOG.md) — der Parser blieb unangetastet.

**Geprüft:** 222 synthetische Prüfungen (über Mitternacht offen und zu, nächste
Öffnung heute/morgen/anderer Wochentag/genau eine Woche, Start um 0:00,
`closed`, alle Tage „off", `18:30+`, Freitext, Überschreibung, fehlender Tag,
`PH`, jeweils auch mit Betriebsstatus) · Konsistenz über alle 888 Restaurants zu
sechs Zeitpunkten (Mo 12/15/19 Uhr, So 23:30, Di 03:00, Sa 01:00): 0
Verletzungen — „unbekannt" bekommt nie „geschlossen", Popup und Liste nennen
dieselbe Zeit, höchstens eine Heute-Zeile · Tempo bei 4× Drosselung:
`renderListe()` mit 300 Zeilen 11,1–13,6 ms statt 15,0–16,6 ms (die Uhr wird
einmal je Liste gelesen statt je Zeile), ein Popup ~0,05 ms mehr · 59
Unittests grün · Screenshots mit echtem Leaflet und echten Kacheln, Handy und
Desktop, **vor** dieser Doku vorgelegt und freigegeben. `CACHE_VERSION` → `v10`.

## Öffnungszeiten: „," ergänzt, nur „off" ist unbekannt ✅

**Was:** Backlog-Aufgabe vom 2026-12-21, am selben Tag umgesetzt
([ADR-016](./entscheidungen/ADR-016-oeffnungszeiten-komma-ergaenzt-nur-off-ist-unbekannt.md)).
`parseOpeningHours()` liest Regelgrenzen jetzt wie die OSM-Spezifikation:

- Nach **„;"** überschreibt eine Regel die Tage, die sie nennt (wie bisher).
- Nach **„,"** ergänzt sie: `Mo-Fr 11:30-15:00, Tu-Fr 18:00-22:00` ist Di–Fr
  mittags **und** abends offen. Bisher hieß es mittags „geschlossen".
- **„," + bloßes `off`** (`Mo-Fr 10-20, We off`) schließt den ganzen Tag, wie
  nach „;". **„," + Zeitbereich-`off`** ergibt „unbekannt" (kommt in den Daten
  nicht vor).
- **Kein Tag mit Zeiten** (`Tu off`, `Mo off`, `PH off`) → „unbekannt" statt
  an allen Tagen „geschlossen".
- Die Öffnungszeiten-Tabelle markiert **jede** Zeile, die heute gilt; der
  Parser liefert sie als `zeilen` mit.

**Warum:** Beides waren Stellen, an denen die Karte „geschlossen" sagte, obwohl
die eigenen Daten des Restaurants „offen" oder „weiß nicht" hergaben: 24 Werte
bei 26 Restaurants (Komma) und 2 Restaurants (nur „off").

**Entscheidungen der Produktverantwortung** (2026-12-21, jeweils die Empfehlung):
mehrere Heute-Zeilen tragen **alle** „· heute" + Fettdruck (Variante A, mit
Screenshot vorgelegt; 89 Restaurant-Tage bei 25 Restaurants) · `Tu off` ist
**ganz** unbekannt, nicht „Ruhetag zu, Rest unbekannt" (das hätte einen neuen
Tageszustand für 2 Restaurants gebraucht) · die Verschiebung im Standardfilter
ist angenommen.

**Der Haken:** `Tu off` heißt nach der Spezifikation wörtlich „an jedem Tag
geschlossen". Wir weichen davon **bewusst** ab, weil eine wahrscheinlich
falsche Aussage über sechs Tage schwerer wiegt als die Lesart (ADR-004:
unsicher → unbekannt). Die Wiki-Seite zur Spezifikation war aus der Sitzung
nicht erreichbar; geprüft wurde gegen die Referenzimplementierung
`opening_hours.js` (npm), nur als Messwerkzeug, nicht im Produkt. Sie zeigte
dabei drei **ältere** Abweichungen (Monatsbereiche, `off` am Ende einer
Zeitliste, Über-Mitternacht nach „;"), die als eigene Aufgabe im
[Backlog](./BACKLOG.md) stehen.

**Geprüft:** Gleichheitstest alt (git `HEAD`) gegen neu, Code wörtlich aus
beiden Seiten geschnitten, alle 693 echten Werte × jede Viertelstunde einer
Woche (465.696 Zeitpunkte): **0 Abweichungen** außerhalb der zwei gewollten
Klassen, `false → true` (Komma, 1.249) und `false → null` (nur „off",
1.344). Alle 24 geänderten Komma-Werte stimmen jetzt mit `opening_hours.js`
überein · 47 synthetische Fälle (nur „off", Komma-Ergänzung, Komma + `off`
vorn/hinten/dann wieder Zeiten, gemischt „;"/„,", über Mitternacht, `PH`,
Heute-Zeilen), 9 davon zusätzlich über eine ganze Woche gegen
`opening_hours.js` · echte Seite mit echtem Leaflet und echten Kacheln,
Uhr gestellt: „Liefert jetzt" Mo 12:00 38 → 39, Mi 12:30 48 → 49, Fr 19:30 60,
Sa 13:00 38, So 23:30 5, Di 03:00 0 (Leerzustand „ab 11:00 Uhr sind es 35"
statt 34); offen/geschlossen/unbekannt am Mi 12:30 507/186/195 → 520/171/197 ·
Badge, „Öffnet wieder um …", Heute-Zeilen und „geschlossen bis …" in der Liste
stimmen bei Chiang Mai, Oberländer Weinstube und Pizza da Roberto überein,
keine Konsolenfehler · 59 Unittests grün. `CACHE_VERSION` → `v11`.

## Öffnungszeiten: Monate und Listen-„off" sind unbekannt, die Nacht gehört zum Vortag ✅

**Was:** Backlog-Aufgabe vom 2026-12-21 („drei ältere Abweichungen von
`opening_hours.js`"), am selben Tag umgesetzt. Drei Fälle in
`parseOpeningHours()`/`openStateAt()`, alle älter als ADR-016:

1. **Monatsbereiche → „unbekannt".** `Apr-Sep Mo-Su 10:00-23:30`
   (Zwitscherstube) galt auch im Dezember als offen, weil `RULE_RE` erst beim
   Tageskürzel anfängt und der Rest-Check `Apr-Sep` durchließ. Der Rest-Check
   sucht jetzt auch Monatskürzel (`MONAT_RE`).
2. **`off` an einem Bereich in einer Zeitliste → „unbekannt".** In
   `We-Fr 11:30-15:00, 17:00-21:00 off` gilt das `off` nach Spezifikation für
   die ganze Regel, `parseIntervals()` strich nur den letzten Bereich. Das ist
   mehrdeutig, also `null`. Betroffen sind Ürümchi und der Lieferdienst
   Enzo's Pizza. Ein **einzelner** Bereich mit `off`
   (`…; Mo 12:00-14:00 off`) bleibt wie bisher „an dem Tag geschlossen".
3. **Über Mitternacht nach „;" bleibt, wie es war**
   ([ADR-017](./entscheidungen/ADR-017-oeffnungszeiten-nacht-gehoert-zum-vortag.md)).
   `Mo-Sa 07:00-01:00; Su 07:00-23:00` ist So 00:30 offen. `opening_hours.js`
   schnitte den Ausläufer ab. Code unverändert, die Lesart steht jetzt als
   Kommentar in `openStateAt()`.

**Warum:** (1) und (2) waren Stellen, an denen die Karte eine sichere Aussage
aus einem Wert ableitete, den sie nicht ganz verstand (ADR-004: unsicher →
unbekannt). (3) ist wörtlich nach Spezifikation, aber kaum so gemeint.

**Entscheidung der Produktverantwortung** (2026-12-21, die Empfehlung): Fall 3
**bewusst abweichen**, der Ausläufer bleibt. Vorgelegt mit 22 Werten bei 22
Restaurants (3 Lieferdienste), 223 Viertelstunden je Woche, „Liefert jetzt"
nach Spezifikation Sa 00:30 5 → 3, So 00:30 4 → 2, So 01:00 3 → 2. Verworfen
wurde damit die Spezifikations-Lesart, die die Abweichung zur Referenz auf
4 Zeitpunkte gesenkt hätte.

**Warum kein ADR für (1) und (2):** Beide sind Präzisierungen innerhalb von
ADR-004 („alles Unsichere ergibt `null`"; Monatsbereiche stehen dort schon als
Beispiel) und legen keine neue Lesart fest. (3) legt fest, wie wir einen
gültigen Wert anders lesen als die Spezifikation, und bindet künftige
Parser-Arbeit. Deshalb ADR-017.

**Der Haken:** (2) macht den **ganzen** Wert unbekannt, nicht nur die
mehrdeutige Regel. Enzo's Pizza (`Tu-Th 11:30-14:00, 17:30-22:00;
Fr 11:30-13:00, 17:30-22:00 off; Sa, Su 17:30-22:00`) hat damit nirgends mehr
einen Badge und fällt ganz aus „Liefert jetzt", obwohl nur der Freitag
mehrdeutig ist. So verfährt der Parser mit jedem Teil, den er nicht versteht.
Eine Lesart „Freitag unbekannt, Rest gilt" bräuchte einen Tageszustand
„unbekannt", den ADR-016 für 2 Restaurants schon abgelehnt hat.

**Geprüft:**

- **Gleichheitstest** alt (git `HEAD`) gegen neu, Code wörtlich aus beiden
  Seiten geschnitten, alle 693 echten Werte × jede Viertelstunde einer Woche
  (465.696 Zeitpunkte): **0 Abweichungen** außerhalb der zwei gewollten
  Klassen. Monat: `true → null` 378, `false → null` 294 (1 Wert). Listen-`off`:
  `true → null` 244, `false → null` 1.100 (2 Werte).
- **Gegen `opening_hours.js`** (npm `opening_hours@3`, Woche Mo 2026-12-14 bis
  So 2026-12-20, nur wo wir nicht „unbekannt" sagen): 653 → **227**
  Zeitpunkte, alle Über-Mitternacht nach „;" (ADR-017). Ein Prototyp der
  Spezifikations-Lesart senkte das auf 4. Diese 4 Zeitpunkte bleiben auch so:
  `Mo-Fr 15:00-01:00; …; Tu off` Mi 00:00–01:00. Dort sagt die Referenz
  „offen", wir „geschlossen".
- **39 synthetische Fälle** (Monate vorn/mitten/ohne Tag, `off` am Ende/Anfang
  einer Liste, `closed`, ohne Tageskürzel; Gegenproben: Liste ohne `off`, Liste
  mit `open`, einzelner Bereich mit `off`, „," + Bereichs-`off`, Über-Mitternacht
  mit und ohne Folgeregel, `…; Tu off`, `…; Su off`, Komma-Ergänzung,
  `Tu off`, `24/7`, `closed`), davon 29 zusätzlich alt = neu. 5 Gegenproben
  über eine ganze Woche ohne Abweichung zu `opening_hours.js`.
- **Echte Seite** mit echtem Leaflet und echten Kacheln, Uhr eingefroren, alte
  Seite daneben. „Liefert jetzt" alt → neu: Mo 12:00 39, **Di 12:00 47 → 46**,
  Fr 19:30 60, Sa 00:30 5, **Sa 19:00 58 → 57**, So 01:00 3, So 23:30 5,
  Di 03:00 0. Die beiden Änderungen kommen von Enzo's Pizza.
  offen/geschlossen/unbekannt verschieben sich je Zeitpunkt um höchstens 3 nach
  „unbekannt" (z. B. Mo 12:00 396/295/197 → 395/293/200). Bei Enzo's Pizza,
  Ürümchi und Zwitscherstube gibt es keinen Badge, keine Zeile „Öffnet wieder …"
  und keine Heute-Markierung mehr; in der Liste steht „Öffnungszeit unbekannt".
  Pizza Sofort (Fall 3) ist zu allen acht Zeitpunkten unverändert, auch Sa
  00:30 „jetzt geöffnet". Keine Konsolenfehler.
- 59 Unittests grün. `CACHE_VERSION` → `v12`.

---

## „🌙 Nach 22 Uhr offen" ✅

**Was:** Ein vierter Chip im Filter-Sheet, direkt unter „🕒 Jetzt geöffnet":
zeigt nur Restaurants, die **heute um 22 Uhr** noch geöffnet haben. Ab 22 Uhr
und nachts bis 5 Uhr prüft er „jetzt". Standardmäßig aus, UND-verknüpft mit
allen anderen Filtern, teilbar als `?spaet=1`.

Anforderung: [A-15](./anforderungen/A-15-nach-22-uhr-offen.md). Kein neues ADR:
der Chip verengt nur, der Standard „Liefert jetzt" bleibt
([ADR-007](./entscheidungen/ADR-007-standardfilter-liefert-jetzt.md)).

**Die drei Entscheidungen** (Produktverantwortung, 2026-12-21, jeweils wie
empfohlen):

1. **„Sonntag offen" ist verworfen.** 58 der 63 auswertbaren Lieferdienste
   haben sonntags offen; im Standardfilter nähme er 3 von ~50 weg und wirkte
   nur als Planungsfilter in der weiten Ansicht – Verzeichnis, nicht
   Jetzt-Werkzeug.
2. **„Spät" heißt: um 22:00 geöffnet.** 22 Uhr ist die Kante (Fr 52
   Lieferdienste um 21:59, 36 um 22:00, 16 um 23:00). Wer um 22:00 schließt,
   fällt heraus. Eine Konstante, kein Regler.
3. **Kombinierbar, Anzeige bleibt „jetzt".** Badge, Popup, Liste und die
   A-11-Vorhersage sprechen weiter über den jetzigen Zeitpunkt – der Chip ist
   ein Filter, keine Zeitreise.

**Wie:** `filterLage()` bildet `spaetAt` einmal je Auswertung, `passt()` fragt
`openStateNow(raw, spaetAt)` – derselbe Parser, dieselben Regeln (ADR-015 bis
017), keine Schließzeit-Rechnung. Der Leerzustand nennt den Chip als Grund,
wenn es ohne ihn Treffer gäbe, und bietet „„Nach 22 Uhr offen“ ausschalten" an.

**Der Preis:** Auf dem Desktop steht der Chip inline in der Kopfleiste; bei
641 px kostet das eine Chipreihe (+41 px), bei 1280 px bricht die Trefferzahl
um (Karte 668 → 644 px). Unter 640 px liegt er im Sheet, die Bedienzeile bleibt
bei drei Elementen (ADR-008).

**Geprüft:** `passt()` = `openStateAt()` in 596.736 Vergleichen (888 × 672
Viertelstunden) · alle Zahlen der Spezifikation reproduziert (Lieferdienste um
22 Uhr Mo–So 28/31/34/34/36/35/27, „Liefert jetzt" Fr 19:30 60 → 36) ·
Zeitpunkt-Regel an sieben Uhrzeiten mit neun synthetischen Werten · URL,
Leerzustand, beide Layout-Pfade mit echtem Leaflet · `passt()` mit Chip
+0,45 ms bei 4× Drosselung, `render()` wird durch weniger Marker schneller ·
59 Unittests grün · Screenshots mit echten Kacheln **vor** dieser Doku
vorgelegt und freigegeben. `CACHE_VERSION` → `v13`.

---

## Telefonnummer im Popup ✅

**Was:** Steht in OSM eine Nummer, zeigt das Popup unter dem Website-Link (oder
an dessen Stelle) „📞 Anrufen: 0721/1234567" als `tel:`-Link. Ohne Nummer steht
dort nichts.

Anforderung: [A-7](./anforderungen/A-7-telefonnummer.md). Kein neues ADR: Dass
Änderungen nicht protokolliert werden, folgt aus
[ADR-005](./entscheidungen/ADR-005-cuisine-nicht-protokollieren.md).

**Umsetzung:** `scanner.py` speichert `phone`/`contact:phone` als Rohtext in der
Spalte `phone`, `_phone_link()` in `export.py` macht daraus `{tel, text}` oder
`null`, `popupHtml()` zeigt es an.

**Der Haken – im Zweifel keine Nummer:** Eine falsch zusammengesetzte Nummer
klingelt bei Fremden. `0721 12345/46` oder eine Nummer ohne Vorwahl fällt
deshalb weg, statt geraten zu werden. Weil die echten Schreibweisen erst der Scan
zeigt, liegt der Rohtext in der DB: Regeln lassen sich nachbessern und sofort
neu exportieren.

**Der Preis:** Eine in OSM gelöschte Nummer bleibt in alten Commits stehen; das
sagt [`DATENSCHUTZ.md`](../DATENSCHUTZ.md) offen. Vermeidbare Kopien gibt es
nicht: kein Eintrag in `changes`, und `REMOVED` leert die Spalte.

**Geprüft:** 80 Unittests grün · ohne Nummern alle 888 Popups gleich wie vorher
(drei Uhrzeiten) · mit erfundenen Nummern bei 360 und 1280 px mit echtem Leaflet:
sichtbar, treffbar, Tabfolge, Umbruch, entschärfte Sonderzeichen · Screenshots
**vor** dieser Doku abgenommen. `CACHE_VERSION` → `v16`.

**Noch nicht bestätigt:** Abdeckung und echte Schreibweisen. Beides zeigt erst
der erste Scan mit der neuen Spalte.

## Popup: Aktionen zuerst ✅

**Was:** „Zur Website" und „📞 Anrufen" sind 44 px hohe Knöpfe direkt unter Name und
Adresse. Darunter steht „🟢 Jetzt geöffnet bis 23:00 Uhr", ein Tipp darauf öffnet
die Wochentabelle. Lücken bei Lieferung und Abholung teilen sich ein gestricheltes
„… unbekannt", „⚑ Falsche Angabe melden" steht klein und grau am Ende.
Ausgearbeitet in [A-10](./anforderungen/A-10-popup-aktionen-zuerst.md); R11, F2 und
F7a aus dem Backlog sind damit erledigt.

**Warum so:** Im Standardfilter haben alle Treffer offen, deshalb kommt die Aktion
vor dem Zustand. Und weil die Knöpfe vor der aufklappbaren Zeile stehen, bleibt der
Weg aus der Ergebnisliste bei einem Tab
([ADR-013](./entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)).
Gefüllt ist die Website, nicht der Anruf: Sie funktioniert auf jedem Gerät, `tel:`
am Desktop oft nicht.

**Der Haken:** Leaflet misst ein Popup nur beim Öffnen und verankert es unten.
Drei Folgen, alle nur mit echtem Leaflet sichtbar:

- `maxWidth: 320` meint den Inhalt. Mit Rand war das Popup 367 px breit und auf einem
  360-px-Handy samt ✕ abgeschnitten. Die Breite richtet sich jetzt nach der Karte.
- Aufgeklapptes wächst nach oben unter die Bedienzeile, also rückt die Karte nach.
  `popup.update()` hülfe nicht, es klappte alles wieder zu.
- Dieses Nachrücken löst `moveend` aus, und der Tipp ins Popup hatte die Sortiersperre
  der Liste schon aufgehoben: Die Liste hätte sich unter der Hand neu sortiert.
  Bedienung im Popup hebt die Sperre deshalb nicht mehr auf.

**Geprüft am 2026-12-22:** `offenBis()` stimmt in 425.376 Vergleichen mit einem
Minuten-Scan über `openStateAt()` überein. Alle 888 Popups bei 320, 360 und 1280 px
ohne Überlauf, geöffnet aus Karte, Liste und Feed. Screenshots vor dieser Doku
abgenommen. `CACHE_VERSION` → `v17`.

**Nicht mit echten Daten bestätigt:** wie echte Telefonnummern im Knopf aussehen. Sie
kommen erst mit dem nächsten Scan (geplant 27.12.2026).

## Datenpflege per OSM-Notiz 🚧 *gebaut, per Schalter aus*

**Was:** Steht bei einem Restaurant nicht, ob es liefert, fragt das Popup unter dem
Kennzeichen: „Liefert dieses Restaurant? Ja / Nein", danach freiwillig „Und
Abholung?". Aus den Antworten wird ein Notiztext mit OSM-Kennung und Tag. Ein
Knopf kopiert ihn und öffnet das Notiz-Formular von OpenStreetMap mit dem Marker
auf dem Restaurant. Der Wochenscan liest die offenen Notizen mit; trägt eine die
Kennung eines Restaurants, steht dort „Schon gemeldet" statt der Frage. Oben im
Panel „Diese Woche neu" zeigt ein Kasten, bei wie vielen Restaurants die
Lieferung bekannt ist. Ausgearbeitet in
[A-9](./anforderungen/A-9-datenpflege-per-osm-notiz.md); P3 „Kopier-Feedback im
Fehlerfall" ist damit erledigt.

**Warum so:** Die Seite sendet nie selbst
([ADR-018](./entscheidungen/ADR-018-osm-notiz-mensch-sendet-pipeline-liest.md)).
So bleibt „die Lieferkarte überträgt nichts" wörtlich wahr, ein Fehl-Tipp erzeugt
keine öffentliche Notiz, und die Bremse des OSM-Formulars für anonyme Notizen
greift. Der Preis: Am Handy bleibt Einfügen in ein fremdes Formular mühsam. Dank,
„schon gemeldet" und der Balken sind neutral grau, weil Grün „liefert" hieße
(ADR-009), und keine Antwort ändert einen Zustand: „unbekannt" bleibt, bis das Tag
in OpenStreetMap steht.

**Der Haken:** Nach „Ja" ist die Frage 290 px hoch. Bei 360 × 640 sind es vom Namen
bis zum Hinweis 460 px, frei sind 409 px. Vorrang haben Knopf und Hinweis; der
Name rutscht dort 51 px unter die Bedienzeile (Entscheidung der
Produktverantwortung vom 2026-12-22, der Name steht im Notiztext). Dafür misst das
Nachschieben jetzt die Oberkante der Kartenknöpfe, statt feste 60 px anzunehmen.

**Geprüft am 2026-12-22:** 104 Pipeline-Tests, darunter gescheiterte und leere
Notiz-Abfrage. 113 Browser-Prüfungen mit echtem Leaflet und echten Kacheln bei
360 × 640, 360 × 740 und 1280 × 800: Zählung 777 / 28 / 83 über alle 888 Popups,
acht Antwort-Kombinationen, Zwischenablage, Kopierfehler, Tab-Folge, und im
Netzwerkprotokoll geht nur der geöffnete Tab an `openstreetmap.org`. Screenshots
vor dieser Doku abgenommen. `CACHE_VERSION` → `v18`.

**Nicht bestätigt:** die echte Notiz-Abfrage, aus der Web-Session gesperrt. Dass die
Volltextsuche den Präfix findet, ist aus dem Quellcode der OSM-Website abgeleitet;
der Scanner filtert deshalb zusätzlich selbst. **Es wurde keine Notiz abgesendet.**

**Schalter:** `NOTIZ_FRAGE_AKTIV` in `web/index.html` steht auf `false`. Frage,
„Schon gemeldet" und Fortschrittskasten erscheinen nicht; die Meldezeile und die
Notiz-Abfrage im Wochenscan laufen. Das OSM-Formular hat die
Produktverantwortung am 2026-12-22 von Hand geprüft.

**Noch offen, bevor eingeschaltet wird:** Die Produktverantwortung kündigt den
Meldeweg im Karlsruher OSM-Forum an ([Backlog](./BACKLOG.md), „Ohne Code –
Community"). Danach: Schalter auf `true`, Test mitziehen, `CACHE_VERSION`
hochzählen.

## Standort zuerst ✅

**Was:** 📍 ist beim Öffnen ein großer Knopf „Zeig mir, was in meiner Nähe
liefert". Nach dem Tippen liegen der Standort und die bis zu drei nächsten Treffer
frei im Bild, und eine kurze Ergebniskarte nennt Anzahl, Umkreis und das nächste
Restaurant. Die Liste zählt ab dem Standort, bis man die Karte selbst bewegt.
Ausgearbeitet in [A-12](./anforderungen/A-12-standort-zuerst.md).

**Warum so:** „Beim ersten Öffnen" lässt sich ohne Speicherung nicht erkennen.
Deshalb ist der Knopf bei jedem Öffnen groß und wird durch die erste eigene
Handlung klein. Eine Begrüßungskarte hätte man bei jedem Besuch wegtippen müssen.
„In der Nähe" endet bei 5 km: An zehn Messpunkten in Karlsruhe lieferte dort
zwischen 11 und 22 Uhr immer jemand, bei 3 km war Neureut 21 % der Zeit leer.

**Der Haken:** Liefergebiete stehen nicht in den Daten. Die Texte nennen deshalb
nur Entfernungen und sagen dazu, dass nur das Restaurant weiß, ob es bis zu einem
liefert. Der frühere feste Zoom 14 zeigte am Stadtrand eine leere Karte, obwohl
5 Restaurants in 5 km lieferten; `ausschnitt()` misst jetzt, was über der Karte
liegt, und wählt den Zoom danach.

**Geprüft am 2026-12-22:** 109 Tests, 277 Browser-Prüfungen mit echtem Leaflet
(320 bis 1280 px) und simulierten Standorten. Screenshots und Handytest von der
Produktverantwortung bestätigt (Android; auf dem iPhone ungetestet).
`CACHE_VERSION` → `v19`.

## Stadtteil als Startpunkt ✅

**Was:** Wer den Standort nicht freigeben will, wählt Stadtteil oder Nachbarort:
über „oder Stadtteil wählen", über das Suchfeld oder nach einem abgelehnten
Standort. Die Karte springt hin, die Liste zählt ab dort, und eine Ergebniskarte
nennt, wie viele Restaurants **aus** dem Ort liefern und welches außerhalb am
nächsten liegt. Ausgearbeitet in
[A-13](./anforderungen/A-13-stadtteil-als-startpunkt.md).

**Warum so:** Ein Filter wäre mit „Liefert jetzt" in 11 von 27 Stadtteilen immer
leer. Deshalb ist der Ort nur der Punkt, ab dem gezählt wird; die Nachbarn bleiben
sichtbar.

**Der Haken:** Die Karlsruher Stadtteilgrenzen in OpenStreetMap gehen auf eine
private Datei ohne auffindbare Erlaubnis zurück. Verwendet werden die amtlichen
Grenzen der Stadt (CC0), einmalig als Datei im Repo
([ADR-020](./entscheidungen/ADR-020-stadtteilgrenzen-von-der-stadt.md)).

**Geprüft am 2026-12-25:** 124 Tests, 86 Browser-Prüfungen mit echtem Leaflet,
Layout von 320 bis 1280 px. Nach dem Livegang von der Produktverantwortung
auf dem Handy bestätigt; mit Screenreader ungetestet.
`CACHE_VERSION` → `v20`.
