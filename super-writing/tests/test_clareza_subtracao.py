"""Correções de clareza por subtração (diagnóstico do teste 4.6).

Cobre rota EN, condição com_amostra, exclusividade PT-BR x EN,
grau/alcance no inventário e no diff, contagem de frases/parágrafos
contra a fonte e presença das regras no núcleo e nos módulos.
"""
import copy, pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze, route, validate_graph


def ler(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class TestRotaEnEAmostra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.grafo = route.carregar()

    def test_humanizar_en_sem_ptbr_abre_modulo_en(self):
        r = route.resolver(self.grafo, ["humanizar"], ["texto_en"])
        self.assertEqual(r["modulos"], ["humanization", "humanization-en"])

    def test_humanizar_ptbr_nao_abre_modulo_en(self):
        r = route.resolver(self.grafo, ["humanizar"], ["texto_ptbr"])
        self.assertEqual(r["modulos"], ["humanization", "humanization-ptbr"])

    def test_com_amostra_abre_voice_na_rota_humanizar(self):
        r = route.resolver(self.grafo, ["humanizar"], ["com_amostra"])
        self.assertEqual(r["modulos"], ["humanization", "voice"])
        r_en = route.resolver(self.grafo, ["humanizar"],
                              ["texto_en", "com_amostra"])
        self.assertEqual(r_en["modulos"],
                         ["humanization", "humanization-en", "voice"])

    def test_ptbr_e_en_juntos_reprovam(self):
        with self.assertRaises(ValueError):
            route.resolver(self.grafo, ["humanizar"],
                           ["texto_ptbr", "texto_en"])

    def test_exclusiva_desconhecida_reprova_no_validador(self):
        g = copy.deepcopy(self.grafo)
        g["condicoes_exclusivas"] = [["texto_ptbr", "inventada"]]
        erros = validate_graph.validar(g)
        self.assertTrue(any("exclusiva desconhecida" in e for e in erros),
                        erros)

    def test_equivalentes_en_fora_do_modulo_ptbr(self):
        ptbr = ler("references/humanization-ptbr.md")
        for termo in ("delve", "tapestry", "not just X"):
            self.assertNotIn(termo, ptbr)
        en = ler("references/humanization-en.md")
        for termo in ("delve", "tapestry", "not just X"):
            self.assertIn(termo, en)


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
        cls.hum = ler("references/humanization.md")
        cls.en = ler("references/humanization-en.md")
        cls.ptbr = ler("references/humanization-ptbr.md")
        cls.voice = ler("references/voice.md")
        cls.copy = ler("references/copywriting.md")

    def test_nucleo_dentro_do_teto_e_versao_nao_publicada(self):
        self.assertLessEqual(round(len(self.nucleo) / 3.8), 5000)
        self.assertIn('version: "4.11"', self.nucleo)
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
        self.assertIn("uma ideia por vez com condição", self.ptbr)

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
        self.assertIn("quando o escopo não muda nem alarga; se mudar, funda",
                      self.nucleo)
        self.assertIn("quebra ancorada de exceção ou 2ª pessoa direta",
                      self.nucleo)
        self.assertIn("2ª pessoa direta valem quando o escopo não muda",
                      self.hum)
        self.assertIn("você pode remarcar", self.ptbr)
        self.assertIn("quebra só ancorada, sem mudar escopo", self.ptbr)

    def test_primeira_frase_e_grau_no_inventario(self):
        self.assertIn("primeira frase nomeia a decisão, o risco, a data "
                      "ou o valor decisivos", self.nucleo)
        self.assertIn("título não substitui a conclusão", self.nucleo)
        self.assertIn("cortar advérbio de grau é perder fato", self.nucleo)
        for termo in ("fluently", "up to", "maximum", "full", "within"):
            self.assertIn(termo, self.nucleo)

    def test_mecanismos_sem_importar_o_que_nao_pode(self):
        self.assertIn("ranking por empate ou simultaneidade", self.nucleo)
        self.assertIn("plano por promessa ou tentativa por resultado",
                      self.nucleo)
        self.assertIn("conclusão do autor mandam", self.nucleo)
        self.assertIn("dois problemas independentes", self.nucleo)
        self.assertIn("amostra autorizada sobrepõe o padrão", self.nucleo)
        self.assertIn("Amostra sobrepõe o padrão", self.voice)
        self.assertIn("Delta do leitor", self.copy)
        self.assertIn("ficha de fragmentos", self.copy)
        self.assertIn("colapsam numa só", self.hum)
        self.assertIn("Restaure o que a simplificação derrubou", self.hum)
        # Não importar: lista banida como regra, proibição absoluta de
        # travessão, acrescentar fato ausente.
        self.assertIn("nenhuma lista aqui é regra de palavra banida", self.en)
        self.assertIn("proibição absoluta não existe", self.en)
        self.assertIn("palavra isolada da lista não reprova", self.ptbr)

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
        self.assertIn("Reconstrua, não só subtraia", self.hum)
        self.assertIn("Voz não se compra com benefício", self.hum)
        self.assertIn("Ator, verbo e ritmo em PT", self.ptbr)
        self.assertIn("sem transformar aviso jurídico em tom de venda",
                      self.ptbr)
        self.assertIn("Esqueleto burocrático preservado", self.en)
        self.assertIn("benefício só da fonte", self.en)

    def test_cartoes_en_operacionais(self):
        for marca in ("Sinal:", "Teste:", "Transformação:", "Manter:"):
            self.assertGreaterEqual(self.en.count(marca), 5, marca)
        self.assertIn("subject to approval", self.en)
        self.assertIn("speaks Spanish fluently", self.en)
        self.assertIn("ficha de fragmentos", self.en)
        self.assertIn("we plan to ship", self.en)


if __name__ == "__main__":
    unittest.main()
