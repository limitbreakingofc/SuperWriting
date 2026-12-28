#!/usr/bin/env python3
"""Métricas editoriais e de estilometria locais. Auxilia o julgamento, não substitui.

Uso:
  analyze.py [arquivo] [--json] [--transcricao] [--lint] [--publicado]
             [--por-frase] [--triagem] [--limite-frase N] [--genero NOME]
             [--listar-generos] [--wpm-leitura N] [--wpm-narracao N]
             [--com-baseline PERFIL.json]
  analyze.py --diff FONTE RASCUNHO [--json]   (sai 2 se a trava factual reprova)
  analyze.py --inventario ARQUIVO [--json]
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
- mtld: Measure of Textual Lexical Diversity (limiar TTR 0,72, ida e volta),
  menos sensível ao tamanho que o TTR bruto; complementa o MATTR.
- --triagem: faixa interna (limpo / revisar_pontual / reconstruir) a partir dos
  sinais existentes. Faixa NÃO é score de detector nem meta; texto limpo não
  se reescreve. Lint e triagem mascaram código, citação, URL e bloco marcado
  (<!-- ignorar -->...<!-- /ignorar -->); alertas saem em ordem "Fix first"
  (menor custo de correção, maior impacto primeiro). Sinal fraco só dispara
  com vizinho forte no mesmo parágrafo.
- --diff inclui o inventário factual nomeado (nomes próprios, números, datas,
  negações, grau/alcance) da fonte e reprova a candidata (código de saída 2) quando a trava
  é violada: entidade perdida ou inventada, número/data trocado, negação
  acrescentada ou removida, citação/código ou URL perdida. É um alarme
  determinístico de fidelidade, não aprovação de qualidade ou de sentido:
  diferença só de forma (separador PT/EN, "%" corrigido para "pontos
  percentuais", número da base repetido, data em outro formato) sai em
  `diferencas_forma`, separada das violações factuais, para conferência
  humana. Número ou nome novo sem base continua violação.
- --against/--baseline incluem distância de voz Burrows Delta com palavras
  funcionais PT-BR (exige 2+ amostras para o desvio entre amostras), com
  limiar calibrado nas próprias amostras, nunca limiar universal.
- desvio_palavras_frase, cv_frases, diff_adjacente_frases: variação de ritmo.
- taxa_ancoragem, par_abertura_sem_ancora, par_fechamento_sem_ancora: presença
  de âncoras verificáveis (números, nomes próprios internos, citações, código,
  parênteses e URLs). São sinais diagnósticos, nunca metas fixas.
- --diff: confere preservação determinística entre fonte e rascunho (números,
  negações, escopo/certeza, grau/alcance, citações/código, URLs, nomes
  novos e frases/parágrafos contra a fonte).
- --against / --baseline: comparação descritiva contra amostras do próprio autor.

Limite conhecido: abreviação de pessoa no fim da frase seguida de maiúscula
pode ser lida como continuação (ex.: "...falou com o Dr. Ele saiu.").
Estimativas de tempo ignoram pausas, atuação e edição.
"""
import argparse, collections, decimal, json, pathlib, re, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from contrato_saida import (adicionar_argumentos_contrato, deduplicar,
                           formatar_violacoes, hash_curto, violacao)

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

def _mtld_um_sentido(tokens, limiar=0.72):
    """Fatores MTLD num sentido: trecho até o TTR cair ao limiar conta 1 fator."""
    fatores = 0.0
    tipos = set()
    contagem = 0
    for tok in tokens:
        tipos.add(tok)
        contagem += 1
        if len(tipos) / contagem <= limiar:
            fatores += 1
            tipos = set()
            contagem = 0
    if contagem:
        ttr = len(tipos) / contagem
        # Fator parcial proporcional ao quanto o TTR desceu rumo ao limiar.
        fatores += (1.0 - ttr) / (1.0 - limiar) if ttr < 1.0 else 0.0
    return fatores

def calcular_mtld(palavras, limiar=0.72):
    """MTLD (McCarthy & Jarvis): comprimento médio do trecho que mantém TTR >= limiar.

    Média dos sentidos ida e volta. Texto curto e sem repetição não fecha
    fator: o valor satura no nº de palavras, por isso MTLD de texto curto é
    sinal fraco. Maior = vocabulário sustentado por mais tempo, não "melhor".
    """
    tokens = [p.lower() for p in palavras]
    n = len(tokens)
    if n == 0:
        return 0.0
    valores = []
    for seq in (tokens, tokens[::-1]):
        fatores = _mtld_um_sentido(seq, limiar)
        valores.append(n / fatores if fatores > 0 else float(n))
    return round(sum(valores) / len(valores), 2)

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

def _frases_com_span(texto):
    """Frases por parágrafo com span [início, fim) no texto original.

    texto[inicio:fim] é o trecho da frase (sem espaços das bordas). Título
    Markdown que abre o bloco fica fora; marcador de lista vira espaço (mesmo
    comprimento, span intacto) para a primeira palavra do item não virar nome
    próprio interno. Pontos de URL, decimal, abreviação e ponto colado em
    palavra (exemplo.com) não encerram frase.
    """
    paragrafos = []
    # Mascara blocos cercados mantendo quebras de linha e comprimento exato
    # para preservar spans [inicio, fim) no texto original sem contaminar prosa.
    texto_sem_codigo = re.sub(
        r"```.*?```",
        lambda m: re.sub(r"[^\n]", " ", m.group(0)),
        texto,
        flags=re.S,
    )
    # Blocos separados por linha em branco, com deslocamento no original.
    blocos = []
    inicio = 0
    for m in re.finditer(r"\n\s*\n", texto_sem_codigo):
        blocos.append((inicio, texto_sem_codigo[inicio:m.start()]))
        inicio = m.end()
    blocos.append((inicio, texto_sem_codigo[inicio:]))
    for desloc, bloco in blocos:
        if not bloco.strip() or bloco.lstrip().startswith("#"):
            continue
        mascarado = re.sub(
            r"(?m)^(\s*)(?:[-*+]|\d+[.)])(\s+)",
            lambda m: m.group(1)
            + (" " * (len(m.group(0)) - len(m.group(1)) - len(m.group(2))))
            + m.group(2),
            bloco,
        )
        mascarado = re.sub(r"(https?://\S+)",
                           lambda m: m.group(1).replace(".", "\x00"), mascarado)
        mascarado = re.sub(r"(\d)\.(\d)", lambda m: m.group(1) + "\x00" + m.group(2), mascarado)
        mascarado = re.sub(
            r"\b(" + "|".join(sorted(ABREV)) + r")\.",
            lambda m: m.group(1) + "\x00",
            mascarado,
            flags=re.I,
        )
        mascarado = re.sub(r"\.(?=\S)", "\x00", mascarado)
        frases = []
        for m in re.finditer(r"[^\n.!?…]+(?:[.!?…]+(?=\s|$))?", mascarado):
            bruto = m.group(0)
            trecho = bruto.replace("\x00", ".").strip()
            if not trecho:
                continue
            ini = desloc + m.start() + (len(bruto) - len(bruto.lstrip()))
            frases.append((trecho, ini, ini + len(trecho)))
        if frases:
            paragrafos.append(frases)
    return paragrafos

def _frases_brutas_por_paragrafo(texto):
    """Divide texto preservando maiúsculas/números para análise de ancoragem."""
    return [[frase for frase, _, _ in par] for par in _frases_com_span(texto)]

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
    texto_prosa = re.sub(r"```.*?```", " ", texto, flags=re.S)
    texto_prosa = re.sub(r"`[^`\n]+`", " ", texto_prosa)
    texto_prosa = re.sub(r"https?://\S+", " ", texto_prosa)
    conectivos = len(CONECTIVOS_DISCURSIVOS.findall(texto_prosa))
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
        "mtld": calcular_mtld(palavras),
        "taxa_ancoragem": anc["taxa_ancoragem"],
        "par_abertura_sem_ancora": anc["par_abertura_sem_ancora"],
        "par_fechamento_sem_ancora": anc["par_fechamento_sem_ancora"],
        "leitura_min": round(len(palavras) / wpm_leitura, 2),
        "narracao_min": round(len(palavras) / wpm_narracao, 2),
        "repetidas": [w for w, c in contagem.most_common(10) if c > 2],
    }

