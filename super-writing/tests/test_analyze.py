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
