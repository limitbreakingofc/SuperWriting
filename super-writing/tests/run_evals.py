#!/usr/bin/env python3
"""Execução real dos evals: triggers e pareada com/sem skill, contra modelo.

Sem modelo configurado, nada é executado e nenhum resultado é fingido:
--dry-run valida o plano e sai 0; sem --dry-run e sem comando, sai 2.

O modelo é um comando qualquer do usuário (CLI de agente, script
próprio, modelo local), chamado por subprocess sem shell e sem chave
embutida aqui. Contrato: o prompt vai pela entrada padrão e a resposta
sai pela saída padrão, como texto puro ou como um objeto JSON com
algum destes campos: response/text/output (a resposta), skill ou
skills (skill escolhida, nos triggers), tokens ou usage com
input_tokens/output_tokens/total_tokens (ou prompt_tokens e
completion_tokens) e duration_s. Token e duração reportados são
capturados; quando o comando não reporta, o campo fica null e o
resumo declara a cobertura, sem estimar por fora. A duração de parede
medida aqui vai sempre em wall_s.

Modos:
  triggers  cada caso de triggers.json, com repetições. Por padrão o
            prompt apresenta nome e description das seis skills e pede
            a escolha em JSON: mede a description (discovery), não o
            roteador interno de uma plataforma específica. Com
            --raw-triggers o pedido vai puro, para comando de agente
            que já carrega as skills de verdade e reporta a escolha.
            Divisão dev/held-out 60/40 com semente, estratificada por
            expected_skill: ajuste a description olhando dev e decida
            pelo held-out, sem treinar no conjunto retido.
  paired    casos de benchmark_cases.json gerados duas vezes, com o
            núcleo da skill e sem skill, saídas salvas em
            <out-dir>/com-skill/<caso>.txt e <out-dir>/sem-skill/,
            prontas para benchmark.py prepare/metrics. O split aqui é
            o já selado do benchmark (dev/held_out), não um novo
            sorteio: held_out reservado não se re-sorteia.

Uso:
  run_evals.py --dry-run [--mode triggers|paired|both]
  run_evals.py --model-cmd 'meu-comando --flag' [--reps 3] [--seed 42]
               [--split dev|held_out|all] [--out resultados.json]
               [--out-dir saidas] [--timeout 180] [--min-accuracy 0.8]
O comando também pode vir da variável SUPERWRITING_MODEL_CMD.

Tokens carregados por rota/caso: cada registro traz
tokens_carregados_est (estimativa chars/3.8, igual ao route.py) do
material da skill efetivamente injetado no prompt — descrições nos
triggers, núcleo na condição com-skill, zero sem skill ou com
--raw-triggers (aí quem carrega é o host, fora desta medição). O
resumo agrega por rota e calcula tokens_por_caso_aprovado =
total/aprovados (null sem aprovados; na pareada, aprovação só existe
depois do julgamento cego, então fica null declarado, nunca proxy
disfarçado). Isso é distinto dos tokens reportados pelo comando,
que continuam null quando ele não reporta.
"""
import argparse, collections, json, os, pathlib, random, re, shlex
import subprocess, sys, time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import benchmark as _benchmark

estimar_tokens = _benchmark.estimar_tokens
tokens_por_caso_aprovado = _benchmark.tokens_por_caso_aprovado
portao_regressao_tokens = _benchmark.portao_regressao_tokens

HERE = pathlib.Path(__file__).resolve().parent
SKILL_DIR = HERE.parent
SKILLS_DIR = SKILL_DIR.parent
TRIGGERS_PATH = HERE / "triggers.json"
BENCHMARK_PATH = HERE / "benchmark_cases.json"
sys.path.insert(0, str(SKILL_DIR / "scripts"))
from ci_check import TODAS_IRMAS

ESCOLHAS = (*TODAS_IRMAS, "none")

def carregar_triggers(path=TRIGGERS_PATH):
    dados = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    casos = dados["cases"]
    ids = [c["id"] for c in casos]
    if len(ids) != len(set(ids)):
        raise ValueError("triggers.json com id duplicado")
    for c in casos:
        if c.get("expected_skill") not in ESCOLHAS:
            raise ValueError(f"{c['id']}: expected_skill inválido {c.get('expected_skill')!r}")
        if c["expected_skill"] == "none" and not c.get("expected_owner"):
            raise ValueError(f"{c['id']}: caso negativo sem expected_owner")
        if not c.get("prompt"):
            raise ValueError(f"{c['id']}: prompt vazio")
    return casos

