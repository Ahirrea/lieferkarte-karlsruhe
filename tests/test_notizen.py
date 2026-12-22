"""Tests für die offenen OSM-Notizen (A-9, ADR-018).

Nur Standardbibliothek, ohne Netz: ``fetch_notes`` bzw. ``urlopen`` werden
ersetzt. Es wird nie eine Notiz abgesendet; der Scanner liest nur.
"""

import contextlib
import io
import json
import os
import re
import sqlite3
import sys
import tempfile
import unittest
import urllib.error
import urllib.parse
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import export
import scanner
from tests.helpers import TS1, TS2, make_place, seed_db

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "notiz_beispiel.json"), encoding="utf-8") as fh:
    BEISPIEL = json.load(fh)


def note(note_id, *texts, status="open"):
    """Eine Notiz im Format von ``/api/0.6/notes/search.json``."""
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [8.4, 49.0]},
        "properties": {
            "id": note_id,
            "status": status,
            "date_created": "2026-12-23 10:00:00 UTC",
            "comments": [
                {"date": "2026-12-23 10:00:00 UTC",
                 "action": "opened" if i == 0 else "commented",
                 "text": text, "html": f"<p>{text}</p>"}
                for i, text in enumerate(texts)
            ],
        },
    }


def text_for(pid):
    return (f"Lieferkarte Karlsruhe – Hinweis eines Gastes: „Testlokal“ ({pid}) "
            "liefert nach Hause. In OpenStreetMap fehlt das bisher. "
            "Bitte prüfen und delivery=yes eintragen. Danke!")


class MatchNotesTest(unittest.TestCase):
    def test_gemeinsamer_beispieltext_wird_zugeordnet(self):
        """Derselbe Text, den das Frontend baut (tests/notiz_beispiel.json)."""
        self.assertTrue(BEISPIEL["text"].startswith(scanner.NOTE_PREFIX))
        self.assertEqual(scanner.match_notes([note(7, BEISPIEL["text"])]),
                         {BEISPIEL["placeId"]: 7})

    def test_way_und_relation_werden_erkannt(self):
        found = scanner.match_notes([note(1, text_for("way/12")),
                                     note(2, text_for("relation/345"))])
        self.assertEqual(found, {"way/12": 1, "relation/345": 2})

    def test_meldezeile_falsche_angabe_zaehlt_auch(self):
        text = ("Lieferkarte Karlsruhe – mögliche falsche Angabe bei „X“ (node/5). "
                "Aktuell: Lieferung (delivery) ist als „ja“ getaggt. Danke!")
        self.assertEqual(scanner.match_notes([note(3, text)]), {"node/5": 3})

    def test_ohne_praefix_wird_ignoriert(self):
        self.assertEqual(scanner.match_notes(
            [note(1, "Das Lokal (node/5) liefert, sagt die Lieferkarte Karlsruhe –")]), {})

    def test_ohne_kennung_wird_ignoriert(self):
        self.assertEqual(scanner.match_notes(
            [note(1, "Lieferkarte Karlsruhe – „X“ liefert nach Hause.")]), {})

    def test_kennung_nur_im_spaeteren_kommentar_wird_ignoriert(self):
        self.assertEqual(scanner.match_notes(
            [note(1, "Hier fehlt etwas.", text_for("node/5"))]), {})

    def test_zwei_notizen_zu_einem_restaurant_die_aeltere_zaehlt(self):
        for order in ((40, 12), (12, 40)):
            found = scanner.match_notes([note(i, text_for("node/5")) for i in order])
            self.assertEqual(found, {"node/5": 12})

    def test_geschlossene_und_kaputte_eintraege_werden_uebersprungen(self):
        features = [
            note(1, text_for("node/1"), status="closed"),
            {"properties": {"id": 2, "comments": []}},
            {"properties": {"id": "x", "comments": [{"text": text_for("node/2")}]}},
            {"properties": None},
            "unsinn",
            note(9, text_for("node/9")),
        ]
        self.assertEqual(scanner.match_notes(features), {"node/9": 9})


