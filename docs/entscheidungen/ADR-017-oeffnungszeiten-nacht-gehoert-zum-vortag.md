# ADR-017: Öffnungszeiten — die Nacht gehört zum Vortag

**Status:** akzeptiert
**Datum:** 2026-12-21

## Kontext

`openStateAt()` ([ADR-004](./ADR-004-oeffnungszeiten-eigener-parser.md),
[ADR-015](./ADR-015-oeffnungszeiten-ein-parser-beliebiger-zeitpunkt.md)) wertet
Bereiche über Mitternacht seit jeher als Ausläufer des Vortags: `Fr 20:00-04:00`
ist Samstag 02:00 offen. Dieser Ausläufer hing bisher nur daran, was der Vortag
nach allen Regeln enthält.

Beim Gegencheck für [ADR-016](./ADR-016-oeffnungszeiten-komma-ergaenzt-nur-off-ist-unbekannt.md)
gegen die Referenzimplementierung `opening_hours.js` (npm `opening_hours@3`, nur
als Messwerkzeug) zeigte sich, dass diese anders liest. Eine **spätere „;"-Regel,
die den Folgetag nennt, schneidet den Ausläufer ab**:

| Wert | So 00:30 bei uns | So 00:30 laut `opening_hours.js` |
|---|---|---|
| `Mo-Sa 07:00-01:00; Su 07:00-23:00` | offen | geschlossen |
| `Su 07:00-23:00; Mo-Sa 07:00-01:00` | offen | offen (Reihenfolge entscheidet) |
| `Mo-Sa 07:00-01:00, Su 07:00-23:00` | offen | offen („," ergänzt) |
| `Mo-Sa 07:00-01:00; Su off` | offen | geschlossen |
| `Mo-Sa 07:00-01:00; Su 07:00-23:00 off` | offen | offen (Bereichs-„off" überschreibt nicht) |

Das ist die wörtliche Lesart der Spezifikation: eine normale Regel ersetzt
alles, was für den Tag galt, auch den Teil der Vornacht nach 0 Uhr.

Gemessen am 2026-12-21 über alle 693 echten Werte × jede Viertelstunde einer
Woche: **22 Werte bei 22 Restaurants** (3 davon Lieferdienste), **223
Restaurant-Viertelstunden je Woche**, alle zwischen 0 und 5 Uhr. In 22 der 26
betroffenen Tage schneidet eine Zeitregel ab
(`Fr-Sa 11:00-05:00; Su 13:00-22:00` → Samstagnacht nur bis 24 Uhr), in 4 ein
Ruhetag: bei `Mo-Fr 15:00-01:00; Su,PH 12:00-22:00; Tu off` wäre die
Montagnacht nur bis 24 Uhr offen, **weil Dienstag Ruhetag ist**.

## Entscheidung

**Der Ausläufer über Mitternacht gehört zum Vortag und bleibt stehen, auch wenn
eine spätere „;"-Regel den Folgetag nennt.** Wir weichen damit bewusst von der
Spezifikation und von `opening_hours.js` ab. Am Code ändert sich nichts; die
Lesart steht als Kommentar in `openStateAt()` und ist ab jetzt gewollt statt
zufällig.

Entscheidung der Produktverantwortung vom 2026-12-21, entsprechend der
Empfehlung.

## Begründung

- Wer `Fr-Sa 11:00-05:00; Su 13:00-22:00` einträgt, beschreibt die
  Samstagnacht bis 5 Uhr und dann den Sonntag. Dass die Sonntagsregel die
  Samstagnacht kürzt, meint praktisch niemand. Mit `Tu off` die Montagnacht zu
  kürzen, wäre widersinnig.
- Die Spezifikations-Lesart hängt an der **Reihenfolge** der Regeln (siehe
  Tabelle). Mapper sortieren aber nach Wochentag, nicht nach Vorrang.
- Die abweichenden Antworten fallen alle in die Nachtstunden mit wenigen
  Treffern. Nach Spezifikation hätte „Liefert jetzt" Sa 00:30 3 statt 5,
  So 00:30 2 statt 4 und So 01:00 2 statt 3 Treffer gezeigt, also fast
  nichts mehr. Alle geöffneten Restaurants: Sa 00:30 53 statt 58, So 00:30
  44 statt 61.

## Verworfene Alternativen

- **Der Spezifikation folgen** (Ausläufer abschneiden): Die Abweichung zu
  `opening_hours.js` fiele von 227 auf 4 Zeitpunkte. Wir würden damit aber
  22 Restaurants nachts schließen, die laut ihren eigenen Daten offen sind.
  Ein Prototyp (je Tag der Index der letzten überschreibenden Regel, Ausläufer
  nur aus späteren oder derselben Regel) lag vor und wurde verworfen.
- **Nur Zeitregeln schneiden ab, Ruhetage nicht:** fängt die widersinnigsten
  4 Fälle ab, lässt die 22 typischen aber falsch. Eine Teil-Lesart, die
  niemand erwarten würde.
- **Betroffene Werte `null`:** „unbekannt" für 22 Restaurants rund um die Uhr,
  wegen einer Frage, die nur 0–5 Uhr betrifft. Zu teuer.

## Konsequenzen

- `opening_hours.js` bleibt als Messwerkzeug brauchbar, liefert aber an 223
  Zeitpunkten je Woche erwartbar andere Antworten. Wer künftig gegen die
  Referenz misst, zieht diese Klasse ab (Über-Mitternacht nach „;", unsere
  Antwort `true`, Referenz `false`, 0–5 Uhr).
- Übrig bleiben danach 4 Zeitpunkte bei einem Wert
  (`Mo-Fr 15:00-01:00; …; Tu off`, Mi 00:00–01:00). Dort sagt die Referenz
  „offen", weil sie den Ausläufer der Dienstagsregel `Mo-Fr` nicht zurücknimmt,
  wenn `Tu off` den Dienstag schließt. Wir sagen „geschlossen": Ein geschlossener
  Tag hat keine Nacht. Das ist die vorsichtigere Antwort und bleibt so.
- Eine Änderung dieser Lesart braucht ein neues ADR.
