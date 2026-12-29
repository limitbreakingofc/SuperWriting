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
        for termo in ("writes", "video scripts", "spoken hooks", "does not cover"):
            self.assertIn(termo, inicio)
        # Segunda frase: fronteira negativa curta entre as duas skills.
        self.assertTrue(frases[1].startswith("It does not cover non-video"))
        self.assertIn("super-writing)", frases[1])
        # Lista de peças é sacrificável: só depois da fronteira.
        self.assertGreater(desc.index("YouTube titles"),
                           desc.index("super-writing)"))
        # metadata.version continua string entre aspas.
        self.assertIsNotNone(re.search(r'^\s+version: "4\.12"$', txt, re.M))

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
        self.assertIn("$super-writing-video",
                      dados["interface"]["default_prompt"])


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
        v = violacao("regra_a", "gancho", "detalhe", nivel="0/2")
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

        gancho = ROOT / "scripts" / "pontuar_gancho.py"
        r3 = subprocess.run([sys.executable, str(gancho),
                             "Isso mudou tudo e ninguém te conta o segredo",
                             "--conciso"], capture_output=True, text=True)
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertIn("nota=", r3.stdout)
        self.assertNotIn("[sujeito]", r3.stdout)  # critério aprovado fora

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
