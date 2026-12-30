#!/usr/bin/env python3
"""Contrato duro de saída para validadores: teto, só violações, delta.

Regras do contrato (a saída entra no contexto de quem chama; código, não):
- teto rígido de caracteres e de linhas, configurável, contando o rodapé;
- só violações: item aprovado nunca é listado (sem violação, uma linha
  ``ok hash=<hash>`` e nada mais);
- uma linha por violação: ``<nivel> <local> [<regra>] <detalhe>``;
- deduplicação de linhas idênticas, preservando a primeira ocorrência;
- ao truncar, a contagem de omitidas é obrigatória no rodapé:
  ``+N omitida(s); hash=<hash>`` (sem truncar, só ``hash=<hash>``);
- delta: hash curto (12 hex de SHA-256) do conteúdo avaliado, ou das
  violações canônicas quando o conteúdo não é passado. Se o chamador
  devolver o hash anterior e ele for igual, a saída é só
  ``sem mudança <hash>``.

Uso típico:
    from contrato_saida import formatar_violacoes, violacao
    print(formatar_violacoes(
        [violacao("titulo_longo", "titulo", "92 caracteres", nivel="aviso")],
        conteudo=titulo, hash_anterior=anterior))

Só biblioteca padrão, sem rede e sem escrita em disco.
"""
import hashlib

MAX_CHARS_PADRAO = 1500
MAX_LINHAS_PADRAO = 30
MIN_CHARS = 32  # precisa caber "sem mudança <hash de 12>" e o rodapé
TAMANHO_HASH = 12


def hash_curto(conteudo):
    """Hash curto e estável de str/bytes: 12 hex de SHA-256."""
    if isinstance(conteudo, str):
        conteudo = conteudo.encode("utf-8")
    return hashlib.sha256(conteudo).hexdigest()[:TAMANHO_HASH]


def violacao(regra, local, detalhe, nivel=None):
    """Monta uma violação canônica para formatar_violacoes."""
    return {"regra": regra, "local": local, "detalhe": detalhe, "nivel": nivel}


def _linha(v):
    if isinstance(v, str):
        texto = v
    else:
        nivel = v.get("nivel") or v.get("severidade") or ""
        local = v.get("local") or v.get("localizacao") or v.get("area") or "-"
        regra = v.get("regra") or v.get("id") or v.get("tipo") or "sem_regra"
        detalhe = v.get("detalhe") or v.get("mensagem") or ""
        texto = f"{nivel} {local} [{regra}] {detalhe}"
    return " ".join(str(texto).split())


def deduplicar(violacoes):
    """Linhas normalizadas sem repetição, na ordem da primeira ocorrência."""
    vistas = set()
    linhas = []
    for v in violacoes:
        linha = _linha(v)
        if linha not in vistas:
            vistas.add(linha)
            linhas.append(linha)
    return linhas


def formatar_violacoes(violacoes, max_chars=MAX_CHARS_PADRAO,
                       max_linhas=MAX_LINHAS_PADRAO, conteudo=None,
                       hash_anterior=None, cabecalho=None):
    """Formata violações sob teto rígido; devolve str sem newline final.

    ``conteudo`` (str/bytes) é a base do hash do delta; sem ele, o hash é
    das violações deduplicadas. ``cabecalho`` opcional ocupa uma linha e
    conta no teto (ex.: nota final de um painel). Levanta ValueError para
    teto impossível de cumprir junto do rodapé obrigatório.
    """
    if not isinstance(max_chars, int) or max_chars < MIN_CHARS:
        raise ValueError(f"max_chars deve ser inteiro >= {MIN_CHARS}")
    if not isinstance(max_linhas, int) or max_linhas < 1:
        raise ValueError("max_linhas deve ser inteiro >= 1")
    linhas = deduplicar(violacoes)
    base_hash = conteudo if conteudo is not None else "\n".join(linhas)
    h = hash_curto(base_hash)
    if hash_anterior is not None and str(hash_anterior).strip().lower() == h:
        return f"sem mudança {h}"
    if not linhas and not cabecalho:
        return f"ok hash={h}"

    # Reserva o pior rodapé possível para o teto nunca estourar.
    rodape_max = f"+{len(linhas)} omitida(s); hash={h}"
    orcamento = max_chars - len(rodape_max) - 1  # -1: newline antes do rodapé
    limite_linhas = max_linhas - 1  # última linha é o rodapé

    saida = []
    usado = 0
    if cabecalho and limite_linhas >= 1:
        cab = " ".join(str(cabecalho).split())
        if len(cab) > orcamento:
            cab = cab[:max(0, orcamento - 1)].rstrip() + "…"
        if cab:
            saida.append(cab)
            usado = len(cab)
    mostradas = 0
    for linha in linhas:
        if len(saida) >= limite_linhas:
            break
        custo = len(linha) + (1 if saida else 0)
        if usado + custo > orcamento:
            if mostradas == 0 and len(saida) < limite_linhas:
                # Uma violação gigante não pode esconder todas: corta a linha.
                espaco = orcamento - usado - (1 if saida else 0)
                if espaco >= 8:
                    saida.append(linha[:espaco - 1].rstrip() + "…")
                    mostradas += 1
            break
        saida.append(linha)
        usado += custo
        mostradas += 1
    omitidas = len(linhas) - mostradas
    rodape = f"+{omitidas} omitida(s); hash={h}" if omitidas else f"hash={h}"
    resultado = "\n".join(saida + [rodape]) if saida else rodape
    assert len(resultado) <= max_chars and len(resultado.splitlines()) <= max_linhas
    return resultado


def adicionar_argumentos_contrato(ap, max_chars=MAX_CHARS_PADRAO,
                                 max_linhas=MAX_LINHAS_PADRAO):
    """Adiciona --max-chars/--max-linhas/--hash-anterior a um ArgumentParser."""
    ap.add_argument("--max-chars", type=int, default=max_chars,
                    help=f"teto rígido de caracteres da saída de violações (padrão {max_chars})")
    ap.add_argument("--max-linhas", type=int, default=max_linhas,
                    help=f"teto rígido de linhas da saída de violações (padrão {max_linhas})")
    ap.add_argument("--hash-anterior", metavar="HASH",
                    help="hash da chamada anterior; igual devolve só 'sem mudança <hash>'")
    return ap

if __name__ == "__main__":
    import sys as _sys
    if any(a not in ("-h", "--help") for a in _sys.argv[1:]):
        print("erro: contrato_saida.py é biblioteca, sem CLI; "
              "importe formatar_violacoes/violacao/hash_curto",
              file=_sys.stderr)
        raise SystemExit(2)
    print("contrato_saida.py é biblioteca importada pelos outros "
          "scripts; não tem CLI. Importe formatar_violacoes, "
          "violacao e hash_curto.")
