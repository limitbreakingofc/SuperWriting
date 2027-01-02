import json, pathlib, sys, tempfile, unittest

TESTS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TESTS_DIR))
import ablacao, benchmark, run_evals

# Skill de mentira para testar o encanamento da ablação: uma seção
# protegida (invariantes), uma que importa de verdade no avaliador
# de mentira e uma inútil. Nada aqui mede a skill real.
SKILL_FALSA = """---
name: falsa
description: "skill de teste"
---

# Falsa

Intro curta.

## Invariantes inegociáveis

Nunca invente fatos. Fidelidade acima de estilo.

## Seção que importa

Regra central do avaliador de mentira, com texto suficiente para
pesar tokens de verdade no inventário e na fronteira.

## Seção inútil

Enfeite removível sem efeito nenhum na qualidade medida aqui,
também com texto suficiente para pesar tokens no inventário.
"""

def montar_skill_falsa(root):
    (root / "SKILL.md").write_text(SKILL_FALSA, encoding="utf-8")
    (root / "graph.json").write_text(
        json.dumps({"entradas": {}, "modulos": {}, "condicoes": [],
                    "ligacoes": []}), encoding="utf-8")
    return root

def avaliador_mentira(registro=None):
    """Perde 0.5 se a seção que importa sair; inútil não muda nada."""
    def avaliar(config):
        if registro is not None:
            registro.append((config["split"], tuple(config["removidos"])))
        perda = 0.5 if any("importa" in r for r in config["removidos"]) else 0.0
        return {cid: 1.0 - perda for cid in config["casos"]}
    return avaliar

class TestInventarioProtecao(unittest.TestCase):
    def test_invariantes_protegidas_nunca_candidatas(self):
        grupos = ablacao.inventario()
        ids_candidatos = {g["id"] for g in ablacao.candidatos(grupos)}
        for titulo in ("Confira a fonte nos dois sentidos", "Antes de entregar", "Rotas de leitura"):
            grupo = next(g for g in grupos if g["arquivo"] == "SKILL.md" and g["titulo"] == titulo)
            self.assertTrue(grupo["protegido"], titulo)
            self.assertNotIn(grupo["id"], ids_candidatos)
        self.assertTrue(all(g["tokens_est"] > 0 for g in grupos))

    def test_remover_protegido_e_erro(self):
        with tempfile.TemporaryDirectory() as td:
            root = montar_skill_falsa(pathlib.Path(td))
            grupos = ablacao.inventario(root)
            textos = ablacao.ler_textos(root)
            protegido = next(g for g in grupos if g["protegido"]
                             and "invariantes" in g["id"])
            with self.assertRaises(ValueError):
                ablacao.aplicar_remocao(textos, grupos, [protegido["id"]])
            inutil = next(g for g in grupos if "inutil" in g["id"])
            podado = ablacao.aplicar_remocao(textos, grupos, [inutil["id"]])
            self.assertNotIn("Enfeite removível", podado["SKILL.md"])
            self.assertIn("Nunca invente fatos", podado["SKILL.md"])

    def test_granularidades(self):
        for gran in ("modulo", "secao", "regra"):
            grupos = ablacao.inventario(granularidade=gran)
            self.assertTrue(grupos, gran)
            self.assertEqual(len({g["id"] for g in grupos}), len(grupos), gran)
        modulos = ablacao.inventario(granularidade="modulo")
        nucleo = next(g for g in modulos if g["arquivo"] == "SKILL.md")
        self.assertTrue(nucleo["protegido"])

