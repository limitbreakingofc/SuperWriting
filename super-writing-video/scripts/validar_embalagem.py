#!/usr/bin/env python3
"""Valida mecanicamente título, texto de miniatura, capítulos e descrição.

Uso:
  validar_embalagem.py --titulo TITULO --miniatura TEXTO [--estrito] [--json]
  validar_embalagem.py --descricao ARQUIVO [--capitulos ARQUIVO]
  [--max-chars N] [--max-linhas N] [--hash-anterior HASH] [--detalhado]

Erros são regras da plataforma que quebram a peça em silêncio (capítulo que
não ativa, hashtag ignorada, título ou descrição acima do limite). Avisos
são as regras editoriais da skill por cima (palavra importante na frente,
corte do celular, poucas palavras na miniatura, padrão de hashtags, link
para conferir abrindo). Código de saída 1 só com erro; com --estrito,
aviso também reprova. Sem rede: link é conferido no formato, nunca aberto.
"""
import argparse, json, pathlib, re, sys, unicodedata
from urllib.parse import urlparse
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from contrato_saida import adicionar_argumentos_contrato, formatar_violacoes, hash_curto, violacao

LIMITE_TITULO = 100
CORTE_CELULAR = 52  # faixa de 50 a 55 caracteres onde o feed costuma cortar
LIMITE_DESCRICAO = 5000
HASHTAG_IGNORA = 60
HASHTAG_PADRAO = 4
# Apenas pistas para revisar o enquadramento. A fonte decide se há exagero.
CHAMADA_VAGA = re.compile(
    r"^(?:isso|aquilo) (?:vai |pode )?(?:mudar? tudo|te surpreender|te chocar)\b"
    r"|^voce nao (?:vai acreditar|imagina)\b"
    r"|\b(?:ninguem te conta|segredo que esconderam de voce)\b")
RESSALVA = re.compile(
    r"\b(?:apenas|somente|exceto|salvo|desde que|a menos que|ainda nao|"
    r"nao (?:prova|comprova|confirma|garante)|em teste|sob condicao)\b")

def _norm(texto):
    t = unicodedata.normalize("NFKD", texto.lower())
    return "".join(c for c in t if not unicodedata.combining(c))

def _achado(nivel, area, detalhe, regra="sem_regra"):
    return {"nivel": nivel, "area": area, "regra": regra, "detalhe": detalhe}

def previa_celular(titulo, corte=CORTE_CELULAR):
    """Aproximação do título no feed do celular: corta e marca com reticências."""
    titulo = " ".join(titulo.split())
    if len(titulo) <= corte:
        return titulo
    return titulo[:corte].rstrip() + "…"

def validar_titulo(titulo):
    achados = []
    t = " ".join(titulo.split())
    if not t:
        return [_achado("erro", "titulo", "título vazio", regra="titulo_vazio")]
    if len(t) > LIMITE_TITULO:
        achados.append(_achado("erro", "titulo",
            f"{len(t)} caracteres, acima do limite de {LIMITE_TITULO} do YouTube", regra="titulo_acima_limite"))
    if len(t) > 55:
        achados.append(_achado("aviso", "titulo",
            f"{len(t)} caracteres: confira o recorte estimado de 50 a 55 caracteres no celular. "
            f"prévia: \"{previa_celular(t)}\"", regra="titulo_corte_celular"))
    limpo = _norm(t)
    if CHAMADA_VAGA.search(limpo):
        achados.append(_achado("aviso", "titulo",
            "a chamada antecipa a reação do público. Confira se mostra o fato que a sustenta",
            regra="titulo_promessa_vaga"))
    if len(t) > CORTE_CELULAR:
        if any(m.end() > CORTE_CELULAR for m in RESSALVA.finditer(limpo)):
            achados.append(_achado("aviso", "titulo",
                "uma restrição pode ficar fora da prévia. Confira o alcance do título truncado",
                regra="titulo_ressalva_tardia"))
    ancora = re.search(r"\d|[A-ZÀ-Ý][a-zà-ÿ]{2,}", t[1:]) if len(t) > 1 else None
    if ancora and ancora.start() + 1 > CORTE_CELULAR:
        achados.append(_achado("aviso", "titulo",
            "número ou nome só aparece depois do corte do celular; suba a âncora para a frente", regra="titulo_ancora_tardia"))
    letras = [c for c in t if c.isalpha()]
    if letras:
        maiusculas = sum(1 for c in letras if c.isupper())
        if len(letras) >= 10 and maiusculas / len(letras) > 0.5:
            achados.append(_achado("aviso", "titulo",
                "caixa alta excessiva: grita no feed e cansa a leitura; reserve para uma palavra", regra="titulo_caixa_alta"))
    if re.search(r":\s*(?:o segredo|a verdade|o motivo)\s+(?:que|por tras)\b", limpo):
        achados.append(_achado("aviso", "titulo",
            "confira se a revelação anunciada tem evidência no vídeo",
            regra="titulo_dois_pontos"))
    return achados

