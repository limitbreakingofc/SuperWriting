"""Testes do verificador determinístico de prontidão falada."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from verificar_falado import duracao_faixa, verificar  # noqa: E402


def tipos(texto, **kw):
    return {a["tipo"]: a["severidade"] for a in verificar(texto, **kw)}


class TestVerificador(unittest.TestCase):
    def test_texto_limpo_sem_erro(self):
        texto = ("O evento bateu recorde de público. Segundo a organização, "
                 "foram mil duzentos e cinquenta inscritos.")
        erros = [a for a in verificar(texto) if a["severidade"] == "erro"]
        self.assertEqual(erros, [])

    def test_marcacao_vazada_e_erro(self):
        self.assertEqual(
            tipos("Texto. <break time='1s'/> Continua.")["marcacao-vazada"],
            "erro")
        self.assertEqual(
            tipos("Texto. [long pause] Continua.")["marcacao-vazada"], "erro")

    def test_numero_nao_expandido(self):
        t = tipos("Custa R$ 49,90 e caiu 0,5% às 21h.")
        self.assertEqual(t["numero-nao-expandido"], "erro")

    def test_referencia_visual_sem_tela(self):
        texto = "Clique aqui e veja o link abaixo."
        self.assertEqual(tipos(texto)["referencia-visual"], "aviso")
        self.assertEqual(
            tipos(texto, sem_tela=True)["referencia-visual"], "erro")

    def test_sigla_crua_avisa_mas_nasa_nao(self):
        self.assertIn("sigla-crua", tipos("O IBGE divulgou o índice."))
        self.assertNotIn("sigla-crua", tipos("A NASA confirmou o lançamento."))

    def test_frase_longa_alarme(self):
        texto = " ".join(["palavra"] * 40) + "."
        self.assertEqual(tipos(texto)["frase-longa"], "aviso")

    def test_tag_e_lista_vazadas(self):
        self.assertEqual(tipos("Texto. [laughs] Continua.")["marcacao-vazada"], "erro")
        self.assertEqual(tipos("- primeiro item\n- segundo item")["artefato-visual"], "erro")

    def test_caixa_alta_por_cota(self):
        self.assertIn("caixa-alta-cota", tipos("Isso NUNCA MAIS ACONTECE aqui."))

    def test_bloco_longo_avisa(self):
        bloco = " ".join(["A casa ficava no fim da rua estreita."] * 20)
        self.assertEqual(tipos(bloco)["bloco-longo"], "aviso")
        quebrado = bloco.replace(". ", ".\n\n", 10)
        self.assertNotIn("bloco-longo", tipos(quebrado))

    def test_duracao_e_faixa(self):
        curta, longa = duracao_faixa(" ".join(["palavra"] * 150))
        self.assertLess(curta, longa)
        self.assertEqual(duracao_faixa(""), (0, 0))


if __name__ == "__main__":
    unittest.main()