class TestAblacaoGananciosa(unittest.TestCase):
    def test_remove_inutil_mantem_importante_e_protegida(self):
        with tempfile.TemporaryDirectory() as td:
            root = montar_skill_falsa(pathlib.Path(td))
            grupos = ablacao.inventario(root)
            textos = ablacao.ler_textos(root)
            casos = [f"C{i}" for i in range(10)]
            res = ablacao.eliminacao_gananciosa(
                avaliador_mentira(), grupos, textos, casos,
                margem=0.02, n_boot=500)
            self.assertTrue(any("inutil" in r for r in res["removidos"]))
            self.assertFalse(any("importa" in r for r in res["removidos"]))
            self.assertFalse(any("invariantes" in r for r in res["removidos"]))
            fronteira = ablacao.fronteira_pareto(res["pontos"])
            self.assertTrue(fronteira)
            tokens = [p["tokens_est"] for p in fronteira]
            self.assertEqual(tokens, sorted(tokens))
            self.assertLess(tokens[0], ablacao.tokens_config(grupos))

    def test_ablacao_por_grupo_ordena_por_delta(self):
        with tempfile.TemporaryDirectory() as td:
            root = montar_skill_falsa(pathlib.Path(td))
            grupos = ablacao.inventario(root)
            textos = ablacao.ler_textos(root)
            casos = [f"C{i}" for i in range(6)]
            res = ablacao.ablacao_por_grupo(
                avaliador_mentira(), grupos, textos, casos, n_boot=500)
            deltas = [r["diferenca_media"] for r in res["por_grupo"]]
            self.assertEqual(deltas, sorted(deltas))
            pior = res["por_grupo"][0]
            self.assertIn("importa", pior["grupo"])
            self.assertAlmostEqual(pior["diferenca_media"], -0.5)

    def test_dev_decide_held_out_so_confirma(self):
        registro = []
        with tempfile.TemporaryDirectory() as td:
            root = montar_skill_falsa(pathlib.Path(td))
            m = ablacao.rodar(avaliador_mentira(registro), skill_dir=root,
                              margem=0.02, modelo_alvo="modelo-x",
                              n_boot=500, data="2026-12-28")
            splits = [s for s, _ in registro]
            # Toda decisão (tentativas variadas) no dev; held_out só no
            # fim, completo vs podado final.
            primeiro_held = splits.index("held_out")
            self.assertTrue(all(s == "dev" for s in splits[:primeiro_held]))
            self.assertEqual(splits[primeiro_held:], ["held_out", "held_out"])
            self.assertTrue(m["confirmacao_held_out"]["confirmado"])
            self.assertTrue(any("inutil" in r
                                for r in m["removidos_propostos"]))

    def test_held_out_reprova_poda_que_passou_no_dev(self):
        # Avaliador que só perde qualidade no held_out: sobreajuste.
        def avaliar(config):
            perda = 0.5 if (config["split"] == "held_out"
                            and config["removidos"]) else 0.0
            return {cid: 1.0 - perda for cid in config["casos"]}
        with tempfile.TemporaryDirectory() as td:
            root = montar_skill_falsa(pathlib.Path(td))
            m = ablacao.rodar(avaliar, skill_dir=root, margem=0.02,
                              modelo_alvo="modelo-x", n_boot=500)
            self.assertTrue(m["removidos_propostos"])
            self.assertFalse(m["confirmacao_held_out"]["confirmado"])

    def test_nao_inferioridade_exige_piso_do_ic(self):
        self.assertTrue(ablacao.nao_inferior(
            {"ic95": [-0.01, 0.0]}, margem=0.02))
        self.assertFalse(ablacao.nao_inferior(
            {"ic95": [-0.03, 0.01]}, margem=0.02))
        self.assertFalse(ablacao.nao_inferior({"ic95": None}, margem=0.02))

    def test_expiracao_por_geracao_de_modelo(self):
        with tempfile.TemporaryDirectory() as td:
            root = montar_skill_falsa(pathlib.Path(td))
            m = ablacao.rodar(avaliador_mentira(), skill_dir=root,
                              margem=0.02, modelo_alvo="modelo-x",
                              n_boot=200, data="2026-12-28")
            for g in m["grupos"]:
                self.assertEqual(g["expiracao"]["modelo_alvo"], "modelo-x")
                self.assertEqual(g["expiracao"]["registrado_em"], "2026-12-28")
            self.assertEqual(ablacao.grupos_expirados(m, "modelo-x"), [])
            self.assertEqual(len(ablacao.grupos_expirados(m, "modelo-y")),
                             len(m["grupos"]))

    def test_stub_deterministico_e_cli_sem_avaliador_nao_roda(self):
        a, b = ablacao.avaliador_stub(), ablacao.avaliador_stub()
        config = {"removidos": ["x#y"], "casos": ["DEV-01", "DEV-02"],
                  "split": "dev", "textos": {}}
        self.assertEqual(a(config), b(config))
        self.assertEqual(ablacao.main(["rodar"]), 2)
        self.assertEqual(ablacao.main(
            ["rodar", "--stub", "--avaliador-cmd", "x"]), 2)

    def test_avaliador_comando(self):
        with tempfile.TemporaryDirectory() as td:
            stub = pathlib.Path(td) / "avaliador.py"
            stub.write_text(
                "import json, sys\n"
                "config = json.load(sys.stdin)\n"
                "perda = 0.5 if config['removidos'] else 0.0\n"
                "print(json.dumps({c: 1.0 - perda for c in config['casos']}))\n",
                encoding="utf-8")
            avaliar = ablacao.avaliador_comando(f"{sys.executable} {stub}")
            scores = avaliar({"removidos": ["a#b"], "casos": ["C1"],
                              "split": "dev", "textos": {}})
            self.assertEqual(scores, {"C1": 0.5})

