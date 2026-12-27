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

if __name__ == "__main__":
    unittest.main()
