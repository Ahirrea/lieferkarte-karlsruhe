"""Tests für export.py – DB nach web/restaurants.json.

Nur Standardbibliothek (unittest). Arbeitet komplett in einem
Temporär-Verzeichnis; die echte DB und das echte JSON bleiben unberührt.
"""

import contextlib
import io
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import export
from tests.helpers import TS1, TS2, make_place, seed_db

# Deckt alle drei Zustände von delivery/takeaway (true/false/null), Küchenstile
# (mehrfach/einfach/ungetaggt) und die Sortierung unabhängig von
# Groß-/Kleinschreibung ab.
FIXTURE_PLACES = [
    make_place("node/1", name="Zebra Grill", delivery=1, takeaway=1,
               opening_hours="Mo-Su 11:00-22:00", cuisine="burger;american"),
    make_place("node/2", name="alpha Pizza", delivery=0, cuisine="pizza"),
    make_place("node/3", name="Curry Eck", takeaway=0),
    make_place("node/4", name="Beta Sushi", delivery=1,
               website="https://beta-sushi.example", cuisine="sushi"),
]


class ExportCase(unittest.TestCase):
    """Gemeinsames Setup: Temp-DB + Temp-JSON, echte Dateien bleiben unberührt."""

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.db_path = os.path.join(self.tmpdir.name, "restaurants.db")
        self.out_path = os.path.join(self.tmpdir.name, "web", "restaurants.json")
        for attr, value in (("DB_PATH", self.db_path), ("OUT_PATH", self.out_path)):
            patcher = mock.patch.object(export, attr, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        seed_db(self.db_path, FIXTURE_PLACES)

    def _export(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(export.export(), 0)
        with open(self.out_path, encoding="utf-8") as fh:
            return json.load(fh)


class ExportTest(ExportCase):
    def test_json_struktur_und_pflichtfelder(self):
        payload = self._export()
        # Felder, die Workflow (jq) und Frontend erwarten.
        for key in ("count", "generatedAt", "lastScanAt", "lastScanMode",
                    "attribution", "restaurants", "recentChanges", "feed"):
            self.assertIn(key, payload)
        self.assertEqual(payload["count"], len(FIXTURE_PLACES))
        self.assertEqual(payload["count"], len(payload["restaurants"]))
        self.assertEqual(payload["lastScanMode"], "full")

    def test_odbl_attribution_ist_enthalten(self):
        """ODbL-Pflicht: die OSM-Attribution darf nie verschwinden."""
        payload = self._export()
        self.assertIn("© OpenStreetMap-Mitwirkende", payload["attribution"])

    def test_delivery_und_takeaway_sind_bool_oder_null(self):
        payload = self._export()
        for r in payload["restaurants"]:
            self.assertIn(r["delivery"], (True, False, None))
            self.assertIn(r["takeaway"], (True, False, None))
        # Die Fixtures enthalten bewusst alle drei Fälle.
        self.assertEqual({r["delivery"] for r in payload["restaurants"]},
                         {True, False, None})
        self.assertEqual({r["takeaway"] for r in payload["restaurants"]},
                         {True, False, None})

    def test_cuisines_sind_immer_eine_liste(self):
        payload = self._export()
        by_id = {r["placeId"]: r for r in payload["restaurants"]}
        for r in payload["restaurants"]:
            self.assertIsInstance(r["cuisines"], list)
        # Mehrfachwert wird zur Liste, ungetaggt zur leeren Liste.
        self.assertEqual(by_id["node/1"]["cuisines"], ["burger", "american"])
        self.assertEqual(by_id["node/2"]["cuisines"], ["pizza"])
        self.assertEqual(by_id["node/3"]["cuisines"], [])

    def test_entfernte_restaurants_werden_nicht_exportiert(self):
        conn = sqlite3.connect(self.db_path)
        conn.execute("UPDATE restaurants SET active = 0 WHERE place_id = 'node/1'")
        conn.commit()
        conn.close()
        payload = self._export()
        self.assertEqual(payload["count"], len(FIXTURE_PLACES) - 1)
        ids = [r["placeId"] for r in payload["restaurants"]]
        self.assertNotIn("node/1", ids)

    def test_sortierung_nach_name(self):
        payload = self._export()
        names = [r["name"] for r in payload["restaurants"]]
        self.assertEqual(names, ["alpha Pizza", "Beta Sushi", "Curry Eck",
                                 "Zebra Grill"])

    def test_fehlende_db_gibt_fehler_und_schreibt_nichts(self):
        os.remove(self.db_path)
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(export.export(), 1)
        self.assertFalse(os.path.exists(self.out_path))


class PhoneLinkTest(unittest.TestCase):
    """Rohtext -> wählbare Nummer. Alle Nummern sind erfunden (A-7)."""

    KARLSRUHE = "+497211234567"

    def _tel(self, raw):
        link = export._phone_link(raw)
        if link is None:
            return None
        self.assertEqual(set(link), {"tel", "text"})
        self.assertRegex(link["tel"], r"\A\+[1-9][0-9]{7,14}\Z")
        return link["tel"]

    def test_schreibweisen_derselben_nummer(self):
        for raw in ("+49 721 1234567", "0049 721 1234567", "0721/1234567",
                    "0721 / 1234567", "(0721) 1234567", "0721 - 123 45 67",
                    "0721\u20131234567", "0721.123.4567", "+49 721/1234567",
                    "+49 (0)721 1234567", "+49 (0)721/1234567",
                    "+49 0721 1234567", "0049 (0) 721 1234567",
                    "0721\u00a01234567"):
            with self.subTest(raw=raw):
                self.assertEqual(self._tel(raw), self.KARLSRUHE)

    def test_erste_brauchbare_nummer_gewinnt(self):
        for raw in ("0721 1234567; 0170 1234567", "0721 1234567, 0170 1234567",
                    "siehe Website; 0721 1234567", "1234567;0721 1234567"):
            with self.subTest(raw=raw):
                self.assertEqual(export._phone_link(raw),
                                 {"tel": self.KARLSRUHE, "text": "0721 1234567"})

    def test_mobil_und_ausland_bleiben(self):
        self.assertEqual(self._tel("0170 1234567"), "+491701234567")
        self.assertEqual(self._tel("+33 3 88 12 34 56"), "+33388123456")

    def test_text_ist_die_schreibweise_aus_osm(self):
        self.assertEqual(export._phone_link("  +49 (0)721 \t 1234567 ")["text"],
                         "+49 (0)721 1234567")

    def test_im_zweifel_keine_nummer(self):
        for raw in (None, "", " ; ,", "+", "0721 12345/46", "0721/12345/46",
                    "/0721 1234567", "1234567", "110", "0721 12",
                    "+49 00721 1234567", "0721 1234567 ext. 4",
                    "0721 1234567 +49 170 1234567",
                    "0721 1234567 0170 1234567", "javascript:alert(1)",
                    "\u0660\u0667\u0662\u0661 1234567",
                    '0721 1234567"><script>'):
            with self.subTest(raw=raw):
                self.assertIsNone(self._tel(raw))


class PhoneExportTest(ExportCase):
    def test_json_feld_und_zaehlzeile_ohne_nummern(self):
        seed_db(self.db_path, [
            make_place("node/1", delivery=1, phone="0721/1234567"),
            make_place("node/2", phone="0170 1234567"),
            make_place("node/3", delivery=1, phone="1234567"),
            make_place("node/4", delivery=1),
        ], ts=TS2)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(export.export(), 0)
        with open(self.out_path, encoding="utf-8") as fh:
            phones = {r["placeId"]: r["phone"] for r in json.load(fh)["restaurants"]}
        self.assertEqual(phones, {
            "node/1": {"tel": "+497211234567", "text": "0721/1234567"},
            "node/2": {"tel": "+491701234567", "text": "0170 1234567"},
            "node/3": None, "node/4": None,
        })
        self.assertIn("Telefon: 3 getaggt, davon 2 brauchbar, davon 1 Lieferdienste.",
                      out.getvalue())
        # Das Log der GitHub Action ist öffentlich.
        self.assertNotIn("1234567", out.getvalue())


class FeedTest(ExportCase):
    """Änderungs-Feed („Diese Woche neu …") – ``feed`` in restaurants.json."""

    def test_erstimport_erscheint_nicht_im_feed(self):
        """Der erste Scan protokolliert jedes Restaurant als NEW – kein Feed-Stoff."""
        feed = self._export()["feed"]
        self.assertEqual(feed["total"], 0)
        self.assertEqual(feed["items"], [])
        self.assertEqual(feed["counts"], {})
        # Das rohe Protokoll enthält die NEW-Zeilen weiterhin.
        self.assertEqual(len(self._export()["recentChanges"]), len(FIXTURE_PLACES))

    def test_neue_und_geaenderte_landen_im_feed(self):
        seed_db(self.db_path, FIXTURE_PLACES + [
            make_place("node/5", name="Neu am Markt", delivery=1),
            make_place("node/2", name="alpha Pizza", delivery=1),   # war 0
        ], ts=TS2)
        feed = self._export()["feed"]

        self.assertEqual(feed["counts"], {"NEW": 1, "DELIVERY_CHANGED": 1})
        self.assertEqual(feed["total"], 2)
        self.assertEqual(feed["until"], TS2)
        self.assertEqual((feed["since"], feed["windowDays"]), (TS1, 1))

        neu = feed["items"][0]
        self.assertEqual((neu["type"], neu["placeId"]), ("NEW", "node/5"))
        # Für die Karte angereichert: Name, Adresse, Koordinaten, Zustand.
        self.assertEqual(neu["name"], "Neu am Markt")
        self.assertEqual((neu["lat"], neu["lng"]), (49.0, 8.4))
        self.assertIn("Kaiserstraße", neu["address"])
        self.assertTrue(neu["active"])
        self.assertEqual(neu["detectedAt"], TS2)

        geaendert = feed["items"][1]
        self.assertEqual(geaendert["type"], "DELIVERY_CHANGED")
        self.assertEqual((geaendert["oldValue"], geaendert["newValue"]),
                         ("nein", "ja"))

    def test_entfernte_bleiben_mit_namen_im_feed(self):
        """REMOVED-Einträge fehlen in `restaurants` – der Feed nennt sie trotzdem."""
        seed_db(self.db_path, [p for p in FIXTURE_PLACES
                               if p["place_id"] != "node/1"], ts=TS2)
        payload = self._export()
        self.assertNotIn("node/1", [r["placeId"] for r in payload["restaurants"]])

        removed = [it for it in payload["feed"]["items"] if it["type"] == "REMOVED"]
        self.assertEqual(len(removed), 1)
        self.assertEqual(removed[0]["placeId"], "node/1")
        self.assertEqual(removed[0]["name"], "Zebra Grill")
        self.assertFalse(removed[0]["active"])
        self.assertIsNotNone(removed[0]["lat"])   # anspringbar auf der Karte

    def test_gruppen_reihenfolge_neu_zuerst(self):
        seed_db(self.db_path, [
            make_place("node/2", name="alpha Pizza", delivery=1),          # DELIVERY
            make_place("node/3", name="Curry Eck", takeaway=1),            # TAKEAWAY
            make_place("node/4", name="Beta Sushi", delivery=1,
                       address="Neue Straße 2, 76133 Karlsruhe"),          # ADDRESS
            make_place("node/6", name="Frischling"),                       # NEW
        ], ts=TS2)   # node/1 fehlt -> REMOVED
        typen = [it["type"] for it in self._export()["feed"]["items"]]
        self.assertEqual(typen, ["NEW", "REMOVED", "DELIVERY_CHANGED",
                                 "TAKEAWAY_CHANGED", "ADDRESS_CHANGED"])

    def test_aeltere_aenderungen_fallen_aus_dem_zeitfenster(self):
        seed_db(self.db_path, FIXTURE_PLACES + [make_place("node/5")], ts=TS2)
        spaeter = "2026-03-01T00:00:00+00:00"   # weit mehr als 7 Tage nach TS2
        seed_db(self.db_path, FIXTURE_PLACES + [
            make_place("node/5"), make_place("node/6"),
        ], ts=spaeter)

        feed = self._export()["feed"]
        self.assertEqual(feed["until"], spaeter)
        self.assertEqual(feed["since"], TS2)   # der Vergleichs-Scan
        # Nur node/6 (aus dem letzten Scan) ist noch im Fenster.
        self.assertEqual([it["placeId"] for it in feed["items"]], ["node/6"])

    # -- Fenster: Vergleichs-Scan statt „minus 7 Tage" ----------------------

    def _scan(self, ts, *extra, ohne=()):
        """Voll-Scan mit dem Grundbestand plus ``extra``, minus ``ohne``."""
        seed_db(self.db_path, [p for p in FIXTURE_PLACES
                               if p["place_id"] not in ohne] + list(extra), ts=ts)

    def test_vorwoche_kommt_nicht_wieder_egal_wann_der_scan_startet(self):
        """Der Fall vom 2026-08-02: 2 min früher gestartet, Vorwoche doppelt."""
        neu = make_place("node/5")
        for start in ("2026-08-02T08:24:28.402985+00:00",    # 2 min früher
                      "2026-08-02T08:28:00.000001+00:00",    # etwas später
                      "2026-08-02T00:30:00.000001+00:00"):   # 8 h früher
            with self.subTest(start=start):
                os.remove(self.db_path)
                self._scan(TS1)
                self._scan("2026-07-26T08:26:27.839149+00:00", neu)
                self._scan(start, neu)
                feed = self._export()["feed"]
                self.assertEqual((feed["total"], feed["items"]), (0, []))
                self.assertEqual(feed["since"], "2026-07-26T08:26:27.839149+00:00")
                self.assertEqual(feed["until"], start)
                self.assertEqual(feed["windowDays"], 7)

    def test_zusatz_scan_unter_der_woche_laesst_sonntag_stehen(self):
        fuenf, sechs, sieben = (make_place(f"node/{i}") for i in (5, 6, 7))
        self._scan("2026-08-02T06:00:00+00:00", fuenf)
        self._scan("2026-08-09T06:00:00+00:00", fuenf, sechs)
        self._scan("2026-08-12T06:00:00+00:00", fuenf, sechs)   # Mittwoch, leer
        feed = self._export()["feed"]
        self.assertEqual([it["placeId"] for it in feed["items"]], ["node/6"])
        # Daran erkennt das Frontend, dass der jüngste Scan leer war.
        self.assertNotEqual(feed["items"][0]["detectedAt"], feed["until"])

        # Der nächste Sonntag vergleicht wieder mit Sonntag, nicht mit Mittwoch.
        self._scan("2026-08-16T06:00:00+00:00", fuenf, sechs, sieben)
        feed = self._export()["feed"]
        self.assertEqual(feed["since"], "2026-08-09T06:00:00+00:00")
        self.assertEqual([it["placeId"] for it in feed["items"]], ["node/7"])

    def test_mehrere_scans_am_einrichtungstag(self):
        """Drei Läufe an einem Tag: Vergleich ist der Erstimport, nicht −15 min."""
        self._scan("2026-01-01T00:15:00+00:00", make_place("node/5"))
        self._scan("2026-01-01T01:45:00+00:00", make_place("node/5"))
        feed = self._export()["feed"]
        self.assertEqual(feed["since"], TS1)
        self.assertEqual([it["placeId"] for it in feed["items"]], ["node/5"])

    # -- F3: neu gezeichnet ist nicht neu -----------------------------------

    WERK = {"lat": 49.0100, "lng": 8.4000}
    NEBENAN = {"lat": 49.01003, "lng": 8.40003}   # rund 4 m daneben

    def test_neu_gezeichnetes_restaurant_ist_keine_meldung(self):
        self._scan("2026-08-02T06:00:00+00:00",
                   make_place("way/1", name="[pizza]werk", **self.WERK),
                   make_place("way/2", name="[pasta]werk", **self.WERK))
        self._scan("2026-08-09T06:00:00+00:00",
                   make_place("way/3", name=" [Pizza]Werk ", **self.NEBENAN))
        payload = self._export()
        # [pasta]werk schloss 4 m daneben: anderer Name, echte Meldung.
        self.assertEqual(payload["feed"]["counts"], {"REMOVED": 1})
        self.assertEqual(payload["feed"]["total"], 1)
        self.assertEqual([it["placeId"] for it in payload["feed"]["items"]], ["way/2"])
        # Das Protokoll behält beide IDs.
        roh = {(c["placeId"], c["type"]) for c in payload["recentChanges"]}
        self.assertLessEqual({("way/3", "NEW"), ("way/1", "REMOVED")}, roh)

    def test_umzug_ueber_50_m_bleibt_eine_meldung(self):
        self._scan("2026-08-02T06:00:00+00:00",
                   make_place("node/5", name="Lotus", lat=49.0100, lng=8.4))
        self._scan("2026-08-09T06:00:00+00:00",
                   make_place("node/6", name="Lotus", lat=49.0105, lng=8.4))   # 56 m
        self.assertEqual(self._export()["feed"]["counts"], {"NEW": 1, "REMOVED": 1})

    def test_paar_aus_verschiedenen_scans_bleibt_eine_meldung(self):
        self._scan("2026-08-02T06:00:00+00:00",
                   make_place("node/5", name="Lotus", **self.WERK))
        self._scan("2026-08-09T06:00:00+00:00")
        self._scan("2026-08-12T06:00:00+00:00",
                   make_place("node/6", name="Lotus", **self.WERK))
        self.assertEqual(self._export()["feed"]["counts"], {"NEW": 1, "REMOVED": 1})

    def test_jede_zeile_gehoert_zu_hoechstens_einem_paar(self):
        """Zwei neue neben einem entfernten: eines davon ist wirklich neu."""
        self._scan("2026-08-02T06:00:00+00:00",
                   make_place("node/5", name="Lotus", **self.WERK))
        self._scan("2026-08-09T06:00:00+00:00",
                   make_place("node/6", name="Lotus", lat=49.0103, lng=8.4),   # 33 m
                   make_place("node/7", name="Lotus", **self.NEBENAN))
        feed = self._export()["feed"]
        self.assertEqual([(it["type"], it["placeId"]) for it in feed["items"]],
                         [("NEW", "node/6")])

    def test_ohne_koordinaten_kein_paar(self):
        self._scan("2026-08-02T06:00:00+00:00",
                   make_place("node/5", name="Lotus", lat=None, lng=None))
        self._scan("2026-08-09T06:00:00+00:00",
                   make_place("node/6", name="Lotus", lat=None, lng=None))
        self.assertEqual(self._export()["feed"]["counts"], {"NEW": 1, "REMOVED": 1})

    def test_massenaenderung_wird_gekappt_zahl_bleibt_vollstaendig(self):
        viele = [make_place(f"node/1{i}") for i in range(export.FEED_MAX_PER_TYPE + 5)]
        seed_db(self.db_path, FIXTURE_PLACES + viele, ts=TS2)
        feed = self._export()["feed"]

        self.assertEqual(feed["counts"]["NEW"], len(viele))
        self.assertEqual(len(feed["items"]), export.FEED_MAX_PER_TYPE)
        self.assertEqual(feed["total"], len(viele))

    def test_feed_ohne_scan_runs_stuerzt_nicht_ab(self):
        """Läuft der Export auf einer DB ohne scan_runs, bleibt der Feed leer."""
        conn = sqlite3.connect(self.db_path)
        conn.execute("DELETE FROM scan_runs")
        conn.commit()
        conn.close()
        payload = self._export()
        self.assertIsNone(payload["lastScanAt"])
        # Ohne scan_runs gibt es keinen Erstimport-Zeitstempel: der jüngste
        # Änderungs-Zeitstempel wird zum Anker, alles im Fenster ist Feed.
        self.assertEqual(payload["feed"]["until"], TS1)
        self.assertEqual(payload["feed"]["counts"], {"NEW": len(FIXTURE_PLACES)})


if __name__ == "__main__":
    unittest.main()
