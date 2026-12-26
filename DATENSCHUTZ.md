# Datenschutz & Hinweise

Dies ist ein **privates, nicht-kommerzielles Projekt**. Es werden keine
personenbezogenen Daten **der Besucherinnen und Besucher** erhoben, gespeichert
oder verarbeitet.

## Datenschutz auf einen Blick

- **Keine Cookies** – weder notwendige noch optionale.
- **Kein Tracking, keine Analyse, keine Werbung.**
- **Keine Formulare, keine Datenerfassung, keine serverseitige Speicherung.**
- Die Seite ist statisch (GitHub Pages) und läuft ohne eigenen Backend-Server.

## Geolocation ("In meiner Nähe")

Wenn du den Knopf 📍 nutzt („In meiner Nähe" oder „Zeig mir, was in meiner
Nähe liefert"):

- Deine Position wird **nur lokal im Browser** verwendet.
- Sie wird **nicht** an einen Server übertragen.
- Sie wird **nicht** gespeichert.
- Der Browser fragt vorher um Erlaubnis – du kannst ablehnen.

## Stadtteil oder Nachbarort wählen

Statt den Standort freizugeben, kannst du einen Ort auswählen.

- Die Wahl steht nur in der Adresszeile (`?ort=durlach`), damit du den Link
  teilen oder neu laden kannst. Sie wird **nicht** gespeichert.
- Öffnest du einen solchen Link oder lädst die Seite neu, gehört der Ort zur
  aufgerufenen Adresse und geht damit an GitHub Pages, wie jede Webadresse.
- Deine echte Position steht nie in der Adresse.

## App-Installation & Offline-Nutzung (PWA)

Die Seite kann als App zum Homescreen hinzugefügt werden. Dafür läuft ein
**Service Worker** im Browser, der Karte, Icons und die Restaurantdaten im
lokalen Browser-Speicher (Cache Storage) ablegt – damit die Karte auch ohne Netz
funktioniert.

- Der Cache liegt **ausschließlich auf deinem Gerät**; es wird nichts an einen
  Server übertragen.
- **Keine Cookies, kein Local-Storage-Profil, keine Kennung** – gespeichert
  werden nur die abgerufenen Dateien selbst.
- Die Restaurantdaten werden immer zuerst frisch geladen; die Kopie aus dem
  Cache kommt nur zum Einsatz, wenn kein Netz verfügbar ist (dann erscheint ein
  Hinweis mit dem Datenstand).
- Bereits angezeigte Kartenkacheln werden begrenzt zwischengespeichert
  (max. 400), damit unterwegs weniger Daten nötig sind. Es wird nichts auf
  Vorrat heruntergeladen.
- Der Cache lässt sich jederzeit löschen: App bzw. Verknüpfung entfernen oder in
  den Browser-Einstellungen die Websitedaten löschen.

## Externe Inhalte

### OpenStreetMap
- **Was:** Restaurantdaten (Name, Adresse, Telefonnummer, Lieferstatus) **und** Kartenkacheln
- **Betreiber:** OpenStreetMap Foundation
- **Lizenz der Daten:** ODbL (Open Database License)
- **Datenschutzerklärung:** https://wiki.openstreetmap.org/wiki/Privacy_Policy

Die Restaurantdaten werden vorab per Overpass-API abgerufen und statisch
ausgeliefert – beim Aufruf der Seite findet dazu **kein** Live-Request an OSM
statt. Beim Nachladen der Kartenkacheln können die OSM-Tile-Server (wie bei
jeder Kartenbibliothek) technische Zugriffsdaten wie die IP-Adresse erfassen.

## Telefonnummern der Restaurants

Hat ein Restaurant in OpenStreetMap eine Telefonnummer (Tags `phone` oder
`contact:phone`), zeigt die Karte sie als Anruf-Link. Diese Angaben sind dort
öffentlich; darunter können auch Mobilnummern sein.

- **Der Anruf-Link überträgt nichts an die Lieferkarte.** Er öffnet nur die
  Telefon-App deines Geräts.
- **Nummer entfernen lassen:** Lösche sie in
  [OpenStreetMap](https://www.openstreetmap.org) oder melde sie dort per
  OSM-Notiz (siehe „Fehler melden"). Sobald sie in OpenStreetMap gelöscht ist,
  verschwindet sie mit dem nächsten wöchentlichen Scan von der Karte.
- **Ältere Versionen:** Die Daten liegen in einem öffentlichen Git-Repository.
  In dessen älteren Versionen bleibt eine gelöschte Nummer enthalten.

## Haftung für Inhalte

Die Inhalte werden mit Sorgfalt gepflegt, ohne Gewähr für Vollständigkeit,
Richtigkeit oder Aktualität. Das gilt besonders für den Lieferstatus, der
automatisiert aus OpenStreetMap übernommen wird und nur so vollständig ist,
wie es die OSM-Community erfasst hat. Für aktuelle Informationen bitte direkt
beim jeweiligen Restaurant nachfragen.

## Externe Links

Diese Seite verlinkt zu Restaurant-Websites. Für den Inhalt fremder Seiten wird
keine Verantwortung übernommen.

## Datenquelle & Attribution

- Restaurantdaten & Kartenkacheln: © OpenStreetMap-Mitwirkende (Lizenz: ODbL)
- Stadtteilgrenzen: Stadt Karlsruhe, Liegenschaftsamt (CC0); Nachbarorte: © OpenStreetMap-Mitwirkende
- Kartensoftware: Leaflet (BSD-2-Clause)

## Fehler melden

Steht bei einem Restaurant nicht, ob es liefert oder Abholung anbietet, fragt
das Popup danach: **„Liefert dieses Restaurant? Ja / Nein"**. Aus deiner Antwort
baut die Seite einen kurzen Notiztext. Für falsche Angaben gibt es weiter unten
**„⚑ Falsche Angabe melden"**. In beiden Fällen legt ein Klick auf **„Text
kopieren & OSM-Notiz öffnen"** den Text in die **Zwischenablage** (rein lokal
im Browser – die Lieferkarte speichert oder überträgt dabei nichts) und öffnet
das Notiz-Formular von OpenStreetMap. Dort den Text einfügen und absenden – ein
**OSM-Konto ist nicht nötig**. Ob du absendest, entscheidest du dort; die
Lieferkarte erfährt es nicht und sendet selbst nie etwas an OpenStreetMap.
Die OSM-Community prüft die Notiz und trägt die Angabe ein, und beim nächsten
wöchentlichen Abgleich übernimmt die Lieferkarte sie automatisch.

Notizen bei OpenStreetMap sind **öffentlich**. Der wöchentliche Abgleich liest
die offenen Notizen im Raum Karlsruhe, die mit „Lieferkarte Karlsruhe –"
beginnen, und merkt sich je Restaurant nur die **Nummer** der Notiz – keinen
Text, keinen Absender. Das Popup zeigt dann „Schon gemeldet" statt der Frage.

Das OSM-Notiz-Formular ist eine externe Seite der OpenStreetMap Foundation mit
eigener [Datenschutzerklärung](https://wiki.openstreetmap.org/wiki/Privacy_Policy).
Alternativ kannst du eine Angabe auch direkt in
[OpenStreetMap](https://www.openstreetmap.org) korrigieren.
