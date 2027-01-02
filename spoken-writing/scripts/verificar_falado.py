#!/usr/bin/env python3
"""Verificador determinístico de prontidão falada e linter de adaptadores.

Na fala, bloqueia as notas de acompanhamento. No texto limpo, detecta
marcação vazada, artefato visual, referência a tela, número, moeda, hora,
data ou ordinal sem expansão, dígito, sigla crua, caixa alta
em sequência, símbolo, frase longa, ritmo uniforme, bloco longo e cotas de
vírgula, reticências e exclamação. Com --inventario, valida o schema de sete
campos e literais travados na forma. Com --motor, valida compatibilidade da
marcação, pausa após negação, quantidade de tags, limite de bytes e, com
--limpo, divergência de palavras entre texto limpo e versão marcada.

Saída: 0 = sem erro (avisos exigem justificativa); 1 = erro; 2 = uso/leitura/schema.
"""
import argparse
import json
import re
import sys
from pathlib import Path
from xml.etree import ElementTree

ALARME_PALAVRAS = 25
SIGLAS_OK = {"NASA"}
MAIUSC = "A-ZÁÀÂÃÉÊÍÓÔÕÚÜÇ"
MARCAS = ("travado", "travado na forma", "livre")
CAMPOS_INV = {"item", "marca", "literal", "referente", "relacao", "restricao", "risco_sonoro"}
MOTORES = (
    "google-cloud",
    "google-cloud-chirp",
    "google-gemini-cloud",
    "google-gemini-api",
    "elevenlabs-v4",
    "elevenlabs-v3",
    "elevenlabs-v2",
    "muse",
)

SSML_TAG_RE = re.compile(
    r"</?(?:speak|break|prosody|emphasis|say-as|sub|phoneme|p|s|mark|audio|voice|lang)\b[^>]*>",
    re.I,
)
SSML_NAME_RE = re.compile(r"</?([a-z-]+)\b", re.I)
CHIRP_SSML_OK = {"speak", "break", "say-as", "sub", "phoneme", "prosody", "p", "s"}
SSML_ESTRUTURAL = {"speak", "p", "s", "say-as", "sub", "phoneme"}
BREAK_ONLY_RE = re.compile(r"</?break\b[^>]*>", re.I)
GEMINI_ANGLE_RE = re.compile(
    r"<(?:short pause|long pause|pause|sigh|gasp|cough|laughs?|chuckles?|breath|whisper|yawn|clear throat)[^>]*>",
    re.I,
)
BRACKET_KNOWN_RE = re.compile(
    r"\[(?:short pause|long pause|pause(?:\s+(?:short|long))?|whispers?|sighs?|excited|"
    r"laughs?|chuckles?|gasps?|sarcastic|screaming|crying|snorts?|exhales?|slowly|"
    r"sad|angry|happy|extremely fast|giggles?|clears?\s+throat|applause|music|sfx)[^\]]*\]",
    re.I,
)
BRACKET_ANY_RE = re.compile(r"\[[^\]\n]+\]")
CHIRP_MARKUP_RE = re.compile(r"^\[(?:pause short|pause|pause long)\]$", re.I)
IPA_RE = re.compile(r"/[^/\s]*[ˈˌːəɛɔɪʊʃʒθðŋɲʎɾʁɐɑæʌɜɒʔ][^/\s]*/")
NOTAS_RE = re.compile(r"^[ \t]*Notas acompanhantes[ \t]*:", re.M | re.I)
PAUSA_NEGACAO_RE = re.compile(
    r"\bnão\s*(?P<pausa><break\b[^>]*>|<(?:short |long )?pause>"
    r"|\[(?:short pause|long pause|pause(?: short| long)?)\])\s*(?=\w)", re.I,
)