# --- Preservação determinística (--diff) ---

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
# Grau e alcance são fato: cortar "fluently", "up to", "até" ou
# "no máximo" na simplificação perde o limite que a fonte afirmou.
# Perda sai listada para conferência (equivalente real passa), não
# como violação automática, porque sinônimo de grau é leitura.
GRAU_ALCANCE = re.compile(
    r"\b(?:até|no\s+máximo|ao\s+máximo|integral|integralmente|plenamente|"
    r"inteiramente|fluently|up\s+to|maximum|at\s+most|full|fully|within)\b",
    re.I,
)

def _grau_alcance(texto):
    return collections.Counter(
        re.sub(r"\s+", " ", m.group(0).lower())
        for m in GRAU_ALCANCE.finditer(texto))

# Avaliação e perspectiva do autor também são fato: apagar "robusto",
# "consistência", "marco" ou "bem posicionado para crescer" na subtração
# muda o que a fonte afirma sobre qualidade, peso e direção futura.
# Como o grau, a perda sai listada para conferência, não como violação:
# equivalente no mesmo grau ("forte", "passo importante") é leitura e
# passa; corte seco ou rebaixamento é fato perdido. A lista é alarme
# de inventário, não lista de palavra banida nem de palavra obrigatória.
AVALIACAO = re.compile(
    r"\b(?:robust[oa]s?|consistente?s?|consistência|significativ[oa]s?|"
    r"marco|compromisso|bem\s+posicionad[oa]s?|prepara\s+o\s+caminho|"
    r"robust|consistent|consistency|significant|milestone|commitment|"
    r"well\s+positioned|paves\s+the\s+way)\b",
    re.I,
)

def _avaliacao(texto):
    return collections.Counter(
        re.sub(r"\s+", " ", m.group(0).lower())
        for m in AVALIACAO.finditer(texto))

# Menção numérica com valor e tipo: a comparação é por valor+tipo, não
# pela grafia. Tipos: "numero", "percentual", "pontos_percentuais" e
# "moeda:<código>". Percentual e pontos percentuais do mesmo valor são
# compatíveis como diferença de forma (correção legítima, ex.: "queda de
# 4%" -> "4 pontos percentuais"); número puro contra percentual/moeda e
# troca de moeda continuam violação factual, para não mascarar invenção.
_MOEDA_SIMBOLO = {"R$": "BRL", "US$": "USD", "$": "USD", "€": "EUR", "£": "GBP"}
_MOEDA_PALAVRA = {"real": "BRL", "reais": "BRL", "dólar": "USD", "dólares": "USD",
                  "dolar": "USD", "dolares": "USD", "dollar": "USD",
                  "dollars": "USD", "euro": "EUR", "euros": "EUR",
                  "libra": "GBP", "libras": "GBP", "pound": "GBP",
                  "pounds": "GBP"}
_ESCALA = {"mil": 1000, "thousand": 1000, "milhão": 10 ** 6,
           "milhões": 10 ** 6, "million": 10 ** 6, "milhao": 10 ** 6,
           "milhoes": 10 ** 6, "bilhão": 10 ** 9, "bilhões": 10 ** 9,
           "billion": 10 ** 9, "bilhao": 10 ** 9, "bilhoes": 10 ** 9}
# Cardinal por extenso a partir de 2: "um/uma/one" ficam fora porque são
# artigo na maioria das ocorrências e virariam falso alarme em massa.
_NUM_PALAVRA = {
    "dois": 2, "duas": 2, "três": 3, "tres": 3, "quatro": 4, "cinco": 5,
    "seis": 6, "sete": 7, "oito": 8, "nove": 9, "dez": 10, "onze": 11,
    "doze": 12, "treze": 13, "quatorze": 14, "catorze": 14, "quinze": 15,
    "dezesseis": 16, "dezessete": 17, "dezoito": 18, "dezenove": 19,
    "vinte": 20, "cem": 100,
    "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7,
    "eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
    "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20,
    "hundred": 100,
}
_SUFIXO_NUM = (
    r"(?:\s*(?:%|por\s+cento|percent\b|pontos?\s+percentua(?:l|is)\b"
    r"|percentage\s+points?\b|p\.p\.|pp\b)"
    r"|\s+(?:de\s+)?(?:reais|real|dólares|dólar|dolares|dolar|dollars?"
    r"|euros?|libras?|pounds?)\b)?"
)
MENCAO_NUMERICA = re.compile(
    r"(?P<moeda>R\$|US\$|\$|€|£)?[ ]?"
    r"(?P<sinal>[-−+])?"
    r"(?P<core>\d+(?:[.,]\d+)*)[ªº]?"
    r"(?P<escala>\s+(?:mil|thousand|milh(?:ão|ões|ao|oes)"
    r"|million|bilh(?:ão|ões|ao|oes)|billion)\b)?"
    + _SUFIXO_NUM,
    re.I,
)
MENCAO_NUM_PALAVRA = re.compile(
    r"\b(?P<palavra>" + "|".join(sorted(_NUM_PALAVRA, key=len, reverse=True))
    + r")\b" + _SUFIXO_NUM,
    re.I,
)

def _valor_core(core):
    """Valor Decimal de um núcleo numérico PT/EN, ou None se for versão.

    Com os dois separadores, o último é o decimal ("1.500,25" e
    "1,500.25" valem o mesmo). Separador único seguido de exatamente 3
    dígitos é milhar ("1.500" = "1,500" = 1500), exceto com zero à
    esquerda ("0,500" = 0.5). Grupo final de outro tamanho é decimal
    ("8,5" = "8.5"). Vários separadores sem grupos de 3 são versão ou
    identificador ("2.1.0"): identidade literal, nunca valor.
    """
    if "." in core and "," in core:
        decimal_sep = "." if core.rfind(".") > core.rfind(",") else ","
        milhar = "," if decimal_sep == "." else "."
        return decimal.Decimal(core.replace(milhar, "").replace(decimal_sep, "."))
    sep = "." if "." in core else "," if "," in core else None
    if sep is None:
        return decimal.Decimal(core)
    partes = core.split(sep)
    if len(partes) > 2:
        if len(partes[0]) <= 3 and all(len(p) == 3 for p in partes[1:]):
            return decimal.Decimal("".join(partes))
        return None
    inteiro, fracao = partes
    if len(fracao) == 3 and len(inteiro) <= 3 and not inteiro.startswith("0"):
        return decimal.Decimal(inteiro + fracao)
    return decimal.Decimal(inteiro + "." + fracao)

def _tipo_sufixo(sufixo):
    s = re.sub(r"\s+", " ", (sufixo or "").strip().lower())
    if not s:
        return "numero"
    if s in ("%", "por cento", "percent"):
        return "percentual"
    if ("percentua" in s or "percentage point" in s or s in ("p.p.", "pp")):
        return "pontos_percentuais"
    palavra = s.removeprefix("de ").strip()
    if palavra in _MOEDA_PALAVRA:
        return "moeda:" + _MOEDA_PALAVRA[palavra]
    return "numero"

