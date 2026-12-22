# ADR-018: OSM-Notizen — der Mensch sendet, die Pipeline liest mit

**Status:** vorgeschlagen
**Datum:** 2026-12-22

## Kontext

Bei 777 von 888 Restaurants steht in OpenStreetMap nicht, ob sie liefern
(Scan vom 20.12.2026). Die Lücke schließt sich nicht von selbst: In 26 Scans
seit Juli gab es zweimal `DELIVERY_CHANGED`. Ob ein Restaurant liefert, sieht
man von der Straße aus nicht; es wissen die Gäste, also die Nutzer dieser Karte.

Seit dem 2026-08-07 steht die Richtung fest: Der Kanal ist die **anonyme
OSM-Notiz**, ohne Konto. [A-9](../anforderungen/A-9-datenpflege-per-osm-notiz.md)
macht daraus eine Frage im Popup („Liefert dieses Restaurant? Ja / Nein“). Dabei
waren zwei Dinge zu entscheiden, die über A-9 hinaus binden:

1. **Wer sendet die Notiz?** Das OSM-Formular lässt sich per URL nicht
   vorausfüllen (nur `lat`/`lon` für den Marker). Die OSM-API nähme dagegen
   anonyme Notizen direkt aus dem Browser an: CORS ist für `/api/*` offen. Dabei
   gingen Text und IP-Adresse von der Lieferkarte aus an OSM, und die Bremse des
   OSM-Formulars (Hinweis ab 5, Sperre ab 10 anonymen Notizen je Browser in
   14 Tagen) wäre umgangen. Beides steht im Quellcode der OSM-Website, Stand
   2026-12-22; live ausprobiert wurde es nicht.
2. **Woher weiß die Karte, dass schon gemeldet wurde?** Im Browser wird nichts
   gespeichert (kein `localStorage`). Ohne Zusatz kann jede Person dasselbe
   Restaurant erneut melden, bis Freiwillige die Notiz bearbeitet haben.

Anonyme Notizen aus Apps sind in der OSM-Community umstritten
([Recherche](../recherche/nutzer-motivation-datenpflege.md), Abschnitt 8). Jede
Notiz kostet Freiwillige Zeit.

## Entscheidung

1. **Die Lieferkarte sendet nie selbst an OpenStreetMap.** Sie baut den
   Notiztext, kopiert ihn in die Zwischenablage und öffnet das OSM-Formular mit
   dem Marker auf dem Restaurant. Absenden ist eine Handlung des Menschen auf
   `openstreetmap.org`.
2. **Die Pipeline liest einmal je Scan die offenen Notizen** im Raum Karlsruhe
   und merkt sich je Restaurant nur die Nummer einer offenen Notiz
   (`open_note_id`). Erkannt wird eine Notiz am festen Anfang „Lieferkarte
   Karlsruhe –“ und an der OSM-Kennung in Klammern. Das Popup zeigt dann „schon
   gemeldet“ statt der Frage.
3. **Eine Notiz ändert keinen Zustand.** Ein Restaurant bleibt „unbekannt“, bis
   das Tag in OpenStreetMap steht und der Scan es liest.

## Begründung

- Das Versprechen „keine serverseitige Datenerfassung, nichts wird übertragen“
  bleibt wörtlich wahr. Mit direktem Absenden müsste es eine Ausnahme bekommen.
- Zwischen Tipp und öffentlicher Notiz liegt ein bewusster Schritt. Ein
  Fehl-Tipp erzeugt keine Notiz, die jemand anderes aufräumen muss.
- Die Schutzmechanismen von OSM (Hinweise im Formular, Zähler, Sperrlisten,
  Moderationszonen) greifen, statt umgangen zu werden. Die Lieferkarte ist für
  die Community ein Hinweisgeber und keine Notiz-Maschine.
- Das Mitlesen in der Pipeline kostet eine Abfrage pro Woche und keinen
  Datenfluss aus dem Browser. Es passt in das bestehende Modell
  ([ADR-002](./ADR-002-kein-backend-daten-im-repo.md)): Die Action spielt Server.
- Es wird kein Notiztext gespeichert oder gezeigt. Die Lizenz der Notiztexte
  ließ sich nicht prüfen, und fremde Texte wären Nutzerinhalte (PRD §4).

## Verworfene Alternativen

- **Direkt aus der Seite an die OSM-API senden.** Zwei Tipps statt fünf
  Schritten und damit vermutlich deutlich mehr Meldungen. Verworfen wegen des
  Datenflusses, der umgangenen Bremse, der Fehl-Tipps und weil sich das ohne
  Rücksprache mit der Karlsruher Community wie App-Spam lesen kann. Wer das
  später will, braucht einen neuen ADR und vorher diese Rücksprache.
- **Offene Notizen live im Browser abfragen.** Immer aktuell, aber jede
  Popup-Öffnung ginge an OSM, und offline gäbe es keine Antwort.
- **Nur flüchtig merken** (bis zum Neuladen). Kein Pipeline-Umbau, aber Doppelte
  über Wochen, solange eine Notiz liegt.
- **Editor- oder MapComplete-Link.** Schon am 2026-08-07 verworfen: braucht ein
  Konto.

## Konsequenzen

- Der Meldeweg bleibt mehrstufig. Am Handy ist Einfügen in ein fremdes Formular
  mühsam; das ist der Preis dieser Entscheidung und kein Fehler der Umsetzung.
- Der Scan hat eine **zweite Abfrage** an einen zweiten Host
  (`api.openstreetmap.org`). Die Regel „eine Abfrage je Scan“ aus
  [ADR-001](./ADR-001-openstreetmap-statt-google-places.md) gilt weiter für
  Overpass. Für die Notiz-Abfrage gilt: einmal je Scan, beschreibender
  `User-Agent`, Wartezeit bei 429/5xx.
- Die Notiz-Abfrage ist **nachrangig**. Scheitert sie, läuft der Scan normal zu
  Ende und der Stand der Vorwoche bleibt stehen
  ([ADR-003](./ADR-003-scan-darf-db-nie-leeren.md) im Geist). Eine leere Antwort
  ist hier dagegen gültig und löscht alle Vermerke.
- Notiz-Vermerke werden nicht in `changes` protokolliert
  ([ADR-005](./ADR-005-cuisine-nicht-protokollieren.md)).
- „Schon gemeldet“ kann bis zu sieben Tage hinter der Wirklichkeit liegen. Wer
  den Notiztext vor dem Absenden umschreibt, wird nicht erkannt; die Frage bleibt
  dann stehen.
- Präfix und Textmuster sind ab dem Livegang eine Schnittstelle: Ändert sich
  einer von beiden, erkennt der Scan ältere Notizen nicht mehr.
- Was nicht mehr passieren darf: ein `fetch`/`XMLHttpRequest` der Seite an
  `openstreetmap.org`; ein gespeicherter oder angezeigter Notiztext; ein
  „gemeldet“, das wie ein Datenzustand aussieht.
