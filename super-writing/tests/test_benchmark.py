import collections, json, pathlib, subprocess, sys, tempfile, unittest

TESTS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))
import benchmark

class TestBenchmarkHarness(unittest.TestCase):
    def test_dataset_balanceado_dev_e_held_out(self):
        todos = benchmark.carregar_casos()
        dev = benchmark.carregar_casos("dev")
        held = benchmark.carregar_casos("held_out")
        self.assertEqual(len(todos), 36)
        self.assertEqual(len(dev), 15)
        self.assertEqual(len(held), 21)
        ids = [c["id"] for c in todos]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue(any(c["lang"] == "pt-BR" for c in held))
        self.assertTrue(any(c["lang"] == "en" for c in held))
        # Escopos separados e balanceados onde há conjunto de verdade.
        contagem = collections.Counter(
            (benchmark.escopo_caso(c), c["split"]) for c in todos)
        self.assertEqual(contagem[("ptbr_geral", "dev")], 8)
        self.assertEqual(contagem[("ptbr_geral", "held_out")], 14)
        self.assertEqual(contagem[("reescrita_en", "dev")], 5)
        self.assertEqual(contagem[("reescrita_en", "held_out")], 5)
        self.assertEqual(contagem[("en_geral", "dev")], 1)
        self.assertEqual(contagem[("en_geral", "held_out")], 2)
        self.assertEqual(contagem[("video", "dev")], 1)
        self.assertTrue(all(c.get("escopo") in benchmark.ESCOPOS
                            for c in todos))
        # Conjunto de reescrita em inglês: só reescrita de prosa EN com
        # material-base e rubrica, para comparar no terreno dele.
        reescrita = benchmark.carregar_casos(escopo="reescrita_en")
        self.assertEqual(len(reescrita), 10)
        for caso in reescrita:
            self.assertEqual(caso["lang"], "en")
            self.assertTrue(caso["source_text"].strip())
            self.assertGreaterEqual(len(caso["rubric"]), 3)
            self.assertTrue(
                caso["prompt"].startswith(("Rewrite", "Edit")), caso["id"])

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


