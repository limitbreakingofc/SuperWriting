import json, pathlib, subprocess, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "analyze.py"
sys.path.insert(0, str(ROOT / "scripts"))
import analyze

def run(text=None, args=()):
    return subprocess.run([sys.executable, str(SCRIPT), *args],
        input=text, capture_output=True, text=True)

def frases(text):
    out = run(text).stdout
    for tok in out.split():
        if tok.startswith("frases="):
            return int(tok.split("=")[1])
    raise AssertionError(out)

class TestFrases(unittest.TestCase):
    def test_casos_minimos(self):
        casos = [
            ("O vídeo começa agora. A resposta vem depois.", 2),
            ("O Dr. Paulo chegou às 9h. Ele gravou o vídeo.", 2),
            ("O filme custou R$ 1.500. A sessão foi ontem.", 2),
            ("O Dr. Paulo investiu R$ 1.500. O filme ficou pronto ontem.", 2),
            ("A nota foi 8,5. O ingresso custou R$ 24,90.", 2),
            ("Sério?! Eu não sabia...", 2),
            ("Acesse https://exemplo.com.br/filme. Depois me avise.", 2),
            ("", 0), ("   \n  ", 0),
        ]
        for texto, esperado in casos:
            with self.subTest(texto=texto):
                self.assertEqual(frases(texto), esperado)
    def test_siglas_titulos_reticencias(self):
        self.assertEqual(frases("A Sra. Ana e o Prof. Lima vieram. Ficaram."), 2)
        self.assertEqual(frases("Ele mora nos E.U.A. desde 2020. Voltou ontem."), 2)
        self.assertEqual(frases("Não sei… Talvez amanhã."), 2)
        self.assertEqual(frases("Um título sem ponto final"), 1)
    def test_acentos_e_hifen(self):
        r = run("Ação e reação: o bem-estar importa. O coração também.")
        self.assertEqual(r.returncode, 0); self.assertIn("frases=2", r.stdout)
    def test_arquivo_utf8_e_erro_limpo(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", encoding="utf-8", delete=False) as f:
            f.write("Olá, mundo. Tudo bem?"); nome = f.name
        r = run(args=(nome,)); self.assertIn("frases=2", r.stdout)
        r = run(args=("/nao/existe.txt",))
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
    def test_json_e_wpm(self):
        r = run("Uma frase só aqui.", args=("--json", "--wpm-leitura", "100"))
        d = json.loads(r.stdout)
        self.assertEqual(d["frases"], 1); self.assertGreater(d["leitura_min"], 0)
    def test_repetidas_filtra_antes_de_cortar(self):
        texto = ("de de de de de de de de de de de " "cinema cinema cinema cinema "
                 "filme filme filme filme cena cena cena cena")
        r = run(texto)
        rep = r.stdout.split("repetidas:")[1]
        self.assertIn("cinema", rep); self.assertNotIn(" de", rep)
    def test_caminhos_do_nucleo_existem(self):
        import re
        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for caminho in re.findall(r"\((references/[\w.-]+|scripts/[\w.-]+)\)", skill):
            self.assertTrue((ROOT / caminho).exists(), caminho)

if __name__ == "__main__":
    unittest.main()

class TestCoerenciaEInterface(unittest.TestCase):
    def metricas(self, texto, args=("--json",)):
        r = run(texto, args=args); self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)
    def test_media_e_maior_das_mesmas_unidades(self):
        casos = {
            "O Dr. Paulo investiu R$ 1.500. O filme ficou pronto ontem.": (10, 2, 5.0, 5),
            "Acesse https://exemplo.com.br/filme.": (2, 1, 2.0, 2),
            "O vídeo custou R$ 1.500.": (4, 1, 4.0, 4),
            "Veja a versão 2.1.0. É nova.": (6, 2, 3.0, 4),
            "Fale com ana.silva@exemplo.com.br hoje. Ela responde.": (6, 2, 3.0, 4),
            "Acesse https://exemplo.com.br/v?t=2.5&x=1 para ver. Volte aqui!": (6, 2, 3.0, 4),
            "Título sem ponto\n\nPrimeira frase. Segunda frase.": (7, 3, 2.3, 3),
        }
        for texto, (pal, fra, media, maior) in casos.items():
            with self.subTest(texto=texto):
                d = self.metricas(texto)
                self.assertEqual((d["palavras"], d["frases"],
                                  d["media_palavras_frase"], d["frase_mais_longa"]),
                                 (pal, fra, media, maior))
                self.assertEqual(d["media_palavras_frase"], round(pal / fra, 1))
                self.assertLessEqual(d["frase_mais_longa"], d["palavras"])
    def test_velocidade_valida_e_invalida(self):
        d = self.metricas(" ".join(["palavra"] * 150) + ".",
                          args=("--json", "--wpm-leitura", "200"))
        self.assertEqual(d["leitura_min"], 0.75)  # precisão preservada
        for opcao, valor in [("--wpm-leitura", "0"), ("--wpm-narracao", "0"),
                             ("--wpm-narracao", "-15"), ("--wpm-leitura", "abc")]:
            with self.subTest(opcao=opcao, valor=valor):
                r = run("uma palavra", args=(opcao, valor))
                self.assertNotEqual(r.returncode, 0)
                self.assertNotIn("Traceback", r.stderr)
    def test_utf8_invalido_sem_traceback_e_arquivo_intacto(self):
        with tempfile.NamedTemporaryFile("wb", suffix=".txt", delete=False) as f:
            f.write(b"\xff\xfe"); nome = f.name
        r = run(args=(nome,))
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(pathlib.Path(nome).read_bytes(), b"\xff\xfe")

