"""Stadtteile und Nachbarorte (A-13, ADR-019): Zuordnung, Grenzdatei, Zusagen.

Nur Standardbibliothek (unittest). Die Grenzdatei wird nur gelesen.
"""

import contextlib
import io
import json
import os
import re
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import export
import hole_grenzen
from tests.helpers import make_place, seed_db
from tests.test_export import ExportCase


def quadrat(x, y, kante=1.0):
    return [[x, y], [x + kante, y], [x + kante, y + kante], [x, y + kante], [x, y]]


def feature(key, flaechen, gruppe="karlsruhe"):
    return {"type": "Feature",
            "properties": {"key": key, "name": key.title(), "gruppe": gruppe,
                           "artikel": None, "lat": 0, "lng": 0, "quelle": "Test"},
            "geometry": {"type": "MultiPolygon", "coordinates": flaechen}}


class FlaecheTest(unittest.TestCase):
    def test_innen_und_aussen(self):
        self.assertTrue(export.in_flaeche(0.5, 0.5, [[quadrat(0, 0)]]))
        self.assertFalse(export.in_flaeche(1.5, 0.5, [[quadrat(0, 0)]]))

    def test_loch_zaehlt_als_aussen(self):
        flaeche = [[quadrat(0, 0, 3), quadrat(1, 1)]]
        self.assertFalse(export.in_flaeche(1.5, 1.5, flaeche))
        self.assertTrue(export.in_flaeche(0.5, 0.5, flaeche))

    def test_exklave(self):
        flaeche = [[quadrat(0, 0)], [quadrat(5, 5)]]
        self.assertTrue(export.in_flaeche(5.5, 5.5, flaeche))
        self.assertFalse(export.in_flaeche(3, 3, flaeche))

    def test_punkt_auf_gemeinsamer_grenze_hat_genau_einen_ort(self):
        links, rechts = [[quadrat(0, 0)]], [[quadrat(1, 0)]]
        self.assertEqual(export.in_flaeche(1, 0.5, links) + export.in_flaeche(1, 0.5, rechts), 1)
        unten, oben = [[quadrat(0, 0)]], [[quadrat(0, 1)]]
        self.assertEqual(export.in_flaeche(0.5, 1, unten) + export.in_flaeche(0.5, 1, oben), 1)


class ExportOrteTest(ExportCase):
    def setUp(self):
        super().setUp()
        self.orte_path = os.path.join(self.tmpdir.name, "orte.geojson")
        patcher = mock.patch.object(export, "ORTE_PATH", self.orte_path)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _grenzen(self, *features):
        with open(self.orte_path, "w", encoding="utf-8") as fh:
            json.dump({"type": "FeatureCollection", "features": features}, fh)

    def test_restaurant_bekommt_seinen_ort(self):
        self._grenzen(feature("mitte", [[quadrat(8, 48.5)]]),
                      feature("leer", [[quadrat(20, 20)]]),
                      feature("nachbar", [[quadrat(9, 48.5)]], "nachbarort"),
                      feature("nachbar-leer", [[quadrat(30, 30)]], "nachbarort"))
        seed_db(self.db_path, [make_place("node/1", name="A"),
                               make_place("node/2", name="B", lng=9.5),
                               make_place("node/3", name="C", lat=10.0)])
        payload = self._export()
        self.assertEqual({r["placeId"]: r["ort"] for r in payload["restaurants"]},
                         {"node/1": "mitte", "node/2": "nachbar", "node/3": None,
                          "node/4": "mitte"})   # node/4 aus ExportCase
        # Stadtteile immer, Nachbarorte nur mit mindestens einem Restaurant.
        self.assertEqual([o["key"] for o in payload["orte"]], ["mitte", "leer", "nachbar"])
        self.assertEqual(set(payload["orte"][0]),
                         {"key", "name", "gruppe", "artikel", "lat", "lng"})

    def _ohne_orte(self):
        fehler = io.StringIO()
        with contextlib.redirect_stderr(fehler):
            payload = self._export()          # prüft Exit-Code 0
        self.assertIn("Warnung", fehler.getvalue())
        self.assertEqual(payload["orte"], [])
        self.assertTrue(all(r["ort"] is None for r in payload["restaurants"]))
        self.assertEqual(payload["count"], 4)

    def test_fehlende_grenzdatei_bricht_nichts_ab(self):
        self._ohne_orte()

    def test_kaputte_grenzdatei_bricht_nichts_ab(self):
        for inhalt in ("{", "[]", "{}", '{"features": [{}]}', '{"features": [null]}',
                       '{"features": [{"properties": null}]}'):
            with self.subTest(inhalt):
                with open(self.orte_path, "w", encoding="utf-8") as fh:
                    fh.write(inhalt)
                self._ohne_orte()


class GrenzdateiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(export.ORTE_PATH, encoding="utf-8") as fh:
            cls.datei = json.load(fh)
        cls.orte = cls.datei["features"]

    def test_27_stadtteile_und_nachbarorte(self):
        gruppen = [o["properties"]["gruppe"] for o in self.orte]
        self.assertEqual(gruppen.count("karlsruhe"), 27)
        self.assertGreater(gruppen.count("nachbarort"), 0)
        self.assertEqual(len({o["properties"]["key"] for o in self.orte}), len(self.orte))

    def test_herkunft_steht_in_der_datei(self):
        self.assertIn("OpenStreetMap-Mitwirkende", self.datei["attribution"])
        self.assertIn("Stadt Karlsruhe", self.datei["attribution"])
        for o in self.orte:
            erwartet = ("Stadt Karlsruhe, CC0" if o["properties"]["gruppe"] == "karlsruhe"
                        else "OpenStreetMap relation/")
            self.assertTrue(o["properties"]["quelle"].startswith(erwartet))

    def test_mitte_liegt_in_der_flaeche_und_ringe_sind_zu(self):
        for o in self.orte:
            p = o["properties"]
            with self.subTest(p["name"]):
                self.assertTrue(export.in_flaeche(p["lng"], p["lat"], o["geometry"]["coordinates"]))
                for flaeche in o["geometry"]["coordinates"]:
                    for ring in flaeche:
                        self.assertEqual(ring[0], ring[-1])


class WerkzeugTest(unittest.TestCase):
    def test_schluessel(self):
        self.assertEqual(hole_grenzen.schluessel("Südstadt"), "suedstadt")
        self.assertEqual(hole_grenzen.schluessel("Weingarten (Baden)"), "weingarten-baden")

    def test_linien_werden_zu_ringen(self):
        def weg(rolle, *punkte):
            return {"type": "way", "role": rolle,
                    "geometry": [{"lon": x, "lat": y} for x, y in punkte]}
        rel = {"tags": {"name": "X"}, "members": [
            weg("outer", (0, 0), (3, 0), (3, 3)), weg("outer", (0, 0), (0, 3), (3, 3)),
            weg("inner", (1, 1), (2, 1), (2, 2), (1, 2), (1, 1))]}
        flaechen = hole_grenzen.multipolygon(rel)
        self.assertEqual([len(f) for f in flaechen], [2])
        self.assertFalse(export.in_flaeche(1.5, 1.5, flaechen))
        rel["members"].pop(0)
        with self.assertRaises(ValueError):
            hole_grenzen.multipolygon(rel)

    def test_fehlender_stadtteil_bricht_ab(self):
        with self.assertRaises(ValueError):
            hole_grenzen.bauen({"features": []}, {"elements": []})


class ZusagenTest(unittest.TestCase):
    def test_scan_fragt_keine_grenzen_ab(self):
        with open(os.path.join(ROOT, "scanner.py"), encoding="utf-8") as fh:
            self.assertNotIn("boundary", fh.read())
        with open(os.path.join(ROOT, ".github", "workflows", "weekly-scan.yml"),
                  encoding="utf-8") as fh:
            self.assertNotIn("hole_grenzen", fh.read())

    def test_seite_verspricht_keine_lieferung_in_den_ort(self):
        with open(os.path.join(ROOT, "web", "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        self.assertTrue("sagt, wo das Restaurant liegt. Ob bis zu dir geliefert wird, "
                        "weiß nur das Restaurant." in html)
        self.assertIsNone(re.search(r"\bin \$\{[^}]*ort[^}]*\}[^`]*liefer", html, re.I))


if __name__ == "__main__":
    unittest.main()
