import json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).absolute().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ci_check, route

TEXTO_FIXTURE = """# Título do módulo

Consultar quando o caso pede este módulo.

## Primeira seção

Corpo da primeira seção, com a regra principal.

```markdown
## Isto é código, não seção
```

### Subseção com acentuação

Detalhe da subseção.

## Primeira seção

Cabeçalho repetido ganha slug próprio.
"""

class TestSecoesDeTexto(unittest.TestCase):
    def test_faixas_particionam_e_apontam_para_o_cabecalho(self):
        secoes = route.secoes_de_texto(TEXTO_FIXTURE, "references/x.md")
        linhas = TEXTO_FIXTURE.splitlines()
        self.assertEqual(secoes[0]["slug"], "inicio")
        self.assertEqual(secoes[0]["linha_inicio"], 1)
        for anterior, seguinte in zip(secoes, secoes[1:]):
            self.assertEqual(seguinte["linha_inicio"], anterior["linha_fim"] + 1)
        self.assertEqual(secoes[-1]["linha_fim"], len(linhas))
        for secao in secoes[1:]:
            cabecalho = linhas[secao["linha_inicio"] - 1]
            self.assertTrue(cabecalho.startswith("#"), cabecalho)
            self.assertIn(secao["titulo"], cabecalho)
            self.assertGreater(secao["tokens_est"], 0)

    def test_slug_unico_sem_acento_e_codigo_ignorado(self):
        secoes = route.secoes_de_texto(TEXTO_FIXTURE)
        slugs = [s["slug"] for s in secoes]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertIn("primeira-secao", slugs)
        self.assertIn("primeira-secao-2", slugs)
        self.assertIn("subsecao-com-acentuacao", slugs)
        self.assertNotIn("isto-e-codigo-nao-secao", slugs)
        self.assertEqual(route.slugificar("CTA de abertura!"), "cta-de-abertura")

    def test_use_quando_vem_da_primeira_linha_util(self):
        secoes = route.secoes_de_texto(TEXTO_FIXTURE)
        primeira = next(s for s in secoes if s["slug"] == "primeira-secao")
        self.assertTrue(primeira["use_quando"].startswith("Corpo da primeira"))

