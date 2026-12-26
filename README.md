# Lieferkarte Karlsruhe

Kostenlose Lieferkarte für Karlsruhe: Restaurants mit eigenem Lieferservice, direkter Link zur Website – ohne Provisionen-Plattformen wie Wolt oder Uber Eats.

🗺️ **Website:** [ahirrea.github.io/lieferkarte-karlsruhe](https://ahirrea.github.io/lieferkarte-karlsruhe/)

## Was ist das?

Statt durch Wolt, Uber Eats oder anderen Apps zu bestellen (die Restaurants oft 20–30% Provision nehmen), zeigt Lieferkarte Karlsruhe direkt, welche Restaurants in Karlsruhe ihr eigenes Liefersystem haben. Ein Klick → direkt zur Restaurant-Website oder zum Bestellformular.

**Für Kunden:**
- Übersichtliche Karte statt App-Chaos
- Direkt beim Restaurant bestellen, keine Provisionen
- Zeigt beim Öffnen, was **jetzt** liefert – Filter für Lieferung, Abholung,
  Öffnungszeit und Küchenstil, teilbar als Link
- „🆕 Diese Woche": was seit dem letzten Scan neu ist oder sich geändert hat
- Als App zum Homescreen hinzufügbar, funktioniert auch offline
- Jede Woche aktualisiert

**Für Restaurants:**
- Kostenlose Listung
- Keine versteckte Provision
- Direkte Kontrolle über die eigenen Daten

## Wie nutze ich das?

1. Website öffnen: https://ahirrea.github.io/lieferkarte-karlsruhe/
2. Suche nutzen oder auf der Karte durchschauen
3. Restaurant anklicken → zur Website oder anrufen und bestellen

Die Seite hat keine Cookie-Banner, kein Tracking, keine Ads. Punkt.

### Als App aufs Handy (optional)

Die Karte lässt sich wie eine App zum Homescreen hinzufügen – ohne App-Store:

- **Android/Chrome:** Button „📲 App installieren" auf der Seite (oder Menü ⋮ →
  „App installieren").
- **iPhone/Safari:** Teilen-Symbol ⬆ → „Zum Home-Bildschirm".

Danach startet die Karte im Vollbild und funktioniert **auch ohne Netz** – dann
mit den zuletzt geladenen Daten (mit Hinweis, von wann sie sind). Gespeichert
wird alles nur lokal im Browser: keine Cookies, kein Tracking, keine Anmeldung.
Es gibt außerdem zwei App-Verknüpfungen (langes Tippen auf das Icon):
„Jetzt geöffnet" und „In meiner Nähe".

## Fehler melden? Restaurant fehlt?

**Du weißt, ob ein Restaurant liefert oder Abholung anbietet?**
→ Steht das noch nicht in den Daten, fragt das Popup danach: „Liefert dieses Restaurant? Ja / Nein". Die Seite baut daraus einen Notiztext, kopiert ihn und öffnet das Notiz-Formular von OpenStreetMap; dort einfügen und absenden, ohne Konto. Freiwillige tragen die Angabe ein, der nächste Wochenscan übernimmt sie.

**Fehler auf der Karte (falsche Adresse, Lieferstatus stimmt nicht):**
→ Im Popup „⚑ Falsche Angabe melden" (derselbe Weg über eine OSM-Notiz) oder ein [GitHub Issue öffnen](../../issues/new)

**Restaurant sollte hier sein, aber fehlt:**
→ Wenn es in OpenStreetMap eingetragen ist (mit `amenity=restaurant`/`fast_food`), wird es beim nächsten wöchentlichen Scan erfasst (normalerweise sonntags).
→ Falls es dort gar nicht gelistet ist, kann es [hier als Issue vorgeschlagen werden](../../issues/new) – oder direkt in [OpenStreetMap](https://www.openstreetmap.org) eingetragen werden.

**Du bist ein Restaurant und möchtest deine Info korrigieren?**
Aktualisiere deine Daten in OpenStreetMap (Adresse, Website, `delivery=yes` fürs Liefer-Tag) – der Scan greift die Infos von dort. Änderungen dort kommen allen Karten- und App-Diensten zugute, nicht nur dieser Seite.

## Technisches

Daten werden wöchentlich automatisch per GitHub Actions gescannt:
- **Quelle:** OpenStreetMap (Overpass API)
- **Speicher:** SQLite (im Repo)
- **Karte:** Leaflet + OpenStreetMap (kostenlos)
- **Hosting:** GitHub Pages (kostenlos)

Kosten: **0 €.** Die Overpass-API ist kostenlos, kein API-Key nötig. Und weil
OpenStreetMap unter der ODbL steht, dürfen die Daten (mit Attribution) frei
weitergegeben werden – deshalb kann das Repo öffentlich sein und die Daten
direkt ausliefern.

### Für Entwickler

Das Projekt ist **Open Source** (MIT-Lizenz) – alle Komponenten sind einsehbar:
- `scanner.py` – Overpass-Abfrage (OpenStreetMap), Change Detection
- `export.py` – JSON-Export für die Karte
- `web/index.html` – Frontend (Leaflet, Suche, Filter)
- `web/sw.js` + `web/manifest.webmanifest` – PWA (installierbar, offline-fähig)
- `tools/make_icons.py` – erzeugt die App-Icons (nur bei Design-Änderung nötig)

Vollständiges Setup: siehe [`docs/TECHNICAL.md`](docs/TECHNICAL.md)

Produktziel und Nicht-Ziele: [`docs/PRD.md`](docs/PRD.md) ·
was als Nächstes gebaut wird: [`docs/anforderungen/`](docs/anforderungen/README.md) ·
warum es so gelöst ist: [`docs/entscheidungen/`](docs/entscheidungen/README.md)

### Lokale Entwicklung / Test

```bash
# Tests (nur Standardbibliothek, keine Installation nötig)
python3 -m unittest discover -s tests -v

# Scan + Vorschau
python3 scanner.py            # Voll-Scan über Overpass (ein Request, kein Key)
python3 export.py
cd web && python3 -m http.server 8000
# -> http://localhost:8000
```

## Attribution & Datenschutz

**Datenschutz:**
- Keine Cookies, kein Tracking
- Geolocation nur im Browser, nicht serverseitig
- Keine Formulare, keine Datenerfassung

**Datenquellen:**
- Restaurants & Lieferstatus: © [OpenStreetMap](https://www.openstreetmap.org/copyright)-Mitwirkende (ODbL)
- Kartenkacheln: © [OpenStreetMap](https://www.openstreetmap.org/copyright)-Mitwirkende (ODbL)
- Kartensoftware: Leaflet (BSD-2-Clause)

**Datenschutz & Hinweise:**
→ [siehe hier](DATENSCHUTZ.md)

## Lizenz

MIT – du darfst den Code nutzen, ändern und weitergeben. Siehe [`LICENSE`](LICENSE).

## Roadmap (Karlsruhe)

Die Doku liegt in [`docs/`](docs/PRD.md):

| Was | Wo |
|---|---|
| Produktziel, Ziele, **Nicht-Ziele** | [`docs/PRD.md`](docs/PRD.md) |
| Was als Nächstes gebaut wird (Status lebt dort) | [`docs/anforderungen/`](docs/anforderungen/README.md) |
| Warum es so gelöst ist (ADRs, append-only) | [`docs/entscheidungen/`](docs/entscheidungen/README.md) |
| Technische Aufgaben und Fixes | [`docs/BACKLOG.md`](docs/BACKLOG.md) |
| Was schon umgesetzt ist, mit Begründung | [`docs/UMGESETZT.md`](docs/UMGESETZT.md) |
| Von der Idee zur umsetzungsreifen Anforderung | [`docs/PROZESS.md`](docs/PROZESS.md) |

**Bereits umgesetzt:**

- [x] Öffnungszeiten im Popup + „jetzt geöffnet"-Anzeige und -Filter (siehe
  [`docs/UMGESETZT.md`](docs/UMGESETZT.md))
- [x] „In meiner Nähe"-Button (zentriert die Karte auf den eigenen Standort)
- [x] Filter nach Küchenstil (Pizza, Thai, Burger, …) – OSM-Tag `cuisine` läuft
  durch die komplette Pipeline (siehe [`docs/UMGESETZT.md`](docs/UMGESETZT.md)). Die
  Auswahlliste baut sich aus den vorhandenen Daten und bleibt versteckt, solange
  kein Restaurant getaggt ist – die Werte füllt der nächste wöchentliche Scan.
- [x] Änderungs-Feed („Diese Woche neu …") – Knopf „🆕 Diese Woche" öffnet die
  Änderungen seit dem Scan der Vorwoche, gruppiert nach Art; ein Klick springt zum
  Restaurant auf der Karte (siehe [`docs/UMGESETZT.md`](docs/UMGESETZT.md))
- [x] **PWA (zum Homescreen hinzufügen)** – Manifest, Icons, Service Worker mit
  Offline-Betrieb und Update-Hinweis (siehe [`docs/UMGESETZT.md`](docs/UMGESETZT.md)
  und [`docs/TECHNICAL.md`](docs/TECHNICAL.md))

- [x] **Standardfilter „Liefert jetzt"** – die Karte startet mit dem, was gerade
  liefert (Lieferung **und** jetzt geöffnet), statt mit allem, was irgendwann
  liefert. Dazu Filter-Chips, ein eigener Abholung-Filter, „unbekannt" als
  sichtbarer dritter Zustand und teilbare Filter-Links. Entscheidung samt
  verworfener Alternativen:
  [`ADR-007`](docs/entscheidungen/ADR-007-standardfilter-liefert-jetzt.md) und
  [`docs/anforderungen/A-1`](docs/anforderungen/A-1-standardfilter-entschaerfen.md).

- [x] **Farbsystem entflochten** – Marke, Interaktion und Datenzustand haben je
  eigene Farbtokens; „geschlossen" ist Slate statt Rot, „unbekannt" ein
  gestrichelter Umriss
  ([`ADR-009`](docs/entscheidungen/ADR-009-farbrollen-marke-aktion-zustand.md)).
- [x] **Karte im Vollbild** – unter 640 px liegt die Bedienung als eine Zeile
  über der Karte, Filter und Feed sind Bottom Sheets; die Karte wuchs von 70,9 %
  auf 96,6 % des Bildschirms
  ([`ADR-008`](docs/entscheidungen/ADR-008-karte-im-vollbild-overlay-und-sheets.md)).
  Damit ist auch die Fußzeile mit Attribution und Datenschutz-Link nicht mehr
  unter der Browserleiste versteckt (`100dvh`).
- [x] **Ergebnisliste neben der Karte** – dieselben Treffer als Liste, nach
  Entfernung sortiert, mit Lieferung, Abholung und „jetzt geöffnet" in Worten;
  auf dem Desktop dauerhaft neben der Karte, auf dem Handy über „☰". Sie ist der
  Weg für Tastatur und Screenreader: die Marker stehen nicht mehr in der
  Tab-Kette (ohne Filter 897 → 10 Tab-Stopps)
  ([`ADR-013`](docs/entscheidungen/ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)).
  Damit ist auch die Frage gelöst, die die farbigen Pins am 2026-07-26 nicht
  lösen konnten
  ([`ADR-011`](docs/entscheidungen/ADR-011-pins-wieder-einheitlich.md)): der
  Zustand steht in Worten statt in Farbe.
- [x] **Leere Karte mit Ausweg** – liefert gerade niemand, sagt die Karte, ab
  wann wieder geliefert wird („ab 7:00 Uhr 1 Restaurant, ab 11:00 Uhr 29"), und
  bietet die jetzt geöffneten Restaurants an. Der Standardfilter „Liefert jetzt"
  bleibt
  ([`ADR-015`](docs/entscheidungen/ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)).
- [x] **„Öffnet wieder um …" und „heute"** – ein geschlossenes Restaurant sagt
  im Popup, wann es wieder öffnet („Öffnet wieder morgen um 11:00 Uhr"), die
  Liste schreibt „geschlossen bis 18:00 Uhr", und in der Öffnungszeiten-Tabelle
  ist die heutige Zeile markiert (siehe [`docs/UMGESETZT.md`](docs/UMGESETZT.md)).
- [x] **Öffnungszeiten mit „,"-Zusatzregeln** – `Mo-Fr 11:30-15:00, Tu-Fr
  18:00-22:00` gilt jetzt mittags **und** abends, wie die OSM-Spezifikation es
  meint, und ein Wert wie `Tu off` heißt „unbekannt" statt an allen Tagen
  „geschlossen"
  ([`ADR-016`](docs/entscheidungen/ADR-016-oeffnungszeiten-komma-ergaenzt-nur-off-ist-unbekannt.md)).
- [x] **Öffnungszeiten mit Monaten oder mehrdeutigem „off"** heißen
  „unbekannt" statt „offen" (`Apr-Sep …` galt sonst auch im Dezember), und
  eine Nacht über Mitternacht gehört bewusst zum Vortag, auch wenn eine
  spätere Regel den Folgetag nennt
  ([`ADR-017`](docs/entscheidungen/ADR-017-oeffnungszeiten-nacht-gehoert-zum-vortag.md)).
- [x] **„🌙 Nach 22 Uhr offen"** – ein Filter-Chip für den späten Abend: zeigt
  nur, wer heute um 22 Uhr noch geöffnet hat (ab 22 Uhr: wer jetzt offen hat).
  Mit allen Filtern kombinierbar, standardmäßig aus, teilbar als `?spaet=1`
  ([`docs/anforderungen/A-15`](docs/anforderungen/A-15-nach-22-uhr-offen.md)).

- [x] **Direkt anrufen** – steht in OpenStreetMap eine Telefonnummer, zeigt das
  Popup einen Knopf „📞 Anrufen", auch dort, wo es keine Website gibt. Die Nummern füllt
  der erste Scan nach dem Einbau
  ([`docs/anforderungen/A-7`](docs/anforderungen/A-7-telefonnummer.md)).
- [x] **Popup: Aktionen zuerst** – „Zur Website" und „Anrufen" als große Knöpfe
  direkt unter Name und Adresse, darunter „Jetzt geöffnet bis 23:00 Uhr" zum
  Aufklappen der Wochentabelle. Das Popup passt jetzt auch auf schmale Handys
  ([`docs/anforderungen/A-10`](docs/anforderungen/A-10-popup-aktionen-zuerst.md)).
- [x] **Standort zuerst** – beim Öffnen ein großer Knopf „Zeig mir, was in
  meiner Nähe liefert"; danach liegen die nächsten Treffer im Bild, und eine
  kurze Karte nennt Anzahl, Umkreis und das nächste Restaurant. Der Standort
  bleibt im Browser
  ([`docs/anforderungen/A-12`](docs/anforderungen/A-12-standort-zuerst.md)).
- [x] **Stadtteil als Startpunkt** – wer den Standort nicht freigeben will,
  wählt Stadtteil oder Nachbarort; die Karte springt hin und nennt, wer von dort
  gerade liefert und wer außerhalb am nächsten ist. Teilbar als `?ort=durlach`
  ([`docs/anforderungen/A-13`](docs/anforderungen/A-13-stadtteil-als-startpunkt.md)).

**Offen:**

- [ ] **UI/UX-Feinschliff und Fehler** – Punkte aus den Reviews vom Juli 2026
  und vom 2026-12-20, gesammelt in [`docs/BACKLOG.md`](docs/BACKLOG.md).
- [ ] **Datenpflege per OSM-Notiz** – das Popup fragt „Liefert dieses
  Restaurant? Ja / Nein", baut daraus eine genaue Notiz und öffnet das
  OSM-Formular; die Seite sendet nie selbst, der Wochenscan liest die offenen
  Notizen mit („schon gemeldet"). Gebaut am 2026-12-22, **per Schalter noch aus**:
  Vorher wird der Meldeweg im Karlsruher OSM-Forum angekündigt
  ([`docs/anforderungen/A-9`](docs/anforderungen/A-9-datenpflege-per-osm-notiz.md),
  [`ADR-018`](docs/entscheidungen/ADR-018-osm-notiz-mensch-sendet-pipeline-liest.md)).
- [ ] **Größere UX-Umbauten** als Anforderungen: seit
  dem Review vom 2026-12-20 weitere Ideen
  (A-14, A-16 bis A-21) — siehe
  [`docs/anforderungen/`](docs/anforderungen/README.md).

*Bewusst gestrichen:* Marker-Clustering – Zahlenblasen dienen der Übersicht
nicht, und viele Treffer findet man über die Ergebnisliste
([`ADR-014`](docs/entscheidungen/ADR-014-kein-clustering-liste-traegt-die-weite-ansicht.md)).
Manuelle Einträge für Restaurants ohne
OpenStreetMap-Eintrag – OSM ist bereits eine gepflegte, kostenlose Datenbank;
eine zweite Datenbank zu pflegen ist nicht das Ziel. Fehlende Restaurants
werden stattdessen direkt in OpenStreetMap eingetragen (siehe oben).

---

**Fragen?** → [GitHub Issues](../../issues) oder [Diskussionen](../../discussions)
