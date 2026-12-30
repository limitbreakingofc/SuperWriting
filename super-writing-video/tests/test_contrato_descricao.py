"""Técnicas 2 e 3: descrição à prova de truncamento + contrato de saída."""
import pathlib, re, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _descricao():
    txt = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r'^description: "(.*)"$', txt, re.M)
    assert m, "SKILL.md sem description entre aspas"
    return m.group(1), txt


class TestDescricaoTruncamento(unittest.TestCase):
    def test_decisao_nos_primeiros_120_e_fronteira_na_segunda_frase(self):
        desc, txt = _descricao()
        self.assertLessEqual(len(desc), 1024)
        frases = desc.split(". ")
        primeira = frases[0] + "."
        self.assertGreaterEqual(len(primeira), 80)
        self.assertLessEqual(len(primeira), 120)
        inicio = desc[:120].lower()
        for termo in ("packages", "youtube"):
            self.assertIn(termo, inicio)
        # Segunda frase: fronteira negativa curta entre as duas skills.
        self.assertTrue(frases[1].startswith("It does not cover script structure"))
        self.assertIn("super-writing)", frases[1])
        # Lista de peças é sacrificável: só depois da fronteira.
        self.assertGreater(desc.index("titles"),
                           desc.index("super-writing)"))
        # metadata.version continua string entre aspas.
        self.assertIsNotNone(re.search(r'^\s+version: "\d+\.\d+(?:\.\d+)?"$', txt, re.M))


class TestContratoSaida(unittest.TestCase):
    def test_validadores_video_com_teto_delta_e_sem_aprovado(self):
        script = ROOT / "scripts" / "validar_embalagem.py"
        args = [sys.executable, str(script), "--titulo",
                "Isso é um título muito longo que passa do corte do celular "
                "e continua falando sem parar aqui",
                "--miniatura", "backup vazio depois de seis meses inteiros",
                "--max-chars", "400", "--max-linhas", "5"]
        r = subprocess.run(args, capture_output=True, text=True)
        self.assertLessEqual(len(r.stdout.strip()), 400)
        self.assertLessEqual(len(r.stdout.strip().splitlines()), 5)
        self.assertIn("omitida(s)", r.stdout)
        self.assertRegex(r.stdout, r"\[(titulo|miniatura)_\w+\]")
        h = re.search(r"hash=([0-9a-f]{12})", r.stdout).group(1)
        r2 = subprocess.run(args + ["--hash-anterior", h],
                            capture_output=True, text=True)
        self.assertEqual(r2.stdout.strip(), f"sem mudança {h}")

        with tempfile.TemporaryDirectory() as td:
            diretor = pathlib.Path(td) / "diretor.md"
            narracao = pathlib.Path(td) / "narracao.md"
            diretor.write_text("Cena 1\n- Fala: O backup estava ligado.\n",
                               encoding="utf-8")
            narracao.write_text("Cena 1\nO backup estava desligado.\n",
                                encoding="utf-8")
            sync = ROOT / "scripts" / "check_sync.py"
            r4 = subprocess.run([sys.executable, str(sync), str(diretor),
                                 str(narracao)], capture_output=True, text=True)
            self.assertEqual(r4.returncode, 1)
            self.assertIn("[fala_divergente]", r4.stderr)
            self.assertIn("hash=", r4.stderr)


if __name__ == "__main__":
    unittest.main()
