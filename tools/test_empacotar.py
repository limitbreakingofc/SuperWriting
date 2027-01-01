"""Exercita a distribuição em clones locais, sem depender de rede."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import empacotar


class TestPacote(unittest.TestCase):
    def test_instalacao_sem_material_de_desenvolvimento(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "skills.zip"
            empacotar.empacotar(destino, empacotar.TODAS_IRMAS)
            with ZipFile(destino) as pacote:
                nomes = set(pacote.namelist())
                for skill in empacotar.TODAS_IRMAS:
                    for arquivo in ("SKILL.md", "LICENSE", "README.md", "agents/openai.yaml"):
                        self.assertIn(f"{skill}/{arquivo}", nomes)
                    for ref in (empacotar.ROOT / skill / "references").glob("*.md"):
                        self.assertIn(f"{skill}/references/{ref.name}", nomes)
                for nome in nomes:
                    self.assertNotRegex(nome, r"/(tests/|research/|CHANGELOG|scripts/ci_check\.py)")
                self.assertIn("super-writing-video/assets/narracao.html", nomes)

    def test_clone_sem_links_entrega_os_mesmos_arquivos(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for nome, opcoes in (("normal", []), ("texto", ["-c", "core.symlinks=false"])):
                clone = base / nome
                subprocess.run(["git", "clone", "--local", "--no-hardlinks", "--quiet",
                                *opcoes, str(empacotar.ROOT), str(clone)], check=True)
                with patch.object(empacotar, "ROOT", clone):
                    empacotar.empacotar(base / f"{nome}.zip", empacotar.TODAS_IRMAS)
            self.assertEqual((base / "normal.zip").read_bytes(), (base / "texto.zip").read_bytes())
            link = "super-writing-video/scripts/route.py"
            self.assertFalse((clone / link).is_symlink())
            with ZipFile(base / "texto.zip") as pacote:
                self.assertEqual(pacote.read(link), pacote.read("super-writing/scripts/route.py"))

    def test_destino_deve_ser_rastreado_e_sem_ciclo(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp).resolve()
            link = raiz / "link"
            (raiz / "local").write_text("privado", encoding="utf-8")
            for destino in ("local", "../externo", "link", str(raiz / "local")):
                with self.subTest(destino=destino):
                    link.write_text(destino, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        empacotar._origem(link, {link: "120000"})


if __name__ == "__main__":
    unittest.main()
