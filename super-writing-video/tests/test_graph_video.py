import copy, pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import route, validate_graph

class TestGrafoVideo(unittest.TestCase):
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

    def test_adaptar_exemplo_abre_formatos(self):
        r = route.resolver(self.grafo, ["criar_abertura"], ["adaptar_exemplo"])
        self.assertEqual(r["modulos"], ["ganchos", "ganchos-formatos"])

    def test_roteiro_ciclos_e_abertura(self):
        r = route.resolver(self.grafo, ["escrever_roteiro"],
                           ["trabalhar_abertura", "progressao_em_ciclos"])
        self.assertEqual(r["modulos"], ["roteiro", "ganchos", "ganchos-ciclo"])

    def test_roteiro_dois_arquivos_ativa_entrega_e_sincronia(self):
        r = route.resolver(self.grafo, ["escrever_roteiro"], ["entregar_dois_arquivos"])
        self.assertEqual(r["modulos"], ["roteiro", "roteiro-entrega"])
        self.assertEqual(r["verificacoes"], ["conferir_sincronia"])

    def test_roteiro_cta_animado_carrega_youtube(self):
        r = route.resolver(self.grafo, ["escrever_roteiro"], ["cta_abertura_animado"])
        self.assertEqual(r["modulos"], ["roteiro", "youtube"])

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

    def test_indice_fatorado_compacto_e_completo(self):
        idx = route.indice_texto(self.grafo)
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(idx, skill)
        self.assertIn("Expansões ao abrir módulo", idx)
        self.assertIn("bloqueio: fabricar_fala", idx)
        self.assertIn("verificação: conferir_origem", idx)
        self.assertIn("verificação: conferir_sincronia", idx)
        self.assertIn("comparar_formatos ou adaptar_exemplo", idx)

    def test_sem_travessao_na_skill(self):
        arquivos = [ROOT / "SKILL.md"] + sorted((ROOT / "references").glob("*.md"))
        for arq in arquivos:
            self.assertNotIn("—", arq.read_text(encoding="utf-8"), arq.name)

if __name__ == "__main__":
    unittest.main()
