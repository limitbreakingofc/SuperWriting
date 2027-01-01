import pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; SKILL=(ROOT/"SKILL.md").read_text(encoding="utf-8")
class T(unittest.TestCase):
 def test_nome_e_fronteira(self):
  self.assertIn("name: hook-writing",SKILL)
  for i in ("script-structure","human-writing","spoken-writing","super-writing-video"): self.assertIn(i,SKILL)
 def test_refs(self):
  refs=sorted(p.name for p in (ROOT/"references").glob("*.md"))
  self.assertEqual(refs,["abertura.md","ciclo.md","diagnostico-dados.md","formatos.md"])
  for r in refs:
   t=(ROOT/"references"/r).read_text(encoding="utf-8")
   self.assertNotRegex(t, r"(?im)^#+\s+(?:Par contrário|Exemplo)")
   self.assertIn("## Conferência",t)
   self.assertLess(len(t.split()),1200)
 def test_script_existe(self): self.assertTrue((ROOT/"scripts/pontuar_gancho.py").exists())
if __name__=="__main__": unittest.main()
