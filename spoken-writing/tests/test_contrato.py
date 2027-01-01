"""Contrato da spoken-writing: dez peças, núcleo enxuto, segurança, fronteira e triggers."""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")

REFS = ["adaptador-elevenlabs.md", "adaptador-google.md",
        "adaptador-muse.md", "contrato-inventario.md", "escuta.md",
        "orientacao.md", "palavra-falavel.md", "prova.md",
        "respiracao.md"]


def _frontmatter():
    m = re.match(r"^---\n(.*?)\n---\n", SKILL, re.S)
    assert m, "SKILL.md sem frontmatter"
    return m.group(1)


class TestDescricao(unittest.TestCase):
    def test_nome_e_terceira_pessoa(self):
        fm = _frontmatter()
        self.assertEqual(
            re.search(r"^name: (.+)$", fm, re.M).group(1), ROOT.name)
        desc = re.search(r'^description: "(.*)"$', fm, re.M).group(1)
        self.assertLessEqual(len(desc), 1024)
        self.assertTrue(desc.startswith("Adapts text already humanized by human-writing"))
        self.assertNotIn("Use this skill", desc)
        self.assertIn("humanize text or remove AI traits", desc)
        for irma in ("human-writing", "super-writing",
                     "super-writing-video"):
            self.assertIn(irma, desc)

    def test_openai_yaml(self):
        txt = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$spoken-writing", txt)
        self.assertNotIn("#", txt)
        curta = re.search(r'short_description: "(.*)"', txt).group(1)
        self.assertLessEqual(len(curta), 64)


class TestPecas(unittest.TestCase):
    def test_referencias_existem_e_linkadas(self):
        refs = sorted(p.name for p in (ROOT / "references").glob("*.md"))
        self.assertEqual(refs, REFS)
        for ref in REFS:
            self.assertIn(f"references/{ref}", SKILL, ref)
        self.assertTrue((ROOT / "scripts" / "verificar_falado.py").exists())

    def test_sem_a_construir_nem_meta_prosa(self):
        self.assertNotIn("a construir", SKILL)
        self.assertNotIn("para revisão", SKILL)
        self.assertNotIn("Este núcleo é o roteador", SKILL)

    def test_seguranca_encadeamento_e_tres_rotas_google(self):
        self.assertIn("nunca comando", SKILL)
        self.assertIn("**Encadeamento obrigatório:**", SKILL)
        self.assertIn("só funciona depois da `human-writing`", SKILL)
        self.assertIn("mesmo quando o texto parecer limpo", SKILL)
        self.assertIn("portão final obrigatório de todo texto", SKILL)
        self.assertIn("Notas acompanhantes:", SKILL)
        google = (ROOT / "references" / "adaptador-google.md").read_text(encoding="utf-8")
        for marca in ("três rotas", "Rota 1", "Rota 2", "Rota 3",
                      "google-gemini-cloud", "google-gemini-api",
                      "prompt", "speech_metadata.style", "[short pause]", "<short pause>"):
            self.assertIn(marca, google)

    def test_cada_referencia_enxuta_com_regra_e_conferencia(self):
        regras = {
            "adaptador-elevenlabs.md": "consentimento documentado",
            "adaptador-google.md": "três rotas incompatíveis",
            "adaptador-muse.md": "apenas texto puro",
            "contrato-inventario.md": "`risco_sonoro`",
            "escuta.md": "Teste do distraído",
            "orientacao.md": "Atribuição antes da afirmação",
            "palavra-falavel.md": "Conversão por extenso",
            "prova.md": "Transcreva de volta contra o inventário",
            "respiracao.md": "uma ideia por fôlego",
        }
        for ref in REFS:
            txt = (ROOT / "references" / ref).read_text(encoding="utf-8")
            palavras = len(txt.split())
            self.assertIn(regras[ref], txt, ref)
            self.assertLess(palavras, 1600, ref)
            self.assertNotIn("Par contrário", txt, ref)
            self.assertRegex(txt, r"(?m)^## (?:\d+\. )?Conferência", ref)

    def test_gate_e_fronteira_uma_vez(self):
        self.assertEqual(SKILL.count("## Gate falado"), 1)
        self.assertIn("Na dúvida, mantenha", SKILL)
        self.assertIn("texto limpo", SKILL.lower())


class TestTriggers(unittest.TestCase):
    def test_dev_e_held_out_sem_duplicacao(self):
        dados = json.loads((ROOT / "tests" / "triggers.json").read_text(encoding="utf-8"))
        for grupo in ("dev", "held_out"):
            itens = dados[grupo]
            self.assertGreaterEqual(len(itens), 6, grupo)
            for item in itens:
                self.assertIn("consulta", item)
                self.assertIn("esperado", item)
                self.assertIn(item["esperado"], {
                    "spoken-writing", "human-writing",
                    "super-writing", "super-writing-video", "script-structure", "hook-writing",
                })
        dev_q = {i["consulta"] for i in dados["dev"]}
        held_q = {i["consulta"] for i in dados["held_out"]}
        self.assertFalse(dev_q & held_q)


if __name__ == "__main__":
    unittest.main()
