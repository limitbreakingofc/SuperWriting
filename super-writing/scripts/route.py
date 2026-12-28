#!/usr/bin/env python3
"""Resolve rotas de módulos da SuperWriting a partir de graph.json.

Uso: route.py ENTRADA [ENTRADA...] [--condicao NOME]... [--compact|--explain|--json]
Sinais simples, sem texto privado: a entrada nomeia a operação e cada
condição marca um fato do pedido (narrado, comparar_formatos...).
Correção pontual é ajuste_local e não abre referência, mesmo que o
material se chame gancho. Manifesto ausente ou inválido: erro claro;
quem escreve usa o índice curto do SKILL.md e sinaliza a falha.
"""
import argparse, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TIPOS = {"requer", "ativa_se", "ver_tambem", "impede", "valida"}

def carregar(caminho=None):
    caminho = pathlib.Path(caminho) if caminho else ROOT / "graph.json"
    return json.loads(caminho.read_text(encoding="utf-8"))

def resolver(grafo, entradas, condicoes=()):
    condicoes = set(condicoes)
    desconhecidas = condicoes - set(grafo.get("condicoes", []))
    if desconhecidas:
        raise ValueError(f"condição desconhecida: {sorted(desconhecidas)}")
    modulos, motivos, bloqueios, verificacoes = [], {}, [], []
    fila = []
    for entrada in entradas:
        if entrada not in grafo["entradas"]:
            raise ValueError(f"entrada desconhecida: {entrada}")
        for m in grafo["entradas"][entrada]:
            fila.append((m, f"entrada {entrada}"))
    ligacoes = grafo.get("ligacoes", [])
    while fila:
        modulo, motivo = fila.pop(0)
        if modulo in motivos:
            continue
        if modulo not in grafo["modulos"]:
            raise ValueError(f"módulo desconhecido: {modulo}")
        motivos[modulo] = motivo
        modulos.append(modulo)
        for lig in ligacoes:
            if lig["origem"] != modulo:
                continue
            tipo, destino = lig["tipo"], lig["destino"]
            cond = lig.get("condicao")
            if tipo == "requer":
                fila.append((destino, f"requerido por {modulo}"))
            elif tipo == "ativa_se" and cond in condicoes:
                fila.append((destino, f"condição {cond} a partir de {modulo}"))
            elif tipo == "impede" and (cond is None or cond in condicoes):
                if destino not in bloqueios:
                    bloqueios.append(destino)
            elif tipo == "valida":
                if destino not in verificacoes:
                    verificacoes.append(destino)
            # ver_tambem é navegação informativa, nunca leitura automática.
    excluidos = {m: "sem condição ativa nem dependência obrigatória"
                 for m in grafo["modulos"] if m not in motivos}
    return {"entradas": list(entradas), "condicoes": sorted(condicoes),
            "modulos": modulos,
            "arquivos": [grafo["modulos"][m]["caminho"] for m in modulos],
            "motivos": motivos, "excluidos": excluidos,
            "bloqueios": bloqueios, "verificacoes": verificacoes}

def compacto(resultado):
    """Saída de produção: arquivos, bloqueios e verificações, sem motivos."""
    linhas = list(resultado["arquivos"]) or ["(só o núcleo)"]
    linhas.append("bloqueios: " + (", ".join(resultado["bloqueios"]) or "nenhum"))
    linhas.append("verificações: " + (", ".join(resultado["verificacoes"]) or "nenhuma"))
    return "\n".join(linhas)

def _regras_modulo(grafo, mid, excluir_destinos=()):
    """Formata ligações diretas (requer, ativa_se agrupadas, impede, valida) de um módulo."""
    extras = []
    conds_por_dest = {}
    ordem_dest = []
    for lig in grafo.get("ligacoes", []):
        if lig["origem"] != mid:
            continue
        tipo, dest = lig["tipo"], lig["destino"]
        if tipo == "requer":
            if dest in excluir_destinos:
                continue
            caminho = grafo["modulos"][dest]["caminho"]
            item = f"requer [{caminho}]({caminho})"
            if item not in extras:
                extras.append(item)
        elif tipo == "ativa_se":
            if dest in excluir_destinos:
                continue
            if dest not in conds_por_dest:
                conds_por_dest[dest] = []
                ordem_dest.append(dest)
            if lig["condicao"] not in conds_por_dest[dest]:
                conds_por_dest[dest].append(lig["condicao"])
        elif tipo == "impede":
            cond = f" se {lig['condicao']}" if lig.get("condicao") else ""
            item = f"bloqueio{cond}: {dest}"
            if item not in extras:
                extras.append(item)
        elif tipo == "valida":
            item = f"verificação: {dest}"
            if item not in extras:
                extras.append(item)
    for dest in ordem_dest:
        caminho = grafo["modulos"][dest]["caminho"]
        cond_txt = " ou ".join(conds_por_dest[dest])
        extras.append(f"se {cond_txt}: [{caminho}]({caminho})")
    return extras

