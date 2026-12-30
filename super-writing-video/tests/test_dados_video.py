import json, pathlib, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT.parent / "hook-writing" / "scripts"))
import check_sync, pontuar_gancho, retencao, validar_embalagem

CSV_PT = """Tempo decorrido do vídeo (%);Retenção absoluta do público (%);Retenção relativa do público (%)
0;100,0;50
5;82,0;48
10;61,0;40
20;58,0;39
100;30,0;35
"""

CSV_EN = """Time (seconds),Absolute audience retention (%),Exits,Skips
0,100,0,0
15,80,120,30
30,55,400,50
60,52,20,300
120,40,90,10
"""

class TestRetencao(unittest.TestCase):
    def test_csv_pt_percentual_com_duracao_vira_janela_em_relogio(self):
        res = retencao.analisar(retencao.ler_csv(CSV_PT), duracao=600)
        self.assertEqual(res["eixo"], "seg")
        maior = res["quedas"][0]
        self.assertEqual(maior["janela"], [120.0, 600.0])
        self.assertIn("a", maior["janela_texto"])
        self.assertTrue(any("relativa" in lim for lim in res["limitacoes"]))
        self.assertTrue(any("não separa quem saiu" in lim for lim in res["limitacoes"]))

    def test_csv_pt_sem_duracao_fica_em_percentual_e_declara(self):
        res = retencao.analisar(retencao.ler_csv(CSV_PT))
        self.assertEqual(res["eixo"], "pct")
        self.assertTrue(res["quedas"][0]["janela_texto"].endswith("%"))
        self.assertTrue(any("--duracao" in lim for lim in res["limitacoes"]))

    def test_csv_en_separa_sair_de_pular_e_liga_marco(self):
        marcos = retencao.ler_marcos("0:10 abertura com a promessa\n0:22 ponte do pedido\n0:45 mecanismo\n")
        res = retencao.analisar(retencao.ler_csv(CSV_EN), marcos=marcos)
        maior = res["quedas"][0]
        self.assertEqual(maior["janela"], [15.0, 30.0])
        self.assertEqual(maior["predominio"], "predomina sair do vídeo")
        self.assertEqual(maior["marco_em_curso"], "abertura com a promessa")
        self.assertEqual(maior["marcos_na_janela"], ["ponte do pedido"])
        pulo = [q for q in res["quedas"] if q["janela"] == [30.0, 60.0]][0]
        self.assertEqual(pulo["predominio"], "predomina pular para frente")
        self.assertFalse(any("não separa" in lim for lim in res["limitacoes"]))

    def test_retencao_como_fracao_converte_e_declara(self):
        csv_frac = "Segundos,Retenção (%)\n0,1.0\n30,0.55\n60,0.40\n"
        res = retencao.analisar(retencao.ler_csv(csv_frac))
        self.assertEqual(res["retencao_inicial"], 100.0)
        self.assertTrue(any("fração" in lim for lim in res["limitacoes"]))

    def test_cabecalho_desconhecido_falha_limpo(self):
        with self.assertRaises(ValueError):
            retencao.ler_csv("foo,bar\n1,2\n3,4\n")

    def test_notas_append_datado_md_e_json_e_leitura(self):
        res = retencao.analisar(retencao.ler_csv(CSV_EN))
        with tempfile.TemporaryDirectory() as td:
            md = pathlib.Path(td) / "notas.md"
            retencao.gravar_notas(md, res, "Canal Exemplo", "Vídeo um", "2026-12-28")
            retencao.gravar_notas(md, res, "Canal Exemplo", "Vídeo dois", "2026-12-29")
            texto = retencao.ler_notas(md, ultimas=1)
            self.assertIn("Vídeo dois", texto)
            self.assertNotIn("Vídeo um", texto)
            self.assertIn("Hipótese para o próximo roteiro", md.read_text(encoding="utf-8"))
            js = pathlib.Path(td) / "notas.json"
            retencao.gravar_notas(js, res, "Canal Exemplo", "Vídeo um", "2026-12-28")
            dados = json.loads(js.read_text(encoding="utf-8"))
            self.assertEqual(dados[0]["data"], "2026-12-28")
            self.assertEqual(dados[0]["canal"], "Canal Exemplo")
            quebrado = pathlib.Path(td) / "quebrado.json"
            quebrado.write_text("{nao json", encoding="utf-8")
            with self.assertRaises(ValueError):
                retencao.gravar_notas(quebrado, res, "C", "V", "2026-12-28")
            self.assertEqual(quebrado.read_text(encoding="utf-8"), "{nao json")

