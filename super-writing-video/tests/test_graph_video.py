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

    def test_rotas_citadas_em_leitura_direta(self):
        for entrada in ("escrever_roteiro", "entregar_roteiro_par"):
            orc = route.orcamento_secoes(
                route.resolver(self.grafo, [entrada]), self.grafo)
            self.assertTrue(orc["rota_toda_direta"], entrada)
            detalhe = orc["modulos"][0]
            self.assertEqual(detalhe["modo_efetivo"], "direto", entrada)
            self.assertGreaterEqual(orc["ganho_tokens_est"],
                                    -detalhe["tokens_bloco_est"], entrada)
            self.assertLess(detalhe["tokens_bloco_est"],
                            detalhe["tokens_indice_est"], entrada)
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for entrada in ("escrever_roteiro", "entregar_roteiro_par"):
            linha = next(l for l in skill.splitlines()
                         if l.startswith(f"- `{entrada}`:"))
            self.assertIn("(leitura direta)", linha, entrada)

    def test_teto_de_rota_aviso_e_classes(self):
        simples = route.orcamento_rota(
            route.resolver(self.grafo, ["avaliar_dados"]), self.grafo)
        self.assertEqual(simples["classe_rota"], "simples")
        self.assertFalse(simples["acima_do_teto"])
        self.assertIsNone(simples["aviso_teto"])
        completa = route.orcamento_rota(
            route.resolver(self.grafo, ["escrever_roteiro"],
                           self.grafo["condicoes"]), self.grafo)
        self.assertEqual(completa["classe_rota"], "completa")
        self.assertTrue(completa["acima_do_teto_simples"])
        self.assertFalse(completa["acima_do_teto"])
        self.assertIn("teto de rota simples", completa["aviso_teto"])
        gigante = route.orcamento_rota(
            route.resolver(self.grafo, list(self.grafo["entradas"]),
                           self.grafo["condicoes"]), self.grafo)
        self.assertTrue(gigante["acima_do_teto_simples"])
        self.assertIn("teto de rota simples", gigante["aviso_teto"])

    def test_teto_ausente_baixo_ou_folgado_reprova(self):
        g = copy.deepcopy(self.grafo)
        del g["orcamento"]
        self.assertTrue(any("teto de rota" in e
                            for e in validate_graph.validar(g)))
        g = copy.deepcopy(self.grafo)
        g["orcamento"]["teto_rota_completa_tokens_est"] = 2000
        erros = validate_graph.validar(g)
        self.assertTrue(any("acima do teto de rota completa" in e
                            for e in erros), erros)
        g = copy.deepcopy(self.grafo)
        g["orcamento"]["teto_rota_simples_tokens_est"] = 99999
        g["orcamento"]["teto_rota_completa_tokens_est"] = 99999
        erros = validate_graph.validar(g)
        self.assertTrue(any("folgado demais" in e for e in erros), erros)

    def test_fora_da_rota_ver_tambem_com_custo(self):
        orc = route.orcamento_rota(
            route.resolver(self.grafo, ["criar_abertura"]), self.grafo)
        fora = {i["destino"] for i in orc["fora_da_rota"]}
        self.assertIn("roteiro", fora)
        self.assertIn("gancho-transcricao", fora)
        # ativa_se sem condição não é ver_tambem: não entra como fora.
        self.assertNotIn("ganchos-formatos", fora)
        self.assertNotIn("ganchos-dados", fora)

    def test_cli_compact_com_budget_e_validate_flag_invalida(self):
        import subprocess
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "route.py"),
             "criar_abertura", "--compact", "--budget"],
            capture_output=True, text=True,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("references/ganchos.md", r.stdout)
        self.assertIn("bloqueios:", r.stdout)
        self.assertIn("orçamento:", r.stdout)

        r_inv = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "validate_graph.py"),
             "--flag-inexistente"],
            capture_output=True, text=True,
        )
        self.assertEqual(r_inv.returncode, 2)
        self.assertIn("argumento desconhecido", r_inv.stderr)

if __name__ == "__main__":
    unittest.main()
