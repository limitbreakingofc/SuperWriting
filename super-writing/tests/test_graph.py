import copy, pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import route, validate_graph

class TestGrafo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grafo = route.carregar()
    def test_valido(self):
        self.assertEqual(validate_graph.validar(self.grafo), [])
    def test_ajuste_local_so_nucleo(self):
        r = route.resolver(self.grafo, ["ajuste_local"])
        self.assertEqual(r["modulos"], [])
    def test_abertura_simples_sem_formatos_nem_dados(self):
        r = route.resolver(self.grafo, ["criar_abertura"])
        self.assertEqual(r["modulos"], ["ganchos"])
    def test_roteiro_narrado_ciclos(self):
        r = route.resolver(self.grafo, ["escrever_roteiro"],
                           ["trabalhar_abertura", "progressao_em_ciclos", "narrado"])
        self.assertEqual(r["modulos"], ["roteiro", "ganchos", "ganchos-ciclo", "spoken"])
    def test_roteiro_dois_arquivos_carrega_spoken(self):
        r = route.resolver(self.grafo, ["escrever_roteiro"],
                           ["entregar_dois_arquivos"])
        self.assertEqual(r["modulos"], ["roteiro", "spoken"])
    def test_diagnostico_bloqueia_reescrita_e_requer_base(self):
        r = route.resolver(self.grafo, ["diagnosticar_abertura"], ["somente_diagnostico"])
        self.assertEqual(r["modulos"], ["ganchos-diagnostico", "ganchos"])
        self.assertEqual(r["bloqueios"], ["reescrever"])
    def test_transcricao_impede_e_valida(self):
        r = route.resolver(self.grafo, ["selecionar_gancho_real"])
        self.assertEqual(r["bloqueios"], ["fabricar_fala"])
        self.assertEqual(r["verificacoes"], ["conferir_origem"])
    def test_volta_condicional_termina_sem_duplicar(self):
        r = route.resolver(self.grafo, ["avaliar_dados", "criar_abertura"], ["usar_rubrica"])
        self.assertEqual(len(r["modulos"]), len(set(r["modulos"])))
        self.assertEqual(set(r["modulos"]), {"ganchos-dados", "ganchos"})
    def test_ciclo_requer_reprova(self):
        g = copy.deepcopy(self.grafo)
        g["ligacoes"].append({"origem": "ganchos", "tipo": "requer", "destino": "ganchos-dados"})
        self.assertTrue(any("ciclo" in e for e in validate_graph.validar(g)))
    def test_condicao_e_entrada_desconhecidas(self):
        with self.assertRaises(ValueError):
            route.resolver(self.grafo, ["criar_abertura"], ["inventada"])
        with self.assertRaises(ValueError):
            route.resolver(self.grafo, ["inventada"])
    def test_indice_equivale_ao_manifesto(self):
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(route.indice_texto(self.grafo), skill)
if __name__ == "__main__":
    unittest.main()
