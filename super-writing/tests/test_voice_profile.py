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

class TestConsentimentoDestino(unittest.TestCase):
    def test_git_exige_confirmacao_e_sobrescrever_gera_backup(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            (root / ".git").mkdir()
            destino = root / "perfil.json"
            rc = voice_profile.main(["criar", "--nome", "Autora", "-o", str(destino)])
            self.assertEqual(rc, 1)
            self.assertFalse(destino.exists())  # nada escrito sem consentimento

            rc = voice_profile.main(["criar", "--nome", "Autora", "-o", str(destino),
                                     "--confirmar-destino"])
            self.assertEqual(rc, 0)
            self.assertTrue(destino.exists())

            # Sobrescrever sem flag: recusa e arquivo intacto.
            antes = destino.read_text(encoding="utf-8")
            rc = voice_profile.main(["criar", "--nome", "Outra", "-o", str(destino),
                                     "--confirmar-destino"])
            self.assertEqual(rc, 1)
            self.assertEqual(destino.read_text(encoding="utf-8"), antes)

            rc = voice_profile.main(["criar", "--nome", "Outra", "-o", str(destino),
                                     "--confirmar-destino", "--sobrescrever"])
            self.assertEqual(rc, 0)
            backup = root / "perfil.json.bak"
            self.assertTrue(backup.exists())
            self.assertEqual(backup.read_text(encoding="utf-8"), antes)

    def test_completude_conta_ausencia_e_confianca_por_fontes(self):
        vazio = voice_profile.criar_perfil("Sem Amostra")
        comp = vazio["completude"]
        self.assertEqual(comp["fontes"], 0)
        self.assertEqual(comp["confianca"], "baixa")
        self.assertIn("registro", comp["campos_vazios"])
        self.assertIn("baseline", comp["campos_vazios"])

        amostra = "Eu escrevo curto. Eu corto o resto. Fica só o fato aqui."
        tres = voice_profile.criar_perfil(
            "Com Fontes", registro="direto",
            textos_amostras=[amostra, amostra.replace("curto", "seco"),
                             amostra.replace("fato", "dado")])
        comp3 = tres["completude"]
        self.assertEqual(comp3["fontes"], 3)
        self.assertEqual(comp3["confianca"], "alta")
        self.assertNotIn("registro", comp3["campos_vazios"])
        cartao = voice_profile.renderizar_cartao(tres)
        self.assertIn("Confiança do perfil: alta", cartao)

    def test_nome_vazio_subpasta_remocao_e_transcricao_v49(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            destino = root / "sub" / "perfil.json"
            # Nome vazio falha limpo com codigo 1 sem criar arquivo.
            rc_vazio = voice_profile.main(["criar", "--nome", "   ", "-o", str(destino)])
            self.assertEqual(rc_vazio, 1)
            self.assertFalse(destino.exists())

            amostra = root / "a.txt"
            amostra.write_text(
                "Em março de 2026 entregamos 4 ajustes no prazo. "
                "Cortamos o passo redundante e o erro sumiu.",
                encoding="utf-8",
            )
            # Subpasta inexistente é criada automaticamente.
            rc_ok = voice_profile.main([
                "criar", "--nome", "Clara", "--amostras", str(amostra),
                "-o", str(destino),
            ])
            self.assertEqual(rc_ok, 0)
            self.assertTrue(destino.exists())

            # Adiciona e depois remove regras/evitar.
            self.assertEqual(voice_profile.main([
                "atualizar", str(destino),
                "--regra-fixa", "abrir pelo dado",
                "--evitar", "jargao",
            ]), 0)
            self.assertEqual(voice_profile.main([
                "atualizar", str(destino),
                "--remover-regra", "abrir pelo dado",
                "--remover-evitar", "jargao",
            ]), 0)
            dados = json.loads(destino.read_text(encoding="utf-8"))
            self.assertEqual(dados["evolucao"]["regras_fixas"], [])
            self.assertEqual(dados["estilo"]["evitar"], [])

            srt = root / "fala.srt"
            srt.write_text("1\n00:00:01,000 --> 00:00:03,000\nEntregamos quatro ajustes hoje.\n",
                           encoding="utf-8")
            import io, contextlib
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc_cmp = voice_profile.main([
                    "comparar", str(destino), str(srt), "--transcricao", "--json",
                ])
            self.assertEqual(rc_cmp, 0)
            comp = json.loads(buf.getvalue())
            self.assertEqual(comp["palavras_rascunho"], 4)