def carregar_benchmark(path=BENCHMARK_PATH):
    casos = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))["cases"]
    for caso in casos:
        rota = caso.get("skills")
        if not isinstance(rota, list) or not rota or any(n not in TODAS_IRMAS for n in rota):
            raise ValueError(f"{caso['id']}: rota inválida")
    return casos

def dividir_dev_heldout(casos, seed=42, fracao_dev=0.6):
    """Divisão 60/40 estratificada por expected_skill, com semente fixa.

    Cada grupo embaralha com a mesma semente derivada do grupo, então
    acrescentar caso num grupo não muda a divisão dos outros.
    """
    grupos = collections.defaultdict(list)
    for c in casos:
        grupos[c["expected_skill"]].append(c)
    # Cota de dev por grupo pelo maior resto, mirando fracao_dev do
    # total sem esvaziar grupo com 2+.
    alvo = round(len(casos) * fracao_dev)
    cotas, restos = {}, []
    for esperado, grupo in grupos.items():
        exata = len(grupo) * fracao_dev
        cotas[esperado] = int(exata)
        restos.append((exata - int(exata), len(grupo), esperado))
    for _, _, esperado in sorted(restos, reverse=True):
        if sum(cotas.values()) >= alvo:
            break
        if cotas[esperado] < len(grupos[esperado]):
            cotas[esperado] += 1
    dev, held = [], []
    for esperado in sorted(grupos):
        grupo = sorted(grupos[esperado], key=lambda c: c["id"])
        random.Random(f"{seed}:{esperado}").shuffle(grupo)
        corte = cotas[esperado]
        if len(grupo) > 1:
            corte = max(1, min(corte, len(grupo) - 1))
        dev.extend(grupo[:corte])
        held.extend(grupo[corte:])
    chave = lambda c: c["id"]
    return sorted(dev, key=chave), sorted(held, key=chave)