def _extrair_mencoes_numericas(texto):
    """Menções numéricas (dígitos e cardinal por extenso) com valor/tipo."""
    mencoes = []
    for m in MENCAO_NUMERICA.finditer(texto):
        bruto = m.group(0)
        literal = re.sub(r"\s+", " ", bruto.strip())
        if not literal:
            continue
        inicio = m.start() + (len(bruto) - len(bruto.lstrip()))
        fim = m.start() + len(bruto.rstrip())
        valor = _valor_core(m.group("core"))
        sinal = m.group("sinal")
        # Hífen de intervalo ("3-5") não é sinal do segundo número.
        if sinal and m.start("sinal") > 0 and (
                texto[m.start("sinal") - 1].isdigit()
                or texto[m.start("sinal") - 1].isalpha()):
            sinal = None
            if literal.startswith(("-", "−", "+")):
                literal = literal[1:]
                inicio = m.start("core")
        if valor is not None:
            if sinal in ("-", "−"):
                valor = -valor
            escala = (m.group("escala") or "").strip().lower()
            if escala:
                valor *= _ESCALA[escala]
        tipo = _tipo_sufixo(m.group(0)[m.end("core") - m.start():]
                             if not m.group("escala") else
                             m.group(0)[m.end("escala") - m.start():])
        if m.group("moeda"):
            tipo = "moeda:" + _MOEDA_SIMBOLO[m.group("moeda")]
        mencoes.append({"literal": literal, "valor": valor,
                        "identidade": m.group("core") if valor is None else None,
                        "tipo": tipo, "inicio": inicio, "fim": fim})
    for m in MENCAO_NUM_PALAVRA.finditer(texto):
        literal = re.sub(r"\s+", " ", m.group(0).strip())
        sufixo = m.group(0)[m.end("palavra") - m.start():]
        mencoes.append({"literal": literal,
                        "valor": decimal.Decimal(_NUM_PALAVRA[m.group("palavra").lower()]),
                        "identidade": None, "tipo": _tipo_sufixo(sufixo),
                        "inicio": m.start(), "fim": m.end()})
    return sorted(mencoes, key=lambda t: (t["inicio"], t["fim"]))

def _extrair_numeros(texto):
    return collections.Counter(t["literal"]
                               for t in _extrair_mencoes_numericas(texto))

def _tipos_compativeis(a, b):
    return a == b or {a, b} == {"percentual", "pontos_percentuais"}

def _mesmo_valor(a, b):
    if a["valor"] is not None and b["valor"] is not None:
        return a["valor"] == b["valor"]
    return a["identidade"] is not None and a["identidade"] == b["identidade"]

def _comparar_numeros(fonte, candidata):
    """Perdidos/novos factuais e diferenças de forma entre os números.

    Casa primeiro grafia idêntica, depois mesmo valor+tipo, depois
    percentual <-> pontos percentuais. Ocorrência extra na candidata de
    valor+tipo já presente na base é repetição do material-base, não
    invenção; pontos percentuais iguais à diferença entre duas taxas da
    base são derivação aritmética. O resto extra é número novo, e número
    da base sem par é perdido: os dois continuam violação factual.
    Números dentro de uma data reconhecida são comparados como data.
    """
    def fora_de_data(texto):
        spans = [(m.start(), m.end()) for m in DATA_TOKEN.finditer(texto)]
        return [t for t in _extrair_mencoes_numericas(texto)
                if not any(ini <= t["inicio"] < fim for ini, fim in spans)]
    src, dst = fora_de_data(fonte), fora_de_data(candidata)
    usados_src, usados_dst, pares = set(), set(), []

    def casa(condicao):
        for i, a in enumerate(src):
            if i in usados_src:
                continue
            for j, b in enumerate(dst):
                if j not in usados_dst and condicao(a, b):
                    usados_src.add(i); usados_dst.add(j); pares.append((a, b))
                    break
    casa(lambda a, b: a["tipo"] == b["tipo"]
         and re.sub(r"\s+", "", a["literal"].lower())
         == re.sub(r"\s+", "", b["literal"].lower()))
    casa(lambda a, b: a["tipo"] == b["tipo"] and _mesmo_valor(a, b))
    casa(lambda a, b: _tipos_compativeis(a["tipo"], b["tipo"])
         and _mesmo_valor(a, b))

    diferencas = []
    for a, b in pares:
        if re.sub(r"\s+", "", a["literal"].lower()) == \
                re.sub(r"\s+", "", b["literal"].lower()):
            continue
        if a["tipo"] != b["tipo"]:
            tipo = ("percentual_para_pontos_percentuais"
                    if a["tipo"] == "percentual"
                    else "pontos_percentuais_para_percentual")
        else:
            tipo = "formato_numero"
        diferencas.append({"tipo": tipo, "fonte": a["literal"],
                           "candidata": b["literal"]})
    taxas_base = [t["valor"] for t in src
                  if t["tipo"] == "percentual" and t["valor"] is not None]
    novos = []
    for j, b in enumerate(dst):
        if j in usados_dst:
            continue
        base = next((a for a in src if _tipos_compativeis(a["tipo"], b["tipo"])
                     and _mesmo_valor(a, b)), None)
        if base is not None:
            diferencas.append({"tipo": "repeticao_numero_base",
                               "fonte": base["literal"],
                               "candidata": b["literal"]})
        elif b["tipo"] == "pontos_percentuais" and b["valor"] is not None \
                and any(abs(x - y) == b["valor"]
                        for x in taxas_base for y in taxas_base if x != y):
            diferencas.append({"tipo": "pontos_percentuais_derivados",
                               "fonte": None, "candidata": b["literal"]})
        else:
            novos.append(b["literal"])
    perdidos = [a["literal"] for i, a in enumerate(src) if i not in usados_src]
    return sorted(perdidos), sorted(novos), diferencas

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

MESES_PT = (r"janeiro|fevereiro|março|abril|maio|junho|julho|agosto|"
            r"setembro|outubro|novembro|dezembro")
MESES_EN = (r"january|february|march|april|may|june|july|august|"
            r"september|october|november|december|jan|feb|mar|apr|jun|"
            r"jul|aug|sep|sept|oct|nov|dec")
_DIA_SEMANA = (r"segunda(?:-feira)?|terça(?:-feira)?|quarta(?:-feira)?|"
               r"quinta(?:-feira)?|sexta(?:-feira)?|sábado|sabado|domingo|"
               r"monday|tuesday|wednesday|thursday|friday|saturday|sunday")
DATA_TOKEN = re.compile(
    r"(?:\b(?:" + _DIA_SEMANA + r"),?\s+)?(?:"
    r"\b\d{1,2}\s+de\s+(?:" + MESES_PT + r")(?:\s+de\s+\d{4})?\b"
    r"|\b(?:" + MESES_PT + r")\s+de\s+\d{4}\b"
    r"|\b(?:" + MESES_EN + r")\.?\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?\b"
    r"|\b\d{1,2}(?:st|nd|rd|th)?\s+(?:" + MESES_EN + r")\.?(?:\s+\d{4})?\b"
    r"|\b(?:" + MESES_EN + r")\.?\s+\d{4}\b"
    r"|(?<![\w/])\d{1,2}/\d{1,2}(?:/\d{2,4})?(?![\d/])"
    r"|(?<![\w/])\d{1,2}/\d{4}(?![\d/])"
    r"|(?<![\w-])\d{4}-\d{2}-\d{2}(?![\d-]))",
    re.I,
)
_MES_NUM = {nome: i + 1 for i, nome in enumerate(
    "janeiro fevereiro março abril maio junho julho agosto setembro "
    "outubro novembro dezembro".split())}
_MES_NUM.update({nome: i + 1 for i, nome in enumerate(
    "january february march april may june july august september "
    "october november december".split())})
_MES_NUM.update({"jan": 1, "feb": 2, "mar": 3, "apr": 4, "jun": 6, "jul": 7,
                 "aug": 8, "sep": 9, "sept": 9, "oct": 10, "nov": 11,
                 "dec": 12})

def _canon_data(literal):
    """Formas canônicas (ano, mês, dia) possíveis de uma data literal.

    Data numérica com dia e mês ambos <= 12 é ambígua entre dd/mm e
    mm/dd: as duas leituras entram, e casar pela leitura trocada sai
    como diferença de forma para conferência, não como data nova.
    Ano ou dia ausente é None e casa com o valor presente (a diferença
    de forma registra o acréscimo/omissão).
    """
    s = literal.lower().strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return {(int(m.group(1)), int(m.group(2)), int(m.group(3)))}
    if "/" in s:
        partes = [int(p) for p in s.split("/")]
        if len(partes) == 2 and partes[1] > 31:  # mês/ano
            return {(partes[1], partes[0], None)}
        if len(partes) == 2:
            a, b = partes
            formas = {(None, b, a)}
            if a <= 12 and b <= 12 and a != b:
                formas.add((None, a, b))
            return formas
        a, b, ano = partes
        if ano < 100:
            ano += 2000
        formas = {(ano, b, a)}
        if a <= 12 and b <= 12 and a != b:
            formas.add((ano, a, b))
        return formas
    mes = next((_MES_NUM[w.strip(".")] for w in re.findall(r"[a-zç]+", s)
                if w.strip(".") in _MES_NUM), None)
    numeros = [int(n) for n in re.findall(r"\d+", s)]
    if mes is None:
        return {(None, None, None)}
    if len(numeros) == 1 and numeros[0] > 31:  # mês/ano por extenso
        return {(numeros[0], mes, None)}
    dia = numeros[0] if numeros else None
    ano = numeros[1] if len(numeros) > 1 else None
    return {(ano, mes, dia)}

