"""Contrato da skill: descrição, fronteira, referências e sincronização."""
import hashlib, json, pathlib, re, subprocess, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")


def _frontmatter():
    m = re.match(r"^---\n(.*?)\n---\n", SKILL, re.S)
    assert m, "SKILL.md sem frontmatter"
    return m.group(1)


class TestDescricao(unittest.TestCase):
    def test_nome_igual_pasta_e_terceira_pessoa(self):
        fm = _frontmatter()
        nome = re.search(r"^name: (.+)$", fm, re.M).group(1)
        self.assertEqual(nome, ROOT.name)
        desc = re.search(r'^description: "(.*)"$', fm, re.M).group(1)
        self.assertLessEqual(len(desc), 1024)
        self.assertTrue(desc.startswith("Humanizes"), "descrição em terceira pessoa")
        self.assertNotIn("Use this skill", desc)
        primeira = desc.split(". ")[0] + "."
        self.assertGreaterEqual(len(primeira), 80)
        self.assertLessEqual(len(primeira), 120)

    def test_centro_declarado_humanizar_sem_promessa(self):
        desc = re.search(r'^description: "(.*)"$', _frontmatter(), re.M).group(1)
        self.assertIn("removes AI-sounding traits", desc)
        self.assertIn("preserving facts and voice", desc)
        self.assertIn("Responsabilidade central: humanizar o texto e remover "
                      "qualquer característica de IA", SKILL)
        self.assertIn('Nunca prometer texto "indetectável"', SKILL)
        self.assertIn("sem baixar a qualidade", SKILL)

    def test_fronteira_nomeia_irmas(self):
        desc = re.search(r'^description: "(.*)"$', _frontmatter(), re.M).group(1)
        self.assertIn("It does not cover", desc)
        for irma in ("super-writing-video", "narrated-video-clips"):
            self.assertIn(irma, desc)

    def test_nucleo_enxuto_e_referencias_um_nivel(self):
        self.assertLess(len(SKILL.splitlines()), 500)
        links = re.findall(r"\]\((references/[^)]+)\)", SKILL)
        self.assertTrue(links)
        for link in links:
            self.assertEqual(link.count("/"), 1, link)
            self.assertTrue((ROOT / link).exists(), link)

    def test_openai_yaml(self):
        txt = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$human-writing", txt)
        curta = re.search(r'short_description: "(.*)"', txt).group(1)
        self.assertLessEqual(len(curta), 64)


class TestSincronizacao(unittest.TestCase):
    def test_manifesto_confere_com_copias(self):
        manifesto = json.loads((ROOT / "sync-manifest.json").read_text(encoding="utf-8"))
        for rel, esperado in manifesto["arquivos"].items():
            atual = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            self.assertEqual(atual, esperado, rel)

    def test_copias_marcadas_como_geradas(self):
        for rel in json.loads((ROOT / "sync-manifest.json").read_text(
                encoding="utf-8"))["arquivos"]:
            self.assertIn("GERADO por scripts/sync_from_base.py",
                          (ROOT / rel).read_text(encoding="utf-8"), rel)

    def test_check_contra_mae_quando_presente(self):
        mae = ROOT.parent / "super-writing"
        if not mae.exists():
            self.skipTest("skill mãe ausente; cópia gerada continua válida")
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_from_base.py"),
                            "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_humanizacao_dona_desta_skill_sem_sync_da_mae(self):
        manifesto = json.loads((ROOT / "sync-manifest.json").read_text(
                encoding="utf-8"))["arquivos"]
        for nome in ("humanization.md", "humanization-ptbr.md",
                     "humanization-en.md"):
            self.assertNotIn(f"references/{nome}", manifesto)
            txt = (ROOT / "references" / nome).read_text(encoding="utf-8")
            self.assertNotIn("GERADO por scripts/sync_from_base.py", txt, nome)
        self.assertIn("Humanização e organização visual são desta skill", SKILL)

    def test_script_help(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "sync_from_base.py"),
                            "--help"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("--check", r.stdout)


class TestDetectores(unittest.TestCase):
    def test_mapa_sinal_correcao_sem_promessa(self):
        txt = (ROOT / "references" / "detectores.md").read_text(encoding="utf-8")
        for mecanismo in ("Perplexidade", "Burstiness", "DetectGPT", "Binoculars",
                          "Pangram", "Turnitin", "Watermark", "Estilometria"):
            self.assertIn(mecanismo, txt)
        self.assertIn("Sinal que procura no texto", txt)
        self.assertIn("detector-aware, nunca detector-optimized", txt.lower())
        self.assertIn("nunca prometer", txt.lower())
        self.assertIn("references/detectores.md", SKILL)


