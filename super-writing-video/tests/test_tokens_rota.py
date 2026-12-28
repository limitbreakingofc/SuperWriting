import importlib.util, json, pathlib, unittest

# Tokens carregados por rota nesta skill, usando o route.py existente
# sem editá-lo. A métrica tokens por caso aprovado vive no harness da
# skill irmã (super-writing/tests/benchmark.py); aqui, standalone,
# garantimos a base dela: toda rota mede carga real em chars/3.8,
# nenhuma rota carrega a biblioteca inteira, e a aritmética
# total/aprovados (null sem aprovados) fecha.
ROOT = pathlib.Path(__file__).resolve().parent.parent

def carregar_route():
    spec = importlib.util.spec_from_file_location(
        "route_video_tokens", ROOT / "scripts" / "route.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo

def estimar_tokens(texto):
    return round(len(texto) / 3.8)

def tokens_por_caso_aprovado(tokens_total, aprovados):
    if tokens_total is None or not aprovados:
        return None
    return round(tokens_total / aprovados, 1)

class TestTokensRotaVideo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.route = carregar_route()
        cls.grafo = cls.route.carregar(ROOT / "graph.json")

    def orcamento(self, entrada, condicoes=()):
        resultado = self.route.resolver(self.grafo, [entrada], list(condicoes))
        return self.route.orcamento_rota(resultado, self.grafo, root=ROOT)

    def test_toda_rota_mede_e_nao_carrega_biblioteca_inteira(self):
        for entrada in self.grafo["entradas"]:
            orc = self.orcamento(entrada)
            self.assertGreater(orc["tokens_carregados_est"], 0, entrada)
            self.assertLessEqual(orc["tokens_carregados_est"],
                                 orc["tokens_biblioteca_est"], entrada)
            if entrada != "ajuste_local":
                self.assertLess(orc["tokens_carregados_est"],
                                orc["tokens_biblioteca_est"], entrada)

    def test_estimativa_chars_3_8_consistente_com_arquivos(self):
        nucleo = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        orc = self.orcamento("ajuste_local")
        self.assertEqual(orc["nucleo"]["tokens_est"],
                         estimar_tokens(nucleo))
        self.assertEqual(orc["tokens_carregados_est"],
                         estimar_tokens(nucleo))
        # Rota com módulo: núcleo + módulo, cada um chars/3.8.
        entrada = next(e for e, mods in self.grafo["entradas"].items()
                       if mods)
        orc = self.orcamento(entrada)
        esperado = estimar_tokens(nucleo) + sum(
            estimar_tokens((ROOT / m["arquivo"]).read_text(encoding="utf-8"))
            for m in orc["modulos_carregados"])
        self.assertEqual(orc["tokens_carregados_est"], esperado)

    def test_condicao_nunca_barateia_rota(self):
        # Ativar condição só pode manter ou aumentar a carga: se um dia
        # baratear, o grafo ou a medição quebrou.
        for entrada in self.grafo["entradas"]:
            base = self.orcamento(entrada)["tokens_carregados_est"]
            for condicao in self.grafo.get("condicoes", []):
                com = self.orcamento(entrada, [condicao])
                self.assertGreaterEqual(com["tokens_carregados_est"], base,
                                        f"{entrada}+{condicao}")

    def test_tokens_por_caso_aprovado(self):
        self.assertEqual(tokens_por_caso_aprovado(1000, 4), 250.0)
        self.assertIsNone(tokens_por_caso_aprovado(1000, 0))
        self.assertIsNone(tokens_por_caso_aprovado(None, 4))
        # Dry-run de medição: rota mais cara por caso aprovado quando
        # a aprovação cai, mesmo com a mesma carga.
        orc = self.orcamento("ajuste_local")
        total = orc["tokens_carregados_est"] * 10
        self.assertLess(tokens_por_caso_aprovado(total, 10),
                        tokens_por_caso_aprovado(total, 5))

    def test_teto_simples_e_completa_com_aviso(self):
        for entrada in self.grafo["entradas"]:
            orc = self.orcamento(entrada)
            self.assertLessEqual(
                orc["tokens_carregados_est"],
                orc["teto_rota_simples_tokens_est"], entrada)
            self.assertIsNone(orc["aviso_teto"], entrada)
        completa = self.orcamento("escrever_roteiro",
                                  self.grafo["condicoes"])
        self.assertGreater(completa["tokens_carregados_est"],
                           completa["teto_rota_simples_tokens_est"])
        self.assertLessEqual(completa["tokens_carregados_est"],
                             completa["teto_rota_completa_tokens_est"])
        self.assertIn("confirme", completa["aviso_teto"])

    def test_rotas_que_perdiam_agora_direto(self):
        for entrada in ("escrever_roteiro", "entregar_roteiro_par"):
            resultado = self.route.resolver(self.grafo, [entrada])
            orc = self.route.orcamento_secoes(resultado, self.grafo,
                                              root=ROOT)
            self.assertTrue(orc["rota_toda_direta"], entrada)
            self.assertGreaterEqual(
                orc["ganho_tokens_est"],
                -orc["modulos"][0]["tokens_bloco_est"], entrada)

if __name__ == "__main__":
    unittest.main()