class TestIndiceDaSkill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grafo = route.carregar()

    def _rota_com_modulo(self, predicado):
        for entrada in sorted(self.grafo["entradas"]):
            resultado = route.resolver(self.grafo, [entrada])
            for mid in resultado["modulos"]:
                if predicado(mid, self.grafo["modulos"][mid]):
                    return entrada, resultado, mid
        return None, None, None

    def test_contexto_e_faixas_conferem_com_o_arquivo(self):
        entrada, resultado, mid = self._rota_com_modulo(
            lambda mid, dados: True)
        self.assertIsNotNone(mid)
        indice = route.indice_secoes(resultado, self.grafo)
        modulo = next(m for m in indice["modulos"] if m["modulo"] == mid)
        self.assertIn("consultar quando:", modulo["contexto"])
        self.assertIn(self.grafo["modulos"][mid]["quando"], modulo["contexto"])
        linhas = (ROOT / modulo["arquivo"]).read_text(
            encoding="utf-8").splitlines()
        self.assertEqual(modulo["secoes"][-1]["linha_fim"], len(linhas))
        slugs = [s["slug"] for s in modulo["secoes"]]
        self.assertEqual(len(slugs), len(set(slugs)))
        for secao in modulo["secoes"]:
            self.assertEqual(secao["arquivo"], modulo["arquivo"])

    def test_leitura_integral_de_modulo_e_de_secao_marcadas(self):
        _, resultado, mid = self._rota_com_modulo(
            lambda mid, dados: dados.get("leitura_integral"))
        self.assertIsNotNone(mid, "graph.json sem módulo de leitura integral")
        indice = route.indice_secoes(resultado, self.grafo)
        modulo = next(m for m in indice["modulos"] if m["modulo"] == mid)
        self.assertTrue(modulo["leitura_integral"])
        self.assertTrue(all(s["leitura_integral"] for s in modulo["secoes"]))
        self.assertEqual(modulo["modo_leitura"], "direto")
        bloco = route._bloco_modulo_texto(modulo)
        self.assertIn("leitura direta", bloco)
        self.assertNotIn("use quando", bloco)
        self.assertNotIn("\n", bloco)

        com_secao = [(mid, dados) for mid, dados in self.grafo["modulos"].items()
                     if dados.get("secoes_integrais")]
        self.assertTrue(com_secao, "graph.json sem seção de leitura integral")
        mid2, dados2 = com_secao[0]
        resultado2 = {"modulos": [mid2], "bloqueios": [], "verificacoes": []}
        modulo2 = route.indice_secoes(resultado2, self.grafo)["modulos"][0]
        marcadas = {s["slug"] for s in modulo2["secoes"] if s["leitura_integral"]}
        self.assertEqual(marcadas, set(dados2["secoes_integrais"]))
        self.assertFalse(modulo2["leitura_integral"])

    def test_ganho_secoes_menor_que_arquivo_numa_rota_real(self):
        melhor = None
        for entrada in sorted(self.grafo["entradas"]):
            resultado = route.resolver(self.grafo, [entrada])
            if not resultado["modulos"]:
                continue
            orc = route.orcamento_secoes(resultado, self.grafo)
            if melhor is None or orc["ganho_tokens_est"] > melhor[1]["ganho_tokens_est"]:
                melhor = (entrada, orc)
        entrada, orc = melhor
        self.assertGreater(orc["ganho_tokens_est"], 0, entrada)
        self.assertLess(orc["tokens_modo_secoes_est"],
                        orc["tokens_arquivo_inteiro_est"])
        for detalhe in orc["modulos"]:
            self.assertEqual(
                detalhe["tokens_modo_secoes_est"],
                detalhe["tokens_bloco_est"] + detalhe["tokens_secoes_est"])
            self.assertEqual(
                detalhe["ganho_modulo_est"],
                detalhe["tokens_arquivo_est"]
                - detalhe["tokens_modo_secoes_est"])

    def test_selecao_explicita_e_slug_desconhecido(self):
        _, resultado, mid = self._rota_com_modulo(
            lambda mid, dados: not (dados.get("leitura_integral") or dados.get("leitura_direta")))
        indice = route.indice_secoes(resultado, self.grafo)
        modulo = next(m for m in indice["modulos"] if m["modulo"] == mid)
        slug = next(s["slug"] for s in modulo["secoes"] if s["nivel"] >= 2)
        orc = route.orcamento_secoes(resultado, self.grafo,
                                     selecao={mid: [slug]})
        detalhe = next(d for d in orc["modulos"] if d["modulo"] == mid)
        self.assertEqual(detalhe["secoes_escolhidas"], [slug])
        with self.assertRaises(ValueError):
            route.orcamento_secoes(resultado, self.grafo,
                                   selecao={mid: ["slug-que-nao-existe"]})


def _texto_modulo(titulo, secoes):
    """secoes: [(titulo_secao, repeticoes)] com corpo repetido."""
    partes = [f"# {titulo}", "", f"Consultar quando {titulo} resolve.", ""]
    for nome, repeticoes in secoes:
        partes.append(f"## {nome}")
        partes.append("")
        partes.append("palavra de corpo da seção para medir tokens. " * repeticoes)
        partes.append("")
    return "\n".join(partes)

