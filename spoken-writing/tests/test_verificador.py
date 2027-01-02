"""Testes do verificador determinístico, linter de adaptadores e eval."""
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "verificar_falado.py"
EVAL = ROOT / "tests" / "eval_spoken_writing.py"
sys.path.insert(0, str(ROOT / "scripts"))
from verificar_falado import (  # noqa: E402
    CAMPOS_INV,
    duracao_faixa,
    validar_inventario_falado,
    verificar,
    verificar_adaptador,
)


def tipos(texto, **kw):
    return {a["tipo"]: a["severidade"] for a in verificar(texto, **kw)}


def tipos_motor(texto, motor, **kw):
    return {a["tipo"]: a["severidade"] for a in verificar_adaptador(texto, motor, **kw)}


class TestVerificador(unittest.TestCase):
    def test_abaixo_nao_implica_tela(self):
        self.assertEqual(tipos("A taxa ficou abaixo da meta.", sem_tela=True), {})
        self.assertEqual(tipos("Consulte a tabela abaixo.", sem_tela=True)["referencia-visual"], "erro")

    def test_texto_vazio_ou_apenas_tag(self):
        self.assertEqual(tipos("  ")["texto-vazio"], "erro")
        self.assertEqual(tipos_motor("[pause]", "elevenlabs-v3")["texto-vazio"], "erro")

    def test_estrutura_ssml_nao_consume_orcamento_expressivo(self):
        marcado = "<speak><p><s>Olá.</s></p></speak>"
        self.assertEqual(tipos_motor(marcado, "google-cloud", texto_limpo="Olá."), {})
        excesso = '[pause] [pause] [pause] Agora.'
        self.assertIn("excesso-tags", tipos_motor(excesso, "elevenlabs-v3"))

    def test_texto_limpo_sem_erro(self):
        texto = ("O evento bateu recorde de público. Segundo a organização, "
                 "foram mil duzentos e cinquenta inscritos.")
        erros = [a for a in verificar(texto) if a["severidade"] == "erro"]
        self.assertEqual(erros, [])

    def test_marcacao_vazada_e_erro(self):
        for amostra in (
            "Texto. <break time='1s'/> Continua.",
            "Texto. [long pause] Continua.",
            "<p>Olá.</p> <s>Tudo bem?</s>",
            "Olá <gasp> cuidado <cough> agora <sigh>.",
            "Ele disse [screaming] pare agora.",
            "A empresa /ˈɡuːɡəl/ anunciou.",
        ):
            self.assertEqual(tipos(amostra).get("marcacao-vazada"), "erro", amostra)

    def test_numero_nao_expandido(self):
        for amostra in (
            "Custa R$ 49,90 e caiu 0,5% às 21h.",
            "Custou US$ 50 e € 20.",
            "A reunião é às 14:30.",
            "O evento acontece em 12/05/2026.",
            "Ficou em 1º lugar na 2ª etapa.",
        ):
            self.assertEqual(tipos(amostra).get("numero-nao-expandido"), "erro", amostra)

    def test_mascaramento_sem_cascata(self):
        self.assertEqual(list(tipos("Custa R$ 49,90.").keys()), ["numero-nao-expandido"])
        self.assertEqual(list(tipos("Isso é **muito importante** aqui.").keys()), ["artefato-visual"])
        self.assertEqual(list(tipos("Acesse https://exemplo.com/a?x=1&y=2 agora.").keys()), ["artefato-visual"])

    def test_referencia_visual_sem_tela(self):
        texto = "Clique aqui e veja o link abaixo."
        self.assertEqual(tipos(texto)["referencia-visual"], "aviso")
        self.assertEqual(
            tipos(texto, sem_tela=True)["referencia-visual"], "erro")

    def test_sigla_crua_e_caixa_alta_ptbr(self):
        self.assertIn("sigla-crua", tipos("O IBGE divulgou o índice."))
        self.assertNotIn("sigla-crua", tipos("A NASA confirmou o lançamento."))
        for sigla in ("B2B", "G20", "MP3", "5G", "CNH"):
            self.assertIn("sigla-crua", tipos(f"Uso de {sigla} hoje."), sigla)
        t = tipos("ATENÇÃO PESSOAL NÃO FAÇA ISSO.")
        self.assertEqual(t.get("caixa-alta-cota"), "aviso")
        self.assertNotIn("sigla-crua", t)

    def test_artefato_visual_e_ano_sem_falso_positivo(self):
        self.assertEqual(tipos("- primeiro item\n- segundo item")["artefato-visual"], "erro")
        self.assertEqual(tipos("> citação\nUse `cmd` e _itálico_.")["artefato-visual"], "erro")
        self.assertNotIn("artefato-visual", tipos("2025. Foi um ano difícil."))

    def test_ritmo_uniforme_curto_e_multiplo(self):
        self.assertEqual(tipos("Ele chegou. Ele entrou. Ele saiu.")["ritmo-uniforme"], "aviso")
        txt = (
            "Ele chegou. Ele entrou. Ele saiu. "
            "Depois de uma longa espera silenciosa naquela sala cheia de caixas antigas. "
            "Ela abriu. Ela olhou. Ela fechou."
        )
        achados = [a for a in verificar(txt) if a["tipo"] == "ritmo-uniforme"]
        self.assertEqual(len(achados), 2)

    def test_frase_longa_e_bloco_longo(self):
        texto = " ".join(["palavra"] * 40) + "."
        self.assertEqual(tipos(texto)["frase-longa"], "aviso")
        bloco = " ".join(["A casa ficava no fim da rua estreita."] * 20)
        self.assertEqual(tipos(bloco)["bloco-longo"], "aviso")
        quebrado = bloco.replace(". ", ".\n\n", 10)
        self.assertNotIn("bloco-longo", tipos(quebrado))

    def test_duracao_e_faixa(self):
        curta, longa = duracao_faixa(" ".join(["palavra"] * 150))
        self.assertLess(curta, longa)
        self.assertEqual(duracao_faixa(""), (0, 0))


