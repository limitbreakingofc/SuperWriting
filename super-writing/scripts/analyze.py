#!/usr/bin/env python3
"""Métricas editoriais e de estilometria locais. Auxilia o julgamento, não substitui.

Uso:
  analyze.py [arquivo] [--json] [--transcricao] [--lint] [--publicado]
             [--por-frase] [--limite-frase N] [--genero NOME] [--listar-generos]
             [--wpm-leitura N] [--wpm-narracao N] [--com-baseline PERFIL.json]
  analyze.py --diff FONTE RASCUNHO [--json]
  analyze.py --against RASCUNHO AMOSTRA [AMOSTRA...] [--json]
  analyze.py --baseline AMOSTRA [AMOSTRA...] [-o PERFIL.json] [--json]

Sem arquivo (no modo padrão), lê da entrada padrão. Processamento local;
só grava arquivo quando `-o` é pedido explicitamente com `--baseline`.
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

Métricas estilométricas adicionais (v4.1):
- mattr_50: Moving-Average TTR (janela de 50 palavras), independente do tamanho.
- desvio_palavras_frase, cv_frases, diff_adjacente_frases: variação de ritmo.
- taxa_ancoragem, par_abertura_sem_ancora, par_fechamento_sem_ancora: presença
  de âncoras verificáveis (números, nomes próprios internos, citações, código,
  parênteses e URLs). São sinais diagnósticos, nunca metas fixas.
- --diff: confere preservação determinística entre fonte e rascunho (números,
  negações, palavras de escopo/certeza, citações/código, URLs e nomes próprios
  novos não presentes na fonte).
- --against / --baseline: comparação descritiva contra amostras do próprio autor.

Limite conhecido: abreviação de pessoa no fim da frase seguida de maiúscula
pode ser lida como continuação (ex.: "...falou com o Dr. Ele saiu.").
Estimativas de tempo ignoram pausas, atuação e edição.
"""
import argparse, collections, json, pathlib, re, statistics, sys

ABREV = {"dr", "dra", "sr", "sra", "prof", "profa", "ex", "etc", "pág", "pag",
         "av", "ed", "vol", "cap", "fig", "obs", "aprox", "min", "máx", "max"}
# Trechos protegidos: viram uma palavra só ("x"), pontuação final do texto fica fora.
PROTEGIDO = re.compile(
    r"https?://\S+|www\.\S+"                                  # URL
    r"|[\w.+-]+@[\w-]+(?:\.[\w-]+)+"                          # e-mail
    r"|R\$\s?\d[\d.,]*"                                       # valor
    r"|\d{1,2}:\d{2}(?::\d{2})?"                              # horário dito
    r"|\d+(?:[.,]\d+)+"                                       # número/versão
    r"|(?:[A-Za-zÀ-ÿ]\.){2,}")                                # sigla E.U.A.
PALAVRA = re.compile(r"[\wÀ-ÿ]+(?:[-'][[\wÀ-ÿ]+)*".replace("[[", "["))

def normalizar(texto):
    def troca(m):
        s = m.group(0)
        fim = ""
        # Ponto final depois de URL/e-mail/valor/versão é do texto, não do trecho.
        while s and s[-1] in ".!?…" and not re.fullmatch(r"(?:[A-Za-zÀ-ÿ]\.){2,}", s):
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
    return re.sub(
        r"\b([\wÀ-ÿ]+)\.(\s+\S)?",
        lambda m: abrev(m) + (m.group(2) or "") if m.group(1).lower() in ABREV else m.group(0),
        texto,
    )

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
            linhas = [re.sub(r"</?(?:i|b|u|font|v|c|ruby|rt)(?:\s[^>]*)?>"
                             r"|<\d{1,2}:\d{2}[^>]*>", "", l)
                      for l in linhas]
        if linhas:
            falas.append(" ".join(l.strip() for l in linhas))
    return " ".join(falas)

def calcular_mattr(palavras, janela=50):
    """Moving-Average Type-Token Ratio: diversidade lexical independente da extensão."""
    if not palavras:
        return 0.0
    tokens = [p.lower() for p in palavras]
    n = len(tokens)
    if n <= janela:
        return round(len(set(tokens)) / n, 3)
    cont = collections.Counter(tokens[:janela])
    soma = len(cont) / janela
    passos = n - janela + 1
    for i in range(janela, n):
        sai = tokens[i - janela]
        cont[sai] -= 1
        if cont[sai] == 0:
            del cont[sai]
        cont[tokens[i]] += 1
        soma += len(cont) / janela
    return round(soma / passos, 3)

