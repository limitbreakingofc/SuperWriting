#!/usr/bin/env python3
"""Métricas editoriais locais. Auxilia o julgamento, não substitui.

Uso: analyze.py [arquivo] [--json] [--transcricao] [--wpm-leitura N] [--wpm-narracao N]
Sem arquivo, lê da entrada padrão. Processamento local; nada é salvo.
Velocidades são inteiros positivos (palavras por minuto); durações em
minutos com duas casas (150 palavras a 200 ppm = 0,75).

Convenção única: total, média e maior frase saem das mesmas unidades.
Composto com hífen, valor (R$ 1.500), número com ponto/vírgula, versão
(2.1.0), e-mail e URL contam como uma palavra cada; pontuação interna
deles não encerra frase, a final que pertence ao texto encerra.
Título ou linha sem pontuação final, separado por linha em branco,
conta como uma unidade de leitura. Média = total / frases, uma casa.
--transcricao ignora só metadados reconhecidos ([00:00:03], blocos SRT e
WebVTT) no cálculo da fala; horários ditos ("às 19:30") contam. Diversidade
lexical preserva a identidade de cada valor/URL/e-mail protegido.
Limite conhecido: abreviação de pessoa no fim da frase seguida de maiúscula
pode ser lida como continuação (ex.: "...falou com o Dr. Ele saiu.").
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
    r"|\d{1,2}:\d{2}(?::\d{2})?"  # horário dito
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
            if s[-1] == "." and re.fullmatch(r"\d+(?:[.,]\d+)+\.", s):
                pass  # versão/valor com ponto final: ponto é do texto
            fim = s[-1] + fim
            s = s[:-1]
            if fim[0] != ".":
                break
        return " " + re.sub(r"[^\wÀ-ÿ]+", "x", s.lower()).strip("x") + fim + " "
    texto = PROTEGIDO.sub(troca, texto)
    # Abreviação de unidade/medida no fim da frase ("90 min. Depois") encerra;
    # título de pessoa ("Dr. Paulo") continua. Ambiguidade restante documentada.
    FIM_OK = {"min", "etc", "aprox", "máx", "max", "pág", "pag", "vol", "cap", "fig", "obs"}
    def abrev(m):
        palavra, seguinte = m.group(1), m.group(2) or ""
        if palavra.lower() in FIM_OK and seguinte.strip()[:1].isupper():
            return palavra + "."
        return palavra if palavra.lower() in ABREV else m.group(0)
    return re.sub(r"\b([\wÀ-ÿ]+)\.(\s+\S)?", lambda m: abrev(m) + (m.group(2) or "") if m.group(1).lower() in ABREV else m.group(0), texto)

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

TEMPO_LEGENDA = re.compile(r"[\d:.,]+\s*-->\s*[\d:.,]+.*")

def limpar_transcricao(texto):
    """Remove só metadado de legenda, preservando a fala.

    SRT: índice só sai quando introduz linha de tempo; dígitos no corpo
    da legenda são fala ("33" respondido). WebVTT: cabeçalho, blocos
    NOTE/STYLE/REGION, identificador, tempo e marcação conhecida
    (<v Nome>, <b>, <00:00:01.000>) saem; a fala fica. NOTE em texto
    comum, sem estrutura WebVTT, é fala e conta. BOM inicial sai.
    Blocos se juntam com espaço, para frase que atravessa legendas
    contar uma vez. Na dúvida, mantém.
    """
    texto = texto.lstrip("\ufeff")
    eh_vtt = texto.lstrip().startswith("WEBVTT")
    blocos = re.split(r"\n\s*\n", texto.strip())
    falas = []
    for bloco in blocos:
        linhas = [l.rstrip() for l in bloco.splitlines() if l.strip()]
        if not linhas:
            continue
        if eh_vtt and linhas[0].lstrip("\ufeff").startswith("WEBVTT"):
            # Kind/Language só são metadado neste cabeçalho inicial.
            linhas = [l for l in linhas[1:]
                      if not re.match(r"(Kind|Language)\s*:", l)]
            if not linhas:
                continue
        if eh_vtt and re.match(r"(NOTE|STYLE|REGION)\b", linhas[0]):
            continue
        temporizado = False
        for i in (0, 1):
            if i < len(linhas) and TEMPO_LEGENDA.fullmatch(linhas[i].strip()):
                linhas = linhas[i + 1:]
                temporizado = True
                break
        linhas = [re.sub(r"^\[\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?\]\s*", "", l)
                  for l in linhas]
        if temporizado:
            # Formatação de legenda (SRT ou WebVTT) não é fala; fora de
            # bloco temporizado, o mesmo sinal pode ser texto legítimo.
            linhas = [re.sub(r"</?(?:i|b|u|font|v|c|ruby|rt)(?:\s[^>]*)?>"
                             r"|<\d{1,2}:\d{2}[^>]*>", "", l)
                      for l in linhas]
        if linhas:
            falas.append(" ".join(l.strip() for l in linhas))
    return " ".join(falas)

def analisar(texto, wpm_leitura=200, wpm_narracao=150, transcricao=False):
    if transcricao:
        texto = limpar_transcricao(texto)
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
    ap.add_argument("--transcricao", action="store_true", help="ignora marcações de tempo SRT/WebVTT/[00:00:03]")
    ap.add_argument("--wpm-leitura", type=inteiro_positivo, default=200)
    ap.add_argument("--wpm-narracao", type=inteiro_positivo, default=150)
    a = ap.parse_args()
    try:
        texto = (pathlib.Path(a.arquivo).read_text(encoding="utf-8-sig")
                 if a.arquivo else sys.stdin.read())
    except UnicodeDecodeError:
        print("erro: arquivo não é UTF-8 válido; nada foi alterado", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"erro: não consegui ler a entrada ({e.strerror or e})", file=sys.stderr)
        return 1
    m = analisar(texto, a.wpm_leitura, a.wpm_narracao, a.transcricao)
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
