import json, pathlib, re, unittest

REPO = pathlib.Path(__file__).resolve().parents[2]
TRIGGERS = pathlib.Path(__file__).resolve().parent / "triggers.json"

def _frontmatter(path):
    txt = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", txt, re.S)
    assert m, f"{path} sem frontmatter"
    data = {}
    for linha in m.group(1).splitlines():
        if re.match(r"^[a-zA-Z0-9_-]+:", linha):
            k, _, v = linha.partition(":")
            data[k.strip()] = v.strip().strip('"').strip("'")
    return data, txt

class TestTriggersAndSpec(unittest.TestCase):
    def test_ambas_skills_seguem_spec_e_fronteira_negativa(self):
        for pasta in ("super-writing", "super-writing-video"):
            skill_path = REPO / pasta / "SKILL.md"
            self.assertTrue(skill_path.exists(), str(skill_path))
            fm, txt = _frontmatter(skill_path)
            self.assertEqual(fm["name"], pasta)
            self.assertLessEqual(len(fm["description"]), 1024)
            self.assertIn("does not cover", fm["description"].lower(),
                          f"{pasta}: description precisa declarar fronteira negativa")
            self.assertLessEqual(len(txt.splitlines()), 500)
            self.assertLessEqual(len(txt) / 3.8, 5000)

    def test_dataset_triggers_valido_e_balanceado(self):
        data = json.loads(TRIGGERS.read_text(encoding="utf-8"))
        casos = data["cases"]
        esperados = {c["expected_skill"] for c in casos}
        self.assertEqual(esperados, {"super-writing", "super-writing-video", "human-writing", "both", "none"})
        ids = [c["id"] for c in casos]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(sum(1 for c in casos if c["expected_skill"] == "none"), 5)
        self.assertGreaterEqual(sum(1 for c in casos if c["expected_skill"] == "super-writing"), 5)
        self.assertGreaterEqual(sum(1 for c in casos if c["expected_skill"] == "super-writing-video"), 5)

if __name__ == "__main__":
    unittest.main()