ANCORA_INTERNA = re.compile(
    r"\d"                                  # número, ano, percentual, valor
    r"|https?://\S+"                       # URL
    r"|`[^`]+`"                            # código/identificador inline
    r"|\([^)]{2,}\)"                       # parêntese informativo/citação
    r"|\[\d+\]"                            # nota/referência numérica
    r'|["“][^"”]{2,}["”]'                  # citação literal
)
SIGLA_MAIUSCULA = re.compile(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}\b")
NOME_INTERNO = re.compile(
    r"(?<!^)(?<![.!?…:\n]\s)(?<=[\s,(/—-])"
    r"([A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-Za-zÀ-ÿ]+(?:-[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-Za-zÀ-ÿ]+)?)\b"
)
# Palavras capitalizadas comuns que não configuram nome próprio no meio da frase em inglês.
NAO_NOME_EN = {"I", "I'm", "I've", "I'll", "I'd"}

def _frases_brutas_por_paragrafo(texto):
    """Divide texto preservando maiúsculas/números para análise de ancoragem."""
    paragrafos = []
    for bloco in re.split(r"\n\s*\n", texto.strip()):
        bloco = bloco.strip()
        if not bloco or bloco.startswith("#"):
            continue
        # Remove marcadores de lista Markdown no início das linhas para não confundir
        # a primeira palavra capitalizada de um item com nome próprio interno.
        linhas_limpas = [re.sub(r"^\s*[-*+]\s+", "", l) for l in bloco.splitlines()]
        bloco_limpo = "\n".join(linhas_limpas)
        # Protege pontos em decimais, URLs e abreviações comuns antes de fatiar.
        mascarado = re.sub(r"(https?://\S+)", lambda m: m.group(1).replace(".", "\x00"), bloco_limpo)
        mascarado = re.sub(r"(\d)\.(\d)", lambda m: m.group(1) + "\x00" + m.group(2), mascarado)
        mascarado = re.sub(
            r"\b(" + "|".join(sorted(ABREV)) + r")\.",
            lambda m: m.group(1) + "\x00",
            mascarado,
            flags=re.I,
        )
        partes = [p.replace("\x00", ".").strip() for p in re.split(r"(?:[.!?…]+(?:\s+|$)|\n+)", mascarado) if p.strip()]
        if partes:
            paragrafos.append(partes)
    return paragrafos

def _eh_nome_proprio_interno(tok):
    return tok not in NAO_NOME_EN and any(c.islower() for c in tok)

def _frase_tem_ancora(frase):
    if ANCORA_INTERNA.search(frase):
        return True
    if SIGLA_MAIUSCULA.search(frase):
        return True
    for m in NOME_INTERNO.finditer(frase):
        if _eh_nome_proprio_interno(m.group(1)):
            return True
    return False

def metricas_ancoragem(texto):
    """Mede proporção de frases com âncoras verificáveis e bordas de parágrafo sem âncora."""
    paragrafos = _frases_brutas_por_paragrafo(texto)
    total = 0
    ancoradas = 0
    abertura_sem = 0
    fechamento_sem = 0
    for par in paragrafos:
        estados = [_frase_tem_ancora(f) for f in par]
        total += len(estados)
        ancoradas += sum(estados)
        if len(par) >= 2:
            if not estados[0]:
                abertura_sem += 1
            if not estados[-1]:
                fechamento_sem += 1
    return {
        "taxa_ancoragem": round(ancoradas / total, 3) if total else 0.0,
        "par_abertura_sem_ancora": abertura_sem,
        "par_fechamento_sem_ancora": fechamento_sem,
    }

CONECTIVOS_DISCURSIVOS = re.compile(
    r"\b(?:além\s+disso|portanto|entretanto|contudo|todavia|no\s+entanto|porém|"
    r"por\s+isso|assim|dessa\s+forma|desta\s+forma|logo|ademais|consequentemente|"
    r"moreover|furthermore|however|therefore|additionally|consequently|"
    r"nevertheless|nonetheless)\b",
    re.I,
)
GRUPOS_VOGAIS = re.compile(r"[aeiouáéíóúâêôãõàü]+", re.I)

def _silabas_aprox(palavra):
    grupos = GRUPOS_VOGAIS.findall(palavra)
    return max(1, len(grupos))

