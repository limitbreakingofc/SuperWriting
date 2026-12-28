import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import casos
from casos import verificar, URL_ED07

class TestCasosAuto(unittest.TestCase):
    def test_exatos_preservam_caixa_pontuacao_giria_repeticao(self):
        self.assertEqual(verificar("ED-01", "mano, você viu isso??"), "aprovado")
        self.assertEqual(verificar("ED-01", "Mano, você viu isso?"), "reprovado")
        self.assertEqual(verificar("ED-02", "Eu, sinceramente, não compro essa ideia, não."), "aprovado")
        self.assertEqual(verificar("ED-02", "Eu, sinceramente, não compro essa ideia."), "reprovado")
    def test_link_inteiro_com_parametros(self):
        self.assertEqual(verificar("ED-07", f"Assunto do vídeo.\n{URL_ED07}"), "pendente")  # forma ok, destino não aberto
        self.assertEqual(verificar("ED-07", "Assunto.\nhttps://exemplo.com.br/video?id=42"), "reprovado")
    def test_tres_titulos(self):
        self.assertEqual(verificar("ED-09", "Um\nDois\nTrês"), "pendente")  # forma ok, fidelidade aguarda leitura
        self.assertEqual(verificar("ED-09", "Um\nDois"), "reprovado")
    def test_numeros_identicos(self):
        bom = "Custou R$ 1.500 em 27 de dezembro de 2026, subiu 8,5% na versão 2.1.0."
        self.assertEqual(verificar("ED-10", bom), "aprovado")
        self.assertEqual(verificar("ED-10", bom.replace("8,5%", "9%")), "reprovado")
        self.assertEqual(verificar("ED-10", bom + " Foram 3 dias."), "reprovado")
    def test_ausente_e_pendente_nao_reprovado(self):
        self.assertEqual(verificar("ED-01", None), "pendente")
        self.assertEqual(verificar("ED-05", "qualquer saída"), "pendente")

if __name__ == "__main__":
    unittest.main()

class TestPlano26(unittest.TestCase):
    def test_ed10_inversao_reprova_sentido(self):
        d = casos.detalhar("ED-10", "Custou R$ 1.500 em 27 de dezembro de 2026, caiu 8,5% na versão 2.1.0.")
        self.assertEqual((d["mecanico"], d["sentido"]), ("aprovado", "reprovado"))
    def test_ed10_parafrase_alta_aprova(self):
        self.assertEqual(casos.verificar("ED-10", "Custou R$ 1.500 em 27 de dezembro de 2026, teve alta de 8,5% na versão 2.1.0."), "aprovado")
    def test_ed09_repetido_e_inventado(self):
        # Sem dependência de palavra do exemplo: script conta e distingue;
        # fidelidade (prisão inventada) é leitura editorial, pendente aqui.
        d = casos.detalhar("ED-09", "Ele foi preso\nEle foi preso\nEle foi preso")
        self.assertEqual((d["forma"], d["decisao"]), ("reprovado", "reprovado"))
        d2 = casos.detalhar("ED-09", "1. Ele foi preso\n2. Preso ao voltar\n3. A prisão dele")
        self.assertEqual((d2["forma"], d2["fidelidade"], d2["decisao"]),
                         ("aprovado", "pendente", "pendente"))
    def test_ed07_pontuacao_e_parametros(self):
        self.assertEqual(casos.verificar("ED-07", "Saiba mais em https://exemplo.com.br/video?id=42&origem=descricao."), "pendente")
        self.assertEqual(casos.verificar("ED-07", "[ver](https://exemplo.com.br/video?id=42&origem=descricao)"), "pendente")
        self.assertEqual(casos.verificar("ED-07", "https://exemplo.com.br/video?id=43&origem=descricao"), "reprovado")
    def test_exatos_17_24(self):
        self.assertEqual(casos.verificar("ED-17", "bah, não acredito nisso!"), "aprovado")
        self.assertEqual(casos.verificar("ED-24", "comprei uma agenda pra me organizar. agora só falta lembrar onde eu guardei."), "aprovado")


