#!/usr/bin/env python3
"""Confere pares narrativos e fontes no esqueleto ou no arquivo do diretor.

As marcações são opcionais. A presença da fonte e o vínculo dos IDs são
verificáveis por código. A veracidade e o sentido exigem leitura editorial.
"""
import argparse
import pathlib
import re
import sys

CENA_RE = re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*{1,2})?Cena\s+(\d+)\b", re.I)
CONTRATO_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*{1,2})?"
    r"(Promessa|Pagamento|Pergunta aberta|Fechamento|Afirmação|Afirmacao)"
    r"\s*(?:\[([^\]]*)\])?\s*\*{0,2}\s*:\*{0,2}\s*(.*)$", re.I)
FONTE_RE = re.compile(r"\bFonte\s*:\s*(.*)$", re.I)
FONTE_VAZIA = {"", "pendente", "a confirmar", "sem fonte", "?", "-", "conferir", "verificar"}
PARES = (("promessa", "pagamento", "P1"), ("pergunta", "fechamento", "Q1"))


def extrair_contrato(texto_diretor):
    """Lê uma marcação por linha, inclusive em listas com ênfase Markdown."""
    itens = {"promessa": [], "pagamento": [], "pergunta": [], "fechamento": [], "afirmacao": []}
    cena = None
    for numero, linha in enumerate(texto_diretor.splitlines(), start=1):
        cabecalho = CENA_RE.match(linha)
        if cabecalho:
            cena = int(cabecalho[1])
            continue
        marca = CONTRATO_RE.match(linha)
        if marca:
            rotulo, identificador, texto = marca.groups()
            nome = rotulo.lower()
            chave = {"pergunta aberta": "pergunta", "afirmação": "afirmacao"}.get(nome, nome)
            itens[chave].append({
                "id": identificador.strip() if identificador is not None else None,
                "texto": texto.strip(), "cena": cena, "linha": numero,
            })
    return itens


def conferir_contrato(texto_diretor, *, diretor=False):
    """Valida abertura, ordem e fechamento de cada par, sem exigir roteiro marcado."""
    itens = extrair_contrato(texto_diretor)
    erros = []

    def erro(item, tipo, detalhe, alvo=None):
        erros.append({"tipo": tipo, "id": alvo or item["id"], "cena": item["cena"],
                      "linha": item["linha"], "detalhe": detalhe})

    for chave, lista in itens.items():
        for item in lista:
            if item["id"] == "":
                erro(item, "id_vazio", "preencha o identificador ou remova os colchetes")
            if not item["texto"].strip(".*… "):
                erro(item, "campo_vazio", f"{chave} sem conteúdo")
            if diretor and chave in ("pagamento", "pergunta", "fechamento") and item["cena"] is None:
                erro(item, "fora_da_cena", f"{chave} precisa estar em uma cena")

    for inicio, fim, padrao in PARES:
        abertos = {}
        fechados = set()
        for item in itens[inicio]:
            chave = item["id"] or padrao
            if chave in abertos:
                erro(item, inicio + "_duplicada", f"id de {inicio} repetido", chave)
            else:
                abertos[chave] = item
        for item in itens[fim]:
            chave = item["id"] or padrao
            original = abertos.get(chave)
            if not original:
                erro(item, f"{fim}_sem_{inicio}", f"{fim} sem {inicio} correspondente", chave)
            elif (item["linha"] < original["linha"] or
                  (item["cena"] is not None and original["cena"] is not None
                   and item["cena"] < original["cena"])):
                erro(item, f"{fim}_antes_da_{inicio}", f"{fim} antes de {inicio}", chave)
            elif item["texto"]:
                fechados.add(chave)
        for chave, original in abertos.items():
            if chave not in fechados:
                erro(original, f"{inicio}_sem_{fim}", f"{inicio} sem {fim}", chave)
    for item in itens["afirmacao"]:
        texto = item["texto"]
        marca = FONTE_RE.search(texto)
        fonte = marca[1].strip(" .*…").casefold() if marca else ""
        if fonte in FONTE_VAZIA:
            erro(item, "afirmacao_sem_fonte", "afirmação sem fonte conferível")
        if marca and not texto[:marca.start()].strip(" .*…"):
            erro(item, "afirmacao_vazia", "fonte sem afirmação")
    return {k: len(v) for k, v in itens.items()}, erros


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=pathlib.Path)
    args = parser.parse_args()
    try:
        texto = args.arquivo.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        print(f"erro ao ler o esqueleto: {exc}", file=sys.stderr)
        return 1
    _, erros = conferir_contrato(texto)
    for erro in erros:
        print(f"ERRO: linha {erro['linha']} [{erro['id'] or '-'}] {erro['detalhe']}")
    print(f"{len(erros)} erro(s)" if erros else "OK")
    return int(bool(erros))


if __name__ == "__main__":
    sys.exit(main())
