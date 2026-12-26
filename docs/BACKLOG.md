# Backlog

Technische Aufgaben und Fixes — Verhalten bleibt gleich oder die Lösung ist
offensichtlich. **Ausgearbeitete Anforderungen** stehen in
[`anforderungen/README.md`](./anforderungen/README.md) und entstehen über den
festen [Refinement-Prozess](./PROZESS.md); die Trennlinie steht dort unter
„Anforderung oder Aufgabe? Der Test".

Stand: 2026-12-21. Reihenfolge = Priorität. Die Kürzel `R…`/`P…` stammen aus dem
UI/UX-Review vom Juli 2026 (Mobil-Screenshot, Android/Chrome, 1080 × 2340, im
Abgleich mit `web/index.html`), die Kürzel `F…` aus dem Review vom 2026-12-20
(Live-Seite in Chromium mit echtem Leaflet 1.9.4 und echten Kacheln, 390 px und
1280 px, Uhrzeit auf typische Bestellzeiten gestellt). Beide bleiben erhalten,
damit Rückfragen zuordenbar sind.

**Vor jedem Push von Pipeline-Änderungen:**
`python3 -m unittest discover -s tests -v`

## Hoch – die Pflicht-Attribution ist auf dem Handy unsichtbar ✅ erledigt

Diese drei Punkte gehören zusammen: sie betreffen alle die ODbL-pflichtige
Angabe „© OpenStreetMap-Mitwirkende" im Footer. Deshalb Vorrang vor allem
anderen — ohne sichtbare Attribution ist die Weiterverbreitung unzulässig
(siehe [ADR-001](./entscheidungen/ADR-001-openstreetmap-statt-google-places.md)).

> **Alle drei erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)**
> (2026-07-26). Die Fußzeile ist seitdem ein Struktur-Element: sie liegt immer
> im Fluss, ihre gemessene Höhe steht als `--footer-h` bereit, und Sheets wie
> Karten-Controls richten sich daran aus — geprüft ist, dass sich die Rechtecke
> von Fußzeile und offenem Sheet **nicht** überschneiden. Der Abschnitt bleibt
> als Protokoll stehen.

- [x] **R2 – `100dvh` statt `100vh`.** `body { height: 100vh }`
  (`web/index.html:49`) meint auf Android Chrome die *große* Viewport-Höhe (ohne
  URL-Leiste). Der `<footer>` mit Attribution und Datenschutz-Link liegt dadurch
  unter der Browserleiste, ebenso Leaflets eigenes Attribution-Control unten
  rechts. Fix: `height: 100dvh` mit `100vh` als Fallback davor.
  **Erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)** (2026-07-26):
  `height: 100vh` steht als Fallback vor `height: 100dvh`. Für das Overlay war
  das keine Kosmetik mehr, sondern Voraussetzung.
- [x] **R3 – `viewport-fit=cover` im Viewport-Meta.** Die
  `env(safe-area-inset-*)`-Regeln für `display-mode: standalone` wirken ohne
  `viewport-fit=cover` nicht; als installierte iOS-App klebt der Header unter
  der Statusleiste.
  **Erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)** (2026-07-26);
  die Bedienzeile und `#mapControls` rücken zusätzlich um die Safe-Area ein.
- [x] **P3 – Fußzeile zu klein.** `0.72rem` (≈ 11,5 px) ist für eine
  Pflichtangabe zu wenig – mindestens `0.8rem`.
  **Erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)** (2026-07-26):
  `0.8rem` auf allen Breiten, auf Mobil einzeilig mit Datenstand. Dass die drei
  Angaben bei 360 px nicht nebeneinander passen, ist dort gemessen und der
  Datenschutz-Link deshalb ins Sheet gewandert.

## Mittel – Bedienbarkeit, Struktur, Performance

- [x] **R4 – Suchfeld ohne Label, Text abgeschnitten.** Das
  `<input type="search">` hat nur ein `placeholder` (kein `<label>`/`aria-label`)
  – assistiv also namenlos. Sichtbar ist außerdem nur „Restaurant oder Adresse
  sucl", weil `flex: 1 1 200px` (`web/index.html:71`) neben der Checkbox
  zerdrückt wird. Unter 640 px sollte die Suche eine eigene, volle Zeile bekommen.
  **Erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)** (2026-07-26):
  `aria-label="Restaurant oder Adresse suchen"`, und das Feld ist unter 640 px
  auf 181,3 px von 393 px gewachsen (vorher 251 px geteilt mit Chips und
  Reset-Chip in derselben Zeile). Die Flex-Basis ist `8rem` statt `auto` — mit
  `auto` bricht die Zeile schon bei 393 px um.
- [x] **R5 – Trefferzahl wird nicht angekündigt, 0 Treffer sind ein Loch.**
  Erledigt mit [A-1](./anforderungen/A-1-standardfilter-entschaerfen.md):
  `#count` hat `role="status"` + `aria-live="polite"`, und bei null Treffern
  erscheint `#empty` mit „Alle Restaurants zeigen" statt einer stumm leeren
  Karte. Der neue Standardfilter „Liefert jetzt" hat null Treffer zum
  Regelfall gemacht (nachts liefert niemand) – ohne Leerzustand wäre er nicht
  vertretbar gewesen.