class TestAdaptadorEInventario(unittest.TestCase):
    def test_notas_ficam_fora_da_locucao_em_todas_as_versoes(self):
        texto = "A inscrição termina hoje.\nNotas acompanhantes: regulamento."
        self.assertEqual(tipos(texto).get("notas-na-fala"), "erro")
        self.assertEqual(tipos_motor(texto, "muse").get("notas-na-fala"), "erro")
        ssml = "<speak><p>Notas acompanhantes: material adicional.</p></speak>"
        self.assertEqual(tipos_motor(ssml, "google-cloud").get("notas-na-fala"), "erro")
        for fala in ("Confira as notas acompanhantes.", "Notas acompanhantes do programa."):
            self.assertNotIn("notas-na-fala", tipos(fala))

    def test_pausa_dentro_da_negacao_pede_escuta(self):
        for motor, pausa in (("elevenlabs-v2", "<break time='1s'/>"),
                             ("elevenlabs-v4", "[pause]"),
                             ("google-cloud-chirp", "[pause short]"),
                             ("google-gemini-cloud", "[short pause]"),
                             ("google-gemini-api", "<long pause>")):
            with self.subTest(motor=motor):
                aviso = tipos_motor(f"Ela não {pausa} autorizou a entrada.", motor)
                self.assertEqual(aviso, {"pausa-apos-negacao": "aviso"})
                self.assertEqual(tipos_motor(f"Não. {pausa} A entrada está fechada.", motor), {})
        self.assertEqual(tipos_motor("Ela não [pause] autorizou.", "muse"),
                         {"sintaxe-incompativel": "erro"})

    def test_schema_inventario_falado(self):
        bom = [{
            "item": "nome da agência", "marca": "travado na forma",
            "literal": "NASA", "referente": "agência", "relacao": None,
            "restricao": None, "risco_sonoro": None,
        }]
        self.assertEqual(validar_inventario_falado(bom), [])
        sem_risco = [{k: v for k, v in bom[0].items() if k != "risco_sonoro"}]
        self.assertTrue(any("faltando" in e for e in validar_inventario_falado(sem_risco)))
        self.assertEqual(tipos("A NASA confirmou.", inventario=bom), {})
        self.assertEqual(tipos("A agência confirmou.", inventario=bom).get("literal-ausente"), "erro")

    def test_ssml_malformado_e_tag_desconhecida(self):
        self.assertIn("ssml-malformado", tipos_motor("<speak><p>Oi.</speak>", "google-cloud"))
        self.assertIn("sintaxe-incompativel", tipos_motor("<voz>Oi.</voz>", "muse"))
        self.assertEqual(tipos_motor('Oi.<break time="1s"/> Tudo bem?', "elevenlabs-v2"), {})

    def test_tres_rotas_google(self):
        self.assertEqual(tipos_motor("Ele <emphasis>nunca</emphasis> saiu.", "google-cloud-chirp").get("sintaxe-incompativel"), "erro")
        self.assertEqual(tipos_motor("Olá. <break time='500ms'/> [pause short] Tudo bem.", "google-cloud-chirp").get("sintaxe-mista"), "erro")
        self.assertEqual(tipos_motor("Olá. [short pause] Tudo bem.", "google-gemini-cloud"), {})
        self.assertEqual(tipos_motor("Olá. <short pause> Tudo bem.", "google-gemini-cloud").get("sintaxe-incompativel"), "erro")
        self.assertEqual(tipos_motor("Olá. <short pause> Tudo bem.", "google-gemini-api"), {})
        self.assertEqual(tipos_motor("Olá. [short pause] Tudo bem.", "google-gemini-api").get("sintaxe-incompativel"), "erro")

    def test_elevenlabs_e_muse(self):
        self.assertEqual(tipos_motor("Olá. [long pause] Fim.", "elevenlabs-v4", texto_limpo="Olá. Fim."), {})
        self.assertEqual(tipos_motor("Olá. <break time='1s'/> Fim.", "elevenlabs-v4").get("sintaxe-incompativel"), "erro")
        self.assertEqual(tipos_motor("Olá. <break time='1s'/> Fim.", "elevenlabs-v2"), {})
        self.assertEqual(tipos_motor("Olá. [laughs] Fim.", "elevenlabs-v2").get("sintaxe-incompativel"), "erro")
        self.assertEqual(tipos_motor("Olá. [short pause] Fim.", "muse").get("sintaxe-incompativel"), "erro")
        self.assertEqual(tipos_motor("Olá. Fim.", "muse", texto_limpo="Olá. Fim."), {})

    def test_orcamento_clareza_limite_e_diff_palavras(self):
        self.assertEqual(tipos_motor("Olá [pause] [sighs] [whispers] fim.", "elevenlabs-v4").get("excesso-tags"), "erro")
        self.assertEqual(tipos_motor("Foram [pause] 300 inscritos.", "elevenlabs-v4").get("linha-de-clareza"), "erro")
        self.assertNotIn("linha-de-clareza", tipos_motor("Em 2025. [long pause] Agora seguimos.", "elevenlabs-v4"))
        self.assertEqual(
            tipos_motor("Ele NUNCA saiu.", "elevenlabs-v4", texto_limpo="Ele nunca saiu."),
            {},
        )
        self.assertEqual(
            tipos_motor("Ele jamais saiu.", "elevenlabs-v4", texto_limpo="Ele nunca saiu.").get("divergencia-palavra"),
            "erro",
        )
        longo = "palavra " * 600
        self.assertEqual(tipos_motor(longo, "google-gemini-cloud").get("limite-tamanho"), "aviso")


