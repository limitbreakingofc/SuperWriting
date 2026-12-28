#!/usr/bin/env python3
"""Harness de benchmark científico reproduzível (dev vs held_out, pareamento cego e métricas).

Fica estritamente em tests/ — fora do fluxo normal de escrita (zero custo diário de tokens).

Subcomandos:
  list [--split dev|held_out]
  prepare --outputs DIR --systems SYS1 SYS2 [--split held_out] [--seed 42] --out OUTDIR
  metrics --outputs DIR --systems SYS1 [SYS2...] [--split held_out] [--json]
          [--tokens-json TOKENS.json]
  score --key KEY.json --judgments JUDGMENTS.json [--evaluator human|llm-judge]
        [--seed 42] [--bootstrap 10000] [--json]
  tokens-rota ENTRADA... [--condicao NOME]... [--skill-dir DIR]
  tokens-gate --antes ANTES.json --depois DEPOIS.json [--limiar-pct 10]

Tokens por caso aprovado: skill mais curta que reprova mais é mais
cara. metrics aceita --tokens-json com tokens carregados por caso
({caso: tokens} ou {sistema: {caso: tokens}}; meça a rota com
tokens-rota) e registra tokens_carregados_total_est, casos_aprovados
e tokens_por_caso_aprovado (null sem aprovados ou sem tokens: nunca
dividir por zero nem inventar carga). Aprovação aqui é o proxy
determinístico declarado em avaliar_metricas; julgamento cego manda
na qualidade. tokens-gate reprova (código 1) rota/caso que engordar
além do limiar sem ganho de aprovação: portão de regressão para CI.
Estimativa única em todo o harness: chars/3.8, igual ao route.py.

A apuração de vitórias sai com incerteza: diferença média por caso com
erro-padrão e intervalo de confiança de 95% por bootstrap (semente
fixa, só stdlib) e teste de sinal exato nos casos decisivos. Placar
sem incerteza engana: 11 a 9 em 20 casos não separa os sistemas.

Estrutura esperada em --outputs DIR:
  DIR/<system>/<case_id>.txt
"""
import argparse, collections, importlib.util, json, math, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent
CASES_PATH = HERE / "benchmark_cases.json"
SCRIPTS_DIR = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import analyze

CHARS_POR_TOKEN = 3.8

def estimar_tokens(texto):
    """Estimativa única do harness: chars/3.8, igual ao route.py."""
    return round(len(texto or "") / CHARS_POR_TOKEN)

def tokens_por_caso_aprovado(tokens_total, aprovados):
    """Tokens carregados por caso aprovado; None sem aprovados.

    Zero aprovados não é divisão por zero nem zero de custo: é
    métrica indefinida, e o null declara isso.
    """
    if tokens_total is None or not aprovados:
        return None
    return round(tokens_total / aprovados, 1)

def _carregar_route(skill_dir):
    caminho = pathlib.Path(skill_dir) / "scripts" / "route.py"
    spec = importlib.util.spec_from_file_location("route_tokens", caminho)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo

def tokens_carregados_rota(entradas, condicoes=(), skill_dir=None):
    """Tokens estimados carregados por uma rota (núcleo + módulos).

    Usa resolver/orcamento_rota do route.py da própria skill, sem
    duplicar o grafo. Serve para alimentar metrics --tokens-json e
    o portão tokens-gate com a carga real de cada rota.
    """
    skill_dir = pathlib.Path(skill_dir) if skill_dir else HERE.parent
    route = _carregar_route(skill_dir)
    grafo = route.carregar(skill_dir / "graph.json")
    resultado = route.resolver(grafo, list(entradas), list(condicoes))
    orc = route.orcamento_rota(resultado, grafo, root=skill_dir)
    return {
        "rota": "+".join(entradas),
        "condicoes": sorted(condicoes),
        "arquivos": resultado["arquivos"],
        "tokens_nucleo_est": orc["nucleo"]["tokens_est"],
        "tokens_modulos_est": {m["arquivo"]: m["tokens_est"]
                               for m in orc["modulos_carregados"]},
        "tokens_carregados_est": orc["tokens_carregados_est"],
        "tokens_biblioteca_est": orc["tokens_biblioteca_est"],
        "economia_pct": orc["economia_pct"],
    }

