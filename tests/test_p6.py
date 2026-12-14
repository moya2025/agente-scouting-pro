import unittest,tempfile,json
from pathlib import Path
from local_reporting import save_report,render_report
class ReportTest(unittest.TestCase):
    def test_roundtrip(self):
        r={"title":"Informe","sections":[{"title":"Ataque","observation":"<script>bad</script>","interpretation":"Hipótesis","source":"clip 1"}]}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"report.json";save_report(p,r)
            self.assertEqual(json.loads(p.read_text(encoding="utf-8")),r)
            out=render_report(r)
            self.assertNotIn("<script>",out)
            self.assertIn("revisión humana pendiente",out)