def _datas_compativeis(a, b):
    for x in _canon_data(a):
        for y in _canon_data(b):
            if all(p is None or q is None or p == q for p, q in zip(x, y)):
                return True
    return False

def _comparar_datas(fonte, candidata):
    """Datas perdidas/novas factuais e reformatações como forma."""
    src = [re.sub(r"\s+", " ", m.group(0).lower())
           for m in DATA_TOKEN.finditer(fonte)]
    dst = [re.sub(r"\s+", " ", m.group(0).lower())
           for m in DATA_TOKEN.finditer(candidata)]
    usados_src, usados_dst, pares = set(), set(), []
    for condicao in (lambda a, b: a == b, _datas_compativeis):
        for i, a in enumerate(src):
            if i in usados_src:
                continue
            for j, b in enumerate(dst):
                if j not in usados_dst and condicao(a, b):
                    usados_src.add(i); usados_dst.add(j); pares.append((a, b))
                    break
    diferencas = [{"tipo": "formato_data", "fonte": a, "candidata": b}
                  for a, b in pares if a != b]
    # Repetir uma data da base não inventa data, como nos números.
    novas = []
    for j, b in enumerate(dst):
        if j in usados_dst:
            continue
        base = next((a for a in src if _datas_compativeis(a, b)), None)
        if base is not None:
            diferencas.append({"tipo": "repeticao_data_base", "fonte": base,
                               "candidata": b})
        else:
            novas.append(b)
    perdidas = [a for i, a in enumerate(src) if i not in usados_src]
    return sorted(perdidas), sorted(novas), diferencas

# "no" é negação em inglês e contração (em+o) em português: só conta
# como negação quando o texto não é predominantemente português.
_MARCADORES_PT = {"de", "da", "do", "das", "dos", "para", "com", "que",
                  "em", "uma", "um", "por", "pelo", "pela", "ao", "aos",
                  "à", "é", "são", "foi", "foram", "está", "mais", "como",
                  "não", "também", "já", "se", "os", "as", "o", "a"}
_MARCADORES_EN = {"the", "and", "of", "to", "in", "is", "are", "for",
                  "with", "on", "that", "this", "from", "by", "an", "be",
                  "or", "as", "at", "it", "was", "were", "has", "have"}

def _negacoes(texto):
    palavras = [p.lower() for p in PALAVRA.findall(texto)]
    pt = sum(p in _MARCADORES_PT or any(c in p for c in "ãõç")
             for p in palavras)
    en = sum(p in _MARCADORES_EN for p in palavras)
    itens = []
    for m in NEGACOES.finditer(texto):
        palavra = m.group(0).lower()
        if palavra == "no" and pt > en:
            continue
        itens.append(palavra)
    return collections.Counter(itens)
NOME_COMPOSTO = re.compile(
    r"[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-Za-zÀ-ÿ]+"
    r"(?:\s+(?:de|da|do|das|dos|e)\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-Za-zÀ-ÿ]+"
    r"|\s+[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-Za-zÀ-ÿ]+)+"
)

def _extrair_nomes_inventario(texto):
    """Nomes próprios candidatos: internos à frase, compostos internos e siglas.

    Nome sozinho abrindo frase fica fora (maiúscula inicial é ambígua); ele
    entra se também aparecer dentro de alguma frase. Título Markdown fora.
    É inventário para conferência, não reconhecimento de entidade perfeito.
    """
    nomes = _extrair_nomes_internos(texto)
    for par in _frases_brutas_por_paragrafo(texto):
        for frase in par:
            for m in NOME_COMPOSTO.finditer(frase):
                if m.start() > 0:  # composto interno, não abertura de frase
                    nomes.add(m.group(0))
            nomes.update(SIGLA_MAIUSCULA.findall(frase))
    compostos = {n for n in nomes if " " in n}
    # Mês/dia da semana dentro de uma data reconhecida é data, não
    # entidade: reformatar "March 3" para "3 de março" não perde nome.
    palavras_data = set()
    for m in DATA_TOKEN.finditer(texto):
        palavras_data.update(w.strip(".,").lower()
                             for w in m.group(0).split())
    nao_entidade = set(_MES_NUM) | {
        "segunda", "terça", "quarta", "quinta", "sexta", "sábado",
        "sabado", "domingo", "monday", "tuesday", "wednesday",
        "thursday", "friday", "saturday", "sunday"}
    return {n for n in nomes
            if ((" " in n or not any(n in c.split() for c in compostos))
                and not (n.lower() in nao_entidade
                         and n.lower() in palavras_data))}

def inventario_factual(texto):
    """Inventário nomeado da fonte, extraído ANTES de reescrever.

    Nomes próprios, números, datas e negações que a candidata precisa
    preservar. A grafia sai como está no texto; a conferência compara
    valor e tipo, e reformatação equivalente vira diferença de forma,
    não violação (ver conferir_inventario).
    """
    neg = _negacoes(texto)
    return {
        "nomes_proprios": sorted(_extrair_nomes_inventario(texto)),
        "numeros": sorted(_extrair_numeros(texto).elements()),
        "datas": sorted(re.sub(r"\s+", " ", m.group(0).lower())
                        for m in DATA_TOKEN.finditer(texto)),
        "negacoes": {"total": sum(neg.values()), "itens": dict(sorted(neg.items()))},
        "grau_alcance": dict(sorted(_grau_alcance(texto).items())),
        "avaliacao": dict(sorted(_avaliacao(texto).items())),
    }

def conferir_inventario(fonte, candidata):
    """Alarme determinístico de fidelidade da candidata contra a fonte.

    Violação factual: entidade perdida ou inventada, número/data perdido
    ou novo sem base, negação acrescentada ou removida (inversão de
    polaridade) e citação, código ou URL perdida. Diferença só de forma
    (separador, percentual corrigido para pontos percentuais, repetição
    de número/data da base, data reformatada) sai separada em
    `diferencas_forma` e não reprova. Sem alarme NÃO é aprovação de
    qualidade nem de sentido: sinônimo, ênfase e verdade são leitura.
    `aprovado`/`veredito` são os nomes legados de `sem_alarme`.
    """
    inv_src = inventario_factual(fonte)
    inv_dst = inventario_factual(candidata)
    violacoes = []

    palavras_dst = {p.lower() for p in PALAVRA.findall(candidata)}
    texto_dst = candidata.lower()
    for nome in inv_src["nomes_proprios"]:
        presente = (nome.lower() in texto_dst if " " in nome
                    else nome.lower() in palavras_dst)
        if not presente:
            violacoes.append({"tipo": "entidade_perdida", "detalhe": nome})
    palavras_src = {p.lower() for p in PALAVRA.findall(fonte)}
    for nome in inv_dst["nomes_proprios"]:
        if nome.lower() not in palavras_src and nome.lower() not in fonte.lower():
            violacoes.append({"tipo": "entidade_inventada", "detalhe": nome})

    num_perdidos, num_novos, dif_numeros = _comparar_numeros(fonte, candidata)
    for item in num_perdidos:
        violacoes.append({"tipo": "numero_perdido", "detalhe": item})
    for item in num_novos:
        violacoes.append({"tipo": "numero_novo", "detalhe": item})
    data_perdidas, data_novas, dif_datas = _comparar_datas(fonte, candidata)
    for item in data_perdidas:
        violacoes.append({"tipo": "data_perdida", "detalhe": item})
    for item in data_novas:
        violacoes.append({"tipo": "data_nova", "detalhe": item})

    neg_src, neg_dst = inv_src["negacoes"]["total"], inv_dst["negacoes"]["total"]
    if neg_src != neg_dst:
        violacoes.append({"tipo": "negacao_alterada",
                          "detalhe": f"{neg_src} -> {neg_dst}"})

    for item in sorted(_extrair_citacoes(fonte) - _extrair_citacoes(candidata)):
        violacoes.append({"tipo": "citacao_ou_codigo_perdido", "detalhe": item})
    url_src = {u.rstrip(".,;:!?") for u in URL_TOKEN.findall(fonte)}
    url_dst = {u.rstrip(".,;:!?") for u in URL_TOKEN.findall(candidata)}
    for item in sorted(url_src - url_dst):
        violacoes.append({"tipo": "url_perdida", "detalhe": item})

    return {
        "fonte": inv_src,
        "violacoes": violacoes,
        "diferencas_forma": dif_numeros + dif_datas,
        "sem_alarme": not violacoes,
        "rotulo": "alarme_deterministico_de_fidelidade",
        "aviso": ("sem alarme não é aprovação de qualidade nem de sentido; "
                  "diferenças de forma pedem conferência humana"),
        "aprovado": not violacoes,
        "veredito": "aprovada" if not violacoes else "descartada",
    }

