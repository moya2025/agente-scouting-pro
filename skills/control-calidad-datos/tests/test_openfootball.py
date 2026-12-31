import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'conectores-fuentes'/'scripts'))
from base_ligas import tanteo_openfootball
class Test(unittest.TestCase):
 def test_format_dict(self):self.assertEqual(tanteo_openfootball({'ft':[2,1]}),[2,1])
 def test_format_list(self):self.assertEqual(tanteo_openfootball([0,0]),[0,0])
 def test_unknown(self):self.assertEqual(tanteo_openfootball(None),[None,None])
 def test_malformed(self):self.assertEqual(tanteo_openfootball([1]),[None,None])
 def test_invalid(self):self.assertEqual(tanteo_openfootball({'ft':[True,1]}),[None,None])
if __name__=='__main__':unittest.main()
