"""Fidelidade fina na humanização (teste de humanização 2026-12-28).

Diagnóstico: a subtração apagava avaliação e perspectiva da fonte,
distorcia a polaridade da posição, trocava registro formal por 2ª
pessoa e achatava o ritmo de copy; a reconstrução por rotina passava
do ponto. Correção: inventário inclui avaliação/grau/polaridade,
edição mínima eficaz como padrão, registro manda na pessoa gramatical
e batida de copy se preserva. Casos editoriais ED-130 a ED-134.
"""
import pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze


def ler(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


class TestInventarioAvaliacao(unittest.TestCase):
    def test_inventario_inclui_avaliacao_pt_e_en(self):
        inv = analyze.inventario_factual(
            "Desempenho robusto, com consistência e compromisso, um "
            "marco que deixa a equipe bem posicionada. A significant "
            "milestone and robust performance that paves the way.")
        aval = inv["avaliacao"]
        for termo in ("robusto", "consistência", "compromisso", "marco",
                      "bem posicionada", "significant", "milestone",
                      "robust", "paves the way"):
            self.assertIn(termo, aval)

    def test_diff_lista_avaliacao_perdida_sem_reprovar_trava(self):
        # Equivalente no mesmo grau é leitura: sai para conferência,
        # não como violação automática, igual ao grau/alcance.
        d = analyze.diff_preservacao(
            "O modelo teve desempenho robusto e consistência nas "
            "18 execuções, um marco para a equipe.",
            "O modelo foi consistente nas 18 execuções.")
        perdidos = d["perdidos"]["avaliacao"]
        self.assertEqual(perdidos["robusto"], [1, 0])
        self.assertEqual(perdidos["marco"], [1, 0])
        self.assertTrue(d["proxy"]["sem_alarme"])

    def test_avaliacao_preservada_nao_alarma(self):
        d = analyze.diff_preservacao(
            "Foi um marco, com desempenho robusto.",
            "Foi um marco, com desempenho robusto e consistente.")
        self.assertEqual(d["perdidos"]["avaliacao"], {})


class TestRegrasDeFidelidadeFina(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nucleo = ler("SKILL.md")
        cls.hum = ler("references/humanization.md")
        cls.ptbr = ler("references/humanization-ptbr.md")
        cls.en = ler("references/humanization-en.md")
        cls.copy = ler("references/copywriting.md")

    def test_edicao_minima_eficaz_e_o_padrao(self):
        self.assertIn("edição mínima eficaz", self.nucleo)
        self.assertIn("reconstrução forte só com sinal em conjunto",
                      self.nucleo)
        self.assertIn("edição mínima eficaz", self.hum)
        self.assertIn("manter literal o que funciona", self.hum)
        self.assertIn("edição mínima eficaz como padrão", self.en)

    def test_subtracao_nao_apaga_avaliacao(self):
        self.assertIn("Subtração apaga encenação, não avaliação",
                      self.nucleo)
        self.assertIn("Avaliação do autor é fato, encenação não",
                      self.hum)
        self.assertIn("equivalente no mesmo grau", self.hum)
        self.assertIn("sem apagá-la", self.ptbr)
        self.assertIn("significant milestone", self.en)
        self.assertIn("nunca rebaixada", self.en)

    def test_polaridade_da_posicao_preservada(self):
        self.assertIn("não é apenas X, é Y", self.nucleo)
        self.assertIn("Polaridade e relação da posição", self.hum)
        self.assertIn("adição", self.hum)
        self.assertIn("insuficiência", self.hum)
        self.assertIn("não *X não basta*", self.ptbr)
        self.assertIn("not just X, it's Y", self.en)

    def test_registro_manda_na_pessoa_gramatical(self):
        self.assertIn("aviso formal ou institucional", self.nucleo)
        self.assertIn("a fonte já se dirige a ele", self.nucleo)
        self.assertIn("Registro e ritmo não são sinal", self.hum)
        self.assertIn("o registro manda na pessoa gramatical",
                      self.ptbr)

    def test_ritmo_de_copy_preservado(self):
        self.assertIn("batida curta de copy", self.nucleo)
        self.assertIn("batida curta intencional", self.hum)
        self.assertIn("ritmo intencional contra ficha de fragmentos",
                      self.en)
        self.assertIn("Ritmo de copy se preserva", self.copy)
        self.assertIn("rajada vazia", self.copy)

    def test_sem_nome_de_concorrente_nem_versao_nova(self):
        # Princípios generalizados, sem copiar texto nem citar quem
        # inspirou; versão continua 4.10 até aprovação de publicação.
        for texto in (self.nucleo, self.hum, self.ptbr, self.en,
                      self.copy):
            for nome in ("fabricioctelles", "petergyang",
                         "conorbronsdon", "stop-slop", "no-ai-slop"):
                self.assertNotIn(nome, texto)
        self.assertIn('version: "4.11"', self.nucleo)
        self.assertIn("## 4.11", ler("CHANGELOG.md"))


if __name__ == "__main__":
    unittest.main()