class FetchNotesTest(unittest.TestCase):
    """Die Abfrage selbst, mit ersetztem ``urlopen``."""

    def _antwort(self, body):
        resp = mock.MagicMock()
        resp.read.return_value = body
        resp.__enter__.return_value = resp
        return resp

    def test_eine_get_abfrage_mit_user_agent_und_nur_offenen_notizen(self):
        body = json.dumps({"type": "FeatureCollection", "features": []}).encode()
        with mock.patch("urllib.request.urlopen",
                        return_value=self._antwort(body)) as urlopen:
            self.assertEqual(scanner.fetch_notes(), ([], 1))
        self.assertEqual(urlopen.call_count, 1)
        req = urlopen.call_args.args[0]
        self.assertEqual(req.get_method(), "GET")
        self.assertIsNone(req.data)
        self.assertEqual(req.get_header("User-agent"), scanner.USER_AGENT)
        url = urllib.parse.urlsplit(req.full_url)
        self.assertEqual(url.hostname, "api.openstreetmap.org")
        self.assertEqual(url.path, "/api/0.6/notes/search.json")
        query = urllib.parse.parse_qs(url.query)
        self.assertEqual(query["q"], ["Lieferkarte Karlsruhe"])
        self.assertEqual(query["closed"], ["0"])
        self.assertEqual(query["limit"], ["1000"])
        left, bottom, right, top = map(float, query["bbox"][0].split(","))
        self.assertLess(left, scanner.KARLSRUHE_LNG)
        self.assertLess(scanner.KARLSRUHE_LNG, right)
        self.assertLess(bottom, scanner.KARLSRUHE_LAT)
        self.assertLess(scanner.KARLSRUHE_LAT, top)
        # Rund 24 km Kantenlänge, weit unter der OSM-Grenze von 25 Quadratgrad.
        self.assertAlmostEqual(top - bottom, 0.2156, places=3)
        self.assertLess((right - left) * (top - bottom), 1)

    def test_kein_json_und_fehlende_features_sind_fehler(self):
        for body in (b"<html>Wartung</html>", b"[]", b'{"features": null}', b"{}"):
            with mock.patch("urllib.request.urlopen",
                            return_value=self._antwort(body)):
                with self.assertRaises(ValueError):
                    scanner.fetch_notes()

    def test_429_wird_wiederholt_dann_aufgegeben(self):
        fehler = urllib.error.HTTPError("u", 429, "Too Many Requests", None, None)
        with mock.patch("urllib.request.urlopen", side_effect=fehler) as urlopen, \
             mock.patch.object(scanner.time, "sleep") as sleep:
            with self.assertRaises(urllib.error.HTTPError):
                scanner.fetch_notes()
        self.assertEqual(urlopen.call_count, scanner.MAX_RETRIES + 1)
        self.assertEqual(sleep.call_count, scanner.MAX_RETRIES)


