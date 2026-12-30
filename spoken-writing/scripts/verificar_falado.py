#!/usr/bin/env python3
"""Verificador determinístico de prontidão falada.

Caça só o que código decide no texto limpo: dígito, símbolo, moeda e
porcentagem não expandidos; sigla crua; parêntese e artefato visual;
referência a tela; frase acima do alarme; sequência uniforme; vírgula em
excesso; reticências e exclamação por cota; marcação de motor vazada.
Não decide naturalidade, ênfase, voz nem pronúncia contextual.

Uso:
  python3 verificar_falado.py texto.txt
  python3 verificar_falado.py --sem-tela texto.txt
  cat texto.txt | python3 verificar_falado.py -
  python3 verificar_falado.py --json texto.txt

Saída: achados nomeados com severidade e trecho. Erro bloqueia (exit 1);
aviso pede justificativa dita. Sem achado, exit 0.
"""
import argparse
import json
import re
import sys

ALARME_PALAVRAS = 25
SIGLAS_OK = {"NASA"}  # exemplo do inventário; uso real decide caso a caso


def _trecho(texto, inicio, fim):
    a = max(0, inicio - 30)
    b = min(len(texto), fim + 30)
    return " ".join(texto[a:b].split())


def _frases(texto):
    partes = re.split(r"(?<=[.!?…])\s+", texto.strip())
    return [p for p in partes if p.strip()]


def verificar(texto, sem_tela=False):
    """Devolve lista de achados: {tipo, severidade, trecho, detalhe}."""
    achados = []

    def add(tipo, severidade, m, detalhe):
        achados.append({
            "tipo": tipo, "severidade": severidade,
            "trecho": _trecho(texto, m.start(), m.end()), "detalhe": detalhe,
        })

    # Marcação de motor vazada no texto limpo: erro.
    for m in re.finditer(r"</?(?:speak|break|prosody|emphasis|say-as|sub|phoneme)\b[^>]*>"
                         r"|\[(?:short pause|long pause|pause|whispers?|sighs?|excited|laughs?|chuckles?|gasps?|sarcastic|pause short|pause long)[^\]]*\]"
                         r"|<short pause>|<long pause>", texto, re.I):
        add("marcacao-vazada", "erro", m,
            "sintaxe de motor no texto limpo; marcação é do adaptador")

    # Artefato visual: markdown, link, parêntese.
    for m in re.finditer(r"\*\*[^*]+\*\*|\*[^*\n]+\*|^#{1,6}\s|^\s*(?:[-*]|\d+[.)])\s+\S|https?://\S+|\[[^\]]+\]\([^)]+\)",
                         texto, re.M):
        add("artefato-visual", "erro", m, "markdown/link não se ouve")
    for m in re.finditer(r"\([^)]{2,}\)", texto):
        add("parentese", "aviso", m,
            "parêntese vira frase ou travessão curto, ou sai declarado")

    # Referência a tela.
    for m in re.finditer(r"\b(?:clique aqui|link abaixo|abaixo|na tabela|"
                         r"na imagem|veja a seguir|como mostra)\b", texto, re.I):
        add("referencia-visual", "erro" if sem_tela else "aviso", m,
            "só áudio: vira instrução ouvível ou sai declarado"
            if sem_tela else "conferir se o contrato tem tela")

    # Dígito, moeda, porcentagem, símbolo não expandidos.
    for m in re.finditer(r"R\$\s?\d[\d.,]*|\d+(?:[.,]\d+)?\s?%|\d{1,2}h(?:\d{2})?\b",
                         texto):
        add("numero-nao-expandido", "erro", m,
            "moeda/porcentagem/hora por extenso, sem mudar valor")
    for m in re.finditer(r"(?<![\w.,])\d[\d.,]*(?![\w%h])", texto):
        add("digito", "aviso", m,
            "número por extenso; dígito fica só se a forma é o dado")
    for m in re.finditer(r"[@#&*+=<>|~^_\\]", texto):
        add("simbolo", "aviso", m, "símbolo se diz por extenso ou sai")

    # Sigla crua: conferir leitura e conhecimento de quem ouve.
    for m in re.finditer(r"\b[A-ZÁÉÍÓÚ]{2,}\b", texto):
        if m.group() not in SIGLAS_OK:
            add("sigla-crua", "aviso", m,
                "sigla normal se conhecida; expandir na primeira vez se não")

    # Frase acima do alarme e sequência uniforme.
    frases = _frases(texto)
    tamanhos = [len(f.split()) for f in frases]
    for frase, n in zip(frases, tamanhos):
        if n > ALARME_PALAVRAS:
            m = re.search(re.escape(frase[:40]), texto)
            if m:
                add("frase-longa", "aviso", m,
                    f"{n} palavras: alarme, não cota; olhar duas vezes")
    for i in range(len(tamanhos) - 2):
        janela = tamanhos[i:i + 3]
        if max(janela) - min(janela) <= 2 and min(janela) >= 4:
            m = re.search(re.escape(frases[i][:40]), texto)
            if m:
                add("ritmo-uniforme", "aviso", m,
                    "três frases do mesmo tamanho: metralhadora provável")
            break

    # Bloco longo sem quebra: quem vagou não reentra; pede reancoragem.
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        n = len(bloco.split())
        if n > 110:
            m = re.search(re.escape(bloco[:40]), texto)
            if m:
                add("bloco-longo", "aviso", m,
                    f"{n} palavras sem quebra: pausa maior e reancoragem curta")

    # Vírgula em excesso, reticências e exclamação por cota.
    for frase in frases:
        palavras = len(frase.split())
        if palavras and frase.count(",") >= 4 and frase.count(",") / palavras > 0.18:
            m = re.search(re.escape(frase[:40]), texto)
            if m:
                add("virgula-excesso", "aviso", m,
                    "vírgula só onde se respira de verdade")
    if texto.count("...") + texto.count("…") >= 3:
        m = re.search(r"\.\.\.|…", texto)
        add("reticencias-cota", "aviso", m,
            "reticências hesita e é rara; hesitação plantada reprova")
    for m in re.finditer(r"\b[A-ZÁÉÍÓÚ]{2,}(?:\s+[A-ZÁÉÍÓÚ]{2,}){2,}\b", texto):
        add("caixa-alta-cota", "aviso", m,
            "ênfase é uma por grupo; caixa alta em sequência vira grito")
    if texto.count("!") >= 3:
        m = re.search(r"!", texto)
        add("exclamacao-cota", "aviso", m,
            "exclamação por cota vira grito; ênfase é uma por grupo")

    return achados


