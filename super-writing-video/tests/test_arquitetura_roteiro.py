import pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]

class TestArquiteturaRoteiro(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.roteiro = (ROOT / "references/roteiro.md").read_text(encoding="utf-8")
        cls.nucleo = (ROOT / "SKILL.md").read_text(encoding="utf-8")

    def test_arquitetura_padrao_completa(self):
        for trecho in ("Ideia e lente", "contexto que situa e conflito que move",
                       "Fixação", "aposta, pergunta, pagamento e *rehook*",
                       '"mas"', '"portanto"', "Travas", "Fechamento",
                       "Esqueleto mínimo"):
            self.assertIn(trecho, self.roteiro)

    def test_dispensa_sem_forcar_conflito(self):
        self.assertIn("declara a dispensa no esqueleto, sem forçar conflito", self.roteiro)
        self.assertIn("sem vilão inventado", self.roteiro)

    def test_trava_nao_cria_fato(self):
        self.assertIn("Trava não cria fato", self.roteiro)
        self.assertIn("perda só a real", self.roteiro)

    def test_nucleo_manda_arquitetura(self):
        self.assertIn("Arquitetura de roteiro", self.nucleo)
        self.assertIn("declara a dispensa no esqueleto", self.nucleo)

if __name__ == "__main__":
    unittest.main()
