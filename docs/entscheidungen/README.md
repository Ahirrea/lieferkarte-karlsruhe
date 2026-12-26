# Entscheidungen (ADRs)

Architektur- und Grundsatzentscheidungen, je Entscheidung eine Datei
(`ADR-<Nr>-<kurz-titel>.md`). Dieser Ordner ist **append-only**: ein ADR wird
nie umgeschrieben. Kehrt eine Entscheidung sich um, entsteht ein **neuer** ADR
und der alte bekommt `Status: ersetzt durch ADR-<Nr>`. So bleibt nachvollziehbar,
was wann warum galt.

Ein ADR entsteht, wenn eine Entscheidung die Architektur ändert oder das Projekt
langfristig bindet (Schritt 5 des [Prozesses](../PROZESS.md)). Weichen innerhalb
einer einzelnen Anforderung bleiben in der Anforderungsdatei.

## Übersicht

| Nr. | Entscheidung | Status | Kern |
|---|---|---|---|
| [ADR-001](./ADR-001-openstreetmap-statt-google-places.md) | OpenStreetMap über Overpass statt Google Places | akzeptiert | Googles Bedingungen verbieten genau das Repo-Modell (speichern, weitergeben, außerhalb einer Google-Karte zeigen). Die ODbL erlaubt es — gegen Pflicht-Attribution. |
| [ADR-002](./ADR-002-kein-backend-daten-im-repo.md) | Kein Backend — DB und JSON ins Repo committen | akzeptiert | Eine wöchentliche Action spielt Server. Null Kosten, kein Ort für Nutzerdaten, und die Git-Historie der DB *ist* das Änderungsprotokoll. |
| [ADR-003](./ADR-003-scan-darf-db-nie-leeren.md) | Ein leerer/fehlgeschlagener Scan darf die DB nie leeren | akzeptiert | Voll-Scan erkennt Entfernungen durch Abwesenheit — also bricht der Scanner bei null Treffern ab, und `--light` markiert bewusst kein `REMOVED`. |
| [ADR-004](./ADR-004-oeffnungszeiten-eigener-parser.md) | Öffnungszeiten: eigener Mini-Parser, fest Europe/Berlin | akzeptiert | Konservativ: unsicher → „unbekannt", nie → „geöffnet". Ein falsches „jetzt offen" schickt jemanden vor eine verschlossene Tür. |
| [ADR-005](./ADR-005-cuisine-nicht-protokollieren.md) | Küchenstil-Änderungen werden nicht protokolliert | akzeptiert | Eine neue Spalte erzeugt beim ersten Scan Massen-Ereignisse (245 × `TAKEAWAY_CHANGED`). Der Feed soll Neuigkeiten zeigen, keine Datenlage. |
| [ADR-006](./ADR-006-pwa-network-first.md) | PWA: `restaurants.json` immer network-first | akzeptiert | Die Daten werden wöchentlich ersetzt. Cache ist reiner Offline-Fallback und wird als solcher gekennzeichnet. `CACHE_VERSION` hochzählen, kein `skipWaiting()`. |
| [ADR-007](./ADR-007-standardfilter-liefert-jetzt.md) | Standardfilter ist „Liefert jetzt" | akzeptiert | Die Karte ist ein Jetzt-Werkzeug, kein Verzeichnis: Default = liefert **und** jetzt geöffnet. Der enge Default ist gewollt — dafür sind Leerzustand und Zurücksetzen-Chip Pflicht. |
| [ADR-008](./ADR-008-karte-im-vollbild-overlay-und-sheets.md) | Karte im Vollbild — Bedienung als Overlay und Bottom Sheets | akzeptiert | Unter 640 px liegt die Bedienung über der Karte statt darüber im Fluss. Vollbild endet, wo die ODbL-Attribution beginnt: die Fußzeile bleibt unverdeckt. Wird mit [A-3](../anforderungen/A-3-header-umbau.md) akzeptiert. |
| [ADR-009](./ADR-009-farbrollen-marke-aktion-zustand.md) | Farbrollen getrennt — Marke, Interaktion, Zustand | akzeptiert | `--accent` trug fünf Rollen. Jetzt drei Token-Ebenen, kein Farbwert außerhalb `:root`, „geschlossen" ist Slate statt Rot. Farbe trägt den Zustand, das Symbol die Fähigkeit — und nie Farbe allein (Rot/Grün liegen 1,03 auseinander). Mit [A-4](../anforderungen/A-4-farbsystem.md) gebaut. |
| [ADR-010](./ADR-010-pin-grammatik-lieferung-und-geschlossen.md) | Pin-Grammatik — Farbe trägt die Lieferung, Größe das „jetzt geschlossen" | ersetzt durch [ADR-011](./ADR-011-pins-wieder-einheitlich.md) | Zwei Achsen auf dem Pin, mehr nicht: Farbe + Strichart = Lieferung (unbekannt gestrichelt), Größe + Füllstärke = sicher geschlossen. Der Umriss bleibt voll deckend, weil „blass" allein 2,59:1 erreicht. Abholung bleibt beim Chip. Mit [A-5](../anforderungen/A-5-pins-nach-zustand.md) gebaut — und am selben Tag zurückgenommen. Die Messwerte bleiben gültig, die Entscheidung nicht. |
| [ADR-011](./ADR-011-pins-wieder-einheitlich.md) | Pins tragen wieder keinen Zustand — zurück zum Leaflet-Standard-Icon | akzeptiert | Kehrt ADR-010 um: die Kreise sahen schlechter aus, und im Standardbild sind ohnehin alle 53 Pins gleich (aufgeweitet 774 von 885 „unbekannt"). Zustände bleiben in Popup, Badges und Filtern; R13 wandert zu [A-2](../anforderungen/A-2-ergebnisliste.md). Die Pin-Achsen sind **geschlossen**, nicht frei. |
| [ADR-012](./ADR-012-clustering-ab-schwelle.md) | Clustering erst ab 300 Treffern — mit Leaflets Standardfarben | ersetzt durch [ADR-014](./ADR-014-kein-clustering-liste-traegt-die-weite-ansicht.md) | Ab 300 angezeigten Restaurants fasst `markercluster` die Marker zu Blasen zusammen, darunter bleibt alles wie heute (Standardbild unangetastet, DOM 81). Bei 885 gemessen: Frames über 100 ms von 9/12 auf **0/142**, `render()` 386 → 68 ms. Culling war wertlos (618 von 885 im Bild), Canvas hätte ADR-011 umgekehrt. Die Blasen behalten Leaflets Farben — **bewusste Ausnahme von ADR-009**, gegen die Empfehlung von [A-6](../anforderungen/A-6-clustering-oder-canvas.md) entschieden. |
| [ADR-013](./ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md) | Die Ergebnisliste ist der barrierefreie Hauptweg — Karte wird für Tastatur und Screenreader dekorativ | akzeptiert | Die Karte war nie „leer": 884 von 894 Tab-Stopps sind Marker, alle „Marker" genannt, und der Inhalt des eigenen offenen Popups liegt 884 Tabs entfernt (`popupPane` hinter `markerPane`). Die Liste zeigt dieselben Treffer nach Entfernung sortiert und mit den Zuständen in Worten; die Marker bekommen `keyboard: false` und `alt: ""` — benannte Ausnahme von ADR-011s Wortlaut, dessen Gegenstand (das Aussehen) unberührt bleibt. Mobil Sheet, ab 640 px dauerhaftes Panel (75 % Kartenbreite bei 1280 px). Gebaut mit [A-2](../anforderungen/A-2-ergebnisliste.md). |
| [ADR-014](./ADR-014-kein-clustering-liste-traegt-die-weite-ansicht.md) | Kein Clustering — die weite Ansicht trägt die Ergebnisliste | akzeptiert | Kehrt ADR-012 um, bevor es gebaut wurde: Zahlenblasen dienen der Übersicht nicht, und seit [A-2](../anforderungen/A-2-ergebnisliste.md) findet man in vielen Treffern über die Liste, nicht über die Karte. Jeder Treffer bleibt ein Pin, `markercluster` kommt nicht ins Projekt. Bewusster Preis: ohne Filter ruckelt die Karte auf schwächeren Handys (`render()` 157 ms bei 4× Drosselung, 888 Marker). Canvas und Culling waren schon in A-6 ausgeschieden. |
| [ADR-015](./ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md) | Öffnungszeiten — ein Parser, auswertbar zu jedem Zeitpunkt | akzeptiert | `openStateNow()` wird geteilt in einen uhrfreien Parser (`parseOpeningHours`) und eine Auswertung zu einem übergebenen Zeitpunkt in Berliner Wandzeit (`openStateAt`). Der alte Name bleibt als Hülle. Grundlage für „ab wann wieder" ([A-11](../anforderungen/A-11-leere-karte-mit-ausweg.md)), A-15 und „öffnet wieder um …", ohne zweiten Parser (ADR-004). Verhaltensgleichheit alt gegen neu ist Pflichttest. |
| [ADR-016](./ADR-016-oeffnungszeiten-komma-ergaenzt-nur-off-ist-unbekannt.md) | Öffnungszeiten — „," ergänzt, ein Wert nur aus „off" ist unbekannt | akzeptiert | Nach OSM-Spezifikation ergänzt eine Regel nach „," die vorigen, statt sie zu überschreiben (26 Restaurants hießen zu Unrecht „geschlossen"); bloßes „off" nach „," schließt den Tag, ein Zeitbereich-„off" nach „," wird „unbekannt". `Tu off` allein ist „unbekannt", nicht an jedem Tag geschlossen: **bewusste Abweichung** von der Spezifikation (ADR-004). Der Parser liefert je Tag die geltenden Zeilen, „heute" markiert jede davon. Gleichheitstest: 0 Abweichungen außerhalb der zwei gewollten Klassen. Standardfilter +1 am Mittag. |
| [ADR-017](./ADR-017-oeffnungszeiten-nacht-gehoert-zum-vortag.md) | Öffnungszeiten — die Nacht gehört zum Vortag | akzeptiert | Ein Bereich über Mitternacht bleibt Ausläufer des Vortags, auch wenn eine spätere „;"-Regel den Folgetag nennt (`Mo-Sa 07:00-01:00; Su 07:00-23:00` ist So 00:30 offen). **Bewusste Abweichung** von Spezifikation und `opening_hours.js`, die abschneiden würden: 22 Restaurants, 223 Viertelstunden je Woche, nur 0–5 Uhr. Code unverändert, die Lesart ist jetzt gewollt. |
| [ADR-018](./ADR-018-osm-notiz-mensch-sendet-pipeline-liest.md) | OSM-Notizen — der Mensch sendet, die Pipeline liest mit | akzeptiert | Die Lieferkarte schickt nie selbst eine Notiz an OpenStreetMap: sie kopiert den Text und öffnet das OSM-Formular. Direktes Absenden über die API wäre technisch möglich, ist aber verworfen (Datenfluss, umgangene OSM-Bremse, Fehl-Tipps). Der Wochenscan liest die offenen Notizen einmal mit und merkt sich je Restaurant nur deren Nummer; eine Notiz ändert keinen Zustand. Gehört zu [A-9](../anforderungen/A-9-datenpflege-per-osm-notiz.md). |
| [ADR-019](./ADR-019-ortsgrenzen-als-datei-im-repo.md) | Ortsgrenzen liegen als Datei im Repo, nicht im Wochenscan | ersetzt durch [ADR-020](./ADR-020-stadtteilgrenzen-von-der-stadt.md) | Stadtteil- und Gemeindegrenzen werden einmalig von Hand aus OpenStreetMap geladen und eingecheckt; `export.py` rechnet die Zuordnung, ohne DB-Spalte. Der Wochenscan bleibt bei einer Overpass-Anfrage. Herkunft der Grenzlinien vor dem Einchecken zu klären. Gehört zu [A-13](../anforderungen/A-13-stadtteil-als-startpunkt.md). |
| [ADR-020](./ADR-020-stadtteilgrenzen-von-der-stadt.md) | Stadtteilgrenzen kommen von der Stadt Karlsruhe, nicht aus OpenStreetMap | akzeptiert | Ersetzt ADR-019. Die Karlsruher Linien in OSM nennen eine private Datei ohne auffindbare Erlaubnis; die Stadt gibt die amtlichen Grenzen unter CC0 heraus. Nachbargemeinden und Ortsmitten bleiben aus OSM. Weiter eine Datei im Repo, von Hand geladen, Zuordnung in `export.py`, keine DB-Spalte. Gehört zu [A-13](../anforderungen/A-13-stadtteil-als-startpunkt.md). |

