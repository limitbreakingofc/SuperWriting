#!/usr/bin/env python3
"""Lê CSV de retenção exportado do YouTube Studio e reporta quedas honestas.

Uso:
  retencao.py retencao.csv [--duracao SEG] [--marcos marcos.txt] [--quedas N]
  retencao.py retencao.csv --notas notas.md --canal "Nome do canal" --video "Título ou id"
  retencao.py --ler-notas notas.md [--ultimas N]

Formato esperado do CSV (cabeçalhos PT ou EN, separador , ; ou tab):
  coluna de tempo: segundos ("Tempo (s)", "Segundos", "Time (seconds)"),
    relógio ("Tempo", "Position" com valores mm:ss) ou percentual do vídeo
    ("Tempo decorrido do vídeo (%)", "Elapsed video time (%)"; com --duracao
    o percentual vira segundos, sem duração o relatório fica em % do vídeo);
  coluna de retenção: "Retenção absoluta do público (%)",
    "Absolute audience retention (%)", "Retenção (%)", "Audience retention".
    Valores de 0 a 1 são lidos como fração e convertidos para percentual.
  colunas opcionais de saída e pulo ("Saíram", "Exits", "Pularam", "Skips"):
    sem elas, sair e pular não se separam, e o relatório declara isso.

A exportação do Studio traz no máximo cerca de 100 pontos, então cada queda
é reportada como janela entre dois pontos medidos, nunca como segundo exato.
Marcos (opcional): arquivo de texto ou CSV com uma linha por marco no
formato "mm:ss texto da fala ou do quadro" (aceita também segundos e
"segundos;texto"), para ligar a janela da queda ao que estava na tela.
Notas: arquivo .md ou .json escolhido pelo usuário, sempre em append e
datado, um arquivo por canal, para reler antes do próximo roteiro.
"""
import argparse, csv, datetime, io, json, pathlib, re, sys, unicodedata

def _norm(texto):
    t = unicodedata.normalize("NFKD", str(texto).lower())
    return "".join(c for c in t if not unicodedata.combining(c)).strip()

def _numero(valor):
    """Converte '45,2%', '0.45', '1.234,5' ou '90' em float; None se falhar."""
    if valor is None:
        return None
    s = str(valor).strip().replace("%", "").strip()
    if not s:
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None

def _tempo(valor):
    """Converte segundos, mm:ss ou h:mm:ss em segundos; None se falhar."""
    if valor is None:
        return None
    s = str(valor).strip()
    if ":" in s:
        partes = s.split(":")
        try:
            nums = [float(p.replace(",", ".")) for p in partes]
        except ValueError:
            return None
        total = 0.0
        for n in nums:
            total = total * 60 + n
        return total
    return _numero(s)

def _classificar_cabecalho(nome):
    """Devolve o papel da coluna: tempo_pct, tempo, retencao, sair, pular, relativa, None."""
    n = _norm(nome)
    if any(k in n for k in ("relativa", "relative")):
        return "relativa"
    if any(k in n for k in ("sair", "saida", "exit", "abandon", "left the")):
        return "sair"
    if any(k in n for k in ("pular", "pulo", "skip", "seek", "avanc")):
        return "pular"
    if any(k in n for k in ("retencao", "retention", "assistindo", "watching")) or (
        "publico" in n or "audience" in n
    ):
        return "retencao"
    if any(k in n for k in ("tempo", "time", "segundo", "second", "posicao", "position",
                             "decorrido", "elapsed", "progresso", "timestamp")):
        if "%" in nome or "percent" in n or "porcent" in n:
            return "tempo_pct"
        return "tempo"
    return None

