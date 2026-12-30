import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pontuar_gancho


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
            script = ROOT / "scripts" / "pontuar_gancho.py"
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

    def test_painel_conciso(self):
        gancho = ROOT / "scripts" / "pontuar_gancho.py"
        r3 = subprocess.run([sys.executable, str(gancho),
                             "Isso mudou tudo e ninguém te conta o segredo",
                             "--conciso"], capture_output=True, text=True)
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertIn("nota=", r3.stdout)
        self.assertIn("[sujeito]", r3.stdout)  # demonstrativo sem antecedente

    def test_evitar_substrings_e_artigo_como_numero(self):
        criterios = pontuar_gancho.pontuar("Uma fábrica de plumas fechou.")["criterios"]
        self.assertLess(criterios["estado_final"]["nota"], 2)  # fábrica contém rica
        self.assertLess(criterios["especificidade"]["nota"], 2)
        self.assertEqual(criterios["contraste"]["nota"], 0)  # plumas contém mas
        self.assertEqual(pontuar_gancho.pontuar("Um dia depois, voltou.")["criterios"]["especificidade"]["nota"], 2)

    def test_calibracao_separa_periodos_e_ignora_nao_finitos(self):
        dados = [{"nota": 2, "janela_dias": 7, "resultado": float("nan")},
                 {"nota": 1, "janela_dias": 7, "resultado": 100},
                 {"nota": 1, "janela_dias": 28, "resultado": 500}]
        with self.assertRaisesRegex(ValueError, "janela"):
            pontuar_gancho.calibrar(dados)
        self.assertEqual(pontuar_gancho.calibrar(dados, janela=7)["registros"], 1)

    def test_registro_json_e_erro_sem_gravar(self):
        with tempfile.TemporaryDirectory() as td:
            destino = pathlib.Path(td) / "canal.json"
            comando = [sys.executable, str(ROOT / "scripts/pontuar_gancho.py"), self.FORTE,
                       "--json", "--registrar", str(destino), "--janela", "7", "--resultado"]
            ok = subprocess.run(comando + ["2"], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(ok.stdout)["nota"], 2)
            antes = destino.read_bytes()
            invalido = subprocess.run(comando + ["NaN"], capture_output=True, text=True)
            self.assertEqual(invalido.returncode, 1)
            self.assertEqual(antes, destino.read_bytes())
