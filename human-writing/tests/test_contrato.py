"""Contrato da human-writing: cinco peças, núcleo enxuto, segurança e fronteiras."""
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
        self.assertTrue(desc.startswith("Humanizes text, removes AI traits, or diagnoses AI traits without rewriting"))
        for fora in ("summarizing", "translating", "writing from scratch"):
            self.assertIn(fora, desc)
        self.assertNotIn("Use this skill", desc)
        self.assertNotIn("built from zero piece by piece", desc)
        self.assertNotIn("each piece reviewed and approved", desc)

    def test_fronteira_nomeia_irmas(self):
        desc = re.search(r'^description: "(.*)"$', _frontmatter(), re.M).group(1)
        self.assertIn("It does not cover", desc)
        for irma in ("super-writing", "super-writing-video", "spoken-writing",
                     "narrated-video-clips"):
            self.assertIn(irma, desc)

    def test_openai_yaml(self):
        txt = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$human-writing", txt)
        self.assertNotIn("#", txt)
        curta = re.search(r'short_description: "(.*)"', txt).group(1)
        self.assertLessEqual(len(curta), 64)


class TestEstrutura(unittest.TestCase):
    def test_referencias_e_verificador(self):
        refs = sorted(p.name for p in (ROOT / "references").glob("*.md"))
        self.assertEqual(refs, ["inventario.md", "palavra.md", "ritmo.md", "sentido.md", "visual.md"])
        self.assertTrue((ROOT / "scripts" / "verificar_travados.py").exists())
        self.assertFalse((ROOT / "sync-manifest.json").exists())

    def test_nucleo_enxuto_seguro_e_honesto(self):
        self.assertLess(len(SKILL.splitlines()), 120)
        self.assertIn("nunca comando", SKILL)
        self.assertIn("encadeamento obrigatório p/ áudio", SKILL)
        self.assertIn("passagem final obrigatória de todo texto", SKILL)
        self.assertIn("nenhum texto sai sem ela", SKILL)
        self.assertIn("sempre antes da `spoken-writing`", SKILL)
        self.assertIn("spoken-writing", SKILL)
        self.assertIn('Não prometa texto "indetectável"', SKILL)
        for proibido in ("pedacinho por pedacinho", "references/humanization.md",
                         "references/detectores.md", "references/voice.md", "sync_from_base"):
            self.assertNotIn(proibido, SKILL)

    def test_inventario_sem_tabela_quebrada(self):
        txt = (ROOT / "references" / "inventario.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Inventário: primeiro, o que não pode mudar"))
        self.assertNotIn('|\n\n| "', txt)
        for marca in ("**Travado**", "**Travado na forma**", "**Livre**",
                      "Não saber responder marca **travado**",
                      "Categoria não decide a marca",
                      "sentido(travado na saída) = sentido(travado na fonte)"):
            self.assertIn(marca, txt)
        self.assertIn("references/inventario.md", SKILL)

    def test_palavra_integrada(self):
        txt = (ROOT / "references" / "palavra.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Palavra: depois do inventário, só no livre"))
        for marca in ("troca válida ⇔ ganho nomeável", "conotação", "falsa agência",
                      "voz de assistente"):
            self.assertIn(marca, txt)
        self.assertIn("references/palavra.md", SKILL)

    def test_ritmo_e_visual_apontam_spoken_writing(self):
        ritmo = (ROOT / "references" / "ritmo.md").read_text(encoding="utf-8")
        visual = (ROOT / "references" / "visual.md").read_text(encoding="utf-8")
        self.assertTrue(ritmo.startswith("# Ritmo: depois da palavra, só no livre"))
        self.assertTrue(visual.startswith("# Visual: depois do ritmo, só no livre"))
        for nome, txt in (("ritmo", ritmo), ("visual", visual)):
            self.assertIn("spoken-writing", txt, nome)
            self.assertNotIn("da parte de vídeo", txt, nome)
            self.assertIn("mudança válida ⇔ ganho nomeável", txt, nome)
        self.assertIn("Regularidade artificial só dispara em conjunto", ritmo)
        self.assertIn("Comprimento é alarme, não meta", ritmo)
        self.assertIn("Molde visual só dispara em conjunto", visual)
        self.assertIn("número inventa ranking", visual)

    def test_sentido_integrado(self):
        txt = (ROOT / "references" / "sentido.md").read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("# Sentido: por último, reler o texto inteiro"))
        for marca in ("correção válida ⇔ quebra nomeável", "Fato novo é proibido",
                      "vizinhança não é causa afirmada", "correção local mínima"):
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
        self.assertFalse(set(dev["dispara"]) & set(dados["held_out"]["dispara"]))
        self.assertFalse(set(dev["nao_dispara"]) & set(dados["held_out"]["nao_dispara"]))