def _variacao_aberturas(sents):
    """Proporção de aberturas únicas de frase (até 2 palavras iniciais)."""
    if not sents:
        return 0.0
    if len(sents) == 1:
        return 1.0
    aberturas = [tuple(p.lower() for p in s[:2]) for s in sents]
    return round(len(set(aberturas)) / len(aberturas), 3)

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
    media = (len(palavras) / len(sents)) if sents else 0.0
    desvio = statistics.pstdev(lens) if len(lens) >= 2 else 0.0
    cv = (desvio / media) if (media > 0 and len(lens) >= 2) else 0.0
    diff_adj = (
        sum(abs(a - b) for a, b in zip(lens, lens[1:])) / (len(lens) - 1)
        if len(lens) >= 2 else 0.0
    )
    palavras_alfa = [p for p in palavras if p.isalpha()]
    silabas_por_palavra = (
        sum(_silabas_aprox(p) for p in palavras_alfa) / len(palavras_alfa)
        if palavras_alfa else 0.0
    )
    # Flesch adaptado ao português (Martins et al., 1996 / NILC-USP); sinal diagnóstico.
    flesch_pt = (
        round(248.835 - (1.015 * media) - (84.6 * silabas_por_palavra), 1)
        if (sents and palavras_alfa) else 0.0
    )
    conectivos = len(CONECTIVOS_DISCURSIVOS.findall(texto))
    dens_conectivos = round((conectivos / len(palavras)) * 100, 2) if palavras else 0.0
    anc = metricas_ancoragem(texto)
    return {
        "palavras": len(palavras),
        "frases": len(sents),
        "media_palavras_frase": round(media, 1) if sents else 0.0,
        "frase_mais_longa": max(lens, default=0),
        "desvio_palavras_frase": round(desvio, 2),
        "cv_frases": round(cv, 3),
        "diff_adjacente_frases": round(diff_adj, 2),
        "variacao_aberturas": _variacao_aberturas(sents),
        "densidade_conectivos": dens_conectivos,
        "flesch_pt": flesch_pt,
        "diversidade_lexical": round(len({p.lower() for p in palavras}) / len(palavras), 2) if palavras else 0.0,
        "mattr_50": calcular_mattr(palavras, 50),
        "taxa_ancoragem": anc["taxa_ancoragem"],
        "par_abertura_sem_ancora": anc["par_abertura_sem_ancora"],
        "par_fechamento_sem_ancora": anc["par_fechamento_sem_ancora"],
        "leitura_min": round(len(palavras) / wpm_leitura, 2),
        "narracao_min": round(len(palavras) / wpm_narracao, 2),
        "repetidas": [w for w, c in contagem.most_common(10) if c > 2],
    }

# --- Preservação determinística (--diff) ---

NUM_TOKEN = re.compile(r"(?:R\$\s?|\$\s?)?\d+(?:[.,]\d+)*%?")
URL_TOKEN = re.compile(r"https?://[^\s)>\]\"']+")
CITACAO_OU_CODIGO = re.compile(r'`([^`]+)`|"([^"\n]{3,})"|“([^”\n]{3,})”')
NEGACOES = re.compile(
    r"\b(?:não|nunca|jamais|nenhum|nenhuma|ninguém|nada|nem|sem|"
    r"not|never|no|none|neither|nor|without)\b|\b[a-z]+n't\b",
    re.I,
)
ESCOPO_CERTEZA = re.compile(
    r"\b(?:se|salvo|exceto|apenas|somente|talvez|provavelmente|pode|podem|"
    r"tende|tendem|cerca\s+de|pelo\s+menos|em\s+média|geralmente|frequentemente|"
    r"até|condição|ressalva|"
    r"if|unless|except|only|maybe|probably|may|might|most|some|about|"
    r"at\s+least|roughly|typically)\b",
    re.I,
)

def _extrair_numeros(texto):
    achados = []
    for m in NUM_TOKEN.finditer(texto):
        tok = re.sub(r"\s+", " ", m.group(0).strip())
        achados.append(tok)
    return collections.Counter(achados)

def _extrair_citacoes(texto):
    out = set()
    for m in CITACAO_OU_CODIGO.finditer(texto):
        val = next(g for g in m.groups() if g is not None).strip()
        if val:
            out.add(val)
    return out

def _extrair_nomes_internos(texto):
    nomes = set()
    for par in _frases_brutas_por_paragrafo(texto):
        for frase in par:
            for m in NOME_INTERNO.finditer(frase):
                if _eh_nome_proprio_interno(m.group(1)):
                    nomes.add(m.group(1))
    return nomes

