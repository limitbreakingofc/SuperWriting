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
        for operacao in ("Corrigir trecho", "Diagnosticar", "Reescrever/resumir", "Criar"):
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
        self.assertIn("Subtração primeiro em reescrita e resumo", self.nucleo)
        self.assertIn("implicação plausível sem fonte", self.nucleo)
        self.assertIn("Faixa de palavras é limite, não meta", self.nucleo)
        self.assertIn("Fusão e subtração", self.nucleo)
        self.assertIn("conte frases e parágrafos contra a fonte", self.nucleo)

    def test_condicao_ressalva_e_disclaimer(self):
        self.assertIn("condição, exceção ou ressalva ficam junto do fato",
                      self.nucleo)
        self.assertIn("Força e escopo inalterados", self.nucleo)
        self.assertIn("disclaimer causal explícito só entra", self.nucleo)

    def test_precisao_pt_segunda_pessoa_e_quebra_ancorada(self):
        # Ajuste do diagnóstico: clareza/voz em precisao PT sem afrouxar
        # a trava factual; quebra só ancorada e sem mudar escopo.
        self.assertIn("trava de fato dura", self.nucleo)
        self.assertIn("prefira 2ª pessoa direta", self.nucleo)
        self.assertIn("leitor é destinatário ou ator", self.nucleo)
        self.assertIn("relatório sobre terceiros e norma impessoal",
                      self.nucleo)
        self.assertIn("frase vizinha ancorada", self.nucleo)
        self.assertIn("sem pronome ambíguo", self.nucleo)
        self.assertRegex(
            self.nucleo,
            r"quando o escopo não muda nem alarga[.;] [Ss]e mudar, funda")
        self.assertIn("Só aumente essas contagens com ganho concreto",
                      self.nucleo)

    def test_primeira_frase_e_grau_no_inventario(self):
        self.assertIn("primeira frase nomeia a decisão, o risco, a data "
                      "ou o valor decisivos", self.nucleo)
        self.assertIn("título não substitui a conclusão", self.nucleo)
        self.assertIn("Em qualquer idioma", self.nucleo)
        self.assertIn("quantidade, intensidade, abrangência e prazo", self.nucleo)

    def test_mecanismos_sem_importar_o_que_nao_pode(self):
        self.assertIn("ordem, a posição relativa", self.nucleo)
        self.assertIn("intenção, compromisso, tentativa e resultado", self.nucleo)
        self.assertIn("conclusão do autor mandam", self.nucleo)
        self.assertIn("humanização é da `human-writing`", self.nucleo)
        self.assertIn("amostra autorizada sobrepõe o padrão", self.nucleo)
        self.assertIn("Amostra sobrepõe o padrão", self.voice)
        self.assertIn("Delta do leitor", self.copy)
        self.assertIn("ficha de fragmentos", self.copy)
        # Não importar: lista banida como regra, proibição absoluta de
        # travessão, acrescentar fato ausente.

    def test_voz_clareza_reconstrucao_sem_comprar_voz(self):
        # Reteste 2: fato ganhava, voz/clareza perdiam porque a subtração
        # mantinha o esqueleto burocrático da fonte e o resumo repetia
        # conclusão genérica antes do detalhe.
        self.assertIn("sem manter o esqueleto burocrático da fonte",
                      self.nucleo)
        self.assertIn("ator nomeado, verbo forte e fato", self.nucleo)
        self.assertIn("voz nasce desse arranjo", self.nucleo)
        self.assertIn("não de benefício, intimidade ou informalidade",
                      self.nucleo)
        self.assertIn("Conclusão primeiro é número e risco concretos",
                      self.nucleo)
        self.assertIn("sequência uniforme de frases médias achata voz",
                      self.nucleo)
        self.assertIn("sujeito humano e verbo cedo", self.nucleo)
        self.assertIn("sem inventar ator", self.nucleo)


if __name__ == "__main__":
    unittest.main()
