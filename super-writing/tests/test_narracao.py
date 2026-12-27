import pathlib, re, shutil, subprocess, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
HTML = (ROOT / "assets" / "narracao.html").read_text(encoding="utf-8")

class TestNarracao(unittest.TestCase):
    def test_chaves_por_projeto_e_prefs_separadas(self):
        self.assertIn("superwriting-narracao-projeto:", HTML)
        self.assertIn("superwriting-narracao-prefs", HTML)
        self.assertNotIn("localStorage.setItem('superwriting-narracao',", HTML)
        self.assertIn("oferecerRecuperacao", HTML)
    def test_exporta_identidade(self):
        self.assertIn("id:state.id,revision:state.revision,title:state.title", HTML)
    @unittest.skipUnless(shutil.which("node"), "node indisponível")
    def test_validar_roteiro_e_sintaxe(self):
        script = re.search(r"<script>(.*)</script>", HTML, re.S).group(1)
        # Só a função pura de validação, sem DOM.
        fn = re.search(r"(function validarRoteiro.*?)\nconst chaveProjeto", script, re.S).group(1)
        casos = """
const casos=[[{blocks:[{}]},false],[{blocks:[{lines:[1]}]},false],
 [{blocks:[{lines:['Ele voltou.']}]},true],[{blocks:[]},false],
 [{id:'a',revision:'1',blocks:[{scene:'Cena 1',cue:'1.1',lines:['Ele não voltou.']}]},true]];
for(const [d,ok] of casos){const v=validarRoteiro(d);if(Boolean(v.ok)!==ok)throw new Error(JSON.stringify(d)+' -> '+JSON.stringify(v))}
console.log('ok')"""
        r = subprocess.run(["node", "-e", fn + casos], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write(script); caminho = f.name
        r = subprocess.run(["node", "--check", caminho], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
if __name__ == "__main__":
    unittest.main()
