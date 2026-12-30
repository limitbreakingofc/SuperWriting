"""Travessia local opt-in: desligado não grava, ligado grava sem conteúdo.

Implementação compartilhada pelas duas skills. Tudo em diretório temporário
com ambiente falso: nenhum teste toca o HOME real nem a pasta da skill.
"""
import contextlib
import importlib.util
import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

SKILL_DIR = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "travessia", SKILL_DIR / "scripts" / "travessia.py")
travessia = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(travessia)

EVENTO = {"skill": "skill-teste", "versao": "1.0", "rota": "escrever",
          "modulos": ["voice", "seo"], "secoes": ["voice#amostra"],
          "tokens_est": 900, "resultado": "aprovado",
          "caso_hash": "0123456789abcdef"}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        raiz = pathlib.Path(self.tmp.name)
        self.arquivo = raiz / "dados" / "travessia.jsonl"
        # Ambiente falso completo: HOME/XDG dentro do temporário.
        self.env = {"HOME": str(raiz), "XDG_DATA_HOME": str(raiz / "xdg")}
        self.env_ligado = {**self.env, travessia.ENV_LIGA: "1"}

    def cli(self, argv, env=None, stdin=""):
        saida, erro = io.StringIO(), io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(stdin)), \
                contextlib.redirect_stdout(saida), \
                contextlib.redirect_stderr(erro):
            codigo = travessia.main(argv, environ=env or self.env)
        return codigo, saida.getvalue(), erro.getvalue()


class TestOptIn(Base):
    def test_desligado_por_padrao_nao_grava_nem_cria(self):
        self.assertEqual(
            travessia.registrar(EVENTO, arquivo=self.arquivo,
                                environ=self.env),
            "desligado")
        self.assertFalse(self.arquivo.exists())
        self.assertFalse(self.arquivo.parent.exists())

    def test_env_liga_e_grava_jsonl(self):
        self.assertEqual(
            travessia.registrar(EVENTO, arquivo=self.arquivo,
                                environ=self.env_ligado),
            "registrado")
        linhas = self.arquivo.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(linhas), 1)
        gravado = json.loads(linhas[0])
        self.assertEqual(gravado["rota"], "escrever")
        self.assertEqual(gravado["modulos"], ["voice", "seo"])
        self.assertTrue(gravado["ts"].endswith("Z"))

    def test_env_com_valor_desconhecido_continua_desligado(self):
        for valor in ("0", "false", "talvez", ""):
            env = {**self.env, travessia.ENV_LIGA: valor}
            self.assertEqual(travessia.estado(env), (False, "nenhuma"))

    def test_consentimento_liga_e_desativar_desliga(self):
        codigo, saida, _ = self.cli(["ativar"])
        self.assertEqual((codigo, saida.strip()), (0, "ativado"))
        self.assertEqual(travessia.estado(self.env),
                         (True, "consentimento"))
        self.assertEqual(
            travessia.registrar(EVENTO, arquivo=self.arquivo,
                                environ=self.env),
            "registrado")
        self.cli(["desativar"])
        self.assertEqual(travessia.estado(self.env), (False, "nenhuma"))

    def test_flag_ativar_vale_so_para_a_chamada(self):
        codigo, saida, _ = self.cli(
            ["registrar", "--ativar", "--arquivo", str(self.arquivo),
             "--rota", "escrever", "--modulo", "voice",
             "--tokens-est", "10", "--resultado", "pendente"])
        self.assertEqual((codigo, saida.strip()), (0, "registrado"))
        self.assertEqual(travessia.estado(self.env), (False, "nenhuma"))
        eventos, invalidas = travessia.ler_eventos(self.arquivo)
        self.assertEqual((len(eventos), invalidas), (1, 0))
        self.assertEqual(eventos[0]["resultado"], "pendente")

    def test_padrao_fora_da_skill(self):
        padrao = travessia.caminho_padrao(self.env)
        self.assertNotIn(SKILL_DIR, padrao.parents)
        self.assertTrue(str(padrao).startswith(self.tmp.name))
        env = {**self.env, travessia.ENV_ARQUIVO: str(self.arquivo)}
        self.assertEqual(travessia.caminho_padrao(env), self.arquivo)

    def test_apagar_remove_o_registro(self):
        travessia.registrar(EVENTO, arquivo=self.arquivo,
                            environ=self.env_ligado)
        codigo, saida, _ = self.cli(
            ["apagar", "--arquivo", str(self.arquivo)])
        self.assertEqual((codigo, saida.strip()), (0, "apagado"))
        self.assertFalse(self.arquivo.exists())


