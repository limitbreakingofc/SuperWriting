import json, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import run_evals

# Comando de mentira só para testar o harness: ecoa escolha e tokens
# fixos. Resultado de eval de verdade exige modelo do usuário; aqui
# nada disso mede a skill, mede o encanamento.
STUB = """
import json, sys
prompt = sys.stdin.read()
if "qual skill deve ser ativada" in prompt:
    print(json.dumps({"skill": "none",
                      "usage": {"input_tokens": 10, "output_tokens": 2},
                      "duration_s": 0.5}))
else:
    print(json.dumps({"response": "texto gerado pelo stub",
                      "tokens": 42, "duration_s": 0.25}))
"""

class TestRunEvals(unittest.TestCase):
    def test_divisao_60_40_estratificada_e_reproduzivel(self):
        casos = run_evals.carregar_triggers()
        dev1, held1 = run_evals.dividir_dev_heldout(casos, seed=42)
        dev2, held2 = run_evals.dividir_dev_heldout(casos, seed=42)
        self.assertEqual([c["id"] for c in dev1], [c["id"] for c in dev2])
        self.assertEqual(len(dev1) + len(held1), len(casos))
        self.assertEqual(len(dev1), round(len(casos) * 0.6))
        self.assertFalse({c["id"] for c in dev1} & {c["id"] for c in held1})
        # Negativos dos dois lados, todos com dono esperado.
        for conjunto in (dev1, held1):
            negativos = [c for c in conjunto if c["expected_skill"] == "none"]
            self.assertTrue(negativos)
            self.assertTrue(all(c.get("expected_owner") for c in negativos))

    def test_interpretar_saida_json_texto_e_tokens(self):
        resp, skill, tokens, dur = run_evals.interpretar_saida(
            '{"skill": "super-writing", "usage": {"prompt_tokens": 5,'
            ' "completion_tokens": 7}, "duration_s": 1.5}')
        self.assertEqual(skill, "super-writing")
        self.assertEqual(tokens, {"input": 5, "output": 7, "total": 12})
        self.assertEqual(dur, 1.5)
        resp, skill, tokens, dur = run_evals.interpretar_saida("texto puro")
        self.assertEqual((resp, skill, tokens, dur), ("texto puro", None, None, None))

    def test_dry_run_nao_chama_modelo_e_sem_modelo_nao_executa(self):
        with tempfile.TemporaryDirectory() as td:
            marcador = pathlib.Path(td) / "chamou.txt"
            stub = pathlib.Path(td) / "stub.py"
            stub.write_text(f"open({str(marcador)!r}, 'w').write('x')\n",
                            encoding="utf-8")
            codigo = run_evals.main(["--dry-run", "--mode", "triggers",
                                     "--model-cmd", f"{sys.executable} {stub}"])
            self.assertEqual(codigo, 0)
            self.assertFalse(marcador.exists())
        self.assertEqual(run_evals.main(["--mode", "triggers",
                                         "--model-cmd", ""]), 2)

    def test_execucao_com_stub_captura_tokens_e_salva_pareada(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            stub = root / "stub.py"
            stub.write_text(STUB, encoding="utf-8")
            saida = root / "resultados.json"
            codigo = run_evals.main([
                "--mode", "both", "--split", "held_out", "--reps", "2",
                "--model-cmd", f"{sys.executable} {stub}",
                "--out", str(saida), "--out-dir", str(root / "saidas")])
            self.assertEqual(codigo, 0)
            dados = json.loads(saida.read_text(encoding="utf-8"))
            self.assertTrue(dados["triggers"])
            self.assertTrue(all(r["tokens"] == {"input": 10, "output": 2,
                                                "total": 12}
                                for r in dados["triggers"]))
            self.assertTrue(all(r["duration_s"] == 0.5
                                for r in dados["triggers"]))
            # Stub sempre diz none: acerta só os negativos do held_out.
            negativos = [r for r in dados["triggers"]
                         if r["expected_skill"] == "none"]
            self.assertTrue(all(r["correct"] for r in negativos))
            self.assertTrue((root / "saidas" / "com-skill").exists())
            self.assertTrue((root / "saidas" / "sem-skill").exists())
            arquivos = list((root / "saidas" / "com-skill").glob("*.txt"))
            self.assertTrue(arquivos)
            self.assertIn("stub", arquivos[0].read_text(encoding="utf-8"))
            self.assertEqual(dados["resumo"]["tokens"]
                             ["chamadas_com_tokens_reportados"],
                             dados["resumo"]["tokens"]["chamadas_totais"])

if __name__ == "__main__":
    unittest.main()
