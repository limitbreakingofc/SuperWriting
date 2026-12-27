#!/usr/bin/env python3
"""Métricas editoriais locais. Auxilia o julgamento, não substitui.

Uso: analyze.py [arquivo] [--json] [--wpm-leitura N] [--wpm-narracao N]
Sem arquivo, lê da entrada padrão. Processamento local; nada é salvo.
Velocidades são inteiros positivos (palavras por minuto); durações em
minutos com duas casas (150 palavras a 200 ppm = 0,75).

Convenção única: total, média e maior frase saem das mesmas unidades.
Composto com hífen, valor (R$ 1.500), número com ponto/vírgula, versão
(2.1.0), e-mail e URL contam como uma palavra cada; pontuação interna
deles não encerra frase, a final que pertence ao texto encerra.
Título ou linha sem pontuação final, separado por linha em branco,
conta como uma unidade de leitura. Média = total / frases, uma casa.
Limite conhecido: abreviação no fim da frase seguida de maiúscula pode
ser lida como continuação (ex.: "...falou com o Dr. Ele saiu.").
Estimativas de tempo ignoram pausas, atuação e edição.
"""
import argparse, collections, json, pathlib, re, sys

ABREV = {"dr", "dra", "sr", "sra", "prof", "profa", "ex", "etc", "pág", "pag",
         "av", "ed", "vol", "cap", "fig", "obs", "aprox", "min", "máx", "max"}
# Trechos protegidos: viram uma palavra só ("x"), pontuação final do texto fica fora.
PROTEGIDO = re.compile(
    r"https?://\S+|www\.\S+"                                  # URL
    r"|[\w.+-]+@[\w-]+(?:\.[\w-]+)+"                          # e-mail
    r"|R\$\s?\d[\d.,]*"                                       # valor
    r"|\d+(?:[.,]\d+)+"                                       # número/versão
    r"|(?:[A-Za-zÀ-ÿ]\.){2,}")                               # sigla E.U.A.
PALAVRA = re.compile(r"[\wÀ-ÿ]+(?:[-'][[\wÀ-ÿ]+)*".replace("[[", "["))

def normalizar(texto):
    def troca(m):
        s = m.group(0)
        fim = ""
        # Ponto final depois de URL/e-mail/valor/versão é do texto, não do trecho.
        while s and s[-1] in ".!?…" and not re.fullmatch(r"(?:[A-Za-zÀ-ÿ]\.){2,}", s):
            # mas "2.1.0." -> sobra "2.1.0"; "filme." -> sobra a URL sem ponto
            if s[-1] == "." and re.search(r"\d\.\d$", s[:-1]):
                break
            fim = s[-1] + fim
            s = s[:-1]
            if fim[0] != ".":
                break
        return " x" + fim + " "
    texto = PROTEGIDO.sub(troca, texto)
    def abrev(m):
        return m.group(1) if m.group(1).lower() in ABREV else m.group(0)
    return re.sub(r"\b([\wÀ-ÿ]+)\.", abrev, texto)

def unidades(texto):
    """Frases e títulos sem ponto, por bloco separado por linha em branco."""
    norm = normalizar(texto)
    out = []
    for bloco in re.split(r"\n\s*\n", norm):
        for parte in re.split(r"[.!?…]+", bloco):
            palavras = PALAVRA.findall(parte)
            if palavras:
                out.append(palavras)
    return out

def analisar(texto, wpm_leitura=200, wpm_narracao=150):
    if wpm_leitura <= 0 or wpm_narracao <= 0:
        raise ValueError("velocidade deve ser inteiro positivo")
    sents = unidades(texto)
    lens = [len(s) for s in sents]
    palavras = [p for s in sents for p in s]
    contagem = collections.Counter(p.lower() for p in palavras
                                   if len(p) > 3 and p.isalpha())
    return {
        "palavras": len(palavras), "frases": len(sents),
        "media_palavras_frase": round(len(palavras) / len(sents), 1) if sents else 0.0,
        "frase_mais_longa": max(lens, default=0),
        "diversidade_lexical": round(len({p.lower() for p in palavras}) / len(palavras), 2) if palavras else 0.0,
        "leitura_min": round(len(palavras) / wpm_leitura, 2),
        "narracao_min": round(len(palavras) / wpm_narracao, 2),
        "repetidas": [w for w, c in contagem.most_common(10) if c > 2],
    }

def inteiro_positivo(valor):
    try:
        n = int(valor)
    except ValueError:
        raise argparse.ArgumentTypeError(f"velocidade inválida: {valor!r}")
    if n <= 0:
        raise argparse.ArgumentTypeError("velocidade deve ser inteiro positivo")
    return n

def main():
    ap = argparse.ArgumentParser(description="Métricas editoriais locais.")
    ap.add_argument("arquivo", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--wpm-leitura", type=inteiro_positivo, default=200)
    ap.add_argument("--wpm-narracao", type=inteiro_positivo, default=150)
    a = ap.parse_args()
    try:
        texto = (pathlib.Path(a.arquivo).read_text(encoding="utf-8")
                 if a.arquivo else sys.stdin.read())
    except UnicodeDecodeError:
        print("erro: arquivo não é UTF-8 válido; nada foi alterado", file=sys.stderr)
        return 1
    except OSError as e:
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
