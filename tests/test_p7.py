import unittest,tempfile
from pathlib import Path
from local_learning import Corrections
class LearningTest(unittest.TestCase):
    def test_decisions(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"corrections.db";c=Corrections(p)
            a=c.propose("A","pase","tercer hombre")
            b=c.propose("A","x","y")
            self.assertEqual(c.accepted("A"),[])
            with self.assertRaises(ValueError):c.decide("B",a,True)
            c.decide("A",a,True);c.decide("A",b,False)
            self.assertEqual(Corrections(p).accepted("A"),[("pase","tercer hombre")])
            with self.assertRaises(ValueError):c.decide("A",a,False)
