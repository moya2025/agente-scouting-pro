import unittest,tempfile
from pathlib import Path
from local_sources import catalog,import_authorized
class SourceTest(unittest.TestCase):
    def test_catalog(self):
        rows=catalog()
        self.assertEqual(len(rows),18)
        self.assertEqual(len({s["id"] for s in rows}),18)
        self.assertTrue(all(not s["network_default"] for s in rows))
    def test_import(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.csv";p.write_text("player,minutes\nA,900\n")
            with self.assertRaises(PermissionError):import_authorized("fbref",p,d,"test")
            with self.assertRaises(PermissionError):import_authorized("sportmonks",p,d,"")
            r=import_authorized("sportmonks",p,d,"synthetic test only")
            self.assertEqual(r["profile"]["rows"],1)
            self.assertFalse(r["network_used"])
