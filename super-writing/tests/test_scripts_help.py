"""Contrato de CLI dos scripts: --help sem efeito colateral nem traceback.

Guia oficial Agent Skills (using-scripts): --help é como o agente aprende
a interface; precisa ser conciso, sair 0 e nunca disparar o trabalho.
"""
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).absolute().parent.parent
SCRIPTS = sorted((ROOT / "scripts").glob("*.py"))


class ScriptsHelpTest(unittest.TestCase):
    def test_todo_script_tem_help_seguro(self):
        self.assertTrue(SCRIPTS)
        for script in SCRIPTS:
            with self.subTest(script=script.name):
                r = subprocess.run(
                    [sys.executable, str(script), "--help"],
                    capture_output=True, text=True, timeout=30)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertNotIn("Traceback", r.stdout + r.stderr)
                self.assertTrue(r.stdout.strip(), "help vazio")
                self.assertLess(len(r.stdout), 6000, "help longo demais")

    def test_ci_check_rejeita_argumento_desconhecido(self):
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "ci_check.py"),
             "--bogus"], capture_output=True, text=True, timeout=30)
        self.assertEqual(r.returncode, 2)
        self.assertIn("argumento desconhecido", r.stderr)


if __name__ == "__main__":
    unittest.main()
