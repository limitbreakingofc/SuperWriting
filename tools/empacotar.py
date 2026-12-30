#!/usr/bin/env python3
"""Gera um ZIP reproduzível das skills com arquivos reais, sem links simbólicos."""
import argparse
import os
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "super-writing" / "scripts"))
from ci_check import TODAS_IRMAS


def _indice(raiz):
    lista = subprocess.check_output(
        ["git", "ls-files", "--stage", "-z", "--", *TODAS_IRMAS], cwd=raiz)
    arquivos = {}
    for registro in lista.decode().split("\0"):
        if registro:
            cabecalho, nome = registro.split("\t", 1)
            modo, _, estagio = cabecalho.split()
            if estagio != "0" or modo not in {"100644", "100755", "120000"}:
                raise ValueError(f"entrada Git incompatível ou em conflito: {nome}")
            arquivos[raiz / nome] = modo
    return arquivos


def _origem(caminho, arquivos):
    """Segue apenas links registrados pelo Git entre arquivos das skills."""
    vistos = set()
    alvo = caminho
    while alvo in arquivos:
        if alvo in vistos:
            raise ValueError(f"ciclo de links: {caminho}")
        vistos.add(alvo)
        if alvo.parent.resolve(strict=True) != alvo.parent:
            raise ValueError(f"diretório redirecionado: {alvo.parent}")
        if arquivos[alvo] != "120000":
            if not alvo.is_symlink() and alvo.is_file():
                return alvo
            break
        # Com core.symlinks=false o Git grava o destino em um arquivo comum.
        if alvo.is_symlink():
            destino = alvo.readlink()
        elif alvo.is_file():
            destino = Path(alvo.read_text(encoding="utf-8"))
        else:
            break
        if destino.anchor:
            raise ValueError(f"link absoluto: {alvo}")
        alvo = Path(os.path.normpath(alvo.parent / destino))
    raise ValueError(f"destino não rastreado nas skills: {caminho}")


def fontes(raiz, nomes):
    raiz = raiz.resolve(strict=True)
    arquivos = _indice(raiz)
    for nome in nomes:
        for essencial in ("SKILL.md", "LICENSE", "README.md"):
            if raiz / nome / essencial not in arquivos:
                raise ValueError(f"{nome} sem {essencial} rastreado")
    for caminho in sorted(arquivos):
        relativo = caminho.relative_to(raiz)
        if relativo.parts[0] not in nomes:
            continue
        yield relativo.as_posix(), _origem(caminho, arquivos)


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