def ler_csv(texto):
    """Lê o CSV e devolve dict com pontos ordenados e metadados da leitura."""
    linhas = [l for l in texto.splitlines() if l.strip()]
    if len(linhas) < 2:
        raise ValueError("CSV sem linhas de dados suficientes")
    # O Studio às vezes exporta linhas de título antes do cabeçalho: procura
    # a primeira linha que tenha coluna de tempo e de retenção reconhecível.
    inicio = None
    delimitador = ","
    for i, linha in enumerate(linhas[:10]):
        for delim in (";", ",", "\t"):
            papeis = [_classificar_cabecalho(c) for c in linha.split(delim)]
            if "retencao" in papeis and ("tempo" in papeis or "tempo_pct" in papeis):
                inicio, delimitador = i, delim
                break
        if inicio is not None:
            break
    if inicio is None:
        raise ValueError(
            "não reconheci as colunas de tempo e retenção no cabeçalho; "
            "esperado algo como 'Tempo decorrido do vídeo (%)' + 'Retenção absoluta do público (%)' "
            "ou 'Segundos' + 'Retenção (%)' (PT ou EN)"
        )
    leitor = csv.DictReader(io.StringIO("\n".join(linhas[inicio:])), delimiter=delimitador)
    colunas = {}
    for nome in leitor.fieldnames or []:
        papel = _classificar_cabecalho(nome)
        if papel and papel not in colunas:
            colunas[papel] = nome
    eixo_pct = "tempo" not in colunas
    col_tempo = colunas.get("tempo") or colunas.get("tempo_pct")
    pontos = []
    for linha in leitor:
        t = _tempo(linha.get(col_tempo))
        r = _numero(linha.get(colunas["retencao"]))
        if t is None or r is None:
            continue
        ponto = {"t": t, "retencao": r}
        for papel in ("sair", "pular"):
            if papel in colunas:
                v = _numero(linha.get(colunas[papel]))
                ponto[papel] = v if v is not None else 0.0
        pontos.append(ponto)
    if len(pontos) < 2:
        raise ValueError("menos de dois pontos válidos de tempo e retenção no CSV")
    pontos.sort(key=lambda p: p["t"])
    # Remove tempos repetidos mantendo o último valor medido.
    limpos = []
    for p in pontos:
        if limpos and limpos[-1]["t"] == p["t"]:
            limpos[-1] = p
        else:
            limpos.append(p)
    notas = []
    if max(p["retencao"] for p in limpos) <= 1.0:
        for p in limpos:
            p["retencao"] *= 100.0
        notas.append("retenção lida como fração de 0 a 1 e convertida para percentual")
    if "relativa" in colunas:
        notas.append("coluna de retenção relativa ignorada: ela compara com vídeos parecidos, não mede quem ficou")
    return {
        "pontos": limpos,
        "eixo": "pct" if eixo_pct else "seg",
        "tem_sair_pular": "sair" in colunas and "pular" in colunas,
        "notas_leitura": notas,
    }

def ler_marcos(texto):
    """Lê marcos 'mm:ss texto' ou 'segundos;texto'; devolve lista ordenada."""
    marcos = []
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        m = re.match(r"^(\d+(?::\d{1,2}){0,2}(?:[.,]\d+)?)\s*[;,\t ]\s*(.+)$", linha)
        if not m:
            continue
        t = _tempo(m.group(1))
        rotulo = m.group(2).strip().strip(";").strip()
        if t is not None and rotulo and _norm(rotulo) not in ("texto", "fala", "marco"):
            marcos.append({"t": t, "texto": rotulo})
    marcos.sort(key=lambda x: x["t"])
    return marcos

