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
        for marca in ("Memória de trabalho", "Previsão e sintaxe",
                      "Sinalização", "Facilidade de leitura não comprova",
                      "Fala e prosódia", "do conhecido ao novo",
                      "sem obrigar a decifrar", "esforço que ajuda a raciocinar"):
            self.assertIn(marca, self.psy)
        self.assertIn("laboratório e de campo sugerem hipóteses", self.psy)

    def test_sem_pseudociencia_nem_garantia(self):
        self.assertIn("Não prometa descargas de dopamina", self.psy)
        self.assertIn("nem programe surpresas por intervalo fixo", self.psy)
        self.assertIn("Nenhuma técnica garante retenção", self.psy)
        for proibido in ("ativa o cérebro do leitor",
                         "frequência que persuade o cérebro",
                         "garante conforto"):
            self.assertNotIn(proibido, self.psy)

    def test_fala_prosodia_e_velocidade_sem_numero_universal(self):
        self.assertIn("A pausa pode alterar o sentido",
                      self.psy)
        self.assertIn("Não há um ritmo universal de palavras por minuto", self.spoken)
        self.assertIn("nunca acelere a voz", self.spoken)

    def test_nucleo_e_video_aplicam_conforto(self):
        self.assertIn("Aproxime sujeito e verbo", self.nucleo)
        self.assertIn("Entregue uma descoberta cedo",
                      self.nucleo)
        self.assertLessEqual(round(len(self.nucleo) / 3.8), 5000)
        self.assertIn("spoken-writing", self.video)
        self.assertIn("palavra-chave ou número", self.roteiro)


class TestNeuroAprofundado(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.psy = ler(ROOT, "references/psychology.md")
        cls.spoken = ler(SPOKEN, "references/respiracao.md") + ler(SPOKEN, "references/palavra-falavel.md")
        cls.roteiro = ler(VIDEO.parent / "script-structure", "references/imagem-fechamento.md")

    def test_leitura_aprofundada(self):
        for marca in ("bloco de sentido pode ter muitas palavras",
                      "do conhecido ao novo", "qual pergunta concreta",
                      "Dê uma pista", "Mostre a resposta", "o que ouviu uma única vez",
                      "detalhe emotivo que desvia", "Só quantifique ganhos medidos",
                      "intenção de compartilhar não equivale"):
            self.assertIn(marca, self.psy)

    def test_fala_aprofundada(self):
        for marca in ("uma ideia por fôlego",
                      "uma ênfase principal por grupo",
                      "A velocidade acompanha a densidade",
                      "Mantenha o grau de certeza da fonte"):
            self.assertIn(marca, self.spoken)
        self.assertIn("palavra-chave ou número", self.roteiro)


if __name__ == "__main__":
    unittest.main()
