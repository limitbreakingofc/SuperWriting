import pathlib,re,subprocess,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; SKILL=(ROOT/"SKILL.md").read_text(encoding="utf-8")
class T(unittest.TestCase):
 def test_nome_e_fronteira(self):
  self.assertIn("name: script-structure",SKILL)
  for i in ("hook-writing","human-writing","spoken-writing","super-writing-video"): self.assertIn(i,SKILL)
 def test_refs(self):
  refs=sorted(p.name for p in (ROOT/"references").glob("*.md"))
  self.assertEqual(refs,["conferencia.md","contrato-nucleo.md","esqueleto-ciclos.md","imagem-fechamento.md"])
  for r in refs:
   t=(ROOT/"references"/r).read_text(encoding="utf-8")
   self.assertNotRegex(t, r"(?im)^#+\s+(?:Par contrário|Exemplo)")
   self.assertIn("## Conferência",t)
   self.assertLess(len(t.split()),1200)
 def test_verificador(self):
  with tempfile.NamedTemporaryFile("w",suffix=".md",delete=False,encoding="utf-8") as f: f.write("Promessa [P1]: x\n"); nome=f.name
  r=subprocess.run([sys.executable,str(ROOT/"scripts/verificar_estrutura.py"),nome],capture_output=True,text=True)
  self.assertEqual(r.returncode,1)
if __name__=="__main__": unittest.main()