def validar_miniatura(texto, titulo=None):
    achados = []
    t = " ".join(texto.split())
    if not t:
        return [_achado("erro", "miniatura", "texto de miniatura vazio", regra="miniatura_vazia")]
    palavras = t.split()
    if len(palavras) > 4:
        achados.append(_achado("aviso", "miniatura",
            f"{len(palavras)} palavras: miniatura legível no celular pede poucas palavras, "
            "priorize o detalhe visível", regra="miniatura_muitas_palavras"))
    longas = [p for p in palavras if len(re.sub(r"[^\wÀ-ÿ]", "", p)) > 12]
    if longas:
        achados.append(_achado("aviso", "miniatura",
            f"palavra longa demais para ler de relance no celular: '{longas[0]}'", regra="miniatura_palavra_longa"))
    if len(t) > 30:
        achados.append(_achado("aviso", "miniatura",
            f"{len(t)} caracteres no total: em tamanho de celular a letra encolhe e some", regra="miniatura_longa"))
    if titulo:
        do_titulo = {_norm(p) for p in re.findall(r"[\wÀ-ÿ]+", titulo) if len(p) > 3}
        da_miniatura = {_norm(p) for p in re.findall(r"[\wÀ-ÿ]+", t) if len(p) > 3}
        if da_miniatura and len(da_miniatura & do_titulo) / len(da_miniatura) > 0.6:
            achados.append(_achado("aviso", "miniatura",
                "repete o título. Confira se a miniatura acrescenta informação", regra="miniatura_repete_titulo"))
    return achados

CAPITULO_RE = re.compile(r"^\s*(?:[-*]\s*)?(\d{1,2}):(\d{2})(?::(\d{2}))?\s*[-:.]?\s*(.*)$")

def extrair_capitulos(texto):
    """Extrai linhas que parecem capítulo: tempo no início da linha."""
    capitulos = []
    for linha in texto.splitlines():
        m = CAPITULO_RE.match(linha)
        if not m:
            continue
        a, b, c, titulo = int(m.group(1)), int(m.group(2)), m.group(3), m.group(4).strip()
        if c is not None:
            segundos = a * 3600 + b * 60 + int(c)
            if b >= 60 or int(c) >= 60:
                segundos = -1
        else:
            segundos = a * 60 + b
            if b >= 60:
                segundos = -1
        capitulos.append({"segundos": segundos, "titulo": titulo, "linha": linha.strip()})
    return capitulos