def diff_preservacao(fonte, rascunho):
    """Compara preservação objetiva de fatos, negações, escopo, citações, URLs e entidades."""
    num_src = _extrair_numeros(fonte)
    num_dst = _extrair_numeros(rascunho)
    num_perdidos = sorted((num_src - num_dst).elements())
    num_novos = sorted((num_dst - num_src).elements())

    neg_src = len(NEGACOES.findall(fonte))
    neg_dst = len(NEGACOES.findall(rascunho))

    esc_src = collections.Counter(m.group(0).lower() for m in ESCOPO_CERTEZA.finditer(fonte))
    esc_dst = collections.Counter(m.group(0).lower() for m in ESCOPO_CERTEZA.finditer(rascunho))
    esc_perdidos = {k: [esc_src[k], esc_dst.get(k, 0)] for k in sorted(esc_src) if esc_dst.get(k, 0) < esc_src[k]}

    cit_src = _extrair_citacoes(fonte)
    cit_dst = _extrair_citacoes(rascunho)
    cit_perdidas = sorted(cit_src - cit_dst)

    url_src = {u.rstrip(".,;:!?") for u in URL_TOKEN.findall(fonte)}
    url_dst = {u.rstrip(".,;:!?") for u in URL_TOKEN.findall(rascunho)}
    url_perdidas = sorted(url_src - url_dst)

    palavras_fonte = set(PALAVRA.findall(fonte))
    palavras_fonte_lower = {p.lower() for p in palavras_fonte}
    nomes_novos = sorted(
        n for n in _extrair_nomes_internos(rascunho)
        if n not in palavras_fonte and n.lower() not in palavras_fonte_lower
    )

    m_src = analisar(fonte)
    m_dst = analisar(rascunho)
    return {
        "palavras": [m_src["palavras"], m_dst["palavras"]],
        "perdidos": {
            "numeros": num_perdidos,
            "negacoes": [neg_src, neg_dst],
            "escopo_certeza": esc_perdidos,
            "citacoes_e_codigo": cit_perdidas,
            "urls": url_perdidas,
        },
        "acrescentados": {
            "numeros": num_novos,
            "nomes_proprios": nomes_novos,
        },
    }

# --- Baseline autoral (--baseline / --against) ---

CHAVES_ESTILO = (
    "media_palavras_frase",
    "desvio_palavras_frase",
    "cv_frases",
    "diff_adjacente_frases",
    "mattr_50",
    "taxa_ancoragem",
)

def construir_baseline(textos, nomes=None):
    """Cria baseline descritivo a partir de amostras do próprio autor."""
    if not textos:
        raise ValueError("forneça pelo menos uma amostra do autor")
    resultados = [analisar(t) for t in textos]
    palavras_totais = sum(r["palavras"] for r in resultados)
    medias = {
        k: round(sum(r[k] for r in resultados) / len(resultados), 3)
        for k in CHAVES_ESTILO
    }
    return {
        "amostras": len(resultados),
        "fontes": list(nomes) if nomes else [],
        "palavras_totais": palavras_totais,
        "aviso_amostra_curta": palavras_totais < 150,
        "metricas": medias,
    }

def comparar_com_baseline(texto, baseline):
    """Compara descritivamente um rascunho contra um baseline do autor (sem metas rígidas)."""
    m = analisar(texto)
    ref = baseline["metricas"]
    comp = {}
    for k in CHAVES_ESTILO:
        comp[k] = {
            "rascunho": m[k],
            "baseline": ref[k],
            "delta": round(m[k] - ref[k], 3),
        }
    return {
        "palavras_rascunho": m["palavras"],
        "amostras_baseline": baseline.get("amostras", 0),
        "palavras_baseline": baseline.get("palavras_totais", 0),
        "aviso_amostra_curta": baseline.get("aviso_amostra_curta", False),
        "comparacao": comp,
    }

# --- Lint objetivo de superfície (--lint) ---

