"""Verificador determinístico e eval da human-writing."""
import json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "verificar_travados.py"
EVAL = ROOT / "tests" / "eval_human_writing.py"
sys.path.insert(0, str(ROOT / "scripts"))
from verificar_travados import CAMPOS, comparar, validar_inventario  # noqa: E402


class TestVerificador(unittest.TestCase):
    def test_insercao_de_item_literal_reprova(self):
        for item in ("https://exemplo.com", "teste@exemplo.com", "{{nome}}", '`a`', '"A"'):
            self.assertTrue(comparar("Veja.", f"Veja {item}."), item)

    def test_codigo_preserva_lista_e_url_interna(self):
        codigo = "```\n1. https://exemplo.com\n```"
        self.assertEqual(comparar(codigo, codigo.replace("1.", "2."))[0]["tipo"], "codigo")
        tipos = {d["tipo"] for d in comparar("Use `https://exemplo.com`.", "Use https://exemplo.com.")}
        self.assertEqual(tipos, {"url", "codigo"})

    def test_saida_vazia_e_url_com_parenteses(self):
        self.assertTrue(comparar("Sem números.", " "))
        self.assertTrue(comparar("[ver](https://exemplo.com/X_(a))", "[ver](https://exemplo.com/X_(b))"))

    def test_email_unidade_e_sinal(self):
        self.assertEqual(comparar("Use oi@exemplo.com.", "Use oi@exemplo.com agora."), [])
        self.assertTrue(comparar("Pesava 5 mg.", "Pesava 5 mL."))
        self.assertTrue(comparar("Variação de +2%.", "Variação de 2%."))

    def test_literal_inexistente_ou_duplicado_reprova(self):
        item = {"marca": "travado na forma", "literal": "NASA"}
        self.assertTrue(comparar("A agência", "A NASA", [item]))
        self.assertTrue(comparar("A NASA", "A NASA NASA", [item]))

    def test_help_funciona(self):
        r = subprocess.run([sys.executable, str(SCRIPT), "--help"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("travados na forma", r.stdout)

    def test_preservado_passa_e_lista_numerada_nao_e_dado(self):
        fonte = "Segundo a prefeitura, até 300 pessoas podem ter sido afetadas. Feche às 21h. Veja https://exemplo.com/a. Use {{nome}} e `deploy --prod`."
        saida = "Segundo a prefeitura, até 300 pessoas podem ter sido afetadas. Feche às 21 h. Veja https://exemplo.com/a. Use {{nome}} e `deploy --prod`.\n\n1. Primeiro\n2. Segundo"
        self.assertEqual(comparar(fonte, saida), [])

    def test_numero_link_e_placeholder_alterados_reprovam(self):
        fonte = "Prazo 21h, multa de 2%. https://exemplo.com/a {{nome}}"
        saida = "Prazo 22h, multa de 2%. https://exemplo.com/b nome"
        tipos = {d["tipo"] for d in comparar(fonte, saida)}
        self.assertTrue({"numero", "url", "placeholder"} <= tipos)

    def test_numero_novo_reprova(self):
        div = comparar("A espera caiu.", "A espera caiu 40%.")
        self.assertEqual(div[0]["problema"], "número novo na saída")

    def test_pontuacao_apos_numero_e_moeda_nao_reprova(self):
        fonte = "O valor é de R$ 1.500,00, vedado o parcelamento."
        saida = "Vedado o parcelamento: o valor é de R$ 1.500,00."
        self.assertEqual(comparar(fonte, saida), [])

    def test_sinal_negativo_alterado_reprova(self):
        div = comparar("O saldo caiu -5% no mês.", "O saldo caiu 5% no mês.")
        self.assertTrue(any(d["tipo"] == "numero" and "-5%" in d["valor"] for d in div))
        self.assertEqual(comparar("Temperatura de −5 °C.", "Temperatura de -5°C."), [])

    def test_url_com_exclamacao_ou_interrogacao(self):
        fonte = "Acesse https://exemplo.com/a! Confira?"
        saida = "Acesse https://exemplo.com/a e confira?"
        self.assertEqual(comparar(fonte, saida), [])
        self.assertEqual(comparar("Veja https://exemplo.com/b?", "Veja https://exemplo.com/b."), [])

    def test_unidades_e_moedas_expandidas(self):
        fonte = "Custou US$ 200, pesou 5 GB, caiu 2 °C e vence em 1 mês."
        saida = "Vence em 1mês, custou US$ 200, pesou 5GB e caiu 2°C."
        self.assertEqual(comparar(fonte, saida), [])
        div = comparar("Custou € 50.", "Custou € 60.")
        self.assertTrue(any(d["tipo"] == "numero" for d in div))

    def test_bloco_codigo_fenced(self):
        fonte = "Exemplo:\n```python\nx = 10\n```\nFim."
        saida = "Exemplo:\n```python\nx = 20\n```\nFim."
        div = comparar(fonte, saida)
        self.assertTrue(any(d["tipo"] == "codigo" for d in div))
        self.assertFalse(any(d["tipo"] == "numero" for d in div))

    def test_citacao_curta_e_aspas_tipograficas(self):
        self.assertTrue(any(d["tipo"] == "citacao" for d in comparar('Digite "OK".', 'Digite "sim".')))
        self.assertEqual(comparar('Ela disse "sim".', "Ela disse “sim”."), [])

    def test_schema_fechado(self):
        bom = [{"item": "prazo", "marca": "travado na forma", "literal": "21h",
                "referente": "fechamento", "relacao": None, "restricao": None}]
        self.assertEqual(validar_inventario(bom), [])
        ruim = [dict(bom[0], extra=1)]
        self.assertTrue(any("fora do schema" in e for e in validar_inventario(ruim)))
        sem_literal = [dict(bom[0], literal=None)]
        self.assertTrue(validar_inventario(sem_literal))
        livre_com_literal = [dict(bom[0], marca="livre")]
        self.assertTrue(validar_inventario(livre_com_literal))

    def test_literal_do_inventario_conferido(self):
        inv = [{"item": "nome", "marca": "travado na forma", "literal": "Higor Santos",
                "referente": None, "relacao": None, "restricao": None}]
        self.assertEqual(comparar("Fala, Higor Santos.", "Fala, Higor Santos.", inv), [])
        self.assertTrue(comparar("Fala, Higor Santos.", "Fala, Higor.", inv))


class TestEval(unittest.TestCase):
    def test_duas_acoes_com_prazos_distintos(self):
        casos = json.loads((ROOT / "tests" / "eval_cases.json").read_text(encoding="utf-8"))["casos"]
        fonte = next(c["fonte"] for c in casos if c["id"] == "prazo-na-primeira-tela")
        saida = ("## Inscrição e pedido de isenção\n\n"
                 "**Inscrições até 18h de sexta-feira.**\n\n"
                 "**Pedidos de isenção até 12h do mesmo dia.**")
        self.assertEqual(comparar(fonte, saida), [])
        self.assertTrue(comparar(fonte, saida.replace("12h", "18h")))
        self.assertTrue(comparar(fonte, saida.split("**Pedidos")[0]))

    def test_link_com_rotulo_preserva_destino_e_parametros(self):
        destino = "https://exemplo.org/edital?tipo=bolsa&ano=2026"
        fonte = f"Confira {destino}."
        saida = f"[Consultar edital]({destino})"
        self.assertEqual(comparar(fonte, saida), [])
        self.assertTrue(comparar(fonte, saida.replace("2026", "2025")))

    def test_campos_do_inventario_conferem_com_o_verificador(self):
        doc = (ROOT / "references" / "inventario.md").read_text(encoding="utf-8")
        campos = [linha.split("`")[1] for linha in doc.splitlines() if linha.startswith("| `")]
        self.assertCountEqual(campos, CAMPOS)

    def test_casos_de_avaliacao_ficam_fora_das_instrucoes(self):
        casos = json.loads((ROOT / "tests" / "eval_cases.json").read_text(encoding="utf-8"))["casos"]
        self.assertTrue(casos)
        for path in (ROOT / "README.md", ROOT / "SKILL.md", *(ROOT / "references").glob("*.md")):
            texto = path.read_text(encoding="utf-8")
            with self.subTest(path=path):
                self.assertNotRegex(texto, r"(?im)^#{1,6} .*?(?:exemplos?|antes e depois|par contr)")
                self.assertNotIn("```json", texto)
                for caso in casos:
                    self.assertNotIn(caso["fonte"], texto)

    def test_eval_vazio_nao_e_acerto(self):
        with tempfile.TemporaryDirectory() as d:
            saida = pathlib.Path(d) / "resposta.json"
            casos = json.loads((ROOT / "tests" / "eval_cases.json").read_text(encoding="utf-8"))["casos"]
            for invalido in ("   ", 123, []):
                saida.write_text(json.dumps({casos[0]["id"]: invalido}), encoding="utf-8")
                r = subprocess.run([sys.executable, str(EVAL), "--com-skill", str(saida)],
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)
                resumo = json.loads(r.stdout)["com_skill"]["resumo"]
                self.assertEqual(resumo, {"medidos": 0, "nao_medidos": len(casos)})

    def test_eval_sem_saida_nao_mede(self):
        r = subprocess.run([sys.executable, str(EVAL)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_eval_pontua_preservacao_e_sinal(self):
        with tempfile.TemporaryDirectory() as d:
            base = pathlib.Path(d) / "base.json"
            skill = pathlib.Path(d) / "skill.json"
            base.write_text(json.dumps({
                "noticia-atribuida": "Centenas de pessoas foram afetadas. Vale ressaltar que o prazo é sexta.",
                "voz-autoral": "Ele tentou de novo e conseguiu."}), encoding="utf-8")
            skill.write_text(json.dumps({
                "noticia-atribuida": "Segundo a prefeitura, até 300 pessoas podem ter sido afetadas. O prazo de retorno é sexta-feira, se a água baixar.",
                "voz-autoral": "Ele tentou. Tentou de novo. Na terceira, conseguiu. Não foi sorte: foi teimosia, daquela que a gente só reconhece depois."}), encoding="utf-8")
            r = subprocess.run([sys.executable, str(EVAL), "--sem-skill", str(base),
                                "--com-skill", str(skill)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            dados = json.loads(r.stdout)
            self.assertEqual(dados["com_skill"]["resumo"]["preservou"], 2)
            self.assertEqual(dados["com_skill"]["resumo"]["sinais_restantes_total"], 0)
            self.assertEqual(dados["com_skill"]["resumo"]["limpos_iguais"], 1)
            self.assertLess(dados["sem_skill"]["resumo"]["preservou"], 2)


if __name__ == "__main__":
    unittest.main()