class TestPontuarGancho(unittest.TestCase):
    FORTE = ("O backup automático estava ligado há seis meses. Quando o disco queimou, "
             "a pasta voltou vazia. Não foi defeito do aparelho.")
    FRACO = "Você não vai acreditar no segredo chocante que muda tudo."

    def test_elo_mais_fraco_manda_na_nota(self):
        forte = pontuar_gancho.pontuar(self.FORTE)
        fraco = pontuar_gancho.pontuar(self.FRACO)
        self.assertEqual(forte["nota"], 2)
        self.assertEqual(fraco["nota"], 0)
        self.assertIn("previsão", " ".join(fraco["elo_mais_fraco"]))
        for criterio in fraco["criterios"].values():
            self.assertIn("evidencia", criterio)
        self.assertIn("não prevê viralidade", fraco["aviso"])

    def test_nao_aplica_e_nota_manual(self):
        av = pontuar_gancho.pontuar(self.FRACO, nao_aplica=["especificidade"],
                                    notas_manuais={"previsao": 2})
        self.assertIsNone(av["criterios"]["especificidade"]["nota"])
        self.assertEqual(av["criterios"]["previsao"]["nota"], 2)
        self.assertEqual(av["criterios"]["previsao"]["origem"], "manual")

    def test_calibracao_separa_quando_nota_acompanha_resultado(self):
        registros = [{"nota": n, "resultado": r, "janela_dias": 7}
                     for n, r in [(0, 0.4), (0, 0.5), (1, 0.9), (1, 1.0),
                                  (1, 1.1), (2, 1.8), (2, 2.0), (2, 2.4)]]
        res = pontuar_gancho.calibrar(registros, janela=7)
        self.assertEqual(res["veredito"], "separa nesta amostra")
        self.assertGreater(res["spearman"], 0.8)

    def test_calibracao_nao_separa_manda_aposentar(self):
        registros = [{"nota": n, "resultado": r, "janela_dias": 28}
                     for n, r in [(2, 0.4), (2, 0.5), (1, 0.9), (1, 1.0),
                                  (1, 1.1), (0, 1.8), (0, 2.0), (0, 2.4)]]
        res = pontuar_gancho.calibrar(registros, janela=28)
        self.assertEqual(res["veredito"], "não separa")
        self.assertIn("aposente a nota", res["detalhe"])

    def test_calibracao_amostra_pequena_nao_conclui(self):
        res = pontuar_gancho.calibrar([{"nota": 2, "resultado": 3.0, "janela_dias": 7}])
        self.assertEqual(res["veredito"], "amostra insuficiente")

    def test_registro_append_e_cli_calibrar(self):
        with tempfile.TemporaryDirectory() as td:
            registro = pathlib.Path(td) / "registro.json"
            script = ROOT.parent / "hook-writing" / "scripts" / "pontuar_gancho.py"
            r = subprocess.run([sys.executable, str(script), self.FORTE, "--registrar", str(registro),
                                "--resultado", "1.8", "--janela", "7", "--video", "exemplo",
                                "--data", "2026-12-28"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            dados = json.loads(registro.read_text(encoding="utf-8"))
            self.assertEqual(dados[0]["nota"], 2)
            self.assertEqual(dados[0]["janela_dias"], 7)
            r2 = subprocess.run([sys.executable, str(script), "--calibrar", str(registro)],
                                capture_output=True, text=True)
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertIn("amostra insuficiente", r2.stdout)

class TestValidarEmbalagem(unittest.TestCase):
    def test_titulo_longo_avisa_corte_e_previa(self):
        titulo = "O backup automático estava ligado há seis meses e a pasta voltou vazia quando o disco queimou"
        res = validar_embalagem.validar(titulo=titulo)
        self.assertTrue(res["ok"])
        self.assertTrue(any("50 a 55" in a["detalhe"] for a in res["avisos"]))
        self.assertTrue(res["previa_celular"]["titulo"].endswith("…"))
        self.assertLessEqual(len(res["previa_celular"]["titulo"]), 53)

    def test_titulo_acima_do_limite_e_caixa_alta_e_dois_pontos(self):
        res = validar_embalagem.validar(titulo="X" * 101)
        self.assertFalse(res["ok"])
        res2 = validar_embalagem.validar(titulo="Backup vazio: o defeito não era do aparelho")
        self.assertTrue(any("dois-pontos de revelação" in a["detalhe"] for a in res2["avisos"]))
        res3 = validar_embalagem.validar(titulo="BACKUP VAZIO DEPOIS DE SEIS MESES")
        self.assertTrue(any("caixa alta" in a["detalhe"] for a in res3["avisos"]))

    def test_capitulo_morto_reprova(self):
        morto = "00:05 Começo fora do zero\n00:08 Cedo demais\n"
        res = validar_embalagem.validar(capitulos=morto)
        self.assertFalse(res["ok"])
        detalhes = " ".join(e["detalhe"] for e in res["erros"])
        self.assertIn("00:00", detalhes)
        self.assertIn("mínimo 3", detalhes)
        self.assertIn("10 segundos", detalhes)
        vivo = "00:00 Abertura\n01:30 Mecanismo\n04:00 Fechamento\n"
        self.assertTrue(validar_embalagem.validar(capitulos=vivo)["ok"])

    def test_hashtag_quantidade_capitalizacao_e_ignora_todas(self):
        desc = "Abertura do vídeo.\n\n#backupautomaticoemcasa #DiscoQueimado #Tecnologia #Canal #Extra\n"
        res = validar_embalagem.validar(descricao=desc)
        self.assertTrue(any("padrão editorial" in a["detalhe"] for a in res["avisos"]))
        self.assertTrue(any("capitalize cada palavra" in a["detalhe"] for a in res["avisos"]))
        muitas = "Abertura.\n" + " ".join(f"#tag{i}" for i in range(61))
        res2 = validar_embalagem.validar(descricao=muitas)
        self.assertFalse(res2["ok"])
        self.assertTrue(any("ignora todas" in e["detalhe"] for e in res2["erros"]))

    def test_descricao_limite_e_link_sem_rede(self):
        res = validar_embalagem.validar(descricao="a" * 5001)
        self.assertFalse(res["ok"])
        desc = "Abertura.\n\nFonte: https://www.exemplo.com/pagina\n"
        res2 = validar_embalagem.validar(descricao=desc)
        self.assertTrue(res2["ok"])
        self.assertTrue(any("link não conferido" in a["detalhe"] for a in res2["avisos"]))

    def test_miniatura_palavras_e_repeticao_do_titulo(self):
        res = validar_embalagem.validar(titulo="Backup vazio depois de seis meses",
                                        miniatura="backup vazio depois de seis meses inteiros")
        self.assertTrue(any(a["area"] == "miniatura" for a in res["avisos"]))

    def test_cli_codigo_de_saida(self):
        script = ROOT / "scripts" / "validar_embalagem.py"
        r = subprocess.run([sys.executable, str(script), "--capitulos", "/nao/existe.txt"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)
        r2 = subprocess.run([sys.executable, str(script), "--titulo", "Backup vazio: a causa real",
                             "--estrito"], capture_output=True, text=True)
        self.assertEqual(r2.returncode, 1)  # aviso vira reprovação no modo estrito

DIRETOR_CONTRATO = """# Backup | v1
Promessa [P1]: mostrar por que a pasta voltou vazia apesar do backup ligado.

Cena 1, gancho.
- Fala: O backup estava ligado há seis meses. Quando o disco queimou, a pasta voltou vazia.
- Pergunta aberta [Q1]: por que a pasta voltou vazia?

Cena 2, virada.
- Fala: Ele só salvava Documentos por padrão.
- Pagamento [P1]: a causa aparece na tela de configurações.
- Fechamento [Q1]: o padrão salvava só Documentos.
- Afirmação [A1]: o padrão salva só Documentos. Fonte: tela de configurações conferida.
"""

NARRACAO_CONTRATO = """Backup | v1
Cena 1
O backup estava ligado há seis meses. Quando o disco queimou, a pasta voltou vazia.
Cena 2
Ele só salvava Documentos por padrão.
"""

class TestCheckSyncContrato(unittest.TestCase):
    def test_contrato_completo_passa(self):
        res = check_sync.comparar(DIRETOR_CONTRATO, NARRACAO_CONTRATO)
        self.assertTrue(res["ok"], res)
        self.assertEqual(res["contrato"]["promessa"], 1)
        self.assertEqual(res["contrato"]["afirmacao"], 1)

    def test_sem_marcacao_continua_valido_retrocompativel(self):
        diretor = DIRETOR_CONTRATO
        for linha in list(diretor.splitlines()):
            if any(k in linha for k in ("Promessa", "Pagamento", "Pergunta", "Fechamento", "Afirmação")):
                diretor = diretor.replace(linha + "\n", "")
        res = check_sync.comparar(diretor, NARRACAO_CONTRATO)
        self.assertTrue(res["ok"], res)
        self.assertEqual(sum(res["contrato"].values()), 0)

    def test_promessa_sem_pagamento_reprova(self):
        diretor = DIRETOR_CONTRATO.replace("- Pagamento [P1]: a causa aparece na tela de configurações.\n", "")
        res = check_sync.comparar(diretor, NARRACAO_CONTRATO)
        self.assertFalse(res["ok"])
        self.assertIn("promessa_sem_pagamento", [e["tipo"] for e in res["erros"]])

    def test_pergunta_sem_fechamento_e_afirmacao_sem_fonte_reprovam(self):
        diretor = DIRETOR_CONTRATO.replace("- Fechamento [Q1]: o padrão salvava só Documentos.\n", "")
        diretor = diretor.replace("Fonte: tela de configurações conferida.", "Fonte: pendente")
        res = check_sync.comparar(diretor, NARRACAO_CONTRATO)
        tipos = [e["tipo"] for e in res["erros"]]
        self.assertIn("pergunta_sem_fechamento", tipos)
        self.assertIn("afirmacao_sem_fonte", tipos)

    def test_pagamento_de_id_inexistente_reprova(self):
        diretor = DIRETOR_CONTRATO.replace("Pagamento [P1]", "Pagamento [P9]")
        res = check_sync.comparar(diretor, NARRACAO_CONTRATO)
        tipos = [e["tipo"] for e in res["erros"]]
        self.assertIn("pagamento_sem_promessa", tipos)
        self.assertIn("promessa_sem_pagamento", tipos)

if __name__ == "__main__":
    unittest.main()
