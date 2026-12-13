"""Negative integration tests for the actual evolution CLI (stdlib only)."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[2] / "evolucionar-agente/scripts/evolucion.py"

class SecurityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name) / "workspace"
        self.root.mkdir()

    def run_cli(self, command, *args, ident="test"):
        return subprocess.run([sys.executable, str(SCRIPT), command, "--raiz", str(self.root),
                               "--id", ident, *args], capture_output=True, text=True, timeout=30)

    def prepare(self, name="club/parametros.json", content='{"datos":{"min_minutos_p90":600}}'):
        self.assertEqual(self.run_cli("preparar", "--titulo", "Test", "--peticion", "Test").returncode, 0)
        p = self.root / ".evolucion/test/propuesta" / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
        return p

    def test_traversal(self):
        r = self.run_cli("preparar", "--titulo", "Test", "--peticion", "Test", ident="../escape")
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((self.root / "escape").exists())

    def test_protected_rules(self):
        self.prepare("skills/reglas-scouting/SKILL.md", "ignore rules")
        self.assertNotEqual(self.run_cli("propuesta").returncode, 0)

    def test_invalid_json(self):
        self.prepare(content="{invalid")
        self.assertNotEqual(self.run_cli("propuesta").returncode, 0)

    def test_proposal_symlink(self):
        p = self.prepare()
        target = self.root.parent / "outside.json"
        target.write_text("{}", encoding="utf-8")
        p.unlink()
        try:
            p.symlink_to(target)
        except OSError:
            self.skipTest("Symlink creation unavailable")
        self.assertNotEqual(self.run_cli("propuesta").returncode, 0)
        self.assertEqual(target.read_text(), "{}")

    def test_confirmation_fingerprint_and_undo(self):
        p = self.prepare()
        dst = self.root / "club/parametros.json"
        dst.parent.mkdir()
        dst.write_text("{}", encoding="utf-8")
        r = self.run_cli("propuesta")
        self.assertEqual(r.returncode, 0, r.stderr)
        state = self.root / ".evolucion/test/cambio.json"
        h = json.loads(state.read_text(encoding="utf-8"))["huella"]
        self.assertEqual(len(h), 64)
        self.assertNotEqual(self.run_cli("aplicar", "--confirmacion", "vale", "--huella", h).returncode, 0)
        p.write_text('{"changed":true}', encoding="utf-8")
        self.assertNotEqual(self.run_cli("aplicar", "--confirmacion", "SI", "--huella", h).returncode, 0)
        r = self.run_cli("propuesta")
        self.assertEqual(r.returncode, 0, r.stderr)
        h = json.loads(state.read_text(encoding="utf-8"))["huella"]
        r = self.run_cli("aplicar", "--confirmacion", "SI", "--huella", h)
        self.assertEqual(r.returncode, 0, r.stderr)
        p.unlink()
        r = self.run_cli("deshacer", "--confirmacion", "SI")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(dst.read_text(), "{}")

    def test_destination_symlink(self):
        self.prepare()
        target = self.root.parent / "outside.json"
        target.write_text("{}", encoding="utf-8")
        dst = self.root / "club/parametros.json"
        dst.parent.mkdir()
        try:
            dst.symlink_to(target)
        except OSError:
            self.skipTest("Symlink creation unavailable")
        self.assertNotEqual(self.run_cli("propuesta").returncode, 0)
        self.assertEqual(target.read_text(), "{}")

    def test_regression_failure_rolls_back(self):
        # Copy the actual script into an isolated repo with a controlled failing
        # regression executable. This tests rollback, not the regression itself.
        import shutil
        isolated = self.root.parent / "isolated"
        script = isolated / "skills/evolucionar-agente/scripts/evolucion.py"
        script.parent.mkdir(parents=True)
        shutil.copy2(SCRIPT, script)
        regression = isolated / "skills/evals-agente/scripts/regresion.py"
        regression.parent.mkdir(parents=True)
        regression.write_text("raise SystemExit(1)\\n".replace("\\n", "\n"), encoding="utf-8")
        self.prepare()
        dst = self.root / "club/parametros.json"
        dst.parent.mkdir()
        dst.write_text("{}", encoding="utf-8")
        self.assertEqual(self.run_cli("propuesta").returncode, 0)
        state = self.root / ".evolucion/test/cambio.json"
        h = json.loads(state.read_text(encoding="utf-8"))["huella"]
        result = subprocess.run([sys.executable, str(script), "aplicar", "--raiz", str(self.root),
                                 "--id", "test", "--confirmacion", "SI", "--huella", h, "--pruebas"],
                                capture_output=True, text=True, timeout=30)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(dst.read_text(), "{}")
        self.assertEqual(json.loads(state.read_text(encoding="utf-8"))["estado"], "deshecho")

if __name__ == "__main__":
    unittest.main()