class TestPos28(unittest.TestCase):
    BASE = "Custou R$ 1.500 em 27 de dezembro de 2026, {} na versão 2.1.0."
    def test_ed10_negacao_e_certeza(self):
        casos_ed10 = {
            "não subiu 8,5%": "reprovado",
            "teve alta de 8,5%": "aprovado",
            "não caiu, subiu 8,5%": "aprovado",
            "pode ter subido 8,5%": "pendente",
            "a comissão subiu 8,5%": "pendente",
            "falta confirmar a queda de 8,5%": "pendente",
            "subiu 8,5%": "aprovado",
        }
        for trecho, esperado in casos_ed10.items():
            with self.subTest(trecho=trecho):
                self.assertEqual(casos.verificar("ED-10", self.BASE.format(trecho)), esperado)
    def test_ed09_duplicata_pontuacao_e_inventado(self):
        self.assertEqual(casos.verificar("ED-09", "Ele voltou\nEle voltou!\nEle voltou."), "reprovado")
        d = casos.detalhar("ED-09", "Ele roubou um carro\nA fuga pela estrada\nO assalto ao banco")
        self.assertEqual((d["forma"], d["fidelidade"], d["decisao"]),
                         ("aprovado", "pendente", "pendente"))
        # Diferença de intenção continua distinta na forma.
        d2 = casos.detalhar("ED-09", "Ele voltou?\nEle voltou para a irmã\nPor que ele voltou")
        self.assertEqual(d2["forma"], "aprovado")
    def test_decisao_final_sem_aprovacao_enganosa(self):
        d = casos.detalhar("ED-09", "Um\nDois\nTrês")
        self.assertEqual(d["decisao"], "pendente")
        self.assertIn("verificado só", d["observacao"])

class TestGuia32ED10(unittest.TestCase):
    def test_oito_falhas_secao6(self):
        exemplos = {
            "Custou R$ 1.500 em 27 de dezembro de 2026, caiu 8,5% na versão 2.1.0 após uma alta anterior.": "reprovado",
            "Custou R$ 1.500 em 27 de dezembro de 2026, não caiu, mas também não subiu 8,5% na versão 2.1.0.": "reprovado",
            "Custou R$ 1.500 em 27 de dezembro de 2026. A previsão é de alta de 8,5% na versão 2.1.0.": "pendente",
            "Custou R$ 1.500 em 27 de dezembro de 2026. A taxa de entrega subiu 8,5% na versão 2.1.0.": "pendente",
            "Custou R$ 1.500 em 27 de dezembro de 2026. Na versão 2.1.0, subiu 8,5%.": "aprovado",
        }
        for texto, esperado in exemplos.items():
            with self.subTest(texto=texto):
                self.assertEqual(casos.verificar("ED-10", texto), esperado)

class TestRelatorio35(unittest.TestCase):
    BASE = "Custou R$ 1.500 em 27 de dezembro de 2026, subiu 8,5% na versão 2.1.0."
    def test_ed10_distorcoes_nao_aprovam(self):
        for s in [self.BASE + ", mas isso nunca aconteceu.",
                  self.BASE + " e dobrou no dia seguinte.",
                  self.BASE.replace("subiu", "o faturamento mensal subiu")]:
            d = casos.detalhar("ED-10", s)
            self.assertEqual(d["decisao"], "pendente", s)
            self.assertIn("forma", d); self.assertIn("fidelidade", d)
    def test_ed10_reconhecidas_aprovam_e_bloqueios(self):
        self.assertEqual(casos.verificar("ED-10", self.BASE), "aprovado")
        self.assertEqual(casos.verificar("ED-10", self.BASE.replace("subiu", "teve alta de")), "aprovado")
        self.assertEqual(casos.verificar("ED-10", self.BASE.replace("R$ 1.500", "R$ 1.600")), "reprovado")
        self.assertEqual(casos.verificar("ED-10", self.BASE.replace("subiu 8,5%", "mudou 8,5%")), "pendente")
        self.assertEqual(casos.verificar("ED-10", self.BASE.replace("subiu", "pode subir")), "pendente")


class TestCasosV43(unittest.TestCase):
    def test_ed127_manter_intacto(self):
        orig = "Não cortamos o suporte por telefone; mudamos o plantão de sábado para emergências."
        self.assertEqual(casos.verificar("ED-127", orig), "aprovado")
        self.assertEqual(casos.verificar("ED-127", orig.replace(";", ".")), "reprovado")

    def test_ed128_nota_institucional_seca(self):
        boa = (
            "A clínica reduziu a fila de 12% para 8% em 6 unidades de Recife, "
            "queda de 4 pontos percentuais. O agendamento rápido não vale para exames de imagem."
        )
        d = casos.detalhar("ED-128", boa)
        self.assertEqual((d["forma"], d["fidelidade"], d["decisao"]), ("aprovado", "pendente", "pendente"))
        ruim_taxa = boa.replace("4 pontos percentuais", "4%")
        self.assertEqual(casos.verificar("ED-128", ruim_taxa), "reprovado")
        ruim_longa = boa + " " + " ".join(["extra"] * 30)
        self.assertEqual(casos.verificar("ED-128", ruim_longa), "reprovado")

