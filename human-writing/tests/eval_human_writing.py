#!/usr/bin/env python3
"""Eval determinístico da human-writing: com skill contra sem skill.

Não chama modelo. Recebe saídas já geradas em JSON {caso: texto} e pontua só
o que código decide: item travado na forma preservado (verificador), número
novo, sinal de superfície restante e texto limpo devolvido igual.
Naturalidade, voz e ritmo continuam julgamento humano ou de juiz calibrado.

Uso:
  python3 eval_human_writing.py --sem-skill base.json --com-skill skill.json
  python3 eval_human_writing.py --disparo respostas.json

--disparo recebe {consulta: skill_escolhida} e pontua contra triggers.json,
separando dev e held_out. Sem arquivo de saída, nada é medido.
"""
import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "scripts"))
from verificar_travados import comparar  # noqa: E402


def pontuar_casos(saidas):
    casos = json.loads((AQUI / "eval_cases.json").read_text(encoding="utf-8"))["casos"]
    if not isinstance(saidas, dict):
        raise ValueError("esperado objeto JSON {caso: texto}")
    linhas = []
    for caso in casos:
        texto = saidas.get(caso["id"])
        if not isinstance(texto, str) or not texto.strip():
            linhas.append({"caso": caso["id"], "medido": False,
                           "motivo": "saída ausente, vazia ou inválida"})
            continue
        divergencias = comparar(caso["fonte"], texto)
        sinais = [s for s in caso["sinais"] if s.lower() in texto.lower()]
        linhas.append({
            "caso": caso["id"], "medido": True,
            "preservou_travado_na_forma": not divergencias,
            "divergencias": divergencias,
            "sinais_restantes": sinais,
            "limpo_igual": (texto.strip() == caso["fonte"].strip()) if caso.get("limpo") else None,
        })
    return linhas


def resumo(linhas):
    medidos = [l for l in linhas if l["medido"]]
    if not medidos:
        return {"medidos": 0, "nao_medidos": len(linhas)}
    return {
        "medidos": len(medidos), "nao_medidos": len(linhas) - len(medidos),
        "preservou": sum(l["preservou_travado_na_forma"] for l in medidos),
        "sinais_restantes_total": sum(len(l["sinais_restantes"]) for l in medidos),
        "limpos_iguais": sum(1 for l in medidos if l["limpo_igual"]),
        "limpos_total": sum(1 for l in medidos if l["limpo_igual"] is not None),
    }


def pontuar_disparo(respostas):
    dados = json.loads((AQUI / "triggers.json").read_text(encoding="utf-8"))
    saida = {}
    for parte in ("dev", "held_out"):
        acertos = total = 0
        erros = []
        for esperado, consultas in (("human-writing", dados[parte]["dispara"]),
                                    ("outra", dados[parte]["nao_dispara"])):
            for consulta in consultas:
                if consulta not in respostas:
                    continue
                total += 1
                escolha = respostas[consulta]
                certo = (escolha == "human-writing") if esperado == "human-writing" \
                    else (escolha != "human-writing")
                acertos += certo
                if not certo:
                    erros.append({"consulta": consulta, "escolha": escolha})
        saida[parte] = {"acertos": acertos, "total": total, "erros": erros}
    return saida


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--sem-skill", help="JSON {caso: texto} gerado sem a skill")
    p.add_argument("--com-skill", help="JSON {caso: texto} gerado com a skill")
    p.add_argument("--disparo", help="JSON {consulta: skill_escolhida}")
    args = p.parse_args(argv)
    if not (args.sem_skill or args.com_skill or args.disparo):
        p.error("informe --sem-skill, --com-skill ou --disparo; sem saída de modelo, nada é medido")
    resultado = {}
    for nome, caminho in (("sem_skill", args.sem_skill), ("com_skill", args.com_skill)):
        if caminho:
            try:
                saidas = json.loads(Path(caminho).read_text(encoding="utf-8"))
                linhas = pontuar_casos(saidas)
            except (OSError, ValueError) as erro:
                p.error(str(erro))
            resultado[nome] = {"resumo": resumo(linhas), "casos": linhas}
    if args.disparo:
        try:
            respostas = json.loads(Path(args.disparo).read_text(encoding="utf-8"))
        except (OSError, ValueError) as erro:
            p.error(str(erro))
        if not isinstance(respostas, dict) or not all(
            isinstance(v, str) and v.strip() for v in respostas.values()
        ):
            p.error("esperado objeto JSON {consulta: skill_escolhida}")
        resultado["disparo"] = pontuar_disparo(respostas)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
