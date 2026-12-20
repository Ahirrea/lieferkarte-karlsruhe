# ADR-014: Kein Clustering — die weite Ansicht trägt die Ergebnisliste

**Status:** akzeptiert
**Datum:** 2026-12-20

Kehrt [ADR-012](./ADR-012-clustering-ab-schwelle.md) um, das damit auf
`ersetzt durch ADR-014` steht. ADR-012 war nie gebaut, es stand seit dem
2026-07-26 auf `vorgeschlagen`. Entscheidung der Produktverantwortung zu
[A-6](../anforderungen/A-6-clustering-oder-canvas.md), am Tag nach der
Umsetzung von [A-2](../anforderungen/A-2-ergebnisliste.md).

## Kontext

ADR-012 hatte vorgeschlagen, ab 300 angezeigten Restaurants die Marker mit
`leaflet.markercluster` zu Zahlenblasen zusammenzufassen und darunter alles zu
lassen, wie es ist. Der Grund war **Tempo, nicht Übersicht**: bei 885 Markern und
4× CPU-Drosselung lagen beim Zoomen 9 von 12 Frames über 100 ms, mit Clustering
0 von 142. Am 2026-12-20 nachgemessen, mit echtem Leaflet, 888 Restaurants und
4× Drosselung: `render()` ohne Filter braucht **157 ms**, fast alles davon für die
Marker.

Die Schwelle trifft nur wenige Ansichten. Der Standardfilter „Liefert jetzt"
(59 Treffer am Sonntagabend, nachts null), jeder Küchenstil und jede enge Suche
bleiben unter 300. Darüber liegen nur „alle Filter aus" (888), „nur jetzt
geöffnet" (rund 500) und breite Suchen (etwa „stra" mit 476).

Seit dem 2026-12-20 gibt es außerdem die Ergebnisliste
([ADR-013](./ADR-013-ergebnisliste-ist-der-barrierefreie-hauptweg.md)): dieselben
Treffer nach Entfernung sortiert, mit den Zuständen in Worten, auf dem Desktop
dauerhaft neben der Karte. Sie baut 300 Zeilen in 13,5 ms und scrollt ohne einen
Frame über 100 ms.

## Entscheidung

Es wird **nicht** geclustert, auch nicht ab einer Schwelle. Jeder Treffer bleibt
ein eigener Pin. Die Karte zeigt in der weiten Ansicht alle Marker und darf dort
langsamer sein; wer in vielen Treffern etwas finden will, nutzt die
Ergebnisliste. `leaflet.markercluster` kommt nicht ins Projekt.

## Begründung

**Clustering dient der Übersicht nicht.** Eine Zahlenblase sagt, *dass* dort
Restaurants sind, aber nicht *welche*, und schon gar nicht, ob sie liefern. Das
hatte schon die Verfeinerung von A-6 gesehen und deshalb „immer clustern"
verworfen (14 der 21 Restaurants im damaligen Standardbild hinter Zahlen). Die
Schwelle hat das Problem nur in die Ansichten verschoben, in denen viele Pins
stehen — und genau dort zeigt die Blase am wenigsten.

**Seit A-2 hat die weite Ansicht einen besseren Weg.** Der Gewinn von ADR-012
lag allein darin, dass die Karte bei 888 Markern flüssig bleibt. Mit der Liste
muss die Karte in dieser Ansicht aber nicht mehr das Werkzeug zum Finden sein:
die Liste beantwortet „was ist in der Nähe, und wer liefert?" schneller als jede
Karte, auf der 888 Pins stehen, ob einzeln oder gebündelt. Damit bleibt vom
Tempo-Argument ein ruckelnder Zoom in einer Ansicht, die man erst durch Löschen
aller Filter erreicht — gemessen an einem dauerhaft anderen Kartenbild zu wenig.

**Die Alternativen ohne Clustering sind ausgeschöpft.** Ein Canvas-Renderer
wirkt nur auf Vektorlayer, verlangt also runde Marker, und genau die hat
[ADR-011](./ADR-011-pins-wieder-einheitlich.md) abgewählt. Nur sichtbare Marker
zu zeichnen bringt nichts, weil bei Zoom 12 schon 618 von 885 im Bild liegen
(Messung aus A-6). Es gibt also kein günstigeres Mittel, das man stattdessen
nehmen könnte; die Wahl ist Clustering oder die langsame weite Ansicht.

## Verworfene Alternativen

- **ADR-012 bauen (Clustering ab 300 Treffern, Leaflets Standardfarben):**
  flüssiger Zoom ohne Filter, aber ein zweites Kartenbild mit Zahlenblasen, eine
  neue Abhängigkeit (Precache, CDN, `CACHE_VERSION`) und eine Ausnahme von
  [ADR-009](./ADR-009-farbrollen-marke-aktion-zustand.md) für die Blasenfarben —
  für eine Ansicht, die seit A-2 die Liste besser bedient.
- **Zurückstellen und abwarten, ob jemand das Ruckeln bemerkt:** ohne Tracking
  ([PRD](../PRD.md): „Keine Cookies, kein Tracking, keine Analytics") erfährt das Projekt davon nur über
  Rückmeldungen. Eine offene, „bereite" Anforderung würde außerdem nahelegen, das
  Bild sei nur aufgeschoben; die Produktverantwortung hält es für die falsche
  Richtung.
- **Canvas-Renderer (`preferCanvas`) und Sichtfeld-Culling:** siehe Begründung;
  beide waren schon in A-6 ausgeschieden.

## Konsequenzen

- **Die weite Ansicht ruckelt auf schwächeren Handys, und das ist bewusst.**
  Gemessen: 157 ms für `render()` ohne Filter bei 4× Drosselung, beim Zoomen im
  Juli 9 von 12 Frames über 100 ms. Das Standardbild ist davon nicht betroffen.
- **Kein Pin wird je durch eine Zahl ersetzt.** Wer wieder bündeln will, auch
  nur teilweise oder ab einer anderen Schwelle, braucht einen neuen ADR, der
  diesen umkehrt.
- **`leaflet.markercluster` ist keine Abhängigkeit.** `sw.js` cacht weiter nur
  Leaflet selbst und die drei Marker-Grafiken.
- **Tempo-Arbeit an der weiten Ansicht hat keinen offenen Weg mehr.** Sollte sie
  doch nötig werden, ist der Ausgangspunkt die Messung in A-6 (dort bleiben alle
  Zahlen gültig) und dieser ADR, nicht ADR-012.
- **Die Ergebnisliste ist ab jetzt auch der Weg für die weite Ansicht**, nicht
  nur für Tastatur und Screenreader (ADR-013). Ihr Deckel bei 300 Zeilen steht
  damit fester: er ist der Radius, in dem die Liste antwortet, wenn die Karte zu
  voll ist.
