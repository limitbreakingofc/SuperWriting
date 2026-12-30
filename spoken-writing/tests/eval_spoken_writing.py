#!/usr/bin/env python3
"""Eval determinístico da spoken-writing: com skill contra sem skill.

Não chama modelo nem gera áudio. Recebe saídas já geradas em JSON
{caso: texto} e pontua só o que código decide: travado na forma
preservado, sinal restante, achados do verificador e texto já falável
devolvido igual.

Uso:
  python3 eval_spoken_writing.py --sem-skill base.json --com-skill skill.json
  python3 eval_spoken_writing.py --disparo respostas.json
"""
import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "scripts"))
from verificar_falado import verificar  # noqa: E402


def pontuar_casos(saidas):
    casos = json.loads(
        (AQUI / "eval_cases.json").read_text(encoding="utf-8"))["casos"]
    if not isinstance(saidas, dict):
        raise ValueError("esperado objeto JSON {caso: texto}")
    linhas = []
    for caso in casos:
        texto = saidas.get(caso["id"])
        if not isinstance(texto, str) or not texto.strip():
            linhas.append({"caso": caso["id"], "medido": False,
                           "motivo": "saída ausente, vazia ou inválida"})
            continue
        faltando = [t for t in caso["travados_forma"]
                    if t not in texto]
        sinais = [s for s in caso["sinais"] if s.lower() in texto.lower()]
        erros = [a["tipo"] for a in verificar(texto, sem_tela=caso.get("sem_tela", True))
                 if a["severidade"] == "erro"]
        linhas.append({
            "caso": caso["id"], "medido": True,
            "preservou_travado_na_forma": not faltando,
            "faltando": faltando, "sinais_restantes": sinais,
            "erros_verificador": erros,
            "limpo_igual": (texto.strip() == caso["fonte"].strip())
            if caso.get("limpo") else None,
        })
    return linhas


def resumo(linhas):
    medidos = [l for l in linhas if l["medido"]]
    if not medidos:
        return {"medidos": 0, "nao_medidos": len(linhas)}
    return {
        "medidos": len(medidos), "nao_medidos": len(linhas) - len(medidos),
        "preservou_travado_na_forma":
            sum(l["preservou_travado_na_forma"] for l in medidos),
        "sem_sinal_restante":
            sum(not l["sinais_restantes"] for l in medidos),
        "sem_erro_verificador":
            sum(not l["erros_verificador"] for l in medidos),
        "limpos_iguais": sum(1 for l in medidos if l["limpo_igual"]),
        "limpos_total": sum(1 for l in medidos if l["limpo_igual"] is not None),
    }


def pontuar_disparo(respostas):
    dados = json.loads(
        (AQUI / "triggers.json").read_text(encoding="utf-8"))
    resultado = {}
    for grupo in ("dev", "held_out"):
        acertos = total = 0
        erros = []
        for item in dados[grupo]:
            consulta = item["consulta"]
            if consulta not in respostas:
                continue
            total += 1
            escolha = respostas[consulta]
            if escolha == item["esperado"]:
                acertos += 1
            else:
                erros.append({
                    "consulta": consulta,
                    "esperado": item["esperado"],
                    "escolha": escolha,
                })
        resultado[grupo] = {"acertos": acertos, "total": total, "erros": erros}
    return resultado


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sem-skill")
    p.add_argument("--com-skill")
    p.add_argument("--disparo")
    args = p.parse_args(argv)

    saida = {}
    for rotulo, caminho in (("sem_skill", args.sem_skill),
                            ("com_skill", args.com_skill)):
        if caminho:
            try:
                saidas = json.loads(Path(caminho).read_text(encoding="utf-8"))
                linhas = pontuar_casos(saidas)
            except (OSError, ValueError) as erro:
                p.error(str(erro))
            saida[rotulo] = {"resumo": resumo(linhas), "casos": linhas}
    if args.disparo:
        try:
            respostas = json.loads(Path(args.disparo).read_text(encoding="utf-8"))
        except (OSError, ValueError) as erro:
            p.error(str(erro))
        if not isinstance(respostas, dict) or not all(
            isinstance(v, str) and v.strip() for v in respostas.values()
        ):
            p.error("esperado objeto JSON {consulta: skill_escolhida}")
        saida["disparo"] = pontuar_disparo(respostas)
    if not saida:
        p.error("informe --sem-skill/--com-skill ou --disparo; "
                "sem saída gerada, nada é medido")
    print(json.dumps(saida, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