MARCACAO_VAZADA_RE = re.compile(
    rf"{SSML_TAG_RE.pattern}|{GEMINI_ANGLE_RE.pattern}|{BRACKET_KNOWN_RE.pattern}|{IPA_RE.pattern}",
    re.I,
)
ARTEFATO_VISUAL_RE = re.compile(
    r"```[\s\S]*?```|`[^`\n]+`"
    r"|\[[^\]]+\]\([^)]+\)"
    r"|https?://\S+|www\.\S+"
    r"|[\w.+-]+@[\w-]+\.[\w.-]+"
    r"|\*\*[^*]+\*\*|\*[^*\n]+\*|(?<!\w)_[^_\n]+_(?!\w)"
    r"|^#{1,6}\s|^>\s+\S|^\s*(?:[-*]|\d{1,2}[.)])\s+\S"
    r"|\[[^\]\n]{1,40}\]",
    re.M,
)
REF_VISUAL_RE = re.compile(
    r"\b(?:clique aqui|(?:links?|formulário|tabela|imagem|texto) abaixo|na tabela|na imagem|veja a seguir|como mostra (?:a tela|o gráfico))\b",
    re.I,
)
NUM_NAO_EXPANDIDO_RE = re.compile(
    r"(?:R\$|US\$|€|£)\s?\d+(?:[.,]\d+)*"
    r"|\d+(?:[.,]\d+)?\s?%"
    r"|\b\d{1,2}h(?:\d{2})?\b|\b\d{1,2}:\d{2}\b"
    r"|\b\d{1,2}/\d{1,2}/\d{2,4}\b"
    r"|\b\d+[ºª°](?:[CF])?"
)
DIGITO_RE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*(?![\w%hºª°])")
CAIXA_ALTA_RE = re.compile(rf"\b[{MAIUSC}]{{2,}}(?:\s+[{MAIUSC}]{{2,}}){{2,}}\b")
SIGLA_CRUA_RE = re.compile(
    rf"\b(?:[{MAIUSC}]{{2,}}(?:\d+)?|[{MAIUSC}]+\d+[{MAIUSC}\d]*|\d+[{MAIUSC}]+)\b"
)
SIMBOLO_RE = re.compile(r"[@#&*+=<>|~^_\\]")
CLAREZA_NUM_RE = re.compile(
    r"(?:R\$|US\$|€|£)\s?\d+(?:[.,]\d+)*|\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d+(?:[.,]\d+)*%?"
)


def _trecho(texto, inicio, fim):
    a = max(0, inicio - 30)
    b = min(len(texto), fim + 30)
    return " ".join(texto[a:b].split())


def _checar_notas(texto):
    return [
        {"tipo": "notas-na-fala", "severidade": "erro", "trecho": m.group().strip(),
         "detalhe": "separe as notas do arquivo que será lido em voz alta"}
        for m in NOTAS_RE.finditer(texto)
    ]


def _mascarar_spans(resto, spans):
    if not spans:
        return resto
    buf = list(resto)
    for inicio, fim in spans:
        for i in range(inicio, fim):
            buf[i] = " "
    return "".join(buf)


def _trechos_com_pos(texto, separador):
    """Preserva os offsets mesmo quando a mesma frase aparece mais de uma vez."""
    inicio = 0
    for m in re.finditer(separador + r"|\Z", texto):
        segmento = texto[inicio:m.start()]
        trecho = segmento.strip()
        if trecho:
            off = inicio + len(segmento) - len(segmento.lstrip())
            yield trecho, off, off + len(trecho)
        inicio = m.end()


def _checar_literais(texto, inventario):
    achados = []
    for item in inventario:
        if item["marca"] != "travado na forma":
            continue
        lit = item["literal"]
        if lit not in texto:
            achados.append({
                "tipo": "literal-ausente",
                "severidade": "erro",
                "trecho": lit,
                "detalhe": "item travado na forma ausente ou alterado",
            })
    return achados


def validar_inventario_falado(dados):
    erros = []
    if not isinstance(dados, list):
        return ["inventário precisa ser uma lista de itens"]
    for i, item in enumerate(dados):
        onde = f"item {i}"
        if not isinstance(item, dict):
            erros.append(f"{onde}: precisa ser objeto")
            continue
        extras = set(item) - CAMPOS_INV
        faltando = CAMPOS_INV - set(item)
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
            if not isinstance(literal, str) or not literal.strip():
                erros.append(f"{onde}: 'travado na forma' exige 'literal' não vazio")
        elif literal is not None:
            erros.append(f"{onde}: 'literal' só existe em 'travado na forma'; nos outros, null")
        for campo in ("referente", "relacao", "restricao", "risco_sonoro"):
            if item.get(campo) is not None and not isinstance(item.get(campo), str):
                erros.append(f"{onde}: '{campo}' precisa ser texto ou null")
    return erros