def validar_capitulos(texto, obrigatorio=False):
    """Regras de existência do YouTube; falhar nelas deixa o capítulo morto."""
    capitulos = extrair_capitulos(texto)
    achados = []
    if not capitulos:
        if obrigatorio:
            achados.append(_achado("erro", "capitulos",
                "nenhum capítulo reconhecido; formato esperado por linha: 00:00 Título", regra="capitulos_ausentes"))
        return achados
    for cap in capitulos:
        if cap["segundos"] < 0:
            achados.append(_achado("erro", "capitulos", f"tempo inválido na linha: '{cap['linha']}'", regra="capitulo_tempo_invalido"))
        if not cap["titulo"]:
            achados.append(_achado("aviso", "capitulos", f"capítulo sem título: '{cap['linha']}'", regra="capitulo_sem_titulo"))
        elif len(cap["titulo"]) > 50:
            achados.append(_achado("aviso", "capitulos",
                f"título de capítulo longo ({len(cap['titulo'])} caracteres): '{cap['titulo'][:40]}...'", regra="capitulo_titulo_longo"))
    validos = [c for c in capitulos if c["segundos"] >= 0]
    if validos and validos[0]["segundos"] != 0:
        achados.append(_achado("erro", "capitulos",
            "o primeiro capítulo precisa começar em 00:00, senão o YouTube não ativa os capítulos", regra="capitulo_primeiro_nao_zero"))
    if len(validos) < 3:
        achados.append(_achado("erro", "capitulos",
            f"só {len(validos)} capítulo(s): o YouTube exige no mínimo 3, senão viram texto morto na descrição", regra="capitulos_menos_tres"))
    for anterior, atual in zip(validos, validos[1:]):
        if atual["segundos"] <= anterior["segundos"]:
            achados.append(_achado("erro", "capitulos",
                f"ordem não crescente: '{atual['linha']}' vem depois de '{anterior['linha']}'", regra="capitulo_ordem"))
        elif atual["segundos"] - anterior["segundos"] < 10:
            achados.append(_achado("erro", "capitulos",
                f"menos de 10 segundos entre '{anterior['linha']}' e '{atual['linha']}': "
                "o YouTube exige no mínimo 10 segundos por capítulo", regra="capitulo_intervalo_curto"))
    return achados

def validar_descricao(texto):
    achados = []
    caracteres = len(texto)
    bytes_utf8 = len(texto.encode("utf-8"))
    if caracteres > LIMITE_DESCRICAO:
        achados.append(_achado("erro", "descricao",
            f"{caracteres} caracteres ({bytes_utf8} bytes em UTF-8), acima do limite de "
            f"{LIMITE_DESCRICAO} caracteres do YouTube", regra="descricao_acima_limite"))
    sem_urls = re.sub(r"(?:https?://|www\.)\S+", " ", texto, flags=re.I)
    hashtags = re.findall(r"#([\wÀ-ÿ]+)", sem_urls)
    if len(hashtags) > HASHTAG_IGNORA:
        achados.append(_achado("erro", "descricao",
            f"{len(hashtags)} hashtags: acima de {HASHTAG_IGNORA} o YouTube ignora todas", regra="hashtags_ignoradas"))
    elif len(hashtags) > HASHTAG_PADRAO:
        achados.append(_achado("aviso", "descricao",
            f"{len(hashtags)} hashtags: acima do padrão editorial sugerido de {HASHTAG_PADRAO} "
            "(três temáticas específicas e a do canal, quando houver)", regra="hashtags_acima_padrao"))
    for tag in hashtags:
        if len(tag) > 12 and tag == tag.lower():
            achados.append(_achado("aviso", "descricao",
                f"hashtag longa toda em minúsculas ('#{tag}'): capitalize cada palavra "
                "para leitura por acessibilidade, no formato #CinemaEmCasa", regra="hashtag_minusculas"))
        elif len(tag) > 3 and tag == tag.upper():
            achados.append(_achado("aviso", "descricao",
                f"hashtag toda em caixa alta ('#{tag}'): capitalize cada palavra, no formato #CinemaEmCasa", regra="hashtag_caixa_alta"))
    links = re.findall(r"(?:https?://|www\.)[^\s)]+", texto, flags=re.I)
    for link in links:
        limpo = link.rstrip(".,;")
        if limpo.lower().startswith("www."):
            achados.append(_achado("aviso", "descricao",
                f"link sem esquema ('{limpo}'): escreva com https:// para o YouTube reconhecer", regra="link_sem_esquema"))
            continue
        try:
            partes = urlparse(limpo)
            host = partes.hostname or ""
            valido = bool(host and ("." in host or ":" in host) and
                          (partes.port is None or 0 < partes.port <= 65535))
        except ValueError:
            valido = False
        if not valido:
            achados.append(_achado("erro", "descricao", f"link com formato inválido: '{limpo}'", regra="link_invalido"))
        else:
            achados.append(_achado("aviso", "descricao",
                f"link não conferido ('{limpo}'): abra e confirme que funciona e que o destino "
                "é o certo; este validador não usa rede", regra="link_nao_conferido"))
    if texto.lstrip().startswith(("#", "http")):
        achados.append(_achado("aviso", "descricao",
            "descrição abre com hashtag ou link: a abertura nomeia o assunto e o que quem assiste vai descobrir", regra="descricao_abre_link_hashtag"))
    achados.extend(validar_capitulos(texto))
    return achados