class TestDecisaoLeitura(unittest.TestCase):
    """Modo seções desligado onde perde, com fixtures adversariais."""

    @classmethod
    def setUpClass(cls):
        cls._td = tempfile.TemporaryDirectory()
        cls.raiz = pathlib.Path(cls._td.name)
        (cls.raiz / "references").mkdir()
        (cls.raiz / "SKILL.md").write_text("# Skill\n\nNúcleo.\n",
                                           encoding="utf-8")
        arquivos = {
            "integral": _texto_modulo("Integral", [("Parte um", 40),
                                                   ("Parte dois", 40)]),
            "pequeno": "# Pequeno\n\nConsultar quando é curto.\n\n"
                       "Corpo curto sem seção endereçável.\n",
            "indice-caro": _texto_modulo(
                "Índice caro",
                [(f"Seção número {i}", 1) for i in range(30)]),
            "grande": _texto_modulo("Grande", [("Parte um", 60),
                                               ("Parte dois", 60),
                                               ("Parte três", 60),
                                               ("Parte quatro", 60)]),
            "com-integral": _texto_modulo(
                "Com integral",
                [("Parte comum", 10), ("Seção integral grande", 90),
                 ("Outra parte", 12), ("Última parte", 11)]),
        }
        for mid, texto in arquivos.items():
            (cls.raiz / "references" / f"{mid}.md").write_text(
                texto, encoding="utf-8")
        cls.grafo = {
            "entradas": {mid: [mid] for mid in arquivos},
            "modulos": {
                "integral": {"caminho": "references/integral.md",
                             "finalidade": "integral", "quando": "sempre",
                             "leitura_integral": True},
                "pequeno": {"caminho": "references/pequeno.md",
                            "finalidade": "pequeno", "quando": "curto",
                            "leitura_direta": True},
                "indice-caro": {"caminho": "references/indice-caro.md",
                                "finalidade": "caro", "quando": "muitas",
                                "leitura_direta": True},
                "grande": {"caminho": "references/grande.md",
                           "finalidade": "grande", "quando": "parte"},
                "com-integral": {
                    "caminho": "references/com-integral.md",
                    "finalidade": "misto", "quando": "parte",
                    "secoes_integrais": ["secao-integral-grande"]},
            },
            "condicoes": [], "acoes": [], "verificacoes": [],
            "ligacoes": [],
        }

    @classmethod
    def tearDownClass(cls):
        cls._td.cleanup()

    def _indice(self, *mids):
        resultado = {"modulos": list(mids), "bloqueios": [],
                     "verificacoes": []}
        return route.indice_secoes(resultado, self.grafo, root=self.raiz)

    def _orcamento(self, *mids, selecao=None):
        resultado = {"modulos": list(mids), "bloqueios": [],
                     "verificacoes": []}
        return route.orcamento_secoes(resultado, self.grafo,
                                      root=self.raiz, selecao=selecao)

    def test_modos_e_motivos_por_modulo(self):
        indice = self._indice("integral", "pequeno", "indice-caro",
                              "grande", "com-integral")
        modos = {m["modulo"]: m["modo_leitura"] for m in indice["modulos"]}
        self.assertEqual(modos, {"integral": "direto", "pequeno": "direto",
                                 "indice-caro": "direto", "grande": "secoes",
                                 "com-integral": "secoes"})
        motivos = {m["modulo"]: m["motivo_modo"] for m in indice["modulos"]}
        self.assertIn("leitura integral", motivos["integral"])
        self.assertIn("sem seção endereçável", motivos["pequeno"])
        self.assertIn(">= arquivo", motivos["indice-caro"])
        self.assertIn("< arquivo", motivos["grande"])
        self.assertFalse(indice["rota_toda_direta"])

    def test_direto_nao_emite_indice_nem_paga_indice(self):
        indice = self._indice("integral", "pequeno")
        self.assertTrue(indice["rota_toda_direta"])
        texto = route.secoes_texto(indice)
        self.assertIn("rota toda em leitura direta", texto)
        self.assertNotIn("use quando", texto)
        orc = self._orcamento("integral", "pequeno")
        for detalhe in orc["modulos"]:
            self.assertEqual(detalhe["modo_efetivo"], "direto")
            # Bloco emitido é uma linha curta de decisão, nunca o índice.
            self.assertLessEqual(detalhe["tokens_bloco_est"], 40)
            self.assertEqual(detalhe["tokens_secoes_est"],
                             detalhe["tokens_arquivo_est"])
            # Perda residual é só a linha de decisão, não o índice.
            self.assertEqual(detalhe["ganho_modulo_est"],
                             -detalhe["tokens_bloco_est"])

    def test_secao_integral_conta_tokens_reais_nao_mediana(self):
        detalhe = self._orcamento("com-integral")["modulos"][0]
        self.assertEqual(detalhe["secoes_escolhidas"],
                         ["secao-integral-grande"])
        self.assertEqual(detalhe["tokens_secoes_est"],
                         detalhe["tokens_secoes_integrais_est"])
        self.assertGreater(detalhe["tokens_secoes_integrais_est"],
                           detalhe["tokens_secao_mediana_est"])

    def test_selecao_que_alcanca_o_arquivo_vira_direto(self):
        indice = self._indice("grande")
        slugs = [s["slug"] for s in indice["modulos"][0]["secoes"]]
        detalhe = self._orcamento(
            "grande", selecao={"grande": slugs})["modulos"][0]
        self.assertEqual(detalhe["modo_efetivo"], "direto")
        self.assertIn("leitura direta efetiva", detalhe["aviso"])
        self.assertEqual(detalhe["tokens_secoes_est"],
                         detalhe["tokens_arquivo_est"])

    def test_selecao_parcial_em_integral_avisa(self):
        detalhe = self._orcamento(
            "integral", selecao={"integral": ["parte-um"]})["modulos"][0]
        self.assertIn("leitura direta", detalhe["aviso"])

    def test_rota_real_perda_residual_so_a_linha_de_decisao(self):
        grafo = route.carregar()
        for entrada in grafo["entradas"]:
            resultado = route.resolver(grafo, [entrada])
            orc = route.orcamento_secoes(resultado, grafo)
            perda_maxima = sum(d["tokens_bloco_est"] for d in orc["modulos"]
                               if d["modo_efetivo"] == "direto")
            self.assertGreaterEqual(orc["ganho_tokens_est"], -perda_maxima,
                                    entrada)
            for detalhe in orc["modulos"]:
                dados = grafo["modulos"][detalhe["modulo"]]
                if dados.get("leitura_integral") or dados.get("leitura_direta"):
                    self.assertEqual(detalhe["modo_leitura"], "direto",
                                     detalhe["modulo"])

