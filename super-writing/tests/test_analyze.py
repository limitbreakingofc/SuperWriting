import json, pathlib, subprocess, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "analyze.py"

def run(text=None, args=()):
    return subprocess.run([sys.executable, str(SCRIPT), *args],
        input=text, capture_output=True, text=True)

def frases(text):
    out = run(text).stdout
    for tok in out.split():
        if tok.startswith("frases="):
            return int(tok.split("=")[1])
    raise AssertionError(out)

class TestFrases(unittest.TestCase):
    def test_casos_minimos(self):
        casos = [
            ("O vídeo começa agora. A resposta vem depois.", 2),
            ("O Dr. Paulo chegou às 9h. Ele gravou o vídeo.", 2),
            ("O filme custou R$ 1.500. A sessão foi ontem.", 2),
            ("O Dr. Paulo investiu R$ 1.500. O filme ficou pronto ontem.", 2),
            ("A nota foi 8,5. O ingresso custou R$ 24,90.", 2),
            ("Sério?! Eu não sabia...", 2),
            ("Acesse https://exemplo.com.br/filme. Depois me avise.", 2),
            ("", 0), ("   \n  ", 0),
        ]
        for texto, esperado in casos:
            with self.subTest(texto=texto):
                self.assertEqual(frases(texto), esperado)
    def test_siglas_titulos_reticencias(self):
        self.assertEqual(frases("A Sra. Ana e o Prof. Lima vieram. Ficaram."), 2)
        self.assertEqual(frases("Ele mora nos E.U.A. desde 2020. Voltou ontem."), 2)
        self.assertEqual(frases("Não sei… Talvez amanhã."), 2)
        self.assertEqual(frases("Um título sem ponto final"), 1)
    def test_acentos_e_hifen(self):
        r = run("Ação e reação: o bem-estar importa. O coração também.")
        self.assertEqual(r.returncode, 0); self.assertIn("frases=2", r.stdout)
    def test_arquivo_utf8_e_erro_limpo(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as f:
            f.write("Olá, mundo. Tudo bem?"); nome = f.name
        r = run(args=(nome,)); self.assertIn("frases=2", r.stdout)
        r = run(args=("/nao/existe.txt",))
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
    def test_json_e_wpm(self):
        r = run("Uma frase só aqui.", args=("--json", "--wpm-leitura", "100"))
        d = json.loads(r.stdout)
        self.assertEqual(d["frases"], 1); self.assertGreater(d["leitura_min"], 0)
    def test_repetidas_filtra_antes_de_cortar(self):
        texto = ("de de de de de de de de de de de " "cinema cinema cinema cinema "
                 "filme filme filme filme cena cena cena cena")
        r = run(texto)
        rep = r.stdout.split("repetidas:")[1]
        self.assertIn("cinema", rep); self.assertNotIn(" de", rep)
    def test_caminhos_do_nucleo_existem(self):
        import re
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for caminho in re.findall(r"\((references/[\w.-]+|scripts/[\w.-]+)\)", skill):
            self.assertTrue((ROOT / caminho).exists(), caminho)

if __name__ == "__main__":
    unittest.main()