class TestEscoposBenchmark(unittest.TestCase):
    def test_filtro_por_escopo_e_escopo_invalido(self):
        held_en = benchmark.carregar_casos("held_out", escopo="reescrita_en")
        self.assertEqual([c["id"] for c in held_en],
                         [f"EN-HOLD-0{i}" for i in range(1, 6)])
        self.assertEqual(
            len(benchmark.carregar_casos(escopo="ptbr_geral")), 22)
        with self.assertRaises(ValueError):
            benchmark.carregar_casos(escopo="inexistente")
        with self.assertRaises(ValueError):
            benchmark.carregar_casos("treino")
        grupos = benchmark.agrupar_por_escopo(benchmark.carregar_casos())
        self.assertEqual(list(grupos),
                         ["ptbr_geral", "en_geral", "reescrita_en", "video"])

    def test_prepare_agrupa_por_escopo_e_chave_guarda_escopo(self):
        casos = (benchmark.carregar_casos("held_out", escopo="ptbr_geral")[:1]
                 + benchmark.carregar_casos("held_out",
                                            escopo="reescrita_en")[:1])
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            for sistema, texto_saida in (
                    ("sysA", "Primeira saída para o caso."),
                    ("sysB", "Segunda saída para o caso.")):
                d = root / "out" / sistema
                d.mkdir(parents=True)
                for caso in casos:
                    (d / f"{caso['id']}.txt").write_text(
                        texto_saida, encoding="utf-8")
            res = benchmark.preparar_pares_cegos(
                casos, root / "out", "sysA", "sysB", root / "blind", seed=3)
            self.assertEqual(res["included_by_scope"],
                             {"ptbr_geral": 1, "reescrita_en": 1})
            pairs_md = pathlib.Path(res["pairs_file"]).read_text(
                encoding="utf-8")
            self.assertIn("## Escopo: ptbr_geral", pairs_md)
            self.assertIn("## Escopo: reescrita_en", pairs_md)
            self.assertNotIn("sysA", pairs_md)
            chave = json.loads(pathlib.Path(res["key_file"]).read_text(
                encoding="utf-8"))
            self.assertEqual(chave["escopos"],
                             {"HOLD-01": "ptbr_geral",
                              "EN-HOLD-01": "reescrita_en"})

    def test_metricas_por_escopo_e_proxy_alarme(self):
        casos = benchmark.carregar_casos("held_out", escopo="reescrita_en")
        caso = next(c for c in casos if c["id"] == "EN-HOLD-03")
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            # sysA corrige 0.9% para pontos percentuais e preserva o
            # resto: diferença de forma, sem alarme.
            (root / "sysA").mkdir(parents=True)
            (root / "sysA" / "EN-HOLD-03.txt").write_text(
                "Monthly churn fell from 4.8% to 3.9% "
                "(0.9 percentage points), while recurring revenue grew "
                "to $412,000 in the second quarter of 2026. Support "
                "response times improved. Five enterprise accounts "
                "renew in September and are still awaiting the security "
                "review scheduled for August 18, which remains the "
                "principal risk to next quarter's forecast.",
                encoding="utf-8")
            # sysB inventa número e nome: alarme factual.
            (root / "sysB").mkdir(parents=True)
            (root / "sysB" / "EN-HOLD-03.txt").write_text(
                "Monthly churn fell from 4.8% to 3.9% "
                "(0.9 percentage points), while recurring revenue grew "
                "to $412,000 in the second quarter of 2026. "
                "5 enterprise accounts renew in September and are still "
                "awaiting the security review scheduled for August 18. "
                "The team also signed 99 new clients through Globex.",
                encoding="utf-8")
            res = benchmark.avaliar_metricas(
                [caso], root, ["sysA", "sysB"],
                tokens_por_caso={"EN-HOLD-03": 1000})
            a = res["sysA"]["por_escopo"]["reescrita_en"]
            b = res["sysB"]["por_escopo"]["reescrita_en"]
            self.assertEqual(a["casos_sem_alarme_proxy"], 1)
            self.assertEqual(a["casos_aprovados"], 1)  # alias legado
            self.assertGreaterEqual(a["diferencas_forma_total"], 1)
            self.assertEqual(a["violacoes_fatuais_total"], 0)
            self.assertEqual(a["tokens_por_caso_sem_alarme_proxy"], 1000.0)
            self.assertEqual(b["casos_sem_alarme_proxy"], 0)
            self.assertGreaterEqual(b["violacoes_fatuais_total"], 1)
            self.assertIsNone(b["tokens_por_caso_sem_alarme_proxy"])
            entrada = res["sysA"]["por_caso"]["EN-HOLD-03"]
            self.assertTrue(entrada["sem_alarme_proxy"])
            self.assertIn("não é aprovação", entrada["proxy"]["rotulo"])
            self.assertEqual(entrada["escopo"], "reescrita_en")

    def test_score_nao_mistura_escopos_e_filtra(self):
        chave = {"systems": ["A", "B"],
                 "pairs": {"HOLD-01": {"1": "A", "2": "B"},
                           "EN-HOLD-01": {"1": "A", "2": "B"}},
                 "escopos": {"HOLD-01": "ptbr_geral",
                             "EN-HOLD-01": "reescrita_en"}}
        julg = {"HOLD-01": {"winner": "1"}, "EN-HOLD-01": {"winner": "2"}}
        res = benchmark.apurar_julgamentos(chave, julg, n_boot=200)
        self.assertIsNone(res["wins"])
        self.assertIsNone(res["incerteza"])
        self.assertEqual(res["por_escopo"]["ptbr_geral"]["wins"],
                         {"A": 1, "B": 0})
        self.assertEqual(res["por_escopo"]["reescrita_en"]["wins"],
                         {"A": 0, "B": 1})
        # Filtrado, o placar geral volta a ser o do escopo.
        res_en = benchmark.apurar_julgamentos(
            chave, julg, n_boot=200, escopo="reescrita_en")
        self.assertEqual(res_en["wins"], {"A": 0, "B": 1})
        self.assertEqual(res_en["total_judged"], 1)
        # Chave antiga sem escopos: escopo vem do dataset pelo id.
        chave_antiga = {"systems": ["A", "B"], "pairs": chave["pairs"]}
        res_antiga = benchmark.apurar_julgamentos(
            chave_antiga, julg, n_boot=200)
        self.assertEqual(set(res_antiga["por_escopo"]),
                         {"ptbr_geral", "reescrita_en"})

    def test_cli_list_e_metrics_por_escopo(self):
        script = TESTS_DIR / "benchmark.py"
        r = subprocess.run(
            [sys.executable, str(script), "list", "--escopo",
             "reescrita_en", "--split", "held_out"],
            capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("EN-HOLD-01", r.stdout)
        self.assertNotIn("HOLD-01 [", r.stdout.replace("EN-HOLD-01 [", ""))
        self.assertIn("por escopo: {'reescrita_en': 5}", r.stdout)
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "sysA").mkdir(parents=True)
            (root / "sysA" / "EN-HOLD-03.txt").write_text(
                "Monthly churn fell from 4.8% to 3.9% "
                "(0.9 percentage points).", encoding="utf-8")
            r = subprocess.run(
                [sys.executable, str(script), "metrics", "--outputs",
                 str(root), "--systems", "sysA", "--split", "held_out",
                 "--escopo", "reescrita_en"],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("[escopo=reescrita_en]", r.stdout)
            self.assertIn("sem_alarme_proxy=", r.stdout)
            self.assertNotIn("aprovados=", r.stdout)