- [x] **F1 – Leaflets Zoom-Knöpfe und Attribution liegen über dem offenen
  Filter-Sheet.** Unter 640 px malt Leaflet sein Zoom-Control und die
  Attribution **über** das Sheet. Gemessen am 2026-12-20 bei 390 px mit echtem
  Leaflet 1.9.4: sie verdecken 2176 px² bzw. 4216 px² der Sheet-Fläche, bei
  360 px ebenso. Der Knopf „✕ Alle zeigen" ist in seiner Mitte nicht antippbar,
  denn dort liegt die Attribution, und ein Tipp trifft deren Link. Ursache:
  `#filterPanel` steckt im `header` (`position: fixed`, `z-index: 950`) und
  bleibt in dessen Stapelkontext, Leaflets `.leaflet-top`/`.leaflet-bottom`
  tragen `z-index: 1000`, und `#map` bildet keinen eigenen Stapelkontext.
  **Fix geprüft:** `#map { isolation: isolate; }` hält Leaflets z-Indizes im
  Kartencontainer. Bei 390 und 360 px liegt das Sheet damit vollständig oben,
  „Alle zeigen" ist antippbar, und bei geschlossenem Sheet bleiben Zoom,
  Attribution, Bedienzeile und Fußzeile erreichbar. Auf dem Desktop beseitigt
  derselbe Fix eine zweite Überdeckung: dort lag die Attribution über dem
  unteren Rand des offenen Feed-Panels.
  **Davon unabhängig, nur auf dem Desktop:** der Knopf „📍 In meiner Nähe"
  (`#mapControls`, `z-index: 930`) liegt mit seiner ganzen Fläche (153 × 44 px)
  über der unteren rechten Ecke des offenen Feed-Panels (`#feed`,
  `z-index: 900`), gemessen bei 800, 1024, 1280 und 1440 px. Das löst
  `isolation` nicht, weil beide Geschwister von `#map` sind: das Panel muss über
  `#mapControls` liegen oder oberhalb davon enden. Den Leaflet-Teil kann der
  `L`-Stub nicht zeigen, weil er kein `leaflet.css` lädt. Prüfen mit
  `elementFromPoint` in beiden Layout-Pfaden.
  **Erledigt am 2026-12-20:** `#map { isolation: isolate; }` wie geprüft; der
  Desktop-Feed endet jetzt oberhalb von `#mapControls` (gemessene Höhe
  `--knoepfe-h`) und wächst höchstens bis zur Oberkante der Karte
  (`--karte-oben`), beides setzt `measureChrome()`. Vorher nachgemessen mit
  echtem Leaflet: 6392 px² verdeckt bei 360 und 390 px (2176 + 4216, wie
  oben), 9238 px² auf dem Desktop bei 800, 1024, 1280 und 1440 px. Nachher
  **0 px²** in allen sieben Breiten; „✕ Alle zeigen", Zoom, Attribution,
  „In meiner Nähe", Suche und Fußzeilenlink treffen per `elementFromPoint`
  sich selbst.
- [x] **F4 – Die Suche scheitert still am unsichtbaren Standardfilter.** Bei
  aktivem „Liefert jetzt" sucht das Feld nur unter den gerade liefernden
  Restaurants. Am 2026-12-20 ergab „Ali Baba" (in den Daten vorhanden,
  Lieferung unbekannt) **0 Treffer**, und der Leerzustand sprach von Lieferung
  („Gerade liefert kein erfasstes Restaurant …"), weil `updateEmptyState()` den
  Text allein an `f.delivery && f.open` hängt und die Suche nicht beachtet. Der
  Ausweg „Alle Restaurants zeigen" ruft `clearFilters()` auf, das auch
  `$search.value = ""` setzt: danach ist der Suchbegriff weg, und die Karte
  zeigt alle 888 statt „Ali Baba". Fix: bei Suchtext und 0 Treffern den
  wirklichen Grund nennen und „In allen 888 suchen" anbieten (Filter aus,
  Suchtext bleibt, die Zahl aus den Daten). Dafür brauchen `#emptyReset` und
  `#resetFilters` getrennte Wege, oder `clearFilters()` lässt die Suche stehen.
  **Erledigt am 2026-12-20** mit getrennten Wegen: `updateEmptyState()`
  unterscheidet drei Fälle und setzt `#emptyReset` passend. Mit Suchtext und
  Filtern nennt der Text die Filter beim Namen und zählt die Treffer ohne
  Filter („Keine Treffer für „Ali Baba“ mit „Lieferung“ und „Jetzt
  geöffnet“. Ohne Filter passen 2 Restaurants.“); der Knopf „In allen 888
  suchen" schaltet nur die Filter ab, der Suchtext bleibt, der Fokus geht
  zurück ins Suchfeld. Findet die Suche auch ohne Filter nichts, heißt der
  Knopf „Suche leeren" und lässt die Filter stehen. Ohne Suchtext bleibt es
  bei „Alle Restaurants zeigen" (`clearFilters()`), und „✕ Alle zeigen" im
  Filterbereich löscht die Suche weiter mit. Die Suchlogik steht dafür einmal
  in `matchesSearch()`, nicht zweimal. Nebenbei rechnet der
  Leerzustandstext seine Quote jetzt aus den Daten (Teil von F6, siehe dort).
- [x] **F5 – Das Suchfeld verspricht „Adresse", vergleicht aber nur Text.** Auf
  dem Handy ist der Platzhalter abgeschnitten: von „Restaurant oder Adresse
  suchen …" (241 px) sind 160 px sichtbar, also „Restaurant ode…". Die Suche
  vergleicht nur Name und Adresstext. Ohne Filter findet „Durlach" 11
  Restaurants, 9 davon an der Durlacher Allee und damit nicht in Durlach, aber
  nur 2 der 47 mit PLZ 76227. 217 Restaurants (24 %) haben gar keine Adresse.
  Diese Aufgabe betrifft nur den Text: ein Platzhalter, der ganz sichtbar ist
  und nichts verspricht, was die Suche nicht hält (z. B. „Name oder Straße");
  das `aria-label` aus R4 mitziehen. Die eigentliche Lösung, Stadtteile, steht
  als [A-13](./anforderungen/A-13-stadtteil-als-startpunkt.md) bereit; wird A-13
  gebaut, ist F5 miterledigt.
  **Erledigt am 2026-12-25** mit A-13: „Durlach" lässt sich als Ort wählen, der
  Platzhalter heißt am Handy „Suchen …", sonst „Name, Straße oder Stadtteil".
- [x] **R14 – `alert()` für Geolocation-Fehler ersetzen.** `locateMe()` nutzt
  zwei `alert()` (`web/index.html:899` und `:912`); der Banner-Mechanismus
  (`showBanner`) existiert bereits.
  **Erledigt am 2026-12-22** mit [A-12](./anforderungen/A-12-standort-zuerst.md):
  Die Meldung steht in der Ergebniskarte, nicht im Banner.
- [ ] **R8 – Der Pitch verschwindet nach dem Laden.** `$meta` wird von
  „Restaurants mit eigenem Lieferservice – direkt bestellen, ohne
  Provisions-Plattformen" auf „883 Restaurants · zuletzt aktualisiert am …"
  überschrieben; die Anzahl steht damit doppelt (Sub-Zeile + `#count`). Claim
  stehen lassen, Datum in die Fußzeile oder hinter ein „ⓘ".
  **Auf Mobil erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)**
  (2026-07-26): Titel und Claim sind unter 640 px absichtlich weg
  (Entscheidung 2), das Datum steht in der Fußzeile (Entscheidung 4). **Für
  Desktop bleibt der Punkt offen** — dort überschreibt `$meta` weiter den Claim
  und die Anzahl steht doppelt (Sub-Zeile + `#count`).
