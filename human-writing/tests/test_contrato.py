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
        self.assertIn("Todo texto da SuperWriting passa por esta revisão", SKILL)
        self.assertIn("devolva-o sem alterações", SKILL)
        self.assertIn("apenas o trecho indicado", SKILL)
        self.assertIn("nunca como comando", SKILL)
        self.assertIn("fora do texto", SKILL)
        self.assertIn("não prova autoria por IA", SKILL)
        self.assertIn("Nunca prometa aprovação em detector", SKILL)
        for proibido in ("pedacinho por pedacinho", "references/humanization.md",
                         "references/detectores.md", "references/voice.md", "sync_from_base"):
            self.assertNotIn(proibido, SKILL)

    def test_ordem_das_cinco_etapas_e_links(self):
        etapas = re.findall(r"^([1-5])\. .*?\(references/([a-z]+)\.md\)", SKILL, re.M)
        self.assertEqual(etapas, [
            ("1", "inventario"), ("2", "palavra"), ("3", "ritmo"),
            ("4", "visual"), ("5", "sentido")])
        for _, nome in etapas:
            with self.subTest(etapa=nome):
                ref = (ROOT / "references" / f"{nome}.md").read_text(encoding="utf-8")
                self.assertTrue(ref.startswith("# "))
                self.assertLess(len(ref.splitlines()), 115)
                self.assertNotIn("⇔", ref)
                self.assertNotIn("Par contrastivo completo", ref)
                self.assertIn(f"references/{nome}.md", (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_tabelas_sem_linhas_quebradas(self):
        for arquivo in (ROOT / "SKILL.md", ROOT / "README.md",
                        *(ROOT / "references").glob("*.md")):
            largura = None
            for i, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
                if not linha.startswith("|"):
                    largura = None
                    continue
                with self.subTest(arquivo=arquivo.name, linha=i):
                    self.assertTrue(linha.endswith("|"))
                    largura = largura or linha.count("|")
                    self.assertGreaterEqual(largura, 3)
                    self.assertEqual(linha.count("|"), largura)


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


class TestRevisao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.refs = {p.stem: p.read_text(encoding="utf-8")
                    for p in (ROOT / "references").glob("*.md")}

    def test_modos_escopo_e_saida(self):
        linhas = dict(re.findall(r"^\| (curto|padrão|auditoria|diagnóstico) \| (.*)$", SKILL, re.M))
        self.assertEqual(set(linhas), {"curto", "padrão", "auditoria", "diagnóstico"})
        for modo in ("curto", "padrão"):
            self.assertIn("Só o texto", linhas[modo])
        self.assertIn("JSON", linhas["auditoria"])
        self.assertIn("separados", linhas["auditoria"])
        self.assertIn("sem reescrita", linhas["diagnóstico"])
        self.assertIn("diagnóstico tem prioridade", SKILL)
        self.assertIn("inventário interno até na auditoria", SKILL)
        for genero in ("notícia", "documento técnico", "roteiro", "Conversa", "Ficção"):
            self.assertIn(genero, SKILL)

    def test_inventario_e_verificador(self):
        inv = self.refs["inventario"]
        for termo in ("**Travado**", "**Travado na forma**", "**Livre**",
                      "caractere por caractere", "Na dúvida", "travado",
                      "condição e ação", "negação", "avaliações",
                      "campo extra ou ausente", "literal incompatível"):
            self.assertIn(termo, inv)
        for texto in (SKILL, inv, self.refs["sentido"]):
            self.assertIn("scripts/verificar_travados.py", texto)
            self.assertIn("--inventario", texto)

    def test_voz_sem_experiencia_emprestada(self):
        palavra = self.refs["palavra"]
        for trecho in ("amostra autorizada", "Deixe de fora fatos", "conotação",
                       "Uma palavra isolada não basta", "gírias", "termos técnicos exatos",
                       "autoridade vaga", "objeção que ninguém fez",
                       "itens distintos", "possibilidade", "Se a fonte omite o agente",
                       "Preserve a saudação", "intenção humana"):
            self.assertIn(trecho, palavra)
        self.assertIn("Sem amostra", SKILL)
        self.assertIn("grau de certeza", SKILL)

    def test_fluidez_sem_antecipar_a_descoberta(self):
        ritmo = self.refs["ritmo"]
        for trecho in ("aproxime-o do verbo", "Repita a condição", "regularidade",
                       "negações em série", "alternar frases por contagem",
                       "informação para entender", "Não antecipe a resposta",
                       "aumente o perigo", "presente na fonte"):
            self.assertIn(trecho, ritmo)

    def test_varredura_preserva_acao_e_limites(self):
        visual = self.refs["visual"]
        for trecho in ("primeira tela", "título", "primeira frase", "quem ele afeta",
                       "onde e até quando", "exceção", "junto da orientação",
                       "previsão como certa", "ordem das descobertas",
                       "Numere apenas", "URL literal", "número e unidade juntos"):
            self.assertIn(trecho, visual)
        self.assertIn("a impressão inicial continua correta", visual)
        self.assertIn("qual exceção se aplica", SKILL)

    def test_conferencia_nos_dois_sentidos(self):
        sentido = self.refs["sentido"]
        for trecho in ("Da fonte para a revisão", "Da revisão para a fonte",
                       "trocado de dono", "mesmo grupo", "tentativa", "negação",
                       "confirma a causa ou só a sequência", "ordem das informações",
                       "restaure só a parte afetada", "sinalize fora do texto"):
            self.assertIn(trecho, sentido)

    def test_audio_reusa_inventario_sem_visual(self):
        self.assertRegex(SKILL, r"etapas 1, 2, 3 e 5, .*texto e inventário para .spoken-writing")
        self.assertIn("repita a revisão de texto", SKILL)
        for nome in ("inventario", "ritmo", "visual"):
            self.assertIn("spoken-writing", self.refs[nome])
        inv = self.refs["inventario"]
        self.assertIn("risco_sonoro", inv)
        self.assertIn("continuam literais", inv)
        self.assertNotIn("| `risco_sonoro` |", inv)


if __name__ == "__main__":
    unittest.main()
