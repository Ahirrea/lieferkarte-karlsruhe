# ADR-016: Öffnungszeiten — „," ergänzt, ein Wert nur aus „off" ist unbekannt

**Status:** akzeptiert
**Datum:** 2026-12-21

## Kontext

`parseOpeningHours()` ([ADR-004](./ADR-004-oeffnungszeiten-eigener-parser.md),
[ADR-015](./ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)) las bis
heute jede Regel gleich: eine spätere Regel **überschrieb** die Tage, die sie
nennt, egal ob „;" oder „," davorstand. Beim Messen für „öffnet wieder um …"
fielen zwei Folgen auf, beide in Richtung „geschlossen":

1. **Komma als Zusatzregel.** Nach der OSM-Spezifikation trennt „;" normale
   Regeln (überschreiben), „," eine *additional rule*, die ergänzt.
   `Mo-Fr 11:30-15:00, Tu-Fr 18:00-22:00` hieß bei uns Di–Fr mittags
   „geschlossen". Betroffen: 24 verschiedene Werte bei 26 Restaurants.
2. **Werte nur aus „off".** `Tu off` und `Mo off` (2 Restaurants) ergaben an
   **allen** Tagen „geschlossen".

Die Spezifikations-Seite im OSM-Wiki war aus der Sitzung nicht erreichbar.
Geprüft wurde deshalb gegen die Referenzimplementierung `opening_hours.js`
(npm `opening_hours@3`, README: „a additional rule does not overwrite the day
for which it applies"), die die Spezifikation umsetzt:

| Wert | Mi 12:00 laut `opening_hours.js` |
|---|---|
| `Mo-Fr 11:30-15:00, Tu-Fr 18:00-22:00` | offen (ergänzt) |
| `Mo-Fr 10:00-20:00, We off` | geschlossen (bloßes „off" schließt den Tag, auch nach „,") |
| `Mo-Fr 10:00-20:00, We 12:00-14:00 off` | 12–14 zu, davor und danach offen (schneidet nur den Bereich heraus) |
| `Tu off` | geschlossen, und zwar **an jedem Tag** |

Fall 2 ist also kein Lesefehler: die Spezifikation behandelt nicht genannte
Tage als geschlossen. Wer `Tu off` einträgt, meint aber fast sicher nur den
Ruhetag und hat die übrigen Tage nicht erfasst.

## Entscheidung

- **„," ergänzt, „;" überschreibt.** Eine Regel nach „," hängt ihre Zeiten an
  die Tage an, statt sie zu ersetzen. Die erste Regel und jede Regel nach „;"
  überschreiben wie bisher.
- **„," + bloßes `off`/`closed` schließt den ganzen Tag**, wie nach „;" und wie
  in `opening_hours.js`.
- **„," + Zeitbereich mit `off`** (`…, We 12:00-14:00 off`) ergibt `null`
  („unbekannt"), statt den Bereich herauszuschneiden. Der Fall kommt in den
  Daten nicht vor, und ADR-004 sagt: unsicher → unbekannt.
- **Steht an keinem Tag eine Öffnungszeit, ist der Wert `null`.** Das betrifft
  `Tu off`, `PH off`, `Mo-Su off` und Ähnliche. Hier **weichen wir bewusst von
  der Spezifikation ab**: „unbekannt ist nie geschlossen" (ADR-007, ADR-009)
  wiegt schwerer als die wörtliche Lesart. Ein ganzer Wert `closed`/`off` bleibt
  „immer geschlossen".
- **Der Parser sagt selbst, welche Zeilen je Tag gelten** (`zeilen`), und die
  Öffnungszeiten-Tabelle markiert „heute" daraus. Gelten mehrere Zeilen, trägt
  **jede** Wort und Fettdruck (Entscheidung der Produktverantwortung vom
  2026-12-21, Variante A).

## Begründung

- Die Komma-Lesart ist die der Spezifikation und der Referenzimplementierung.
  Alle 24 geänderten Werte stimmen jetzt mit `opening_hours.js` überein.
- Beide Änderungen machen den Parser nur an Stellen anders, an denen er bisher
  fälschlich „geschlossen" sagte. Der Gleichheitstest (alle 693 echten Werte ×
  jede Viertelstunde einer Woche, alt gegen neu) fand **keine** Abweichung
  außerhalb der zwei gewollten Klassen: `false → true` (Komma, 1.249
  Zeitpunkte) und `false → null` (nur „off", 1.344 Zeitpunkte). Aus „offen"
  wird nirgends etwas anderes, und nichts wird neu als „geschlossen" gelesen.
- Liefert der Parser auch die Zeilen, muss `formatOpeningHours()` die
  Überschreib- und Ergänzungslogik nicht nachbauen, und Badge und Markierung
  können sich nicht widersprechen. Das ist dieselbe Drift, die ADR-015
  verhindert.

## Verworfene Alternativen

- **Alles beim Alten lassen** (spätere Regel überschreibt immer): einfacher,
  aber 26 Restaurants heißen zu Zeiten „geschlossen", an denen sie laut ihren
  eigenen Daten offen sind.
- **`Tu off` wörtlich nehmen** (alle Tage geschlossen): spezifikationstreu,
  aber eine wahrscheinlich falsche Aussage über sechs Tage.
- **Ruhetag geschlossen, übrige Tage unbekannt:** bewahrt die Information, braucht
  aber einen neuen Tageszustand „unbekannt" in `openStateAt()` und
  `naechsteOeffnungen()`, für 2 Restaurants. Von der Produktverantwortung
  abgelehnt.
- **„," + Zeitbereich-`off` herausschneiden:** korrekt nach Spezifikation, aber
  Logik ohne einen einzigen echten Fall.
- **Heute-Markierung nur auf der ersten oder der gerade laufenden Zeile:**
  verworfen. Nur Fettdruck auf den weiteren Zeilen wäre eine Markierung ohne
  Wort (ADR-009), und „die laufende Zeile" ist vor der ersten Öffnung des Tages
  nicht bestimmt.
- **`opening_hours.js` einbinden:** weiter abgelehnt (ADR-004). Als
  Mess-Referenz im Test taugt es, im Produkt bleibt es ein zweiter Parser.

## Konsequenzen

- „Jetzt geöffnet" wird großzügiger, nur wo es vorher falsch war. Standardfilter
  „Liefert jetzt", gemessen mit der echten Seite: Mo 12:00 38 → 39, Mi 12:30
  48 → 49, Fr 19:30 / Sa 13:00 / So 23:30 / Di 03:00 unverändert (60 / 38 / 5 /
  0). Der einzige betroffene Lieferdienst gewinnt 40 Halbstunden je Woche. Im
  nächtlichen Leerzustand heißt es „ab 11:00 Uhr sind es 35" statt 34.
  ADR-007 bleibt unberührt, der Filter selbst ändert sich nicht. Von der
  Produktverantwortung am 2026-12-21 so angenommen.
- `parseOpeningHours()` liefert jetzt `{ byDay, zeilen }`. Wer eine neue
  Darstellung der Regeln baut, nimmt `zeilen`, statt die Regelreihenfolge
  selbst auszuwerten.
- Jede weitere Parser-Änderung braucht denselben Gleichheitstest, alt gegen
  neu, mit Klassen für die gewollten Abweichungen. `opening_hours.js` aus npm
  eignet sich als dritte Meinung.
- Was der Vergleich mit `opening_hours.js` sonst noch zeigte (Monatsbereiche,
  `off` am Ende einer Zeitliste, Über-Mitternacht nach „;"), ist **älter** als
  diese Änderung und steht als eigene Aufgabe im [Backlog](../BACKLOG.md).
