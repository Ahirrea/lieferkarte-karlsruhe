#!/usr/bin/env python3
"""Ortsgrenzen für die Lieferkarte laden (A-13, ADR-020).

Schreibt ``data/ortsgrenzen.geojson``: die 27 Karlsruher Stadtteile und die
Nachbargemeinden im Scan-Gebiet. ``export.py`` ordnet damit jedes Restaurant
einem Ort zu. Wird **von Hand** gestartet, wenn sich Grenzen geändert haben, und
läuft nie im Wochenscan.

Quellen:
- Stadtteile: Stadt Karlsruhe, Liegenschaftsamt, Datensatz „Stadtteile Stadt
  Karlsruhe“ im Transparenzportal, CC0. **Nicht** aus OpenStreetMap: Dort nennen
  die Karlsruher Stadtteilgrenzen eine private Datei ohne belegte Erlaubnis als
  Quelle (ADR-020).
- Nachbargemeinden und Ortsmitten: OpenStreetMap über Overpass, ODbL.

    python3 tools/hole_grenzen.py
    python3 tools/hole_grenzen.py --overpass antwort.json   # vorab geladen

Fehlt einer der Stadtteile, schließt eine Fläche nicht oder liegt eine Ortsmitte
außerhalb ihrer Grenze, bricht das Werkzeug ab und lässt die alte Datei stehen.

Nur Standardbibliothek – keine externen Pakete nötig.
"""

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import export

STADT_URL = ("https://transparenz.karlsruhe.de/dataset/"
             "8474ba52-f851-4f4b-b05a-1cba9bbd1f4d/resource/"
             "2a7fd644-bc67-477a-bb9e-cf88f076b7af/download/stadtteile.json")
OVERPASS_URL = "https://overpass-api.de/api/interpreter"
USER_AGENT = "LieferkarteKarlsruhe/1.0 (+https://github.com/Ahirrea/lieferkarte-karlsruhe)"
ABFRAGE = """[out:json][timeout:120];
rel(around:12000,49.0069,8.4037)["boundary"="administrative"]["admin_level"="8"];
out body geom;
node(around:14000,49.0069,8.4037)["place"~"^(city|town|village|suburb|quarter|neighbourhood|hamlet)$"];
out;"""

ANZAHL_STADTTEILE = 27
# „aus der Südstadt“, aber „aus Durlach“. Eine Angabe je Ort, keine Regel über
# die Wortendung.
MIT_ARTIKEL = {"Innenstadt-Ost", "Innenstadt-West", "Südstadt", "Südweststadt",
               "Weststadt", "Nordweststadt", "Oststadt", "Waldstadt", "Nordstadt"}
# Doppelorte haben in OSM keinen eigenen Punkt, nur ihre Teile.
MITTE_VON = {"Beiertheim-Bulach": "Beiertheim", "Weiherfeld-Dammerstock": "Weiherfeld"}


def schluessel(name):
    """Schlüssel für JSON und URL: „Südstadt“ -> ``suedstadt``."""
    text = name.lower()
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("ß", "ss")):
        text = text.replace(a, b)
    return "-".join("".join(c if c.isascii() and c.isalnum() else " " for c in text).split())


