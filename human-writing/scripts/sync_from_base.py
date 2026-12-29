#!/usr/bin/env python3
"""Sincroniza referências migradas e invariantes a partir da skill mãe.

Fonte única: ../super-writing (mesmo pacote). As cópias geradas viajam com
esta skill e funcionam sem a mãe; só a sincronização precisa dela.
Uso: sync_from_base.py [--check] [--base CAMINHO]
  sem flag  regenera references/ e sync-manifest.json
  --check   só confere; sai 1 se houver divergência, sem escrever
"""
import argparse, hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Humanização é dona desta skill (references/humanization*.md, editável aqui);
# só voz e invariantes ainda descem da mãe por sincronização.
MIGRADAS = ["voice.md", "voice-calibration.md"]
HEADER = ("<!-- GERADO por scripts/sync_from_base.py a partir de "
          "super-writing/references/{nome}; não editar à mão. -->\n\n")


def _hash(texto):
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def _gerados(base):
    """Retorna {caminho_relativo: conteúdo} que a sincronização produz."""
    saida = {}
    for nome in MIGRADAS:
        origem = base / "references" / nome
        if not origem.exists():
            raise SystemExit(f"erro: fonte ausente: {origem} "
                             "(a cópia atual continua válida; sincronização adiada)")
        saida[f"references/{nome}"] = HEADER.format(nome=nome) + origem.read_text(encoding="utf-8")
    skill = (base / "SKILL.md").read_text(encoding="utf-8")
    m = re.search(r"^## Invariantes inegociáveis\n(.*?)^## 1\.", skill, re.M | re.S)
    if not m:
        raise SystemExit("erro: seção de invariantes não encontrada na mãe; "
                         "confira o formato de super-writing/SKILL.md")
    saida["references/invariantes.md"] = (
        "<!-- GERADO por scripts/sync_from_base.py a partir de "
        "super-writing/SKILL.md; não editar à mão. -->\n\n"
        "# Invariantes herdadas da SuperWriting\n\n"
        "Fonte única: skill mãe `super-writing`. Em conflito com o núcleo "
        "desta skill, estas invariantes mandam.\n"
        + m.group(1).rstrip() + "\n")
    manifesto = {rel: _hash(txt) for rel, txt in sorted(saida.items())}
    saida["sync-manifest.json"] = json.dumps(
        {"fonte": "super-writing", "arquivos": manifesto},
        ensure_ascii=False, indent=2) + "\n"
    return saida


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--check", action="store_true",
                   help="só confere divergência, sem escrever")
    p.add_argument("--base", default=str(ROOT.parent / "super-writing"),
                   help="caminho da skill mãe (padrão: ../super-writing)")
    args = p.parse_args(argv)
    gerados = _gerados(pathlib.Path(args.base))
    divergentes = [rel for rel, txt in gerados.items()
                   if not (ROOT / rel).exists()
                   or (ROOT / rel).read_text(encoding="utf-8") != txt]
    if args.check:
        if divergentes:
            print("divergente da fonte:", ", ".join(divergentes), file=sys.stderr)
            return 1
        print(f"ok: {len(gerados)} arquivos sincronizados com a mãe")
        return 0
    for rel, txt in gerados.items():
        destino = ROOT / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(txt, encoding="utf-8")
    print(f"sincronizados: {len(gerados)} arquivos "
          f"({len(divergentes)} alterados)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
