"""Conforto neurocognitivo de leitura e fala, sem pseudociência."""
import pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
VIDEO = ROOT.parent / "super-writing-video"
SPOKEN = ROOT.parent / "spoken-writing"


def ler(base, rel):
    return (base / rel).read_text(encoding="utf-8")


class TestNeuroConforto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nucleo = ler(ROOT, "SKILL.md")
        cls.psy = ler(ROOT, "references/psychology.md")
        cls.spoken = ler(SPOKEN, "references/respiracao.md") + ler(SPOKEN, "references/palavra-falavel.md")
        cls.video = ler(VIDEO, "SKILL.md")
        cls.roteiro = ler(VIDEO.parent / "script-structure", "references/imagem-fechamento.md")

    def test_principios_com_evidencia_e_limite(self):
        for marca in ("Memória de trabalho pequena (evidência forte)",
                      "Cérebro prevê", "Sintaxe incremental",
                      "Sinalização e estrutura (evidência moderada",
                      "Fluência e confiança", "Fala e prosódia",
                      "Previsível é a forma", "surpresa no conteúdo",
                      "fluência não é verdade",
                      "esforço é produtivo"):
            self.assertIn(marca, self.psy)
        self.assertIn("muito dela de laboratório", self.psy)
        self.assertIn("nunca como promessa", self.psy)

    def test_sem_pseudociencia_nem_garantia(self):
        self.assertIn("Evite atribuir efeitos automáticos", self.psy)
        self.assertIn("Nenhum princípio acima autoriza pseudociência",
                      self.psy)
        self.assertIn("não garante clique, venda, retenção nem conforto",
                      self.psy)
        for proibido in ("ativa o cérebro do leitor",
                         "frequência que persuade o cérebro",
                         "garante conforto"):
            self.assertNotIn(proibido, self.psy)

    def test_fala_prosodia_e_velocidade_sem_numero_universal(self):
        self.assertIn("fronteira no lugar errado induz a leitura errada",
                      self.psy)
        self.assertIn("não há palavras-por-minuto universal", self.spoken)
        self.assertIn("nunca acelera a voz", self.spoken)

    def test_nucleo_e_video_aplicam_conforto(self):
        self.assertIn("a carga deve ser só do assunto", self.nucleo)
        self.assertIn("forma previsível, conteúdo pode surpreender",
                      self.nucleo)
        self.assertLessEqual(round(len(self.nucleo) / 3.8), 5000)
        self.assertIn("spoken-writing", self.video)
        self.assertIn("palavra-chave ou número", self.roteiro)


if __name__ == "__main__":
    unittest.main()


class TestNeuroAprofundado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.psy = ler(ROOT, "references/psychology.md")
        cls.spoken = ler(SPOKEN, "references/respiracao.md") + ler(SPOKEN, "references/palavra-falavel.md")
        cls.roteiro = ler(VIDEO.parent / "script-structure", "references/imagem-fechamento.md")

    def test_leitura_aprofundada(self):
        for marca in ("Bloco não é palavra", "surprisal",
                      "ordem dado antes do novo",
                      "lacuna de informação específica com bordas",
                      "Querer continuar não é gostar",
                      "emoção que seleciona", "não é selo de verdade",
                      "Qualquer ganho quantificado exige medição"):
            self.assertIn(marca, self.psy)

    def test_fala_aprofundada(self):
        for marca in ("uma ideia por fôlego",
                      "uma ênfase principal por grupo",
                      "Velocidade segue a densidade",
                      "Firmeza do tamanho da evidência"):
            self.assertIn(marca, self.spoken)
        self.assertIn("palavra-chave ou número", self.roteiro)

