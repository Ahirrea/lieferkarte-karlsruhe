#!/usr/bin/env python3
"""Lieferkarte Karlsruhe – Export.

Liest ``data/restaurants.db`` und schreibt ``web/restaurants.json`` – das
Datenpaket, das die Leaflet-Karte lädt. Der GitHub-Actions-Workflow liest
``count`` und ``generatedAt`` daraus per ``jq`` für die Job-Summary.

Nur Standardbibliothek – keine externen Pakete nötig.
"""

import json
import math
import os
import re
import sqlite3
import sys
from datetime import datetime, timedelta, timezone

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "restaurants.db")
OUT_PATH = os.path.join(os.path.dirname(__file__), "web", "restaurants.json")
# Grenzen der Stadtteile und Nachbarorte (A-13, ADR-020), erzeugt von Hand mit
# ``tools/hole_grenzen.py``. Der Wochenscan fragt sie nie ab.
ORTE_PATH = os.path.join(os.path.dirname(__file__), "data", "ortsgrenzen.geojson")

# Rohes Änderungsprotokoll (jüngste Einträge), unabhängig vom Feed-Fenster.
RECENT_CHANGES_LIMIT = 50

# Änderungs-Feed („Diese Woche neu …"): Das Fenster beginnt am Vergleichs-Scan –
# dem jüngsten Scan, der mindestens so viele Tage vor dem letzten Scan liegt.
# Sechs statt sieben, weil der Sonntags-Workflow um Stunden versetzt startet
# (kürzester Wochenabstand bisher: 6,6 Tage). Ein zusätzlicher Scan unter der
# Woche zählt nicht als Vergleich, sonst verschwänden die Sonntagsmeldungen
# schon nach wenigen Tagen aus dem Feed.
FEED_MIN_SCAN_GAP_DAYS = 6

# Rückfall-Fenster, wenn die DB keine ``scan_runs`` enthält.
FEED_FALLBACK_DAYS = 7

# Neu gezeichnet statt neu: ein NEW und ein REMOVED aus demselben Scan mit
# gleichem Namen und weniger Abstand als dieser gelten als dasselbe Restaurant.
FEED_REDRAWN_MAX_METERS = 50

# Pro Änderungsart in den Feed exportierte Einträge. Die Gesamtzahl steht
# trotzdem in ``counts`` – das Frontend zeigt „… und N weitere". Verhindert,
# dass ein Massen-Ereignis (z. B. 245 neu getaggte takeaway-Werte) den Feed
# und die JSON aufbläht.
FEED_MAX_PER_TYPE = 12

# Reihenfolge der Gruppen im Feed; unbekannte Arten wandern ans Ende.
FEED_TYPE_ORDER = (
    "NEW", "REMOVED", "DELIVERY_CHANGED", "TAKEAWAY_CHANGED",
    "ADDRESS_CHANGED", "STATUS_CHANGED",
)


def _parse_ts(value):
    """ISO-Zeitstempel aus der DB parsen; bei Unfug ``None``."""
    try:
        return datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def _distance_m(a, b):
    """Abstand zweier Zeilen mit ``lat``/``lng`` in Metern (``inf`` ohne Koordinaten).

    Ebene Näherung – auf Stadtgröße genau genug.
    """
    if None in (a["lat"], a["lng"], b["lat"], b["lng"]):
        return math.inf
    dy = (a["lat"] - b["lat"]) * 111_320
    dx = (a["lng"] - b["lng"]) * 111_320 * math.cos(math.radians(a["lat"]))
    return math.hypot(dx, dy)


def _redrawn_ids(rows):
    """``changes.id`` aller NEW/REMOVED-Paare, die nur neu gezeichnet wurden.

    Wird ein Restaurant in OSM z. B. als Fläche statt als Punkt erfasst, bekommt
    es eine neue ``place_id``; der Voll-Scan protokolliert dann NEW *und*
    REMOVED. Jede Zeile gehört zu höchstens einem Paar, das nächste zuerst.
    """
    def key(row, value):
        name = (row[value] or row["name"] or "").strip().casefold()
        return (row["detected_at"], name) if name else None

    removed = {}
    for r in rows:
        if r["change_type"] == "REMOVED":
            removed.setdefault(key(r, "old_value"), []).append(r)

    candidates = []
    for new in rows:
        if new["change_type"] != "NEW":
            continue
        new_key = key(new, "new_value")
        if new_key is None:
            continue
        for old in removed.get(new_key, []):
            distance = _distance_m(new, old)
            if distance < FEED_REDRAWN_MAX_METERS:
                candidates.append((distance, new["id"], old["id"]))

    paired = set()
    for _, new_id, old_id in sorted(candidates):
        if new_id not in paired and old_id not in paired:
            paired.update((new_id, old_id))
    return paired


