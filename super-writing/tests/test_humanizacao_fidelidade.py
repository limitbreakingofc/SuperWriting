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
        cls.copy = ler("references/copywriting.md")

    def test_humanizacao_fora_da_mae(self):
        self.assertIn("human-writing", self.nucleo)
        self.assertNotIn("references/humanization.md", self.nucleo)

    def test_subtracao_nao_apaga_avaliacao(self):
        self.assertIn("Preserve a avaliação do autor, inclusive o grau",
                      self.nucleo)

    def test_polaridade_da_posicao_preservada(self):
        self.assertIn("Mantenha a posição do autor", self.nucleo)
        self.assertIn("distinção entre adição e insuficiência", self.nucleo)

    def test_registro_manda_na_pessoa_gramatical(self):
        self.assertIn("aviso formal ou institucional", self.nucleo)
        self.assertIn("a fonte já se dirige ao leitor", self.nucleo)

    def test_ritmo_de_copy_preservado(self):
        self.assertIn("cadência curta da oferta", self.nucleo)
        self.assertIn("Preserve a cadência curta", self.copy)
        self.assertIn("fragmentos que apenas acumulam ênfase", self.copy)

    def test_sem_nome_de_concorrente_e_com_versao(self):
        # Princípios generalizados, sem copiar texto nem citar quem
        # inspirou.
        for texto in (self.nucleo, self.copy):
            for nome in ("fabricioctelles", "petergyang",
                         "conorbronsdon", "stop-slop", "no-ai-slop"):
                self.assertNotIn(nome, texto)
        self.assertRegex(self.nucleo, r'(?m)^  version: "\d+\.\d+(?:\.\d+)?"$')
        self.assertIn("## 4.11", ler("CHANGELOG.md"))


if __name__ == "__main__":
    unittest.main()
