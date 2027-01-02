import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from verificar_estrutura import conferir_contrato


class TestEstrutura(unittest.TestCase):
    def test_rotulos_do_contrato(self):
        texto = (ROOT / "references/conferencia.md").read_text(encoding="utf-8")
        rotulos = ("Promessa", "Pagamento", "Pergunta aberta", "Fechamento", "Afirmação")
        for rotulo in rotulos:
            self.assertIn(f"`{rotulo}`", texto)
        contrato = "\n".join(f"{r} [id]: {r}" for r in rotulos)
        itens, erros = conferir_contrato(contrato + ". Fonte: registro")
        self.assertEqual(erros, [])
        self.assertEqual(sum(itens.values()), 5)

    def test_sem_marcacao_e_id_opcional(self):
        for texto in ["Relato sem rótulos.", "Promessa: teste\nPagamento: medição"]:
            self.assertEqual(conferir_contrato(texto)[1], [])

    def test_orientacao_com_fonte_dispensa_perguntas_e_promessas(self):
        texto = "Cena 1\nAfirmação: A ponte reabre às 14h. Fonte: boletim municipal de terça."
        itens, erros = conferir_contrato(texto, diretor=True)
        self.assertEqual(erros, [])
        self.assertEqual(itens["afirmacao"], 1)
        self.assertEqual(itens["pergunta"], 0)
        self.assertEqual(itens["promessa"], 0)

    def test_resposta_de_uma_cena_nao_fecha_outra_duvida(self):
        texto = ("Cena 1\nPergunta aberta [data]: Quando o mapa reapareceu?\n"
                 "Pergunta aberta [local]: Onde o mapa foi encontrado?\n"
                 "Cena 2\nFechamento [data]: Em agosto.")
        _, erros = conferir_contrato(texto, diretor=True)
        self.assertEqual([(e["tipo"], e["id"], e["cena"]) for e in erros],
                         [("pergunta_sem_fechamento", "local", 1)])

    def test_erros_localizados(self):
        casos = [
            ("Promessa: motivo", "promessa_sem_pagamento"),
            ("**Pergunta aberta [dia-1]:** Quando?", "pergunta_sem_fechamento"),
            ("Pagamento [P2]: cedo\nPromessa [P2]: tarde", "pagamento_antes_da_promessa"),
            ("Fechamento [Q1]: fim", "fechamento_sem_pergunta"),
            ("Promessa: uma\nPromessa: duas", "promessa_duplicada"),
            ("Afirmação [A1]: Sem base. Fonte: ", "afirmacao_sem_fonte"),
            ("Afirmação: Fonte: relatório", "afirmacao_vazia"),
            ("Afirmação: Sem base. Fonte: pendente.", "afirmacao_sem_fonte"),
            ("Promessa: prazo\nPagamento: ...", "campo_vazio"),
            ("Promessa []: em aberto", "id_vazio"),
        ]
        for texto, tipo in casos:
            with self.subTest(tipo=tipo):
                _, erros = conferir_contrato(texto)
                self.assertIn(tipo, {e["tipo"] for e in erros})
                self.assertTrue(all(e["linha"] > 0 for e in erros))

    def test_erro_de_leitura_limpo(self):
        cmd = [sys.executable, str(ROOT / "scripts/verificar_estrutura.py"), str(ROOT)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertNotIn("Traceback", r.stderr)