def diff_preservacao(fonte, rascunho):
    """Alarme determinístico de preservação: fato separado de forma.

    `perdidos`/`acrescentados` e `violacoes_fatuais` só trazem o que não
    tem base ou sumiu; reformatação equivalente e repetição do
    material-base vão para `diferencas_forma`. `proxy.sem_alarme` é o
    resumo do alarme, nunca aprovação de qualidade.
    """
    num_perdidos, num_novos, dif_numeros = _comparar_numeros(fonte, rascunho)
    data_perdidas, data_novas, dif_datas = _comparar_datas(fonte, rascunho)

    neg_src = sum(_negacoes(fonte).values())
    neg_dst = sum(_negacoes(rascunho).values())

    esc_src = collections.Counter(m.group(0).lower() for m in ESCOPO_CERTEZA.finditer(fonte))
    esc_dst = collections.Counter(m.group(0).lower() for m in ESCOPO_CERTEZA.finditer(rascunho))
    esc_perdidos = {k: [esc_src[k], esc_dst.get(k, 0)] for k in sorted(esc_src) if esc_dst.get(k, 0) < esc_src[k]}

    grau_src, grau_dst = _grau_alcance(fonte), _grau_alcance(rascunho)
    grau_perdidos = {k: [grau_src[k], grau_dst.get(k, 0)]
                     for k in sorted(grau_src)
                     if grau_dst.get(k, 0) < grau_src[k]}
    aval_src, aval_dst = _avaliacao(fonte), _avaliacao(rascunho)
    aval_perdidos = {k: [aval_src[k], aval_dst.get(k, 0)]
                     for k in sorted(aval_src)
                     if aval_dst.get(k, 0) < aval_src[k]}

    cit_src = _extrair_citacoes(fonte)
    cit_dst = _extrair_citacoes(rascunho)
    cit_perdidas = sorted(cit_src - cit_dst)

    url_src = {u.rstrip(".,;:!?") for u in URL_TOKEN.findall(fonte)}
    url_dst = {u.rstrip(".,;:!?") for u in URL_TOKEN.findall(rascunho)}
    url_perdidas = sorted(url_src - url_dst)

    palavras_fonte = set(PALAVRA.findall(fonte))
    palavras_fonte_lower = {p.lower() for p in palavras_fonte}
    nomes_novos = sorted(
        n for n in _extrair_nomes_inventario(rascunho)
        if n not in palavras_fonte and n.lower() not in palavras_fonte_lower
        and n.lower() not in fonte.lower()
    )

    m_src = analisar(fonte)
    m_dst = analisar(rascunho)
    inventario = conferir_inventario(fonte, rascunho)
    return {
        "palavras": [m_src["palavras"], m_dst["palavras"]],
        # Contagem contra a fonte: reescrita com mais frases ou
        # parágrafos que a fonte precisa pagar com clareza nomeável.
        "frases": [m_src["frases"], m_dst["frases"]],
        "paragrafos": [len(_frases_brutas_por_paragrafo(fonte)),
                       len(_frases_brutas_por_paragrafo(rascunho))],
        "perdidos": {
            "numeros": num_perdidos,
            "datas": data_perdidas,
            "negacoes": [neg_src, neg_dst],
            "escopo_certeza": esc_perdidos,
            "grau_alcance": grau_perdidos,
            "avaliacao": aval_perdidos,
            "citacoes_e_codigo": cit_perdidas,
            "urls": url_perdidas,
        },
        "acrescentados": {
            "numeros": num_novos,
            "datas": data_novas,
            "nomes_proprios": nomes_novos,
        },
        "violacoes_fatuais": inventario["violacoes"],
        "diferencas_forma": dif_numeros + dif_datas,
        "proxy": {
            "rotulo": "alarme_deterministico_de_fidelidade",
            "sem_alarme": inventario["sem_alarme"],
            "aviso": inventario["aviso"],
        },
        "inventario": inventario,
    }

# --- Baseline autoral (--baseline / --against) ---

CHAVES_ESTILO = (
    "media_palavras_frase",
    "desvio_palavras_frase",
    "cv_frases",
    "diff_adjacente_frases",
    "variacao_aberturas",
    "densidade_conectivos",
    "flesch_pt",
    "mattr_50",
    "mtld",
    "taxa_ancoragem",
)

# Palavras funcionais PT-BR: frequências relativas delas carregam hábito de
# escrita e quase nada do assunto, por isso são a base do Burrows Delta.
PALAVRAS_FUNCIONAIS_PT = tuple(dict.fromkeys((
    "de a o que e do da em um para é com não uma os no se na por mais as dos "
    "como mas foi ao ele das tem à seu sua ou ser quando muito há nos já está "
    "eu também só pelo pela até isso ela entre era depois sem mesmo aos ter "
    "seus quem nas me esse eles estão você tinha foram essa num nem suas meu "
    "às minha têm numa pelos elas havia seja qual será nós tenho lhe deles "
    "essas esses pelas este fosse dele esta estes estas aquele aquela isto "
    "aquilo estou estamos dela delas nosso nossa nossos nossas dela"
).split()))

def _frequencias_funcionais(texto):
    tokens = [p.lower() for s in unidades(texto) for p in s]
    n = len(tokens)
    cont = collections.Counter(tokens)
    freq = {w: (cont.get(w, 0) / n if n else 0.0) for w in PALAVRAS_FUNCIONAIS_PT}
    return freq, n

def _referencia_delta(textos):
    """Média e desvio das frequências funcionais entre amostras do autor."""
    if len(textos) < 2:
        return None
    freqs = [_frequencias_funcionais(t)[0] for t in textos]
    ref = {}
    for w in PALAVRAS_FUNCIONAIS_PT:
        vals = [f[w] for f in freqs]
        # Piso no desvio evita z explosivo quando as amostras coincidem.
        ref[w] = [round(statistics.mean(vals), 6),
                  round(max(statistics.pstdev(vals), 0.0005), 6)]
    return ref

def _delta_contra_referencia(texto, referencia):
    freq, n = _frequencias_funcionais(texto)
    zs = [abs(freq[w] - referencia[w][0]) / referencia[w][1]
          for w in PALAVRAS_FUNCIONAIS_PT]
    return round(statistics.mean(zs), 3), n