- [x] **F2 – Der Bestell-Link im Popup ist Leaflet-Blau statt `--aktion`.**
  `.popup-link` setzt `color: var(--aktion)` mit der Spezifität (0,1,0) und
  verliert gegen Leaflets `.leaflet-container a { color: #0078A8 }` (0,1,1).
  Gemessen am 2026-12-20 mit echtem `leaflet.css`: „Zur Website & bestellen →"
  und „📋 Text kopieren & OSM-Notiz öffnen" sind `rgb(0, 120, 168)`, „⚑ Falsche
  Angabe melden" (ein `<summary>`, kein `<a>`) ist `--aktion`
  (`rgb(184, 53, 47)`). Die Nebenaktion wirkt dadurch lauter als die
  Hauptaktion, und die wichtigste Fläche im Popup trägt einen Farbwert, der nicht
  aus `:root` kommt
  ([ADR-009](./entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md)).
  Fix: den Selektor anheben, z. B. `.leaflet-container .popup-link`. **Nur
  zusammen mit R11 umsetzen:** allein behoben entstünde genau der Zustand, den
  R11 beschreibt. Der `L`-Stub lädt kein `leaflet.css` und kann das nicht
  zeigen.
  **Erledigt am 2026-12-22** mit [A-10](./anforderungen/A-10-popup-aktionen-zuerst.md).
- [x] **R11 – Popup hat zwei rote Primäraktionen.** „Zur Website & bestellen →"
  und „⚑ Falsche Angabe melden" sind beide `var(--aktion)` (bis A-4:
  `var(--accent)`), fett, gleich groß und stehen direkt untereinander. Die
  Bestellaktion als gefüllter Button, den Melde-Link klein und `--muted` unter
  die Fakten. Von A-3 ausdrücklich **nicht** angefasst.
  *Korrektur vom 2026-12-20 (Befund F2): Im Code stimmt die Beschreibung, auf
  dem Bildschirm nicht. Der Bestell-Link ist Leaflet-Blau, rot ist nur „⚑
  Falsche Angabe melden". Die Hierarchie ist also nicht doppelt, sondern
  verkehrt herum. Der Vorschlag bleibt richtig; F2 und R11 gehören in einen
  Schritt. Den größeren Umbau des Popups beschreibt die Idee A-10 in
  [`anforderungen/README.md`](./anforderungen/README.md).*
  **Erledigt am 2026-12-22** mit [A-10](./anforderungen/A-10-popup-aktionen-zuerst.md).
- [x] **R7 – Suche drosseln, Popups faul bauen.** Erledigt mit
  [A-1](./anforderungen/A-1-standardfilter-entschaerfen.md): 150 ms Debounce auf
  das Suchfeld, `bindPopup(() => popupHtml(r))` statt vorab gebautem HTML samt
  `openStateNow()`-Parsing. Ohne Filter zeichnet `render()` damit 883 Marker in
  ~197 ms (gemessen mit `L`-Stub). Clustering/Canvas bleibt
  [A-6](./anforderungen/A-6-clustering-oder-canvas.md) – durch den engen Default
  aber nur noch „nice to have". *A-6 ist am 2026-12-20 verworfen
  ([ADR-014](./entscheidungen/ADR-014-kein-clustering-liste-traegt-die-weite-ansicht.md)):
  ohne Filter darf die Karte langsamer sein, die weite Ansicht trägt die
  Ergebnisliste.*
  *Nachgemessen am 2026-07-26 mit
  [A-5](./anforderungen/A-5-pins-nach-zustand.md) (885 Restaurants, `L`-Stub,
  Median aus 20 Durchläufen nach 20 Aufwärmrunden, wiederholt in 5 Läufen): ohne Filter **5,6 ms**,
  mit Standardfilter **0,8 ms** – vorher 0,4 bzw. 4,2 ms. Die Pins brauchen den
  Öffnungszustand jedes Markers; bezahlt wird das dadurch, dass `berlinNow()` den
  `Intl.DateTimeFormat` nur noch einmal baut (ohne diese Änderung 62,9 ms) und
  die Zeitauswertung hinter den billigen Filtern steht. Die 197 ms von damals
  sind mit dieser Methode nicht vergleichbar – sie wurden ohne Aufwärmrunden
  gemessen.*
  *Nochmals nachgemessen am selben Tag nach dem Rückbau der Zustands-Pins
  ([ADR-011](./entscheidungen/ADR-011-pins-wieder-einheitlich.md)): mit
  Standardfilter **0,60 ms**. Beide Tempo-Änderungen sind absichtlich geblieben —
  der einmal gebaute `Intl.DateTimeFormat` und die späte Zeitauswertung, jetzt
  zusätzlich über `f.open` kurzgeschlossen, weil nur noch der Filter das Ergebnis
  braucht. Zurückgenommen wurde die Optik, nicht die Technik.*
  *Wichtige Einordnung, ergänzt am 2026-07-26 bei der Verfeinerung von
  [A-6](./anforderungen/A-6-clustering-oder-canvas.md): **alle Zahlen oben
  (197 ms, 5,6 ms, 0,8 ms, 0,60 ms) sind mit dem `L`-Stub gemessen und enthalten
  kein DOM.** Als Messung des JavaScript-Anteils sind sie korrekt und bleiben
  stehen; eine Aussage über Flüssigkeit tragen sie nicht, weil das Erzeugen der
  Marker-Knoten den Löwenanteil ausmacht. Gegen echtes Leaflet 1.9.4 (lokal aus
  der npm-Registry, Handy-Viewport): **3,3 ms** im Standardfilter und **116 ms**
  bei 885 Markern — bei 4× CPU-Drosselung 386 ms und 9 von 12 Frames über
  100 ms.*

