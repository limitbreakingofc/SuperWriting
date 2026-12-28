"""Conforto neurocognitivo de leitura e fala, sem pseudociência."""
import pathlib, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
VIDEO = ROOT.parent / "super-writing-video"


def ler(base, rel):
    return (base / rel).read_text(encoding="utf-8")


class TestNeuroConforto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nucleo = ler(ROOT, "SKILL.md")
        cls.psy = ler(ROOT, "references/psychology.md")
        cls.spoken = ler(ROOT, "references/spoken.md")
        cls.video = ler(VIDEO, "SKILL.md")
        cls.roteiro = ler(VIDEO, "references/roteiro.md")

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
        self.assertIn("Dopamina não é botão", self.psy)
        self.assertIn("nenhum princípio acima autoriza pseudociência",
                      self.psy)
        self.assertIn("não garante clique, venda, retenção nem conforto",
                      self.psy)
        for proibido in ("ativa o cérebro do leitor",
                         "frequência que persuade o cérebro",
                         "garante conforto"):
            self.assertNotIn(proibido, self.psy)

    def test_fala_prosodia_e_velocidade_sem_numero_universal(self):
        self.assertIn("fronteira no lugar errado induz a leitura errada",
                      self.spoken)
        self.assertIn("não há palavras-por-minuto universal", self.spoken)
        self.assertIn("corte texto antes de correr", self.spoken)
        self.assertIn("primeira escuta", self.psy)

    def test_nucleo_e_video_aplicam_conforto(self):
        self.assertIn("a carga deve ser só do assunto", self.nucleo)
        self.assertIn("forma previsível, conteúdo pode surpreender",
                      self.nucleo)
        self.assertLessEqual(round(len(self.nucleo) / 3.8), 5000)
        self.assertIn("Conforto de quem ouve", self.video)
        self.assertIn("nunca se corre para caber no tempo", self.video)
        self.assertIn("fronteira de pausa onde a sintaxe vira",
                      self.roteiro)


if __name__ == "__main__":
    unittest.main()


class TestNeuroAprofundado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.psy = ler(ROOT, "references/psychology.md")
        cls.spoken = ler(ROOT, "references/spoken.md")
        cls.visual = ler(ROOT, "references/visual.md")
        cls.roteiro = ler(VIDEO, "references/roteiro.md")

    def test_leitura_aprofundada(self):
        for marca in ("Bloco não é palavra", "surprisal",
                      "ordem dado antes do novo",
                      "lacuna de informação específica com bordas",
                      "Querer continuar não é gostar",
                      "emoção que seleciona", "não é selo de verdade",
                      "ocitocina da história"):
            self.assertIn(marca, self.psy)

    def test_fala_aprofundada(self):
        for marca in ("fronteira é pacote, não silêncio isolado",
                      "Um acento principal por bloco",
                      "Variação melódica média", "Proteja o meio",
                      "Velocidade pela densidade",
                      "Clareza é articulação antes de lentidão"):
            self.assertIn(marca, self.spoken)
        self.assertIn("palavra-chave ou número", self.roteiro)

    def test_visual_sem_mito(self):
        self.assertIn("Tamanho manda", self.visual)
        self.assertIn("serifa ou sem serifa não decide velocidade",
                      self.visual)
