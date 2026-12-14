import unittest,tempfile
from pathlib import Path
from local_memory import Memory
class MemoryTest(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"memory.db";m=Memory(p)
            h=m.add("A","note1","tercer hombre")
            m.add("A","note1","tercer hombre")
            m.add("B","note2","tercer hombre")
            rows=Memory(p).search("A","tercer")
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0]["sha256"],h)
            self.assertEqual(Memory(p).search("C","tercer"),[])
            m.delete("A",h)
            self.assertEqual(m.search("A","tercer"),[])
