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
    def test_voz_opcional_desligada_por_padrao_com_avisos(self):
        # Manual é o padrão; voz é opt-in por sessão, nunca herdada.
        self.assertIn("advance:'manual'", HTML)
        self.assertIn("if(state.advance==='voice')state.advance='manual'", HTML)
        self.assertIn('value="voice"', HTML)
        for aviso in ["nunca é o padrão", "pode enviar o áudio para a nuvem",
                      "exige HTTPS ou localhost", "pode falhar ou nem existir em alguns navegadores",
                      "volta ao avanço manual"]:
            self.assertIn(aviso, HTML)
        # Degrada sem travar: sem suporte ou sem contexto seguro vira manual.
        self.assertIn("SpeechRecognition||window.webkitSpeechRecognition", HTML)
        self.assertIn("isSecureContext", HTML)
        self.assertIn("function degradarVoz", HTML)
    @unittest.skipUnless(shutil.which("node"), "node indisponível")
    def test_blocos_vazios_permitidos_apenas_em_rascunhos(self):
        self.assertNotIn("exemplo", HTML.lower())
        script = re.search(r"<script>(.*?)\nconst chaveProjeto", HTML, re.S).group(1)
        casos = """
const vazio={...PROJECT,blocks:DEFAULT_BLOCKS};
if(validarRoteiro(vazio).ok||!validarRoteiro(vazio,true).ok)throw Error('rascunho inicial');
const novo=novoBloco(2);
if(novo.lines.length||novo.scene)throw Error('novo bloco preenchido');
vazio.blocks[0].lines=['Fala'];
if(!validarRoteiro(vazio).ok)throw Error('roteiro preenchido');
vazio.blocks.push(novo);
if(validarRoteiro(vazio).ok||!validarRoteiro(vazio,true).ok)throw Error('rascunho incompleto');
"""
        r = subprocess.run(["node", "-e", script + casos], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
    @unittest.skipUnless(shutil.which("node"), "node indisponível")
    def test_casa_fim_do_bloco(self):
        fn = re.search(r"// voz:inicio.*?// voz:fim", HTML, re.S).group(0)
        casos = """
const atual=['Ele abriu a porta devagar','e viu a sala vazia.'];
const proximo=['Ninguém tinha voltado ainda.'];
const casos=[
 ['ele abriu a porta devagar e viu a sala vazia',true],   // fim completo, sem acento/pontuação
 ['viu a sala vazia',true],                                 // últimas palavras bastam
 ['ninguem tinha voltado',true],                            // lookahead: já começou o próximo
 ['ele abriu a porta',false],                               // meio do bloco não avança
 ['sala vazia',false],                                      // duas palavras comuns não bastam
 ['',false]];
for(const [ouvido,ok] of casos)
  if(casaFimDoBloco(ouvido,atual,proximo)!==ok)throw new Error(ouvido+' -> esperado '+ok);
console.log('ok')"""
        r = subprocess.run(["node", "-e", fn + casos], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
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