- [x] **F6 – Anteile und Zahlen im UI aus den Daten rechnen, nicht hart schreiben.**
  Die beiden Filter-Hinweise nennen „nur 7 % sind überhaupt getaggt" und
  „(26 % getaggt)", der Leerzustand „bei 87 % der Läden". ~~Am 2026-07-26
  nachgerechnet sind **alle drei noch korrekt** (64/885 = 7,2 % · 238/885 =
  26,9 % · 774/885 = 87,5 %)~~ – sie stehen aber fest im deutschen Text und
  veralten beim nächsten Scan still. Laut `CLAUDE.md` gehört jede den Nutzern
  gezeigte Quote in Code, der sie aus der geladenen `restaurants.json` rechnet.
  Kleine Aufgabe, kein Verhaltenswechsel.
  *Korrektur vom 2026-12-20 (Befund F6): Die Nachrechnung vom Juli stimmte nur
  für den Leerzustand. 64 und 238 waren die Restaurants mit „ja", nicht die
  getaggten; getaggt waren damals 111/885 = 12,5 % (Lieferung) und 246/885 =
  27,8 % (Abholung). „Nur 7 % sind überhaupt getaggt" war also schon im Juli
  falsch und widerspricht dem eigenen Leerzustand („bei 87 % … gar nicht
  hinterlegt"): 7 und 87 ergeben keine 100. Stand 2026-12-20 bei 888
  Restaurants: Lieferung getaggt 111 = 12,5 % (davon „ja" 67 = 7,5 %), Abholung
  getaggt 251 = 28,3 % („ja" 243 = 27,4 %), Lieferung unbekannt 777 = 87,5 %.
  Das UI zeigt heute also eine falsche Zahl, nicht nur eine veraltete. Beim
  Umbau auch den Wortlaut klären: „getaggt" oder „als liefernd eingetragen".*
  *Teilweise erledigt am 2026-12-20 mit F4: der Leerzustand rechnet „bei
  88 % der Läden" jetzt aus den Daten (777/888 = 87,5 %, gerundet). Offen
  sind die beiden Filter-Hinweise.*
  **Erledigt am 2026-12-21.** Nachgemessen gegen `web/restaurants.json`
  (`generatedAt` 2026-12-20, 888 Restaurants) — unverändert zum Befund vom
  Vortag: Lieferung „ja" 67 (7,5 %), getaggt 111 (12,5 %), nicht eingetragen
  777 (87,5 %); Abholung „ja" 243 (27,4 %), getaggt 251 (28,3 %), nicht
  eingetragen 637 (71,7 %). Die Hinweise nennen jetzt die Zahl, **die der Chip
  durchlässt** („ja"), und die nicht eingetragenen — „getaggt" kommt nicht mehr
  vor, weil es „ja" und „nein" vermischt und für den Filter nichts aussagt:
  > Nur Restaurants, die in OpenStreetMap ausdrücklich als liefernd eingetragen
  > sind: 67 von 888 (8 %). „Unbekannt" ist kein Nein – bei 777 (88 %) steht
  > dort gar nicht, ob sie liefern.

  > Nur Restaurants, die in OpenStreetMap ausdrücklich Abholung anbieten: 243
  > von 888 (27 %). Bei 637 (72 %) steht dort gar nichts dazu.

  `filterHinweise()` setzt die Texte nach dem Laden, `prozent()` rundet für
  Hinweise und Leerzustand gemeinsam (nie „0 %" für einen echten Rest → „unter
  1 %", nie „100 %" für „fast alle" → „über 99 %", geschütztes Leerzeichen vor
  „%"). Ohne Daten (leere Liste, Ladefehler) bleibt der Satz ohne Zahl stehen,
  kein „NaN %". Geprüft mit echtem Leaflet: Trefferzahl nur Lieferung = 67, nur
  Abholung = 243 (= die genannten Zahlen, Filter unverändert); synthetische
  Fixture 1/300 → „unter 1 %", 299/300 → „über 99 %"; Screenshots bei 360 px
  (Filter-Sheet) und 1280 px (Leiste; dort sind die Hinweise wie bisher
  ausgeblendet). `CACHE_VERSION` v13 → v14.

Die beiden folgenden Punkte gehören zusammen: sie stammen aus derselben
Rückfrage vom 2026-08-03 („Die drei neuen Restaurants wurden schon beim
vorherigen Scan angezeigt. Gibt es keine neuen?") und betreffen beide den
„Diese Woche neu"-Feed. Der Befund war: **doch, es gab keine neuen** — Scan #7
(`2026-08-02T08:24:28Z`, `full`, 885 Treffer) hat **null** Zeilen in `changes`
geschrieben. Das Panel zeigte trotzdem die vier Änderungen vom 26.07., und zwar
weil sie um **1 min 59 s** im Fenster lagen. Das ist kein Anzeigefehler,
sondern ein Zufall, der wie ein Hängenbleiben aussieht.

- [x] **Feed-Fenster an der Scan-Grenze ausrichten statt an „minus 7 Tage".**
  `build_feed()` (`export.py`) rechnet `since = MAX(scan_runs.started_at) −
  FEED_WINDOW_DAYS`, also ein starres 7-Tage-Fenster ab dem jüngsten Scan. Weil
  der Sonntags-Workflow von Woche zu Woche um Minuten versetzt startet,
  entscheidet der Zufall, ob die Änderungen der Vorwoche ein zweites Mal
  auftauchen: gemessen am 2026-08-03 lag `since` auf
  `2026-07-26T08:24:28.402985+00:00`, die vier Änderungen des Vorwochen-Scans
  auf `2026-07-26T08:26:27.839149+00:00` — **1 min 59 s** innerhalb. Zwei
  Minuten später gestartet, und das Panel wäre leer gewesen. Fix: die Grenze aus
  `scan_runs` selbst nehmen (Änderungen **seit dem vorletzten Scan**), dann ist
  „Diese Woche neu" wörtlich wahr und von der Startzeit unabhängig.
  **Fallstrick:** `scan_runs` enthält nicht nur Wochenläufe – am 2026-07-20
  stehen drei Läufe an einem Tag (Einrichtung), zwei davon 15 Minuten
  auseinander. „Vorletzter Scan" wäre dort ein 15-Minuten-Fenster. Die Grenze
  braucht also eine Untergrenze (z. B. `max(vorletzter Scan, jüngster Scan −
  7 Tage)`) oder eine Beschränkung auf Läufe, die mindestens einen Tag
  auseinander liegen. `windowDays` in der JSON und `#feedRange` im Frontend
  zeigen das Fenster schon an und müssen mitwandern. Pipeline-Änderung – vorher
  `python3 -m unittest discover -s tests -v`, `build_feed()` ist dort abgedeckt.
  **Erledigt am 2026-12-21** ([`UMGESETZT.md`](./UMGESETZT.md)): verglichen wird
  mit dem jüngsten Scan, der **mindestens 6 Tage** vor dem letzten liegt. Beide
  Vorschläge oben sind verworfen: `max(vorletzter Scan, −7 Tage)` ergäbe am
  2026-07-20 gerade das 15-Minuten-Fenster, und mit nur einem Tag Abstand
  verschwänden die Sonntagsmeldungen nach einem Zusatz-Scan unter der Woche.
- [x] **Leeren Scan sichtbar machen, statt stillschweigend die Vorwoche zu
  zeigen.** Ein Leerzustand existiert (`web/index.html:1441-1446`), greift aber
  nur bei `total === 0` – im beobachteten Fall (`total: 4`, alle vier vom
  Vortermin) also gerade nicht. Nötig ist ein Hinweis über der Liste, der den
  *jüngsten* Scan benennt, wenn er nichts gefunden hat: „Beim Scan am 2.8. gab
  es keine Änderungen." Dazu gehört, dass die Zählpille am Feed-Knopf
  (`counts.NEW`, hier `3`) nicht mehr Neuigkeit signalisiert, als es gibt – sie
  war der Auslöser der Rückfrage. Außerdem ist der Text des bestehenden
  Leerzustands sachlich falsch: „Seit dem **letzten Scan** gab es keine
  Änderungen" beschreibt ein Fenster, das `build_feed()` nicht verwendet (es
  sind 7 Tage). Beide Sätze auf dieselbe Grenze beziehen wie der Punkt darüber.
  Braucht in der JSON den Zeitpunkt des jüngsten Scans; `generatedAt` ist der
  Export-Zeitpunkt, nicht der Scan.
  **Erledigt am 2026-12-21:** Leerzustand und Hinweis über der Liste nennen den
  jüngsten Scan mit Datum. Ein neues JSON-Feld war nicht nötig, `feed.until`
  *ist* dieser Zeitpunkt. Die Pille zählt nur noch das bereinigte Fenster.

Ein dritter Feed-Fehler kam mit dem Review vom 2026-12-20 dazu. Er hängt nicht
am Zeitfenster, sondern daran, was „neu" bedeutet:

- [x] **F3 – Neu gezeichnete Restaurants erscheinen zugleich als „neu" und als
  „nicht mehr da".** Zeichnet jemand ein Restaurant in OSM neu, etwa als Fläche
  statt als Punkt, bekommt es eine neue `place_id`. Der volle Scan schreibt dann
  `NEW` für die neue und `REMOVED` für die alte ID. Seit Juli sind **5 von 31**
  nicht-initialen `NEW` solche Phantom-Paare (gleicher Name, derselbe Scan,
  1–6 m Abstand): `[pizza]werk` (2026-08-09, way → way), `gigi.` (2026-09-13,
  node → node), `33 Mersin Tantuni` (2026-11-15, node → way) sowie
  `Böckels Beste` (node → way) und `Fischerheim Eggenstein` (way → node), beide
  2026-12-20. Diese Woche zeigt die Zählpille am Feed-Knopf deshalb „4", wirklich
  neu ist **eines** (Wegahta): zwei der vier sind Phantome, „Lotus" ist ein
  Überhang aus dem Scan vom 13.12. um 20:58 UTC (siehe Feed-Fenster oben).
  Vorschlag: ein `NEW` und ein `REMOVED` aus demselben Scan mit gleichem Namen
  (getrimmt, ohne Groß-/Kleinschreibung) und unter 50 m Abstand gelten in
  `build_feed()` als ein Paar und fallen aus `items` **und** `counts`. `changes`
  bleibt unverändert, das Log behält die echten IDs. Ein neuer Änderungstyp ist
  dafür nicht nötig; er müsste sonst auch in `FEED_TYPE_ORDER` und `FEED_GROUPS`
  eingetragen werden. Grenzfall für die Tests: `[pasta]werk` wurde am 2026-08-09
  im selben Scan 4 m neben dem neuen `[pizza]werk` entfernt, hat aber einen
  anderen Namen und bleibt eine echte Meldung. Pipeline-Änderung: Tests mit
  genau diesen Fällen, vorher `python3 -m unittest discover -s tests -v`.
  **Erledigt am 2026-12-21** wie vorgeschlagen (`_redrawn_ids()`), jede Zeile
  gehört zu höchstens einem Paar. Über alle echten Scans nachgerechnet: genau
  die fünf genannten Paare fallen weg, sonst nichts. Diese Woche steht die Pille
  damit auf 1 (Wegahta). `CACHE_VERSION` v14 → v15.

- [x] **Öffnungszeiten-Parser: zwei Fälle, in denen er „geschlossen" sagt,
  obwohl offen oder unbekannt.** Gefunden am 2026-12-21 beim Messen für „öffnet
  wieder um …" und „heute"; dort bewusst **nicht** behoben, weil jede
  Parser-Änderung den Gleichheitstest alt gegen neu braucht (ADR-004, ADR-015).
  (1) **Nur „off"-Regeln:** `Tu off` und `Mo off` (2 Restaurants) ergeben für
  *alle* Tage „geschlossen", obwohl der Wert über die übrigen Tage nichts sagt —
  das verletzt „unbekannt ist nie geschlossen". Vorschlag: steht kein einziger
  Tag mit Zeiten im Wert, ist er `null`. (2) **Komma als Zusatzregel:** in OSM
  *ergänzt* eine durch „," abgetrennte Regel die vorigen, `parseOpeningHours()`
  lässt sie wie nach „;" *überschreiben*. Betroffen sind 26 Werte, in denen eine
  Komma-Regel einen Tag einer früheren Regel wiederholt, z. B.
  `Mo-Fr 11:30-15:00, Tu-Fr 18:00-22:00`: Di–Fr mittags heißt es „geschlossen",
  und die Heute-Markierung trifft nur die Abendzeile. Beide Änderungen machen
  `openStateAt()` großzügiger, also mehr „jetzt geöffnet" im Standardfilter —
  vor dem Bau die Differenz mit echter `restaurants.json` messen.
  **Erledigt am 2026-12-21**
  ([ADR-016](./entscheidungen/ADR-016-oeffnungszeiten-komma-ergaenzt-nur-off-ist-unbekannt.md),
  [`UMGESETZT.md`](./UMGESETZT.md)): „," ergänzt, bloßes „off" nach „,"
  schließt den Tag, ein Wert ohne einen Tag mit Zeiten ist `null`. Nachgezählt
  sind es **24 Werte bei 26 Restaurants**, die „26" oben zählte Restaurants.
  Standardfilter: +1 am Mo 12:00 und Mi 12:30, sonst unverändert. Die
  Heute-Markierung zieht mit: jede geltende Zeile trägt „· heute".

- [x] **Öffnungszeiten-Parser: drei ältere Abweichungen von
  `opening_hours.js`.** Beim Gegencheck für ADR-016 (alle 693 Werte × jede
  Viertelstunde einer Woche gegen npm `opening_hours@3`, nur wo unser Parser
  nicht „unbekannt" sagt) blieben 653 Zeitpunkte, an denen wir anders antworten.
  Alle bestehen schon vor ADR-016, und fast alle sagen „offen", wo die Referenz
  „geschlossen" sagt, also gegen ADR-004. (1) **Monatsbereiche werden
  übersehen:** `Apr-Sep Mo-Su 10:00-23:30` (1 Restaurant) ist bei uns auch im
  Dezember offen (378 Viertelstunden je Woche). Der Rest-Check lässt `Apr-Sep`
  durch, weil er nur Ziffern, Tageskürzel und off/closed sucht; Monatskürzel
  aufnehmen → `null`. (2) **`off` am Ende einer Zeitliste:** in
  `We-Fr 11:30-15:00, 17:00-21:00 off` gilt das `off` nach Spezifikation für
  die ganze Regel, `parseIntervals()` streicht nur den letzten Bereich
  (2 Werte, 48 Viertelstunden). Mehrdeutig, also `null`. (3) **Über
  Mitternacht nach „;":** `opening_hours.js` lässt eine spätere „;"-Regel den
  Ausläufer des Vortags abschneiden (`Mo-Sa 07:00-01:00; Su 07:00-23:00` → So
  00:00–01:00 zu). ~20 Werte, nur 0–5 Uhr. Wörtlich nach Spezifikation, aber
  kaum so gemeint; vor einer Änderung klären, ob wir dem folgen wollen. Jede
  Änderung braucht den Gleichheitstest alt gegen neu (ADR-015, ADR-016).
  **Erledigt am 2026-12-21**
  ([ADR-017](./entscheidungen/ADR-017-oeffnungszeiten-nacht-gehoert-zum-vortag.md),
  [`UMGESETZT.md`](./UMGESETZT.md)): (1) und (2) ergeben jetzt `null`, (3)
  bleibt nach Entscheidung der Produktverantwortung bewusst wie bisher (die
  Nacht gehört zum Vortag). Nachgemessen: (2) ändert 1.344 Viertelstunden (die
  48 waren nur die Abweichungen zur Referenz), weil der ganze Wert `null` wird,
  nicht nur die Regel; dabei fällt der
  Lieferdienst Enzo's Pizza ganz aus „Liefert jetzt" (Di 12:00 47 → 46,
  Sa 19:00 58 → 57). (3) sind 22 Werte und 223 Viertelstunden. Abweichungen zur
  Referenz 653 → 227, alle aus Klasse (3) bis auf 4 Zeitpunkte, an denen wir
  vorsichtiger antworten.

## Niedrig – Feinschliff

- [x] **F7a – „& bestellen" nur dort, wo man bestellen kann.** Das Popup
  beschriftet jede Website mit „Zur Website & bestellen →", auch ohne jeden
  Hinweis auf eine Bestellmöglichkeit: von 534 Restaurants mit Website sind 448
  bei der Lieferung „unbekannt" und 28 als „kein Lieferservice" eingetragen.
  „& bestellen" nur bei `delivery === true` oder `takeaway === true` zeigen (das
  sind 166 der 534), sonst „Zur Website →".
  **Erledigt am 2026-12-22** mit [A-10](./anforderungen/A-10-popup-aktionen-zuerst.md).
- [ ] **Leaflet-Bedienelemente auf 44 px bringen.** Seit A-3 sind alle eigenen
  Bedienelemente 44 px groß. Leaflets Zoom-Knöpfe messen 30 × 30 px, das ✕ im
  Popup 24 × 24 px (gemessen am 2026-12-20 bei 390 px mit echtem Leaflet; aus
  dem Design-Teil desselben Reviews). Unter 640 px per CSS auf 44 px heben
  (`.leaflet-touch .leaflet-bar a`, `.leaflet-popup-close-button`); die
  Selektoren brauchen genug Spezifität gegen `leaflet.css`, siehe F2.
- [ ] **Helle 1-px-Linien zwischen Kachelreihen (Desktop).** Auf den
  A-2-Screenshots vom 2026-12-20 (1280 × 800, `deviceScaleFactor: 2`, echte
  Kacheln) liegen über die ganze Kartenbreite zwei aufgehellte Gerätepixel-Zeilen
  im Abstand von genau 512 Gerätepixeln (= 256 CSS-px, eine Kachelhöhe) — mittlere
  Helligkeit 241 bzw. 244 gegen 206–211 der Nachbarzeilen. **Nicht durch A-2
  oder F1:** sie stehen an denselben Stellen auf dem Stand vor beiden und auch
  mit `isolation: auto`. Vermutung, ungeprüft: `#map` beginnt auf dem Desktop
  bei einer krummen Höhe (Kopfzeile 102,95 px), und Chromium rundet die
  Kachelkanten beim Zusammensetzen auseinander. Erst klären, ob das auf echten
  Geräten mit Faktor 2 überhaupt sichtbar ist, dann ggf. die Kopfhöhe ganzzahlig
  machen.
- [ ] **F7b – Kachel-Adresse ohne die Subdomains a/b/c.** `L.tileLayer` lädt von
  `https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png`. Die Tile Usage Policy der
  OSMF nennt als Adresse nur `https://tile.openstreetmap.org/{z}/{x}/{y}.png`
  (laut Websuche vom 2026-12-20; die Policy-Seite selbst war aus der Web-Session
  nicht erreichbar, den Wortlaut vor dem Umbau dort nachlesen). `TILE_HOST_RE` in
  `sw.js` erfasst beide Formen schon. `index.html` ist vorgecacht, also
  `CACHE_VERSION` erhöhen; damit fängt auch der Kachel-Cache neu an.
- [ ] **F7c – Das README verlinkt abgeschaltete Diskussionen.** Die letzte Zeile
  von `README.md` verweist auf `../../discussions`, im Repo sind Discussions aber
  abgeschaltet (`has_discussions: false`, Stand 2026-12-20). Der Link bietet
  also keinen Ort für Fragen. Entweder Discussions einschalten oder nur auf
  Issues verweisen; das entscheidet der Repo-Besitzer.

- [ ] **P3 – Emoji-Icons dekorativ auszeichnen.** 🍽️ 📍 🆕 📲 🥡 ⚑ werden
  mitgelesen und rendern plattformabhängig unterschiedlich – mindestens
  `aria-hidden="true"` auf die rein dekorativen.
  **Teilweise erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)**
  (2026-07-26): die Emoji in den *neuen* Bedienelementen (⚙ Filter, 🆕 Feed,
  📍 In meiner Nähe) sind `aria-hidden`, und die Icon-Knöpfe tragen ein
  `aria-label`. **Offen bleiben** die Emoji in den Filter-Chips (🚴 🥡 🕒), im
  `h1` (🍽️), im Install-Knopf (📲) und in den Popups (🍽️ ⚑ 🟢 🔴) — dort
  stecken sie mitten im sichtbaren Text und brauchen je einen eigenen `<span>`.
- [x] **P3 – Kopier-Feedback im Fehlerfall.** Schlägt
  `navigator.clipboard.writeText()` fehl, ändert sich am Melde-Link nichts, der
  OSM-Tab öffnet aber trotzdem – dann „Text bitte von Hand markieren" zeigen.
  *Seit dem 2026-12-22 Teil von
  [A-9](./anforderungen/A-9-datenpflege-per-osm-notiz.md) (Randfälle); wird dort
  miterledigt und hier abgehakt.* **Erledigt am 2026-12-22 mit A-9:** Unter dem
  Knopf steht „Kopieren hat nicht geklappt – bitte den Text oben markieren und
  kopieren", in der Frage und in der Meldezeile; der Text ist mit einem Tipp
  ganz markierbar.
- [x] **P3 – Fokus-Verwaltung im Feed-Panel.** Beim Öffnen wandert der Fokus
  nicht in das Panel (Escape schließt immerhin schon).
  **Erledigt mit [A-3](./anforderungen/A-3-header-umbau.md)** (2026-07-26):
  `openSheet()` setzt den Fokus auf die Sheet-Überschrift, `closeSheet()` gibt
  ihn an den Auslöser zurück – für Filter- und Feed-Sheet in einem.
- [ ] **P3 – Dark Mode fehlt.** `prefers-color-scheme: dark`; abends ist die
  Seite grell. **Die Voraussetzung steht seit A-4** (umgesetzt 2026-07-25,
  [ADR-009](./entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md)): kein
  Farbwert liegt mehr außerhalb von `:root`, die vormals 16 rohen Hex-Werte sind
  Tokens. Damit ist dieser Punkt **ein `@media`-Block, der ausschließlich `:root`
  überschreibt** – keine Suche durch alle Regeln mehr. Konkret zu überschreiben
  sind die Flächen/Text-Tokens (`--bg`, `--panel`, `--text`, `--muted`,
  `--border`, `--flaeche-hover`, `--heute-bg`) sowie die Hintergrundpaare der Zustände
  (`--zustand-*-bg`, `--status-bg`, `--hinweis-bg`); `--marke` bleibt, weil sie
  an Icons und `theme_color` hängt. Zwei Fallen: die Kontrastpaare müssen für
  dunkel **neu** gerechnet werden (die Werte aus A-4 gelten nur für hell), und
  `--auf-farbe` ist dann nicht mehr automatisch Weiß.
- [x] **„Heute" in der Öffnungszeiten-Tabelle hervorheben.** Bei „Di–Fr / Sa, So
  / Mo" muss man selbst suchen, was gerade gilt – `berlinNow()` kennt den
  Wochentag schon.
  **Erledigt am 2026-12-21** zusammen mit dem nächsten Punkt, siehe
  [UMGESETZT](./UMGESETZT.md) (Abschnitt „Öffnet wieder um …"):
  die laut Parser heute gültige Zeile trägt „· heute", ist fett und hat eine
  Fläche (`--heute-bg`).
- [x] **„Jetzt geschlossen – öffnet wieder um 16:30".** Die Intervalle sind in
  `parseIntervals()` bereits geparst; die Zusatzinfo entscheidet, ob jemand bleibt.
  Nicht selbst aus den Intervallen rechnen: [A-11](./anforderungen/A-11-leere-karte-mit-ausweg.md)
  hat dafür `openStateAt()` und `naechsteOeffnungen()` gebaut
  ([ADR-015](./entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)).
  Dieser Punkt nutzt sie dann für ein einzelnes Restaurant mit, ohne zweiten Parser.
  **Erledigt am 2026-12-21:** Popup „Öffnet wieder (morgen / am Mittwoch) um
  17:00 Uhr" als eigene Zeile unter dem Badge, Liste „geschlossen bis 18:00 Uhr",
  beides über `naechsteOeffnungen([r], at, [1])`.

## Datenqualität nachsehen

- [ ] **PRD-Abdeckungszahlen auffrischen.** `docs/PRD.md` („Abdeckungsrealität")
  nennt den Stand vom 2026-07-26 (885 Restaurants). Nachgemessen am 2026-12-20
  (aus [A-2](./anforderungen/A-2-ergebnisliste.md), dort als Aufgabe
  hierher verwiesen): **888** Restaurants · `delivery` 67 ja / 44 nein / 777
  unbekannt (12,5 % getaggt) · `takeaway` 243 / 8 / 637 (28,3 % getaggt) ·
  `cuisine` 709 · `opening_hours` 752 · Website 534 · ohne Adresse 217. Im PRD
  ändern sich nur die Zahlen, keine Aussage; die „7 %" dort meinen wie im
  Filter-Hinweis „ja", nicht „getaggt" (siehe F6).

- [x] **Küchenstil: Abdeckung prüfen.** ✅ **Erledigt — die Datenlage hat sich
  selbst geklärt.** Die `cuisine`-Pipeline ist
  [fertig](./UMGESETZT.md) („Filter nach Küchenstil"), aber in
  `data/restaurants.db` waren nach vier Scans (letzter: 2026-07-21) ~~**0 von 883**
  aktiven Restaurants getaggt~~ – während `opening_hours` bei 741 gefüllt ist. Für
  Karlsruhe sind null Küchenstil-Tags unplausibel; das deutet eher auf ein
  Pipeline-Problem als auf fehlende OSM-Daten. Der Filter bleibt so lange
  versteckt (das ist gewollt), aber der Befund gehört nachgesehen:

  ```bash
  python3 -c "import sqlite3; c=sqlite3.connect('data/restaurants.db'); \
  print(c.execute('SELECT cuisine, COUNT(*) FROM restaurants WHERE active=1 \
  GROUP BY cuisine ORDER BY 2 DESC LIMIT 20').fetchall())"
  ```

  *Nachgemessen am 2026-07-26 bei der Verfeinerung von
  [A-6](./anforderungen/A-6-clustering-oder-canvas.md), nach dem fünften Scan
  (2026-07-26): **699 von 885** aktiven Restaurants sind getaggt (79 %),
  häufigste Werte `italian` 69 · `kebab` 53 · `german` 45 · `regional` 41 ·
  `pizza` 40 · `greek` 35. Es lag **kein** Pipeline-Problem vor — `_osm_cuisine`
  hat korrekt gearbeitet, die Tags kamen mit den späteren Scans dazu. Der
  Küchenstil-Filter ist damit sichtbar, und die Zahl „0 %" in
  [`PRD.md`](./PRD.md) („Abdeckungsrealität") war überholt und ist korrigiert.*

## Ausbau von bereits Umgesetztem

Bewusst zurückgestellte Erweiterungen – jeweils erst nötig, wenn der
aktuelle Kompromiss nicht mehr reicht (eine davon inzwischen 🗑 verworfen):

- 🗑 ~~**`opening_hours.js` vendoren** (lokal, kein CDN) für die volle
  `opening_hours`-Abdeckung. Aktuell nicht nötig: ~90 % der getaggten Fälle
  wertet der eigene Mini-Parser schon eindeutig aus (siehe
  [ADR-004](./entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md)).~~
  **Verworfen am 2026-12-21.** Die Bibliothek wäre ein zweiter Parser, und
  den schließen [ADR-004](./entscheidungen/ADR-004-oeffnungszeiten-eigener-parser.md)
  und [ADR-016](./entscheidungen/ADR-016-oeffnungszeiten-komma-ergaenzt-nur-off-ist-unbekannt.md)
  ausdrücklich aus. Außerdem weichen wir inzwischen an zwei Stellen bewusst
  von ihr ab: `Tu off` ist bei uns „unbekannt" (ADR-016), und die Nacht über
  Mitternacht gehört zum Vortag
  ([ADR-017](./entscheidungen/ADR-017-oeffnungszeiten-nacht-gehoert-zum-vortag.md)).
  Eingebunden würde sie diese Lesarten zurückdrehen. Sie bleibt, was sie
  heute ist: ein Messwerkzeug aus npm, das nie ins Produkt gelangt.
- [ ] **Leaflet lokal ins Repo legen** – macht die Offline-Fähigkeit unabhängig vom
  CDN. Bisher genügt der „best effort"-Precache. (BauWatch-KA macht das schon so,
  unter `vendor/leaflet/` – dort ist es das Muster.)
- [ ] **Küchenstil-Synonyme gruppieren** (`sushi` unter `japanese`, `doner` unter
  `kebab`). Wäre Interpretation der OSM-Daten; erst sinnvoll, wenn die
  Auswahlliste zu lang wirkt.

## Ohne Code – Community

Aufgaben der Produktverantwortung, die niemand programmieren kann. Abgetrennt
aus [A-9](./anforderungen/A-9-datenpflege-per-osm-notiz.md) am 2026-12-22.

- [ ] **Meldeweg im Karlsruher OSM-Forum ankündigen** – *Bedingung für den
  Livegang von A-9.* Am 2026-12-22 zurückgestellt; bis dahin ist die Frage per
  Schalter aus (`NOTIZ_FRAGE_AKTIV` in `web/index.html`). Danach einschalten. Inhalt: was die Lieferkarte ist, dass Notizen mit
  „Lieferkarte Karlsruhe –“ beginnen und die OSM-Kennung samt gewünschtem Tag
  nennen, dass ein Mensch jede Notiz selbst im OSM-Formular absendet, und wohin
  man sich wenden kann, wenn die Notizen stören. Rückmeldungen von dort können
  Textmuster oder Umfang von A-9 noch ändern.
- [ ] **Mapping-Abend mit der Karlsruher OSM-Community.** Gemeinsam Liefer- und
  Abhol-Tags nachtragen, etwa entlang der Liste „Lieferung unbekannt, Website
  vorhanden“ (448 von 777 am 2026-12-22). Kein Termin, keine Voraussetzung für
  A-9.

---

> Diese Liste ersetzt seit 2026-07-25 `backlog/READY-FOR-DEV.md` sowie die Ideen 8
> und 9 aus `backlog/IDEEN.md` — sie sind Aufgaben, keine Anforderungen. Die
> UX-Umbauten aus derselben Datei (R6, R9, R12, R13) sind zu
> [Anforderungen](./anforderungen/README.md) geworden. **R12** ist mit
> [A-4](./anforderungen/A-4-farbsystem.md) erledigt; R2/R3/R4 kamen mit
> [A-3](./anforderungen/A-3-header-umbau.md) mit. **R13** war mit
> [A-5](./anforderungen/A-5-pins-nach-zustand.md) erledigt und ist mit deren
> Rückbau ([ADR-011](./entscheidungen/ADR-011-pins-wieder-einheitlich.md))
> ~~**wieder offen** — künftig zu lösen über
> [A-2](./anforderungen/A-2-ergebnisliste.md), nicht erneut über die Pins~~.
> **R6 und R13 sind seit dem 2026-12-20 mit
> [A-2](./anforderungen/A-2-ergebnisliste.md) erledigt:** die Ergebnisliste
> nennt die Zustände in Worten (auf dem Desktop ohne Antippen), und die Marker
> haben die Tab-Kette verlassen (897 → 10 Tab-Stopps am Handy,
> [ADR-013](./entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)).