class TestTokensPorCasoAprovado(unittest.TestCase):
    def test_estimativa_chars_3_8_e_none_sem_aprovados(self):
        self.assertEqual(benchmark.estimar_tokens("x" * 380), 100)
        self.assertEqual(benchmark.tokens_por_caso_aprovado(1000, 4), 250.0)
        self.assertIsNone(benchmark.tokens_por_caso_aprovado(1000, 0))
        self.assertIsNone(benchmark.tokens_por_caso_aprovado(None, 4))

    def test_portao_reprova_engordar_sem_ganho(self):
        antes = {"humanizar": {"tokens": 8000, "aprovados": 8, "casos": 10}}
        depois = {"humanizar": {"tokens": 9600, "aprovados": 8, "casos": 10}}
        res = benchmark.portao_regressao_tokens(antes, depois, limiar_pct=10)
        self.assertFalse(res["aprovado"])
        self.assertEqual(res["violacoes"], ["humanizar"])
        self.assertEqual(res["detalhes"]["humanizar"]["crescimento_pct"], 20.0)

    def test_portao_aprova_com_ganho_ou_dentro_do_limiar(self):
        antes = {"r": {"tokens": 8000, "aprovados": 8, "casos": 10}}
        com_ganho = {"r": {"tokens": 9600, "aprovados": 9, "casos": 10}}
        self.assertTrue(benchmark.portao_regressao_tokens(
            antes, com_ganho, limiar_pct=10)["aprovado"])
        pouco = {"r": {"tokens": 8400, "aprovados": 8, "casos": 10}}
        self.assertTrue(benchmark.portao_regressao_tokens(
            antes, pouco, limiar_pct=10)["aprovado"])
        # Limiar configurável: 5% reprova o mesmo crescimento de 5%+...
        self.assertFalse(benchmark.portao_regressao_tokens(
            antes, {"r": {"tokens": 8500, "aprovados": 8, "casos": 10}},
            limiar_pct=5)["aprovado"])
        # Sem aprovação conhecida, engordar além do limiar reprova.
        self.assertFalse(benchmark.portao_regressao_tokens(
            {"r": 8000}, {"r": 9600}, limiar_pct=10)["aprovado"])
        # Chave nova é listada, não reprova sozinha.
        res = benchmark.portao_regressao_tokens(
            antes, {**antes, "nova": {"tokens": 100}}, limiar_pct=10)
        self.assertTrue(res["aprovado"])
        self.assertEqual(res["chaves_novas"], ["nova"])

    def test_tokens_rota_bate_com_route(self):
        rota = benchmark.tokens_carregados_rota(["ajuste_local"])
        nucleo = (TESTS_DIR.parent / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(rota["tokens_carregados_est"],
                         benchmark.estimar_tokens(nucleo))
        rota2 = benchmark.tokens_carregados_rota(
            ["calibrar_voz"], ["perfil_ou_generos"])
        self.assertGreater(rota2["tokens_carregados_est"],
                           rota["tokens_carregados_est"])
        self.assertLess(rota2["tokens_carregados_est"],
                        rota2["tokens_biblioteca_est"])

    def test_metricas_registram_tokens_e_aprovados(self):
        casos = benchmark.carregar_casos("held_out")[:2]
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / "sysA").mkdir(parents=True)
            for c in casos:
                (root / "sysA" / f"{c['id']}.txt").write_text(
                    "Texto simples e direto, sem alerta.", encoding="utf-8")
            tokens = {c["id"]: 4000 for c in casos}
            res = benchmark.avaliar_metricas(
                casos, root, ["sysA"], tokens_por_caso=tokens)["sysA"]
            self.assertEqual(res["tokens_carregados_total_est"], 8000)
            self.assertEqual(res["casos_com_tokens"], 2)
            if res["casos_aprovados"]:
                self.assertEqual(
                    res["tokens_por_caso_aprovado"],
                    round(8000 / res["casos_aprovados"], 1))
            else:
                self.assertIsNone(res["tokens_por_caso_aprovado"])
            # Sem tokens informados: null declarado, nunca inventado.
            sem = benchmark.avaliar_metricas(casos, root, ["sysA"])["sysA"]
            self.assertIsNone(sem["tokens_carregados_total_est"])
            self.assertIsNone(sem["tokens_por_caso_aprovado"])

    def test_run_evals_resumo_tokens_por_rota(self):
        registros = [
            {"rota": "triggers:descriptions", "tokens_carregados_est": 100,
             "correct": True, "got_skill": "x", "split": "dev", "tokens": None,
             "wall_s": 0.1},
            {"rota": "triggers:descriptions", "tokens_carregados_est": 100,
             "correct": False, "got_skill": "y", "split": "dev", "tokens": None,
             "wall_s": 0.1},
            {"rota": "paired:com-skill", "tokens_carregados_est": 4000,
             "output_file": "x.txt", "returncode": 0, "tokens": None,
             "wall_s": 0.1},
        ]
        resumo = run_evals.resumir(registros[:2], registros[2:])
        por_rota = resumo["tokens_carregados"]["por_rota"]
        self.assertEqual(
            por_rota["triggers:descriptions"]["tokens_por_caso_aprovado"],
            200.0)
        # Pareada sem julgamento ainda: null, não proxy disfarçado.
        self.assertIsNone(
            por_rota["paired:com-skill"]["tokens_por_caso_aprovado"])
        self.assertEqual(resumo["triggers"]["tokens_por_caso_aprovado"],
                         200.0)

if __name__ == "__main__":
    unittest.main()