def _feed_window(conn):
    """Fenster des Feeds als ``(since, until)``; ``(None, None)`` ohne Daten.

    ``since`` ist der Vergleichs-Scan und gehört selbst **nicht** zum Fenster:
    seine Änderungen standen schon im vorigen Feed. Gibt es noch keinen Scan,
    der weit genug zurückliegt, ist es der Erstimport.
    """
    runs = [r["started_at"] for r in conn.execute(
        "SELECT started_at FROM scan_runs ORDER BY started_at")]
    if not runs:
        until = conn.execute("SELECT MAX(detected_at) AS t FROM changes").fetchone()["t"]
        until_dt = _parse_ts(until)
        if until_dt is None:
            return None, None
        return (until_dt - timedelta(days=FEED_FALLBACK_DAYS)).isoformat(), until

    until = runs[-1]
    until_dt = _parse_ts(until)
    if until_dt is None:
        return None, None
    limit = until_dt - timedelta(days=FEED_MIN_SCAN_GAP_DAYS)
    since = runs[0]
    for run in runs:
        run_dt = _parse_ts(run)
        if run_dt is not None and run_dt <= limit:
            since = run
    return since, until


def build_feed(conn):
    """Kuratiertes Änderungsprotokoll für den „Diese Woche neu"-Feed.

    Anders als ``recentChanges`` (rohe letzte N Zeilen) ist das hier die
    anzeigefertige Sicht:

    - nur Änderungen **seit dem Vergleichs-Scan** (``_feed_window``), im
      Wochentakt also genau die des jüngsten Scans,
    - **ohne den Erstimport**: der allererste Scan protokolliert jedes
      gefundene Restaurant als ``NEW`` (in diesem Repo 883 Zeilen) – das ist
      keine Neuigkeit, sondern der Anfangsbestand. Das Fenster beginnt daher
      frühestens **nach** dem ersten ``scan_runs``-Eintrag,
    - **ohne neu gezeichnete Restaurants** (``_redrawn_ids``): weder in
      ``items`` noch in ``counts``. ``changes`` selbst bleibt unverändert,
    - angereichert mit Name/Adresse/Koordinaten aus ``restaurants``, damit die
      Karte die Einträge anzeigen und anspringen kann.
    """
    since, until = _feed_window(conn)
    if since is None:
        return {"since": None, "until": None, "windowDays": None,
                "total": 0, "counts": {}, "items": []}

    rows = conn.execute(
        "SELECT c.id, c.place_id, c.change_type, c.old_value, c.new_value,"
        " c.detected_at, r.name, r.address, r.lat, r.lng, r.active"
        " FROM changes c LEFT JOIN restaurants r ON r.place_id = c.place_id"
        " WHERE c.detected_at > ?"
        " ORDER BY c.detected_at DESC, c.id DESC",
        (since,),
    ).fetchall()
    redrawn = _redrawn_ids(rows)

    counts = {}
    items = []
    for r in rows:
        if r["id"] in redrawn:
            continue
        change_type = r["change_type"]
        counts[change_type] = counts.get(change_type, 0) + 1
        if counts[change_type] > FEED_MAX_PER_TYPE:
            continue   # Gesamtzahl bleibt in counts, nur die Zeile fehlt
        # Name: aus dem Bestand, sonst aus der protokollierten Änderung
        # (NEW schreibt den Namen nach new_value, REMOVED nach old_value).
        name = r["name"] or r["new_value"] or r["old_value"] or r["place_id"]
        items.append({
            "placeId": r["place_id"],
            "type": change_type,
            "name": name,
            "address": r["address"],
            "lat": r["lat"],
            "lng": r["lng"],
            "oldValue": r["old_value"],
            "newValue": r["new_value"],
            "detectedAt": r["detected_at"],
            "active": bool(r["active"]),
        })

    # Nach Gruppen sortieren; innerhalb einer Gruppe bleibt die Reihenfolge
    # der Abfrage erhalten (neueste zuerst), weil sort() stabil ist.
    def group_key(item):
        try:
            return FEED_TYPE_ORDER.index(item["type"])
        except ValueError:
            return len(FEED_TYPE_ORDER)

    items.sort(key=group_key)

    return {
        "since": since,
        "until": until,
        # Tatsächliche Länge des Fensters, gerundet (im Wochentakt 7).
        "windowDays": round((_parse_ts(until) - _parse_ts(since))
                            / timedelta(days=1)),
        "total": sum(counts.values()),
        "counts": counts,
        "items": items,
    }