def _normalizar_registro_tokens(registro):
    """Aceita {tokens, aprovados, casos} ou número puro de tokens."""
    if isinstance(registro, (int, float)):
        return {"tokens": registro, "aprovados": None, "casos": None}
    return {"tokens": registro.get("tokens",
                                    registro.get("tokens_carregados_est")),
            "aprovados": registro.get("aprovados"),
            "casos": registro.get("casos")}

def portao_regressao_tokens(antes, depois, limiar_pct=10.0):
    """Reprova rota/caso que engordar > limiar% sem ganho de aprovação.

    antes/depois: {chave: {tokens, aprovados, casos}} (número puro
    vale como tokens sem aprovação conhecida). Ganho de aprovação é
    taxa (aprovados/casos) maior depois; sem casos dos dois lados,
    aprovados absolutos maiores; sem aprovação conhecida, engordar
    além do limiar reprova, porque ganho não comprovado não paga
    token. Chave nova ou sumida é listada, não reprova sozinha.
    Utilizável em CI pelo subcomando tokens-gate (código 1).
    """
    violacoes, detalhes = [], {}
    for chave in sorted(set(antes) & set(depois)):
        a = _normalizar_registro_tokens(antes[chave])
        d = _normalizar_registro_tokens(depois[chave])
        if not a["tokens"]:
            continue
        crescimento = round((d["tokens"] - a["tokens"]) / a["tokens"] * 100, 2)
        if a["aprovados"] is not None and d["aprovados"] is not None:
            if a["casos"] and d["casos"]:
                ganho = d["aprovados"] / d["casos"] - a["aprovados"] / a["casos"]
            else:
                ganho = d["aprovados"] - a["aprovados"]
            ganho = round(ganho, 4)
        else:
            ganho = None
        reprovou = crescimento > limiar_pct and not (ganho is not None and ganho > 0)
        detalhes[chave] = {
            "tokens_antes": a["tokens"], "tokens_depois": d["tokens"],
            "crescimento_pct": crescimento, "ganho_aprovacao": ganho,
            "tokens_por_caso_aprovado_antes":
                tokens_por_caso_aprovado(a["tokens"], a["aprovados"]),
            "tokens_por_caso_aprovado_depois":
                tokens_por_caso_aprovado(d["tokens"], d["aprovados"]),
            "reprovou": reprovou,
        }
        if reprovou:
            violacoes.append(chave)
    return {"aprovado": not violacoes, "limiar_pct": limiar_pct,
            "violacoes": violacoes, "detalhes": detalhes,
            "chaves_novas": sorted(set(depois) - set(antes)),
            "chaves_removidas": sorted(set(antes) - set(depois))}


def carregar_casos(split=None):
    dados = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    casos = dados["cases"]
    if split:
        casos = [c for c in casos if c["split"] == split]
    return casos