def verificar(texto, sem_tela=False, inventario=None):
    """Retorna achados no texto limpo: {tipo, severidade, trecho, detalhe}."""
    if not texto.strip():
        return [{"tipo": "texto-vazio", "severidade": "erro", "trecho": "",
                 "detalhe": "não há texto para narrar"}]
    achados = _checar_notas(texto)
    resto = texto

    def consumir(padrao, tipo, severidade, detalhe, filtro=None):
        nonlocal resto
        spans = []
        for m in padrao.finditer(resto):
            if filtro and not filtro(m):
                continue
            spans.append((m.start(), m.end()))
            msg = detalhe(m) if callable(detalhe) else detalhe
            achados.append({
                "tipo": tipo,
                "severidade": severidade,
                "trecho": _trecho(texto, m.start(), m.end()),
                "detalhe": msg,
            })
        resto = _mascarar_spans(resto, spans)

    # Mascaramento progressivo mantém offsets do texto original sem avisos em cascata.
    consumir(MARCACAO_VAZADA_RE, "marcacao-vazada", "erro",
             "sintaxe de motor no texto limpo; marcação é do adaptador")
    consumir(ARTEFATO_VISUAL_RE, "artefato-visual", "erro",
             "markdown/link/colchete não se ouve")
    consumir(re.compile(r"\([^)]{2,}\)"), "parentese", "aviso",
             "parêntese vira frase ou travessão curto, ou sai declarado")
    consumir(REF_VISUAL_RE, "referencia-visual", "erro" if sem_tela else "aviso",
             "só áudio: vira instrução ouvível ou sai declarado"
             if sem_tela else "conferir se o contrato tem tela")
    consumir(NUM_NAO_EXPANDIDO_RE, "numero-nao-expandido", "erro",
             "moeda/porcentagem/hora/data/ordinal por extenso, sem mudar valor")
    consumir(DIGITO_RE, "digito", "aviso",
             "número por extenso; dígito fica só se a forma é o dado")
    consumir(CAIXA_ALTA_RE, "caixa-alta-cota", "aviso",
             "ênfase é uma por grupo; caixa alta em sequência vira grito")
    consumir(SIGLA_CRUA_RE, "sigla-crua", "aviso",
             "sigla normal se conhecida; expandir na primeira vez se não",
             filtro=lambda m: m.group() not in SIGLAS_OK)
    consumir(SIMBOLO_RE, "simbolo", "aviso",
             "símbolo se diz por extenso ou sai")

    frases_pos = list(_trechos_com_pos(texto, r"(?<=[.!?…])\s+"))
    tamanhos = [len(f.split()) for f, _, _ in frases_pos]
    for (frase, a, b), n in zip(frases_pos, tamanhos):
        if n > ALARME_PALAVRAS:
            achados.append({
                "tipo": "frase-longa", "severidade": "aviso",
                "trecho": _trecho(texto, a, b),
                "detalhe": f"{n} palavras: alarme, não cota; olhar duas vezes",
            })
    i = 0
    while i <= len(tamanhos) - 3:
        janela = tamanhos[i:i + 3]
        if max(janela) - min(janela) <= 2 and min(janela) >= 2:
            _, a, _ = frases_pos[i]
            _, _, c = frases_pos[i + 2]
            achados.append({
                "tipo": "ritmo-uniforme", "severidade": "aviso",
                "trecho": _trecho(texto, a, c),
                "detalhe": "três frases do mesmo tamanho: metralhadora provável",
            })
            i += 3
        else:
            i += 1

    for bloco, a, b in _trechos_com_pos(texto, r"\n\s*\n"):
        n = len(bloco.split())
        if n > 110:
            achados.append({
                "tipo": "bloco-longo", "severidade": "aviso",
                "trecho": _trecho(texto, a, b),
                "detalhe": f"{n} palavras sem quebra: pausa maior e reancoragem curta",
            })

    for (frase, a, b), palavras in zip(frases_pos, tamanhos):
        if palavras and frase.count(",") >= 4 and frase.count(",") / palavras > 0.18:
            achados.append({
                "tipo": "virgula-excesso", "severidade": "aviso",
                "trecho": _trecho(texto, a, b),
                "detalhe": "conferir a sintaxe e a duração do trecho em voz alta",
            })
    if texto.count("...") + texto.count("…") >= 3:
        m = re.search(r"\.\.\.|…", texto)
        achados.append({
            "tipo": "reticencias-cota", "severidade": "aviso",
            "trecho": _trecho(texto, m.start(), m.end()),
            "detalhe": "reticências repetidas podem sugerir hesitação ausente na fonte",
        })
    if texto.count("!") >= 3:
        m = re.search(r"!", texto)
        achados.append({
            "tipo": "exclamacao-cota", "severidade": "aviso",
            "trecho": _trecho(texto, m.start(), m.end()),
            "detalhe": "exclamação por cota vira grito; ênfase é uma por grupo",
        })

    if inventario:
        achados.extend(_checar_literais(texto, inventario))

    return achados