# Erlaubte Zeichen einer Rufnummer: Ziffern, ``+`` nur am Anfang, dazu die
# üblichen Trenner samt typografischer Striche (U+2010 bis U+2013).
_PHONE_CHARS = re.compile(r"\+?[0-9 ()./\-\u2010-\u2013]+")
# Was vor einem ``/`` stehen darf: höchstens ``+49`` und fünf Ziffern Vorwahl.
_PHONE_AREA = re.compile(r"(?:\+49)?[0-9]{1,5}")
_PHONE_TEL = re.compile(r"\+[1-9][0-9]{7,14}")


def _phone_digits(text):
    """Trenner entfernen und ``00`` am Anfang als ``+`` schreiben."""
    return re.sub(r"^00", "+", re.sub(r"[^+0-9]", "", text))


def _phone_tel(text):
    """Eine einzelne Schreibweise in ``+49…`` umwandeln, im Zweifel ``None``."""
    number = text.replace("(0)", "")
    if not _PHONE_CHARS.fullmatch(number):
        return None
    # „0721/1234567" ist eine Nummer, „0721 12345/46" sind zwei.
    if "/" in number:
        area, _, rest = number.partition("/")
        if "/" in rest or not _PHONE_AREA.fullmatch(_phone_digits(area)):
            return None
    tel = _phone_digits(number)
    if tel.startswith("0"):
        tel = "+49" + tel[1:]
    elif tel.startswith("+490"):
        tel = "+49" + tel[4:]
    # Keine deutsche Vorwahl beginnt nach der Ländervorwahl noch mit 0.
    if tel.startswith("+490") or not _PHONE_TEL.fullmatch(tel):
        return None
    return tel


def _phone_link(raw):
    """Rohtext aus OSM in ``{"tel": …, "text": …}`` umwandeln oder ``None``.

    ``tel`` besteht nur aus ``+`` und Ziffern, ``text`` ist die Schreibweise
    aus OSM. Die erste brauchbare Nummer gewinnt. Was nicht eindeutig ist,
    fällt weg: Eine falsch zusammengesetzte Nummer klingelt bei Fremden.
    Eine fehlende Vorwahl wird deshalb auch nicht als 0721 geraten.
    """
    for part in re.split(r"[;,]", raw or ""):
        text = " ".join(part.split())
        tel = _phone_tel(text)
        if tel:
            return {"tel": tel, "text": text}
    return None


def in_flaeche(x, y, flaechen):
    """Liegt der Punkt (Länge, Breite) in einem GeoJSON-MultiPolygon?

    Strahlverfahren über alle Ringe; ein Loch zählt dadurch von selbst als
    außen. Die halboffene Bedingung (``>`` nur auf einer Seite) gibt einem Punkt
    auf der gemeinsamen Grenze zweier Orte immer dieselbe Antwort.
    """
    innen = False
    for flaeche in flaechen:
        for ring in flaeche:
            for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    innen = not innen
    return innen


def load_orte():
    """Ortsgrenzen laden: ``[(eigenschaften, rahmen, flächen)]``.

    Fehlt die Datei oder ist sie unbrauchbar, läuft der Export ohne Orte weiter:
    Die Karte ist ohne Stadtteile nützlich, ohne neue Daten nicht (ADR-020).
    """
    try:
        with open(ORTE_PATH, encoding="utf-8") as fh:
            features = json.load(fh)["features"]
        orte = []
        for f in features:
            p = f["properties"]
            ort = {k: p[k] for k in ("key", "name", "gruppe", "artikel", "lat", "lng")}
            flaechen = f["geometry"]["coordinates"]
            punkte = [(x, y) for fl in flaechen for ring in fl for x, y in ring]
            xs, ys = zip(*punkte)
            orte.append((ort, (min(xs), min(ys), max(xs), max(ys)), flaechen))
        return orte
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as err:
        print(f"Warnung: Ortsgrenzen nicht nutzbar, Export ohne Orte ({err}).",
              file=sys.stderr)
        return []


def find_ort(orte, lat, lng):
    """Schlüssel des Ortes, in dem der Punkt liegt, oder ``None``."""
    if lat is None or lng is None:
        return None
    for ort, (x1, y1, x2, y2), flaechen in orte:
        if x1 <= lng <= x2 and y1 <= lat <= y2 and in_flaeche(lng, lat, flaechen):
            return ort["key"]
    return None


