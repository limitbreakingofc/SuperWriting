#!/usr/bin/env python3
"""Verificador determinístico de itens travados na forma.

Compara fonte e saída em URL, e-mail, placeholder, código (fenced e inline),
citação entre aspas e número (com sinal negativo, data, hora, moeda, percentual
e unidade). Com --inventario, valida o schema fechado e exige cada `literal`
de item `travado na forma` na mesma contagem.

Uso:
  python3 verificar_travados.py fonte.txt saida.txt
  python3 verificar_travados.py fonte.txt saida.txt --inventario inv.json --json
  cat saida.txt | python3 verificar_travados.py fonte.txt -

Saída: 0 = ok; 1 = divergência; 2 = erro de uso, leitura ou schema.
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

MARCAS = ("travado", "travado na forma", "livre")
CAMPOS = {"item", "marca", "literal", "referente", "relacao", "restricao"}

NEG = r"(?<![\w])[-−]"
MOEDA = r"(?:R\$|US\$|€|£)"
UNIDADE = (
    r"(?:%|°[CF]|km/h|horas?|minutos?|segundos?|ms|min|kg|km|cm|mm|"
    r"GB|MB|KB|TB|dias?|meses|mês|anos?|h|s|g|m)"
)
NUM = r"\d+(?:[.,]\d+)*"

PADROES = {
    "url": re.compile(r"https?://[^\s<>()\[\]\"']+|www\.[^\s<>()\[\]\"']+"),
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "placeholder": re.compile(r"\{\{[^{}]+\}\}|\{[A-Za-z_][\w.-]*\}|\$\{[^{}]+\}"),
    "codigo": re.compile(r"```[\s\S]*?```|`[^`\n]+`"),
    "citacao": re.compile(r'"[^"\n]{2,}"|“[^”\n]{2,}”'),
    "numero": re.compile(
        rf"(?:{NEG}(?={MOEDA}|\d)|(?<![\w]))"
        rf"(?:{MOEDA}\s?{NUM}|\d{{1,2}}/\d{{1,2}}/\d{{2,4}}(?![\w])"
        rf"|\d{{1,2}}:\d{{2}}(?![\w])|\d{{1,2}}h\d{{2}}(?![\w])"
        rf"|{NUM}(?:\s?{UNIDADE}(?![\w]))?)"
    ),
}

_NORM_UNIDADE_RE = re.compile(rf"\s+(?={UNIDADE}$)")
_NORM_MOEDA_RE = re.compile(rf"^((?:[-−])?{MOEDA})\s*")


def _normalizar_numero(bruto):
    val = re.sub(r"\s+", " ", bruto).strip().replace("−", "-")
    val = _NORM_MOEDA_RE.sub(r"\1 ", val)
    val = _NORM_UNIDADE_RE.sub("", val)
    return val


def extrair(texto):
    achados = {}
    resto = re.sub(r"(?m)^\s*\d{1,2}[.)]\s+", " ", texto)
    # Extrai e mascara estruturas literais antes de número para evitar dupla contagem.
    for nome in ("url", "email", "placeholder", "codigo", "citacao"):
        valores = []
        for m in PADROES[nome].finditer(resto):
            v = m.group(0)
            if nome == "url":
                v = v.rstrip(".,;:!?")
            elif nome == "citacao":
                v = v.replace("“", '"').replace("”", '"')
            valores.append(v)
        achados[nome] = Counter(valores)
        resto = PADROES[nome].sub(" ", resto)
    numeros = [_normalizar_numero(m.group(0)) for m in PADROES["numero"].finditer(resto)]
    achados["numero"] = Counter(numeros)
    return achados


def validar_inventario(dados):
    erros = []
    if not isinstance(dados, list):
        return ["inventário precisa ser uma lista de itens"]
    for i, item in enumerate(dados):
        onde = f"item {i}"
        if not isinstance(item, dict):
            erros.append(f"{onde}: precisa ser objeto")
            continue
        extras = set(item) - CAMPOS
        faltando = CAMPOS - set(item)
        if extras:
            erros.append(f"{onde}: campo fora do schema: {sorted(extras)}")
        if faltando:
            erros.append(f"{onde}: campo faltando: {sorted(faltando)}")
        if not isinstance(item.get("item"), str) or not item.get("item", "").strip():
            erros.append(f"{onde}: 'item' precisa ser texto não vazio")
        if item.get("marca") not in MARCAS:
            erros.append(f"{onde}: 'marca' precisa ser uma de {list(MARCAS)}")
        literal = item.get("literal")
        if item.get("marca") == "travado na forma":
            if not isinstance(literal, str) or not literal:
                erros.append(f"{onde}: 'travado na forma' exige 'literal' não vazio")
        elif literal is not None:
            erros.append(f"{onde}: 'literal' só existe em 'travado na forma'; nos outros, null")
        for campo in ("referente", "relacao", "restricao"):
            if item.get(campo) is not None and not isinstance(item.get(campo), str):
                erros.append(f"{onde}: '{campo}' precisa ser texto ou null")
    return erros


def comparar(fonte, saida, inventario=None):
    divergencias = []
    a, b = extrair(fonte), extrair(saida)
    for nome in PADROES:
        for valor, qtd in (a[nome] - b[nome]).items():
            divergencias.append({"tipo": nome, "problema": "sumiu ou mudou",
                                 "valor": valor, "quantidade": qtd})
        if nome == "numero":
            for valor, qtd in (b[nome] - a[nome]).items():
                divergencias.append({"tipo": nome, "problema": "número novo na saída",
                                     "valor": valor, "quantidade": qtd})
    if inventario:
        for item in inventario:
            if item["marca"] != "travado na forma":
                continue
            esperado = fonte.count(item["literal"]) or 1
            achado = saida.count(item["literal"])
            if achado < esperado:
                divergencias.append({"tipo": "literal", "problema": "sumiu ou mudou",
                                     "valor": item["literal"],
                                     "quantidade": esperado - achado})
    return divergencias


def ler(caminho):
    if caminho == "-":
        return sys.stdin.read()
    return Path(caminho).read_text(encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Confere itens travados na forma entre fonte e saída: "
                    "URL, e-mail, placeholder, código, citação e número.")
    p.add_argument("fonte", help="arquivo da fonte, ou - para stdin")
    p.add_argument("saida", help="arquivo da saída humanizada, ou - para stdin")
    p.add_argument("--inventario", help="JSON do inventário no schema fechado")
    p.add_argument("--json", action="store_true", help="resultado em JSON")
    args = p.parse_args(argv)
    if args.fonte == "-" and args.saida == "-":
        p.error("fonte e saída não podem ser stdin ao mesmo tempo")
    try:
        fonte, saida = ler(args.fonte), ler(args.saida)
        inventario = None
        if args.inventario:
            inventario = json.loads(Path(args.inventario).read_text(encoding="utf-8"))
            erros = validar_inventario(inventario)
            if erros:
                for e in erros:
                    print(f"schema: {e}", file=sys.stderr)
                return 2
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    divergencias = comparar(fonte, saida, inventario)
    if args.json:
        print(json.dumps({"ok": not divergencias, "divergencias": divergencias},
                         ensure_ascii=False, indent=2))
    elif divergencias:
        for d in divergencias:
            print(f"{d['tipo']}: {d['problema']}: {d['valor']!r} (x{d['quantidade']})")
    else:
        print("ok: nenhum item travado na forma sumiu; nenhum número novo entrou")
    return 1 if divergencias else 0


if __name__ == "__main__":
    sys.exit(main())