def _tokens_palavras(texto):
    return re.findall(r"[\w]+(?:['’-][\w]+)*", texto.lower())


def _is_tag_estrutural(raw):
    m = SSML_NAME_RE.match(raw)
    return bool(m and m.group(1).lower() in SSML_ESTRUTURAL)


def _coletar_tags_motor(texto, motor):
    """Retorna (validas, invalidas) como listas de (start, end, raw, motivo)."""
    validas = []
    invalidas = []

    def add_inv(m, motivo):
        invalidas.append((m.start(), m.end(), m.group(0), motivo))

    def add_val(m):
        validas.append((m.start(), m.end(), m.group(0), ""))

    ssml_hits = list(SSML_TAG_RE.finditer(texto))
    angle_hits = list(GEMINI_ANGLE_RE.finditer(texto))
    bracket_hits = list(BRACKET_ANY_RE.finditer(texto))
    ipa_hits = list(IPA_RE.finditer(texto))

    for m in re.finditer(r"</?[a-zA-Z][^<>]*>", texto):
        if not SSML_TAG_RE.fullmatch(m.group()) and not GEMINI_ANGLE_RE.fullmatch(m.group()):
            add_inv(m, f"tag angular desconhecida em {motor}")

    for m in ssml_hits:
        raw = m.group(0)
        name_m = SSML_NAME_RE.match(raw)
        nome = name_m.group(1).lower() if name_m else ""
        if motor == "google-cloud":
            add_val(m)
        elif motor == "google-cloud-chirp":
            if nome in CHIRP_SSML_OK:
                add_val(m)
            else:
                add_inv(m, f"SSML <{nome}> não é suportado no Chirp 3 HD")
        elif motor == "elevenlabs-v2":
            if BREAK_ONLY_RE.match(raw):
                add_val(m)
            else:
                add_inv(m, f"ElevenLabs v2 aceita só <break>, não <{nome}>")
        else:
            add_inv(m, f"SSML <{nome}> é incompatível com {motor}")

    for m in angle_hits:
        if motor == "google-gemini-api":
            add_val(m)
        else:
            add_inv(m, f"evento angular do Gemini 3.8 incompatível com {motor}")

    for m in bracket_hits:
        raw = m.group(0)
        if motor in ("google-gemini-cloud", "elevenlabs-v4", "elevenlabs-v3"):
            add_val(m)
        elif motor == "google-cloud-chirp":
            if CHIRP_MARKUP_RE.match(raw):
                add_val(m)
            else:
                add_inv(m, "Chirp 3 HD aceita só [pause short], [pause] ou [pause long] no campo markup")
        else:
            add_inv(m, f"tag entre colchetes incompatível com {motor}")

    for m in ipa_hits:
        if motor == "elevenlabs-v4":
            add_val(m)
        else:
            add_inv(m, f"IPA entre barras incompatível com {motor}")

    validas.sort(key=lambda t: t[0])
    invalidas.sort(key=lambda t: t[0])
    return validas, invalidas


