import tempfile
import unittest
from pathlib import Path
from scouting_runtime import filter_minutes, import_model, parse_call, local_chat

class BootstrapTests(unittest.TestCase):
    def test_exact_minutes(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/"players.csv"
            p.write_text("player,minutes\nA,900\nB,899\nC,1200\nD,\n", encoding="utf-8")
            r = filter_minutes(p, 900)
            self.assertEqual(r["players"], [{"player":"A","minutes":900},{"player":"C","minutes":1200}])
            self.assertEqual(r["unknown_or_invalid_minutes"],1)

    def test_invalid_calls(self):
        for call in ['{"tool":"shell","minimum":900}', '{"tool":"filter_minutes","minimum":true}', '{"tool":"filter_minutes","minimum":-1}', '{"tool":"filter_minutes","minimum":900,"cmd":"x"}']:
            with self.assertRaises(ValueError):
                parse_call(call)

    def test_model_import_only_not_inference(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"fixture.gguf"
            p.write_bytes(b"GGUFsynthetic-header-only")
            r=import_model(p, Path(d)/"workspace", "synthetic fixture")
            self.assertEqual(r["inference"],"NOT RUN")
            self.assertEqual(r,import_model(p,Path(d)/"workspace","synthetic fixture"))
            p.write_bytes(b"not a model")
            with self.assertRaises(ValueError):
                import_model(p,Path(d)/"workspace","fixture")

    def test_missing_model_fails_closed(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                local_chat("900 minutos",Path(d)/"players.csv",Path(d)/"missing.gguf",Path(d)/"missing.exe")

if __name__ == "__main__":
    unittest.main()
