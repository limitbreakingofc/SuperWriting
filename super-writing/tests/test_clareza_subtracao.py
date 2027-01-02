"""Correções de clareza por subtração (diagnóstico do teste 4.6).

Cobre grau/alcance no inventário e no diff, contagem de frases/parágrafos
contra a fonte e presença das regras no núcleo. Humanização e seus
módulos saíram para a skill human-writing em 2026-12-29.
"""
import pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze, route, validate_graph


def ler(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class TestGrauAlcanceEContagem(unittest.TestCase):
    def test_inventario_inclui_grau_alcance_en_e_pt(self):
        inv = analyze.inventario_factual(
            "She speaks Spanish fluently and refunds up to the full "
            "amount within 30 days, até no máximo o valor integral.")
        grau = inv["grau_alcance"]
        for termo in ("fluently", "up to", "full", "within", "até",
                      "no máximo", "integral"):
            self.assertIn(termo, grau)

    def test_diff_lista_grau_perdido_sem_reprovar_trava(self):
        d = analyze.diff_preservacao(
            "She speaks Spanish fluently.",
            "She speaks Spanish.")
        self.assertEqual(d["perdidos"]["grau_alcance"]["fluently"], [1, 0])
        self.assertTrue(d["proxy"]["sem_alarme"])

    def test_diff_conta_frases_e_paragrafos_contra_fonte(self):
        fonte = "A oficina mudou para as 10h, e quem já se inscreveu continua inscrito."
        rascunho = ("A oficina mudou para as 10h.\n\n"
                    "Quem já se inscreveu continua inscrito.\n\n"
                    "A conferência continua manual.")
        d = analyze.diff_preservacao(fonte, rascunho)
        self.assertEqual(d["frases"], [1, 3])
        self.assertEqual(d["paragrafos"], [1, 3])


class TestRegrasNoNucleoEModulos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nucleo = ler("SKILL.md")
        cls.voice = ler("references/voice.md")
        cls.copy = ler("references/copywriting.md")

    def test_criterios_de_edicao_sem_modelos_preenchidos(self):
        for operacao in ("corrigir um trecho", "diagnosticar", "reescrever ou resumir", "criar"):
            self.assertIn(operacao, self.nucleo)
        self.assertIn("preservando caixa, espaços e pontuação", self.nucleo)
        self.assertIn("sem reescrever", self.nucleo)
        self.assertIn("se já resolve, devolva igual", self.nucleo)
        self.assertIn("pontos percentuais", self.nucleo)
        self.assertIn("variação relativa é indefinida", self.nucleo)
        self.assertNotIn("Pedido e fonte | Saída", self.nucleo)

    def test_nucleo_dentro_do_teto_e_versao(self):
        self.assertLessEqual(round(len(self.nucleo) / 3.8), 5000)
        self.assertRegex(self.nucleo, r'(?m)^  version: "\d+\.\d+(?:\.\d+)?"$')
        changelog = ler("CHANGELOG.md")
        self.assertIn("## 4.8", changelog)
        self.assertIn("## 4.10", changelog)

    def test_subtracao_primeiro_e_faixa_nao_e_meta(self):
        for trecho in ("Corte fórmulas de apresentação", "implicação plausível sem fonte",
                       "limite de extensão sem preencher espaço",
                       "frases e parágrafos contra a fonte", "Divida quando isso facilitar"):
            self.assertIn(trecho, self.nucleo)

    def test_condicao_ressalva_e_disclaimer(self):
        for trecho in ("condição, exceção ou ressalva junto do fato",
                       "se houver alegação de causa ou pedido de análise da evidência",
                       "Se o sentido mudar, reúna as partes"):
            self.assertIn(trecho, self.nucleo)

    def test_precisao_pt_segunda_pessoa_e_quebra_ancorada(self):
        for trecho in ("Conserve termos exatos", "Use a segunda pessoa só se",
                       "ele é destinatário ou agente e o gênero permite",
                       "relatório sobre terceiros ou de uma norma impessoal",
                       "frase vizinha precisa repetir a referência sem ambiguidade",
                       "Divida quando isso facilitar a leitura, a respiração ou a ênfase"):
            self.assertIn(trecho, self.nucleo)

    def test_primeira_frase_e_grau_no_inventario(self):
        for trecho in ("primeira frase dá a resposta", "destaque logo o público e o prazo",
                       "título não substitui a conclusão", "Em qualquer idioma",
                       "quantidade, intensidade, abrangência e prazo"):
            self.assertIn(trecho, self.nucleo)

    def test_mecanismos_sem_importar_o_que_nao_pode(self):
        for trecho in ("ordem, posição relativa", "intenção, compromisso, tentativa e resultado",
                       "posição do autor", "Todo texto passa por `human-writing`",
                       "amostra autorizada orienta ritmo"):
            self.assertIn(trecho, self.nucleo)
        self.assertIn("amostra autorizada vale mais", self.voice)
        self.assertIn("mostre uma situação reconhecível", self.copy)
        self.assertIn("preço, condições, prova e próximo passo", self.copy)
        self.assertIn("fragmentos que apenas acumulam ênfase", self.copy)

    def test_voz_clareza_reconstrucao_sem_comprar_voz(self):
        for trecho in ("Reconstrua a frase burocrática a partir da ação",
                       "Aproxime sujeito e verbo", "Se a fonte omite quem agiu",
                       "Não acrescente intimidade, opinião, promessa ou emoção",
                       "frases com a mesma batida", "Não enterre a data"):
            self.assertIn(trecho, self.nucleo)


if __name__ == "__main__":
    unittest.main()
