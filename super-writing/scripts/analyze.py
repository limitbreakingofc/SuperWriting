#!/usr/bin/env python3
"""Métricas editoriais locais. Auxilia o julgamento, não substitui.

Uso: analyze.py [arquivo] [--json] [--wpm-leitura N] [--wpm-narracao N]
Sem arquivo, lê da entrada padrão. Processamento local; nada é salvo.

Contagem: composto com hífen conta como uma palavra; valor (R$ 1.500) e
URL contam como uma palavra cada. Ponto interno de número, abreviação,
sigla e endereço não encerra frase; ponto final depois deles encerra.
Limite conhecido: abreviação no fim da frase seguida de maiúscula pode
ser lida como continuação (ex.: "...falou com o Dr. Ele saiu.").
Estimativas de tempo ignoram pausas, atuação e edição.
"""
import argparse, collections, json, pathlib, re, sys

ABREV = {"dr", "dra", "sr", "sra", "prof", "profa", "ex", "etc", "pág", "pag",
         "av", "ed", "vol", "cap", "fig", "obs", "aprox", "min", "máx", "max"}
URL = re.compile(r"https?://\S+|www\.\S+")
PALAVRA = re.compile(r"R\$\s?\d[\d.,]*|\d[\d.,]*|[\wÀ-ÿ]+(?:[-'][\wÀ-ÿ]+)*")

def proteger(texto):
    """Troca pontos internos por \\x00 para o segmentador não quebrar neles."""
    texto = URL.sub(lambda m: m.group(0)[:-1].replace(".", "\x00") + m.group(0)[-1], texto)
    texto = re.sub(r"(\d)\.(\d)", lambda m: m.group(1) + "\x00" + m.group(2), texto)  # 1.500
    texto = re.sub(r"\b(?:[A-Za-zÀ-ÿ]\.){2,}",                 # E.U.A.
                   lambda m: m.group(0).replace(".", "\x00"), texto)
    def abrev(m):
        return m.group(0).replace(".", "\x00") if m.group(1).lower() in ABREV else m.group(0)
    return re.sub(r"\b([\wÀ-ÿ]+)\.", abrev, texto)

def frases(texto):
    limpo = proteger(texto)
    return [s for s in re.split(r"[.!?…]+", limpo) if re.search(r"[\wÀ-ÿ]", s)]

def analisar(texto, wpm_leitura=200, wpm_narracao=150):
    palavras = PALAVRA.findall(URL.sub(" url ", texto))
    sents = frases(texto)
    lens = [len(PALAVRA.findall(s)) for s in sents]
    contagem = collections.Counter(p.lower() for p in palavras
                                   if len(p) > 3 and p.isalpha())
    return {
        "palavras": len(palavras), "frases": len(sents),
        "media_palavras_frase": round(sum(lens) / len(lens), 1) if lens else 0.0,
        "frase_mais_longa": max(lens, default=0),
        "diversidade_lexical": round(len({p.lower() for p in palavras}) / len(palavras), 2) if palavras else 0.0,
        "leitura_min": round(len(palavras) / wpm_leitura, 2),
        "narracao_min": round(len(palavras) / wpm_narracao, 2),
        "repetidas": [w for w, c in contagem.most_common(10) if c > 2],
    }

def main():
    ap = argparse.ArgumentParser(description="Métricas editoriais locais.")
    ap.add_argument("arquivo", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--wpm-leitura", type=int, default=200)
    ap.add_argument("--wpm-narracao", type=int, default=150)
    a = ap.parse_args()
    try:
        texto = (pathlib.Path(a.arquivo).read_text(encoding="utf-8")
                 if a.arquivo else sys.stdin.read())
    except (OSError, UnicodeDecodeError) as e:
        print(f"erro: não consegui ler a entrada ({e.strerror or e})", file=sys.stderr)
        return 1
    m = analisar(texto, a.wpm_leitura, a.wpm_narracao)
    if a.json:
        print(json.dumps(m, ensure_ascii=False))
    else:
        print(f"palavras={m['palavras']} frases={m['frases']} "
              f"media_palavras_frase={m['media_palavras_frase']} frase_mais_longa={m['frase_mais_longa']}")
        print(f"diversidade_lexical={m['diversidade_lexical']} leitura_min={m['leitura_min']} narracao_min={m['narracao_min']}")
        print("repetidas:", ", ".join(m["repetidas"]) or "nenhuma")
    return 0

if __name__ == "__main__":
    sys.exit(main())