def validar(titulo=None, miniatura=None, descricao=None, capitulos=None):
    achados = []
    if titulo is not None:
        achados.extend(validar_titulo(titulo))
    if miniatura is not None:
        achados.extend(validar_miniatura(miniatura, titulo=titulo))
    if descricao is not None:
        achados.extend(validar_descricao(descricao))
    if capitulos is not None:
        achados.extend(validar_capitulos(capitulos, obrigatorio=True))
    erros = [a for a in achados if a["nivel"] == "erro"]
    avisos = [a for a in achados if a["nivel"] == "aviso"]
    resultado = {"ok": not erros, "erros": erros, "avisos": avisos}
    if titulo:
        resultado["previa_celular"] = {
            "titulo": previa_celular(titulo),
            "miniatura_texto": " ".join(miniatura.split()) if miniatura else None,
            "nota": "aproximação do corte do feed; o corte real varia por aparelho e superfície",
        }
    return resultado

def main():
    ap = argparse.ArgumentParser(description="Valida embalagem: título, miniatura, capítulos e descrição.")
    ap.add_argument("--titulo")
    ap.add_argument("--miniatura", help="texto que vai na miniatura")
    ap.add_argument("--descricao", help="arquivo com a descrição pronta")
    ap.add_argument("--capitulos", help="arquivo só com as linhas de capítulos")
    ap.add_argument("--estrito", action="store_true", help="aviso também reprova")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--detalhado", action="store_true",
                    help="formato longo antigo (prévia do celular e resumo); padrão é o contrato de saída")
    adicionar_argumentos_contrato(ap)
    a = ap.parse_args()
    if a.titulo is None and a.miniatura is None and not a.descricao and not a.capitulos:
        ap.error("informe ao menos um de --titulo, --miniatura, --descricao ou --capitulos")
    try:
        descricao = pathlib.Path(a.descricao).read_text(encoding="utf-8-sig") if a.descricao else None
        capitulos = pathlib.Path(a.capitulos).read_text(encoding="utf-8-sig") if a.capitulos else None
    except UnicodeDecodeError:
        print("erro: arquivo não é UTF-8 válido", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"erro: não consegui ler o arquivo ({e.strerror or e})", file=sys.stderr)
        return 1
    res = validar(titulo=a.titulo, miniatura=a.miniatura, descricao=descricao, capitulos=capitulos)
    conteudo = json.dumps([a.titulo, a.miniatura, descricao, capitulos], ensure_ascii=False)
    if a.hash_anterior and a.hash_anterior.strip().lower() == hash_curto(conteudo):
        print(f"sem mudança {hash_curto(conteudo)}")
    elif a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif not a.detalhado:
        # Contrato de saída: só violações, uma linha cada, teto rígido.
        violacoes = [violacao(x["regra"], x["area"], x["detalhe"],
                              nivel="ERRO" if x["nivel"] == "erro" else "aviso")
                     for x in res["erros"] + res["avisos"]]
        try:
            print(formatar_violacoes(violacoes, max_chars=a.max_chars,
                                     max_linhas=a.max_linhas, conteudo=conteudo))
        except ValueError as e:
            print(f"erro: {e}", file=sys.stderr)
            return 1
    else:
        if "previa_celular" in res:
            p = res["previa_celular"]
            print("Prévia no tamanho de celular (aproximação do corte do feed):")
            if p["miniatura_texto"]:
                print(f"  [miniatura: {p['miniatura_texto']}]")
            print(f"  {p['titulo']}")
        for nivel, lista in (("ERRO", res["erros"]), ("aviso", res["avisos"])):
            for achado in lista:
                print(f"{nivel} [{achado['area']}] {achado['detalhe']}")
        if res["ok"] and not res["avisos"]:
            print("embalagem ok: sem erros nem avisos")
        elif res["ok"]:
            print(f"sem erros; {len(res['avisos'])} aviso(s) para conferir")
    if res["erros"] or (a.estrito and res["avisos"]):
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
