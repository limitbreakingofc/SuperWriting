#!/usr/bin/env python3
"""Valida sincronia integral entre arquivo do diretor e arquivo de narração.

Uso: check_sync.py diretor.md narracao.md [--wpm N] [--json] [--detalhado]
     [--max-chars N] [--max-linhas N] [--hash-anterior HASH]
Extrai as falas por cena do diretor e compara bloco a bloco com a narração,
ignorando apenas marcações de leitura autorizadas ([pausa], [pronúncia: ...],
negrito de ênfase). Bloqueia divergência no meio da cena, cenas faltantes e
vazamento de marcação de produção na narração (ED-119, ED-124).

Contrato opcional no arquivo do diretor (sem as marcações, nada muda):
  Promessa [P1]: o que o gancho promete entregar   (cabeçalho ou cena)
  Pagamento [P1]: onde a cena entrega a promessa   (dentro de uma cena)
  Pergunta aberta [Q1]: dúvida que o bloco abre    (dentro de uma cena)
  Fechamento [Q1]: onde a pergunta é respondida    (cena igual ou posterior)
  Afirmação [A1]: fato afirmado. Fonte: origem conferível
Promessa sem pagamento, pergunta sem fechamento, pagamento ou fechamento
de id inexistente e afirmação sem fonte reprovam com código de saída 1.
O id entre colchetes é opcional quando há uma promessa e uma pergunta só.
"""
import argparse, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from contrato_saida import adicionar_argumentos_contrato, formatar_violacoes, hash_curto, violacao

