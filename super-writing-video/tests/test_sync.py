import json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_sync.py"
sys.path.insert(0, str(ROOT / "scripts"))
import check_sync

DIRETOR_OK = """# Backup automático | v1.0 | 2026-12-27

**Cena 1, gancho.** Função: abrir aposta.
- **Fala:** O backup automático estava ligado há seis meses. Quando o HD queimou, a pasta voltou vazia.
- **Imagem:** pasta Projetos vazia.
- **Tela:** 6 MESES. 0 ARQUIVOS.

**Cena 2, virada.** Função: revelar a causa.
- **Fala:** Ele não estava desligado. Só salvava Documentos por padrão.
- **Imagem:** configurações com Documentos marcado.
"""

NARRACAO_OK = """Backup automático | v1.0 | ~12s

Cena 1
O backup automático estava ligado há seis meses.
Quando o HD queimou, a pasta voltou **vazia**.
[pausa]

Cena 2
Ele não estava desligado.
[pronúncia: do-cu-men-tos]
Só salvava **Documentos** por padrão.
"""

class TestCheckSync(unittest.TestCase):
    def test_sincronia_valida_ignora_marcacoes_autorizadas(self):
        res = check_sync.comparar(DIRETOR_OK, NARRACAO_OK)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["cenas"], 2)
        self.assertEqual(res["palavras_faladas"], 25)
        self.assertGreater(res["duracao_estimada_seg"], 0)

    def test_mudanca_so_de_imagem_passa(self):
        dir_mod = DIRETOR_OK.replace("pasta Projetos vazia.", "quadro aberto da mesa vazia.")
        self.assertTrue(check_sync.comparar(dir_mod, NARRACAO_OK)["ok"])

    def test_ed124_negacao_trocada_no_meio_reprova(self):
        nar_err = NARRACAO_OK.replace("Ele não estava desligado.", "Ele estava desligado.")
        res = check_sync.comparar(DIRETOR_OK, nar_err)
        self.assertFalse(res["ok"])
        self.assertEqual(res["erros"][0]["tipo"], "fala_divergente")
        self.assertEqual(res["erros"][0]["cena"], 2)

    def test_numero_trocado_reprova(self):
        nar_err = NARRACAO_OK.replace("seis meses", "sete meses")
        res = check_sync.comparar(DIRETOR_OK, nar_err)
        self.assertFalse(res["ok"])
        self.assertEqual(res["erros"][0]["cena"], 1)

    def test_vazamento_producao_e_url_na_narracao_reprovam(self):
        nar_vaz = NARRACAO_OK + "\nImagem: corte seco\nhttps://exemplo.com/fonte\n"
        res = check_sync.comparar(DIRETOR_OK, nar_vaz)
        self.assertFalse(res["ok"])
        tipos = [e["tipo"] for e in res["erros"]]
        self.assertIn("vazamento_producao", tipos)
        self.assertEqual(tipos.count("vazamento_producao"), 2)

    def test_cenas_divergentes_reprova(self):
        nar_sem_c2 = NARRACAO_OK.split("Cena 2")[0]
        res = check_sync.comparar(DIRETOR_OK, nar_sem_c2)
        self.assertFalse(res["ok"])
        self.assertTrue(any(e["tipo"] == "cenas_divergentes" for e in res["erros"]))

    def test_cli_json_e_erro_limpo(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as fd, \
             tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as fn:
            fd.write(DIRETOR_OK); p_dir = fd.name
            fn.write(NARRACAO_OK); p_nar = fn.name
        r = subprocess.run([sys.executable, str(SCRIPT), p_dir, p_nar, "--json"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(json.loads(r.stdout)["ok"])
        r2 = subprocess.run([sys.executable, str(SCRIPT), "/nao/existe.md", p_nar], capture_output=True, text=True)
        self.assertNotEqual(r2.returncode, 0)
        self.assertNotIn("Traceback", r2.stderr)

    def test_cena_faltando_no_meio_ainda_pega_divergencia_na_cena_seguinte(self):
        dir_3 = DIRETOR_OK + (
            "\n**Cena 3, fechamento.** Função: concluir.\n"
            "- **Fala:** Mude a pasta hoje e teste o backup.\n"
        )
        nar_sem_c2_c3_errada = (
            "Backup automático | v1.0\n\n"
            "Cena 1\n"
            "O backup automático estava ligado há seis meses. "
            "Quando o HD queimou, a pasta voltou vazia.\n\n"
            "Cena 3\n"
            "Mude a pasta amanhã e teste o backup.\n"
        )
        res = check_sync.comparar(dir_3, nar_sem_c2_c3_errada)
        self.assertFalse(res["ok"])
        tipos = {e["tipo"] for e in res["erros"]}
        self.assertIn("cenas_divergentes", tipos)
        self.assertIn("fala_divergente", tipos)
        fala_err = next(e for e in res["erros"] if e["tipo"] == "fala_divergente")
        self.assertEqual(fala_err["cena"], 3)

    def test_cenas_duplicadas_e_contrato_duplicado_reprovam(self):
        dir_dup = DIRETOR_OK + (
            "\nPromessa [P1]: mostrar a causa.\n"
            "Promessa [P1]: outra promessa repetida.\n"
            "Pagamento [P1]: causa revelada na Cena 2.\n"
            "\n**Cena 2, repetida.**\n"
            "- **Fala:** Outra fala.\n"
        )
        res = check_sync.comparar(dir_dup, NARRACAO_OK)
        self.assertFalse(res["ok"])
        tipos = {e["tipo"] for e in res["erros"]}
        self.assertIn("cenas_duplicadas", tipos)
        self.assertIn("promessa_duplicada", tipos)

    def test_marcacoes_estendidas_comentarios_separador_e_observacoes_vazada(self):
        nar_ok_est = """Backup automático | v1.0 | ~12s

Cena 1
<!-- nota interna -->
O backup automático estava ligado há seis meses. [pausa curta]
Quando o HD queimou, a pasta voltou **vazia**. [pausa 1,5s]
---

Cena 2
Ele não estava desligado. [respiração]
[pronúncia: do-cu-men-tos] [pausa longa]
Só salvava **Documentos** por padrão.
"""
        res = check_sync.comparar(DIRETOR_OK, nar_ok_est)
        self.assertTrue(res["ok"], res)
        res_vaz = check_sync.comparar(DIRETOR_OK, nar_ok_est + "\nObservações: checar luz.\n")
        self.assertFalse(res_vaz["ok"])
        self.assertTrue(any(e["tipo"] == "vazamento_producao" for e in res_vaz["erros"]))


class TestEntrega(unittest.TestCase):
    def test_exemplo_publicado_esta_sincronizado(self):
        exemplo = (ROOT / 'references/roteiro-entrega.md').read_text(encoding="utf-8")
        _, diretor, narracao = exemplo.split("```text\n")
        res = check_sync.comparar(diretor.split("```")[0], narracao.split("```")[0])
        self.assertTrue(res["ok"], res)
        self.assertGreater(res["palavras_faladas"], 0)

    def test_preserva_sinal_percentual_e_moeda(self):
        for origem, alterada in [("-3", "3"), ("−3", "+3"), ("3%", "3"), ("R$ 3", "€ 3")]:
            with self.subTest(origem=origem):
                res = check_sync.comparar(f"Cena 1\nFala: Deu {origem}.", f"Cena 1\nDeu {alterada}.")
                self.assertFalse(res["ok"])
                self.assertEqual(res["palavras_faladas"], 2)

    def test_continuacao_de_fala(self):
        for rotulo in ("Fala:", "Fala", "**Fala:**"):
            diretor = f"Cena 1\n{rotulo} Na sexta.\nFalamos todos juntos.\nFala baixo."
            narracao = "Cena 1\nNa sexta. Falamos todos juntos. Fala baixo."
            self.assertTrue(check_sync.comparar(diretor, narracao)["ok"])

    def test_pagamento_no_cabecalho_reprova(self):
        _, erros = check_sync.conferir_contrato("Promessa: verificar\nPagamento: teste OK\nCena 1")
        self.assertIn("fora_da_cena", [e["tipo"] for e in erros])


if __name__ == "__main__":
    unittest.main()
