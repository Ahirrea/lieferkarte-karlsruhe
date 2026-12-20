# ADR-015: Öffnungszeiten — ein Parser, auswertbar zu jedem Zeitpunkt

**Status:** vorgeschlagen
**Datum:** 2026-12-20

## Kontext

`openStateNow(raw)` in `web/index.html` ist nach
[ADR-004](./ADR-004-oeffnungszeiten-eigener-parser.md) die einzige Auswertung
von `opening_hours`. Parser und Uhr stecken in **einer** Funktion: sie parst den
Text und fragt dann über `berlinNow()` → `new Date()` die aktuelle Berliner Zeit
ab. Eine andere Uhrzeit lässt sich nicht übergeben.

Drei Vorhaben brauchen aber genau das, nämlich dieselben Öffnungszeiten zu einem
anderen Zeitpunkt als „jetzt":

- [A-11](../anforderungen/A-11-leere-karte-mit-ausweg.md): „Ab 7:00 Uhr liefert
  wieder 1 Restaurant, ab 11:00 Uhr sind es 34" im Leerzustand. Die Startkarte
  ist in 23 von 168 Wochenstunden leer (gemessen 14.–20.12.2026).
- A-15: Filter „Spät noch offen" und „Sonntag offen".
- Backlog: „Jetzt geschlossen – öffnet wieder um 16:30" im Popup.

Baut jedes Vorhaben das für sich, entstehen drei Auswertungen mit leicht
verschiedenen Regeln, also genau die Drift, die ADR-004 und CLAUDE.md
(„‚Jetzt geöffnet' exists only in JavaScript") verhindern sollen.

## Entscheidung

Wir trennen `openStateNow()` in einen uhrfreien Parser
(`parseOpeningHours(raw)`) und eine Auswertung zu einem übergebenen Zeitpunkt
in Berliner Wandzeit (`openStateAt(parsed, { day, minutes })`). `openStateNow(raw,
at = berlinNow())` bleibt als dünne Hülle mit unveränderter Bedeutung, und jede
Frage nach einem anderen Zeitpunkt läuft über `openStateAt()`.

## Begründung

- Ein Parser, viele Fragen: Die Regeln (konservativ, Rest-Check, `PH`/`SH`
  übersprungen, Über-Mitternacht) existieren genau einmal.
- Die bisherigen Aufrufer ändern sich nicht. Das Refactoring lässt sich als
  verhaltensgleich **messen**: alle Restaurants × alle Halbstunden einer Woche,
  alt gegen neu.
- Wandzeit (`{ day, minutes }`) statt Epoch-Millisekunden: Öffnungszeiten sind
  Wandzeit, und die Anzeige („ab 11:00 Uhr") ist es auch. Die Zeitumstellung
  muss so nicht nachgerechnet werden.
- „Nächste Öffnung" lässt sich darauf ohne zweite Logik bauen: eine Anzahl
  offener Restaurants kann nur an einem Intervallbeginn steigen, also wird nur
  dort mit `openStateAt()` geprüft.

## Verworfene Alternativen

- **Uhr im Test fälschen statt Parameter** (`Date` ersetzen, wie in der
  Nachmessung zu A-11): taugt zum Messen, nicht als Produktcode, denn es
  verändert globalen Zustand und bremst jede Abfrage aus.
- **Eigene Funktion `naechsteOeffnung(raw)` neben `openStateNow()`**, die die
  Intervalle selbst liest: zweite Auswertung der Tages- und
  Über-Mitternacht-Regeln, also die Drift, um die es geht.
- **`opening_hours.js` einbinden** (kann Zeitpunkte und „nächste Änderung"):
  wurde schon in ADR-004 abgelehnt, und daran ändert sich nichts.
- **Auswertung in die Pipeline verlagern** (Python schreibt die Zustände ins
  JSON): die Daten sind wöchentlich, die Zustände minütlich, und es wäre ein
  zweiter Parser.

## Konsequenzen

- Wer Öffnungszeiten zu einem anderen Zeitpunkt braucht, ruft `openStateAt()`
  auf. Ein zweiter Parser, in JS oder Python, ist damit ausdrücklich ein
  Regelbruch.
- Die Regeln aus ADR-004 gelten unverändert („unsicher → unbekannt"). Wer den
  Parser erweitert, erweitert ihn für alle drei Vorhaben zugleich.
- Für den Umbau ist der Gleichheitstest Pflicht: alt gegen neu über eine Woche
  in Halbstunden mit den echten Daten.
- `PH` bleibt unauswertbar. Vorhersagen („ab 11:00 Uhr") können an Feiertagen
  genauso danebenliegen wie heute „jetzt geöffnet".
- Ein Zeit-Cache bleibt verboten (minutengenauer Zustand). Ein Parse-Cache je
  Restaurant ist zulässig, wenn eine Messung ihn verlangt.
- Wird mit A-11 gebaut und dann `akzeptiert`.