def distancia_voz(rascunho, amostras):
    """Burrows Delta do rascunho contra amostras do próprio autor.

    Delta menor = frequências funcionais mais perto do hábito das amostras.
    Exige 2+ amostras (o desvio é entre amostras). O limiar é calibrado nas
    próprias amostras (maior Delta de uma amostra contra a referência que a
    inclui, portanto otimista) e serve de faixa descritiva, nunca de prova
    de autoria nem de meta a otimizar. Sem limiar universal.
    """
    palavras_amostras = sum(_frequencias_funcionais(t)[1] for t in amostras)
    base = {
        "metodo": "burrows_delta_palavras_funcionais_ptbr",
        "amostras": len(amostras),
        "palavras_amostras": palavras_amostras,
        "aviso_amostra_curta": palavras_amostras < 500,
        "delta": None,
        "limiar_calibrado": None,
        "dentro_da_faixa_das_amostras": None,
    }
    referencia = _referencia_delta(amostras)
    if referencia is None:
        base["aviso"] = "Delta exige 2+ amostras do autor (desvio entre amostras)"
        return base
    delta, n_rascunho = _delta_contra_referencia(rascunho, referencia)
    deltas_amostras = [_delta_contra_referencia(t, referencia)[0] for t in amostras]
    limiar = max(deltas_amostras)
    base.update({
        "palavras_rascunho": n_rascunho,
        "aviso_rascunho_curto": n_rascunho < 100,
        "delta": delta,
        "deltas_das_amostras": deltas_amostras,
        "limiar_calibrado": limiar,
        "dentro_da_faixa_das_amostras": delta <= limiar,
    })
    return base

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
    referencia = _referencia_delta(textos)
    voz_delta = None
    if referencia is not None:
        voz_delta = {
            "referencia": referencia,
            "limiar_calibrado": max(
                _delta_contra_referencia(t, referencia)[0] for t in textos),
            "aviso_amostra_curta": palavras_totais < 500,
        }
    return {
        "amostras": len(resultados),
        "fontes": list(nomes) if nomes else [],
        "palavras_totais": palavras_totais,
        "aviso_amostra_curta": palavras_totais < 150,
        "metricas": medias,
        "voz_delta": voz_delta,
    }

