#!/usr/bin/env python3
"""Harness de benchmark científico reproduzível (dev vs held_out, pareamento cego e métricas).

Fica estritamente em tests/ — fora do fluxo normal de escrita (zero custo diário de tokens).

Subcomandos:
  list [--split dev|held_out]
  prepare --outputs DIR --systems SYS1 SYS2 [--split held_out] [--seed 42] --out OUTDIR
  metrics --outputs DIR --systems SYS1 [SYS2...] [--split held_out] [--json]
  score --key KEY.json --judgments JUDGMENTS.json [--evaluator human|llm-judge] [--json]

Estrutura esperada em --outputs DIR:
  DIR/<system>/<case_id>.txt
"""
import argparse, collections, json, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent
CASES_PATH = HERE / "benchmark_cases.json"
SCRIPTS_DIR = HERE.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))
import analyze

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

def avaliar_metricas(casos, outputs_dir, systems):
    """Calcula métricas estilométricas, lint e diff determinístico por sistema."""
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
            "por_caso": por_caso,
        }
    return resumo

def apurar_julgamentos(chave, julgamentos, evaluator="human"):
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

    p_sc = sub.add_parser("score", help="desbloqueia julgamentos cegos")
    p_sc.add_argument("--key", required=True)
    p_sc.add_argument("--judgments", required=True)
    p_sc.add_argument("--evaluator", choices=("human", "llm-judge"), default="human")
    p_sc.add_argument("--json", action="store_true")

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
        res = avaliar_metricas(casos, a.outputs, a.systems)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            for s, d in res.items():
                m = d["medias"]
                print(
                    f"{s}: n={d['casos_avaliados']} lint={d['lint_alertas_totais']} "
                    f"cv={m.get('cv_frases', 0)} mattr50={m.get('mattr_50', 0)} "
                    f"anc={m.get('taxa_ancoragem', 0)} num_perd={d['numeros_perdidos_total']} "
                    f"nomes_novos={d['nomes_proprios_novos_total']}"
                )
        return 0

    if a.cmd == "score":
        chave = json.loads(pathlib.Path(a.key).read_text(encoding="utf-8"))
        julg = json.loads(pathlib.Path(a.judgments).read_text(encoding="utf-8"))
        res = apurar_julgamentos(chave, julg, evaluator=a.evaluator)
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"Avaliador: {res['evaluator']} | Total: {res['total_judged']} | Empates: {res['ties']}")
            for s, v in res["wins"].items():
                print(f" - {s}: {v} vitória(s)")
            print(f"Aviso: {res['caveat']}")
        return 0
    return 0

if __name__ == "__main__":
    sys.exit(main())
