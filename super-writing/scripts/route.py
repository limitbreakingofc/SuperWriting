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
            # ver_tambem é navegação, nunca leitura automática.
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

def indice_texto(grafo):
    """Índice curto de rotas para o SKILL.md, gerado do manifesto."""
    linhas = ["<!-- rotas:inicio (gerado de graph.json; não editar à mão) -->",
              "Rotas (obrigatório primeiro; complemento só com a condição; reaplicar condições a cada módulo aberto, sem repetir; bloqueio e verificação de módulo aberto valem):"]
    for entrada, mods in grafo["entradas"].items():
        if not mods:
            linhas.append(f"- `{entrada}`: só o núcleo, nenhuma referência.")
            continue
        links = " + ".join(f"[{grafo['modulos'][m]['caminho']}]"
                            f"({grafo['modulos'][m]['caminho']})" for m in mods)
        extras = []
        # Fecho transitivo: ligação de módulo alcançado (ex.: spoken -> voice)
        # aparece na entrada, marcada com a origem, para a rota manual não omitir.
        # Evita repetir destino já obrigatório na entrada ou já alcançado como obrigatório.
        obrigatorios = set(mods)
        fila_req = list(mods)
        while fila_req:
            atual = fila_req.pop(0)
            for lig in grafo["ligacoes"]:
                if lig["origem"] == atual and lig["tipo"] == "requer":
                    if lig["destino"] not in obrigatorios:
                        obrigatorios.add(lig["destino"])
                        fila_req.append(lig["destino"])
        alcancaveis, fila = list(mods), list(mods)
        ancestrais = {m: {m} for m in mods}
        while fila:
            atual = fila.pop(0)
            for lig in grafo["ligacoes"]:
                if lig["origem"] != atual:
                    continue
                if lig["tipo"] in ("requer", "ativa_se"):
                    dest_id = lig["destino"]
                    # Se o destino já é obrigatório na entrada ou já foi aberto no
                    # caminho até aqui (volta em ciclo condicional), não repetir.
                    if dest_id in obrigatorios and (
                        atual not in mods or lig["tipo"] == "ativa_se"
                    ):
                        continue
                    if dest_id in ancestrais.get(atual, set()):
                        continue
                    destino = grafo["modulos"][dest_id]["caminho"]
                    rotulo = "requer" if lig["tipo"] == "requer" else f"se {lig['condicao']}"
                    via = "" if atual in mods else f" (via {atual})"
                    item = f"{rotulo}: [{destino}]({destino}){via}"
                    if dest_id in mods and lig["tipo"] == "requer":
                        pass  # já é obrigatório da entrada
                    elif item not in extras:
                        extras.append(item)
                    if dest_id not in alcancaveis:
                        alcancaveis.append(dest_id)
                        ancestrais[dest_id] = ancestrais[atual] | {dest_id}
                        fila.append(dest_id)
                elif lig["tipo"] in ("impede", "valida"):
                    rotulo = "bloqueio" if lig["tipo"] == "impede" else "verificação"
                    cond = f" se {lig['condicao']}" if lig.get("condicao") else ""
                    item = f"{rotulo}{cond}: {lig['destino']}"
                    if item not in extras:
                        extras.append(item)
        linhas.append(f"- `{entrada}`: {links}" + ("; " + "; ".join(extras) if extras else "") + ".")
    linhas.append("<!-- rotas:fim -->")
    return "\n".join(linhas)

def main():
    ap = argparse.ArgumentParser(description="Resolve módulos da SuperWriting.")
    ap.add_argument("entradas", nargs="+")
    ap.add_argument("--condicao", action="append", default=[])
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--compact", action="store_true",
                    help="arquivos, bloqueios e verificações, sem motivos nem excluídos")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        resultado = resolver(carregar(), a.entradas, a.condicao)
    except (OSError, ValueError, KeyError) as e:
        print(f"erro: manifesto indisponível ou inválido ({e}); use o índice do SKILL.md",
              file=sys.stderr)
        return 1
    if a.compact:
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
