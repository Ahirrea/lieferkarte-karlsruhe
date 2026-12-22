"""Zusagen rund um den Standort (A-12): nur auf Antippen, nichts gespeichert."""

import os
import re
import unittest

WEB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")


class StandortTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(WEB, "index.html"), encoding="utf-8") as fh:
            html = fh.read()
        # Kommentare nennen die verbotenen Namen, deshalb nur der Code.
        cls.code = re.sub(r"^[ \t]*//[^\n]*$|/\*.*?\*/|<!--.*?-->", "", html, flags=re.M | re.S)

    def test_geortet_wird_nur_in_locate_me(self):
        self.assertEqual(self.code.count("getCurrentPosition("), 1)
        self.assertNotIn("watchPosition", self.code)
        # Definition, ?nearby=1 (App-Verknüpfung) und der Klick auf den Knopf.
        self.assertEqual(self.code.count("locateMe"), 3)
        self.assertIn('$nearMe.addEventListener("click", locateMe)', self.code)

    def test_nichts_wird_gespeichert(self):
        for name in ("localStorage", "sessionStorage", "document.cookie", "indexedDB"):
            self.assertNotIn(name, self.code)

    def test_standort_kommt_nicht_in_die_url(self):
        url = self.code.split("function writeUrlState()")[1].split("\n    }")[0]
        self.assertNotIn("meinOrt", url)

    def test_hinweis_auf_luftlinie_steht_da(self):
        self.assertIn("Ob bis zu dir geliefert wird, weiß nur das Restaurant.", self.code)


if __name__ == "__main__":
    unittest.main()
