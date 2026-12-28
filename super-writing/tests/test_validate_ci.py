import http.server, importlib.util, pathlib, sys, threading, unittest

SKILLS = pathlib.Path(__file__).resolve().parents[2]

def _carregar(nome_modulo, caminho):
    spec = importlib.util.spec_from_file_location(nome_modulo, caminho)
    modulo = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(caminho.parent))
    try:
        spec.loader.exec_module(modulo)
    finally:
        sys.path.remove(str(caminho.parent))
    return modulo

class TestSpecFrontmatter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.validadores = {
            pasta: _carregar(f"validate_{pasta}",
                             SKILLS / pasta / "scripts" / "validate_graph.py")
            for pasta in ("super-writing", "super-writing-video")
        }

    def _fm(self, pasta, corpo_fm):
        v = self.validadores[pasta]
        return v._validar_frontmatter(f"---\n{corpo_fm}\n---\n\n# Skill\n",
                                      pasta=pasta)

    def test_skills_reais_passam_e_tem_license(self):
        for pasta, v in self.validadores.items():
            with self.subTest(pasta=pasta):
                texto = (SKILLS / pasta / "SKILL.md").read_text(encoding="utf-8")
                self.assertEqual(v._validar_frontmatter(texto, pasta=pasta), [])
                self.assertIn('license: "MIT"', texto)
                self.assertTrue((SKILLS / pasta / "LICENSE").exists())
                self.assertNotIn("author:", texto.split("---")[1])

    def test_campo_fora_da_lista_fechada_reprova(self):
        erros = self._fm("super-writing",
                         'name: super-writing\ndescription: "x"\nauthor: "Alguém"')
        self.assertTrue(any("fora da spec" in e for e in erros))

    def test_nome_diferente_da_pasta_e_hifen_consecutivo(self):
        erros = self._fm("super-writing",
                         'name: outra-skill\ndescription: "x"')
        self.assertTrue(any("diferente do nome da pasta" in e for e in erros))
        erros = self._fm("super-writing",
                         'name: super--writing\ndescription: "x"')
        self.assertTrue(any("hífen consecutivo" in e for e in erros))

    def test_description_acima_do_limite_reprova(self):
        erros = self._fm("super-writing",
                         'name: super-writing\ndescription: "' + "x" * 1025 + '"')
        self.assertTrue(any("description" in e for e in erros))

    def test_link_externo_contra_servidor_local(self):
        v = self.validadores["super-writing"]

        class Manipulador(http.server.BaseHTTPRequestHandler):
            def do_HEAD(self):
                self.send_response(200 if self.path == "/ok" else 404)
                self.end_headers()
            def log_message(self, *args):
                pass

        servidor = http.server.HTTPServer(("127.0.0.1", 0), Manipulador)
        fio = threading.Thread(target=servidor.serve_forever, daemon=True)
        fio.start()
        try:
            base = f"http://127.0.0.1:{servidor.server_address[1]}"
            self.assertIsNone(v._checar_link_externo(base + "/ok", timeout=5))
            self.assertIn("404", v._checar_link_externo(base + "/nada", timeout=5))
        finally:
            servidor.shutdown()
            servidor.server_close()
            fio.join(timeout=2)

    def test_anotacao_ci_escapa_percentual(self):
        v = self.validadores["super-writing"]
        anotacao = v._anotacao_ci("error", "falhou 100%\nagora")
        self.assertTrue(anotacao.startswith("::error title=validate_graph"))
        self.assertIn("100%25", anotacao)
        self.assertNotIn("\n", anotacao)