class TestPrivacidade(Base):
    def test_conteudo_rejeitado_inteiro(self):
        for campo in ("texto", "conteudo", "prompt", "nome", "caso",
                      "resumo_do_usuario"):
            with self.assertRaises(travessia.ErroTravessia, msg=campo):
                travessia.registrar({**EVENTO, campo: "segredo qualquer"},
                                    arquivo=self.arquivo,
                                    environ=self.env_ligado)
        self.assertFalse(self.arquivo.exists())

    def test_texto_livre_nao_entra_como_identificador(self):
        for bruto in ({**EVENTO, "rota": "escrever o e-mail da cliente"},
                      {**EVENTO, "modulos": ["voice", "nome da pessoa"]},
                      {**EVENTO, "caso_hash": "caso da cliente x"}):
            with self.assertRaises(travessia.ErroTravessia):
                travessia.validar_evento(bruto)

    def test_validacao_de_tipos_e_resultado(self):
        for bruto in ({**EVENTO, "resultado": "mais ou menos"},
                      {**EVENTO, "tokens_est": -1},
                      {**EVENTO, "tokens_est": True},
                      {**EVENTO, "modulos": "voice"},
                      {**EVENTO, "ts": "ontem"}):
            with self.assertRaises(travessia.ErroTravessia, msg=str(bruto)):
                travessia.validar_evento(bruto)

    def test_cli_stdin_invalido_codigo_2_sem_gravar(self):
        codigo, _, erro = self.cli(
            ["registrar", "--stdin", "--arquivo", str(self.arquivo)],
            env=self.env_ligado,
            stdin=json.dumps({**EVENTO, "texto": "não pode"}))
        self.assertEqual(codigo, 2)
        self.assertIn("não permitido", erro)
        self.assertFalse(self.arquivo.exists())

    def test_cli_stdin_valido(self):
        codigo, saida, _ = self.cli(
            ["registrar", "--stdin", "--arquivo", str(self.arquivo)],
            env=self.env_ligado, stdin=json.dumps(EVENTO))
        self.assertEqual((codigo, saida.strip()), (0, "registrado"))


class TestResumoEExportacao(Base):
    def gravar(self, eventos):
        for e in eventos:
            travessia.registrar(e, arquivo=self.arquivo,
                                environ=self.env_ligado)

    def test_resumo_com_modulo_nunca_lido(self):
        self.gravar([EVENTO,
                     {**EVENTO, "modulos": ["voice"], "tokens_est": 300,
                      "resultado": "reprovado"}])
        grafo = {"modulos": {"voice": {}, "seo": {}, "maintenance": {}}}
        eventos, invalidas = travessia.ler_eventos(self.arquivo)
        resumo = travessia.resumir(eventos, invalidas, grafo=grafo)
        self.assertIn("eventos=2 invalidas=0 tokens_est=1200", resumo)
        self.assertIn("modulo voice n=2 (100%)", resumo)
        self.assertIn("nunca_lidos: maintenance", resumo)
        # custo por funcionalidade: 1200 tokens, 1 aprovado na rota
        self.assertIn("rota escrever n=2 tok=1200 tok_ev=600 tok_apr=1200",
                      resumo)

    def test_linha_corrompida_contada_sem_quebrar(self):
        self.gravar([EVENTO])
        with open(self.arquivo, "a", encoding="utf-8") as f:
            f.write("{json quebrado\n")
            f.write(json.dumps({**EVENTO, "texto": "contrabando"}) + "\n")
            f.write("\n")
        eventos, invalidas = travessia.ler_eventos(self.arquivo)
        self.assertEqual((len(eventos), invalidas), (1, 2))
        resumo = travessia.resumir(eventos, invalidas)
        self.assertIn("eventos=1 invalidas=2", resumo)
        self.assertNotIn("contrabando", resumo)

    def test_arquivo_ausente_resumo_vazio(self):
        eventos, invalidas = travessia.ler_eventos(self.arquivo)
        self.assertEqual((eventos, invalidas), ([], 0))
        self.assertIn("eventos=0", travessia.resumir(eventos, invalidas))

    def test_resumo_respeita_teto_e_conta_omitidas(self):
        self.gravar([{**EVENTO, "rota": f"rota-{i}",
                      "modulos": [f"modulo-{i}"]} for i in range(40)])
        eventos, invalidas = travessia.ler_eventos(self.arquivo)
        resumo = travessia.resumir(eventos, invalidas, max_chars=300,
                                   max_linhas=5)
        self.assertLessEqual(len(resumo), 300)
        self.assertLessEqual(len(resumo.splitlines()), 5)
        self.assertIn("omitida(s)", resumo)

    def test_exportar_agregado_sem_evento_cru(self):
        self.gravar([EVENTO, {**EVENTO, "resultado": "pendente"}])
        grafo = pathlib.Path(self.tmp.name) / "graph.json"
        grafo.write_text(json.dumps(
            {"modulos": {"voice": {}, "nunca": {}}}), encoding="utf-8")
        codigo, saida, _ = self.cli(
            ["exportar", "--arquivo", str(self.arquivo),
             "--grafo", str(grafo)])
        self.assertEqual(codigo, 0)
        agg = json.loads(saida)
        self.assertEqual(agg["eventos"], 2)
        self.assertEqual(agg["nunca_lidos"], ["nunca"])
        self.assertEqual(agg["por_modulo"]["voice"]["fracao"], 1.0)
        self.assertEqual(
            agg["por_rota"]["escrever"]["tokens_por_aprovado"], 1800)
        self.assertNotIn("caso_hash", saida)  # agregado, não evento cru

    def test_resumo_filtra_por_skill_no_log_compartilhado(self):
        self.gravar([EVENTO, {**EVENTO, "skill": "outra-skill",
                              "rota": "roteiro", "modulos": ["ganchos"]}])
        eventos, invalidas = travessia.ler_eventos(self.arquivo)
        resumo = travessia.resumir(eventos, invalidas, skill="skill-teste")
        self.assertIn("eventos=1", resumo)
        self.assertNotIn("ganchos", resumo)

    def test_estado_cli(self):
        codigo, saida, _ = self.cli(["estado"])
        self.assertEqual(codigo, 0)
        self.assertIn("estado=desligado fonte=nenhuma", saida)
        codigo, saida, _ = self.cli(["estado"], env=self.env_ligado)
        self.assertIn("estado=ligado fonte=env", saida)


if __name__ == "__main__":
    unittest.main()
