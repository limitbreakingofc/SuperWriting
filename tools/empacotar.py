#!/usr/bin/env python3
"""Gera um ZIP reproduzível das skills com arquivos reais, sem links simbólicos."""
import argparse
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "super-writing" / "scripts"))
from ci_check import TODAS_IRMAS


def fontes(raiz, nomes):
    # Inclui arquivos rastreados, sem caches, amostras locais ou perfis privados.
    lista = subprocess.check_output(["git", "ls-files", "-z", "--", *TODAS_IRMAS], cwd=raiz)
    arquivos = {raiz / nome for nome in lista.decode().split("\0") if nome}
    for nome in nomes:
        for essencial in ("SKILL.md", "LICENSE", "README.md"):
            if raiz / nome / essencial not in arquivos:
                raise ValueError(f"{nome} sem {essencial} rastreado")
    for caminho in sorted(arquivos):
        relativo = caminho.relative_to(raiz)
        if relativo.parts[0] not in nomes:
            continue
        alvo = caminho.resolve(strict=True)
        if alvo not in arquivos or not alvo.is_file():
            raise ValueError(f"destino não rastreado nas skills: {relativo}")
        yield relativo.as_posix(), alvo


def empacotar(destino, nomes):
    itens = list(fontes(ROOT, nomes))
    with ZipFile(destino, "x") as pacote:
        for nome, origem in itens:
            info = ZipInfo(nome)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            pacote.writestr(info, origem.read_bytes(), compress_type=ZIP_DEFLATED)
    return len(itens)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path, help="arquivo ZIP novo")
    parser.add_argument("--skill", choices=TODAS_IRMAS, action="append",
                        help="repita para escolher várias, padrão todas")
    args = parser.parse_args()
    try:
        total = empacotar(args.destino, args.skill or TODAS_IRMAS)
    except (OSError, ValueError, subprocess.CalledProcessError) as erro:
        parser.error(str(erro))
    print(f"{args.destino} ({total} arquivos)")


if __name__ == "__main__":
    main()