VOCAB_IA = re.compile(
    r"\b(?:mergulhamos|mergulhar\s+em|jornada\s+(?:fascinante|transformadora)|"
    r"vale\s+ressaltar|alavancar|potencializar|ecossistema|robusto|abrangente|"
    r"fomentar|no\s+cenário\s+atual|em\s+um\s+mundo\s+onde|a\s+verdade\s+é\s+que|"
    r"delve|tapestry|leverage)\b",
    re.I,
)
CONTRASTE_FALSO = re.compile(
    r"\b(?:não\s+é\s+sobre\s+[^.,;\n]+,\s*é\s+sobre|mais\s+do\s+que\s+[^.,;\n]+,\s*é|"
    r"not\s+just\s+[^.,;\n]+,\s*(?:it's|but))\b",
    re.I,
)
ARTEFATO_CHATBOT = re.compile(
    r"(?:^\s*claro!\s*aqui\s+está|\bespero\s+que\s+este\s+e-?mail\s+o\s+encontre\s+bem\b|"
    r"\bcomo\s+uma?\s+(?:ia|inteligência\s+artificial|modelo\s+de\s+linguagem)\b)",
    re.I | re.M,
)
DATA_RELATIVA = re.compile(
    r"\b(?:hoje|ontem|amanhã|semana\s+que\s+vem|mês\s+que\s+vem)\b",
    re.I,
)
TAXA_SUSPEITA = re.compile(
    r"\bde\s+\d+(?:[.,]\d+)?%\s+para\s+\d+(?:[.,]\d+)?%[^.\n]*?\b\d+(?:[.,]\d+)?%",
    re.I,
)
GERUNDIO_AVALIATIVO = re.compile(
    r",\s+(?:destacando|sublinhando|enfatizando|garantindo|refletindo|"
    r"demonstrando|evidenciando|ressaltando|fomentando|mostrando\s+como)\b[^.\n]*",
    re.I,
)
EVITACAO_COPULA = re.compile(
    r"\b(?:serve\s+como\s+(?:um|uma)\s+testemunho|ergue-se\s+como|"
    r"destaca-se\s+como\s+(?:um|uma)\s+marco|atua\s+como\s+catalisador|"
    r"ostenta\s+(?:uma|um)\s+(?:impressionante|ampla|vasta))\b",
    re.I,
)
FECHAMENTO_CLICHE = re.compile(
    r"\b(?:em\s+suma,|diante\s+do\s+exposto,|o\s+futuro\s+(?:é|parece)\s+promissor|"
    r"em\s+última\s+análise,|resta\s+saber\s+o\s+que\s+o\s+futuro\s+reserva)\b",
    re.I,
)
STOPWORDS_PT = {
    "de", "da", "do", "das", "dos", "e", "em", "na", "no", "nas", "nos",
    "para", "por", "com", "sem", "como", "que", "o", "a", "os", "as",
    "um", "uma", "uns", "umas", "ao", "aos", "à", "às", "ou", "sobre",
}
MARCADOR_PT = re.compile(
    r"[áéíóúâêôãõç]|\b(?:de|da|do|das|dos|para|com|como|que|em|no|na|uma|por|sobre)\b",
    re.I,
)

def _titulos_title_case_ptbr(texto):
    """Detecta títulos Markdown em PT-BR com capitalização em Title Case decalcada do inglês."""
    achados = []
    for linha in texto.splitlines():
        m = re.match(r"^#{1,6}\s+(.+?)\s*$", linha)
        if not m:
            continue
        titulo = m.group(1)
        if not MARCADOR_PT.search(titulo):
            continue
        palavras = re.findall(r"[A-Za-zÀ-ÿ]+", titulo)
        relevantes = [p for p in palavras[1:] if p.lower() not in STOPWORDS_PT and not p.isupper()]
        if len(relevantes) >= 3:
            capitalizadas = sum(1 for p in relevantes if p[0].isupper())
            if capitalizadas / len(relevantes) >= 0.7:
                achados.append(titulo)
    return achados

