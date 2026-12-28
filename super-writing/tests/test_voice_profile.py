import json, pathlib, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import analyze, voice_profile


class TestVoiceProfile(unittest.TestCase):
    def test_ciclo_completo_criar_atualizar_promover_prompt_comparar(self):
        amostra = (
            "Em janeiro de 2026, medimos 14 entregas de logística em Campinas. "
            "Sete atrasaram porque o endereço chegava incompleto no sistema. "
            "Não faltava motorista. Faltava validar o CEP antes de imprimir a etiqueta. "
            "Quando corrigimos o campo no formulário, o atraso caiu para 2 entregas em fevereiro."
        )
        with tempfile.TemporaryDirectory() as td:
            tdp = pathlib.Path(td)
            a1 = tdp / "amostra1.txt"
            rasc = tdp / "rascunho.txt"
            perf = tdp / "perfil.json"
            a1.write_text(amostra, encoding="utf-8")
            rasc.write_text(
                "No mês de março de 2026, 9 entregas em Campinas saíram no prazo. "
                "O ajuste no CEP eliminou o retrabalho na expedição.",
                encoding="utf-8",
            )

            rc = voice_profile.main([
                "criar", "--nome", "Ana Teste", "--registro", "direto e analítico",
                "--publico", "gestores de operação", "--amostras", str(a1), "-o", str(perf),
            ])
            self.assertEqual(rc, 0)
            dados = json.loads(perf.read_text(encoding="utf-8"))
            self.assertEqual(dados["origem_amostras"], "humano_confirmado")
            self.assertTrue(dados["baseline"]["aviso_amostra_curta"])

            rc2 = voice_profile.main([
                "atualizar", str(perf),
                "--tese", "erro de processo vence excesso de ferramenta",
                "--observacao", "usa frases curtas para contraste",
                "--evitar", "jargão corporativo vazio",
                "--meio", "email", "máximo 3 parágrafos curtos",
            ])
            self.assertEqual(rc2, 0)

            rc3 = voice_profile.main([
                "promover", str(perf),
                "--texto", "usa frases curtas para contraste",
                "--para", "regra_fixa",
            ])
            self.assertEqual(rc3, 0)
            dados2 = json.loads(perf.read_text(encoding="utf-8"))
            self.assertIn("usa frases curtas para contraste", dados2["evolucao"]["regras_fixas"])
            self.assertNotIn("usa frases curtas para contraste", dados2["evolucao"]["observacoes"])

            cartao = voice_profile.renderizar_cartao(dados2, meio="email")
            self.assertIn("# Cartão de Voz: Ana Teste", cartao)
            self.assertIn("nunca extrair fatos novos", cartao)
            self.assertIn("Ajuste para email", cartao)
            self.assertIn("amostra curta <150p", cartao)
            # Cartão deve permanecer compacto (~< 350 tokens estimados).
            self.assertLess(len(cartao) / 3.8, 350)

            # analyze.py --com-baseline aceita diretamente o perfil completo de voice_profile.py
            comp = analyze.comparar_com_baseline(rasc.read_text(encoding="utf-8"), dados2["baseline"])
            self.assertIn("cv_frases", comp["comparacao"])
            self.assertEqual(voice_profile.main(["comparar", str(perf), str(rasc), "--json"]), 0)

    def test_promover_inexistente_falha(self):
        p = voice_profile.criar_perfil("Teste")
        with self.assertRaises(KeyError):
            voice_profile.promover_traco(p, "nao existe", "regra_fixa")


if __name__ == "__main__":
    unittest.main()
