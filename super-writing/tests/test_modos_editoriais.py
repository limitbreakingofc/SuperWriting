import collections, copy, json, pathlib, subprocess, sys, tempfile, unittest

TESTS_DIR = pathlib.Path(__file__).resolve().parent
ROOT = TESTS_DIR.parent
sys.path.insert(0, str(TESTS_DIR))
sys.path.insert(0, str(ROOT / "scripts"))
import benchmark, route, validate_graph

class TestModosEditoriais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grafo = route.carregar()

    def test_grafo_declara_dois_modos_com_fato_duro_nos_dois(self):
        modos = self.grafo["modos_editoriais"]
        self.assertEqual(set(modos), {"precisao", "autoral"})
        for nome, dados in modos.items():
            self.assertEqual(dados["trava_fato"], "dura", nome)
        self.assertEqual(modos["precisao"]["trava_forma"], "dura")
        self.assertEqual(modos["autoral"]["trava_forma"], "frouxa")
        # Toda entrada tem padrão; nenhum gênero aponta para modo inválido.
        self.assertEqual(set(self.grafo["modo_por_entrada"]),
                         set(self.grafo["entradas"]))
        self.assertTrue(all(v in route.MODOS_EDITORIAIS
                            for v in self.grafo["modo_por_genero"].values()))
        self.assertEqual(validate_graph._erros_modos_editoriais(self.grafo), [])

    def test_validador_pega_modo_que_afrouxa_fato(self):
        grafo = copy.deepcopy(self.grafo)
        grafo["modos_editoriais"]["autoral"]["trava_fato"] = "frouxa"
        erros = validate_graph._erros_modos_editoriais(grafo)
        self.assertTrue(any("trava_fato" in e for e in erros), erros)
        grafo = copy.deepcopy(self.grafo)
        del grafo["modo_por_entrada"]["argumento"]
        self.assertTrue(validate_graph._erros_modos_editoriais(grafo))

    def test_escolha_por_rota_genero_e_explicito(self):
        r = route.resolver(self.grafo, ["argumento"])
        self.assertEqual(r["modo_editorial"], "autoral")
        self.assertEqual(r["modulacao"]["trava_fato"], "dura")
        r = route.resolver(self.grafo, ["jornalismo"])
        self.assertEqual(r["modo_editorial"], "precisao")
        # Gênero vence o padrão da rota: converter texto jurídico é precisão.
        r = route.resolver(self.grafo, ["converter"], genero="juridico_regulado")
        self.assertEqual(r["modo_editorial"], "precisao")
        self.assertIn("gênero", r["modo_origem"])
        # Explícito vence gênero e rota.
        r = route.resolver(self.grafo, ["jornalismo"], modo="autoral",
                           genero="juridico")
        self.assertEqual((r["modo_editorial"], r["modo_origem"]),
                         ("autoral", "explícito"))
        # Acento e caixa no gênero não quebram o mapa.
        r = route.resolver(self.grafo, ["ajuste_local"], genero="Ensaio Criativo")
        self.assertEqual(r["modo_editorial"], "autoral")
        with self.assertRaises(ValueError):
            route.resolver(self.grafo, ["argumento"], modo="livre")

    def test_rotas_opostas_viram_misto_sem_afrouxar_fato(self):
        r = route.resolver(self.grafo, ["argumento", "jornalismo"])
        self.assertEqual(r["modo_editorial"], "misto")
        self.assertEqual(r["modulacao"]["trava_fato"], "dura")
        self.assertIn("autoral em voz", r["modulacao"]["trava_forma"])
        self.assertIn("modo editorial: misto", route.compacto(r))

    def test_indice_e_skill_nomeiam_os_dois_modos(self):
        indice = route.indice_texto(self.grafo)
        self.assertIn("Modo editorial padrão: precisao em", indice)
        self.assertIn("autoral em", indice)
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("**Precisão**", skill)
        self.assertIn("**Autoral**", skill)
        self.assertIn("Confira a fonte nos dois sentidos", skill)
        for modo in ("autoral", "precisao"):
            self.assertEqual(self.grafo["modos_editoriais"][modo]["trava_fato"], "dura")

    def test_cli_modo_e_genero(self):
        script = ROOT / "scripts" / "route.py"
        r = subprocess.run([sys.executable, str(script), "calibrar_voz",
                            "--genero", "email_formal", "--compact"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("modo editorial: precisao", r.stdout)

class TestBenchmarkPorModo(unittest.TestCase):
    def test_casos_tem_modo_e_autoral_held_out_reforcado(self):
        todos = benchmark.carregar_casos()
        self.assertTrue(all(c.get("modo_editorial") in benchmark.MODOS
                            for c in todos))
        held_aut = benchmark.carregar_casos("held_out", modo="autoral",
                                            escopo="ptbr_geral")
        generos = collections.Counter(c["genre"] for c in held_aut)
        # Era 1 caso de cada; agora 3 de cada gênero onde a skill perdeu.
        self.assertEqual(generos["argumentativo"], 3)
        self.assertEqual(generos["ensaio_criativo"], 3)
        self.assertEqual(generos["voz_calibrada"], 3)
        with self.assertRaises(ValueError):
            benchmark.carregar_casos(modo="livre")

    def test_score_separa_por_modo_e_nao_soma(self):
        chave = {"systems": ["A", "B"],
                 "pairs": {"HOLD-06": {"1": "A", "2": "B"},
                           "HOLD-03": {"1": "A", "2": "B"}},
                 "escopos": {"HOLD-06": "ptbr_geral", "HOLD-03": "ptbr_geral"},
                 "modos": {"HOLD-06": "precisao", "HOLD-03": "autoral"}}
        julg = {"HOLD-06": {"winner": "1"}, "HOLD-03": {"winner": "2"}}
        res = benchmark.apurar_julgamentos(chave, julg, n_boot=200)
        self.assertIsNone(res["wins"])  # modos diferentes não somam
        self.assertEqual(res["por_modo"]["precisao"]["wins"], {"A": 1, "B": 0})
        self.assertEqual(res["por_modo"]["autoral"]["wins"], {"A": 0, "B": 1})
        res_aut = benchmark.apurar_julgamentos(chave, julg, n_boot=200,
                                               modo="autoral")
        self.assertEqual(res_aut["wins"], {"A": 0, "B": 1})
        self.assertEqual(res_aut["total_judged"], 1)

    def test_prepare_e_metricas_guardam_modo(self):
        casos = (benchmark.carregar_casos("held_out", modo="precisao")[:1]
                 + benchmark.carregar_casos("held_out", modo="autoral")[:1])
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            for sistema, texto in (("sysA", "Primeira saída do caso."),
                                   ("sysB", "Segunda saída do caso.")):
                d = root / "out" / sistema
                d.mkdir(parents=True)
                for caso in casos:
                    (d / f"{caso['id']}.txt").write_text(texto, encoding="utf-8")
            prep = benchmark.preparar_pares_cegos(
                casos, root / "out", "sysA", "sysB", root / "blind", seed=3)
            chave = json.loads(pathlib.Path(prep["key_file"]).read_text(
                encoding="utf-8"))
            self.assertEqual(set(chave["modos"].values()),
                             {"precisao", "autoral"})
            self.assertEqual(prep["included_by_mode"],
                             {"precisao": 1, "autoral": 1})
            res = benchmark.avaliar_metricas(casos, root / "out", ["sysA"])
            self.assertEqual(set(res["sysA"]["por_modo"]),
                             {"precisao", "autoral"})
            entrada = next(iter(res["sysA"]["por_caso"].values()))
            self.assertIn(entrada["modo_editorial"], benchmark.MODOS)

if __name__ == "__main__":
    unittest.main()
