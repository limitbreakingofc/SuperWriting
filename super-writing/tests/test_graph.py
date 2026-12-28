import copy, pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import route, validate_graph

class TestGrafoCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grafo = route.carregar()

    def test_valido(self):
        self.assertEqual(validate_graph.validar(self.grafo), [])

    def test_ajuste_local_so_nucleo(self):
        r = route.resolver(self.grafo, ["ajuste_local"])
        self.assertEqual(r["modulos"], [])

    def test_texto_falado_com_amostra_carrega_voice(self):
        r = route.resolver(self.grafo, ["texto_falado"], ["calibrar_com_amostra"])
        self.assertEqual(r["modulos"], ["spoken", "voice"])

    def test_narrativa_tema_saturado_carrega_creativity(self):
        r = route.resolver(self.grafo, ["cena_ou_narrativa"], ["tema_saturado"])
        self.assertEqual(r["modulos"], ["storytelling", "creativity"])

    def test_ciclo_requer_reprova(self):
        g = copy.deepcopy(self.grafo)
        g["ligacoes"].append({"origem": "voice", "tipo": "requer", "destino": "spoken"})
        g["ligacoes"].append({"origem": "spoken", "tipo": "requer", "destino": "voice"})
        self.assertTrue(any("ciclo" in e for e in validate_graph.validar(g)))

    def test_condicao_e_entrada_desconhecidas(self):
        with self.assertRaises(ValueError):
            route.resolver(self.grafo, ["texto_falado"], ["inventada"])
        with self.assertRaises(ValueError):
            route.resolver(self.grafo, ["inventada"])

    def test_indice_equivale_ao_manifesto(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(route.indice_texto(self.grafo), skill)

    def test_compacto_coincide_com_resolvedor(self):
        combos = [(["ajuste_local"], []), (["texto_falado"], ["calibrar_com_amostra"])]
        for entradas, conds in combos:
            r = route.resolver(self.grafo, entradas, conds)
            linhas = route.compacto(r).splitlines()
            arquivos = linhas[:-2] if r["arquivos"] else []
            self.assertEqual(arquivos, r["arquivos"])

    def test_sem_travessao_na_skill(self):
        arquivos = [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md"))
        for arq in arquivos:
            self.assertNotIn("—", arq.read_text(encoding="utf-8"), arq.name)

    def test_revisao_independente_carrega_reviewer(self):
        r = route.resolver(self.grafo, ["revisao_independente"])
        self.assertEqual(r["modulos"], ["reviewer"])

    def test_modulo_orfao_e_condicao_sem_uso_reprovam(self):
        g = copy.deepcopy(self.grafo)
        del g["entradas"]["revisao_independente"]
        erros = validate_graph.validar(g)
        self.assertTrue(any("órfão" in e and "reviewer" in e for e in erros), erros)

        g2 = copy.deepcopy(self.grafo)
        g2["condicoes"].append("condicao_fantasma")
        erros2 = validate_graph.validar(g2)
        self.assertTrue(any("condicao_fantasma" in e for e in erros2), erros2)

    def test_orcamento_rota_mede_economia(self):
        r_rapido = route.resolver(self.grafo, ["ajuste_local"])
        orc_r = route.orcamento_rota(r_rapido, self.grafo)
        r_hum = route.resolver(self.grafo, ["humanizar"])
        orc_h = route.orcamento_rota(r_hum, self.grafo)
        self.assertGreater(orc_r["economia_pct"], 50.0)
        self.assertGreater(orc_h["tokens_carregados_est"], orc_r["tokens_carregados_est"])
        self.assertLess(orc_h["tokens_carregados_est"], orc_h["tokens_biblioteca_est"])

    def test_divisao_modulos_pesados_sob_demanda(self):
        r_hum = route.resolver(self.grafo, ["humanizar"])
        self.assertEqual(r_hum["modulos"], ["humanization"])
        r_hum_pt = route.resolver(self.grafo, ["humanizar"], ["texto_ptbr"])
        self.assertEqual(r_hum_pt["modulos"], ["humanization", "humanization-ptbr"])
        self.assertLess(
            route.orcamento_rota(r_hum, self.grafo)["tokens_carregados_est"],
            route.orcamento_rota(r_hum_pt, self.grafo)["tokens_carregados_est"],
        )

        r_voz = route.resolver(self.grafo, ["calibrar_voz"])
        self.assertEqual(r_voz["modulos"], ["voice"])
        r_voz_full = route.resolver(self.grafo, ["calibrar_voz"], ["perfil_ou_generos"])
        self.assertEqual(r_voz_full["modulos"], ["voice", "voice-calibration"])
        self.assertLess(
            route.orcamento_rota(r_voz, self.grafo)["tokens_carregados_est"],
            route.orcamento_rota(r_voz_full, self.grafo)["tokens_carregados_est"],
        )

if __name__ == "__main__":
    unittest.main()
