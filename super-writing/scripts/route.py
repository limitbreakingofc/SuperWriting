#!/usr/bin/env python3
"""Resolve rotas de módulos da SuperWriting a partir de graph.json.

Uso: route.py ENTRADA [ENTRADA...] [--condicao NOME]... [--explain] [--json]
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

def indice_texto(grafo):
    """Índice curto de rotas para o SKILL.md, gerado do manifesto."""
    linhas = ["<!-- rotas:inicio (gerado de graph.json; não editar à mão) -->",
              "Rotas por tarefa (obrigatório primeiro; complemento só com a condição):"]
    for entrada, mods in grafo["entradas"].items():
        if not mods:
            linhas.append(f"- `{entrada}`: só o núcleo, nenhuma referência.")
            continue
        links = " + ".join(f"[{grafo['modulos'][m]['caminho']}]"
                            f"({grafo['modulos'][m]['caminho']})" for m in mods)
        extras = []
        for lig in grafo["ligacoes"]:
            if lig["origem"] in mods and lig["tipo"] in ("requer", "ativa_se"):
                destino = grafo["modulos"][lig["destino"]]["caminho"]
                rotulo = "requer" if lig["tipo"] == "requer" else f"se {lig['condicao']}"
                extras.append(f"{rotulo}: [{destino}]({destino})")
        linhas.append(f"- `{entrada}`: {links}" + ("; " + "; ".join(extras) if extras else "") + ".")
    linhas.append("<!-- rotas:fim -->")
    return "\n".join(linhas)

def main():
    ap = argparse.ArgumentParser(description="Resolve módulos da SuperWriting.")
    ap.add_argument("entradas", nargs="+")
    ap.add_argument("--condicao", action="append", default=[])
    ap.add_argument("--explain", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        resultado = resolver(carregar(), a.entradas, a.condicao)
    except (OSError, ValueError, KeyError) as e:
        print(f"erro: manifesto indisponível ou inválido ({e}); use o índice do SKILL.md",
              file=sys.stderr)
        return 1
    if a.json:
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