class TestCustoLinksETeto(unittest.TestCase):
    """Link em prosa sem aviso, teto arbitrário e declaração direta."""

    @classmethod
    def setUpClass(cls):
        cls.validadores = {
            pasta: _carregar(f"validate_custo_{pasta}",
                             SKILLS / pasta / "scripts" / "validate_graph.py")
            for pasta in ("super-writing", "super-writing-video")
        }

    def _grafo_fixture(self):
        return {
            "entradas": {"entrada": ["a"]},
            "modulos": {m: {"caminho": f"references/{m}.md",
                            "finalidade": m, "quando": m}
                        for m in ("a", "b", "c", "d")},
            "condicoes": ["cond_x"],
            "ligacoes": [
                {"origem": "a", "tipo": "requer", "destino": "b"},
                {"origem": "a", "tipo": "ativa_se", "destino": "c",
                 "condicao": "cond_x"},
                {"origem": "a", "tipo": "ver_tambem", "destino": "d"},
            ],
        }

    def _erros_links(self, texto_a, skill="# Skill\n"):
        v = self.validadores["super-writing"]
        irma = {"nome": "super-writing-video", "tokens_nucleo": 1000,
                "tokens_modulo": {"roteiro": 500}}
        return v._erros_custo_links(
            {"a": texto_a}, skill, self._grafo_fixture(),
            {"a": 100, "b": 100, "c": 200, "d": 300},
            "super-writing", irma=irma)

    def test_link_garantido_por_requer_dispensa_marcador(self):
        self.assertEqual(self._erros_links("Base em [b.md](b.md)."), [])

    def test_link_ver_tambem_sem_aviso_reprova(self):
        erros = self._erros_links("Veja [d.md](d.md).")
        self.assertTrue(any("sem aviso de custo" in e for e in erros), erros)
        self.assertEqual(
            self._erros_links(
                "Veja [d.md](d.md) (+~300 tokens est. fora da rota)."), [])

    def test_marcador_com_numero_errado_reprova(self):
        erros = self._erros_links(
            "Veja [d.md](d.md) (+~30 tokens est. fora da rota).")
        self.assertTrue(any("desatualizado" in e for e in erros), erros)

    def test_link_ativa_se_exige_condicao_do_grafo(self):
        erros = self._erros_links(
            "Abra [c.md](c.md) (+~200 tokens est. fora da rota).")
        self.assertTrue(any("condições" in e for e in erros), erros)
        erros = self._erros_links(
            "Abra [c.md](c.md) (se outra; senão +~200 tokens est. "
            "fora da rota).")
        self.assertTrue(any("condições" in e for e in erros), erros)
        self.assertEqual(
            self._erros_links(
                "Abra [c.md](c.md) (se cond_x; senão +~200 tokens est. "
                "fora da rota)."), [])

    def test_mencao_cruzada_sem_aviso_ou_errada_reprova(self):
        erros = self._erros_links("Montagem em `roteiro` (`super-writing-video`).")
        self.assertTrue(any("sem" in e and "custo" in e for e in erros), erros)
        self.assertEqual(
            self._erros_links(
                "Montagem em `roteiro` (`super-writing-video`, fora da "
                "rota: +~1500 tokens est.)."), [])
        erros = self._erros_links(
            "Montagem em `roteiro` (`super-writing-video`, fora da "
            "rota: +~500 tokens est.).")
        self.assertTrue(any("desatualizado" in e for e in erros), erros)
        erros = self._erros_links(
            "Montagem em `inexistente` (`super-writing-video`, fora da "
            "rota: +~1500 tokens est.).")
        self.assertTrue(any("inexistente" in e for e in erros), erros)

    def test_skill_link_e_mencao_irma_sem_aviso_reprovam(self):
        erros = self._erros_links(
            "Texto.", skill="# Skill\n\nVeja [references/d.md](references/d.md).\n")
        self.assertTrue(any("SKILL.md" in e for e in erros), erros)
        self.assertEqual(
            self._erros_links(
                "Texto.",
                skill="# Skill\n\nVeja [references/d.md](references/d.md) "
                      "(+~300 tokens est. fora da rota).\n"), [])
        erros = self._erros_links(
            "Texto.", skill="# Skill\n\nUse `super-writing-video`.\n")
        self.assertTrue(any("skill irmã" in e for e in erros), erros)

    def test_orcamento_fixture_teto_medico(self):
        v = self.validadores["super-writing"]
        grafo = self._grafo_fixture()
        tokens = {"a": 100, "b": 100, "c": 200, "d": 300}
        # simples: núcleo 1000 + a + b (requer) = 1200; completa + c = 1400
        grafo["orcamento"] = {
            "teto_rota_simples_tokens_est": 1260,
            "teto_rota_completa_tokens_est": 1470,
            "justificativa": "máximo medido de cada classe mais 5%",
        }
        self.assertEqual(v._erros_orcamento(grafo, tokens, 1000), [])
        grafo["orcamento"]["teto_rota_simples_tokens_est"] = 1100
        erros = v._erros_orcamento(grafo, tokens, 1000)
        self.assertTrue(any("acima do teto" in e for e in erros), erros)
        grafo["orcamento"]["teto_rota_simples_tokens_est"] = 5000
        erros = v._erros_orcamento(grafo, tokens, 1000)
        self.assertTrue(any("folgado" in e for e in erros), erros)
        del grafo["orcamento"]
        self.assertTrue(v._erros_orcamento(grafo, tokens, 1000))

    def test_declaracao_direta_confere_nas_duas_skills(self):
        import copy, json
        for pasta, v in self.validadores.items():
            grafo = json.loads((SKILLS / pasta / "graph.json").read_text(
                encoding="utf-8"))
            self.assertEqual(v._erros_modo_direto(grafo), [], pasta)
            # Declarar direto num módulo de modo seções reprova.
            g = copy.deepcopy(grafo)
            alvo = next(mid for mid, d in g["modulos"].items()
                        if not d.get("leitura_integral")
                        and not d.get("leitura_direta"))
            g["modulos"][alvo]["leitura_direta"] = True
            erros = v._erros_modo_direto(g)
            self.assertTrue(any(alvo in e for e in erros), (pasta, erros))

class TestCiCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ci = _carregar("ci_check_escrita",
                           SKILLS / "super-writing" / "scripts" / "ci_check.py")

    def test_versao_lida_das_duas_skills(self):
        for pasta in ("super-writing", "super-writing-video"):
            self.assertRegex(self.ci.versao_de(SKILLS / pasta), r"^\d+\.\d+")

    def test_aviso_de_versao_sem_irma_e_pulado(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            pasta = pathlib.Path(td) / "super-writing"
            pasta.mkdir()
            (pasta / "SKILL.md").write_text(
                '---\nname: super-writing\ndescription: "x"\nmetadata:\n'
                '  version: "1.0"\n---\n', encoding="utf-8")
            nivel, _ = self.ci.aviso_versao(pasta)
            self.assertEqual(nivel, "pulado")

    def test_divergencia_e_aviso_nao_erro(self):
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            for pasta, versao in (("super-writing", "1.0.1"),
                                  ("super-writing-video", "1.0")):
                d = pathlib.Path(td) / pasta
                d.mkdir()
                (d / "SKILL.md").write_text(
                    f'---\nname: {pasta}\ndescription: "x"\nmetadata:\n'
                    f'  version: "{versao}"\n---\n', encoding="utf-8")
            nivel, mensagem = self.ci.aviso_versao(pathlib.Path(td) / "super-writing")
            self.assertEqual(nivel, "aviso")
            self.assertIn("divergem", mensagem)

if __name__ == "__main__":
    unittest.main()