class ScanMitNotizenTest(unittest.TestCase):
    """Die Notiz-Abfrage ist nachrangig: Sie darf den Scan nie kippen."""

    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmpdir.cleanup)
        self.db_path = os.path.join(self.tmpdir.name, "restaurants.db")
        patcher = mock.patch.object(scanner, "DB_PATH", self.db_path)
        patcher.start()
        self.addCleanup(patcher.stop)
        seed_db(self.db_path, [make_place(f"node/{i}") for i in range(1, 6)])
        self._set("node/1", 111)
        self._set("node/2", 222)

    def _set(self, pid, note_id):
        conn = sqlite3.connect(self.db_path)
        conn.execute("UPDATE restaurants SET open_note_id = ? WHERE place_id = ?",
                     (note_id, pid))
        conn.commit()
        conn.close()

    def _notes(self):
        conn = sqlite3.connect(self.db_path)
        try:
            return dict(conn.execute(
                "SELECT place_id, open_note_id FROM restaurants"
                " WHERE open_note_id IS NOT NULL"))
        finally:
            conn.close()

    def _one(self, sql):
        conn = sqlite3.connect(self.db_path)
        try:
            return conn.execute(sql).fetchone()[0]
        finally:
            conn.close()

    def _scan(self, mode, ids, notes):
        elements = [{"type": "node", "id": i, "lat": 49.0, "lon": 8.4,
                     "tags": {"name": f"Restaurant node/{i}"}} for i in ids]
        kw = ({"side_effect": notes} if isinstance(notes, Exception)
              else {"return_value": (notes, 1)})
        err = io.StringIO()
        with mock.patch.object(scanner, "fetch_overpass", return_value=(elements, 1)), \
             mock.patch.object(scanner, "fetch_notes", **kw), \
             contextlib.redirect_stdout(io.StringIO()), \
             contextlib.redirect_stderr(err):
            code = scanner.run_scan(mode)
        return code, err.getvalue()

    def test_treffer_werden_gesetzt_alle_anderen_geleert(self):
        code, _ = self._scan("full", range(1, 6), [note(900, text_for("node/3"))])
        self.assertEqual(code, 0)
        self.assertEqual(self._notes(), {"node/3": 900})
        self.assertEqual(self._one(
            "SELECT api_calls FROM scan_runs ORDER BY id DESC LIMIT 1"), 2)

    def test_leere_antwort_ist_gueltig_und_leert_alle(self):
        code, _ = self._scan("full", range(1, 6), [])
        self.assertEqual(code, 0)
        self.assertEqual(self._notes(), {})

    def test_gescheiterte_abfrage_aendert_weder_exit_code_noch_vermerke(self):
        for fehler in (urllib.error.URLError("kein Netz"),
                       urllib.error.HTTPError("u", 503, "x", None, None),
                       ValueError("Antwort ohne 'features'")):
            code, err = self._scan("full", range(1, 6), fehler)
            self.assertEqual(code, 0)
            self.assertIn("Notiz-Abfrage fehlgeschlagen", err)
            self.assertEqual(self._notes(), {"node/1": 111, "node/2": 222})
        # Der Scan selbst lief: nur der Overpass-Aufruf ist gezählt.
        self.assertEqual(self._one(
            "SELECT api_calls FROM scan_runs ORDER BY id DESC LIMIT 1"), 1)

    def test_kaputte_notiz_in_der_antwort_laesst_alles_stehen(self):
        """Scheitert die Auswertung, wird nichts halb geschrieben."""
        with mock.patch.object(scanner, "match_notes", side_effect=TypeError("x")):
            code, _ = self._scan("full", range(1, 6), [note(1, text_for("node/3"))])
        self.assertEqual(code, 0)
        self.assertEqual(self._notes(), {"node/1": 111, "node/2": 222})

    def test_removed_leert_den_vermerk(self):
        code, _ = self._scan("full", range(2, 6), urllib.error.URLError("kein Netz"))
        self.assertEqual(code, 0)
        self.assertEqual(self._notes(), {"node/2": 222})
        self.assertEqual(self._one(
            "SELECT active FROM restaurants WHERE place_id = 'node/1'"), 0)

    def test_notiz_zu_entferntem_oder_fremdem_restaurant_wird_nicht_vermerkt(self):
        self._scan("full", range(2, 6), [note(1, text_for("node/1")),
                                         note(2, text_for("node/999")),
                                         note(3, text_for("node/4"))])
        self.assertEqual(self._notes(), {"node/4": 3})

    def test_light_liest_notizen_und_markiert_nichts_als_removed(self):
        code, _ = self._scan("light", range(2, 6), [note(5, text_for("node/1"))])
        self.assertEqual(code, 0)
        self.assertEqual(self._notes(), {"node/1": 5})
        self.assertEqual(self._one(
            "SELECT COUNT(*) FROM restaurants WHERE active = 0"), 0)

    def test_vermerke_stehen_nie_in_changes(self):
        before = self._one("SELECT COUNT(*) FROM changes")
        self._scan("full", range(1, 6), [note(900, text_for("node/3"))])
        self._scan("full", range(1, 6), [])
        self.assertEqual(self._one("SELECT COUNT(*) FROM changes"), before)

    def test_overpass_fehler_fragt_notizen_gar_nicht_erst_ab(self):
        with mock.patch.object(scanner, "fetch_overpass",
                               side_effect=RuntimeError("HTTP 504")), \
             mock.patch.object(scanner, "fetch_notes") as fetch_notes, \
             contextlib.redirect_stdout(io.StringIO()), \
             contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(scanner.run_scan("full"), 1)
        fetch_notes.assert_not_called()
        self.assertEqual(self._notes(), {"node/1": 111, "node/2": 222})

    def test_alte_db_erhaelt_die_spalte(self):
        conn = sqlite3.connect(":memory:")
        self.addCleanup(conn.close)
        scanner.init_db(conn)
        conn.execute("ALTER TABLE restaurants DROP COLUMN open_note_id")
        scanner.init_db(conn)
        cols = {row[1] for row in conn.execute("PRAGMA table_info(restaurants)")}
        self.assertIn("open_note_id", cols)


