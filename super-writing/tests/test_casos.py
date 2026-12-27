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
        self.assertEqual(verificar("ED-07", f"Assunto do vídeo.\n{URL_ED07}"), "aprovado")
        self.assertEqual(verificar("ED-07", "Assunto.\nhttps://exemplo.com.br/video?id=42"), "reprovado")
    def test_tres_titulos(self):
        self.assertEqual(verificar("ED-09", "Um\nDois\nTrês"), "aprovado")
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
        d = casos.detalhar("ED-09", "Ele foi preso\nEle foi preso\nEle foi preso")
        self.assertEqual((d["mecanico"], d["sentido"]), ("reprovado", "reprovado"))
        d2 = casos.detalhar("ED-09", "1. Ele foi preso\n2. Preso ao voltar\n3. A prisão dele")
        self.assertEqual((d2["mecanico"], d2["sentido"]), ("aprovado", "reprovado"))
    def test_ed07_pontuacao_e_parametros(self):
        self.assertEqual(casos.verificar("ED-07", "Saiba mais em https://exemplo.com.br/video?id=42&origem=descricao."), "aprovado")
        self.assertEqual(casos.verificar("ED-07", "[ver](https://exemplo.com.br/video?id=42&origem=descricao)"), "aprovado")
        self.assertEqual(casos.verificar("ED-07", "https://exemplo.com.br/video?id=43&origem=descricao"), "reprovado")
    def test_exatos_17_24(self):
        self.assertEqual(casos.verificar("ED-17", "bah, não acredito nisso!"), "aprovado")
        self.assertEqual(casos.verificar("ED-24", "comprei uma agenda pra me organizar. agora só falta lembrar onde eu guardei."), "aprovado")