class TestTresEtapasPalavraVisualSentido(unittest.TestCase):
    def test_ordem_palavra_depois_visual_declarada(self):
        desc = re.search(r'^description: "(.*)"$', _frontmatter(), re.M).group(1)
        self.assertLess(desc.index("removes AI-sounding traits"),
                        desc.index("organizes the text visually"))
        self.assertIn("Três etapas, sempre nesta ordem: palavra, visual, sentido", SKILL)
        self.assertIn("Visual antes da palavra é maquiagem", SKILL)
        self.assertIn("references/visual.md", SKILL)
        self.assertLess(SKILL.index("## 4. Responsabilidade central"),
                        SKILL.index("## 7. Etapa 2: organização visual humana"))

    def test_visual_dona_desta_skill_sem_sync_da_mae(self):
        manifesto = json.loads((ROOT / "sync-manifest.json").read_text(
            encoding="utf-8"))["arquivos"]
        self.assertNotIn("references/visual.md", manifesto)
        txt = (ROOT / "references" / "visual.md").read_text(encoding="utf-8")
        self.assertNotIn("GERADO por scripts/sync_from_base.py", txt)
        self.assertIn("etapa 2", txt)
        # Cobertura migrada do test_neuro_conforto da mãe.
        self.assertIn("Tamanho manda", txt)
        self.assertIn("serifa ou sem serifa não decide velocidade", txt)
        self.assertIn("organização visual são desta skill", SKILL)

    def test_mae_sem_visual_e_fronteira_nomeia(self):
        mae = ROOT.parent / "super-writing"
        if not mae.exists():
            self.skipTest("skill mãe ausente")
        self.assertFalse((mae / "references" / "visual.md").exists())
        grafo = json.loads((mae / "graph.json").read_text(encoding="utf-8"))
        self.assertNotIn("forma_visual", grafo["entradas"])
        self.assertNotIn("visual", grafo["modulos"])
        desc = re.search(r'^description: "(.*)"$',
                         (mae / "SKILL.md").read_text(encoding="utf-8"),
                         re.M).group(1)
        self.assertIn("organizing text visually for reading (human-writing)", desc)


    def test_tres_etapas_palavra_visual_sentido(self):
        self.assertIn("Três etapas, sempre nesta ordem: palavra, visual, sentido", SKILL)
        self.assertLess(SKILL.index("## 7. Etapa 2: organização visual humana"),
                        SKILL.index("## 8. Etapa 3: sentido"))
        self.assertIn("reler o texto inteiro", SKILL)
        self.assertIn("ligação entre as ideias explícita", SKILL)
        self.assertIn("nada obriga a reler", SKILL)
        self.assertIn("Checklist próprio da etapa", SKILL)


class TestInventario(unittest.TestCase):
    def test_inventario_integrado_sem_cabecalho_de_proposta(self):
        txt = (ROOT / "references" / "inventario.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Inventário: primeiro, o que não pode mudar"))
        for proibido in ("Proposta", "Texto para análise", "Ainda não entrou na skill"):
            self.assertNotIn(proibido, txt)
        for marca in ("**Travado**", "**Travado na forma**", "**Livre**",
                      "Não saber responder marca **travado**",
                      "Categoria não decide a marca",
                      "sentido(travado na saída) = sentido(travado na fonte)"):
            self.assertIn(marca, txt)
        self.assertIn("references/inventario.md", SKILL)
        self.assertLess(SKILL.index("## 2. Inventário"),
                        SKILL.index("## 4. Responsabilidade central"))
        manifesto = json.loads((ROOT / "sync-manifest.json").read_text(
            encoding="utf-8"))["arquivos"]
        self.assertNotIn("references/inventario.md", manifesto)


class TestPrincipioSte(unittest.TestCase):
    def test_principio_sem_manual(self):
        # Destilado do ASD-STE100: entra o princípio, fora dicionário e teto rígido.
        self.assertIn("uma palavra, um significado", SKILL)
        self.assertIn("um termo por conceito", SKILL)
        self.assertIn("sem rodízio de sinônimo", SKILL)
        self.assertIn("condição antes da ação", SKILL)
        self.assertIn("Frase longa é alarme, não proibição", SKILL)
        self.assertIn("Mesmo conceito, mesmo nome", SKILL)
        self.assertNotIn("900 palavras", SKILL)
        self.assertNotIn("dicionário aprovado", SKILL.lower())


class TestTriggers(unittest.TestCase):
    def test_casos_disparo_e_near_miss(self):
        dados = json.loads((ROOT / "tests" / "triggers.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(dados["dispara"]), 6)
        self.assertGreaterEqual(len(dados["nao_dispara"]), 6)
        self.assertFalse(set(dados["dispara"]) & set(dados["nao_dispara"]))


if __name__ == "__main__":
    unittest.main()