## Neuen ADR anlegen

1. Nächste freie Nummer nehmen (dreistellig, `ADR-007`, …). Nummern werden nie
   wiederverwendet.
2. Datei nach dem Muster unten anlegen.
3. Zeile in der Tabelle oben ergänzen.
4. Kehrt der ADR eine frühere Entscheidung um: im alten ADR `Status:` auf
   `ersetzt durch ADR-<Nr>` setzen.
5. **Nur der `Status:` darf sich je ändern, der Text nie.** Erlaubt sind genau
   zwei Übergänge: `vorgeschlagen` → `akzeptiert`, sobald die Entscheidung
   umgesetzt ist, und `akzeptiert` → `ersetzt durch ADR-<Nr>`. Ein ADR darf
   `vorgeschlagen` sein, wenn die Entscheidung getroffen, die beschriebene
   Lösung aber noch nicht gebaut ist.

## Aufbau

```markdown
# ADR-<Nr>: <Titel>

**Status:** vorgeschlagen | akzeptiert | ersetzt durch ADR-<Nr>
**Datum:** <Datum>

## Kontext
<Welche Kräfte wirken? Was war die Ausgangslage?>

## Entscheidung
<Was wird getan — im Aktiv, ein Satz.>

## Begründung
<Warum diese und nicht die Alternativen.>

## Verworfene Alternativen
<je Alternative ein Satz, warum nicht.>

## Konsequenzen
<Was folgt daraus, auch das Unangenehme. Was darf jetzt nicht mehr passieren?>
```

> ADR-001 bis ADR-003 waren bis 2026-07-25 nur als Prosa-Abschnitte in `CLAUDE.md`
> („Constraints that drive the design") festgehalten, ADR-004 bis ADR-006 steckten
> in den „Der Haken"-Absätzen von [`UMGESETZT.md`](../UMGESETZT.md). Die Quelltexte
> sind dort unverändert erhalten.