def _checar_linha_clareza(texto, tags_validas, inventario):
    achados = []
    alvos = [(m.start(), m.end(), m.group(0)) for m in CLAREZA_NUM_RE.finditer(texto)]
    if inventario:
        for item in inventario:
            if item["marca"] == "travado na forma":
                lit = item["literal"]
                pos = 0
                while True:
                    idx = texto.find(lit, pos)
                    if idx == -1:
                        break
                    alvos.append((idx, idx + len(lit), lit))
                    pos = idx + len(lit)

    for start, end, raw, _ in tags_validas:
        if _is_tag_estrutural(raw):
            continue
        violou = False
        for a, b, _ in alvos:
            if a < start < b or a < end < b:
                violou = True
                break
            if end <= a and re.fullmatch(r"\s*", texto[end:a]):
                violou = True
                break
            if b <= start and re.fullmatch(r"\s*", texto[b:start]):
                violou = True
                break
        if violou:
            achados.append({
                "tipo": "linha-de-clareza", "severidade": "erro",
                "trecho": _trecho(texto, start, end),
                "detalhe": "tag dentro ou colada em número, moeda, data ou item travado na forma",
            })
    return achados


def verificar_adaptador(texto_marcado, motor, texto_limpo=None, inventario=None):
    """Linter de versão marcada por motor, orçamento, clareza e diff de palavras."""
    if motor not in MOTORES:
        raise ValueError(f"motor desconhecido: {motor}; use um de {MOTORES}")
    achados = []
    validas, invalidas = _coletar_tags_motor(texto_marcado, motor)

    for a, b, raw, motivo in invalidas:
        achados.append({
            "tipo": "sintaxe-incompativel", "severidade": "erro",
            "trecho": _trecho(texto_marcado, a, b),
            "detalhe": motivo,
        })

    if motor in ("google-cloud", "google-cloud-chirp", "elevenlabs-v2") and any(
        SSML_TAG_RE.match(t[2]) for t in validas
    ):
        # O adaptador também recebe fragmentos sem a raiz <speak>.
        try:
            ElementTree.fromstring(f"<fragmento>{texto_marcado}</fragmento>")
        except ElementTree.ParseError as erro:
            achados.append({
                "tipo": "ssml-malformado", "severidade": "erro",
                "trecho": texto_marcado[:60].strip(),
                "detalhe": f"revise abertura, fechamento e atributos das tags ({erro})",
            })

    if motor == "google-cloud-chirp":
        tem_ssml = any(SSML_TAG_RE.match(t[2]) for t in validas)
        tem_markup = any(CHIRP_MARKUP_RE.match(t[2]) for t in validas)
        if tem_ssml and tem_markup:
            achados.append({
                "tipo": "sintaxe-mista", "severidade": "erro",
                "trecho": texto_marcado[:60].strip(),
                "detalhe": "Chirp 3 HD não mistura SSML e tags [pause ...] na mesma requisição",
            })

    spans = [(a, b) for a, b, _, _ in validas + invalidas]
    sem_tags = _mascarar_spans(texto_marcado, spans)
    achados.extend(_checar_notas(sem_tags))
    # Uma pausa depois da negação pode soar como uma resposta independente.
    # Confira apenas marcas aceitas pela rota e preserve a decisão do narrador.
    posicoes = {a for a, _, _, _ in validas}
    for pausa in PAUSA_NEGACAO_RE.finditer(texto_marcado):
        if pausa.start("pausa") in posicoes:
            achados.append({
                "tipo": "pausa-apos-negacao", "severidade": "aviso",
                "trecho": _trecho(texto_marcado, pausa.start(), pausa.end()),
                "detalhe": "confira se a pausa separa a negação daquilo que ela nega",
            })
    # Estrutura SSML não conta como atuação. Fechar um par também não
    # acrescenta uma segunda intenção de ênfase ou de velocidade.
    tags_nao_estruturais = [
        t for t in validas if not _is_tag_estrutural(t[2]) and not t[2].startswith("</")
    ]
    corrida = []
    for tag in tags_nao_estruturais:
        if corrida and sem_tags[corrida[-1][1]:tag[0]].strip():
            corrida.clear()
        corrida.append(tag)
        if len(corrida) == 3:
            achados.append({
                "tipo": "excesso-tags", "severidade": "erro",
                "trecho": _trecho(texto_marcado, corrida[0][0], tag[1]),
                "detalhe": "máximo de duas marcações expressivas no mesmo ponto",
            })

    n_palavras = len(sem_tags.split())
    if not n_palavras:
        achados.append({"tipo": "texto-vazio", "severidade": "erro", "trecho": "",
                        "detalhe": "não há texto entre as marcações"})
    if n_palavras >= 30 and len(tags_nao_estruturais) / n_palavras > 1 / 25:
        achados.append({
            "tipo": "densidade-tags", "severidade": "aviso",
            "trecho": texto_marcado[:60].strip(),
            "detalhe": f"{len(tags_nao_estruturais)} tags para {n_palavras} palavras; risco de excesso",
        })

    achados.extend(_checar_linha_clareza(texto_marcado, validas, inventario))

    if inventario:
        for item in inventario:
            if item["marca"] != "travado na forma":
                continue
            lit = item["literal"]
            esperado = texto_limpo.count(lit) if texto_limpo is not None else 1
            if esperado == 0:
                esperado = 1
            achado = sem_tags.count(lit)
            if achado < esperado:
                achados.append({
                    "tipo": "literal-ausente", "severidade": "erro",
                    "trecho": lit,
                    "detalhe": "item travado na forma ausente, alterado ou partido por tag",
                })

    bytes_utf8 = len(texto_marcado.encode("utf-8"))
    if motor in ("google-cloud", "google-cloud-chirp") and bytes_utf8 > 5000:
        achados.append({
            "tipo": "limite-tamanho", "severidade": "aviso",
            "trecho": f"{bytes_utf8} bytes",
            "detalhe": f"{motor} limita requisição síncrona a 5.000 bytes; fatiar em fronteira de frase",
        })
    elif motor == "google-gemini-cloud" and bytes_utf8 > 4000:
        achados.append({
            "tipo": "limite-tamanho", "severidade": "aviso",
            "trecho": f"{bytes_utf8} bytes",
            "detalhe": "campo text do Gemini-TTS na Cloud TTS API limita a 4.000 bytes; fatiar em fronteira de frase",
        })

    if texto_limpo is not None:
        w_limpo = _tokens_palavras(texto_limpo)
        w_marcado = _tokens_palavras(sem_tags)
        if w_limpo != w_marcado:
            idx = 0
            while idx < min(len(w_limpo), len(w_marcado)) and w_limpo[idx] == w_marcado[idx]:
                idx += 1
            a = w_limpo[idx] if idx < len(w_limpo) else "<fim>"
            b = w_marcado[idx] if idx < len(w_marcado) else "<fim>"
            achados.append({
                "tipo": "divergencia-palavra", "severidade": "erro",
                "trecho": f"limpo={a!r} vs marcado={b!r} (posição {idx})",
                "detalhe": "versão marcada diverge das palavras do texto limpo",
            })

    return achados