class TestPrefixoEstavel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grafo = route.carregar()

    def test_hash_deterministico_e_sensivel_ao_conteudo(self):
        entrada = sorted(self.grafo["entradas"])[-1]
        resultado = route.resolver(self.grafo, [entrada])
        self.assertEqual(route.hash_prefixo(resultado),
                         route.hash_prefixo(resultado))
        self.assertRegex(route.hash_prefixo(resultado), r"^[0-9a-f]{16}$")
        with tempfile.TemporaryDirectory() as td:
            raiz = pathlib.Path(td)
            (raiz / "SKILL.md").write_text("# Skill\n", encoding="utf-8")
            (raiz / "mod.md").write_text("# Mod\n", encoding="utf-8")
            antes = route.hash_prefixo(["mod.md"], root=raiz)
            (raiz / "mod.md").write_text("# Mod mudado\n", encoding="utf-8")
            self.assertNotEqual(antes, route.hash_prefixo(["mod.md"], root=raiz))

    def test_saida_sem_volatil_e_repetivel(self):
        for entrada in sorted(self.grafo["entradas"]):
            resultado = route.resolver(self.grafo, [entrada])
            texto1 = route.secoes_texto(route.indice_secoes(resultado, self.grafo))
            texto2 = route.secoes_texto(route.indice_secoes(resultado, self.grafo))
            self.assertEqual(texto1, texto2)
            self.assertNotIn(str(ROOT), texto1)

    def test_cli_secoes_json_e_budget(self):
        entrada = next(e for e in sorted(self.grafo["entradas"])
                       if any(not self.grafo["modulos"][m].get("leitura_direta")
                              and not self.grafo["modulos"][m].get("leitura_integral")
                              for m in self.grafo["entradas"][e]))
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "route.py"),
             entrada, "--secoes", "--budget", "--json"],
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        dados = json.loads(proc.stdout)
        self.assertRegex(dados["hash_prefixo"], r"^[0-9a-f]{16}$")
        self.assertIn("secoes", dados)
        self.assertIn("orcamento_secoes", dados)
        self.assertIn("teto_aplicavel_tokens_est", dados["orcamento"])
        for modulo in dados["secoes"]["modulos"]:
            self.assertIn(modulo["modo_leitura"], ("direto", "secoes"))
            self.assertTrue(modulo["motivo_modo"])
        self.assertNotIn(str(ROOT), proc.stdout)
        proc2 = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "route.py"),
             entrada, "--secoes"], capture_output=True, text=True)
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        self.assertIn("linhas ", proc2.stdout)

class TestCiPrefixo(unittest.TestCase):
    def test_higiene_rejeita_bom_espaco_final_e_crlf(self):
        with tempfile.TemporaryDirectory() as td:
            raiz = pathlib.Path(td)
            (raiz / "limpo.md").write_text("# Limpo\n\nTexto.\n", encoding="utf-8")
            self.assertEqual(ci_check.higiene_prefixo(raiz), [])
            (raiz / "bom.md").write_bytes(b"\xef\xbb\xbf# Com BOM\n")
            (raiz / "espaco.py").write_text("x = 1  \n", encoding="utf-8")
            (raiz / "crlf.json").write_bytes(b'{"a": 1}\r\n')
            erros = ci_check.higiene_prefixo(raiz)
            self.assertTrue(any("bom.md" in e and "BOM" in e for e in erros), erros)
            self.assertTrue(any("espaco.py" in e and "espaço final" in e
                                for e in erros), erros)
            self.assertTrue(any("crlf.json" in e and "LF" in e for e in erros), erros)

    def test_verificar_prefixo_da_skill_real(self):
        self.assertEqual(ci_check.verificar_prefixo(ROOT), [])

if __name__ == "__main__":
    unittest.main()