def lint_texto(texto, publicado=False):
    """Alertas objetivos de superfície. Auxilia a revisão, não substitui julgamento."""
    alertas = []
    travessoes = texto.count("—")
    if travessoes >= 2:
        alertas.append({"regra": "travessao_em_excesso", "ocorrencias": travessoes,
                        "sugestao": "reduzir travessões; usar ponto, vírgula ou parênteses"})
    vocab = sorted({m.group(0).lower() for m in VOCAB_IA.finditer(texto)})
    if len(vocab) >= 2:
        alertas.append({"regra": "vocabulario_ia_em_conjunto", "itens": vocab,
                        "sugestao": "substituir vocabulário genérico por fatos e verbos concretos"})
    contrastes = [m.group(0) for m in CONTRASTE_FALSO.finditer(texto)]
    if contrastes:
        alertas.append({"regra": "contraste_falso", "trechos": contrastes,
                        "sugestao": "dizer o ponto direto sem molde 'não é sobre X, é sobre Y'"})
    chat = [m.group(0).strip() for m in ARTEFATO_CHATBOT.finditer(texto)]
    if chat:
        alertas.append({"regra": "artefato_chatbot", "trechos": chat,
                        "sugestao": "remover preâmbulo ou fórmula pronta de assistente"})
    gerundios = [m.group(0).strip() for m in GERUNDIO_AVALIATIVO.finditer(texto)]
    if gerundios:
        alertas.append({"regra": "gerundio_avaliativo_final", "trechos": gerundios,
                        "sugestao": "cortar o comentário final em gerúndio ou transformá-lo em fato concreto"})
    copulas = [m.group(0).strip() for m in EVITACAO_COPULA.finditer(texto)]
    if copulas:
        alertas.append({"regra": "evitacao_copula", "trechos": copulas,
                        "sugestao": "usar 'é', 'tem' ou verbo específico no lugar da fórmula inflada"})
    fechamentos = [m.group(0).strip() for m in FECHAMENTO_CLICHE.finditer(texto)]
    if fechamentos:
        alertas.append({"regra": "fechamento_cliche", "trechos": fechamentos,
                        "sugestao": "terminar no último fato ou na consequência concreta sem anúncio"})
    titulos_tc = _titulos_title_case_ptbr(texto)
    if titulos_tc:
        alertas.append({"regra": "titulo_title_case_ptbr", "itens": titulos_tc,
                        "sugestao": "em português, capitalizar só a primeira palavra e nomes próprios em títulos"})
    hashtags = re.findall(r"#[A-Za-zÀ-ÿ0-9_]+", texto)
    if len(hashtags) > 60:
        alertas.append({"regra": "excesso_hashtags", "ocorrencias": len(hashtags),
                        "sugestao": "acima de 60 hashtags o YouTube ignora todas"})
    tags_minusculas = [h for h in hashtags if len(h) >= 12 and h[1:] == h[1:].lower() and h[1:].isalpha()]
    if tags_minusculas:
        alertas.append({"regra": "hashtag_sem_capitalizacao", "itens": tags_minusculas,
                        "sugestao": "capitalizar cada palavra da hashtag (#CinemaEmCasa)"})
    for m in TAXA_SUSPEITA.finditer(texto):
        trecho = m.group(0)
        if "ponto" not in trecho.lower():
            alertas.append({"regra": "ponto_percentual", "trecho": trecho,
                            "sugestao": "conferir se a diferença entre duas taxas deveria estar em pontos percentuais"})
    if publicado:
        relativas = sorted({m.group(0).lower() for m in DATA_RELATIVA.finditer(texto)})
        if relativas:
            alertas.append({"regra": "data_relativa_publicada", "itens": relativas,
                            "sugestao": "trocar referência relativa por dia e mês em texto publicado/gravado"})
    return alertas

# --- Diagnóstico cirúrgico por frase (--por-frase) e referência por gênero (--genero) ---

NOMINALIZACAO = re.compile(
    r"\b[a-zà-ÿ]{4,}(?:ção|ções|mento|mentos|dade|dades|ismo|ismos|tion|tions|ment|ments|ness)\b",
    re.I,
)

def diagnosticar_frases(texto, limite_palavras=32):
    """Aponta frase a frase apenas sinais objetivos acionáveis para edição cirúrgica."""
    achados = []
    for pi, par in enumerate(_frases_brutas_por_paragrafo(texto), start=1):
        for fi, frase in enumerate(par, start=1):
            palavras = PALAVRA.findall(normalizar(frase))
            n = len(palavras)
            sinais = []
            if n > limite_palavras:
                sinais.append(f"frase_longa({n}>{limite_palavras})")
            if n >= 12 and not _frase_tem_ancora(frase):
                sinais.append("sem_ancora")
            if len(CONECTIVOS_DISCURSIVOS.findall(frase)) >= 2:
                sinais.append("conectivos_acumulados")
            if len(NOMINALIZACAO.findall(frase)) >= 3:
                sinais.append("nominalizacao_alta")
            if GERUNDIO_AVALIATIVO.search(frase):
                sinais.append("gerundio_avaliativo")
            if sinais:
                trecho = frase if len(frase) <= 140 else frase[:137].rstrip() + "..."
                achados.append({
                    "paragrafo": pi,
                    "frase": fi,
                    "palavras": n,
                    "sinais": sinais,
                    "trecho": trecho,
                })
    return achados

def carregar_generos_ptbr(caminho=None):
    arq = pathlib.Path(caminho) if caminho else pathlib.Path(__file__).resolve().parent / "baselines_ptbr.json"
    return json.loads(arq.read_text(encoding="utf-8"))

def comparar_com_genero(metricas, genero, tabela=None):
    """Compara métricas do texto contra faixas editoriais orientativas em PT-BR."""
    dados = tabela if tabela is not None else carregar_generos_ptbr()
    generos = dados.get("generos", {})
    if genero not in generos:
        validos = ", ".join(sorted(generos))
        raise ValueError(f"gênero desconhecido: {genero!r} (disponíveis: {validos})")
    info = generos[genero]
    comp = {}
    for k, (lo, hi) in info["faixas"].items():
        v = metricas.get(k)
        if v is None:
            continue
        if v < lo:
            status = "abaixo"
        elif v > hi:
            status = "acima"
        else:
            status = "dentro"
        comp[k] = {"valor": v, "faixa": [lo, hi], "status": status}
    return {
        "genero": genero,
        "descricao": info.get("descricao", ""),
        "aviso": dados.get("aviso", ""),
        "comparacao": comp,
    }