def duracao_faixa(texto, ppm_min=130, ppm_max=160):
    """Faixa de duração em segundos; nunca promessa."""
    palavras = len(texto.split())
    if not palavras:
        return (0, 0)
    return (round(palavras / ppm_max * 60), round(palavras / ppm_min * 60))


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Verificador determinístico de prontidão falada e adaptadores.")
    p.add_argument("arquivo", nargs="?", default="-",
                   help="texto limpo (ou marcado, com --motor), ou - para stdin")
    p.add_argument("--sem-tela", action="store_true",
                   help="contrato só áudio: referência visual vira erro")
    p.add_argument("--inventario", help="JSON do inventário falado (7 campos)")
    p.add_argument("--motor", choices=MOTORES,
                   help="valida sintaxe, orçamento, clareza e limites do motor")
    p.add_argument("--limpo", help="texto limpo de referência para conferir palavras com --motor")
    p.add_argument("--json", action="store_true", help="saída em JSON")
    args = p.parse_args(argv)
    if args.limpo and not args.motor:
        p.error("--limpo exige --motor")

    try:
        texto = sys.stdin.read() if args.arquivo == "-" else \
            Path(args.arquivo).read_text(encoding="utf-8")
        inventario = None
        if args.inventario:
            inventario = json.loads(Path(args.inventario).read_text(encoding="utf-8"))
            erros = validar_inventario_falado(inventario)
            if erros:
                for e in erros:
                    print(f"schema: {e}", file=sys.stderr)
                return 2
        texto_limpo = Path(args.limpo).read_text(encoding="utf-8") if args.limpo else None
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2

    if args.motor:
        achados = verificar_adaptador(texto, args.motor, texto_limpo=texto_limpo,
                                      inventario=inventario)
        faixa = duracao_faixa(texto_limpo if texto_limpo is not None else texto)
    else:
        achados = verificar(texto, sem_tela=args.sem_tela, inventario=inventario)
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
