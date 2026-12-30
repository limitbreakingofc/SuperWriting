"""Contrato da spoken-writing: dez peças, núcleo roteador, fronteira."""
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
        self.assertTrue(desc.startswith("Adapts already revised text"))
        self.assertNotIn("Use this skill", desc)
        for irma in ("human-writing", "super-writing",
                     "super-writing-video"):
            self.assertIn(irma, desc)

    def test_openai_yaml(self):
        txt = (ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn("$spoken-writing", txt)
        curta = re.search(r'short_description: "(.*)"', txt).group(1)
        self.assertLessEqual(len(curta), 64)


class TestPecas(unittest.TestCase):
    def test_referencias_existem_e_linkadas(self):
        refs = sorted(p.name for p in (ROOT / "references").glob("*.md"))
        self.assertEqual(refs, REFS)
        for ref in REFS:
            self.assertIn(f"references/{ref}", SKILL, ref)
        self.assertTrue((ROOT / "scripts" / "verificar_falado.py").exists())

    def test_sem_a_construir(self):
        self.assertNotIn("a construir", SKILL)
        self.assertNotIn("para revisão", SKILL)

    def test_cada_referencia_enxuta_com_exemplo_e_conferencia(self):
        for ref in REFS:
            txt = (ROOT / "references" / ref).read_text(encoding="utf-8")
            palavras = len(txt.split())
            self.assertGreater(palavras, 300, ref)
            self.assertLess(palavras, 1600, ref)
            self.assertIn("Par contrário", txt, ref)
            self.assertRegex(txt, r"(?m)^## (?:\d+\. )?Conferência", ref)

    def test_gate_e_fronteira_uma_vez(self):
        self.assertEqual(SKILL.count("## Gate falado"), 1)
        self.assertIn("Na dúvida, mantenha", SKILL)
        self.assertIn("texto limpo", SKILL.lower())


if __name__ == "__main__":
    unittest.main()