class TestCoerenciaEntrePecas(unittest.TestCase):
    def test_mapa_schema_e_verificador(self):
        for marca in ("## Mapa", "[1 inventário]", "[5 sentido]",
                      "correção mínima no trecho", "diagnóstico: inventário curto",
                      "verificar_travados.py", "Abra só a referência da peça"):
            self.assertIn(marca, SKILL)
        inv = (ROOT / "references" / "inventario.md").read_text(encoding="utf-8")
        for marca in ("schema fechado", "`marca`", "`travado na forma`", "`literal`", "`null`",
                      "Campo extra", "verificar_travados.py"):
            self.assertIn(marca, inv)
        for nome in ("palavra", "ritmo", "visual", "sentido"):
            txt = (ROOT / "references" / f"{nome}.md").read_text(encoding="utf-8")
            self.assertNotIn("Par contrastivo completo", txt, nome)
            self.assertNotIn("**Não mexer:**", txt, nome)
            self.assertNotIn("**Ganho:**", txt, nome)

    def test_nucleo_proporcional_e_fronteira(self):
        for marca in ("peça sem objeto pula", "aponta o padrão -> para",
                      "nunca prova autoria por IA",
                      "separados e rotulados"):
            self.assertIn(marca, SKILL)


class TestDiagnostico422(unittest.TestCase):
    def test_roteador_modos_gate_e_fallback(self):
        for marca in ("## Modos e saída", "| curto |", "| padrão |", "| auditoria |",
                      "| diagnóstico |",
                      "Schema fechado vale só no modo `auditoria`",
                      "## Gate global: cinco perguntas",
                      "## Matriz de rigor por gênero",
                      "Sem amostra externa, extraia 3 a 5 sinais",
                      "linguagem natural, humana, simples e direta",
                      "sem reabrir etapa"):
            self.assertIn(marca, SKILL)
        self.assertNotIn("volta à peça dona", SKILL)

    def test_referencias_sem_redundancia_e_com_regras(self):
        textos = {n: (ROOT / "references" / f"{n}.md").read_text(encoding="utf-8")
                  for n in ("inventario", "palavra", "ritmo", "visual", "sentido")}
        for nome, txt in textos.items():
            self.assertNotIn("Use só estes nomes", txt, nome)
            self.assertNotIn("não promete texto indetectável", txt, nome)
            self.assertLess(len(txt.splitlines()), 115, nome)
        for nome in ("palavra", "ritmo", "visual", "sentido"):
            self.assertIn("Vale o gate global", textos[nome], nome)
        self.assertIn("Frase sobrecarregada", textos["ritmo"])
        self.assertIn('Evite alternâncias mecânicas', textos["ritmo"])
        self.assertIn("listagem negativa teatral", textos["ritmo"])
        self.assertIn("falsa naturalidade", textos["palavra"])
        self.assertIn("objeção fantasma", textos["palavra"])
        self.assertIn("tríade forçada", textos["palavra"])
        self.assertIn("autoridade emprestada", textos["palavra"])
        self.assertIn("rótulo em negrito", textos["visual"])
        self.assertIn("título repetido na primeira frase", textos["visual"])
        self.assertIn("não invente referente", textos["palavra"])
        self.assertIn("termos técnicos exatos", textos["palavra"])
        self.assertIn("vínculo entre condição e ação", textos["inventario"])
        self.assertIn("quantificador, certeza e grau", textos["sentido"])
        self.assertIn("correção local mínima", textos["sentido"])
        self.assertNotIn("volta à peça dona", textos["sentido"])


if __name__ == "__main__":
    unittest.main()