def _laden(url, daten=None):
    anfrage = urllib.request.Request(url, data=daten, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(anfrage, timeout=170) as antwort:
        return json.load(antwort)


def ringe(relation):
    """Äußere und innere Linien einer OSM-Relation zu geschlossenen Ringen fügen."""
    fertig = {"outer": [], "inner": []}
    for rolle, ziel in fertig.items():
        teile = [[(p["lon"], p["lat"]) for p in m["geometry"]]
                 for m in relation["members"]
                 if m["type"] == "way" and (m["role"] or "outer") == rolle]
        while teile:
            ring = teile.pop()
            while ring[0] != ring[-1]:
                for i, teil in enumerate(teile):
                    if ring[-1] in (teil[0], teil[-1]):
                        ring += (teil if teil[0] == ring[-1] else teil[::-1])[1:]
                        del teile[i]
                        break
                else:
                    raise ValueError(f"{relation['tags'].get('name')}: Grenze nicht geschlossen")
            ziel.append(ring)
    return fertig["outer"], fertig["inner"]


def multipolygon(relation):
    """Koordinaten im GeoJSON-Aufbau; jedes Loch gehört zu seiner Außenlinie."""
    aussen, innen = ringe(relation)
    flaechen = [[ring] for ring in aussen]
    for loch in innen:
        for flaeche in flaechen:
            if export.in_flaeche(loch[0][0], loch[0][1], [[flaeche[0]]]):
                flaeche.append(loch)
                break
    return flaechen


def _runden(flaechen):
    """Fünf Nachkommastellen (etwa 1 m) und keine doppelten Punkte in Folge."""
    ergebnis = []
    for flaeche in flaechen:
        neu = []
        for ring in flaeche:
            punkte = []
            for x, y, *_ in ring:
                punkt = [round(x, 5), round(y, 5)]
                if not punkte or punkte[-1] != punkt:
                    punkte.append(punkt)
            neu.append(punkte)
        ergebnis.append(neu)
    return ergebnis


def _ort(name, gruppe, flaechen, mitten, quelle):
    flaechen = _runden(flaechen)
    mitte = next((m for m in mitten if export.in_flaeche(m[0], m[1], flaechen)), None)
    if mitte is None:
        raise ValueError(f"{name}: keine Ortsmitte innerhalb der Grenze")
    return {
        "type": "Feature",
        "properties": {
            "key": schluessel(name), "name": name, "gruppe": gruppe,
            "artikel": "der" if name in MIT_ARTIKEL else None,
            "lat": round(mitte[1], 5), "lng": round(mitte[0], 5), "quelle": quelle,
        },
        "geometry": {"type": "MultiPolygon", "coordinates": flaechen},
    }


def bauen(stadt, osm):
    """Beide Quellen zusammenführen; ``ValueError``, wenn etwas fehlt."""
    punkte = {}
    for e in osm["elements"]:
        if e["type"] == "node" and e.get("tags", {}).get("name"):
            punkte.setdefault(e["tags"]["name"], []).append((e["lon"], e["lat"]))

    orte = []
    for f in stadt["features"]:
        name, geo = f["properties"]["NAME"], f["geometry"]
        flaechen = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
        orte.append(_ort(name, "karlsruhe", flaechen,
                         punkte.get(name, []) + punkte.get(MITTE_VON.get(name), []),
                         "Stadt Karlsruhe, CC0"))
    if len({o["properties"]["key"] for o in orte}) != ANZAHL_STADTTEILE:
        raise ValueError(f"{len(orte)} statt {ANZAHL_STADTTEILE} Stadtteile")

    nachbarn = []
    for e in osm["elements"]:
        tags = e.get("tags", {})
        if e["type"] != "relation" or tags.get("admin_level") != "8":
            continue
        # Der Hauptort zuerst, sonst der Namenspunkt der Gemeinde.
        mitglieder = {m["role"]: (m["lon"], m["lat"]) for m in e["members"]
                      if m["type"] == "node" and "lat" in m}
        mitten = [mitglieder[r] for r in ("admin_centre", "label") if r in mitglieder]
        mitten += punkte.get(tags["name"], []) + punkte.get(tags["name"].split(" (")[0], [])
        if not mitten:
            # Nur der Rand der Gemeinde ragt ins Suchgebiet. Läge dort doch ein
            # Restaurant, zählt export.py es als „ohne Ort“.
            print(f"Ausgelassen, Ortskern außerhalb des Suchgebiets: {tags['name']}")
            continue
        nachbarn.append(_ort(tags["name"], "nachbarort", multipolygon(e), mitten,
                             f"OpenStreetMap relation/{e['id']}, ODbL"))
    if not nachbarn:
        raise ValueError("keine Nachbargemeinden in der Antwort")

    def nach_name(ort):
        return ort["properties"]["key"]
    alle = sorted(orte, key=nach_name) + sorted(nachbarn, key=nach_name)
    if len({nach_name(o) for o in alle}) != len(alle):
        raise ValueError("Schlüssel doppelt")
    return alle


def schreiben(orte, stand, pfad):
    """Eine Zeile je Ort, damit ein Diff zeigt, welche Grenze sich geändert hat."""
    kopf = {
        "attribution": "Stadtteile: Stadt Karlsruhe, Liegenschaftsamt (CC0) · "
                       "Nachbarorte und Ortsmitten: © OpenStreetMap-Mitwirkende (ODbL)",
        "license": "ODbL-1.0",
        "abgerufen": stand,
        "hinweis": "Zeigt, wo Restaurants liegen. Kein Liefergebiet.",
    }
    zeilen = ",\n".join(json.dumps(o, ensure_ascii=False, separators=(",", ":")) for o in orte)
    neu = pfad + ".neu"
    with open(neu, "w", encoding="utf-8") as fh:
        fh.write('{"type":"FeatureCollection",\n')
        for k, v in kopf.items():
            fh.write(f"{json.dumps(k)}:{json.dumps(v, ensure_ascii=False)},\n")
        fh.write(f'"features":[\n{zeilen}\n]}}\n')
    os.replace(neu, pfad)


def main():
    parser = argparse.ArgumentParser(description="Ortsgrenzen laden (von Hand, nie im Wochenscan).")
    parser.add_argument("--overpass", help="gespeicherte Overpass-Antwort statt Abruf")
    args = parser.parse_args()
    try:
        stadt = _laden(STADT_URL)
        if args.overpass:
            with open(args.overpass, encoding="utf-8") as fh:
                osm = json.load(fh)
        else:
            osm = _laden(OVERPASS_URL, urllib.parse.urlencode({"data": ABFRAGE}).encode())
        orte = bauen(stadt, osm)
    except (OSError, ValueError, KeyError) as err:
        print(f"Abgebrochen, {export.ORTE_PATH} bleibt unverändert: {err}", file=sys.stderr)
        return 1
    schreiben(orte, date.today().isoformat(), export.ORTE_PATH)
    print(f"Geschrieben: {export.ORTE_PATH} ({len(orte)} Orte).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