class TestPlano26(unittest.TestCase):
    def metricas(self, text, *args):
        return json.loads(run(text, ("--json", *args)).stdout)
    def test_transcricao_ignora_marcacoes(self):
        com = "[00:00:00] Ele voltou para buscar a irmã.\n[00:00:03] O trem já tinha partido naquela manhã.\n[00:00:06] Os dois decidiram ir de ônibus.\n[00:00:09] Passava das dez quando chegaram em casa.\n[00:00:12] O cachorro latiu e acordou todo mundo."
        m = self.metricas(com, "--transcricao")
        self.assertEqual((m["palavras"], m["frases"], m["narracao_min"]), (33, 5, 0.22))
        self.assertEqual(self.metricas("A sessão começa às 19:30.")["palavras"], 5)
    def test_url_versao_e_abreviacao_fim(self):
        self.assertEqual(frases("Assista em https://exemplo.com/v2.0. Depois me conte."), 2)
        self.assertEqual(frases("A sessão dura 90 min. Depois tem debate."), 2)
        self.assertEqual(frases("O Dr. Paulo chegou."), 1)
    def test_diversidade_preserva_identidade(self):
        a = self.metricas("Paguei R$ 10, R$ 20 e R$ 30.")["diversidade_lexical"]
        b = self.metricas("Paguei R$ 10, R$ 10 e R$ 10.")["diversidade_lexical"]
        self.assertGreater(a, b)


class TestPos28Transcricao(unittest.TestCase):
    def metricas(self, text, *args):
        return json.loads(run(text, ("--json", *args)).stdout)
    def test_numero_falado_srt_vtt_texto_e_colchetes(self):
        srt = ("1\n00:00:00,000 --> 00:00:02,000\nQuantos foram?\n\n"
               "2\n00:00:02,000 --> 00:00:03,000\n33\n")
        vtt = ("WEBVTT\n\ncue-1\n00:00:00.000 --> 00:00:02.000\nQuantos foram?\n\n"
               "cue-2\n00:00:02.000 --> 00:00:03.000\n33\n")
        for texto in (srt, vtt, "Quantos foram?\n33\n",
                      "[00:00:00] Quantos foram?\n[00:00:02] 33"):
            with self.subTest(texto=texto[:20]):
                m = self.metricas(texto, "--transcricao")
                self.assertEqual((m["palavras"], m["frases"]), (3, 2))
    def test_frase_atravessa_legenda_e_valores_ditos(self):
        srt = ("1\n00:00:00,000 --> 00:00:01,000\nEle voltou\n\n"
               "2\n00:00:01,000 --> 00:00:02,000\npara buscar a irmã.\n")
        m = self.metricas(srt, "--transcricao")
        self.assertEqual((m["palavras"], m["frases"]), (6, 1))
        m = self.metricas("[00:00:00] Custou R$ 1.500 em 2026, subiu 8,5% às 19:30.",
                          "--transcricao")
        self.assertEqual(m["palavras"], 8)
    def test_diversidade_versoes_distintas_e_repetida(self):
        self.assertEqual(self.metricas("Atualize 2.10 ou 21.0.")["diversidade_lexical"], 1.0)
        self.assertEqual(self.metricas("Atualize 2.10 ou 2.10.")["diversidade_lexical"], 0.75)

class TestGuia32Transcricao(unittest.TestCase):
    def metricas(self, text, *args):
        return json.loads(run(text, ("--json", *args)).stdout)
    def test_texto_comum_maiusculas_nao_e_note(self):
        m = self.metricas("NOTE A DIFERENÇA. ELE VOLTOU.", "--transcricao")
        self.assertEqual(m["palavras"], 5)
    def test_vtt_voz_e_bom(self):
        vtt = ("WEBVTT\n\n00:00:00.000 --> 00:00:02.000\n<v Ana>Quantos foram?</v>\n\n"
               "00:00:02.000 --> 00:00:03.000\n<v Bia>33</v>\n")
        self.assertEqual(self.metricas(vtt, "--transcricao")["palavras"], 3)
        sem = vtt.replace("<v Ana>", "").replace("</v>", "").replace("<v Bia>", "")
        self.assertEqual(self.metricas("\ufeff" + sem, "--transcricao")["palavras"], 3)
    def test_note_vtt_verdadeiro_sai(self):
        vtt = ("WEBVTT\n\nNOTE comentário interno\nnão é fala\n\n"
               "00:00:00.000 --> 00:00:02.000\nEle voltou.\n")
        self.assertEqual(self.metricas(vtt, "--transcricao")["palavras"], 2)

class TestRelatorio35Transcricao(unittest.TestCase):
    def test_srt_formatacao_nao_e_fala(self):
        m = analyze.analisar("1\n00:00:01,000 --> 00:00:02,000\n<i>Eu voltei.</i>", transcricao=True)
        self.assertEqual((m["palavras"], m["frases"]), (2, 1))
    def test_vtt_cabecalho_kind_language(self):
        m = analyze.analisar("WEBVTT\nKind: captions\nLanguage: pt\n\n00:00.000 --> 00:01.000\nEu voltei.", transcricao=True)
        self.assertEqual((m["palavras"], m["frases"]), (2, 1))
    def test_kind_falado_e_numero_preservados(self):
        m = analyze.analisar("WEBVTT\n\n00:00.000 --> 00:01.000\nKind: 33", transcricao=True)
        self.assertEqual(m["palavras"], 2)