CENA_RE = re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*{1,2})?Cena\s+(\d+)\b", re.I)
FALA_RE = re.compile(r"^\s*(?:[-*]\s*)?(?:\*{1,2})?Fala\s*:?\s*(?:\*{1,2})?\s*:?\s*(.*)$", re.I)
CAMPO_PROD_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*{1,2})?"
    r"(?:Imagem|Tela|Áudio|Audio|Edição|Edicao|Prova|Lacuna|Função|Funcao|Fonte|Crédito|Credito|Checagem"
    r"|Observações|Observacoes|Promessa|Pagamento|Pergunta aberta|Fechamento|Afirmação|Afirmacao)"
    r"(?:\s+e\s+\w+)?(?:\s*\[[^\]]+\])?\s*:?\s*(?:\*{1,2})?\s*:",
    re.I,
)
CONTRATO_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*{1,2})?"
    r"(Promessa|Pagamento|Pergunta aberta|Fechamento|Afirmação|Afirmacao)"
    r"\s*(?:\[([^\]]+)\])?\s*(?:\*{1,2})?\s*:\s*(.*)$",
    re.I,
)
FONTE_RE = re.compile(r"\bFonte\s*:\s*(.+)$", re.I)
FONTE_VAZIA = {"", "pendente", "a confirmar", "sem fonte", "?", "-", "conferir", "verificar"}
URL_RE = re.compile(r"https?://\S+", re.I)
MARCA_LEITURA_RE = re.compile(
    r"\[\s*(?:pausa(?:\s+(?:curta|longa|\d+(?:[.,]\d+)?s))?"
    r"|respira[çc][ãa]o|pron[úu]ncia\s*:[^\]]*)\s*\]",
    re.I,
)
TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)*|[\wÀ-ÿ]+(?:[-'][\wÀ-ÿ]+)*")

def _limpar_leitura(texto):
    """Remove apenas marcações de leitura autorizadas, preservando toda a fala."""
    t = MARCA_LEITURA_RE.sub(" ", texto)
    t = re.sub(r"\*{1,2}([^*]+)\*{1,2}", r"\1", t)
    return t

def _tokens(texto):
    return [tok.lower() for tok in TOKEN_RE.findall(_limpar_leitura(texto))]

def extrair_diretor(texto):
    """Extrai [(numero_cena, texto_fala)] na ordem do arquivo do diretor."""
    cenas = []
    cena_atual = None
    em_fala = False
    linhas_fala = []

    def fechar():
        nonlocal cena_atual, em_fala, linhas_fala
        if cena_atual is not None:
            cenas.append((cena_atual, " ".join(l.strip() for l in linhas_fala if l.strip())))
        cena_atual = None
        em_fala = False
        linhas_fala = []

    for linha in texto.splitlines():
        mc = CENA_RE.match(linha)
        if mc:
            fechar()
            cena_atual = int(mc.group(1))
            continue
        if cena_atual is None:
            continue
        mf = FALA_RE.match(linha)
        if mf:
            em_fala = True
            resto = mf.group(1).strip()
            if resto:
                linhas_fala.append(resto)
            continue
        if CAMPO_PROD_RE.match(linha) or re.match(r"^\s*#{1,6}\s+", linha) or re.match(r"^\s*---+\s*$", linha):
            em_fala = False
            continue
        if em_fala:
            if not linha.strip():
                em_fala = False
            else:
                linhas_fala.append(linha)
    fechar()
    return cenas

def extrair_narracao(texto):
    """Extrai cenas da narração e detecta vazamentos de produção."""
    cenas = []
    vazamentos = []
    cena_atual = None
    linhas_fala = []
    em_comentario = False

    def fechar():
        nonlocal cena_atual, linhas_fala
        if cena_atual is not None:
            cenas.append((cena_atual, " ".join(l.strip() for l in linhas_fala if l.strip())))
        cena_atual = None
        linhas_fala = []

    for num_linha, linha in enumerate(texto.splitlines(), start=1):
        limpa = linha
        if em_comentario:
            if "-->" in limpa:
                _, _, limpa = limpa.partition("-->")
                em_comentario = False
            else:
                continue
        limpa = re.sub(r"<!--.*?-->", "", limpa)
        if "<!--" in limpa:
            limpa, _, _ = limpa.partition("<!--")
            em_comentario = True
        mc = CENA_RE.match(limpa)
        if mc:
            fechar()
            cena_atual = int(mc.group(1))
            continue
        if cena_atual is None:
            # Cabeçalho curto antes da Cena 1 é permitido (título, versão, duração).
            continue
        if re.match(r"^\s*---+\s*$", limpa):
            continue
        if CAMPO_PROD_RE.match(limpa):
            vazamentos.append({"linha": num_linha, "motivo": "campo de produção na narração", "trecho": limpa.strip()})
            continue
        if URL_RE.search(limpa):
            vazamentos.append({"linha": num_linha, "motivo": "URL vazada na narração", "trecho": limpa.strip()})
            continue
        if limpa.strip():
            linhas_fala.append(limpa)
    fechar()
    return cenas, vazamentos

def extrair_contrato(texto_diretor):
    """Extrai promessas, pagamentos, perguntas, fechamentos e afirmações."""
    itens = {"promessa": [], "pagamento": [], "pergunta": [], "fechamento": [], "afirmacao": []}
    cena_atual = None
    for num_linha, linha in enumerate(texto_diretor.splitlines(), start=1):
        mc = CENA_RE.match(linha)
        if mc:
            cena_atual = int(mc.group(1))
            continue
        m = CONTRATO_RE.match(linha)
        if not m:
            continue
        rotulo = m.group(1).lower()
        chave = {"promessa": "promessa", "pagamento": "pagamento",
                 "pergunta aberta": "pergunta", "fechamento": "fechamento"}.get(rotulo, "afirmacao")
        itens[chave].append({
            "id": (m.group(2) or "").strip() or None,
            "texto": m.group(3).strip(),
            "cena": cena_atual,
            "linha": num_linha,
        })
    return itens

def _id_efetivo(item, padrao):
    return item["id"] or padrao

def conferir_contrato(texto_diretor):
    """Promessa paga, pergunta fechada e afirmação com fonte; falha alto."""
    itens = extrair_contrato(texto_diretor)
    erros = []
    promessas = {}
    for p in itens["promessa"]:
        pid = _id_efetivo(p, "P1")
        if pid in promessas:
            erros.append({"tipo": "promessa_duplicada", "id": pid, "cena": p["cena"],
                          "linha": p["linha"],
                          "detalhe": f"id de promessa repetido ({pid}); use ids distintos como [P1], [P2]"})
        else:
            promessas[pid] = p
    perguntas = {}
    for q in itens["pergunta"]:
        qid = _id_efetivo(q, "Q1")
        if qid in perguntas:
            erros.append({"tipo": "pergunta_duplicada", "id": qid, "cena": q["cena"],
                          "linha": q["linha"],
                          "detalhe": f"id de pergunta aberta repetido ({qid}); use ids distintos como [Q1], [Q2]"})
        else:
            perguntas[qid] = q
    pagos = set()
    for pg in itens["pagamento"]:
        alvo = _id_efetivo(pg, "P1")
        if alvo not in promessas:
            erros.append({"tipo": "pagamento_sem_promessa", "id": alvo, "cena": pg["cena"],
                          "linha": pg["linha"], "detalhe": "pagamento referencia promessa não declarada"})
        else:
            pagos.add(alvo)
    for pid, promessa in promessas.items():
        if pid not in pagos:
            erros.append({"tipo": "promessa_sem_pagamento", "id": pid, "linha": promessa["linha"],
                          "detalhe": f"promessa do gancho sem pagamento marcado: {promessa['texto']}"})
    fechadas = set()
    for fe in itens["fechamento"]:
        alvo = _id_efetivo(fe, "Q1")
        if alvo not in perguntas:
            erros.append({"tipo": "fechamento_sem_pergunta", "id": alvo, "cena": fe["cena"],
                          "linha": fe["linha"], "detalhe": "fechamento referencia pergunta não declarada"})
            continue
        pergunta = perguntas[alvo]
        if fe["cena"] is not None and pergunta["cena"] is not None and fe["cena"] < pergunta["cena"]:
            erros.append({"tipo": "fechamento_antes_da_pergunta", "id": alvo, "cena": fe["cena"],
                          "linha": fe["linha"], "detalhe": "fechamento em cena anterior à pergunta aberta"})
            continue
        fechadas.add(alvo)
    for qid, pergunta in perguntas.items():
        if qid not in fechadas:
            erros.append({"tipo": "pergunta_sem_fechamento", "id": qid, "cena": pergunta["cena"],
                          "linha": pergunta["linha"],
                          "detalhe": f"pergunta aberta sem fechamento marcado: {pergunta['texto']}"})
    for af in itens["afirmacao"]:
        m = FONTE_RE.search(af["texto"])
        fonte = m.group(1).strip().strip(".").lower() if m else ""
        if fonte in FONTE_VAZIA:
            erros.append({"tipo": "afirmacao_sem_fonte", "id": af["id"], "cena": af["cena"],
                          "linha": af["linha"],
                          "detalhe": f"afirmação do livro-razão sem fonte conferível: {af['texto']}"})
    resumo = {chave: len(lista) for chave, lista in itens.items()}
    return resumo, erros


def _duplicados(ids):
    vistos = set()
    dups = []
    for n in ids:
        if n in vistos and n not in dups:
            dups.append(n)
        vistos.add(n)
    return dups


def comparar(texto_diretor, texto_narracao, wpm=150):
    if wpm <= 0:
        raise ValueError("wpm deve ser inteiro positivo")
    cenas_dir = extrair_diretor(texto_diretor)
    cenas_nar, vazamentos = extrair_narracao(texto_narracao)
    erros = []

    if not cenas_dir:
        erros.append({"tipo": "formato", "detalhe": "nenhuma 'Cena N' encontrada no arquivo do diretor"})
    if not cenas_nar:
        erros.append({"tipo": "formato", "detalhe": "nenhuma 'Cena N' encontrada no arquivo de narração"})

    for v in vazamentos:
        erros.append({"tipo": "vazamento_producao", **v})

    contrato_resumo, contrato_erros = conferir_contrato(texto_diretor)
    erros.extend(contrato_erros)

    ids_dir = [c[0] for c in cenas_dir]
    ids_nar = [c[0] for c in cenas_nar]
    dups_dir = _duplicados(ids_dir)
    dups_nar = _duplicados(ids_nar)
    if dups_dir:
        erros.append({"tipo": "cenas_duplicadas", "arquivo": "diretor", "cenas": dups_dir})
    if dups_nar:
        erros.append({"tipo": "cenas_duplicadas", "arquivo": "narracao", "cenas": dups_nar})
    if ids_dir != ids_nar:
        erros.append({"tipo": "cenas_divergentes", "diretor": ids_dir, "narracao": ids_nar})

    total_palavras = sum(len(_tokens(fala_n)) for _, fala_n in cenas_nar)
    mapa_nar = {}
    for num_n, fala_n in cenas_nar:
        mapa_nar.setdefault(num_n, fala_n)

    comparadas = set()
    for num_d, fala_d in cenas_dir:
        if num_d in comparadas or num_d not in mapa_nar:
            continue
        comparadas.add(num_d)
        toks_d = _tokens(fala_d)
        toks_n = _tokens(mapa_nar[num_d])
        if toks_d != toks_n:
            pos = 0
            while pos < min(len(toks_d), len(toks_n)) and toks_d[pos] == toks_n[pos]:
                pos += 1
            trecho_d = " ".join(toks_d[max(0, pos - 3):pos + 5])
            trecho_n = " ".join(toks_n[max(0, pos - 3):pos + 5])
            erros.append({
                "tipo": "fala_divergente",
                "cena": num_d,
                "posicao_palavra": pos + 1,
                "diretor": trecho_d,
                "narracao": trecho_n,
            })

    return {
        "ok": len(erros) == 0,
        "cenas": len(cenas_dir),
        "palavras_faladas": total_palavras,
        "duracao_estimada_seg": round(total_palavras / wpm * 60, 1) if total_palavras else 0.0,
        "contrato": contrato_resumo,
        "erros": erros,
    }

def _inteiro_positivo(valor):
    try:
        n = int(valor)
    except ValueError:
        raise argparse.ArgumentTypeError(f"wpm inválido: {valor!r}")
    if n <= 0:
        raise argparse.ArgumentTypeError("wpm deve ser inteiro positivo")
    return n

def _violacoes_contrato(erros):
    """Erros internos -> violações do contrato (local + regra + detalhe)."""
    saida = []
    for e in erros:
        local = []
        if e.get("cena") is not None:
            local.append(f"cena{e['cena']}")
        if e.get("linha") is not None:
            local.append(f"linha{e['linha']}")
        if e.get("posicao_palavra") is not None:
            local.append(f"palavra{e['posicao_palavra']}")
        detalhe = e.get("detalhe") or e.get("motivo") or ""
        extras = {k: v for k, v in e.items()
                  if k not in ("tipo", "cena", "linha", "posicao_palavra", "detalhe", "motivo")}
        if extras:
            detalhe = (detalhe + " " if detalhe else "") + json.dumps(extras, ensure_ascii=False)
        saida.append(violacao(e.get("tipo", "sem_regra"), ":".join(local) or "-",
                              detalhe, nivel="ERRO"))
    return saida

def main():
    ap = argparse.ArgumentParser(description="Valida sincronia integral diretor x narração.")
    ap.add_argument("diretor", help="Arquivo do diretor (.md)")
    ap.add_argument("narracao", help="Arquivo de narração (.md)")
    ap.add_argument("--wpm", type=_inteiro_positivo, default=150)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--detalhado", action="store_true",
                    help="formato longo antigo; padrão é o contrato de saída (só violações, com teto)")
    adicionar_argumentos_contrato(ap)
    a = ap.parse_args()
    try:
        dir_txt = pathlib.Path(a.diretor).read_text(encoding="utf-8-sig")
        nar_txt = pathlib.Path(a.narracao).read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        print("erro: arquivo não é UTF-8 válido", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"erro: não consegui ler o arquivo ({e.strerror or e})", file=sys.stderr)
        return 1
    res = comparar(dir_txt, nar_txt, wpm=a.wpm)
    conteudo = dir_txt + "\x00" + nar_txt
    if a.hash_anterior and a.hash_anterior.strip().lower() == hash_curto(conteudo):
        print(f"sem mudança {hash_curto(conteudo)}")
    elif a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    elif not a.detalhado:
        try:
            saida = formatar_violacoes(_violacoes_contrato(res["erros"]),
                                       max_chars=a.max_chars, max_linhas=a.max_linhas,
                                       conteudo=conteudo)
        except ValueError as e:
            print(f"erro: {e}", file=sys.stderr)
            return 1
        print(saida, file=sys.stdout if res["ok"] else sys.stderr)
    else:
        if res["ok"]:
            extra = ""
            if any(res["contrato"].values()):
                c = res["contrato"]
                extra = (f"; contrato ok: {c['promessa']} promessa(s) paga(s), "
                         f"{c['pergunta']} pergunta(s) fechada(s), {c['afirmacao']} afirmação(ões) com fonte")
            print(f"sincronia ok: {res['cenas']} cenas, {res['palavras_faladas']} palavras (~{res['duracao_estimada_seg']}s a {a.wpm} ppm){extra}")
        else:
            print(f"sincronia reprovada ({len(res['erros'])} erro(s)):", file=sys.stderr)
            for e in res["erros"]:
                print(" -", json.dumps(e, ensure_ascii=False), file=sys.stderr)
    return 0 if res["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
