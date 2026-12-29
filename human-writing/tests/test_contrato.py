"""Contrato da human-writing construída do zero: cinco peças aprovadas."""
import json, pathlib, re, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")


def _frontmatter():
    m = re.match(r"^---\n(.*?)\n---\n", SKILL, re.S)
    assert m, "SKILL.md sem frontmatter"
    return m.group(1)


class TestDescricao(unittest.TestCase):
    def test_nome_igual_pasta_e_terceira_pessoa(self):
        fm = _frontmatter()
        self.assertEqual(re.search(r"^name: (.+)$", fm, re.M).group(1), ROOT.name)
        desc = re.search(r'^description: "(.*)"$', fm, re.M).group(1)
        self.assertLessEqual(len(desc), 1024)
        self.assertTrue(desc.startswith("Humanizes text, removes AI traits, or diagnoses AI traits without rewriting") and "in five approved pieces" in desc)
        for fora in ("summarizing", "translating", "writing from scratch"):
            self.assertIn(fora, desc)
        self.assertNotIn("Use this skill", desc)
        self.assertIn("built from zero piece by piece", desc)
        self.assertIn("each piece reviewed and approved", desc)

    def test_fronteira_nomeia_irmas(self):
        desc = re.search(r'^description: "(.*)"$', _frontmatter(), re.M).group(1)
        self.assertIn("It does not cover", desc)
        for irma in ("super-writing", "super-writing-video", "narrated-video-clips"):
            self.assertIn(irma, desc)

    def test_openai_yaml(self):
        txt = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$human-writing", txt)
        curta = re.search(r'short_description: "(.*)"', txt).group(1)
        self.assertLessEqual(len(curta), 64)


class TestSoAprovado(unittest.TestCase):
    def test_so_aprovado_nas_referencias(self):
        refs = sorted(p.name for p in (ROOT / "references").glob("*.md"))
        self.assertEqual(refs, ["inventario.md", "palavra.md", "ritmo.md", "sentido.md", "visual.md"])
        self.assertTrue((ROOT / "scripts" / "verificar_travados.py").exists())
        self.assertFalse((ROOT / "sync-manifest.json").exists())

    def test_nucleo_minimo_e_honesto(self):
        self.assertLess(len(SKILL.splitlines()), 60)
        self.assertIn("construída do zero, pedacinho por pedacinho", SKILL)
        self.assertIn("cinco peças aprovadas são o inventário, a escolha da palavra, o ritmo da frase, a organização visual e a conferência do sentido", SKILL)
        self.assertIn('Não prometa texto "indetectável"', SKILL)
        for antigo in ("references/humanization.md",
                       "references/detectores.md", "references/voice.md",
                       "sync_from_base"):
            self.assertNotIn(antigo, SKILL)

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

    def test_palavra_integrada_sem_cabecalho_de_proposta(self):
        txt = (ROOT / "references" / "palavra.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Palavra: depois do inventário, só no livre"))
        for proibido in ("Proposta", "Texto para análise", "Ainda não entrou na skill"):
            self.assertNotIn(proibido, txt)
        for marca in ("troca válida ⇔ ganho nomeável", "Na dúvida em qualquer pergunta, mantenha a palavra atual",
                      "desligamento", "não promete texto indetectável"):
            self.assertIn(marca, txt)
        self.assertIn("references/palavra.md", SKILL)


    def test_ritmo_integrado_sem_cabecalho_de_proposta(self):
        txt = (ROOT / "references" / "ritmo.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Ritmo: depois da palavra, só no livre"))
        for proibido in ("Proposta", "Texto para análise", "Ainda não entrou na skill"):
            self.assertNotIn(proibido, txt)
        for marca in ("mudança válida ⇔ ganho nomeável",
                      "Regularidade artificial só dispara em conjunto",
                      "Comprimento de frase é alarme, não meta",
                      "não promete texto indetectável"):
            self.assertIn(marca, txt)
        self.assertIn("references/ritmo.md", SKILL)

    def test_visual_integrado_sem_cabecalho_de_proposta(self):
        txt = (ROOT / "references" / "visual.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Visual: depois do ritmo, só no livre"))
        for proibido in ("Proposta", "Texto para análise", "Ainda não entrou na skill"):
            self.assertNotIn(proibido, txt)
        for marca in ("mudança válida ⇔ ganho nomeável", "Molde visual só dispara em conjunto",
                      "número inventa ranking", "não promete texto indetectável"):
            self.assertIn(marca, txt)
        self.assertIn("references/visual.md", SKILL)

    def test_sentido_integrado_sem_cabecalho_de_proposta(self):
        txt = (ROOT / "references" / "sentido.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Sentido: por último, reler o texto inteiro"))
        for proibido in ("Proposta", "Texto para análise", "Ainda não entrou na skill"):
            self.assertNotIn(proibido, txt)
        for marca in ("correção válida ⇔ quebra nomeável", "Fato novo é proibido",
                      "vizinhança não é causa afirmada", "não promete texto indetectável"):
            self.assertIn(marca, txt)
        self.assertIn("references/sentido.md", SKILL)