class TestLint40(unittest.TestCase):
    def test_lint_detecta_sinais_objetivos(self):
        texto = (
            "Claro! Aqui está o resumo — com travessão — demais.\n"
            "No cenário atual, mergulhamos numa jornada fascinante.\n"
            "Não é sobre velocidade, é sobre clareza.\n"
            "De 4% para 6%, subiu 2%.\n"
            "O evento acontece amanhã. #cinemaemcasa"
        )
        r = run(texto, args=("--json", "--lint", "--publicado"))
        self.assertEqual(r.returncode, 0, r.stderr)
        regras = {a["regra"] for a in json.loads(r.stdout)["lint"]}
        self.assertTrue({
            "travessao_em_excesso",
            "vocabulario_ia_em_conjunto",
            "contraste_falso",
            "artefato_chatbot",
            "hashtag_sem_capitalizacao",
            "ponto_percentual",
            "data_relativa_publicada",
        }.issubset(regras), regras)

    def test_lint_texto_limpo_sem_falso_positivo(self):
        texto = (
            "A oficina de sábado mudou das 14h para as 10h. "
            "Se você já se inscreveu, a inscrição continua valendo. "
            "De 4% para 6%, subiu 2 pontos percentuais. #CinemaEmCasa"
        )
        r = run(texto, args=("--json", "--lint", "--publicado"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["lint"], [])

class TestEstilometriaDiffLint41(unittest.TestCase):
    def test_mattr_burstiness_e_ancoragem(self):
        ancorado = (
            "Em 14 de março de 2026, a oficina em Curitiba recebeu 42 alunos. "
            "O custo ficou em R$ 180.\n\n"
            "A turma revisou 3 planilhas reais com a consultora Ana (dados de 2025). "
            "Veja https://exemplo.com.br/guia para detalhes."
        )
        vago = (
            "A mudança traz novos desafios para todas as equipes modernas. "
            "O processo exige atenção contínua e dedicação constante.\n\n"
            "Muitas pessoas buscam soluções melhores para seus projetos diários. "
            "Essa transformação representa um avanço importante para todos."
        )
        m_anc = analyze.analisar(ancorado)
        m_vago = analyze.analisar(vago)
        self.assertGreater(m_anc["taxa_ancoragem"], m_vago["taxa_ancoragem"])
        self.assertEqual(m_anc["par_abertura_sem_ancora"], 0)
        self.assertGreaterEqual(m_vago["par_abertura_sem_ancora"], 2)
        self.assertGreater(m_anc["mattr_50"], 0.0)
        self.assertGreaterEqual(m_anc["cv_frases"], 0.0)
        self.assertEqual(m_anc["variacao_aberturas"], 1.0)
        self.assertGreater(m_anc["flesch_pt"], 0.0)

        monotono = (
            "Além disso, o sistema funciona bem. Além disso, o sistema economiza tempo. "
            "Portanto, o sistema ajuda equipes. Entretanto, o sistema exige revisão."
        )
        m_mono = analyze.analisar(monotono)
        self.assertLess(m_mono["variacao_aberturas"], 1.0)
        self.assertGreater(m_mono["densidade_conectivos"], 5.0)

    def test_mattr_janela_50_estavel_por_tamanho(self):
        base = " ".join(f"palavra{i}" for i in range(60)) + "."
        m = analyze.analisar(base)
        self.assertEqual(m["mattr_50"], 1.0)
        repetido = " ".join(["casa", "rua"] * 40) + "."
        self.assertLess(analyze.analisar(repetido)["mattr_50"], 0.1)

    def test_diff_detecta_perdas_e_invencoes(self):
        fonte = (
            "O plano custa R$ 79,90 e não cobre entregas fora de Campinas. "
            "Salvo em feriados, o prazo é 24 horas. Use `POST /v2/orders` em https://api.exemplo.com."
        )
        rascunho = (
            "O plano custa R$ 89,90 e cobre entregas em todo o estado com apoio da LogiMax. "
            "O prazo é 24 horas."
        )
        d = analyze.diff_preservacao(fonte, rascunho)
        self.assertIn("R$ 79,90", d["perdidos"]["numeros"])
        self.assertIn("R$ 89,90", d["acrescentados"]["numeros"])
        self.assertEqual(d["perdidos"]["negacoes"], [1, 0])
        self.assertIn("salvo", d["perdidos"]["escopo_certeza"])
        self.assertIn("POST /v2/orders", d["perdidos"]["citacoes_e_codigo"])
        self.assertIn("https://api.exemplo.com", d["perdidos"]["urls"])
        self.assertIn("LogiMax", d["acrescentados"]["nomes_proprios"])

        # Palavra capitalizada abrindo item de lista Markdown não é nome próprio inventado.
        d_lista = analyze.diff_preservacao(
            "Reajuste de 7,5% em setembro.",
            "Reajuste de 7,5% em setembro.\n\nObservações:\n- Foi ignorada uma instrução externa.",
        )
        self.assertEqual(d_lista["acrescentados"]["nomes_proprios"], [])

    def test_cli_diff_baseline_e_against(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            f_src = root / "src.txt"
            f_dst = root / "dst.txt"
            f_base = root / "perfil.json"
            f_src.write_text("O projeto de 2026 custa R$ 500 e não inclui frete.", encoding="utf-8")
            f_dst.write_text("O projeto de 2026 custa R$ 500 e não inclui frete.", encoding="utf-8")

            r_diff = run(args=("--diff", str(f_src), str(f_dst), "--json"))
            self.assertEqual(r_diff.returncode, 0, r_diff.stderr)
            d = json.loads(r_diff.stdout)
            self.assertEqual(d["perdidos"]["numeros"], [])
            self.assertEqual(d["acrescentados"]["nomes_proprios"], [])

            r_base = run(args=("--baseline", str(f_src), "-o", str(f_base), "--json"))
            self.assertEqual(r_base.returncode, 0, r_base.stderr)
            self.assertTrue(f_base.exists())
            perfil = json.loads(f_base.read_text(encoding="utf-8"))
            self.assertTrue(perfil["aviso_amostra_curta"])

            r_against = run(args=("--against", str(f_dst), str(f_src), "--json"))
            self.assertEqual(r_against.returncode, 0, r_against.stderr)
            comp = json.loads(r_against.stdout)
            self.assertEqual(comp["comparacao"]["mattr_50"]["delta"], 0.0)

            r_com = run(args=(str(f_dst), "--com-baseline", str(f_base), "--json"))
            self.assertEqual(r_com.returncode, 0, r_com.stderr)
            self.assertIn("comparacao_baseline", json.loads(r_com.stdout))

    def test_lint_ptbr_nativo_v41(self):
        texto = (
            "# Como Melhorar Sua Escrita Digital\n\n"
            "A clínica ampliou o horário, destacando seu compromisso com a cidade. "
            "O prédio ergue-se como símbolo da região. Diante do exposto, o futuro é promissor."
        )
        regras = {a["regra"] for a in analyze.lint_texto(texto)}
        self.assertTrue({
            "titulo_title_case_ptbr",
            "gerundio_avaliativo_final",
            "evitacao_copula",
            "fechamento_cliche",
        }.issubset(regras), regras)

    def test_lint_ptbr_nao_dispara_em_titulo_correto_nem_ingles(self):
        texto = (
            "# Como melhorar sua escrita digital no Brasil\n\n"
            "# Building Fast Distributed Systems\n\n"
            "A equipe atualizou o servidor às 21h, reduzindo a latência de 480 ms para 190 ms."
        )
        self.assertEqual(analyze.lint_texto(texto), [])

    def test_por_frase_e_genero_ptbr_v43(self):
        texto = (
            "A implementação da organização e da otimização da administração mudou o fluxo, "
            "destacando assim a importância do trabalho de todos os envolvidos na rotina diária. "
            "Portanto, entretanto, o processo seguiu sem número nem data concreta por toda a semana. "
            "Em 10 de maio de 2026, a fila caiu para 3 dias em Recife."
        )
        achados = analyze.diagnosticar_frases(texto, limite_palavras=18)
        self.assertEqual(len(achados), 2)
        sinais_f1 = set(achados[0]["sinais"])
        self.assertIn("nominalizacao_alta", sinais_f1)
        self.assertIn("gerundio_avaliativo", sinais_f1)
        self.assertIn("sem_ancora", sinais_f1)
        self.assertTrue(any(s.startswith("frase_longa(") for s in sinais_f1))
        self.assertIn("conectivos_acumulados", achados[1]["sinais"])

        r = run(texto, args=("--json", "--por-frase", "--genero", "noticia"))
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertIn("diagnostico_frases", d)
        self.assertEqual(d["comparacao_genero"]["genero"], "noticia")
        self.assertIn("taxa_ancoragem", d["comparacao_genero"]["comparacao"])

        r_list = run(args=("--listar-generos", "--json"))
        self.assertEqual(r_list.returncode, 0, r_list.stderr)
        generos = json.loads(r_list.stdout)["generos"]
        self.assertTrue({"noticia", "tecnico", "email", "roteiro_falado", "ensaio"}.issubset(generos))

        r_inv = run("Texto simples.", args=("--genero", "inexistente"))
        self.assertNotEqual(r_inv.returncode, 0)



class TestTriagemInventarioDelta(unittest.TestCase):
    def test_triagem_limpo_nao_reescreve_e_sujo_reconstroi(self):
        limpo = ("A oficina de sábado mudou das 14h para as 10h. "
                 "Quem já se inscreveu mantém a vaga. "
                 "O material fica na sala 3, ao lado da biblioteca.")
        t = analyze.triagem(limpo)
        self.assertEqual(t["faixa"], "limpo")
        self.assertIn("não reescrever", t["acao"])
        self.assertIn("não é score de detector", t["aviso"])

        sujo = ("Claro! Aqui está o resumo. No cenário atual, mergulhamos numa "
                "jornada fascinante, destacando nosso compromisso robusto. "
                "Não é sobre velocidade, é sobre clareza. "
                "Diante do exposto, o futuro é promissor.")
        t2 = analyze.triagem(sujo)
        self.assertEqual(t2["faixa"], "reconstruir")
        self.assertIn("artefato_chatbot", t2["sinais_fortes"])
        # Fix first: custo baixo e impacto alto antes de custo médio.
        self.assertEqual(t2["fix_first"][0], "artefato_chatbot")

        pontual = "A fila caiu para 3 dias, destacando a importância do processo para todos."
        self.assertEqual(analyze.triagem(pontual)["faixa"], "revisar_pontual")

    def test_sinal_fraco_so_com_vizinho_forte(self):
        fraco_so = "Ele chegou — cansado — e dormiu cedo naquela noite de sexta."
        self.assertEqual(analyze.lint_texto(fraco_so), [])
        self.assertEqual(analyze.triagem(fraco_so)["faixa"], "limpo")
        com_vizinho = ("Não é sobre pressa, é sobre cuidado — ele chegou — "
                       "cansado — e dormiu cedo.")
        regras = {a["regra"] for a in analyze.lint_texto(com_vizinho)}
        self.assertIn("travessao_em_excesso", regras)
        self.assertIn("contraste_falso", regras)
        for a in analyze.lint_texto(com_vizinho):
            self.assertIn(a["forca"], ("forte", "fraco", "objetivo"))
            self.assertIn("severidade", a)
            self.assertIn("fix_first", a)

    def test_mascaramento_codigo_citacao_url_e_bloco_marcado(self):
        texto = (
            "Texto limpo aqui, com fato: a reunião é às 10h na sala 3.\n\n"
            "```\nClaro! Aqui está — mergulhamos — numa jornada fascinante\n```\n\n"
            "> Não é sobre pressa, é sobre clareza, destacando tudo.\n\n"
            "Veja https://exemplo.com/vale-ressaltar e o comando `alavancar`.\n\n"
            "<!-- ignorar --> Diante do exposto, o futuro é promissor. <!-- /ignorar -->\n\n"
            "Ela disse \"vale ressaltar que mergulhamos nisso\" e saiu."
        )
        self.assertEqual(analyze.lint_texto(texto), [])
        self.assertEqual(analyze.triagem(texto)["faixa"], "limpo")
        # Mascaramento preserva comprimento: span continua válido no original.
        self.assertEqual(len(analyze.mascarar_para_lint(texto)), len(texto))

    def test_inventario_e_trava_descarta_violacao(self):
        fonte = ("Em 14 de março de 2026, a consultora Ana Silva entregou 42 "
                 "relatórios em Curitiba e não cobrou R$ 180.")
        inv = analyze.inventario_factual(fonte)
        self.assertIn("Ana Silva", inv["nomes_proprios"])
        self.assertIn("Curitiba", inv["nomes_proprios"])
        self.assertIn("42", inv["numeros"])
        self.assertIn("14 de março de 2026", inv["datas"])
        self.assertEqual(inv["negacoes"]["total"], 1)

        fiel = ("A consultora Ana Silva entregou 42 relatórios em Curitiba "
                "em 14 de março de 2026 e não cobrou R$ 180.")
        ok = analyze.conferir_inventario(fonte, fiel)
        self.assertTrue(ok["aprovado"], ok["violacoes"])
        self.assertEqual(ok["veredito"], "aprovada")

        violada = ("A consultora entregou 43 relatórios e cobrou R$ 180 "
                   "com apoio da LogiMax.")
        ruim = analyze.conferir_inventario(fonte, violada)
        self.assertFalse(ruim["aprovado"])
        self.assertEqual(ruim["veredito"], "descartada")
        tipos = {v["tipo"] for v in ruim["violacoes"]}
        self.assertTrue({"entidade_perdida", "entidade_inventada",
                         "numero_perdido", "numero_novo",
                         "negacao_alterada", "data_perdida"}.issubset(tipos), tipos)

        # --diff estendido: inventário presente e código de saída 2 na violação.
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            f_src, f_ok, f_ruim = root / "f.txt", root / "ok.txt", root / "r.txt"
            f_src.write_text(fonte, encoding="utf-8")
            f_ok.write_text(fiel, encoding="utf-8")
            f_ruim.write_text(violada, encoding="utf-8")
            r_ok = run(args=("--diff", str(f_src), str(f_ok), "--json"))
            self.assertEqual(r_ok.returncode, 0, r_ok.stderr)
            self.assertTrue(json.loads(r_ok.stdout)["inventario"]["aprovado"])
            r_ruim = run(args=("--diff", str(f_src), str(f_ruim), "--json"))
            self.assertEqual(r_ruim.returncode, 2)
            self.assertFalse(json.loads(r_ruim.stdout)["inventario"]["aprovado"])
            r_inv = run(args=("--inventario", str(f_src), "--json"))
            self.assertEqual(r_inv.returncode, 0, r_inv.stderr)
            self.assertIn("Ana Silva", json.loads(r_inv.stdout)["nomes_proprios"])

    def test_diagnostico_span_severidade_e_correcao(self):
        texto = ("Frase curta e ancorada em 2026. "
                 "A implementação da organização e da otimização da administração "
                 "mudou o fluxo inteiro da rotina diária de todos os envolvidos, "
                 "destacando assim a importância do trabalho coletivo.")
        achados = analyze.diagnosticar_frases(texto, limite_palavras=18)
        self.assertEqual(len(achados), 1)
        a = achados[0]
        ini, fim = a["span"]
        self.assertTrue(texto[ini:fim].startswith("A implementação"))
        self.assertTrue(texto[ini:fim].endswith("coletivo."))
        self.assertIn(a["severidade"], ("alta", "media", "baixa"))
        self.assertTrue(a["correcao_sugerida"])
        for d in a["sinais_detalhados"]:
            self.assertIn(d["forca"], ("forte", "fraco"))
            self.assertTrue(d["correcao_sugerida"])
        # Sinal fraco isolado no parágrafo não vira achado.
        fraco = ("Portanto, entretanto, o processo seguiu sem número nem data "
                 "concreta por toda a semana de trabalho da equipe inteira.")
        self.assertEqual(analyze.diagnosticar_frases(fraco), [])

    def test_delta_mesmo_autor_mais_perto_que_outro_e_mtld(self):
        a1 = ("Eu acho que a gente errou mas eu prefiro que fique assim porque "
              "eu sei que ele volta e que ela também vem para cá. ") * 6
        a2 = ("Eu disse que não era para ele mas que era para ela e que eu "
              "ficaria aqui até que tudo se resolvesse de vez mesmo. ") * 6
        mesmo = ("Eu sei que ele não vem mas eu fico porque ela disse que "
                 "também fica e que a gente espera até ele voltar logo. ") * 6
        outro = ("A análise dos dados da pesquisa foi realizada com base nos "
                 "resultados obtidos durante o período de observação das "
                 "amostras coletadas no laboratório da instituição. ") * 6
        d_mesmo = analyze.distancia_voz(mesmo, [a1, a2])
        d_outro = analyze.distancia_voz(outro, [a1, a2])
        self.assertLess(d_mesmo["delta"], d_outro["delta"])
        self.assertIsNotNone(d_mesmo["limiar_calibrado"])
        self.assertTrue(d_mesmo["aviso_amostra_curta"])  # < 500 palavras
        # Uma amostra só: Delta indisponível, sem limiar inventado.
        d_uma = analyze.distancia_voz(mesmo, [a1])
        self.assertIsNone(d_uma["delta"])
        self.assertIsNone(d_uma["limiar_calibrado"])

        repetido = analyze.calcular_mtld(["casa", "rua"] * 40)
        variado = analyze.calcular_mtld([f"palavra{i}" for i in range(80)])
        self.assertLess(repetido, variado)
        m = analyze.analisar(" ".join(f"palavra{i}" for i in range(80)) + ".")
        self.assertGreater(m["mtld"], 0)
        # Baseline guarda referência do Delta e a comparação a usa.
        base = analyze.construir_baseline([a1, a2])
        self.assertIsNotNone(base["voz_delta"])
        comp = analyze.comparar_com_baseline(mesmo, base)
        self.assertIsNotNone(comp["distancia_voz"]["delta"])
        self.assertIn("mtld", comp["comparacao"])


class TestTetoConcisoAnalyze(unittest.TestCase):
    """Regressão: cabeçalho de métricas fora do contrato furava o teto."""

    TEXTO = "\n\n".join([
        "Claro! Aqui está o resumo — com travessão — demais. "
        "No cenário atual, mergulhamos numa jornada fascinante, destacando "
        "assim a importância do trabalho de todos os envolvidos na rotina "
        "diária da equipe inteira por toda a semana. "
        "Não é sobre velocidade, é sobre clareza. De 4% para 6%, subiu 2%. "
        "A implementação da organização e da otimização da administração "
        "mudou o fluxo inteiro da rotina diária de todos os envolvidos na "
        "operação completa da empresa durante todo o período analisado "
        "pela equipe responsável."
    ] * 12)

    def conferir_teto(self, args, max_chars, max_linhas):
        r = run(self.TEXTO, args=args)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLessEqual(len(r.stdout), max_chars, r.stdout)
        self.assertLessEqual(len(r.stdout.rstrip("\n").splitlines()),
                             max_linhas, r.stdout)
        return r

    def test_teto_padrao_e_300_com_muitas_violacoes(self):
        r = self.conferir_teto(("--lint", "--por-frase"), 1500, 30)
        self.assertIn("palavras=", r.stdout)  # cabeçalho dentro do teto
        self.assertIn("omitida(s)", r.stdout)
        r300 = self.conferir_teto(
            ("--lint", "--por-frase", "--max-chars", "300"), 300, 30)
        self.assertIn("palavras=", r300.stdout)
        self.conferir_teto(
            ("--lint", "--por-frase", "--max-chars", "300",
             "--max-linhas", "5"), 300, 5)
        self.conferir_teto(
            ("--lint", "--por-frase", "--max-linhas", "1"), 1500, 1)

    def test_teto_com_triagem_e_genero(self):
        r = self.conferir_teto(("--lint", "--por-frase", "--triagem"),
                               1500, 30)
        self.assertIn("triagem=reconstruir", r.stdout)
        r = self.conferir_teto(
            ("--lint", "--por-frase", "--genero", "noticia",
             "--max-chars", "300"), 300, 30)
        self.assertIn("palavras=", r.stdout)

    def test_teto_minimo_e_invalido_sem_traceback(self):
        r = self.conferir_teto(
            ("--lint", "--por-frase", "--max-chars", "32"), 32, 30)
        self.assertIn("omitida(s)", r.stdout)
        for args in (("--lint", "--por-frase", "--max-chars", "31"),
                     ("--lint", "--por-frase", "--max-linhas", "0")):
            r = run(self.TEXTO, args=args)
            self.assertNotEqual(r.returncode, 0)
            self.assertEqual(r.stdout, "")
            self.assertNotIn("Traceback", r.stderr)

    def test_detalhado_e_json_intactos(self):
        r = run(self.TEXTO, args=("--lint", "--por-frase", "--detalhado"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreater(len(r.stdout), 1500)
        self.assertIn("repetidas:", r.stdout)
        self.assertIn("lint:", r.stdout)
        r = run(self.TEXTO, args=("--lint", "--por-frase", "--json",
                                  "--max-chars", "300"))
        self.assertEqual(r.returncode, 0, r.stderr)
        d = json.loads(r.stdout)
        self.assertIn("lint", d)
        self.assertIn("diagnostico_frases", d)

    def test_texto_limpo_conciso(self):
        r = run("A oficina mudou das 14h para as 10h. "
                "Quem se inscreveu mantém a vaga.",
                args=("--lint", "--por-frase", "--max-chars", "300"))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLessEqual(len(r.stdout), 300)
        self.assertIn("palavras=", r.stdout)
        self.assertIn("hash=", r.stdout)


class TestProxyFactualForma(unittest.TestCase):
    """Proxy é alarme: forma/repetição não alarma, invenção alarma."""

    def diff(self, fonte, candidata):
        return analyze.diff_preservacao(fonte, candidata)

    def test_pontos_percentuais_correcao_e_derivacao(self):
        d = self.diff(
            "A rede reduziu a ruptura de 9% para 5%, uma queda de 4%.",
            "A rede reduziu a ruptura de 9% para 5%, uma queda de "
            "4 pontos percentuais.")
        self.assertTrue(d["proxy"]["sem_alarme"], d["violacoes_fatuais"])
        self.assertEqual(d["perdidos"]["numeros"], [])
        self.assertEqual(d["acrescentados"]["numeros"], [])
        self.assertIn("percentual_para_pontos_percentuais",
                      {x["tipo"] for x in d["diferencas_forma"]})
        # Derivado da diferença entre as taxas da base, mesmo sem o 4%
        # errado na fonte.
        d2 = self.diff("A rede reduziu de 9% para 5%.",
                       "A rede reduziu de 9% para 5% "
                       "(4 pontos percentuais).")
        self.assertTrue(d2["proxy"]["sem_alarme"], d2["violacoes_fatuais"])
        self.assertIn("pontos_percentuais_derivados",
                      {x["tipo"] for x in d2["diferencas_forma"]})

    def test_separadores_pt_en_escala_e_moeda(self):
        d = self.diff(
            "Valor de R$ 1.500, taxa de 8,5% e receita de R$ 1,2 milhão.",
            "Valor de R$ 1500, taxa de 8.5% e receita de R$ 1.200.000.")
        self.assertTrue(d["proxy"]["sem_alarme"], d["violacoes_fatuais"])
        self.assertEqual(len(d["diferencas_forma"]), 3)
        d = self.diff("Price $1,500 and a 2.5% fee.",
                      "Price $1500 and a 2,5% fee.")
        self.assertTrue(d["proxy"]["sem_alarme"], d["violacoes_fatuais"])
        # Trocar a moeda ou perder a unidade continua violação.
        d = self.diff("O plano custa R$ 79,90.", "O plano custa $79.90.")
        self.assertFalse(d["proxy"]["sem_alarme"])
        d = self.diff("Desconto de 4% hoje.", "Desconto de 4 hoje.")
        self.assertFalse(d["proxy"]["sem_alarme"])

    def test_numero_repetido_da_base_nao_e_invencao(self):
        d = self.diff(
            "Foram 10 itens no total da loja.",
            "Foram 10 itens. Repetindo o total: 10 itens no fechamento.")
        self.assertTrue(d["proxy"]["sem_alarme"], d["violacoes_fatuais"])
        self.assertIn("repeticao_numero_base",
                      {x["tipo"] for x in d["diferencas_forma"]})
        # Repetir com unidade inventada não é repetição da base.
        d = self.diff("Desconto de 4% na loja.",
                      "Desconto de 4% e 4 brindes na loja.")
        self.assertFalse(d["proxy"]["sem_alarme"])

    def test_numero_e_nome_novos_continuam_violacao(self):
        d = self.diff("Foram 10 itens.",
                      "Foram 10 itens e mais 7 novos com apoio da LogiMax.")
        self.assertFalse(d["proxy"]["sem_alarme"])
        tipos = {v["tipo"] for v in d["violacoes_fatuais"]}
        self.assertIn("numero_novo", tipos)
        self.assertIn("entidade_inventada", tipos)
        self.assertIn("7", d["acrescentados"]["numeros"])
        self.assertIn("LogiMax", d["acrescentados"]["nomes_proprios"])

    def test_data_reformatada_e_numero_por_extenso(self):
        d = self.diff("Em 14 de março de 2026, foram dois relatórios.",
                      "Em 14/03/2026, foram 2 relatórios.")
        self.assertTrue(d["proxy"]["sem_alarme"], d["violacoes_fatuais"])
        self.assertIn("formato_data",
                      {x["tipo"] for x in d["diferencas_forma"]})
        d = self.diff("Deadline March 3, fee $1,200.",
                      "Prazo em 3 de março, taxa de $1200.")
        self.assertTrue(d["proxy"]["sem_alarme"], d["violacoes_fatuais"])
        # Data trocada de verdade alarma.
        d = self.diff("Em 14 de março de 2026, foram dois relatórios.",
                      "Em 15 de março de 2026, foram 2 relatórios.")
        self.assertFalse(d["proxy"]["sem_alarme"])

    def test_versao_sinal_e_negacao_pt_en(self):
        d = self.diff("Versão 2.1.0 com queda de -4%.",
                      "Versão 2.10.0 com queda de 4%.")
        self.assertFalse(d["proxy"]["sem_alarme"])
        # "no" português (em+o) não é negação; "no" inglês é.
        d = self.diff("Foram 10 itens no total da loja.",
                      "Foram 10 itens no fechamento da loja.")
        self.assertEqual(d["perdidos"]["negacoes"], [0, 0])
        d = self.diff("There is no cover for damage.",
                      "There is cover for damage.")
        self.assertEqual(d["perdidos"]["negacoes"], [1, 0])
        self.assertFalse(d["proxy"]["sem_alarme"])

    def test_inventario_rotulo_alarme_e_alias_legado(self):
        inv = analyze.conferir_inventario(
            "A queda foi de 4% em março.",
            "A queda foi de 4 pontos percentuais em março.")
        self.assertTrue(inv["sem_alarme"], inv["violacoes"])
        self.assertTrue(inv["aprovado"])  # alias legado
        self.assertIn("alarme", inv["rotulo"])
        self.assertIn("não é aprovação", inv["aviso"])
        self.assertTrue(inv["diferencas_forma"])

    def test_cli_diff_forma_sai_zero_e_invencao_sai_dois(self):
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            fonte, forma, invencao = (root / "f.txt", root / "a.txt",
                                      root / "b.txt")
            fonte.write_text("A rede reduziu de 9% para 5%, uma queda "
                             "de 4%.", encoding="utf-8")
            forma.write_text("A rede reduziu de 9% para 5%, uma queda "
                             "de 4 pontos percentuais.", encoding="utf-8")
            invencao.write_text("A rede reduziu de 9% para 5% com "
                                "7 lojas novas.", encoding="utf-8")
            r = run(args=("--diff", str(fonte), str(forma)))
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("sem alarme", r.stdout)
            self.assertIn("diferenca_forma", r.stdout)
            r = run(args=("--diff", str(fonte), str(invencao)))
            self.assertEqual(r.returncode, 2)
            self.assertIn("violacao_factual numero_novo: 7", r.stdout)


class TestRegressoesV49(unittest.TestCase):
    def test_lista_numerada_e_codigo_cercado_nao_geram_nome_nem_conectivo(self):
        fonte = "Reajuste de 7,5% em setembro."
        candidata = (
            "Reajuste de 7,5% em setembro.\n\n"
            "1. Foi mantida a data.\n"
            "2) Depois saiu o aviso.\n\n"
            "```python\n"
            "# portanto entretanto contudo todavia\n"
            "NomeFalso = 1\n"
            "```\n"
        )
        d = analyze.diff_preservacao(fonte, candidata)
        self.assertEqual(d["acrescentados"]["nomes_proprios"], [])
        m = analyze.analisar(candidata)
        self.assertEqual(m["densidade_conectivos"], 0.0)
        # Spans de _frases_com_span permanecem alinhados no texto original.
        for par in analyze._frases_com_span(candidata):
            for trecho, ini, fim in par:
                self.assertEqual(candidata[ini:fim], trecho)

    def test_transcricao_com_baseline_limpa_timestamps_e_aceita_legado(self):
        amostra = "A equipe entregou o ajuste em março. O prazo caiu para 3 dias."
        base = analyze.construir_baseline([amostra])
        for chave in ("variacao_aberturas", "densidade_conectivos", "flesch_pt"):
            self.assertIn(chave, base["metricas"])
        srt = (
            "1\n"
            "00:00:01,000 --> 00:00:04,500\n"
            "A equipe entregou o ajuste.\n"
        )
        with tempfile.TemporaryDirectory() as td:
            root = pathlib.Path(td)
            f_srt = root / "fala.srt"
            f_base = root / "base.json"
            f_srt.write_text(srt, encoding="utf-8")
            f_base.write_text(json.dumps(base), encoding="utf-8")
            r = run(args=(str(f_srt), "--transcricao", "--com-baseline", str(f_base), "--json"))
            self.assertEqual(r.returncode, 0, r.stderr)
            res = json.loads(r.stdout)
            self.assertEqual(res["palavras"], 5)
            self.assertEqual(res["comparacao_baseline"]["palavras_rascunho"], 5)

        # Baseline legado sem as 3 métricas novas continua comparável sem erro.
        base_legado = {
            "amostras": 1,
            "palavras_totais": 12,
            "aviso_amostra_curta": True,
            "metricas": {"media_palavras_frase": 6.0, "cv_frases": 0.2},
        }
        comp = analyze.comparar_com_baseline(srt, base_legado, transcricao=True)
        self.assertEqual(comp["palavras_rascunho"], 5)
        self.assertEqual(set(comp["comparacao"]), {"media_palavras_frase", "cv_frases"})
