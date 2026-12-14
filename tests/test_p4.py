import unittest,tempfile
from pathlib import Path
from local_data import ingest,rank
class DataTest(unittest.TestCase):
    def test_ingest_rank(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"p.csv"
            p.write_text("player,minutes,goals,league,season,role\nA,900,10,L,S,R\nB,1800,10,L,S,R\nC,900,,L,S,R\nD,900,99,X,S,R\n")
            a=ingest(p,d)
            self.assertEqual(a["variables"]["goals"]["null"],1)
            self.assertEqual(a,ingest(p,d))
            r=rank(p,"goals",group={"league":"L","season":"S","role":"R"},per90=True)
            self.assertEqual(r["n"],2)
            self.assertEqual([x["value"] for x in r["ranking"]],[1,.5])
            with self.assertRaises(ValueError):rank(p,"goals")