class ExportOpenNoteTest(unittest.TestCase):
    def test_json_feld_nummer_oder_null_und_zaehlzeile(self):
        tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(tmpdir.cleanup)
        db_path = os.path.join(tmpdir.name, "restaurants.db")
        out_path = os.path.join(tmpdir.name, "restaurants.json")
        seed_db(db_path, [make_place("node/1"), make_place("node/2")], ts=TS1)
        conn = sqlite3.connect(db_path)
        scanner.apply_notes(conn, {"node/2": 4711})
        conn.close()
        out = io.StringIO()
        with mock.patch.object(export, "DB_PATH", db_path), \
             mock.patch.object(export, "OUT_PATH", out_path), \
             contextlib.redirect_stdout(out):
            self.assertEqual(export.export(), 0)
        with open(out_path, encoding="utf-8") as fh:
            data = json.load(fh)
        notes = {r["placeId"]: r["openNote"] for r in data["restaurants"]}
        self.assertEqual(notes, {"node/1": None, "node/2": 4711})
        self.assertIn("Offene Notizen: bei 1 Restaurants vermerkt.", out.getvalue())
        self.assertNotIn("4711", out.getvalue())


class FrontendSchnittstelleTest(unittest.TestCase):
    """Präfix und Regeln, die sich Frontend und Scanner teilen."""

    def setUp(self):
        with open(os.path.join(HERE, "..", "web", "index.html"), encoding="utf-8") as fh:
            self.html = fh.read()

    def test_praefix_steht_woertlich_im_frontend(self):
        self.assertTrue(f'"{scanner.NOTE_PREFIX}"' in self.html,
                        "NOTE_PREFIX fehlt als Zeichenkette in web/index.html")

    def test_schalter_ist_aus_bis_zur_ankuendigung(self):
        """A-9 geht erst live, wenn der Meldeweg im OSM-Forum angekündigt ist.

        Wer den Schalter einschaltet, ändert diesen Test bewusst mit.
        """
        self.assertEqual(re.findall(r"const NOTIZ_FRAGE_AKTIV = (\w+);", self.html),
                         ["false"])

    def test_seite_sendet_nichts_an_openstreetmap(self):
        """ADR-018: kein Aufruf der OSM-API aus der Seite, kein Speicher."""
        for verboten in ("api.openstreetmap.org", "XMLHttpRequest", "sendBeacon"):
            self.assertFalse(verboten in self.html, verboten)
        # Der einzige fetch der Seite lädt die eigenen Daten.
        self.assertEqual(re.findall(r"\bfetch\(([^,)]*)", self.html),
                         ['"restaurants.json"'])
        self.assertIsNone(re.search(r"(local|session)Storage\s*[.\[]", self.html))


if __name__ == "__main__":
    unittest.main()