def inteiro_positivo(valor):
    try:
        n = int(valor)
    except ValueError:
        raise argparse.ArgumentTypeError(f"velocidade inválida: {valor!r}")
    if n <= 0:
        raise argparse.ArgumentTypeError("velocidade deve ser inteiro positivo")
    return n

def _ler_arquivo(caminho):
    try:
        return pathlib.Path(caminho).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        print(f"erro: arquivo não é UTF-8 válido ({caminho}); nada foi alterado", file=sys.stderr)
        return None
    except OSError as e:
        print(f"erro: não consegui ler {caminho} ({e.strerror or e})", file=sys.stderr)
        return None

def main():
    ap = argparse.ArgumentParser(description="Métricas editoriais e estilométricas locais.")
    ap.add_argument("arquivo", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--transcricao", action="store_true", help="ignora marcações de tempo SRT/WebVTT/[00:00:03]")
    ap.add_argument("--lint", action="store_true", help="inclui alertas objetivos de superfície editorial")
    ap.add_argument("--publicado", action="store_true", help="com --lint, sinaliza datas relativas (hoje/amanhã)")
    ap.add_argument("--por-frase", action="store_true", help="aponta frase a frase sinais objetivos para edição cirúrgica")
    ap.add_argument("--limite-frase", type=inteiro_positivo, default=32, help="teto de palavras para marcar frase_longa em --por-frase")
    ap.add_argument("--genero", metavar="NOME", help="compara métricas contra faixa editorial orientativa PT-BR (ex.: noticia, tecnico, email, roteiro_falado, ensaio)")
    ap.add_argument("--listar-generos", action="store_true", help="lista os gêneros PT-BR disponíveis para --genero")
    ap.add_argument("--wpm-leitura", type=inteiro_positivo, default=200)
    ap.add_argument("--wpm-narracao", type=inteiro_positivo, default=150)
    ap.add_argument("--diff", nargs=2, metavar=("FONTE", "RASCUNHO"),
                    help="compara preservação objetiva entre arquivo fonte e rascunho")
    ap.add_argument("--against", nargs="+", metavar="ARQ",
                    help="compara RASCUNHO contra uma ou mais AMOSTRAS do autor")
    ap.add_argument("--baseline", nargs="+", metavar="AMOSTRA",
                    help="cria perfil descritivo JSON a partir de amostras do autor")
    ap.add_argument("-o", "--output", help="caminho para salvar o JSON gerado por --baseline")
    ap.add_argument("--com-baseline", metavar="PERFIL.json",
                    help="compara o texto analisado contra um perfil baseline salvo")
    a = ap.parse_args()

    if a.listar_generos:
        dados = carregar_generos_ptbr()
        if a.json:
            print(json.dumps(dados, ensure_ascii=False, indent=2))
        else:
            print(dados["aviso"])
            for nome, info in dados["generos"].items():
                print(f"- {nome}: {info['descricao']}")
        return 0

    if a.diff:
        fonte = _ler_arquivo(a.diff[0])
        rascunho = _ler_arquivo(a.diff[1])
        if fonte is None or rascunho is None:
            return 1
        d = diff_preservacao(fonte, rascunho)
        if a.json:
            print(json.dumps(d, ensure_ascii=False))
        else:
            p = d["perdidos"]
            ac = d["acrescentados"]
            print(f"palavras: {d['palavras'][0]} -> {d['palavras'][1]}")
            print(f"negacoes: {p['negacoes'][0]} -> {p['negacoes'][1]}")
            print("numeros_perdidos:", ", ".join(p["numeros"]) or "nenhum")
            print("numeros_novos:", ", ".join(ac["numeros"]) or "nenhum")
            print("escopo_reduzido:", json.dumps(p["escopo_certeza"], ensure_ascii=False) if p["escopo_certeza"] else "nenhum")
            print("citacoes_perdidas:", ", ".join(p["citacoes_e_codigo"]) or "nenhuma")
            print("urls_perdidas:", ", ".join(p["urls"]) or "nenhuma")
            print("nomes_proprios_novos:", ", ".join(ac["nomes_proprios"]) or "nenhum")
        return 0

    if a.baseline:
        textos = []
        for caminho in a.baseline:
            t = _ler_arquivo(caminho)
            if t is None:
                return 1
            textos.append(t)
        perfil = construir_baseline(textos, nomes=a.baseline)
        if a.output:
            pathlib.Path(a.output).write_text(json.dumps(perfil, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if a.json or not a.output:
            print(json.dumps(perfil, ensure_ascii=False, indent=2))
        else:
            print(f"baseline salvo em {a.output} ({perfil['amostras']} amostra(s), {perfil['palavras_totais']} palavras)")
        return 0

    if a.against:
        if len(a.against) < 2:
            print("erro: --against exige RASCUNHO seguido de pelo menos uma AMOSTRA", file=sys.stderr)
            return 1
        rascunho = _ler_arquivo(a.against[0])
        if rascunho is None:
            return 1
        amostras = []
        for caminho in a.against[1:]:
            t = _ler_arquivo(caminho)
            if t is None:
                return 1
            amostras.append(t)
        perfil = construir_baseline(amostras, nomes=a.against[1:])
        comp = comparar_com_baseline(rascunho, perfil)
        if a.json:
            print(json.dumps(comp, ensure_ascii=False))
        else:
            if comp["aviso_amostra_curta"]:
                print("aviso: amostras do autor somam menos de 150 palavras; trate como sinal fraco")
            for k, vals in comp["comparacao"].items():
                print(f"{k}: rascunho={vals['rascunho']} baseline={vals['baseline']} delta={vals['delta']:+}")
        return 0

    if a.arquivo:
        texto = _ler_arquivo(a.arquivo)
        if texto is None:
            return 1
    else:
        texto = sys.stdin.read()

    m = analisar(texto, a.wpm_leitura, a.wpm_narracao, a.transcricao)
    base_diag = limpar_transcricao(texto) if a.transcricao else texto
    if a.lint:
        m["lint"] = lint_texto(base_diag, publicado=a.publicado)
    if a.por_frase:
        m["diagnostico_frases"] = diagnosticar_frases(base_diag, limite_palavras=a.limite_frase)
    if a.genero:
        try:
            m["comparacao_genero"] = comparar_com_genero(m, a.genero)
        except ValueError as e:
            print(f"erro: {e}", file=sys.stderr)
            return 1
    if a.com_baseline:
        bruto = _ler_arquivo(a.com_baseline)
        if bruto is None:
            return 1
        try:
            perfil = json.loads(bruto)
            # Aceita tanto JSON de --baseline quanto perfil completo de voice_profile.py.
            base_obj = perfil["baseline"] if isinstance(perfil.get("baseline"), dict) else perfil
            m["comparacao_baseline"] = comparar_com_baseline(texto, base_obj)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"erro: perfil baseline inválido ({e})", file=sys.stderr)
            return 1

    if a.json:
        print(json.dumps(m, ensure_ascii=False))
    else:
        print(f"palavras={m['palavras']} frases={m['frases']} "
              f"media_palavras_frase={m['media_palavras_frase']} frase_mais_longa={m['frase_mais_longa']} "
              f"cv_frases={m['cv_frases']}")
        print(f"diversidade_lexical={m['diversidade_lexical']} mattr_50={m['mattr_50']} "
              f"taxa_ancoragem={m['taxa_ancoragem']} flesch_pt={m['flesch_pt']} "
              f"leitura_min={m['leitura_min']} narracao_min={m['narracao_min']}")
        print("repetidas:", ", ".join(m["repetidas"]) or "nenhuma")
        if a.lint:
            if m["lint"]:
                print("lint:")
                for item in m["lint"]:
                    print(" -", json.dumps(item, ensure_ascii=False))
            else:
                print("lint: nenhum alerta")
        if a.por_frase:
            if m["diagnostico_frases"]:
                print("diagnostico_frases:")
                for item in m["diagnostico_frases"]:
                    print(f" - P{item['paragrafo']}.F{item['frase']} ({item['palavras']}p) [{', '.join(item['sinais'])}]: {item['trecho']}")
            else:
                print("diagnostico_frases: nenhuma frase sinalizada")
        if "comparacao_genero" in m:
            cg = m["comparacao_genero"]
            print(f"comparacao_genero ({cg['genero']} — orientativo):")
            for k, vals in cg["comparacao"].items():
                print(f" - {k}: {vals['valor']} (faixa {vals['faixa'][0]}..{vals['faixa'][1]} -> {vals['status']})")
        if "comparacao_baseline" in m:
            comp = m["comparacao_baseline"]
            print("comparacao_baseline:")
            for k, vals in comp["comparacao"].items():
                print(f" - {k}: rascunho={vals['rascunho']} baseline={vals['baseline']} delta={vals['delta']:+}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