def duracao_faixa(texto, ppm_min=130, ppm_max=160):
    """Faixa de duração em segundos por ritmo de fala; nunca promessa."""
    palavras = len(texto.split())
    if not palavras:
        return (0, 0)
    return (round(palavras / ppm_max * 60), round(palavras / ppm_min * 60))


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Verificador determinístico de prontidão falada.")
    p.add_argument("arquivo", nargs="?", default="-",
                   help="arquivo de texto limpo, ou - para stdin")
    p.add_argument("--sem-tela", action="store_true",
                   help="contrato só áudio: referência visual vira erro")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    args = p.parse_args(argv)

    try:
        texto = sys.stdin.read() if args.arquivo == "-" else \
            open(args.arquivo, encoding="utf-8").read()
    except OSError as e:
        print(f"erro: não consegui ler {args.arquivo}: {e.strerror}",
              file=sys.stderr)
        return 2

    achados = verificar(texto, sem_tela=args.sem_tela)
    faixa = duracao_faixa(texto)
    if args.json:
        print(json.dumps({"achados": achados,
                          "duracao_segundos_faixa": faixa},
                         ensure_ascii=False, indent=2))
    else:
        for a in achados:
            print(f"{a['severidade'].upper()} {a['tipo']}: {a['detalhe']}")
            print(f"  …{a['trecho']}…")
        print(f"duração estimada: {faixa[0]}–{faixa[1]}s (faixa, não promessa)")
        if not achados:
            print("sem achados mecânicos; naturalidade é do ouvido")
    return 1 if any(a["severidade"] == "erro" for a in achados) else 0


if __name__ == "__main__":
    sys.exit(main())
