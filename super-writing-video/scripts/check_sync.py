#!/usr/bin/env python3
"""Valida sincronia integral entre arquivo do diretor e arquivo de narração.

Uso: check_sync.py diretor.md narracao.md [--wpm N] [--json]
Extrai as falas por cena do diretor e compara bloco a bloco com a narração,
ignorando apenas marcações de leitura autorizadas ([pausa], [pronúncia: ...],
negrito de ênfase). Bloqueia divergência no meio da cena, cenas faltantes e
vazamento de marcação de produção na narração (ED-119, ED-124).
"""
import argparse, json, pathlib, re, sys

CENA_RE = re.compile(r"^\s*(?:#{1,6}\s*)?(?:\*{1,2})?Cena\s+(\d+)\b", re.I)
FALA_RE = re.compile(r"^\s*(?:[-*]\s*)?(?:\*{1,2})?Fala\s*:?\s*(?:\*{1,2})?\s*:?\s*(.*)$", re.I)
CAMPO_PROD_RE = re.compile(
    r"^\s*(?:[-*]\s*)?(?:\*{1,2})?"
    r"(?:Imagem|Tela|Áudio|Audio|Edição|Edicao|Prova|Lacuna|Função|Funcao|Fonte|Crédito|Credito|Checagem)"
    r"(?:\s+e\s+\w+)?\s*:?\s*(?:\*{1,2})?\s*:",
    re.I,
)
URL_RE = re.compile(r"https?://\S+", re.I)
MARCA_LEITURA_RE = re.compile(r"\[\s*(?:pausa|pron[úu]ncia\s*:[^\]]*)\s*\]", re.I)
TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)*|[\wÀ-ÿ]+(?:[-'][\wÀ-ÿ]+)*")

def _limpar_leitura(texto):
    """Remove apenas marcações de leitura autorizadas, preservando toda a fala."""
    t = MARCA_LEITURA_RE.sub(" ", texto)
    t = re.sub(r"\*{1,2}([^*]+)\*{1,2}", r"\1", t)
    return t

def _tokens(texto):
    return [tok.lower() for tok in TOKEN_RE.findall(_limpar_leitura(texto))]

def extrair_diretor(texto):
    """Extrai {numero_cena: texto_fala} na ordem do arquivo do diretor."""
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

    def fechar():
        nonlocal cena_atual, linhas_fala
        if cena_atual is not None:
            cenas.append((cena_atual, " ".join(l.strip() for l in linhas_fala if l.strip())))
        cena_atual = None
        linhas_fala = []

    for num_linha, linha in enumerate(texto.splitlines(), start=1):
        mc = CENA_RE.match(linha)
        if mc:
            fechar()
            cena_atual = int(mc.group(1))
            continue
        if cena_atual is None:
            # Cabeçalho curto antes da Cena 1 é permitido (título, versão, duração).
            continue
        if CAMPO_PROD_RE.match(linha):
            vazamentos.append({"linha": num_linha, "motivo": "campo de produção na narração", "trecho": linha.strip()})
            continue
        if URL_RE.search(linha):
            vazamentos.append({"linha": num_linha, "motivo": "URL vazada na narração", "trecho": linha.strip()})
            continue
        if linha.strip():
            linhas_fala.append(linha)
    fechar()
    return cenas, vazamentos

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

    ids_dir = [c[0] for c in cenas_dir]
    ids_nar = [c[0] for c in cenas_nar]
    if ids_dir != ids_nar:
        erros.append({"tipo": "cenas_divergentes", "diretor": ids_dir, "narracao": ids_nar})

    total_palavras = 0
    for (num_d, fala_d), (num_n, fala_n) in zip(cenas_dir, cenas_nar):
        toks_d = _tokens(fala_d)
        toks_n = _tokens(fala_n)
        total_palavras += len(toks_n)
        if num_d != num_n:
            continue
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

def main():
    ap = argparse.ArgumentParser(description="Valida sincronia integral diretor x narração.")
    ap.add_argument("diretor", help="Arquivo do diretor (.md)")
    ap.add_argument("narracao", help="Arquivo de narração (.md)")
    ap.add_argument("--wpm", type=_inteiro_positivo, default=150)
    ap.add_argument("--json", action="store_true")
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
    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if res["ok"]:
            print(f"sincronia ok: {res['cenas']} cenas, {res['palavras_faladas']} palavras (~{res['duracao_estimada_seg']}s a {a.wpm} ppm)")
        else:
            print(f"sincronia reprovada ({len(res['erros'])} erro(s)):", file=sys.stderr)
            for e in res["erros"]:
                print(" -", json.dumps(e, ensure_ascii=False), file=sys.stderr)
    return 0 if res["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