def fmt_tempo(t, eixo):
    if eixo == "pct":
        return f"{t:.0f}%" if abs(t - round(t)) < 0.05 else f"{t:.1f}%"
    t = int(round(t))
    h, resto = divmod(t, 3600)
    m, s = divmod(resto, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"

def analisar(leitura, duracao=None, marcos=None, n_quedas=5):
    """Calcula quedas como janela entre pontos e liga marcos quando houver."""
    pontos = [dict(p) for p in leitura["pontos"]]
    eixo = leitura["eixo"]
    limitacoes = list(leitura["notas_leitura"])
    if eixo == "pct" and duracao:
        for p in pontos:
            p["t"] = p["t"] / 100.0 * duracao
        eixo = "seg"
    elif eixo == "pct":
        limitacoes.append(
            "tempo em percentual do vídeo, sem duração informada: janelas em % do vídeo; "
            "passe --duracao SEGUNDOS para converter em relógio"
        )
    if not leitura["tem_sair_pular"]:
        limitacoes.append(
            "CSV sem colunas de saída e pulo: a curva sozinha não separa quem saiu do vídeo "
            "de quem pulou para frente; não atribua a queda a uma das duas causas"
        )
    marcos = marcos or []
    if marcos and eixo == "pct":
        limitacoes.append("marcos em segundos não alinham com eixo em percentual sem --duracao; marcos ignorados")
        marcos = []

    quedas = []
    for a, b in zip(pontos, pontos[1:]):
        delta = b["retencao"] - a["retencao"]
        if delta >= 0:
            continue
        queda = {
            "janela": [a["t"], b["t"]],
            "janela_texto": f"{fmt_tempo(a['t'], eixo)} a {fmt_tempo(b['t'], eixo)}",
            "retencao_antes": round(a["retencao"], 1),
            "retencao_depois": round(b["retencao"], 1),
            "queda_pp": round(-delta, 1),
        }
        if leitura["tem_sair_pular"]:
            # Sair/pular do ponto final da janela: o evento ocorreu dentro dela.
            sair, pular = b.get("sair", 0.0), b.get("pular", 0.0)
            queda["sair"] = sair
            queda["pular"] = pular
            if sair == 0 and pular == 0:
                queda["predominio"] = "sem eventos registrados na janela"
            elif sair > pular:
                queda["predominio"] = "predomina sair do vídeo"
            elif pular > sair:
                queda["predominio"] = "predomina pular para frente"
            else:
                queda["predominio"] = "sair e pular empatados na janela"
        if marcos:
            dentro = [m["texto"] for m in marcos if a["t"] < m["t"] <= b["t"]]
            antes = [m for m in marcos if m["t"] <= a["t"]]
            queda["marcos_na_janela"] = dentro
            queda["marco_em_curso"] = antes[-1]["texto"] if antes else None
        quedas.append(queda)
    quedas.sort(key=lambda q: q["queda_pp"], reverse=True)
    quedas = quedas[: max(0, n_quedas)]

    resultado = {
        "eixo": eixo,
        "pontos": len(pontos),
        "retencao_inicial": round(pontos[0]["retencao"], 1),
        "retencao_final": round(pontos[-1]["retencao"], 1),
        "quedas": quedas,
        "limitacoes": limitacoes,
        "aviso_janela": (
            "cada queda é a janela entre dois pontos medidos da exportação "
            "(no máximo cerca de 100 pontos): a saída aconteceu em algum "
            "momento dentro da janela, não num segundo exato"
        ),
    }
    if eixo == "seg":
        perto_30 = min(pontos, key=lambda p: abs(p["t"] - 30))
        if perto_30["t"] <= 60:
            resultado["retencao_perto_30s"] = {
                "t": perto_30["t"],
                "t_texto": fmt_tempo(perto_30["t"], eixo),
                "retencao": round(perto_30["retencao"], 1),
            }
    return resultado

def texto_relatorio(res, canal=None, video=None):
    linhas = []
    if canal or video:
        linhas.append(f"Canal: {canal or '(não informado)'} | Vídeo: {video or '(não informado)'}")
    linhas.append(
        f"Pontos medidos: {res['pontos']} | retenção inicial {res['retencao_inicial']}% | "
        f"final {res['retencao_final']}%"
    )
    if "retencao_perto_30s" in res:
        r = res["retencao_perto_30s"]
        linhas.append(f"Perto dos 30s ({r['t_texto']}): {r['retencao']}% ainda assistindo")
    if res["quedas"]:
        linhas.append("Maiores quedas (janela entre pontos, não segundo exato):")
        for q in res["quedas"]:
            linha = (
                f"- {q['janela_texto']}: {q['retencao_antes']}% para {q['retencao_depois']}% "
                f"(queda de {q['queda_pp']} pontos percentuais)"
            )
            if "predominio" in q:
                linha += f"; {q['predominio']} (sair {q['sair']:g}, pular {q['pular']:g})"
            linhas.append(linha)
            if q.get("marco_em_curso"):
                linhas.append(f"  em curso ao entrar na janela: {q['marco_em_curso']}")
            for texto in q.get("marcos_na_janela", []):
                linhas.append(f"  marco dentro da janela: {texto}")
    else:
        linhas.append("Nenhuma queda entre pontos consecutivos.")
    linhas.append("Limitações: " + res["aviso_janela"] + ".")
    for lim in res["limitacoes"]:
        linhas.append(f"- {lim}")
    return "\n".join(linhas)

def gravar_notas(caminho, res, canal, video, data):
    """Append datado em .md ou .json; nunca sobrescreve arquivo ilegível."""
    p = pathlib.Path(caminho)
    entrada = {
        "data": data,
        "canal": canal,
        "video": video,
        "retencao_inicial": res["retencao_inicial"],
        "retencao_final": res["retencao_final"],
        "quedas": res["quedas"],
        "limitacoes": res["limitacoes"],
    }
    if p.suffix.lower() == ".json":
        dados = []
        if p.exists() and p.read_text(encoding="utf-8-sig").strip():
            try:
                dados = json.loads(p.read_text(encoding="utf-8-sig"))
            except json.JSONDecodeError:
                raise ValueError(f"{caminho} existe e não é JSON válido; nada foi gravado")
            if not isinstance(dados, list):
                raise ValueError(f"{caminho} não contém uma lista JSON de notas; nada foi gravado")
        dados.append(entrada)
        p.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    elif p.suffix.lower() in (".md", ".markdown", ".txt"):
        bloco = [
            f"\n## {data} | {canal or 'canal não informado'} | {video or 'vídeo não informado'}\n",
            texto_relatorio(res) + "\n",
            "Hipótese para o próximo roteiro (preencher com o que muda na abertura ou no bloco): \n",
        ]
        with p.open("a", encoding="utf-8") as f:
            f.write("".join(bloco))
    else:
        raise ValueError("arquivo de notas deve terminar em .md ou .json")

def ler_notas(caminho, ultimas=3):
    p = pathlib.Path(caminho)
    if not p.exists():
        raise ValueError(f"arquivo de notas não encontrado: {caminho}")
    texto = p.read_text(encoding="utf-8-sig")
    if p.suffix.lower() == ".json":
        try:
            dados = json.loads(texto)
        except json.JSONDecodeError:
            raise ValueError(f"{caminho} não é JSON válido")
        if not isinstance(dados, list) or not dados:
            return "sem notas registradas"
        return json.dumps(dados[-ultimas:], ensure_ascii=False, indent=2)
    secoes = re.split(r"(?m)^(?=## )", texto)
    secoes = [s.strip() for s in secoes if s.strip().startswith("## ")]
    if not secoes:
        return "sem notas registradas"
    return "\n\n".join(secoes[-ultimas:])

def main():
    ap = argparse.ArgumentParser(description="Lê CSV de retenção do YouTube Studio com janelas honestas.")
    ap.add_argument("csv", nargs="?", help="CSV exportado do Studio")
    ap.add_argument("--duracao", type=float, help="duração do vídeo em segundos (converte eixo em %%)")
    ap.add_argument("--marcos", help="arquivo de marcos 'mm:ss texto' para ligar queda a fala ou quadro")
    ap.add_argument("--quedas", type=int, default=5, help="quantas maiores quedas reportar (padrão 5)")
    ap.add_argument("--notas", help="arquivo .md ou .json de notas do canal (append datado)")
    ap.add_argument("--canal", help="nome do canal, para a nota")
    ap.add_argument("--video", help="título ou id do vídeo, para a nota")
    ap.add_argument("--data", default=datetime.date.today().isoformat(), help="data da nota (AAAA-MM-DD)")
    ap.add_argument("--ler-notas", help="mostra as últimas notas do arquivo e sai")
    ap.add_argument("--ultimas", type=int, default=3, help="quantas notas mostrar com --ler-notas (padrão 3)")
    ap.add_argument("--json", action="store_true", help="emite o relatório como JSON no stdout")
    a = ap.parse_args()
    try:
        if a.ler_notas:
            print(ler_notas(a.ler_notas, a.ultimas))
            return 0
        if not a.csv:
            ap.error("informe o CSV de retenção ou use --ler-notas")
        if a.duracao is not None and a.duracao <= 0:
            raise ValueError("--duracao deve ser positiva")
        texto = pathlib.Path(a.csv).read_text(encoding="utf-8-sig")
        marcos = ler_marcos(pathlib.Path(a.marcos).read_text(encoding="utf-8-sig")) if a.marcos else []
        res = analisar(ler_csv(texto), duracao=a.duracao, marcos=marcos, n_quedas=a.quedas)
        if a.notas:
            gravar_notas(a.notas, res, a.canal, a.video, a.data)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(texto_relatorio(res, a.canal, a.video))
            if a.notas:
                print(f"Nota gravada em {a.notas} (append, {a.data}).")
        return 0
    except (ValueError, OSError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