def export():
    if not os.path.exists(DB_PATH):
        print(f"DB nicht gefunden: {DB_PATH}", file=sys.stderr)
        print("  Erst scanner.py laufen lassen (Voll-Scan über Overpass).",
              file=sys.stderr)
        return 1

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        grenzen = load_orte()
        restaurants = []
        with_phone_tag = 0
        for r in conn.execute(
            "SELECT place_id, name, address, lat, lng, website, delivery, takeaway,"
            " opening_hours, cuisine, phone, open_note_id, business_status,"
            " first_seen, last_seen"
            " FROM restaurants WHERE active = 1 ORDER BY name COLLATE NOCASE"
        ):
            with_phone_tag += bool(r["phone"])
            restaurants.append({
                "placeId": r["place_id"],
                "name": r["name"],
                "address": r["address"],
                "lat": r["lat"],
                "lng": r["lng"],
                # Wo das Restaurant liegt, nicht wohin es liefert (A-13).
                "ort": find_ort(grenzen, r["lat"], r["lng"]),
                "website": r["website"],
                "delivery": None if r["delivery"] is None else bool(r["delivery"]),
                "takeaway": None if r["takeaway"] is None else bool(r["takeaway"]),
                "openingHours": r["opening_hours"],
                # Küchenstile als Liste; leer = nicht getaggt (unbekannt).
                "cuisines": r["cuisine"].split(";") if r["cuisine"] else [],
                # Wählbare Nummer oder null (nicht getaggt oder nicht eindeutig).
                "phone": _phone_link(r["phone"]),
                # Nummer einer offenen OSM-Notiz aus der Lieferkarte oder null
                # (A-9). Nur die Nummer, nie der Text.
                "openNote": r["open_note_id"],
                "businessStatus": r["business_status"],
                "firstSeen": r["first_seen"],
                "lastSeen": r["last_seen"],
            })

        changes = []
        for c in conn.execute(
            "SELECT place_id, change_type, old_value, new_value, detected_at"
            " FROM changes ORDER BY id DESC LIMIT ?",
            (RECENT_CHANGES_LIMIT,),
        ):
            changes.append({
                "placeId": c["place_id"],
                "type": c["change_type"],
                "oldValue": c["old_value"],
                "newValue": c["new_value"],
                "detectedAt": c["detected_at"],
            })

        feed = build_feed(conn)

        last_run = conn.execute(
            "SELECT started_at, mode FROM scan_runs ORDER BY id DESC LIMIT 1"
        ).fetchone()

        # Alle Stadtteile, auch ohne Restaurant: Dort wohnt trotzdem jemand.
        # Nachbarorte nur, wenn es dort etwas zu finden gibt.
        belegt = {r["ort"] for r in restaurants}
        orte = [ort for ort, _, _ in grenzen
                if ort["gruppe"] == "karlsruhe" or ort["key"] in belegt]

        payload = {
            "count": len(restaurants),
            "generatedAt": datetime.now(timezone.utc).isoformat(),
            "lastScanAt": last_run["started_at"] if last_run else None,
            "lastScanMode": last_run["mode"] if last_run else None,
            "attribution": "Daten & Karte: © OpenStreetMap-Mitwirkende (ODbL)",
            "orte": orte,
            "restaurants": restaurants,
            "recentChanges": changes,
            "feed": feed,
        }

        os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
        with open(OUT_PATH, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, ensure_ascii=False, indent=2)
            fh.write("\n")

        print(f"Geschrieben: {OUT_PATH} ({len(restaurants)} Restaurants, "
              f"{len(changes)} Änderungen, {feed['total']} im Feed "
              f"seit {feed['since'] or '–'}).")
        # Nur Zahlen, keine Nummern: Das Log der GitHub Action ist öffentlich.
        usable = [r for r in restaurants if r["phone"]]
        print(f"Telefon: {with_phone_tag} getaggt, davon {len(usable)} "
              f"brauchbar, davon {sum(r['delivery'] is True for r in usable)} "
              f"Lieferdienste.")
        print(f"Offene Notizen: bei "
              f"{sum(r['openNote'] is not None for r in restaurants)} "
              f"Restaurants vermerkt.")
        print(f"Orte: {len(orte)} wählbar, "
              f"{sum(r['ort'] is None for r in restaurants)} Restaurants ohne Ort.")
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(export())
