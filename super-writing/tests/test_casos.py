import pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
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