def preparar_pares_cegos(casos, outputs_dir, sys_a, sys_b, out_dir, seed=42):
    """Gera pares cegos randomizados com semente fixa e chave separada."""
    outputs_dir = pathlib.Path(outputs_dir)
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    chave = {
        "seed": seed,
        "systems": [sys_a, sys_b],
        "pairs": {},
    }
    blocos_md = [
        "# Avaliação cega A/B (SuperWriting Benchmark)\n",
        f"- Semente de randomização: `{seed}`",
        "- Identidade dos sistemas oculta; desbloqueio exclusivo em `key.json`.",
        "- Critério: escolha `1`, `2` ou `tie` por caso, justificando com base na rubrica e no texto-fonte.\n",
    ]
    incluidos = 0
    for caso in casos:
        cid = caso["id"]
        pa = outputs_dir / sys_a / f"{cid}.txt"
        pb = outputs_dir / sys_b / f"{cid}.txt"
        if not (pa.exists() and pb.exists()):
            continue
        ta = pa.read_text(encoding="utf-8").strip()
        tb = pb.read_text(encoding="utf-8").strip()
        ordem = [sys_a, sys_b] if rng.random() < 0.5 else [sys_b, sys_a]
        textos = {sys_a: ta, sys_b: tb}
        chave["pairs"][cid] = {"1": ordem[0], "2": ordem[1]}
        incluidos += 1
        blocos_md.append(f"## {cid} ({caso['genre']} | {caso['lang']} | {caso['split']})\n")
        blocos_md.append(f"**Pedido:** {caso['prompt']}\n")
        if caso.get("source_text"):
            blocos_md.append(f"**Material-base:**\n> {caso['source_text'].replace(chr(10), chr(10) + '> ')}\n")
        blocos_md.append(f"**Rubrica:** {', '.join(caso['rubric'])}\n")
        blocos_md.append(f"### Versão 1\n\n{textos[ordem[0]]}\n")
        blocos_md.append(f"### Versão 2\n\n{textos[ordem[1]]}\n")
        blocos_md.append("---\n")
    (out_dir / "pairs.md").write_text("\n".join(blocos_md), encoding="utf-8")
    (out_dir / "key.json").write_text(json.dumps(chave, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"included_cases": incluidos, "pairs_file": str(out_dir / "pairs.md"), "key_file": str(out_dir / "key.json")}

def avaliar_metricas(casos, outputs_dir, systems, tokens_por_caso=None):
    """Métricas estilométricas, lint, diff e tokens por caso aprovado.

    tokens_por_caso: {caso: tokens} ou {sistema: {caso: tokens}} com
    os tokens carregados (estimativa chars/3.8) de cada caso; sem
    ele, os campos de token ficam null, nunca estimados por fora.
    Caso aprovado, neste proxy determinístico: sem alerta de lint e
    sem número perdido ou acrescentado no diff (quando há material-
    base). É proxy de custo, não veredito de qualidade: quem julga
    qualidade é o pareamento cego.
    """
    outputs_dir = pathlib.Path(outputs_dir)
    resumo = {}
    for sistema in systems:
        por_caso = {}
        totais = collections.defaultdict(list)
        alertas_totais = 0
        perdas_num = 0
        novos_num = 0
        novos_nomes = 0
        casos_com_diff = 0
        aprovados = 0
        tokens_total = 0
        casos_com_tokens = 0
        mapa_tokens = {}
        if isinstance(tokens_por_caso, dict):
            bruto = tokens_por_caso.get(sistema, tokens_por_caso)
            if isinstance(bruto, dict):
                mapa_tokens = bruto
        for caso in casos:
            cid = caso["id"]
            arq = outputs_dir / sistema / f"{cid}.txt"
            if not arq.exists():
                continue
            texto = arq.read_text(encoding="utf-8")
            m = analyze.analisar(texto)
            lint = analyze.lint_texto(texto, publicado=(caso["genre"] not in ("email", "email_en", "preservacao_voz")))
            entrada = {
                "palavras": m["palavras"],
                "frases": m["frases"],
                "cv_frases": m["cv_frases"],
                "mattr_50": m["mattr_50"],
                "taxa_ancoragem": m["taxa_ancoragem"],
                "lint_alertas": len(lint),
                "lint_regras": [a["regra"] for a in lint],
            }
            alertas_totais += len(lint)
            for k in ("palavras", "cv_frases", "mattr_50", "taxa_ancoragem"):
                totais[k].append(m[k])
            if caso.get("source_text"):
                d = analyze.diff_preservacao(caso["source_text"], texto)
                entrada["diff"] = d
                casos_com_diff += 1
                perdas_num += len(d["perdidos"]["numeros"])
                novos_num += len(d["acrescentados"]["numeros"])
                novos_nomes += len(d["acrescentados"]["nomes_proprios"])
            aprovado = (len(lint) == 0 and (
                "diff" not in entrada or (
                    not entrada["diff"]["perdidos"]["numeros"]
                    and not entrada["diff"]["acrescentados"]["numeros"])))
            entrada["aprovado_proxy"] = aprovado
            aprovados += 1 if aprovado else 0
            carregados = mapa_tokens.get(cid)
            entrada["tokens_carregados_est"] = carregados
            if isinstance(carregados, (int, float)):
                tokens_total += carregados
                casos_com_tokens += 1
            por_caso[cid] = entrada
        n = len(por_caso)
        resumo[sistema] = {
            "casos_avaliados": n,
            "medias": {
                k: round(sum(vals) / len(vals), 3) if vals else 0.0
                for k, vals in totais.items()
            },
            "lint_alertas_totais": alertas_totais,
            "casos_com_diff": casos_com_diff,
            "numeros_perdidos_total": perdas_num,
            "numeros_novos_total": novos_num,
            "nomes_proprios_novos_total": novos_nomes,
            "casos_aprovados": aprovados,
            "casos_com_tokens": casos_com_tokens,
            "tokens_carregados_total_est": tokens_total if casos_com_tokens else None,
            "tokens_por_caso_aprovado": tokens_por_caso_aprovado(
                tokens_total if casos_com_tokens else None, aprovados),
            "por_caso": por_caso,
        }
    return resumo

def intervalo_bootstrap(valores, seed=42, n_boot=10000, nivel=0.95):
    """Média, erro-padrão e IC percentílico por bootstrap com semente fixa.

    Reamostra os casos julgados com reposição. Com poucos casos o
    intervalo é largo de propósito: é a incerteza real do placar.
    """
    valores = list(valores)
    n = len(valores)
    if n == 0:
        return {"n": 0, "media": None, "erro_padrao": None, "ic": None,
                "nivel": nivel, "n_bootstrap": n_boot, "seed": seed}
    rng = random.Random(seed)
    medias = []
    for _ in range(n_boot):
        medias.append(sum(valores[rng.randrange(n)] for _ in range(n)) / n)
    medias.sort()
    alfa = (1 - nivel) / 2
    lo = medias[max(0, int(alfa * n_boot))]
    hi = medias[min(n_boot - 1, int((1 - alfa) * n_boot))]
    media = sum(valores) / n
    variancia = sum((m - sum(medias) / n_boot) ** 2 for m in medias) / n_boot
    return {"n": n, "media": round(media, 4),
            "erro_padrao": round(math.sqrt(variancia), 4),
            "ic": [round(lo, 4), round(hi, 4)],
            "nivel": nivel, "n_bootstrap": n_boot, "seed": seed}

def _p_sinal_exato(vitorias_a, vitorias_b):
    """p bicaudal do teste de sinal nos casos decisivos (binomial exata).

    Guarda contra o bootstrap degenerado: 5 a 0 dá IC fechado em 1,
    mas p = 0,0625, ainda não significativo a 5%.
    """
    n = vitorias_a + vitorias_b
    if n == 0:
        return None
    k = min(vitorias_a, vitorias_b)
    cauda = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return round(min(1.0, 2 * cauda), 4)

def incerteza_vitorias(detalhes, sistemas, seed=42, n_boot=10000):
    """Incerteza da diferença entre os dois sistemas, caso a caso."""
    a, b = sistemas[0], sistemas[1]
    pontos = [1 if d["winner_system"] == a else -1 if d["winner_system"] == b else 0
              for d in detalhes]
    boot = intervalo_bootstrap(pontos, seed=seed, n_boot=n_boot)
    va = sum(1 for p in pontos if p == 1)
    vb = sum(1 for p in pontos if p == -1)
    p_sinal = _p_sinal_exato(va, vb)
    ic = boot["ic"]
    significativo = bool(ic and (ic[0] > 0 or ic[1] < 0)
                         and p_sinal is not None and p_sinal < 0.05)
    if not detalhes:
        leitura = "nenhum caso julgado; nada a concluir"
    elif significativo:
        lider = a if va > vb else b
        leitura = (f"diferença significativa a 95%: {lider} lidera neste conjunto "
                   f"({va} a {vb}, {len(detalhes) - va - vb} empate(s))")
    else:
        leitura = (f"diferença NÃO significativa neste n ({va} a {vb} em "
                   f"{len(detalhes)} caso(s) julgado(s)): o intervalo inclui zero "
                   "ou o teste de sinal não passa de 5%; não trate o placar "
                   "como vitória comprovada, julgue mais casos")
    return {
        "metrica": "diferenca_media_por_caso (1 = vitória do primeiro sistema, "
                   "-1 = do segundo, 0 = empate)",
        "sistema_a": a, "sistema_b": b,
        "vitorias_a": va, "vitorias_b": vb,
        "empates": len(detalhes) - va - vb,
        "diferenca_media": boot["media"],
        "erro_padrao": boot["erro_padrao"],
        "ic95": ic,
        "p_sinal_exato": p_sinal,
        "significativo_95": significativo,
        "bootstrap": {"n_reamostragens": n_boot, "seed": seed},
        "leitura": leitura,
    }

def apurar_julgamentos(chave, julgamentos, evaluator="human", seed=42, n_boot=10000):
    """Desbloqueia julgamentos cegos e registra explicitamente o tipo de avaliador."""
    vitorias = collections.Counter()
    empates = 0
    detalhes = []
    for cid, mapa in sorted(chave["pairs"].items()):
        j = julgamentos.get(cid)
        if not j:
            continue
        w = str(j.get("winner", "")).strip().lower()
        if w in ("1", "2"):
            vencedor = mapa[w]
            vitorias[vencedor] += 1
        elif w == "tie":
            vencedor = "tie"
            empates += 1
        else:
            raise ValueError(f"winner inválido em {cid}: {w!r}")
        detalhes.append({"case_id": cid, "winner_system": vencedor, "notes": j.get("notes", "")})
    aviso = (
        "Avaliador LLM possui viés conhecido (preferência por tom polido/próprio estilo); "
        "julgamento humano cego segue pendente para validação subjetiva definitiva."
        if evaluator != "human"
        else "Avaliação cega humana registrada."
    )
    return {
        "evaluator": evaluator,
        "caveat": aviso,
        "systems": chave["systems"],
        "wins": {s: vitorias[s] for s in chave["systems"]},
        "ties": empates,
        "total_judged": len(detalhes),
        "incerteza": incerteza_vitorias(detalhes, chave["systems"],
                                        seed=seed, n_boot=n_boot),
        "details": detalhes,
    }

def main():
    ap = argparse.ArgumentParser(description="Benchmark científico reproduzível da SuperWriting.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_list = sub.add_parser("list", help="lista os casos de benchmark")
    p_list.add_argument("--split", choices=("dev", "held_out"))

    p_prep = sub.add_parser("prepare", help="gera pares cegos A/B e chave separada")
    p_prep.add_argument("--outputs", required=True)
    p_prep.add_argument("--systems", nargs=2, required=True)
    p_prep.add_argument("--split", choices=("dev", "held_out"))
    p_prep.add_argument("--seed", type=int, default=42)
    p_prep.add_argument("--out", required=True)

    p_met = sub.add_parser("metrics", help="calcula métricas objetivas e diff determinístico")
    p_met.add_argument("--outputs", required=True)
    p_met.add_argument("--systems", nargs="+", required=True)
    p_met.add_argument("--split", choices=("dev", "held_out"))
    p_met.add_argument("--json", action="store_true")
    p_met.add_argument("--tokens-json",
                       help="JSON {caso: tokens} ou {sistema: {caso: tokens}} "
                            "com tokens carregados por caso (ver tokens-rota)")

    p_sc = sub.add_parser("score", help="desbloqueia julgamentos cegos")
    p_sc.add_argument("--key", required=True)
    p_sc.add_argument("--judgments", required=True)
    p_sc.add_argument("--evaluator", choices=("human", "llm-judge"), default="human")
    p_sc.add_argument("--seed", type=int, default=42,
                      help="semente do bootstrap (fixa por padrão, reproduzível)")
    p_sc.add_argument("--bootstrap", type=int, default=10000,
                      help="número de reamostragens do bootstrap")
    p_sc.add_argument("--json", action="store_true")

    p_rota = sub.add_parser("tokens-rota",
                            help="tokens estimados carregados por uma rota")
    p_rota.add_argument("entradas", nargs="+")
    p_rota.add_argument("--condicao", action="append", default=[])
    p_rota.add_argument("--skill-dir",
                        help="pasta da skill (padrão: esta skill)")

    p_gate = sub.add_parser("tokens-gate",
                            help="portão de regressão de tokens para CI")
    p_gate.add_argument("--antes", required=True,
                        help="JSON {chave: {tokens, aprovados, casos}}")
    p_gate.add_argument("--depois", required=True)
    p_gate.add_argument("--limiar-pct", type=float, default=10.0,
                        help="crescimento tolerado sem ganho (padrão 10%%)")
    p_gate.add_argument("--json", action="store_true")

    a = ap.parse_args()
    if a.cmd == "list":
        casos = carregar_casos(a.split)
        for c in casos:
            print(f"{c['id']} [{c['split']}] ({c['lang']}, {c['genre']}, {c['mode']})")
        print(f"Total: {len(casos)} casos")
        return 0

    if a.cmd == "prepare":
        casos = carregar_casos(a.split)
        res = preparar_pares_cegos(casos, a.outputs, a.systems[0], a.systems[1], a.out, seed=a.seed)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if a.cmd == "metrics":
        casos = carregar_casos(a.split)
        tokens = (json.loads(pathlib.Path(a.tokens_json).read_text(encoding="utf-8"))
                  if a.tokens_json else None)
        res = avaliar_metricas(casos, a.outputs, a.systems, tokens_por_caso=tokens)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            for s, d in res.items():
                m = d["medias"]
                print(
                    f"{s}: n={d['casos_avaliados']} lint={d['lint_alertas_totais']} "
                    f"cv={m.get('cv_frases', 0)} mattr50={m.get('mattr_50', 0)} "
                    f"anc={m.get('taxa_ancoragem', 0)} num_perd={d['numeros_perdidos_total']} "
                    f"nomes_novos={d['nomes_proprios_novos_total']} "
                    f"aprovados={d['casos_aprovados']} "
                    f"tokens_carregados={d['tokens_carregados_total_est']} "
                    f"tokens/caso_aprovado={d['tokens_por_caso_aprovado']}"
                )
        return 0

    if a.cmd == "score":
        chave = json.loads(pathlib.Path(a.key).read_text(encoding="utf-8"))
        julg = json.loads(pathlib.Path(a.judgments).read_text(encoding="utf-8"))
        res = apurar_julgamentos(chave, julg, evaluator=a.evaluator,
                                 seed=a.seed, n_boot=a.bootstrap)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"Avaliador: {res['evaluator']} | Total: {res['total_judged']} | Empates: {res['ties']}")
            for s, v in res["wins"].items():
                print(f" - {s}: {v} vitória(s)")
            inc = res["incerteza"]
            if inc["ic95"] is not None:
                print(f"Diferença média por caso ({inc['sistema_a']} menos {inc['sistema_b']}): "
                      f"{inc['diferenca_media']} (erro-padrão {inc['erro_padrao']}, "
                      f"IC95% bootstrap [{inc['ic95'][0]}, {inc['ic95'][1]}], "
                      f"p do teste de sinal {inc['p_sinal_exato']})")
            print(f"Leitura: {inc['leitura']}")
            print(f"Aviso: {res['caveat']}")
        return 0

    if a.cmd == "tokens-rota":
        try:
            res = tokens_carregados_rota(a.entradas, a.condicao,
                                         skill_dir=a.skill_dir)
        except (OSError, ValueError, KeyError) as e:
            print(f"erro: rota não medida ({e})", file=sys.stderr)
            return 2
        print(json.dumps(res, ensure_ascii=False))
        return 0

    if a.cmd == "tokens-gate":
        antes = json.loads(pathlib.Path(a.antes).read_text(encoding="utf-8"))
        depois = json.loads(pathlib.Path(a.depois).read_text(encoding="utf-8"))
        res = portao_regressao_tokens(antes, depois, limiar_pct=a.limiar_pct)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            for chave, d in res["detalhes"].items():
                marca = "REPROVA" if d["reprovou"] else "ok"
                print(f"{marca} {chave}: {d['tokens_antes']} -> "
                      f"{d['tokens_depois']} tokens ({d['crescimento_pct']:+}%), "
                      f"ganho de aprovação {d['ganho_aprovacao']}, "
                      f"tokens/caso aprovado "
                      f"{d['tokens_por_caso_aprovado_antes']} -> "
                      f"{d['tokens_por_caso_aprovado_depois']}")
            print("portão aprovado" if res["aprovado"] else
                  f"portão REPROVADO: {', '.join(res['violacoes'])} engordou "
                  f"além de {res['limiar_pct']}% sem ganho de aprovação")
        return 0 if res["aprovado"] else 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
