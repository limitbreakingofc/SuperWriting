"""Invariantes de integração da distribuição conjunta."""
import importlib.util
import itertools
import json
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def carregar(skill, script):
    caminho = RAIZ / skill / "scripts" / f"{script}.py"
    spec = importlib.util.spec_from_file_location(f"{skill}_{script}", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class Integracao(unittest.TestCase):
    def test_instrucoes_sem_demonstracoes_editoriais(self):
        ci = carregar("super-writing", "ci_check")
        for nome in ci.TODAS_IRMAS:
            pasta = RAIZ / nome
            for arquivo in (pasta / "SKILL.md", pasta / "README.md",
                            *pasta.glob("references/*.md")):
                with self.subTest(arquivo=arquivo.relative_to(RAIZ)):
                    texto = arquivo.read_text(encoding="utf-8")
                    self.assertNotRegex(texto, r"(?im)^#{1,6}\s+.*\b(exemplos?|antes e depois|demonstraç(?:ão|ões))\b")
                    self.assertNotRegex(texto, r"(?im)^\|\s*(?:antes|pedido e fonte)\s*\|\s*(?:depois|saída)\s*\|")
                    self.assertNotRegex(texto, r"(?i)\b(?:por exemplo|exemplos?\s*:|ex\.:)")

    def test_inventario_e_rotas_das_duas_entradas(self):
        nomes = {p.parent.name for p in RAIZ.glob("*/SKILL.md")}
        for nome, entrada in (("super-writing", "argumento"),
                              ("super-writing-video", "criar_abertura")):
            ci = carregar(nome, "ci_check")
            self.assertTrue(set(ci.TODAS_IRMAS).issubset(nomes))
            self.assertEqual(ci.ROOT, RAIZ / nome)
            validador = carregar(nome, "validate_graph")
            self.assertEqual(validador.route.ROOT, ci.ROOT)
            self.assertEqual(carregar(nome, "travessia")._skill_local(),
                             (nome, ci.versao_de(ci.ROOT)))
            cli = ci.ROOT / "scripts" / "route.py"
            saida = subprocess.check_output([sys.executable, str(cli), entrada, "--json"])
            rota = json.loads(saida)
            self.assertEqual("modo_editorial" in rota, nome == "super-writing")
            self.assertEqual(rota["entradas"], [entrada])
            for arquivo in rota["arquivos"]:
                self.assertTrue((ci.ROOT / arquivo).is_file())

    def test_condicoes_livres_nao_multiplicam_as_combinacoes(self):
        calcular = carregar("super-writing", "validate_graph")._condicoes_de_maior_carga
        livres = [f"livre{i}" for i in range(50)]
        self.assertEqual(calcular({"condicoes": livres}), [sorted(livres)])
        # Grupos que se cruzam. Toda carga possível deve estar coberta.
        grupos = [["a", "b"], ["b", "c"], ["c", "d"]]
        opcoes = calcular({"condicoes": list("abcde"), "condicoes_exclusivas": grupos})
        def valida(cs):
            return all(len(set(g).intersection(cs)) <= 1 for g in grupos)
        self.assertTrue(all(valida(o) for o in opcoes))
        for n in range(6):
            for cs in itertools.combinations("abcde", n):
                if valida(cs):
                    self.assertTrue(any(set(cs).issubset(o) for o in opcoes))

    def test_todas_as_skills_seguem_o_contrato_de_distribuicao(self):
        ci = carregar("super-writing", "ci_check")
        validador = carregar("super-writing", "validate_graph")
        for nome in ci.TODAS_IRMAS:
            with self.subTest(skill=nome):
                pasta = RAIZ / nome
                texto = (pasta / "SKILL.md").read_text(encoding="utf-8")
                self.assertFalse(validador._validar_frontmatter(texto, pasta=nome))
                self.assertLessEqual(len(texto) / 3.8, 5000)
                self.assertLessEqual(len(texto.splitlines()), 500)
                self.assertTrue((pasta / "LICENSE").is_file())
                perfil = (pasta / "agents/openai.yaml").read_text(encoding="utf-8")
                linhas = [l for l in perfil.splitlines() if l.strip() and not l.startswith("#")]
                self.assertEqual(linhas[0], "interface:")
                campos = dict(l.strip().split(": ", 1) for l in linhas[1:])
                self.assertEqual(set(campos), {"short_description", "default_prompt"})
                self.assertLessEqual(len(campos["short_description"].strip('"')), 64)
                self.assertIn(f"${nome} ", campos["default_prompt"])
                for item in pasta.rglob("*"):
                    if item.is_symlink():
                        self.assertTrue(item.is_file(), item)
                        item.resolve().relative_to(RAIZ)


if __name__ == "__main__":
    unittest.main()
