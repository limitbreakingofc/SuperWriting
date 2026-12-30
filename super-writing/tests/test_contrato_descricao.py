"""Técnicas 2 e 3: descrição à prova de truncamento + contrato de saída."""
import pathlib, re, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import contrato_saida
from contrato_saida import formatar_violacoes, hash_curto, violacao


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
        for termo in ("writes", "non-video text", "does not cover"):
            self.assertIn(termo, inicio)
        # Segunda frase: fronteira negativa curta entre as duas skills.
        self.assertTrue(frases[1].startswith("It does not cover humanizing"))
        self.assertIn("human-writing", frases[1])
        self.assertIn("super-writing-video", frases[1])
        # Lista de gêneros é sacrificável: só depois da fronteira.
        self.assertGreater(desc.index("messages"), desc.index("human-writing"))
        # metadata.version continua string entre aspas.
        self.assertIsNotNone(re.search(r'^\s+version: "4\.24"$', txt, re.M))

    def test_openai_yaml_existe_e_parseia_simples(self):
        caminho = ROOT / "agents" / "openai.yaml"
        self.assertTrue(caminho.exists())
        dados = {}
        secao = None
        for linha in caminho.read_text(encoding="utf-8").splitlines():
            if not linha.strip() or linha.lstrip().startswith("#"):
                continue
            if not linha.startswith(" "):
                secao = linha.rstrip(":").strip()
                dados[secao] = {}
            else:
                chave, _, valor = linha.strip().partition(":")
                dados[secao][chave.strip()] = valor.strip().strip('"')
        self.assertEqual(set(dados), {"interface"})
        self.assertEqual(set(dados["interface"]),
                         {"short_description", "default_prompt"})
        self.assertLessEqual(len(dados["interface"]["short_description"]), 64)
        self.assertIn("$super-writing", dados["interface"]["default_prompt"])


class TestContratoSaida(unittest.TestCase):
    def test_teto_adversarial_10000_e_omitidos_contados(self):
        violacoes = [violacao(f"regra{i % 97}", f"local{i}",
                              f"detalhe {i} " + "x" * 90, nivel="ERRO")
                     for i in range(10000)]
        saida = formatar_violacoes(violacoes, max_chars=1500, max_linhas=30,
                                   conteudo="conteudo")
        self.assertLessEqual(len(saida), 1500)
        self.assertLessEqual(len(saida.splitlines()), 30)
        m = re.search(r"\+(\d+) omitida\(s\); hash=([0-9a-f]{12})$", saida)
        self.assertIsNotNone(m, saida.splitlines()[-1])
        mostradas = len(saida.splitlines()) - 1  # rodapé
        self.assertEqual(int(m.group(1)), 10000 - mostradas)
        for linha in saida.splitlines()[:-1]:
            self.assertRegex(linha, r"^ERRO local\d+ \[regra\d+\] ")

    def test_teto_linhas_e_caracteres_configuravel(self):
        violacoes = [violacao("r", f"l{i}", "d") for i in range(100)]
        saida = formatar_violacoes(violacoes, max_chars=200, max_linhas=5)
        self.assertLessEqual(len(saida), 200)
        self.assertLessEqual(len(saida.splitlines()), 5)
        self.assertIn("omitida(s)", saida)

    def test_dedup_e_aprovado_fora(self):
        v = violacao("regra_a", "texto", "detalhe", nivel="media")
        saida = formatar_violacoes([v, dict(v), dict(v)])
        self.assertEqual(len(saida.splitlines()), 2)  # 1 violação + hash
        self.assertTrue(formatar_violacoes([]).startswith("ok hash="))

    def test_delta_sem_mudanca(self):
        h = hash_curto("mesmo conteudo")
        saida = formatar_violacoes([violacao("r", "l", "d")],
                                   conteudo="mesmo conteudo", hash_anterior=h)
        self.assertEqual(saida, f"sem mudança {h}")
        outra = formatar_violacoes([violacao("r", "l", "d")],
                                   conteudo="outro", hash_anterior=h)
        self.assertNotIn("sem mudança", outra)

    def test_analyze_lint_por_frase_com_teto_e_delta(self):
        frase = " ".join(["palavra"] * 40) + "."
        with tempfile.TemporaryDirectory() as td:
            arquivo = pathlib.Path(td) / "texto.md"
            arquivo.write_text("\n\n".join([frase] * 60), encoding="utf-8")
            script = ROOT / "scripts" / "analyze.py"
            r = subprocess.run([sys.executable, str(script), str(arquivo),
                                "--lint", "--por-frase"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("omitida(s)", r.stdout)
            self.assertLess(len(r.stdout), 3000)
            h = re.search(r"hash=([0-9a-f]{12})", r.stdout).group(1)
            r2 = subprocess.run([sys.executable, str(script), str(arquivo),
                                 "--lint", "--por-frase", "--hash-anterior", h],
                                capture_output=True, text=True)
            self.assertEqual(r2.stdout.strip(), f"sem mudança {h}")


if __name__ == "__main__":
    unittest.main()
