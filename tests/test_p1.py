import unittest,tempfile
from pathlib import Path
from local_core import execute
class TestPlan(unittest.TestCase):
    def test_plan_and_denial(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"data.csv";p.write_text("player,minutes\nA,900\nB,500\n")
            a=Path(d)/"audit.db"
            s={"id":"a","tool":"filter_minutes","minimum":450,"depends":[]}
            t={"id":"b","tool":"filter_minutes","minimum":900,"depends":["a"]}
            self.assertEqual(execute([s,t],p,a)["results"]["b"]["count"],1)
            with self.assertRaises(ValueError):execute([dict(s,tool="shell")],p,a)
            with self.assertRaises(ValueError):execute([t,s],p,a)
