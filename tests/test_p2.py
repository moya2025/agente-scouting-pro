import unittest
from pathlib import Path
from local_skills import inventory
class InventoryTest(unittest.TestCase):
    def test_inventory(self):
        rows=inventory(Path(__file__).resolve().parents[1])
        self.assertEqual(len(rows),27)
        self.assertEqual(len({r["id"] for r in rows}),27)
        self.assertIn("videoanalisis-scouting",{r["id"] for r in rows})
        self.assertTrue(all(r["validation"]=="NOT RUN" for r in rows))
