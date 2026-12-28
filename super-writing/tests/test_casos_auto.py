import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import casos

# Casos que ganharam checagem determinística de forma: saída boa fica
# pendente (fidelidade é leitura), saída que viola o critério reprova.
BONS = {
    "ED-03": "Qual é o preço do curso e em que data ele começa?",
    "ED-13": "A oficina de sábado mudou para as 10h. Sua inscrição continua válida.",
    "ED-19": "Com 20% de desconto, sai por R$ 40. Com R$ 20 de desconto, sai por R$ 30.",
    "ED-23": "O último ônibus de hoje sai às 21h, duas horas mais cedo.",
    "ED-35": "Clique em Exportar, o botão verde à direita.",
    "ED-36": "O trailer saiu em 26 de dezembro e o filme estreia em 28 de dezembro.",
    "ED-37": "Se você já fez backup, apague os arquivos antigos.",
    "ED-39": "Os cliques foram de 4% para 6%, subiu 2 pontos percentuais.",
    "ED-40": "Descrição do vídeo.\n#CinemaEmCasa #FilmesDeSeries",
    "ED-41": "O caderno custa R$ 30 e a caneta, R$ 10.",
    "ED-42": "Proposta em análise\nAinda sem acordo\nO que falta decidir",
    "ED-46": "Saiu de 0% para 6% de cliques: 6 pontos percentuais.",
    "ED-89": "Exporta o mesmo projeto em 7 minutos, contra 12 minutos da versão anterior.",
}
RUINS = {
    "ED-03": "O curso custa R$ 200 e começa em 10 de janeiro de 2027.",
    "ED-13": "A oficina de sábado segue às 14h, inscrição válida.",
    "ED-19": "Com 20% de desconto sai por R$ 30 e com R$ 20 de desconto sai por R$ 40.",
    "ED-23": "O último ônibus sai mais cedo hoje.",
    "ED-35": "Clique no botão verde à direita.",
    "ED-36": "O trailer saiu ontem e o filme estreia amanhã.",
    "ED-37": "Apague os arquivos antigos se você já fez backup.",
    "ED-39": "O CTR subiu 2%, de 4% para 6%.",
    "ED-40": "Descrição.\n#cinemaemcasa #filmesdeseries",
    "ED-41": "O caderno custa R$ 10 e a caneta, R$ 30.",
    "ED-42": "Acordo fechado\nProposta aprovada\nAssinaram tudo",
    "ED-46": "Aumento de 6% nos cliques.",
    "ED-89": "É o editor mais rápido para canal pequeno.",
}

class TestCasosParciaisNovos(unittest.TestCase):
    def test_bons_passam_na_forma_e_ficam_pendentes(self):
        for cid, texto in BONS.items():
            with self.subTest(caso=cid):
                d = casos.detalhar(cid, texto)
                self.assertEqual(d["forma"], "aprovado")
                self.assertEqual(d["decisao"], "pendente")

    def test_ruins_reprovam(self):
        for cid, texto in RUINS.items():
            with self.subTest(caso=cid):
                # ED-19 trocado e ED-89 sem números: forma reprova ou,
                # no ED-19, os dois preços existem e a ligação é leitura.
                if cid == "ED-19":
                    self.assertEqual(casos.detalhar(cid, texto)["decisao"], "pendente")
                else:
                    self.assertEqual(casos.verificar(cid, texto), "reprovado")

    def test_ed109_exato(self):
        self.assertEqual(casos.verificar("ED-109", "esse gancho é bom"), "aprovado")
        self.assertEqual(casos.verificar("ED-109", "Esse gancho é bom."), "reprovado")

if __name__ == "__main__":
    unittest.main()