class TestEval(unittest.TestCase):
    def test_campos_do_inventario_conferem_com_o_verificador(self):
        doc = (ROOT / "references" / "contrato-inventario.md").read_text(encoding="utf-8")
        campos = [linha.split("`")[1] for linha in doc.splitlines() if linha.startswith("| `")]
        self.assertCountEqual(campos, CAMPOS_INV)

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

    def test_eval_sem_args_sai_2(self):
        r = subprocess.run([sys.executable, str(EVAL)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 2)

    def test_eval_resumo_limpos_e_disparo(self):
        with tempfile.TemporaryDirectory() as d:
            skill = pathlib.Path(d) / "skill.json"
            disparo = pathlib.Path(d) / "disparo.json"
            skill.write_text(json.dumps({
                "ja-falavel": "O evento bateu recorde de público. Segundo a organização, foram mil duzentos e cinquenta inscritos.",
                "numero-decisivo": "Segundo a organização, foram mil duzentos e cinquenta inscritos.",
            }), encoding="utf-8")
            disparo.write_text(json.dumps({
                "Adapta esse texto para eu narrar no podcast": "spoken-writing",
                "Esse texto está com cara de IA, humaniza para postar": "human-writing",
            }), encoding="utf-8")
            r = subprocess.run([sys.executable, str(EVAL), "--com-skill", str(skill),
                                "--disparo", str(disparo)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            dados = json.loads(r.stdout)
            self.assertEqual(dados["com_skill"]["resumo"]["limpos_iguais"], 1)
            self.assertEqual(dados["com_skill"]["resumo"]["limpos_total"], 1)
            self.assertEqual(dados["disparo"]["dev"]["acertos"], 2)
            self.assertEqual(dados["disparo"]["dev"]["total"], 2)
            self.assertEqual(dados["disparo"]["held_out"]["total"], 0)


if __name__ == "__main__":
    unittest.main()
