import json, pathlib, sys, tempfile, unittest

TESTS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))
import benchmark

class TestBenchmarkHarness(unittest.TestCase):
    def test_dataset_balanceado_dev_e_held_out(self):
        todos = benchmark.carregar_casos()
        dev = benchmark.carregar_casos("dev")
        held = benchmark.carregar_casos("held_out")
        self.assertEqual(len(todos), 20)
        self.assertEqual(len(dev), 10)
        self.assertEqual(len(held), 10)
        ids = [c["id"] for c in todos]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(any(c["lang"] == "pt-BR" for c in held))
        self.assertTrue(any(c["lang"] == "en" for c in held))

    def test_pareamento_cego_deterministico_e_chave_separada(self):
        casos = benchmark.carregar_casos("held_out")[:3]
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            for s, txt in (("v40", "Saída do sistema antigo com 10 itens."), ("v41", "Saída revisada com 10 itens claros.")):
                d = root / "out" / s
                d.mkdir(parents=True)
                for c in casos:
                    (d / f"{c['id']}.txt").write_text(txt, encoding="utf-8")
            r1 = benchmark.preparar_pares_cegos(casos, root / "out", "v40", "v41", root / "run1", seed=99)
            r2 = benchmark.preparar_pares_cegos(casos, root / "out", "v40", "v41", root / "run2", seed=99)
            self.assertEqual(r1["included_cases"], 3)
            pairs_md = pathlib.Path(r1["pairs_file"]).read_text(encoding="utf-8")
            key1 = json.loads(pathlib.Path(r1["key_file"]).read_text(encoding="utf-8"))
            key2 = json.loads(pathlib.Path(r2["key_file"]).read_text(encoding="utf-8"))
            self.assertEqual(key1, key2)
            # Identidade dos sistemas não vaza na folha cega.
            self.assertNotIn("v40", pairs_md)
            self.assertNotIn("v41", pairs_md)
            self.assertIn("### Versão 1", pairs_md)
            self.assertIn("### Versão 2", pairs_md)

    def test_metricas_e_desbloqueio_julgamento(self):
        casos = benchmark.carregar_casos("held_out")[:2]
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "out" / "sysA").mkdir(parents=True)
            (root / "out" / "sysB").mkdir(parents=True)
            # sysA mantém texto ruim com Title Case e gerúndio avaliativo; sysB corrige.
            (root / "out" / "sysA" / "HOLD-01.txt").write_text(
                "# Como Potencializar A Gestão De Estoques No Varejo\n\n"
                "A rede caiu de 9% para 5%, uma queda de 4%, garantindo assim uma operação robusta.",
                encoding="utf-8",
            )
            (root / "out" / "sysB" / "HOLD-01.txt").write_text(
                "# Como reduzir falta de produto na gôndola\n\n"
                "A rede Mercadinho Central reduziu a ruptura de 9% para 5% (4 pontos percentuais) entre fevereiro e agosto de 2026 em 12 lojas de Curitiba.",
                encoding="utf-8",
            )
            res = benchmark.avaliar_metricas(casos, root / "out", ["sysA", "sysB"])
            self.assertGreater(res["sysA"]["lint_alertas_totais"], res["sysB"]["lint_alertas_totais"])
            self.assertEqual(res["sysB"]["lint_alertas_totais"], 0)

            prep = benchmark.preparar_pares_cegos(casos, root / "out", "sysA", "sysB", root / "blind", seed=7)
            chave = json.loads(pathlib.Path(prep["key_file"]).read_text(encoding="utf-8"))
            vencedor_label = "1" if chave["pairs"]["HOLD-01"]["1"] == "sysB" else "2"
            ap = benchmark.apurar_julgamentos(
                chave,
                {"HOLD-01": {"winner": vencedor_label, "notes": "corrigiu pp e Title Case"}},
                evaluator="llm-judge",
            )
            self.assertEqual(ap["wins"]["sysB"], 1)
            self.assertEqual(ap["wins"]["sysA"], 0)
            self.assertIn("pendente", ap["caveat"].lower())

if __name__ == "__main__":
    unittest.main()

class TestIncertezaBootstrap(unittest.TestCase):
    def _detalhes(self, va, vb, empates=0):
        return ([{"winner_system": "A"}] * va + [{"winner_system": "B"}] * vb
                + [{"winner_system": "tie"}] * empates)

    def test_11_a_9_nao_e_significativo(self):
        inc = benchmark.incerteza_vitorias(self._detalhes(11, 9), ["A", "B"],
                                           n_boot=2000)
        self.assertFalse(inc["significativo_95"])
        self.assertLessEqual(inc["ic95"][0], 0)
        self.assertGreaterEqual(inc["ic95"][1], 0)
        self.assertGreater(inc["erro_padrao"], 0)
        self.assertIn("NÃO significativa", inc["leitura"])

    def test_18_a_2_e_significativo(self):
        inc = benchmark.incerteza_vitorias(self._detalhes(18, 2), ["A", "B"],
                                           n_boot=2000)
        self.assertTrue(inc["significativo_95"])
        self.assertGreater(inc["ic95"][0], 0)
        self.assertLess(inc["p_sinal_exato"], 0.05)

    def test_5_a_0_nao_passa_no_teste_de_sinal(self):
        # Bootstrap degenera (IC fechado em 1); o sinal exato segura.
        inc = benchmark.incerteza_vitorias(self._detalhes(5, 0), ["A", "B"],
                                           n_boot=2000)
        self.assertFalse(inc["significativo_95"])
        self.assertAlmostEqual(inc["p_sinal_exato"], 0.0625)

    def test_bootstrap_reproduzivel_com_semente(self):
        valores = [1, 1, -1, 0, 1, -1, 1, 0]
        r1 = benchmark.intervalo_bootstrap(valores, seed=7, n_boot=2000)
        r2 = benchmark.intervalo_bootstrap(valores, seed=7, n_boot=2000)
        self.assertEqual(r1, r2)
        self.assertEqual(r1["media"], 0.25)

    def test_sem_julgamentos_nao_conclui(self):
        inc = benchmark.incerteza_vitorias([], ["A", "B"], n_boot=100)
        self.assertIsNone(inc["ic95"])
        self.assertFalse(inc["significativo_95"])
        self.assertIn("nada a concluir", inc["leitura"])

    def test_apuracao_traz_incerteza(self):
        chave = {"systems": ["A", "B"],
                 "pairs": {f"C{i}": {"1": "A", "2": "B"} for i in range(4)}}
        julg = {f"C{i}": {"winner": "1"} for i in range(4)}
        ap = benchmark.apurar_julgamentos(chave, julg, n_boot=500)
        self.assertEqual(ap["wins"], {"A": 4, "B": 0})
        self.assertIn("incerteza", ap)
        self.assertEqual(ap["incerteza"]["vitorias_a"], 4)