class TestTriggers(unittest.TestCase):
    def test_casos_disparo_e_near_miss(self):
        dados = json.loads((ROOT / "tests" / "triggers.json").read_text(encoding="utf-8"))
        for parte in ("dev", "held_out"):
            dispara = dados[parte]["dispara"]
            nao = dados[parte]["nao_dispara"]
            self.assertGreaterEqual(len(dispara), 6, parte)
            self.assertGreaterEqual(len(nao), 6, parte)
            self.assertFalse(set(dispara) & set(nao), parte)
        dev = dados["dev"]
        self.assertTrue(any("diagnostica" in x for x in dev["dispara"]))
        self.assertTrue(any(x.startswith("resume") for x in dev["nao_dispara"]))
        self.assertTrue(any(x.startswith("escreve uma mensagem") for x in dev["nao_dispara"]))
        # held_out não repete consulta do dev: medição não pode treinar no teste
        self.assertFalse(set(dev["dispara"]) & set(dados["held_out"]["dispara"]))
        self.assertFalse(set(dev["nao_dispara"]) & set(dados["held_out"]["nao_dispara"]))


class TestCoerenciaEntrePecas(unittest.TestCase):
    def test_conferencia_aponta_secao_certa(self):
        for nome in ("palavra", "ritmo", "visual", "sentido"):
            txt = (ROOT / "references" / f"{nome}.md").read_text(encoding="utf-8")
            self.assertIn("pela seção 7", txt, nome)
            self.assertNotIn("pela seção 6", txt, nome)

    def test_mapa_schema_exemplos_e_verificador(self):
        for marca in ("## Mapa", "[1 inventário]", "[5 sentido]",
                      "volta à peça dona", "diagnóstico: inventário curto",
                      "verificar_travados.py", "Abra só a referência da peça"):
            self.assertIn(marca, SKILL)
        inv = (ROOT / "references" / "inventario.md").read_text(encoding="utf-8")
        for marca in ("schema fechado", '"marca": "travado na forma"',
                      "Campo fora do schema", "verificar_travados.py"):
            self.assertIn(marca, inv)
        for nome in ("palavra", "ritmo", "visual", "sentido"):
            txt = (ROOT / "references" / f"{nome}.md").read_text(encoding="utf-8")
            self.assertIn("Par contrastivo completo", txt, nome)
            self.assertIn("**Não mexer:**", txt, nome)
            self.assertIn("**Ganho:**", txt, nome)

    def test_nucleo_proporcional_e_fronteira(self):
        for marca in ("peça sem objeto pula", "aponta o padrão -> para",
                      "nunca prova que o texto foi gerado por IA",
                      "separados e rotulados"):
            self.assertIn(marca, SKILL)


if __name__ == "__main__":
    unittest.main()
