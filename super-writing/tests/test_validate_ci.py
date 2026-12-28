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

    def test_anotacao_ci_escapa_percentual(self):
        v = self.validadores["super-writing"]
        anotacao = v._anotacao_ci("error", "falhou 100%\nagora")
        self.assertTrue(anotacao.startswith("::error title=validate_graph"))
        self.assertIn("100%25", anotacao)
        self.assertNotIn("\n", anotacao)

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