def _frontmatter(pasta):
    texto = (pathlib.Path(pasta) / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", texto, re.S)
    campos = {}
    if m:
        for linha in m.group(1).splitlines():
            if re.match(r"^[a-zA-Z0-9_-]+:", linha):
                k, _, v = linha.partition(":")
                campos[k.strip()] = v.strip().strip('"').strip("'")
    corpo = texto[m.end():] if m else texto
    return campos, corpo

def descricoes_carregadas():
    """Linhas nome+description das seis skills: o material carregado
    no prompt de trigger e a base da estimativa de tokens dele."""
    linhas = []
    for nome in TODAS_IRMAS:
        pasta = SKILLS_DIR / nome
        if (pasta / "SKILL.md").exists():
            fm, _ = _frontmatter(pasta)
            linhas.append(f"- {fm.get('name', nome)}: {fm.get('description', '')}")
    return linhas

def prompt_trigger(caso, raw=False):
    if raw:
        return caso["prompt"]
    linhas = ["Para o pedido do usuário, diga qual skill deve ser ativada "
              "como principal responsável pela entrega final. Responda "
              "com um nome da lista ou none se nenhuma se aplicar.",
              'Responda só com JSON: {"skill": "<escolha>"}', ""]
    linhas += descricoes_carregadas()
    linhas += ["", f"Pedido: {caso['prompt']}"]
    return "\n".join(linhas)

def prompt_pareado(caso, com_skill, nucleo=""):
    tarefa = caso["prompt"]
    if caso.get("source_text"):
        tarefa += f"\n\nMaterial-base:\n{caso['source_text']}"
    if com_skill and nucleo:
        return ("Siga as instruções da skill abaixo para cumprir o pedido.\n\n"
                f"<skill>\n{nucleo.strip()}\n</skill>\n\nPedido: {tarefa}")
    return tarefa

def interpretar_saida(stdout):
    """(resposta, skill_escolhida, tokens, duracao_reportada)."""
    texto = (stdout or "").strip()
    dados = None
    try:
        candidato = json.loads(texto)
        if isinstance(candidato, dict):
            dados = candidato
    except (ValueError, TypeError):
        dados = None
    if dados is None:
        # JSON pode vir na última linha, depois de texto livre.
        for linha in reversed(texto.splitlines()):
            try:
                candidato = json.loads(linha.strip())
            except (ValueError, TypeError):
                continue
            if isinstance(candidato, dict) and any(
                    k in candidato for k in ("skill", "skills", "response",
                                             "text", "output", "usage", "tokens")):
                dados = candidato
                break
    if dados is None:
        return texto, None, None, None
    resposta = ""
    for k in ("response", "text", "output", "result"):
        if isinstance(dados.get(k), str):
            resposta = dados[k]
            break
    if not resposta:
        resposta = texto
    escolha = dados.get("skill")
    if escolha is None and isinstance(dados.get("skills"), list):
        # No modo raw, a primeira skill declarada é a principal.
        escolha = dados["skills"][0] if dados["skills"] else "none"
    if isinstance(escolha, str):
        escolha = escolha.strip().lower()
        if escolha not in ESCOLHAS:
            escolha = None
    else:
        escolha = None
    tokens = None
    uso = dados.get("usage") if isinstance(dados.get("usage"), dict) else {}
    total = dados.get("tokens", dados.get("total_tokens", uso.get("total_tokens")))
    entrada = uso.get("input_tokens", uso.get("prompt_tokens"))
    saida = uso.get("output_tokens", uso.get("completion_tokens"))
    if isinstance(total, (int, float)):
        tokens = {"total": int(total)}
    if isinstance(entrada, (int, float)) or isinstance(saida, (int, float)):
        tokens = tokens or {}
        if isinstance(entrada, (int, float)):
            tokens["input"] = int(entrada)
        if isinstance(saida, (int, float)):
            tokens["output"] = int(saida)
        tokens.setdefault("total", tokens.get("input", 0) + tokens.get("output", 0))
    duracao = dados.get("duration_s", dados.get("elapsed_s"))
    duracao = float(duracao) if isinstance(duracao, (int, float)) else None
    return resposta, escolha, tokens, duracao

def chamar_modelo(comando, prompt, timeout=180):
    """Uma chamada ao comando do usuário; nunca inventa resposta."""
    inicio = time.monotonic()
    try:
        proc = subprocess.run(shlex.split(comando), input=prompt,
                              capture_output=True, text=True, timeout=timeout)
        wall = round(time.monotonic() - inicio, 3)
        resposta, escolha, tokens, duracao = interpretar_saida(proc.stdout)
        return {"returncode": proc.returncode, "response": resposta,
                "skill": escolha, "tokens": tokens,
                "duration_s": duracao, "wall_s": wall,
                "stderr": proc.stderr.strip()[-500:] if proc.returncode else ""}
    except subprocess.TimeoutExpired:
        return {"returncode": None, "response": "", "skill": None,
                "tokens": None, "duration_s": None,
                "wall_s": round(time.monotonic() - inicio, 3),
                "stderr": f"timeout de {timeout}s"}
    except OSError as e:
        return {"returncode": None, "response": "", "skill": None,
                "tokens": None, "duration_s": None,
                "wall_s": round(time.monotonic() - inicio, 3),
                "stderr": f"comando não executou: {e}"}

def plano(args):
    """O que seria executado, sem chamar modelo nenhum."""
    itens = {"mode": args.mode, "reps": args.reps, "seed": args.seed,
             "split": args.split, "model_cmd_configurado": bool(args.model_cmd)}
    if args.mode in ("triggers", "both"):
        casos = carregar_triggers()
        dev, held = dividir_dev_heldout(casos, seed=args.seed)
        escolhidos = {"dev": dev, "held_out": held, "all": casos}[args.split]
        itens["triggers"] = {
            "total_casos": len(casos), "dev": len(dev), "held_out": len(held),
            "casos_na_execucao": len(escolhidos),
            "chamadas": len(escolhidos) * args.reps,
            "negativos_com_dono": sum(1 for c in casos
                                      if c["expected_skill"] == "none"
                                      and c.get("expected_owner")),
        }
    if args.mode in ("paired", "both"):
        casos = carregar_benchmark()
        escolhidos = [c for c in casos
                      if args.split == "all" or c["split"] == args.split]
        itens["paired"] = {
            "total_casos": len(casos), "casos_na_execucao": len(escolhidos),
            "condicoes": ["com-skill", "sem-skill"],
            "chamadas": len(escolhidos) * 2 * args.reps,
            "split_origem": "benchmark_cases.json (dev/held_out já selado)",
        }
    itens["chamadas_totais"] = sum(itens[m]["chamadas"]
                                   for m in ("triggers", "paired") if m in itens)
    return itens

def executar_triggers(args):
    casos = carregar_triggers()
    dev, held = dividir_dev_heldout(casos, seed=args.seed)
    conjunto = {c["id"]: "dev" for c in dev}
    conjunto.update({c["id"]: "held_out" for c in held})
    escolhidos = {"dev": dev, "held_out": held, "all": casos}[args.split]
    registros = []
    carregados = (0 if args.raw_triggers else
                  estimar_tokens("\n".join(descricoes_carregadas())))
    for caso in escolhidos:
        for rep in range(1, args.reps + 1):
            r = chamar_modelo(args.model_cmd,
                              prompt_trigger(caso, raw=args.raw_triggers),
                              timeout=args.timeout)
            registros.append({
                "case_id": caso["id"], "split": conjunto[caso["id"]],
                "rep": rep, "expected_skill": caso["expected_skill"],
                "expected_owner": caso.get("expected_owner"),
                "got_skill": r["skill"],
                "correct": r["returncode"] == 0 and r["skill"] == caso["expected_skill"],
                "rota": "triggers:raw" if args.raw_triggers else "triggers:descriptions",
                "tokens_carregados_est": carregados,
                "tokens": r["tokens"], "duration_s": r["duration_s"],
                "wall_s": r["wall_s"], "returncode": r["returncode"],
                "stderr": r["stderr"],
                "response_excerpt": r["response"][:300],
            })
    return registros

def executar_pareado(args):
    casos = [c for c in carregar_benchmark()
             if args.split == "all" or c["split"] == args.split]
    nucleos = {nome: _frontmatter(SKILLS_DIR / nome)[1].strip()
               for nome in {n for c in casos for n in c["skills"]}}
    out_dir = pathlib.Path(args.out_dir)
    registros = []
    for caso in casos:
        nucleo = "\n\n".join(nucleos[n] for n in caso["skills"])
        tokens_nucleo = estimar_tokens(nucleo)
        for condicao, com_skill in (("com-skill", True), ("sem-skill", False)):
            for rep in range(1, args.reps + 1):
                r = chamar_modelo(args.model_cmd,
                                  prompt_pareado(caso, com_skill, nucleo),
                                  timeout=args.timeout)
                pasta = out_dir / condicao
                pasta.mkdir(parents=True, exist_ok=True)
                nome = f"{caso['id']}.txt" if rep == 1 else f"{caso['id']}.rep{rep}.txt"
                destino = pasta / nome
                salva = r["returncode"] == 0 and bool(r["response"].strip())
                if salva:
                    destino.write_text(r["response"].strip() + "\n", encoding="utf-8")
                registros.append({
                    "case_id": caso["id"], "split": caso["split"],
                    "condition": condicao, "rep": rep,
                    "rota": f"paired:{condicao}",
                    "tokens_carregados_est": tokens_nucleo if com_skill else 0,
                    "output_file": str(destino) if salva else None,
                    "skills": caso["skills"] if com_skill else [],
                    "tokens": r["tokens"], "duration_s": r["duration_s"],
                    "wall_s": r["wall_s"], "returncode": r["returncode"],
                    "stderr": r["stderr"],
                })
    return registros

def resumir(registros_triggers, registros_pareado):
    resumo = {}
    if registros_triggers:
        por_split = {}
        for split in ("dev", "held_out"):
            do_split = [r for r in registros_triggers if r["split"] == split]
            if do_split:
                por_split[split] = {
                    "chamadas": len(do_split),
                    "acertos": sum(1 for r in do_split if r["correct"]),
                    "accuracy": round(sum(1 for r in do_split if r["correct"])
                                      / len(do_split), 4),
                }
        resumo["triggers"] = {
            "chamadas": len(registros_triggers),
            "acertos": sum(1 for r in registros_triggers if r["correct"]),
            "accuracy": round(sum(1 for r in registros_triggers if r["correct"])
                              / len(registros_triggers), 4),
            "por_split": por_split,
            "sem_escolha_legivel": sum(1 for r in registros_triggers
                                       if r["got_skill"] is None),
        }
    if registros_pareado:
        resumo["paired"] = {
            "chamadas": len(registros_pareado),
            "saidas_salvas": sum(1 for r in registros_pareado if r["output_file"]),
            "falhas": sum(1 for r in registros_pareado if not r["output_file"]),
        }
    todos = registros_triggers + registros_pareado
    com_tokens = [r for r in todos if r["tokens"]]
    resumo["tokens"] = {
        "chamadas_com_tokens_reportados": len(com_tokens),
        "chamadas_totais": len(todos),
        "total_reportado": sum(r["tokens"].get("total", 0) for r in com_tokens)
                           if com_tokens else None,
        "nota": "token só entra se o comando reportar; null não é zero",
    }
    por_rota = {}
    for r in todos:
        rota = r.get("rota", "sem-rota")
        agg = por_rota.setdefault(rota, {"chamadas": 0,
                                         "tokens_carregados_total_est": 0,
                                         "aprovados": None})
        agg["chamadas"] += 1
        agg["tokens_carregados_total_est"] += r.get("tokens_carregados_est") or 0
        if "correct" in r:
            agg["aprovados"] = (agg["aprovados"] or 0) + (1 if r["correct"] else 0)
    for agg in por_rota.values():
        agg["tokens_por_caso_aprovado"] = tokens_por_caso_aprovado(
            agg["tokens_carregados_total_est"], agg["aprovados"])
    resumo["tokens_carregados"] = {
        "por_rota": por_rota,
        "total_est": sum(a["tokens_carregados_total_est"]
                         for a in por_rota.values()),
        "estimativa": "chars/3.8 do material da skill injetado no prompt",
        "nota": "tokens_por_caso_aprovado null sem aprovados conhecidos; "
                "na pareada a aprovação vem do julgamento cego posterior",
    }
    if registros_triggers:
        agg = [a for nome, a in por_rota.items() if nome.startswith("triggers:")]
        resumo["triggers"]["tokens_carregados_total_est"] = sum(
            a["tokens_carregados_total_est"] for a in agg)
        resumo["triggers"]["tokens_por_caso_aprovado"] = tokens_por_caso_aprovado(
            resumo["triggers"]["tokens_carregados_total_est"],
            resumo["triggers"]["acertos"])
    resumo["wall_s_total"] = round(sum(r["wall_s"] for r in todos), 3)
    return resumo

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Executa triggers e/ou pareada com/sem skill contra um "
                    "comando de modelo do usuário. Sem comando, nada roda.")
    ap.add_argument("--mode", choices=("triggers", "paired", "both"),
                    default="both")
    ap.add_argument("--model-cmd", default=os.environ.get("SUPERWRITING_MODEL_CMD"),
                    help="comando que lê o prompt da entrada padrão e responde "
                         "na saída padrão (texto ou JSON); sem shell")
    ap.add_argument("--reps", type=int, default=3,
                    help="repetições por caso (padrão 3: uma só não mede estabilidade)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--split", choices=("dev", "held_out", "all"), default="all")
    ap.add_argument("--raw-triggers", action="store_true",
                    help="manda o pedido puro nos triggers, para agente que já "
                         "carrega as skills e reporta a escolha")
    ap.add_argument("--out", help="arquivo JSON com registros e resumo")
    ap.add_argument("--out-dir", default="saidas-evals",
                    help="pasta das saídas pareadas (com-skill/ e sem-skill/)")
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--min-accuracy", type=float,
                    help="reprova (código 1) se a accuracy de triggers ficar abaixo")
    ap.add_argument("--dry-run", action="store_true",
                    help="valida dados e mostra o plano sem chamar modelo")
    args = ap.parse_args(argv)
    if args.reps < 1:
        ap.error("--reps precisa ser pelo menos 1")
    try:
        p = plano(args)
    except (ValueError, KeyError, OSError) as e:
        print(f"erro: dados de eval inválidos ({e})", file=sys.stderr)
        return 2
    if args.dry_run:
        print(json.dumps({"dry_run": True, "plano": p,
                          "nota": "nenhum modelo foi chamado"},
                         ensure_ascii=False, indent=2))
        return 0
    if not args.model_cmd:
        print("erro: nenhum modelo configurado (--model-cmd ou "
              "SUPERWRITING_MODEL_CMD). Nada foi executado; use --dry-run "
              "para ver o plano.", file=sys.stderr)
        return 2
    reg_triggers = executar_triggers(args) if args.mode in ("triggers", "both") else []
    reg_pareado = executar_pareado(args) if args.mode in ("paired", "both") else []
    resumo = resumir(reg_triggers, reg_pareado)
    resultado = {"plano": p, "resumo": resumo,
                 "triggers": reg_triggers, "paired": reg_pareado}
    if args.out:
        pathlib.Path(args.out).write_text(
            json.dumps(resultado, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    if any(r["returncode"] != 0 or r["got_skill"] is None for r in reg_triggers) or any(
            not r["output_file"] for r in reg_pareado):
        print("erro: avaliação incompleta, confira os registros antes de comparar", file=sys.stderr)
        return 1
    if (args.min_accuracy is not None and "triggers" in resumo
            and resumo["triggers"]["accuracy"] < args.min_accuracy):
        print(f"erro: accuracy {resumo['triggers']['accuracy']} abaixo de "
              f"{args.min_accuracy}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