def indice_texto(grafo):
    """Índice fatorado e compacto de rotas para o SKILL.md, gerado do manifesto.

    Cada entrada lista seus módulos diretos, dependências e regras; módulos que
    também expandem ao serem abertos por outra rota aparecem uma única vez em
    'Expansões ao abrir módulo', evitando repetir as mesmas cláusulas em várias
    entradas sem perder o fecho transitivo.
    """
    linhas = [
        "<!-- rotas:inicio (gerado de graph.json; não editar à mão) -->",
        "Rotas (obrigatório primeiro; complemento só com a condição; reaplicar condições pelas expansões ao abrir cada módulo, sem repetir; bloqueio e verificação de módulo aberto valem):",
    ]
    destinos_indiretos = set()
    for lig in grafo.get("ligacoes", []):
        if lig["tipo"] in ("requer", "ativa_se"):
            destinos_indiretos.add(lig["destino"])

    for entrada, mods in grafo["entradas"].items():
        if not mods:
            linhas.append(f"- `{entrada}`: só o núcleo, nenhuma referência.")
            continue
        links = " + ".join(
            f"[{grafo['modulos'][m]['caminho']}]({grafo['modulos'][m]['caminho']})"
            for m in mods
        )
        extras = []
        for m in mods:
            for item in _regras_modulo(grafo, m, excluir_destinos=set(mods)):
                if item not in extras:
                    extras.append(item)
        linhas.append(f"- `{entrada}`: {links}" + ("; " + "; ".join(extras) if extras else "") + ".")

    expansoes = []
    for mid in grafo["modulos"]:
        if mid not in destinos_indiretos:
            continue
        regras = _regras_modulo(grafo, mid)
        if regras:
            expansoes.append(f"- ao abrir `{mid}`: " + "; ".join(regras) + ".")
    if expansoes:
        linhas.append("Expansões ao abrir módulo (reaplicar condições sem repetir):")
        linhas.extend(expansoes)

    linhas.append("<!-- rotas:fim -->")
    return "\n".join(linhas)

def orcamento_rota(resultado, grafo=None, root=None):
    """Mede tokens estimados (chars/3.8) carregados por uma rota vs biblioteca completa."""
    root = pathlib.Path(root) if root else ROOT
    grafo = grafo if grafo is not None else carregar(root / "graph.json")
    def _medir(caminho):
        txt = (root / caminho).read_text(encoding="utf-8")
        return {"arquivo": caminho, "linhas": len(txt.splitlines()),
                "palavras": len(txt.split()), "tokens_est": round(len(txt) / 3.8)}
    nucleo = _medir("SKILL.md")
    carregados = [_medir(c) for c in resultado["arquivos"]]
    total_carregado = nucleo["tokens_est"] + sum(x["tokens_est"] for x in carregados)
    total_bib = nucleo["tokens_est"] + sum(
        _medir(d["caminho"])["tokens_est"] for d in grafo["modulos"].values()
    )
    economia_pct = round((1 - total_carregado / total_bib) * 100, 1) if total_bib else 0.0
    return {
        "nucleo": nucleo,
        "modulos_carregados": carregados,
        "tokens_carregados_est": total_carregado,
        "tokens_biblioteca_est": total_bib,
        "economia_pct": economia_pct,
    }

def main():
    ap = argparse.ArgumentParser(description="Resolve módulos da SuperWriting.")
    ap.add_argument("entradas", nargs="+")
    ap.add_argument("--condicao", action="append", default=[])
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--compact", action="store_true",
                    help="arquivos, bloqueios e verificações, sem motivos nem excluídos")
    ap.add_argument("--budget", action="store_true",
                    help="mostra orçamento estimado de tokens carregados pela rota")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        grafo = carregar()
        resultado = resolver(grafo, a.entradas, a.condicao)
    except (OSError, ValueError, KeyError) as e:
        print(f"erro: manifesto indisponível ou inválido ({e}); use o índice do SKILL.md",
              file=sys.stderr)
        return 1
    if a.budget:
        orc = orcamento_rota(resultado, grafo)
        if a.json:
            print(json.dumps({**resultado, "orcamento": orc}, ensure_ascii=False, indent=2))
        else:
            print(f"núcleo: {orc['nucleo']['tokens_est']} tokens est. ({orc['nucleo']['linhas']} linhas)")
            for item in orc["modulos_carregados"]:
                print(f"  + {item['arquivo']}: {item['tokens_est']} tokens est.")
            print(f"total carregado: ~{orc['tokens_carregados_est']} / ~{orc['tokens_biblioteca_est']} tokens est. "
                  f"(economia de {orc['economia_pct']}%)")
    elif a.compact:
        print(compacto(resultado))
    elif a.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    elif a.explain:
        print("tarefa:", ", ".join(resultado["entradas"]),
              "| condições:", ", ".join(resultado["condicoes"]) or "nenhuma")
        for m in resultado["modulos"]:
            print(f"  ler {m}: {resultado['motivos'][m]}")
        for m, motivo in resultado["excluidos"].items():
            print(f"  não ler {m}: {motivo}")
        print("bloqueios:", ", ".join(resultado["bloqueios"]) or "nenhum")
        print("verificações:", ", ".join(resultado["verificacoes"]) or "nenhuma")
    else:
        print("\n".join(resultado["arquivos"]) or "(só o núcleo)")
    return 0

if __name__ == "__main__":
    sys.exit(main())