def comparar_com_baseline(texto, baseline, transcricao=False):
    """Compara descritivamente um rascunho contra um baseline do autor (sem metas rígidas)."""
    if transcricao:
        texto = limpar_transcricao(texto)
    m = analisar(texto)
    ref = baseline["metricas"]
    comp = {}
    for k in CHAVES_ESTILO:
        if k not in ref:  # baseline salvo antes da métrica existir
            continue
        comp[k] = {
            "rascunho": m[k],
            "baseline": ref[k],
            "delta": round(m[k] - ref[k], 3),
        }
    distancia = None
    voz = baseline.get("voz_delta")
    if isinstance(voz, dict) and voz.get("referencia"):
        delta, _ = _delta_contra_referencia(texto, voz["referencia"])
        distancia = {
            "metodo": "burrows_delta_palavras_funcionais_ptbr",
            "delta": delta,
            "limiar_calibrado": voz.get("limiar_calibrado"),
            "dentro_da_faixa_das_amostras": (
                delta <= voz["limiar_calibrado"]
                if voz.get("limiar_calibrado") is not None else None),
            "aviso_amostra_curta": voz.get("aviso_amostra_curta", False),
        }
    return {
        "palavras_rascunho": m["palavras"],
        "amostras_baseline": baseline.get("amostras", 0),
        "palavras_baseline": baseline.get("palavras_totais", 0),
        "aviso_amostra_curta": baseline.get("aviso_amostra_curta", False),
        "comparacao": comp,
        "distancia_voz": distancia,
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

def mascarar_para_lint(texto):
    """Apaga (com espaços, mesmo comprimento) o que não é prosa do autor.

    Código cercado ou inline, citação em bloco (>) ou entre aspas, URL e
    bloco marcado <!-- ignorar -->...<!-- /ignorar --> (ou [ignorar]...
    [/ignorar]) não pontuam no lint nem na triagem: sinal dentro de código
    ou de fala alheia não é vício de quem escreveu o texto.
    """
    def apaga(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    texto = re.sub(r"<!--\s*ignorar\s*-->.*?<!--\s*/ignorar\s*-->",
                   apaga, texto, flags=re.S | re.I)
    texto = re.sub(r"\[ignorar\].*?\[/ignorar\]", apaga, texto, flags=re.S | re.I)
    texto = re.sub(r"(```|~~~).*?\1", apaga, texto, flags=re.S)
    texto = re.sub(r"(?m)^\s*>.*$", apaga, texto)
    texto = re.sub(r"`[^`\n]+`", apaga, texto)
    texto = re.sub(r"https?://\S+|www\.\S+", apaga, texto)
    texto = re.sub(r"“[^”]*”|\"[^\"\n]*\"", apaga, texto)
    return texto

# Gradação de força: forte dispara sozinho; fraco só com vizinho forte no
# mesmo parágrafo (sinal isolado costuma ser escolha legítima ou formalidade,
# e falso positivo achata a voz); objetivo é erro conferível, não estilo.
META_ALERTA = {
    "travessao_em_excesso": ("fraco", "baixa", "baixo"),
    "fechamento_cliche": ("fraco", "baixa", "baixo"),
    "vocabulario_ia_em_conjunto": ("forte", "media", "medio"),
    "contraste_falso": ("forte", "alta", "medio"),
    "artefato_chatbot": ("forte", "alta", "baixo"),
    "gerundio_avaliativo_final": ("forte", "media", "baixo"),
    "evitacao_copula": ("forte", "media", "baixo"),
    "titulo_title_case_ptbr": ("objetivo", "media", "baixo"),
    "excesso_hashtags": ("objetivo", "alta", "baixo"),
    "hashtag_sem_capitalizacao": ("objetivo", "baixa", "baixo"),
    "ponto_percentual": ("objetivo", "media", "baixo"),
    "data_relativa_publicada": ("objetivo", "media", "baixo"),
}
_CUSTO_RANK = {"baixo": 0, "medio": 1, "alto": 2}
_SEV_RANK = {"alta": 0, "media": 1, "baixa": 2}

def _paragrafo_tem_sinal_forte(paragrafo):
    if (CONTRASTE_FALSO.search(paragrafo) or ARTEFATO_CHATBOT.search(paragrafo)
            or GERUNDIO_AVALIATIVO.search(paragrafo)
            or EVITACAO_COPULA.search(paragrafo)):
        return True
    return len({m.group(0).lower() for m in VOCAB_IA.finditer(paragrafo)}) >= 2

def _fraco_tem_vizinho_forte(mascarado, posicoes):
    spans = []
    inicio = 0
    for m in re.finditer(r"\n\s*\n", mascarado):
        spans.append((inicio, m.start()))
        inicio = m.end()
    spans.append((inicio, len(mascarado)))
    for pos in posicoes:
        for ini, fim in spans:
            if ini <= pos < fim and _paragrafo_tem_sinal_forte(mascarado[ini:fim]):
                return True
    return False

def lint_texto(texto, publicado=False):
    """Alertas de superfície em ordem Fix first (custo baixo, impacto alto).

    Código, citação, URL e bloco marcado são mascarados antes de pontuar.
    Sinal fraco sem vizinho forte no parágrafo não vira alerta.
    """
    texto = mascarar_para_lint(texto)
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
    posicoes_fracas = {
        "travessao_em_excesso": [m.start() for m in re.finditer("—", texto)],
        "fechamento_cliche": [m.start() for m in FECHAMENTO_CLICHE.finditer(texto)],
    }
    mantidos = []
    for alerta in alertas:
        forca, severidade, custo = META_ALERTA.get(
            alerta["regra"], ("forte", "media", "medio"))
        if forca == "fraco" and not _fraco_tem_vizinho_forte(
                texto, posicoes_fracas.get(alerta["regra"], [])):
            continue
        alerta.update({"forca": forca, "severidade": severidade,
                       "custo_correcao": custo})
        mantidos.append(alerta)
    mantidos.sort(key=lambda a: (_CUSTO_RANK[a["custo_correcao"]],
                                 _SEV_RANK[a["severidade"]], a["regra"]))
    for i, alerta in enumerate(mantidos, start=1):
        alerta["fix_first"] = i
    return mantidos

# --- Diagnóstico cirúrgico por frase (--por-frase) e referência por gênero (--genero) ---

NOMINALIZACAO = re.compile(
    r"\b[a-zà-ÿ]{4,}(?:ção|ções|mento|mentos|dade|dades|ismo|ismos|tion|tions|ment|ments|ness)\b",
    re.I,
)

# Sinal por frase: (força, severidade, correção sugerida). Fraco só aparece
# com vizinho forte no mesmo parágrafo, mesma regra do lint.
META_SINAL_FRASE = {
    "frase_longa": ("forte", "media",
                    "quebrar onde o sujeito ou a ideia muda, não em fragmentos de efeito"),
    "gerundio_avaliativo": ("forte", "media",
                            "cortar a cauda em gerúndio ou transformá-la em fato concreto"),
    "sem_ancora": ("fraco", "media",
                   "nomear fato verificável (nome, número, data, exemplo) ou cortar a afirmação solta"),
    "nominalizacao_alta": ("fraco", "media",
                           "trocar substantivo abstrato pelo verbo da ação"),
    "conectivos_acumulados": ("fraco", "baixa",
                              "cortar conectivo que só anuncia a frase seguinte"),
}

def diagnosticar_frases(texto, limite_palavras=32):
    """Diagnóstico por frase com span, severidade e correção sugerida.

    span é [início, fim) no texto original: texto[inicio:fim] é a frase.
    Só sinais objetivos acionáveis; sinal fraco exige vizinho forte no
    parágrafo. Arquitetura no espírito de linter declarativo (regra, escopo,
    severidade, correção), sem embutir ferramenta externa.
    """
    achados = []
    for pi, par in enumerate(_frases_com_span(texto), start=1):
        brutos = []
        for fi, (frase, ini, fim) in enumerate(par, start=1):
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
            brutos.append((fi, frase, ini, fim, n, sinais))
        tem_forte = any(
            META_SINAL_FRASE[s.split("(")[0]][0] == "forte"
            for *_, sinais in brutos for s in sinais)
        for fi, frase, ini, fim, n, sinais in brutos:
            if not tem_forte:
                sinais = [s for s in sinais
                          if META_SINAL_FRASE[s.split("(")[0]][0] == "forte"]
            if not sinais:
                continue
            detalhados = []
            for s in sinais:
                forca, severidade, correcao = META_SINAL_FRASE[s.split("(")[0]]
                detalhados.append({"regra": s, "forca": forca,
                                   "severidade": severidade,
                                   "correcao_sugerida": correcao})
            severidade = min((d["severidade"] for d in detalhados),
                             key=lambda sev: _SEV_RANK[sev])
            principal = next(d for d in detalhados
                             if d["severidade"] == severidade)
            trecho = frase if len(frase) <= 140 else frase[:137].rstrip() + "..."
            achados.append({
                "paragrafo": pi,
                "frase": fi,
                "palavras": n,
                "span": [ini, fim],
                "severidade": severidade,
                "sinais": sinais,
                "sinais_detalhados": detalhados,
                "correcao_sugerida": principal["correcao_sugerida"],
                "trecho": trecho,
            })
    return achados

def triagem(texto, publicado=False):
    """Triagem antes de reescrever: limpo / revisar_pontual / reconstruir.

    Decide a partir dos sinais existentes (lint com mascaramento, diagnóstico
    por frase e métricas estruturais), contando sinais, sem nota composta.
    A faixa é triagem interna de trabalho: NÃO é score de detector, não mede
    autoria e não é meta a otimizar. Texto limpo não se reescreve; revisar
    pontual corrige só o sinalizado; reconstruir volta aos fatos.
    """
    mascarado = mascarar_para_lint(texto)
    alertas = lint_texto(texto, publicado=publicado)
    fortes = sorted({a["regra"] for a in alertas if a["forca"] == "forte"})
    fracos = sorted({a["regra"] for a in alertas if a["forca"] == "fraco"})
    objetivos = sorted({a["regra"] for a in alertas if a["forca"] == "objetivo"})
    diagnostico = diagnosticar_frases(mascarado)
    frases_fortes = sum(
        1 for d in diagnostico
        if any(s["forca"] == "forte" for s in d["sinais_detalhados"]))
    m = analisar(mascarado)
    estruturais = []
    if m["frases"] >= 4 and m["taxa_ancoragem"] < 0.34:
        estruturais.append("ancoragem_baixa")
    if m["par_abertura_sem_ancora"] + m["par_fechamento_sem_ancora"] >= 2:
        estruturais.append("bordas_de_paragrafo_sem_ancora")
    if m["frases"] >= 4 and m["cv_frases"] < 0.25:
        estruturais.append("ritmo_plano")
    if m["frases"] >= 4 and m["variacao_aberturas"] < 0.6:
        estruturais.append("aberturas_repetidas")
    if m["densidade_conectivos"] > 3.0:
        estruturais.append("conectivos_em_excesso")

    if (len(fortes) >= 3 or len(estruturais) >= 3
            or (len(fortes) >= 2 and estruturais)
            or (fortes and len(estruturais) >= 2)):
        faixa, acao = "reconstruir", "voltar aos fatos e reconstruir a estrutura"
    elif fortes or objetivos or len(estruturais) >= 2 or frases_fortes:
        faixa, acao = "revisar_pontual", "corrigir só os trechos sinalizados"
    else:
        faixa, acao = "limpo", "não reescrever; no máximo correção pedida pelo autor"
    return {
        "faixa": faixa,
        "acao": acao,
        "aviso": ("faixa de triagem interna a partir de sinais de superfície e "
                  "estrutura; não é score de detector nem meta"),
        "sinais_fortes": fortes,
        "sinais_fracos_com_vizinho": fracos,
        "alertas_objetivos": objetivos,
        "sinais_estruturais": estruturais,
        "frases_sinalizadas": len(diagnostico),
        "fix_first": [a["regra"] for a in alertas],
    }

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

def _violacoes_lint_frases(m):
    """Lint + diagnóstico por frase como violações do contrato de saída."""
    saida = []
    for item in m.get("lint", []):
        detalhe = item.get("sugestao", "")
        for chave in ("itens", "trechos"):
            if item.get(chave):
                amostra = ", ".join(str(x)[:60] for x in item[chave][:3])
                detalhe += f" ({chave}: {amostra})"
        if item.get("ocorrencias") is not None:
            detalhe += f" (ocorrencias: {item['ocorrencias']})"
        if item.get("trecho"):
            detalhe += f" (trecho: {str(item['trecho'])[:60]})"
        saida.append(violacao(item["regra"], "texto", detalhe,
                              nivel=item.get("severidade")))
    for item in m.get("diagnostico_frases", []):
        local = f"P{item['paragrafo']}.F{item['frase']}"
        for sinal in item["sinais"]:
            regra = sinal.split("(")[0]
            detalhe = f"{sinal} ({item['palavras']}p): {item['trecho'][:80]}"
            saida.append(violacao(regra, local, detalhe,
                                  nivel=item.get("severidade")))
    return saida

def _cabecalho_conciso(m):
    """Métricas e resumos pedidos em uma linha, para caber no contrato.

    No modo conciso (--lint/--por-frase sem --detalhado/--json) nada sai
    fora do teto: este cabeçalho entra como `cabecalho` de
    formatar_violacoes, que o conta em caracteres e linhas. O que foi
    pedido explicitamente (triagem, gênero, baseline) vem antes das
    métricas gerais, para sobreviver ao truncamento em teto pequeno.
    """
    partes = []
    if "triagem" in m:
        t = m["triagem"]
        fix = list(dict.fromkeys(t["fix_first"]))
        resumo_fix = ",".join(fix[:6]) + (f",+{len(fix) - 6}" if len(fix) > 6 else "")
        partes.append(f"triagem={t['faixa']} fix_first={resumo_fix or 'nada'}")
    if "comparacao_genero" in m:
        cg = m["comparacao_genero"]
        fora = [f"{k}:{v['status']}" for k, v in cg["comparacao"].items()
                if v["status"] != "dentro"]
        partes.append(f"genero={cg['genero']} "
                      f"fora_da_faixa={','.join(fora) or 'nenhuma'}")
    if "comparacao_baseline" in m:
        deltas = [f"{k}:{v['delta']:+}"
                  for k, v in m["comparacao_baseline"]["comparacao"].items()]
        partes.append("baseline_delta=" + ",".join(deltas))
    partes.append(
        f"palavras={m['palavras']} frases={m['frases']} "
        f"media={m['media_palavras_frase']} maior={m['frase_mais_longa']} "
        f"cv={m['cv_frases']} mattr50={m['mattr_50']} mtld={m['mtld']} "
        f"ancoragem={m['taxa_ancoragem']} flesch={m['flesch_pt']} "
        f"leitura_min={m['leitura_min']} narracao_min={m['narracao_min']}")
    return " | ".join(partes)

def _imprimir_conciso(saida, max_chars):
    """Imprime contando o newline final dentro do teto de caracteres."""
    sys.stdout.write(saida + ("\n" if len(saida) < max_chars else ""))

def main():
    ap = argparse.ArgumentParser(description="Métricas editoriais e estilométricas locais.")
    ap.add_argument("arquivo", nargs="?")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--transcricao", action="store_true", help="ignora marcações de tempo SRT/WebVTT/[00:00:03]")
    ap.add_argument("--lint", action="store_true", help="inclui alertas objetivos de superfície editorial")
    ap.add_argument("--publicado", action="store_true", help="com --lint, sinaliza datas relativas (hoje/amanhã)")
    ap.add_argument("--por-frase", action="store_true", help="aponta frase a frase sinais objetivos para edição cirúrgica")
    ap.add_argument("--triagem", action="store_true", help="faixa limpo/revisar_pontual/reconstruir antes de reescrever (não é score de detector)")
    ap.add_argument("--inventario", metavar="ARQUIVO", help="extrai inventário factual nomeado (nomes, números, datas, negações, grau/alcance)")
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
    ap.add_argument("--detalhado", action="store_true",
                    help="com --lint/--por-frase, formato longo antigo; padrão é o contrato de saída")
    adicionar_argumentos_contrato(ap)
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

    if a.inventario:
        texto_inv = _ler_arquivo(a.inventario)
        if texto_inv is None:
            return 1
        inv = inventario_factual(texto_inv)
        if a.json:
            print(json.dumps(inv, ensure_ascii=False))
        else:
            print("nomes_proprios:", ", ".join(inv["nomes_proprios"]) or "nenhum")
            print("numeros:", ", ".join(inv["numeros"]) or "nenhum")
            print("datas:", ", ".join(inv["datas"]) or "nenhuma")
            print(f"negacoes: {inv['negacoes']['total']} {inv['negacoes']['itens']}")
            print("grau_alcance:", json.dumps(inv["grau_alcance"], ensure_ascii=False) if inv["grau_alcance"] else "nenhum")
            print("avaliacao:", json.dumps(inv["avaliacao"], ensure_ascii=False) if inv["avaliacao"] else "nenhuma")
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
            print("datas_perdidas:", ", ".join(p["datas"]) or "nenhuma")
            print("datas_novas:", ", ".join(ac["datas"]) or "nenhuma")
            print("escopo_reduzido:", json.dumps(p["escopo_certeza"], ensure_ascii=False) if p["escopo_certeza"] else "nenhum")
            print("grau_alcance_perdido:", json.dumps(p["grau_alcance"], ensure_ascii=False) if p["grau_alcance"] else "nenhum")
            print("avaliacao_perdida:", json.dumps(p["avaliacao"], ensure_ascii=False) if p["avaliacao"] else "nenhuma")
            print("citacoes_perdidas:", ", ".join(p["citacoes_e_codigo"]) or "nenhuma")
            print("urls_perdidas:", ", ".join(p["urls"]) or "nenhuma")
            print("nomes_proprios_novos:", ", ".join(ac["nomes_proprios"]) or "nenhum")
            inv = d["inventario"]
            print("alarme_factual:", "sem alarme (não é aprovação de qualidade)"
                  if inv["sem_alarme"] else "ALARME")
            for v in inv["violacoes"]:
                print(f" - violacao_factual {v['tipo']}: {v['detalhe']}")
            for dif in d["diferencas_forma"]:
                print(f" - diferenca_forma {dif['tipo']}: "
                      f"{dif['fonte']} -> {dif['candidata']}")
        # Alarme factual: candidata com violação sai com código 2 (portão).
        return 0 if d["inventario"]["aprovado"] else 2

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
        comp["distancia_voz"] = distancia_voz(rascunho, amostras)
        if a.json:
            print(json.dumps(comp, ensure_ascii=False))
        else:
            if comp["aviso_amostra_curta"]:
                print("aviso: amostras do autor somam menos de 150 palavras; trate como sinal fraco")
            for k, vals in comp["comparacao"].items():
                print(f"{k}: rascunho={vals['rascunho']} baseline={vals['baseline']} delta={vals['delta']:+}")
            dv = comp["distancia_voz"]
            if dv["delta"] is None:
                print("distancia_voz: indisponível (" + dv.get("aviso", "") + ")")
            else:
                if dv["aviso_amostra_curta"]:
                    print("aviso: amostras somam menos de 500 palavras; Delta instável")
                print(f"distancia_voz_delta={dv['delta']} "
                      f"limiar_calibrado_nas_amostras={dv['limiar_calibrado']} "
                      f"dentro_da_faixa={dv['dentro_da_faixa_das_amostras']}")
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
    if a.triagem:
        m["triagem"] = triagem(base_diag, publicado=a.publicado)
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
            m["comparacao_baseline"] = comparar_com_baseline(base_diag, base_obj)
        except (json.JSONDecodeError, KeyError) as e:
            print(f"erro: perfil baseline inválido ({e})", file=sys.stderr)
            return 1

    conteudo_delta = texto + "\x00" + repr((a.lint, a.por_frase, a.publicado,
                                            a.limite_frase, a.transcricao,
                                            a.triagem, a.genero,
                                            bool(a.com_baseline)))
    conciso = (a.lint or a.por_frase) and not a.detalhado and not a.json
    if conciso and (not isinstance(a.max_chars, int) or a.max_chars < 32
                    or not isinstance(a.max_linhas, int) or a.max_linhas < 1):
        print("erro: max_chars deve ser inteiro >= 32 e max_linhas >= 1",
              file=sys.stderr)
        return 1
    if (a.lint or a.por_frase) and a.hash_anterior and \
            a.hash_anterior.strip().lower() == hash_curto(conteudo_delta):
        if conciso:
            _imprimir_conciso(f"sem mudança {hash_curto(conteudo_delta)}",
                              a.max_chars)
        else:
            print(f"sem mudança {hash_curto(conteudo_delta)}")
    elif a.json:
        print(json.dumps(m, ensure_ascii=False))
    elif conciso:
        # Contrato de saída sobre o stdout inteiro: cabeçalho de métricas
        # (e triagem/gênero/baseline pedidos) entra no teto como
        # `cabecalho`, limitado a 40% dos caracteres para não esconder as
        # violações; teto pequeno suprime o cabeçalho. O newline final
        # conta: formata-se com max_chars-1 quando há folga para ele.
        cabecalho = None
        if a.max_chars >= 120 and a.max_linhas >= 3:
            cabecalho = _cabecalho_conciso(m)
            limite_cab = min(360, int(a.max_chars * 0.4))
            if len(cabecalho) > limite_cab:
                cabecalho = cabecalho[:limite_cab - 1].rstrip() + "…"
        violacoes = _violacoes_lint_frases(m)
        try:
            saida = formatar_violacoes(
                violacoes,
                max_chars=a.max_chars - 1 if a.max_chars > 32 else a.max_chars,
                max_linhas=a.max_linhas,
                conteudo=conteudo_delta, cabecalho=cabecalho)
        except (ValueError, AssertionError):
            # Teto mínimo com omitidas demais para o rodapé do contrato:
            # uma linha curta com contagem e hash, ainda sob o teto.
            h = hash_curto(conteudo_delta)
            n_omitidas = len(deduplicar(violacoes))
            saida = (f"ok hash={h}" if not violacoes
                     else f"+{n_omitidas} omitida(s) hash={h}")
            if len(saida) > a.max_chars:
                saida = f"+{n_omitidas} {h}"[:a.max_chars]
        _imprimir_conciso(saida, a.max_chars)
    else:
        print(f"palavras={m['palavras']} frases={m['frases']} "
              f"media_palavras_frase={m['media_palavras_frase']} frase_mais_longa={m['frase_mais_longa']} "
              f"cv_frases={m['cv_frases']}")
        print(f"diversidade_lexical={m['diversidade_lexical']} mattr_50={m['mattr_50']} mtld={m['mtld']} "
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
        if a.triagem:
            t = m["triagem"]
            print(f"triagem: {t['faixa']} — {t['acao']} "
                  f"(fortes={t['sinais_fortes']} estruturais={t['sinais_estruturais']})")
            print("fix_first:", ", ".join(t["fix_first"]) or "nada a corrigir")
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
